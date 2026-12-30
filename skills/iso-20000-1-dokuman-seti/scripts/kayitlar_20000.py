#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
kayitlar_20000.py — HYYS'nin tekrar eden Excel kayitlarini uretir.

Bu standartta en degerli iki cikti: hizmet katalogu (zincirin basi) ve
SLA-OLA-UC hizalama tablosu (celiskileri gorunur kilar). Ikisi de elle
kuruldugunda tutarsiz cikar; burada iskelet ve kontrol formulleri hazir gelir.

Kullanim:
    python3 kayitlar_20000.py --kurulus "ACME A.S." --cikti "/yol/03_Katalog" \\
        --tarih 2026-08-11 --hangi katalog,sla,hizalama,cmdb,risk,olay,problem,degisiklik,\\
surum,kapasite,tedarikci,hedef,iyilestirme,dof,zincir,dokuman,yetkinlik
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

STANDART = "TS ISO/IEC 20000-1 (ISO/IEC 20000-1:2018)"
ONCELIKLER = ["P1", "P2", "P3", "P4"]


def _kayit(bilgi: dict, ad: str, kod: str) -> YSKayit:
    return YSKayit(kurulus=bilgi.get("kurulus", "[KURULUŞ]"), ad=ad, kod=kod,
                   standart=STANDART, sistem="HYYS",
                   revizyon=bilgi.get("revizyon", "00"), tarih=bilgi.get("tarih", ""),
                   gizlilik=bilgi.get("gizlilik", "İç Kullanım"),
                   hazirlayan=bilgi.get("hazirlayan", ""), onaylayan=bilgi.get("onaylayan", ""),
                   sahip_rol=bilgi.get("sahip_rol", ""),
                   saklama_suresi=bilgi.get("saklama_suresi", ""),
                   durum=bilgi.get("durum", "Taslak"),
                   **kayit_ek(bilgi))


# -------------------------------------------------------------------- katalog
def katalog(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Hizmet Kataloğu", bilgi.get("kod_kat", "YS-HY-LS-01"))
    k.bilgi_sayfasi(
        aciklama=("Hizmet kataloğu (Madde 8.2.4). Diğer kayıtlar bu listeye bağlanır: her hizmetin bir hizmet "
                  "seviyesi anlaşması (SLA), her SLA hedefinin de bir ölçüm kaynağı olur."),
        kullanim_notu=("Açıklama, müşterinin kullandığı sözcüklerle yazılır; teknik bileşenin değil hizmetin adı "
                       "yazılır. Liste altı ayda bir gözden geçirilir."))
    k.sayfa("Hizmet Kataloğu",
            ["HZ No", "Hizmet Adı", "Süreç No", "Kategori", "Açıklama (müşteri dili)",
             "Hedef Kullanıcı Grubu", "Hizmet Sahibi", "Teknik Sahip",
             "Bağımlı KÖ'ler", "Bağımlı Hizmetler", "Tedarikçi Bağımlılığı",
             "Hizmet Saatleri", "Destek Saatleri", "İlgili SLA", "Kritiklik",
             "Ücretlendirme", "Devreye Alma Tarihi", "Durum", "Son Gözden Geçirme"],
            [], genislikler=[9, 30, 10, 18, 46, 24, 20, 20, 28, 24, 26, 18, 18, 16, 12, 20, 16, 12, 16],
            listeler={"Kritiklik": ["Kritik", "Yüksek", "Orta", "Düşük"],
                      "Durum": ["Aktif", "Planlanan", "Emekliye ayrılıyor", "Kapalı"],
                      "Kategori": ["Altyapı", "Uygulama", "İletişim", "Son kullanıcı desteği",
                                    "Güvenlik", "Veri/Raporlama", "Diğer"]},
            durum_sutunu="Durum", bos_satir=40,
            notlar={"HZ No": "Hizmet numarası: HZ-01. Hizmet seviyesi, zincir ve risk kayıtları bu numarayla bağlanır.",
                    "Açıklama (müşteri dili)": "'Exchange Server kümesi' bir hizmet değildir; "
                                                "'Kurumsal E-posta ve Takvim' hizmettir.",
                    "Kritiklik": "SLA seviyesini ve süreklilik önceliğini belirler. Boş bırakılamaz."})
    k.ozet_sayfasi("Özet", "Hizmet Kataloğu", "Kritiklik", ["Kritik", "Yüksek", "Orta", "Düşük"])
    return k.kaydet(cikti)


# ------------------------------------------------------------------------ SLA
def sla(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "SLA Kayıt Listesi ve Hedef Tablosu", bilgi.get("kod_sla", "YS-HY-LS-04"))
    k.bilgi_sayfasi(
        aciklama="Madde 8.3.3 gereği hizmet seviyesi anlaşmaları ve hedefleri.",
        kullanim_notu=("Her hedef beş bileşeni taşımalıdır: metrik, eşik, ölçüm dönemi, "
                       "ölçüm kaynağı, istisna. Biri eksikse hedef ölçülemez ve bulgu üretir."))
    k.sayfa("SLA Listesi",
            ["SLA No", "SLA Adı", "Müşteri / Taraf", "Kapsanan Hizmetler",
             "Hizmet Saatleri", "Yürürlük Başlangıcı", "Yürürlük Bitişi",
             "Gözden Geçirme Sıklığı", "Son Gözden Geçirme", "İmza Durumu",
             "SLA Sahibi", "Yükseltme (Escalation) Yolu", "Durum"],
            [], genislikler=[10, 30, 24, 34, 18, 17, 15, 18, 16, 14, 18, 34, 12],
            listeler={"İmza Durumu": ["İmzalı", "Taslak", "Yenilenecek"],
                      "Gözden Geçirme Sıklığı": ["Üç aylık", "Altı aylık", "Yıllık"],
                      "Durum": ["Aktif", "Taslak", "Sona erdi"]},
            durum_sutunu="Durum", bos_satir=20)
    k.sayfa("Hedefler",
            ["Hedef No", "SLA No", "HZ No", "Hedef Adı", "Metrik", "Eşik",
             "Ölçüm Dönemi", "Ölçüm Kaynağı", "İstisnalar", "Sorumlu",
             "Raporlama Sıklığı", "İlgili OLA/UC", "Son Dönem Gerçekleşen",
             "Uyum Durumu", "İhlal Nedeni / Aksiyon"],
            [], genislikler=[10, 10, 12, 30, 26, 14, 15, 30, 34, 18, 16, 20, 18, 14, 40],
            listeler={"Ölçüm Dönemi": ["Günlük", "Haftalık", "Aylık", "Üç aylık"],
                      "Uyum Durumu": ["Uygun", "İhlal", "Ölçülmedi"]},
            durum_sutunu="Uyum Durumu", bos_satir=50,
            notlar={"Eşik": "Sayısal olmalı: '≥ %99,5', '≤ 4 saat'. 'Yüksek' bir eşik değildir.",
                    "Ölçüm Kaynağı": "Ölçümün alındığı sistem ve rapor adı. Denetçi kanıtı buradan ister.",
                    "İstisnalar": "Planlı bakım pencereleri gibi hariç tutulan durumlar."})
    k.sayfa("Öncelik Matrisi",
            ["Etki \\ Aciliyet", "Yüksek", "Orta", "Düşük"],
            [["Yüksek (tüm kullanıcılar / kritik hizmet)", "P1", "P2", "P3"],
             ["Orta (birim / önemli hizmet)", "P2", "P3", "P4"],
             ["Düşük (tek kullanıcı / yardımcı hizmet)", "P3", "P4", "P4"]],
            genislikler=[44, 14, 14, 14])
    k.sayfa("Öncelik Hedefleri",
            ["Öncelik", "İlk Müdahale Hedefi", "Çözüm Hedefi", "Bilgilendirme Sıklığı",
             "Yükseltme Süresi", "Kapsanan Saatler"],
            [[p, "[DOLDURULACAK]", "[DOLDURULACAK]", "[DOLDURULACAK]",
              "[DOLDURULACAK]", "[DOLDURULACAK]"] for p in ONCELIKLER],
            genislikler=[12, 24, 20, 24, 20, 22],
            notlar={"Öncelik": "Bu tablodaki hedefler SLA belgesindeki hedeflerin aynısıdır."})
    return k.kaydet(cikti)


# ------------------------------------------------------------------- hizalama
def hizalama(bilgi: dict, cikti: str) -> str:
    """SLA-OLA-UC celiski taramasi. Bu standarda ozgu, denetimde cok ise yarar."""
    k = _kayit(bilgi, "SLA / OLA / UC Hizalama Tablosu", bilgi.get("kod_hiz", "YS-HY-LS-08"))
    k.bilgi_sayfasi(
        aciklama=("Müşteriye verilen söz (SLA) ile iç birim anlaşmaları (OLA) ve "
                  "tedarikçi sözleşmeleri (UC) arasındaki tutarlılığı gösterir."),
        kullanim_notu=("'Hizalama Kontrolü' formüldür. OLA veya UC süresi SLA süresinden uzunsa ÇELİŞKİ yazar. Örnek:"
                       " müşteriye 4 saat söz verilmiş, tedarikçi 8 saatte dönüyor. Çelişki, SLA imzalanmadan önce "
                       "giderilir."))
    k.sayfa("Hizalama",
            ["Sıra", "HZ No", "Hedef", "Öncelik", "SLA Süresi (saat)",
             "OLA Sahibi (iç birim)", "OLA Süresi (saat)", "UC / Tedarikçi",
             "UC Süresi (saat)", "Toplam İç+Dış (saat)", "Hizalama Kontrolü",
             "Tampon (saat)", "Not / Aksiyon"],
            [], genislikler=[7, 12, 30, 10, 16, 24, 17, 26, 15, 19, 18, 13, 40],
            listeler={"Öncelik": ONCELIKLER},
            formuller={
                "Toplam İç+Dış (saat)":
                    '=IF(OR(COUNT([OLA Süresi (saat)]{r},[UC Süresi (saat)]{r})=0,'
                    'AND([OLA Sahibi (iç birim)]{r}<>"",[OLA Süresi (saat)]{r}=""),'
                    'AND([UC / Tedarikçi]{r}<>"",[UC Süresi (saat)]{r}="")),"",'
                    'N([OLA Süresi (saat)]{r})+N([UC Süresi (saat)]{r}))',
                "Hizalama Kontrolü":
                    '=IF(COUNT([SLA Süresi (saat)]{r},[OLA Süresi (saat)]{r},[UC Süresi (saat)]{r})=0,"",'
                    'IF(OR([SLA Süresi (saat)]{r}="",[Toplam İç+Dış (saat)]{r}=""),"EKSİK",'
                    'IF([Toplam İç+Dış (saat)]{r}<=[SLA Süresi (saat)]{r},"OK","ÇELİŞKİ")))',
                "Tampon (saat)":
                    '=IF(OR([SLA Süresi (saat)]{r}="",[Toplam İç+Dış (saat)]{r}=""),"",'
                    '[SLA Süresi (saat)]{r}-[Toplam İç+Dış (saat)]{r})',
            },
            bos_satir=40,
            notlar={"Hizalama Kontrolü": "OK = iç ve dış süreler SLA'ya sığıyor. "
                                          "ÇELİŞKİ = SLA tutulamaz, sözleşme veya hedef düzeltilmeli. "
                                          "EKSİK = sahibi yazılmış ama süresi girilmemiş."})
    return k.kaydet(cikti)


# ----------------------------------------------------------------------- CMDB
# Tip, neyi kapsar, ornek, ayrica yazilan bilgi (8.2.6: oge tipleri tanimlanir, hizmetler de oge sayilir)
KO_TIPLERI = [
    ("Hizmet", "Hizmet kataloğundaki her hizmet", "Çevrim içi eğitim hizmeti", "Hizmet kataloğundaki numara"),
    ("Donanım", "Hizmeti çalıştıran fiziksel cihaz", "Sunucu, dizüstü bilgisayar", "Seri numarası, garanti bitişi"),
    ("Yazılım", "Kurulan veya geliştirilen uygulama", "Eğitim uygulaması, işletim sistemi", "Sürüm"),
    ("Ağ", "Cihazları ve sistemleri bağlayan öğe", "Güvenlik duvarı, internet hattı", "Bağladığı yerler"),
    ("Veritabanı", "Hizmetin verisini tutan sistem", "Müşteri veritabanı", "Sürüm, yedekleme sıklığı"),
    ("Bulut hizmeti", "Sağlayıcıdan kiralanan altyapı veya uygulama", "Sanal sunucu, e-posta hizmeti", "Tedarikçi, veri merkezi yeri"),
    ("Dokümantasyon", "Hizmeti işletmek için gereken belge", "Kurulum talimatı, sözleşme", "Doküman kodu ve revizyonu"),
    ("Lisans", "Yazılımı kullanma hakkı", "Yıllık kullanıcı lisansı", "Kullanıcı sayısı, bitiş tarihi"),
    ("Diğer", "Yukarıdaki tiplere uymayan öğe", "Alan adı, elektronik sertifika", "Bitiş tarihi")]


def cmdb(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Konfigürasyon Öğeleri (CMDB)", bilgi.get("kod_cmdb", "YS-HY-LS-03"))
    k.bilgi_sayfasi(
        aciklama="Madde 8.2.6 gereği konfigürasyon bilgisi.",
        kullanim_notu=("'Son Doğrulama Tarihi' ve 'Doğrulayan' sütunları, kayıtların gerçekle karşılaştırıldığını "
                       "gösterir (Madde 8.2.6). Kritik yapılandırma öğeleri üç ayda bir doğrulanır."))
    k.sayfa("CMDB",
            ["KÖ No", "KÖ Adı", "Tanım", "Tip", "Kategori", "Sahip", "Durum", "Sürüm",
             "Lokasyon / Ortam", "İlişkili Hizmet(ler)", "Üst KÖ", "Alt KÖ'ler",
             "Bağımlılıklar", "Tedarikçi", "Garanti / Destek Bitiş",
             "Son Değişiklik No", "Son Doğrulama Tarihi", "Doğrulayan", "Doğrulama Sonucu"],
            [], genislikler=[11, 30, 34, 16, 18, 18, 12, 12, 22, 28, 14, 22, 28, 20, 18, 16, 17, 16, 18],
            listeler={"Tip": [t for t, *_ in KO_TIPLERI],
                      "Durum": ["Aktif", "Stokta", "Bakımda", "Emekli", "Planlanan"],
                      "Doğrulama Sonucu": ["Doğru", "Düzeltildi", "Doğrulanmadı"]},
            durum_sutunu="Durum", bos_satir=60,
            notlar={"Tanım": "Öğe nedir ve hizmette ne işe yarar? Tek cümle yeterlidir.",
                    "İlişkili Hizmet(ler)": "Hizmet kataloğundaki numara (HZ-01). Birden çoksa virgülle ayrılır.",
                    "Tip": "Tiplerin ne anlama geldiği KÖ Tipleri sayfasındadır."})
    k.sayfa("KÖ Tipleri", ["Tip", "Neyi Kapsar", "Örnek", "Ayrıca Yazılan Bilgi"], [list(t) for t in KO_TIPLERI],
            genislikler=[18, 52, 40, 46], bos_satir=5,
            notlar={"Tip": "Kuruluş kullanmadığı tipi siler, eksik tipi ekler. Hizmetler de öğe olarak yazılır."})
    return k.kaydet(cikti)


# ----------------------------------------------------------------------- risk
HIZMETE_ETKI = ["Hizmet uzun süre verilemez; müşteri sözleşmeyi bitirir veya can güvenliği tehlikeye girer",
                "SLA hedefi tutmaz; ceza ödenir veya yazılı müşteri şikâyeti gelir",
                "SLA hedefi zorlanır, birden çok kullanıcı grubu etkilenir", "Kısa aksama olur, SLA hedefi tutar",
                "Kullanıcı aksamayı fark etmez"]


def risk(bilgi: dict, cikti: str, ornek_satirlar: list[dict] | None = None) -> str:
    """ornek_satirlar: {baslik: deger} sozlukleri."""
    k = _kayit(bilgi, "Hizmet Riski Envanteri ve Risk İşleme Planı", bilgi.get("kod_risk", "YS-HY-FR-16"))
    k.bilgi_sayfasi(
        aciklama=("Madde 6.1 kapsamındaki kayıt. Hizmetlerin verilmesini veya SLA hedeflerini bozabilecek olayları, "
                  "seviyelerini ve alınacak önlemleri gösterir."),
        kullanim_notu=("Yılda en az bir kez, yeni veya değişen hizmetten önce ve büyük olaydan sonra güncellenir. "
                       "Soldaki sütunlar basılır; ayrıntı sağda ve Risk Kartı sayfasındadır."))
    ys_risk.risk_sayfasi(
        k, "Risk Envanteri", {"Hizmete Etki": HIZMETE_ETKI}, satirlar=ornek_satirlar or [],
        orta=[("Risk Konusu", 13, ["Kuruluş", "Hizmet gereksinimi", "Dış taraf"])],
        sag=[("Müşteriye Etkisi", 32, None), ("İlgili KÖ", 14, None)], kontrol="Planlanan Önlemler",
        notlar={"Kaynak No": "Hizmet kataloğundaki numara (HZ-01). Birden çoksa virgülle ayrılır.",
                "Risk Konusu": "Risk nereden doğuyor? Kuruluş: kendi kadromuz veya kararımız. Hizmet gereksinimi: müşteriye "
                               "verilen söz tutulamaz. Dış taraf: tedarikçi veya iş ortağı.",
                "Müşteriye Etkisi": "Risk gerçekleşirse müşteri ne yaşar? Fırsat ise ne kazanır? Örnek: sınav günü "
                                    "sistem açılmaz, müşteri sınavı erteler. Müşteri etkilenmiyorsa nedeni yazılır.",
                "İlgili KÖ": "Riski taşıyan konfigürasyon öğesinin numarası. Yoksa boş kalır."})
    return k.kaydet(cikti)


# ----------------------------------------------------------------------- olay
def olay(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Olay ve Hizmet Talebi Kayıt Defteri", bilgi.get("kod_olay", "YS-HY-FR-02"))
    k.bilgi_sayfasi(
        aciklama="Madde 8.6.1 (olay) ve 8.6.2 (hizmet talebi) kayıtları.",
        kullanim_notu=("Olay ve talep farklı kayıt türleridir; tür 'Kayıt Tipi' sütununda seçilir ve ölçümleri ayrı "
                       "raporlanır. Büyük olay ayrıca işaretlenir ve kapandıktan sonra incelenir."))
    k.sayfa("Olay ve Talep",
            ["Kayıt No", "Kayıt Tipi", "Açılış Tarihi/Saati", "Kanal", "Bildiren",
             "Etkilenen Hizmet", "Etkilenen KÖ", "Özet", "Etki", "Aciliyet",
             "Öncelik", "Büyük Olay mı", "Atanan Grup", "Atanan Kişi",
             "İlk Müdahale Zamanı", "İlk Müdahale SLA", "Geçici Çözüm",
             "Çözüm Açıklaması", "Kapanış Tarihi/Saati", "Çözüm Süresi (saat)",
             "Çözüm SLA", "İlgili Problem No", "İlgili Değişiklik No",
             "Kullanıcı Memnuniyeti", "Durum"],
            [], genislikler=[11, 14, 18, 14, 20, 24, 20, 44, 10, 11, 10, 13, 18, 18,
                             18, 15, 34, 44, 18, 16, 13, 16, 18, 17, 12],
            listeler={"Kayıt Tipi": ["Olay", "Hizmet Talebi"],
                      "Kanal": ["Servis masası", "E-posta", "Telefon", "Portal", "İzleme sistemi", "Otomatik"],
                      "Etki": ["Yüksek", "Orta", "Düşük"], "Aciliyet": ["Yüksek", "Orta", "Düşük"],
                      "Öncelik": ONCELIKLER, "Büyük Olay mı": ["Evet", "Hayır"],
                      "İlk Müdahale SLA": ["Uygun", "İhlal"], "Çözüm SLA": ["Uygun", "İhlal"],
                      "Durum": ["Açık", "Devam", "Beklemede", "Çözüldü", "Kapalı"]},
            durum_sutunu="Durum", bos_satir=80,
            notlar={"Kayıt Tipi": "Olay = planlanmamış kesinti/kalite düşüşü. "
                                   "Talep = standart, önceden onaylı istek. Metrikleri ayrıdır.",
                    "Büyük Olay mı": "Evet ise olay sonrası inceleme ve problem kaydı açılması beklenir."})
    k.ozet_sayfasi("Özet", "Olay ve Talep", "Öncelik", ONCELIKLER)
    return k.kaydet(cikti)


# -------------------------------------------------------------------- problem
def problem(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Problem Kayıt Defteri ve Bilinen Hatalar",
               bilgi.get("kod_prob", "YS-HY-FR-03"))
    k.bilgi_sayfasi(
        aciklama="Madde 8.6.3 gereği problem yönetimi kayıtları.",
        kullanim_notu=("Problem, bir veya daha çok olayın kök nedenidir. Kök nedeni bulunan ama kalıcı çözümü "
                       "uygulanmayan problem 'Bilinen Hata' sayfasına geçer; hizmet masası geçici çözümü oradan okur."))
    k.sayfa("Problemler",
            ["Problem No", "Açılış Tarihi", "Kaynak", "İlgili Olay No(ları)",
             "Etkilenen Hizmet", "Problem Tanımı", "Öncelik", "Atanan",
             "Analiz Yöntemi", "Kök Neden", "Geçici Çözüm (workaround)",
             "Kalıcı Çözüm", "İlgili Değişiklik No", "Bilinen Hata mı",
             "Kapanış Tarihi", "Tekrar Etti mi", "Durum"],
            [], genislikler=[11, 13, 22, 22, 24, 44, 10, 18, 22, 44, 40, 40, 18, 15, 14, 14, 12],
            listeler={"Kaynak": ["Tekrarlayan olay", "Büyük olay", "Proaktif analiz",
                                  "Trend analizi", "Tedarikçi bildirimi"],
                      "Öncelik": ONCELIKLER,
                      "Analiz Yöntemi": ["5 Neden", "Balık kılçığı (Ishikawa)",
                                          "Hata ağacı", "Kronoloji analizi", "Diğer"],
                      "Bilinen Hata mı": ["Evet", "Hayır"],
                      "Tekrar Etti mi": ["Evet", "Hayır"],
                      "Durum": ["Açık", "Analizde", "Çözüm bekliyor", "Kapalı"]},
            durum_sutunu="Durum", bos_satir=40,
            notlar={"Analiz Yöntemi": "Kullanılan yöntemin adı yazılır. Örnek: 5 Neden. 'Araştırıldı' bir yöntem adı "
                                      "değildir.",
                    "Tekrar Etti mi": "Kapatılan problemin tekrarlaması, kök nedenin "
                                       "yanlış tespit edildiğini gösterir ve DÖF gerektirir."})
    k.sayfa("Bilinen Hatalar",
            ["BH No", "İlgili Problem No", "Etkilenen Hizmet", "Belirti (kullanıcı ne görür)",
             "Kök Neden", "Geçici Çözüm Adımları", "Kalıcı Çözüm Planı",
             "Beklenen Kapanış", "Yayımlandığı Yer", "Son Güncelleme", "Durum"],
            [], genislikler=[10, 16, 24, 44, 40, 50, 40, 16, 24, 15, 12],
            listeler={"Durum": ["Aktif", "Kapalı"]},
            durum_sutunu="Durum", bos_satir=30,
            notlar={"Belirti (kullanıcı ne görür)": "Hizmet masası bu sütunda arama yapar. Kullanıcının söyleyeceği "
                                                    "sözcüklerle yazın. Örnek: e-posta açılmıyor."})
    return k.kaydet(cikti)


# ----------------------------------------------------------------- degisiklik
def degisiklik(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Değişiklik Talep ve CAB Kayıt Defteri", bilgi.get("kod_deg", "YS-HY-FR-05"))
    k.bilgi_sayfasi(
        aciklama="Madde 8.5.1 gereği değişiklik yönetimi kayıtları.",
        kullanim_notu=("Acil değişiklikler için ayrı onay mekanizması standardın açık "
                       "gereğidir. Acil değişiklik oranının yüksekliği (>%10) denetimde "
                       "'plansız çalışma' sorusuna yol açar."))
    k.sayfa("Değişiklikler",
            ["Değişiklik No", "Talep Tarihi", "Talep Eden", "Değişiklik Tipi",
             "Etkilenen Hizmet(ler)", "Etkilenen KÖ'ler", "Değişiklik Özeti",
             "Gerekçe", "Risk Değerlendirmesi", "Etki Değerlendirmesi",
             "Kaynak İhtiyacı", "Test Planı", "Geri Alma (Rollback) Planı",
             "Onay Mercii", "Onay Tarihi", "Planlanan Uygulama", "Uygulayan (ad ve görev)",
             "Gerçekleşen Uygulama", "İlgili Sürüm No", "Sonuç",
             "Uygulama Sonrası Gözden Geçirme", "Başarısızlık Nedeni", "Durum"],
            [], genislikler=[13, 13, 18, 15, 26, 24, 44, 34, 34, 30, 22, 30, 34,
                             18, 14, 17, 22, 17, 15, 14, 34, 34, 12],
            listeler={"Değişiklik Tipi": ["Standart (önceden onaylı)", "Normal", "Acil"],
                      "Onay Mercii": ["CAB", "Süreç sahibi", "Acil CAB", "Otomatik (standart)"],
                      "Sonuç": ["Başarılı", "Kısmen başarılı", "Başarısız", "Geri alındı"],
                      "Durum": ["Talep", "Değerlendirmede", "Onaylandı", "Reddedildi",
                                 "Uygulandı", "Kapalı"]},
            durum_sutunu="Durum", bos_satir=50,
            notlar={"Geri Alma (Rollback) Planı": "Boş bırakılamaz. 'Geri alınamaz' yazılacaksa "
                                                   "gerekçesi ve alternatif kurtarma yolu belirtilmeli.",
                    "Değişiklik Tipi": "Acil değişiklik ayrı onay mekanizmasıyla yönetilir (8.5.1)."})
    k.ozet_sayfasi("Özet", "Değişiklikler", "Sonuç",
                   ["Başarılı", "Kısmen başarılı", "Başarısız", "Geri alındı"])
    return k.kaydet(cikti)


def surum(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Sürüm ve Dağıtım Kayıt Defteri", bilgi.get("kod_sur", "YS-HY-FR-12"))
    k.bilgi_sayfasi(
        aciklama="Madde 8.5.3 gereği sürüm ve dağıtım kayıtları.",
        kullanim_notu="Değişiklik kaydı neyin onaylandığını, sürüm kaydı onaylanan işin canlıya nasıl alındığını "
                      "gösterir. İkisi ayrı tutulur.")
    k.sayfa("Sürümler",
            ["Sürüm No", "Sürüm Adı", "Tip", "İçerdiği Değişiklik No(ları)",
             "Etkilenen Hizmet(ler)", "Paket İçeriği", "Test Ortamı Sonucu",
             "Kabul Kriterleri", "Kabul Eden", "Dağıtım Planı", "Geri Alma Planı",
             "Planlanan Tarih", "Gerçekleşen Tarih", "Dağıtım Sonrası Doğrulama",
             "Sonuç", "Oluşan Olay No(ları)", "Durum"],
            [], genislikler=[11, 26, 14, 24, 26, 40, 30, 34, 18, 34, 34, 15, 15, 34, 14, 20, 12],
            listeler={"Tip": ["Büyük (major)", "Küçük (minor)", "Acil düzeltme (hotfix)"],
                      "Sonuç": ["Başarılı", "Kısmen başarılı", "Geri alındı", "Başarısız"],
                      "Durum": ["Planlanan", "Testte", "Onaylandı", "Dağıtıldı", "Geri alındı"]},
            durum_sutunu="Durum", bos_satir=40,
            notlar={"Oluşan Olay No(ları)": "Dağıtımdan sonra çıkan olayların sayısı veya numarası. Sürümün ne kadar "
                                            "sorunlu olduğunu gösterir."})
    return k.kaydet(cikti)


# -------------------------------------------------------------------- kapasite
def kapasite(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Kapasite Planı ve Trend Tablosu", bilgi.get("kod_kap", "YS-HY-FR-10"))
    k.bilgi_sayfasi(
        aciklama="Madde 8.4.3 gereği kapasite yönetimi kayıtları.",
        kullanim_notu="Disk ve işlemci yanında çalışan sayısı, yetkinlik ve bilgi kaynakları da izlenir.")
    k.sayfa("Kapasite İzleme",
            ["Sıra", "Kaynak / Bileşen", "Kaynak Tipi", "İlgili Hizmet", "Metrik",
             "Birim", "Mevcut Kullanım", "Toplam Kapasite", "Kullanım Oranı",
             "Uyarı Eşiği", "Kritik Eşik", "Eşik Durumu", "Trend (aylık %)",
             "Doluluk Tahmini (ay)", "Planlanan Aksiyon", "Sorumlu", "Termin", "Durum"],
            [], genislikler=[7, 28, 16, 24, 24, 12, 16, 17, 15, 13, 13, 14, 15, 19, 34, 18, 12, 12],
            listeler={"Kaynak Tipi": ["İnsan", "Teknik (donanım)", "Teknik (yazılım/lisans)",
                                       "Ağ/bant genişliği", "Depolama", "Bilgi/veri", "Finansal"],
                      "Durum": ["İzleniyor", "Aksiyon gerekli", "Aksiyon alındı"]},
            formuller={"Kullanım Oranı":
                       '=IF(OR([Mevcut Kullanım]{r}="",[Toplam Kapasite]{r}=""),"",'
                       '[Mevcut Kullanım]{r}/[Toplam Kapasite]{r})',
                       "Eşik Durumu":
                       '=IF([Kullanım Oranı]{r}="","",IF([Kullanım Oranı]{r}>=[Kritik Eşik]{r},'
                       '"KRİTİK",IF([Kullanım Oranı]{r}>=[Uyarı Eşiği]{r},"UYARI","Normal")))'},
            durum_sutunu="Durum", bos_satir=40,
            notlar={"Uyarı Eşiği": "Ondalık girin (0,75 = %75).",
                    "Doluluk Tahmini (ay)": "Kullanım bugünkü hızla artarsa kapasitenin dolacağı tarih (Madde 8.4.3)."})
    return k.kaydet(cikti)


# ------------------------------------------------------------------ tedarikci
def tedarikci(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Tedarikçi ve Dış Proses Envanteri", bilgi.get("kod_ted", "YS-HY-LS-05"))
    k.bilgi_sayfasi(
        aciklama=("Madde 8.3.4 (tedarikçi yönetimi) ve 8.2.3 (diğer taraflarca işletilen "
                  "prosesler) kayıtları."),
        kullanim_notu=("8.2.3 sayfası kapsam kararını doğrudan etkiler: bir proses üzerinde "
                       "yönetişim gösterilemiyorsa ilgili hizmet kapsama alınmamalıdır."))
    k.sayfa("Tedarikçiler",
            ["Sıra", "Tedarikçi", "Sağlanan Hizmet/Ürün", "Kritiklik",
             "HZ No", "Sözleşme No", "Sözleşme Başlangıç", "Bitiş",
             "UC Hedefleri (özet)", "Performans Ölçüm Yöntemi", "Ölçüm Sıklığı",
             "Son Dönem Performansı", "Yaptırım / Teşvik Maddesi",
             "İlişki Sahibi", "Son Gözden Geçirme", "Durum"],
            [], genislikler=[7, 26, 34, 12, 18, 16, 17, 14, 40, 30, 15, 20, 30, 18, 16, 12],
            listeler={"Kritiklik": ["Kritik", "Yüksek", "Orta", "Düşük"],
                      "Ölçüm Sıklığı": ["Aylık", "Üç aylık", "Altı aylık", "Yıllık"],
                      "Durum": ["Aktif", "Yenilenecek", "Sona erdi"]},
            durum_sutunu="Durum", bos_satir=30)
    k.sayfa("Diğer Taraf Prosesleri (8.2.3)",
            ["Sıra", "HYYS Prosesi", "İşleten Taraf", "Sözleşme / Anlaşma",
             "Arayüz Tanımı (sorumluluk sınırı)", "İzleme Yöntemi", "Ölçüm Sıklığı",
             "Performans Hedefi", "Müdahale Mekanizması", "Yönetişim Kanıtı",
             "Sorumlu", "Son Gözden Geçirme"],
            [], genislikler=[7, 28, 24, 24, 44, 30, 15, 30, 34, 30, 18, 16],
            bos_satir=20,
            notlar={"Yönetişim Kanıtı": "HYYS'nin bütününden kuruluş sorumludur; bu sorumluluk tedarikçiye "
                                        "devredilemez. Kuruluş süreci yönettiğini gösteremiyorsa hizmet kapsama "
                                        "alınmaz."})
    return k.kaydet(cikti)


def iyilestirme(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "İyileştirme Kayıt Defteri (CSI Register)",
               bilgi.get("kod_csi", "YS-HY-FR-09"))
    k.bilgi_sayfasi(
        aciklama="Madde 10.2 sürekli iyileştirme kaydı.",
        kullanim_notu="Kaynaklar: tetkik bulguları, problem analizleri, müşteri geri "
                      "bildirimi, SLA ihlalleri, çalışan önerileri.")
    k.sayfa("İyileştirmeler",
            ["Sıra", "Kayıt Tarihi", "Kaynak", "İyileştirme Fikri", "İlgili Hizmet/Süreç",
             "Beklenen Fayda", "Tahmini Efor", "Öncelik Puanı", "Karar",
             "Sahibi", "Termin", "Uygulanma Tarihi", "Ölçülen Sonuç", "Durum"],
            [], genislikler=[7, 13, 24, 44, 24, 34, 15, 14, 14, 18, 12, 15, 34, 12],
            listeler={"Kaynak": ["İç tetkik", "Dış tetkik", "Problem analizi",
                                  "Müşteri geri bildirimi", "SLA ihlali", "YGG",
                                  "Çalışan önerisi", "Trend analizi"],
                      "Karar": ["Kabul", "Ertelendi", "Reddedildi"],
                      "Durum": ["Yeni", "Değerlendirmede", "Planlandı", "Uygulanıyor",
                                 "Tamamlandı", "İptal"]},
            durum_sutunu="Durum", bos_satir=40,
            notlar={"Ölçülen Sonuç": "Beklenen fayda gerçekleşti mi? Ölçülmemiş iyileştirme "
                                      "tamamlanmış sayılmaz."})
    return k.kaydet(cikti)


def dof(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Uygunsuzluk ve Düzeltici Faaliyet Takip Formu",
               bilgi.get("kod_dof", "YS-FR-04"))
    k.bilgi_sayfasi(aciklama="Madde 10.1 kapsamındaki kayıt.")
    k.sayfa("DÖF Takip",
            ["DÖF No", "Tespit Tarihi", "Kaynak", "Uygunsuzluk Tanımı", "İlgili Madde",
             "Sınıf", "Acil Düzeltme", "Kök Neden Analizi (yöntem + sonuç)",
             "Benzer Uygunsuzluk Taraması", "Düzeltici Faaliyet", "Sorumlu", "Termin",
             "Tamamlanma", "Etkinlik Doğrulama Yöntemi", "Doğrulama Tarihi",
             "Doğrulayan", "HYYS Değişikliği Gerekti mi", "Durum"],
            [], genislikler=[10, 13, 22, 44, 14, 12, 34, 44, 30, 44, 16, 12, 14, 34, 16, 16, 24, 12],
            listeler={"Kaynak": ["İç tetkik", "Dış tetkik", "SLA ihlali", "Büyük olay",
                                  "Müşteri şikâyeti", "YGG", "İzleme/ölçme", "Diğer"],
                      "Sınıf": ["Majör", "Minör", "Gözlem"],
                      "HYYS Değişikliği Gerekti mi": ["Evet", "Hayır"],
                      "Durum": ["Açık", "Devam", "Kapalı"]},
            durum_sutunu="Durum", bos_satir=40)
    k.ozet_sayfasi("Özet", "DÖF Takip", "Durum", ["Açık", "Devam", "Kapalı"])
    return k.kaydet(cikti)


def zincir(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Hizmet Zincir Kontrolü", bilgi.get("kod_zin", "YS-HY-FR-15"))
    k.bilgi_sayfasi(
        aciklama=("Denetçi bir hizmet seçip 'hedefi ne, geçen ay tutturdunuz mu, kanıtı "
                  "nerede?' diye sorar. Bu tablo o testi önceden yapar."),
        kullanim_notu="Altı halkanın tamamı 'Evet' olmalıdır.")
    k.sayfa("Zincir Kontrolü",
            ["HZ No", "Hizmet Adı", "Katalogda var mı", "SLA tanımlı mı",
             "OLA/UC hizalı mı", "Ölçüm kaynağı tanımlı mı", "Raporlanıyor mu",
             "CMDB'de KÖ ilişkisi var mı", "Zincir Durumu", "Eksik Halka", "Aksiyon"],
            [], genislikler=[12, 30, 16, 15, 17, 22, 17, 24, 14, 26, 40],
            listeler={x: ["Evet", "Hayır", "Kısmen"] for x in
                      ["Katalogda var mı", "SLA tanımlı mı", "OLA/UC hizalı mı",
                       "Ölçüm kaynağı tanımlı mı", "Raporlanıyor mu",
                       "CMDB'de KÖ ilişkisi var mı"]},
            formuller={"Zincir Durumu":
                       '=IF(COUNTIF([Katalogda var mı]{r}:[CMDB\'de KÖ ilişkisi var mı]{r},'
                       '"Evet")=6,"OK",IF(COUNTBLANK([Katalogda var mı]{r}:'
                       '[CMDB\'de KÖ ilişkisi var mı]{r})=6,"","EKSİK"))'},
            bos_satir=40)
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
            durum_sutunu="Durum", bos_satir=50)
    k.sayfa("Bilgi Varlıkları (7.5.4)",
            ["Sıra", "Bilgi Varlığı", "Tip", "Konum / Sistem", "Sahibi",
             "Hedef Kitle", "Oluşturma Tarihi", "Gözden Geçirme Sıklığı",
             "Son Gözden Geçirme", "Durum"],
            [["1", "Hizmet masası bilgi bankası", "Bilgi bankası", "", "", "", "", "", "", ""],
             ["2", "Bilinen hata veritabanı", "Veritabanı", "", "", "", "", "", "", ""],
             ["3", "Çözüm makaleleri / SSS", "Makale", "", "", "", "", "", "", ""]],
            genislikler=[7, 34, 18, 26, 18, 22, 16, 20, 17, 12],
            listeler={"Durum": ["Güncel", "Gözden geçirilecek", "Eski"]},
            bos_satir=20,
            notlar={"Bilgi Varlığı": "Madde 7.5.4, HYYS bilgisinin nasıl oluşturulduğunu ve gözden geçirildiğini "
                                     "sorar. Bu şart 20000-1'e özgüdür."})
    return k.kaydet(cikti)


def yetkinlik(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Yetkinlik ve Eğitim Matrisi", bilgi.get("kod_yet", "YS-FR-01"))
    k.bilgi_sayfasi(aciklama="Madde 7.2 ve 7.3 kapsamındaki kayıt.")
    k.sayfa("Yetkinlik Matrisi",
            ["Sıra", "Rol / Unvan", "Kişi", "Hizmet Sahipliği", "Süreç Sahipliği",
             "Gerekli Yetkinlik", "Yetkinlik Kanıtı", "Mevcut Durum", "Boşluk",
             "Planlanan Eğitim", "Termin", "Tamamlanma", "Etkinlik Değerlendirmesi",
             "Sonraki Tazeleme"],
            [], genislikler=[7, 22, 20, 26, 26, 30, 34, 14, 24, 28, 12, 14, 30, 16],
            listeler={"Mevcut Durum": ["Yeterli", "Kısmen", "Yetersiz"]},
            bos_satir=40,
            notlar={"Hizmet Sahipliği": "Bir hizmetin uçtan uca performansından sorumluluk.",
                    "Süreç Sahipliği": "Bir sürecin tüm hizmetler genelinde işleyişinden sorumluluk."})
    return k.kaydet(cikti)


URETICILER = {
    "katalog": (katalog, "YS-HY-LS-01 Hizmet Kataloğu.xlsx"),
    "sla": (sla, "YS-HY-LS-04 SLA Kayıt Listesi ve Hedefler.xlsx"),
    "hizalama": (hizalama, "YS-HY-LS-08 SLA-OLA-UC Hizalama.xlsx"),
    "cmdb": (cmdb, "YS-HY-LS-03 Konfigürasyon Öğeleri (CMDB).xlsx"),
    "risk": (risk, "YS-HY-FR-16 Hizmet Riski Envanteri ve Risk İşleme Planı.xlsx"),
    "olay": (olay, "YS-HY-FR-02 Olay ve Talep Kayıt Defteri.xlsx"),
    "problem": (problem, "YS-HY-FR-03 Problem ve Bilinen Hatalar.xlsx"),
    "degisiklik": (degisiklik, "YS-HY-FR-05 Değişiklik ve CAB Kayıt Defteri.xlsx"),
    "surum": (surum, "YS-HY-FR-12 Sürüm ve Dağıtım Kayıt Defteri.xlsx"),
    "kapasite": (kapasite, "YS-HY-FR-10 Kapasite Planı ve Trend.xlsx"),
    "tedarikci": (tedarikci, "YS-HY-LS-05 Tedarikçi ve Dış Proses Envanteri.xlsx"),
    "hedef": (kpi_takip.uretec, f"{kpi_takip.KOD} {kpi_takip.AD}.xlsx"),
    "iyilestirme": (iyilestirme, "YS-HY-FR-09 İyileştirme Kayıt Defteri.xlsx"),
    "dof": (dof, "YS-FR-04 DÖF Takip Formu.xlsx"),
    "zincir": (zincir, "YS-HY-FR-15 Hizmet Zincir Kontrolü.xlsx"),
    "dokuman": (dokuman_listesi, "YS-FR-05 Doküman Ana Listesi.xlsx"),
    "yetkinlik": (yetkinlik, "YS-FR-01 Yetkinlik ve Eğitim Matrisi.xlsx"),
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
    ap = _ArgParser(description="HYYS Excel kayitlarini uretir.")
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
