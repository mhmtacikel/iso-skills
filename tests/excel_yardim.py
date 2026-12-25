#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Formul sonucunu gercek Excel'de okur (yalniz Windows + kurulu Excel; yoksa test atlanir)."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest


def _excel_var() -> bool:
    if sys.platform != "win32":
        return False
    import winreg
    try:
        winreg.CloseKey(winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, r"Excel.Application\CLSID"))
    except OSError:
        return False
    return True


excel_gerekli = pytest.mark.skipif(not _excel_var(), reason="Excel kurulu değil")


def hesapla(dosya: Path, sayfa: str, satirlar: list[dict[str, object]],
            hucreler: dict[str, dict[str, object]] | None = None) -> list[dict[str, str]]:
    """Satirlari baslik adiyla 5. satirdan yazar, hesaplar, butun sutunlari metin olarak dondurur.

    hucreler: {sayfa: {adres: deger}} once yazilir. Dosyanin gecici kopyasi kullanilir.
    """
    with tempfile.TemporaryDirectory() as g:
        klasor = Path(g)
        kopya = klasor / "deneme.xlsx"
        shutil.copyfile(dosya, kopya)
        istek, yanit = klasor / "istek.json", klasor / "yanit.json"
        istek.write_text(json.dumps({
            "dosya": str(kopya), "sayfa": sayfa, "satirlar": satirlar,
            "hucreler": [{"sayfa": s, "adres": a, "deger": d}
                         for s, h in (hucreler or {}).items() for a, d in h.items()]},
            ensure_ascii=False), encoding="utf-8")
        r = subprocess.run(
            ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
             str(Path(__file__).with_name("excel_hesapla.ps1")), "-Istek", str(istek), "-Yanit", str(yanit)],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
        assert yanit.is_file(), r.stderr[-2000:] or r.stdout[-2000:]
        return json.loads(yanit.read_text(encoding="utf-8"))
