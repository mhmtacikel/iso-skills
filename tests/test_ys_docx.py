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
    assert cp.title == "Doküman Kontrol" and cp.keywords == "YS-BG-PR-01"


def test_tablo_baslik_tekrari_ve_bolunmez():
    t = belge().tables[-1]
    assert tr_has(t.rows[0], "w:tblHeader") and all(tr_has(r, "w:cantSplit") for r in t.rows)


def test_onay_tablosunda_yalniz_unvan_var_imza_alani_yok():
    d = belge(profil="tek_sayfa")
    t = d.tables[-1]
    assert [c.text for c in t.rows[0].cells] == ["Hazırlayan", "Kontrol Eden", "Onaylayan"]
    assert len(t.rows) == 2 and not any("İmza" in p.text for p in d.paragraphs)


def _uzun_belge(satir: int):
    import tempfile
    from docx import Document
    from conftest import _kimlik
    from ys_docx import standart_belge
    bolumler = [("h1", "1. Amaç")] + [("p", f"Paragraf {i}") for i in range(satir)]
    with tempfile.TemporaryDirectory() as tmp:
        yol = standart_belge(_kimlik(), bolumler).kaydet(os.path.join(tmp, "u.docx"))
        return Document(yol)


def _toc_var(doc) -> bool:
    return any("TOC " in (t.text or "") for t in doc.element.body.iter(
        "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}instrText"))


def test_icindekiler_kendini_listelemez():
    d = _uzun_belge(200)
    assert _toc_var(d)
    assert "İçindekiler" not in heading_texts(d)


def test_icindekiler_esigi():
    assert not _toc_var(_uzun_belge(100))   # 101/45 -> 3 sayfa
    assert _toc_var(_uzun_belge(140))       # 141/45 -> 4 sayfa


def test_baslik_fontlari_tema_niteliksiz():
    from docx.oxml.ns import qn
    d = belge()
    for ad in ("Heading 1", "Heading 2", "Heading 3"):
        rf = d.styles[ad].element.rPr.find(qn("w:rFonts"))
        assert not [a for a in rf.attrib if a.lower().endswith("theme")]
        assert all(rf.get(qn(f"w:{a}")) == "Calibri" for a in ("ascii", "hAnsi", "eastAsia", "cs"))


def test_altbilgi_alan_kodlari():
    ftr = belge().sections[0].footer._element
    kodlar = [t.text.strip() for t in ftr.iter(
        "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}instrText")]
    assert "PAGE" in kodlar and "NUMPAGES" in kodlar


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
    yol = belge_kaydet(tmp_path, kod="YS-İG-PR-01", ad="İş İzni")
    assert os.path.exists(yol)


def test_antet_deprecation():
    from conftest import _kimlik
    with pytest.warns(DeprecationWarning):
        YSBelge(_kimlik(), antet="klasik")


def test_saha_kapaksiz_altbilgide_onay_yok():
    d = belge(saha=True)
    assert not d.sections[0].different_first_page_header_footer
    assert not d.sections[0].footer.tables
    assert "Sayfa" in d.sections[0].footer.paragraphs[-1].text


def test_altbilgi_metni():
    f = belge(profil="tek_sayfa").sections[0].footer.paragraphs[0]
    assert f.text.startswith("Gizlilik: İç Kullanım | Basılı kopya kontrolsüzdür")
    assert "Sayfa" in f.text


def test_logo_sigdir_svg_dogrudan():
    with pytest.raises(ValueError, match="SVG"):
        logo_sigdir(None, "x.svg", 2.8, 1.3)


def test_tablo_basligi_sayfa_dibinde_yalniz_kalmaz():
    d = belge()
    assert d.styles["YS Tablo Basligi"].paragraph_format.keep_with_next is True
