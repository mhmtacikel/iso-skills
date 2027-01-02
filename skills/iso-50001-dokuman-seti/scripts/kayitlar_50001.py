#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
kayitlar_50001.py — Enerji Yönetim Sistemi'nin tekrar eden Excel kayıtlarını üretir.

Neden var: enerji gözden geçirmesi, gösterge ve referans çizgisi modeli, veri kaydı,
ölçüm cihazları, işletme ölçütleri, yasal şartlar ve TEP hesabı her kurulumda aynı
iskeleti taşır. Bu script iskeleti formülleri ve açılır listeleriyle kurar; kuruluşa
özgü verileri sen doldurursun.

Kullanım:
    python3 kayitlar_50001.py --kurulus "ÖRNEK SANAYİ A.Ş." --cikti "<klasör>" \\
        --tarih 2027-01-02 --hazirlayan "Enerji Yöneticisi" --onaylayan "Genel Müdür" \\
        [--esik 80] [--onek YS-EN] [--kodlar '{}'] [--hangi gozden,gosterge,...] \\
        [--sade] [--profil <proje_profili.json>]

Varsayılan kod öneki "YS-EN". Ortak Annex SL kayıtları (baglam -> YS-LS-01,
egitim -> YS-FR-01, dof -> YS-FR-04, dokuman -> YS-FR-05) varsayılan önekte
"YS-" koduyla, hedef kaydı kpi_takip ile "YS-FR-06" koduyla üretilir.
Örnek satırlar "ÖRNEK —" ile başlar; kuruluş doğrulamadan gerçek kayıt sayılmaz.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys

from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import PatternFill
from openpyxl.utils import get_column_letter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hafiza  # noqa: E402
import kpi_takip  # noqa: E402
import ys_risk  # noqa: E402
from ys_xlsx import ILK_VERI, SARI, YSKayit, dosya_adi, guvenli_uret, kayit_ek  # noqa: E402

STANDART = "TS EN ISO 50001:2018 (+ Amd 1:2024)"
SISTEM = "Enerji Yönetim Sistemi"

# anahtar: (tür, sıra, ad) — references/dokuman-listesi.md ile aynı tutulmalı
KAYITLAR = {
    "gozden":     ("LS", "01", "Enerji Gözden Geçirmesi"),
    "gosterge":   ("LS", "02", "Gösterge ve Referans Çizgisi İzleme"),
    "veri":       ("LS", "03", "Enerji Veri Kaydı"),
    "cihaz":      ("LS", "04", "Ölçüm Cihazları ve Doğrulama Listesi"),
    "isletme":    ("LS", "05", "Önemli Enerji Kullanımları İşletme Ölçütleri"),
    "yasal":      ("LS", "06", "Yasal Şartlar ve Uygunluk Değerlendirmesi"),
    "riskfirsat": ("LS", "07", "Risk ve Fırsat Listesi"),
    "oneri":      ("LS", "08", "Çalışan Önerileri"),
    "satinalma":  ("FR", "02", "Satın Almada Enerji Değerlendirmesi"),
    "veriplani":  ("PN", "01", "Enerji Verisi Toplama Planı"),
    "eylem":      ("PN", "02", "Enerji Eylem Planı"),
    "tetkik":     ("PN", "05", "İç Tetkik Programı"),
    "baglam":     ("LS", "09", "İç-Dış Hususlar ve İlgili Taraflar Listesi"),
    "dof":        ("LS", "10", "Uygunsuzluk ve Düzeltici Faaliyet Takip Listesi"),
    "dokuman":    ("LS", "11", "Doküman Ana Listesi"),
    "egitim":     ("PN", "04", "Yıllık Eğitim Planı ve Eğitim Matrisi"),
    "hedef":      ("FR", "06", kpi_takip.AD),
}

# Ortak Annex SL kayıtları varsayılan önekte ("YS-EN") YS- koduyla üretilir;
# kuruluş özel --onek veya --kodlar verirse onlar uygulanır.
ORTAK_KODLAR = {
    "baglam":  "YS-LS-01",
    "egitim":  "YS-FR-01",
    "dof":     "YS-FR-04",
    "dokuman": "YS-FR-05",
}

# Mikro (sade) kademede başka belgenin bölümü olan kayıtlar.
SADE_DISI = {"oneri", "baglam"}

VARSAYILAN_ONEK = "YS-EN"
VARSAYILAN_ESIK = 80

EVET_HAYIR = ["Evet", "Hayır"]
DURUM = ["Açık", "Devam", "Kapalı", "Gecikti"]
UYGUNLUK = ["Uygun", "Kısmen Uygun", "Uygun Değil"]
AYLAR = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]


def _esik_dogrula(deger) -> int | float:
    try:
        sayi = float(deger)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Geçersiz --esik değeri: {deger}") from exc
    if not math.isfinite(sayi) or not (1 <= sayi <= 100):
        raise ValueError(f"--esik 1 ile 100 arasında olmalıdır (verilen: {deger})")
    return int(sayi) if sayi.is_integer() else sayi


def _kod(bilgi, anahtar):
    if anahtar == "hedef":     # bütün standartların hedefleri tek dosyadadır
        return kpi_takip.KOD
    ozel = bilgi.get("kodlar", {})
    if anahtar in ozel:
        return ozel[anahtar]
    onek = bilgi.get("onek", VARSAYILAN_ONEK)
    if onek == VARSAYILAN_ONEK and anahtar in ORTAK_KODLAR:
        return ORTAK_KODLAR[anahtar]
    tur, sira, _ = KAYITLAR[anahtar]
    return f"{onek}-{tur}-{sira}"


def _kayit(bilgi, anahtar):
    _, _, ad = KAYITLAR[anahtar]
    return YSKayit(kurulus=bilgi.get("kurulus", "[KURULUŞ]"), ad=ad, kod=_kod(bilgi, anahtar),
                   standart=bilgi.get("standart", STANDART),
                   sistem=SISTEM,
                   revizyon=bilgi.get("revizyon", "00"), tarih=bilgi.get("tarih", ""),
                   gizlilik=bilgi.get("gizlilik", "İç Kullanım"),
                   hazirlayan=bilgi.get("hazirlayan", ""), onaylayan=bilgi.get("onaylayan", ""),
                   sahip_rol=bilgi.get("sahip_rol", ""),
                   saklama_suresi=bilgi.get("saklama_suresi", ""),
                   durum=bilgi.get("durum", "Taslak"),
                   kapsam=bilgi.get("kapsam", ""),
                   **kayit_ek(bilgi))


def _dosya(bilgi, anahtar, cikti):
    return os.path.join(cikti, dosya_adi(f"{_kod(bilgi, anahtar)} {KAYITLAR[anahtar][2]}.xlsx", bilgi.get("dil", "tr")))


def _tarih_bicimi(k, sayfa, sutunlar):
    """Formülle hesaplanan tarih sütunları seri sayı yerine GG.AA.YYYY görünsün."""
    k.tarih_bicimi(sayfa, sutunlar)


def _sayi_bicimi(k: YSKayit, sayfa: str, tam: str = "", oran: str = "") -> None:
    """Hesap sütunları uzun kesirle görünmesin: `tam` binlik ayraçlı tam sayı, `oran` tek ondalık ("|" ile ayrılır)."""
    ws, idx = k.sayfa_al(sayfa)
    for liste, bicim in ((tam, "#,##0"), (oran, "0.0")):
        for baslik in filter(None, liste.split("|")):
            for r in range(ILK_VERI, ws.max_row + 1):
                ws.cell(r, idx[baslik]).number_format = bicim


def _sayfa_ref(sayfa: str) -> str:
    return sayfa if re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", sayfa) else f"'{sayfa}'"


def _aralik(k: YSKayit, sayfa: str, baslik: str, ilk: int, son: int) -> str:
    """Başka sayfadaki mutlak sütun aralığını üretir: 'Sayfa'!$A$5:$A$65."""
    harf = get_column_letter(k.sutunlar[sayfa][baslik])
    return f"{_sayfa_ref(sayfa)}!${harf}${ilk}:${harf}${son}"


def _hucre_ref(k: YSKayit, sayfa: str, baslik: str, satir: str = "{r}") -> str:
    """Başka sayfadaki hücre başvurusunu üretir: 'Sayfa'!A{r}."""
    harf = get_column_letter(k.sutunlar[sayfa][baslik])
    return f"{_sayfa_ref(sayfa)}!{harf}{satir}"


# ---------------------------------------------------------------- gozden
def gozden(bilgi, yol):
    esik = _esik_dogrula(bilgi.get("esik", VARSAYILAN_ESIK))
    k = _kayit(bilgi, "gozden")
    k.bilgi_sayfasi(
        aciklama=("ISO 50001 Madde 6.3: enerji türleri ve geçmiş tüketimler, önemli enerji "
                  "kullanımlarının seçimi ve enerji performansını iyileştirme fırsatlarının "
                  f"sıralanması. Birikimli pay eşiği: %{esik}."),
        kullanim_notu=("Çevrim katsayılarını kuruluş kaynak ve tarihiyle girer; hazır katsayı "
                       "yazılı değildir. Önem kararı, pay ve fırsat sırası formülle hesaplanır. "
                       "Kayıt yılda en az bir kez ve tesis, ekipman veya süreçte büyük "
                       "değişiklik olduğunda güncellenir."))

    # 1. Enerji Türleri
    tur_ornek = [
        ["ÖRNEK — Elektrik", "kWh", "", "", "", "", "", "", "", ""],
        ["ÖRNEK — Doğal gaz", "Sm³", "", "", "", "", "", "", "", ""],
    ]
    tur_bos = 40
    tur_son = ILK_VERI + len(tur_ornek) + tur_bos - 1
    yil_aralik = f"$[Yıl]${ILK_VERI}:$[Yıl]${tur_son}"
    tuk_aralik = f"$[Tüketim (kWh)]${ILK_VERI}:$[Tüketim (kWh)]${tur_son}"
    k.sayfa("Enerji Türleri",
            ["Enerji Türü", "Birim", "Yıl", "Miktar", "kWh Çevrim Katsayısı",
             "Katsayı Kaynağı ve Tarihi", "Tüketim (kWh)", "Pay (%)",
             "Gelecek Yıl Tahmini", "Tahminin Dayanağı"],
            tur_ornek,
            genislikler=[22, 10, 8, 14, 18, 28, 16, 11, 18, 30],
            formuller={
                "Tüketim (kWh)": (
                    '=IF(OR([Miktar]{r}="",[kWh Çevrim Katsayısı]{r}=""),"",'
                    'IF(AND(ISNUMBER([Miktar]{r}),ISNUMBER([kWh Çevrim Katsayısı]{r})),'
                    '[Miktar]{r}*[kWh Çevrim Katsayısı]{r},"EKSİK"))'
                ),
                "Pay (%)": (
                    '=IF(OR(NOT(ISNUMBER([Tüketim (kWh)]{r})),[Yıl]{r}=""),"",'
                    f'IF(SUMIFS({tuk_aralik},{yil_aralik},[Yıl]{{r}})<=0,"",'
                    f'[Tüketim (kWh)]{{r}}/SUMIFS({tuk_aralik},{yil_aralik},[Yıl]{{r}})*100))'
                ),
            },
            bos_satir=tur_bos,
            notlar={
                "kWh Çevrim Katsayısı": "Katsayıyı kurum kendi kaynak verisinden yazar; boş kalırsa tüketim hesaplanmaz.",
                "Katsayı Kaynağı ve Tarihi": "Fatura, Bakanlık tablosu veya tedarikçi belgesinin adı ve tarihi.",
                "Pay (%)": "Aynı yıl içindeki enerji türleri toplamına göre yüzde pay.",
            })

    # 2. Önemli Enerji Kullanımları (önce Yöntem'de eşik hücresi tanımlanır)
    k.sayfa("Yöntem", ["Parametre", "Değer", "Açıklama"], [
        ["Önem eşiği (%)", esik,
         "Daha büyük kullanımların toplam payı bu eşiğin altındaysa kullanım doğrudan 'Önemli' sayılır."],
        ["Eşik kuralı", "Sıradan bağımsız",
         "Eşiği aşan ilk kullanım ve onunla eşit tüketimli kullanımlar aynı kararı alır."],
        ["İyileştirme potansiyeli", "Evet + Gerekçe",
         "Eşik dışında kalsa da iyileştirme potansiyeli 'Evet' ve gerekçesi dolu olan kullanım 'Önemli' sayılır."],
        ["Fırsat sıralaması", "Yasal önce",
         "Yasal zorunluluklar önce sıralanır; sonra kısa geri ödeme süresi gelir, eşitlikte aynı sıra verilir."],
        ["Güncelleme", "Yılda en az bir kez",
         "Büyük tesis, ekipman, süreç veya enerji türü değişikliğinde ilgili bölüm yenilenir."],
    ], genislikler=[24, 20, 74])

    oek_ornek = [
        ["ÖRNEK — Basınçlı hava kompresörleri", "Kompresör odası", "Elektrik", "", "Ölçüm",
         "", "", "", "", "", "Üretim miktarı", "Vardiya sayısı", "", "Bakım Sorumlusu",
         "Kompresör alt sayacı", ""],
    ]
    oek_bos = 60
    oek_son = ILK_VERI + len(oek_ornek) + oek_bos - 1
    oek_tuk = f"$[Yıllık Tüketim (kWh)]${ILK_VERI}:$[Yıllık Tüketim (kWh)]${oek_son}"
    esik_huc = f"'Yöntem'!$B${ILK_VERI}"
    k.sayfa("Önemli Enerji Kullanımları",
            ["Kullanım", "Yer / Sistem", "Enerji Türü", "Yıllık Tüketim (kWh)",
             "Veri Kaynağı (Ölçüm/Tahmin)", "Pay (%)", "Daha Büyük Kullanımların Payı (%)",
             "İyileştirme Potansiyeli Yüksek mi?", "Gerekçe", "Önem Kararı",
             "İlgili Değişken", "Statik Faktör", "Bugünkü Performans",
             "Etkileyen Unvanlar", "Ölçüm Noktası", "Son Güncelleme"],
            oek_ornek,
            genislikler=[26, 18, 14, 18, 18, 10, 18, 16, 26, 14, 18, 18, 18, 22, 18, 14],
            listeler={"Veri Kaynağı (Ölçüm/Tahmin)": ["Ölçüm", "Tahmin"],
                      "İyileştirme Potansiyeli Yüksek mi?": EVET_HAYIR},
            formuller={
                "Pay (%)": (
                    f'=IF(NOT(ISNUMBER([Yıllık Tüketim (kWh)]{{r}})),"",'
                    f'IF(SUM({oek_tuk})<=0,"",[Yıllık Tüketim (kWh)]{{r}}/SUM({oek_tuk})*100))'
                ),
                "Daha Büyük Kullanımların Payı (%)": (
                    f'=IF(NOT(ISNUMBER([Yıllık Tüketim (kWh)]{{r}})),"",'
                    f'IF(SUM({oek_tuk})<=0,"",SUMIF({oek_tuk},">"&[Yıllık Tüketim (kWh)]{{r}})/SUM({oek_tuk})*100))'
                ),
                "Önem Kararı": (
                    '=IF(NOT(ISNUMBER([Yıllık Tüketim (kWh)]{r})),"",'
                    'IF([Daha Büyük Kullanımların Payı (%)]{r}="","",'
                    f'IF([Daha Büyük Kullanımların Payı (%)]{{r}}<{esik_huc},"Önemli",'
                    'IF(AND([İyileştirme Potansiyeli Yüksek mi?]{r}="Evet",TRIM([Gerekçe]{r})<>""),"Önemli",'
                    'IF(OR([İyileştirme Potansiyeli Yüksek mi?]{r}="",'
                    'AND([İyileştirme Potansiyeli Yüksek mi?]{r}="Evet",TRIM([Gerekçe]{r})="")),"EKSİK",'
                    '"Önemli değil")))))'
                ),
            },
            bos_satir=oek_bos,
            notlar={
                "Kullanım": "Enerji türü değil; sistem, hat veya ekipman grubu yazılır.",
                "Daha Büyük Kullanımların Payı (%)": "Kendinden kesin büyük tüketimlerin toplam payı; satır sırasından bağımsızdır.",
                "Önem Kararı": "Formül. Daha büyüklerin payı eşiğin altındaysa veya potansiyel 'Evet' ve gerekçe doluysa 'Önemli' olur.",
            })
    _tarih_bicimi(k, "Önemli Enerji Kullanımları", ["Son Güncelleme"])

    # 3. Fırsatlar
    fir_ornek = [
        ["F-01", "ÖRNEK — Kompresör hava kaçaklarının giderilmesi", "Basınçlı hava kompresörleri",
         "Hayır", "", "", "", "", "", "", "", ""],
    ]
    fir_bos = 50
    fir_son = ILK_VERI + len(fir_ornek) + fir_bos - 1
    yz_r = f"$[Yasal Zorunluluk mu?]${ILK_VERI}:$[Yasal Zorunluluk mu?]${fir_son}"
    go_r = f"$[Geri Ödeme (yıl)]${ILK_VERI}:$[Geri Ödeme (yıl)]${fir_son}"
    k.sayfa("Fırsatlar",
            ["No", "Fırsat", "İlgili Kullanım", "Yasal Zorunluluk mu?",
             "Yıllık Tasarruf (kWh)", "Yıllık Net Tasarruf (TL)", "Yatırım (TL)",
             "Geri Ödeme (yıl)", "Sıra", "Karar", "Karar Nedeni", "Eylem No"],
            fir_ornek,
            genislikler=[9, 30, 22, 14, 16, 16, 14, 14, 8, 15, 26, 12],
            listeler={"Yasal Zorunluluk mu?": EVET_HAYIR,
                      "Karar": ["Plana alındı", "Ertelendi", "Vazgeçildi"]},
            formuller={
                "Geri Ödeme (yıl)": (
                    '=IF(OR([Yatırım (TL)]{r}="",NOT(ISNUMBER([Yatırım (TL)]{r}))),"",'
                    'IF(OR([Yıllık Net Tasarruf (TL)]{r}="",NOT(ISNUMBER([Yıllık Net Tasarruf (TL)]{r})),'
                    '[Yıllık Net Tasarruf (TL)]{r}<=0),"",'
                    'IF([Yatırım (TL)]{r}<=0,0,[Yatırım (TL)]{r}/[Yıllık Net Tasarruf (TL)]{r})))'
                ),
                "Sıra": (
                    '=IF([Yasal Zorunluluk mu?]{r}="Evet",'
                    f'IF(ISNUMBER([Geri Ödeme (yıl)]{{r}}),1+COUNTIFS({yz_r},"Evet",{go_r},"<"&[Geri Ödeme (yıl)]{{r}}),'
                    f'1+COUNTIFS({yz_r},"Evet",{go_r},"<"&9E+99)),'
                    'IF(NOT(ISNUMBER([Geri Ödeme (yıl)]{r})),"",'
                    f'1+COUNTIF({yz_r},"Evet")+COUNTIF({go_r},"<"&[Geri Ödeme (yıl)]{{r}})'
                    f'-COUNTIFS({yz_r},"Evet",{go_r},"<"&[Geri Ödeme (yıl)]{{r}})))'
                ),
            },
            bos_satir=fir_bos,
            notlar={
                "Geri Ödeme (yıl)": "Yatırım 0 ve tasarruf pozitifse 0; tasarruf 0 veya boşsa boş kalır.",
                "Sıra": "Yasal zorunlular önce, sonra kısa geri ödeme gelir; eşitlikte aynı sıra verilir.",
            })

    _sayi_bicimi(k, "Enerji Türleri", "Miktar|Tüketim (kWh)|Gelecek Yıl Tahmini", "Pay (%)")
    _sayi_bicimi(k, "Önemli Enerji Kullanımları", "Yıllık Tüketim (kWh)", "Pay (%)|Daha Büyük Kullanımların Payı (%)")
    _sayi_bicimi(k, "Fırsatlar", "Yıllık Tasarruf (kWh)|Yıllık Net Tasarruf (TL)|Yatırım (TL)", "Geri Ödeme (yıl)")

    # Sayfa sırası: Bilgi, Enerji Türleri, Önemli Enerji Kullanımları, Fırsatlar, Yöntem, Özet
    k.wb.move_sheet(k.sayfa_al("Yöntem")[0], offset=2)
    k.ozet_sayfasi("Özet", "Önemli Enerji Kullanımları", "Önem Kararı", ["Önemli", "Önemli değil", "EKSİK"])
    return k.kaydet(yol)


# ---------------------------------------------------------------- gosterge
def gosterge(bilgi, yol):
    k = _kayit(bilgi, "gosterge")
    k.bilgi_sayfasi(
        aciklama=("ISO 50001 Madde 6.4, 6.5 ve 9.1.1: enerji performans göstergelerinin tanımı, "
                  "referans dönemi verisi, tek değişkenli doğrusal model veya basit oran hesabı, "
                  "aylık izleme, performans özeti ve referans çizgisi değişiklik kaydı."),
        kullanim_notu=("Göstergeler sayfasında her gösterge için tek satır açılır. Referans Verisi "
                       "sayfasına en az 12 aylık veri girildiğinde Model sayfası sabit, katsayı, R² "
                       "ve durumu hesaplar. Model 'Uygun' olduğunda Aylık İzleme beklenen tüketimi "
                       "ve sapmayı üretir."))

    # 1. Göstergeler
    gos_ornek = [
        ["", "ÖRNEK — Kompresör odası elektrik tüketimi", "kWh", "Kompresör odası",
         "Doğrusal model", "Üretim miktarı", "ton",
         "Sabit yük bulunduğu için üretimle düzeltilmiş model kullanılır", "", "", 10, ""],
    ]
    gos_bos = 25
    gos_son = ILK_VERI + len(gos_ornek) + gos_bos - 1
    k.sayfa("Göstergeler",
            ["Gösterge No", "Gösterge", "Birim", "İlgili Kullanım / Kapsam", "Yöntem",
             "İlgili Değişken", "Değişken Birimi", "Neden Uygun",
             "Referans Dönemi Başlangıç", "Referans Dönemi Bitiş", "Sapma Sınırı (%)", "Sorumlu"],
            gos_ornek,
            genislikler=[13, 28, 10, 22, 16, 18, 14, 30, 15, 15, 14, 18],
            listeler={"Yöntem": ["Basit oran", "Doğrusal model"]},
            bos_satir=gos_bos,
            notlar={
                "Gösterge No": "Benzersiz kod yazılır (ör. G-01). Model ve Performans Özeti bu kodu izler.",
                "Sapma Sınırı (%)": "Yüzde sayı olarak yazılır (ör. %10 için 10).",
            })
    _tarih_bicimi(k, "Göstergeler", ["Referans Dönemi Başlangıç", "Referans Dönemi Bitiş"])

    # 2. Referans Verisi
    ref_bos = 240
    ref_son = ILK_VERI + ref_bos - 1
    k.sayfa("Referans Verisi",
            ["Gösterge No", "Ay", "Değişken", "Tüketim", "Kaynak"],
            [],
            genislikler=[13, 13, 14, 14, 24],
            bos_satir=ref_bos,
            notlar={"Ay": "Ayın ilk günü tarih biçiminde girilir (ör. 01.01.2026)."})
    _tarih_bicimi(k, "Referans Verisi", ["Ay"])

    # 3. Model — kapalı SUMPRODUCT/COUNTIFS biçimi (dizi formülü, FILTER, LET yok)
    rg = _aralik(k, "Referans Verisi", "Gösterge No", ILK_VERI, ref_son)
    rx = _aralik(k, "Referans Verisi", "Değişken", ILK_VERI, ref_son)
    ry = _aralik(k, "Referans Verisi", "Tüketim", ILK_VERI, ref_son)
    gos_no_ref = _hucre_ref(k, "Göstergeler", "Gösterge No")
    gos_yon_ref = _hucre_ref(k, "Göstergeler", "Yöntem")
    gos_no_aralik = _aralik(k, "Göstergeler", "Gösterge No", ILK_VERI, gos_son)

    m_kosul = f"({rg}=[Gösterge No]{{r}})*ISNUMBER({rx})*ISNUMBER({ry})"
    sx = f"SUMPRODUCT({m_kosul},{rx})"
    sy = f"SUMPRODUCT({m_kosul},{ry})"
    sxy = f"SUMPRODUCT({m_kosul},{rx},{ry})"
    sxx = f"SUMPRODUCT({m_kosul},{rx},{rx})"
    syy = f"SUMPRODUCT({m_kosul},{ry},{ry})"
    n_ref = "[Veri Sayısı]{r}"
    den_x = f"({n_ref}*{sxx}-{sx}*{sx})"
    den_y = f"({n_ref}*{syy}-{sy}*{sy})"

    k.sayfa("Model",
            ["Gösterge No", "Veri Sayısı", "Sabit", "Katsayı", "R²", "Durum"],
            [],
            genislikler=[14, 13, 14, 14, 12, 22],
            formuller={
                "Gösterge No": f'=IF({gos_no_ref}="","",{gos_no_ref})',
                "Veri Sayısı": f'=IF([Gösterge No]{{r}}="","",SUMPRODUCT({m_kosul}))',
                "Katsayı": (
                    f'=IF(OR([Gösterge No]{{r}}="",{n_ref}=0),"",'
                    f'IF({gos_yon_ref}="Basit oran",'
                    f'IF({sx}=0,"",{sy}/{sx}),'
                    f'IF(OR({n_ref}<2,{den_x}<=1E-12*{sxx}),"",'
                    f'({n_ref}*{sxy}-{sx}*{sy})/{den_x})))'
                ),
                "Sabit": (
                    f'=IF(OR([Gösterge No]{{r}}="",{n_ref}=0,[Katsayı]{{r}}=""),"",'
                    f'IF({gos_yon_ref}="Basit oran",0,'
                    f'({sy}-[Katsayı]{{r}}*{sx})/{n_ref}))'
                ),
                "R²": (
                    f'=IF(OR([Gösterge No]{{r}}="",{n_ref}=0,[Katsayı]{{r}}="",{gos_yon_ref}="Basit oran"),"",'
                    f'IF({den_y}<=1E-12*{syy},0,'
                    f'MIN(1,MAX(0,([Katsayı]{{r}}*[Katsayı]{{r}}*{den_x})/{den_y}))))'
                ),
                "Durum": (
                    f'=IF(OR([Gösterge No]{{r}}="",{n_ref}=0),"",'
                    f'IF(COUNTIF({gos_no_aralik},[Gösterge No]{{r}})>1,"NO YİNELENİYOR",'
                    f'IF({n_ref}<12,"EKSİK VERİ",'
                    'IF([Katsayı]{r}="","MODEL KURULAMAZ",'
                    'IF([Katsayı]{r}<0,"VERİYİ KONTROL ET",'
                    'IF(AND(ISNUMBER([R²]{r}),[R²]{r}<0.75),"MODEL ZAYIF","Uygun"))))))'
                ),
            },
            durum_sutunu="Durum",
            bos_satir=len(gos_ornek) + gos_bos,
            notlar={
                "R²": "Doğrusal modelde açıklayıcılık oranı (0-1). 0,75 altı zayıf sayılır; basit oranda boş kalır.",
                "Durum": "12 aydan az veri EKSİK VERİ; sabit değişken MODEL KURULAMAZ; negatif katsayı VERİYİ KONTROL ET.",
            })

    # 4. Aylık İzleme
    iz_bos = 240
    iz_son = ILK_VERI + iz_bos - 1
    m_no = _aralik(k, "Model", "Gösterge No", ILK_VERI, gos_son)
    m_sab = _aralik(k, "Model", "Sabit", ILK_VERI, gos_son)
    m_kat = _aralik(k, "Model", "Katsayı", ILK_VERI, gos_son)
    m_dur = _aralik(k, "Model", "Durum", ILK_VERI, gos_son)
    g_no = _aralik(k, "Göstergeler", "Gösterge No", ILK_VERI, gos_son)
    g_sinir = _aralik(k, "Göstergeler", "Sapma Sınırı (%)", ILK_VERI, gos_son)
    m_sira = f"MATCH([Gösterge No]{{r}},{m_no},0)"
    g_sira = f"MATCH([Gösterge No]{{r}},{g_no},0)"

    k.sayfa("Aylık İzleme",
            ["Gösterge No", "Ay", "Değişken", "Gerçekleşen Tüketim", "Beklenen Tüketim",
             "Fark", "Sapma (%)", "Durum", "Sapma Formu No", "Açıklama"],
            [],
            genislikler=[13, 13, 14, 18, 18, 14, 12, 20, 16, 28],
            formuller={
                "Beklenen Tüketim": (
                    '=IF(OR([Gösterge No]{r}="",NOT(ISNUMBER([Değişken]{r}))),"",'
                    f'IFERROR(IF(INDEX({m_dur},{m_sira})<>"Uygun","",'
                    f'INDEX({m_sab},{m_sira})+INDEX({m_kat},{m_sira})*[Değişken]{{r}}),""))'
                ),
                "Fark": (
                    '=IF(OR(NOT(ISNUMBER([Gerçekleşen Tüketim]{r})),NOT(ISNUMBER([Beklenen Tüketim]{r}))),"",'
                    '[Gerçekleşen Tüketim]{r}-[Beklenen Tüketim]{r})'
                ),
                "Sapma (%)": (
                    '=IF(OR(NOT(ISNUMBER([Fark]{r})),NOT(ISNUMBER([Beklenen Tüketim]{r})),[Beklenen Tüketim]{r}=0),"",'
                    '[Fark]{r}/[Beklenen Tüketim]{r}*100)'
                ),
                "Durum": (
                    '=IF(AND([Gösterge No]{r}="",[Değişken]{r}="",[Gerçekleşen Tüketim]{r}=""),"",'
                    'IF([Gösterge No]{r}="","EKSİK",'
                    f'IFERROR(IF(INDEX({m_dur},{m_sira})<>"Uygun","MODEL UYGUN DEĞİL",'
                    'IF(NOT(ISNUMBER([Sapma (%)]{r})),"EKSİK",'
                    f'IF(NOT(ISNUMBER(INDEX({g_sinir},{g_sira}))),"EKSİK",'
                    f'IF(ABS([Sapma (%)]{{r}})>INDEX({g_sinir},{g_sira}),"İncele","Normal")))),'
                    '"MODEL UYGUN DEĞİL")))'
                ),
            },
            bos_satir=iz_bos,
            notlar={
                "Sapma (%)": "Pozitif değer beklenenden fazla tüketimi, negatif değer tasarrufu gösterir.",
                "Durum": "|Sapma| göstergenin sınırını aşarsa 'İncele' çıkar; hem yukarı hem aşağı büyük sapma incelenir.",
            })
    _tarih_bicimi(k, "Aylık İzleme", ["Ay"])
    ws, idx = k.sayfa_al("Aylık İzleme")      # sapma sınırını aşan ay tabloda hemen görünsün
    harf = get_column_letter(idx["Durum"])
    ws.conditional_formatting.add(f"{harf}{ILK_VERI}:{harf}{ws.max_row}", CellIsRule(
        operator="equal", formula=[f'"{k.c("İncele")}"'], fill=PatternFill("solid", fgColor=SARI, bgColor=SARI)))

    # 5. Performans Özeti (hepsi formül)
    iz_no = _aralik(k, "Aylık İzleme", "Gösterge No", ILK_VERI, iz_son)
    iz_ger = _aralik(k, "Aylık İzleme", "Gerçekleşen Tüketim", ILK_VERI, iz_son)
    iz_bek = _aralik(k, "Aylık İzleme", "Beklenen Tüketim", ILK_VERI, iz_son)
    iz_m = f"({iz_no}=[Gösterge No]{{r}})*ISNUMBER({iz_ger})*ISNUMBER({iz_bek})"
    mod_dur_ref = _hucre_ref(k, "Model", "Durum")

    k.sayfa("Performans Özeti",
            ["Gösterge No", "Beklenen Toplam", "Gerçekleşen Toplam", "İyileşme (%)", "Ay Sayısı", "Sonuç"],
            [],
            genislikler=[14, 18, 18, 14, 12, 22],
            formuller={
                "Gösterge No": f'=IF({gos_no_ref}="","",{gos_no_ref})',
                "Ay Sayısı": f'=IF([Gösterge No]{{r}}="","",SUMPRODUCT({iz_m}))',
                "Beklenen Toplam": f'=IF(OR([Gösterge No]{{r}}="",[Ay Sayısı]{{r}}=0),"",SUMPRODUCT({iz_m},{iz_bek}))',
                "Gerçekleşen Toplam": f'=IF(OR([Gösterge No]{{r}}="",[Ay Sayısı]{{r}}=0),"",SUMPRODUCT({iz_m},{iz_ger}))',
                "İyileşme (%)": (
                    '=IF(OR([Gösterge No]{r}="",NOT(ISNUMBER([Beklenen Toplam]{r})),[Beklenen Toplam]{r}<=0),"",'
                    '([Beklenen Toplam]{r}-[Gerçekleşen Toplam]{r})/[Beklenen Toplam]{r}*100)'
                ),
                "Sonuç": (
                    f'=IF([Gösterge No]{{r}}="","",IF({mod_dur_ref}="","",'
                    f'IF({mod_dur_ref}<>"Uygun","MODEL UYGUN DEĞİL",'
                    'IF([Ay Sayısı]{r}=0,"İzleme verisi yok",'
                    'IF(NOT(ISNUMBER([İyileşme (%)]{r})),"EKSİK",'
                    'IF([İyileşme (%)]{r}>0,"İyileşme var",'
                    'IF([İyileşme (%)]{r}=0,"Değişmedi","Kötüleşme var")))))))'
                ),
            },
            bos_satir=len(gos_ornek) + gos_bos,
            notlar={"İyileşme (%)": "Pozitif değer referans çizgisine göre enerji tasarrufunu gösterir."})

    # 6. Çizgi Değişiklikleri
    k.sayfa("Çizgi Değişiklikleri",
            ["Gösterge No", "Tarih", "Neden", "Eski Dönem", "Yeni Dönem", "Onaylayan Unvan"],
            [],
            genislikler=[14, 14, 34, 20, 20, 22],
            bos_satir=25,
            notlar={"Neden": "Statik faktör değişikliği, yeni hat, vardiya değişimi veya dönem yenilemesi yazılır."})
    _tarih_bicimi(k, "Çizgi Değişiklikleri", ["Tarih"])
    _sayi_bicimi(k, "Model", "Sabit")
    ws, idx = k.sayfa_al("Model")
    for r in range(ILK_VERI, ws.max_row + 1):
        ws.cell(r, idx["Katsayı"]).number_format = "#,##0.00"
        ws.cell(r, idx["R²"]).number_format = "0.00"
    _sayi_bicimi(k, "Referans Verisi", "Tüketim")
    _sayi_bicimi(k, "Aylık İzleme", "Gerçekleşen Tüketim|Beklenen Tüketim|Fark", "Sapma (%)")
    _sayi_bicimi(k, "Performans Özeti", "Beklenen Toplam|Gerçekleşen Toplam", "İyileşme (%)")
    return k.kaydet(yol)


# ---------------------------------------------------------------- veri
def veri(bilgi, yol):
    k = _kayit(bilgi, "veri")
    k.bilgi_sayfasi(
        aciklama=("ISO 50001 Madde 6.6 ve 9.1.1: aylık enerji tüketimi ve ilgili değişkenlerin "
                  "kaydı. Fatura, sayaç okuması veya tahmin ayrımı ile eksik veri notları "
                  "burada tutulur."),
        kullanim_notu=("Ay kapandıktan sonra fatura ve sayaç verileri girilir. Ölçüm yoksa "
                       "Kaynak sütununa 'Tahmin' yazılır ve yöntem Eksik Veri / Düzeltme Notu "
                       "sütununda belirtilir."))
    k.sayfa("Aylık Veri",
            ["Yıl", "Ay", "Kapsam / Kullanım", "Veri Türü", "Kalem / Parametre",
             "Değer", "Birim", "Kaynak", "Kayıt Tarihi", "Eksik Veri / Düzeltme Notu"],
            [
                ["", "", "ÖRNEK — Tesis geneli", "Enerji tüketimi", "Elektrik", "", "kWh", "Fatura", "", ""],
                ["", "", "ÖRNEK — Ana üretim hattı", "İlgili değişken", "Üretim miktarı", "", "ton", "Sayaç", "", ""],
            ],
            genislikler=[8, 8, 24, 18, 22, 14, 10, 12, 14, 34],
            listeler={"Ay": AYLAR,
                      "Veri Türü": ["Enerji tüketimi", "İlgili değişken", "Statik faktör"],
                      "Kaynak": ["Fatura", "Sayaç", "Tahmin"]},
            bos_satir=120)
    return k.kaydet(yol)


# ---------------------------------------------------------------- cihaz
def cihaz(bilgi, yol):
    k = _kayit(bilgi, "cihaz")
    k.bilgi_sayfasi(
        aciklama=("ISO 50001 Madde 6.6: enerji tüketimini ve ilgili değişkenleri ölçen sayaç "
                  "ve cihazların listesi, doğruluk bilgisi ve doğrulama / kalibrasyon takibi."),
        kullanim_notu=("Son Doğrulama Tarihi ve Sıklık (ay) girilince Sonraki Doğrulama Tarihi, "
                       "Kalan Gün ve Uyarı otomatik hesaplanır. Dağıtım şirketine ait ana "
                       "sayaçların mühür ve periyodik muayene tarihi de izlenir."))
    k.sayfa("Ölçüm Cihazları",
            ["Cihaz No", "Sayaç / Cihaz", "Ölçtüğü Büyüklük", "Konum / Kullanım",
             "Doğruluk Sınıfı", "Doğrulama Yöntemi", "Sıklık (ay)", "Son Doğrulama Tarihi",
             "Sonraki Doğrulama Tarihi", "Kalan Gün", "Uyarı", "Sorumlu Unvan",
             "Sertifika / Kanıt Yeri"],
            [["C-01", "ÖRNEK — Kompresör alt sayacı", "Aktif elektrik enerjisi (kWh)",
              "Kompresör odası panosu", "Sınıf 1", "Karşılaştırmalı kontrol", 12,
              "", "", "", "", "Bakım Sorumlusu", ""]],
            genislikler=[10, 24, 22, 20, 14, 22, 11, 15, 16, 11, 13, 18, 24],
            listeler={"Doğrulama Yöntemi": ["Akredite kalibrasyon", "Üretici doğrulaması",
                                            "Karşılaştırmalı kontrol", "Dağıtım şirketi mührü"]},
            formuller={
                "Sonraki Doğrulama Tarihi": (
                    '=IF(OR([Son Doğrulama Tarihi]{r}="",[Sıklık (ay)]{r}=""),"",'
                    'IF(AND(ISNUMBER([Son Doğrulama Tarihi]{r}),ISNUMBER([Sıklık (ay)]{r})),'
                    'EDATE([Son Doğrulama Tarihi]{r},[Sıklık (ay)]{r}),"EKSİK"))'
                ),
                "Kalan Gün": (
                    '=IF(NOT(ISNUMBER([Sonraki Doğrulama Tarihi]{r})),"",'
                    '[Sonraki Doğrulama Tarihi]{r}-TODAY())'
                ),
                "Uyarı": (
                    '=IF(NOT(ISNUMBER([Kalan Gün]{r})),"",'
                    'IF([Kalan Gün]{r}<0,"GECİKTİ",IF([Kalan Gün]{r}<=30,"Yaklaşıyor","Uygun")))'
                ),
            },
            durum_sutunu="Uyarı",
            bos_satir=35)
    _tarih_bicimi(k, "Ölçüm Cihazları", ["Son Doğrulama Tarihi", "Sonraki Doğrulama Tarihi"])
    k.ozet_sayfasi("Özet", "Ölçüm Cihazları", "Uyarı", ["Uygun", "Yaklaşıyor", "GECİKTİ"])
    return k.kaydet(yol)


# ---------------------------------------------------------------- isletme
def isletme(bilgi, yol):
    k = _kayit(bilgi, "isletme")
    k.bilgi_sayfasi(
        aciklama=("ISO 50001 Madde 8.1: önemli enerji kullanımlarının işletme ve bakım ölçütleri, "
                  "ayar değerleri, izin verilen aralıklar, sapma durumunda yapılacak iş ve dış "
                  "firma sorumluluğu."),
        kullanim_notu=("Enerji Gözden Geçirmesi tablosunda 'Önemli' çıkan her kullanım için en az "
                       "bir ölçüt satırı yazılır. Dış firmaya işletilen veya bakımı yaptırılan "
                       "ekipmanlarda 'Dış Firma mı?' Evet seçilir ve ölçüt sözleşmeye eklenir."))
    k.sayfa("İşletme Ölçütleri",
            ["No", "Önemli Kullanım", "İşletme Ölçütü", "Ayar Değeri", "Alt Sınır", "Üst Sınır",
             "Çalışma Düzeni", "Bakım İşi", "Bakım Sıklığı", "Sapınca Yapılacak İş",
             "Sorumlu Unvan", "Dış Firma mı?", "Talimat Kodu"],
            [["ÖL-01", "ÖRNEK — Basınçlı hava kompresörleri", "Hat basıncı", "6,5 bar",
              "6,0 bar", "7,0 bar", "Vardiya saatlerinde çalışır; duruşta kapatılır",
              "Hava kaçağı ve filtre kontrolü", "Aylık",
              "Sınır aşılınca Bakım Sorumlusu basınç ayarını ve kaçakları kontrol eder",
              "Bakım Sorumlusu", "Hayır", ""]],
            genislikler=[8, 24, 18, 12, 11, 11, 26, 22, 13, 30, 18, 12, 14],
            listeler={"Dış Firma mı?": EVET_HAYIR},
            bos_satir=35)
    return k.kaydet(yol)


# ---------------------------------------------------------------- yasal
# Hazır satırlar yalnız references/mevzuat-kesisimi.md §3'ten alınır; her satırın sonucu boştur.
YASAL_SATIRLAR = [
    ("ISO 50001 kurmak ve TÜRKAK akrediteli belgelendirme",
     "Enerji Kaynaklarının ve Enerjinin Kullanımında Verimliliğin Artırılmasına Dair Yönetmelik",
     "md. 8/2, geçici md. 14",
     "Enerji mevzuatı yükümlülük eşiği aşıldığında",
     "YS-EN-LS-06", 12),
    ("Sertifikalı enerji yöneticisi görevlendirmek",
     "Enerji Kaynaklarının ve Enerjinin Kullanımında Verimliliğin Artırılmasına Dair Yönetmelik",
     "md. 9/1-2, 25/1",
     "Yükümlü işletme, bina veya elektrik üretim tesisi",
     "YS-EN-FR-04", 12),
    ("Enerji yöneticisi değişikliğini bildirmek (ayrılış 15 iş günü, yeni görevlendirme 60 takvim günü)",
     "Enerji Kaynaklarının ve Enerjinin Kullanımında Verimliliğin Artırılmasına Dair Yönetmelik",
     "md. 9/5",
     "Enerji yöneticisi değişikliği olduğunda",
     "YS-EN-LS-06", 12),
    ("Enerji yönetim birimi kurmak (kamu dışı, 50.000 TEP ve üzeri işletme)",
     "Enerji Kaynaklarının ve Enerjinin Kullanımında Verimliliğin Artırılmasına Dair Yönetmelik",
     "md. 9/4",
     "50.000 TEP ve üzeri kamu dışı endüstriyel işletme",
     "YS-EN-FR-04, YS-EK-01", 12),
    ("Enerji tüketim bilgilerini her yıl mart sonuna kadar Bakanlığa iletmek",
     "5627 sayılı Kanun ve Enerji Verimliliği Yönetmeliği",
     "Kanun md. 7, Yönetmelik md. 9/A",
     "Yükümlü kuruluş",
     "YS-EN-LS-06", 12),
    ("Enerji etüdü yaptırmak (endüstriyel işletme 4, bina 7 yılda bir)",
     "Enerji Kaynaklarının ve Enerjinin Kullanımında Verimliliğin Artırılmasına Dair Yönetmelik",
     "md. 10/1",
     "Enerji etüdü yükümlülüğü kapsamında olan kuruluş",
     "YS-EN-LS-06, YS-EN-LS-01", 12),
    ("Etüt raporunu etüdü izleyen yılın mart sonuna kadar Bakanlığa iletmek",
     "Enerji Kaynaklarının ve Enerjinin Kullanımında Verimliliğin Artırılmasına Dair Yönetmelik",
     "md. 10/1",
     "Enerji etüdü tamamlandığında",
     "YS-EN-LS-06", 12),
    ("Etütte kalibrasyonlu ve etiketli ölçüm cihazı kullanmak",
     "5627 sayılı Enerji Verimliliği Kanunu",
     "md. 7/1-g",
     "Enerji etüdü yapıldığında",
     "YS-EN-LS-04", 12),
    ("Enerji politikası, görev tanımları ve çalışan eğitimini yürütmek",
     "Enerji Kaynaklarının ve Enerjinin Kullanımında Verimliliğin Artırılmasına Dair Yönetmelik",
     "md. 8/1",
     "Yükümlü kuruluş",
     "YS-EN-PL-01, YS-FR-01", 12),
]

KURULUS_TURLERI = [
    "Endüstriyel işletme",
    "Ticari veya hizmet binası",
    "Kamu binası",
    "Elektrik üretim tesisi",
    "Organize sanayi bölgesi",
]


def _politika_kodu(profil, onek):
    """Plandaki enerji politikası: kendi kodu, adında "enerji" geçen politika, yoksa ortak politika."""
    plan = [(str(x.get("kod", "")), str(x.get("ad", "")).lower()) for x in (profil or {}).get("dokumanlar") or []
            if isinstance(x, dict)]
    kodlar = [kod for kod, _ in plan]
    politikalar = [(kod, ad) for kod, ad in plan if "-PL-" in kod and ("politika" in ad or "policy" in ad)]
    adaylar = [kod for kod in (f"{onek}-PL-01", "YS-EN-PL-01") if kod in kodlar]
    adaylar += [kod for kod, ad in politikalar if "enerji" in ad or "energy" in ad]
    adaylar += [kod for kod in ("YS-PL-01",) if kod in kodlar]
    if len(politikalar) == 1:
        adaylar.append(politikalar[0][0])
    return (adaylar or [f"{onek}-PL-01"])[0]


def yasal(bilgi, yol):
    k = _kayit(bilgi, "yasal")
    k.bilgi_sayfasi(
        aciklama=("ISO 50001 Madde 4.2 ve 9.1.2: enerjiyle ilgili yasal ve diğer şartlar, "
                  "uygunluk değerlendirmesi, TEP hesabı ve yasal yükümlülük eşiği kontrolü."),
        kullanim_notu=("Hazır yasal satırların sonucu kuruluş kanıtları incelenmeden doldurulmaz. "
                       "TEP Hesabı sayfasına son üç yılın verisi girildiğinde Yükümlülük sayfası "
                       "dolu yıl ortalamasını ve eşik sonucunu hesaplar. Mevzuat hükümleri "
                       "uygulama öncesi mevzuat.gov.tr üzerinden kontrol edilir."))

    # 1. Yasal Şartlar
    politika = bilgi.get("politika_kodu", "YS-EN-PL-01")
    satirlar = [[s, kay, mad, ned, kars.replace("YS-EN-PL-01", politika), sik, "", "", "", "", "", ""]
                for s, kay, mad, ned, kars, sik in YASAL_SATIRLAR]
    k.sayfa("Yasal Şartlar",
            ["Şart", "Kaynak", "Madde", "Kapsama Girme Nedeni", "Setteki Karşılığı",
             "Sıklık (ay)", "Son Değerlendirme", "Sonraki Değerlendirme", "Kanıt",
             "Sonuç", "DÖF No", "Uyarı"],
            satirlar,
            genislikler=[34, 30, 18, 24, 18, 11, 15, 16, 24, 14, 12, 15],
            listeler={"Sonuç": UYGUNLUK},
            formuller={
                "Sonraki Değerlendirme": (
                    '=IF(OR([Son Değerlendirme]{r}="",[Sıklık (ay)]{r}=""),"",'
                    'IF(AND(ISNUMBER([Son Değerlendirme]{r}),ISNUMBER([Sıklık (ay)]{r})),'
                    'EDATE([Son Değerlendirme]{r},[Sıklık (ay)]{r}),"EKSİK"))'
                ),
                "Uyarı": (
                    '=IF(AND([Şart]{r}="",[Sonuç]{r}="",[Son Değerlendirme]{r}=""),"",'
                    'IF(AND([Sonuç]{r}="Uygun Değil",TRIM([DÖF No]{r})=""),"DÖF GEREKLİ",'
                    'IF(AND(ISNUMBER([Sonraki Değerlendirme]{r}),[Sonraki Değerlendirme]{r}<TODAY()),"GECİKTİ","")))'
                ),
            },
            durum_sutunu="Sonuç",
            bos_satir=20,
            notlar={
                "Sonuç": "Kanıt incelendikten sonra doldurulur; başlangıçta boştur.",
                "Uyarı": "Sonuç 'Uygun Değil' iken DÖF No boşsa 'DÖF GEREKLİ', tarih geçtiyse 'GECİKTİ' çıkar.",
            })
    _tarih_bicimi(k, "Yasal Şartlar", ["Son Değerlendirme", "Sonraki Değerlendirme"])

    # 2. TEP Hesabı
    tep_ornek = [["", "ÖRNEK — Elektrik", "", "kWh", "", "", ""]]
    tep_bos = 60
    tep_son = ILK_VERI + len(tep_ornek) + tep_bos - 1
    k.sayfa("TEP Hesabı",
            ["Yıl", "Enerji Türü", "Miktar", "Birim", "TEP Katsayısı", "Katsayı Kaynağı", "TEP"],
            tep_ornek,
            genislikler=[9, 22, 14, 10, 15, 28, 14],
            formuller={
                "TEP": (
                    '=IF(OR([Miktar]{r}="",[TEP Katsayısı]{r}=""),"",'
                    'IF(AND(ISNUMBER([Miktar]{r}),ISNUMBER([TEP Katsayısı]{r})),'
                    '[Miktar]{r}*[TEP Katsayısı]{r},"EKSİK"))'
                ),
            },
            bos_satir=tep_bos,
            notlar={"TEP Katsayısı": "Bakanlık çevrim katsayısı ve kaynağı kullanıcı tarafından girilir."})

    # 3. Yükümlülük
    t_yil = _aralik(k, "TEP Hesabı", "Yıl", ILK_VERI, tep_son)
    t_tep = _aralik(k, "TEP Hesabı", "TEP", ILK_VERI, tep_son)
    y_son = f"MAX({t_yil})"
    dolu_yil = (
        f'(--(COUNTIFS({t_yil},{y_son},{t_tep},"<"&9E+99)>0)'
        f'+--(COUNTIFS({t_yil},{y_son}-1,{t_tep},"<"&9E+99)>0)'
        f'+--(COUNTIFS({t_yil},{y_son}-2,{t_tep},"<"&9E+99)>0))'
    )
    top_tep = (
        f'(SUMIFS({t_tep},{t_yil},{y_son})'
        f'+SUMIFS({t_tep},{t_yil},{y_son}-1)'
        f'+SUMIFS({t_tep},{t_yil},{y_son}-2))'
    )

    k.sayfa("Yükümlülük",
            ["Kuruluş Türü", "Bina İnşaat Alanı (m²)", "Üç Yıllık Ortalama TEP",
             "TEP Eşiği", "Bina Alanı Eşiği (m²)", "Kurulu Güç (MW) / Faal İşletme", "Sonuç"],
            [],
            genislikler=[26, 20, 22, 13, 20, 26, 18],
            listeler={"Kuruluş Türü": KURULUS_TURLERI},
            formuller={
                "Üç Yıllık Ortalama TEP": (
                    f'=IF([Kuruluş Türü]{{r}}="","",IF(OR(COUNT({t_yil})=0,COUNT({t_tep})=0,SUMPRODUCT(--ISTEXT({t_yil}))>0),"",'
                    f'IF({dolu_yil}=0,"",{top_tep}/{dolu_yil})))'
                ),
                "TEP Eşiği": (
                    '=IF([Kuruluş Türü]{r}="","",'
                    'IF([Kuruluş Türü]{r}="Endüstriyel işletme",1000,'
                    'IF([Kuruluş Türü]{r}="Ticari veya hizmet binası",500,'
                    'IF([Kuruluş Türü]{r}="Kamu binası",250,""))))'
                ),
                "Bina Alanı Eşiği (m²)": (
                    '=IF([Kuruluş Türü]{r}="","",'
                    'IF([Kuruluş Türü]{r}="Ticari veya hizmet binası",20000,'
                    'IF([Kuruluş Türü]{r}="Kamu binası",10000,"")))'
                ),
                "Sonuç": (
                    '=IF([Kuruluş Türü]{r}="","",'
                    'IF([Kuruluş Türü]{r}="Endüstriyel işletme",'
                    'IF(NOT(ISNUMBER([Üç Yıllık Ortalama TEP]{r})),"EKSİK",'
                    'IF([Üç Yıllık Ortalama TEP]{r}>=[TEP Eşiği]{r},"Yükümlü","Eşiğin altında")),'
                    'IF(OR([Kuruluş Türü]{r}="Ticari veya hizmet binası",[Kuruluş Türü]{r}="Kamu binası"),'
                    'IF(OR(AND(ISNUMBER([Üç Yıllık Ortalama TEP]{r}),[Üç Yıllık Ortalama TEP]{r}>=[TEP Eşiği]{r}),'
                    'AND(ISNUMBER([Bina İnşaat Alanı (m²)]{r}),[Bina İnşaat Alanı (m²)]{r}>=[Bina Alanı Eşiği (m²)]{r})),"Yükümlü",'
                    'IF(OR(NOT(ISNUMBER([Üç Yıllık Ortalama TEP]{r})),NOT(ISNUMBER([Bina İnşaat Alanı (m²)]{r}))),"EKSİK","Eşiğin altında")),'
                    'IF([Kuruluş Türü]{r}="Elektrik üretim tesisi",'
                    'IF(NOT(ISNUMBER([Kurulu Güç (MW) / Faal İşletme]{r})),"EKSİK",'
                    'IF([Kurulu Güç (MW) / Faal İşletme]{r}>=100,"Yükümlü","Eşiğin altında")),'
                    'IF([Kuruluş Türü]{r}="Organize sanayi bölgesi",'
                    'IF(NOT(ISNUMBER([Kurulu Güç (MW) / Faal İşletme]{r})),"EKSİK",'
                    'IF([Kurulu Güç (MW) / Faal İşletme]{r}>=50,"Yükümlü","Eşiğin altında")),"EKSİK")))))'
                ),
            },
            bos_satir=5,
            notlar={
                "Üç Yıllık Ortalama TEP": "TEP Hesabı sayfasındaki en son üç yıldan veri girilen yıl sayısına bölünür. Yıl yalnız sayı olarak yazılır; metin varsa hesaplanmaz.",
                "Bina İnşaat Alanı (m²)": "Ticari/hizmet (20.000 m²) ve kamu binaları (10.000 m²) için aynı yerleşkedeki toplam inşaat alanı.",
                "Sonuç": "Binalarda TEP veya alan eşiğinden biri aşılırsa Yükümlü; eşik altı demek için ikisi de dolu olmalıdır.",
            })
    _sayi_bicimi(k, "TEP Hesabı", "Miktar|TEP")
    _sayi_bicimi(k, "Yükümlülük", "Üç Yıllık Ortalama TEP|TEP Eşiği|Bina Alanı Eşiği (m²)")
    return k.kaydet(yol)


# ---------------------------------------------------------------- riskfirsat
def riskfirsat(bilgi, yol):
    k = _kayit(bilgi, "riskfirsat")
    k.bilgi_sayfasi(
        aciklama=("Madde 6.1. Enerji performansının iyileşmesini veya enerji yönetim sisteminin sonucunu etkileyebilecek "
                  "riskler ve fırsatlar. Tasarruf işlerinin hesabı Enerji Gözden Geçirmesi dosyasındadır."),
        kullanim_notu=("Girdi: iç ve dış konular, ilgili taraflar, yasal şartlar ve enerji gözden geçirmesi. Yönetimin "
                       "gözden geçirmesinden önce yenilenir. Standart puanlama istemez; 5×5 ölçek seçilen yöntemdir."))
    bas = ["No", "Tarih", "Süreç No", "Kaynak", "Tür", "Kategori", "Tanım", "Olasılık (1-5)", "Etki (1-5)", "Skor",
           "Öncelik", "Aksiyon", "Sorumlu", "Termin", "Etkinlik Değerlendirmesi", "Durum"]
    k.sayfa("Risk ve Fırsatlar", bas,
            [["RF-01", "", "", "Enerji verisi", "Risk", "Veri ve ölçüm",
              "ÖRNEK — Alt sayaç arızasının geç fark edilmesi ve aylık verinin kaybolması"] + [""] * 9],
            listeler={"Tür": ["Risk", "Fırsat"], "Olasılık (1-5)": [1, 2, 3, 4, 5], "Etki (1-5)": [1, 2, 3, 4, 5],
                      "Kaynak": ["4.1 İç konu", "4.1 Dış konu", "4.2 İlgili taraf", "Yasal şart",
                                 "Enerji gözden geçirmesi", "Enerji verisi", "Tetkik bulgusu"],
                      "Kategori": ["Enerji arzı ve fiyatı", "Veri ve ölçüm", "Ekipman ve bakım", "Yasal şart", "İklim",
                                   "Yatırım ve kaynak", "Yetkinlik", "Teknoloji"],
                      "Durum": DURUM},
            formuller={"Skor": '=IF(OR([Olasılık (1-5)]{r}="",[Etki (1-5)]{r}=""),"",[Olasılık (1-5)]{r}*[Etki (1-5)]{r})',
                       "Öncelik": ys_risk.oncelik_formulu("Skor", ["Olasılık (1-5)", "Etki (1-5)"])},
            isi_haritasi=["Skor"], durum_sutunu="Durum", bos_satir=40,
            genislikler=[8, 12, 10, 18, 9, 18, 40, 11, 9, 8, 10, 36, 20, 12, 26, 12],
            notlar={"Süreç No": "Süreç kartının numarası: SR-01.",
                    "Öncelik": "Formül. Eşikler Yöntem sayfasındadır. Yüksek riskte aksiyon, sorumlu ve termin yazılır."})
    ys_risk.yontem_sayfasi(k, [
        ["Etki", 1, "Enerji hedeflerine etkisi yok"],
        ["Etki", 2, "Bir enerji işi gecikir, bölüm içinde giderilir"],
        ["Etki", 3, "Bir enerji hedefi tutmaz veya gösterge bir dönem hesaplanamaz"],
        ["Etki", 4, "Yasal şart karşılanamaz veya önemli bir enerji kullanımında sürekli kayıp oluşur"],
        ["Etki", 5, "Enerji kesintisi faaliyeti durdurur veya belge askıya alınır"],
        ["Fırsat", "1-5", "Aynı ölçekle beklenen faydanın büyüklüğü puanlanır"],
        ["Öncelik", "15 ve üstü", "Yüksek: aksiyon, sorumlu ve termin yazılır"],
        ["Öncelik", "8 ile 14 arası", "Orta: aksiyon planlanır veya neden beklendiği yazılır"],
        ["Öncelik", "7 ve altı", "Düşük: izlenir"]])
    return k.kaydet(yol)


# ---------------------------------------------------------------- oneri
def oneri(bilgi, yol):
    k = _kayit(bilgi, "oneri")
    k.bilgi_sayfasi(
        aciklama=("ISO 50001 Madde 7.4: çalışanların enerji performansı ve enerji yönetim "
                  "sisteminin iyileştirilmesi için ilettiği öneriler ve verilen cevaplar."),
        kullanim_notu=("Öneriler alındığı tarihle kaydedilir; değerlendirme sonucu ve yanıt "
                       "tarihi işlenir. Kabul edilen öneriler fırsat listesine veya eylem planına bağlanır."))
    k.sayfa("Öneriler",
            ["Öneri No", "Tarih", "Bölüm / Unvan", "İlgili Kullanım / Alan", "Öneri",
             "Beklenen Fayda", "Değerlendiren Unvan", "Yanıt Tarihi", "Yanıt Süresi (gün)",
             "Karar", "Fırsat / Eylem No", "Durum"],
            [["ÖN-01", "", "Üretim Operatörü", "Kompresör odası",
              "ÖRNEK — Öğle arasında basınçlı hava ana vanasının kapatılması",
              "Boşta çalışma elektrik tüketimi azalır", "", "", "", "", "", ""]],
            genislikler=[11, 13, 20, 20, 32, 24, 20, 13, 14, 14, 16, 12],
            listeler={"Karar": ["Kabul edildi", "Ertelendi", "Uygulanamaz"],
                      "Durum": DURUM},
            formuller={
                "Yanıt Süresi (gün)": (
                    '=IF(OR([Tarih]{r}="",[Yanıt Tarihi]{r}=""),"",'
                    'IF(AND(ISNUMBER([Tarih]{r}),ISNUMBER([Yanıt Tarihi]{r})),'
                    '[Yanıt Tarihi]{r}-[Tarih]{r},"EKSİK"))'
                ),
            },
            durum_sutunu="Durum",
            bos_satir=50)
    return k.kaydet(yol)


# ---------------------------------------------------------------- baglam
def baglam(bilgi, yol):
    k = _kayit(bilgi, "baglam")
    k.bilgi_sayfasi(
        aciklama=("ISO 50001 Madde 4.1 ve 4.2: enerji performansını ve EnYS'yi etkileyen "
                  "iç-dış konular ile ilgili tarafların ihtiyaç ve beklentileri. Amd 1:2024 "
                  "gereği iklim değişikliğinin ilgili bir konu olup olmadığına gerekçeli karar verilir."),
        kullanim_notu=("Yılda en az bir kez ve YGG öncesi gözden geçirilir. İlgili taraflardan "
                       "yasal veya diğer şart niteliği taşıyan beklentiler Yasal Şartlar listesine aktarılır."))
    k.sayfa("İç Dış Konular",
            ["No", "İç / Dış", "Başlık", "Konu", "İlgili mi? (Karar)",
             "Karar Gerekçesi ve EnYS'ye Etkisi", "İlgili Risk / Fırsat No", "Son Gözden Geçirme"],
            [
                ["K-01", "Dış", "İklim değişikliği",
                 "ÖRNEK — Sıcaklık artışı ve soğutma enerji yükünün yükselmesi", "",
                 "İklim değişikliğinin kuruluş için ilgili olup olmadığı gerekçesiyle yazılır", "", ""],
                ["K-02", "Dış", "Enerji fiyatı ve arzı",
                 "ÖRNEK — Elektrik ve doğal gaz tarife artışı", "",
                 "Birim enerji maliyeti artar; yatırım geri ödeme süreleri kısalır", "", ""],
            ],
            genislikler=[8, 10, 22, 32, 16, 36, 18, 16],
            listeler={"İç / Dış": ["İç", "Dış"],
                      "Başlık": ["İklim değişikliği", "Enerji fiyatı ve arzı", "Yasal ve düzenleyici",
                                 "Teknoloji ve ekipman", "Pazar ve müşteri",
                                 "İç: altyapı ve ölçüm", "İç: yetkinlik ve kültür", "İç: bütçe ve yatırım"],
                      "İlgili mi? (Karar)": EVET_HAYIR},
            bos_satir=30)
    k.sayfa("İlgili Taraflar",
            ["No", "İlgili Taraf", "İç / Dış", "İhtiyaç ve Beklentiler",
             "Yasal veya Diğer Şart mı?", "Karşılama Yöntemi", "İletişim Kanalı"],
            [
                ["T-01", "ÖRNEK — Enerji ve Tabii Kaynaklar Bakanlığı", "Dış",
                 "Yıllık enerji tüketim bildirimi, enerji yöneticisi ve etüt yükümlülüğü", "Evet",
                 "Yasal şartlar listesi ve yıllık bildirim takibi", "Bakanlık portalı ve resmi yazı"],
                ["T-02", "ÖRNEK — Müşteriler", "Dış",
                 "Ürün enerji yoğunluğu bilgisi ve verimlilik beklentisi", "Hayır",
                 "Sözleşme incelemesi ve gösterge paylaşımı", "Satış birimi"],
            ],
            genislikler=[8, 30, 10, 34, 18, 28, 24],
            listeler={"İç / Dış": ["İç", "Dış"], "Yasal veya Diğer Şart mı?": EVET_HAYIR},
            bos_satir=25)
    return k.kaydet(yol)


# ---------------------------------------------------------------- satinalma
def satinalma(bilgi, yol):
    k = _kayit(bilgi, "satinalma")
    k.bilgi_sayfasi(
        aciklama=("ISO 50001 Madde 8.3: önemli enerji kullanımlarını etkileyen ürün, ekipman "
                  "ve hizmet tekliflerinin kullanım ömrü boyunca enerji maliyetiyle karşılaştırılması "
                  "ve enerji alımı şartlarının kaydı."),
        kullanim_notu=("Aynı Alım No altındaki teklifler toplam ömür boyu maliyete göre "
                       "sıralanır. Önemli kullanımı etkileyen alımda değerlendirme ölçütünün "
                       "tedarikçiye bildirildiği tarih ve yer yazılır."))
    sat_ornek = [
        ["AL-01", "ÖRNEK — 75 kW vidalı kompresör", "Teklif A", "Evet",
         "", "", "", "", "", "", "", "", "", ""],
    ]
    sat_bos = 60
    sat_son = ILK_VERI + len(sat_ornek) + sat_bos - 1
    alim_r = f"$[Alım No]${ILK_VERI}:$[Alım No]${sat_son}"
    mal_r = f"$[Toplam Maliyet (TL)]${ILK_VERI}:$[Toplam Maliyet (TL)]${sat_son}"
    k.sayfa("Teklif Karşılaştırması",
            ["Alım No", "Ürün / Hizmet", "Teklif", "Önemli Kullanımı Etkiler mi?",
             "Fiyat (TL)", "Yıllık Tüketim (kWh)", "Birim Enerji Fiyatı (TL/kWh)",
             "Kullanım Ömrü (yıl)", "Ömür Boyu Enerji (TL)", "Yıllık Bakım (TL)",
             "Toplam Maliyet (TL)", "Sıra", "Tedarikçiye Bildirim Tarihi ve Yeri", "Karar"],
            sat_ornek,
            genislikler=[10, 24, 14, 16, 13, 16, 16, 14, 18, 14, 18, 8, 24, 13],
            listeler={"Önemli Kullanımı Etkiler mi?": EVET_HAYIR,
                      "Karar": ["Seçildi", "Seçilmedi", "İnceleniyor"]},
            formuller={
                "Ömür Boyu Enerji (TL)": (
                    '=IF(AND([Yıllık Tüketim (kWh)]{r}="",[Birim Enerji Fiyatı (TL/kWh)]{r}="",'
                    '[Kullanım Ömrü (yıl)]{r}=""),"",'
                    'IF(AND(ISNUMBER([Yıllık Tüketim (kWh)]{r}),ISNUMBER([Birim Enerji Fiyatı (TL/kWh)]{r}),'
                    'ISNUMBER([Kullanım Ömrü (yıl)]{r})),'
                    '[Yıllık Tüketim (kWh)]{r}*[Birim Enerji Fiyatı (TL/kWh)]{r}*[Kullanım Ömrü (yıl)]{r},"EKSİK"))'
                ),
                "Toplam Maliyet (TL)": (
                    '=IF(AND([Fiyat (TL)]{r}="",[Ömür Boyu Enerji (TL)]{r}=""),"",'
                    'IF(AND(ISNUMBER([Fiyat (TL)]{r}),ISNUMBER([Ömür Boyu Enerji (TL)]{r}),ISNUMBER([Kullanım Ömrü (yıl)]{r})),'
                    '[Fiyat (TL)]{r}+[Ömür Boyu Enerji (TL)]{r}+'
                    'IF(ISNUMBER([Yıllık Bakım (TL)]{r}),[Yıllık Bakım (TL)]{r},0)*[Kullanım Ömrü (yıl)]{r},"EKSİK"))'
                ),
                "Sıra": (
                    '=IF(OR([Alım No]{r}="",NOT(ISNUMBER([Toplam Maliyet (TL)]{r}))),"",'
                    f'1+COUNTIFS({alim_r},[Alım No]{{r}},{mal_r},"<"&[Toplam Maliyet (TL)]{{r}}))'
                ),
            },
            bos_satir=sat_bos,
            notlar={
                "Sıra": "Aynı Alım No içinde en düşük toplam maliyet 1. sırayı alır.",
                "Tedarikçiye Bildirim Tarihi ve Yeri": "Enerji ölçütünün teklif isteme yazısı veya e-postada bildirildiği tarih ve yer.",
            })

    k.sayfa("Enerji Alımı",
            ["Enerji Türü", "Tedarikçi", "Miktar", "Kalite Şartı",
             "Süreklilik Şartı", "Sözleşme Bitiş Tarihi", "Kalan Gün", "Not"],
            [["ÖRNEK — Elektrik", "Tedarik şirketi", "Yıllık kWh sözleşme miktarı",
              "Gerilim ve güç faktörü sınırları", "Kesinti bildirimi ve yedek besleme şartı", "", "", ""]],
            genislikler=[18, 22, 22, 26, 28, 16, 11, 24],
            formuller={
                "Kalan Gün": (
                    '=IF(NOT(ISNUMBER([Sözleşme Bitiş Tarihi]{r})),"",'
                    '[Sözleşme Bitiş Tarihi]{r}-TODAY())'
                ),
            },
            bos_satir=20)
    _tarih_bicimi(k, "Enerji Alımı", ["Sözleşme Bitiş Tarihi"])
    _sayi_bicimi(k, "Teklif Karşılaştırması",
                 "Fiyat (TL)|Yıllık Tüketim (kWh)|Ömür Boyu Enerji (TL)|Yıllık Bakım (TL)|Toplam Maliyet (TL)")
    return k.kaydet(yol)


# ---------------------------------------------------------------- veriplani
def veriplani(bilgi, yol):
    k = _kayit(bilgi, "veriplani")
    k.bilgi_sayfasi(
        aciklama=("ISO 50001 Madde 6.6: enerji tüketimi, önemli enerji kullanımları, "
                  "ilgili değişkenler, statik faktörler ve eylem planı sonuçları için "
                  "hangi verinin nereden, hangi sıklıkla ve hangi doğrulukla toplanacağı."),
        kullanim_notu=("Ölçüm eksiği olan tüketimler için 'Planlanan İyileştirme' sütununa "
                       "alt sayaç veya izleme işi yazılır. Plan yılda bir gözden geçirilir."))
    k.sayfa("Veri Toplama Planı",
            ["Ne Ölçülecek", "İlgili Kullanım", "Kaynak / Sayaç", "Birim", "Sıklık",
             "Sorumlu", "Kayıt Yeri", "Doğruluk Gereği", "Eksikse Ne Yapılır",
             "Planlanan İyileştirme"],
            [
                ["ÖRNEK — Tesis toplam elektrik tüketimi", "Tesis geneli", "Ana elektrik sayacı ve fatura",
                 "kWh", "Aylık", "Enerji Yöneticisi", "Enerji Veri Kaydı", "Dağıtım şirketi mühürlü sayaç",
                 "Sayaç endeksi fatura gelene kadar elle okunur", "Uzaktan okuma modülü eklenmesi"],
                ["ÖRNEK — Aylık üretim miktarı", "Ana üretim hattı", "Üretim raporu",
                 "ton", "Aylık", "Üretim Sorumlusu", "Enerji Veri Kaydı", "Kantar kalibrasyonu geçerli",
                 "Vardiya föylerinden toplanır ve not düşülür", "Otomatik aktarım"],
            ],
            genislikler=[26, 20, 22, 10, 12, 18, 18, 22, 26, 26],
            listeler={"Sıklık": ["Anlık", "Günlük", "Haftalık", "Aylık", "Üç aylık", "Yıllık"]},
            bos_satir=40)
    return k.kaydet(yol)


# ---------------------------------------------------------------- eylem
def eylem(bilgi, yol):
    k = _kayit(bilgi, "eylem")
    k.bilgi_sayfasi(
        aciklama=("ISO 50001 Madde 6.2: enerji amaç ve hedeflerine ulaşmak için planlanan "
                  "eylemler, kaynaklar, sorumlular, terminler, beklenen tasarruf ve sonuçların "
                  "doğrulama yöntemi."),
        kullanim_notu=("Her eylemin tasarruf doğrulama yöntemi (alt sayaç ölçümü, fatura "
                       "karşılaştırması gibi) önceden yazılır. Tamamlanan işte doğrulama "
                       "verisi boşsa Uyarı sütunu 'DOĞRULAMA EKSİK' gösterir."))
    k.sayfa("Eylem Planı",
            ["No", "Hedef / Gösterge", "Yapılacak İş", "İlgili Kullanım", "Sorumlu",
             "Kaynak (TL)", "Başlangıç", "Termin", "Beklenen Tasarruf (kWh)",
             "Doğrulama Yöntemi", "Gerçekleşen Tasarruf (kWh)", "Gerçekleşme (%)",
             "Durum", "Uyarı"],
            [["E-01", "G-01", "ÖRNEK — Kompresör hava kaçaklarının giderilmesi",
              "Basınçlı hava kompresörleri", "Bakım Sorumlusu", "", "", "", "",
              "Kompresör alt sayacı 3 aylık karşılaştırma", "", "", "", ""]],
            genislikler=[8, 16, 28, 22, 18, 13, 13, 13, 18, 26, 18, 14, 13, 17],
            listeler={"Durum": ["Açık", "Devam", "Tamamlandı", "Ertelendi", "İptal"]},
            formuller={
                "Gerçekleşme (%)": (
                    '=IF(OR(NOT(ISNUMBER([Beklenen Tasarruf (kWh)]{r})),'
                    'NOT(ISNUMBER([Gerçekleşen Tasarruf (kWh)]{r})),'
                    '[Beklenen Tasarruf (kWh)]{r}<=0),"",'
                    '[Gerçekleşen Tasarruf (kWh)]{r}/[Beklenen Tasarruf (kWh)]{r}*100)'
                ),
                "Uyarı": (
                    '=IF(AND([No]{r}="",[Yapılacak İş]{r}="",[Termin]{r}="",[Durum]{r}=""),"",'
                    'IF(AND([Durum]{r}="Tamamlandı",OR(TRIM([Doğrulama Yöntemi]{r})="",'
                    'NOT(ISNUMBER([Gerçekleşen Tasarruf (kWh)]{r})))),"DOĞRULAMA EKSİK",'
                    'IF(AND([Durum]{r}<>"Tamamlandı",[Durum]{r}<>"İptal",'
                    'ISNUMBER([Termin]{r}),[Termin]{r}<TODAY()),"GECİKTİ","")))'
                ),
            },
            durum_sutunu="Durum",
            bos_satir=40)
    _tarih_bicimi(k, "Eylem Planı", ["Başlangıç", "Termin"])
    k.ozet_sayfasi("Özet", "Eylem Planı", "Durum", ["Açık", "Devam", "Tamamlandı", "Ertelendi", "İptal"])
    _sayi_bicimi(k, "Eylem Planı", "Kaynak (TL)|Beklenen Tasarruf (kWh)|Gerçekleşen Tasarruf (kWh)", "Gerçekleşme (%)")
    return k.kaydet(yol)


# ---------------------------------------------------------------- dof
def dof(bilgi, yol):
    k = _kayit(bilgi, "dof")
    k.bilgi_sayfasi(
        aciklama=("ISO 50001 Madde 10.1: uygunsuzluk ve düzeltici faaliyet takibi. Enerji "
                  "tüketimindeki açıklanamayan sapma önce sapma formuyla incelenir; sistem "
                  "eksiği bulunursa buraya uygunsuzluk olarak açılır."),
        kullanim_notu=("Etkinlik doğrulaması kapanıştan sonra 1-3 ay içinde yapılır."))
    k.sayfa("DÖF",
            ["DÖF No", "Açılış Tarihi", "Kaynak", "Uygunsuzluk Tanımı", "Düzeltme",
             "Kök Neden", "Benzer Uygunsuzluk Var mı?", "Düzeltici Faaliyet",
             "Sorumlu", "Termin", "Kapanış Tarihi", "Etkinlik Doğrulama",
             "Doküman Güncellendi mi?", "Durum"],
            [],
            listeler={"Kaynak": ["İç tetkik", "Dış tetkik", "Uygunluk değerlendirmesi",
                                 "Sapma incelemesi", "İzleme-ölçme sonucu", "YGG",
                                 "Çalışan önerisi"],
                      "Benzer Uygunsuzluk Var mı?": EVET_HAYIR,
                      "Etkinlik Doğrulama": ["Etkin", "Etkin değil", "Bekliyor"],
                      "Doküman Güncellendi mi?": EVET_HAYIR,
                      "Durum": DURUM},
            durum_sutunu="Durum",
            bos_satir=60)
    return k.kaydet(yol)


# ---------------------------------------------------------------- dokuman
def dokuman(bilgi, yol):
    k = _kayit(bilgi, "dokuman")
    k.bilgi_sayfasi(
        aciklama=("ISO 50001 Madde 7.5: iç ve dış kaynaklı dokümanların ana listesi "
                  "(dış kaynaklı: mevzuat, enerji etüdü raporu, ekipman kataloğu, "
                  "kalibrasyon sertifikaları ve meteoroloji verileri)."),
        kullanim_notu="Kodu olmayan yol gösterici dosyalar bu listeye yazılmaz.")
    k.sayfa("İç Kaynaklı",
            ["Doküman Kodu", "Doküman Adı", "Tür", "Sahibi", "Yürürlük Tarihi",
             "Revizyon No", "Revizyon Tarihi", "Son Gözden Geçirme", "Dağıtım",
             "Saklama Süresi", "Durum"],
            [],
            listeler={"Durum": ["Taslak", "Yürürlükte", "Revizyonda", "İptal"]},
            bos_satir=80)
    k.sayfa("Dış Kaynaklı",
            ["No", "Doküman / Standart / Mevzuat / Rapor", "Kaynak", "Sürüm / Tarih",
             "Güncellik Kontrolü", "Bulunduğu Yer"],
            [],
            bos_satir=30)
    return k.kaydet(yol)


# ---------------------------------------------------------------- egitim
def egitim(bilgi, yol):
    k = _kayit(bilgi, "egitim")
    k.bilgi_sayfasi(
        aciklama=("ISO 50001 Madde 7.2 ve 7.3: enerji performansını ve önemli enerji "
                  "kullanımlarını etkileyen roller (dış bakım firması dahil) için yetkinlik "
                  "matrisi ve yıllık eğitim planı."),
        kullanim_notu=("Gerçekleşen eğitim katılımı katılım formlarına işlenir; plan satırları "
                       "gerçekleşmemiş eğitim için 'Tamamlandı' olarak doldurulmaz."))
    k.sayfa("Yetkinlik Matrisi",
            ["Rol / Görev", "Önemli Kullanım / Sorumluluk", "Dış Firma mı?",
             "Gerekli Yetkinlik", "Gerekli Eğitim", "Tekrar Sıklığı (ay)",
             "Etkinlik Değerlendirme Yöntemi"],
            [["ÖRNEK — Bakım Teknisyeni", "Basınçlı hava ve kazan işletimi", "Hayır",
              "Ayar değeri kontrolü, kaçak tespiti ve kapatma kuralları",
              "Önemli enerji kullanımları işletme ve bakım eğitimi", 12, "Saha gözlemi"]],
            listeler={"Dış Firma mı?": EVET_HAYIR},
            bos_satir=25)
    k.sayfa("Yıllık Plan",
            ["Eğitim Konusu", "Hedef Grup (rol)", "Eğitimci", "Süre (saat)"] + AYLAR + ["Durum"],
            [],
            listeler={**{a: ["P", "G", ""] for a in AYLAR},
                      "Durum": ["Planlandı", "Tamamlandı", "Ertelendi"]},
            durum_sutunu="Durum",
            bos_satir=25)
    return k.kaydet(yol)


# ---------------------------------------------------------------- tetkik
def tetkik(bilgi, yol):
    k = _kayit(bilgi, "tetkik")
    k.bilgi_sayfasi(
        aciklama=("ISO 50001 Madde 9.2: iç tetkik programı. Hem sistem şartlarına uygunluk "
                  "hem enerji performansının iyileşip iyileşmediği incelenir. Tetkikçi kendi "
                  "işini tetkik etmez; enerji etüdü iç tetkikin yerine geçmez."),
        kullanim_notu=("Tüm maddeler, önemli enerji kullanımı alanları ve veri toplama işi "
                       "yılda en az bir kez tetkik edilir."))
    maddeler = [
        "4 Bağlam, ilgili taraflar ve kapsam",
        "5 Liderlik, politika ve enerji yönetim ekibi",
        "6.1 Risk ve fırsatlar",
        "6.2 Hedefler ve enerji eylem planları",
        "6.3 Enerji gözden geçirmesi ve önemli kullanımlar",
        "6.4–6.5 Göstergeler ve referans çizgisi",
        "6.6 Enerji verisi toplama planı ve ölçüm cihazları",
        "7 Destek, yetkinlik, farkındalık ve iletişim",
        "8.1 Önemli kullanımların işletilmesi ve bakımı",
        "8.2–8.3 Enerji etkin tasarım ve satın alma",
        "9.1.1 Performans izleme ve sapma incelemesi",
        "9.1.2 Uygunluk değerlendirmesi",
        "9.3 Yönetimin gözden geçirmesi",
        "10 Uygunsuzluk, DÖF ve sürekli iyileştirme",
        "Saha: önemli enerji kullanımı alanları ve sayaçlar",
    ]
    k.sayfa("Program",
            ["Madde / Süreç / Alan", "Bölüm", "Tetkikçi"] + AYLAR + ["Rapor No", "Bulgu Sayısı"],
            [[m, "", ""] + [""] * 14 for m in maddeler],
            listeler={a: ["P", "G", ""] for a in AYLAR},
            bos_satir=5)
    return k.kaydet(yol)


URETICI = {
    "gozden": gozden,
    "gosterge": gosterge,
    "veri": veri,
    "cihaz": cihaz,
    "isletme": isletme,
    "yasal": yasal,
    "riskfirsat": riskfirsat,
    "oneri": oneri,
    "satinalma": satinalma,
    "veriplani": veriplani,
    "eylem": eylem,
    "tetkik": tetkik,
    "baglam": baglam,
    "dof": dof,
    "dokuman": dokuman,
    "egitim": egitim,
    "hedef": kpi_takip.uretec,
}


def _utf8_konsol() -> None:
    for akis in (sys.stdout, sys.stderr):
        if hasattr(akis, "reconfigure"):
            try:
                akis.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


class _ArgParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        print(f"HATA: {message}", file=sys.stderr)
        raise SystemExit(1)


def main():
    _utf8_konsol()
    ap = _ArgParser()
    ap.add_argument("--kurulus", default="")
    ap.add_argument("--profil", default=None, help="proje_profili.json dosya yolu")
    ap.add_argument("--cikti", required=True)
    ap.add_argument("--tarih", default="")
    ap.add_argument("--hazirlayan", default="")
    ap.add_argument("--onaylayan", default="")
    ap.add_argument("--esik", type=float, default=VARSAYILAN_ESIK,
                    help="önemli enerji kullanımı birikimli pay eşiği (1–100; varsayılan: 80)")
    ap.add_argument("--onek", default=VARSAYILAN_ONEK)
    ap.add_argument("--kodlar", default="{}", help='JSON: {"gozden": "ENR-LS-01", ...}')
    ap.add_argument("--hangi", default="", help="virgüllü anahtar listesi; boşsa hepsi")
    ap.add_argument("--sade", action="store_true", help="mikro kuruluş: yardımcı kayıtları atla")
    a = ap.parse_args()

    try:
        kurulus, sade, profil = hafiza.uretec_kimligi(a.kurulus, a.profil, a.sade)
    except ValueError as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        raise SystemExit(1)

    try:
        esik = _esik_dogrula(a.esik)
    except ValueError as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        raise SystemExit(2)

    try:
        kodlar = json.loads(a.kodlar)
        if not isinstance(kodlar, dict):
            raise ValueError("--kodlar JSON nesnesi olmalı")
    except (json.JSONDecodeError, ValueError) as exc:
        print(f"HATA: Geçersiz --kodlar: {exc}", file=sys.stderr)
        raise SystemExit(1)

    bilgi = dict(kurulus=kurulus, tarih=a.tarih, hazirlayan=a.hazirlayan, onaylayan=a.onaylayan,
                 esik=esik, onek=a.onek, kodlar=kodlar, standart=STANDART)
    secim = [x.strip() for x in a.hangi.split(",") if x.strip()] or list(URETICI)
    if sade:
        secim = [x for x in secim if x not in SADE_DISI or hafiza.planli_mi(profil, _kod(bilgi, x))]
    try:
        bilgi.update(hafiza.uretec_ek_bilgi(profil, a.profil))
    except ValueError as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        raise SystemExit(1)
    bilgi["politika_kodu"] = _politika_kodu(profil, a.onek)
    os.makedirs(a.cikti, exist_ok=True)
    for anahtar in secim:
        if anahtar not in URETICI:
            print(f"  ! bilinmeyen: {anahtar}")
            continue
        guvenli_uret(URETICI[anahtar], bilgi, _dosya(bilgi, anahtar, a.cikti))


if __name__ == "__main__":
    main()
