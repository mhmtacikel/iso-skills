#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
kayit_bagi.py — Envanter, etki degerlendirmesi ve risk kayitlari arasindaki numara baglari.

Tutarlilik taramasinin 23-26. kurallari buradadir:
  23 Kirik kayit numarasi (bloker): numara sette tanimli degil veya iki kez tanimli.
  24 Riske baglanmayan kayit (uyari): envanter satirinin ne riski ne de gerekcesi var.
  25 Firmaya ozgu olmayan risk (uyari): senaryoda firmanin kaydi, sistemi, yeri veya sureci gecmiyor.
  26 Eski risk formu yapisi (uyari): 3.x sutunlari; bu dosyada 23-25 calismaz.
"""
from __future__ import annotations

import functools
import json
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


def _satirlar(kok: str) -> tuple[list[Satir], list[str]]:
    """Butun formlarin veri satirlari ve eski yapidaki risk dosyalari. Okunamayan dosya kural 18'dedir."""
    from openpyxl import load_workbook
    satirlar: list[Satir] = []
    eski: list[str] = []
    for rel in _dosyalar(kok, (".xlsx", ".xlsm")):
        try:
            wb = load_workbook(os.path.join(kok, rel), read_only=True, data_only=False)
        except Exception:
            continue
        try:
            bu: list[Satir] = []
            eski_mi = False
            for ws in wb.worksheets:
                bas: list[str] = []
                ilk = next(ws.iter_rows(min_row=1, max_row=1, values_only=True), ())
                bas_satiri = 1 if sum(h is not None for h in ilk) > 2 else BASLIK_SATIRI
                for r, hucreler in enumerate(ws.iter_rows(min_row=bas_satiri, values_only=True), start=bas_satiri):
                    if r == bas_satiri:
                        bas = [str(h).strip() if h is not None else "" for h in hucreler]
                        if (TANIM_SAYFALARI.get(ws.title, "").startswith("R-") and "Risk No" in bas
                                and "Kaynak No" not in bas and _en().get("Kaynak No") not in bas and set(ESKI_SUTUNLAR) & set(bas)):
                            eski_mi = True
                        continue
                    deger = [h if isinstance(h, str) and not h.startswith("=") else "" for h in hucreler]
                    if any(deger):
                        bu.append(Satir(rel, ws.title, r, _ingilizce(os.path.basename(rel)),
                                        {b: d for b, d in zip(bas, deger) if b and d}, deger[0]))
            if eski_mi:
                eski.append(rel)
            else:
                satirlar += bu
        finally:
            wb.close()
    return satirlar, eski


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


def bulgular(kok: str, sozluk: dict[str, Any], metinler: dict[str, str]) -> dict[str, dict[str, list[str]]]:
    """Kural 23-26. metinler: {dosya: metin}; yalniz Word ve sunum metnindeki atiflar icin kullanilir."""
    bloker: dict[str, list[str]] = defaultdict(list)
    uyari: dict[str, list[str]] = defaultdict(list)
    satirlar, eski = _satirlar(kok)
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
    return {"bloker": dict(bloker), "uyari": dict(uyari)}
