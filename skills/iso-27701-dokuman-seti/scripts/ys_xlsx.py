#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ys_xlsx.py — Yonetim sistemi kayit/envanter/liste uretim motoru.

Neden var: risk envanteri, Uygulanabilirlik Beyani, varlik envanteri, hedef
takibi gibi kayitlar Word tablosunda yasamaz - filtrelenmesi, siralanmasi ve
guncellenmesi gerekir. Denetci de bu kayitlarda "canli" izler arar: bos birakilmis
sutun, hicbir zaman guncellenmemis tarih, formulsuz risk skoru bulgu uretir.

Bu motor: kimlik sayfasi (Bilgi), 4. satirda stilli baslik, A4 yazdirma duzeni,
otomatik filtre, acilir liste (veri dogrulama), kosullu bicimlendirme ve
formul destegi verir.

Kullanim:
    from ys_xlsx import YSKayit, SUTUN

    k = YSKayit("ACME A.S.", "Bilgi Guvenligi Risk Envanteri", "YS-BG-FR-03",
                standart="TS EN ISO/IEC 27001:2022", revizyon="00", tarih="2026-08-11")
    k.bilgi_sayfasi()
    k.sayfa("Risk Envanteri",
            basliklar=["Risk No", "Varlik", "Tehdit", "Aciklik", "Olasilik", "Etki",
                       "Risk Skoru", "Risk Sahibi", "Isleme Secenegi", "Kontroller"],
            satirlar=[...],
            genislikler=[9, 22, 24, 24, 10, 8, 11, 18, 16, 30],
            listeler={"Olasilik": [1,2,3,4,5], "Isleme Secenegi": ["Azalt","Kabul et","Aktar","Kacin"]},
            formuller={"Risk Skoru": "=E{r}*F{r}"},
            isi_haritasi=["Risk Skoru"])
    k.kaydet("/cikti/YS-BG-FR-03.xlsx")
"""

from __future__ import annotations

MOTOR_SURUM = "4.3.0"   # _ortak/scripts kaynagindan senkronlanir; elle degistirme

import copy
import datetime
import functools
import math
import json
import os
import re
import sys
from typing import Any, Sequence

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule, ColorScaleRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.hyperlink import Hyperlink

import hafiza
import ys_dil

BASLIK_SATIRI = 4        # 1: sayfa adi, 2: kurulus ve dokuman kimligi, 3: bos
ILK_VERI = BASLIK_SATIRI + 1
VARSAYILAN_PALET = {"ana": "1F4E79", "vurgu": "2E74B5", "zemin": "F2F6FA", "cizgi": "BFBFBF"}
YESIL, SARI, KIRMIZI, GRI = "C6EFCE", "FFEB9C", "FFC7CE", "D9D9D9"
DURUM_RENKLERI = {
    "Kapalı": YESIL, "Tamamlandı": YESIL, "Uygun": YESIL, "Aktif": YESIL, "Hedefte": YESIL,
    "Uygulanıyor": YESIL, "Uygulandı": YESIL, "Kısmen": SARI, "Karşılıksız": KIRMIZI, "Uygulanamaz": GRI,
    "Devam": SARI, "Kısmen Uygun": SARI, "Pilot": SARI, "Uyarı": SARI,
    "Açık": KIRMIZI, "Gecikti": KIRMIZI, "Uygun Değil": KIRMIZI, "Hedef dışı": KIRMIZI,
    "Emekli": GRI,
}
_SON_KURAL_SATIRI = 500   # liste ve renk kurallari kullanicinin ekleyecegi satirlari da kapsar
_CEVIRI_YOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "ceviri_en.json")
_ORTAK_CEVIRI_YOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ceviri_ortak_en.json")
_DEGISKEN_RE = re.compile(hafiza.DOKUMAN_KOD_METIN_RE.pattern + r"|\d(?:[\d.,:/]*\d)?")
_SAYFA_ATIF_RE = re.compile(r"'([^']+)'!|\b([^\W\d]\w*)!")
# Deger tarih olan sutunlar (Turkce baslik). Gun sayisi ve olcum degeri sutunlari buraya girmez.
_TARIH_SUTUNU_RE = re.compile(
    r"\bTarih|\bTermin\b|Zamanı$|Müdahale Başlangıcı|^Tamamlanma$|^(?:Sözleşme )?(?:Başlangıç|Bitiş)$|Destek Bitiş$|"
    r"^Yürürlük (?:Başlangıcı|Bitişi)$|^(?:Son|Sonraki) (?:Bakım|Denetim|Değerlendirme|Doğrulama|Gözden Geçirme|Güncelleme|"
    r"Kalibrasyon|Karşılaştırma|Kontrol|Periyodik Kontrol|Revizyon|Tazeleme|Validasyon|Ölçüm)$")
_SAATLI_RE = re.compile(r"Saati\b|Zamanı$|Müdahale Başlangıcı")
SATIR_PUNTO, EN_YUKSEK_SATIR = 13, 409


def sayfa_adi(ad: str) -> str:
    """Excel sayfa adi kurali: ters bolu, / ? * [ ] : yasak, en fazla 31 karakter.
    'Tedarikçi / Alt Yüklenici' -> 'Tedarikçi - Alt Yüklenici'."""
    return re.sub(r"\s*[\/?*\[\]:]\s*", " - ", str(ad)).strip()[:31]


@functools.lru_cache(maxsize=None)
def _ceviri_oku(yol: str) -> dict[str, str]:
    if not os.path.isfile(yol):
        return {}
    with open(yol, encoding="utf-8") as f:
        return json.load(f)


def ceviri_anahtari(metin: str) -> tuple[str, list[str]]:
    """Dokuman kodu ve sayilari {0}, {1} ... yapar: 'Madde 7.2' -> ('Madde {0}', ['7.2'])."""
    degerler: list[str] = []

    def koy(m: re.Match[str]) -> str:
        degerler.append(m.group(0))
        return "{%d}" % (len(degerler) - 1)

    return _DEGISKEN_RE.sub(koy, metin), degerler


class Cevirmen:
    """Sabit Excel metinlerini Ingilizceye cevirir; karsiligi olmayanlari `eksik`te toplar.

    Sozluk sirasi: verilen/skill sozlugu (assets/ceviri_en.json), ortak sozluk, dil.json.
    Turkcede metin aynen doner.
    """

    def __init__(self, dil: str = "tr", ceviri: dict[str, str] | None = None):
        ys_dil._dil_kontrol(dil)
        self.dil = dil
        self.eksik: dict[str, None] = {}
        self.serbest: set[str] = set()      # profilden gelen firma metni: cevirisi yoksa aynen yazilir
        self.sozlukler = [ceviri if ceviri is not None else _ceviri_oku(_CEVIRI_YOL),
                          _ceviri_oku(_ORTAK_CEVIRI_YOL), ys_dil._sozluk()] if dil != "tr" else []

    def __call__(self, metin: Any) -> Any:
        if self.dil == "tr" or not isinstance(metin, str) or not metin.strip():
            return metin
        if metin.startswith("="):
            return self.formul(metin)
        anahtar, degerler = ceviri_anahtari(metin)
        for s in self.sozlukler:
            if metin in s:
                return s[metin]
            if anahtar in s:
                return re.sub(r"\{(\d+)\}", lambda m: degerler[int(m.group(1))], s[anahtar])
        kalan = re.sub(r"\{\d+\}|\b(?:TS|EN|ISO|IEC|Amd)\b", "", anahtar)   # standart numarasi her dilde aynidir
        if re.search(r"[^\W\d_]{2}", kalan) and metin not in self.serbest:
            self.eksik[metin] = None
        return metin

    def sayfa(self, ad: str) -> str:
        return sayfa_adi(self(ad))

    def formul(self, f: str) -> str:
        """Formuldeki sayfa atiflarini ve tirnakli metinleri cevirir."""
        if self.dil == "tr":
            return f

        def sayfa(m: re.Match[str]) -> str:
            ad = self.sayfa(m.group(1) or m.group(2))
            return f"{ad}!" if re.fullmatch(r"[A-Za-z]\w*", ad) else f"'{ad}'!"

        parcalar = re.split(r'("(?:[^"]|"")*")', f)
        return "".join('"' + self(p[1:-1]) + '"' if i % 2 else _SAYFA_ATIF_RE.sub(sayfa, p)
                       for i, p in enumerate(parcalar))


def dosya_adi(ad: str, dil: str = "tr", ceviri: dict[str, str] | None = None) -> str:
    """'KOD Ad.xlsx' -> Ingilizcede 'KOD EN Name.xlsx'. Karsiligi yoksa ValueError."""
    if dil == "tr":
        return ad
    kok, uzanti = os.path.splitext(ad)
    m = hafiza.DOKUMAN_KOD_METIN_RE.match(kok)
    kod, isim = (m.group(0) + " ", kok[m.end():].strip()) if m else ("", kok)
    c = Cevirmen(dil, ceviri)
    yeni = c(isim)
    if c.eksik:
        raise ValueError(f"İngilizce karşılığı olmayan dosya adı: {isim}")
    return re.sub(r'[<>:"/\\|?*]', "-", f"{kod}{dil.upper()} {yeni}") + uzanti


def _ortak_standart(profil: dict[str, Any] | None) -> str:
    """Birden cok standartli projede ortak kayitlarin tasidigi standart satiri; tek standartta bos."""
    stdlar = [x for x in (profil or {}).get("standartlar") or [] if isinstance(x, dict) and x.get("kod")]
    return standart_yilli(stdlar) if len(stdlar) > 1 else ""


def standart_yilli(standartlar: Sequence[dict[str, Any]]) -> str:
    """Profil standartlari, yiliyla: 'ISO/IEC 27001:2022, ISO/IEC 27701:2025'."""
    import surec
    return ", ".join(f"{surec.standart_adi(x['kod'])}:{str(x.get('surum') or '').split('+')[0].strip()}".rstrip(":")
                     for x in standartlar)


def kayit_ek(bilgi: dict[str, Any]) -> dict[str, Any]:
    """Ureteclerin YSKayit'a gecirdigi gorunum ve dil ayarlari (hafiza.uretec_ek_bilgi'den)."""
    return {"dil": bilgi.get("dil", "tr"), "palet": bilgi.get("palet"), "logo": bilgi.get("logo"),
            "kontrol_eden": bilgi.get("kontrol_eden", ""),
            "ortak_standart": _ortak_standart(bilgi.get("profil")), "profil": bilgi.get("profil")}


def guvenli_uret(fn, bilgi: dict[str, Any], yol: str, **ek) -> None:
    """Ureteci calistirir; beklenen hatayi (eksik ceviri, gecersiz surec ...) 2 koduyla bildirir."""
    try:
        print(" ->", fn(bilgi, yol, **ek))
    except (OSError, ValueError) as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        raise SystemExit(2)


def satir_sayisi(metin: Any, genislik: float) -> int:
    """Metnin verilen sutun genisliginde (karakter) kac satira bolunecegi; sozcukler bolunmez."""
    satir, dolu = 1, 0
    for sozcuk in str(metin or "").split():
        if dolu and dolu + 1 + len(sozcuk) > genislik:
            satir, dolu = satir + 1, len(sozcuk)
        else:
            dolu += len(sozcuk) + bool(dolu)
    return satir


def tarih_bicimi_sec(baslik: str) -> str | None:
    """Tarih sutununun sayi bicimi; saat de isteyen sutunda saat gorunur. Tarih sutunu degilse None."""
    if not _TARIH_SUTUNU_RE.search(baslik):
        return None
    return "DD.MM.YYYY HH:MM" if _SAATLI_RE.search(baslik) else "DD.MM.YYYY"


def satir_yuksekligi(ws, satir: int) -> float | None:
    """Satirdaki sabit metnin tamamini sutun genisliginde gosteren yukseklik (punto, en cok 409).

    Tek satir yetiyorsa None: yukseklik verilmez, Excel kendisi ayarlar. Formuller sayilmaz.
    """
    en_cok = 1
    for h in ws[satir]:
        if not isinstance(h.value, str) or h.value.startswith("="):
            continue
        ilk, son = next(((a.min_col, a.max_col) for a in ws.merged_cells.ranges if h.coordinate in a),
                        (h.column, h.column))
        genislik = sum(ws.column_dimensions[get_column_letter(i)].width or 10 for i in range(ilk, son + 1))
        g = max(1.0, (genislik - 1) * 1.1)
        en_cok = max(en_cok, sum(max(satir_sayisi(p, g), math.ceil(len(p) / g)) for p in h.value.split("\n")))
    return min(EN_YUKSEK_SATIR, SATIR_PUNTO * en_cok + 4) if en_cok > 1 else None


class YSKayit:
    """Kayit dosyasi. dil="en" ise butun sabit metinler cevrilir; karsiligi olmayan metin varsa
    kaydet() dosya yazmadan ValueError verir. palet: ys_kimlik.profil_paleti ciktisi."""

    def __init__(self, kurulus: str, ad: str, kod: str, standart: str = "",
                 sistem: str = "", revizyon: str = "00", tarih: str = "",
                 gizlilik: str = "İç Kullanım", hazirlayan: str = "", onaylayan: str = "",
                 sahip_rol: str = "", saklama_suresi: str = "", durum: str = "Taslak",
                 kapsam: str = "", kontrol_eden: str = "", dil: str = "tr",
                 palet: dict[str, str] | None = None, logo: str | None = None,
                 ceviri: dict[str, str] | None = None, ortak_standart: str = "",
                 profil: dict[str, Any] | None = None, ust_yonetim_rolleri: Sequence[str] = ()):
        self.c = Cevirmen(dil, ceviri)
        self._secenekler = (profil or {}).get("secenekler") or {}
        self.ust_yonetim_rolleri = list(ust_yonetim_rolleri
                                        or (profil or {}).get("risk_kabul_ust_yonetim_rolleri") or [])
        self.c.serbest.update(self.ust_yonetim_rolleri, *self._secenekler.values())
        self.dil = dil
        cozum = hafiza.kod_coz(kod)
        if ortak_standart and cozum and cozum["onek"] == "YS" and not cozum["kisaltma"]:
            standart, sistem = "", "Entegre Yönetim Sistemi"
        self.meta = dict(kurulus=kurulus, ad=self.c(ad), kod=kod, standart=self.c(standart) or ortak_standart,
                         sistem=self.c(sistem), revizyon=revizyon, tarih=tarih,
                         gizlilik=self.c(gizlilik), hazirlayan=hazirlayan, onaylayan=onaylayan,
                         kontrol_eden=kontrol_eden, sahip_rol=sahip_rol,
                         saklama_suresi=saklama_suresi, durum=self.c(durum), kapsam=kapsam)
        self.palet = {**VARSAYILAN_PALET, **(palet or {})}
        self.logo = logo
        self.sutunlar: dict[str, dict[str, int]] = {}   # {Turkce sayfa adi: {baslik: sutun no}}
        self._sayfalar: dict[str, Any] = {}
        self._listeler = None                           # uzun secenek listeleri sayfasi
        self.wb = Workbook()
        self.wb.remove(self.wb.active)
        ozellik = self.wb.properties
        ozellik.title, ozellik.creator = self.meta["ad"], kurulus
        ozellik.language = ys_dil.BELGE_DILI[dil]
        ince = Side(style="thin", color=self.palet["cizgi"])
        self._kenar = Border(left=ince, right=ince, top=ince, bottom=ince)
        self._ana_dolgu = PatternFill("solid", fgColor=self.palet["ana"])
        self._zemin = PatternFill("solid", fgColor=self.palet["zemin"])

    def secenek(self, ad: str, varsayilan: list[str]) -> list[str]:
        """Profildeki secenekler.<ad> listesi; yoksa uretecin varsayilani."""
        return self._secenekler.get(ad) or varsayilan

    def _yazdirma(self, ws, yatay: bool = True) -> None:
        ws.page_setup.orientation = "landscape" if yatay else "portrait"
        ws.page_setup.paperSize = ws.PAPERSIZE_A4
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
        ws.page_margins.left = ws.page_margins.right = 0.5
        ws.page_margins.top, ws.page_margins.bottom = 0.6, 0.7
        gizlilik = self.meta["gizlilik"].replace("&", "&&")
        ws.oddFooter.left.text = (f"{self.c('Gizlilik')}: {gizlilik} | "
                                  f"{self.c('Basılı kopya kontrolsüzdür')}")
        ws.oddFooter.right.text = f"{self.c('Sayfa')} &P / &N"
        ws.oddFooter.left.size = ws.oddFooter.right.size = 8

    # ------------------------------------------------------------------ bilgi
    def bilgi_sayfasi(self, aciklama: str = "", kullanim_notu: str = "") -> "YSKayit":
        """Her kaydin kimlik kartI. Dokuman kontrolu (7.5.3) icin gerekli."""
        ws = self.wb.create_sheet(self.c.sayfa("Bilgi"), 0)
        ws.sheet_view.showGridLines = False
        m, ana = self.meta, self.palet["ana"]
        ws["B2"] = m["kurulus"]
        ws["B2"].font = Font(size=14, bold=True, color=ana)
        ws["B3"] = m["ad"]
        ws["B3"].font = Font(size=18, bold=True, color=ana)
        if m["standart"]:
            ws["B4"] = m["standart"]
            ws["B4"].font = Font(size=11, color="595959")
        self._logo_ekle(ws)

        yol_gosterici = m["kod"] in ("", "Yol Gösterici")
        alanlar = [
            ("Doküman Türü", self.c("Yol Gösterici")) if yol_gosterici else ("Doküman No", m["kod"]),
            ("Yönetim Sistemi", m["sistem"]),
            ("Revizyon No", m["revizyon"]),
            ("Yayın / Revizyon Tarihi", m["tarih"]),
            ("Durum", m["durum"]),
            ("Gizlilik Derecesi", m["gizlilik"]),
            ("Sahip (Rol)", m["sahip_rol"]),
            ("Saklama Süresi", m["saklama_suresi"]),
            ("Hazırlayan", m["hazirlayan"]),
            ("Kontrol Eden", m["kontrol_eden"]),
            ("Onaylayan", m["onaylayan"]),
        ]
        if m["kapsam"]:
            # Profil kapsam metni birebir (tutarlilik taramasi Bloker 16 bunu arar)
            alanlar.append(("Kapsam", m["kapsam"]))
        r, kapsam_satiri = 6, 0
        for etiket, deger in alanlar:
            ws.cell(r, 2, self.c(etiket)).font = Font(bold=True, size=10)
            ws.cell(r, 2).fill = self._zemin
            ws.cell(r, 2).border = self._kenar
            ws.cell(r, 3, deger or "").font = Font(size=10)
            ws.cell(r, 3).border = self._kenar
            if etiket == "Kapsam":
                ws.cell(r, 3).alignment = Alignment(wrap_text=True, vertical="top")
                ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=7)
                kapsam_satiri = r
            elif etiket == "Yayın / Revizyon Tarihi" and re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(deger)):
                ws.cell(r, 3).value = datetime.date.fromisoformat(deger)
                ws.cell(r, 3).number_format = "DD.MM.YYYY"
                ws.cell(r, 3).alignment = Alignment(horizontal="left")
            r += 1

        for baslik, metin in (("Amaç", aciklama), ("Kullanım / Güncelleme", kullanim_notu)):
            if metin:
                r += 1
                ws.cell(r, 2, self.c(baslik)).font = Font(bold=True, size=10, color=ana)
                ws.cell(r + 1, 2, self.c(metin)).alignment = Alignment(wrap_text=True, vertical="top")
                ws.merge_cells(start_row=r + 1, start_column=2, end_row=r + 4, end_column=7)
                r += 5

        ws.column_dimensions["A"].width = 2
        ws.column_dimensions["B"].width = 28
        for c in "CDEFG":
            ws.column_dimensions[c].width = 20
        if kapsam_satiri:       # sutun genislikleri belli olduktan sonra
            ws.row_dimensions[kapsam_satiri].height = satir_yuksekligi(ws, kapsam_satiri)
        self._yazdirma(ws, yatay=False)
        self._bilgi, self._bilgi_son = ws, r
        return self

    def _logo_ekle(self, ws) -> None:
        """Logo Bilgi sayfasinin sag ustune gelir. Pillow yoksa logosuz devam edilir."""
        if not self.logo:
            return
        try:
            import PIL  # noqa: F401
        except ImportError:
            return
        from openpyxl.drawing.image import Image
        resim = Image(self.logo)
        oran = min(170 / resim.width, 60 / resim.height, 1)
        resim.width, resim.height = resim.width * oran, resim.height * oran
        ws.add_image(resim, "F1")

    def _sayfa_kopruleri(self) -> None:
        ws = getattr(self, "_bilgi", None)
        hedefler = [s for s in self.wb.worksheets if s is not ws and s.sheet_state == "visible"]
        if ws is None or not hedefler:
            return
        r = self._bilgi_son + 1
        ws.cell(r, 2, self.c("Sayfalar")).font = Font(bold=True, size=10, color=self.palet["ana"])
        for i, hedef in enumerate(hedefler, start=r + 1):
            c = ws.cell(i, 2, hedef.title)
            c.hyperlink = Hyperlink(ref=c.coordinate, location=f"'{hedef.title}'!A1")
            c.font = Font(size=10, underline="single", color=self.palet["vurgu"])

    # ------------------------------------------------------------------ sayfa
    def _sayfa_ac(self, ad: str, basliklar: Sequence[str]):
        """Kimlik satirlari ve 4. satirda baslik; Turkce adla kaydeder."""
        baslik = self.c.sayfa(ad)
        if baslik.lower() in {x.lower() for x in self.wb.sheetnames}:
            raise ValueError(f"{ad}: başka bir sayfa aynı İngilizce adı taşıyor veya sayfa yinelenmiş ({baslik})")
        ws = self.wb.create_sheet(baslik)
        anahtar = sayfa_adi(ad)
        self._sayfalar[anahtar] = ws
        self.sutunlar[anahtar] = {b: i for i, b in enumerate(basliklar, start=1)}
        m = self.meta
        ws["A1"] = ws.title
        ws["A1"].font = Font(size=14, bold=True, color=self.palet["ana"])
        ws["A2"] = " | ".join(x for x in (m["kurulus"], f"{self.c(m['kod'])} {m['ad']}".strip(),
                                          f"{self.c('Rev.')} {m['revizyon']}", m["gizlilik"]) if x)
        ws["A2"].font = Font(size=9, color="595959")
        for i, b in enumerate(basliklar, start=1):
            c = ws.cell(BASLIK_SATIRI, i, self.c(b))
            c.font = Font(bold=True, color="FFFFFF", size=10)
            c.fill = self._ana_dolgu
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            c.border = self._kenar
        ws.row_dimensions[BASLIK_SATIRI].height = 32
        ws.freeze_panes = f"A{ILK_VERI}"
        ws.print_title_rows = f"{BASLIK_SATIRI}:{BASLIK_SATIRI}"
        ws.sheet_view.zoomScale = 100
        self._yazdirma(ws)
        return ws

    def sayfa(self, ad: str, basliklar: Sequence[str], satirlar: Sequence[Sequence] = (),
              genislikler: Sequence[float] | None = None,
              listeler: dict | None = None,
              formuller: dict | None = None,
              isi_haritasi: Sequence[str] = (),
              durum_sutunu: str | Sequence[str] | None = None,
              bos_satir: int = 0,
              notlar: dict | None = None) -> "YSKayit":
        """
        listeler   : {"Sutun adi": [secenekler]}   -> acilir liste
        formuller  : {"Sutun adi": "=[Olasilik]{r}*[Etki]{r}"}
                     {r} satir numarasi, [Baslik Adi] o sutunun harfi ile degisir.
                     Harf yerine baslik adi kullanmak, sutun sirasi degisince
                     formulun bozulmasini onler. Baska sayfadaki sabit aralik icin
                     ILK_VERI kullanin (veri 5. satirda baslar).
        isi_haritasi: sayisal sutunlarda yesil-sari-kirmizi renk skalasi
        durum_sutunu: "Acik/Kapali/Devam" tarzi sutuna renk kodu
        bos_satir  : kullanicinin dolduracagi bos satir sayisi
        notlar     : {"Sutun adi": "hucre aciklamasi"}
        """
        ws = self._sayfa_ac(ad, basliklar)
        idx = self.sutunlar[sayfa_adi(ad)]
        n = len(basliklar)
        toplam = list(satirlar) + [[""] * n for _ in range(bos_satir)]

        bicimler = []       # tek/cift satir bicimi bir kez kurulur, hucrelere kopyalanir
        for dolgu in (self._zemin, None):
            c = ws.cell(ILK_VERI, 1)
            c.border, c.font = self._kenar, Font(size=9.5)
            c.alignment = Alignment(vertical="top", wrap_text=True)
            c.fill = dolgu or PatternFill()
            bicimler.append(copy.copy(c._style))
        for ri, satir in enumerate(toplam, start=ILK_VERI):
            for ci in range(1, n + 1):
                c = ws.cell(ri, ci, self.c(satir[ci - 1]) if ci - 1 < len(satir) else "")
                c._style = copy.copy(bicimler[(ri - ILK_VERI + 1) % 2])
        son = max(ILK_VERI, ILK_VERI + len(toplam) - 1)

        for sutun, kalip in (formuller or {}).items():
            # Formullerde sutun harfi yerine BASLIK ADI kullanilabilir: [Risk Skoru]{r}
            # Boylece sutun sirasi degistiginde formul bozulmaz - elle harf saymak
            # bu dosyalarda en sik yapilan hatadir.
            if sutun not in idx:
                continue

            def harf_koy(m: re.Match[str]) -> str:
                if m.group(1) not in idx:
                    raise KeyError(f"Formulde bilinmeyen sutun: {m.group(1)}")
                return get_column_letter(idx[m.group(1)])

            cevrilmis = self.c.formul(re.sub(r"\[([^\]]+)\]", harf_koy, kalip))
            for ri in range(ILK_VERI, son + 1):
                ws.cell(ri, idx[sutun]).value = cevrilmis.format(r=ri)

        def aralik(sutun: str) -> str:
            harf = get_column_letter(idx[sutun])
            return f"{harf}{ILK_VERI}:{harf}{max(son, _SON_KURAL_SATIRI)}"

        for sutun, secenekler in (listeler or {}).items():
            if sutun not in idx:
                continue
            metinler = [str(self.c(x)) for x in secenekler]
            if self.dil != "tr" and len(set(metinler)) < len(metinler):
                raise ValueError(f"{ad} / {sutun}: farklı seçenekler aynı İngilizce karşılığa düşüyor: {metinler}")
            metin = ",".join(metinler)
            uzun = len(metin) > 255 or metin.count(",") >= len(metinler)
            dv = DataValidation(type="list", formula1=self._liste_araligi(sutun, metinler) if uzun else f'"{metin}"',
                                allow_blank=True, showDropDown=False)
            dv.error = self.c("Lütfen listeden bir değer seçin.")
            dv.errorTitle = self.c("Geçersiz değer")
            ws.add_data_validation(dv)
            dv.add(aralik(sutun))

        for sutun in isi_haritasi:
            if sutun in idx:
                ws.conditional_formatting.add(
                    aralik(sutun),
                    ColorScaleRule(start_type="min", start_color="63BE7B",
                                   mid_type="percentile", mid_value=50, mid_color="FFEB84",
                                   end_type="max", end_color="F8696B"))

        for sutun in [durum_sutunu] if isinstance(durum_sutunu, str) else durum_sutunu or ():
            if sutun not in idx:
                continue
            for kelime, renk in DURUM_RENKLERI.items():
                ws.conditional_formatting.add(aralik(sutun), CellIsRule(
                    operator="equal", formula=[f'"{self.c(kelime)}"'],
                    fill=PatternFill("solid", fgColor=renk, bgColor=renk)))

        if notlar:
            from openpyxl.comments import Comment
            for sutun, metin in notlar.items():
                if sutun in idx:
                    metin = self.c(metin)
                    ws.cell(BASLIK_SATIRI, idx[sutun]).comment = Comment(
                        metin, self.c("Yönetim Sistemi"), width=300,
                        height=max(60, 20 * (len(metin) // 38 + 2)))   # uzun aciklama kesilmesin

        for b, i in idx.items():
            bicim = tarih_bicimi_sec(b)
            if bicim:       # seri sayi (46000) yerine tarih gorunsun: girilen, formul ve bos satirlar
                for ri in range(ILK_VERI, son + 1):
                    ws.cell(ri, i).number_format = bicim

        for i, b in enumerate(basliklar, start=1):
            g = genislikler[i - 1] if genislikler and i <= len(genislikler) else (
                None if genislikler else max(12, min(40, len(b) + 6)))
            if g:
                ws.column_dimensions[get_column_letter(i)].width = g
        self._baslik_yuksekligi(ws, n)
        ws.auto_filter.ref = f"A{BASLIK_SATIRI}:{get_column_letter(n)}{son}"
        return self

    def _baslik_yuksekligi(self, ws, n: int) -> None:
        """Dar sutunda uc satira inen baslik kirpilmasin."""
        en_cok = max((satir_sayisi(ws.cell(BASLIK_SATIRI, i).value, (ws.column_dimensions[get_column_letter(i)].width or 10) - 2)
                      for i in range(1, n + 1)), default=1)
        ws.row_dimensions[BASLIK_SATIRI].height = max(32, 14 * en_cok + 4)

    def _liste_araligi(self, sutun: str, metinler: Sequence[str]) -> str:
        """Hucreye sigmayan (255 karakter) veya virgul iceren secenekleri 'Listeler' sayfasina yazar."""
        if self._listeler is None:
            self._listeler = self.wb.create_sheet(self.c.sayfa("Listeler"))
            self._listeler.sheet_state = "hidden"      # acilir liste calisir, sayfa basilmaz
        ws = self._listeler
        i = ws.max_column + 1 if ws["A1"].value else 1
        harf = get_column_letter(i)
        ws.cell(1, i, self.c(sutun)).font = Font(bold=True, size=10, color=self.palet["ana"])
        for r, m in enumerate(metinler, start=2):
            ws.cell(r, i, m).alignment = Alignment(wrap_text=True, vertical="top")
        ws.column_dimensions[harf].width = 48
        return f"'{ws.title}'!${harf}$2:${harf}${len(metinler) + 1}"

    def sayfa_al(self, ad: str) -> tuple[Any, dict[str, int]]:
        """Turkce sayfa adindan (calisma sayfasi, {baslik: sutun no})."""
        return self._sayfalar[sayfa_adi(ad)], self.sutunlar[sayfa_adi(ad)]

    def baski_alani(self, sayfa: str, son_sutun: str) -> None:
        """Yalniz ilk sutundan son_sutun'a kadar basilir; sagdaki alanlar dosyada kalir."""
        ws, idx = self.sayfa_al(sayfa)
        ws.print_area = f"A1:{get_column_letter(idx[son_sutun])}{ws.max_row}"

    def hucre(self, sayfa: str, sira: int, sutun: str, deger: Any) -> None:
        """Veri satirina (0'dan baslar) cevrilmeden deger yazar."""
        anahtar = sayfa_adi(sayfa)
        self._sayfalar[anahtar].cell(ILK_VERI + sira, self.sutunlar[anahtar][sutun]).value = deger

    def degerleri_yaz(self, sayfa: str, satirlar: Sequence[Sequence]) -> "YSKayit":
        """Firma verisini (surec adi, rol, olcum) cevirmeden, bicimi hazir satirlara yazar."""
        basliklar = list(self.sutunlar[sayfa_adi(sayfa)])
        for i, satir in enumerate(satirlar):
            for sutun, deger in zip(basliklar, satir):
                self.hucre(sayfa, i, sutun, deger)
        return self

    def tarih_bicimi(self, sayfa: str, sutunlar: Sequence[str]) -> "YSKayit":
        """Formulle hesaplanan tarih sutunlari seri sayi yerine GG.AA.YYYY gorunsun."""
        ws, idx = self._sayfalar[sayfa_adi(sayfa)], self.sutunlar[sayfa_adi(sayfa)]
        for s in sutunlar:
            if s in idx:
                for r in range(ILK_VERI, ws.max_row + 1):
                    ws.cell(r, idx[s]).number_format = "DD.MM.YYYY"
        return self

    def ozet_sayfasi(self, ad: str, kaynak_sayfa: str, sutun: str,
                     basliklar: Sequence[str]) -> "YSKayit":
        """Basit sayim ozeti - denetimde 'bu kayittan ne cikiyor' sorusunun cevabi."""
        kaynak = sayfa_adi(kaynak_sayfa)
        if sutun not in self.sutunlar[kaynak]:
            return self
        harf = get_column_letter(self.sutunlar[kaynak][sutun])
        ws = self._sayfa_ac(ad, [sutun, "Adet"])
        kaynak_adi = self._sayfalar[kaynak].title
        for i, b in enumerate(basliklar, start=ILK_VERI):
            ws.cell(i, 1, self.c(b)).border = self._kenar
            ws.cell(i, 2, f"=COUNTIF('{kaynak_adi}'!${harf}${ILK_VERI}:${harf}${_SON_KURAL_SATIRI},A{i})"
                    ).border = self._kenar
        ws.column_dimensions["A"].width = 28
        ws.column_dimensions["B"].width = 10
        return self

    def _tarih_ve_yukseklik(self) -> None:
        """Sonradan yazilan degerleri de kapsar: tarih degeri GG.AA.YYYY, uzun metinli veri satiri tam gorunur."""
        for ws in self.wb.worksheets:
            for satir in ws.iter_rows():
                for h in satir:
                    if isinstance(h.value, datetime.date) and h.number_format.lower().startswith(("general", "yyyy")):
                        saatli = isinstance(h.value, datetime.datetime) and h.value.time() != datetime.time()
                        h.number_format = "DD.MM.YYYY HH:MM" if saatli else "DD.MM.YYYY"
        for ws in self._sayfalar.values():
            for r in range(ILK_VERI, ws.max_row + 1):
                yukseklik = satir_yuksekligi(ws, r)
                if yukseklik:
                    ws.row_dimensions[r].height = max(yukseklik, ws.row_dimensions[r].height or 0)

    def kaydet(self, yol: str) -> str:
        """Dosyayi yazar. Eksik ceviri varsa yazmaz. Yazma yarida kalirsa eski dosya bozulmaz."""
        self._sayfa_kopruleri()
        if self._listeler is not None:
            self.wb.move_sheet(self._listeler, len(self.wb.sheetnames))
        if self.c.eksik:
            raise ValueError(f"{self.meta['kod']}: İngilizce karşılığı olmayan {len(self.c.eksik)} metin:\n"
                             + "\n".join(self.c.eksik))
        self._tarih_ve_yukseklik()
        os.makedirs(os.path.dirname(os.path.abspath(yol)), exist_ok=True)
        gecici = f"{yol}.yaziliyor"
        try:
            self.wb.save(gecici)
            os.replace(gecici, yol)
        finally:
            if os.path.exists(gecici):
                os.remove(gecici)
        return yol


if __name__ == "__main__":
    import tempfile
    k = YSKayit("ÖRNEK A.Ş.", "Risk Envanteri", "YS-BG-FR-03", tarih="2026-08-11")
    k.bilgi_sayfasi(aciklama="Madde 6.1.2 ve 8.2 kapsamında risk kaydı.")
    k.sayfa("Risk Envanteri", ["Risk No", "Olasılık", "Etki", "Risk Skoru", "Durum"],
            [["R-001", 4, 5, "", "Devam"]],
            listeler={"Durum": ["Açık", "Devam", "Kapalı"]},
            formuller={"Risk Skoru": '=IF([Etki]{r}="","",[Olasılık]{r}*[Etki]{r})'},
            isi_haritasi=["Risk Skoru"], durum_sutunu="Durum", bos_satir=30)
    k.ozet_sayfasi("Özet", "Risk Envanteri", "Durum", ["Açık", "Devam", "Kapalı"])
    print(k.kaydet(os.path.join(tempfile.gettempdir(), "ornek_risk.xlsx")))
