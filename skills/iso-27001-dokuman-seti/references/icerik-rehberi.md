# İçerik Rehberi — Kalite Çıtası ve Örnek Metinler

## İçindekiler

- 1. Kapsam beyanı
- 2. Politika ilkesi
- 3. Sorumluluk tanımı
- 4. Prosedür süreç tablosu
- 5. Risk kaydı
- 6. SoA gerekçesi
- 7. Hedef
- 8. `[DOLDURULACAK]` kullanımı
- 9. Ton kontrolü

Bu dosya "nasıl yazılacağını" örnekle gösterir. Doküman iskeletleri
`ideal-sablon.md` §3'te ve `scripts/iskeletler.json`'da; burada **metnin kendisi** var.

Kural şu: her örneğin bir zayıf, bir güçlü sürümü verilmiştir. Zayıf sürümler
gerçek denetimlerde bulgu almış kalıplardır — tanıyıp kaçınman için buradalar.

---

## 1. Kapsam beyanı

**Zayıf:**
> Şirketimizin tüm faaliyetleri BGYS kapsamındadır.

Neden bulgu alır: hangi tüzel kişilik, hangi lokasyon, hangi faaliyet belirsiz.
Sertifikaya bu cümle yazılamaz. 4.3 c) arayüz ve bağımlılıklar yok.

**Güçlü:**
> Bu bilgi güvenliği yönetim sistemi, ACME Yazılım A.Ş.'nin İstanbul Ataşehir
> (Merkez Ofis, Barbaros Mah. …) ve Ankara Teknokent (Ar-Ge Ofisi, …)
> lokasyonlarında yürüttüğü bulut tabanlı insan kaynakları yazılımı (ACME HRM)
> hizmetinin geliştirilmesi, işletilmesi, müşteri desteği ve bu faaliyetleri
> destekleyen bilgi teknolojileri, insan kaynakları ve satın alma süreçlerini
> kapsar.
>
> **Kapsam dışı:** İzmir Satış Ofisi, yalnızca satış öncesi görüşme yürüttüğü ve
> müşteri üretim verisine erişimi bulunmadığı için kapsam dışında tutulmuştur.
>
> **Arayüzler ve bağımlılıklar (4.3 c):** Üretim altyapısı AWS eu-central-1
> bölgesinde barındırılmakta olup fiziksel ve altyapı katmanı güvenliği
> paylaşılan sorumluluk modeli çerçevesinde AWS tarafından sağlanmaktadır;
> ilgili kontroller YS-BG-PL-06 ve tedarikçi değerlendirmesiyle yönetilir.
> Bordro işlemleri XYZ Mali Müşavirlik tarafından yürütülmekte olup veri
> aktarımı YS-BG-PR-11 kapsamındadır.
>
> Uygulanabilirlik Beyanı YS-LS-03 Rev. 01 geçerlidir.

---

## 2. Politika ilkesi

**Zayıf:**
> Bilgilerimizin gizliliği, bütünlüğü ve erişilebilirliği önemlidir ve korunur.

Neden bulgu alır: taahhüt değil temenni. Kim, neye göre, hangi sonuçla?

**Güçlü:**
> Bilgi varlıklarımız YS-BG-PL-04 uyarınca dört seviyede sınıflandırılır ve her
> seviye için tanımlı asgari koruma önlemleri uygulanır. Sınıflandırma
> yapılmamış bilgi "İç Kullanım" kabul edilir. Bu ilkeye uyum, altı ayda bir
> yapılan uyum gözden geçirmesiyle (YS-BG-PR-13) ölçülür ve sonuçları Yönetimin
> Gözden Geçirmesi'ne girdi oluşturur.

---

## 3. Sorumluluk tanımı

**Zayıf:**
> Yedekleme düzenli olarak yapılır.

Üç hata: özne yok, sıklık belirsiz, doğrulama yok. Denetçi "kim yapıyor,
ne sıklıkla, yapıldığını nasıl biliyorsunuz?" diye sorar; cevap dokümanda yok.

**Güçlü:**
> Üretim veritabanlarının tam yedeği Sistem Yöneticisi tarafından her gün
> 02:00'de otomatik olarak alınır; artımlı yedek altı saatte bir çalışır.
> Yedekleme işlerinin başarı durumu her sabah 09:00'da Sistem Yöneticisi
> tarafından kontrol edilir ve başarısız iş aynı gün içinde YS-BG-FR-11 ile
> kayıt altına alınır. Geri yükleme testi üç ayda bir yapılır; test sonucu
> YS-BG-PR-18 Ek-1 formuna işlenir ve BT Müdürü tarafından onaylanır.

---

## 4. Prosedür süreç tablosu

Prosedürün gövdesi bu tablo olmalı. Denetçi akışı buradan okur:

| Adım | Faaliyet | Sorumlu | Girdi | Çıktı / Kayıt | Süre |
|---|---|---|---|---|---|
| 1 | Erişim talebi oluşturulur | Talep eden yönetici | Personel bilgisi, gerekçe | YS-BG-FR-05 (elektronik) | — |
| 2 | Talep, en az yetki ilkesi açısından değerlendirilir | Varlık Sahibi | YS-BG-FR-05, rol-yetki matrisi | Onay/ret kaydı | 2 iş günü |
| 3 | Ayrıcalıklı yetki talebi ise ek onay alınır | BT Müdürü | Adım 2 çıktısı | İkinci onay kaydı | 1 iş günü |
| 4 | Yetki sistemde tanımlanır | Sistem Yöneticisi | Onaylı talep | Sistem log kaydı, kapatılan talep | 1 iş günü |
| 5 | Tanımlama talep edene ve kullanıcıya bildirilir | Sistem Yöneticisi | — | Bildirim e-postası | Aynı gün |

Ardından mutlaka:

> **Ölçüm ve izleme (9.1):** Bu sürecin performansı iki göstergeyle izlenir:
> (a) talep kapatma süresi ortalaması — hedef ≤ 3 iş günü, aylık ölçülür;
> (b) üç aylık erişim gözden geçirmesinde tespit edilen gereksiz yetki sayısı —
> hedef ≤ 5. Sonuçlar YS-FR-06'e işlenir.

---

## 5. Risk kaydı

**Zayıf:**
> R-001 | Siber saldırı | Yüksek | Güvenlik duvarı var

Hangi varlık, hangi zayıflık, kime ne olur belli değil; sahibi ve kararı yok.

**Güçlü:**

| Alan | Değer |
|---|---|
| Risk No / Kaynak No | R-BG-014 / VG-03 (ACME HRM müşteri veritabanı) |
| Risk senaryosu | ACME HRM'de çok adımlı doğrulama yalnız yönetici hesaplarında açık olduğu için çalınan bir kullanıcı parolasıyla müşteri veritabanına girilir; 40 müşterinin bordro verisi dışarı çıkar ve sözleşme cezası doğar |
| G / B / E | G |
| Mevcut kontroller | WAF, parola politikası, günlük kaydı |
| Olasılık / Kuruluşa etki | 3 / 5 → Yüksek |
| Risk sahibi / Karar | Bilgi Teknolojileri Müdürü / Azalt |
| Planlanan kontroller | A.8.5 (bütün kullanıcılarda çok adımlı doğrulama), A.8.16 (anormal oturum uyarısı) |
| Aksiyon sorumlusu / Termin | Sistem Yöneticisi / 30.11.2026 |
| Artık seviye | 1 × 5 → Orta; etki 5 olduğu için kabul makamı risk sahibi ve üst yönetim |
| Plan onayı / Artık kabul / Üst yönetim onayı | 11.08.2026 / 05.12.2026 / 07.12.2026 |
| İlgili Risk No | R-KV-006 (ilgili kişiye etkisi 27701 formunda) |

Senaryo zayıflığı, olayı ve sonucu birlikte söyler. "Siber saldırı" bir tehdit
adıdır, risk değildir. Riskleri bulma adımları: `references/risk-cercevesi.md` §3
ve `references/risk-sorulari.md`.

### YS-BG-PR-23 Bilgi Güvenliği Risk Değerlendirme Yöntemi

En çok 3–4 sayfa. Tek standartta bu içerik `YS-PR-01`'in "Yöntem" bölümüdür.

1. **Değerlendirme birimi:** varlık grubu ve süreç; grubun ne zaman bölüneceği.
2. **Olasılık ve etki tanımları:** `{{tablo:risk_olasilik}}` ve `{{tablo:risk_etki}}`; altına etki 5'in bu firmadaki somut karşılığı (hangi hizmet, kaç müşteri, hangi tutar). Bu eşikler önce `proje_profili.json` içindeki `risk_etki5_esikleri` alanına (`olay` ve `anahtar`) yazılır; yöntem belgesinde her eşiğin `olay` metni aynen kullanılır, risk formundaki `Kuruluşa Etki` puanları bu eşiklere göre verilir.
3. **Seviye:** `{{tablo:risk_seviye}}` ve `{{tablo:risk_kabul}}`; etki 5 kuralı, eksik puan, kişisel veri içeren risk. Kendi tablonu veya seviye adını yazma (`risk-cercevesi.md` §2).
4. **Karar seçenekleri ve kontrol seçimi:** seçilen kontroller Ek A ile karşılaştırılır; Ek A dışındaki kontrol SoA'da `Diğer` kaynağıyla görünür.
5. **Onay:** işleme planının onayı ve artık riskin kabulü; hangi seviyede kim.
6. **Tutarlılık:** aynı riski iki kişi puanladığında fark birden fazlaysa nasıl çözüleceği (6.1.2 b).
7. **Kayıtlar:** `YS-BG-LS-01`, `YS-BG-FR-03`, `YS-LS-03`.

### Olay formunda risk bağı

`YS-BG-FR-11` ve `YS-FR-04` "Etkilediği Risk No" alanı taşır. Olay kapanırken bu
numaradaki riskin olasılığı ve mevcut kontrolü yeniden değerlendirilir; karşılığı
olmayan olay için yeni risk satırı açılır.

---

## 6. SoA gerekçesi

**Zayıf:** "Gerekli" / "Standart gereği" / boş

**Güçlü — dahil etme:**
> R-BG-014 ve R-BG-021 numaralı riskler ile 6698 sayılı KVKK madde 12 kapsamındaki
> veri güvenliği yükümlülüğü gereği uygulanmaktadır.

**Güçlü — hariç tutma:**
> Kuruluş yazılım geliştirme faaliyeti yürütmemekte, tüm uygulamalar hazır ticari
> ürün olarak temin edilmektedir; kaynak koda erişim bulunmadığından bu kontrol
> uygulanabilir değildir. Tedarik edilen yazılımların güvenliği A.5.21 ve A.8.30
> kontrolleriyle yönetilmektedir.

Hariç tutma gerekçesi **her zaman** iki şeyi söylemeli: neden uygulanabilir
değil, ve o riskin başka hangi kontrolle karşılandığı. İkincisi olmadan gerekçe
"biz bunu yapmıyoruz" demekten öteye geçmez.

---

## 7. Hedef

**Zayıf:** "Bilgi güvenliği farkındalığını artırmak"

**Güçlü:**

| Alan | Değer |
|---|---|
| Hedef | Oltalama saldırılarına karşı personel direncini artırmak |
| Politika ilkesiyle ilişkisi | YS-BG-PL-01 §3.4 (insan faktörü) |
| Gösterge | Çeyreklik oltalama tatbikatında bağlantıya tıklama oranı |
| Ölçüm yöntemi | Simülasyon aracı raporu, tüm kapsam personeli |
| Başlangıç değeri | %23 (2026 Q1) |
| Hedef değer | ≤ %8 (2026 Q4) |
| Ölçüm sıklığı | Üç aylık |
| Sorumlu / Kaynak | BGYS Yöneticisi / simülasyon aracı lisansı, 4 saat eğitim |
| Değerlendirme | Q3 sonunda hedefe ulaşılmazsa hedefli ek eğitim planlanır |

---

## 8. `[DOLDURULACAK]` kullanımı

Bilmediğin bilgiyi uydurma, ama boş da bırakma. Etiketi **ne istendiğini
söyleyecek şekilde** yaz:

- Kötü: `[DOLDURULACAK]`
- İyi: `[DOLDURULACAK: BT biriminin resmî adı ve bağlı olduğu genel müdür yardımcılığı]`
- İyi: `[DOLDURULACAK: 2026 yılı BGYS bütçesi — YGG kararıyla onaylanan tutar]`

Üretim sonunda bunları say ve `OKUBENI.md`'de dosya bazında listele. Kullanıcı
denetime girmeden kaç boşluk kapatması gerektiğini görmeli.

Örnek/varsayım verisi kullandığında ise etiketi ayır:
`[ÖRNEK — kuruluş tarafından doğrulanacak]`. Bu ikisini karıştırma; biri eksik
bilgi, diğeri doğrulanmamış varsayım.

---

## 9. Ton kontrolü

Bir dokümanı bitirdiğinde şu üç soruyu sor:

1. **Bu cümleyi başka bir şirkete kopyalasam anlamı değişir mi?** Değişmiyorsa
   fazla jenerik.
2. **Denetçi "kanıtını gösterin" derse ne gösterilecek?** Cevap yoksa o cümle
   ya kanıta bağlanmalı ya çıkarılmalı.
3. **Bu sıklığı/eşiği kim, neye göre belirledi?** Keyfî sayı, sorulduğunda
   savunulamaz. Ya gerekçelendir ya `[DOLDURULACAK]` bırak.
