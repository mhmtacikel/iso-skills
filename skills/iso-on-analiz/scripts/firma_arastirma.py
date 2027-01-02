#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
firma_arastirma.py — Form basilmadan once yapilan firma arastirmasinin denetimi ve ozeti.

Ajan arastirmayi <proje>/00_HAFIZA/firma_arastirmasi.json dosyasina yazar. Dosya taslaktir; kullanici
onaylayinca `on_bilgi.py arastirma --onayla` kopyasini firma_arastirmasi_onayli.json'a alir; form yalniz bunu
basar. Kopya on_bilgi.json'da durmaz: o kayit acilinca kapilar formun cevaplarini bekler.
Bulgu cevap degildir: firma formda dogrulamadan kayda, GAP'a ve belgelere girmez.

    {"site": "https://…", "taranan": ["https://…"],
     "bulgular": [{"soru": "S-004", "bulgu": "…", "oneri": "…", "kaynak": "https://…", "tarih": "2027-01-02"}],
     "ozel_sorular": [{"soru": "…?", "neden": "…", "ornek": "…", "tur": "metin", "secenekler": [],
                       "maddeler": ["iso-9001:8.2.2"], "bulgu": "…", "kaynak": "https://…", "tarih": "…"}],
     "bulunamayan": ["…"]}
"""
from __future__ import annotations

import datetime
import re
from typing import Any, Callable
from urllib.parse import urlsplit

import soru_bankasi

DOSYA = "00_HAFIZA/firma_arastirmasi.json"
ONAYLI_DOSYA = "00_HAFIZA/firma_arastirmasi_onayli.json"
EN_COK_OZEL = 10
OZEL_TURLER = ("metin", "secenek", "sayi", "tarih", "dosya")
ONERILI_TURLER = ("metin", "secenek", "sayi", "tarih")
_ALANLAR = ("site", "taranan", "bulgular", "ozel_sorular", "bulunamayan")
_BULGU = ("soru", "bulgu", "oneri", "kaynak", "tarih")
_OZEL = ("soru", "neden", "ornek", "tur", "secenekler", "maddeler", "bulgu", "kaynak", "tarih")
_ILETISIM = re.compile(r"\S+@\S+\.\w+|(?:\+90|\b0)[\s(.-]*5\d{2}[\s).-]*\d{3}[\s.-]*\d{2}[\s.-]*\d{2}")


def sablon() -> dict[str, Any]:
    return {"site": "", "taranan": [], "bulgular": [], "ozel_sorular": [], "bulunamayan": []}


def _dolu(x: Any) -> bool:
    return isinstance(x, str) and bool(x.strip())


def _adres(x: Any) -> bool:
    try:
        return _dolu(x) and urlsplit(x).scheme in ("http", "https") and bool(urlsplit(x).hostname)
    except ValueError:
        return False


def _metin_listesi(x: Any) -> bool:
    return isinstance(x, list) and all(_dolu(y) for y in x)


def kaynak_notu(x: dict[str, Any]) -> str:
    """'kaynak: ornek.com.tr, 02.01.2027'"""
    gun = datetime.date.fromisoformat(x["tarih"])
    return f"kaynak: {urlsplit(x['kaynak']).hostname.removeprefix('www.')}, {gun:%d.%m.%Y}"


def banka_kaydi(x: dict[str, Any], no: str) -> dict[str, Any]:
    """Firmaya ozel sorunun soru bankasi bicimi; her yerde banka sorusu gibi islenir."""
    return {"no": no, "std": list(dict.fromkeys(m.partition(":")[0] for m in x["maddeler"])), "asama": "baslangic",
            "alan": "yonetim", "soru": x["soru"], "neden": x["neden"], "ornek": x.get("ornek") or "", "tur": x["tur"],
            "secenekler": x.get("secenekler") or [], "sutunlar": [], "belge": "", "kosul": None, "profil": "",
            "onem": "yararli", "maddeler": x["maddeler"], "dokumanlar": []}


def dogrula(veri: Any, standartlar: list[str], sorular: dict[str, dict[str, Any]],
            coz: Callable[[str, Any], Any], temizle: Callable[[str], str]) -> list[str]:
    """Hatalar; bos liste = gecerli. sorular: projenin baslangic formundaki banka sorulari.

    coz(soru no, deger) okunamayan oneride ValueError verir; temizle kisi adini cikarir.
    """
    if not isinstance(veri, dict):
        return ["araştırma dosyası: JSON kökü nesne olmalı"]
    hatalar = [f"{a}: tanınmayan alan" for a in veri if a not in _ALANLAR]
    if veri.get("site") and not _adres(veri["site"]):
        hatalar.append("site: https:// ile başlayan adres olmalı")
    for a in ("taranan", "bulunamayan"):
        if not _metin_listesi(veri.get(a, [])):
            hatalar.append(f"{a}: metin listesi olmalı")
    if isinstance(veri.get("taranan"), list) and not all(_adres(x) for x in veri["taranan"]):
        hatalar.append("taranan: her satır bir internet adresi olmalı")

    def kisisel(ad: str, a: str, metin: Any) -> None:
        if isinstance(metin, str) and (_ILETISIM.search(metin) or temizle(metin) != metin):
            hatalar.append(f"{ad}: {a} içinde kişi adı, e-posta veya cep telefonu olamaz")
        if isinstance(metin, str) and len(metin) > 300:
            hatalar.append(f"{ad}: {a} en çok 300 karakter olabilir")

    for x in veri["bulunamayan"] if _metin_listesi(veri.get("bulunamayan")) else []:
        kisisel("bulunamayan", "satır", x)

    def ortak(ad: str, x: dict[str, Any], alanlar: tuple[str, ...], zorunlu: tuple[str, ...]) -> None:
        hatalar.extend(f"{ad}: {a}: tanınmayan alan" for a in x if a not in alanlar)
        hatalar.extend(f"{ad}: {a} boş" for a in zorunlu if not _dolu(x.get(a)))
        if _dolu(x.get("kaynak")) and not _adres(x["kaynak"]):
            hatalar.append(f"{ad}: kaynak https:// ile başlayan adres olmalı")
        if _dolu(x.get("tarih")):
            try:
                if datetime.date.fromisoformat(x["tarih"]) > datetime.date.today():
                    hatalar.append(f"{ad}: tarih gelecekte olamaz")
            except ValueError:
                hatalar.append(f"{ad}: tarih 2027-01-02 biçiminde olmalı")
        for a in ("soru", "neden", "ornek", "bulgu", "oneri"):
            kisisel(ad, a, x.get(a))
        for secenek in x["secenekler"] if isinstance(x.get("secenekler"), list) else []:
            kisisel(ad, "secenekler", secenek)

    gorulen: set[str] = set()
    for a in ("bulgular", "ozel_sorular"):
        if not (isinstance(veri.get(a, []), list) and all(isinstance(x, dict) for x in veri.get(a, []))):
            return [*hatalar, f"{a}: nesne listesi olmalı"]
    for i, x in enumerate(veri.get("bulgular", []), start=1):
        ad = f"{i}. bulgu"
        ortak(ad, x, _BULGU, ("soru", "bulgu", "kaynak", "tarih"))
        s = sorular.get(x["soru"]) if isinstance(x.get("soru"), str) else None
        if s is None:
            hatalar.append(f"{ad}: {x.get('soru')}: bu projenin başlangıç formunda böyle bir soru yok")
            continue
        if s["no"] in gorulen:
            hatalar.append(f"{ad}: {s['no']} için iki bulgu var; tek bulguda birleştirin")
        gorulen.add(s["no"])
        if x.get("oneri") in (None, ""):
            continue
        if not _dolu(x["oneri"]):
            hatalar.append(f"{ad}: oneri tırnak içinde dolu bir metin olmalı (sayı da \"85\" biçiminde yazılır)")
            continue
        if s["tur"] not in ONERILI_TURLER:
            hatalar.append(f"{ad}: {s['no']} tablo veya dosya sorusudur; oneri yazılmaz, yalnız bulgu yazılır")
            continue
        try:
            coz(s["no"], x["oneri"])
        except ValueError as exc:
            hatalar.append(f"{ad}: oneri: {exc}")
    ozel = veri.get("ozel_sorular", [])
    if len(ozel) > EN_COK_OZEL:
        hatalar.append(f"ozel_sorular: en çok {EN_COK_OZEL} soru olabilir ({len(ozel)} yazılmış)")
    metinler: set[str] = set()
    for i, x in enumerate(ozel, start=1):
        ad = f"{i}. özel soru"
        ortak(ad, x, _OZEL, ("soru", "neden", "bulgu", "kaynak", "tarih"))
        if x.get("tur") not in OZEL_TURLER:
            hatalar.append(f"{ad}: tur şunlardan biri olmalı: {', '.join(OZEL_TURLER)}")
            continue
        if not (_metin_listesi(x.get("maddeler")) and x["maddeler"]):
            hatalar.append(f"{ad}: maddeler en az bir standart maddesi içermeli (iso-9001:8.2.2 gibi)")
            continue
        if not _metin_listesi(x.get("secenekler") or []):
            hatalar.append(f"{ad}: secenekler metin listesi olmalı")
            continue
        if fazla := [m for m in x["maddeler"] if m.partition(":")[0] not in standartlar]:
            hatalar.append(f"{ad}: projede olmayan standart: {', '.join(fazla)}")
        if not (_dolu(x.get("soru")) and _dolu(x.get("neden"))):
            continue
        if x["soru"].casefold() in metinler:
            hatalar.append(f"{ad}: aynı soru iki kez yazılmış")
        metinler.add(x["soru"].casefold())
        hatalar.extend(f"{ad}: {h.partition(': ')[2]}" for h in soru_bankasi.dogrula([banka_kaydi(x, "S-999")]))
    return hatalar


def numarala(ozel: list[dict[str, Any]], onceki: dict[str, Any]) -> tuple[list[dict[str, Any]], int]:
    """F-01.. numaralari. Ayni soru numarasini korur, cikan sorunun numarasi yeniden verilmez:
    onceki formdaki cevap baska soruya yazilmaz."""
    def iz(x: dict[str, Any]) -> tuple:
        return x["soru"], x["tur"], tuple(x.get("secenekler") or [])

    nolar = {iz(x): x["no"] for x in [*onceki.get("eski_sorular", []), *onceki.get("ozel_sorular", [])]}
    sayac = onceki.get("sayac", 0)
    sonuc = []
    for x in ozel:
        no = nolar.get(iz(x))
        if not no:
            sayac += 1
            no = f"F-{sayac:02d}"
        sonuc.append({"no": no, **x})
    return sonuc, sayac


def ozet(veri: dict[str, Any], sorular: dict[str, dict[str, Any]]) -> list[str]:
    """Kullanicinin onaylayacagi metin."""
    satirlar = [f"BULGULAR ({len(veri.get('bulgular', []))})"]
    for x in veri.get("bulgular", []):
        satirlar.append(f"  {x['soru']} {sorular[x['soru']]['soru']}")
        satirlar.append(f"      {x['bulgu']} ({x['kaynak']}, {x['tarih']})")
        if x.get("oneri") not in (None, ""):
            satirlar.append(f"      Firmaya sorulacak öneri: {x['oneri']}")
    satirlar.append(f"FİRMAYA ÖZEL SORULAR ({len(veri.get('ozel_sorular', []))})")
    for i, x in enumerate(veri.get("ozel_sorular", []), start=1):
        satirlar.append(f"  {i}. {x['soru']}")
        satirlar.append(f"      Dayanak: {x['bulgu']} ({x['kaynak']}, {x['tarih']})")
        satirlar.append(f"      Madde: {', '.join(x['maddeler'])}")
    if veri.get("bulunamayan"):
        satirlar.append("BULUNAMAYAN BİLGİLER")
        satirlar += [f"  {x}" for x in veri["bulunamayan"]]
    satirlar.append(f"Bakılan sayfa: {len(veri.get('taranan', []))}")
    return satirlar
