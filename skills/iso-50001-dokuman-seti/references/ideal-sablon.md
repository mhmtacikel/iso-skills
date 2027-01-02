# İdeal Şablon ve Doküman Biçim Kuralları

## İçindekiler

- 1. Amaç ve Tek Kaynak
- 2. Sayfa ve Görsel Kabuk
- 3. Doküman Türü Profilleri
- 4. Kodlama ve Sürümleme Kuralı
- 5. Kimlik ve Madde 7.5 Metaveri Alanları
- 6. Rol Yazımı ve Dil Kuralları
- 7. Firma Şablonu Modları: `karma` ve `birebir`

---

## 1. Amaç ve Tek Kaynak

Tüm yönetim sistemi standartlarında tek görsel kabuk ve doküman türüne göre sabit yapısal iskelet uygulanır. İdeal şablon **biçimi ve bölüm iskeletini** sabitler; **içeriği** tek tipleştirmez.

- Teknik tek kaynak: `scripts/iskeletler.json` (tür → profil ve zorunlu bölümler) ile `scripts/ys_docx.py` (Word üretim motoru v3).
- Aşağıdaki profil tablosu çalışma özetidir; çelişki olursa her zaman `scripts/iskeletler.json` esas alınır.

## 2. Sayfa ve Görsel Kabuk

Firma şablonu verilmedikçe `ys_docx.py` şu sabit kabuğu uygular:

- **Sayfa boyutu ve kenar boşlukları:** A4 (`21,0 × 29,7 cm`); sol `2,2 cm`, sağ `2,0 cm`, üst `2,5 cm`, alt `2,0 cm`. Kullanılabilir metin ve tablo genişliği tek sabittir: **`16,8 cm`**. Tüm tablolar bu genişliğe sığdırılır.
- **Tek antet:** İki antet türü (`modern`/`klasik`) yoktur. Tüm belgelerde tek antet kullanılır (2×3 tablo, toplam `16,8 cm`):
  - Sol (`3,4 cm`): Kuruluş logosu (yoksa kuruluş unvanı).
  - Orta (`8,6 cm`): Doküman adı.
  - Sağ (`4,8 cm`): Üst satır `Dok. No: <KOD>` (yol göstericide `Doküman Türü | Yol Gösterici`), alt satır `Rev. <REV> / <TARİH>`.
- **Logo:** Yalnız PNG/JPEG kullanılır (SVG desteklenmez; motor `ValueError` verir). En-boy oranı korunarak kutuya sığdırılır (büyütülmez): antet en çok `2,8 × 1,3 cm`, kapak en çok `6,0 × 2,2 cm`. Erişilebilirlik için alternatif metin (`Kuruluş logosu`) yazılır.
- **Altbilgi:** Solda `Gizlilik: <gizlilik> | Basılı kopya kontrolsüzdür`, sağda `Sayfa X / Y`. Onay bilgisi altbilgide yer almaz (§3).
- **Kapak ve ilk sayfa:** `kapakli` profilde ilk sayfada antet/altbilgi gizlenir (`different_first_page_header_footer = True`). Diğer profillerde ilk sayfada antet görünür.
- **Tipografi ve erişilebilirlik:**
  - Varsayılan yazı tipi `Calibri` (`10,5 pt`); Linux/LibreOffice ile PDF üretiminde metrik eşdeğer `Carlito` ikamesi uygulanır.
  - Belge dili `tr-TR`, İngilizce sette `en-GB` (`w:lang` ve `core_properties.language`), belge özellikleri (`title`, `keywords`, `subject`, `author`) motor tarafından doldurulur.
  - Bölüm başlıkları gerçek `Heading 1–3` stilleriyle yazılır. İçindekiler, Revizyon Geçmişi ve Onay başlıkları `YS Sabit Baslik` stilini kullanır (İçindekiler tablosuna kendi kendini eklemez).
  - Tüm veri tablolarında başlık satırı tekrarı (`w:tblHeader`), satır bölünme koruması (`w:cantSplit`) ve hücre dolgusu bulunur. `updateFields = true` ayarlanır.
- **Tek onay bloğu kuralı:** Onay bloğu bir dokümanda yalnızca **tek yerde** bulunur; yeri profil tarafından belirlenir.

## 3. Doküman Türü Profilleri

Kaynak: `scripts/iskeletler.json`. Anlatı türleri (`PL`, `EK`, `PR`, `PN`, `TL`) sözleşme JSON + gövde Markdown çifti üzerinden `belge_dogrula.py` ve `render.py` ile üretilir; `FR` ve `LS` mevcut `kayitlar_<std>.py` üreteçleriyle üretilir.

| Tür (Kod) | Profil | Zorunlu Bölümler (`##` sırasıyla) | Olmayacaklar |
|---|---|---|---|
| Politika (`PL`) | `tek_sayfa` | `Amaç ve Kapsam` · `Taahhütler` · `Sorumluluklar ve Gözden Geçirme` | Kapak, içindekiler, tanımlar tablosu, uzun prosedür adımları |
| El Kitabı / Kapsam (`EK`) | `kapakli` | `Kuruluş ve Bağlamı` · `Kapsam ve Hariç Tutmalar` · `Süreçler ve Etkileşimleri` · `Madde–Doküman Matrisi` · `İlgili Dokümanlar` | Prosedür metni tekrarı. `YS-EK-01` El Kitabı PowerPoint olarak basılır (`ys_pptx.py`); bu bölümler ilgili maddenin slaytlarına girer, Ek A aynı sunumdadır |
| Prosedür (`PR`) | `kapakli` | `Amaç` · `Kapsam` · `Tanımlar` · `Roller ve Sorumluluklar` · `Uygulama` · `Kayıtlar ve Saklama` · `İlgili Dokümanlar` | Standart metnini aktarmak; 3 sayfa veya daha kısaysa içindekiler |
| Plan (`PN`) | `kapakli` | `Amaç ve Kapsam` · `Roller` · `Takvim ve Senaryolar` · `Kaynaklar` · `İzleme ve Güncelleme` · `İlgili Kayıtlar` | Uzun teorik anlatı |
| Talimat (`TL`) | `talimat` | `Amaç` · `Ön Koşullar` (ISO 45001 kapsamdaysa çıktıda `Ön Koşullar ve KKD`; kaynakta iki biçim de geçer) · `Adımlar` · `Acil ve Hata Durumu` · `İlgili Formlar` | Kapak, içindekiler, uzun politika tekrarı |
| Form (`FR`) | `saha` | `Kayıt Üst Bilgisi` · `Veri Alanları` · `Sonuç ve Onay` | Amaç, kapsam, tanımlar bölümleri |
| KVKK hukuki metni (`YS-KV-FR-01`, `02`, `08` …) | `hukuki` | `hukuki_metin.py` şablonundan gelir | Kapak, içindekiler, iç onay bloğu, "Basılı kopya kontrolsüzdür" ibaresi |
| Süreç Kartı (`SK`) | `surec_karti` | `Kimlik` · `Akış` · `Standart karşılığı` · `Risk, fırsat ve kontrol` · `Ölçüm` · `Kanıt` · `İlgili dokümanlar` | Kapak, içindekiler; `SR-NN.json` dosyasından basılır, elle yazılmaz |
| Liste / Envanter (`LS`) | `xlsx` (`ys_xlsx.py`) | Üst bilgi şeridi (kod, revizyon, sahip rol, gizlilik, saklama) + formüllü/filtreli ana tablo | Serbest uzun anlatı metni |
| Yol gösterici (`tur="yol_gosterici"`) | `yol_gosterici` (kodsuz) | Amaç + kontrol listesi / hazırlık adımları | Doküman kodu, Geçerli Doküman Listesi kaydı, resmi onay bloğu; "yönetim sistemi dokümanı değildir" notu zorunludur |

- **Prosedürlerde (`PR`) `Tanımlar` zorunludur:** Her prosedürde en az yönetim sistemi kısaltması (`BGYS`, `İSGYS`, `HYYS` vb.) ve dokümanda geçen terim/kısaltmalar tanımlanır.

### Profil Davranış Özeti (`scripts/iskeletler.json` → `profiller`)

| Profil | Kapak | İçindekiler Eşiği | İlk Sayfa Antet | Onay Yerleşimi |
|---|---|---|---|---|
| `kapakli` | Var | ≥ 4 sayfa (`icindekiler_min_sayfa: 4`) | Yok | Yalnız kapaktaki kontrol tablosu (`kapak`) |
| `tek_sayfa` | Yok | Yok | Var | Başlık altında metaveri şeridi, belge sonunda küçük tablo (`son_blok`) |
| `surec_karti` | Yok | Yok | Var | Belge sonunda küçük tablo (`son_blok`) |
| `talimat` | Yok | Yok | Var | Belge sonunda tek satır (`son_satir`) |
| `saha` | Yok | Yok | Var | Formda yazmaz; `YS-FR-05`'te tutulur |
| `yol_gosterici` | Yok | Yok | Var | Yok (onaysız; uyarı kutusu otomatik eklenir) |
| `hukuki` | Yok | Yok | Var | Yok; tarafların imza alanı metnin sonundadır |

## 4. Kodlama ve Sürümleme Kuralı

- **Biçim:** Ortak doküman `YS-[TÜR]-[NO]` (ör. `YS-PR-01`), standarda özgü doküman `YS-[KISALTMA]-[TÜR]-[NO]` (ör. `YS-BG-PR-09`). Ana prosedüre bağlı alt formlarda sona `-[ALT]` eklenir (ör. `YS-FR-01-01`). Kısaltma kapalı listedir; listede olmayan kısaltmayı doğrulama ve tarama betikleri kod saymaz.
- **Kod ile ad birlikte yazılır:** Atıflarda kodun yanına doküman adı eklenir (ör. `YS-KV-PR-03 İlgili Kişi Başvuruları Prosedürü`). `KY` ve `KV` kısaltmaları kolay karışır; ad bu hatayı görünür kılar.
- **Eski kodlar:** 4.0 öncesi `[SİSTEM]-[TÜR]-[NO]` kodları ve noktalı `YS.KV.PR.03` biçimi mevcut müşteri setlerinde okunmaya devam eder; yeni üretimde kullanılmaz. Birden çok standarda hizmet eden doküman kısaltma almaz.
- **Ortak Annex SL ön eki (`YS-`):** Madde 4–10'daki doğrudan birleşen ortak yönetim sistemi dokümanları **tek standartlı kurulumda bile `YS-`** ön ekiyle başlar; ileride ikinci bir ISO standardı eklendiğinde yeniden kodlama gerekmez. `YS-` kapsamındaki ortak Annex SL dokümanları şunlardır:
  - Bağlam ve İlgili Taraflar (4.1–4.2, iklim değişikliği dahil)
  - El Kitabı / Kapsam (4.4)
  - Rol ve Sorumluluklar (5.3)
  - Genel Risk ve Fırsat Metodolojisi (6.1 çerçevesi; standarda özgü envanterler kendi ön ekini alır)
  - Değişiklik Planlama (6.3)
  - Yetkinlik, Eğitim ve Farkındalık (7.2–7.3)
  - İletişim (7.4)
  - Doküman ve Kayıt Kontrolü (7.5)
  - Performans İzleme ve Ölçme (9.1)
  - İç Tetkik (9.2)
  - Yönetim Gözden Geçirmesi (9.3)
  - Uygunsuzluk ve Düzeltici Faaliyet (10.1–10.2)
  - Madde karşılama ve Uygulanabilirlik Beyanı: tek dosya `YS-LS-03` (ayrı bildirge kodu yoktur)
  - Hedef ve KPI takibi: tek dosya `YS-FR-06`
  Entegre Yönetim Sistemi skill'i kullanılıyorsa ayrıntılı katman ayrımı `references/annex-sl-cekirdek-haritasi.md` dosyasında (varsa) ayrıca yer alır. Yeni projelerde eski `EYS-` yerine de `YS-` kullanılır; mevcut müşteri setlerini koruyan `brownfield` çalışmalarda firmanın mevcut kodları değiştirilmez.
- **Standarda özgü kısaltmalar:**

  | Kısaltma | Standart | Sistem adı |
  |---|---|---|
  | `BG` | ISO/IEC 27001 | BGYS |
  | `KV` | ISO/IEC 27701 | KVYS |
  | `KY` | ISO 9001 (2026 esas, 2015 + Amd 1:2024 seçilebilir) | KYS |
  | `ÇY` | ISO 14001 | ÇYS |
  | `İG` | ISO 45001 | İSGYS |
  | `EN` | ISO 50001 | EnYS |
  | `İS` | ISO 22301 | İSYS |
  | `HY` | ISO/IEC 20000-1 | HYYS |
  | `YZ` | ISO/IEC 42001 | YZYS |
  | `MM` | ISO 10002 (ISO 10001 davranış kodu modülü dahil) | MMYS |
- **Tür kodları:** `PL` (Politika), `EK` (El Kitabı / Kapsam), `PR` (Prosedür), `PN` (Plan), `TL` (Talimat), `FR` (Form), `LS` (Liste/Envanter), `SK` (Süreç Kartı), `SN` (Sunum).
- **Revizyon numarası:** İlk yayın `"00"`, sonraki revizyonlar `"01"`, `"02"`... Taslak aşamasındaki belgelerde `durum: "Taslak"` yazılır.
- **Yol göstericiler (K2 kuralı):** Denetim hazırlık kılavuzları, boşluk raporları ve `OKUBENI.md` **kodsuz** üretilir; `Kimlik(tur="yol_gosterici")` kullanılır ve dosya adına kod konmaz.

## 5. Kimlik ve Madde 7.5 Metaveri Alanları

Her kodlu dokümanın `Kimlik` nesnesinde (sözleşme JSON'undaki `kimlik` bloğu) aşağıdaki alanlar desteklenir:

| Alan | Zorunluluk | Açıklama / Örnek Değer |
|---|---|---|
| `kurulus` | Zorunlu (`--profil` verilirse profilden gelir) | Tüzel kişi tam unvanı (`KuzeyBulut Yazılım Teknolojileri A.Ş.`) |
| `kod` | Zorunlu (yol gösterici hariç) | `YS-BG-PR-09` |
| `ad` | Zorunlu | `Bilgi Güvenliği Olay Yönetimi` |
| `tarih` | Zorunlu | Yayın/revizyon tarihi, `YYYY-AA-GG` |
| `sistem` | Önerilen (boşsa koddan çözülür) | `BGYS`, `YS`, `İSGYS` vb. |
| `standart` | Önerilen | `ISO/IEC 27001:2022` |
| `revizyon` | Varsayılan `"00"` | `"00"`, `"01"` |
| `tur` | Varsayılan `"kodlu"` | `"kodlu"` veya `"yol_gosterici"` |
| `durum` | Varsayılan `"Taslak"` | `"Taslak"`, `"Yürürlükte"` veya `"İptal"` |
| `sahip_rol` | Önerilen (7.5.2) | Dokümandan sorumlu rol/unvan (`Bilgi Güvenliği Yöneticisi`) |
| `gozden_gecirme` | Varsayılan `"Yıllık"` | Gözden geçirme sıklığı (`Yıllık`, `6 Aylık`) |
| `erisim_grubu` | Önerilen (7.5.3) | `Tüm Çalışanlar`, `BGYS Ekibi`, `Üst Yönetim` |
| `gizlilik` | Varsayılan `"İç Kullanım"` | `Halka Açık`, `İç Kullanım`, `Gizli`, `Çok Gizli` |
| `saklama_suresi` | Form/kayıt ilişkili belgelerde zorunlu | `5 yıl`, `10 yıl` |
| `standart_maddeleri` | Önerilen | Madde listesi: `["7.5", "A.5.24", "A.5.26"]` |
| `hazirlayan`, `kontrol_eden`, `onaylayan` | Önerilen (7.5.2c) | Yalnız rol/unvan |

## 6. Rol Yazımı ve Dil Kuralları

- **Kişi adı yazılmaz, yalnız rol/unvan yazılır:** `sahip_rol`, `hazirlayan`, `kontrol_eden`, `onaylayan`, RACI tabloları ve `proje_profili.json` `roller[].unvan` alanlarına gerçek kişi adı (ör. "Ahmet Yılmaz") yazılmaz; yalnızca unvan (ör. `"Bilgi Güvenliği Sorumlusu"`, `"Genel Müdür"`) yazılır. Personel değiştiğinde tüm setin revize edilmesini önler ve kişisel veri sızıntısını engeller. `hafiza.py` kişi adı kalıbını doğrulama hatası olarak reddeder.
- **Rol adı tutarlılığı:** Setin tüm dokümanlarında `proje_profili.json` içindeki onaylı unvanlar birebir kullanılır; eş anlamlı varyant üretilmez (bir yerde "BT Müdürü", başka yerde "Bilgi İşlem Şefi" yazılmaz).
- **Türkçe büyük harf (K1):** Büyük harf dönüşümünde `i → İ`, `ı → I` korunur (`BILGI`, `SISTEM`, `YÖNETIM` gibi bozuk yazılımlar K-4 blokeridir).
- **Türkçe terim (K3):** Başlık ve gövdede İngilizce kısaltmalar (`SoA`, `BIA`, `DPIA`, `SLA`, `RTO`, `RPO`, `MFA`, `SIEM` vb.) yerine Türkçe karşılıkları kullanılır. İngilizce kısaltma yalnızca `Tanımlar` tablosunda parantez içinde görünür.

## 7. Firma Şablonu Modları: `karma` ve `birebir`

Müşteri kendi kurumsal `.docx` şablonunu verdiğinde `proje_profili.json` içindeki `kurumsal_kimlik.sablon_modu` alanı davranışı belirler:

| Mod | Ne Zaman Seçilir | Motor Davranışı (`ys_docx.py` + `ys_sablon.py`) |
|---|---|---|
| `karma` *(varsayılan)* | Firma kurumsal renk, yazı tipi, logo ve antetini korumak istiyor ancak doküman kontrol altyapısı (QDMS vb.) zorlamıyorsa. | Şablondan `Normal` yazı tipi, `Heading 1` yazı tipi/rengi ve sayfa ölçüsü okunur; `YS *` stilleri bu temayla üretilir. Bölüm iskeleti ve Madde 7.5 metaverisi ideal şablondan gelir. Şablon antetinde `{{DOK_KOD}}`, `{{DOK_AD}}`, `{{REV_NO}}`, `{{TARIH}}`, `{{GIZLILIK}}` yer tutucuları varsa motor doldurur; yer tutucu yoksa antet korunur ve gövde başına otomatik **Doküman Kontrol Tablosu** eklenir. Antette başka firma unvanı (`A.Ş.` / `Ltd. Şti.`) görülürse motor uyarı üretir — kullanıcıya bildirilir. Sayfa A4 değilse ölçü korunur ve uyarı üretilir. |
| `birebir` | Firma kendi doküman yönetim sistemini (QDMS, Envision, SharePoint şablonu vb.) işletiyorsa ve şablonun stil, antet ve altbilgisine kesinlikle dokunulmaması gerekiyorsa. | Şablonun stilleri, anteti ve altbilgisi değiştirilmez (`YS *` stilleri kurulmaz). Yalnız içerik şablonun yerleşik stilleriyle (`Normal`, `Heading 1–3`) yazılır; antette `{{...}}` yer tutucusu varsa doldurulur. |

- Firma şablonu verilmediyse `sablon: null` bırakılır ve İdeal Şablon tam uygulanır.
- Şablon analizinde belirsizlik varsa önce `scripts/sablon_analiz.py` ile şablon incelenir, seçilen mod kullanıcıya teyit ettirilerek profile yazılır.
