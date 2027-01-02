#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gap_analizi.py — Madde bazli GAP analizi: taslak, denetim, Excel tablosu, Word raporu, plana aktarma.

Satirlar <proje>/00_HAFIZA/gap.json dosyasindadir. Kaynaklar: on bilgi cevaplari (on_bilgi.json), tamamlanmis
surec kartlari (00_HAFIZA/surecler/SR-NN.json) ve mevcut belge kararlari (00_HAFIZA/mevcut_belgeler.json, liste):
    {"dosya", "kod", "maddeler": ["iso-9001:8.3"], "karar": "Koru | Revize et | Birleştir | İptal önerisi",
     "gerekce", "yeni_kod", "oncelik", "okundu": true|false}
Yalniz okunmus belge dayanak olur. Elle degistirilen satir ("elle": true) yeniden taslakta korunur.

Kullanim:
    python gap_analizi.py taslak  --proje <klasor>
    python gap_analizi.py dogrula --proje <klasor>
    python gap_analizi.py tablo   --proje <klasor>
    python gap_analizi.py rapor   --proje <klasor>
    python gap_analizi.py plan    --proje <klasor> [--uygula]

Cikis kodlari: 0 tamam, 1 kullanim hatasi, 2 ret
"""
from __future__ import annotations

import datetime
import hashlib
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import PatternFill

_BU_KLASOR = os.path.dirname(os.path.abspath(__file__))
if _BU_KLASOR not in sys.path:
    sys.path.insert(0, _BU_KLASOR)

import hafiza  # noqa: E402
import madde_matrisi
import on_bilgi
import soru_bankasi
import surec
import ys_kimlik
from ys_docx import Kimlik, standart_belge
from ys_xlsx import GRI, ILK_VERI, KIRMIZI, SARI, YESIL, YSKayit, standart_yilli

DOSYA = os.path.join("00_HAFIZA", "gap.json")
BELGE_DOSYASI = os.path.join("00_HAFIZA", "mevcut_belgeler.json")
BILINMIYOR = "Değerlendirilmedi"
DURUMLAR = ("Var", "Kısmen", "Yok", "Uygulanmaz", BILINMIYOR)
GORULDU, BEYAN = "belge görüldü", "firma beyanı"
ONCELIKLER = ("Yasal risk", "Büyük uygunsuzluk adayı", "Doküman kontrolü", "Biçim")
KARARLAR = ("Koru", "Revize et", "Birleştir", "İptal önerisi")
ALANLAR = ("std", "surum", "madde", "ad", "durum", "dayanak", "kanit", "eksik", "yapilacak", "dokuman", "oncelik",
           "sorumlu", "gerekce")
UYARI = "Bu çalışma belgelendirme denetimi yerine geçmez."
_ACIK = ("Yok", "Kısmen")
_BEYAN_TURLERI = ("tablo", "metin", "dosya")      # secim, sayi ve tarih baglam bilgisidir, uygulama beyani degil
_RENKLER = {"Var": YESIL, "Kısmen": SARI, "Yok": KIRMIZI, "Uygulanmaz": GRI}
_EN_COK_EKSIK, _EN_COK_SATIR = 10, 15


def _metin(deger: Any) -> str:
    return deger.strip() if isinstance(deger, str) else ""


def _standartlar(profil: dict[str, Any]) -> dict[str, str]:
    stdler = madde_matrisi._standartlar(profil)
    if not stdler:
        raise ValueError("Profilde standart yok")
    return stdler


# ---------------------------------------------------------------- kaynaklar

def _belgeler(proje: str | os.PathLike[str], stdler: dict[str, str]) -> list[dict[str, Any]]:
    """Mevcut belge kararlari; her kayda kapsadigi (std, madde) listesi 'atiflar' olarak eklenir."""
    yol = Path(proje) / BELGE_DOSYASI
    if not yol.is_file():
        return []
    try:
        liste = json.loads(yol.read_text(encoding="utf-8-sig"))
    except ValueError as exc:
        raise ValueError(f"{BELGE_DOSYASI} okunamadı: {exc}") from exc
    if not isinstance(liste, list) or not all(isinstance(b, dict) for b in liste):
        raise ValueError(f"{BELGE_DOSYASI}: belge nesnelerinden oluşan liste olmalı")
    nolar = {s: [m["no"] for m in madde_matrisi.maddeler_yukle(s, v)] for s, v in stdler.items()}
    hatalar, sonuc = [], []
    for i, b in enumerate(liste, start=1):
        ad = _metin(b.get("dosya"))
        if re.match(r"([A-Za-z]:)?[\\/]", ad):      # tam yolda kullanici adi bulunur
            ad = re.split(r"[\\/]", ad)[-1]
        yer = f"{i}. belge ({ad or 'adsız'})"
        if not ad:
            hatalar.append(f"{yer}: dosya boş")
        okundu = b.get("okundu") is True
        karar = b.get("karar") or ""                          # okunamayan belgede karar bos olabilir
        if karar not in KARARLAR and (okundu or karar):
            hatalar.append(f"{yer}: karar şunlardan biri olmalı: {', '.join(KARARLAR)}")
        if b.get("oncelik") not in (None, "", *ONCELIKLER):
            hatalar.append(f"{yer}: oncelik şunlardan biri olmalı: {', '.join(ONCELIKLER)}")
        for alan, beklenen in (
            ("yol", str), ("ozet", str), ("revizyon", str),
            ("yontem", str), ("hedef", str),
        ):
            if alan in b and b[alan] is not None and not isinstance(b[alan], beklenen):
                hatalar.append(f"{yer}: {alan} metin olmalı")
        yontem = b.get("yontem")
        if yontem not in (None, "", "koru", "yerinde", "yeniden", "iptal"):
            hatalar.append(f"{yer}: yontem koru, yerinde, yeniden veya iptal olmalı")
        if yontem == "yerinde" and os.path.splitext(ad)[1].lower() != ".docx":
            hatalar.append(f"{yer}: yerinde yöntem yalnız .docx belgesi için geçerli")
        hedef = b.get("hedef")
        if hedef not in (None, ""):
            if not isinstance(hedef, str) or not hafiza.DOKUMAN_KOD_RE.fullmatch(hedef.strip()):
                hatalar.append(f"{yer}: hedef DOKUMAN_KOD_RE biçiminde olmalı")
        atiflar: list[tuple[str, str]] = []
        maddeler = b.get("maddeler") or []
        if not isinstance(maddeler, list):
            hatalar.append(f"{yer}: maddeler liste olmalı")
            maddeler = []
        for atif in maddeler:
            std, _, no = str(atif).partition(":")
            bulunan = madde_matrisi._eslesen(no, nolar.get(std, []))
            if not bulunan:
                hatalar.append(f"{yer}: '{atif}' projenin standartlarında geçerli bir madde değil")
            atiflar += [(std, n) for n in bulunan]
        sonuc.append({**b, "dosya": on_bilgi._temizle(ad), "gerekce": on_bilgi._temizle(_metin(b.get("gerekce"))),
                      "yeni_kod": _metin(b.get("yeni_kod")), "karar": karar, "okundu": okundu, "atiflar": atiflar})
    if hatalar:
        raise ValueError("\n".join([f"{BELGE_DOSYASI}:", *hatalar]))
    return sonuc


def _sorular(stdler: dict[str, str], kayit: dict[str, Any]) -> dict[tuple[str, str], list[dict[str, Any]]]:
    """{(std, madde): "cevap" veya "yok" yaniti olan sorular}. 'bilmiyor' bilgi degildir."""
    nolar = {s: [m["no"] for m in madde_matrisi.maddeler_yukle(s, v)] for s, v in stdler.items()}
    banka, cevaplar = on_bilgi._banka(kayit), kayit.get("cevaplar") or {}
    sonuc: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for asama in soru_bankasi.ASAMALAR:
        for s in soru_bankasi.sec(banka, list(stdler), asama, cevaplar):
            cevap = cevaplar.get(s["no"]) or {}
            durum = cevap.get("durum")
            if durum not in ("cevap", "yok"):
                continue
            for atif in s["maddeler"]:
                std, _, no = atif.partition(":")
                for n in madde_matrisi._eslesen(no, nolar.get(std, [])):
                    sonuc.setdefault((std, n), []).append({**s, "durum": durum, "deger": cevap.get("deger")})
    return sonuc


def _kartlar(proje: str | os.PathLike[str], stdler: dict[str, str]) -> dict[tuple[str, str], list[dict[str, Any]]]:
    """{(std, madde): o maddede "nasil" yazan tamamlanmis surec kartlari}; taslak/ klasoru okunmaz."""
    nolar = {s: [m["no"] for m in madde_matrisi.maddeler_yukle(s, v)] for s, v in stdler.items()}
    sonuc: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for yol in sorted((Path(proje) / "00_HAFIZA" / "surecler").glob("SR-*.json")):
        try:
            s = surec.surec_oku(yol)
        except (OSError, ValueError) as exc:
            raise ValueError(f"{yol.name}: süreç kartı okunamadı: {exc}") from exc
        # kartin tamami degil, yalniz burada kullanilan alanlar denetlenir
        standart = s.get("standart") if isinstance(s, dict) else None
        if not (isinstance(s, dict) and all(_metin(s.get(a)) for a in ("ad", "kart", "sahip_rol"))
                and isinstance(standart, list)
                and all(isinstance(x, dict) and isinstance(x.get("maddeler"), list)
                        and isinstance(x.get("std"), str) for x in standart)):
            raise ValueError(f"{yol.name}: süreç kartı geçersiz: ad, kart, sahip_rol ve standart (maddeler "
                             "listesiyle) alanları dolu olmalı")
        for x in standart:
            for atif in x["maddeler"] if _metin(x.get("nasil")) else []:
                for n in madde_matrisi._eslesen(str(atif), nolar.get(x.get("std"), [])):
                    if s not in sonuc.setdefault((x["std"], n), []):
                        sonuc[x["std"], n].append(s)
    return sonuc


def _uygulama_kaniti(s: dict[str, Any]) -> bool:
    """Sayi, tarih ve olumsuz secim ("Hayır", "... yok") uygulamanin var oldugunu gostermez."""
    if s["tur"] in ("sayi", "tarih"):
        return False
    deger = _metin(s.get("deger"))
    return not (s["tur"] == "secenek" and (deger.startswith(("Hayır", "Yok", "Henüz")) or deger.endswith(" yok")))


def _satir(std: str, surum: str, m: dict[str, Any], belgeler: list[dict[str, Any]],
           sorular: list[dict[str, Any]], kartlar: list[dict[str, Any]], rol_disi: bool) -> dict[str, Any]:
    gorulen = [b for b in belgeler if b["okundu"] and b["karar"] != "İptal önerisi"]
    okunamayan = [b["dosya"] for b in belgeler if not b["okundu"]]
    dolu = [s for s in sorular if s["durum"] == "cevap" and _uygulama_kaniti(s)]
    beyan = [s for s in dolu if s["tur"] in _BEYAN_TURLERI]
    bos = [s for s in sorular if s["durum"] == "yok"]
    # "Bizde yok": varsa sorusunda is firmada yok demektir; dosya sorusunda yalniz o dosya yok demektir
    yok = [s for s in bos if not s.get("varsa") and s["tur"] != "dosya"]
    yok_notu = [f"Firma \"Bizde yok\" dedi ({s['no']}): {s['soru']}" for s in yok]
    diger_not = [f"Firma bu dosyanın olmadığını bildirdi ({s['no']}): {s['soru']}"
                 for s in bos if s["tur"] == "dosya" and not s.get("varsa")]
    kart_kaniti = [f"Süreç kartı: {s['ad']} ({s['kart']})" for s in kartlar]     # firma beyani; "Var" uretmez
    if any(s.get("varsa") for s in bos) and not (yok or beyan or kartlar):
        diger_not.append("Firma bu işin olmadığını bildirdi; maddenin uygulanıp uygulanmadığına karar verin.")
    x = {"std": std, "surum": surum, "madde": m["no"], "ad": m["ad"], "durum": BILINMIYOR, "dayanak": "", "kanit": "",
         "eksik": "", "yapilacak": "", "dokuman": list(m["dokuman"]), "oncelik": "", "sorumlu": "", "gerekce": ""}
    eksik: list[str] = []
    if rol_disi:
        x.update(durum="Uygulanmaz", gerekce=madde_matrisi._ROL_GEREKCESI[0])
    elif gorulen:
        degisecek = [b for b in gorulen if b["karar"] != "Koru"]
        x.update(durum="Kısmen" if degisecek else "Var", dayanak=GORULDU,
                 kanit="; ".join(b["dosya"] for b in gorulen))
        if degisecek:
            eksik = [f"{b['dosya']}: {b['gerekce'] or 'belgenin güncellenmesi gerekiyor.'}" for b in degisecek]
            x["yapilacak"] = "; ".join(
                f"{b['dosya']} belgesini " + ("güncelleyin" if b["karar"] == "Revize et" else "birleştirin")
                + (f" (yeni kod: {b['yeni_kod']})" if b["yeni_kod"] else "") for b in degisecek) + "."
            x["oncelik"] = min((b["oncelik"] for b in degisecek if b.get("oncelik")), key=ONCELIKLER.index, default="")
        eksik += yok_notu
    elif okunamayan:                # okunmamis belge varken cevaptan sonuc yazilmaz
        eksik = [f"{ad} belgesi var ama okunamadı; okunmadan sonuç yazılamaz." for ad in okunamayan] + yok_notu
        if beyan or kartlar:
            eksik.append(f"Firma beyanı var ({', '.join([s['no'] for s in beyan] + [s['kart'] for s in kartlar])}).")
        eksik += diger_not
        okunamayan = []
    elif yok or beyan or kartlar:
        tumu_yok = bool(yok) and not (dolu or kartlar)          # bir kismi dolu ise "Kısmen"
        nolar = [s["no"] for s in yok + (dolu if yok else beyan)]
        cevap_kaniti = ["Ön bilgi cevabı: " + ", ".join(nolar)] if nolar else []
        x.update(durum="Yok" if tumu_yok else "Kısmen", dayanak=BEYAN, kanit="; ".join(cevap_kaniti + kart_kaniti))
        eksik = yok_notu + ([] if tumu_yok else ["Belge görülmedi; yalnız firma beyanı var."]) + diger_not
        is_ = "Uygulamayı kurun" if tumu_yok else "Uygulamayı yazılı hâle getirin"
        x["yapilacak"] = f"{is_} ve kayıtla gösterin: {m['kanit']}."
    else:
        eksik = diger_not or ["Bilgi yok; henüz değerlendirilmedi."]
    sahipler = {s["sahip_rol"] for s in kartlar}
    if len(sahipler) == 1 and not rol_disi:
        x["sorumlu"] = sahipler.pop()
    x["eksik"] = " ".join(eksik + [f"{ad} okunamadı." for ad in okunamayan])
    if x["durum"] in _ACIK and m["ad"].startswith("Dokümante bilgi"):
        x["oncelik"] = x["oncelik"] or "Doküman kontrolü"
    elif x["durum"] == "Yok" and not x["oncelik"] and not madde_matrisi._haric_tutulabilir(std, m["no"]):
        x["oncelik"] = "Büyük uygunsuzluk adayı"
    return x


# ---------------------------------------------------------------- taslak ve denetim

def _iz(satir: dict[str, Any]) -> str:
    """Betigin yazdigi satirin parmak izi; tutmuyorsa satir elle degistirilmistir."""
    metin = json.dumps([satir.get(a) for a in ALANLAR], ensure_ascii=False, sort_keys=True)
    return hashlib.sha1(metin.encode("utf-8")).hexdigest()[:12]


def _json_satirlari(yol: Path) -> list[dict[str, Any]]:
    try:
        satirlar = json.loads(yol.read_text(encoding="utf-8-sig"))
    except ValueError as exc:
        raise ValueError(f"{DOSYA} okunamadı: {exc}. Dosyayı düzeltin veya silip `taslak` koşun.") from exc
    if not isinstance(satirlar, list) or not all(isinstance(x, dict) for x in satirlar):
        raise ValueError(f"{DOSYA}: satır nesnelerinden oluşan liste olmalı")
    return satirlar


def _yeni_yol(klasor: Path, ad: str, uzanti: str) -> Path:
    """Var olan dosyanin uzerine yazmaz: (2), (3) ... ekler."""
    klasor.mkdir(parents=True, exist_ok=True)
    yol, n = klasor / f"{ad}{uzanti}", 2
    while yol.exists():
        yol, n = klasor / f"{ad} ({n}){uzanti}", n + 1
    return yol


def _taslak(proje: str | os.PathLike[str]) -> tuple[list[dict[str, Any]], list[str]]:
    """(satirlar, bildirimler)."""
    profil = on_bilgi._profil(proje)
    stdler = _standartlar(profil)
    kayit = on_bilgi._kayit(proje)
    belge_of: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for b in _belgeler(proje, stdler):
        for a in dict.fromkeys(b["atiflar"]):
            belge_of.setdefault(a, []).append(b)
    soru_of, kart_of = _sorular(stdler, kayit), _kartlar(proje, stdler)
    rol = next((x.get("rol") for x in profil.get("standartlar") or [] if x.get("kod") == "iso-27701"), "")

    yol = Path(proje) / DOSYA
    onceki = _json_satirlari(yol) if yol.is_file() else []
    eski = {(x.get("std"), x.get("surum"), x.get("madde")): x for x in onceki}
    satirlar, bildirim = [], []
    for std, surum in stdler.items():
        for m in madde_matrisi.maddeler_yukle(std, surum):
            a = (std, m["no"])
            rol_disi = std == "iso-27701" and m["no"].startswith(madde_matrisi._ROL_DISI.get(rol, ()))
            yeni = _satir(std, surum, m, belge_of.get(a, []), soru_of.get(a, []), kart_of.get(a, []), rol_disi)
            yeni.update(elle=False, iz=_iz(yeni))
            e = eski.pop((std, surum, m["no"]), None)
            if e and (e.get("elle") or e.get("iz") != _iz(e)):
                if yeni["durum"] != BILINMIYOR and yeni["durum"] != e.get("durum"):
                    bildirim.append(f"FARK: {std} {m['no']}: elle yazılan \"{e.get('durum')}\" korundu; "
                                    f"yeni bilgiye göre \"{yeni['durum']}\" ({yeni['kanit']})")
                yeni = {**e, "elle": True}
            satirlar.append(yeni)

    if any(e.get("elle") or e.get("iz") != _iz(e) for e in eski.values()):     # listeden dusen elle satirlar
        yedek = _yeni_yol(yol.parent, "gap", ".json")
        yedek.write_bytes(yol.read_bytes())
        bildirim.append(f"FARK: elle değiştirilmiş bazı satırlar yeni madde listesinde yok; önceki liste "
                        f"{yedek.name} dosyasında duruyor")
    on_bilgi._json_yaz(yol, satirlar)
    return satirlar, bildirim


def taslak(proje: str | os.PathLike[str]) -> list[dict[str, Any]]:
    """Her madde icin bir satir uretip 00_HAFIZA/gap.json dosyasina yazar."""
    return _taslak(proje)[0]


def dogrula(satirlar: Any, profil: dict[str, Any] | None = None) -> list[str]:
    """Satirlardaki hatalar; bos liste = gecerli. profil verilirse butun standartlari aranir."""
    if not isinstance(satirlar, list) or not satirlar:
        return ["GAP satırları: boş olmayan liste olmalı"]
    hatalar: list[str] = []
    nolar: dict[tuple[str, str], list[str]] = {}          # (std, surum): gorulen maddeler
    for i, x in enumerate(satirlar, start=1):
        if not isinstance(x, dict):
            hatalar.append(f"{i}. satır: nesne olmalı")
            continue
        std, surum, no = str(x.get("std") or ""), str(x.get("surum") or ""), str(x.get("madde") or "")
        yer = f"{std} {no}".strip() or f"{i}. satır"

        def hata(metin: str) -> None:
            hatalar.append(f"{yer}: {metin}")

        nolar.setdefault((std, surum), []).append(no)
        dokuman = x.get("dokuman")
        bozuk = [a for a in ALANLAR if a != "dokuman" and not isinstance(x.get(a), str)]
        if not (isinstance(dokuman, list) and all(isinstance(k, str) for k in dokuman)):
            bozuk.append("dokuman")
        if bozuk:
            hata(f"{', '.join(bozuk)} alanı eksik veya türü yanlış")
            continue
        durum = x["durum"]
        if durum not in DURUMLAR:
            hata(f"durum şunlardan biri olmalı: {', '.join(DURUMLAR)}")
        if x["oncelik"] not in ("", *ONCELIKLER):
            hata(f"öncelik boş veya şunlardan biri olmalı: {', '.join(ONCELIKLER)}")
        if x["dayanak"] not in ("", GORULDU, BEYAN):
            hata(f"dayanak boş, \"{GORULDU}\" veya \"{BEYAN}\" olmalı")
        elif durum == "Var" and (x["dayanak"] != GORULDU or not _metin(x["kanit"])):
            hata("belgesiz \"Var\" yazılamaz; görülen belgeyi kanıta yazın veya \"Kısmen\" yapın")
        if durum == "Uygulanmaz" and no:
            if not madde_matrisi._haric_tutulabilir(std, no):
                hata("bu madde hariç tutulamaz, \"Uygulanmaz\" yazılamaz")
            elif not _metin(x["gerekce"]):
                hata("\"Uygulanmaz\" için gerekçe yazılmalı")
        if durum in _ACIK and not _metin(x["yapilacak"]):
            hata("\"Yok\" ve \"Kısmen\" satırda yapilacak boş olamaz")
        if any(hafiza._kisi_adi_mi(u) for u in x["sorumlu"].replace(",", ";").replace("/", ";").split(";")):
            hata("sorumlu kişi adı olamaz, unvan yazılır")
        if gecersiz := [k for k in dokuman if not hafiza.kod_coz(k)]:
            hata(f"geçersiz doküman kodu: {', '.join(gecersiz)}")

    beklenen = dict(nolar)
    if profil is not None:
        beklenen = {a: nolar.get(a, []) for a in _standartlar(profil).items()}
        hatalar += [f"{std} {surum}: profilde bu standart ve sürüm yok" for std, surum in nolar if (std, surum) not in beklenen]
    for (std, surum), var in beklenen.items():
        try:
            liste = [m["no"] for m in madde_matrisi.maddeler_yukle(std, surum)]
        except ValueError as exc:
            hatalar.append(str(exc))
            continue
        gorulen = set(var)
        if eksik := [n for n in liste if n not in gorulen]:
            hatalar.append(f"{std}: {len(eksik)} madde satırda yok: {', '.join(eksik[:10])}")
        if fazla := sorted(gorulen - set(liste)):
            hatalar.append(f"{std}: madde listesinde olmayan satır: {', '.join(fazla)}")
        if tekrar := sorted({n for n in var if var.count(n) > 1}):
            hatalar.append(f"{std}: iki kez yazılmış madde: {', '.join(tekrar)}")
    return hatalar


def _gecerli(proje: str | os.PathLike[str]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """(profil, satirlar); denetimden gecmeyen taslaktan cikti uretilmez."""
    profil = on_bilgi._profil(proje)
    yol = Path(proje) / DOSYA
    if not yol.is_file():
        raise ValueError(f"{DOSYA} yok; önce `taslak` koşun")
    satirlar = _json_satirlari(yol)
    if hatalar := dogrula(satirlar, profil):
        raise ValueError("\n".join(hatalar))
    return profil, satirlar


def _sirali(satirlar: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Acik satirlar: oncelik, sonra "Yok" once; esitlikte madde sirasi."""
    return sorted((x for x in satirlar if x["durum"] in _ACIK),
                  key=lambda x: ((*ONCELIKLER, "").index(x["oncelik"]), x["durum"] != "Yok"))


def _std_adi(std: str, surum: str) -> str:
    return f"{surec.standart_adi(std)}:{surum}"


def _beklenenler(proje: str | os.PathLike[str], stdler: dict[str, str]) -> list[list[str]]:
    """Firmadan istenecekler: cevapsiz sorular ve okunamayan belgeler: [no, konu]."""
    e = on_bilgi.eksikler(proje)
    sonuc = [["-", "Süreç listesini gözden geçirip onaylayın."] if x["no"] == on_bilgi.ONAY_EKSIGI
             else [x["no"], x["soru"]] for onem in ("temel", "tamlik", "dokuman", "yararli") for x in e[onem]]
    return sonuc + [["Belge", f"{b['dosya']} okunamadı; okunabilir bir kopya gönderin."]
                    for b in _belgeler(proje, stdler) if not b["okundu"]]


# ---------------------------------------------------------------- Excel

def _formulsuz(deger: str) -> str:
    """Firma metni '=' ile basliyorsa Excel formul sanmasin."""
    return " " + deger if deger.startswith("=") else deger


def _sayfa(k: YSKayit, ad: str, basliklar: list[str], satirlar: list[list[Any]], genislikler: list[int]) -> None:
    k.sayfa(ad, basliklar, [[_formulsuz(h) if isinstance(h, str) else h for h in s] for s in satirlar],
            genislikler=genislikler)


def _kodlar(kodlar: list[str]) -> str:
    """Satir basina iki dokuman kodu; kod sutun icinde bolunmez."""
    return "\n".join(", ".join(kodlar[i:i + 2]) for i in range(0, len(kodlar), 2))


def _birlesik(grup: list[dict[str, Any]], alan: str) -> str:
    """Ortak madde grubunda alan: degerler ayniysa tek, farkliysa standart onekiyle."""
    degerler = [(x["std"], _kodlar(x[alan]) if alan == "dokuman" else x[alan]) for x in grup]
    if len({d for _, d in degerler}) == 1:
        return degerler[0][1]
    return "\n".join(f"{std.removeprefix('iso-')}: {d}" for std, d in degerler if d)


def _gap_sayfasi(k: YSKayit, satirlar: list[dict[str, Any]]) -> None:
    matris = [{**x, "standart": _std_adi(x["std"], x["surum"])} for x in satirlar]
    ortak, ayri, temalar = madde_matrisi.grupla(matris)
    gruplar = ortak + ayri + [[x] for liste in temalar.values() for x in liste]
    stdler = list(dict.fromkeys(x["std"] for x in satirlar))
    tek = len(stdler) == 1
    nolar = ["Madde"] if tek else [f"{s.removeprefix('iso-')} Maddesi" for s in stdler]
    durumlar = ["Durum"] if tek else [f"{s.removeprefix('iso-')} Durumu" for s in stdler]
    alanlar = {"Dayanak": "dayanak", "Kanıt": "kanit", "Eksik": "eksik", "Yapılacak": "yapilacak",
               "Doküman": "dokuman", "Öncelik": "oncelik", "Sorumlu": "sorumlu", "Gerekçe": "gerekce"}
    veri = []
    for g in gruplar:
        std_of = {x["std"]: x for x in g}
        veri.append([*(std_of[s]["madde"] if s in std_of else "" for s in stdler), madde_matrisi.grup_adi(g),
                     *(std_of[s]["durum"] if s in std_of else "" for s in stdler),
                     *(_birlesik(g, a) for a in alanlar.values())])
    ad = "GAP Tablosu"
    _sayfa(k, ad, [*nolar, "Başlık", *durumlar, *alanlar], veri,
           [*[10] * len(nolar), 30, *[15] * len(durumlar), 13, 22, 40, 40, 36, 18, 14, 22])
    ws, idx = k.sayfa_al(ad)
    ws.freeze_panes = ws.cell(ILK_VERI, len(nolar) + 2).coordinate
    for sutun in durumlar:
        harf = ws.cell(ILK_VERI, idx[sutun]).column_letter
        for durum, renk in _RENKLER.items():
            ws.conditional_formatting.add(f"{harf}{ILK_VERI}:{harf}{ILK_VERI + len(veri)}", CellIsRule(
                operator="equal", formula=[f'"{durum}"'], fill=PatternFill("solid", fgColor=renk, bgColor=renk)))


def _sayim(satirlar: list[dict[str, Any]], stdler: dict[str, str]) -> list[list[Any]]:
    """[durum, standart basina sayi ..., toplam] satirlari ve Toplam satiri."""
    sonuc = []
    for durum in DURUMLAR:
        sayilar = [sum(x["std"] == s and x["durum"] == durum for x in satirlar) for s in stdler]
        sonuc.append([durum, *sayilar, sum(sayilar)])
    toplam = [sum(x["std"] == s for x in satirlar) for s in stdler]
    return sonuc + [["Toplam", *toplam, sum(toplam)]]


def tablo(proje: str | os.PathLike[str]) -> Path:
    """00_HAFIZA/gap/GAP Tablosu.xlsx. Var olan dosyanin uzerine yazmaz."""
    profil, satirlar = _gecerli(proje)
    stdler = _standartlar(profil)
    belgeler = _belgeler(proje, stdler)
    k = YSKayit((profil.get("firma") or {}).get("unvan", ""), "GAP Tablosu", "",
                standart=standart_yilli([{"kod": s, "surum": v} for s, v in stdler.items()]),
                tarih=datetime.date.today().isoformat(), palet=ys_kimlik.profil_paleti(profil))
    k.bilgi_sayfasi(aciklama=f"Standart maddelerinin bugünkü durumu, dayanağı ve yapılacak işler. {UYARI}",
                    kullanim_notu="Düzeltmeler 00_HAFIZA/gap.json dosyasında yapılır ve tablo yeniden üretilir. "
                                  "Görülmeyen belge \"Var\" sayılmaz.")
    _sayfa(k, "Özet", ["Durum", *(_std_adi(s, v) for s, v in stdler.items()), "Toplam"], _sayim(satirlar, stdler),
           [24, *[18] * len(stdler), 12])
    _gap_sayfasi(k, satirlar)
    _sayfa(k, "Mevcut Dokümanlar", ["Dosya", "Kod", "Maddeler", "Karar", "Gerekçe", "Yeni Kod", "Öncelik", "Okundu"],
           [[b["dosya"], _metin(b.get("kod")), ", ".join(b.get("maddeler") or []), b["karar"], b["gerekce"],
             b["yeni_kod"], b.get("oncelik") or "", "Evet" if b["okundu"] else "Hayır"] for b in belgeler],
           [44, 16, 30, 16, 40, 14, 20, 10])
    _sayfa(k, "Firmadan Beklenenler", ["No", "Beklenen bilgi veya belge"], _beklenenler(proje, stdler), [18, 100])
    return Path(k.kaydet(str(_yeni_yol(Path(proje) / "00_HAFIZA" / "gap", "GAP Tablosu", ".xlsx"))))


# ---------------------------------------------------------------- Word

def _kisalt(liste: list[Any], sayfa: str) -> list[tuple]:
    kalan = len(liste) - _EN_COK_SATIR
    return [("p", f"Kalan {kalan} satır GAP Tablosu dosyasının \"{sayfa}\" sayfasındadır.")] if kalan > 0 else []


def _rapor_bolumleri(profil: dict[str, Any], satirlar: list[dict[str, Any]], stdler: dict[str, str],
                     belgeler: list[dict[str, Any]], beklenen: list[list[str]]) -> list[tuple]:
    toplam = len(satirlar)
    bilinmeyen = sum(x["durum"] == BILINMIYOR for x in satirlar)
    okunan = sum(b["okundu"] for b in belgeler)
    acik = _sirali(satirlar)
    kapsam = _metin((profil.get("kapsam") or {}).get("metin")) or "Kapsam metni henüz yazılmadı."
    adlar = ", ".join(_std_adi(s, v) for s, v in stdler.items())

    b: list[tuple] = [
        ("h1", "1. Kapsam ve Yöntem"),
        ("p", f"Standartlar: {adlar}."),
        ("p", f"Kapsam: {kapsam}"),
        ("p", "Her standart maddesi tek tek ele alındı. İki dayanak kullanıldı: görülen belge ve firma beyanı "
              "(ön bilgi cevapları, süreç kartları). Belgesi görülmeyen madde \"Var\" sayılmadı. Bilgi bulunmayan "
              "madde \"Değerlendirilmedi\" olarak bırakıldı."),
        ("p", f"İncelenmek üzere {len(belgeler)} mevcut doküman kaydedildi; {okunan} tanesi okundu, "
              f"{len(belgeler) - okunan} tanesi okunamadı."),
        ("p", UYARI),
        ("h1", "2. Genel Durum"),
        ("tablo", (["Durum", *(_std_adi(s, v) for s, v in stdler.items()), "Toplam"], _sayim(satirlar, stdler))),
    ]
    if bilinmeyen == toplam:
        b.append(("p", "Henüz hiçbir madde değerlendirilmedi. Bu rapordan firmanın durumu hakkında sonuç çıkarılamaz."))
    elif bilinmeyen:
        b.append(("p", f"{toplam} maddeden {bilinmeyen} tanesi henüz değerlendirilmedi. Bu maddeler için sonuç "
                       "çıkarılamaz."))

    b.append(("h1", "3. Öncelikli Eksikler"))
    if acik:
        b.append(("p", f"{len(acik)} maddede eksik var. Aşağıda öncelik sırasıyla ilk "
                       f"{min(len(acik), _EN_COK_EKSIK)} tanesi yer alır."))
        tek = len(stdler) == 1
        b.append(("tablo", (["Madde", "Konu", "Durum", "Öncelik", "Yapılacak"], [
            [x["madde"] if tek else f"{x['std'].removeprefix('iso-')} {x['madde']}", x["ad"], x["durum"],
             x["oncelik"] or "-", x["yapilacak"]] for x in acik[:_EN_COK_EKSIK]], [1.9, 3.8, 1.7, 2.6, 6.8])))
    else:
        b.append(("p", "Değerlendirilen maddelerde eksik kaydı yok."))
    if bilinmeyen:
        b.append(("p", f"{bilinmeyen} madde değerlendirilmediği için bu liste, başka eksik olmadığı anlamına gelmez."
                  if acik else f"{bilinmeyen} madde değerlendirilmediği için bu, eksik olmadığı anlamına gelmez."))

    b.append(("h1", "4. Mevcut Dokümanların Kararları"))
    incelenen = [x for x in belgeler if x["okundu"]]
    if belgeler:
        ozet = [(kr, sum(x["karar"] == kr for x in incelenen)) for kr in KARARLAR]
        ozet.append(("Okunamadı", len(belgeler) - len(incelenen)))
        b.append(("p", "; ".join(f"{kr}: {n}" for kr, n in ozet if n) + "."))
        b.append(("tablo", (["Dosya", "Karar", "Gerekçe"], [
            [x["dosya"], x["karar"] if x["okundu"] else "Okunamadı", x["gerekce"]]
            for x in belgeler[:_EN_COK_SATIR]], [6.8, 3.0, 7.0])))
        b += _kisalt(belgeler, "Mevcut Dokümanlar")
    else:
        b.append(("p", "Henüz incelenen mevcut doküman yok."))

    b.append(("h1", "5. Firmadan Beklenenler"))
    if beklenen:                 # soru numaralari ic koddur, firmaya giden raporda yer almaz
        b.append(("numara", [konu for _, konu in beklenen[:_EN_COK_SATIR]]))
        b += _kisalt(beklenen, "Firmadan Beklenenler")
    else:
        b.append(("p", "Firmadan beklenen bilgi veya belge yok."))

    say = lambda alan, deger: sum(x[alan] == deger for x in acik)
    degisecek = sum(x["karar"] in ("Revize et", "Birleştir") for x in incelenen)
    adimlar = [metin for adet, metin in (
        (len(beklenen), f"Firmadan beklenen {len(beklenen)} bilgi ve belgeyi tamamlayın."),
        (bilinmeyen, f"Değerlendirilmeyen {bilinmeyen} maddeyi görüşme ve belge incelemesiyle değerlendirin."),
        (say("oncelik", ONCELIKLER[0]), f"Yasal risk taşıyan {say('oncelik', ONCELIKLER[0])} maddeyi kapatın."),
        (say("oncelik", ONCELIKLER[1]),
         f"Büyük uygunsuzluk adayı {say('oncelik', ONCELIKLER[1])} maddenin uygulamasını kurun."),
        (say("oncelik", ONCELIKLER[2]), "Doküman kontrolünü düzene koyun."),
        (degisecek, f"{degisecek} mevcut dokümanı güncelleyin veya birleştirin."),
        (len(acik), "Kalan eksikleri GAP Tablosu dosyasındaki sırayla tamamlayın."),
        (1, "Doküman planını onaylayın ve dokümanları hazırlayın."),
    ) if adet]
    return b + [("h1", "6. İş Sırası"), ("numara", adimlar)]


def _ilk_listeyi_sadelestir(doc: Any) -> None:
    """Ilk numarali liste zaten 1'den baslar; "1'den yeniden baslat" ayari kaldirilir
    (PDF gorunumunde liste ortadan yeniden 1'e donuyordu)."""
    for p in doc.paragraphs:
        if p.style.name == "List Number" and p._p.pPr.numPr is not None:
            num = doc.part.numbering_part.element.num_having_numId(p._p.pPr.numPr.numId.val)
            for ayar in num.lvlOverride_lst:
                num.remove(ayar)
            return


def rapor(proje: str | os.PathLike[str]) -> Path:
    """00_HAFIZA/gap/GAP Raporu.docx (firmaya sunulacak kisa rapor). Var olan dosyanin uzerine yazmaz."""
    profil, satirlar = _gecerli(proje)
    stdler = _standartlar(profil)
    bolumler = _rapor_bolumleri(profil, satirlar, stdler, _belgeler(proje, stdler), _beklenenler(proje, stdler))
    kimlik = Kimlik(kurulus=(profil.get("firma") or {}).get("unvan", ""), ad="GAP Raporu", kod="",
                    standart=standart_yilli([{"kod": s, "surum": v} for s, v in stdler.items()]),
                    tarih=datetime.date.today().strftime("%d.%m.%Y"), tur="yol_gosterici")
    logo = hafiza.profil_yolu_coz((profil.get("kurumsal_kimlik") or {}).get("logo"), proje)
    belge = standart_belge(kimlik, bolumler, terim_cevir=False,       # dosya adlari ve firma metni aynen kalir
                           tema=ys_kimlik.docx_temasi(ys_kimlik.profil_paleti(profil)),
                           logo=logo if logo and os.path.isfile(logo) and not logo.lower().endswith(".svg") else None)
    baslik = ((kimlik.kurulus, "YS Kapak Kurum"), (kimlik.ad, "YS Kapak Baslik"),
              (f"{kimlik.standart} | {kimlik.tarih}", "YS Kapak Alt"))
    for i, (metin, stil) in enumerate(baslik):               # kapaksiz belgede baslik govdenin basina gelir
        belge.doc.element.body.insert(i, belge.doc.add_paragraph(metin, style=stil)._p)
    _ilk_listeyi_sadelestir(belge.doc)
    return Path(belge.kaydet(str(_yeni_yol(Path(proje) / "00_HAFIZA" / "gap", "GAP Raporu", ".docx"))))


# ---------------------------------------------------------------- plan

def plana_aktar(proje: str | os.PathLike[str], uygula: bool = False) -> list[str]:
    """Acik ve degerlendirilmemis maddelerin planda olmayan dokumanlarini "planlandi" olarak ekler.

    Var olan satira ve onaylar.plan'a dokunmaz. uygula=False yalniz yapilacaklari listeler.
    """
    profil, satirlar = _gecerli(proje)
    planli = {str(d.get("kod", "")).replace(".", "-") for d in profil.get("dokumanlar") or []}
    kodlar = [k for k in dict.fromkeys(k.replace(".", "-") for x in satirlar
                                       if x["durum"] not in ("Var", "Uygulanmaz") for k in x["dokuman"])
              if k not in planli]
    # ad bilinmiyorsa alan hic yazilmaz: bos ad tutarlilik taramasini yaniltir
    yeni = [{"kod": k, "rev": "00", "durum": "planlandi",
             **({"ad": madde_matrisi.belge_adi(_standartlar(profil))} if k == madde_matrisi.KOD else {})}
            for k in sorted(kodlar)]
    if uygula and yeni:
        profil["dokumanlar"] = [*(profil.get("dokumanlar") or []), *yeni]
        on_bilgi._json_yaz(on_bilgi._profil_yolu(proje), profil)
    return [f"EKLE: {d['kod']} doküman planına (planlandı)" for d in yeni]


# ---------------------------------------------------------------- komut satiri

def _arg_parser() -> hafiza._ArgParser:
    ap = hafiza._ArgParser(prog="gap_analizi.py", description="Madde bazli GAP analizi.")
    ap.add_argument("komut", choices=("taslak", "dogrula", "tablo", "rapor", "plan"))
    ap.add_argument("--proje", required=True)
    ap.add_argument("--uygula", action="store_true", help="plan: dokuman planina yaz")
    return ap


def main(argv: list[str] | None = None) -> int:
    hafiza._utf8_konsol()
    a = _arg_parser().parse_args(argv)
    try:
        profil = on_bilgi._profil(a.proje)
        if a.komut == "taslak":
            satirlar, bildirim = _taslak(a.proje)
            for x in bildirim:
                print(x)
            for h in dogrula(satirlar, profil):
                print(f"UYARI: {h}")
            ozet = ", ".join(f"{d} {n}" for d in DURUMLAR if (n := sum(x.get("durum") == d for x in satirlar)))
            print(f"TAMAM: {len(satirlar)} madde ({ozet}) -> {Path(a.proje) / DOSYA}")
        elif a.komut == "dogrula":
            satirlar = _gecerli(a.proje)[1]
            print(f"TAMAM: {len(satirlar)} satır geçerli.")
        elif a.komut == "tablo":
            print(f"TAMAM: {tablo(a.proje)}")
        elif a.komut == "rapor":
            print(f"TAMAM: {rapor(a.proje)}")
        else:
            for x in plana_aktar(a.proje, a.uygula):
                print(x)
            print("TAMAM: plana aktarıldı." if a.uygula else "Bir şey yazılmadı; uygulamak için --uygula ekleyin.")
        return 0
    except on_bilgi.ProfilYok as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 1
    except (OSError, ValueError) as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
