#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""excel_yardim: formuller gercek Excel'de hesaplanir."""
from __future__ import annotations

from pathlib import Path

from excel_yardim import excel_gerekli, hesapla
from ys_xlsx import YSKayit


@excel_gerekli
def test_formul_gercek_excelde_hesaplanir(tmp_path: Path):
    k = YSKayit("Örnek", "Deneme", "YS-FR-99")
    k.sayfa("Çarpım", ["Olasılık", "Etki", "Sonuç"], [],
            formuller={"Sonuç": '=IF([Etki]{r}="","EKSİK",[Olasılık]{r}*[Etki]{r})'}, bos_satir=3)
    k.sayfa("Ayar", ["Ad", "Değer"], [["x", 1]])
    yol = Path(k.kaydet(str(tmp_path / "d.xlsx")))
    once = yol.read_bytes()
    s = hesapla(yol, "Çarpım", [{"Olasılık": 2, "Etki": 3}, {"Olasılık": 2}], {"Ayar": {"B5": 7}})
    assert [x["Sonuç"] for x in s] == ["6", "EKSİK"]
    assert yol.read_bytes() == once                     # dosyanin kendisi degismez
