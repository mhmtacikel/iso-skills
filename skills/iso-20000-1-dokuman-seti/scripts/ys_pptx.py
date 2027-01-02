#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ys_pptx.py — Yonetim Sistemi El Kitabi (YS-EK-01): petekli sunum.

Sira: kapak, ana harita, 4'ten 10'a bolumler (acilis, madde slaytlari), 10002
maddeleri, Ek A bolumleri, dizinler. Petek standart maddesidir. Anlati metni
dogrulanmis kaynaktan (_kaynak/.../YS-EK-01.json + .md) ilgili maddenin altina
girer; maddeler madde matrisinden (madde_matrisi.matris_kur) gelir; slayt elle
yazilmaz. Entegre sette ayni madde tek slayttir ve her standardin kendi madde
numarasini tasir. Sigmayan icerik "(devam)" slaydina gecer; govde en az 12
puntodur. python-pptx yalniz bu dosyada kullanilir.

Kullanim:
    python ys_pptx.py <proje_profili.json> --cikti <klasor> [--kaynak <_kaynak>] [--tarif <gorsel_tarifi.md>]

Cikis kodlari: 0 tamam, 1 kullanim hatasi, 2 uretim hatasi
"""
from __future__ import annotations

import argparse
import math
import os
import re
import sys
from dataclasses import replace
from typing import Any
from urllib.parse import quote

import hafiza
import kapi
import madde_matrisi
import render
import standart_paketi
import surec
import ys_dil
import ys_gorsel
import ys_kimlik
from ys_docx import Kimlik, tr_upper
from ys_xlsx import VARSAYILAN_PALET, Cevirmen

try:
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.dml import MSO_LINE
    from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    from pptx.util import Cm, Pt
except ImportError as exc:
    raise ImportError("Sunum için python-pptx gerekli: pip install python-pptx==1.0.2") from exc

GENISLIK, YUKSEKLIK = 33.867, 19.05
SOL, ALAN, UST, ALT = 1.4, 31.07, 2.7, 17.4         # icerik alani (cm)
EN_COK_KONTROL, KUCUK, GOVDE = 6, 12, 14
METIN, GRI = "263238", "5A6872"
DURUM_RENGI = {"Uygulanıyor": ("2E7D32", "FFFFFF"), "Kısmen": ("F2C94C", METIN), "Planlandı": ("F2C94C", METIN),
               "Karşılıksız": ("B3261E", "FFFFFF"), "Uygulanamaz": ("6B7780", "FFFFFF")}
_DURUM_SIRASI = ("Karşılıksız", "Planlandı", "Kısmen", "Uygulanıyor", "Uygulanamaz")
BOLUMLER = {4: "Kuruluşun bağlamı", 5: "Liderlik", 6: "Planlama", 7: "Destek", 8: "Operasyon",
            9: "Performans değerlendirme", 10: "İyileştirme"}
# Petek yazilari: (Turkce, Ingilizce). Petege sigacak kadar kisadir; tam ad slayt basligindadir.
_BOLUM_PETEGI = {4: ("Bağlam", "Context"), 5: ("Liderlik", "Leadership"), 6: ("Planlama", "Planning"), 7: ("Destek", "Support"),
                 8: ("Operasyon", "Operation"), 9: ("Performans", "Results"), 10: ("İyileştirme", "Improve")}
_ALT_PETEGI = {
    "4.1": ("Bağlam", "Context"), "4.2": ("İlgili taraflar", "Interested parties"), "4.3": ("Kapsam", "Scope"),
    "4.4": ("Sistem ve süreçler", "System"), "5.1": ("Liderlik", "Leadership"), "5.2": ("Politika", "Policy"),
    "5.3": ("Roller", "Roles"), "5.4": ("Katılım", "Workers"), "6.1": ("Risk ve fırsat", "Risks"), "6.2": ("Hedefler", "Goals"),
    "6.3": ("Değişiklik", "Change"), "7.1": ("Kaynaklar", "Resources"), "7.2": ("Yetkinlik", "Skills"),
    "7.3": ("Farkındalık", "Awareness"), "7.4": ("İletişim", "Comms"), "7.5": ("Doküman", "Records"),
    "8.1": ("Planlama ve kontrol", "Control"), "9.1": ("İzleme ve ölçme", "Monitoring"), "9.2": ("İç tetkik", "Audit"),
    "9.3": ("Gözden geçirme", "Review"),
}
_RISKLI = {"8.2": ("Risk değerleme", "Assess"), "8.3": ("Risk işleme", "Treat")}
_STANDART_PETEGI = {
    "iso-9001": {"8.2": ("Müşteri şartları", "Needs"), "8.3": ("Tasarım", "Design"), "8.4": ("Dış tedarik", "Suppliers"),
                 "8.5": ("Üretim ve hizmet", "Delivery"), "8.6": ("Serbest bırakma", "Release"), "8.7": ("Uygun olmayan", "Defects")},
    "iso-14001": {"8.2": ("Acil durum", "Emergency")}, "iso-45001": {"8.2": ("Acil durum", "Emergency")},
    "iso-20000-1": {"8.2": ("Hizmet portföyü", "Portfolio"), "8.3": ("İlişkiler", "Relations"), "8.4": ("Arz ve talep", "Demand"),
                    "8.5": ("Tasarım ve geçiş", "Transition"), "8.6": ("Çözüm ve istek", "Resolution"), "8.7": ("Güvence", "Assurance")},
    "iso-22301": {"8.2": ("Etki analizi", "Impact"), "8.3": ("Stratejiler", "Strategies"), "8.4": ("Planlar", "Plans"),
                  "8.5": ("Tatbikat", "Exercise"), "8.6": ("Değerlen­dirme", "Evaluate")},
    "iso-27001": _RISKLI, "iso-27701": _RISKLI, "iso-42001": {**_RISKLI, "8.4": ("Etki analizi", "Impact")},
    **{k: {m: tuple(v) for m, v in ek["petekler"].items()}
       for k, ek in standart_paketi.tablo("el_kitabi").items() if ek["petekler"]},
}
_TEMA_PETEGI = {
    "iso-27001": {"A.5": ("Kurumsal", "Company"), "A.6": ("Kişi", "People"), "A.7": ("Fiziksel", "Physical"),
                  "A.8": ("Teknolojik", "Technical")},
    "iso-27701": {**{f"{on}.{no}": ad for on in ("A.1", "A.2", "A.7", "B.8") for no, ad in (
        ("2", ("Koşullar", "Conditions")), ("3", ("Yükümlülükler", "Rights")), ("4", ("Tasarım", "Design")),
        ("5", ("Aktarım", "Sharing")))}, "A.3": ("Güvenlik", "Security")},
    "iso-42001": {"A.2": ("Politika", "Policy"), "A.3": ("Organizasyon", "Structure"), "A.4": ("Kaynaklar", "Resources"),
                  "A.5": ("Etki analizi", "Impact"), "A.6.1": ("Geliştirme", "Development"), "A.6.2": ("Yaşam döngüsü", "Life cycle"),
                  "A.7": ("Veri", "Data"), "A.8": ("Bilgilen­dirme", "Information"), "A.9": ("Kullanım", "Use"),
                  "A.10": ("Üçüncü taraf", "Third party")},
}
_BOLUM_SOZU = ("Bölüm", "Section")      # ortak ceviride "Bölüm" birim anlamindadir
_SIKAYET_PETEGI = {4: ("İlkeler", "Principles"), 5: ("Çerçeve", "Structure"), 6: ("Planlama", "Planning"),
                   7: ("İşleyiş", "Process"), 8: ("Sürdürme", "Review")}
# Yan bolumler: (standart, anahtar, haritadaki ad, haritadaki yer)
_YANLAR = (("iso-10002", "MM", ("Şikâyet yönetimi", "Complaints"), (-1.5, -1)),
           ("iso-27001", "BG", ("Bilgi güvenliği", "Security"), (1.5, 1)),
           ("iso-27701", "KV", ("Kişisel veri", "Privacy"), (1.5, 0)),
           ("iso-42001", "YZ", ("Yapay zekâ", "AI"), (1.5, -1)),
           *((p["kod"], p["kisaltma"], tuple(p["el_kitabi"]["yan"]["ad"]), tuple(p["el_kitabi"]["yan"]["yer"]))
             for p in standart_paketi.paketler() if p["el_kitabi"]["yan"]))
_BOLUM_YERI = {4: (-.75, -.5), 5: (0, -1), 6: (.75, -.5), 7: (.75, .5), 8: (0, 1), 9: (-.75, .5), 10: (-1.5, 0)}
# Anlati basligi hangi maddenin altina girer; sira onemlidir.
_BASLIK_MADDE = (("4.2", r"taraf|interested part"), ("7.4", r"iletişim|communicat"),
                 ("5.3", r"\brol|\bgörev|\bsorumlu|responsib"), ("4.3", r"kapsam|\bscope"), ("4.4", r"süreç|process"),
                 ("4.1", r"bağlam|context|kuruluş|organi[sz]ation"))
_TIPLER = {"dikdortgen": MSO_SHAPE.RECTANGLE, "altigen": MSO_SHAPE.HEXAGON, "ok": MSO_SHAPE.RIGHT_ARROW,
           "yuvarlak": MSO_SHAPE.ROUNDED_RECTANGLE}
_KENAR, _DIKEY, _ARA = .3, .12, .12                   # kutu ic bosluklari ve paragraf arasi (cm)
_KELIME_PAYI = 1.05                                   # genis kelime ortadan bolunmesin diye pay
_ALTIGEN_ORANI = .74                                  # altigende yaziya kalan genislik


# ------------------------------------------------------------------ metin olcusu

def _harf(h: str) -> float:
    if h == " ":
        return .24
    if h in "iıljtfrİI.,:;'|!()[]-/":
        return .34
    if h in "mwMW%@":
        return .86
    return .62 if h.isupper() else .52


def _en(metin: str, punto: float, kalin: bool) -> float:
    return sum(map(_harf, metin)) * punto * .03528 * (1.06 if kalin else 1)


def _satir_sayisi(metin: str, genislik: float, punto: float, kalin: bool) -> int:
    satir, dolu = 1, 0.0
    bosluk = _en(" ", punto, kalin)
    for kelime in metin.split():
        en = _en(kelime, punto, kalin)
        if dolu and dolu + bosluk + en > genislik:
            satir, dolu = satir + 1, 0.0
        if en > genislik:
            satir += math.ceil(en / genislik) - 1
            en = en % genislik
        dolu += (bosluk if dolu else 0) + en
    return satir


def _boy(paragraflar: list[str], genislik: float, punto: float, kalin: bool = False) -> float:
    """Paragraflarin kapladigi yukseklik (cm), kutu ici bosluklar haric."""
    return sum(_satir_sayisi(p, genislik, punto, kalin) for p in paragraflar) * punto * .0424 + \
        _ARA * max(0, len(paragraflar) - 1)


def metin_yuksekligi(sekil: Any) -> float:
    """Cizilmis kutudaki metnin tahmini yuksekligi (cm)."""
    t = sekil.text_frame
    g = sekil.width / 360000
    if "altigen" in sekil.name:
        g *= _ALTIGEN_ORANI
    g -= (t.margin_left + t.margin_right) / 360000
    dolu = [p for p in t.paragraphs if p.runs]
    boy = sum(_boy(["".join(r.text for r in p.runs)], g, p.runs[0].font.size.pt, bool(p.runs[0].font.bold)) for p in dolu)
    return boy + _ARA * max(0, len(dolu) - 1) + (t.margin_top + t.margin_bottom) / 360000


def _sayfala(ogeler: list[Any], genislik: float, yukseklik: float, punto: float, kalin: bool = False,
             ek: float = 0) -> list[list[Any]]:
    """Ogeleri yuksekligi asmayan sayfalara boler; tek basina sigmayan oge kelime sinirindan bolunur.

    Oge metin veya (metin, kod) ciftidir. ek: oge basina fazladan yukseklik.
    """
    parcalar = []
    for oge in ogeler:
        metin, *kalan = oge if isinstance(oge, tuple) else (oge,)
        kelimeler = metin.split()
        while kelimeler:
            n = len(kelimeler)
            while n > 1 and _boy([" ".join(kelimeler[:n])], genislik, punto, kalin) + ek > yukseklik:
                n -= 1
            parca = " ".join(kelimeler[:n])
            parcalar.append((parca, *kalan) if kalan else parca)
            kelimeler = kelimeler[n:]
    sayfalar: list[list[Any]] = []
    dolu = 0.0
    for p in parcalar:
        boy = _boy([p[0] if isinstance(p, tuple) else p], genislik, punto, kalin) + ek
        if not sayfalar or dolu + _ARA + boy > yukseklik:
            sayfalar.append([])
            dolu = -_ARA
        sayfalar[-1].append(p)
        dolu += _ARA + boy
    return sayfalar


# ------------------------------------------------------------------ cizim

class Slayt:
    """Tek slayt. Olculer cm'dir. hedef: slayt anahtari, adres: dosya yolu.

    sade: kapak. yer: baslik kutusu (x, y, g, yk). alt: alt bilginin bittigi x.
    """

    def __init__(self, sunum: "Sunum", baslik: str, anahtar: str | None = None, sade: bool = False, harita: bool = True,
                 yer: tuple[float, float, float, float] | None = None, alt: float = 32.4):
        self.sunum, self.c = sunum, sunum.c
        self.s = sunum.p.slides.add_slide(sunum.p.slide_layouts[5])
        if anahtar:
            sunum.anahtarlar.setdefault(anahtar, self.s)
        t = self.s.shapes.title
        x, y, g, yk = (SOL, 4.6, 15.0, 2.6) if sade else yer or (9.0, .7, 23.9, 1.55)
        t.left, t.top, t.width, t.height = Cm(x), Cm(y), Cm(g), Cm(yk)
        t.text = baslik
        t.text_frame.word_wrap = True
        t.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        t.text_frame.margin_left = t.text_frame.margin_right = t.text_frame.margin_top = t.text_frame.margin_bottom = 0
        punto = next((b for b in ((44, 36, 28) if sade else (28, 24, 20, 18, 16))
                      if _boy([baslik], g, b, True) <= yk), 16)
        p = t.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        self._yazi(p.runs[0], sunum.palet["ana"], punto, True)
        if sunum.logo:
            r = self.s.shapes.add_picture(sunum.logo, 0, 0)
            oran = min(Cm(5.2 if sade else 3.9) / r.width, Cm(1.7 if sade else 1.5) / r.height)
            r.width, r.height = int(r.width * oran), int(r.height * oran)
            r.left, r.top = Cm(SOL if sade else 1.06), Cm(1.4 if sade else .7)
        if not sade:
            if harita:
                ys_gorsel.altigen(self, 6.5, 1.5, 2.2, self.c("Ana harita"), sunum.palet["ana"], "FFFFFF", KUCUK, hedef="harita")
            if alt > 30:
                self.kutu(SOL, 17.9, alt - 2.2 - SOL, .8, sunum.alt_bilgi, yazi=GRI, punto=KUCUK, kisalt=True)
            else:                                             # dar alt bilgi: firma ayri satirda
                self.kutu(SOL, 17.25, alt - 2.2 - SOL, 1.45, [sunum.firma, sunum.alt_bilgi.split("  |  ", 1)[1]], yazi=GRI,
                          punto=KUCUK, kisalt=True)
            self.kutu(alt - 2.0, 17.9, 2.0, .8, str(len(sunum.p.slides)), yazi=GRI, punto=KUCUK, orta=True)

    @staticmethod
    def _yazi(r: Any, renk: str, punto: float, kalin: bool) -> None:
        r.font.size, r.font.bold, r.font.name = Pt(punto), kalin, "Calibri"
        r.font.color.rgb = RGBColor.from_string(renk)

    def kutu(self, x: float, y: float, g: float, yk: float, metin: str | list[str] = "", dolgu: str | None = None,
             yazi: str = METIN, punto: float = GOVDE, kalin: bool = False, tip: str = "dikdortgen", orta: bool = False,
             cizgi: str | None = None, ust: bool = False, hedef: str | None = None, adres: str | None = None,
             kisalt: bool = False) -> Any:
        """Metin sigmazsa punto 12'ye kadar kucultulur; kisalt=True ise sonra '…' ile kesilir."""
        k = self.s.shapes.add_shape(_TIPLER[tip], Cm(x), Cm(y), Cm(g), Cm(yk))
        k.name = f"{tip} {len(self.s.shapes)}"
        k.shadow.inherit = False
        if dolgu:
            k.fill.solid()
            k.fill.fore_color.rgb = RGBColor.from_string(dolgu)
        else:
            k.fill.background()
        if cizgi:
            k.line.color.rgb, k.line.width = RGBColor.from_string(cizgi), Pt(1.25)
        else:
            k.line.fill.background()
        satirlar = [m for m in (metin if isinstance(metin, list) else [metin]) if m]
        t = k.text_frame
        t.word_wrap = True
        t.vertical_anchor = MSO_ANCHOR.TOP if ust else MSO_ANCHOR.MIDDLE
        kenar = .05 if tip == "altigen" else _KENAR
        t.margin_left = t.margin_right = Cm(kenar)
        t.margin_top = t.margin_bottom = Cm(_DIKEY)
        ic = g * (_ALTIGEN_ORANI if tip == "altigen" else 1) - 2 * kenar
        while punto > KUCUK and (_boy(satirlar, ic, punto, kalin) > yk - 2 * _DIKEY or any(
                _en(w, punto, kalin) * _KELIME_PAYI > ic for m in satirlar for w in m.split())):
            punto -= 1
        while kisalt and satirlar and _boy(satirlar, ic, punto, kalin) > yk - 2 * _DIKEY and " " in satirlar[-1]:
            satirlar[-1] = satirlar[-1].rstrip("…").rstrip().rsplit(" ", 1)[0] + "…"
        for i, m in enumerate(satirlar):
            p = t.paragraphs[0] if i == 0 else t.add_paragraph()
            p.alignment = PP_ALIGN.CENTER if orta else PP_ALIGN.LEFT
            if i:
                p.space_before = Cm(_ARA)
            r = p.add_run()
            r.text = m
            self._yazi(r, yazi, punto, kalin)
        if hedef:
            self.sunum.bekleyen.append((k, hedef))
        if adres:
            k.click_action.hyperlink.address = quote(adres.replace(os.sep, "/"))
        return k

    def cizgi(self, x1: float, y1: float, x2: float, y2: float, renk: str, kesik: bool = False) -> None:
        k = self.s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Cm(x1), Cm(y1), Cm(x2), Cm(y2))
        k.line.color.rgb, k.line.width = RGBColor.from_string(renk), Pt(1.5)
        if kesik:
            k.line.dash_style = MSO_LINE.DASH

    def resim(self, yol: str, x: float, y: float, g: float, yk: float, aciklama: str) -> None:
        """Gorsel alani kirpilarak doldurur; orani bozulmaz."""
        r = self.s.shapes.add_picture(yol, Cm(x), Cm(y))
        alan, oran = g / yk, r.width / r.height
        if oran > alan:
            r.crop_left = r.crop_right = (1 - alan / oran) / 2
        else:
            r.crop_top = r.crop_bottom = (1 - oran / alan) / 2
        r.width, r.height = Cm(g), Cm(yk)
        r._element.nvPicPr.cNvPr.set("descr", aciklama)


def _baglanti_rengi(sunum: Any, renk: str) -> None:
    """Metin baglantilarinin tema rengi (mavi yerine palet)."""
    tema = next(r.target_part for r in sunum.slide_master.part.rels.values() if r.reltype.endswith("/theme"))
    tema._blob = re.sub(rb"(<a:(hlink|folHlink)>).*?(</a:\2>)", rb'\1<a:srgbClr val="' + renk.encode() + rb'"/>\3',
                        tema.blob, flags=re.S)


class Sunum:
    def __init__(self, profil: dict[str, Any], logo: str | None, kimlik: Kimlik, baglantilar: dict[str, str] | None = None):
        self.dil, _ = ys_dil.profil_dili(profil)
        self.c = Cevirmen(self.dil)
        self.palet = {**VARSAYILAN_PALET, **(ys_kimlik.profil_paleti(profil) or {})}
        self.logo = logo
        self.kimlik = kimlik.yerel()
        self.baglantilar = baglantilar or {}
        self.adlar = {x["kod"]: x.get("ad") or "" for x in profil.get("dokumanlar") or []}
        self.ic_bolumler: list[tuple[str, str]] = []          # (baslik, slayt anahtari): bu dosyanin kendi bolumleri
        self.firma = (profil.get("firma") or {}).get("unvan", "")
        self.alt_bilgi = f"{self.firma}  |  {kimlik.kod}  |  {self.c('Rev.')} {kimlik.revizyon}  |  {self.kimlik.gizlilik}"
        self.p = Presentation()
        self.p.slide_width, self.p.slide_height = Cm(GENISLIK), Cm(YUKSEKLIK)
        _baglanti_rengi(self.p, self.palet["vurgu"])
        self.anahtarlar: dict[str, Any] = {}
        self.bekleyen: list[tuple[Any, str]] = []

    def bag(self, yer: tuple[str, str]) -> dict[str, str]:
        """(kod, bolum) icin kutu baglantisi. Belge bu dosyanin kendisiyse ilgili slayta gidilir."""
        kod, bolum = yer
        if kod == self.kimlik.kod:
            return {"hedef": next((a for b, a in self.ic_bolumler if bolum and madde_matrisi._bolum_var(bolum, [b])), "harita")}
        return {"adres": self.baglantilar[kod]} if kod in self.baglantilar else {}

    def kaydet(self, yol: str) -> str:
        self.kopruleri_bagla()
        if self.c.eksik:
            raise ValueError(f"{self.kimlik.kod}: İngilizce karşılığı olmayan {len(self.c.eksik)} metin:\n" + "\n".join(self.c.eksik))
        bilgi = self.p.core_properties
        bilgi.title, bilgi.author, bilgi.language = f"{self.kimlik.kod} {self.kimlik.ad}", self.firma, ys_dil.BELGE_DILI[self.dil]
        os.makedirs(os.path.dirname(os.path.abspath(yol)), exist_ok=True)
        gecici = yol + ".tmp"
        self.p.save(gecici)
        os.replace(gecici, yol)
        return yol

    def kopruleri_bagla(self) -> None:
        if kopuk := sorted({h for _, h in self.bekleyen if h not in self.anahtarlar}):
            raise ValueError(f"{self.kimlik.kod}: hedefi olmayan iç bağlantı: {', '.join(kopuk)}")
        for sekil, hedef in self.bekleyen:
            sekil.click_action.target_slide = self.anahtarlar[hedef]


# ------------------------------------------------------------------ gruplama

def _ortak_durum(grup: list[dict[str, Any]]) -> str:
    return next(d for d in _DURUM_SIRASI if d in {x["durum"] for x in grup})


def _tekil(listeler: Any) -> list[Any]:
    return list(dict.fromkeys(x for liste in listeler for x in liste))


# ------------------------------------------------------------------ slaytlar

def _kpi_metinleri(s: Sunum, kpiler: Any) -> list[str]:
    return [f"{k['no']} {k['ad']}: {s.c('hedef')} "
            + surec.hedef_metni({**k, "birim": ys_dil.deger(k["birim"], s.dil)}, "hedef", s.dil)
            + ("" if k.get("hedef_onay") else f" ({s.c('öneri')})") for k in kpiler]


def _dokumanlar(x: dict[str, Any]) -> list[tuple[str, tuple[str, str]]]:
    """[(gorunen metin, (kod, bolum))]"""
    return list(zip(x["dokuman"], map(tuple, x["yerler"])))


def _tablo_sayfalari(satirlar: list[tuple[list[list[Any]], dict[int, str]]], genislik: list[float], yukseklik: float, punto: int,
                     kalin: tuple[int, ...], devam: str, adet: int = 0) -> list[list[tuple[float, list[list[Any]], dict[int, str]]]]:
    """satirlar: (sutun basina oge listesi, {sutun: durum}). Sigmayan satir sonraki sayfaya gecer; uzun satir bolunur.

    yukseklik: baslik satiri dahil tablonun yeri. adet: sayfada en cok satir sahibi (0: sinirsiz).
    """
    en_cok = yukseklik - .9

    def boy(hucreler: list[list[Any]]) -> float:
        return max(_boy([o[0] if isinstance(o, tuple) else o for o in h], g - .4, punto, i in kalin)
                   for i, (h, g) in enumerate(zip(hucreler, genislik))) + 2 * _DIKEY
    sayfalar: list[list[Any]] = [[]]
    dolu, sahip = 0.0, 0                                     # sayfanin dolu yuksekligi ve satir sahibi sayisi
    for hucreler, durumlar in satirlar:
        ad = str(hucreler[0][0]).split(" ")[0]
        yeni = True
        while True:
            bos, tam = en_cok - dolu, boy(hucreler)
            dolmus = bool(adet) and yeni and sahip == adet
            if sayfalar[-1] and (dolmus or (tam > bos and (tam <= en_cok / 2 or bos < 2.5))):
                sayfalar.append([])
                dolu, sahip = 0.0, 0
                continue
            parcalar = [_sayfala(h, g - .4, bos - 2 * _DIKEY, punto, i in kalin)
                        for i, (h, g) in enumerate(zip(hucreler, genislik))]
            parca = [p[0] if p else [] for p in parcalar]
            sayfalar[-1].append((boy(parca), parca, durumlar))
            dolu, sahip, yeni = dolu + boy(parca), sahip + 1, False
            hucreler = [[o for sayfa in p[1:] for o in sayfa] for p in parcalar]
            if not any(hucreler):
                break
            hucreler[0] = hucreler[0] or [f"{ad} ({devam})"]
            sayfalar.append([])
            dolu, sahip = 0.0, 0
    return [s for s in sayfalar if s]


def _tablo(sl: Slayt, x: float, y: float, sutunlar: list[tuple[str, float]],
           satirlar: list[tuple[float, list[list[Any]], dict[int, str]]], punto: int, kalin: tuple[int, ...] = (0,)) -> None:
    """satirlar: (yukseklik, sutun basina oge listesi, {sutun: durum rengini alacak durum})."""
    if isinstance(sl, _BosSlayt):
        return
    palet = sl.sunum.palet
    tablo = sl.s.shapes.add_table(len(satirlar) + 1, len(sutunlar), Cm(x), Cm(y), Cm(sum(g for _, g in sutunlar)),
                                  Cm(.9 + sum(b for b, *_ in satirlar))).table
    for i, (ad, g) in enumerate(sutunlar):
        tablo.columns[i].width = Cm(g)
        _hucre(sl, tablo.cell(0, i), [ad], palet["ana"], "FFFFFF", True, punto)
    tablo.rows[0].height = Cm(.9)
    for r, (boy, hucreler, durumlar) in enumerate(satirlar, start=1):
        tablo.rows[r].height = Cm(boy)
        for i, h in enumerate(hucreler):
            dolgu = "FFFFFF" if r % 2 else palet["zemin"]
            dolgu, yazi = DURUM_RENGI[durumlar[i]] if i in durumlar else (dolgu, ys_gorsel.okunur(dolgu, METIN))
            _hucre(sl, tablo.cell(r, i), h, dolgu, yazi, i in kalin, punto)


def _hucre(sl: Slayt, h: Any, ogeler: list[Any], dolgu: str, yazi: str, kalin: bool, punto: float) -> None:
    h.fill.solid()
    h.fill.fore_color.rgb = RGBColor.from_string(dolgu)
    h.margin_left = h.margin_right = Cm(.2)
    h.margin_top = h.margin_bottom = Cm(_DIKEY)
    t = h.text_frame
    t.word_wrap = True
    for i, oge in enumerate(ogeler):
        metin, (kod, _) = oge if isinstance(oge, tuple) else (oge, (oge, ""))      # yalniz koddan olusan hucre de acilir
        p = t.paragraphs[0] if i == 0 else t.add_paragraph()
        if i:
            p.space_before = Cm(_ARA)
        r = p.add_run()
        r.text = metin
        sl._yazi(r, yazi, punto, kalin)
        if kod in sl.sunum.baglantilar and kod != sl.sunum.kimlik.kod:
            r.hyperlink.address = quote(sl.sunum.baglantilar[kod].replace(os.sep, "/"))


def _tablo_slaytlari(s: Sunum, baslik: str, anahtar: str, sutunlar: tuple[tuple[str, float], ...],
                     satirlar: list[tuple[list[list[Any]], dict[int, str]]], kalin: tuple[int, ...] = (0,), adet: int = 0) -> None:
    """Tam genislikte tablo slaytlari; basliklar (1/3) diye numaralanir."""
    sayfalar = _tablo_sayfalari(satirlar, [g for _, g in sutunlar], ALT - UST, KUCUK, kalin, s.c("devam"), adet)
    for n, sayfa in enumerate(sayfalar, start=1):
        sl = Slayt(s, baslik + (f" ({n}/{len(sayfalar)})" if len(sayfalar) > 1 else ""), anahtar)
        _tablo(sl, SOL, UST, [(s.c(ad), g) for ad, g in sutunlar], sayfa, KUCUK, kalin)


def _yer_tutucu(s: Sunum, ne: str) -> str:
    return f"{s.c('[DOLDURULACAK]')[:-1]}: {s.c(ne)}]"


def _madde_icerigi(s: Sunum, grup: list[dict[str, Any]]) -> tuple[list[str], list[tuple[str, list[str]]]]:
    """('Ne yapiyoruz?' cumleleri, [(tablo satiri, ogeler)])."""
    c, ek = s.c, "" if s.dil == "tr" else "_en"
    durum = _ortak_durum(grup)
    yapilan = _tekil(x["nasil"] for x in grup)
    if durum == "Uygulanamaz":
        yapilan = _tekil([x["aciklama"]] for x in grup)
    elif not yapilan and any(x["dokuman"] for x in grup):
        yapilan = [f"{c('Uygulama şu dokümanlarda tanımlıdır')}: "
                   + ", ".join(_tekil([d for d, _ in _dokumanlar(x)] for x in grup))]
    kanit = [f"{x['kanit']} ({x['kanit_tarihi'] or c('tarih yok')})" for x in grup if x["kanit"]]
    kanit += [f"{c('Eksik')}: {x['aciklama']}" for x in grup if x["durum"] == "Kısmen" and x["aciklama"]]
    if durum not in ("Uygulanıyor", "Uygulanamaz"):
        kanit.append(f"{c('Beklenen')}: {grup[0]['beklenen_kanit' + ek]}")
    kayitlar = _tekil(x["kanitlar"] for x in grup)
    kartlar = _tekil(x["kanit_kartlari"] for x in grup)
    if not kayitlar and kartlar and durum != "Uygulanamaz":
        kayitlar = [f"{c('Kayıtların adı ve yeri')}: {', '.join(kartlar)}"]
    kpiler = _kpi_metinleri(s, {k["no"]: k for x in grup for k in x["kpi"]}.values())
    satirlar = [("Süreç", _tekil(x["surec"] for x in grup)),
                ("Sorumlu", _tekil([y for y in x["sorumlu"].split("; ") if y] for x in grup) or [_yer_tutucu(s, "sorumlu rol")]),
                ("Kanıt", _tekil([kanit + kayitlar])), ("Gösterge", kpiler), ("Durum", [c(durum)])]
    return yapilan or [_yer_tutucu(s, "bu maddede ne yapıldığı")], [(a, o) for a, o in satirlar if o]


_CIP_BOYU = .76


def _cip_satirlari(kodlar: list[tuple[str, str]], genislik: float) -> list[list[tuple[tuple[str, str], float]]]:
    """Referans dokuman kutulari satirlara dizilir."""
    satirlar: list[list[Any]] = [[]]
    dolu = 0.0
    for yer in kodlar:
        g = _en(yer[0], KUCUK, True) * _KELIME_PAYI + 2 * _KENAR
        if satirlar[-1] and dolu + g > genislik:
            satirlar.append([])
            dolu = 0.0
        satirlar[-1].append((yer, g))
        dolu += g + .15
    return [x for x in satirlar if x]


def _belge_kutusu(sl: Slayt, x: float, y: float, g: float, yk: float, metin: str, yer: tuple[str, str],
                  punto: int = GOVDE) -> None:
    """Acilabilen belge dolu, sette bulunmayan belge cerceveli kutudur."""
    ana, bag = sl.sunum.palet["ana"], sl.sunum.bag(yer)
    sl.kutu(x, y, g, yk, metin, ana if bag else None, "FFFFFF" if bag else ana, punto, True, cizgi=ana, **bag)


def _madde_slaydi(s: Sunum, grup: list[dict[str, Any]], anahtar: str, petekler: Any) -> None:
    """Solda petekler ve 'Ne yapiyoruz?', sagda madde etiketleri, icerik tablosu ve referans dokumanlar."""
    ek = "" if s.dil == "tr" else "_en"
    ilk, c, palet = grup[0], s.c, s.palet
    on = f"{ilk['standart'].split(':')[0]} " if madde_matrisi.kendi_yapisi(ilk) else ""
    baslik = f"{on}{c('Madde')} {ilk['madde']}: {madde_matrisi.grup_adi(grup, ek)}"
    x0, g0 = 9.0, 23.9

    etiketler, x, y = [], x0, 2.45
    for m in grup:
        metin = f"{m['standart']}  {m['madde']}"
        g = _en(metin, KUCUK, True) * _KELIME_PAYI + 2 * _KENAR
        if x > x0 and x + g > x0 + g0:
            x, y = x0, y + .85
        etiketler.append((x, y, g, metin))
        x += g + .2
    y0 = y + .95

    kodlar = list({yer[0]: yer for m in grup for yer in map(tuple, m["yerler"])}.values())
    cipler = _cip_satirlari(kodlar, g0 - 4.8)
    cip_sayfalari = [cipler[i:i + 2] for i in range(0, len(cipler), 2)]
    ref_boyu = max((len(p) for p in cip_sayfalari), default=0) * (_CIP_BOYU + .1)
    alt = 17.6 - (ref_boyu + .2 if cip_sayfalari else .1)

    yapilan, satirlar = _madde_icerigi(s, grup)
    durum = _ortak_durum(grup)
    hucreler = [([[c(a)], o], {1: durum} if a == "Durum" else {}) for a, o in satirlar]
    for punto in (GOVDE, KUCUK):                             # tek slayda sigan en buyuk boy
        solda = _sayfala([f"• {m}" for m in yapilan], 8.2 - 2 * _KENAR, 4.8 - 2 * _DIKEY, punto)
        artan = [o for sayfa in solda[1:] for o in sayfa]        # sol kutuya sigmayan cumle tablonun basina girer
        devami = [([[f"{c('Ne yapıyoruz?')} ({c('devam')})"], artan], {})] if artan else []
        tablolar = _tablo_sayfalari(devami + hucreler, [4.2, g0 - 4.2], alt - y0, punto, (0,), c("devam"))
        if len(tablolar) == 1:
            break
    for n in range(max(len(tablolar), len(cip_sayfalari))):
        sl = Slayt(s, baslik + (f" ({c('devam')})" if n else ""), anahtar)
        petekler(sl)
        for ex, ey, eg, metin in etiketler:
            sl.kutu(ex, ey, eg, .76, metin, palet["ana"], "FFFFFF", KUCUK, True, orta=True)
        if not n:
            sl.kutu(.45, 11.9, 8.2, .8, c("Ne yapıyoruz?"), palet["zemin"], palet["ana"], GOVDE, True)
            sl.kutu(.45, 12.7, 8.2, 4.8, solda[0], cizgi=palet["cizgi"], punto=punto, ust=True)
        if n < len(tablolar):
            _tablo(sl, x0, y0, [(c("Konu"), 4.2), (c("Bizde nasıl"), g0 - 4.2)], tablolar[n], punto)
        if n < len(cip_sayfalari):
            ry = 17.6 - ref_boyu
            sl.kutu(x0, ry, 4.6, _CIP_BOYU, c("Referans doküman"), palet["zemin"], palet["ana"], KUCUK, True)
            for i, satir in enumerate(cip_sayfalari[n]):
                cx = x0 + 4.8
                for yer, g in satir:
                    _belge_kutusu(sl, cx, ry + i * (_CIP_BOYU + .1), g, _CIP_BOYU, yer[0], yer, KUCUK)
                    cx += g + .15


# ------------------------------------------------------------------ Ek A

_KONTROL_SUTUNLARI = (("Kontrol", 7.9), ("Nasıl uygulanıyor", 11.2), ("Doküman", 5.0), ("Sorumlu", 4.0), ("Durum", 2.97))


def _kontrol_satiri(s: Sunum, x: dict[str, Any]) -> tuple[list[list[Any]], dict[int, str]]:
    ek, c = "" if s.dil == "tr" else "_en", s.c
    nasil = list(x["nasil"])
    if not nasil and x["surec"]:
        nasil = [f"{c('Süreç')}: {', '.join(y.split(' ', 1)[1] for y in x['surec'])}"]
    if not nasil and x["dokuman"]:
        nasil = [f"{c('Uygulama şu dokümanlarda tanımlıdır')}."]
    nasil = nasil or [_yer_tutucu(s, "bu kontrolün nasıl uygulandığı")]
    if x["kanit"]:
        nasil.append(f"{c('Kanıt')}: {x['kanit']} ({x['kanit_tarihi'] or c('tarih yok')})")
    if x["aciklama"]:
        nasil.append(x["aciklama"])
    nasil += _kpi_metinleri(s, x["kpi"])
    hucreler = [[f"{x['madde']} {x['ad' + ek]}"], nasil, _dokumanlar(x),
                [y for y in x["sorumlu"].split("; ") if y], [c(x["durum"])]]
    return hucreler, {4: x["durum"]}


# ------------------------------------------------------------------ listeler

def _liste_slaytlari(s: Sunum, baslik: str, anahtar: str, girisler: list[tuple[str, str, dict[str, str]]]) -> None:
    """Tiklanan liste: (metin, sol serit rengi, baglanti). Iki sutun; metin kesilmez, sigmayan sonraki slayda gecer."""
    sutun_g = ALAN / 2
    sayfalar: list[list[Any]] = [[]]
    sutun, y = 0, UST
    for metin, renk, bag in girisler:
        boy = _boy([metin], sutun_g - .55 - 2 * _KENAR, 13) + 2 * _DIKEY
        if y + boy > ALT:
            sutun, y = sutun + 1, UST
            if sutun == 2:
                sayfalar.append([])
                sutun = 0
        sayfalar[-1].append((SOL + sutun * sutun_g, y, boy, metin, renk, bag))
        y += boy + .1
    for n, sayfa in enumerate(sayfalar, start=1):
        sl = Slayt(s, baslik + (f" ({n}/{len(sayfalar)})" if len(sayfalar) > 1 else ""), anahtar)
        for x, y, boy, metin, renk, bag in sayfa:
            sl.kutu(x, y, .25, boy, "", renk)
            sl.kutu(x + .25, y, sutun_g - .55, boy, metin, s.palet["zemin"], ys_gorsel.okunur(s.palet["zemin"], s.palet["ana"]), 13, **bag)


# ------------------------------------------------------------------ organizasyon semasi

_EN_COK_SUTUN, _EN_COK_DUZEY = 8, 4
Dugum = tuple                                               # (birim sozlugu veya None, [alt dugumler])


def _agac(birimler: list[dict[str, Any]]) -> Dugum:
    def dal(b: dict[str, Any]) -> Dugum:
        return b, [dal(x) for x in birimler if x.get("bagli") == b["birim"]]
    return None, [dal(b) for b in birimler if not b.get("bagli")]


def _yaprak(d: Dugum) -> int:
    return sum(map(_yaprak, d[1])) or 1


def _derinlik_kes(d: Dugum, duzey: int, tasan: list[Dugum]) -> Dugum:
    """Dorduncu duzeyin altindaki dallar ayri slayta alinir."""
    if duzey == _EN_COK_DUZEY and d[1]:
        tasan.append(d)
        return d[0], []
    return d[0], [_derinlik_kes(a, duzey + 1, tasan) for a in d[1]]


def _genislik_bol(d: Dugum) -> list[Dugum]:
    """Sekiz sutunu asan agac, ust birimi yineleyerek parcalara bolunur."""
    if _yaprak(d) <= _EN_COK_SUTUN:
        return [d]
    gruplar: list[list[Dugum]] = [[]]
    for parca in (p for a in d[1] for p in _genislik_bol(a)):
        if gruplar[-1] and sum(map(_yaprak, gruplar[-1])) + _yaprak(parca) > _EN_COK_SUTUN:
            gruplar.append([])
        gruplar[-1].append(parca)
    return [(d[0], g) for g in gruplar]


def _sema_sayfalari(birimler: list[dict[str, Any]]) -> list[Dugum]:
    kuyruk, sayfalar = [_agac(birimler)], []
    while kuyruk:
        d = kuyruk.pop(0)
        sayfalar += _genislik_bol((d[0], [_derinlik_kes(a, 2 if d[0] else 1, kuyruk) for a in d[1]]))
    return sayfalar


def _duzeyler(d: Dugum, duzey: int = 0, sol: int = 0, sonuc: list[Any] | None = None) -> list[tuple[int, float, Dugum]]:
    """[(duzey, sutun cinsinden merkez, dugum)]; adsiz kok cizilmez."""
    sonuc = [] if sonuc is None else sonuc
    if d[0]:
        sonuc.append((duzey, sol + _yaprak(d) / 2, d))
        duzey += 1
    for a in d[1]:
        _duzeyler(a, duzey, sol, sonuc)
        sol += _yaprak(a)
    return sonuc


def _sema_slaytlari(s: Sunum, birimler: list[dict[str, Any]], surecler: list[dict[str, Any]]) -> None:
    """Birim kutulari duzey duzey; surecleri birimin altinda ve surec kartina bagli. Sigmayan surec tabloya gecer."""
    c, palet, sb = s.c, s.palet, {x["no"]: x for x in surecler}
    sayfalar = _sema_sayfalari(birimler)
    bosta = [f"{x['no']} {x['ad']}" for x in surecler if not any(x["no"] in (b.get("surecler") or []) for b in birimler)]
    bosta_metin = f"{c('Birimi belirtilmemiş süreçler')}: {', '.join(bosta)}" if bosta else ""
    bosta_boyu = _boy([bosta_metin], ALAN - 2 * _KENAR, KUCUK) + 2 * _DIKEY if bosta else 0
    bosta_ayri = bosta_boyu > 3
    cizilen: set[str] = set()                               # yinelenen ust birimin surecleri bir kez yazilir
    tasan: list[tuple[str, list[str]]] = []
    for n, sayfa in enumerate(sayfalar, start=1):
        baslik = c("Organizasyon şeması") + (f" ({n}/{len(sayfalar)})" if len(sayfalar) > 1 else "")
        sl = Slayt(s, baslik, "sema")
        dugumler = _duzeyler(sayfa)
        sutun = ALAN / max(_EN_COK_SUTUN / 2, _yaprak(sayfa))
        g = min(sutun - .2, 6.5)
        x0 = SOL + (ALAN - sutun * _yaprak(sayfa)) / 2
        birim_boyu = max([1.2] + [_boy([d[0]["birim"]], g - 2 * _KENAR, KUCUK, True) + 2 * _DIKEY for *_, d in dugumler])
        liste = {d[0]["birim"]: [] if d[0]["birim"] in cizilen else
                 [(no, f"{no} {sb[no]['ad']}") for no in d[0].get("surecler") or [] if no in sb] for *_, d in dugumler}
        cizilen |= set(liste)
        boy = {m: _boy([m], g - 2 * _KENAR, KUCUK) + 2 * _DIKEY for v in liste.values() for _, m in v}
        duzey_sayisi = 1 + max(duzey for duzey, *_ in dugumler)
        alt = ALT - (bosta_boyu + .3 if bosta and not bosta_ayri and n == len(sayfalar) else 0)

        def yukseklikler(en_cok: int) -> list[float]:
            return [birim_boyu + max(sum(boy[m] + .1 for _, m in liste[d[0]["birim"]][:en_cok])
                                     for z, _, d in dugumler if z == duzey) for duzey in range(duzey_sayisi)]
        en_cok = max(map(len, liste.values()), default=0)
        while en_cok and UST + .3 + sum(yukseklikler(en_cok)) + .9 * (duzey_sayisi - 1) > alt:
            en_cok -= 1
        ustler, y = [], UST + .3
        for h in yukseklikler(en_cok):
            ustler.append(y)
            y += h + .9
        yer = {d[0]["birim"]: (x0 + merkez * sutun, ustler[z]) for z, merkez, d in dugumler}
        for ad, (mx, uy) in yer.items():                     # once cizgiler: kutular ustte kalir
            for alt_dal in sorted(next(d for *_, d in dugumler if d[0]["birim"] == ad)[1], key=lambda a: a[0].get("bag", "duz") != "duz"):
                b = alt_dal[0]
                ax, ay = yer[b["birim"]]
                kesik = b.get("bag") in ("kesik", "teyit")
                for x1, y1, x2, y2 in ((mx, uy + birim_boyu, mx, ay - .7), (mx, ay - .7, ax, ay - .7), (ax, ay - .7, ax, ay)):
                    sl.cizgi(x1, y1, x2, y2, GRI, kesik)
                if b.get("bag") == "teyit":
                    sl.kutu(ax + .1, ay - .76, 3.3, .76, c("[teyit]"), yazi=palet["vurgu"], punto=KUCUK, kalin=True)
        for ad, (mx, uy) in yer.items():
            sl.kutu(mx - g / 2, uy, g, birim_boyu, ad, palet["ana"], "FFFFFF", KUCUK, True, orta=True, cizgi=palet["ana"])
            sy = uy + birim_boyu + .1
            for no, metin in liste[ad][:en_cok]:
                kart = s.baglantilar.get(sb[no]["kart"])
                sl.kutu(mx - g / 2, sy, g, boy[metin], metin, palet["zemin"], ys_gorsel.okunur(palet["zemin"], palet["ana"]), KUCUK,
                        orta=True, cizgi=palet["cizgi"], adres=kart)
                sy += boy[metin] + .1
            if liste[ad][en_cok:]:
                tasan.append((ad, [no for no, _ in liste[ad][en_cok:]]))
        if bosta and not bosta_ayri and n == len(sayfalar):
            sl.kutu(SOL, ALT - bosta_boyu, ALAN, bosta_boyu, bosta_metin, cizgi=palet["cizgi"], punto=KUCUK)

    def surec_ogeleri(nolar: list[str]) -> list[tuple[str, tuple[str, str]]]:
        return [(f"{no} {sb[no]['ad']}", (sb[no]["kart"], "")) for no in nolar]
    satirlar = [([[ad], surec_ogeleri(nolar)], {}) for ad, nolar in tasan]
    if bosta and bosta_ayri:
        satirlar.append(([[c("Birimi belirtilmemiş süreçler")], surec_ogeleri([x.split(" ", 1)[0] for x in bosta])], {}))
    if satirlar:
        _tablo_slaytlari(s, c("Organizasyon şeması: süreçler"), "sema", (("Birim", 9.0), ("Süreçler", ALAN - 9.0)), satirlar)


def _rol_tablosu(s: Sunum, profil: dict[str, Any], surecler: list[dict[str, Any]]) -> None:
    """Organizasyon alani bos ise: profildeki roller, yoksa surec sahipleri."""
    roller = profil.get("roller") or [{"unvan": r} for r in dict.fromkeys(x["sahip_rol"] for x in surecler)]
    satirlar = [([[r.get("unvan") or ""], [r.get("sorumluluk") or ""],
                  [f"{x['no']} {x['ad']}" for x in surecler if x["sahip_rol"] == r.get("unvan")]], {}) for r in roller]
    satirlar = satirlar or [([[_yer_tutucu(s, "roller ve sorumluluklar")], [], []], {})]
    _tablo_slaytlari(s, s.c("Roller ve sorumluluklar"), "sema", (("Rol", 7.0), ("Sorumluluk", 14.0), ("Süreçler", ALAN - 21.0)),
                     satirlar)


def _surec_listesi(s: Sunum, surecler: list[dict[str, Any]]) -> None:
    satirlar = [([[x["no"]], [x["ad"]], [x["sahip_rol"]], [ys_dil.deger(x["tur"], s.dil)], [x["kart"]]], {}) for x in surecler]
    _tablo_slaytlari(s, s.c("Süreç listesi"), "surecler", (("No", 2.6), ("Süreç", 12.0), ("Sorumlu", 8.0), ("Tür", 4.67), ("Kart", 3.8)),
                     satirlar)


# ------------------------------------------------------------------ anlati (el kitabinin metin bolumleri)

def _anlati_bolumleri(ogeler: list[tuple[str, Any]]) -> list[tuple[int, str, list[tuple[str, Any]]]]:
    """[(ana bolum sirasi, baslik, ogeler)]; her h1 ve h2 ayri slayttir, baslik numarasi atilir."""
    bolumler: list[tuple[int, str, list[tuple[str, Any]]]] = []
    sira = -1
    for tip, veri in ogeler:
        if tip in ("h1", "h2"):
            sira += tip == "h1"
            bolumler.append((max(sira, 0), re.sub(r"^\d+\.\s+", "", veri), []))
        elif bolumler:
            bolumler[-1][2].append((tip, veri))
        else:
            raise ValueError("El kitabı metni başlıksız başlıyor")
    return bolumler


class _BosSlayt:
    """Cizmeden yer hesaplamak icin."""

    def __init__(self, sunum: Sunum):
        self.sunum = sunum

    def kutu(self, *_a: Any, **_k: Any) -> None:
        pass


class _Akis:
    """Ogeleri yukaridan asagi dizer; sigmayan "(devam)" slaydina gecer. puntolar: (paragraf, kart)."""

    def __init__(self, s: Sunum, baslik: str, anahtar: str, puntolar: tuple[int, int], deneme: bool = False):
        self.s, self.baslik, self.anahtar, self.sl, self.y = s, baslik, anahtar, None, UST
        self.puntolar, self.deneme, self.sayfa = puntolar, deneme, 0

    def yer(self, boy: float) -> tuple[Any, float]:
        if self.sl is None or self.y + boy > ALT + .001:
            self.sayfa += 1
            self.sl = _BosSlayt(self.s) if self.deneme else Slayt(
                self.s, self.baslik + (f" ({self.s.c('devam')})" if self.sl else ""), self.anahtar)
            self.y = UST
        y, self.y = self.y, self.y + boy + .3
        return self.sl, y


def _anlati_slaytlari(s: Sunum, baslik: str, anahtar: str, ogeler: list[tuple[str, Any]]) -> None:
    """Icerik tek slayta sigiyorsa en buyuk yazi boyu secilir; sigmiyorsa en kucuk boyla devam slaydi acilir."""
    boylar = ((20, 18), (18, 16), (16, GOVDE))
    for boy in boylar:
        akis = _Akis(s, baslik, anahtar, boy, deneme=True)
        _anlati_diz(akis, ogeler)
        if akis.sayfa == 1:
            break
    _anlati_diz(_Akis(s, baslik, anahtar, boy), ogeler)


def _anlati_diz(akis: _Akis, ogeler: list[tuple[str, Any]]) -> None:
    s, c, tam, punto = akis.s, akis.s.c, ALT - UST, akis.puntolar[0]
    sira = 0        # numarali listede son madde numarasi
    for tip, veri in ogeler:
        if tip in ("p", "h3", "not", "doldurulacak"):
            metin = f"{c('[DOLDURULACAK]')} {veri}" if tip == "doldurulacak" else veri
            kalin = tip == "h3"
            for (parca,) in _sayfala([metin], ALAN - 2 * _KENAR, tam - 2 * _DIKEY, punto, kalin):
                boy = _boy([parca], ALAN - 2 * _KENAR, punto, kalin) + 2 * _DIKEY
                sl, y = akis.yer(boy)
                sl.kutu(SOL, y, ALAN, boy, parca, s.palet["zemin"] if tip == "not" else None, s.palet["ana"] if kalin else METIN, punto, kalin,
                        cizgi=s.palet["vurgu"] if tip in ("not", "doldurulacak") else None)
        elif tip == "madde":
            _kartlar(akis, veri)
        elif tip in ("numara", "numara_devam"):
            sira = sira if tip == "numara_devam" else 0
            _kartlar(akis, [f"{i}. {x}" for i, x in enumerate(veri, sira + 1)])
            sira += len(veri)
        elif tip in ("tablo", "tanimlar"):
            _anlati_tablosu(akis, *((veri[0], veri[1], veri[2] if len(veri) > 2 else None) if tip == "tablo"
                                    else ([c("Terim"), c("Tanım")], veri, [1, 3])))
        elif tip == "koprular":
            g = (ALAN - .5) / 2
            metinler = [os.path.splitext(os.path.basename(s.baglantilar.get(kod, "")))[0] or f"{kod} {s.adlar.get(kod, '')}".strip()
                        for kod, _ in veri]
            boy = max(_boy([m], g - 2 * _KENAR, GOVDE, True) for m in metinler) + 2 * _DIKEY + .3
            for i in range(0, len(veri), 2):
                sl, y = akis.yer(boy)
                for j, (metin, (kod, _)) in enumerate(zip(metinler[i:i + 2], veri[i:i + 2])):
                    _belge_kutusu(sl, SOL + j * (g + .5), y, g, boy, metin, (kod, ""))
        else:
            raise ValueError(f"El kitabında desteklenmeyen öge: {tip}")


def _kartlar(akis: _Akis, maddeler: list[str]) -> None:
    """Liste maddeleri kart olur; "Baslik: aciklama" bicimindeki maddede baslik kalin yazilir."""
    sutun = 1 if len(maddeler) <= 3 else 2
    g = (ALAN - .5 * (sutun - 1)) / sutun
    ic, palet, punto = g - .2 - 2 * _KENAR, akis.s.palet, akis.puntolar[1]
    kartlar = []                                            # (baslik, metin, baslik boyu, metin boyu)
    for x in maddeler:
        m = re.match(r"([^:]{3,90}):\s+(.{8,})$", x, re.S)
        bas, metin = m.groups() if m else ("", x)
        if bas:
            metin = (tr_upper(metin[0]) if akis.s.dil == "tr" else metin[0].upper()) + metin[1:]
        for n, (parca,) in enumerate(_sayfala([metin], ic, (ALT - UST) - 3, punto)):
            b = bas if n == 0 else ""
            kartlar.append((b, parca, _boy([b], ic, punto, True) + 2 * _DIKEY if b else 0, _boy([parca], ic, punto) + 2 * _DIKEY))
    for i in range(0, len(kartlar), sutun):
        sira = kartlar[i:i + sutun]
        boy = max(b + m for _, _, b, m in sira) + .2
        sl, y = akis.yer(boy)
        for j, (bas, metin, b, m) in enumerate(sira):
            x = SOL + j * (g + .5)
            sl.kutu(x, y, g, boy, "", palet["zemin"])
            sl.kutu(x, y, .2, boy, "", palet["ana"])
            if bas:
                sl.kutu(x + .2, y + .1, g - .2, b, bas, yazi=palet["ana"], punto=punto, kalin=True)
            sl.kutu(x + .2, y + .1 + b, g - .2, boy - b - .2, metin, punto=punto, ust=bool(bas))


def _anlati_tablosu(akis: _Akis, basliklar: list[str], satirlar: list[list[str]], oranlar: list[float] | None) -> None:
    oranlar = oranlar or [1] * len(basliklar)
    genislik = [ALAN * o / sum(oranlar) for o in oranlar]
    punto = GOVDE if len(basliklar) <= 4 else KUCUK
    dizi = []                                               # (yukseklik, hucre ogeleri)
    for satir in satirlar:
        sayfali = [_sayfala([str(h)], g - .4, ALT - UST - 1.5, punto, i == 0) for i, (h, g) in enumerate(zip(satir, genislik))]
        for n in range(max(map(len, sayfali))):
            parca = [p[n] if n < len(p) else [] for p in sayfali]
            dizi.append((max(_boy(h, g - .4, punto, i == 0) for i, (h, g) in enumerate(zip(parca, genislik))) + 2 * _DIKEY, parca))
    while dizi:
        if akis.sl is None or akis.y + .9 + dizi[0][0] > ALT:
            akis.yer(ALT - UST)                             # yeni slayt ac
            akis.y = UST
        n, boy = 0, .9
        while n < len(dizi) and akis.y + boy + dizi[n][0] <= ALT + .001:
            boy, n = boy + dizi[n][0], n + 1
        sl, y = akis.yer(boy)
        _tablo(sl, SOL, y, list(zip(basliklar, genislik)), [(b, h, {}) for b, h in dizi[:n]], punto)
        dizi = dizi[n:]


def _dokuman_bilgisi(s: Sunum) -> list[tuple[str, Any]]:
    """Dokuman kontrol alanlari ve revizyon gecmisi, anlati ogeleri olarak."""
    k, c = s.kimlik, s.c
    alanlar = (("Doküman No", k.kod), ("Doküman Adı", k.ad), ("Revizyon No", k.revizyon), ("Yayın / Revizyon Tarihi", k.tarih),
               ("Durum", k.durum), ("Hazırlayan", k.hazirlayan), ("Kontrol Eden", k.kontrol_eden), ("Onaylayan", k.onaylayan),
               ("Sahip (Rol)", k.sahip_rol), ("Gözden Geçirme", k.gozden_gecirme), ("Gizlilik Derecesi", k.gizlilik),
               ("Erişim Grubu", k.erisim_grubu), ("Saklama Süresi", k.saklama_suresi))
    return [("tablo", ([c("Alan"), c("Değer")], [[c(a), d] for a, d in alanlar if d], [1, 3])),
            ("tablo", ([c("Rev."), c("Tarih"), c("Değişiklik Açıklaması"), c("Yapan")],
                       [[k.revizyon, k.tarih, k.kapsam_notu or (c("İlk yayın") if k.revizyon == "00" else c("[DOLDURULACAK]")),
                         k.hazirlayan]], [1, 2, 5, 3]))]


def onayli_gorseller(profil: dict[str, Any], kok: str | None = None) -> dict[str, str]:
    """{bolum anahtari: dosya}. Onay tarihi veya dosyasi olmayan gorsel girmez; sunum_gorseli kapaktir."""
    kk = profil.get("kurumsal_kimlik") or {}
    adaylar = {"kapak": kk.get("sunum_gorseli"), **(kk.get("sunum_gorselleri") or {})}
    sonuc = {}
    for ad, g in adaylar.items():
        yol = hafiza.profil_yolu_coz((g or {}).get("yol"), kok)
        if yol and g.get("onay_tarihi") and os.path.isfile(yol):
            sonuc[ad] = yol
    return sonuc


def _xy(no: str) -> str:
    return ".".join(no.split(".")[:2])


def _alt_petegi(s: Sunum, grup_listesi: list[list[dict[str, Any]]], no: str) -> list[str]:
    """Petekte 'X.Y' ve kisa adi; adi bilinmeyen maddede yalniz numara."""
    stdler = [x["std"] for g in grup_listesi for x in g]
    ad = next((t[no] for std in stdler if no in (t := _STANDART_PETEGI.get(std, {}))), None) or _ALT_PETEGI.get(no)
    if no.startswith("10."):
        adlar = " ".join(x["ad"] for g in grup_listesi for x in g).lower()
        ad = ("Düzeltici faaliyet", "Corrective") if "düzeltici" in adlar else \
             ("Sürekli iyileştirme", "Improve") if "sürekli" in adlar else None
    return [no, ad[s.dil != "tr"]] if ad else [no]


def _bolumleri_kur(s: Sunum, matris: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Sunum bolumleri. Her bolum: anahtar, gorsel, baslik, petek, yer (haritada), gruplar, alt (kendi yapisi), temalar.

    cocuklar: acilistaki ve madde slaytlarindaki petekler [(metin, hedef)].
    """
    ortak, ayri, temalar = madde_matrisi.grupla(matris)
    dil, c = int(s.dil != "tr"), s.c
    bolumler = []
    for no, yer in _BOLUM_YERI.items():
        gruplar = [(f"m{i}", g) for i, g in enumerate(ortak) if int(g[0]["madde"].split(".")[0]) == no]
        if not gruplar:
            continue
        cocuklar = []
        for xy in dict.fromkeys(_xy(g[0]["madde"]) for _, g in gruplar):
            uyeler = [(a, g) for a, g in gruplar if _xy(g[0]["madde"]) == xy]
            cocuklar.append((_alt_petegi(s, [g for _, g in uyeler], xy), uyeler[0][0]))
        ad = _BOLUM_PETEGI[no][dil]
        bolumler.append({"anahtar": f"b{no}", "gorsel": str(no), "baslik": f"{_BOLUM_SOZU[s.dil != 'tr']} {no}: {c(BOLUMLER[no])}",
                         "petek": [str(no), ad], "harita": [str(no), ad], "yer": yer, "gruplar": gruplar, "cocuklar": cocuklar,
                         "alt": {}, "temalar": {}})
    for std, anahtar, ad, yer in _YANLAR:
        kendi = [(f"{anahtar}m{i}", g) for i, g in enumerate(ayri) if g[0]["std"] == std]
        tema = {t: ks for t, ks in temalar.items() if ks[0]["std"] == std}
        if not kendi and not tema:
            continue
        standart = (kendi[0][1] if kendi else next(iter(tema.values())))[0]["standart"]
        alt: dict[int, list[Any]] = {}
        for a, g in kendi:
            alt.setdefault(int(g[0]["madde"].split(".")[0]), []).append((a, g))
        cocuklar = [([str(n), _SIKAYET_PETEGI[n][dil]] if std == "iso-10002" else [str(n)], f"{anahtar}-{n}") for n in alt]
        for t, kontroller in tema.items():
            no = t.split("|")[1]
            kisa = [c("Ek A dışı")] if no == madde_matrisi.EK_DISI else \
                [no, *([_TEMA_PETEGI[std][no][dil]] if no in _TEMA_PETEGI.get(std, {}) else [])]
            haric = all(x["durum"] == "Uygulanamaz" for x in kontroller)
            cocuklar.append((kisa, f"haric-{anahtar}" if haric else t))
        ekler = "/".join(sorted({t.split("|")[1][0] for t in tema if not t.endswith(madde_matrisi.EK_DISI)}) or ["A"])
        kod = std.removeprefix("iso-")
        baslik = f"{standart} {c('Ek')} {ekler}: {c('kontroller')}" if tema else f"{standart} {c('maddeleri')}"
        bolumler.append({"anahtar": anahtar, "gorsel": kod, "baslik": baslik, "petek": ad[dil].split(), "yer": yer,
                         "harita": [ad[dil], f"{kod} {c('Ek')} {ekler}" if tema else kod], "gruplar": kendi, "cocuklar": cocuklar,
                         "alt": alt, "temalar": tema, "ekler": ekler, "standart": standart})
    return bolumler


def _kapak(s: Sunum, profil: dict[str, Any], matris: list[dict[str, Any]], gorsel: str | None) -> None:
    c, k = s.c, s.kimlik
    sl = Slayt(s, k.ad, "kapak", sade=True)
    if gorsel:
        sl.resim(gorsel, 20.4, 0, GENISLIK - 20.4, YUKSEKLIK, c("Kapak görseli"))
    else:
        ys_gorsel.desen(sl, 20.4, 0, GENISLIK - 20.4, YUKSEKLIK, s.palet)
    ys_gorsel.altigen(sl, 18.0, 5.9, 2.8, c("Haritaya git"), s.palet["vurgu"], "FFFFFF", KUCUK, hedef="harita")
    sl.kutu(SOL, 7.3, 18, 1.3, s.firma, yazi=s.palet["vurgu"], punto=24, kalin=True)
    sl.kutu(SOL, 8.7, 18, 2.0, ", ".join(dict.fromkeys(x["standart"] for x in matris)), punto=18, ust=True)
    kapsam = (profil.get("kapsam") or {}).get("metin" if s.dil == "tr" else "metin_en") or ""
    if kapsam:
        sl.kutu(SOL, 10.9, 18, 4.6, [c("Kapsam"), kapsam], ust=True, kisalt=True)
    satir = [k.kod, f"{c('Rev.')} {k.revizyon}", k.tarih]
    satir += [f"{c(a)}: {d}" for a, d in (("Hazırlayan", k.hazirlayan), ("Onaylayan", k.onaylayan)) if d]
    sl.kutu(SOL, 16.0, 18, 1.4, "  |  ".join(x for x in satir if x), yazi=GRI, punto=KUCUK)


def _ana_harita(s: Sunum, profil: dict[str, Any], bolumler: list[dict[str, Any]]) -> None:
    """Ortada yonetim sistemi, cevresinde bolumler; yanlarda kapsamdaki ekler ve dizinler."""
    c, palet, g, mx, my = s.c, s.palet, 5.0, 21.6, 10.3
    sl = Slayt(s, c("Ana harita"), "harita", harita=False)
    sl.kutu(.8, 3.1, 8.4, 14.3, "", palet["zemin"])
    sl.kutu(1.2, 3.4, 7.6, 1.0, c("Nasıl gezinilir?"), yazi=ys_gorsel.okunur(palet["zemin"], palet["vurgu"]), punto=16, kalin=True)
    sl.kutu(1.2, 4.6, 7.6, 12.4, [c("Bir altıgene tıklayın: bölümün ilk slaydı açılır."),
                                  c("Sol üstteki peteklerde koyu renkli altıgen bulunduğunuz konudur."),
                                  c("Her slayttaki Ana harita altıgeni bu sayfaya döner."),
                                  c("Doküman koduna tıklayınca doküman açılır. Bunun için klasör yapısını bozmayın.")],
            yazi=ys_gorsel.okunur(palet["zemin"], METIN), punto=GOVDE, ust=True)

    def petek(yer: tuple[float, float], metin: Any, dolgu: str, yazi: str, hedef: str | None = None) -> None:
        ys_gorsel.altigen(sl, mx + yer[0] * (g + .14), my + yer[1] * (g * ys_gorsel.ORAN + .14), g, metin, dolgu, yazi, GOVDE,
                          cizgi=palet["ana"], hedef=hedef)
    firma = (profil.get("firma") or {}).get("kisa_ad") or ""
    petek((0, 0), [x for x in (firma, c("Yönetim Sistemi")) if x], palet["vurgu"], "FFFFFF")
    for b in bolumler:
        ana = b["anahtar"].startswith("b")
        petek(b["yer"], b["harita"], palet["ana"] if ana else palet["zemin"], "FFFFFF" if ana else palet["ana"], b["anahtar"])
    petek((-1.5, 1), c("Dizinler"), "FFFFFF", palet["ana"], "dizin")


def _petekler(s: Sunum, bolum: dict[str, Any], secili: str) -> Any:
    """Madde slaydinin sol ustundeki petek kumesi."""
    return lambda sl: ys_gorsel.kume(sl, 4.55, 7.1, 3.4, s.palet, (bolum["petek"], bolum["anahtar"]), bolum["cocuklar"], secili)


def _bolum_acilisi(s: Sunum, bolum: dict[str, Any], sira: int, gorsel: str | None) -> None:
    """Solda alt madde petekleri, sagda bolum gorseli veya petek deseni."""
    c, cocuklar = s.c, bolum["cocuklar"]
    izgara = len(cocuklar) > len(ys_gorsel.HALKA)
    sl = Slayt(s, bolum["baslik"], bolum["anahtar"], yer=(SOL, 15.3, 13.0, 1.5) if izgara else (SOL, 13.3, 13.0, 1.7), alt=14.6)
    if gorsel:
        sl.resim(gorsel, 15.0, 0, GENISLIK - 15.0, YUKSEKLIK, f"{c('Bölüm görseli')}: {bolum['baslik']}")
    else:
        ys_gorsel.desen(sl, 15.0, 0, GENISLIK - 15.0, YUKSEKLIK, s.palet, sira)
    if izgara:
        ys_gorsel.izgara(sl, .9, 2.8, 4.0, 4, s.palet, cocuklar)
        return
    ys_gorsel.kume(sl, 7.4, 8.1, 3.53, s.palet, (bolum["petek"], bolum["anahtar"]), cocuklar)
    maddeler = [_ortak_durum(g) for _, g in bolum["gruplar"]]                       # ortak madde bir kez sayilir
    kontroller = [m["durum"] for ks in bolum["temalar"].values() for m in ks]
    sayilar = [f"{c(ad)}: {len(x)}" for ad, x in (("Madde sayısı", maddeler), ("Kontrol sayısı", kontroller)) if x]
    ozet = [f"{c(d)}: {n}" for d in madde_matrisi.DURUMLAR if (n := (maddeler + kontroller).count(d))]
    sl.kutu(SOL, 15.2, 13.0, 2.0, ["  ·  ".join(sayilar), "  ·  ".join(ozet)],
            s.palet["zemin"], ys_gorsel.okunur(s.palet["zemin"], s.palet["ana"]), GOVDE, ust=True)


def _ek_slaytlari(s: Sunum, bolum: dict[str, Any], adlar: dict[str, str]) -> None:
    """Tema tablolari, sonra haric tutulan kontroller gerekcesiyle."""
    ek = "" if s.dil == "tr" else "_en"
    haric = []
    for t, kontroller in bolum["temalar"].items():
        haric += [x for x in kontroller if x["durum"] == "Uygulanamaz"]
        satirlar = [_kontrol_satiri(s, x) for x in kontroller if x["durum"] != "Uygulanamaz"]
        if satirlar:
            _tablo_slaytlari(s, adlar[t], t, _KONTROL_SUTUNLARI, satirlar, (0, 4), EN_COK_KONTROL)
    if haric:
        _tablo_slaytlari(s, f"{bolum['standart']} {s.c('Ek')} {bolum['ekler']}: {s.c('hariç tutulan kontroller')}",
                         f"haric-{bolum['anahtar']}", (("Kontrol", 11.0), ("Hariç Tutma Gerekçesi", ALAN - 11.0)),
                         [([[f"{x['madde']} {x['ad' + ek]}"], [x["aciklama"]]], {}) for x in haric])


def _anlati_yeri(ad: str, h1_sirasi: int, ust_madde: str | None) -> str | None:
    """Anlati basliginin maddesi ('4.2') veya bolumu ('5'); hicbiri degilse None (dizinler)."""
    kucuk = hafiza._tr_lower(ad)
    eslesen = next((m for m, desen in _BASLIK_MADDE if re.search(desen, kucuk)), None)
    if eslesen:
        return eslesen
    if ust_madde:
        return ust_madde.split(".")[0]
    return "4" if h1_sirasi < 3 else None


def el_kitabi_uret(profil: dict[str, Any], surecler: list[dict[str, Any]], matris: list[dict[str, Any]], yol: str,
                   kimlik: Kimlik, anlati: list[tuple[str, Any]], logo: str | None = None,
                   baglantilar: dict[str, str] | None = None, gorseller: dict[str, str] | None = None) -> str:
    """YS-EK-01 dosyasini yazar. anlati: render.belge_oku ogeleri. baglantilar: {dokuman kodu: goreli yol}.

    gorseller: onayli_gorseller ciktisi; verilmezse profildeki yollar oldugu gibi kullanilir.
    """
    s = Sunum(profil, logo, kimlik, baglantilar)
    c, ek = s.c, "" if s.dil == "tr" else "_en"
    gorseller = onayli_gorseller(profil) if gorseller is None else gorseller
    bolumler = _bolumleri_kur(s, matris)

    # Anlati, organizasyon ve surec listesi: maddesinin, yoksa bolumunun, o da yoksa dizinlerin sonuna girer.
    maddeler = [(a, g[0]["madde"]) for b in bolumler if b["anahtar"].startswith("b") for a, g in b["gruplar"]]
    sonra: dict[str, list[Any]] = {}

    def ekle(yer: str | None, ciz: Any) -> None:
        anahtar = None
        if yer:
            uyan = [a for a, no in maddeler if no == yer or no.startswith(yer + ".")] if "." in yer else []
            anahtar = uyan[-1] if uyan else f"b{yer.split('.')[0]}"
            if not uyan and not any(b["anahtar"] == anahtar for b in bolumler):
                anahtar = None
        sonra.setdefault(anahtar or "DZ", []).append(ciz)

    metinler = [(n, ad, f"a{i}", ogeler) for i, (n, ad, ogeler) in enumerate(_anlati_bolumleri(anlati))]
    for i, (_, ad, anahtar, ogeler) in enumerate(metinler):          # metni olmayan ust baslik ilk alt basliga goturur
        s.ic_bolumler.append((ad, next((x[2] for x in metinler[i:] if x[3]), anahtar)))
    ust: dict[int, str | None] = {}                                   # h1 sirasi: eslestigi madde
    for n, ad, anahtar, ogeler in metinler:
        yer = _anlati_yeri(ad, n, ust.get(n))
        ust.setdefault(n, yer if yer and "." in yer else None)
        if ogeler:
            ekle(yer, lambda a=ad, k=anahtar, o=ogeler: _anlati_slaytlari(s, a, k, o))
    if surecler:
        ekle("4.4", lambda: _surec_listesi(s, surecler))
    birimler = profil.get("organizasyon")
    ekle("5.3", (lambda: _sema_slaytlari(s, birimler, surecler)) if birimler else (lambda: _rol_tablosu(s, profil, surecler)))

    def arkasina(anahtar: str) -> None:
        for ciz in sonra.pop(anahtar, []):
            ciz()

    _kapak(s, profil, matris, gorseller.get("kapak"))
    _ana_harita(s, profil, bolumler)
    dizin = []                                                        # madde dizini girisleri
    for sira, b in enumerate(bolumler):
        _bolum_acilisi(s, b, sira, gorseller.get(b["gorsel"]))
        if b["anahtar"].startswith("b"):
            for a, g in b["gruplar"]:
                _madde_slaydi(s, g, a, _petekler(s, b, next(h for m, h in b["cocuklar"] if m[0] == _xy(g[0]["madde"]))))
                arkasina(a)
        else:
            for no, uyeler in b["alt"].items():
                hedef = f"{b['anahtar']}-{no}"
                ad = f": {_SIKAYET_PETEGI[no][s.dil != 'tr']}" if b["anahtar"] == "MM" else ""
                sl = Slayt(s, f"{b['standart'].split(':')[0]} {_BOLUM_SOZU[s.dil != 'tr']} {no}{ad}", hedef)
                petekler = [([g[0]["madde"], madde_matrisi.grup_adi(g, ek).split(": ")[0].replace("-", " ")], a) for a, g in uyeler]
                y = (UST + ALT - ys_gorsel.izgara_boyu(4.85, 8, len(petekler))) / 2
                ys_gorsel.izgara(sl, 1.3, y, 4.85, 8, s.palet, petekler)
                for a, g in uyeler:
                    _madde_slaydi(s, g, a, _petekler(s, b, hedef))
        adlar = {}
        for t, kontroller in b["temalar"].items():
            standart, no = t.split("|")
            if no == madde_matrisi.EK_DISI:
                adlar[t] = f"{standart} {c('Ek A dışından seçilen önlemler')}"
            else:
                adlar[t] = f"{standart} {c('Ek')} {no} {madde_matrisi.tema_adi(kontroller[0]['std'], no, s.dil)}".strip()
        _ek_slaytlari(s, b, adlar)
        dizin += [(f"{g[0]['standart'].split(':')[0] + ' ' if madde_matrisi.kendi_yapisi(g[0]) else ''}{g[0]['madde']} "
                   f"{madde_matrisi.grup_adi(g, ek)}", DURUM_RENGI[_ortak_durum(g)][0], {"hedef": a}) for a, g in b["gruplar"]]
        dizin += [(adlar[t], DURUM_RENGI[_ortak_durum(ks)][0],
                   {"hedef": f"haric-{b['anahtar']}" if all(x["durum"] == "Uygulanamaz" for x in ks) else t})
                  for t, ks in b["temalar"].items()]
        arkasina(b["anahtar"])

    belgeler = {x["kart"]: f"{c('Süreç Kartı')}: {x['ad']}" for x in surecler}
    belgeler.update(s.adlar)
    ana = s.palet["ana"]
    son_girisler = [(c(ad), s.palet["vurgu"], {"hedef": h}) for ad, h in
                    ((("Doküman dizini", "belgeler"),) if belgeler else ()) + (("Doküman bilgisi", "bilgi"),)]
    son_girisler.append((c("Organizasyon şeması" if birimler else "Roller ve sorumluluklar"), s.palet["vurgu"], {"hedef": "sema"}))
    _liste_slaytlari(s, c("Madde dizini"), "dizin", dizin + son_girisler)
    _liste_slaytlari(s, c("Doküman dizini"), "belgeler",
                     [(f"{kod} {ad}".strip(), ana, {} if kod == s.kimlik.kod else s.bag((kod, ""))) for kod, ad in sorted(belgeler.items())]
                     ) if belgeler else None
    arkasina("DZ")
    _anlati_slaytlari(s, c("Doküman bilgisi"), "bilgi", _dokuman_bilgisi(s))
    return s.kaydet(yol)


def _kaynak_bul(klasor: str) -> tuple[str, str]:
    for kok, altlar, dosyalar in os.walk(klasor):
        altlar.sort()
        if f"{hafiza.EL_KITABI_KODU}.json" in dosyalar and f"{hafiza.EL_KITABI_KODU}.md" in dosyalar:
            return tuple(os.path.join(kok, hafiza.EL_KITABI_KODU + u) for u in (".json", ".md"))
    raise ValueError(f"El kitabının metni bulunamadı: '{klasor}' içinde {hafiza.EL_KITABI_KODU}.json ve "
                     f"{hafiza.EL_KITABI_KODU}.md olmalı (biçim: references/kaynak-yazimi.md)")


class _ArgParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        print(f"HATA: {message}", file=sys.stderr)
        raise SystemExit(1)


def main(argv: list[str] | None = None) -> int:
    hafiza._utf8_konsol()
    ap = _ArgParser(description="El kitabını PowerPoint olarak üretir.")
    ap.add_argument("profil", help="proje_profili.json")
    ap.add_argument("--cikti", required=True, help="Dosyanın yazılacağı klasör (00_Kapsam_ve_El_Kitabi)")
    ap.add_argument("--kaynak", help="El kitabı metninin klasörü (varsayılan: <proje>/03_YS_DOKUMANLARI/_kaynak, yoksa <proje>/_kaynak)")
    ap.add_argument("--tarif", help="Görsel tarifinin yazılacağı dosya (isteğe bağlı)")
    alanlar = ("tarih", "revizyon", "hazirlayan", "onaylayan")
    for alan in alanlar:
        ap.add_argument(f"--{alan}", default="")
    a = ap.parse_args(argv)
    try:
        profil = hafiza.profil_oku(a.profil)
        hatalar = hafiza.profil_dogrula(profil)
        if hatalar:
            raise ValueError("\n".join(hatalar))
        kok, dil = hafiza.proje_koku(a.profil), ys_dil.profil_dili(profil)[0]
        try:
            bekleyen = kapi.bekleyen_belgeler(kok)
        except ValueError as exc:
            print(f"HATA: Ön bilgi kaydı okunamadı: {exc}", file=sys.stderr)
            return 1
        if sorular := bekleyen.get(hafiza.EL_KITABI_KODU):
            eski = hafiza.belge_dizini(kok, dil, a.cikti).get(hafiza.EL_KITABI_KODU)
            print(f"ATLANDI: {hafiza.EL_KITABI_KODU}: bilgi eksik, basılmadı (cevapsız soru: {', '.join(sorular)})"
                  + (f"; eski kopya duruyor: {eski}" if eski else ""))
            return 2
        surecler = surec.surecleri_yukle(kok, profil)
        kk = profil.get("kurumsal_kimlik") or {}
        istisnalar = ys_dil.profil_dili(profil)[1]
        kimlik, anlati = render.belge_oku(*_kaynak_bul(a.kaynak or next(
            (y for y in (os.path.join(kok, "03_YS_DOKUMANLARI", "_kaynak"),) if os.path.isdir(y)), os.path.join(kok, "_kaynak"))),
                                          kurulus=(profil.get("firma") or {}).get("unvan"), dil=dil,
                                          esas_dil=profil.get("esas_dil") or "", istisnalar=istisnalar)
        kimlik = replace(kimlik, **{x: getattr(a, x) for x in alanlar if getattr(a, x)})
        baglantilar = {k.replace(".", "-"): os.path.relpath(y, a.cikti)
                       for k, y in hafiza.belge_dizini(kok, dil, a.cikti).items()}
        baglantilar[kimlik.kod] = kimlik.dosya_adi(".pptx")
        matris = madde_matrisi.matris_kur(profil, surecler)
        logo = hafiza.profil_yolu_coz(kk.get("logo"), kok)
        yol = el_kitabi_uret(profil, surecler, matris, os.path.join(a.cikti, kimlik.dosya_adi(".pptx")), kimlik, anlati, logo,
                             baglantilar, gorseller=onayli_gorseller(profil, kok))
        if a.tarif:
            with open(a.tarif, "w", encoding="utf-8", newline="\n") as f:
                f.write(ys_gorsel.gorsel_tarifi(profil, surecler))
    except (OSError, ValueError) as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 2
    print(f"TAMAM: {yol}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
