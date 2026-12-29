#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ys_pptx.py — Yonetim Sistemi El Kitabi (YS-EK-01) ve Kontroller Eki (YS-SN-01).

El kitabi denetcinin izledigi sirayla gider: kurulus, baglam, ilgili taraflar, kapsam,
surec haritasi, gorev ve iletisim, sonra 4'ten 10'a maddeler. Anlati metni dogrulanmis
kaynaktan (_kaynak/.../YS-EK-01.json + .md), maddeler madde matrisinden
(madde_matrisi.matris_kur) gelir; slayt elle yazilmaz. Ek A kontrolleri ayri dosyadadir
ve el kitabindan acilir; kontrolu olmayan standartta bu dosya uretilmez. Entegre sette
ayni madde tek slayttir ve her standardin kendi madde numarasini tasir.
Sigmayan icerik "(devam)" slaydina gecer; govde en az 12 puntodur.
python-pptx yalniz bu dosyada kullanilir.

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
import madde_matrisi
import render
import surec
import ys_dil
import ys_gorsel
import ys_kimlik
from ys_docx import Kimlik, tr_upper
from ys_xlsx import VARSAYILAN_PALET, Cevirmen

try:
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    from pptx.util import Cm, Pt
except ImportError as exc:
    raise ImportError("Sunum için python-pptx gerekli: pip install python-pptx==1.0.2") from exc

EK_KODU, EK_ADI = "YS-SN-01", "Kontroller Eki"
GENISLIK, YUKSEKLIK = 33.867, 19.05
SOL, ALAN, UST, ALT = 1.4, 31.07, 2.7, 17.4         # icerik alani (cm)
EN_COK_KONTROL, KUCUK, GOVDE = 6, 12, 14
METIN, GRI = "263238", "5A6872"
DURUM_RENGI = {"Uygulanıyor": ("2E7D32", "FFFFFF"), "Kısmen": ("F2C94C", METIN), "Planlandı": ("F2C94C", METIN),
               "Karşılıksız": ("B3261E", "FFFFFF"), "Uygulanamaz": ("6B7780", "FFFFFF")}
_DURUM_SIRASI = ("Karşılıksız", "Planlandı", "Kısmen", "Uygulanıyor", "Uygulanamaz")
BOLUMLER = {4: "Kuruluşun bağlamı", 5: "Liderlik", 6: "Planlama", 7: "Destek", 8: "Operasyon",
            9: "Performans değerlendirme", 10: "İyileştirme"}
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
    """Tek slayt. Olculer cm'dir. hedef: slayt anahtari, adres: dosya yolu."""

    def __init__(self, sunum: "Sunum", baslik: str, anahtar: str | None = None, sade: bool = False):
        self.sunum, self.c = sunum, sunum.c
        self.s = sunum.p.slides.add_slide(sunum.p.slide_layouts[5])
        if anahtar:
            sunum.anahtarlar.setdefault(anahtar, self.s)
        t = self.s.shapes.title
        g = 17.0 if sade else 25.4
        t.left, t.top, t.width, t.height = Cm(SOL), Cm(4.6 if sade else .6), Cm(g), Cm(2.6 if sade else 1.9)
        t.text = baslik
        t.text_frame.word_wrap = True
        t.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        t.text_frame.margin_left = t.text_frame.margin_right = t.text_frame.margin_top = t.text_frame.margin_bottom = 0
        punto = next((b for b in ((44, 36, 28) if sade else (28, 24, 20, 18, 16))
                      if _boy([baslik], g, b, True) <= t.height / 360000), 16)
        p = t.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        self._yazi(p.runs[0], sunum.palet["ana"], punto, True)
        if sunum.logo:
            r = self.s.shapes.add_picture(sunum.logo, 0, 0)
            oran = min(Cm(5.2) / r.width, Cm(1.7) / r.height)
            r.width, r.height = int(r.width * oran), int(r.height * oran)
            r.left, r.top = Cm(SOL) if sade else Cm(SOL + ALAN) - r.width, Cm(1.4 if sade else .7)
        if not sade:
            x0 = 30.3 - len(sunum.dugmeler) * 3.75
            self.kutu(SOL, 17.9, x0 - SOL - .2, .8, sunum.alt_bilgi, yazi=GRI, punto=KUCUK, kisalt=True)
            for i, (ad, bag) in enumerate(sunum.dugmeler):
                self.kutu(x0 + i * 3.75, 17.85, 3.6, .85, self.c(ad), sunum.palet["ana"], "FFFFFF", KUCUK, True,
                          tip="yuvarlak", orta=True, **bag)
            self.kutu(30.4, 17.9, 2.0, .8, str(len(sunum.p.slides)), yazi=GRI, punto=KUCUK, orta=True)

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


class Sunum:
    """dugmeler: alt seritteki [(ad, {"hedef": slayt anahtari} veya {"adres": dosya})]."""

    def __init__(self, profil: dict[str, Any], logo: str | None, kimlik: Kimlik, dugmeler: list[tuple[str, dict[str, str]]],
                 baglantilar: dict[str, str] | None = None):
        self.dil, _ = ys_dil.profil_dili(profil)
        self.c = Cevirmen(self.dil)
        self.palet = {**VARSAYILAN_PALET, **(ys_kimlik.profil_paleti(profil) or {})}
        self.logo = logo
        self.kimlik, self.dugmeler = kimlik.yerel(), dugmeler
        self.baglantilar = baglantilar or {}
        self.adlar = {x["kod"]: x.get("ad") or "" for x in profil.get("dokumanlar") or []}
        self.ic_bolumler: list[tuple[str, str]] = []          # (baslik, slayt anahtari): bu dosyanin kendi bolumleri
        self.firma = (profil.get("firma") or {}).get("unvan", "")
        self.alt_bilgi = f"{self.firma}  |  {kimlik.kod}  |  {self.c('Rev.')} {kimlik.revizyon}  |  {self.kimlik.gizlilik}"
        self.p = Presentation()
        self.p.slide_width, self.p.slide_height = Cm(GENISLIK), Cm(YUKSEKLIK)
        self.anahtarlar: dict[str, Any] = {}
        self.bekleyen: list[tuple[Any, str]] = []

    def bag(self, yer: tuple[str, str]) -> dict[str, str]:
        """(kod, bolum) icin kutu baglantisi. Belge bu dosyanin kendisiyse ilgili slayta gidilir."""
        kod, bolum = yer
        if kod == self.kimlik.kod:
            return {"hedef": next((a for b, a in self.ic_bolumler if bolum and madde_matrisi._bolum_var(bolum, [b])), "icindekiler")}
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
        for sekil, hedef in self.bekleyen:
            if hedef in self.anahtarlar:
                sekil.click_action.target_slide = self.anahtarlar[hedef]


# ------------------------------------------------------------------ gruplama

def _no_sirasi(no: str) -> list[int]:
    return [int(x) for x in re.findall(r"\d+", no)]


def _kendi_yapisi(x: dict[str, Any]) -> bool:
    """10002 ve 27701:2019 ortak madde yapisini kullanmaz; ayri bolum olur."""
    return x["std"] == "iso-10002" or x["standart"] == "ISO/IEC 27701:2019"


_EK_DISI = "ek-disi"          # Ek A disindan secilen onlemlerin temasi


def _grupla(matris: list[dict[str, Any]]) -> tuple[list[list[dict[str, Any]]], list[list[dict[str, Any]]],
                                                    dict[str, list[dict[str, Any]]]]:
    """(ortak madde gruplari, kendi yapisi olan maddeler, {kontrol temasi: kontroller})."""
    ortak: dict[str, list[dict[str, Any]]] = {}
    ayri, temalar = [], {}
    for x in matris:
        if x.get("ek_onlem"):
            temalar.setdefault(f"{x['standart']}|{_EK_DISI}", []).append(x)
        elif x["madde"][0] in "AB":
            temalar.setdefault(f"{x['standart']}|{x['madde'].rsplit('.', 1)[0]}", []).append(x)
        elif _kendi_yapisi(x):
            ayri.append([x])
        else:
            grup = ortak.setdefault(x["ad"].split(": genel")[0], [])
            if any(y["std"] == x["std"] for y in grup):
                ortak[f"{x['ad']}|{x['madde']}"] = [x]
            else:
                grup.append(x)
    return sorted(ortak.values(), key=lambda g: _no_sirasi(g[0]["madde"])), ayri, temalar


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


def _bloklar(s: Sunum, grup: list[dict[str, Any]], y0: float) -> list[tuple[str, list[Any], float, float, float, float]]:
    """(baslik, ogeler, x, y, genislik, yukseklik)"""
    c, ek = s.c, "" if s.dil == "tr" else "_en"

    def yer_tutucu(ne: str) -> str:
        return f"{c('[DOLDURULACAK]')[:-1]}: {c(ne)}]"

    dokumanlar = _tekil([_dokumanlar(x) for x in grup])
    durum = _ortak_durum(grup)
    yapilan = _tekil(x["nasil"] for x in grup)
    if durum == "Uygulanamaz":
        yapilan = _tekil([x["aciklama"]] for x in grup)
    elif not yapilan and dokumanlar:
        yapilan = [f"{c('Uygulama şu dokümanlarda tanımlıdır')}: " + ", ".join(d for d, _ in dokumanlar)]
    kpiler = _kpi_metinleri(s, {k["no"]: k for x in grup for k in x["kpi"]}.values())
    kanit = [f"{x['kanit']} ({x['kanit_tarihi'] or c('tarih yok')})" for x in grup if x["kanit"]]
    kanit += [f"{c('Eksik')}: {x['aciklama']}" for x in grup if x["durum"] == "Kısmen" and x["aciklama"]]
    if durum not in ("Uygulanıyor", "Uygulanamaz"):
        kanit.append(f"{c('Beklenen')}: {grup[0]['beklenen_kanit' + ek]}")
    kayitlar = _tekil(x["kanitlar"] for x in grup)
    kartlar = _tekil(x["kanit_kartlari"] for x in grup)
    if not kayitlar and kartlar and durum != "Uygulanamaz":
        kayitlar = [f"{c('Kayıtların adı ve yeri')}: {', '.join(kartlar)}"]
    kanit += kayitlar
    yk, yari, x2 = ALT - y0, (ALAN - .7) / 2, SOL + (ALAN + .7) / 2
    bloklar = (("Ne yapıyoruz?", yapilan or [yer_tutucu("bu maddede ne yapıldığı")], SOL, 0, .5),
               ("Süreç ve göstergeler", _tekil(x["surec"] for x in grup) + kpiler, SOL, .5, .5),
               ("Sorumlu", _tekil([y for y in x["sorumlu"].split("; ") if y] for x in grup)
                or [yer_tutucu("sorumlu rol")], x2, 0, .2),
               ("Dokümanlar", dokumanlar, x2, .2, .42), ("Kanıt ve yeri", _tekil([kanit]), x2, .62, .38))
    return _boylari_ayarla([(b, o, x, y0 + pay * yk, yari, oran * yk - .3) for b, o, x, pay, oran in bloklar])


def _ogelerin_payi(ad: str) -> tuple[float, float]:
    """(oge basina ek yukseklik, blokta baslik ve bosluklarin yuksekligi)"""
    return (2 * _DIKEY, 1.0) if ad == "Dokümanlar" else (0, .85 + 2 * _DIKEY)


def _boylari_ayarla(bloklar: list[tuple[str, list[Any], float, float, float, float]]) -> list[Any]:
    """Sutunda bir blok tasiyor ama toplam sigiyorsa blok boylarini ihtiyaca gore dagitir ("devam" slaydi acilmaz)."""
    sonuc = []
    for x in dict.fromkeys(b[2] for b in bloklar):
        sutun = [b for b in bloklar if b[2] == x]
        ihtiyac = []
        for ad, ogeler, _, _, g, _ in sutun:
            dokuman, (ek, sabit) = ad == "Dokümanlar", _ogelerin_payi(ad)
            metinler = [o[0] if isinstance(o, tuple) else o for o in ogeler] or ["—"]
            ihtiyac.append(_boy(metinler, g - 2 * _KENAR - (.4 if dokuman else 0), GOVDE, dokuman)
                           + ek * len(metinler) + sabit + .05)
        bos = sum(b[5] for b in sutun) - sum(ihtiyac)
        if bos >= 0 and any(i > b[5] for i, b in zip(ihtiyac, sutun)):
            y = sutun[0][3]
            for i, (ad, ogeler, _, _, g, _) in zip(ihtiyac, sutun):
                yk = i + bos / len(sutun)
                sonuc.append((ad, ogeler, x, y, g, yk))
                y += yk + .3
        else:
            sonuc += sutun
    return sonuc


def _madde_slaydi(s: Sunum, grup: list[dict[str, Any]], anahtar: str) -> None:
    ek = "" if s.dil == "tr" else "_en"
    ilk, c = grup[0], s.c
    on = f"{ilk['standart'].split(':')[0]} " if _kendi_yapisi(ilk) else ""
    baslik = f"{on}{c('Madde')} {ilk['madde']}: {ilk['ad' + ek]}"
    y0 = UST + math.ceil(len(grup) / 3) * .95 + .3
    bloklar, n = _bloklar(s, grup, y0), 0
    while bloklar:
        sl = Slayt(s, baslik + (f" ({c('devam')})" if n else ""), anahtar)
        for i, m in enumerate(grup):
            sl.kutu(SOL + (i % 3) * 7.5, UST + (i // 3) * .95, 7.3, .8, f"{m['standart']}  {m['madde']}",
                    s.palet["ana"], "FFFFFF", GOVDE, True, orta=True)
        durum = _ortak_durum(grup)
        sl.kutu(SOL + ALAN - 7.6, UST, 7.6, .8, f"{c('Durum')}: {c(durum)}", *DURUM_RENGI[durum], GOVDE, True, orta=True)
        kalan = []
        for ad, ogeler, x, y, g, yk in bloklar:
            dokuman = ad == "Dokümanlar"
            oge_eki, sabit = _ogelerin_payi(ad)
            sayfalar = _sayfala(ogeler, g - 2 * _KENAR - (.4 if dokuman else 0), yk - sabit, GOVDE, dokuman, oge_eki)
            ogeler = sayfalar[0] if sayfalar else ["—"]
            if len(sayfalar) > 1:
                kalan.append((ad, [o for sayfa in sayfalar[1:] for o in sayfa], x, g))
            sl.kutu(x, y, g, .8, c(ad), s.palet["zemin"], s.palet["ana"], GOVDE, True)
            if ad != "Dokümanlar" or not sayfalar:
                sl.kutu(x, y + .8, g, yk - .8, ogeler, cizgi=s.palet["zemin"], ust=True)
                continue
            dy = y + .95
            for metin, yer in ogeler:
                boy = _boy([metin], g - 2 * _KENAR - .4, GOVDE, True) + 2 * _DIKEY
                _belge_kutusu(sl, x + .2, dy, g - .4, boy, metin, yer)
                dy += boy + _ARA
        bloklar, n = _devam_bloklari(kalan, y0), n + 1


def _belge_kutusu(sl: Slayt, x: float, y: float, g: float, yk: float, metin: str, yer: tuple[str, str]) -> None:
    """Acilabilen belge dolu, sette bulunmayan belge cerceveli kutudur."""
    ana, bag = sl.sunum.palet["ana"], sl.sunum.bag(yer)
    sl.kutu(x, y, g, yk, metin, ana if bag else None, "FFFFFF" if bag else ana, GOVDE, True, cizgi=ana, **bag)


def _devam_bloklari(kalan: list[tuple[str, list[Any], float, float]], y0: float) -> list[Any]:
    """Devam slaydinda kalan bloklar sutunun tamamini paylasir."""
    bloklar = []
    for x in dict.fromkeys(k[2] for k in kalan):
        sutun = [k for k in kalan if k[2] == x]
        pay = (ALT - y0) / len(sutun)
        bloklar += [(ad, ogeler, x, y0 + i * pay, g, pay - .3) for i, (ad, ogeler, _, g) in enumerate(sutun)]
    return _boylari_ayarla(bloklar)


_KONTROL_SUTUNLARI = (("Kontrol", 7.9), ("Süreç ve doküman", 9.6), ("Sorumlu", 4.3), ("Kanıt", 6.1), ("Durum", 3.17))


def _kontrol_slaytlari(s: Sunum, tema: str, baslik: str, kontroller: list[dict[str, Any]]) -> None:
    ek, c = "" if s.dil == "tr" else "_en", s.c
    en_cok = ALT - UST - .9
    satirlar = []                       # (yukseklik, [hucre ogeleri], durum, kontrol no)
    for x in kontroller:
        kanit = [f"{x['kanit']} ({x['kanit_tarihi'] or c('tarih yok')})"] if x["kanit"] else []
        if x["aciklama"]:
            kanit.append(x["aciklama"])
        elif not kanit:
            kanit = [f"{c('Beklenen')}: {x['beklenen_kanit' + ek]}"]
        kanit += _kpi_metinleri(s, x["kpi"])
        hucreler = [[f"{x['madde']} {x['ad' + ek]}"], _dokumanlar(x),
                    [y for y in x["sorumlu"].split("; ") if y], kanit, [c(x["durum"])]]
        sayfali = [_sayfala(h, g - .4, en_cok / 2, KUCUK, i in (0, 4))
                   for i, (h, (_, g)) in enumerate(zip(hucreler, _KONTROL_SUTUNLARI))]
        for n in range(max(len(p) for p in sayfali)):
            parca = [p[n] if n < len(p) else [] for p in sayfali]
            if n:
                parca[0] = [f"{x['madde']} ({c('devam')})"]
            boy = max(_boy([o[0] if isinstance(o, tuple) else o for o in h], g - .4, KUCUK, i in (0, 4))
                      for i, (h, (_, g)) in enumerate(zip(parca, _KONTROL_SUTUNLARI))) + 2 * _DIKEY
            satirlar.append((boy, parca, x["durum"], x["madde"]))
    sayfalar: list[list[Any]] = []
    for satir in satirlar:
        if (not sayfalar or sum(b for b, *_ in sayfalar[-1]) + satir[0] > en_cok
                or len({no for *_, no in sayfalar[-1]} | {satir[3]}) > EN_COK_KONTROL):
            sayfalar.append([])
        sayfalar[-1].append(satir)
    for n, sayfa in enumerate(sayfalar, start=1):
        sl = Slayt(s, baslik + (f" ({n}/{len(sayfalar)})" if len(sayfalar) > 1 else ""), tema)
        _tablo(sl, UST, [(c(ad), g) for ad, g in _KONTROL_SUTUNLARI], [(boy, h) for boy, h, *_ in sayfa], KUCUK, (0, 4),
               [durum for *_, durum, _ in sayfa])


def _tablo(sl: Slayt, y: float, sutunlar: list[tuple[str, float]], satirlar: list[tuple[float, list[list[Any]]]], punto: float,
           kalin: tuple[int, ...] = (0,), durumlar: list[str] | None = None) -> None:
    """satirlar: (yukseklik, sutun basina oge listesi). durumlar verilirse son sutun durum rengini alir."""
    if isinstance(sl, _BosSlayt):
        return
    palet = sl.sunum.palet
    tablo = sl.s.shapes.add_table(len(satirlar) + 1, len(sutunlar), Cm(SOL), Cm(y), Cm(ALAN),
                                  Cm(.9 + sum(b for b, _ in satirlar))).table
    for i, (ad, g) in enumerate(sutunlar):
        tablo.columns[i].width = Cm(g)
        _hucre(sl, tablo.cell(0, i), [ad], palet["ana"], "FFFFFF", True, punto)
    tablo.rows[0].height = Cm(.9)
    for r, (boy, hucreler) in enumerate(satirlar, start=1):
        tablo.rows[r].height = Cm(boy)
        for i, h in enumerate(hucreler):
            dolgu, yazi = ("FFFFFF" if r % 2 else palet["zemin"], METIN)
            if durumlar and i == len(sutunlar) - 1:
                dolgu, yazi = DURUM_RENGI[durumlar[r - 1]]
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


def _liste_slaytlari(s: Sunum, baslik: str, anahtar: str, girisler: list[tuple[str, str, dict[str, str]]]) -> None:
    """Tiklanan liste: (metin, sol serit rengi, baglanti); uc sutun, sayfada en cok 39 giris."""
    adet, sutun_g = 39, ALAN / 3
    sayfa_sayisi = math.ceil(len(girisler) / adet)
    for n in range(sayfa_sayisi):
        sl = Slayt(s, baslik + (f" ({n + 1}/{sayfa_sayisi})" if sayfa_sayisi > 1 else ""), anahtar)
        sayfa = girisler[n * adet:(n + 1) * adet]
        satir = min(13, max(8, math.ceil(len(sayfa) / 3)))
        adim = min(1.6, 14.69 / satir)
        for i, (metin, renk, bag) in enumerate(sayfa):
            x, y = SOL + (i // satir) * sutun_g, UST + (i % satir) * adim
            sl.kutu(x, y, .25, adim - .09, "", renk)
            sl.kutu(x + .25, y, sutun_g - .55, adim - .09, metin, s.palet["zemin"], s.palet["ana"], 13, True, kisalt=True, **bag)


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
        _tablo(sl, y, list(zip(basliklar, genislik)), dizi[:n], punto)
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


def _bolum_slaydi(s: Sunum, baslik: str, maddeler: list[dict[str, Any]], surecler: list[dict[str, Any]],
                  anahtar: str | None = None) -> None:
    """Bolum ayraci: bolumu yurutten surecler petekte, madde durumlari sagda."""
    sl, c = Slayt(s, baslik, anahtar), s.c
    ilgili = {x for m in maddeler for x in m["surec"]}
    calisan = [x for x in surecler if f"{x['no']} {x['ad']}" in ilgili]
    if calisan:
        ys_gorsel.petek(sl, calisan, s.palet, SOL, UST + .2)
    x0 = SOL + (14.5 if calisan else 0)
    sl.kutu(x0, UST + .2, 14, 1.1, f"{c('Madde ve kontrol sayısı')}: {len(maddeler)}", s.palet["zemin"], s.palet["ana"], 18, True)
    var = [d for d in madde_matrisi.DURUMLAR if any(m["durum"] == d for m in maddeler)]
    for i, d in enumerate(var):
        y = UST + 1.8 + i * 1.5
        sl.kutu(x0, y, 2.2, 1.2, str(sum(m["durum"] == d for m in maddeler)), *DURUM_RENGI[d], 20, True, orta=True)
        sl.kutu(x0 + 2.4, y, 11.6, 1.2, c(d), punto=18)


def _kapak(s: Sunum, profil: dict[str, Any], surecler: list[dict[str, Any]], matris: list[dict[str, Any]],
           gorsel: str | None) -> None:
    c, k = s.c, s.kimlik
    sl = Slayt(s, k.ad, "kapak", sade=True)
    if gorsel:
        r = sl.s.shapes.add_picture(gorsel, 0, 0)
        oran = min(Cm(13.4) / r.width, Cm(15) / r.height)
        r.width, r.height = int(r.width * oran), int(r.height * oran)
        r.left, r.top = Cm(GENISLIK - .7) - r.width, int((Cm(YUKSEKLIK) - r.height) / 2)
    else:
        ana = [x for x in surecler if x["tur"] == "Ana süreç"] or surecler
        ys_gorsel.petek(sl, ana, s.palet, 21.0, 2.0)
    sl.kutu(SOL, 7.3, 18, 1.3, s.firma, yazi=s.palet["vurgu"], punto=24, kalin=True)
    sl.kutu(SOL, 8.7, 18, 2.0, ", ".join(dict.fromkeys(x["standart"] for x in matris)), punto=18, ust=True)
    kapsam = (profil.get("kapsam") or {}).get("metin" if s.dil == "tr" else "metin_en") or ""
    if kapsam:
        sl.kutu(SOL, 10.9, 18, 4.6, [c("Kapsam"), kapsam], ust=True, kisalt=True)
    satir = [k.kod, f"{c('Rev.')} {k.revizyon}", k.tarih]
    satir += [f"{c(a)}: {d}" for a, d in (("Hazırlayan", k.hazirlayan), ("Onaylayan", k.onaylayan)) if d]
    sl.kutu(SOL, 16.0, 18, 1.4, "  |  ".join(x for x in satir if x), yazi=GRI, punto=KUCUK)


def _ek_kimligi(kimlik: Kimlik) -> Kimlik:
    return replace(kimlik, kod=EK_KODU, ad=Cevirmen(kimlik.dil)(EK_ADI))


def el_kitabi_uret(profil: dict[str, Any], surecler: list[dict[str, Any]], matris: list[dict[str, Any]], yol: str,
                   kimlik: Kimlik, anlati: list[tuple[str, Any]], logo: str | None = None,
                   baglantilar: dict[str, str] | None = None, gorsel: str | None = None) -> str:
    """YS-EK-01 dosyasini yazar. anlati: render.belge_oku ogeleri. baglantilar: {dokuman kodu: goreli yol}.

    Anlatinin ana bolumleri iskeletler.json sirasindadir: baglam, kapsam, surecler, matris, ilgili dokumanlar.
    """
    ortak, ayri, temalar = _grupla(matris)
    dugmeler = [("İçindekiler", {"hedef": "icindekiler"}), ("Madde dizini", {"hedef": "dizin"})]
    if surecler:
        dugmeler.insert(1, ("Süreç haritası", {"hedef": "harita"}))
    s = Sunum(profil, logo, kimlik, dugmeler, baglantilar)
    c, ek = s.c, "" if s.dil == "tr" else "_en"
    onayli = (profil.get("kurumsal_kimlik") or {}).get("sunum_gorseli") or {}
    if not gorsel and onayli.get("onay_tarihi"):        # onaysiz gorsel sunuma girmez
        gorsel = onayli.get("yol")

    gruplar = [(f"m{i}", g) for i, g in enumerate(ortak + ayri)]
    hedefler: dict[str, str] = {}
    for a, g in sorted(gruplar, key=lambda x: not x[1][0]["madde"].startswith("8.")):
        for x in _tekil(m["surec"] for m in g):
            hedefler.setdefault(x.split(" ", 1)[0], a)

    # Madde bolumleri: ayni bas numaradaki maddeler; kendi yapisi olan standart tek bolumdur.
    bolumler: dict[str, tuple[str, list[tuple[str, list[dict[str, Any]]]]]] = {}
    for a, g in gruplar:
        kendi, no = _kendi_yapisi(g[0]), int(g[0]["madde"].split(".")[0])
        anahtar = f"b-{g[0]['standart']}" if kendi else f"b{no}"
        ad = f"{g[0]['standart']} {c('maddeleri')}" if kendi else f"{c('Bölüm')} {no}: {c(BOLUMLER[no])}"
        bolumler.setdefault(anahtar, (ad, []))[1].append((a, g))

    metinler = [(n, ad, f"a{i}", ogeler) for i, (n, ad, ogeler) in enumerate(_anlati_bolumleri(anlati))]
    for i, (_, ad, anahtar, ogeler) in enumerate(metinler):          # metni olmayan ust baslik ilk alt basliga goturur
        s.ic_bolumler.append((ad, next((x[2] for x in metinler[i:] if x[3]), anahtar)))
    metinler = [x for x in metinler if x[3]]
    ana = s.palet["ana"]

    def ic(kosul: Any) -> list[tuple[str, str, dict[str, str]]]:
        return [(ad, ana, {"hedef": a}) for n, ad, a, _ in metinler if kosul(n)]

    icerik = ic(lambda n: n < 2) + ([(c("Süreç haritası"), ana, {"hedef": "harita"})] if surecler else []) + ic(lambda n: n in (2, 3))
    icerik += [(c("Madde dizini"), ana, {"hedef": "dizin"})] + [(ad, ana, {"hedef": a}) for a, (ad, _) in bolumler.items()]
    if temalar:
        ek_kimlik = _ek_kimligi(kimlik)
        icerik.append((f"{ek_kimlik.kod} {ek_kimlik.ad}", s.palet["vurgu"], {"adres": ek_kimlik.dosya_adi(".pptx")}))
    icerik += ic(lambda n: n > 3) + [(c("Doküman bilgisi"), ana, {"hedef": "bilgi"})]

    def anlat(kosul: Any) -> None:
        for n, ad, anahtar, ogeler in metinler:
            if kosul(n):
                _anlati_slaytlari(s, ad, anahtar, ogeler)

    _kapak(s, profil, surecler, matris, gorsel)
    _liste_slaytlari(s, c("İçindekiler"), "icindekiler", icerik)
    anlat(lambda n: n < 2)
    sayfalar = ys_gorsel.harita_sayfalari(surecler) if surecler else []
    for n, sayfa in enumerate(sayfalar, start=1):
        baslik = c("Süreç haritası: işimiz nasıl yürüyor?") + (f" ({n}/{len(sayfalar)})" if len(sayfalar) > 1 else "")
        ys_gorsel.surec_haritasi(Slayt(s, baslik, "harita"), sayfa, s.palet, hedefler)
    anlat(lambda n: n in (2, 3))
    _liste_slaytlari(s, c("Madde dizini"), "dizin", [
        (f"{g[0]['madde']} {g[0]['ad' + ek]}", DURUM_RENGI[_ortak_durum(g)][0], {"hedef": a}) for a, g in gruplar])
    for anahtar, (ad, uyeler) in bolumler.items():
        _bolum_slaydi(s, ad, [m for _, g in uyeler for m in g], surecler, anahtar)
        for a, g in uyeler:
            _madde_slaydi(s, g, a)
    anlat(lambda n: n > 3)
    _anlati_slaytlari(s, c("Doküman bilgisi"), "bilgi", _dokuman_bilgisi(s))
    return s.kaydet(yol)


def kontroller_uret(profil: dict[str, Any], surecler: list[dict[str, Any]], matris: list[dict[str, Any]], yol: str,
                    kimlik: Kimlik, logo: str | None = None, baglantilar: dict[str, str] | None = None) -> str | None:
    """YS-SN-01 dosyasini yazar; Ek A veya B kontrolu yoksa dosya acmaz ve None doner. kimlik: el kitabinin kimligi."""
    _, _, temalar = _grupla(matris)
    if not temalar:
        return None
    dugmeler = [("El Kitabı", {"adres": kimlik.dosya_adi(".pptx")}), ("Kontrol dizini", {"hedef": "icindekiler"})]
    s = Sunum(profil, logo, _ek_kimligi(kimlik), dugmeler, baglantilar)
    c, girisler, adlar = s.c, [], {}
    for t, kontroller in temalar.items():
        standart, no = t.split("|")
        ek_disi = no == _EK_DISI
        ad = c("Ek A dışından seçilen önlemler") if ek_disi else madde_matrisi.tema_adi(kontroller[0]["std"], no, s.dil)
        adlar[t] = f"{standart} {ad}" if ek_disi else f"{standart} {c('Ek')} {no} {ad}".strip()
        girisler.append((f"{kontroller[0]['std'].removeprefix('iso-')} {'' if ek_disi else no + ' '}{ad}".strip(), DURUM_RENGI[_ortak_durum(kontroller)][0],
                         {"hedef": t}))
    _kapak(s, profil, surecler, [m for ks in temalar.values() for m in ks], None)
    _liste_slaytlari(s, c("Kontrol dizini"), "icindekiler", girisler)
    for std in dict.fromkeys(t.split("|")[0] for t in temalar):
        kendi = {t: ks for t, ks in temalar.items() if t.split("|")[0] == std}
        ekler = "/".join(sorted({t.split("|")[1][0] for t in kendi if not t.endswith(_EK_DISI)}) or ["A"])
        _bolum_slaydi(s, f"{std} {c('Ek')} {ekler}: {c('kontroller')}", [m for ks in kendi.values() for m in ks], surecler)
        for t, kontroller in kendi.items():
            _kontrol_slaytlari(s, t, adlar[t], kontroller)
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
    ap = _ArgParser(description="El kitabını ve kontroller ekini PowerPoint olarak üretir.")
    ap.add_argument("profil", help="proje_profili.json")
    ap.add_argument("--cikti", required=True, help="İki dosyanın yazılacağı klasör (00_Kapsam_ve_El_Kitabi)")
    ap.add_argument("--kaynak", help="El kitabı metninin klasörü (varsayılan: <proje>/_kaynak)")
    ap.add_argument("--tarif", help="Kapak görseli tarifinin yazılacağı dosya (isteğe bağlı)")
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
        surecler = surec.surecleri_yukle(kok, profil)
        kk = profil.get("kurumsal_kimlik") or {}
        gorsel, istisnalar = kk.get("sunum_gorseli") or {}, ys_dil.profil_dili(profil)[1]
        kimlik, anlati = render.belge_oku(*_kaynak_bul(a.kaynak or os.path.join(kok, "_kaynak")),
                                          kurulus=(profil.get("firma") or {}).get("unvan"), dil=dil,
                                          esas_dil=profil.get("esas_dil") or "", istisnalar=istisnalar)
        kimlik = replace(kimlik, **{x: getattr(a, x) for x in alanlar if getattr(a, x)})
        baglantilar = {k.replace(".", "-"): os.path.relpath(y, a.cikti)
                       for k, y in hafiza.belge_dizini(kok, dil, a.cikti).items()}
        baglantilar.update({k.kod: k.dosya_adi(".pptx") for k in (kimlik, _ek_kimligi(kimlik))})
        matris = madde_matrisi.matris_kur(profil, surecler)
        logo = hafiza.profil_yolu_coz(kk.get("logo"), kok)
        yollar = [el_kitabi_uret(profil, surecler, matris, os.path.join(a.cikti, kimlik.dosya_adi(".pptx")), kimlik, anlati, logo,
                                 baglantilar, hafiza.profil_yolu_coz(gorsel.get("yol"), kok) if gorsel.get("onay_tarihi") else None),
                  kontroller_uret(profil, surecler, matris, os.path.join(a.cikti, _ek_kimligi(kimlik).dosya_adi(".pptx")), kimlik,
                                  logo, baglantilar)]
        if a.tarif:
            with open(a.tarif, "w", encoding="utf-8", newline="\n") as f:
                f.write(ys_gorsel.gorsel_tarifi(profil, surecler))
    except (OSError, ValueError) as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 2
    for yol in filter(None, yollar):
        print(f"TAMAM: {yol}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
