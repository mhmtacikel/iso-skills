#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
kayitlar_14001.py — Çevre Yönetim Sistemi'nin tekrar eden Excel kayıtlarını üretir.

Neden var: çevre boyutları tablosu, atık envanteri, izin/lisans takibi, yasal
şartlar listesi ve kaynak tüketim izlemesi her kurulumda aynı iskeleti taşır ve
elle kurulduğunda en sık hata buralarda çıkar (elle yazılmış "önemli" kararı,
yasal şartı olan boyutun "önemsiz" sayılması, atık kodunda yıldız (*) eksikliği,
süresi geçmiş izin, uydurma Resmî Gazete künyesi). Bu script iskeleti formülleri ve
açılır listeleriyle kurar; kuruluşa özgü satırları sen doldurursun.

Kullanım:
    python3 kayitlar_14001.py --kurulus "ÖRNEK METAL A.Ş." --cikti "<klasör>" \\
        --tarih 2026-12-16 --hazirlayan "Çevre Görevlisi" --onaylayan "Genel Müdür" \\
        [--yontem puanlama|filtre] [--surum 2015|2026] [--onek YS-ÇY] \\
        [--hangi boyut,yasal,...] [--sade] [--profil <proje_profili.json>]

Varsayılan kod öneki "YS-ÇY" (iso-*-dokuman-seti ailesi: YS-[KISALTMA]-[TÜR]-[NO]; PN=plan, LS=liste).
Ortak Annex SL kayıtları (baglam -> YS-LS-01, egitim -> YS-FR-01, dof -> YS-FR-04,
dokuman -> YS-FR-05) varsayılan önekte "YS-" koduyla üretilir. Kuruluşun kendi kodlama
kuralı varsa --onek veya --kodlar ile JSON verip kodları ezebilirsin:
--kodlar '{"boyut":"CEV-FR-01"}'

Örnek satırlar "ÖRNEK —" ile başlar; kuruluş doğrulamadan gerçek kayıt sayılmaz.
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
from ys_xlsx import ILK_VERI, YSKayit, dosya_adi, guvenli_uret, kayit_ek  # noqa: E402

STANDARTLAR = {
    "2015": "TS EN ISO 14001:2015 (+ Amd 1:2024)",
    "2026": "ISO 14001:2026",
}

# anahtar: (tür, sıra, ad) — references/dokuman-listesi.md ile aynı tutulmalı
KAYITLAR = {
    "boyut":      ("LS", "01", "Çevre Boyutları ve Etkileri Değerlendirme Tablosu"),
    "riskfirsat": ("LS", "02", "ÇYS Risk ve Fırsat Listesi"),
    "baglam":     ("LS", "03", "İç-Dış Hususlar ve İlgili Taraflar Listesi"),
    "yasal":      ("LS", "04", "Uygunluk Yükümlülükleri Listesi ve Uygunluk Değerlendirmesi"),
    "izin":       ("LS", "05", "Çevre İzin, Lisans ve Belge Takip Listesi"),
    "atik":       ("LS", "06", "Atık Envanteri ve Atık Takip Tablosu"),
    "kaynak":     ("LS", "07", "Enerji, Su ve Kaynak Tüketimi İzleme Tablosu"),
    "kimyasal":   ("LS", "08", "Tehlikeli Madde ve Kimyasal Envanteri"),
    "acil":       ("LS", "09", "Çevresel Acil Durum Senaryoları ve Tatbikat Takip Listesi"),
    "tedarikci":  ("LS", "10", "Tedarikçi ve Dış Kaynak Çevre Değerlendirme Listesi"),
    "iletisim":   ("LS", "11", "Çevre İletişimi ve İlgili Taraf Bildirimleri Kayıt Listesi"),
    "degisiklik": ("LS", "12", "Değişiklik Yönetimi Kayıt Listesi"),
    "dof":        ("LS", "13", "Uygunsuzluk ve Düzeltici Faaliyet Takip Listesi"),
    "dokuman":    ("LS", "14", "Doküman Ana Listesi"),
    "hedef":      ("FR", "06", kpi_takip.AD),
    "izleme":     ("PN", "03", "İzleme, Ölçme ve Kalibrasyon Planı"),
    "egitim":     ("PN", "04", "Yıllık Eğitim Planı ve Eğitim Matrisi"),
    "tetkik":     ("PN", "05", "İç Tetkik Programı"),
}

# Ortak Annex SL kayıtları varsayılan önekte ("YS-ÇY") ideal-sablon.md §4 gereği
# YS- koduyla üretilir; kuruluş özel --onek veya --kodlar verirse onlar uygulanır.
ORTAK_KODLAR = {
    "baglam":  "YS-LS-01",
    "egitim":  "YS-FR-01",
    "dof":     "YS-FR-04",
    "dokuman": "YS-FR-05",
}

# Mikro (sade) kademede birleştirilen kayıtlar başka bir dosyanın sayfası olur.
SADE_DISI = {"degisiklik", "tedarikci"}

VARSAYILAN_ONEK = "YS-ÇY"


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
                   standart=bilgi.get("standart", STANDARTLAR["2015"]),
                   sistem="Çevre Yönetim Sistemi",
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


EVET_HAYIR = ["Evet", "Hayır"]
DURUM = ["Açık", "Devam", "Kapalı", "Gecikti"]
UYGUNLUK = ["Uygun", "Kısmen Uygun", "Uygun Değil"]
YASAM_DONGUSU = ["Hammadde temini", "Tasarım ve geliştirme", "Üretim / hizmet sunumu",
                 "Depolama", "Taşıma / teslimat", "Kullanım", "Ömür sonu işlem", "Nihai bertaraf"]
# Seçenek içinde virgül kullanılmaz: Excel satır içi listede virgülü ayırıcı sayar.
BOYUT_KATEGORI = ["Havaya emisyon", "Suya deşarj", "Toprağa salım", "Hammadde ve doğal kaynak",
                  "Enerji kullanımı", "Enerji salımı (ısı / gürültü / titreşim / ışık)",
                  "Atık ve yan ürün", "Alan kullanımı ve biyoçeşitlilik"]
KOSUL = ["Normal", "Anormal (bakım / devreye alma / duruş)", "Acil durum"]
KONTROL = ["Doğrudan kontrol", "Etkilenebilir (tedarikçi / müşteri / dış kaynak)"]

# ---------------------------------------------------------------- boyut
# Puanlama: Şiddet × Olasılık/Sıklık × Kapsam (1–75). Eşik >= 24 önemli.
# Ek-A A.6.1.2: diğer kriterler (yasal şart, ilgili taraf) yalnız önemsiz olanı
# önemliye yükseltebilir; çevresel kritere göre önemli olanı önemsizleştiremez.
PUAN_ONEMLI = ('=IF(AND(COUNT([Şiddet]{r},[Olasılık / Sıklık]{r},[Kapsam]{r})=0,[Uygunluk Yükümlülüğü Var mı?]{r}="",[İlgili Taraf Şikâyeti / Endişesi]{r}=""),"",'
               'IF(OR(N([Skor]{r})>=24,'
               'AND([Uygunluk Yükümlülüğü Var mı?]{r}="Evet",[Yükümlülük Uygunluğu]{r}<>"Uygun",[Yükümlülük Uygunluğu]{r}<>""),'
               '[İlgili Taraf Şikâyeti / Endişesi]{r}="Evet",'
               'AND([İşletme Koşulu]{r}="Acil durum",[Şiddet]{r}>=4)),"Önemli",'
               'IF(OR([Skor]{r}="",[Uygunluk Yükümlülüğü Var mı?]{r}="",[İlgili Taraf Şikâyeti / Endişesi]{r}="",'
               'AND([Uygunluk Yükümlülüğü Var mı?]{r}="Evet",[Yükümlülük Uygunluğu]{r}="")),"EKSİK","Önemsiz")))')
FILTRE_ONEMLI = ('=IF(COUNTA([S1 Yasal sınır / izin şartı var mı?]{r}:[S5 Acil durumda ciddi etki?]{r})=0,"",'
                 'IF(COUNTIF([S1 Yasal sınır / izin şartı var mı?]{r}:[S5 Acil durumda ciddi etki?]{r},"Evet")>0,'
                 '"Önemli",IF(COUNTA([S1 Yasal sınır / izin şartı var mı?]{r}:[S5 Acil durumda ciddi etki?]{r})<5,'
                 '"EKSİK","Önemsiz")))')


# Onem derecesinin ortak kabul yetkisindeki karsiligi (YS-PR-01).
ONAY_SATIRLARI = [["Onay", "Önemsiz", "Değerlendirmeyi süreç sahibi onaylar"],
                  ["Onay", "Önemli", "Kontrolü ve gerekiyorsa çevre amacını süreç sahibi ile üst yönetim birlikte onaylar"]]


def boyut(bilgi, yol):
    k = _kayit(bilgi, "boyut")
    filtre = bilgi.get("yontem") == "filtre"
    k.bilgi_sayfasi(
        aciklama=("ISO 14001 Madde 6.1.2 (dokümante bilgi olarak muhafaza edilir): faaliyet, ürün ve "
                  "hizmetlerin kontrol edilebilen ve etkilenebilen çevre boyutları, ilgili çevresel "
                  "etkiler, önemlilik kriterleri ve önemli çevre boyutları. Yaşam döngüsü bakış açısı "
                  "ile normal, anormal ve acil durum koşulları değerlendirilir. Yöntem: "
                  + ("nitel filtre (beş soru; herhangi biri 'Evet' ise önemli)." if filtre else
                     "puanlama (Şiddet × Olasılık/Sıklık × Kapsam; eşik 24) + yasal/ilgili taraf/acil durum "
                     "yükseltme kuralları.")),
        kullanim_notu=("'Önemli mi?' sütunu formüldür, elle yazılmaz. Yasal şart ve ilgili taraf şikâyeti bir "
                       "boyutu önemliye yükseltebilir, önemsize düşüremez (Ek A.6.1.2). Tablo yılda en az bir kez; "
                       "ayrıca yeni ürün, proses veya hammadde, tesis veya mevzuat değişikliği, çevre kazası ve "
                       "ilgili taraf şikâyetinden sonra güncellenir."))
    ortak_bas = ["Sıra No", "Süreç No", "Bölüm / Süreç", "Faaliyet / Ürün / Hizmet", "Yaşam Döngüsü Aşaması",
                 "Çevre Boyutu", "Boyut Kategorisi", "Çevresel Etki", "Etki Yönü", "İşletme Koşulu",
                 "Kontrol / Etki Düzeyi", "Mevcut Kontroller"]
    son_bas = ["Önemli mi?", "Operasyonel Kontrol (Doküman Kodu)", "Çevre Amacı No", "İzleme Parametresi",
               "Sorumlu", "Son Gözden Geçirme", "Durum"]
    liste = {"Yaşam Döngüsü Aşaması": YASAM_DONGUSU, "Boyut Kategorisi": BOYUT_KATEGORI,
             "Etki Yönü": ["Olumsuz", "Olumlu"], "İşletme Koşulu": KOSUL,
             "Kontrol / Etki Düzeyi": KONTROL, "Durum": DURUM}
    if filtre:
        sorular = ["S1 Yasal sınır / izin şartı var mı?", "S2 İlgili taraf şikâyeti / endişesi var mı?",
                   "S3 Etki geri dönüşümsüz veya tehlikeli madde içeriyor mu?",
                   "S4 Kritik kaynak tüketimi / yüksek hacim?", "S5 Acil durumda ciddi etki?"]
        bas = ortak_bas + ["İlgili Uygunluk Yükümlülüğü"] + sorular + son_bas
        for s in sorular:
            liste[s] = EVET_HAYIR
        formul = {"Önemli mi?": FILTRE_ONEMLI}
        isi = []
    else:
        bas = ortak_bas + ["İlgili Uygunluk Yükümlülüğü", "Uygunluk Yükümlülüğü Var mı?",
                           "Yükümlülük Uygunluğu", "İlgili Taraf Şikâyeti / Endişesi",
                           "Şiddet", "Olasılık / Sıklık", "Kapsam", "Skor"] + son_bas
        liste.update({"Uygunluk Yükümlülüğü Var mı?": EVET_HAYIR, "Yükümlülük Uygunluğu": UYGUNLUK,
                      "İlgili Taraf Şikâyeti / Endişesi": EVET_HAYIR,
                      "Şiddet": [1, 2, 3, 4, 5], "Olasılık / Sıklık": [1, 2, 3, 4, 5], "Kapsam": [1, 2, 3]})
        formul = {"Skor": '=IF(AND([Şiddet]{r}<>"",[Olasılık / Sıklık]{r}<>"",[Kapsam]{r}<>""),'
                          '[Şiddet]{r}*[Olasılık / Sıklık]{r}*[Kapsam]{r},"")',
                  "Önemli mi?": PUAN_ONEMLI}
        isi = ["Skor"]
    ornek = [["1", "", "ÖRNEK — Boyahane", "Toz boya kürleme fırını", "Üretim / hizmet sunumu",
              "Doğal gaz yakımı kaynaklı baca emisyonu", "Havaya emisyon",
              "Hava kalitesinin bozulması, sera gazı", "Olumsuz", "Normal", "Doğrudan kontrol",
              "Brülör bakımı, baca ölçümü"] + [""] * (len(bas) - 12)]
    k.sayfa("Çevre Boyutları", bas, ornek, listeler=liste, formuller=formul, isi_haritasi=isi,
            durum_sutunu="Durum", bos_satir=80,
            notlar={"Süreç No": "Süreç kartının numarası: SR-01.",
                    "Yaşam Döngüsü Aşaması": "Ayrıntılı yaşam döngüsü değerlendirmesi (LCA) gerekmez; "
                    "kuruluşun kontrol edebildiği veya etkileyebildiği aşamalar düşünülür (Ek A.6.1.2).",
                    "Kontrol / Etki Düzeyi": "Tedarikçi, taşeron, müşteri kullanımı ve ömür sonu "
                    "boyutları 'Etkilenebilir' olarak ayrıca değerlendirilir.",
                    "Önemli mi?": "Formül. Sonucun nedeni soldaki ölçüt sütunlarında görülür."})
    if filtre:
        k.sayfa("Yöntem", ["Soru", "Evet ise", "Açıklama"], [
            ["S1", "Önemli", "Emisyon/deşarj sınır değeri, çevre izni şartı, atık yükümlülüğü gibi yasal şart"],
            ["S2", "Önemli", "Komşu, belediye, müşteri veya STK şikâyeti/beklentisi (Madde 4.2, 7.4)"],
            ["S3", "Önemli", "Tehlikeli atık, tehlikeli madde, toprak/yer altı suyu kirliliği, biyoçeşitlilik kaybı"],
            ["S4", "Önemli", "Kuruluş toplamında ilk %80'i oluşturan enerji, su veya hammadde tüketimi"],
            ["S5", "Önemli", "Yangın, döküntü, sızıntı gibi senaryoda etki alanı tesis dışına taşabilir"],
            ["Kural", "—", "Hiçbiri 'Evet' değilse önemsiz; boyut kayıtta kalır ve yılda bir yeniden sorulur."],
            *ONAY_SATIRLARI],
            genislikler=[10, 12, 90])
    else:
        k.sayfa("Yöntem", ["Parametre", "Değer", "Tanım"], [
            ["Şiddet", 1, "İhmal edilebilir — etki ölçülemez, tamamen geri dönüşlü"],
            ["Şiddet", 2, "Düşük — sınır değerin çok altında, kısa süreli, tesis içi"],
            ["Şiddet", 3, "Orta — sınır değere yakın veya tehlikesiz atık/kaynak tüketimi kayda değer"],
            ["Şiddet", 4, "Yüksek — tehlikeli madde/atık, sınır değer aşımı riski, uzun süreli etki"],
            ["Şiddet", 5, "Çok yüksek — geri dönüşümsüz hasar, toprak/yer altı suyu kirliliği, ekosistem kaybı"],
            ["Olasılık / Sıklık", 1, "Yılda bir veya daha seyrek / pratikte olası değil"],
            ["Olasılık / Sıklık", 2, "Yılda birkaç kez"], ["Olasılık / Sıklık", 3, "Ayda bir"],
            ["Olasılık / Sıklık", 4, "Haftada bir"], ["Olasılık / Sıklık", 5, "Sürekli / her gün"],
            ["Kapsam", 1, "Tesis içi"], ["Kapsam", 2, "Tesis dışı yerel (komşu, mahalle, dere)"],
            ["Kapsam", 3, "Bölgesel / küresel (iklim, havza)"],
            ["Eşik", ">=24", "Önemli çevre boyutu"],
            ["Yükseltme", "Yasal şart + uygunluk 'Uygun' değil", "Skor ne olursa olsun önemli"],
            ["Yükseltme", "İlgili taraf şikâyeti 'Evet'", "Skor ne olursa olsun önemli"],
            ["Yükseltme", "Acil durum + Şiddet >= 4", "Skor ne olursa olsun önemli"], *ONAY_SATIRLARI],
            genislikler=[18, 26, 70])
    k.ozet_sayfasi("Özet", "Çevre Boyutları", "Önemli mi?", ["Önemli", "Önemsiz", "EKSİK"])
    return k.kaydet(yol)


def riskfirsat(bilgi, yol):
    k = _kayit(bilgi, "riskfirsat")
    k.bilgi_sayfasi(
        aciklama=("Madde 6.1.1: çevre boyutları, uygunluk yükümlülükleri ve 4.1/4.2 hususlarından doğan, "
                  "ÇYS'nin amaçlanan çıktılarını etkileyebilecek riskler ve fırsatlar (ör. sel riskinin "
                  "tesisi etkilemesi, izin yenileme gecikmesi, yenilenebilir enerji teşviki). Çevresel etki "
                  "değerlendirmesinin kendisi Çevre Boyutları tablosundadır."),
        kullanim_notu="Girdi: İç-Dış Hususlar ve İlgili Taraflar Listesi, Çevre Boyutları, Uygunluk Yükümlülükleri. "
                      "YGG öncesi gözden geçirilir.")
    bas = ["No", "Tarih", "Süreç No", "Kaynak (husus / boyut / yükümlülük)", "Tür", "Kategori", "Tanım",
           "Olasılık (1-5)", "Etki (1-5)", "Skor", "Öncelik", "Aksiyon", "Sorumlu", "Termin",
           "Etkinlik Değerlendirmesi", "Durum"]
    k.sayfa("Risk ve Fırsatlar", bas, [["RF-01", "", "", "ÖRNEK — Dış husus: iklim (Amd 1:2024)", "Risk",
            "İklim", "Sağanak yağışta atık sahasından yağmur suyu ile kirletici taşınması"] + [""] * 9],
            listeler={"Tür": ["Risk", "Fırsat"], "Olasılık (1-5)": [1, 2, 3, 4, 5], "Etki (1-5)": [1, 2, 3, 4, 5],
                      "Kategori": ["Çevre boyutu", "Uygunluk yükümlülüğü", "İklim", "Kaynak erişimi",
                                   "Tedarik zinciri", "İtibar / ilgili taraf", "Teknoloji", "Finansal"],
                      "Durum": DURUM},
            formuller={"Skor": '=IF(OR([Olasılık (1-5)]{r}="",[Etki (1-5)]{r}=""),"",[Olasılık (1-5)]{r}*[Etki (1-5)]{r})',
                       "Öncelik": ys_risk.oncelik_formulu("Skor", ["Olasılık (1-5)", "Etki (1-5)"])},
            isi_haritasi=["Skor"], durum_sutunu="Durum", bos_satir=40, notlar={"Süreç No": "Süreç kartının numarası: SR-01."})
    ys_risk.yontem_sayfasi(k, [
        ["Etki", 1, "Çevre amaçlarına ve izinlere etkisi yok"], ["Etki", 2, "Bir çevre amacı gecikir, iç düzeltmeyle giderilir"],
        ["Etki", 3, "Bir çevre amacı tutmaz veya komşu şikâyeti gelir"],
        ["Etki", 4, "Yasal şart karşılanamaz, ceza veya izin sorunu doğar"],
        ["Etki", 5, "Faaliyet durdurulur, izin iptal edilir veya kalıcı çevre zararı oluşur"],
        ["Fırsat", "1-5", "Aynı ölçekle beklenen faydanın büyüklüğü puanlanır"],
        ["Öncelik", "15 ve üstü", "Yüksek: aksiyon, sorumlu ve termin yazılır"],
        ["Öncelik", "8 ile 14 arası", "Orta: aksiyon planlanır veya neden beklendiği yazılır"],
        ["Öncelik", "7 ve altı", "Düşük: izlenir"]])
    return k.kaydet(yol)


def baglam(bilgi, yol):
    k = _kayit(bilgi, "baglam")
    k.bilgi_sayfasi(aciklama=("Madde 4.1 ve 4.2. 4.1 hususları kuruluşu etkileyen ve kuruluştan etkilenen "
                              "çevresel durumları (iklim, hava/su kalitesi, arazi kullanımı, mevcut kirlilik, "
                              "doğal kaynak erişimi, biyoçeşitlilik) kapsar. Amd 1:2024: iklim değişikliğinin "
                              "ilgili bir husus olup olmadığına gerekçeli karar verilir."),
                    kullanim_notu="Yılda bir ve YGG öncesi gözden geçirilir. 'Uygunluk yükümlülüğü mü?' Evet "
                                  "olan beklentiler Uygunluk Yükümlülükleri Listesine aktarılır.")
    k.sayfa("İç-Dış Hususlar", ["No", "İç / Dış", "Başlık", "Husus", "ÇYS'ye Etkisi",
            "İlgili Risk/Fırsat No", "Son Gözden Geçirme"],
            [["H-01", "Dış", "Çevresel durum / İklim", "ÖRNEK — Havzada kuraklık ve su kısıtı uyarıları",
              "Proses suyu teminin kısıtlanması, geri kazanım ihtiyacı", "RF-02", ""]],
            listeler={"İç / Dış": ["İç", "Dış"],
                      "Başlık": ["Çevresel durum / İklim", "Çevresel durum / Su", "Çevresel durum / Hava",
                                 "Çevresel durum / Toprak ve biyoçeşitlilik", "Yasal / düzenleyici",
                                 "Ekonomik / pazar", "Teknolojik", "Sosyal / komşuluk",
                                 "İç: kaynak ve yetkinlik", "İç: strateji ve kültür", "İç: altyapı"]},
            bos_satir=30)
    k.sayfa("İlgili Taraflar", ["No", "İlgili Taraf", "İç / Dış", "İhtiyaç ve Beklentiler",
            "Uygunluk yükümlülüğü mü? (6.1.3'e aktarılır)", "Karşılama Yöntemi", "İletişim Kanalı"],
            [["T-01", "Çevre, Şehircilik ve İklim Değişikliği Bakanlığı / İl Müdürlüğü", "Dış",
              "Çevre izni şartları, atık beyanı, denetimde belge sunumu", "Evet",
              "Uygunluk yükümlülükleri takibi, izin takip listesi", "Entegre Çevre Bilgi Sistemi, resmi yazı"],
             ["T-02", "Komşu işletmeler ve yakın yerleşim", "Dış", "Koku, toz, gürültü ve trafik etkisinin "
              "sınırlanması", "Hayır (gönüllü taahhüt edilirse Evet)", "Şikâyet kaydı, ölçüm", "Telefon, web formu"],
             ["T-03", "Müşteriler", "Dış", "Ürün çevre beyanı, karbon ayak izi verisi, ambalaj şartları",
              "Sözleşmede varsa Evet", "Müşteri şartname takibi", "Satış birimi"]],
            listeler={"İç / Dış": ["İç", "Dış"]}, bos_satir=25)
    return k.kaydet(yol)


# Ad listesi kasıtlı olarak tarih/sayı içermez: Resmî Gazete künyesi mevzuat.gov.tr'den
# teyit edilerek yazılır. Uydurma künye denetimde güveni tümden bitirir.
MEVZUAT = [
    ("Kanun", "2872 sayılı Çevre Kanunu", "Tümü; m.8 kirletme yasağı (diğer madde numaraları mevzuat.gov.tr'den teyit edilir)"),
    ("Kanun", "7552 sayılı İklim Kanunu", "Sera gazı izleme/raporlama, emisyon ticaret sistemi kapsamı"),
    ("Kanun", "5627 sayılı Enerji Verimliliği Kanunu", "Enerji yöneticisi ve etüt yükümlülüğü (eşik üstü tüketimde)"),
    ("Yönetmelik", "Çevre İzin ve Lisans Yönetmeliği", "Ek-1/Ek-2 tesis, geçici faaliyet belgesi, çevre izni"),
    ("Yönetmelik", "Çevresel Etki Değerlendirmesi Yönetmeliği", "ÇED kararı şartları (kararı olan tesisler)"),
    ("Yönetmelik", "Çevre Denetimi Yönetmeliği", "İç denetim, denetimde belge sunumu"),
    ("Yönetmelik", "Çevre Yönetim Hizmetleri Hakkında Yönetmelik", "Çevre görevlisi / çevre yönetim birimi"),
    ("Yönetmelik", "Atık Yönetimi Yönetmeliği", "Atık kodu, geçici depolama süresi, lisanslı tesis, yıllık beyan"),
    ("Yönetmelik", "Sıfır Atık Yönetmeliği", "Sıfır atık yönetim sistemi ve belge"),
    ("Yönetmelik", "Ambalaj Atıklarının Kontrolü Yönetmeliği", "Piyasaya süren / ambalaj üreticisi yükümlülükleri"),
    ("Yönetmelik", "Atık Yağların Yönetimi Yönetmeliği", ""),
    ("Yönetmelik", "Bitkisel Atık Yağların Kontrolü Yönetmeliği", "Yemekhane varsa"),
    ("Yönetmelik", "Atık Pil ve Akümülatörlerin Kontrolü Yönetmeliği", ""),
    ("Yönetmelik", "Atık Elektrikli ve Elektronik Eşyaların Yönetimi Hakkında Yönetmelik", ""),
    ("Yönetmelik", "Ömrünü Tamamlamış Lastiklerin Kontrolü Yönetmeliği", "Araç filosu varsa"),
    ("Yönetmelik", "Hafriyat Toprağı, İnşaat ve Yıkıntı Atıklarının Kontrolü Yönetmeliği", "İnşaat/tadilat varsa"),
    ("Yönetmelik", "Tıbbi Atıkların Kontrolü Yönetmeliği", "Revir/sağlık birimi varsa"),
    ("Yönetmelik", "Sanayi Kaynaklı Hava Kirliliğinin Kontrolü Yönetmeliği", "Baca, emisyon ölçümü"),
    ("Yönetmelik", "Isınmadan Kaynaklanan Hava Kirliliğinin Kontrolü Yönetmeliği", ""),
    ("Yönetmelik", "Su Kirliliği Kontrolü Yönetmeliği", "Atıksu deşarj standartları"),
    ("Yönetmelik", "Toprak Kirliliğinin Kontrolü ve Noktasal Kaynaklı Kirlenmiş Sahalara Dair Yönetmelik", "Faaliyet ön bilgi formu"),
    ("Yönetmelik", "Çevresel Gürültünün Değerlendirilmesi ve Yönetimi Yönetmeliği", ""),
    ("Yönetmelik", "Sera Gazı Emisyonlarının Takibi Hakkında Yönetmelik", "İzleme planı ve doğrulanmış rapor (kapsamdaysa)"),
    ("Yönetmelik", "Florlu Sera Gazları Hakkında Yönetmelik", "Soğutma/iklimlendirme ekipmanı kaçak kontrolü"),
    ("Yönetmelik", "Ozon Tabakasını İncelten Maddelere İlişkin Yönetmelik", ""),
    ("Yönetmelik", "Kimyasalların Kaydı, Değerlendirilmesi, İzni ve Kısıtlanması Hakkında Yönetmelik (KKDİK)", ""),
    ("Yönetmelik", "Zararlı Maddeler ve Karışımlara İlişkin Güvenlik Bilgi Formları Hakkında Yönetmelik", ""),
    ("Yönetmelik", "Büyük Endüstriyel Kazaların Önlenmesi ve Etkilerinin Azaltılması Hakkında Yönetmelik", "BEKRA kapsamındaysa"),
    ("Yönetmelik", "Tehlikeli Malların Karayoluyla Taşınması Hakkında Yönetmelik", "Tehlikeli madde/atık sevkiyatı"),
    ("Diğer şart", "Belediye atıksu bağlantı izni / kanal deşarj şartları", ""),
    ("Diğer şart", "Müşteri / grup şirketi çevre şartları ve gönüllü taahhütler", ""),
    ("Diğer şart", "TS EN ISO 14001 (geçerli sürüm)", ""),
]


def yasal(bilgi, yol):
    k = _kayit(bilgi, "yasal")
    k.bilgi_sayfasi(aciklama=("Madde 6.1.3 (dokümante bilgi olarak muhafaza edilir) ve 9.1.2 (uygunluk "
                              "değerlendirmesi kanıtı saklanır). Liste bir başlangıç önerisidir; kuruluşa "
                              "uygulanabilirlik ve Resmî Gazete künyesi (ilk yayın + son değişiklik) "
                              "mevzuat.gov.tr'den teyit edilmeden kesinleşmiş sayılmaz."),
                    kullanim_notu=("Her yükümlülük için uygunluk değerlendirme sıklığı tanımlanır (önemli boyutla "
                                   "ilişkili yükümlülükte en az 6 ayda bir, diğerlerinde yılda bir); mevzuat "
                                   "değişikliğinde o yükümlülük için 30 gün içinde yeniden değerlendirilir."))
    satir = [[i + 1, t, ad, "[TEYİT: RG tarih/sayı]", "[TEYİT]", ilgili or "[DOLDURULACAK: ilgili maddeler]",
              "", "Evet", "", "", "", "", "", "", ""] for i, (t, ad, ilgili) in enumerate(MEVZUAT)]
    k.sayfa("Yükümlülükler", ["No", "Tür", "Mevzuat / Şart", "İlk Yayın RG Tarih-Sayı",
            "Son Değişiklik RG Tarih-Sayı", "İlgili Maddeler / Yükümlülük", "İlgili Çevre Boyutu No",
            "Uygulanabilir mi?", "Gerekçe (uygulanmıyorsa)", "Sorumlu", "Değerlendirme Sıklığı",
            "Son Uygunluk Değerlendirme Tarihi", "Uygunluk Durumu", "Kanıt / Kayıt", "Aksiyon (DÖF No)"],
            satir, genislikler=[5, 11, 48, 18, 18, 34, 14, 12, 24, 16, 14, 16, 14, 26, 14],
            listeler={"Uygulanabilir mi?": EVET_HAYIR, "Uygunluk Durumu": UYGUNLUK,
                      "Değerlendirme Sıklığı": ["6 aylık", "Yıllık", "Değişiklikte"]},
            durum_sutunu="Uygunluk Durumu", bos_satir=20)
    return k.kaydet(yol)


def izin(bilgi, yol):
    k = _kayit(bilgi, "izin")
    k.bilgi_sayfasi(aciklama=("Madde 6.1.3 ve 9.1.2: çevre izni/lisansı, geçici faaliyet belgesi, ÇED kararı, "
                              "atıksu bağlantı izni, sıfır atık belgesi, emisyon ve deşarj ölçüm raporları gibi "
                              "süreli belgelerin takibi. 'Kalan Gün' ve 'Uyarı' sütunları formüldür."),
                    kullanim_notu="Yenileme başvurusu, ilgili mevzuatın öngördüğü süreden ve en az 90 gün önceden "
                                  "planlanır; 'Uyarı' Kırmızı olan belge YGG ve DÖF gündemine alınır.")
    k.sayfa("Belgeler", ["No", "Belge / İzin", "Veren Kurum", "Belge No", "Kapsam (Ek-1/Ek-2 konu)",
            "Düzenleme Tarihi", "Geçerlilik Bitiş Tarihi", "Kalan Gün", "Uyarı", "Yenileme Sorumlusu",
            "İlgili Yükümlülük No", "Belgenin Yeri"],
            [["İZ-01", "ÖRNEK — Çevre İzin Belgesi (hava emisyonu)", "Çevre, Şehircilik ve İklim Değişikliği "
              "Bakanlığı", "[DOLDURULACAK]", "", "", "", "", "", "", "", ""]],
            listeler={"Uyarı": ["Yeşil", "Sarı", "Kırmızı"]},
            formuller={"Kalan Gün": '=IF([Geçerlilik Bitiş Tarihi]{r}="","",[Geçerlilik Bitiş Tarihi]{r}-TODAY())',
                       "Uyarı": '=IF([Kalan Gün]{r}="","",IF([Kalan Gün]{r}<=90,"Kırmızı",IF([Kalan Gün]{r}<=180,"Sarı","Yeşil")))'},
            bos_satir=25,
            notlar={"Geçerlilik Bitiş Tarihi": "Tarih biçiminde gir (GG.AA.YYYY). Süresiz belgede boş bırak."})
    _tarih_bicimi(k, "Belgeler", ["Düzenleme Tarihi", "Geçerlilik Bitiş Tarihi"])
    return k.kaydet(yol)


def atik(bilgi, yol):
    k = _kayit(bilgi, "atik")
    k.bilgi_sayfasi(aciklama=("Madde 8.1 ve Atık Yönetimi Yönetmeliği: atık kodları (Ek-4 listesi; tehlikeli "
                              "atıklar '*' işaretli), kaynağı, geçici depolama, lisanslı taşıma/bertaraf/geri "
                              "kazanım tesisi, Mobil Atık Takip Formu ve yıllık atık beyanı. Aylık miktar sayfası "
                              "atık yoğunluğu göstergesini hesaplar."),
                    kullanim_notu=("Atık kodu ve tehlikeli/tehlikesiz ayrımı yönetmelik listesinden teyit edilir; "
                                   "geçici depolama süresi ve yıllık beyan tarihi yürürlükteki yönetmelikten "
                                   "kontrol edilir. Lisans geçerliliği her sevkiyat öncesi doğrulanır."))
    k.sayfa("Atık Envanteri", ["No", "Atık Adı", "Atık Kodu", "Tehlikeli mi?", "Kaynağı (Süreç)",
            "Fiziksel Hâl", "Geçici Depolama Yeri", "Azami Depolama Süresi", "Yönetim Yolu",
            "Lisanslı Firma", "Lisans Geçerlilik Tarihi", "Taşıma Belgesi", "İlgili Çevre Boyutu No", "Not"],
            [["A-01", "ÖRNEK — Kontamine ambalaj", "15 01 10*", "Evet", "Boyahane", "Katı",
              "Tehlikeli atık geçici depolama alanı", "[TEYİT]", "Geri kazanım (R)", "[DOLDURULACAK]",
              "", "Mobil Atık Takip Formu", "", ""]],
            listeler={"Tehlikeli mi?": EVET_HAYIR, "Fiziksel Hâl": ["Katı", "Sıvı", "Çamur", "Gaz"],
                      "Yönetim Yolu": ["Önleme / azaltma", "Yeniden kullanım", "Geri dönüşüm",
                                       "Geri kazanım (R)", "Bertaraf (D)"],
                      "Taşıma Belgesi": ["Mobil Atık Takip Formu", "Sevk irsaliyesi", "Belediye teslim"]},
            bos_satir=40,
            notlar={"Atık Kodu": "Altı haneli kod; tehlikeli atık kodu '*' ile biter. Ayna kodlarda analiz istenir."})
    aylar = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]
    k.sayfa("Aylık Miktar (kg)", ["Atık No", "Atık Kodu"] + aylar + ["Yıllık Toplam", "Beyan Edilen", "Fark"],
            [], formuller={"Yıllık Toplam": '=IF(COUNT([Oca]{r}:[Ara]{r})=0,"",SUM([Oca]{r}:[Ara]{r}))',
                           "Fark": '=IF(OR([Yıllık Toplam]{r}="",[Beyan Edilen]{r}=""),"",[Yıllık Toplam]{r}-[Beyan Edilen]{r})'},
            bos_satir=40,
            notlar={"Fark": "Sıfırdan farklıysa yıllık beyan veya tartım kaydı yeniden kontrol edilir."})
    k.ozet_sayfasi("Özet", "Atık Envanteri", "Yönetim Yolu",
                   ["Önleme / azaltma", "Yeniden kullanım", "Geri dönüşüm", "Geri kazanım (R)", "Bertaraf (D)"])
    return k.kaydet(yol)


def kaynak(bilgi, yol):
    k = _kayit(bilgi, "kaynak")
    k.bilgi_sayfasi(aciklama=("Madde 9.1.1: enerji, su ve hammadde tüketimi ile üretim/hizmet miktarına göre "
                              "yoğunluk göstergeleri (ör. kWh/ton, m³/ton). Çevre amaçlarının izlenmesinde ve "
                              "sera gazı (kapsam 1-2) hesabında girdi olarak kullanılır."),
                    kullanim_notu="Fatura veya sayaç okumasıyla ay kapanışından sonraki 10 gün içinde girilir. "
                                  "Yoğunluk sütunları formüldür.")
    k.sayfa("Aylık Tüketim", ["Yıl", "Ay", "Üretim / Hizmet Miktarı", "Birim", "Elektrik (kWh)",
            "Doğal Gaz (Sm³)", "Akaryakıt (L)", "Şebeke Suyu (m³)", "Kuyu / Yüzey Suyu (m³)",
            "Ana Hammadde (ton)", "Elektrik Yoğunluğu (kWh/birim)", "Su Yoğunluğu (m³/birim)",
            "Kaynak (fatura / sayaç)", "Not"], [],
            listeler={"Ay": ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]},
            formuller={"Elektrik Yoğunluğu (kWh/birim)": '=IF(OR([Üretim / Hizmet Miktarı]{r}="",[Üretim / Hizmet Miktarı]{r}=0,[Elektrik (kWh)]{r}=""),"",[Elektrik (kWh)]{r}/[Üretim / Hizmet Miktarı]{r})',
                       "Su Yoğunluğu (m³/birim)": '=IF(OR([Üretim / Hizmet Miktarı]{r}="",[Üretim / Hizmet Miktarı]{r}=0),"",([Şebeke Suyu (m³)]{r}+[Kuyu / Yüzey Suyu (m³)]{r})/[Üretim / Hizmet Miktarı]{r})'},
            isi_haritasi=["Elektrik Yoğunluğu (kWh/birim)", "Su Yoğunluğu (m³/birim)"], bos_satir=36)
    return k.kaydet(yol)


def kimyasal(bilgi, yol):
    k = _kayit(bilgi, "kimyasal")
    k.bilgi_sayfasi(aciklama=("Madde 6.1.2, 8.1 ve 8.2: çevreye zararlı madde ve karışımların envanteri, Türkçe "
                              "Güvenlik Bilgi Formu takibi, depolama uyumluluğu, döküntü önlemi (sızdırmaz "
                              "zemin, tava) ve BEKRA eşik kontrolü."),
                    kullanim_notu="Yeni kimyasal satın alınmadan önce Değişiklik Yönetimine girer; Güvenlik Bilgi "
                                  "Formu 12. bölüm (ekolojik bilgi) ve 13. bölüm (bertaraf) okunur.")
    k.sayfa("Envanter", ["Ticari Ad", "Tedarikçi", "Kullanım Yeri", "Zararlılık (H ifadeleri)",
            "Çevreye Zararlı mı? (H400-H413)", "Güvenlik Bilgi Formu Var mı?", "Form Tarihi", "Azami Stok (kg/L)",
            "Depolama Yeri", "Döküntü Önlemi", "Atık Kodu (boşalan ambalaj / kalıntı)", "Çevre Boyutu No"],
            [], listeler={"Çevreye Zararlı mı? (H400-H413)": EVET_HAYIR, "Güvenlik Bilgi Formu Var mı?": EVET_HAYIR,
                          "Döküntü Önlemi": ["Sızdırmaz tava", "Sızdırmaz zemin + kanal", "Döküntü kiti", "Yok"]},
            bos_satir=50)
    return k.kaydet(yol)


def acil(bilgi, yol):
    k = _kayit(bilgi, "acil")
    k.bilgi_sayfasi(aciklama=("Madde 6.1.1 (potansiyel acil durumların belirlenmesi) ve 8.2 (dokümante bilgi): "
                              "çevresel sonuçları olan acil durum senaryoları, müdahale ekipmanı ve en az yılda "
                              "bir yapılan tatbikatların değerlendirilmesi."),
                    kullanim_notu="Her tatbikattan ve gerçek olaydan sonra senaryo ve plan 30 gün içinde gözden "
                                  "geçirilir. İSG acil durum planı ile birlikte yürütülebilir.")
    k.sayfa("Senaryolar", ["No", "Senaryo", "Konum", "Olası Çevresel Etki", "Önleyici Kontroller",
            "Müdahale Ekipmanı", "Müdahale Ekibi (rol)", "Dış Bildirim (kurum)", "Test Sıklığı",
            "Son Test Tarihi", "İlgili Çevre Boyutu No"],
            [["S-01", "ÖRNEK — Atık yağ tankından döküntü", "Bakım atölyesi", "Toprak ve yağmur suyu kanalı kirliliği",
              "Sızdırmaz tava, haftalık kontrol", "Döküntü kiti, absorban", "", "", "Yıllık", "", ""]],
            listeler={"Test Sıklığı": ["6 aylık", "Yıllık"]}, bos_satir=20)
    k.sayfa("Tatbikatlar", ["Tarih", "Senaryo No", "Katılımcı Sayısı", "Müdahale Süresi (dk)", "Tespitler",
            "DÖF No", "Plan Güncellendi mi?"], [], listeler={"Plan Güncellendi mi?": EVET_HAYIR}, bos_satir=12)
    return k.kaydet(yol)


def tedarikci(bilgi, yol):
    k = _kayit(bilgi, "tedarikci")
    k.bilgi_sayfasi(aciklama=("Madde 8.1: dışarıya yaptırılan proseslerin kontrolü, satın almada çevre şartları ve "
                              "taşeronlar dahil tedarikçilere çevre şartlarının iletilmesi. Ağırlıklar 'Kriterler' "
                              "sayfasında; toplam formülle 100 kontrol edilir."),
                    kullanim_notu="Atık taşıma/bertaraf, kimyasal tedarik, bakım taşeronu gibi çevre boyutu "
                                  "taşıyan tedarikçiler işe başlamadan önce, sürekli olanlar yılda bir değerlendirilir.")
    kriter = [["Gerekli çevre izni / lisansı geçerli", 25], ["Atık ve kimyasal yönetim uygulaması", 20],
              ["Çevre olay / ceza geçmişi", 15], ["Saha kurallarına uyum (taşeron)", 15],
              ["ISO 14001 veya eşdeğer sistem", 10], ["Çevre bilgisi paylaşımı (GBF, ürün beyanı)", 10],
              ["İyileştirme önerisine yanıt", 5]]
    k.sayfa("Kriterler", ["Kriter", "Ağırlık (%)"], kriter + [["TOPLAM (100 olmalı)", f"=SUM(B{ILK_VERI}:B{ILK_VERI + 6})"]],
            genislikler=[60, 14])
    k.sayfa("Değerlendirme", ["Firma", "Ürün / Hizmet", "Değerlendirme Tarihi"] + [c[0] for c in kriter] +
            ["Ağırlıklı Puan", "Sonuç", "İletilen Çevre Şartları"], [],
            listeler={c[0]: [0, 1, 2, 3, 4, 5] for c in kriter},
            formuller={"Ağırlıklı Puan": "=IF(COUNT(D{r}:J{r})<7,\"\",(" + "+".join(
                f"{h}{{r}}*Kriterler!$B${i}" for i, h in enumerate("DEFGHIJ", start=ILK_VERI)) + ")/5)",
                       "Sonuç": '=IF([Ağırlıklı Puan]{r}="","",IF([Ağırlıklı Puan]{r}>=70,"Onaylı",IF([Ağırlıklı Puan]{r}>=50,"Şartlı","Red")))'},
            bos_satir=30,
            notlar={"Ağırlıklı Puan": "Her kriter 0-5 puan; ağırlıklarla 0-100 ölçeğine çevrilir. Lisansı geçersiz "
                    "atık firması puandan bağımsız kullanılmaz."})
    return k.kaydet(yol)


def iletisim(bilgi, yol):
    k = _kayit(bilgi, "iletisim")
    k.bilgi_sayfasi(aciklama=("Madde 7.4 (iletişim kanıtı saklanır) ve 9.3 f: iç/dış çevre iletişimi, ilgili "
                              "taraf şikâyetleri ve resmi kurum yazışmaları. Şikâyete yanıt süresi formülle izlenir."),
                    kullanim_notu="Dış şikâyet 2 iş günü içinde alındı bilgisiyle yanıtlanır, 15 gün içinde "
                                  "sonuçlandırılır; önemli çevre boyutuyla ilgiliyse boyut tablosu güncellenir.")
    k.sayfa("Kayıtlar", ["No", "Tarih", "Yön", "İlgili Taraf", "Konu", "Tür", "Kanal", "Yanıt Tarihi",
            "Yanıt Süresi (gün)", "Sonuç", "İlgili Boyut / DÖF No", "Durum"], [],
            listeler={"Yön": ["Gelen", "Giden", "İç"], "Tür": ["Şikâyet", "Bilgi talebi", "Resmi yazı",
                      "Denetim", "Duyuru", "Öneri"],
                      "Kanal": ["Telefon", "E-posta", "Web formu", "Resmi yazı", "Toplantı", "Pano"],
                      "Durum": DURUM},
            formuller={"Yanıt Süresi (gün)": '=IF(OR([Tarih]{r}="",[Yanıt Tarihi]{r}=""),"",[Yanıt Tarihi]{r}-[Tarih]{r})'},
            durum_sutunu="Durum", bos_satir=50)
    return k.kaydet(yol)


def degisiklik(bilgi, yol):
    k = _kayit(bilgi, "degisiklik")
    k.bilgi_sayfasi(aciklama=("Madde 8.1 (planlı değişikliklerin kontrolü), 6.1.2 a ve Ek A.1 değişim yönetimi; "
                              "ISO 14001:2026 geçişinde 6.3 değişikliklerin planlanması. Yeni hammadde, proses, "
                              "ekipman, tesis, tedarikçi veya mevzuat değişikliği çevre boyutu açısından önceden "
                              "değerlendirilir."),
                    kullanim_notu="Değişiklik uygulanmadan önce boyut tablosu ve uygunluk yükümlülükleri kontrol edilir.")
    k.sayfa("Değişiklikler", ["Değişiklik No", "Talep Tarihi", "Talep Eden (rol)", "Değişiklik Türü", "Tanım",
            "Geçici / Kalıcı", "Etkilenen Çevre Boyutları", "Yeni / Değişen Yükümlülük", "İzin Değişikliği Gerekir mi?",
            "Gerekli Önlemler", "Doküman Güncellemesi", "Çevre Onayı", "Uygulayan (ad ve görev)", "Devreye Alma Tarihi", "Durum"], [],
            listeler={"Değişiklik Türü": ["Hammadde / kimyasal", "Proses", "Ekipman", "Tesis / yerleşim",
                                          "Tedarikçi / taşeron", "Mevzuat", "Organizasyon"],
                      "Geçici / Kalıcı": ["Geçici", "Kalıcı"], "İzin Değişikliği Gerekir mi?": EVET_HAYIR,
                      "Çevre Onayı": ["Onaylandı", "Reddedildi", "Bekliyor"], "Durum": DURUM},
            durum_sutunu="Durum", bos_satir=40)
    return k.kaydet(yol)


def dof(bilgi, yol):
    k = _kayit(bilgi, "dof")
    k.bilgi_sayfasi(aciklama="Madde 10.2: uygunsuzluk ve düzeltici faaliyet; olumsuz çevresel etkinin "
                             "hafifletilmesi dahil. 'Önleyici faaliyet' ayrı süreç değildir; risk ve fırsat "
                             "sürecinde ele alınır.",
                    kullanim_notu="Etkinlik doğrulaması kapanıştan en az 1, en fazla 3 ay sonra yapılır. Yasal uymama, "
                                  "düzenleyici kurumla mutabakat gerektiriyorsa bu mutabakat yeni yükümlülük olur.")
    k.sayfa("DÖF", ["DÖF No", "Açılış Tarihi", "Kaynak", "Uygunsuzluk Tanımı", "Düzeltme ve Etki Azaltma",
            "Kök Neden", "Benzer Uygunsuzluk Var mı?", "Düzeltici Faaliyet", "Sorumlu", "Termin", "Kapanış Tarihi",
            "Etkinlik Doğrulama", "Boyut / Doküman Güncellendi mi?", "Durum"],
            [], listeler={"Kaynak": ["İç tetkik", "Dış tetkik", "Uygunluk değerlendirmesi", "Çevre olayı",
                                      "İlgili taraf şikâyeti", "İzleme-ölçme sonucu", "Resmi denetim", "YGG", "Tatbikat"],
                          "Benzer Uygunsuzluk Var mı?": EVET_HAYIR,
                          "Etkinlik Doğrulama": ["Etkin", "Etkin değil", "Bekliyor"],
                          "Boyut / Doküman Güncellendi mi?": EVET_HAYIR, "Durum": DURUM},
            durum_sutunu="Durum", bos_satir=60)
    return k.kaydet(yol)


def dokuman(bilgi, yol):
    k = _kayit(bilgi, "dokuman")
    k.bilgi_sayfasi(aciklama="Madde 7.5: iç ve dış kaynaklı dokümanların ana listesi (dış kaynaklı: mevzuat, "
                             "izin belgeleri, Güvenlik Bilgi Formları, lisanslı firma belgeleri).",
                    kullanim_notu="Kodu olmayan yol gösterici dosyalar bu listeye yazılmaz.")
    k.sayfa("İç Kaynaklı", ["Doküman Kodu", "Doküman Adı", "Tür", "Sahibi", "Yürürlük Tarihi",
            "Revizyon No", "Revizyon Tarihi", "Son Gözden Geçirme", "Dağıtım", "Saklama Süresi", "Durum"],
            [], listeler={"Durum": ["Taslak", "Yürürlükte", "Revizyonda", "İptal"]}, bos_satir=80)
    k.sayfa("Dış Kaynaklı", ["No", "Doküman / Standart / Mevzuat / İzin", "Kaynak", "Sürüm / Tarih",
            "Güncellik Kontrolü", "Bulunduğu Yer"], [], bos_satir=30)
    return k.kaydet(yol)


def izleme(bilgi, yol):
    k = _kayit(bilgi, "izleme")
    k.bilgi_sayfasi(aciklama="Madde 9.1.1: neyin, hangi yöntemle, ne zaman izlenip ölçüleceği; yasal ölçümler "
                             "(baca emisyonu, atıksu, gürültü) ve kalibre/doğrulanmış ölçüm cihazları.",
                    kullanim_notu="Periyotlar çevre izni şartlarından ve ilgili yönetmelikten teyit edilir. "
                                  "Sonraki tarih formüldür.")
    k.sayfa("Plan", ["Parametre", "Kaynak / Nokta", "Dayanak (izin şartı / yönetmelik / iç)", "Sıklık (ay)",
            "Yöntem / Akredite Laboratuvar", "Sınır / Hedef Değer", "Son Ölçüm Tarihi", "Sonraki Ölçüm",
            "Son Sonuç", "Uygunluk", "Sorumlu"],
            [["ÖRNEK — Baca gazı (NOx, CO)", "Kürleme fırını bacası", "Çevre izni / sanayi kaynaklı hava "
              "kirliliği mevzuatı", 24, "Akredite laboratuvar", "[TEYİT: izin şartı]", "", "", "", "", ""]],
            listeler={"Uygunluk": ["Uygun", "Uygun Değil", "Bekliyor"]},
            formuller={"Sonraki Ölçüm": '=IF(OR([Son Ölçüm Tarihi]{r}="",[Sıklık (ay)]{r}=""),"",EDATE([Son Ölçüm Tarihi]{r},[Sıklık (ay)]{r}))'},
            durum_sutunu="Uygunluk", bos_satir=30)
    k.sayfa("Ölçüm Cihazları", ["Cihaz No", "Cihaz", "Ölçtüğü Parametre", "Konum", "Kalibrasyon / Doğrulama",
            "Sıklık (ay)", "Son Kalibrasyon", "Sonraki Kalibrasyon", "Sonuç"], [],
            listeler={"Kalibrasyon / Doğrulama": ["Akredite kalibrasyon", "İç doğrulama"],
                      "Sonuç": ["Uygun", "Uygun Değil"]},
            formuller={"Sonraki Kalibrasyon": '=IF(OR([Son Kalibrasyon]{r}="",[Sıklık (ay)]{r}=""),"",EDATE([Son Kalibrasyon]{r},[Sıklık (ay)]{r}))'},
            durum_sutunu="Sonuç", bos_satir=20)
    _tarih_bicimi(k, "Plan", ["Son Ölçüm Tarihi", "Sonraki Ölçüm"])
    _tarih_bicimi(k, "Ölçüm Cihazları", ["Son Kalibrasyon", "Sonraki Kalibrasyon"])
    return k.kaydet(yol)


def egitim(bilgi, yol):
    k = _kayit(bilgi, "egitim")
    k.bilgi_sayfasi(aciklama="Madde 7.2–7.3: çevre performansını ve uygunluk yükümlülüklerini etkileyen görevler "
                             "için yetkinlik matrisi ve yıllık eğitim planı (önemli boyutla çalışanlar, acil "
                             "müdahale ekibi, uygunluk değerlendiricileri, iç tetkikçiler).",
                    kullanim_notu="Gerçekleşen eğitim katılımı bu plana değil katılım formlarına işlenir; plan "
                                  "satırları gerçekleşmemiş eğitim için 'Tamamlandı' yazılarak doldurulmaz.")
    k.sayfa("Yetkinlik Matrisi", ["Rol / Görev", "Çevre Boyutu / Sorumluluk", "Gerekli Yetkinlik",
            "Gerekli Eğitim", "Tekrar Sıklığı (ay)", "Etkinlik Değerlendirme Yöntemi"],
            [["ÖRNEK — Atık sahası sorumlusu", "Tehlikeli atık geçici depolama", "Atık kodlama, etiketleme, "
              "Mobil Atık Takip Formu", "Atık yönetimi eğitimi", 12, "Saha gözlemi"]],
            bos_satir=25)
    aylar = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]
    k.sayfa("Yıllık Plan", ["Eğitim Konusu", "Hedef Grup (rol)", "Eğitimci", "Süre (saat)"] + aylar +
            ["Durum"], [], listeler={**{a: ["P", "G", ""] for a in aylar},
                                     "Durum": ["Planlandı", "Tamamlandı", "Ertelendi"]}, bos_satir=25)
    return k.kaydet(yol)


def tetkik(bilgi, yol):
    k = _kayit(bilgi, "tetkik")
    k.bilgi_sayfasi(aciklama="Madde 9.2: iç tetkik programı. Prosesin çevresel önemi, değişiklikler ve önceki "
                             "tetkik sonuçları sıklığı belirler. Tetkikçi kendi işini tetkik etmez.",
                    kullanim_notu="Tüm maddeler ve önemli boyutu olan tüm alanlar yılda en az bir kez tetkik edilir.")
    aylar = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]
    maddeler = ["4 Bağlam ve kapsam", "5 Liderlik ve politika", "6.1.2 Çevre boyutları",
                "6.1.3 Uygunluk yükümlülükleri", "6.2 Çevre amaçları", "7 Destek ve iletişim",
                "8.1 Operasyonel kontrol ve yaşam döngüsü", "8.1 Dış kaynak ve tedarikçiler",
                "8.2 Acil durum", "9.1.1 İzleme-ölçme", "9.1.2 Uygunluk değerlendirmesi", "9.3 YGG",
                "10 İyileştirme", "Saha: atık alanları", "Saha: kimyasal depolama"]
    k.sayfa("Program", ["Madde / Süreç / Alan", "Bölüm", "Tetkikçi"] + aylar + ["Rapor No", "Bulgu Sayısı"],
            [[m, "", ""] + [""] * 14 for m in maddeler],
            listeler={a: ["P", "G", ""] for a in aylar}, bos_satir=5)
    return k.kaydet(yol)


URETICI = {"boyut": boyut, "riskfirsat": riskfirsat, "baglam": baglam, "yasal": yasal, "izin": izin,
           "atik": atik, "kaynak": kaynak, "kimyasal": kimyasal, "acil": acil, "tedarikci": tedarikci,
           "iletisim": iletisim, "degisiklik": degisiklik, "dof": dof, "dokuman": dokuman,
           "hedef": kpi_takip.uretec, "izleme": izleme, "egitim": egitim, "tetkik": tetkik}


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
    ap.add_argument("--yontem", default="puanlama", choices=["puanlama", "filtre"])
    ap.add_argument("--surum", default=None, choices=["2015", "2026"],
                    help="hedef standart sürümü; boşsa profildeki iso-14001 surum alanı, o da yoksa 2015")
    ap.add_argument("--onek", default=VARSAYILAN_ONEK)
    ap.add_argument("--kodlar", default="{}", help='JSON: {"boyut": "CEV-FR-01", ...}')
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
            if isinstance(st, dict) and st.get("kod") == "iso-14001" and str(st.get("surum", "")) in STANDARTLAR:
                surum = str(st["surum"])
    surum = surum or "2015"

    try:
        kodlar = json.loads(a.kodlar)
        if not isinstance(kodlar, dict):
            raise ValueError("--kodlar JSON nesnesi olmalı")
    except (json.JSONDecodeError, ValueError) as exc:
        print(f"HATA: Geçersiz --kodlar: {exc}", file=sys.stderr)
        raise SystemExit(1)

    bilgi = dict(kurulus=kurulus, tarih=a.tarih, hazirlayan=a.hazirlayan, onaylayan=a.onaylayan,
                 yontem=a.yontem, onek=a.onek, kodlar=kodlar, standart=STANDARTLAR[surum])
    secim = [x.strip() for x in a.hangi.split(",") if x.strip()] or list(URETICI)
    if sade:
        secim = [x for x in secim if x not in SADE_DISI or hafiza.planli_mi(profil, _kod(bilgi, x))]
    try:
        bilgi.update(hafiza.uretec_ek_bilgi(profil, a.profil))
    except ValueError as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        raise SystemExit(1)
    os.makedirs(a.cikti, exist_ok=True)
    for anahtar in secim:
        if anahtar not in URETICI:
            print(f"  ! bilinmeyen: {anahtar}")
            continue
        guvenli_uret(URETICI[anahtar], bilgi, _dosya(bilgi, anahtar, a.cikti))


if __name__ == "__main__":
    main()
