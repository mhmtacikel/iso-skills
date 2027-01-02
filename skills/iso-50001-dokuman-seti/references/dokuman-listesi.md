# ISO 50001:2018 (+ Amd 1:2024): Üretilecek Doküman Listesi

## İçindekiler

- Kademe, bayrak ve kod kuralları
- 00 Kapsam ve El Kitabı
- 01 Politikalar
- 02 Prosedürler
- 03 Talimatlar
- 04 Kayıtlar ve Formlar
- 05 Planlar
- 07 Denetim Hazırlık
- Süreç temelli ortak dokümanlar

## Kademe, bayrak ve kod kuralları

Kademe `references/olcek-ve-bayraklar.md` kuralıyla, `scripts/hafiza.py` içindeki `olcek_hesapla()` ile bulunur. Enerji mevzuatına göre yükümlü kuruluş (`references/mevzuat-kesisimi.md` §2) çalışan sayısı az olsa da mikro kurulmaz: profilde `olcek` alanına en az `kobi` yazılır ve gerekçesi planda gösterilir.

- `Z`: standart yazılı olmasını veya kaydının saklanmasını ister.
- `M`: Türk enerji mevzuatı ister. Yalnız yükümlü kuruluşta zorunludur.
- `İ`: iyi uygulama. Standart konuyu ister ama ayrı belge istemez.
- `✓` ayrı belge, `B→<KOD>` o belgenin bölümü veya sayfası, `–` üretilmez. Parantezdeki koşul gerçekleşmezse satır plana girmez.

Ortak dokümanlar `YS-`, enerjiye özgü olanlar `YS-EN-` ile kodlanır. Parantez içindeki küçük harfli ad `scripts/kayitlar_50001.py` anahtarıdır.

## 00 Kapsam ve El Kitabı

| Kod | Doküman | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-EN-PL-00 | EnYS Kapsam ve Sınırlar | Word | **4.3 Z** | Z | B→YS-EK-01 | ✓ | ✓ |
| YS-EK-01 | EnYS El Kitabı | PowerPoint | 4.4, 5.3 | İ | ✓ | ✓ | ✓ |
| YS-LS-01 | İç-Dış Hususlar ve İlgili Taraflar Listesi (`baglam`) | Excel | 4.1, 4.2 | İ | B→YS-EK-01 | ✓ | ✓ |

`YS-EK-01` sunumunun metni `_kaynak/00_Kapsam_ve_El_Kitabi/YS-EK-01.json` ve `.md` dosyalarına yazılır, sunumu `ys_pptx.py` basar.

Kapsam dokümanında adresler, binalar, üretim hatları, araç filosu ve sınırdan geçen bütün enerji türleri yazılır. Sınır içindeki bir enerji türü "tüketimi az" diye çıkarılamaz. Ortak kullanılan kazan, trafo veya kiracıya verilen enerji varsa sayaçla nerede ayrıldığı belirtilir. İklim değişikliğinin ilgili bir konu olup olmadığı gerekçesiyle `YS-LS-01` içinde, mikroda el kitabında karara bağlanır.

## 01 Politikalar

| Kod | Doküman | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-EN-PL-01 | Enerji Politikası | Word | **5.2 Z** | Z | ✓ | ✓ | ✓ |

## 02 Prosedürler

| Kod | Doküman | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-PR-05 | Doküman ve Kayıtların Kontrolü *(mikroda Birleşik Yönetim Sistemi Prosedürü)* | Word | **7.5 Z** | Z | ✓ | ✓ | ✓ |
| YS-PR-01 | Bağlam, İlgili Taraflar, Risk ve Fırsatların Yönetimi | Word | 4.1, 4.2, 6.1 | İ | B→YS-EN-PR-01 | ✓ | ✓ |
| YS-EN-PR-01 | Enerji Gözden Geçirmesi *(yöntem, önem ölçütü, fırsat sıralaması)* | Word | **6.3 Z** | Z | ✓ | ✓ | ✓ |
| YS-EN-PR-02 | Gösterge ve Referans Çizgisi *(seçim, normalizasyon, güncelleme)* | Word | **6.4 Z**, 6.5, 9.1.1 | Z | B→YS-EN-PR-01 | ✓ | ✓ |
| YS-EN-PR-03 | Enerji Verisi, Ölçüm ve Sapma Yönetimi | Word | 6.6, 9.1.1 | İ | B→YS-EN-PR-01 | ✓ | ✓ |
| YS-EN-PR-04 | Yasal Şartlar ve Uygunluk Değerlendirmesi | Word | 4.2, 9.1.2 | İ | B→YS-EN-PR-01 | ✓ | ✓ |
| YS-EN-PR-05 | Önemli Enerji Kullanımlarının İşletilmesi ve Bakımı | Word | 8.1 | İ | ✓ | ✓ | ✓ |
| YS-EN-PR-06 | Enerji Etkin Tasarım ve Satın Alma | Word | 8.2, 8.3 | İ | B→YS-EN-PR-05 | ✓ | ✓ |
| YS-PR-02 | Değişiklik Yönetimi | Word | 6.3, 8.1 | İ | B→YS-EN-PR-05 | ✓ | ✓ |
| YS-PR-03 | Yetkinlik, Eğitim ve Farkındalık | Word | 7.2, 7.3 | İ | B→YS-PR-05 | ✓ | ✓ |
| YS-PR-04 | İç ve Dış İletişim *(çalışan önerileri dahil)* | Word | 7.4 | İ | B→YS-PR-05 | ✓ | ✓ |
| YS-PR-07 | İç Tetkik | Word | 9.2 | İ | B→YS-PR-05 | ✓ | ✓ |
| YS-PR-08 | Yönetimin Gözden Geçirmesi | Word | 9.3 | İ | B→YS-PR-05 | ✓ | ✓ |
| YS-PR-09 | Uygunsuzluk ve Düzeltici Faaliyet | Word | 10.1, 10.2 | İ | B→YS-PR-05 | ✓ | ✓ |

Enerjide izleme ve ölçme `YS-EN-PR-03` içindedir; ayrıca `YS-PR-06` yazılmaz. Başka bir standartla birlikte kurulan sette ortak `YS-PR-06` varsa enerji bölümü ona bağlanır.

## 03 Talimatlar

Yalnız enerji gözden geçirmesinde önemli çıkan kullanımlar için yazılır. Talimatta işletme ölçütü (ayar değeri, çalışma saati, basınç, sıcaklık), bakım işi ve sapınca yapılacak iş bulunur.

| Kod | Talimat | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-EN-TL-01 | Basınçlı Hava Sistemi | Word | 8.1 | İ | ✓ *(önemliyse)* | ✓ *(önemliyse)* | ✓ *(önemliyse)* |
| YS-EN-TL-02 | Kazan ve Buhar Sistemi | Word | 8.1 | İ | ✓ *(önemliyse)* | ✓ *(önemliyse)* | ✓ *(önemliyse)* |
| YS-EN-TL-03 | Fırın, Kurutma ve Isıl İşlem | Word | 8.1 | İ | ✓ *(önemliyse)* | ✓ *(önemliyse)* | ✓ *(önemliyse)* |
| YS-EN-TL-04 | Soğutma ve Soğuk Depo | Word | 8.1 | İ | ✓ *(önemliyse)* | ✓ *(önemliyse)* | ✓ *(önemliyse)* |
| YS-EN-TL-05 | İklimlendirme, Havalandırma ve Aydınlatma | Word | 8.1 | İ | ✓ *(önemliyse)* | ✓ *(önemliyse)* | ✓ *(önemliyse)* |
| YS-EN-TL-06 | Motor, Pompa ve Üretim Hatları | Word | 8.1 | İ | ✓ *(önemliyse)* | ✓ *(önemliyse)* | ✓ *(önemliyse)* |
| YS-EN-TL-07 | Araç Filosu ve Yakıt | Word | 8.1 | İ | ✓ *(önemliyse)* | ✓ *(önemliyse)* | ✓ *(önemliyse)* |
| YS-EN-TL-08 | Boşta Çalışma ve Kapatma Kuralları | Word | 7.3, 8.1 | İ | B→YS-EN-PR-05 | ✓ | ✓ |

## 04 Kayıtlar ve Formlar

### Excel kayıtları

| Kod | Kayıt (anahtar) | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-EN-LS-01 | Enerji Gözden Geçirmesi (`gozden`) | Excel | **6.3 Z** | Z | ✓ | ✓ | ✓ |
| YS-EN-LS-02 | Gösterge ve Referans Çizgisi İzleme (`gosterge`) | Excel | **6.4, 6.5, 9.1.1 Z** | Z | ✓ | ✓ | ✓ |
| YS-EN-LS-03 | Enerji Veri Kaydı (`veri`) | Excel | **6.6, 9.1.1 Z** | Z | ✓ | ✓ | ✓ |
| YS-EN-LS-04 | Ölçüm Cihazları ve Doğrulama Listesi (`cihaz`) | Excel | **6.6 Z** | Z | ✓ | ✓ | ✓ |
| YS-EN-LS-05 | Önemli Enerji Kullanımları İşletme Ölçütleri (`isletme`) | Excel | **8.1 Z** | Z | ✓ | ✓ | ✓ |
| YS-EN-LS-06 | Yasal Şartlar ve Uygunluk Değerlendirmesi (`yasal`) | Excel | 4.2, **9.1.2 Z** | Z | ✓ | ✓ | ✓ |
| YS-EN-LS-07 | Risk ve Fırsat Listesi (`riskfirsat`) | Excel | 6.1 | İ | ✓ | ✓ | ✓ |
| YS-EN-LS-08 | Çalışan Önerileri (`oneri`) | Excel | 7.4 | İ | B→YS-EN-LS-01 | ✓ | ✓ |
| YS-FR-04 | Uygunsuzluk ve Düzeltici Faaliyet Takip Listesi (`dof`) | Excel | **10.1 Z** | Z | ✓ | ✓ | ✓ |
| YS-FR-05 | Doküman Ana Listesi (`dokuman`) | Excel | 7.5 | İ | ✓ | ✓ | ✓ |

### Formlar

| Kod | Form | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-EN-FR-01 | Tasarımda Enerji Değerlendirmesi | Word | **8.2 Z** | Z | ✓ *(tasarım veya yenileme varsa)* | ✓ | ✓ |
| YS-EN-FR-02 | Satın Almada Enerji Değerlendirmesi (`satinalma`) | Excel | 8.3 | İ | ✓ | ✓ | ✓ |
| YS-EN-FR-03 | Enerji Sapması İnceleme Formu | Word | **9.1.1 Z** | Z | ✓ | ✓ | ✓ |
| YS-EN-FR-04 | Enerji Yönetim Ekibi ve Enerji Yöneticisi Görevlendirmesi | Word | 5.1, 5.3 | İ / M *(yükümlüyse)* | ✓ | ✓ | ✓ |
| YS-FR-02 | İç Tetkik Soru Listesi ve Bulgu Formu | Excel | **9.2 Z** | Z | ✓ | ✓ | ✓ |
| YS-FR-03 | Yönetimin Gözden Geçirme Toplantı Tutanağı | Word | **9.3 Z** | Z | ✓ | ✓ | ✓ |

## 05 Planlar

| Kod | Plan (anahtar) | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-EN-PN-01 | Enerji Verisi Toplama Planı (`veriplani`) | Excel | 6.6 | İ | ✓ | ✓ | ✓ |
| YS-EN-PN-02 | Enerji Eylem Planı (`eylem`) | Excel | **6.2 Z** | Z | ✓ | ✓ | ✓ |
| YS-FR-01 | Yıllık Eğitim Planı ve Eğitim Matrisi (`egitim`) | Excel | **7.2 Z** | Z | ✓ | ✓ | ✓ |
| YS-EN-PN-05 | İç Tetkik Programı (`tetkik`) | Excel | **9.2 Z** | Z | ✓ | ✓ | ✓ |

## 07 Denetim Hazırlık

Bu dosyalar kodsuz yol göstericidir ve Doküman Ana Listesi'ne girmez.

| Dosya | İçerik |
|---|---|
| Öz Değerlendirme.xlsx | `references/denetim-oz-kontrol.md` soruları |
| Mevcut Dokümanlar için Revizyon Rehberi.docx | Mevcut set varsa korunacak, değişecek, birleşecek ve kaldırılacak belgeler |
| Kod Geçiş Tablosu.xlsx | Mevcut set yeniden kodlanıyorsa |

Enerji etüdü raporu ve Bakanlık bildirimleri dış kaynaklı kayıttır; kodlanmaz, `YS-EN-LS-06` içinde tarihi ve yeriyle anılır.

## Süreç temelli ortak dokümanlar

| Kod | Doküman | Format | Madde | Üretim |
|---|---|---|---|---|
| YS-SK-NN | Süreç Kartı *(süreç başına bir kart)* | Word | 4.4, 8.1 | `render.py --surec` |
| YS-FR-06 | Hedef ve KPI Takibi (`hedef`) | Excel | **6.2 Z** | `kpi_takip.py` |
| YS-LS-03 | Madde Karşılama Listesi | Excel | 4–10 | `madde_matrisi.py` |

Plan, firmanın bütün süreçlerini ve standardın bütün maddelerini karşıladığında yeterlidir; sayı hedefi yoktur. Seçilen satırlar ve bu kalemler `00_HAFIZA/proje_profili.json` içindeki `dokumanlar` listesine yazılır.
