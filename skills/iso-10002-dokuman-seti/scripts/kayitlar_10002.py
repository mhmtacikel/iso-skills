#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
kayitlar_10002.py — Müşteri Memnuniyeti ve Şikâyet Yönetim Sistemi'nin (ISO 10002;
isteğe bağlı ISO 10001 davranış kodu modülü) tekrar eden Excel kayıtlarını üretir.

Neden var: şikâyet kayıt-takip listesi, öncelik ve yanıt süresi kuralları, çözüm/tazmin
yetki matrisi, performans göstergeleri ve memnuniyet anketi sonuçları her kurulumda
aynı iskeleti taşır ve elle kurulduğunda en sık hata buralarda çıkar (elle yazılmış
öncelik, hesaplanmayan yanıt süresi, kişisel verinin şikâyet listesine yazılması,
yetkisi tanımsız tazmin, uydurma Resmî Gazete künyesi). Bu script iskeleti formülleri
ve açılır listeleriyle kurar; kuruluşa özgü satırları sen doldurursun.

Kullanım:
    python3 kayitlar_10002.py --kurulus "ÖRNEK PERAKENDE A.Ş." --cikti "<klasör>" \\
        --tarih 2026-12-16 --hazirlayan "Müşteri Deneyimi Yöneticisi" --onaylayan "Genel Müdür" \\
        [--kod-modulu] [--onek MMYS] [--kodlar '{"sikayet":"MM-LS-01"}'] \\
        [--hangi sikayet,kpi,...] [--sade] [--profil <proje_profili.json>]

Varsayılan kod öneki "MMYS". Ortak Annex SL kayıtları (baglam -> YS-LS-01,
egitim -> YS-FR-01, dof -> YS-FR-04, dokuman -> YS-FR-05) varsayılan önekte "YS-"
koduyla üretilir.

`kod` (ISO 10001 davranış kodu) kaydı yalnız modül seçildiğinde üretilir:
--kod-modulu verilirse, profilin standartlar listesinde "iso-10001" varsa veya
--hangi içinde açıkça "kod" yazılırsa.

Örnek satırlar "ÖRNEK —" ile başlar; kuruluş doğrulamadan gerçek kayıt sayılmaz.
Şikâyet listelerine ad-soyad, TCKN, telefon, e-posta, adres yazılmaz: şikâyetçi
yalnız müşteri/başvuru referans numarasıyla izlenir (KVKK veri minimizasyonu).
"""

from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hafiza  # noqa: E402
from ys_xlsx import YSKayit  # noqa: E402

STANDART = "ISO 10002:2018"
STANDART_MODUL = "ISO 10002:2018 + ISO 10001:2018"

# anahtar: (tür, sıra, ad) — references/dokuman-listesi.md ile aynı tutulmalı
KAYITLAR = {
    "sikayet":    ("LS", "01", "Şikâyet Kayıt ve Takip Listesi"),
    "kanal":      ("LS", "02", "Şikâyet Kanalları ve Erişilebilirlik Listesi"),
    "yetki":      ("LS", "03", "Çözüm, Tazmin ve Eskalasyon Yetki Matrisi"),
    "yasal":      ("LS", "04", "Yasal ve Düzenleyici Şartlar Listesi"),
    "riskfirsat": ("LS", "05", "Şikâyet Yönetimi Risk ve Fırsat Listesi"),
    "kpi":        ("LS", "06", "Şikâyet Yönetimi Performans Göstergeleri ve Trend Analizi"),
    "memnuniyet": ("LS", "07", "Müşteri Memnuniyeti Ölçüm Sonuçları"),
    "kod":        ("LS", "08", "Davranış Kodu Taahhüt ve Performans Takip Listesi"),
    "baglam":     ("LS", "09", "İç-Dış Hususlar ve İlgili Taraflar Listesi"),
    "dof":        ("LS", "10", "Uygunsuzluk ve Düzeltici Faaliyet Takip Listesi"),
    "dokuman":    ("LS", "11", "Doküman Ana Listesi"),
    "hedef":      ("PN", "02", "Şikâyet Yönetimi ve Müşteri Memnuniyeti Hedefleri"),
    "egitim":     ("PN", "04", "Yıllık Eğitim Planı ve Eğitim Matrisi"),
    "tetkik":     ("PN", "05", "İç Tetkik Programı"),
}

ORTAK_KODLAR = {
    "baglam":  "YS-LS-01",
    "egitim":  "YS-FR-01",
    "dof":     "YS-FR-04",
    "dokuman": "YS-FR-05",
}

# Mikro (sade) kademede birleştirilen kayıtlar (B->): kanal bilgisi şikâyet listesinin
# "Kanallar" sayfasında, yetki matrisi MMYS-PR-03 içindeki tabloda tutulur.
SADE_DISI = {"kanal", "yetki"}

# Davranış kodu modülü (ISO 10001) — yalnız modül seçildiğinde.
MODUL = {"kod"}

VARSAYILAN_ONEK = "MMYS"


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
                   standart=bilgi.get("standart", STANDART),
                   sistem="Müşteri Memnuniyeti ve Şikâyet Yönetim Sistemi",
                   revizyon=bilgi.get("revizyon", "00"), tarih=bilgi.get("tarih", ""),
                   gizlilik=bilgi.get("gizlilik", "İç Kullanım"),
                   hazirlayan=bilgi.get("hazirlayan", ""), onaylayan=bilgi.get("onaylayan", ""),
                   sahip_rol=bilgi.get("sahip_rol", ""),
                   saklama_suresi=bilgi.get("saklama_suresi", ""),
                   durum=bilgi.get("durum", "Taslak"),
                   kapsam=bilgi.get("kapsam", ""))


def _dosya(bilgi, anahtar, cikti):
    return os.path.join(cikti, f"{_kod(bilgi, anahtar)} {KAYITLAR[anahtar][2]}.xlsx")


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
AYLAR = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]
KANAL = ["Yüz yüze / mağaza", "Telefon / çağrı merkezi", "E-posta", "KEP", "Web formu", "Mobil uygulama",
         "Sosyal medya", "Şikâyet platformu", "Posta / dilekçe", "CİMER", "Tüketici hakem heyeti yazısı",
         "Düzenleyici kurum yazısı"]
KATEGORI = ["Ürün kalitesi / ayıp", "Hizmet kalitesi", "Teslimat / süre", "Fatura / ücret / iade",
            "Personel tutumu", "İletişim / bilgilendirme", "Garanti / satış sonrası", "Kişisel veri / gizlilik",
            "Sağlık / güvenlik", "Erişilebilirlik", "Davranış kodu taahhüdü", "Diğer"]
COZUM = ["Para iadesi", "Değişim", "Onarım / yeniden işlem", "İkame ürün / hizmet", "Teknik destek",
         "Bilgilendirme", "Yönlendirme", "Mali yardım", "Tazminat", "Özür", "İyi niyet jesti",
         "Süreç / ürün değişikliği"]  # ISO 10002 Ek G

# ---------------------------------------------------------------- sikayet
# Öncelik (7.5): sağlık/güvenlik/kişisel veri etkisi varsa "Acil"; değilse
# Şiddet (1-3) × Yaygınlık (1-3): >=6 Yüksek, >=3 Orta, diğer Düşük.
ONCELIK = ('=IF([Sağlık / Güvenlik / Kişisel Veri Etkisi]{r}="Evet","Acil",'
           'IF(OR([Şiddet (1-3)]{r}="",[Yaygınlık (1-3)]{r}=""),"",'
           'IF([Şiddet (1-3)]{r}*[Yaygınlık (1-3)]{r}>=6,"Yüksek",'
           'IF([Şiddet (1-3)]{r}*[Yaygınlık (1-3)]{r}>=3,"Orta","Düşük"))))')
KURAL_ARALIK = "'Öncelik Kuralları'!$A$2:$E$5"
HEDEF_BILDIRIM = ('=IF(OR([Alınış Tarihi]{r}="",[Öncelik]{r}=""),"",'
                  'WORKDAY([Alınış Tarihi]{r},VLOOKUP([Öncelik]{r},' + KURAL_ARALIK + ',3,FALSE)))')
HEDEF_YANIT = ('=IF(OR([Alınış Tarihi]{r}="",[Öncelik]{r}=""),"",'
               'WORKDAY([Alınış Tarihi]{r},VLOOKUP([Öncelik]{r},' + KURAL_ARALIK + ',4,FALSE)))')
YANIT_SURESI = ('=IF(OR([Alınış Tarihi]{r}="",[Yanıt Tarihi]{r}=""),"",'
                'NETWORKDAYS([Alınış Tarihi]{r},[Yanıt Tarihi]{r})-1)')
SLA = ('=IF([Hedef Yanıt Tarihi]{r}="","",'
       'IF(AND([Yasal / Sektörel Süre Sonu]{r}<>"",IF([Yanıt Tarihi]{r}="",TODAY(),[Yanıt Tarihi]{r})>[Yasal / Sektörel Süre Sonu]{r}),"Yasal Süre Aşıldı",'
       'IF([Yanıt Tarihi]{r}="",IF(TODAY()>[Hedef Yanıt Tarihi]{r},"Gecikti","Süre İçinde"),'
       'IF([Yanıt Tarihi]{r}<=[Hedef Yanıt Tarihi]{r},"Süre İçinde","Gecikti"))))')
BILDIRIM_DURUMU = ('=IF(OR([Hedef Alındı Bildirimi]{r}="",[Alındı Bildirimi Tarihi]{r}=""),"",'
                   'IF([Alındı Bildirimi Tarihi]{r}<=[Hedef Alındı Bildirimi]{r},"Süre İçinde","Gecikti"))')


def sikayet(bilgi, yol):
    k = _kayit(bilgi, "sikayet")
    k.bilgi_sayfasi(
        aciklama=("ISO 10002 Madde 7.2–7.9 ve 8.1: her şikâyet tekil numarayla kaydedilir (7.2), alındığı "
                  "hemen bildirilir (7.4), önceliklendirilir (7.5), incelenir (7.6), yanıtlanır (7.7–7.8) ve "
                  "şikâyetçi kabul edene veya tüm iç/dış başvuru yolları tükenene kadar izlenir (7.3, 7.9). "
                  "Öncelik, hedef tarihler, yanıt süresi ve süre durumu formüldür; kurallar 'Öncelik "
                  "Kuralları' sayfasından okunur."),
        kullanim_notu=("Bu listeye ad-soyad, TCKN, telefon, e-posta veya adres yazılmaz; şikâyetçi müşteri / "
                       "başvuru referans numarasıyla izlenir, kimlik ve iletişim verisi yetkili sistemde tutulur "
                       "(KVKK). Yasal veya sektörel yanıt süresi olan şikâyette 'Yasal / Sektörel Süre Sonu' "
                       "tarihi girilir; bu süre iç hedeften kısa ise iç hedef geçersizdir."))
    bas = ["Şikâyet No", "Alınış Tarihi", "Kanal", "Şikâyetçi Türü", "Şikâyetçi Referansı (müşteri / başvuru no)",
           "Ürün / Hizmet", "Birim / Şube", "Kategori", "Şikâyet Özeti", "Talep Edilen Çözüm",
           "Sağlık / Güvenlik / Kişisel Veri Etkisi", "Şiddet (1-3)", "Yaygınlık (1-3)", "Öncelik",
           "Anında Yapılan İşlem", "Hedef Alındı Bildirimi", "Alındı Bildirimi Tarihi", "Bildirim Durumu",
           "Sorumlu (rol)", "Hedef Yanıt Tarihi", "Yasal / Sektörel Süre Sonu", "İnceleme ve Kök Neden",
           "Karar / Sunulan Çözüm", "Çözüm Türü", "Yanıt Tarihi", "Yanıt Süresi (iş günü)", "Süre Durumu",
           "Şikâyetçi Kararı Kabul Etti mi?", "Bildirilen Dış Başvuru Yolu", "Üst Yönetime Bildirildi mi?",
           "Kapanış Tarihi", "Memnuniyet (1-5)", "DÖF No", "Durum"]
    ornek = ["ŞK-2026-0001", "", "Telefon / çağrı merkezi", "Tüketici", "[ÖRNEK] M-104233", "ÖRNEK — Beyaz eşya",
             "", "Garanti / satış sonrası", "Onarım için verilen ürün 20 iş günüdür teslim edilmedi",
             "Ürün değişimi", "Hayır", 2, 1] + [""] * 21
    k.sayfa("Şikâyetler", bas, [ornek],
            genislikler=[14, 12, 18, 13, 18, 18, 14, 18, 36, 20, 14, 9, 9, 10, 24, 13, 13, 12, 16, 13, 14,
                         30, 30, 16, 12, 11, 14, 12, 22, 12, 12, 10, 10, 10],
            listeler={"Kanal": KANAL, "Şikâyetçi Türü": ["Tüketici", "Kurumsal müşteri", "Bayi / iş ortağı",
                                                          "Kamu kurumu", "Diğer ilgili taraf"],
                      "Kategori": KATEGORI, "Sağlık / Güvenlik / Kişisel Veri Etkisi": EVET_HAYIR,
                      "Şiddet (1-3)": [1, 2, 3], "Yaygınlık (1-3)": [1, 2, 3], "Çözüm Türü": COZUM,
                      "Şikâyetçi Kararı Kabul Etti mi?": ["Evet", "Hayır", "Yanıt bekleniyor"],
                      "Bildirilen Dış Başvuru Yolu": ["Yok", "Tüketici hakem heyeti", "Tüketici mahkemesi / "
                                                      "arabuluculuk", "Sektör düzenleyici kurumu", "KVKK Kurulu",
                                                      "CİMER", "Sigorta Tahkim Komisyonu", "Diğer"],
                      "Üst Yönetime Bildirildi mi?": EVET_HAYIR,
                      "Memnuniyet (1-5)": [1, 2, 3, 4, 5], "Durum": DURUM},
            formuller={"Öncelik": ONCELIK, "Hedef Alındı Bildirimi": HEDEF_BILDIRIM,
                       "Bildirim Durumu": BILDIRIM_DURUMU, "Hedef Yanıt Tarihi": HEDEF_YANIT,
                       "Yanıt Süresi (iş günü)": YANIT_SURESI, "Süre Durumu": SLA},
            durum_sutunu="Durum", bos_satir=200,
            notlar={"Şikâyetçi Referansı (müşteri / başvuru no)": "Kişisel veri yazmayın: yalnız referans no.",
                    "Şiddet (1-3)": "1: tekil memnuniyetsizlik, 2: maddi kayıp / tekrarlayan, 3: ciddi kayıp, "
                                    "itibar veya yasal sonuç",
                    "Yaygınlık (1-3)": "1: tekil, 2: birden fazla müşteri olası, 3: sistematik / kitlesel",
                    "Yasal / Sektörel Süre Sonu": "Mevzuat veya düzenleyici kurum süresi (TEYİT edilmiş). "
                                                  "Yoksa boş bırakın.",
                    "Alınış Tarihi": "Tarih biçiminde girin (GG.AA.YYYY)."})
    k.sayfa("Öncelik Kuralları", ["Öncelik", "Tanım", "Alındı Bildirimi (iş günü)", "Hedef Yanıt (iş günü)",
                                  "Eskalasyon"],
            [["Acil", "Sağlık, güvenlik veya kişisel veri etkisi olan şikâyet (7.5)", 0, 1,
              "Aynı gün üst yönetime bildirilir (5.4.1 g)"],
             ["Yüksek", "Şiddet × Yaygınlık ≥ 6", 1, 5, "Birim yöneticisi + şikâyet yönetim temsilcisi"],
             ["Orta", "Şiddet × Yaygınlık 3–5", 1, 10, "Şikâyet yönetim temsilcisi"],
             ["Düşük", "Şiddet × Yaygınlık 1–2", 2, 15, "İlk temas noktası"]],
            genislikler=[10, 44, 16, 16, 44],
            notlar={"Hedef Yanıt (iş günü)": "Değerler kuruluş politikasıdır; değiştirirseniz satır sırasını "
                                             "koruyun (formüller A2:E5 aralığını okur). Yasal/sektörel süre "
                                             "daha kısaysa o geçerlidir."})
    _tarih_bicimi(k, "Şikâyetler", ["Alınış Tarihi", "Hedef Alındı Bildirimi", "Alındı Bildirimi Tarihi",
                                     "Hedef Yanıt Tarihi", "Yasal / Sektörel Süre Sonu", "Yanıt Tarihi",
                                     "Kapanış Tarihi"])
    k.ozet_sayfasi("Özet — Kategori", "Şikâyetler", "Kategori", KATEGORI)
    k.ozet_sayfasi("Özet — Durum", "Şikâyetler", "Durum", DURUM)
    k.ozet_sayfasi("Özet — Süre", "Şikâyetler", "Süre Durumu", ["Süre İçinde", "Gecikti", "Yasal Süre Aşıldı"])
    return k.kaydet(yol)


# ---------------------------------------------------------------- kanal
BILGILENDIRME = [
    "Şikâyetin nereye yapılabileceği",
    "Şikâyetin nasıl yapılabileceği",
    "Şikâyetçiden istenen bilgiler (Başvuru Formu)",
    "Şikâyet yönetimi süreci",
    "Süreç adımlarına ilişkin süreler",
    "Şikâyetçinin çözüm seçenekleri ve dış başvuru yolları",
    "Şikâyetin durumu hakkında nasıl bilgi alınacağı",
    "Kişisel verilerin işlenmesine ilişkin aydınlatma metni",
]


def kanal(bilgi, yol):
    k = _kayit(bilgi, "kanal")
    k.bilgi_sayfasi(aciklama=("ISO 10002 Madde 4.5 (erişilebilirlik) ve 7.1 (iletişim): şikâyet kanalları, "
                              "çalışma saatleri, erişilebilirlik önlemleri ve kanallardan gelen şikâyetin tek "
                              "kayıt listesine nasıl aktarıldığı; 7.1'in istediği bilgilendirmenin hangi kanalda "
                              "yayımlandığı."),
                    kullanim_notu=("Her kanaldan gelen şikâyet Şikâyet Kayıt ve Takip Listesine aynı gün aktarılır; "
                                   "kayıt dışı kanal bırakılmaz. Sosyal medya ve şikâyet platformları dahil."))
    k.sayfa("Kanallar", ["No", "Kanal", "Erişim Bilgisi", "Çalışma Saatleri", "Erişilebilirlik Önlemi",
            "Kayda Aktarım Yöntemi", "Aktarım Süresi", "Sorumlu (rol)", "Durum"],
            [["K-01", "Telefon / çağrı merkezi", "[DOLDURULACAK]", "", "İşitme engelli için yazılı kanal "
              "yönlendirmesi", "Çağrı kaydından otomatik", "Anında", "", "Aktif"]],
            listeler={"Kanal": KANAL, "Durum": ["Aktif", "Pilot", "Kapalı"]}, durum_sutunu="Durum", bos_satir=15)
    k.sayfa("Bilgilendirme (7.1)", ["Bilgi", "Yayımlandığı Yer", "Dil / Format", "Son Güncelleme", "Uygun mu?"],
            [[b, "", "", "", ""] for b in BILGILENDIRME],
            listeler={"Uygun mu?": UYGUNLUK}, durum_sutunu="Uygun mu?", bos_satir=3)
    return k.kaydet(yol)


# ---------------------------------------------------------------- yetki
def yetki(bilgi, yol):
    k = _kayit(bilgi, "yetki")
    k.bilgi_sayfasi(aciklama=("ISO 10002 Ek G (yanıt türleri ve yetki seviyeleri), Ek H (eskalasyon) ve Ek I.3.2 "
                              "(müşteriyle temas eden personelin yerinde çözüm yetkisi ve takdir sınırları)."),
                    kullanim_notu=("Tutar sınırları üst yönetim onayıyla belirlenir ve yılda bir YGG'de gözden "
                                   "geçirilir. Yasal hak (ör. ayıplı malda seçimlik haklar) yetki sınırına "
                                   "bağlanamaz: yasal hakkın kullandırılması her seviyede zorunludur."))
    k.sayfa("Yetki Matrisi", ["Çözüm Türü", "Rol", "Yerinde Karar Yetkisi", "Üst Sınır (tutar / kapsam)",
            "Sınır Aşımında Onaylayan", "Koşul", "Kayıt"],
            [["Özür", "Müşteri Temsilcisi", "Evet", "Sınırsız", "", "", "Şikâyet listesi"],
             ["İyi niyet jesti", "Müşteri Temsilcisi", "Evet", "[DOLDURULACAK: TL]", "Birim Yöneticisi", "", ""],
             ["Para iadesi", "Birim Yöneticisi", "Evet", "[DOLDURULACAK: TL]", "Genel Müdür", "", ""]]
            + [[c, "", "", "", "", "", ""] for c in COZUM if c not in ("Özür", "İyi niyet jesti", "Para iadesi")],
            listeler={"Çözüm Türü": COZUM, "Yerinde Karar Yetkisi": EVET_HAYIR}, bos_satir=10)
    k.sayfa("Eskalasyon (Ek H)", ["Seviye", "Kim (rol)", "Tetikleyici", "Süre", "Şikâyetçiye Bildirilecek",
            "Sonraki Seviye"],
            [["1 — İlk temas", "Müşteri Temsilcisi", "Her şikâyet", "Öncelik Kuralları", "Kayıt no ve hedef tarih",
              "2"],
             ["2 — Birim / uzman", "Birim Yöneticisi", "Yerinde çözülemeyen, yetki sınırını aşan", "", "", "3"],
             ["3 — Şikâyet yönetim temsilcisi", "", "Şikâyetçi kararı reddetti, tekrarlayan, Yüksek öncelik", "",
              "", "4"],
             ["4 — Üst yönetim", "Genel Müdür", "Acil öncelik, itibar / yasal risk, önemli şikâyet (5.4.1 g)", "",
              "", "Dış yol"],
             ["Dış yol", "—", "İç yollar tükendi (7.9)", "", "Tüketici hakem heyeti / mahkeme / düzenleyici "
              "kurum / arabuluculuk bilgisi", ""]], bos_satir=3)
    return k.kaydet(yol)


# ---------------------------------------------------------------- yasal
# Ad listesi kasıtlı olarak tarih/sayı içermez: Resmî Gazete künyesi mevzuat.gov.tr'den
# teyit edilerek yazılır. Sektör satırları yalnız o sektörde faaliyet varsa uygulanır.
MEVZUAT = [
    ("Çekirdek", "Kanun", "6502 sayılı Tüketicinin Korunması Hakkında Kanun",
     "Ayıplı mal/hizmet ve seçimlik haklar, tüketici hakem heyeti ve tüketici mahkemesi başvurusu"),
    ("Çekirdek", "Yönetmelik", "Tüketici Hakem Heyetleri Yönetmeliği",
     "Hakem heyeti başvurusu; parasal sınırlar her yıl güncellenir [TEYİT]"),
    ("Çekirdek", "Yönetmelik", "Tüketici uyuşmazlıklarında arabuluculuğa ilişkin yönetmelik [TEYİT: tam ad]",
     "Dava şartı arabuluculuk kapsamı ve süreleri [TEYİT]"),
    ("Çekirdek", "Yönetmelik", "Mesafeli Sözleşmeler Yönetmeliği", "Cayma hakkı, iade süreleri (uzaktan satış varsa)"),
    ("Çekirdek", "Yönetmelik", "Garanti Belgesi Yönetmeliği", "Garanti kapsamı ve onarım süreleri"),
    ("Çekirdek", "Yönetmelik", "Satış Sonrası Hizmetler Yönetmeliği", "Servis, yedek parça, onarım süresi"),
    ("Çekirdek", "Yönetmelik", "Ticari Reklam ve Haksız Ticari Uygulamalar Yönetmeliği",
     "Yanıltıcı taahhüt yasağı (davranış kodu vaatleri dahil)"),
    ("Çekirdek", "Yönetmelik", "Abonelik Sözleşmeleri Yönetmeliği", "Abonelik hizmeti varsa"),
    ("Çekirdek", "Kanun", "6698 sayılı Kişisel Verilerin Korunması Kanunu",
     "Aydınlatma, ilgili kişi başvurusu ve yanıt süresi, veri güvenliği, aktarım"),
    ("Çekirdek", "Tebliğ", "Veri Sorumlusuna Başvuru Usul ve Esasları Hakkında Tebliğ", "İlgili kişi başvuruları"),
    ("Çekirdek", "Tebliğ", "Aydınlatma Yükümlülüğünün Yerine Getirilmesinde Uyulacak Usul ve Esaslar Hakkında Tebliğ",
     "Şikâyet formu ve anket aydınlatma metni"),
    ("Çekirdek", "Yönetmelik", "Kişisel Verilerin Silinmesi, Yok Edilmesi veya Anonim Hale Getirilmesi Hakkında "
     "Yönetmelik", "Şikâyet kayıtlarının saklama ve imha süresi"),
    ("Çekirdek", "Yönetmelik", "Veri Sorumluları Siciline Dair Yönetmelik", "VERBİS kaydı (yükümlüyse)"),
    ("Çekirdek", "Kanun", "6563 sayılı Elektronik Ticaretin Düzenlenmesi Hakkında Kanun",
     "Ticari elektronik ileti; memnuniyet anketi ve kampanya iletişimi ayrımı"),
    ("Çekirdek", "Yönetmelik", "Ticari İletişim ve Ticari Elektronik İletiler Hakkında Yönetmelik",
     "İleti Yönetim Sistemi (İYS) onay kontrolü"),
    ("Çekirdek", "Yönetmelik", "Elektronik Ticarette Aracı Hizmet Sağlayıcı ve Elektronik Ticaret Hizmet "
     "Sağlayıcılara İlişkin Yönetmelik", "Pazar yeri / e-ticaret varsa şikâyet yönetimi yükümlülükleri"),
    ("Kamu", "Kanun", "3071 sayılı Dilekçe Hakkının Kullanılmasına Dair Kanun", "Kamu kurumu ise; yanıt süresi [TEYİT]"),
    ("Kamu", "Kanun", "4982 sayılı Bilgi Edinme Hakkı Kanunu", "Kamu kurumu ise"),
    ("Kamu", "Diğer şart", "CİMER başvurularının cevaplanmasına ilişkin düzenleme [TEYİT: güncel genelge]",
     "CİMER üzerinden gelen başvurular"),
    ("Bankacılık / finans", "Kanun", "5411 sayılı Bankacılık Kanunu", "Banka ise"),
    ("Bankacılık / finans", "Kanun", "5464 sayılı Banka Kartları ve Kredi Kartları Kanunu", "Kart hizmeti varsa"),
    ("Bankacılık / finans", "Yönetmelik", "Finansal Tüketicilerden Alınacak Ücretlere İlişkin Usul ve Esaslar "
     "Hakkında Yönetmelik", "Ücret itirazı şikâyetleri"),
    ("Bankacılık / finans", "Yönetmelik", "Ödeme Hizmetleri ve Elektronik Para İhracı ile Ödeme Hizmeti "
     "Sağlayıcıları Hakkında Yönetmelik", "Ödeme / e-para kuruluşu ise; şikâyet yanıt süresi [TEYİT]"),
    ("Elektronik haberleşme", "Kanun", "5809 sayılı Elektronik Haberleşme Kanunu", "Operatör ise"),
    ("Elektronik haberleşme", "Yönetmelik", "Elektronik Haberleşme Sektörüne İlişkin Tüketici Hakları Yönetmeliği",
     "Abone şikâyetleri ve yanıt süresi [TEYİT]"),
    ("Enerji", "Yönetmelik", "Elektrik Piyasası Tüketici Hizmetleri Yönetmeliği",
     "Dağıtım / tedarik şirketi ise; başvuru yanıt süresi [TEYİT]"),
    ("Enerji", "Yönetmelik", "Doğal Gaz Piyasası Tüketici Hizmetleri Yönetmeliği", "Doğal gaz dağıtım / tedarik ise"),
    ("Sigorta", "Kanun", "5684 sayılı Sigortacılık Kanunu", "Sigorta şirketi / aracısı ise; Sigorta Tahkim Komisyonu"),
    ("Sigorta", "Diğer şart", "SEDDK şikâyet yönetimi düzenlemeleri [TEYİT: güncel ad ve süre]", "Sigorta ise"),
    ("Sağlık", "Yönetmelik", "Hasta Hakları Yönetmeliği", "Sağlık kuruluşu ise; hasta hakları birimi ve başvuru"),
    ("Ulaştırma", "Yönetmelik", "Hava Yolu ile Seyahat Eden Yolcuların Haklarına Dair Yönetmelik",
     "Hava yolu taşımacılığı varsa"),
    ("Diğer şart", "Diğer şart", "Müşteri sözleşmeleri, hizmet seviyesi taahhütleri (SLA) ve kurumsal taahhütler", ""),
    ("Diğer şart", "Diğer şart", "Kuruluşun davranış kodu (ISO 10001 modülü seçildiyse)", ""),
]


def yasal(bilgi, yol):
    k = _kayit(bilgi, "yasal")
    k.bilgi_sayfasi(aciklama=("ISO 10002 Madde 5.3 (politika ve hedeflerde yasal ve düzenleyici şartlar), 8.6.1 "
                              "ve 8.6.2 (YGG'de yasal değişiklikler). Liste bir başlangıç önerisidir; "
                              "uygulanabilirlik ve Resmî Gazete künyesi (ilk yayın + son değişiklik) mevzuat.gov.tr "
                              "ve ilgili düzenleyici kurum sitesinden teyit edilmeden kesinleşmiş sayılmaz."),
                    kullanim_notu=("Yanıt süresi doğuran şartın süresi 'Süre / Sayısal Şart' sütununa teyit "
                                   "edilerek yazılır ve Şikâyet Kayıt Listesindeki 'Yasal / Sektörel Süre Sonu' "
                                   "girişine kaynak olur. Uygulanmayan sektör satırı silinmez; gerekçesiyle "
                                   "'Hayır' işaretlenir."))
    satir = [[i + 1, grup, t, ad, "[TEYİT: RG tarih/sayı]", ilgili, "[TEYİT]", "Evet" if grup == "Çekirdek" else "",
              "", "", "", "", "", ""] for i, (grup, t, ad, ilgili) in enumerate(MEVZUAT)]
    k.sayfa("Şartlar", ["No", "Grup", "Tür", "Mevzuat / Şart", "RG Tarih-Sayı (ilk + son değişiklik)",
            "İlgili Yükümlülük", "Süre / Sayısal Şart", "Uygulanabilir mi?", "Gerekçe (uygulanmıyorsa)",
            "Sorumlu (rol)", "Son Uygunluk Değerlendirmesi", "Uygunluk Durumu", "Kanıt / Kayıt", "Aksiyon (DÖF No)"],
            satir, genislikler=[5, 16, 11, 48, 20, 40, 18, 12, 24, 16, 14, 14, 24, 14],
            listeler={"Uygulanabilir mi?": EVET_HAYIR, "Uygunluk Durumu": UYGUNLUK},
            durum_sutunu="Uygunluk Durumu", bos_satir=15)
    return k.kaydet(yol)


# ---------------------------------------------------------------- riskfirsat
def riskfirsat(bilgi, yol):
    k = _kayit(bilgi, "riskfirsat")
    k.bilgi_sayfasi(aciklama=("ISO 10002 Madde 6.1: şikâyet yönetim sürecinde doğabilecek riskler (ör. hacmi "
                              "karşılamayan kaynak nedeniyle süre aşımı, kişisel veri ihlali, sosyal medyada "
                              "itibar kaybı) ve fırsatlar (şikâyetten doğan ürün/hizmet önerisi)."),
                    kullanim_notu="YGG öncesi ve şikâyet hacminde %20'yi aşan değişimde gözden geçirilir.")
    k.sayfa("Risk ve Fırsatlar", ["No", "Tarih", "Kaynak", "Tür", "Kategori", "Tanım", "Olasılık (1-5)",
            "Etki (1-5)", "Skor", "Öncelik", "Aksiyon", "Sorumlu", "Termin", "Etkinlik Değerlendirmesi", "Durum"],
            [["RF-01", "", "Kaynak planlaması", "Risk", "Kapasite", "ÖRNEK — Kampanya dönemlerinde çağrı "
              "merkezine gelen şikâyet hacminin hedef yanıt süresini aşması"] + [""] * 9],
            listeler={"Tür": ["Risk", "Fırsat"], "Olasılık (1-5)": [1, 2, 3, 4, 5], "Etki (1-5)": [1, 2, 3, 4, 5],
                      "Kategori": ["Kapasite", "Yetkinlik", "Teknoloji", "Kişisel veri", "Yasal / düzenleyici",
                                   "İtibar / sosyal medya", "Ürün / hizmet iyileştirme", "Tedarikçi / bayi"],
                      "Durum": DURUM},
            formuller={"Skor": '=IF(OR([Olasılık (1-5)]{r}="",[Etki (1-5)]{r}=""),"",[Olasılık (1-5)]{r}*[Etki (1-5)]{r})',
                       "Öncelik": '=IF([Skor]{r}="","",IF([Skor]{r}>=15,"Yüksek",IF([Skor]{r}>=8,"Orta","Düşük")))'},
            isi_haritasi=["Skor"], durum_sutunu="Durum", bos_satir=30)
    return k.kaydet(yol)


# ---------------------------------------------------------------- kpi
def _oran(pay, payda):
    return f'=IF(N([{payda}]{{r}})=0,"",ROUND([{pay}]{{r}}/[{payda}]{{r}}*100,1))'


def kpi(bilgi, yol):
    k = _kayit(bilgi, "kpi")
    k.bilgi_sayfasi(aciklama=("ISO 10002 Madde 8.2 (sınıflandırma ve analiz), 8.4 (sürekli izleme) ve Ek I.3.3 "
                              "(izleme verileri). Aylık sayılar Şikâyet Kayıt ve Takip Listesinin özet ve filtre "
                              "sonuçlarından girilir; oranlar formüldür."),
                    kullanim_notu=("Yorum uyarısı (Ek I.3.3): yeni süreçten sonra şikâyet sayısının artması etkin "
                                   "bir sürecin göstergesi olabilir; sayı tek başına ürün/hizmet kalitesinin "
                                   "ölçüsü değildir. Süre verileri memnuniyeti göstermez; Memnuniyet Ölçüm "
                                   "Sonuçlarıyla birlikte okunur."))
    bas = ["Ay", "Alınan Şikâyet", "İlk Temasta Çözülen", "Yanlış Önceliklendirilen", "Süresinde Alındı Bildirilen",
           "Süresinde Yanıtlanan", "Dış Yola Giden", "Tekrarlayan", "Ortalama Yanıt Süresi (iş günü)",
           "Şikâyetçi Memnuniyeti Ort. (1-5)", "İlk Temasta Çözüm %", "Süresinde Bildirim %", "Süresinde Yanıt %",
           "Dış Yola Gidiş %", "Tekrar %"]
    k.sayfa("Aylık Göstergeler", bas, [[a] + [""] * (len(bas) - 1) for a in AYLAR],
            formuller={"İlk Temasta Çözüm %": _oran("İlk Temasta Çözülen", "Alınan Şikâyet"),
                       "Süresinde Bildirim %": _oran("Süresinde Alındı Bildirilen", "Alınan Şikâyet"),
                       "Süresinde Yanıt %": _oran("Süresinde Yanıtlanan", "Alınan Şikâyet"),
                       "Dış Yola Gidiş %": _oran("Dış Yola Giden", "Alınan Şikâyet"),
                       "Tekrar %": _oran("Tekrarlayan", "Alınan Şikâyet")},
            isi_haritasi=["Dış Yola Gidiş %", "Tekrar %"])
    k.sayfa("Hedef Değerler", ["Gösterge", "Hedef", "Kaynak (Ek I.3.2 / I.3.3)", "Değerlendirme Sıklığı"],
            [["Süresinde Bildirim %", "[DOLDURULACAK]", "I.3.3", "Aylık"],
             ["Süresinde Yanıt %", "[DOLDURULACAK]", "I.3.3", "Aylık"],
             ["İlk Temasta Çözüm %", "[DOLDURULACAK]", "I.3.3", "Aylık"],
             ["Şikâyetçi Memnuniyeti Ort. (1-5)", "[DOLDURULACAK]", "8.3", "3 aylık"],
             ["Müşteriyle temas eden personelin şikâyet eğitimi oranı %", "[DOLDURULACAK]", "I.3.2", "6 aylık"],
             ["Tetkik / YGG önerilerinin uygulanma süresi (gün)", "[DOLDURULACAK]", "I.3.2", "YGG"]], bos_satir=6)
    k.sayfa("Trend ve Kök Neden", ["Dönem", "Kategori", "Adet", "Sistematik / Tekrarlayan / Tekil",
            "Ortak Kök Neden", "İyileştirme Aksiyonu", "DÖF No"], [],
            listeler={"Kategori": KATEGORI,
                      "Sistematik / Tekrarlayan / Tekil": ["Sistematik", "Tekrarlayan", "Tekil"]}, bos_satir=30)
    k.sayfa("Kamuya Açıklama (8.1 e)", ["Dönem", "Açıklanan İstatistik", "Kanal", "Kişisel Veri İçermediği Teyit",
            "Onaylayan (rol)", "Yayım Tarihi"], [],
            listeler={"Kişisel Veri İçermediği Teyit": EVET_HAYIR}, bos_satir=8)
    return k.kaydet(yol)


# ---------------------------------------------------------------- memnuniyet
def memnuniyet(bilgi, yol):
    k = _kayit(bilgi, "memnuniyet")
    k.bilgi_sayfasi(aciklama=("ISO 10002 Madde 8.3: şikâyetçilerin şikâyet yönetim sürecinden memnuniyeti en az üç ayda "
                              "bir ölçülür (rastgele anket, gizli müşteri / simülasyon). Genel müşteri "
                              "memnuniyeti ölçümü için ISO 10004 yaklaşımı izlenebilir."),
                    kullanim_notu=("Anket gönderimi öncesi aydınlatma yapılır; ticari ileti niteliği taşıyan içerik "
                                   "(kampanya, tanıtım) ankete eklenirse İYS onayı aranır [TEYİT]. Yanıt oranı ve "
                                   "ortalamalar formüldür."))
    bas = ["Ölçüm No", "Dönem", "Yöntem", "Hedef Grup", "Gönderilen", "Yanıtlanan", "Yanıt Oranı %",
           "Süreç Memnuniyeti (1-5)", "Sonuç Memnuniyeti (1-5)", "Personel Tutumu (1-5)", "Erişilebilirlik (1-5)",
           "Genel Ortalama", "Hedef", "Değerlendirme", "Öne Çıkan Bulgu", "Aksiyon / DÖF No"]
    k.sayfa("Ölçümler", bas, [["MÖ-01", "", "Telefon anketi", "Şikâyeti kapanan müşteriler"] + [""] * 12],
            listeler={"Yöntem": ["Telefon anketi", "E-posta anketi", "SMS anketi", "Web / uygulama anketi",
                                 "Gizli müşteri / simülasyon", "Odak grup"],
                      "Hedef Grup": ["Şikâyeti kapanan müşteriler", "Genel müşteri", "Kurumsal müşteri", "Bayi"]},
            formuller={"Yanıt Oranı %": '=IF(N([Gönderilen]{r})=0,"",ROUND([Yanıtlanan]{r}/[Gönderilen]{r}*100,1))',
                       "Genel Ortalama": '=IF(COUNT([Süreç Memnuniyeti (1-5)]{r}:[Erişilebilirlik (1-5)]{r})=0,"",'
                                         'ROUND(AVERAGE([Süreç Memnuniyeti (1-5)]{r}:[Erişilebilirlik (1-5)]{r}),2))',
                       "Değerlendirme": '=IF(OR([Genel Ortalama]{r}="",[Hedef]{r}=""),"",'
                                        'IF([Genel Ortalama]{r}>=[Hedef]{r},"Uygun","Uygun Değil"))'},
            durum_sutunu="Değerlendirme", bos_satir=20)
    k.sayfa("Soru Seti", ["No", "Soru", "Ölçtüğü Boyut", "Ölçek"],
            [["S1", "Şikâyetinizi iletmek kolay oldu mu?", "Erişilebilirlik", "1-5"],
             ["S2", "Şikâyetinizin alındığı size söz verilen süre içinde bildirildi mi?", "Süreç", "1-5"],
             ["S3", "Süreç boyunca durum hakkında bilgilendirildiniz mi?", "Süreç", "1-5"],
             ["S4", "Sunulan çözüm talebinizi karşıladı mı?", "Sonuç", "1-5"],
             ["S5", "Personelin tutumu nezaketli ve yardımcı mıydı?", "Personel tutumu", "1-5"],
             ["S6", "Bize tekrar başvurur musunuz / bizi önerir misiniz?", "Sadakat", "1-5"]], bos_satir=5)
    return k.kaydet(yol)


# ---------------------------------------------------------------- kod (ISO 10001)
def kod(bilgi, yol):
    k = _kayit(bilgi, "kod")
    k.bilgi_sayfasi(aciklama=("ISO 10001 Madde 6.4–6.5 (kod ve performans göstergeleri), 7 (uygulama kayıtları) ve "
                              "8.2–8.3 (kod performansı ve kodla ilgili memnuniyet). Her kod taahhüdü yerine "
                              "getirilebilir, ölçülebilir ve yanıltıcı olmayan bir söz olmalıdır."),
                    kullanim_notu=("'Karşılandı mı?' formüldür ve göstergenin yönüne göre hesaplanır. Taahhüdün "
                                   "karşılanmadığı her olay 'Uymama Kayıtları' sayfasına ve şikâyet listesine "
                                   "'Davranış kodu taahhüdü' kategorisiyle işlenir."))
    k.sayfa("Taahhütler", ["Taahhüt No", "Kodda Yazılı Taahhüt", "Sınırlama / Koşul", "Performans Göstergesi",
            "Birim", "Yön", "Hedef", "Ölçüm Yöntemi", "Sorumlu (rol)", "Dönem", "Gerçekleşen", "Karşılandı mı?",
            "Uymama Halinde Telafi"],
            [["T-01", "ÖRNEK — Siparişler 3 iş günü içinde kargoya verilir", "Stokta olan ürünler; resmi tatiller "
              "hariç", "Süresinde kargoya verilen sipariş oranı", "%", "Büyük iyi", 98, "Sipariş sistemi raporu",
              "", "", "", "", "Bir sonraki siparişte ücretsiz kargo"]],
            listeler={"Yön": ["Büyük iyi", "Küçük iyi"], "Dönem": ["Aylık", "3 aylık", "6 aylık", "Yıllık"]},
            formuller={"Karşılandı mı?": '=IF(OR([Hedef]{r}="",[Gerçekleşen]{r}=""),"",IF([Yön]{r}="Küçük iyi",'
                                         'IF([Gerçekleşen]{r}<=[Hedef]{r},"Uygun","Uygun Değil"),'
                                         'IF([Gerçekleşen]{r}>=[Hedef]{r},"Uygun","Uygun Değil")))'},
            durum_sutunu="Karşılandı mı?", bos_satir=15)
    k.sayfa("Uymama Kayıtları", ["No", "Tarih", "Taahhüt No", "Olay", "Şikâyet No", "Sunulan Telafi",
            "Sorumlu (rol)", "DÖF No", "Durum"], [], listeler={"Durum": DURUM}, durum_sutunu="Durum", bos_satir=30)
    k.sayfa("Önce-Sonra (8.2)", ["Gösterge", "Kod Öncesi Değer", "Dönem 1", "Dönem 2", "Dönem 3", "Dönem 4",
            "Yorum"], [], bos_satir=10)
    k.sayfa("İletişim Planı (6.7)", ["Hedef Kitle", "Ne Paylaşılır", "Kanal", "Sıklık / Zaman", "Sorumlu (rol)",
            "Kanıt"],
            [["Müşteriler", "Kod metni ve geri bildirim formu", "Web sitesi, mağaza panosu", "Sürekli", "", ""],
             ["Personel", "Kod, taahhüt sınırları, telafi yetkileri", "Eğitim, intranet", "İşe girişte + yıllık",
              "", ""]], bos_satir=6)
    return k.kaydet(yol)


# ---------------------------------------------------------------- ortak Annex SL kayıtları
def baglam(bilgi, yol):
    k = _kayit(bilgi, "baglam")
    k.bilgi_sayfasi(aciklama=("ISO 10002 Madde 5.1: şikâyet yönetim hedeflerine ulaşmayı etkileyen iç ve dış "
                              "hususlar, ilgili taraflar ve beklentileri; şikâyet yönetim sürecinin kapsamı."),
                    kullanim_notu="Yılda bir ve YGG öncesi gözden geçirilir. Yasal şart doğuran beklenti "
                                  "Yasal ve Düzenleyici Şartlar Listesine aktarılır.")
    k.sayfa("İç-Dış Hususlar", ["No", "İç / Dış", "Başlık", "Husus", "Şikâyet Yönetimine Etkisi",
            "İlgili Risk/Fırsat No", "Son Gözden Geçirme"],
            [["H-01", "Dış", "Teknolojik / sosyal medya", "ÖRNEK — Şikâyetlerin giderek şikâyet platformları ve "
              "sosyal medyada kamuya açık yapılması", "Yanıt süresinin itibar etkisi; kanal izleme ihtiyacı",
              "RF-02", ""]],
            listeler={"İç / Dış": ["İç", "Dış"],
                      "Başlık": ["Yasal / düzenleyici", "Pazar ve rekabet", "Teknolojik / sosyal medya",
                                 "Müşteri profili ve erişilebilirlik", "Ekonomik", "İç: kaynak ve yetkinlik",
                                 "İç: süreç ve sistemler", "İç: kültür ve müşteri odağı"]}, bos_satir=25)
    k.sayfa("İlgili Taraflar", ["No", "İlgili Taraf", "İç / Dış", "İhtiyaç ve Beklentiler", "Yasal şart mı?",
            "Karşılama Yöntemi", "İletişim Kanalı"],
            [["T-01", "Tüketiciler / müşteriler", "Dış", "Kolay erişim, hızlı yanıt, adil çözüm, kişisel verinin "
              "korunması", "Kısmen (6502, 6698)", "Şikâyet yönetimi prosedürü, öncelik kuralları", "Tüm kanallar"],
             ["T-02", "Müşteriyle temas eden personel", "İç", "Net yetki sınırları, eğitim, misillemeye karşı "
              "koruma", "Hayır", "Yetki matrisi, eğitim planı", "Eğitim, ekip toplantısı"],
             ["T-03", "Düzenleyici kurumlar / tüketici hakem heyetleri", "Dış", "Süresinde ve belgeli yanıt",
              "Evet", "Yasal şartlar listesi", "Resmi yazı, KEP"]],
            listeler={"İç / Dış": ["İç", "Dış"]}, bos_satir=20)
    return k.kaydet(yol)


def dof(bilgi, yol):
    k = _kayit(bilgi, "dof")
    k.bilgi_sayfasi(aciklama="ISO 10002 Madde 8.7 ve 5.4.3 g: şikâyetlerden, tetkikten, izlemeden ve YGG'den doğan "
                             "problemlerin düzeltilmesi ve tekrarının önlenmesi.",
                    kullanim_notu="Sistematik veya tekrarlayan şikâyet (Trend ve Kök Neden sayfası) DÖF açar. "
                                  "Etkinlik doğrulaması kapanıştan en az 1-3 ay sonra şikâyet trendiyle yapılır.")
    k.sayfa("DÖF", ["DÖF No", "Açılış Tarihi", "Kaynak", "İlgili Şikâyet No", "Problem Tanımı", "Düzeltme",
            "Kök Neden", "Düzeltici Faaliyet", "Sorumlu", "Termin", "Kapanış Tarihi", "Etkinlik Doğrulama",
            "Benzer Müşterilere Telafi Gerekli mi? (Ek G)", "Durum"], [],
            listeler={"Kaynak": ["Şikâyet trendi", "Tekil önemli şikâyet", "İç tetkik", "Dış tetkik",
                                 "Memnuniyet ölçümü", "Performans göstergesi", "YGG", "Davranış kodu uymama"],
                      "Etkinlik Doğrulama": ["Etkin", "Etkin değil", "Bekliyor"],
                      "Benzer Müşterilere Telafi Gerekli mi? (Ek G)": EVET_HAYIR, "Durum": DURUM},
            durum_sutunu="Durum", bos_satir=50)
    return k.kaydet(yol)


def dokuman(bilgi, yol):
    k = _kayit(bilgi, "dokuman")
    k.bilgi_sayfasi(aciklama="ISO 10002 Madde 6.4 (dokümantasyon kaynağı) ve 8.1 (kayıtların yönetimi): iç ve dış "
                             "kaynaklı dokümanların ana listesi.",
                    kullanim_notu="Yol gösterici (kodsuz) dosyalar bu listeye girmez — bilinçli tercihtir.")
    k.sayfa("İç Kaynaklı", ["Doküman Kodu", "Doküman Adı", "Tür", "Sahibi", "Yürürlük Tarihi",
            "Revizyon No", "Revizyon Tarihi", "Son Gözden Geçirme", "Dağıtım", "Saklama Süresi", "Durum"],
            [], listeler={"Durum": ["Yürürlükte", "Revizyonda", "İptal"]}, bos_satir=70)
    k.sayfa("Dış Kaynaklı", ["No", "Doküman / Standart / Mevzuat", "Kaynak", "Sürüm / Tarih",
            "Güncellik Kontrolü", "Bulunduğu Yer"], [], bos_satir=30)
    return k.kaydet(yol)


def hedef(bilgi, yol):
    k = _kayit(bilgi, "hedef")
    k.bilgi_sayfasi(aciklama="ISO 10002 Madde 6.2: politika ile tutarlı, ölçülebilir, ilgili fonksiyon ve "
                             "seviyelere iletilen şikâyet yönetimi hedefleri; düzenli aralıklarla performans "
                             "kriteri olarak belirlenir.",
                    kullanim_notu="Gerçekleşme sütunu dönemsel güncellenir; 'İlerleme %' formüldür.")
    k.sayfa("Hedefler", ["No", "İlgili Politika Taahhüdü", "Hedef", "Gösterge", "Birim", "Başlangıç Değeri",
            "Hedef Değer", "Gerçekleşen", "İlerleme %", "Faaliyetler", "Kaynak", "Sorumlu", "Termin",
            "İzleme Sıklığı", "Durum"],
            [["HD-01", "Süresinde yanıt", "ÖRNEK — Süresinde yanıtlanan şikâyet oranını artırmak",
              "Süresinde Yanıt %", "%", "", "", "", "", "", "", "", "", "Aylık", "Açık"]],
            listeler={"Durum": DURUM, "İzleme Sıklığı": ["Aylık", "3 aylık", "6 aylık", "Yıllık"]},
            formuller={"İlerleme %": '=IF(OR([Başlangıç Değeri]{r}="",[Hedef Değer]{r}="",[Gerçekleşen]{r}="",'
                                     '[Hedef Değer]{r}=[Başlangıç Değeri]{r}),"",'
                                     'ROUND(([Gerçekleşen]{r}-[Başlangıç Değeri]{r})/([Hedef Değer]{r}-[Başlangıç Değeri]{r})*100,0))'},
            durum_sutunu="Durum", bos_satir=12)
    return k.kaydet(yol)


def egitim(bilgi, yol):
    k = _kayit(bilgi, "egitim")
    k.bilgi_sayfasi(aciklama="ISO 10002 Madde 4.14, 5.4.4, 6.4 ve 8.1 c: şikâyet yönetiminde görev alan ve "
                             "müşteriyle temas eden personelin yetkinliği ve eğitim kayıtları.",
                    kullanim_notu="Gerçekleşen eğitim katılım formuna işlenir; plan satırı gerçekleşmemiş eğitim "
                                  "için 'Tamamlandı' yazılarak doldurulmaz.")
    k.sayfa("Yetkinlik Matrisi", ["Rol / Görev", "Şikâyet Yönetimindeki Sorumluluk", "Gerekli Yetkinlik",
            "Gerekli Eğitim", "Tekrar Sıklığı (ay)", "Etkinlik Değerlendirme Yöntemi"],
            [["ÖRNEK — Müşteri Temsilcisi", "Şikâyet karşılama, kayıt, yerinde çözüm", "İletişim, öfke yönetimi, "
              "kayıt sistemi, yetki sınırları, KVKK", "Şikâyet karşılama eğitimi", 12, "Çağrı dinleme / gözlem"]],
            bos_satir=20)
    k.sayfa("Yıllık Plan", ["Eğitim Konusu", "Hedef Grup (rol)", "Eğitimci", "Süre (saat)"] + AYLAR + ["Durum"],
            [], listeler={**{a: ["P", "G", ""] for a in AYLAR},
                          "Durum": ["Planlandı", "Tamamlandı", "Ertelendi"]}, bos_satir=20)
    return k.kaydet(yol)


def tetkik(bilgi, yol):
    k = _kayit(bilgi, "tetkik")
    k.bilgi_sayfasi(aciklama="ISO 10002 Madde 8.5 ve Ek J: şikâyet yönetim sürecinin prosedürlere uygunluğu ve "
                             "hedeflere ulaşmadaki etkinliği; tetkikçi tetkik ettiği faaliyetten bağımsızdır.",
                    kullanim_notu="Tüm maddeler ve şikâyet alan tüm kanallar/birimler yılda en az bir kez tetkik edilir.")
    maddeler = ["4 Yol gösterici ilkeler", "5.1 Bağlam ve kapsam", "5.2–5.3 Liderlik ve politika",
                "5.4 Sorumluluk ve yetki", "6 Planlama, hedefler ve kaynaklar", "7.1 İletişim ve erişilebilirlik",
                "7.2–7.5 Kayıt, takip, bildirim, ilk değerlendirme", "7.6–7.9 İnceleme, yanıt, karar ve kapanış",
                "8.1 Bilgi toplama ve kişisel veriler", "8.2–8.4 Analiz, memnuniyet ve izleme", "8.6 YGG",
                "8.7 Sürekli iyileştirme", "Kanal: çağrı merkezi", "Kanal: sosyal medya / online"]
    k.sayfa("Program", ["Madde / Süreç / Kanal", "Birim", "Tetkikçi"] + AYLAR + ["Rapor No", "Bulgu Sayısı"],
            [[m, "", ""] + [""] * 14 for m in maddeler],
            listeler={a: ["P", "G", ""] for a in AYLAR}, bos_satir=5)
    return k.kaydet(yol)


URETICI = {"sikayet": sikayet, "kanal": kanal, "yetki": yetki, "yasal": yasal, "riskfirsat": riskfirsat,
           "kpi": kpi, "memnuniyet": memnuniyet, "kod": kod, "baglam": baglam, "dof": dof,
           "dokuman": dokuman, "hedef": hedef, "egitim": egitim, "tetkik": tetkik}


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


def _modul_profilde(profil) -> bool:
    if not isinstance(profil, dict):
        return False
    return any(isinstance(st, dict) and st.get("kod") == "iso-10001" for st in profil.get("standartlar") or [])


def main():
    _utf8_konsol()
    ap = _ArgParser()
    ap.add_argument("--kurulus", default="")
    ap.add_argument("--profil", default=None, help="proje_profili.json dosya yolu")
    ap.add_argument("--cikti", required=True)
    ap.add_argument("--tarih", default="")
    ap.add_argument("--hazirlayan", default="")
    ap.add_argument("--onaylayan", default="")
    ap.add_argument("--kod-modulu", dest="kod_modulu", action="store_true",
                    help="ISO 10001 davranış kodu modülünü dahil et (profilde iso-10001 varsa otomatik)")
    ap.add_argument("--onek", default=VARSAYILAN_ONEK)
    ap.add_argument("--kodlar", default="{}", help='JSON: {"sikayet": "MM-LS-01", ...}')
    ap.add_argument("--hangi", default="", help="virgüllü anahtar listesi; boşsa hepsi (kod yalnız modülde)")
    ap.add_argument("--sade", action="store_true", help="mikro kuruluş: birleştirilen kayıtları atla")
    a = ap.parse_args()

    try:
        kurulus, sade, profil = hafiza.uretec_kimligi(a.kurulus, a.profil, a.sade)
    except ValueError as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        raise SystemExit(1)

    try:
        kodlar = json.loads(a.kodlar)
        if not isinstance(kodlar, dict):
            raise ValueError("--kodlar JSON nesnesi olmalı")
    except (json.JSONDecodeError, ValueError) as exc:
        print(f"HATA: Geçersiz --kodlar: {exc}", file=sys.stderr)
        raise SystemExit(1)

    modul = a.kod_modulu or _modul_profilde(profil)
    bilgi = dict(kurulus=kurulus, tarih=a.tarih, hazirlayan=a.hazirlayan, onaylayan=a.onaylayan,
                 onek=a.onek, kodlar=kodlar, standart=STANDART_MODUL if modul else STANDART,
                 kapsam=hafiza.profil_kapsam_metni(profil))
    acik = [x.strip() for x in a.hangi.split(",") if x.strip()]
    if acik:
        secim = acik
    else:
        secim = [x for x in URETICI if modul or x not in MODUL]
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
