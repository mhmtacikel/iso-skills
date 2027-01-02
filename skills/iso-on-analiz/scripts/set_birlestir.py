#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Korunan, yerinde düzeltilen ve üretilen belgeleri tek sette birleştirir, kod geçişini uygular."""
from __future__ import annotations

import datetime
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any, Iterable
from urllib.parse import quote, unquote
from zipfile import BadZipFile

from docx import Document
from docx.opc.exceptions import PackageNotFoundError
from docx.oxml.ns import qn
from lxml import etree
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.formula import ArrayFormula

_BU_KLASOR = os.path.dirname(os.path.abspath(__file__))
if _BU_KLASOR not in sys.path:
    sys.path.insert(0, _BU_KLASOR)

import docx_duzelt  # noqa: E402
import envanter  # noqa: E402
import form_doldur  # noqa: E402
import gap_analizi  # noqa: E402
import hafiza  # noqa: E402
import hukum_izi  # noqa: E402
import on_bilgi  # noqa: E402
import ortak_formlar  # noqa: E402
import revizyon  # noqa: E402
import ys_kimlik  # noqa: E402
from ys_xlsx import YSKayit, sayfa_adi  # noqa: E402

_DENETIM_KLASORU = "07_Denetim_Hazirlik"
_KOD_GECIS_DOSYASI = "Kod Geçiş Tablosu.xlsx"
_GOZDEN_GECIR_DOSYASI = "Gözden Geçirilecekler.xlsx"
_ANA_LISTE_KODU = "YS-FR-05"

_RESIM_UZANTILAR = frozenset({
    ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tif", ".tiff", ".webp", ".svg",
})
_PDF_UZANTILAR = frozenset({".pdf"})
_ATLANACAK_KLASORLER = frozenset({".git", "__pycache__"})

_GENEL_KOD_TUR = r"(?:PL|PO|EK|PR|PN|TL|TA|FR|LS|SK|SN|GT|ŞT|ST|TN)"
_GENEL_KOD_PARCA = (
    rf"(?:{hafiza.DOKUMAN_KOD_PARCA}"
    rf"|(?:\d{{2,4}}-){{1,3}}{_GENEL_KOD_TUR}-\d{{2,3}}(?:-\d{{2}})?"
    rf"|(?:[A-ZÇĞİÖŞÜ]{{2,5}}[.-])?{_GENEL_KOD_TUR}[.-]\d{{2,3}}(?:[.-]\d{{2}})?)"
)
_GENEL_KOD_RE = re.compile(rf"(?<!-)(?<![^\W_])({_GENEL_KOD_PARCA})(?![^\W_]|-[^\W_])")
_DOSYA_BAS_KOD_RE = re.compile(rf"^({_GENEL_KOD_PARCA})(?![^\W_]|-[^\W_])")

_BOLUM_ATIF_1_RE = re.compile(
    rf"(?<!-)(?<![^\W_])(?P<kod>{_GENEL_KOD_PARCA})(?![^\W_]|-[^\W_])"
    r"(?:['’][A-Za-zÇĞİÖŞÜçğıöşü]+)?"
    r"(?:\s*\([^()\n]{1,60}\))?"
    r"(?:\s*[,(]?\s*)"
    r"(?i:madde(?:si|sinde|sine|ye)?|md\.?|mad\.?|m\.|bölüm(?:ü|ünde|üne)?|kısım|başlık|§)"
    r"\s*\d+(?:\.\d+)*"
)
_BOLUM_ATIF_2_RE = re.compile(
    rf"(?<!-)(?<![^\W_])(?P<kod>{_GENEL_KOD_PARCA})(?![^\W_]|-[^\W_])"
    r"(?:['’][A-Za-zÇĞİÖŞÜçğıöşü]+)?"
    r"(?:\s*\([^()\n]{1,60}\))?"
    r"\s+\d+(?:\.\d+)+\s*(?i:no\.?lu\s+)?"
    r"(?i:madde(?:si|sinde|sine)?|bölüm(?:ü|ünde|üne)?|kısmı|başlığı)"
)

_FORMUL_REF_RE = re.compile(
    r"'((?:''|[^'])+)'!"
    r"|\[([^\]]+)\]"
    r"|(?<![A-Za-zÇĞİÖŞÜçğıöşü0-9_.'#\]])([A-Za-zÇĞİÖŞÜçğıöşü_][A-Za-zÇĞİÖŞÜçğıöşü0-9_.]*)!"
)

_ANA_LISTE_BASLIKLARI = {
    **ortak_formlar._ANA_LISTE_BASLIKLARI,
    "Kod": "kod",
    "Doküman Başlığı": "ad",
    "Yayın Tarihi": "tarih",
    "Revizyon Tarihi": "tarih",
    "Yürürlük Tarihi": "tarih",
    "Yayın / Revizyon Tarihi": "tarih",
}
_TUR_ADLARI = {
    **ortak_formlar._TUR,
    "PO": "Politika",
    "TA": "Talimat",
    "SK": "Süreç Kartı",
    "SN": "Sunum",
}


# ------------------------------------------------------------------ yardımcılar


def _metin(deger: Any) -> str:
    return revizyon._metin(deger)


def _kod_norm(deger: Any) -> str:
    return revizyon._kod_karsilastirma(deger)


def _ekle_tekil(liste: list[str], metin: str) -> None:
    if metin and metin not in liste:
        liste.append(metin)


def _kisi_sizdirma(metin: str) -> str:
    """Çalışma/rapor metinlerinden olası kişi adlarını çıkarır."""
    if not metin or not revizyon._kisi_adi_var(metin):
        return metin
    temiz = on_bilgi._temizle(metin).replace(on_bilgi._KISI_YERINE, "[kişi]")
    return revizyon._AD_SOYAD_RE.sub(
        lambda m: m.group(0) if on_bilgi._korunur(m.group(0).split()[-1]) else "[kişi]",
        temiz,
    )


def _temiz_esleme(esleme: dict[str, str] | None) -> dict[str, str]:
    if not esleme:
        return {}
    return {
        k: v
        for k, v in esleme.items()
        if isinstance(k, str) and isinstance(v, str) and k and v and k != v
    }


def _kod_deseni(kodlar: Iterable[str]) -> re.Pattern[str] | None:
    sirali = sorted({k for k in kodlar if isinstance(k, str) and k}, key=lambda x: (-len(x), x))
    if not sirali:
        return None
    alt = "|".join(re.escape(k) for k in sirali)
    return re.compile(rf"(?<!-)(?<![^\W_])({alt})(?![^\W_]|-[^\W_])")


def kod_degistir(metin: str, esleme: dict[str, str]) -> str:
    """Tam kod eşleşmesiyle tüm eşlemeyi tek geçişte uygular; zincirleme olmaz."""
    if not isinstance(metin, str) or not metin:
        return metin
    temiz = _temiz_esleme(esleme)
    desen = _kod_deseni(temiz)
    if desen is None:
        return metin
    return desen.sub(lambda m: temiz[m.group(1)], metin)


def _dosya_kodu(dosya_adi: str) -> str:
    kok_ad = Path(dosya_adi).stem
    m = _DOSYA_BAS_KOD_RE.match(kok_ad)
    return m.group(1) if m else ""


def _dosya_adi_degistir(dosya_adi: str, esleme: dict[str, str]) -> str:
    yol = Path(dosya_adi)
    return kod_degistir(yol.stem, esleme) + yol.suffix


def _url_parcasi_degistir(parca: str, esleme: dict[str, str]) -> str:
    if not parca:
        return parca
    if "%" in parca:
        cozulmus = unquote(parca)
        degisen = kod_degistir(cozulmus, esleme)
        if degisen == cozulmus:
            return parca
        return quote(degisen, safe="/:@!$&'()*+,;=-._~\\")
    return kod_degistir(parca, esleme)


def _kopru_hedefi_degistir(hedef: str, esleme: dict[str, str]) -> str:
    if not hedef or not esleme or re.match(r"(?i)^mailto:", hedef):
        return hedef
    yol, ayir, parca = hedef.partition("#")
    yeni_yol = _url_parcasi_degistir(yol, esleme)
    yeni_parca = _url_parcasi_degistir(parca, esleme) if ayir else ""
    return f"{yeni_yol}#{yeni_parca}" if ayir else yeni_yol


def _hyperlink_instr_degistir(instr: str, esleme: dict[str, str]) -> str:
    if '"' in instr:
        return re.sub(
            r'"([^"]*)"',
            lambda m: f'"{_kopru_hedefi_degistir(m.group(1), esleme)}"',
            instr,
        )
    return re.sub(
        r"^(\s*HYPERLINK\s+)(\S+)",
        lambda m: f"{m.group(1)}{_kopru_hedefi_degistir(m.group(2), esleme)}",
        instr,
        flags=re.IGNORECASE,
    )


# ------------------------------------------------------------------ DOCX kod geçişi


def _token_span_degistir(
    toks: list[list[Any]],
    bas: int,
    son: int,
    yeni: str,
) -> bool:
    """Bölünmüş run token listesinde [bas, son) aralığını ilk run biçimiyle değiştirir."""
    cakisan = [t for t in toks if t[1] > bas and t[0] < son]
    if not cakisan:
        return False
    yerlestirildi = False
    bosalan: list[Any] = []
    for tok in cakisan:
        t_bas, t_son, tur, oge, metin = tok
        kes_bas = max(bas, t_bas) - t_bas
        kes_son = min(son, t_son) - t_bas
        if tur == "t":
            on = metin[:kes_bas]
            sonra = metin[kes_son:]
            yeni_t = f"{on}{yeni}{sonra}" if not yerlestirildi else f"{on}{sonra}"
            yerlestirildi = True
            docx_duzelt._t_metin_yaz(oge, yeni_t)
            tok[1] = t_bas + len(yeni_t)
            tok[4] = yeni_t
            if yeni_t == "" and tok is not cakisan[0]:
                ust = oge.getparent()
                if ust is not None:
                    ust.remove(oge)
                    if ust.tag == qn("w:r"):
                        bosalan.append(ust)
        elif tur == "ozel":
            ust = oge.getparent()
            if ust is not None:
                if not yerlestirildi and yeni:
                    t_el = docx_duzelt.OxmlElement("w:t")
                    docx_duzelt._t_metin_yaz(t_el, yeni)
                    ust.replace(oge, t_el)
                    tok[1] = t_bas + len(yeni)
                    tok[2] = "t"
                    tok[3] = t_el
                    tok[4] = yeni
                    yerlestirildi = True
                else:
                    ust.remove(oge)
                    tok[1] = t_bas
                    tok[4] = ""
                    if ust.tag == qn("w:r"):
                        bosalan.append(ust)
    for r_el in bosalan:
        if r_el.getparent() is not None and all(c.tag == qn("w:rPr") for c in r_el):
            r_el.getparent().remove(r_el)
    return yerlestirildi


def _kapsayici_span_degistir(
    kapsayici: Any,
    esleme: dict[str, str],
    desen: re.Pattern[str],
) -> bool:
    """Doğrudan w:r çocuklarında (bölünmüş run dâhil) tam kodları değiştirir."""
    _, tam = docx_duzelt._paragraf_tokenleri(kapsayici)
    eslesmeler = list(desen.finditer(tam))
    if not eslesmeler:
        return False
    degisti = False
    for m in reversed(eslesmeler):
        if docx_duzelt._paragraf_span_degistir(kapsayici, m.start(), m.end(), esleme[m.group(1)]):
            degisti = True
    return degisti


def _karmasik_alan_isle(
    p_el: Any,
    esleme: dict[str, str],
    desen: re.Pattern[str],
    elle: list[str],
    dosya_adi: str,
) -> bool:
    """Karmaşık alanlardaki (w:fldChar) HYPERLINK hedefini ve görünen metnini günceller."""
    degisti = False
    yigin: list[dict[str, Any]] = []
    for cocuk in list(p_el):
        if cocuk.tag != qn("w:r"):
            continue
        for alt in list(cocuk):
            t = alt.tag
            if t == qn("w:fldChar"):
                ft = (alt.get(qn("w:fldCharType")) or "").lower()
                if ft == "begin":
                    yigin.append({"faz": "instr", "instr": [], "sonuc": [], "pos": 0})
                elif ft == "separate" and yigin:
                    yigin[-1]["faz"] = "sonuc"
                elif ft == "end" and yigin:
                    cerceve = yigin.pop()
                    tam_instr = "".join(el.text or "" for el in cerceve["instr"])
                    if re.match(r"^\s*HYPERLINK\b", tam_instr, re.IGNORECASE):
                        yeni_instr = _hyperlink_instr_degistir(tam_instr, esleme)
                        if yeni_instr != tam_instr and cerceve["instr"]:
                            docx_duzelt._t_metin_yaz(cerceve["instr"][0], yeni_instr)
                            for ek in cerceve["instr"][1:]:
                                ek.text = ""
                            degisti = True
                        toks = cerceve["sonuc"]
                        if toks:
                            tam_sonuc = "".join(x[4] for x in toks)
                            for m in reversed(list(desen.finditer(tam_sonuc))):
                                if _token_span_degistir(toks, m.start(), m.end(), esleme[m.group(1)]):
                                    degisti = True
                    elif desen.search(tam_instr):
                        _ekle_tekil(elle, f"{dosya_adi}: alan kodu içinde eski kod var, elle kontrol edin")
            elif t == qn("w:instrText") and yigin and yigin[-1]["faz"] == "instr":
                yigin[-1]["instr"].append(alt)
            elif yigin and yigin[-1]["faz"] == "sonuc":
                cerceve = yigin[-1]
                pos = cerceve["pos"]
                if t == qn("w:t"):
                    m_txt = alt.text or ""
                    cerceve["sonuc"].append([pos, pos + len(m_txt), "t", alt, m_txt])
                    cerceve["pos"] = pos + len(m_txt)
                elif t == qn("w:noBreakHyphen"):
                    cerceve["sonuc"].append([pos, pos + 1, "ozel", alt, "-"])
                    cerceve["pos"] = pos + 1
                elif t == qn("w:softHyphen"):
                    cerceve["sonuc"].append([pos, pos + 1, "ozel", alt, "\u00ad"])
                    cerceve["pos"] = pos + 1
                elif t in (qn("w:tab"), qn("w:ptab")):
                    cerceve["sonuc"].append([pos, pos + 1, "ozel", alt, "\t"])
                    cerceve["pos"] = pos + 1
                elif t in (qn("w:br"), qn("w:cr")):
                    cerceve["sonuc"].append([pos, pos + 1, "ozel", alt, "\n"])
                    cerceve["pos"] = pos + 1
    return degisti


def _txbx_bul(oge: Any) -> list[Any]:
    """İç içe metin kutularını çift gezmeden en üst w:txbxContent düğümlerini toplar."""
    sonuc: list[Any] = []
    for cocuk in oge:
        if cocuk.tag == qn("w:txbxContent"):
            sonuc.append(cocuk)
        else:
            sonuc.extend(_txbx_bul(cocuk))
    return sonuc


def _paragraf_kod_degistir(
    p_el: Any,
    esleme: dict[str, str],
    desen: re.Pattern[str],
    elle: list[str],
    dosya_adi: str,
) -> bool:
    degisti = False
    if p_el.find(f".//{qn('w:fldChar')}") is not None:
        if _karmasik_alan_isle(p_el, esleme, desen, elle, dosya_adi):
            degisti = True
    if _kapsayici_span_degistir(p_el, esleme, desen):
        degisti = True

    for cocuk in list(p_el):
        etiket = cocuk.tag
        if etiket == qn("w:hyperlink"):
            if _kapsayici_span_degistir(cocuk, esleme, desen):
                degisti = True
        elif etiket == qn("w:fldSimple"):
            instr = cocuk.get(qn("w:instr")) or ""
            if re.match(r"^\s*HYPERLINK\b", instr, re.IGNORECASE):
                yeni_instr = _hyperlink_instr_degistir(instr, esleme)
                if yeni_instr != instr:
                    cocuk.set(qn("w:instr"), yeni_instr)
                    degisti = True
            elif desen.search(instr):
                _ekle_tekil(elle, f"{dosya_adi}: alan kodu içinde eski kod var, elle kontrol edin")
            if _kapsayici_span_degistir(cocuk, esleme, desen):
                degisti = True
        elif etiket == qn("w:sdt"):
            icerik = cocuk.find(qn("w:sdtContent"))
            if icerik is not None and _paragraf_kod_degistir(icerik, esleme, desen, elle, dosya_adi):
                degisti = True
            continue
        for txbx in _txbx_bul(cocuk):
            if _xml_agaci_kod_degistir(txbx, esleme, desen, elle, dosya_adi):
                degisti = True
    return degisti


def _xml_agaci_kod_degistir(
    kok: Any,
    esleme: dict[str, str],
    desen: re.Pattern[str],
    elle: list[str],
    dosya_adi: str,
) -> bool:
    """XML ağacında kodları değiştirir; revizyon tarihçesi tablolarına dokunmaz."""
    degisti = False
    for cocuk in kok:
        etiket = cocuk.tag
        if etiket == qn("w:tbl"):
            if docx_duzelt._revizyon_tarihcesi_sutunlari(cocuk) is not None:
                continue
            if _xml_agaci_kod_degistir(cocuk, esleme, desen, elle, dosya_adi):
                degisti = True
        elif etiket == qn("w:p"):
            if _paragraf_kod_degistir(cocuk, esleme, desen, elle, dosya_adi):
                degisti = True
        else:
            if _xml_agaci_kod_degistir(cocuk, esleme, desen, elle, dosya_adi):
                degisti = True
    return degisti


def _docx_resim_var_mi(kok: Any) -> bool:
    """Kuruluş logosu dışındaki gömülü resim veya çizim nesnelerini tespit eder."""
    for el in kok.iter():
        if not isinstance(el.tag, str):
            continue
        yerel = el.tag.rsplit("}", 1)[-1]
        if yerel == "drawing":
            if el.find(f".//{qn('w:txbxContent')}") is not None:
                continue
            docpr = next((x for x in el.iter() if isinstance(x.tag, str) and x.tag.rsplit("}", 1)[-1] == "docPr"), None)
            if docpr is not None and (docpr.get("descr") or "").strip().casefold() == "kuruluş logosu":
                continue
            if any(isinstance(x.tag, str) and x.tag.rsplit("}", 1)[-1] in ("blip", "relIds") for x in el.iter()):
                return True
        elif yerel in ("imagedata", "object"):
            return True
    return False


def _docx_parca_kokleri(doc: Any) -> list[tuple[Any, Any, bool]]:
    """(part, kok_el, xml_part_mi) listesi: gövde, üst/alt bilgi, dipnot, sonnot."""
    sonuc: list[tuple[Any, Any, bool]] = []
    for parca in doc.part.package.iter_parts():
        ad = str(parca.partname).lstrip("/").lower()
        ct = (parca.content_type or "").lower()
        hedef_mi = (
            ad == "word/document.xml"
            or docx_duzelt._parca_bolgesi(ad) is not None
            or any(k in ct for k in ("header", "footer", "footnote", "endnote"))
        )
        if not hedef_mi:
            continue
        if hasattr(parca, "_element") and parca._element is not None:
            sonuc.append((parca, parca._element, True))
        elif parca.blob:
            kok = etree.fromstring(parca.blob, parser=docx_duzelt._XML_AYRISTIRICI)
            sonuc.append((parca, kok, False))
    return sonuc


def _docx_kod_degistir(kaynak: Path, hedef: Path, esleme: dict[str, str]) -> list[str]:
    desen = _kod_deseni(esleme)
    if desen is None:
        hedef.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(kaynak, hedef)
        return []

    doc = Document(str(kaynak))
    elle: list[str] = []
    resim_var = False

    for parca, kok, xml_part_mi in _docx_parca_kokleri(doc):
        degisti = _xml_agaci_kod_degistir(kok, esleme, desen, elle, hedef.name)
        if not xml_part_mi and degisti:
            parca._blob = etree.tostring(kok, xml_declaration=True, encoding="UTF-8", standalone=True)
        if _docx_resim_var_mi(kok):
            resim_var = True

    for parca in doc.part.package.iter_parts():
        for rel in parca.rels.values():
            if rel.is_external and rel.reltype.endswith("/hyperlink"):
                eski_hedef = rel._target
                yeni_hedef = _kopru_hedefi_degistir(eski_hedef, esleme)
                if yeni_hedef != eski_hedef:
                    rel._target = yeni_hedef

    cp = doc.core_properties
    for alan in ("title", "subject", "keywords", "comments"):
        deger = getattr(cp, alan, None)
        if isinstance(deger, str) and deger:
            yeni = kod_degistir(deger, esleme)
            if yeni != deger:
                setattr(cp, alan, yeni)

    if resim_var:
        _ekle_tekil(elle, f"{hedef.name}: belgede resim var; resim içindeki eski kodlar otomatik değişmez, elle kontrol edin")

    hedef.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(hedef))
    return elle


# ------------------------------------------------------------------ XLSX kod geçişi


def _excel_sayfa_ref(ad: str) -> str:
    if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.]*", ad) and not re.fullmatch(r"[A-Za-z]{1,3}\d+", ad):
        return f"{ad}!"
    return "'" + ad.replace("'", "''") + "'!"


def _sayfa_adlarini_guncelle(
    wb: Any,
    esleme: dict[str, str],
    elle: list[str],
    dosya_adi: str,
) -> dict[str, str]:
    """Değişen sayfa adlarını 31 karakter sınırına uygun yeniler; {eski_casefold: yeni} döner."""
    plan: list[tuple[Any, str, str]] = []
    ayrilan: set[str] = set()
    for ws in wb.worksheets:
        if kod_degistir(ws.title, esleme) == ws.title:
            ayrilan.add(ws.title.casefold())

    for ws in wb.worksheets:
        eski = ws.title
        degisen = kod_degistir(eski, esleme)
        if degisen == eski:
            continue
        temiz = sayfa_adi(degisen).strip("'")
        kisaltildi = len(degisen) > 31 or temiz != degisen
        aday = temiz or "Sayfa"
        n = 2
        while aday.casefold() in ayrilan:
            ek = f" {n}"
            aday = f"{(temiz or 'Sayfa')[: 31 - len(ek)].rstrip()}{ek}"
            kisaltildi = True
            n += 1
        ayrilan.add(aday.casefold())
        plan.append((ws, eski, aday))
        if kisaltildi:
            _ekle_tekil(
                elle,
                f"{dosya_adi}: '{eski}' sayfa adı 31 karakter sınırına göre '{aday}' olarak kısaltıldı, kontrol edin",
            )

    if not plan:
        return {}
    # İki aşamalı yeniden adlandırma: A->B ve B->C aynı anda çakışmasın
    for i, (ws, _, _) in enumerate(plan):
        ws.title = f"__gecici_{i}__"
    for ws, _, yeni in plan:
        ws.title = yeni
    return {eski.casefold(): yeni for _, eski, yeni in plan}


def _formul_ref_degistir(
    metin: str,
    esleme: dict[str, str],
    sayfa_esleme_ci: dict[str, str],
) -> str:
    def _yerine(m: re.Match[str]) -> str:
        if m.group(1) is not None:
            ic = m.group(1).replace("''", "'")
            if "[" in ic and "]" in ic:
                yeni_ic = re.sub(
                    r"\[([^\]]+)\]",
                    lambda xm: f"[{kod_degistir(xm.group(1), esleme)}]",
                    ic,
                )
                return "'" + yeni_ic.replace("'", "''") + "'!"
            if ":" in ic:
                parcalar = ic.split(":")
                yeni_p = [sayfa_esleme_ci.get(p.casefold(), p) for p in parcalar]
                if yeni_p != parcalar:
                    return "'" + ":".join(yeni_p).replace("'", "''") + "'!"
                return m.group(0)
            yeni_ad = sayfa_esleme_ci.get(ic.casefold())
            return _excel_sayfa_ref(yeni_ad) if yeni_ad is not None else m.group(0)
        if m.group(2) is not None:
            return f"[{kod_degistir(m.group(2), esleme)}]"
        yeni_ad = sayfa_esleme_ci.get(m.group(3).casefold())
        return _excel_sayfa_ref(yeni_ad) if yeni_ad is not None else m.group(0)

    return _FORMUL_REF_RE.sub(_yerine, metin)


def _xlsx_formul_degistir(
    formul: str,
    esleme: dict[str, str],
    sayfa_esleme_ci: dict[str, str],
) -> str:
    parcalar = re.split(r'("(?:[^"]|"")*")', formul)
    sonuc: list[str] = []
    for i, parca in enumerate(parcalar):
        if i % 2 == 1:
            icerik = parca[1:-1]
            baglanti = re.search(r"(?i)://|^#|\.(?:docx|xlsx|xlsm|pptx|pdf)\b", icerik)
            sonuc.append('"' + (_kopru_hedefi_degistir if baglanti else kod_degistir)(icerik, esleme) + '"')
        else:
            sonuc.append(_formul_ref_degistir(parca, esleme, sayfa_esleme_ci))
    return "".join(sonuc)


def _xlsx_resim_var_mi(wb: Any) -> bool:
    for ws in wb.worksheets:
        resimler = getattr(ws, "_images", None) or []
        if not resimler:
            continue
        if ws.title.casefold() == "bilgi" and len(resimler) == 1:
            continue
        return True
    return False


def _xlsx_ac(yol: Path) -> Any:
    """Makrolu dosyanin makrolari kaybolmasin."""
    return load_workbook(str(yol), keep_vba=yol.suffix.lower() == ".xlsm")


def _pptx_kod_degistir(kaynak: Path, hedef: Path, esleme: dict[str, str]) -> list[str]:
    from pptx import Presentation
    from pptx.exc import PackageNotFoundError as SunumAcilmadi

    def _sekiller(kap: Any) -> Iterable[Any]:
        for s in kap:
            if hasattr(s, "shapes"):
                yield from _sekiller(s.shapes)
            else:
                yield s

    def _cerceveler(slayt: Any) -> Iterable[Any]:
        for s in _sekiller(slayt.shapes):
            if s.has_text_frame:
                yield s.text_frame
            if getattr(s, "has_table", False) and s.has_table:
                yield from (h.text_frame for satir in s.table.rows for h in satir.cells)
        if slayt.has_notes_slide and slayt.notes_slide.notes_text_frame is not None:
            yield slayt.notes_slide.notes_text_frame

    try:
        sunum = Presentation(str(kaynak))
    except SunumAcilmadi as exc:
        raise BadZipFile(str(exc)) from exc
    resim = False
    for slayt in sunum.slides:
        resim = resim or any(s.shape_type == 13 for s in _sekiller(slayt.shapes))
        for cerceve in _cerceveler(slayt):
            for p in cerceve.paragraphs:
                for r in p.runs:
                    if kod_degistir(r.text, esleme) != r.text:
                        r.text = kod_degistir(r.text, esleme)
                    if r.hyperlink.address:
                        yeni = _kopru_hedefi_degistir(r.hyperlink.address, esleme)
                        if yeni != r.hyperlink.address:
                            r.hyperlink.address = yeni
                tam = "".join(r.text for r in p.runs)
                if kod_degistir(tam, esleme) != tam:        # kod birden cok parcaya bolunmus
                    p.runs[0].text = kod_degistir(tam, esleme)
                    for r in p.runs[1:]:
                        r.text = ""
    hedef.parent.mkdir(parents=True, exist_ok=True)
    sunum.save(str(hedef))
    return [f"{hedef.name}: sunumdaki resim ve şekillerde kalan eski kodları elle kontrol edin"] if resim else []


def _xlsx_kod_degistir(kaynak: Path, hedef: Path, esleme: dict[str, str]) -> list[str]:
    if not esleme:
        hedef.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(kaynak, hedef)
        return []

    wb = _xlsx_ac(kaynak)
    elle: list[str] = []
    try:
        sayfa_esleme_ci = _sayfa_adlarini_guncelle(wb, esleme, elle, hedef.name)

        for alan in ("title", "subject", "keywords"):
            deger = getattr(wb.properties, alan, None)
            if isinstance(deger, str) and deger:
                yeni = kod_degistir(deger, esleme)
                if yeni != deger:
                    setattr(wb.properties, alan, yeni)

        for ws in wb.worksheets:
            for satir in ws.iter_rows():
                for hucre in satir:
                    deger = hucre.value
                    if isinstance(deger, str):
                        if deger.startswith("="):
                            yeni = _xlsx_formul_degistir(deger, esleme, sayfa_esleme_ci)
                            if yeni != deger:
                                hucre.value = yeni
                        else:
                            yeni = kod_degistir(deger, esleme)
                            if yeni != deger:
                                hucre.value = yeni
                    elif isinstance(deger, ArrayFormula) and isinstance(deger.text, str):
                        yeni = _xlsx_formul_degistir(deger.text, esleme, sayfa_esleme_ci)
                        if yeni != deger.text:
                            deger.text = yeni

                    hl = hucre.hyperlink
                    if hl is not None:
                        if hl.target:
                            if hl.target.startswith("#"):
                                yeni_t = "#" + _formul_ref_degistir(hl.target[1:], esleme, sayfa_esleme_ci)
                            else:
                                yeni_t = _kopru_hedefi_degistir(hl.target, esleme)
                            if yeni_t != hl.target:
                                hl.target = yeni_t
                        if hl.location:
                            yeni_l = _formul_ref_degistir(hl.location, esleme, sayfa_esleme_ci)
                            if yeni_l != hl.location:
                                hl.location = yeni_l
                        if hl.display:
                            hl.display = kod_degistir(hl.display, esleme)
                        if hl.tooltip:
                            hl.tooltip = kod_degistir(hl.tooltip, esleme)

                    if hucre.comment and hucre.comment.text:
                        yeni_c = kod_degistir(hucre.comment.text, esleme)
                        if yeni_c != hucre.comment.text:
                            hucre.comment.text = yeni_c

            for bolum in (
                ws.oddHeader, ws.oddFooter, ws.evenHeader,
                ws.evenFooter, ws.firstHeader, ws.firstFooter,
            ):
                if bolum is None:
                    continue
                for yan in (bolum.left, bolum.center, bolum.right):
                    if yan is not None and yan.text:
                        yeni = kod_degistir(yan.text, esleme)
                        if yeni != yan.text:
                            yan.text = yeni

            if sayfa_esleme_ci:
                for dv in ws.data_validations.dataValidation:
                    for attr in ("formula1", "formula2"):
                        val = getattr(dv, attr, None)
                        if isinstance(val, str) and val:
                            yeni_v = _xlsx_formul_degistir(val, esleme, sayfa_esleme_ci)
                            if yeni_v != val:
                                setattr(dv, attr, yeni_v)
                for cf in ws.conditional_formatting:
                    for kural in cf.rules:
                        if getattr(kural, "formula", None):
                            kural.formula = [
                                _xlsx_formul_degistir(f, esleme, sayfa_esleme_ci) if isinstance(f, str) else f
                                for f in kural.formula
                            ]

        if sayfa_esleme_ci:
            for dn in wb.defined_names.values():
                if isinstance(dn.attr_text, str) and dn.attr_text:
                    yeni_dn = _xlsx_formul_degistir(dn.attr_text, esleme, sayfa_esleme_ci)
                    if yeni_dn != dn.attr_text:
                        dn.attr_text = yeni_dn

        if _xlsx_resim_var_mi(wb):
            _ekle_tekil(elle, f"{hedef.name}: dosyada resim var; resim içindeki eski kodlar otomatik değişmez, elle kontrol edin")

        hedef.parent.mkdir(parents=True, exist_ok=True)
        wb.save(str(hedef))
    finally:
        wb.close()
    return elle


def belge_kodlarini_degistir(
    kaynak: Path | str,
    hedef: Path | str,
    esleme: dict[str, str],
) -> list[str]:
    """Tek bir .docx/.xlsx belgesinde kod geçişi yapar; kaynak değişmez, elle işleri döner."""
    kaynak_yol = Path(kaynak)
    hedef_yol = Path(hedef)
    if kaynak_yol.resolve() == hedef_yol.resolve():
        raise ValueError("kaynak ve hedef aynı dosya olamaz")
    if not kaynak_yol.is_file():
        raise ValueError(f"kaynak dosya bulunamadı: {kaynak_yol}")

    temiz = _temiz_esleme(esleme)
    uzanti = kaynak_yol.suffix.lower()
    isleyici = {".docx": _docx_kod_degistir, ".xlsx": _xlsx_kod_degistir, ".xlsm": _xlsx_kod_degistir,
                ".pptx": _pptx_kod_degistir if temiz else None}.get(uzanti)
    if isleyici is not None:
        try:
            return isleyici(kaynak_yol, hedef_yol, temiz)
        except (BadZipFile, PackageNotFoundError, KeyError, etree.XMLSyntaxError) as exc:
            raise ValueError(f"{kaynak_yol.name}: dosya açılamadı, bozuk olabilir; belgeyi yeniden üretin") from exc

    hedef_yol.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(kaynak_yol, hedef_yol)
    if temiz and uzanti in (_RESIM_UZANTILAR | _PDF_UZANTILAR):
        tur = "PDF" if uzanti in _PDF_UZANTILAR else "resim"
        return [f"{hedef_yol.name}: {tur} dosyasındaki eski kodlar otomatik değişmez, elle kontrol edin"]
    if temiz and uzanti not in (".pptx", ".docx", ".xlsx", ".xlsm"):
        return [f"{hedef_yol.name}: bu dosya türünde eski kodlar otomatik değişmez, elle kontrol edin"]
    return []


# ------------------------------------------------------------------ YS-FR-05 ana liste


def _belge_adi_cikar(belge: dict[str, Any], dosya_adi: str, kod: str) -> str:
    ad = _metin(belge.get("ad"))
    if ad:
        return ad
    kok = Path(dosya_adi).stem
    if kod:
        temiz = re.sub(rf"(?i)^{re.escape(kod)}(?:[\s_-]+)?", "", kok).strip()
        if temiz:
            return temiz
    return kok


def _belge_revizyonu(
    belge: dict[str, Any],
    dosya_yolu: Path,
    yontem: str,
    degisiklikler: list[tuple[Path, dict[str, Any]]],
) -> str:
    if yontem == "yerinde":
        eslesen = revizyon._degisiklik_eslesmeleri(belge, degisiklikler)
        if len(eslesen) == 1 and _metin(eslesen[0].get("yeni_revizyon")):
            return _metin(eslesen[0]["yeni_revizyon"])
        mevcut = _metin(belge.get("revizyon")) or (_metin(eslesen[0].get("revizyon")) if len(eslesen) == 1 else "")
        if mevcut:
            artan = docx_duzelt.revizyon_arttir(mevcut)
            if artan:
                return artan
    mevcut = _metin(belge.get("revizyon"))
    if mevcut:
        return mevcut
    return _dosya_revizyonu(dosya_yolu)


def _tarihceye_yaz(yol: Path, eskiler: list[tuple[str, str]]) -> bool:
    """Yeniden yazilan belgenin ilk surum satirina hangi belgenin yerine gectigini yazar."""
    doc = Document(str(yol))
    for tablo in doc.tables:
        if not hafiza._tr_lower(tablo.rows[0].cells[0].text if tablo.rows else "").strip().startswith("rev"):
            continue
        for satir in tablo.rows[1:]:
            for hucre in satir.cells:
                metin = hucre.text.strip()
                if metin not in ("İlk yayın", "First issue"):
                    continue
                liste = ", ".join(f"{kod} Rev. {revizyon.rev_degeri(rev)}" if rev else kod for kod, rev in eskiler)
                yeni = f"{liste} yerine yeniden yazıldı" if metin == "İlk yayın" else f"Rewritten; replaces {liste}"
                parcalar = [r for p in hucre.paragraphs for r in p.runs]
                for i, parca in enumerate(parcalar):
                    parca.text = yeni if i == 0 else ""
                doc.save(str(yol))
                return True
    return False


def _revizyon_geriledi(eski: str, yeni: str) -> bool:
    """Yeni revizyon eskisinden ileri degil mi; harften sayiya gecis yalniz sifirdan baslarsa gerilemedir."""
    e, y = revizyon.rev_degeri(eski), revizyon.rev_degeri(yeni)
    sayi = re.compile(r"[0-9]+(?:\.[0-9]+)*")
    if sayi.fullmatch(e) and sayi.fullmatch(y):
        a, b = ([int(p) for p in x.split(".")] for x in (e, y))
        boy = max(len(a), len(b))
        return b + [0] * (boy - len(b)) <= a + [0] * (boy - len(a))
    if re.fullmatch(r"[A-Z]", e):
        return y <= e if re.fullmatch(r"[A-Z]", y) else bool(re.fullmatch(r"0+", y))
    return False


def _dosya_revizyonu(dosya_yolu: Path) -> str:
    uzanti = dosya_yolu.suffix.lower()
    try:
        if uzanti == ".docx" and (rev := revizyon.antet_revizyonu(dosya_yolu)):
            return rev
        if uzanti in (".docx", ".xlsx", ".xlsm"):
            return _metin(envanter._antet(str(dosya_yolu)).get("rev"))
    except (OSError, ValueError, KeyError, BadZipFile, PackageNotFoundError, etree.XMLSyntaxError):
        pass                                            # bozuk dosya tarama adiminda bildirilir
    return ""


def _belge_turu(kod: str, ad: str = "") -> str:
    """Once addaki tur sozcugu ("Acil Durum Planı"), yoksa koddaki kisaltma; firmanin kisaltmasi bizimkinden farkli olabilir."""
    son = [x for x in re.findall(r"[^\W\d_]+", hafiza._tr_lower(ad))
           if x not in ("rev", "revizyon", "no", "r", "v", "taslak", "son", "sürüm")][-1:] or [""]
    for tur in ("Prosedür", "Politika", "Talimat", "Form", "Plan", "Liste"):
        if re.fullmatch(rf"{hafiza._tr_lower(tur)}(?:[ıiuü]|s[ıi])?", son[0]):
            return tur
    if not kod:
        return ""
    for parca in re.split(r"[-.]", kod.upper()):
        if parca in _TUR_ADLARI:
            return _TUR_ADLARI[parca]
    return ""


def _ana_liste_sayfasi_bul(wb: Any) -> tuple[Any, int] | None:
    for ad, (ws, satir) in form_doldur._veri_sayfalari(wb).items():
        if ad.casefold() == "bilgi":
            continue
        basliklar = form_doldur.basliklar(ws, satir)
        if any(b in basliklar for b in ("Doküman Kodu", "Doküman No", "Kod")):
            return ws, satir
    for ws in wb.worksheets:
        if ws.title.casefold() == "bilgi" or ws.sheet_state != "visible":
            continue
        bulunan = form_doldur.baslik_bul(ws, ("Doküman Kodu", "Doküman No", "Kod", "Doküman Adı"))
        if bulunan is not None:
            satir, basliklar = bulunan
            if any(b in basliklar for b in ("Doküman Kodu", "Doküman No", "Kod")):
                return ws, satir
    return None


def _ana_liste_guncelle(yol: Path, ek_belgeler: list[dict[str, str]]) -> bool:
    """Korunan ve yerinde belgelerden ana listede eksik olanları ekler; liste tanınmazsa False."""
    if not ek_belgeler:
        return True
    wb = _xlsx_ac(yol)
    try:
        hedef = _ana_liste_sayfasi_bul(wb)
        if hedef is None:
            return False
        ws, baslik_satiri = hedef
        basliklar = form_doldur.basliklar(ws, baslik_satiri)
        kod_sutunu = next((b for b in ("Doküman Kodu", "Doküman No", "Kod") if b in basliklar), None)
        ad_sutunu = next((b for b in ("Doküman Adı", "Doküman Başlığı") if b in basliklar), None)
        if kod_sutunu is None:
            return False

        mevcut_satirlar = form_doldur.oku(ws, baslik_satiri)
        mevcut_kodlar = {_kod_norm(d.get(kod_sutunu)) for _, d in mevcut_satirlar if _metin(d.get(kod_sutunu))}
        mevcut_adlar = {
            _metin(d.get(ad_sutunu)).casefold()
            for _, d in mevcut_satirlar
            if ad_sutunu and _metin(d.get(ad_sutunu))
        }

        eklenecek: list[dict[str, Any]] = []
        for b in ek_belgeler:
            kod = b["kod"]
            ad = b["ad"]
            if kod and _kod_norm(kod) in mevcut_kodlar:
                continue
            if not kod and ad and ad.casefold() in mevcut_adlar:
                continue
            if kod:
                mevcut_kodlar.add(_kod_norm(kod))
            if ad:
                mevcut_adlar.add(ad.casefold())

            durum: Any = ("Yürürlükte", "Onaylı", "Aktif", "Geçerli") if b["yontem"] == "koru" else "Taslak"
            degerler: dict[str, Any] = {
                "kod": gap_analizi._formulsuz(kod) if kod else "",
                "ad": gap_analizi._formulsuz(ad) if ad else "",
                "revizyon": gap_analizi._formulsuz(b["revizyon"]) if b["revizyon"] else "",
                "tur": b["tur"],
                "durum": durum,
                "madde": b["madde"],
                "tarih": b["tarih"],
                "ortam": "Elektronik",
            }
            satir_sozluk = {
                baslik: degerler[alan]
                for baslik, alan in _ANA_LISTE_BASLIKLARI.items()
                if baslik in basliklar and alan in degerler and degerler[alan] != ""
            }
            if satir_sozluk:
                eklenecek.append(satir_sozluk)

        if eklenecek:
            yazilan, _ = form_doldur.yaz(ws, baslik_satiri, eklenecek)
            for r in yazilan:
                form_doldur._yukseklik_ver(ws, r)
            if ws.auto_filter and ws.auto_filter.ref and yazilan:
                son_sutun = get_column_letter(max(basliklar.values()))
                ws.auto_filter.ref = f"A{baslik_satiri}:{son_sutun}{max(ws.max_row, max(yazilan))}"
            wb.save(str(yol))
        return True
    finally:
        wb.close()


# ------------------------------------------------------------------ gözden geçirilecekler taraması


def _docx_bolum_metinleri(yol: Path) -> tuple[list[tuple[str, str]], bool]:
    """(yer, metin) listesi (revizyon tarihçesi hariç) ve gömülü resim var mı."""
    doc = Document(str(yol))
    parcalar: list[tuple[str, str]] = []
    resim_var = False

    for bolge, kok, _ in docx_duzelt._ust_alt_bolgeler(doc):
        if _docx_resim_var_mi(kok):
            resim_var = True
        for p in kok.iter(qn("w:p")):
            metin = docx_duzelt._paragraf_metni(p).strip()
            if metin:
                parcalar.append((bolge, metin))

    for birim in docx_duzelt.birimler(doc):
        if birim.tur == "satir":
            if docx_duzelt._revizyon_tarihcesi_sutunlari(birim.oge.getparent()) is not None:
                continue
            metin = " | ".join(h for h in birim.metin if h and h.strip())
        else:
            metin = str(birim.metin).strip()
        if metin:
            parcalar.append((birim.bolum or "gövde", metin))

    if _docx_resim_var_mi(doc.element.body):
        resim_var = True

    def _txbx_metin_gez(oge: Any) -> None:
        if oge.tag == docx_duzelt._MC_FALLBACK:
            return
        if oge.tag == qn("w:txbxContent"):
            for p in oge.iter(qn("w:p")):
                metin = docx_duzelt._paragraf_metni(p).strip()
                if metin:
                    parcalar.append(("metin kutusu", metin))
            return
        for cocuk in oge:
            _txbx_metin_gez(cocuk)

    _txbx_metin_gez(doc.element.body)

    for parca, kok, _ in _docx_parca_kokleri(doc):
        ad = str(parca.partname).lstrip("/").lower()
        if "footnote" in ad or "endnote" in ad:
            bolge = "dipnot" if "footnote" in ad else "sonnot"
            for p in kok.iter(qn("w:p")):
                metin = docx_duzelt._paragraf_metni(p).strip()
                if metin:
                    parcalar.append((bolge, metin))
    return parcalar, resim_var


def _xlsx_bolum_metinleri(yol: Path) -> tuple[list[tuple[str, str]], bool]:
    wb = load_workbook(str(yol), data_only=False)
    parcalar: list[tuple[str, str]] = []
    try:
        resim_var = _xlsx_resim_var_mi(wb)
        for ws in wb.worksheets:
            for satir in ws.iter_rows():
                for h in satir:
                    if isinstance(h.value, str) and h.value.strip():
                        parcalar.append((f"{ws.title} {h.coordinate}", h.value.strip()))
    finally:
        wb.close()
    return parcalar, resim_var


def _belge_atif_tara(
    yol: Path,
    rel: str,
    kaynak_turu: str,
    kendi_kodu: str,
    gecerli_kodlar: set[str],
    eski_desen: re.Pattern[str] | None,
    kod_degisimi_var: bool,
) -> list[dict[str, str]]:
    """Belgedeki kırık kod atıfları, bölüm numaralı atıflar ve resim/PDF uyarılarını toplar."""
    uzanti = yol.suffix.lower()
    bulgular: list[dict[str, str]] = []
    gorulen: set[tuple[str, str, str, str]] = set()
    kendi_norm = _kod_norm(kendi_kodu)

    def _ekle(kategori: str, yer: str, kod: str, aciklama: str) -> None:
        anahtar = (kategori, rel, yer, kod or aciklama)
        if anahtar not in gorulen:
            gorulen.add(anahtar)
            bulgular.append({
                "kategori": kategori,
                "belge": _kisi_sizdirma(rel),
                "yer": _kisi_sizdirma(yer),
                "kod": kod,
                "aciklama": _kisi_sizdirma(aciklama),
            })

    if uzanti in (_PDF_UZANTILAR | _RESIM_UZANTILAR):
        if kod_degisimi_var:
            tur = "PDF" if uzanti in _PDF_UZANTILAR else "resim"
            _ekle(
                "Resim/PDF eski kod uyarısı",
                "dosya",
                "",
                f"{tur} içindeki eski kodlar okunamadı; elle kontrol edin",
            )
        return bulgular

    if uzanti == ".docx":
        try:
            parcalar, resim_var = _docx_bolum_metinleri(yol)
        except Exception:                   # bozuk dosya: sessiz gecilmez
            _ekle("Taranamayan belge", "dosya", "", "belge açılamadı; içindeki kod atıfları taranmadı, elle kontrol edin")
            return bulgular
    elif uzanti in (".xlsx", ".xlsm"):
        try:
            parcalar, resim_var = _xlsx_bolum_metinleri(yol)
        except Exception:                   # bozuk dosya: sessiz gecilmez
            _ekle("Taranamayan belge", "dosya", "", "belge açılamadı; içindeki kod atıfları taranmadı, elle kontrol edin")
            return bulgular
    else:
        return bulgular

    if resim_var and kod_degisimi_var:
        _ekle(
            "Resim/PDF eski kod uyarısı",
            "gömülü resim",
            "",
            "Belgede resim var; resim içindeki eski kodlar okunamadı, elle kontrol edin",
        )

    for yer, metin in parcalar:
        if kaynak_turu in ("koru", "yerinde"):
            bulunan_kodlar = [m.group(1) for m in _GENEL_KOD_RE.finditer(metin)]
            if eski_desen is not None:
                bulunan_kodlar.extend(m.group(1) for m in eski_desen.finditer(metin))
            for kod in dict.fromkeys(bulunan_kodlar):
                kn = _kod_norm(kod)
                if kn and kn != kendi_norm and kn not in gecerli_kodlar:
                    _ekle(
                        "Kırık kod atfı",
                        yer,
                        kod,
                        f"{kod} kodlu belge son sette bulunmuyor; atfı güncelleyin",
                    )

        for desen in (_BOLUM_ATIF_1_RE, _BOLUM_ATIF_2_RE):
            for m in desen.finditer(metin):
                kod = m.group("kod")
                if _kod_norm(kod) == kendi_norm:
                    continue
                _ekle(
                    "Bölüm numaralı atıf",
                    yer,
                    kod,
                    f"Başka belgenin bölüm numarasına atıf ('{m.group(0)}'); bölüm numarasını doğrulayın",
                )
    return bulgular


# ------------------------------------------------------------------ Excel raporları


def _rapor_yaz(
    yol: Path,
    profil: dict[str, Any],
    ad: str,
    aciklama: str,
    sayfa: str,
    basliklar: list[str],
    satirlar: list[list[str]],
    genislikler: list[int],
) -> None:
    k = YSKayit(
        kurulus=(profil.get("firma") or {}).get("unvan", ""),
        ad=ad,
        kod="",
        standart="",
        tarih=datetime.date.today().isoformat(),
        palet=ys_kimlik.profil_paleti(profil),
        profil=profil,
    )
    k.bilgi_sayfasi(
        aciklama=aciklama,
        kullanim_notu="Birleştirme sırasında otomatik üretilmiştir; teslim öncesi gözden geçirin.",
    )
    temiz_satirlar = [[_kisi_sizdirma(h) for h in satir] for satir in satirlar]
    gap_analizi._sayfa(k, sayfa, basliklar, temiz_satirlar, genislikler=genislikler)
    k.kaydet(str(yol))


# ------------------------------------------------------------------ birlestir ön koşul ve akış


def _cikti_denetle(cikti_yol: Path, kaynak_kok: Path, set_kok: Path) -> None:
    if cikti_yol.exists():
        if not cikti_yol.is_dir():
            raise ValueError("çıktı yolu klasör olmalı")
        if any(cikti_yol.iterdir()):
            raise ValueError("çıktı klasörü boş değil; üzerine yazılmaz")
    cikti_res = cikti_yol.resolve()
    for kok, ad in ((kaynak_kok, "kaynak"), (set_kok, "üretilen set")):
        if cikti_res == kok or kok in cikti_res.parents or cikti_res in kok.parents:
            raise ValueError(f"çıktı klasörü {ad} klasörü ile çakışamaz")


def _elle_oku(proje: Path) -> dict[str, list[str]]:
    revizyon._elle_dogrula(proje)
    yol = proje / revizyon.REVIZYON_KLASORU / "elle.json"
    if not yol.is_file():
        return {}
    veri = json.loads(yol.read_text(encoding="utf-8-sig"))
    return {k: [x for x in v if x.strip()] for k, v in veri.items() if v}


def _belge_elle_isleri(
    elle_veri: dict[str, list[str]],
    belge: dict[str, Any],
    kayit: list[dict[str, Any]],
) -> list[str]:
    if not elle_veri:
        return []
    anahtar = revizyon._belge_anahtari(belge, kayit)
    if anahtar in elle_veri:
        return list(elle_veri[anahtar])
    yol = _metin(belge.get("yol"))
    dosya = _metin(belge.get("dosya"))
    for aday in (yol, dosya):
        if aday and aday in elle_veri:
            return list(elle_veri[aday])
    kod_n = _kod_norm(belge.get("kod"))
    if kod_n:
        for k, v in elle_veri.items():          # kayit sonradan degisse de is kaybolmaz
            if _kod_norm(k) == kod_n:
                return list(v)
    return []


def _uretilen_dosyalari_tara(set_kok: Path) -> list[Path]:
    dosyalar: list[Path] = []
    for kok, dizinler, adlar in os.walk(set_kok):
        dizinler[:] = sorted(d for d in dizinler if d not in _ATLANACAK_KLASORLER)
        for ad in sorted(adlar):
            if ad.startswith("~$"):
                continue
            dosyalar.append(Path(kok) / ad)
    return dosyalar


def _esleme_kur(
    profil: dict[str, Any],
    kayit: list[dict[str, Any]],
    uretilen_dosyalar: list[Path],
) -> dict[str, str]:
    """Profildeki dokumanlar[] listesinden kod -> firma_kodu eşlemesini kurar ve çakışmaları denetler."""
    esleme: dict[str, str] = {}
    kaynak_norm: dict[str, str] = {}
    hedef_norm: dict[str, str] = {}
    dokumanlar = [d for d in (profil.get("dokumanlar") or []) if isinstance(d, dict)]

    for dok in dokumanlar:
        kod = _metin(dok.get("kod"))
        firma_kodu = _metin(dok.get("firma_kodu"))
        if not kod or not firma_kodu or firma_kodu == kod or _kod_norm(firma_kodu) == _kod_norm(kod):
            continue
        if revizyon._GUVENSIZ_KOD_RE.search(firma_kodu):
            raise ValueError(f"{kod}: firma_kodu geçersiz; {revizyon.KOD_ENGEL}")
        kn = _kod_norm(kod)
        fn = _kod_norm(firma_kodu)
        if kn in kaynak_norm and _kod_norm(kaynak_norm[kn]) != fn:
            raise ValueError(f"kod eşleme çakışması: {kod} için birden çok firma kodu verilmiş")
        if fn in hedef_norm and _kod_norm(hedef_norm[fn]) != kn:
            raise ValueError(
                f"kod eşleme çakışması: {hedef_norm[fn]} ve {kod} aynı firma koduna ({firma_kodu}) gidiyor"
            )
        esleme[kod] = firma_kodu
        kaynak_norm[kn] = firma_kodu
        hedef_norm[fn] = kod

    if not esleme:
        return {}

    diger_kodlar: dict[str, str] = {}
    for belge in kayit:
        if belge.get("okundu") is not True:
            continue
        yontem = _metin(belge.get("yontem"))
        if yontem == "koru":
            k = _metin(belge.get("kod"))
            if k:
                diger_kodlar[_kod_norm(k)] = f"korunan belge ({k})"
        elif yontem == "yerinde":
            k = _metin(belge.get("yeni_kod")) or _metin(belge.get("kod"))
            if k:
                diger_kodlar[_kod_norm(k)] = f"yerinde düzeltilen belge ({k})"

    for dok in dokumanlar:
        k = _metin(dok.get("kod"))
        if k and _kod_norm(k) not in kaynak_norm:
            diger_kodlar.setdefault(_kod_norm(k), f"doküman planı ({k})")

    for yol in uretilen_dosyalar:
        k = _dosya_kodu(yol.name)
        if k and _kod_norm(k) not in kaynak_norm:
            diger_kodlar.setdefault(_kod_norm(k), f"üretilen set ({yol.name})")

    for kod, firma_kodu in esleme.items():
        fn = _kod_norm(firma_kodu)
        if fn in diger_kodlar:
            raise ValueError(
                f"kod eşleme çakışması: {kod} -> {firma_kodu}, setteki başka belgenin kodu ({diger_kodlar[fn]})"
            )
    return esleme


def _on_kosullari_denetle(
    proje: Path,
    profil: dict[str, Any],
    kaynak_kok: Path,
    kayit: list[dict[str, Any]],
) -> dict[int, Path]:
    """K2 hataları ile koru/yerinde belgelerin kaynak SHA-256 özetlerini doğrular."""
    k2 = revizyon.onay_hatalari(profil, proje)
    if k2:
        raise ValueError("\n".join(k2))

    kaynak_yollar: dict[int, Path] = {}
    for i, belge in enumerate(kayit):
        if belge.get("okundu") is not True:
            continue
        if _metin(belge.get("yontem")) not in ("koru", "yerinde", "yeniden"):
            continue
        ad = _metin(belge.get("dosya")) or _metin(belge.get("yol")) or f"{i + 1}. belge"
        yol = revizyon._kaynak_dosyasi(kaynak_kok, belge)
        if yol is None or not yol.is_file():
            raise ValueError(f"{ad}: kaynak dosya bulunamadı")
        ozet = _metin(belge.get("ozet"))
        if not ozet:
            raise ValueError(f"{ad}: dosya özeti (ozet) eksik; plan --uygula --kaynak çalıştırın")
        if revizyon._ozet(yol) != ozet:
            raise ValueError(f"{ad}: kaynak dosya özeti uyuşmuyor; dosya plandan sonra değişmiş")
        kaynak_yollar[i] = yol
    return kaynak_yollar


def birlestir(
    proje: str | os.PathLike[str],
    kaynak: str | os.PathLike[str],
    uretilen_set: str | os.PathLike[str],
    cikti: str | os.PathLike[str],
) -> dict[str, list[Any]]:
    """Korunan, yerinde düzeltilen ve üretilen belgeleri kod geçişiyle tek sette birleştirir."""
    kok = Path(proje)
    kaynak_kok = Path(kaynak).resolve()
    set_kok = Path(uretilen_set).resolve()
    cikti_yol = Path(cikti)

    if not kaynak_kok.is_dir():
        raise ValueError("kaynak klasörü bulunamadı")
    if not set_kok.is_dir():
        raise ValueError("üretilen set klasörü bulunamadı")
    _cikti_denetle(cikti_yol, kaynak_kok, set_kok)

    profil = revizyon._profil(kok)
    elle_veri = _elle_oku(kok)
    kayit = revizyon._kayit(kok)
    degisiklikler = revizyon.degisiklik_dosyalari(kok)
    kaynak_yollar = _on_kosullari_denetle(kok, profil, kaynak_kok, kayit)
    uretilen_dosyalar = _uretilen_dosyalari_tara(set_kok)
    esleme = _esleme_kur(profil, kayit, uretilen_dosyalar)
    esleme_ci = {_kod_norm(k): v for k, v in esleme.items()}

    # Üretilen setteki kodları indeksle (yeniden hedefleri için)
    uretilen_kod_dosya: dict[str, list[Path]] = {}
    for yol in uretilen_dosyalar:
        k = _dosya_kodu(yol.name)
        if k:
            uretilen_kod_dosya.setdefault(_kod_norm(k), []).append(yol)

    # Göreli yol çakışması ön kontrolü
    planlanan_yollar: dict[str, str] = {}

    def _yol_ayir(goreli: Path, kaynak_aciklama: str) -> str:
        posix = goreli.as_posix()
        if goreli.is_absolute() or ".." in goreli.parts:
            raise ValueError(f"'{posix}' çıktı klasörünün dışına çıkıyor ({kaynak_aciklama})")
        anahtar = posix.casefold()
        if anahtar in planlanan_yollar:
            raise ValueError(
                f"yol çakışması: '{posix}' birden çok kaynaktan geliyor "
                f"({planlanan_yollar[anahtar]} ve {kaynak_aciklama})"
            )
        planlanan_yollar[anahtar] = kaynak_aciklama
        return posix

    koru_isleri: list[tuple[dict[str, Any], Path, Path]] = []
    yerinde_isleri: list[tuple[dict[str, Any], Path, Path, str]] = []
    eksik_satirlar: list[tuple[str, str, str]] = []  # (belge, kod, neden)
    okunamayan_satirlar: list[tuple[str, str]] = []
    kod_gecis_satirlari: list[list[str]] = []
    ele_alinan_esleme: set[str] = set()
    yerine: dict[str, list[tuple[str, str]]] = {}        # hedef kod -> (eski kod, eski revizyon)
    uretimler = revizyon._nesne_oku(kok / revizyon.REVIZYON_KLASORU / "uretim.json")
    yapilmamis: list[tuple[str, str, str]] = []     # (belge, kod, neden): sete girer ama bildirilir
    izlenen: set[str] = set()
    iz_hatalari: list[str] = []

    for i, belge in enumerate(kayit):
        dosya = _metin(belge.get("dosya")) or _metin(belge.get("yol")) or f"{i + 1}. belge"
        eski_kod = _metin(belge.get("kod"))
        if belge.get("okundu") is not True:
            okunamayan_satirlar.append((dosya, eski_kod))
            kod_gecis_satirlari.append([eski_kod, "", dosya, "okunamadı", "Okunamadı; sete girmedi"])
            continue

        yontem = _metin(belge.get("yontem"))
        if yontem == "iptal":
            gerekce = _metin(belge.get("gerekce")) or "İptal önerisi; sete girmedi"
            kod_gecis_satirlari.append([eski_kod, "", dosya, "iptal", gerekce])
            continue

        if yontem == "koru":
            k_yol = kaynak_yollar[i]
            goreli = k_yol.resolve().relative_to(kaynak_kok)
            _yol_ayir(goreli, f"koru ({dosya})")
            koru_isleri.append((belge, k_yol, goreli))
            kod_gecis_satirlari.append([eski_kod, eski_kod, goreli.as_posix(), "koru", "Korundu; kod değişmedi"])
            continue

        if yontem == "yerinde":
            k_yol = kaynak_yollar[i]
            temiz_gor = revizyon.temiz_goreli(belge, kayit, k_yol.name)
            temiz_yol, temiz_ad = kok / revizyon.REVIZYON_KLASORU / "temiz" / temiz_gor, temiz_gor.name
            yeni_kod = _metin(belge.get("yeni_kod")) or eski_kod
            belge_elle = _belge_elle_isleri(elle_veri, belge, kayit)
            if belge_elle:
                neden = f"elle yapılacak işler tamamlanmadı ({'; '.join(belge_elle)})"
                eksik_satirlar.append((dosya, eski_kod, neden))
                kod_gecis_satirlari.append([eski_kod, yeni_kod, dosya, "yerinde", f"Eksik: {neden}"])
                continue
            if not temiz_yol.is_file():
                neden = f"temiz kopya bulunamadı ({temiz_yol.relative_to(kok).as_posix()})"
                eksik_satirlar.append((dosya, eski_kod, neden))
                kod_gecis_satirlari.append([eski_kod, yeni_kod, dosya, "yerinde", f"Eksik: {neden}"])
                continue
            uretim = uretimler.get(_metin(belge.get("yol")) or revizyon._belge_anahtari(belge, kayit)) or {}
            if uretim.get("elle") and uretim.get("ozet") == revizyon._ozet(temiz_yol):
                yapilmamis.append((dosya, eski_kod, "elle işi kapatılmış ama temiz kopya değişmemiş: "
                                   + "; ".join(uretim["elle"])))
            goreli = k_yol.resolve().relative_to(kaynak_kok).parent / temiz_ad
            _yol_ayir(goreli, f"yerinde ({dosya})")
            yerinde_isleri.append((belge, temiz_yol, goreli, yeni_kod))
            aciklama = "Yerinde düzeltildi; kod güncellendi" if yeni_kod != eski_kod else "Yerinde düzeltildi"
            kod_gecis_satirlari.append([eski_kod, yeni_kod, goreli.as_posix(), "yerinde", aciklama])
            continue

        if yontem == "yeniden":
            hedef_kod = _metin(belge.get("hedef"))
            hedef_n = _kod_norm(hedef_kod)
            son_kod = esleme_ci.get(hedef_n, hedef_kod)
            bulunan = uretilen_kod_dosya.get(hedef_n, [])
            if bulunan and hedef_n not in izlenen:
                izlenen.add(hedef_n)
                if hukum_izi._hedef_dosyalari(kok, hedef_kod) or hukum_izi.iz_yolu_bul(kok, hedef_kod).is_file():
                    iz_hatalari += [f"{hedef_kod}: {h}" for h in hukum_izi.dogrula(kok, hedef_kod, kaynak_kok)]
                else:
                    yapilmamis.append((dosya, eski_kod, f"{hedef_kod} için hüküm izi yok; eski kuralları elle karşılaştırın"))
            if not bulunan:
                neden = f"üretilen sette {hedef_kod} kodlu belge bulunamadı"
                eksik_satirlar.append((f"{hedef_kod} ({dosya})", eski_kod, neden))
                kod_gecis_satirlari.append([eski_kod, son_kod, dosya, "yeniden", f"Eksik: {neden}"])
            else:
                hedef_ad = _dosya_adi_degistir(bulunan[0].name, esleme)
                birlestirme = _metin(belge.get("karar")) == "Birleştir"
                onek = "Birleştirildi; " if birlestirme else ""
                ek = f"{onek}{'kod değişmedi' if _kod_norm(son_kod) == _kod_norm(eski_kod) else 'yeni koda geçildi'}"
                ek = ek[0].upper() + ek[1:]
                kod_gecis_satirlari.append([eski_kod, son_kod, hedef_ad, "yeniden", ek])
                ele_alinan_esleme.add(hedef_n)
                if eski_kod:
                    yerine.setdefault(hedef_n, []).append((eski_kod, _metin(belge.get("revizyon")) or _dosya_revizyonu(kaynak_yollar[i])))

    if iz_hatalari:
        raise ValueError("\n".join(iz_hatalari))

    uretilen_isleri: list[tuple[Path, Path, str, str]] = []
    for yol in uretilen_dosyalar:
        rel_eski = yol.relative_to(set_kok)
        yeni_ad = _dosya_adi_degistir(yol.name, esleme)
        rel_yeni = rel_eski.parent / yeni_ad
        _yol_ayir(rel_yeni, f"üretilen set ({rel_eski.as_posix()})")
        uretim_kodu = _dosya_kodu(yol.name)
        son_kod = esleme_ci.get(_kod_norm(uretim_kodu), uretim_kodu) if uretim_kodu else ""
        uretilen_isleri.append((yol, rel_yeni, uretim_kodu, son_kod))

    for uretim_kodu, firma_kodu in esleme.items():
        if _kod_norm(uretim_kodu) in ele_alinan_esleme:
            continue
        dosyalar_k = uretilen_kod_dosya.get(_kod_norm(uretim_kodu), [])
        ad = _dosya_adi_degistir(dosyalar_k[0].name, esleme) if dosyalar_k else ""
        kod_gecis_satirlari.append([
            "", firma_kodu, ad, "yeni", "Yeni belge; firmanın kod düzenine göre adlandırıldı",
        ])

    rapor_gecis_rel = Path(_DENETIM_KLASORU) / _KOD_GECIS_DOSYASI
    rapor_gozden_rel = Path(_DENETIM_KLASORU) / _GOZDEN_GECIR_DOSYASI
    _yol_ayir(rapor_gecis_rel, "birleştirme raporu")
    _yol_ayir(rapor_gozden_rel, "birleştirme raporu")

    # Tüm ön kontroller geçti: geçici klasöre yaz, başarılı olursa taşı
    ust = cikti_yol.resolve().parent
    ust.mkdir(parents=True, exist_ok=True)
    gecici: Path | None = Path(tempfile.mkdtemp(prefix=".birlestir_tmp_", dir=str(ust)))

    belgeler_cikti: list[dict[str, str]] = []
    elle_listesi: list[str] = []
    eksik_listesi: list[str] = []
    gozden_satirlari: list[list[str]] = []
    ana_liste_yollari: list[Path] = []
    ek_ana_liste: list[dict[str, str]] = []

    try:
        # 1. Korunan belgeler (bayt bayt)
        for belge, k_yol, goreli in koru_isleri:
            hedef = gecici / goreli
            hedef.parent.mkdir(parents=True, exist_ok=True)
            hedef.write_bytes(k_yol.read_bytes())
            kod = _metin(belge.get("kod"))
            belgeler_cikti.append({
                "yol": goreli.as_posix(), "kaynak": "koru", "kod": kod, "yeni_kod": kod,
            })
            tarih = (
                _metin(belge.get("tarih"))
                or _metin(belge.get("yayin_tarihi"))
                or _metin(belge.get("revizyon_tarihi"))
            )
            ek_ana_liste.append({
                "kod": kod,
                "ad": _belge_adi_cikar(belge, hedef.name, kod),
                "revizyon": _belge_revizyonu(belge, hedef, "koru", degisiklikler),
                "tur": _belge_turu(kod, _belge_adi_cikar(belge, hedef.name, kod)),
                "yontem": "koru",
                "madde": ", ".join(str(m).split(":", 1)[-1] for m in belge.get("maddeler") or []),
                "tarih": tarih,
            })

        # 2. Yerinde düzeltilen belgeler (temiz klasöründen bayt bayt)
        for belge, temiz_yol, goreli, yeni_kod in yerinde_isleri:
            hedef = gecici / goreli
            hedef.parent.mkdir(parents=True, exist_ok=True)
            hedef.write_bytes(temiz_yol.read_bytes())
            eski_kod = _metin(belge.get("kod"))
            belgeler_cikti.append({
                "yol": goreli.as_posix(), "kaynak": "yerinde", "kod": eski_kod, "yeni_kod": yeni_kod,
            })
            ek_ana_liste.append({
                "kod": yeni_kod,
                "ad": _belge_adi_cikar(belge, hedef.name, yeni_kod),
                "revizyon": _belge_revizyonu(belge, hedef, "yerinde", degisiklikler),
                "tur": _belge_turu(yeni_kod, _belge_adi_cikar(belge, hedef.name, yeni_kod)),
                "yontem": "yerinde",
                "madde": ", ".join(str(m).split(":", 1)[-1] for m in belge.get("maddeler") or []),
                "tarih": "",
            })

        # 3. Üretilen set (kod geçişi yalnız üretilen belgelerde)
        for k_yol, rel_yeni, uretim_kodu, son_kod in uretilen_isleri:
            hedef = gecici / rel_yeni
            uyarilar = belge_kodlarini_degistir(k_yol, hedef, esleme)
            for u in uyarilar:
                # Resim/PDF uyarıları 5. adımda tekil ve standart kategoriyle toplanır
                if "resim içindeki eski kodlar" in u or "PDF dosyasındaki eski kodlar" in u or "resim dosyasındaki eski kodlar" in u:
                    continue
                temiz_u = _kisi_sizdirma(u)
                _ekle_tekil(elle_listesi, temiz_u)
                gozden_satirlari.append([
                    "Kod geçişi uyarısı", _kisi_sizdirma(rel_yeni.as_posix()), "", son_kod, temiz_u,
                ])
            belgeler_cikti.append({
                "yol": rel_yeni.as_posix(), "kaynak": "yeni", "kod": uretim_kodu, "yeni_kod": son_kod,
            })
            if son_kod:
                ek_ana_liste.append({
                    "kod": son_kod, "ad": _belge_adi_cikar({}, hedef.name, son_kod),
                    "revizyon": _dosya_revizyonu(hedef), "tur": _belge_turu(son_kod, _belge_adi_cikar({}, hedef.name, son_kod)),
                    "yontem": "yeni", "madde": "", "tarih": "",
                })
            if _kod_norm(uretim_kodu) == _ANA_LISTE_KODU and hedef.suffix.lower() in (".xlsx", ".xlsm"):
                ana_liste_yollari.append(hedef)

        # Ayni kodla yeniden yazilan belgenin revizyonu eskisinden ileri olmali
        for _, rel_yeni, uretim_kodu, son_kod in uretilen_isleri:
            yeni_rev = _dosya_revizyonu(gecici / rel_yeni)
            for eski_kod, eski_rev in yerine.get(_kod_norm(uretim_kodu), []):
                if _kod_norm(eski_kod) == _kod_norm(son_kod) and _revizyon_geriledi(eski_rev, yeni_rev):
                    uyari = f"revizyon {yeni_rev}, eski belge {eski_rev}; yeni belgenin revizyonunu ilerletin"
                    _ekle_tekil(elle_listesi, f"{son_kod}: {uyari}")
                    gozden_satirlari.append(["Revizyon", _kisi_sizdirma(rel_yeni.as_posix()), "", son_kod, uyari])

        # 4. Ana liste (YS-FR-05) güncelleme
        islenen = [_ana_liste_guncelle(ana_yol, ek_ana_liste) for ana_yol in ana_liste_yollari]
        if ek_ana_liste and not any(islenen):
            uyari = f"ana liste ({_ANA_LISTE_KODU}) bulunamadı veya tanınmadı; korunan ve düzeltilen belgeleri elle ekleyin"
            _ekle_tekil(elle_listesi, uyari)
            gozden_satirlari.append(["Ana liste", "", "", _ANA_LISTE_KODU, uyari])

        # 5. Gözden geçirilecekler taraması
        gecerli_kodlar = {
            _kod_norm(b["yeni_kod"]) for b in belgeler_cikti if b["yeni_kod"]
        }
        bilinen_eski_kodlar: set[str] = set()
        for k in esleme:
            if _kod_norm(k) not in gecerli_kodlar:
                bilinen_eski_kodlar.add(k)
        for belge in kayit:
            eski_kod = _metin(belge.get("kod"))
            if eski_kod and _kod_norm(eski_kod) not in gecerli_kodlar:
                bilinen_eski_kodlar.add(eski_kod)
        eski_desen = _kod_deseni(bilinen_eski_kodlar)
        kod_degisimi_var = bool(esleme) or bool(bilinen_eski_kodlar)

        for b in belgeler_cikti:
            hedef = gecici / b["yol"]
            for bulgu in _belge_atif_tara(
                hedef, b["yol"], b["kaynak"], b["yeni_kod"],
                gecerli_kodlar, eski_desen, kod_degisimi_var,
            ):
                gozden_satirlari.append([
                    bulgu["kategori"], bulgu["belge"], bulgu["yer"], bulgu["kod"], bulgu["aciklama"],
                ])
                _ekle_tekil(elle_listesi, f"{bulgu['belge']} ({bulgu['yer']}): {bulgu['aciklama']}")

        for anahtar, isler in elle_veri.items():
            for is_metni in isler:
                temiz_is = _kisi_sizdirma(is_metni)
                temiz_an = _kisi_sizdirma(anahtar)
                gozden_satirlari.append([
                    "Elle yapılacak iş", temiz_an, "elle.json",
                    anahtar if _DOSYA_BAS_KOD_RE.fullmatch(anahtar) else "", temiz_is,
                ])
                _ekle_tekil(elle_listesi, f"{temiz_an}: {temiz_is}")

        for dosya, kod, neden in yapilmamis:
            neden = _kisi_sizdirma(neden)
            _ekle_tekil(elle_listesi, f"{_kisi_sizdirma(dosya)}: {neden}")
            gozden_satirlari.append(["Elle yapılacak iş", _kisi_sizdirma(dosya), "", kod, neden])

        for dosya, kod, neden in eksik_satirlar:
            temiz_d = _kisi_sizdirma(dosya)
            temiz_n = _kisi_sizdirma(neden)
            _ekle_tekil(eksik_listesi, f"{temiz_d}: {temiz_n}")
            gozden_satirlari.append(["Eksik belge", temiz_d, "", kod, temiz_n])

        for dosya, kod in okunamayan_satirlar:
            temiz_d = _kisi_sizdirma(dosya)
            aciklama = "Okunamadı; sete girmedi, okunabilir kopya isteyin"
            _ekle_tekil(elle_listesi, f"{temiz_d}: {aciklama}")
            gozden_satirlari.append(["Okunamayan belge", temiz_d, "", kod, aciklama])

        # Tarihce, eski kod taramasindan sonra yazilir: oradaki eski kod bilerek durur
        for _, rel_yeni, uretim_kodu, _ in uretilen_isleri:
            eskiler = yerine.get(_kod_norm(uretim_kodu))
            if eskiler and rel_yeni.suffix.lower() == ".docx":
                _tarihceye_yaz(gecici / rel_yeni, eskiler)

        # 6. 07_Denetim_Hazirlik Excel raporları
        _rapor_yaz(
            gecici / rapor_gecis_rel,
            profil,
            "Kod Geçiş Tablosu",
            "Eski ve yeni doküman kodlarının eşleşmesi, uygulanan yöntemler ve iptal edilen belgeler.",
            "Kod Geçiş Tablosu",
            ["Eski Kod", "Yeni Kod", "Belge", "Yöntem", "Açıklama"],
            kod_gecis_satirlari,
            [18, 18, 42, 14, 48],
        )
        _rapor_yaz(
            gecici / rapor_gozden_rel,
            profil,
            "Gözden Geçirilecekler",
            "Birleştirme sonrası elle kontrol edilmesi gereken atıflar, resimler, PDF'ler ve eksikler.",
            "Gözden Geçirilecekler",
            ["Kategori", "Belge", "Yer", "Kod", "Açıklama"],
            gozden_satirlari,
            [24, 38, 24, 16, 52],
        )

        # 7. Atomik taşıma: dolu çıktıya asla yazılmaz
        if cikti_yol.exists():
            if any(cikti_yol.iterdir()):
                raise ValueError("çıktı klasörü boş değil; üzerine yazılmaz")
            cikti_yol.rmdir()
        os.rename(str(gecici), str(cikti_yol))
        gecici = None
    finally:
        if gecici is not None and gecici.exists():
            shutil.rmtree(gecici, ignore_errors=True)

    return {
        "belgeler": belgeler_cikti,
        "elle": elle_listesi,
        "eksik": eksik_listesi,
    }
