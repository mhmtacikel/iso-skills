# ISO/IEC 27001:2022 — Üretilecek Doküman Listesi

## İçindekiler

- 00 — Kapsam ve El Kitabı
- 01 — Politikalar
- 02 — Prosedürler
- 03 — Talimatlar
- 04 — Formlar ve Listeler
  - 04a — Formlar (Word)
  - 04b — Kayıtlar ve listeler (Excel)
  - SoA'nın zorunlu sütunları (6.1.3 d)
  - Risk envanterinin zorunlu sütunları
- 05 — Planlar
- 07 — Denetim Hazırlık
- Sayısal beklenti

Doküman mimarisi eski ikili *Tam / Sade* ayrımı yerine **üç ölçek kademesine**
oturur (**Mikro**, **KOBİ**, **Kurumsal**); hesaplama kuralı, bayrak tanımları ve
mikro sadeleştirme ilkeleri için `references/olcek-ve-bayraklar.md` dosyasını esas al.
Kademe `scripts/hafiza.py` içindeki `olcek_hesapla()` işleviyle otomatik belirlenir
(`mikro`: `< 20` çalışan, regüle değil, çok tehlikeli değil; `kobi`: `20–99` çalışan,
regüle değil, çok tehlikeli değil; `kurumsal`: `≥ 100` çalışan veya regüle sektör
veya çok tehlikeli sınıf).

**Bayraklar (`olcek-ve-bayraklar.md` §2):**
- `Z` — **Standart zorunlu:** ISO/IEC 27001:2022'nin açıkça muhafaza edilmesini veya saklanmasını istediği doküman/kayıt.
- `M` — **Mevzuat zorunlu:** Türkiye mevzuatının (6698 sayılı KVKK, 5651 sayılı Kanun, BDDK/BTK vb.) gerektirdiği doküman/kayıt; kısa dayanak parantezde verilir.
- `İ` — **İyi uygulama:** Ayrı belge zorunluluğu olmayan, uygulama olgunluğu sağlayan doküman; mikro ölçekte ilgili `Z` dokümanına veya El Kitabına birleştirilir ya da üretilmez.

**Kademe hücreleri:** `✓` ayrı kontrollü doküman olarak üretilir · `B→<KOD>` belirtilen dokümanın alt bölümü/sekmesi olarak birleştirilir · `–` bu kademede üretilmez.

**Kodlama (`references/ideal-sablon.md` §4):** Madde 4–10'daki ortak Annex SL
dokümanları tek standartlı kurulumda bile **`YS-`** ön ekiyle kodlanır; ISO/IEC
27001'e özgü politika, prosedür, talimat, envanter ve planlar **`BGYS-`** ön ekini
korur.

---

## 00 — Kapsam ve El Kitabı

| Kod | Doküman | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-EK-01 | BGYS El Kitabı | Word | 4.4 | İ | ✓ *(§3.1 çapa)* | ✓ | ✓ |
| BGYS-PL-00 | BGYS Kapsam Dokümanı | Word | **4.3 Z** | Z | ✓ | ✓ | ✓ |
| BGYS-FR-01 | Bağlam Analizi (SWOT / PESTLE) | Word | 4.1 | İ | B→YS-EK-01 | ✓ | ✓ |
| YS-LS-01 | İlgili Taraflar ve Beklentileri Analizi | Excel | 4.2 | İ | B→YS-EK-01 | ✓ | ✓ |

Kapsam dokümanı bu setin en kritik dosyasıdır. Şunları içermeli: sertifikada
yazacak kapsam cümlesi, dahil edilen lokasyon/birim/süreç listesi, hariç tutulan
alanlar **ve gerekçeleri**, arayüzler ve bağımlılıklar (4.3 c), dış kaynak
kullanılan süreçler ve bunların kontrol biçimi. Mikro kademede `BGYS-FR-01` ve
`YS-LS-01` içerikleri `YS-EK-01` (*Kuruluş ve Bağlamı* bölümü) altında birleşir;
`YS-EK-01` (`olcek-ve-bayraklar.md` §3.1 gereği) birleştirilen `İ` başlıkları için
çapa doküman olarak korunur.

---

## 01 — Politikalar

| Kod | Doküman | Format | Madde / Kontrol | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| BGYS-PL-01 | Bilgi Güvenliği Politikası (ana) | Word | **5.2 Z**, A.5.1 | Z | ✓ | ✓ | ✓ |
| BGYS-PL-02 | Erişim Kontrol Politikası | Word | A.5.15, A.8.3 | İ | B→BGYS-PL-01 | ✓ | ✓ |
| BGYS-PL-03 | Kabul Edilebilir Kullanım Politikası | Word | A.5.10, A.7.7, A.5.32 | İ | B→BGYS-PL-01 | ✓ | ✓ |
| BGYS-PL-04 | Bilgi Sınıflandırma Politikası | Word | A.5.12, A.5.13 | İ | B→BGYS-PL-01 | ✓ | ✓ |
| BGYS-PL-05 | Parola ve Kimlik Doğrulama Politikası | Word | A.5.17, A.8.5 | İ | B→BGYS-PL-01 | ✓ | ✓ |
| BGYS-PL-06 | Bulut Hizmetleri Güvenlik Politikası | Word | A.5.23 | İ | B→BGYS-PL-01 | ✓ | ✓ |
| BGYS-PL-07 | Kişisel Verilerin Korunması Politikası | Word | A.5.34 | M (6698 KVKK) | ✓ | ✓ | ✓ |
| BGYS-PL-08 | Uzaktan Çalışma Politikası | Word | A.6.7 | İ | B→BGYS-PL-01 | ✓ | ✓ |
| BGYS-PL-09 | Fiziksel ve Çevresel Güvenlik Politikası | Word | A.7.1–A.7.13 | İ | B→BGYS-PL-01 | ✓ | ✓ |
| BGYS-PL-10 | Uç Nokta ve Taşınabilir Cihaz Politikası | Word | A.8.1, A.7.9 | İ | B→BGYS-PL-01 | ✓ | ✓ |
| BGYS-PL-11 | Kötü Amaçlı Yazılımdan Korunma Politikası | Word | A.8.7 | İ | B→BGYS-PL-01 | B→BGYS-PL-14 | ✓ |
| BGYS-PL-12 | Veri Maskeleme ve Test Verisi Politikası | Word | A.8.11, A.8.33 | İ | – *(uygulanıyorsa B→BGYS-PL-01)* | B→BGYS-PL-04 | ✓ |
| BGYS-PL-13 | Veri Sızıntısı Önleme Politikası | Word | A.8.12 | İ | – *(uygulanıyorsa B→BGYS-PL-01)* | B→BGYS-PL-14 | ✓ |
| BGYS-PL-14 | Ağ Güvenliği Politikası | Word | A.8.20–A.8.23 | İ | B→BGYS-PL-01 | ✓ | ✓ |
| BGYS-PL-15 | Kriptografi ve Anahtar Yönetimi Politikası | Word | A.8.24 | İ | B→BGYS-PL-01 | ✓ | ✓ |

Ana politika 2–4 sayfayı geçmemeli. Konuya özgü politikalar 2–6 sayfa. Uzun
politika okunmaz; okunmayan politika denetimde "farkındalık yok" bulgusuna döner.

---

## 02 — Prosedürler

| Kod | Doküman | Format | Madde / Kontrol | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-PR-05 | Doküman ve Kayıt Kontrol Prosedürü | Word | **7.5.2, 7.5.3 Z**, A.5.33 | Z | ✓ | ✓ | ✓ |
| YS-PR-01 | Risk Yönetimi Prosedürü (metodoloji) | Word | **6.1.2, 6.1.3 Z** | Z | ✓ | ✓ | ✓ |
| YS-PR-09 | Düzeltici Faaliyet ve Uygunsuzluk Prosedürü | Word | **10.2 Z** | Z | ✓ | ✓ | ✓ |
| BGYS-PR-04 | İnsan Kaynakları Güvenliği Prosedürü | Word | 7.2, A.6.1–A.6.6 | İ | B→YS-EK-01 | ✓ | ✓ |
| BGYS-PR-05 | Erişim ve Kimlik Yönetimi Prosedürü | Word | A.5.16–A.5.18, A.8.2 | İ | B→YS-EK-01 | ✓ | ✓ |
| BGYS-PR-06 | Fiziksel Erişim Kontrol Prosedürü | Word | A.7.2, A.7.4 | İ | B→YS-EK-01 | B→YS-EK-01 | ✓ |
| BGYS-PR-07 | Ortam ve Güvenli İmha Prosedürü | Word | A.7.10, A.7.14, A.8.10 | İ | B→YS-PR-05 | ✓ | ✓ |
| BGYS-PR-08 | Tedarikçi Güvenliği Prosedürü | Word | A.5.19–A.5.22, A.8.30 | İ | B→YS-EK-01 | ✓ | ✓ |
| BGYS-PR-09 | Bilgi Güvenliği İhlal Olayı Yönetim Prosedürü | Word | A.5.24–A.5.28, A.6.8 | M (KVKK m.12/5) | ✓ | ✓ | ✓ |
| YS-PR-07 | İç Tetkik Prosedürü | Word | **9.2 Z** | Z | ✓ | ✓ | ✓ |
| BGYS-PR-11 | Bilgi Transferi Prosedürü | Word | A.5.14 | İ | B→YS-PR-05 | B→YS-PR-05 | ✓ |
| BGYS-PR-12 | Proje Güvenliği Prosedürü | Word | A.5.8, A.8.4 | İ | – *(uygulanıyorsa B→YS-EK-01)* | B→YS-PR-02 | ✓ |
| BGYS-PR-13 | Uyum Gözden Geçirme Prosedürü | Word | A.5.31, A.5.35, A.5.36 | İ | B→YS-PR-07 | B→YS-PR-07 | ✓ |
| BGYS-PR-14 | Tehdit İstihbaratı Prosedürü | Word | A.5.7 | İ | B→BGYS-PR-09 | B→BGYS-PR-16 | ✓ |
| BGYS-PR-15 | Kapasite Yönetimi Prosedürü | Word | A.8.6 | İ | B→BGYS-PR-19 | ✓ | ✓ |
| BGYS-PR-16 | Teknik Açıklık ve Yama Yönetimi Prosedürü | Word | A.8.8 | İ | B→BGYS-PR-19 | ✓ | ✓ |
| BGYS-PR-17 | Konfigürasyon Yönetimi Prosedürü | Word | A.8.9, A.8.19 | İ | B→BGYS-PR-19 | B→YS-PR-02 | ✓ |
| BGYS-PR-18 | Yedekleme ve Geri Yükleme Prosedürü | Word | A.8.13, A.8.14 | İ | B→BGYS-PR-19 | ✓ | ✓ |
| BGYS-PR-19 | Kayıt (Log) ve İzleme Prosedürü | Word | A.8.15–A.8.17 | M (5651 s. Kanun) | ✓ | ✓ | ✓ |
| BGYS-PR-20 | Güvenli Yazılım Geliştirme Prosedürü | Word | A.8.25–A.8.31 | İ | – *(geliştirme varsa B→YS-EK-01)* | ✓ *(geliştirme varsa)* | ✓ |
| YS-PR-02 | Değişiklik Yönetimi Prosedürü | Word | 6.3, A.8.32 | İ | B→YS-EK-01 | ✓ | ✓ |
| YS-PR-08 | Yönetimin Gözden Geçirmesi Prosedürü | Word | **9.3 Z** | Z | B→YS-PR-07 | ✓ | ✓ |

---

## 03 — Talimatlar

| Kod | Doküman | Format | Kontrol | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| BGYS-TL-01 | Bilgi Etiketleme Talimatı | Word | A.5.13 | İ | B→YS-PR-05 | ✓ | ✓ |
| BGYS-TL-02 | Adli Kanıt Toplama Talimatı | Word | A.5.28 | İ | B→BGYS-PR-09 | B→BGYS-PR-09 | ✓ |
| BGYS-TL-03 | Güvenli Alanlarda Çalışma Talimatı | Word | A.7.6 | İ | B→YS-EK-01 | ✓ | ✓ |
| BGYS-TL-04 | Güvenli Kodlama Talimatı | Word | A.8.28 | İ | – *(geliştirme varsa B→YS-EK-01)* | ✓ *(geliştirme varsa)* | ✓ |

Talimatlar sektöre göre değişir; kuruluşun gerçek işine karşılık gelmiyorsa üretme.

---

## 04 — Formlar ve Listeler

Word formlar (`ys_docx.py`, boş alan ve imza bloklu) ile Excel kayıtlar/listeler
(`kayitlar_27001.py` veya `ys_xlsx.py`) ayrı tablolarda verilir; `Format` sütunu
plandaki Word/Excel dağılımının tek kaynağıdır.

### 04a — Formlar (Word)

| Kod | Doküman | Format | Madde / Kontrol | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| BGYS-FR-05 | Erişim Talep ve Yetkilendirme Formu | Word | A.5.18 | İ | B→YS-FR-01 | ✓ | ✓ |
| BGYS-FR-07 | İşe Giriş / Çıkış Güvenlik Kontrol Formu | Word | A.6.5, A.5.11 | İ | B→YS-FR-01 | ✓ | ✓ |
| BGYS-FR-08 | İş Sözleşmesi Bilgi Güvenliği Eki | Word | A.6.2 | İ | B→BGYS-FR-09 | ✓ | ✓ |
| BGYS-FR-09 | Gizlilik Taahhütnamesi (NDA) | Word | A.6.6 | M (KVKK m.12/4) | ✓ | ✓ | ✓ |
| BGYS-FR-10 | Tedarikçi Güvenlik Sözleşme Eki | Word | A.5.20 | İ | B→BGYS-FR-09 | ✓ | ✓ |
| BGYS-FR-11 | Bilgi Güvenliği Olay Bildirim ve Kayıt Formu | Word | A.6.8, A.5.25 | İ | B→YS-FR-04 | ✓ | ✓ |
| YS-FR-03 | Yönetimin Gözden Geçirmesi Toplantı Formu | Word | **9.3 Z** | Z | ✓ | ✓ | ✓ |
| BGYS-FR-14 | Değişiklik Talep ve Onay Formu | Word | A.8.32 | İ | B→YS-FR-05 | ✓ | ✓ |

### 04b — Kayıtlar ve listeler (Excel)

| Kod | Doküman | Format | Madde / Kontrol | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| BGYS-LS-01 | Varlık Envanteri | Excel | A.5.9 | İ | B→BGYS-FR-03 | ✓ | ✓ |
| BGYS-LS-02 | **Uygulanabilirlik Bildirgesi (SoA)** | Excel | **6.1.3 d) Z** | Z | ✓ | ✓ | ✓ |
| BGYS-LS-03 | Yasal ve Sözleşmesel Yükümlülükler Matrisi | Excel | A.5.31 | M (KVKK, 5651, sektörel) | ✓ | ✓ | ✓ |
| YS-FR-05 | Doküman Ana Listesi | Excel | 7.5.3 | Z | ✓ | ✓ | ✓ |
| BGYS-LS-05 | Tedarikçi Envanteri ve Risk Sınıfı | Excel | A.5.19 | İ | B→BGYS-FR-03 | ✓ | ✓ |
| YS-LS-01 | İlgili Taraflar Analizi *(bkz. 00)* | Excel | 4.2 | İ | B→YS-EK-01 *(00'da sayıldı)* | ✓ *(00'da sayıldı)* | ✓ *(00'da sayıldı)* |
| YS-FR-01 | Yetkinlik ve Eğitim Matrisi | Excel | **7.2 Z** | Z | ✓ | ✓ | ✓ |
| BGYS-FR-03 | **Risk Envanteri ve Risk İşleme Planı** | Excel | **6.1.2, 6.1.3, 8.2, 8.3 Z** | Z | ✓ | ✓ | ✓ |
| BGYS-FR-04 | Bilgi Güvenliği Hedefleri ve İzleme Tablosu | Excel | **6.2, 9.1 Z** | Z | ✓ | ✓ | ✓ |
| YS-FR-02 | İç Tetkik Soru Listesi ve Bulgu Formu | Excel | 9.2 | Z | ✓ | ✓ | ✓ |
| YS-FR-04 | Düzeltici Faaliyet Formu / DÖF Takip | Excel | **10.2 Z** | Z | ✓ | ✓ | ✓ |

### SoA'nın zorunlu sütunları (6.1.3 d)

`Kontrol No | Kontrol Başlığı | Uygulanabilir mi (E/H) | Dahil etme gerekçesi |
İlgili risk no | Uygulama durumu | Uygulayan doküman | Sorumlu | Hariç tutma gerekçesi`

Dört bilgi standardın açık isteğidir: gerekli kontroller, dahil etme gerekçesi,
uygulanıp uygulanmadığı, hariç tutma gerekçesi. Bu sütunlardan biri eksikse SoA
uygun değildir. Tüm 93 kontrol listelenmelidir — hariç tutulanlar dahil.

### Risk envanterinin zorunlu sütunları

`Risk No | Varlık/Süreç | Tehdit | Açıklık | Mevcut kontroller | Olasılık | Etki |
Risk Skoru | Risk Sahibi | İşleme Seçeneği | Planlanan kontroller (Ek A ref) |
Sorumlu | Termin | Artık Risk | Risk Sahibi Onayı | Durum`

Son iki sütunu atlama: 6.1.3 f) risk sahibinin risk işleme planını onaylamasını
ve artık riski kabul etmesini açıkça ister. Onay sütunu yoksa bu kanıt yoktur.

---

## 05 — Planlar

| Kod | Doküman | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| BGYS-PN-01 | Risk İşleme Planı | Excel (`BGYS-FR-03` ile aynı dosyada sekme) | **6.1.3 e) Z** | Z | B→BGYS-FR-03 | B→BGYS-FR-03 | ✓ *(sekme/ayrı)* |
| BGYS-PN-02 | Farkındalık ve Eğitim Planı | Word + Excel | 7.3, A.6.3 | İ | B→YS-FR-01 | ✓ | ✓ |
| BGYS-PN-03 | Yıllık İç Tetkik Programı | Excel | **9.2.2 Z** | Z | ✓ | ✓ | ✓ |
| BGYS-PN-04 | İş Sürekliliği ve BİT Süreklilik Planı | Word | A.5.29, A.5.30, A.8.14 | İ | B→BGYS-PR-09 | ✓ | ✓ |
| BGYS-PN-05 | Bakım ve Test Planı | Excel | A.7.13, A.8.13 | İ | B→BGYS-FR-04 | ✓ | ✓ |
| BGYS-PN-06 | İletişim Planı | Word | 7.4 | İ | B→YS-EK-01 | ✓ | ✓ |

---

## 07 — Denetim Hazırlık

| Kod | Dosya | İçerik |
|---|---|---|
| — (yol gösterici) | Madde-Kanıt Matrisi.xlsx | Madde/kontrol → doküman → kanıt → sorumlu → durum |
| — (yol gösterici) | Öz Değerlendirme.xlsx | Her madde için uygunluk durumu ve boşluklar |
| — (yol gösterici) | Denetçi Soru Listesi.xlsx | Denetçinin soracağı sorular ve hazırlanan cevaplar |
| — | OKUBENI.md | Ne üretildi, ne eksik, `[DOLDURULACAK]` listesi, sonraki adımlar |

Denetim hazırlık dosyaları **kodsuz yol göstericidir** (K2): dosya adı yalnız
addır, kapakta "YOL GÖSTERİCİ", antette "Doküman Türü | Yol Gösterici" yazar,
Doküman Ana Listesi'ne girmez ve listenin not alanında bu açıklanır. Doküman
kontrolüne tabi değildir; denetime hazırlık süresince güncellenir.

Bu dört dosya seti "doküman yığını" olmaktan çıkarıp kullanılabilir hâle getirir.
Özellikle `OKUBENI.md`'yi asla atlama.

---

## Sayısal beklenti

Aşağıdaki sayılar yukarıdaki 69 tekil kodlu doküman satırındaki `✓` işaretlerinin
tam toplamıdır (`07 — Denetim Hazırlık` kodsuz yol göstericileri hariç; `YS-LS-01`
yalnız bir kez sayılmıştır):

| Ölçek | Word | Excel | Toplam | Not |
|---|---|---|---|---|
| Mikro (`< 20`, regüle değil) | 12 | 9 | 21 | Yalnız `Z` + geçerli `M` + `YS-EK-01` çapa (`İ` başlıkları birleştirilir) |
| KOBİ (`20–99`, regüle değil) | 45 | 13 | 58 | Yazılım geliştirme yoksa `BGYS-PR-20`/`BGYS-TL-04` düşer (56); `BGYS-PN-02` tek kalem sayılmıştır |
| Kurumsal (`≥ 100` veya regüle) | 55 | 14 | 69 | `BGYS-PN-01`, `BGYS-FR-03` içinde sekme tutulursa 68 |

Çelişki görürsen **tablolar esastır**. Mikro kademede azalma gereklilik silmekten
değil *birleştirmeden* gelir: 22 prosedür 6'ya, 15 politika 2'ye iner; tüm `İ`
başlıkları `Z`/`M` dokümanlarına veya `YS-EK-01` çapa el kitabına bağlanır.

Kullanıcı "hepsini üret" derse ve set büyükse, üretimi gruplar hâlinde yap ve
her grup sonunda kısa durum bildir. Tek seferde 50+ dosya üretip sessiz kalmak
kullanıcıyı ne olduğunu anlamadan bırakır.
