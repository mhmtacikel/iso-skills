#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
docx_duzelt.py — Mevcut Word (.docx) belgelerinde paragraf ve tablo satiri
duzeyinde yerinden duzeltme motoru.

Ayni degisiklik listesinden iki kopya uretir:
- izli kopya: Word'de izlenen degisiklik (w:del / w:ins) isaretleriyle
- temiz kopya: izleme isareti olmadan, kabul edilmis son metinle

Kullanim (Python API):
    from docx_duzelt import Birim, birimler, onay_bosalt, onkontrol, revize_et, revizyon_arttir, uygula
"""
from __future__ import annotations

import copy
import datetime
import os
import re
import sys
import tempfile
import zipfile
import zlib
from typing import Any, Literal, NamedTuple

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from lxml import etree

_BU_KLASOR = os.path.dirname(os.path.abspath(__file__))
if _BU_KLASOR not in sys.path:
    sys.path.insert(0, _BU_KLASOR)

import hafiza  # noqa: E402

XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"
_MC_FALLBACK = "{http://schemas.openxmlformats.org/markup-compatibility/2006}Fallback"
_MATH_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
_M_OMATH = f"{{{_MATH_NS}}}oMath"
_M_OMATH_PARA = f"{{{_MATH_NS}}}oMathPara"
_OLE2_BASLIK = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"

_IZ_ETIKETLERI = frozenset({
    qn("w:ins"),
    qn("w:del"),
    qn("w:moveFrom"),
    qn("w:moveTo"),
    qn("w:rPrChange"),
    qn("w:pPrChange"),
    qn("w:tblPrChange"),
    qn("w:trPrChange"),
    qn("w:tcPrChange"),
    qn("w:sectPrChange"),
    qn("w:tblGridChange"),
    qn("w:numberingChange"),
})

_ATLANACAK_METIN_ETIKETLERI = frozenset({
    qn("w:pPr"),
    qn("w:rPr"),
    qn("w:instrText"),
    qn("w:delInstrText"),
    qn("w:delText"),
    qn("w:fldData"),
    qn("w:drawing"),
    qn("w:pict"),
    qn("w:object"),
    _MC_FALLBACK,
})

_ENGEL_KURALLARI: tuple[tuple[tuple[str, ...], str], ...] = (
    ((qn("w:hyperlink"),), "köprü (w:hyperlink)"),
    ((qn("w:fldSimple"), qn("w:fldChar"), qn("w:instrText"), qn("w:delInstrText")), "alan (w:fldSimple/w:fldChar/w:instrText)"),
    ((qn("w:drawing"), qn("w:pict"), qn("w:object")), "resim veya çizim (w:drawing/w:pict/w:object)"),
    ((qn("w:footnoteReference"), qn("w:endnoteReference")), "dipnot/sonnot atfı"),
    ((qn("w:commentReference"), qn("w:commentRangeStart"), qn("w:commentRangeEnd")), "yorum atfı"),
    ((qn("w:sdt"),), "içerik denetimi (w:sdt)"),
    ((qn("w:br"), qn("w:cr")), "satır sonu (w:br/w:cr)"),
    ((qn("w:tab"), qn("w:ptab")), "sekme (w:tab)"),
    ((qn("w:sym"),), "simge (w:sym)"),
    ((_M_OMATH, _M_OMATH_PARA), "denklem (m:oMath)"),
)

_TIRNAK_CEVIRI = str.maketrans({
    "\u2018": "'",
    "\u2019": "'",
    "\u201a": "'",
    "\u201b": "'",
    "\u201c": '"',
    "\u201d": '"',
    "\u201e": '"',
    "\u201f": '"',
})
_BOSLUK_RE = re.compile(r"[\s\u00a0]+")
_HEADER_RE = re.compile(r"^word/header[^/]*\.xml$", re.IGNORECASE)
_FOOTER_RE = re.compile(r"^word/footer[^/]*\.xml$", re.IGNORECASE)
_XML_AYRISTIRICI = etree.XMLParser(resolve_entities=False, no_network=True)


class Birim(NamedTuple):
    """Belge govdesindeki tek bir paragraf veya tablo satiri birimi."""

    tur: Literal["paragraf", "satir"]
    bolum: str
    metin: str | tuple[str, ...]
    oge: Any


# ------------------------------------------------------------------ metin & baslik


def _normal(metin: str) -> str:
    """Karsilastirma icin yumusak tireyi atar, tirnak ve bosluklari tekduzenler."""
    temiz = metin.replace("\u00ad", "").translate(_TIRNAK_CEVIRI)
    return _BOSLUK_RE.sub(" ", temiz).strip()


def _paragraf_metni(p_el: Any) -> str:
    """Paragraf ogesinin gorunen metnini (w:t, sekme, satir sonu) cikarir."""
    parcalar: list[str] = []

    def _gez(oge: Any) -> None:
        etiket = oge.tag
        if etiket in _ATLANACAK_METIN_ETIKETLERI:
            return
        if etiket == qn("w:t"):
            if oge.text:
                parcalar.append(oge.text)
            return
        if etiket in (qn("w:tab"), qn("w:ptab")):
            parcalar.append("\t")
            return
        if etiket in (qn("w:br"), qn("w:cr")):
            parcalar.append("\n")
            return
        if etiket == qn("w:noBreakHyphen"):
            parcalar.append("-")
            return
        if etiket == qn("w:softHyphen"):
            parcalar.append("\u00ad")
            return
        for cocuk in oge:
            _gez(cocuk)

    for cocuk in p_el:
        _gez(cocuk)
    return "".join(parcalar)


def _hucre_metni(tc_el: Any) -> str:
    """Tablo hucresinin paragraf metinlerini satir sonuyla birlestirir."""
    return "\n".join(_paragraf_metni(p) for p in tc_el.findall(qn("w:p")))


def _satir_metni(tr_el: Any) -> tuple[str, ...]:
    """Tablo satirindaki hucre metinlerinin demetini dondurur."""
    return tuple(_hucre_metni(tc) for tc in tr_el.findall(qn("w:tc")))


def _outline_seviyesi(ppr: Any) -> int | None:
    """w:pPr icindeki w:outlineLvl degerini tamsayi olarak dondurur."""
    if ppr is None:
        return None
    ol = ppr.find(qn("w:outlineLvl"))
    if ol is None:
        return None
    deger = ol.get(qn("w:val"))
    if deger is None:
        return None
    try:
        return int(deger)
    except ValueError:
        return None


def _ppr_numpr_durumu(ppr: Any) -> bool | None:
    """w:pPr icinde w:numPr varsa True (numId!=0) veya False (numId==0), yoksa None dondurur."""
    if ppr is None:
        return None
    numpr = ppr.find(qn("w:numPr"))
    if numpr is None:
        return None
    num_id = numpr.find(qn("w:numId"))
    if num_id is not None and (num_id.get(qn("w:val")) or "").strip() == "0":
        return False
    return True


def _stil_haritasi(doc: Any) -> dict[str, tuple[str, str, int | None, bool | None]]:
    """Paragraf stillerini styleId -> (ad, basedOn, outlineLvl, numarali) olarak toplar."""
    harita: dict[str, tuple[str, str, int | None, bool | None]] = {}
    stiller = getattr(getattr(doc, "styles", None), "element", None)
    if stiller is None:
        return harita
    for stil in stiller.findall(qn("w:style")):
        if stil.get(qn("w:type")) != "paragraph":
            continue
        sid = stil.get(qn("w:styleId")) or ""
        if not sid:
            continue
        ad_el = stil.find(qn("w:name"))
        ad = ad_el.get(qn("w:val"), "") if ad_el is not None else ""
        taban_el = stil.find(qn("w:basedOn"))
        taban = taban_el.get(qn("w:val"), "") if taban_el is not None else ""
        stil_ppr = stil.find(qn("w:pPr"))
        seviye = _outline_seviyesi(stil_ppr)
        numarali = _ppr_numpr_durumu(stil_ppr)
        harita[sid] = (ad, taban, seviye, numarali)
    return harita


def _baslik_adi_mi(ad: str) -> bool:
    """Stil adi veya kimliginin Heading/Baslik basligi olup olmadigini kontrol eder."""
    k = ad.strip().casefold()
    return k.startswith(("heading", "başlık", "başlik", "baslik", "baslık"))


def _baslik_mi(p_el: Any, stiller: dict[str, tuple[str, str, int | None, bool | None]]) -> bool:
    """Paragrafin baslik (Heading/Baslik stili veya w:outlineLvl 0..8) olup olmadigi."""
    ppr = p_el.find(qn("w:pPr"))
    if ppr is None:
        return False
    seviye = _outline_seviyesi(ppr)
    if seviye is not None:
        return 0 <= seviye <= 8
    stil_el = ppr.find(qn("w:pStyle"))
    if stil_el is None:
        return False
    sid = stil_el.get(qn("w:val"), "")
    if _baslik_adi_mi(sid):
        return True
    gorulen: set[str] = set()
    while sid and sid not in gorulen:
        gorulen.add(sid)
        bilgi = stiller.get(sid)
        if bilgi is None:
            break
        ad, taban, st_seviye, _ = bilgi
        if _baslik_adi_mi(ad):
            return True
        if st_seviye is not None:
            return 0 <= st_seviye <= 8
        sid = taban
    return False


def _numarali_mi(p_el: Any, stiller: dict[str, tuple[str, str, int | None, bool | None]]) -> bool:
    """Paragrafin dogrudan veya stil zinciri uzerinden numarali/madde isaretli olup olmadigi."""
    ppr = p_el.find(qn("w:pPr"))
    if ppr is None:
        return False
    dogrudan = _ppr_numpr_durumu(ppr)
    if dogrudan is not None:
        return dogrudan
    stil_el = ppr.find(qn("w:pStyle"))
    if stil_el is None:
        return False
    sid = stil_el.get(qn("w:val"), "")
    gorulen: set[str] = set()
    while sid and sid not in gorulen:
        gorulen.add(sid)
        bilgi = stiller.get(sid)
        if bilgi is None:
            break
        _, taban, _, st_numarali = bilgi
        if st_numarali is not None:
            return st_numarali
        sid = taban
    return False


def birimler(doc: Any) -> list[Birim]:
    """Belge govdesindeki paragraflari ve tablo satirlarini govde sirasiyla dondurur."""
    stiller = _stil_haritasi(doc)
    sonuc: list[Birim] = []
    bolum = ""
    govde = doc.element.body
    for cocuk in govde:
        if cocuk.tag == qn("w:p"):
            metin = _paragraf_metni(cocuk)
            if _baslik_mi(cocuk, stiller) and metin.strip():
                bolum = metin.strip()
            sonuc.append(Birim("paragraf", bolum, metin, cocuk))
        elif cocuk.tag == qn("w:tbl"):
            for satir in cocuk.findall(qn("w:tr")):
                sonuc.append(Birim("satir", bolum, _satir_metni(satir), satir))
    return sonuc


# ------------------------------------------------------------------ onkontrol


def _parca_bolgesi(ad: str) -> str | None:
    """ZIP icindeki Word parca adini Turkce bolge adina esler."""
    k = ad.lstrip("/").lower()
    if k == "word/document.xml":
        return "gövde"
    if _HEADER_RE.match(k):
        return "üst bilgi"
    if _FOOTER_RE.match(k):
        return "alt bilgi"
    if k == "word/footnotes.xml":
        return "dipnot"
    if k == "word/endnotes.xml":
        return "sonnot"
    return None


def _iz_var_mi(kok: Any) -> bool:
    """XML agacinda acik izlenen degisiklik etiketi olup olmadigini denetler."""
    return any(oge.tag in _IZ_ETIKETLERI for oge in kok.iter())


def _koruma_acik_mi(kok: Any) -> bool:
    """settings.xml icinde w:documentProtection w:enforcement acik mi denetler."""
    for koruma in kok.iter(qn("w:documentProtection")):
        deger = koruma.get(qn("w:enforcement"))
        if deger is None:
            deger = koruma.get("enforcement")
        if (deger or "").strip().lower() in ("1", "true", "on"):
            return True
    return False


def onkontrol(yol: str) -> list[str]:
    """Belgeyi yerinde duzeltme oncesi denetler; engelleri cozum onerisiyle dondurur."""
    yol_str = os.fspath(yol)
    if not yol_str.lower().endswith(".docx"):
        uzanti = os.path.splitext(yol_str)[1] or "uzantısız"
        return [
            f"Dosya .docx biçiminde değil ({uzanti}): Word veya LibreOffice ile .docx "
            "olarak kaydedip yeniden deneyin."
        ]
    if not os.path.isfile(yol_str):
        return [f"Dosya bulunamadı ({yol_str}): geçerli bir .docx dosya yolu verin."]

    try:
        with open(yol_str, "rb") as f:
            baslik = f.read(8)
    except OSError as exc:
        return [f"Dosya okunamadı ({exc}): dosya izinlerini kontrol edip yeniden deneyin."]

    if baslik == _OLE2_BASLIK:
        return [
            "Dosya parolalı (şifreli) veya eski ikili biçimde: Word'de parolayı kaldırıp "
            "korumasız .docx olarak yeniden kaydedin."
        ]

    engeller: list[str] = []
    izli_bolgeler: list[str] = []
    koruma_var = False
    incelenen_parcalar: set[str] = set()

    try:
        with zipfile.ZipFile(yol_str, "r") as zf:
            if any(bilgi.flag_bits & 0x1 for bilgi in zf.infolist()):
                return [
                    "Dosya parolalı (şifreli arşiv): parolayı kaldırıp korumasız .docx "
                    "olarak yeniden kaydedin."
                ]
            adlar = zf.namelist()
            if "word/document.xml" not in adlar:
                return [
                    "Dosya bozuk (word/document.xml eksik): firmadan sağlam bir .docx "
                    "kopyası isteyin."
                ]
            for ad in adlar:
                bolge = _parca_bolgesi(ad)
                if bolge is not None:
                    incelenen_parcalar.add(ad.lstrip("/").lower())
                    kok = etree.fromstring(zf.read(ad), parser=_XML_AYRISTIRICI)
                    if _iz_var_mi(kok) and bolge not in izli_bolgeler:
                        izli_bolgeler.append(bolge)
                elif ad.lstrip("/").lower() == "word/settings.xml":
                    kok = etree.fromstring(zf.read(ad), parser=_XML_AYRISTIRICI)
                    if _koruma_acik_mi(kok):
                        koruma_var = True
    except (zipfile.BadZipFile, etree.XMLSyntaxError, KeyError, RuntimeError, zlib.error, OSError):
        return [
            "Dosya bozuk veya okunamıyor: Word'de açıp onarın veya firmadan sağlam "
            "bir .docx kopyası isteyin."
        ]

    try:
        doc = Document(yol_str)
        for parca in doc.part.package.iter_parts():
            p_ad = str(parca.partname).lstrip("/").lower()
            if p_ad in incelenen_parcalar:
                continue
            ct = (parca.content_type or "").lower()
            bolge = None
            if "header" in ct:
                bolge = "üst bilgi"
            elif "footer" in ct:
                bolge = "alt bilgi"
            elif "footnote" in ct:
                bolge = "dipnot"
            elif "endnote" in ct:
                bolge = "sonnot"
            if bolge is not None:
                kok = etree.fromstring(parca.blob, parser=_XML_AYRISTIRICI)
                if _iz_var_mi(kok) and bolge not in izli_bolgeler:
                    izli_bolgeler.append(bolge)
            elif "settings" in ct and not koruma_var:
                kok = etree.fromstring(parca.blob, parser=_XML_AYRISTIRICI)
                if _koruma_acik_mi(kok):
                    koruma_var = True
    except Exception:
        return [
            "Dosya bozuk veya Word paketi geçersiz: Word'de açıp yeniden kaydedin "
            "veya firmadan sağlam bir .docx kopyası isteyin."
        ]

    if izli_bolgeler:
        bolge_metni = ", ".join(izli_bolgeler)
        engeller.append(
            f"Belgede açık izlenen değişiklik var ({bolge_metni}): Word'de tüm "
            "değişiklikleri kabul veya reddedip izlemeyi kapatarak temiz kopya kaydedin."
        )
    if koruma_var:
        engeller.append(
            "Belgede düzenleme kısıtı (w:documentProtection) etkin: Word'de Gözden "
            "Geçir > Düzenlemeyi Kısıtla bölümünden korumayı kaldırıp yeniden kaydedin."
        )
    return engeller


# ------------------------------------------------------------------ engel & dogrulama


def _yer_imi_haritasi(govde: Any) -> dict[str, str]:
    """Belgedeki w:bookmarkStart kimliklerini adlarina esler."""
    return {
        el.get(qn("w:id"), ""): el.get(qn("w:name"), "")
        for el in govde.iter(qn("w:bookmarkStart"))
        if el.get(qn("w:id")) is not None
    }


def _izinli_yer_imi(ad: str) -> bool:
    """_GoBack ve _Toc ile baslayan yer imleri engel sayilmaz ve korunur."""
    return ad == "_GoBack" or ad.startswith("_Toc")


def _birlesik_hucre_var_mi(tr_el: Any) -> bool:
    """Tablo satirinda yatay veya dikey birlestirilmis hucre olup olmadigi."""
    for tc in tr_el.findall(qn("w:tc")):
        tcpr = tc.find(qn("w:tcPr"))
        if tcpr is None:
            continue
        if tcpr.find(qn("w:vMerge")) is not None or tcpr.find(qn("w:hMerge")) is not None:
            return True
        gspan = tcpr.find(qn("w:gridSpan"))
        if gspan is not None:
            try:
                if int(gspan.get(qn("w:val"), "1")) > 1:
                    return True
            except ValueError:
                return True
    return False


def _sonraki_satir_vmerge_devami_mi(tr_el: Any) -> bool:
    """Bir sonraki satirin dikey birlesmenin devami olup olmadigini denetler."""
    sonraki = tr_el.getnext()
    while sonraki is not None and sonraki.tag != qn("w:tr"):
        sonraki = sonraki.getnext()
    if sonraki is None:
        return False
    for tc in sonraki.findall(qn("w:tc")):
        tcpr = tc.find(qn("w:tcPr"))
        if tcpr is None:
            continue
        vm = tcpr.find(qn("w:vMerge"))
        if vm is not None and (vm.get(qn("w:val")) or "").lower() != "restart":
            return True
    return False


def _icerik_engelleri(oge: Any, tur: str, yer_imleri: dict[str, str]) -> list[str]:
    """Paragraf veya satirda duz metne cevrilince kaybolacak ogeleri bulur."""
    bulunan: list[str] = []

    def _ekle(etiket: str) -> None:
        if etiket not in bulunan:
            bulunan.append(etiket)

    if tur == "satir":
        if _birlesik_hucre_var_mi(oge):
            _ekle("birleşik hücre (gridSpan/vMerge/hMerge)")
        if any(tc.find(qn("w:tbl")) is not None for tc in oge.findall(qn("w:tc"))):
            _ekle("iç içe tablo (w:tbl)")

    for alt in oge.iter():
        if alt is oge:
            continue
        t = alt.tag
        for etiketler, aciklama in _ENGEL_KURALLARI:
            if t in etiketler:
                _ekle(aciklama)
        if t == qn("w:bookmarkStart"):
            ad = alt.get(qn("w:name"), "")
            if not _izinli_yer_imi(ad):
                _ekle(f"yer imi ({ad or 'adsız'})")
        elif t == qn("w:bookmarkEnd"):
            ad = yer_imleri.get(alt.get(qn("w:id"), ""), "")
            if not _izinli_yer_imi(ad):
                _ekle(f"yer imi ({ad or 'adsız'})")
        elif t == qn("w:t") and alt.text:
            if "\n" in alt.text or "\r" in alt.text:
                _ekle("satır sonu (w:t)")
            if "\t" in alt.text:
                _ekle("sekme (w:t)")

    return bulunan


def _satir_sonu_var_mi(deger: str | list[str] | tuple[str, ...]) -> bool:
    """Yeni metinde satir sonu karakteri (\n veya \r) bulunup bulunmadigini denetler."""
    if isinstance(deger, str):
        return "\n" in deger or "\r" in deger
    return any("\n" in h or "\r" in h for h in deger)


def _eslesme_bul(
    birim_listesi: list[Birim],
    eski: str | list[str] | tuple[str, ...],
    bolum: str,
) -> list[int]:
    """Verilen eski metne ve istege bagli bolume uyan birim indekslerini dondurur."""
    bolum_norm = _normal(bolum) if bolum else ""
    satir_mi = isinstance(eski, (list, tuple))
    hedef_tur = "satir" if satir_mi else "paragraf"
    hedef_norm: str | tuple[str, ...] = (
        tuple(_normal(str(h)) for h in eski) if satir_mi else _normal(str(eski))
    )

    sonuc: list[int] = []
    for i, b in enumerate(birim_listesi):
        if b.tur != hedef_tur:
            continue
        if bolum_norm and _normal(b.bolum) != bolum_norm:
            continue
        if satir_mi:
            if tuple(_normal(h) for h in b.metin) == hedef_norm:
                sonuc.append(i)
        else:
            if _normal(str(b.metin)) == hedef_norm:
                sonuc.append(i)
    return sonuc


def _degisiklikleri_coz(
    doc: Any,
    birim_listesi: list[Birim],
    degisiklikler: list[dict],
) -> tuple[dict[int, dict[str, Any]], list[str]]:
    """Tum degisiklikleri dogrular, birimlere esler ve tum hatalari birlikte dondurur."""
    hatalar: list[str] = []
    plan: dict[int, dict[str, Any]] = {}
    yer_imleri = _yer_imi_haritasi(doc.element.body)

    for sira, kayit in enumerate(degisiklikler, start=1):
        no = kayit.get("no", sira)
        islem = kayit.get("islem")
        bolum = kayit.get("bolum") or ""
        eski = kayit.get("eski")
        yeni = kayit.get("yeni")

        kayit_hatalari: list[str] = []
        if islem not in ("degistir", "sil", "ekle"):
            kayit_hatalari.append(
                f"Değişiklik {no}: geçersiz işlem ({islem!r}); 'degistir', 'sil' veya 'ekle' olmalı."
            )

        satir_mi = isinstance(eski, (list, tuple))
        if isinstance(eski, str):
            if not _normal(eski):
                kayit_hatalari.append(f"Değişiklik {no}: 'eski' paragraf metni boş olamaz.")
        elif satir_mi:
            if not eski or not all(isinstance(h, str) for h in eski):
                kayit_hatalari.append(
                    f"Değişiklik {no}: tablo satırında 'eski' metinlerden oluşan boş olmayan liste olmalı."
                )
        else:
            kayit_hatalari.append(
                f"Değişiklik {no}: 'eski' alanı metin (paragraf) veya metin listesi (tablo satırı) olmalı."
            )

        if islem in ("degistir", "ekle"):
            if satir_mi:
                if not isinstance(yeni, (list, tuple)) or not all(isinstance(h, str) for h in yeni):
                    kayit_hatalari.append(
                        f"Değişiklik {no}: tablo satırı için 'yeni' alanı metin listesi olmalı."
                    )
                elif len(yeni) != len(eski):
                    kayit_hatalari.append(
                        f"Değişiklik {no}: 'yeni' hücre sayısı ({len(yeni)}) 'eski' ile ({len(eski)}) eşleşmiyor."
                    )
                elif _satir_sonu_var_mi(yeni):
                    kayit_hatalari.append(
                        f"Değişiklik {no}: yeni hücre metninde satır sonu kullanılamaz."
                    )
            else:
                if not isinstance(yeni, str):
                    kayit_hatalari.append(
                        f"Değişiklik {no}: paragraf için 'yeni' alanı metin (str) olmalı."
                    )
                elif _satir_sonu_var_mi(yeni):
                    kayit_hatalari.append(
                        f"Değişiklik {no}: yeni paragraf metninde satır sonu kullanılamaz."
                    )

        if kayit_hatalari:
            hatalar.extend(kayit_hatalari)
            continue

        eslesen = _eslesme_bul(birim_listesi, eski, bolum)
        if not eslesen:
            yer = f"'{bolum}' bölümünde " if _normal(bolum) else "belgede "
            hatalar.append(f"Değişiklik {no}: hedef birim {yer}bulunamadı.")
            continue
        if len(eslesen) > 1:
            if _normal(bolum):
                hatalar.append(
                    f"Değişiklik {no}: hedef birim '{bolum}' bölümünde {len(eslesen)} kez geçiyor; "
                    "tekil eşleşme sağlanamadı."
                )
            else:
                hatalar.append(
                    f"Değişiklik {no}: hedef birim belgede {len(eslesen)} kez geçiyor; "
                    "'bolum' alanıyla tekilleştirin."
                )
            continue

        idx = eslesen[0]
        birim = birim_listesi[idx]

        if islem in ("degistir", "sil"):
            engeller = _icerik_engelleri(birim.oge, birim.tur, yer_imleri)
            if engeller:
                hatalar.append(
                    f"Değişiklik {no}: hedef birim {', '.join(engeller)} içeriyor; "
                    "düz metne çevirmek içerik kaybettirir."
                )
                continue
        if islem == "degistir":
            degisti_mi = (
                birim.metin != yeni
                if birim.tur == "paragraf"
                else any(
                    _hucre_degisti_mi(tc, eski_h, yeni_h)
                    for tc, eski_h, yeni_h in zip(birim.oge.findall(qn("w:tc")), eski, yeni)
                )
            )
            if not degisti_mi:
                hatalar.append(
                    f"Değişiklik {no}: eski ve yeni metin aynı (değişiklik yok)."
                )
                continue
        elif islem == "ekle" and birim.tur == "satir":
            if _birlesik_hucre_var_mi(birim.oge) or _sonraki_satir_vmerge_devami_mi(birim.oge):
                hatalar.append(
                    f"Değişiklik {no}: hedef satır birleşik hücre içeriyor; "
                    "bu satırın ardına yeni satır eklenemez."
                )
                continue

        hedef = plan.setdefault(idx, {"yerinde": None, "eklemeler": []})
        if islem in ("degistir", "sil"):
            if hedef["yerinde"] is not None:
                onceki_no = hedef["yerinde"]["no"]
                hatalar.append(
                    f"Değişiklik {no}: aynı birime birden çok değişiklik uygulanamaz "
                    f"(önceki değişiklik: {onceki_no})."
                )
                continue
            if islem == "sil" and hedef["eklemeler"]:
                onceki_no = hedef["eklemeler"][0]["no"]
                hatalar.append(
                    f"Değişiklik {no}: ardına ekleme yapılan birim aynı anda silinemez "
                    f"(ekleme: {onceki_no}); bunun yerine 'degistir' kullanın."
                )
                continue
            hedef["yerinde"] = {"no": no, "islem": islem, "eski": eski, "yeni": yeni}
        else:
            if hedef["yerinde"] is not None and hedef["yerinde"]["islem"] == "sil":
                onceki_no = hedef["yerinde"]["no"]
                hatalar.append(
                    f"Değişiklik {no}: silinen birimin ardına ekleme yapılamaz "
                    f"(silme: {onceki_no}); bunun yerine 'degistir' kullanın."
                )
                continue
            hedef["eklemeler"].append({"no": no, "yeni": yeni})

    return plan, hatalar


# ------------------------------------------------------------------ OOXML yardimcilari


class _IdSayaci:
    """Belgede benzersiz w:id degerleri uretir."""

    def __init__(self, doc: Any) -> None:
        en_buyuk = -1
        for el in doc.element.iter():
            deger = el.get(qn("w:id"))
            if deger is not None:
                try:
                    sayi = int(deger)
                    if sayi > en_buyuk:
                        en_buyuk = sayi
                except ValueError:
                    pass
        self._sonraki = en_buyuk + 1

    def al(self) -> int:
        deger = self._sonraki
        self._sonraki += 1
        return deger


def _rev_ogesi(etiket: str, rev_id: int, yazar: str, tarih: str) -> Any:
    """w:ins veya w:del ogesini id, author ve date nitelikleriyle olusturur."""
    el = OxmlElement(etiket)
    el.set(qn("w:id"), str(rev_id))
    el.set(qn("w:author"), yazar)
    el.set(qn("w:date"), tarih)
    return el


def _temiz_rpr_kopya(rpr: Any) -> Any | None:
    """w:rPr ogesini izleme etiketlerinden arindirarak kopyalar."""
    if rpr is None:
        return None
    kopya = copy.deepcopy(rpr)
    for etiket in (qn("w:ins"), qn("w:del"), qn("w:moveFrom"), qn("w:moveTo"), qn("w:rPrChange")):
        for silinecek in kopya.findall(etiket):
            kopya.remove(silinecek)
    return kopya if len(kopya) > 0 else None


def _ilk_metinli_rpr(p_el: Any) -> Any | None:
    """Ilk metinli run'in w:rPr ogesini (yoksa ilk rPr'li run'in) dondurur."""
    yedek = None
    for run in p_el.findall(qn("w:r")):
        rpr = run.find(qn("w:rPr"))
        if yedek is None and rpr is not None:
            yedek = rpr
        if any((t.text or "") for t in run.findall(qn("w:t"))):
            return _temiz_rpr_kopya(rpr)
    if yedek is not None:
        return _temiz_rpr_kopya(yedek)
    ppr = p_el.find(qn("w:pPr"))
    if ppr is not None:
        return _temiz_rpr_kopya(ppr.find(qn("w:rPr")))
    return None


def _yeni_run(metin: str, rpr: Any = None) -> Any:
    """Verilen metin ve istege bagli w:rPr ile tek bir w:r olusturur."""
    run = OxmlElement("w:r")
    if rpr is not None:
        run.append(copy.deepcopy(rpr))
    t = OxmlElement("w:t")
    if metin != metin.strip() or "\u00a0" in metin or "  " in metin:
        t.set(XML_SPACE, "preserve")
    t.text = metin
    run.append(t)
    return run


def _run_del_cevir(r_el: Any) -> None:
    """Bir w:r icindeki w:t ogelerini w:delText'e donusturur."""
    for cocuk in list(r_el):
        if cocuk.tag == qn("w:t"):
            sil_t = OxmlElement("w:delText")
            metin = cocuk.text or ""
            sil_t.text = metin
            if cocuk.get(XML_SPACE) == "preserve" or metin != metin.strip() or "\u00a0" in metin or "  " in metin:
                sil_t.set(XML_SPACE, "preserve")
            r_el.replace(cocuk, sil_t)


def _ppr_getir_veya_ekle(p_el: Any) -> Any:
    """Paragrafta w:pPr yoksa en basa (indeks 0) ekler."""
    ppr = p_el.find(qn("w:pPr"))
    if ppr is None:
        ppr = OxmlElement("w:pPr")
        p_el.insert(0, ppr)
    return ppr


def _ppr_rpr_getir_veya_ekle(ppr: Any) -> Any:
    """CT_PPr sema sirasina uygun olarak w:rPr'yi sectPr/pPrChange oncesine koyar."""
    rpr = ppr.find(qn("w:rPr"))
    if rpr is not None:
        return rpr
    rpr = OxmlElement("w:rPr")
    for sira, cocuk in enumerate(ppr):
        if cocuk.tag in (qn("w:sectPr"), qn("w:pPrChange")):
            ppr.insert(sira, rpr)
            return rpr
    ppr.append(rpr)
    return rpr


def _ppr_iz_ekle(p_el: Any, etiket: str, rev_id: int, yazar: str, tarih: str) -> None:
    """CT_ParaRPr sema sirasina uygun olarak w:pPr/w:rPr basina w:ins veya w:del ekler."""
    ppr = _ppr_getir_veya_ekle(p_el)
    rpr = _ppr_rpr_getir_veya_ekle(ppr)
    iz = _rev_ogesi(etiket, rev_id, yazar, tarih)
    konum = 0
    if etiket == "w:del":
        while konum < len(rpr) and rpr[konum].tag == qn("w:ins"):
            konum += 1
    rpr.insert(konum, iz)


def _trpr_getir_veya_ekle(tr_el: Any) -> Any:
    """CT_Row sema sirasina uygun olarak w:trPr'yi tblPrEx sonrasina ekler."""
    trpr = tr_el.find(qn("w:trPr"))
    if trpr is not None:
        return trpr
    trpr = OxmlElement("w:trPr")
    konum = 0
    while konum < len(tr_el) and tr_el[konum].tag == qn("w:tblPrEx"):
        konum += 1
    tr_el.insert(konum, trpr)
    return trpr


def _trpr_iz_ekle(tr_el: Any, etiket: str, rev_id: int, yazar: str, tarih: str) -> None:
    """CT_TrPr sema sirasina uygun olarak w:trPr icine w:ins veya w:del ekler."""
    trpr = _trpr_getir_veya_ekle(tr_el)
    iz = _rev_ogesi(etiket, rev_id, yazar, tarih)
    sonraki_etiketler = (
        (qn("w:del"), qn("w:trPrChange")) if etiket == "w:ins" else (qn("w:trPrChange"),)
    )
    for sira, cocuk in enumerate(trpr):
        if cocuk.tag in sonraki_etiketler:
            trpr.insert(sira, iz)
            return
    trpr.append(iz)


def _ppr_sablon_kopya(
    p_el: Any,
    baslik_mi: bool,
    numpr_kaldir: bool = False,
) -> Any | None:
    """Eklenecek paragraf icin w:pPr sablonu cikarir (basliksa normal paragraf olur)."""
    if baslik_mi:
        return None
    ppr = p_el.find(qn("w:pPr"))
    if ppr is None:
        return None
    kopya = copy.deepcopy(ppr)
    kaldirilacak = (qn("w:sectPr"), qn("w:pPrChange"), qn("w:numPr")) if numpr_kaldir else (qn("w:sectPr"), qn("w:pPrChange"))
    for kaldir in kaldirilacak:
        for el in kopya.findall(kaldir):
            kopya.remove(el)
    rpr = kopya.find(qn("w:rPr"))
    if rpr is not None:
        for etiket in (qn("w:ins"), qn("w:del"), qn("w:moveFrom"), qn("w:moveTo"), qn("w:rPrChange")):
            for el in rpr.findall(etiket):
                rpr.remove(el)
        if len(rpr) == 0:
            kopya.remove(rpr)
    return kopya if len(kopya) > 0 else None


def _run_metni(r_el: Any) -> str:
    """Tek bir w:r ogesinin ham metnini cikarir."""
    parcalar: list[str] = []

    def _gez(oge: Any) -> None:
        etiket = oge.tag
        if etiket in _ATLANACAK_METIN_ETIKETLERI:
            return
        if etiket == qn("w:t"):
            if oge.text:
                parcalar.append(oge.text)
            return
        if etiket in (qn("w:tab"), qn("w:ptab")):
            parcalar.append("\t")
            return
        if etiket in (qn("w:br"), qn("w:cr")):
            parcalar.append("\n")
            return
        if etiket == qn("w:noBreakHyphen"):
            parcalar.append("-")
            return
        if etiket == qn("w:softHyphen"):
            parcalar.append("\u00ad")
            return
        for cocuk in oge:
            _gez(cocuk)

    for cocuk in r_el:
        _gez(cocuk)
    return "".join(parcalar)


def _baskin_rpr(p_el: Any) -> Any | None:
    """Paragrafta en cok karakter tasiyan run'in w:rPr ogesini (esitlikte ilkini) dondurur."""
    baskin_run = None
    en_uzun = 0
    for run in p_el.findall(qn("w:r")):
        uz = len(_run_metni(run))
        if uz > en_uzun:
            en_uzun = uz
            baskin_run = run
    if baskin_run is not None:
        return _temiz_rpr_kopya(baskin_run.find(qn("w:rPr")))
    return _ilk_metinli_rpr(p_el)


def _baslik_sonrasi_govde_sablonu(
    birim_listesi: list[Birim],
    baslik_idx: int,
    stiller: dict[str, tuple[str, str, int | None, bool | None]],
) -> tuple[Any | None, Any | None]:
    """Baslikla ayni bolumdeki ilk baslik olmayan ve numarasiz govde paragrafinin pPr ve rPr'sini alir."""
    for b in birim_listesi[baslik_idx + 1 :]:
        if b.tur != "paragraf":
            continue
        if _baslik_mi(b.oge, stiller):
            break
        if _numarali_mi(b.oge, stiller):
            continue
        if not str(b.metin).strip():
            continue
        ppr = _ppr_sablon_kopya(b.oge, baslik_mi=False, numpr_kaldir=True)
        rpr = _baskin_rpr(b.oge)
        return ppr, rpr
    return None, None


class _ParagrafFarki(NamedTuple):
    runlar: list[Any]
    bas_run: int
    son_run: int
    aradaki_eski: str
    aradaki_yeni: str
    rpr: Any | None


def _paragraf_farki_hesapla(p_el: Any, yeni: str) -> _ParagrafFarki:
    """Run sinirlarina gore korunacak bas/son run'lari, aradaki metni ve baskin rPr'yi hesaplar."""
    runlar = p_el.findall(qn("w:r"))
    run_metinleri = [_run_metni(r) for r in runlar]
    eski = "".join(run_metinleri)

    en_kisa = min(len(eski), len(yeni))
    bas_uz = 0
    while bas_uz < en_kisa and eski[bas_uz] == yeni[bas_uz]:
        bas_uz += 1

    kalan_max = en_kisa - bas_uz
    son_uz = 0
    while son_uz < kalan_max and eski[len(eski) - 1 - son_uz] == yeni[len(yeni) - 1 - son_uz]:
        son_uz += 1

    bas_run = 0
    korunan_bas = 0
    son_dolu_bas = 0
    while bas_run < len(runlar) and korunan_bas < bas_uz:
        uz = len(run_metinleri[bas_run])
        if korunan_bas + uz <= bas_uz:
            korunan_bas += uz
            bas_run += 1
            if uz > 0:
                son_dolu_bas = bas_run
        else:
            break
    bas_run = son_dolu_bas

    son_run = len(runlar)
    korunan_son = 0
    ilk_dolu_son = len(runlar)
    while son_run > bas_run and korunan_son < son_uz:
        uz = len(run_metinleri[son_run - 1])
        if korunan_son + uz <= son_uz:
            korunan_son += uz
            son_run -= 1
            if uz > 0:
                ilk_dolu_son = son_run
        else:
            break
    son_run = ilk_dolu_son

    silinen_runlar = runlar[bas_run:son_run]
    silinen_metinler = run_metinleri[bas_run:son_run]
    aradaki_eski = "".join(silinen_metinler)
    aradaki_yeni = yeni[korunan_bas : len(yeni) - korunan_son]

    if aradaki_eski:
        baskin_run = silinen_runlar[0]
        en_uzun = -1
        for run, metin in zip(silinen_runlar, silinen_metinler):
            if len(metin) > en_uzun:
                en_uzun = len(metin)
                baskin_run = run
        rpr = _temiz_rpr_kopya(baskin_run.find(qn("w:rPr")))
    elif bas_run > 0:
        rpr = _temiz_rpr_kopya(runlar[bas_run - 1].find(qn("w:rPr")))
    elif son_run < len(runlar):
        rpr = _temiz_rpr_kopya(runlar[son_run].find(qn("w:rPr")))
    else:
        rpr = _ilk_metinli_rpr(p_el)

    return _ParagrafFarki(runlar, bas_run, son_run, aradaki_eski, aradaki_yeni, rpr)


# ------------------------------------------------------------------ paragraf mutasyonlari


def _paragraf_degistir_temiz(p_el: Any, yeni: str) -> None:
    """Paragraf metnini izleme isareti olmadan, ortak bas/son run'lari koruyarak degistirir."""
    for hata in p_el.findall(qn("w:proofErr")):
        p_el.remove(hata)
    fark = _paragraf_farki_hesapla(p_el, yeni)
    if not fark.aradaki_eski and not fark.aradaki_yeni:
        return

    silinen_runlar = fark.runlar[fark.bas_run : fark.son_run]
    if fark.aradaki_eski:
        konum = p_el.index(silinen_runlar[0])
        if fark.aradaki_yeni:
            p_el.insert(konum, _yeni_run(fark.aradaki_yeni, fark.rpr))
        for run in silinen_runlar:
            p_el.remove(run)
    else:
        if fark.bas_run > 0:
            konum = p_el.index(fark.runlar[fark.bas_run - 1]) + 1
        elif fark.son_run < len(fark.runlar):
            konum = p_el.index(fark.runlar[fark.son_run])
        elif fark.runlar:
            konum = p_el.index(fark.runlar[0])
        else:
            konum = len(p_el)
        if fark.aradaki_yeni:
            p_el.insert(konum, _yeni_run(fark.aradaki_yeni, fark.rpr))


def _paragraf_degistir_izli(
    p_el: Any,
    yeni: str,
    sayac: _IdSayaci,
    yazar: str,
    tarih: str,
) -> None:
    """Paragrafta ortak bas/son run'lari korur; aradaki run'lari w:del, yeni metni tek w:ins yapar."""
    for hata in p_el.findall(qn("w:proofErr")):
        p_el.remove(hata)
    fark = _paragraf_farki_hesapla(p_el, yeni)
    if not fark.aradaki_eski and not fark.aradaki_yeni:
        return

    silinen_runlar = fark.runlar[fark.bas_run : fark.son_run]
    if fark.aradaki_eski:
        ekleme_konumu = p_el.index(silinen_runlar[0])
        del_el = _rev_ogesi("w:del", sayac.al(), yazar, tarih)
        p_el.insert(ekleme_konumu, del_el)
        ekleme_konumu += 1
        for run in silinen_runlar:
            p_el.remove(run)
            _run_del_cevir(run)
            del_el.append(run)
    else:
        if fark.bas_run > 0:
            ekleme_konumu = p_el.index(fark.runlar[fark.bas_run - 1]) + 1
        elif fark.son_run < len(fark.runlar):
            ekleme_konumu = p_el.index(fark.runlar[fark.son_run])
        elif fark.runlar:
            ekleme_konumu = p_el.index(fark.runlar[0])
        else:
            ekleme_konumu = len(p_el)

    if fark.aradaki_yeni:
        ins_el = _rev_ogesi("w:ins", sayac.al(), yazar, tarih)
        ins_el.append(_yeni_run(fark.aradaki_yeni, fark.rpr))
        p_el.insert(ekleme_konumu, ins_el)


def _paragraf_sil_temiz(p_el: Any) -> None:
    """Paragrafi ust ogeden kaldirir (hucrenin son paragrafiysa bos birakir)."""
    ust = p_el.getparent()
    if ust is None:
        return
    if ust.tag == qn("w:tc") and len(ust.findall(qn("w:p"))) <= 1:
        _paragraf_degistir_temiz(p_el, "")
        return
    ust.remove(p_el)


def _paragraf_sil_izli(
    p_el: Any,
    sayac: _IdSayaci,
    yazar: str,
    tarih: str,
    isaret_sil: bool = True,
) -> None:
    """Paragrafi w:del ile izli olarak siler; gerekirse paragraf isaretini de izler."""
    for hata in p_el.findall(qn("w:proofErr")):
        p_el.remove(hata)
    eski_runlar = p_el.findall(qn("w:r"))
    if eski_runlar:
        ilk_konum = p_el.index(eski_runlar[0])
        del_el = _rev_ogesi("w:del", sayac.al(), yazar, tarih)
        p_el.insert(ilk_konum, del_el)
        for run in eski_runlar:
            p_el.remove(run)
            _run_del_cevir(run)
            del_el.append(run)
    if isaret_sil:
        _ppr_iz_ekle(p_el, "w:del", sayac.al(), yazar, tarih)


def _paragraf_ekle_temiz(
    referans: Any,
    yeni: str,
    ppr_sablon: Any | None,
    rpr_sablon: Any | None,
) -> Any:
    """Referans paragraftan sonra yeni temiz paragraf ekler."""
    p_yeni = OxmlElement("w:p")
    if ppr_sablon is not None:
        p_yeni.append(copy.deepcopy(ppr_sablon))
    if yeni != "":
        p_yeni.append(_yeni_run(yeni, rpr_sablon))
    referans.addnext(p_yeni)
    return p_yeni


def _paragraf_ekle_izli(
    referans: Any,
    yeni: str,
    ppr_sablon: Any | None,
    rpr_sablon: Any | None,
    sayac: _IdSayaci,
    yazar: str,
    tarih: str,
) -> Any:
    """Referans paragraftan sonra paragraf isaretiyle birlikte izli yeni paragraf ekler."""
    p_yeni = OxmlElement("w:p")
    if ppr_sablon is not None:
        p_yeni.append(copy.deepcopy(ppr_sablon))
    _ppr_iz_ekle(p_yeni, "w:ins", sayac.al(), yazar, tarih)
    if yeni != "":
        ins_el = _rev_ogesi("w:ins", sayac.al(), yazar, tarih)
        ins_el.append(_yeni_run(yeni, rpr_sablon))
        p_yeni.append(ins_el)
    referans.addnext(p_yeni)
    return p_yeni


# ------------------------------------------------------------------ tablo satiri mutasyonlari


def _hucre_degisti_mi(tc_el: Any, eski_metin: str, yeni_metin: str) -> bool:
    """Tablo hucresinin gercekten degisip degismedigini belirler."""
    if yeni_metin == eski_metin:
        return False
    return _hucre_metni(tc_el) != yeni_metin


def _satir_degistir_temiz(tr_el: Any, eski: list[str] | tuple[str, ...], yeni: list[str] | tuple[str, ...]) -> None:
    """Tablo satirinda yalniz metni degisen hucreleri temiz olarak gunceller."""
    for tc, eski_h, yeni_h in zip(tr_el.findall(qn("w:tc")), eski, yeni):
        if not _hucre_degisti_mi(tc, eski_h, yeni_h):
            continue
        paragraflar = tc.findall(qn("w:p"))
        if not paragraflar:
            p0 = OxmlElement("w:p")
            tc.append(p0)
            paragraflar = [p0]
        _paragraf_degistir_temiz(paragraflar[0], yeni_h)
        for fazla in paragraflar[1:]:
            tc.remove(fazla)


def _satir_degistir_izli(
    tr_el: Any,
    eski: list[str] | tuple[str, ...],
    yeni: list[str] | tuple[str, ...],
    sayac: _IdSayaci,
    yazar: str,
    tarih: str,
) -> None:
    """Tablo satirinda yalniz metni degisen hucreleri izli olarak gunceller."""
    for tc, eski_h, yeni_h in zip(tr_el.findall(qn("w:tc")), eski, yeni):
        if not _hucre_degisti_mi(tc, eski_h, yeni_h):
            continue
        paragraflar = tc.findall(qn("w:p"))
        if not paragraflar:
            p0 = OxmlElement("w:p")
            tc.append(p0)
            paragraflar = [p0]
        _paragraf_degistir_izli(paragraflar[0], yeni_h, sayac, yazar, tarih)
        for fazla in paragraflar[1:]:
            _paragraf_sil_izli(fazla, sayac, yazar, tarih, isaret_sil=True)


def _satir_sil_temiz(tr_el: Any) -> None:
    """Tablo satirini kaldirir; tablonun son satiriysa bos tablo birakmamak icin tabloyu kaldirir."""
    tbl = tr_el.getparent()
    if tbl is None:
        return
    tbl.remove(tr_el)
    if tbl.tag == qn("w:tbl") and not tbl.findall(qn("w:tr")):
        ust = tbl.getparent()
        if ust is not None:
            ust.remove(tbl)


def _satir_sil_izli(tr_el: Any, sayac: _IdSayaci, yazar: str, tarih: str) -> None:
    """Tablo satirini w:trPr/w:del ve hucre iceriklerinde w:del ile izli olarak siler."""
    _trpr_iz_ekle(tr_el, "w:del", sayac.al(), yazar, tarih)
    for tc in tr_el.findall(qn("w:tc")):
        paragraflar = tc.findall(qn("w:p"))
        for i, p_el in enumerate(paragraflar):
            # Hucrenin son paragraf isareti silinmez; satir w:trPr/w:del ile kaldirilir.
            son_mu = i == len(paragraflar) - 1
            _paragraf_sil_izli(p_el, sayac, yazar, tarih, isaret_sil=not son_mu)


def _satir_sablonu_hazirla(sablon_tr: Any) -> tuple[Any, list[Any | None]]:
    """Eklenecek satir icin temizlenmis w:tr iskeleti ve hucre basi rPr listesi uretir."""
    yeni_tr = copy.deepcopy(sablon_tr)
    trpr = yeni_tr.find(qn("w:trPr"))
    if trpr is not None:
        for kaldir in (qn("w:tblHeader"), qn("w:ins"), qn("w:del"), qn("w:trPrChange")):
            for el in trpr.findall(kaldir):
                trpr.remove(el)
        if len(trpr) == 0:
            yeni_tr.remove(trpr)

    rpr_listesi: list[Any | None] = []
    for tc in yeni_tr.findall(qn("w:tc")):
        paragraflar = tc.findall(qn("w:p"))
        p0 = paragraflar[0] if paragraflar else OxmlElement("w:p")
        rpr = _ilk_metinli_rpr(p0)
        rpr_listesi.append(rpr)
        ppr = _ppr_sablon_kopya(p0, baslik_mi=False)

        for cocuk in list(tc):
            if cocuk.tag != qn("w:tcPr"):
                tc.remove(cocuk)
        temiz_p = OxmlElement("w:p")
        if ppr is not None:
            temiz_p.append(ppr)
        tc.append(temiz_p)

    return yeni_tr, rpr_listesi


def _satir_ekle_temiz(referans: Any, yeni: list[str] | tuple[str, ...], sablon_tr: Any) -> Any:
    """Referans satirdan sonra temiz yeni tablo satiri ekler."""
    yeni_tr, rpr_listesi = _satir_sablonu_hazirla(sablon_tr)
    for tc, metin, rpr in zip(yeni_tr.findall(qn("w:tc")), yeni, rpr_listesi):
        if metin != "":
            tc.find(qn("w:p")).append(_yeni_run(metin, rpr))
    referans.addnext(yeni_tr)
    return yeni_tr


def _satir_ekle_izli(
    referans: Any,
    yeni: list[str] | tuple[str, ...],
    sablon_tr: Any,
    sayac: _IdSayaci,
    yazar: str,
    tarih: str,
) -> Any:
    """Referans satirdan sonra w:trPr/w:ins ve hucrelerde w:ins ile yeni satir ekler."""
    yeni_tr, rpr_listesi = _satir_sablonu_hazirla(sablon_tr)
    _trpr_iz_ekle(yeni_tr, "w:ins", sayac.al(), yazar, tarih)
    for tc, metin, rpr in zip(yeni_tr.findall(qn("w:tc")), yeni, rpr_listesi):
        if metin != "":
            ins_el = _rev_ogesi("w:ins", sayac.al(), yazar, tarih)
            ins_el.append(_yeni_run(metin, rpr))
            tc.find(qn("w:p")).append(ins_el)
    referans.addnext(yeni_tr)
    return yeni_tr


# ------------------------------------------------------------------ uygulama & kayit


def _plani_uygula(
    doc: Any,
    birim_listesi: list[Birim],
    plan: dict[int, dict[str, Any]],
    izli_mi: bool,
    yazar: str,
    tarih: str,
) -> None:
    """Dogrulanmis degisiklik planini belge uzerinde uygular."""
    stiller = _stil_haritasi(doc)
    sayac = _IdSayaci(doc) if izli_mi else None

    ek_sablonlar: dict[int, tuple[Any | None, Any | None]] = {}
    for idx, isler in plan.items():
        if not isler["eklemeler"]:
            continue
        birim = birim_listesi[idx]
        if birim.tur != "paragraf":
            continue
        oge = birim.oge
        if _baslik_mi(oge, stiller):
            ek_sablonlar[idx] = _baslik_sonrasi_govde_sablonu(birim_listesi, idx, stiller)
        else:
            ek_sablonlar[idx] = (
                _ppr_sablon_kopya(oge, baslik_mi=False),
                _ilk_metinli_rpr(oge),
            )

    for idx, isler in plan.items():
        birim = birim_listesi[idx]
        oge = birim.oge
        yerinde = isler["yerinde"]
        eklemeler = isler["eklemeler"]

        if birim.tur == "paragraf":
            ppr_sablon, rpr_sablon = ek_sablonlar.get(idx, (None, None))

            if yerinde is not None:
                if yerinde["islem"] == "degistir":
                    if izli_mi:
                        assert sayac is not None
                        _paragraf_degistir_izli(oge, yerinde["yeni"], sayac, yazar, tarih)
                    else:
                        _paragraf_degistir_temiz(oge, yerinde["yeni"])
                elif yerinde["islem"] == "sil":
                    if izli_mi:
                        assert sayac is not None
                        _paragraf_sil_izli(oge, sayac, yazar, tarih, isaret_sil=True)
                    else:
                        _paragraf_sil_temiz(oge)

            referans = oge
            for ek in eklemeler:
                if izli_mi:
                    assert sayac is not None
                    referans = _paragraf_ekle_izli(
                        referans, ek["yeni"], ppr_sablon, rpr_sablon, sayac, yazar, tarih
                    )
                else:
                    referans = _paragraf_ekle_temiz(referans, ek["yeni"], ppr_sablon, rpr_sablon)
        else:
            sablon_tr = copy.deepcopy(oge) if eklemeler else None

            if yerinde is not None:
                if yerinde["islem"] == "degistir":
                    if izli_mi:
                        assert sayac is not None
                        _satir_degistir_izli(oge, yerinde["eski"], yerinde["yeni"], sayac, yazar, tarih)
                    else:
                        _satir_degistir_temiz(oge, yerinde["eski"], yerinde["yeni"])
                elif yerinde["islem"] == "sil":
                    if izli_mi:
                        assert sayac is not None
                        _satir_sil_izli(oge, sayac, yazar, tarih)
                    else:
                        _satir_sil_temiz(oge)

            referans = oge
            for ek in eklemeler:
                if izli_mi:
                    assert sayac is not None
                    referans = _satir_ekle_izli(referans, ek["yeni"], sablon_tr, sayac, yazar, tarih)
                else:
                    referans = _satir_ekle_temiz(referans, ek["yeni"], sablon_tr)


def _cikti_yol_hatalari(kaynak: str, izli: str, temiz: str) -> list[str]:
    """Cikti yollarinin mevcut dosya veya kaynakla cakismadigini denetler."""
    hatalar: list[str] = []
    if os.path.exists(izli):
        hatalar.append(f"İzli çıktı dosyası zaten var, üzerine yazılmaz: {izli}")
    if os.path.exists(temiz):
        hatalar.append(f"Temiz çıktı dosyası zaten var, üzerine yazılmaz: {temiz}")
    if os.path.abspath(izli) == os.path.abspath(temiz):
        hatalar.append("İzli ve temiz çıktı yolları aynı olamaz.")
    if os.path.abspath(izli) == os.path.abspath(kaynak):
        hatalar.append("İzli çıktı yolu kaynak dosya ile aynı olamaz.")
    if os.path.abspath(temiz) == os.path.abspath(kaynak):
        hatalar.append("Temiz çıktı yolu kaynak dosya ile aynı olamaz.")
    return hatalar


def _atomik_kaydet(izli_doc: Any, temiz_doc: Any, izli: str, temiz: str) -> list[str]:
    """Iki belgeyi once gecici dosyalara yazar, sonra tasir; hatada ikisini de temizler."""
    izli_tmp: str | None = None
    temiz_tmp: str | None = None
    izli_tasindi = False
    try:
        izli_dizin = os.path.dirname(os.path.abspath(izli))
        temiz_dizin = os.path.dirname(os.path.abspath(temiz))

        fd1, izli_tmp = tempfile.mkstemp(prefix=".tmp_izli_", suffix=".docx", dir=izli_dizin)
        os.close(fd1)
        izli_doc.save(izli_tmp)

        fd2, temiz_tmp = tempfile.mkstemp(prefix=".tmp_temiz_", suffix=".docx", dir=temiz_dizin)
        os.close(fd2)
        temiz_doc.save(temiz_tmp)

        if os.path.exists(izli) or os.path.exists(temiz):
            raise FileExistsError("Çıktı dosyası yazım sırasında oluştu; üzerine yazılmaz.")

        os.replace(izli_tmp, izli)
        izli_tmp = None
        izli_tasindi = True
        os.replace(temiz_tmp, temiz)
        temiz_tmp = None
    except Exception as exc:      # kayit hangi nedenle dusurse dussun yarim dosya kalmaz
        if izli_tasindi and os.path.exists(izli):
            try:
                os.unlink(izli)
            except OSError:
                pass
        for gecici in (izli_tmp, temiz_tmp):
            if gecici and os.path.exists(gecici):
                try:
                    os.unlink(gecici)
                except OSError:
                    pass
        return [f"Çıktı dosyası yazılamadı: {exc}"]
    return []


# ------------------------------------------------------------------ onay & revizyon


_TR_ASCII = str.maketrans({
    "İ": "i", "I": "i", "ı": "i",
    "Ş": "s", "ş": "s",
    "Ğ": "g", "ğ": "g",
    "Ü": "u", "ü": "u",
    "Ö": "o", "ö": "o",
    "Ç": "c", "ç": "c",
    "Â": "a", "â": "a",
    "Î": "i", "î": "i",
    "Û": "u", "û": "u",
})

_REV_ARTTIR_RE = re.compile(
    r"^(?P<onek>(?i:rev(?:[iİı]zyon)?)(?:\.\s*|\s+)|(?i:rev)(?=[0-9])|(?i:r\.\s*))?"
    r"(?P<deger>[0-9]+|[A-Z])$"
)

_INLINE_REV_RE = re.compile(
    r"^(?P<etiket>(?i:rev(?:[iİı]zyon)?)\s*\.?\s*(?:(?i:no)\.?\s+)?|"
    r"(?i:rev(?:[iİı]zyon)?)(?:\.\s*|\s+)|(?i:rev)(?=[0-9]))"
    r"(?P<rev>(?:(?i:rev\.?\s*))?(?:[0-9]+|[A-Z]))"
    r"(?:\s*/\s*(?P<tarih>(?:\d{1,2}[./-]\d{1,2}[./-]\d{2,4}|\d{4}[./-]\d{1,2}[./-]\d{1,2})?))?$"
)

_ALT_KOD_REV_TARIH_RE = re.compile(
    r"(?P<kod>[A-Za-zÇĞİÖŞÜçğıöşü0-9]+(?:-[A-Za-zÇĞİÖŞÜçğıöşü0-9]+)+)"
    r"(?P<s1>\s*/\s*)"
    r"(?P<rev>(?:(?i:rev\.?\s*))?(?:[0-9]+|[A-Z]))"
    r"(?P<s2>\s*/\s*)"
    r"(?P<tarih>\d{1,2}[./-]\d{1,2}[./-]\d{2,4}|\d{4}[./-]\d{1,2}[./-]\d{1,2})"
)

_TARIH_SAYI_RE = re.compile(
    r"(?<!\d)(?:\d{4}[-./]\d{1,2}[-./]\d{1,2}|\d{1,2}[-./]\d{1,2}[-./]\d{2,4})(?!\d)"
)
_AY_ADLARI = (
    r"ocak|şubat|subat|mart|nisan|mayıs|mayis|haziran|temmuz|"
    r"ağustos|agustos|eylül|eylul|ekim|kasım|kasim|aralık|aralik"
)
_TARIH_METIN_RE = re.compile(
    rf"(?i)(?<!\w)(?:\d{{1,2}}\s+)?(?:{_AY_ADLARI})\s+\d{{4}}(?!\w)"
)
_REV_TARIH_BOL_RE = re.compile(
    r"^(?P<rev>.+?)\s*/\s*(?P<tarih>(?:\d{1,2}[./-]\d{1,2}[./-]\d{2,4}|\d{4}[./-]\d{1,2}[./-]\d{1,2})?)$"
)
_PARANTEZ_RE = re.compile(r"^(?P<dis>.+?)\s*\((?P<ic>[^()]+)\)$")
_ONAY_AYRAC_RE = re.compile(r"\s+[-–—]\s+|\s*[/|,]\s*")
_SAYFA_BOL_RE = re.compile(r"(?i)\s+(?=sayfa\b)")
_BOS_YER_TUTUCU_RE = re.compile(r"[-–—_./\\:*\s]+")

_REV_ETIKETLER = frozenset({
    "revizyon no", "rev no", "revizyon", "rev", "revizyon numarasi", "rev numarasi",
})
_KORUNAN_TARIH_ETIKETLER = frozenset({
    "yayin tarihi", "ilk yayin tarihi", "yayinlanma tarihi",
})
_TARIH_ETIKETLER = frozenset({
    "yururluk tarihi", "yururluluk tarihi", "yururluk", "yururluluk",
    "revizyon tarihi", "rev tarihi", "rev tarih",
    "onay tarihi", "onaylanma tarihi",
    "yayin / revizyon tarihi", "yayin/revizyon tarihi",
})
_ONAY_ETIKETLER = frozenset({
    "hazirlayan", "hazirlayanlar",
    "kontrol eden", "kontrol",
    "gozden geciren", "duzenleyen", "yururluge koyan",
    "onaylayan", "onay", "onayi veren", "onaylayan yonetici", "hazirlayan / onaylayan", "hazirlayan/onaylayan",
    "prepared by", "reviewed by", "approved by",
    "imza", "imzasi", "imza / kase", "imza/kase",
    "ad soyad", "adi soyadi", "ad / soyad", "ad/soyad", "ad-soyad", "isim soyisim",
    "adi soyadi / imza", "ad soyad / imza", "adi soyadi/imza", "ad soyad/imza",
})
_IMZA_ETIKETLER = frozenset({"imza", "imzasi", "imza / kase", "imza/kase"})
_IMZA_ALTI_ETIKETLER = _IMZA_ETIKETLER | {"tarih", "tarihi", "unvan", "unvani", "gorev", "gorevi"}
_DURUM_ETIKETLER = frozenset({"durum", "dokuman durumu"})
_META_ETIKETLER = frozenset({
    "dokuman no", "dokuman kodu", "dok no", "dokuman adi", "dokuman turu",
    "gizlilik", "gizlilik derecesi", "sahip", "dokuman sahibi", "dokuman sahibi (rol)",
    "gozden gecirme", "erisim", "erisim grubu", "saklama", "saklama suresi",
    *_REV_ETIKETLER, *_KORUNAN_TARIH_ETIKETLER, *_TARIH_ETIKETLER,
})
_DIGER_ETIKETLER = frozenset({
    "dokuman basligi", "sayfa", "sayfa no", "gizlilik sinifi",
    "bolum", "birim", "departman", "unvan", "unvani", "gorev", "gorevi",
    "tarih", "tarihi", "standart", "standart maddeleri", "kapsam",
    "onay gerekcesi", "aciklama", "degisiklik", "degisiklik aciklamasi",
    "yapan", "rol", "sorumluluk", "esas surum", "sistem", "kurulus", "firma",
    *_META_ETIKETLER,
})
_DURUM_DEGERLERI = frozenset({
    "yururlukte", "onayli", "onaylandi", "gecerli", "yayinlandi", "yayinda",
    "aktif", "taslak", "iptal", "askida", "revizyonda",
    "published", "approved", "active", "draft", "effective",
})
_KISALTMA_UNVANLAR = frozenset({"ceo", "cto", "cfo", "coo", "ciso", "cio", "dpo"})
_SAYFA_ALAN_ADLARI = frozenset({"PAGE", "NUMPAGES", "SECTIONPAGES", "SECTION"})
_RESIM_ETIKETLERI = frozenset({qn("w:drawing"), qn("w:pict"), qn("w:object")})
_IMZA_SATIRI_ADLARI = frozenset({"sigline", "signatureline"})


def revizyon_arttir(metin: str) -> str | None:
    """Revizyon numarasini kendi bicimini koruyarak bir arttirir; anlasilmazsa None."""
    if not isinstance(metin, str):
        return None
    m = _REV_ARTTIR_RE.match(metin.strip())
    if not m:
        return None
    onek = m.group("onek") or ""
    deger = m.group("deger")
    if deger.isdigit():
        return f"{onek}{str(int(deger) + 1).zfill(len(deger))}"
    if deger == "Z":
        return None
    return f"{onek}{chr(ord(deger) + 1)}"


def _rev_bicimli_yerlestir(eski: str, yeni_revizyon: str) -> str:
    """Eski revizyon degerindeki oneki (Rev. / R. vb.) koruyarak yeni degeri yazar."""
    yeni = yeni_revizyon.strip()
    m_yeni = _REV_ARTTIR_RE.match(yeni)
    yeni_cekirdek = m_yeni.group("deger") if m_yeni else yeni
    m_eski = _REV_ARTTIR_RE.match(eski.strip())
    if m_eski:
        onek = m_eski.group("onek") or ""
        if onek:
            return f"{onek}{yeni_cekirdek}"
        return yeni_cekirdek if m_yeni and m_yeni.group("onek") else yeni
    return yeni


def _etiket_normal(metin: str) -> str:
    """Buyuk/kucuk, Turkce harf, nokta ve sondaki ':' farkini kaldirir."""
    s = _normal(metin).replace("I\u0307", "i").translate(_TR_ASCII).lower()
    s = re.sub(r"\.\s*", " ", s)
    return _BOSLUK_RE.sub(" ", s).rstrip(" :").strip()


def _elle_ekle(elle: list[str], ileti: str) -> None:
    if ileti not in elle:
        elle.append(ileti)


def _etiket_turu(
    metin: str,
    *,
    tarih_kabul: bool = False,
    durum_kabul: bool = False,
) -> tuple[str | None, str, bool]:
    """Metni hedef etiket turune siniflar -> (tur, gorunen_etiket, imza_mi)."""
    anahtar = _etiket_normal(metin)
    if not anahtar or anahtar in _KORUNAN_TARIH_ETIKETLER:
        return None, "", False
    ad = _normal(metin).rstrip(" :").strip()
    if anahtar in _REV_ETIKETLER:
        return "rev", ad, False
    if anahtar in _TARIH_ETIKETLER or (tarih_kabul and anahtar in ("tarih", "tarihi")):
        return "tarih", ad, False
    if anahtar in _ONAY_ETIKETLER:
        return "onay", ad, anahtar in _IMZA_ETIKETLER
    if anahtar == "dokuman durumu" or (durum_kabul and anahtar == "durum"):
        return "durum", ad, False
    if anahtar == "durum":
        return "durum_aday", ad, False
    return None, "", False


def _herhangi_etiket_mi(metin: str) -> bool:
    """Hucre metninin bilinen bir etiket (hedef veya diger ustbilgi etiketi) olup olmadigi."""
    s = _normal(metin)
    if not s:
        return False
    anahtar = _etiket_normal(s)
    if (
        anahtar in _REV_ETIKETLER
        or anahtar in _TARIH_ETIKETLER
        or anahtar in _ONAY_ETIKETLER
        or anahtar in _DURUM_ETIKETLER
        or anahtar in _DIGER_ETIKETLER
    ):
        return True
    if ":" in s:
        sol = _etiket_normal(s.split(":", 1)[0])
        if (
            sol in _REV_ETIKETLER
            or sol in _TARIH_ETIKETLER
            or sol in _ONAY_ETIKETLER
            or sol in _DURUM_ETIKETLER
            or sol in _DIGER_ETIKETLER
        ):
            return True
    return s.endswith(":") and len(s) <= 35 and not _tarih_mi(s[:-1])


def _bos_yer_tutucu_mu(metin: str) -> bool:
    s = metin.strip()
    return not s or bool(_BOS_YER_TUTUCU_RE.fullmatch(s))


def _tarih_mi(metin: str) -> bool:
    s = metin.strip(" ()[]-–—")
    return bool(s) and bool(_TARIH_SAYI_RE.fullmatch(s) or _TARIH_METIN_RE.fullmatch(s))


def _tarih_ayikla(metin: str) -> tuple[str, bool]:
    temiz = _TARIH_METIN_RE.sub("", _TARIH_SAYI_RE.sub("", metin))
    degisti = temiz != metin
    temiz = re.sub(r"\(\s*\)", "", temiz)
    temiz = _BOSLUK_RE.sub(" ", temiz).strip(" -–—/,|:")
    return temiz, degisti


def _unvan_mi(metin: str) -> bool:
    s = _normal(metin)
    if not s:
        return False
    for k in s.split(" "):
        temiz = hafiza._tr_lower(k.strip(".,;:()/-&"))
        if not temiz:
            continue
        if (
            temiz in hafiza.UNVAN_ANAHTAR_KELIMELER
            or temiz.lower() in hafiza.UNVAN_ANAHTAR_KELIMELER
            or temiz in _KISALTMA_UNVANLAR
            or hafiza._birim_sozcugu_mu(k)
        ):
            return True
    return False


def _onay_parca_sinifla(parca: str) -> tuple[Literal["bos", "sil", "kal", "belirsiz"], str]:
    if _bos_yer_tutucu_mu(parca):
        return "bos", ""
    if _tarih_mi(parca):
        return "sil", ""
    kalan, tarih_vardi = _tarih_ayikla(parca)
    if tarih_vardi and _bos_yer_tutucu_mu(kalan):
        return "sil", ""
    hedef = kalan if tarih_vardi else parca.strip()
    if hafiza._kisi_adi_mi(hedef, birim=True):
        return "sil", ""
    if _unvan_mi(hedef):
        return "kal", hedef if tarih_vardi else parca.strip()
    return "belirsiz", parca.strip()


def _onay_degeri_temizle(metin: str, imza_mi: bool = False) -> tuple[str | None, bool]:
    """Onay hucresi satirinda kisi adi ve tarihi siler, unvani birakir; belirsizse (None, True)."""
    if _bos_yer_tutucu_mu(metin):
        return metin, False
    if imza_mi:
        return "", False

    m_par = _PARANTEZ_RE.match(metin.strip())
    if m_par:
        dis_tur, dis_metin = _onay_parca_sinifla(m_par.group("dis"))
        ic_tur, ic_metin = _onay_parca_sinifla(m_par.group("ic"))
        if dis_tur == "sil" and ic_tur == "kal":
            return ic_metin, False
        if dis_tur == "kal" and ic_tur == "sil":
            return dis_metin, False
        if dis_tur == "sil" and ic_tur in ("sil", "bos"):
            return "", False
        if dis_tur == "kal" and ic_tur != "sil" and not _ONAY_AYRAC_RE.search(m_par.group("dis")):
            return metin.strip(), False

    parcalar = _ONAY_AYRAC_RE.split(metin.strip())
    if len(parcalar) > 1:
        kalanlar: list[str] = []
        silindi = False
        for parca in parcalar:
            if _PARANTEZ_RE.match(parca):
                temiz_p, belirsiz_p = _onay_degeri_temizle(parca, imza_mi=False)
                if belirsiz_p:
                    return None, True
                if temiz_p != parca.strip():
                    silindi = True
                if temiz_p:
                    kalanlar.append(temiz_p)
                continue
            tur, deger = _onay_parca_sinifla(parca)
            if tur == "belirsiz":
                return None, True
            if tur == "sil":
                silindi = True
            elif tur == "kal":
                if deger != parca.strip():
                    silindi = True
                kalanlar.append(deger)
        if not silindi:
            return metin.strip(), False
        return " - ".join(kalanlar), False

    tur, deger = _onay_parca_sinifla(metin)
    if tur == "sil":
        return "", False
    if tur == "kal":
        return deger, False
    if tur == "bos":
        return metin, False
    return None, True


def _imza_satiri_var_mi(oge: Any) -> bool:
    for el in oge.iter():
        if isinstance(el.tag, str) and el.tag.rsplit("}", 1)[-1].lower() in _IMZA_SATIRI_ADLARI:
            return True
    return False


def _resim_veya_imza_var_mi(oge: Any) -> bool:
    for el in oge.iter():
        if not isinstance(el.tag, str):
            continue
        if el.tag in _RESIM_ETIKETLERI or el.tag.rsplit("}", 1)[-1].lower() in _IMZA_SATIRI_ADLARI:
            return True
    return False


# ------------------------------------------------------------------ paragraf token & alan koruma


class _Token(NamedTuple):
    bas: int
    son: int
    tur: Literal["t", "ozel", "alan"]
    oge: Any
    metin: str


def _alan_sayfa_mi(oge: Any) -> bool:
    """w:fldSimple veya karmasik alan kodunun PAGE/NUMPAGES turunde olup olmadigi."""
    if oge.tag == qn("w:fldSimple"):
        kod = (oge.get(qn("w:instr")) or "").strip().split()
        return bool(kod) and kod[0].upper() in _SAYFA_ALAN_ADLARI
    return False


def _paragraf_tokenleri(p_el: Any) -> tuple[list[_Token], str]:
    """Paragrafi w:t, ozel (tab/br/tire) ve alan tokenlarina ayirir; PAGE alanlarini bozmaz."""
    tokenler: list[_Token] = []
    parcalar: list[str] = []
    pos = 0
    alan_derinligi = 0

    for cocuk in p_el:
        etiket = cocuk.tag
        if etiket in _ATLANACAK_METIN_ETIKETLERI:
            continue
        if etiket == qn("w:fldSimple"):
            metin = _paragraf_metni(cocuk)
            tokenler.append(_Token(pos, pos + len(metin), "alan", cocuk, metin))
            parcalar.append(metin)
            pos += len(metin)
        elif etiket == qn("w:r"):
            for alt in cocuk:
                at = alt.tag
                if at in _ATLANACAK_METIN_ETIKETLERI:
                    continue
                if at == qn("w:fldChar"):
                    ft = (alt.get(qn("w:fldCharType")) or "").lower()
                    if ft == "begin":
                        if alan_derinligi == 0:
                            tokenler.append(_Token(pos, pos, "alan", alt, ""))
                        alan_derinligi += 1
                    elif ft == "end" and alan_derinligi > 0:
                        alan_derinligi -= 1
                elif at == qn("w:t"):
                    metin = alt.text or ""
                    tur: Literal["t", "ozel", "alan"] = "alan" if alan_derinligi > 0 else "t"
                    tokenler.append(_Token(pos, pos + len(metin), tur, alt, metin))
                    parcalar.append(metin)
                    pos += len(metin)
                elif at in (qn("w:tab"), qn("w:ptab")):
                    tur = "alan" if alan_derinligi > 0 else "ozel"
                    tokenler.append(_Token(pos, pos + 1, tur, alt, "\t"))
                    parcalar.append("\t")
                    pos += 1
                elif at in (qn("w:br"), qn("w:cr")):
                    tur = "alan" if alan_derinligi > 0 else "ozel"
                    tokenler.append(_Token(pos, pos + 1, tur, alt, "\n"))
                    parcalar.append("\n")
                    pos += 1
                elif at == qn("w:noBreakHyphen"):
                    tur = "alan" if alan_derinligi > 0 else "ozel"
                    tokenler.append(_Token(pos, pos + 1, tur, alt, "-"))
                    parcalar.append("-")
                    pos += 1
                elif at == qn("w:softHyphen"):
                    tur = "alan" if alan_derinligi > 0 else "ozel"
                    tokenler.append(_Token(pos, pos + 1, tur, alt, "\u00ad"))
                    parcalar.append("\u00ad")
                    pos += 1
        elif etiket in (qn("w:hyperlink"), qn("w:sdt")):
            metin = _paragraf_metni(cocuk)
            tokenler.append(_Token(pos, pos + len(metin), "alan", cocuk, metin))
            parcalar.append(metin)
            pos += len(metin)

    return tokenler, "".join(parcalar)


def _paragraf_tum_alanlar_sayfa_mi(p_el: Any) -> bool:
    """Paragraftaki tum alan kodlarinin PAGE/NUMPAGES turunde olup olmadigi."""
    bulundu = False
    for el in p_el.iter(qn("w:fldSimple")):
        bulundu = True
        if not _alan_sayfa_mi(el):
            return False
    for el in p_el.iter(qn("w:instrText")):
        kod = (el.text or "").strip().split()
        if kod:
            bulundu = True
            if kod[0].upper() not in _SAYFA_ALAN_ADLARI:
                return False
    return bulundu


def _paragraf_alan_cakismasi(
    tokenler: list[_Token],
    bas: int,
    son: int,
    *,
    uc_dahil: bool = False,
) -> bool:
    for tok in tokenler:
        if tok.tur != "alan":
            continue
        if bas == son:
            if tok.bas <= bas <= tok.son:
                return True
        elif (
            (tok.bas < son and tok.son > bas)
            or (tok.bas == tok.son and (bas <= tok.bas <= son if uc_dahil else bas <= tok.bas < son))
        ):
            return True
    return False


def _t_metin_yaz(t_el: Any, metin: str) -> None:
    t_el.text = metin
    if metin != metin.strip() or "\u00a0" in metin or "  " in metin:
        t_el.set(XML_SPACE, "preserve")
    elif XML_SPACE in t_el.attrib:
        del t_el.attrib[XML_SPACE]


def _paragraf_span_degistir(p_el: Any, bas: int, son: int, yeni: str) -> bool:
    """Paragraftaki [bas, son) araligini ilk run bicimini koruyarak degistirir; alan varsa False."""
    tokenler, _ = _paragraf_tokenleri(p_el)
    if _paragraf_alan_cakismasi(tokenler, bas, son):
        return False

    if bas == son:
        if not yeni:
            return True
        for tok in reversed(tokenler):
            if tok.tur == "t" and tok.son == bas:
                _t_metin_yaz(tok.oge, f"{tok.metin}{yeni}")
                return True
        p_el.append(_yeni_run(yeni, _ilk_metinli_rpr(p_el)))
        return True

    cakisan = [tok for tok in tokenler if tok.son > bas and tok.bas < son]
    if not cakisan:
        if yeni:
            p_el.append(_yeni_run(yeni, _ilk_metinli_rpr(p_el)))
        return True

    yerlestirildi = False
    bosalan_runlar: list[Any] = []
    for tok in cakisan:
        kes_bas = max(bas, tok.bas) - tok.bas
        kes_son = min(son, tok.son) - tok.bas
        if tok.tur == "t":
            on = tok.metin[:kes_bas]
            sonra = tok.metin[kes_son:]
            if not yerlestirildi:
                yeni_t = f"{on}{yeni}{sonra}"
                yerlestirildi = True
            else:
                yeni_t = f"{on}{sonra}"
            _t_metin_yaz(tok.oge, yeni_t)
            if yeni_t == "" and tok is not cakisan[0]:
                ust = tok.oge.getparent()
                if ust is not None:
                    ust.remove(tok.oge)
                    if ust.tag == qn("w:r"):
                        bosalan_runlar.append(ust)
        elif tok.tur == "ozel":
            ust = tok.oge.getparent()
            if ust is not None:
                if not yerlestirildi and yeni:
                    t_el = OxmlElement("w:t")
                    _t_metin_yaz(t_el, yeni)
                    ust.replace(tok.oge, t_el)
                    yerlestirildi = True
                else:
                    ust.remove(tok.oge)
                    if ust.tag == qn("w:r"):
                        bosalan_runlar.append(ust)

    for r_el in bosalan_runlar:
        if r_el.getparent() is not None and all(c.tag == qn("w:rPr") for c in r_el):
            r_el.getparent().remove(r_el)
    return True


def _paragraf_hucre_degeri_degistir(p_el: Any, yeni: str) -> bool:
    """Deger hucresi paragrafini degistirir; PAGE alanini korur, deger alan icindeyse False."""
    tokenler, tam = _paragraf_tokenleri(p_el)
    alanlar = [tok for tok in tokenler if tok.tur == "alan"]
    if not alanlar:
        return _paragraf_span_degistir(p_el, 0, len(tam), yeni)
    if not _paragraf_tum_alanlar_sayfa_mi(p_el):
        return False
    ilk_alan_bas = alanlar[0].bas
    on_kisim = tam[:ilk_alan_bas]
    m_sayfa = _SAYFA_BOL_RE.search(on_kisim)
    bitis = m_sayfa.start() if m_sayfa else on_kisim.find("\t")
    if bitis < 0:
        bitis = ilk_alan_bas
    if not tam[:bitis].strip():
        return False
    hedef_son = bitis
    while hedef_son > 0 and tam[hedef_son - 1].isspace():
        hedef_son -= 1
    return _paragraf_span_degistir(p_el, 0, hedef_son, yeni)


# ------------------------------------------------------------------ tablo & bolge islemleri


def _tablo_izgarasi(tbl_el: Any) -> list[list[Any]]:
    """Tabloyu (satir, sutun) -> w:tc izgarasina acar; gridSpan, vMerge ve hMerge'i cozer."""
    izgara: list[list[Any]] = []
    for r_idx, tr in enumerate(tbl_el.findall(qn("w:tr"))):
        satir: list[Any] = []
        col = 0
        for tc in tr.findall(qn("w:tc")):
            tcpr = tc.find(qn("w:tcPr"))
            span = 1
            vmerge = None
            hmerge = None
            if tcpr is not None:
                gs = tcpr.find(qn("w:gridSpan"))
                if gs is not None:
                    try:
                        span = max(1, int(gs.get(qn("w:val"), "1")))
                    except ValueError:
                        span = 1
                vm = tcpr.find(qn("w:vMerge"))
                if vm is not None:
                    vmerge = (vm.get(qn("w:val")) or "").lower()
                hm = tcpr.find(qn("w:hMerge"))
                if hm is not None:
                    hmerge = (hm.get(qn("w:val")) or "").lower()
            asil_tc = tc
            if vmerge is not None and vmerge != "restart" and r_idx > 0 and col < len(izgara[r_idx - 1]):
                asil_tc = izgara[r_idx - 1][col]
            elif hmerge is not None and hmerge != "restart" and satir:
                asil_tc = satir[-1]
            for _ in range(span):
                satir.append(asil_tc)
                col += 1
        izgara.append(satir)
    return izgara


def _revizyon_tarihcesi_sutunlari(tbl_el: Any) -> tuple[int, int, int] | None:
    """Basliklarinda revizyon no, tarih ve aciklama/degisiklik olan tablonun sutun indeksleri."""
    satirlar = tbl_el.findall(qn("w:tr"))
    if not satirlar:
        return None
    baslik_tr = satirlar[0]
    if len(baslik_tr.findall(qn("w:tc"))) == 1 and len(satirlar) >= 2:
        baslik_tr = satirlar[1]
    tcler = baslik_tr.findall(qn("w:tc"))
    if len(tcler) < 3:
        return None

    rev_col = tarih_col = aciklama_col = None
    for i, tc in enumerate(tcler):
        anahtar = _etiket_normal(_hucre_metni(tc))
        if rev_col is None and anahtar in _REV_ETIKETLER:
            rev_col = i
        elif tarih_col is None and "tarih" in anahtar:
            tarih_col = i
        elif aciklama_col is None and ("aciklama" in anahtar or "degisiklik" in anahtar):
            aciklama_col = i
    if rev_col is not None and tarih_col is not None and aciklama_col is not None:
        return rev_col, tarih_col, aciklama_col
    return None


def _parca_araliklari(tam: str) -> list[tuple[int, int]]:
    """Paragraf metnini |, tab, satir sonu ve Sayfa oncesinden bolerek (bas, son) verir."""
    araliklar: list[tuple[int, int]] = []
    bas = 0
    for i, ch in enumerate(tam):
        if ch in "|\t\n":
            araliklar.append((bas, i))
            bas = i + 1
    araliklar.append((bas, len(tam)))

    sonuc: list[tuple[int, int]] = []
    for a, b in araliklar:
        parca = tam[a:b]
        m = _SAYFA_BOL_RE.search(parca)
        if m:
            sonuc.append((a, a + m.start()))
            sonuc.append((a + m.end(), b))
        else:
            sonuc.append((a, b))
    return sonuc


def _govde_duzyazi_mu(deger: str, tur: str) -> bool:
    """Govde paragrafinda etiket sonrasi metnin duz yazi cumlesi olup olmadigini denetler."""
    s = deger.strip()
    if not s:
        return False
    if tur == "rev":
        return len(s) > 25 or (s.endswith(".") and not _REV_ARTTIR_RE.match(s))
    if tur == "tarih":
        return len(s) > 35 or (not _tarih_mi(s) and not _bos_yer_tutucu_mu(s))
    if tur == "durum":
        return len(s) > 30
    if tur == "onay":
        if len(s) > 80 or len(s.split()) > 9:
            return True
        if s.endswith(".") and not re.search(r"(?i)(?:a\.ş\.|ltd\.|şti\.|dr\.|müh\.|av\.)$", s):
            return True
    return False


def _paragraf_inline_isle(
    p_el: Any,
    bolge: str,
    yeni_revizyon: str,
    durum: dict[str, Any],
    *,
    altbilgi_mi: bool = False,
    tarih_kabul: bool = False,
    durum_kabul: bool = False,
    govde_paragrafinda: bool = False,
) -> bool:
    """Paragraftaki satir ici etiket/degerleri ve altbilgi kod/rev/tarih bicimini isler."""
    if any(el.tag in (qn("w:ins"), qn("w:del")) for el in p_el):
        return False

    tokenler, tam = _paragraf_tokenleri(p_el)
    degisimler: list[tuple[int, int, str, str]] = []
    eslesti = False

    if altbilgi_mi:
        for m in _ALT_KOD_REV_TARIH_RE.finditer(tam):
            eslesti = True
            durum["rev_bulundu"] = True
            yeni_rev = _rev_bicimli_yerlestir(m.group("rev"), yeni_revizyon)
            yeni_kod = f"{m.group('kod')}{m.group('s1')}{yeni_rev}"
            degisimler.append((m.start(), m.end(), yeni_kod, "Revizyon No"))

    for a, b in _parca_araliklari(tam):
        ham = tam[a:b]
        ic_bas = a + (len(ham) - len(ham.lstrip()))
        ic_son = b - (len(ham) - len(ham.rstrip()))
        if ic_bas >= ic_son:
            continue
        parca = tam[ic_bas:ic_son]
        if any(bas <= ic_bas and ic_son <= son for bas, son, _, _ in degisimler):
            continue

        if ":" in parca:
            kolon = parca.index(":")
            sol = parca[:kolon]
            sag_bas = ic_bas + kolon + 1
            sag_ham = tam[sag_bas:ic_son]
            sag_trim = sag_ham.strip()
            tur, etiket_ad, imza_mi = _etiket_turu(sol, tarih_kabul=tarih_kabul, durum_kabul=durum_kabul)
            if tur is None:
                continue
            alan_var = _paragraf_alan_cakismasi(tokenler, sag_bas, b, uc_dahil=not sag_trim)
            if not sag_trim and not alan_var:
                if govde_paragrafinda:
                    if tur == "rev":
                        durum["rev_bulundu"] = True
                    elif tur == "onay":
                        durum["onay_bulundu"] = True
                continue
            if tur == "durum_aday":
                if _etiket_normal(sag_trim) not in _DURUM_DEGERLERI:
                    continue
                tur = "durum"
            if govde_paragrafinda and sag_trim and _govde_duzyazi_mu(sag_trim, tur):
                continue

            eslesti = True
            if tur == "rev":
                durum["rev_bulundu"] = True
            elif tur == "onay":
                durum["onay_bulundu"] = True

            if alan_var:
                _elle_ekle(durum["elle"], f"elle: {bolge} '{etiket_ad}' değeri alan kodu içinde, elle güncelleyin")
                continue

            val_bas = sag_bas + (len(sag_ham) - len(sag_ham.lstrip()))
            if tur == "rev":
                m_rt = _REV_TARIH_BOL_RE.match(sag_trim)
                rev_kaynak = m_rt.group("rev") if m_rt else sag_trim
                degisimler.append((val_bas, ic_son, _rev_bicimli_yerlestir(rev_kaynak, yeni_revizyon), etiket_ad))
            elif tur == "tarih":
                degisimler.append((sag_bas, ic_son, "", etiket_ad))
            elif tur == "durum":
                degisimler.append((val_bas, ic_son, "Taslak", etiket_ad))
            elif tur == "onay":
                yeni_onay, belirsiz = _onay_degeri_temizle(sag_trim, imza_mi=imza_mi)
                if belirsiz:
                    _elle_ekle(durum["elle"], f"elle: {bolge} '{etiket_ad}' onay alanı ayırt edilemedi, elle kontrol edin")
                elif yeni_onay == "":
                    degisimler.append((sag_bas, ic_son, "", etiket_ad))
                elif yeni_onay is not None and yeni_onay != sag_trim:
                    degisimler.append((val_bas, ic_son, yeni_onay, etiket_ad))
            continue

        m_rev = _INLINE_REV_RE.match(parca)
        if m_rev:
            eslesti = True
            durum["rev_bulundu"] = True
            rev_bas = ic_bas + m_rev.start("rev")
            yeni_rev = _rev_bicimli_yerlestir(m_rev.group("rev"), yeni_revizyon)
            degisimler.append((rev_bas, ic_son, yeni_rev, "Revizyon No"))

    for bas, son, yeni, etiket_ad in sorted(degisimler, key=lambda x: x[0], reverse=True):
        if not _paragraf_span_degistir(p_el, bas, son, yeni):
            _elle_ekle(durum["elle"], f"elle: {bolge} '{etiket_ad}' değeri alan kodu içinde, elle güncelleyin")
    return eslesti


def _onay_paragraflari_isle(
    tc_el: Any,
    paragraflar: list[Any],
    etiket_ad: str,
    imza_mi: bool,
    durum: dict[str, Any],
    *,
    hepsini_sil: bool = False,
) -> None:
    """Onay hucresindeki hedef paragraflari temizler; belirsizse hicbirine dokunmaz."""
    if not paragraflar:
        return
    plan: list[tuple[Any, str, str, bool]] = []
    degisiklik_var = False
    for p in paragraflar:
        tok, tam = _paragraf_tokenleri(p)
        if any(t.tur == "alan" for t in tok) and not _paragraf_tum_alanlar_sayfa_mi(p):
            _elle_ekle(durum["elle"], f"elle: {etiket_ad} hücresindeki değer alan kodu içinde, elle güncelleyin")
            return
        if not tam.strip():
            plan.append((p, tam, tam, False))
            continue
        satirlar = tam.split("\n")
        yeni_satirlar: list[str] = []
        p_degisti = False
        for satir in satirlar:
            temiz, belirsiz = _onay_degeri_temizle(satir, imza_mi=imza_mi)
            if belirsiz:
                _elle_ekle(durum["elle"], f"elle: {etiket_ad} onay hücresi ayırt edilemedi, elle kontrol edin")
                return
            if temiz != satir:
                p_degisti = True
            if temiz:
                yeni_satirlar.append(temiz)
        yeni_tam = "\n".join(yeni_satirlar)
        if p_degisti:
            degisiklik_var = True
        plan.append((p, tam, yeni_tam, p_degisti))

    if not degisiklik_var:
        return
    kalan_dolu = [p for p, _, yeni_t, _ in plan if yeni_t.strip()]
    for p, _, yeni_t, p_degisti in plan:
        if not p_degisti:
            continue
        if not yeni_t.strip() and (kalan_dolu or hepsini_sil) and len(tc_el.findall(qn("w:p"))) > 1:
            tok, _ = _paragraf_tokenleri(p)
            if not any(t.tur == "alan" for t in tok):
                tc_el.remove(p)
                continue
        if not _paragraf_hucre_degeri_degistir(p, yeni_t):
            _elle_ekle(durum["elle"], f"elle: {etiket_ad} hücresindeki değer alan kodu içinde, elle güncelleyin")
            return
    if not kalan_dolu and not hepsini_sil:
        mevcut = tc_el.findall(qn("w:p"))
        for fazla in mevcut[1:]:
            tok, _ = _paragraf_tokenleri(fazla)
            if not any(t.tur == "alan" for t in tok):
                tc_el.remove(fazla)


def _deger_hucresi_isle(
    tc_el: Any,
    tur: str,
    etiket_ad: str,
    bolge: str,
    imza_mi: bool,
    yeni_revizyon: str,
    durum: dict[str, Any],
) -> None:
    """Hedef deger hucresini turune gore gunceller veya bosaltir."""
    paragraflar = tc_el.findall(qn("w:p"))
    if tur == "onay":
        if _resim_veya_imza_var_mi(tc_el):
            _elle_ekle(durum["elle"], f"elle: {etiket_ad} hücresinde resim imza var, kaldırın")
            return
        _onay_paragraflari_isle(tc_el, paragraflar, etiket_ad, imza_mi, durum)
        return

    if not paragraflar:
        if tur in ("rev", "durum"):
            p0 = OxmlElement("w:p")
            tc_el.append(p0)
            paragraflar = [p0]
        else:
            return

    if tur == "rev":
        p0 = paragraflar[0]
        ham = _paragraf_metni(p0).strip()
        m_rt = _REV_TARIH_BOL_RE.match(ham)
        rev_kaynak = m_rt.group("rev") if m_rt else ham
        hedef = _rev_bicimli_yerlestir(rev_kaynak, yeni_revizyon)
        if not _paragraf_hucre_degeri_degistir(p0, hedef):
            _elle_ekle(durum["elle"], f"elle: {bolge} '{etiket_ad}' değeri alan kodu içinde, elle güncelleyin")
    elif tur == "durum":
        if not _paragraf_hucre_degeri_degistir(paragraflar[0], "Taslak"):
            _elle_ekle(durum["elle"], f"elle: {bolge} '{etiket_ad}' değeri alan kodu içinde, elle güncelleyin")
    elif tur == "tarih":
        for p in paragraflar:
            if not _paragraf_metni(p).strip() and not any(t.tur == "alan" for t in _paragraf_tokenleri(p)[0]):
                continue
            if not _paragraf_hucre_degeri_degistir(p, ""):
                _elle_ekle(durum["elle"], f"elle: {bolge} '{etiket_ad}' değeri alan kodu içinde, elle güncelleyin")
                return
        for fazla in tc_el.findall(qn("w:p"))[1:]:
            if not _paragraf_metni(fazla).strip() and not any(t.tur == "alan" for t in _paragraf_tokenleri(fazla)[0]):
                tc_el.remove(fazla)


def _hucre_ic_deger_isle(
    tc_el: Any,
    bolge: str,
    yeni_revizyon: str,
    durum: dict[str, Any],
    *,
    altbilgi_mi: bool,
    tarih_kabul: bool,
    durum_kabul: bool,
) -> bool:
    """Ayni hucrede etiket ve deger varsa isler; saf etiket hucresiyse False dondurur."""
    paragraflar = tc_el.findall(qn("w:p"))
    dolu = [p for p in paragraflar if _paragraf_metni(p).strip() or any(t.tur == "alan" for t in _paragraf_tokenleri(p)[0])]

    eslesti = False
    for p in paragraflar:
        if _paragraf_inline_isle(
            p, bolge, yeni_revizyon, durum,
            altbilgi_mi=altbilgi_mi, tarih_kabul=tarih_kabul, durum_kabul=durum_kabul,
        ):
            eslesti = True
    if eslesti:
        return True

    if not dolu:
        return False

    ilk_metin = _paragraf_metni(dolu[0])
    tur, etiket_ad, imza_mi = _etiket_turu(ilk_metin, tarih_kabul=tarih_kabul, durum_kabul=durum_kabul)
    if tur is None or tur == "durum_aday":
        return False

    if tur == "onay" and _resim_veya_imza_var_mi(tc_el):
        durum["onay_bulundu"] = True
        _elle_ekle(durum["elle"], f"elle: {etiket_ad} hücresinde resim imza var, kaldırın")
        return True

    if len(dolu) >= 2 and not _herhangi_etiket_mi(_paragraf_metni(dolu[1])):
        if tur == "rev":
            durum["rev_bulundu"] = True
            ham = _paragraf_metni(dolu[1]).strip()
            hedef = _rev_bicimli_yerlestir(ham, yeni_revizyon)
            if not _paragraf_hucre_degeri_degistir(dolu[1], hedef):
                _elle_ekle(durum["elle"], f"elle: {bolge} '{etiket_ad}' değeri alan kodu içinde, elle güncelleyin")
            return True
        if tur == "tarih":
            for p in dolu[1:]:
                if not _paragraf_hucre_degeri_degistir(p, ""):
                    _elle_ekle(durum["elle"], f"elle: {bolge} '{etiket_ad}' değeri alan kodu içinde, elle güncelleyin")
            return True
        if tur == "durum":
            if not _paragraf_hucre_degeri_degistir(dolu[1], "Taslak"):
                _elle_ekle(durum["elle"], f"elle: {bolge} '{etiket_ad}' değeri alan kodu içinde, elle güncelleyin")
            return True
        if tur == "onay":
            durum["onay_bulundu"] = True
            _onay_paragraflari_isle(tc_el, dolu[1:], etiket_ad, imza_mi, durum, hepsini_sil=True)
            return True

    return False


def _deger_uyar_mi(tur: str, tc: Any) -> bool:
    """Komsu hucre bu etiketin degeri olabilir mi; baska sutun basligi deger sayilmaz."""
    metin = _hucre_metni(tc).strip()
    if tur not in ("rev", "tarih") or _bos_yer_tutucu_mu(metin):
        return True
    return bool(re.search(r"\d", metin) or (tur == "rev" and revizyon_arttir(metin)))


def _tablo_isle(
    tbl_el: Any,
    bolge: str,
    yeni_revizyon: str,
    aciklama: str,
    durum: dict[str, Any],
    *,
    altbilgi_mi: bool = False,
    ust_alt_mi: bool = False,
) -> None:
    """Tek bir tabloyu inceler: revizyon tarihcesiyse satir ekler, degilse etiket/deger isler."""
    if not ust_alt_mi:
        sutunlar = _revizyon_tarihcesi_sutunlari(tbl_el)
        if sutunlar is not None:
            rev_col, _, aciklama_col = sutunlar
            satirlar = tbl_el.findall(qn("w:tr"))
            son_tr = satirlar[-1]
            hucre_sayisi = len(son_tr.findall(qn("w:tc")))
            degerler = [""] * hucre_sayisi
            if rev_col < hucre_sayisi:
                degerler[rev_col] = yeni_revizyon
            if aciklama_col < hucre_sayisi:
                degerler[aciklama_col] = aciklama
            _satir_ekle_temiz(son_tr, degerler, son_tr)
            return

    izgara = _tablo_izgarasi(tbl_el)
    if not izgara:
        return

    tablo_onay_var = False
    tablo_meta_var = ust_alt_mi
    gorulen_tarama: set[int] = set()
    for satir in izgara:
        for tc in satir:
            if id(tc) in gorulen_tarama:
                continue
            gorulen_tarama.add(id(tc))
            metin = _hucre_metni(tc)
            anahtar = _etiket_normal(metin.split(":", 1)[0]) if ":" in metin else _etiket_normal(metin)
            if anahtar in _ONAY_ETIKETLER:
                tablo_onay_var = True
            if anahtar in _META_ETIKETLER or _INLINE_REV_RE.match(_normal(metin)):
                tablo_meta_var = True

    tarih_kabul = tablo_onay_var or tablo_meta_var
    durum_kabul = tablo_meta_var
    islenen_etiket: set[int] = set()
    islenen_deger: set[int] = set()

    for r_idx, satir in enumerate(izgara):
        for c_idx, tc in enumerate(satir):
            tc_id = id(tc)
            if tc_id in islenen_etiket or tc_id in islenen_deger:
                continue

            if not ust_alt_mi and _INLINE_REV_RE.match(_normal(_hucre_metni(tc))) and (
                    durum.get("baslik_goruldu") or sum(
                        1 for s in izgara if c_idx < len(s) and _INLINE_REV_RE.match(_normal(_hucre_metni(s[c_idx])))) > 1):
                continue                    # listedeki baska belgenin revizyonu

            if _hucre_ic_deger_isle(
                tc, bolge, yeni_revizyon, durum,
                altbilgi_mi=altbilgi_mi, tarih_kabul=tarih_kabul, durum_kabul=durum_kabul,
            ):
                islenen_etiket.add(tc_id)
                continue

            hucre_metin = _hucre_metni(tc)
            tur, etiket_ad, imza_mi = _etiket_turu(hucre_metin, tarih_kabul=tarih_kabul, durum_kabul=durum_kabul)
            if tur is None:
                continue
            islenen_etiket.add(tc_id)

            r_son = r_idx
            while r_son + 1 < len(izgara) and c_idx < len(izgara[r_son + 1]) and izgara[r_son + 1][c_idx] is tc:
                r_son += 1
            c_son = c_idx
            while c_son + 1 < len(satir) and satir[c_son + 1] is tc:
                c_son += 1

            sag_hedefler: list[tuple[int, Any]] = []
            for rr in range(r_idx, r_son + 1):
                if c_son + 1 < len(izgara[rr]):
                    aday = izgara[rr][c_son + 1]
                    if aday is not tc and not _herhangi_etiket_mi(_hucre_metni(aday)):
                        sag_hedefler.append((rr, aday))

            alt_hedefler: list[tuple[int, Any]] = []
            for rr in range(r_son + 1, len(izgara)):
                if c_idx >= len(izgara[rr]):
                    break
                aday = izgara[rr][c_idx]
                if aday is tc:
                    continue
                if _herhangi_etiket_mi(_hucre_metni(aday)):
                    if tur == "onay" and _etiket_normal(_hucre_metni(aday).split(":", 1)[0]) in _IMZA_ALTI_ETIKETLER:
                        continue            # "Tarih: ..." satiri; altinda ad olabilir
                    break
                alt_hedefler.append((rr, aday))
                if tur != "onay":
                    break

            # Govdede sutun basliginin alti: birden cok satir ya da ilk basliktan sonrasi baska
            # belgelerin listesidir (dis dokuman listesi gibi); o degerler bu belgenin degildir.
            if alt_hedefler and not ust_alt_mi and tur != "onay" and not tablo_onay_var and (
                    durum.get("baslik_goruldu") or len(izgara) - r_son > 2):
                if tur == "rev" and alt_hedefler and not durum.get("baslik_goruldu"):
                    _elle_ekle(durum["elle"], f"elle: kapaktaki '{etiket_ad}' sütunu değiştirilmedi, kontrol edin")
                alt_hedefler = []
            sag_hedefler = [x for x in sag_hedefler if _deger_uyar_mi(tur, x[1])]
            alt_hedefler = [x for x in alt_hedefler if _deger_uyar_mi(tur, x[1])]
            if tur == "rev" and not sag_hedefler and not alt_hedefler:
                continue

            sag_dolu = any(_hucre_metni(h).strip() or _resim_veya_imza_var_mi(h) for _, h in sag_hedefler)
            alt_dolu = any(_hucre_metni(h).strip() or _resim_veya_imza_var_mi(h) for _, h in alt_hedefler)

            if sag_hedefler and (sag_dolu or not alt_dolu):
                if c_idx == 0 and tablo_onay_var and tur in ("onay", "tarih") and len(satir) > 2:
                    ekler: list[tuple[int, Any]] = []
                    cc = c_son + 1
                    while cc < len(satir):
                        aday = satir[cc]
                        if _herhangi_etiket_mi(_hucre_metni(aday)):
                            break
                        if not ekler or ekler[-1][1] is not aday:
                            ekler.append((r_idx, aday))
                        cc += 1
                    if ekler:
                        sag_hedefler = ekler
                hedefler = sag_hedefler
            else:
                hedefler = alt_hedefler

            if tur == "durum_aday":
                if not hedefler or _etiket_normal(_hucre_metni(hedefler[0][1])) not in _DURUM_DEGERLERI:
                    continue
                tur = "durum"

            if tur == "rev":
                durum["rev_bulundu"] = True
            elif tur == "onay":
                durum["onay_bulundu"] = True

            for rr, hedef_tc in hedefler:
                if id(hedef_tc) in islenen_deger:
                    continue
                islenen_deger.add(id(hedef_tc))
                hedef_tur = tur
                hedef_imza = imza_mi
                hedef_etiket = etiket_ad
                if tur == "onay" and rr > r_son and c_idx > 0 and rr < len(izgara) and izgara[rr]:
                    sol_tc = izgara[rr][0]
                    if sol_tc is not hedef_tc:
                        sol_tur, sol_ad, sol_imza = _etiket_turu(
                            _hucre_metni(sol_tc), tarih_kabul=tarih_kabul, durum_kabul=durum_kabul
                        )
                        if sol_tur == "tarih":
                            hedef_tur, hedef_imza, hedef_etiket = "tarih", False, sol_ad
                        elif sol_tur == "onay" and sol_imza:
                            hedef_imza = True
                            hedef_etiket = f"{etiket_ad} / {sol_ad}"
                _deger_hucresi_isle(hedef_tc, hedef_tur, hedef_etiket, bolge, hedef_imza, yeni_revizyon, durum)

    # Ic ice tablolar
    for satir in izgara:
        for tc in satir:
            for alt_tbl in tc.findall(qn("w:tbl")):
                _tablo_isle(
                    alt_tbl, bolge, yeni_revizyon, aciklama, durum,
                    altbilgi_mi=altbilgi_mi, ust_alt_mi=ust_alt_mi,
                )


def _metin_kutularini_tara(kok: Any, bolge: str, durum: dict[str, Any]) -> None:
    """Metin kutulari (w:txbxContent) icindeki etiketleri bulur; degistirmez, elle isi ekler."""
    def _gez(oge: Any) -> None:
        if oge.tag == _MC_FALLBACK:
            return
        if oge.tag == qn("w:txbxContent"):
            for p in oge.iter(qn("w:p")):
                metin = _paragraf_metni(p).strip()
                if not metin:
                    continue
                if _ALT_KOD_REV_TARIH_RE.search(metin):
                    durum["rev_bulundu"] = True
                    _elle_ekle(durum["elle"], f"elle: {bolge} metin kutusunda revizyon/tarih alanı var, elle güncelleyin")
                    continue
                for a, b in _parca_araliklari(metin):
                    parca = metin[a:b].strip()
                    if not parca:
                        continue
                    sol = parca.split(":", 1)[0] if ":" in parca else parca
                    tur, etiket_ad, _ = _etiket_turu(sol, tarih_kabul=True, durum_kabul=True)
                    if tur is None and _INLINE_REV_RE.match(parca):
                        tur, etiket_ad = "rev", "Revizyon No"
                    if tur in ("rev", "tarih", "onay", "durum"):
                        if tur == "rev":
                            durum["rev_bulundu"] = True
                        elif tur == "onay":
                            durum["onay_bulundu"] = True
                        _elle_ekle(
                            durum["elle"],
                            f"elle: {bolge} metin kutusunda '{etiket_ad}' alanı var, elle güncelleyin",
                        )
            return
        for cocuk in oge:
            _gez(cocuk)

    _gez(kok)


def _ust_alt_bolgeler(doc: Any) -> list[tuple[str, Any, bool]]:
    """Tum bolumlerdeki bagli olmayan ust ve alt bilgi koklerini (bolge, el, altbilgi_mi) dondurur."""
    bolgeler: list[tuple[str, Any, bool]] = []
    gorulen: set[int] = set()
    for i, sec in enumerate(doc.sections, start=1):
        ek = f" (bölüm {i})" if len(doc.sections) > 1 else ""
        for ad, parca, alt_mi in (
            ("üst bilgi", sec.header, False),
            ("ilk sayfa üst bilgisi", sec.first_page_header, False),
            ("çift sayfa üst bilgisi", sec.even_page_header, False),
            ("alt bilgi", sec.footer, True),
            ("ilk sayfa alt bilgisi", sec.first_page_footer, True),
            ("çift sayfa alt bilgisi", sec.even_page_footer, True),
        ):
            if parca.is_linked_to_previous:
                continue
            el = parca._element
            if id(el) in gorulen:
                continue
            gorulen.add(id(el))
            bolgeler.append((f"{ad}{ek}", el, alt_mi))
    return bolgeler


def onay_bosalt(doc: Any, yeni_revizyon: str, aciklama: str) -> list[str]:
    """Belgedeki revizyon no, onay/imza ve tarih alanlarini gunceller/bosaltir; elle isleri dondurur."""
    durum: dict[str, Any] = {"rev_bulundu": False, "onay_bulundu": False, "elle": []}
    stiller = _stil_haritasi(doc)

    # 1. Tum bolumlerin ust ve alt bilgileri
    for bolge, kok, alt_mi in _ust_alt_bolgeler(doc):
        _metin_kutularini_tara(kok, bolge, durum)
        for cocuk in kok:
            if cocuk.tag == qn("w:tbl"):
                _tablo_isle(cocuk, bolge, yeni_revizyon, aciklama, durum, altbilgi_mi=alt_mi, ust_alt_mi=True)
            elif cocuk.tag == qn("w:p"):
                if _imza_satiri_var_mi(cocuk):
                    durum["onay_bulundu"] = True
                    _elle_ekle(durum["elle"], f"elle: {bolge} imza satırı hücresinde resim imza var, kaldırın")
                    continue
                _paragraf_inline_isle(
                    cocuk, bolge, yeni_revizyon, durum,
                    altbilgi_mi=alt_mi, tarih_kabul=True, durum_kabul=True,
                )

    # 2. Govde: metin kutulari, tablolar, kapak ve imza paragraflari
    govde = doc.element.body
    _metin_kutularini_tara(govde, "gövde", durum)
    baslik_goruldu = False
    for cocuk in govde:
        if cocuk.tag == qn("w:tbl"):
            _tablo_isle(cocuk, "gövde", yeni_revizyon, aciklama, durum)
        elif cocuk.tag == qn("w:p"):
            if _baslik_mi(cocuk, stiller):
                baslik_goruldu = durum["baslik_goruldu"] = True
                continue
            if _imza_satiri_var_mi(cocuk):
                durum["onay_bulundu"] = True
                _elle_ekle(durum["elle"], "elle: imza satırı hücresinde resim imza var, kaldırın")
                continue
            _paragraf_inline_isle(
                cocuk,
                "kapak" if not baslik_goruldu else "gövde",
                yeni_revizyon,
                durum,
                tarih_kabul=False,
                durum_kabul=not baslik_goruldu,
                govde_paragrafinda=True,
            )

    if not durum["rev_bulundu"]:
        _elle_ekle(durum["elle"], "elle: revizyon no alanı bulunamadı, revizyon numarasını elle güncelleyin")
    if not durum["onay_bulundu"]:
        _elle_ekle(durum["elle"], "elle: onay alanı bulunamadı, eski onay ve imzaları elle kontrol edin")
    return durum["elle"]


def _uygula_cekirdek(
    kaynak: str,
    degisiklikler: list[dict],
    izli: str,
    temiz: str,
    yazar: str = "Doküman revizyonu",
    sonraki_adim: Any = None,
) -> tuple[list[str], list[str]]:
    """Ortak uygulama yolu; sonraki_adim verilirse kayit oncesi iki kopyaya da uygulanir."""
    kaynak_yol = os.fspath(kaynak)
    izli_yol = os.fspath(izli)
    temiz_yol = os.fspath(temiz)

    yol_hatalari = _cikti_yol_hatalari(kaynak_yol, izli_yol, temiz_yol)
    onkontrol_hatalari = onkontrol(kaynak_yol)
    if onkontrol_hatalari:
        return onkontrol_hatalari + yol_hatalari, []

    izli_doc = Document(kaynak_yol)
    izli_birimler = birimler(izli_doc)
    plan, degisiklik_hatalari = _degisiklikleri_coz(izli_doc, izli_birimler, degisiklikler)

    tum_hatalar = yol_hatalari + degisiklik_hatalari
    if tum_hatalar:
        return tum_hatalar, []

    temiz_doc = Document(kaynak_yol)
    temiz_birimler = birimler(temiz_doc)
    tarih = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    _plani_uygula(izli_doc, izli_birimler, plan, izli_mi=True, yazar=yazar, tarih=tarih)
    _plani_uygula(temiz_doc, temiz_birimler, plan, izli_mi=False, yazar=yazar, tarih=tarih)

    elle: list[str] = []
    if sonraki_adim is not None:
        for is_metni in sonraki_adim(izli_doc) + sonraki_adim(temiz_doc):
            _elle_ekle(elle, is_metni)

    kayit_hatalari = _atomik_kaydet(izli_doc, temiz_doc, izli_yol, temiz_yol)
    return kayit_hatalari, ([] if kayit_hatalari else elle)


def uygula(
    kaynak: str,
    degisiklikler: list[dict],
    izli: str,
    temiz: str,
    yazar: str = "Doküman revizyonu",
) -> list[str]:
    """Degisiklik listesini kaynak belgeye uygular, izli ve temiz kopyalari yazar."""
    hatalar, _ = _uygula_cekirdek(kaynak, degisiklikler, izli, temiz, yazar=yazar)
    return hatalar


def revize_et(
    kaynak: str,
    degisiklikler: list[dict],
    izli: str,
    temiz: str,
    yeni_revizyon: str,
    aciklama: str,
    yazar: str = "Doküman revizyonu",
) -> tuple[list[str], list[str]]:
    """Degisiklikleri uygular, iki kopyada da onay alanlarini bosaltir ve kaydeder."""
    if not isinstance(yeni_revizyon, str) or not yeni_revizyon.strip():
        return ["Yeni revizyon numarası boş olamaz."], []
    return _uygula_cekirdek(
        kaynak,
        degisiklikler,
        izli,
        temiz,
        yazar=yazar,
        sonraki_adim=lambda doc: onay_bosalt(doc, yeni_revizyon, aciklama),
    )
