# Kaynak Yazımı: Sözleşme (JSON) ve Gövde (Markdown)

## İçindekiler

- 1. Kapsam ve Dosya Çifti Kuralı
- 2. Sözleşme JSON Kuralları
- 3. Gövde Markdown Kuralları
- 4. Ölçülemez İfade Yasağı
- 5. Doğrulama ve Word Üretimi
- 6. Altın Örnek: Kısa PR (Sözleşme + Gövde)
- 7. Özgüllük Farkı: İyi Örnek vs. Jenerik Kötü Örnek

---

## 1. Kapsam ve Dosya Çifti Kuralı

Word anlatı dokümanları doğrudan `.docx` olarak değil, önce doğrulanabilir **iki kaynak dosya** halinde yazılır:
- **Kapsamdaki türler (5 tür):** `PL`, `EK`, `PR`, `PN`, `TL`.
- **Kapsam dışı türler:** `FR` (Form) ve `LS` (Liste/Envanter) mevcut `kayitlar_<std>.py` üreteçleriyle üretilir.
- **Taslaktan üretilenler:** `YS-PR-03`, `YS-PR-05`, `YS-PR-07`, `YS-PR-08` ve `YS-PR-09` çiftlerini `scripts/taslak.py uret` yazar; bu rehber diğer belgeler içindir. K3, cevaplanmamış `[FİRMAYA ÖZEL: …]` alanını ve firmadan bilgi taşımayan cevabı reddeder.
- **Dosya eşleştirme:** Kaynak klasöründe (ör. `03_YS_DOKUMANLARI/_kaynak/`) her belge aynı kod adıyla bir `.json` (sözleşme) ve bir `.md` (gövde) çiftidir: ör. `YS-BG-PR-09.json` + `YS-BG-PR-09.md`.
- **Dosya adı biçimi:** `YS-[TÜR]-[NO]` veya `YS-[KISALTMA]-[TÜR]-[NO]` (ör. `YS-PR-01`, `YS-BG-PR-09`; kısaltmalar `ideal-sablon.md` §4). Eşi eksik tekil `.json` veya `.md` dosyası K-3 kapısında reddedilir.
- El kitabının çifti `_kaynak/00_Kapsam_ve_El_Kitabi/YS-EK-01.{json,md}` yolundadır. `render.py` bu çifti doğrular ama Word basmaz; sunumu `ys_pptx.py` üretir (`surec-temelli-yapi.md` §7).
- Kaynaklar projede saklanır; revizyon doğrudan `.docx` üzerinde değil kaynak çifti üzerinden yapılıp yeniden basılır.

## 2. Sözleşme JSON Kuralları

Yapısal veriler (kimlik, roller, sayısal ölçütler, risk bağları, kayıtlar, ilgili dokümanlar ve özel tablolar) UTF-8 JSON sözleşmesinde kilitlenir. `scripts/belge_dogrula.py` şu alanları denetler:

| Alan | Zorunluluk | Biçim ve Kural |
|---|---|---|
| `kimlik` | Tüm türlerde zorunlu | Nesne. Zorunlu alt alanlar: `kod`, `ad`, `tarih` (`YYYY-AA-GG`). İsteğe bağlı/önerilen metin alanları: `kurulus`, `sistem`, `standart`, `revizyon`, `durum`, `hazirlayan`, `kontrol_eden`, `onaylayan`, `sahip_rol`, `gozden_gecirme`, `erisim_grubu`, `gizlilik`, `kapsam_notu`, `tur`, `saklama_suresi`. Liste/nesne alanları: `standart_maddeleri` (metin listesi), `ek_alanlar` (nesne). |
| `roller` | **`PR` ve `PN` için ≥ 1 zorunlu** | `[{"rol": "...", "sorumluluk": "..."}]`. Yalnız unvan yazılır; kişi adı yasaktır. |
| `olcutler` | **`PR` ve `PN` için ≥ 1 zorunlu** | `[{"ad": "...", "deger": "<= 30" veya 30, "birim": "...", "siklik": "..."}]`. Her `deger` alanında mutlaka **en az bir rakam** bulunmalıdır. |
| `risk_baglari` | İsteğe bağlı (risk bağlantılı belgelerde önerilir) | `[{"risk_no": "...", "kontrol": "..."}]` |
| `kayitlar` | **`PR` için ≥ 1 zorunlu** | `[{"kod": "...", "ad": "...", "saklama_suresi": "...", "sorumlu_rol": "..."}]` |
| `ilgili_dokumanlar` | İsteğe bağlı | Boş olmayan doküman kodları listesi (`["YS-BG-PL-01", ...]`). Sette olmayan koda atıf K-4 blokeridir. |
| `tablolar` | İsteğe bağlı | Özel tablolar nesnesi: `{"tablo_adi": {"basliklar": [...], "satirlar": [[...]], "genislikler": [...]}}`. Her satırın sütun sayısı `basliklar` uzunluğuna eşit olmalı; `genislikler` verilirse pozitif sayılardan oluşmalı ve uzunluğu başlık sayısına eşit olmalıdır. `"tanimlar"` anahtarı `["Terim", "Tanım"]` başlığıyla verilirse motor K3 çevirisini kapatarak `tanimlar()` bileşeniyle basar. |

## 3. Gövde Markdown Kuralları

Anlatı metni `.md` dosyasında yazılır; `belge_dogrula.py` ve `render.py` şu sözdizimini uygular:

1. **`## Bölüm` başlıkları:** `scripts/iskeletler.json` içindeki ilgili türün `bolumler` listesiyle **birebir aynı yazım ve sırada**, **numarasız** yazılır (`render.py` `.docx` basarken `1. `, `2. ` numarasını otomatik ekler). İskelette olmayan veya yinelenen `##` başlığı K-3 hatasıdır. Tüm bölümler zorunludur; `PR` türünde `Tanımlar` en az yönetim sistemi kısaltmasını ve dokümanda geçen terim/kısaltmaları içerir.
2. **Alt başlıklar:** `###` (`Heading 2`) ve `####` (`Heading 3`) serbesttir, numarasız yazılır.
3. **Tablo yer tutucusu `{{tablo:<ad>}}`:**
   - **TEK BAŞINA bir satırda** olmalıdır; aynı satırda önünde veya arkasında başka metin, liste işareti veya noktalama bulunamaz.
   - Yerleşik tablo adları sözleşmedeki ilgili diziden otomatik basılır: `{{tablo:roller}}`, `{{tablo:olcutler}}`, `{{tablo:kayitlar}}`, `{{tablo:risk_baglari}}`, `{{tablo:ilgili_dokumanlar}}`.
   - Özel tablolar `tablolar.<ad>` anahtarıyla çağrılır (ör. `{{tablo:tanimlar}}`, `{{tablo:oncelik_matrisi}}`).
   - Risk tabloları hazırdır: `{{tablo:risk_olasilik}}`, `{{tablo:risk_etki}}`, `{{tablo:risk_seviye}}`, `{{tablo:risk_kabul}}`. `.json` içinde tanımlanmaz. Risk yöntemini anlatan belge bunları kullanır (`risk-cercevesi.md` §2).
   - **`PR` kuralı:** `## Roller ve Sorumluluklar` bölümünde tek başına bir satırda `{{tablo:roller}}` **zorunludur**.
4. **Diğer öğeler (`render.py` dönüşümü):**
   - `- ` veya `* ` → madde listesi; `1. ` → numaralı liste.
   - Her numaralı liste 1'den başlar; paragraf veya başlık girince yeni liste sayılır. Girintili alt maddeler listeyi bölmez.
   - Talimatta `### 1. ...` alt başlığı çıktıda `Adım 1: ...` olur.
   - `> ...` → not kutusu (`YS Not`; baştaki `NOT:` otomatik sadeleştirilir).
   - Müşteriden beklenen boşluklar: Markdown gövdede (`.md`) tek başına ayrı bir paragrafta (önünde ve arkasında boş satırla) `[DOLDURULACAK] <ne istendiği>` yazılır (`render.py` kırmızı uyarı kutusu basar); tablo hücrelerinde ve Excel'de satır içi `[DOLDURULACAK: <ne istendiği>]` kabul edilir. Çıplak `[DOLDURULACAK]` bırakılmaz.
   - Satır içi Markdown: `render.py` düz paragraflardaki `**kalın**` ve `` `kod` `` işaretlerini düz metne çevirir; tek yıldızlı `*italik*`, `_vurgu_` ve `[metin](url)` sözdizimini işlemez (ham karakter olarak `.docx`'e sızar) — gövdede bunları kullanma.
   - Yapısal tabloları Markdown boru tablosu yerine sözleşme JSON'una yaz.

## 4. Ölçülemez İfade Yasağı

`tutarlilik_tarama.py` (`OLCULEMEZ`) ve `belge_dogrula.py` aşağıdaki 8 ifadeyi hem Markdown gövdesinde hem sözleşme metinlerinde **Bloker** olarak reddeder:

- `düzenli olarak`
- `gerektiğinde`
- `en kısa sürede`
- `periyodik olarak`
- `yeterli düzeyde`
- `zamanında`
- `uygun aralıklarla`
- `makul sürede`

Anlatım dili, kullanılmayan kalıplar ve örnekler `yazim-dili.md` dosyasındadır; her belge o kurallarla yazılır.

Ölçülemez ifadenin yerine firmanın uygulayabileceği somut sayı, süre veya tetikleyici yazılır (ör. `"en geç 15 dakika içinde"`, `"6 ayda bir"`, `"her kritik olay sonrası"`).

## 5. Doğrulama ve Word Üretimi

```
# 1) K-3 doğrulaması (hata varsa çıkış kodu 2)
python scripts/kapi.py K3 --kaynak 03_YS_DOKUMANLARI/_kaynak --profil 00_HAFIZA/proje_profili.json

# 2) Doğrulanmış kaynakları .docx olarak bas (hata varsa hiçbir dosya yazılmaz)
python scripts/render.py 03_YS_DOKUMANLARI/_kaynak --cikti <set_klasoru> --profil 00_HAFIZA/proje_profili.json
```

`--profil` verildiğinde kuruluş unvanı, logo, firma şablonu ve `sablon_modu` (`karma`/`birebir`) doğrudan `proje_profili.json` içinden okunur.

## 6. Altın Örnek: Kısa PR (Sözleşme + Gövde)

Aşağıdaki kısa çift `belge_dogrula.py` kurallarını eksiksiz karşılar ve `PR` iskeletindeki tüm zorunlu bölümleri (`Tanımlar` dahil) içerir.

### Sözleşme: `YS-BG-PR-09.json`

```json
{
  "kimlik": {
    "kurulus": "KuzeyBulut Yazılım Teknolojileri A.Ş.",
    "kod": "YS-BG-PR-09",
    "ad": "Bilgi Güvenliği Olay Yönetimi",
    "sistem": "BGYS",
    "standart": "ISO/IEC 27001:2022",
    "revizyon": "00",
    "tarih": "2026-12-05",
    "durum": "Yürürlükte",
    "hazirlayan": "Bilgi Güvenliği Yöneticisi",
    "kontrol_eden": "Teknoloji Direktörü",
    "onaylayan": "Genel Müdür",
    "sahip_rol": "Bilgi Güvenliği Yöneticisi",
    "gozden_gecirme": "Yıllık",
    "erisim_grubu": "Tüm Çalışanlar",
    "gizlilik": "İç Kullanım",
    "saklama_suresi": "5 yıl",
    "standart_maddeleri": ["A.5.24", "A.5.25", "A.5.26", "A.5.27", "A.5.28"]
  },
  "roller": [
    {
      "rol": "Bilgi Güvenliği Yöneticisi",
      "sorumluluk": "Olay önceliğini onaylar, kök neden raporunu derler ve aylık özeti Teknoloji Direktörü'ne sunar."
    },
    {
      "rol": "Sistem Yöneticisi",
      "sorumluluk": "AWS Frankfurt ve Google Workspace hesaplarını yalıtır, kütükleri korur ve temiz yedekten geri yükler."
    }
  ],
  "olcutler": [
    {"ad": "Kritik olay ilk müdahale süresi", "deger": "<= 30", "birim": "dakika", "siklik": "Her olay sonrası ve aylık"},
    {"ad": "Kök neden analizi tamamlama süresi", "deger": "<= 5", "birim": "iş günü", "siklik": "Her kritik ve yüksek olay sonrası"}
  ],
  "risk_baglari": [
    {"risk_no": "R-BG-004", "kontrol": "A.5.24 — Bilgi güvenliği olay yönetimi hazırlığı"},
    {"risk_no": "R-BG-009", "kontrol": "A.5.26 — Bilgi güvenliği olaylarına müdahale"}
  ],
  "kayitlar": [
    {"kod": "YS-BG-FR-11", "ad": "Bilgi Güvenliği Olay Bildirim Formu", "saklama_suresi": "5 yıl", "sorumlu_rol": "Bilgi Güvenliği Yöneticisi"}
  ],
  "ilgili_dokumanlar": ["YS-BG-PL-01", "YS-PR-05", "YS-BG-FR-11"],
  "tablolar": {
    "tanimlar": {
      "basliklar": ["Terim", "Tanım"],
      "satirlar": [
        ["BGYS", "Bilgi Güvenliği Yönetim Sistemi; ISO/IEC 27001:2022 standardına göre KuzeyBulut bünyesinde işletilen yönetim sistemi."],
        ["Bilgi Güvenliği Olayı", "İş sürekliliğini tehlikeye atma veya bilgi güvenliğini zedeleme olasılığı yüksek tekil ya da birleşik istenmeyen güvenlik vakası."],
        ["AWS", "Amazon Web Services; KuzeyBulut üretim sistemlerinin barındırıldığı Frankfurt bölgesi bulut altyapı hizmeti."]
      ]
    },
    "oncelik_matrisi": {
      "basliklar": ["Öncelik", "Örnek Durum", "İlk Müdahale", "Çözüm Hedefi"],
      "satirlar": [
        ["Kritik (Ö1)", "AWS Frankfurt üretim ortamında yetkisiz erişim veya veri sızıntısı", "<= 30 dakika", "<= 4 saat"],
        ["Orta (Ö2)", "Ofis iş istasyonunda zararlı yazılım uyarısı", "<= 4 saat", "<= 2 iş günü"]
      ]
    }
  }
}
```

### Gövde: `YS-BG-PR-09.md`

```markdown
## Amaç

Bu prosedür, KuzeyBulut Yazılım Teknolojileri A.Ş. bünyesinde tespit edilen bilgi güvenliği olaylarının bildirilmesi, sınıflandırılması, sınırlandırılması ve kök nedenlerinin kapatılması için uygulanacak adımları belirler.

## Kapsam

İstanbul Ataşehir Merkez Ofis ve uzaktan çalışma ortamlarındaki tüm çalışanları; AWS Frankfurt Bulut Altyapısı, GitHub Enterprise, Google Workspace ile Jira ve Confluence sistemlerini kapsar.

## Tanımlar

{{tablo:tanimlar}}

## Roller ve Sorumluluklar

{{tablo:roller}}

## Uygulama

### Bildirim ve Müdahale

Güvenlik şüphesi fark eden çalışan, olayı 15 dakika içinde Jira güvenlik kuyruğu üzerinden Bilgi Güvenliği Yöneticisi'ne bildirir ve YS-BG-FR-11 kaydı açılır. Bilgi Güvenliği Yöneticisi olayı aşağıdaki matrise göre sınıflandırır; Kritik (Ö1) olaylarda Sistem Yöneticisi 30 dakika içinde etkilenen AWS Frankfurt sunucusunu veya Google Workspace hesabını yalıtır ve Teknoloji Direktörü'ne bilgi verir.

{{tablo:oncelik_matrisi}}

### Ölçüm ve Değerlendirme

Kritik olayların kapanmasını izleyen 5 iş günü içinde kök neden analizi tamamlanır. Süreç performansı aşağıdaki ölçütlerle izlenir:

{{tablo:olcutler}}

## Kayıtlar ve Saklama

{{tablo:kayitlar}}

## İlgili Dokümanlar

- YS-BG-PL-01 — Bilgi Güvenliği Politikası
- YS-PR-05 — Doküman ve Kayıt Kontrol Prosedürü
- YS-BG-FR-11 — Bilgi Güvenliği Olay Bildirim Formu
```

## 7. Özgüllük Farkı: İyi Örnek vs. Jenerik Kötü Örnek

Aşağıdaki iki paragraf aynı prosedür adımını anlatır. Birincisi kapıdan geçer; ikincisi hem deterministik doğrulamada hem bağımsız denetimde reddedilir.

**İyi örnek (firmaya özgül ve ölçülebilir):**
> Güvenlik şüphesi fark eden çalışan, olayı 15 dakika içinde Jira güvenlik kuyruğu üzerinden Bilgi Güvenliği Yöneticisi'ne bildirir ve YS-BG-FR-11 kaydı açılır. Kritik (Ö1) olaylarda Sistem Yöneticisi 30 dakika içinde etkilenen AWS Frankfurt sunucusunu veya Google Workspace hesabını yalıtır ve Teknoloji Direktörü'ne bilgi verir. Kişisel veri ihlali doğrulandığında en geç 72 saat içinde Kişisel Verileri Koruma Kurumu'na bildirim yapılır; etkilenen ilgili kişiler belirlendikten sonra kendilerine doğrudan veya iletişim adresleri bilinmiyorsa kurumsal web sitesi üzerinden duyuruyla bildirilir.

**Kötü örnek (jenerik — REDDEDİLİR):**
> Kuruluş bünyesinde bir bilgi güvenliği olayı tespit edildiğinde ilgili personel durumu en kısa sürede yetkili birime bildirir. Gerektiğinde SOC ekibi olaya müdahale ederek sistemleri yeterli düzeyde koruma altına alır ve düzenli olarak üst yönetime raporlama yapar.

**Kötü örneğin reddedilme nedenleri:**
1. **Jenerik metin:** Firma adı bile yok; herhangi bir şirketin dokümanına aynen yapıştırılabilir (`17 Jenerik bolum` uyarısı + Aşama 2 rubrik reddi).
2. **Ölçülemez ifadeler (Bloker):** `en kısa sürede`, `gerektiğinde`, `yeterli düzeyde`, `düzenli olarak` → `belge_dogrula.py` ve `tutarlilik_tarama.py` **Bloker** verir.
3. **Hayali birim ve araç eksikliği (Sert Ret):** 16 kişilik firmada bulunmayan `SOC ekibi` uydurulmuş; profildeki `Jira`, `AWS Frankfurt`, `Google Workspace` ve onaylı rol unvanları kullanılmamış.
4. **Kayıt ve izlenebilirlik kopukluğu:** Hangi formun (`YS-BG-FR-11`) açılacağı, hangi eşiklerde kimin devreye gireceği belirsiz.
