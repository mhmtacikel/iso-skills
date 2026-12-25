# ISO 10002:2018 (+ ISO 10001 modülü) — Üretilecek Doküman Listesi

## İçindekiler

- 00 — Kapsam ve El Kitabı
- 01 — Politikalar ve Davranış Kodu
- 02 — Prosedürler
- 03 — Talimatlar (kanallara göre seçilir)
- 04 — Kayıtlar ve Formlar
  - Kayıtlar (Excel, `kayitlar_10002.py`)
  - Formlar (Word)
- 05 — Planlar
- 07 — Denetim Hazırlık (kodsuz, Yol Gösterici — K2)
- Süreç temelli ortak dokümanlar

Doküman mimarisi üç ölçek kademesine oturur (**Mikro**, **KOBİ**, **Kurumsal**);
hesaplama kuralı, bayrak tanımları ve mikro sadeleştirme ilkeleri için
`references/olcek-ve-bayraklar.md` dosyasını esas al. Kademe `scripts/hafiza.py`
içindeki `olcek_hesapla()` işleviyle belirlenir:

- **Mikro:** `< 20` çalışan **ve** `regule == false`.
- **KOBİ:** `20–99` çalışan.
- **Kurumsal:** `≥ 100` çalışan **VEYA** `regule == true`. Bankacılık/ödeme, elektronik
  haberleşme, enerji, sigorta, sağlık ve kamu gibi **düzenlenmiş sektörlerde
  `firma.regule: true`** yazılır (`regule_aciklama`: sektör ve düzenleyici kurum);
  bu kuruluşlarda şikâyet kaydı, süre takibi, eskalasyon ve kişisel veri süreçleri
  asla sadeleştirilmez.

**Bayraklar (`olcek-ve-bayraklar.md` §2) — 10002'ye uyarlanmış:**
- `Z` — **Rehber çekirdeği:** ISO 10002 bir **kılavuz** standarttır ("should"
  dili); belgelendirme kuruluşları 10002'ye uygunluk belgesi verirken madde 5–8'in
  dokümante kanıtını arar. `Z`, bu denetimde kanıtsız geçilemeyen doküman/kayıttır
  (politika, şikâyet süreci, tekil kayıt, yetki ve sorumluluk, izleme, tetkik, YGG).
- `M` — **Mevzuat zorunlu:** 6502 sayılı Kanun ve alt mevzuatı, 6698 sayılı KVKK,
  6563 sayılı Kanun ve düzenlenmiş sektör mevzuatı gereği bulunması gereken
  doküman/kayıt.
- `İ` — **İyi uygulama:** Ayrı belge zorunluluğu olmayan destekleyici doküman;
  mikro kademede ilgili `Z`/`M` dokümanına birleştirilir.

**Kademe hücreleri:** `✓` ayrı kontrollü doküman olarak üretilir · `B→<KOD>`
belirtilen dokümanın alt bölümü/sekmesi olarak birleştirilir · `–` bu kademede
üretilmez. `✓ *(… varsa)*` koşullu üretimdir: koşul yoksa üretilmez ve sayıdan düşülür.
**ISO 10001 davranış kodu modülü** yalnız K1'de seçildiyse üretilir (`modül varsa`).

**Kodlama (`references/ideal-sablon.md` §4):** Ortak Annex SL dokümanları tek
standartlı kurulumda bile **`YS-`**; ISO 10002 / 10001'e ve tüketici mevzuatına özgü
dokümanlar **`YS-MM-`** ön ekini alır. Kayıtlar `scripts/kayitlar_10002.py` ile
üretilir; kod değişikliklerinde script ve liste birlikte güncel tutulur.

---

## 00 — Kapsam ve El Kitabı

| Kod | Doküman | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-MM-PL-00 | Şikâyet Yönetim Süreci Kapsam Dokümanı | Word | **5.1 Z** | Z | B→YS-EK-01 | ✓ | ✓ |
| YS-EK-01 | MMYS El Kitabı *(süreç akışı, madde-doküman eşlemesi, rol ve yetki tablosu, organizasyon şeması)* | PowerPoint | 5.4, 6.3 | İ | ✓ *(Birleşik El Kitabı: kapsam + bağlam)* | ✓ | ✓ |
| YS-LS-01 | İç-Dış Hususlar ve İlgili Taraflar Listesi (`baglam`) | Excel | 5.1 | İ | B→YS-EK-01 | ✓ | ✓ |
| YS-MM-EK-02 | Sektörel Düzenleyici Şartlar Eki *(kurum, başvuru yolu, yanıt süresi, raporlama)* | Word | 5.3, 7.9 | M | ✓ *(düzenlenmiş sektörde varsa)* | ✓ *(düzenlenmiş sektörde varsa)* | ✓ *(düzenlenmiş sektörde varsa)* |

Kapsam dokümanında: tüzel kişilik, adres(ler), şikâyet alınan ürün ve hizmetler,
kanallar (fiziksel, telefon, dijital, sosyal medya), şikâyetçi grupları (tüketici,
kurumsal müşteri, bayi), kapsam içindeki dış kaynaklı süreçler (çağrı merkezi
hizmeti, servis ağı, kargo) ve **kapsam dışı** bırakılanlar (ör. çalışan şikâyetleri
— İK süreci; tedarikçi uyuşmazlıkları) ile gerekçesi. **Müşteriden şikâyet alan bir
kanal veya birim kapsam dışı bırakılamaz;** dış kaynaklı çağrı merkezi kapsamda kalır
ve sözleşme şartlarıyla kontrol edilir.

---

## 01 — Politikalar ve Davranış Kodu

| Kod | Doküman | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-MM-PL-01 | **Müşteri Odaklı Şikâyet Yönetimi Politikası** | Word | **5.3 Z** | Z | ✓ | ✓ | ✓ |
| YS-MM-PL-02 | **Müşteri Memnuniyeti Davranış Kodu** *(ISO 10001; taahhütler, sınırlamalar, telafi, başvuru yolu)* | Word | 10001 6.4 | Z *(modülde)* | ✓ *(modül varsa)* | ✓ *(modül varsa)* | ✓ *(modül varsa)* |

Politika müşterilere ve ilgili taraflara erişilebilir olmalıdır (web, mağaza
panosu); kalite politikasıyla uyumlu tutulur (5.3). Davranış kodu yanıltıcı olmayan,
yerine getirilebilir taahhütler içerir (`references/davranis-kodu-10001.md`).

---

## 02 — Prosedürler

| Kod | Doküman | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-PR-05 | Doküman ve Kayıtların Kontrolü *(Mikro'da Birleşik Yönetim Sistemi Prosedürü çapa dokümanı)* | Word | 6.4, **8.1 Z** | Z | ✓ | ✓ | ✓ |
| YS-PR-01 | Bağlam, İlgili Taraflar, Risk ve Fırsatların Yönetimi | Word | 5.1, 6.1 | İ | B→YS-MM-PR-03 | ✓ | ✓ |
| YS-MM-PR-03 | **Şikâyet Yönetimi Prosedürü** *(alma, kayıt, takip, alındı bildirimi, ilk değerlendirme, inceleme, yanıt, karar bildirimi, kapanış)* | Word | **7.1–7.9 Z** | Z | ✓ | ✓ | ✓ |
| YS-MM-PR-04 | Şikâyet Değerlendirme, Önceliklendirme ve Eskalasyon | Word | 7.5, 7.7, Ek H | İ | B→YS-MM-PR-03 | ✓ | ✓ |
| YS-MM-PR-05 | Yanıt, Çözüm ve Tazmin Yönetimi *(yetki sınırları, Ek G yanıt türleri, benzer müşterilere telafi)* | Word | 7.7, Ek G | İ | B→YS-MM-PR-03 | ✓ | ✓ |
| YS-MM-PR-06 | Müşteri Memnuniyetinin Ölçülmesi ve Değerlendirilmesi | Word | **8.3 Z** | Z | ✓ | ✓ | ✓ |
| YS-MM-PR-07 | Şikâyetçi Gizliliği ve Kişisel Verilerin Korunması *(tarafsızlık ve disiplin ayrımı dahil)* | Word | 4.7, 4.10, 8.1, Ek D | M (6698) | B→YS-PR-05 | ✓ | ✓ |
| YS-MM-PR-08 | İç ve Dış Başvuru Yolları ve Uyuşmazlık Çözümü *(hakem heyeti, arabuluculuk, düzenleyici kurum, CİMER)* | Word | 7.9 | M (6502, sektör) | B→YS-MM-PR-03 | ✓ | ✓ |
| YS-MM-PR-09 | Davranış Kodu Yönetim Prosedürü *(kod uygulama, uymama, telafi, kod performansı)* | Word | 10001 6.6–8.5 | Z *(modülde)* | B→YS-MM-PL-02 | ✓ *(modül varsa)* | ✓ *(modül varsa)* |
| YS-MM-PR-10 | Şikâyet Verilerinin Raporlanması ve Kamuya Açıklanması | Word | 8.1 d–e | İ | – | B→YS-PR-06 | ✓ |
| YS-PR-03 | Yetkinlik, Eğitim ve Farkındalık | Word | 4.14, 5.4.4, 6.4 | Z *(8.1 c kayıt)* | B→YS-PR-05 | ✓ | ✓ |
| YS-PR-04 | İç ve Dış İletişim *(müşteri bilgilendirmesi, personel farkındalığı)* | Word | 4.4, 7.1 | Z | B→YS-MM-PR-03 | ✓ | ✓ |
| YS-PR-06 | İzleme, Ölçme, Analiz ve Değerlendirme | Word | **8.2 Z, 8.4 Z**, Ek I | Z | B→YS-PR-05 | ✓ | ✓ |
| YS-PR-07 | İç Tetkik | Word | **8.5 Z**, Ek J | Z | B→YS-PR-05 | ✓ | ✓ |
| YS-PR-08 | Yönetimin Gözden Geçirmesi | Word | **8.6 Z** | Z | B→YS-PR-05 | ✓ | ✓ |
| YS-PR-09 | Uygunsuzluk, Düzeltici Faaliyet ve Sürekli İyileştirme | Word | **8.7 Z** | Z | B→YS-PR-05 | ✓ | ✓ |

Mikro kademede `YS-PR-05` + `YS-PR-03` + `YS-MM-PR-07` + `YS-PR-06..09` →
**`YS-PR-05` Birleşik Yönetim Sistemi Prosedürü**; `YS-PR-01` + `YS-PR-04` +
`YS-MM-PR-04` + `YS-MM-PR-05` + `YS-MM-PR-08` → **`YS-MM-PR-03`** altında toplanır
(Ek B küçük işletme rehberi). Mikro'da prosedür sayısı 3'e iner.

---

## 03 — Talimatlar (kanallara göre seçilir)

| Kod | Talimat | Format | Madde / Koşul | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-MM-TL-01 | Müşteriyle Temas Eden Personel İçin Şikâyet Karşılama Talimatı *(her zaman)* | Word | 5.4.4, 7.2, 7.4 | Z | ✓ | ✓ | ✓ |
| YS-MM-TL-02 | Çağrı Merkezi / Telefon Şikâyet Kayıt Talimatı | Word | 7.2 (çağrı merkezi varsa) | İ | ✓ *(çağrı merkezi varsa)* | ✓ *(çağrı merkezi varsa)* | ✓ *(çağrı merkezi varsa)* |
| YS-MM-TL-03 | Sosyal Medya ve Online Platform Şikâyet Yanıt Talimatı | Word | 7.1–7.4 (online kanal varsa) | İ | ✓ *(online kanal varsa)* | ✓ *(online kanal varsa)* | ✓ *(online kanal varsa)* |
| YS-MM-TL-04 | Sağlık, Güvenlik veya Kişisel Veri Etkili Acil Şikâyet Talimatı | Word | 7.5, 5.4.1 g | İ | B→YS-MM-TL-01 | ✓ | ✓ |

---

## 04 — Kayıtlar ve Formlar

### Kayıtlar (Excel, `kayitlar_10002.py`)

| Kod | Doküman (anahtar) | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-MM-LS-01 | Şikâyet Kayıt ve Takip Listesi (`sikayet`) *(öncelik, hedef tarih, süre durumu formüllü)* | Excel | **7.2–7.9 Z, 8.1 Z** | Z | ✓ | ✓ | ✓ |
| YS-MM-LS-02 | Şikâyet Kanalları ve Erişilebilirlik Listesi (`kanal`) | Excel | 4.5, 7.1 | İ | B→YS-MM-PR-03 | ✓ | ✓ |
| YS-MM-LS-03 | Çözüm, Tazmin ve Eskalasyon Yetki Matrisi (`yetki`) | Excel | 5.4, Ek G, Ek H | İ | B→YS-MM-PR-03 | ✓ | ✓ |
| YS-MM-LS-04 | Yasal ve Düzenleyici Şartlar Listesi (`yasal`) | Excel | 5.3, 8.6.2 | M | ✓ | ✓ | ✓ |
| YS-MM-LS-05 | Şikâyet Yönetimi Risk ve Fırsat Listesi (`riskfirsat`) | Excel | 6.1 | Z | ✓ | ✓ | ✓ |
| YS-MM-LS-06 | Performans Göstergeleri ve Trend Analizi (`kpi`) | Excel | **8.2 Z, 8.4 Z**, Ek I | Z | ✓ | ✓ | ✓ |
| YS-MM-LS-07 | Müşteri Memnuniyeti Ölçüm Sonuçları (`memnuniyet`) | Excel | **8.3 Z** | Z | ✓ | ✓ | ✓ |
| YS-MM-LS-08 | Davranış Kodu Taahhüt ve Performans Takip Listesi (`kod`) | Excel | 10001 6.5, 7, 8.2 | Z *(modülde)* | ✓ *(modül varsa)* | ✓ *(modül varsa)* | ✓ *(modül varsa)* |
| YS-FR-04 | Uygunsuzluk ve Düzeltici Faaliyet Takip Listesi (`dof`) | Excel | **8.7 Z** | Z | ✓ | ✓ | ✓ |
| YS-FR-05 | Doküman Ana Listesi (`dokuman`) | Excel | 8.1 | Z | ✓ | ✓ | ✓ |

Mikro kademede `kanal` ve `yetki` `--profil` ile otomatik düşer (`SADE_DISI`); kanal
listesi ve yetki tablosu `YS-MM-PR-03` içinde tablo olarak yazılır.

### Formlar (Word)

| Kod | Form | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-MM-FR-01 | Şikâyet Başvuru Formu *(Ek C; aydınlatma metni dahil)* | Word | 7.1, 7.2, Ek C | Z | ✓ | ✓ | ✓ |
| YS-MM-FR-02 | Şikâyet İnceleme ve Takip Formu *(Ek F)* | Word | 7.5–7.9, Ek F | İ | B→YS-MM-LS-01 | ✓ | ✓ |
| YS-MM-FR-03 | Şikâyet Yanıt ve Karar Bildirim Yazısı Şablonu *(dış başvuru yolları bilgisi dahil)* | Word | 7.7–7.9 | Z | ✓ | ✓ | ✓ |
| YS-MM-FR-04 | Şikâyet Kapanış ve Memnuniyet Teyit Formu | Word | 7.9, 8.3 | İ | B→YS-MM-FR-03 | ✓ | ✓ |
| YS-MM-FR-05 | Müşteri Memnuniyeti Anket Formu | Word | 8.3 | Z | ✓ | ✓ | ✓ |
| YS-MM-FR-06 | Eğitim Katılım Formu | Word | 8.1 c | Z | ✓ | ✓ | ✓ |
| YS-MM-FR-07 | Gizli Müşteri / Simülasyon Değerlendirme Formu | Word | 8.3 Not 1 | İ | – | – | ✓ |
| YS-FR-03 | Yönetimin Gözden Geçirme Toplantı Tutanağı | Word | **8.6 Z** | Z | ✓ | ✓ | ✓ |
| YS-FR-02 | İç Tetkik Soru Listesi ve Bulgu Formu | Excel | **8.5 Z** | Z | ✓ | ✓ | ✓ |

---

## 05 — Planlar

| Kod | Plan | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-FR-01 | Yıllık Eğitim Planı ve Eğitim Matrisi (`egitim`) | Excel | 6.4, 8.1 c | Z | ✓ | ✓ | ✓ |
| YS-MM-PN-05 | İç Tetkik Programı (`tetkik`) | Excel | **8.5 Z** | Z | ✓ | ✓ | ✓ |

---

## 07 — Denetim Hazırlık (kodsuz, Yol Gösterici — K2)

| Dosya | İçerik |
|---|---|
| Öz Değerlendirme.xlsx | Belgelendirme öncesi kontrol listesi (`references/denetim-oz-kontrol.md` Bölüm G dahil) |
| Mevcut Dokümanlar için Revizyon Rehberi.docx | Mevcut set varsa: korunacak / revize / birleştirilecek / iptal + gerekçe |
| Kod Geçiş Tablosu.xlsx | Mevcut set yeniden kodlanıyorsa eski kod → yeni kod |

Bu klasördeki dosyalar K2 kuralı gereği **kodsuz yol göstericidir** ve Doküman Ana
Listesi'ne (`YS-FR-05`) girmez.

---

## Süreç temelli ortak dokümanlar

Bu dört kalem her kademede üretilir; kaynakları süreç dosyaları ve profildir (`references/surec-temelli-yapi.md`).

| Kod | Doküman | Format | Madde | Üretim |
|---|---|---|---|---|
| YS-SK-NN | Süreç Kartı *(süreç başına bir kart)* | Word | 6.4, 7 | `render.py --surec` |
| YS-FR-06 | Hedef ve KPI Takibi (`hedef`) | Excel | **6.2, 8.2 Z** | `kpi_takip.py` |
| YS-LS-03 | Madde Karşılama Matrisi | Excel | 4–8 | `madde_matrisi.py` |

Liste tamamdır, sayı hedefi yoktur: plan, firmanın bütün süreçlerini ve standardın bütün
madde ve kontrollerini karşıladığında yeterlidir. Koşulu gerçekleşmeyen satır plana girmez.
Yukarıdaki tablolardan seçilen satırları ve bu dört kalemi `00_HAFIZA/proje_profili.json`
`dokumanlar` listesine birebir yaz; eksik karşılığı K2 kapısı gösterir.
