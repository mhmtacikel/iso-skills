#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
kayit_bagi.py — Envanter, etki degerlendirmesi ve risk kayitlari arasindaki numara baglari.

Tutarlilik taramasinin 23-26., 29. ve 30. kurallari buradadir:
  23 Kirik kayit numarasi (bloker): numara sette tanimli degil veya iki kez tanimli.
  24 Riske baglanmayan kayit (uyari): envanter satirinin ne riski ne de gerekcesi var.
  25 Firmaya ozgu olmayan risk (uyari): senaryoda firmanin kaydi, sistemi, yeri veya sureci gecmiyor.
  26 Eski risk formu yapisi (uyari): 3.x sutunlari; bu dosyada 23-25 calismaz.
  29 Kayitlar arasi uyumsuzluk (uyari): iki kayit ayni olguyu farkli gosteriyor. Ilgili dosya sette yoksa
     kontrol atlanir; bos ve [DOLDURULACAK]/[teyit] hucre uyumsuzluk sayilmaz.
  30 Etki 5 esigi ile puan uyusmuyor (uyari): senaryo profildeki Etki 5 esiginin butun anahtarlarini
     tasiyor ama Kurulusa Etki 5'ten kucuk.
"""
from __future__ import annotations

import functools
import json
import math
import os
import re
from collections import defaultdict
from typing import Any, NamedTuple

BASLIK_SATIRI = 4              # 4.0 formlari; 3.x formlarinda baslik 1. satirdaydi
RISK = "Risk Envanteri"
# Numaranin tanimlandigi sayfa -> on ek deseni. Baska sayfadaki ayni numara atiftir.
TANIM_SAYFALARI = {
    "Varlık Envanteri": "VG", "Asset Inventory": "VG", "İşleme Envanteri": "İF", "Processing Inventory": "İF",
    "YZ Sistem Envanteri": "YZ", "AI System Inventory": "YZ", "Sistem Bileşenleri": "BL", "System Components": "BL",
    "Veri Kaynakları": "VS", "Data Sources": "VS", "Sağlayıcılar": "SG", "Providers": "SG",
    "Değerlendirme": "ED-(?:KV|YZ)", "Evaluation": "ED-(?:KV|YZ)", "BIA": "FA", "Hizmet Kataloğu": "HZ", "Service Catalogue": "HZ",
    RISK: "R-[A-ZÇĞİÖŞÜ]{2}", "Risk Register": "R-[A-ZÇĞİÖŞÜ]{2}", "Risk Değerlendirmesi": "R-[A-ZÇĞİÖŞÜ]{2}",
    "Risk Assessment": "R-[A-ZÇĞİÖŞÜ]{2}"}
NUMARA_RE = re.compile(r"(?<![\w-])(ED-(?:KV|YZ)|R-[A-ZÇĞİÖŞÜ]{2}|VG|İF|YZ|BL|VS|SG|FA|HZ)-(\d{2,3})(?!\d)")
AD_SUTUNLARI = ("Varlık Grubu", "Faaliyet Adı", "Sistem Adı", "Faaliyet", "Hizmet Adı", "Hizmet")
AYRINTI_SUTUNLARI = ("İlgili Kişi Grubu", "Veri Kategorileri", "Amaçlanan Kullanım", "Etkilenen Kişi Grubu")
KAPALI = frozenset(("Emekli", "Retired", "Sonlandırıldı", "Terminated"))
ESKI_SUTUNLAR = ("Tehdit", "Açıklık", "Risk Skoru", "Kesinti Senaryosu", "Tetikleyici / Senaryo", "Risk Tanımı")
# Her firmada gecen sozcukler: senaryoyu firmaya ozgu yapmaz.
GENEL = frozenset("""sistem yönetim veri bilgi müşteri risk süreç hizmet kişisel işleme kayıt yazılım güvenlik ofis merkez kurum
çalışan personel dosya ortam erişim yetkisiz sunucu eğitim uzaktan çalışma tedarikçi yedek hesap proje geliştirme destek
satış teknoloji platform uygulama işlemleri işlem ihlal kaybı kesinti saldırı""".split())


class Satir(NamedTuple):
    dosya: str
    sayfa: str
    no: int
    en: bool
    hucre: dict[str, str]
    ilk: str


@functools.lru_cache(maxsize=None)
def _en() -> dict[str, str]:
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ceviri_ortak_en.json"), encoding="utf-8") as f:
        return json.load(f)


def _al(satir: Satir, baslik: str) -> str:
    return satir.hucre.get(baslik) or satir.hucre.get(_en().get(baslik, ""), "")


def _kucuk(metin: str) -> str:
    return metin.replace("İ", "i").replace("I", "ı").lower()


def _kokler(metin: str) -> set[str]:
    """Anlamli sozcuklerin ilk bes harfi."""
    return {s[:5] for s in re.findall(r"\w+", _kucuk(metin)) if len(s) >= 3 and not s.isdigit()
            and not any(s.startswith(g[:5]) for g in GENEL)}


def _ingilizce(ad: str) -> bool:
    return bool(re.match(r"(?:YS-\S+\s+)?EN ", ad))


def _dosyalar(kok: str, uzanti: tuple[str, ...]) -> list[str]:
    sonuc = []
    for d, dirs, adlar in os.walk(kok):
        dirs[:] = sorted(a for a in dirs if "_to_delete" not in a and a not in (".git", ".claude", ".agents", "__pycache__"))
        sonuc += [os.path.relpath(os.path.join(d, a), kok) for a in sorted(adlar)
                  if a.lower().endswith(uzanti) and not a.startswith(("~$", "."))]
    return sonuc


Sayfalar = dict[tuple[str, str], list[str]]      # {(dosya, sayfa): basliklar}; bos formun sayfasi da burada


def _hucre_metin(h: Any) -> str:
    """Formulleri atlar; metin ve sayisal hucre degerlerini metne cevirir."""
    if isinstance(h, str):
        return "" if h.startswith("=") else h
    if isinstance(h, (int, float)) and not isinstance(h, bool) and math.isfinite(h):
        return str(int(h)) if isinstance(h, int) or h.is_integer() else str(h)
    return ""


def _satirlar(kok: str) -> tuple[list[Satir], list[str], Sayfalar]:
    """Butun formlarin veri satirlari, eski yapidaki risk dosyalari ve sayfalar. Okunamayan dosya kural 18'dedir."""
    from openpyxl import load_workbook
    satirlar: list[Satir] = []
    eski: list[str] = []
    sayfalar: Sayfalar = {}
    for rel in _dosyalar(kok, (".xlsx", ".xlsm")):
        try:
            wb = load_workbook(os.path.join(kok, rel), read_only=True, data_only=False)
        except Exception:
            continue
        try:
            bu: list[Satir] = []
            bu_sayfalar: Sayfalar = {}
            eski_mi = False
            for ws in wb.worksheets:
                bas: list[str] = []
                ilk = next(ws.iter_rows(min_row=1, max_row=1, values_only=True), ())
                bas_satiri = 1 if sum(h is not None for h in ilk) > 2 else BASLIK_SATIRI
                for r, hucreler in enumerate(ws.iter_rows(min_row=bas_satiri, values_only=True), start=bas_satiri):
                    if r == bas_satiri:
                        bas = [str(h).strip() if h is not None else "" for h in hucreler]
                        bu_sayfalar[(rel, ws.title)] = bas
                        if (TANIM_SAYFALARI.get(ws.title, "").startswith("R-") and "Risk No" in bas
                                and "Kaynak No" not in bas and _en().get("Kaynak No") not in bas and set(ESKI_SUTUNLAR) & set(bas)):
                            eski_mi = True
                        continue
                    deger = [_hucre_metin(h) for h in hucreler]
                    if any(deger):
                        bu.append(Satir(rel, ws.title, r, _ingilizce(os.path.basename(rel)),
                                        {b: d for b, d in zip(bas, deger) if b and d}, deger[0]))
            if eski_mi:
                eski.append(rel)
            else:
                satirlar += bu
                sayfalar.update(bu_sayfalar)
        finally:
            wb.close()
    return satirlar, eski, sayfalar


def _tanimlar(satirlar: list[Satir]) -> dict[tuple[bool, str], list[Satir]]:
    sonuc: dict[tuple[bool, str], list[Satir]] = defaultdict(list)
    for s in satirlar:
        desen = TANIM_SAYFALARI.get(s.sayfa)
        if desen and re.fullmatch(rf"{desen}-\d{{2,3}}", s.ilk.strip()):
            sonuc[(s.en, s.ilk.strip())].append(s)
    return sonuc


def kayit_numaralari(kok: str) -> dict[str, tuple[str, int]]:
    """{numara: (dosya, satir)}: sette tanimli butun kayit numaralari. Turkce tanim onceliklidir."""
    tanim = _tanimlar(_satirlar(kok)[0])
    return {no: (s[0].dosya, s[0].no) for (en, no), s in sorted(tanim.items(), key=lambda x: not x[0][0])}


def _risk_mi(s: Satir) -> bool:
    return TANIM_SAYFALARI.get(s.sayfa, "").startswith("R-") and bool(_al(s, "Risk Senaryosu"))


def risk_satirlari(kok: str) -> list[tuple[str, str, str]]:
    """Projedeki risk formlarinin satirlari: (dosya, risk no, senaryo)."""
    return [(s.dosya, s.ilk, _al(s, "Risk Senaryosu")) for s in _satirlar(kok)[0] if _risk_mi(s)]


def _ozgu_mu(senaryo: str, kaynak_adlari: list[str], profil_adlari: list[str], surec_adlari: list[str]) -> bool:
    """Kaydin, sistemin veya yerin adindan bir sozcuk; surec adi ya da veri turunden iki sozcuk yeterlidir."""
    sozcukler = re.findall(r"\w+", _kucuk(senaryo))

    def gecen(ad: str) -> int:
        """Adin kac sozcugu senaryoda (ek almis hâliyle de) geciyor?"""
        return sum(any(s.startswith(k) for s in sozcukler) for k in _kokler(ad))
    if any(map(gecen, profil_adlari + kaynak_adlari)):
        return True
    return any(k and gecen(ad) >= min(2, k) for ad in surec_adlari for k in [len(_kokler(ad))])


# ---------------------------------------------------------------- 29: kayitlar arasi uyum
BEKLEYEN_RE = re.compile(r"\[\s*(?:doldurulacak|teyit|to be|to confirm)", re.IGNORECASE)
BEYAN_AKTARIM = {False: ("A.1.5.2", "A.1.5.3", "A.1.5.4"),      # veri sorumlusu (27701:2025)
                 True: ("A.2.5.2", "A.2.5.3")}                  # veri isleyen


def _baslik(ad: str) -> str:
    """Ortak ve skill sozlugu Ingilizce basligi buyuk harf ve nokta farkiyla yazabilir."""
    return ad.rstrip(".").casefold()


def _karsiliklar(tr: str) -> set[str]:
    return {_baslik(tr), _baslik(_en().get(tr, tr))}


def _alan(s: Satir, baslik: str) -> str:
    adlar = _karsiliklar(baslik)
    return next((d.strip() for b, d in s.hucre.items() if _baslik(b) in adlar), "")


def _es(deger: str, tr: str) -> bool:
    return _baslik(deger) in _karsiliklar(tr)


def _bekliyor(deger: str) -> bool:
    return bool(BEKLEYEN_RE.search(deger.replace("İ", "i")))


def _nolar(deger: str, onek: str) -> list[str]:
    if onek == "İF":                                        # "İF-01–İF-05" araligi tek tek numaraya acilir
        deger = re.sub(r"İF-(\d{2,3})\s*[-–—]\s*İF-(\d{2,3})(?!\d)", lambda m: ", ".join(
            f"İF-{i:0{len(m[1])}d}" for i in range(int(m[1]), int(m[2]) + 1)) or m[0], deger)
    return re.findall(rf"(?<![\w-]){onek}-\d{{2,3}}(?!\d)", deger)


def _yer(s: Satir) -> str:
    return f"{s.dosya} [{s.sayfa} satır {s.no}]"


class _Set:
    """Bir dildeki formlar: sayfaya gore satirlar ve tanimli numaralar."""

    def __init__(self, satirlar: list[Satir], sayfalar: Sayfalar, tanim: dict[tuple[bool, str], list[Satir]], en: bool):
        self.satirlar = [s for s in satirlar if s.en == en]
        self.sayfalar = {k: v for k, v in sayfalar.items() if _ingilizce(os.path.basename(k[0])) == en}
        self.tanim = {no: yer[0] for (e, no), yer in tanim.items() if e == en}
        self.var = {no for _, no in tanim}          # tanimsiz numara kural 23'tedir

    @staticmethod
    def _adlar(tr: str) -> set[str]:
        return {a.replace("/", "-") for a in (tr, _en().get(tr, tr))}

    def sayfa(self, *tr: str) -> list[Satir]:
        adlar = set().union(*map(self._adlar, tr))
        return [s for s in self.satirlar if s.sayfa in adlar]

    def dosya(self, tr: str, sutun: str = "") -> str:
        """Sayfayi tasiyan dosya; sette yoksa bos."""
        return next((rel for (rel, ad), bas in self.sayfalar.items() if ad in self._adlar(tr)
                     and (not sutun or _karsiliklar(sutun) & set(map(_baslik, bas)))), "")

    def faaliyetler(self) -> dict[str, Satir]:
        return {s.ilk.strip(): s for s in self.sayfa("İşleme Envanteri") if self.tanim.get(s.ilk.strip()) == s}

    def riskler(self) -> dict[str, Satir]:
        return {no: s for no, s in self.tanim.items() if _risk_mi(s)}


def _aktarim_uyumu(k: _Set) -> list[str]:
    """1: yurt disi alani ile Aktarim No. 2: faaliyet ile aktarim satiri birbirini gosterir."""
    kayit = k.dosya("Yurt Dışı Aktarım")
    if not kayit:
        return []
    sonuc: list[str] = []
    faaliyetler = k.faaliyetler()
    satirlar = k.sayfa("Yurt Dışı Aktarım")
    anilan: dict[str, str] = defaultdict(str)               # {aktarim no: satirlarindaki İF No hucreleri}
    for a in satirlar:
        for ak in _nolar(_alan(a, "Aktarım No"), "AK"):
            anilan[ak] += " " + _alan(a, "İF No")
    bildirilen: set[str] = set()
    for no, f in faaliyetler.items():
        bayrak, aktarim = _alan(f, "Yurt Dışına Aktarım"), _alan(f, "Aktarım No")
        if _alan(f, "Durum") and _es(_alan(f, "Durum"), "Sonlandırıldı") or _bekliyor(aktarim):
            continue
        if _es(bayrak, "Var") and not aktarim:
            sonuc.append(f"{_yer(f)}: {no} yurt dışına aktarım yapıyor ama Aktarım No boş; numarayı {kayit} "
                         "kaydından bu sütuna yazın")
            bildirilen.add(no)
        elif _es(bayrak, "Yok") and aktarim:
            sonuc.append(f"{_yer(f)}: {no} için yurt dışına aktarım yok yazılı ama Aktarım No {aktarim}; iki sütundan "
                         "yanlış olanı düzeltin")
            bildirilen.add(no)
        else:
            for ak in _nolar(aktarim, "AK"):
                if ak not in anilan:
                    sonuc.append(f"{_yer(f)}: {no} faaliyetindeki {ak} {kayit} kaydında yok; numarayı düzeltin veya "
                                 "aktarım satırını ekleyin")
                elif no not in _nolar(anilan[ak], "İF") and not _bekliyor(anilan[ak]):
                    satir = next(a for a in satirlar if ak in _nolar(_alan(a, "Aktarım No"), "AK"))
                    sonuc.append(f"{_yer(satir)}: {ak} satırında {no} yok ama faaliyet bu aktarımı gösteriyor; İF No "
                                 "sütununu veya envanterdeki Aktarım No'yu düzeltin")
    for a in satirlar:
        aktarimlar = _nolar(_alan(a, "Aktarım No"), "AK")
        if not aktarimlar or _es(_alan(a, "Durum"), "Sonlandırıldı"):
            continue
        for no in _nolar(_alan(a, "İF No"), "İF"):
            f = faaliyetler.get(no)
            if (f and no not in bildirilen and not _bekliyor(_alan(f, "Aktarım No"))
                    and not set(aktarimlar) & set(_nolar(_alan(f, "Aktarım No"), "AK"))):
                sonuc.append(f"{_yer(f)}: {no} faaliyetinin Aktarım No sütununda {aktarimlar[0]} yok ama {kayit} bu "
                             "faaliyeti o satırda gösteriyor; envanteri veya aktarım satırını düzeltin")
    return sonuc


def _saklama_uyumu(k: _Set) -> list[str]:
    """3: her faaliyet saklama ve imha tablosunda."""
    tablo = k.dosya("Saklama ve İmha")
    if not tablo:
        return []
    hucreler = [_alan(s, "İF No") for s in k.sayfa("Saklama ve İmha")]
    if any(re.match(r"(?:tüm|bütün|all\b)", _kucuk(h)) for h in hucreler):      # "Tümü": hepsi karsilanmis
        return []
    olan = {no for h in hucreler for no in _nolar(h, "İF")}
    return [f"{_yer(f)}: {no} saklama ve imha tablosunda yok; {tablo} dosyasına satır ekleyin"
            for no, f in k.faaliyetler().items() if no not in olan]


def _etki_uyumu(k: _Set) -> list[str]:
    """4: etki degerlendirmesi gerekli denen faaliyet ile ED numarasi."""
    kayit = k.dosya("Değerlendirme", "İF No")               # YZ degerlendirmesinde İF No sutunu yoktur
    if not kayit:
        return []
    sonuc: list[str] = []
    for no, f in k.faaliyetler().items():
        gerekli = _alan(f, "Etki Değerlendirmesi Gerekli mi") or _alan(f, "DPIA Gerekli mi")
        ed = _alan(f, "ED No")
        if _bekliyor(ed) or _es(_alan(f, "Durum"), "Sonlandırıldı"):
            continue
        if _es(gerekli, "Evet"):
            if not ed:
                sonuc.append(f"{_yer(f)}: {no} için etki değerlendirmesi gerekli ama ED No boş; {kayit} dosyasındaki "
                             "numarayı yazın")
            for x in _nolar(ed, "ED-KV"):
                icerik = _alan(k.tanim[x], "İF No") if x in k.tanim else ""
                if x in k.tanim and no not in _nolar(icerik, "İF") and not _bekliyor(icerik):
                    sonuc.append(f"{_yer(k.tanim[x])}: {x} değerlendirmesinde {no} yok ama faaliyet bu numarayı "
                                 "gösteriyor; İF No sütununu veya envanterdeki ED No'yu düzeltin")
        elif _es(gerekli, "Hayır") and ed:
            sonuc.append(f"{_yer(f)}: {no} için etki değerlendirmesi gerekli değil yazılı ama ED No {ed}; iki sütundan "
                         "yanlış olanı düzeltin")
    return sonuc


def _zarar_satiri_uyumu(k: _Set) -> list[str]:
    """5: riskin gosterdigi degerlendirmede bu risk numarali satir bulunur."""
    sonuc: list[str] = []
    for no, r in k.riskler().items():
        for ed in _nolar(_alan(r, "ED No"), "ED-(?:KV|YZ)"):
            if ed not in k.tanim:
                continue
            dosya = k.tanim[ed].dosya
            sayfalar = {ad for (rel, ad), bas in k.sayfalar.items() if rel == dosya and ad != r.sayfa
                        and all(_karsiliklar(b) & set(map(_baslik, bas)) for b in ("ED No", "Risk No"))}
            hucreler = [_alan(s, "Risk No") for s in k.satirlar
                        if s.dosya == dosya and s.sayfa in sayfalar and ed in _nolar(_alan(s, "ED No"), "ED-(?:KV|YZ)")]
            if sayfalar and not any(map(_bekliyor, hucreler)) and not any(no in _nolar(h, "R-[A-ZÇĞİÖŞÜ]{2}") for h in hucreler):
                sonuc.append(f"{_yer(r)}: {no} {ed} değerlendirmesini gösteriyor ama {dosya} dosyasında bu risk "
                             "numaralı satır yok; zarar satırına Risk No yazın veya riskteki ED No'yu düzeltin")
    return sonuc


def _kisisel_risk_uyumu(k: _Set) -> list[str]:
    """6: 27001'de kisisel veri riski 27701 riskine ve kisisel veri iceren varliga baglanir."""
    sonuc: list[str] = []
    riskler = k.riskler()
    form27701 = next((s.dosya for no, s in riskler.items() if no.startswith("R-KV-")), "")
    for no, r in riskler.items():
        if not no.startswith("R-BG-") or not _es(_alan(r, "Kişisel Veri"), "Evet"):
            continue
        ilgili = _alan(r, "İlgili Risk No")
        if form27701 and not _bekliyor(ilgili):
            karsi = _nolar(ilgili, "R-KV")
            if not karsi:
                sonuc.append(f"{_yer(r)}: {no} kişisel veri riski ama İlgili Risk No sütununda 27701 risk numarası yok; "
                             f"{form27701} dosyasındaki numarayı yazın")
            for x in karsi:
                geri = _alan(riskler[x], "İlgili Risk No") if x in riskler else ""
                # Birden cok R-BG ayni R-KV satirina baglanabilir; karsi satirin birini gostermesi yeter.
                if x in riskler and not _nolar(geri, "R-BG") and not _bekliyor(geri):
                    sonuc.append(f"{_yer(riskler[x])}: {no} riski {x} satırını gösteriyor ama {x} geri bağlanmıyor; "
                                 f"İlgili Risk No sütununa {no} yazın")
        kaynak = _alan(r, "Kaynak No")
        varliklar = [k.tanim[x] for x in _nolar(kaynak, "VG") if x in k.tanim]
        if varliklar and not _nolar(kaynak, "İF") and all(_es(_alan(v, "Kişisel Veri"), "Hayır") for v in varliklar):
            sonuc.append(f"{_yer(r)}: {no} kişisel veri riski ama {kaynak} varlıklarının hiçbirinde kişisel veri yok; "
                         f"{varliklar[0].dosya} dosyasındaki Kişisel Veri sütununu veya riskin kaynağını düzeltin")
    return sonuc


def _varlik_risk_uyumu(k: _Set) -> list[str]:
    """7: varlik satirinda anilan risk o varligi kaynak gosterir."""
    sonuc: list[str] = []
    riskler = k.riskler()
    for v in k.sayfa("Varlık Envanteri"):
        vg = v.ilk.strip()
        for no in dict.fromkeys(x for d in v.hucre.values() for x in _nolar(d, "R-[A-ZÇĞİÖŞÜ]{2}")):
            kaynak = _alan(riskler[no], "Kaynak No") if no in riskler else ""
            if not no.startswith("R-BG-") and not _nolar(kaynak, "VG"):
                continue                                    # 27701 ve 42001 riskinin kaynagi varlik olmayabilir
            if no in riskler and vg in k.tanim and vg not in _nolar(kaynak, "VG") and not _bekliyor(kaynak):
                sonuc.append(f"{_yer(v)}: {vg} satırında {no} anılıyor ama {riskler[no].dosya} dosyasında bu riskin "
                             f"Kaynak No sütununda {vg} yok; riske ekleyin veya atfı düzeltin")
    return sonuc


def _beyan_uyumu(k: _Set) -> list[str]:
    """8: beyandaki aktarim kontrolleri, o roldeki aktarim yapan butun faaliyetleri sayar."""
    aktaran: dict[bool, list[str]] = {False: [], True: []}
    for no, f in k.faaliyetler().items():
        rol = _alan(f, "Kuruluşun Rolü")
        if (rol and not _bekliyor(rol) and _es(_alan(f, "Yurt Dışına Aktarım"), "Var")
                and not _es(_alan(f, "Durum"), "Sonlandırıldı")):
            aktaran[_es(rol, "Veri işleyen")].append(no)
    sonuc: list[str] = []
    for s in k.sayfa("27701 Ek A", "27701 Annex A"):
        kontrol = s.ilk.strip()
        yazili = _alan(s, "İlgili İşleme Faaliyeti No")
        if _alan(s, "Uygulanabilir (E/H)") in ("H", "N") or _bekliyor(yazili) or not _nolar(yazili, "İF"):
            continue
        for rol, kontroller in BEYAN_AKTARIM.items():
            eksik = [x for x in aktaran[rol] if x not in _nolar(yazili, "İF")]
            if kontrol in kontroller and eksik:
                sonuc.append(f"{_yer(s)}: {kontrol} faaliyet listesinde yurt dışına aktarım yapan {', '.join(eksik)} "
                             "yok; profildeki madde_kaydi faaliyet_no alanına ekleyip beyanı yeniden üretin")
    return sonuc


def _tedarikci_uyumu(k: _Set) -> list[str]:
    """9: ayni unvanli tedarikci ile aktarim alicisi ayni faaliyetleri gosterir. Unvan tahminle eslestirilmez."""
    def topla(satirlar: list[Satir], sutun: str) -> dict[str, tuple[Satir, str]]:
        grup: dict[str, tuple[Satir, str]] = {}
        for s in satirlar:
            unvan = " ".join(_kucuk(_alan(s, sutun)).split())
            if unvan and not _es(_alan(s, "Durum"), "Sonlandırıldı"):
                ilk, hucre = grup.get(unvan, (s, ""))
                grup[unvan] = (ilk, f"{hucre} {_alan(s, 'İF No')}")
        return grup
    tedarikci = topla(k.sayfa("Tedarikçi / Alt Yüklenici"), "Unvan")
    alici = topla(k.sayfa("Yurt Dışı Aktarım"), "Alıcı (unvan)")
    aktaran = {no for no, f in k.faaliyetler().items() if not _es(_alan(f, "Yurt Dışına Aktarım"), "Yok")}
    sonuc: list[str] = []
    for unvan in tedarikci.keys() & alici.keys():
        (t, th), (a, ah) = tedarikci[unvan], alici[unvan]
        solda, sagda = _nolar(th, "İF"), _nolar(ah, "İF")
        if not solda or not sagda or _bekliyor(th) or _bekliyor(ah):
            continue
        for eksik, yer, diger in ((sorted(set(solda) & aktaran - set(sagda)), a, t), (sorted(set(sagda) - set(solda)), t, a)):
            eksik = [x for x in eksik if x in k.var]
            if eksik:
                ad = _alan(t, "Unvan")
                sonuc.append(f"{_yer(yer)}: {ad} satırında {', '.join(eksik)} yok ama {diger.dosya} aynı unvan için "
                             "gösteriyor; İF No sütununu düzeltin")
    return sorted(sonuc)


CAPRAZ_KONTROLLER = (_aktarim_uyumu, _saklama_uyumu, _etki_uyumu, _zarar_satiri_uyumu, _kisisel_risk_uyumu,
                     _varlik_risk_uyumu, _beyan_uyumu, _tedarikci_uyumu)


def _capraz(satirlar: list[Satir], sayfalar: Sayfalar, tanim: dict[tuple[bool, str], list[Satir]]) -> list[str]:
    """Kural 29. Turkce ve Ingilizce kopya kendi icinde denetlenir."""
    setler = [_Set(satirlar, sayfalar, tanim, en) for en in (False, True)]
    return list(dict.fromkeys(m for k in setler for kontrol in CAPRAZ_KONTROLLER for m in kontrol(k)))


def _etki_puani(deger: str) -> float | None:
    temiz = deger.strip().replace(",", ".")
    if not temiz:
        return None
    try:
        puan = float(temiz)
    except ValueError:
        return None
    return puan if math.isfinite(puan) else None


def _esik_uyusmazliklari(riskler: list[Satir], esikler: Any) -> list[str]:
    """Kural 30: senaryo profildeki Etki 5 esiginin butun anahtarlarini iceriyorsa Kurulusa Etki 5 olmali."""
    if not isinstance(esikler, list):
        return []
    gecerli: list[tuple[str, list[str]]] = []
    for e in esikler:
        if not isinstance(e, dict):
            continue
        olay = e.get("olay")
        anahtar = e.get("anahtar")
        if (isinstance(olay, str) and olay.strip() and isinstance(anahtar, list)
                and anahtar and all(isinstance(k, str) and k.strip() for k in anahtar)):
            gecerli.append((olay.strip(), [" ".join(_kucuk(k).split()) for k in anahtar]))
    if not gecerli:
        return []
    sonuc: list[str] = []
    for s in riskler:
        if s.en:
            continue
        etki_ham = _al(s, "Kuruluşa Etki").strip()
        puan = _etki_puani(etki_ham)
        if puan is None or puan >= 5:
            continue
        senaryo = " ".join(_kucuk(_al(s, "Risk Senaryosu")).split())
        for olay, anahtarlar in gecerli:
            if all(re.search(rf"(?<!\w){re.escape(k)}", senaryo) for k in anahtarlar):
                sonuc.append(
                    f"{_yer(s)}: {s.ilk.strip()} senaryosu '{olay}' eşiğiyle örtüşüyor ama Kuruluşa Etki "
                    f"{etki_ham}; puanı 5 yapın ya da eşiği ve senaryoyu netleştirin"
                )
    return sonuc


def bulgular(kok: str, sozluk: dict[str, Any], metinler: dict[str, str]) -> dict[str, dict[str, list[str]]]:
    """Kural 23-26, 29 ve 30. metinler: {dosya: metin}; yalniz Word ve sunum metnindeki atiflar icin kullanilir."""
    bloker: dict[str, list[str]] = defaultdict(list)
    uyari: dict[str, list[str]] = defaultdict(list)
    satirlar, eski, sayfalar = _satirlar(kok)
    for rel in eski:
        uyari["26 Eski risk formu yapisi"].append(f"{rel}: 3.x sütunları. Yeni forma geçişte her satır gözden geçirilir.")
    tanim = _tanimlar(satirlar)
    var = {no for _, no in tanim}
    onekler = {no.rsplit("-", 1)[0] for no in var}
    for (_, no), yer in sorted(tanim.items()):
        if len(yer) > 1:
            bloker["23 Kirik kayit numarasi"].append(
                f"{no} iki veya daha çok yerde tanımlı: " + "; ".join(f"{s.dosya} [{s.sayfa} satır {s.no}]" for s in yer))
    for s in satirlar:
        for no in dict.fromkeys(f"{a}-{b}" for d in s.hucre.values() for a, b in NUMARA_RE.findall(d)):
            # Eski risk dosyasindaki satirlar okunmaz; oraya giden risk atifi bulgu sayilmaz.
            # Setin baska bir listesi ayni on eki kendi sira numarasi icin kullaniyor olabilir.
            kendi_sirasi = no == s.ilk.strip() and s.sayfa not in TANIM_SAYFALARI and no.rsplit("-", 1)[0] not in onekler
            if no not in var and not kendi_sirasi and not (eski and no.startswith("R-")):
                bloker["23 Kirik kayit numarasi"].append(f"{s.dosya} [{s.sayfa} satır {s.no}]: {no} sette tanımlı değil")
    for rel, metin in metinler.items():
        if rel.lower().endswith((".docx", ".pptx")):
            for no in dict.fromkeys(f"{a}-{b}" for a, b in NUMARA_RE.findall(metin)):
                if no not in var and no.rsplit("-", 1)[0] in onekler:
                    bloker["23 Kirik kayit numarasi"].append(f"{rel}: {no} sette tanımlı değil")
    riskler = [s for s in satirlar if _risk_mi(s)]
    if not eski:
        bagli = {f"{a}-{b}" for s in riskler for a, b in NUMARA_RE.findall(_al(s, "Kaynak No"))}
        for (en, no), yer in sorted(tanim.items()):
            s = yer[0]
            if (en or no.split("-")[0] not in ("VG", "İF", "YZ") or no in bagli or _al(s, "Risk Görülmedi Gerekçesi")
                    or _al(s, "Durum") in KAPALI):
                continue
            uyari["24 Riske baglanmayan kayit"].append(f"{s.dosya} [{s.sayfa} satır {s.no}]: {no} için risk veya gerekçe yok")
    adlar = {no: next((s[0].hucre[b] for b in AD_SUTUNLARI if b in s[0].hucre), "") for (en, no), s in tanim.items() if not en}
    ayrintilar = {no: " ".join(s[0].hucre.get(b, "") for b in AYRINTI_SUTUNLARI) for (en, no), s in tanim.items() if not en}
    for s in riskler:
        kaynak = [adlar.get(f"{a}-{b}", "") for a, b in NUMARA_RE.findall(_al(s, "Kaynak No"))]
        ayrinti = [ayrintilar.get(f"{a}-{b}", "") for a, b in NUMARA_RE.findall(_al(s, "Kaynak No"))]
        if not s.en and not _ozgu_mu(_al(s, "Risk Senaryosu"), kaynak, sozluk.get("ozgu_adlar") or [],
                                     ayrinti + (sozluk.get("surec_adlari") or [])):
            uyari["25 Firmaya ozgu olmayan risk"].append(
                f"{s.dosya} [{s.sayfa} satır {s.no}]: {s.ilk} senaryosunda firmanın kaydı, sistemi, yeri veya süreci geçmiyor")
    for mesaj in _capraz(satirlar, sayfalar, tanim):
        uyari["29 Kayitlar arasi uyumsuzluk"].append(mesaj)
    for mesaj in _esik_uyusmazliklari(riskler, sozluk.get("risk_etki5_esikleri")):
        uyari["30 Etki 5 esigi ile puan uyusmuyor"].append(mesaj)
    return {"bloker": dict(bloker), "uyari": dict(uyari)}
