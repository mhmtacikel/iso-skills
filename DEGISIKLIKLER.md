# 4.7.0 değişiklikleri

Onuncu standart eklendi: **ISO 50001 enerji yönetimi**. Yeni standart artık motor kodu değiştirilmeden, bir "standart paketi" ile eklenir.

## Yenilikler

- **`iso-50001-dokuman-seti`:** ISO 50001:2018 (+ Amd 1:2024) için görüşme, doküman planı, süreç kartları, prosedür ve talimatlar, 17 Excel formu ve denetim hazırlığı. Enerji verimliliği mevzuatı ve yükümlülük eşikleri işlenmiştir.
- **Hesaplı enerji formları:** Önemli enerji kullanımları, fırsat sırası, referans çizgisi (doğrusal model veya basit oran), aylık sapma, TEP yükümlülüğü ve ömür boyu maliyet Excel formülüyle hesaplanır. Zayıf model, eksik veri ve yinelenen gösterge numarası uyarı verir.
- **Risk ve fırsat listesi puanlıdır:** Olasılık × etki (5×5); 15 ve üstü Yüksek, 8–14 Orta, 7 ve altı Düşük.
- **Entegre set, ön analiz ve sürdürme 50001'i tanır:** 14001 ve 9001 ile ortak noktalar yazıldı. Enerji politikası ortak politikada birleşirse formlar ortak kodu gösterir.
- **Standart paketi (`_ortak/standartlar/iso-50001.json`):** Kod ön eki, maddeler, sorular ve risk ayarı tek dosyadadır. Sonraki standart için yöntem `.claude/skills/iso-standart-ekle` skill'indedir; madde listesi kullanıcı onayı olmadan içeriğe dönüşmez.

## Düzeltmeler

- `YS-FR-01` `05_Planlar` klasöründeyken de künyesi doldurulur.
- Süreç kartları `YS-FR-05`'te "Form" yerine "Süreç Kartı" türüyle yazılır.
- Tarama `[TEYİT]` ve `[TEYİT: …]` etiketlerini de sayar.
- Ek almış belge adı ("... Kaydına") artık kod–ad uyuşmazlığı sayılmaz.
- Denetçi rehberi yeni kurulan sistemde neyin eksik sayılacağını ve formül hücrelerinin nasıl okunacağını anlatır.
- Talimatın basım profili ve yalnız 9001, 10002 veya 50001 olan projede risk tablosu kuralı yönergelerde düzeltildi.

## Sınama

- Tam test, Windows: 2480 geçti, 4 atlandı, düşen yok. Linux: 2431 geçti, 53 atlandı, düşen yok (Excel isteyen testler Linux'ta atlanır).
- Form hesapları gerçek Excel'de kurgusal veriyle denendi: önem payı, doğrusal model, sapma, TEP ve risk puanı beklenen değerlerle aynı çıktı.
- Kurgusal bir döküm firması için iki set üretildi: yalnız 50001 (53 dosya) ve 9001 + 50001 (95 dosya). İkisi de K1, K2 ve K3 kapılarından geçti; taramada teslimi durduran hata kalmadı.
- İki setin de bağımsız denetim kararı "KALDI" oldu, bu yüzden K4 geçilmedi. Geçerli bulgular deneme verisindeki eksikler, firmanın dolduracağı alanlar ve genel kalan bölümlerdi; bir ret gerekçesi (sette olmayan belgeye atıf) dosyalarda doğrulanmadı.

## Bilinen sınırlar

- `ortak_formlar.py` iç tetkik programını bulamazsa üst klasörün tamamında arar. Orada aynı kodla başlayan başka bir `.xlsx` varsa onu doldurabilir; seti ayrı klasörde tutun.
- ISO 9001 ürün mevzuatı listesi künyesi boş hazır satırlarla gelir; firmaya uymayanlar silinir, kalanlar teyit edilir.
- Gerçek firmayla deneme yapılmadı.
- ISO 50001'in yeni baskısı olup olmadığı ISO sitesinden doğrulanamadı; ikincil kaynaklarda yeni baskı görülmedi. Set 2018 baskısına göredir.
- Çevrim katsayıları hazır verilmez; firma kaynağı ve tarihiyle girer.
- Doğrusal model tek değişkenlidir. Birden çok değişkenli model formda yoktur.
- Sıfır veya eksi girilen sıklık ile eksi TEP değeri formda ayrıca uyarılmaz.
- Enerji mevzuatına göre yükümlü kuruluşta ölçek otomatik yükselmez; profile elle en az `kobi` yazılır.
- `YS-EN-FR-01`, `YS-EN-FR-03` ve `YS-EN-FR-04` Word formlarının hazır üreteci yoktur; yönergeye göre yazılır.

# 4.6.0 değişiklikleri

Firmanın mevcut belgeleri artık sete işlenir. 4.3.0 "Bilinen sınırlar" bölümündeki dört kusur da düzeltildi.

## Yenilikler

- **Mevcut belgelerin revizyonu (`revizyon.py`):** Firmanın belgeleri artık yalnız değerlendirilmez, sete işlenir. Her belge için plan çıkar (koru, yerinde düzelt, yeniden yaz, birleştir, iptal); plan onaylanmadan üretim başlamaz. Yöntem: `references/revizyon.md`.
- **İzli ve temiz Word kopyası:** Küçük değişiklikler firmanın kendi dosyasında yapılır. Revizyon numarası yenilenir, eski onay, imza ve tarihler boşaltılır. Özgün dosya değişmez.
- **Eski kuralların izi:** Yeniden yazılan veya birleştirilen belgede eski süre, tutar, yetki ve istisnalar tek tek izlenir; K3 açık satır varken geçmez.
- **Plan uyarıları:** Antette yanlış kod veya kabul edilmemiş izlenen değişiklik varsa plan adımı bildirir.
- **Firma kodları ve tek set:** Korunan, düzeltilen ve yeni belgeler tek sette birleşir; yeni belgeler firmanın kodunu alır. Kod geçiş tablosu ve gözden geçirilecekler listesi üretilir.

## Düzeltmeler

- **Etki 5 eşiği:** Firmanın eşikleri artık profildeki isteğe bağlı `risk_etki5_esikleri` alanında durur (`olay` ve senaryoda aranan `anahtar` sözcükleri). K3, eşiğin yöntem belgesinde aynen geçtiğini denetler. Tarama (kural 30), eşiğe uyan senaryoda "Kuruluşa Etki" 5'ten küçükse uyarır.
- **İhlalde ilgili kişi:** Kurula 72 saatlik bildirimi anlatan prosedür, politika, plan veya talimatta etkilenen ilgili kişilere bildirim yoksa K3 geçmez. 27001 mevzuat tablosuna ilgili kişi ve veri işleyen satırları eklendi.
- **`YS-FR-05` değişiklik kaydı:** Mikro sette forma "Değişiklik Kayıtları" sayfası eklendi. Word belgesinde olmayan bir Excel sayfasına atıf varsa tarama uyarır (kural 32).
- **Karşılaştırma tarihi:** Varlık envanterine "Karşılaştırma Kaydı" sütunu eklendi. Kaydı olmayan "Son Karşılaştırma" tarihi yazılmaz; eski setlerde tarama uyarır (kural 31).
- **Saklama süresi:** "Belirtilmemiş" gibi sözle geçilen saklama süresi K3'ten geçmez.

## Sınama

- Tam test takımı: Windows'ta 2351 geçti, 2 atlandı; Linux'ta (WSL) 2307 geçti, 46 atlandı (45'i Excel gerektirir ve Windows'ta koşar).
- Kurgusal bir metal firmasının 12 eski belgesi uçtan uca işlendi: 2'si korundu, 5'i yerinde düzeltildi, 4'ünden 3 yeni belge yazıldı, 1'i iptal edildi. Özgün dosyalar değişmedi. Gerçek firma belgesiyle deneme yapılmadı.

## Bilinen sınırlar

- Excel listeleri bu sürümde korunur, içleri otomatik değiştirilmez; aktarım 4.6.1'e bırakıldı.
- Kişi adı denetimi yaygın ön adlara bakar; listede olmayan adı kaçırabilir.
- Antet, onay ve tarih değişiklikleri izli kopyada değişiklik olarak görünmez; yalnız metin değişiklikleri izlidir.
- Gövdede liste görünümlü "Rev. No" sütunları değiştirilmez. Resim imza, metin kutusu ve alan kodu elle yapılacak iş olarak yazılır.
- Resim ve PDF içindeki eski kodlar değiştirilemez; listelenir.
- Birleşik sette firmanın eski klasörleri ile yeni belgelerin klasörleri yan yana durur; klasörler tek düzene çevrilmez.
- PDF ve `.doc` belgelerin kuralları otomatik çıkarılmaz; hüküm izine elle yazılır.
- Hüküm izi, tablonun ilk satırında süre, yetki veya zorunluluk yoksa o satırı başlık sayar ve atlar.
- Parolalı, düzenleme kısıtlı veya açık izlenen değişikliği olan Word dosyası işlenmez; temiz kopya istenir.
- Kural 30 sözcük eşleştirir: eşiğin bütün `anahtar` sözcükleri geçmeyen senaryoyu kaçırır, olumsuz anlatımı ayırt etmez. Yalnız Türkçe formda ve "Kuruluşa Etki" sütununda çalışır.
- Kural 32 yalnız kodla birlikte ve aynı cümle parçasında yazılan atfı görür.

# 4.5.0 değişiklikleri

Yeni `iso-on-analiz` skill'i firmadan bilgiyi baştan toplar, birim ve süreçleri çıkarır ve madde bazlı GAP analizi yapar. Dokuz standart skill'i ve entegre skill yeni projede bu akışı kullanır.

## Bilgi formu ve görüşme

- `scripts/on_bilgi.py` iki aşamalı Excel formu basar: kısa başlangıç formu (organizasyon şemasıyla) ve birim formu. Dolu formu okur.
- Form basılmadan önce firma araştırılır (`on_bilgi.py arastirma`). Bulunan bilgi kaynağı ve tarihiyle ilgili sorunun altında gösterilir; firma "Doğru" seçer veya doğrusunu yazar. Seçilen standartlara dayanan en çok 10 özel soru "Size Özel Sorular" sayfasına yazılır. Kullanıcı özeti onaylamadan başlangıç formu basılmaz; firmanın doğrulamadığı bulgu cevap sayılmaz.
- Formun ilk sayfası nasıl doldurulacağını anlatır: altı adım, doldurulmuş örnek, "böyle olursa ne yapmalı" tablosu, terimlerin açıklaması ve hangi sayfayı kimin dolduracağı. Cevap hücreleri sarıdır, her tabloda örnek satır vardır. Örneğin üzerine yazılan cevap kaybolmaz, `oku` bunu bildirir.
- Sorular ortak soru bankasından (`scripts/soru_bankasi.json`) gelir. Görüşmede yalnız eksik ve çelişkili noktalar sorulur; bir turda en çok 15 soru.
- Aday süreç listesi firmanın iş akışı, birimleri ve standartların süreç kütüphanesinden kurulur; firma onaylar.
- Cevaplar proje profiline ve süreç kartlarına önizlemeden sonra işlenir. Dolu alan değiştirilmez.

## GAP analizi

- `scripts/gap_analizi.py` madde bazlı `GAP Tablosu.xlsx` ve kısa `GAP Raporu.docx` üretir, eksik dokümanları plana ekleyebilir.
- "Var" yalnız okunmuş belgeyle yazılır; firma beyanı (form cevabı veya tamamlanmış süreç kartı) en fazla "Kısmen" olur. Uygunluk yüzdesi verilmez.

## Kapılar ve basım

- `00_HAFIZA/on_bilgi.json` olan projede K1 ve K2 temel soruları denetler. K3 ve basım, bilgisi eksik dokümanı reddeder.
- Temel soruda "Bizde yok" cevabı soruyu kapatmaz; yalnız logo ve denetleyen kurum sorusunda kabul edilir.
- Envanter "Doldurulmuş", "New Folder" ve "Eskişehir" gibi klasörleri artık arşiv saymaz.

## Sınama

- Tam test takımı: Windows'ta 2015 geçti, 2 atlandı; Linux'ta (WSL) 1971 geçti, 46 atlandı.
- İki kurgusal firma başlangıç formundan GAP raporuna kadar yürütüldü: dokümanı olmayan bir yazılım firması (27001) ve eski dokümanları olan bir üretim firması (9001, 14001, 45001).

## Bilinen sınırlar

- Mevcut Word ve Excel dosyaları otomatik düzeltilmez; karar ve gerekçe GAP tablosuna yazılır.
- Tek birimli firmada birim başına 25 soru sınırı aşılabilir.
- GAP raporu 3 sayfaya uzayabilir.
- Serbest metindeki kişi adı yalnız "Sayın", "Bey" ve "Hanım" kalıplarıyla yakalanır; küçük harfle yazılan ad kaçabilir.
- Bir projede en çok 99 süreç olabilir.
- "Yasal risk" önceliğini betik atamaz; ajan mevzuat kaynağına bakarak işaretler.
- Formlar ve GAP çıktıları Türkçedir.
- Rapor belgelendirme denetiminin yerine geçmez.

## 4.4'ten 4.5'e geçiş

- `00_HAFIZA/on_bilgi.json` olmayan eski projede kapılar eskisi gibi çalışır; yalnız "ön bilgi kaydı yok" uyarısı yazılır.
- Kurulumu yenileyin (`python kurulum.py` veya eklenti güncellemesi); skill sayısı 13'tür.

# 4.4.0 değişiklikleri

27701 setindeki KVKK metinleri artık hukuki metin olarak, firmanın işleme envanterinden üretilir. Politika, prosedür ve kayıtlar değişmedi.

## Hukuki metinler

- `scripts/hukuki_metin.py` aydınlatma, açık rıza, veri işleyen ve ortak sorumlu sözleşmeleri, taahhütnameler, ihlal bildirimi, kısa metinler ve başvuru formunu basar.
- Amaç, veri, hukuki sebep, alıcı, saklama ve toplama yöntemi `YS-KV-LS-01`, yurt dışı aktarım `YS-KV-LS-04` dosyasından gelir. Firmaya özel bilgiler `00_HAFIZA/hukuki_cevaplar.json` dosyasında durur.
- Sözleşmelerde madde, fıkra ve bent düzeni kullanılır. Aydınlatma metinleri sade dildedir. Sayfada logo, doküman adı ve numarası bulunur.
- Yeni kodlar: `YS-KV-FR-14-01` ilgili kişiye ihlal bildirimi, `YS-KV-FR-15` kısa metinler, `YS-KV-FR-16` başvuru formu.

## Mevzuat

- Metinler 7499 sayılı Kanunla değişen m.6 ve m.9'a, 2026/347 (aydınlatma ve rıza), 2026/921 (biyometrik mesai takibi) ve 2026/2035 (e-posta denetimi) sayılı ilke kararlarına göre yazıldı. Kaynaklar ve son kontrol tarihi `references/hukuki-metinler.md` §5'tedir.
- Eski aydınlatma örneğindeki "m.11 haklarının tamamı sayılır" kuralı kaldırıldı; ilke kararı bunu istemiyor.

## Kontroller

- Boş veya toplu hukuki sebep, rıza ile başka sebebin karışması, dayanaksız yurt dışı aktarım, ucu açık amaç ve biyometrik mesai takibi varsa metin basılmaz.
- K4 taraması KVKK metinlerinde "okudum ve kabul ediyorum" gibi kalıpları ve 2024 öncesi hükümleri bloker sayar.

## Bağımsız denetim

Kurgusal bir firmanın 21 metnini, yazmayan ayrı bir model (Gemini) denetledi ve 30 bulgu yazdı. Düzeltilen başlıca noktalar:

- Ortak sorumlu mutabakatında rücu cümlesi ters anlam veriyordu; ek tabloda hukuki sebep sütunu yoktu.
- Aktarma amacı işleme amacından kopyalanıyordu. Artık her alıcı için ayrıca sorulur (`aktarim_amaci`).
- İhlal bildirimi, telefonu geçerli başvuru yolu gibi gösteriyordu.
- Kısa klozlar tam metinde olmayan amaçlara gönderme yapabiliyordu.
- İade edilen veride kalan kopyaların imhası ve sözleşme bittikten sonraki koruma açık yazıldı.

Ticari tercih olan öneriler (sorumluluk üst sınırı, denetim masrafı, itirazda fesih) metne konmadı; `references/hukuki-metinler.md` §4'te sorulacak konular olarak yazıldı. Model denetimi hukukçu incelemesinin yerine geçmez.

## Bilinen sınırlar

- Metinler taslaktır, hukukçu incelemesi gerekir. Betik, seçilen hukuki sebebin doğru olup olmadığını denetlemez.
- Metinler yalnız Türkçedir.
- Başvuru Tebliği'nin 2018'den sonra değişip değişmediği doğrulanamadı.

## 4.3'ten 4.4'e geçiş

- Envanterde veri kategorileri parantez içinde açılır: `Kimlik (ad, soyad)`. İnternet sitesi ziyaretçileri için "İnternet sitesi ziyaretçisi" grubu kullanılır.
- Elle yazılmış eski metinler `hukuki_metin.py kontrol` ile taranır.

# 4.3.0 değişiklikleri

Ortak `YS-` dokümanları artık her projede baştan yazılmaz, hazır taslaktan üretilir. 4.2 ile teslim edilmiş setler olduğu gibi kalır. Eski bir projede doküman yeniden üretilecekse aşağıdaki "4.2'den 4.3'e geçiş" bölümüne bakın.

## Taslaklar

- `YS-PR-03` eğitim, `YS-PR-05` doküman kontrolü, `YS-PR-07` iç tetkik, `YS-PR-08` YGG ve `YS-PR-09` DÖF prosedürleri `scripts/taslak.py` ile üretilir. Standart farkları ve Mikro kademedeki birleştirme kendiliğinden yapılır.
- Ajan yalnız firmaya özel alanları cevaplar. Cevaplar `00_HAFIZA/taslak_cevaplari.json` dosyasında durur.
- Elle değiştirilen kaynak dosyanın üzerine yazılmaz.
- `YS-FR-02` iç tetkik soru listesi ve `YS-FR-03` YGG tutanağı `scripts/ortak_formlar.py` ile üretilir.
- `YS-FR-05` ana listesindeki iç dokümanlar profilden dolar. Yazılmamış doküman "Taslak" görünür.
- Hazırlayan ile kontrol eden aynı unvan olamaz. "Bu yıl", "geçen yıl" gibi eskiyen ifadeler reddedilir; yıl rakamla yazılır.

## K3

- Cevaplanmamış `[FİRMAYA ÖZEL: …]` alanı kalırsa K3 geçmez.
- Firmanın unvanını, sistemini, yerini veya sürecini anmayan, örneği kopyalayan ya da iki yerde aynen kullanılan cevap reddedilir.
- Risk yöntemini anlatan belge olasılık, etki, seviye ve kabul tablolarını risk formuyla aynı kaynaktan basar. Elle yazılmış risk seviyesi tablosu, farklı seviye adı ve farklı etki 5 kuralı reddedilir. Denetim sözcük kalıbına bakar, her çelişkiyi yakalamaz.

## Tetkik programı

- Yıllık iç tetkik programı ve kapsam matrisi `tetkik_plani` alanından ve süreç kartlarından dolar. Sürecin sahibi ve süreç kartında adım yürüten kişi o sürece tetkikçi yazılamaz. Uygun unvan yoksa `Dış tetkikçi` yazılır.
- Gerçekleşen tarih, bulgu, rapor no ve tarafsızlık beyanı boş kalır; tetkikten sonra yazılır.

## Excel formları

- `scripts/form_doldur.py` ile formun başlıkları görülür, satırlar JSON dosyasından yazılır. Bütün Excel formlarında çalışır.
- Yazılamayan bir değer varsa dosya hiç değişmez.

## 4.2'den 4.3'e geçiş

- Süreci ve tetkik programı olan projede `taslak_cevaplari.json` dosyasına `tetkik_plani` eklenir.
- Risk yöntemi belgesindeki elle yazılmış tablolar silinir, yerine `{{tablo:risk_…}}` işaretleri konur.
- Birden çok risk standardı olan projede her standardın kendi yöntem belgesi planda bulunur (ör. `YS-BG-PR-23`, `YS-KV-PR-22`). Eksikse K3 kodunu yazar.

## Ölçüm

Aynı senaryo (`P6`, yalnız ortak dokümanlar) aynı modelle 4.2.0 ve 4.3 için üçer kez koşuldu. Setleri, hangisinin hangi sürümden geldiğini bilmeyen ayrı bir denetçi inceledi.

| | 4.2.0 | 4.3 |
|---|---|---|
| Çıktı token (ortalama) | 44.677 | 23.221 |
| Önbellekten okuma (ortalama) | 2,04 M | 0,77 M |
| Denetim bulgusu (set başına) | 24–29 | 20–21 |
| Yüksek önemde bulgu (set başına) | 1–4 | 0 |
| Tarama blokeri (koşu başına) | 7 | 19 |

- Blokerlerin hepsi, bu senaryoda üretilmesi istenmeyen 7 dokümana verilen atıftır (`YS-PR-01`, `YS-LS-03` gibi). 4.3 metinleri bu dokümanlara daha çok yerde atıf verir. İki sürümün tam setinde bloker yoktur.

- **Tam sette kazanç gösterilemedi.** ISO 27001 tam seti her sürümle birer kez üretildi. İlk denetim paketine kadar çıktı token 4.2.0'da 106.915, 4.3'te 120.030 oldu. Tek koşu iki yönde de kanıt değildir.
- Aynı iki tam sette toplam bulgu 25'ten 29'a çıktı, yüksek önemde bulgu 5'ten 3'e indi. Yalnız ortak dokümanlarda bulgu 11'e karşı 10'dur.
- Risk tabloları ve tetkik programı eklendikten sonra her senaryo birer kez daha koşuldu. Çıktı token tam sette 132.486, dar senaryoda 25.250 oldu.
- Son tam sette bloker 0'dır. Risk prosedürü ile formun tabloları aynı çıktı, 8 sürecin hepsi programda yer aldı. Denetimde 31 bulgu yazıldı: ortak dokümanlarda 10 (yüksek 0), diğerlerinde 21 (yüksek 5).
- Beş yüksek bulgudan biri, süreçte adım yürüten kişinin tetkikçi yazılmasıydı. Bu koşudan sonra düzeltildi, set yeniden üretilmedi. Diğer dördü "Bilinen sınırlar" bölümündedir.

## Bilinen sınırlar

- Taslaklar yalnız Türkçedir. İngilizce projede bu dokümanlar önceki yöntemle yazılır.
- Politikalar, risk yönteminin tablolar dışındaki metni ve standarda özgü dokümanlar taslak kapsamında değildir. Son 27001 denetiminde bu metinlerde dört yüksek bulgu çıktı, teslimden önce bakılmalıdır:
  - Risk formundaki etki puanı, prosedürde yazılan Etki 5 eşiğine uymayabiliyor.
  - İhlal prosedüründe ilgili kişiye bildirim eksik kalabiliyor.
  - Değişiklik kaydı için `YS-FR-05` formunda olmayan bir sekmeye atıf verilebiliyor.
  - Varlık envanterinde "Son Karşılaştırma" tarihi, karşılaştırma yapılmadan doldurulabiliyor.
- Tetkik programı yalnız kendi program dosyası olan setlerde dolar: 9001, 14001, 27001, 45001, 10002. 22301, 20000-1, 27701, 42001 ve entegre projede (`YS-PN-03`) dosya hazır üretilmez.
- İngilizce projede tetkik programı doldurulmaz; komut bunu bildirir.
- `taslak_cevaplari.json` içindeki `tarih` yeni yıla geçince önceki yılın `tetkik_plani` satırları reddedilir; plan yeni yıla göre yazılır.
- 9001, 14001, 45001 ve 10002 program formunda ölçüt ve kapsam sütunu yoktur; komut bunu bildirir.
- `YS-PR-01` başka bir dokümanla birleştirildiyse risk tabloları denetlenmez. Hiçbir belge denetlenemezse K3 uyarı yazar.
- İngilizce entegre projede risk tabloları her zaman basılamayabilir; K3 bunu uyarı olarak yazar.

# 4.2.0 değişiklikleri (2026-12-30)

Yeni skill: `iso-surdurme`. Set teslim edildikten sonraki işleri yürütür. 4.1 ile üretilmiş setlerde bir şey değiştirmek gerekmez.

## Sürdürme

- **Durum:** ölçülmemiş veya hedef dışı KPI, açık ya da termini geçmiş DÖF, yapılmamış iç tetkik ve YGG tek raporda görünür.
- **Takvim:** denetim tarihinden geriye doğru iş, sorumlu unvan ve son tarih listesi çıkar.
- **Hazırlık:** YGG girdileri gerçek kayıtlardan, tetkik soruları süreç kartlarından hazırlanır. Karar, bulgu ve sonuç alanları boş kalır.
- **Doldurulmuş örnek:** iç tetkik, DÖF, KPI ve YGG formlarının firmanın kendi süreç, unvan ve sistemleriyle doldurulmuş örnekleri üretilir. Örnekler birbirini izleyen tek bir hikâyedir ve neden öyle yazıldığını açıklar.
- Örnekler set klasörüne girmez; `05_ORNEKLER` altında, her sayfada "ÖRNEKTİR, KAYIT DEĞİLDİR" bandıyla durur. Setteki asıl formlar boş kalır.
- Bilgiler `00_HAFIZA/surdurme.json` ve `00_HAFIZA/ornek_senaryo.json` dosyalarında tutulur.

## ISO 27001

- Yeni rehber `references/mevzuat-kesisimi.md`: mevzuat yükümlülüklerinin madde, Ek A kontrolü ve doküman karşılığı, resmî kaynak bağlantısı ve kontrol tarihiyle.

## Bilinen sınırlar

- `iso-surdurme` bu sürümde yalnız Türkçe projelerde çalışır.
- Proje profili olmayan, başka yöntemle hazırlanmış setlerde çalışmaz.
- Tetkik programı örneği yalnız ISO 9001, 14001, 27001, 45001 ve 10002 setlerinin kendi program dosyası için üretilir. Başka kodlu program dosyası (ör. entegre setteki `YS-PN-03`) adıyla bildirilir, örneği üretilmez.
- Kişi adı denetimi unvan alanlarını ve "Sayın" gibi hitapları yakalar; cümle içinde geçen çıplak adı yakalamaz.

## Gereksinim

- Gereksinim 4.1 ile aynıdır.

# 4.1.0 değişiklikleri (2026-12-30)

Uygulanabilirlik beyanı ile madde karşılama tek dosyada birleşti, el kitabı standart maddelerine göre yeniden kuruldu. 4.0 ile üretilmiş bir sette kaldırılan eski dosyalar durursa K4 geçmez. Eski bir projeye devam etmeden önce aşağıdaki "4.0'dan 4.1'e geçiş" bölümünü okuyun.

## Tek beyan: `YS-LS-03`

- **`YS-LS-03 Uygulanabilirlik Beyanı ve Madde Karşılama Listesi`** bütün standartların maddelerini ve Ek A kontrollerini tek dosyada toplar. Sette Ek A kontrolü yoksa adı `Madde Karşılama Listesi` olur.
- Sayfaları: Bilgi, Ana Maddeler, kapsamdaysa 10002 maddeleri, her Ek A için ayrı sayfa ve formüllü Özet. Birden çok standardın ortak maddesi tek satırdır.
- Dahil etme gerekçesi, risk numarası ve işleme faaliyeti profilden gelir. Yazılmayan gerekçe `[DOLDURULACAK: …]` kalır; genel gerekçe üretilmez.
- 27701'de kuruluşun rolü gereği uygulanmayan kontroller silinmez, gerekçesiyle "Uygulanamaz" görünür. El kitabı ve K2 de aynısını gösterir.
- Süreç kaydı olan projede süreci de dokümanı da olmayan kontrol "Uygulanmıyor" yerine "Karşılıksız" görünür; K2 ve K4 geçmez.

## El kitabı

- **Petek artık standart maddesidir.** Tek sunumda ana harita, bölüm açılışları, madde slaytları, Ek A tabloları ve dizinler vardır. Ayrı kontrol sunumu ve süreç haritası slaytı kalktı; süreçler 4.4 altında tabloda görünür.
- 5.3 altında organizasyon şeması çizilebilir.
- Kapak ve bölüm açılışlarına onaylı görsel verilebilir; verilmezse petek deseni çizilir.

## Word ve Excel

- Numaralı liste her seferinde 1'den başlar. Talimatın numaralı alt başlığı "Adım 1:" olur.
- Talimatta "Ön Koşullar ve KKD" başlığı yalnız ISO 45001 kapsamdaysa yazılır. Kaynakta iki biçim de geçer.
- Excel'de tarih sütunları GG.AA.YYYY görünür. Uzun metinli satır yüksekliği metne göre ayarlanır.
- Bilgi sayfası bütün görünür sayfaları bağlantıyla listeler. `YS-FR-06` bilgi sayfasında kapsam metni ve standartların yılıyla yazılmış adı bulunur.
- 27701: `YS-KV-LS-04` içine "İfşa Kayıtları", `YS-KV-LS-10` içine (27001 de kapsamdaysa) "Güvenlik Olayları" sayfası eklendi.
- YZ etki değerlendirmesine atıf yapan 27701 notları yalnız 42001 kapsamdaysa yazılır.

## Tarama

- **Kural 28 (bloker):** sette kaldırılan eski dosya veya aynı kod ve dilde ikinci dosya varsa. Adı `_` ile başlayan klasör sayılmaz.
- **Kural 29 (uyarı):** Excel kayıtları birbirini tutmuyorsa: işleme faaliyeti, yurt dışı aktarım, saklama, tedarikçi, etki değerlendirmesi, risk, varlık ve beyan.

## Rehberler

- Denetçi rehberi: bulgudaki alıntı güncel dosyada aranır, "geçti" kararı bulgular doğrulanmadan yeterli sayılmaz, sonradan değişen yerler için fark denetimi yapılır.
- Çalışma ortamı: eşitlenen klasörde üretim ve elle değiştirilen dosyanın korunması.

## 4.0'dan 4.1'e geçiş

Eski dosyalar kendiliğinden silinmez veya dönüştürülmez. Elle yazdığınız gerekçe ve kanıtları önce profile taşıyın, seti yeniden üretin, eski dosyaları `_arsiv` gibi adı `_` ile başlayan bir klasöre alın.

| 4.0 | 4.1 | Ne yapılır |
|---|---|---|
| `YS-BG-LS-02` | `YS-LS-03`, "27001 Ek A" sayfası | Gerekçe ve risk numarası `madde_kaydi[]` listesine yazılır; eski dosya arşive alınır |
| `YS-KV-LS-11` | `YS-LS-03`, "27701 Ek A" sayfası (2019'da A ve B) | Aynı; işleme faaliyeti `faaliyet_no` alanına |
| `YS-YZ-LS-01` | `YS-LS-03`, "42001 Ek A" sayfası | Aynı |
| `YS-SN-01 Kontroller Eki` | `YS-EK-01 El Kitabı` | El kitabı yeniden üretilir; eski dosya arşive alınır |
| `YS-LS-03 Madde Karşılama Matrisi`, `07_Denetim_Hazirlik` | `YS-LS-03 Uygulanabilirlik Beyanı ve Madde Karşılama Listesi` (Ek A yoksa `Madde Karşılama Listesi`), `04_Formlar_ve_Listeler` | Yeni dosya üretilir; eski adlı dosya arşive alınır |
| `YS-KV-LS-01` "DPIA Gerekli mi" sütunu | "Etki Değerlendirmesi Gerekli mi" | Doldurulmuş formda bir şey yapmak gerekmez; tarama eski başlığı da okur |

El kitabı metni önce `<proje_klasoru>/03_YS_DOKUMANLARI/_kaynak`, yoksa `<proje_klasoru>/_kaynak` altında aranır; başka yerdeyse `--kaynak` verilir.

### Yeni isteğe bağlı profil alanları

`madde_kaydi[].gerekce`, `risk_no`, `faaliyet_no`; `standartlar[].rol`; `organizasyon[]`; `kurumsal_kimlik.sunum_gorselleri`; `secenekler`; `risk_kabul_ust_yonetim_rolleri`. Ne yazıldığı ve alan yokken ne olduğu `references/surec-temelli-yapi.md` §9'dadır. 4.0 profili aynen okunur. Profildeki `dokumanlar[]` planında ve süreç dosyalarında kaldırılan kodlar kaldıysa silin veya `YS-LS-03` / `YS-EK-01` yazın.

## Bilinen sınırlar

- Word, Excel ve PowerPoint çıktısının görünümü her durum için gözle denetlenmedi. Teslimden önce dosyaları açıp bakın.
- Excel satır yüksekliği bir tahmindir. Sonradan daha uzun metin yazılırsa satır kendiliğinden büyümez. Hazır boş satırların altına eklenen satırlara tarih biçimi uygulanmaz.
- Ek A sayfalarında "Açıklama" sütunu yoktur; bir kontrolün neden "Kısmen" olduğu o sayfada görünmez.
- El kitabının Ek A tablolarında aynı süreç cümlesi birçok satırda yinelenebilir.
- `risk_kabul_ust_yonetim_rolleri` 45001'in kendi risk formunda uygulanmaz.
- Kural 29 yalnız uyarır. Envanterin "Ön Değerlendirme" sayfasını ve 27701:2019 beyanını denetlemez. Formülle değer çekilen hücreleri boş sayar.
- `--rol` ile profildeki `standartlar[].rol` farklı verilirse beyan komut satırını, el kitabı ve K2 profili gösterir; uyarı basılmaz.

## Gereksinim

- Gereksinim 4.0 ile aynıdır.
- `MOTOR_SURUM` 4.1.0.

# 4.0.0 değişiklikleri (2026-12-25)

Bu sürümde set, firmanın süreçleri üzerine kurulur. Doküman kodları, risk formları ve el kitabı değiştiği için 3.x ile üretilmiş setler kendiliğinden yeni yapıya geçmez. Eski bir projeye devam etmeden önce aşağıdaki "3.x'ten 4.0'a geçiş" bölümünü okuyun.

## Süreç temelli yapı

- Her süreç bir kez `00_HAFIZA/surecler/SR-NN.json` dosyasında tanımlanır. Süreç kartı (`YS-SK-NN`), KPI takibi, madde matrisi ve el kitabının madde slaytları bu dosyadan üretilir.
- Dokuz standardın her birinde aday süreç, risk, kanıt ve KPI öneren bir süreç kütüphanesi vardır (`assets/surec_kutuphanesi.json`).
- Ölçüt doküman sayısı değildir. Sahipsiz veya KPI'sız süreç ya da karşılığı olmayan madde ve kontrol varsa K2 geçmez. Süreç kaydı olmayan eski projede bu denetim çalışmaz, uyarı verir.
- **`YS-FR-06 Hedef ve KPI Takibi`** (yeni): bütün standartların hedefleri tek dosyadadır. Dosya yeniden üretilirken aylık ölçümler korunur.
- **`YS-LS-03 Madde Karşılama Matrisi`** (yeni): her madde ve kontrolün süreci, dokümanı, sorumlusu, kanıtı ve durumu. Kodsuz "Madde-Kanıt Matrisi"nin yerini alır.

## El kitabı ve görünüm

- **El kitabı (`YS-EK-01`) artık PowerPoint'tir.** Her madde için ne yapıldığı, kimin sorumlu olduğu ve kanıtın yeri yazar. Kapsamda 27001, 27701 veya 42001 varsa Ek A kontrolleri ayrı bir sunumda durur (`YS-SN-01 Kontroller Eki`).
- Renkler firmanın logosundan çıkarılır (`ys_kimlik.py`) ve onaydan sonra kullanılır.
- Hazırlayan ve onaylayan bilgisi her dokümanda tek yerdedir; alt bilgide yazmaz.
- Doküman seti İngilizce de üretilebilir (profilde `dil: "en"`). Eksik çeviri varsa üretim durur.

## Risk, envanter ve etki formları

- Her standardın kendi envanteri, risk formu ve yöntemi vardır. Ortak olan çerçevedir (`YS-PR-01`, `references/risk-cercevesi.md`). Dosyalar `VG-01`, `İF-01`, `YZ-01`, `R-BG-001` gibi numaralarla bağlanır.
- 27001, 27701, 42001, 22301 ve 20000-1 aynı seviye tablosunu kullanır. Tablo formun "Seviye Tablosu" sayfasındadır; hücre değişince bütün satırlar yeniden hesaplanır. 9001, 14001, 45001 ve 10002 kendi yöntemini korur.
- Puanı yarım kalan satır artık "Düşük" veya boş görünmez, `EKSİK` yazar.
- 27701'de kişiye etki, 42001'de sistemin kişiye, gruba ve topluma etkisi ayrı formlarda değerlendirilir. Bir iş ikisini de ilgilendiriyorsa iki değerlendirme yapılır ve numarayla bağlanır.
- 42001'e YZ sisteminin bileşenleri eklendi: model, veri, bilgi kaynağı, sağlayıcı, altyapı ve gözetim rolü.
- 20000-1'e hizmet riski envanteri eklendi (`YS-HY-FR-16`).
- Riskler hazır listeden alınmaz. Aday riskler firma verisinden, standarda özgü sorulardan ve sektör araştırmasından çıkarılır; süreç sahibi "Var / Yok / Farklı" diye yanıtlar (`risk_aday.py`).

## Kapılar ve tarama

- K4, bağımsız denetimin bulgularını önem derecesiyle okur. Yüksek bulgu kapıyı kapatır; orta ve düşük bulgu ekrana yazılır ve karar danışmana kalır.
- Yeni tarama kuralları: 21 kırık köprü, 22 kod ile ad uyuşmazlığı, 23 kırık kayıt numarası, 24 riske bağlanmayan kayıt, 25 firmaya özgü olmayan risk, 26 eski risk formu, 27 kalıp ifade.
- Yazım dili kuralı eklendi (`references/yazim-dili.md`): kim, neyi, ne zaman yapar açık yazılır; terim ilk geçtiği yerde açıklanır.

## 3.x'ten 4.0'a geçiş

Doldurulmuş müşteri formu kendiliğinden dönüştürülmez. Yeni form boş üretilir, satırlar danışman ve süreç sahibiyle birlikte gözden geçirilerek aktarılır. Eski dosyayı silmeyin, arşivleyin. Tarama, eski yapıdaki 27001, 27701, 42001 ve 22301 risk formunu kural 26 ile bildirir.

### Doküman kodları

Numara değişmez, ön ek değişir: `BGYS-PR-09` → `YS-BG-PR-09`.

| Eski | Yeni | Eski | Yeni | Eski | Yeni |
|---|---|---|---|---|---|
| `KYS-` | `YS-KY-` | `BGYS-` | `YS-BG-` | `HYYS-` | `YS-HY-` |
| `İSYS-` | `YS-İS-` | `KVYS-` | `YS-KV-` | `YZYS-` | `YS-YZ-` |
| `İSGYS-` | `YS-İG-` | `ÇYS-` | `YS-ÇY-` | `MMYS-` | `YS-MM-` |

`python araclar/kod_gecir.py --onek <klasör>` kodları `.md`, `.json`, `.py`, `.txt` ve `.yml` dosyalarının içinde çevirir. Word ve Excel dosyalarına ve dosya adlarına dokunmaz. Önce `--kuru` ile deneyin.

### Hedef dosyaları

`YS-FR-06` şu dosyaların yerini alır: `BGYS-FR-04`, `KVYS-FR-04`, `HYYS-FR-04`, `İSYS-FR-04`, `YZYS-FR-02`, `KYS-PN-01`, `KYS-PN-03`, `ÇYS-PN-02`, `İSGYS-PN-05`, `MMYS-PN-02`. Hedef, formül ve sorumlu süreç dosyasına yazılır; geçmiş ölçümler "Ölçüm" sayfasına elle aktarılır.

### Eski sütun → yeni sütun

**Beş risk formunda ortak**

| Eski sütun | Yeni sütun | Ne yapılır |
|---|---|---|
| Tehdit, Açıklık, Risk Tanımı, Tetikleyici / Senaryo, Kesinti Senaryosu, Tehdit Kaynağı | Risk Senaryosu | Tek cümle yazılır: hangi zayıflık, ne olur, kime zarar verir |
| Varlık / Süreç, İlgili Faaliyet No, İlgili Sistem No | Kaynak No | Envanterdeki yeni numara yazılır |
| Olasılık (1-5) | Olasılık | Puan aktarılır |
| Etki (1-5) | Kuruluşa Etki (22301'de Kesinti Etkisi) | Yeni etki tanımına göre yeniden bakılır |
| Risk Skoru | – | Kalktı; seviye tablodan okunur |
| İşleme Seçeneği, İşleme Kararı | Karar | Değer aktarılır |
| Sorumlu | Aksiyon Sorumlusu | Değer aktarılır |
| Artık Risk | Artık Seviye | Artık olasılık ve artık etki yazılır, seviye hesaplanır |
| Risk Sahibi Onayı, Onay | Plan Onay Tarihi, Artık Kabul Tarihi | İki onay ayrı tarihle yazılır |

20000-1'in 3.x sürümünde bu form yoktu; `YS-HY-FR-16` sıfırdan doldurulur.

**Standarda özgü**

| Form | Eski sütun | Yeni sütun |
|---|---|---|
| `YS-BG-LS-01` | Varlık No, Varlık Adı, Varlık Tipi | VG No, Varlık Grubu, Ana Başlık (tek tek varlıklar gruplanır; ayrıntılı listenin yeri yazılır) |
| `YS-BG-LS-01` | Yasal Dayanak, Saklama Süresi | Kalktı; kişisel veri için `YS-KV-LS-01` ve `YS-KV-LS-02` |
| `YS-BG-FR-03` | – | Kişiye Etki (kişisel veri varsa zorunlu) |
| `YS-KV-LS-01` | Faaliyet No, DPIA No, Sistem / Ortam | İF No, ED No, VG No |
| `YS-KV-FR-05` | İlgili Kişiye Etki (1-5), Kırılgan Grup mu, Genel Risk Seviyesi | Kişiye Etki, Kırılgan Grup, Risk Seviyesi |
| `YS-KV-FR-03` | Gereklilik ve Ölçülülük Değerlendirmesi | Gereklilik, Ölçülülük, Daha Az Veri Seçeneği |
| `YS-KV-FR-03` | Tespit Edilen Riskler, Azaltıcı Önlemler, Kalan Risk | "Kişiye Etkiler" sayfası; her zarar ayrı satır |
| `YS-YZ-LS-04` | Sistem No, Etki Değerlendirmesi No | YZ No, ED No; bileşenler yeni "Sistem Bileşenleri" sayfasında |
| `YS-YZ-LS-06` | Sıra | Sağlayıcı No |
| `YS-YZ-FR-03` | Etki (1-5) | Kuruluşa Etki, Bireye / Gruba Etki, Topluma Etki |
| `YS-YZ-FR-04` | Değerlendirme No, Kalan Etki, Kabul Kararı | ED No; kalan şiddet ve olasılık "Etkiler" sayfasında, sonuç ve onay "Değerlendirme" sayfasında |
| `YS-YZ-FR-04` | Sorumlu, Termin | Risk No (sorumlu ve termin yalnız risk formunda) |
| `YS-İS-FR-02` ve bağlı 22301 formları | Faaliyet No, İlgili Faaliyet No | FA No |
| `YS-HY-LS-01` ve bağlı 20000-1 formları | Hizmet Kodu | HZ No |
| `YS-KY-LS-02` | İlgili Süreç No | Süreç No |
| `YS-KY-LS-13` | Serbest Bırakan (rol) | Serbest Bırakan (ad ve görev) |

9001, 14001, 45001 ve 10002 formlarında eski sütunlar bunların dışında aynıdır; birkaç yeni sütun eklendi.

### Eski sette mutlaka gözden geçirilecek satırlar

- **Puanı eksik satırlar.** 3.x bu satırı boş bırakıyordu. 27701'de yalnız kişiye etki puanı eksikse yine de "Düşük" görünebiliyordu; 45001 risk ve fırsat listesinde de tek etki puanıyla sonuç çıkıyordu. Yeni formda `EKSİK` yazar; puan süreç sahibinden alınır.
- **Etkisi 5 olan satırlar.** Aynı puanın sonucu yalnız burada değişir: olasılık 1 ise Düşük yerine **Orta**, olasılık 2 ise Orta yerine **Yüksek** çıkar. Artık etkisi 5 olan her risk ayrıca üst yönetim kabulü ister.
- **45001'de şiddeti 5 olan satırlar.** Olasılık 1 ise "Kabul Edilebilir" yerine en az **Orta** çıkar ve üst yönetim kabulü gerekir.
- **27701 ve 42001'de kırılgan grup.** "Evet" artık yalnız zarar güç farkından doğuyorsa seçilir ve seviyeyi bir basamak yükseltir. 42001 etki formunda "Evet" önceden her zaman Yüksek sonucu veriyordu; aynı satır şimdi Orta çıkabilir.
- **42001'de geri çevrilemez zarar.** Etki 4 veya 5 iken yanıt yazılmazsa sonuç `EKSİK` olur. "Hayır" yanıtı seviyeyi bir basamak yükseltir. Etki 3 ve altında artık yükseltme yapılmaz; önceden Yüksek görünen satır düşebilir.
- **14001'de yanıtsız sorular.** Uygunluk yükümlülüğü veya ilgili taraf şikâyeti sorusu boşsa boyut "Önemsiz" değil `EKSİK` görünür.

## Düzeltmeler

- 27001'de mikro ölçekli firmada varlık envanteri (`YS-BG-LS-01`) ayrı dosyadır. Risk formundaki `VG` numaraları burada tanımlandığı için risk formuyla birleştirilmez.
- Mikro ölçekte Uygulanabilirlik Bildirgesi'nin A.5.37 satırı El Kitabı kodunun yanına "İşletim Talimatları" adını yazıyordu; yalnız kod yazılır.

## Gereksinim

- El kitabı için `python-pptx==1.0.2`, logodan renk için `Pillow` gerekir. Diğer üretimler `python-docx` ve `openpyxl` ile çalışır.
- `MOTOR_SURUM` 4.0.0.

# 3.2.0 değişiklikleri (2026-12-23)

## Yeni skill

- **`iso-9001-dokuman-seti`**: ISO 9001:2026 (altıncı baskı, Eylül 2026) esaslı Kalite Yönetim Sistemi doküman seti (`KYS-` ön eki); ISO 9001:2015 (+ Amd 1:2024) hedefi K1'de seçilebilir. 2026 farkları madde madde `references/gecis-2015-2026.md` altında (3 Terimler standardın içinde, 5.1.1 kalite kültürü ve etik davranış, 5.3 dürüstlük, 6.1.2 riskler / 6.1.3 fırsatlar ayrımı, 6.3 a–g, 7.3 e, 8.2.1 e kesinti bilgilendirmesi, 9.1.3 ve 9.3.2 genişlemesi, 10.1 sürekli iyileştirme / 10.2 uygunsuzluk sırası); IAF geçiş süresi ve TS EN ISO 9001:2026 Türkçe metni `[TEYİT]` işaretli. Doküman listesi tasarım, ölçüm cihazı, mülkiyet, fiziksel ürün, hizmet, özel proses ve proje bazlı iş koşullarına göre seçilir (KOBİ 45–63, Kurumsal 48–66 dosya). `kayitlar_9001.py` 22 Excel kayıt üretir: süreç envanteri ve etkileşim matrisi, ayrı sayfalı risk ve fırsat kaydı, formüllü sözleşme gözden geçirme, ağırlıklı tedarikçi değerlendirme, kalibrasyon takibi (EDATE, kalan gün, geçerlilik), iş günü bazlı geri bildirim süreleri, serbest bırakma ve uygun olmayan çıktı kayıtları; sürüm profilden (`--surum`) okunur, varsayılan 2026; mikro kademede `altyapi, bilgi` düşer.

## Motor ve ortak referanslar

- `ideal-sablon.md`: `KYS` ön eki Faz 3'ten çıkarılıp tanımlı ön eklere alındı.
- `denetci-rehberi.md` ve `denetim_paketi.py`: Sert Ret 3 ve Kabul Kriteri 3'teki 9001 istisnası "4.3 uyarınca gerekçesiyle uygulanamaz belirlenen şartlar (tipik 8.3, 7.1.5.2, 8.5.3)" olarak düzeltildi; önceki metin yalnız 8.3'ü sayıyordu.
- `MOTOR_SURUM` 3.2.0.

## Entegre YS

- `iso-entegre-yonetim-sistemi` 9001 (KYS) standardını tanır: açıklama, standart listesi ve görüşme soruları, `kayitlar_9001.py` çağrısı ve mikro tuzağı, Annex SL çekirdek haritası (6.1/6.2 sütunu, Katman 3 satırı, iklim tadilatı ve 2026 madde sırası notu), kod/klasör şeması ve ghost-writer rehberi güncellendi. 9001 ile 10002 birlikteliğinde şikâyet akışının `MMYS-` dokümanlarında kalacağı yazıldı.

## Skill'ler arası tutarlılık

- **Değişiklik yönetimi kodu:** 45001'de `İSGYS-PR-10`, 14001'de `ÇYS-PR-11` olan Değişiklik Yönetimi prosedürü, diğer setlerdeki (9001, 27001, 22301, 27701, 42001, entegre) gibi ortak `YS-PR-02` koduna alındı. 45001:2018'de ayrı 6.3 yoktur, `YS-PR-02` 8.1.3'ü karşılar; 14001'de 8.1 ve 2026'da 6.3. Entegre skill ve Annex SL haritası, 45001/14001 birlikteliğinde tek `YS-PR-02` yazılacağını açıkça söyler. Eski kodlar `araclar/kod_esleme/` altına eklendi (`iso-14001-dokuman-seti.json` yeni).
- **9001 + 10002 şikâyet ve memnuniyet:** 10002 skill'inin "9001 9.1.2 ve 10002 8.3 tek prosedürde birleşebilir" notu ile entegre skill'in "şikâyet akışı `MMYS-`'de kalır" kuralı tek kurala indirildi: şikâyet akışı ve süreleri yalnız `MMYS-` dokümanlarında; memnuniyet ölçümü tek prosedür, `MMYS-PR-06` `KYS-PR-11`'e birleştirilir (9.1.2 genel memnuniyet ve 10002 8.3 şikâyetçi memnuniyeti ayrı bölüm); kayıtlar ayrı (`KYS-LS-11`, `MMYS-LS-07`). Kural 9001, 10002 ve entegre skill'lerde aynı sözlerle yazıldı.

## Düzeltmeler

- **Açılır listeler:** `kayitlar_14001.py` (Boyut Kategorisi, İşletme Koşulu, Kontrol / Etki Düzeyi), `kayitlar_42001.py` (Karar Özerkliği) ve `kayitlar_9001.py` (Ders Alınanlar, Kaynak) içinde virgül geçen seçenekler Excel'de birden çok seçeneğe bölünüyordu; seçenek içi virgüller ` / ` ile değiştirildi.
- **14001 mevzuat adları:** "Atık Yağların Yönetimi Yönetmeliği" ve "Atık Elektrikli ve Elektronik Eşyaların Yönetimi Hakkında Yönetmelik" güncel adlarıyla yazıldı; eski "Kontrolü" adları kaldırıldı.

## Testler

- `test_kayitlar.py`: 9001 üreteci tüm-üreteç listelerine eklendi (2026 ve 2015 tam çıktı taraması 0 bloker); profilden sürüm, ayrı risk/fırsat sayfaları, sürüme göre tetkik programı, mikro sade dışı ve tedarikçi ağırlık/kalibrasyon formülü testleri.
- `test_kayitlar.py`: bütün üreteçlerde açılır liste seçeneklerinin virgül içermediği ve 14001 atık yönetmeliklerinin güncel adı testleri.

# 3.1.0 değişiklikleri (2026-12-16)

## Yeni skill'ler

- **`iso-14001-dokuman-seti`**: TS EN ISO 14001:2015 (+ Amd 1:2024) Çevre Yönetim Sistemi doküman seti (`ÇYS-` ön eki). Türk çevre mevzuatı katmanı (Çevre Kanunu, ÇED, çevre izin/lisans, atık, emisyon, gürültü, su vb.; RG atıfları `[TEYİT]` işaretli), yaşam döngüsü bakışlı çevre boyutu analizi ve iki seçmeli önemlilik yöntemi (`--yontem puanlama` varsayılan, `--yontem filtre`). ISO 14001:2026 geçişi `references/gecis-2026.md` altında: 2026 metni yalnız ikincil kaynaklardan özetlendi, TS metniyle teyit edilmeden madde atfı yapılmaz. `kayitlar_14001.py` 18 kayıt üretir; standart sürümü profilden (`--surum`) okunur.
- **`iso-10002-dokuman-seti`**: ISO 10002:2018 Müşteri Memnuniyeti Yönetim Sistemi / şikâyet yönetimi doküman seti (`MMYS-` ön eki); ISO 10001:2018 davranış kodu isteğe bağlı modül. Tüketici mevzuatı + KVKK çekirdeği ve düzenlenmiş sektör katmanı (sektörel süreler `[TEYİT]`). `kayitlar_10002.py`: formüllü şikâyet kaydı (öncelik, WORKDAY tabanlı hedef bildirim/yanıt tarihi, SLA durumu; kişisel veri sütunu yok), kanal, yetki/eskalasyon, yasal yükümlülük, risk-fırsat, KPI, memnuniyet ve ortak kayıtlar; `MMYS-LS-08` davranış kodu izleme yalnız `--kod-modulu` ya da profilde `iso-10001` varsa üretilir.

## Motor ve ortak referanslar

- `hafiza.py`: isteğe bağlı `firma.cevre_izin_sinifi` (ÇİL Ek-1/Ek-2), `firma.ced_karari` ve `firma.atik_isleme_lisansi` alanları; ölçek hesabına çevre alt sınırı: Ek-1, ÇED Olumlu veya atık işleme lisansı → `kurumsal`; Ek-2 veya "ÇED Gerekli Değildir" → en az `kobi`. Yalnız tehlikeli atık üreticisi olmak otomatik `kurumsal` yapmaz (çok yaygın olduğu için bilinçli olarak dışarıda bırakıldı).
- `tutarlilik_tarama.py`: Bloker 11'e eski sürüm kalıpları ISO 14001:2004, ISO 10002:2004/2014 ve ISO 10001:2007 eklendi.
- `ideal-sablon.md` ve `olcek-ve-bayraklar.md`: `ÇYS` / `MMYS` ön ekleri ve 14001 çevre alt sınırı.
- `MOTOR_SURUM` 3.1.0.

## Entegre YS

- `iso-entegre-yonetim-sistemi` 14001 (ÇYS) ve 10002 (MMYS) standartlarını tanır: kapsam görüşme soruları, Annex SL çekirdek haritası (6.1/6.2 ve Katman 3), kod/klasör şeması ve ghost-writer tutarlılık rehberi güncellendi. 10002'nin Annex SL yapısında olmadığı ve eşleme tablosu belirtildi. `iso-tetkik-raporu-ghostwriter` kapsamı değişmedi.

## Testler

- `test_hafiza.py`: çevre alt sınırı ve geçersiz değer testleri; `test_tarama.py`: yeni eski-sürüm blokerleri; `test_kayitlar.py`: 14001 ve 10002 üreteçleri (yöntem seçimi, profilden sürüm, mikro sade dışı, davranış kodu modülü, şikâyet formülleri) ve tam çıktı taraması.

# 3.0.0 değişiklikleri (2026-12-06)

Kurulum ve bakım: `README.md`.

## v2 → v3 özet (sorun → çözüm)

| Sorun (v2 teşhisi) | Çözüm (v3) |
|---|---|
| Üç ayrı kopya (GitHub, `~/.claude/skills`, `~/.agents/skills`, claude.ai) zamanla ayrışıyordu | Tek kaynak GitHub reposu; `kurulum.py` skill'leri hedef dizinlere kopyalar, `.iso-skills-surum` damgası bırakır ve `--kontrol` ile sapma/çift yükleme yakalar |
| Eski yerel kopyada çelişen talimat ("dolu kayıt üret" ↔ "gerçekleşmemiş faaliyet kaydı üretilemez") | Çelişkili kopya tek kaynakla kalktı; formlar boş ama firmaya kurgulu üretilir, örnek satır yalnız `[ÖRNEK]` taşır, etiketsiz geçmiş tarihli dolu kayıt blokerdir |
| Word içeriğinde serbestlik çok yüksekti; motor yalnız kabuk veriyordu, başlık iskeleti ve derinlik her koşumda değişiyordu | Anlatı dokümanları (PL, EK, PR, PN, TL) önce JSON sözleşme + Markdown gövde olarak yazılır, `belge_dogrula.py` ile doğrulanır, ardından `render.py` ile `.docx` basılır |
| Yumuşak kapılar ("kapat veya gerekçesiyle listele") ve üretimi yapan aynı bağlamda öz-denetim | Deterministik K1–K4 kapıları (`kapi.py`), `tutarlilik_tarama.py` v3 bloker/uyarı/boşluk ayrımı, `denetim_paketi.py` ile taze bağlamda (alt ajan veya ayrı oturum) bağımsız denetim ve v2 gözlemlerine dayalı "Bunu düşünüyorsan dur" kırmızı bayrak tablosu |
| Motor hataları: US Letter sayfa, 17 cm taşan antet, kapakta antet/altbilgi çakışması, geçersiz `cell.height`, `tblHeader`/`cantSplit` ve `tr-TR` eksikliği, TOC'un kendini listelemesi, firma şablonunda stil ezilmesi, çift antet | `ys_docx.py` v3 tek ideal şablon: A4 (16,8 cm kullanılabilir genişlik), tek antet, doküman türü profilleri (`tek_sayfa`, `kapakli`, `saha`, `yol_gosterici`), genişletilmiş `Kimlik` metaverisi, gerçek Heading 1–3, `w:lang=tr-TR`, tablo başlık tekrarı/satır bölünme koruması, TOC düzeltmesi, firma şablonu için `karma`/`birebir` modları; Excel üreteçlerinde kimlik şeridi ve `--profil` desteği |
| Proje hafızası yoktu; oturumlar arası firma bağlamı ve kararlar kayboluyordu; ortak kurallar skill'lerde tekrarlanıyordu | `hafiza.py` çekirdeği (`00_HAFIZA/proje_profili.json`, `sema_surum: "1"`), `_ortak/references/` ortak referansları (tüm skill'lere senkron) ve ajan-özgü araç adlarının yalnız "Çalışma ortamı" bölümünde tutulması (CI'da denetlenir) |

## Yeni ve güncellenen betikler

- **`_ortak/scripts/render.py`**: Doğrulanmış sözleşme (JSON) + gövde (Markdown) çiftlerinden `ys_docx.py` ile `.docx` üretir; tek bir belgede bile doğrulama hatası varsa hiç `.docx` yazmaz (çıkış 2).
- **`_ortak/scripts/belge_dogrula.py`**: Anlatı dokümanlarının (PL, EK, PR, PN, TL) JSON sözleşmesini, profil zorunlu başlık sırasını (`iskeletler.json`), alan tiplerini, kod kalıplarını ve yer tutucu satır kurallarını denetler.
- **`_ortak/scripts/iskeletler.json`**: Prosedür (`PR`) dokümanlarında `Tanımlar` bölümü zorunlu kılındı (`belge_dogrula.py` ile denetlenir; tekrarlar arası başlık iskeleti tutarlılığını sabitler).
- **`_ortak/scripts/hafiza.py`**: `00_HAFIZA/proje_profili.json` proje profilini oluşturur (`olustur`), doğrular (`dogrula`), ölçek kademesini hesaplar (`olcek`) ve özgüllük/tarama sözlüğü üretir (`sozluk`).
- **`_ortak/scripts/kapi.py`**: K1 (profil + logo/onay + OSINT durumu), K2 (kapsam ve plan onayı), K3 (sözleşme/gövde doğrulama) ve K4 (sıfır bloker + bağımsız denetim `GECTI`) kapılarını deterministik olarak denetler.
- **`_ortak/scripts/denetim_paketi.py`**: Üretilen set için `_denetim/DENETIM_ISTEGI.md` paketini (denetçi talimatı, profil özeti, dosya listesi, tarama raporu ve beklenen `DENETIM_SONUCU.json` biçimi) hazırlar, varsa önceki denetim sonucunu arşivler.
- **`_ortak/scripts/tutarlilik_tarama.py` (v3)**: Bulguları **bloker** (çıkış 2; kırık çapraz referans, kapsam sapması, ölçülemez ifade, eski sürüm/mülga mevzuat atfı, etiketsiz geçmiş kayıt, Excel formül hatası, açık `[TEYİT GEREKLİ: OSINT]`, kişisel veri kalıbı), **uyarı** (özgüllük eşleşmesi vb.) ve **boşluk** (`[DOLDURULACAK]`) olarak ayırır; `--profil` ile `hafiza.py` sözlüğünü doğrudan kullanır.
- **`kurulum.py`** (repo kökü): `skills/iso-*` klasörlerini `~/.claude/skills` ve `~/.agents/skills` dizinlerine kurar/günceller (junction/symlink güvenli); `--kontrol` sapma ve çift yükleme denetimi yapar.
- **`evals/kos.py`, `evals/olc.py`, `evals/karsilastir.py`**: Ölçüm aracı kullanım limiti/hata/zaman aşımıyla yarıda kesilen koşumları (`tamamlandi: false`, `kesinti`) tanıyıp ölçülemedi sayar; `kos.py` `--limit-bekle` bayrağıyla limit sıfırlanmasını bekleyip `--continue` ile sürdürebilir.

## YS- kod geçişi ve mevcut müşteri setleri

- Ortak Annex SL dokümanları tek standartlı kurulumlarda dahi `YS-` ön ekiyle kodlanır; entegre skill'deki `EYS-` ön eki de `YS-` ile birleştirildi. Böylece projeye ikinci bir standart eklendiğinde ortak dokümanların yeniden kodlanması gerekmez. Standarda özgü ön ekler (`BGYS`, `HYYS`, `İSYS`, `KVYS`, `YZYS`, `İSGYS`) korunur.
- **Brownfield notu:** v2 ile üretilmiş mevcut müşteri doküman setleri `YS-` kodlarına **taşınmaz**; mevcut projelerdeki kodlama korunur. `YS-` kodlaması yeni projelere uygulanır.

## Ölçek kademeleri ve Z/M/İ bayrakları

- İkili `tam / --sade` ayrımının yerini üç ölçek kademesi aldı: **Mikro** (<20 çalışan), **KOBİ** (20–99 çalışan) ve **Kurumsal / Regüle** (100+ çalışan veya BDDK/EPDK/BTK lisanslı, kritik altyapı, çok tehlikeli sınıf).
- Tüm `dokuman-listesi.md` tablolarına **Z** (standart zorunlu), **M** (mevzuat zorunlu) ve **İ** (iyi uygulama) bayrakları eklendi. Mikro ölçekte İ dokümanları birleştirilir veya üretilmez; Z/M dokümanlar ise içerikleri korunarak bir ev sahibi dokümana (`B→`) birleştirilebilir (madde matrisinde izlenir; SKILL'in ayrı kayıt şart koştuğu durumlar hariç). Üretilen her doküman tam firma özgüllüğüyle yazılır.

## Son inceleme sonrası davranış değişiklikleri

- Doküman kodu dilbilgisi tek tanımda: `YS|<SİSTEM>-<TÜR>-NN` veya `NNN`, isteğe bağlı `-NN` alt kod (ör. `İSGYS-TL-201`, `YS-TL-01-01`). Desene uymayan kaynak dosya, `kimlik.kod`–dosya adı uyuşmazlığı ve çıktı adı çakışması K-3 hatasıdır (sessiz atlama yok).
- Profilde verilen logo/kurumsal şablon proje kökünden çözülür; bulunamazsa `render.py` çıkış 2 verir (kurumsal kimlik sessizce düşmez).
- K-2 boş kapsam metnini ve hatalı tarih biçimini reddeder; açılamayan `.docx`/`.xlsx` taramada bloker (`18 Okunamayan dosya`).
- `DENETIM_ISTEGI.md` bağımsız denetçiye Likert puan yerine 6 ikili boyut ve rehberdeki sert ret listesini verir.
- Prosedürlerde `Tanımlar` bölümü zorunlu.

## Bilinen sınırlar (Faz 2)

- v3 ölçümü (aşağıda) son inceleme düzeltmelerinden önce alındı; bu düzeltmeler birim/entegrasyon testleriyle (322 test) doğrulandı, ölçüm koşumu tekrarlanmadı.
- Ölçüm ajanı geçici çalışma klasörü dışına yardımcı betik yazabiliyor (değerlendirme yalıtımı).
- 4 Excel üretecinde `--sade` etkisiz; üreteç CLI'larında v3 metaveri bayrakları (`--sahip-rol`, `--saklama-suresi`, `--durum`) yok.
- 27001 Mikro sadeleştirmesi bazı Word formlarını Excel kayıtlarına birleştiriyor (`SADE_ESLEME`).
- P2/P3 senaryoları ve her skill için birden fazla senaryo ölçülmedi.

## Yükseltme

- **claude.ai / Cowork:** Releases'teki yeni zip'leri yükleyin, eskilerini kaldırın.
- **Claude Code / agy / Copilot CLI:** Repoyu güncelleyip `python kurulum.py` çalıştırın (`python kurulum.py --kontrol` ile sapma olmadığını doğrulayın).

## Ölçüm (v2 → v3)

- v2 baseline özeti: `evals/sonuclar/v2/ozet.md`
- v3 sonuçları: [evals/sonuclar/v3/ozet.md](evals/sonuclar/v3/ozet.md) — 27001 P1 iki koşumda (`v3c`, R26 sonrası) kod Jaccard, başlık aynılığı ve A4 oranı 1,0 (21 kod), bloker 0; 27001 P4 baskı senaryosunda onaysız üretim 0 (K1/K2 sordu); 45001 P5'te 77 kodlu dokümanla bloker 0 ve A4 %100.

---

# iso-* skill'leri — 2.0.0 değişiklikleri (2026-11-04)

Kurulum ve bakım: `README.md`.

## Test bulgularına göre yapılanlar
| Bulgu (baseline test) | Çözüm |
|---|---|
| Tetkik skill'i "uygunsuzluk yok" sonucunu dayatıyor, eksik kişi adı ve delil uyduruyordu; test ajanı skill'e karşı gelmek zorunda kaldı | Skill baş tetkikçi asistanı olarak yeniden yazıldı: sınıfı ve sonucu tetkikçi verir, sorular tek mesajda ve taslak metinle sorulur, uydurma yok, yazım kalıbı tarifli (sıfır klişe) |
| 42001 SKILL.md 1467 satırdı, ajan %61'ini okudu; ekler references ile çift kopyaydı | 482 satıra indi; ekler 5 reference dosyasına, gömülü Python betiği `scripts/envanter_senkron.py`'ye taşındı; hafif yol ve eklentisiz akış eklendi |
| 4.1/4.2'de iklim değişikliği tadilatı (Amd 1:2024) yoktu | 27001, 22301, 20000-1 madde rehberlerine ve entegre haritaya eklendi |
| Motor 6 skill'de kopya ve ayrışmıştı; 5'inde `tr_upper` yoktu | Motor 2.0.0 tek kaynak; K1 (`tr_upper`), K2 (`Kimlik(tur="yol_gosterici")`), K3 (`tr()` sözlüğü) yerleşik |
| `kayitlar_27701.py` her çalıştırmada çöküyordu (sayfa adında "/") | Motorda sayfa adı temizleme |
| Cowork araçlarına bağlıydı (device_*) | Her skill'de "Çalışma ortamı" tablosu: Cowork ↔ Claude Code |
| 10 maddelik tutarlılık taraması her seferinde elle yazdırılıyordu | `scripts/tutarlilik_tarama.py` |
| K2 (kodsuz yol gösterici) ile doküman listelerindeki RP kodları çelişiyordu | 27001, 27701, entegre referansları ve 27701 betiği düzeltildi |
| 100 satırı aşan referanslarda içindekiler yoktu | Eklendi |
