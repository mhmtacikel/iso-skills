# Süreç Temelli Yapı

## İçindekiler

- 1. İlke ve ölçüt
- 2. Süreçleri çıkarmak
- 3. Süreç dosyası ve süreç kartı
- 4. KPI kuralları
- 5. Ayrı doküman mı, bölüm mü
- 6. Madde ve kontrol karşılığı
- 7. Üretim komutları
- 8. Renk, dil ve görsel
- 9. İsteğe bağlı profil alanları

---

## 1. İlke ve ölçüt

Set, firmanın süreçleri üzerine kurulur. Süreç bir kez `00_HAFIZA/surecler/SR-NN.json` dosyasında tanımlanır; süreç kartı, KPI takibi, madde karşılama listesi ve el kitabının madde slaytları bu dosyadan üretilir. Aynı bilgi ikinci kez elle yazılmaz.

Doküman sayısı hedef değildir. Set şu üç koşulda yeterlidir:

1. Firmanın gerçekten yürüttüğü her sürecin sahibi, kartı ve göstergesi var.
2. Standardın her maddesinin ve uygulanabilir her kontrolünün karşılığı belli (`YS-LS-03`'te "Karşılıksız" satır yok).
3. Her doküman onu kullanan bir role hizmet ediyor.

Çalışan sayısı ayrıntı düzeyini ve rol birleşmesini etkiler; süreç sayısını belirlemez. On kişilik bir firmanın on beş süreci olabilir.

## 2. Süreçleri çıkarmak

1. `assets/surec_kutuphanesi.json` dosyasını oku. Aday süreç, risk, kanıt ve KPI önerileri içerir. `ne_zaman` alanı firmaya uymayan adayı ele.
2. Firmanın işini müşteri talebinden teslim sonrasına kadar izle. Kütüphanede olmayan süreci ekle; süreç adını firmanın kullandığı adla yaz.
3. Dış kaynaklı süreç listede kalır; `dis_kaynak` alanına kimin yaptığı ve nasıl kontrol edildiği yazılır.
4. Birden çok standartta aynı iş tek süreçtir. Standart başına ayrı süreç açılmaz; `standart[]` listesine satır eklenir.

Kütüphanedeki metin öneridir. Olduğu gibi kopyalanan kart jenerik kalır ve bağımsız denetimde özgüllük bulgusu alır.

## 3. Süreç dosyası ve süreç kartı

Örnek ve alan listesi: `scripts/surec.ornek.json`. Profildeki `surecler[]` yalnız dizindir: `no`, `ad`, `tur` (Yönetim süreci, Ana süreç, Destek süreci), `sahip_rol`, `kart`.

Kart (`YS-SK-NN`) sekiz bölümdür: kimlik, akış, standart karşılığı, risk ve kontrol, ölçüm, kanıt, ilgili dokümanlar, onay. Süreç sahibi unvandır, kişi adı yazılmaz.

`kanitlar[]` satırına isteğe bağlı `maddeler` listesi eklenir: `"maddeler": ["iso-9001:8.6"]`. El kitabı kaydın adını ve yerini yalnız bu maddelerin slaytında gösterir. Liste yoksa slayt okuru süreç kartına yönlendirir.

## 4. KPI kuralları

- Süreç başına 2–4 KPI. En az biri `İş sonucu`, en az biri `Kontrol` türündedir.
- Her KPI'da formül, birim, hedef, uyarı sınırı, sıklık, veri kaynağı, sorumlu ve madde bağı bulunur.
- Hedefi skill önerir, süreç sahibi onaylar. Onaya kadar `hedef_onay: false` kalır ve belgelerde "öneri" yazar.
- Ölçülmemiş başlangıç değeri `null` kalır. Tahmini değer yazılmaz.
- Aynı gösterge birden çok standardın işini ölçüyorsa `madde[]` listesine her standardın maddesi yazılır. Örnek: üç risk formunu birlikte izleyen gösterge `iso-27001:8.3`, `iso-27701:8.3` ve `iso-42001:8.3` maddelerine bağlanır.
- Sayısı az olan işte yüzde kullanılmaz. İki yapay zekâ sistemi olan firmada tek hata sonucu %50'ye düşürür; hatalı sistem sayısı izlenir.
- Bütün hedefler tek dosyadadır: `YS-FR-06 Hedef ve KPI Takibi`. Standart başına ayrı hedef dosyası açılmaz.
- Boş ay sıfır sayılmaz; durumu "Ölçüm yok" görünür.

## 5. Ayrı doküman mı, bölüm mü

| Durum | Karar |
|---|---|
| Sahibi, akışı veya kullanan birimi farklı | Ayrı doküman |
| Üçü de aynı | Var olan dokümanda bölüm |
| Standart veya mevzuat ayrı kayıt istiyor | Ayrı kayıt |

`references/dokuman-listesi.md` (27701'de sürüm dosyası) tablolarındaki `✓` ve `B→` işaretleri başlangıç önerisidir. Bu kurala göre değişen satırın gerekçesi planda yazılır. Bayrağı `Z` veya geçerli `M` olan içerik hiçbir durumda çıkarılmaz.

## 6. Madde ve kontrol karşılığı

`YS-LS-03` bütün standartlarda tek dosyadır. Sette Ek A kontrolü olan standart (27001, 27701, 42001) varsa adı `Uygulanabilirlik Beyanı ve Madde Karşılama Listesi`, yoksa `Madde Karşılama Listesi` olur; ayrı bir bildirge dosyası hazırlanmaz. Dosya `04_Formlar_ve_Listeler` klasörüne basılır. Sayfaları: Bilgi, Ana Maddeler (ortak madde tek satır), 10002 kapsamdaysa onun maddeleri, her Ek A için bir sayfa ve Özet. Liste; süreçlerin `standart[]` alanından, `dokumanlar[]` planından ve profildeki `madde_kaydi[]` listesinden kurulur.

```json
"dokumanlar": [{"kod": "YS-PR-10", "ad": "Tedarikçi Yönetimi", "maddeler": ["iso-27001:A.5.19"]}],
"madde_kaydi": [
  {"madde": "iso-27001:9.2", "sorumlu": "Yönetim Temsilcisi", "kanit": "İç tetkik raporu", "kanit_tarihi": "2026-11-02"},
  {"madde": "iso-27001:A.7.9", "haric_gerekce": "Kuruluş dışına cihaz çıkarılmıyor."},
  {"madde": "iso-27001:7.4", "yer": [{"kod": "YS-EK-01", "bolum": "İletişim"}]}
]
```

Kontrol kararları da `madde_kaydi[]` içindedir: `gerekce` (dahil etme gerekçesi), `risk_no`, `faaliyet_no` (27701 işleme faaliyeti) ve `haric_gerekce`. Gerekçesi ve risk numarası yazılmayan kontrol `[DOLDURULACAK: …]` ile basılır.

**Risk envanteri bitince, beyandan önce (atlanmaz):** uygulanacak her Ek A kontrolü için `madde_kaydi[]` kaydına `gerekce` (kontrol neden seçildi) ve `risk_no` (hangi risk satırı), 27701'de ayrıca `faaliyet_no` yazılır. Sonra `YS-LS-03` basılır. Dosyadaki `[DOLDURULACAK: …]` sayısı bu adımın eksiğini gösterir; eksik kontrol profile yazılıp dosya yeniden basılır.

```json
"madde_kaydi": [{"madde": "iso-27701:A.1.5.2", "gerekce": "Barındırma sağlayıcısı yurt dışındadır.",
                 "risk_no": "R-KV-002", "faaliyet_no": "İF-01, İF-03"}]
```

27701'de kuruluşun rolü `standartlar[].rol` alanına (`sorumlu`, `isleyen`, `her-ikisi`) yazılır; rol gereği uygulanmayan kontroller silinmez, `H` ve gerekçesiyle görünür.

| Durum | Koşul |
|---|---|
| Uygulanıyor | Karşılığı ve geçmiş tarihli gerçek kanıtı var, eksik yazılmamış |
| Kısmen | Kanıt var; tarihi veya bir bölümü eksik |
| Planlandı | Süreç veya doküman belli, kanıt yok |
| Karşılıksız | Süreç de doküman da yok; K2 ve K4 geçmez |
| Uygulanamaz | Gerekçeyle hariç tutuldu |

- Yalnız ek kontrolleri ve ISO 9001'in 7.1.x ile 8.x şartları hariç tutulabilir. Diğer 4–10 maddeleri hariç tutulamaz.
- `kanit` alanına yalnız var olan kayıt yazılır. Boş form kanıt değildir.
- `beklenen_kanit` alanına firmanın gerçekten tuttuğu kaydın adı yazılır. Beyan ve el kitabı genel örnek yerine bu metni gösterir. Örnek: ofiste kamera yoksa A.7.4 için "Kartlı giriş kaydı, aylık ofis kontrol kaydı". Alan durumu değiştirmez; kayıt oluşunca `kanit` alanı doldurulur.
- Risk işlemede Ek A'da karşılığı olmayan bir önlem seçildiyse profildeki `ek_onlemler[]` listesine yazılır. Önlem; beyana ve el kitabına `Diğer-1`, `Diğer-2` numarasıyla girer. Zorunlu alanlar: `std`, `ad`, `gerekce`, `dokuman[]`, `sorumlu`. İsteğe bağlı alanlar: `risk`, `kanit`, `kanit_tarihi`, `eksik`, `beklenen_kanit`.
- `yer` alanında verilen bölüm K4'te belgede gerçekten aranır.

### Yayın tarihi

Tarama, `[ÖRNEK]` etiketi olmayan ve yayın tarihinden eski tarihli kayıtları durdurur. Profilde tarih yoksa bugünü esas alır. Set birkaç gün sonra yeniden taranacaksa profile ilk yayının tarihi yazılır: `"yayin_tarihi": "2026-12-24"`. Bu alan geçmişte yapılmamış bir işi yapılmış gibi göstermek için kullanılmaz.

## 7. Üretim komutları

Sıra önemlidir: `YS-LS-03` ve el kitabı, üretilmiş belgelere köprü kurduğu için en son çalışır. Köprü yalnız proje klasörünün altındaki dosyalara kurulur; bu yüzden set klasörü proje klasörünün içindedir.

```bash
python scripts/surec.py proje <proje_klasoru>/00_HAFIZA/proje_profili.json
python scripts/render.py --surec <proje_klasoru>/00_HAFIZA/surecler/SR-01.json --cikti <set_klasoru>/06_Surec_Kartlari --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
python scripts/kpi_takip.py <proje_klasoru>/00_HAFIZA/proje_profili.json --cikti <set_klasoru>/04_Formlar_ve_Listeler
# risk envanteri bitmiş ve madde_kaydi gerekçe / risk_no / faaliyet_no doldurulmuş olmalı (§6)
python scripts/madde_matrisi.py <proje_klasoru>/00_HAFIZA/proje_profili.json --cikti <set_klasoru>/04_Formlar_ve_Listeler
python scripts/ys_pptx.py <proje_klasoru>/00_HAFIZA/proje_profili.json --cikti <set_klasoru>/00_Kapsam_ve_El_Kitabi --kaynak <proje_klasoru>/03_YS_DOKUMANLARI/_kaynak
```

`kpi_takip.py` ölçümleri çıktı klasöründeki dosyadan korur. Set yeni bir revizyon klasörüne üretiliyorsa önce eski `YS-FR-06` dosyasını o klasöre kopyala; yoksa ölçümler eski klasörde kalır.

`--surec` birden çok dosya alır. `--kaynak` verilmezse el kitabı metni önce `<proje_klasoru>/03_YS_DOKUMANLARI/_kaynak`, yoksa `<proje_klasoru>/_kaynak` altında aranır. `YS-LS-03` kodlu dokümandır ve `YS-FR-05`'e girer. Süreç kartlarının el kitabına ve `YS-LS-03`'e köprü kurabilmesi için bu iki dosya kartlardan önce bir kez, en sonda bir kez daha basılır.

### El Kitabı (`YS-EK-01`)

Tek PowerPoint dosyasıdır; petekli düzendedir ve petek standart maddesidir. Ayrı bir Word el kitabı, kontrol dosyası veya denetim sunumu hazırlanmaz.

- **Sıra:** kapak; ana harita (ortada yönetim sistemi, çevresinde 4–10, yanlarda yalnız kapsamdaki Ek A'lar, 10002 ve dizinler); her bölümün açılışı ve madde slaytları; 10002 maddeleri; Ek A bölümleri (tema petekleri, kontrol tabloları, hariç kontroller gerekçesiyle); madde dizini, doküman dizini, doküman bilgisi.
- **Metin** `03_YS_DOKUMANLARI/_kaynak/00_Kapsam_ve_El_Kitabi/YS-EK-01.json` ve `.md` dosyalarına yazılır; `render.py` bu çifti doğrular ama Word basmaz. Her `##` ve `###` başlığı ayrı slayt olur ve başlığına göre maddesinin altına girer: bağlam 4.1, ilgili taraflar 4.2, kapsam 4.3, süreçler 4.4, roller 5.3, iletişim 7.4. Eşleşmeyen başlık bölümünün veya dizinlerin sonuna konur.
- **Madde slaytları** süreçlerden ve profilden gelir, elle yazılmaz. "Ne yapıyoruz?" kutusu süreçlerin `nasil` alanıdır. Doküman koduna tıklayınca belge açılır.
- **Süreçler** 4.4 altında süreç kartına bağlı tabloda görünür.
- **Organizasyon şeması** 5.3 altındadır ve isteğe bağlı profil alanından çizilir; alan yoksa rol tablosu basılır:

```json
"organizasyon": [{"birim": "Genel Müdür"},
                 {"birim": "Kalite Sorumlusu", "bagli": "Genel Müdür", "bag": "duz", "surecler": ["SR-01"]}]
```

`bag`: `duz`, `kesik` (fonksiyonel bağ) veya `teyit` (firma onaylayacak; kesik çizgi ve `[teyit]`). `bagli` listede olmalı, döngü olmamalı, bir süreç en çok bir birimde görünmeli, birim adına kişi adı yazılmaz.

10002 kendi madde yapısıyla ayrı bölümdür. Entegre sette aynı madde tek slayttır ve her standardın kendi numarasını taşır. 4.0 ile üretilmiş sette eski Kontroller Eki veya bildirge dosyası kalmışsa silinir veya arşive alınır; aynı kod ve dilde ikinci dosya da öyle. Tarama bunları bloker sayar (kural 28). Adı `_` ile başlayan klasör (ör. `_arsiv`) bu kuralın dışındadır.

## 8. Renk, dil ve görsel

- **Renk:** `python scripts/ys_kimlik.py <logo.png> --onizleme palet.png` ile paleti çıkar, görüntüyü kullanıcıya göster. Onay gelince aynı komutu `--profil <profil> --onayla YYYY-AA-GG` ile çalıştır. Onaysız palet kullanılmaz; varsayılan renkler kalır. `birebir` şablonda palet uygulanmaz.
- **Dil:** `"dil": "en"` bütün seti İngilizce üretir (en-GB). Kodlar değişmez, dosya adına `EN` eklenir. Firma verisi (süreç, rol, kapsam) de İngilizce yazılır; kapsam `kapsam.metin_en` alanına konur. Türkçe kalan özel ad ve mevzuat adları `dil_istisnalari` listesine yazılır; bunların dışındaki Türkçe kelime blokerdir.
- **Görsel:** Petekler madde yapısından ve paletten çizilir. Kapak ve bölüm açılışlarına isteğe bağlı görsel konur: `ys_pptx.py ... --tarif gorsel_tarifi.md` her bölüm için bir istem yazar. Tarifte firma, müşteri ve kişi adı kalmadığını kontrol et; dış araca göndermeden önce kullanıcıya sor. Görsel `kurumsal_kimlik.sunum_gorselleri = {"kapak|4|…|10|27001|27701|42001|10002": {"yol": "…", "onay_tarihi": "YYYY-AA-GG"}}` ile verilir (`sunum_gorseli` kapak için geçerliliğini korur); onay tarihi veya dosyası olmayan görsel girmez, yerinde petek deseni çizilir.

## 9. İsteğe bağlı profil alanları

4.1 ile gelen alanların tamamı buradadır. Hiçbiri zorunlu değildir; yoksa sağdaki davranış geçerlidir. `scripts/hafiza.py dogrula` hepsini denetler.

| Alan | Ne yazılır | Alan yoksa |
|---|---|---|
| `madde_kaydi[].gerekce` | Ek A kontrolünün dahil edilme gerekçesi | `risk_no` varsa o riske dayanan cümle, o da yoksa `[DOLDURULACAK: …]` |
| `madde_kaydi[].risk_no` | Kontrolün karşıladığı risk numarası (`R-BG-001`) | Risk sütunu doldurulmaz |
| `madde_kaydi[].faaliyet_no` | Kontrolün ilgili olduğu işleme faaliyetleri (`İF-01, İF-03`); 27701 | Faaliyet sütunu doldurulmaz |
| `standartlar[].rol` | 27701'de `sorumlu`, `isleyen` veya `her-ikisi` | Rol gereği uygulanmayan kontrol belirlenmez. `kayitlar_27701.py --rol` yalnız beyan dosyasını etkiler, el kitabı ve K2 bu alanı okur; ikisi aynı olmalı |
| `organizasyon[]` | 5.3 organizasyon şeması (§7) | Rol tablosu |
| `kurumsal_kimlik.sunum_gorselleri` | Kapak ve bölüm görselleri (§8) | Petek deseni |
| `secenekler` | `{"siniflandirma": [...], "barindirma": [...]}`: kayıtlardaki sınıflandırma, gizlilik ve barındırma açılır listeleri. Seçenekte virgül ve çift tırnak olmaz | Hazır seçenekler |
| `risk_kabul_ust_yonetim_rolleri` | Rol adları listesi. Risk Sahibi bu rollerden biriyse Kabul Makamı, risk düşük olsa da üst yönetimi içerir. 45001'in kendi formunda uygulanmaz | Kabul makamı yalnız seviyeye göre |
