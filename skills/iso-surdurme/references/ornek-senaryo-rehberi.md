# Örnek Senaryo Rehberi (`ornek_senaryo.json`)

Bu rehber, `00_HAFIZA/ornek_senaryo.json` dosyasının nasıl kurgulandığını ve her bölümde hangi yazım ölçütlerinin arandığını anlatır. Bu dosya, `surdurme.py ornek` komutuyla `<proje>/05_ORNEKLER/` altına üretilen öğretici örnek kayıtların kaynağıdır. Örnekler uygulayıcıya doğru kayıt yazmayı gösterir; gerçek kayıt yerine geçmez.

## İçindekiler

- 1. Dosya kuralları ve doğrulama kapıları
- 2. Firmanın verisinden hikâye kurma adımları
- 3. İyi tetkik sorusu
- 4. Bulgu yazımı (şart, bulgu, kanıt)
- 5. 5 Neden ile kök neden
- 6. Düzeltme ile düzeltici faaliyetin farkı
- 7. Etkinlik doğrulama
- 8. YGG girdisi ve kararı

## 1. Dosya kuralları ve doğrulama kapıları

`surdurme.py ornek` dosyayı basmadan önce şu altı koşulu denetler; biri bile aksarsa hiçbir dosya üretilmez:

1. **Kaynak tutarlılığı:** Bütün unvanlar `proje_profili.json` içindeki `roller[]` listesinden, süreç numaraları `00_HAFIZA/surecler/SR-NN.json` dosyalarından, KPI numaraları bu süreç kartlarından, madde numaraları ise seçili standart sürümünden gelir.
2. **Numara zinciri:** Tetkik, bulgu, DÖF ve YGG numaralarının tamamı `ÖRN-` ön eki taşır ve yinelenmez. Her bulgu bir tetkik sorusuna, her `Minör` veya `Majör` bulgu bir DÖF kaydına, her DÖF kaydı da bir YGG girdisine veya kararına bağlanır.
3. **Tarih sırası:** `tetkik <= DÖF açılışı <= DÖF kapanışı < etkinlik doğrulama` ve `tetkik < YGG` sırası korunur. Henüz tamamlanmamış ayın KPI değeri girilmez.
4. **Tetkikçi bağımsızlığı:** Oturumu yürüten `tetkikci_rol` ve `bas_tetkikci_rol`, tetkik edilen sürecin sahibi veya ilgili KPI sorumlusu olamaz. Tetkikçinin teknik kaydı okuma yetkinliği `YS-FR-01`'de kayıtlı değilse teknik uzman eşlik eder.
5. **Temiz dil:** Kişi adı yazılmaz, yalnız unvan kullanılır. Şu sekiz ölçülemez ifade senaryoda yalnız `aciklamalar` içindeki `zayif` alanında gösterim amacıyla geçebilir: "düzenli olarak", "gerektiğinde", "en kısa sürede", "periyodik olarak", "yeterli düzeyde", "zamanında", "uygun aralıklarla", "makul sürede".
6. **Tam kapsam:** `aciklamalar` nesnesindeki dört başlıkta (`tetkik`, `dof`, `kpi`, `ygg`) en az birer karşılaştırma yer alır. YGG girdileri kapsamdaki her standardın gözden geçirme maddesini en az bir kez anar.

## 2. Firmanın verisinden hikâye kurma adımları

Örnek senaryo genel bir şablondan kopyalanmaz; firmanın kendi sürecinden tek bir akış izlenir:

1. **Süreç seç:** `00_HAFIZA/surecler/` içinden denetimde sık sorulan bir ana veya destek süreci seç (ör. `SR-06 Müşteri Destek`).
2. **Risk ve KPI eşleştir:** O süreç kartındaki bir riski ve ona bağlı KPI'yı al (ör. geçici erişimin açık kalması riski ve `KPI-06-3`). Süre başlangıcını şart, bulgu, KPI ve faaliyette aynı tanımla.
3. **İlk dönem sapması kur:** KPI'da tamamlanmış bir ay için gerçekçi hedef dışı düşüş ve iyileşme eğilimi kur. Sayı küçükse yüzde yerine adet veya süre kullan.
4. **Tetkikten DÖF'e bağla:** İç tetkikte bağımsız bir rolün bu sapmayı somut kayıtla yakaladığını yaz. `Minör` bulguyu 5 Neden analiziyle DÖF'e bağla; ikinci bir konuda ihlal taşımayan bir `Gözlem` ekle.
5. **Etkinlikten YGG'ye kapat:** DÖF kapandıktan sonraki dönemin kayıtları ve fiilî denemelerle etkinliği doğrula. Tetkik sonucunu, DÖF kapanışını ve KPI eğilimini YGG girdisine taşıyıp kaynak ve termin içeren bir kararla zinciri tamamla.

## 3. İyi tetkik sorusu

İyi soru süreç kartındaki adımı, standart maddesini ve somut kaydı birleştirir; evet veya hayır ile geçiştirilemez.

### Zayıf

> Geçici erişimler düzenli olarak kontrol ediliyor mu?

### Güçlü

> Ocak 2027'de destek çözümü için açılan geçici AWS Frankfurt erişimlerinin açılıştan en geç 24 saat içinde kapatıldığını Jira Erişim ve AWS IAM günlüklerinden gösterir misiniz?

**Neden:** Zayıf soru tek sözcükle geçiştirilir ve ölçülemez ifade taşır. Güçlü soru dönemi, sistemi, süre başlangıcını ve beklenen kanıtı söyler.

## 4. Bulgu yazımı (şart, bulgu, kanıt)

Her bulgu üç ayrı parçadan oluşur: hangi **şart** ihlal edildi, fiilen ne **bulundu** ve bunu hangi **kanıt** gösterdi. `Minör` ve `Majör` sınıflarında DÖF açılması zorunludur; `Gözlem` şart ihlali olmadan iyileştirme fırsatı gösterir, `dof_no` alanı `null` kalabilir.

### Zayıf

> **Şart:** Erişim hakları iyi yönetilmelidir.
> **Bulgu:** Geçici erişimlerde aksaklıklar görülmüştür.
> **Kanıt:** Çeşitli Jira kayıtları incelendi.

### Güçlü

> **Şart:** ISO/IEC 27001:2022 A.5.18 ve YS-SK-06 (`KPI-06-3`) gereği destek için açılan AWS Frankfurt geçici erişimleri açılıştan en geç 24 saat içinde ve talep kapanışından önce kapatılır.
> **Bulgu:** Ocak 2027'de açılan 20 geçici erişimden 3'ü, açılıştan itibaren 24 saat içinde kapatılmamıştır.
> **Kanıt:** Jira kayıtları (DESTEK-1142, DESTEK-1158, DESTEK-1164) ile AWS IAM günlüklerinde yetkilerin açılıştan 38 ile 52 saat sonra kaldırıldığı görülmüştür.

**Neden:** Şart, sapma sayısı ve izlenebilir kayıt numarası birlikte yazıldığında bulgu tartışmaya yer bırakmaz.

## 5. 5 Neden ile kök neden

5 Neden tekniği, ilk görünen hatadan başlayarak her yanıtı bir sonraki "Neden?" sorusuna sırayla bağlar. Zincir bir kişiyi suçlayarak değil, eksik süreç veya doğrulama adımını bularak biter.

### Zayıf

> 1) Erişim kapatılmamış. 2) Çalışan unutmuş. **Kök neden:** Personel dikkatsizliği.

### Güçlü

> 1) 3 geçici AWS yetkisi açılıştan itibaren 24 saat içinde kapanmadı. 2) Kapanışta erişim kapatma adımı atlandı. 3) Jira kapanış ekranı erişimin kapandığını sormuyordu. 4) Kartta yazan "kapanıştan önce erişim kontrolü" Jira ve AWS ayarına aktarılmamıştı. 5) Süreç kartı onaylanırken kontrolün sistemde kurulup denendiğini doğrulayan adım yoktu. **Kök neden:** Süreç kartına yazılan kontrollerin yürürlükten önce sistemde kurulduğunu doğrulayan adım bulunmaması.

**Neden:** Her adım bir öncekinin doğrudan nedenidir; kök neden sistemdeki onay boşluğunu ortaya çıkarır.

## 6. Düzeltme ile düzeltici faaliyetin farkı

**Düzeltme**, o an görülen hatayı ve etkisini giderir (anlık tepki). **Düzeltici faaliyet**, kök nedeni ortadan kaldırarak hatanın yeniden oluşmasını önler; benzer alanların taranmasını da kapsar (`benzer` alanı).

### Zayıf

> **Düzeltme:** Açık erişimler kapatıldı.
> **Düzeltici faaliyet:** Ekip uyarıldı, bundan sonra dikkat edilmesi istendi.

### Güçlü

> **Düzeltme:** Sistem Yöneticisi 2027-02-11 tarihinde üç yetkinin kapalı olduğunu IAM kaydından doğruladı, gecikme süresinde yetkisiz işlem olmadığını inceledi ve aktif 14 destek kaydında süresi geçmiş yetki bulunmadığını teyit etti.
> **Düzeltici faaliyet:** AWS geçici erişim atamasına açılıştan 24 saat sonra yetkiyi kaldıran bitiş zamanı eklendi; Jira kapanışına zorunlu onay alanı kondu; `YS-BG-PR-01` kart onay akışına "kontrol sistemde kuruldu ve denendi" adımı eklendi (`ys_degisikligi: "Evet"`).

**Neden:** Zaten kapanmış yetki yeniden kapatılmaz, etkisi ve aktif kayıtlar doğrulanır; kalıcı faaliyet ise hem teknik kilidi hem eksik onay adımını kurar.

## 7. Etkinlik doğrulama

Etkinlik doğrulama, DÖF kapatıldığı gün yapılmaz. Kapanıştan sonraki dönemin kayıtları ve fiilî denemeler, uygulamayı yapan rolden ayrı bir rol tarafından incelenir.

### Zayıf

> DÖF kapatıldığı gün Sistem Yöneticisi ekran görüntüsüne bakıp "Etkin" yazdı.

### Güçlü

> Bilgi Güvenliği Yöneticisi, 2027-04-12 tarihinde 9 Mart - 11 Nisan 2027 arasında açılan erişimlerin tamamını IAM günlüklerinden karşılaştırdı (24 saati aşan 0), onay alanı boşken Jira'nın kapanışa izin vermediğini, bir test yetkisinin süre sonunda kapandığını ve yeni onaylanan kartlarda doğrulama adımının işlendiğini görerek "Etkin" kararı verdi.

**Neden:** Kapanış anındaki ekran görüntüsü yalnız değişikliğin yapıldığını gösterir. Sonraki dönemin kayıtları ve testler kontrolün sahada çalıştığını kanıtlar.

## 8. YGG girdisi ve kararı

YGG girdisi, ham veri yığını değil; kaynak kayıt kodu ve standart maddesiyle özetlenmiş durum bilgisidir. YGG kararı ise hangi soruna dayandığını, kimin ne yapacağını, bitiş tarihini ve kaynak ihtiyacını açıkça yazar.

### Zayıf

> **Girdi:** Tetkik yapıldı, KPI'lar genel olarak iyi.
> **Karar:** Erişim güvenliği konusunda gerekli iyileştirmeler yapılacaktır.

### Güçlü

> **Girdi (`ÖRN-TT-01`, `ISO/IEC 27001 9.3, 9.2`):** `SR-06` iç tetkikinde 1 Minör (`ÖRN-B-01`) ve 1 Gözlem (`ÖRN-B-02`) tespit edildi. `ÖRN-DÖF-01` kapandı ve etkin doğrulandı; `KPI-06-3` Mart ayında %100 hedefine ulaştı, Nisan ölçümü ay sonunda yapılacak.
> **Karar (`ÖRN-K-01`):** Dayanak `ÖRN-DÖF-01` ve `KPI-06-3`. Teknoloji Direktörü, 2027-06-30 tarihine kadar GitHub Enterprise ve Google Workspace geçici yetkileri için haftalık otomatik kapanış raporu kurar. Kaynak ihtiyacı: Sistem Yöneticisi için 8 saatlik yapılandırma süresi, ek lisans maliyeti yok.

**Neden:** Ölçülü girdi üst yönetimin durumu görmesini sağlar; sorumlusu, termini ve kaynağı yazılı karar bir sonraki YGG'de izlenebilir.
