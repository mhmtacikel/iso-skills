#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
belge_dogrula.py — Anlati dokumanlarinin (PL, EK, PR, PN, TL) sozlesme (JSON)
ve govde (Markdown) dogrulamasi.

Kullanim:
    python belge_dogrula.py <kaynak_klasoru> [--json rapor.json]

Cikis kodlari:
    0  Tum belgeler gecti
    2  En az bir belgede dogrulama hatasi var (kapi reddi)
    1  Kullanim veya giris hatasi
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
from typing import Any

_BU_KLASOR = os.path.dirname(os.path.abspath(__file__))
if _BU_KLASOR not in sys.path:
    sys.path.insert(0, _BU_KLASOR)

import hafiza
import ys_dil
from tutarlilik_tarama import OLCULEMEZ

DESTEKLENEN_TURLER = ("PL", "EK", "PR", "PN", "TL")
YERLESIK_TABLOLAR = ("roller", "olcutler", "kayitlar", "risk_baglari", "ilgili_dokumanlar")
_ISKELETLER_YOL = os.path.join(_BU_KLASOR, "iskeletler.json")

_BASLIK_H2_RE = re.compile(r"^##\s+(?!#)(.+?)\s*$")
_YER_TUTUCU_RE = re.compile(r"\{\{\s*tablo\s*:\s*([^}]*?)\s*\}\}")
_YER_TUTUCU_BOZUK_RE = re.compile(r"\{\{\s*tablo", re.IGNORECASE)
# Taslaktan gelen, cevaplanmadan veya cozulmeden kalmis isaret (taslak.py)
_ACIK_ISARET_RE = re.compile(r"\[FİRMAYA ÖZEL[^\]]*\]?|\{\{\s*(?:profil|dok|deger|ek)\s*:[^}]*\}?\}?")
_DOSYA_KOD_RE = hafiza.DOKUMAN_KOD_RE
_SAYI_RE = re.compile(r"\d")

_KIMLIK_METIN_ALANLARI = (
    "kurulus",
    "sistem",
    "standart",
    "revizyon",
    "durum",
    "hazirlayan",
    "kontrol_eden",
    "onaylayan",
    "sahip_rol",
    "gozden_gecirme",
    "erisim_grubu",
    "gizlilik",
    "kapsam_notu",
    "tur",
    "saklama_suresi",
)


def _tr_upper(metin: Any) -> str:
    return str(metin).replace("i", "İ").replace("ı", "I").upper()


def _tr_lower(metin: Any) -> str:
    return str(metin).replace("I", "ı").replace("İ", "i").lower()


def _iskeletleri_yukle() -> dict[str, Any]:
    with open(_ISKELETLER_YOL, encoding="utf-8") as f:
        return json.load(f)


def tur_kodu_coz(kod: str) -> str:
    """Dokuman kodundan turu cikarir: 'YS-BG-PR-03' -> 'PR' (eski bicimler dahil)."""
    cozum = hafiza.kod_coz(kod)
    if cozum:
        return cozum["tur"]
    parca = (kod or "").split("-")
    if len(parca) < 3:
        return ""
    seg = _tr_upper(parca[1].strip())
    return seg if re.fullmatch(r"[A-ZÇĞİÖŞÜ]+", seg) else ""


def _bos_mu(deger: Any) -> bool:
    return not isinstance(deger, str) or not deger.strip()


def _sayi_mi(deger: Any) -> bool:
    return isinstance(deger, (int, float)) and not isinstance(deger, bool) and math.isfinite(deger)


def isg_kapsami(profil: dict[str, Any] | None) -> bool | None:
    """Profilde ISO 45001 kapsamda mi; standart listesi yoksa None (bilinmiyor)."""
    standartlar = [s for s in (profil or {}).get("standartlar") or [] if isinstance(s, dict)]
    return any(s.get("kod") == "iso-45001" for s in standartlar) if standartlar else None


def _md_bolumleri_ayir(govde: str) -> list[tuple[str, list[str]]]:
    """Markdown govdesindeki '## <baslik>' bolumlerini sirasiyla dondurur."""
    bolumler: list[tuple[str, list[str]]] = []
    aktif_baslik: str | None = None
    aktif_satirlar: list[str] = []
    kod_blogu = False

    for satir in govde.splitlines():
        if satir.lstrip().startswith("```"):
            kod_blogu = not kod_blogu
            if aktif_baslik is not None:
                aktif_satirlar.append(satir)
            continue
        if not kod_blogu:
            m = _BASLIK_H2_RE.match(satir)
            if m:
                if aktif_baslik is not None:
                    bolumler.append((aktif_baslik, aktif_satirlar))
                aktif_baslik = m.group(1).strip()
                aktif_satirlar = []
                continue
        if aktif_baslik is not None:
            aktif_satirlar.append(satir)

    if aktif_baslik is not None:
        bolumler.append((aktif_baslik, aktif_satirlar))
    return bolumler


def _sozlesme_metinlerini_topla(sozlesme: dict[str, Any]) -> list[str]:
    """Sozlesmedeki anlatimsal metin alanlarini olculemez ifade taramasi icin toplar."""
    metinler: list[str] = []
    for oge in sozlesme.get("roller") or []:
        if isinstance(oge, dict):
            for alan in ("rol", "sorumluluk"):
                if isinstance(oge.get(alan), str):
                    metinler.append(oge[alan])
    for oge in sozlesme.get("olcutler") or []:
        if isinstance(oge, dict):
            for alan in ("ad", "deger", "birim", "siklik"):
                if isinstance(oge.get(alan), str):
                    metinler.append(oge[alan])
    for oge in sozlesme.get("kayitlar") or []:
        if isinstance(oge, dict):
            for alan in ("ad", "saklama_suresi", "sorumlu_rol"):
                if isinstance(oge.get(alan), str):
                    metinler.append(oge[alan])
    tablolar = sozlesme.get("tablolar")
    if isinstance(tablolar, dict):
        for tablo in tablolar.values():
            if isinstance(tablo, dict) and isinstance(tablo.get("satirlar"), list):
                for satir in tablo["satirlar"]:
                    if isinstance(satir, list):
                        for hucre in satir:
                            if isinstance(hucre, str):
                                metinler.append(hucre)
    return metinler


def _liste_nesneleri_dogrula(
    kod: str,
    alan_adi: str,
    veri: Any,
    gerekli_anahtarlar: tuple[str, ...],
    hatalar: list[str],
    sayisal_olabilir: tuple[str, ...] = (),
) -> list[dict[str, Any]]:
    if veri is None:
        return []
    if not isinstance(veri, list):
        hatalar.append(f"{kod}: '{alan_adi}' bir liste olmalı")
        return []
    gecerliler: list[dict[str, Any]] = []
    for i, oge in enumerate(veri):
        if not isinstance(oge, dict):
            hatalar.append(f"{kod}: '{alan_adi}[{i}]' nesne olmalı")
            continue
        gecerliler.append(oge)
        for anahtar in gerekli_anahtarlar:
            deger = oge.get(anahtar)
            if deger is None:
                hatalar.append(f"{kod}: '{alan_adi}[{i}].{anahtar}' boş olamaz")
            elif anahtar in sayisal_olabilir:
                if isinstance(deger, str):
                    if not deger.strip():
                        hatalar.append(f"{kod}: '{alan_adi}[{i}].{anahtar}' boş olamaz")
                elif not _sayi_mi(deger):
                    hatalar.append(f"{kod}: '{alan_adi}[{i}].{anahtar}' metin veya sayı olmalı")
            else:
                if not isinstance(deger, str):
                    hatalar.append(f"{kod}: '{alan_adi}[{i}].{anahtar}' metin (str) olmalı")
                elif not deger.strip():
                    hatalar.append(f"{kod}: '{alan_adi}[{i}].{anahtar}' boş olamaz")
    return gecerliler


def _tum_metinler(veri: Any) -> list[str]:
    if isinstance(veri, str):
        return [veri]
    if isinstance(veri, dict):
        veri = list(veri.values())
    return [m for x in veri for m in _tum_metinler(x)] if isinstance(veri, list) else []


def isg_basliklari(tur: str, dil: str, isg: bool | None) -> dict[str, tuple[tuple[str, str], str]]:
    """{yalin baslik anahtari: ((dildeki iki bicim), kapsama gore gecerli anahtar)}."""
    return {yalin: ((ys_dil.etiket(yalin, dil), ys_dil.etiket(isgli, dil)), isgli if isg else yalin)
            for yalin, isgli in _iskeletleri_yukle().get(tur, {}).get("isg_baslik", {}).items()}


def dogrula_belge(sozlesme: dict[str, Any], govde: str, dil: str = "tr",
                  istisnalar: tuple[str, ...] | list[str] = (),
                  isg: bool | None = None) -> list[str]:
    """Tek bir sozlesme (JSON dict) + govde (MD str) ciftini dogrular.

    dil: kimlik.dil yazmiyorsa gecerli olan dil (profilden). istisnalar: Ingilizce
    belgede Turkce kalabilecek ozel adlar ve mevzuat adlari.

    Donus: hata mesajlari listesi (bos liste = gecerli).
    """
    hatalar: list[str] = []
    if not isinstance(sozlesme, dict):
        return ["<gecersiz>: sözleşme JSON nesnesi olmalı"]

    kimlik = sozlesme.get("kimlik")
    if not isinstance(kimlik, dict):
        return ["<kodsuz>: 'kimlik' nesnesi eksik veya geçersiz"]

    kod_ham = kimlik.get("kod")
    kod = kod_ham.strip() if isinstance(kod_ham, str) and kod_ham.strip() else "<kodsuz>"

    dil = kimlik.get("dil") or dil
    if dil not in ys_dil.DILLER or (kimlik.get("esas_dil") or "tr") not in ys_dil.DILLER:
        return hatalar + [f"{kod}: 'kimlik.dil' ve 'kimlik.esas_dil' "
                          f"{' veya '.join(ys_dil.DILLER)} olmalı"]

    for alan in ("kod", "ad", "tarih"):
        if _bos_mu(kimlik.get(alan)):
            hatalar.append(f"{kod}: 'kimlik.{alan}' alanı zorunlu")

    for alan in _KIMLIK_METIN_ALANLARI:
        deger = kimlik.get(alan)
        if deger is not None and not isinstance(deger, str):
            hatalar.append(f"{kod}: 'kimlik.{alan}' metin (str) olmalı")

    standart_maddeleri = kimlik.get("standart_maddeleri")
    if standart_maddeleri is not None:
        if not isinstance(standart_maddeleri, list) or any(
            not isinstance(m, str) for m in standart_maddeleri
        ):
            hatalar.append(f"{kod}: 'kimlik.standart_maddeleri' metin listesi olmalı")

    ek_alanlar = kimlik.get("ek_alanlar")
    if ek_alanlar is not None and not isinstance(ek_alanlar, dict):
        hatalar.append(f"{kod}: 'kimlik.ek_alanlar' nesne olmalı")

    for isaret in dict.fromkeys(m.group(0) for metin in (govde, *_tum_metinler(sozlesme)) if isinstance(metin, str)
                                for m in _ACIK_ISARET_RE.finditer(metin)):
        hatalar.append(f"{kod}: doldurulmamış taslak işareti kaldı: {isaret}")

    iskeletler = _iskeletleri_yukle()
    if kod != "<kodsuz>" and not _DOSYA_KOD_RE.fullmatch(kod):
        hatalar.append(
            f"{kod}: 'kimlik.kod' geçerli doküman kodu biçimine "
            "(<SİSTEM>-<TÜR>-<01|001>[-<01>]) uymuyor"
        )
    tur = tur_kodu_coz(kod) if kod != "<kodsuz>" else ""
    if tur not in DESTEKLENEN_TURLER or tur not in iskeletler:
        hatalar.append(
            f"{kod}: desteklenmeyen belge türü '{tur or '?'}' "
            f"(yalnız {', '.join(DESTEKLENEN_TURLER)} desteklenir)"
        )

    # Sozlesme dizileri
    roller = _liste_nesneleri_dogrula(
        kod, "roller", sozlesme.get("roller"), ("rol", "sorumluluk"), hatalar
    )
    olcutler = _liste_nesneleri_dogrula(
        kod,
        "olcutler",
        sozlesme.get("olcutler"),
        ("ad", "deger", "birim", "siklik"),
        hatalar,
        sayisal_olabilir=("deger",),
    )
    _liste_nesneleri_dogrula(
        kod, "risk_baglari", sozlesme.get("risk_baglari"), ("risk_no", "kontrol"), hatalar
    )
    kayitlar = _liste_nesneleri_dogrula(
        kod, "kayitlar", sozlesme.get("kayitlar"), ("kod", "ad", "saklama_suresi", "sorumlu_rol"), hatalar
    )

    ilgili = sozlesme.get("ilgili_dokumanlar")
    if ilgili is not None:
        if not isinstance(ilgili, list) or any(_bos_mu(x) for x in ilgili):
            hatalar.append(f"{kod}: 'ilgili_dokumanlar' boş olmayan kodlardan oluşan liste olmalı")

    # Ture gore zorunlu sozlesme dizileri
    if tur in ("PR", "PN"):
        if len(roller) < 1:
            hatalar.append(f"{kod}: {tur} türünde 'roller' en az 1 rol içermeli")
        if len(olcutler) < 1:
            hatalar.append(f"{kod}: {tur} türünde 'olcutler' en az 1 ölçüt içermeli")
    if tur == "PR":
        if len(kayitlar) < 1:
            hatalar.append(f"{kod}: PR türünde 'kayitlar' en az 1 kayıt içermeli")

    # Her olcutler.deger sayi icermeli
    for i, o in enumerate(olcutler):
        deger = o.get("deger")
        if isinstance(deger, str):
            metin = deger.strip()
            if metin and not _SAYI_RE.search(metin):
                hatalar.append(f"{kod}: 'olcutler[{i}].deger' sayı içermeli (mevcut: '{metin}')")

    # Ozel tablolar
    tablolar = sozlesme.get("tablolar")
    if tablolar is not None:
        if not isinstance(tablolar, dict):
            hatalar.append(f"{kod}: 'tablolar' bir nesne olmalı")
            tablolar = {}
        else:
            for t_ad, t_veri in tablolar.items():
                if not isinstance(t_veri, dict):
                    hatalar.append(f"{kod}: 'tablolar.{t_ad}' nesne olmalı")
                    continue
                basliklar = t_veri.get("basliklar")
                satirlar = t_veri.get("satirlar")
                genislikler = t_veri.get("genislikler")
                baslik_gecerli = isinstance(basliklar, list) and len(basliklar) > 0
                if not baslik_gecerli:
                    hatalar.append(f"{kod}: 'tablolar.{t_ad}.basliklar' boş olmayan liste olmalı")
                elif any(not isinstance(b, str) for b in basliklar):
                    hatalar.append(f"{kod}: 'tablolar.{t_ad}.basliklar' metinlerden oluşmalı")
                if not isinstance(satirlar, list):
                    hatalar.append(f"{kod}: 'tablolar.{t_ad}.satirlar' liste olmalı")
                elif baslik_gecerli:
                    for si, satir in enumerate(satirlar):
                        if not isinstance(satir, list):
                            hatalar.append(f"{kod}: 'tablolar.{t_ad}.satirlar[{si}]' liste olmalı")
                        elif len(satir) != len(basliklar):
                            hatalar.append(
                                f"{kod}: 'tablolar.{t_ad}.satirlar[{si}]' sütun sayısı başlıkla "
                                f"uyuşmuyor ({len(satir)} != {len(basliklar)})"
                            )
                if genislikler is not None:
                    if not isinstance(genislikler, list):
                        hatalar.append(f"{kod}: 'tablolar.{t_ad}.genislikler' sayı listesi olmalı")
                    else:
                        if any(not _sayi_mi(g) or g <= 0 for g in genislikler):
                            hatalar.append(
                                f"{kod}: 'tablolar.{t_ad}.genislikler' pozitif sayılardan oluşmalı"
                            )
                        if baslik_gecerli and len(genislikler) != len(basliklar):
                            hatalar.append(
                                f"{kod}: 'tablolar.{t_ad}.genislikler' uzunluğu başlık sayısıyla "
                                f"uyuşmuyor ({len(genislikler)} != {len(basliklar)})"
                            )
    else:
        tablolar = {}

    # Govde MD kontrolleri
    if not isinstance(govde, str) or not govde.strip():
        hatalar.append(f"{kod}: Markdown gövdesi boş")
        return hatalar

    md_bolumler = _md_bolumleri_ayir(govde)
    md_basliklar = [b for b, _ in md_bolumler]
    bolum_haritasi: dict[str, str] = {}
    for b, satirlar in md_bolumler:
        if b in bolum_haritasi:
            hatalar.append(f"{kod}: '{b}' bölümü birden fazla kez geçiyor")
        bolum_haritasi[b] = "\n".join(satirlar)

    if tur in DESTEKLENEN_TURLER and tur in iskeletler:
        iskelet = iskeletler[tur]
        # Kapsama gore degisen baslik kaynakta iki bicimde de gecer; hata metni kapsamin bicimini soyler.
        for yalin, ortak in isg_basliklari(tur, dil, isg).items():
            iskelet = {**iskelet, "bolumler": [ortak[1] if b == yalin else b for b in iskelet["bolumler"]]}
            if all(x in md_basliklar for x in ortak[0]):
                hatalar.append(f"{kod}: '{ortak[0][0]}' ve '{ortak[0][1]}' aynı bölümdür, biri yazılır")
            md_basliklar = [ys_dil.etiket(ortak[1], dil) if b in ortak[0] else b for b in md_basliklar]
        beklenen_bolumler = [ys_dil.etiket(b, dil) for b in iskelet["bolumler"]]
        istege_bagli = {ys_dil.etiket(b, dil) for b in iskelet.get("istege_bagli", [])}
        zorunlu = [b for b in beklenen_bolumler if b not in istege_bagli]

        for b in md_basliklar:
            if b not in beklenen_bolumler:
                hatalar.append(
                    f"{kod}: '{b}' bölümü {tur} iskeletinde tanımlı değil "
                    f"(beklenenler: {', '.join(beklenen_bolumler)})"
                )

        mevcut_kume = set(md_basliklar)
        for b in zorunlu:
            if b not in mevcut_kume:
                hatalar.append(f"{kod}: '{b}' bölümü eksik")

        # Sira kontrolu (tekrarsiz gecerli basliklar uzerinden)
        tanimli_sirali: list[str] = []
        gorulen: set[str] = set()
        for b in md_basliklar:
            if b in beklenen_bolumler and b not in gorulen:
                tanimli_sirali.append(b)
                gorulen.add(b)
        beklenen_sirali = [b for b in beklenen_bolumler if b in gorulen]
        if tanimli_sirali != beklenen_sirali:
            hatalar.append(
                f"{kod}: bölüm sıra hatası — bulunan: {', '.join(tanimli_sirali)}; "
                f"beklenen sıra: {', '.join(beklenen_sirali)}"
            )

        # PR: "Roller ve Sorumluluklar" bolumunde tek basina satirda {{tablo:roller}} zorunlu
        roller_basligi = ys_dil.etiket("Roller ve Sorumluluklar", dil)
        if tur == "PR" and roller_basligi in bolum_haritasi:
            roller_var = False
            kod_icinde = False
            for s in bolum_haritasi[roller_basligi].splitlines():
                if s.lstrip().startswith("```"):
                    kod_icinde = not kod_icinde
                    continue
                if not kod_icinde:
                    m_r = _YER_TUTUCU_RE.fullmatch(s.strip())
                    if m_r and m_r.group(1).strip() == "roller":
                        roller_var = True
                        break
            if not roller_var:
                hatalar.append(
                    f"{kod}: PR türünde '{roller_basligi}' bölümünde "
                    "'{{tablo:roller}}' yer tutucusu zorunlu"
                )

    # Tablo yer tutucu dogrulamasi (yalniz kod blogu disinda ve tek basina bir satirda)
    kod_icinde = False
    bozuk_bulundu = False
    for satir in govde.splitlines():
        temiz = satir.strip()
        if satir.lstrip().startswith("```"):
            kod_icinde = not kod_icinde
            continue

        m_tam = None if kod_icinde else _YER_TUTUCU_RE.fullmatch(temiz)
        if m_tam:
            t_ad = m_tam.group(1).strip()
            if not t_ad:
                hatalar.append(f"{kod}: boş tablo yer tutucusu '{{{{tablo:}}}}'")
                continue
            if t_ad in YERLESIK_TABLOLAR:
                veri = sozlesme.get(t_ad)
                if not (isinstance(veri, list) and len(veri) > 0) and t_ad not in tablolar:
                    hatalar.append(f"{kod}: '{{{{tablo:{t_ad}}}}}' için sözleşmede '{t_ad}' verisi yok")
            elif t_ad not in tablolar:
                hatalar.append(f"{kod}: '{{{{tablo:{t_ad}}}}}' sözleşmede tanımlı değil")
            continue

        for m in _YER_TUTUCU_RE.finditer(satir):
            t_ad = m.group(1).strip()
            hatalar.append(f"{kod}: {{{{tablo:{t_ad}}}}} yer tutucusu tek başına bir satırda olmalı")

        kalan_satir = _YER_TUTUCU_RE.sub("", satir)
        if not bozuk_bulundu and _YER_TUTUCU_BOZUK_RE.search(kalan_satir):
            hatalar.append(f"{kod}: geçersiz veya kapatılmamış tablo yer tutucusu bulundu")
            bozuk_bulundu = True

    # Olculemez ifadeler (govde + sozlesme metinleri)
    tum_metin = _tr_lower(govde + "\n" + "\n".join(_sozlesme_metinlerini_topla(sozlesme)))
    for ifade in OLCULEMEZ if dil == "tr" else ys_dil.OLCULEMEZ_EN:
        if ifade in tum_metin:
            hatalar.append(f"{kod}: ölçülemez ifade bulundu: '{ifade}' (sayı/sıklık verin)")

    if dil != "tr":
        # Standart alan degerleri (Taslak, Yıllık ...) uretimde kendiliginden cevrilir.
        metinler = [ys_dil.deger(m, dil) for m in _tum_metinler(sozlesme)]
        kalan = ys_dil.turkce_kalinti("\n".join([govde, *metinler]),
                                      [*istisnalar, str(kimlik.get("kurulus") or "")])
        if kalan:
            hatalar.append(f"{kod}: İngilizce belgede Türkçe metin kaldı: {', '.join(kalan[:15])} "
                           "(özel ad veya mevzuat adıysa profildeki dil_istisnalari listesine ekleyin)")

    return hatalar


def _kaynak_dosyalarini_tara(
    klasor: str,
) -> tuple[dict[str, dict[str, str | None]], list[str]]:
    """Klasordeki .json / .md dosyalarini tarar: (gecerli_ciftler, gecersiz_dosyalar).

    README.md (buyuk/kucuk harf duyarsiz) yok sayilir; belge kodu dilbilgisine
    uymayan diger tum .json/.md dosyalari gecersiz_dosyalar listesine alinir.
    """
    if not os.path.isdir(klasor):
        raise FileNotFoundError(f"Klasör bulunamadı: {klasor}")
    ciftler: dict[str, dict[str, str | None]] = {}
    gecersiz: list[str] = []
    for kok, dizinler, dosyalar in os.walk(klasor):
        dizinler[:] = sorted(d for d in dizinler if not d.startswith(".") and d != "_to_delete")
        for dosya in sorted(dosyalar):
            if dosya.startswith((".", "~$")):
                continue
            alt_ad, uzanti = os.path.splitext(dosya)
            uz = uzanti.lower()
            if uz not in (".json", ".md"):
                continue
            if uz == ".md" and alt_ad.lower() == "readme":
                continue
            tam_yol = os.path.join(kok, dosya)
            goreli = os.path.relpath(tam_yol, klasor).replace(os.sep, "/")
            if not _DOSYA_KOD_RE.fullmatch(alt_ad):
                gecersiz.append(goreli)
                continue
            goreli_kok = os.path.splitext(goreli)[0]
            kayit = ciftler.setdefault(goreli_kok, {"json": None, "md": None})
            kayit[uz.lstrip(".")] = tam_yol
    return dict(sorted(ciftler.items())), sorted(gecersiz)


def ciftleri_tara(klasor: str) -> dict[str, dict[str, str | None]]:
    """Klasordeki gecerli kodlu .json / .md dosyalarini goreli kok adina gore eslestirir."""
    ciftler, _ = _kaynak_dosyalarini_tara(klasor)
    return ciftler


def _beklenen_cikti_adi(sozlesme: Any, dil: str = "tr") -> str | None:
    """Kimlik.dosya_adi() ile ayni kuralda beklenen .docx adini hesaplar."""
    if not isinstance(sozlesme, dict):
        return None
    kimlik = sozlesme.get("kimlik")
    if not isinstance(kimlik, dict):
        return None
    ad = kimlik.get("ad")
    if not isinstance(ad, str) or not ad.strip():
        return None
    kod = kimlik.get("kod")
    kod_temiz = kod.strip() if isinstance(kod, str) else ""
    yol_gosterici = kimlik.get("tur") == "yol_gosterici"
    dil = kimlik.get("dil") or dil
    ad = ad if dil == "tr" else f"{str(dil).upper()} {ad.strip()}"
    temel = ad.strip() if (yol_gosterici or not kod_temiz) else f"{kod_temiz} {ad.strip()}"
    return re.sub(r'[<>:"/\\|?*]', "-", temel).strip() + ".docx"


def dogrula_klasor(klasor: str, dil: str = "tr",
                   istisnalar: tuple[str, ...] | list[str] = (),
                   isg: bool | None = None) -> dict[str, list[str]]:
    """Klasordeki her <kod>.json + <kod>.md cifti icin hata listesi dondurur.

    Desene uymayan .json/.md dosyalari (README.md haric), esi eksik tekil dosyalar,
    kimlik.kod != dosya adi uyusmazliklari ve cikti dosya adi cakismalari hata olur.
    """
    ciftler, gecersiz_dosyalar = _kaynak_dosyalarini_tara(klasor)
    sonuclar: dict[str, list[str]] = {}
    for goreli_dosya in gecersiz_dosyalar:
        sonuclar[goreli_dosya] = [
            f"{goreli_dosya}: geçersiz kaynak dosya adı — belge kodu biçimine "
            "(<SİSTEM>-<TÜR>-<01|001>[-<01>]) uymuyor"
        ]

    cikti_yollari: dict[str, str] = {}
    cikti_adlari: dict[str, str] = {}

    for anahtar, yollar in ciftler.items():
        json_yol = yollar["json"]
        md_yol = yollar["md"]
        if not json_yol:
            sonuclar[anahtar] = [f"{anahtar}: eşleşen sözleşme (.json) dosyası eksik"]
            continue
        if not md_yol:
            sonuclar[anahtar] = [f"{anahtar}: eşleşen gövde (.md) dosyası eksik"]
            continue
        try:
            with open(json_yol, encoding="utf-8-sig") as f:
                sozlesme = json.load(f)
        except (OSError, json.JSONDecodeError) as exc:
            sonuclar[anahtar] = [f"{anahtar}: sözleşme JSON okunamadı ({exc})"]
            continue
        try:
            with open(md_yol, encoding="utf-8-sig") as f:
                govde = f.read()
        except OSError as exc:
            sonuclar[anahtar] = [f"{anahtar}: gövde MD okunamadı ({exc})"]
            continue

        hatalar = dogrula_belge(sozlesme, govde, dil, istisnalar, isg)
        dosya_kodu = os.path.basename(anahtar)
        kimlik = sozlesme.get("kimlik") if isinstance(sozlesme, dict) else None
        kod_ham = kimlik.get("kod") if isinstance(kimlik, dict) else None
        kod_temiz = kod_ham.strip() if isinstance(kod_ham, str) else ""
        if kod_temiz and kod_temiz != dosya_kodu:
            hatalar.append(
                f"{anahtar}: 'kimlik.kod' ('{kod_temiz}') dosya adındaki kodla "
                f"('{dosya_kodu}') uyuşmuyor"
            )

        cikti_adi = _beklenen_cikti_adi(sozlesme, dil)
        if cikti_adi:
            alt_klasor = os.path.dirname(anahtar)
            goreli_hedef = f"{alt_klasor}/{cikti_adi}" if alt_klasor else cikti_adi
            yol_anahtar = goreli_hedef.casefold()
            ad_anahtar = cikti_adi.casefold()
            if yol_anahtar in cikti_yollari:
                onceki = cikti_yollari[yol_anahtar]
                hatalar.append(
                    f"{anahtar}: çıktı dosya adı çakışması ('{goreli_hedef}') — "
                    f"'{onceki}' ile aynı çıktıya yazıyor"
                )
            elif ad_anahtar in cikti_adlari:
                onceki = cikti_adlari[ad_anahtar]
                hatalar.append(
                    f"{anahtar}: çıktı dosya adı çakışması ('{cikti_adi}') — "
                    f"'{onceki}' ile aynı çıktı adını üretiyor"
                )
            else:
                cikti_yollari[yol_anahtar] = anahtar
                cikti_adlari[ad_anahtar] = anahtar

        sonuclar[anahtar] = hatalar
    return dict(sorted(sonuclar.items()))


class _ArgParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        print(f"HATA: {message}", file=sys.stderr)
        raise SystemExit(1)


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    ap = _ArgParser(description="Sözleşme (JSON) ve gövde (Markdown) doğrulama kapısı.")
    ap.add_argument("kaynak_klasoru", help="Doğrulanacak <kod>.json + <kod>.md klasörü")
    ap.add_argument("--json", dest="json_rapor", help="Raporu JSON olarak yazılacak dosya yolu")
    ap.add_argument("--profil", help="İsteğe bağlı proje_profili.json (dil ve dil istisnaları)")
    args = ap.parse_args(argv)

    try:
        profil = hafiza.profil_oku(args.profil) if args.profil else None
        sonuclar = dogrula_klasor(args.kaynak_klasoru, *ys_dil.profil_dili(profil), isg_kapsami(profil))
    except (OSError, ValueError) as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 1

    if not sonuclar:
        print(f"HATA: '{args.kaynak_klasoru}' içinde doğrulanacak .json/.md dosyası bulunamadı", file=sys.stderr)
        return 1

    hatali_sayisi = sum(1 for hatalar in sonuclar.values() if hatalar)
    rapor = {
        "klasor": os.path.abspath(args.kaynak_klasoru),
        "toplam": len(sonuclar),
        "hatali": hatali_sayisi,
        "durum": "HATALI" if hatali_sayisi else "GECTI",
        "belgeler": sonuclar,
    }

    if args.json_rapor:
        try:
            ust = os.path.dirname(os.path.abspath(args.json_rapor))
            if ust:
                os.makedirs(ust, exist_ok=True)
            with open(args.json_rapor, "w", encoding="utf-8") as f:
                json.dump(rapor, f, ensure_ascii=False, indent=2)
        except OSError as exc:
            print(f"HATA: JSON raporu yazılamadı: {exc}", file=sys.stderr)
            return 1

    if hatali_sayisi:
        for anahtar, hatalar in sonuclar.items():
            for h in hatalar:
                print(f"HATA: {h}", file=sys.stderr)
        print(
            f"HATA: {len(sonuclar)} belgeden {hatali_sayisi} tanesi doğrulamadan geçemedi.",
            file=sys.stderr,
        )
        return 2

    print(f"TAMAM: {len(sonuclar)} belge doğrulamadan geçti.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
