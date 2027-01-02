#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
soru_bankasi.py — On bilgi sorulari: yukleme, dogrulama, projeye gore secme.

Sorular yanindaki soru_bankasi.json dosyasindadir. std ["*"] olan soru butun standartlarda ortaktir.

Kullanim:
    python soru_bankasi.py        # bankayi dogrular; cikis kodu 0 tamam, 2 hata
"""
from __future__ import annotations

import copy
import json
import re
import sys
from pathlib import Path
from typing import Any

import hafiza
import madde_matrisi
import standart_paketi

DOSYA = Path(__file__).with_name("soru_bankasi.json")
SEMA_SURUM = "1"
ONEMLER = ("temel", "dokuman", "yararli")
ALANLAR = ("yonetim", "kalite", "ik", "bilgi_islem", "satin_alma", "operasyon", "satis", "isg", "cevre", "hukuk",
           "finans")
TURLER = ("metin", "sayi", "tarih", "secenek", "tablo", "dosya")
ASAMALAR = ("baslangic", "birim")
ZORUNLU = ("no", "std", "asama", "alan", "soru", "neden", "ornek", "tur", "secenekler", "sutunlar", "belge", "kosul",
           "profil", "dokumanlar", "maddeler", "onem")
_LISTELER = ("std", "secenekler", "sutunlar", "dokumanlar", "maddeler")


def yukle() -> list[dict[str, Any]]:
    """Bankadaki sorular. Bozuk dosyada ValueError."""
    veri = json.loads(DOSYA.read_text(encoding="utf-8-sig"))
    if not isinstance(veri, dict) or veri.get("sema_surum") != SEMA_SURUM or not isinstance(veri.get("sorular"), list):
        raise ValueError(f"{DOSYA.name}: sema_surum '{SEMA_SURUM}' ve 'sorular' listesi olmalı")
    sorular = [copy.deepcopy(s) for s in veri["sorular"]]
    by_no = {s["no"]: s for s in sorular if isinstance(s, dict) and isinstance(s.get("no"), str)}
    for p in standart_paketi.paketler():
        kod = p["kod"]
        for no, baglar in p["ortak_sorular"].items():     # "iso-…:madde" veya belge kodu
            if s := by_no.get(no):
                if s.get("std") != ["*"] and kod not in s["std"]:
                    s["std"].append(kod)
                for b in baglar:
                    liste = s["maddeler" if ":" in b else "dokumanlar"]
                    if b not in liste:
                        liste.append(b)
        sorular.extend(copy.deepcopy(p["sorular"]))
    return sorular


def _profil_kokleri() -> set[str]:
    ornek = json.loads(DOSYA.with_name("proje_profili.ornek.json").read_text(encoding="utf-8-sig"))
    return {*ornek, "surecler", "organizasyon"}


def _madde_var_mi(atif: str) -> bool:
    std, _, no = atif.partition(":")
    surumler = madde_matrisi.madde_verisi().get(std, {}).get("surumler", {})
    return any(m["no"] == no for liste in surumler.values() for m in liste)


def dogrula(sorular: Any) -> list[str]:
    """Soru listesindeki hatalar; bos liste = gecerli."""
    if not isinstance(sorular, list):
        return ["soru bankası: liste olmalı"]
    hatalar: list[str] = []
    gorulen: set[str] = set()
    nolar = {s["no"] for s in sorular if isinstance(s, dict) and isinstance(s.get("no"), str)}
    standartlar = set(hafiza.STANDART_KISALTMA.values())
    kokler = _profil_kokleri()
    for i, s in enumerate(sorular, start=1):
        if not isinstance(s, dict):
            hatalar.append(f"{i}. soru: nesne olmalı")
            continue
        no = s.get("no") if isinstance(s.get("no"), str) else ""
        ad = no or f"{i}. soru"

        def hata(metin: str) -> None:
            hatalar.append(f"{ad}: {metin}")

        for alan in ZORUNLU:
            if alan not in s:
                hata(f"{alan} alanı yok")
        for alan in s:
            if alan not in (*ZORUNLU, "yerine", "varsa"):
                hata(f"{alan}: tanınmayan alan")
        if "varsa" in s and not isinstance(s["varsa"], bool):
            hata("varsa true veya false olmalı")
        for alan in _LISTELER:
            if alan in s and not (isinstance(s[alan], list) and all(isinstance(x, str) for x in s[alan])):
                hata(f"{alan} metin listesi olmalı")
        # metin olmayan oge yukarida bildirildi; alttaki denetimler onu gormez
        liste = {a: [x for x in s[a] if isinstance(x, str)] if isinstance(s.get(a), list) else [] for a in _LISTELER}

        if "no" in s and not re.fullmatch(r"S-\d{3}", no):
            hata("no S-001 biçiminde olmalı")
        elif no and no in gorulen:
            hata("numara iki kez kullanılmış")
        gorulen.add(no)

        for alan, secenekler in (("asama", ASAMALAR), ("alan", ALANLAR), ("tur", TURLER), ("onem", ONEMLER)):
            if alan in s and s[alan] not in secenekler:
                hata(f"{alan} şunlardan biri olmalı: {', '.join(secenekler)}")
        for alan in ("soru", "neden"):
            if alan in s and not (isinstance(s[alan], str) and s[alan].strip()):
                hata(f"{alan} boş")
        for alan in ("ornek", "belge", "profil"):
            if alan in s and not isinstance(s[alan], str):
                hata(f"{alan} metin olmalı")

        if s.get("std") == []:
            hata('std boş; ortak soruda ["*"] yazılır')
        elif liste["std"] != ["*"]:
            for x in liste["std"]:
                if x not in standartlar:
                    hata(f"bilinmeyen standart kodu: {x}")
        if s.get("tur") == "secenek" and not liste["secenekler"]:
            hata("secenek türünde en az bir seçenek olmalı")
        if s.get("tur") == "tablo" and not liste["sutunlar"]:
            hata("tablo türünde en az bir sütun olmalı")

        k = s.get("kosul")
        if k is not None:
            if not (isinstance(k, dict) and isinstance(k.get("soru"), str) and isinstance(k.get("deger"), list)
                    and k["deger"]):
                hata('kosul {"soru": "S-001", "deger": ["…"]} biçiminde olmalı')
            elif k["soru"] not in nolar or k["soru"] == no:
                hata(f"kosul sorusu bulunamadı: {k['soru']}")
        if "yerine" in s:
            if s["yerine"] == no:
                hata("yerine sorunun kendisi olamaz")
            elif not (isinstance(s["yerine"], str) and s["yerine"] in nolar):
                hata(f"yerine sorusu bulunamadı: {s['yerine']}")

        profil = s.get("profil")
        if isinstance(profil, str) and profil and profil.split(".")[0] not in kokler:
            hata(f"profil: proje profilinde '{profil.split('.')[0]}' alanı yok")
        if s.get("onem") == "dokuman" and not liste["dokumanlar"]:
            hata("onem 'dokuman' iken dokumanlar boş olamaz")
        for kod in liste["dokumanlar"]:
            if not hafiza.kod_coz(kod):
                hata(f"geçersiz doküman kodu: {kod}")
        for atif in liste["maddeler"]:
            if not _madde_var_mi(atif):
                hata(f"maddeler.json'da olmayan madde: {atif}")
    return hatalar


def _kosul_saglandi(kosul: dict[str, Any] | None, cevaplar: dict[str, Any]) -> bool:
    if not kosul:
        return True
    c = cevaplar.get(kosul["soru"])
    return isinstance(c, dict) and c.get("durum") == "cevap" and c.get("deger") in kosul["deger"]


def sec(sorular: list[dict[str, Any]], standartlar: list[str], asama: str,
        cevaplar: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    """Projenin standartlarina ve asamaya uyan, kosulu saglanan sorular (banka sirasiyla)."""
    ilgili = {"*", *standartlar}
    return [s for s in sorular
            if s["asama"] == asama and ilgili.intersection(s["std"]) and _kosul_saglandi(s["kosul"], cevaplar or {})]


def form_sorulari(sorular: list[dict[str, Any]], standartlar: list[str], asama: str,
                  cevaplar: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    """sec gibi; kosul sorusu ayni formda olup henuz cevaplanmamissa kosullu soruyu da tutar."""
    cevaplar = cevaplar or {}
    aday = sec([{**s, "kosul": None} for s in sorular], standartlar, asama)
    adaylar = {s["no"] for s in aday}
    formda = {s["no"] for s in sec(sorular, standartlar, asama, cevaplar)}
    # "bilmiyor" yanit sayilmaz. Zincirli kosul icin yeni soru eklenmeyene kadar doner.
    acik = {no for no in adaylar if (cevaplar.get(no) or {}).get("durum") in (None, "bilmiyor")}
    while True:
        yeni = {s["no"] for s in sorular
                if s["no"] in adaylar - formda and s["kosul"] and s["kosul"]["soru"] in formda & acik}
        if not yeni:
            return [s for s in sorular if s["no"] in formda]
        formda |= yeni


def main() -> int:
    for akis in (sys.stdout, sys.stderr):
        if hasattr(akis, "reconfigure"):
            akis.reconfigure(encoding="utf-8", errors="replace")
    try:
        sorular = yukle()
        hatalar = dogrula(sorular)
    except (OSError, ValueError) as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 2
    for h in hatalar:
        print(f"RET: {h}", file=sys.stderr)
    print(f"TAMAM: {len(sorular)} soru geçerli." if not hatalar else f"OZET: {len(hatalar)} hata.")
    return 2 if hatalar else 0


if __name__ == "__main__":
    raise SystemExit(main())
