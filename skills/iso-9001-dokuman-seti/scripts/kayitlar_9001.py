#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
kayitlar_9001.py — Kalite Yönetim Sistemi'nin tekrar eden Excel kayıtlarını üretir.

Neden var: süreç envanteri, risk ve fırsat listesi, sözleşme gözden geçirme,
tedarikçi değerlendirmesi, kalibrasyon takibi, uygun olmayan çıktı ve müşteri
geri bildirimi kayıtları her KYS kurulumunda aynı iskeleti taşır ve elle
kurulduğunda en sık bulgu buralarda çıkar (risk ile fırsatın tek satırda
karışması, ağırlıksız tedarikçi puanı, süresi geçmiş kalibrasyonun fark
edilmemesi, özel kabulü onaylayan yetkilinin yazılmaması, şikâyete yanıt
süresinin ölçülmemesi). Bu script iskeleti formülleri ve açılır listeleriyle
kurar; kuruluşa özgü satırları sen doldurursun.

Kullanım:
    python3 kayitlar_9001.py --kurulus "ÖRNEK MAKİNE A.Ş." --cikti "<klasör>" \\
        --tarih 2026-12-23 --hazirlayan "Kalite Yöneticisi" --onaylayan "Genel Müdür" \\
        [--surum 2015|2026] [--onek KYS] [--hangi surec,riskfirsat,...] [--sade] \\
        [--profil <proje_profili.json>]

Varsayılan kod öneki "KYS" (iso-*-dokuman-seti ailesi: [SİSTEM]-[TİP]-[SIRA]; PN=plan, LS=liste).
Ortak Annex SL kayıtları (baglam -> YS-LS-01, egitim -> YS-FR-01, dof -> YS-FR-04,
dokuman -> YS-FR-05) varsayılan önekte "YS-" koduyla üretilir. Kuruluşun kendi kodlama
kuralı varsa --onek veya --kodlar ile JSON verip kodları ezebilirsin:
--kodlar '{"tedarikci":"SAT-LS-02"}'

Hedef sürüm: --surum verilmezse profildeki iso-9001 "surum" alanı, o da yoksa 2026.
Madde numaraları sürüme göre yazılır (2026: 6.1.2 risk / 6.1.3 fırsat, 10.1 sürekli
iyileştirme, 10.2 uygunsuzluk; 2015: 6.1, 10.2, 10.3).

Örnek satırlar "ÖRNEK —" ile başlar; kuruluş doğrulamadan gerçek kayıt sayılmaz.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hafiza  # noqa: E402
from ys_xlsx import YSKayit  # noqa: E402

STANDARTLAR = {
    "2015": "TS EN ISO 9001:2015 (+ Amd 1:2024)",
    "2026": "ISO 9001:2026",
}
VARSAYILAN_SURUM = "2026"

# anahtar: (tür, sıra, ad) — references/dokuman-listesi.md ile aynı tutulmalı
KAYITLAR = {
    "surec":       ("LS", "01", "Süreç Envanteri ve Etkileşim Matrisi"),
    "riskfirsat":  ("LS", "02", "KYS Risk ve Fırsat Değerlendirme Listesi"),
    "yasal":       ("LS", "03", "Ürün ve Hizmetle İlgili Yasal ve Düzenleyici Şartlar Listesi"),
    "musteri":     ("LS", "04", "Müşteri Şartları ve Sözleşme Gözden Geçirme Kaydı"),
    "tasarim":     ("LS", "05", "Tasarım ve Geliştirme Proje Takip Kaydı"),
    "tedarikci":   ("LS", "06", "Onaylı Dış Tedarikçi Listesi ve Performans Değerlendirmesi"),
    "kalibrasyon": ("LS", "07", "İzleme ve Ölçme Kaynakları ve Kalibrasyon Takip Listesi"),
    "altyapi":     ("LS", "08", "Altyapı, Bakım ve Proses Ortamı Kaydı"),
    "bilgi":       ("LS", "09", "Kurumsal Bilgi Envanteri"),
    "mulkiyet":    ("LS", "10", "Müşteri ve Dış Tedarikçi Mülkiyeti Listesi"),
    "memnuniyet":  ("LS", "11", "Müşteri Memnuniyeti ve Geri Bildirim Kayıt Listesi"),
    "uygunsuz":    ("LS", "12", "Uygun Olmayan Çıktı Kayıt Listesi"),
    "serbest":     ("LS", "13", "Ürün ve Hizmet Serbest Bırakma Kaydı"),
    "degisiklik":  ("LS", "14", "Değişiklik Kayıt Listesi"),
    "baglam":      ("LS", "15", "İç-Dış Hususlar ve İlgili Taraflar Listesi"),
    "dof":         ("LS", "16", "Uygunsuzluk ve Düzeltici Faaliyet Takip Listesi"),
    "dokuman":     ("LS", "17", "Doküman Ana Listesi"),
    "hedef":       ("PN", "01", "Kalite Hedefleri ve Eylem Planı"),
    "kontrol":     ("PN", "02", "Kontrol Planı ve Özel Proses Validasyon Takibi"),
    "izleme":      ("PN", "03", "Performans İzleme, Ölçme ve Analiz Planı"),
    "egitim":      ("PN", "04", "Yıllık Eğitim Planı ve Yetkinlik Matrisi"),
    "tetkik":      ("PN", "05", "İç Tetkik Programı"),
}

# Ortak Annex SL kayıtları varsayılan önekte ("KYS") ideal-sablon.md §4 gereği
# YS- koduyla üretilir; kuruluş özel --onek veya --kodlar verirse onlar uygulanır.
ORTAK_KODLAR = {
    "baglam":  "YS-LS-01",
    "egitim":  "YS-FR-01",
    "dof":     "YS-FR-04",
    "dokuman": "YS-FR-05",
}

# Mikro (sade) kademede birleştirilen kayıtlar başka bir dosyanın sayfası olur.
SADE_DISI = {"altyapi", "bilgi"}

VARSAYILAN_ONEK = "KYS"


def _kod(bilgi, anahtar):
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
                   standart=bilgi.get("standart", STANDARTLAR[VARSAYILAN_SURUM]),
                   sistem="Kalite Yönetim Sistemi",
                   revizyon=bilgi.get("revizyon", "00"), tarih=bilgi.get("tarih", ""),
                   gizlilik=bilgi.get("gizlilik", "İç Kullanım"),
                   hazirlayan=bilgi.get("hazirlayan", ""), onaylayan=bilgi.get("onaylayan", ""),
                   sahip_rol=bilgi.get("sahip_rol", ""),
                   saklama_suresi=bilgi.get("saklama_suresi", ""),
                   durum=bilgi.get("durum", "Taslak"),
                   kapsam=bilgi.get("kapsam", ""))


def _dosya(bilgi, anahtar, cikti):
    return os.path.join(cikti, f"{_kod(bilgi, anahtar)} {KAYITLAR[anahtar][2]}.xlsx")


def _m(bilgi, m2026, m2015):
    """Sürüme göre madde numarası metni (2026 Uyumlaştırılmış Yapı / 2015)."""
    return m2015 if bilgi.get("surum") == "2015" else m2026


def _tarih_bicimi(k, sayfa, sutunlar, son=500):
    """Formülle hesaplanan tarih sütunları seri sayı yerine GG.AA.YYYY görünsün."""
    ws = k.wb[sayfa]
    idx = {c.value: c.column for c in ws[1] if c.value}
    for s in sutunlar:
        if s in idx:
            for r in range(2, son + 1):
                ws.cell(r, idx[s]).number_format = "DD.MM.YYYY"


EVET_HAYIR = ["Evet", "Hayır"]
DURUM = ["Açık", "Devam", "Kapalı", "Gecikti"]
UYGUNLUK = ["Uygun", "Kısmen Uygun", "Uygun Değil"]
OLCEK_5 = [1, 2, 3, 4, 5]
AYLAR = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]


# ---------------------------------------------------------------- surec
def surec(bilgi, yol):
    k = _kayit(bilgi, "surec")
    k.bilgi_sayfasi(
        aciklama=("Madde 4.4.1 a–i ve 4.4.2: KYS için gerekli süreçler, girdi ve çıktıları, sırası ve "
                  "etkileşimi, kriter ve yöntemleri (izleme, ölçme ve performans göstergeleri dahil), "
                  "kaynakları, sorumluluk ve yetkileri, risk ve fırsatları. Her süreç satırı bir süreç "
                  "kartıdır; El Kitabındaki süreç haritası bu sayfadan çizilir."),
        kullanim_notu=("Süreç sahibi unvan olarak yazılır, kişi adı yazılmaz. Göstergeler Performans İzleme, "
                       "Ölçme ve Analiz Planına, riskler Risk ve Fırsat Değerlendirme Listesine aynı numarayla "
                       "bağlanır. Yılda en az bir kez ve süreç değişikliğinde gözden geçirilir."))
    k.sayfa("Süreçler", ["Süreç No", "Süreç Adı", "Süreç Türü", "Süreç Sahibi (rol)", "Amaç",
            "Başlangıç Noktası", "Bitiş Noktası", "Girdiler", "Girdi Kaynağı", "Çıktılar",
            "Çıktı Alıcısı", "Kaynaklar (personel, altyapı, bilgi)", "Kriterler ve Yöntemler",
            "Performans Göstergesi", "Hedef Değer", "İlgili Risk / Fırsat No", "Dokümante Bilgi",
            "Dış Kaynaklı mı?", "Son Gözden Geçirme", "Durum"],
            [["P-01", "ÖRNEK — Satış ve sözleşme yönetimi", "Ana süreç", "Satış Müdürü",
              "Müşteri şartlarını taahhütten önce netleştirmek", "Müşteri talebi", "Onaylı sipariş",
              "Talep, şartname, fiyat listesi", "Müşteri", "Onaylı sipariş, sözleşme gözden geçirme kaydı",
              "Planlama süreci", "", "", "Teklif dönüş süresi (iş günü)", "", "", "", "Hayır", "", "Açık"]],
            listeler={"Süreç Türü": ["Yönetim süreci", "Ana süreç", "Destek süreci"],
                      "Dış Kaynaklı mı?": EVET_HAYIR, "Durum": DURUM},
            durum_sutunu="Durum", bos_satir=30,
            notlar={"Girdi Kaynağı": "Önceki süreç, dış tedarikçi, müşteri veya diğer ilgili taraf.",
                    "Dış Kaynaklı mı?": "Evet ise süreç 8.4 kapsamında kontrol edilir; sorumluluk kuruluşta kalır."})
    k.sayfa("Etkileşim Matrisi", ["Çıktıyı Veren Süreç No", "Aktarılan Çıktı", "Alan Süreç No",
            "Arayüz Kontrolü (kabul kriteri)", "Arayüz Sorumlusu (rol)"],
            [["P-01", "ÖRNEK — Onaylı sipariş ve teknik şartlar", "P-03", "Sipariş formunda zorunlu alanlar tam",
              "Planlama Şefi"]], bos_satir=40)
    k.ozet_sayfasi("Özet", "Süreçler", "Süreç Türü", ["Yönetim süreci", "Ana süreç", "Destek süreci"])
    return k.kaydet(yol)


# ---------------------------------------------------------------- riskfirsat
RISK_SECENEK = ["Riskten kaçınma", "Fırsat için riski alma", "Risk kaynağını ortadan kaldırma",
                "Olasılığı değiştirme", "Sonucu değiştirme", "Riski paylaşma", "Bilinçli kararla kabul"]
FIRSAT_TUR = ["Yeni uygulama", "Yeni ürün veya hizmet", "Yeni iş ortaklığı", "Yeni teknoloji",
              "İyileştirme girişimi", "Müşteri ihtiyacına yanıt"]
KAYNAK_RF = ["4.1 İç husus", "4.1 Dış husus", "4.2 İlgili taraf şartı", "Süreç performansı",
             "Değişiklik", "Kesinti senaryosu", "Müşteri geri bildirimi", "Tetkik bulgusu"]


def riskfirsat(bilgi, yol):
    k = _kayit(bilgi, "riskfirsat")
    m_risk = _m(bilgi, "6.1.2", "6.1.2")
    m_firsat = _m(bilgi, "6.1.3", "6.1.2")
    k.bilgi_sayfasi(
        aciklama=("Madde " + _m(bilgi, "6.1.1–6.1.3: riskler ve fırsatlar ayrı belirlenir, analiz edilir, "
                  "değerlendirilir ve ele alınır (ISO 9001:2026'da riskler 6.1.2, fırsatlar 6.1.3 altında "
                  "ayrıştırıldı). Riske karşı aksiyon, riskin KYS'nin amaçlanan sonuçlarına olası etkisiyle "
                  "orantılıdır; fırsat aksiyonu kuruluşun bağlamına uygundur.",
                  "6.1.1–6.1.2: KYS'nin amaçlanan sonuçlarını etkileyebilecek riskler ve fırsatlar; ele alma "
                  "aksiyonları ürün ve hizmet uygunluğuna olası etkiyle orantılıdır. Riskler ve fırsatlar bu "
                  "kitapta ayrı sayfalarda tutulur; böylece 2026 geçişinde yapı değişmez.")),
        kullanim_notu=("Girdi: İç-Dış Hususlar ve İlgili Taraflar Listesi, Süreç Envanteri, müşteri geri "
                       "bildirimi ve tetkik bulguları. Her aksiyonun hangi sürece entegre edildiği ve etkinliğinin "
                       "nasıl değerlendirileceği yazılır (" + m_risk + " b). Yönetimin gözden geçirmesinden "
                       "önce ve en az 6 ayda bir gözden geçirilir. Formal risk yönetimi yöntemi zorunlu değildir "
                       "(Ek A.6.1.2); bu kitaptaki 5×5 ölçek kuruluşun seçtiği yöntemdir."))
    k.sayfa("Riskler", ["Risk No", "Tespit Tarihi", "Kaynak", "İlgili Süreç No", "Risk Tanımı",
            "Uygunluk veya Müşteri Memnuniyetine Etkisi", "Mevcut Kontroller", "Olasılık (1-5)",
            "Etki (1-5)", "Skor", "Öncelik", "Ele Alma Seçeneği", "Aksiyon", "Entegre Edildiği Süreç",
            "Sorumlu", "Termin", "Etkinlik Değerlendirme Yöntemi", "Etkinlik Sonucu", "Durum"],
            [["R-01", "", "Kesinti senaryosu", "P-03", "ÖRNEK — Tek kaynaklı kritik hammaddenin tedarik "
              "edilememesi", "Teslim termini kaçar, sipariş iptal riski", "Emniyet stoku 2 hafta", 3, 4]
             + [""] * 10],
            listeler={"Kaynak": KAYNAK_RF, "Olasılık (1-5)": OLCEK_5, "Etki (1-5)": OLCEK_5,
                      "Ele Alma Seçeneği": RISK_SECENEK,
                      "Etkinlik Sonucu": ["Etkin", "Kısmen etkin", "Etkin değil", "Bekliyor"],
                      "Durum": DURUM},
            formuller={"Skor": '=IF(OR([Olasılık (1-5)]{r}="",[Etki (1-5)]{r}=""),"",[Olasılık (1-5)]{r}*[Etki (1-5)]{r})',
                       "Öncelik": '=IF([Skor]{r}="","",IF([Skor]{r}>=15,"Yüksek",IF([Skor]{r}>=8,"Orta","Düşük")))'},
            isi_haritasi=["Skor"], durum_sutunu="Durum", bos_satir=40,
            notlar={"Uygunluk veya Müşteri Memnuniyetine Etkisi":
                    "Kesinti sırasında ve sonrasında uygun ürün ve hizmet sağlama yeteneğine ilişkin riskler "
                    "dahil (2026 " + m_risk + " Not 1).",
                    "Öncelik": "Formül: Skor >=15 Yüksek, 8–14 Orta, <=7 Düşük. Yüksek riskte aksiyon zorunludur; "
                               "Düşük riskte bilinçli kabul gerekçesi yazılır."})
    k.sayfa("Fırsatlar", ["Fırsat No", "Tespit Tarihi", "Kaynak", "İlgili Süreç No", "Fırsat Tanımı",
            "Beklenen Fayda", "Fayda (1-5)", "Uygulanabilirlik (1-5)", "Skor", "Öncelik", "Fırsat Türü",
            "Aksiyon", "Entegre Edildiği Süreç", "Sorumlu", "Termin", "Etkinlik Değerlendirme Yöntemi",
            "Etkinlik Sonucu", "Durum"],
            [["F-01", "", "4.2 İlgili taraf şartı", "P-01", "ÖRNEK — Müşterilerin çevrim içi sipariş takibi "
              "talebi", "Bilgi talebi çağrılarında azalma, memnuniyet artışı", 4, 3] + [""] * 10],
            listeler={"Kaynak": KAYNAK_RF, "Fayda (1-5)": OLCEK_5, "Uygulanabilirlik (1-5)": OLCEK_5,
                      "Fırsat Türü": FIRSAT_TUR,
                      "Etkinlik Sonucu": ["Etkin", "Kısmen etkin", "Etkin değil", "Bekliyor"],
                      "Durum": DURUM},
            formuller={"Skor": '=IF(OR([Fayda (1-5)]{r}="",[Uygulanabilirlik (1-5)]{r}=""),"",[Fayda (1-5)]{r}*[Uygulanabilirlik (1-5)]{r})',
                       "Öncelik": '=IF([Skor]{r}="","",IF([Skor]{r}>=15,"Yüksek",IF([Skor]{r}>=8,"Orta","Düşük")))'},
            isi_haritasi=["Skor"], durum_sutunu="Durum", bos_satir=30,
            notlar={"Fırsat Türü": "Yeni uygulamalar, yeni ürün veya hizmet, yeni ortaklıklar, gelişen "
                                   "teknolojiler, girişimler ve müşteri ihtiyaçlarına yanıt (" + m_firsat + ")."})
    k.sayfa("Yöntem", ["Parametre", "Değer", "Tanım"], [
        ["Olasılık", 1, "5 yılda bir veya daha seyrek"], ["Olasılık", 2, "Yılda bir"],
        ["Olasılık", 3, "Yılda birkaç kez"], ["Olasılık", 4, "Ayda bir"], ["Olasılık", 5, "Haftada bir veya daha sık"],
        ["Etki", 1, "Müşteriye yansımaz, iç düzeltmeyle giderilir"],
        ["Etki", 2, "Tek siparişte gecikme veya yeniden işleme"],
        ["Etki", 3, "Birden çok müşteride şikâyet veya uygun olmayan teslimat"],
        ["Etki", 4, "Müşteri kaybı, yasal şartın karşılanamaması"],
        ["Etki", 5, "Ürün güvenliği sorunu, geri çağırma, belgenin askıya alınması"],
        ["Fayda", "1–5", "Müşteri memnuniyeti ve uygunluğa katkının büyüklüğü"],
        ["Uygulanabilirlik", "1–5", "Kaynak, yetkinlik ve süre açısından gerçekleştirilebilirlik"],
        ["Öncelik", ">=15 / 8–14 / <=7", "Yüksek / Orta / Düşük"]], genislikler=[18, 18, 80])
    return k.kaydet(yol)


# ---------------------------------------------------------------- baglam
def baglam(bilgi, yol):
    k = _kayit(bilgi, "baglam")
    k.bilgi_sayfasi(
        aciklama=("Madde 4.1 ve 4.2. Kuruluşun amacı ve stratejik yönüyle ilgili, KYS'nin amaçlanan "
                  "sonuçlarını etkileyen iç ve dış hususlar; iklim değişikliğinin ilgili bir husus olup "
                  "olmadığına gerekçeli karar (ISO 9001:2015/Amd 1:2024, 2026'da metne bütünleşik); ilgili "
                  "taraflar, ilgili şartları ve " + _m(bilgi, "bu şartlardan hangilerinin KYS ile karşılanacağı "
                  "(4.2 c).", "bu şartların KYS'ye etkisi.")),
        kullanim_notu=("Hususlar ve ilgili taraf bilgileri izlenir ve gözden geçirilir: yılda en az bir kez, "
                       "yönetimin gözden geçirmesinden önce ve stratejik değişiklikte. 'KYS ile karşılanacak mı?' "
                       "Evet olan şartların karşılandığı süreç yazılır."))
    k.sayfa("İç-Dış Hususlar", ["No", "İç / Dış", "Başlık", "Husus", "Olumlu / Olumsuz",
            "KYS'ye Etkisi", "İlgili Risk / Fırsat No", "İzleme Kaynağı", "Son Gözden Geçirme"],
            [["H-01", "Dış", "Pazar ve rekabet", "ÖRNEK — Ana müşterinin tedarikçi sayısını azaltma kararı",
              "Olumsuz", "Tedarikçi denetimine hazırlık ve teslim performansı baskısı", "R-02",
              "Müşteri toplantı tutanakları", ""]],
            listeler={"İç / Dış": ["İç", "Dış"], "Olumlu / Olumsuz": ["Olumlu", "Olumsuz"],
                      "Başlık": ["Yasal ve düzenleyici", "Teknolojik", "Pazar ve rekabet", "Kültürel ve sosyal",
                                 "Ekonomik", "Çevresel ve iklim", "Siyasi", "İç: strateji ve değerler",
                                 "İç: kültür ve etik", "İç: kaynak ve yetkinlik", "İç: bilgi ve performans"]},
            bos_satir=30)
    k.sayfa("İklim Kararı", ["Soru", "Karar", "Gerekçe", "Etkilenen Süreç / Ürün", "İlgili Risk / Fırsat No",
            "Karar Veren (rol)", "Sonraki Gözden Geçirme"],
            [["İklim değişikliği KYS için ilgili bir husus mudur? (4.1)", "", "", "", "", "", ""],
             ["İlgili tarafların iklimle ilgili şartları var mı? (4.2 Not)", "", "", "", "", "", ""]],
            listeler={"Karar": ["İlgili", "İlgili değil"]}, genislikler=[52, 14, 50, 28, 18, 18, 18],
            notlar={"Gerekçe": "'İlgili değil' kararı da gerekçeyle geçerlidir; ör. tedarik zinciri, aşırı hava "
                               "olayları, müşteri karbon verisi talebi değerlendirilir."})
    k.sayfa("İlgili Taraflar", ["No", "İlgili Taraf", "İç / Dış", "İlgili Şartlar (ihtiyaç ve beklentiler)",
            "KYS ile karşılanacak mı?", "Karşılandığı Süreç / Doküman", "İzleme ve Gözden Geçirme Yöntemi",
            "Son Gözden Geçirme"],
            [["T-01", "Müşteriler", "Dış", "ÖRNEK — Teknik şartnameye uygunluk, teslim termini, şikâyete "
              "2 iş gününde dönüş", "Evet", "Satış ve sözleşme yönetimi", "Memnuniyet ölçümü", ""],
             ["T-02", "Dış tedarikçiler", "Dış", "Açık ve değişmeyen sipariş şartları, ödeme vadesi",
              "Evet", "Satın alma", "Tedarikçi toplantıları", ""],
             ["T-03", "Çalışanlar", "İç", "Net iş tanımı, eğitim, güvenli ve saygılı çalışma ortamı",
              "Evet", "İnsan kaynakları, proses ortamı", "Çalışan geri bildirimi", ""]],
            listeler={"İç / Dış": ["İç", "Dış"], "KYS ile karşılanacak mı?": EVET_HAYIR}, bos_satir=25)
    return k.kaydet(yol)


# ---------------------------------------------------------------- yasal
# Ad listesi kasıtlı olarak tarih/sayı içermez: Resmî Gazete künyesi mevzuat.gov.tr'den
# teyit edilerek yazılır. Uydurma künye denetimde güveni tümden bitirir.
MEVZUAT = [
    ("Kanun", "7223 sayılı Ürün Güvenliği ve Teknik Düzenlemeler Kanunu", "Piyasaya arz edilen ürünler; teknik düzenleme ve uygunluk değerlendirmesi"),
    ("Kanun", "6502 sayılı Tüketicinin Korunması Hakkında Kanun", "Tüketiciye satış; ayıplı mal ve hizmet, garanti, satış sonrası"),
    ("Kanun", "6563 sayılı Elektronik Ticaretin Düzenlenmesi Hakkında Kanun", "Çevrim içi satış ve ticari elektronik ileti"),
    ("Kanun", "6698 sayılı Kişisel Verilerin Korunması Kanunu", "Müşteri ve tedarikçi kişisel verisi (8.5.3 mülkiyet notu)"),
    ("Kanun", "3516 sayılı Ölçüler ve Ayar Kanunu", "Ticari amaçlı ölçü aletleri ve damgalama (7.1.5)"),
    ("Kanun", "6102 sayılı Türk Ticaret Kanunu", "Ticari defter ve belgelerin saklanması (7.5.3 saklama süreleri)"),
    ("Yönetmelik", "Garanti Belgesi Yönetmeliği", "Garanti kapsamındaki ürünler (8.5.5)"),
    ("Yönetmelik", "Satış Sonrası Hizmetler Yönetmeliği", "Servis, yedek parça ve kullanım ömrü (8.5.5)"),
    ("Yönetmelik", "Mesafeli Sözleşmeler Yönetmeliği", "Uzaktan satış, cayma hakkı"),
    ("Yönetmelik", "Ticari Reklam ve Haksız Ticari Uygulamalar Yönetmeliği", "Ürün ve hizmet iddiaları (8.2.2 b)"),
    ("Yönetmelik", "7223 sayılı Kanun kapsamındaki ürün teknik düzenlemeleri (CE işaretlemesi)", "Ürün grubuna göre: makine, alçak gerilim, elektromanyetik uyumluluk, basınçlı ekipman vb."),
    ("Yönetmelik", "Ölçü aletleri muayene mevzuatı", "Ticari tartı ve ölçü aletlerinin periyodik muayenesi"),
    ("Diğer şart", "Müşteri sözleşmesi, şartnamesi ve teknik resimleri", "Sözleşme gözden geçirmesinde belirlenen şartlar"),
    ("Diğer şart", "Uyulması taahhüt edilen standartlar ve uygulama kuralları (TS, EN, sektör kodları)", "Tasarım girdisi (8.3.3 d)"),
    ("Diğer şart", "Sektöre özgü izin, ruhsat veya yetki belgeleri", "Ürün veya hizmete göre ilgili kurum"),
    ("Diğer şart", "Kamu ihale sözleşmesi şartları", "Kamu müşterisi varsa"),
    ("Diğer şart", "ISO 9001 (hedef sürüm)", "Belgelendirme şartı"),
]


def yasal(bilgi, yol):
    k = _kayit(bilgi, "yasal")
    k.bilgi_sayfasi(
        aciklama=("Madde 5.1.2 a (yasal ve düzenleyici şartların belirlenmesi, anlaşılması ve tutarlı "
                  "biçimde karşılanması), 8.2.2 a 1, 8.3.3 c ve 8.5.5 a. ISO 9001 ayrı bir yasal şartlar listesi "
                  "istemez; ancak ürün ve hizmete uygulanan şartların nerede belirlendiği denetimde sorulur. "
                  "Liste bir başlangıç önerisidir; uygulanabilirlik ve Resmî Gazete künyesi mevzuat.gov.tr'den "
                  "teyit edilmeden kesinleşmiş sayılmaz."),
        kullanim_notu=("Her satır için kontrol sıklığı tanımlanır (ürün güvenliğiyle ilgili şartlarda 6 ayda "
                       "bir, diğerlerinde yılda bir); mevzuat değişikliğinde ilgili satır 30 gün içinde yeniden "
                       "değerlendirilir ve etkilenen doküman revize edilir."))
    satir = [[i + 1, t, ad, "[TEYİT: RG tarih/sayı]", "[TEYİT]", ilgili, "[DOLDURULACAK: ilgili maddeler]",
              "", "Evet", "", "", "", "", "", "", ""] for i, (t, ad, ilgili) in enumerate(MEVZUAT)]
    k.sayfa("Şartlar", ["No", "Tür", "Mevzuat / Şart", "İlk Yayın RG Tarih-Sayı", "Son Değişiklik RG Tarih-Sayı",
            "Uygulama Alanı", "İlgili Maddeler / Şart", "İlgili Ürün / Hizmet / Süreç", "Uygulanabilir mi?",
            "Gerekçe (uygulanmıyorsa)", "Sorumlu", "Kontrol Sıklığı", "Son Kontrol Tarihi", "Uygunluk Durumu",
            "Kanıt / Kayıt", "Aksiyon (DÖF No)"],
            satir, genislikler=[5, 11, 48, 18, 18, 34, 22, 22, 12, 24, 16, 14, 16, 14, 26, 14],
            listeler={"Uygulanabilir mi?": EVET_HAYIR, "Uygunluk Durumu": UYGUNLUK,
                      "Kontrol Sıklığı": ["6 aylık", "Yıllık", "Değişiklikte"]},
            durum_sutunu="Uygunluk Durumu", bos_satir=20)
    return k.kaydet(yol)


# ---------------------------------------------------------------- musteri
def musteri(bilgi, yol):
    k = _kayit(bilgi, "musteri")
    k.bilgi_sayfasi(
        aciklama=("Madde 8.2.2, 8.2.3 ve 8.2.4: müşteriye ürün ve hizmet sağlama taahhüdünden önce şartların "
                  "gözden geçirilmesi (müşterinin belirttiği şartlar, belirtilmemiş ama kullanım için gerekli "
                  "şartlar, kuruluşun şartları, yasal şartlar, öncekinden farklı sipariş şartları). Gözden "
                  "geçirme sonuçları ve yeni veya değişen şartlar dokümante bilgi olarak saklanır (8.2.3.2)."),
        kullanim_notu=("'Taahhüde Uygun mu?' sütunu formüldür: a–e sorularından biri 'Hayır' ise şart çözülmeden "
                       "taahhüt verilmez. Müşteri yazılı şart vermediyse kabulden önce teyit yöntemi yazılır. "
                       "Çevrim içi satışta her sipariş yerine katalog veya web sitesi bilgisi gözden geçirilir "
                       "(8.2.3.1 Not)."))
    sorular = ["a) Müşteri şartları (teslim ve teslim sonrası dahil) net mi?",
               "b) Belirtilmemiş ama kullanım için gerekli şartlar karşılanabilir mi?",
               "c) Kuruluşun belirlediği şartlar karşılanabilir mi?",
               "d) Yasal ve düzenleyici şartlar karşılanabilir mi?",
               "e) Öncekinden farklı şartlar çözüldü mü?"]
    k.sayfa("Gözden Geçirme", ["Kayıt No", "Tarih", "Müşteri (kurum / segment)", "Teklif / Sipariş / Sözleşme No",
            "Ürün / Hizmet"] + sorular + ["Taahhüde Uygun mu?", "Yazılı Şart Yoksa Teyit Yöntemi",
            "Gözden Geçiren (rol)", "Karar", "Not"],
            [["SG-01", "", "ÖRNEK — Kurumsal müşteri (otomotiv yan sanayi)", "", "Flanşlı mil"]
             + [""] * 10],
            listeler={**{s: ["Evet", "Hayır", "Uygulanamaz"] for s in sorular},
                      "Karar": ["Kabul", "Revize teklif", "Ret"],
                      "Yazılı Şart Yoksa Teyit Yöntemi": ["E-posta teyidi", "Sipariş teyit formu",
                                                          "Telefon görüşme notu", "Uygulanamaz"]},
            formuller={"Taahhüde Uygun mu?": "=IF(COUNTA([" + sorular[0] + "]{r}:[" + sorular[4] + "]{r})=0,\"\","
                                             "IF(COUNTIF([" + sorular[0] + "]{r}:[" + sorular[4] + "]{r},\"Hayır\")>0,"
                                             "\"Hayır\",\"Evet\"))"},
            bos_satir=60,
            notlar={"Taahhüde Uygun mu?": "Formül. 'Hayır' iken sipariş onaylanmaz; çözüm yazışması Not sütununa işlenir."})
    k.sayfa("Şart Değişiklikleri", ["Değişiklik No", "Tarih", "İlgili Kayıt No", "Değişen Şart",
            "Güncellenen Dokümante Bilgi", "Bilgilendirilen İlgili Taraflar", "Durum"], [],
            listeler={"Durum": DURUM}, durum_sutunu="Durum", bos_satir=30,
            notlar={"Bilgilendirilen İlgili Taraflar": "8.2.4: üretim planlama, satın alma, kalite kontrol, "
                    "dış tedarikçi gibi değişiklikten etkilenen herkes."})
    return k.kaydet(yol)


# ---------------------------------------------------------------- tasarim
def tasarim(bilgi, yol):
    k = _kayit(bilgi, "tasarim")
    k.bilgi_sayfasi(
        aciklama=("Madde 8.3.2–8.3.6: tasarım ve geliştirme planlaması (aşamalar, gözden geçirme, doğrulama, "
                  "geçerli kılma, sorumluluklar, kaynaklar, arayüzler, müşteri katılımı, beklenen kontrol "
                  "düzeyi), girdiler, kontroller, çıktılar ve değişiklikler. Yinelemeli geliştirme döngüleri "
                  "aynı proje numarasıyla izlenir" + _m(bilgi, " (8.3.1 Not, 8.3.3 Not).", ".")),
        kullanim_notu=("Tasarım faaliyeti kapsam dışı ilan edilmişse bu kitap üretilmez ve gerekçe kapsam "
                       "dokümanında yazılır. Gözden geçirme, doğrulama ve geçerli kılma farklı amaçlıdır; "
                       "birlikte yapılabilir ama ayrı satırda kaydedilir."))
    k.sayfa("Projeler", ["Proje No", "Ürün / Hizmet", "Başlangıç", "Doğası, Süresi ve Karmaşıklığı",
            "Aşamalar ve Gözden Geçirmeler", "Doğrulama Faaliyetleri", "Geçerli Kılma Faaliyetleri",
            "Sorumluluk ve Yetkiler", "İç ve Dış Kaynak İhtiyacı", "Arayüzler", "Müşteri / İlgili Taraf Katılımı",
            "Beklenen Kontrol Düzeyi", "Sonraki Sunum Şartları", "Gerekli Dokümante Bilgi", "Durum"],
            [["TG-01", "ÖRNEK — Yeni seri flanşlı mil", ""] + [""] * 11 + ["Açık"]],
            listeler={"Durum": DURUM}, durum_sutunu="Durum", bos_satir=20)
    k.sayfa("Girdiler", ["Proje No", "Girdi Türü", "Girdi Tanımı", "Kaynak", "Eksiksiz ve Açık mı?",
            "Çelişki Varsa Çözümü", "Revizyon"], [],
            listeler={"Girdi Türü": ["Fonksiyonel ve performans", "Önceki benzer tasarım", "Yasal ve düzenleyici",
                                     "Standart veya uygulama kuralı", "Başarısızlığın olası sonuçları"],
                      "Eksiksiz ve Açık mı?": EVET_HAYIR}, bos_satir=40)
    k.sayfa("Kontroller", ["Proje No", "Aşama", "Kontrol Türü", "Tarih", "Katılımcılar (rol)", "Sonuç",
            "Belirlenen Problem", "Alınan Aksiyon", "Kayıt Referansı"], [],
            listeler={"Kontrol Türü": ["Gözden geçirme", "Doğrulama", "Geçerli kılma"],
                      "Sonuç": ["Uygun", "Şartlı uygun", "Uygun Değil"]}, bos_satir=40)
    k.sayfa("Çıktılar", ["Proje No", "Çıktı (çizim, spesifikasyon, hizmet tanımı)", "Girdi Şartlarını Karşılıyor mu?",
            "Sonraki Süreçler İçin Yeterli mi?", "İzleme-Ölçme Şartları ve Kabul Kriterleri",
            "Güvenli ve Doğru Kullanım İçin Temel Özellikler", "Onaylayan (rol)"], [],
            listeler={"Girdi Şartlarını Karşılıyor mu?": EVET_HAYIR, "Sonraki Süreçler İçin Yeterli mi?": EVET_HAYIR},
            bos_satir=30)
    k.sayfa("Değişiklikler", ["Değişiklik No", "Proje No", "Tarih", "Değişiklik", "Gözden Geçirme Sonucu",
            "Yetkilendiren (rol)", "Olumsuz Etkiyi Önleme Aksiyonu", "Durum"], [],
            listeler={"Durum": DURUM}, durum_sutunu="Durum", bos_satir=30)
    return k.kaydet(yol)


# ---------------------------------------------------------------- tedarikci
TEDARIK_TURU = ["Ürüne dahil edilen", "Doğrudan müşteriye sunulan", "Dış kaynaklı proses"]


def tedarikci(bilgi, yol):
    k = _kayit(bilgi, "tedarikci")
    k.bilgi_sayfasi(
        aciklama=("Madde 8.4.1–8.4.3: dış tedarikçilerin değerlendirilmesi, seçimi, performansının izlenmesi ve "
                  "yeniden değerlendirilmesi için kriterler; kontrol türü ve kapsamı (tedarikçiye ve çıktıya "
                  "uygulanan kontroller, tedarikçinin kendi kontrollerinin etkinliği) ve iletilen şartlar. "
                  "Değerlendirme kanıtı ve sonucunda alınan aksiyonlar saklanır. Ağırlıklar 'Kriterler' "
                  "sayfasındadır; toplam formülle 100 kontrol edilir."),
        kullanim_notu=("Yeni tedarikçi ilk siparişten önce, sürekli tedarikçiler 'Yeniden Değerlendirme Sıklığı' "
                       "sütunundaki aralıkla değerlendirilir. 'Red' sonucu alan tedarikçiden sipariş verilmez; "
                       "'Şartlı' sonuçta iyileştirme aksiyonu ve takip tarihi yazılır. Dış kaynaklı proses için "
                       "sorumluluk kuruluşta kalır (Ek A.8.4)."))
    kriter = [["Kalite uygunluğu (ret ve iade oranı)", 30], ["Teslim termin uyumu", 25],
              ["Uygunsuzluğa yanıt ve düzeltici faaliyet", 10], ["Tedarikçinin kendi kontrollerinin etkinliği", 10],
              ["Yetkinlik, belge ve nitelikler", 10], ["İletişim ve yanıt süresi", 10],
              ["Ticari şartlar", 5]]
    k.sayfa("Kriterler", ["Kriter", "Ağırlık (%)"], kriter + [["TOPLAM (100 olmalı)", "=SUM(B2:B8)"]],
            genislikler=[60, 14])
    k.sayfa("Onaylı Tedarikçiler", ["Tedarikçi No", "Firma", "Tedarik Türü", "Ürün / Hizmet / Proses",
            "Kritiklik", "Tedarikçiye Uygulanan Kontrol", "Çıktıya Uygulanan Doğrulama",
            "İletilen Şartlar (8.4.3)", "Onay Durumu", "Son Değerlendirme", "Yeniden Değerlendirme Sıklığı (ay)",
            "Sonraki Değerlendirme", "Not"],
            [["T-01", "ÖRNEK — Isıl işlem fasoncusu", "Dış kaynaklı proses", "Islah ve sertleştirme", "Yüksek",
              "Yıllık tedarikçi denetimi, proses parametre kaydı istenir", "Her partide sertlik ölçümü",
              "Teknik resim, sertlik aralığı, sertifika şartı", "Şartlı", "", 12, "", ""]],
            listeler={"Tedarik Türü": TEDARIK_TURU, "Kritiklik": ["Yüksek", "Orta", "Düşük"],
                      "Onay Durumu": ["Onaylı", "Şartlı", "Askıda", "Red"]},
            formuller={"Sonraki Değerlendirme": '=IF(OR([Son Değerlendirme]{r}="",[Yeniden Değerlendirme Sıklığı (ay)]{r}=""),"",'
                                                'EDATE([Son Değerlendirme]{r},[Yeniden Değerlendirme Sıklığı (ay)]{r}))'},
            bos_satir=40,
            notlar={"Tedarik Türü": "8.4.1 a) ürüne dahil edilen, b) kuruluş adına doğrudan müşteriye sunulan, "
                                    "c) dış kaynaklı proses veya proses parçası."})
    k.sayfa("Değerlendirme", ["Firma", "Değerlendirme Dönemi", "Değerlendirme Tarihi"] + [c[0] for c in kriter] +
            ["Ağırlıklı Puan", "Sonuç", "Gerekli Aksiyon", "Takip Tarihi"], [],
            listeler={c[0]: [0, 1, 2, 3, 4, 5] for c in kriter},
            formuller={"Ağırlıklı Puan": "=IF(COUNT(D{r}:J{r})<7,\"\",(" + "+".join(
                f"{h}{{r}}*Kriterler!$B${i}" for i, h in enumerate("DEFGHIJ", start=2)) + ")/5)",
                       "Sonuç": '=IF([Ağırlıklı Puan]{r}="","",IF([Ağırlıklı Puan]{r}>=70,"Onaylı",IF([Ağırlıklı Puan]{r}>=50,"Şartlı","Red")))'},
            bos_satir=40,
            notlar={"Ağırlıklı Puan": "Her kriter 0–5 puan; ağırlıklarla 0–100 ölçeğine çevrilir. "
                                      "70 ve üstü Onaylı, 50–69 Şartlı, 50 altı Red."})
    _tarih_bicimi(k, "Onaylı Tedarikçiler", ["Son Değerlendirme", "Sonraki Değerlendirme"])
    k.ozet_sayfasi("Özet", "Onaylı Tedarikçiler", "Onay Durumu", ["Onaylı", "Şartlı", "Askıda", "Red"])
    return k.kaydet(yol)


# ---------------------------------------------------------------- kalibrasyon
def kalibrasyon(bilgi, yol):
    k = _kayit(bilgi, "kalibrasyon")
    k.bilgi_sayfasi(
        aciklama=("Madde 7.1.5.1 ve 7.1.5.2: ürün ve hizmet uygunluğunu doğrulamak için kullanılan izleme ve "
                  "ölçme kaynaklarının amaca uygunluk kanıtı; izlenebilirlik şart olduğunda ulusal veya uluslararası "
                  "ölçüm standartlarına izlenebilir kalibrasyon veya doğrulama, durumun tanımlanması ve "
                  "ayarlamaya, hasara karşı korunma. Uygun olmadığı anlaşılan cihazda önceki ölçüm sonuçlarının "
                  "geçerliliği değerlendirilir."),
        kullanim_notu=("'Sonraki Kalibrasyon', 'Kalan Gün' ve 'Geçerlilik' sütunları formüldür. Geçerliliği "
                       "'Süresi Geçti' olan cihaz kullanımdan çekilir ve etiketlenir. Ölçüm kaynağı yalnız cihaz "
                       "değildir: değerlendirme ölçütü, anket aracı veya yazılım da olabilir (Ek A.7.1.5)."))
    k.sayfa("Ölçüm Kaynakları", ["Cihaz No", "Cihaz / Kaynak", "Kaynak Türü", "Ölçüm Aralığı",
            "Çözünürlük", "Kabul Kriteri (izin verilen hata)", "Kullanım Yeri", "Doğrulanan Karakteristik",
            "İzlenebilirlik Gerekli mi?", "Yöntem", "Sıklık (ay)", "Son Kalibrasyon", "Sonraki Kalibrasyon",
            "Kalan Gün", "Geçerlilik", "Sertifika / Rapor No", "Sorumlu"],
            [["C-01", "ÖRNEK — Dijital kumpas", "Ölçüm cihazı", "0–150 mm", "0,01 mm", "±0,02 mm",
              "Final kontrol", "Mil çapı", "Evet", "Akredite kalibrasyon", 12, "", "", "", "", "", ""]],
            listeler={"Kaynak Türü": ["Ölçüm cihazı", "Mastar veya referans numune", "Yazılım",
                                      "Değerlendirme ölçütü veya anket"],
                      "İzlenebilirlik Gerekli mi?": EVET_HAYIR,
                      "Yöntem": ["Akredite kalibrasyon", "İç doğrulama", "Kullanım öncesi kontrol"]},
            formuller={"Sonraki Kalibrasyon": '=IF(OR([Son Kalibrasyon]{r}="",[Sıklık (ay)]{r}=""),"",EDATE([Son Kalibrasyon]{r},[Sıklık (ay)]{r}))',
                       "Kalan Gün": '=IF([Sonraki Kalibrasyon]{r}="","",[Sonraki Kalibrasyon]{r}-TODAY())',
                       "Geçerlilik": '=IF([Kalan Gün]{r}="","",IF([Kalan Gün]{r}<0,"Süresi Geçti",IF([Kalan Gün]{r}<=30,"Yaklaşıyor","Geçerli")))'},
            isi_haritasi=[], bos_satir=60,
            notlar={"İzlenebilirlik Gerekli mi?": "Evet ise izlenebilir ölçüm standardı yoksa kalibrasyon "
                                                  "veya doğrulama dayanağı dokümante bilgi olarak saklanır "
                                                  "(7.1.5.2 a)."})
    k.sayfa("Uygun Bulunmayan Cihazlar", ["Cihaz No", "Tespit Tarihi", "Sapma", "Son Geçerli Kalibrasyon",
            "Etkilenen Ölçümler ve Ürünler", "Geçerlilik Değerlendirmesi Sonucu", "Alınan Aksiyon",
            "Müşteriye Bildirim Gerekli mi?", "DÖF No"], [],
            listeler={"Müşteriye Bildirim Gerekli mi?": EVET_HAYIR}, bos_satir=20)
    _tarih_bicimi(k, "Ölçüm Kaynakları", ["Son Kalibrasyon", "Sonraki Kalibrasyon"])
    k.ozet_sayfasi("Özet", "Ölçüm Kaynakları", "Geçerlilik", ["Geçerli", "Yaklaşıyor", "Süresi Geçti"])
    return k.kaydet(yol)


# ---------------------------------------------------------------- altyapi
def altyapi(bilgi, yol):
    k = _kayit(bilgi, "altyapi")
    k.bilgi_sayfasi(
        aciklama=("Madde 7.1.3 ve 7.1.4: süreçlerin işletilmesi ve ürün ve hizmet uygunluğu için gerekli "
                  "altyapı (bina ve tesisat, donanım ve yazılım dahil ekipman, taşıma kaynakları, bilgi ve "
                  "iletişim teknolojisi; sahada, uzaktan ve karma çalışma) ile proses ortamı (sosyal, "
                  "psikolojik, fiziksel faktörler)." + _m(bilgi, " ISO 9001:2026'da bazı ortam faktörlerinin "
                  "kalite kültürü ve etik davranıştan etkilenebileceği belirtilir.", "")),
        kullanim_notu=("Kritik ekipmanın bakım sıklığı üretici önerisi ve arıza geçmişinden belirlenir; "
                       "'Sonraki Bakım' formüldür. Ürüne etkisi olan arıza Uygun Olmayan Çıktı kaydına "
                       "bağlanır."))
    k.sayfa("Altyapı Envanteri", ["Ekipman No", "Ekipman / Altyapı", "Tür", "Konum", "Etkilediği Süreç / Ürün",
            "Kritik mi?", "Bakım Türü", "Bakım Sıklığı (ay)", "Son Bakım", "Sonraki Bakım",
            "Bakım Sorumlusu (rol veya dış servis)", "Durum"],
            [["E-01", "ÖRNEK — CNC torna tezgâhı", "Ekipman (donanım ve yazılım)", "Talaşlı imalat atölyesi",
              "Mil işleme", "Evet", "Önleyici", 3, "", "", "Bakım Şefi", "Aktif"]],
            listeler={"Tür": ["Bina ve tesisat", "Ekipman (donanım ve yazılım)", "Taşıma kaynağı",
                              "Bilgi ve iletişim teknolojisi"],
                      "Kritik mi?": EVET_HAYIR, "Bakım Türü": ["Önleyici", "Kestirimci", "Arıza sonrası"],
                      "Durum": ["Aktif", "Arızalı", "Kullanım dışı"]},
            formuller={"Sonraki Bakım": '=IF(OR([Son Bakım]{r}="",[Bakım Sıklığı (ay)]{r}=""),"",EDATE([Son Bakım]{r},[Bakım Sıklığı (ay)]{r}))'},
            durum_sutunu="Durum", bos_satir=50)
    k.sayfa("Bakım Kayıtları", ["Tarih", "Ekipman No", "Bakım Türü", "Yapılan İşlem", "Yapan (rol veya firma)",
            "Duruş Süresi (saat)", "Ürüne Etkisi Var mı?", "Uygun Olmayan Çıktı / DÖF No"], [],
            listeler={"Bakım Türü": ["Önleyici", "Kestirimci", "Arıza sonrası"], "Ürüne Etkisi Var mı?": EVET_HAYIR},
            bos_satir=60)
    k.sayfa("Proses Ortamı", ["Alan / Süreç", "Faktör Türü", "Gereklilik", "İzleme Yöntemi", "Kabul Değeri",
            "Sorumlu (rol)", "İlgili Kalite Kültürü veya Etik Unsuru"],
            [["ÖRNEK — Montaj hattı", "Fiziksel", "Ortam sıcaklığı ve aydınlatma", "Vardiya başı termometre ve "
              "lüksmetre okuması", "18–26 °C, en az 500 lüks", "Üretim Şefi", ""],
             ["ÖRNEK — Müşteri hizmetleri", "Psikolojik", "İş yükü ve tükenmişlik önleme", "Aylık çalışan "
              "geri bildirimi, çağrı başına süre", "Fazla mesai ayda 20 saatin altında", "İnsan Kaynakları Uzmanı", ""]],
            listeler={"Faktör Türü": ["Sosyal", "Psikolojik", "Fiziksel"]}, bos_satir=20,
            notlar={"Faktör Türü": "Sosyal (ayrımcı olmayan, sakin, çatışmasız), psikolojik (stres azaltan, "
                                   "tükenmişliği önleyen), fiziksel (sıcaklık, nem, ışık, hava akışı, hijyen, gürültü)."})
    _tarih_bicimi(k, "Altyapı Envanteri", ["Son Bakım", "Sonraki Bakım"])
    return k.kaydet(yol)


# ---------------------------------------------------------------- bilgi
def bilgi_envanteri(bilgi, yol):
    k = _kayit(bilgi, "bilgi")
    k.bilgi_sayfasi(
        aciklama=("Madde 7.1.6: süreçlerin işletilmesi ve KYS'nin amaçlanan sonuçları için gerekli kurumsal bilgi; "
                  + _m(bilgi, "gerekli ölçüde saklanması, uygulanması ve paylaşılması", "sürdürülmesi ve gerekli "
                       "ölçüde erişilebilir kılınması")
                  + "; değişen ihtiyaç ve eğilimlerde ek bilgiye nasıl erişileceği."),
        kullanim_notu=("Tek kişide toplanan ve kaybı süreci durduracak bilgi 'Kayıp Riski: Yüksek' işaretlenir ve "
                       "Risk ve Fırsat Listesine aktarılır. Ders alınanlar proje kapanışı, uygunsuzluk ve önemli "
                       "müşteri geri bildirimi sonrasında 15 gün içinde eklenir."))
    k.sayfa("Bilgi Envanteri", ["No", "Bilgi Alanı", "Bilgi Türü", "Kritik Süreç", "Bilgiye Sahip Rol(ler)",
            "Kayıp Riski", "Saklama Yöntemi", "Uygulama ve Paylaşma Yöntemi", "Güncelleme İhtiyacı / Yeni Kaynak",
            "Sorumlu (rol)", "Son Gözden Geçirme"],
            [["B-01", "ÖRNEK — Isıl işlem sonrası çarpılma düzeltme yöntemi", "Deneyime dayalı", "Mil işleme",
              "Usta operatör", "Yüksek", "Fotoğraflı iş talimatı", "Yeni operatöre usta yanında 2 hafta eğitim",
              "", "Üretim Şefi", ""]],
            listeler={"Bilgi Türü": ["Deneyime dayalı", "Eğitim ve öğrenmeyle edinilen",
                                     "Yöntem ve ürüne gömülü", "Dokümante veya dijital"],
                      "Kayıp Riski": ["Yüksek", "Orta", "Düşük"]}, bos_satir=40)
    k.sayfa("Ders Alınanlar", ["Tarih", "Kaynak", "Öğrenilen Ders", "Paylaşım Yöntemi", "Güncellenen Doküman",
            "Sorumlu (rol)"], [],
            listeler={"Kaynak": ["Proje kapanışı", "Uygunsuzluk", "Müşteri geri bildirimi", "Başarılı uygulama",
                                 "Dış kaynak (seminer / standart)"]}, bos_satir=40)
    return k.kaydet(yol)


# ---------------------------------------------------------------- mulkiyet
def mulkiyet(bilgi, yol):
    k = _kayit(bilgi, "mulkiyet")
    k.bilgi_sayfasi(
        aciklama=("Madde 8.5.3: kuruluşun kontrolündeki veya kullandığı müşteri ve dış tedarikçi mülkiyetinin "
                  "tanımlanması, doğrulanması, korunması ve muhafazası. Mülk kaybolur, hasar görür veya kullanıma "
                  "uygun olmadığı anlaşılırsa sahibine bildirilir ve ne olduğu dokümante bilgi olarak saklanır. "
                  "Mülk; malzeme, bileşen, araç-gereç ve ekipman, tesis, fikri mülkiyet ve kişisel veri olabilir."),
        kullanim_notu=("Kişisel veri içeren müşteri mülkünde kayıp veya yetkisiz erişim, KVKK veri ihlali bildirim "
                       "süreciyle birlikte yürütülür (bildirim süresi Kurul kararından teyit edilir: [TEYİT]). "
                       "'Bildirim Süresi (gün)' formüldür."))
    k.sayfa("Mülkiyet Listesi", ["No", "Sahip Türü", "Sahip (kurum)", "Mülk Türü", "Tanım", "Teslim Alma Tarihi",
            "Tanımlama Yöntemi", "Giriş Doğrulaması", "Koruma ve Muhafaza Yöntemi", "Konum", "Sorumlu (rol)",
            "Durum"],
            [["M-01", "Müşteri", "ÖRNEK — Kurumsal müşteri", "Araç-gereç ve ekipman", "Müşteriye ait kalıp",
              "", "Kalıp üzerinde müşteri kodu etiketi", "Görsel kontrol ve ölçü", "Kapalı rafta, yağlanmış",
              "Kalıphane", "Kalıphane Sorumlusu", "Kullanımda"]],
            listeler={"Sahip Türü": ["Müşteri", "Dış tedarikçi"],
                      "Mülk Türü": ["Malzeme veya bileşen", "Araç-gereç ve ekipman", "Tesis",
                                    "Fikri mülkiyet", "Kişisel veri"],
                      "Durum": ["Kullanımda", "İade edildi", "Kayıp veya hasarlı"]}, bos_satir=40)
    k.sayfa("Kayıp ve Hasar Bildirimleri", ["Tespit Tarihi", "Mülk No", "Durum Türü", "Açıklama",
            "Sahibine Bildirim Tarihi", "Bildirim Süresi (gün)", "Bildirim Yöntemi", "Alınan Aksiyon", "DÖF No"], [],
            listeler={"Durum Türü": ["Kayıp", "Hasar", "Kullanıma uygun değil"],
                      "Bildirim Yöntemi": ["Resmi yazı", "E-posta", "Toplantı tutanağı"]},
            formuller={"Bildirim Süresi (gün)": '=IF(OR([Tespit Tarihi]{r}="",[Sahibine Bildirim Tarihi]{r}=""),"",'
                                                '[Sahibine Bildirim Tarihi]{r}-[Tespit Tarihi]{r})'},
            bos_satir=20)
    return k.kaydet(yol)


# ---------------------------------------------------------------- memnuniyet
def memnuniyet(bilgi, yol):
    k = _kayit(bilgi, "memnuniyet")
    k.bilgi_sayfasi(
        aciklama=("Madde 8.2.1 c (şikâyetler dahil müşteri geri bildirimi) ve 9.1.2 (müşteri memnuniyetinin "
                  "izlenmesi; bilgi elde etme, izleme ve gözden geçirme yöntemleri). Hedef yanıt tarihi ve süre "
                  "durumu iş günüyle formülle hesaplanır. Şikâyetler uygunsuzluk kaynağı olabilir; uygunsuzluk "
                  "ise DÖF numarası yazılır."),
        kullanim_notu=("Müşteri adı yerine kurum veya segment yazılır; kişi adı, telefon ve e-posta bu listeye "
                       "girmez. ISO 10002 şikâyet yönetimi de kapsamdaysa şikâyet satırları o standardın şikâyet "
                       "kaydında tutulur ve bu sayfa yalnız geri bildirim ve memnuniyet için kullanılır."))
    k.sayfa("Geri Bildirimler", ["No", "Alış Tarihi", "Kanal", "Müşteri (kurum / segment)", "Tür",
            "Ürün / Hizmet", "Konu", "Öncelik", "Hedef Yanıt Süresi (iş günü)", "Hedef Yanıt Tarihi",
            "Yanıt Tarihi", "Yanıt Süresi (iş günü)", "Süre Durumu", "Uygunsuzluk mu?", "DÖF No", "Sonuç", "Durum"],
            [["GB-01", "", "E-posta", "ÖRNEK — Kurumsal müşteri", "Şikâyet", "Flanşlı mil", "Ölçü dışı parti",
              "Yüksek"] + [""] * 9],
            listeler={"Kanal": ["Telefon", "E-posta", "Web formu", "Toplantı", "Sosyal medya", "Saha ziyareti"],
                      "Tür": ["Şikâyet", "Öneri", "Övgü", "Bilgi talebi", "Garanti talebi"],
                      "Öncelik": ["Yüksek", "Orta", "Düşük"], "Uygunsuzluk mu?": EVET_HAYIR, "Durum": DURUM},
            formuller={"Hedef Yanıt Süresi (iş günü)": '=IF([Öncelik]{r}="","",IF([Öncelik]{r}="Yüksek",2,IF([Öncelik]{r}="Orta",5,10)))',
                       "Hedef Yanıt Tarihi": '=IF(OR([Alış Tarihi]{r}="",[Hedef Yanıt Süresi (iş günü)]{r}=""),"",'
                                             'WORKDAY([Alış Tarihi]{r},[Hedef Yanıt Süresi (iş günü)]{r}))',
                       "Yanıt Süresi (iş günü)": '=IF(OR([Alış Tarihi]{r}="",[Yanıt Tarihi]{r}=""),"",'
                                                 'NETWORKDAYS([Alış Tarihi]{r},[Yanıt Tarihi]{r})-1)',
                       "Süre Durumu": '=IF([Hedef Yanıt Tarihi]{r}="","",IF([Yanıt Tarihi]{r}="",'
                                      'IF(TODAY()>[Hedef Yanıt Tarihi]{r},"Gecikti","Bekliyor"),'
                                      'IF([Yanıt Tarihi]{r}<=[Hedef Yanıt Tarihi]{r},"Süresinde","Gecikti")))'},
            durum_sutunu="Durum", bos_satir=80,
            notlar={"Öncelik": "Yüksek: ürün güvenliği, teslim durması veya birden çok parti. Orta: tek partide "
                               "uygunsuzluk. Düşük: bilgi talebi, öneri."})
    k.sayfa("Memnuniyet Ölçümü", ["Dönem", "Yöntem", "Müşteri Segmenti", "Gönderilen", "Yanıt Alınan",
            "Yanıt Oranı %", "Ortalama Puan (1-5)", "Hedef Puan", "Hedefe Ulaşıldı mı?", "Öne Çıkan Bulgular",
            "Aksiyon (Risk / Fırsat veya DÖF No)"], [],
            listeler={"Yöntem": ["Anket", "Müşteri toplantısı", "Teslim sonrası geri bildirim", "Pazar payı analizi",
                                 "Övgü ve şikâyet analizi", "Garanti talebi analizi", "Bayi raporu", "Sosyal medya"]},
            formuller={"Yanıt Oranı %": '=IF(OR([Gönderilen]{r}="",[Gönderilen]{r}=0,[Yanıt Alınan]{r}=""),"",'
                                        'ROUND([Yanıt Alınan]{r}/[Gönderilen]{r}*100,0))',
                       "Hedefe Ulaşıldı mı?": '=IF(OR([Ortalama Puan (1-5)]{r}="",[Hedef Puan]{r}=""),"",'
                                              'IF([Ortalama Puan (1-5)]{r}>=[Hedef Puan]{r},"Evet","Hayır"))'},
            bos_satir=24)
    _tarih_bicimi(k, "Geri Bildirimler", ["Alış Tarihi", "Hedef Yanıt Tarihi", "Yanıt Tarihi"])
    k.ozet_sayfasi("Özet", "Geri Bildirimler", "Tür", ["Şikâyet", "Öneri", "Övgü", "Bilgi talebi", "Garanti talebi"])
    return k.kaydet(yol)


# ---------------------------------------------------------------- uygunsuz
UO_KARAR = ["Düzeltme", "Ayırma veya sınırlama", "İade", "Sunumun askıya alınması",
            "Müşterinin bilgilendirilmesi", "Özel kabul (imtiyaz)"]


def uygunsuz(bilgi, yol):
    k = _kayit(bilgi, "uygunsuz")
    k.bilgi_sayfasi(
        aciklama=("Madde 8.7.1–8.7.2: şartlara uymayan çıktıların tanımlanması ve istenmeyen kullanım veya "
                  "teslimatın önlenmesi; teslim sonrası veya hizmet sunumu sırasında ya da sonrasında belirlenen "
                  "uygunsuzluklar dahil. Saklanan bilgi: uygunsuzluğun niteliği, alınan aksiyon, alınan özel "
                  "kabuller ve uygunsuzlukla ilgili aksiyona karar veren yetkili."),
        kullanim_notu=("Düzeltilen çıktının şartlara uygunluğu yeniden doğrulanır ('Düzeltme Sonrası Doğrulama'). "
                       "Tekrarlayan veya müşteriye ulaşan uygunsuzlukta DÖF açılır. Özel kabulde müşteri onayı "
                       "gerekiyorsa onay referansı yazılmadan sevk yapılmaz."))
    k.sayfa("Uygun Olmayan Çıktılar", ["No", "Tespit Tarihi", "Tespit Yeri", "Ürün / Hizmet", "Parti / Sipariş / İş No",
            "Miktar", "Uygunsuzluğun Niteliği", "İhlal Edilen Şart", "Karar", "Karar Veren Yetkili (rol)",
            "Özel Kabul / Müşteri Onayı Referansı", "Düzeltme Sonrası Doğrulama", "DÖF Gerekli mi?", "DÖF No",
            "Durum"],
            [["UO-01", "", "Final kontrol", "ÖRNEK — Flanşlı mil", "", "", "Çap toleransın 0,03 mm üstünde",
              "Teknik resim ölçü toleransı", "Düzeltme", "Kalite Yöneticisi", "", "", "", "", "Açık"]],
            listeler={"Tespit Yeri": ["Giriş kontrol", "Proses kontrol", "Final kontrol", "Teslim sonrası",
                                      "Hizmet sunumu sırasında", "Hizmet sonrasında", "Müşteri bildirimi"],
                      "Karar": UO_KARAR, "Düzeltme Sonrası Doğrulama": ["Uygun", "Uygun Değil", "Uygulanamaz"],
                      "DÖF Gerekli mi?": EVET_HAYIR, "Durum": DURUM},
            durum_sutunu="Durum", bos_satir=80)
    k.ozet_sayfasi("Özet", "Uygun Olmayan Çıktılar", "Karar", UO_KARAR)
    return k.kaydet(yol)


# ---------------------------------------------------------------- serbest
def serbest(bilgi, yol):
    k = _kayit(bilgi, "serbest")
    k.bilgi_sayfasi(
        aciklama=("Madde 8.6: ürün ve hizmet şartlarının karşılandığını uygun aşamalarda doğrulayan planlı "
                  "düzenlemeler. Serbest bırakma kanıtı kabul kriterlerine uygunluğu ve serbest bırakmayı "
                  "yetkilendiren kişiye izlenebilirliği içerir. Planlı düzenlemeler tamamlanmadan serbest "
                  "bırakma yalnız ilgili yetkili ve uygulanabilirse müşteri onayıyla yapılır."),
        kullanim_notu=("'Sevke Uygun mu?' formüldür. Erken serbest bırakmada onay referansı boşsa sonuç 'Hayır' "
                       "kalır. Hizmetlerde teslim tutanağı veya hizmet kabul formu kanıt olarak gösterilir."))
    k.sayfa("Serbest Bırakma", ["Kayıt No", "Tarih", "Ürün / Hizmet", "Parti / Sipariş / İş No",
            "Planlanan Kontroller Tamamlandı mı?", "Kabul Kriterine Uygunluk Kanıtı", "Sonuç",
            "Serbest Bırakan (rol)", "Erken Serbest Bırakma mı?", "Erken Serbest Bırakma Onayı (yetkili / müşteri)",
            "Sevke Uygun mu?", "Not"],
            [["SB-01", "", "ÖRNEK — Flanşlı mil", "", "Evet", "Final kontrol raporu", "Uygun", "Kalite Teknisyeni",
              "Hayır", "", "", ""]],
            listeler={"Planlanan Kontroller Tamamlandı mı?": EVET_HAYIR, "Sonuç": ["Uygun", "Uygun Değil", "Şartlı"],
                      "Erken Serbest Bırakma mı?": EVET_HAYIR},
            formuller={"Sevke Uygun mu?": '=IF(AND([Planlanan Kontroller Tamamlandı mı?]{r}="",[Sonuç]{r}=""),"",'
                                          'IF(AND([Planlanan Kontroller Tamamlandı mı?]{r}="Evet",[Sonuç]{r}="Uygun"),"Evet",'
                                          'IF(AND([Erken Serbest Bırakma mı?]{r}="Evet",[Erken Serbest Bırakma Onayı (yetkili / müşteri)]{r}<>""),'
                                          '"Onaylı istisna","Hayır")))'},
            bos_satir=100)
    return k.kaydet(yol)


# ---------------------------------------------------------------- degisiklik
def degisiklik(bilgi, yol):
    k = _kayit(bilgi, "degisiklik")
    k.bilgi_sayfasi(
        aciklama=("Madde 6.3 (KYS değişikliklerinin planlanması), 8.1 (planlı değişikliklerin kontrolü, istenmeyen "
                  "değişikliklerin sonuçlarının gözden geçirilmesi), 8.3.6 (tasarım değişiklikleri) ve 8.5.6 "
                  "(üretim ve hizmet sunumundaki değişikliklerin gözden geçirilmesi; sonuç, yetkilendiren ve "
                  "aksiyonlar saklanır). "
                  + _m(bilgi, "ISO 9001:2026 6.3 a–g: amaç ve olası sonuçlar, KYS bütünlüğü, kaynak ve bilgi, "
                       "sorumluluk ve yetki, iletişim, etkinliğin izlenmesi ve değerlendirilmesi, sonuçların "
                       "gözden geçirilmesi.",
                       "ISO 9001:2015 6.3 a–d zorunludur; iletişim, etkinlik izleme ve sonuç gözden geçirme "
                       "sütunları 2026 geçişine hazırlık için tutulur.")),
        kullanim_notu="Değişiklik uygulanmadan önce risk ve fırsatlar, süreç kartı ve etkilenen dokümanlar kontrol edilir.")
    k.sayfa("Değişiklikler", ["Değişiklik No", "Talep Tarihi", "Talep Eden (rol)", "Değişiklik Düzeyi", "Tanım",
            "Amaç ve Olası Sonuçlar", "KYS Bütünlüğüne Etkisi", "Kaynak ve Bilgi Uygunluğu",
            "Sorumluluk ve Yetki Değişikliği", "İletişim Planı", "Etkinlik İzleme ve Değerlendirme Yöntemi",
            "Onaylayan (rol)", "Onay Tarihi", "Uygulama Tarihi", "Sonuçların Gözden Geçirilmesi", "Durum"], [],
            listeler={"Değişiklik Düzeyi": ["KYS değişikliği", "Planlı operasyon değişikliği",
                                            "Tasarım değişikliği", "Üretim veya hizmet sunumu değişikliği",
                                            "Planlanmamış değişiklik"],
                      "Durum": DURUM},
            durum_sutunu="Durum", bos_satir=50,
            notlar={"Değişiklik Düzeyi": "Planlanmamış değişiklikte sonuçlar gözden geçirilir ve olumsuz etkiyi "
                                         "azaltma aksiyonu yazılır (8.1)."})
    return k.kaydet(yol)


# ---------------------------------------------------------------- dof
def dof(bilgi, yol):
    k = _kayit(bilgi, "dof")
    k.bilgi_sayfasi(
        aciklama=("Madde 10.2: uygunsuzluğa tepki (kontrol, düzeltme, sonuçlarla ilgilenme), kök neden, benzer "
                  "uygunsuzluğun var olup olmadığı veya oluşup oluşamayacağı, düzeltici faaliyetin etkinliği, "
                  "gerekirse risk ve fırsatların güncellenmesi ve KYS değişikliği. Uygunsuzluğun niteliği, "
                  "aksiyonlar ve düzeltici faaliyet sonuçları saklanır. 'Önleyici faaliyet' ayrı süreç değildir; "
                  "risk ve fırsat sürecinde ele alınır."),
        kullanim_notu=("Etkinlik doğrulaması kapanıştan en az 1, en fazla 3 ay sonra yapılır. Müşteri şikâyeti "
                       "uygunsuzluk kaynağı olabilir (10.2 Not)."))
    k.sayfa("DÖF", ["DÖF No", "Açılış Tarihi", "Kaynak", "İlgili Süreç", "Uygunsuzluk Tanımı",
            "Düzeltme ve Sonuçlarla İlgilenme", "Kök Neden Yöntemi", "Kök Neden",
            "Benzer Uygunsuzluk Var mı / Oluşabilir mi?", "Düzeltici Faaliyet", "Sorumlu", "Termin",
            "Kapanış Tarihi", "Etkinlik Doğrulama", "Risk ve Fırsatlar Güncellendi mi?",
            "KYS Değişikliği Gerekli mi?", "Durum"], [],
            listeler={"Kaynak": ["İç tetkik", "Dış tetkik", "Müşteri şikâyeti", "Uygun olmayan çıktı",
                                 "Süreç performansı", "Tedarikçi", "Yönetimin gözden geçirmesi", "Kalibrasyon sapması"],
                      "Kök Neden Yöntemi": ["5 Neden", "Balık kılçığı", "8D", "Hata ağacı"],
                      "Benzer Uygunsuzluk Var mı / Oluşabilir mi?": EVET_HAYIR,
                      "Etkinlik Doğrulama": ["Etkin", "Etkin değil", "Bekliyor"],
                      "Risk ve Fırsatlar Güncellendi mi?": EVET_HAYIR, "KYS Değişikliği Gerekli mi?": EVET_HAYIR,
                      "Durum": DURUM},
            durum_sutunu="Durum", bos_satir=60)
    return k.kaydet(yol)


# ---------------------------------------------------------------- dokuman
def dokuman(bilgi, yol):
    k = _kayit(bilgi, "dokuman")
    k.bilgi_sayfasi(aciklama=("Madde 7.5: iç ve dış kaynaklı dokümante bilginin ana listesi (dış kaynaklı: "
                              "müşteri teknik resim ve şartnameleri, standartlar, mevzuat, tedarikçi sertifikaları)."),
                    kullanim_notu="Yol gösterici (kodsuz) dosyalar bu listeye girmez — bilinçli tercihtir.")
    k.sayfa("İç Kaynaklı", ["Doküman Kodu", "Doküman Adı", "Tür", "Sahibi", "Yürürlük Tarihi",
            "Revizyon No", "Revizyon Tarihi", "Son Gözden Geçirme", "Dağıtım", "Saklama Süresi", "Durum"],
            [], listeler={"Durum": ["Yürürlükte", "Revizyonda", "İptal"]}, bos_satir=80)
    k.sayfa("Dış Kaynaklı", ["No", "Doküman / Standart / Mevzuat / Müşteri Şartnamesi", "Kaynak", "Sürüm / Tarih",
            "Güncellik Kontrolü", "Bulunduğu Yer"], [], bos_satir=30)
    return k.kaydet(yol)


# ---------------------------------------------------------------- hedef
def hedef(bilgi, yol):
    k = _kayit(bilgi, "hedef")
    k.bilgi_sayfasi(
        aciklama=("Madde 6.2.1–6.2.2: ilgili fonksiyon, düzey ve süreçlerde kalite politikasıyla tutarlı, "
                  "ölçülebilir, uygulanabilir şartları dikkate alan, izlenen, duyurulan, güncellenen ve ürün ve "
                  "hizmet uygunluğu ile müşteri memnuniyetiyle ilgili kalite hedefleri; ne yapılacağı, kaynak, "
                  "sorumlu, termin ve sonuçların nasıl değerlendirileceği."),
        kullanim_notu="Gerçekleşen sütunu 'İzleme Sıklığı'na göre güncellenir; 'İlerleme %' formüldür.")
    k.sayfa("Hedefler", ["No", "Düzey", "Fonksiyon / Süreç", "İlgili Politika Taahhüdü", "Kalite Hedefi",
            "Gösterge", "Birim", "Başlangıç Değeri", "Hedef Değer", "Gerçekleşen", "İlerleme %",
            "Ne Yapılacak", "Kaynak", "Sorumlu", "Termin", "Değerlendirme Yöntemi", "İzleme Sıklığı",
            "Duyurulduğu Kanal", "Durum"],
            [["KH-01", "Operasyonel", "Satış ve sevkiyat", "Müşteri şartlarını karşılama",
              "ÖRNEK — Termininde teslim oranını artırmak", "Termininde teslim edilen sipariş / toplam sipariş",
              "%", "", "", "", "", "", "", "", "", "Aylık performans göstergesi raporu", "Aylık", "Bölüm panosu", "Açık"]],
            listeler={"Düzey": ["Stratejik", "Taktik", "Operasyonel"], "Durum": DURUM,
                      "İzleme Sıklığı": ["Aylık", "3 aylık", "6 aylık", "Yıllık"]},
            formuller={"İlerleme %": '=IF(OR([Başlangıç Değeri]{r}="",[Hedef Değer]{r}="",[Gerçekleşen]{r}="",'
                                     '[Hedef Değer]{r}=[Başlangıç Değeri]{r}),"",'
                                     'ROUND(([Gerçekleşen]{r}-[Başlangıç Değeri]{r})/([Hedef Değer]{r}-[Başlangıç Değeri]{r})*100,0))'},
            isi_haritasi=["İlerleme %"], durum_sutunu="Durum", bos_satir=25)
    return k.kaydet(yol)


# ---------------------------------------------------------------- kontrol
def kontrol(bilgi, yol):
    k = _kayit(bilgi, "kontrol")
    k.bilgi_sayfasi(
        aciklama=("Madde 8.1 b–d, 8.5.1 c, f, g ve 8.6: ürün ve hizmet kabul kriterleri, uygun aşamalarda izleme "
                  "ve ölçme, sonradan doğrulanamayan çıktı üreten süreçlerin (özel proses) validasyonu ve periyodik "
                  "revalidasyonu, insan hatasını önleme önlemleri. Hizmet kuruluşunda kontrol noktası hizmet adımı, "
                  "karakteristik hizmet kalite ölçütüdür."),
        kullanim_notu=("Kontrol noktasındaki ölçüm kaynağı Kalibrasyon Takip Listesindeki cihaz numarasıyla "
                       "yazılır. 'Sonraki Validasyon' formüldür; proses parametresi, ekipman veya malzeme "
                       "değiştiğinde süre beklenmeden revalidasyon yapılır."))
    k.sayfa("Kontrol Planı", ["Süreç / Aşama", "Ürün / Hizmet", "Kontrol Edilen Karakteristik",
            "Spesifikasyon / Kabul Kriteri", "Kontrol Yöntemi", "Ölçüm Kaynağı (Cihaz No)", "Numune ve Sıklık",
            "Sorumlu (rol)", "Kayıt", "Uygunsuzlukta Reaksiyon", "İnsan Hatasını Önleme Önlemi", "Özel Proses mi?"],
            [["ÖRNEK — Talaşlı imalat", "Flanşlı mil", "Mil çapı", "Ø40 h7", "Ölçüm", "C-01",
              "Her 20 parçada 1", "Operatör", "Proses kontrol kartı", "Üretimi durdur, son 20 parçayı ayır",
              "Mastar ile kullanım öncesi doğrulama", "Hayır"]],
            listeler={"Özel Proses mi?": EVET_HAYIR, "Kontrol Yöntemi": ["Ölçüm", "Görsel kontrol", "Fonksiyon testi",
                                                                         "Hizmet adımı kontrolü", "Belge kontrolü"]},
            bos_satir=60)
    k.sayfa("Özel Proses Validasyonu", ["Proses", "Neden Sonradan Doğrulanamıyor", "Validasyon Yöntemi",
            "Onaylı Parametreler", "Yetkin Personel Şartı", "Son Validasyon", "Revalidasyon Sıklığı (ay)",
            "Sonraki Validasyon", "Revalidasyon Tetikleyicileri", "Sorumlu (rol)"],
            [["ÖRNEK — Isıl işlem (fason)", "Sertlik derinliği tahribatsız ölçülemez", "Numune kesiti ve "
              "metalografik inceleme", "[DOLDURULACAK: fırın sıcaklığı ve süre aralığı]", "Fasoncu operatör sertifikası",
              "", 12, "", "Fırın değişimi, malzeme değişimi, ardışık 2 ret", "Kalite Yöneticisi"]],
            formuller={"Sonraki Validasyon": '=IF(OR([Son Validasyon]{r}="",[Revalidasyon Sıklığı (ay)]{r}=""),"",'
                                             'EDATE([Son Validasyon]{r},[Revalidasyon Sıklığı (ay)]{r}))'},
            bos_satir=15)
    _tarih_bicimi(k, "Özel Proses Validasyonu", ["Son Validasyon", "Sonraki Validasyon"])
    return k.kaydet(yol)


# ---------------------------------------------------------------- izleme
def izleme(bilgi, yol):
    k = _kayit(bilgi, "izleme")
    k.bilgi_sayfasi(
        aciklama=("Madde 9.1.1 (neyin, hangi yöntemle, ne zaman izlenip ölçüleceği ve ne zaman analiz edileceği; "
                  "sonuç kanıtı saklanır) ve 9.1.3 (analiz ve değerlendirme). "
                  + _m(bilgi, "ISO 9001:2026 9.1.3'te risk aksiyonlarının ve fırsat aksiyonlarının etkinliği ayrı "
                       "değerlendirilir.", "ISO 9001:2015 9.1.3'te risk ve fırsat aksiyonlarının etkinliği tek "
                       "kalemdir.")),
        kullanim_notu=("Her gösterge bir sürece ve gerekiyorsa kalite hedefine bağlanır. 'Yıllık Ortalama' ve "
                       "'Hedefe Ulaşıldı mı?' formüldür. Analiz sonuçları yönetimin gözden geçirmesine girdi olur."))
    k.sayfa("Gösterge Planı", ["No", "Süreç", "Ne İzlenir / Ölçülür", "Gösterge ve Formülü", "Yön", "Yöntem",
            "Veri Kaynağı", "Ölçüm Sıklığı", "Analiz Sıklığı", "Hedef", "Aksiyon Eşiği", "Sorumlu (rol)",
            "Raporlandığı Yer"],
            [["G-01", "ÖRNEK — Sevkiyat", "Teslim performansı", "Termininde teslim edilen sipariş / toplam sipariş × 100",
              "Büyük daha iyi", "ERP sevk raporu", "ERP", "Aylık", "3 aylık", "", "", "Lojistik Şefi",
              "Yönetimin gözden geçirmesi"]],
            listeler={"Yön": ["Büyük daha iyi", "Küçük daha iyi"],
                      "Ölçüm Sıklığı": ["Günlük", "Haftalık", "Aylık", "3 aylık", "Yıllık"],
                      "Analiz Sıklığı": ["Aylık", "3 aylık", "6 aylık", "Yıllık"]}, bos_satir=30)
    k.sayfa("Aylık Sonuçlar", ["Gösterge No", "Yıl"] + AYLAR + ["Yıllık Ortalama", "Hedef", "Yön",
            "Hedefe Ulaşıldı mı?"], [],
            listeler={"Yön": ["Büyük daha iyi", "Küçük daha iyi"]},
            formuller={"Yıllık Ortalama": '=IF(COUNT([Oca]{r}:[Ara]{r})=0,"",ROUND(AVERAGE([Oca]{r}:[Ara]{r}),2))',
                       "Hedefe Ulaşıldı mı?": '=IF(OR([Yıllık Ortalama]{r}="",[Hedef]{r}="",[Yön]{r}=""),"",'
                                              'IF([Yön]{r}="Büyük daha iyi",IF([Yıllık Ortalama]{r}>=[Hedef]{r},"Evet","Hayır"),'
                                              'IF([Yıllık Ortalama]{r}<=[Hedef]{r},"Evet","Hayır")))'},
            bos_satir=30)
    if bilgi.get("surum") == "2015":
        konular = ["a) Ürün ve hizmet uygunluğu", "b) Müşteri memnuniyeti düzeyi",
                   "c) KYS performansı ve etkinliği", "d) Planlamanın etkin uygulanması",
                   "e) Risk ve fırsat aksiyonlarının etkinliği", "f) Dış tedarikçi performansı",
                   "g) KYS'de iyileştirme ihtiyacı"]
    else:
        konular = ["a) Ürün ve hizmet uygunluğu", "b) Müşteri memnuniyeti",
                   "c) KYS performansı ve etkinliği", "d) Planlama uygulamasının etkinliği",
                   "e) Risk aksiyonlarının etkinliği", "f) Fırsat aksiyonlarının etkinliği",
                   "g) Dış tedarikçi performansı", "h) KYS'de iyileştirme ihtiyacı"]
    k.sayfa("Analiz ve Değerlendirme", ["Konu (9.1.3)", "Veri Kaynağı", "Analiz Yöntemi", "Dönem", "Sonuç",
            "Yönetimin Gözden Geçirmesine Aktarıldı mı?"],
            [[kn, "", "", "", "", ""] for kn in konular],
            listeler={"Analiz Yöntemi": ["Trend analizi", "Pareto", "Kontrol grafiği", "Karşılaştırma (hedef)",
                                         "Nitel değerlendirme"],
                      "Yönetimin Gözden Geçirmesine Aktarıldı mı?": EVET_HAYIR},
            genislikler=[44, 30, 22, 14, 50, 22])
    return k.kaydet(yol)


# ---------------------------------------------------------------- egitim
def egitim(bilgi, yol):
    k = _kayit(bilgi, "egitim")
    farkindalik = "kalite politikası, katkı, uymamanın sonuçları, ilgili kalite hedefleri" + _m(
        bilgi, " ve kurumsal kalite kültürü ile etik davranış (7.3 a–e)", " (7.3 a–d)")
    k.bilgi_sayfasi(
        aciklama=("Madde 7.2–7.3: KYS performansını etkileyen işleri yapan kişilerin gerekli yetkinliği, eğitim "
                  "ve deneyim temelinde yetkinliğin sağlanması, aksiyonların etkinliğinin değerlendirilmesi; "
                  "farkındalık konuları: " + farkindalik + ". Yetkinlik kanıtı saklanır."),
        kullanim_notu=("Gerçekleşen eğitim katılımı bu plana değil katılım formlarına işlenir; plan satırları "
                       "gerçekleşmemiş eğitim için 'Tamamlandı' yazılarak doldurulmaz."))
    k.sayfa("Yetkinlik Matrisi", ["Rol / Görev", "KYS Sorumluluğu", "Gerekli Eğitim (öğrenim)",
            "Gerekli Deneyim", "Gerekli Nitelik / Belge", "Gerekli Eğitim (kurs)", "Tekrar Sıklığı (ay)",
            "Etkinlik Değerlendirme Yöntemi"],
            [["ÖRNEK — Final kontrol teknisyeni", "Serbest bırakma kararı", "Teknik lise veya önlisans",
              "1 yıl ölçüm deneyimi", "", "Ölçüm tekniği ve teknik resim okuma", 24, "Uygulamalı sınav"]],
            bos_satir=25)
    k.sayfa("Farkındalık Konuları", ["Konu", "Hedef Grup (rol)", "Yöntem", "Sıklık (ay)"],
            [["Kalite politikası ve hedefler", "Tüm çalışanlar", "Oryantasyon ve pano", 12],
             ["Kendi işinin ürün uygunluğuna katkısı ve uymamanın sonuçları", "Üretim ve hizmet personeli",
              "Bölüm toplantısı", 6]]
            + ([["Kalite kültürü ve etik davranış ilkeleri", "Tüm çalışanlar ve yöneticiler", "Eğitim ve vaka "
                 "tartışması", 12]] if bilgi.get("surum") != "2015" else []),
            bos_satir=10)
    k.sayfa("Yıllık Plan", ["Eğitim Konusu", "Hedef Grup (rol)", "Eğitimci", "Süre (saat)"] + AYLAR +
            ["Durum"], [], listeler={**{a: ["P", "G", ""] for a in AYLAR},
                                     "Durum": ["Planlandı", "Tamamlandı", "Ertelendi"]}, bos_satir=25)
    return k.kaydet(yol)


# ---------------------------------------------------------------- tetkik
def tetkik(bilgi, yol):
    k = _kayit(bilgi, "tetkik")
    k.bilgi_sayfasi(
        aciklama=("Madde 9.2.1–9.2.2: KYS'nin kuruluşun kendi şartlarına ve standarda uygunluğunu, etkin "
                  "uygulanıp sürdürüldüğünü belirlemek için planlı iç tetkik programı. Süreçlerin önemi, önceki "
                  "tetkik sonuçları ve kuruluşu etkileyen değişiklikler sıklığı belirler. Tetkikçi kendi işini "
                  "tetkik etmez; sonuçlar ilgili yöneticilere raporlanır."),
        kullanim_notu="Tüm maddeler ve tüm süreçler yılda en az bir kez tetkik edilir; yüksek riskli süreç 6 ayda bir.")
    if bilgi.get("surum") == "2015":
        maddeler = ["4 Bağlam, ilgili taraflar ve kapsam", "4.4 Süreçler ve etkileşimleri",
                    "5 Liderlik, müşteri odağı ve kalite politikası", "6.1 Risk ve fırsatlar",
                    "6.2 Kalite hedefleri", "6.3 Değişikliklerin planlanması",
                    "7.1 Kaynaklar (altyapı, ortam, ölçüm, bilgi)", "7.2–7.4 Yetkinlik, farkındalık, iletişim",
                    "7.5 Dokümante bilgi", "8.2 Ürün ve hizmet şartları", "8.3 Tasarım ve geliştirme",
                    "8.4 Dış kaynaklı süreç, ürün ve hizmetler", "8.5 Üretim ve hizmet sunumu",
                    "8.6–8.7 Serbest bırakma ve uygun olmayan çıktı", "9.1 İzleme, ölçme ve müşteri memnuniyeti",
                    "9.3 Yönetimin gözden geçirmesi", "10.2 Uygunsuzluk ve DÖF", "10.3 Sürekli iyileştirme"]
    else:
        maddeler = ["4 Bağlam, ilgili taraflar ve kapsam", "4.4 Süreçler ve etkileşimleri",
                    "5 Liderlik, müşteri odağı, kalite kültürü ve politika", "6.1.2 Riskler",
                    "6.1.3 Fırsatlar", "6.2 Kalite hedefleri", "6.3 Değişikliklerin planlanması",
                    "7.1 Kaynaklar (altyapı, ortam, ölçüm, bilgi)", "7.2–7.4 Yetkinlik, farkındalık, iletişim",
                    "7.5 Dokümante bilgi", "8.2 Ürün ve hizmet şartları", "8.3 Tasarım ve geliştirme",
                    "8.4 Dış kaynaklı süreç, ürün ve hizmetler", "8.5 Üretim ve hizmet sunumu",
                    "8.6–8.7 Serbest bırakma ve uygun olmayan çıktı", "9.1 İzleme, ölçme ve müşteri memnuniyeti",
                    "9.3 Yönetimin gözden geçirmesi", "10.1 Sürekli iyileştirme", "10.2 Uygunsuzluk ve DÖF"]
    k.sayfa("Program", ["Madde / Süreç", "Bölüm", "Tetkikçi (rol)"] + AYLAR + ["Rapor No", "Bulgu Sayısı"],
            [[m, "", ""] + [""] * 14 for m in maddeler],
            listeler={a: ["P", "G", ""] for a in AYLAR}, bos_satir=8)
    k.sayfa("Tetkikçiler", ["Tetkikçi (rol)", "Yetkinlik Kanıtı", "Tetkik Edemeyeceği Alan (tarafsızlık)",
            "Son Tetkik Eğitimi Yılı"],
            [["ÖRNEK — Planlama Şefi", "ISO 9001 iç tetkikçi eğitimi, ISO 19011 rehberliği", "Planlama süreci", ""]],
            bos_satir=10)
    return k.kaydet(yol)


URETICI = {"surec": surec, "riskfirsat": riskfirsat, "yasal": yasal, "musteri": musteri, "tasarim": tasarim,
           "tedarikci": tedarikci, "kalibrasyon": kalibrasyon, "altyapi": altyapi, "bilgi": bilgi_envanteri,
           "mulkiyet": mulkiyet, "memnuniyet": memnuniyet, "uygunsuz": uygunsuz, "serbest": serbest,
           "degisiklik": degisiklik, "baglam": baglam, "dof": dof, "dokuman": dokuman, "hedef": hedef,
           "kontrol": kontrol, "izleme": izleme, "egitim": egitim, "tetkik": tetkik}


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
    ap.add_argument("--surum", default=None, choices=["2015", "2026"],
                    help="hedef standart sürümü; boşsa profildeki iso-9001 surum alanı, o da yoksa 2026")
    ap.add_argument("--onek", default=VARSAYILAN_ONEK)
    ap.add_argument("--kodlar", default="{}", help='JSON: {"tedarikci": "SAT-LS-02", ...}')
    ap.add_argument("--hangi", default="", help="virgüllü anahtar listesi; boşsa hepsi")
    ap.add_argument("--sade", action="store_true", help="mikro kuruluş: yardımcı kayıtları atla")
    a = ap.parse_args()

    try:
        kurulus, sade, profil = hafiza.uretec_kimligi(a.kurulus, a.profil, a.sade)
    except ValueError as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        raise SystemExit(1)

    surum = a.surum
    if surum is None and profil is not None:
        for st in profil.get("standartlar") or []:
            if isinstance(st, dict) and st.get("kod") == "iso-9001" and str(st.get("surum", "")) in STANDARTLAR:
                surum = str(st["surum"])
    surum = surum or VARSAYILAN_SURUM

    try:
        kodlar = json.loads(a.kodlar)
        if not isinstance(kodlar, dict):
            raise ValueError("--kodlar JSON nesnesi olmalı")
    except (json.JSONDecodeError, ValueError) as exc:
        print(f"HATA: Geçersiz --kodlar: {exc}", file=sys.stderr)
        raise SystemExit(1)

    bilgi = dict(kurulus=kurulus, tarih=a.tarih, hazirlayan=a.hazirlayan, onaylayan=a.onaylayan,
                 onek=a.onek, kodlar=kodlar, surum=surum, standart=STANDARTLAR[surum],
                 kapsam=hafiza.profil_kapsam_metni(profil))
    secim = [x.strip() for x in a.hangi.split(",") if x.strip()] or list(URETICI)
    if sade:
        secim = [x for x in secim if x not in SADE_DISI]
    os.makedirs(a.cikti, exist_ok=True)
    for anahtar in secim:
        if anahtar not in URETICI:
            print(f"  ! bilinmeyen: {anahtar}")
            continue
        print(URETICI[anahtar](bilgi, _dosya(bilgi, anahtar, a.cikti)))


if __name__ == "__main__":
    main()
