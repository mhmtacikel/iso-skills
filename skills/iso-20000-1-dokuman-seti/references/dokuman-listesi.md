# ISO/IEC 20000-1:2018 — Üretilecek Doküman Listesi

## İçindekiler

- 00 — Kapsam ve Planlama
- 01 — Politikalar
- 02 — Prosedürler (Madde 8'in gövdesi)
- 03 — Kataloglar ve Envanterler (Excel)
  - Hizmet kataloğunun zorunlu sütunları
  - CMDB'nin zorunlu sütunları
- 04 — Formlar ve Kayıtlar
- 07 — Denetim Hazırlık
- Süreç temelli ortak dokümanlar

Doküman mimarisi eski ikili *Tam / Sade* ayrımı yerine **üç ölçek kademesine**
oturur (**Mikro**, **KOBİ**, **Kurumsal**); hesaplama kuralı, bayrak tanımları ve
mikro sadeleştirme ilkeleri için `references/olcek-ve-bayraklar.md` dosyasını esas al.
Kademe `scripts/hafiza.py` içindeki `olcek_hesapla()` işleviyle otomatik belirlenir
(`mikro`: `< 20` çalışan, regüle değil, çok tehlikeli değil; `kobi`: `20–99` çalışan,
regüle değil, çok tehlikeli değil; `kurumsal`: `≥ 100` çalışan veya regüle sektör
— ör. BDDK, EPDK, BTK lisanslı kurumlar — veya çok tehlikeli sınıf).

**Bayraklar (`olcek-ve-bayraklar.md` §2):**
- `Z` — **Standart zorunlu:** ISO/IEC 20000-1:2018'in açıkça muhafaza edilmesini veya saklanmasını istediği doküman/kayıt.
- `M` — **Mevzuat zorunlu:** Türkiye mevzuatı (BDDK, BTK, 5651, 6698 KVKK vb. sektörel düzenlemeler) gereği zorunlu tutulan kayıt/prosedür; kısa dayanak parantezde verilir.
- `İ` — **İyi uygulama:** Ayrı belge zorunluluğu olmayan destekleyici doküman; mikro kademede ilgili `Z` dokümanına veya El Kitabına birleştirilir ya da üretilmez.

**Kademe hücreleri:** `✓` ayrı kontrollü doküman olarak üretilir · `B→<KOD>` belirtilen dokümanın alt bölümü/sekmesi olarak birleştirilir · `–` bu kademede üretilmez.

**Kodlama (`references/ideal-sablon.md` §4):** Madde 4–10'daki ortak Annex SL
dokümanları tek standartlı kurulumda bile **`YS-`** ön ekiyle kodlanır; ISO/IEC
20000-1'e özgü hizmet yönetimi planı, politika, Madde 8 süreç prosedürleri,
katalog ve kayıtlar **`YS-HY-`** ön ekini korur.

---

## 00 — Kapsam ve Planlama

| Kod | Doküman | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-EK-01 | HYYS El Kitabı | PowerPoint | 4.4 | İ | ✓ *(§3.1 çapa)* | ✓ | ✓ |
| YS-HY-PL-00 | HYYS Kapsam Dokümanı | Word | **4.3 Z** | Z | ✓ | ✓ | ✓ |
| YS-HY-PN-01 | **Hizmet Yönetim Planı** | Word | **6.3 Z** | Z | ✓ | ✓ | ✓ |
| YS-HY-FR-01 | Bağlam Analizi | Word | 4.1 | İ | B→YS-EK-01 | ✓ | ✓ |
| YS-LS-01 | İlgili Taraflar Analizi | Excel | 4.2 | İ | B→YS-EK-01 | ✓ | ✓ |

Mikro kademede `YS-HY-FR-01` ve `YS-LS-01` içerikleri `YS-EK-01` (*Kuruluş ve
Bağlamı* bölümü) altında birleşir; `YS-EK-01` (`olcek-ve-bayraklar.md` §3.1
gereği) birleştirilen `İ` başlıkları için çapa doküman olarak korunur.

---

## 01 — Politikalar

| Kod | Doküman | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-HY-PL-01 | Hizmet Yönetimi Politikası | Word | **5.2 Z** | Z | ✓ | ✓ | ✓ |
| YS-HY-PL-02 | Değişiklik ve Sürüm Politikası | Word | 8.5.1, 8.5.3 | İ | B→YS-HY-PL-01 | ✓ | ✓ |
| YS-HY-PL-03 | Hizmet Bilgi Güvenliği Politikası | Word | 8.7.3 | İ | B→YS-HY-PL-01 *(27001 varsa atıf)* | ✓ *(27001 varsa atıf)* | ✓ *(27001 varsa atıf)* |

---

## 02 — Prosedürler (Madde 8'in gövdesi)

| Kod | Doküman | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-HY-PR-00 | İşletim Planlama ve Kontrol Prosedürü | Word | 8.1 | İ | B→YS-HY-PN-01 | B→YS-HY-PN-01 | ✓ |
| YS-HY-PR-01 | Olay ve Hizmet Talebi Yönetimi Prosedürü | Word | **8.6.1, 8.6.2** | Z | ✓ | ✓ | ✓ |
| YS-HY-PR-02 | Hizmet Seviyesi Yönetimi Prosedürü | Word | **8.3.3** | Z | ✓ | ✓ | ✓ |
| YS-HY-PR-03 | Problem Yönetimi Prosedürü | Word | **8.6.3** | Z | ✓ | ✓ | ✓ |
| YS-HY-PR-04 | Değişiklik Yönetimi Prosedürü | Word | **8.5.1** | Z | ✓ | ✓ | ✓ |
| YS-HY-PR-05 | Sürüm ve Dağıtım Yönetimi Prosedürü | Word | **8.5.3** | Z | ✓ | ✓ | ✓ |
| YS-HY-PR-06 | Kapasite ve Talep Yönetimi Prosedürü | Word | **8.4.3**, 8.4.2 | Z | ✓ | ✓ | ✓ |
| YS-HY-PR-07 | Hizmet Erişilebilirliği Yönetimi Prosedürü | Word | 8.7.1 | İ | B→YS-HY-PR-02 | B→YS-HY-PR-02 | ✓ |
| YS-HY-PR-08 | Konfigürasyon Yönetimi Prosedürü | Word | **8.2.6** | Z | ✓ | ✓ | ✓ |
| YS-HY-PR-09 | Yeni/Değiştirilen Hizmetlerin Tasarımı ve Geçişi | Word | **8.5.2** | Z | ✓ | ✓ | ✓ |
| YS-HY-PR-10 | İş İlişkileri ve Müşteri Yönetimi Prosedürü | Word | 8.3.1, 8.3.2, 8.2.2 | İ | B→YS-HY-PR-02 | ✓ | ✓ |
| YS-HY-PR-11 | Tedarikçi Yönetimi Prosedürü | Word | **8.3.4, 8.2.3** | Z | ✓ | ✓ | ✓ |
| YS-HY-PR-12 | Bütçeleme ve Muhasebeleştirme Prosedürü | Word | 8.4.1 | İ | – | B→YS-HY-PN-01 | ✓ |
| YS-HY-PR-13 | Hizmet Raporlama Prosedürü | Word | **9.4** | Z | ✓ | ✓ | ✓ |
| YS-PR-01 | Risk ve Fırsat Yönetimi Prosedürü | Word | 6.1 | İ | B→YS-HY-PN-01 | ✓ | ✓ |
| YS-HY-PR-18 | Hizmet Riski Değerlendirme Yöntemi | Word | 6.1 | İ | B→YS-PR-01 *(birden çok standart varsa ✓)* | B→YS-PR-01 *(birden çok standart varsa ✓)* | B→YS-PR-01 *(birden çok standart varsa ✓)* |
| YS-PR-05 | Doküman ve Bilgi Yönetimi Prosedürü | Word | **7.5 Z**, 7.5.4 | Z | ✓ | ✓ | ✓ |
| YS-PR-07 | İç Tetkik ve YGG Prosedürü | Word | **9.2, 9.3 Z** | Z | ✓ | ✓ | ✓ |
| YS-PR-09 | Uygunsuzluk ve Düzeltici Faaliyet Prosedürü | Word | **10.1 Z** | Z | ✓ | ✓ | ✓ |
| YS-HY-PN-04 | Hizmet Sürekliliği Planı | Word | 8.7.2 | İ | B→YS-HY-PN-01 | ✓ | ✓ |

Mikro kademede 19 prosedür/plan 12'ye, KOBİ kademesinde 16'ya iner. Birleştirme
yaparken **olay/problem ayrımını asla birleştirme** (`YS-HY-PR-01` ve `YS-HY-PR-03`
tüm kademelerde ayrı süreç kalmalıdır).

---

## 03 — Kataloglar ve Envanterler (Excel)

| Kod | Doküman | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|
| YS-HY-LS-01 | **Hizmet Kataloğu** | **8.2.4 Z** | Z | ✓ | ✓ | ✓ |
| YS-HY-LS-04 | **SLA Kayıt Listesi ve Hedef Tablosu** | **8.3.3 Z** | Z | ✓ | ✓ | ✓ |
| YS-HY-LS-08 | OLA / UC Hizalama Tablosu | 8.3.3, 8.3.4 | İ | B→YS-HY-LS-04 | ✓ | ✓ |
| YS-HY-LS-03 | **Konfigürasyon Öğeleri (CMDB)** | **8.2.6 Z** | Z | ✓ | ✓ | ✓ |
| YS-HY-LS-02 | Hizmet Varlık Envanteri | 8.2.5 | İ | B→YS-HY-LS-03 | B→YS-HY-LS-03 | ✓ |
| YS-HY-LS-05 | Tedarikçi ve Dış Proses Envanteri | **8.2.3, 8.3.4 Z** | Z | ✓ | ✓ | ✓ |
| YS-HY-LS-09 | Bilinen Hata Veritabanı | 8.6.3 | İ | B→YS-HY-FR-03 | ✓ | ✓ |
| YS-HY-FR-16 | Hizmet Riski Envanteri ve Risk İşleme Planı | 6.1 | İ | ✓ | ✓ | ✓ |
| YS-FR-01 | Yetkinlik ve Eğitim Matrisi | **7.2 Z** | Z | ✓ | ✓ | ✓ |
| YS-FR-05 | Doküman Ana Listesi | 7.5.3 | Z | ✓ | ✓ | ✓ |

### Hizmet kataloğunun zorunlu sütunları
`HZ No | Hizmet Adı | Süreç No | Kategori | Müşteri diliyle açıklama | Hedef kullanıcı |
Hizmet Sahibi | Teknik Sahip | Bağımlı KÖ'ler | Bağımlı hizmetler | Tedarikçi
bağımlılığı | Hizmet saatleri | Destek saatleri | İlgili SLA | Kritiklik |
Ücretlendirme | Devreye alma | Durum | Son gözden geçirme`

### CMDB'nin zorunlu sütunları
Ayrıntı `madde-8-surecler.md` §8.2.6. **"Son doğrulama tarihi" ve "doğrulayan"
sütunlarını atlama** — 8.2.6'nın doğrulama gerekliliğinin tek kanıtıdır.

---

## 04 — Formlar ve Kayıtlar

| Kod | Doküman | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-HY-FR-02 | Olay ve Talep Kayıt Formu / Kayıt Defteri | Excel | 8.6.1, 8.6.2 | Z | ✓ | ✓ | ✓ |
| YS-HY-FR-03 | Problem Kayıt ve Kök Neden Analizi Formu | Excel | 8.6.3 | Z | ✓ | ✓ | ✓ |
| YS-HY-FR-05 | Değişiklik Talep Formu ve CAB Kayıt Defteri | Excel | **8.5.1 Z** | Z | ✓ | ✓ | ✓ |
| YS-HY-FR-06 | Hizmet Raporu Şablonu (SLA performans) | Word + Excel | **9.4 Z** | Z | ✓ | ✓ | ✓ |
| YS-FR-04 | Uygunsuzluk ve Düzeltici Faaliyet Takip Formu | Excel | **10.1 Z** | Z | ✓ | ✓ | ✓ |
| YS-FR-03 | Yönetimin Gözden Geçirmesi Formu | Word | **9.3 Z** | Z | ✓ | ✓ | ✓ |
| YS-HY-FR-09 | İyileştirme Kayıt Defteri (CSI Register) | Excel | 10.2 | İ | B→YS-FR-04 | ✓ | ✓ |
| YS-HY-FR-10 | Kapasite Planı ve Trend Tablosu | Excel | **8.4.3 Z** | Z | ✓ | ✓ | ✓ |
| YS-HY-FR-11 | Müşteri Memnuniyeti ve Şikâyet Kayıt Formu | Excel | 8.3.2, 9.3.2 | İ | B→YS-HY-FR-02 | ✓ | ✓ |
| YS-HY-FR-12 | Sürüm ve Dağıtım Kayıt Defteri | Excel | **8.5.3 Z** | Z | ✓ | ✓ | ✓ |
| YS-FR-02 | İç Tetkik Soru Listesi ve Bulgu Formu | Excel | 9.2 | Z | ✓ | ✓ | ✓ |
| YS-HY-FR-14 | Hizmet Geçiş (Transition) Kontrol Listesi | Excel | **8.5.2 Z** | Z | ✓ | ✓ | ✓ |
| YS-HY-PN-03 | Yıllık İç Tetkik Programı | Excel | **9.2 Z** | Z | ✓ | ✓ | ✓ |
| YS-HY-PN-02 | Farkındalık ve Eğitim Planı | Word + Excel | 7.3 | İ | B→YS-FR-01 | ✓ | ✓ |
| YS-HY-PN-05 | İletişim Planı | Word | 7.4 | İ | B→YS-EK-01 | B→YS-EK-01 | ✓ |

Şablonlarda **öncelik matrisi** (etki × aciliyet) ve **SLA hedef tablosu**
mutlaka yer almalı; bu iki tablo olmadan olay yönetimi denetlenemez.

---

## 07 — Denetim Hazırlık

| Dosya | İçerik |
|---|---|
| `Madde-Kanit-Matrisi.xlsx` | Madde → doküman → kanıt → sorumlu → durum |
| `Hizmet-Zincir-Kontrolu.xlsx` | Katalog → SLA → OLA/UC → ölçüm → rapor bağlantı kontrolü |
| `SLA-OLA-UC-Hizalama.xlsx` | Hedef çelişkisi taraması |
| `Oz-Degerlendirme.xlsx` | Madde bazlı uygunluk durumu |
| `OKUBENI.md` | Ne üretildi, ne eksik, sonraki adımlar |

`SLA-OLA-UC-Hizalama.xlsx` bu standarda özgü ve çok işe yarar: müşteriye verilen
sözle iç/dış anlaşmalar arasındaki her çelişkiyi görünür kılar. Bu klasördeki
dosyalar K2 kuralı gereği **kodsuz yol göstericidir** ve Doküman Ana Listesi'ne
(`YS-FR-05`) girmez.

---

## Süreç temelli ortak dokümanlar

Bu dört kalem her kademede üretilir; kaynakları süreç dosyaları ve profildir (`references/surec-temelli-yapi.md`).

| Kod | Doküman | Format | Madde | Üretim |
|---|---|---|---|---|
| YS-SK-NN | Süreç Kartı *(süreç başına bir kart)* | Word | 4.4, 8.1 | `render.py --surec` |
| YS-FR-06 | Hedef ve KPI Takibi (`hedef`) | Excel | **6.2, 9.1 Z** | `kpi_takip.py` |
| YS-LS-03 | Madde Karşılama Matrisi | Excel | 4–10 | `madde_matrisi.py` |

Liste tamamdır, sayı hedefi yoktur: plan, firmanın bütün süreçlerini ve standardın bütün
madde ve kontrollerini karşıladığında yeterlidir. Koşulu gerçekleşmeyen satır plana girmez.
Yukarıdaki tablolardan seçilen satırları ve bu dört kalemi `00_HAFIZA/proje_profili.json`
`dokumanlar` listesine birebir yaz; eksik karşılığı K2 kapısı gösterir.

- 27001 belgesi varsa `YS-HY-PL-03` BGYS politikasına atıfla karşılanır.
- Değişiklik (8.5.1) ve sürüm (8.5.3) kayıtları her ölçekte ayrı kalır.
