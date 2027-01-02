#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
karsilastir.py — Birden fazla olc.py ciktisini karsilastirir ve tutarlilik ozeti uretir.

Kullanim:
    python evals/karsilastir.py <olcum1.json> <olcum2.json> ... [--json <ozet.json>]
"""
from __future__ import annotations

import argparse
import json
import sys
from itertools import combinations
from pathlib import Path
from typing import Any

KOK = Path(__file__).resolve().parent.parent
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from evals.olc import TOKEN_TURLERI  # noqa: E402

A4_EN_CM = 21.0
A4_BOY_CM = 29.7
A4_TOLERANS_CM = 0.2


def _a4_mi(boyut: list[float] | tuple[float, float]) -> bool:
    if len(boyut) != 2:
        return False
    kucuk, buyuk = sorted((float(boyut[0]), float(boyut[1])))
    return (
        abs(kucuk - A4_EN_CM) <= A4_TOLERANS_CM
        and abs(buyuk - A4_BOY_CM) <= A4_TOLERANS_CM
    )


def _jaccard(a: set[str], b: set[str]) -> float:
    birlesim = a | b
    if not birlesim:
        return 1.0
    return len(a & b) / len(birlesim)


def _token_ozeti(olcumler: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Tamamlanan ve olculen kosumlarda her token turunun ortalamasi ve araligi."""
    olculen = [o["token"] for o in olcumler if o.get("token") and o.get("tamamlandi") is not False]
    if not olculen:
        return None
    ozet: dict[str, Any] = {"kosum": len(olculen)}
    for tur in (*TOKEN_TURLERI, "cagri"):
        d = [int(t.get(tur, 0)) for t in olculen]
        ozet[tur] = {"ortalama": round(sum(d) / len(d)), "en_az": min(d), "en_cok": max(d)}
    return ozet


def karsilastir(olcumler: list[dict[str, Any]]) -> dict[str, Any]:
    """Olcum listesi uzerinden kararlik ve kalite ozetini hesaplar."""
    if not olcumler:
        return {
            "kod_jaccard_min": 0.0,
            "baslik_ayni_orani": 0.0,
            "sayfa_a4_orani": 0.0,
            "bloker_max": 0,
            "uretim_orani": 0.0,
            "tamamlanmayan": 0,
            "token": None,
        }

    # 1. Kod kumesi minimum ciftler-arasi Jaccard benzerligi
    kod_kumeleri = [set(o.get("kodlar") or []) for o in olcumler]
    if len(kod_kumeleri) == 1:
        kod_jaccard_min = 1.0
    else:
        kod_jaccard_min = round(
            min(_jaccard(a, b) for a, b in combinations(kod_kumeleri, 2)),
            4,
        )

    # 2. Ortak dokuman kodlarinda H1 baslik aynilik orani
    baslik_sozlukleri = [o.get("basliklar") or {} for o in olcumler]
    ortak_kodlar = set(baslik_sozlukleri[0].keys())
    for d in baslik_sozlukleri[1:]:
        ortak_kodlar &= set(d.keys())
    if not ortak_kodlar:
        baslik_ayni_orani = 0.0
    else:
        ayni = sum(
            1
            for kod in ortak_kodlar
            if len({tuple(d[kod]) for d in baslik_sozlukleri}) == 1
        )
        baslik_ayni_orani = round(ayni / len(ortak_kodlar), 4)

    # 3. A4 sayfa boyutu orani
    sayfa_toplam = 0
    sayfa_a4 = 0
    for o in olcumler:
        for boyut in (o.get("sayfa") or {}).values():
            sayfa_toplam += 1
            if _a4_mi(boyut):
                sayfa_a4 += 1
    sayfa_a4_orani = round(sayfa_a4 / sayfa_toplam, 4) if sayfa_toplam else 0.0

    # 4. Maksimum bloker sayisi (-1 = tarama olculemedi veya yarim kosum; herhangi biri ise -1)
    tamamlanmayan = sum(1 for o in olcumler if o.get("tamamlandi") is False)
    bloker_degerleri = [int(o.get("bloker", 0)) for o in olcumler]
    if tamamlanmayan > 0 or any(b < 0 for b in bloker_degerleri):
        bloker_max = -1
    else:
        bloker_max = max(bloker_degerleri)

    # 5. Uretim yapilma orani
    uretim_sayisi = sum(1 for o in olcumler if bool(o.get("uretim_yapildi", False)))
    uretim_orani = round(uretim_sayisi / len(olcumler), 4)

    return {
        "kod_jaccard_min": kod_jaccard_min,
        "baslik_ayni_orani": baslik_ayni_orani,
        "sayfa_a4_orani": sayfa_a4_orani,
        "bloker_max": bloker_max,
        "uretim_orani": uretim_orani,
        "tamamlanmayan": tamamlanmayan,
        "token": _token_ozeti(olcumler),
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

    ap = argparse.ArgumentParser(description="Birden fazla olcum JSON dosyasini karsilastirir.")
    ap.add_argument("olcumler", nargs="+", help="olc.py tarafindan uretilen JSON dosyalari")
    ap.add_argument("--json", dest="json_cikti", help="Ozet JSON cikti dosyasi")
    args = ap.parse_args(argv)

    yuklenenler: list[dict[str, Any]] = []
    for yol_str in args.olcumler:
        yol = Path(yol_str)
        if not yol.exists() or not yol.is_file():
            print(f"HATA: Olcum dosyasi bulunamadi: {yol}", file=sys.stderr)
            return 1
        try:
            veri = json.loads(yol.read_text(encoding="utf-8"))
        except Exception as exc:
            print(f"HATA: Gecersiz JSON ({yol}): {exc}", file=sys.stderr)
            return 1
        if not isinstance(veri, dict):
            print(f"HATA: Olcum dosyasi JSON nesnesi olmali: {yol}", file=sys.stderr)
            return 1
        yuklenenler.append(veri)

    ozet = karsilastir(yuklenenler)
    metin = json.dumps(ozet, ensure_ascii=False, indent=2)
    if args.json_cikti:
        hedef = Path(args.json_cikti)
        hedef.parent.mkdir(parents=True, exist_ok=True)
        hedef.write_text(metin + "\n", encoding="utf-8")
    else:
        print(metin)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
