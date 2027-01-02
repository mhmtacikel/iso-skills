#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ys_docx.py — Yonetim sistemi dokumanlari icin Word uretim motoru.

Neden var: her politika/prosedur/plan ayni kurumsal kiyafeti giymeli. Denetci
bir dokumani acip kapak, antet, dokuman kodu, revizyon tablosu ve onay blogunu
ayni yerde bulamazsa "dokuman kontrolu" (7.5.3) maddesinden bulgu yazar. Bu
motor o iskeleti tek yerden uretir; icerigi sen yazarsin.

Kullanim:
    from ys_docx import YSBelge, Kimlik

    k = Kimlik(kurulus="ACME A.S.", sistem="BGYS", standart="ISO/IEC 27001:2022",
               ad="Bilgi Guvenligi Politikasi", kod="YS-BG-PL-01", revizyon="00",
               tarih="2026-08-11", hazirlayan="BG Yoneticisi",
               kontrol_eden="Kalite Yoneticisi", onaylayan="Genel Mudur",
               gizlilik="İç Kullanım")

    d = YSBelge(k, sablon="/yol/kurumsal.docx", logo="/yol/logo.png")
    d.kapak()
    d.revizyon_tablosu([("00", "2026-08-11", "İlk yayın", "BG Yoneticisi")])
    d.icindekiler()
    d.h1("1. Amac"); d.p("...")
    d.tablo(["Rol", "Sorumluluk"], [["Genel Mudur", "Kaynak saglar"]])
    d.onay_blogu()
    d.kaydet("/cikti/YS-BG-PL-01.docx")

Yol gosterici (K2): Kimlik(tur="yol_gosterici") verilirse kapakta ve antette
kod yerine "YOL GÖSTERİCİ" / "Doküman Türü | Yol Gösterici" yazilir, kapaktan
sonra "yönetim sistemi dokümanı değildir" notu otomatik eklenir ve
dosya_adi() kodsuz ad dondurur.

Turkce terim (K3): terim_cevir=True (varsayilan) iken h1/h2/h3/p/madde/tablo
metinleri TERIMLER sozlugunden gecer (SoA -> Uygulanabilirlik Beyanı ...).
Kesme isaretli ekli bicimler ("SoA'nin") ses uyumu bozulmasin diye otomatik
cevrilmez; tutarlilik_tarama.py bunlari raporlar. Ingilizce karsiliklar yalniz
tanimlar() tablosunda, cevrilmeden gorunur.

Sablon davranisi: `sablon` verilirse o dosya taban alinir, yani kurumsal
stiller/antet/renkler korunur ve eksik stiller uzerine eklenir. Verilmezse
asagidaki varsayilan kurumsal kimlik uygulanir.
"""

from __future__ import annotations

import copy
import json
import math
import os
import re
import warnings
from dataclasses import dataclass, field, replace
from typing import Iterable, Sequence
from urllib.parse import quote

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor, Twips

import surec as surec_tanimi
import ys_dil
from hafiza import kod_coz
from ys_sablon import sablon_temasi, yabanci_unvan, yer_tutucu_doldur  # noqa: F401

MOTOR_SURUM = "4.6.0"   # _ortak/scripts kaynagindan senkronlanir; elle degistirme
SAYFA = {"en": 21.0, "boy": 29.7, "sol": 2.2, "sag": 2.0, "ust": 2.5, "alt": 2.0}   # cm, A4
GENISLIK_CM = 16.8      # kullanilabilir metin genisligi = 21.0 - 2.2 - 2.0
ANTET_LOGO_CM = (2.8, 1.3)
KAPAK_LOGO_CM = (6.0, 2.2)


def _profilleri_yukle() -> dict:
    yol = os.path.join(os.path.dirname(os.path.abspath(__file__)), "iskeletler.json")
    with open(yol, encoding="utf-8") as f:
        return json.load(f)["profiller"]


def _iskeletler() -> dict:
    yol = os.path.join(os.path.dirname(os.path.abspath(__file__)), "iskeletler.json")
    with open(yol, encoding="utf-8") as f:
        return json.load(f)

# K3 — basliklarda ve govdede Ingilizce kisaltma yerine kullanilacak Turkce
# karsiliklar. Uzun ifadeler once denenir.
TERIMLER = {
    "Statement of Applicability": "Uygulanabilirlik Beyanı",
    "Business Impact Analysis": "İş Etki Analizi",
    "SoA": "Uygulanabilirlik Beyanı",
    "DPIA": "Gizlilik Etki Değerlendirmesi",
    "PII": "kişisel veri",
    "BIA": "İş Etki Analizi",
    "SLA": "Hizmet Düzeyi Anlaşması",
    "OLA": "Operasyonel Düzey Anlaşması",
    "CMDB": "Konfigürasyon Yönetim Veri Tabanı",
    "RTO": "Kurtarma Süresi Hedefi",
    "RPO": "Kurtarma Noktası Hedefi",
    "MTPD": "Azami Tolere Edilebilir Kesinti Süresi",
    "AIMS": "Yapay Zekâ Yönetim Sistemi",
    "DLP": "Veri Sızıntısı Önleme sistemi",
    "SIEM": "Güvenlik Olay ve Kayıt Yönetim sistemi",
    "CCTV": "kapalı devre kamera",
    "MFA": "çok faktörlü kimlik doğrulama",
    "SOC": "Güvenlik Operasyon Merkezi",
    "IVR": "sesli yanıt sistemi",
}


def _derle(sozluk: dict):
    anahtar = sorted(sozluk, key=len, reverse=True)
    # Kisaltmadan once/sonra harf veya kesme isareti varsa (SoA'nin) dokunma.
    return re.compile(r"(?<![\w'’])(" + "|".join(re.escape(k) for k in anahtar) + r")(?![\w'’])")


_TERIM_RE = _derle(TERIMLER)


def tr(metin, sozluk: dict | None = None) -> str:
    """K3: metindeki Ingilizce kisaltmalari Turkce karsiligina cevirir.
    sozluk: kurulusa ozgu ek terimler (once uygulanir)."""
    if metin is None:
        return ""
    metin = str(metin)
    if sozluk:
        metin = _derle(sozluk).sub(lambda m: sozluk[m.group(1)], metin)
    return _TERIM_RE.sub(lambda m: TERIMLER[m.group(1)], metin)


YOL_GOSTERICI_NOTU = ("Bu dosya yönetim sistemi dokümanı değildir; doküman kontrolüne "
                      "tabi değildir ve Geçerli Doküman Listesi'ne girmez. Belgelendirme "
                      "denetimine hazırlık süresince iş ilerledikçe güncellenir.")

# --------------------------------------------------------------------------
# Kurumsal varsayilanlar. Kullanicinin sablonu yoksa devreye girer.
# --------------------------------------------------------------------------
VARSAYILAN_TEMA = {
    "govde_font": "Calibri",
    "baslik_font": "Calibri",
    "govde_punto": 10.5,
    "ana_renk": "1F4E79",     # koyu lacivert - basliklar ve tablo basligi
    "vurgu_renk": "2E74B5",   # orta mavi - alt basliklar
    "gri": "595959",
    "acik_gri": "D9D9D9",
    "zemin": "F2F6FA",        # tablo seridi
    "tablo_seritli": True,
}


@dataclass
class Kimlik:
    """Her dokumanin kapaginda, antetinde ve onay blogunda tekrar eden kimlik."""

    kurulus: str
    ad: str
    kod: str
    sistem: str = ""              # BGYS / ISYS / HYYS / YZYS
    standart: str = ""            # ISO/IEC 27001:2022 vb.
    revizyon: str = "00"
    tarih: str = ""
    hazirlayan: str = ""
    kontrol_eden: str = ""
    onaylayan: str = ""
    gizlilik: str = "İç Kullanım"
    kapsam_notu: str = ""
    ek_alanlar: dict = field(default_factory=dict)
    tur: str = "kodlu"            # "kodlu" | "yol_gosterici" (K2)
    durum: str = "Taslak"
    sahip_rol: str = ""           # dokuman sahibi ROL (kisi adi degil)
    gozden_gecirme: str = "Yıllık"
    erisim_grubu: str = ""
    saklama_suresi: str = ""
    standart_maddeleri: list = field(default_factory=list)
    dil: str = "tr"               # "tr" | "en"
    onay_gerekcesi: str = ""      # hazirlayan ile onaylayan ayni rolse nedeni
    esas_dil: str = ""            # iki dil birlikte uretiliyorsa gecerli olan surum

    def yerel(self) -> "Kimlik":
        """Standart alan degerlerini (Taslak, Yıllık, BGYS ...) belge diline cevirir."""
        return replace(self, **{a: ys_dil.deger(getattr(self, a), self.dil) for a in
                                ("sistem", "gizlilik", "durum", "gozden_gecirme", "erisim_grubu")})

    @property
    def tur_kodu(self) -> str:
        """Koddaki tur: 'YS-BG-PR-03' -> 'PR' (eski bicimler dahil); cozulemezse ''."""
        cozum = kod_coz(self.kod)
        if cozum:
            return cozum["tur"]
        parca = (self.kod or "").split("-")
        if len(parca) < 3:
            return ""
        seg = tr_upper(parca[1].strip())
        return seg if re.fullmatch(r"[A-ZÇĞİÖŞÜ]+", seg) else ""

    @property
    def yol_gosterici(self) -> bool:
        return self.tur == "yol_gosterici"

    def kod_etiketi(self) -> tuple:
        """Kodlu -> ("Doküman No", kod); yol gösterici -> ("Doküman Türü", "Yol Gösterici")."""
        ikili = ("Doküman Türü", "Yol Gösterici") if self.yol_gosterici else ("Doküman No", None)
        return (ys_dil.etiket(ikili[0], self.dil),
                ys_dil.etiket(ikili[1], self.dil) if ikili[1] else self.kod)

    def dosya_adi(self, uzanti: str = ".docx") -> str:
        """Kodlu: 'KOD Ad.docx'; yol gösterici: 'Ad.docx'. Yasak karakterler '-' olur.
        İngilizce belgede adın önüne 'EN' gelir: 'YS-PR-01 EN Risk Management.docx'."""
        ad = self.ad if self.dil == "tr" else f"{self.dil.upper()} {self.ad}"
        if not self.yol_gosterici and self.kod:
            ad = f"{self.kod} {ad}"
        return re.sub(r'[<>:"/\\|?*]', "-", ad).strip() + uzanti


def tr_upper(metin) -> str:
    """Türkçe büyük harf: i→İ, ı→I. str.upper() 'BILGI' üretir; bunu kullan."""
    return str(metin).replace("i", "İ").replace("ı", "I").upper()


def tr_lower(metin) -> str:
    return str(metin).replace("I", "ı").replace("İ", "i").lower()


def profil_sec(kimlik: Kimlik) -> str:
    """Belge profili: yol gosterici -> 'yol_gosterici'; yoksa tur kodundan iskeletler.json;
    bilinmeyen -> 'kapakli'."""
    if kimlik.yol_gosterici:
        return "yol_gosterici"
    kayit = _iskeletler().get(kimlik.tur_kodu)
    if isinstance(kayit, dict) and kayit.get("profil") in _iskeletler()["profiller"]:
        return kayit["profil"]
    return "kapakli"


def _hex(v: str) -> RGBColor:
    return RGBColor.from_string(v.upper().lstrip("#"))


def _shade(cell, renk: str) -> None:
    """Hucreye dolgu rengi verir (python-docx'te dogrudan API yok)."""
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), renk.upper().lstrip("#"))
    tcPr.append(shd)


def _kenarlik(tablo, renk: str = "BFBFBF", kalinlik: int = 6) -> None:
    tbl = tablo._tbl
    tblPr = tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for kenar in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{kenar}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), str(kalinlik))
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), renk.upper().lstrip("#"))
        borders.append(el)
    _tblpr_ekle(tblPr, borders)


def _alan(paragraf, kod: str):
    """Word alan kodu ekler (SAYFA, NUMSAYFA, TOC ...)."""
    r = paragraf.add_run()
    b = OxmlElement("w:fldChar"); b.set(qn("w:fldCharType"), "begin")
    t = OxmlElement("w:instrText"); t.set(qn("xml:space"), "preserve"); t.text = kod
    s = OxmlElement("w:fldChar"); s.set(qn("w:fldCharType"), "separate")
    e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end")
    for el in (b, t, s, e):
        r._r.append(el)
    return r


def logo_sigdir(run, yol: str, max_gen_cm: float, max_yuk_cm: float,
                alt_metin: str = "Kuruluş logosu") -> None:
    """Logoyu orani koruyarak max_gen x max_yuk kutusuna sigdirir (buyutmez) ve
    erisilebilirlik icin alt metni (wp:docPr/@descr) yazar. SVG desteklenmez."""
    if str(yol).lower().endswith(".svg"):
        raise ValueError("SVG desteklenmiyor; PNG verin")
    sekil = run.add_picture(yol)
    oran = min(1.0, Cm(max_gen_cm) / sekil.width, Cm(max_yuk_cm) / sekil.height)
    sekil.width = int(sekil.width * oran)
    sekil.height = int(sekil.height * oran)
    sekil._inline.docPr.set("descr", alt_metin)


_TBLPR_SIRA = ("tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize",
               "tblStyleColBandSize", "tblW", "jc", "tblCellSpacing", "tblInd", "tblBorders",
               "shd", "tblLayout", "tblCellMar", "tblLook")


def _tblpr_ekle(tblPr, el) -> None:
    """tblPr alt ogesini sema sirasina uygun yere koyar (varsa eskisini degistirir)."""
    ad = el.tag.split("}")[1]
    for eski in tblPr.findall(qn(f"w:{ad}")):
        tblPr.remove(eski)
    sonrakiler = _TBLPR_SIRA[_TBLPR_SIRA.index(ad) + 1:]
    for cocuk in tblPr:
        if cocuk.tag.split("}")[1] in sonrakiler:
            cocuk.addprevious(el)
            return
    tblPr.append(el)


def _tablo_bicim(tablo, baslik_satiri: bool = True, genislikler: Sequence[float] | None = None) -> None:
    """Ortak tablo kurallari: hucre dolgusu, bolunmez satir, tekrar eden baslik, sabit genislik."""
    mar = OxmlElement("w:tblCellMar")
    for kenar, deger in (("top", 60), ("left", 100), ("bottom", 60), ("right", 100)):
        e = OxmlElement(f"w:{kenar}")
        e.set(qn("w:w"), str(deger))
        e.set(qn("w:type"), "dxa")
        mar.append(e)
    _tblpr_ekle(tablo._tbl.tblPr, mar)
    for i, satir in enumerate(tablo.rows):
        trPr = satir._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        if i == 0 and baslik_satiri:
            trPr.append(OxmlElement("w:tblHeader"))
    n = len(tablo.columns)
    if genislikler is None:
        genislikler = [GENISLIK_CM / n] * n
    toplam = sum(genislikler)
    if toplam > GENISLIK_CM:
        genislikler = [g * GENISLIK_CM / toplam for g in genislikler]
    # LibreOffice hucre genisligini degil tablo izgarasini (gridCol) okur.
    tablo.autofit = False
    for i, g in enumerate(genislikler[:n]):
        tablo.columns[i].width = Cm(g)
        for satir in tablo.rows:
            satir.cells[i].width = Cm(g)


class YSBelge:
    """Tek bir yonetim sistemi dokumani."""

    def __init__(self, kimlik: Kimlik, sablon: str | None = None,
                 logo: str | None = None, tema: dict | None = None,
                 profil: str = "kapakli", sablon_modu: str = "karma",
                 terim_cevir: bool = True, sozluk: dict | None = None,
                 antet: str | None = None):
        """profil: iskeletler.json "profiller" anahtarlarindan biri (kapakli, tek_sayfa,
        saha, talimat, surec_karti, yol_gosterici, hukuki); kapak/icindekiler/onay/ilk sayfa anteti davranisini belirler.
        antet: v2 uyumu icin kabul edilir, yok sayilir (tek antet turu var)."""
        if antet is not None:
            warnings.warn("antet parametresi kaldirildi; tek antet turu kullanilir",
                          DeprecationWarning, stacklevel=2)
        profiller = _profilleri_yukle()
        if profil not in profiller:
            raise ValueError(f"Bilinmeyen profil: {profil!r} ({', '.join(profiller)})")
        logo_yol = os.fspath(logo).strip() if logo is not None else ""
        sablon_yol = os.fspath(sablon).strip() if sablon is not None else ""
        if logo_yol and logo_yol.lower().endswith(".svg"):
            raise ValueError("SVG desteklenmiyor; PNG verin")
        if logo_yol and not os.path.isfile(logo_yol):
            raise FileNotFoundError(f"Logo dosyası bulunamadı: {logo_yol}")
        if sablon_yol and not os.path.isfile(sablon_yol):
            raise FileNotFoundError(f"Şablon dosyası bulunamadı: {sablon_yol}")
        self.dil = kimlik.dil
        self.k = kimlik.yerel()
        self.profil = profil
        self.profil_ayar = profiller[profil]
        if sablon_modu not in ("karma", "birebir"):
            raise ValueError(f"Bilinmeyen sablon_modu: {sablon_modu!r} (karma, birebir)")
        self.sablon_modu = sablon_modu
        self.uyarilar: list[str] = []
        self.kontrol_gerekli = False    # sablon anteti yer tutucusuz: govdede kontrol tablosu
        self.terim_cevir = terim_cevir and self.dil == "tr"
        self.sozluk = sozluk or {}
        self.logo = logo_yol or None
        self.sablon_kullanildi = bool(sablon_yol)
        sablon_tema = {}
        if self.sablon_kullanildi:
            st = sablon_temasi(sablon_yol)
            sablon_tema = {a: st[a] for a in ("govde_font", "baslik_font", "ana_renk")}
        self.tema = {**VARSAYILAN_TEMA, **sablon_tema, **(tema or {})}
        self.birebir = self.sablon_kullanildi and sablon_modu == "birebir"

        if self.sablon_kullanildi:
            self.doc = Document(sablon_yol)
            self._sablonu_temizle()
        else:
            self.doc = Document()
        self._sayfa_duzeni()

        if not self.birebir:
            self._stilleri_kur()
        self._antet_altbilgi()
        self._belge_ozellikleri()

    #: birebir modda YS stilleri kurulmaz; sablondaki yerlesik stile dusulur.
    _BIREBIR_STIL = {"YS Sabit Baslik": "Heading 2"}

    def _s(self, ad: str) -> str:
        """YS stil adi -> belgede gecerli stil adi (birebir modda Normal'e duser)."""
        if not self.birebir:
            return ad
        return self._BIREBIR_STIL.get(ad, "Normal")

    def _e(self, anahtar: str) -> str:
        """Sabit etiketin belge dilindeki karsiligi (dil.json)."""
        return ys_dil.etiket(anahtar, self.dil)

    def _t(self, metin) -> str:
        if not self.terim_cevir:
            return "" if metin is None else str(metin)
        return tr(metin, self.sozluk)

    # ---------------------------------------------------------------- kurulum
    def _sablonu_temizle(self) -> None:
        """Sablondaki ornek govde metnini siler, stilleri ve bolum ayarlarini birakir."""
        body = self.doc.element.body
        for child in list(body):
            if child.tag == qn("w:sectPr"):
                continue
            body.remove(child)

    def _sayfa_duzeni(self) -> None:
        """Sablon yoksa A4 ve kenar bosluklari uygulanir. Sablon varsa olcusune
        dokunulmaz; A4 degilse uyarilar listesine not dusulur."""
        for s in self.doc.sections:
            if self.sablon_kullanildi:
                if (abs(s.page_width.cm - SAYFA["en"]) > 0.1
                        or abs(s.page_height.cm - SAYFA["boy"]) > 0.1):
                    self.uyarilar.append(
                        f"Sablon sayfasi A4 degil ({s.page_width.cm:.1f}x{s.page_height.cm:.1f} cm); "
                        "olcusu korundu.")
                continue
            s.page_width = Cm(SAYFA["en"])
            s.page_height = Cm(SAYFA["boy"])
            s.top_margin = Cm(SAYFA["ust"])
            s.bottom_margin = Cm(SAYFA["alt"])
            s.left_margin = Cm(SAYFA["sol"])
            s.right_margin = Cm(SAYFA["sag"])
            s.header_distance = Cm(1.0)
            s.footer_distance = Cm(0.8)

    def _stil(self, ad: str, temel: str = "Normal"):
        """Stili bulur, yoksa olusturur. Sablondaki ayni adli stili EZMEZ."""
        try:
            return self.doc.styles[ad], False
        except KeyError:
            from docx.enum.style import WD_STYLE_TYPE
            st = self.doc.styles.add_style(ad, WD_STYLE_TYPE.PARAGRAPH)
            st.base_style = self.doc.styles[temel]
            return st, True

    @staticmethod
    def _font_yaz(stil, ad: str) -> None:
        """w:rFonts dort niteligini yazar; tema font niteliklerini siler (yoksa tema kazanir)."""
        rf = stil.element.get_or_add_rPr().get_or_add_rFonts()
        for nitelik in list(rf.attrib):
            if nitelik.lower().endswith("theme"):
                del rf.attrib[nitelik]
        for nitelik in ("ascii", "hAnsi", "eastAsia", "cs"):
            rf.set(qn(f"w:{nitelik}"), ad)

    def _dil_yaz(self, rPr) -> None:
        for eski in rPr.findall(qn("w:lang")):
            rPr.remove(eski)
        lang = OxmlElement("w:lang")
        lang.set(qn("w:val"), ys_dil.BELGE_DILI[self.dil])
        lang.set(qn("w:eastAsia"), ys_dil.BELGE_DILI[self.dil])
        rPr.append(lang)

    def _stilleri_kur(self) -> None:
        t = self.tema

        varsayilan = self.doc.styles.element.find(qn("w:docDefaults"))
        if varsayilan is not None:
            rpr_def = varsayilan.find(qn("w:rPrDefault"))
            if rpr_def is not None and rpr_def.find(qn("w:rPr")) is not None:
                self._dil_yaz(rpr_def.find(qn("w:rPr")))

        normal = self.doc.styles["Normal"]
        if not self.sablon_kullanildi:
            normal.font.size = Pt(t["govde_punto"])
            self._font_yaz(normal, t["govde_font"])
        self._dil_yaz(normal.element.get_or_add_rPr())
        normal.paragraph_format.space_after = Pt(6)
        normal.paragraph_format.line_spacing = 1.15

        # Baslik seviyeleri - sablonda varsa dokunmuyoruz, yoksa kuruyoruz.
        seviyeler = [
            ("Heading 1", 15, True, t["ana_renk"], 14, 6),
            ("Heading 2", 12.5, True, t["vurgu_renk"], 10, 4),
            ("Heading 3", 11, True, t["gri"], 8, 3),
        ]
        for ad, punto, kalin, renk, once, sonra in seviyeler:
            try:
                st = self.doc.styles[ad]
            except KeyError:
                continue
            if self.sablon_kullanildi:
                continue
            self._font_yaz(st, t["baslik_font"])
            st.font.size = Pt(punto)
            st.font.bold = kalin
            st.font.color.rgb = _hex(renk)
            st.paragraph_format.space_before = Pt(once)
            st.paragraph_format.space_after = Pt(sonra)
            st.paragraph_format.keep_with_next = True

        ozel = {
            "YS Kapak Kurum": dict(size=13, bold=False, color=t["gri"], align="center", after=2),
            "YS Kapak Baslik": dict(size=26, bold=True, color=t["ana_renk"], align="center",
                                    after=6, before=24, font=t["baslik_font"]),
            "YS Kapak Alt": dict(size=12, bold=False, color=t["gri"], align="center", after=24),
            "YS Govde": dict(size=t["govde_punto"], bold=False, color="000000", align="justify", after=6),
            "YS Not": dict(size=9.5, bold=False, color=t["gri"], align="left", after=6, italic=True),
            "YS Tablo Basligi": dict(size=9.5, bold=True, color="FFFFFF", align="center", after=0, keep=True),
            "YS Tablo Govde": dict(size=9.5, bold=False, color="000000", align="left", after=0),
            "YS Sekil Yazisi": dict(size=9, bold=False, color=t["gri"], align="center", after=8, italic=True),
            # Heading 1 gorunumunde ama outlineLvl'siz: icindekiler/onay basliklari TOC'a girmez.
            "YS Sabit Baslik": dict(size=15, bold=True, color=t["ana_renk"], align="left",
                                    after=6, before=14, keep=True, font=t["baslik_font"]),
        }
        if self.profil == "hukuki":
            ozel.update({
                "YS Metin Basligi": dict(size=13, bold=True, color=t["ana_renk"], align="center", after=10, before=8,
                                         keep=True, font=t["baslik_font"]),
                "YS Fikra": dict(size=t["govde_punto"], bold=False, color="000000", align="justify", after=5),
                "YS Bent": dict(size=t["govde_punto"], bold=False, color="000000", align="justify", after=3),
            })
            if not self.sablon_kullanildi:
                self.doc.styles["Heading 1"].font.size = Pt(11.5)
        for ad, cfg in ozel.items():
            st, yeni = self._stil(ad)
            if not yeni:
                continue
            self._font_yaz(st, cfg.get("font", t["govde_font"]))
            st.font.size = Pt(cfg["size"])
            st.font.bold = cfg["bold"]
            st.font.italic = cfg.get("italic", False)
            st.font.color.rgb = _hex(cfg["color"])
            pf = st.paragraph_format
            pf.space_after = Pt(cfg["after"])
            pf.space_before = Pt(cfg.get("before", 0))
            pf.keep_with_next = cfg.get("keep", False)
            pf.alignment = {
                "center": WD_ALIGN_PARAGRAPH.CENTER,
                "left": WD_ALIGN_PARAGRAPH.LEFT,
                "justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
            }[cfg["align"]]

    def _belge_ozellikleri(self) -> None:
        k = self.k
        cp = self.doc.core_properties
        cp.title = k.ad
        cp.keywords = k.kod
        cp.subject = k.standart or k.sistem
        cp.author = k.hazirlayan or k.kurulus
        cp.language = ys_dil.BELGE_DILI[self.dil]
        ayarlar = self.doc.settings.element
        if ayarlar.find(qn("w:updateFields")) is None:
            uf = OxmlElement("w:updateFields")
            uf.set(qn("w:val"), "true")
            sonrakiler = {"hdrShapeDefaults", "footnotePr", "endnotePr", "compat", "docVars",
                          "rsids", "mathPr", "attachedSchema", "themeFontLang",
                          "clrSchemeMapping", "decimalSymbol", "listSeparator"}
            for cocuk in ayarlar:
                if cocuk.tag.split("}")[1] in sonrakiler:
                    cocuk.addprevious(uf)
                    break
            else:
                ayarlar.append(uf)

    def _antet_altbilgi(self) -> None:
        if self.sablon_kullanildi:
            # Kurumsal sablonun kendi anteti varsa ona dokunma; yalniz yer tutucular dolar.
            hdr = self.doc.sections[0].header
            gorsel_var = bool(hdr._element.xpath(".//*[local-name()='drawing' or local-name()='pict']"))
            if any(p.text.strip() for p in hdr.paragraphs) or hdr.tables or gorsel_var:
                k = self.k
                bulundu = yer_tutucu_doldur(self.doc, {
                    "DOK_KOD": k.kod_etiketi()[1], "DOK_AD": k.ad,
                    "REV_NO": k.revizyon, "TARIH": k.tarih, "GIZLILIK": k.gizlilik})
                if not self.birebir:
                    for unvan in yabanci_unvan(self.doc, k.kurulus):
                        self.uyarilar.append(
                            f"Sablon anteti '{unvan}' unvanini iceriyor; kimlik kurulusu "
                            f"'{k.kurulus}'. Antet korundu, kontrol edin.")
                    self.kontrol_gerekli = not bulundu
                return
            if self.birebir:
                return
        for s in self.doc.sections:
            if not self.profil_ayar["ilk_sayfa_antet"]:
                # Kapak sayfasi antetsiz/altbilgisiz: farkli ilk sayfa, bos birakilir.
                s.different_first_page_header_footer = True
                s.first_page_header.is_linked_to_previous = False
                s.first_page_footer.is_linked_to_previous = False
            self._antet(s.header)
            self._altbilgi(s.footer)

    def kontrol_tablosu(self) -> "YSBelge":
        """Sablon anteti yer tutucu icermiyorsa kimlik + metaveriyi govdede verir."""
        k = self.k
        self._sabit_baslik(self._e("Doküman Kontrol Tablosu"))
        satirlar = [[self._e("Doküman No"), k.kod_etiketi()[1]],
                    [self._e("Doküman Adı"), k.ad], [self._e("Rev. No"), k.revizyon],
                    [self._e("Tarih"), k.tarih], [self._e("Gizlilik"), k.gizlilik]]
        satirlar += [[a, b] for a, b in self._metaveri_satirlari()]
        self.tablo([self._e("Alan"), self._e("Değer")], satirlar, genislikler=[5.0, 11.8])
        return self

    def metaveri_seridi(self) -> "YSBelge":
        """tek_sayfa: baslik altinda tek satirlik metaveri tablosu (bos alanlar atlanir)."""
        k = self.k
        alanlar = [("Sahip", k.sahip_rol), ("Gözden Geçirme", k.gozden_gecirme),
                   ("Durum", k.durum), ("Erişim", k.erisim_grubu), ("Saklama", k.saklama_suresi)]
        alanlar = [(self._e(a), b) for a, b in alanlar if b]
        if alanlar:
            self.tablo([a for a, _ in alanlar], [[b for _, b in alanlar]])
        return self

    def _antet(self, hdr) -> None:
        """Tek antet: logo/kurulus | dokuman adi | dokuman no + revizyon."""
        k = self.k
        p0 = hdr.paragraphs[0]
        tbl = hdr.add_table(rows=2, cols=3, width=Cm(GENISLIK_CM))
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        sol = tbl.cell(0, 0).merge(tbl.cell(1, 0))
        if self.logo:
            logo_sigdir(sol.paragraphs[0].add_run(), self.logo, *ANTET_LOGO_CM)
            sol.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
        else:
            r = sol.paragraphs[0].add_run(k.kurulus)
            r.bold = True
            r.font.size = Pt(10)
            r.font.color.rgb = _hex(self.tema["ana_renk"])

        orta = tbl.cell(0, 1).merge(tbl.cell(1, 1))
        r = orta.paragraphs[0].add_run(k.ad)
        r.bold = True
        r.font.size = Pt(9.5)
        orta.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER

        ust = " | ".join(k.kod_etiketi()) if k.yol_gosterici else f"{self._e('Dok. No')}: {k.kod}"
        for hucre, metin in ((tbl.cell(0, 2), ust),
                             (tbl.cell(1, 2), f"{self._e('Rev.')} {k.revizyon} / {k.tarih}")):
            r = hucre.paragraphs[0].add_run(metin)
            r.font.size = Pt(8.5)
            r.font.color.rgb = _hex(self.tema["gri"])
            hucre.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT
        sol.vertical_alignment = orta.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        for hucre in (sol, orta, tbl.cell(0, 2), tbl.cell(1, 2)):
            for p in list(hucre.paragraphs):
                if len(hucre.paragraphs) > 1 and not p.runs:
                    p._p.getparent().remove(p._p)   # hucre birlestirmeden kalan bos paragraf
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.0
        _kenarlik(tbl, self.tema["acik_gri"], 4)
        _tablo_bicim(tbl, baslik_satiri=False, genislikler=[3.4, 8.6, 4.8])
        # Ust bilgi bolumu paragrafla bitmeli: bos paragraf tablonun ardina tasinir.
        tbl._tbl.addnext(p0._p)
        p0.paragraph_format.space_after = Pt(0)

    def _altbilgi(self, ftr) -> None:
        """Sol: gizlilik ve basili kopya uyarisi; sag: Sayfa X / Y. Onay bilgisi yazilmaz."""
        k = self.k
        p0 = ftr.paragraphs[0]
        ts = p0.paragraph_format.tab_stops
        for eski in (4680, 9360):   # Footer stilinin ortala/sagla duraklari
            ts.add_tab_stop(Twips(eski), WD_TAB_ALIGNMENT.CLEAR)
        ts.add_tab_stop(Cm(GENISLIK_CM), WD_TAB_ALIGNMENT.RIGHT)

        def run(metin: str):
            r = p0.add_run(metin)
            r.font.size = Pt(8)
            r.font.color.rgb = _hex(self.tema["gri"])
            return r

        # Imzalanan ve disari verilen hukuki metin kontrollu kopya degildir; uyari yazilmaz.
        uyari = f" | {self._e('Basılı kopya kontrolsüzdür')}" if self.profil_ayar.get("kopya_uyarisi", True) else ""
        run(f"{self._e('Gizlilik')}: {k.gizlilik}{uyari}\t{self._e('Sayfa')} ")
        _alan(p0, "PAGE").font.size = Pt(8)
        run(" / ")
        _alan(p0, "NUMPAGES").font.size = Pt(8)

    # ----------------------------------------------------------------- icerik
    def kapak(self, alt_baslik: str | None = None) -> "YSBelge":
        if self.logo:
            p = self.doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            logo_sigdir(p.add_run(), self.logo, *KAPAK_LOGO_CM)
        self.doc.add_paragraph(self.k.kurulus, style=self._s("YS Kapak Kurum"))
        if self.k.sistem:
            self.doc.add_paragraph(self.k.sistem, style=self._s("YS Kapak Kurum"))
        self.doc.add_paragraph(self.k.ad, style=self._s("YS Kapak Baslik"))
        if alt_baslik:
            self.doc.add_paragraph(alt_baslik, style=self._s("YS Kapak Alt"))
        elif self.k.standart:
            self.doc.add_paragraph(self.k.standart, style=self._s("YS Kapak Alt"))

        if self.k.yol_gosterici:
            self.doc.add_paragraph(self._e("YOL GÖSTERİCİ"), style=self._s("YS Kapak Alt"))
        satirlar = [
            self.k.kod_etiketi(),
            (self._e("Revizyon No"), self.k.revizyon),
            (self._e("Yayın / Revizyon Tarihi"), self.k.tarih),
            (self._e("Gizlilik Derecesi"), self.k.gizlilik),
        ]
        satirlar += self._metaveri_satirlari()
        satirlar += [(a, b) for a, b in self.k.ek_alanlar.items()]
        satirlar += self._onay_alanlari()
        self._tablo_oncesi()
        t = self.doc.add_table(rows=len(satirlar), cols=2)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, (etiket, deger) in enumerate(satirlar):
            sol, sag = t.cell(i, 0), t.cell(i, 1)
            sol.paragraphs[0].style = self.doc.styles[self._s("YS Tablo Govde")]
            sol.paragraphs[0].add_run(etiket).bold = True
            sag.paragraphs[0].style = self.doc.styles[self._s("YS Tablo Govde")]
            sag.paragraphs[0].add_run(str(deger))
        _kenarlik(t, self.tema["acik_gri"])
        _tablo_bicim(t, baslik_satiri=False, genislikler=[6.0, 8.0])
        if self.k.yol_gosterici:
            self.doc.add_paragraph("", style=self._s("YS Govde"))
            self.not_kutusu(self._e(YOL_GOSTERICI_NOTU))
        self.sayfa_sonu()
        return self

    def _metaveri_satirlari(self) -> list:
        k = self.k
        sat = [("Durum", k.durum), ("Doküman Sahibi (Rol)", k.sahip_rol),
               ("Gözden Geçirme", k.gozden_gecirme), ("Erişim Grubu", k.erisim_grubu),
               ("Saklama Süresi", k.saklama_suresi),
               ("Standart Maddeleri", _maddeleri_grupla(k.standart_maddeleri)),
               ("Esas Sürüm", self._e(ys_dil.DIL_ADI[k.esas_dil]) if k.esas_dil else "")]
        return [(self._e(a), b) for a, b in sat if b]

    def revizyon_tablosu(self, kayitlar: Sequence[Sequence[str]] | None = None) -> "YSBelge":
        """kayitlar: (rev_no, tarih, degisiklik, yapan) dortlusu."""
        self._sabit_baslik(self._e("Revizyon Geçmişi"))
        kayitlar = kayitlar or [(self.k.revizyon, self.k.tarih, self._e("İlk yayın"), self.k.hazirlayan)]
        self.tablo([self._e(x) for x in ("Rev. No", "Tarih", "Değişiklik Açıklaması", "Yapan")],
                   [list(x) for x in kayitlar], genislikler=[2.0, 2.6, 8.4, 3.0])
        return self

    def icindekiler(self, derinlik: int = 3) -> "YSBelge":
        self._sabit_baslik(self._e("İçindekiler"))
        p = self.doc.add_paragraph()
        _alan(p, f'TOC \\o "1-{derinlik}" \\h \\z \\u')
        self.not_kutusu(self._e(
            "İçindekiler alanını güncellemek için Word'de tümünü seçip F9 tuşuna basın "
            "(veya Başvurular > Tabloyu Güncelleştir)."))
        self.sayfa_sonu()
        return self

    def _sabit_baslik(self, metin: str) -> None:
        """Icindekiler/revizyon/onay basliklari: outlineLvl'siz, TOC'a girmez."""
        self.doc.add_paragraph(metin, style=self._s("YS Sabit Baslik"))

    def _tablo_oncesi(self) -> None:
        """Ardisik iki tablo Word'de birlesir; yalniz o durumda araya bos paragraf konur."""
        body = self.doc.element.body
        for el in reversed(body):
            if el.tag == qn("w:sectPr"):
                continue
            if el.tag == qn("w:tbl"):
                self.doc.add_paragraph("", style=self._s("YS Govde"))
            break

    def h1(self, metin: str) -> "YSBelge":
        self.doc.add_paragraph(self._t(metin), style="Heading 1")
        return self

    def _adim(self, metin: str) -> str:
        """Talimatta "1. ..." alt basligi bolum numarasiyla karismasin: "Adım 1: ..."."""
        if self.k.tur_kodu != "TL":
            return metin
        return re.sub(r"^(\d+)\.\s+", lambda m: f"{self._e('Adım')} {m[1]}: ", metin)

    def h2(self, metin: str) -> "YSBelge":
        self.doc.add_paragraph(self._t(self._adim(metin)), style="Heading 2")
        return self

    def h3(self, metin: str) -> "YSBelge":
        self.doc.add_paragraph(self._t(self._adim(metin)), style="Heading 3")
        return self

    def p(self, metin: str, stil: str = "YS Govde") -> "YSBelge":
        par = self.doc.add_paragraph(self._t(metin), style=self._s(stil))
        onceki = par._p.getprevious()
        if onceki is not None and onceki.tag == qn("w:tbl"):
            par.paragraph_format.space_before = Pt(6)   # tablo ile metin yapismasin
        return self

    def madde(self, ogeler: Iterable[str], numarali: bool = False, surdur: bool = False) -> "YSBelge":
        """Numarali liste 1'den baslar. Hemen onceki paragraf numarali maddeyse ayni liste surer;
        surdur: araya alt maddeler girmis listeye devam."""
        stil = "List Number" if numarali else "List Bullet"
        no = self._liste_no(surdur) if numarali else None
        for o in ogeler:
            p = self.doc.add_paragraph(self._t(o), style=stil)
            if no is not None:
                numPr = p._p.get_or_add_pPr().get_or_add_numPr()
                numPr.get_or_add_ilvl().val = 0
                numPr.get_or_add_numId().val = no
        return self

    def _liste_no(self, surdur: bool) -> int | None:
        """Surdurulecek listenin numId'si veya 1'den baslayan yeni liste; stil numarasizsa None."""
        stil = self.doc.styles["List Number"]
        pPr = stil.element.pPr
        if pPr is None or pPr.numPr is None or pPr.numPr.numId is None:
            return None
        for el in reversed(self.doc.element.body):
            if el.tag == qn("w:sectPr"):
                continue
            if el.tag == qn("w:p") and el.style == stil.style_id and el.pPr.numPr is not None:
                return el.pPr.numPr.numId.val
            if not surdur:
                break
        numbering = self.doc.part.numbering_part.element
        yeni = numbering.add_num(numbering.num_having_numId(pPr.numPr.numId.val).abstractNumId.val)
        yeni.add_lvlOverride(ilvl=0).add_startOverride(1)
        return yeni.numId

    def not_kutusu(self, metin: str) -> "YSBelge":
        self.doc.add_paragraph(f"{self._e('NOT')}: {self._t(metin)}", style=self._s("YS Not"))
        return self

    def doldurulacak(self, metin: str) -> "YSBelge":
        """Kuruluştan bilgi bekleyen alanlari gorunur birakir - denetim oncesi
        bunlarin hepsinin kapatilmis olmasi gerekir."""
        p = self.doc.add_paragraph(style=self._s("YS Govde"))
        r = p.add_run(f"{self._e('[DOLDURULACAK]')} {metin}")
        r.bold = True
        r.font.color.rgb = _hex("C00000")
        return self

    def tablo(self, basliklar: Sequence[str], satirlar: Sequence[Sequence],
              genislikler: Sequence[float] | None = None,
              baslik_rengi: str | None = None) -> "YSBelge":
        self._tablo_oncesi()
        t = self.doc.add_table(rows=1, cols=len(basliklar))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        renk = baslik_rengi or self.tema["ana_renk"]
        for i, b in enumerate(basliklar):
            c = t.cell(0, i)
            c.paragraphs[0].style = self.doc.styles[self._s("YS Tablo Basligi")]
            c.paragraphs[0].add_run(self._t(b))
            _shade(c, renk)
        for j, satir in enumerate(satirlar):
            hucreler = t.add_row().cells
            for i, deger in enumerate(satir[:len(basliklar)]):
                hucreler[i].paragraphs[0].style = self.doc.styles[self._s("YS Tablo Govde")]
                hucreler[i].paragraphs[0].add_run(self._t(deger))
            if self.tema["tablo_seritli"] and j % 2 == 1:
                for c in hucreler:
                    _shade(c, self.tema["zemin"])
        _kenarlik(t, self.tema["acik_gri"])
        _tablo_bicim(t, baslik_satiri=True, genislikler=genislikler)
        return self

    def tanimlar(self, satirlar: Sequence[Sequence[str]]) -> "YSBelge":
        """Tanımlar tablosu (Terim, Tanım). K3 çevirisi UYGULANMAZ: İngilizce
        karşılık parantez içinde yalnız burada görünür."""
        eski = self.terim_cevir
        self.terim_cevir = False
        try:
            self.tablo([self._e("Terim"), self._e("Tanım")], [list(x) for x in satirlar], genislikler=[5.0, 11.4])
        finally:
            self.terim_cevir = eski
        return self

    def _onay_alanlari(self) -> list:
        k = self.k
        alanlar = [("Hazırlayan", k.hazirlayan), ("Kontrol Eden", k.kontrol_eden),
                   ("Onaylayan", k.onaylayan), ("Onay Gerekçesi", k.onay_gerekcesi)]
        return [(self._e(a), b) for a, b in alanlar if b]

    def onay_blogu(self) -> "YSBelge":
        """Belge sonunda unvan tablosu. Imza alani yoktur; onay kaniti YS-FR-05'tedir."""
        k = self.k
        self.doc.add_paragraph("", style=self._s("YS Govde"))
        self.tablo([self._e(x) for x in ("Hazırlayan", "Kontrol Eden", "Onaylayan")],
                   [[k.hazirlayan, k.kontrol_eden, k.onaylayan]])
        if k.onay_gerekcesi:
            self.p(f"{self._e('Onay Gerekçesi')}: {k.onay_gerekcesi}", stil="YS Not")
        return self

    def onay_satiri(self) -> "YSBelge":
        """Talimat: sahip, saklama ve onay bilgisi belge sonunda tek satir."""
        k = self.k
        alanlar = [(self._e(a), b) for a, b in (("Sahip", k.sahip_rol), ("Saklama", k.saklama_suresi)) if b]
        satir = " | ".join(f"{a}: {b}" for a, b in alanlar + self._onay_alanlari())
        return self.p(satir, stil="YS Not") if satir else self

    def bilgi_tablosu(self, satirlar: Sequence[Sequence[str]], etiket_cm: float = 2.6) -> "YSBelge":
        """Basliksiz 'etiket | deger | etiket | deger' tablosu; 2 ogeli satirda deger tam genisliktir."""
        self._tablo_oncesi()
        t = self.doc.add_table(rows=len(satirlar), cols=4)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        _tablo_bicim(t, baslik_satiri=False, genislikler=[etiket_cm, GENISLIK_CM / 2 - etiket_cm] * 2)
        for satir, hucreler in zip(satirlar, (r.cells for r in t.rows)):
            if len(satir) == 2:
                hucreler = [hucreler[0], hucreler[1].merge(hucreler[3])]
            for i, (c, metin) in enumerate(zip(hucreler, satir)):
                c.paragraphs[0].style = self.doc.styles[self._s("YS Tablo Govde")]
                r = c.paragraphs[0].add_run(self._t(metin))
                if i % 2 == 0:
                    r.bold = True
                    r.font.color.rgb = _hex(self.tema["ana_renk"])
                    _shade(c, self.tema["zemin"])
        _kenarlik(t, self.tema["acik_gri"])
        return self

    def kopru(self, metin: str, hedef: str | None) -> "YSBelge":
        """Liste ogesi; hedef (goreli dosya yolu) varsa tiklanabilir kopru olur."""
        p = self.doc.add_paragraph(style="List Bullet")
        r = p.add_run(metin)
        if hedef:
            h = OxmlElement("w:hyperlink")
            h.set(qn("r:id"), self.doc.part.relate_to(quote(hedef.replace(os.sep, "/")), RT.HYPERLINK,
                                                      is_external=True))
            r.font.underline = True
            r.font.color.rgb = _hex(self.tema["vurgu_renk"])
            r._r.addprevious(h)
            h.append(r._r)
        return self

    # --------------------------------------------------------- hukuki metin
    def metin_basligi(self, metin: str) -> "YSBelge":
        self.doc.add_paragraph(metin, style=self._s("YS Metin Basligi"))
        return self

    def etiketli(self, etiket: str, metin: str, bent: bool = False) -> "YSBelge":
        """Fikra "(1)" veya bent "a)": numara duz metindir, atiflar Word'de numara kaymasindan etkilenmez."""
        p = self.doc.add_paragraph(f"{etiket}\t{metin}", style=self._s("YS Bent" if bent else "YS Fikra"))
        sol = 1.6 if bent else 0.8
        p.paragraph_format.left_indent = Cm(sol)
        p.paragraph_format.first_line_indent = Cm(-0.8)
        p.paragraph_format.tab_stops.add_tab_stop(Cm(sol))
        return self

    def imza_alani(self, taraflar: Sequence[tuple[str, Sequence[str]]], giris: str = "") -> "YSBelge":
        """Yan yana imza sutunlari: (taraf basligi, [satir etiketi, ...]). Sayfa sonunda bolunmez."""
        if giris:
            self.p(giris)
        # Imza, metinden ayri tek basina bir sayfada kalmaz: son maddeyle birlikte tasinir.
        for p in reversed(self.doc.paragraphs):
            p.paragraph_format.keep_with_next = True
            onceki = p._p.getprevious()
            if p.style.name == "Heading 1" or onceki is None or onceki.tag == qn("w:tbl"):
                break
        self._tablo_oncesi()
        t = self.doc.add_table(rows=1, cols=len(taraflar))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for hucre, (baslik, satirlar) in zip(t.rows[0].cells, taraflar):
            p = hucre.paragraphs[0]
            p.add_run(baslik).bold = True
            for satir in satirlar:
                p = hucre.add_paragraph(f"{satir}:")
                p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(18)
        _kenarlik(t, self.tema["acik_gri"])
        _tablo_bicim(t, baslik_satiri=False, genislikler=[GENISLIK_CM / len(taraflar)] * len(taraflar))
        # Word tablodan sonra paragraf ister; normal boyda olursa dolu sayfanin ardina bos sayfa acar.
        son = self.doc.add_paragraph()
        son.paragraph_format.space_before = son.paragraph_format.space_after = Pt(0)
        son.paragraph_format.line_spacing = Pt(1)
        return self

    def sayfa_sonu(self) -> "YSBelge":
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
        return self

    def kaydet(self, yol: str) -> str:
        os.makedirs(os.path.dirname(os.path.abspath(yol)), exist_ok=True)
        self.doc.save(yol)
        return yol


def _maddeleri_grupla(maddeler: Sequence[str]) -> str:
    """["ISO 9001:2026 — 4.1", "ISO 9001:2026 — 4.2"] -> "ISO 9001:2026 — 4.1, 4.2"; standart basina bir satir."""
    gruplar: dict[str, list[str]] = {}
    for m in map(str, maddeler):
        std, _, no = m.rpartition(" — ")
        gruplar.setdefault(std, []).append(no)
    return "\n".join((f"{std} — " if std else "") + ", ".join(n) for std, n in gruplar.items())


# ------------------------------------------------------------------ kalip
def _sayfa_tahmini(bolumler: Sequence[tuple]) -> float:
    """Govde uzunlugu tahmini: (paragraf + liste ogesi + tablo satiri) / 45."""
    satir = 0
    for tip, veri in bolumler:
        if tip == "tablo":
            satir += len(veri[1]) + 1
        elif tip in ("madde", "numara", "numara_devam", "tanimlar", "koprular"):
            satir += len(veri)
        elif tip != "sayfa":
            satir += 1
    return satir / 45


def standart_belge(kimlik: Kimlik, bolumler: Sequence[tuple], profil: str | None = None,
                   **kw) -> YSBelge:
    """Kapak + revizyon + icindekiler + bolumler + onay iskeletini tek cagriyla kurar.

    bolumler: [("h1"|"h2"|"h3"|"p"|"madde"|"numara"|"numara_devam"|"tablo"|"tanimlar"|"not"|
                "doldurulacak"|"koprular"|"sayfa", veri), ...]
    koprular verisi: [(metin, goreli dosya yolu | None), ...]
    saha=True: talimat/form kipi — kapaksız; onay talimatta son satırda, formda yazmaz.
    profil=...: iskeletler.json profili; verilmezse profil_sec(kimlik) (tür kodundan).
    tablo verisi: (basliklar, satirlar) veya (basliklar, satirlar, genislikler)
    """
    if kw.pop("saha", False) and profil is None:
        # Talimat ve form: sahaya asılır / elde doldurulur; kapak ve içindekiler yok.
        profil = "talimat" if kimlik.tur_kodu == "TL" else "saha"
    d = YSBelge(kimlik, profil=profil or profil_sec(kimlik), **kw)
    ayar = d.profil_ayar
    if kimlik.yol_gosterici and not ayar["kapak"]:
        d.not_kutusu(d._e(YOL_GOSTERICI_NOTU))
    if ayar["kapak"]:
        d.kapak().revizyon_tablosu()
        asgari = ayar["icindekiler_min_sayfa"]
        if asgari and math.ceil(_sayfa_tahmini(bolumler)) >= asgari:
            d.icindekiler()
    if d.kontrol_gerekli and not ayar["kapak"]:
        d.kontrol_tablosu()
    elif d.profil == "tek_sayfa":
        d.metaveri_seridi()
    for tip, veri in bolumler:
        if tip == "h1":
            d.h1(veri)
        elif tip == "h2":
            d.h2(veri)
        elif tip == "h3":
            d.h3(veri)
        elif tip == "p":
            d.p(veri)
        elif tip == "madde":
            d.madde(veri)
        elif tip in ("numara", "numara_devam"):
            d.madde(veri, numarali=True, surdur=tip == "numara_devam")
        elif tip == "not":
            d.not_kutusu(veri)
        elif tip == "doldurulacak":
            d.doldurulacak(veri)
        elif tip == "tablo":
            d.tablo(*veri)
        elif tip == "tanimlar":
            d.tanimlar(veri)
        elif tip == "koprular":
            for metin, hedef in veri:
                d.kopru(metin, hedef)
        elif tip == "metin_basligi":
            d.metin_basligi(veri)
        elif tip in ("fikra", "bent"):
            d.etiketli(*veri, bent=tip == "bent")
        elif tip == "imza":
            d.imza_alani(*veri)
        elif tip == "bilgi":
            # Uzun etiket dar sutunda hece hece bolunur; sutun etikete gore genisler.
            d.bilgi_tablosu(veri, 5.6 if max(len(s[0]) for s in veri) > 16 else 2.6)
        elif tip == "sayfa":
            d.sayfa_sonu()
    return _onay_ekle(d)


def _onay_ekle(d: YSBelge) -> YSBelge:
    """Onay bilgisi tek yerdedir: kapakta, sonda tabloda veya sonda tek satirda; formda yoktur."""
    if d.profil_ayar["onay"] == "son_blok":
        d.onay_blogu()
    elif d.profil_ayar["onay"] == "son_satir":
        d.onay_satiri()
    return d


# ------------------------------------------------------------- surec karti
_AZAMI_YATAY_ADIM = 5


def _adimlar(d: YSBelge, adimlar: Sequence[dict]) -> None:
    """5 adima kadar yatay akis; daha fazlasi sutunlari okunmaz yapacagi icin liste tablosu."""
    if len(adimlar) > _AZAMI_YATAY_ADIM:
        d.tablo([d._e(x) for x in ("No", "Adım", "Yapan rol", "İş")],
                [[i, a["ad"], a["kim"], a["is"]] for i, a in enumerate(adimlar, 1)],
                genislikler=[1.0, 3.6, 4.2, 8.0])
        return
    son = len(adimlar) - 1
    d.tablo([f"{i + 1}  {a['ad']}" + ("  ►" if i < son else "") for i, a in enumerate(adimlar)],
            [[a["is"] for a in adimlar], [a["kim"] for a in adimlar]])
    t = d.doc.tables[-1]
    _shade(t.cell(0, son), d.tema["vurgu_renk"])
    for c in t.rows[2].cells:
        c.paragraphs[0].runs[0].bold = True


def surec_karti(surec: dict, kimlik: Kimlik, surec_adlari: dict | None = None,
                baglantilar: dict | None = None, **kw) -> YSBelge:
    """Surec tanimindan (surec.py) surec karti (YS-SK) kurar.

    surec_adlari: {"SR-05": "Satış"} onceki/sonraki surec adlari.
    baglantilar: {"YS-FR-06": "../04/YS-FR-06 ….xlsx"} karta gore dosya yolu; yoksa duz metin.
    """
    hatalar = surec_tanimi.surec_dogrula(surec)
    if hatalar:
        raise ValueError("\n".join(hatalar))
    d = YSBelge(kimlik, profil="surec_karti", **kw)
    if not d.birebir:
        for ad in ("YS Tablo Govde", "YS Tablo Basligi"):
            d.doc.styles[ad].font.size = Pt(9)
            d.doc.styles[ad].paragraph_format.line_spacing = 1.0
        if not d.sablon_kullanildi:
            h = d.doc.styles["Heading 1"]
            h.font.size = Pt(12)
            h.paragraph_format.space_before, h.paragraph_format.space_after = Pt(8), Pt(3)
    e, dil, s = d._e, d.dil, surec
    adlar = surec_adlari or {}

    def v(alan: str) -> str:
        return ys_dil.deger(s.get(alan) or "Yok", dil)

    def kucuk(metin: str) -> str:
        return tr_lower(metin) if dil == "tr" else ys_dil.deger(metin, dil).lower()

    def komsu(alan: str) -> str:
        return ", ".join(f"{x} {adlar.get(x, '')}".strip() for x in s.get(alan) or []) or e("Yok")

    def olcu(kpi: dict, alan: str) -> str:
        birim = ys_dil.deger(kpi["birim"], dil)
        return surec_tanimi.hedef_metni({**kpi, "birim": birim}, alan, dil)

    def baslangic(kpi: dict) -> str:
        if kpi.get("baslangic") is None:
            return f"{e('[DOLDURULACAK]')[:-1]}: {e('ilk ölçüm')}]"
        return olcu(kpi, "baslangic").lstrip("≥≤ ")

    basliklar = iter(enumerate(_iskeletler()["SK"]["bolumler"], 1))

    def baslik() -> None:
        i, ad = next(basliklar)
        d.h1(f"{i}. {e(ad)}")

    if d.kontrol_gerekli:
        d.kontrol_tablosu()
    baslik()
    d.bilgi_tablosu([
        [e("Amaç"), s["amac"]],
        [e("Süreç"), f"{s['no']} {s['ad']} ({kucuk(s['tur'])})", e("Süreç sahibi"), s["sahip_rol"]],
        [e("Birim"), v("birim"), e("Lokasyon"), v("lokasyon")],
        [e("Başlangıç"), s["baslangic"], e("Bitiş"), s["bitis"]],
        [e("Önceki süreç"), komsu("onceki"), e("Sonraki süreç"), komsu("sonraki")]])
    baslik()
    _adimlar(d, s["adimlar"])
    bosluk = d.doc.add_paragraph()      # iki tablo arasinda ince bosluk
    bosluk.paragraph_format.space_after = Pt(0)
    bosluk.paragraph_format.line_spacing = Pt(6)
    d.bilgi_tablosu([
        [e("Girdi"), s["girdiler"], e("Çıktı"), s["ciktilar"]],
        [e("Süreç müşterisi"), v("musteri"), e("Sistemler"), v("kaynak")],
        [e("Yetkinlik"), v("yetkinlik"), e("Dış kaynak"), v("dis_kaynak")]])
    baslik()
    d.tablo([e("Standart"), e("Madde / kontrol"), e("Bu süreçte nasıl karşılanıyor")],
            [[surec_tanimi.standart_adi(x["std"]), ", ".join(x["maddeler"]), x["nasil"]] for x in s["standart"]],
            genislikler=[3.4, 3.4, 10.0])
    baslik()
    d.tablo([e(x) for x in ("Tür", "Ne olabilir", "Kontrol noktası", "Kabul ölçütü")],
            [[ys_dil.deger(x["tur"], dil), x["ne"], x["kontrol"], x["olcut"]] for x in s["riskler"]],
            genislikler=[1.9, 5.3, 5.1, 4.5])
    baslik()
    d.tablo([e(x) for x in ("Gösterge", "Formül", "Başlangıç değeri", "Hedef", "Uyarı sınırı",
                            "Sıklık, kaynak, sorumlu", "Madde")],
            [[f"{k['no']} {k['ad']} ({kucuk(k['tur'])})", k["formul"], baslangic(k),
              olcu(k, "hedef") + ("" if k.get("hedef_onay") else f" ({e('öneri')})"), olcu(k, "uyari"),
              f"{ys_dil.deger(k['siklik'], dil)}, {k['kaynak']}, {k['sorumlu']}",
              surec_tanimi.madde_metni(k["madde"])] for k in s["kpi"]],
            genislikler=[3.1, 3.1, 2.7, 1.8, 1.6, 2.6, 1.9])
    baslik()
    d.tablo([e("Kayıt"), e("Yeri"), e("Saklama Süresi")],
            [[x["kayit"], x["yer"], x["saklama"]] for x in s["kanitlar"]], genislikler=[7.4, 6.4, 3.0])
    baslik()
    for x in s.get("ilgili") or []:
        d.kopru(f"{x['kod']} {x['ad']}", (baglantilar or {}).get(x["kod"]))
    if not s.get("ilgili"):
        d.p(e("Yok"))
    return _onay_ekle(d)


if __name__ == "__main__":
    k = Kimlik(kurulus="ORNEK A.S.", ad="Bilgi Guvenligi Politikasi", kod="YS-BG-PL-01",
               sistem="Bilgi Guvenligi Yonetim Sistemi", standart="TS EN ISO/IEC 27001:2022",
               tarih="2026-08-11", hazirlayan="BGYS Yoneticisi",
               kontrol_eden="Kalite Yoneticisi", onaylayan="Genel Mudur")
    d = standart_belge(k, [
        ("h1", "1. Amac"),
        ("p", "Bu politikanin amaci ..."),
        ("h1", "2. Kapsam"),
        ("p", "..."),
        ("h1", "3. Sorumluluklar"),
        ("tablo", (["Rol", "Sorumluluk"], [["Ust Yonetim", "Kaynak saglar"],
                                            ["BGYS Yoneticisi", "Sistemi isletir"]], [5.0, 10.0])),
    ])
    import tempfile
    print(d.kaydet(os.path.join(tempfile.gettempdir(), k.dosya_adi())))
