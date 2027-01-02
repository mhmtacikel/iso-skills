# 4.6 Mevcut dokümanı olan projeler: tasarım

Durum: kullanıcı 2027-01-02'de dört öneriyle birlikte onayladı. Taslağı ayrı bir model (Gemini) inceledi; bulguları işlendi.

## Amaç

4.5 eski belgeleri okuyup her birine karar veriyor (Koru, Revize et, Birleştir, İptal önerisi) ve kararı GAP tablosuna yazıyor. İş orada duruyor: düzeltmeyi kimse yapmıyor, yeni set eski belgelerden habersiz üretiliyor. 4.6 bu kararları uygular. Sonuçta firmanın elinde tek bir set olur: korunan, düzeltilen ve yeni yazılan belgeler bir arada.

## Başarı ölçütü

- Firma kendi belgesini tanır. Düzeltilen belgede neyin neden değiştiği görülür.
- Eski belgedeki kural (süre, eşik, onay yetkisi, istisna) sessizce kaybolmaz.
- Özgün dosyalar değişmez, silinmez, taşınmaz.
- Onaylanmamış metin eski imza ve tarihin altında görünmez.
- Tek belge listesi, tek kod düzeni; kırık atıf yok.

**Başarısızlık sayılan:** eski setin yanına ikinci bir set koymak; eski belgeyi özetleyip ayrıntısını atmak; firmanın yapmadığı bir uygulamayı düzeltme diye yazmak.

## Yollar

| | Ne yapılır | İyi yanı | Kötü yanı |
|---|---|---|---|
| A. Hepsini yeniden yaz | Eski metin kaynak dosyaya alınır, şablonla basılır | Mevcut kapılar aynen çalışır, görünüm tek tip | Küçük eksik için bütün belge değişir; ayrıntı kaybı riski en yüksek |
| B. Hepsini yerinde düzelt | Word kopyasında yalnız gereken yer değişir | Biçim ve alışkanlık korunur, onay kolay | Çok eski belgede yama üstüne yama; birleştirme yapılamaz |
| **C. Belgeye göre (öneri)** | Küçük düzeltme yerinde; büyük değişiklik ve birleştirme yeniden yazılarak | Her belgeye gerektiği kadar iş | İki yol birden bakım ister |

## Karara göre yapılan iş

| GAP kararı | 4.6'da ne olur |
|---|---|
| Koru | Aynen kopyalanır; kodu, revizyonu ve onayı geçerli kalır. Kodu veya içindeki bir atıf değişecekse artık "Koru" değildir, yerinde düzeltilir ve yeniden onaya gider |
| Revize et, yerinde | En çok 10 değişiklik varsa ve hepsi düz paragraf veya tablo satırıysa. Biri bile uygulanamıyorsa yeniden yazılır |
| Revize et, yeniden yaz | Bölüm düzeni değişiyorsa, belge çok eskiyse, PDF'se veya yerinde düzeltme sınırını aşıyorsa |
| Birleştir | Yeniden yazılır; kaynak belgelerin hepsinin hüküm listesi tek belgede izlenir |
| İptal önerisi | Sete girmez, gerekçesiyle listelenir. Firma karar verir |
| GAP'te "Yok" | Yeni belge bugünkü yolla üretilir, firmanın kod düzeni ve kimliğiyle |

Yöntemi komut önerir, kullanıcı planla birlikte onaylar.

## Akış

1. **Revizyon planı.** `mevcut_belgeler.json` ve `gap.json` dosyalarından `Revizyon Planı.xlsx` çıkar: belge, karar, yöntem, yapılacak değişiklikler, dayandığı madde, yeni kod. Onaylanan satırlar profildeki tek doküman planına yazılır; `gap_analizi.py plan` ile aynı listedir. Onay K2'nin parçasıdır, onaysız belge üretilmez.
2. **Çelişki.** Eski belgede "30 gün", onaylı süreç kartında "15 gün" yazıyorsa kullanıcıya sorulur. Cevap hem karta hem belgeye işlenir.
3. **Ön kontrol.** Dosyada açık izlenen değişiklik, parola veya düzenleme kısıtı varsa durulur ve firmadan temiz kopya istenir.
4. **Değişiklik listesi.** Ajan her belge için yazar: yer, işlem (değiştir, ekle, sil), eski ve yeni metin, neden, dayanak.
5. **Uygulama.** Birim her zaman bütün paragraf veya bütün tablo satırıdır, sözcük değildir. Böylece Word'ün metni parçalara bölmesi sorun olmaz. Aynı listeden iki kopya çıkar: izli ve temiz. Bir satır bile uygulanamazsa hiçbir kopya yazılmaz; sebebi bildirilir.
6. **Hüküm izi.** Yeniden yazılan belgede eski belgenin kuralları tek tek listelenir: kim, neyi, ne zaman, hangi koşulda, istisnası. Her hükmün yeni belgedeki yeri veya çıkarılma nedeni yazılır. Komut listenin tamlığını sayı, süre, kod ve rollerle sınar; anlamı ayrı denetçi karşılaştırır. Komut tek başına "kayıp yok" demez.
7. **Atıflar.** Kod değişirse `Kod Geçiş Tablosu.xlsx` üretilir ve atıflar tam kod eşleşmesiyle değiştirilir. Revizyon tarihçesi ve "yerine geçtiği belge" notundaki eski kod kalır. Birleştirilen belgeye bölüm numarasıyla verilen atıf kendiliğinden değişmez, gözden geçirilecek diye işaretlenir.
8. **Denetim ve teslim.** Belgeyi yazmayan bir model eski ve yeni metni karşılaştırır. Firma belgesi başka sağlayıcıya ancak kullanıcı izin verirse gider; yoksa aynı araçta temiz bir oturum denetler.

Teslim klasörleri: temiz set (bugünkü `03_YS_DOKUMANLARI` düzeni), izli kopyalar ve iptal önerilenler listesi `07_Denetim_Hazirlik` altında.

## Kurallar

- Değişiklik yalnız GAP satırına, mevzuata veya firmanın cevabına dayanır. "Daha iyi yazılabilir" gerekçe değildir.
- Bilgi eksikse metin uydurulmaz. `[DOLDURULACAK: …]` kalan belge K3'ten geçmez, temiz sete girmez; soru görüşme listesine eklenir.
- Düzeltilen belgede eski onay, imza ve yürürlük tarihi boşaltılır, belge "Taslak" durumuna geçer. Boşaltılamıyorsa (resim imza gibi) elle yapılacak iş olarak yazılır ve belge temiz sete girmez.
- Revizyon numarası belgenin kendi düzenine göre artar (`02` → `03`, `Rev.B` → `Rev.C`). Düzen anlaşılmazsa sorulur.
- "Koru" belgede yalnız kod, atıf ve kişi verisi taranır. Onay bloğundaki ad bulgu sayılmaz.
- Çalışma dosyalarına kişi adı, sağlık verisi ve parola yazılmaz; alıntıda ad yerine rol konur.
- Tarihsel kayıtlar (eski tetkik raporu, eğitim formu) değiştirilmez ve taşınmaz; yerleri listelenir.

## Excel dosyaları

Yaşayan listeler (risk, çevre boyutu, varlık, tedarikçi) ya olduğu gibi korunur ya yeni forma aktarılır. Aktarımda sütun eşlemesi önce kullanıcıya gösterilir. Karşılığı olmayan sütun "Aktarılamayanlar" sayfasına yazılır. Eski puan yeni ölçeğe çevrilmez; eski puanı ve yöntemi ayrı sütunda durur. Yeni liste onaylanana kadar eski değerlendirme yürürlüktedir.

## Teknik yerleşim

- Yeni ortak betik: `_ortak/scripts/revizyon.py` (`plan`, `uygula`, `iz`, `birlestir`); Word motoru `docx_duzelt.py`, hüküm karşılaştırması `hukum_izi.py`.
- `mevcut_belgeler.json` geriye uyumlu genişler: `yol` (klasöre göre), `revizyon`, `yontem`, `hedef` (birleştirmede).
- Kullanılan mevcut parçalar: `envanter.py`, `gap_analizi.py`, `ys_sablon.py` (`karma`), `render.py`, `tutarlilik_tarama.py`.
- Yöntem `on-analiz.md` §7'nin devamı olarak ortak bir referansta durur. Dokuz standart skill'i ve entegre skill oraya bağlanır. Yeni skill açılmaz.
- `mevcut_belgeler.json` olmayan projede davranış değişmez.
- **İlk iş deneme:** paragraf düzeyinde izli ve temiz kopya, kurgusal 5 belgede denenir ve Word'de açılır. Tutmazsa izli kopya yerine değişiklik tablosu verilir; kullanıcıya bildirilir.

## Kapsam dışı

- `.doc` ve `.xls` dosyalarını kendiliğinden çevirmek. Word veya LibreOffice varsa kopyada çevrilir, yoksa `.docx` istenir.
- PDF'i yerinde düzeltmek.
- Metin kutusu, SmartArt ve resim içindeki yazı; elle yapılacak iş olarak bildirilir.
- İngilizce belge revizyonu, QDMS gibi sistemlere yükleme.

## Sınama

- Her kural için önce kalan test.
- 4.5'teki eski dokümanlı kurgusal üretim firması (9001, 14001, 45001) baştan sona yürütülür. Belgelere bilerek kusur konur: eski standart atfı, çift kod, çelişen süre, eksik madde, dolu imza bloğu, açık izlenen değişiklik, parçalı metin.
- Ölçülen: düzelen kusur, kaybolan hüküm, istenmeyen değişiklik. Son ikisinin hedefi 0.
- Kopyalar PDF'e çevrilip sayfa sayfa bakılır. Gerçek belge çeşitliliği ancak firma denemelerinde görülür.

## Kullanıcının onayladığı kararlar

1. **Yol:** A, B veya C. Öneri C.
2. **Kodlar:** Firmanın kodları mı kalsın, `YS-` düzenine mi geçilsin? Öneri: düzen tutarlıysa kalsın, yeni belgeler de o düzende kod alsın; çakışma varsa yalnız çakışan belgeler yeni kod alsın. Bütün seti `YS-`e geçirmek bütün belgeleri yeniden onaya sokar.
3. **Görünüm:** Yeni ve yeniden yazılan belgeler firmanın kimliğiyle mi, bizim şablonla mı? Öneri: bugünkü `karma` modu (firmanın anteti, yazı tipi, rengi ve sayfa ölçüsü; bölüm düzeni bizim). Firmanın belgesini birebir taklit etmek kapsam dışı.
4. **Excel aktarımı:** Öneri: 4.6'da bütün Excel listeleri olduğu gibi korunsun, aktarım 4.6.1'e kalsın. Yaşayan risk kayıtlarında hata riski en yüksek iş budur.
