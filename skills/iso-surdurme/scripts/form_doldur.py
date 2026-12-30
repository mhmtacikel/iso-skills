#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
form_doldur.py — Var olan bir Excel formunda baslik adina gore satir okur ve yazar.

Formule, acilir listeye ve bicime dokunmaz. Calisma sayfasi openpyxl ile acilmis
olarak verilir; kaydetmek cagiranin isidir.
"""
from __future__ import annotations

import copy
from typing import Any, Sequence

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
