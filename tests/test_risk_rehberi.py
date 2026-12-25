#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ortak risk cercevesi, standarda ozgu risk sorulari ve yontem belgelerinin yeri."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parents[1]
STANDARTLAR = ["9001", "10002", "14001", "20000-1", "22301", "27001", "27701", "42001", "45001"]
YONTEM = {"27001": ("YS-BG-PR-23", ["6.1.2", "6.1.3"]), "42001": ("YS-YZ-PR-17", ["6.1.2", "6.1.3"]),
          "20000-1": ("YS-HY-PR-18", ["6.1"]), "27701": ("YS-KV-PR-22", ["6.1.2", "6.1.3", "5.4.1"])}


def _ref(std: str) -> Path:
    return KOK / "skills" / f"iso-{std}-dokuman-seti" / "references"


@pytest.mark.parametrize("std", YONTEM)
def test_yontem_belgesi_listede_ve_maddede(std: str):
    kod, maddeler = YONTEM[std]
    listeler = sorted(_ref(std).glob("surum-20*.md")) if std == "27701" else [_ref(std) / "dokuman-listesi.md"]
    for liste in listeler:
        metin = liste.read_text(encoding="utf-8")
        assert re.search(rf"^\| {kod} \|.*B→YS-PR-01", metin, re.M), liste
        assert re.search(r"^\| YS-PR-01 \|", metin, re.M), liste
    veri = json.loads((KOK / "_ortak/scripts/maddeler.json").read_text(encoding="utf-8"))[f"iso-{std}"]["surumler"]
    bulunan = 0
    for surum in veri.values():
        for m in surum:
            if m["no"] in maddeler:
                assert kod in m["dokuman"] and "YS-PR-01" in m["dokuman"], m["no"]
                bulunan += 1
    assert bulunan == len(maddeler)


@pytest.mark.parametrize("std", STANDARTLAR)
def test_risk_sorulari_tam_ve_hazir_risk_icermez(std: str):
    metin = (_ref(std) / "risk-sorulari.md").read_text(encoding="utf-8")
    satirlar = [[h.strip() for h in s.strip("|").split("|")] for s in metin.splitlines() if re.match(r"\| \d+ \|", s)]
    assert len(satirlar) >= 10
    for no, soru, yer, madde in satirlar:
        assert soru.endswith("?") and yer and re.search(r"\d", madde), no
    assert [int(s[0]) for s in satirlar] == list(range(1, len(satirlar) + 1))
    assert not re.search(r"\bR-[A-ZİŞÇ]|Olasılık\s*[:=]\s*\d|Etki\s*[:=]\s*\d", metin)
    assert "## Sektör araştırması" in metin


def test_cerceve_bes_adim_ve_seviyeler():
    metin = (KOK / "_ortak/references/risk-cercevesi.md").read_text(encoding="utf-8")
    for adim in ("Firma verisi", "Standarda özgü sorular", "Sektör araştırması", "Süreç sahibi teyidi", "Kapsama kontrolü"):
        assert adim in metin, adim
    for sozcuk in ("Düşük", "Orta", "Yüksek", "EKSİK", "Üst yönetim", "R-BG-001", "İlgili Risk No"):
        assert sozcuk in metin, sozcuk
