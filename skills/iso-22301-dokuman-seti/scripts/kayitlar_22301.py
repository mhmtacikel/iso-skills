#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
kayitlar_22301.py — ISYS'nin tekrar eden Excel kayitlarini uretir.

En degerlisi BIA: zaman dilimlerine gore etki, MTPD/RTO/RPO/MBCO, bagimliliklar
ve RTO<MTPD tutarlilik kontrolu formulle kurulu gelir. Bu kontrol elle yapildiginda
en sik atlanan seydir ve denetimde ilk yakalanandir.

Kullanim:
    python3 kayitlar_22301.py --kurulus "ACME A.S." --cikti "/yol/03_Analiz" \\
        --tarih 2026-08-11 --hangi bia,risk,strateji,kaynak,tatbikat,iletisim,hedef,dof,dokuman,yetkinlik,zincir
"""

from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hafiza  # noqa: E402
import kpi_takip  # noqa: E402
import ys_risk  # noqa: E402
from ys_xlsx import YSKayit, dosya_adi, guvenli_uret, kayit_ek  # noqa: E402

STANDART = "TS EN ISO 22301 (ISO 22301:2019)"

KAYNAK_BASLIKLARI = [
    "İnsan (personel, yetkinlik)",
    "Bilgi ve veri",
    "Fiziksel altyapı (bina, alan)",
    "Ekipman ve sarf malzemeleri",
    "Bilgi ve iletişim teknolojisi sistemleri",
    "Ulaşım ve lojistik",
    "Finans",
    "Ortaklar ve tedarikçiler",
]

ZAMAN_DILIMLERI = ["0-4 saat", "4-24 saat", "1-3 gün", "3-7 gün", "7+ gün"]
ETKI_SEVIYELERI = ["Önemsiz", "Düşük", "Orta", "Yüksek", "Kritik"]


def _kayit(bilgi: dict, ad: str, kod: str) -> YSKayit:
    return YSKayit(kurulus=bilgi.get("kurulus", "[KURULUŞ]"), ad=ad, kod=kod,
                   standart=STANDART, sistem="İSYS",
                   revizyon=bilgi.get("revizyon", "00"), tarih=bilgi.get("tarih", ""),
                   gizlilik=bilgi.get("gizlilik", "İç Kullanım"),
                   hazirlayan=bilgi.get("hazirlayan", ""), onaylayan=bilgi.get("onaylayan", ""),
                   sahip_rol=bilgi.get("sahip_rol", ""),
                   saklama_suresi=bilgi.get("saklama_suresi", ""),
                   durum=bilgi.get("durum", "Taslak"),
                   **kayit_ek(bilgi))


# ----------------------------------------------------------------------- BIA
def bia(bilgi: dict, cikti: str, ornek_satirlar: list[dict] | None = None) -> str:
    """ornek_satirlar: {baslik: deger} sozlukleri."""
    k = _kayit(bilgi, "İş Etki Analizi (BIA)", bilgi.get("kod_bia", "YS-İS-FR-02"))
    k.bilgi_sayfasi(
        aciklama=("Madde 8.2.2 kapsamındaki kayıt. Bir faaliyet durursa etkisinin saatler ve günler geçtikçe nasıl "
                  "büyüdüğünü, faaliyetin ne kadar sürede yeniden başlaması gerektiğini ve nelere bağlı olduğunu "
                  "gösterir."),
        kullanim_notu=("Süreç sahibi doldurur, onaylı hâli stratejiye ve plana esas olur. Yılda en az bir kez ve "
                       "organizasyon, sistem veya tedarikçi değişince güncellenir. Soldaki sütunlar basılır; "
                       "bağımlılıklar sağdaki sütunlarda ve Faaliyet Kartı sayfasındadır."))
    sutunlar = [("FA No", 8), ("Faaliyet", 30), ("Süreç No", 9), ("Süreç Sahibi", 17), *((f"Etki {z}", 10) for z in ZAMAN_DILIMLERI),
                ("Baskın Etki Türü", 14), ("MTPD (saat)", 9), ("RTO (saat)", 9), ("RTO Kontrolü", 14), ("RPO (saat)", 9),
                ("MBCO / Asgari Çıktı", 28), ("Öncelik", 10),
                ("Uyarı", 34), ("Sahip Birim", 18), ("Bağımlı Personel/Rol", 26), ("Bağımlı Sistemler", 28),
                ("Bağımlı Veri", 24), ("Bağımlı Tedarikçiler", 26), ("Lokasyon", 16), ("Bağımlı Diğer Faaliyetler", 26),
                ("Zirve Dönem", 18), ("Mevcut Kurtarma Yeteneği (saat)", 18), ("Boşluk (saat)", 11),
                ("Değerlendirme Tarihi", 13), ("Onay", 12), ("Onay Tarihi", 12), ("Sonraki Gözden Geçirme", 13)]
    bas = [b for b, _ in sutunlar]
    sureler = ",".join(f'[{x} (saat)]{{r}}=""' for x in ("MTPD", "RTO", "RPO"))
    k.sayfa("BIA", bas, [[s.get(b, "") for b in bas] for s in ornek_satirlar or []],
            genislikler=[g for _, g in sutunlar],
            listeler={**{f"Etki {z}": ETKI_SEVIYELERI for z in ZAMAN_DILIMLERI},
                      "Baskın Etki Türü": ["Finansal", "Operasyonel", "Yasal/Düzenleyici",
                                            "İtibar", "Müşteri/Hizmet", "Personel güvenliği"],
                      "Öncelik": ["Kritik", "Yüksek", "Orta", "Düşük"], "Onay": ["Onaylandı", "Beklemede"]},
            formuller={
                "RTO Kontrolü": '=IF(OR([MTPD (saat)]{r}="",[RTO (saat)]{r}=""),"",'
                                'IF([RTO (saat)]{r}<[MTPD (saat)]{r},"OK","HATA: RTO ≥ MTPD"))',
                "Boşluk (saat)": '=IF(OR([RTO (saat)]{r}="",'
                                 '[Mevcut Kurtarma Yeteneği (saat)]{r}=""),"",'
                                 'MAX(0,[Mevcut Kurtarma Yeteneği (saat)]{r}-[RTO (saat)]{r}))',
                "Uyarı": ys_risk.uyari_formulu("FA No", [
                    (f"OR({sureler})", "MTPD, RTO veya RPO yazılmamış."),
                    ('AND([RTO (saat)]{r}<>"",[MBCO / Asgari Çıktı]{r}="")', "Asgari çıktı yazılmamış."),
                    ('N([Boşluk (saat)]{r})>0', "Bugünkü yetenek hedefe yetmiyor; strateji gerekir."),
                    ('AND([Onay]{r}="Onaylandı",[Onay Tarihi]{r}="")', "Onay tarihi yok.")]),
            },
            durum_sutunu="RTO Kontrolü", bos_satir=60,
            notlar={"FA No": "Faaliyet numarası: FA-01. Risk, strateji ve plan bu numarayla bağlanır.",
                    "MTPD (saat)": "Faaliyetin durmasının kabul edilemez hâle geldiği süre. İş tarafı belirler.",
                    "RTO (saat)": "Faaliyetin yeniden başlaması için hedeflenen süre. MTPD'den kısa olur.",
                    "RPO (saat)": "Kabul edilebilir azami veri kaybı. RTO'dan bağımsızdır.",
                    "MBCO / Asgari Çıktı": "Kesinti sırasında sürdürülmesi gereken asgari hizmet seviyesi.",
                    "Zirve Dönem": "Kesintinin en pahalıya patlayacağı dönem (ay sonu, sezon, kampanya).",
                    "Onay": "Süreleri üst yönetim onaylar. Onaysız süre stratejiye ve plana girmez.",
                    "Bağımlı Diğer Faaliyetler": "Bağımlı olunan faaliyetin RTO'su bu faaliyetinkinden kısa olmalıdır."})
    tarihler = ["Değerlendirme Tarihi", "Onay Tarihi", "Sonraki Gözden Geçirme"]
    ys_risk.sutun_bicimi(k, "BIA", tarihler, [f"{x} (saat)" for x in ("MTPD", "RTO", "RPO")])
    k.baski_alani("BIA", "Öncelik")
    k.sayfa("Etki Kriterleri",
            ["Etki Seviyesi", "Finansal", "Operasyonel", "Yasal/Düzenleyici", "İtibar", "Müşteri/Hizmet"],
            [[s, "[DOLDURULACAK]", "[DOLDURULACAK]", "[DOLDURULACAK]",
              "[DOLDURULACAK]", "[DOLDURULACAK]"] for s in ETKI_SEVIYELERI],
            genislikler=[16, 30, 30, 30, 30, 30],
            notlar={"Etki Seviyesi": "Kuruluşun kendi tutarları yazılır. Örnek: 'Kritik' küçük bir firmada 200.000 "
                                     "TL, büyük bir firmada 20 milyon TL olabilir."})
    ys_risk.risk_karti(k, "BIA", tarihler=tarihler, ad="Faaliyet Kartı")
    k.ozet_sayfasi("Özet", "BIA", "Öncelik", ["Kritik", "Yüksek", "Orta", "Düşük"])
    return k.kaydet(cikti)


# ----------------------------------------------------------------------- risk
KESINTI_ETKISI = ["Kesinti MTPD süresini aşar veya can güvenliği tehlikeye girer",
                  "RTO aşılır, kesinti MTPD süresine yaklaşır; yasal süre veya önemli müşteri kaybedilir",
                  "RTO aşılır, asgari hizmet (MBCO) elle veya yedekle sürdürülür",
                  "Kesinti RTO içinde giderilir, hizmet kısa süre aksar", "Faaliyet durmaz, aksama dışarıdan fark edilmez"]


def risk(bilgi: dict, cikti: str, ornek_satirlar: list[dict] | None = None) -> str:
    """ornek_satirlar: {baslik: deger} sozlukleri."""
    k = _kayit(bilgi, "Süreklilik Risk Değerlendirmesi", bilgi.get("kod_risk", "YS-İS-FR-03"))
    k.bilgi_sayfasi(
        aciklama=("Madde 8.2.3 kapsamındaki kayıt. Öncelikli faaliyetleri durdurabilecek olayları, seviyelerini ve "
                  "alınacak önlemleri gösterir. Etki, iş etki analizindeki MTPD ve RTO süreleriyle ölçülür."),
        kullanim_notu=("İş etki analizi değişince ve gerçek bir kesintiden sonra güncellenir. Her öncelikli faaliyet "
                       "en az bir risk satırına bağlanır. Soldaki sütunlar basılır; ayrıntı sağda ve Risk Kartı "
                       "sayfasındadır."))
    ys_risk.risk_sayfasi(
        k, "Risk Envanteri", {"Kesinti Etkisi": KESINTI_ETKISI}, satirlar=ornek_satirlar or [],
        sag=[("Strateji No", 11, None)], kontrol="Planlanan Önlemler",
        notlar={"Risk Senaryosu": "Neden, ne kadar süren kesinti ve sonuç tek cümlede. Örnek: fidye yazılımı üretim "
                                  "veritabanını 48 saat kapatır ve sipariş sevkiyatı durur.",
                "Kaynak No": "İş etki analizindeki faaliyet numarası (FA-01). Birden çoksa virgülle ayrılır.",
                "Strateji No": "Riski azaltan süreklilik stratejisi. Strateji tablosundaki numara yazılır."})
    return k.kaydet(cikti)


# -------------------------------------------------------------------- strateji
def strateji(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Süreklilik Stratejisi ve Boşluk Analizi", bilgi.get("kod_str", "YS-İS-FR-05"))
    k.bilgi_sayfasi(
        aciklama="Madde 8.3.2 ve 8.3.3 gereği strateji belirleme ve seçimi.",
        kullanim_notu="Her öncelikli faaliyet için en az bir strateji satırı bulunmalıdır.")
    k.sayfa("Strateji ve Boşluk",
            ["Strateji No", "FA No", "Faaliyet", "RTO Hedefi (saat)",
             "Mevcut Yetenek (saat)", "Boşluk (saat)", "Strateji Kategorisi",
             "Değerlendirilen Seçenekler", "Seçilen Strateji", "Seçim Gerekçesi",
             "Tahmini Maliyet", "Uygulama Sorumlusu", "Termin",
             "Uygulama Durumu", "Doğrulama Yöntemi", "İlgili Plan"],
            [], genislikler=[11, 15, 34, 15, 16, 13, 22, 40, 34, 40, 15, 18, 12, 15, 30, 24],
            listeler={"Strateji Kategorisi": ["Personel", "Lokasyon", "Teknoloji", "Veri",
                                               "Tedarikçi", "Finans", "Süreç"],
                      "Uygulama Durumu": ["Planlandı", "Devam", "Uygulandı", "Ertelendi"]},
            formuller={"Boşluk (saat)": '=IF(OR([RTO Hedefi (saat)]{r}="",'
                                        '[Mevcut Yetenek (saat)]{r}=""),"",'
                                        'MAX(0,[Mevcut Yetenek (saat)]{r}-[RTO Hedefi (saat)]{r}))'},
            durum_sutunu="Uygulama Durumu", bos_satir=40,
            notlar={"Değerlendirilen Seçenekler": "Seçilmeyen seçenekler de nedeniyle yazılır (Madde 8.3.2).",
                    "Boşluk (saat)": "Otomatik: Mevcut yetenek − RTO hedefi. Pozitifse strateji zorunludur."})
    return k.kaydet(cikti)


# --------------------------------------------------------------------- kaynak
def kaynak(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Kaynak Gereksinimleri Tablosu", bilgi.get("kod_kay", "YS-İS-FR-06"))
    k.bilgi_sayfasi(
        aciklama=("Madde 8.3.4 gereği kaynak gereksinimleri. Standart sekiz kaynak "
                  "başlığını açıkça sayar; her başlık için satır bulunmalıdır."),
        kullanim_notu="Boş bırakılan başlık için 'uygulanabilir değil' ve gerekçe yazılmalıdır.")
    satirlar = [[b, "", "", "", "", "", "", ""] for b in KAYNAK_BASLIKLARI]
    k.sayfa("Kaynak Gereksinimleri",
            ["Kaynak Başlığı (8.3.4)", "FA No", "Normal İhtiyaç",
             "Kesinti Sırasında İhtiyaç", "Mevcut Durum", "Boşluk", "Aksiyon",
             "Sorumlu", "Termin", "Durum"],
            [r + ["", ""] for r in satirlar],
            genislikler=[36, 15, 30, 32, 28, 26, 34, 18, 12, 12],
            listeler={"Durum": ["Açık", "Devam", "Tamamlandı"]},
            durum_sutunu="Durum", bos_satir=30,
            notlar={"Kaynak Başlığı (8.3.4)": "Sekiz başlığın tamamı ele alınmalıdır: insan; bilgi ve veri; "
                                               "fiziksel altyapı; ekipman ve sarf; BİT sistemleri; ulaşım ve "
                                               "lojistik; finans; ortaklar ve tedarikçiler."})
    return k.kaydet(cikti)


# ------------------------------------------------------------------- tatbikat
def tatbikat(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Yıllık Tatbikat (Alıştırma) Programı", bilgi.get("kod_tat", "YS-İS-PN-04"))
    k.bilgi_sayfasi(
        aciklama="Madde 8.5 gereği tatbikat programı ve sonuçları.",
        kullanim_notu=("'Başarı Kriteri' sütununa ölçülebilir bir sonuç yazılır. Örnek: sipariş sistemi yedekten 4 "
                       "saat içinde açılır. 'Tatbikat yapıldı' bir sonuç değildir."))
    k.sayfa("Tatbikat Programı",
            ["Tatbikat No", "Tür", "Senaryo", "Kapsanan Plan / Faaliyet",
             "Doğrulanacak Hedef", "Başarı Kriteri", "Katılımcılar", "Gözlemci",
             "Planlanan Tarih", "Gerçekleşen Tarih", "Sonuç (kritere göre)",
             "Tespit Edilen Boşluklar", "Açılan DÖF No", "Rapor No", "Durum"],
            [], genislikler=[11, 20, 40, 30, 34, 34, 26, 18, 15, 15, 26, 40, 14, 12, 12],
            listeler={"Tür": ["Masa başı (tabletop)", "Çağrı ağacı testi",
                              "Teknik kurtarma testi", "Simülasyon", "Tam ölçekli"],
                      "Sonuç (kritere göre)": ["Başarılı", "Kısmen başarılı", "Başarısız"],
                      "Durum": ["Planlandı", "Devam", "Tamamlandı", "Ertelendi"]},
            durum_sutunu="Durum", bos_satir=25,
            notlar={"Başarı Kriteri": "Ölçülebilir olmalı: 'RTO 4 saat hedefine ulaşıldı' gibi.",
                    "Tür": "Yıl içinde en az iki farklı tür uygulanması beklenir."})
    k.sayfa("Değerlendirme (8.6)",
            ["Sıra", "Değerlendirme Konusu", "Tarih", "Yöntem", "Bulgular",
             "Güncelleme Gerekti mi", "Aksiyon", "Sorumlu", "Termin", "Durum"],
            [[i + 1, konu, "", "", "", "", "", "", "", ""] for i, konu in enumerate([
                "Planların güncelliği (organizasyon/sistem/tedarikçi değişiklikleri)",
                "İletişim listelerinin güncelliği",
                "BIA'daki MTPD/RTO/RPO değerlerinin geçerliliği",
                "Tatbikat bulgularının kapatılma durumu",
                "Gerçek kesinti yaşandıysa planların performansı",
                "Kaynak gereksinimlerinin karşılanma durumu",
            ])],
            genislikler=[7, 52, 13, 22, 40, 20, 34, 18, 12, 12],
            listeler={"Güncelleme Gerekti mi": ["Evet", "Hayır"],
                      "Durum": ["Açık", "Devam", "Tamamlandı"]},
            durum_sutunu="Durum", bos_satir=10)
    return k.kaydet(cikti)


# -------------------------------------------------------------------- iletisim
def iletisim(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Acil Durum İletişim Listesi ve Çağrı Ağacı",
               bilgi.get("kod_ilt", "YS-İS-FR-09"))
    k.bilgi_sayfasi(
        aciklama="Madde 8.4.3 gereği uyarı ve iletişim kayıtları.",
        kullanim_notu=("Telefon ve görev bilgileri çabuk değişir; liste üç ayda bir doğrulanır ve 'Son Doğrulama' "
                       "sütunu güncellenir. Alternatif iletişim kanalı sütununa, ana kanal çalışmadığında nasıl "
                       "ulaşılacağı yazılır."))
    k.sayfa("Çağrı Ağacı",
            ["Sıra", "Rol / Görev", "Ad Soyad", "Birim", "Birincil Telefon",
             "Alternatif Telefon", "E-posta", "Alternatif İletişim Kanalı",
             "Kimi Arayacak", "Kim Tarafından Aranacak", "Yedek Kişi",
             "Yedeğin Telefonu", "Son Doğrulama Tarihi"],
            [], genislikler=[7, 26, 22, 18, 17, 17, 26, 26, 26, 26, 22, 17, 17],
            bos_satir=40)
    k.sayfa("Dış İlgili Taraflar",
            ["Sıra", "Taraf", "Kategori", "İlgili Kişi", "Telefon", "E-posta",
             "Hangi Durumda İletişim", "Kim İletişim Kuracak", "Bildirim Süresi",
             "Kullanılacak Şablon", "Son Doğrulama"],
            [["", "", "Yetkili merci", "", "", "", "", "", "", "", ""],
             ["", "", "Müşteri", "", "", "", "", "", "", "", ""],
             ["", "", "Tedarikçi", "", "", "", "", "", "", "", ""],
             ["", "", "Medya", "", "", "", "", "", "", "", ""],
             ["", "", "Sigorta", "", "", "", "", "", "", "", ""]],
            genislikler=[7, 28, 18, 22, 17, 26, 34, 22, 15, 26, 15],
            listeler={"Kategori": ["Yetkili merci", "Müşteri", "Tedarikçi", "Medya",
                                    "Sigorta", "Hissedar", "Kamu", "Diğer"]},
            bos_satir=30)
    return k.kaydet(cikti)


# ------------------------------------------------------------------- ortak set
def dof(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Uygunsuzluk ve Düzeltici Faaliyet Takip Formu",
               bilgi.get("kod_dof", "YS-FR-04"))
    k.bilgi_sayfasi(aciklama="Madde 10.1 kapsamındaki kayıt.",
                    kullanim_notu="Kök neden, benzer uygunsuzluk taraması ve etkinlik doğrulaması zorunludur.")
    k.sayfa("DÖF Takip",
            ["DÖF No", "Tespit Tarihi", "Kaynak", "Uygunsuzluk Tanımı", "İlgili Madde",
             "Sınıf", "Acil Düzeltme", "Kök Neden Analizi (yöntem + sonuç)",
             "Benzer Uygunsuzluk Taraması", "Düzeltici Faaliyet", "Sorumlu", "Termin",
             "Tamamlanma", "Etkinlik Doğrulama Yöntemi", "Doğrulama Tarihi",
             "Doğrulayan", "İSYS Değişikliği Gerekti mi", "Durum"],
            [], genislikler=[10, 13, 22, 44, 14, 12, 34, 44, 30, 44, 16, 12, 14, 34, 16, 16, 24, 12],
            listeler={"Kaynak": ["İç tetkik", "Dış tetkik", "Tatbikat", "Gerçek kesinti",
                                  "YGG", "İzleme/ölçme", "8.6 değerlendirmesi", "Diğer"],
                      "Sınıf": ["Majör", "Minör", "Gözlem"],
                      "İSYS Değişikliği Gerekti mi": ["Evet", "Hayır"],
                      "Durum": ["Açık", "Devam", "Kapalı"]},
            durum_sutunu="Durum", bos_satir=40)
    k.ozet_sayfasi("Özet", "DÖF Takip", "Durum", ["Açık", "Devam", "Kapalı"])
    return k.kaydet(cikti)


def dokuman_listesi(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Doküman Ana Listesi", bilgi.get("kod_dok", "YS-FR-05"))
    k.bilgi_sayfasi(aciklama="Madde 7.5.3 gereği dokümante bilgilerin kontrol listesi.")
    k.sayfa("İç Dokümanlar",
            ["Doküman No", "Doküman Adı", "Tip", "Revizyon", "Yayın Tarihi",
             "Son Revizyon", "Hazırlayan", "Onaylayan", "Dağıtım / Erişim",
             "Gizlilik", "Saklama Süresi", "Ortam", "İlgili Madde", "Durum"],
            [], genislikler=[13, 44, 10, 10, 13, 14, 18, 18, 24, 13, 14, 12, 20, 12],
            listeler={"Tip": ["El Kitabı", "Politika", "Prosedür", "Plan", "Form", "Liste", "Rapor"],
                      "Gizlilik": k.secenek("siniflandirma", ["Açık", "İç Kullanım", "Gizli"]),
                      "Ortam": ["Elektronik", "Basılı", "Her ikisi"],
                      "Durum": ["Yürürlükte", "Taslak", "Yürürlükten kalktı"]},
            durum_sutunu="Durum", bos_satir=40,
            notlar={"Ortam": "Planın basılı bir kopyası da bulunur; sistemler çöktüğünde elektronik kopya açılamaz."})
    k.sayfa("Dış Kaynaklı Dokümanlar",
            ["Sıra", "Doküman Adı", "Kaynak", "Sürüm / Tarih", "Neden Gerekli",
             "Erişim Yeri", "Sorumlu", "Güncellik Kontrolü"],
            [["1", "TS EN ISO 22301", "TSE", "2019", "Yönetim sistemi gerekliliği",
              "[DOLDURULACAK]", "İSYS Yöneticisi", "Yıllık"]],
            genislikler=[7, 40, 24, 16, 30, 26, 18, 18], bos_satir=20)
    return k.kaydet(cikti)


def yetkinlik(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Yetkinlik ve Eğitim Matrisi", bilgi.get("kod_yet", "YS-FR-01"))
    k.bilgi_sayfasi(aciklama="Madde 7.2 ve 7.3 kapsamındaki kayıt.",
                    kullanim_notu="Kesinti anındaki rol bilgisi ayrı sütunda izlenir (7.3).")
    k.sayfa("Yetkinlik Matrisi",
            ["Sıra", "Rol / Unvan", "Kişi", "İSYS'deki Görevi", "Kesinti Anındaki Rolü",
             "Gerekli Yetkinlik", "Yetkinlik Kanıtı", "Mevcut Durum", "Boşluk",
             "Planlanan Eğitim", "Termin", "Tamamlanma", "Etkinlik Değerlendirmesi",
             "Rol Kartı Teslim", "Sonraki Tazeleme"],
            [], genislikler=[7, 22, 20, 26, 30, 30, 34, 14, 24, 28, 12, 14, 30, 15, 16],
            listeler={"Mevcut Durum": ["Yeterli", "Kısmen", "Yetersiz"],
                      "Rol Kartı Teslim": ["Evet", "Hayır"]},
            bos_satir=40)
    return k.kaydet(cikti)


def zincir_kontrolu(bilgi: dict, cikti: str) -> str:
    """22301'e ozgu: BIA -> RTO -> strateji -> kaynak -> plan zincirinin kapali olup
    olmadigini gosterir. Denetcinin yapacagi testi kullanici onceden yapmis olur."""
    k = _kayit(bilgi, "BIA-Strateji-Plan Zincir Kontrolü",
               bilgi.get("kod_zin", "YS-İS-FR-16"))
    k.bilgi_sayfasi(
        aciklama=("Denetçi öncelikli bir faaliyet seçer ve iş etki analizinden plana kadar bütün kayıtlarına bakar. "
                  "Bu tablo aynı kontrolü denetimden önce yapmanızı sağlar."),
        kullanim_notu="'Zincir Durumu' EKSİK ise satırda hangi kaydın olmadığına bakın ve o kaydı tamamlayın.")
    k.sayfa("Zincir Kontrolü",
            ["FA No", "Faaliyet", "MTPD", "RTO", "BIA'da var mı",
             "Risk değerlendirmesinde var mı", "Strateji tanımlı mı", "Kaynak planlanmış mı",
             "Plan içinde ele alınmış mı", "Tatbikat edilmiş mi", "Zincir Durumu", "Eksik Halka", "Aksiyon"],
            [], genislikler=[11, 36, 10, 10, 15, 26, 18, 20, 24, 18, 14, 26, 34],
            listeler={x: ["Evet", "Hayır", "Kısmen"] for x in
                      ["BIA'da var mı", "Risk değerlendirmesinde var mı", "Strateji tanımlı mı",
                       "Kaynak planlanmış mı", "Plan içinde ele alınmış mı", "Tatbikat edilmiş mi"]},
            formuller={"Zincir Durumu":
                       '=IF(COUNTIF([BIA\'da var mı]{r}:[Tatbikat edilmiş mi]{r},"Evet")=6,"OK",'
                       'IF(COUNTBLANK([BIA\'da var mı]{r}:[Tatbikat edilmiş mi]{r})=6,"","EKSİK"))'},
            bos_satir=50,
            notlar={"Zincir Durumu": "Altı halkanın tamamı 'Evet' ise OK. Aksi hâlde eksik halkayı yazın."})
    return k.kaydet(cikti)


URETICILER = {
    "bia": (bia, "YS-İS-FR-02 İş Etki Analizi (BIA).xlsx"),
    "risk": (risk, "YS-İS-FR-03 Süreklilik Risk Değerlendirmesi.xlsx"),
    "strateji": (strateji, "YS-İS-FR-05 Strateji ve Boşluk Analizi.xlsx"),
    "kaynak": (kaynak, "YS-İS-FR-06 Kaynak Gereksinimleri.xlsx"),
    "tatbikat": (tatbikat, "YS-İS-PN-04 Yıllık Tatbikat Programı.xlsx"),
    "iletisim": (iletisim, "YS-İS-FR-09 Acil Durum İletişim Listesi.xlsx"),
    "hedef": (kpi_takip.uretec, f"{kpi_takip.KOD} {kpi_takip.AD}.xlsx"),
    "dof": (dof, "YS-FR-04 DÖF Takip Formu.xlsx"),
    "dokuman": (dokuman_listesi, "YS-FR-05 Doküman Ana Listesi.xlsx"),
    "yetkinlik": (yetkinlik, "YS-FR-01 Yetkinlik ve Eğitim Matrisi.xlsx"),
    "zincir": (zincir_kontrolu, "YS-İS-FR-16 Zincir Kontrolü.xlsx"),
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


def main() -> None:
    _utf8_konsol()
    ap = _ArgParser(description="ISYS Excel kayitlarini uretir.")
    ap.add_argument("--kurulus", default="")
    ap.add_argument("--profil", default=None, help="proje_profili.json dosya yolu")
    ap.add_argument("--cikti", required=True)
    ap.add_argument("--tarih", default="")
    ap.add_argument("--revizyon", default="00")
    ap.add_argument("--hazirlayan", default="")
    ap.add_argument("--onaylayan", default="")
    ap.add_argument("--hangi", default=",".join(URETICILER))
    ap.add_argument("--sade", action="store_true", help="Sadelestirilmis set modu")
    a = ap.parse_args()

    try:
        kurulus, sade, profil = hafiza.uretec_kimligi(a.kurulus, a.profil, a.sade)
    except ValueError as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        raise SystemExit(1)

    bilgi = dict(kurulus=kurulus, tarih=a.tarih, revizyon=a.revizyon,
                 hazirlayan=a.hazirlayan, onaylayan=a.onaylayan, sade=sade)
    try:
        bilgi.update(hafiza.uretec_ek_bilgi(profil, a.profil))
    except ValueError as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        raise SystemExit(1)
    os.makedirs(a.cikti, exist_ok=True)
    for ad in [x.strip() for x in a.hangi.split(",") if x.strip()]:
        if ad not in URETICILER:
            print(f"  ! bilinmeyen: {ad}"); continue
        fn, dosya = URETICILER[ad]
        guvenli_uret(fn, bilgi, os.path.join(a.cikti, dosya_adi(dosya, bilgi.get("dil", "tr"))))


if __name__ == "__main__":
    main()
