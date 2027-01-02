# Annex SL Çekirdek Haritası — Madde 4–10 Standartlar Arası Eşleme

## İçindekiler

- Katman 1 — Doğrudan birleşir (tek `YS-` dokümanı, çoklu madde referansı)
- Katman 2 — Ortak çerçeve, standarda özgü içerik
- Katman 3 — Neredeyse tamamen standarda özgü (Madde 8, ayrı belgeler)
- Kararı hızlı vermek için
- İklim değişikliği tadilatı (Amd 1:2024)

Bu dosya, kapsamdaki standartların Madde 4–10'unun nerede **birleştirilebileceğini**,
nerede **ortak çerçeve + standarda özgü içerik** gerektirdiğini ve nerede
**tamamen ayrışacağını** gösterir. Amaç: her standardın kendi `madde-4-10.md`
(veya eşdeğeri, örn. 42001'de aynı isimli dosya, 27701'de kendi referans seti)
dosyasını her standart için ayrı ayrı okuyup her biri için ayrı doküman yazmak yerine, tek geçişte doğru
kararı vermek.

Ölçek kademeleri (**Mikro**, **KOBİ**, **Kurumsal**) ile bayrak tanımları
(`Z` standart zorunlu / `M` mevzuat zorunlu / `İ` iyi uygulama) için
`references/olcek-ve-bayraklar.md`, ortak **`YS-`** kodlama kuralı için
`references/ideal-sablon.md` §4 esas alınır. Eski `EYS-` ön eki yerine yeni
kurulumlarda tüm ortak Annex SL dokümanları tek standartlı kurulumda da çoklu
standartta da aynı **`YS-`** ön ekini taşır.

**Bu dosya bir kısayoldur, kaynak değildir.** Kesin gereklilik metni, madde
numarası ve `Z` (zorunlu dokümante bilgi) işaretleri için her zaman kapsamdaki
standardın kendi `iso-*-dokuman-seti` skill'indeki referans dosyasına git ve
oradan doğrula — burada anlatılan "hangi madde nereye gider" mantığıdır, madde
metninin kendisi değil.

---

## Katman 1 — Doğrudan birleşir (tek `YS-` dokümanı, çoklu madde referansı)

Bu maddelerin çekirdek metni Annex SL'de neredeyse birebir aynıdır. Kapsamdaki
standart sayısı kaç olursa olsun **tek** doküman yaz, "Standart madde ilişkisi"
bölümünde her standardın kendi numarasını ayrı satırda listele.

**Kademe hücreleri (`olcek-ve-bayraklar.md`):** `✓` ayrı kontrollü doküman ·
`B→<KOD>` belirtilen dokümana birleştirilir · `–` bu kademede üretilmez.

| Kod | Doküman | Annex SL Maddesi | Bayrak | Mikro | KOBİ | Kurumsal | Standartlar arası fark |
|---|---|---|---|---|---|---|---|
| YS-PL-00 | Entegre Kapsam Dokümanı | 4.3 | Z | ✓ | ✓ | ✓ | Ortak tüzel kişilik/lokasyon çekirdeği + standarda özgü ekler (27001 SoA ref, 42001 YZ rolü, 27701 veri sorumlusu/işleyen, 50001 sınırlar ve enerji türleri) |
| YS-EK-01 | Entegre Yönetim Sistemi El Kitabı | 4.4 | İ | ✓ *(§3.1 çapa)* | ✓ | ✓ | Tek kitap tüm sistemi anlatır; mikroda birleştirilen `İ` konular için çapa dokümandır |
| YS-PL-01 | Entegre Yönetim Sistemi Ana Politikası | 5.2 | Z | ✓ | ✓ | ✓ | Ortak taahhüt + standart bazlı ayrı ilkeler (politika standarda özgü de ayrılabilir) |
| YS-LS-01 | Bağlam ve İlgili Taraflar Analizi | 4.1–4.2 | İ | B→YS-EK-01 | ✓ | ✓ | İklim değişikliği (Amd 1:2024) tek satırdır; ilgili taraflarda hangi tarafın hangi standartla ilişkili olduğu sütunla işaretlenir (27701'de ilgili kişi, 42001'de YZ süjesi dahil) |
| YS-LS-02 | Rol ve Sorumluluklar Matrisi | 5.3 | İ | B→YS-EK-01 | ✓ | ✓ | Ortak roller tek satır; standarda özgü roller (Veri Sorumlusu Temsilcisi, YZ Sistem Sahibi, Enerji Yöneticisi vb.) ek satır |
| YS-PR-01 | Genel Risk ve Fırsat Yönetimi Çerçeve Prosedürü | 6.1 | Z | ✓ | ✓ | ✓ | Ortak kriter ve ölçek çerçevesi; standarda özgü envanterler Katman 2'de kendi ön ekiyle yaşar |
| YS-PR-02 | Değişiklik Planlama ve Yönetimi Prosedürü | 6.3 | İ | B→YS-EK-01 | ✓ | ✓ | 42001 kapsamdaysa altı unsur (geri alma stratejisi dahil) ayrı alt bölüm olarak eklenir; 45001:2018'de 6.3 yoktur, aynı doküman 8.1.3'ü karşılar (İSG bölümü); 14001'de 8.1 (2026'da 6.3) çevre bölümü, 50001'de 6.3 (gözden geçirmeyi yenileme) ve 8.1 enerji bölümü olur |
| YS-PR-03 | Yetkinlik, Eğitim ve Farkındalık Prosedürü | 7.2–7.3 | İ | B→YS-EK-01 | B→YS-PN-01 | ✓ | Standarda özgü yetkinlik/eğitim (KVKK, YZ okuryazarlığı, İSG) tek süreçte modül olarak yürütülür |
| YS-PR-04 | İletişim Prosedürü | 7.4 | İ | B→YS-EK-01 | B→YS-EK-01 | ✓ | İç/dış iletişim kuralları ortak; standarda özgü bildirim kanalları (KVKK 72 saat, 22301 acil iletişim) ek satır |
| YS-PR-05 | Doküman ve Kayıt Kontrol Prosedürü | 7.5 | Z | ✓ | ✓ | ✓ | Tüm standartların doküman yaşam döngüsü tek prosedürde yönetilir |
| YS-PR-06 | Performans İzleme ve Ölçme Prosedürü | 9.1 | İ | B→YS-EK-01 | B→YS-EK-01 | ✓ | Ölçüm ve analiz yöntemi ortak; göstergeler `YS-FR-06` tablosunda standart bazında ayrılır |
| YS-PR-07 | İç Tetkik Prosedürü | 9.2 | Z | ✓ | ✓ | ✓ | Tek prosedür ve tek dönem; tetkikçi bağımsızlığı/yetkinliği kapsamdaki her standart için tanımlanır |
| YS-PR-08 | Yönetimin Gözden Geçirmesi Prosedürü | 9.3 | Z | B→YS-PR-07 | ✓ | ✓ | Ortak girdi başlıkları + her standardın performans özeti YGG gündeminde alt madde |
| YS-PR-09 | Uygunsuzluk ve Düzeltici Faaliyet Prosedürü | 10.1–10.2 | Z | ✓ | ✓ | ✓ | **Alt madde sırası (10.1/10.2) sürüme göre değişir** — madde adını esas al, "Standart madde ilişkisi" tablosunda her standart için doğru numarayı ayrı yaz |
| YS-FR-01 | Yetkinlik ve Eğitim Kayıt Matrisi | 7.2 | Z | ✓ | ✓ | ✓ | Standarda özgü yetkinlik boyutları (YZ okuryazarlığı, KVKK hukuki/teknik yetkinlik) ek sütun/satır olarak girer |
| YS-FR-02 | İç Tetkik Planı, Soru Listesi ve Raporu | 9.2 | Z | ✓ | ✓ | ✓ | **Ortak format: Excel** (tüm alt skill'lerde aynı); kapsamdaki standartların kontrol soruları tek dosyada sekmelenir |
| YS-FR-03 | YGG Tutanağı Formu | 9.3 | Z | ✓ | ✓ | ✓ | Tüm standartların YGG girdi ve kararları tek tutanakta kaydedilir |
| YS-FR-04 | Uygunsuzluk ve DÖF Takip Formu | 10.1–10.2 | Z | ✓ | ✓ | ✓ | "İlgili Standart" sütunu ile tüm DÖF kayıtları tek defterde izlenir |
| YS-FR-05 | Doküman Ana Listesi | 7.5.3 | Z | ✓ | ✓ | ✓ | Tüm setin tek listesi; "İlgili Standart(lar)" sütunuyla filtrelenir |
| YS-FR-06 | Hedef ve KPI Takibi | 6.2, 9.1 | Z | ✓ | ✓ | ✓ | Standarda özgü göstergeler (oltalama oranı, RTO gerçekleşme, model sapma, SLA uyumu, enerji performansı) ayrı satırlar |
| YS-PN-01 | Farkındalık ve Eğitim Planı | 7.3 | İ | B→YS-FR-01 | ✓ | ✓ | Standarda özgü farkındalık içerikleri (KVKK, BGYS, İSYS, sorumlu YZ) aynı planın modülleri olarak |
| YS-PN-02 | İletişim Planı | 7.4 | İ | B→YS-EK-01 | ✓ | ✓ | İç/dış paydaş iletişim matrisi tek planda toplanır |
| YS-PN-03 | Yıllık İç Tetkik Programı | 9.2 | Z | ✓ | ✓ | ✓ | Tek program, tek denetim döneminde çoklu standart tetkiki; madde satırının başında standart adı |

**Katman 1 sayısal özet (23 ortak Annex SL dokümanı):**
- **Mikro:** 14 ayrı doküman (yalnız `Z` + `YS-EK-01` çapa; 9 `İ`/`Z` başlık birleştirilir)
- **KOBİ:** 20 ayrı doküman (`YS-PR-03`, `YS-PR-04`, `YS-PR-06` birleştirilir)
- **Kurumsal:** 23 ayrı doküman (tam ortak çekirdek)

*(Not: Madde 5.1 Liderlik ve Taahhüt ile Madde 7.1 Kaynaklar ayrı şablon yerine `YS-FR-03` YGG tutanakları, bütçe/kadro kararları ve atama yazıları üzerinden kanıtlanır.)*

## Katman 2 — Ortak çerçeve, standarda özgü içerik (bağlı ama ayrı belgeler olabilir)

Madde numarası ve üst düzey gereklilik (kriter belirle, değerlendir, işle, kaydet)
ortaktır ama **neyin** değerlendirildiği standarttan standarda kökten değişir. Tek
tabloya sıkıştırmayı zorlama; ortak bir "Genel Risk ve Fırsat Yönetimi Çerçevesi"
(`YS-PR-01`) dokümanında kriterleri/ölçeği/rolleri bir kez tanımla, sonra her
standardın kendi kayıt setini (risk envanteri türü) ayrı ama **aynı düzende ve aynı
dille** yaz.

**Her standart için ayrı form, ayrı yöntem:**

| Standart | Risk formu | Yöntem |
|---|---|---|
| 27001 | `YS-BG-FR-03` | `YS-BG-PR-23` |
| 27701 | `YS-KV-FR-05` | `YS-KV-PR-22` |
| 42001 | `YS-YZ-FR-03` | `YS-YZ-PR-17` |
| 22301 | `YS-İS-FR-03` (önce iş etki analizi `YS-İS-FR-02`) | `YS-İS-PR-03` |
| 20000-1 | `YS-HY-FR-16` | `YS-HY-PR-18` |
| 14001 | `YS-ÇY-LS-01` çevre boyutları, `YS-ÇY-LS-02` risk ve fırsat | `YS-ÇY-PR-03` |
| 45001 | `YS-İG-LS-01` İSG riskleri, `YS-İG-LS-02` risk ve fırsat | `YS-İG-PR-03` |
| 50001 | `YS-EN-LS-07` risk ve fırsat; enerji gözden geçirmesi `YS-EN-LS-01` ayrı kayıttır | Formdaki `Yöntem` sayfası; gözden geçirme `YS-EN-PR-01` |
| 9001 | `YS-KY-LS-02` (risk ve fırsat ayrı sayfa) | Formdaki `Yöntem` sayfası |
| 10002 | `YS-MM-LS-05` | Formdaki `Yöntem` sayfası |

`YS-PR-01` yalnız ortak kuralları taşır: olasılık tanımı, seviye adları, kabul yetkisi, numara düzeni ve
gözden geçirme takvimi. Etki ölçütleri her standardın kendi yöntemindedir. Aynı olay iki standardı
etkiliyorsa her formda ayrı satır açılır; ortak önlem ve termin tek satırda yazılır, diğeri ona bağlanır.

| Madde | Ortak olan | 9001 | 27001 | 22301 | 27701 | 42001 | 20000-1 | 45001 | 14001 | 50001 | 10002 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 6.1.1 Risk ve fırsat | Süreç zorunluluğu | Süreç riskleri ve fırsatları; 2026'da eylemler KYS'nin amaçlanan sonuçlarına etkiyle orantılı (6.1.1) | Bilgi güvenliği riski | İş kesintisi riski | Kişisel veri riski | YZ riski | Hizmet sürekliliği/kapasite riski | İSG riski ve fırsatı (tehlike kaynaklı) | Boyut, uygunluk yükümlülüğü ve 4.1/4.2 kaynaklı risk ve fırsat (6.1.1) | Enerji performansını ve sistemi etkileyen risk ve fırsat (6.1) | Şikâyet süreci riski (kapasite, süre aşımı, kişisel veri, itibar) ve fırsatı (6.1) |
| 6.1.2/6.1.3 (numara standarda göre kayabilir) | Kriter + değerlendirme + işleme süreci zorunluluğu | 2026: riskler (6.1.2) ve fırsatlar (6.1.3) ayrı belirlenir, analiz ve değerlendirilir — `YS-KY-LS-02` ayrı sayfalar; 2015'te 6.1.2 eylem planlaması | Risk envanteri + SoA (Ek A karşılaştırması zorunlu) | Bu standartta ayrı: BIA madde 8.2'ye kayar (aşağı bak) | Veri işleme riski + DPIA tetikleyicisi | Risk **ve** sistem/kişi **etki** değerlendirmesi ikilisi (ikisi ayrı kayıttır, karıştırma) | Hizmet riski, tedarikçi riski | Tehlike belirleme + İSG risk değerlendirmesi (L-matris veya Fine-Kinney) ve yasal şartlar listesi (6.1.2–6.1.3) | Çevre boyutları ve önemlilik (6.1.2, puanlama veya filtre) + uygunluk yükümlülükleri (6.1.3) — ayrı kayıtlar | Enerji gözden geçirmesi (6.3), göstergeler (6.4), referans çizgisi (6.5) ve veri planı (6.6) | Karşılığı yok; şikâyet önceliklendirmesi madde 7.5'te (Katman 3) |
| 6.2 Hedefler | Ölçülebilir hedef tablosu zorunluluğu | Kalite hedefleri (ürün/hizmet uygunluğu ve müşteri memnuniyeti; 2026 6.2.1 a–h) | Bilgi güvenliği hedefleri | Süreklilik hedefleri (RTO/RPO'ya bağlanabilir) | Veri koruma hedefleri | Sorumlu YZ hedefleri (adillik, şeffaflık ölçütleri dahil) | Hizmet seviyesi hedefleri | İSG hedefleri (kaza/ramak kala, eğitim, periyodik kontrol uyumu) | Çevre amaçları (önemli boyut ve yükümlülüklere bağlı; 6.2.2 eylem planı) | Amaçlar ve enerji hedefleri; eylem planında tasarrufu doğrulama yöntemi (6.2) | Şikâyet yönetimi hedefleri (süre, ilk temasta çözüm, tekrar, memnuniyet — 6.2) |

**42001'e özgü not:** ISO/IEC 42001 madde 6'ya ek olarak kendi Annex A'sı yanında
**etki değerlendirmesini** risk değerlendirmesinden ayrı bir kayıt olarak ister
(kuruluşa etki vs. kişilere/topluma etki). Bunu 27001'in tek risk envanteri
kalıbına sıkıştırma — `iso-42001-dokuman-seti` skill'inin kendi ürettiği ayrı etki
değerlendirmesi kaydını olduğu gibi bırak, yalnızca çerçeve (kriter, ölçek, rol)
düzeyinde ortak dokümana (`YS-PR-01`) bağla.

## Katman 3 — Neredeyse tamamen standarda özgü (Madde 8, ayrı belgeler)

Annex SL Madde 8'in ortak metni yalnızca "işletim planlaması ve kontrolü,
kriterlerin belirlenmesi, planlı/plansız değişikliklerin kontrolü, dış kaynaklı
proseslerin kontrolü" der — **gerisi tamamen standarda özgü ektir.** Bunları
birleştirmeye çalışma; her biri kendi standardının skill'i tarafından, kendi
önekiyle üretilir. Entegre sistemde bu belgelerin ortak yanı yalnızca **biçim ve
ses**tir (bkz. `ghost-writer-tutarlilik-rehberi.md`), içerik değil.

| Standart | Madde 8 alt kapsamı | Tipik çıktı |
|---|---|---|
| 9001 | 8.2 Ürün ve hizmet şartları, 8.3 Tasarım ve geliştirme, 8.4 Dış kaynaklı süreç/ürün/hizmet kontrolü, 8.5 Üretim ve hizmet sunumu, 8.6 Serbest bırakma, 8.7 Uygun olmayan çıktı | Sözleşme gözden geçirme kaydı, tasarım proje dosyası, tedarikçi değerlendirme listesi, kontrol planı, kalibrasyon takip listesi, serbest bırakma ve uygun olmayan çıktı kayıtları (`YS-KY-`) |
| 27001 | 8.2 Risk değerlendirmesinin çalıştırılması, 8.3 Risk işleme planının uygulanması | Risk envanteri (tarihli), Risk İşleme Planı, SoA |
| 22301 | 8.2 İş Etki Analizi ve risk değerlendirmesi, 8.3 Süreklilik stratejisi, 8.4 Süreklilik planları, 8.5 Tatbikat programı, 8.6 Dokümantasyonun değerlendirilmesi | BIA raporu, strateji dokümanı, olay müdahale/iş sürekliliği planları, tatbikat programı ve raporları |
| 27701 | Veri işleme envanteri, DPIA, aydınlatma/rıza süreçleri, saklama-imha, yurt dışı aktarım, veri ihlali yönetimi | Envanter, DPIA formu, aydınlatma metinleri, ihlal prosedürü |
| 42001 | YZ sistem yaşam döngüsü kontrolü, veri yönetişimi, üçüncü taraf/tedarik zinciri | YZ sistem envanteri, model kartları, veri kökeni kayıtları, Ek A + SoA |
| 20000-1 | Hizmet portföyü/kataloğu, talep/olay/problem/değişiklik/sürüm/konfigürasyon yönetimi, kapasite ve süreklilik, tedarikçi yönetimi | Hizmet kataloğu, SLA/OLA, CMDB, süreç prosedürleri |
| 14001 | 8.1 Operasyonel planlama ve kontrol (yaşam döngüsü bakış açısı, dış kaynaklı prosesler), 8.2 Acil durumlara hazırlık ve müdahale; 9.1.2 uygunluk değerlendirmesi | Operasyonel kontrol talimatları, atık yönetimi, kimyasal envanteri, izin/lisans takibi, çevresel acil durum planı, izleme-ölçme planı |
| 50001 | 8.1 Önemli enerji kullanımlarının işletilmesi ve bakımı, 8.2 Tasarım, 8.3 Satın alma; 9.1.1 performans izleme ve 9.1.2 uygunluk değerlendirmesi | İşletme ölçütleri, sistem talimatları (kazan, basınçlı hava, soğutma), tasarım ve satın alma değerlendirmeleri, sapma incelemesi |
| 10002 | 7.1–7.9 Şikâyet yönetim sürecinin işletilmesi, 8.2–8.3 analiz ve şikâyetçi memnuniyeti (10001 modülünde davranış kodu) | Şikâyet kayıt-takip listesi, öncelik ve süre kuralları, yetki/eskalasyon matrisi, başvuru ve yanıt formları, memnuniyet ölçümü |
| 45001 | 8.1 Operasyonel planlama ve kontrol (tehlikelerin ortadan kaldırılması, değişikliklerin yönetimi, satın alma/yüklenici), 8.2 Acil durumlara hazırlık ve müdahale | İş izni, acil durum planı, saha ve makine güvenlik talimatları, yüklenici yönetimi, İSG risk değerlendirme tablosu |

## Kararı hızlı vermek için

1. Doküman "kim yapar, ne sıklıkla, nasıl kaydedilir" sorusuna standarttan
   bağımsız aynı cevabı veriyorsa → **Katman 1, birleştir (`YS-`).**
2. Süreç zorunluluğu ortak ama girdi/çıktı verisi standarda göre kökten
   değişiyorsa → **Katman 2, ortak çerçeve (`YS-PR-01`) + ayrı kayıt seti, aynı sesle.**
3. Doküman doğrudan bir standardın kendi Ek A'sından, kendi teknik alanından
   doğuyorsa (SoA, BIA, DPIA, model kartı, hizmet kataloğu) → **Katman 3,
   ayrı doküman, standardın kendi öneki.**

Bu üç sorunun cevabı belirsizse kullanıcıya sor — yanlış birleştirme (farklı
riskleri tek tabloya sıkıştırmak) yanlış ayırmaktan (aynı prosedürü her standart için
yeniden yazmak) daha tehlikelidir, çünkü ilkinde denetçinin bulacağı hata gizlenmiş olur.

## İklim değişikliği tadilatı (Amd 1:2024)

Şubat 2024'te ISO, Annex SL yapısındaki yönetim sistemi standartlarına aynı iki eklemeyi yaptı: 4.1'e "kuruluş iklim değişikliğinin ilgili bir husus olup olmadığını belirler", 4.2'ye "ilgili taraflar iklim değişikliğiyle ilgili gerekliliklere sahip olabilir" notu. Bu sette karşılığı: 27001:2022/Amd 1:2024, 22301:2019/Amd 1:2024, 20000-1:2018/Amd 1:2024, 42001:2023/Amd 1:2024, 45001:2018/Amd 1:2024, 14001:2015/Amd 1:2024 (14001:2026'da metne bütünleşik), 50001:2018/Amd 1:2024, 9001:2015/Amd 1:2024 (9001:2026'da metne bütünleşik). ISO 10002 Annex SL standardı değildir ve tadilat almamıştır; entegre sette iklim kararı ortak `YS-LS-01`'de verilir. 27701:2025 metnini kendi kaynağından doğrula; 27701:2019 27001'in eklentisidir, şartı 27001 üzerinden alır. Entegre sistemde bu iki ekleme **bir kez**, ortak Bağlam ve İlgili Taraflar Analizi'nde (`YS-LS-01`) karşılanır; gerekçeli "ilgili değildir" kararı da geçerlidir.

## ISO 9001:2026 ile madde sırası farkı

ISO 9001:2026 Uyumlaştırılmış Yapı'nın güncel sırasını kullanır: **10.1 Sürekli
iyileştirme, 10.2 Uygunsuzluk ve düzeltici faaliyet**; 6.1 de 6.1.1 genel, 6.1.2
riskler, 6.1.3 fırsatlar olarak ayrılır. Entegre sette 2015/2018/2019/2022 sürümündeki
standartlar kendi sırasını korur: 9001:2015, 14001:2015 ve 45001:2018'de 10.1 genel,
10.2 uygunsuzluk, 10.3 sürekli iyileştirme; 50001:2018'de 10.1 uygunsuzluk, 10.2 sürekli
iyileştirme (10.3 yoktur). Diğerlerinde sıra kendi `madde-4-10.md` dosyasından alınır.
Ortak `YS-PR-01` ve `YS-PR-09` dokümanlarının "Madde İlişkisi" tablosunda her standart
**kendi sürümünün** madde numarasıyla ayrı sütunda yazılır; tek bir numara bütün
standartlara uygulanmaz.
