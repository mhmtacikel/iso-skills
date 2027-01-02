# ISO/IEC 27701:2025 — Madde Yapısı ve Doküman Listesi

## İçindekiler

- 1. Madde yapısı
  - Madde 4 — Kuruluşun bağlamı
  - Madde 5 — Liderlik
  - Madde 6 — Planlama
  - Madde 7 — Destek
  - Madde 8 — İşletim
  - Madde 9 — Performans değerlendirmesi
  - Madde 10 — İyileştirme
- 2. Doküman listesi (2025)
  - 00 — Kapsam ve çerçeve
  - 01 — Politikalar
  - 02 — Prosedürler
  - 03 — Envanterler ve kayıtlar (Excel)
  - 04 — Formlar ve planlar
  - 07 — Denetim hazırlık
- 3. Süreç temelli ortak dokümanlar

**Bu sürüm bağımsız bir yönetim sistemi standardıdır.** ISO/IEC 27001 gerekmez.
Annex SL gövdesini kullanır, yani 27001/22301/42001 ile aynı iskelete oturur ve
entegre kurulum kolaydır.

Tam adı: *Information security, cybersecurity and privacy protection — Privacy
information management systems — Requirements and guidance* (Ekim 2025).

## 1. Madde yapısı

| Madde | İçerik |
|---|---|
| 1–3 | Kapsam, atıflar, terimler ve tanımlar |
| **4** | **Kuruluşun bağlamı** — 4.1 bağlam, 4.2 ilgili taraflar, 4.3 kapsam, 4.4 KVYS |
| **5** | **Liderlik** — 5.1 liderlik ve taahhüt, 5.2 politika, 5.3 roller |
| **6** | **Planlama** — 6.1 risk ve fırsatlar, 6.2 hedefler, 6.3 değişiklikler |
| **7** | **Destek** — 7.1 kaynaklar, 7.2 yetkinlik, 7.3 farkındalık, 7.4 iletişim, 7.5 dokümante bilgi |
| **8** | **İşletim** — 8.1 planlama ve kontrol, risk değerlendirme ve işleme uygulaması |
| **9** | **Performans değerlendirmesi** — 9.1 izleme/ölçme, 9.2 iç tetkik, 9.3 YGG |
| **10** | **İyileştirme** — uygunsuzluk, düzeltici faaliyet, sürekli iyileştirme |
| Ek A (normatif) | A.1 veri sorumlusu (31), A.2 veri işleyen (18), A.3 bilgi güvenliği (29) |
| Ek B (normatif) | A.1/A.2/A.3 için uygulama kılavuzu (B.1 / B.2 / B.3) |
| Ek C | ISO/IEC 29100 gizlilik çerçevesi eşlemesi |
| Ek D | GDPR eşlemesi |
| Ek E | ISO/IEC 27018 ve ISO/IEC 29151 eşlemesi |
| Ek F | ISO/IEC 27701:2019 eşlemesi (geçiş için) |

**Ek B normatiftir** — yani "isteğe bağlı öneri" değildir. Kontrolleri
uygularken B.1/B.2/B.3'teki kılavuza uyulması beklenir.

### Madde 4 — Kuruluşun bağlamı

| Alt madde | Gereklilik | Doküman | Denetçi ne sorar |
|---|---|---|---|
| 4.1 | İç ve dış hususlar; **kuruluşun rolü** (veri sorumlusu / veri işleyen / her ikisi) | YS-KV-FR-00 Rol Beyanı + Bağlam Analizi | "Bu işleme faaliyetinde hangi roldesiniz?" |
| 4.2 | İlgili taraflar ve gereklilikleri — **ilgili kişiler ve denetim otoritesi dahil** | YS-LS-01 | "İlgili kişiler listenizde var mı? Beklentileri ne?" |
| 4.3 **Z** | KVYS kapsamı | YS-KV-PL-00 | "Hangi işleme faaliyetleri kapsam dışı, neden?" |
| 4.4 | KVYS'nin kurulması ve sürekli iyileştirilmesi | YS-EK-01 | "Süreç haritanız?" |

### Madde 5 — Liderlik

| Alt madde | Gereklilik | Doküman |
|---|---|---|
| 5.1 | Üst yönetimin liderlik ve taahhüdü | YGG tutanakları, bütçe, kaynak kararları |
| 5.2 **Z** | **Kişisel veri koruma politikası** — amaca uygun, hedeflere çerçeve, uygulanabilir gereklilikleri karşılama ve sürekli iyileştirme taahhüdü; dokümante, duyurulmuş, erişilebilir | YS-KV-PL-01 |
| 5.3 | Roller, sorumluluklar ve yetkiler | Görev tanımları; KVKK irtibat kişisi ataması |

### Madde 6 — Planlama

| Alt madde | Gereklilik | Doküman |
|---|---|---|
| 6.1 **Z** | Risk ve fırsatlar; risk değerlendirme ve işleme; **Ek A ile karşılaştırma**; **SoA** | YS-KV-FR-05 Risk Envanteri + YS-LS-03 SoA |
| 6.2 **Z** | Kişisel veri koruma hedefleri — ölçülebilir, izlenen, duyurulan | YS-FR-06 |
| 6.3 | Değişikliklerin planlı yapılması | YS-PR-02 |

**İki risk boyutu:** Risk değerlendirmesi hem kuruluşa yönelik riski hem
**ilgili kişiye yönelik riski** kapsamalıdır. Bunlar farklı sorulardır ve
farklı önlemler doğurur. Risk envanterinde ayrı sütun aç:

- *Kuruluşa etki* — yaptırım, itibar, operasyon, sözleşme kaybı
- *İlgili kişiye etki* — mahremiyet ihlali, ayrımcılık, maddi kayıp, itibar,
  kontrol kaybı

Gizlilik etki değerlendirmesi (DPIA) ikinci boyutun derinleştirilmiş hâlidir
ve eşik kriterlerini karşılayan faaliyetler için ayrıca yapılır.

### Madde 7 — Destek

| Alt madde | Gereklilik | Doküman |
|---|---|---|
| 7.1 | Kaynaklar | Bütçe, kadro |
| 7.2 **Z** | Yetkinlik ve **yetkinlik kanıtı** | YS-FR-01 Yetkinlik Matrisi |
| 7.3 | Farkındalık | YS-KV-PN-02 |
| 7.4 | İletişim — iç ve dış; **ilgili kişilerle iletişim** dahil | YS-KV-PN-04 |
| 7.5 **Z** | Dokümante bilgi: oluşturma, güncelleme, kontrol | YS-PR-05 |

Yetkinlik matrisinde kişisel veri koruma yetkinliği ayrı izlenmeli: hukuki
bilgi (KVKK), teknik bilgi (anonimleştirme, şifreleme), süreç bilgisi.

### Madde 8 — İşletim

| Alt madde | Gereklilik | Doküman |
|---|---|---|
| 8.1 **Z** | İşletim planlama ve kontrol; kriterler; dış kaynaklı proseslerin kontrolü | Prosedürler + tedarikçi yönetimi |
| 8.x **Z** | Risk değerlendirmesinin ve risk işleme planının uygulanması; **sonuçların kaydı** | YS-KV-FR-05, YS-KV-FR-03 DPIA |

### Madde 9 — Performans değerlendirmesi

| Alt madde | Gereklilik | Doküman |
|---|---|---|
| 9.1 **Z** | Ne izlenecek, yöntem, ne zaman, kim; **sonuçların kaydı** | YS-FR-06 + periyodik raporlar |
| 9.2 **Z** | İç tetkik ve program; tarafsızlık | YS-PR-07 + YS-KV-PN-03 |
| 9.3 **Z** | YGG girdileri ve kararları | YS-FR-03 |

YGG girdilerine 27701'e özgü başlıklar eklenmeli: ilgili kişi başvuru
istatistikleri ve süre uyumu, veri ihlalleri ve Kurul bildirimleri, DPIA
sonuçları, mevzuat değişiklikleri, aktarım değişiklikleri.

### Madde 10 — İyileştirme

Uygunsuzluk ve düzeltici faaliyet (kök neden, benzerinin araştırılması,
etkinlik doğrulama) + sürekli iyileştirme. Kaynaklar arasına **ilgili kişi
şikâyetleri** ve **Kurul kararları** eklenmeli.

---

## 2. Doküman listesi (2025)

Doküman mimarisi eski ikili *Tam / Sade* ayrımı yerine **üç ölçek kademesine**
oturur (**Mikro**, **KOBİ**, **Kurumsal**); hesaplama kuralı, bayrak tanımları ve
mikro sadeleştirme ilkeleri için `references/olcek-ve-bayraklar.md` dosyasını esas al
(`mikro`: `< 20` çalışan, regüle değil; `kobi`: `20–99` çalışan, regüle değil;
`kurumsal`: `≥ 100` çalışan veya regüle sektör). 27701:2025'te ölçeğe ek olarak
kuruluşun **rolü** (veri sorumlusu / veri işleyen) ve **ISO 27001 belgesinin
varlığı** (A.3 kontrollerine atıf) üretilecek dosya sayısını doğrudan etkiler.

**Bayraklar (`olcek-ve-bayraklar.md` §2):**
- `Z` — **Standart zorunlu:** ISO/IEC 27701:2025'in açıkça muhafaza edilmesini veya saklanmasını istediği doküman/kayıt.
- `M` — **Mevzuat zorunlu:** 6698 sayılı KVKK (m.5/1, m.7, m.9, m.10, m.12, m.13), 7499 sayılı Kanun, İmha Yönetmeliği ve 5651 sayılı Kanun kapsamındaki zorunlu doküman/kayıt; kısa dayanak parantezde verilir.
- `İ` — **İyi uygulama:** Ayrı belge zorunluluğu olmayan destekleyici doküman; mikro ölçekte ilgili `Z` dokümanına veya El Kitabına birleştirilir ya da üretilmez.

**Kademe hücreleri:** `✓` ayrı kontrollü doküman · `B→<KOD>` belirtilen dokümana birleştirilir · `–` bu kademede üretilmez.

**Kodlama (`references/ideal-sablon.md` §4):** Madde 4–10'daki ortak Annex SL
dokümanları tek standartlı kurulumda bile **`YS-`** ön ekiyle kodlanır; 27701'e
özgü gizlilik ve kişisel veri dokümanları **`YS-KV-`** ön ekini korur.

### 00 — Kapsam ve çerçeve

| Kod | Doküman | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-KV-PL-00 | KVYS Kapsam Dokümanı | Word | **4.3 Z** | Z | ✓ | ✓ | ✓ |
| YS-EK-01 | KVYS El Kitabı | PowerPoint | 4.4 | İ | ✓ *(§3.1 çapa)* | ✓ | ✓ |
| YS-KV-FR-00 | Rol Belirleme Beyanı ve Bağlam Analizi | Word | **4.1** | Z | ✓ | ✓ | ✓ |
| YS-LS-01 | İlgili Taraflar Analizi (ilgili kişi dahil) | Excel | 4.2 | İ | B→YS-EK-01 | ✓ | ✓ |

### 01 — Politikalar

| Kod | Doküman | Format | Madde / Kontrol | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-KV-PL-01 | Kişisel Veri Koruma Politikası | Word | **5.2 Z** | Z | ✓ | ✓ | ✓ |
| YS-KV-PL-02 | Veri İşleyen Politikası | Word | A.2.2 | İ | B→YS-KV-PL-01 *(işleyen ise)* | ✓ *(işleyen ise)* | ✓ *(işleyen ise)* |
| YS-KV-PL-03 | Bilgi Güvenliği Politikası | Word | **A.3.3** | Z | ✓ *(27001 varsa atıf)* | ✓ *(27001 varsa atıf)* | ✓ *(27001 varsa atıf)* |
| YS-KV-PL-04 | Bilgi Sınıflandırma Politikası | Word | A.3.5–A.3.6 | İ | B→YS-KV-PL-03 *(27001 varsa atıf)* | ✓ *(27001 varsa atıf)* | ✓ *(27001 varsa atıf)* |
| YS-KV-PL-05 | Kabul Edilebilir Kullanım / Temiz Masa | Word | A.3.19 | İ | B→YS-KV-PL-03 *(27001 varsa atıf)* | B→YS-KV-PL-03 *(27001 varsa atıf)* | ✓ *(27001 varsa atıf)* |
| YS-KV-PL-06 | Uç Nokta Güvenliği Politikası | Word | A.3.22 | İ | B→YS-KV-PL-03 *(27001 varsa atıf)* | B→YS-KV-PL-03 *(27001 varsa atıf)* | ✓ *(27001 varsa atıf)* |
| YS-KV-PL-07 | Kriptografi Politikası | Word | A.3.26 | İ | B→YS-KV-PL-03 *(27001 varsa atıf)* | ✓ *(27001 varsa atıf)* | ✓ *(27001 varsa atıf)* |
| YS-KV-PL-08 | Test Verisi ve Maskeleme Politikası | Word | A.3.31 | İ | – | B→YS-KV-PL-04 *(27001 varsa atıf)* | ✓ *(27001 varsa atıf)* |
| YS-KV-PL-09 | Kişisel Veri Saklama ve İmha Politikası | Word | A.1.4.8–A.1.4.9 | M (KVKK m.7, İmha Yön.) | ✓ | ✓ | ✓ |

**27001 belgesi olan kuruluşta** `YS-KV-PL-03`…`YS-KV-PL-08`'i yeniden yazma; mevcut
BGYS politikalarına atıf ver ve SoA'nın "uygulayan doküman" sütununa BGYS
kodlarını yaz. A.3 kontrolleri bu şekilde karşılanır.

### 02 — Prosedürler

| Kod | Doküman | Format | Kontrol / Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-KV-PR-01 | Kişisel Veri İşleme Envanteri Yönetimi | Word | A.1.2.9 / A.2.2.7 | Z | ✓ | ✓ | ✓ |
| YS-KV-PR-02 | Rıza Yönetimi Prosedürü | Word | A.1.2.4–A.1.2.5, A.1.3.5 | M (KVKK m.5/1) | ✓ *(sorumlu ise)* | ✓ *(sorumlu ise)* | ✓ *(sorumlu ise)* |
| YS-PR-01 | Risk Yönetimi Prosedürü (ortak çerçeve) | Word | **6.1 Z** | Z | ✓ | ✓ | ✓ |
| YS-KV-PR-22 | Kişisel Veri Risk Değerlendirme Yöntemi | Word | **6.1 Z** | Z | B→YS-PR-01 *(birden çok standart varsa ✓)* | B→YS-PR-01 *(birden çok standart varsa ✓)* | B→YS-PR-01 *(birden çok standart varsa ✓)* |
| YS-KV-PR-03 | Gizlilik Etki Değerlendirme (DPIA) Prosedürü | Word | **A.1.2.6** | Z | ✓ | ✓ | ✓ |
| YS-KV-PR-04 | İlgili Kişi Başvuru Prosedürü | Word | A.1.3.2–A.1.3.10 / A.2.3.2 | M (KVKK m.13) | ✓ | ✓ | ✓ |
| YS-KV-PR-05 | Veri Kalitesi Prosedürü | Word | A.1.4.4 | İ | B→YS-KV-PR-01 | B→YS-KV-PR-01 | ✓ |
| YS-KV-PR-06 | Saklama ve İmha Prosedürü | Word | A.1.4.6–A.1.4.9 | M (KVKK İmha Yön.) | ✓ | ✓ | ✓ |
| YS-KV-PR-07 | Kişisel Veri Aktarım Prosedürü | Word | A.1.4.10, A.1.5.x, A.3.7 | M (KVKK m.8–9) | ✓ | ✓ | ✓ |
| YS-KV-PR-08 | Talimat Değerlendirme Prosedürü | Word | A.2.2.5 | İ | B→YS-EK-01 *(işleyen ise)* | ✓ *(işleyen ise)* | ✓ *(işleyen ise)* |
| YS-KV-PR-09 | Sözleşme Sonu İade/İmha Prosedürü | Word | A.2.4.3 | İ | B→YS-KV-PR-06 *(işleyen ise)* | ✓ *(işleyen ise)* | ✓ *(işleyen ise)* |
| YS-KV-PR-10 | Yasal Talep ve İfşa Prosedürü | Word | A.2.5.5–A.2.5.6 | İ | B→YS-KV-PR-07 *(işleyen ise)* | ✓ *(işleyen ise)* | ✓ *(işleyen ise)* |
| YS-KV-PR-11 | Alt Yüklenici / Tedarikçi Yönetimi | Word | A.2.5.7–A.2.5.9, A.3.10, A.3.30 | Z | ✓ | ✓ | ✓ |
| YS-PR-02 | Değişiklik Yönetimi Prosedürü | Word | 6.3 | İ | B→YS-EK-01 | ✓ | ✓ |
| YS-KV-PR-13 | Veri İhlali Yönetim Prosedürü | Word | **A.3.11–A.3.12** | M (KVKK m.12/5) | ✓ | ✓ | ✓ |
| YS-PR-05 | Doküman ve Kayıt Kontrol Prosedürü | Word | **7.5 Z**, A.3.14 | Z | ✓ | ✓ | ✓ |
| YS-PR-07 | İç Tetkik ve YGG Prosedürü | Word | **9.2, 9.3 Z**, A.3.15–A.3.16 | Z | ✓ | ✓ | ✓ |
| YS-PR-09 | Uygunsuzluk ve Düzeltici Faaliyet | Word | **10 Z** | Z | ✓ | ✓ | ✓ |
| YS-KV-PR-21 | Erişim ve Kimlik Yönetimi | Word | A.3.8–A.3.9, A.3.23 | Z | ✓ *(27001 varsa atıf)* | ✓ *(27001 varsa atıf)* | ✓ *(27001 varsa atıf)* |
| YS-KV-PR-17 | Ortam Yönetimi ve Güvenli İmha | Word | A.3.20–A.3.21 | İ | B→YS-KV-PR-06 | B→YS-KV-PR-06 | ✓ *(27001 varsa atıf)* |
| YS-KV-PR-18 | Yedekleme Prosedürü | Word | A.3.24 | İ | B→YS-KV-PR-19 *(27001 varsa atıf)* | B→YS-KV-PR-19 *(27001 varsa atıf)* | ✓ *(27001 varsa atıf)* |
| YS-KV-PR-19 | Log Yönetimi ve İzleme | Word | A.3.25 | M (5651 s. Kanun) | ✓ *(27001 varsa atıf)* | ✓ *(27001 varsa atıf)* | ✓ *(27001 varsa atıf)* |
| YS-KV-PR-20 | Güvenli Geliştirme Prosedürü | Word | A.3.27–A.3.29 | İ | – | ✓ *(geliştirme varsa)* | ✓ *(geliştirme varsa)* |

### 03 — Envanterler ve kayıtlar (Excel)

| Kod | Doküman | Kontrol / Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|
| YS-KV-LS-01 | **Kişisel Veri İşleme Envanteri** (VERBİS hizalı) | **A.1.2.9 / A.2.2.7 Z** | Z | ✓ | ✓ | ✓ |
| YS-KV-LS-02 | **Saklama ve İmha Tablosu** (`YS-KV-PL-09`'un veri tablosu) | A.1.4.8–A.1.4.9 | M (KVKK m.7, İmha Yön.) | ✓ | ✓ | ✓ |
| YS-LS-03 | **Uygulanabilirlik Beyanı ve Madde Karşılama Listesi (SoA)** | **6.1 Z** | Z | ✓ | ✓ | ✓ |
| YS-KV-FR-05 | **Risk Envanteri** (kuruluş + ilgili kişi etkisi) | **6.1, 8 Z** | Z | ✓ | ✓ | ✓ |
| YS-KV-FR-03 | **Gizlilik Etki Değerlendirmesi (DPIA)** | **A.1.2.6 Z** | Z | ✓ | ✓ | ✓ |
| YS-KV-LS-03 | KVKK / Mevzuat Uyum Matrisi | A.3.13 | M (6698 KVKK) | ✓ | ✓ | ✓ |
| YS-KV-LS-04 | Yurt Dışı Aktarım Envanteri | A.1.5.x / A.2.5.x | M (KVKK m.9) | ✓ | ✓ | ✓ |
| YS-KV-LS-05 | Rıza Kayıt Defteri | A.1.2.5 | M (KVKK m.5/1) | ✓ *(sorumlu ise)* | ✓ *(sorumlu ise)* | ✓ *(sorumlu ise)* |
| YS-KV-LS-06 | İlgili Kişi Başvuru Kayıt Defteri | A.1.3.10 | M (KVKK m.13) | ✓ | ✓ | ✓ |
| YS-KV-LS-07 | İfşa / Paylaşım Kayıt Defteri | A.1.5.5 / A.2.5.4 | İ | B→YS-KV-LS-04 | ✓ | ✓ |
| YS-KV-LS-08 | Veri İşleyen İşleme Kayıtları | A.2.2.7 | Z | ✓ *(işleyen ise)* | ✓ *(işleyen ise)* | ✓ *(işleyen ise)* |
| YS-KV-LS-09 | Alt Yüklenici Envanteri | A.2.5.7 | İ | B→YS-KV-LS-08 *(işleyen ise)* | ✓ *(işleyen ise)* | ✓ *(işleyen ise)* |
| YS-KV-LS-10 | Veri İhlali Kayıt Defteri | A.3.11–A.3.12 | M (KVKK m.12/5) | ✓ | ✓ | ✓ |
| YS-FR-01 | Yetkinlik ve Eğitim Matrisi | **7.2 Z** | Z | ✓ | ✓ | ✓ |
| YS-FR-05 | Doküman Ana Listesi | 7.5 | Z | ✓ | ✓ | ✓ |
| YS-KV-FR-10 | Otomatik Karar Envanteri | A.1.3.11 | İ | – *(varsa B→YS-KV-LS-01)* | ✓ *(varsa)* | ✓ *(varsa)* |

### 04 — Formlar ve planlar

| Kod | Doküman | Format | Kontrol | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-KV-FR-01 | Aydınlatma Metinleri (grup bazında ayrı) | Word | A.1.3.3–A.1.3.4 | M (KVKK m.10) | ✓ | ✓ | ✓ |
| YS-KV-FR-02 | Açık Rıza Metni | Word | A.1.2.5 | M (KVKK m.5/1) | ✓ *(sorumlu ise)* | ✓ *(sorumlu ise)* | ✓ *(sorumlu ise)* |
| YS-FR-03 | Yönetimin Gözden Geçirmesi Formu | Word | **9.3 Z** | Z | ✓ | ✓ | ✓ |
| YS-FR-04 | Uygunsuzluk ve DÖF Takip Formu | Excel | **10 Z** | Z | ✓ | ✓ | ✓ |
| YS-KV-FR-08 | Veri İşleyen Sözleşme Eki | Word | A.1.2.7 | M (KVKK m.12/2) | ✓ | ✓ | ✓ |
| YS-KV-FR-09 | Ortak Veri Sorumlusu Mutabakatı | Word | A.1.2.8 | İ | – *(varsa B→YS-KV-FR-08)* | ✓ *(varsa)* | ✓ *(varsa)* |
| YS-KV-FR-11 | Veri İşleyen Hizmet Sözleşmesi | Word | A.2.2.2 | İ | B→YS-KV-FR-08 *(işleyen ise)* | ✓ *(işleyen ise)* | ✓ *(işleyen ise)* |
| YS-KV-FR-12 | Müşteri Bilgilendirme Formu | Word | A.2.2.6 | İ | B→YS-EK-01 *(işleyen ise)* | ✓ *(işleyen ise)* | ✓ *(işleyen ise)* |
| YS-KV-FR-13 | Gizlilik Taahhütnamesi | Word | A.3.18 | M (KVKK m.12/4) | ✓ | ✓ | ✓ |
| YS-KV-FR-14 | Veri İhlali Bildirim Formu (iç + Kurul) | Word | A.3.11–A.3.12 | M (KVKK m.12/5) | ✓ | ✓ | ✓ |
| YS-KV-FR-14-01 | Veri İhlali İlgili Kişi Bildirimi | Word | A.3.11–A.3.12 | M (KVKK m.12/5) | ✓ *(sorumlu ise)* | ✓ *(sorumlu ise)* | ✓ *(sorumlu ise)* |
| YS-KV-FR-15 | Kısa Aydınlatma Metinleri ve Klozlar | Word | A.1.3.4 | İ | ✓ *(sorumlu ise)* | ✓ *(sorumlu ise)* | ✓ *(sorumlu ise)* |
| YS-KV-FR-16 | İlgili Kişi Başvuru Formu | Word | A.1.3.10 | İ | ✓ *(sorumlu ise)* | ✓ *(sorumlu ise)* | ✓ *(sorumlu ise)* |
| YS-FR-02 | İç Tetkik Soru Listesi ve Bulgu Formu | Excel | 9.2 | Z | ✓ | ✓ | ✓ |
| YS-KV-PN-02 | Farkındalık ve Eğitim Planı | Word + Excel | 7.3, A.3.17 | İ | B→YS-FR-01 | ✓ | ✓ |
| YS-KV-PN-03 | Yıllık İç Tetkik Programı | Excel | **9.2 Z** | Z | ✓ | ✓ | ✓ |
| YS-KV-PN-04 | İletişim Planı | Word | 7.4 | İ | B→YS-EK-01 | ✓ | ✓ |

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

- Bağımsız kurulumda A.3'ün 29 bilgi güvenliği kontrolü için doküman gerekir. 27001 belgesi varsa bunlar
  BGYS dokümanlarına atıfla karşılanır; kullanıcıya söyle, aynı dokümanı ikinci kez üretme.
- Yalnız veri sorumlusu veya yalnız veri işleyen olan kuruluşta diğer role ait satırlar plana girmez.
