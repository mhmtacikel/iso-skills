#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""İki dilli üretim: etiket sözlüğü, İngilizce Word, Türkçe kalıntı denetimi."""
from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest
from docx import Document

import belge_dogrula
import hafiza
import kapi
import render
import tutarlilik_tarama as tt
import ys_dil
from conftest import ORTAK_SCRIPTS
from ys_docx import Kimlik, standart_belge

SOZLESME = {
    "kimlik": {
        "kurulus": "KuzeyBulut Yazılım Teknolojileri A.Ş.", "kod": "YS-PR-01", "ad": "Risk Management",
        "tarih": "2026-12-24", "dil": "en", "standart": "ISO/IEC 27001:2022", "sahip_rol": "Risk Manager",
        "hazirlayan": "Risk Manager", "onaylayan": "Chief Executive Officer",
        "gozden_gecirme": "Yıllık", "saklama_suresi": "3 years",
    },
    "roller": [{"rol": "Risk Manager", "sorumluluk": "Keeps the risk register."}],
    "olcutler": [{"ad": "Risks reviewed", "deger": 100, "birim": "%", "siklik": "Quarterly"}],
    "kayitlar": [{"kod": "YS-FR-01", "ad": "Risk Register", "saklama_suresi": "3 years", "sorumlu_rol": "Risk Manager"}],
    "ilgili_dokumanlar": ["YS-EK-01"],
}
GOVDE = """## Purpose
Defines how risks are assessed every 3 months.
## Scope
All services.
## Definitions
Risk: effect of uncertainty.
## Roles and Responsibilities
{{tablo:roller}}
## Procedure
Risks are scored in Jira.
## Records and Retention
{{tablo:kayitlar}}
## Related Documents
{{tablo:ilgili_dokumanlar}}
"""


def _metin(yol: Path) -> str:
    return tt.docx_metin(str(yol))


# ------------------------------------------------------------------ sözlük
def test_her_etiketin_iki_dili_var():
    sozluk = json.loads((ORTAK_SCRIPTS / "dil.json").read_text(encoding="utf-8"))
    assert len(sozluk) > 80
    for tr, en in sozluk.items():
        assert tr.strip() and en.strip()
        assert ys_dil.turkce_kalinti(en) == [], en
        assert ys_dil.etiket(tr) == tr and ys_dil.etiket(tr, "en") == en


def test_eksik_etiket_iki_dilde_de_durdurur():
    for dil in ("tr", "en"):
        with pytest.raises(KeyError, match="olmayan etiket"):
            ys_dil.etiket("olmayan etiket", dil)
    with pytest.raises(ValueError):
        ys_dil.etiket("Revizyon No", "de")


@pytest.mark.parametrize(("metin", "beklenen"), [
    ("The owner reviews risks per YS-İG-PR-01 and ISO 45001.", []),
    ("Erişim is granted", ["Erişim"]),
    ("Backup ve restore", ["ve"]),
    ("Kept by KuzeyBulut Yazılım A.Ş. in Ataşehir", ["Yazılım", "A.Ş", "Ataşehir"]),
    ("Café and naïve résumé", []),
    ("KVKK Art. 5/2-ç Legal obligation", []),      # Turk mevzuatinda bent harfi
    ("Art. 5/2-çalışma", ["çalışma"]),
])
def test_turkce_kalinti(metin, beklenen):
    assert ys_dil.turkce_kalinti(metin) == beklenen


def test_turkce_kalinti_istisna_ozel_adi_gecirir():
    metin = "KuzeyBulut Yazılım A.Ş. follows KVKK (Kişisel Verilerin Korunması Kanunu)."
    assert ys_dil.turkce_kalinti(metin, ["KuzeyBulut Yazılım A.Ş.", "Kişisel Verilerin Korunması Kanunu"]) == []


# ------------------------------------------------------------------- belge
def test_ingilizce_belge_uctan_uca(tmp_path: Path):
    j, m = tmp_path / "YS-PR-01.json", tmp_path / "YS-PR-01.md"
    j.write_text(json.dumps(SOZLESME, ensure_ascii=False), encoding="utf-8")
    m.write_text(GOVDE, encoding="utf-8")
    yol = Path(render.render_bir(str(j), str(m), str(tmp_path / "out")))
    assert yol.name == "YS-PR-01 EN Risk Management.docx"
    d = Document(str(yol))
    assert d.core_properties.language == "en-GB"
    stiller = d.styles.element.xml
    assert "en-GB" in stiller and "tr-TR" not in stiller
    metin = _metin(yol)
    for parca in ("Doc. No: YS-PR-01", "Confidentiality: Internal Use", "Printed copies are uncontrolled",
                  "Page ", "1. Purpose", "Responsibility", "Record Code", "Annual", "Draft"):
        assert parca in metin, parca
    assert ys_dil.turkce_kalinti(metin, [SOZLESME["kimlik"]["kurulus"]]) == []


def test_turkce_belge_dili_degismedi(tmp_path: Path):
    d = standart_belge(Kimlik(kurulus="X", ad="Politika", kod="YS-PL-01"), [("h1", "1. Amaç")])
    assert d.doc.core_properties.language == "tr-TR"
    assert Kimlik(kurulus="X", ad="Politika", kod="YS-PL-01").dosya_adi() == "YS-PL-01 Politika.docx"


def test_ingilizcede_terim_sozlugu_calismaz():
    d = standart_belge(Kimlik(kurulus="X", ad="Plan", kod="YS-PL-01", dil="en"), [("p", "RTO and SoA apply.")])
    assert any(p.text == "RTO and SoA apply." for p in d.doc.paragraphs)


def test_esas_dil_kapakta_yazar(tmp_path: Path):
    for dil, beklenen in (("en", "Governing Version | Turkish"), ("tr", "Esas Sürüm | Türkçe")):
        d = standart_belge(Kimlik(kurulus="X", ad="A", kod="YS-PR-01", dil=dil, esas_dil="tr"), [])
        satirlar = [" | ".join(c.text for c in r.cells) for t in d.doc.tables for r in t.rows]
        assert beklenen in satirlar


@pytest.mark.parametrize(("yer", "deger", "parca"), [
    ("govde", GOVDE.replace("All services.", "Tüm hizmetler."), "Türkçe metin"),
    ("govde", GOVDE.replace("## Scope", "## Kapsam"), "'Kapsam' bölümü"),
    ("govde", GOVDE.replace("in Jira.", "in Jira as soon as possible."), "ölçülemez ifade"),
    ("dil", "de", "kimlik.dil"),
])
def test_ingilizce_dogrulama_hatalari(yer, deger, parca):
    s, g = copy.deepcopy(SOZLESME), GOVDE
    if yer == "govde":
        g = deger
    else:
        s["kimlik"]["dil"] = deger
    assert belge_dogrula.dogrula_belge(SOZLESME, GOVDE) == []
    assert any(parca in h for h in belge_dogrula.dogrula_belge(s, g)), belge_dogrula.dogrula_belge(s, g)


# ----------------------------------------------------------- profil ve kapı
def _profil(**ek) -> dict:
    p = json.loads((ORTAK_SCRIPTS / "proje_profili.ornek.json").read_text(encoding="utf-8"))
    p.update(ek)
    return p


@pytest.mark.parametrize(("ek", "parca"), [
    ({"dil": "de"}, "dil:"), ({"esas_dil": "x"}, "esas_dil:"), ({"dil_istisnalari": "x"}, "dil_istisnalari:"),
])
def test_profil_dil_semasi(ek, parca):
    assert hafiza.profil_dogrula(_profil(dil="en", esas_dil="tr", dil_istisnalari=["KVKK"])) == []
    assert any(h.startswith(parca) for h in hafiza.profil_dogrula(_profil(**ek)))


def test_profil_dili_belgede_yazmasa_da_gecerli(tmp_path: Path):
    s = copy.deepcopy(SOZLESME)
    del s["kimlik"]["dil"]
    s["kimlik"]["kapsam_notu"] = "Offices in İstanbul Ataşehir Merkez Ofis."
    k = tmp_path / "kaynak"
    k.mkdir()
    (k / "YS-PR-01.json").write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")
    (k / "YS-PR-01.md").write_text(GOVDE, encoding="utf-8")
    p = _profil(dil="en")
    p["kurumsal_kimlik"]["logo"] = None
    py = tmp_path / "00_HAFIZA" / "proje_profili.json"
    hafiza.profil_yaz(py, p)
    assert kapi.kapi_k3(k, p) == []
    assert kapi.kapi_k3(k) != []
    assert kapi.main(["K3", "--kaynak", str(k), "--profil", str(py)]) == 0
    assert render.main([str(k), "--cikti", str(tmp_path / "o"), "--profil", str(py)]) == 0
    assert (tmp_path / "o" / "YS-PR-01 EN Risk Management.docx").is_file()


# ------------------------------------------------------------------ tarama
def _docx(yol: Path, *paragraflar: str) -> None:
    d = Document()
    for p in paragraflar:
        d.add_paragraph(p)
    d.save(str(yol))


def test_tarama_ingilizce_belgede_turkce_bloker_istisna_gecer(tmp_path: Path):
    p = _profil()
    _docx(tmp_path / "YS-PR-01 EN Risk.docx", "KuzeyBulut Yazılım Teknolojileri A.Ş. uses SLA and RTO.")
    sozluk = tt.profilden_sozluk(p)
    sonuc = tt.tara(str(tmp_path), sozluk)
    assert sonuc["bloker"] == {} and "10 Kalan Ingilizce kisaltma (K3)" not in sonuc["uyari"]
    _docx(tmp_path / "YS-PR-01 EN Risk.docx", "Risk sahibi reviews it periodically.")
    b = tt.tara(str(tmp_path), sozluk)["bloker"]
    assert "sahibi" in b["19 Ingilizce belgede Turkce metin"][0]
    assert "periodically" in b["4 Olculemez ifade"][0]


def test_tarama_ingilizce_kapsam_metni(tmp_path: Path):
    p = _profil()
    _docx(tmp_path / "YS-EK-01 EN Scope.docx", "Software development in the cloud.")
    assert "16 Kapsam metni sapmasi" not in tt.tara(str(tmp_path), tt.profilden_sozluk(p))["bloker"]
    p["kapsam"]["metin_en"] = "Cloud hosting."
    assert "16 Kapsam metni sapmasi" in tt.tara(str(tmp_path), tt.profilden_sozluk(p))["bloker"]
    p["kapsam"]["metin_en"] = "Software development in the cloud."
    assert tt.tara(str(tmp_path), tt.profilden_sozluk(p))["bloker"] == {}


def test_kurum_kisaltmalari_turkce_kalinti_sayilmaz():
    assert ys_dil.turkce_kalinti("Registered in VERBİS and İYS") == []
    assert ys_dil.turkce_kalinti("VERBİS kaydı") == ["kaydı"]


def test_envanter_no_on_eki_ingilizcede_kalir():
    assert ys_dil.turkce_kalinti("İF No, İF-12") == []
    assert ys_dil.turkce_kalinti("İF kaydı İFADE") == ["İF", "kaydı", "İFADE"]
