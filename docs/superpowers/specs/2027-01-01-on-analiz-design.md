# Ön bilgi toplama ve GAP analizi (önerilen sürüm 4.5.0)

## Context

Bugün doküman setine 6–11 açılış sorusuyla başlanıyor. Sorular her standardın `gorusme-rehberi.md` dosyasında düz metin olarak duruyor ve sohbette soruluyor. Firmaya gönderilecek form, cevapların tutulduğu bir kayıt ve eksik bilgiyi izleyen bir denetim yok. Boşluk analizi için ortak araç da yok; yalnız 45001'de yazılı bir yöntem ve klasör tarayan `envanter.py` var.

**Amaç:** Firmadan gereken bilgi baştan ve kolayca alınsın, mevcut durum madde madde görülsün, doküman planı bu sonuca dayansın.

**Kullanıcının kararları**
- Firmaya önce Excel formu gider. Görüşmede yalnız eksik ve çelişkili noktalar sorulur.
- Form birimlere göre bölünür. Ortak soru, kaç standart olursa olsun bir kez sorulur.
- Temel bilgi yoksa üretim başlamaz. Diğer eksiklerde yalnız o bilgiye bağlı doküman bekler.
- GAP sonucu, firmaya sunulacak kısa Word raporu ve madde madde Excel tablosudur.
- **Birim yapısı ve süreçlerin eksiksiz tespiti işin merkezindedir.** Sorular, süreç kartı cevaplardan doğrudan çıkacak biçimde kurulur.
- Organizasyon şeması en baştan istenen zorunlu belgedir.
- "Standart ekle" bu işten sonraya kalır.
- İşi lider oturum düzenler; Herdr ile uygun agy ve Claude modelleri çalışır. Ara onay beklenmez, sonuç sabah bildirilir.

## Kullanıcının göreceği akış

1. **Başlangıç formu (kısa):** unvan, kapsam, lokasyon, çalışan sayısı, logo, **organizasyon şeması**, birim listesi, ana işler, mevcut doküman listesi.
2. Şema ve cevaplardan birim ağacı ve süreç listesi taslağı çıkar; firma veya danışman teyit eder.
3. **Birim formu:** sayfalar firmanın gerçek birimlerinden oluşur. Her birim kendi süreçlerini ve standart sorularını cevaplar.
4. Formlar okunur. Eksik, çelişkili ve "bilmiyorum" denen cevaplardan kısa bir görüşme listesi çıkar.
5. Mevcut dokümanlar taranır ve okunur. Süreç kartı taslakları, `GAP Tablosu.xlsx` ve `GAP Raporu.docx` üretilir.
6. Onaydan sonra cevaplar profile ve süreç kartlarına, kararlar doküman planına aktarılır. Set bugünkü K1–K4 akışıyla üretilir.

## Tasarım

**Yapı:** Yeni giriş skill'i `iso-on-analiz`. Motoru `_ortak/scripts` içinde durur ve `iso-surdurme` gibi bütün skill'lere kopyalanır. Böylece tek standart kuran kullanıcı da aynı adımı kendi skill'inden çalıştırır.

### Birim ve süreç tespiti (ana bölüm)

**Birimler.** Şema görsel, PDF, Word veya Excel olabilir. Ajan okur, kişi adlarını almadan birim, üst birim ve unvanı profildeki `organizasyon[]` ve `roller[]` alanlarına taslak yazar. Şema yoksa formdaki birim tablosu (birim, bağlı olduğu birim, yönetici unvanı, kişi sayısı, lokasyon) doldurulur ve şema bundan çıkar. Biri olmadan süreç aşamasına geçilmez.

**Süreç listesi üç yoldan çıkarılır, sonra karşılaştırılır:**
- İş akışı: müşteri talebinden teslim ve tahsilata kadar sırayla ne yapılıyor?
- Birim: bu birim ne iş yapar, kimden ne alır, kime ne verir?
- Kütüphane: standartların `surec_kutuphanesi.json` adaylarından hangisi firmada var?

**Süreç soruları kartın alanlarıyla bire bir eşleşir** (`_ortak/scripts/surec.py`):

| Firmaya sorulan | Karttaki alan |
|---|---|
| Bu iş ne zaman başlar, ne zaman bitmiş sayılır? | `baslangic`, `bitis` |
| Kimden ne gelir, kime ne gider? | `girdiler`, `ciktilar`, `musteri`, `onceki`, `sonraki` |
| Sırayla neler yapılır, her adımı hangi unvan yapar? (3–7 adım) | `adimlar` |
| Sonuçtan kim sorumlu, hangi birim ve nerede? | `sahip_rol`, `birim`, `lokasyon` |
| Hangi program, makine, dış firma kullanılır? Hangi eğitim şart? | `kaynak`, `dis_kaynak`, `yetkinlik` |
| En son ne ters gitti, nasıl önleniyor? | `riskler` |
| İyi gittiğini hangi rakamdan anlıyorsunuz, bugünkü değeri ne? | `kpi` |
| Yapıldığını hangi kayıt gösterir, nerede ve ne kadar saklanır? | `kanitlar` |

Madde bağlantısını firma değil ajan kurar. Firmanın vermediği KPI hedefi önerilir ve `hedef_onay: false` kalır.

**Tamlık kontrolü:** süreçsiz birim, sahipsiz veya iki sahipli süreç, kimsenin almadığı çıktı, kaynağı olmayan girdi, şemada bulunmayan unvan, hiçbir sürece düşmeyen madde, kütüphanede "her kuruluşta" denip listede olmayan süreç. Her biri görüşme listesine soru olarak düşer.

### 1. Soru bankası: `_ortak/scripts/soru_bankasi.json`

Her sorunun alanları: numara, standart(lar), birim, soru, neden sorulduğu, örnek cevap, cevap türü (metin, sayı, tarih, seçenek, tablo), istenecek belge, sorulma koşulu, profil alanı, bağlı dokümanlar ve maddeler, önem.

| Önem | Anlamı | Eksikse |
|---|---|---|
| Temel | Organizasyon şeması veya birim tablosu, onaylı süreç listesi, unvan, kapsam, lokasyon, çalışan sayısı, düzenlenmiş sektör, logo ve standarda özgü temel bilgi (45001 tehlike sınıfı, 14001 çevre izni, 27701 veri sorumlusu/işleyen rolü gibi) | Üretim başlamaz |
| Doküman | Belirli dokümanların yazılması için şart olan bilgi | Yalnız o dokümanlar bekler |
| Yararlı | Metni zenginleştiren bilgi | Üretim sürer, not düşülür |

- Bankadaki sorular görev alanına bağlıdır (yönetim, İK, bilgi işlem, satın alma, operasyon, satış, İSG, çevre, hukuk/KVKK vb.). Görev alanı firmanın gerçek birimiyle eşleştirilir; eşleşmeyen alan sahipsiz iş olarak sorulur.
- Başlangıç kaynağı: dokuz `gorusme-rehberi.md`, `madde-4-10.md`, `dokuman-listesi.md` ve taslakların `alanlar` listesi. Aynı bilgi iki kez sorulmaz.
- Soru sayısı sınırlı tutulur: tek standartta en çok 40, entegre projede birim başına en çok 25. Süreç tablosu bu sayının dışındadır; süreç başına en çok 10 kısa alan sorulur.

### 2. Form ve cevaplar: `_ortak/scripts/on_bilgi.py`

Komutlar: `form --asama baslangic|birim`, `oku`, `eksik`, `isle`.

- `form`: birim sayfaları, seçenek listeleri, "Bilmiyorum" ve "Bizde yok" seçenekleri, istenecek belgeler sayfası. Kişi adı, sağlık bilgisi ve parola istenmediği ilk sayfada yazar.
- `oku`: cevapları `00_HAFIZA/on_bilgi.json` dosyasına kaynağı (form, görüşme, belge) ve tarihiyle yazar. Form yeniden okununca görüşmede düzeltilen cevap ezilmez, fark bildirilir.
- `eksik`: önem sırasıyla görüşme listesi, çelişkiler ve bekleyen dokümanlar. Bir turda en çok 15 soru verir.
- `isle`: onaylanan cevapları `proje_profili.json` alanlarına, süreç cevaplarını `00_HAFIZA/surecler/SR-NN.json` taslaklarına aktarır ve `surec_dogrula` ile denetler. Dolu alanı sormadan değiştirmez.
- "Bilmiyorum" cevap sayılmaz. "Bizde yok" cevaptır ve GAP tablosuna eksik olarak geçer.

### 3. Mevcut dokümanlar: `_ortak/scripts/envanter.py`

45001'deki betik ortak klasöre taşınır, dokuz standardın doküman kodlarını tanır hâle gelir. 45001'deki çıktısı değişmez. Orijinal dosyalara yazılmaz; rapor firma klasörünün dışına, `00_HAFIZA` altına konur.

Ardından her belge okunur ve bir karar alır: koru, revize et, birleştir, iptal önerisi. Kararların yöntemi 45001 `mevcut-set-analizi.md` §2–3'ten ortak `references/on-analiz.md` dosyasına genelleştirilir.

### 4. GAP analizi: `_ortak/scripts/gap_analizi.py`

- Satırlar `maddeler.json` içinden, seçilen standart ve sürüme göre gelir (`madde_matrisi.maddeler_yukle`). Entegre projede ortak maddeler birlikte gösterilir (`madde_matrisi.grupla`).
- Her satırda: durum (Var, Kısmen, Yok, Uygulanmaz, Değerlendirilmedi), dayanak türü (belge görüldü / firma beyanı), kanıt, eksik olan, yapılacak iş, ilgili doküman kodu, öncelik, sorumlu unvan.
- Kurallar: belgesi görülmeyen madde "Var" yazılamaz, en fazla "Kısmen" olur. Bilgi yoksa "Değerlendirilmedi" kalır. "Uygulanmaz" gerekçe ister ve hariç tutulamayan maddede reddedilir (`_haric_tutulabilir`).
- Öncelik sırası: yasal risk, büyük uygunsuzluk adayı, doküman kontrolü, biçim.
- **Word raporu (4–6 sayfa):** kapsam ve yöntem, genel durum, ilk 10 eksik, mevcut dokümanların kararları, firmadan beklenenler, iş sırası. Raporda uygunluk yüzdesi verilmez ve raporun belgelendirme denetimi yerine geçmediği yazar.
- Onaylanan sonuç doküman planına taslak satır olarak aktarılır. Planın kesin onayı yine K2'de alınır.

### 5. Kapılar: `_ortak/scripts/kapi.py`

- **K1/K2:** temel sorulardan biri açıksa geçmez. K2 bekleyen dokümanları ve eksik soruyu listeler.
- **K3 ve `render.py`:** bilgisi eksik doküman basılmaz, diğerleri basılır.
- `on_bilgi.json` bulunmayan eski projelerde davranış değişmez, yalnız uyarı verilir.

### 6. Yönergeler ve sürüm

- Yeni `skills/iso-on-analiz/SKILL.md` ve `_ortak/references/on-analiz.md`.
- Dokuz standart ile `iso-entegre-yonetim-sistemi` SKILL.md Adım 1, yeni akışa bağlanır. `gorusme-rehberi.md` §1 tabloları soru bankasına yönlendirir; nasıl sorulacağını anlatan bölümler kalır.
- `_ortak/senkron.py`, `_ortak/dogrula.py` (13 skill), kurulum ve paketleme testleri, `README.md`, `DEGISIKLIKLER.md` güncellenir.

## Kapsam dışı

- Mevcut Word ve Excel dosyalarının içinde otomatik düzeltme. Bu pakette karar ve iş listesi çıkar; düzeltme ve eksik tamamlama, bu listeyi kullanan **sonraki paket (4.6)** olur.
- Sonraki sıra: Standart ekle (4.7), ardından maskeleme, firma ön araştırması ve toplantı notu.

## Çalışma düzeni

- İş, `surum-4.4.0` ucundan açılan yeni dal ve ayrı worktree'de yürür (ayrı worktree). 4.3 ve 4.4 dallarına dokunulmaz.
- **Ara onay yok.** Tasarım kararlarını lider verir ve sabah raporunda gerekçesiyle yazar. Kararsız kalınan ticari tercih uydurulmaz, rapora soru olarak konur.
- **Önce yazılı görev planı:** kodlamadan önce `superpowers:writing-plans` ile görevler, dosyalar ve testler depoda yazılı hâle gelir. Her görev önce testle başlar.
- **Ekip (Herdr):**

| İş | Kim |
|---|---|
| Tasarım, şema, birleştirme, commit | Lider (Claude Opus) |
| Motor ve kapılar | Claude Sonnet |
| Standart bazında soru taslakları, uzun okuma | agy, Gemini yüksek |
| Mekanik dönüşüm ve sayım | agy, Gemini Flash |
| Soru ve kod denetimi | Yazandan farklı model |

- **Bağlam koruması:** Kod aşaması yeni oturumda başlar. Her görev sonunda durum `docs/superpowers/` altındaki plana işlenir ve commit edilir; bağlam şişince yeni oturum bu dosyadan devam eder. Ajan raporu kanıt sayılmaz; lider dosyayı ve testi kendisi kontrol eder.
- Claude 5 saatlik kullanımı %70'i geçerse yeni Claude görevi açılmaz; iş agy ile sürer veya sıfırlanma beklenir. İzin atlama bayrağı kullanılmaz.
- Ajanlara yalnız depo dosyaları ve kurgusal veri gider; müşteri dosyası gitmez.
- **Sabah teslimi:** çalışan dal, örnek başlangıç ve birim formları, süreç kartları, GAP tablosu ve raporu, test sonucu, verilen kararlar ve açık sorular.
- GitHub'a gönderme, etiket ve kurulum ayrıca onayınızla yapılır. 4.4.0 yayını beklemede kalır.

## Doğrulama

- Önce testler: `tests/test_on_bilgi.py`, `tests/test_gap_analizi.py`, `tests/test_envanter.py`.
  - Her profil alanı, doküman kodu ve madde numarası gerçekten vardır; her standardın temel soruları tamdır; soru sayısı sınırı aşılmaz.
  - Dolu birim formundan çıkan süreç kartı `surec_dogrula` denetiminden hatasız geçer; her tamlık kontrolü için geçen ve kalan örnek vardır. Şemasız ve birim tablosuz proje ilerlemez.
  - Form doldurulup okunur, cevaplar aynen döner. Görüşme cevabı ezilmez. Kişi adı reddedilir.
  - Temel bilgi eksikken K1/K2 geçmez. Diğer eksikte yalnız bağlı doküman bekler. Eski proje etkilenmez.
  - Belgesiz "Var" ve gerekçesiz "Uygulanmaz" reddedilir. Tarama orijinal dosyaları değiştirmez (özet değeri karşılaştırılır).
- `py -3.13 _ortak/senkron.py`, `py -3.13 _ortak/dogrula.py` (13 skill, 0 hata) ve tam `pytest`, Windows ve WSL üzerinde.
- Uçtan uca iki kurgusal proje: dokümanı olmayan tek standartlı firma; eski dokümanları olan üç standartlı firma. Başlangıç formundan süreç kartlarına ve K2'ye kadar yürütülür; Excel ve Word çıktıları PDF'e çevrilip sayfa sayfa incelenir.
