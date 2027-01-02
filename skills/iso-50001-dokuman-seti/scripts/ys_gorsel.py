#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ys_gorsel.py — Sunumun petekleri ve gorsel tarifi.

Katman 1: petekler madde yapisindan ve paletten cizilir, PowerPoint'te
duzenlenebilir. Cizimi `slayt.kutu(...)` yapar (ys_pptx.Slayt); bu dosya sunum
kutuphanesini tanimaz. Olculer cm'dir; ayni girdi ayni sekilleri verir.

Katman 2 (istege bagli): gorsel_tarifi() bir gorsel uretme aracina verilecek
istemleri yazar. Tarifte firma, musteri ve kisi adi bulunmaz; uretilen gorsel
danisman onaylamadan sunuma girmez (kurumsal_kimlik.sunum_gorselleri.*.onay_tarihi).
"""
from __future__ import annotations

from itertools import permutations
from typing import Any

import hafiza
import standart_paketi
import ys_kimlik
from ys_xlsx import VARSAYILAN_PALET

ORAN = .866                     # duzgun altigen: yukseklik / genislik
_ARALIK = .14                   # petekler arasi bosluk
# merkezin cevresindeki alti yer: (yatay, dikey) adim
HALKA = ((0, -1), (.75, -.5), (.75, .5), (0, 1), (-.75, .5), (-.75, -.5))
_DESEN = ((0, 0), (0, -1), (.75, -.5), (.75, .5), (0, 1), (-.75, .5), (-.75, -.5))


def okunur(dolgu: str, tercih: str) -> str:
    """Dolgu uzerinde okunur yazi rengi: tercih yeterli karsitlikta degilse beyaz veya koyu."""
    if ys_kimlik.kontrast(dolgu, tercih) >= ys_kimlik.ASGARI_KONTRAST:
        return tercih
    return max(("FFFFFF", "000000"), key=lambda r: ys_kimlik.kontrast(dolgu, r))


def altigen(slayt: Any, mx: float, my: float, g: float, metin: Any, dolgu: str, yazi: str, punto: int = 12,
            kalin: bool = True, **ek: Any) -> Any:
    """Merkezi (mx, my), genisligi g olan petek."""
    k = slayt.kutu(mx - g / 2, my - g * ORAN / 2, g, g * ORAN, metin, dolgu, okunur(dolgu, yazi), punto, kalin,
                   tip="altigen", orta=True, kisalt=True, **ek)
    if k is not None:
        k.adjustments[0] = .2887
    return k


def _alt_petek(slayt: Any, mx: float, my: float, g: float, palet: dict[str, str], metin: Any, hedef: str, secili: bool) -> None:
    altigen(slayt, mx, my, g, metin, palet["vurgu"] if secili else palet["zemin"], "FFFFFF" if secili else palet["ana"],
            kalin=secili, cizgi=palet["vurgu"] if secili else palet["cizgi"], hedef=hedef)


def kume(slayt: Any, mx: float, my: float, g: float, palet: dict[str, str], merkez: tuple[Any, str],
         cocuklar: list[tuple[Any, str]], secili: str | None = None) -> None:
    """Ortada bolum, cevresinde alt maddeleri. merkez ve cocuklar: (metin, hedef).

    Altidan fazla alt maddede secili olanin bulundugu altili gosterilir.
    """
    sira = next((i for i, (_, h) in enumerate(cocuklar) if h == secili), 0)
    bas = sira // len(HALKA) * len(HALKA)
    altigen(slayt, mx, my, g, merkez[0], palet["ana"], "FFFFFF", hedef=merkez[1])
    for (metin, hedef), (dx, dy) in zip(cocuklar[bas:bas + len(HALKA)], HALKA):
        _alt_petek(slayt, mx + dx * (g + _ARALIK), my + dy * (g * ORAN + _ARALIK), g, palet, metin, hedef, hedef == secili)


def izgara_boyu(g: float, sutun: int, adet: int) -> float:
    """izgara ile cizilen peteklerin ustten alta kapladigi yer."""
    boy = g * ORAN + _ARALIK
    return max((i // sutun) * boy + (boy / 2 if i % sutun % 2 else 0) for i in range(adet)) + g * ORAN


def izgara(slayt: Any, x: float, y: float, g: float, sutun: int, palet: dict[str, str],
           ogeler: list[tuple[Any, str]]) -> None:
    """Petek izgarasi: komsu sutunlar yarim boy kayar. (x, y) sol ust kosedir."""
    for i, (metin, hedef) in enumerate(ogeler):
        c, r = i % sutun, i // sutun
        boy = g * ORAN + _ARALIK
        _alt_petek(slayt, x + g / 2 + c * (g * .75 + _ARALIK), y + g * ORAN / 2 + r * boy + (boy / 2 if c % 2 else 0), g,
                   palet, metin, hedef, False)


def _desen_renkleri(palet: dict[str, str], sira: int) -> list[str]:
    """Yedi petegin renkleri; bolum sirasina gore 12 ayri dizilis: ucu sirayla, sonra ortasi ayri halka."""
    p = list(permutations((palet["vurgu"], palet["ana"], palet["cizgi"])))[sira % 6]
    return [p[i % 3] for i in range(7)] if sira % 12 < 6 else [p[0]] + [p[1 + i % 2] for i in range(6)]


def desen(slayt: Any, x: float, y: float, g: float, yk: float, palet: dict[str, str], sira: int = 0) -> None:
    """Gorsel olmayan yerde palet renkli petek deseni. sira: bolum sirasi."""
    slayt.kutu(x, y, g, yk, "", palet["zemin"])
    boy = 4.37
    for (dx, dy), dolgu in zip(_DESEN, _desen_renkleri(palet, sira)):
        altigen(slayt, x + g / 2 + dx * (boy + _ARALIK), y + yk / 2 + dy * (boy * ORAN + _ARALIK), boy, "", dolgu, "FFFFFF")


# ------------------------------------------------------------------ gorsel tarifi

# anahtar: (bolum adi, gorselin anlatacagi anlam)
_BOLUM_ANLAMI = {
    "4": ("Bağlam", "an organization understanding its context, boundaries and the people who expect something from it"),
    "5": ("Liderlik", "leadership giving direction, providing resources and making roles clear"),
    "6": ("Planlama", "planning ahead: seeing risks and opportunities and choosing actions and objectives"),
    "7": ("Destek", "support: resources, skills, awareness, communication and up-to-date documents"),
    "8": ("Operasyon", "everyday operations running under planned controls"),
    "9": ("Performans", "measuring results, auditing and reviewing them together"),
    "10": ("İyileştirme", "removing root causes and improving continually"),
    "27001": ("Bilgi güvenliği", "protecting information with organizational, people, physical and technical controls"),
    "27701": ("Kişisel veri", "careful and lawful handling of personal data"),
    "42001": ("Yapay zekâ", "responsible development and use of artificial intelligence under human oversight"),
    "10002": ("Şikâyet yönetimi", "listening to a complaint, resolving it fairly and learning from it"),
    **{p["kod"].removeprefix("iso-"): tuple(p["el_kitabi"]["yan"]["gorsel"])
       for p in standart_paketi.paketler() if p["el_kitabi"]["yan"]},
}


def gorsel_tarifi(profil: dict[str, Any], surecler: list[dict[str, Any]]) -> str:
    """Kapak ve her bolum icin bir istem (Markdown). Firma adini iceren surec adlari tarife alinmaz."""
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
    stdler = {x["kod"].removeprefix("iso-") for x in profil.get("standartlar") or []}
    bolumler = [k for k in _BOLUM_ANLAMI if (k in stdler if len(k) > 2 else stdler - {"10002"})]
    bloklar = [("Kapak (`kapak`)", [f"A cover illustration. Industry: {sektor}.",
                                    f"Show the flow of this work: {', '.join(isler[:6]) or '[DOLDURULACAK: iş türü]'}."])]
    bloklar += [(f"{_BOLUM_ANLAMI[k][0]} (`{k}`)", [f"A section illustration about {_BOLUM_ANLAMI[k][1]}. Industry: {sektor}."])
                for k in bolumler]
    ortak = [f"Style: flat, calm, geometric, hexagon motif. Colors: #{palet['ana']}, #{palet['vurgu']}, "
             f"background #{palet['zemin']}.",
             "Portrait-friendly composition; the edges may be cropped.",
             "No text, no letters, no numbers, no logo, no brand, no real or recognizable person, no watermark."]
    satirlar = ["# Görsel tarifi", "",
                "Kapak ve bölüm açılışları için. Üretilen görsel danışman onaylamadan sunuma girmez.",
                "Göndermeden önce tarifte müşteri, ürün veya kişi adı kalmadığını kontrol edin.", ""]
    for baslik, istem in bloklar:
        satirlar += [f"## {baslik}", "", "```text", *istem, *ortak, "```", ""]
    satirlar += ["Onaydan sonra profile yazılır: `kurumsal_kimlik.sunum_gorselleri = "
                 "{\"kapak\": {\"yol\": \"00_HAFIZA/kapak.png\", \"onay_tarihi\": \"YYYY-AA-GG\"}, \"4\": {...}}`", ""]
    return "\n".join(satirlar)
