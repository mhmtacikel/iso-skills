# İçerik Rehberi — Doküman Bazında Ne Yazılır (ÇYS)

Genel iskelet (kapak, revizyon, amaç, kapsam, tanımlar, sorumluluklar, uygulama,
ilgili dokümanlar, madde ilişkisi, kayıtlar, onay) `ideal-sablon.md` §3'te ve
`scripts/iskeletler.json`'dadır. Burada her ÇYS dokümanının **gövdesinde mutlaka
olması gerekenler** var.

## İçindekiler

1. Kapsam ve El Kitabı
2. Çevre Politikası
3. Prosedürler (`YS-PR-*` ve `YS-ÇY-PR-*`)
4. Planlar (Acil Durum, Sıfır Atık)
5. Talimatlar
6. Formlar
7. Excel kayıtlarının içerik çıtası
8. Yazım: ölçülebilir çevre dili

---

## 1. Kapsam (YS-ÇY-PL-00) ve El Kitabı (YS-EK-01)

Kapsam beyanı kalıbı (sertifikaya yazılacak cümle):

> "[Unvan]'ın [adres] adresindeki tesisinde yürütülen [ürün/hizmet] tasarımı,
> üretimi, depolanması ve sevkiyatı ile destek faaliyetlerine (bakım, atık
> yönetimi, atıksu ön arıtma, idari işler) ilişkin çevre yönetim sistemi."

Kapsam dokümanında ayrıca (4.3 a–e):

- Fiziksel sınırlar: adres(ler), ada/parsel veya OSB parseli, saha planına atıf.
- Organizasyonel sınırlar ve **kontrol/etki gücü**: kapsam içindeki dış kaynaklı
  prosesler (ör. arıtma tesisi işletmesi, yemekhane, bakım taşeronu) ve etkilenen
  ürün/hizmet yaşam döngüsü aşamaları.
- Çevre izni sınıfı (Ek-1/Ek-2), ÇED kararı, NACE kodu.
- Uygunluk yükümlülükleri ve 4.1 iç/dış hususlarla (iklim dahil, Amd 1:2024)
  bağlantı cümlesi.
- Kapsam dışı bırakılanlar ve gerekçesi (yalnız gerçekten kontrol dışı olanlar;
  `gorusme-rehberi.md` §3).

El Kitabı: kuruluş tanıtımı (gerçek veriler), süreç haritası, **madde → doküman
eşleme tablosu**, rol-sorumluluk tablosu (üst yönetim, ÇYS sorumlusu, çevre görevlisi
veya çevre danışmanlık firması, bölüm sorumluları, atık sahası sorumlusu, çalışanlar,
taşeronlar), doküman listesine atıf. Standardı yeniden anlatmaz.

## 2. Çevre Politikası (YS-ÇY-PL-01)

Bir sayfa, panoya asılabilir (`tek_sayfa`). 5.2'nin istediği:

- Kuruluşun amacına ve bağlamına (faaliyetlerin, ürün ve hizmetlerin doğası, ölçeği
  ve çevresel etkileri) uygunluk — tek somut cümle ("metal kaplama hattımızın
  atıksu, kimyasal ve enerji kaynaklı etkileri...").
- Çevre amaçları için çerçeve.
- **Çevrenin korunması** taahhüdü — kirliliğin önlenmesi **ve** bağlama özgü diğer
  taahhütler (sürdürülebilir kaynak kullanımı, iklim değişikliğinin azaltılması ve
  uyum, biyoçeşitlilik ve ekosistemlerin korunması — kuruluşa uyanları seç).
- **Uygunluk yükümlülüklerini yerine getirme** taahhüdü.
- ÇYS'nin **sürekli iyileştirilmesi** taahhüdü (çevre performansının artırılması için).
- Gözden geçirme sıklığı sayıyla; tarih + üst yönetim onayı; ilgili taraflara
  erişilebilirlik (web sitesi / giriş panosu).

45001 veya 9001 ile ortak politika ise çevre taahhütleri ayrı paragrafta ve
denetçinin bulabileceği madde listesi biçiminde.

## 3. Prosedürler

Her prosedürde akış tablosu (Adım | Faaliyet | Sorumlu | Girdi | Çıktı/Kayıt | Süre)
ve "Ölçüm ve izleme" bölümü bulunur.

**YS-PR-01 Bağlam ve Risk/Fırsat:** iç/dış hususlar (PESTLE + **çevresel durumlar**:
iklim, hava kalitesi, su kaynakları, biyoçeşitlilik, arazi kullanımı); ilgili taraf →
ihtiyaç ve beklenti → uygunluk yükümlülüğü mü (4.2 c) → nasıl karşılanıyor; iklim
kararı; risk/fırsatların boyut, uygunluk yükümlülüğü ve 4.1–4.2 kaynağına göre
ayrılması (6.1.1); `YS-ÇY-LS-02`'ye aktarım.

**YS-ÇY-PR-03 Çevre Boyutları:** `cevre-boyutlari.md`'nin tamamı burada yaşar:
kapsam (kontrol edilen + etki edilen), yaşam döngüsü bakış açısı, normal/anormal/acil
koşullar, kategoriler, seçilen yöntem (`puanlama` eşik 24 **veya** `filtre` beş soru —
`YS-ÇY-LS-01` Yöntem sayfasıyla birebir), önemlilik kuralları, gözden geçirme
tetikleyicileri (yeni ürün, proses, hammadde, tesis, mevzuat, olay, şikâyet) ve
sonuçların iletilmesi (6.1.2 son paragraf).

**YS-ÇY-PR-04 Uygunluk Yükümlülükleri:** kaynak (mevzuat.gov.tr, Resmî Gazete takibi,
OSB yönetmeliği, izin şartları, müşteri şartları, gönüllü taahhütler), takip sıklığı,
değişiklik → etki analizi → doküman revizyonu → bilgilendirme; **uygunluk
değerlendirmesi** (9.1.2): sıklık (yılda en az bir + izin/ölçüm/denetim sonrası),
yöntem (ölçüm raporu, beyan, saha kontrolü), sonuç kaydı ve "Uygun Değil" → DÖF.
Uygunluk durumu bilgisi ve anlayışının sürdürülmesi (9.1.2 c) için YGG'ye aktarım.

**YS-PR-04 İletişim:** 7.4.1 a–e tablosu: konu | ne zaman | kiminle | nasıl | kayıt.
Dış iletişimde uygunluk yükümlülüklerinin gerektirdiği bildirimler (atık beyanı,
emisyon/atıksu ölçüm sonuçlarının bildirimi, çevre kazası bildirimi — süreleri
`[TEYİT]` ile), ilgili taraf şikâyetlerine yanıt süresi sayıyla. Bilginin güvenilir
ve ÇYS'de üretilen bilgiyle tutarlı olması (7.4.1). Kayıt: `YS-ÇY-LS-11`.

**YS-ÇY-PR-07 Operasyonel Planlama ve Yaşam Döngüsü:** önemli boyutlara bağlanan
operasyonel kontrol tablosu (boyut → kontrol → talimat → izleme → sorumlu);
8.1 a–d yaşam döngüsü: tasarım/geliştirmede çevre şartları, satın almada şartlar,
dış tedarikçilere (yükleniciler dahil) iletilen şartlar, taşıma, kullanım, ömür
sonu ve nihai bertaraf hakkında bilgi verilmesi ihtiyacı. Mikro'da değişiklik ve
satın alma bölümleri burada birleşir (`B→`).

**YS-ÇY-PR-08 Atık Yönetimi:** atık türleri ve kodları envanterine (`YS-ÇY-LS-06`)
atıf; kaynağında ayrıştırma, geçici depolama alanı şartları, etiketleme, lisanslı
taşıyıcı/işleyici seçimi ve lisans geçerlilik kontrolü, Mobil Atık Takip Formu,
yıllık atık beyanı, atık yönetim planı (gerektiriyorsa), sıfır atık belgesi ilişkisi.
Atık hiyerarşisi (önleme → azaltma → yeniden kullanım → geri dönüşüm → geri kazanım →
bertaraf) karar kuralı olarak yazılır. Sayısal süreler ve miktar eşikleri
`mevzuat-kesisimi.md` teyit listesinden.

**YS-ÇY-PR-09 Kimyasal Yönetimi:** satın alma öncesi GBF incelemesi, envanter
(`YS-ÇY-LS-08`), depolama uyumluluğu, sekonder koruma (tava/set hacmi), etiketleme,
dökülme kiti yerleri, atık kimyasal ve boş ambalajın atık akışına geçişi.

**YS-ÇY-PR-10 Satın Alma ve Dış Kaynak:** 8.1'in istediği **kontrol türü ve kapsamı**
tablosu: dış kaynaklı proses | çevresel risk | kontrol türü (sözleşme şartı, taahhüt
formu, saha denetimi, belge kontrolü) | sıklık | kayıt. Tedarikçi değerlendirme
(`YS-ÇY-LS-10`) ve taşeron bilgilendirme (`YS-ÇY-FR-05`).

**YS-PR-02 Değişiklik Yönetimi:** planlı değişiklik (yeni ekipman, proses, hammadde,
yerleşim, mevzuat) → boyut/uygunluk etkisi → izin ihtiyacı (ÇED/çevre izni
değişikliği) → onay → kayıt (`YS-ÇY-LS-12`, `YS-ÇY-FR-04`); planlanmamış değişikliğin
sonuçlarının gözden geçirilmesi. 2026 geçişinde 6.3 ile eşlenir (`gecis-2026.md`).
Diğer setlerde olduğu gibi ortak `YS-` dokümanıdır; 9001, 45001 veya 27001 ile entegre
sette tek `YS-PR-02` yazılır ve çevre adımları (boyut/uygunluk etkisi, izin ihtiyacı)
onun çevre bölümü olur.

**YS-ÇY-PR-12 Acil Duruma Hazırlık:** senaryo listesi (`YS-ÇY-LS-09`: döküntü, yangın
söndürme suyu, arıtma arızası, baca filtre arızası, sızıntı, sel/aşırı hava —
iklim bağlantısı), önleyici/azaltıcı önlemler, müdahale ekipmanı, ilgili taraflara
bilgi ve eğitim, **periyodik test/tatbikat** (sayı ve sıklık), olay sonrası gözden
geçirme (8.2 a–f).

**YS-ÇY-PR-13 Enerji, Su ve Sera Gazı:** tüketim izleme (`YS-ÇY-LS-07`), yoğunluk
göstergeleri (birim ürün başına kWh, m³), hedeflere bağlantı, sera gazı envanteri
kapsamı (Kapsam 1–2; 7552 / SKDM / Sera Gazı İzleme yükümlülüğü varsa `[TEYİT]`).

**YS-PR-06 İzleme ve Ölçme:** ne izlenir (önemli boyutlar, uygunluk yükümlülükleri,
operasyonel kontroller, amaçlar), yöntem, ölçüm laboratuvarının yetkinliği (yetkili/
akredite laboratuvar), sıklık (`YS-ÇY-PN-03`), kalibrasyon, sonuçların değerlendirilmesi
ve iletilmesi (9.1.1).

**YS-PR-07 İç Tetkik / YS-PR-08 YGG / YS-PR-09 DÖF:** ortak Annex SL içeriği;
YGG girdilerinde 9.3 c (boyutlar, uygunluk yükümlülükleri, riskler), 9.3 d (amaçlara
ulaşma), 9.3 e (uygunsuzluk, izleme, uygunluk yükümlülüklerinin yerine getirilmesi,
tetkik) ve 9.3 f (ilgili tarafların şikâyetleri dahil iletişim) açıkça; çıktılarda
**stratejik yönle bütünleşme** ve iş süreçlerine entegrasyon fırsatları. DÖF'te çevre
olayı (döküntü, limit aşımı) ve sonuçlarının hafifletilmesi (10.2 a 2).

## 4. Planlar

**YS-ÇY-PN-01 Çevresel Acil Durum Planı:** senaryo başına: tetikleyici, ilk müdahale
adımları (rol bazında), ekipman ve yeri, haberleşme ağacı (rol + dahili hat), dış
bildirim (itfaiye, il müdürlüğü, OSB — `[TEYİT]` süreleri), müdahale sonrası atık
yönetimi, tatbikat programı. 45001 ile entegre ise İSG Acil Durum Planı'nın çevre eki.

**YS-ÇY-PN-06 Sıfır Atık Yönetim Planı:** sıfır atık sorumlusu (unvan), toplama
ekipmanı yerleşimi, ayrıştırma kategorileri, eğitim, Sıfır Atık Bilgi Sistemi
bildirimleri, belge seviyesi hedefi. Yalnız yükümlü veya gönüllü kapsamdaysa.

## 5. Talimatlar

Saha dilinde, tek sayfa, numaralı adımlar; her talimat: amaç (1 cümle), uygulama
yeri (bina/alan adı), adımlar, **yapılmaması gerekenler**, acil durumda ne yapılır,
sorumlu rol. Ör. `YS-ÇY-TL-01`: atık sahası haritası, renk/etiket kodları, kapasite
doluluğunda kime haber verilir. `YS-ÇY-TL-04`: günlük pH/debi kontrolü, kimyasal dozaj,
arıza halinde deşarjı durdurma yetkisi.

## 6. Formlar

Boş ama tesise kurgulanmış: alan adları, rol unvanları ve seçenek listeleri
profilden. `YS-ÇY-FR-01` olay formu: olay tipi, yer, tahmini miktar, ortam (toprak/
su/hava), ilk müdahale, dış bildirim yapıldı mı, kök neden, DÖF no. `YS-ÇY-FR-03`
tatbikat raporu: senaryo, katılımcı sayısı, süre ölçümleri, ekipman yeterliliği,
iyileştirme maddeleri.

## 7. Excel kayıtlarının içerik çıtası

- `Süreç No`: `YS-ÇY-LS-01` ve `YS-ÇY-LS-02`'de her satır bir süreç kartına bağlanır (SR-01).
- Onay: önemsiz boyutu süreç sahibi, önemli boyutun kontrolünü süreç sahibi ile üst yönetim
  birlikte onaylar (`YS-ÇY-LS-01` Yöntem sayfası, `YS-ÇY-PR-03`).
- `YS-ÇY-LS-01` boyut tablosu: her önemli boyut bir operasyonel kontrole, amaca veya
  izleme satırına bağlanır (`Bağlı Kontrol / Doküman` sütunu boş kalmaz).
- `YS-ÇY-LS-04` yasal liste: mevzuat adı + ilgili madde + yükümlülük + uygunluk kanıtı;
  RG tarih/sayı yalnız teyitli ise, değilse `[TEYİT]`.
- `YS-ÇY-LS-05` izinler: belge no, veriliş/bitiş tarihi gerçek değilse `[DOLDURULACAK]`;
  Kalan Gün formülü bozulmaz.
- `YS-ÇY-LS-06` atık envanteri: atık kodu (yıldızlı = tehlikeli), kaynak süreç,
  depolama yeri, lisanslı firma, aylık miktar. Miktarlar kullanıcı verisinden.
- `YS-FR-06` amaçlar: SMART; önemli boyut veya risk/fırsata bağlı; gösterge, başlangıç
  değeri, hedef değer, termin, kaynak, sorumlu, değerlendirme yöntemi (6.2.2 a–e).

## 8. Yazım: ölçülebilir çevre dili

| Yasak / zayıf | Doğru |
|---|---|
| "Atıklar uygun şekilde bertaraf edilir." | "Tehlikeli atıklar geçici depolama alanında en fazla [DOLDURULACAK: mevzuat süresi, TEYİT] gün tutulur ve lisanslı firmaya Mobil Atık Takip Formu ile teslim edilir." |
| "Çevreye duyarlı davranılır." | "Kompresör hattında kaçak kontrolü ayda bir yapılır; sonuç `YS-ÇY-FR-02`'ye işlenir." |
| "Gerekli ölçümler yapılır." | "Baca gazı emisyon ölçümü çevre izni şartındaki periyotta yetkili laboratuvara yaptırılır (`YS-ÇY-PN-03`)." |
| "Sürekli iyileştirme hedeflenir." | "2027 sonuna kadar birim ürün başına elektrik tüketimi 2026 değerine göre %5 azaltılır (`YS-FR-06`)." |

İngilizce terimler yalnız `Tanımlar` tablosunda parantez içinde; gövdede TS
terminolojisi: çevre boyutu, çevresel etki, uygunluk yükümlülükleri, yaşam döngüsü,
kirliliğin önlenmesi, çevresel durum.
