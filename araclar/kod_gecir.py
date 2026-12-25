#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
kod_gecir.py — Bir skill altindaki dokuman kodlarini esleme tablosuna gore gunceller.

Kullanim:
    py araclar/kod_gecir.py <skill> [--kuru] [--skill-dahil]
    py araclar/kod_gecir.py --onek <dosya|klasor> [<dosya|klasor> ...] [--kuru]

Ne yapar:
  - araclar/kod_esleme/<skill>.json dosyasini okur ({eski_kod: yeni_kod}).
  - skills/<skill>/ altindaki .md dosyalari (varsayilan olarak kok SKILL.md
    haric; --skill-dahil ile acilabilir), scripts/kayitlar_*.py dosyalari ve
    assets/*.json dosyalari uzerinde tam kelime eslesmesiyle
    ((?<![\\w-])KOD(?![\\w-])) tek geciste kod degisimi yapar (Turkce buyuk
    harfli on ekler desteklenir).
  - Senkronlanan ortak dosyalara (_ortak/references/*.md kopyalari ve
    _ortak/scripts/* ortak betikleri) DOKUNMAZ.
  - UTF-8 okur/yazar, satir sonlarini (LF / CRLF) birebir korur.
  - --kuru verilirse hicbir dosyayi degistirmez, yalniz sayilari basar.

  - --onek: esleme dosyasi kullanmadan eski sistem on eklerini 4.0 bicimine
    cevirir; numara degismez (BGYS'nin PR-09 kodu YS-BG-PR-09 olur). Verilen
    yollardaki .md, .json, .py, .txt ve .yml dosyalarinin iceriginde calisir.

Cikis kodlari:
  0 — basarili
  1 — kullanim veya girdi hatasi
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
from collections import Counter

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

VARSAYILAN_ORTAK_REFERANSLAR = frozenset({
    "calisma-ortami.md",
    "denetci-rehberi.md",
    "ideal-sablon.md",
    "kaynak-yazimi.md",
    "olcek-ve-bayraklar.md",
})

VARSAYILAN_ORTAK_BETIKLER = frozenset({
    "ys_docx.py",
    "ys_sablon.py",
    "ys_xlsx.py",
    "sablon_analiz.py",
    "tutarlilik_tarama.py",
    "belge_dogrula.py",
    "render.py",
    "hafiza.py",
    "kapi.py",
    "denetim_paketi.py",
    "iskeletler.json",
    "proje_profili.ornek.json",
})

ATLANAN_KLASORLER = frozenset({"__pycache__", "_to_delete", ".git"})


# 4.0 kod bicimi: eski sistem on eki -> YS-[KISALTMA]
ONEK_ESLEME = {
    "BGYS": "YS-BG",
    "KVYS": "YS-KV",
    "KYS": "YS-KY",
    "ÇYS": "YS-ÇY",
    "İSGYS": "YS-İG",
    "İSYS": "YS-İS",
    "HYYS": "YS-HY",
    "YZYS": "YS-YZ",
    "MMYS": "YS-MM",
}
_ONEK_RE = re.compile(
    rf"(?<![\w.-])({'|'.join(ONEK_ESLEME)})-"
    r"(?=(?:PL|EK|PR|PN|TL|FR|LS|XX)-|[`\"'])"
)
METIN_UZANTILARI = (".md", ".json", ".py", ".txt", ".yml")


def onek_gecir(metin: str) -> tuple[str, int]:
    """Eski sistem on eklerini YS-[KISALTMA] bicimine cevirir; (metin, degisiklik) doner."""
    return _ONEK_RE.subn(lambda m: ONEK_ESLEME[m.group(1)] + "-", metin)


def metin_dosyalari(yol: str) -> list[str]:
    """Verilen dosya veya klasordeki metin dosyalarini sirali dondurur."""
    if os.path.isfile(yol):
        return [yol]
    if not os.path.isdir(yol):
        raise ValueError(f"yol bulunamadi: {yol}")
    bulunan: list[str] = []
    for root, dirs, files in os.walk(yol):
        dirs[:] = sorted(d for d in dirs if d not in ATLANAN_KLASORLER)
        bulunan += [os.path.join(root, f) for f in sorted(files)
                    if f.lower().endswith(METIN_UZANTILARI)]
    return bulunan


def onek_uygula(yollar: list[str], kuru: bool = False) -> list[tuple[str, int]]:
    """onek_gecir'i dosyalara uygular; satir sonlarini korur."""
    sonuc: list[tuple[str, int]] = []
    for yol in [d for y in yollar for d in metin_dosyalari(y)]:
        try:
            with open(yol, "r", encoding="utf-8", newline="") as fh:
                yeni, sayi = onek_gecir(fh.read())
            if sayi and not kuru:
                with open(yol, "w", encoding="utf-8", newline="") as fh:
                    fh.write(yeni)
        except (OSError, UnicodeDecodeError) as exc:
            raise ValueError(f"dosya islenemedi ({yol}): {exc}") from exc
        if sayi:
            sonuc.append((yol, sayi))
    return sonuc


def _utf8_konsol() -> None:
    for akim in (sys.stdout, sys.stderr):
        if hasattr(akim, "reconfigure"):
            try:
                akim.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


class _ArgParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        print(f"HATA: {message}", file=sys.stderr)
        raise SystemExit(1)


def _ortak_dosya_adlari(kok: str) -> tuple[set[str], set[str]]:
    """Senkronlanan ortak referans (.md) ve ortak betik adlarini dondurur."""
    ortak_ref: set[str] = set(VARSAYILAN_ORTAK_REFERANSLAR)
    ref_dizin = os.path.join(kok, "_ortak", "references")
    if os.path.isdir(ref_dizin):
        for yol in glob.glob(os.path.join(ref_dizin, "*.md")):
            if os.path.isfile(yol):
                ortak_ref.add(os.path.basename(yol))

    ortak_betik: set[str] = set(VARSAYILAN_ORTAK_BETIKLER)
    betik_dizin = os.path.join(kok, "_ortak", "scripts")
    if os.path.isdir(betik_dizin):
        for ad in os.listdir(betik_dizin):
            if os.path.isfile(os.path.join(betik_dizin, ad)):
                ortak_betik.add(ad)

    return ortak_ref, ortak_betik


def esleme_yukle(esleme_yolu: str) -> dict[str, str]:
    """Kod esleme JSON dosyasini yukler ve dogrular."""
    if not os.path.isfile(esleme_yolu):
        raise ValueError(f"kod esleme dosyasi bulunamadi: {esleme_yolu}")
    try:
        with open(esleme_yolu, "r", encoding="utf-8") as fh:
            veri = json.load(fh)
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"kod esleme dosyasi okunamadi: {exc}") from exc

    if not isinstance(veri, dict):
        raise ValueError("kod esleme JSON bir nesne (dict) olmalidir.")

    esleme: dict[str, str] = {}
    for eski, yeni in veri.items():
        if not isinstance(eski, str) or not isinstance(yeni, str):
            raise ValueError("kod esleme anahtar ve degerleri metin olmalidir.")
        eski_t = eski.strip()
        yeni_t = yeni.strip()
        if not eski_t or not yeni_t:
            raise ValueError("kod esleme bos anahtar veya deger iceremez.")
        if eski_t != yeni_t:
            esleme[eski_t] = yeni_t
    return esleme


def hedef_dosyalari_bul(
    kok: str,
    skill: str,
    skill_dahil: bool = False,
) -> list[str]:
    """Islenecek .md, scripts/kayitlar_*.py ve assets/*.json dosyalarini sirali dondurur."""
    skill_dizin = os.path.join(kok, "skills", skill)
    if not os.path.isdir(skill_dizin):
        raise ValueError(f"skill klasoru bulunamadi: {skill_dizin}")

    ortak_ref, ortak_betik = _ortak_dosya_adlari(kok)
    skill_kok = os.path.normcase(os.path.abspath(skill_dizin))
    ref_kok = os.path.normcase(os.path.abspath(os.path.join(skill_dizin, "references")))
    hedefler: list[str] = []

    for root, dirs, files in os.walk(skill_dizin):
        dirs[:] = sorted(d for d in dirs if d not in ATLANAN_KLASORLER)
        norm_root = os.path.normcase(os.path.abspath(root))
        for ad in sorted(files):
            if not ad.lower().endswith(".md"):
                continue
            if not skill_dahil and norm_root == skill_kok and ad.upper() == "SKILL.MD":
                continue
            if norm_root == ref_kok and ad in ortak_ref:
                continue
            hedefler.append(os.path.join(root, ad))

    betik_dizin = os.path.join(skill_dizin, "scripts")
    if os.path.isdir(betik_dizin):
        for ad in sorted(os.listdir(betik_dizin)):
            if not (ad.startswith("kayitlar_") and ad.endswith(".py")):
                continue
            if ad in ortak_betik:
                continue
            tam = os.path.join(betik_dizin, ad)
            if os.path.isfile(tam):
                hedefler.append(tam)

    varlik_dizin = os.path.join(skill_dizin, "assets")
    if os.path.isdir(varlik_dizin):
        for ad in sorted(os.listdir(varlik_dizin)):
            if not ad.lower().endswith(".json"):
                continue
            tam = os.path.join(varlik_dizin, ad)
            if os.path.isfile(tam):
                hedefler.append(tam)

    return hedefler


def desen_derle(esleme: dict[str, str]) -> re.Pattern[str] | None:
    """Turkce buyuk harf destekli tam kelime esleme desenini derler."""
    if not esleme:
        return None
    anahtarlar = sorted(esleme.keys(), key=len, reverse=True)
    parca = "|".join(re.escape(k) for k in anahtarlar)
    # Python 3 str regex varsayilan olarak Unicode modundadir; \w Turkce
    # harfleri (I, I-noktali, S-cedilla, G-breve, U-umlaut, O-umlaut, C-cedilla) kapsar.
    return re.compile(rf"(?<![\w-])(?:{parca})(?![\w-])")


def kod_gecir(
    kok: str,
    skill: str,
    kuru: bool = False,
    skill_dahil: bool = False,
) -> tuple[list[tuple[str, int]], Counter[str]]:
    """Verilen skill icin kod gecisini uygular (veya kuru modda sayar)."""
    esleme_yolu = os.path.join(kok, "araclar", "kod_esleme", f"{skill}.json")
    esleme = esleme_yukle(esleme_yolu)
    dosyalar = hedef_dosyalari_bul(kok, skill, skill_dahil=skill_dahil)
    desen = desen_derle(esleme)

    dosya_sonuclari: list[tuple[str, int]] = []
    kod_sayaci: Counter[str] = Counter()

    if desen is None:
        return dosya_sonuclari, kod_sayaci

    for yol in dosyalar:
        try:
            with open(yol, "r", encoding="utf-8", newline="") as fh:
                icerik = fh.read()
        except OSError as exc:
            raise ValueError(f"dosya okunamadi ({yol}): {exc}") from exc

        yerel_sayac = 0

        def _degistir(m: re.Match[str]) -> str:
            nonlocal yerel_sayac
            eski = m.group(0)
            yerel_sayac += 1
            kod_sayaci[eski] += 1
            return esleme[eski]

        yeni_icerik = desen.sub(_degistir, icerik)
        if yerel_sayac > 0:
            goreli = os.path.relpath(yol, kok).replace("\\", "/")
            dosya_sonuclari.append((goreli, yerel_sayac))
            if not kuru:
                try:
                    with open(yol, "w", encoding="utf-8", newline="") as fh:
                        fh.write(yeni_icerik)
                except OSError as exc:
                    raise ValueError(f"dosya yazilamadi ({yol}): {exc}") from exc

    return dosya_sonuclari, kod_sayaci


def main(argv: list[str] | None = None) -> int:
    _utf8_konsol()
    ap = _ArgParser(
        prog="kod_gecir.py",
        description="Skill dokuman kodlarini esleme tablosuna gore YS- kodlarina gecirir.",
    )
    ap.add_argument("skill", nargs="?", help="Skill klasor adi (orn. iso-27001-dokuman-seti)")
    ap.add_argument(
        "--kuru",
        action="store_true",
        help="Dosyalari degistirmeden yalniz degisiklik sayilarini bas",
    )
    ap.add_argument(
        "--skill-dahil",
        action="store_true",
        help="Kok SKILL.md dosyasini da taramaya dahil et (varsayilan: atlanir)",
    )
    ap.add_argument(
        "--kok",
        default=KOK,
        help="Depo kok dizini (varsayilan: betigin ust dizini)",
    )
    ap.add_argument("--onek", nargs="+", metavar="YOL",
                    help="Eski sistem on eklerini verilen dosya/klasorlerde YS-[KIS] bicimine cevir")
    args = ap.parse_args(argv)
    if bool(args.skill) == bool(args.onek):
        ap.error("ya <skill> ya da --onek <yol> verilmelidir")
    if args.onek:
        try:
            sonuc = onek_uygula(args.onek, kuru=args.kuru)
        except ValueError as exc:
            print(f"HATA: {exc}", file=sys.stderr)
            return 1
        for yol, sayi in sonuc:
            print(f"  {yol}: {sayi}")
        print(f"{'[KURU] ' if args.kuru else ''}{len(sonuc)} dosya, {sum(n for _, n in sonuc)} degisiklik")
        return 0

    try:
        dosya_sonuclari, kod_sayaci = kod_gecir(
            args.kok,
            args.skill,
            kuru=args.kuru,
            skill_dahil=args.skill_dahil,
        )
    except ValueError as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 1

    etiket = "[KURU] " if args.kuru else ""
    toplam = sum(n for _, n in dosya_sonuclari)
    print(f"{etiket}{args.skill}: {len(dosya_sonuclari)} dosya, {toplam} degisiklik")
    for goreli, sayi in dosya_sonuclari:
        print(f"  {goreli}: {sayi}")
    if kod_sayaci:
        print("Kod dagilimi:")
        for kod, sayi in sorted(kod_sayaci.items()):
            print(f"  {kod}: {sayi}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
