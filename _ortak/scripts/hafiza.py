#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
hafiza.py — Proje hafiza cekirdegi (00_HAFIZA/proje_profili.json).

Her musteri firma bir proje klasorudur; 00_HAFIZA/proje_profili.json projenin
tek dogru kaynagidir. Faz 1 cekirdek semayi yonetir; bilinmeyen anahtarlar
(Faz 2 genislemeleri) okuma ve dogrulama sirasinda korunur.

Kullanim:
    python hafiza.py olustur <klasor> --unvan "Firma A.S." --standart iso-27001 [--standart iso-22301]
    python hafiza.py dogrula <profil>
    python hafiza.py olcek <profil>
    python hafiza.py sozluk <profil> [--json <cikti>]

Cikis kodlari:
    0  gecti
    1  kullanim hatasi
    2  dogrulama / bloker hatasi
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Any

SEMA_SURUM = "1"
GECERLI_OLCEKLER = ("mikro", "kobi", "kurumsal")
GECERLI_SABLON_MODLARI = ("karma", "birebir")
GECERLI_OSINT_DURUMLARI = ("yok", "atlandi", "tamam")

KISI_ONEKLERI = ("bay ", "bayan ", "sn. ", "sayın ")

UNVAN_ANAHTAR_KELIMELER = frozenset({
    "müdür", "müdürü",
    "yönetici", "yöneticisi",
    "sorumlu", "sorumlusu",
    "uzman", "uzmanı",
    "şef", "şefi",
    "direktör", "direktörü",
    "başkan", "başkanı",
    "koordinatör", "koordinatörü",
    "temsilci", "temsilcisi",
    "mühendis", "mühendisi",
    "hekim", "hekimi",
    "genel",
    "kurul", "kurulu",
    "ekip", "ekibi",
    "birim", "birimi",
    "lider", "lideri",
    "analist", "analisti",
    "sahibi",
    "ortak",
    "yetkili", "yetkilisi",
    "danışman", "danışmanı",
    "asistan", "asistanı",
    "operatör", "operatörü",
    "teknisyen", "teknisyeni",
})


def _tr_lower(metin: str) -> str:
    """Turkce I/i/İ/ı donusumunu dogru yapan kucuk harf cevirici."""
    return metin.replace("I\u0307", "i").replace("İ", "i").replace("I", "ı").lower()


def _tam_sayi_mi(deger: Any) -> bool:
    return isinstance(deger, int) and not isinstance(deger, bool)


def _kisi_adi_mi(unvan: str) -> bool:
    """roller[].unvan icinde kisi adi kalibini tespit eder (dusuk yanlis alarm)."""
    normal = re.sub(r"\s+", " ", unvan.strip())
    if not normal:
        return False
    kucuk = _tr_lower(normal)
    if any(kucuk.startswith(onek) for onek in KISI_ONEKLERI):
        return True
    kelimeler = normal.split(" ")
    if len(kelimeler) in (2, 3) and all(k and k[0].isupper() for k in kelimeler):
        temiz = [_tr_lower(k.strip(".,;:()/-")) for k in kelimeler]
        if not any(k in UNVAN_ANAHTAR_KELIMELER for k in temiz):
            return True
    return False


def profil_yaz(yol: str | os.PathLike[str], p: dict[str, Any]) -> str:
    """Profili UTF-8 (BOM'suz, ensure_ascii=False, 2 bosluk girinti) yazar."""
    hedef = os.fspath(yol)
    ust = os.path.dirname(hedef)
    if ust:
        os.makedirs(ust, exist_ok=True)
    with open(hedef, "w", encoding="utf-8", newline="\n") as f:
        json.dump(p, f, ensure_ascii=False, indent=2)
        f.write("\n")
    return hedef


def profil_olustur(
    klasor: str | os.PathLike[str],
    unvan: str,
    standartlar: list[str],
) -> str:
    """<klasor>/00_HAFIZA/proje_profili.json dosyasini olusturur (varsa FileExistsError)."""
    hafiza_klasor = os.path.join(os.fspath(klasor), "00_HAFIZA")
    hedef = os.path.join(hafiza_klasor, "proje_profili.json")
    os.makedirs(hafiza_klasor, exist_ok=True)

    profil: dict[str, Any] = {
        "sema_surum": SEMA_SURUM,
        "firma": {
            "unvan": unvan,
            "kisa_ad": "",
            "nace": "",
            "tehlike_sinifi": "",
            "calisan_sayisi": 0,
            "lokasyonlar": [],
            "regule": False,
            "regule_aciklama": "",
        },
        "olcek": None,
        "standartlar": [
            {"kod": kod, "surum": "", "durum": "planlandi"}
            for kod in standartlar
        ],
        "kapsam": {
            "metin": "",
            "onay_tarihi": None,
        },
        "kurumsal_kimlik": {
            "logo": None,
            "logo_yok_onayi": False,
            "sablon": None,
            "sablon_modu": "karma",
        },
        "roller": [],
        "sistemler": [],
        "dokumanlar": [],
        "onaylar": {
            "plan": None,
        },
        "osint": {
            "durum": "yok",
            "rapor": None,
        },
    }

    with open(hedef, "x", encoding="utf-8", newline="\n") as f:
        json.dump(profil, f, ensure_ascii=False, indent=2)
        f.write("\n")
    return hedef


def profil_oku(yol: str | os.PathLike[str]) -> dict[str, Any]:
    """Profili UTF-8 (BOM toleransli) olarak okur; bilinmeyen anahtarlari korur."""
    hedef = os.fspath(yol)
    with open(hedef, "r", encoding="utf-8-sig") as f:
        veri = json.load(f)
    if not isinstance(veri, dict):
        raise ValueError("Profil JSON kökü nesne (dict) olmalı")
    return veri


def profil_dogrula(p: dict[str, Any]) -> list[str]:
    """Profili cekirdek semaya gore dogrular; Turkce hata listesi doner."""
    if not isinstance(p, dict):
        return ["profil: nesne (dict) olmalı"]

    hatalar: list[str] = []

    # sema_surum (zorunlu)
    sema = p.get("sema_surum")
    if sema is None or (isinstance(sema, str) and not sema.strip()):
        hatalar.append("sema_surum: zorunlu alan eksik")
    elif not isinstance(sema, str):
        hatalar.append("sema_surum: metin (str) olmalı")

    # firma (zorunlu)
    firma = p.get("firma")
    if firma is None:
        hatalar.append("firma.unvan: zorunlu alan eksik")
    elif not isinstance(firma, dict):
        hatalar.append("firma: nesne (dict) olmalı")
    else:
        unvan = firma.get("unvan")
        if unvan is None or (isinstance(unvan, str) and not unvan.strip()):
            hatalar.append("firma.unvan: zorunlu alan eksik")
        elif not isinstance(unvan, str):
            hatalar.append("firma.unvan: metin (str) olmalı")

        for alan in ("kisa_ad", "nace", "tehlike_sinifi", "regule_aciklama"):
            if alan in firma and firma[alan] is not None and not isinstance(firma[alan], str):
                hatalar.append(f"firma.{alan}: metin (str) olmalı")

        if "calisan_sayisi" in firma and firma["calisan_sayisi"] is not None:
            cs = firma["calisan_sayisi"]
            if not _tam_sayi_mi(cs):
                hatalar.append("firma.calisan_sayisi: tam sayı olmalı")
            elif cs < 0:
                hatalar.append("firma.calisan_sayisi: negatif olamaz")

        if "lokasyonlar" in firma and firma["lokasyonlar"] is not None:
            loklar = firma["lokasyonlar"]
            if not isinstance(loklar, list):
                hatalar.append("firma.lokasyonlar: liste olmalı")
            else:
                for i, lok in enumerate(loklar):
                    if not isinstance(lok, str):
                        hatalar.append(f"firma.lokasyonlar[{i}]: metin (str) olmalı")

        if "regule" in firma and firma["regule"] is not None:
            if not isinstance(firma["regule"], bool):
                hatalar.append("firma.regule: mantıksal (bool) olmalı")

    # olcek (null veya mikro|kobi|kurumsal)
    if "olcek" in p and p["olcek"] is not None:
        olcek = p["olcek"]
        if not isinstance(olcek, str) or olcek not in GECERLI_OLCEKLER:
            hatalar.append("olcek: null veya 'mikro', 'kobi', 'kurumsal' değerlerinden biri olmalı")

    # standartlar (zorunlu, >= 1)
    standartlar = p.get("standartlar")
    if standartlar is None:
        hatalar.append("standartlar: zorunlu alan eksik")
    elif not isinstance(standartlar, list):
        hatalar.append("standartlar: liste olmalı")
    elif len(standartlar) == 0:
        hatalar.append("standartlar: en az 1 standart girilmeli")
    else:
        for i, st in enumerate(standartlar):
            if not isinstance(st, dict):
                hatalar.append(f"standartlar[{i}]: nesne (dict) olmalı")
                continue
            kod = st.get("kod")
            if kod is None or (isinstance(kod, str) and not kod.strip()):
                hatalar.append(f"standartlar[{i}].kod: zorunlu alan eksik")
            elif not isinstance(kod, str):
                hatalar.append(f"standartlar[{i}].kod: metin (str) olmalı")
            for alan in ("surum", "durum"):
                if alan in st and st[alan] is not None and not isinstance(st[alan], str):
                    hatalar.append(f"standartlar[{i}].{alan}: metin (str) olmalı")

    # kapsam
    if "kapsam" in p and p["kapsam"] is not None:
        kapsam = p["kapsam"]
        if not isinstance(kapsam, dict):
            hatalar.append("kapsam: nesne (dict) olmalı")
        else:
            if "metin" in kapsam and kapsam["metin"] is not None and not isinstance(kapsam["metin"], str):
                hatalar.append("kapsam.metin: metin (str) olmalı")
            if "onay_tarihi" in kapsam and kapsam["onay_tarihi"] is not None and not isinstance(kapsam["onay_tarihi"], str):
                hatalar.append("kapsam.onay_tarihi: metin (str) veya null olmalı")

    # kurumsal_kimlik
    if "kurumsal_kimlik" in p and p["kurumsal_kimlik"] is not None:
        kk = p["kurumsal_kimlik"]
        if not isinstance(kk, dict):
            hatalar.append("kurumsal_kimlik: nesne (dict) olmalı")
        else:
            if "logo" in kk and kk["logo"] is not None and not isinstance(kk["logo"], str):
                hatalar.append("kurumsal_kimlik.logo: metin (str) veya null olmalı")
            if "logo_yok_onayi" in kk and kk["logo_yok_onayi"] is not None and not isinstance(kk["logo_yok_onayi"], bool):
                hatalar.append("kurumsal_kimlik.logo_yok_onayi: mantıksal (bool) olmalı")
            if "sablon" in kk and kk["sablon"] is not None and not isinstance(kk["sablon"], str):
                hatalar.append("kurumsal_kimlik.sablon: metin (str) veya null olmalı")
            if "sablon_modu" in kk and kk["sablon_modu"] is not None:
                mod = kk["sablon_modu"]
                if not isinstance(mod, str) or mod not in GECERLI_SABLON_MODLARI:
                    hatalar.append("kurumsal_kimlik.sablon_modu: 'karma' veya 'birebir' olmalı")

    # roller (kisi adi kontrolu dahil)
    if "roller" in p and p["roller"] is not None:
        roller = p["roller"]
        if not isinstance(roller, list):
            hatalar.append("roller: liste olmalı")
        else:
            for i, rol in enumerate(roller):
                if not isinstance(rol, dict):
                    hatalar.append(f"roller[{i}]: nesne (dict) olmalı")
                    continue
                rol_unvan = rol.get("unvan")
                if rol_unvan is None or (isinstance(rol_unvan, str) and not rol_unvan.strip()):
                    hatalar.append(f"roller[{i}].unvan: zorunlu alan eksik")
                elif not isinstance(rol_unvan, str):
                    hatalar.append(f"roller[{i}].unvan: metin (str) olmalı")
                elif _kisi_adi_mi(rol_unvan):
                    hatalar.append(
                        f"roller: kişi adı yazılmaz, unvan yazın (roller[{i}].unvan='{rol_unvan.strip()}')"
                    )
                if "sorumluluk" in rol and rol["sorumluluk"] is not None and not isinstance(rol["sorumluluk"], str):
                    hatalar.append(f"roller[{i}].sorumluluk: metin (str) olmalı")

    # sistemler
    if "sistemler" in p and p["sistemler"] is not None:
        sistemler = p["sistemler"]
        if not isinstance(sistemler, list):
            hatalar.append("sistemler: liste olmalı")
        else:
            for i, sis in enumerate(sistemler):
                if not isinstance(sis, dict):
                    hatalar.append(f"sistemler[{i}]: nesne (dict) olmalı")
                    continue
                for alan in ("ad", "tur"):
                    if alan in sis and sis[alan] is not None and not isinstance(sis[alan], str):
                        hatalar.append(f"sistemler[{i}].{alan}: metin (str) olmalı")

    # dokumanlar
    if "dokumanlar" in p and p["dokumanlar"] is not None:
        dokumanlar = p["dokumanlar"]
        if not isinstance(dokumanlar, list):
            hatalar.append("dokumanlar: liste olmalı")
        else:
            for i, dok in enumerate(dokumanlar):
                if not isinstance(dok, dict):
                    hatalar.append(f"dokumanlar[{i}]: nesne (dict) olmalı")
                    continue
                for alan in ("kod", "ad", "tur", "rev", "durum"):
                    if alan in dok and dok[alan] is not None and not isinstance(dok[alan], str):
                        hatalar.append(f"dokumanlar[{i}].{alan}: metin (str) olmalı")

    # onaylar
    if "onaylar" in p and p["onaylar"] is not None:
        onaylar = p["onaylar"]
        if not isinstance(onaylar, dict):
            hatalar.append("onaylar: nesne (dict) olmalı")
        else:
            if "plan" in onaylar and onaylar["plan"] is not None and not isinstance(onaylar["plan"], str):
                hatalar.append("onaylar.plan: metin (str) veya null olmalı")

    # osint
    if "osint" in p and p["osint"] is not None:
        osint = p["osint"]
        if not isinstance(osint, dict):
            hatalar.append("osint: nesne (dict) olmalı")
        else:
            if "durum" in osint and osint["durum"] is not None:
                durum = osint["durum"]
                if not isinstance(durum, str) or durum not in GECERLI_OSINT_DURUMLARI:
                    hatalar.append("osint.durum: 'yok', 'atlandi' veya 'tamam' olmalı")
            if "rapor" in osint and osint["rapor"] is not None and not isinstance(osint["rapor"], str):
                hatalar.append("osint.rapor: metin (str) veya null olmalı")

    return hatalar


def olcek_hesapla(p: dict[str, Any]) -> str:
    """Global olcek kuralini uygular; p['olcek'] doluysa danisman secimini doner."""
    gecersiz_kilan = p.get("olcek")
    if isinstance(gecersiz_kilan, str) and gecersiz_kilan.strip():
        return gecersiz_kilan.strip()

    firma = p.get("firma")
    if firma is None:
        firma = {}
    if not isinstance(firma, dict):
        raise ValueError("firma: nesne (dict) olmalı")

    calisan = firma.get("calisan_sayisi", 0)
    if calisan is None:
        calisan = 0
    if not _tam_sayi_mi(calisan):
        raise ValueError("firma.calisan_sayisi: tam sayı olmalı")

    regule = firma.get("regule", False)
    if regule is None:
        regule = False
    if not isinstance(regule, bool):
        raise ValueError("firma.regule: mantıksal (bool) olmalı")

    tehlike = firma.get("tehlike_sinifi")
    if tehlike is None:
        tehlike = ""
    if not isinstance(tehlike, str):
        raise ValueError("firma.tehlike_sinifi: metin (str) olmalı")

    if regule or _tr_lower(tehlike.strip()) == "çok tehlikeli" or calisan >= 100:
        return "kurumsal"
    if calisan >= 20:
        return "kobi"
    return "mikro"


def sozluk_uret(p: dict[str, Any]) -> dict[str, Any]:
    """Tutarlilik taramasi (Gorev 8) icin terim sozlugu uretir."""
    firma = p.get("firma") if isinstance(p.get("firma"), dict) else {}
    kapsam = p.get("kapsam") if isinstance(p.get("kapsam"), dict) else {}

    unvan = firma.get("unvan") if isinstance(firma.get("unvan"), str) else ""
    kapsam_metni = kapsam.get("metin") if isinstance(kapsam.get("metin"), str) else ""

    terimler: list[str] = []
    gorulen: set[str] = set()

    def _ekle(deger: Any) -> None:
        if isinstance(deger, str):
            temiz = deger.strip()
            if temiz and temiz not in gorulen:
                gorulen.add(temiz)
                terimler.append(temiz)

    for rol in p.get("roller") or []:
        if isinstance(rol, dict):
            _ekle(rol.get("unvan"))

    for sis in p.get("sistemler") or []:
        if isinstance(sis, dict):
            _ekle(sis.get("ad"))

    for lok in firma.get("lokasyonlar") or []:
        _ekle(lok)

    _ekle(firma.get("kisa_ad"))

    return {
        "unvan": unvan,
        "unvan_varyantlari": [],
        "kapsam_metni": kapsam_metni,
        "terimler": terimler,
    }


def _utf8_konsol() -> None:
    for akis in (sys.stdout, sys.stderr):
        if hasattr(akis, "reconfigure"):
            try:
                akis.reconfigure(encoding="utf-8")
            except Exception:
                pass


class _ArgParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        print(f"HATA: {message}", file=sys.stderr)
        raise SystemExit(1)


def _arg_parser() -> _ArgParser:
    ap = _ArgParser(prog="hafiza.py", description="Proje hafiza profili (proje_profili.json) araci")
    alt = ap.add_subparsers(dest="komut", required=True)

    p_olustur = alt.add_parser("olustur", help="Yeni proje_profili.json olusturur")
    p_olustur.add_argument("klasor", help="Proje kok klasoru")
    p_olustur.add_argument("--unvan", required=True, help="Kurulus tam unvani")
    p_olustur.add_argument(
        "--standart",
        action="append",
        required=True,
        dest="standartlar",
        help="Standart kodu (birden fazla kez verilebilir, or. --standart iso-27001)",
    )

    p_dogrula = alt.add_parser("dogrula", help="Profili semaya gore dogrular")
    p_dogrula.add_argument("profil", help="proje_profili.json dosya yolu")

    p_olcek = alt.add_parser("olcek", help="Profilin olcek sinifini hesaplar")
    p_olcek.add_argument("profil", help="proje_profili.json dosya yolu")

    p_sozluk = alt.add_parser("sozluk", help="Tutarlilik taramasi icin terim sozlugu uretir")
    p_sozluk.add_argument("profil", help="proje_profili.json dosya yolu")
    p_sozluk.add_argument("--json", dest="json_cikti", default=None, help="Cikti JSON dosya yolu")

    return ap


def main(argv: list[str] | None = None) -> int:
    _utf8_konsol()
    try:
        args = _arg_parser().parse_args(argv)

        if args.komut == "olustur":
            yol = profil_olustur(args.klasor, args.unvan, args.standartlar)
            print(yol)
            return 0

        if args.komut == "dogrula":
            p = profil_oku(args.profil)
            hatalar = profil_dogrula(p)
            if hatalar:
                for h in hatalar:
                    print(f"HATA: {h}", file=sys.stderr)
                return 2
            print("OK: Profil geçerli.")
            return 0

        if args.komut == "olcek":
            p = profil_oku(args.profil)
            print(olcek_hesapla(p))
            return 0

        if args.komut == "sozluk":
            p = profil_oku(args.profil)
            sozluk = sozluk_uret(p)
            metin = json.dumps(sozluk, ensure_ascii=False, indent=2) + "\n"
            if args.json_cikti:
                ust = os.path.dirname(args.json_cikti)
                if ust:
                    os.makedirs(ust, exist_ok=True)
                with open(args.json_cikti, "w", encoding="utf-8", newline="\n") as f:
                    f.write(metin)
                print(args.json_cikti)
            else:
                sys.stdout.write(metin)
            return 0

        print(f"HATA: Bilinmeyen komut: {args.komut}", file=sys.stderr)
        return 1
    except SystemExit:
        raise
    except FileNotFoundError as exc:
        print(f"HATA: Dosya bulunamadı: {exc.filename or exc}", file=sys.stderr)
        return 2
    except FileExistsError as exc:
        print(f"HATA: Dosya zaten mevcut: {exc.filename or exc}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as exc:
        print(f"HATA: Geçersiz JSON (satır {exc.lineno}, sütun {exc.colno}): {exc.msg}", file=sys.stderr)
        return 2
    except UnicodeDecodeError as exc:
        print(f"HATA: Dosya UTF-8 olarak okunamadı: {exc}", file=sys.stderr)
        return 2
    except ValueError as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"HATA: Dosya hatası: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:
        print(f"HATA: Beklenmeyen hata: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
