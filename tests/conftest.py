#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test fiksturleri ve ortak yol kurulumu."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parent.parent
ORTAK_SCRIPTS = KOK / "_ortak" / "scripts"

for yol in (str(KOK), str(ORTAK_SCRIPTS)):
    if yol not in sys.path:
        sys.path.insert(0, yol)

from ys_docx import Kimlik, standart_belge


@pytest.fixture
def ornek_set(tmp_path: Path) -> str:
    """Mevcut ys_docx.standart_belge ile iki ornek .docx uretir."""
    k1 = Kimlik(
        kurulus="KuzeyBulut Yazılım Teknolojileri A.Ş.",
        ad="Bilgi Güvenliği Politikası",
        kod="BGYS-PL-01",
        sistem="BGYS",
        standart="ISO/IEC 27001:2022",
        revizyon="00",
        tarih="2026-12-05",
        hazirlayan="Bilgi Güvenliği Sorumlusu",
        kontrol_eden="Teknoloji Direktörü",
        onaylayan="Genel Müdür",
    )
    d1 = standart_belge(
        k1,
        [
            ("h1", "1. Amaç"),
            ("p", "Bu politika kuruluşun bilgi varlıklarını korumaya yönelik ilkeleri belirler."),
            ("h1", "2. Kapsam"),
            ("p", "İstanbul Ataşehir ofisindeki tüm çalışanlar ve bilgi sistemleri kapsam içindedir."),
            ("h1", "3. Sorumluluklar"),
            ("p", "Genel Müdür politikayı yılda en az bir kez gözden geçirir."),
        ],
    )
    d1.kaydet(str(tmp_path / k1.dosya_adi()))

    k2 = Kimlik(
        kurulus="KuzeyBulut Yazılım Teknolojileri A.Ş.",
        ad="Doküman Kontrol",
        kod="BGYS-PR-01",
        sistem="BGYS",
        standart="ISO/IEC 27001:2022",
        revizyon="00",
        tarih="2026-12-05",
        hazirlayan="Bilgi Güvenliği Sorumlusu",
        kontrol_eden="Teknoloji Direktörü",
        onaylayan="Genel Müdür",
    )
    d2 = standart_belge(
        k2,
        [
            ("h1", "1. Amaç"),
            ("p", "Bu prosedür kontrollü dokümanların hazırlanması, onayı ve yayın kurallarını belirler."),
            ("h1", "2. Kapsam"),
            ("p", "BGYS-PL-01 dahil tüm kontrollü yönetim sistemi dokümanları bu prosedüre tabidir."),
        ],
    )
    d2.kaydet(str(tmp_path / k2.dosya_adi()))

    return str(tmp_path)
