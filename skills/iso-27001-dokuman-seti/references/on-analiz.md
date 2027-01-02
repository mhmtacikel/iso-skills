# Ön Bilgi Toplama ve GAP Analizi

Firmadan gereken bilgi iki Excel formuyla alınır, birim ve süreçler çıkarılır, eksikler görüşmede tamamlanır, sonra madde bazlı GAP analizi yapılır. Görüşmede yalnız eksik ve çelişkili noktalar sorulur.

## İçindekiler

- 1. Ne zaman kullanılır
- 2. Akış
- 3. Birim yapısı
- 4. Süreç listesi
- 5. Tamlık bulguları
- 6. Görüşme ve profile işleme
- 7. Mevcut dokümanlar
- 8. GAP analizi
- 9. Kapılar
- 10. Her adımda geçerli kurallar

## 1. Ne zaman kullanılır

- Yeni projede açılış sorularının yerine kullanılır.
- GAP (boşluk) analizi veya mevcut dokümanların incelenmesi istendiğinde kullanılır.
- `00_HAFIZA/on_bilgi.json` dosyası olmayan eski projede kapılar eskisi gibi çalışır. Kullanıcı formu istemiyorsa açılış soruları sohbette sorulur.

Kayıt `<proje_klasoru>/00_HAFIZA/on_bilgi.json` dosyasındadır. Dosya elle düzenlenmez; cevaplar komutlarla yazılır.

## 2. Akış

| Sıra | İş | Komut |
|---|---|---|
| 0 | Proje profili yoksa açılır | `hafiza.py olustur` |
| 1 | Başlangıç formu basılır, firmaya gönderilir, dönen form okunur | `form`, `oku` |
| 2 | Birimler şemadan çıkarılır ve firmaya teyit ettirilir | `birimler` |
| 3 | Aday süreç listesi kurulur, firmayla karar verilir, onaylanır | `surecler` |
| 4 | Birim formu basılır ve dönen form okunur | `form`, `oku` |
| 5 | Eksikler görüşmede sorulur | `eksik`, `cevapla` |
| 6 | Cevaplar profile ve süreç kartlarına işlenir | `isle` |
| 7 | Mevcut dokümanlar taranır ve okunur | `envanter.py` |
| 8 | GAP tablosu, raporu ve doküman planı taslağı | `gap_analizi.py` |
| 9 | K1 ve K2 kapıları | `kapi.py` |

```bash
python scripts/hafiza.py olustur <proje_klasoru> --unvan "<tam unvan>" --standart iso-9001
python scripts/on_bilgi.py form --proje <proje_klasoru> --asama baslangic
python scripts/on_bilgi.py oku --proje <proje_klasoru> <dolu_form.xlsx>
python scripts/on_bilgi.py birimler --proje <proje_klasoru> <birimler.json>
python scripts/on_bilgi.py surecler --proje <proje_klasoru>
python scripts/on_bilgi.py form --proje <proje_klasoru> --asama birim
python scripts/on_bilgi.py eksik --proje <proje_klasoru>
python scripts/on_bilgi.py isle --proje <proje_klasoru>
```

- Birden çok standartta `--standart` her standart için bir kez yazılır.
- Formlar `00_HAFIZA/formlar/` altına basılır. Var olan dosyanın üzerine yazılmaz.
- Formun "Başlarken" sayfası nasıl doldurulacağını ve hangi sayfayı kimin dolduracağını anlatır. Firma yalnız sarı hücrelere yazar; cevabı yoksa soldaki sütundan "Bilmiyorum" veya "Bizde yok" seçer. Gri örnek satırları cevap sayılmaz; üzerine yazılırsa `oku` bunu `HATALI` satırda bildirir.
- Tek birimin formu gerekiyorsa `--birim "<birim adı>"` eklenir.
- `oku` komutu `HATALI` satır yazarsa o cevap alınmamıştır. Firmaya sorulur veya formda düzeltilip yeniden okutulur.
- `FARKLI` satırı, aynı soruya iki ayrı cevap geldiğini gösterir. Görüşmede alınan cevap formla ezilmez.
- Görüşmeden sonra gelen formu okurken `--kaynak form` varsayılandır. Firmanın belgesinden doldurulan form `--kaynak belge` ile okutulur.

## 3. Birim yapısı

Organizasyon şeması en baştan istenir. Şema da birim tablosu da yoksa birim formu basılmaz.

Form yalnız birim tablosuyla geldiyse `oku` birimleri kendisi yazar. Şema dosya olarak geldiyse şemayı okuyun ve `birimler.json` dosyasını hazırlayın:

```json
[{"birim": "Satış", "bagli": "Genel Müdürlük", "yonetici_rol": "Satış Müdürü", "kisi": 4,
  "lokasyon": "Gebze", "isler": ["Teklif verme", "Sipariş alma"]}]
```

Şemayı okurken:

- Kutu birimi gösterir. "Satış Müdürü" unvandır, birimin adı "Satış" olur.
- Kutudaki kişi adı alınmaz. Yalnız unvan yazılır.
- Boş, adsız veya yalnız kişi adı yazan kutu firmaya sorulur.
- Kurul ve komite birim değildir.
- Kesik çizgiyle bağlanan kutunun kime bağlı olduğu sorulur.
- Dış firmanın yaptığı iş (ör. muhasebe bürosu) birim sayılmaz; dış kaynak olarak yazılır.
- Aynı unvan iki birimi yönetebilir. Birimi olmayan küçük firma tek birimle yazılır.
- Yazımı farklı iki unvan kendiliğinden birleştirilmez; firmaya sorulur.

Listeyi yazmadan önce birim, üst birim ve unvanı tablo hâlinde firmaya gösterip teyit ettirin.

## 4. Süreç listesi

`surecler` komutu listeyi üç kaynaktan kurar: formdaki iş akışı, birimlerin yaptığı işler ve standartların süreç kütüphanesi. Akış ve birimden gelen süreç `var`, yalnız kütüphaneden gelen `aday` görünür.

```bash
python scripts/on_bilgi.py surecler --proje <proje_klasoru> --karar SR-03=var --birim "<birim adı>" --rol "<unvan>"
python scripts/on_bilgi.py surecler --proje <proje_klasoru> --karar SR-07=yok --gerekce "<neden yok>"
python scripts/on_bilgi.py surecler --proje <proje_klasoru> --ekle "<süreç adı>" --birim "<birim adı>" --rol "<unvan>" --tur "Destek süreci"
python scripts/on_bilgi.py surecler --proje <proje_klasoru> --birlestir SR-05 SR-02
python scripts/on_bilgi.py surecler --proje <proje_klasoru> --ad SR-02 "<yeni ad>"
python scripts/on_bilgi.py surecler --proje <proje_klasoru> --onayla
```

`--tur` değerleri: `Yönetim süreci`, `Ana süreç`, `Destek süreci`.

**İş akışındaki her satır ayrı süreç değildir.** "Fiyat hesaplanır", "teklif gönderilir" ve "teklif takip edilir" satırları tek bir teklif süreci olabilir. Şu durumda birleştirin:

- Aynı birim ve aynı sorumlu yürütüyorsa,
- Birinin çıktısı yalnız diğerine gidiyorsa,
- Aynı kayıt ve aynı göstergeyle izleniyorsa.

Sorumlusu veya sonucu farklı olan iki iş, adları benzese de ayrı kalır. `benzer` uyarısı gördüğünüz çiftleri firmaya sorun.

- Kütüphanedeki aday süreç firmada başka adla yürüyorsa adayı firmanın süreciyle birleştirin. Birleşen sürecin adı ve numarası hedefte kalır.
- "Yok" kararı gerekçe ister.
- Liste veya birimler değişirse onay düşer; yeniden onaylatın.

## 5. Tamlık bulguları

`eksik` komutu boşlukları soru olarak yazar. Her türde yapılacak iş:

| Bulgu | Firmaya sorun, sonra |
|---|---|
| Süreci olmayan birim | Birim ne iş yapıyor? Süreç ekleyin veya var olan sürecin birimini düzeltin. |
| Sahipsiz süreç | Sonuçtan hangi unvan sorumlu? `cevapla SR-NN.sahip_rol`. |
| İki sahipli süreç | Son sözü kim söylüyor? Tek unvan yazın. İki ayrı iş çıkarsa ikinci süreci ekleyin. |
| Alıcısız çıktı | Çıktı kime gidiyor? Bütün çıktı satırlarını `cevapla SR-NN.ciktilar` ile yeniden yazın. |
| Kaynaksız girdi | Girdi kimden geliyor? `cevapla SR-NN.girdiler`. |
| Şemada olmayan unvan | Şemadaki hangi unvan? Cevabı düzeltin. Yeni bir unvansa profildeki `roller[]` listesine ekleyin. |
| Sahipsiz görev alanı | Bu işi hangi birim yapıyor? `cevapla alan.ik "<birim adı>"`. Yapılmıyorsa `--durum yok`. |
| Birimsiz süreç | `surecler --karar SR-NN=var --birim "<birim adı>"`. |
| Aday süreç | Sizde var mı? `var` veya gerekçeli `yok` kararı verin. |
| Beklenen süreç listede yok | Bu işi kim, hangi adla yapıyor? Ekleyin veya adayla birleştirin. |
| Hiçbir süreçte görünmeyen madde | Bu işi hangi süreç yapıyor? O sürecin kartındaki `standart` alanına maddeyi yazın. Satır `eksik` çıktısında kalabilir; K2 karşılığı kartlardan denetler. |
| Çelişki veya iki farklı cevap | Hangisi doğru? Doğru olanı `cevapla` ile yazın. |

## 6. Görüşme ve profile işleme

```bash
python scripts/on_bilgi.py cevapla --proje <proje_klasoru> S-001 "<cevap>"
python scripts/on_bilgi.py cevapla --proje <proje_klasoru> SR-01.adimlar '[{"ad": "Teklif ver", "kim": "Satış Uzmanı", "is": "Fiyat ve süre yazar"}]'
python scripts/on_bilgi.py cevapla --proje <proje_klasoru> S-014 --durum bilmiyor
python scripts/on_bilgi.py isle --proje <proje_klasoru> --uygula
```

- Bir turda en çok 15 soru sorun. `eksik` listesi bu sırayla gelir: temel, tamlık, doküman, yararlı.
- "Ajanın tamamlayacakları" başlığındaki işler firmaya sorulmaz.
- "Bilmiyorum" cevap sayılmaz. "Bizde yok" cevaptır ve GAP tablosuna eksik olarak geçer. Temel sorularda (çalışan sayısı, kapsam, tehlike sınıfı gibi) "Bizde yok" soruyu kapatmaz; yalnız logo ve denetleyen kurum sorusunda kabul edilir.
- Tablo cevabı JSON satır listesidir. Sütun adları yanlışsa komut doğru adları yazar.
- Firmanın ticari tercihini (hedef değer, sorumluluk sınırı, kapsam dışı bırakma) siz seçmeyin; sorun.

`isle` önce yalnız önizleme yazar. Kullanıcıya gösterin, onaydan sonra `--uygula` ile çalıştırın. Dolu profil alanı değiştirilmez; `FARK` satırını kullanıcıya sorun.

Eksikli süreç kartı `00_HAFIZA/surecler/taslak/SR-NN.json` dosyasında kalır. Eksik alanları tamamlayıp `isle --uygula` komutunu yeniden çalıştırın; denetimden geçen kart `surecler/` altına taşınır. Firmanın vermediği gösterge hedefi öneridir ve `hedef_onay: false` kalır. Madde bağlantısını siz kurarsınız, firmaya sorulmaz.

## 7. Mevcut dokümanlar

Firmanın özgün dosyaları değiştirilmez, silinmez, taşınmaz. Taranan klasör proje klasörünün dışında veya ayrı bir alt klasör olmalıdır; envanter dosyası taranan klasörün içine yazılamaz.

```bash
python scripts/envanter.py <eski_dokuman_klasoru> <proje_klasoru>/00_HAFIZA/Envanter.xlsx
```

Sonra belgeleri okuyun ve her biri için bir karar verin:

| Karar | Ne zaman |
|---|---|
| Koru | Güncel, firmaya özel, maddeyi tam karşılıyor |
| Revize et | Kullanılıyor ama eksik, eski sürüme atıflı veya uygulamadan farklı |
| Birleştir | Aynı işi anlatan birden çok belge var |
| İptal önerisi | Yerine yenisi geçmiş veya artık uygulanmıyor. Kararı firma verir |

Kararları `00_HAFIZA/mevcut_belgeler.json` dosyasına liste olarak yazın:

```json
[{"dosya": "Satın Alma Prosedürü.docx", "kod": "PR-04", "maddeler": ["iso-9001:8.4"],
  "karar": "Revize et", "gerekce": "Tedarikçi değerlendirme ölçütü yazılmamış.",
  "yeni_kod": "YS-KY-PR-05", "oncelik": "Doküman kontrolü", "okundu": true}]
```

- `maddeler` alanına yalnız belgenin gerçekten karşıladığı maddeleri yazın. "Koru" kararlı belge o maddeleri "Var" yapar.
- Açılamayan, bozuk veya şifreli belge için `okundu: false` yazın ve kararı boş bırakın. Okunmamış belge dayanak olmaz.

## 8. GAP analizi

```bash
python scripts/gap_analizi.py taslak --proje <proje_klasoru>
python scripts/gap_analizi.py dogrula --proje <proje_klasoru>
python scripts/gap_analizi.py tablo --proje <proje_klasoru>
python scripts/gap_analizi.py rapor --proje <proje_klasoru>
python scripts/gap_analizi.py plan --proje <proje_klasoru>
python scripts/gap_analizi.py plan --proje <proje_klasoru> --uygula
```

`taslak` her madde için bir satırı `00_HAFIZA/gap.json` dosyasına yazar. Satırları gözden geçirin. Elle değiştirdiğiniz satır yeniden taslakta korunur.

İki dayanak vardır:

- **Belge görüldü:** okunan belge. "Var" yalnız bununla yazılır.
- **Firma beyanı:** formdaki veya görüşmedeki cevap ya da tamamlanmış süreç kartı (`surecler/SR-NN.json`; `taslak/` sayılmaz). En fazla "Kısmen" olur. Bu yüzden `taslak` komutundan önce süreç kartlarını tamamlayın.

Bilgi yoksa satır "Değerlendirilmedi" kalır. "Uygulanmaz" gerekçe ister ve hariç tutulamayan maddede reddedilir. "Yok" ve "Kısmen" satırında yapılacak iş yazılır. `sorumlu` alanına unvan yazılır.

**"Yasal risk" önceliğini siz atarsınız.** Betik bunu kendisi yazmaz. Şu üç koşul birlikte sağlanmalıdır:

1. Satır "Yok" veya "Kısmen".
2. Eksik, yasal bir yükümlülüğü karşılamıyor. Örnek: süresi geçmiş risk değerlendirmesi, yapılmamış zorunlu eğitim veya periyodik kontrol, verilmemiş aydınlatma metni.
3. Yükümlülük ilgili standardın skill'indeki mevzuat kaynağında yazıyor. Dayanağı `eksik` alanına yazın.

Kaynakta bulamadığınız yükümlülüğü "yasal risk" saymayın; kullanıcıya teyit edilmesi gereken konu olarak bildirin.

- `tablo` Excel tablosunu, `rapor` firmaya sunulacak kısa Word raporunu `00_HAFIZA/gap/` altına yazar. Dosyaları açıp kontrol edin.
- Uygunluk yüzdesi verilmez. Rapor belgelendirme denetimi yerine geçmez.
- `plan` eksik maddelerin dokümanlarını plana "planlandı" olarak ekler. Önce önizlemeyi gösterin. Planın kesin onayı K2'de alınır.

## 9. Kapılar

```bash
python scripts/kapi.py K1 --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
python scripts/kapi.py K2 --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
```

- K1, başlangıç formunun temel soruları açıksa geçmez.
- K2, bütün temel sorular cevaplanmadan ve süreç listesi onaylanmadan geçmez. Bilgi bekleyen dokümanları da listeler.
- K3 ve basım, bilgisi eksik dokümanı reddeder; diğerleri basılır.

## 10. Her adımda geçerli kurallar

- Kişi adı, sağlık verisi ve parola hiçbir dosyaya yazılmaz. Yalnız unvan yazılır.
- Firmanın özgün dosyaları değiştirilmez.
- Firmaya sorulacak ticari tercih uydurulmaz. Bilinmeyen bilgi boş kalır.
