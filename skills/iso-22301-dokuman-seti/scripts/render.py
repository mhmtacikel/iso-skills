#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
render.py — Dogrulanmis sozlesme (JSON) + govde (Markdown) kaynaklarindan
ys_docx.standart_belge ile .docx uretir.

Kullanim:
    python render.py <kaynak_klasoru> --cikti <klasor> [--profil proje_profili.json]

Cikis kodlari:
    0  Tum belgeler dogrulandi ve .docx olarak uretildi
    2  Herhangi bir belgede dogrulama hatasi var veya butun belgeler bilgi bekliyor (hicbir .docx yazilmaz)
    1  Kullanim, dosya, profil veya on bilgi kaydi okuma hatasi

Profilin projesinde on bilgi kaydi varsa bilgi bekleyen belge basilmaz, digerleri basilir.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

_BU_KLASOR = os.path.dirname(os.path.abspath(__file__))
if _BU_KLASOR not in sys.path:
    sys.path.insert(0, _BU_KLASOR)

import hafiza
import kapi
import surec as surec_tanimi
import ys_dil
import ys_kimlik
import ys_risk
from belge_dogrula import (
    _BASLIK_H2_RE,
    _YER_TUTUCU_BOZUK_RE,
    _YER_TUTUCU_RE,
    ciftleri_tara,
    dogrula_belge,
    dogrula_klasor,
    isg_basliklari,
    isg_kapsami,
    standart_kodlari,
    tur_kodu_coz,
)
from docx.oxml.ns import qn

from ys_docx import Kimlik, standart_belge, surec_karti

_BASLIK_H3_RE = re.compile(r"^###\s+(?!#)(.+?)\s*$")
_BASLIK_H4_RE = re.compile(r"^####\s+(?!#)(.+?)\s*$")
_MADDE_RE = re.compile(r"^[-*]\s+(.+)$")
_NUMARA_RE = re.compile(r"^\d+\.\s+(.+)$")
_NOT_RE = re.compile(r"^>\s?(.*)$")
_TABLO_AYIRICI_RE = re.compile(r"^\s*\|?(?:\s*:?-+:?\s*\|)+\s*:?-+:?\s*\|?\s*$")


def _satir_ici_temizle(metin: str) -> str:
    """Duz metin paragraflarinda kalan Markdown vurgularini temizler."""
    metin = re.sub(r"\*\*(.+?)\*\*", r"\1", metin)
    metin = re.sub(r"`([^`]+)`", r"\1", metin)
    return metin


def _kimlik_kur(sozlesme: dict[str, Any], kurulus: str | None = None,
                dil: str = "tr", esas_dil: str = "") -> Kimlik:
    k = sozlesme["kimlik"]
    kod = k["kod"].strip()
    sistem = k.get("sistem")
    if not sistem:
        cozum = hafiza.kod_coz(kod)
        if cozum:
            sistem = hafiza.KISALTMA_SISTEMI.get(cozum["kisaltma"], cozum["onek"])
        elif "-" in kod:
            sistem = kod.split("-")[0].strip()

    kw: dict[str, Any] = {
        "kurulus": (kurulus if kurulus is not None else k.get("kurulus", "")) or "",
        "ad": k["ad"].strip(),
        "kod": kod,
        "sistem": sistem or "",
        "dil": dil,
        "esas_dil": esas_dil,
    }
    istege_bagli_alanlar = (
        "standart",
        "revizyon",
        "tarih",
        "hazirlayan",
        "kontrol_eden",
        "onaylayan",
        "gizlilik",
        "kapsam_notu",
        "ek_alanlar",
        "tur",
        "durum",
        "sahip_rol",
        "gozden_gecirme",
        "erisim_grubu",
        "saklama_suresi",
        "standart_maddeleri",
        "dil",
        "esas_dil",
        "onay_gerekcesi",
    )
    for alan in istege_bagli_alanlar:
        if alan in k and k[alan] is not None:
            kw[alan] = k[alan]
    return Kimlik(**kw)


def _tablo_ogesi_uret(ad: str, sozlesme: dict[str, Any], dil: str = "tr",
                      standartlar: tuple[str, ...] | list[str] = (),
                      ust_roller: tuple[str, ...] | list[str] = ()) -> tuple[str, Any]:
    """{{tablo:<ad>}} yer tutucusunu standart_belge ogesine donusturur."""
    ad = ad.strip()
    tablolar = sozlesme.get("tablolar") or {}

    if ad in ys_risk.RISK_TABLOLARI:
        return ("tablo", ys_risk.hazir_tablo(ad, sozlesme["kimlik"]["kod"].strip(), standartlar, dil, ust_roller))

    def e(*basliklar: str) -> list[str]:
        return [ys_dil.etiket(b, dil) for b in basliklar]

    if ad == "roller" and sozlesme.get("roller"):
        satirlar = [[r["rol"], r["sorumluluk"]] for r in sozlesme["roller"]]
        return ("tablo", (e("Rol", "Sorumluluk"), satirlar, [5.0, 11.8]))

    if ad == "olcutler" and sozlesme.get("olcutler"):
        satirlar = [
            [o["ad"], str(o["deger"]).replace("<=", "≤").replace(">=", "≥"), o["birim"], o["siklik"]]
            for o in sozlesme["olcutler"]
        ]
        return ("tablo", (e("Ölçüt", "Hedef Değer", "Birim", "Ölçüm Sıklığı"), satirlar, [6.0, 3.0, 3.4, 4.4]))

    if ad == "kayitlar" and sozlesme.get("kayitlar"):
        satirlar = [
            [k["kod"], k["ad"], k["saklama_suresi"], k["sorumlu_rol"]]
            for k in sozlesme["kayitlar"]
        ]
        return ("tablo", (e("Kayıt Kodu", "Kayıt Adı", "Saklama Süresi", "Sorumlu Rol"), satirlar, [3.2, 6.4, 3.2, 4.0]))

    if ad == "risk_baglari" and sozlesme.get("risk_baglari"):
        satirlar = [[r["risk_no"], r["kontrol"]] for r in sozlesme["risk_baglari"]]
        return ("tablo", (e("Risk No", "Kontrol"), satirlar, [4.0, 12.8]))

    if ad == "ilgili_dokumanlar" and sozlesme.get("ilgili_dokumanlar"):
        # Hedef burada koddur; render_bir onu belge adina ve goreli yola cevirir.
        return ("koprular", [(k, k) for k in sozlesme["ilgili_dokumanlar"]])

    if ad in tablolar:
        t = tablolar[ad]
        basliklar = [str(b) for b in t["basliklar"]]
        satirlar = [[str(h) for h in s] for s in t["satirlar"]]
        if ad == "tanimlar" and len(basliklar) == 2 and basliklar == e("Terim", "Tanım"):
            return ("tanimlar", satirlar)
        if t.get("genislikler"):
            return ("tablo", (basliklar, satirlar, t["genislikler"]))
        return ("tablo", (basliklar, satirlar))

    raise ValueError(f"Tanımsız tablo yer tutucusu: '{{{{tablo:{ad}}}}}'")


def _pipe_satir_bol(satir: str) -> list[str]:
    temiz = satir.strip()
    if temiz.startswith("|"):
        temiz = temiz[1:]
    if temiz.endswith("|"):
        temiz = temiz[:-1]
    return [_satir_ici_temizle(h.strip()) for h in temiz.split("|")]


def _paragraf_ekle(metin: str, cikti: list[tuple[str, Any]]) -> None:
    parca = metin.strip()
    if not parca:
        return
    for isaret in ("[DOLDURULACAK]", ys_dil.etiket("[DOLDURULACAK]", "en")):
        if parca.startswith(isaret):
            cikti.append(("doldurulacak", parca[len(isaret):].strip()))
            return
    cikti.append(("p", _satir_ici_temizle(parca)))


def _ogelerde_yer_tutucu_var_mi(veri: Any) -> bool:
    if isinstance(veri, str):
        return bool(_YER_TUTUCU_BOZUK_RE.search(veri))
    if isinstance(veri, (list, tuple)):
        return any(_ogelerde_yer_tutucu_var_mi(x) for x in veri)
    return False


def _govde_cozumle(govde: str, sozlesme: dict[str, Any], dil: str = "tr",
                   standartlar: tuple[str, ...] | list[str] = (),
                   ust_roller: tuple[str, ...] | list[str] = ()) -> list[tuple[str, Any]]:
    """Markdown govdesini ys_docx.standart_belge bolum listesine donusturur."""
    ogeler: list[tuple[str, Any]] = []
    satirlar = govde.splitlines()
    i = 0
    n = len(satirlar)
    bolum_no = 0
    alt_madde_sonu = -1     # numarali listenin girintili alt maddeleri burada bittiyse liste surer
    paragraf_tampon: list[str] = []

    def tamponu_bosalt() -> None:
        if paragraf_tampon:
            _paragraf_ekle(" ".join(paragraf_tampon), ogeler)
            paragraf_tampon.clear()

    while i < n:
        satir = satirlar[i]
        temiz = satir.strip()

        if not temiz:
            tamponu_bosalt()
            i += 1
            continue

        # Kod blogu (varsa duz paragraf olarak aktar)
        if temiz.startswith("```"):
            tamponu_bosalt()
            i += 1
            kod_satirlari: list[str] = []
            while i < n and not satirlar[i].strip().startswith("```"):
                kod_satirlari.append(satirlar[i])
                i += 1
            if i < n:
                i += 1
            if kod_satirlari:
                ogeler.append(("p", "\n".join(kod_satirlari)))
            continue

        # Basliklar: ## -> numarali h1, ### -> numarasiz h2, #### -> numarasiz h3
        m_h2 = _BASLIK_H2_RE.match(satir)
        if m_h2:
            tamponu_bosalt()
            bolum_no += 1
            ogeler.append(("h1", f"{bolum_no}. {m_h2.group(1).strip()}"))
            i += 1
            continue

        m_h3 = _BASLIK_H3_RE.match(satir)
        if m_h3:
            tamponu_bosalt()
            ogeler.append(("h2", m_h3.group(1).strip()))
            i += 1
            continue

        m_h4 = _BASLIK_H4_RE.match(satir)
        if m_h4:
            tamponu_bosalt()
            ogeler.append(("h3", m_h4.group(1).strip()))
            i += 1
            continue

        # Tek satir tablo yer tutucusu
        m_tablo = _YER_TUTUCU_RE.fullmatch(temiz)
        if m_tablo:
            tamponu_bosalt()
            ogeler.append(_tablo_ogesi_uret(m_tablo.group(1), sozlesme, dil, standartlar, ust_roller))
            i += 1
            continue

        # Alinti / not kutusu (> ...)
        m_not = _NOT_RE.match(temiz)
        if m_not:
            tamponu_bosalt()
            not_satirlari: list[str] = []
            while i < n:
                mn = _NOT_RE.match(satirlar[i].strip())
                if not mn:
                    break
                not_satirlari.append(mn.group(1).strip())
                i += 1
            metin = " ".join(s for s in not_satirlari if s)
            metin = re.sub(r"^NOTE?:\s*", "", metin, flags=re.IGNORECASE)
            if metin:
                ogeler.append(("not", _satir_ici_temizle(metin)))
            continue

        # Madde listesi (- veya *)
        m_madde = _MADDE_RE.match(temiz)
        if m_madde:
            tamponu_bosalt()
            alt_madde = satir[:1].isspace() and bool(ogeler) and ogeler[-1][0].startswith("numara")
            maddeler: list[str] = []
            while i < n:
                mm = _MADDE_RE.match(satirlar[i].strip())
                if not mm:
                    break
                maddeler.append(_satir_ici_temizle(mm.group(1).strip()))
                i += 1
            ogeler.append(("madde", maddeler))
            if alt_madde:
                alt_madde_sonu = len(ogeler)
            continue

        # Numarali liste (1. ...)
        m_num = _NUMARA_RE.match(temiz)
        if m_num:
            tamponu_bosalt()
            numaralar: list[str] = []
            while i < n:
                mn = _NUMARA_RE.match(satirlar[i].strip())
                if not mn:
                    break
                numaralar.append(_satir_ici_temizle(mn.group(1).strip()))
                i += 1
            ogeler.append(("numara_devam" if len(ogeler) == alt_madde_sonu else "numara", numaralar))
            continue

        # Markdown boru tablosu (yedek destek)
        if "|" in temiz and i + 1 < n and _TABLO_AYIRICI_RE.match(satirlar[i + 1].strip()):
            tamponu_bosalt()
            basliklar = _pipe_satir_bol(satir)
            i += 2
            tablo_satirlari: list[list[str]] = []
            while i < n and "|" in satirlar[i] and satirlar[i].strip():
                tablo_satirlari.append(_pipe_satir_bol(satirlar[i]))
                i += 1
            ogeler.append(("tablo", (basliklar, tablo_satirlari)))
            continue

        paragraf_tampon.append(temiz)
        i += 1

    tamponu_bosalt()
    return ogeler


def _koprulari_coz(bolumler: list[tuple[str, Any]], dizin: dict[str, str], adlar: dict[str, str],
                   klasor: str) -> list[tuple[str, Any]]:
    """Ilgili dokuman kodlarini "KOD Ad" metnine ve ciktiya gore goreli yola cevirir; dosya yoksa duz metin."""
    def coz(kod: str) -> tuple[str, str | None]:
        yol = dizin.get(kod)
        ad = os.path.splitext(os.path.basename(yol))[0] if yol else f"{kod} {adlar.get(kod, '')}".strip()
        return ad, os.path.relpath(yol, klasor) if yol else None
    return [(tip, [coz(kod) for kod, _ in veri]) if tip == "koprular" else (tip, veri) for tip, veri in bolumler]


def _isg_basliklari(ogeler: list[tuple[str, Any]], tur: str, dil: str, isg: bool) -> list[tuple[str, Any]]:
    """Kapsama gore degisen bolum basligini ciktida gecerli bicimiyle yazar."""
    for bicimler, anahtar in isg_basliklari(tur, dil, isg).values():
        hedef = ys_dil.etiket(anahtar, dil)
        ogeler = [(t, f"{b.split('. ', 1)[0]}. {hedef}") if t == "h1" and b.split(". ", 1)[-1] in bicimler else (t, b)
                  for t, b in ogeler]
    return ogeler


def belge_oku(sozlesme_yolu: str, govde_yolu: str, kurulus: str | None = None, dil: str = "tr", esas_dil: str = "",
              istisnalar: tuple[str, ...] | list[str] = (), isg: bool | None = None,
              standartlar: tuple[str, ...] | list[str] = (),
              ust_roller: tuple[str, ...] | list[str] = ()) -> tuple[Kimlik, list[tuple[str, Any]]]:
    """<kod>.json + <kod>.md ciftini dogrular; (kimlik, bolum ogeleri) doner. Hata varsa ValueError."""
    with open(sozlesme_yolu, encoding="utf-8-sig") as f:
        sozlesme = json.load(f)
    with open(govde_yolu, encoding="utf-8-sig") as f:
        govde = f.read()

    hatalar = dogrula_belge(sozlesme, govde, dil, istisnalar, isg)
    json_kok = os.path.splitext(os.path.basename(sozlesme_yolu))[0]
    kimlik_ham = sozlesme.get("kimlik") if isinstance(sozlesme, dict) else None
    kod_ham = kimlik_ham.get("kod") if isinstance(kimlik_ham, dict) else None
    kod_temiz = kod_ham.strip() if isinstance(kod_ham, str) else ""
    if hafiza.DOKUMAN_KOD_RE.fullmatch(json_kok) and kod_temiz and kod_temiz != json_kok:
        hatalar.append(
            f"{json_kok}: 'kimlik.kod' ('{kod_temiz}') dosya adındaki kodla "
            f"('{json_kok}') uyuşmuyor"
        )
    if hatalar:
        raise ValueError("\n".join(hatalar))

    kimlik = _kimlik_kur(sozlesme, kurulus=kurulus, dil=dil, esas_dil=esas_dil)
    bolumler = _govde_cozumle(govde, sozlesme, kimlik.dil, standartlar, ust_roller)
    if isg is not None:
        bolumler = _isg_basliklari(bolumler, tur_kodu_coz(kimlik.kod), kimlik.dil, isg)
    if _ogelerde_yer_tutucu_var_mi(bolumler):
        raise ValueError(f"{kimlik.kod}: çözümlenmemiş '{{{{tablo' yer tutucusu kaldı")
    return kimlik, bolumler


def render_bir(
    sozlesme_yolu: str,
    govde_yolu: str,
    cikti: str,
    logo: str | None = None,
    sablon: str | None = None,
    sablon_modu: str = "karma",
    kurulus: str | None = None,
    dil: str = "tr",
    esas_dil: str = "",
    istisnalar: tuple[str, ...] | list[str] = (),
    tema: dict[str, str] | None = None,
    dizin: dict[str, str] | None = None,
    adlar: dict[str, str] | None = None,
    isg: bool | None = None,
    standartlar: tuple[str, ...] | list[str] = (),
    ust_roller: tuple[str, ...] | list[str] = (),
) -> str:
    """Tek bir <kod>.json + <kod>.md ciftini dogrular ve .docx olarak uretir.

    Dogrulama hatasi varsa hicbir dosya yazmadan ValueError firlatir.
    cikti: hedef klasor veya .docx dosya yolu.
    dizin: {kod: dosya yolu}, adlar: {kod: dokuman adi}; ilgili dokuman kopruleri icin.
    Donus: olusturulan .docx dosyasinin yolu.
    """
    kimlik, bolumler = belge_oku(sozlesme_yolu, govde_yolu, kurulus, dil, esas_dil, istisnalar, isg, standartlar, ust_roller)
    klasor = os.path.dirname(os.path.abspath(cikti)) if cikti.lower().endswith(".docx") else os.path.abspath(cikti)
    bolumler = _koprulari_coz(bolumler, dizin or {}, adlar or {}, klasor)
    belge = standart_belge(
        kimlik,
        bolumler,
        logo=logo,
        sablon=sablon,
        sablon_modu=sablon_modu,
        tema=tema,
    )

    if cikti.lower().endswith(".docx"):
        hedef = cikti
    else:
        os.makedirs(cikti, exist_ok=True)
        hedef = os.path.join(cikti, kimlik.dosya_adi())
    return belge.kaydet(hedef)


def _profil_oku(profil_yolu: str) -> dict[str, Any]:
    with open(profil_yolu, encoding="utf-8-sig") as f:
        veri = json.load(f)
    if not isinstance(veri, dict):
        raise ValueError("Profil dosyası JSON nesnesi olmalı")

    firma = veri.get("firma") if isinstance(veri.get("firma"), dict) else {}
    kk = veri.get("kurumsal_kimlik") if isinstance(veri.get("kurumsal_kimlik"), dict) else {}
    baz = hafiza.proje_koku(profil_yolu)

    unvan = firma.get("unvan")
    sablon_modu = kk.get("sablon_modu") or "karma"
    return {
        "kurulus": unvan.strip() if isinstance(unvan, str) and unvan.strip() else None,
        "logo": hafiza.profil_yolu_coz(kk.get("logo"), baz),
        "sablon": hafiza.profil_yolu_coz(kk.get("sablon"), baz),
        "sablon_modu": sablon_modu,
        "tema": ys_kimlik.docx_temasi(ys_kimlik.profil_paleti(veri)),
        "adlar": {d["kod"]: d.get("ad") or "" for d in veri.get("dokumanlar") or []
                  if isinstance(d, dict) and d.get("kod")},
        "isg": isg_kapsami(veri),
        "standartlar": standart_kodlari(veri),
        "ust_roller": veri.get("risk_kabul_ust_yonetim_rolleri") or [],
        **_dil_ayari(veri),
    }


def _dil_ayari(profil: dict[str, Any] | None) -> dict[str, Any]:
    dil, istisnalar = ys_dil.profil_dili(profil)
    return {"dil": dil, "istisnalar": istisnalar, "esas_dil": (profil or {}).get("esas_dil") or ""}


def kart_kur(surec_yolu: str, profil_yolu: str, cikti: str) -> tuple[Any, str]:
    """Surec dosyasindan karti kurar; (belge, hedef yol) doner, dosya yazmaz."""
    profil = hafiza.profil_oku(profil_yolu)
    ayar = _profil_oku(profil_yolu)
    dil = ayar["dil"]
    s = surec_tanimi.surec_oku(surec_yolu)
    hatalar = surec_tanimi.surec_dogrula(s)
    if hatalar:
        raise ValueError("\n".join(hatalar))
    belge = s.get("belge") or {}
    eksik = ys_dil.etiket("[DOLDURULACAK]", dil)
    kimlik = Kimlik(
        kurulus=ayar["kurulus"] or "", kod=s["kart"], dil=dil, esas_dil=ayar["esas_dil"],
        ad=f"{ys_dil.etiket('Süreç Kartı', dil)} - {s['ad']}", sahip_rol=s["sahip_rol"],
        **{"hazirlayan": s["sahip_rol"], "onaylayan": eksik, "tarih": eksik, **belge})
    dizin = hafiza.belge_dizini(hafiza.proje_koku(profil_yolu), dil, cikti)
    d = surec_karti(
        s, kimlik, logo=ayar["logo"], sablon=ayar["sablon"], sablon_modu=ayar["sablon_modu"], tema=ayar["tema"],
        surec_adlari={x["no"]: x["ad"] for x in profil.get("surecler") or []},
        baglantilar={kod: os.path.relpath(yol, cikti) for kod, yol in dizin.items()})
    if dil != "tr":
        metin = "\n".join(t.text or "" for t in d.doc.element.body.iter(qn("w:t")))
        kalan = ys_dil.turkce_kalinti(metin, ayar["istisnalar"])
        if kalan:
            raise ValueError(f"{s['kart']}: İngilizce kartta Türkçe metin kaldı: {', '.join(kalan[:15])}")
    return d, os.path.join(cikti, kimlik.dosya_adi())


def _kartlari_bas(surec_yollari: list[str], profil_yolu: str, cikti: str) -> int:
    kartlar, hata = [], False
    for yol in surec_yollari:
        try:
            kartlar.append(kart_kur(yol, profil_yolu, cikti))
        except (OSError, ValueError) as exc:
            hata = True
            for satir in str(exc).splitlines():
                print(f"HATA: {satir}", file=sys.stderr)
    if hata:
        print("HATA: Doğrulama hatası var; hiçbir süreç kartı yazılmadı.", file=sys.stderr)
        return 2
    for d, hedef in kartlar:
        d.kaydet(hedef)
    print(f"TAMAM: {len(kartlar)} süreç kartı üretildi -> {cikti}")
    return 0


class _ArgParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        print(f"HATA: {message}", file=sys.stderr)
        raise SystemExit(1)


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    ap = _ArgParser(description="Sözleşme (JSON) + gövde (Markdown) kaynaklarından .docx üretir.")
    ap.add_argument("kaynak_klasoru", nargs="?", help="Doğrulanıp basılacak <kod>.json + <kod>.md klasörü")
    ap.add_argument("--cikti", required=True, help="Üretilen .docx dosyalarının yazılacağı klasör")
    ap.add_argument("--profil", help="İsteğe bağlı proje_profili.json yolu")
    ap.add_argument("--surec", nargs="+", metavar="SR-NN.json",
                    help="Süreç dosyalarından süreç kartı üretir (--profil gerekir)")
    args = ap.parse_args(argv)
    if bool(args.kaynak_klasoru) == bool(args.surec):
        ap.error("kaynak klasörü veya --surec verin (ikisinden biri)")
    if args.surec:
        if not args.profil:
            ap.error("--surec için --profil gerekir")
        return _kartlari_bas(args.surec, args.profil, args.cikti)

    profil_ayar: dict[str, Any] = {
        "kurulus": None,
        "logo": None,
        "sablon": None,
        "sablon_modu": "karma",
        "tema": None,
        "isg": None,
        "standartlar": [],
        "ust_roller": [],
        **_dil_ayari(None),
    }
    if args.profil:
        try:
            profil_ayar = _profil_oku(args.profil)
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            print(f"HATA: Profil okunamadı ({args.profil}): {exc}", file=sys.stderr)
            return 1
        for alan, etiket in (("logo", "logo"), ("sablon", "şablon")):
            yol = profil_ayar[alan]
            if yol and not os.path.isfile(yol):
                print(
                    f"HATA: Profilde belirtilen {etiket} dosyası bulunamadı: {yol}",
                    file=sys.stderr,
                )
                return 2

    try:
        dogrulama = dogrula_klasor(args.kaynak_klasoru, profil_ayar["dil"], profil_ayar["istisnalar"],
                                   profil_ayar["isg"])
    except OSError as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 1

    if not dogrulama:
        print(f"HATA: '{args.kaynak_klasoru}' içinde basılacak .json/.md dosyası bulunamadı", file=sys.stderr)
        return 1

    hatalilar = {k: v for k, v in dogrulama.items() if v}
    if hatalilar:
        for hatalar in hatalilar.values():
            for h in hatalar:
                print(f"HATA: {h}", file=sys.stderr)
        print(
            f"HATA: {len(hatalilar)} belgede doğrulama hatası var; hiçbir .docx yazılmadı.",
            file=sys.stderr,
        )
        return 2

    ciftler = ciftleri_tara(args.kaynak_klasoru)
    kaynak = Path(args.kaynak_klasoru).resolve()
    kok = hafiza.proje_koku(args.profil) if args.profil else next(
        (str(k) for k in (kaynak, *kaynak.parents) if (k / "00_HAFIZA").is_dir()), None)
    try:
        bekleyen = kapi.bekleyen_belgeler(kok)
    except ValueError as exc:
        print(f"HATA: Ön bilgi kaydı okunamadı: {exc}", file=sys.stderr)
        return 1
    atlanan = {a: os.path.basename(a).replace(".", "-") for a in ciftler
               if os.path.basename(a).replace(".", "-") in bekleyen}
    eski_kopya: dict[str, str] = {}      # atlanan belgenin onceden basilmis dosyasi
    hedefler_yol: dict[str, str] = {}
    hedefler_ad: dict[str, str] = {}
    bu_basim: dict[str, str] = {}
    for anahtar, yollar in ciftler.items():
        try:
            with open(yollar["json"], encoding="utf-8-sig") as f:
                sozlesme_on = json.load(f)
            kimlik_on = _kimlik_kur(sozlesme_on, kurulus=profil_ayar["kurulus"], dil=profil_ayar["dil"])
        except Exception as exc:
            print(f"HATA: {anahtar}: {exc}", file=sys.stderr)
            return 2
        alt_klasor = os.path.dirname(anahtar)
        hedef_klasor = os.path.join(args.cikti, alt_klasor) if alt_klasor else args.cikti
        dosya_adi = kimlik_on.dosya_adi(".pptx" if kimlik_on.kod == hafiza.EL_KITABI_KODU else ".docx")
        hedef_yol = os.path.normcase(os.path.abspath(os.path.join(hedef_klasor, dosya_adi)))
        ad_anahtar = dosya_adi.casefold()
        if hedef_yol in hedefler_yol:
            print(
                f"HATA: {anahtar}: çıktı dosya adı çakışması ('{dosya_adi}') — "
                f"'{hedefler_yol[hedef_yol]}' ile aynı çıktıya yazıyor; hiçbir .docx yazılmadı.",
                file=sys.stderr,
            )
            return 2
        if ad_anahtar in hedefler_ad:
            print(
                f"HATA: {anahtar}: çıktı dosya adı çakışması ('{dosya_adi}') — "
                f"'{hedefler_ad[ad_anahtar]}' ile aynı çıktı adını üretiyor; hiçbir .docx yazılmadı.",
                file=sys.stderr,
            )
            return 2
        hedefler_yol[hedef_yol] = anahtar
        hedefler_ad[ad_anahtar] = anahtar
        if anahtar not in atlanan:
            bu_basim[kimlik_on.kod] = os.path.abspath(os.path.join(hedef_klasor, dosya_adi))
        elif os.path.isfile(os.path.join(hedef_klasor, dosya_adi)):
            eski_kopya[anahtar] = os.path.join(hedef_klasor, dosya_adi)

    # Kopru hedefi: once bu basimda yazilacak belge, sonra projede duran dosya.
    dizin = {**(hafiza.belge_dizini(kok, profil_ayar["dil"], args.cikti) if kok else {}), **bu_basim}
    for kod in [k for k in dizin if k.replace(".", "-") in atlanan.values()]:
        eski = dizin.pop(kod)
        for anahtar, atlanan_kod in atlanan.items():
            if atlanan_kod == kod.replace(".", "-"):
                eski_kopya.setdefault(anahtar, eski)
    for anahtar, kod in atlanan.items():
        ek = f"; eski kopya duruyor: {eski_kopya[anahtar]}" if anahtar in eski_kopya else ""
        print(f"ATLANDI: {kod}: bilgi eksik, basılmadı (cevapsız soru: {', '.join(bekleyen[kod])}){ek}")
    if atlanan and len(atlanan) == len(ciftler):
        print("HATA: Bütün belgeler bilgi bekliyor; hiçbir .docx yazılmadı.", file=sys.stderr)
        return 2

    uretilenler: list[str] = []
    kitap = False
    for anahtar, yollar in ciftler.items():
        if anahtar in atlanan:
            continue
        if os.path.basename(anahtar) == hafiza.EL_KITABI_KODU:
            kitap = True
            continue
        alt_klasor = os.path.dirname(anahtar)
        hedef_klasor = os.path.join(args.cikti, alt_klasor) if alt_klasor else args.cikti
        try:
            yol = render_bir(
                yollar["json"],
                yollar["md"],
                hedef_klasor,
                logo=profil_ayar["logo"],
                sablon=profil_ayar["sablon"],
                sablon_modu=profil_ayar["sablon_modu"],
                kurulus=profil_ayar["kurulus"],
                dil=profil_ayar["dil"],
                esas_dil=profil_ayar["esas_dil"],
                istisnalar=profil_ayar["istisnalar"],
                tema=profil_ayar["tema"],
                dizin=dizin,
                adlar=profil_ayar.get("adlar"),
                isg=profil_ayar["isg"],
                standartlar=profil_ayar["standartlar"],
                ust_roller=profil_ayar["ust_roller"],
            )
        except Exception as exc:
            print(f"HATA: {anahtar}: {exc}", file=sys.stderr)
            return 2
        uretilenler.append(yol)

    print(f"TAMAM: {len(uretilenler)} belge üretildi -> {args.cikti}")
    if kitap:
        print(f"NOT: {hafiza.EL_KITABI_KODU} doğrulandı; PowerPoint olarak ys_pptx.py basar.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
