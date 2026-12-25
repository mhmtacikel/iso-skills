#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Süreç tanımı: şema, KPI kuralları, proje dizini."""
from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

import hafiza
import surec
from conftest import ORTAK_SCRIPTS

ORNEK = json.loads((ORTAK_SCRIPTS / "surec.ornek.json").read_text(encoding="utf-8"))


@pytest.fixture
def s() -> dict:
    return copy.deepcopy(ORNEK)


def _hata(s: dict, parca: str) -> None:
    hatalar = surec.surec_dogrula(s)
    assert any(parca in h for h in hatalar), hatalar


def test_ornek_gecerli(s):
    assert surec.surec_dogrula(s) == []


@pytest.mark.parametrize("alan", ["ad", "sahip_rol", "amac", "baslangic", "bitis", "girdiler", "ciktilar"])
def test_zorunlu_metin_bos_olamaz(s, alan):
    s[alan] = "  "
    _hata(s, f"SR-06.{alan}: zorunlu")


@pytest.mark.parametrize("alan", ["adimlar", "standart", "riskler", "kpi", "kanitlar"])
def test_zorunlu_liste_bos_olamaz(s, alan):
    s[alan] = []
    _hata(s, f"SR-06.{alan}: en az")


def test_kpi_sayisi_ve_tur_dengesi(s):
    dort = s["kpi"]
    s["kpi"] = dort[:1]
    _hata(s, "2–4 KPI")
    s["kpi"] = dort + [dict(dort[0], no="KPI-06-5")]
    _hata(s, "2–4 KPI")
    s["kpi"] = [k for k in dort if k["tur"] == "İş sonucu"]
    _hata(s, "'Kontrol' türünde")
    s["kpi"] = [k for k in dort if k["tur"] == "Kontrol"]
    _hata(s, "'İş sonucu' türünde")


@pytest.mark.parametrize(("alan", "deger", "parca"), [
    ("formul", "", "formul: zorunlu"),
    ("kaynak", "", "kaynak: zorunlu"),
    ("sorumlu", "", "sorumlu: zorunlu"),
    ("hedef", "95", "hedef: sayı"),
    ("hedef", True, "hedef: sayı"),
    ("uyari", 97, "uyari: hedefin"),
    ("yon", "iyi", "yon:"),
    ("tur", "Süs", "tur:"),
    ("madde", [], "madde: en az"),
    ("madde", ["9.1.1"], "madde: 'iso-…:madde'"),
    ("no", "KPI-07-1", "no: 'KPI-06-"),
])
def test_kpi_alan_hatalari(s, alan, deger, parca):
    s["kpi"][0][alan] = deger
    _hata(s, parca)


def test_ayni_kpi_numarasi_ve_kisi_adi_reddedilir(s):
    s["kpi"][1]["no"] = s["kpi"][0]["no"]
    s["sahip_rol"] = "Ayşe Yılmaz"
    _hata(s, "yineleniyor")
    _hata(s, "kişi adı")


def test_kart_kodu_ve_bozuk_tipler_cokmez(s):
    s["kart"] = "YS-BG-PR-06"
    _hata(s, "kart:")
    for bozuk in (None, [], {"no": 5, "kpi": [3], "adimlar": "x"}):
        assert surec.surec_dogrula(bozuk)


@pytest.mark.parametrize(("yon", "hedef", "uyari", "deger", "durum"), [
    ("Yüksek iyi", 95, 90, None, "Ölçüm yok"),
    ("Yüksek iyi", 95, 90, 95, "Hedefte"),
    ("Yüksek iyi", 95, 90, 92, "Uyarı"),
    ("Yüksek iyi", 95, 90, 90, "Uyarı"),
    ("Yüksek iyi", 95, 90, 89, "Hedef dışı"),
    ("Yüksek iyi", 95, 90, 0, "Hedef dışı"),
    ("Düşük iyi", 30, 45, 48, "Hedef dışı"),
    ("Düşük iyi", 30, 45, 40, "Uyarı"),
    ("Düşük iyi", 30, 45, 0, "Hedefte"),
])
def test_kpi_durumu(yon, hedef, uyari, deger, durum):
    assert surec.kpi_durumu({"yon": yon, "hedef": hedef, "uyari": uyari}, deger) == durum


@pytest.mark.parametrize(("kpi", "tr", "en"), [
    ({"yon": "Yüksek iyi", "hedef": 95, "birim": "%"}, "≥ %95", "≥ 95%"),
    ({"yon": "Yüksek iyi", "hedef": 100, "birim": "%"}, "%100", "100%"),
    ({"yon": "Yüksek iyi", "hedef": 4.3, "birim": "puan"}, "≥ 4,3 puan", "≥ 4.3 puan"),
    ({"yon": "Düşük iyi", "hedef": 30, "birim": "dakika"}, "≤ 30 dakika", "≤ 30 dakika"),
])
def test_hedef_metni(kpi, tr, en):
    assert surec.hedef_metni(kpi, "hedef", "tr") == tr
    assert surec.hedef_metni(kpi, "hedef", "en") == en


# ------------------------------------------------------------- proje dizini
def _proje(tmp_path: Path, s: dict) -> tuple[str, dict]:
    p = json.loads((ORTAK_SCRIPTS / "proje_profili.ornek.json").read_text(encoding="utf-8"))
    p["surecler"] = [{k: s[k] for k in ("no", "ad", "tur", "sahip_rol", "kart")}]
    d = tmp_path / "00_HAFIZA" / "surecler"
    d.mkdir(parents=True)
    (d / "SR-06.json").write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")
    return str(tmp_path), p


def test_surecleri_yukle(tmp_path, s):
    kok, p = _proje(tmp_path, s)
    assert hafiza.profil_dogrula(p) == []
    assert surec.surecleri_yukle(kok, p) == [s]
    assert surec.surecleri_yukle(kok, {}) == []


def test_dizin_ile_dosya_celisirse_ve_dosya_yoksa_hata(tmp_path, s):
    kok, p = _proje(tmp_path, s)
    p["surecler"][0]["sahip_rol"] = "Genel Müdür"
    p["surecler"].append(dict(p["surecler"][0], no="SR-07", kart="YS-SK-07"))
    with pytest.raises(ValueError) as e:
        surec.surecleri_yukle(kok, p)
    assert "sahip_rol" in str(e.value) and "SR-07.json" in str(e.value)


def test_bilinmeyen_onceki_surec_hata(tmp_path, s):
    s["onceki"] = ["SR-99"]
    kok, p = _proje(tmp_path, s)
    with pytest.raises(ValueError, match="SR-99"):
        surec.surecleri_yukle(kok, p)


@pytest.mark.parametrize(("deger", "parca"), [
    ("x", "surecler: liste"),
    ([{"no": "6"}], "surecler[0].no"),
    ([{"no": "SR-06", "ad": "A", "tur": "Ana süreç", "sahip_rol": "", "kart": "YS-SK-06"}], "surecler[0].sahip_rol"),
    ([{"no": "SR-06", "ad": "A", "tur": "Ana süreç", "sahip_rol": "Genel Müdür", "kart": "YS-SK-06"}] * 2, "yineleniyor"),
])
def test_profil_surecler_semasi(deger, parca):
    p = json.loads((ORTAK_SCRIPTS / "proje_profili.ornek.json").read_text(encoding="utf-8"))
    assert hafiza.profil_dogrula(p) == []
    p["surecler"] = deger
    assert any(parca in h for h in hafiza.profil_dogrula(p)), hafiza.profil_dogrula(p)


@pytest.mark.parametrize(("belge", "parca"), [
    ([], "belge: nesne"), ({"surum": "1"}, "belge.surum"), ({"tarih": 5}, "belge.tarih"),
])
def test_kartin_dokuman_bilgisi(s, belge, parca):
    s["belge"] = belge
    _hata(s, parca)


def test_standart_ve_madde_metni():
    assert surec.standart_adi("iso-20000-1") == "ISO/IEC 20000-1"
    assert surec.madde_metni(["iso-9001:8.5.1", "iso-9001:9.1.1", "iso-27001:A.5.18"]) == (
        "9001: 8.5.1, 9.1.1; 27001: A.5.18")


def test_sifir_hedefi_isaretsiz_yazilir():
    k = {"hedef": 0, "uyari": 2, "birim": "adet", "yon": "Düşük iyi"}
    assert surec.hedef_metni(k, "hedef") == "0 adet"
    assert surec.hedef_metni(k, "uyari") == "≤ 2 adet"


def test_kanit_maddesi_istege_bagli_ama_bicimli():
    s = json.loads((ORTAK_SCRIPTS / "surec.ornek.json").read_text(encoding="utf-8"))
    s["kanitlar"][0]["maddeler"] = ["iso-9001:8.6"]
    assert surec.surec_dogrula(s) == []
    s["kanitlar"][0]["maddeler"] = ["8.6"]
    assert any("kanitlar[0].maddeler" in h for h in surec.surec_dogrula(s))
