#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Surec kutuphaneleri ve surec temelli yapiyi anlatan referanslarin testleri."""
from __future__ import annotations

import json
import re

import pytest

import hafiza
import madde_matrisi as mm
import surec
from conftest import KOK

SKILLS = KOK / "skills"
STDLER = sorted(mm.madde_verisi())
OLCULEMEZ = ("düzenli olarak", "gerektiğinde", "en kısa sürede", "periyodik olarak", "yeterli düzeyde",
             "zamanında", "uygun aralıklarla", "makul sürede")
REFERANSLAR = sorted({*SKILLS.glob("*/SKILL.md"), *SKILLS.glob("*/references/*.md")})


def _kutuphane(std: str) -> dict:
    return json.loads((SKILLS / f"{std}-dokuman-seti" / "assets" / "surec_kutuphanesi.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("std", STDLER)
def test_kutuphane_gecerli(std):
    k = _kutuphane(std)
    nolar = {m["no"] for m in mm.maddeler_yukle(std)}
    assert k["std"] == std and len(k["surecler"]) >= 6
    for i, s in enumerate(k["surecler"], start=1):
        assert set(s) == {"ad", "tur", "ne_zaman", "amac", "maddeler", "riskler", "kanitlar", "kpi"}, s["ad"]
        assert s["tur"] in hafiza.SUREC_TURLERI and s["ne_zaman"] and s["amac"] and len(s["kanitlar"]) >= 2
        assert set(s["maddeler"]) <= nolar, (s["ad"], set(s["maddeler"]) - nolar)
        assert all(set(r) == {"tur", "ne", "kontrol", "olcut"} and r["tur"] in ("Risk", "Fırsat") for r in s["riskler"])
        no = f"SR-{i:02d}"
        kpiler = [{**x, "no": f"KPI-{i:02d}-{j}", "kaynak": "-", "sorumlu": "-",
                   "madde": [f"{std}:{m}" for m in x["madde"]]} for j, x in enumerate(s["kpi"], start=1)]
        assert not surec._kpi_hatalari(kpiler, no), s["ad"]
        assert surec.KPI_SAYISI[0] <= len(kpiler) <= surec.KPI_SAYISI[1]
        assert {x["tur"] for x in kpiler} == set(surec.KPI_TURLERI), s["ad"]
        assert {m for x in s["kpi"] for m in x["madde"]} <= nolar, s["ad"]
        assert {x["birim"] for x in kpiler} <= {"%", "puan", "dakika", "saat", "gün", "adet"}
    assert len({s["ad"] for s in k["surecler"]}) == len(k["surecler"])
    metin = json.dumps(k, ensure_ascii=False).lower()
    assert not [x for x in OLCULEMEZ if x in metin]


@pytest.mark.parametrize("std", STDLER)
def test_on_analiz_kutuphane_kopyasi_kaynakla_ayni(std):
    kopya = SKILLS / "iso-on-analiz" / "assets" / "surec_kutuphaneleri" / f"{std}.json"
    assert kopya.read_bytes() == (SKILLS / f"{std}-dokuman-seti" / "assets" / "surec_kutuphanesi.json").read_bytes()


@pytest.mark.parametrize("kalip", (
    r"Sayısal beklenti", r"Mikro 5–8", r"altbilgi_serit", r"Madde-Kanıt Matrisi", r"Kontrol-Kanıt Matrisi",
    r"Birleşik Kanıt Matrisi", r"Altbilgide 3 sütunlu onay", r"belge sonu onay bloğu"))
def test_eski_yapi_metinleri_kalmadi(kalip):
    assert not [f"{y.parent.name}/{y.name}" for y in REFERANSLAR if re.search(kalip, y.read_text(encoding="utf-8"))]


@pytest.mark.parametrize("yol", sorted(SKILLS.glob("iso-*-dokuman-seti/SKILL.md")), ids=lambda y: y.parent.name)
def test_skill_surec_akisini_anlatir(yol):
    metin = yol.read_text(encoding="utf-8")
    for x in ("surec_kutuphanesi.json", "kpi_takip.py", "madde_matrisi.py", "ys_pptx.py", "ys_kimlik.py",
              "madde_kaydi", "references/surec-temelli-yapi.md", "YS-SK-", "YS-LS-03", "YS-EK-01"):
        assert x in metin, x


def test_dokuman_listelerinde_ortak_satirlar_var():
    for std in STDLER:
        ref = SKILLS / f"{std}-dokuman-seti" / "references"
        for y in ([ref / "surum-2019.md", ref / "surum-2025.md"] if std == "iso-27701" else [ref / "dokuman-listesi.md"]):
            metin = y.read_text(encoding="utf-8")
            assert all(re.search(rf"^\| {k}\b", metin, re.M) for k in ("YS-SK-", "YS-LS-03", "YS-FR-06")), y
            assert re.search(r"^\| YS-EK-01 \|.*\| PowerPoint \|", metin, re.M), y
            assert "YS-SN-" not in metin, y


@pytest.mark.parametrize("std", STDLER)
def test_kutuphane_butun_maddeleri_kapsar(std):
    """Olcut: her madde ve kontrol en az bir aday surece baglidir."""
    kapsanan = {m for s in _kutuphane(std)["surecler"] for m in s["maddeler"]}
    assert not [m["no"] for m in mm.maddeler_yukle(std) if m["no"] not in kapsanan]


ESKI_HEDEF_KODLARI = ("YS-KY-PN-01", "YS-KY-PN-03", "YS-ÇY-PN-02", "YS-MM-PN-02", "YS-İG-PN-05", "YS-HY-FR-04",
                      "YS-İS-FR-04", "YS-BG-FR-04", "YS-KV-FR-04", "YS-YZ-FR-02")


@pytest.mark.parametrize("kod", ESKI_HEDEF_KODLARI)
def test_eski_hedef_kodu_kalmadi(kod):
    """Hedef izleme tek dosyadadir (YS-FR-06)."""
    kalip = re.compile(re.escape(kod) + r"(?![\d-])")
    assert not [f"{y.parent.name}/{y.name}" for y in REFERANSLAR if kalip.search(y.read_text(encoding="utf-8"))]


@pytest.mark.parametrize("std", STDLER)
def test_oran_paydasi_yapilmayan_isi_disarida_birakmaz(std):
    """'Suresinde kapanan / kapanan' orani hic kapanmamis isi gizler; payda yapilmasi gereken istir."""
    eylem = re.compile(r"\w+(?:lan|len|nan|nen)\b")
    for s in _kutuphane(std)["surecler"]:
        for k in s["kpi"]:
            pay, _, payda = k["formul"].partition(" / ")
            assert not set(eylem.findall(pay)) & set(eylem.findall(payda)), (k["ad"], k["formul"])
