#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
render.py — Dogrulanmis sozlesme (JSON) + govde (Markdown) kaynaklarindan
ys_docx.standart_belge ile .docx uretir.

Kullanim:
    python render.py <kaynak_klasoru> --cikti <klasor> [--profil proje_profili.json]

Cikis kodlari:
    0  Tum belgeler dogrulandi ve .docx olarak uretildi
    2  Herhangi bir belgede dogrulama hatasi var (hicbir .docx yazilmaz)
    1  Kullanim, dosya veya profil okuma hatasi
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Any

_BU_KLASOR = os.path.dirname(os.path.abspath(__file__))
if _BU_KLASOR not in sys.path:
    sys.path.insert(0, _BU_KLASOR)

import hafiza
from belge_dogrula import (
    _BASLIK_H2_RE,
    _YER_TUTUCU_BOZUK_RE,
    _YER_TUTUCU_RE,
    ciftleri_tara,
    dogrula_belge,
    dogrula_klasor,
)
from ys_docx import Kimlik, standart_belge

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


def _kimlik_kur(sozlesme: dict[str, Any], kurulus: str | None = None) -> Kimlik:
    k = sozlesme["kimlik"]
    kod = k["kod"].strip()
    sistem = k.get("sistem")
    if not sistem and "-" in kod:
        sistem = kod.split("-")[0].strip()

    kw: dict[str, Any] = {
        "kurulus": (kurulus if kurulus is not None else k.get("kurulus", "")) or "",
        "ad": k["ad"].strip(),
        "kod": kod,
        "sistem": sistem or "",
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
    )
    for alan in istege_bagli_alanlar:
        if alan in k and k[alan] is not None:
            kw[alan] = k[alan]
    return Kimlik(**kw)


def _tablo_ogesi_uret(ad: str, sozlesme: dict[str, Any]) -> tuple[str, Any]:
    """{{tablo:<ad>}} yer tutucusunu standart_belge ogesine donusturur."""
    ad = ad.strip()
    tablolar = sozlesme.get("tablolar") or {}

    if ad == "roller" and sozlesme.get("roller"):
        satirlar = [[r["rol"], r["sorumluluk"]] for r in sozlesme["roller"]]
        return ("tablo", (["Rol", "Sorumluluk"], satirlar, [5.0, 11.8]))

    if ad == "olcutler" and sozlesme.get("olcutler"):
        satirlar = [
            [o["ad"], str(o["deger"]), o["birim"], o["siklik"]]
            for o in sozlesme["olcutler"]
        ]
        return ("tablo", (["Ölçüt", "Hedef Değer", "Birim", "Ölçüm Sıklığı"], satirlar, [6.0, 3.0, 3.4, 4.4]))

    if ad == "kayitlar" and sozlesme.get("kayitlar"):
        satirlar = [
            [k["kod"], k["ad"], k["saklama_suresi"], k["sorumlu_rol"]]
            for k in sozlesme["kayitlar"]
        ]
        return ("tablo", (["Kayıt Kodu", "Kayıt Adı", "Saklama Süresi", "Sorumlu Rol"], satirlar, [3.2, 6.4, 3.2, 4.0]))

    if ad == "risk_baglari" and sozlesme.get("risk_baglari"):
        satirlar = [[r["risk_no"], r["kontrol"]] for r in sozlesme["risk_baglari"]]
        return ("tablo", (["Risk No", "Kontrol"], satirlar, [4.0, 12.8]))

    if ad == "ilgili_dokumanlar" and sozlesme.get("ilgili_dokumanlar"):
        satirlar = [[k] for k in sozlesme["ilgili_dokumanlar"]]
        return ("tablo", (["Doküman Kodu"], satirlar, [16.8]))

    if ad in tablolar:
        t = tablolar[ad]
        basliklar = [str(b) for b in t["basliklar"]]
        satirlar = [[str(h) for h in s] for s in t["satirlar"]]
        if ad == "tanimlar" and len(basliklar) == 2 and basliklar == ["Terim", "Tanım"]:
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
    if parca.startswith("[DOLDURULACAK]"):
        cikti.append(("doldurulacak", parca[len("[DOLDURULACAK]"):].strip()))
        return
    cikti.append(("p", _satir_ici_temizle(parca)))


def _ogelerde_yer_tutucu_var_mi(veri: Any) -> bool:
    if isinstance(veri, str):
        return bool(_YER_TUTUCU_BOZUK_RE.search(veri))
    if isinstance(veri, (list, tuple)):
        return any(_ogelerde_yer_tutucu_var_mi(x) for x in veri)
    return False


def _govde_cozumle(govde: str, sozlesme: dict[str, Any]) -> list[tuple[str, Any]]:
    """Markdown govdesini ys_docx.standart_belge bolum listesine donusturur."""
    ogeler: list[tuple[str, Any]] = []
    satirlar = govde.splitlines()
    i = 0
    n = len(satirlar)
    bolum_no = 0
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
            ogeler.append(_tablo_ogesi_uret(m_tablo.group(1), sozlesme))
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
            if metin.upper().startswith("NOT:"):
                metin = metin[4:].strip()
            if metin:
                ogeler.append(("not", _satir_ici_temizle(metin)))
            continue

        # Madde listesi (- veya *)
        m_madde = _MADDE_RE.match(temiz)
        if m_madde:
            tamponu_bosalt()
            maddeler: list[str] = []
            while i < n:
                mm = _MADDE_RE.match(satirlar[i].strip())
                if not mm:
                    break
                maddeler.append(_satir_ici_temizle(mm.group(1).strip()))
                i += 1
            ogeler.append(("madde", maddeler))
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
            ogeler.append(("numara", numaralar))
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


def render_bir(
    sozlesme_yolu: str,
    govde_yolu: str,
    cikti: str,
    logo: str | None = None,
    sablon: str | None = None,
    sablon_modu: str = "karma",
    kurulus: str | None = None,
) -> str:
    """Tek bir <kod>.json + <kod>.md ciftini dogrular ve .docx olarak uretir.

    Dogrulama hatasi varsa hicbir dosya yazmadan ValueError firlatir.
    cikti: hedef klasor veya .docx dosya yolu.
    Donus: olusturulan .docx dosyasinin yolu.
    """
    with open(sozlesme_yolu, encoding="utf-8-sig") as f:
        sozlesme = json.load(f)
    with open(govde_yolu, encoding="utf-8-sig") as f:
        govde = f.read()

    hatalar = dogrula_belge(sozlesme, govde)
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

    kimlik = _kimlik_kur(sozlesme, kurulus=kurulus)
    bolumler = _govde_cozumle(govde, sozlesme)
    if _ogelerde_yer_tutucu_var_mi(bolumler):
        raise ValueError(f"{kimlik.kod}: çözümlenmemiş '{{{{tablo' yer tutucusu kaldı")
    belge = standart_belge(
        kimlik,
        bolumler,
        logo=logo,
        sablon=sablon,
        sablon_modu=sablon_modu,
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
    }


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
    ap.add_argument("kaynak_klasoru", help="Doğrulanıp basılacak <kod>.json + <kod>.md klasörü")
    ap.add_argument("--cikti", required=True, help="Üretilen .docx dosyalarının yazılacağı klasör")
    ap.add_argument("--profil", help="İsteğe bağlı proje_profili.json yolu")
    args = ap.parse_args(argv)

    profil_ayar: dict[str, Any] = {
        "kurulus": None,
        "logo": None,
        "sablon": None,
        "sablon_modu": "karma",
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
        dogrulama = dogrula_klasor(args.kaynak_klasoru)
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
    hedefler_yol: dict[str, str] = {}
    hedefler_ad: dict[str, str] = {}
    for anahtar, yollar in ciftler.items():
        try:
            with open(yollar["json"], encoding="utf-8-sig") as f:
                sozlesme_on = json.load(f)
            kimlik_on = _kimlik_kur(sozlesme_on, kurulus=profil_ayar["kurulus"])
        except Exception as exc:
            print(f"HATA: {anahtar}: {exc}", file=sys.stderr)
            return 2
        alt_klasor = os.path.dirname(anahtar)
        hedef_klasor = os.path.join(args.cikti, alt_klasor) if alt_klasor else args.cikti
        dosya_adi = kimlik_on.dosya_adi()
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

    uretilenler: list[str] = []
    for anahtar, yollar in ciftler.items():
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
            )
        except Exception as exc:
            print(f"HATA: {anahtar}: {exc}", file=sys.stderr)
            return 2
        uretilenler.append(yol)

    print(f"TAMAM: {len(uretilenler)} belge üretildi -> {args.cikti}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
