### 1. Uzman Raporları Arasındaki Çelişkiler ve Hakem Kararı

* **ISO 9001:2026’nın Statüsü (`1_sablon`, `5_denetci` vs. `6_platform`):**
  * *Çelişki:* `1_sablon` standardı hâlâ *"taslak (DIS/FDIS)"* sayar, `5_denetci` ise tüm analizini `9001:2015` üzerine kurar; `6_platform` ise **16 Eylül 2026**’da yayımlandığını belirtir.
  * *Haklı Taraf:* **`6_platform` haklıdır.** Aralık 2026 itibarıyla `ISO 9001:2026` yürürlüktedir. Ancak 30.09.2029’a kadar geçiş süreceğinden paket hem 2026 kurulumunu hem `2015→2026` geçişini kapsamalıdır.
* **Proje Hafızası (SSOT) Formatı (`3_proje` vs. `2_osint`, `4_kalite`, `5_denetci`):**
  * *Çelişki:* `3_proje` (ve `sentez_taslak`) `PROJE_PROFILI.yaml` + `DOKUMAN_KUTUGU.xlsx` + 4 ayrı `.md` olmak üzere **6 hafıza dosyası** önerirken; diğer üç rapor **tekil JSON** (`firma_profili.json` / `proje_durum.json`) önerir.
  * *Haklı Taraf:* **JSON savunanlar haklıdır.** Python standart kütüphanesinde `json` yerleşiktir (`PyYAML` ek bağımlılıktır ve LLM’in ürettiği Türkçe iki nokta/tırnak içeren YAML sık kırılır). 6 ayrı hafıza dosyası ise bizzat yeni bir senkronizasyon kaosu üretir.
* **Kurumsal Şablon Birleştirme (`1_sablon` vs. `4_kalite` & Mevcut `SKILL.md`):**
  * *Çelişki:* `1_sablon` (ve sentez) *"görsel kimlik firmadan, yapısal iskelet + kontrol tablosu ideal şablondan"* derken; `4_kalite` (`sablon_klonla.py`) ve yerel [SKILL.md](file:///C:/Users/MSI/.agents/skills/iso-27001-dokuman-seti/SKILL.md#L212-L221) firma şablonunun **birebir klonlanmasını** savunur.
  * *Haklı Taraf:* **Mevcut sistemi olan müşterilerde `4_kalite` haklıdır.** QDMS/Bimser kullanan kurumsal bir firmanın onaylı şablonuna dışarıdan "2. sayfa kontrol tablosu" veya zorunlu bölüm sırası enjekte etmek, firmanın kendi Doküman Kontrol Prosedürü’nü (Madde 7.5) ihlal eder.
* **OSINT Bulgularının Dokümana Giriş Eşiği (`2_osint` vs. `5_denetci`):**
  * *Çelişki:* `2_osint` Admiralty `1–2` (ör. firma web sitesi, DNS) verilerini `[TEYİT]` etiketinden muaf tutarken; `5_denetci` (ve sentez) **hiçbir** OSINT verisinin müşteri onayı olmadan olgu gibi yazılamayacağını söyler.
  * *Haklı Taraf:* **Operasyonel/kapsam verilerinde `5_denetci` haklıdır.** Resmî Gazete mevzuatı teyitsiz yazılabilir; fakat firmanın kendi web sitesindeki (`K1`) "5 şube" veya "7/24 SOC" ifadesi pazarlama abartısı olabilir ve IAF MD 1/MD 5 tetkik süresini/kapsamını bozar.
* **Skill Dağıtım Mimarisi (`6_platform` vs. `2_osint`, `4_kalite`):**
  * *Çelişki:* `6_platform` ayrı skill’leri kaldırıp Claude Code’da tek orkestratör, `claude.ai`’de **1 Orkestratör + 3 Tematik Zip** önerirken; diğer raporlar standart bazlı ayrı skill’leri korur.
  * *Haklı Taraf:* **Claude Code’da `6_platform`, `claude.ai`’de ise "kendi kendine yeten (self-contained) paket" yaklaşımı haklıdır.** `6_platform` kendi içinde çelişmektedir: `claude.ai` skill zip’leri izole olduğundan "Orkestratör Zip" diğer 3 tematik zip’in dosyalarını okuyamaz ve tetikleyemez.
* **Ölçeklendirme Matrisi (`4_kalite` vs. `5_denetci`):**
  * *Çelişki:* `4_kalite` 50 çalışan sınırıyla ikili (`tam`/`--sade`) modeli korurken, `5_denetci` 3 kademeli (`Mikro <20` / `KOBİ 20–100` / `100+ veya Regüle`) modeli önerir.
  * *Haklı Taraf:* **`5_denetci` haklıdır.** 25 kişilik BDDK lisanslı fintek ile 25 kişilik tekstil atölyesi "50 altı" diye aynı sade sete sokulamaz.
* **El Kitabı Hacmi ve Klasör Kodları (`1_sablon` vs. `5_denetci`, `3_proje`):**
  * *Çelişki:* `5_denetci` *"15–30 sayfa El Kitabı"* önerirken `1_sablon` (`ISO 10013:2021`’e dayanarak) ince çapraz-referans dokümanı önerir. Ayrıca yol gösterici klasörü yerel [SKILL.md](file:///C:/Users/MSI/.agents/skills/iso-27001-dokuman-seti/SKILL.md#L188)’de `07_Denetim_Hazirlik` iken `3_proje` kendi metni içinde bile hem `05_` hem `04_` yazar.
  * *Haklı Taraf:* **`1_sablon` haklıdır;** KOBİ’de 30 sayfalık El Kitabı okunmayan bürokrasidir.
* **KVKK m.9 ve Bulut Kullanımı (`3_proje` Öneri 6 vs. Bölüm A.5 / `5_denetci`):**
  * *Çelişki:* `3_proje` Commercial plan + üretim sonrası PII regex taramasıyla `claude.ai` kullanılabileceğini varsayarken, aynı raporun hukuk bölümü KVKK m.9 Standart Sözleşme bildirimini şart koşar.
  * *Haklı Taraf:* **Sert hukuk yorumu haklıdır.** Anthropic Türk KVKK Standart Sözleşmesi imzalamaz; ham toplantı notu/org şeması `claude.ai`’ye yüklendiği anda yurt dışı aktarım gerçekleşir, üretim sonundaki regex taraması ihlali geri alamaz.

---

### 2. Şüpheli Olgusal İddialar ve Web Doğrulama Sonuçları

* **ISO 9001:2026 yayım ve geçiş tarihleri (`6_platform` vs. `1_sablon`):** 16.09.2026 yayım, 31.03.2028 sonrası ilk belgede 2026 zorunluluğu, 30.09.2029 geçiş bitişi → **`6_platform` Doğrulandı** / **`1_sablon` ("DIS/FDIS aşamasında") Yanlış.**
* **ISO 14001:2026 yayım ve geçiş tarihleri (`6_platform`):** 15.04.2026 yayım, 31.10.2027 ilk belge sınırı, 30.04.2029 geçiş sonu → **Doğrulandı.**
* **ISO/IEC 27017:2026 ve 27018:2025 (`6_platform`):** `27017:2026` (27.07.2026) ve `27018:2025` (26.08.2025) yayım tarihleri ve `27002:2022` hizalaması → **Doğrulandı.**
* **ISO 37001:2025 geçiş süresi (`6_platform`):** Şubat 2025 yayım; IAF MD 30:2025 ile **2 yıllık** geçişin **28.02.2027**’de bitmesi → **Doğrulandı.** *(Kritik eksik: 31.08.2026’da 2016 ilk başvuruları zaten kapandı; geçişe 3 aydan az kaldı.)*
* **Global ACI (`6_platform`):** IAF ve ILAC’ın 1 Ocak 2026’da **Global Accreditation Cooperation Incorporated (Global ACI)** çatısında birleşmesi → **Doğrulandı.**
* **AYM 2020/32193 Kararı (`2_osint`):** 27.01.2026 tarihli kararın **16.06.2026 / 33282** sayılı Resmî Gazete’de yayımlandığı ve KVKK m. 5/2-d "alenileştirme amacı" yorumuyla kesilen cezada **kanunilik ihlali** saptadığı → **Doğrulandı.** *(Uyarı: Bu karar KVKK m.4 genel ölçülülük ilkesini ortadan kaldırmaz.)*
* **Claude Code skill `description` bütçesi (`6_platform`):** Skill başına **1.536 karakter** (`skillListingMaxDescChars`) ve toplam katalogda **~15.000–16.000 karakter (~%1 bağlam)** tavanı → **Doğrulandı.**
* **`claude.ai` skill `.zip` limitleri (`6_platform`):** Tek root klasör ve **≤200 dosya** sınırı → **Doğrulandı**; ancak skill zip için **"≤30 MB"** resmi sınırı → **Doğrulanamadı** (Anthropic resmi MB rakamı vermez; 30 MB, `claude.ai` *Projects* tekil dosya limitidir).
* **Ek Yakalanan Hatalar / Şüpheli İddialar:**
  * *`6_platform` Kaynak URL’leri:* Kaynakların çoğu `vertexaisearch.cloud.google.com/grounding-api-redirect/...` şeklindedir → **Yanlış (Geçici/Kırılgan URL)**; kalıcı birincil kaynak değildir.
  * *`6_platform` ISO 50001 & VAP Eşikleri:* Sanayide zorunlu ISO 50001 eşiği ≥1.000 TEP iken VAP (%30 hibe) alt sınırı 1.000 değil **≥500 TEP**’tir; ayrıca kamu binaları (≥250 TEP / ≥10.000 m²) atlanmıştır → **Kısmen Yanlış.**
  * *`6_platform` "`42002/42004` yok" iddiası:* `42005:2025` (28.05.2025) ve `42006:2025` (07.07.2025) **Doğrulandı**, ancak JTC 1/SC 42 altında 42002–42004 çalışma kalemleri/taslak atıfları bulunduğundan "yok" iddiası → **Doğrulanamadı / Yanıltıcı.**
  * *`sentez_taslak` ve `ortak.md` içindeki `tutarlilik_tarama.py` varsayımı:* Mevcut sistemde bu betik varmış gibi yazılmıştır; oysa yerel [denetim-oz-kontrol.md](file:///C:/Users/MSI/.agents/skills/iso-27001-dokuman-seti/references/denetim-oz-kontrol.md#L58-L75) modele *"kendin script yaz"* demektedir → **Yanlış Varsayım.**
  * *Diğer kontroller:* `27701:2025` (14.10.2025 yayım, bağımsız yapı, `A.1.3.11` otomatik karar), `ISO/DIS 45001` (Haziran 2026 DIS), `6331` (<50 az tehlikeli 01.01.2025 yürürlüğü), `KVKK Yönetmeliği` (10.07.2024 RG: 32601) ve `IAF MD 11:2023` (%20 indirim tavanı) → **Doğrulandı.**

---

### 3. Sentez Taslağına Şeytanın Avukatı Eleştirisi (Eksikler, Aşırı Mühendislik ve Bakım Yükü)

Taslak, **tek kişilik bir ISO danışmanı** için değil, 5 kişilik bir platform mühendisliği ekibi için tasarlanmış gibidir:

* **Aşırı Mühendislik 1 — `pass^3` Model-Tabanlı CI ve Hakem Kalibrasyonu:** 10 standart × 4 sahte profil × 3 tekrar × ~35 dosya = sürüm başına **4.200 doküman üretimi** ve yüzlerce dolarlık API faturası demektir. Tek kişilik danışman Cohen’s Kappa ile LLM hakemi kalibre etmez; bu altyapı ilk aydan sonra terk edilir. *Alternatif:* Her commit’te **sıfır LLM maliyetli deterministik `pytest`**, LLM testi ise yalnız şablon/çekirdek değiştiğinde **tek dokümanlık mikro-eval** olarak koşulmalı.
* **Aşırı Mühendislik 2 — 6 Dosyalı Hafıza + ADR Günlüğü:** Danışman her müşteri toplantısı sonrası 6 ayrı dosyayı (`YAML`, `XLSX`, 4 `MD`) onaylayıp özellikle `claude.ai` web arayüzünde indir-yükle yaparak senkron tutamaz. *Alternatif:* Hafızayı **tek `proje_profili.json`** (kararlar, açık sorular ve PBC dahil) + otomatik üretilen **`DURUM.md` / `DOKUMAN_KUTUGU.xlsx`** ikilisine indirin.
* **Aşırı Mühendislik 3 — Merkezi Dev Crosswalk (`6_platform`):** 10+ ISO standardı ile NIST CSF, AI RMF ve AI Act’i tek JSON’da eşlemek devasa bakım ve telif/halüsinasyon tuzağıdır. Yalnız Annex SL ortak maddeleri ve Türkiye’de fiilen birlikte satılan çiftler (`9001-14001-45001`, `27001-27701-42001`) tutulmalıdır.
* **Gözden Kaçan 5 Kritik Risk / Eksik:**
  1. **`claude.ai` Ortam Kısıtı:** `claude.ai` web arayüzünde bağımsız alt ajan (`subagent`) çağrısı ve yerel klasör yazımı yoktur; sentezdeki Adım 5 (alt ajan denetimi) orada çalışmaz. İkinci oturum / kontrol listesi geri çekilmesi (*fallback*) tanımlanmalıdır.
  2. **Yükleme Öncesi KVKK İhlali:** Müşterinin ham dokümanları/toplantı kayıtları buluta yüklendiği an KVKK m.9 ihlali doğar; yerel ön-maskeleme betiği (`anonimlestir.py`) veya zorunlu yerel/kurumsal sınır sentezde eksiktir.
  3. **Mevcut Sistem (Brownfield) Göçü Yok:** Sentez yalnız sıfırdan kurulumu anlatıyor; mevcut `9001:2015` dokümanlarını ezmeden `2026`’ya yükseltme (yama/revizyon rehberi) akışı unutulmuş.
  4. **Acil Tek Doküman Modu Yok:** Danışmanın tek bir prosedür üretmek için 6 adımlı OSINT+PBC+Kapı bürokrasisine zorlanması aracı sahada kilitler; `--tek-dokuman` kaçış yolu şarttır.
  5. **Baş Tetkikçi Tarafsızlık Duvarı:** Danışman aynı zamanda baş tetkikçi olduğundan (`ortak.md`), ISO 17021-1 gereği `iso-proje` müşteri hafızası ile `ghostwriter` denetim raporu skill’i arasında kesin veri izolasyonu kuralı konmalıdır.

---

### 4. Sentezdeki 3 Açık Gerilim İçin Net Tavsiye

1. **Ayrı skill’ler mi, tek orkestratör + paketler mi?**
   * **Kaynağı birleştirin, dağıtımı ikiye ayırın:** Git deposunda `_ortak/` + `paketler/<std>/` tek kaynak olsun. `build_dagitim.py` **Claude Code için** tüm paketleri doğrudan okuyan **tek `iso-proje` orkestratörü** üretsin; **`claude.ai` içinse** izole zip kısıtı nedeniyle orkestratör değil, ortak motoru içine gömen **kendi kendine yeten (self-contained) standart zip’leri + 2 popüler EYS zip’i (`KÇİ` ve `BGYS-KVYS-YZ`)** derlesin.
2. **JSON-önce üretim, uzun prosedürlerde yazı kalitesini düşürür mü?**
   * **Evet, düşürür.** Uzun Türkçe paragrafları JSON string’i içine hapsetmek dili mekanikleştirir, kaçış karakteri (`\"`) hatalarıyla üretimi kırar ve token tüketimini şişirir. **Çözüm (Hibrit IR):** Yalnızca **metaveri, RACI, KPI, Risk/SoA bağları ve kayıt tabloları** JSON şemasıyla doğrulansın; anlatı bölümleri ise zorunlu `##` başlık sözleşmesine bağlı **Markdown** olarak yazılıp AST doğrulamasından geçerek `ys_docx v3` ile basılsın.
3. **"Derinlik" isteği ile "aşırı dokümantasyon" riski nasıl dengelenir?**
   * **Hacim kotasını silin, özgüllük yoğunluğunu zorunlu kılın:** Yerel [SKILL.md](file:///C:/Users/MSI/.agents/skills/iso-27001-dokuman-seti/SKILL.md#L12-L15) başındaki *"60–90 paragraf El Kitabı"* ve *"DÖF/Değişiklik kayıtlarını dolu üret"* direktiflerini derhal kaldırın (sahte kayıt belgelendirme iptal sebebidir). Doküman **sayısını** `Çalışan × Regülasyon/Tehlike` matrisiyle kısın; ancak üretilen her dokümanda gerçek sistem/unvan adı, sayısal SLA/periyot ve boş kanıt formu bağlantısını Bloker Kapı yapın.

---

### 5. Net Karar Önerisi ve Güven Düzeyi

* **Karar Önerisi: Sentez Taslağına "Daraltılmış Mimariyle Koşullu Onay" (3 Fazlı Geçiş).**
  1. **Faz 1 (Acil Temizlik & Motor):** Üç kopya kaosunu ve sahte kayıt ürettiren eski kural bloğunu temizleyin; `ys_docx v3` OpenXML hatalarını (A4, 16,8 cm genişlik, `different_first_page`, `tblHeader`, `tr-TR`) ve gerçek `tutarlilik_tarama.py` betiğini yazın.
  2. **Faz 2 (Sade Hafıza & Hibrit Üretim):** 6 dosyalı YAML yerine **tek `proje_profili.json` + `DURUM.md`**, tam-JSON yerine **JSON Kontrat + Markdown Gövde**, kurumsal şablonda **Birebir Klonlama seçeneği**, `--tek-dokuman` modu ve yükleme öncesi yerel PII maskeleme kurun.
  3. **Faz 3 (Modüler Genişleme):** `pass^3` tam-set CI ve dev dış crosswalk’u iptal edin; `_ortak + paketler` yapısıyla önce `9001:2026` (2015 geçişli), `14001:2026` ve `50001` paketlerini (ve 28.02.2027 dar takvimi nedeniyle `37001:2025` güncellemesini) çıkarın.
* **Güven Düzeyi: Yüksek** *(Standart tarihleri, Global ACI, AYM kararı ve Claude platform limitleri birincil kaynaklarla; yerel skill çelişkileri ise doğrudan dosya incelemesiyle doğrulanmıştır).*
