# Süreç Kartından İç Tetkik Sorusu Üretme

Bu rehber, `00_HAFIZA/surecler/SR-NN.json` süreç kartlarından firmaya özel iç tetkik soruları üretme, örneklem seçme ve kanıt isteme yöntemini anlatır. `surdurme.py hazirlik --tur tetkik` komutu madde karşılama matrisinden taslak bir `İç Tetkik Soru Listesi.xlsx` üretir; bu rehber o listeyi sahada işe yarayan sorularla derinleştirmek için kullanılır.

## 1. Tetkikçi bağımsızlığı, yetkinlik ve hazırlık

Tetkikçi ve baş tetkikçi, tetkik edilen sürecin sahibi veya o süreçteki KPI'ların sorumlusu olamaz (`tetkikci_rol != sahip_rol`). Tetkikçinin teknik kaydı okuma yetkinliği `YS-FR-01`'de kayıtlı değilse oturuma bağımsız bir teknik uzman eşlik eder. Oturum başlamadan önce tetkikçi şu dört kaynağa bakar:

1. İlgili süreç kartı (`00_HAFIZA/surecler/SR-NN.json` ve `YS-SK-NN`).
2. `YS-FR-06` içindeki o sürece ait son 3–6 aylık KPI ölçümleri.
3. `YS-FR-04` içindeki açık veya yeni kapanmış DÖF kayıtları.
4. `YS-LS-03` içindeki o sürece bağlı standart maddeleri ve beklenen kanıtlar.

## 2. Süreç kartı alanlarından soru türetme

Süreç kartının her bölümü farklı bir tetkik sorusuna dönüşür:

| `SR-NN.json` alanı | Ne kontrol edilir | Soru kurma kalıbı |
|---|---|---|
| `adimlar[]` (`ad`, `kim`, `is`) | Adımın fiilen yazılı sırayla ve süre sınırı içinde yürütülmesi | "[Adım] adımında [sorumlu rol] [işi] nasıl yürütüyor? Son dönemden bir kayıtta başlangıç ve bitiş zamanını gösterir misiniz?" |
| `riskler[]` (`tur`, `ne`, `kontrol`, `olcut`) | Risk kontrolünün çalıştığı, ölçüt aşıldığında tepki verildiği, fırsatın izlendiği | "[Risk] riskine karşı tanımlanan [kontrol] son ayda nasıl çalıştı? [Ölçüt] aşıldığında hangi kayıt açıldı?" |
| `kanitlar[]` (`kayit`, `yer`, `saklama`) | Kaydın belirtilen sistemde tutulduğu, erişilebilir olduğu ve saklama süresine uyulduğu | "[Yer] içinden [kayıt] için seçtiğim 3 örneği açar mısınız? [Saklama] süresi dolunca ne yapılıyor?" |
| `kpi[]` (`no`, `ad`, `hedef`, `uyari`, `kaynak`, `sorumlu`) | Ölçümün gerçek veriden hesaplandığı ve hedef dışı ayda aksiyon alındığı | "[KPI No] için son 3 ayın `YS-FR-06` değerini [kaynak] verisiyle karşılaştıralım. Uyarı sınırı geçilen ayda ne yapıldı?" |
| `standart[]` (`std`, `maddeler`, `nasil`) | Sürecin ilgili standart maddesini fiilen karşıladığı | "[Madde] için kartta '[nasil]' yazıyor; bunu son kapatılan iki kayıtta nasıl doğrulayabiliriz?" |

## 3. Açık uçlu soru ve kanıt isteme

Tetkik sorusu "var mı" veya "yapıyor musunuz" diye sorulmaz; bu sorular görüşülen kişiyi "evet" demeye yönlendirir. İyi soru **nasıl**, **hangi kayıtla**, **ne zaman** ve **istisna olunca ne yapılır** sorularını kurar ve mutlaka bir kanıt ister.

### Zayıf

- **Adım sorusu:** "Müşteri destek taleplerini zamanında çözüyor musunuz?"
- **Risk sorusu:** "Geçici erişim riskine karşı önlemleriniz yeterli düzeyde mi?"
- **KPI sorusu:** "KPI ölçümleriniz düzenli olarak yapılıyor mu?"

### Güçlü

- **Adım sorusu:** "Jira Destek kuyruğunda geçen ay açılan bir yüksek öncelikli talebi açalım; 15 dakikalık alındı bildiriminin saatini ve müşteri doğrulama kaydını gösterir misiniz?"
- **Risk sorusu:** "Geçici erişimin açık kalması riskinde ölçüt '24 saatten uzun açık erişim: 0' olarak yazılmış. Ocak 2027'de açılan geçici AWS yetkilerinin açılış ve kapanış saatlerini IAM günlüğünden karşılaştıralım."
- **KPI sorusu:** "`KPI-06-3` Ocak 2027'de %85 ile %100 hedefinin altında kalmış. Açılıştan 24 saat içinde kapanmayan 3 kaydı ve açılan düzeltici faaliyeti gösterir misiniz?"

**Neden:** Zayıf sorular ölçülemez ifade taşır ve beyanla kapanır. Güçlü sorular doğrudan sistem kaydına iner ve süreç kartındaki somut sayısal ölçütü test eder.

## 4. Örneklem alma kuralları

Tetkikçi, görüşülen kişinin hazır tuttuğu tek örnekle yetinmez; örneklemi kendisi seçer. Aşağıdaki adetler uygulama **önerisidir**, standart şartı değildir:

- **Kayıt sayısına göre örneklem (öneri):** Yılda 20'den az kayıtta tamamı veya en az 3 kayıt; 20 ile 200 arası kayıtta 5–8 kayıt; 200'den fazla kayıtta 8–12 kayıt.
- **Zaman dağılımı:** Örnekleri tek haftadan değil, son 3–6 ayın farklı aylarından seç.
- **İstisna ve yüksek risk odağı:** Yalnız sorunsuz kapanmış kayıtları değil; süresi aşan, reddedilen, acil açılan, dış kaynaklı veya yeni çalışanın yürüttüğü kayıtlardan en az 1–2 örnek al.
- **Uçtan uca iz sürme:** Seçilen bir kaydı baştan sona takip et. Örnek: Jira destek talebi → geçici AWS erişim onayı → açılıştan 24 saat içinde erişim kapanışı → `YS-FR-06` aylık KPI değeri.

## 5. Kanıt yazımı ve sonuç sınıflaması

Soru listesinde `Görülen Kanıt` sütununa "görüldü" veya "uygun" yazılmaz. Kayıt numarası, tarih ve kontrol edilen değer yazılır (ör. "Jira DESTEK-1142, 2027-01-14, AWS erişimi açılıştan 42 saat sonra kapatılmış").

| Sonuç | Ne zaman seçilir | Sonraki adım |
|---|---|---|
| `Uygun` | Şart ve süreç ölçütü görülen kanıtla doğrulandı | Bulgu açılmaz (`bulgu_no: null`) |
| `Gözlem` | Şart ihlal edilmedi ama kayıt biçimi veya eğilim iyileştirmeye açık | Bulgu kaydı yazılır; DÖF isteğe bağlıdır |
| `Minör` | Şartta tekil veya sınırlı sapma var; sistemin bütününü durdurmuyor | Bulgu kaydı ve DÖF zorunludur |
| `Majör` | Zorunlu bir şart hiç uygulanmıyor veya tekrarlayan yaygın ihlal sistemi çalışmaz kılıyor | Bulgu kaydı, hızlı düzeltme ve DÖF zorunludur |

## 6. ISO/IEC 42001 için hazır soru bankası

Kapsamda ISO/IEC 42001 varsa standart maddeleri ve Ek A kontrolleri için sıfırdan soru listesi kurmak gerekmez. `skills/iso-42001-dokuman-seti` içindeki hazır soru bankası (`assets/denetim_sorulari_42001.json`, 65 bölüm ve 208 soru) doğrudan kullanılabilir. Bu banka `kayitlar_42001.py --hangi soru_bankasi` komutuyla `07_Denetim_Hazirlik/Denetim-Soru-Bankasi.xlsx` olarak üretilir.

Kullanıcıya bu hazır bankanın varlığını hatırlat; soruları bu rehbere kopyalama. Bankadaki genel kontrol sorularını, süreç kartından (`SR-NN.json`) türetilen firmaya özel süreç ve KPI sorularıyla birleştirerek oturum planını tamamla.
