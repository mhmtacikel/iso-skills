#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Motor v3 (ys_docx): sayfa, tek antet, stiller, tablolar, logo."""
from __future__ import annotations

import os

import pytest

from conftest import (antet_logo_cm, belge, belge_kaydet, heading_texts, onay_tablosu,
                      png, settings_xml, styles_xml, toplam_genislik_cm, tr_has)
from ys_docx import YSBelge, logo_sigdir


def test_a4_ve_kenarlar():
    s = belge().sections[0]
    assert round(s.page_width.cm, 1) == 21.0 and round(s.page_height.cm, 1) == 29.7
    assert round(s.left_margin.cm, 1) == 2.2 and round(s.right_margin.cm, 1) == 2.0


def test_tablolar_genisligi_asmaz():
    assert all(toplam_genislik_cm(t) <= 16.8 + 0.01 for t in belge().tables)


def test_kapakli_ilk_sayfa_farkli():
    assert belge(profil="kapakli").sections[0].different_first_page_header_footer


def test_tek_sayfa_ilk_sayfada_antet_var():
    assert not belge(profil="tek_sayfa").sections[0].different_first_page_header_footer


def test_dil_tr():
    assert 'w:val="tr-TR"' in styles_xml(belge())


def test_core_properties():
    cp = belge().core_properties
    assert cp.title == "Doküman Kontrol" and cp.keywords == "BGYS-PR-01"


def test_tablo_baslik_tekrari_ve_bolunmez():
    t = belge().tables[-1]
    assert tr_has(t.rows[0], "w:tblHeader") and all(tr_has(r, "w:cantSplit") for r in t.rows)


def test_imza_satiri_yuksekligi():
    assert onay_tablosu(belge()).rows[1].height.cm >= 1.5


def test_icindekiler_kendini_listelemez():
    assert "İçindekiler" not in heading_texts(belge())


def test_update_fields():
    assert "w:updateFields" in settings_xml(belge())


def test_tek_antet_turu():
    assert not hasattr(YSBelge, "_antet_klasik")


def test_logo_oran_korunur(tmp_path):
    yol = png(tmp_path, 1200, 200)
    d = belge(logo=yol)
    en, boy = antet_logo_cm(d)
    assert en <= 2.8 + 0.01 and boy <= 1.3 + 0.01 and abs(en / boy - 6.0) < 0.05


def test_svg_logo_hata(tmp_path):
    with pytest.raises(ValueError, match="SVG"):
        belge(logo=str(tmp_path / "l.svg"), svg_olustur=True)


def test_logo_alt_metin(tmp_path):
    d = belge(logo=png(tmp_path, 300, 100))
    assert d.sections[0].header._element.xpath(".//wp:docPr")[0].get("descr") == "Kuruluş logosu"


def test_turkce_dosya_adi(tmp_path):
    yol = belge_kaydet(tmp_path, kod="İSGYS-PR-01", ad="İş İzni")
    assert os.path.exists(yol)


def test_antet_deprecation():
    from conftest import _kimlik
    with pytest.warns(DeprecationWarning):
        YSBelge(_kimlik(), antet="klasik")


def test_saha_kapaksiz_altbilgi_seridi():
    d = belge(saha=True)
    assert not d.sections[0].different_first_page_header_footer
    assert any("Hazırlayan" in c.text for t in d.sections[0].footer.tables for c in t.rows[0].cells)
    assert "Sayfa" in d.sections[0].footer.paragraphs[-1].text


def test_altbilgi_metni():
    f = belge(profil="tek_sayfa").sections[0].footer.paragraphs[0]
    assert f.text.startswith("Gizlilik: İç Kullanım | Basılı kopya kontrolsüzdür")
    assert "Sayfa" in f.text


def test_logo_sigdir_svg_dogrudan():
    with pytest.raises(ValueError, match="SVG"):
        logo_sigdir(None, "x.svg", 2.8, 1.3)
