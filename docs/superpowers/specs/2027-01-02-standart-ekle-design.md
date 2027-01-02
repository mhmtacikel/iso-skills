# 4.7.0 Standart ekle: tasarım

Durum: kullanıcı onayladı (2027-01-02). Seçilen yol: B (standart paketi). İlk standart: ISO 50001:2018 + Amd 1:2024.

## Amaç

Yeni bir ISO yönetim sistemi standardı, standart metninden başlayarak ve kullanıcının (baş tetkikçi) onayıyla, mevcut dokuz setle aynı kalitede bir `iso-…-dokuman-seti` skill'ine dönüşsün. Aynı iş ikinci standartta motora dokunmadan yapılabilsin.

## Hedef dışı

- Mevcut dokuz standardı pakete taşımak. Onlar olduğu gibi çalışır; çıktıları değişmez.
- Başkalarının kendi bilgisayarında standart eklemesi (C yolu).
- Standart metnini özetleyip dağıtmak, yapay çeviri yayımlamak.
- Form tanım dili. Hesaplı Excel formları kodla yazılmaya devam eder.

## Başarısızlık sayılacak durumlar

- Setin başka bir standarttan isim değiştirilerek üretilmiş gibi durması.
- Depoda standart metninden alınmış cümle bulunması.
- Kullanıcının onaylamadığı maddeye veya zorunluluğa dayanan içerik.
- Standart eklenince mevcut dokuz setten birinin çıktısının değişmesi.

## Yaklaşımlar

| Yol | Kazanç | Bedel | Sonuç |
|---|---|---|---|
| A. Kopyala ve uyarla | En hızlı | Motordaki dağınıklık kalır, başka standarttan cümle taşar | Elendi |
| B. Standart paketi | Tek yerde bilgi, eksik parça denetlenir, kullanıcı onayından geçer | Motora yükleyici eklenir | **Seçildi** |
| C. B + yerel kurulum | Sürüm beklenmez | İncelenmemiş set üretilebilir, güncelleme karmaşık | Sonra eklenebilir |

## Parçalar

### 1. Standart paketi

`_ortak/scripts/standartlar/iso-50001.json`. Motorla birlikte bütün skill'lere kopyalanır. Alanları, bugün dağınık duran bilginin karşılığıdır:

| Alan | Bugünkü yeri |
|---|---|
| kod, ad, sürüm, kısaltma (`EN`), sistem adı (`EnYS`) | `hafiza.py`, `surec.py` |
| maddeler: no, ad, ad_en, doküman, kanıt | `maddeler.json` |
| form soruları ve katıldığı ortak sorular | `soru_bankasi.json` |
| risk yöntemi, yöntem belgesi | `ys_risk.py` |
| el kitabı madde etiketleri, görsel anlamı | `ys_pptx.py`, `ys_gorsel.py` |
| sürdürme eşlemesi ve anahtar sözcükler | `surdurme.py`, `surdurme_esleme.json` |
| tetkik programı, eğitim kuralı, hazır metin farkları | `ortak_formlar.py`, `taslak.py`, `_ortak/taslaklar` |
| eski sürüm ve yasak ifade taraması | `tutarlilik_tarama.py` |
| İngilizce karşılıklar | `dil.json` |

### 2. Yükleyici

`standart_paketi.py` paketleri okur ve motorun bugünkü tablolarına ekler. Kurallar:

- Paket, yerleşik bir standardın kaydını değiştiremez; kod, kısaltma veya soru numarası çakışırsa durur.
- Paket bozuk veya eksikse hangi alan olduğunu söyleyerek durur; varsayılan uydurmaz.
- Motorun geri kalanı paketten gelen standartla yerleşik olanı ayırt etmez.

### 3. `iso-standart-ekle` skill'i

Depo içinde `.claude/skills/` altında durur: yalnız bu depoda çalışırken görünür. Release paketine ve kullanıcı kurulumuna girmez, çünkü sonucu depoya eklenen bir bakım aracıdır.

Akış ve kapılar:

| Adım | Çıktı | Geçiş koşulu |
|---|---|---|
| S1 Metni oku | Madde numaraları, başlıklar, kendi sözümüzle bir cümlelik gerek; atlanan sayfa listesi | Kullanıcı `Madde Onayı.xlsx` dosyasını onaylar |
| S2 Zorunlular | Maddeye bağlı zorunlu doküman ve kayıt listesi, bizim doküman karşılığı, ölçeğe göre durum | Kullanıcı onaylar |
| S3 Alan araştırması | Türk mevzuatı (resmî kaynak bağlantısı ve tarihi), sektör bilgisi, risk yöntemi önerisi | Kullanıcı özeti onaylar |
| S4 Paket ve skill | Paket dosyası, `SKILL.md`, rehberler, süreç kütüphanesi, form üreteci, çeviri | `standart_denetle.py` sıfır hata |
| S5 Deneme | Kurgusal firma: bilgi formundan K4'e tam set, entegre set, mevcut belge revizyonu | Tam test, farklı modelin incelemesi, sayfa sayfa bakış |

Onaylar dosyanın özetiyle birlikte saklanır. Onaydan sonra liste değişirse onay düşer (4.6'daki plan onayıyla aynı yöntem).

### 4. `standart_denetle.py`

- Paketin bütün alanları dolu; her madde en az bir dokümana ve kanıta bağlı; adı geçen her doküman listede var.
- Skill'de beklenen bütün dosyalar var; form üreteci, çeviri ve süreç kütüphanesi paketle aynı kodları kullanıyor.
- **Taşma:** Başka standardın kodu, kısaltması, mevzuatı veya özgün terimi geçiyorsa bildirir; bilerek verilen atıflar izin listesine gerekçesiyle yazılır.
- **Benzerlik:** Standart metni verilirse yeni dosyalarda art arda 8 veya daha çok ortak sözcük aranır. Madde başlıkları ve kurum adları sayılmaz. Rapor yalnız bizim dosyamızın satırını gösterir, standart cümlesini basmaz.
- **Özgünlük:** Yeni rehberlerin en yakın mevcut rehberle benzerliği ölçülür; yüksek çıkan bölüm listelenir.

## Standart metni

- Metin depo dışında durur. Yolu depoya, rapora ve commit'e yazılmaz; ham metin çıkarımı geçici klasörde kalır ve iş bitince silinir.
- Metin agy, Copilot veya başka dış servise gönderilmez. Metni okuyan adımları Claude yapar. Ajanlara yalnız onaylanmış madde listesi (kendi sözümüz), kod ve kurgusal veri gider.
- Taranmış PDF'te okunan her madde numarası içindekiler sayfasıyla karşılaştırılır; uyuşmazlık kullanıcıya sorulur.

## ISO 50001'de ilk bakış (standart metniyle doğrulanacak)

Setin özgün kısmı: enerji gözden geçirmesi, önemli enerji kullanımları, enerji performans göstergeleri, referans çizgisi ve normalizasyon, ölçüm planı, enerji etkin tasarım ve satın alma. Bunlar 14001'deki "kaynak tüketimi izleme" formunun genişletilmişi olarak değil, ayrı hesaplı formlar olarak kurulur. Geçerli sürüm, değişiklikler ve 5627 sayılı Kanun kapsamındaki yükümlülükler S1 ve S3'te güncel resmî kaynaktan doğrulanır; bu belgede kesin bilgi sayılmaz.

Kısaltma `EN`, sistem adı `EnYS`, doküman öneki `YS-EN-` önerilir.

## Aşamalar

1. **Altyapı:** paket biçimi, yükleyici, denetim betiği. Kurgusal küçük bir standartla (`iso-99999`, yalnız testte) sınanır. Dokuz standardın çıktısı öncesi ve sonrası karşılaştırılır. Standart metni gerekmez.
2. **S1–S3:** ISO 50001 metni okunur, üç onay alınır.
3. **S4:** içerik yazılır. Kod ve onaylı listeden türeyen metin ajanlara dağıtılır; üreten kendi işini denetlemez.
4. **S5:** deneme, düzeltme, sürüm notu. Yayın ayrıca onay ister.

## Kararlar (lider önerisi)

- Mevcut dokuz standart taşınmaz: kazancı az, bozma riski yüksek.
- Form tanım dili yazılmaz: basit listeler mevcut yardımcılarla kısa kodla çıkar, hesaplı formlar zaten kod ister.
- Skill ve altyapı aynı sürümde (4.7.0) çıkar: paket biçimi gerçek bir standartla denenmeden yayımlanmaz.
- 4.6.1 (Excel listelerine aktarım) 4.7'den bağımsızdır, sırası değişmez.

## Bilinen riskler

- Motorda listede olmayan gizli bir bağlantı çıkabilir. Karşılığı: kurgusal standartla bilgi formundan K4'e uçtan uca test.
- Kendi sözümüzle yazım anlamı kaydırabilir. Karşılığı: S1 ve S2'de madde madde kullanıcı onayı.
- Alan bilgisi zayıf kalabilir. Karşılığı: S3 araştırması ve kullanıcının içerik değerlendirmesi.
