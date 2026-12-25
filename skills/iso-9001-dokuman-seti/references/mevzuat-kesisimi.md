# Türk Mevzuatı Kesişimi — Ürün ve Hizmet Şartları (KYS)

## İçindekiler

- 1. Neden bu dosya var
- 2. Künye kuralı
- 3. Çekirdek liste ve KYS bağlantısı
- 4. Sektöre göre eklenecekler
- 5. Saklama süreleri ve kişisel veri

---

## 1. Neden bu dosya var

ISO 9001 ayrı bir yasal şartlar listesi istemez; ancak 5.1.2 a (yasal ve düzenleyici
şartların belirlenmesi ve tutarlı karşılanması), 8.2.2 a 1 (ürün ve hizmet şartlarında
yasal şartlar), 8.3.3 c (tasarım girdisi), 8.5.5 a (teslim sonrası yükümlülük) ve Ek A.3
(uygulanamazlık yasal yükümlülüğü etkileyemez) denetçiye "ürününüze hangi mevzuat
uygulanıyor, nerede takip ediyorsunuz?" sorusunu sordurur. `YS-KY-LS-03` bu sorunun
cevabıdır; ISO 14001'deki uygunluk değerlendirmesi kadar ayrıntılı değildir, ama
uygulanabilirlik kararı ve kontrol sıklığı yazılıdır.

## 2. Künye kuralı

- Resmî Gazete tarih/sayısı ve madde numarası yalnız **teyitliyse** yazılır; değilse
  `[TEYİT: RG tarih/sayı]` etiketi korunur. Web erişimi varsa mevzuat.gov.tr üzerinden
  teyit edilir.
- Mülga mevzuat yazılmaz. Örnek: 4703 sayılı Kanun 7223 sayılı Kanun ile yürürlükten
  kalktı; ürün güvenliği atıfları 7223 üzerinden yapılır.
- Teknik düzenleme (CE) yönetmelikleri ürün grubuna göre seçilir; "tüm CE
  yönetmelikleri" diye toplu satır bırakılmaz.
- Sektörel süreler ve eşikler (garanti süresi, kullanım ömrü, yanıt süresi) yönetmelikten
  teyit edilmeden sayıyla yazılmaz: `[TEYİT]`.

## 3. Çekirdek liste ve KYS bağlantısı

`scripts/kayitlar_9001.py` (`yasal` anahtarı) bu listeyi başlangıç satırları olarak
basar; uygulanabilirlik kullanıcıyla teyit edilir.

| Mevzuat / şart | Ne zaman uygulanır | KYS bağlantısı |
|---|---|---|
| 7223 sayılı Ürün Güvenliği ve Teknik Düzenlemeler Kanunu | Ürün piyasaya arz ediliyorsa | 8.2.2, 8.3.3 c, 8.5.5, 8.7 (geri çağırma) |
| 6502 sayılı Tüketicinin Korunması Hakkında Kanun | Tüketiciye satış varsa | 8.2.1, 8.5.5, 9.1.2 (şikâyet) |
| 6563 sayılı Elektronik Ticaretin Düzenlenmesi Hakkında Kanun | Çevrim içi satış varsa | 8.2.1, 8.2.3.1 Not (web sitesi gözden geçirmesi) |
| 6698 sayılı Kişisel Verilerin Korunması Kanunu | Müşteri/tedarikçi kişisel verisi işleniyorsa | 8.5.3 (kişisel veri mülkiyet notu), 7.5.3 |
| 3516 sayılı Ölçüler ve Ayar Kanunu ve ölçü aletleri muayene mevzuatı | Ticari tartı/ölçü aleti kullanılıyorsa | 7.1.5 |
| 6102 sayılı Türk Ticaret Kanunu | Her ticari işletme | 7.5.3 saklama süreleri |
| Garanti Belgesi Yönetmeliği, Satış Sonrası Hizmetler Yönetmeliği | Garanti/servis yükümlülüğü olan ürün | 8.5.5 |
| Mesafeli Sözleşmeler Yönetmeliği | Uzaktan satış | 8.2 |
| Ticari Reklam ve Haksız Ticari Uygulamalar Yönetmeliği | Ürün/hizmet iddiası (katalog, web, ambalaj) | 8.2.2 b (iddiaları karşılayabilme) |
| 7223 kapsamındaki teknik düzenlemeler (makine, alçak gerilim, elektromanyetik uyumluluk, basınçlı ekipman, oyuncak, yapı malzemesi vb.) | Ürün grubuna göre | 8.3.3 c, 8.6 (uygunluk beyanı), 7.5 (teknik dosya) |
| Müşteri sözleşmesi, şartnamesi, müşteri kalite el kitabı | Kurumsal müşteri | 8.2.3, 8.4.3 |
| Kamu ihale sözleşme şartları | Kamu müşterisi | 8.2.3 |

## 4. Sektöre göre eklenecekler

| Sektör sinyali | Eklenecek şart (teyitle) | Not |
|---|---|---|
| Gıda temas malzemesi, ambalaj | Gıda ile temas eden madde ve malzemeler mevzuatı | ISO 22000/FSSC kapsamı ayrı skill değildir; uydurma madde yazılmaz |
| Tıbbi cihaz | Tıbbi cihaz yönetmelikleri | ISO 13485 şartları bu skill'in kapsamı dışında |
| Yapı malzemesi | Yapı malzemeleri yönetmeliği, performans beyanı | 8.6 serbest bırakmada performans beyanı |
| Yazılım / BT hizmeti | 6698, 5651 (yer/erişim sağlayıcı ise), sözleşme hizmet seviyesi | 27001/20000-1 kapsamdaysa entegre skill |
| Eğitim / danışmanlık hizmeti | Yetki/izin belgesi (varsa), mesafeli satış | Hizmet kabulü 8.6 |
| Otomotiv, havacılık tedarik zinciri | Müşteriye özgü şartlar (CSR) | IATF 16949 / AS 9100 ek şartları bu skill'de yok |

## 5. Saklama süreleri ve kişisel veri

- `YS-PR-05` saklama süresi tablosu: ticari belgeler için TTK'daki süre `[TEYİT]`,
  ürün izlenebilirlik kayıtları için ürün ömrü + garanti/servis süresi, kalibrasyon
  sertifikaları için cihazın kullanım süresi + 1 tetkik döngüsü önerilir; seçilen süre
  sayıyla yazılır.
- Müşteri şikâyeti ve geri bildirim kayıtlarında kişi adı, telefon, e-posta tutulmaz;
  kurum/segment ve kayıt numarası yeterlidir. Kişisel veri işlenmesi zorunluysa aydınlatma
  ve saklama süresi KVKK kapsamında ayrıca yazılır (27701 kapsamdaysa KVYS ile bağlanır).
- Müşteri mülkü kişisel veri ise (8.5.3 Not) kayıp veya yetkisiz erişim, KVKK veri ihlali
  bildirim süreciyle birlikte yürütülür; bildirim süresi Kişisel Verileri Koruma Kurulu
  kararından teyit edilir `[TEYİT]`.
