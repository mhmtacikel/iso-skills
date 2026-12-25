#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ys_gorsel.py — Firmaya ozel gorsel: surec haritasi, petek ve gorsel tarifi.

Katman 1: sekiller firmanin sureclerinden ve paletinden cizilir, PowerPoint'te
duzenlenebilir. Cizimi `slayt.kutu(...)` yapar (ys_pptx.Slayt); bu dosya sunum
kutuphanesini tanimaz. Ayni girdi ayni sekilleri verir.

Katman 2 (istege bagli): gorsel_tarifi() bir gorsel uretme aracina verilecek metni
yazar. Tarifte firma, musteri ve kisi adi bulunmaz; uretilen gorsel danisman
onaylamadan sunuma girmez (kurumsal_kimlik.sunum_gorseli.onay_tarihi).
"""
from __future__ import annotations

from typing import Any

import hafiza

SATIR_BASINA, SAYFA_BASINA_SATIR = 5, 3
_GRUP_ETIKETI = {"Yönetim süreci": "Yönetim", "Ana süreç": "Müşteriye değer", "Destek süreci": "Destek"}
_PETEK_YERLERI = ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (1, 2))


def harita_sayfalari(surecler: list[dict[str, Any]]) -> list[list[dict[str, Any]]]:
    """Surecleri sayfalara boler: satirda en cok 5 surec, sayfada en cok 3 satir."""
    satirlar = []
    for tur in hafiza.SUREC_TURLERI:
        grup = [s for s in surecler if s["tur"] == tur]
        satirlar += [grup[i:i + SATIR_BASINA] for i in range(0, len(grup), SATIR_BASINA)]
    return [[s for satir in satirlar[i:i + SAYFA_BASINA_SATIR] for s in satir]
            for i in range(0, len(satirlar), SAYFA_BASINA_SATIR)]


def surec_haritasi(slayt: Any, surecler: list[dict[str, Any]], palet: dict[str, str],
                   hedefler: dict[str, Any]) -> None:
    """Bir sayfalik surec haritasi. hedefler: {surec no: tiklaninca gidilecek slayt}."""
    satirlar = []
    for tur in hafiza.SUREC_TURLERI:
        grup = [s for s in surecler if s["tur"] == tur]
        satirlar += [(tur, grup[i:i + SATIR_BASINA]) for i in range(0, len(grup), SATIR_BASINA)]
    for i, (tur, grup) in enumerate(satirlar):
        y, ana = 3.2 + i * 4.75, tur == "Ana süreç"
        slayt.kutu(1.4, y + .95, 3.6, 1.9, slayt.c(_GRUP_ETIKETI[tur]), palet["zemin"], palet["ana"], 16, True, orta=True)
        x0 = 5.9 + (SATIR_BASINA - len(grup)) * 2.65
        for j, s in enumerate(grup):
            x = x0 + j * 5.3
            slayt.kutu(x, y, 4.6, 4.0, [s["no"], s["ad"]], palet["ana"] if ana else "FFFFFF",
                       "FFFFFF" if ana else palet["ana"], 14, True, tip="altigen", orta=True,
                       cizgi=palet["ana"], hedef=hedefler.get(s["no"]), kisalt=True)
            if ana and j < len(grup) - 1:
                slayt.kutu(x + 4.68, y + 1.75, .55, .5, "", palet["vurgu"], tip="ok")


def petek(slayt: Any, surecler: list[dict[str, Any]], palet: dict[str, str], x: float, y: float) -> None:
    """Kapak ve bolum gorseli: surec adlarindan petek. En cok 7 altigen; fazlasi sayiyla belirtilir."""
    n = len(_PETEK_YERLERI)
    gorunen = surecler if len(surecler) <= n else surecler[:n - 1]
    adlar = [s["ad"] for s in gorunen]
    if len(surecler) > n:
        adlar.append(f"+{len(surecler) - n + 1}")
    renkler = ((palet["ana"], "FFFFFF"), (palet["zemin"], palet["ana"]), (palet["vurgu"], "FFFFFF"))
    for i, ad in enumerate(adlar):
        sutun, satir = _PETEK_YERLERI[i]
        dolgu, yazi = renkler[(sutun + 2 * satir) % 3]
        slayt.kutu(x + sutun * 3.88, y + satir * 3.55 + (0 if sutun == 1 else 1.78), 4.6, 3.4, ad, dolgu, yazi, 13, True,
                   tip="altigen", orta=True, cizgi=palet["cizgi"], kisalt=True)


def gorsel_tarifi(profil: dict[str, Any], surecler: list[dict[str, Any]]) -> str:
    """Kapak gorseli icin tarif (Markdown). Firma adini iceren surec adlari tarife alinmaz."""
    import ys_kimlik
    from ys_xlsx import VARSAYILAN_PALET

    firma = profil.get("firma") or {}
    kucuk = hafiza._tr_lower
    yasak = [kucuk(str(firma.get("kisa_ad") or ""))]
    yasak += [k for k in kucuk(str(firma.get("unvan") or "")).split()[:1]]
    yasak = [y for y in yasak if len(y) > 2]

    def temiz(metin: str) -> bool:
        return bool(metin) and not any(y in kucuk(metin) for y in yasak)

    sektor = str(firma.get("sektor") or "")
    sektor = sektor if temiz(sektor) else "[DOLDURULACAK: sektör]"
    isler = [s["ad"] for s in surecler if s["tur"] == "Ana süreç" and temiz(s["ad"])] or \
            [s["ad"] for s in surecler if temiz(s["ad"])]
    palet = ys_kimlik.profil_paleti(profil) or VARSAYILAN_PALET
    return "\n".join([
        "# Görsel tarifi", "",
        "Kapak ve bölüm ayracı için. Üretilen görsel danışman onaylamadan sunuma girmez.",
        "Göndermeden önce tarifte müşteri, ürün veya kişi adı kalmadığını kontrol edin.", "",
        "```text",
        "One 16:9 illustration for a management system audit presentation cover.",
        f"Industry: {sektor}.",
        f"Show the flow of this work: {', '.join(isler[:6]) or '[DOLDURULACAK: iş türü]'}.",
        f"Style: flat, calm, geometric, hexagon motif. Colors: #{palet['ana']}, #{palet['vurgu']}, "
        f"background #{palet['zemin']}.",
        "Leave the left half quiet for a title.",
        "No text, no letters, no numbers, no logo, no brand, no real or recognizable person, no watermark.",
        "```", "",
        "Onaydan sonra profile yazılır: `kurumsal_kimlik.sunum_gorseli = "
        "{\"yol\": \"00_HAFIZA/kapak.png\", \"onay_tarihi\": \"YYYY-AA-GG\"}`", ""])
