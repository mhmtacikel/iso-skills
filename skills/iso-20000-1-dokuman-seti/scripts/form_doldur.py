#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
form_doldur.py — Var olan bir Excel formunda baslik adina gore satir okur ve yazar.

Formule, acilir listeye ve bicime dokunmaz. Islevler openpyxl ile acilmis sayfa alir,
kaydetmek cagiranin isidir. Komut satiri butun Excel formlarinda calisir:

    python form_doldur.py basliklar <form.xlsx>
        Her sayfanin basliklarini, acilir liste seceneklerini ve hazir satirlarin adini basar.

    python form_doldur.py doldur <form.xlsx> --veri <satirlar.json> [--anahtar "<başlık>"] [--ornekleri-sil]
        satirlar.json: {"<sayfa>": [{"<başlık>": <değer>, ...}, ...], ...}; tarih YYYY-AA-GG.
        Satirlar ilk bos satirdan baslayarak eklenir. --anahtar verilirse o sutundaki degeri
        ayni olan hazir satir guncellenir, yoksa yeni satir eklenir. --ornekleri-sil "ÖRNEK —"
        yazan hazir satirlari once temizler.

Cikis kodlari: 0 yazildi; 2 yazilamayan deger var, dosya degismedi; 1 kullanim hatasi.
"""
from __future__ import annotations

import argparse
import copy
import datetime
import json
import os
import re
import sys
from typing import Any, Sequence

from openpyxl import load_workbook
from openpyxl.formula.translate import Translator
from openpyxl.utils import get_column_letter
from openpyxl.utils.cell import range_boundaries
from openpyxl.worksheet.formula import ArrayFormula, DataTableFormula

_ARANAN_SATIR = 20      # baslik satiri ilk 20 satirda aranir


def _bos(deger: Any) -> bool:
    return deger is None or str(deger).strip() == ""


def _formul(deger: Any) -> bool:
    return isinstance(deger, (ArrayFormula, DataTableFormula)) or isinstance(deger, str) and deger.startswith("=")


def basliklar(ws, satir: int) -> dict[str, int]:
    """{baslik: sutun no}."""
    return {str(c.value).strip(): c.column for c in ws[satir] if not _bos(c.value)}


def baslik_bul(ws, aranan: Sequence[str]) -> tuple[int, dict[str, int]] | None:
    """Aranan basliklarin en cogunu tasiyan satir; hicbiri yoksa None."""
    skor, satir = max((len(set(aranan) & set(basliklar(ws, r))), -r)
                      for r in range(1, min(ws.max_row, _ARANAN_SATIR) + 1))
    return (-satir, basliklar(ws, -satir)) if skor else None


def oku(ws, baslik_satiri: int) -> list[tuple[int, dict[str, Any]]]:
    """Baslik altindaki dolu satirlar: [(satir no, {baslik: deger})]. Formuller sayilmaz."""
    sutunlar = basliklar(ws, baslik_satiri)
    sonuc = []
    for r in range(baslik_satiri + 1, ws.max_row + 1):
        degerler = {b: ws.cell(r, i).value for b, i in sutunlar.items() if not _formul(ws.cell(r, i).value)}
        if any(not _bos(x) for x in degerler.values()):
            sonuc.append((r, degerler))
    return sonuc


def temizle(ws, baslik_satiri: int, sutunlar: Sequence[str] | None = None) -> None:
    """Veri satirlarindaki degerleri siler; formul ve bicim kalir. sutunlar bossa hepsi."""
    hepsi = basliklar(ws, baslik_satiri)
    secili = [hepsi[b] for b in (hepsi if sutunlar is None else sutunlar) if b in hepsi]
    for r in range(baslik_satiri + 1, ws.max_row + 1):
        for i in secili:
            h = ws.cell(r, i)
            if h.value is not None and not _formul(h.value):
                h.value = None


def secenekler(ws, adres: str) -> list[str] | None:
    """Hucrenin acilir listesindeki degerler; liste yoksa veya cozulemiyorsa None."""
    for dv in ws.data_validations.dataValidation:
        if dv.type != "list" or adres not in dv.sqref:
            continue
        f = str(dv.formula1 or "").removeprefix("=")
        if f.startswith('"'):
            return f.strip('"').split(",")
        ad = ws.parent.defined_names.get(f)
        sayfa, _, aralik = (ad.attr_text if ad else f).rpartition("!")
        try:
            kaynak = ws.parent[sayfa.strip("'")] if sayfa else ws
            ilk_sutun, ilk_satir, son_sutun, son_satir = range_boundaries(aralik.replace("$", ""))
            return [str(c.value) for satir in kaynak.iter_rows(ilk_satir, son_satir, ilk_sutun, son_sutun)
                    for c in satir if not _bos(c.value)]
        except (KeyError, ValueError, TypeError):
            return None
    return None


def _satir_uzat(ws, r: int) -> None:
    """Hazir satirlar bittiyse ustteki satirin bicimini, formulunu ve acilir listesini tasir."""
    for i in range(1, ws.max_column + 1):
        ust, yeni = ws.cell(r - 1, i), ws.cell(r, i)
        yeni._style = copy.copy(ust._style)
        if _formul(ust.value) and isinstance(ust.value, str):
            yeni.value = Translator(ust.value, origin=ust.coordinate).translate_formula(yeni.coordinate)
        for dv in ws.data_validations.dataValidation:
            if ust.coordinate in dv.sqref and yeni.coordinate not in dv.sqref:
                dv.add(yeni.coordinate)


def yaz(ws, baslik_satiri: int, kayitlar: Sequence[dict[str, Any]]) -> tuple[list[int], set[str]]:
    """Her kaydi ({baslik: deger}) ilk bos satira yazar.

    Deger demet ise secenektir: acilir listede bulunan ilki yazilir.
    Doner: (yazilan satir numaralari, yazilamayan basliklar: sayfada yok, formullu
    veya deger acilir listede yok).
    """
    sutunlar = basliklar(ws, baslik_satiri)
    atlanan: set[str] = set()
    yazilan: list[int] = []
    r = baslik_satiri
    for kayit in kayitlar:
        r += 1
        while r <= ws.max_row and any(not _bos(ws.cell(r, i).value) and not _formul(ws.cell(r, i).value)
                                      for i in sutunlar.values()):
            r += 1
        if r > ws.max_row and r - 1 > baslik_satiri:
            _satir_uzat(ws, r)
        for baslik, deger in kayit.items():
            if _bos(deger):
                continue
            if baslik not in sutunlar:
                atlanan.add(baslik)
                continue
            h = ws.cell(r, sutunlar[baslik])
            liste = secenekler(ws, f"{get_column_letter(sutunlar[baslik])}{r}")
            if isinstance(deger, tuple):
                deger = next((x for x in deger if liste is None or x in liste), deger[0])
            if _formul(h.value) or (liste is not None and str(deger) not in liste):
                atlanan.add(baslik)
            else:
                h.value = deger
        yazilan.append(r)
    return yazilan, atlanan


# ------------------------------------------------------------------ komut satiri
_ISO_TARIH_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
_ORNEK_ONEKI = "ÖRNEK —"


def _veri_sayfalari(wb) -> dict[str, tuple[Any, int]]:
    """{sayfa adi: (sayfa, baslik satiri)}: baslik satiri dondurulmus, gorunen sayfalar."""
    sonuc = {}
    for ws in wb.worksheets:
        dondurma = re.sub(r"\D", "", ws.freeze_panes or "")
        if ws.sheet_state == "visible" and dondurma and int(dondurma) > 1:
            sonuc[ws.title] = (ws, int(dondurma) - 1)
    return sonuc


def _deger_hatasi(ws, baslik_satiri: int, sutunlar: dict[str, int], baslik: str, deger: Any) -> str | None:
    if baslik not in sutunlar:
        return f"'{baslik}' başlığı yok (olanlar: {', '.join(sutunlar)})"
    if not isinstance(deger, (str, int, float)):
        return f"'{baslik}' değeri metin, sayı veya evet/hayır olmalı"
    ilk = ws.cell(baslik_satiri + 1, sutunlar[baslik])
    if _formul(ilk.value):
        return f"'{baslik}' formüldür, elle yazılmaz"
    liste = secenekler(ws, ilk.coordinate)
    if liste is not None and str(deger) not in liste:
        return f"'{baslik}' için '{deger}' seçeneklerde yok ({' | '.join(liste)})"
    return None


def _tarihe_cevir(ws, satir: int, sutun: int) -> None:
    h = ws.cell(satir, sutun)
    if isinstance(h.value, str) and _ISO_TARIH_RE.fullmatch(h.value) and str(h.number_format).startswith("DD.MM"):
        h.value = datetime.datetime.fromisoformat(h.value)


def doldur(wb, veri: Any, anahtar: str | None = None, ornekleri_sil: bool = False) -> dict[str, int]:
    """Veriyi forma yazar, {sayfa: satir sayisi} doner. Tek deger bile yazilamiyorsa ValueError."""
    if not isinstance(veri, dict) or not veri:
        raise ValueError('veri boş; biçim: {"<sayfa>": [{"<başlık>": <değer>}]}')
    sayfalar = _veri_sayfalari(wb)
    hatalar: list[str] = []
    for ad, kayitlar in veri.items():
        if ad not in sayfalar:
            hatalar.append(f"'{ad}' sayfası yok (olanlar: {', '.join(sayfalar)})")
            continue
        if not isinstance(kayitlar, list) or not all(isinstance(k, dict) for k in kayitlar):
            hatalar.append(f"{ad}: satırlar liste olmalı, her satır {{başlık: değer}} nesnesi")
            continue
        ws, satir = sayfalar[ad]
        sutunlar = basliklar(ws, satir)
        for i, kayit in enumerate(kayitlar, start=1):
            hatalar += [f"{ad}, {i}. satır: {h}" for b, d in kayit.items() if not (d is None or d == "")
                        and (h := _deger_hatasi(ws, satir, sutunlar, b, d))]
            if anahtar and anahtar in sutunlar and _bos(kayit.get(anahtar)):
                hatalar.append(f"{ad}, {i}. satır: '{anahtar}' boş; hangi satırın güncelleneceği bilinmiyor")
    if hatalar:
        raise ValueError("\n".join(dict.fromkeys(hatalar)))

    sayilar: dict[str, int] = {}
    for ad, kayitlar in veri.items():
        ws, satir = sayfalar[ad]
        sutunlar = basliklar(ws, satir)
        if ornekleri_sil:
            for r, d in oku(ws, satir):
                if any(str(x).startswith(_ORNEK_ONEKI) for x in d.values()):
                    for i in sutunlar.values():
                        if not _formul(ws.cell(r, i).value):
                            ws.cell(r, i).value = None
        hazir = {str(d[anahtar]).strip(): r for r, d in oku(ws, satir) if not _bos(d.get(anahtar))} if anahtar else {}
        yeni = []
        satir_nolari = []
        for kayit in kayitlar:
            r = hazir.get(str(kayit.get(anahtar)).strip()) if anahtar else None
            if r is None:
                yeni.append(kayit)
                continue
            for b, d in kayit.items():
                if not _bos(d):
                    ws.cell(r, sutunlar[b]).value = d
            satir_nolari.append(r)
        satir_nolari += yaz(ws, satir, yeni)[0]
        for r in satir_nolari:
            for i in sutunlar.values():
                _tarihe_cevir(ws, r, i)
            _yukseklik_ver(ws, r)
        sayilar[ad] = len(satir_nolari)
    return sayilar


def _yukseklik_ver(ws, r: int) -> None:
    """Uzun metin kesilmesin; motor yoksa Excel'in kendi yuksekligi kalir."""
    try:
        from ys_xlsx import satir_yuksekligi
    except ImportError:
        return
    if yukseklik := satir_yuksekligi(ws, r):
        ws.row_dimensions[r].height = yukseklik


def _baslik_ozeti(wb) -> str:
    satirlar = []
    for ad, (ws, satir) in _veri_sayfalari(wb).items():
        satirlar.append(f"{ad}:")
        for b, i in basliklar(ws, satir).items():
            ilk = ws.cell(satir + 1, i)
            liste = secenekler(ws, ilk.coordinate)
            ek = " (formül, yazılmaz)" if _formul(ilk.value) else f" [{' | '.join(liste)}]" if liste else ""
            satirlar.append(f"  - {b}{ek}")
        hazir = [str(next((x for x in d.values() if not _bos(x)), "")) for _, d in oku(ws, satir)]
        if hazir:
            satirlar.append(f"  hazır satırlar ({len(hazir)}): {'; '.join(x[:40] for x in hazir[:40])}")
    return "\n".join(satirlar)


class _ArgParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        print(f"HATA: {message}", file=sys.stderr)
        raise SystemExit(1)


def main(argv: list[str] | None = None) -> int:
    for akim in (sys.stdout, sys.stderr):
        if hasattr(akim, "reconfigure"):
            akim.reconfigure(encoding="utf-8", errors="replace")
    ap = _ArgParser(description="Excel formunun başlıklarını gösterir veya satırlarını doldurur.")
    alt = ap.add_subparsers(dest="komut", required=True, parser_class=_ArgParser)
    b = alt.add_parser("basliklar")
    b.add_argument("form")
    d = alt.add_parser("doldur")
    d.add_argument("form")
    d.add_argument("--veri", required=True, help='{"<sayfa>": [{"<başlık>": <değer>}]} biçiminde JSON')
    d.add_argument("--anahtar", help="hazır satırı bulmak için kullanılan başlık")
    d.add_argument("--ornekleri-sil", action="store_true", dest="ornekleri_sil")
    a = ap.parse_args(argv)
    try:
        wb = load_workbook(a.form)
        if a.komut == "basliklar":
            print(_baslik_ozeti(wb))
            return 0
        with open(a.veri, encoding="utf-8-sig") as f:
            veri = json.load(f)
    except Exception as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 1
    try:
        sayilar = doldur(wb, veri, a.anahtar, a.ornekleri_sil)
    except ValueError as exc:
        print("\n".join(f"HATA: {x}" for x in str(exc).splitlines()) + "\nDosya değişmedi.", file=sys.stderr)
        return 2
    try:
        wb.save(a.form)
    except OSError as exc:
        print(f"HATA: dosya kaydedilemedi (Excel'de açık olabilir): {exc}", file=sys.stderr)
        return 1
    print(f"{os.path.basename(a.form)}: " + ", ".join(f"{ad} {n} satır" for ad, n in sayilar.items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
