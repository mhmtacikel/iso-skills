#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mevcut belgelere karar planlar ve profili revizyon onayindan uygular."""
from __future__ import annotations

import datetime
import hashlib
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

from docx import Document
from docx.oxml.ns import qn

_BU_KLASOR = os.path.dirname(os.path.abspath(__file__))
if _BU_KLASOR not in sys.path:
    sys.path.insert(0, _BU_KLASOR)

import gap_analizi
import hafiza
import madde_matrisi
import on_bilgi
import ys_kimlik
import docx_duzelt
from ys_xlsx import YSKayit

BELGE_DOSYASI = os.path.join("00_HAFIZA", "mevcut_belgeler.json")
GAP_DOSYASI = os.path.join("00_HAFIZA", "gap.json")
REVIZYON_KLASORU = os.path.join("00_HAFIZA", "revizyon")
YONTEMLER = ("koru", "yerinde", "yeniden", "iptal")
KARARLAR = gap_analizi.KARARLAR
OKUNAMADI_ENGEL = "okunamadı; okunabilir kopya isteyin"
EXCEL_ENGEL = "Excel aktarımı 4.6.1'de; düzeltme elle yapılır"
HEDEF_ENGEL = "hedef yok; yeni belgenin üretim kodunu yazın (ör. YS-PR-04)"
_TARIH_ISO_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _metin(deger: Any) -> str:
    return deger.strip() if isinstance(deger, str) else ""


def _dosya_uzanti(ad: Any) -> str:
    return Path(_metin(ad)).suffix.lower()


def _json_liste(yol: Path, ad: str) -> list[dict[str, Any]]:
    """Nesne listesi okur; dosya yoksa bos liste."""
    if not yol.is_file():
        return []
    try:
        veri = json.loads(yol.read_text(encoding="utf-8-sig"))
    except ValueError as exc:
        raise ValueError(f"{ad} okunamadı: {exc}") from exc
    if not isinstance(veri, list) or not all(isinstance(x, dict) for x in veri):
        raise ValueError(f"{ad}: nesnelerden oluşan liste olmalı")
    return veri


def _kayit(proje: str | os.PathLike[str]) -> list[dict[str, Any]]:
    return _json_liste(Path(proje) / BELGE_DOSYASI, BELGE_DOSYASI)


def _kayit_yaz(proje: str | os.PathLike[str], kayit: list[dict[str, Any]]) -> None:
    on_bilgi._json_yaz(Path(proje) / BELGE_DOSYASI, kayit)


def _profil(proje: str | os.PathLike[str]) -> dict[str, Any]:
    return on_bilgi._profil(proje)


def _profil_yaz(proje: str | os.PathLike[str], profil: dict[str, Any]) -> None:
    on_bilgi._json_yaz(on_bilgi._profil_yolu(proje), profil)


_PLAN_ALANLARI = ("dosya", "yol", "kod", "karar", "yontem", "hedef", "yeni_kod", "ozet", "okundu")
_GUVENSIZ_KOD_RE = re.compile(r'[\\/:*?"<>|\x00-\x1f]|\.\.')
KOD_ENGEL = "kodda dosya adında kullanılamayan karakter var"


def _plan_ozeti(kayit: list[dict[str, Any]]) -> str:
    """Onaylanan planin parmak izi; karar, yontem, kod veya dosya degisirse degisir."""
    veri = [[str(b.get(a) or "") for a in _PLAN_ALANLARI] for b in kayit]
    return hashlib.sha256(json.dumps(veri, ensure_ascii=False).encode("utf-8")).hexdigest()


def _nesne_oku(yol: Path) -> dict[str, Any]:
    if not yol.is_file():
        return {}
    try:
        veri = json.loads(yol.read_text(encoding="utf-8-sig"))
    except ValueError as exc:
        raise ValueError(f"{yol.name} okunamadı: {exc}") from exc
    if not isinstance(veri, dict):
        raise ValueError(f"{yol.name}: nesne olmalı")
    return veri


def _plan_yolu(proje: str | os.PathLike[str]) -> Path:
    return Path(proje) / REVIZYON_KLASORU / "plan-ozeti.json"


def _hedef_adi(belge: dict[str, Any], ad: str) -> str:
    """Belgenin setteki dosya adi; yeni kod varsa eskisinin yerine gecer, kodsuz ada basa eklenir."""
    kod, yeni = _metin(belge.get("kod")), _metin(belge.get("yeni_kod"))
    if not yeni or yeni == kod:
        return ad
    if kod:
        return re.sub(rf"(?i)^{re.escape(kod)}(?![0-9A-Za-z])", lambda _: yeni, ad)
    return ad if ad.casefold().startswith(yeni.casefold()) else f"{yeni} {ad}"


def temiz_goreli(belge: dict[str, Any], kayit: list[dict[str, Any]], ad: str) -> Path:
    """Temiz ve izli kopyanin goreli yolu; ayni adli baska yerinde belge varsa alt klasoruyle."""
    yeni_ad = _hedef_adi(belge, ad)
    yol = _metin(belge.get("yol"))
    ayni = [b for b in kayit if b is not belge and b.get("yontem") == "yerinde" and _metin(b.get("yol")) != yol
            and _hedef_adi(b, re.split(r"[\\/]", _metin(b.get("yol")) or _metin(b.get("dosya")))[-1]).casefold()
            == yeni_ad.casefold()]
    return Path(yol.replace("\\", "/")).parent / yeni_ad if ayni and yol else Path(yeni_ad)


def _son_kod(belge: dict[str, Any]) -> str:
    return _metin(belge.get("yeni_kod")) or _metin(belge.get("kod"))


def _kod_karsilastirma(deger: Any) -> str:
    return _metin(deger).replace(".", "-").translate(str.maketrans("İıi", "III")).upper()


def _gecerli_hedef(deger: Any) -> bool:
    return isinstance(deger, str) and bool(hafiza.DOKUMAN_KOD_RE.fullmatch(deger.strip()))


def degisiklik_dosyalari(proje: str | os.PathLike[str]) -> list[tuple[Path, dict[str, Any]]]:
    """00_HAFIZA/revizyon altindaki degisiklik listeleri; iz ve elle dosyalari girmez."""
    sonuc = []
    for yol in sorted((Path(proje) / REVIZYON_KLASORU).glob("*.json")):
        try:
            veri = json.loads(yol.read_text(encoding="utf-8-sig"))
        except ValueError as exc:
            raise ValueError(f"{yol.name} okunamadı: {exc}") from exc
        if not isinstance(veri, dict) or "degisiklikler" not in veri:
            continue
        if not isinstance(veri["degisiklikler"], list):
            raise ValueError(f"{yol.name}: degisiklikler liste olmalı")
        sonuc.append((yol, veri))
    return sonuc


def _dosya_adi(yol: Any) -> str:
    return re.split(r"[\\/]", _metin(yol))[-1].casefold()


def _norm_yol(deger: Any) -> str:
    return _metin(deger).replace("\\", "/").replace("//", "/").strip("/").casefold()


def _degisiklik_eslesmeleri(
    belge: dict[str, Any],
    dosyalar: list[tuple[Path, dict[str, Any]]],
) -> list[dict[str, Any]]:
    """Tek eşleşme kuralı: yol, yoksa dosya adı, yoksa kod."""
    belge_yol = _norm_yol(belge.get("yol"))
    if belge_yol:
        bulunan = [veri for _, veri in dosyalar if _norm_yol(veri.get("yol")) == belge_yol]
        if bulunan:
            return bulunan
        dosyalar = [(y, veri) for y, veri in dosyalar if not _metin(veri.get("yol"))]
    ad = _dosya_adi(belge.get("dosya")) or _dosya_adi(belge.get("yol"))
    if ad:
        bulunan = [veri for _, veri in dosyalar
                   if _dosya_adi(veri.get("yol")) == ad
                   or (not _metin(veri.get("yol")) and _dosya_adi(veri.get("dosya")) == ad)]
        if bulunan:
            return bulunan
    kod = _kod_karsilastirma(belge.get("kod"))
    if kod:
        return [veri for _, veri in dosyalar if _kod_karsilastirma(veri.get("kod")) == kod]
    return []


def _degisiklik_sayisi(
    belge: dict[str, Any],
    dosyalar: list[tuple[Path, dict[str, Any]]],
    gap: list[dict[str, Any]],
) -> int:
    eslesen = _degisiklik_eslesmeleri(belge, dosyalar)
    return len(eslesen[0].get("degisiklikler") or []) if len(eslesen) == 1 else len(gap)


def _gap_baglantilari(belge: dict[str, Any], gap: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Belgenin maddesine (ust madde alt maddeleri kapsar) veya koduna bagli "Yok" ve "Kismen" GAP satirlari."""
    acik = [x for x in gap if x.get("durum") in ("Kısmen", "Yok")]
    bagli = set()
    for atif in belge.get("maddeler") or []:
        std, _, no = str(atif).partition(":")
        nolar = [_metin(x.get("madde")) for x in acik if x.get("std") == std]
        bagli |= {(std, n) for n in madde_matrisi._eslesen(no, nolar)}
    kod = _kod_karsilastirma(belge.get("kod"))
    return [x for x in acik if (x.get("std"), x.get("madde")) in bagli
            or (kod and kod in map(_kod_karsilastirma, x.get("dokuman") or []))]


def _excel_mi(belge: dict[str, Any]) -> bool:
    return _dosya_uzanti(belge.get("dosya")) in (".xlsx", ".xlsm")


def yontem_oner(belge: dict, degisiklik_sayisi: int) -> str:
    """Karardan yontem; Excel listeleri 4.6'da oldugu gibi korunur."""
    karar, docx = _metin(belge.get("karar")), _dosya_uzanti(belge.get("dosya")) == ".docx"
    if karar == "İptal önerisi":
        return "iptal"
    if _excel_mi(belge):
        return "koru"
    if karar == "Koru":
        if _metin(belge.get("yeni_kod")) in ("", _metin(belge.get("kod"))):
            return "koru"
        return "yerinde" if docx else "yeniden"
    return "yerinde" if karar == "Revize et" and docx and degisiklik_sayisi <= 10 else "yeniden"


def _yontem(belge: dict[str, Any], degisiklik_sayisi: int) -> str:
    """Kayitta elle yazilmis gecerli yontem onerinin onune gecer."""
    elle = _metin(belge.get("yontem"))
    if elle not in YONTEMLER or elle == _metin(belge.get("yontem_oneri")):
        return yontem_oner(belge, degisiklik_sayisi)    # programin kendi onerisi kilit degildir
    if _excel_mi(belge) and elle != "iptal":
        return "koru"
    return "yeniden" if elle == "yerinde" and _dosya_uzanti(belge.get("dosya")) != ".docx" else elle


def _satirlar(proje: str | os.PathLike[str]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    kayit = _kayit(proje)
    dosyalar = degisiklik_dosyalari(proje)
    gap = _json_liste(Path(proje) / GAP_DOSYASI, GAP_DOSYASI)
    satirlar: list[dict[str, Any]] = []
    for belge in kayit:
        dosya = _metin(belge.get("dosya"))
        mevcut_kod = _metin(belge.get("kod"))
        karar = _metin(belge.get("karar"))
        okundu = belge.get("okundu") is True
        gap_satirlar = _gap_baglantilari(belge, gap)
        method = _yontem(belge, _degisiklik_sayisi(belge, dosyalar, gap_satirlar)) if okundu else ""

        engel = ""
        durduran = False
        if not okundu:
            engel = OKUNAMADI_ENGEL
        elif karar not in KARARLAR:
            engel = f"karar geçerli değil; geçerli kararlar: {', '.join(KARARLAR)}"
            durduran = True
        elif _excel_mi(belge) and method == "koru" and (
                karar in ("Revize et", "Birleştir") or _metin(belge.get("yontem")) in ("yerinde", "yeniden")
                or _metin(belge.get("yeni_kod")) not in ("", mevcut_kod)):
            engel = EXCEL_ENGEL
        if okundu and any(_GUVENSIZ_KOD_RE.search(_metin(belge.get(a))) for a in ("kod", "yeni_kod", "hedef")):
            engel, durduran = "; ".join(x for x in (engel, KOD_ENGEL) if x), True

        hedef = ""
        if okundu and method == "yeniden":
            hedef = _metin(belge.get("hedef")) or _metin(belge.get("yeni_kod"))
            if not _gecerli_hedef(hedef):
                hedef, engel, durduran = "", engel if durduran else HEDEF_ENGEL, True

        madde = ", ".join(dict.fromkeys(f"{x.get('std')}:{x.get('madde')}" for x in gap_satirlar)) \
            or ", ".join(str(x) for x in belge.get("maddeler") or [])
        gerekce = _metin(belge.get("gerekce"))
        gap_isleri = list(dict.fromkeys(
            _metin(s.get("yapilacak")) for s in gap_satirlar if _metin(s.get("yapilacak"))
        ))
        yapilacak = "; ".join(x for x in (gerekce, *gap_isleri) if x)
        satirlar.append({
            "Belge": dosya,
            "Mevcut Kod": mevcut_kod,
            "Karar": karar,
            "Yöntem": method,
            "Yapılacak Değişiklik": yapilacak,
            "Madde": madde,
            "Yeni Kod": _metin(belge.get("yeni_kod")),
            "Hedef": hedef,
            "Engel": engel,
            "_durduran_engel": durduran,
            "_okundu": okundu,
            "_kayit": belge,
        })

    aktif = [s for s in satirlar if s["_okundu"] and s["Yöntem"] != "iptal"]
    for alan in ("hedef", "son"):           # ayni uretim kodu, sonra firmadaki ayni son kod
        gruplar: dict[str, list[dict[str, Any]]] = {}
        for s in aktif:
            kod = _kod_karsilastirma(s["Hedef"] if alan == "hedef" else s["Yeni Kod"] or s["Mevcut Kod"])
            if kod:
                gruplar.setdefault(kod, []).append(s)
        for kod, grup in gruplar.items():
            hata = _ortaklik_hatasi(kod, grup) if len(grup) > 1 else ""
            for s in grup if hata else []:
                if hata not in s["Engel"]:
                    s["Engel"] = "; ".join(x for x in (s["Engel"], hata) if x)
                s["_durduran_engel"] = True
    for s in aktif:                         # yeni yazilan belge, kalan baska bir belgenin kodunu alamaz
        for diger in aktif if s["Hedef"] else []:
            kod = _kod_karsilastirma(s["Hedef"])
            if _kod_karsilastirma(diger["Hedef"]) != kod and _kod_karsilastirma(
                    diger["Yeni Kod"] or diger["Mevcut Kod"]) == kod:
                hata = f"kod çakışması: {s['Hedef']} kodunu {diger['Belge']} taşıyor; başka hedef yazın"
                s["Engel"], s["_durduran_engel"] = "; ".join(x for x in (s["Engel"], hata) if x), True
    return satirlar, kayit


def _ortaklik_hatasi(kod: str, grup: list[dict[str, Any]]) -> str:
    """Birden cok belge ancak tek hedefte birlestiriliyorsa ayni kodu paylasabilir."""
    if not (all(s["Yöntem"] == "yeniden" for s in grup) and any(s["Karar"] == "Birleştir" for s in grup)
            and len({_kod_karsilastirma(s["Hedef"]) for s in grup}) == 1):
        return f"kod çakışması: {kod}; belgelerden birine başka kod verin"
    if len({_kod_karsilastirma(s["Yeni Kod"] or s["Mevcut Kod"]) for s in grup}) > 1:
        return "birleştirmede hangi kod kullanılacak; hepsine aynı yeni_kod değerini yazın"
    return ""


def plan(proje: str | os.PathLike[str]) -> Path:
    profil = _profil(proje)
    satirlar, _ = _satirlar(proje)
    k = YSKayit(
        kurulus=(profil.get("firma") or {}).get("unvan", ""),
        ad="Revizyon Planı",
        kod="",
        standart="",
        tarih=datetime.date.today().isoformat(),
        palet=ys_kimlik.profil_paleti(profil),
        profil=profil,
    )
    k.bilgi_sayfasi(aciklama="Mevcut belgeler için karar, yöntem ve hedefler.",
                    kullanim_notu="Plan onaylanmadan belge üretimi yapılmaz.")
    basliklar = ["Belge", "Mevcut Kod", "Karar", "Yöntem", "Yapılacak Değişiklik",
                 "Madde", "Yeni Kod", "Hedef", "Engel"]
    gap_analizi._sayfa(k, "Revizyon Planı", basliklar,
            [[satir[x] for x in basliklar] for satir in satirlar],
            genislikler=[44, 16, 16, 12, 42, 30, 16, 16, 44])
    iptal = [[s["Belge"], s["Mevcut Kod"], _metin(s["_kayit"].get("gerekce"))]
             for s in satirlar if s["Yöntem"] == "iptal"]
    gap_analizi._sayfa(k, "İptal Önerilenler", ["Belge", "Mevcut Kod", "Gerekçe"], iptal,
            genislikler=[44, 16, 44])
    hedef = gap_analizi._yeni_yol(Path(proje) / REVIZYON_KLASORU, "Revizyon Planı", ".xlsx")
    return Path(k.kaydet(str(hedef)))


def _ozet(yol: Path) -> str:
    return hashlib.sha256(yol.read_bytes()).hexdigest()


def _kaynak_dosyasi(kok: Path, belge: dict[str, Any]) -> Path | None:
    yol = _metin(belge.get("yol"))
    if yol:
        aday = Path(yol)
        if aday.is_absolute() or ".." in aday.parts:
            return None
        hedef = (kok / aday).resolve()
        kok_res = kok.resolve()
        try:
            hedef.relative_to(kok_res)
        except ValueError:
            return None
        return hedef if hedef.is_file() and ".." not in Path(yol).parts else None
    ad = _dosya_adi(belge.get("dosya"))
    if not ad:
        return None
    bulunan = [x for x in kok.rglob("*") if x.is_file() and x.name.casefold() == ad]
    return bulunan[0] if len(bulunan) == 1 else None


def plan_uygula(
    proje: str | os.PathLike[str],
    kaynak: str | os.PathLike[str] | None = None,
) -> list[str]:
    profil = _profil(proje)
    satirlar, kayit = _satirlar(proje)
    engelli = [s for s in satirlar if s["_durduran_engel"]]
    if engelli:
        raise ValueError("\n".join(
            f"{s['Belge']}: {s['Engel']}" for s in engelli
        ))

    uyarilar: list[str] = []
    kaynak_hazirlik: list[tuple[int, str, str]] = []
    if kaynak is not None:
        kok_kaynak = Path(kaynak).resolve()
        if not kok_kaynak.is_dir():
            raise ValueError("kaynak klasörü bulunamadı")
        for indeks, kayit_bilgisi in enumerate(kayit):
            if kayit_bilgisi.get("okundu") is not True:
                continue
            ad = _metin(kayit_bilgisi.get("dosya")) or _dosya_adi(kayit_bilgisi.get("yol"))
            hedef = _kaynak_dosyasi(kok_kaynak, kayit_bilgisi)
            if hedef is None:
                yol = _metin(kayit_bilgisi.get("yol"))
                if yol and (Path(yol).is_absolute() or ".." in Path(yol).parts):
                    raise ValueError(f"{ad}: dosya yoluyla kaynak klasörü dışında veya bulunamadı")
                if yol:
                    raise ValueError(f"{ad}: dosya kaynak klasörde bulunamadı")
                bulunan = [x for x in kok_kaynak.rglob("*")
                           if x.is_file() and x.name.casefold() == ad.casefold()] if ad else []
                if not bulunan:
                    raise ValueError(f"{ad}: dosya kaynak klasörde bulunamadı")
                if len(bulunan) > 1:
                    raise ValueError(f"{ad}: dosya kaynak klasörde birden çok bulundu")
                hedef = bulunan[0]
            if hedef.suffix.lower() == ".docx" and satirlar[indeks]["Yöntem"] != "iptal":
                try:
                    yanlis = _yanlis_antet_kodlari(hedef, _metin(kayit_bilgisi.get("kod")))
                    acik_iz = docx_duzelt._iz_var_mi(Document(str(hedef)).element.body)
                except Exception:       # acilamayan belge uygula ve iz adiminda bildirilir
                    yanlis, acik_iz = [], False
                if acik_iz:
                    uyarilar.append(f"UYARI: {ad}: kabul veya reddedilmemiş izlenen değişiklik var; "
                                    "hangi metnin geçerli olduğunu sorun")
                if yanlis:
                    uyarilar.append(f"UYARI: {ad}: antette {', '.join(yanlis)} yazıyor, "
                                    f"kayıttaki kod {_metin(kayit_bilgisi.get('kod'))}; hangisi doğru, sorun")
            rel = hedef.resolve().relative_to(kok_kaynak).as_posix()
            kaynak_hazirlik.append((indeks, rel, _ozet(hedef)))

    eski_kayit = kayit
    yeni_kayit = [dict(x) for x in eski_kayit]
    degisimler: list[str] = []
    yeni_dokumanlar = [dict(x) if isinstance(x, dict) else x
                       for x in (profil.get("dokumanlar") or [])]
    mevcut_kodlar = {_kod_karsilastirma(x.get("kod")) for x in yeni_dokumanlar if isinstance(x, dict)}
    eski_plan = _nesne_oku(_plan_yolu(proje))
    yazilan = dict(eski_plan.get("firma_kodu") or {})       # programin yazdigi firma kodlari: hedef -> kod

    for kayit_bilgisi, satir in zip(yeni_kayit, satirlar):
        if not satir["_okundu"]:
            degisimler.append(f"atlandı: {satir['Belge']} okunamadı")
            continue
        method = satir["Yöntem"]
        hedef = _metin(satir["Hedef"])
        if kayit_bilgisi.get("yontem") != method:
            kayit_bilgisi["yontem"] = kayit_bilgisi["yontem_oneri"] = method
            degisimler.append(f"{satir['Belge']}: yöntem {method}")
        if method == "yeniden" and not _metin(kayit_bilgisi.get("hedef")) and hedef:
            kayit_bilgisi["hedef"] = hedef
            degisimler.append(f"{satir['Belge']}: hedef {hedef}")
        if method != "yeniden" and "hedef" in kayit_bilgisi:
            kayit_bilgisi.pop("hedef", None)
            degisimler.append(f"{satir['Belge']}: hedef alanı kaldırıldı")

        if method == "yeniden" and hedef:
            hedef_kod = _kod_karsilastirma(hedef)
            if hedef_kod not in mevcut_kodlar:
                son_kod = _son_kod(kayit_bilgisi)
                yeni_dokumanlar.append({
                    "kod": hedef,
                    "rev": "00",
                    "durum": "planlandi",
                    **({"firma_kodu": son_kod} if son_kod and _kod_karsilastirma(son_kod) != hedef_kod else {}),
                })
                mevcut_kodlar.add(hedef_kod)
                if _metin(yeni_dokumanlar[-1].get("firma_kodu")):
                    yazilan[hedef_kod] = son_kod
                degisimler.append(f"{satir['Belge']}: hedef {hedef} doküman planına eklendi")
            else:
                son_kod = _son_kod(kayit_bilgisi)
                if son_kod and _kod_karsilastirma(son_kod) != hedef_kod:
                    for dok in yeni_dokumanlar:
                        if isinstance(dok, dict) and _kod_karsilastirma(dok.get("kod")) == hedef_kod:
                            if not _metin(dok.get("firma_kodu")) or (
                                    _metin(kayit_bilgisi.get("yeni_kod")) and _metin(dok.get("firma_kodu")) != son_kod):
                                dok["firma_kodu"] = yazilan[hedef_kod] = son_kod
                                degisimler.append(f"{satir['Belge']}: firma_kodu {son_kod}")

    # Programin yazdigi firma kodu hicbir kayitta kalmadiysa (yeni_kod geri alindi) kayittaki koda doner
    for hedef_kod, kod in list(yazilan.items()):
        adaylar = [_son_kod(b) for b in yeni_kayit
                   if b.get("yontem") == "yeniden" and _kod_karsilastirma(b.get("hedef")) == hedef_kod and _son_kod(b)]
        if not adaylar or _kod_karsilastirma(kod) in {_kod_karsilastirma(x) for x in adaylar}:
            continue
        for dok in yeni_dokumanlar:
            if isinstance(dok, dict) and _kod_karsilastirma(dok.get("kod")) == hedef_kod and dok.get("firma_kodu") == kod:
                if _kod_karsilastirma(adaylar[0]) == hedef_kod:
                    dok.pop("firma_kodu")
                    yazilan.pop(hedef_kod)
                else:
                    dok["firma_kodu"] = yazilan[hedef_kod] = adaylar[0]
                degisimler.append(f"{dok.get('kod')}: firma_kodu {dok.get('firma_kodu') or 'kaldırıldı'}")

    # Artik yeniden yazilmayan belgenin plandaki kaydi: programin ekledigi silinir, firmaninki yalniz kodunu birakir
    hedefler = {_kod_karsilastirma(b.get("hedef")) for b in yeni_kayit if b.get("yontem") == "yeniden"}
    for eski, yeni in zip(eski_kayit, yeni_kayit):
        birakilan = _kod_karsilastirma(eski.get("hedef"))
        if not birakilan or yeni.get("hedef") or birakilan in hedefler:
            continue
        for dok in [d for d in yeni_dokumanlar if isinstance(d, dict) and _kod_karsilastirma(d.get("kod")) == birakilan]:
            if set(dok) <= {"kod", "rev", "durum", "firma_kodu"} and dok.get("durum") == "planlandi":
                yeni_dokumanlar.remove(dok)
                degisimler.append(f"{eski.get('dosya')}: {dok.get('kod')} doküman planından çıkarıldı")
            elif _kod_karsilastirma(dok.get("firma_kodu")) == _kod_karsilastirma(_son_kod(eski)):
                dok.pop("firma_kodu", None)
                degisimler.append(f"{eski.get('dosya')}: {dok.get('kod')} için firma_kodu kaldırıldı")

    profil_degisti = False
    for indeks, rel, yeni_ozet in kaynak_hazirlik:
        kayit_bilgisi = yeni_kayit[indeks]
        kayit_bilgisi["yol"] = rel
        eski_ozet = _metin(kayit_bilgisi.get("ozet"))
        if eski_ozet and eski_ozet != yeni_ozet:
            kayit_bilgisi["ozet"] = yeni_ozet
            profil["onaylar"] = {**(profil.get("onaylar") or {}), "revizyon": None}
            profil_degisti = True
            degisimler.append(
                f"{kayit_bilgisi.get('dosya')}: dosya onaydan sonra değişmiş; "
                "revizyon planını yeniden onaylatın"
            )
        elif not eski_ozet:
            kayit_bilgisi["ozet"] = yeni_ozet

    onceki, simdiki = eski_plan.get("ozet"), _plan_ozeti(yeni_kayit)
    if onceki != simdiki and (profil.get("onaylar") or {}).get("revizyon"):
        profil["onaylar"] = {**profil["onaylar"], "revizyon": None}
        profil_degisti = True
        degisimler.append("plan onaydan sonra değişmiş; revizyon planını yeniden onaylatın")
    yeni_plan = {"ozet": simdiki, "firma_kodu": yazilan}
    if eski_plan != yeni_plan:
        on_bilgi._json_yaz(_plan_yolu(proje), yeni_plan)
    if yeni_kayit != eski_kayit:
        _kayit_yaz(proje, yeni_kayit)
    if yeni_dokumanlar != (profil.get("dokumanlar") or []):
        profil["dokumanlar"] = yeni_dokumanlar
        profil_degisti = True
    if profil_degisti:
        _profil_yaz(proje, profil)
    return degisimler + uyarilar


def _tarih_bicimi(deger: Any) -> bool:
    if not isinstance(deger, str) or not _TARIH_ISO_RE.fullmatch(deger):
        return False
    try:
        datetime.date.fromisoformat(deger)
    except ValueError:
        return False
    return True


def _neden_gecerli(neden: str, profil: dict[str, Any], kod_degisir: bool = True) -> bool:
    if neden == "kod":
        return kod_degisir
    mevzuat = re.match(r"(?i)^mevzuat:\s*(.+)", neden)
    if mevzuat:
        deger = mevzuat.group(1).strip()
        return bool(deger) and bool(re.search(r"(?i)(madde|m\.|sayılı)", deger))
    if re.match(r"(?i)^firma:\s*\S", neden):
        return True
    std, ayir, madde = neden.partition(":")
    if not ayir or not madde.strip():
        return False
    madde = madde.strip()
    stdler = madde_matrisi._standartlar(profil)
    if std not in stdler:
        return False
    try:
        nolar = [x["no"] for x in madde_matrisi.maddeler_yukle(std, stdler[std])]
    except (KeyError, ValueError, OSError):
        return False
    if madde not in nolar and not madde_matrisi._eslesen(madde, nolar):
        return False
    return True


# Baska anlami olan adlar (Deniz, Baris, Umut, Guven ...) yanlis alarm vermesin diye listede yoktur.
_ON_ADLAR = ("Ahmet Mehmet Mustafa Ali Hüseyin Hasan İbrahim İsmail Osman Ömer Murat Yusuf Halil Süleyman Ramazan Abdullah "
             "Recep Salih Kemal Emre Burak Serkan Hakan Gökhan Volkan Tolga Onur Kerem Cem Can Ozan Selim Fatih Yasin Furkan "
             "Oğuz Orhan Erkan Kadir Bülent Levent Cengiz Mahmut Fatma Ayşe Emine Hatice Zeynep Elif Meryem Şerife Zehra "
             "Sultan Hanife Merve Özlem Esra Büşra Kübra Hacer Yasemin Aslı Burcu Ebru Selin Ece Gizem Derya Sibel Pınar "
             "Serap Songül Nurcan Hülya Filiz Ayten Aysel Gülay Canan").split()
_AD_SOYAD_RE = re.compile(rf"\b(?:{'|'.join(_ON_ADLAR)})[ \t]+(?:[A-ZÇĞİÖŞÜ][a-zçğıöşü]+|[A-ZÇĞİÖŞÜ]{{2,}})\b")


def _kisi_adi_var(metin: str) -> bool:
    """'Sayin X', 'X Bey' kaliplari ve yaygin on adla baslayan ad soyad; listede olmayan ad kacabilir."""
    return on_bilgi._temizle(metin) != metin or any(
        not on_bilgi._korunur(x.group().split()[-1]) for x in _AD_SOYAD_RE.finditer(metin))


def degisiklik_dogrula(veri: dict, belge: dict, profil: dict) -> list[str]:
    hatalar: list[str] = []
    ad = _metin(belge.get("dosya")) or _metin(belge.get("yol")) or "belge"
    aciklama = _metin(veri.get("aciklama"))
    if not aciklama:
        hatalar.append(f"{ad}: açıklama boş")
    yeni_kod = _metin(belge.get("yeni_kod"))
    kod_degisir = yeni_kod not in ("", _metin(belge.get("kod")))
    if _metin(veri.get("yeni_kod")) not in ("", yeni_kod or _metin(belge.get("kod"))):
        hatalar.append(f"{ad}: yeni_kod değişiklik dosyasına değil mevcut_belgeler.json kaydına yazılır; planı yenileyin")
    degisiklikler = veri.get("degisiklikler")
    if not isinstance(degisiklikler, list) or not degisiklikler:
        hatalar.append(f"{ad}: değişiklikler boş")
        return hatalar
    if len(degisiklikler) > 10:
        hatalar.append(f"{ad}: 10'dan çok değişiklik")

    seen: set[str] = set()
    for i, degisim in enumerate(degisiklikler, 1):
        if not isinstance(degisim, dict):
            hatalar.append(f"{ad}: değişiklik {i}: değişiklik nesnesi olmalı")
            continue
        no = degisim.get("no")
        etiket = str(no).strip() if no is not None else ""
        if not etiket:
            hatalar.append(f"{ad}: değişiklik {i}: no eksik")
        elif etiket in seen:
            hatalar.append(f"{ad}: değişiklik no {no} yinelenmiş")
        else:
            seen.add(etiket)

        neden = _metin(degisim.get("neden"))
        if not neden:
            hatalar.append(f"{ad}: değişiklik no {etiket or i}: neden boş")
        elif not _neden_gecerli(neden, profil, kod_degisir):
            hatalar.append(
                f"{ad}: değişiklik no {etiket or i}: neden geçersiz "
                "(iso-27001:5.2, mevzuat: <kanun ve madde>, firma: <cevap veya karar>; yalnız kod değişiyorsa kod)"
            )

        dayanak = hafiza._tr_lower(_metin(degisim.get("dayanak"))).rstrip(" .")
        if not dayanak:
            hatalar.append(f"{ad}: değişiklik no {etiket or i}: dayanak boş")
        elif dayanak in ("öneri", "genel uygulama", "iyi uygulama") \
                or dayanak.startswith("daha iyi yazılabilir"):
            hatalar.append(f"{ad}: değişiklik no {etiket or i}: dayanak geçersiz")

        yeni_deger = degisim.get("yeni")
        if isinstance(yeni_deger, (list, tuple)):
            yeni = "\n".join(str(x) for x in yeni_deger)
        else:
            yeni = _metin(yeni_deger)
        if yeni:
            if any(isaret in yeni for isaret in ("[DOLDURULACAK", "{{", "???")):
                hatalar.append(f"{ad}: değişiklik no {etiket or i}: yeni metinde tamamlanmamış alan")
            if _kisi_adi_var(yeni):
                hatalar.append(f"{ad}: değişiklik no {etiket or i}: yeni metinde kişi adı var; unvan yazın")
    return list(dict.fromkeys(hatalar))


def _belge_anahtari(belge: dict[str, Any], kayit: list[dict[str, Any]]) -> str:
    kod = _metin(belge.get("kod"))
    if kod:
        ayni = [x for x in kayit if _kod_karsilastirma(x.get("kod")) == _kod_karsilastirma(kod)]
        if len(ayni) == 1:
            return kod
    yol = _metin(belge.get("yol")) or _metin(belge.get("dosya"))
    return yol or kod or _metin(belge.get("dosya")) or "belge"


def _kalan_adlar(yol: Path) -> list[str]:
    """Ad kalmis olabilecek yerler (adin kendisi yazilmaz); revizyon tarihcesindeki eski adlar sayilmaz."""
    doc = Document(str(yol))
    yerler = []
    for s in doc.sections:
        for parca in (s.header, s.first_page_header, s.even_page_header, s.footer, s.first_page_footer, s.even_page_footer):
            if not parca.is_linked_to_previous and any(
                    _kisi_adi_var("".join(t.text or "" for t in p.iter(qn("w:t")))) for p in parca._element.iter(qn("w:p"))):
                yerler.append("üst veya alt bilgi")
    for b in docx_duzelt.birimler(doc):
        if b.tur == "satir" and docx_duzelt._revizyon_tarihcesi_sutunlari(b.oge.getparent()) is not None:
            continue
        hucreler = b.metin if isinstance(b.metin, (list, tuple)) else [b.metin]
        if any(_kisi_adi_var(x) for x in hucreler):
            yerler.append("bir başlık veya altı" if _kisi_adi_var(b.bolum or "") else b.bolum or "kapak")
    return list(dict.fromkeys(yerler))


_KOD_ETIKETLERI = frozenset({"dokuman no", "dokuman kodu", "dokuman numarasi", "dok no", "belge no", "belge kodu"})
_KOD_BICIMI_RE = re.compile(r"[A-ZÇĞİÖŞÜ][\w.-]*[-.]\d+[\w.-]*")


_REV_ETIKETLERI = frozenset({"rev no", "revizyon no", "revizyon", "rev", "revizyon numarasi"})


def _antet_degerleri(yol: Path, etiketler: frozenset[str], bicim: re.Pattern[str]) -> list[str]:
    """Antet ve kapakta etiketin yaninda yazan degerler; ilk basliktan sonrasi (listeler) sayilmaz."""
    doc = Document(str(yol))
    satirlar: list[list[str]] = []
    for _, kok, _ in docx_duzelt._ust_alt_bolgeler(doc):
        satirlar += [list(docx_duzelt._satir_metni(tr)) for tr in kok.iter(qn("w:tr"))]
        satirlar += [[docx_duzelt._paragraf_metni(p)] for p in kok.iter(qn("w:p"))]
    for b in docx_duzelt.birimler(doc):
        if not b.bolum and not (
                b.tur == "satir" and docx_duzelt._revizyon_tarihcesi_sutunlari(b.oge.getparent()) is not None):
            satirlar.append(list(b.metin) if isinstance(b.metin, (list, tuple)) else [b.metin])
    degerler = []
    for hucreler in satirlar:
        for i, hucre in enumerate(hucreler):
            etiket, ayrac, deger = hucre.partition(":")
            bitisik = docx_duzelt._INLINE_REV_RE.match(hucre.strip()) if etiketler is _REV_ETIKETLERI else None
            if bitisik:                                 # "Rev. 01 / 2027-01-02"
                degerler.append(bitisik.group("rev"))
                continue
            if docx_duzelt._etiket_normal(etiket) not in etiketler:
                continue
            if not deger.strip():
                deger = hucreler[i + 1] if i + 1 < len(hucreler) else ""
            if bicim.fullmatch(deger.strip()):
                degerler.append(deger.strip())
    return list(dict.fromkeys(degerler))


def _antet_kodlari(yol: Path) -> list[str]:
    return _antet_degerleri(yol, _KOD_ETIKETLERI, _KOD_BICIMI_RE)


def antet_revizyonu(yol: Path) -> str:
    """Antetteki revizyon; farkli degerler varsa bos (tahmin edilmez)."""
    bulunan = {rev_degeri(x) for x in _antet_degerleri(
        yol, _REV_ETIKETLERI, re.compile(r"(?i:rev\.?\s*)?(?:[0-9]{1,3}(?:\.[0-9]{1,2})?|[A-Z])"))}
    return bulunan.pop() if len(bulunan) == 1 else ""


def rev_degeri(metin: str) -> str:
    """"Rev. 02", "Revizyon 02", "R.02" -> "02"."""
    return re.sub(r"^(?i:rev(?:[iİı]zyon)?(?:\s*no)?|r(?=\.))[.:\s]*(?=[0-9]|[A-Z]$)", "", metin.strip())


def _yanlis_antet_kodlari(yol: Path, kod: str) -> list[str]:
    return [x for x in _antet_kodlari(yol) if _kod_karsilastirma(x) != _kod_karsilastirma(kod)] if kod else []


def _elle_yaz(proje: Path, belge: str, islemler: list[str]) -> None:
    yol = proje / REVIZYON_KLASORU / "elle.json"
    yol.parent.mkdir(parents=True, exist_ok=True)
    veri: dict[str, list[str]] = {}
    if yol.is_file():
        try:
            mevcut = json.loads(yol.read_text(encoding="utf-8-sig"))
        except json.JSONDecodeError as exc:
            raise ValueError(f"elle.json okunamadı: {exc}") from exc
        if isinstance(mevcut, dict):
            veri = {k: list(v) for k, v in mevcut.items() if isinstance(k, str) and isinstance(v, list)}
        else:
            raise ValueError("elle.json: nesne olmalı")
    if islemler:
        veri[belge] = list(dict.fromkeys(islemler))
    else:
        veri.pop(belge, None)
    if veri:
        yol.write_text(json.dumps(veri, ensure_ascii=False, indent=2), encoding="utf-8")
    elif yol.exists():
        yol.unlink()


def _elle_dogrula(proje: Path) -> None:
    yol = proje / REVIZYON_KLASORU / "elle.json"
    if not yol.is_file():
        return
    try:
        veri = json.loads(yol.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"elle.json okunamadı: {exc}") from exc
    if not isinstance(veri, dict) or not all(
        isinstance(k, str) and isinstance(v, list)
        and all(isinstance(x, str) for x in v)
        for k, v in veri.items()
    ):
        raise ValueError("elle.json: belge anahtarları ve metin listeleri olmalı")


def _belge_uygula(
    kok: Path,
    kaynak_kok: Path,
    belge: dict[str, Any],
    kayit: list[dict[str, Any]],
    profil: dict[str, Any],
    dosyalar: list[tuple[Path, dict[str, Any]]],
    uretilen_adlar: set[str],
) -> dict[str, list[str]]:
    kod = _metin(belge.get("kod"))
    anahtar = _belge_anahtari(belge, kayit)
    sonuc = {"hatalar": [], "elle": []}
    eslesen_dosyalar = _degisiklik_eslesmeleri(belge, dosyalar)
    hatalar: list[str] = []
    if not eslesen_dosyalar:
        hatalar.append("değişiklik listesi yok; 00_HAFIZA/revizyon/<sıra>-<kod>.json yazın")
    elif len(eslesen_dosyalar) > 1:
        hatalar.append("iki değişiklik dosyası aynı belgeyi gösteriyor")
    veri = eslesen_dosyalar[0] if len(eslesen_dosyalar) == 1 else {}
    if not hatalar:
        hatalar.extend(degisiklik_dogrula(veri, belge, profil))

    if not hatalar:
        kaynak_yol = _kaynak_dosyasi(kaynak_kok, belge)
        if kaynak_yol is None:
            hatalar.append("kaynak dosya yolu güvenli biçimde bulunamadı")
        elif not kaynak_yol.is_file():
            hatalar.append("kaynak dosya bulunamadı")
        else:
            ozet = _metin(belge.get("ozet"))
            if not ozet:
                hatalar.append("plan --uygula --kaynak komutunu çalıştırın")
            elif _ozet(kaynak_yol) != ozet:
                hatalar.append("dosya plandan sonra değişmiş; planı yenileyin ve yeniden onaylatın")
            if not hatalar:
                hatalar.extend(docx_duzelt.onkontrol(str(kaynak_yol)))
    if hatalar:
        sonuc["hatalar"] = list(dict.fromkeys(hatalar))
        return sonuc

    kaynak_yol = _kaynak_dosyasi(kaynak_kok, belge)
    if kaynak_yol is None:
        sonuc["hatalar"] = ["kaynak dosya yolu güvenli biçimde bulunamadı"]
        return sonuc
    yeni_rev = _metin(veri.get("yeni_revizyon"))
    if not yeni_rev:
        mevcut_rev = _metin(belge.get("revizyon")) or _metin(veri.get("revizyon"))
        yeni_rev = docx_duzelt.revizyon_arttir(mevcut_rev) if mevcut_rev else None
    if not yeni_rev:
        sonuc["hatalar"] = ["revizyon düzeni anlaşılamadı; yeni_revizyon alanını yazın"]
        return sonuc

    yeni_kod = _son_kod(belge)
    ad = temiz_goreli(belge, kayit, kaynak_yol.name)
    izli = kok / "07_Denetim_Hazirlik" / "Izli_Kopyalar" / ad
    temiz = kok / REVIZYON_KLASORU / "temiz" / ad
    cift = str(izli.resolve()) + "\n" + str(temiz.resolve())
    if cift in uretilen_adlar:
        sonuc["hatalar"] = ["aynı adlı iki belge birbirini ezmez"]
        return sonuc
    uretilen_adlar.add(cift)
    if izli.exists() or temiz.exists():
        sonuc["hatalar"] = ["zaten var; yeniden üretmek için silin veya taşıyın"]
        return sonuc

    izli.parent.mkdir(parents=True, exist_ok=True)
    temiz.parent.mkdir(parents=True, exist_ok=True)
    hatalar, manuel = docx_duzelt.revize_et(
        str(kaynak_yol), veri["degisiklikler"], str(izli), str(temiz), yeni_rev, _metin(veri.get("aciklama")))
    if hatalar:
        sonuc["hatalar"] = hatalar
        return sonuc
    kalan = _kalan_adlar(temiz)
    if kalan:
        manuel.append(f"temiz kopyada kişi adı olabilir ({', '.join(kalan)}); unvanla değiştirin")
    yanlis = _yanlis_antet_kodlari(temiz, yeni_kod)
    if yanlis:
        manuel.append(f"antette {', '.join(yanlis)} yazıyor, belgenin kodu {yeni_kod}; antetteki kodu düzeltin")
    elif yeni_kod and not kod:
        manuel.append(f"belgeye {yeni_kod} kodunu yazın")
    elif yeni_kod != kod:
        kod_degisti = any(
            kod in str(x.get("eski", "")) or yeni_kod in str(x.get("yeni", ""))
            for x in veri.get("degisiklikler") or [] if isinstance(x, dict)
        )
        if not kod_degisti:
            manuel.append("antet ve metindeki eski kodu yenileyin")
    sonuc["elle"] = list(dict.fromkeys(x.removeprefix("elle: ") for x in manuel))
    _elle_yaz(kok, anahtar, sonuc["elle"])
    uretim_yolu = kok / REVIZYON_KLASORU / "uretim.json"
    on_bilgi._json_yaz(uretim_yolu, {**_nesne_oku(uretim_yolu), _metin(belge.get("yol")) or anahtar: {
        "ozet": _ozet(temiz), "elle": sonuc["elle"]}})
    return sonuc


def uygula(
    proje: str | os.PathLike[str],
    kaynak: str | os.PathLike[str],
    belge_kodu: str | None = None,
) -> dict[str, dict[str, list[str]]]:
    kok = Path(proje)
    profil = _profil(kok)
    kayit = _kayit(kok)
    sonuc: dict[str, dict[str, list[str]]] = {}
    _elle_dogrula(kok)

    k2 = onay_hatalari(profil, kok)
    if k2:
        raise ValueError("\n".join(k2))

    secilen = kayit
    if belge_kodu is not None:
        kod = _metin(belge_kodu)
        secilen = [b for b in kayit if _kod_karsilastirma(b.get("kod")) == _kod_karsilastirma(kod)]
        if not secilen:
            raise ValueError(f"{kod}: yanlış belge kodu")
        if not any(b.get("yontem") == "yerinde" for b in secilen):
            neden = "okunamadı" if secilen[0].get("okundu") is not True else f"yöntemi {_metin(secilen[0].get('yontem'))}"
            raise ValueError(f"{kod}: belge {neden}; uygula yalnız yerinde yöntemi içindir")

    kaynak_kok = Path(kaynak).resolve()
    if not kaynak_kok.is_dir():
        raise ValueError("kaynak klasörü bulunamadı")

    dosyalar = degisiklik_dosyalari(kok)
    uretilen_adlar: set[str] = set()

    for belge in secilen:
        if belge.get("yontem") == "yerinde":
            sonuc[_belge_anahtari(belge, kayit)] = _belge_uygula(
                kok, kaynak_kok, belge, kayit, profil, dosyalar, uretilen_adlar)
    return sonuc


def k2_hatalari(profil: dict[str, Any], proje: str | os.PathLike[str]) -> list[str]:
    kok = Path(proje)
    kayit_yolu = kok / BELGE_DOSYASI
    if not kayit_yolu.is_file():
        return []
    ret: list[str] = []
    onaylar = profil.get("onaylar") if isinstance(profil.get("onaylar"), dict) else {}
    revizyon = onaylar.get("revizyon")
    if not _tarih_bicimi(revizyon):
        ret.append("onaylar.revizyon: YYYY-AA-GG biçiminde geçerli tarih olmalı")

    kayit = _kayit(kok)
    onaylanan = _nesne_oku(_plan_yolu(kok)).get("ozet")
    if kayit and not onaylanan:
        ret.append("revizyon planı uygulanmamış; plan --uygula komutunu çalıştırıp kullanıcıya onaylatın")
    elif onaylanan and onaylanan != _plan_ozeti(kayit):
        ret.append("revizyon planı değişmiş; plan --uygula komutunu yeniden çalıştırıp kullanıcıya onaylatın")
    for belge in kayit:
        dosya = _metin(belge.get("dosya")) or "adsız belge"
        if belge.get("okundu") is not True:
            continue
        if any(_GUVENSIZ_KOD_RE.search(_metin(belge.get(a))) for a in ("kod", "yeni_kod", "hedef")):
            ret.append(f"{dosya}: {KOD_ENGEL}")
        method = _metin(belge.get("yontem"))
        if method not in YONTEMLER:
            ret.append(f"{dosya}: okunmuş belgede geçerli yontem alanı bulunmalı")
            continue
        uzanti = _dosya_uzanti(dosya)
        if method == "yerinde" and uzanti != ".docx":
            ret.append(f"{dosya}: yerinde yöntem yalnız .docx belgesi için geçerli")
        if method == "yeniden":
            hedef = _metin(belge.get("hedef"))
            if not hedef:
                ret.append(f"{dosya}: yeniden belgesi için hedef bulunmalı")
            elif not _gecerli_hedef(hedef):
                ret.append(f"{dosya}: hedef üretim kodu biçiminde olmalı (ör. YS-PR-04)")
    return ret


def onay_hatalari(profil: dict[str, Any], proje: str | os.PathLike[str]) -> list[str]:
    """Uretim yapan komutlarin on kosulu: K2 kayitlari ve dokuman plani onayi."""
    onaylar = profil.get("onaylar") if isinstance(profil.get("onaylar"), dict) else {}
    return k2_hatalari(profil, proje) + (
        [] if _tarih_bicimi(onaylar.get("plan")) else ["onaylar.plan: YYYY-AA-GG biçiminde geçerli tarih olmalı"])


def _arg_parser() -> hafiza._ArgParser:
    ap = hafiza._ArgParser(prog="revizyon.py", description="Mevcut belge revizyon planı")
    alt = ap.add_subparsers(dest="komut", required=True)
    plan_ap = alt.add_parser("plan", help="Revizyon planı Excel dosyası üret")
    plan_ap.add_argument("--proje", required=True)
    plan_ap.add_argument("--uygula", action="store_true")
    plan_ap.add_argument("--kaynak")
    uygula_ap = alt.add_parser("uygula", help="Revizyon değişikliklerini uygula")
    uygula_ap.add_argument("--proje", required=True)
    uygula_ap.add_argument("--kaynak", required=True)
    uygula_ap.add_argument("--belge")
    iz_ap = alt.add_parser("iz", help="Eski belgede kalan hüküm izini taslakla veya doğrula")
    iz_ap.add_argument("--proje", required=True)
    iz_ap.add_argument("--kaynak", required=True)
    iz_ap.add_argument("--belge", required=True)
    iz_ap.add_argument("--dogrula", action="store_true")
    birlestir_ap = alt.add_parser("birlestir", help="Korunan, yerinde düzeltilen ve yeni belgeleri tek sette birleştir")
    birlestir_ap.add_argument("--proje", required=True)
    birlestir_ap.add_argument("--kaynak", required=True)
    birlestir_ap.add_argument("--set", dest="uretilen_set", required=True)
    birlestir_ap.add_argument("--cikti", required=True)
    return ap


def main(argv: list[str] | None = None) -> int:
    hafiza._utf8_konsol()
    try:
        args = _arg_parser().parse_args(argv)
        if args.komut == "plan":
            if args.uygula:
                for mesaj in plan_uygula(args.proje, args.kaynak):
                    print(mesaj)
            else:
                yol = plan(args.proje)
                print(f"TAMAM: {yol}")
            return 0
        if args.komut == "uygula":
            ret = uygula(args.proje, args.kaynak, args.belge)
            reddedildi = False
            for anahtar, sonuc in ret.items():
                hatalar = sonuc["hatalar"]
                manuel = sonuc["elle"]
                if hatalar:
                    reddedildi = True
                    print(f"RET: {anahtar}: {'; '.join(hatalar)}")
                else:
                    print(f"TAMAM: {anahtar}")
                for x in manuel:
                    print(f"ELLE: {anahtar}: {x}")
            return 2 if reddedildi else 0
        if args.komut == "iz":
            import hukum_izi
            if args.dogrula:
                hatalar = hukum_izi.dogrula(args.proje, args.belge, args.kaynak)
                if hatalar:
                    for hata in hatalar:
                        print(f"RET: {args.belge}: {hata}")
                    return 2
                print(f"TAMAM: {args.belge}")
                return 0
            yol = hukum_izi.taslak(args.proje, args.belge, args.kaynak)
            print(f"TAMAM: {yol}")
            return 0
        if args.komut == "birlestir":
            import set_birlestir
            sonuc = set_birlestir.birlestir(args.proje, args.kaynak, args.uretilen_set, args.cikti)
            belgeler = sonuc["belgeler"]
            koru_n = sum(1 for b in belgeler if b.get("kaynak") == "koru")
            yerinde_n = sum(1 for b in belgeler if b.get("kaynak") == "yerinde")
            yeni_n = sum(1 for b in belgeler if b.get("kaynak") == "yeni")
            durum = "EKSİK SET" if sonuc["eksik"] else "TAMAM"
            print(f"{durum}: {koru_n} korundu, {yerinde_n} yerinde, {yeni_n} yeni -> {args.cikti}")
            for x in sonuc["eksik"]:
                print(f"EKSİK: {x}")
            for x in sonuc["elle"]:
                print(f"ELLE: {x}")
            return 2 if sonuc["eksik"] else 0
        return 1
    except on_bilgi.ProfilYok as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 1
    except (OSError, ValueError) as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
