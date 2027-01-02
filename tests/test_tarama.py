#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tutarlilik taramasi v3 (tutarlilik_tarama.py) birim ve CLI testleri."""
from __future__ import annotations

import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest
from docx import Document
from openpyxl import Workbook

import belge_dogrula
import hafiza
import tutarlilik_tarama as tt
from conftest import ORTAK_SCRIPTS
from ys_docx import Kimlik, standart_belge

TARAMA_PY = ORTAK_SCRIPTS / "tutarlilik_tarama.py"


def _cli(*arglar: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(TARAMA_PY), *arglar],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def _docx_yaz(yol: Path, paragraflar: list[str] | None = None,
              bolumler: list[tuple[str, list[str]]] | None = None) -> Path:
    yol.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()
    for p in paragraflar or []:
        doc.add_paragraph(p)
    for baslik, govde in bolumler or []:
        doc.add_heading(baslik, level=1)
        for satir in govde:
            doc.add_paragraph(satir)
    doc.save(str(yol))
    return yol


def _xlsx_yaz(yol: Path, sayfalar: dict[str, list[list]]) -> Path:
    yol.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    wb.remove(wb.active)
    for ad, satirlar in sayfalar.items():
        ws = wb.create_sheet(ad)
        for satir in satirlar:
            ws.append(satir)
    wb.save(str(yol))
    wb.close()
    return yol


def _temel_profil(**ozel) -> dict:
    p = {
        "sema_surum": "1",
        "firma": {
            "unvan": "KuzeyBulut Yazılım Teknolojileri A.Ş.",
            "kisa_ad": "KuzeyBulut",
            "nace": "62.01",
            "tehlike_sinifi": "Az Tehlikeli",
            "calisan_sayisi": 18,
            "lokasyonlar": ["İstanbul Ataşehir Ofis", "Iğdır Yedekleme Merkezi"],
            "regule": False,
            "regule_aciklama": "",
        },
        "olcek": None,
        "standartlar": [{"kod": "iso-27001", "surum": "2022", "durum": "planlandi"}],
        "kapsam": {
            "metin": "KuzeyBulut bulut yazılım geliştirme ve işletim hizmetleri.",
            "onay_tarihi": "2026-12-05",
        },
        "kurumsal_kimlik": {
            "logo": None,
            "logo_yok_onayi": True,
            "sablon": None,
            "sablon_modu": "karma",
        },
        "roller": [
            {"unvan": "Genel Müdür", "sorumluluk": "Liderlik"},
            {"unvan": "Bilgi Güvenliği Yöneticisi", "sorumluluk": "BGYS"},
        ],
        "sistemler": [{"ad": "AWS Frankfurt", "tur": "bulut"}],
        "dokumanlar": [],
        "onaylar": {"plan": "2026-12-05"},
        "osint": {"durum": "tamam", "rapor": None},
    }
    p.update(ozel)
    return p


# ----------------------------------------------------------- sabit korumasi
def test_olculemez_ve_sabitler_modul_duzeyinde():
    assert isinstance(tt.OLCULEMEZ, list) and "düzenli olarak" in tt.OLCULEMEZ
    assert belge_dogrula.OLCULEMEZ is tt.OLCULEMEZ
    for ad in ("KOD_RE", "K1_HATALI", "KLISELER", "KISALTMALAR", "ETIKETLER"):
        assert hasattr(tt, ad)


# --------------------------------------------------- Bloker 1: Unvan varyanti
def test_bloker_01_unvan_varyanti_yakalar(tmp_path: Path):
    _docx_yaz(tmp_path / "YS-BG-PL-01 Politika.docx", ["KuzeyBulut Ltd. bilgi varlıklarını korur."])
    sonuc = tt.tara(str(tmp_path), {
        "unvan": "KuzeyBulut Yazılım Teknolojileri A.Ş.",
        "unvan_varyantlari": ["KuzeyBulut Ltd."],
    })
    assert "1 Unvan varyanti" in sonuc["bloker"]
    assert any("KuzeyBulut Ltd." in s for s in sonuc["bloker"]["1 Unvan varyanti"])


def test_bloker_01_dogru_unvan_bloker_degil(tmp_path: Path):
    _docx_yaz(tmp_path / "YS-BG-PL-01 Politika.docx",
              ["KuzeyBulut Yazılım Teknolojileri A.Ş. bilgi varlıklarını korur."])
    sonuc = tt.tara(str(tmp_path), {
        "unvan": "KuzeyBulut Yazılım Teknolojileri A.Ş.",
        "unvan_varyantlari": ["KuzeyBulut Ltd."],
    })
    assert "1 Unvan varyanti" not in sonuc["bloker"]


# ------------------------------------------------ Bloker 4: Olculemez ifade
def test_bloker_04_olculemez_ifade_yakalar(tmp_path: Path):
    _docx_yaz(tmp_path / "YS-BG-PR-01 Prosedur.docx",
              ["Yedekler düzenli olarak test edilir ve PERİYODİK OLARAK doğrulanır."])
    sonuc = tt.tara(str(tmp_path), {})
    assert "4 Olculemez ifade" in sonuc["bloker"]
    assert len(sonuc["bloker"]["4 Olculemez ifade"]) == 2


def test_bloker_04_sayisal_siklik_bloker_degil(tmp_path: Path):
    _docx_yaz(tmp_path / "YS-BG-PR-01 Prosedur.docx",
              ["Yedekler ayda bir kez test edilir ve en geç 24 saat içinde doğrulanır."])
    sonuc = tt.tara(str(tmp_path), {})
    assert "4 Olculemez ifade" not in sonuc["bloker"]


# -------------------------------------------- Bloker 5: Hatali buyuk harf (K1)
def test_bloker_05_hatali_buyuk_harf_yakalar(tmp_path: Path):
    _docx_yaz(tmp_path / "YS-BG-PL-01 Politika.docx", ["BILGI GÜVENLIĞI POLITIKASI"])
    sonuc = tt.tara(str(tmp_path), {})
    assert "5 Hatali buyuk harf (K1)" in sonuc["bloker"]


def test_bloker_05_dogru_turkce_buyuk_harf_bloker_degil(tmp_path: Path):
    _docx_yaz(tmp_path / "YS-BG-PL-01 Politika.docx", ["BİLGİ GÜVENLİĞİ POLİTİKASI"])
    sonuc = tt.tara(str(tmp_path), {})
    assert "5 Hatali buyuk harf (K1)" not in sonuc["bloker"]


# ----------------------------------------- Bloker 6: Kirik dokuman kodu atfi
def test_bloker_06_kirik_dokuman_kodu_yakalar(tmp_path: Path):
    _docx_yaz(tmp_path / "YS-BG-PL-01 Politika.docx", ["Detaylar YS-BG-PR-99 belgesindedir."])
    sonuc = tt.tara(str(tmp_path), {})
    assert "6 Kirik dokuman kodu atfi" in sonuc["bloker"]
    assert any("YS-BG-PR-99" in s for s in sonuc["bloker"]["6 Kirik dokuman kodu atfi"])


def test_bloker_06_mevcut_kod_atfi_bloker_degil(tmp_path: Path):
    _docx_yaz(tmp_path / "YS-BG-PL-01 Politika.docx", ["Detaylar YS-BG-PR-01 belgesindedir."])
    _docx_yaz(tmp_path / "YS-BG-PR-01 Prosedur.docx", ["Bu prosedür YS-BG-PL-01 ile uyumludur."])
    sonuc = tt.tara(str(tmp_path), {})
    assert "6 Kirik dokuman kodu atfi" not in sonuc["bloker"]


# ------------------------------------------ Bloker 7: Yol gosterici kodlu (K2)
def test_bloker_07_yol_gosterici_kodlu_yakalar(tmp_path: Path):
    _docx_yaz(tmp_path / "07_Denetim_Hazirlik" / "BGYS-RP-01 Hazirlik.docx", ["Denetim notları."])
    sonuc = tt.tara(str(tmp_path), {})
    assert "7 Yol gosterici kodlu (K2)" in sonuc["bloker"]


def test_bloker_07_kodsuz_yol_gosterici_bloker_degil(tmp_path: Path):
    _docx_yaz(tmp_path / "07_Denetim_Hazirlik" / "Denetim Hazirlik Rehberi.docx",
              ["YOL GÖSTERİCİ belge notları."])
    sonuc = tt.tara(str(tmp_path), {})
    assert "7 Yol gosterici kodlu (K2)" not in sonuc["bloker"]
    assert sonuc["yol_gosterici"] == 1


# ---------------------------------------- Bloker 11: Eski surum / mulga atif
def test_bloker_11_eski_surum_atiflari_yakalar(tmp_path: Path):
    _docx_yaz(tmp_path / "YS-BG-PR-01 Prosedur.docx", [
        "ISO/IEC 27001:2013 kapsamındaki A.12.4 ve A.18.1 kontrolleri.",
        "OHSAS 18001 ve ISO 9001:2008 ile ISO/IEC 27701:2019 atıfları.",
    ])
    sonuc = tt.tara(str(tmp_path), {})
    bulgular = sonuc["bloker"].get("11 Eski surum/mulga atif", [])
    metin = "\n".join(bulgular)
    for beklenen in ("27001:2013", "A.12.4", "A.18.1", "OHSAS 18001", "9001:2008", "27701:2019"):
        assert beklenen in metin


def test_bloker_11_guncel_surumler_bloker_degil(tmp_path: Path):
    _docx_yaz(tmp_path / "YS-BG-PR-01 Prosedur.docx", [
        "ISO/IEC 27001:2022 Ek A.5.15 ve A.8.24 kontrolleri uygulanır.",
        "ISO 45001:2018, ISO 9001:2015 ve ISO/IEC 27701:2025 A.1.2.6 ile uyumludur.",
    ])
    sonuc = tt.tara(str(tmp_path), {})
    assert "11 Eski surum/mulga atif" not in sonuc["bloker"]


def test_bloker_11_27701_2019_profilde_seciliyse_bloker_degil(tmp_path: Path):
    _docx_yaz(tmp_path / "YS-KV-PL-01 Politika.docx",
              ["Bu politika ISO/IEC 27701:2019 eklentisi gereğince hazırlanmıştır."])
    profil = _temel_profil(
        standartlar=[{"kod": "iso-27701", "surum": "2019", "durum": "planlandi"}],
        kapsam={"metin": "", "onay_tarihi": None},
    )
    sozluk = tt.profilden_sozluk(profil)
    sonuc = tt.tara(str(tmp_path), sozluk)
    assert "11 Eski surum/mulga atif" not in sonuc["bloker"]


# -------------------------------------- Bloker 12: Etiketsiz gecmis kayit
def test_bloker_12_etiketsiz_gecmis_kayit_yakalar(tmp_path: Path):
    _xlsx_yaz(tmp_path / "YS-BG-FR-12 Kayitlar.xlsx", {
        "DÖF Takip": [
            ["DÖF No", "Tespit Tarihi", "Açıklama"],
            ["DÖF-01", datetime.date(2025, 10, 15), "Parola politikası ihlali"],
        ],
        "Tetkik Programı": [
            ["Tetkik No", "Gerçekleşen Tarih", "Sonuç"],
            ["T-01", "2026-01-20", "Tamamlandı"],
        ],
        "Olaylar": [
            ["Olay No", "Tarih", "Özet"],
            ["O-01", "12.03.2026", "Yetkisiz giriş denemesi"],
        ],
        "Eğitim Katılım": [
            ["No", "Tarih", "Konu"],
            ["E-01", datetime.datetime(2026, 2, 1, 9, 30), "Farkındalık"],
        ],
        "YGG Kararları": [
            ["No", "Tarih", "Karar"],
            ["Y-01", "2025-12-01", "Bütçe onaylandı"],
        ],
        "Tatbikatlar": [
            ["No", "Tarih", "Senaryo"],
            ["TT-01", "01.05.2026", "Yangın tahliye"],
        ],
    })
    sonuc = tt.tara(str(tmp_path), {"yayin_tarihi": "2026-12-05"})
    bulgular = sonuc["bloker"].get("12 Etiketsiz gecmis kayit", [])
    assert len(bulgular) == 6


def test_ornek_etiketli_gecmis_kayit_bloker_degil(tmp_path: Path):
    _xlsx_yaz(tmp_path / "YS-BG-FR-12 DOF.xlsx", {
        "DÖF Takip": [
            ["DÖF No", "Tespit Tarihi", "Açıklama"],
            ["ÖRNEK — DÖF-01", datetime.date(2025, 1, 10), "Örnek uygunsuzluk kaydı"],
            ["DÖF-02", "2025-02-15", "[ÖRNEK] şablon satırı"],
            ["DÖF-03", "2026-12-05", "Yayın günü açılan kayıt"],
            ["DÖF-04", "2027-01-15", "Gelecek planlı tarih"],
        ],
        "Risk Envanteri": [
            ["Risk No", "Değerlendirme Tarihi", "Tanım"],
            ["R-01", "2024-06-01", "Diğer sayfa geçmiş tarih — DÖF/Tetkik değil"],
        ],
    })
    sonuc = tt.tara(str(tmp_path), {"yayin_tarihi": "2026-12-05"})
    assert "12 Etiketsiz gecmis kayit" not in sonuc["bloker"]


def test_bloker_12_yayin_tarihi_yoksa_bugunu_baz_alir(tmp_path: Path):
    dun = datetime.date.today() - datetime.timedelta(days=1)
    yarin = datetime.date.today() + datetime.timedelta(days=1)
    _xlsx_yaz(tmp_path / "YS-BG-FR-12 DOF.xlsx", {
        "DÖF Takip": [
            ["DÖF No", "Tarih"],
            ["DÖF-01", dun.isoformat()],
            ["DÖF-02", yarin.isoformat()],
        ],
    })
    sonuc = tt.tara(str(tmp_path), {})
    bulgular = sonuc["bloker"].get("12 Etiketsiz gecmis kayit", [])
    assert len(bulgular) == 1
    assert dun.isoformat() in bulgular[0]


# ----------------------------------------- Bloker 13: Excel formul hatasi
def test_bloker_13_excel_formul_hatasi_yakalar(tmp_path: Path):
    _xlsx_yaz(tmp_path / "YS-BG-FR-03 Risk.xlsx", {
        "Risk Envanteri": [
            ["Risk No", "Skor", "Özet"],
            ["R-01", "=SUM(#REF!)", "=COUNTIF('Olmayan Sayfa'!A:A, \"Açık\")"],
            ["R-02", "=YokSayfa!B2*2", 10],
        ],
    })
    sonuc = tt.tara(str(tmp_path), {})
    bulgular = sonuc["bloker"].get("13 Excel formul hatasi", [])
    assert len(bulgular) == 3
    metin = "\n".join(bulgular)
    assert "#REF!" in metin
    assert "Olmayan Sayfa" in metin
    assert "YokSayfa" in metin


def test_bloker_13_gecerli_formul_ve_metin_unlemi_bloker_degil(tmp_path: Path):
    _xlsx_yaz(tmp_path / "YS-BG-FR-03 Risk.xlsx", {
        "Risk Envanteri": [
            ["Risk No", "Olasılık", "Etki", "Skor", "Uyarı"],
            ["R-01", 3, 4, "=B2*C2", '=IF(D2>=15,"KRİTİK!","")'],
        ],
        "Kriterler": [
            ["Ağırlık"],
            [20],
        ],
        "Özet": [
            ["Seviye", "Adet", "Çarpım"],
            ["Yüksek", "=COUNTIF('Risk Envanteri'!E:E,A2)", "=B2*Kriterler!$A$2"],
        ],
    })
    sonuc = tt.tara(str(tmp_path), {})
    assert "13 Excel formul hatasi" not in sonuc["bloker"]


# ---------------------------------------------- Bloker 14: Teyitsiz OSINT
def test_bloker_14_teyitsiz_osint_yakalar(tmp_path: Path):
    _docx_yaz(tmp_path / "YS-BG-EK-01 El Kitabi.docx",
              ["Kuruluş Ankara ofisi 2020'de açılmıştır [TEYİT GEREKLİ: web sitesinden]."])
    sonuc = tt.tara(str(tmp_path), {})
    assert "14 Teyitsiz OSINT" in sonuc["bloker"]


def test_bloker_14_diger_etiketler_osint_bloker_degil(tmp_path: Path):
    _docx_yaz(tmp_path / "YS-BG-EK-01 El Kitabi.docx",
              ["Yıllık bütçe [DOLDURULACAK] olup RG künyesi [TEYİT: RG tarih/sayı] biçimindedir."])
    sonuc = tt.tara(str(tmp_path), {})
    assert "14 Teyitsiz OSINT" not in sonuc["bloker"]
    assert "YS-BG-EK-01 El Kitabi.docx" in sonuc["bosluk"]


# ----------------------------------------- Bloker 15: Kisisel veri kalibi
def test_bloker_15_kisisel_veri_kalibi_yakalar(tmp_path: Path):
    _docx_yaz(tmp_path / "YS-BG-FR-01 Kayit.docx", [
        "TCKN: 10000000146",
        "IBAN: TR33 0006 1005 1978 6457 8413 26",
        "Telefon: 0532 123 45 67",
    ])
    sonuc = tt.tara(str(tmp_path), {})
    bulgular = sonuc["bloker"].get("15 Kisisel veri kalibi", [])
    metin = "\n".join(bulgular)
    assert "TCKN" in metin
    assert "IBAN" in metin
    assert "GSM" in metin


def test_tckn_gecersiz_hane_bloker_degil(tmp_path: Path):
    assert tt.tckn_gecerli_mi("10000000146") is True
    assert tt.tckn_gecerli_mi("12345678950") is True
    assert tt.tckn_gecerli_mi("12345678901") is False
    assert tt.tckn_gecerli_mi("10000000147") is False
    assert tt.tckn_gecerli_mi("01234567890") is False

    _docx_yaz(tmp_path / "YS-BG-FR-01 Kayit.docx", [
        "Geçersiz 11 hane: 12345678901 ve 10000000147 ve 01234567890.",
        "Vergi no (10 hane): 1234567890. Sabit telefon: 0212 345 67 89.",
        "Eksik IBAN kodu: TR33 0006 1005.",
    ])
    sonuc = tt.tara(str(tmp_path), {})
    assert "15 Kisisel veri kalibi" not in sonuc["bloker"]


# ---------------------------------------- Bloker 16: Kapsam metni sapmasi
def test_bloker_16_kapsam_metni_sapmasi_yakalar(tmp_path: Path):
    kapsam = "KuzeyBulut bulut yazılım geliştirme ve işletim hizmetleri."
    _docx_yaz(tmp_path / "YS-BG-EK-01 El Kitabi.docx",
              ["Kapsam: KuzeyBulut yalnızca yazılım geliştirme hizmetleri."])
    _xlsx_yaz(tmp_path / "YS-LS-03 Uygulanabilirlik Beyanı.xlsx", {
        "Bilgi": [["Kapsam", "Eksik kapsam metni"]],
        "SoA": [["Kontrol No", "Başlık"], ["A.5.1", "Politikalar"]],
    })
    sonuc = tt.tara(str(tmp_path), {"kapsam_metni": kapsam})
    bulgular = sonuc["bloker"].get("16 Kapsam metni sapmasi", [])
    assert len(bulgular) == 2


def test_bloker_16_birebir_kapsam_ve_bosluk_normalize_bloker_degil(tmp_path: Path):
    kapsam = "KuzeyBulut bulut yazılım geliştirme ve işletim hizmetleri."
    _docx_yaz(tmp_path / "YS-BG-EK-01 El Kitabi.docx", [
        "Kapsam: KuzeyBulut   bulut yazılım\ngeliştirme   ve işletim hizmetleri.",
    ])
    _xlsx_yaz(tmp_path / "YS-LS-03 SoA.xlsx", {
        "Bilgi": [["Kapsam", "KuzeyBulut bulut yazılım\n  geliştirme ve işletim hizmetleri."]],
    })
    # EK veya SoA disindaki dokuman kapsam metni icermese de bloker olmaz
    _docx_yaz(tmp_path / "YS-BG-PR-01 Dokuman Kontrol.docx",
              ["Bu prosedür doküman kontrol kurallarını belirler."])
    sonuc = tt.tara(str(tmp_path), {"kapsam_metni": kapsam})
    assert "16 Kapsam metni sapmasi" not in sonuc["bloker"]


# --------------------------------------------- Uyari 17: Jenerik bolum
def test_jenerik_bolum_uyarisi(tmp_path: Path):
    k = Kimlik(
        kurulus="KuzeyBulut Yazılım Teknolojileri A.Ş.",
        ad="Bilgi Güvenliği Politikası",
        kod="YS-BG-PL-01",
        sistem="BGYS",
        standart="ISO/IEC 27001:2022",
        tarih="2026-12-05",
        hazirlayan="Bilgi Güvenliği Yöneticisi",
        kontrol_eden="Teknoloji Direktörü",
        onaylayan="Genel Müdür",
    )
    d = standart_belge(
        k,
        [
            ("h1", "1. Amaç"),
            ("p", "Bu politika genel bilgi güvenliği esaslarını ortaya koyar."),
            ("h1", "2. Lokasyon ve Altyapı"),
            ("p", "İSTANBUL ATAŞEHİR OFİS ve IĞDIR YEDEKLEME MERKEZİ kapsam altındadır."),
            ("h1", "3. Sorumluluklar"),
            ("tablo", (["Rol", "Görev"], [["Genel Müdür", "Kaynak sağlar"]])),
            ("h1", "4. Kapanış"),
            ("p", "Yönetim sistemi yılda bir kez gözden geçirilir."),
        ],
    )
    d.kaydet(str(tmp_path / k.dosya_adi()))

    sozluk = {
        "terimler": [
            "İstanbul Ataşehir Ofis",
            "Iğdır Yedekleme Merkezi",
            "Genel Müdür",
            "AWS Frankfurt",
        ]
    }
    sonuc = tt.tara(str(tmp_path), sozluk)
    assert sonuc["bloker"] == {}
    jenerik = sonuc["uyari"].get("17 Jenerik bolum", [])
    # 1. Amac ve 4. Kapanis jenerik (onay blogu 4. Kapanis'a tasmamali); 2 ve 3 terim iceriyor
    assert len(jenerik) == 2
    assert any("1. Amaç" in s for s in jenerik)
    assert any("4. Kapanış" in s for s in jenerik)
    assert not any("2. Lokasyon ve Altyapı" in s for s in jenerik)
    assert not any("3. Sorumluluklar" in s for s in jenerik)

    # Terim listesi bossa kontrol atlanir
    sonuc_bos = tt.tara(str(tmp_path), {"terimler": []})
    assert "17 Jenerik bolum" not in sonuc_bos["uyari"]


def test_uyari_kategorileri_ve_bosluk_bloker_degil(tmp_path: Path):
    _docx_yaz(tmp_path / "YS-BG-PL-01 Politika.docx", [
        "Yayın tarihi: 2026-11-01. Bilgi İşlem Şefi süreci titizlikle yürütür.",
        "SIEM izleme kapsamı [DOLDURULACAK] ve [ÖRNEK] satırları içerir.",
    ])
    sonuc = tt.tara(str(tmp_path), {
        "roller": {"Bilgi İşlem Şefi": "Bilgi Güvenliği Yöneticisi"},
        "yayin_tarihi": "2026-12-05",
    })
    assert sonuc["bloker"] == {}
    assert "2 Sozluk disi rol" in sonuc["uyari"]
    assert "3 Yasakli klishe" in sonuc["uyari"]
    assert "9 Yayin tarihi farkli" in sonuc["uyari"]
    assert "10 Kalan Ingilizce kisaltma (K3)" in sonuc["uyari"]
    assert sonuc["bosluk"]["YS-BG-PL-01 Politika.docx"]["DOLDURULACAK"] == 1
    assert sonuc["bosluk"]["YS-BG-PL-01 Politika.docx"]["ÖRNEK"] == 1


# ----------------------------------------- CLI: cikis kodlari ve --profil
def test_cikis_kodu_2(tmp_path: Path):
    set_dir = tmp_path / "set"
    _docx_yaz(set_dir / "YS-BG-PL-01 Politika.docx",
              ["Kontroller düzenli olarak gözden geçirilir."])
    json_yol = tmp_path / "rapor" / "sonuc.json"
    md_yol = tmp_path / "rapor" / "sonuc.md"

    r = _cli(str(set_dir), "--json", str(json_yol), "--md", str(md_yol))
    assert r.returncode == 2
    assert json_yol.is_file()
    assert md_yol.is_file()
    veri = json.loads(json_yol.read_text(encoding="utf-8"))
    assert set(veri.keys()) == {
        "dosya_sayisi", "kodlu", "yol_gosterici", "bloker", "uyari", "bosluk"
    }
    assert "4 Olculemez ifade" in veri["bloker"]


def test_sadece_uyari_cikis_0(tmp_path: Path):
    set_dir = tmp_path / "set"
    _docx_yaz(
        set_dir / "YS-BG-PL-01 Politika.docx",
        bolumler=[
            ("1. Amaç", [
                "Bu politika titizlikle uygulanır ve SIEM kayıtları [DOLDURULACAK] gün saklanır.",
            ]),
        ],
    )
    json_yol = tmp_path / "sonuc.json"
    sozluk_yol = tmp_path / "sozluk.json"
    sozluk_yol.write_text(
        json.dumps({"terimler": ["KuzeyBulut"], "yayin_tarihi": "2026-12-05"}, ensure_ascii=False),
        encoding="utf-8",
    )

    r = _cli(str(set_dir), "--sozluk", str(sozluk_yol), "--json", str(json_yol))
    assert r.returncode == 0
    veri = json.loads(json_yol.read_text(encoding="utf-8"))
    assert veri["bloker"] == {}
    assert "3 Yasakli klishe" in veri["uyari"]
    assert "10 Kalan Ingilizce kisaltma (K3)" in veri["uyari"]
    assert "17 Jenerik bolum" in veri["uyari"]
    assert "YS-BG-PL-01 Politika.docx" in veri["bosluk"]


def test_profilden_sozluk(tmp_path: Path):
    set_dir = tmp_path / "İstanbul_Şirket_Seti"
    profil_yol = tmp_path / "proje_profili.json"
    profil = _temel_profil()
    hafiza.profil_yaz(profil_yol, profil)

    # EK dokumaninda kapsam metni sapmis + jenerik bolum + varyant (ek --sozluk ile)
    _docx_yaz(
        set_dir / "YS-BG-EK-01 El Kitabi.docx",
        bolumler=[
            ("1. Kapsam", ["Eksik kapsam anlatımı — KuzeyBulut Ltd. tarafından işletilir."]),
        ],
    )
    sozluk_yol = tmp_path / "ek_sozluk.json"
    sozluk_yol.write_text(
        json.dumps({"unvan_varyantlari": ["KuzeyBulut Ltd."]}, ensure_ascii=False),
        encoding="utf-8",
    )
    json_yol = tmp_path / "sonuc.json"

    r = _cli(
        str(set_dir),
        "--profil", str(profil_yol),
        "--sozluk", str(sozluk_yol),
        "--json", str(json_yol),
    )
    assert r.returncode == 2
    veri = json.loads(json_yol.read_text(encoding="utf-8"))
    # --profil'den gelen kapsam_metni sapmayi yakalar
    assert "16 Kapsam metni sapmasi" in veri["bloker"]
    # --sozluk'ten gelen unvan_varyantlari birlesir ve yakalar
    assert "1 Unvan varyanti" in veri["bloker"]
    # --sozluk'te olmayan profil terimleri korunur ("KuzeyBulut" gectigi icin jenerik degil)
    assert "17 Jenerik bolum" not in veri["uyari"]

    # --sozluk alani --profil alanini ezer
    sozluk_ez = tmp_path / "ez_sozluk.json"
    sozluk_ez.write_text(
        json.dumps({"kapsam_metni": "Eksik kapsam anlatımı"}, ensure_ascii=False),
        encoding="utf-8",
    )
    json_ez = tmp_path / "sonuc_ez.json"
    r2 = _cli(
        str(set_dir),
        "--profil", str(profil_yol),
        "--sozluk", str(sozluk_ez),
        "--json", str(json_ez),
    )
    assert r2.returncode == 0
    veri2 = json.loads(json_ez.read_text(encoding="utf-8"))
    assert "16 Kapsam metni sapmasi" not in veri2["bloker"]


def test_cli_kullanim_hatasi_cikis_1_traceback_yok(tmp_path: Path):
    r_yok = _cli(str(tmp_path / "olmayan_klasor"))
    assert r_yok.returncode == 1
    assert "HATA:" in r_yok.stderr
    assert "Traceback" not in r_yok.stderr

    bozuk = tmp_path / "bozuk.json"
    bozuk.write_text("{gecersiz", encoding="utf-8")
    set_dir = tmp_path / "set"
    set_dir.mkdir()
    r_json = _cli(str(set_dir), "--profil", str(bozuk))
    assert r_json.returncode == 1
    assert "HATA:" in r_json.stderr
    assert "Traceback" not in r_json.stderr



# ===================================================== Duzeltme turu 1 testleri
# ----------------------------- Bloker 11: ISO 42001 Ek A'daki A.10.x mesrudur
def test_bloker_11_42001_profilinde_a10_bloker_degil(tmp_path: Path):
    _docx_yaz(tmp_path / "YS-YZ-PL-01 Politika.docx", [
        "Kontroller A.10.2, A.10.3 ve A.10.4 ile eşlenir.",
    ])
    sozluk = tt.profilden_sozluk(_temel_profil(
        standartlar=[{"kod": "iso-42001", "surum": "2023", "durum": "planlandi"}],
    ))
    sonuc = tt.tara(str(tmp_path), sozluk)
    assert "11 Eski surum/mulga atif" not in sonuc["bloker"]


def test_bloker_11_42001_profilinde_a11_a18_hala_bloker(tmp_path: Path):
    _docx_yaz(tmp_path / "YS-YZ-PL-01 Politika.docx", [
        "Eski numaralandırma A.11.1 ve A.18.2 ile birlikte A.10.2 kullanılır.",
    ])
    sozluk = {"standartlar": [{"kod": "iso-42001", "surum": "2023"}]}
    sonuc = tt.tara(str(tmp_path), sozluk)
    metin = "\n".join(sonuc["bloker"].get("11 Eski surum/mulga atif", []))
    assert "A.11.1" in metin and "A.18.2" in metin
    assert "A.10.2" not in metin


def test_bloker_11_profilsiz_veya_baska_standartta_a10_bloker(tmp_path: Path):
    _docx_yaz(tmp_path / "YS-BG-PL-01 Politika.docx", ["Eski ek: A.10.1 kontrolü."])
    # Profil yok -> mevcut davranis
    sonuc = tt.tara(str(tmp_path), {})
    assert any("A.10.1" in s for s in sonuc["bloker"].get("11 Eski surum/mulga atif", []))
    # Profilde 42001 yok (yalniz 27001) -> bloker
    sozluk = tt.profilden_sozluk(_temel_profil())
    sonuc2 = tt.tara(str(tmp_path), sozluk)
    assert any("A.10.1" in s for s in sonuc2["bloker"].get("11 Eski surum/mulga atif", []))


# ----------------------------------------------- Sozluk alanlari tip koruması
def test_sozluk_tip_korumasi_traceback_yok(tmp_path: Path):
    _docx_yaz(tmp_path / "YS-BG-PL-01 Politika.docx", [
        "KuzeyBulut Ltd. metni. Genel Müdür onaylar.",
    ])
    bozuk_sozlukler = [
        {"unvan_varyantlari": None},
        {"unvan_varyantlari": [123, None, ""]},
        {"unvan_varyantlari": "KuzeyBulut Ltd."},  # str: karakter karakter dolasilmamali
        {"unvan_varyantlari": {"a": "b"}},
        {"unvan": 42, "unvan_varyantlari": ["KuzeyBulut Ltd."]},
        {"roller": ["Genel Müdür"]},
        {"roller": {1: "x", None: "y", "": "z"}},
        {"terimler": "Genel Müdür"},
        {"terimler": [1, None, {"a": 1}]},
        {"kapsam_metni": 123},
        {"yayin_tarihi": 20261205},
        {"standartlar": "iso-42001"},
        {"standartlar": [1, None]},
    ]
    for sozluk in bozuk_sozlukler:
        sonuc = tt.tara(str(tmp_path), sozluk)  # istisna firlatmamali
        assert set(sonuc.keys()) == {
            "dosya_sayisi", "kodlu", "yol_gosterici", "bloker", "uyari", "bosluk"
        }

    # str unvan_varyantlari yok sayilir: tek tek harfler bloker uretmez
    sonuc_str = tt.tara(str(tmp_path), {"unvan_varyantlari": "KuzeyBulut Ltd."})
    assert "1 Unvan varyanti" not in sonuc_str["bloker"]
    # gecerli ogeler yine de calisir (unvan str degilse '?' ile)
    sonuc_ok = tt.tara(str(tmp_path), {"unvan": 42, "unvan_varyantlari": ["KuzeyBulut Ltd."]})
    assert any("KuzeyBulut Ltd." in s for s in sonuc_ok["bloker"]["1 Unvan varyanti"])


def test_sozluk_tip_korumasi_cli_traceback_yok(tmp_path: Path):
    set_dir = tmp_path / "set"
    _docx_yaz(set_dir / "YS-BG-PL-01 Politika.docx", ["Sade bir metin."])
    sozluk_yol = tmp_path / "sozluk.json"
    sozluk_yol.write_text(
        json.dumps({"unvan_varyantlari": None, "terimler": 5, "roller": []}), encoding="utf-8"
    )
    r = _cli(str(set_dir), "--sozluk", str(sozluk_yol))
    assert r.returncode == 0
    assert "Traceback" not in r.stderr


# -------------------------------------- dosyalari_oku: arac klasorleri atlanir
def test_dosyalari_oku_arac_klasorlerini_atlar(tmp_path: Path):
    set_dir = tmp_path / "set"
    kotu = ["Yedekler düzenli olarak test edilir."]
    for klasor in (".git", ".claude", ".agents", "__pycache__", "_to_delete", "eski_to_delete_arsiv"):
        _docx_yaz(set_dir / klasor / "YS-BG-PR-77 Gizli.docx", kotu)
    _docx_yaz(set_dir / "alt" / "YS-BG-PR-01 Prosedur.docx", kotu)

    metinler = tt.dosyalari_oku(str(set_dir))
    adlar = sorted(p.replace("\\", "/") for p in metinler)
    assert adlar == ["alt/YS-BG-PR-01 Prosedur.docx"]

    sonuc = tt.tara(str(set_dir), {})
    assert sonuc["dosya_sayisi"] == 1
    assert len(sonuc["bloker"]["4 Olculemez ifade"]) == 1


def test_dosyalari_oku_ust_dizin_to_delete_icerse_de_tarar(tmp_path: Path):
    set_dir = tmp_path / "proje_to_delete_yedek" / "set"
    _docx_yaz(set_dir / "YS-BG-PR-01 Prosedur.docx", ["Yedekler düzenli olarak test edilir."])
    sonuc = tt.tara(str(set_dir), {})
    assert sonuc["dosya_sayisi"] == 1
    assert "4 Olculemez ifade" in sonuc["bloker"]


# ---------------------------------------------- Bloker 13: ArrayFormula (.text)
def test_bloker_13_array_formula_var_olmayan_sayfa_yakalar(tmp_path: Path):
    from openpyxl.worksheet.formula import ArrayFormula

    yol = tmp_path / "YS-BG-FR-01 Kayit.xlsx"
    wb = Workbook()
    ws = wb.active
    ws.title = "Kayit"
    ws["A1"] = 1
    ws["B1"] = ArrayFormula("B1", "=SUM('Yok Sayfa'!A1:A3)")
    wb.save(str(yol))
    wb.close()

    sonuc = tt.tara(str(tmp_path), {})
    bulgular = sonuc["bloker"].get("13 Excel formul hatasi", [])
    assert any("Yok Sayfa" in s and "B1" in s for s in bulgular)


def test_bloker_13_array_formula_gecerli_sayfa_bloker_degil(tmp_path: Path):
    from openpyxl.worksheet.formula import ArrayFormula

    yol = tmp_path / "YS-BG-FR-01 Kayit.xlsx"
    wb = Workbook()
    ws = wb.active
    ws.title = "Kayit"
    ws["A1"] = 1
    ws2 = wb.create_sheet("Ozet")
    ws2["A1"] = ArrayFormula("A1", "=SUM(Kayit!A1:A3)")
    wb.save(str(yol))
    wb.close()

    sonuc = tt.tara(str(tmp_path), {})
    assert "13 Excel formul hatasi" not in sonuc["bloker"]


# ----------------------------------------- Bloker 18: okunamayan bozuk dosya
def test_bloker_18_okunamayan_bozuk_dosyalar_fail_closed(tmp_path: Path, monkeypatch):
    import zipfile
    import kapi

    set_dir = tmp_path / "set"
    set_dir.mkdir()
    _docx_yaz(set_dir / "YS-BG-PL-01 Politika.docx", ["Geçerli politika metni."])
    (set_dir / "YS-BG-PR-01 BozukZip.docx").write_bytes(b"zip degil bu dosya")
    (set_dir / "YS-BG-FR-01 BozukExcel.xlsx").write_bytes(b"bozuk xlsx icerigi")

    # Gecerli zip ama kesik/bozuk XML iceren docx de yakalanmali
    bozuk_xml_docx = set_dir / "YS-BG-PR-02 BozukXml.docx"
    with zipfile.ZipFile(bozuk_xml_docx, "w") as z:
        z.writestr("word/document.xml", "<w:document><w:body><w:p>kesik")

    sonuc = tt.tara(str(set_dir), {})
    okunamayan = sonuc["bloker"].get("18 Okunamayan dosya", [])
    assert any("YS-BG-PR-01 BozukZip.docx" in s for s in okunamayan)
    assert any("YS-BG-FR-01 BozukExcel.xlsx" in s for s in okunamayan)
    assert any("YS-BG-PR-02 BozukXml.docx" in s for s in okunamayan)

    r = _cli(str(set_dir))
    assert r.returncode == 2
    assert "18 Okunamayan dosya" in r.stdout

    # K4 kapisi da bozuk dosya varken gecmemeli
    proje_dir = tmp_path / "proje"
    profil_yol = Path(hafiza.profil_olustur(str(proje_dir), "KuzeyBulut A.Ş.", ["iso-27001"]))
    profil = hafiza.profil_oku(profil_yol)
    denetim_sonuc = set_dir / "_denetim" / "DENETIM_SONUCU.json"
    denetim_sonuc.parent.mkdir(parents=True, exist_ok=True)
    denetim_sonuc.write_text(
        json.dumps(
            {
                "karar": "GECTI",
                "denetci": "alt-ajan",
                "tarih": "2026-12-05",
                "sert_ret": [],
                "asama1": [{"madde": "Madde 5.2", "sonuc": "E", "not": "Var"}],
                "asama2": [{"madde": "Firma özgüllüğü", "sonuc": "E", "not": "Uygun"}],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    ret_k4 = kapi.kapi_k4(set_dir, profil)
    assert any("18 Okunamayan dosya" in s for s in ret_k4)

    # docx_bolumler hatasi da yutulmamali, Bloker 18 uretmeli
    set_temiz = tmp_path / "set_bolum_hatasi"
    _docx_yaz(set_temiz / "YS-BG-PL-01 Politika.docx", bolumler=[("1. Amaç", ["KuzeyBulut metni."])])
    monkeypatch.setattr(
        tt, "docx_bolumler", lambda _yol: (_ for _ in ()).throw(RuntimeError("xml kirik"))
    )
    sonuc_bolum = tt.tara(str(set_temiz), {"terimler": ["KuzeyBulut"]})
    assert any("bolum taramasi basarisiz" in s for s in sonuc_bolum["bloker"].get("18 Okunamayan dosya", []))


# ------------------------------- W1: 3 haneli ve alt kodlu dokuman kodlari
def test_uc_haneli_ve_alt_kodlu_belge_kodlari_taramada_taninir(tmp_path: Path):
    assert tt.KOD_RE is hafiza.DOKUMAN_KOD_METIN_RE

    set_dir = tmp_path / "set_kodlar"
    _docx_yaz(
        set_dir / "YS-İG-TL-201 CNC Talimati.docx",
        ["İlgili talimat: YS-TL-01-01 ile birlikte uygulanır."],
    )
    _docx_yaz(
        set_dir / "YS-TL-01-01 Giris Talimati.docx",
        ["Makine güvenliği için YS-İG-TL-201 geçerlidir."],
    )
    sonuc = tt.tara(str(set_dir), {})
    assert sonuc["kodlu"] == 2
    assert sonuc["bloker"] == {}

    # Var olmayan 3 haneli / alt kod atfi Bloker 6 uretmeli
    _docx_yaz(
        set_dir / "YS-İG-TL-201 CNC Talimati.docx",
        ["Eksik atıflar: YS-İG-TL-202 ve YS-TL-01-02."],
    )
    sonuc2 = tt.tara(str(set_dir), {})
    kirik = sonuc2["bloker"].get("6 Kirik dokuman kodu atfi", [])
    assert any("YS-İG-TL-202" in s for s in kirik)
    assert any("YS-TL-01-02" in s for s in kirik)


def test_bloker_11_eski_14001_10002_10001_surumleri(tmp_path: Path):
    _docx_yaz(tmp_path / "YS-ÇY-PR-03 Prosedur.docx", [
        "ISO 14001:2004 gereğince çevre boyutları belirlenir.",
        "Şikâyetler ISO 10002:2014 ve ISO 10001:2007 rehberine göre yönetilir.",
    ])
    sonuc = tt.tara(str(tmp_path), {})
    metin = "\n".join(sonuc["bloker"].get("11 Eski surum/mulga atif", []))
    for beklenen in ("14001:2004", "10002:2014", "10001:2007"):
        assert beklenen in metin


def test_bloker_11_guncel_14001_10002_surumleri_bloker_degil(tmp_path: Path):
    _docx_yaz(tmp_path / "YS-MM-PR-03 Prosedur.docx", [
        "TS EN ISO 14001:2015 ve ISO 14001:2026 geçişi dikkate alınır.",
        "ISO 10002:2018 ve ISO 10001:2018 kılavuzları uygulanır.",
    ])
    sonuc = tt.tara(str(tmp_path), {})
    assert "11 Eski surum/mulga atif" not in sonuc["bloker"]


# --------------------------------------------- Uyari 27: Kalip ifade
@pytest.mark.parametrize("cumle,parca", [
    ("Envanter yalnızca bir liste değil, aynı zamanda denetimin girdisidir.", "aynı zamanda"),
    ("Günümüzün hızla değişen dünyasında veri korunmalıdır.", "günümüz"),
    ("Risk değerlendirmesi hayati önem taşır.", "hayati önem"),
    ("Bu form sistemin merkez kaydı ve zincirin başıdır.", "zincirin baş"),
    ("Envanter sistemin omurgasıdır.", "omurga"),
    ("Unutulmamalıdır ki yedekler sınanır.", "unutulmamalıdır"),
    ("Riskin KURULUŞA etkisi ayrı puanlanır.", "KURULUŞA"),
    ("Olay ile talep AYRI kayıt türüdür.", "AYRI"),
    ("Training is not only required but also useful.", "not only"),
    ("Supplier control plays a crucial role in security.", "plays a crucial role"),
])
def test_kalip_ifade_yakalar(cumle, parca):
    bulunan = tt.kalip_ifadeler(cumle)
    assert any(parca.lower() in b.lower() for b in bulunan), bulunan


@pytest.mark.parametrize("cumle", [
    "Form yalnız kişisel veri işleyen birimlerce doldurulur.",
    "Aynı zamanda iki yönetici izinde olamaz.",
    "AYRI KAYIT TÜRLERİ",                                          # tamami buyuk baslik
    "KVKK m.12 uyarınca BGYS kapsamındaki kayıtlar RPO değerine göre geri yüklenir.",
    "Tedarik zinciri riski ve soğuk zincir sıcaklığı izlenir.",
    "Omurga switch yılda bir değiştirilir; omurga ağ bağlantısı yedeklidir.",
    "The form is only used by the privacy team.",
    "HER YENİ ÇALIŞAN İÇİN DOLDURULUR",
])
def test_kalip_ifade_yanlis_alarm_vermez(cumle):
    assert tt.kalip_ifadeler(cumle) == []


def test_kalip_ifade_uyaridir_bloker_degil(tmp_path: Path):
    d = Document()
    d.add_paragraph("Envanter yalnızca bir liste değil, aynı zamanda denetimin girdisidir.")
    d.save(tmp_path / "YS-BG-PR-09 Olay Yönetimi.docx")
    sonuc = tt.tara(str(tmp_path), {})
    assert len(sonuc["uyari"]["27 Kalip ifade"]) == 1
    assert not any("27" in k for k in sonuc["bloker"])


def test_form_metinlerinde_kalip_ifade_yok():
    """Ureteclerdeki aciklama, not ve uyarilar yazim-dili.md kuralina uyar."""
    import ast
    kok = Path(__file__).resolve().parents[1]
    bulgu = []
    durum = re.compile(r'\bNOT\(|"[A-ZÇĞİÖŞÜ ]+"')      # formüldeki Excel işlevi ve "UYGUN DEĞİL" gibi sonuç değeri
    for f in [*kok.glob("skills/iso-*/scripts/kayitlar_*.py"), *(kok / "_ortak/scripts").glob("ys_*.py"),
              kok / "_ortak/scripts/kpi_takip.py", kok / "_ortak/scripts/surec.py"]:
        agac = ast.parse(f.read_text(encoding="utf-8"))
        aciklama = {id(n.value) for n in ast.walk(agac) if isinstance(n, ast.Expr)}      # docstring kullaniciya cikmaz
        for n in ast.walk(agac):
            if id(n) not in aciklama and isinstance(n, ast.Constant) and isinstance(n.value, str) and " " in n.value:
                bulgu += [f"{f.name}:{n.lineno}: {b}" for b in tt.kalip_ifadeler(durum.sub("", n.value))]
    assert bulgu == []


def test_yayin_tarihi_profilden_okunur(tmp_path: Path):
    """Set yayimlandigi gun acilan gercek kayit, ertesi gunku taramada 'gecmis kayit' sayilmaz."""
    profil = {**_temel_profil(), "yayin_tarihi": "2026-12-05"}
    assert hafiza.profil_dogrula(profil) == []
    assert tt.profilden_sozluk(profil)["yayin_tarihi"] == "2026-12-05"
    assert "yayin_tarihi" not in tt.profilden_sozluk(_temel_profil())      # yazilmazsa bugun esas alinir
    assert any("yayin_tarihi" in h for h in hafiza.profil_dogrula({**_temel_profil(), "yayin_tarihi": "05.12.2026"}))


def test_kod_ad_eki_olan_kendi_adi_uyusmazlik_degil():
    adlar = {"YS-KY-PR-10": tt._ad_sade("Altyapı, Bakım ve Proses Ortamı"),
             "YS-KY-LS-08": tt._ad_sade("Altyapı, Bakım ve Proses Ortamı Kaydı")}
    assert tt.kod_ad_uyusmazliklari("YS-KY-LS-08 Altyapı, Bakım ve Proses Ortamı Kaydına işlenir.", adlar) == []
    assert tt.kod_ad_uyusmazliklari("YS-KY-LS-08 Altyapı, Bakım ve Proses Ortamı prosedürü", adlar) == [
        ("YS-KY-LS-08", "YS-KY-PR-10")]
    adlar = {"YS-PR-07": "iç tetkik", "YS-EN-PN-05": "iç tetkik programı"}
    assert tt.kod_ad_uyusmazliklari("YS-EN-PN-05 İç Tetkik Programına göre yapılır.", adlar) == []
    assert tt.kod_ad_uyusmazliklari("YS-EN-PN-05 İç Tetkik Prosedürü uyarınca yapılır.", adlar) == [
        ("YS-EN-PN-05", "YS-PR-07")]
