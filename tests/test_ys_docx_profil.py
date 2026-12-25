#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Motor v3: profil secimi, metaveri, kodlama, firma sablonu modlari."""
from __future__ import annotations

import pytest
from docx import Document
from docx.oxml.ns import qn
from docx.shared import Cm, RGBColor

from conftest import _kimlik, png
from ys_docx import Kimlik, YSBelge, profil_sec, sablon_temasi, standart_belge

BOLUMLER_PL = [("h1", "1. Amaç ve Kapsam"), ("p", "Politika metni.")]
BOLUMLER_PR = [("h1", "1. Amaç"), ("p", "Prosedür metni.")]


def K(**kw) -> Kimlik:
    kod = kw.pop("kod", "YS-BG-PR-01")
    ad = kw.pop("ad", "Doküman Kontrol")
    k = _kimlik(kod, ad)
    for a, v in kw.items():
        setattr(k, a, v)
    return k


def _metinler(el):
    return "".join(t.text or "" for t in el.iter(qn("w:t")))


def tum_metin(d) -> str:
    return _metinler(d.doc.element.body)


def antet_metni(d) -> str:
    return _metinler(d.doc.sections[0].header._element)


def sayi_onay_blogu(d) -> int:
    """Onay bilgisi: kapak tablosu, sondaki tablo veya talimattaki son satir."""
    n = sum(1 for t in d.doc.tables for r in t.rows if r.cells[0].text == "Hazırlayan")
    n += sum(1 for p in d.doc.paragraphs if "Hazırlayan: " in p.text)
    for s in d.doc.sections:
        assert "Hazırlayan" not in _metinler(s.footer._element)
    return n


def kapak_var(d) -> bool:
    return any(p.style.name == "YS Kapak Baslik" for p in d.doc.paragraphs)


def baslik1_rengi(d) -> str:
    return str(d.doc.styles["Heading 1"].font.color.rgb)


def stil_adlari(d) -> list:
    return [s.name for s in d.doc.styles]


def _firma_sablonu(yol, genislik=21.0, yukseklik=29.7):
    doc = Document()
    doc.styles["Normal"].font.name = "Arial"
    h1 = doc.styles["Heading 1"]
    h1.font.name = "Arial"
    h1.font.color.rgb = RGBColor.from_string("C00000")
    s = doc.sections[0]
    s.page_width, s.page_height = Cm(genislik), Cm(yukseklik)
    doc.sections[0].header.paragraphs[0].text = "ACME A.Ş. | {{DOK_KOD}} | {{DOK_AD}} | Rev {{REV_NO}} {{TARIH}} {{GIZLILIK}}"
    doc.save(str(yol))
    return str(yol)


@pytest.fixture
def sablon_firma(tmp_path):
    return _firma_sablonu(tmp_path / "sablon_firma.docx")


@pytest.fixture
def sablon_letter(tmp_path):
    return _firma_sablonu(tmp_path / "sablon_letter.docx", 21.59, 27.94)


def test_profil_sec_turden():
    assert profil_sec(K(kod="YS-BG-PL-01")) == "tek_sayfa"
    assert profil_sec(K(kod="YS-İG-TL-04")) == "talimat"
    assert profil_sec(K(kod="YS-FR-03")) == "saha"
    assert profil_sec(K(kod="YS-BG-PR-01")) == "kapakli"
    assert profil_sec(K(kod="YS-XX-01")) == "kapakli"
    assert profil_sec(K(kod="", tur="yol_gosterici")) == "yol_gosterici"


def test_tur_kodu():
    assert K(kod="YS-BG-PR-03").tur_kodu == "PR"
    assert K(kod="YS-İG-TL-04").tur_kodu == "TL"
    assert K(kod="YS-FR-01-02").tur_kodu == "FR"
    assert K(kod="").tur_kodu == "" and K(kod="saçma").tur_kodu == ""


def test_yeni_alan_varsayilanlari():
    k = K()
    assert (k.durum, k.sahip_rol, k.gozden_gecirme, k.erisim_grubu, k.saklama_suresi,
            k.standart_maddeleri) == ("Taslak", "", "Yıllık", "", "", [])


def test_politika_kapaksiz_tek_onay():
    d = standart_belge(K(kod="YS-BG-PL-01"), BOLUMLER_PL)
    assert sayi_onay_blogu(d) == 1 and not kapak_var(d)


def test_kapakli_tek_onay():
    d = standart_belge(K(kod="YS-BG-PR-01"), BOLUMLER_PR)
    assert sayi_onay_blogu(d) == 1 and kapak_var(d)


def test_talimatta_tek_onay_formda_yok():
    assert sayi_onay_blogu(standart_belge(K(kod="YS-İG-TL-04"), BOLUMLER_PR)) == 1
    assert sayi_onay_blogu(standart_belge(K(kod="YS-İG-TL-04"), BOLUMLER_PR, saha=True)) == 1
    assert sayi_onay_blogu(standart_belge(K(kod="YS-FR-03"), BOLUMLER_PR, saha=True)) == 0


def test_yol_gosterici_onaysiz():
    d = standart_belge(K(kod="", tur="yol_gosterici"), BOLUMLER_PR)
    assert sayi_onay_blogu(d) == 0 and "yönetim sistemi dokümanı değildir" in tum_metin(d)


def test_metaveri_kontrol_tablosunda():
    d = standart_belge(K(kod="YS-BG-PR-01", sahip_rol="BGYS Yöneticisi", saklama_suresi="5 Yıl",
                         standart_maddeleri=["7.5", "A.5.1"]), BOLUMLER_PR)
    m = tum_metin(d)
    assert "BGYS Yöneticisi" in m and "5 Yıl" in m and "7.5, A.5.1" in m and "Taslak" in m


def test_karma_firma_rengi(sablon_firma):
    d = YSBelge(K(), sablon=sablon_firma)
    assert baslik1_rengi(d) == "C00000"
    assert d.tema["ana_renk"] == "C00000" and d.tema["govde_font"] == "Arial"
    assert "YS Govde" in stil_adlari(d)


def test_karma_yer_tutucu_doldurulur(sablon_firma):
    d = YSBelge(K(kod="YS-BG-PR-01", ad="Doküman Kontrol"), sablon=sablon_firma)
    h = antet_metni(d)
    assert "YS-BG-PR-01" in h and "Doküman Kontrol" in h and "{{" not in h and "00" in h


def _yer_tutucusuz(tmp_path):
    doc = Document()
    doc.sections[0].header.paragraphs[0].text = "ACME A.Ş. Kurumsal Antet"
    doc.save(str(tmp_path / "s.docx"))
    return str(tmp_path / "s.docx")


def test_karma_yer_tutucusuz_tek_sayfa_kontrol_tablosu_basta(tmp_path):
    d = standart_belge(K(kod="YS-BG-PL-01", sahip_rol="BGYS Yöneticisi"), BOLUMLER_PL,
                       sablon=_yer_tutucusuz(tmp_path))
    assert antet_metni(d) == "ACME A.Ş. Kurumsal Antet"
    m = tum_metin(d)
    assert m.startswith("Doküman Kontrol Tablosu") and "BGYS Yöneticisi" in m


def test_karma_yer_tutucusuz_kapakli_tablo_kapaktan_sonra_tekrarsiz(tmp_path):
    d = standart_belge(K(kod="YS-BG-PR-01", sahip_rol="BGYS Yöneticisi"), BOLUMLER_PR,
                       sablon=_yer_tutucusuz(tmp_path))
    m = tum_metin(d)
    assert "Doküman Kontrol Tablosu" not in m and m.startswith(d.k.kurulus)
    assert "BGYS Yöneticisi" in m


@pytest.mark.parametrize("kod,mod,sablon_adi", [
    ("YS-İG-TL-04", "karma", "firma"), ("YS-İG-TL-04", "birebir", "firma"),
    ("YS-İG-TL-04", "karma", "bos"), ("YS-BG-PL-01", "karma", "firma"),
    ("YS-BG-PR-01", "karma", "firma"), ("YS-BG-PL-01", "birebir", "bos"),
])
def test_sablonla_tek_onay_blogu(tmp_path, sablon_firma, kod, mod, sablon_adi):
    if sablon_adi == "bos":
        Document().save(str(tmp_path / "b.docx"))
        sablon = str(tmp_path / "b.docx")
    else:
        sablon = sablon_firma
    d = standart_belge(K(kod=kod, sahip_rol="Rol X", saklama_suresi="3 Yıl"), BOLUMLER_PR,
                       sablon=sablon, sablon_modu=mod)
    assert sayi_onay_blogu(d) == 1
    assert "Rol X" in tum_metin(d) + "".join(_metinler(t._tbl) for s in d.doc.sections
                                              for t in s.footer.tables) + _metinler(
        d.doc.sections[0].footer._element)


@pytest.mark.parametrize("kod", ["YS-BG-PL-01", "YS-İG-TL-01", "YS-BG-PR-01"])
def test_sahip_ve_saklama_gorunur(kod):
    d = standart_belge(K(kod=kod, sahip_rol="Rol X", saklama_suresi="3 Yıl"), BOLUMLER_PR)
    m = tum_metin(d) + _metinler(d.doc.sections[0].footer._element)
    assert "Rol X" in m and "3 Yıl" in m


def test_karma_yabanci_unvan_uyarir(sablon_firma):
    d = YSBelge(K(), sablon=sablon_firma)   # antette ACME A.Ş., kimlikte KuzeyBulut
    assert any("ACME" in u for u in d.uyarilar)


def test_birebir_stil_degismez(sablon_firma):
    d = YSBelge(K(), sablon=sablon_firma, sablon_modu="birebir")
    assert "YS Govde" not in stil_adlari(d)
    assert "{{" not in antet_metni(d)
    assert "Doküman Kontrol Tablosu" not in tum_metin(d)
    d.h1("Başlık").p("Metin").tablo(["a"], [["b"]])   # YS stilsiz de yazabilmeli


def test_birebir_bos_antet_eklenmez(tmp_path):
    Document().save(str(tmp_path / "s.docx"))
    d = YSBelge(K(), sablon=str(tmp_path / "s.docx"), sablon_modu="birebir")
    assert not d.doc.sections[0].header.tables


def test_letter_sablon_korunur_ve_uyarir(sablon_letter):
    d = YSBelge(K(), sablon=sablon_letter)
    assert round(d.doc.sections[0].page_width.cm, 1) == 21.6 and d.uyarilar


def test_sablon_temasi(sablon_firma):
    t = sablon_temasi(sablon_firma)
    assert t["ana_renk"] == "C00000" and t["govde_font"] == "Arial" and t["baslik_font"] == "Arial"
    assert t["sayfa"]["en"] == 21.0 and t["sayfa"]["boy"] == 29.7 and "sol" in t["sayfa"]


def test_gecersiz_sablon_modu():
    with pytest.raises(ValueError):
        YSBelge(K(), sablon_modu="x")


def test_geriye_uyum_antet_param():
    with pytest.warns(DeprecationWarning):
        YSBelge(K(), antet="klasik")


def test_eksik_logo_ve_sablon_file_not_found(tmp_path):
    with pytest.raises(FileNotFoundError, match="Logo"):
        YSBelge(K(), logo=str(tmp_path / "yok_logo.png"))
    with pytest.raises(FileNotFoundError, match="Şablon"):
        YSBelge(K(), sablon=str(tmp_path / "yok_sablon.docx"))


def test_sadece_gorsel_iceren_sablon_anteti_korunur(tmp_path):
    from docx.oxml import OxmlElement

    # 1) Metinsiz/tablosuz ama w:drawing (logo resmi) iceren antet korunmali
    sablon_drawing = tmp_path / "s_drawing.docx"
    doc = Document()
    doc.sections[0].header.paragraphs[0].add_run().add_picture(png(tmp_path, 80, 40, "l.png"))
    doc.save(str(sablon_drawing))

    d1 = YSBelge(K(), sablon=str(sablon_drawing))
    hdr1 = d1.doc.sections[0].header
    assert not hdr1.tables
    assert hdr1._element.xpath(".//*[local-name()='drawing']")

    # 2) Eski bicim w:pict iceren antet de korunmali
    sablon_pict = tmp_path / "s_pict.docx"
    doc2 = Document()
    run2 = doc2.sections[0].header.paragraphs[0].add_run()
    run2._r.append(OxmlElement("w:pict"))
    doc2.save(str(sablon_pict))

    d2 = YSBelge(K(), sablon=str(sablon_pict))
    assert not d2.doc.sections[0].header.tables


def test_kimlik_yururluk_alani_kaldirildi():
    assert "yururluk" not in Kimlik.__dataclass_fields__
    assert not hasattr(K(), "yururluk")


def test_kapak_ve_sabit_baslik_baslik_fontunu_kullanir():
    d = YSBelge(K(), tema={"govde_font": "Calibri", "baslik_font": "Georgia"})
    for ad in ("YS Kapak Baslik", "YS Sabit Baslik"):
        rf = d.doc.styles[ad].element.rPr.find(qn("w:rFonts"))
        assert rf is not None
        assert all(rf.get(qn(f"w:{a}")) == "Georgia" for a in ("ascii", "hAnsi", "eastAsia", "cs"))

    rf_govde = d.doc.styles["YS Govde"].element.rPr.find(qn("w:rFonts"))
    assert rf_govde is not None
    assert rf_govde.get(qn("w:ascii")) == "Calibri"
