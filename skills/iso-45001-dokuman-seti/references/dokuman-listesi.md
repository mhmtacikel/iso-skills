# ISO 45001:2018 (+Amd 1:2024) — Üretilecek Doküman Listesi

## İçindekiler

- 00 — Kapsam ve El Kitabı
- 01 — Politikalar
- 02 — Prosedürler
- 03 — Talimatlar (risk değerlendirmesine göre seçilir — hepsi değil)
- 04 — Formlar ve Listeler
  - Kayıtlar (Excel, `kayitlar_45001.py`)
  - Formlar (Word — sahada doldurulur, kısa tut)
- 05 — Planlar
- 07 — Denetim Hazırlık (kodsuz, Yol Gösterici — K2)
- Sayısal beklenti

Doküman mimarisi eski ikili *Tam / Sade* ayrımı yerine **üç ölçek kademesine**
oturur (**Mikro**, **KOBİ**, **Kurumsal**); hesaplama kuralı, bayrak tanımları ve
mikro sadeleştirme ilkeleri için `references/olcek-ve-bayraklar.md` dosyasını esas al.
Kademe `scripts/hafiza.py` içindeki `olcek_hesapla()` işleviyle belirlenir:
- **Mikro:** `< 20` çalışan **ve** `regule == false` **ve** `tehlike_sinifi != "Çok Tehlikeli"` (yalnız az tehlikeli/tehlikeli).
- **KOBİ:** `20–99` çalışan **ve** `regule == false` **ve** `tehlike_sinifi != "Çok Tehlikeli"`.
- **Kurumsal:** `≥ 100` çalışan **VEYA** `regule == true` **VEYA** **`tehlike_sinifi == "Çok Tehlikeli"`**. Çok tehlikeli sınıfta çalışan sayısı ne olursa olsun tam set (Kurumsal) uygulanır; risk değerlendirmesi, iş izni ve acil durum süreçleri asla sadeleştirilmez.

**Bayraklar (`olcek-ve-bayraklar.md` §2):**
- `Z` — **Standart zorunlu:** ISO 45001:2018'in açıkça muhafaza edilmesini veya saklanmasını istediği doküman/kayıt.
- `M` — **Mevzuat zorunlu:** 6331 sayılı İSG Kanunu, 4857 sayılı İş Kanunu, 5510 sayılı Kanun ve alt yönetmelikleri (RD Yön., Eğitim Yön., Acil Durumlar Yön., KKD Yön., İş Ekipmanları Yön. vb.) gereği bulunması gereken doküman/kayıt; kısa dayanak parantezde verilir. Denetçi 45001 Madde 6.1.3 altında bunları da ister.
- `İ` — **İyi uygulama:** Ayrı belge zorunluluğu olmayan destekleyici doküman; mikro kademede ilgili `Z`/`M` dokümanına veya El Kitabına birleştirilir ya da faaliyet/risk yoksa üretilmez.

**Kademe hücreleri:** `✓` ayrı kontrollü doküman olarak üretilir · `B→<KOD>` belirtilen dokümanın alt bölümü/sekmesi olarak birleştirilir · `–` bu kademede üretilmez.

**Kodlama (`references/ideal-sablon.md` §4):** Madde 4–10'daki ortak Annex SL
dokümanları tek standartlı kurulumda bile **`YS-`** ön ekiyle kodlanır; ISO 45001
ve 6331'e özgü politika, İSG prosedürleri, saha talimatları, İSG envanterleri,
formlar ve planlar **`İSGYS-`** ön ekini korur.

Kayıtlar (`LS`/`PN` Excel) `scripts/kayitlar_45001.py` ile üretilir; kod
değişikliklerinde script ve liste birlikte güncel tutulmalıdır.

---

## 00 — Kapsam ve El Kitabı

| Kod | Doküman | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| İSGYS-PL-00 | İSGYS Kapsam Dokümanı | Word | **4.3 Z** | Z | B→YS-EK-01 | ✓ | ✓ |
| YS-EK-01 | İSGYS El Kitabı *(süreç etkileşimi, madde-doküman eşlemesi, ekler: organizasyon şeması, İSG kurulu şeması)* | Word | 4.4, 5.3 | İ | ✓ *(§3.1 çapa)* | ✓ | ✓ |
| YS-LS-01 | İç-Dış Hususlar ve İlgili Taraflar Listesi | Excel | 4.1, 4.2 | İ | B→YS-EK-01 | ✓ | ✓ |

Kapsam dokümanında: tüzel kişilik, adres(ler), faaliyetler, SGK işyeri sicil no ve
**NACE kodu + tehlike sınıfı**, yükleniciler ve onların faaliyetlerinin kapsamla
ilişkisi. Amd 1:2024 gereği "iklim değişikliği ilgili bir husus mudur" sorusunun
cevabı 4.1'de yazılı olmalı — "ilgili değil" de bir cevaptır ama gerekçeli.

---

## 01 — Politikalar

| Kod | Doküman | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| İSGYS-PL-01 | **İSG Politikası** | Word | **5.2 Z** | Z | ✓ | ✓ | ✓ |
| İSGYS-PL-02 | Alkol, Uyuşturucu ve Sigara Politikası | Word | 8.1.2 | İ | – | ✓ *(sektöre göre)* | ✓ *(sektöre göre)* |
| İSGYS-PL-03 | Psikososyal Riskler ve İşyerinde Şiddet/Mobbing Politikası | Word | 6.1.2.1 (ISO 45003) | İ | B→İSGYS-PL-01 | B→İSGYS-PL-01 | ✓ |

Politika 1 sayfaya sığmalı, üst yönetim imzalı ve tarihli; panoya asılacak sürüm
budur. 14001 ile entegre ise ortak politika `YS-PL-01` olur.

---

## 02 — Prosedürler

| Kod | Doküman | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-PR-05 | Doküman ve Kayıtların Kontrolü *(Mikro'da birleşik Yönetim Sistemi Prosedürü çapa dokümanı)* | Word | **7.5 Z** | Z | ✓ | ✓ | ✓ |
| YS-PR-01 | Bağlam, İlgili Taraflar, Risk ve Fırsatların Yönetimi | Word | 4.1, 4.2, 6.1.1, 6.1.2.3 | İ | B→İSGYS-PR-03 | ✓ | ✓ |
| İSGYS-PR-03 | Tehlike Belirleme ve Risk Değerlendirmesi | Word | **6.1.2 Z**, 8.1.2 | Z | ✓ | ✓ | ✓ |
| İSGYS-PR-04 | Yasal ve Diğer Şartlar ve Uygunluk Değerlendirmesi | Word | **6.1.3 Z**, 9.1.2 | Z | ✓ | ✓ | ✓ |
| İSGYS-PR-05 | Çalışanların Danışılması ve Katılımı *(İSG Kurulu ve Çalışan Temsilcisi dahil)* | Word | **5.4** | M (6331 m.18, m.20, m.22) | ✓ | ✓ | ✓ |
| YS-PR-03 | Yetkinlik, Eğitim ve Farkındalık | Word | 7.2, 7.3 | M (İSG Eğitim Yön.) | B→YS-PR-05 | ✓ | ✓ |
| YS-PR-04 | İç ve Dış İletişim | Word | 7.4 | İ | B→YS-PR-05 | B→YS-EK-01 | ✓ |
| İSGYS-PR-08 | Operasyonel Kontrol ve İzinli Çalışma *(iş izni sistemi)* | Word | **8.1 Z** | Z | ✓ | ✓ | ✓ |
| İSGYS-PR-09 | Enerji İzolasyonu — Kilitleme ve Etiketleme | Word | 8.1.2 | İ | B→İSGYS-PR-08 | ✓ *(makine/enerji varsa)* | ✓ *(makine/enerji varsa)* |
| YS-PR-02 | Değişiklik Yönetimi *(ortak Annex SL dokümanı)* | Word | **8.1.3** | İ | B→İSGYS-PR-08 | ✓ | ✓ |
| İSGYS-PR-11 | Satın Alma, Yükleniciler ve Dış Kaynak | Word | **8.1.4** | M (6331 m.23) | ✓ | ✓ | ✓ |
| İSGYS-PR-12 | Acil Durumlara Hazırlık ve Müdahale | Word | **8.2 Z** | Z | ✓ | ✓ | ✓ |
| YS-PR-06 | İzleme, Ölçme ve Performans Değerlendirmesi *(periyodik kontrol, ortam ölçümü, sağlık gözetimi)* | Word | **9.1 Z** | Z | B→YS-PR-05 | ✓ | ✓ |
| YS-PR-07 | İç Tetkik | Word | **9.2 Z** | Z | B→YS-PR-05 | ✓ | ✓ |
| YS-PR-08 | Yönetimin Gözden Geçirmesi | Word | **9.3 Z** | Z | B→YS-PR-05 | ✓ | ✓ |
| İSGYS-PR-16 | Olay (Kaza, Ramak Kala, Meslek Hastalığı) Bildirimi ve İncelemesi | Word | **10.2 Z** | Z | ✓ | ✓ | ✓ |
| YS-PR-09 | Uygunsuzluk ve Düzeltici Faaliyet | Word | **10.2 Z**, 10.3 | Z | B→İSGYS-PR-16 | ✓ | ✓ |
| İSGYS-PR-18 | Kişisel Koruyucu Donanım Yönetimi | Word | 8.1.2 | M (KKD Yön.) | B→İSGYS-PR-08 | B→İSGYS-PR-08 | ✓ |
| İSGYS-PR-19 | Sağlık Gözetimi ve Özel Politika Gerektiren Gruplar | Word | 6.1.2.1, 8.1.2 | M (6331 m.15) | B→YS-PR-05 | B→YS-PR-06 | ✓ |

7.5 bir prosedür istemez, dokümante bilginin kontrolünü ister; ama 9001/14001 ile
ortak çalışan kuruluşlarda tek `YS-PR-05` prosedürü en az sürtünmeli yoldur — ve
**tek** olmalı. Mevcut sette birden çok doküman kontrol prosedürü varsa
birleştirmek diğer sistemlerin sahiplerinin onayını gerektirir; bunu `OKUBENI.md`'de
karar maddesi olarak yaz, tek taraflı birleştirme.

Mikro kademede `YS-PR-05` + `YS-PR-03` + `YS-PR-04` + `YS-PR-06` + `YS-PR-07` +
`YS-PR-08` + `İSGYS-PR-19` → **`YS-PR-05` Birleşik Yönetim Sistemi Prosedürü**;
`İSGYS-PR-08` + `İSGYS-PR-09` + `YS-PR-02` + `İSGYS-PR-18` → **`İSGYS-PR-08`**;
`İSGYS-PR-16` + `YS-PR-09` → **`İSGYS-PR-16`** altında toplanır. Sonuç: 19
prosedür Mikro'da 8'e, KOBİ'de 16'ya iner.

---

## 03 — Talimatlar (risk değerlendirmesine göre seçilir — hepsi değil)

Talimat listesi sabit değildir: risk değerlendirmesinde **Önemli** ve üzeri çıkan
her faaliyetin ya bir talimatı ya da iş izni formunda kontrol listesi olmalı.
Tipik katalog:

| Kod | Talimat | Format | Madde / Risk Koşulu | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| İSGYS-TL-01 | Genel İSG Kuralları *(çalışan, yüklenici, ziyaretçi bölümleriyle)* | Word | 7.3, 8.1 (her zaman) | M (6331 m.16) | ✓ | ✓ | ✓ |
| İSGYS-TL-02 | Yüksekte Çalışma | Word | 8.1.2 (1 m üstü, platform, çatı) | İ | – *(risk varsa B→İSGYS-TL-01)* | ✓ *(risk varsa)* | ✓ *(risk varsa)* |
| İSGYS-TL-03 | Kapalı / Sınırlı Alanlarda Çalışma | Word | 8.1.2 (tank, silo, kuyu, rogar) | İ | – *(risk varsa B→İSGYS-TL-01)* | ✓ *(risk varsa)* | ✓ *(risk varsa)* |
| İSGYS-TL-04 | Sıcak İş (kaynak, kesme, taşlama) | Word | 8.1.2 (bakım atölyesi, yüklenici) | İ | – *(risk varsa B→İSGYS-TL-01)* | ✓ *(risk varsa)* | ✓ *(risk varsa)* |
| İSGYS-TL-05 | Elektrikli Çalışmalar | Word | 8.1.2 (pano, trafo, bakım) | İ | – *(risk varsa B→İSGYS-TL-01)* | ✓ *(risk varsa)* | ✓ *(risk varsa)* |
| İSGYS-TL-06 | Forklift, Transpalet ve İstif Makinesi Kullanımı | Word | 8.1.2 (depo, sevkiyat) | İ | – *(risk varsa B→İSGYS-TL-01)* | ✓ *(risk varsa)* | ✓ *(risk varsa)* |
| İSGYS-TL-07 | Kaldırma Ekipmanları (vinç, caraskal, manlift) | Word | 8.1.2 (kaldırma işi varsa) | İ | – *(risk varsa B→İSGYS-TL-01)* | ✓ *(risk varsa)* | ✓ *(risk varsa)* |
| İSGYS-TL-08 | Tehlikeli Kimyasallarla Çalışma ve Döküntü Müdahalesi | Word | 8.1.2 (kimyasal envanteri doluysa) | M (Kimyasal Mad. Yön.) | – *(kimyasal varsa ✓)* | ✓ *(kimyasal varsa)* | ✓ *(kimyasal varsa)* |
| İSGYS-TL-09 | Elle Taşıma ve Ergonomi | Word | 8.1.2 | M (Elle Taşıma Yön.) | ✓ | ✓ | ✓ |
| İSGYS-TL-10 | KKD Kullanımı *(bölüm-KKD matrisine atıfla)* | Word | 8.1.2 | M (KKD Yön.) | ✓ | ✓ | ✓ |
| İSGYS-TL-11 | Kesici Aletler (bıçak, falçata) | Word | 8.1.2 (paketleme, depo) | İ | – *(risk varsa B→İSGYS-TL-01)* | ✓ *(risk varsa)* | ✓ *(risk varsa)* |
| İSGYS-TL-12 | Basınçlı Kaplar, Kazanlar, Kompresörler | Word | 8.1.2 (ekipman varsa) | İ | – *(risk varsa B→İSGYS-TL-01)* | ✓ *(risk varsa)* | ✓ *(risk varsa)* |
| İSGYS-TL-13 | Araç Sürücüleri ve İşyeri İçi Trafik | Word | 8.1.2 (lojistik) | İ | – *(risk varsa B→İSGYS-TL-01)* | ✓ *(risk varsa)* | ✓ *(risk varsa)* |
| İSGYS-TL-14 | Gece Vardiyasında Kaza ve Acil Durumda Yapılacaklar | Word | 8.2 (vardiyalı çalışma) | M (4857 m.69) | – *(vardiya varsa ✓)* | ✓ *(vardiya varsa)* | ✓ *(vardiya varsa)* |
| İSGYS-TL-15 | Patlayıcı Ortam (toz/gaz) Çalışma Kuralları | Word | 8.1.2 (toz/gaz patlama riski) | M (Patlayıcı Ortam Yön.) | – *(risk varsa ✓)* | ✓ *(risk varsa)* | ✓ *(risk varsa)* |
| İSGYS-TL-201 | **Makine Güvenlik Talimatı — [makine adı]** *(makine başına `İSGYS-TL-201`, `-202`, … numaralandır)* | Word | 8.1.2 (üretim makinesi varsa) | İ | – *(makine varsa B→İSGYS-TL-01)* | ✓ *(makine varsa)* | ✓ *(makine varsa)* |

Makine talimatları için tek bir **şablon** üret (çalıştırma öncesi kontroller,
güvenli çalıştırma, tehlikeli bölgeler, koruyucular, temizlik/bakımda LOTO,
yasaklar, KKD, acil durdurma), makineleri kullanıcıdan liste olarak al ve yalnız
şablonu + 1 örnek doldurulmuş talimat ver; gerisi kullanıcı verisiyle çoğaltılır.

---

## 04 — Formlar ve Listeler

### Kayıtlar (Excel, `kayitlar_45001.py`)

| Kod | Doküman | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|
| İSGYS-LS-01 | Tehlike Belirleme ve Risk Değerlendirme Tablosu | **6.1.2 Z** | Z *(6331 m.10, RD Yön.)* | ✓ | ✓ | ✓ |
| İSGYS-LS-02 | İSGYS Risk ve Fırsat Listesi | 6.1.1, 6.1.2.3 | Z | ✓ | ✓ | ✓ |
| YS-LS-01 | İç-Dış Hususlar ve İlgili Taraflar Listesi *(bkz. 00)* | 4.1, 4.2 | İ | B→YS-EK-01 *(00'da sayıldı)* | ✓ *(00'da sayıldı)* | ✓ *(00'da sayıldı)* |
| İSGYS-LS-04 | Yasal ve Diğer Şartlar Listesi ve Uygunluk Değerlendirmesi | **6.1.3 Z, 9.1.2 Z** | Z | ✓ | ✓ | ✓ |
| İSGYS-LS-05 | KKD Standart Listesi (Bölüm-KKD Matrisi + Zimmet) | 8.1.2 | M (KKD Yön.) | ✓ | ✓ | ✓ |
| İSGYS-LS-06 | Olay, Kaza ve Ramak Kala Kayıt ve İstatistik Tablosu | **10.2 Z** | Z *(6331 m.14, 5510 m.13)* | ✓ | ✓ | ✓ |
| YS-FR-04 | Uygunsuzluk ve Düzeltici Faaliyet Takip Listesi | **10.2 Z** | Z | ✓ | ✓ | ✓ |
| YS-FR-05 | Doküman Ana Listesi (iç + dış kaynaklı) | 7.5 | Z | ✓ | ✓ | ✓ |
| İSGYS-LS-09 | Değişiklik Yönetimi Kayıt Listesi | 8.1.3 | İ | B→İSGYS-LS-02 | ✓ | ✓ |
| İSGYS-LS-10 | Yüklenici ve Tedarikçi İSG Değerlendirme Listesi | 8.1.4 | M (6331 m.23) | ✓ | ✓ | ✓ |
| İSGYS-LS-11 | Çalışan Danışma ve Katılım Kayıt Listesi | 5.4 | İ | B→İSGYS-LS-06 | ✓ | ✓ |
| İSGYS-LS-12 | Acil Durum Ekipleri ve Tatbikat Takip Listesi | **8.2 Z** | M (Acil Durumlar Yön.) | ✓ | ✓ | ✓ |
| İSGYS-LS-13 | Tehlikeli Kimyasallar Envanteri | 8.1.2 | M (Kimyasal Mad. Yön.) | – *(kimyasal varsa ✓)* | ✓ *(kimyasal varsa)* | ✓ *(kimyasal varsa)* |
| İSGYS-LS-14 | Periyodik Kontrole Tabi İş Ekipmanları Envanteri | 9.1.1 | M (İş Ekipmanları Yön.) | B→İSGYS-PN-04 | ✓ | ✓ |

### Formlar (Word — sahada doldurulur, kısa tut)

| Kod | Form | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| İSGYS-FR-01 | Olay / Kaza Bildirim Formu | Word | 10.2 | M (6331 m.14, 5510 m.13) | ✓ | ✓ | ✓ |
| İSGYS-FR-02 | Kaza ve Ramak Kala İnceleme (Kök Neden) Raporu | Word | 10.2 | Z | B→İSGYS-FR-01 | ✓ | ✓ |
| İSGYS-FR-03 | Tehlikeli Durum / Ramak Kala / Öneri Bildirim Formu | Word | 5.4, 6.1.2 | İ | B→İSGYS-FR-01 | ✓ | ✓ |
| İSGYS-FR-04 | İş İzni Formu *(genel + ekler: sıcak iş, yüksekte, kapalı alan, elektrik)* | Word | 8.1.2 | İ | – *(riskli iş varsa B→İSGYS-PR-08)* | ✓ | ✓ |
| İSGYS-FR-05 | Eğitim Katılım Formu *(konu başlığı, ders saati, yöntem: yüz yüze/uzaktan)* | Word | 7.2 | M (İSG Eğitim Yön.) | ✓ | ✓ | ✓ |
| İSGYS-FR-06 | Eğitim Etkinlik Değerlendirme Formu | Word | 7.2 c | İ | B→İSGYS-FR-05 | ✓ | ✓ |
| İSGYS-FR-07 | Saha İSG Denetim Kontrol Listesi | Word | 9.1 | İ | B→YS-FR-02 | ✓ | ✓ |
| İSGYS-FR-08 | Acil Durum Tatbikat Raporu | Word | 8.2 | M (Acil Durumlar Yön.) | ✓ | ✓ | ✓ |
| İSGYS-FR-09 | Değişiklik Talep ve Risk Değerlendirme Formu | Word | 8.1.3 | İ | B→İSGYS-PR-08 | ✓ | ✓ |
| İSGYS-FR-10 | Yüklenici İSG Taahhüt ve Giriş Bilgilendirme Formu | Word | 8.1.4 | M (6331 m.23) | ✓ | ✓ | ✓ |
| İSGYS-FR-11 | Ziyaretçi İSG Bilgilendirme ve Taahhüt Formu | Word | 8.1.4, 7.4 | İ | B→İSGYS-TL-01 | B→İSGYS-TL-01 | ✓ |
| İSGYS-FR-12 | İSG Kurulu Toplantı Tutanağı | Word | 5.4 | M (6331 m.22 — ≥50 çalışan) | – *(kurul varsa ✓)* | ✓ *(≥50 çalışan)* | ✓ |
| YS-FR-03 | Yönetimin Gözden Geçirme Toplantı Tutanağı | Word | **9.3 Z** | Z | ✓ | ✓ | ✓ |
| YS-FR-02 | İç Tetkik Soru Listesi ve Bulgu Formu | Excel | **9.2 Z** | Z | ✓ | ✓ | ✓ |
| İSGYS-FR-15 | Çalışmaktan Kaçınma Talep Formu (6331 m.13) | Word | 5.4 | M (6331 m.13) | ✓ | ✓ | ✓ |
| İSGYS-FR-16 | İSG Kuralları Tebliğ Tutanağı / İhlal Tutanağı | Word | 7.3, 7.4 | İ | B→İSGYS-TL-01 | B→İSGYS-TL-01 | ✓ |
| İSGYS-FR-17 | Destek Elemanı / Çalışan Temsilcisi Görevlendirme Yazısı | Word | 5.3, 8.2 | M (6331 m.20, Acil Dur. Yön.) | ✓ | ✓ | ✓ |

---

## 05 — Planlar

| Kod | Plan | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal | Not |
|---|---|---|---|---|---|---|---|---|
| İSGYS-PN-01 | **Acil Durum Planı** | Word | **8.2 Z** | M (Acil Durumlar Yön.) | ✓ | ✓ | ✓ | Acil Durumlar Yönetmeliği formatı; tahliye krokisi kullanıcıdan |
| İSGYS-PN-02 | Yıllık İSG Çalışma Planı | Word / Excel | 6.2 | M (İSG Hizmetleri Yön.) | ✓ | ✓ | ✓ | İSG Hizmetleri Yönetmeliği; İGU + İH hazırlar, kurul onaylar |
| YS-FR-01 | Yıllık Eğitim Planı ve Eğitim Matrisi | Excel | **7.2 Z** | Z *(M: İSG Eğitim Yön.)* | ✓ | ✓ | ✓ | 2 Nisan 2026 değişikliği dahil |
| İSGYS-PN-04 | İzleme, Ölçme ve Periyodik Kontrol Planı | Excel | **9.1.1 Z** | Z | ✓ | ✓ | ✓ | İş Ekipmanları Yön. Ek-III uyumlu |
| İSGYS-PN-05 | İSG Hedefleri ve Programı | Excel | **6.2 Z** | Z | B→İSGYS-PN-02 | ✓ | ✓ | |
| İSGYS-PN-06 | İç Tetkik Programı | Excel | **9.2 Z** | Z | ✓ | ✓ | ✓ | |

---

## 07 — Denetim Hazırlık (kodsuz, Yol Gösterici — K2)

| Dosya | İçerik |
|---|---|
| Mevcut Doküman Envanteri ve Boşluk Raporu.xlsx | `envanter.py` çıktısı + madde bazlı boşluk |
| Mevcut Dokümanlar için Revizyon Rehberi.docx | Her mevcut doküman: korunacak / revize / birleştirilecek / iptal + gerekçe |
| Kod Geçiş Tablosu.xlsx | Eski kod → yeni kod (mevcut set yeniden kodlanıyorsa) |
| Madde-Kanıt Matrisi.xlsx | Madde → gereklilik → doküman → kanıt → sorumlu → durum |
| Öz Değerlendirme.xlsx | Belgelendirme öncesi kontrol listesi |

Bu klasördeki dosyalar K2 kuralı gereği **kodsuz yol göstericidir** ve Doküman
Ana Listesi'ne (`YS-FR-05`) girmez.

---

## Sayısal beklenti

Aşağıdaki sayılar yukarıdaki 77 tekil kodlu katalog satırındaki (61 çekirdek + 16
risk odaklı talimat) `✓` işaretlerinin tam toplamıdır (`07 — Denetim Hazırlık`
kodsuz yol göstericileri ve makine sayısına göre çoğaltılan ek makine talimatları
(`İSGYS-TL-202`, `-203`, …; ilk makine talimatı `İSGYS-TL-201` katalog satırı olarak sayıya dahildir) hariç; `YS-LS-01` yalnız bir kez sayılmıştır):

| Ölçek | Word | Excel | Toplam | Not |
|---|---|---|---|---|
| Mikro (`< 20`, az/tehlikeli, regüle değil) | 22 | 13 | 35 | Yalnız `Z` + geçerli `M` + `YS-EK-01` çapa (3 taban talimat dahil); RD'ye göre `M` talimat/kimyasal eklenir |
| KOBİ (`20–99`, az/tehlikeli, regüle değil) | 52 | 19 | 71 | 16 katalog talimatı dahil; kapsam dışı talimatlar ve `<50` çalışanda `İSGYS-FR-12` düşer (tipik ~60–65) |
| Kurumsal (`≥ 100` veya regüle veya **Çok Tehlikeli**) | 58 | 19 | 77 | 16 katalog talimatı dahil; ikinci ve sonraki her üretim makinesi için ek `İSGYS-TL-2NN` (202, 203, …) |
