# ISO/IEC 27701:2019 — Madde Yapısı ve Doküman Listesi

## İçindekiler

- 1. Madde yapısı
  - Madde 5 — 27001'e eklemeler (alt maddeler)
  - Madde 6 — 27002'ye eklemeler
- 2. Doküman listesi (2019)
  - 00 — Kapsam ve çerçeve
  - 01 — Politikalar
  - 02 — Prosedürler
  - 03 — Envanterler ve kayıtlar (Excel)
  - 04 — Formlar
  - 07 — Denetim hazırlık
- 3. Süreç temelli ortak dokümanlar

**Bu sürüm bir eklentidir.** ISO/IEC 27001 belgesi olmadan 27701:2019
belgelendirmesi yapılamaz. Kullanıcının 27001 belgesi yoksa bunu ilk cümlede
söyle ve iki yol öner: (a) önce 27001, sonra 27701:2019; (b) doğrudan
27701:2025 (bağımsız, 27001 gerektirmez). Çoğu durumda (b) daha mantıklıdır.

## 1. Madde yapısı

| Madde | İçerik | Ne yapar |
|---|---|---|
| 1–3 | Kapsam, atıflar, terimler | Standart girişi |
| 4 | Genel | KVYS'nin 27001/27002 ile ilişkisi, uygulama biçimi |
| **5** | **ISO/IEC 27001 ile ilgili KVYS'ye özgü gereklilikler** | 27001 Madde 4–10'a *eklemeler* |
| **6** | **ISO/IEC 27002 ile ilgili KVYS'ye özgü kılavuz** | 27002 kontrollerine *eklemeler* |
| **7** | **Veri sorumluları için ek kılavuz** | Ek A'daki 31 kontrolün açıklaması |
| **8** | **Veri işleyenler için ek kılavuz** | Ek B'deki 18 kontrolün açıklaması |
| Ek A | Veri sorumlusu kontrol hedefleri ve kontrolleri (31) | SoA'ya girer |
| Ek B | Veri işleyen kontrol hedefleri ve kontrolleri (18) | SoA'ya girer |
| Ek C | ISO/IEC 29100 eşlemesi | Bilgi amaçlı |
| Ek D | GDPR eşlemesi | Bilgi amaçlı |
| Ek E | ISO/IEC 27018 ve 29151 eşlemesi | Bilgi amaçlı |
| Ek F | 27701'in 27001/27002'ye nasıl uygulanacağı | Uygulama kılavuzu |

### Madde 5 — 27001'e eklemeler (alt maddeler)

| 27701 | Karşılık geldiği 27001 maddesi | Eklemenin özü |
|---|---|---|
| 5.2.1 | 4.1 Bağlamı anlama | Kuruluşun **veri sorumlusu ve/veya veri işleyen** rolü belirlenmeli |
| 5.2.2 | 4.2 İlgili taraflar | **İlgili kişiler (veri sahipleri)** ve düzenleyici otorite ilgili taraf olarak eklenir |
| 5.2.3 | 4.3 Kapsam | KVYS kapsamı, kişisel veri işlemeyi içerecek şekilde belirlenir |
| 5.2.4 | 4.4 Yönetim sistemi | BGYS, KVYS'yi içerecek biçimde genişletilir |
| 5.3.1 | 5.1 Liderlik | Kişisel veri koruma taahhüdü eklenir |
| 5.3.2 | 5.2 Politika | Bilgi güvenliği politikası kişisel veri koruma taahhüdünü içerecek şekilde genişletilir |
| 5.3.3 | 5.3 Roller | Kişisel veri koruma rolleri (ör. irtibat kişisi) atanır |
| 5.4.1 | 6.1 Risk ve fırsatlar | Risk değerlendirmesi **ilgili kişiye yönelik riskleri** de kapsar |
| 5.4.2 | 6.2 Hedefler | Kişisel veri koruma hedefleri eklenir |
| 5.5.1–5.5.5 | 7.1–7.5 Destek | Kaynak, yetkinlik, farkındalık, iletişim, dokümante bilgi kişisel veri boyutuyla genişletilir |
| 5.6.1–5.6.3 | 8.1–8.3 İşletim | Risk değerlendirme ve işleme kişisel veri risklerini içerir |
| 5.7.1–5.7.3 | 9.1–9.3 Performans | İzleme, iç tetkik, YGG kişisel veri boyutunu kapsar |
| 5.8.1–5.8.2 | 10.1–10.2 İyileştirme | Uygunsuzluk ve iyileştirme kişisel veri konularını kapsar |

**Kritik nokta 5.4.1:** 27001'in risk değerlendirmesi kuruluşa yönelik riske
bakar; 27701 buna **ilgili kişiye yönelik riski** ekler. İkisi ayrı ayrı
değerlendirilmeli — bu, 2025'teki ayrımın da temelidir.

### Madde 6 — 27002'ye eklemeler

27002:2013'ün eski numaralandırmasıyla (5–18) her kontrol alanına kişisel veri
boyutu eklenir: politikalar, organizasyon, İK güvenliği, varlık yönetimi,
erişim kontrolü, kriptografi, fiziksel güvenlik, işletim, iletişim, tedarik,
ihlal yönetimi, süreklilik, uygunluk.

**Dikkat:** 27701:2019, 27002'nin **2013** sürümünün yapısına göre yazılmıştır.
Kuruluş 27001:2022 / 27002:2022'ye geçtiyse numaralandırma uyuşmaz. Bu durumda
27002:2022'nin eski-yeni eşleme tablosunu kullan ve dokümanda hangi eşlemeyi
kullandığını açıkça belirt. Bu uyumsuzluk 2025 sürümünün çıkış nedenlerinden
biridir; kullanıcıya geçişi düşünmesini önerebilirsin.

---

## 2. Doküman listesi (2019)

Doküman mimarisi **üç ölçek kademesine** oturur (**Mikro**, **KOBİ**,
**Kurumsal**); hesaplama kuralı, bayrak tanımları ve mikro sadeleştirme ilkeleri
için `references/olcek-ve-bayraklar.md` dosyasını esas al (`mikro`: `< 20`
çalışan, regüle değil; `kobi`: `20–99` çalışan, regüle değil; `kurumsal`:
`≥ 100` çalışan veya regüle sektör). 2019 sürümü 27001 setiyle **birlikte**
çalışır; ortak Annex SL dokümanları (`YS-`) ve BGYS dokümanları tekrar üretilmez,
genişletilir.

**Bayraklar (`olcek-ve-bayraklar.md` §2):**
- `Z` — **Standart zorunlu:** ISO/IEC 27701:2019'un açıkça gerektirdiği doküman/kayıt.
- `M` — **Mevzuat zorunlu:** 6698 sayılı KVKK ve ikincil düzenlemeleri (Aydınlatma Tebliği, Başvuru Tebliği, İmha Yönetmeliği vb.) gereği; kısa dayanak parantezde verilir.
- `İ` — **İyi uygulama:** Ayrı belge zorunluluğu olmayan destekleyici doküman; mikro kademede birleştirilir ya da üretilmez.

**Kademe hücreleri:** `✓` ayrı kontrollü doküman · `B→<KOD>` belirtilen dokümana birleştirilir · `–` bu kademede üretilmez.

**Kodlama (`references/ideal-sablon.md` §4):** Ortak Annex SL dokümanları
**`YS-`** ön ekiyle, 27701'e özgü gizlilik dokümanları **`YS-KV-`** ön ekiyle
kodlanır.

### 00 — Kapsam ve çerçeve

| Kod | Doküman | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal | Not |
|---|---|---|---|---|---|---|---|---|
| YS-KV-PL-00 | KVYS Kapsam Dokümanı (BGYS kapsamına atıflı) | Word | **5.2.3 Z** | Z | ✓ | ✓ | ✓ | BGYS kapsamını aşamaz |
| YS-EK-01 | KVYS El Kitabı / BGYS El Kitabı Eki | PowerPoint | 5.2.4 | İ | ✓ *(§3.1 çapa)* | ✓ | ✓ | Mevcut BGYS el kitabına ek bölüm de olabilir; mikroda birleşen `İ` prosedürleri taşır |
| YS-KV-FR-00 | Rol Belirleme Beyanı (sorumlu/işleyen) | Word | **5.2.1** | Z | ✓ | ✓ | ✓ | Faaliyet bazında rol |
| YS-LS-01 | İlgili Taraflar Analizi (ilgili kişi dahil) | Excel | 5.2.2 | İ | B→YS-EK-01 | ✓ | ✓ | Ortak ilgili taraf listesine ilgili kişi eklenir |

### 01 — Politikalar

| Kod | Doküman | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-KV-PL-01 | Kişisel Veri Koruma / Gizlilik Politikası | Word | **5.3.2 Z** | Z | ✓ | ✓ | ✓ |
| YS-KV-PL-02 | Veri İşleyen Politikası *(işleyen rolü varsa)* | Word | 8.2 | İ | B→YS-KV-PL-01 *(işleyen ise)* | ✓ *(işleyen ise)* | ✓ *(işleyen ise)* |
| YS-KV-PL-09 | Kişisel Veri Saklama ve İmha Politikası | Word | 7.4.7–7.4.8 | M (KVKK m.7, İmha Yön.) | ✓ | ✓ | ✓ |

BGYS'nin bilgi güvenliği politikası kişisel veri koruma taahhüdünü içerecek
şekilde **revize edilmeli** (5.3.2) — ayrı politika yazmak yetmez, mevcut
politikanın revizyonu da gerekir. Bu, denetimde sıkça atlanan bir noktadır.

### 02 — Prosedürler

| Kod | Doküman | Format | Kontrol | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-KV-PR-01 | Kişisel Veri İşleme Envanteri Yönetim Prosedürü | Word | 7.2.8 / 8.2.6 | İ | B→YS-EK-01 | ✓ | ✓ |
| YS-KV-PR-02 | Rıza Yönetimi Prosedürü | Word | 7.2.3, 7.2.4, 7.3.4 | M (KVKK m.5/1) | ✓ *(sorumlu ise)* | ✓ *(sorumlu ise)* | ✓ *(sorumlu ise)* |
| YS-PR-01 | Risk Yönetimi Prosedürü (ortak çerçeve) | Word | **5.4.1 Z** | Z | ✓ | ✓ | ✓ |
| YS-KV-PR-22 | Kişisel Veri Risk Değerlendirme Yöntemi | Word | **5.4.1 Z** | Z | B→YS-PR-01 *(birden çok standart varsa ✓)* | B→YS-PR-01 *(birden çok standart varsa ✓)* | B→YS-PR-01 *(birden çok standart varsa ✓)* |
| YS-KV-PR-03 | Gizlilik Etki Değerlendirme (DPIA) Prosedürü | Word | **7.2.5** | Z | ✓ | ✓ | ✓ |
| YS-KV-PR-04 | İlgili Kişi Başvuru Prosedürü | Word | 7.3.1–7.3.9 | M (KVKK m.13) | ✓ | ✓ | ✓ |
| YS-KV-PR-05 | Veri Kalitesi Prosedürü | Word | 7.4.3 | İ | B→YS-EK-01 | B→YS-KV-PR-01 | ✓ |
| YS-KV-PR-06 | Saklama ve İmha Prosedürü | Word | 7.4.5–7.4.8 / 8.4.1 | M (KVKK İmha Yön.) | ✓ | ✓ | ✓ |
| YS-KV-PR-07 | Kişisel Veri Aktarım Prosedürü | Word | 7.4.9, 7.5.x / 8.4.3, 8.5.x | M (KVKK m.8–9) | ✓ | ✓ | ✓ |
| YS-KV-PR-08 | Talimat Değerlendirme Prosedürü *(işleyen)* | Word | 8.2.4 | İ | B→YS-EK-01 *(işleyen ise)* | ✓ *(işleyen ise)* | ✓ *(işleyen ise)* |
| YS-KV-PR-09 | Sözleşme Sonu İade/İmha Prosedürü *(işleyen)* | Word | 8.4.2 | İ | B→YS-KV-PR-06 *(işleyen ise)* | ✓ *(işleyen ise)* | ✓ *(işleyen ise)* |
| YS-KV-PR-10 | Yasal Talep ve İfşa Prosedürü *(işleyen)* | Word | 8.5.4–8.5.5 | İ | B→YS-KV-PR-07 *(işleyen ise)* | ✓ *(işleyen ise)* | ✓ *(işleyen ise)* |
| YS-KV-PR-11 | Alt Yüklenici Yönetimi Prosedürü *(işleyen)* | Word | 8.5.6–8.5.8 | İ | B→YS-EK-01 *(işleyen ise)* | ✓ *(işleyen ise)* | ✓ *(işleyen ise)* |
| YS-KV-PR-13 | Veri İhlali Yönetim Prosedürü | Word | Madde 6 (ihlal yönetimi eklemesi) | M (KVKK m.12/5) | ✓ | ✓ | ✓ |

Doküman kontrol (`YS-PR-05`), iç tetkik (`YS-PR-07`), YGG (`YS-PR-08`), DÖF
(`YS-PR-09`) ve yetkinlik (`YS-FR-01`) ortak `YS-` / BGYS setinden gelir;
yeniden yazma, kişisel veri boyutunu ekleyecek şekilde revize et.

### 03 — Envanterler ve kayıtlar (Excel)

| Kod | Doküman | Kontrol | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|
| YS-KV-LS-01 | **Kişisel Veri İşleme Envanteri** (VERBİS hizalı) | **7.2.8 / 8.2.6 Z** | Z | ✓ | ✓ | ✓ |
| YS-KV-LS-02 | **Saklama ve İmha Tablosu** (`YS-KV-PL-09`'un veri tablosu) | 7.4.7–7.4.8 | M (KVKK m.7, İmha Yön.) | ✓ | ✓ | ✓ |
| YS-LS-03 | **Uygulanabilirlik Beyanı ve Madde Karşılama Listesi (SoA)** | 27001 6.1.3 d) uzantısı | Z | ✓ | ✓ | ✓ |
| YS-KV-LS-03 | KVKK / Mevzuat Uyum Matrisi | Madde 6 uygunluk | M (6698 KVKK) | ✓ | ✓ | ✓ |
| YS-KV-LS-04 | Yurt Dışı Aktarım Envanteri | 7.5.x / 8.5.x | M (KVKK m.9) | ✓ | ✓ | ✓ |
| YS-KV-LS-05 | Rıza Kayıt Defteri | 7.2.4 | M (KVKK m.5/1) | ✓ *(sorumlu ise)* | ✓ *(sorumlu ise)* | ✓ *(sorumlu ise)* |
| YS-KV-LS-06 | İlgili Kişi Başvuru Kayıt Defteri | 7.3.9 | M (KVKK m.13) | ✓ | ✓ | ✓ |
| YS-KV-LS-07 | İfşa / Paylaşım Kayıt Defteri | 7.5.4 / 8.5.3 | İ | B→YS-KV-LS-04 | ✓ | ✓ |
| YS-KV-LS-08 | Veri İşleyen İşleme Kayıtları *(işleyen)* | 8.2.6 | Z | ✓ *(işleyen ise)* | ✓ *(işleyen ise)* | ✓ *(işleyen ise)* |
| YS-KV-LS-09 | Alt Yüklenici Envanteri *(işleyen)* | 8.5.6 | İ | B→YS-KV-LS-08 *(işleyen ise)* | ✓ *(işleyen ise)* | ✓ *(işleyen ise)* |
| YS-KV-LS-10 | Veri İhlali Kayıt Defteri | Madde 6 | M (KVKK m.12/5) | ✓ | ✓ | ✓ |
| YS-KV-FR-10 | Otomatik Karar Envanteri | 7.3.10 | İ | – *(varsa B→YS-KV-LS-01)* | ✓ *(varsa)* | ✓ *(varsa)* |

**Beyan notu (2019):** 27001 Ek A'nın 93 kontrolü ile 27701 Ek A (31) ve Ek B
(18) kontrolleri tek dosyadadır (`YS-LS-03`); her ek ayrı sayfadır. İkinci bir
beyan dosyası açılmaz.

### 04 — Formlar

| Kod | Doküman | Format | Kontrol | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-KV-FR-01 | Aydınlatma Metinleri (gruplara göre ayrı) | Word | 7.3.2–7.3.3 | M (KVKK m.10) | ✓ | ✓ | ✓ |
| YS-KV-FR-02 | Açık Rıza Metni | Word | 7.2.4 | M (KVKK m.5/1) | ✓ *(sorumlu ise)* | ✓ *(sorumlu ise)* | ✓ *(sorumlu ise)* |
| YS-KV-FR-03 | Gizlilik Etki Değerlendirme (DPIA) Formu | Word + Excel | 7.2.5 | Z | ✓ | ✓ | ✓ |
| YS-KV-FR-08 | Veri İşleyen Sözleşme Eki | Word | 7.2.6 | M (KVKK m.12/2) | ✓ | ✓ | ✓ |
| YS-KV-FR-09 | Ortak Veri Sorumlusu Mutabakatı | Word | 7.2.7 | İ | – *(varsa B→YS-KV-FR-08)* | ✓ *(varsa)* | ✓ *(varsa)* |
| YS-KV-FR-11 | Veri İşleyen Hizmet Sözleşmesi *(işleyen)* | Word | 8.2.1 | İ | B→YS-KV-FR-08 *(işleyen ise)* | ✓ *(işleyen ise)* | ✓ *(işleyen ise)* |
| YS-KV-FR-12 | Müşteri Bilgilendirme Formu *(işleyen)* | Word | 8.2.5 | İ | B→YS-EK-01 *(işleyen ise)* | ✓ *(işleyen ise)* | ✓ *(işleyen ise)* |
| YS-KV-FR-13 | Gizlilik Taahhütnamesi | Word | Madde 6 (İK) | M (KVKK m.12/4) | ✓ | ✓ | ✓ |
| YS-KV-FR-14 | Veri İhlali Bildirim Formu (iç + Kurul) | Word | Madde 6 | M (KVKK m.12/5) | ✓ | ✓ | ✓ |
| YS-KV-FR-14-01 | Veri İhlali İlgili Kişi Bildirimi | Word | Madde 6 | M (KVKK m.12/5) | ✓ *(sorumlu ise)* | ✓ *(sorumlu ise)* | ✓ *(sorumlu ise)* |
| YS-KV-FR-15 | Kısa Aydınlatma Metinleri ve Klozlar | Word | 7.3.3 | İ | ✓ *(sorumlu ise)* | ✓ *(sorumlu ise)* | ✓ *(sorumlu ise)* |
| YS-KV-FR-16 | İlgili Kişi Başvuru Formu | Word | 7.3.9 | İ | ✓ *(sorumlu ise)* | ✓ *(sorumlu ise)* | ✓ *(sorumlu ise)* |

### 07 — Denetim hazırlık

| Kod | Dosya | İçerik |
|---|---|---|
| — (yol gösterici) | Öz Değerlendirme | Madde ve kontrol bazlı uygunluk |
| — (yol gösterici) | Envanter Zincir Kontrolü | Faaliyet → hukuki sebep → saklama → aydınlatma → DPIA |
| — | OKUBENI.md | Ne üretildi, ne eksik, sonraki adımlar |

---

## 3. Süreç temelli ortak dokümanlar

Bu dört kalem her kademede üretilir; kaynakları süreç dosyaları ve profildir (`references/surec-temelli-yapi.md`).

| Kod | Doküman | Format | Madde | Üretim |
|---|---|---|---|---|
| YS-SK-NN | Süreç Kartı *(süreç başına bir kart)* | Word | 4.4, 8.1 | `render.py --surec` |
| YS-FR-06 | Hedef ve KPI Takibi (`hedef`) | Excel | **6.2, 9.1 Z** | `kpi_takip.py` |

Liste tamamdır, sayı hedefi yoktur: plan, firmanın bütün süreçlerini ve standardın bütün
madde ve kontrollerini karşıladığında yeterlidir. Koşulu gerçekleşmeyen satır plana girmez.
Yukarıdaki tablolardan seçilen satırları ve bu üç kalemi `00_HAFIZA/proje_profili.json`
`dokumanlar` listesine birebir yaz; eksik karşılığı K2 kapısı gösterir.

- Yalnız veri sorumlusu veya yalnız veri işleyen olan kuruluşta diğer role ait satırlar plana girmez.
- BGYS ve ortak `YS-` dokümanları 2019 sürümünde zaten var kabul edilir. Var olmayan BGYS
  dokümanına atıf verme; 27001 seti yoksa kullanıcıya söyle.
