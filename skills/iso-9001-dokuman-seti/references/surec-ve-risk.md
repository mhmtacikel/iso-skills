# Süreç Yaklaşımı, Risk ve Fırsat Temelli Düşünme, Göstergeler

## İçindekiler

- 1. Süreç envanterini kurmak (4.4)
- 2. Süreç kartı ve etkileşim
- 3. Risk temelli ve fırsat temelli düşünme (6.1)
- 4. Kalite hedefi ↔ gösterge ↔ analiz zinciri (6.2, 9.1)
- 5. Değişikliklerin planlanması (6.3) ve kesinti senaryoları
- 6. Sık yapılan hatalar

Bu dosya `YS-KY-LS-01`, `YS-KY-LS-02`, `YS-FR-06`, `YS-KY-LS-14`, `YS-PR-01`,
`YS-PR-02` ve `YS-EK-01` süreç listesinin **içerik mantığıdır**. Madde özetleri için
`references/madde-4-10.md`.

---

## 1. Süreç envanterini kurmak (4.4)

1. Süreçleri madde başlıklarından değil **kuruluşun iş akışından** çıkar: müşteri
   talebinden teslim sonrasına kadar değer zinciri (ana süreçler), yön veren süreçler
   (yönetim) ve bunları besleyen süreçler (destek). Ek A.2: madde yapısı doküman yapısı
   için model değildir.
2. Süreç sayısını çalışan sayısı değil, işin çeşitliliği belirler. Sahibi, akışı ve
   göstergesi aynı olan işler tek süreçtir; biri farklıysa ayrı süreçtir.
3. Her süreç için sahibi (unvan), girdi kaynağı ve çıktı alıcısı, en az bir gösterge,
   ilgili risk numarası ve dokümante bilgi yazılır (`YS-KY-LS-01` Süreçler sayfası).
4. Dış kaynaklı süreçler envanterde kalır ("Dış Kaynaklı mı? = Evet") ve 8.4 kontrolüne
   bağlanır; kapsamdan çıkarılmaz.

Tipik süreç seti (üretim KOBİ'si — kuruluşa göre yeniden adlandır):

| Tür | Süreç | Ana gösterge örneği |
|---|---|---|
| Yönetim | Stratejik planlama ve YGG | Kalite hedeflerine ulaşma oranı |
| Ana | Satış ve sözleşme yönetimi | Teklif dönüş süresi (iş günü) |
| Ana | Tasarım ve geliştirme *(varsa)* | Takvimde tamamlanan tasarım aşaması oranı |
| Ana | Planlama | Plana uyum oranı |
| Ana | Satın alma ve dış kaynak | Tedarikçi ret oranı (ppm) |
| Ana | Üretim / hizmet sunumu | İlk seferde doğru oranı |
| Ana | Kalite kontrol ve serbest bırakma | İç ret oranı |
| Ana | Sevkiyat ve teslim sonrası | Termininde teslim oranı, garanti iade oranı |
| Destek | İnsan kaynakları ve yetkinlik | Eğitim planı gerçekleşme oranı |
| Destek | Bakım ve altyapı | Arıza kaynaklı duruş saati |
| Destek | Ölçüm kaynakları | Kalibrasyon süresi geçmiş cihaz sayısı |
| Destek | Doküman ve kayıt yönetimi | Revizyonu güncel olmayan saha dokümanı sayısı |

Hizmet kuruluşunda "üretim" yerine hizmet sunum adımları (ör. kurulum, destek,
eğitim verme) ve "kalite kontrol" yerine hizmet kabul/geri bildirim yazılır.

## 2. Süreç kartı ve etkileşim

- **Kart:** amaç, başlangıç-bitiş, girdiler-kaynakları, çıktılar-alıcıları, kaynaklar,
  kriter ve yöntemler, gösterge ve hedef, riskler, dokümante bilgi. `YS-EK-01`'de süreç
  kartları tablo olarak verilir, ayrı doküman açılmaz (İ).
- **Etkileşim:** `YS-KY-LS-01` Etkileşim Matrisi sayfasında her arayüz için aktarılan
  çıktı, kabul kriteri ve arayüz sorumlusu. El Kitabındaki süreç listesi bu matrisle uyumlu tutulur
  (`YS-EK-01`); haritadaki her ok matriste bir satırdır.
- **Değerlendirme (4.4.1 h):** süreç sahibi göstergeleri `YS-FR-06`'te izler; hedef
  altı sonuç DÖF veya risk aksiyonu doğurur.

## 3. Risk temelli ve fırsat temelli düşünme (6.1)

**2026 yapısı:** 6.1.1 belirleme bağlamı → 6.1.2 **riskler** (belirle, analiz et,
değerlendir, ele al) → 6.1.3 **fırsatlar** (belirle, analiz et, değerlendir, ele al).
2015'te 6.1.2 her ikisini birlikte ister; set iki ayrı sayfayla iki sürümü de karşılar.

| Adım | Risk (`YS-KY-LS-02` Riskler) | Fırsat (`YS-KY-LS-02` Fırsatlar) |
|---|---|---|
| Kaynak | 4.1 hususu, 4.2 şartı, süreç performansı, değişiklik, kesinti senaryosu, geri bildirim, tetkik | Bağlam, ilgili taraf ihtiyacı, kurumsal kabiliyet ve yetkinlik, izleme sonuçları, pazar, teknoloji, mevzuat (Ek A.6.1.3) |
| Analiz | Olasılık (1–5) × Etki (1–5) | Fayda (1–5) × Uygulanabilirlik (1–5) |
| Değerlendirme | Skor ≥ 15 Yüksek (aksiyon zorunlu), 8–14 Orta (aksiyon veya gerekçeli izleme), ≤ 7 Düşük (bilinçli kabul gerekçesi) | Skor ≥ 15 Yüksek (yıllık plana alınır), 8–14 Orta, ≤ 7 Düşük |
| Ele alma | Kaçınma, fırsat için riski alma, kaynağı ortadan kaldırma, olasılığı veya sonucu değiştirme, paylaşma, bilinçli kabul (2026 6.1.2 Not 2) | Yeni uygulama, yeni ürün/hizmet, ortaklık, gelişen teknoloji, girişim, müşteri ihtiyacına yanıt (2026 6.1.3 Not) |
| Orantılılık | KYS'nin amaçlanan sonuçlarına olası etkiyle orantılı (2015: uygunluğa etkiyle) | Bağlama uygun, istenen sonuçları destekler |
| Entegrasyon | "Entegre Edildiği Süreç" sütunu boş kalmaz | Aynı |
| Etkinlik | Yöntem + sonuç; 9.1.3 e ve 9.3.2 g'ye girer | Yöntem + sonuç; 9.1.3 f ve 9.3.2 h'ye girer |

Ölçek eşikleri kuruluşa uyarlanabilir; değiştirilirse `YS-PR-01` ve `YS-KY-LS-02` Yöntem
sayfası birlikte güncellenir (tutarlılık taraması ve bağımsız denetim bunu arar).

**Risk temelli düşünmenin sette görünür olduğu yerler** (yalnız risk listesi değil):
kontrol planında numune sıklığı (`YS-KY-PN-02`), tedarikçi kritikliği ve kontrol düzeyi
(`YS-KY-LS-06`), iç tetkik sıklığı (`YS-KY-PN-05`), kalibrasyon aralığı (`YS-KY-LS-07`),
sözleşme gözden geçirme derinliği (`YS-KY-LS-04`). Prosedürlerde bu bağlantı birer
cümleyle yazılır ("yüksek riskli süreç 6 ayda bir tetkik edilir").

## 4. Kalite hedefi ↔ gösterge ↔ analiz zinciri (6.2, 9.1)

```
Kalite politikası taahhüdü → Kalite hedefi (YS-FR-06) → Gösterge (YS-FR-06 Tanımlar sayfası)
  → Aylık sonuç (YS-FR-06 Ölçüm sayfası) → Analiz (9.1.3 a–h) → YGG girdisi (YS-FR-03)
  → Karar: iyileştirme (10.1), DÖF (10.2), risk/fırsat güncellemesi (6.1)
```

- Her kalite hedefinde gösterge formülü, başlangıç değeri, hedef değer, termin, sorumlu
  ve değerlendirme yöntemi bulunur (6.2.2 a–e). Başlangıç değeri bilinmiyorsa
  `[DOLDURULACAK: son 12 ay ortalaması]` yazılır; uydurulmaz.
- Göstergeler "termininde teslim", "ilk seferde doğru", "müşteri şikâyeti / 1.000
  teslimat", "tedarikçi ppm", "memnuniyet puanı" gibi formülü yazılabilir ifadelerdir.
- 9.1.3 analiz konuları (a–h) YGG tutanağında (`YS-FR-03`) satır satır bulunur; sayısal
  veri `YS-FR-06`'dan gelir, her konu için sonuç ve karar yazılır.

## 5. Değişikliklerin planlanması (6.3) ve kesinti senaryoları

- **Üç düzey değişiklik tek kayıtta:** KYS değişikliği (6.3: organizasyon, süreç,
  yazılım, kapsam), operasyonel değişiklik (8.1, 8.5.6: makine, malzeme, yöntem,
  tedarikçi) ve tasarım değişikliği (8.3.6). `YS-KY-LS-14` "Değişiklik Düzeyi" sütunuyla ayrılır.
- **2026 6.3 e–g:** her değişiklik için iletişim planı, etkinliğin hangi göstergeyle
  izleneceği ve sonuçların kim tarafından ne zaman gözden geçirileceği yazılır; değişiklik
  "uygulandı" diye kapatılmaz, gözden geçirme sonucu girilince kapanır.
- **Kesinti (6.1.2 Not 1, 8.2.1 e):** tek kaynaklı tedarik, kritik ekipman arızası, BT
  kesintisi, enerji kesintisi, salgın/afet senaryoları `YS-KY-LS-02`'de "Kesinti senaryosu"
  kaynağıyla değerlendirilir; Kurumsal'da `YS-KY-PN-07` her senaryo için alternatif kaynak,
  müşteriyi bilgilendirme kanalı, süresi ve yetkili rolü taşır. 22301 kapsamdaysa İSYS
  planlarına çapraz referans verilir, ikinci plan yazılmaz.

## 6. Sık yapılan hatalar

| Hata | Neden bulgu | Doğrusu |
|---|---|---|
| Süreç listesi = madde başlıkları ("7.5 süreci") | Ek A.2; süreç yaklaşımı yok | İş akışından süreç; madde eşlemesi `YS-EK-01` matrisinde |
| Her süreçte tek risk "personel hatası" | Analiz yok, jenerik | Süreç girdisi/çıktısı ve bağlam hususundan türeyen özgül risk |
| Risk ve fırsat tek tabloda, fırsat "riskin tersi" | 2026 6.1.2/6.1.3 ayrımı | Ayrı sayfa, ayrı ölçüt, ayrı aksiyon |
| Aksiyon var, etkinlik değerlendirmesi yok | 6.1.2 b 2 / 6.1.3 b 2 | Yöntem + sonuç sütunu ve YGG girdisi |
| Hedef "müşteri memnuniyetini artırmak" | Ölçülemez (6.2.1 b) | Gösterge, birim, başlangıç ve hedef değer, termin |
| Değişiklik kaydı yalnız onay imzası | 2026 6.3 e–g, 8.5.6 | İletişim, etkinlik izleme, sonuç gözden geçirme sütunları |
