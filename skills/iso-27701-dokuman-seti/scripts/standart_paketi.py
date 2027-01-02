#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
standart_paketi.py — Ek ISO standart paketlerini (standartlar/*.json) okur, dogrular, onbellege alir.

Baska motor modulunu ice aktarmaz (hafiza.py bu modulu ice aktarir).
Klasor yoksa veya bos ise bos sonuc doner; bozuk, eksik veya cakisan pakette
dosya ve alan adiyla Turkce ValueError verir.
"""
from __future__ import annotations

import copy
import functools
import json
import re
from pathlib import Path
from typing import Any

SEMA_SURUM = "1"
KLASOR = Path(__file__).resolve().parent / "standartlar"

_YERLESIK_KISALTMA = {
    "BG": "iso-27001",
    "KV": "iso-27701",
    "KY": "iso-9001",
    "ÇY": "iso-14001",
    "İG": "iso-45001",
    "İS": "iso-22301",
    "HY": "iso-20000-1",
    "YZ": "iso-42001",
    "MM": "iso-10002",
}
_YERLESIK_KODLAR = frozenset(_YERLESIK_KISALTMA.values())
_DOKUMAN_TURLERI = frozenset(("PL", "EK", "PR", "PN", "TL", "FR", "LS", "SK", "SN"))
_KOD_RE = re.compile(r"^iso-[0-9]+(?:-[0-9]+)*$")
_KISALTMA_RE = re.compile(r"^[A-ZÇĞİÖŞÜ]{2,5}$")
_SORU_NO_RE = re.compile(r"^S-\d{3}$")

_ZORUNLU_ALANLAR = (
    "sema_surum", "kod", "ad", "kisaltma", "sistem", "sistem_adi",
    "maddeler", "sorular", "ortak_sorular", "risk", "el_kitabi",
    "surdurme", "egitim_birlesir", "tetkik_programi", "taslak_ekleri",
    "tetkik_sorulari", "eski_surumler", "dil",
)
_MADDE_ALANLARI = ("no", "ad", "ad_en", "dokuman", "kanit", "kanit_en")
_SORU_ZORUNLU = (
    "no", "std", "asama", "alan", "soru", "neden", "ornek", "tur",
    "secenekler", "sutunlar", "belge", "kosul", "profil", "dokumanlar",
    "maddeler", "onem",
)
_SORU_LISTELER = ("std", "secenekler", "sutunlar", "dokumanlar", "maddeler")
_SORU_METINLER = ("asama", "alan", "soru", "neden", "ornek", "tur", "belge", "profil", "onem")


def _dolu_metin(deger: Any) -> bool:
    return isinstance(deger, str) and bool(deger.strip())


def _sayi_mi(deger: Any) -> bool:
    return isinstance(deger, (int, float)) and not isinstance(deger, bool)


def _hata(dosya: str, alan: str, mesaj: str) -> ValueError:
    return ValueError(f"{dosya}: {alan}: {mesaj}")


def _yerlesik_sorular() -> set[str]:
    yol = Path(__file__).resolve().with_name("soru_bankasi.json")
    if not yol.is_file():
        return set()
    veri = json.loads(yol.read_text(encoding="utf-8-sig"))
    return {s["no"] for s in veri.get("sorular") or [] if isinstance(s, dict) and isinstance(s.get("no"), str)}


def _esleme_formu_denetle(dosya: str, yer: str, form: Any) -> None:
    if form is None:
        return
    if not isinstance(form, dict):
        raise _hata(dosya, yer, "nesne (dict) veya null olmalı")
    for alan in ("kod", "sayfa"):
        if alan not in form or not _dolu_metin(form[alan]):
            raise _hata(dosya, f"{yer}.{alan}", "boş olmayan metin olmalı")
    sutunlar = form.get("sutunlar")
    if not isinstance(sutunlar, dict) or not sutunlar or not all(
        _dolu_metin(k) and _dolu_metin(v) for k, v in sutunlar.items()
    ):
        raise _hata(dosya, f"{yer}.sutunlar", "boş olmayan metin sözlüğü olmalı")


def _paketi_dogrula(
    yol: Path,
    yerlesik_sorular: set[str],
    gorulen_kodlar: dict[str, str],
    gorulen_kisaltmalar: dict[str, str],
    gorulen_sorular: dict[str, str],
) -> dict[str, Any]:
    dosya = yol.name
    try:
        metin = yol.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        raise _hata(dosya, "dosya", f"okunamadı: {exc}") from exc
    try:
        veri = json.loads(metin)
    except json.JSONDecodeError as exc:
        raise _hata(dosya, "json", f"bozuk JSON (satır {exc.lineno}, sütun {exc.colno}): {exc.msg}") from exc
    if not isinstance(veri, dict):
        raise _hata(dosya, "kök", "JSON nesnesi (dict) olmalı")

    for alan in _ZORUNLU_ALANLAR:
        if alan not in veri:
            raise _hata(dosya, alan, "zorunlu alan eksik")
    for alan in veri:
        if alan not in _ZORUNLU_ALANLAR:
            raise _hata(dosya, alan, "tanınmayan alan")

    if not isinstance(veri["sema_surum"], str) or veri["sema_surum"] != SEMA_SURUM:
        raise _hata(dosya, "sema_surum", f"'{SEMA_SURUM}' olmalı")

    for alan in ("kod", "ad", "kisaltma", "sistem", "sistem_adi"):
        if not _dolu_metin(veri[alan]):
            raise _hata(dosya, alan, "boş olmayan metin olmalı")

    kod = veri["kod"]
    if not _KOD_RE.fullmatch(kod):
        raise _hata(dosya, "kod", "'iso-<numara>' biçiminde olmalı")
    if yol.stem != kod:
        raise _hata(dosya, "kod", f"dosya adı ('{yol.stem}') ile kod ('{kod}') uyuşmuyor")
    if kod in _YERLESIK_KODLAR:
        raise _hata(dosya, "kod", f"'{kod}' yerleşik standartla çakışıyor")
    if kod in gorulen_kodlar:
        raise _hata(dosya, "kod", f"'{kod}' başka paketle ({gorulen_kodlar[kod]}) çakışıyor")
    gorulen_kodlar[kod] = dosya

    kisaltma = veri["kisaltma"]
    if not _KISALTMA_RE.fullmatch(kisaltma) or kisaltma in _DOKUMAN_TURLERI:
        raise _hata(dosya, "kisaltma", "2-5 büyük harf olmalı ve doküman türü kodu olamaz")
    if kisaltma in _YERLESIK_KISALTMA:
        raise _hata(dosya, "kisaltma", f"'{kisaltma}' yerleşik standartla ({_YERLESIK_KISALTMA[kisaltma]}) çakışıyor")
    if kisaltma in gorulen_kisaltmalar:
        raise _hata(dosya, "kisaltma", f"'{kisaltma}' başka paketle ({gorulen_kisaltmalar[kisaltma]}) çakışıyor")
    gorulen_kisaltmalar[kisaltma] = dosya

    # maddeler
    maddeler = veri["maddeler"]
    if not isinstance(maddeler, dict):
        raise _hata(dosya, "maddeler", "nesne (dict) olmalı")
    if "varsayilan" not in maddeler or not _dolu_metin(maddeler["varsayilan"]):
        raise _hata(dosya, "maddeler.varsayilan", "boş olmayan metin olmalı")
    surumler = maddeler.get("surumler")
    if not isinstance(surumler, dict) or not surumler:
        raise _hata(dosya, "maddeler.surumler", "en az bir sürüm içeren sözlük olmalı")
    if maddeler["varsayilan"] not in surumler:
        raise _hata(dosya, "maddeler.varsayilan", f"'{maddeler['varsayilan']}' surumler içinde yok")

    madde_nolari: set[str] = set()
    for surum, liste in surumler.items():
        yer_s = f"maddeler.surumler.{surum}"
        if not _dolu_metin(surum) or not isinstance(liste, list) or not liste:
            raise _hata(dosya, yer_s, "en az bir madde içeren liste olmalı")
        surum_nolari: set[str] = set()
        for i, m in enumerate(liste):
            yer_m = f"{yer_s}[{i}]"
            if not isinstance(m, dict):
                raise _hata(dosya, yer_m, "nesne (dict) olmalı")
            for alan in _MADDE_ALANLARI:
                if alan not in m:
                    raise _hata(dosya, f"{yer_m}.{alan}", "zorunlu alan eksik")
            for alan in ("no", "ad", "ad_en", "kanit", "kanit_en"):
                if not _dolu_metin(m[alan]):
                    raise _hata(dosya, f"{yer_m}.{alan}", "boş olmayan metin olmalı")
            if not isinstance(m["dokuman"], list) or not all(_dolu_metin(x) for x in m["dokuman"]):
                raise _hata(dosya, f"{yer_m}.dokuman", "metin listesi olmalı")
            if m["no"] in surum_nolari:
                raise _hata(dosya, f"{yer_m}.no", f"'{m['no']}' yineleniyor")
            surum_nolari.add(m["no"])
            madde_nolari.add(m["no"])

    def atif_denetle(atif: Any, yer: str) -> None:
        if not isinstance(atif, str) or ":" not in atif:
            raise _hata(dosya, yer, f"'{atif}' '{kod}:<madde>' biçiminde olmalı")
        std, _, no = atif.partition(":")
        if std != kod or no not in madde_nolari:
            raise _hata(dosya, yer, f"'{atif}' paketin maddelerinde yok")

    # sorular
    sorular = veri["sorular"]
    if not isinstance(sorular, list):
        raise _hata(dosya, "sorular", "liste olmalı")
    for i, s in enumerate(sorular):
        yer = f"sorular[{i}]"
        if not isinstance(s, dict):
            raise _hata(dosya, yer, "nesne (dict) olmalı")
        for alan in _SORU_ZORUNLU:
            if alan not in s:
                raise _hata(dosya, f"{yer}.{alan}", "zorunlu alan eksik")
        no = s["no"]
        if not isinstance(no, str) or not _SORU_NO_RE.fullmatch(no):
            raise _hata(dosya, f"{yer}.no", "S-001 biçiminde olmalı")
        if no in yerlesik_sorular:
            raise _hata(dosya, f"{yer}.no", f"'{no}' yerleşik soru bankasıyla çakışıyor")
        if no in gorulen_sorular:
            raise _hata(dosya, f"{yer}.no", f"'{no}' başka soruyla ({gorulen_sorular[no]}) çakışıyor")
        gorulen_sorular[no] = dosya
        for alan in _SORU_LISTELER:
            if not isinstance(s[alan], list) or not all(isinstance(x, str) for x in s[alan]):
                raise _hata(dosya, f"{yer}.{alan}", "metin listesi olmalı")
        for alan in _SORU_METINLER:
            if not isinstance(s[alan], str):
                raise _hata(dosya, f"{yer}.{alan}", "metin olmalı")
        for alan in ("soru", "neden"):
            if not s[alan].strip():
                raise _hata(dosya, f"{yer}.{alan}", "boş olamaz")
        if "varsa" in s and not isinstance(s["varsa"], bool):
            raise _hata(dosya, f"{yer}.varsa", "mantıksal (bool) olmalı")
        kosul = s["kosul"]
        if kosul is not None and not (
            isinstance(kosul, dict) and _dolu_metin(kosul.get("soru"))
            and isinstance(kosul.get("deger"), list) and bool(kosul["deger"])
        ):
            raise _hata(dosya, f"{yer}.kosul", 'null veya {"soru": "S-001", "deger": ["…"]} olmalı')
        for atif in s["maddeler"]:
            atif_denetle(atif, f"{yer}.maddeler")

    # ortak_sorular
    ortak = veri["ortak_sorular"]
    if not isinstance(ortak, dict):
        raise _hata(dosya, "ortak_sorular", "sözlük (dict) olmalı")
    for qno, atiflar in ortak.items():
        yer = f"ortak_sorular.{qno}"
        if not isinstance(qno, str) or not _SORU_NO_RE.fullmatch(qno):
            raise _hata(dosya, yer, "soru numarası S-001 biçiminde olmalı")
        if yerlesik_sorular and qno not in yerlesik_sorular:
            raise _hata(dosya, yer, f"'{qno}' yerleşik soru bankasında yok")
        if not isinstance(atiflar, list) or not all(isinstance(x, str) for x in atiflar):
            raise _hata(dosya, yer, "madde atfı ve belge kodu listesi olmalı")
        for atif in atiflar:
            if not re.fullmatch(rf"YS-{veri['kisaltma']}-[A-Z]{{2}}-\d{{2}}", atif):     # paketin kendi belge kodu
                atif_denetle(atif, yer)

    # risk
    risk = veri["risk"]
    if not isinstance(risk, dict):
        raise _hata(dosya, "risk", "nesne (dict) olmalı")
    if "yontem_belgesi" not in risk:
        raise _hata(dosya, "risk.yontem_belgesi", "zorunlu alan eksik")
    if risk["yontem_belgesi"] is not None and not _dolu_metin(risk["yontem_belgesi"]):
        raise _hata(dosya, "risk.yontem_belgesi", "boş olmayan metin veya null olmalı")
    etki = risk.get("etki_sutunlari")
    if not isinstance(etki, dict):
        raise _hata(dosya, "risk.etki_sutunlari", "sözlük (dict) olmalı")
    for baslik, metinler in etki.items():
        if not _dolu_metin(baslik) or not isinstance(metinler, list) or len(metinler) != 5 or not all(
            _dolu_metin(x) for x in metinler
        ):
            raise _hata(dosya, f"risk.etki_sutunlari.{baslik}", "5 boş olmayan metinden oluşan liste olmalı")

    # el_kitabi
    ek = veri["el_kitabi"]
    if not isinstance(ek, dict):
        raise _hata(dosya, "el_kitabi", "nesne (dict) olmalı")
    petekler = ek.get("petekler")
    if not isinstance(petekler, dict):
        raise _hata(dosya, "el_kitabi.petekler", "sözlük (dict) olmalı")
    for no, etiketler in petekler.items():
        yer_p = f"el_kitabi.petekler.{no}"
        if not _dolu_metin(no):
            raise _hata(dosya, yer_p, "madde numarası boş olamaz")
        if not any(n == no or n.startswith(no + ".") for n in madde_nolari):
            raise _hata(dosya, yer_p, f"'{no}' paketin maddelerinde yok")
        if not isinstance(etiketler, list) or len(etiketler) != 2 or not all(_dolu_metin(x) for x in etiketler):
            raise _hata(dosya, yer_p, "[tr, en] biçiminde 2 metin olmalı")
    if "yan" not in ek:
        raise _hata(dosya, "el_kitabi.yan", "zorunlu alan eksik")
    yan = ek["yan"]
    if yan is not None:
        if not isinstance(yan, dict):
            raise _hata(dosya, "el_kitabi.yan", "nesne (dict) veya null olmalı")
        for alan in ("ad", "gorsel"):
            deger = yan.get(alan)
            if not isinstance(deger, list) or len(deger) != 2 or not all(_dolu_metin(x) for x in deger):
                raise _hata(dosya, f"el_kitabi.yan.{alan}", "2 boş olmayan metin listesi olmalı")
        yer_xy = yan.get("yer")
        if not isinstance(yer_xy, list) or len(yer_xy) != 2 or not all(_sayi_mi(x) for x in yer_xy):
            raise _hata(dosya, "el_kitabi.yan.yer", "[x, y] biçiminde 2 sayı olmalı")

    # surdurme
    surdurme = veri["surdurme"]
    if not isinstance(surdurme, dict):
        raise _hata(dosya, "surdurme", "nesne (dict) olmalı")
    sozcukler = surdurme.get("sozcukler")
    if not isinstance(sozcukler, list) or not all(_dolu_metin(x) for x in sozcukler):
        raise _hata(dosya, "surdurme.sozcukler", "boş olmayan metin listesi olmalı")
    esleme = surdurme.get("esleme")
    if not isinstance(esleme, dict):
        raise _hata(dosya, "surdurme.esleme", "nesne (dict) olmalı")
    for alan in ("dof", "tetkik_programi", "tetkik_programi_notu"):
        if alan not in esleme:
            raise _hata(dosya, f"surdurme.esleme.{alan}", "zorunlu alan eksik")
    _esleme_formu_denetle(dosya, "surdurme.esleme.dof", esleme["dof"])
    _esleme_formu_denetle(dosya, "surdurme.esleme.tetkik_programi", esleme["tetkik_programi"])
    if not isinstance(esleme["tetkik_programi_notu"], str):
        raise _hata(dosya, "surdurme.esleme.tetkik_programi_notu", "metin olmalı")

    # egitim_birlesir ve tetkik_programi
    if not isinstance(veri["egitim_birlesir"], bool):
        raise _hata(dosya, "egitim_birlesir", "mantıksal (bool) olmalı")
    if veri["tetkik_programi"] is not None and not _dolu_metin(veri["tetkik_programi"]):
        raise _hata(dosya, "tetkik_programi", "boş olmayan metin veya null olmalı")

    # taslak_ekleri
    taslak_ekleri = veri["taslak_ekleri"]
    if not isinstance(taslak_ekleri, list):
        raise _hata(dosya, "taslak_ekleri", "liste olmalı")
    for i, item in enumerate(taslak_ekleri):
        yer = f"taslak_ekleri[{i}]"
        if not isinstance(item, dict):
            raise _hata(dosya, yer, "nesne (dict) olmalı")
        for alan in ("dosya", "yol"):
            if alan not in item or not _dolu_metin(item[alan]):
                raise _hata(dosya, f"{yer}.{alan}", "boş olmayan metin olmalı")
        if "oge" not in item:
            raise _hata(dosya, f"{yer}.oge", "zorunlu alan eksik")
        if item["dosya"] == "ortak" and item["yol"].startswith("standart_maddeleri.") and isinstance(item["oge"], dict):
            madde_listesi = item["oge"].get(kod)
            if isinstance(madde_listesi, list):
                for m_no in madde_listesi:
                    if not isinstance(m_no, str) or not any(n == m_no or n.startswith(m_no + ".") for n in madde_nolari):
                        raise _hata(dosya, f"{yer}.oge", f"'{m_no}' paketin maddelerinde yok")

    # tetkik_sorulari
    ts = veri["tetkik_sorulari"]
    if not isinstance(ts, dict) or not all(_dolu_metin(k) and _dolu_metin(v) for k, v in ts.items()):
        raise _hata(dosya, "tetkik_sorulari", "boş olmayan metin sözlüğü olmalı")

    # eski_surumler
    eski = veri["eski_surumler"]
    if not isinstance(eski, list):
        raise _hata(dosya, "eski_surumler", "liste olmalı")
    for i, cift in enumerate(eski):
        yer = f"eski_surumler[{i}]"
        if not isinstance(cift, list) or len(cift) != 2 or not all(_dolu_metin(x) for x in cift):
            raise _hata(dosya, yer, "[etiket, desen] biçiminde 2 metin olmalı")
        try:
            re.compile(cift[1])
        except re.error as exc:
            raise _hata(dosya, yer, f"geçersiz düzenli ifade: {exc}") from exc

    # dil
    dil = veri["dil"]
    if not isinstance(dil, dict) or not all(_dolu_metin(k) and _dolu_metin(v) for k, v in dil.items()):
        raise _hata(dosya, "dil", "boş olmayan metin sözlüğü olmalı")

    return veri


@functools.lru_cache(maxsize=1)
def _yukle() -> tuple[dict[str, Any], ...]:
    if not KLASOR.is_dir():
        return ()
    yerlesik_sorular = _yerlesik_sorular()
    gorulen_kodlar: dict[str, str] = {}
    gorulen_kisaltmalar: dict[str, str] = {}
    gorulen_sorular: dict[str, str] = {}
    sonuc = [
        _paketi_dogrula(yol, yerlesik_sorular, gorulen_kodlar, gorulen_kisaltmalar, gorulen_sorular)
        for yol in sorted(KLASOR.glob("*.json"))
        if yol.is_file()
    ]
    return tuple(sonuc)


def paketler() -> list[dict[str, Any]]:
    """Yuklenmis ve dogrulanmis standart paketleri (dosya adi sirasiyla)."""
    return copy.deepcopy(list(_yukle()))


def tablo(alan: str) -> dict[str, Any]:
    """{kod: paket[alan]} — bilinen alan adi icin paketlerden derlenen sozluk."""
    if alan not in _ZORUNLU_ALANLAR:
        raise KeyError(f"bilinmeyen standart paketi alanı: {alan}")
    return {p["kod"]: copy.deepcopy(p[alan]) for p in _yukle()}
