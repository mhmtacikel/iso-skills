# İçerik Rehberi — Doküman Bazında Ne Yazılır (KYS)

Genel iskelet (kapak, revizyon, amaç, kapsam, tanımlar, sorumluluklar, uygulama,
ilgili dokümanlar, madde ilişkisi, kayıtlar, onay) `ideal-sablon.md` §3'te ve
`scripts/iskeletler.json`'dadır. Burada her KYS dokümanının **gövdesinde mutlaka
olması gerekenler** var.

## İçindekiler

1. Kapsam ve El Kitabı
2. Kalite Politikası ve Kalite Kültürü İlkeleri
3. Prosedürler (`YS-PR-*` ve `YS-KY-PR-*`)
4. Planlar
5. Talimatlar
6. Formlar
7. Excel kayıtlarının içerik çıtası
8. Yazım: ölçülebilir kalite dili

---

## 1. Kapsam (YS-KY-PL-00) ve El Kitabı (YS-EK-01)

Kapsam beyanı kalıbı (sertifikaya yazılacak cümle):

> "[Unvan]'ın [adres] adresindeki tesisinde [ürün türleri]'nin tasarımı, üretimi ve
> satışı ile [hizmet türleri] hizmetlerinin sunumu."

Tasarım uygulanamazsa kalıptan "tasarımı" çıkar. Kapsam dokümanında ayrıca (4.3):

- Sahalar ve saha bazlı faaliyetler (Ek A.4.3: sahaların kendi kapsamı olabilir),
  uzaktan çalışma düzeni.
- Kapsanan **ürün ve hizmet türleri** listesi (sertifika cümlesiyle aynı terimler).
- Dış kaynaklı süreçler ve kontrol yaklaşımı (ayrıntı `YS-KY-PR-05`).
- **Uygulanamaz şartlar tablosu:** Madde | Neden uygulanamaz | Uygunluğa, müşteri
  memnuniyetine ve yasal yükümlülüğe etkisi olmadığının açıklaması. Boşsa "Tüm şartlar
  uygulanır" yazılır.
- 4.1 iç/dış hususlar ve 4.2 ilgili taraf şartlarıyla bağlantı cümlesi; iklim kararı.

El Kitabı: kuruluş tanıtımı (gerçek veriler), süreç haritası (`YS-KY-LS-01` Etkileşim
Matrisinden), süreç kartları tablosu, **madde → doküman eşleme tablosu** (hedef sürüm
numaraları), rol-sorumluluk tablosu (üst yönetim, KYS'den sorumlu unvan, süreç sahipleri,
kalite kontrol, iç tetkikçiler), küçük ekipte Telafi Edici Kontrol Tablosu, doküman
listesine atıf. Standardı yeniden anlatmaz.

## 2. Kalite Politikası (YS-KY-PL-01) ve Kalite Kültürü İlkeleri (YS-KY-PL-02)

Politika bir sayfa, panoya asılabilir (`tek_sayfa`). 5.2.1'in istediği:

- Kuruluşun amacına ve bağlamına uygunluk — tek somut cümle ("otomotiv yan sanayine
  flanşlı mil ve dişli üreten bir kuruluş olarak...").
- Kalite hedefleri için çerçeve (hedeflerin hangi alanlarda konduğu).
- **Uygulanabilir şartları karşılama** taahhüdü (müşteri, yasal, kuruluşun kendi şartları).
- **KYS'nin sürekli iyileştirilmesi** taahhüdü.
- Bağlamı dikkate alır ve stratejik yönü destekler; 2026'da kalite kültürü ve etik
  davranış beklentisi bir paragrafta (Ek A.5.2).
- Gözden geçirme sıklığı sayıyla; tarih + üst yönetim onayı; ilgili taraflara erişim
  kanalı (web sitesi, tedarikçi portalı).

`YS-KY-PL-02` (Kurumsal; diğerlerinde politika bölümü): kuruluşun kalite kültürünü
oluşturan 4–6 davranış ilkesi (ör. "hatayı gizlemeyiz, bildiririz", "müşteriye
söylediğimizi yaparız"), etik davranış beklentisi (çıkar çatışması, kayıtların
dürüstlüğü, tedarikçiyle ilişki), üst yönetimin teşvik eylemleri (hangi toplantıda,
hangi sıklıkla), çalışan farkındalığının nasıl sağlandığı (7.3 e) ve kültürün nasıl
izlendiği (çalışan geri bildirimi, hata bildirim sayısı). Etik ilke İSG veya KVKK
politikasının yerine geçmez.

## 3. Prosedürler

Her prosedürde akış tablosu (Adım | Faaliyet | Sorumlu | Girdi | Çıktı/Kayıt | Süre)
ve "Ölçüm ve izleme" bölümü bulunur.

**YS-PR-01 Bağlam, Risk ve Fırsat:** iç/dış hususların belirlenmesi ve izleme kaynağı;
ilgili taraf → şart → KYS ile karşılanacak mı (4.2 c) → hangi süreçte karşılanıyor;
iklim kararı; risk ve fırsatların **ayrı** belirlenmesi, analiz ve değerlendirme ölçütleri
(`surec-ve-risk.md` §3 ile birebir), ele alma seçenekleri, aksiyonun sürece entegrasyonu,
etkinlik değerlendirmesi; gözden geçirme tetikleyicileri (yeni ürün, yeni müşteri,
değişiklik, kesinti, YGG).

**YS-PR-02 Değişikliklerin Planlanması:** değişiklik düzeyleri (KYS, operasyon, tasarım,
planlanmamış); 6.3 a–g kontrol listesi; onay yetkileri (rol + tutar/etki eşiği); 8.5.6
üretim/hizmet değişikliğinde ilk parça veya ilk hizmet doğrulaması; planlanmamış
değişiklikte sonuçların gözden geçirilmesi (8.1). Kayıt: `YS-KY-LS-14`, `YS-KY-FR-08`.

**YS-KY-PR-03 Müşteri İletişimi ve Sözleşme Gözden Geçirme:** iletişim kanalları (8.2.1
a–e, kesintide bilgilendirme dahil); şartların belirlenmesi (yasal + kuruluş şartları,
iddiaların karşılanabilirliği); taahhüt öncesi gözden geçirme a–e, yazılı şart yoksa teyit
yöntemi, çevrim içi satışta katalog gözden geçirmesi; değişen şartların iletilmesi
(8.2.4). Teklif ve sipariş için gözden geçirme süresi sayıyla. Kayıt: `YS-KY-LS-04`.

**YS-KY-PR-04 Tasarım ve Geliştirme:** proje planlaması a–j tablosu; girdilerin
eksiksizlik kontrolü; gözden geçirme, doğrulama ve geçerli kılma ayrımı ve kim yapar;
çıktıların kabul kriterleri ve güvenli kullanım özellikleri; değişikliklerin
yetkilendirilmesi; yinelemeli (çevik) çalışılıyorsa sprint/iterasyon başına kontrol
(2026 notları). Kayıt: `YS-KY-LS-05`, `YS-KY-FR-01`.

**YS-KY-PR-05 Dış Kaynak ve Tedarikçi:** tedarik türleri (8.4.1 a–c); değerlendirme,
seçim, izleme, yeniden değerlendirme kriterleri (`YS-KY-LS-06` Kriterler sayfasıyla
birebir ağırlıklar); kritiklik → kontrol türü ve kapsamı tablosu (tedarikçiye uygulanan +
çıktıya uygulanan); tedarikçinin kendi kontrollerinin etkinliği; iletilen şartlar
8.4.3 a–f (müşteriyle temas eden tedarikçi kuralları dahil); şartlı/askıda tedarikçi
kuralı. Fasoncu özel proses yapıyorsa validasyon kanıtı şartı.

**YS-KY-PR-06 Operasyonel Planlama, Üretim ve Hizmet Sunumu:** iş emri/hizmet talebi
akışı; kontrollü koşullar 8.5.1 a–h (kontrol planı `YS-KY-PN-02`'ye atıf; özel proses
validasyonu; insan hatasını önleme önlemleri — mastar, kontrol listesi, çift kontrol,
sistem kilidi); tanımlama ve izlenebilirlik (parti/seri mantığı); müşteri ve tedarikçi
mülkü; muhafaza; teslim sonrası faaliyetler (garanti, servis, geri dönüşüm); üretim
değişikliklerinin kontrolü (`YS-PR-02`'ye atıf). Mikro'da `YS-KY-PR-07/08/10` bölümleri
burada birleşir.

**YS-KY-PR-07 Serbest Bırakma ve Uygun Olmayan Çıktı:** serbest bırakma aşamaları ve
yetkili roller; erken serbest bırakma koşulu ve onay; uygun olmayan çıktının tanımlanması
(etiket, karantina alanı), karar seçenekleri (düzeltme, ayırma, iade, askıya alma,
müşteriyi bilgilendirme, özel kabul) ve **karar yetkisi matrisi**; düzeltme sonrası
yeniden doğrulama; teslim sonrası tespit (geri çağırma kararı); DÖF'e geçiş ölçütü.
Kayıt: `YS-KY-LS-13`, `YS-KY-LS-12`, `YS-KY-FR-03`.

**YS-KY-PR-08 Ölçüm Kaynakları ve Kalibrasyon:** cihaz envanteri ve tanımlama; kalibrasyon
veya doğrulama yöntemi ve aralığının belirlenmesi (kullanım sıklığı, kritiklik, geçmiş
sapma); izlenebilirlik (akredite laboratuvar); kabul kriteri; uygun olmayan cihazda
geriye dönük etki değerlendirmesi ve müşteri bildirimi kararı; cihaz dışı ölçüm
kaynaklarının (anket, yazılım) geçerliliği. Kayıt: `YS-KY-LS-07`.

**YS-KY-PR-09 Kurumsal Bilgi:** kritik bilginin belirlenmesi, tek kişiye bağımlılık
tespiti, saklama yöntemi, uygulama ve paylaşma (usta-çırak, iç eğitim, ders alınanlar),
dış kaynaklardan bilgi edinme. Kayıt: `YS-KY-LS-09`.

**YS-KY-PR-10 Altyapı ve Proses Ortamı:** altyapı envanteri, bakım planlaması ve arıza
akışı; BT altyapısı (yedekleme ve yetki — 27001 kapsamdaysa atıf); proses ortamı
faktörleri ve kabul değerleri (sıcaklık, temizlik, aydınlatma; iş yükü ve tükenmişlik
önleme). Kayıt: `YS-KY-LS-08`.

**YS-KY-PR-11 Müşteri Memnuniyeti ve Geri Bildirim:** geri bildirim kanalları; şikâyet
kaydı, öncelik ve yanıt süreleri (formüldeki 2/5/10 iş günüyle birebir); memnuniyet
bilgisi kaynakları ve yöntemleri (anket, toplantı, garanti analizi, sosyal medya);
sonuçların analizi ve YGG'ye aktarımı. 10002 kapsamdaysa şikâyet bölümü `YS-MM-`
dokümanlarına atıf verir, süreleri yeniden yazmaz; 10002'nin memnuniyet ölçümü
(`YS-MM-PR-06`) bu prosedüre birleştirilir ve 10002 8.3 şikâyetçi memnuniyeti ayrı bölüm
olur (sonuçlar `YS-MM-LS-07`'de kalır).

**YS-PR-06 İzleme ve Ölçme / YS-PR-07 İç Tetkik / YS-PR-08 YGG / YS-PR-09 DÖF ve
Sürekli İyileştirme:** ortak Annex SL içeriği; 9.1.3 a–h analiz konuları; iç tetkik
programında süreç önemi ve risk; YGG girdilerinde **9.3.2 c (ilgili taraf beklenti
değişiklikleri)**, d 1–7 eğilimler ve **g/h risk ve fırsat aksiyonlarının etkinliği
ayrı**; çıktılarda iyileştirme, KYS değişikliği ve kaynak kararları; DÖF'te 10.2.1 a–f
(risk ve fırsat güncellemesi dahil) ve 10.1 sürekli iyileştirme fırsatlarının
belirlenmesi. 2015 hedefliyse numaralar 6.1 ve 10.3'e göre yazılır.

## 4. Planlar

**YS-KY-PN-06 Kalite Planı:** proje/sözleşme kimliği, uygulanan şartlar, süreç adımları ve
sorumlular, kontrol ve muayene noktaları, kabul kriterleri, kullanılacak dokümanlar,
değişiklik yönetimi, müşteri onay noktaları. Yalnız proje bazlı işte veya müşteri
istediğinde.

**YS-KY-PN-07 Kesinti Durumunda Süreklilik ve Müşteri Bilgilendirme Planı:** kesinti
senaryoları (`YS-KY-LS-02` kaynaklı), her senaryo için tetikleyici, ilk aksiyon (rol
bazında), alternatif kaynak veya yöntem, müşteriyi bilgilendirme kanalı ve süresi
(8.2.1 e), normale dönüş kriteri, yılda en az bir masa başı tatbikat. 22301 kapsamdaysa
İSYS planlarına çapraz referans.

## 5. Talimatlar

Saha dilinde, tek sayfa, numaralı adımlar; her talimat: amaç (1 cümle), uygulama yeri
(hat/alan adı), adımlar, **yapılmaması gerekenler**, uygunsuzlukta ne yapılır (kime haber,
nasıl etiketlenir), kayıt, sorumlu rol. Ör. `YS-KY-TL-03`: final kontrol karakteristikleri
kontrol planından, numune sayısı, uygunsuz partide sevk durdurma yetkisi. `YS-KY-TL-07`:
hizmet adımları, hizmet kalite ölçütü, müşteri kabul tutanağı.

## 6. Formlar

Boş ama kuruluşa kurgulanmış: alan adları, rol unvanları ve seçenek listeleri profilden.
`YS-KY-FR-03` uygun olmayan çıktı formu: tespit yeri, ürün/parti, nitelik, karar seçenekleri
(8.7.1 a–d), karar veren yetkili, özel kabul ve müşteri onayı, düzeltme sonrası doğrulama,
DÖF no. `YS-KY-FR-01` tasarım tutanağı: kontrol türü (gözden geçirme/doğrulama/geçerli
kılma), katılımcı rolleri, sonuç, belirlenen problem, aksiyon.

## 7. Excel kayıtlarının içerik çıtası

- `YS-KY-LS-01` süreçler: her süreçte sahip, gösterge ve risk numarası dolu; etkileşim
  matrisindeki her süreç numarası Süreçler sayfasında var.
- `YS-KY-LS-02` risk ve fırsat: ayrı sayfalar; her satırda `Süreç No`; ayrı yöntem belgesi yoktur,
  ölçek ve eşikler `Yöntem` sayfasındadır; "Entegre Edildiği Süreç" ve "Etkinlik
  Değerlendirme Yöntemi" boş kalmaz; Yöntem sayfası `YS-PR-01` ile aynı.
- `YS-KY-LS-04` sözleşme gözden geçirme: "Taahhüde Uygun mu?" formülü bozulmaz.
- `YS-KY-LS-06` tedarikçiler: ağırlık toplamı 100; dış kaynaklı süreçler "Dış kaynaklı
  proses" türüyle ve kontrol düzeyiyle.
- `YS-KY-LS-07` kalibrasyon: tarihler gerçek değilse boş; Geçerlilik formülü bozulmaz.
- `YS-KY-LS-12` uygun olmayan çıktı: "Karar Veren Yetkili (rol)" boş kalmaz (8.7.2 d).
- `YS-FR-06` hedefler: gösterge, birim, başlangıç ve hedef değer, termin, sorumlu,
  değerlendirme yöntemi (6.2.2 a–e).

## 8. Yazım: ölçülebilir kalite dili

| Yasak / zayıf | Doğru |
|---|---|
| "Müşteri şikâyetleri hızla çözülür." | "Yüksek öncelikli şikâyete 2 iş günü içinde yazılı ilk yanıt verilir (`YS-KY-LS-11`)." |
| "Tedarikçiler belirli aralıklarla değerlendirilir." | "Yüksek kritiklikteki tedarikçi 12 ayda bir, diğerleri 24 ayda bir `YS-KY-LS-06` ağırlıklarıyla değerlendirilir." |
| "Ölçüm cihazları kalibre edilir." | "Final kontroldeki cihazlar 12 ayda bir akredite laboratuvarda kalibre edilir; süresi geçen cihaz kullanımdan çekilir." |
| "Kalite kültürü desteklenir." | "Genel Müdür 3 ayda bir hata bildirim toplantısına başkanlık eder; bildirilen hata sayısı kalite kültürü göstergesi olarak izlenir." |
| "Sürekli iyileştirme hedeflenir." | "2027 sonuna kadar iç ret oranı 2026 değerine göre %20 azaltılır (`YS-FR-06`)." |

İngilizce terimler yalnız `Tanımlar` tablosunda parantez içinde; gövdede TS terminolojisi
(dokümante edilmiş bilgi, dış tedarikçi, uygun olmayan çıktı, özel kabul, serbest
bırakma, teslimat sonrası faaliyetler, kuruluşun bilgisi).
