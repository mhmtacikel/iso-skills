#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ys_sablon.py — firma sablonu isleme: tema cikarma, antet yer tutuculari, unvan denetimi.
ys_docx.py icinden kullanilir; tek basina calistirilmaz."""
from __future__ import annotations

import re

from docx import Document
from docx.oxml.ns import qn

XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"
YER_TUTUCU_RE = re.compile(r"\{\{\s*([A-Z_]+)\s*\}\}")
UNVAN_RE = re.compile(r"[^\n|]*?(?:A\.\s?Ş\.|Ltd\.\s?Şti\.)")


def sablon_temasi(sablon_yolu: str) -> dict:
    """Sablondan Normal fontu, Heading 1 rengi/fontu ve sayfa olcusunu okur.
    -> {"govde_font", "baslik_font", "ana_renk", "sayfa": {...}} (okunamayan anahtar eksik kalmaz;
    varsayilan Calibri / 1F4E79 gelir)."""
    doc = Document(sablon_yolu)
    govde = None
    try:
        govde = doc.styles["Normal"].font.name
    except KeyError:
        pass
    if not govde:   # docDefaults'taki rFonts
        rf = doc.styles.element.find(".//" + qn("w:rPrDefault") + "/" + qn("w:rPr") + "/" + qn("w:rFonts"))
        if rf is not None:
            govde = rf.get(qn("w:ascii"))
    baslik, renk = None, None
    try:
        h1 = doc.styles["Heading 1"]
        baslik = h1.font.name
        if h1.font.color is not None and h1.font.color.rgb is not None:
            renk = str(h1.font.color.rgb)
    except KeyError:
        pass
    s = doc.sections[0]
    return {
        "govde_font": govde or "Calibri",
        "baslik_font": baslik or govde or "Calibri",
        "ana_renk": renk or "1F4E79",
        "sayfa": {"en": round(s.page_width.cm, 2), "boy": round(s.page_height.cm, 2),
                  "sol": round(s.left_margin.cm, 2), "sag": round(s.right_margin.cm, 2),
                  "ust": round(s.top_margin.cm, 2), "alt": round(s.bottom_margin.cm, 2)},
    }


def antet_parcalari(doc):
    """Bagli olmayan tum ust bilgi parcalarini (varsayilan/ilk/cift) dondurur."""
    for s in doc.sections:
        for p in (s.header, s.first_page_header, s.even_page_header):
            if not p.is_linked_to_previous:
                yield p


def antet_metni(doc) -> str:
    return "\n".join("".join(t.text or "" for t in p.iter(qn("w:t")))
                     for h in antet_parcalari(doc) for p in h._element.iter(qn("w:p")))


def yer_tutucu_doldur(doc, degerler: dict) -> bool:
    """Antet parcalarindaki {{ANAHTAR}} yer tutucularini doldurur (run'lara bolunmus olsa da).
    Bilinmeyen anahtarlar bos birakilir. En az bir yer tutucu bulunduysa True."""
    bulundu = False
    for h in antet_parcalari(doc):
        for p in h._element.iter(qn("w:p")):
            ts = list(p.iter(qn("w:t")))
            tam = "".join(t.text or "" for t in ts)
            if "{{" not in tam or not YER_TUTUCU_RE.search(tam):
                continue
            bulundu = True
            yeni = YER_TUTUCU_RE.sub(lambda m: str(degerler.get(m.group(1), "")), tam)
            ts[0].text = yeni
            ts[0].set(XML_SPACE, "preserve")
            for t in ts[1:]:
                t.text = ""
    return bulundu


def yabanci_unvan(doc, kurulus: str) -> list[str]:
    """Antette kimlik.kurulus disinda kalan unvan kalibi (A.S. / Ltd. Sti.) iceren metinler."""
    bulunan = []
    for satir in antet_metni(doc).splitlines():
        for m in UNVAN_RE.finditer(satir):
            metin = m.group(0).strip()
            if metin and kurulus.strip() not in metin and metin not in kurulus:
                bulunan.append(metin)
    return bulunan
