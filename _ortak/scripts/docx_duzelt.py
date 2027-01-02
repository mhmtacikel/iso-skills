#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
docx_duzelt.py — Mevcut Word (.docx) belgelerinde paragraf ve tablo satiri
duzeyinde yerinden duzeltme motoru.

Ayni degisiklik listesinden iki kopya uretir:
- izli kopya: Word'de izlenen degisiklik (w:del / w:ins) isaretleriyle
- temiz kopya: izleme isareti olmadan, kabul edilmis son metinle

Kullanim (Python API):
    from docx_duzelt import Birim, birimler, onkontrol, uygula
"""
from __future__ import annotations

import copy
import datetime
import os
import re
import tempfile
import zipfile
import zlib
from typing import Any, Literal, NamedTuple

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from lxml import etree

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


def uygula(
    kaynak: str,
    degisiklikler: list[dict],
    izli: str,
    temiz: str,
    yazar: str = "Doküman revizyonu",
) -> list[str]:
    """Degisiklik listesini kaynak belgeye uygular, izli ve temiz kopyalari yazar."""
    kaynak_yol = os.fspath(kaynak)
    izli_yol = os.fspath(izli)
    temiz_yol = os.fspath(temiz)

    yol_hatalari = _cikti_yol_hatalari(kaynak_yol, izli_yol, temiz_yol)
    onkontrol_hatalari = onkontrol(kaynak_yol)
    if onkontrol_hatalari:
        return onkontrol_hatalari + yol_hatalari

    izli_doc = Document(kaynak_yol)
    izli_birimler = birimler(izli_doc)
    plan, degisiklik_hatalari = _degisiklikleri_coz(izli_doc, izli_birimler, degisiklikler)

    tum_hatalar = yol_hatalari + degisiklik_hatalari
    if tum_hatalar:
        return tum_hatalar

    temiz_doc = Document(kaynak_yol)
    temiz_birimler = birimler(temiz_doc)
    tarih = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    _plani_uygula(izli_doc, izli_birimler, plan, izli_mi=True, yazar=yazar, tarih=tarih)
    _plani_uygula(temiz_doc, temiz_birimler, plan, izli_mi=False, yazar=yazar, tarih=tarih)

    return _atomik_kaydet(izli_doc, temiz_doc, izli_yol, temiz_yol)
