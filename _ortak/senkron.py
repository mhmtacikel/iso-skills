#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
senkron.py — Ortak motoru (_ortak/scripts) tum iso-*-dokuman-seti skill'lerine ve
ortak referanslari (_ortak/references/*.md) tum iso-*-dokuman-seti +
iso-entegre-yonetim-sistemi skill'lerine kopyalar; sapma olup olmadigini dogrular.
Taslaklari (_ortak/taslaklar) betik alan butun skill'lerin assets/taslaklar klasorune kopyalar.
iso-surdurme ortak motoru, kendi betiklerini (SURDURME) ve iki ortak referansi alir.
iso-on-analiz ortak motoru, ON_ANALIZ_REF referanslarini ve her dokuman setinin surec kutuphanesini
assets/surec_kutuphaneleri/<std>.json olarak alir.
Bu dosya skill paketine girmez; bakim aracidir.

    python _ortak/senkron.py           # kopyala
    python _ortak/senkron.py --kontrol  # yalniz dogrula (sapma varsa cikis kodu 1)

Neden: claude.ai'deki her skill ayri plugin olarak yuklenir ve dosya paylasamaz;
motor her skill'de kopya olarak durmak zorunda. Kopyalar elle duzenlenirse
ayrisir (2.0.0 oncesinde 45001'in motoru digerlerinden farkliydi). Tek kaynak
burasidir; motoru yalniz _ortak/scripts icinde degistir, sonra bunu calistir.
"""
from __future__ import annotations

import filecmp
import glob
import os
import shutil
import sys

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KAYNAK = os.path.join(KOK, "_ortak", "scripts")
KAYNAK_REF = os.path.join(KOK, "_ortak", "references")
ORTAK = [
    "ys_docx.py",
    "ys_sablon.py",
    "ys_xlsx.py",
    "ys_risk.py",
    "sablon_analiz.py",
    "tutarlilik_tarama.py",
    "kayit_bagi.py",
    "risk_aday.py",
    "risk_adaylari.ornek.json",
    "belge_dogrula.py",
    "render.py",
    "hafiza.py",
    "kapi.py",
    "revizyon.py",
    "docx_duzelt.py",
    "hukum_izi.py",
    "set_birlestir.py",
    "denetim_paketi.py",
    "iskeletler.json",
    "proje_profili.ornek.json",
    "surec.py",
    "ys_dil.py",
    "ys_kimlik.py",
    "kpi_takip.py",
    "madde_matrisi.py",
    "maddeler.json",
    "ys_gorsel.py",
    "ys_pptx.py",
    "ceviri_ortak_en.json",
    "dil.json",
    "surec.ornek.json",
    "form_doldur.py",
    "taslak.py",
    "ortak_formlar.py",
    "envanter.py",
    "soru_bankasi.py",
    "soru_bankasi.json",
    "surec_tespit.py",
    "firma_arastirma.py",
    "on_bilgi.py",
    "on_bilgi_form.py",
    "gap_analizi.py",
    "standart_paketi.py",
]
SURDURME = ["surdurme.py", "surdurme_esleme.json"]      # yalniz iso-surdurme'ye gider
SURDURME_REF = ("calisma-ortami.md", "yazim-dili.md")
ON_ANALIZ_REF = ("calisma-ortami.md", "on-analiz.md", "revizyon.md", "yazim-dili.md")


def _utf8_cikti() -> None:
    for akim in (sys.stdout, sys.stderr):
        if hasattr(akim, "reconfigure"):
            try:
                akim.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def senkronla(kok: str = KOK, kontrol: bool = False) -> tuple[int, list[str]]:
    """Ortak betik ve referanslari senkronlar veya sapmalari denetler."""
    kaynak_betik = KAYNAK if kok == KOK else os.path.join(kok, "_ortak", "scripts")
    kaynak_ref = KAYNAK_REF if kok == KOK else os.path.join(kok, "_ortak", "references")
    dokuman_setleri = sorted(
        d for d in glob.glob(os.path.join(kok, "skills", "iso-*-dokuman-seti"))
        if os.path.isdir(d)
    )
    betik_hedefleri = [os.path.join(d, "scripts") for d in dokuman_setleri]

    entegre_dir = os.path.join(kok, "skills", "iso-entegre-yonetim-sistemi")
    ref_skillleri = list(dokuman_setleri)
    if os.path.isdir(entegre_dir):
        ref_skillleri.append(entegre_dir)
    ref_skillleri.sort()

    surdurme_dir = os.path.join(kok, "skills", "iso-surdurme")
    surdurme_var = os.path.isdir(surdurme_dir)
    surdurme_hedefi = [os.path.join(surdurme_dir, "scripts")] if surdurme_var else []
    betik_hedefleri += surdurme_hedefi

    on_analiz_dir = os.path.join(kok, "skills", "iso-on-analiz")
    on_analiz_var = os.path.isdir(on_analiz_dir)
    taslak_hedefleri = list(betik_hedefleri)        # on analiz belge uretmez, taslak almaz
    if on_analiz_var:
        betik_hedefleri.append(os.path.join(on_analiz_dir, "scripts"))

    satirlar: list[str] = []
    sapma = 0

    for f in ORTAK + (SURDURME if surdurme_var else []):
        src = os.path.join(kaynak_betik, f)
        if not os.path.isfile(src):
            sapma += 1
            satirlar.append(f"HATA: ortak kaynak dosya yok: {os.path.relpath(src, kok)}")
            continue
        for h in betik_hedefleri if f in ORTAK else surdurme_hedefi:
            dst = os.path.join(h, f)
            ayni = os.path.exists(dst) and filecmp.cmp(src, dst, shallow=False)
            if kontrol:
                if not ayni:
                    sapma += 1
                    satirlar.append(f"SAPMA: {os.path.relpath(dst, kok)}")
            elif not ayni:
                os.makedirs(h, exist_ok=True)
                shutil.copy2(src, dst)
                satirlar.append(f"guncellendi: {os.path.relpath(dst, kok)}")

    kaynak_standartlar = os.path.join(kaynak_betik, "standartlar")
    kaynak_paketler = {
        os.path.basename(p): p
        for p in sorted(glob.glob(os.path.join(kaynak_standartlar, "*.json")))
        if os.path.isfile(p)
    }
    for h in betik_hedefleri:
        hedef_standartlar = os.path.join(h, "standartlar")
        for ad, src in kaynak_paketler.items():
            dst = os.path.join(hedef_standartlar, ad)
            ayni = os.path.exists(dst) and filecmp.cmp(src, dst, shallow=False)
            if kontrol:
                if not ayni:
                    sapma += 1
                    satirlar.append(f"SAPMA: {os.path.relpath(dst, kok)}")
            elif not ayni:
                os.makedirs(hedef_standartlar, exist_ok=True)
                shutil.copy2(src, dst)
                satirlar.append(f"guncellendi: {os.path.relpath(dst, kok)}")
        if os.path.isdir(hedef_standartlar):
            for eski in sorted(glob.glob(os.path.join(hedef_standartlar, "*.json"))):
                if os.path.basename(eski) in kaynak_paketler:
                    continue
                if kontrol:
                    sapma += 1
                    satirlar.append(f"SAPMA: {os.path.relpath(eski, kok)} (kaynakta yok)")
                else:
                    os.remove(eski)
                    satirlar.append(f"silindi: {os.path.relpath(eski, kok)}")
            if not kontrol and not os.listdir(hedef_standartlar):
                os.rmdir(hedef_standartlar)

    for src in sorted(glob.glob(os.path.join(kok, "_ortak", "taslaklar", "*"))):
        for h in taslak_hedefleri:
            dst = os.path.join(os.path.dirname(h), "assets", "taslaklar", os.path.basename(src))
            if os.path.exists(dst) and filecmp.cmp(src, dst, shallow=False):
                continue
            if kontrol:
                sapma += 1
                satirlar.append(f"SAPMA: {os.path.relpath(dst, kok)}")
            else:
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(src, dst)
                satirlar.append(f"guncellendi: {os.path.relpath(dst, kok)}")

    for d in dokuman_setleri if on_analiz_var else []:
        src = os.path.join(d, "assets", "surec_kutuphanesi.json")
        if not os.path.isfile(src):
            continue
        std = os.path.basename(d).removesuffix("-dokuman-seti")
        dst = os.path.join(on_analiz_dir, "assets", "surec_kutuphaneleri", f"{std}.json")
        if os.path.exists(dst) and filecmp.cmp(src, dst, shallow=False):
            continue
        if kontrol:
            sapma += 1
            satirlar.append(f"SAPMA: {os.path.relpath(dst, kok)}")
        else:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
            satirlar.append(f"guncellendi: {os.path.relpath(dst, kok)}")

    ref_dosyalar: list[str] = []
    if os.path.isdir(kaynak_ref):
        ref_dosyalar = sorted(
            r for r in glob.glob(os.path.join(kaynak_ref, "*.md"))
            if os.path.isfile(r)
        )
        for src in ref_dosyalar:
            ad = os.path.basename(src)
            ek = [surdurme_dir] if surdurme_var and ad in SURDURME_REF else []
            ek += [on_analiz_dir] if on_analiz_var and ad in ON_ANALIZ_REF else []
            for sd in ref_skillleri + ek:
                ref_hedef = os.path.join(sd, "references")
                dst = os.path.join(ref_hedef, ad)
                ayni = os.path.exists(dst) and filecmp.cmp(src, dst, shallow=False)
                if kontrol:
                    if not ayni:
                        sapma += 1
                        satirlar.append(f"SAPMA: {os.path.relpath(dst, kok)}")
                elif not ayni:
                    os.makedirs(ref_hedef, exist_ok=True)
                    shutil.copy2(src, dst)
                    satirlar.append(f"guncellendi: {os.path.relpath(dst, kok)}")

    if kontrol:
        satirlar.append(
            f"{len(betik_hedefleri)} skill, {len(ORTAK)} ortak betik, "
            f"{len(ref_dosyalar)} ortak referans; sapma: {sapma}"
        )
    elif sapma:
        satirlar.append(
            f"senkron tamamlanamadi: {sapma} hata "
            f"({len(betik_hedefleri)} skill, {len(ORTAK)} ortak betik, {len(ref_dosyalar)} ortak referans)."
        )
    else:
        satirlar.append(
            f"{len(betik_hedefleri)} skill senkron "
            f"({len(ORTAK)} ortak betik, {len(ref_dosyalar)} ortak referans)."
        )
    return sapma, satirlar


def main(argv: list[str] | None = None) -> int:
    _utf8_cikti()
    args = sys.argv[1:] if argv is None else list(argv)
    bilinmeyen = [a for a in args if a != "--kontrol"]
    if bilinmeyen:
        print(f"HATA: bilinmeyen arguman: {' '.join(bilinmeyen)}", file=sys.stderr)
        return 1
    kontrol = "--kontrol" in args
    sapma, satirlar = senkronla(KOK, kontrol=kontrol)
    for s in satirlar:
        print(s)
    return 1 if sapma else 0


if __name__ == "__main__":
    raise SystemExit(main())
