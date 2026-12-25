#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Logodan kurumsal palet: okunurluk, belirlenimcilik, onay."""
from __future__ import annotations

import builtins
import json
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

import hafiza
import render
import ys_kimlik
from conftest import KOK, ORTAK_SCRIPTS
from ys_docx import VARSAYILAN_TEMA, Kimlik, YSBelge

KAYNAK = KOK / "tests" / "fikstur" / "kaynak"


def _logo(yol: Path, *renkler, zemin=(255, 255, 255, 255)) -> str:
    im = Image.new("RGBA", (400, 120), zemin)
    d = ImageDraw.Draw(im)
    for i, r in enumerate(renkler):
        # ilk renk en genis alani kaplar
        d.rectangle((10 + i * 200, 10, 190 + i * (120 + 200 - 120 * i), 110), fill=r)
    im.save(yol)
    return str(yol)


def _okunur(p: dict) -> None:
    for a, b in (("ana", "FFFFFF"), ("vurgu", "FFFFFF"), ("ana", p["zemin"]), ("vurgu", p["zemin"])):
        assert ys_kimlik.kontrast(p[a], b) >= 4.5, (a, b, p)


def test_kontrast_bilinen_degerler():
    assert ys_kimlik.kontrast("000000", "FFFFFF") == pytest.approx(21)
    assert ys_kimlik.kontrast("#FFFFFF", "ffffff") == pytest.approx(1)


def test_iki_renkli_logo_iki_rengi_bulur(tmp_path):
    p = ys_kimlik.palet_cikar(_logo(tmp_path / "l.png", (11, 79, 92, 255), (184, 67, 15, 255)))
    assert p["ana"] == "0B4F5C" and p["vurgu"] == "B8430F"
    _okunur(p)


@pytest.mark.parametrize(("renkler", "zemin"), [
    ([(255, 221, 0, 255)], (255, 255, 255, 255)),          # açık sarı, tek renk
    ([(11, 79, 92, 255)], (0, 0, 0, 0)),                    # saydam zemin
    ([(255, 255, 255, 255)], (0, 0, 0, 0)),                 # saydam üstünde beyaz
    ([(20, 20, 20, 255)], (255, 255, 255, 255)),            # siyah
    ([(150, 220, 255, 255), (255, 200, 200, 255)], (255, 255, 255, 255)),
    ([], (0, 0, 0, 0)),                                     # tamamen boş
])
def test_zor_logolarda_palet_okunur(tmp_path, renkler, zemin):
    yol = _logo(tmp_path / "l.png", *renkler, zemin=zemin)
    p = ys_kimlik.palet_cikar(yol)
    _okunur(p)
    assert p["ana"] != p["vurgu"]
    assert ys_kimlik.palet_cikar(yol) == p


PALET = {"ana": "0B4F5C", "vurgu": "B8430F", "zemin": "E8F1F2", "cizgi": "B7CDD1", "onay_tarihi": "2026-12-24"}


def _profil(**palet_ek) -> dict:
    p = json.loads((ORTAK_SCRIPTS / "proje_profili.ornek.json").read_text(encoding="utf-8"))
    p["kurumsal_kimlik"].update(logo=None, palet={**PALET, **palet_ek})
    return p


def test_yalniz_onayli_palet_kullanilir_birebirde_kullanilmaz():
    assert ys_kimlik.profil_paleti(_profil())["ana"] == "0B4F5C"
    assert ys_kimlik.profil_paleti(_profil(onay_tarihi=None)) is None
    assert ys_kimlik.profil_paleti({}) is None
    p = _profil()
    p["kurumsal_kimlik"]["sablon_modu"] = "birebir"
    assert ys_kimlik.profil_paleti(p) is None


@pytest.mark.parametrize(("ek", "parca"), [
    ({"ana": "mavi"}, "palet.ana"), ({"vurgu": "FFDD00"}, "kontrast"), ({"zemin": None}, "palet.zemin"),
    ({"onay_tarihi": 5}, "palet.onay_tarihi"),
])
def test_palet_semasi(ek, parca):
    assert hafiza.profil_dogrula(_profil()) == []
    assert any(parca in h for h in hafiza.profil_dogrula(_profil(**ek)))


def test_word_paleti_uygular_ve_paletsiz_renk_degismez(tmp_path):
    py = tmp_path / "00_HAFIZA" / "proje_profili.json"
    hafiza.profil_yaz(py, _profil())
    assert render.main([str(KAYNAK), "--cikti", str(tmp_path / "o"), "--profil", str(py)]) == 0
    import zipfile
    xml = zipfile.ZipFile(next((tmp_path / "o").glob("*.docx"))).read("word/document.xml").decode()
    assert 'w:fill="0B4F5C"' in xml and 'w:fill="E8F1F2"' in xml and "1F4E79" not in xml
    d = YSBelge(Kimlik(kurulus="X", ad="Y", kod="YS-PR-01"))
    assert d.tema == VARSAYILAN_TEMA and d.tema["ana_renk"] == "1F4E79" and d.tema["zemin"] == "F2F6FA"


def test_komut_onizler_ve_onayla_profile_yazar(tmp_path, capsys):
    logo = _logo(tmp_path / "logo.png", (11, 79, 92, 255), (184, 67, 15, 255))
    py = tmp_path / "00_HAFIZA" / "proje_profili.json"
    p = _profil()
    del p["kurumsal_kimlik"]["palet"]
    hafiza.profil_yaz(py, p)
    png = tmp_path / "onizleme.png"
    assert ys_kimlik.main([logo, "--onizleme", str(png)]) == 0
    assert "0B4F5C" in capsys.readouterr().out and Image.open(png).size[0] > 300
    assert "palet" not in hafiza.profil_oku(py)["kurumsal_kimlik"]
    assert ys_kimlik.main([logo, "--profil", str(py), "--onayla", "2026-12-24"]) == 0
    assert ys_kimlik.profil_paleti(hafiza.profil_oku(py))["vurgu"] == "B8430F"
    assert ys_kimlik.main([str(tmp_path / "yok.png")]) == 2


def test_pillow_yoksa_anlasilir_hata(tmp_path, monkeypatch, capsys):
    asil = builtins.__import__
    monkeypatch.setattr(builtins, "__import__", lambda ad, *a, **k: (_ for _ in ()).throw(ImportError(ad))
                        if ad.split(".")[0] == "PIL" else asil(ad, *a, **k))
    assert ys_kimlik.main(["x.png"]) == 2
    assert "Pillow" in capsys.readouterr().err
