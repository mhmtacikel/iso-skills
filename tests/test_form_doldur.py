#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""form_doldur.py komut satiri: basliklar ve doldur."""
from __future__ import annotations

import datetime
import json
from pathlib import Path

import pytest
from openpyxl import load_workbook

import form_doldur
from ys_xlsx import YSKayit


@pytest.fixture
def form(tmp_path: Path) -> Path:
    k = YSKayit(kurulus="Deneme A.Ş.", ad="Deneme Listesi", kod="YS-FR-09", tarih="2026-12-28")
    k.bilgi_sayfasi(aciklama="Deneme")
    k.sayfa("Kayıtlar", ["No", "Ad", "Tarih", "Durum", "Puan", "Toplam"], [["K-01", "ÖRNEK — Satır", "", "", "", ""]],
            listeler={"Durum": ["Açık", "Kapalı"]}, formuller={"Toplam": "=[Puan]{r}*2"}, bos_satir=2)
    k.sayfa("Program", ["Madde", "Ocak"], [["4.1", ""], ["4.2", ""]])
    yol = tmp_path / "form.xlsx"
    k.kaydet(str(yol))
    return yol


def _doldur(form: Path, veri, *ek: str) -> int:
    v = form.with_suffix(".json")
    v.write_text(json.dumps(veri, ensure_ascii=False), encoding="utf-8")
    return form_doldur.main(["doldur", str(form), "--veri", str(v), *ek])


def test_basliklar_secenek_ve_formulu_soyler(form, capsys):
    assert form_doldur.main(["basliklar", str(form)]) == 0
    out = capsys.readouterr().out
    assert "Kayıtlar" in out and "Durum [Açık | Kapalı]" in out and "Toplam (formül, yazılmaz)" in out
    assert "Program" in out and "4.1" in out          # hazir satirlarin anahtari gorunur
    assert "Bilgi" not in out


def test_doldur_satir_yazar_bicim_ve_formul_kalir(form, capsys):
    satirlar = [{"No": f"K-{i}", "Ad": "x", "Tarih": "2026-12-28", "Durum": "Açık", "Puan": i} for i in range(1, 6)]
    assert _doldur(form, {"Kayıtlar": satirlar}, "--ornekleri-sil") == 0
    ws = load_workbook(form)["Kayıtlar"]
    assert [ws.cell(r, 1).value for r in range(5, 10)] == ["K-1", "K-2", "K-3", "K-4", "K-5"]
    assert ws["C5"].value == datetime.datetime(2026, 12, 28) and ws["C9"].number_format == "DD.MM.YYYY"
    assert ws["F9"].value == "=E9*2"                   # hazir satirlar bitince formul tasinir
    assert "5 satır" in capsys.readouterr().out


def test_doldur_hazir_satiri_gunceller(form):
    assert _doldur(form, {"Program": [{"Madde": "4.2", "Ocak": "X"}, {"Madde": "9.9", "Ocak": "Y"}]}, "--anahtar", "Madde") == 0
    ws = load_workbook(form)["Program"]
    assert [(ws.cell(r, 1).value, ws.cell(r, 2).value) for r in (5, 6, 7)] == [("4.1", None), ("4.2", "X"), ("9.9", "Y")]


@pytest.mark.parametrize("veri, beklenen", [
    ({"Kayıtlar": [{"No": "1", "Yok": "x"}]}, "'Yok' başlığı yok"),
    ({"Kayıtlar": [{"No": "1", "Durum": "Beklemede"}]}, "Açık | Kapalı"),
    ({"Kayıtlar": [{"No": "1", "Toplam": 3}]}, "formül"),
    ({"Olmayan": [{"No": "1"}]}, "sayfası yok"),
    ({"Kayıtlar": [{"No": ["a"]}]}, "metin, sayı"),
    ({"Kayıtlar": {"No": "1"}}, "liste"),
    ({}, "boş"),
])
def test_doldur_yazilamayan_deger_varsa_kaydetmez(form, capsys, veri, beklenen):
    once = form.read_bytes()
    assert _doldur(form, veri) == 2
    assert beklenen in capsys.readouterr().err
    assert form.read_bytes() == once


def test_doldur_dosya_yoksa_kullanim_hatasi(tmp_path, capsys):
    assert form_doldur.main(["basliklar", str(tmp_path / "yok.xlsx")]) == 1
    assert "HATA" in capsys.readouterr().err
