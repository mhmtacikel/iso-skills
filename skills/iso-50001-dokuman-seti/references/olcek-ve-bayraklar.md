# Ölçek Kademeleri, Bayraklar, Özgüllük ve Kayıt Kuralları

## İçindekiler

- 1. Üç Ölçek Kademesi ve Hesaplama Kuralı
- 2. Doküman Bayrakları: `Z`, `M`, `İ`
- 3. Mikro Ölçekte Sadeleştirme ve Görevler Ayrılığı
- 4. Derinlik = Firmaya Özgüllük Kuralı
- 5. Kayıt Kuralları ve Etiketler

---

## 1. Üç Ölçek Kademesi ve Hesaplama Kuralı

Eski ikili `tam / --sade` yaklaşımı kalkmıştır. Her proje üç kademeden birine yerleştirilir; kademe yalnız ayrıntı düzeyini ve rol birleşmesini etkiler, süreç sayısını ve madde karşılığını belirlemez (`references/surec-temelli-yapi.md`). Hesaplama tek kaynağı `scripts/hafiza.py` içindeki `olcek_hesapla()` işlevidir (`python scripts/hafiza.py olcek <profil>`).

| Kademe (`olcek`) | Otomatik Kural (`proje_profili.json`) | Doküman Mimarisi Etkisi |
|---|---|---|
| `mikro` | `calisan_sayisi < 20` **ve** `regule == false` **ve** `tehlike_sinifi != "Çok Tehlikeli"` | Yalnız `Z` ve geçerli `M` içerik/kayıtları; `İ` dokümanları birleştirilir veya üretilmez; listede Mikro hücresi `B→` olan `Z`/`M` belgeler ev sahibi dokümana birleştirilebilir (§3 madde 4). Kayıt üreteçlerinde (`kayitlar_<std>.py`) sade kip otomatik açılır. |
| `kobi` | `20 <= calisan_sayisi <= 99` **ve** `regule == false` **ve** `tehlike_sinifi != "Çok Tehlikeli"` | Tüm `Z` ve geçerli `M` dokümanları; firmanın fiili süreçlerine karşılık gelen `İ` dokümanları seçilerek eklenir. |
| `kurumsal` | `calisan_sayisi >= 100` **VEYA** `regule == true` (BDDK, EPDK, BTK lisanslı, kritik altyapı vb.) **VEYA** `tehlike_sinifi == "Çok Tehlikeli"` **VEYA** (14001) `cevre_izin_sinifi == "Ek-1"`, `ced_karari == "ÇED Olumlu"` ya da `atik_isleme_lisansi == true` | Tam set: `Z`, geçerli `M` ve operasyonla ilgili tüm `İ` dokümanları ayrı kontrollü doküman olarak planlanır. |

**Enerji alt sınırı (ISO 50001):** Enerji mevzuatına göre yükümlü kuruluşta `olcek` elle en az `kobi` yazılır; `olcek_hesapla()` bu koşulu bilmez.

**Çevre alt sınırı (ISO 14001):** `firma.cevre_izin_sinifi` (`"Ek-1"` / `"Ek-2"` / `"Yok"` / `""`), `firma.ced_karari` (`"ÇED Olumlu"` / `"ÇED Gerekli Değildir"` / `"Yok"` / `""`) ve `firma.atik_isleme_lisansi` (`bool`) isteğe bağlı alanlardır. Ek-1 tesisi, ÇED Olumlu kararı veya atık işleme lisansı çalışan sayısından bağımsız `kurumsal`; Ek-2 tesisi veya ÇED Gerekli Değildir kararı en az `kobi` kademesi verir. Alanlar boşsa diğer standartların hesabı değişmez.

**Danışman geçersiz kılması (override):**
- `proje_profili.json` içinde `"olcek": null` bırakılırsa kademe yukarıdaki kuralla otomatik hesaplanır.
- Danışman firmanın fiili karmaşıklığına göre `"olcek"` alanına açıkça `"mikro"`, `"kobi"` veya `"kurumsal"` yazarak otomatik hesabı geçersiz kılabilir (ör. 15 kişilik ama 4 lokasyonlu çok karmaşık bir yapı için `"kobi"` seçimi).

Öteki isteğe bağlı profil alanları (seçenek listeleri, risk kabul rolleri, organizasyon şeması ve diğerleri): `surec-temelli-yapi.md` §9.

## 2. Doküman Bayrakları: `Z`, `M`, `İ`

Her standardın `references/dokuman-listesi.md` tablosundaki dokümanlar üç bayraktan biriyle işaretlenir:

- **`Z` — Standart Zorunlu:** İlgili ISO standardının açıkça muhafaza edilmesini (*maintain*) veya saklanmasını (*retain*) zorunlu kıldığı doküman ve kayıtlar (ör. Kapsam, Politika, Hedefler, Risk Değerlendirme/İşleme, Uygulanabilirlik Beyanı, İç Tetkik ve YGG kayıtları). Ölçekten bağımsız olarak kapsam dahilinde mutlaka üretilir (içerik ve kayıt asla çıkarılmaz; Mikro'da doküman listesinde açıkça `B→` yazılırsa ayrı dosya yerine ev sahibi dokümanın bölümü olabilir, bkz. §3 madde 4).
- **`M` — Mevzuat Zorunlu:** Yürürlükteki Türkiye mevzuatının (6331 sayılı İSG Kanunu ve alt yönetmelikleri, 6698 sayılı KVKK ve 7499 sayılı Kanun değişikliği, 5651 sayılı Kanun, 5627 sayılı Enerji Verimliliği Kanunu, BDDK, BTK, Siber Güvenlik Başkanlığı düzenlemeleri vb.) gerektirdiği doküman ve kayıtlar. Firma ilgili mevzuat kapsamındaysa ölçekten bağımsız üretilir.
- **`İ` — İyi Uygulama (İhtiyari):** Standardın veya mevzuatın ayrı belge olarak şart koşmadığı, ancak uygulama olgunluğu ve denetim kolaylığı sağlayan destekleyici prosedür, talimat veya planlar.

## 3. Mikro Ölçekte Sadeleştirme ve Görevler Ayrılığı

Mikro kuruluşta kurumsal boyutlu bir klasör şişirmek "yaşamayan sistem" bulgusu üretir. Şu kurallar uygulanır:

1. **`İ` dokümanlarının birleştirilmesi:** `İ` bayraklı konular ayrı dosyalar halinde üretilmez; ilgili `Z` prosedürünün veya El Kitabının alt bölümü olarak birleştirilir ya da firmanın yapmadığı bir faaliyetse kapsam dışı bırakılır (ör. dış kaynak yazılım geliştirme yoksa ayrı Güvenli Yazılım Geliştirme Prosedürü üretilmez).
2. **Sadeleşme kalite düşüşü değildir:** Üretilen her `Z` ve `M` dokümanı kurumsal bir firmadaki kadar özgül, ölçülebilir ve eksiksiz yazılır.
3. **Görevler ayrılığı çakışması:** 10–15 kişilik bir firmada aynı kişi birden fazla rol taşıyabilir (ör. Teknoloji Direktörü aynı zamanda sistem yöneticisidir). Bu durumda **hayali kurul veya birim uydurulmaz** (ör. "Değişiklik Kurulu", "7/24 SOC" yazılmaz). Çakışan roller El Kitabında veya ilgili prosedürde açık bir **Telafi Edici Kontrol Tablosu** ile tanımlanır (ör. kendi birimini denetleyememe kuralı için çapraz birim iç tetkikçisi veya dış kaynak iç tetkikçi kullanımı).
4. **`Z`/`M` belgelerin `B→` ile birleştirilmesi:** Doküman listesinde Mikro hücresi açıkça `B→<KOD>` olan `Z` veya `M` belge, ayrı dosya yerine ev sahibi dokümanın ayrı alt bölümü (Excel kayıtlarda ayrı sekme) olarak yazılabilir. Gereklilik çıkarılmaz: içerik ve kayıt eksiksiz korunur, belgenin yeri `YS-LS-03` içinde izlenir. İstisna: skill'in `SKILL.md` veya referansı ayrı kayıt şart koşuyorsa listede Mikro hücresi `✓` olur ve belge Mikro'da da ayrı kalır (ör. `20000-1`'de Değişiklik 8.5.1 ve Sürüm 8.5.3 kayıtları).

## 4. Derinlik = Firmaya Özgüllük Kuralı

Derinlik sayfa sayısı, uzun paragraf veya teorik anlatı değildir. **Derinlik = firmaya özgüllüktür.**

**Jenerik testi:** Bir dokümandan kuruluş unvanı çıkarıldığında metin aynı sektördeki başka bir firmaya da aynen uyuyorsa metin **jeneriktir** ve kalite kapısından geçemez.

### Özgüllük Kuralı

Her anlatı bölümünde (`##` başlığı altında), `proje_profili.json` içindeki profil sözlüğü öğelerinden (`roller[].unvan`, `sistemler[].ad`, `firma.lokasyonlar[]`, `firma.kisa_ad`) **en az biri** operasyonel bağlamda kullanılmalıdır; buna ek olarak ilgili mevzuat/sektör şartı (`firma.nace`, `firma.tehlike_sinifi`, `firma.regule_aciklama`), onaylı kapsam/toplantı kararı ve firmanın uygulayabileceği sayısal eşik/periyotlar metne işlenir.

### Otomatik Doğrulama ve Yasaklar

- `tutarlilik_tarama.py --profil <profil>`, `hafiza.sozluk_uret(profil)` ile çıkarılan 4 profil sözlüğü alanını (`roller[].unvan`, `sistemler[].ad`, `firma.lokasyonlar[]`, `firma.kisa_ad`) her `.docx` dosyasının her `Heading 1` bölümünde arar. Yalnızca mevzuat veya sayısal eşik içeren ama bu 4 sözlük alanından hiçbiri geçmeyen bölümler **`17 Jenerik bolum`** uyarısı üretir. Bu kontrol deterministik bloker değildir; ancak bağımsız denetimde "Firmaya özgüllük" rubrik maddesini doğrudan etkiler.
- **Ölçülemez ifadeler yasaktır:** `"düzenli olarak"`, `"gerektiğinde"`, `"en kısa sürede"`, `"periyodik olarak"`, `"yeterli düzeyde"`, `"zamanında"`, `"uygun aralıklarla"`, `"makul sürede"` ifadeleri `belge_dogrula.py` (K-3) ve `tutarlilik_tarama.py` (K-4, `4 Olculemez ifade`) tarafından **Bloker** olarak reddedilir. Her zaman sayısal eşik, periyot veya somut tetikleyici yazılır.
- **Standart metni tekrarı yasaktır:** Prosedür ve politikalarda ISO maddesi kopyalanmaz; firmanın kendi iş akışı yazılır.

## 5. Kayıt Kuralları ve Etiketler

Annex SL ayrımı kesin uygulanır: **muhafaza edilen dokümanlar (*maintain*)** ile **saklanan işlem kayıtları (*retain*)** birbirine karıştırılmaz.

| Belge Grubu | Üretim Kuralı | Yasak / Bloker |
|---|---|---|
| Yaşayan dokümanlar (`PL`, `EK`, `PR`, `PN`, `TL`) | Onaylı `proje_profili.json` verileriyle tam ve firmaya özgül yazılır. | Teyitsiz OSINT verisi, ölçülemez ifade, hayali rol/sistem. |
| İşlem kayıt formları (DÖF, İç Tetkik Raporu, YGG Tutanağı, Olay Kaydı, Eğitim Katılım, Tatbikat Raporu, Değişiklik Kaydı) | **Boş ama firmaya göre kurgulanmış** (doğru unvanlar, gerçek sistemler, geçerli ölçütler) şablon olarak teslim edilir. | Gerçekleşmemiş faaliyetin kaydını dolu, imzalı veya geçmiş tarihli üretmek **kesin yasaktır** (`tutarlilik_tarama.py` Bloker `12 Etiketsiz gecmis kayit` + bağımsız denetimde **Sert Ret**). |
| Örnek satırlar (form veya kütük kullanımını göstermek için) | Yalnız açıkça **`[ÖRNEK]`** (veya `[ÖRNEK — DOĞRULANACAK]`) etiketiyle en fazla 1–2 gösterim satırı eklenebilir. | Etiketsiz örnek satır sahte kayıt sayılır. |
| Doldurulmuş örnek dosyalar (tetkik, DÖF, KPI, YGG) | Yalnız `iso-surdurme` skill'iyle ve set klasörünün dışındaki `<proje_klasoru>/05_ORNEKLER/` altında üretilir. Her sayfada "ÖRNEKTİR, KAYIT DEĞİLDİR" bandı bulunur. | Set klasörüne taşınan veya denetçiye kayıt olarak verilen örnek sahte kayıt sayılır. |
| Envanter ve analiz tabloları (Bağlam, İlgili Taraflar, Varlık, Risk, Yasal Şartlar, YZ Sistem Envanteri vb.) | Müşteriden teyit edilmiş profil verisiyle doldurulur. Teyit bekleyen satırlar **`[TEYİT GEREKLİ]`** (OSINT kaynaklıysa **`[TEYİT GEREKLİ: OSINT]`**) ile işaretlenir. | Kapatılmamış `[TEYİT GEREKLİ` etiketi teslimde **Bloker `14 Teyitsiz OSINT`** üretir; teslim öncesi müşteriyle teyit edilip etiketi kaldırılır ya da doğrulanamayan satır silinir. |
| Müşteriden beklenen boşluklar | Markdown gövdede (`.md`) tek başına ayrı bir paragrafta (önünde ve arkasında boş satırla) **`[DOLDURULACAK] <ne istendiği>`** yazılır (`render.py` kırmızı uyarı kutusu basar); tablo hücrelerinde ve Excel'de satır içi **`[DOLDURULACAK: <ne istendiği>]`** kabul edilir. Çıplak `[DOLDURULACAK]` bırakılmaz. | Bloker değildir (`tutarlilik_tarama.py` çıkış kodu 0); `8 Etiket sayımı` tablosunda listelenir ve `OKUBENI.md`'ye aktarılır. |

- **Kişisel veri yasağı:** Örnek satırlar dahil hiçbir dokümana gerçek TCKN, IBAN veya kişisel GSM numarası yazılmaz (`tutarlilik_tarama.py` Bloker `15 Kisisel veri kalibi`).
- **Teslim şeffaflığı:** Üretilen boş kayıt formlarını firmanın belgelendirme denetimi öncesi nasıl ve ne zaman gerçek verilerle dolduracağı `OKUBENI.md` içinde takvim ve sorumlu rolleriyle listelenir.
