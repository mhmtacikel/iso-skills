#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Doküman kod dilbilgisi: ortak, standarda özel ve eski biçimler."""
from __future__ import annotations

from pathlib import Path

import pytest
from docx import Document

import belge_dogrula
import hafiza
import render
import tutarlilik_tarama as tt
from evals import olc
from ys_docx import Kimlik, profil_sec


def _parca(onek, kisaltma, tur, no, alt=""):
    return {"onek": onek, "kisaltma": kisaltma, "tur": tur, "no": no, "alt": alt}


@pytest.mark.parametrize(("kod", "beklenen"), [
    ("YS-PR-01", _parca("YS", "", "PR", "01")),
    ("YS-BG-PR-09", _parca("YS", "BG", "PR", "09")),
    ("YS-ÇY-FR-01-02", _parca("YS", "ÇY", "FR", "01", "02")),
    ("YS-İG-TL-201", _parca("YS", "İG", "TL", "201")),
    ("YS-SK-06", _parca("YS", "", "SK", "06")),
    ("YS-SN-02", _parca("YS", "", "SN", "02")),
    ("BGYS-PR-09", _parca("BGYS", "", "PR", "09")),
    ("YS.KV.PR.03", _parca("YS", "KV", "PR", "03")),
    ("BGYS.LS.09", _parca("BGYS", "", "LS", "09")),
])
def test_kod_coz_ve_metinde_bulma(kod, beklenen):
    assert hafiza.kod_coz(kod) == beklenen
    assert hafiza.DOKUMAN_KOD_RE.fullmatch(kod)
    assert hafiza.DOKUMAN_KOD_METIN_RE.findall(f"Bkz. ({kod}) ve {kod}.") == [kod, kod]


@pytest.mark.parametrize("kod", [
    "YS-XX-PR-01", "YS.XX.PR.01", "YS-BG.PR-01", "YS-BG-RP-01", "BGYS-BG-PR-01", "", None,
])
def test_gecersiz_kod_cozulmez_ve_metinde_parcasi_da_bulunmaz(kod):
    assert hafiza.kod_coz(kod) is None
    assert hafiza.DOKUMAN_KOD_METIN_RE.findall(f"Metin {kod} sonu") == []


def test_kisaltmalar_on_standart_ve_tur_koduyla_cakismaz():
    assert hafiza.STANDART_KISALTMA == {
        "BG": "iso-27001", "KV": "iso-27701", "KY": "iso-9001", "ÇY": "iso-14001",
        "İG": "iso-45001", "İS": "iso-22301", "HY": "iso-20000-1", "YZ": "iso-42001",
        "MM": "iso-10002", "EN": "iso-50001",
    }
    assert not set(hafiza.STANDART_KISALTMA) & set(hafiza.DOKUMAN_TURLERI)


@pytest.mark.parametrize("kod", ["YS-BG-PR-09", "BGYS-PR-09", "YS.BG.PR.09"])
def test_tur_kodu_her_bicimde_pr(kod):
    kimlik = Kimlik(kurulus="X", ad="Y", kod=kod)
    assert kimlik.tur_kodu == "PR"
    assert profil_sec(kimlik) == "kapakli"
    assert belge_dogrula.tur_kodu_coz(kod) == "PR"


@pytest.mark.parametrize(("kod", "sistem"), [
    ("YS-BG-PR-09", "BGYS"), ("YS-İG-TL-01", "İSGYS"), ("YS-PR-01", "YS"), ("BGYS-PR-09", "BGYS"),
])
def test_render_sistem_adi_koddan_turetilir(kod, sistem):
    assert render._kimlik_kur({"kimlik": {"kod": kod, "ad": "Ad"}}).sistem == sistem


def test_tarama_ve_olcum_yeni_kodu_tanir(tmp_path: Path):
    d = Document()
    d.add_paragraph("Uygulama YS-BG-PR-10 ile yapılır.")
    d.save(str(tmp_path / "YS-BG-PR-09 Erişim.docx"))
    sonuc = tt.tara(str(tmp_path), {})
    assert sonuc["kodlu"] == 1
    assert any("YS-BG-PR-10" in s for s in sonuc["bloker"]["6 Kirik dokuman kodu atfi"])
    assert tt.EK_DOSYA_RE.match("YS-BG-EK-01 Kapsam.docx")
    assert tt._YOL_GOSTERICI_KOD_RE.match("YS-BG-PR-09 Ad.docx")
    assert olc.KOD_RE.match("YS-BG-PR-09 Ad.docx").group(1) == "YS-BG-PR-09"
