#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
risk_aday.py — Risk adaylari ve surec sahibi teyidi.

Adaylar <proje>/00_HAFIZA/risk_adaylari.json dosyasindadir (ornek: risk_adaylari.ornek.json).
Teyit edilmeyen aday risk formuna gecmez; gecerse K3 uyarir.

Kullanim:
    python risk_aday.py dogrula --proje <klasor>
    python risk_aday.py liste   --proje <klasor> --rol "Operasyon Sorumlusu"
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

import hafiza
import kayit_bagi
import ys_kimlik

DOSYA = os.path.join("00_HAFIZA", "risk_adaylari.json")
BEKLIYOR = "Teyit bekliyor"
DURUMLAR = (BEKLIYOR, "Var", "Yok", "Farklı")
SEKTOR = "sektör araştırması"
DAYANAKLAR = ("firma verisi", "standart sorusu", SEKTOR, "bileşen", "olay kaydı")
EN_COK = 15


def _metin(deger: Any) -> str:
    return deger.strip() if isinstance(deger, str) else ""


def _tarih_mi(deger: Any) -> bool:
    try:
        return bool(datetime.date.fromisoformat(_metin(deger)))
    except ValueError:
        return False


def aday_dogrula(liste: Any) -> list[str]:
    """Aday listesindeki hatalar; bos liste = gecerli."""
    if not isinstance(liste, list):
        return ["risk adayları: liste olmalı"]
    hatalar: list[str] = []
    gorulen: set[str] = set()
    for i, a in enumerate(liste, start=1):
        if not isinstance(a, dict):
            hatalar.append(f"{i}. aday: nesne olmalı")
            continue
        no = _metin(a.get("no"))
        ad = no or f"{i}. aday"
        if not re.fullmatch(r"RA-\d{2,3}", no):
            hatalar.append(f"{ad}: no RA-01 biçiminde olmalı")
        elif no in gorulen:
            hatalar.append(f"{ad}: numara iki kez kullanılmış")
        gorulen.add(no)
        hatalar += [f"{ad}: {alan} boş" for alan in ("standart", "kaynak_no", "senaryo", "teyit_rol") if not _metin(a.get(alan))]
        d = a.get("dayanak") if isinstance(a.get("dayanak"), dict) else {}
        if d.get("tur") not in DAYANAKLAR:
            hatalar.append(f"{ad}: dayanak.tur şunlardan biri olmalı: {', '.join(DAYANAKLAR)}")
        elif d["tur"] == SEKTOR:
            if not re.match(r"https?://\S+\.\S+", _metin(d.get("url"))):
                hatalar.append(f"{ad}: sektör dayanağında bağlantı (dayanak.url) yok")
            if not _tarih_mi(d.get("tarih")):
                hatalar.append(f"{ad}: sektör dayanağında tarih (dayanak.tarih, YYYY-AA-GG) yok")
        if hafiza._kisi_adi_mi(_metin(a.get("teyit_rol"))):
            hatalar.append(f"{ad}: teyit_rol kişi adı olamaz, unvan yazılır")
        durum = a.get("durum")
        if durum not in DURUMLAR:
            hatalar.append(f"{ad}: durum şunlardan biri olmalı: {', '.join(DURUMLAR)}")
        elif durum != BEKLIYOR:
            if not _tarih_mi(a.get("teyit_tarihi")):
                hatalar.append(f"{ad}: yanıt var, teyit_tarihi (YYYY-AA-GG) yok")
            if durum == "Yok" and not _metin(a.get("aciklama")):
                hatalar.append(f"{ad}: Yok yanıtının gerekçesi (aciklama) boş")
            if durum == "Farklı" and not _metin(a.get("aciklama")):
                hatalar.append(f"{ad}: Farklı yanıtının düzeltmesi (aciklama) boş")
    return hatalar


def adaylari_oku(proje_koku: str | os.PathLike[str]) -> list[dict[str, Any]] | None:
    """Dosya yoksa None. Bozuk dosyada ValueError."""
    yol = Path(proje_koku) / DOSYA
    if not yol.is_file():
        return None
    veri = json.loads(yol.read_text(encoding="utf-8-sig"))
    if not isinstance(veri, list):
        raise ValueError(f"{DOSYA}: liste olmalı")
    return veri


def _bu_tur(adaylar: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Bir turda sorulacaklar: en cok 15 aday. Surec bolunmez; tek surec 15'i asarsa ilk 15 sorulur."""
    surecler: dict[str, list[dict[str, Any]]] = {}
    for a in adaylar:
        surecler.setdefault(_metin(a.get("surec_no")), []).append(a)
    secilen: list[dict[str, Any]] = []
    for grup in surecler.values():
        if secilen and len(secilen) + len(grup) > EN_COK:
            break
        secilen += grup
    return secilen[:EN_COK]


def bekleyenler(proje_koku: str | os.PathLike[str], sahip_rol: str) -> list[dict[str, Any]]:
    return [a for a in adaylari_oku(proje_koku) or [] if a.get("durum") == BEKLIYOR and _metin(a.get("teyit_rol")) == sahip_rol]


def teyit_listesi(proje_koku: str | os.PathLike[str], sahip_rol: str) -> Path:
    """Surec sahibine gonderilecek kodsuz Excel. Var olan dosyanin uzerine yazmaz."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.worksheet.datavalidation import DataValidation

    if hatalar := aday_dogrula(adaylari_oku(proje_koku) or []):
        raise ValueError("\n".join(hatalar))
    sorulacak = _bu_tur(bekleyenler(proje_koku, sahip_rol))
    if not sorulacak:
        raise ValueError(f"{sahip_rol} için teyit bekleyen aday yok")
    profil_yolu = Path(proje_koku) / "00_HAFIZA" / "proje_profili.json"
    profil = hafiza.profil_oku(str(profil_yolu)) if profil_yolu.is_file() else {}
    ana = "FF" + (ys_kimlik.profil_paleti(profil) or {}).get("ana", ys_kimlik.VARSAYILAN_ANA)

    wb = Workbook()
    ws = wb.active
    ws.title = "Teyit"
    ws["A1"] = f"Risk adayları: {sahip_rol}"
    ws["A1"].font = Font(size=14, bold=True, color=ana)
    ws["A2"] = ("Bu durum sizin işinizde var mı? Var: olabilir. Yok: olamaz, nedenini yazın. Farklı: doğrusunu yazın. "
                "Puan vermeniz gerekmez.")
    basliklar = [("Aday No", 10), ("Ne olabilir?", 62), ("Kaynak No", 12), ("Nereden Çıktı", 30), ("Yanıt", 11), ("Neden veya Doğrusu", 46)]
    cizgi = Side(style="thin", color="FFBFBFBF")
    kenar = Border(left=cizgi, right=cizgi, top=cizgi, bottom=cizgi)
    for i, (b, g) in enumerate(basliklar, start=1):
        h = ws.cell(4, i, b)
        h.font, h.fill = Font(bold=True, color="FFFFFFFF"), PatternFill("solid", fgColor=ana)
        h.alignment, h.border = Alignment(horizontal="center", vertical="center", wrap_text=True), kenar
        ws.column_dimensions[h.column_letter].width = g
    for r, a in enumerate(sorulacak, start=5):
        d = a["dayanak"]
        dayanak = " ".join(x for x in (d["tur"], _metin(d.get("tarih")), _metin(d.get("url"))) if x)
        for i, deger in enumerate([a["no"], a["senaryo"], a["kaynak_no"], dayanak, "", ""], start=1):
            h = ws.cell(r, i, deger)
            h.alignment, h.border = Alignment(vertical="top", wrap_text=True), kenar
        ws.row_dimensions[r].height = 15 * max(2, -(-len(a["senaryo"]) // 56), -(-len(dayanak) // 26))
    son = 4 + len(sorulacak)
    dv = DataValidation(type="list", formula1='"Var,Yok,Farklı"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"E5:E{son}")
    ws.freeze_panes = "A5"
    ws.page_setup.orientation, ws.page_setup.paperSize, ws.page_setup.fitToHeight = "landscape", 9, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_area, ws.print_title_rows = f"A1:F{son}", "4:4"

    klasor = Path(proje_koku) / "00_HAFIZA" / "teyit"
    klasor.mkdir(parents=True, exist_ok=True)
    ad = re.sub(r'[\\/:*?"<>|]', "-", f"Risk Adayları Teyit Listesi - {sahip_rol}")
    yol, n = klasor / f"{ad}.xlsx", 2
    while yol.exists():
        yol, n = klasor / f"{ad} ({n}).xlsx", n + 1
    wb.save(yol)
    return yol


def uyarilar(proje_koku: str | os.PathLike[str]) -> list[str]:
    """K3 uyarilari: bozuk aday kaydi, teyitsiz adayin forma gecmesi, aday kaydi olmayan proje."""
    satirlar = kayit_bagi.risk_satirlari(os.fspath(proje_koku))
    try:
        adaylar = adaylari_oku(proje_koku)
    except ValueError as exc:
        return [f"{DOSYA} okunamadı: {exc}"]
    if adaylar is None:
        return [f"{DOSYA} yok; risklerin süreç sahibine sorulduğu gösterilemiyor"] if satirlar else []
    sonuc = [f"risk adayı {h}" for h in aday_dogrula(adaylar)]

    def sade(m: str) -> str:
        return " ".join(m.lower().split())
    formda = {sade(s): (dosya, no) for dosya, no, s in satirlar}
    for a in adaylar:
        if isinstance(a, dict) and a.get("durum") in (BEKLIYOR, "Yok") and (yer := formda.get(sade(_metin(a.get("senaryo"))))):
            sonuc.append(f"{a.get('no')} süreç sahibince teyit edilmeden risk formuna geçmiş: {yer[0]} {yer[1]}")
    return sonuc


def main(argv: list[str] | None = None) -> int:
    for akis in (sys.stdout, sys.stderr):
        if hasattr(akis, "reconfigure"):
            akis.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(prog="risk_aday.py", description="Risk adaylari ve surec sahibi teyidi.")
    ap.add_argument("is_", metavar="is", choices=("dogrula", "liste"))
    ap.add_argument("--proje", required=True)
    ap.add_argument("--rol")
    a = ap.parse_args(argv)
    try:
        if a.is_ == "dogrula":
            hatalar = aday_dogrula(adaylari_oku(a.proje) or [])
            for h in hatalar:
                print(f"RET: {h}", file=sys.stderr)
            print("TAMAM: aday listesi geçerli." if not hatalar else f"OZET: {len(hatalar)} hata.")
            return 2 if hatalar else 0
        if not a.rol:
            print("HATA: liste için --rol gerekli", file=sys.stderr)
            return 1
        yol = teyit_listesi(a.proje, a.rol)
        kalan = len(bekleyenler(a.proje, a.rol))
        print(f"TAMAM: {yol}")
        if kalan > EN_COK or kalan > len(_bu_tur(bekleyenler(a.proje, a.rol))):
            print(f"BILGI: {a.rol} için toplam {kalan} aday bekliyor; kalanlar yanıtlar işlendikten sonra sorulur.")
        return 0
    except (OSError, ValueError) as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
