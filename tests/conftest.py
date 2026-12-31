#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test fiksturleri ve ortak yol kurulumu."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parent.parent
ORTAK_SCRIPTS = KOK / "_ortak" / "scripts"

for yol in (str(KOK), str(ORTAK_SCRIPTS)):
    if yol not in sys.path:
        sys.path.insert(0, yol)

from ys_docx import Kimlik, standart_belge


@pytest.fixture
def ornek_set(tmp_path: Path) -> str:
    """Mevcut ys_docx.standart_belge ile iki ornek .docx uretir."""
    k1 = Kimlik(
        kurulus="KuzeyBulut Yazılım Teknolojileri A.Ş.",
        ad="Bilgi Güvenliği Politikası",
        kod="YS-BG-PL-01",
        sistem="BGYS",
        standart="ISO/IEC 27001:2022",
        revizyon="00",
        tarih="2026-12-05",
        hazirlayan="Bilgi Güvenliği Sorumlusu",
        kontrol_eden="Teknoloji Direktörü",
        onaylayan="Genel Müdür",
    )
    d1 = standart_belge(
        k1,
        [
            ("h1", "1. Amaç"),
            ("p", "Bu politika kuruluşun bilgi varlıklarını korumaya yönelik ilkeleri belirler."),
            ("h1", "2. Kapsam"),
            ("p", "İstanbul Ataşehir ofisindeki tüm çalışanlar ve bilgi sistemleri kapsam içindedir."),
            ("h1", "3. Sorumluluklar"),
            ("p", "Genel Müdür politikayı yılda en az bir kez gözden geçirir."),
        ],
    )
    d1.kaydet(str(tmp_path / k1.dosya_adi()))

    k2 = Kimlik(
        kurulus="KuzeyBulut Yazılım Teknolojileri A.Ş.",
        ad="Doküman Kontrol",
        kod="YS-BG-PR-01",
        sistem="BGYS",
        standart="ISO/IEC 27001:2022",
        revizyon="00",
        tarih="2026-12-05",
        hazirlayan="Bilgi Güvenliği Sorumlusu",
        kontrol_eden="Teknoloji Direktörü",
        onaylayan="Genel Müdür",
    )
    d2 = standart_belge(
        k2,
        [
            ("h1", "1. Amaç"),
            ("p", "Bu prosedür kontrollü dokümanların hazırlanması, onayı ve yayın kurallarını belirler."),
            ("h1", "2. Kapsam"),
            ("p", "YS-BG-PL-01 dahil tüm kontrollü yönetim sistemi dokümanları bu prosedüre tabidir."),
        ],
    )
    d2.kaydet(str(tmp_path / k2.dosya_adi()))

    return str(tmp_path)


def surec_kartlari_yaz(kok: Path, profil: dict) -> None:
    """Profildeki surec dizini icin surec.ornek.json'dan gecerli kartlar yazar."""
    klasor = Path(kok) / "00_HAFIZA" / "surecler"
    klasor.mkdir(parents=True, exist_ok=True)
    std = profil["standartlar"][0]["kod"]
    for kayit in profil.get("surecler") or []:
        s = json.loads((ORTAK_SCRIPTS / "surec.ornek.json").read_text(encoding="utf-8"))
        s.update(kayit, onceki=[], sonraki=[])
        s["standart"] = [{"std": std, "maddeler": ["8.1"], "nasil": "Kayıtla yürür."}]
        for i, k in enumerate(s["kpi"], start=1):
            k["no"] = f"KPI-{kayit['no'][3:]}-{i}"
        (klasor / f"{kayit['no']}.json").write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")


# ---------------------------------------------------------------- motor v3
import os
import struct
import zlib

from docx import Document as _Document
from docx.oxml.ns import qn as _qn


def png(klasor, genislik: int, yukseklik: int, ad: str = "logo.png") -> str:
    """Bagimliliksiz, gecerli bir gri PNG yazar."""
    def parca(tip: bytes, veri: bytes) -> bytes:
        govde = tip + veri
        return struct.pack(">I", len(veri)) + govde + struct.pack(">I", zlib.crc32(govde) & 0xFFFFFFFF)

    ham = b"".join(b"\x00" + b"\x80" * genislik for _ in range(yukseklik))
    veri = (b"\x89PNG\r\n\x1a\n"
            + parca(b"IHDR", struct.pack(">IIBBBBB", genislik, yukseklik, 8, 0, 0, 0, 0))
            + parca(b"IDAT", zlib.compress(ham))
            + parca(b"IEND", b""))
    yol = os.path.join(str(klasor), ad)
    with open(yol, "wb") as f:
        f.write(veri)
    return yol


def _kimlik(kod="YS-BG-PR-01", ad="Doküman Kontrol") -> Kimlik:
    return Kimlik(kurulus="KuzeyBulut Yazılım Teknolojileri A.Ş.", ad=ad, kod=kod,
                  sistem="BGYS", standart="ISO/IEC 27001:2022", revizyon="00",
                  tarih="2026-12-05", hazirlayan="Bilgi Güvenliği Sorumlusu",
                  kontrol_eden="Teknoloji Direktörü", onaylayan="Genel Müdür")


def belge_nesnesi(kimlik=None, svg_olustur=False, **kw):
    """standart_belge ile uretilen YSBelge (kaydedilmeden)."""
    kimlik = kimlik or _kimlik()
    if svg_olustur and kw.get("logo"):
        Path(kw["logo"]).write_text("<svg xmlns='http://www.w3.org/2000/svg'/>", encoding="utf-8")
    bolumler = [("h1", "1. Amaç"), ("p", "Bu prosedür kontrollü dokümanları düzenler.")]
    bolumler += [("tablo", (["Rol", "Sorumluluk"], [["Genel Müdür", "Kaynak sağlar"],
                                                    ["Sorumlu", "Sistemi işletir"]]))]
    return standart_belge(kimlik, bolumler, **kw)


def belge(**kw):
    """Uretilip kaydedilen ve python-docx ile geri acilan belge."""
    import tempfile
    d = belge_nesnesi(**kw)
    with tempfile.TemporaryDirectory() as tmp:
        yol = d.kaydet(os.path.join(tmp, "b.docx"))
        return _Document(yol)


def belge_kaydet(klasor, kod="YS-BG-PR-01", ad="Doküman Kontrol", **kw) -> str:
    d = belge_nesnesi(_kimlik(kod, ad), **kw)
    return d.kaydet(os.path.join(str(klasor), d.k.dosya_adi()))


def toplam_genislik_cm(tablo) -> float:
    grid = tablo._tbl.tblGrid
    return sum(int(g.get(_qn("w:w"))) for g in grid) / 567.0


def tr_has(satir, etiket: str) -> bool:
    trPr = satir._tr.trPr
    return trPr is not None and trPr.find(_qn(etiket)) is not None


def styles_xml(doc) -> str:
    from lxml import etree
    return etree.tostring(doc.styles.element, encoding="unicode")


def settings_xml(doc) -> str:
    from lxml import etree
    return etree.tostring(doc.settings.element, encoding="unicode")


def heading_texts(doc) -> list:
    return [p.text for p in doc.paragraphs if p.style.name.startswith("Heading")]


def onay_tablosu(doc):
    for t in doc.tables:
        if t.rows[0].cells[1].text == "Hazırlayan":
            return t
    raise AssertionError("onay tablosu yok")


def antet_logo_cm(doc) -> tuple:
    hdr = doc.sections[0].header._element
    ext = hdr.xpath(".//wp:extent")[0]
    return int(ext.get("cx")) / 360000.0, int(ext.get("cy")) / 360000.0
