#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ys_dil.py — Iki dilli uretim: etiket sozlugu ve Turkce kalinti denetimi.

dil.json {"Turkce etiket": "English label"} bicimindedir. Motorlar sabit metni
Turkce yazar, etiket() uretim dilinde karsiligini verir. Eksik ceviri uretimi
durdurur; Ingilizce belgeye Turkce etiket sessizce sizmaz.
"""
from __future__ import annotations

import functools
import json
import os
import re
from typing import Iterable

import hafiza
import standart_paketi

DILLER = ("tr", "en")
BELGE_DILI = {"tr": "tr-TR", "en": "en-GB"}
DIL_ADI = {"tr": "Türkçe", "en": "İngilizce"}
OLCULEMEZ_EN = ("regularly", "periodically", "as needed", "when necessary", "where appropriate",
                "as soon as possible", "in a timely manner", "at appropriate intervals",
                "within a reasonable time", "to a sufficient level")

_YOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dil.json")
_TR_HARF_RE = re.compile(r"[çğışöüÇĞİŞÖÜ]")
_KELIME_RE = re.compile(r"[^\W\d_]+(?:\.[^\W\d_]+)*")
# Turkce'ye ozgu harf icermeyen, Ingilizcede bulunmayan yaygin sozcukler
_TR_SOZCUK = frozenset("""ve veya ile bir bu olarak olan gibi kadar sonra hem sahibi sahip sorumlu
sorumlusu onay onaylayan tarih tarihi durum hedef kurum kurulum belge madde maddesi prosedur
politika talimat liste rapor raporu kapsam taslak evet nedeni yeri firma birim denetim tetkik
hizmet bilgi kontrol eden personel""".split())


@functools.lru_cache(maxsize=None)
def _sozluk() -> dict[str, str]:
    with open(_YOL, encoding="utf-8") as f:
        veri = json.load(f)
    for ek in standart_paketi.tablo("dil").values():
        for k, v in ek.items():
            veri.setdefault(k, v)
    return veri


def _dil_kontrol(dil: str) -> None:
    if dil not in DILLER:
        raise ValueError(f"dil: {' veya '.join(DILLER)} olmalı (mevcut: {dil!r})")


def etiket(anahtar: str, dil: str = "tr") -> str:
    """Sabit etiketi istenen dilde verir. Sozlukte yoksa KeyError (Turkcede de)."""
    _dil_kontrol(dil)
    if anahtar not in _sozluk():
        raise KeyError(f"Dil sözlüğünde yok: {anahtar}")
    return anahtar if dil == "tr" else _sozluk()[anahtar]


def deger(metin: str, dil: str = "tr") -> str:
    """Standart alan degerini (Taslak, Yıllık, BGYS ...) cevirir; taninmayan metni aynen birakir."""
    return metin if dil == "tr" else _sozluk().get(metin, metin)


# Resmi Turk sistem ve kurum kisaltmalari: Ingilizce metinde de bu adla gecer.
KURUM_KISALTMALARI = ("VERBİS", "İYS", "CİMER", "KKDİK", "İSG-KATİP", "TÜRKAK")


def turkce_kalinti(metin: str, istisnalar: Iterable[str] = ()) -> list[str]:
    """Ingilizce metinde kalan Turkce sozcukler (sirali, yinelenmez).

    istisnalar: ozel adlar ve mevzuat adlari; metinde gectikleri yerde yok sayilir.
    """
    metin = hafiza.DOKUMAN_KOD_METIN_RE.sub(" ", metin)
    metin = re.sub(r"(?<=\d-)ç\b", " ", metin)          # "m.5/2-ç": mevzuat bent harfi, Ingilizcede de ayni
    metin = re.sub(r"\bİF(?= No\b|-\d)", " ", metin)      # isleme faaliyeti numarasi: on ek iki dilde ayni
    for ad in sorted({i.strip() for i in (*KURUM_KISALTMALARI, *istisnalar) if i and i.strip()}, key=len, reverse=True):
        metin = metin.replace(ad, " ")
    bulunan = (k for k in _KELIME_RE.findall(metin)
               if _TR_HARF_RE.search(k) or k.lower() in _TR_SOZCUK)
    return list(dict.fromkeys(bulunan))


def profil_dili(profil: dict | None) -> tuple[str, list[str]]:
    """Profilden (dil, istisnalar) verir. Unvan, lokasyon ve sistem adlari her zaman istisnadir."""
    p = profil if isinstance(profil, dict) else {}
    firma = p.get("firma") if isinstance(p.get("firma"), dict) else {}
    adlar = [firma.get("unvan"), firma.get("kisa_ad"), *(firma.get("lokasyonlar") or []),
             *(s.get("ad") for s in p.get("sistemler") or [] if isinstance(s, dict)),
             *(p.get("dil_istisnalari") or [])]
    return p.get("dil") or "tr", [a for a in adlar if isinstance(a, str) and a.strip()]
