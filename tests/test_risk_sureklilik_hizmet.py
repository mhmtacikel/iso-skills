#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""22301 ve 20000-1: faaliyet / hizmet numarasi, ortak risk omurgasi, is etki analizi uyarilari."""
from __future__ import annotations

from pathlib import Path

import openpyxl
import pytest

from excel_yardim import excel_gerekli, hesapla
from test_risk import _uret

IS = ("iso-22301-dokuman-seti", "kayitlar_22301.py")
HY = ("iso-20000-1-dokuman-seti", "kayitlar_20000.py")


def _basliklar(yol: Path, sayfa: str) -> list[str]:
    return [c.value for c in openpyxl.load_workbook(yol)[sayfa][4] if c.value]


@excel_gerekli
@pytest.mark.parametrize("uretec, etki, no", [(IS, "Kesinti Etkisi", "R-İS-001"), (HY, "Hizmete Etki", "R-HY-001")])
def test_risk_seviyesi_ve_eksik_puan(tmp_path: Path, uretec, etki: str, no: str):
    yol = _uret(tmp_path, *uretec, "risk")
    tam = {"Risk No": no, "Kaynak No": "FA-01", "Olasılık": 1, etki: 5, "Karar": "Azalt", "Artık Olasılık": 1, f"Artık {etki}": 5}
    s = hesapla(yol, "Risk Envanteri", [tam, {"Risk No": no, "Olasılık": 3}, {"Risk No": no, "Olasılık": 1, etki: 4}])
    assert [x["Risk Seviyesi"] for x in s] == ["Orta", "EKSİK", "Düşük"]
    assert s[0]["Artık Seviye"] == "Orta" and s[0]["Kabul Makamı"] == "Risk sahibi + Üst yönetim"
    assert "Puan eksik" in s[1]["Uyarı"]


def test_risk_formlarinin_yapisi(tmp_path: Path):
    for ad, uretec, ozel in (("i", IS, {"Strateji No"}), ("h", HY, {"Risk Konusu", "İlgili KÖ", "Müşteriye Etkisi"})):
        yol = _uret(tmp_path / ad, *uretec, "risk")
        assert {"Risk Envanteri", "Fırsatlar", "Seviye Tablosu", "Risk Kartı", "Özet"} <= set(openpyxl.load_workbook(yol).sheetnames)
        assert ozel | {"Kaynak No", "Süreç No", "Artık Puan Gerekçesi"} <= set(_basliklar(yol, "Risk Envanteri"))
    assert yol.name == "YS-HY-FR-16 Hizmet Riski Envanteri ve Risk İşleme Planı.xlsx"


def test_hizmet_numarasi_ve_ko_tanimi(tmp_path: Path):
    kat = _basliklar(_uret(tmp_path / "k", *HY, "katalog"), "Hizmet Kataloğu")
    assert kat[:2] == ["HZ No", "Hizmet Adı"] and "Süreç No" in kat
    ko = _basliklar(_uret(tmp_path / "c", *HY, "cmdb"), "CMDB")
    assert ko[:3] == ["KÖ No", "KÖ Adı", "Tanım"]
    wb = openpyxl.load_workbook(tmp_path / "c" / next(x.name for x in (tmp_path / "c").glob("*.xlsx")))
    tipler = {r[0]: r[1] for r in wb["KÖ Tipleri"].iter_rows(min_row=5, values_only=True) if r[0]}
    secenekler = [dv.formula1.strip('"').split(",") for dv in wb["CMDB"].data_validations.dataValidation]
    assert "Hizmet" in tipler and list(tipler) in secenekler and all(tipler.values())       # secilebilen her tip tanimli


@excel_gerekli
def test_is_etki_analizi_uyarilari(tmp_path: Path):
    yol = _uret(tmp_path, *IS, "bia")
    bas = _basliklar(yol, "BIA")
    assert bas[0] == "FA No" and {"Süreç No", "Onay", "Onay Tarihi"} <= set(bas)
    dolu = {"FA No": "FA-01", "MTPD (saat)": 24, "RTO (saat)": 8, "RPO (saat)": 4, "MBCO / Asgari Çıktı": "Günde 20 sipariş"}
    s = hesapla(yol, "BIA", [
        {**dolu, "RTO (saat)": 24}, dolu, {**dolu, "Onay": "Onaylandı"}, {"FA No": "FA-02", "RTO (saat)": 4},
        {**dolu, "Onay": "Onaylandı", "Onay Tarihi": 46380}])
    assert [x["RTO Kontrolü"] for x in s] == ["HATA: RTO ≥ MTPD", "OK", "OK", "", "OK"]
    assert s[1]["Uyarı"] == "" and "Onay tarihi" in s[2]["Uyarı"] and "MTPD" in s[3]["Uyarı"] and s[4]["Uyarı"] == ""
