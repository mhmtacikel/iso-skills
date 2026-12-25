#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Risk adaylari ve surec sahibi teyidi (risk_aday.py) + K3 uyarisi."""
from __future__ import annotations

import json
from pathlib import Path

import openpyxl
import pytest

import kapi
import risk_aday as ra
from conftest import ORTAK_SCRIPTS


def _aday(no: int = 1, **ozel) -> dict:
    return {"no": f"RA-{no:02d}", "standart": "iso-27001", "kaynak_no": "VG-01", "surec_no": "SR-05",
            "senaryo": f"Fener'in {no}. gece yedeği denenmez ve sınav kayıtları geri dönmez.",
            "dayanak": {"tur": "firma verisi", "url": "", "tarih": ""}, "durum": "Teyit bekliyor",
            "teyit_rol": "Operasyon Sorumlusu", "teyit_tarihi": "", "aciklama": "", **ozel}


def _proje(kok: Path, adaylar: list[dict] | None) -> Path:
    (kok / "00_HAFIZA").mkdir(parents=True)
    if adaylar is not None:
        (kok / "00_HAFIZA" / "risk_adaylari.json").write_text(json.dumps(adaylar, ensure_ascii=False), encoding="utf-8")
    return kok


def _risk_formu(kok: Path, senaryo: str) -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Risk Envanteri"
    for i, (b, d) in enumerate([("Risk No", "R-BG-001"), ("Kaynak No", "VG-01"), ("Risk Senaryosu", senaryo)], start=1):
        ws.cell(4, i, b)
        ws.cell(5, i, d)
    (kok / "Set").mkdir()
    wb.save(kok / "Set" / "YS-BG-FR-03 Risk Envanteri.xlsx")


def test_ornek_dosya_gecerli():
    assert ra.aday_dogrula(json.loads((ORTAK_SCRIPTS / "risk_adaylari.ornek.json").read_text(encoding="utf-8"))) == []


@pytest.mark.parametrize("ozel, beklenen", [
    ({}, None),
    ({"dayanak": {"tur": "sektör araştırması", "url": "", "tarih": "2026-11-01"}}, "bağlantı"),
    ({"dayanak": {"tur": "sektör araştırması", "url": "https://ornek.gov.tr/duyuru", "tarih": ""}}, "tarih"),
    ({"dayanak": {"tur": "sektör araştırması", "url": "https://ornek.gov.tr/duyuru", "tarih": "2026-11-01"}}, None),
    ({"teyit_rol": "Ayşe Yılmaz"}, "kişi adı"),
    ({"durum": "Yok", "teyit_tarihi": "2026-12-24"}, "gerekçe"),
    ({"durum": "Yok", "teyit_tarihi": "2026-12-24", "aciklama": "Yedek her cuma deneniyor, kaydı var."}, None),
    ({"durum": "Farklı", "teyit_tarihi": "2026-12-24"}, "düzeltme"),
    ({"durum": "Var"}, "teyit_tarihi"),
    ({"durum": "Belki"}, "durum"),
    ({"senaryo": ""}, "senaryo")])
def test_aday_kurallari(ozel: dict, beklenen: str | None):
    h = ra.aday_dogrula([_aday(**ozel)])
    assert (h == []) if beklenen is None else (len(h) == 1 and beklenen in h[0] and "RA-01" in h[0])


def test_ayni_numara_iki_kez():
    assert any("iki kez" in x for x in ra.aday_dogrula([_aday(), _aday()]))


def test_teyit_listesi_kodsuz_ve_en_cok_15(tmp_path: Path):
    adaylar = [_aday(i, surec_no="SR-05" if i <= 10 else "SR-06") for i in range(1, 19)]
    adaylar += [_aday(19, teyit_rol="Teknoloji Sorumlusu"), _aday(20, durum="Var", teyit_tarihi="2026-12-01")]
    kok = _proje(tmp_path, adaylar)
    yol = ra.teyit_listesi(kok, "Operasyon Sorumlusu")
    assert not yol.name.startswith("YS-") and yol.suffix == ".xlsx"
    ws = openpyxl.load_workbook(yol).active
    satirlar = [r for r in ws.iter_rows(min_row=5, values_only=True) if r[0]]
    assert [r[0] for r in satirlar] == [f"RA-{i:02d}" for i in range(1, 11)]        # surec bolunmez; SR-06 sonraki tura kalir
    assert any("Var,Yok,Farklı" in d.formula1 for d in ws.data_validations.dataValidation)
    tek = _proje(tmp_path / "b", [_aday(i) for i in range(1, 19)])
    ws = openpyxl.load_workbook(ra.teyit_listesi(tek, "Operasyon Sorumlusu")).active
    assert sum(1 for r in ws.iter_rows(min_row=5, values_only=True) if r[0]) == 15   # tek surec 15'i asarsa ilk 15


def test_teyit_listesi_doldurulmus_dosyayi_ezmez(tmp_path: Path):
    kok = _proje(tmp_path, [_aday()])
    ilk = ra.teyit_listesi(kok, "Operasyon Sorumlusu")
    assert ra.teyit_listesi(kok, "Operasyon Sorumlusu") != ilk and ilk.is_file()
    with pytest.raises(ValueError, match="bekleyen"):
        ra.teyit_listesi(kok, "Genel Müdür")


def test_k3_teyitsiz_adayi_ve_eski_projeyi_uyarir(tmp_path: Path):
    a = _aday()
    kok = _proje(tmp_path / "a", [a])
    assert kapi.kapi_uyarilari("K3", {"surecler": [1]}, kok) == []            # aday henuz forma gecmemis
    _risk_formu(kok, a["senaryo"].replace("gece ", "gece  ") + " ")
    u = kapi.kapi_uyarilari("K3", {"surecler": [1]}, kok)
    assert len(u) == 1 and "RA-01" in u[0] and "teyit" in u[0]
    eski = _proje(tmp_path / "b", None)
    _risk_formu(eski, "x")
    u = kapi.kapi_uyarilari("K3", {"surecler": [1]}, eski)
    assert len(u) == 1 and "risk_adaylari.json" in u[0]
    assert kapi.kapi_uyarilari("K3", {"surecler": [1]}, _proje(tmp_path / "c", None)) == []     # risk formu yok
    bozuk = _proje(tmp_path / "d", [_aday(durum="Belki")])
    assert any("durum" in x for x in kapi.kapi_uyarilari("K3", {"surecler": [1]}, bozuk))
