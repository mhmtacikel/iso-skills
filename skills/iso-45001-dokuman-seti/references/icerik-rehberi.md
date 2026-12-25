# İçerik Rehberi — Doküman Bazında Ne Yazılır

Genel iskelet (kapak, revizyon, amaç, kapsam, tanımlar, sorumluluklar, uygulama,
ilgili dokümanlar, madde ilişkisi, kayıtlar, onay) `ideal-sablon.md` §3'te ve `scripts/iskeletler.json`'dadır.
Burada her İSGYS dokümanının **gövdesinde mutlaka olması gerekenler** var.

## İçindekiler

1. Kapsam ve El Kitabı
2. İSG Politikası
3. Prosedürler (`YS-PR-*` ve `YS-İG-PR-*`)
4. Acil Durum Planı
5. Talimatlar ve makine güvenlik talimatı şablonu
6. Formlar
7. Yazım: sahada okunacak dil

---

## 1. Kapsam (YS-İG-PL-00) ve El Kitabı (YS-EK-01)

Kapsam beyanı kalıbı (sertifikaya yazılacak cümle):

> "[Unvan]'ın [adres] adresindeki işyerinde yürütülen [ürün/hizmet] üretimi,
> depolanması ve sevkiyatı ile destek faaliyetlerine (bakım, laboratuvar, idari
> işler) ilişkin iş sağlığı ve güvenliği yönetim sistemi; işyerinde faaliyet
> gösteren yükleniciler dahil."

Kapsam dokümanında ayrıca: SGK sicil, NACE + tehlike sınıfı, çalışan sayısı
(vardiya dağılımıyla), yüklenicilerin faaliyetleri, kapsam dışı lokasyon/tüzel
kişiler ve gerekçesi, 4.1 iklim kararı.

El Kitabı: kuruluş tanıtımı (2 paragraf, gerçek veriler), süreç haritası
(yönetim/ana/destek), **madde → doküman eşleme tablosu**, rol-sorumluluk tablosu
(üst yönetim, İGU, İH, DSP, çalışan temsilcisi, destek elemanları, bölüm/vardiya
sorumluları, çalışanlar, yükleniciler), İSG kurulu yapısı, doküman listesine atıf.
El kitabı standardı yeniden anlatmaz — "kuruluş bu maddeyi şu dokümanla karşılar" der.

## 2. İSG Politikası (YS-İG-PL-01)

Bir sayfa. Kuruluşun kendi cümleleri; jenerik slogan değil. İçermesi gerekenler:

- Güvenli ve sağlıklı çalışma koşulları sağlama taahhüdü (iş kazası ve meslek hastalığını önleme)
- Yasal ve diğer şartlara uyma taahhüdü
- **Tehlikeleri ortadan kaldırma ve İSG risklerini azaltma** taahhüdü (kontrol hiyerarşisi)
- Sürekli iyileştirme taahhüdü
- **Çalışanların ve varsa temsilcilerinin danışılması ve katılımı** taahhüdü
- İSG hedefleri için çerçeve
- Kuruluşun büyüklüğü, faaliyeti ve risklerine uygunluk (bir cümle: "gıda işleme
  tesisinde makine, sıcak yüzey, toz ve elle taşıma kaynaklı riskleri...")
- Gözden geçirme sıklığı sayıyla ("yılda en az bir kez YGG'de")
- Tarih + üst yönetim imzası; yüklenici ve ziyaretçilere erişilebilirlik

14001 ile ortak politika ise çevre taahhütleri ayrı paragrafta; iki sistemin
taahhütleri birbirine karışmamalı ve denetçi her birinin listesini bulabilmeli.

## 3. Prosedürler

Her prosedürde akış tablosu (Adım | Faaliyet | Sorumlu | Girdi | Çıktı/Kayıt | Süre)
ve "Ölçüm ve izleme" bölümü bulunur. Aşağıdakiler prosedüre özgü zorunlu içeriktir.

**YS-PR-01 Bağlam ve Risk/Fırsat:** PESTLE + iç kaynaklar; ilgili taraf → beklenti →
yasal şart mı → nasıl karşılanıyor zinciri; iklim kararı; risk/fırsat puanlama ve
YGG'ye aktarım. 6.1.2 tehlike RD'sinden farkını bir paragrafla açıkla.

**Kabul makamı (`YS-İG-LS-01`, formül):** olağan durumda risk sahibi kabul eder. L matrisinde Önemli,
Fine-Kinney'de Esaslı seviyede veya ölüm ihtimalinde (şiddet 5 / 40 ve üstü) üst yönetim de onaylar.
Tolere Edilemez risk kabul edilmez; önlem alınana kadar iş durdurulur. Kalan puan girilince karar
kalan seviyeye göre verilir. Her satırda `Süreç No` yazılır (SR-01).

**YS-İG-PR-03 Tehlike Belirleme ve RD:** `risk-degerlendirme.md`'nin tamamı burada yaşar:
ekip, hazırlık girdileri (önceki RD, olaylar, ramak kala bildirimleri, ölçüm
sonuçları, SDS'ler, mevzuat, şikâyetler), yöntem ve eşikler (YS-İG-LS-01 Yöntem sayfasıyla
aynı), rutin dışı/yüklenici/özel politika grupları, kontrol hiyerarşisi, kalan risk,
yenileme periyodu ve tetikleyiciler, sonuçların çalışanlara duyurulması.

**YS-İG-PR-04 Yasal Şartlar:** kaynak (mevzuat.gov.tr, Resmî Gazete takibi, abonelik),
takip sıklığı (haftalık tarama), değişiklik → etki analizi → ilgili doküman
revizyonu → bilgilendirme zinciri, uygunluk değerlendirmesi (yılda bir + değişiklikte),
"Uygun Değil" → DÖF.

**YS-İG-PR-05 Danışma ve Katılım:** 5.4 d (danışma) ve e (katılım) konularının **tablosu**:
konu | kanal | kim | sıklık | kayıt. İSG kurulu (üyeler, sıklık, sekretarya, karar
takibi), çalışan temsilcisi (seçim, eğitim, görevlendirme), öneri/bildirim sistemi
(YS-İG-FR-03; anonim seçenek), çalışmaktan kaçınma hakkı (YS-İG-FR-15; kurul kararı süreci),
**misillemeye karşı koruma** cümlesi, katılımın önündeki engellerin (dil, vardiya,
okuryazarlık) nasıl kaldırıldığı.

**YS-PR-03 Yetkinlik ve Eğitim:** görev bazlı yetkinlik şartları (MYK belgeleri,
sertifikalar: forklift, kaynakçı, yüksekte çalışma, ilk yardım), 2026 eğitim
yönetmeliği kuralları (`mevzuat-kesisimi.md` §2), işe başlama / iş değişikliği /
kaza sonrası / uzun süreli devamsızlık sonrası eğitimler, yüklenici eğitimi,
etkinlik değerlendirmesi (YS-İG-FR-06), farkındalık konuları (7.3, çalışmaktan kaçınma hakkı dahil).

**YS-PR-04 İletişim:** iletişim matrisi (ne | kime | kim | ne zaman | nasıl) — iç (pano,
vardiya toplantısı, kurul), dış (SGK, müfettiş, itfaiye, OSGB, komşu işletmeler,
basın — ciddi kazada kim konuşur), yabancı uyruklu ve engelli çalışanlar için düzenleme.

**YS-İG-PR-08 Operasyonel Kontrol ve İş İzni:** iş izni gerektiren işler listesi (sıcak iş,
yüksekte, kapalı alan, elektrik, kazı, kimyasal hat açma, ağır kaldırma), izin
veren/alan/onaylayan rolleri, geçerlilik süresi (vardiya ile sınırlı), devir-teslim,
kapanış ve alan teslimi; yüklenici işlerinde izin; LOTO'ya (YS-İG-PR-09) bağlantı.

**YS-İG-PR-09 LOTO:** enerji türleri, kilit/etiket sahipliği, sıfır enerji doğrulaması,
grup kilitleme, kilidin zorla açılması prosedürü, makine bazlı izolasyon noktaları listesi.

**YS-PR-02 Değişiklik Yönetimi:** değişiklik türleri (makine, proses, kimyasal, yerleşim,
organizasyon/kilit personel, vardiya düzeni, mevzuat, yazılım/otomasyon, geçici
değişiklikler), talep → RD → önlem → eğitim → doküman güncelleme → İSG onayı →
devreye alma → sonrası gözden geçirme; **plansız değişikliklerin** sonuçlarının ele alınması.
Değişiklik yönetimi diğer setlerde olduğu gibi ortak `YS-` dokümanıdır: 45001:2018'de ayrı
6.3 maddesi yoktur, `YS-PR-02` 8.1.3'ü karşılar; 9001, 14001 veya 27001 ile entegre sette
tek `YS-PR-02` yazılır ve İSG adımları (RD yenileme, İSG onayı) onun İSG bölümü olur.

**YS-İG-PR-11 Satın Alma ve Yükleniciler:** satın almada İSG şartları (KKD standardı,
makine CE + uygunluk beyanı, kimyasal SDS), yüklenici seçim kriterleri (YS-İG-LS-10
ağırlıkları), işe başlamadan önce evrak (SGK girişleri, eğitim, sağlık raporu,
MYK, ekipman periyodik kontrolleri), giriş eğitimi, ortak RD/koordinasyon
(6331 m.23), saha denetimi, ihlal-yaptırım (varsa ceza şartnamesi ek olarak), yıllık
değerlendirme. Dış kaynaklı İSG hizmeti (OSGB) kontrolü.

**YS-İG-PR-12 Acil Durum:** acil durum türleri (RD'den), plan (YS-İG-PN-01) ile ilişki, ekipler,
tatbikat programı ve sonrası değerlendirme, ilk yardım, dış kurumlarla iletişim,
gece/hafta sonu düzeni, ziyaretçi ve yükleniciler.

**YS-PR-06 İzleme-Ölçme:** proaktif (saha denetimi, periyodik kontrol, ortam ölçümü,
sağlık gözetimi, hedef takibi, eğitim kapsama oranı) ve reaktif (olay oranları,
KSO/KAO, meslek hastalığı) göstergeler; kalibrasyon (ölçüm cihazları);
sonuçların kurula ve YGG'ye aktarımı.

**YS-PR-07 İç Tetkik:** program (YS-İG-PN-06), tetkikçi yetkinliği ve tarafsızlık, sahada
çalışanlarla görüşme, sonuçların **çalışanlara/temsilcilere** iletilmesi (9.2.2).

**YS-PR-08 YGG:** girdiler listesi (9.3 a–g'nin tamamı + danışma-katılım, olay eğilimleri,
iklim dahil iç/dış hususlardaki değişiklikler), çıktılar, sonuçların çalışanlara
iletilmesi. Entegre ise EYS YGG'ye İSG ek gündemi.

**YS-İG-PR-16 Olay İncelemesi:** olay tanımları (kaza, ramak kala, tehlikeli durum,
meslek hastalığı), bildirim zinciri ve süreler (SGK 3 iş günü), olay yerinin
korunması, inceleme ekibi (**çalışan katılımı**), kök neden yöntemi (5 Neden, balık
kılçığı), RD güncelleme, öğrenilen derslerin paylaşımı, gece vardiyası düzeni.

**YS-PR-09 Uygunsuzluk ve DÖF:** kaynaklar, düzeltme vs düzeltici faaliyet, kök neden,
etkinlik doğrulaması, RD/doküman güncelleme. **Önleyici faaliyet bölümü yok.**

**YS-İG-PR-18 KKD:** seçim (RD → YS-İG-LS-05 matrisi), uygunluk (CE, kategori, standart),
dağıtım ve zimmet, eğitim, bakım-değişim, denetim, ziyaretçi KKD'si.

**YS-İG-PR-19 Sağlık Gözetimi ve Özel Politika Grupları:** işe giriş ve periyodik
muayene sıklığı (tehlike sınıfına göre), maruziyete özgü tetkikler, işe dönüş
muayenesi, gebe/emziren, genç, engelli, kronik hastalığı olan çalışanlar için
değerlendirme ve uyarlamalar, sağlık verisinin gizliliği (yalnız işyeri hekimi erişir).

## 4. Acil Durum Planı (YS-İG-PN-01)

İşyerlerinde Acil Durumlar Hakkında Yönetmelik'in plan içeriğini izle: işyeri
bilgileri, belirlenen acil durumlar (RD'den; yangın, deprem, sel, kimyasal
sızıntı, patlama, iş kazası, salgın, sabotaj, iklim kaynaklı aşırı hava), her biri
için müdahale yöntemi, tahliye ve toplanma, ekipler ve görev tanımları, iletişim
listesi (dış kurumlar), tatbikat, ekler (kroki — kullanıcıdan, ekipman listesi).
Plan **kuruluşun binasına özgüdür**: kroki, toplanma alanı, yangın dolabı
konumları kullanıcıdan gelmeden `[DOLDURULACAK]` kalır.

## 5. Talimatlar

Talimat bir sayfaya sığmalı ve sahaya asılabilmeli. Tek antet (`ideal-sablon.md` §2) + numaralı adımlar,
her adım eylem fiiliyle başlar; "YASAKLAR" ve "ACİL DURUMDA" kutuları; gerekli KKD
piktogram yer tutucusu. Talimat RD satırına atıf verir.

**Makine güvenlik talimatı şablonu:**
1. Makine adı, hat, envanter no, ilgili RD satırları
2. Tehlikeli bölgeler (görsel yer tutucusu)
3. Çalıştırma öncesi kontroller (koruyucular, acil stop, ışık perdesi, hava/buhar basıncı)
4. Güvenli çalıştırma adımları
5. Temizlik, ayar ve arıza müdahalesi — **LOTO zorunlu** adımlar
6. Yasaklar
7. KKD
8. Acil durumda
9. Yetkili operatörler (eğitim kaydına atıf)

## 6. Formlar

Sahada doldurulan formlar kısa, kutucuklu, okunur olmalı; kapak sayfası yok, tek
antet yeter. Sağlık verisi istenmez (tanı yerine "yaralanma türü / vücut bölgesi").
İş izni formu: iş tanımı, yer, tarih-saat aralığı, tehlikeler ve önlemler kontrol
listesi, gaz ölçümü (kapalı alan), yangın gözcüsü (sıcak iş), izin veren/alan/alan
sorumlusu imzaları, kapanış.

## 7. Yazım: sahada okunacak dil

İSG dokümanlarının okuru çoğu zaman operatördür. Prosedürler yöneticiye, talimatlar
operatöre yazılır: kısa cümle, etken çatı, teknik jargon yok, sayılarla ("1,8 m
üzerinde", "24 saat içinde", "her vardiya başında"). Yabancı uyruklu çalışan varsa
kritik talimatların çeviri ihtiyacını OKUBENI'ye yaz.
