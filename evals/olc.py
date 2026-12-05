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


def _kategori_say(bolum: Any) -> int:
    if not isinstance(bolum, dict):
        return 0
    return sum(len(satirlar) for satirlar in bolum.values() if isinstance(satirlar, list))


def _json_bulgu_say(veri: dict[str, Any]) -> tuple[int, int]:
    """tutarlilik_tarama.py v3 JSON ciktisindan (bloker, uyari) sayilarini okur."""
    return _kategori_say(veri.get("bloker")), _kategori_say(veri.get("uyari"))


def _stderr_ozeti(stderr: str | None, cikis_kodu: int | None = None) -> str:
    """Alt surec stderr'ini tek satirlik kisa bir ozete indirger."""
    ozet = re.sub(r"\s+", " ", stderr or "").strip()
    if len(ozet) > 300:
        ozet = ozet[:300] + "..."
    if cikis_kodu is not None:
        on_ek = f"cikis kodu {cikis_kodu}"
        return f"{on_ek}: {ozet}" if ozet else on_ek
    return ozet


def _tarama_calistir(kok: Path) -> tuple[int, int, str | None]:
    """_ortak/scripts/tutarlilik_tarama.py alt surecini calistirir.

    Doner: (bloker, uyari, hata). Tarama calismazsa / cikis kodu 0 ya da 2 degilse /
    JSON okunamazsa bloker -1 ("olculemedi") ve hata ozeti doner; bozuk tarama
    asla "temiz" sayilmaz.
    """
    if not TARAMA_BETIGI.exists():
        return -1, 0, f"tarama betigi bulunamadi: {TARAMA_BETIGI}"

    env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}

    with tempfile.TemporaryDirectory(prefix="iso_olc_") as gecici:
        json_yol = Path(gecici) / "tarama.json"
        try:
            r = subprocess.run(
                [sys.executable, str(TARAMA_BETIGI), str(kok), "--json", str(json_yol)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                env=env,
            )
        except OSError as exc:
            return -1, 0, f"tarama calistirilamadi: {exc}"
        if r.returncode not in (0, 2):
            return -1, 0, _stderr_ozeti(r.stderr, r.returncode)
        if not json_yol.exists() or json_yol.stat().st_size == 0:
            return -1, 0, _stderr_ozeti(r.stderr) or "tarama JSON ciktisi uretmedi"
        try:
            veri = json.loads(json_yol.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError, OSError) as exc:
            return -1, 0, f"tarama JSON ciktisi okunamadi: {exc}"
        if not isinstance(veri, dict):
            return -1, 0, "tarama JSON ciktisi nesne (dict) degil"
        bloker, uyari = _json_bulgu_say(veri)
        return bloker, uyari, None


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
    tarama_hatasi: str | None = None
    if uretim_yapildi:
        bloker, uyari, tarama_hatasi = _tarama_calistir(kok)
    else:
        bloker, uyari = 0, 0

    sonuc: dict[str, Any] = {
        "dosyalar": dosyalar,
        "kodlar": sorted(kodlar_set),
        "basliklar": dict(sorted(basliklar.items())),
        "sayfa": dict(sorted(sayfa.items())),
        "bloker": bloker,
        "uyari": uyari,
        "uretim_yapildi": uretim_yapildi,
        "okunamayan": okunamayan,
    }
    if tarama_hatasi is not None:
        sonuc["tarama_hatasi"] = tarama_hatasi
    return sonuc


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
