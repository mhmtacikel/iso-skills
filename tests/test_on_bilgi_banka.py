#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Butun soru bankasiyla duman testi: dokuz standartli projede form, okuma ve isleme (kurgusal firma)."""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from openpyxl import load_workbook

import hafiza
import on_bilgi as ob
import soru_bankasi

STANDARTLAR = list(hafiza.STANDART_KISALTMA.values())
BIRIMLER = [
    {"birim": "Genel Müdürlük", "bagli": "", "yonetici_rol": "Genel Müdür", "kisi": 3},
    {"birim": "Operasyon", "bagli": "Genel Müdürlük", "yonetici_rol": "Operasyon Müdürü", "kisi": 20},
]


@pytest.fixture
def proje(tmp_path: Path) -> Path:
    hafiza.profil_olustur(tmp_path, "Ardıç Metal Sanayi A.Ş.", STANDARTLAR)
    ob.arastirma_sonucsuz(tmp_path, "deneme")
    return tmp_path


def anahtarlar(yol: Path) -> set[str]:
    wb = load_workbook(yol)
    return {str(ws.cell(r, 1).value) for ws in wb.worksheets for r in range(1, ws.max_row + 1)}


def test_dokuz_standartta_baslangic_ve_birim_formu(proje):
    sorular = soru_bankasi.yukle()
    bas = anahtarlar(ob.form_uret(proje, "baslangic"))
    assert {s["no"] for s in sorular if s["asama"] == "baslangic"} <= bas

    ob.birimleri_yaz(proje, BIRIMLER)
    ob.surec_ekle(proje, "Satın alma", "Operasyon", "Operasyon Müdürü")
    ob.surec_onayla(proje)
    for s in sorular:                       # en cok kosullu soruyu acan secenek
        bagli = [k["kosul"]["deger"] for k in sorular if k["kosul"] and k["kosul"]["soru"] == s["no"]]
        if bagli:
            ob.cevapla(proje, s["no"], max(s["secenekler"], key=lambda x: sum(x in d for d in bagli)))
    birim = anahtarlar(ob.form_uret(proje, "birim"))
    assert {s["no"] for s in sorular if s["asama"] == "birim"} <= birim


def test_profil_secenekleri_profile_gecerli_islenir(proje):
    yol = proje / "00_HAFIZA" / "proje_profili.json"
    secenekli = [s for s in soru_bankasi.yukle() if s["profil"] and s["secenekler"]]
    assert secenekli
    for s in secenekli:
        ust, son = s["profil"].split(".")
        evet_hayir = s["secenekler"] == ["Evet", "Hayır"]
        for secenek in s["secenekler"]:
            profil = json.loads(yol.read_text(encoding="utf-8"))
            profil[ust].pop(son, None)                  # isle dolu alani degistirmez
            yol.write_text(json.dumps(profil, ensure_ascii=False), encoding="utf-8")
            ob.cevapla(proje, s["no"], secenek)
            ob.isle(proje, uygula=True)
            profil = hafiza.profil_oku(yol)
            assert hafiza.profil_dogrula(profil) == [], (s["no"], secenek)
            beklenen = secenek == "Evet" if evet_hayir else secenek
            assert profil[ust][son] == beklenen, (s["no"], secenek)
