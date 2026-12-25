#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Süreç kartı (YS-SK) ve onay bilgisinin tek yeri."""
from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest
from docx import Document
from docx.oxml.ns import qn

import hafiza
import render
import tutarlilik_tarama as tt
import ys_dil
from conftest import ORTAK_SCRIPTS, _kimlik
from ys_docx import Kimlik, profil_sec, standart_belge, surec_karti

ORNEK = json.loads((ORTAK_SCRIPTS / "surec.ornek.json").read_text(encoding="utf-8"))
BOLUMLER = ["1. Kimlik", "2. Akış", "3. Standart karşılığı", "4. Risk, fırsat ve kontrol",
            "5. Ölçüm", "6. Kanıt", "7. İlgili dokümanlar"]
GOVDE = [("h1", "1. Amaç"), ("p", "Metin.")]


@pytest.fixture
def s() -> dict:
    return copy.deepcopy(ORNEK)


def _k(**ek) -> Kimlik:
    return Kimlik(**{"kurulus": "KuzeyBulut Yazılım Teknolojileri A.Ş.", "ad": "Müşteri Destek",
                     "kod": "YS-SK-06", "tarih": "2026-12-24", "hazirlayan": "Müşteri Destek Sorumlusu",
                     "kontrol_eden": "Bilgi Güvenliği Yöneticisi", "onaylayan": "Genel Müdür", **ek})


def _xml_metin(el) -> str:
    return "".join(t.text or "" for t in el.iter(qn("w:t")))


def _satirlar(d) -> list[str]:
    return [" | ".join(dict.fromkeys(c.text for c in r.cells)) for t in d.tables for r in t.rows]


def _basliklar(d) -> list[str]:
    return [p.text for p in d.paragraphs if p.style.name == "Heading 1"]


# ------------------------------------------------------------------- kart
def test_kart_yedi_bolum_kapaksiz_ve_sonda_onay(s):
    d = surec_karti(s, _k()).doc
    assert profil_sec(_k()) == "surec_karti"
    assert _basliklar(d) == BOLUMLER
    assert not any(p.style.name == "YS Kapak Baslik" for p in d.paragraphs)
    son = d.tables[-1]
    assert [c.text for c in son.rows[0].cells] == ["Hazırlayan", "Kontrol Eden", "Onaylayan"]
    assert [c.text for c in son.rows[1].cells][2] == "Genel Müdür"


def test_kart_surec_dosyasindaki_her_bilgiyi_tasir(s):
    metin = _xml_metin(surec_karti(s, _k()).doc.element.body)
    for alan in ("sahip_rol", "birim", "lokasyon", "amac", "baslangic", "bitis", "girdiler", "ciktilar",
                 "musteri", "kaynak", "yetkinlik", "dis_kaynak"):
        assert s[alan] in metin, alan
    for liste, alanlar in (("adimlar", ("ad", "kim", "is")), ("standart", ("nasil",)),
                           ("riskler", ("ne", "kontrol", "olcut")), ("kanitlar", ("kayit", "yer", "saklama")),
                           ("kpi", ("no", "ad", "formul", "siklik", "kaynak", "sorumlu"))):
        for oge in s[liste]:
            for a in alanlar:
                assert oge[a] in metin, (liste, a)
    assert "≥ %95" in metin and "ISO/IEC 27001" in metin and "A.5.18, A.8.3" in metin
    assert "9001: 8.5.1, 9.1.1" in metin


def test_olculmemis_baslangic_ve_onaysiz_hedef_gorunur(s):
    s["kpi"][0].update(baslangic=0, hedef_onay=True)
    olcum = [r for r in _satirlar(surec_karti(s, _k()).doc) if "KPI-06-" in r]
    assert "%0" in olcum[0] and "[DOLDURULACAK" not in olcum[0] and "öneri" not in olcum[0]
    assert "[DOLDURULACAK: ilk ölçüm]" in olcum[1] and "(öneri)" in olcum[1]


def test_onceki_sonraki_surec_adiyla(s):
    s["onceki"], s["sonraki"] = ["SR-05"], ["SR-07"]
    metin = _xml_metin(surec_karti(s, _k(), surec_adlari={"SR-05": "Satış"}).doc.element.body)
    assert "SR-05 Satış" in metin and "SR-07" in metin


@pytest.mark.parametrize("n", [1, 5, 9])
def test_adim_sayisi_tabloyu_tasirmaz(s, n):
    s["adimlar"] = [{"ad": f"Adım{i} çok uzun bir adım adı", "kim": "Rol", "is": f"iş-{i}"} for i in range(n)]
    d = surec_karti(s, _k()).doc
    assert all(f"iş-{i}" in _xml_metin(d.element.body) for i in range(n))
    for t in d.tables:
        assert len(t.columns) <= 7
        assert sum(c.width for c in t.columns) <= 16.9 * 360000


def test_ilgili_dokuman_koprulu_dosyasi_yoksa_duz_metin(s):
    d = surec_karti(s, _k(), baglantilar={"YS-FR-06": "../04 Kayıt/YS-FR-06 Hedef ve KPI Takibi.xlsx"}).doc
    kopruler = d.element.body.findall(f".//{qn('w:hyperlink')}")
    assert [_xml_metin(k) for k in kopruler] == ["YS-FR-06 Hedef ve KPI Takibi"]
    hedef = d.part.rels[kopruler[0].get(qn("r:id"))]
    assert hedef.is_external and hedef.target_ref == "../04%20Kay%C4%B1t/YS-FR-06%20Hedef%20ve%20KPI%20Takibi.xlsx"
    assert "YS-BG-PR-09 Bilgi Güvenliği Olay Yönetimi" in _xml_metin(d.element.body)


def test_hatali_surec_kart_uretmez(s):
    s["kpi"] = []
    with pytest.raises(ValueError, match="KPI"):
        surec_karti(s, _k())


def _ingilizce(deger):
    """Süreç metinlerini İngilizce yer tutucuya çevirir; numara, kod ve seçenek değerleri kalır."""
    sabit = {"no", "kart", "std", "maddeler", "madde", "kod", "onceki", "sonraki", "yon", "tur"}
    if isinstance(deger, dict):
        return {a: v if a in sabit else _ingilizce(v) for a, v in deger.items()}
    if isinstance(deger, list):
        return [_ingilizce(x) for x in deger]
    return "Text" if isinstance(deger, str) else deger


def test_ingilizce_kartta_turkce_kalmaz(s):
    s = _ingilizce(s)
    for k in s["kpi"]:
        k["birim"], k["siklik"] = "%", "Aylık"
    k = _k(dil="en", ad="Customer Support", hazirlayan="Support Lead", kontrol_eden="", onaylayan="General Manager")
    metin = _xml_metin(surec_karti(s, k).doc.element.body)
    assert ys_dil.turkce_kalinti(metin) == []
    for parca in ("1. Identity", "5. Measurement", "≥ 95%", "Monthly", "[TO BE COMPLETED: first measurement]"):
        assert parca in metin, parca


# ------------------------------------------------------------- onayın yeri
@pytest.mark.parametrize("kod", ["YS-BG-PR-01", "YS-EK-01", "YS-PN-01", "YS-BG-PL-01", "YS-İG-TL-04",
                                 "YS-FR-03", "YS-SK-06"])
def test_onay_tek_yerde_ve_altbilgide_yok(kod):
    d = standart_belge(_k(kod=kod, sahip_rol="Rol X"), GOVDE).doc
    n = _xml_metin(d.element.body).count("Genel Müdür")
    assert n == (0 if "-FR-" in kod else 1)
    for b in d.sections:
        alt = _xml_metin(b.footer._element)
        assert "Hazırlayan" not in alt and "Onaylayan" not in alt and "Sahip" not in alt
        assert "Basılı kopya kontrolsüzdür" in alt and not b.footer.tables


def test_onay_kapakli_belgede_kapakta():
    d = standart_belge(_k(kod="YS-BG-PR-01"), GOVDE).doc
    assert "Onaylayan | Genel Müdür" in _satirlar(d)
    assert [r.cells[0].text for r in d.tables[0].rows][-3:] == ["Hazırlayan", "Kontrol Eden", "Onaylayan"]


def test_onay_talimatta_tek_satir():
    d = standart_belge(_k(kod="YS-İG-TL-04", sahip_rol="Depo Sorumlusu", saklama_suresi="3 yıl"), GOVDE).doc
    assert d.paragraphs[-1].text == ("Sahip: Depo Sorumlusu | Saklama: 3 yıl | Hazırlayan: Müşteri Destek Sorumlusu"
                                     " | Kontrol Eden: Bilgi Güvenliği Yöneticisi | Onaylayan: Genel Müdür")


# ------------------------------------------------------------------ komut
def _proje(tmp_path: Path, s: dict) -> tuple[Path, Path, Path]:
    p = json.loads((ORTAK_SCRIPTS / "proje_profili.ornek.json").read_text(encoding="utf-8"))
    p["kurumsal_kimlik"]["logo"] = None
    p["surecler"] = [{a: s[a] for a in ("no", "ad", "tur", "sahip_rol", "kart")}]
    py = tmp_path / "00_HAFIZA" / "proje_profili.json"
    hafiza.profil_yaz(py, p)
    sy = tmp_path / "00_HAFIZA" / "surecler" / "SR-06.json"
    sy.parent.mkdir()
    sy.write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")
    return py, sy, tmp_path / "03_SUREC"


def test_komut_karti_uretir_ve_var_olan_belgeye_kopru_kurar(tmp_path, s, capsys):
    s["belge"] = {"revizyon": "01", "tarih": "2026-12-24", "onaylayan": "Genel Müdür"}
    py, sy, cikti = _proje(tmp_path, s)
    (tmp_path / "04_KAYIT").mkdir()
    (tmp_path / "04_KAYIT" / "YS-FR-06 Hedef ve KPI Takibi.xlsx").write_bytes(b"x")
    assert render.main(["--surec", str(sy), "--cikti", str(cikti), "--profil", str(py)]) == 0
    d = Document(str(cikti / "YS-SK-06 Süreç Kartı - Müşteri Destek.docx"))
    ust = _xml_metin(d.sections[0].header._element)
    assert "Süreç Kartı - Müşteri Destek" in ust and "Rev. 01 / 2026-12-24" in ust
    assert [r.target_ref for r in d.part.rels.values() if r.is_external] == [
        "../04_KAYIT/YS-FR-06%20Hedef%20ve%20KPI%20Takibi.xlsx"]
    assert [c.text for c in d.tables[-1].rows[1].cells] == ["Müşteri Destek Sorumlusu", "", "Genel Müdür"]


def test_komut_eksik_onayi_gizlemez_hatada_dosya_yazmaz(tmp_path, s, capsys):
    s.pop("belge")
    py, sy, cikti = _proje(tmp_path, s)
    assert render.main(["--surec", str(sy), "--cikti", str(cikti), "--profil", str(py)]) == 0
    d = Document(str(next(cikti.glob("*.docx"))))
    assert "[DOLDURULACAK]" in d.tables[-1].rows[1].cells[2].text
    s["sahip_rol"] = ""
    sy.write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")
    assert render.main(["--surec", str(sy), "--cikti", str(tmp_path / "x"), "--profil", str(py)]) == 2
    assert not (tmp_path / "x").exists() and "sahip_rol" in capsys.readouterr().err


# ----------------------------------------------------------------- tarama
@pytest.mark.parametrize("kod", ["YS-BG-PR-01", "YS-BG-PL-01", "YS-SK-06", "YS-İG-TL-04"])
def test_tarama_hazirlayan_onaylayan_ayni_rol(tmp_path, kod):
    ad = "20 Hazirlayan ile onaylayan ayni rol"

    def uyari(**ek):
        for f in tmp_path.glob("*.docx"):
            f.unlink()
        k = _k(kod=kod, **ek)
        standart_belge(k, GOVDE).kaydet(str(tmp_path / k.dosya_adi()))
        return tt.tara(str(tmp_path), {})["uyari"].get(ad, [])

    assert uyari() == []
    assert len(uyari(hazirlayan="Genel Müdür")) == 1
    assert uyari(hazirlayan="Genel Müdür", onay_gerekcesi="16 çalışanlı kuruluşta ikinci yetkili yok") == []


@pytest.mark.parametrize("kod", ["YS-BG-PL-01", "YS-SK-06", "YS-İG-TL-04"])
def test_onay_bilgisi_son_bolumun_metni_sayilmaz(tmp_path, kod):
    yol = tmp_path / f"{kod} A.docx"
    standart_belge(_k(kod=kod, sahip_rol="Rol X"), GOVDE).kaydet(str(yol))
    assert tt.docx_bolumler(str(yol)) == [("1. Amaç", "Metin.")]
