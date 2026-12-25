# ISO/IEC 42001:2023 — Üretilecek Doküman Listesi

## İçindekiler

- 00 — Kapsam ve El Kitabı
- 01 — Politikalar
- 02 — Prosedürler
- 03 — Envanterler ve Değerlendirmeler (Excel)
  - YZ Sistem Envanterinin zorunlu sütunları
  - Etki Değerlendirmesinin yapısı
- 04 — Formlar ve Planlar
- Yaşam döngüsü kontrol noktaları (YS-YZ-PN-01)
- 07 — Denetim Hazırlık
- Süreç temelli ortak dokümanlar

Doküman mimarisi eski ikili *Tam / Sade* ayrımı yerine **üç ölçek kademesine**
oturur (**Mikro**, **KOBİ**, **Kurumsal**); hesaplama kuralı, bayrak tanımları ve
mikro sadeleştirme ilkeleri için `references/olcek-ve-bayraklar.md` dosyasını esas al.
Kademe `scripts/hafiza.py` içindeki `olcek_hesapla()` işleviyle belirlenir (`mikro`:
`< 20` çalışan, regüle değil, çok tehlikeli değil; `kobi`: `20–99` çalışan, regüle
değil, çok tehlikeli değil; `kurumsal`: `≥ 100` çalışan veya regüle sektör veya çok
tehlikeli sınıf). 42001'de ölçeğe ek olarak kuruluşun **YZ rolü** (yalnız müşteri vs.
üretici/sağlayıcı) geliştirme ve müşteri bilgilendirme dokümanlarının uygulanabilirliğini
belirler.

**Bayraklar (`olcek-ve-bayraklar.md` §2):**
- `Z` — **Standart zorunlu:** ISO/IEC 42001:2023'ün açıkça muhafaza edilmesini veya saklanmasını istediği doküman/kayıt.
- `M` — **Mevzuat zorunlu:** 6698 sayılı KVKK, AB YZ Yasası veya sektörel düzenlemeler kapsamındaki uyum/bildirim dokümanları; kısa dayanak parantezde verilir.
- `İ` — **İyi uygulama:** Ayrı belge zorunluluğu olmayan destekleyici doküman; mikro ölçekte ilgili `Z` dokümanına veya El Kitabına birleştirilir ya da rol/kapsam gereği yoksa üretilmez.

**Kademe hücreleri:** `✓` ayrı kontrollü doküman olarak üretilir · `B→<KOD>` belirtilen dokümanın alt bölümü/sekmesi olarak birleştirilir · `–` bu kademede üretilmez.

**Kodlama (`references/ideal-sablon.md` §4):** Madde 4–10'daki ortak Annex SL
dokümanları tek standartlı kurulumda bile **`YS-`** ön ekiyle kodlanır; ISO/IEC
42001'e özgü YZ politikaları, etki değerlendirmesi, yaşam döngüsü prosedürleri,
envanter ve formlar **`YS-YZ-`** ön ekini korur.

---

## 00 — Kapsam ve El Kitabı

| Kod | Doküman | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-EK-01 | YZYS El Kitabı | PowerPoint | 4.4 | İ | ✓ *(§3.1 çapa)* | ✓ | ✓ |
| YS-YZ-PL-00 | YZYS Kapsam Dokümanı | Word | **4.3 Z** | Z | ✓ | ✓ | ✓ |
| YS-YZ-FR-01 | Bağlam Analizi ve YZ Rol Tanımı | Word | 4.1 | İ | B→YS-EK-01 | ✓ | ✓ |
| YS-LS-01 | İlgili Taraflar ve Etkilenen Gruplar Analizi | Excel | 4.2 | İ | B→YS-EK-01 | ✓ | ✓ |

Bağlam analizinde **kuruluşun YZ rolü** (sağlayıcı/üretici/müşteri/ortak) sistem
bazında tanımlanmalı. İlgili taraflar listesinde **kararın muhatabı olan kişiler**
mutlaka yer almalı — 42001'in ayırt edici beklentisi budur.

---

## 01 — Politikalar

| Kod | Doküman | Format | Madde / Kontrol | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-YZ-PL-01 | **YZ Politikası** | Word | **5.2 Z**, A.2.2–A.2.4 | Z | ✓ | ✓ | ✓ |
| YS-YZ-PL-02 | Sorumlu YZ Geliştirme İlkeleri ve Hedefleri | Word | A.6.1.2 | İ | – *(geliştirici ise B→YS-YZ-PL-01)* | ✓ *(geliştirici ise)* | ✓ |
| YS-YZ-PL-03 | Sorumlu YZ Kullanım Politikası | Word | A.9.2, A.9.3 | İ | B→YS-YZ-PL-01 | ✓ | ✓ |
| YS-YZ-PL-04 | YZ Veri Yönetişimi Politikası | Word | A.7.2 | İ | B→YS-YZ-PL-01 | B→YS-YZ-PL-01 | ✓ |
| YS-YZ-LS-08 | Politika Uyum Matrisi (diğer kurumsal politikalarla) | Excel | **A.2.3** | İ | B→YS-YZ-LS-10 | ✓ | ✓ |

Politika uyum matrisi küçük ama yüksek getirili bir çıktı: bilgi güvenliği,
KVKK, kalite ve etik politikalarıyla çelişki taramasını görünür kılar (A.2.3).

---

## 02 — Prosedürler

| Kod | Doküman | Format | Madde / Kontrol | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-PR-01 | Risk Yönetimi Prosedürü (ortak çerçeve) | Word | **6.1.1, 6.1.2, 6.1.3 Z** | Z | ✓ | ✓ | ✓ |
| YS-YZ-PR-17 | YZ Risk Değerlendirme Yöntemi | Word | **6.1.2, 6.1.3 Z** | Z | B→YS-PR-01 *(birden çok standart varsa ✓)* | B→YS-PR-01 *(birden çok standart varsa ✓)* | B→YS-PR-01 *(birden çok standart varsa ✓)* |
| YS-YZ-PR-02 | **YZ Sistemi Etki Değerlendirme Prosedürü** | Word | **6.1.4, 8.4 Z**, A.5.2 | Z | ✓ | ✓ | ✓ |
| YS-YZ-PR-03 | Sorumlu Tasarım ve Geliştirme Prosedürü | Word | A.6.1.3, A.6.2.2, A.6.2.3 | İ | – *(geliştirici ise B→YS-EK-01)* | ✓ *(geliştirici ise)* | ✓ |
| YS-YZ-PR-04 | Doğrulama ve Geçerleme (V&V) Prosedürü | Word | A.6.2.4 | İ | – *(geliştirici ise B→YS-EK-01)* | ✓ *(geliştirici ise)* | ✓ |
| YS-YZ-PR-05 | Devreye Alma Prosedürü | Word | A.6.2.5 | İ | B→YS-EK-01 | B→YS-PR-02 | ✓ |
| YS-YZ-PR-06 | İşletim, İzleme ve Olay Günlüğü Prosedürü | Word | A.6.2.6, A.6.2.8 | İ | B→YS-EK-01 | ✓ | ✓ |
| YS-YZ-PR-07 | Veri Yönetişimi Prosedürü | Word | **A.7.2–A.7.6** | İ | B→YS-PR-05 | ✓ | ✓ |
| YS-YZ-PR-08 | Şeffaflık ve Raporlama Prosedürü | Word | A.8.3, A.8.5 | İ | B→YS-EK-01 | B→YS-YZ-PR-10 | ✓ |
| YS-YZ-PR-09 | Endişe Bildirim Prosedürü | Word | **A.3.3** | İ | B→YS-PR-09 | ✓ | ✓ |
| YS-YZ-PR-10 | YZ Olay Yönetimi Prosedürü | Word | A.8.4 | İ | B→YS-PR-09 | ✓ | ✓ |
| YS-YZ-PR-11 | Sorumlu Kullanım ve İnsan Gözetimi Prosedürü | Word | A.9.2 | İ | B→YS-YZ-PR-02 | ✓ | ✓ |
| YS-YZ-PR-12 | Üçüncü Taraf ve Model Sağlayıcı Yönetimi Prosedürü | Word | **A.10.2–A.10.4** | İ | B→YS-PR-01 | ✓ | ✓ |
| YS-PR-02 | Değişiklik Yönetimi Prosedürü (**altı unsur**) | Word | 6.3, 8.1 | İ | B→YS-EK-01 | ✓ | ✓ |
| YS-PR-05 | Doküman ve Kayıt Kontrol Prosedürü | Word | **7.5 Z** | Z | ✓ | ✓ | ✓ |
| YS-PR-07 | İç Tetkik ve YGG Prosedürü | Word | **9.2, 9.3 Z** | Z | ✓ | ✓ | ✓ |
| YS-PR-09 | Uygunsuzluk ve Düzeltici Faaliyet Prosedürü | Word | **10.2 Z** | Z | ✓ | ✓ | ✓ |

A.3.3 endişe bildirimi (raising concerns) 42001'e özgüdür: çalışanların bir YZ
sistemiyle ilgili kaygılarını misilleme korkusu olmadan bildirebileceği bir kanal
gerekir. Küçük bir prosedür ama denetçi bunu sorar; mikro ölçekte `YS-PR-09`
içinde ayrı bir bölüm olarak kurulabilir.

---

## 03 — Envanterler ve Değerlendirmeler (Excel)

| Kod | Doküman | Madde / Kontrol | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|
| YS-YZ-LS-04 | **YZ Sistem Envanteri** (ikinci sayfa: Sistem Bileşenleri) | 4.3, 8.1, A.4.2, A.4.4, A.4.5 | Z | ✓ | ✓ | ✓ |
| YS-YZ-FR-03 | **YZ Risk Envanteri ve Risk İşleme Planı** | **6.1.2, 6.1.3, 8.2, 8.3 Z** | Z | ✓ | ✓ | ✓ |
| YS-YZ-LS-01 | **Uygulanabilirlik Bildirgesi (SoA)** | **6.1.3 Z** | Z | ✓ | ✓ | ✓ |
| YS-YZ-FR-04 | **YZ Sistemi Etki Değerlendirmesi** | **6.1.4, 8.4 Z** | Z | ✓ | ✓ | ✓ |
| YS-YZ-LS-03 | Veri Kaynakları ve Köken Envanteri | **A.4.3, A.7.3, A.7.5** | İ | B→YS-YZ-LS-04 | ✓ | ✓ |
| YS-YZ-LS-02 | YZ Kaynak Envanteri (Sistem Bileşenleri sayfasının büyük ölçekteki ayrı dosyası) | A.4.2, A.4.4, A.4.5 | İ | B→YS-YZ-LS-04 | B→YS-YZ-LS-04 | ✓ |
| YS-YZ-LS-06 | Üçüncü Taraf ve Model Sağlayıcı Envanteri | A.10.3 | İ | B→YS-YZ-LS-04 | ✓ | ✓ |
| YS-FR-01 | Yetkinlik ve Eğitim Matrisi | **7.2 Z**, A.4.6 | Z | ✓ | ✓ | ✓ |
| YS-FR-05 | Doküman Ana Listesi | 7.5.3 | Z | ✓ | ✓ | ✓ |
| YS-YZ-LS-10 | **Yasal Uyum ve Yükümlülük Matrisi** | 4.1, 4.2, A.2.3, A.10.2 | M (KVKK / AB YZ Yasası) | ✓ | ✓ | ✓ |
| YS-LS-02 | Rol ve Sorumluluk (RACI) Matrisi | 5.3, A.3.2 | İ | B→YS-EK-01 | ✓ | ✓ |

`YS-YZ-LS-10` yasal yükümlülükleri 42001 dokümanlarından **ayrı** izler. Yapısı,
doldurma kuralları ve "uydurma yasak" listesi için `mevzuat-kesisimi.md` §4.
Bu matris bir hukuki görüş değildir; her satırın hukuk birimince doğrulanması
gerekir ve matriste bunun için ayrı bir sütun bulunur.

### YZ Sistem Envanterinin zorunlu sütunları

```
YZ No | Süreç No | İF No | VG No | Sistem Adı | Sağlayıcı | Kuruluşun YZ Rolü (sağlayıcı/üretici/
müşteri/ortak) | Önemli Değişiklik Yapıldı mı? | Model Tipi | Teknik Yaklaşım |
Uygulama Alanı | Amaçlanan Kullanım | Öngörülebilir Amaç Dışı Kullanım |
Yasak Kullanım | Kullanıcı Grubu | Etkilenen Kişi Grubu | Karar Özerkliği
(destekleyici/tamamlayıcı/otonom) | İşlenen Veri Tipleri | Kişisel Veri |
Yaşam Döngüsü Aşaması | Sistem Sahibi | Teknik Sahip |
Kritiklik | Risk Kaydı No | ED No | Risk Görülmedi Gerekçesi | AB Bağlantısı |
AB YZ Yasası Rolü | AB YZ Yasası Risk Seviyesi | Yasal Uyum Matrisi Ref |
Devreye Alma | Son Gözden Geçirme | Eklenti Kaydı No | Durum
```

**Etkilenen kişi grubu** ile **kullanıcı grubu** ayrı sütunlardır. İşe alım
eleme modelinde kullanıcı İK uzmanı, etkilenen adaydır. Bu ayrımı yapmayan
envanter etki değerlendirmesini besleyemez.

**Üç ayrı sütun gerektiren üç ayrı kavram:**

| Sütun | Ne sorar | Neden ayrı |
|---|---|---|
| Amaçlanan kullanım | Sistem ne için tasarlandı? | A.9.4'ün birinci yarısı |
| **Öngörülebilir amaç dışı kullanım** | Kullanıcı yanlışlıkla veya kaçınılmaz olarak ne yapar? | A.5.3 bunu açıkça ister; "yasak" değil, "beklenen sapma" |
| Yasak kullanım | Ne açıkça yasaklanmıştır? | Politika ve yaptırım tarafı |

**AB YZ Yasası sütunları `[DOLDURULACAK]` bırakılır.** Skill sınıflandırma
yapmaz; sütunu açar ve hukuk birimine devreder — gerekçesi
`mevzuat-kesisimi.md` §3'te.

**"Önemli değişiklik yapıldı mı?" sütunu.** Üçüncü taraf bir modelin kendi
verisiyle ince ayarlanması, amaçlanan kullanımının değiştirilmesi veya kendi
markası altında sunulması kuruluşun rolünü değiştirebilir ve hariç tutulmuş
kontrolleri geri getirebilir. Bu sütun o eşiği görünür kılar.

### Etki Değerlendirmesinin yapısı
Sekiz bölümlü; ayrıntı `etki-degerlendirmesi.md` §3. Excel'de her YZ sistemi
bir satır + ayrıntılı Word raporu şeklinde ikili yapı en kullanışlısıdır.

---

## 04 — Formlar ve Planlar

| Kod | Doküman | Format | Madde / Kontrol | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-FR-04 | Uygunsuzluk ve Düzeltici Faaliyet Takip Formu | Excel | **10.2 Z** | Z | ✓ | ✓ | ✓ |
| YS-FR-03 | Yönetimin Gözden Geçirmesi Formu | Word | **9.3 Z** | Z | ✓ | ✓ | ✓ |
| YS-YZ-FR-07 | **Teknik Dokümantasyon / Model Kartı** | Word | **A.6.2.7** | İ | – *(geliştirici ise B→YS-EK-01)* | ✓ *(geliştirici ise)* | ✓ |
| YS-YZ-FR-08 | Veri Kalitesi Değerlendirme Formu | Excel | **A.7.4** | İ | B→YS-YZ-LS-04 | B→YS-YZ-LS-03 | ✓ |
| YS-YZ-FR-09 | Kullanıcı Dokümantasyonu ve Sınırlılıklar Beyanı | Word | **A.8.2** | İ | B→YS-EK-01 | ✓ | ✓ |
| YS-YZ-FR-10 | Amaçlanan Kullanım Beyanı | Word | **A.9.4** | İ | B→YS-EK-01 | ✓ | ✓ |
| YS-YZ-FR-11 | Müşteri Bilgilendirme ve Yükümlülük Formu | Word | A.10.4 | İ | – *(sağlayıcı ise B→YS-EK-01)* | ✓ *(sağlayıcı ise)* | ✓ |
| YS-YZ-FR-12 | YZ Olay Kayıt Formu | Excel | A.8.4 | İ | B→YS-FR-04 | ✓ | ✓ |
| YS-YZ-FR-13 | Endişe Bildirim Kayıt Formu | Excel | A.3.3 | İ | B→YS-FR-04 | ✓ | ✓ |
| YS-FR-02 | İç Tetkik Soru Listesi ve Bulgu Formu | Excel | 9.2 | Z | ✓ | ✓ | ✓ |
| YS-YZ-PN-01 | Yaşam Döngüsü Yönetim Planı | Word | 8.1, A.6 | İ | B→YS-EK-01 | ✓ | ✓ |
| YS-YZ-PN-02 | Farkındalık ve Eğitim Planı | Word + Excel | 7.3, A.4.6 | İ | B→YS-FR-01 | ✓ | ✓ |
| YS-YZ-PN-03 | Yıllık İç Tetkik Programı | Excel | **9.2 Z** | Z | ✓ | ✓ | ✓ |
| YS-YZ-PN-04 | İletişim Planı | Word | 7.4, A.8.5 | İ | B→YS-EK-01 | B→YS-EK-01 | ✓ |

**Model kartı (YS-YZ-FR-07)** A.6.2.7'yi karşılamanın en temiz yoludur. İçermesi
gerekenler: model amacı ve kapsamı, eğitim verisi tanımı, performans metrikleri
ve ölçüm koşulları, bilinen sınırlılıklar, uygun olmayan kullanımlar, adillik
değerlendirmesi, sürüm ve tarih, iletişim noktası.

A.6.2.7 teknik dokümantasyonun **her ilgili taraf kategorisi için ayrı**
belirlenmesini ve o tarafın ihtiyacına uygun formatta sunulmasını ister. Tek bir
model kartı üç farklı muhataba (son kullanıcı · kurumsal müşteri · denetim
otoritesi) aynı anda hitap etmeyebilir. Pratik çözüm: tek kaynak model kartı +
muhatap bazlı özet çıkarımlar; hangi muhataba hangi sürümün verildiği `YS-YZ-FR-07`'nin
dağıtım tablosunda izlenir.

---

## Yaşam döngüsü kontrol noktaları (YS-YZ-PN-01)

Yaşam Döngüsü Yönetim Planı, A.6.2 kontrollerini bir zaman eksenine oturtur.
Yedi kontrol noktası, yedi Ek A kontrolüyle birebir eşleşir — plan bu iskelet
üzerine kurulursa A.6.2'nin tamamı tek dokümanda izlenebilir hâle gelir:

| # | Kontrol noktası | Çıktı | Ek A | Kapı kriteri |
|---|---|---|---|---|
| 1 | Gereksinim ve şartname | Gereksinim dokümanı, kabul kriterleri | A.6.2.2 | Amaçlanan kullanım ve veri gereksinimi yazılı mı? |
| 2 | Tasarım ve geliştirme dokümantasyonu | Mimari, model seçim gerekçesi | A.6.2.3 | Tasarım tercihleri gerekçelendirilmiş mi? |
| 3 | Doğrulama ve geçerleme (TEVV) | Test planı, sonuçlar, yanlılık testi | A.6.2.4 | Yayın kriterleri karşılandı mı? Test verisi temsil edici mi? |
| 4 | Devreye alma | Devreye alma planı, onaylar | A.6.2.5 | Onaylar alındı mı, geri alma planı hazır mı? |
| 5 | İşletim ve izleme | İzleme metrikleri, uyarılar, onarım/güncelleme kayıtları | A.6.2.6 | Kayma ve adillik eşikleri tanımlı ve izleniyor mu? |
| 6 | Teknik dokümantasyon | Model/sistem kartı, muhatap bazlı sürümler | A.6.2.7 | Her ilgili taraf kategorisi karşılandı mı? |
| 7 | Olay günlükleri | Log tasarımı, saklama, koruma | A.6.2.8 | Performans aralığı dışı çalışma tespit edilebiliyor mu? |

**Etki değerlendirmesi bu eksene 1. noktada girer, 5. noktada güncellenir.**
Devreye alındıktan sonra yapılan etki değerlendirmesi 6.1.4'ün amacını
karşılamaz — A.5.2 değerlendirmenin "yaşam döngüsü boyunca" yapılmasını ister
ve denetçi ilk değerlendirmenin tarihini devreye alma tarihiyle karşılaştırır.

Kuruluş yalnızca **müşteri** rolündeyse 1–3 noktaları tedarikçi tarafında
gerçekleşir; bu durumda kuruluşun kontrol noktası "tedarikçinin bu adımları
yaptığını doğrulama"ya dönüşür (A.10.3) ve plan buna göre kısalır — ama
silinmez.

---

## 07 — Denetim Hazırlık

| Dosya | İçerik |
|---|---|
| `Madde-Kanit-Matrisi.xlsx` | Madde/kontrol → doküman → kanıt → sorumlu → durum |
| `Cift-Zincir-Kontrolu.xlsx` | Her YZ sistemi için risk + etki zincirinin kapalılığı |
| `Denetim-Soru-Bankasi.xlsx` | **208 denetçi sorusu** — belgelendirme kuruluşu kontrol listesinden; E/H/UD + kanıt + sorumlu + bulgu sütunlu |
| `Oz-Degerlendirme.xlsx` | Madde ve kontrol bazlı uygunluk özeti (soru bankasından türetilir) |
| `OKUBENI.md` | Ne üretildi, ne eksik, sonraki adımlar |

`Denetim-Soru-Bankasi.xlsx`, `assets/denetim_sorulari_42001.json` dosyasından
`scripts/kayitlar_42001.py --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --cikti <set_klasoru>/07_Denetim_Hazirlik --hangi soru_bankasi` komutuyla üretilir. Bu dosya iki işi
birden görür: **iç tetkik soru listesi** (9.2) ve **belgelendirme öncesi öz
değerlendirme**. Kuruluş bunu doldurduğunda hem 9.2 kanıtı üretmiş hem de
denetimde nerede zorlanacağını önceden görmüş olur.

`Cift-Zincir-Kontrolu.xlsx` bu standarda özgüdür: envanterdeki her sistemin hem
risk hem etki zincirinin tamamlandığını gösterir. Denetçinin yapacağı testtir.

---

## Süreç temelli ortak dokümanlar

Bu dört kalem her kademede üretilir; kaynakları süreç dosyaları ve profildir (`references/surec-temelli-yapi.md`).

| Kod | Doküman | Format | Madde | Üretim |
|---|---|---|---|---|
| YS-SK-NN | Süreç Kartı *(süreç başına bir kart)* | Word | 4.4, 8.1 | `render.py --surec` |
| YS-FR-06 | Hedef ve KPI Takibi (`hedef`) | Excel | **6.2, 9.1 Z** | `kpi_takip.py` |
| YS-LS-03 | Madde Karşılama Matrisi | Excel | 4–10, Ek A | `madde_matrisi.py` |
| YS-SN-01 | Kontroller Eki | PowerPoint | Ek A | `ys_pptx.py` |

Liste tamamdır, sayı hedefi yoktur: plan, firmanın bütün süreçlerini ve standardın bütün
madde ve kontrollerini karşıladığında yeterlidir. Koşulu gerçekleşmeyen satır plana girmez.
Yukarıdaki tablolardan seçilen satırları ve bu dört kalemi `00_HAFIZA/proje_profili.json`
`dokumanlar` listesine birebir yaz; eksik karşılığı K2 kapısı gösterir.

- Kuruluş yalnız YZ **müşterisi** ise geliştirme prosedürleri (`YS-YZ-PR-03`, `YS-YZ-PR-04`) ve ilgili
  Ek A.6 kontrolleri hariç tutulabilir; gerekçesi Uygulanabilirlik Bildirgesi'ne (`YS-YZ-LS-01`) yazılır.
