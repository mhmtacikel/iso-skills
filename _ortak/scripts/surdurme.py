#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
surdurme.py — Teslim edilmis yonetim sistemi setini yasatir.

Kullanim:
    python surdurme.py durum    --proje <klasor> --set <set klasoru> [--bugun YYYY-AA-GG]
    python surdurme.py takvim   --proje <klasor> [--bugun YYYY-AA-GG]
    python surdurme.py ornek    --proje <klasor> --set <set klasoru> [--uzerine-yaz]
    python surdurme.py hazirlik --proje <klasor> --set <set klasoru> --tur ygg|tetkik [--bugun YYYY-AA-GG]

Setteki asil form degismez; ornekler <proje>/05_ORNEKLER/ altina yazilir.
Sutunlar surdurme_esleme.json tablosundan bulunur.

Cikis kodlari: 0 tamam, 1 kullanim hatasi, 2 dogrulama veya uretim hatasi (hicbir dosya yazilmaz),
               3 uretildi, elle tamamlanacak alan var (dosya, sayfa, sutun ve deger listelenir)
"""
from __future__ import annotations

import argparse
import calendar
import copy
import datetime
import json
import os
import re
import sys
import tempfile
from typing import Any

from docx import Document
from docx.shared import RGBColor
from openpyxl import load_workbook
from openpyxl.cell.cell import MergedCell
from openpyxl.packaging.custom import CustomPropertyList
from openpyxl.styles import Alignment, Border, Font, Side
from openpyxl.utils import get_column_letter
from pptx import Presentation

import form_doldur
import hafiza
import kpi_takip
import madde_matrisi
import standart_paketi
import surec
import ys_dil
import ys_kimlik
from tutarlilik_tarama import OLCULEMEZ
from ys_docx import Kimlik, standart_belge
from ys_xlsx import YSKayit, satir_yuksekligi, standart_yilli

BANT = "ÖRNEKTİR, KAYIT DEĞİLDİR"
ETIKET = "[ÖRNEK] "
YOK = "bilgi verilmedi"
_ESLEME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "surdurme_esleme.json")
SONUCLAR = ("Uygun", "Minör", "Majör", "Gözlem")
SINIFLAR = ("Minör", "Majör", "Gözlem")
DURUMLAR = ("Açık", "Devam", "Kapalı", "Gecikti")
ETKINLIK = ("Etkin", "Etkin değil", "Bekliyor")
EVET_HAYIR = ("Evet", "Hayır")
DIS_TETKIKCI = "Dış tetkikçi"
_ES_ANLAM = {"Minör": ("Minör", "Küçük uygunsuzluk"), "Majör": ("Majör", "Büyük uygunsuzluk")}
DENETIMLER = {"asama-1": "Aşama 1 denetimi", "asama-2": "Aşama 2 denetimi", "gozetim-1": "1. gözetim denetimi",
              "gozetim-2": "2. gözetim denetimi", "yeniden-belgelendirme": "Yeniden belgelendirme denetimi"}
FR02 = ("YS-FR-02", "İç Tetkik Soru Listesi ve Bulgu Formu")
FR03 = ("YS-FR-03", "Yönetimin Gözden Geçirme Toplantı Tutanağı")
_KISI_METIN_RE = re.compile(r"\b(?:Bay|Bayan|Sn\.|Sayın)\s+[A-ZÇĞİÖŞÜ]")
# yillik-takvim.md §2: (denetimden kac hafta once, is, sorumlu anahtari, ilgili kayit)
ADIMLAR = (
    (18, "Doküman gözden geçirme: politika, kapsam, süreç kartları, dış kaynaklı dokümanlar, revizyonlar",
     "dokuman", "YS-LS-01, YS-LS-02, YS-LS-03"),
    (16, "İç tetkik: kapsamdaki süreç ve maddeler bağımsız tetkikçilerle incelenir", "tetkik",
     "İç tetkik programı, YS-FR-02"),
    (11, "DÖF kapatma: kök neden ve faaliyet kanıtları bağlanır", "dof", "YS-FR-04"),
    (8, "KPI ve hedef değerlendirme: eksik aylar tamamlanır, hedef dışı göstergeler incelenir", "kpi", "YS-FR-06"),
    (6, "Etkinlik doğrulama: kapatılan DÖF'ler sonraki dönem kayıtlarıyla kontrol edilir", "etkinlik", "YS-FR-04"),
    (4, "Yönetimin gözden geçirmesi: girdiler sunulur, kaynak ve iyileştirme kararları alınır", "ygg", "YS-FR-03"),
    (2, "Son kontrol: surdurme.py durum ile açık iş, eksik KPI ve bozuk dosya taraması", "son",
     "SURDURME_DURUMU.md, YS-LS-03"),
)
# 12 ay icinde yapilmissa yeniden istenmeyen adimlar: surdurme.json alani
_YAPILDI = {"tetkik": "son_ic_tetkik", "ygg": "son_ygg"}
# Profil unvaninda yonetim sistemi sorumlusunu taniyan sozcukler
_SISTEM_SOZCUKLERI = {
    "iso-27001": ("bilgi güvenliği",), "iso-9001": ("kalite",), "iso-14001": ("çevre",),
    "iso-45001": ("iş sağlığı", "isg"), "iso-22301": ("süreklilik",), "iso-20000-1": ("hizmet yönetim",),
    "iso-27701": ("kişisel veri", "gizlilik"), "iso-42001": ("yapay zek",), "iso-10002": ("şikayet", "şikâyet"),
    **{k: tuple(v["sozcukler"]) for k, v in standart_paketi.tablo("surdurme").items()},
}
_SORUMLU_UNVANI = ("yönetici", "sorumlu", "temsilci", "müdür", "koordinatör", "lider")
# (kalip, donemin ay sayisi); sira onemli: "yarıyıllık" icinde "yıllık" da gecer
_AY_ADIMI = tuple((re.compile(k), a) for k, a in (
    (r"yarıyıl|altı ay|(?<!\d)6 ay", 6), (r"yıllık|(?<!\d)12 ay", 12), (r"üç ay|çeyrek|(?<!\d)3 ay", 3),
    (r"iki ay|(?<!\d)2 ay", 2)))


class Hata(Exception):
    """Kullaniciya satir satir gosterilecek dogrulama veya uretim hatalari."""


# ------------------------------------------------------------------ ortak okuma
def _json_oku(yol: str, ad: str) -> Any:
    try:
        with open(yol, encoding="utf-8-sig") as f:
            return json.load(f)
    except (OSError, ValueError) as exc:
        raise Hata(f"{ad} okunamadı: {exc}") from exc


def _tarih(deger: Any) -> datetime.date | None:
    """Hucre veya JSON degeri: tarih, 'YYYY-AA-GG' ya da 'GG.AA.YYYY'."""
    if isinstance(deger, datetime.datetime):
        return deger.date()
    if isinstance(deger, datetime.date):
        return deger
    for bicim in ("%Y-%m-%d", "%d.%m.%Y"):
        try:
            return datetime.datetime.strptime(str(deger).strip(), bicim).date()
        except ValueError:
            pass
    return None


def _gun(t: datetime.date) -> str:
    return t.strftime("%d.%m.%Y")


def _ay_ekle(t: datetime.date, ay: int) -> datetime.date:
    yil, a = divmod(t.month - 1 + ay, 12)
    return datetime.date(t.year + yil, a + 1, min(t.day, calendar.monthrange(t.year + yil, a + 1)[1]))


def _proje(kok: str) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    profil = _json_oku(os.path.join(kok, "00_HAFIZA", "proje_profili.json"), "00_HAFIZA/proje_profili.json")
    if ys_dil.profil_dili(profil)[0] != "tr":
        raise Hata("Sürdürme komutları İngilizce projede (dil: \"en\") çalışmaz; yalnız Türkçe set desteklenir.")
    return profil, surec.surecleri_yukle(kok, profil)


def _surdurme_bilgisi(kok: str, bugun: datetime.date) -> dict[str, Any]:
    """00_HAFIZA/surdurme.json; dosya yoksa butun bilgiler bostur."""
    yol = os.path.join(kok, "00_HAFIZA", "surdurme.json")
    veri = _json_oku(yol, "00_HAFIZA/surdurme.json") if os.path.exists(yol) else {}
    if not isinstance(veri, dict):
        raise Hata("surdurme.json: en üstte nesne olmalı")
    hatalar = []

    def tarih(alan: str, deger: Any, gecmis: bool = False) -> None:
        if deger is None:
            return
        t = _tarih(deger) if isinstance(deger, str) else None
        if not t:
            hatalar.append(f"surdurme.json {alan}: tarih YYYY-AA-GG olmalı veya null")
        elif gecmis and t > bugun:
            hatalar.append(f"surdurme.json {alan}: yapılmış işin tarihi gelecekte olamaz ({deger})")

    for alan in ("son_ic_tetkik", "son_ygg"):
        tarih(alan, veri.get(alan), gecmis=True)
    liste = veri.get("belgelendirme") or []
    if not isinstance(liste, list) or not all(
            isinstance(b, dict) and isinstance(b.get("std", ""), str)
            and isinstance(b.get("sonraki_denetim") or {}, dict) for b in liste):
        raise Hata("\n".join(hatalar + ["surdurme.json belgelendirme: her kayıt {std, belge_tarihi, "
                                        "sonraki_denetim: {tur, tarih}} nesnesi olmalı"]))
    for i, b in enumerate(liste):
        sonraki = b.get("sonraki_denetim") or {}
        tarih(f"belgelendirme[{i}].belge_tarihi", b.get("belge_tarihi"))
        tarih(f"belgelendirme[{i}].sonraki_denetim.tarih", sonraki.get("tarih"))
        if sonraki.get("tur") is not None and str(sonraki["tur"]) not in DENETIMLER:
            hatalar.append(f"surdurme.json belgelendirme[{i}].sonraki_denetim.tur: {', '.join(DENETIMLER)}")
    if hatalar:
        raise Hata("\n".join(hatalar))
    return veri


def _standartlar(profil: dict[str, Any]) -> dict[str, str | None]:
    return {s["kod"]: s.get("surum") for s in profil.get("standartlar") or []}


def _esleme() -> dict[str, Any]:
    return {
        **_json_oku(_ESLEME, "surdurme_esleme.json")["standartlar"],
        **{k: v["esleme"] for k, v in standart_paketi.tablo("surdurme").items()},
    }


def _dof_formu(wb, profil: dict[str, Any]) -> tuple[dict, int] | None:
    """Kitaptaki sayfaya en cok basligi uyan DOF eslemesi ve baslik satiri."""
    en_iyi = None
    esleme = _esleme()
    for std in _standartlar(profil):
        form = (esleme.get(std) or {}).get("dof")
        if not form or form["sayfa"] not in wb.sheetnames:
            continue
        bulunan = form_doldur.baslik_bul(wb[form["sayfa"]], list(form["sutunlar"].values()))
        if not bulunan or not {form["sutunlar"]["no"], form["sutunlar"]["durum"]} <= set(bulunan[1]):
            continue
        skor = len(set(form["sutunlar"].values()) & set(bulunan[1]))
        if en_iyi is None or skor > en_iyi[0]:
            en_iyi = (skor, form, bulunan[0])
    return en_iyi and en_iyi[1:]


# ------------------------------------------------------------------ durum
def _acilmayanlar(set_dizini: str) -> list[str]:
    """Setteki butun Office dosyalari acilir; kodsuz ve ayni kodlu kopyalar da dahil."""
    acicilar = {".xlsx": load_workbook, ".xlsm": load_workbook, ".docx": Document, ".pptx": Presentation}
    sonuc = []
    for klasor, altlar, dosyalar in os.walk(set_dizini):
        altlar[:] = sorted(x for x in altlar if x not in ("00_HAFIZA", "_to_delete") and not x.startswith("."))
        for ad in sorted(dosyalar):
            ac = acicilar.get(os.path.splitext(ad)[1].lower())
            if not ac or ad.startswith("~$"):
                continue
            try:
                ac(os.path.join(klasor, ad))
            except Exception as exc:   # bozuk dosya raporda gorunur, digerleri okunur
                yer = os.path.relpath(os.path.join(klasor, ad), set_dizini)
                sonuc.append(f"{yer}: {str(exc) or type(exc).__name__}")
    return sonuc


def _dof_sorunlari(al, sutunlar: dict[str, str], bugun: datetime.date) -> list[str]:
    termin = _tarih(al("termin"))
    if al("durum") != "Kapalı":
        if al("termin") and not termin:
            return ["açık", f"termin okunamadı ({al('termin')})"]
        return ["açık", f"termini geçmiş ({_gun(termin)})"] if termin and termin < bugun else ["açık"]
    sonuc = hafiza._tr_lower(str(al("etkinlik_sonucu") or ""))
    if sonuc.startswith("etkin değil"):
        return ["etkin bulunmadı, yeniden ele alınmalı"]
    # tarih kendi sutunundan veya serbest metinli sonuctan okunur
    yazili = al("etkinlik_tarihi") or next(iter(re.findall(r"\d{2}\.\d{2}\.\d{4}", sonuc)), None)
    t = _tarih(yazili) if yazili else None
    gecerli = not yazili or bool(t and t <= bugun)
    dogrulandi = sonuc.startswith("etkin") if "etkinlik_sonucu" in sutunlar else bool(yazili and al("dogrulayan"))
    return [] if dogrulandi and gecerli else ["etkinliği doğrulanmamış"]


def _topla(kok: str, set_dizini: str, profil: dict, surecler: list[dict], bugun: datetime.date) -> dict[str, list[str]]:
    """Set dosyalarindaki acik isler. Her satir dosya, sayfa ve satir yerini tasir."""
    r: dict[str, list[str]] = {x: [] for x in ("hedef", "olcum", "dof", "eski", "denetim", "okunamayan")}
    r["okunamayan"] = _acilmayanlar(set_dizini)
    dizin = hafiza.belge_dizini(set_dizini)
    dof_kodlari = sorted({v["dof"]["kod"] for v in _esleme().values() if v["dof"]})
    kitaplar: dict[str, Any] = {}
    for kod in (*dof_kodlari, kpi_takip.KOD):
        if kod not in dizin:
            continue
        if not dizin[kod].lower().endswith((".xlsx", ".xlsm")):
            r["okunamayan"].append(f"{os.path.relpath(dizin[kod], set_dizini)}: Excel dosyası değil, okunamadı")
            continue
        try:
            kitaplar[kod] = load_workbook(dizin[kod])
        except Exception:                # _acilmayanlar zaten yazdi
            pass

    _kpi_topla(r, set_dizini, dizin, kitaplar, surecler, bugun)

    if not any(k in dizin for k in dof_kodlari):
        r["dof"].append("Sette DÖF formu bulunamadı.")
    for kod in dof_kodlari:
        if kod not in kitaplar:
            continue
        yer = os.path.relpath(dizin[kod], set_dizini)
        bulunan = _dof_formu(kitaplar[kod], profil)
        if not bulunan:
            r["okunamayan"].append(f"{yer}: DÖF sayfası veya sütun başlıkları tanınmadı")
            continue
        form, baslik = bulunan
        s = form["sutunlar"]
        for satir, d in form_doldur.oku(kitaplar[kod][form["sayfa"]], baslik):
            al = lambda alan: d.get(s.get(alan, ""))  # noqa: E731
            if "[ÖRNEK" in " ".join(map(str, d.values())):
                continue
            if sorunlar := _dof_sorunlari(al, s, bugun):
                termin = _tarih(al("termin"))
                r["dof"].append(f"{al('no') or 'Numarasız kayıt'}: {', '.join(sorunlar)} "
                                f"(sorumlu: {al('sorumlu') or YOK}, termin: {_gun(termin) if termin else YOK}) "
                                f"— {yer} / {form['sayfa']}, satır {satir}")

    bilgi = _surdurme_bilgisi(kok, bugun)
    for alan, ad in (("son_ic_tetkik", "İç tetkik"), ("son_ygg", "Yönetimin gözden geçirmesi")):
        t = _tarih(bilgi.get(alan)) if bilgi.get(alan) else None
        yer = f"00_HAFIZA/surdurme.json, {alan}"
        if not t:
            r["eski"].append(f"{ad}: {YOK} — {yer}")
        elif _ay_ekle(t, 12) < bugun:
            r["eski"].append(f"{ad}: son tarih {t.isoformat()}, 12 aydan eski — {yer}")
    kayitlar = bilgi.get("belgelendirme") or []
    for b in kayitlar:
        sonraki = b.get("sonraki_denetim") or {}
        t = _tarih(sonraki.get("tarih")) if sonraki.get("tarih") else None
        kalan = YOK if not t else f"{(t - bugun).days} gün ({_gun(t)})" if t >= bugun else \
            f"tarih geçmiş ({_gun(t)}); yeni tarihi yazın"
        r["denetim"].append(f"{surec.standart_adi(b.get('std', ''))} {DENETIMLER.get(sonraki.get('tur'), 'denetim')}: "
                            f"{kalan} — 00_HAFIZA/surdurme.json")
    r["denetim"] += [f"{surec.standart_adi(std)} denetimi: {YOK} — 00_HAFIZA/surdurme.json, belgelendirme"
                     for std in _standartlar(profil) if std not in {b.get("std") for b in kayitlar}]
    return r


def _eksik_donemler(siklik: str, aylar: list, son_ay: int) -> list[str]:
    """Bitmis ve icinde hic olcum olmayan donemler; son_ay: tamamlanmis son ay (0-12)."""
    metin = hafiza._tr_lower(siklik)
    adim = next((a for kalip, a in _AY_ADIMI if kalip.search(metin)), 1)
    ad = kpi_takip.AYLAR
    return [ad[i] if adim == 1 else f"{ad[i]}–{ad[i + adim - 1]}" for i in range(0, son_ay - adim + 1, adim)
            if all(x in (None, "") for x in aylar[i:i + adim])]


def _kpi_topla(r: dict, set_dizini: str, dizin: dict, kitaplar: dict, surecler: list[dict],
               bugun: datetime.date) -> None:
    kpiler = {k["no"]: k for s in surecler for k in s["kpi"]}
    kod = kpi_takip.KOD
    if kod not in kitaplar:
        if kod not in dizin and kpiler:
            r["olcum"].append(f"Sette {kod} dosyası yok; ölçümü olmayan göstergeler: {', '.join(kpiler)}")
        return
    yer = os.path.relpath(dizin[kod], set_dizini)
    try:
        olcumler, _ = kpi_takip.eski_veri(dizin[kod], "tr")
    except ValueError as exc:
        r["okunamayan"].append(f"{yer}: {exc}")
        return
    sayfalar = {int(m.group(1)): ws for ws in kitaplar[kod].worksheets
                if ws.title.startswith("Ölçüm") and (m := kpi_takip._OLCUM_SAYFA_RE.search(ws.title))}
    if bugun.year not in olcumler:
        r["olcum"].append(f"{yer}: 'Ölçüm {bugun.year}' sayfası yok")
    guncel: dict[str, tuple] = {}          # KPI no: (yil, ay, deger, konum) — bugune kadarki en yeni olcum
    for yil in sorted(y for y in olcumler if y <= bugun.year):
        sayfa = sayfalar[yil].title
        satirlar = {str(d.get("KPI No")).strip(): n for n, d in form_doldur.oku(sayfalar[yil], 4)
                    if d.get("KPI No")}
        son_ay = bugun.month - 1 if yil == bugun.year else 12
        for no, k in kpiler.items():
            if no not in satirlar:
                r["olcum"].append(f"{no}: ölçümü yok, sayfada satırı bulunmuyor — {yer} / {sayfa}")
                continue
            konum = f"{yer} / {sayfa}, satır {satirlar[no]}"
            aylar = olcumler[yil].get(no) or [None] * 12
            if eksik := _eksik_donemler(k["siklik"], aylar, son_ay):
                r["olcum"].append(f"{no}: ölçülmemiş dönem: {', '.join(eksik)} — {konum}")
            for i, x in enumerate(aylar[:bugun.month if yil == bugun.year else 12]):
                if x not in (None, ""):
                    guncel[no] = (yil, i, x, konum)
    for no, (yil, ay, deger, konum) in guncel.items():
        k = kpiler[no]
        if not surec._sayi(deger):
            r["olcum"].append(f"{no}: '{deger}' sayı olarak okunamadı — {konum}")
        elif surec.kpi_durumu(k, deger) == "Hedef dışı":
            r["hedef"].append(f"{no} {k['ad']}: Hedef dışı ({kpi_takip.AYLAR[ay]} {yil}: {deger:g}, "
                              f"hedef {surec.hedef_metni(k, 'hedef')}) — {konum}")


def durum(a) -> None:
    profil, surecler = _proje(a.proje)
    r = _topla(a.proje, a.set_dizini, profil, surecler, a.bugun)
    satirlar = ["# Sürdürme durumu", "", f"Rapor tarihi: {_gun(a.bugun)}"]
    for anahtar, baslik in (("denetim", "Sonraki denetime kalan süre"), ("eski", "İç tetkik ve yönetimin gözden geçirmesi"),
                            ("dof", "Düzeltici faaliyetler"), ("hedef", "Hedef dışı göstergeler"),
                            ("olcum", "Ölçülmemiş göstergeler"), ("okunamayan", "Okunamayan dosyalar")):
        satirlar += ["", f"## {baslik}", "", *(f"- {x}" for x in r[anahtar] or ["Kayıt yok."])]
    _md_yaz(os.path.join(a.proje, "00_HAFIZA", "SURDURME_DURUMU.md"), satirlar)


def _sorumlular(profil: dict[str, Any], surecler: list[dict], standartlar: list[str]) -> dict[str, str]:
    """Adim basina sorumlu: profildeki unvan bulunursa o, bulunmazsa rehberdeki rol turu."""
    roller = [(r.get("unvan", ""), hafiza._tr_lower(r.get("unvan", ""))) for r in profil.get("roller") or []]

    def bul(*sozcukler: str) -> list[str]:
        return [u for u, k in roller if any(x in k for x in sozcukler)]

    sistem = bul("yönetim sistemi", "yönetim temsilcisi")
    sozcukler = tuple(x for std in standartlar for x in _SISTEM_SOZCUKLERI.get(std, ()))
    sistem += [u for u, k in roller if u not in sistem and any(x in k for x in sozcukler)
               and any(x in k for x in _SORUMLU_UNVANI)]
    sahipler = list(dict.fromkeys(s["sahip_rol"] for s in surecler))
    bagimsiz = [u for u in sistem if u not in sahipler]        # uygulayan kendi isini dogrulamaz
    mudur = [u for u, k in roller if "genel müdür" in k and "yardımcı" not in k]

    def yaz(unvanlar: list[str], tur: str) -> str:
        return ", ".join(dict.fromkeys(unvanlar)) or tur

    sistem_turu = "Yönetim Sistemi Sorumlusu"
    return {
        "dokuman": yaz(bul("doküman") or sistem, f"Doküman Kontrol Sorumlusu veya {sistem_turu}"),
        "tetkik": yaz(bul("tetkik"), "Baş Tetkikçi ve bağımsız Tetkikçiler (süreç sahibi hariç)"),
        "kpi": f"Süreç sahipleri, {yaz(sistem, sistem_turu)}",
        "dof": yaz(bul("döf"), "Süreç sahipleri"),
        "etkinlik": yaz(bagimsiz, f"Uygulamadan bağımsız doğrulayıcı rol (ör. {sistem_turu})"),
        "ygg": f"{mudur[0]} ve ilgili birim yöneticileri" if mudur
               else "Üst Yönetim (Genel Müdür) ve ilgili birim yöneticileri",
        "son": yaz(sistem, sistem_turu),
    }


# sonraki denetimin turu → belge tarihinden hesaplanan hangi satirin yerini tutar
_DONEMLER = ((12, "1. gözetim dönemi", "gozetim-1"), (24, "2. gözetim dönemi", "gozetim-2"),
             (36, "belge süresinin sonu", "yeniden-belgelendirme"))


def _denetim_adi(liste: list[tuple[str, str]]) -> str:
    """[(std, tur)] → "ISO 9001, ISO/IEC 27001 — 1. gözetim denetimi"."""
    turler: dict[str, list[str]] = {}
    for std, tur in liste:
        turler.setdefault(tur, []).append(surec.standart_adi(std))
    return "; ".join(f"{', '.join(dict.fromkeys(adlar))} — {DENETIMLER.get(tur, 'denetim')}"
                     for tur, adlar in turler.items())


def takvim(a) -> None:
    profil, surecler = _proje(a.proje)
    bilgi = _surdurme_bilgisi(a.proje, a.bugun)
    # (tarih, is, sorumlu, dayanak, durum): gecmis satirda "Kalan gun" yerine durum yazilir
    isler: list[tuple[datetime.date, str, str, str, str]] = []
    denetimler: dict[datetime.date, list[tuple[str, str]]] = {}
    donemler: dict[tuple[datetime.date, str], list[str]] = {}
    bilinmeyen: list[str] = []
    kayitlar = bilgi.get("belgelendirme") or []
    kayitli = {b.get("std") for b in kayitlar}
    for b in kayitlar + [{"std": std} for std in _standartlar(profil) if std not in kayitli]:
        ad = surec.standart_adi(b.get("std", ""))
        sonraki = b.get("sonraki_denetim") or {}
        verilen = None
        if t := _tarih(sonraki.get("tarih")) if sonraki.get("tarih") else None:
            verilen = sonraki.get("tur")
            denetimler.setdefault(t, []).append((b.get("std", ""), verilen))
        else:
            bilinmeyen.append(f"{ad} sonraki denetim tarihi")
        if t := _tarih(b.get("belge_tarihi")) if b.get("belge_tarihi") else None:
            for ay, donem, tur in _DONEMLER:
                if tur != verilen:               # kesin tarihi verilen turun hesaplanani yazilmaz
                    donemler.setdefault((_ay_ekle(t, ay), donem), []).append(ad)
        else:
            bilinmeyen.append(f"{ad} belge tarihi")
    kaynak = "belge tarihinden hesaplandı; kesin tarihi belgelendirme kuruluşu verir"
    isler += [(t, f"{', '.join(dict.fromkeys(adlar))} — {donem}", "", kaynak, "geçti")
              for (t, donem), adlar in donemler.items()]

    uyarilar = []
    gelecek = [t for t in denetimler if t >= a.bugun]
    tek = len(gelecek) == 1            # tek denetim varsa adi tablonun ustunde bir kez yazilir
    for t, liste in sorted(denetimler.items()):        # ayni gunku denetimlerin hazirligi tektir
        denetim = _denetim_adi(liste)
        if t < a.bugun:
            uyarilar.append(f"{denetim}: denetim tarihi geçmiş ({_gun(t)}). Hazırlık adımları yazılmadı; "
                            "00_HAFIZA/surdurme.json dosyasına yeni tarihi işleyin.")
            continue
        sorumlu = _sorumlular(profil, surecler, [std for std, _ in liste])
        isler.append((t, "Denetim günü" if tek else f"Denetim: {denetim}", "", "verilen tarih", "geçti"))
        for hafta, is_, kim, kayit in ADIMLAR:
            son = bilgi.get(_YAPILDI.get(kim, ""))
            yapildi = f"yapıldı ({_gun(_tarih(son))})" if son and _ay_ekle(_tarih(son), 12) >= t else ""
            gun = t - datetime.timedelta(weeks=hafta)
            kalan = yapildi or ("gecikti; hemen planlayın" if gun < a.bugun else "")
            isler.append((gun, is_ if tek else f"{is_} ({denetim})", sorumlu[kim],
                          f"öneri: {hafta} hafta önce; {kayit}", kalan))

    for alan, ad in (("son_ic_tetkik", "iç tetkik"), ("son_ygg", "yönetimin gözden geçirmesi")):
        if t := _tarih(bilgi.get(alan)) if bilgi.get(alan) else None:
            gun = _ay_ekle(t, 12)
            isler.append((gun, f"Sıradaki {ad} için son gün", "", f"son tarihten 12 ay ({_gun(t)})",
                          "gecikti" if gun < a.bugun else ""))
        else:
            bilinmeyen.append(f"son {ad} tarihi")
    if not kayitlar:
        bilinmeyen.append("belgelendirme bilgisi")

    satirlar = ["# Sürdürme takvimi", "", f"Rapor tarihi: {_gun(a.bugun)}", ""]
    if uyarilar:
        satirlar += ["## Uyarı", "", *(f"- {x}" for x in uyarilar), ""]
    if tek:
        satirlar += [f"Hazırlık adımları şu denetim içindir: {_denetim_adi(denetimler[gelecek[0]])} "
                     f"({_gun(gelecek[0])}).", ""]
    if isler:
        satirlar += ["| Tarih | Kalan gün | İş | Sorumlu | Dayanak |", "|---|---|---|---|---|"]
    elif not uyarilar:
        satirlar.append(f"Takvime yazılacak tarih yok: {YOK}.")
    for t, is_, kim, dayanak, durumu in sorted(isler, key=lambda x: (not x[4].startswith("gecikti"), x[0])):
        kalan = durumu if durumu and (t < a.bugun or durumu.startswith("yapıldı")) else (t - a.bugun).days
        satirlar.append(f"| {_gun(t)} | {kalan} | {is_} | {kim} | {dayanak} |")
    satirlar += ["", "## Eksik bilgi", "", *(f"- {x}: {YOK}" for x in bilinmeyen)]
    _md_yaz(os.path.join(a.proje, "00_HAFIZA", "SURDURME_TAKVIMI.md"), satirlar)


def _md_yaz(yol: str, satirlar: list[str]) -> None:
    with open(yol, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(satirlar) + "\n")
    print(f"TAMAM: {yol}")


# ------------------------------------------------------------------ senaryo dogrulama
# Bicim: "s" metin, "s?" metin veya null, "i" tam sayi, [x] dolu liste, {alan: x} nesne.
_ACIKLAMA = [{"zayif": "s", "guclu": "s", "neden": "s"}]
_SEMA = {
    "sema_surum": "s", "donem": "i", "surecler": ["s"],
    "tetkik": {"no": "s", "tarih": "s", "bas_tetkikci_rol": "s", "oturumlar": [{
        "surec": "s", "tetkikci_rol": "s",
        "sorular": [{"std": "s", "madde": "s", "soru": "s", "kanit": "s", "sonuc": "s", "bulgu_no": "s?"}]}]},
    "bulgular": [{"no": "s", "sinif": "s", "surec": "s", "std": "s", "madde": "s", "sart": "s", "bulgu": "s",
                  "kanit": "s", "dof_no": "s?"}],
    "dofler": [{"no": "s", "bulgu_no": "s", "acilis": "s", "duzeltme": "s", "kok_neden_yontemi": "s",
                "nedenler": ["s"], "kok_neden": "s", "benzer": "s", "faaliyet": "s", "sorumlu_rol": "s",
                "termin": "s", "kapanis": "s?", "etkinlik_yontemi": "s", "etkinlik_tarihi": "s?",
                "etkinlik_sonucu": "s?", "dogrulayan_rol": "s", "risk_no": "s?", "ys_degisikligi": "s", "durum": "s"}],
    "kpi_olcumleri": [{"kpi_no": "s", "degerler": {}}],
    "ygg": {"no": "s", "tarih": "s", "katilimci_roller": ["s"],
            "girdiler": [{"baslik": "s", "maddeler": "liste", "ozet": "s", "kaynak": "s"}],
            "kararlar": [{"no": "s", "karar": "s", "dayanak": ["s"], "sorumlu_rol": "s", "termin": "s",
                          "kaynak_ihtiyaci": "s"}]},
    "aciklamalar": {b: _ACIKLAMA for b in ("tetkik", "dof", "kpi", "ygg")},
}


def _sema(deger: Any, sema: Any, yer: str, h: list[str]) -> None:
    if isinstance(sema, dict):
        if not isinstance(deger, dict):
            h.append(f"{yer}: nesne olmalı")
            return
        for alan, alt in sema.items():
            _sema(deger.get(alan), alt, f"{yer}.{alan}" if yer else alan, h)
    elif isinstance(sema, list):
        if not isinstance(deger, list) or not deger:
            h.append(f"{yer}: en az 1 kayıt olmalı")
            return
        for i, x in enumerate(deger):
            _sema(x, sema[0], f"{yer}[{i}]", h)
    elif sema == "i":
        if not isinstance(deger, int):
            h.append(f"{yer}: tam sayı olmalı")
    elif sema == "liste":
        if not isinstance(deger, list) or not all(isinstance(x, dict) for x in deger):
            h.append(f"{yer}: liste olmalı")
    elif not (isinstance(deger, str) and deger.strip()) and not (sema == "s?" and deger in (None, "")):
        h.append(f"{yer}: zorunlu metin eksik")


def _metinler(veri: Any, yer: str = ""):
    if isinstance(veri, dict):
        for k, v in veri.items():
            yield from _metinler(v, f"{yer}.{k}" if yer else k)
    elif isinstance(veri, list):
        for i, v in enumerate(veri):
            yield from _metinler(v, f"{yer}[{i}]")
    elif isinstance(veri, str):
        yield yer, veri


def dogrula(s: Any, profil: dict[str, Any], surecler: list[dict[str, Any]]) -> list[str]:
    """Ornek senaryosunun butun hatalari (bos liste = gecerli)."""
    h: list[str] = []
    _sema(s, _SEMA, "", h)
    if h:
        return h
    roller = {r.get("unvan") for r in profil.get("roller") or []}
    if s.get("sema_surum") != "1":
        h.append('sema_surum: "1" olmalı')
    if isinstance(s["donem"], bool) or not 2000 <= s["donem"] <= 2100:
        h.append(f"donem: yıl yazılır (ör. 2027), '{s['donem']}' geçersiz")
    surec_haritasi = {x["no"]: x for x in surecler}
    kpiler = {k["no"] for x in surecler for k in x["kpi"]}
    std_surum = _standartlar(profil)
    maddeler = {std: {m["no"]: m for m in madde_matrisi.maddeler_yukle(std, v)} for std, v in std_surum.items()}
    tetkik, ygg = s["tetkik"], s["ygg"]
    sorular = [(o, q) for o in tetkik["oturumlar"] for q in o["sorular"]]

    for yer, metin in _metinler(s):
        alan = yer.rsplit(".", 1)[-1]
        if alan.endswith("_rol") or "katilimci_roller" in alan:
            if hafiza._kisi_adi_mi(metin):
                h.append(f"{yer}: kişi adı yazılmaz, unvan yazın ('{metin}')")
            elif metin not in roller and not (metin == DIS_TETKIKCI and "tetkik" in alan):
                h.append(f"{yer}: '{metin}' profildeki roller arasında yok")
        elif _KISI_METIN_RE.search(metin):
            h.append(f"{yer}: kişi adı yazılmaz, unvan yazın")
        kucuk = hafiza._tr_lower(metin)
        h += [f"{yer}: ölçülemez ifade '{x}' (sayı veya sıklık yazın)" for x in OLCULEMEZ
              if x in kucuk and not yer.endswith(".zayif")]

    surec_atiflari = [("surecler", x) for x in s["surecler"]]
    surec_atiflari += [("oturum", o["surec"]) for o in tetkik["oturumlar"]]
    surec_atiflari += [(b["no"], b["surec"]) for b in s["bulgular"]]
    h += [f"{yer}: {x} süreç kayıtlarında yok" for yer, x in surec_atiflari if x not in surec_haritasi]
    for o in tetkik["oturumlar"]:
        if o["tetkikci_rol"] == (surec_haritasi.get(o["surec"]) or {}).get("sahip_rol"):
            h.append(f"{o['surec']}: {o['tetkikci_rol']} kendi sürecini tetkik edemez")

    atiflar = [q for _, q in sorular] + s["bulgular"] + [m for g in ygg["girdiler"] for m in g["maddeler"]]
    for x in atiflar:
        std, no = x.get("std"), x.get("madde")
        if std not in maddeler:
            h.append(f"{std}: projenin standartları arasında yok")
        elif no not in maddeler[std]:
            h.append(f"{std} {no}: bu sürümde böyle bir madde yok")

    for o in s["kpi_olcumleri"]:
        if o["kpi_no"] not in kpiler:
            h.append(f"{o['kpi_no']}: süreç kayıtlarında böyle bir KPI yok")
        if not o["degerler"] or not all(k in map(str, range(1, 13)) and surec._sayi(v)
                                        for k, v in o["degerler"].items()):
            h.append(f"{o['kpi_no']}.degerler: ay numarası (1-12) ve sayı olmalı")

    numaralar = [tetkik["no"], ygg["no"]] + [x["no"] for x in s["bulgular"] + s["dofler"] + ygg["kararlar"]]
    h += [f"{no}: numara 'ÖRN-' ile başlamalı" for no in numaralar if not no.startswith("ÖRN-")]
    h += [f"{no}: numara iki kez kullanılmış" for no in sorted({x for x in numaralar if numaralar.count(x) > 1})]

    bulgular = {b["no"]: b for b in s["bulgular"]}
    dofler = {d["no"]: d for d in s["dofler"]}
    anilan = set()
    for _, q in sorular:
        no = q.get("bulgu_no")
        if q["sonuc"] not in SONUCLAR:
            h.append(f"sonuc: '{q['sonuc']}' geçersiz ({', '.join(SONUCLAR)})")
        elif q["sonuc"] != "Uygun" and not no:
            h.append(f"'{q['soru']}': sonuç {q['sonuc']} ise bulgu numarası yazılır")
        if no:
            anilan.add(no)
            if no not in bulgular:
                h.append(f"{no}: soruda anılan bulgu yok")
    for no, b in bulgular.items():
        if b["sinif"] not in SINIFLAR:
            h.append(f"{no}.sinif: {', '.join(SINIFLAR)} olmalı")
        if no not in anilan:
            h.append(f"{no}: hiçbir tetkik sorusuna bağlı değil")
        if b.get("dof_no"):
            if b["dof_no"] not in dofler:
                h.append(f"{b['dof_no']}: {no} bulgusunun DÖF kaydı yok")
            elif dofler[b["dof_no"]]["bulgu_no"] != no:
                h.append(f"{b['dof_no']}: bulgu numarası {no} olmalı")
        elif b["sinif"] != "Gözlem":
            h.append(f"{no}: {b['sinif']} bulgu için DÖF zorunlu")
    ygg_atiflari = " ".join([x for g in ygg["girdiler"] for x in (g["ozet"], g["kaynak"])]
                            + [x for k in ygg["kararlar"] for x in k["dayanak"]])
    for no, d in dofler.items():
        if (bulgular.get(d["bulgu_no"]) or {}).get("dof_no") != no:
            h.append(f"{no}: {d['bulgu_no']} bulgusu bu DÖF'e bağlı değil")
        if not re.search(rf"{re.escape(no)}(?![\w-])", ygg_atiflari):
            h.append(f"{no}: YGG girdisi veya kararında anılmıyor")
    bilinen = set(numaralar) | kpiler | {f"ÖRN-{x}" for x in kpiler}
    for yer, metin in _metinler(s):
        h += [f"{yer}: {x} numaralı kayıt senaryoda yok"
              for x in re.findall(r"(?<![\w-])(?:ÖRN|KPI)-[\w-]*\d", metin) if x not in bilinen]

    for o, q in sorular:
        no = q.get("bulgu_no")
        if q["sonuc"] == "Uygun" and no:
            h.append(f"'{q['soru']}': Uygun sonuçta bulgu numarası boş kalır")
        elif b := bulgular.get(no):
            farkli = [ad for ad, x, y in (("sonuç", q["sonuc"], b["sinif"]), ("standart", q["std"], b["std"]),
                                          ("madde", q["madde"], b["madde"]), ("süreç", o["surec"], b["surec"]))
                      if x != y]
            if farkli:
                h.append(f"'{q['soru']}': {', '.join(farkli)} bağlı bulgu {no} ile aynı olmalı")
    for no, d in dofler.items():
        for alan, kume in (("durum", DURUMLAR), ("ys_degisikligi", EVET_HAYIR), ("etkinlik_sonucu", ETKINLIK),
                           ("benzer_var_mi", EVET_HAYIR)):
            if d.get(alan) and d[alan] not in kume:
                h.append(f"{no}.{alan}: {', '.join(kume)} olmalı ('{d[alan]}')")

    def gun(metin: str | None, yer: str) -> datetime.date | None:
        if metin and not _tarih(metin):
            h.append(f"{yer}: tarih YYYY-AA-GG olmalı ('{metin}')")
        return _tarih(metin) if metin else None

    t_tetkik, t_ygg = gun(tetkik["tarih"], "tetkik.tarih"), gun(ygg["tarih"], "ygg.tarih")
    if t_tetkik and t_ygg and t_ygg <= t_tetkik:
        h.append("ygg.tarih: YGG tetkikten sonra olmalı")
    for k in ygg["kararlar"]:
        termin = gun(k["termin"], f"{k['no']}.termin")
        if termin and t_ygg and termin < t_ygg:
            h.append(f"{k['no']}.termin: YGG tarihinden önce olamaz")
    for o in s["kpi_olcumleri"]:
        for ay in o["degerler"]:
            if t_ygg and 2000 <= s["donem"] <= 2100 and ay in map(str, range(1, 13)) \
                    and _ay_ekle(datetime.date(s["donem"], int(ay), 1), 1) > t_ygg:
                h.append(f"{o['kpi_no']}.degerler: {ay}. ay YGG tarihinde henüz bitmemiş")
    for no, d in dofler.items():
        termin = gun(d["termin"], f"{no}.termin")
        acilis, kapanis = gun(d["acilis"], f"{no}.acilis"), gun(d.get("kapanis"), f"{no}.kapanis")
        etkinlik = gun(d.get("etkinlik_tarihi"), f"{no}.etkinlik_tarihi")
        if termin and acilis and termin < acilis:
            h.append(f"{no}.termin: termin açılıştan önce olamaz")
        if ((t_tetkik and acilis and acilis < t_tetkik) or (acilis and kapanis and kapanis < acilis)
                or (etkinlik and (not kapanis or etkinlik <= kapanis))):
            h.append(f"{no}: tarih sırası tetkik ≤ açılış ≤ kapanış < etkinlik olmalı")
        if d["durum"] == "Kapalı" and not kapanis:
            h.append(f"{no}.kapanis: kapalı DÖF'te kapanış tarihi yazılır")

    anilan_ygg = {(m.get("std"), m.get("madde")) for g in ygg["girdiler"] for m in g["maddeler"]}
    for std, liste in maddeler.items():
        h += [f"ygg.girdiler: {std} {no} (gözden geçirme maddesi) hiçbir girdide yok"
              for no in _ygg_maddeleri(liste.values()) if (std, no) not in anilan_ygg]
    return list(dict.fromkeys(h))


def _ygg_maddeleri(maddeler) -> list[str]:
    return [m["no"] for m in maddeler if m["ad"] == "Yönetimin gözden geçirmesi"]


# ------------------------------------------------------------------ ornek uretimi
_BANT_GENISLIGI = 28     # bandin kesilmeden sigdigi toplam sutun genisligi


def _sigar(ws, r: int, c: int) -> bool:
    """Bos hucre ve sagindaki bos komsular bandi gosterecek kadar genis mi."""
    toplam = 0.0
    for i in range(c, c + 20):
        h = ws.cell(r, i)
        if isinstance(h, MergedCell) or h.value not in (None, ""):
            return False
        toplam += ws.column_dimensions[get_column_letter(i)].width or 8.43
        if toplam >= _BANT_GENISLIGI:
            return True
    return False


def _bantla(wb) -> None:
    """Her sayfanin ustune ve butun basili ust bilgilerine uyari bandi; dolu hucre silinmez."""
    for ws in wb.worksheets:
        for ust in (ws.oddHeader, ws.firstHeader, ws.evenHeader):
            ust.center.text = BANT
        if ws.sheet_state != "visible":
            continue
        adaylar = ((3, 1), (1, 1), (2, 1), (1, 2), (1, ws.max_column + 1))
        h = ws.cell(*next((x for x in adaylar if _sigar(ws, *x)), adaylar[-1]))
        h.value = BANT
        h.font = Font(bold=True, size=11, color="C00000")


def _yazdirma_alani(wb) -> None:
    """Bos hazir satirlar sayfa uretmesin: alan son dolu satirin 3 altinda biter; satir silinmez."""
    for ws in wb.worksheets:
        if ws.sheet_state != "visible":
            continue
        dolu = [h.row for satir in ws.iter_rows() for h in satir
                if h.value not in (None, "") and not str(h.value).startswith("=")]
        son = max([*dolu, *(x.max_row for x in ws.merged_cells.ranges), 1])
        for r, boyut in list(ws.row_dimensions.items()):
            if r > son:
                boyut.height = None
        ws.print_area = f"A1:{get_column_letter(ws.max_column)}{son + 3}"


def _tablo_bicimle(ws, ornek, yatay: bool = True) -> None:
    """Eklenen sayfa (baslik satiri 4): formun baslik renkleri, kenarlik, A4 tek sayfa genisligi."""
    ince = Side(style="thin", color="808080")
    kenar = Border(left=ince, right=ince, top=ince, bottom=ince)
    for satir in ws.iter_rows(min_row=4):
        if all(h.value is None for h in satir):
            continue
        for h in satir:
            h.border = kenar
            h.alignment = Alignment(wrap_text=True, vertical="top")
            if h.row == 4 or h.value in ("Alan", "Örnek kayıt"):
                h.fill, h.font = copy.copy(ornek.fill), copy.copy(ornek.font)
            else:
                h.font = Font(size=9.5)
        if yukseklik := satir_yuksekligi(ws, satir[0].row):     # sozcuk kaydirma payi: bir satir
            ws.row_dimensions[satir[0].row].height = min(409, yukseklik + 14)
    ws.page_setup.orientation = "landscape" if yatay else "portrait"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0


def _okunur_gorunum(wb, form, baslik: int, satir_sayisi: int) -> None:
    """Genis DOF satiri basili sayfada okunmaz: her kayit ayrica Alan | Ornek kayit olarak yazilir."""
    ws = wb.create_sheet("Okunur görünüm", wb.index(form) + 1)
    ws["A1"], ws["A1"].font = ws.title, Font(bold=True, size=14)
    ws.column_dimensions["A"].width, ws.column_dimensions["B"].width = 28, 66
    r = 4
    for i in range(baslik + 1, baslik + 1 + satir_sayisi):
        ws.cell(r, 1, "Alan"), ws.cell(r, 2, "Örnek kayıt")
        for alan, sutun in form_doldur.basliklar(form, baslik).items():
            r += 1
            deger = form.cell(i, sutun).value
            if isinstance(deger, datetime.date):
                deger = _gun(deger)
            ws.cell(r, 1, alan)
            ws.cell(r, 2, deger.replace(" → ", "\n") if isinstance(deger, str) else deger)
        r += 2
    _tablo_bicimle(ws, form.cell(baslik, 1), yatay=False)


_KISI_ETIKETI = re.compile(r"(hazırlayan|hazırlama|kontrol eden|kontrol tarihi|onaylayan|onay|imza)\b")


def _temizle_kitap(wb, sayfalar: set[str]) -> None:
    """Kopyada gercek kayit ve kisi bilgisi birakmaz: taninmayan sayfa, not, dosya ozelligi, imza alani."""
    for ws in [x for x in wb.worksheets if x.title not in sayfalar | {"Bilgi", "Listeler"}]:
        for ad in [n for n, v in wb.defined_names.items() if ws.title in v.attr_text]:
            del wb.defined_names[ad]
        wb.remove(ws)
    wb.active = 0
    p = wb.properties
    for alan in ("creator", "lastModifiedBy", "description", "subject", "keywords", "category", "identifier",
                 "contentStatus"):
        setattr(p, alan, None)
    wb.custom_doc_props = CustomPropertyList()
    for ws in wb.worksheets:
        for satir in ws.iter_rows():
            for h in satir:
                if isinstance(h, MergedCell):
                    continue
                h.comment = None
                metin = hafiza._tr_lower(str(h.value)) if ws.title == "Bilgi" and isinstance(h.value, str) else ""
                if len(metin) < 30 and _KISI_ETIKETI.match(metin):
                    for x in satir[h.column:]:
                        if not isinstance(x, MergedCell):
                            x.value = None


def _neden_sayfasi(wb, aciklamalar: list[dict], ornek) -> None:
    ws = wb.create_sheet("Neden böyle yazıldı")
    ws["A1"], ws["A1"].font = ws.title, Font(bold=True, size=14)
    for i, b in enumerate(("Zayıf yazım", "Güçlü yazım", "Neden"), start=1):
        ws.cell(4, i, b)
        ws.column_dimensions["ABC"[i - 1]].width = 55
    for r, a in enumerate(aciklamalar, start=5):
        for i, metin in enumerate((ETIKET + a["zayif"], a["guclu"], a["neden"]), start=1):
            ws.cell(r, i, metin)
    _tablo_bicimle(ws, ornek)


def _ornek_kaydet(wb, yol: str, aciklamalar: list[dict], ornek) -> None:
    """ornek: formun baslik hucresi; eklenen sayfalar onun rengini alir."""
    _neden_sayfasi(wb, aciklamalar, ornek)
    _bantla(wb)
    _yazdirma_alani(wb)
    wb.save(yol)


def _birlestir(kayit: dict, sutunlar: dict[str, str], ekle) -> dict:
    """Formda sutunu olmayan alani, hedef listesindeki ilk var olan metin sutununa ekler."""
    for alan, hedefler, etiket in ekle:
        hedef = next((x for x in hedefler if x in sutunlar), None)
        if hedef and alan not in sutunlar and (deger := kayit.pop(alan, None)):
            deger = _gun(deger) if isinstance(deger, datetime.date) else deger
            deger = deger[0] if isinstance(deger, tuple) else deger
            kayit[hedef] = f"{kayit.get(hedef) or ''} | {etiket}: {deger}".lstrip(" |")
    return kayit


def _satir_yaz(ws, baslik: int, sutunlar: dict[str, str], kayitlar: list[dict], etiket: str, yer: str,
               eksik: list[str], rapor_disi: tuple[str, ...] = ()) -> None:
    """Mantiksal alanli kayitlari basliklara yazar; yazilamayan her degeri eksik listesine ekler."""
    satirlar = []
    for k in kayitlar:
        satir = {sutunlar[a]: v for a, v in k.items() if a in sutunlar and v not in (None, "")}
        satir[sutunlar[etiket]] = f"{ETIKET}{satir.get(sutunlar[etiket], '')}".strip()
        satirlar.append(satir)
    yazilan, atlanan = form_doldur.yaz(ws, baslik, satirlar)
    for r, k, satir in zip(yazilan, kayitlar, satirlar):
        kayip = [(b, satir[b]) for b in satir if b in atlanan]
        kayip += [(a, v) for a, v in k.items() if a not in sutunlar and a not in rapor_disi and v not in (None, "")]
        for b, v in kayip:
            v = _gun(v) if isinstance(v, datetime.date) else v[0] if isinstance(v, tuple) else v
            eksik.append(f"{yer} / {ws.title}, satır {r}, sütun '{b}': {v}")
        for h in ws[r]:
            if isinstance(h.value, str) and not h.value.startswith("="):
                h.alignment = Alignment(wrap_text=True, vertical="top")
        if yukseklik := satir_yuksekligi(ws, r):
            ws.row_dimensions[r].height = yukseklik


# alan formda yoksa degerin eklenecegi alanlar ve metindeki adi
_DOF_EKLE = (
    ("surec", ("uygunsuzluk",), "Süreç"), ("sinif", ("uygunsuzluk",), "Sınıf"),
    ("madde", ("uygunsuzluk",), "Madde"),
    ("kok_neden_yontemi", ("kok_neden_analizi", "kok_neden"), "Yöntem"),
    ("benzer_aciklama", ("kok_neden_analizi", "kok_neden", "faaliyet"), "Benzer uygunsuzluk"),
    ("etkinlik_yontemi", ("faaliyet",), "Etkinlik yöntemi"),
    ("etkinlik_tarihi", ("faaliyet",), "Etkinlik tarihi"),
    ("etkinlik_sonucu", ("etkinlik_yontemi", "faaliyet"), "Etkinlik sonucu"),
    ("dogrulayan", ("faaliyet",), "Doğrulayan"),
    ("risk_no", ("faaliyet",), "Risk"), ("ys_degisikligi", ("faaliyet",), "Yönetim sistemi değişikliği"),
)


def _dof_yaz(ws, baslik: int, sutunlar: dict[str, str], s: dict, adlar: dict[str, str], yer: str,
             eksik: list[str]) -> None:
    bulgular = {b["no"]: b for b in s["bulgular"]}
    sutun = form_doldur.basliklar(ws, baslik)

    def liste(alan: str) -> bool:
        i = sutun.get(sutunlar.get(alan, ""))
        return bool(i) and form_doldur.secenekler(ws, f"{get_column_letter(i)}{baslik + 1}") is not None

    kayitlar = []
    for d in s["dofler"]:
        b = bulgular[d["bulgu_no"]]
        zincir = " → ".join(f"{i}) {n.rstrip('.')}" for i, n in enumerate(d["nedenler"], start=1))
        metin = f"{zincir}. Kök neden: {d['kok_neden']}"
        k = {
            **{a: d.get(a) for a in ("no", "duzeltme", "kok_neden_yontemi", "faaliyet", "etkinlik_yontemi",
                                     "etkinlik_sonucu", "risk_no", "ys_degisikligi", "durum")},
            **{a: _tarih(d[a]) if d.get(a) else None for a in ("acilis", "termin", "kapanis", "etkinlik_tarihi")},
            "kaynak": "İç tetkik", "surec": f"{b['surec']} {adlar[b['surec']]}", "uygunsuzluk": b["bulgu"],
            "sinif": _ES_ANLAM.get(b["sinif"], b["sinif"]),
            "madde": f"{surec.standart_adi(b['std'])} {b['madde']}",
            "sorumlu": d["sorumlu_rol"], "dogrulayan": d["dogrulayan_rol"]}
        if "kok_neden_analizi" in sutunlar:
            k["kok_neden_analizi"] = metin
            if "kok_neden_yontemi" not in sutunlar:
                k["kok_neden_analizi"] = f"{k.pop('kok_neden_yontemi')}: {metin}"
        else:
            k["kok_neden"] = metin
        if liste("benzer"):                      # Evet/Hayir sutunu: aciklama metin sutununa gider
            k["benzer"] = d.get("benzer_var_mi")
            k["benzer_aciklama"] = d["benzer"]
            if not k["benzer"]:
                eksik.append(f"{yer} / {ws.title}, sütun '{sutunlar['benzer']}': {d['benzer']}")
        else:
            k["benzer"] = d["benzer"]
            if "benzer" not in sutunlar:
                k["benzer_aciklama"] = k.pop("benzer")
        if "risk_guncellendi" in sutunlar:
            k["risk_guncellendi"] = "Evet" if d.get("risk_no") else "Hayır"
        if "etkinlik_sonucu" in sutunlar and not liste("etkinlik_sonucu"):   # serbest metin: hepsi birlikte
            parcalar = [k.pop("etkinlik_sonucu") or "Bekliyor"]
            for alan, ad in (("etkinlik_yontemi", "Yöntem"), ("etkinlik_tarihi", "Tarih"),
                             ("dogrulayan", "Doğrulayan")):
                if alan not in sutunlar and (v := k.pop(alan)):
                    parcalar.append(f"{ad}: {_gun(v) if isinstance(v, datetime.date) else v}")
            k["etkinlik_sonucu"] = "; ".join(parcalar)
        kayitlar.append(_birlestir(k, sutunlar, _DOF_EKLE))
    _satir_yaz(ws, baslik, sutunlar, kayitlar, "uygunsuzluk", yer, eksik)


def _program_kayitlari(s: dict, std: str, adlar: dict[str, str], sahipler: dict[str, str]) -> list[dict]:
    """Standarttan sorusu olan her oturum bir satir; bulgu sayisi yalniz o oturumun o standarttaki bulgulari."""
    t = s["tetkik"]
    tarih = _tarih(t["tarih"])
    siniflar = {b["no"]: b["sinif"] for b in s["bulgular"]}
    kayitlar = []
    for o in t["oturumlar"]:
        sorular = [q for q in o["sorular"] if q["std"] == std]
        if not sorular:
            continue
        bulgular = [siniflar[no] for no in {q["bulgu_no"] for q in sorular if q.get("bulgu_no")}]
        ad = f"{o['surec']} {adlar[o['surec']]}"
        kayitlar.append({
            "no": t["no"], "donem": str(s["donem"]), "surec": ad, "kapsam": ad, "birim": sahipler[o["surec"]],
            "kriter": f"{surec.standart_adi(std)}: " + ", ".join(dict.fromkeys(q["madde"] for q in sorular)),
            "bas_tetkikci": t["bas_tetkikci_rol"], "tetkikci": o["tetkikci_rol"], "planlanan": tarih,
            "gerceklesen": tarih, f"ay_{tarih.month}": "G", "rapor_no": t["no"], "durum": "Tamamlandı",
            "bulgu_sayisi": "/".join(str(bulgular.count(x)) for x in ("Majör", "Minör", "Gözlem"))})
    return kayitlar


_BULGU = ["Bulgu No", "Sınıf", "Süreç", "Standart", "Madde", "Şart", "Bulgu", "Kanıt", "DÖF No"]
_SORU = ["No", "Süreç", "Tetkikçi", "Standart", "Madde", "Soru", "Görülen Kanıt", "Sonuç", "Bulgu No"]
# soru listesi: mantiksal alan → formda gorulebilecek basliklar
_SORU_BASLIKLARI = {
    "no": ("No",), "surec": ("Süreç",), "tetkikci": ("Tetkikçi",), "standart": ("Standart",), "madde": ("Madde",),
    "std_madde": ("Standart ve madde",), "soru": ("Soru",), "istenen": ("İstenecek kanıt", "Beklenen Kanıt"),
    "kanit": ("Görülen Kanıt",), "sonuc": ("Sonuç",), "bulgu_no": ("Bulgu No",), "not": ("Tetkikçi notu",)}
_SORU_EKLE = (("tetkikci", ("not",), "Tetkikçi"), ("kanit", ("not",), "Görülen kanıt"),
              ("bulgu_no", ("not",), "Bulgu"))


def _kayit_nesnesi(profil: dict, kod: str, ad: str, tarih: str, logo: str | None) -> YSKayit:
    """kod bossa (form sette yok) dosya yol gosterici olarak uretilir; sette olmayan koda atif yapilmaz."""
    return YSKayit(kurulus=profil["firma"]["unvan"], ad=ad, kod=kod, tarih=tarih, logo=logo,
                   standart=standart_yilli(profil.get("standartlar") or []), palet=ys_kimlik.profil_paleti(profil))


def _tetkik_bilgisi(ws, s: dict, adlar: dict[str, str], sahipler: dict[str, str]) -> None:
    """Alan/Bilgi sayfasi: alan adinin basina gore doldurulur, senaryoda karsiligi olmayan bos kalir."""
    bulunan = form_doldur.baslik_bul(ws, ("Alan", "Bilgi"))
    if not bulunan or not {"Alan", "Bilgi"} <= set(bulunan[1]):
        return
    baslik, sutun = bulunan
    form_doldur.temizle(ws, baslik, ["Bilgi"])
    t = s["tetkik"]
    sorular = [q for o in t["oturumlar"] for q in o["sorular"]]
    uygunsuz = [b for b in s["bulgular"] if b["sinif"] != "Gözlem"]
    degerler = (
        ("rapor no", t["no"]), ("tetkik tarihi", _gun(_tarih(t["tarih"]))),
        ("tetkik edilen", "; ".join(f"{o['surec']} {adlar[o['surec']]} — {sahipler[o['surec']]}"
                                    for o in t["oturumlar"])),
        ("tetkikçi bu", "Hayır"),
        ("tetkikçi", ", ".join(dict.fromkeys(o["tetkikci_rol"] for o in t["oturumlar"]))),
        ("kapsam", ", ".join(dict.fromkeys(f"{surec.standart_adi(q['std'])} {q['madde']}" for q in sorular))),
        ("uygunsuzluk sayısı", f"{len(uygunsuz)}: " + ", ".join(b["dof_no"] for b in uygunsuz)),
        ("genel sonuç", ", ".join(f"{x} {sum(b['sinif'] == x for b in s['bulgular'])}"
                                  for x in ("Majör", "Minör", "Gözlem"))),
    )
    for r, d in form_doldur.oku(ws, baslik):
        alan = hafiza._tr_lower(str(d.get("Alan") or ""))
        if deger := next((v for onek, v in degerler if alan.startswith(onek)), None):
            ws.cell(r, sutun["Bilgi"]).value = ETIKET + deger


def _soru_listesi(s: dict, profil: dict, kod: str, logo: str | None, yol: str, asil: str | None,
                  adlar: dict[str, str], sahipler: dict[str, str], eksik: list[str]) -> None:
    t = s["tetkik"]
    maddeler = {std: {m["no"]: m for m in madde_matrisi.maddeler_yukle(std, v)}
                for std, v in _standartlar(profil).items()}
    sorular = [{"no": f"{t['no']}/{i}", "surec": f"{o['surec']} {adlar[o['surec']]}", "tetkikci": o["tetkikci_rol"],
                "standart": surec.standart_adi(q["std"]), "madde": q["madde"],
                "std_madde": f"{surec.standart_adi(q['std'])}: {q['madde']}", "soru": q["soru"],
                "istenen": maddeler[q["std"]][q["madde"]]["kanit"], "kanit": q["kanit"],
                "sonuc": _ES_ANLAM.get(q["sonuc"], q["sonuc"]), "bulgu_no": q.get("bulgu_no")}
               for i, (o, q) in enumerate(((o, q) for o in t["oturumlar"] for q in o["sorular"]), start=1)]
    bulgular = [dict(zip(_BULGU, (b["no"], _ES_ANLAM.get(b["sinif"], b["sinif"]),
                                  f"{b['surec']} {adlar[b['surec']]}", surec.standart_adi(b["std"]), b["madde"],
                                  b["sart"], b["bulgu"], b["kanit"], b.get("dof_no")))) for b in s["bulgular"]]
    wb = load_workbook(asil) if asil else None
    hedefler: dict[str, tuple] = {}
    for ws in wb.worksheets if wb else ():
        for ad, aranan in (("soru", ("Soru", "Sonuç")), ("bulgu", ("Bulgu No", "Bulgu", "Sınıf"))):
            bulunan = form_doldur.baslik_bul(ws, aranan)
            if bulunan and set(aranan) <= set(bulunan[1]):
                hedefler.setdefault(ad, (ws, bulunan[0]))
    if "soru" not in hedefler:      # set formu yok veya basliklari taninmiyor: ornek form uretilir
        k = _kayit_nesnesi(profil, kod, FR02[1], t["tarih"], logo)
        k.bilgi_sayfasi(aciklama=f"{t['no']} numaralı iç tetkikin soruları ve bulguları. Tetkik tarihi "
                                 f"{_gun(_tarih(t['tarih']))}, baş tetkikçi: {t['bas_tetkikci_rol']}.")
        k.sayfa("Sorular", _SORU, genislikler=[14, 22, 20, 14, 9, 40, 36, 10, 12], bos_satir=len(sorular),
                listeler={"Sonuç": SONUCLAR})
        k.sayfa("Bulgular", _BULGU, genislikler=[13, 9, 22, 14, 9, 30, 40, 30, 13], bos_satir=len(bulgular))
        k.kaydet(yol)
        wb = load_workbook(yol)
        hedefler = {"soru": (wb["Sorular"], 4), "bulgu": (wb["Bulgular"], 4)}
    yeni = "bulgu" not in hedefler
    if yeni:
        ws = wb.create_sheet("Bulgular (örnek)")
        ws["A1"], ws["A1"].font = ws.title, Font(bold=True, size=14)
        for i, (b, genislik) in enumerate(zip(_BULGU, (13, 18, 22, 14, 9, 30, 40, 30, 13)), start=1):
            ws.cell(4, i, b)
            ws.column_dimensions[get_column_letter(i)].width = genislik
        hedefler["bulgu"] = (ws, 4)
    _temizle_kitap(wb, {hedefler["soru"][0].title, hedefler["bulgu"][0].title, "Tetkik Bilgisi"})

    ws, satir = hedefler["soru"]
    var = form_doldur.basliklar(ws, satir)
    sutunlar = {a: next(x for x in adaylar if x in var) for a, adaylar in _SORU_BASLIKLARI.items()
                if any(x in var for x in adaylar)}
    for k in sorular:            # ayni bilginin iki yazimi: formdaki hangisiyse o
        for fazla in (("standart", "madde") if "std_madde" in sutunlar else ("std_madde",)):
            k.pop(fazla)
        _birlestir(k, sutunlar, _SORU_EKLE)
    form_doldur.temizle(ws, satir)
    _satir_yaz(ws, satir, sutunlar, sorular, "soru", os.path.basename(yol), eksik,
               rapor_disi=("no", "surec", "istenen"))
    ws, satir = hedefler["bulgu"]
    form_doldur.temizle(ws, satir)
    _satir_yaz(ws, satir, {b: b for b in form_doldur.basliklar(ws, satir) if b in _BULGU}
               | {"Bulgu": "Bulgu"}, bulgular, "Bulgu", os.path.basename(yol), eksik)
    if "Tetkik Bilgisi" in wb.sheetnames:
        _tetkik_bilgisi(wb["Tetkik Bilgisi"], s, adlar, sahipler)
    soru_ws, soru_satiri = hedefler["soru"]
    baslik = soru_ws.cell(soru_satiri, 1)
    if yeni:
        _tablo_bicimle(hedefler["bulgu"][0], baslik)
    _ornek_kaydet(wb, yol, s["aciklamalar"]["tetkik"], baslik)


def _kpi_dosyasi(s: dict, profil: dict, surecler: list[dict], logo: str | None, yol: str) -> None:
    """Set dosyasi kopyalanmaz: yalniz senaryo sureclerinin gostergeleriyle temiz dosya uretilir."""
    donem = s["donem"]
    olculen = {o["kpi_no"] for o in s["kpi_olcumleri"]}
    secili = [x for x in surecler if x["no"] in s["surecler"] or olculen & {k["no"] for k in x["kpi"]}]
    kpi_takip.uret(profil, secili, yol, donem, logo)
    wb = load_workbook(yol)
    olcum, tanim = wb[f"Ölçüm {donem}"], wb["Tanımlar"]
    satirlar = {str(d.get("KPI No")).strip(): r for r, d in form_doldur.oku(olcum, 4) if d.get("KPI No")}
    aylar, sutun = form_doldur.basliklar(olcum, 4), form_doldur.basliklar(tanim, 4)
    for o in s["kpi_olcumleri"]:
        for ay, deger in o["degerler"].items():
            olcum.cell(satirlar[o["kpi_no"]], aylar[kpi_takip.AYLAR[int(ay) - 1]]).value = deger
    for no, r in satirlar.items():
        olcum.cell(r, aylar["KPI No"]).value = f"ÖRN-{no}"
    for r, d in form_doldur.oku(tanim, 4):
        if d.get("KPI No"):
            h = tanim.cell(r, sutun["Gösterge"])
            h.value = f"{ETIKET}{h.value}"
    _temizle_kitap(wb, set(wb.sheetnames))
    _ornek_kaydet(wb, yol, s["aciklamalar"]["kpi"], tanim["A4"])


def _belge(profil: dict, kod: str, ad: str, tarih: str, bolumler: list, yol: str, logo: str | None,
           bant: bool = False) -> None:
    # kod bossa (form sette yok) belge yol gosterici sayilir ve sette olmayan koda atif yapilmaz
    k = Kimlik(kurulus=profil["firma"]["unvan"], ad=ad, kod=kod, tarih=tarih,
               standart=standart_yilli(profil.get("standartlar") or []), tur="kodlu" if kod else "yol_gosterici")
    kw: dict = {"tema": ys_kimlik.docx_temasi(ys_kimlik.profil_paleti(profil))}
    if logo:
        kw["logo"] = logo
    d = standart_belge(k, bolumler, saha=True, **kw)
    if not kod:     # yol gosterici notu kayit ornegine ait degildir ve taramada "NOT:" uyarisi verir
        for p in [p for p in d.doc.paragraphs if p.text.startswith("NOT:")]:
            p._element.getparent().remove(p._element)
    if bant:
        for bolum in d.doc.sections:
            ustler = [bolum.header]
            if bolum.different_first_page_header_footer:
                ustler.append(bolum.first_page_header)
            for ust in ustler:
                run = ust.add_paragraph().add_run(BANT)
                run.bold, run.font.color.rgb = True, RGBColor(0xC0, 0x00, 0x00)
    d.kaydet(yol)


def _ygg_tutanagi(s: dict, profil: dict, kod: str, logo: str | None, yol: str) -> None:
    y = s["ygg"]
    e = lambda x: ETIKET + x  # noqa: E731
    kurum = profil["firma"].get("kisa_ad") or profil["firma"]["unvan"]
    bolumler = [
        ("h1", "1. Toplantı bilgisi"),
        ("p", f"Aşağıdaki toplantı {kurum} için kurgulanmış bir örnektir."),
        ("tablo", (["Alan", "Bilgi"], [[e("Toplantı No"), y["no"]], [e("Tarih"), _gun(_tarih(y["tarih"]))]])),
        ("h1", "2. Katılımcılar"),
        ("tablo", (["Unvan", "İmza"], [[e(r), ""] for r in y["katilimci_roller"]])),
        ("h1", "3. Girdiler"),
        ("p", f"Her girdi {kurum} kayıtlarındaki bir numaraya veya kaynağa dayanır."),
        ("tablo", (["Girdi", "Madde", "Özet", "Kaynak"],
                   [[e(g["baslik"]), ", ".join(f"{surec.standart_adi(m['std'])} {m['madde']}" for m in g["maddeler"]),
                     g["ozet"], g["kaynak"]] for g in y["girdiler"]], [3.5, 3.3, 7.0, 3.0])),
        ("h1", "4. Kararlar"),
        ("tablo", (["Karar No", "Karar", "Dayanak", "Sorumlu", "Termin", "Kaynak İhtiyacı"],
                   [[e(k["no"]), k["karar"], ", ".join(k["dayanak"]), k["sorumlu_rol"], _gun(_tarih(k["termin"])),
                     k["kaynak_ihtiyaci"]] for k in y["kararlar"]], [2.4, 5.0, 2.6, 2.6, 2.0, 2.2])),
        ("h1", "5. Neden böyle yazıldı"),
        ("p", f"{kurum} tutanağını yazarken soldaki yerine ortadaki biçimi kullanın."),
        ("tablo", (["Zayıf yazım", "Güçlü yazım", "Neden"],
                   [[e(a["zayif"]), a["guclu"], a["neden"]] for a in s["aciklamalar"]["ygg"]])),
    ]
    _belge(profil, kod, FR03[1], y["tarih"], bolumler, yol, logo, bant=True)


def _yerlestir(a, ad_klasor: str, uretecler: dict[str, Any], uzerine: bool) -> None:
    """Once hepsini gecici klasorde uretir; biri bile basarisizsa hedefte hicbir sey degismez."""
    hedef_klasor = os.path.join(a.proje, ad_klasor)
    hedefler = {ad: os.path.join(hedef_klasor, ad) for ad in uretecler}
    gercek = lambda x: os.path.normcase(os.path.realpath(x))  # noqa: E731
    hedef, set_dizini = gercek(hedef_klasor), gercek(a.set_dizini)
    if hedef == set_dizini or hedef.startswith(set_dizini.rstrip(os.sep) + os.sep):
        neden = ("--set proje kökünü gösteriyor" if set_dizini == gercek(a.proje)
                 else "hedef klasör set klasörünün içinde")
        raise Hata(f"{ad_klasor} yazılmadı: {neden}; örnek ve hazırlık dosyaları set klasörüne giremez. "
                   "--set ile yalnız teslim edilen set klasörünü verin.")
    kavsak = getattr(os.path, "isjunction", lambda _: False)
    if bag := [x for x in (hedef_klasor, *hedefler.values()) if os.path.islink(x) or kavsak(x)]:
        raise Hata("Hedef sembolik bağ, yazılmadı: " + ", ".join(bag))
    var = [ad for ad, yol in hedefler.items() if os.path.exists(yol)]
    if var and not uzerine:
        raise Hata("Dosya zaten var, üzerine yazılmadı: " + ", ".join(var))
    # gecici klasor hedefle ayni diskte: os.replace tek adimda tasir
    with tempfile.TemporaryDirectory(dir=a.proje, prefix=".surdurme-") as gecici:
        for ad, uret in uretecler.items():
            uret(os.path.join(gecici, ad))
        yeni_klasor = not os.path.isdir(hedef_klasor)
        os.makedirs(hedef_klasor, exist_ok=True)
        yedek = os.path.join(gecici, "eski")
        os.mkdir(yedek)
        yedeklenen, konan = [], []
        try:
            for ad, yol in hedefler.items():
                if os.path.exists(yol):
                    os.replace(yol, os.path.join(yedek, ad))
                    yedeklenen.append(ad)
                os.replace(os.path.join(gecici, ad), yol)
                konan.append(ad)
        except BaseException:
            for ad in konan:
                os.remove(hedefler[ad])
            for ad in yedeklenen:
                os.replace(os.path.join(yedek, ad), hedefler[ad])
            if yeni_klasor:
                os.rmdir(hedef_klasor)
            raise
    for yol in hedefler.values():
        print(f"TAMAM: {yol}")


def _program_dosyasi(s: dict, asil: str, form: dict, kayitlar: list[dict], yol: str, eksik: list[str]) -> None:
    wb = load_workbook(asil)
    ws = wb[form["sayfa"]] if form["sayfa"] in wb.sheetnames else None
    bulunan = ws and form_doldur.baslik_bul(ws, list(form["sutunlar"].values()))
    if not bulunan or not {form["sutunlar"]["surec"], form["sutunlar"]["tetkikci"]} <= set(bulunan[1]):
        raise Hata(f"{os.path.basename(asil)}: tetkik programı sayfası ('{form['sayfa']}') veya sütun başlıkları "
                   "tanınmadı")
    _temizle_kitap(wb, {form["sayfa"]})
    form_doldur.temizle(ws, bulunan[0])        # hazir ve gercek satirlar ornege tasinmaz
    ilgili = [{a: v for a, v in k.items() if a in form["sutunlar"]} for k in kayitlar]
    _satir_yaz(ws, bulunan[0], form["sutunlar"], ilgili, "surec", os.path.basename(yol), eksik)
    _ornek_kaydet(wb, yol, s["aciklamalar"]["tetkik"], ws.cell(bulunan[0], 1))


def ornek(a) -> int:
    profil, surecler = _proje(a.proje)
    s = _json_oku(os.path.join(a.proje, "00_HAFIZA", "ornek_senaryo.json"), "00_HAFIZA/ornek_senaryo.json")
    if hatalar := dogrula(s, profil, surecler):
        raise Hata("\n".join(hatalar))
    dizin = hafiza.belge_dizini(a.set_dizini)
    logo = hafiza.profil_yolu_coz((profil.get("kurumsal_kimlik") or {}).get("logo"), a.proje)
    logo = logo if logo and os.path.isfile(logo) else None
    adlar = {x["no"]: x["ad"] for x in surecler}
    sahipler = {x["no"]: x["sahip_rol"] for x in surecler}
    esleme = _esleme()
    eksik: list[str] = []
    uretecler: dict[str, Any] = {}

    def ornek_adi(kod: str, varsayilan: str) -> tuple[str, str | None]:
        asil = dizin.get(kod)
        return f"ÖRNEK - {os.path.basename(asil) if asil else varsayilan}", asil

    dof_kodlari = sorted({v["dof"]["kod"] for k, v in esleme.items() if k in _standartlar(profil)})
    for kod in dof_kodlari:
        if kod not in dizin or not dizin[kod].lower().endswith((".xlsx", ".xlsm")):
            print(f"DÖF örneği üretilmedi: sette Excel biçiminde {kod} formu yok")
            continue

        def dof_uret(yol: str, asil: str = dizin[kod]) -> None:
            wb = load_workbook(asil)
            bulunan = _dof_formu(wb, profil)
            if not bulunan:
                raise Hata(f"{os.path.basename(asil)}: DÖF sayfası veya sütun başlıkları tanınmadı")
            form, baslik = bulunan
            _temizle_kitap(wb, {form["sayfa"], "Özet"})
            ws = wb[form["sayfa"]]
            form_doldur.temizle(ws, baslik)
            _dof_yaz(ws, baslik, form["sutunlar"], s, adlar, os.path.basename(yol), eksik)
            _okunur_gorunum(wb, ws, baslik, len(s["dofler"]))
            _ornek_kaydet(wb, yol, s["aciklamalar"]["dof"], ws.cell(baslik, 1))
        uretecler[ornek_adi(kod, "")[0]] = dof_uret

    program_kodlari = set()
    for std in _standartlar(profil):
        kayit = esleme.get(std) or {}
        form = kayit.get("tetkik_programi")
        if not form:
            print(f"Tetkik programı üretilmedi ({std}): {kayit.get('tetkik_programi_notu') or 'eşlemede yok'}")
            continue
        program_kodlari.add(form["kod"])
        kayitlar = _program_kayitlari(s, std, adlar, sahipler)
        if form["kod"] not in dizin:
            print(f"Tetkik programı üretilmedi ({std}): sette {form['kod']} dosyası yok")
        elif not kayitlar:
            print(f"Tetkik programı üretilmedi ({std}): senaryoda bu standarttan soru yok")
        else:
            uretecler[ornek_adi(form["kod"], "")[0]] = (
                lambda yol, asil=dizin[form["kod"]], form=form, kayitlar=kayitlar:
                _program_dosyasi(s, asil, form, kayitlar, yol, eksik))
    for kod, asil in sorted(dizin.items()):
        ad = os.path.basename(asil)
        if "tetkik programı" in hafiza._tr_lower(ad) and kod not in program_kodlari:
            print(f"Tanınmayan tetkik programı, örneği üretilmedi: {ad}")

    ad, asil = ornek_adi(FR02[0], f"{FR02[0]} {FR02[1]}.xlsx")
    if asil and not asil.lower().endswith(".xlsx"):
        ad, asil = f"ÖRNEK - {FR02[0]} {FR02[1]}.xlsx", None
    uretecler[ad] = lambda yol, asil=asil: _soru_listesi(s, profil, FR02[0] if asil else "", logo, yol, asil,
                                                         adlar, sahipler, eksik)
    ad = os.path.splitext(ornek_adi(kpi_takip.KOD, f"{kpi_takip.KOD} {kpi_takip.AD}.xlsx")[0])[0] + ".xlsx"
    uretecler[ad] = lambda yol: _kpi_dosyasi(s, profil, surecler, logo, yol)
    ad, asil = ornek_adi(FR03[0], f"{FR03[0]} {FR03[1]}.docx")
    ad = os.path.splitext(ad)[0] + ".docx"
    uretecler[ad] = lambda yol, kod=FR03[0] if asil else "": _ygg_tutanagi(s, profil, kod, logo, yol)
    _yerlestir(a, "05_ORNEKLER", uretecler, a.uzerine_yaz)
    if eksik:
        print("\nElle tamamlanacak alanlar (formda karşılığı yok veya değer listede değil):")
        for x in eksik:
            print(f"- {x}")
    return 3 if eksik else 0


# ------------------------------------------------------------------ hazirlik
def _hazir_sorular(profil: dict, surecler: list[dict], yol: str, bugun: datetime.date) -> None:
    satirlar = [x for x in madde_matrisi.matris_kur(profil, surecler) if x["durum"] != "Uygulanamaz"]
    k = _kayit_nesnesi(profil, "", "İç Tetkik Soru Listesi", bugun.isoformat(), None)
    k.bilgi_sayfasi(aciklama="İç tetkikte sorulacak sorular. Kanıt, sonuç ve bulgu alanlarını tetkikçi tetkik "
                             "sırasında doldurur.")
    basliklar = ["No", "Süreç", "Süreç sahibi", "Standart", "Madde", "Soru", "Beklenen Kanıt", "Tetkikçi",
                 "Görülen Kanıt", "Sonuç", "Bulgu No"]
    k.sayfa("Sorular", basliklar, genislikler=[6, 22, 20, 18, 9, 48, 34, 18, 30, 10, 12],
            bos_satir=len(satirlar), listeler={"Sonuç": SONUCLAR})
    k.degerleri_yaz("Sorular", [
        [i, ", ".join(x["surec"]) or "Yönetim sistemi geneli", x["sorumlu"], x["standart"], x["madde"],
         f"{x['ad']}: " + ("; ".join(x["nasil"]) + ". Bu nasıl uygulanıyor? Kaydı gösterin." if x["nasil"]
                           else "Bu şart nasıl karşılanıyor? Kaydı gösterin."), x["beklenen_kanit"]]
        for i, x in enumerate(satirlar, start=1)])
    k.kaydet(yol)


def _hazir_ygg(a, profil: dict, surecler: list[dict], yol: str) -> None:
    r = _topla(a.proje, a.set_dizini, profil, surecler, a.bugun)
    maddeler = [f"{surec.standart_adi(std)} {no}" for std, v in _standartlar(profil).items()
                for no in _ygg_maddeleri(madde_matrisi.maddeler_yukle(std, v))]
    toplantida = ["Toplantıda doldurulur."]
    girdiler = (("Önceki gözden geçirme kararlarının durumu", toplantida),
                ("İç ve dış hususlar, ilgili tarafların beklentileri", toplantida),
                ("Düzeltici faaliyetler", r["dof"]), ("Hedef dışı göstergeler", r["hedef"]),
                ("Ölçülmemiş göstergeler", r["olcum"]), ("İç tetkik ve gözden geçirme tarihleri", r["eski"]),
                ("Tetkik sonuçları", toplantida), ("İlgili taraf geri bildirimleri", toplantida),
                ("Riskler ve fırsatlar", toplantida), ("İyileştirme fırsatları", toplantida),
                ("Okunamayan dosyalar", r["okunamayan"]))
    bolumler: list = [("p", f"Hazırlanma tarihi: {_gun(a.bugun)}. Gözden geçirme maddeleri: {', '.join(maddeler)}."),
                      ("h1", "1. Girdiler")]
    for baslik, liste in girdiler:
        bolumler += [("h2", baslik), ("madde", liste or ["Kayıt yok."])]
    bolumler += [("h1", "2. Kararlar"),
                 ("tablo", (["Karar No", "Karar", "Sorumlu", "Termin", "Kaynak İhtiyacı"],
                            [[""] * 5 for _ in range(5)], [2.4, 6.4, 3.0, 2.2, 2.8])),
                 ("h1", "3. Sonuç"),
                 ("tablo", (["Değerlendirme", "Sonuç"],
                            [[x, ""] for x in ("Sistem amacına uygun mu?", "Sistem yeterli mi?",
                                               "Sistem etkin mi?")]))]
    _belge(profil, "", "Yönetimin Gözden Geçirme Girdi Dosyası", a.bugun.isoformat(), bolumler, yol, None)


def hazirlik(a) -> None:
    profil, surecler = _proje(a.proje)
    if a.tur == "tetkik":
        uretecler = {"İç Tetkik Soru Listesi.xlsx": lambda y: _hazir_sorular(profil, surecler, y, a.bugun)}
    else:
        uretecler = {"YGG Girdi Dosyası.docx": lambda y: _hazir_ygg(a, profil, surecler, y)}
    _yerlestir(a, "06_HAZIRLIK", uretecler, False)


# ------------------------------------------------------------------ komut satiri
class _ArgParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        print(f"HATA: {message}", file=sys.stderr)
        raise SystemExit(1)


def _bugun(metin: str) -> datetime.date:
    try:
        return datetime.date.fromisoformat(metin)
    except ValueError:
        raise argparse.ArgumentTypeError(f"tarih YYYY-AA-GG olmalı: {metin}") from None


def _argumanlar(argv: list[str] | None) -> argparse.Namespace:
    ap = _ArgParser(description="Yönetim sistemi setini sürdürür: durum, takvim, örnek kayıt ve hazırlık.")
    alt = ap.add_subparsers(dest="komut", required=True, parser_class=_ArgParser)
    for komut, islev in (("durum", durum), ("takvim", takvim), ("ornek", ornek), ("hazirlik", hazirlik)):
        p = alt.add_parser(komut)
        p.set_defaults(islev=islev)
        p.add_argument("--proje", required=True, help="Proje klasörü (00_HAFIZA burada)")
        if komut != "takvim":
            p.add_argument("--set", required=True, dest="set_dizini", help="Teslim edilen set klasörü")
        if komut != "ornek":
            p.add_argument("--bugun", type=_bugun, default=datetime.date.today())
        else:
            p.add_argument("--uzerine-yaz", action="store_true", help="Var olan örnek dosyaların üzerine yaz")
        if komut == "hazirlik":
            p.add_argument("--tur", required=True, choices=("ygg", "tetkik"))
    a = ap.parse_args(argv)
    for alan in ("proje", "set_dizini"):
        if getattr(a, alan, None) is not None and not os.path.isdir(getattr(a, alan)):
            ap.error(f"klasör yok: {getattr(a, alan)}")
    return a


def main(argv: list[str] | None = None) -> int:
    hafiza._utf8_konsol()
    try:
        a = _argumanlar(argv)
    except SystemExit as exc:
        return exc.code or 0
    try:
        return a.islev(a) or 0
    except (Hata, OSError, ValueError, KeyError) as exc:
        for satir in str(exc).splitlines():
            print(f"HATA: {satir}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
