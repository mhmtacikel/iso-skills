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
- 3. Sayısal beklenti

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
**`YS-`** ön ekiyle, 27701'e özgü gizlilik dokümanları **`KVYS-`** ön ekiyle
kodlanır.

### 00 — Kapsam ve çerçeve

| Kod | Doküman | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal | Not |
|---|---|---|---|---|---|---|---|---|
| KVYS-PL-00 | KVYS Kapsam Dokümanı (BGYS kapsamına atıflı) | Word | **5.2.3 Z** | Z | ✓ | ✓ | ✓ | BGYS kapsamını aşamaz |
| YS-EK-01 | KVYS El Kitabı / BGYS El Kitabı Eki | Word | 5.2.4 | İ | ✓ *(§3.1 çapa)* | ✓ | ✓ | Mevcut BGYS el kitabına ek bölüm de olabilir; mikroda birleşen `İ` prosedürleri taşır |
| KVYS-FR-00 | Rol Belirleme Beyanı (sorumlu/işleyen) | Word | **5.2.1** | Z | ✓ | ✓ | ✓ | Faaliyet bazında rol |
| YS-LS-01 | İlgili Taraflar Analizi (ilgili kişi dahil) | Excel | 5.2.2 | İ | B→YS-EK-01 | ✓ | ✓ | Ortak ilgili taraf listesine ilgili kişi eklenir |

### 01 — Politikalar

| Kod | Doküman | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| KVYS-PL-01 | Kişisel Veri Koruma / Gizlilik Politikası | Word | **5.3.2 Z** | Z | ✓ | ✓ | ✓ |
| KVYS-PL-02 | Veri İşleyen Politikası *(işleyen rolü varsa)* | Word | 8.2 | İ | B→KVYS-PL-01 *(işleyen ise)* | ✓ *(işleyen ise)* | ✓ *(işleyen ise)* |
| KVYS-PL-09 | Kişisel Veri Saklama ve İmha Politikası | Word | 7.4.7–7.4.8 | M (KVKK m.7, İmha Yön.) | ✓ | ✓ | ✓ |

BGYS'nin bilgi güvenliği politikası kişisel veri koruma taahhüdünü içerecek
şekilde **revize edilmeli** (5.3.2) — ayrı politika yazmak yetmez, mevcut
politikanın revizyonu da gerekir. Bu, denetimde sıkça atlanan bir noktadır.

### 02 — Prosedürler

| Kod | Doküman | Format | Kontrol | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| KVYS-PR-01 | Kişisel Veri İşleme Envanteri Yönetim Prosedürü | Word | 7.2.8 / 8.2.6 | İ | B→YS-EK-01 | ✓ | ✓ |
| KVYS-PR-02 | Rıza Yönetimi Prosedürü | Word | 7.2.3, 7.2.4, 7.3.4 | M (KVKK m.5/1) | ✓ *(sorumlu ise)* | ✓ *(sorumlu ise)* | ✓ *(sorumlu ise)* |
| KVYS-PR-03 | Gizlilik Etki Değerlendirme (DPIA) Prosedürü | Word | **7.2.5** | Z | ✓ | ✓ | ✓ |
| KVYS-PR-04 | İlgili Kişi Başvuru Prosedürü | Word | 7.3.1–7.3.9 | M (KVKK m.13) | ✓ | ✓ | ✓ |
| KVYS-PR-05 | Veri Kalitesi Prosedürü | Word | 7.4.3 | İ | B→YS-EK-01 | B→KVYS-PR-01 | ✓ |
| KVYS-PR-06 | Saklama ve İmha Prosedürü | Word | 7.4.5–7.4.8 / 8.4.1 | M (KVKK İmha Yön.) | ✓ | ✓ | ✓ |
| KVYS-PR-07 | Kişisel Veri Aktarım Prosedürü | Word | 7.4.9, 7.5.x / 8.4.3, 8.5.x | M (KVKK m.8–9) | ✓ | ✓ | ✓ |
| KVYS-PR-08 | Talimat Değerlendirme Prosedürü *(işleyen)* | Word | 8.2.4 | İ | B→YS-EK-01 *(işleyen ise)* | ✓ *(işleyen ise)* | ✓ *(işleyen ise)* |
| KVYS-PR-09 | Sözleşme Sonu İade/İmha Prosedürü *(işleyen)* | Word | 8.4.2 | İ | B→KVYS-PR-06 *(işleyen ise)* | ✓ *(işleyen ise)* | ✓ *(işleyen ise)* |
| KVYS-PR-10 | Yasal Talep ve İfşa Prosedürü *(işleyen)* | Word | 8.5.4–8.5.5 | İ | B→KVYS-PR-07 *(işleyen ise)* | ✓ *(işleyen ise)* | ✓ *(işleyen ise)* |
| KVYS-PR-11 | Alt Yüklenici Yönetimi Prosedürü *(işleyen)* | Word | 8.5.6–8.5.8 | İ | B→YS-EK-01 *(işleyen ise)* | ✓ *(işleyen ise)* | ✓ *(işleyen ise)* |
| KVYS-PR-13 | Veri İhlali Yönetim Prosedürü | Word | Madde 6 (ihlal yönetimi eklemesi) | M (KVKK m.12/5) | ✓ | ✓ | ✓ |

Doküman kontrol (`YS-PR-05`), iç tetkik (`YS-PR-07`), YGG (`YS-PR-08`), DÖF
(`YS-PR-09`) ve yetkinlik (`YS-FR-01`) ortak `YS-` / BGYS setinden gelir;
yeniden yazma, kişisel veri boyutunu ekleyecek şekilde revize et.

### 03 — Envanterler ve kayıtlar (Excel)

| Kod | Doküman | Kontrol | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|
| KVYS-LS-01 | **Kişisel Veri İşleme Envanteri** (VERBİS hizalı) | **7.2.8 / 8.2.6 Z** | Z | ✓ | ✓ | ✓ |
| KVYS-LS-02 | **Saklama ve İmha Tablosu** (`KVYS-PL-09`'un veri tablosu) | 7.4.7–7.4.8 | M (KVKK m.7, İmha Yön.) | ✓ | ✓ | ✓ |
| KVYS-LS-11 | **Uygulanabilirlik Bildirgesi (KVYS eki)** | 27001 6.1.3 d) uzantısı | Z | ✓ | ✓ | ✓ |
| KVYS-LS-03 | KVKK / Mevzuat Uyum Matrisi | Madde 6 uygunluk | M (6698 KVKK) | ✓ | ✓ | ✓ |
| KVYS-LS-04 | Yurt Dışı Aktarım Envanteri | 7.5.x / 8.5.x | M (KVKK m.9) | ✓ | ✓ | ✓ |
| KVYS-LS-05 | Rıza Kayıt Defteri | 7.2.4 | M (KVKK m.5/1) | ✓ *(sorumlu ise)* | ✓ *(sorumlu ise)* | ✓ *(sorumlu ise)* |
| KVYS-LS-06 | İlgili Kişi Başvuru Kayıt Defteri | 7.3.9 | M (KVKK m.13) | ✓ | ✓ | ✓ |
| KVYS-LS-07 | İfşa / Paylaşım Kayıt Defteri | 7.5.4 / 8.5.3 | İ | B→KVYS-LS-04 | ✓ | ✓ |
| KVYS-LS-08 | Veri İşleyen İşleme Kayıtları *(işleyen)* | 8.2.6 | Z | ✓ *(işleyen ise)* | ✓ *(işleyen ise)* | ✓ *(işleyen ise)* |
| KVYS-LS-09 | Alt Yüklenici Envanteri *(işleyen)* | 8.5.6 | İ | B→KVYS-LS-08 *(işleyen ise)* | ✓ *(işleyen ise)* | ✓ *(işleyen ise)* |
| KVYS-LS-10 | Veri İhlali Kayıt Defteri | Madde 6 | M (KVKK m.12/5) | ✓ | ✓ | ✓ |
| KVYS-FR-10 | Otomatik Karar Envanteri | 7.3.10 | İ | – *(varsa B→KVYS-LS-01)* | ✓ *(varsa)* | ✓ *(varsa)* |

**SoA notu (2019):** Kuruluşun mevcut BGYS SoA'sı 27001 Ek A'nın 93 kontrolünü
içerir. 27701 için buna Ek A (31) ve/veya Ek B (18) kontrolleri **eklenir**.
İki ayrı SoA yerine tek SoA'nın genişletilmesi tercih edilir; kaynak sütunu
(27001 / 27701) ekleyerek ayır.

### 04 — Formlar

| Kod | Doküman | Format | Kontrol | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| KVYS-FR-01 | Aydınlatma Metinleri (gruplara göre ayrı) | Word | 7.3.2–7.3.3 | M (KVKK m.10) | ✓ | ✓ | ✓ |
| KVYS-FR-02 | Açık Rıza Metni | Word | 7.2.4 | M (KVKK m.5/1) | ✓ *(sorumlu ise)* | ✓ *(sorumlu ise)* | ✓ *(sorumlu ise)* |
| KVYS-FR-03 | Gizlilik Etki Değerlendirme (DPIA) Formu | Word + Excel | 7.2.5 | Z | ✓ | ✓ | ✓ |
| KVYS-FR-08 | Veri İşleyen Sözleşme Eki | Word | 7.2.6 | M (KVKK m.12/2) | ✓ | ✓ | ✓ |
| KVYS-FR-09 | Ortak Veri Sorumlusu Mutabakatı | Word | 7.2.7 | İ | – *(varsa B→KVYS-FR-08)* | ✓ *(varsa)* | ✓ *(varsa)* |
| KVYS-FR-11 | Veri İşleyen Hizmet Sözleşmesi *(işleyen)* | Word | 8.2.1 | İ | B→KVYS-FR-08 *(işleyen ise)* | ✓ *(işleyen ise)* | ✓ *(işleyen ise)* |
| KVYS-FR-12 | Müşteri Bilgilendirme Formu *(işleyen)* | Word | 8.2.5 | İ | B→YS-EK-01 *(işleyen ise)* | ✓ *(işleyen ise)* | ✓ *(işleyen ise)* |
| KVYS-FR-13 | Gizlilik Taahhütnamesi | Word | Madde 6 (İK) | M (KVKK m.12/4) | ✓ | ✓ | ✓ |
| KVYS-FR-14 | Veri İhlali Bildirim Formu (iç + Kurul) | Word | Madde 6 | M (KVKK m.12/5) | ✓ | ✓ | ✓ |

### 07 — Denetim hazırlık

| Kod | Dosya | İçerik |
|---|---|---|
| — (yol gösterici) | Kontrol-Kanıt Matrisi | Kontrol → doküman → kanıt → sorumlu → durum |
| — (yol gösterici) | Öz Değerlendirme | Madde ve kontrol bazlı uygunluk |
| — (yol gösterici) | Envanter Zincir Kontrolü | Faaliyet → hukuki sebep → saklama → aydınlatma → DPIA |
| — | OKUBENI.md | Ne üretildi, ne eksik, sonraki adımlar |

---

## 3. Sayısal beklenti

Aşağıdaki sayılar 2019 sürümündeki 40 tekil kodlu doküman satırı içindir (her iki
rol kapsamda; `KVYS-FR-03` çift formatlı olup tek kalem sayılmıştır;
`07 — Denetim hazırlık` yol göstericileri hariç):

| Ölçek | Word | Excel | Toplam | Rol notu |
|---|---|---|---|---|
| Mikro (`< 20`, regüle değil) | 17 | 9 | 26 | Yalnız `Z` + geçerli `M` + `YS-EK-01` çapa; yalnız sorumlu ise 25, yalnız işleyen ise 23 |
| KOBİ (`20–99`, regüle değil) | 26 | 13 | 39 | Koşullu belgeler (`KVYS-FR-09`, `KVYS-FR-10`) yoksa 37 |
| Kurumsal (`≥ 100` veya regüle) | 27 | 13 | 40 | Her iki rol tam set |

BGYS ve ortak `YS-` dokümanları bu sayıya dahil değildir; 2019'da onlar zaten var
kabul edilir. Var olmayan BGYS dokümanına atıf verme — 27001 seti yoksa kullanıcıya
söyle.
