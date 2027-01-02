#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Eski sistem ön eklerinden YS-[KIS] biçimine geçiş."""
from __future__ import annotations

from pathlib import Path

import pytest

import hafiza
from araclar import kod_gecir
from conftest import KOK


@pytest.mark.parametrize(("eski", "yeni"), [
    ("BGYS-PR-09", "YS-BG-PR-09"),
    ("Bkz. BGYS-PL-01..03.", "Bkz. YS-BG-PL-01..03."),
    ("İSYS-FR-06 İş Etki.xlsx", "YS-İS-FR-06 İş Etki.xlsx"),
    ("ÇYS-LS-01, İSGYS-TL-201-01", "YS-ÇY-LS-01, YS-İG-TL-201-01"),
    ("`KYS-PR-*` ve MMYS-XX-NN", "`YS-KY-PR-*` ve YS-MM-XX-NN"),
    ("**`YZYS-`** ön eki", "**`YS-YZ-`** ön eki"),
    ("BGYS-TL-xx, HYYS-LS-08, KVYS-FR-05", "YS-BG-TL-xx, YS-HY-LS-08, YS-KV-FR-05"),
])
def test_onek_gecer_ve_ikinci_gecis_degistirmez(eski, yeni):
    metin, sayi = kod_gecir.onek_gecir(eski)
    assert metin == yeni and sayi >= 1
    assert kod_gecir.onek_gecir(yeni) == (yeni, 0)


@pytest.mark.parametrize("metin", [
    "BGYS kapsamı", "BGYS'nin çıktısı", "BGYS-ISO uyumu", "YS-PR-01", "CEV-FR-01", "X-BGYS-PR-01",
])
def test_kod_olmayan_metin_degismez(metin):
    assert kod_gecir.onek_gecir(metin) == (metin, 0)


def test_dosyaya_uygulama_kuru_ve_satir_sonu(tmp_path: Path):
    f = tmp_path / "a.md"
    f.write_bytes("BGYS-PR-01\r\nKYS-PR-02\n".encode("utf-8"))
    assert kod_gecir.main(["--onek", str(tmp_path), "--kuru"]) == 0
    assert b"BGYS-PR-01" in f.read_bytes()
    assert kod_gecir.main(["--onek", str(tmp_path)]) == 0
    assert f.read_bytes() == "YS-BG-PR-01\r\nYS-KY-PR-02\n".encode("utf-8")
    assert kod_gecir.main(["--onek", str(tmp_path / "yok")]) == 1


def test_onek_tablosu_hafiza_ile_ayni():
    # Paketle gelen standardin eski bicimli (BGYS-...) kodu hic olmadi; gecis tablosunda yeri yoktur.
    paketli = {p["kisaltma"] for p in hafiza.standart_paketi.paketler()}
    assert kod_gecir.ONEK_ESLEME == {
        sistem: f"YS-{kis}" for kis, sistem in hafiza.KISALTMA_SISTEMI.items() if kis not in paketli
    }


def test_depoda_eski_kod_kalmadi():
    kalan = []
    for kok in ("skills", "_ortak"):
        for yol in kod_gecir.metin_dosyalari(str(KOK / kok)):
            sayi = kod_gecir.onek_gecir(Path(yol).read_text(encoding="utf-8"))[1]
            if sayi:
                kalan.append(f"{yol}: {sayi}")
    assert kalan == []
