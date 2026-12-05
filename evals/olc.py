#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
olc.py — Uretilen ISO dokuman seti klasorunden nicel olcum cikarir.

Kullanim:
    python evals/olc.py <klasor> [--json <cikti.json>]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from docx import Document

KOK = Path(__file__).resolve().parent.parent
TARAMA_BETIGI = KOK / "_ortak" / "scripts" / "tutarlilik_tarama.py"

KOD_RE = re.compile(r"^([A-ZÇĞİÖŞÜ]{2,5}-[A-ZÇĞİÖŞÜ]{2,3}-\d{2}(?:-\d{2})?)(?![0-9A-Za-zÇĞİÖŞÜçğıöşü-])")
BASLIK1_STILLERI = {"Heading 1", "YS Baslik 1", "YS Başlık 1"}
# ys_docx.standart_belge'nin otomatik ekledigi iskelet basliklari
ISKELET_BASLIKLAR = {
    "Revizyon Geçmişi",
    "İçindekiler",
    "Hazırlayan / Kontrol Eden / Onaylayan",
}
ATLANACAK_DIZINLER = {"_to_delete", "__pycache__", ".git", ".claude", ".agents"}
BELGE_UZANTILARI = {".docx", ".xlsx", ".xlsm"}
V2_BULGU_BASLIK_RE = re.compile(r"^###\s+\d+\s+.+?—\s*(\d+)\s*$", re.MULTILINE)


def _sayi(deger: Any) -> int:
    if isinstance(deger, bool):
        return int(deger)
    if isinstance(deger, int):
        return deger
    if isinstance(deger, (list, tuple)):
        return len(deger)
    if isinstance(deger, dict):
        toplam = 0
        for v in deger.values():
            toplam += _sayi(v)
        return toplam
    return 0


def _json_bulgu_say(veri: dict[str, Any]) -> tuple[int, int]:
    """v3 tutarlilik_tarama.py JSON ciktisindan (bloker, uyari) sayilarini okur."""
    if "bloker" in veri or "uyari" in veri:
        return _sayi(veri.get("bloker", 0)), _sayi(veri.get("uyari", 0))
    if "bloker_sayisi" in veri or "uyari_sayisi" in veri:
        return _sayi(veri.get("bloker_sayisi", 0)), _sayi(veri.get("uyari_sayisi", 0))
    ozet = veri.get("ozet")
    if isinstance(ozet, dict) and ("bloker" in ozet or "uyari" in ozet):
        return _sayi(ozet.get("bloker", 0)), _sayi(ozet.get("uyari", 0))
    bulgular = veri.get("bulgular")
    if isinstance(bulgular, list):
        bloker = sum(1 for b in bulgular if isinstance(b, dict) and b.get("seviye") == "bloker")
        uyari = sum(1 for b in bulgular if isinstance(b, dict) and b.get("seviye") == "uyari")
        if bloker or uyari:
            return bloker, uyari
        return len(bulgular), 0
    if isinstance(bulgular, dict):
        return _sayi(bulgular), 0
    return 0, 0


def _v2_bulgu_say(stdout: str, cikis_kodu: int) -> int:
    toplam = sum(int(n) for n in V2_BULGU_BASLIK_RE.findall(stdout or ""))
    if cikis_kodu != 0 and toplam == 0:
        return 1
    return toplam


def _tarama_calistir(kok: Path) -> tuple[int, int]:
    """_ortak/scripts/tutarlilik_tarama.py alt surecini calistirir."""
    if not TARAMA_BETIGI.exists():
        return 0, 0

    env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}

    with tempfile.TemporaryDirectory(prefix="iso_olc_") as gecici:
        json_yol = Path(gecici) / "tarama.json"
        r = subprocess.run(
            [sys.executable, str(TARAMA_BETIGI), str(kok), "--json", str(json_yol)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
        )
        if json_yol.exists() and json_yol.stat().st_size > 0:
            try:
                veri = json.loads(json_yol.read_text(encoding="utf-8"))
                if isinstance(veri, dict):
                    return _json_bulgu_say(veri)
            except json.JSONDecodeError:
                pass

        stdout_temiz = (r.stdout or "").strip()
        if stdout_temiz.startswith("{"):
            try:
                veri = json.loads(stdout_temiz)
                if isinstance(veri, dict):
                    return _json_bulgu_say(veri)
            except json.JSONDecodeError:
                pass

        stderr = r.stderr or ""
        if "unrecognized arguments" in stderr and "--json" not in stderr:
            # v3 --json argumansiz bayrak olarak tanimlandiysa
            r_bayrak = subprocess.run(
                [sys.executable, str(TARAMA_BETIGI), str(kok), "--json"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                env=env,
            )
            try:
                veri = json.loads((r_bayrak.stdout or "").strip())
                if isinstance(veri, dict):
                    return _json_bulgu_say(veri)
            except json.JSONDecodeError:
                pass

        if "unrecognized arguments" in stderr:
            # v2 tarama betigi --json desteklemez; standart calistir
            r_v2 = subprocess.run(
                [sys.executable, str(TARAMA_BETIGI), str(kok)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                env=env,
            )
            return _v2_bulgu_say(r_v2.stdout, r_v2.returncode), 0

        return _v2_bulgu_say(r.stdout, r.returncode), 0


def _docx_incele(yol: Path) -> tuple[list[str], list[float] | None]:
    doc = Document(str(yol))
    basliklar: list[str] = []
    for p in doc.paragraphs:
        stil_adi = p.style.name if p.style is not None else ""
        if stil_adi in BASLIK1_STILLERI:
            metin = p.text.strip()
            if metin and metin not in ISKELET_BASLIKLAR:
                basliklar.append(metin)

    sayfa: list[float] | None = None
    if doc.sections:
        sec = doc.sections[0]
        if sec.page_width is not None and sec.page_height is not None:
            sayfa = [round(sec.page_width.cm, 1), round(sec.page_height.cm, 1)]
    return basliklar, sayfa


def olc(klasor: str | os.PathLike[str]) -> dict[str, Any]:
    """Verilen klasordeki dokuman setini olcer ve ozet sozluk dondurur."""
    kok = Path(klasor)
    if not kok.exists() or not kok.is_dir():
        raise FileNotFoundError(f"Klasor bulunamadi: {kok}")

    dosyalar: list[str] = []
    kodlar_set: set[str] = set()
    basliklar: dict[str, list[str]] = {}
    sayfa: dict[str, list[float]] = {}
    okunamayan: list[str] = []

    for kok_dizin, alt_dizinler, dosya_adlari in os.walk(kok):
        alt_dizinler[:] = sorted(
            d for d in alt_dizinler
            if d not in ATLANACAK_DIZINLER and not d.startswith(".")
        )
        for ad in sorted(dosya_adlari):
            if ad.startswith(("~$", ".")):
                continue
            yol = Path(kok_dizin) / ad
            if yol.suffix.lower() not in BELGE_UZANTILARI:
                continue
            rel = os.path.relpath(yol, kok).replace(os.sep, "/")
            dosyalar.append(rel)

            eslesme = KOD_RE.match(yol.stem)
            kod = eslesme.group(1) if eslesme else None
            if kod:
                kodlar_set.add(kod)

            if yol.suffix.lower() == ".docx":
                try:
                    h1_list, boyut = _docx_incele(yol)
                    if kod:
                        basliklar[kod] = h1_list
                        if boyut is not None:
                            sayfa[kod] = boyut
                except Exception:
                    okunamayan.append(rel)

    dosyalar.sort()
    okunamayan.sort()
    uretim_yapildi = bool(dosyalar)
    bloker, uyari = _tarama_calistir(kok) if uretim_yapildi else (0, 0)

    return {
        "dosyalar": dosyalar,
        "kodlar": sorted(kodlar_set),
        "basliklar": dict(sorted(basliklar.items())),
        "sayfa": dict(sorted(sayfa.items())),
        "bloker": bloker,
        "uyari": uyari,
        "uretim_yapildi": uretim_yapildi,
        "okunamayan": okunamayan,
    }


def _utf8_cikti() -> None:
    for akis in (sys.stdout, sys.stderr):
        if hasattr(akis, "reconfigure"):
            try:
                akis.reconfigure(encoding="utf-8")
            except Exception:
                pass


def main(argv: list[str] | None = None) -> int:
    _utf8_cikti()

    ap = argparse.ArgumentParser(description="ISO dokuman seti klasorunu olcer.")
    ap.add_argument("klasor", help="Olculecek dokuman seti klasoru")
    ap.add_argument("--json", dest="json_cikti", help="Olcum ciktisini yazilacak JSON dosyasi")
    args = ap.parse_args(argv)

    try:
        sonuc = olc(args.klasor)
    except Exception as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 1

    metin = json.dumps(sonuc, ensure_ascii=False, indent=2)
    if args.json_cikti:
        hedef = Path(args.json_cikti)
        hedef.parent.mkdir(parents=True, exist_ok=True)
        hedef.write_text(metin + "\n", encoding="utf-8")
    else:
        print(metin)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
