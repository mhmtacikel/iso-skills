#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Soru bankasi (soru_bankasi.py + soru_bankasi.json)."""
from __future__ import annotations

import json

import pytest

import soru_bankasi as sb
from conftest import ORTAK_SCRIPTS


def _soru(no: int = 1, **ozel) -> dict:
    return {"no": f"S-{no:03d}", "std": ["*"], "asama": "baslangic", "alan": "yonetim",
            "soru": "Firmanın tam unvanı nedir?", "neden": "Belgelerin başlığına yazılır.",
            "ornek": "Fener Eğitim A.Ş.", "tur": "metin", "secenekler": [], "sutunlar": [], "belge": "",
            "kosul": None, "profil": "firma.unvan", "dokumanlar": [], "maddeler": [], "onem": "temel", **ozel}


def _nolar(sorular: list[dict]) -> list[str]:
    return [s["no"] for s in sorular]


def test_gecerli_soru_hata_vermez():
    assert sb.dogrula([_soru(1, dokumanlar=["YS-BG-PL-01"], maddeler=["iso-9001:8.3.1"]),
                       _soru(2, tur="secenek", secenekler=["Evet", "Hayır"], yerine="S-001",
                             kosul={"soru": "S-001", "deger": ["Evet"]})]) == []


def test_yinelenen_numara():
    hatalar = sb.dogrula([_soru(1), _soru(1)])
    assert len(hatalar) == 1 and "iki kez" in hatalar[0]


@pytest.mark.parametrize("ozel, beklenen", [
    ({"no": "S-1"}, "S-001 biçiminde"),
    ({"alan": "muhasebe"}, "alan"),
    ({"tur": "liste"}, "tur"),
    ({"onem": "acil"}, "onem"),
    ({"asama": "son"}, "asama"),
    ({"std": ["iso-1"]}, "iso-1"),
    ({"std": []}, "std"),
    ({"soru": " "}, "soru boş"),
    ({"neden": ""}, "neden boş"),
    ({"tur": "secenek"}, "seçenek"),
    ({"tur": "tablo"}, "sütun"),
    ({"kosul": {"soru": "S-099", "deger": ["Evet"]}}, "S-099"),
    ({"kosul": {"soru": "S-001"}}, "kosul"),
    ({"yerine": "S-099"}, "S-099"),
    ({"yerine": "S-001"}, "kendisi"),
    ({"dokumanlar": ["YS-XX-99"]}, "YS-XX-99"),
    ({"maddeler": ["iso-9001:99.9"]}, "iso-9001:99.9"),
    ({"maddeler": ["9001 8.1"]}, "9001 8.1"),
    ({"profil": "musteri.unvan"}, "musteri"),
    ({"fazla": 1}, "fazla"),
    ({"onem": "dokuman"}, "dokumanlar boş"),
])
def test_hatali_soru(ozel, beklenen):
    hatalar = sb.dogrula([{**_soru(), **ozel}])
    assert len(hatalar) == 1 and beklenen in hatalar[0], hatalar


def test_eksik_alan_ve_bozuk_girdi_cokmez():
    eksik = _soru(1)
    del eksik["onem"]
    assert any("onem" in h for h in sb.dogrula([eksik]))
    assert sb.dogrula("liste değil")
    assert sb.dogrula([None])
    assert sb.dogrula([_soru(1, std="*", kosul="S-001", dokumanlar="x", maddeler=None, profil=3, alan=["ik"])])


@pytest.mark.parametrize("std", ["iso-9001", "iso-27001", "iso-45001"])
def test_ortak_soru_her_standartta_gelir(std):
    assert _nolar(sb.sec([_soru(1), _soru(2, std=["iso-14001"])], [std], "baslangic")) == ["S-001"]


def test_ortak_soru_uc_standartta_bir_kez_gelir():
    sorular = [_soru(1), _soru(2, std=["iso-27001", "iso-9001"]), _soru(3, asama="birim")]
    assert _nolar(sb.sec(sorular, ["iso-9001", "iso-27001", "iso-45001"], "baslangic")) == ["S-001", "S-002"]


@pytest.mark.parametrize("cevaplar, gelir", [
    (None, False),
    ({}, False),
    ({"S-001": {"durum": "cevap", "deger": "Hayır"}}, False),
    ({"S-001": {"durum": "bilmiyor", "deger": "Evet"}}, False),
    ({"S-001": {"durum": "cevap", "deger": "Evet"}}, True),
])
def test_kosul(cevaplar, gelir):
    sorular = [_soru(1), _soru(2, kosul={"soru": "S-001", "deger": ["Evet"]})]
    assert ("S-002" in _nolar(sb.sec(sorular, ["iso-9001"], "baslangic", cevaplar))) is gelir


@pytest.mark.parametrize("cevaplar, gelir", [
    (None, True),
    ({"S-001": {"durum": "bilmiyor", "deger": ""}}, True),
    ({"S-001": {"durum": "yok", "deger": ""}}, False),
    ({"S-001": {"durum": "cevap", "deger": "Hayır"}}, False),
    ({"S-001": {"durum": "cevap", "deger": "Evet"}}, True),
])
def test_form_kosullu_soruyu_cevapsizken_tutar(cevaplar, gelir):
    evet = {"soru": "S-001", "deger": ["Evet"]}
    sorular = [_soru(1), _soru(2, kosul=evet), _soru(3, kosul={"soru": "S-002", "deger": ["Evet"]})]
    nolar = _nolar(sb.form_sorulari(sorular, ["iso-9001"], "baslangic", cevaplar))
    assert ("S-002" in nolar) is gelir
    assert nolar == sorted(nolar)
    if not gelir:
        assert nolar == ["S-001"]


def test_form_baska_asamadaki_veya_standarttaki_kosulu_tutmaz():
    evet = {"soru": "S-001", "deger": ["Evet"]}
    assert sb.form_sorulari([_soru(1), _soru(2, asama="birim", kosul=evet)], ["iso-9001"], "birim") == []
    assert sb.form_sorulari([_soru(1, std=["iso-14001"]), _soru(2, kosul=evet)], ["iso-9001"], "baslangic") == []


def test_banka_gecerli_ve_ortak():
    sorular = sb.yukle()
    assert sb.dogrula(sorular) == []
    assert 0 < sum(s["std"] == ["*"] for s in sorular) <= 18


def test_banka_duzeltme_1():
    sorular = sb.yukle()
    banka = {s["no"]: s for s in sorular}
    nolar = _nolar(sorular)
    assert nolar[nolar.index("S-002") + 1] == "S-017" and nolar[nolar.index("S-005") + 1] == "S-018"
    assert (banka["S-017"]["profil"], banka["S-017"]["onem"]) == ("firma.nace", "temel")
    assert (banka["S-018"]["tur"], banka["S-018"]["onem"], banka["S-018"]["profil"]) == ("sayi", "yararli", "")
    assert {banka[n]["onem"] for n in ("S-007", "S-008")} == {"temel"}
    assert {banka[n]["onem"] for n in ("S-012", "S-013", "S-015", "S-016")} == {"yararli"}
    assert "Yoksa" not in banka["S-013"]["soru"]
    assert banka["S-015"]["sutunlar"] == ["Program veya sistem", "Ne için kullanılıyor", "Kim yönetiyor (unvan)"]
    assert banka["S-016"]["sutunlar"] == ["Dış firmanın yaptığı iş", "Firma adı", "Sözleşme var mı"]
    assert {banka[n]["tur"] for n in ("S-015", "S-016")} == {"tablo"}
    assert not any("iriminiz" in banka[n]["soru"] for n in ("S-015", "S-016"))
    assert "S-007" in _nolar(sb.form_sorulari(sorular, ["iso-9001"], "baslangic"))


def test_banka_temel_sorular():
    sorular = sb.yukle()
    sema = next(s for s in sorular if s["tur"] == "dosya" and "organizasyon şema" in s["soru"].lower())
    birim = next(s for s in sorular if s["sutunlar"][:1] == ["Birim"])
    assert (sema["onem"], sema["yerine"], birim["yerine"]) == ("temel", birim["no"], sema["no"])
    assert birim["sutunlar"] == ["Birim", "Bağlı olduğu birim", "Yönetici unvanı", "Kişi sayısı", "Lokasyon",
                                 "Bu birim hangi işleri yapar"]
    assert ["Sıra", "Ne yapılır", "Hangi birim", "Hangi unvan"] in [s["sutunlar"] for s in sorular]


def test_banka_profil_yollari_ornek_profilde_var():
    ornek = json.loads((ORTAK_SCRIPTS / "proje_profili.ornek.json").read_text(encoding="utf-8"))
    yollar = [s["profil"] for s in sb.yukle() if s["profil"]]
    assert "firma.unvan" in yollar
    for yol in yollar:
        deger = ornek
        for parca in yol.split("."):
            assert parca in deger, yol
            deger = deger[parca]
