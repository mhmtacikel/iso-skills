#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
kapi.py — K1–K4 kapilari (deterministik, platform bagimsiz).

Kapi gecmeden sonraki adima gecilmez. Her kapi bir ret nedeni listesi doner;
bos liste = kapi gecti.

    On bilgi kaydi (00_HAFIZA/on_bilgi.json) olan projede K1 baslangic asamasinin, K2 butun
    temel sorularin cevaplanmasini ister; K3 bilgi bekleyen dokumanin kaynagini reddeder.

    K1  profil gecerli; logo dosyasi var VEYA logo_yok_onayi; osint.durum tamam/atlandi
    K2  kapsam.metin, kapsam.onay_tarihi ve onaylar.plan gecerli; dokumanlar >= 1;
        surec kaydi varsa surecler gecerli (sahip, KPI) ve karsiliksiz madde yok
    K3  kaynak klasoru belge_dogrula.dogrula_klasor ile hatasiz (uyari: teyitsiz risk adayi forma gecmis)
    K4  tutarlilik taramasinda bloker = 0 ve <set>/_denetim/DENETIM_SONUCU.json
        mevcut, karar == "GECTI", sert_ret == []; surec kaydi varsa madde matrisinin
        atif verdigi dokuman ve bolumler sette

Kullanim:
    python kapi.py {K1,K2,K3,K4} --profil <proje_profili.json> [--kaynak <klasor>] [--set <klasor>]

    K1, K2 : --profil
    K3     : --kaynak [--profil]  (profil varsa dil ayari okunur)
    K4     : --profil ve --set

Cikis kodlari:
    0  kapi gecti
    2  kapi reddedildi (her ret nedeni ayri satir: "RET: ...", stderr)
    1  kullanim hatasi ("HATA: ...", stderr)
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

_BU_KLASOR = os.path.dirname(os.path.abspath(__file__))
if _BU_KLASOR not in sys.path:
    sys.path.insert(0, _BU_KLASOR)

import belge_dogrula  # noqa: E402
import hafiza  # noqa: E402
import madde_matrisi  # noqa: E402
import risk_aday  # noqa: E402
import revizyon  # noqa: E402
import surec  # noqa: E402
import taslak  # noqa: E402
import tutarlilik_tarama  # noqa: E402
import ys_dil  # noqa: E402

KAPILAR = ("K1", "K2", "K3", "K4")
DENETIM_KLASORU = "_denetim"
DENETIM_SONUCU_DOSYASI = "DENETIM_SONUCU.json"
GECERLI_KARARLAR = ("GECTI", "KALDI")
GECERLI_DENETCILER = ("alt-ajan", "ayri-oturum")
GECERLI_ASAMA_SONUCLARI = ("E", "H")
GECERLI_ASAMA1_SONUCLARI = GECERLI_ASAMA_SONUCLARI
GECERLI_ONEMLER = ("yuksek", "orta", "dusuk")
_TARIH_ISO_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _dolu_metin(deger: Any) -> bool:
    return isinstance(deger, str) and bool(deger.strip())


def _gecerli_iso_tarih(deger: Any) -> bool:
    if not isinstance(deger, str):
        return False
    temiz = deger.strip()
    if not _TARIH_ISO_RE.fullmatch(temiz):
        return False
    try:
        datetime.date.fromisoformat(temiz)
    except ValueError:
        return False
    return True


def _sozluk_al(deger: Any) -> dict[str, Any]:
    return deger if isinstance(deger, dict) else {}


proje_koku = hafiza.proje_koku


# ---------------------------------------------------------------- on bilgi


def on_bilgi_denetimi(kok: str | os.PathLike[str] | None, islev: str) -> Any:
    """on_bilgi.<islev>(kok). Proje koku veya on bilgi kaydi yoksa None, okunamazsa ValueError."""
    if not kok or not os.path.isfile(os.path.join(os.fspath(kok), "00_HAFIZA", "on_bilgi.json")):
        return None
    try:
        import on_bilgi          # kaydi olmayan projede form bagimliliklari gerekmesin
        return getattr(on_bilgi, islev)(kok)
    except Exception as exc:     # kapi cokmesin
        raise ValueError(str(exc)) from exc


def bekleyen_belgeler(kok: str | os.PathLike[str] | None) -> dict[str, list[str]]:
    """{dokuman kodu (tireli): [cevapsiz soru]}; on bilgi kaydi yoksa bos."""
    bekleyen = on_bilgi_denetimi(kok, "bekleyen_dokumanlar") or {}
    return {k.replace(".", "-"): v for k, v in bekleyen.items()}


def _temel_eksikler(kok: str | os.PathLike[str] | None, asama: str | None = None) -> list[str]:
    try:
        eksik = on_bilgi_denetimi(kok, "eksikler")
    except ValueError as exc:
        return [f"ön bilgi kaydı okunamadı: {exc}"]
    return [f"ön bilgi: temel soru açık, {x['no']}: {x['soru']}"
            for x in (eksik or {}).get("temel", []) if asama in (None, x["asama"])]


# ---------------------------------------------------------------- K1


def kapi_k1(profil: dict[str, Any], proje_koku: str | os.PathLike[str] | None = None) -> list[str]:
    """K1: profil gecerli; logo var veya logo_yok_onayi; osint.durum tamam/atlandi.

    Goreli logo yolu proje_koku'nden (verilmediyse calisma klasorunden) cozulur.
    """
    if not isinstance(profil, dict):
        return ["profil: nesne (dict) olmalı"]

    ret: list[str] = []

    for h in hafiza.profil_dogrula(profil):
        ret.append(f"profil geçersiz: {h}")

    kk = _sozluk_al(profil.get("kurumsal_kimlik"))
    logo = kk.get("logo")
    onay = kk.get("logo_yok_onayi") is True

    logo_yol = hafiza.profil_yolu_coz(logo, proje_koku)
    logo_var = bool(logo_yol and os.path.isfile(logo_yol))

    if not logo_var and not onay:
        if _dolu_metin(logo):
            ret.append(
                f"kurumsal_kimlik.logo: dosya bulunamadı ('{logo.strip()}') "
                "ve logo_yok_onayi onaylanmamış"
            )
        else:
            ret.append(
                "kurumsal_kimlik.logo: logo dosyası yok ve logo_yok_onayi onaylanmamış "
                "(logo ekleyin veya kullanıcıdan 'logo yok' onayı alın)"
            )

    osint = _sozluk_al(profil.get("osint"))
    durum = osint.get("durum")
    if durum not in ("tamam", "atlandi"):
        ret.append(
            f"osint.durum: 'tamam' veya 'atlandi' olmalı (mevcut: {durum!r}); "
            "OSINT adımı tamamlanmadan veya bilinçli atlanmadan K1 geçilmez"
        )

    return ret + _temel_eksikler(proje_koku, "baslangic")


# ---------------------------------------------------------------- K2


def _kapsama(profil: dict[str, Any], proje_koku: str | os.PathLike[str] | None
             ) -> tuple[list[dict[str, Any]], list[str]]:
    """(madde matrisi, ret nedenleri). Surec kaydi olmayan eski projede ikisi de bostur."""
    if not profil.get("surecler"):
        return [], []
    try:
        matris = madde_matrisi.matris_kur(profil, surec.surecleri_yukle(proje_koku or ".", profil))
    except ValueError as exc:
        return [], [f"madde karşılama: {x}" for x in str(exc).splitlines()]
    return matris, [f"madde karşılama: {x}" for x in madde_matrisi.karsiliksizlar(matris)]


def kapi_uyarilari(kapi: str, profil: dict[str, Any],
                   proje_koku: str | os.PathLike[str] | None = None) -> list[str]:
    """Kapiyi durdurmayan uyarilar."""
    if kapi == "K3" and proje_koku:
        return risk_aday.uyarilar(proje_koku)
    ret = []
    if kapi in ("K2", "K4") and not profil.get("surecler"):
        ret.append("süreç kaydı yok; süreç ve madde karşılama denetimi yapılmadı")
    if kapi == "K2":
        ret += _plan_adi_uyarilari(profil)
    if kapi in ("K1", "K2") and proje_koku:
        ret += _on_bilgi_uyarilari(kapi, profil, proje_koku)
    return ret


def _on_bilgi_uyarilari(kapi: str, profil: dict[str, Any], kok: str | os.PathLike[str]) -> list[str]:
    """Kayit yoksa denetim yapilmadigini, K2'de planda olup bilgi bekleyen dokumanlari bildirir."""
    if not os.path.isfile(os.path.join(os.fspath(kok), "00_HAFIZA", "on_bilgi.json")):
        return ["ön bilgi kaydı yok; soru denetimi yapılmadı"]
    if kapi != "K2":
        return []
    try:
        bekleyen = bekleyen_belgeler(kok)
    except ValueError:
        return []          # okunamayan kayit ret nedenidir
    planli = [str(d.get("kod", "")).replace(".", "-")
              for d in profil.get("dokumanlar") or [] if isinstance(d, dict)]
    return [f"dokumanlar: {kod} bilgi bekliyor, yazılıp basılamaz (cevapsız soru: {', '.join(bekleyen[kod])})"
            for kod in dict.fromkeys(planli) if kod in bekleyen]


def _plan_adi_uyarilari(profil: dict[str, Any]) -> list[str]:
    """Dokuman planinda YS-LS-03'un adi setin standartlarina uymuyorsa uyarir."""
    beklenen = madde_matrisi.belge_adi(x.get("kod") for x in profil.get("standartlar") or [] if isinstance(x, dict))
    return [f"dokumanlar: {madde_matrisi.KOD} adı '{beklenen}' olmalı (planda '{d.get('ad', '')}')"
            for d in profil.get("dokumanlar") or []
            if isinstance(d, dict) and str(d.get("kod", "")).replace(".", "-") == madde_matrisi.KOD
            and ys_dil.profil_dili(profil)[0] == "tr" and d.get("ad") != beklenen]


def kapi_k2(profil: dict[str, Any], proje_koku: str | os.PathLike[str] | None = None) -> list[str]:
    """K2: profil gecerli; kapsam.metin dolu, kapsam.onay_tarihi ve onaylar.plan
    gecerli ISO tarih (YYYY-AA-GG); dokumanlar >= 1; surecler ve madde karsilamasi tam."""
    if not isinstance(profil, dict):
        return ["profil: nesne (dict) olmalı"]

    ret: list[str] = []

    for h in hafiza.profil_dogrula(profil):
        ret.append(f"profil geçersiz: {h}")

    kapsam = _sozluk_al(profil.get("kapsam"))
    if not _dolu_metin(kapsam.get("metin")):
        ret.append("kapsam.metin: boş; onaylı kapsam metni yazılmadan K2 geçilmez")

    onay_tarihi = kapsam.get("onay_tarihi")
    if not _dolu_metin(onay_tarihi):
        ret.append("kapsam.onay_tarihi: boş; kapsam kullanıcı tarafından onaylanmamış")
    elif not _gecerli_iso_tarih(onay_tarihi):
        ret.append(
            f"kapsam.onay_tarihi: YYYY-AA-GG biçiminde geçerli tarih olmalı "
            f"(mevcut: {onay_tarihi!r})"
        )

    plan_tarihi = _sozluk_al(profil.get("onaylar")).get("plan")
    if not _dolu_metin(plan_tarihi):
        ret.append("onaylar.plan: boş; doküman planı kullanıcı tarafından onaylanmamış")
    elif not _gecerli_iso_tarih(plan_tarihi):
        ret.append(
            f"onaylar.plan: YYYY-AA-GG biçiminde geçerli tarih olmalı "
            f"(mevcut: {plan_tarihi!r})"
        )

    dokumanlar = profil.get("dokumanlar")
    if not isinstance(dokumanlar, list) or len(dokumanlar) < 1:
        ret.append("dokumanlar: en az 1 doküman planlanmış olmalı")

    if proje_koku:
        kayit_yolu = os.path.join(os.fspath(proje_koku), "00_HAFIZA", "mevcut_belgeler.json")
        if os.path.isfile(kayit_yolu):
            try:
                ret += revizyon.k2_hatalari(profil, proje_koku)
            except (ValueError, OSError) as exc:
                ret.append(f"revizyon denetimi çalıştırılamadı: {exc}")

    if not any(x.startswith("profil geçersiz") for x in ret):
        ret += _kapsama(profil, proje_koku)[1]
    return ret + _temel_eksikler(proje_koku)


# ---------------------------------------------------------------- K3


def kapi_k3(kaynak_klasoru: str | os.PathLike[str],
            profil: dict[str, Any] | None = None) -> list[str]:
    """K3: kaynak klasoru belge_dogrula.dogrula_klasor ile hatasiz (dil profilden)."""
    klasor = os.fspath(kaynak_klasoru)
    if not os.path.isdir(klasor):
        return [f"kaynak klasörü bulunamadı: {klasor}"]

    try:
        sonuclar = belge_dogrula.dogrula_klasor(klasor, *ys_dil.profil_dili(profil),
                                                belge_dogrula.isg_kapsami(profil))
    except Exception as exc:  # kapi cokmesin, ret nedeni olsun
        return [f"kaynak klasörü doğrulanamadı: {exc}"]

    if not sonuclar:
        return [f"kaynak klasöründe doğrulanacak <kod>.json + <kod>.md belgesi yok: {klasor}"]

    ret: list[str] = []
    for anahtar in sorted(sonuclar):
        for h in sonuclar[anahtar]:
            ret.append(h)
    kok = next((str(k) for k in Path(klasor).resolve().parents if (k / "00_HAFIZA").is_dir()), None)
    if profil:
        ret += belge_dogrula.risk_yontemi_hatalari(klasor, profil)
        if kok:
            ret += taslak.proje_cevap_hatalari(profil, kok)
    try:
        bekleyen = bekleyen_belgeler(kok)
    except ValueError as exc:
        return ret + [f"ön bilgi kaydı okunamadı: {exc}"]
    for anahtar in sorted(belge_dogrula.ciftleri_tara(klasor)):
        kod = os.path.basename(anahtar).replace(".", "-")
        if kod in bekleyen:
            ret.append(f"{kod}: bilgi eksik, doküman bekliyor (cevapsız soru: {', '.join(bekleyen[kod])})")
    if kok and os.path.isfile(os.path.join(kok, "00_HAFIZA", "mevcut_belgeler.json")):
        try:
            import hukum_izi
            hedefler: list[str] = []
            gorulen: set[str] = set()
            for kayit in revizyon._kayit(kok):
                if kayit.get("yontem") != "yeniden":
                    continue
                hedef = kayit.get("hedef").strip() if isinstance(kayit.get("hedef"), str) else ""
                anahtar = revizyon._kod_karsilastirma(hedef)
                if hedef and anahtar not in gorulen:
                    gorulen.add(anahtar)
                    hedefler.append(hedef)
            if hedefler:
                adlar = {
                    p.name for p in Path(klasor).rglob("*")
                    if p.is_file() and p.suffix.lower() in (".json", ".md") and "_to_delete" not in p.parts
                }
                for hedef in hedefler:
                    if f"{hedef}.json" in adlar or f"{hedef}.md" in adlar:
                        ret += [f"{hedef}: {h}" for h in hukum_izi.dogrula(kok, hedef)]
        except (OSError, ValueError) as exc:
            ret.append(f"hüküm izi denetimi çalıştırılamadı: {exc}")
    return ret


# ---------------------------------------------------------------- K4


def _asama_ogelerini_dogrula(
    asama_adi: str,
    liste: list[Any],
    ret: list[str],
) -> list[str]:
    """asama1/asama2 ogelerini dogrular; sonuc=='H' olan madde adlarini doner."""
    karsilanmayan: list[str] = []
    for i, oge in enumerate(liste):
        if not isinstance(oge, dict):
            ret.append(f"{DENETIM_SONUCU_DOSYASI}: {asama_adi}[{i}] nesne olmalı")
            continue
        madde = oge.get("madde")
        if not _dolu_metin(madde):
            ret.append(
                f"{DENETIM_SONUCU_DOSYASI}: {asama_adi}[{i}].madde boş olmayan metin olmalı"
            )
        sonuc = oge.get("sonuc")
        if not isinstance(sonuc, str) or sonuc not in GECERLI_ASAMA_SONUCLARI:
            ret.append(
                f"{DENETIM_SONUCU_DOSYASI}: {asama_adi}[{i}].sonuc 'E' veya 'H' olmalı "
                f"(mevcut: {sonuc!r})"
            )
        elif sonuc == "H":
            karsilanmayan.append(madde.strip() if _dolu_metin(madde) else f"#{i}")
        if "not" in oge and not isinstance(oge["not"], str):
            ret.append(f"{DENETIM_SONUCU_DOSYASI}: {asama_adi}[{i}].not metin (str) olmalı")
    return karsilanmayan


def _bulgulari_dogrula(veri: dict[str, Any], ret: list[str]) -> list[dict[str, str]]:
    """Istege bagli bulgular listesi. Yüksek bulgu kapiyi kapatir; digerleri danisman kararina kalir."""
    liste = veri.get("bulgular", [])
    if not isinstance(liste, list):
        ret.append(f"{DENETIM_SONUCU_DOSYASI}: bulgular liste olmalı")
        return []
    acik = []
    for i, b in enumerate(liste):
        if not isinstance(b, dict) or not all(_dolu_metin(b.get(x)) for x in ("no", "onem", "konu")) \
                or b["onem"] not in GECERLI_ONEMLER:
            ret.append(f"{DENETIM_SONUCU_DOSYASI}: bulgular[{i}] için no, onem ({' / '.join(GECERLI_ONEMLER)}) ve konu gerekli")
        elif b["onem"] == "yuksek":
            ret.append(f"yüksek önemde açık bulgu {b['no']}: {b['konu']}")
        else:
            acik.append(b)
    return acik


def danisman_karari_bekleyenler(set_klasoru: str | os.PathLike[str]) -> list[str]:
    """K4'u engellemeyen acik bulgular; danismana tek tek gosterilir."""
    with open(os.path.join(os.fspath(set_klasoru), DENETIM_KLASORU, DENETIM_SONUCU_DOSYASI), encoding="utf-8-sig") as f:
        return [f"{b['no']} ({b['onem']}): {b['konu']}" for b in _bulgulari_dogrula(json.load(f), [])]


def denetim_sonucu_dogrula(yol: str | os.PathLike[str]) -> list[str]:
    """DENETIM_SONUCU.json: bicim ve karar kurallari; ret nedenleri listesi."""
    hedef = os.fspath(yol)
    if not os.path.isfile(hedef):
        return [
            f"{DENETIM_KLASORU}/{DENETIM_SONUCU_DOSYASI} yok; "
            "bağımsız denetim yapılmadan K4 geçilmez"
        ]

    try:
        with open(hedef, encoding="utf-8-sig") as f:
            veri = json.load(f)
    except (OSError, ValueError) as exc:  # JSONDecodeError / UnicodeDecodeError dahil
        return [f"{DENETIM_SONUCU_DOSYASI} okunamadı: {exc}"]

    if not isinstance(veri, dict):
        return [f"{DENETIM_SONUCU_DOSYASI}: kök nesne (dict) olmalı"]

    ret: list[str] = []

    karar = veri.get("karar")
    karar_gecerli = isinstance(karar, str) and karar in GECERLI_KARARLAR
    if not karar_gecerli:
        ret.append(f"{DENETIM_SONUCU_DOSYASI}: karar 'GECTI' veya 'KALDI' olmalı (mevcut: {karar!r})")

    denetci = veri.get("denetci")
    if not isinstance(denetci, str) or denetci not in GECERLI_DENETCILER:
        ret.append(
            f"{DENETIM_SONUCU_DOSYASI}: denetci 'alt-ajan' veya 'ayri-oturum' olmalı "
            f"(mevcut: {denetci!r})"
        )

    tarih = veri.get("tarih")
    if not _gecerli_iso_tarih(tarih):
        ret.append(
            f"{DENETIM_SONUCU_DOSYASI}: tarih YYYY-AA-GG biçiminde geçerli tarih olmalı "
            f"(mevcut: {tarih!r})"
        )

    sert_ret = veri.get("sert_ret")
    sert_ret_gecerli = isinstance(sert_ret, list)
    if not sert_ret_gecerli:
        ret.append(f"{DENETIM_SONUCU_DOSYASI}: sert_ret liste olmalı")

    asama1 = veri.get("asama1")
    asama1_gecerli = isinstance(asama1, list)
    if not asama1_gecerli:
        ret.append(f"{DENETIM_SONUCU_DOSYASI}: asama1 liste olmalı")

    asama2 = veri.get("asama2")
    asama2_gecerli = isinstance(asama2, list)
    if not asama2_gecerli:
        ret.append(f"{DENETIM_SONUCU_DOSYASI}: asama2 liste olmalı")

    if karar_gecerli and karar == "KALDI":
        ret.append("denetim kararı KALDI")

    if sert_ret_gecerli and sert_ret:
        for madde in sert_ret:
            ret.append(f"sert ret: {madde}")

    if karar_gecerli and karar == "GECTI":
        if asama1_gecerli and len(asama1) < 1:
            ret.append(f"{DENETIM_SONUCU_DOSYASI}: karar GECTI için asama1 en az 1 öğe içermeli")
        if asama2_gecerli and len(asama2) < 1:
            ret.append(f"{DENETIM_SONUCU_DOSYASI}: karar GECTI için asama2 en az 1 öğe içermeli")

    if asama1_gecerli:
        karsilanmayan = _asama_ogelerini_dogrula("asama1", asama1, ret)
        if karar_gecerli and karar == "GECTI" and karsilanmayan:
            ret.append(
                "karar GECTI ama aşama 1 karşılanmamış madde var: " + ", ".join(karsilanmayan)
            )

    if asama2_gecerli:
        eksik = _asama_ogelerini_dogrula("asama2", asama2, ret)
        if karar == "GECTI" and eksik and not veri.get("bulgular"):
            ret.append("karar GECTI ama aşama 2'de H var; önemleriyle bulgular listesine yazılmalı: " + ", ".join(eksik))
    _bulgulari_dogrula(veri, ret)

    return ret


def kapi_k4(
    set_klasoru: str | os.PathLike[str],
    profil: dict[str, Any],
    proje_koku: str | os.PathLike[str] | None = None,
) -> list[str]:
    """K4: profil gecerli, tarama bloker = 0, madde matrisinin atiflari sette ve
    DENETIM_SONUCU.json GECTI (sert_ret bos)."""
    klasor = os.fspath(set_klasoru)
    if not os.path.isdir(klasor):
        return [f"set klasörü bulunamadı: {klasor}"]

    ret: list[str] = []

    if not isinstance(profil, dict):
        ret.append("profil: nesne (dict) olmalı")
    else:
        for h in hafiza.profil_dogrula(profil):
            ret.append(f"profil geçersiz: {h}")

        try:
            sozluk = tutarlilik_tarama.profilden_sozluk(profil)
            sonuc = tutarlilik_tarama.tara(klasor, sozluk)
        except Exception as exc:
            ret.append(f"tutarlılık taraması çalıştırılamadı: {exc}")
        else:
            bloker = sonuc.get("bloker", {})
            sira = getattr(tutarlilik_tarama, "_kategori_sira", str)
            for kategori in sorted(bloker, key=sira):
                for satir in bloker[kategori]:
                    ret.append(f"tarama bloker [{kategori}]: {satir}")

        if not any(x.startswith("profil geçersiz") for x in ret):
            matris, eksikler = _kapsama(profil, proje_koku)
            ret += eksikler
            ret += [f"madde karşılama: {x}" for x in madde_matrisi.belge_hatalari(klasor, matris)]

    ret.extend(
        denetim_sonucu_dogrula(os.path.join(klasor, DENETIM_KLASORU, DENETIM_SONUCU_DOSYASI))
    )
    return ret


# ---------------------------------------------------------------- CLI


def _utf8_konsol() -> None:
    for akis in (sys.stdout, sys.stderr):
        if hasattr(akis, "reconfigure"):
            try:
                akis.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


class _ArgParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        print(f"HATA: {message}", file=sys.stderr)
        raise SystemExit(1)


def _arg_parser() -> _ArgParser:
    ap = _ArgParser(prog="kapi.py", description="K1–K4 kapı denetimi (geçti: 0, ret: 2).")
    ap.add_argument("kapi", type=str.upper, choices=KAPILAR, help="Kapı: K1, K2, K3 veya K4")
    ap.add_argument("--profil", help="00_HAFIZA/proje_profili.json yolu (K1, K2, K4)")
    ap.add_argument("--kaynak", help="Anlatı kaynak klasörü (K3)")
    ap.add_argument("--set", dest="set_klasoru", help="Üretilen doküman seti klasörü (K4)")
    return ap


def _ret_yaz(kapi: str, ret: list[str]) -> int:
    if not ret:
        print(f"TAMAM: {kapi} kapısı geçti.")
        return 0
    for neden in ret:
        tek_satir = " ".join(str(neden).split())
        print(f"RET: {tek_satir}", file=sys.stderr)
    print(f"OZET: {kapi} kapısı reddedildi ({len(ret)} neden).", file=sys.stderr)
    return 2


def main(argv: list[str] | None = None) -> int:
    _utf8_konsol()
    try:
        a = _arg_parser().parse_args(argv)
        kapi = a.kapi

        if kapi in ("K1", "K2", "K4") and not a.profil:
            print(f"HATA: {kapi} için --profil gerekli", file=sys.stderr)
            return 1
        if kapi == "K3" and not a.kaynak:
            print("HATA: K3 için --kaynak gerekli", file=sys.stderr)
            return 1
        if kapi == "K4" and not a.set_klasoru:
            print("HATA: K4 için --set gerekli", file=sys.stderr)
            return 1

        if kapi == "K3" and not a.profil:
            return _ret_yaz(kapi, kapi_k3(a.kaynak))

        try:
            profil = hafiza.profil_oku(a.profil)
        except FileNotFoundError:
            return _ret_yaz(kapi, [f"profil bulunamadı: {a.profil}"])
        except (OSError, ValueError) as exc:
            return _ret_yaz(kapi, [f"profil okunamadı: {exc}"])

        for x in kapi_uyarilari(kapi, profil, proje_koku(a.profil)):
            print(f"UYARI: {x}", file=sys.stderr)
        if kapi == "K3":
            for x in belge_dogrula.risk_yontemi_uyarilari(a.kaynak, profil):
                print(f"UYARI: {x}", file=sys.stderr)
            return _ret_yaz(kapi, kapi_k3(a.kaynak, profil))
        if kapi == "K1":
            return _ret_yaz(kapi, kapi_k1(profil, proje_koku(a.profil)))
        if kapi == "K2":
            return _ret_yaz(kapi, kapi_k2(profil, proje_koku(a.profil)))
        kod = _ret_yaz(kapi, kapi_k4(a.set_klasoru, profil, proje_koku(a.profil)))
        if kod == 0:
            for x in danisman_karari_bekleyenler(a.set_klasoru):
                print(f"AÇIK BULGU, danışman kararı gerekir: {x}")
        return kod
    except SystemExit:
        raise
    except Exception as exc:
        print(f"HATA: Beklenmeyen hata: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
