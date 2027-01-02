# İçerik Rehberi: Her Dokümanda Ne Yazılır (EnYS)

## İçindekiler

1. Kapsam ve El Kitabı
2. Enerji Politikası
3. Prosedürler
4. Talimatlar
5. Word formları
6. Excel kayıtları ve planlar
7. Yazım: ölçülebilir enerji dili

Başlık iskeleti `scripts/iskeletler.json` içindedir ve değiştirilmez. Ortak dokümanları (`YS-PR-03`, `05`, `07`, `08`, `09`, `YS-FR-02`, `YS-FR-03`) `scripts/taslak.py` yazar. Burada yalnız elle yazılan belgelerin içerik çıtası vardır.

## 1. Kapsam (YS-EN-PL-00) ve El Kitabı (YS-EK-01)

Kapsam beyanı kalıbı:

> "[Unvan]'ın [adres] adresindeki [tesis ve binalar] sınırında yürüttüğü [ürün veya hizmet] faaliyetleri ile bu sınırda kullanılan [elektrik, doğal gaz, motorin…] için enerji yönetim sistemi."

Kapsam dokümanında ayrıca bulunur:

- Sınır tablosu: yer | faaliyet | enerji türleri | ana sayaç. Sınırın başladığı nokta sayaçla gösterilir.
- Ortak kullanılan, kiracıya verilen veya dışarıya satılan enerji ve ayrılma biçimi.
- Dış firmanın işlettiği enerji sistemleri ve kuruluşun bunlar üzerindeki yetkisi.
- Yükümlülük sonucu: üç yıllık ortalama, hangi eşik, hesap tarihi.
- Dışarıda bırakılan yer varsa nedeni. Enerji türü dışarıda bırakılmaz.

El kitabında kuruluşun enerji özeti (yıllık toplam, türlerin payı, önemli kullanımlar), süreçler, ekip ve göstergelerin adı yer alır. Sayılar `YS-EN-LS-01` ile aynıdır. Standart yeniden anlatılmaz. Mikro kademede bağlam, ilgili taraflar, iklim kararı ve kapsam burada yazılır.

## 2. Enerji Politikası (YS-EN-PL-01)

Tek sayfa, panoya asılabilir. İçinde altı şey vardır:

1. Firmanın işi ve başlıca enerji kullanımı, tek somut cümleyle.
2. Hedeflerin hangi çerçevede konacağı: hangi göstergeler, ne sıklıkla.
3. Bilgi ve kaynak sağlama sözü.
4. Yasal ve diğer şartlara uyma sözü.
5. Enerji performansını ve sistemi sürekli iyileştirme sözü.
6. Enerjiyi etkileyen satın alma ve tasarımda verimli seçeneği değerlendirme sözü.

Hedef yılı ve yüzdesi politikaya yazılmaz. Gözden geçirme sıklığı sayıyla verilir. Başka bir politikayla birleştiriliyorsa bu altı konu ayrı bir bölümde kalır.

## 3. Prosedürler

Her prosedürün "Uygulama" bölümünde adım tablosu bulunur: adım | yapılacak iş | sorumlu | kayıt | süre.

**YS-PR-01 Bağlam, risk ve fırsat.** İç ve dış konuların yılda bir ve büyük değişiklikte gözden geçirilmesi; iklim kararının gerekçesi; risk ve fırsatın `YS-EN-LS-07` listesine nasıl girdiği. Puanlama kuralı yazılır: olasılık × etki, 15 ve üstü Yüksek, 8–14 Orta, 7 ve altı Düşük; ölçek tanımları formun "Yöntem" sayfasındadır. Yüksek riskte iş, sorumlu ve termin zorunludur. Standardın puanlama istemediği, bunun firmanın seçtiği yöntem olduğu belirtilir.

**YS-EN-PR-01 Enerji gözden geçirmesi.** `enerji-gozden-gecirmesi.md` §2–5 ve §9'un firmaya uyarlanmış hâli: veri dönemi, çevrim katsayılarının kaynağı, önem oranı ve nedeni, potansiyel ölçütleri, fırsat sıralaması, yenileme zamanı. Firmadaki en büyük kullanım üzerinden bir hesap örneği verilir; veri yoksa örnek konmaz. Mikro kademede gösterge, ölçüm ve yasal şart bölümleri de buradadır.

**YS-EN-PR-02 Gösterge ve referans çizgisi.** Yöntem seçme tablosu, normalizasyon kararı, zayıf modelde yapılacak iş, çizginin değişme koşulları, değişikliği onaylayan unvan. Her önemli kullanımın göstergesi adıyla geçer.

**YS-EN-PR-03 Veri, ölçüm ve sapma.** Kim, hangi sayacı, hangi gün okur; eksik okuma nasıl doldurulur ve işaretlenir; cihazın doğruluğu nasıl gösterilir; sapma sınırı, inceleme süresi (öneri: 10 iş günü) ve sonucu onaylayan unvan.

**YS-EN-PR-04 Yasal şartlar.** Mevzuatın hangi kaynaktan, ne sıklıkla izlendiği; her ocak ayında TEP hesabı; değişikliğin belgelere işlenmesi; uygunluk değerlendirmesinin sıklığı ve kanıtı; mart sonu bildirimi ve etüt takvimi. Yükümlü olmayan firmada eşik takibi kalır, bildirim bölümü yazılmaz.

**YS-EN-PR-05 İşletme ve bakım.** Önemli kullanım → ölçüt → kontrol → bakım → talimat tablosu. Devreye alma, durdurma ve boşta bekleme kuralları. Dış firmanın uyacağı ölçütlerin sözleşmeye yazılması. Mikro kademede tasarım, satın alma ve değişiklik bölümleri buradadır.

**YS-EN-PR-06 Tasarım ve satın alma.** Hangi yatırımın forma girdiği (öneri: önemli kullanımı etkileyen veya yıllık tüketimi belirgin değiştiren her yatırım), karar öncesi zamanlama, ömür boyu maliyet hesabı, tedarikçiye bildirim metni, enerji sözleşmelerinin takibi.

**YS-PR-02 Değişiklik yönetimi.** Yeni hat, ekipman, vardiya veya enerji türü geldiğinde sorulacak dört soru: gözden geçirme yenilenecek mi, referans çizgisi etkileniyor mu, yeni işletme ölçütü gerekiyor mu, kimler eğitilecek?

**YS-PR-04 İletişim.** Konu | ne zaman | kime | nasıl | kayıt tablosu. Enerji sonuçlarının çalışanlara duyurulması ve önerilerin 30 gün içinde cevaplanması (öneri). Dışarıya enerji performansı açıklanacaksa kararı veren unvan yazılır.

## 4. Talimatlar

Bir sayfayı geçmez ve makinenin başında okunur. Sıra: ayar değeri ve aralığı, başlatma, çalışırken bakılacak gösterge, durdurma, sapma olursa ne yapılır, kime haber verilir.

| Talimat | Mutlaka bulunan bilgi |
|---|---|
| Basınçlı hava | Çalışma basıncı, üretim dışı kapatma, kaçak taraması, filtre ve kurutucu kontrolü |
| Kazan ve buhar | Çalışma basıncı veya sıcaklığı, baca gazı ölçümü, blöf, kondens dönüşü, yalıtım |
| Fırın ve kurutma | Isınma başlangıcı, bekleme sıcaklığı, kapı açık kalma süresi, şarj düzeni |
| Soğutma ve soğuk depo | Ayar sıcaklığı, kapı ve perde, buz çözme, kondenser temizliği |
| İklimlendirme ve aydınlatma | Yaz ve kış ayarı, çalışma saatleri, filtre, bölge anahtarları |
| Motor, pompa ve hatlar | Devir ayarı, boşta çalışma süresi, kayış ve yatak bakımı |
| Araç ve yakıt | Lastik basıncı, rölanti, rota, yakıt kaydı |

Ayar değeri firmadan alınır. Bilinmiyorsa `[DOLDURULACAK]` yazılır; katalogdan veya sektörden tahmin edilmez. Basınçlı kap, kazan ve elektrik işlerinde güvenlik kuralı enerji tasarrufundan önce gelir ve bu cümle talimatta yer alır.

## 5. Word formları

- **YS-EN-FR-01 Tasarımda enerji değerlendirmesi:** proje, etkilenen enerji kullanımı, planlanan kullanım süresi, en az iki seçenek, seçeneklerin yıllık ve ömür boyu tüketimi, seçim ve nedeni, şartnameye yazılan enerji şartı, devreye almada yapılacak ölçüm.
- **YS-EN-FR-03 Enerji sapması inceleme:** dönem, gösterge, beklenen ve gerçekleşen tüketim, veri doğru mu kontrolü, olası nedenler, bulunan neden, yapılan iş, sonucun ölçümü, uygunsuzluk açılacak mı, onay.
- **YS-EN-FR-04 Görevlendirme:** ekipteki unvanlar, görevler, yetkiler, raporlama sıklığı. Yükümlü kuruluşta enerji yöneticisi için ayrı bölüm: sertifika türü ve geçerliliği, bildirim tarihi. Kişi adı ve sertifika numarası firmada elle yazılır, üretilen dosyada alan boş bırakılır.

## 6. Excel kayıtları ve planlar

Sütunlar ve formüller `scripts/kayitlar_50001.py` ile gelir. Doldururken:

- **Gözden geçirme:** Her enerji türünün dönemi aynıdır. Kullanımların toplamı ile faturanın toplamı karşılaştırılır; %10'dan büyük fark (öneri) açıklanır. Kalan kısım "Diğer" adıyla görünür, saklanmaz.
- **Gösterge:** Referans verisi aylık girilir. "MODEL ZAYIF" veya "EKSİK VERİ" uyarısı varken iyileşme yüzdesi raporlara taşınmaz.
- **İşletme ölçütleri:** Her önemli kullanım en az bir satır ve ölçülebilir bir sınır taşır.
- **Yasal şartlar:** Yükümlü olmayan kuruluşta uygulanmayan satırlar silinmez; kapsama girmeme nedeni ve hesap tarihi yazılır.
- **Eylem planı:** Doğrulama yöntemi sütunu boş iş onaya sunulmaz. Kapanan işte ölçülen tasarruf, ölçülemiyorsa nedeni yazılır.
- **Satın alma:** Aynı alımın bütün teklifleri aynı kullanım süresi ve enerji fiyatıyla hesaplanır.
- **Hedef takibi (`YS-FR-06`):** Hedef, `YS-EN-LS-02` içindeki göstergeye adıyla bağlanır.

## 7. Yazım: ölçülebilir enerji dili

| Yazma | Yaz |
|---|---|
| Enerji verimli kullanılır. | Kompresör basıncı 6,5 barda tutulur; 7 barı geçerse bakım ustasına haber verilir. |
| Tüketim düzenli izlenir. | Elektrik sayacını bakım sorumlusu her ayın ilk iş günü okur. |
| Tasarruf sağlanmıştır. | Ocak–Haziran'da tüketim, aynı üretim için beklenenin %4 altında kaldı. |
| Gerekli bakımlar yapılır. | Hava filtresi 2.000 çalışma saatinde değiştirilir. |

Tablodaki sayılar örnektir; firmanın kendi değeri yazılır. Birim her sayının yanında durur. Tahmin edilen değer "tahmin" diye işaretlenir. "ÖEK, EnPG, EnRÇ" kısaltmaları belgede ilk geçtiği yerde açılır; sahada okunan talimatta kısaltma kullanılmaz.
