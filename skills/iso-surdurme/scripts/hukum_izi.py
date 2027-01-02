#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Eski belgelerdeki sayısal, süre, yetki ve istisna kurallarının yeni belgede korunmasını izler."""
from __future__ import annotations

from collections import Counter
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

_BU_KLASOR = os.path.dirname(os.path.abspath(__file__))
if _BU_KLASOR not in sys.path:
    sys.path.insert(0, _BU_KLASOR)

from docx import Document

import docx_duzelt
import hafiza
import on_bilgi
import revizyon

IZ_KLASORU = Path("00_HAFIZA") / "revizyon"

_TR_HARF = "a-zçğıöşü"


def _yazi_sayilar() -> dict[str, str]:
    """1-199 ve yuzun katlari; "kırk sekiz" ve "kırksekiz" yazimlari."""
    birler = ["", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz"]
    onlar = ["", "on", "yirmi", "otuz", "kırk", "elli", "altmış", "yetmiş", "seksen", "doksan"]
    sonuc: dict[str, str] = {}
    for n in [*range(1, 200), *range(200, 1000, 100)]:
        yuz = [] if n < 100 else ["yüz"] if n < 200 else [birler[n // 100], "yüz"]
        parca = [x for x in (*yuz, onlar[n // 10 % 10], birler[n % 10]) if x]
        sonuc[" ".join(parca)] = sonuc["".join(parca)] = str(n)
    return sonuc


_YAZI_SAYILAR = _yazi_sayilar()
_YAZI_SAYI_ALT = "|".join(re.escape(k) for k in sorted(_YAZI_SAYILAR, key=len, reverse=True))
_SURE_BIRIM_ALT = (
    r"iş\s+gün(?:ü|ünde|üne|ünden|lük)?"
    r"|gün(?:de|den|e|ü|ün|dür|lük)?"
    r"|hafta(?:da|dan|ya|yı|nın|lık)?"
    r"|ay(?:da|dan|a|ı|ın|dır|lık)?"
    r"|yıl(?:da|dan|a|ı|ın|dır|lık)?"
    r"|saat(?:te|ten|e|i|in|tir|lik)?"
    r"|dakika(?:da|dan|ya|yı|lık)?"
)
_BIRIM_ALT = (
    r"tl|try|usd|eur|₺|€|\$|db|°c|"
    + _SURE_BIRIM_ALT
    + r"|dk|saniye|kg|mg|km|cm|mm|m²|m2|lt|ppm|bar|lüks|lux|kw|mb|gb|tb"
)
_PARANTEZ_YAZI = rf"(?:\s*\([{_TR_HARF}\s]{{2,40}}\))?"
_PARANTEZ_SAYI_RE = re.compile(rf"\s*\((?:{_YAZI_SAYI_ALT})\)\s*")

_KISALTMA_RE = re.compile(
    r"(?:^|[\s(\[/])(?:md|mad|m|vb|vs|bkz|ör|örn|s|sf|sy|dr|sn|no|rev|ltd|şti|a\.ş|inc|co)$"
)
_YUZDE_RE = re.compile(
    r"(?:%\s*(?P<p1>\d+(?:[.,]\d+)?)"
    r"|(?<![\d.,])(?P<p2>\d+(?:[.,]\d+)?)\s*%"
    rf"|(?<![{_TR_HARF}])yüzde\s+(?P<p3>\d+(?:[.,]\d+)?))(?![\d%])"
)
_SIKLIK_RE = re.compile(
    rf"(?<![{_TR_HARF}\d])(?:"
    rf"(?:her\s+)?(?:(?:\d+|{_YAZI_SAYI_ALT})\s+)?(?:yılda|ayda|haftada|günde|saatte)\s+bir"
    rf"|her\s+(?:(?:\d+|{_YAZI_SAYI_ALT})\s+)?(?:iş\s+günü|yıl|ay|hafta|gün)"
    rf"|yıllık|aylık|haftalık|günlük"
    rf")(?![{_TR_HARF}])"
)
_SAYI_BIRIM_RE = re.compile(
    rf"(?<![\d.,{_TR_HARF}])"
    r"(?P<isaret>\+|-(?=\d+(?:[.,]\d+)?\s*°c))?"
    r"(?P<sayi>\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:[.,]\d+)?)"
    rf"{_PARANTEZ_YAZI}\s*(?P<birim>{_BIRIM_ALT})"
    rf"(?![{_TR_HARF}])"
)
_YAZILI_SURE_RE = re.compile(
    rf"(?<![{_TR_HARF}])(?P<sayi>{_YAZI_SAYI_ALT})\s+(?P<birim>{_SURE_BIRIM_ALT})(?![{_TR_HARF}])"
)
_KOD_RE = re.compile(
    r"(?<![A-Za-z0-9ÇĞİÖŞÜçğıöşü])"
    r"(?:\d{2}-)?(?:[A-ZÇĞİÖŞÜ]{2,4}[.-]){0,2}[A-ZÇĞİÖŞÜ]{2,4}[.-]\d{2}"
    r"(?![A-Za-z0-9ÇĞİÖŞÜçğıöşü])"
)
_ISTISNA_RE = re.compile(
    rf"(?<![{_TR_HARF}])(?:hariç|dışında(?:ki)?|acil\s+durum(?:da|larda)"
    rf"|istisna[{_TR_HARF}]*|olmadıkça|kaydıyla|aksi\s+h[âa]lde)(?![{_TR_HARF}])"
)
_ZORUNLULUK_RE = re.compile(
    rf"(?<![{_TR_HARF}])(?:yasaktır|zorunludur|yapılamaz)(?![{_TR_HARF}])"
)
_ATIF_RE = re.compile(
    r"(?:(?:ts\s+en\s+)?[iı]so(?:/[iı]ec)?\s*\d+(?:-\d+)?(?::\d{4})?(?:\+amd\s*\d+:\d{4})?"
    r"|\b\d{3,5}\s+sayılı)\b"
)
_ROL_EK = (
    r"(?:['\u2019]?"
    r"(?:l[ae]r)?"
    r"(?:n?[ıiuü]n|n?[ae]|n?[ıiuü]|y[aeıiuü]|n?[dt][ae](?:ki)?|n?[dt][ae]n|y?l[ae]|n?c[ae])?"
    r"(?:[dt][ıiuü]r)?"
    r")?"
)
_ZAYIF_CIKARMA_RE = re.compile(r"^(?:gereksiz|kısaltma|sadeleştirme|tekrar)")
_BIRIM_KOKLER = (
    (re.compile(rf"^iş\s+gün[{_TR_HARF}]*$"), "iş günü"),
    (re.compile(r"^gün(?:de|den|e|ü|ün|dür|lük)?$"), "gün"),
    (re.compile(r"^hafta(?:da|dan|ya|yı|nın|lık)?$"), "hafta"),
    (re.compile(r"^ay(?:da|dan|a|ı|ın|dır|lık)?$"), "ay"),
    (re.compile(r"^yıl(?:da|dan|a|ı|ın|dır|lık)?$"), "yıl"),
    (re.compile(r"^saat(?:te|ten|e|i|in|tir|lik)?$"), "saat"),
    (re.compile(r"^dakika(?:da|dan|ya|yı|lık)?$|^dk$"), "dakika"),
)
_IMZA_TABLO_ETIKETLER = frozenset({
    "hazirlayan", "hazirlayanlar", "kontrol eden", "kontrol", "gozden geciren", "onaylayan", "onay",
    "tarih", "tarihi", "unvan", "unvani",
    "imza", "imzasi", "imza / kase", "imza/kase",
    "ad soyad", "adi soyadi", "ad / soyad", "ad/soyad", "ad-soyad", "isim soyisim",
    "adi soyadi / imza", "ad soyad / imza", "adi soyadi/imza", "ad soyad/imza",
})
_IMZA_BASLIKLARI = frozenset(x for x in _IMZA_TABLO_ETIKETLER if "soyad" in x or x.startswith("imza"))
_ANTET_TABLO_ETIKETLER = frozenset({
    "dokuman no", "dokuman kodu", "dok no", "revizyon no", "rev no",
    "yayin tarihi", "ilk yayin tarihi", "yururluk tarihi",
})
_ATLANACAK_BOLUMLER = (
    "içindekiler", "revizyon tarihçesi", "değişiklik tarihçesi", "değişiklik geçmişi",
)


def _temiz(metin: str) -> str:
    return re.sub(r"\s+", " ", metin.replace("I\u0307", "İ").replace("\u00ad", "")).strip()


def _tr_lower(metin: str) -> str:
    return hafiza._tr_lower(metin)


def _baslik_normal(metin: str) -> str:
    return _tr_lower(re.sub(r"^\d+(?:\.\d+)*\.?\s+", "", _temiz(metin)))


def _dilim(kaynak: str, kucuk: str, bas: int, son: int) -> str:
    return _temiz(kaynak[bas:son] if len(kaynak) == len(kucuk) else kucuk[bas:son])


def _cumle_bolunur(metin: str, indeks: int) -> bool:
    ch = metin[indeks]
    if ch in ";\n\r":
        return True
    if ch != ".":
        return False
    sonraki = metin[indeks + 1:]
    if sonraki and sonraki[0].isalnum():
        return False
    onceki = _tr_lower(metin[:indeks])
    if _KISALTMA_RE.search(onceki):
        return False
    if re.search(r"(?:^|\n)\s*\d+(?:\.\d+)*$", onceki):
        return False
    if re.search(r"(?:^|\s)\d{1,2}$", onceki) and re.match(rf"^[ \t]+[{_TR_HARF}]", _tr_lower(sonraki)):
        return False
    return True


def cumlelere_bol(metin: str) -> list[str]:
    parcalar: list[str] = []
    bas = 0
    for i in range(len(metin)):
        if _cumle_bolunur(metin, i):
            parca = metin[bas:i].strip()
            if parca:
                parcalar.append(parca)
            bas = i + 1
    son = metin[bas:].strip()
    if son:
        parcalar.append(son)
    return parcalar


def _roller(profil: dict[str, Any] | None) -> list[str]:
    if not isinstance(profil, dict):
        return []
    roller: list[str] = []
    for rol in profil.get("roller") or []:
        if isinstance(rol, dict):
            ad = rol.get("unvan") or rol.get("rol")
            if isinstance(ad, str) and ad.strip():
                roller.append(_temiz(ad))
    firma = profil.get("firma")
    if isinstance(firma, dict) and isinstance(firma.get("roller"), dict):
        roller.extend(_temiz(str(x)) for x in firma["roller"].values() if str(x).strip())
    return list(dict.fromkeys(roller))


def _rol_eslesmesi(metin: str, roller: list[str]) -> list[str]:
    bulunan: list[str] = []
    kucuk = _tr_lower(metin)
    for rol in roller:
        temiz = _temiz(rol)
        if not temiz:
            continue
        temel = re.escape(_tr_lower(temiz))
        desen = re.compile(rf"(?<![{_TR_HARF}]){temel}{_ROL_EK}(?![{_TR_HARF}])")
        if desen.search(kucuk):
            bulunan.append(temiz)
    return bulunan


def _birim_kok(birim: str) -> str:
    for desen, kok in _BIRIM_KOKLER:
        if desen.fullmatch(birim):
            return kok
    return birim


def _sayi_normal(sayi: str) -> str:
    return re.sub(r"(?<=\d)\.(?=\d{3}(?!\d))", "", sayi).replace(",", ".")


def _oge_normal(oge: str) -> str:
    s = _temiz(_PARANTEZ_SAYI_RE.sub(" ", _tr_lower(_temiz(oge))))
    kosul = re.search(r"\([^)]*\)", s)         # "30 (tatil hariç) gün": kosul da aranir
    if kosul:
        return f"{_oge_normal(s.replace(kosul.group(0), ' '))} {kosul.group(0)}"
    m_yuz = _YUZDE_RE.fullmatch(s)
    if m_yuz:
        num = m_yuz.group("p1") or m_yuz.group("p2") or m_yuz.group("p3")
        return f"%{_sayi_normal(num)}"
    m_say = _SAYI_BIRIM_RE.fullmatch(s)
    if m_say:
        isaret = m_say.group("isaret") or ""
        return f"{isaret}{_sayi_normal(m_say.group('sayi'))} {_birim_kok(m_say.group('birim'))}"
    m_yaz = _YAZILI_SURE_RE.fullmatch(s)
    if m_yaz:
        return f"{_YAZI_SAYILAR[m_yaz.group('sayi')]} {_birim_kok(m_yaz.group('birim'))}"
    m_sik = re.match(rf"^(her\s+)?({_YAZI_SAYI_ALT})\s+(.+)$", s)
    if m_sik:
        return f"{m_sik.group(1) or ''}{_YAZI_SAYILAR[m_sik.group(2)]} {m_sik.group(3)}"
    return s


def _aranacak_oge_mi(oge: str) -> bool:
    s = _tr_lower(_temiz(oge))
    if not s or s.startswith("atıf:"):
        return False
    s_sade = _temiz(re.sub(r"\s*\([^)]*\)\s*", " ", s))
    return bool(
        _YUZDE_RE.fullmatch(s_sade)
        or _SIKLIK_RE.fullmatch(s_sade)
        or _SAYI_BIRIM_RE.fullmatch(s_sade)
        or _YAZILI_SURE_RE.fullmatch(s_sade)
    )


def _emir_kipi_mi(cumle: str) -> bool:
    sozcukler = re.findall(rf"[{_TR_HARF}]+", _tr_lower(cumle))
    return bool(
        sozcukler
        and len(sozcukler[-1]) >= 4
        and re.search(r"(?:ır|ir|ur|ür|ar|er|malıdır|melidir)$", sozcukler[-1])
    )


def _nicel_ogeler(temiz: str, kucuk: str) -> list[str]:
    """Yuzde, siklik, sayi+birim ve yazili sure ogelerini cakismasiz cikarir."""
    araliklar: list[tuple[int, int, str]] = []
    for m in _YUZDE_RE.finditer(kucuk):
        num = m.group("p1") or m.group("p2") or m.group("p3")
        araliklar.append((m.start(), m.end(), f"%{num}"))
    for m in _SIKLIK_RE.finditer(kucuk):
        araliklar.append((m.start(), m.end(), _dilim(temiz, kucuk, m.start(), m.end())))
    for m in _SAYI_BIRIM_RE.finditer(kucuk):
        if m.group("birim").startswith("yıl") and re.fullmatch(r"(?:19|20)\d{2}", m.group("sayi")):
            continue
        araliklar.append((m.start(), m.end(), _dilim(temiz, kucuk, m.start(), m.end())))
    for m in _YAZILI_SURE_RE.finditer(kucuk):
        araliklar.append((m.start(), m.end(), _dilim(temiz, kucuk, m.start(), m.end())))

    araliklar.sort(key=lambda x: (x[0], -(x[1] - x[0])))
    secilen: list[str] = []
    son_bitis = -1
    for bas, son, metin in araliklar:
        if bas < son_bitis:
            continue
        secilen.append(metin)
        son_bitis = son
    return secilen


def ogeler(metin: str, roller: list[str] | tuple[str, ...] = ()) -> list[tuple[str, str]]:
    if not isinstance(metin, str) or not metin.strip():
        return []
    bulunan: list[tuple[str, str]] = []
    for cumle in cumlelere_bol(metin) or [metin]:
        temiz = _temiz(cumle)
        kucuk = _tr_lower(temiz)
        adaylar = _nicel_ogeler(temiz, kucuk)
        adaylar.extend(m.group(0) for m in _KOD_RE.finditer(temiz))
        adaylar.extend(_rol_eslesmesi(temiz, list(roller)))
        adaylar.extend(_dilim(temiz, kucuk, m.start(), m.end()) for m in _ISTISNA_RE.finditer(kucuk))
        adaylar.extend(_dilim(temiz, kucuk, m.start(), m.end()) for m in _ZORUNLULUK_RE.finditer(kucuk))
        sozcukler = re.findall(r"[A-Za-zÇĞİÖŞÜçğıöşü]+", temiz)
        if sozcukler and len(sozcukler[-1]) >= 5 and _tr_lower(sozcukler[-1]).endswith(("maz", "mez")):
            adaylar.append(sozcukler[-1])
        adaylar.extend(
            "atıf:" + _dilim(temiz, kucuk, m.start(), m.end())
            for m in _ATIF_RE.finditer(kucuk)
        )
        for aday in dict.fromkeys(adaylar):
            bulunan.append((aday, cumle))
    return bulunan


def _ad_degistir(metin: str) -> str:
    if not revizyon._kisi_adi_var(metin):
        return metin
    temiz = on_bilgi._temizle(metin).replace(on_bilgi._KISI_YERINE, "[ad]")
    return revizyon._AD_SOYAD_RE.sub(
        lambda m: m.group(0) if on_bilgi._korunur(m.group(0).split()[-1]) else "[ad]",
        temiz,
    )


def _etiketler(hucreler: Any) -> set[str]:
    return {docx_duzelt._etiket_normal(h.text.strip().splitlines()[0].split(":", 1)[0])
            for h in hucreler if h.text.strip()}


def _meta_tablo_mu(tbl: Any) -> bool:
    """Antet veya imza tablosu. Yetki matrisi ("İşlem | Hazırlayan | Onaylayan") kural tasir, sayilmaz."""
    hepsi = _etiketler(h for satir in tbl.rows for h in satir.cells)
    if len(hepsi & _ANTET_TABLO_ETIKETLER) >= 2:
        return True
    # "Aşama | Ad Soyad | Unvan | Tarih": ilk satır başlık, ilk sütun hazırlayan/onaylayan
    asamalar = _etiketler(s.cells[0] for s in list(tbl.rows)[1:] if s.cells)
    if asamalar and asamalar <= _IMZA_TABLO_ETIKETLER and _etiketler(tbl.rows[0].cells) & _IMZA_BASLIKLARI:
        return True
    return any(
        kenar and kenar <= _IMZA_TABLO_ETIKETLER
        for kenar in (_etiketler(tbl.rows[0].cells), _etiketler(s.cells[0] for s in tbl.rows if s.cells)))


def _baslik_satiri_mi(satir: Any) -> bool:
    metin = " | ".join(h.text for h in satir.cells)
    return not any(not o.startswith("atıf:") for o, _ in ogeler(metin)) and not _emir_kipi_mi(metin)


def _atlanacak_satirlar(doc: Document) -> set[Any]:
    atla: set[Any] = set()
    for tbl in doc.tables:
        satirlar = tbl.rows
        if not satirlar:
            continue
        if docx_duzelt._revizyon_tarihcesi_sutunlari(tbl._element) is not None or _meta_tablo_mu(tbl):
            atla.update(r._tr for r in satirlar)
        elif _baslik_satiri_mi(satirlar[0]):
            atla.add(satirlar[0]._tr)
    return atla


def _atlanacak_bolum_mu(bolum: str) -> bool:
    return _baslik_normal(bolum).startswith(_ATLANACAK_BOLUMLER)


def hukumler(yol: Path, roller: list[str] | tuple[str, ...] = ()) -> list[dict[str, Any]]:
    yol = Path(yol)
    if not yol.is_file():
        raise ValueError(f"belge bulunamadı: {yol}")
    if yol.suffix.lower() != ".docx":
        raise ValueError(f"belge .docx biçiminde değil: {yol.name}")
    try:
        doc = Document(str(yol))
    except Exception as exc:
        raise ValueError(f"belge okunamadı ({yol.name}): {exc}") from exc

    atla_satir = _atlanacak_satirlar(doc)
    sonuc: list[dict[str, Any]] = []
    for birim in docx_duzelt.birimler(doc):
        if _atlanacak_bolum_mu(birim.bolum):
            continue
        if birim.tur == "satir":
            if birim.oge in atla_satir:
                continue
            parcalar = [_temiz(str(h)) for h in birim.metin if _temiz(str(h))]
            if not parcalar:
                continue
            satirlar = [" | ".join(parcalar)]
        else:
            metin = _temiz(str(birim.metin))
            if not metin or (birim.bolum and metin == _temiz(birim.bolum)):
                continue
            if _baslik_normal(metin).startswith(_ATLANACAK_BOLUMLER):
                continue
            satirlar = cumlelere_bol(metin)

        for satir in satirlar:
            oge_listesi = ogeler(satir, roller)
            if not oge_listesi and not _emir_kipi_mi(satir):
                continue
            sonuc.append({
                "bolum": _temiz(birim.bolum),
                "hukum": _ad_degistir(_temiz(satir)),
                "ogeler": list(dict.fromkeys(oge for oge, _ in oge_listesi)),
            })
    return sonuc


def _kaynak_kayitlari(proje: Path, hedef: str) -> list[dict[str, Any]]:
    hedef_k = revizyon._kod_karsilastirma(hedef)
    return [
        belge for belge in revizyon._kayit(proje)
        if belge.get("yontem") == "yeniden"
        and revizyon._kod_karsilastirma(belge.get("hedef")) == hedef_k
    ]


def _kayit_kodu(kayit: dict[str, Any]) -> str:
    return _temiz(str(kayit.get("kod") or kayit.get("dosya") or kayit.get("yol") or ""))


def _kaynak_eslestir(kayit: dict[str, Any], kaynaklar: list[dict[str, Any]]) -> dict[str, Any] | None:
    yol = revizyon._norm_yol(kayit.get("yol"))
    if yol:
        for k in kaynaklar:
            if isinstance(k, dict) and revizyon._norm_yol(k.get("dosya")) == yol:
                return k
    kod = revizyon._kod_karsilastirma(kayit.get("kod"))
    if kod:
        for k in kaynaklar:
            if isinstance(k, dict) and revizyon._kod_karsilastirma(k.get("kod")) == kod:
                return k
    ad = revizyon._dosya_adi(kayit.get("dosya")) or revizyon._dosya_adi(kayit.get("yol"))
    if ad:
        for k in kaynaklar:
            if isinstance(k, dict) and revizyon._dosya_adi(k.get("dosya")) == ad:
                return k
    return None


def iz_yolu_bul(proje: Path, hedef: str) -> Path:
    """Hedefin iz dosyasi; kod noktali veya tireli yazilmis olabilir."""
    hedef_k = revizyon._kod_karsilastirma(hedef)
    for yol in sorted((Path(proje) / IZ_KLASORU).glob("iz-*.json")):
        if revizyon._kod_karsilastirma(yol.stem.removeprefix("iz-")) == hedef_k:
            return yol
    return Path(proje) / IZ_KLASORU / f"iz-{hedef}.json"


def taslak(proje: str | os.PathLike[str], hedef: str, kaynak: str | os.PathLike[str]) -> Path:
    kok = Path(proje)
    hedef = hedef.strip()
    if kaynak is None:
        raise ValueError("kaynak klasörü gerekli")
    kaynak_kok = Path(kaynak).resolve()
    if not kaynak_kok.is_dir():
        raise ValueError(f"kaynak klasörü bulunamadı: {kaynak}")

    kayitlar = _kaynak_kayitlari(kok, hedef)
    if not kayitlar:
        raise ValueError(f"{hedef}: hedefe bağlı yeniden yazılacak belge bulunamadı")

    if not revizyon._gecerli_hedef(hedef):
        raise ValueError(f"{hedef}: hedef üretim kodu biçiminde olmalı (ör. YS-PR-04)")
    roller = _roller(revizyon._profil(kok))
    iz_yolu = iz_yolu_bul(kok, hedef)
    eski = revizyon._nesne_oku(iz_yolu)     # bozuksa durur; denetci notlarinin uzerine yazilmaz
    eski_kaynaklar = eski.get("kaynaklar") if isinstance(eski.get("kaynaklar"), list) else []

    kaynaklar: list[dict[str, Any]] = []
    hukumler_toplam: list[dict[str, Any]] = []
    for kayit in kayitlar:
        kod = _kayit_kodu(kayit)
        yol = revizyon._kaynak_dosyasi(kaynak_kok, kayit)
        if yol is None or not yol.is_file():
            raise ValueError(f"{kod or 'belge'}: kaynak dosya bulunamadı")
        guncel_ozet = revizyon._ozet(yol)
        plan_ozet = _temiz(str(kayit.get("ozet") or ""))
        if plan_ozet and plan_ozet != guncel_ozet:
            raise ValueError(f"{kod}: dosya plandan sonra değişmiş; planı yenileyin ve yeniden onaylatın")
        goreli = yol.resolve().relative_to(kaynak_kok).as_posix()
        elle = yol.suffix.lower() != ".docx"
        kaynak_kaydi: dict[str, Any] = {
            "dosya": goreli,
            "kod": kod,
            "ozet": guncel_ozet,
            "elle": elle,
        }
        if elle:
            eski_k = _kaynak_eslestir(kayit, eski_kaynaklar)
            kaynak_kaydi["elle_tamam"] = bool(eski_k and eski_k.get("elle_tamam") is True)
        kaynaklar.append(kaynak_kaydi)
        if not elle:
            for h in hukumler(yol, roller):
                hukumler_toplam.append({
                    "no": 0,
                    "kaynak": kod,
                    "bolum": h["bolum"],
                    "hukum": h["hukum"],
                    "ogeler": h["ogeler"],
                    "yeni_yer": "",
                    "cikarma_nedeni": "",
                    "denetci": "",
                    "denetci_notu": "",
                })

    elle_kodlar = {revizyon._kod_karsilastirma(k["kod"]) for k in kaynaklar if k["elle"]}
    if isinstance(eski.get("hukumler"), list):
        eski_kuyruk: dict[tuple[str, str], list[dict[str, Any]]] = {}
        elle_hukumler: list[dict[str, Any]] = []
        for onceki in eski["hukumler"]:
            if not isinstance(onceki, dict):
                continue
            k_kod = _temiz(str(onceki.get("kaynak") or ""))
            if revizyon._kod_karsilastirma(k_kod) in elle_kodlar:
                elle_hukumler.append(dict(onceki))
                continue
            anahtar = (k_kod, _temiz(str(onceki.get("hukum") or "")))
            eski_kuyruk.setdefault(anahtar, []).append(onceki)

        for h in hukumler_toplam:
            anahtar = (_temiz(h["kaynak"]), _temiz(h["hukum"]))
            liste = eski_kuyruk.get(anahtar)
            if liste:
                onceki = liste.pop(0)
                for alan in ("yeni_yer", "cikarma_nedeni", "denetci", "denetci_notu"):
                    h[alan] = onceki.get(alan, "")

        hukumler_toplam.extend(elle_hukumler)
        for kalanlar in eski_kuyruk.values():
            for onceki in kalanlar:
                satir = dict(onceki)
                satir["kaynakta_yok"] = True
                hukumler_toplam.append(satir)

    for i, h in enumerate(hukumler_toplam, start=1):
        h["no"] = i

    veri: dict[str, Any] = {"hedef": hedef, "kaynaklar": kaynaklar, "hukumler": hukumler_toplam}
    if "elle_tamam" in eski:
        veri["elle_tamam"] = eski["elle_tamam"]
    iz_yolu.parent.mkdir(parents=True, exist_ok=True)
    iz_yolu.write_text(json.dumps(veri, ensure_ascii=False, indent=2), encoding="utf-8")
    return iz_yolu


def _hedef_dosyalari(proje: Path, hedef: str) -> list[Path]:
    klasor = proje / "03_YS_DOKUMANLARI"
    if not klasor.is_dir():
        return []
    hedef_k = revizyon._kod_karsilastirma(hedef)
    return [
        x for x in sorted(klasor.rglob("*"))
        if x.is_file() and x.suffix.lower() in (".md", ".json") and revizyon._kod_karsilastirma(x.stem) == hedef_k and "_to_delete" not in x.parts
    ]


def _json_gez(veri: Any, metinler: list[str], basliklar: set[str]) -> None:
    if isinstance(veri, str):
        if veri.strip():
            metinler.append(veri)
    elif isinstance(veri, dict):
        if "deger" in veri and "birim" in veri:
            deger = str(veri.get("deger") or "").strip()
            birim = str(veri.get("birim") or "").strip()
            if deger and birim:
                metinler.append(f"{deger} {birim}")
        for k, v in veri.items():
            k_kucuk = _tr_lower(str(k))
            if any(t in k_kucuk for t in ("baslik", "başlık", "bolum", "bölüm")):
                if isinstance(v, str) and v.strip():
                    basliklar.add(_baslik_normal(v))
                elif isinstance(v, list):
                    basliklar.update(_baslik_normal(s) for s in v if isinstance(s, str) and s.strip())
            _json_gez(v, metinler, basliklar)
    elif isinstance(veri, list):
        for v in veri:
            _json_gez(v, metinler, basliklar)


def _yeni_metin(proje: Path, hedef: str) -> tuple[bool, str]:
    dosyalar = _hedef_dosyalari(Path(proje), hedef)
    if not dosyalar:
        return False, ""
    metinler: list[str] = []
    basliklar: set[str] = set()
    for yol in dosyalar:
        if yol.suffix.lower() == ".json":
            veri = json.loads(yol.read_text(encoding="utf-8-sig"))
            _json_gez(veri, metinler, basliklar)
        else:
            metinler.append(yol.read_text(encoding="utf-8-sig"))
    return bool(metinler), "\n".join(metinler)


def _basliklar(proje: Path, hedef: str) -> set[str]:
    dosyalar = _hedef_dosyalari(Path(proje), hedef)
    basliklar: set[str] = set()
    metinler: list[str] = []
    for yol in dosyalar:
        if yol.suffix.lower() == ".md":
            kod_blogu = False
            for satir in yol.read_text(encoding="utf-8-sig").splitlines():
                if satir.lstrip().startswith("```"):
                    kod_blogu = not kod_blogu
                    continue
                if not kod_blogu:
                    m = re.match(r"^#{1,6}\s+(.+)$", satir)
                    if m:
                        basliklar.add(_baslik_normal(m.group(1)))
        elif yol.suffix.lower() == ".json":
            veri = json.loads(yol.read_text(encoding="utf-8-sig"))
            _json_gez(veri, metinler, basliklar)
    return basliklar


def _zayif_cikarma_mi(cikarma: str) -> bool:
    sozcukler = cikarma.split()
    if len(sozcukler) == 1:
        return True
    return len(sozcukler) <= 2 and bool(_ZAYIF_CIKARMA_RE.match(_tr_lower(sozcukler[0])))


def dogrula(
    proje: str | os.PathLike[str],
    hedef: str,
    kaynak: str | os.PathLike[str] | None = None,
) -> list[str]:
    kok = Path(proje)
    hedef = hedef.strip()
    iz_yolu = iz_yolu_bul(kok, hedef)
    if not iz_yolu.is_file():
        return [f"iz dosyası yok: {iz_yolu.as_posix()}"]
    try:
        iz = json.loads(iz_yolu.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        return [f"iz dosyası okunamadı: {exc}"]
    if not isinstance(iz, dict) or not isinstance(iz.get("hukumler"), list):
        return ["iz dosyası: kök nesne ve hukumler listesi gerekli"]

    hatalar: list[str] = []
    kaynaklar = iz.get("kaynaklar") if isinstance(iz.get("kaynaklar"), list) else []
    kayitlar = _kaynak_kayitlari(kok, hedef)
    kaynak_kok = Path(kaynak).resolve() if kaynak is not None else None
    if kaynak_kok is not None and not kaynak_kok.is_dir():
        hatalar.append(f"kaynak klasörü bulunamadı: {kaynak}")
        kaynak_kok = None

    roller = _roller(revizyon._profil(kok)) if kaynak_kok is not None else []
    yeniden_cikarilan: Counter[tuple[str, str]] = Counter()

    for kayit in kayitlar:
        etiket = _kayit_kodu(kayit)
        kb = _kaynak_eslestir(kayit, kaynaklar)
        if kb is None:
            hatalar.append(f"{etiket}: hedefe bağlı kaynak belge iz dosyasında yok")
            continue
        plan_ozet = _temiz(str(kayit.get("ozet") or ""))
        iz_ozet = _temiz(str(kb.get("ozet") or ""))
        if plan_ozet and iz_ozet != plan_ozet:
            hatalar.append(f"{etiket}: kaynak özeti mevcut_belgeler.json ile tutmuyor; iz dosyasını yenileyin")

        if kaynak_kok is not None:
            yol = revizyon._kaynak_dosyasi(kaynak_kok, kayit)
            if yol is None or not yol.is_file():
                hatalar.append(f"{etiket}: kaynak dosya bulunamadı")
                continue
            guncel = revizyon._ozet(yol)
            if plan_ozet and plan_ozet != guncel:
                hatalar.append(f"{etiket}: dosya plandan sonra değişmiş; planı yenileyin ve yeniden onaylatın")
            if iz_ozet != guncel:
                hatalar.append(f"{etiket}: kaynak özeti değişmiş")
            if yol.suffix.lower() == ".docx":
                try:
                    for h in hukumler(yol, roller):
                        yeniden_cikarilan[(etiket, _temiz(h["hukum"]))] += 1
                except ValueError as exc:
                    hatalar.append(f"{etiket}: {exc}")

    aktif_hukumler = [
        h for h in iz["hukumler"]
        if isinstance(h, dict) and h.get("kaynakta_yok") is not True
    ]

    if kaynak_kok is not None:
        dosyadaki = Counter(
            (_temiz(str(h.get("kaynak") or "")), _temiz(str(h.get("hukum") or "")))
            for h in aktif_hukumler
        )
        for (kod, metin), adet in (yeniden_cikarilan - dosyadaki).items():
            hatalar.append(f"{kod}: kaynak belgedeki hüküm iz dosyasında eksik ({adet} adet): {metin}")

    for kb in kaynaklar:
        if not isinstance(kb, dict) or kb.get("elle") is not True:
            continue
        kod = _temiz(str(kb.get("kod") or kb.get("dosya") or "belge"))
        kod_k = revizyon._kod_karsilastirma(kod)
        if kb.get("elle_tamam") is not True and iz.get("elle_tamam") is not True:
            hatalar.append(f"{kod}: elle çıkarılan kaynak için 'elle_tamam': true gerekli")
        if not any(revizyon._kod_karsilastirma(h.get("kaynak")) == kod_k for h in aktif_hukumler):
            hatalar.append(f"{kod}: elle çıkarılan kaynaktan en az bir hüküm girilmeli")

    var, yeni_metin = _yeni_metin(kok, hedef)
    if not var:
        hatalar.append(f"{hedef}: yeni belge henüz yazılmamış")
    basliklar = _basliklar(kok, hedef) if var else set()
    yeni_ogeler = (
        {_oge_normal(oge) for oge, _ in ogeler(yeni_metin) if _aranacak_oge_mi(oge)}
        if var else set()
    )

    denetcisiz: list[str] = []
    for h in aktif_hukumler:
        no = h.get("no", "?")
        yeni_yer = _temiz(str(h.get("yeni_yer") or "")).lstrip("# ")
        cikarma = _temiz(str(h.get("cikarma_nedeni") or ""))
        denetci = _temiz(str(h.get("denetci") or ""))
        denetci_notu = _temiz(str(h.get("denetci_notu") or ""))

        if not yeni_yer and not cikarma:
            hatalar.append(f"{no}: yeni_yer veya cikarma_nedeni dolu olmalı")
        elif yeni_yer and cikarma:
            hatalar.append(f"{no}: yeni_yer ve cikarma_nedeni ikisi birden dolu olamaz")

        if yeni_yer and var and _baslik_normal(yeni_yer) not in basliklar:
            hatalar.append(f"{no}: yeni_yer '{yeni_yer}' yeni belgede bulunan bir bölüm değil")

        if not denetci:
            denetcisiz.append(str(no))
        elif denetci not in ("uygun", "kayıp", "değişmiş"):
            hatalar.append(f"{no}: denetci uygun | kayıp | değişmiş olmalı")
        elif denetci in ("kayıp", "değişmiş"):
            hatalar.append(f"{no}: {denetci} satırı düzeltilip denetci uygun yapılmalı")

        if cikarma and _zayif_cikarma_mi(cikarma):
            hatalar.append(f"{no}: cikarma_nedeni yetersiz; somut gerekçe açıklanmalı")

        if var:
            aranan: dict[str, str] = {}
            for oge in h["ogeler"] if isinstance(h.get("ogeler"), list) else []:
                if isinstance(oge, str) and _aranacak_oge_mi(oge):
                    aranan.setdefault(_oge_normal(oge), _temiz(oge))
            for oge, _ in ogeler(str(h.get("hukum") or "")):
                if _aranacak_oge_mi(oge):
                    aranan.setdefault(_oge_normal(oge), _temiz(oge))
            eksikler = [etiket for norm, etiket in aranan.items() if norm not in yeni_ogeler]
            if eksikler and not (denetci == "uygun" and denetci_notu):
                hatalar.append(
                    f"{no}: öğe yeni belgede bulunamadı ({', '.join(eksikler)}); "
                    "bilinçli değişiklikse denetci uygun ve denetci_notu dolu olmalı"
                )

    if denetcisiz:
        hatalar.append(f"{', '.join(denetcisiz)}: denetçi karşılaştırması yapılmamış (denetci boş)")
    return list(dict.fromkeys(hatalar))
