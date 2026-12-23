# ISO 9001 (2026 / 2015 + Amd 1:2024) — Üretilecek Doküman Listesi

## İçindekiler

- 00 — Kapsam ve El Kitabı
- 01 — Politikalar
- 02 — Prosedürler
- 03 — Talimatlar (ürün ve hizmet türüne göre seçilir — hepsi değil)
- 04 — Kayıtlar ve Formlar
  - Kayıtlar (Excel, `kayitlar_9001.py`)
  - Formlar (Word — sahada doldurulur, kısa tut)
- 05 — Planlar
- 07 — Denetim Hazırlık (kodsuz, Yol Gösterici — K2)
- Koşul anahtarı
- Sayısal beklenti

Doküman mimarisi üç ölçek kademesine oturur (**Mikro**, **KOBİ**, **Kurumsal**);
hesaplama kuralı, bayrak tanımları ve mikro sadeleştirme ilkeleri için
`references/olcek-ve-bayraklar.md` dosyasını esas al. Kademe `scripts/hafiza.py`
içindeki `olcek_hesapla()` işleviyle belirlenir. ISO 9001'e özgü bir ölçek alt sınırı
yoktur; düzenlenmiş sektörde (`regule == true`) kademe `kurumsal` olur.

**Bayraklar (`olcek-ve-bayraklar.md` §2):**
- `Z` — **Standart zorunlu:** ISO 9001'in dokümante bilgi olarak bulunmasını
  ("shall be available as documented information") veya kanıt olarak saklanmasını
  ("documented information shall be available as evidence of") istediği doküman/kayıt.
  2015 metnindeki karşılığı "muhafaza edilir" (*maintain*) / "saklanır" (*retain*).
- `M` — **Mevzuat zorunlu:** Ürün güvenliği, tüketici, ölçü aletleri, ticari defter
  saklama gibi mevzuatın gerektirdiği doküman/kayıt (`references/mevzuat-kesisimi.md`).
- `İ` — **İyi uygulama:** Ayrı belge zorunluluğu olmayan destekleyici doküman; mikro
  kademede ilgili `Z` dokümanına birleştirilir veya faaliyet yoksa üretilmez.

**Kademe hücreleri:** `✓` ayrı kontrollü doküman olarak üretilir · `B→<KOD>` belirtilen
dokümanın alt bölümü/sekmesi olarak birleştirilir · `–` bu kademede üretilmez.
`✓ *(…)*` koşullu üretimdir (aşağıdaki Koşul anahtarı); koşul yoksa üretilmez ve
sayıdan düşülür.

**Kodlama (`references/ideal-sablon.md` §4):** Madde 4–10'daki ortak Annex SL
(Uyumlaştırılmış Yapı) dokümanları tek standartlı kurulumda bile **`YS-`** ön ekiyle
kodlanır; ISO 9001'e özgü politika, prosedür, talimat, liste, form ve planlar
**`KYS-`** ön ekini alır. Excel kayıtları `scripts/kayitlar_9001.py` ile üretilir;
kod değişikliklerinde betik ve bu liste birlikte güncel tutulur.

**Madde sütunu:** 2026 numarasıdır. 2015'ten farklı olanlar: 6.1.2 risk / 6.1.3 fırsat
(2015'te ikisi 6.1.2), 10.1 sürekli iyileştirme (2015'te 10.3). Tam eşleme
`references/gecis-2015-2026.md` §3'te.

---

## 00 — Kapsam ve El Kitabı

| Kod | Doküman | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| KYS-PL-00 | KYS Kapsam Dokümanı *(ürün ve hizmet türleri, sahalar, uygulanamaz şartlar ve gerekçesi)* | Word | **4.3 Z** | Z | B→YS-EK-01 | ✓ | ✓ |
| YS-EK-01 | KYS El Kitabı *(süreç haritası ve etkileşim, madde-doküman eşlemesi, rol tablosu, organizasyon şeması)* | Word | 4.4, 5.3 | İ | ✓ *(§3.1 çapa)* | ✓ | ✓ |
| YS-LS-01 | İç-Dış Hususlar ve İlgili Taraflar Listesi (`baglam`) *(iklim kararı sayfası dahil)* | Excel | 4.1, 4.2 | İ | B→YS-EK-01 | ✓ | ✓ |

Kapsam dokümanında: tüzel kişilik, adres(ler) ve saha bazlı faaliyetler, **kapsanan
ürün ve hizmet türleri** (4.3), dış kaynaklı süreçler, uygulanamaz ilan edilen her
şart ve gerekçesi (tipik: 8.3 tasarım yoksa; 7.1.5.2 izlenebilir ölçüm şartı yoksa;
8.5.3 müşteri mülkü yoksa). Uygulanamaz ilan edilen şart ürün ve hizmet uygunluğunu,
müşteri memnuniyetini artırma yeteneğini veya yasal yükümlülüğü etkileyemez (4.3,
Ek A.3). İklim değişikliğinin ilgili husus olup olmadığı 4.1'de gerekçeli yazılır.

---

## 01 — Politikalar

| Kod | Doküman | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| KYS-PL-01 | **Kalite Politikası** | Word | **5.2 Z** | Z | ✓ | ✓ | ✓ |
| KYS-PL-02 | Kalite Kültürü ve Etik Davranış İlkeleri | Word | 5.1.1 i, 7.3 e, 7.1.4 | İ | B→KYS-PL-01 | B→KYS-PL-01 | ✓ |

Politika 1 sayfaya sığar (`tek_sayfa`), üst yönetim onaylı ve tarihlidir; ilgili
taraflara uygun olduğu ölçüde erişilebilir olur. 2026 hedefleniyorsa kalite kültürü
ve etik davranış beklentisi politikada veya ayrı ilkeler dokümanında açık yazılır
(Ek A.5.2). 14001/45001 ile entegre ise ortak politika `YS-PL-01` olur; kalite
taahhütleri ayrı paragrafta korunur.

---

## 02 — Prosedürler

| Kod | Doküman | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-PR-05 | Dokümante Bilginin Kontrolü *(Mikro'da Birleşik Yönetim Sistemi Prosedürü çapa dokümanı)* | Word | **7.5 Z** | Z *(7.5.3 kontrol)* | ✓ | ✓ | ✓ |
| YS-PR-01 | Bağlam, İlgili Taraflar, Risk ve Fırsatların Yönetimi | Word | 4.1, 4.2, 6.1.1–6.1.3 | İ | B→YS-PR-05 | ✓ | ✓ |
| YS-PR-02 | Değişikliklerin Planlanması ve Yönetimi | Word | **6.3**, 8.1, 8.5.6 | İ | B→YS-PR-05 | ✓ | ✓ |
| YS-PR-03 | Yetkinlik, Eğitim ve Farkındalık | Word | 7.2, 7.3 | Z *(7.2 kanıt)* | B→YS-PR-05 | ✓ | ✓ |
| YS-PR-04 | İç ve Dış İletişim | Word | 7.4 | İ | B→YS-PR-05 | ✓ | ✓ |
| KYS-PR-03 | Müşteri İletişimi, Ürün ve Hizmet Şartları ve Sözleşme Gözden Geçirme | Word | **8.2 Z** | Z *(8.2.3.2 kanıt)* | ✓ | ✓ | ✓ |
| KYS-PR-04 | Tasarım ve Geliştirme | Word | **8.3 Z** | Z | ✓ *(tasarım varsa)* | ✓ *(tasarım varsa)* | ✓ *(tasarım varsa)* |
| KYS-PR-05 | Dış Kaynaklı Süreç, Ürün ve Hizmetlerin Kontrolü *(satın alma ve tedarikçi yönetimi)* | Word | **8.4 Z** | Z *(8.4.1 kanıt)* | ✓ | ✓ | ✓ |
| KYS-PR-06 | Operasyonel Planlama, Üretim ve Hizmet Sunumunun Kontrolü *(tanımlama-izlenebilirlik, mülkiyet, muhafaza, teslim sonrası, değişiklik kontrolü)* | Word | **8.1, 8.5 Z** | Z | ✓ | ✓ | ✓ |
| KYS-PR-07 | Ürün ve Hizmetlerin Serbest Bırakılması ve Uygun Olmayan Çıktıların Kontrolü | Word | **8.6 Z, 8.7 Z** | Z | B→KYS-PR-06 | ✓ | ✓ |
| KYS-PR-08 | İzleme ve Ölçme Kaynakları ve Kalibrasyon | Word | **7.1.5 Z** | Z | B→KYS-PR-06 | ✓ *(ölçüm cihazı varsa)* | ✓ *(ölçüm cihazı varsa)* |
| KYS-PR-09 | Kurumsal Bilgi Yönetimi | Word | 7.1.6 | İ | B→YS-PR-05 | B→YS-PR-03 | ✓ |
| KYS-PR-10 | Altyapı, Bakım ve Proses Ortamı | Word | 7.1.3, 7.1.4 | İ | B→KYS-PR-06 | ✓ | ✓ |
| KYS-PR-11 | Müşteri Memnuniyeti ve Geri Bildirim Yönetimi *(şikâyet dahil)* | Word | 9.1.2, 8.2.1 c | İ | B→KYS-PR-03 | ✓ | ✓ |
| YS-PR-06 | İzleme, Ölçme, Analiz ve Değerlendirme | Word | **9.1.1 Z**, 9.1.3 | Z | B→YS-PR-05 | ✓ | ✓ |
| YS-PR-07 | İç Tetkik | Word | **9.2 Z** | Z | B→YS-PR-05 | ✓ | ✓ |
| YS-PR-08 | Yönetimin Gözden Geçirmesi | Word | **9.3 Z** | Z | B→YS-PR-05 | ✓ | ✓ |
| YS-PR-09 | Uygunsuzluk, Düzeltici Faaliyet ve Sürekli İyileştirme | Word | **10.2 Z**, 10.1 | Z | B→YS-PR-05 | ✓ | ✓ |

ISO 9001 ayrı prosedür istemez; süreçlerin planlandığı gibi yürütüldüğüne güven
verecek ölçüde dokümante bilgi ister (4.4.2). 14001/45001 ile ortak çalışan
kuruluşlarda tek `YS-PR-05` en az sürtünmeli yoldur ve **tek** olmalı.

Mikro kademede `YS-PR-01/02/03/04/06/07/08/09` ve `KYS-PR-09` → **`YS-PR-05` Birleşik
Yönetim Sistemi Prosedürü**; `KYS-PR-07` + `KYS-PR-08` + `KYS-PR-10` → **`KYS-PR-06`**;
`KYS-PR-11` → **`KYS-PR-03`** altında toplanır. Sonuç: 18 prosedür Mikro'da 4'e
(tasarım varsa 5), KOBİ'de 15'e (tasarım ve ölçüm cihazı varsa 17) iner.

**Uygulanamaz ilan edilen şart:** tasarım faaliyeti yoksa `KYS-PR-04`, `KYS-LS-05`,
`KYS-FR-01` üretilmez ve gerekçe `KYS-PL-00`'da yazılır; müşteri ürünü kendisi tasarlıyor
olsa bile kuruluş ürün veya hizmet özelliklerini belirliyorsa (ör. hizmet tasarımı,
yazılım geliştirme, fikstür tasarımı) 8.3 uygulanır.

---

## 03 — Talimatlar (ürün ve hizmet türüne göre seçilir — hepsi değil)

Talimat listesi sabit değildir: kontrol planındaki (`KYS-PN-02`) kritik her kontrol
noktasının ya bir talimatı ya da ilgili prosedürde kabul kriteri olmalı (8.5.1 a).

| Kod | Talimat | Format | Madde / Koşul | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| KYS-TL-01 | Giriş Kontrol Talimatı | Word | 8.4.2 d | İ | ✓ *(fiziksel ürün varsa)* | ✓ *(fiziksel ürün varsa)* | ✓ *(fiziksel ürün varsa)* |
| KYS-TL-02 | Proses Kontrol ve Ara Muayene Talimatı | Word | 8.5.1 c | İ | B→KYS-TL-03 | ✓ *(fiziksel ürün varsa)* | ✓ *(fiziksel ürün varsa)* |
| KYS-TL-03 | Final Kontrol ve Sevkiyat Onayı Talimatı | Word | 8.6 | İ | ✓ *(fiziksel ürün varsa)* | ✓ *(fiziksel ürün varsa)* | ✓ *(fiziksel ürün varsa)* |
| KYS-TL-04 | Tanımlama, Etiketleme ve İzlenebilirlik Talimatı | Word | 8.5.2 | İ | B→KYS-TL-03 | ✓ *(fiziksel ürün varsa)* | ✓ *(fiziksel ürün varsa)* |
| KYS-TL-05 | Depolama, Ambalajlama ve Muhafaza Talimatı | Word | 8.5.4 | İ | B→KYS-TL-03 | ✓ *(fiziksel ürün varsa)* | ✓ *(fiziksel ürün varsa)* |
| KYS-TL-06 | Uygun Olmayan Ürünün Ayrılması ve Karantina Talimatı | Word | 8.7 | İ | B→KYS-TL-03 | ✓ *(fiziksel ürün varsa)* | ✓ *(fiziksel ürün varsa)* |
| KYS-TL-07 | Hizmet Sunumu ve Hizmet Kontrol Talimatı | Word | 8.5.1, 8.6 | İ | ✓ *(hizmet sunumu varsa)* | ✓ *(hizmet sunumu varsa)* | ✓ *(hizmet sunumu varsa)* |
| KYS-TL-08 | Özel Proses Çalışma ve Validasyon Talimatı | Word | 8.5.1 f | İ | ✓ *(özel proses varsa)* | ✓ *(özel proses varsa)* | ✓ *(özel proses varsa)* |
| KYS-TL-09 | Ölçüm Cihazı Kullanım ve İç Doğrulama Talimatı | Word | 7.1.5 | İ | B→KYS-PR-06 | ✓ *(ölçüm cihazı varsa)* | ✓ *(ölçüm cihazı varsa)* |

Yalnız hizmet sunan kuruluşta `KYS-TL-01..06` üretilmez; `KYS-TL-07` hizmet adımlarını,
hizmet kalite ölçütlerini ve hizmetin serbest bırakılmasını (kabul tutanağı) taşır.

---

## 04 — Kayıtlar ve Formlar

### Kayıtlar (Excel, `kayitlar_9001.py`)

| Kod | Doküman (anahtar) | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| KYS-LS-01 | Süreç Envanteri ve Etkileşim Matrisi (`surec`) | Excel | 4.4 | İ | ✓ | ✓ | ✓ |
| KYS-LS-02 | KYS Risk ve Fırsat Değerlendirme Listesi (`riskfirsat`) *(Riskler ve Fırsatlar ayrı sayfa)* | Excel | 6.1.2, 6.1.3 | İ | ✓ | ✓ | ✓ |
| KYS-LS-03 | Ürün ve Hizmetle İlgili Yasal ve Düzenleyici Şartlar Listesi (`yasal`) | Excel | 5.1.2 a, 8.2.2, 8.3.3 c | İ / M | ✓ | ✓ | ✓ |
| KYS-LS-04 | Müşteri Şartları ve Sözleşme Gözden Geçirme Kaydı (`musteri`) | Excel | **8.2.3.2 Z**, 8.2.4 | Z | ✓ | ✓ | ✓ |
| KYS-LS-05 | Tasarım ve Geliştirme Proje Takip Kaydı (`tasarim`) | Excel | **8.3.2 j, 8.3.3–8.3.6 Z** | Z | ✓ *(tasarım varsa)* | ✓ *(tasarım varsa)* | ✓ *(tasarım varsa)* |
| KYS-LS-06 | Onaylı Dış Tedarikçi Listesi ve Performans Değerlendirmesi (`tedarikci`) | Excel | **8.4.1 Z** | Z | ✓ | ✓ | ✓ |
| KYS-LS-07 | İzleme ve Ölçme Kaynakları ve Kalibrasyon Takip Listesi (`kalibrasyon`) | Excel | **7.1.5 Z** | Z | ✓ *(ölçüm cihazı varsa)* | ✓ *(ölçüm cihazı varsa)* | ✓ *(ölçüm cihazı varsa)* |
| KYS-LS-08 | Altyapı, Bakım ve Proses Ortamı Kaydı (`altyapi`) | Excel | 7.1.3, 7.1.4 | İ | B→KYS-LS-01 | ✓ | ✓ |
| KYS-LS-09 | Kurumsal Bilgi Envanteri (`bilgi`) | Excel | 7.1.6 | İ | B→YS-FR-01 | ✓ | ✓ |
| KYS-LS-10 | Müşteri ve Dış Tedarikçi Mülkiyeti Listesi (`mulkiyet`) | Excel | **8.5.3 Z** | Z | ✓ *(mülkiyet varsa)* | ✓ *(mülkiyet varsa)* | ✓ *(mülkiyet varsa)* |
| KYS-LS-11 | Müşteri Memnuniyeti ve Geri Bildirim Kayıt Listesi (`memnuniyet`) | Excel | 9.1.2, 8.2.1 c, **9.1.1 Z** | Z *(izleme sonucu)* | ✓ | ✓ | ✓ |
| KYS-LS-12 | Uygun Olmayan Çıktı Kayıt Listesi (`uygunsuz`) | Excel | **8.7.2 Z** | Z | ✓ | ✓ | ✓ |
| KYS-LS-13 | Ürün ve Hizmet Serbest Bırakma Kaydı (`serbest`) | Excel | **8.6 Z** | Z | ✓ | ✓ | ✓ |
| KYS-LS-14 | Değişiklik Kayıt Listesi (`degisiklik`) | Excel | 6.3, **8.5.6 Z**, 8.3.6 | Z *(8.5.6)* | ✓ | ✓ | ✓ |
| YS-FR-04 | Uygunsuzluk ve Düzeltici Faaliyet Takip Listesi (`dof`) | Excel | **10.2.2 Z** | Z | ✓ | ✓ | ✓ |
| YS-FR-05 | Doküman Ana Listesi (`dokuman`) | Excel | 7.5 | Z | ✓ | ✓ | ✓ |

`YS-LS-01` (`baglam`) 00 bölümünde sayılmıştır; Mikro'da El Kitabı ekidir ve üretilmez.
`kayitlar_9001.py --profil` `mikro` kademede `altyapi, bilgi` anahtarlarını `--hangi`
içinde verilse bile düşürür; içerikleri belirtilen ev sahibi dosyaya sekme olarak eklenir.

### Formlar (Word — sahada doldurulur, kısa tut)

| Kod | Form | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| KYS-FR-01 | Tasarım Gözden Geçirme, Doğrulama ve Geçerli Kılma Tutanağı | Word | **8.3.4 f Z** | Z | ✓ *(tasarım varsa)* | ✓ *(tasarım varsa)* | ✓ *(tasarım varsa)* |
| KYS-FR-02 | Giriş ve Final Muayene Raporu | Word | 8.4.2 d, **8.6 Z** | Z | ✓ *(fiziksel ürün varsa)* | ✓ *(fiziksel ürün varsa)* | ✓ *(fiziksel ürün varsa)* |
| KYS-FR-03 | Uygun Olmayan Çıktı ve Özel Kabul Formu | Word | **8.7.2 Z** | Z | ✓ | ✓ | ✓ |
| KYS-FR-04 | Müşteri Şikâyeti ve Geri Bildirim Formu | Word | 8.2.1 c, 9.1.2 | İ | B→KYS-LS-11 | ✓ | ✓ |
| KYS-FR-05 | Müşteri Memnuniyeti Anketi | Word | 9.1.2 | İ | B→KYS-LS-11 | ✓ | ✓ |
| KYS-FR-06 | Eğitim Katılım ve Etkinlik Değerlendirme Formu | Word | **7.2 Z** | Z | ✓ | ✓ | ✓ |
| KYS-FR-07 | Tedarikçi Değerlendirme ve Denetim Formu | Word | 8.4.1, 8.4.2 | İ | B→KYS-LS-06 | ✓ | ✓ |
| KYS-FR-08 | Değişiklik Talep ve Onay Formu | Word | 6.3, 8.5.6 | İ | B→KYS-LS-14 | ✓ | ✓ |
| KYS-FR-09 | Özel Proses Validasyon Raporu | Word | 8.5.1 f | İ | ✓ *(özel proses varsa)* | ✓ *(özel proses varsa)* | ✓ *(özel proses varsa)* |
| YS-FR-03 | Yönetimin Gözden Geçirme Toplantı Tutanağı | Word | **9.3.3 Z** | Z | ✓ | ✓ | ✓ |
| YS-FR-02 | İç Tetkik Soru Listesi ve Bulgu Formu | Excel | **9.2.2 Z** | Z | ✓ | ✓ | ✓ |

---

## 05 — Planlar

| Kod | Plan | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal | Not |
|---|---|---|---|---|---|---|---|---|
| KYS-PN-01 | Kalite Hedefleri ve Eylem Planı (`hedef`) | Excel | **6.2 Z** | Z | ✓ | ✓ | ✓ | |
| KYS-PN-02 | Kontrol Planı ve Özel Proses Validasyon Takibi (`kontrol`) | Excel | 8.1, 8.5.1 c, f, g | İ | ✓ | ✓ | ✓ | Hizmette kontrol noktası hizmet adımıdır |
| KYS-PN-03 | Performans İzleme, Ölçme ve Analiz Planı (`izleme`) | Excel | **9.1.1 Z**, 9.1.3 | Z | ✓ | ✓ | ✓ | |
| YS-FR-01 | Yıllık Eğitim Planı ve Yetkinlik Matrisi (`egitim`) | Excel | **7.2 Z**, 7.3 | Z | ✓ | ✓ | ✓ | |
| KYS-PN-05 | İç Tetkik Programı (`tetkik`) | Excel | **9.2.2 Z** | Z | ✓ | ✓ | ✓ | |
| KYS-PN-06 | Kalite Planı *(proje, sözleşme veya ürün bazlı)* | Word | 8.1, 8.5.1 | İ | ✓ *(proje bazlı iş varsa)* | ✓ *(proje bazlı iş varsa)* | ✓ *(proje bazlı iş varsa)* | ISO 10005 rehberliği; müşteri istiyorsa zorunlu olur |
| KYS-PN-07 | Kesinti Durumunda Süreklilik ve Müşteri Bilgilendirme Planı | Word | 6.1.2 Not 1, 8.2.1 e | İ | B→YS-PR-05 | B→YS-PR-01 | ✓ | 22301 kapsamdaysa İSYS planlarına çapraz referans |

`KYS-PN-04` kodu kullanılmaz (`egitim` anahtarı ortak `YS-FR-01` koduyla üretilir).

---

## 07 — Denetim Hazırlık (kodsuz, Yol Gösterici — K2)

| Dosya | İçerik |
|---|---|
| Madde-Kanıt Matrisi.xlsx | Madde → gereklilik → doküman → kanıt → sorumlu → durum (hedef sürüm numaralarıyla) |
| Öz Değerlendirme.xlsx | Belgelendirme öncesi kontrol listesi (`references/denetim-oz-kontrol.md` Bölüm G dahil) |
| ISO 9001 2026 Geçiş Boşluk Analizi.xlsx | Yalnız 2015 sertifikalı kuruluş 2026'ya geçiyorsa (`references/gecis-2015-2026.md` §4) |
| Mevcut Dokümanlar için Revizyon Rehberi.docx | Mevcut set varsa: korunacak / revize / birleştirilecek / iptal + gerekçe |
| Kod Geçiş Tablosu.xlsx | Mevcut set yeniden kodlanıyorsa eski kod → yeni kod |

Bu klasördeki dosyalar K2 kuralı gereği **kodsuz yol göstericidir** ve Doküman Ana
Listesi'ne (`YS-FR-05`) girmez.

---

## Koşul anahtarı

| Koşul | Ne zaman gerçekleşir | Etkilenen satırlar |
|---|---|---|
| *tasarım varsa* | Kuruluş ürün veya hizmet özelliklerini kendisi belirliyor (8.3 uygulanabilir) | KYS-PR-04, KYS-LS-05, KYS-FR-01 |
| *ölçüm cihazı varsa* | Ürün/hizmet uygunluğu cihaz, mastar, test yazılımı ile doğrulanıyor (7.1.5) | KYS-LS-07; KOBİ/Kurumsal'da ayrıca KYS-PR-08, KYS-TL-09 |
| *mülkiyet varsa* | Müşteri veya dış tedarikçiye ait malzeme, kalıp, tesis, fikri mülkiyet ya da kişisel veri kullanılıyor (8.5.3) | KYS-LS-10 |
| *fiziksel ürün varsa* | Kuruluş fiziksel ürün üretiyor, montajlıyor veya satıyor | KYS-TL-01, KYS-TL-03, KYS-FR-02; KOBİ/Kurumsal'da ayrıca KYS-TL-02, KYS-TL-04..06 |
| *hizmet sunumu varsa* | Müşteriye hizmet sunuluyor | KYS-TL-07 |
| *özel proses varsa* | Çıktısı sonradan izleme veya ölçmeyle doğrulanamayan süreç var (8.5.1 f: kaynak, ısıl işlem, sterilizasyon, kaplama, yazılım dağıtımı vb.) | KYS-TL-08, KYS-FR-09 |
| *proje bazlı iş varsa* | Sözleşme veya proje başına özgül kalite planı gerekiyor (müşteri şartı, inşaat, mühendislik) | KYS-PN-06 |

Her kuruluş en az "fiziksel ürün" veya "hizmet sunumu" koşullarından birini sağlar.

---

## Sayısal beklenti

Sayılar yukarıdaki 66 tekil kodlu katalog satırındaki `✓` işaretlerinin tam
toplamıdır; `07 — Denetim Hazırlık` kodsuz yol göstericileri hariçtir ve
`YS-LS-01` bir kez sayılmıştır. **Taban** koşulsuz satırları, **en çok** koşullu
satırların hepsinin gerçekleştiği durumu verir. Koşulu gerçekleşmeyen her satır
plandan düşülür ve **planda kesin sayı** verilir (tahmini aralık verilmez).

| Ölçek | Taban (Word + Excel) | En çok (Word + Excel) | Koşullu satırlar (Word / Excel) |
|---|---|---|---|
| Mikro (`< 20`, regüle değil) | 9 + 17 = 26 | 18 + 20 = 38 | Word: tasarım 2, fiziksel ürün 3, hizmet 1, özel proses 2, proje 1 · Excel: tasarım 1, ölçüm 1, mülkiyet 1 |
| KOBİ (`20–99`) | 25 + 20 = 45 | 40 + 23 = 63 | Word: tasarım 2, ölçüm 2, fiziksel ürün 7, hizmet 1, özel proses 2, proje 1 · Excel: tasarım 1, ölçüm 1, mülkiyet 1 |
| Kurumsal (`≥ 100` veya regüle) | 28 + 20 = 48 | 43 + 23 = 66 | KOBİ ile aynı; ek olarak `KYS-PL-02`, `KYS-PR-09`, `KYS-PN-07` ayrı dokümandır |

Örnek: 40 kişilik, tasarımı olmayan, ölçüm cihazı ve müşteri kalıbı kullanan, özel
prosesi fasona veren fiziksel ürün üreticisi (KOBİ): Word 25 + ölçüm 2 + fiziksel ürün 7
= 34; Excel 20 + ölçüm 1 + mülkiyet 1 = 22; toplam 56 kodlu doküman (özel proses fasonda
olsa da validasyon sorumluluğu kuruluştadır: o durumda +2 Word, 58).

Sayımı elle yapma; planı kesinleştirirken bu tablodaki satırları seçili kademe
sütununa göre tek tek işaretle ve `00_HAFIZA/proje_profili.json` `dokumanlar`
listesini birebir bu seçimden kur.
