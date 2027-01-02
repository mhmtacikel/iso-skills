#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ys_kimlik.py — Logodan kurumsal palet (ana, vurgu, acik zemin, cizgi).

Kullanim:
    python ys_kimlik.py <logo.png> [--onizleme palet.png]
    python ys_kimlik.py <logo.png> --profil <proje_profili.json> --onayla 2026-12-24

Palet ancak kullanici onizlemeyi gorup onayladiktan sonra profile yazilir;
onaysiz palet uretimde kullanilmaz. Metin olarak kullanilan renklerin beyaz ve
acik zemin uzerindeki kontrasti en az 4,5:1 olana kadar ton koyulastirilir.
Durum renkleri (yesil, sari, kirmizi) palete bagli degildir.

Cikis kodlari: 0 tamam, 1 kullanim hatasi, 2 logo/profil hatasi
"""
from __future__ import annotations

import argparse
import colorsys
import json
import os
import re
import sys
from typing import Any

ASGARI_KONTRAST = 4.5
VARSAYILAN_ANA = "1F4E79"
RENKLER = ("ana", "vurgu", "zemin", "cizgi")
DURUM_RENKLERI = {"Hedefte": "2E7D32", "Uyarı": "F2C94C", "Hedef dışı": "B3261E", "Ölçüm yok": "6B7780"}
_HEX_RE = re.compile(r"[0-9A-Fa-f]{6}")


def _rgb(renk: str) -> tuple[int, int, int]:
    r = renk.lstrip("#")
    return int(r[0:2], 16), int(r[2:4], 16), int(r[4:6], 16)


def _hex(rgb) -> str:
    return "%02X%02X%02X" % tuple(max(0, min(255, round(c))) for c in rgb)


def _isiklilik(renk: str) -> float:
    k = [c / 255 for c in _rgb(renk)]
    k = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in k]
    return 0.2126 * k[0] + 0.7152 * k[1] + 0.0722 * k[2]


def kontrast(a: str, b: str) -> float:
    """WCAG kontrast orani (1–21)."""
    x, y = sorted((_isiklilik(a), _isiklilik(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def _karistir(renk: str, hedef: str, oran: float) -> str:
    return _hex([a * (1 - oran) + b * oran for a, b in zip(_rgb(renk), _rgb(hedef))])


def _koyulastir(renk: str, zemin: str) -> str:
    while min(kontrast(renk, "FFFFFF"), kontrast(renk, zemin)) < ASGARI_KONTRAST:
        renk = _karistir(renk, "000000", 0.05)
    return renk


def _ton_farki(a: str, b: str) -> float:
    ha, hb = (colorsys.rgb_to_hsv(*(c / 255 for c in _rgb(r)))[0] for r in (a, b))
    fark = abs(ha - hb)
    return min(fark, 1 - fark) * 360


def _logo_renkleri(logo_yolu: str) -> list[tuple[int, str]]:
    """Logodaki opak ve beyaz olmayan renkler: (piksel, renk), coktan aza."""
    try:
        from PIL import Image
    except ImportError as exc:
        raise RuntimeError("Logodan renk çıkarmak için Pillow gerekli: pip install Pillow") from exc
    with Image.open(logo_yolu) as im:
        im = im.convert("RGBA")
        im.thumbnail((240, 240), Image.Resampling.NEAREST)
        opak = [(r, g, b) for r, g, b, a in (im.getpixel((x, y)) for y in range(im.height)
                                             for x in range(im.width))
                if a >= 200 and min(r, g, b) < 240]
    if not opak:
        return []
    serit = Image.new("RGB", (len(opak), 1))
    serit.putdata(opak)
    az = serit.quantize(colors=12, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    return sorted(((n, _hex(r)) for n, r in az.getcolors(len(opak))), key=lambda x: (-x[0], x[1]))


def palet_cikar(logo_yolu: str | os.PathLike[str]) -> dict[str, str]:
    """Logodan {ana, vurgu, zemin, cizgi} cikarir. Ayni logo hep ayni paleti verir."""
    renkler = _logo_renkleri(os.fspath(logo_yolu))

    def canli(renk: str) -> bool:
        _, doygunluk, parlaklik = colorsys.rgb_to_hsv(*(c / 255 for c in _rgb(renk)))
        return doygunluk >= 0.2 and parlaklik >= 0.15

    adaylar = [x for x in renkler if canli(x[1])]
    ham = (adaylar or renkler or [(1, VARSAYILAN_ANA)])[0][1]
    zemin = _karistir(ham, "FFFFFF", 0.91)
    ana = _koyulastir(ham, zemin)
    toplam = sum(n for n, _ in adaylar)
    ikinci = next((r for n, r in adaylar if n >= toplam * 0.03 and _ton_farki(r, ham) >= 30), None)
    vurgu = _koyulastir(ikinci, zemin) if ikinci else _karistir(ana, "000000", 0.35)
    if vurgu == ana:   # siyah logo: koyu ton da siyah kalir
        vurgu = _koyulastir("595959", zemin)
    return {"ana": ana, "vurgu": vurgu, "zemin": zemin, "cizgi": _karistir(ham, "FFFFFF", 0.7)}


def palet_hatalari(palet: Any) -> list[str]:
    """Profildeki kurumsal_kimlik.palet nesnesini denetler."""
    if not isinstance(palet, dict):
        return ["kurumsal_kimlik.palet: nesne (dict) veya null olmalı"]
    hatalar = [f"kurumsal_kimlik.palet.{a}: 6 haneli renk kodu olmalı (ör. 0B4F5C)" for a in RENKLER
               if not isinstance(palet.get(a), str) or not _HEX_RE.fullmatch(palet[a])]
    if not hatalar:
        hatalar = [f"kurumsal_kimlik.palet.{a}: beyaz veya zemin üstünde kontrast 4,5:1 altında"
                   for a in ("ana", "vurgu")
                   if min(kontrast(palet[a], "FFFFFF"), kontrast(palet[a], palet["zemin"])) < ASGARI_KONTRAST]
    onay = palet.get("onay_tarihi")
    if onay is not None and not isinstance(onay, str):
        hatalar.append("kurumsal_kimlik.palet.onay_tarihi: metin (str) veya null olmalı")
    return hatalar


def profil_paleti(profil: dict[str, Any] | None) -> dict[str, str] | None:
    """Uretimde kullanilacak palet; onaysizsa veya sablon birebir korunuyorsa None."""
    kk = (profil or {}).get("kurumsal_kimlik")
    palet = kk.get("palet") if isinstance(kk, dict) else None
    if (not isinstance(palet, dict) or not palet.get("onay_tarihi") or palet_hatalari(palet)
            or kk.get("sablon_modu") == "birebir"):
        return None
    return {a: palet[a].upper() for a in RENKLER}


def docx_temasi(palet: dict[str, str] | None) -> dict[str, str]:
    """Paleti ys_docx tema anahtarlarina cevirir; palet yoksa bos (varsayilan tema kalir)."""
    if not palet:
        return {}
    return {"ana_renk": palet["ana"], "vurgu_renk": palet["vurgu"],
            "zemin": palet["zemin"], "acik_gri": palet["cizgi"]}


def onizleme_yaz(palet: dict[str, str], yol: str) -> str:
    """Onay icin renk ornegi: baslik seridi, vurgu ve zemin uzerinde metin."""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (640, 200), "white")
    d = ImageDraw.Draw(im)
    yazi = ImageFont.load_default(18)
    for i, (ad, zemin, metin) in enumerate((("ana", palet["ana"], "FFFFFF"), ("vurgu", palet["vurgu"], "FFFFFF"),
                                            ("zemin", palet["zemin"], palet["ana"]), ("cizgi", palet["cizgi"], "000000"))):
        d.rectangle((i * 160, 0, i * 160 + 159, 199), fill="#" + zemin)
        d.multiline_text((i * 160 + 20, 75), f"{ad}\n{palet[ad]}", font=yazi, fill="#" + metin)
    im.save(yol)
    return yol


class _ArgParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        print(f"HATA: {message}", file=sys.stderr)
        raise SystemExit(1)


def main(argv: list[str] | None = None) -> int:
    import hafiza
    hafiza._utf8_konsol()
    ap = _ArgParser(description="Logodan kurumsal palet çıkarır.")
    ap.add_argument("logo", help="Logo dosyası (PNG/JPG)")
    ap.add_argument("--onizleme", help="Renk örneğinin yazılacağı PNG")
    ap.add_argument("--profil", help="proje_profili.json (--onayla ile)")
    ap.add_argument("--onayla", metavar="TARIH", help="Kullanıcı onay tarihi; paleti profile yazar")
    a = ap.parse_args(argv)
    if bool(a.profil) != bool(a.onayla):
        ap.error("--profil ve --onayla birlikte verilmelidir")
    try:
        palet = palet_cikar(a.logo)
        if a.onizleme:
            onizleme_yaz(palet, a.onizleme)
        if a.onayla:
            p = hafiza.profil_oku(a.profil)
            p.setdefault("kurumsal_kimlik", {})["palet"] = {**palet, "onay_tarihi": a.onayla}
            hafiza.profil_yaz(a.profil, p)
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(palet, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
