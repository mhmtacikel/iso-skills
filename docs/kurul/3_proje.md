## (A) Temel Bulgular

### 1. ISO Danışmanlık Proje Fazları, Süreleri ve Denetim Döngüsü
ISO/IEC 17021-1:2015 belgelendirme kuruluşları için **3 yıllık denetim döngüsü** tanımlar: iki aşamalı ilk tetkik (Aşama 1: doküman/hazırlık, Aşama 2: saha/etkinlik), belgelendirme kararı, 1. ve 2. yıl gözetim tetkikleri (ilk gözetim karar tarihinden en geç 12 ay içinde) ve 3. yıl yeniden belgelendirme ([ISO/IEC 17021-1](https://www.iso.org/standard/61651.html)). Bir ISO 27001 kurulumu kuruluş ölçeğine ve olgunluğuna göre **3–12 ay** sürer (KOBİ hızlandırılmış ~3 ay, karmaşık yapılar 6–12 ay). Tipik fazlar, girdiler, çıktılar ve kapılar:
1. **Başlangıç & Kapsam (2–3 hafta):** Girdi: sözleşme, başvuru formu, OSINT. Çıktı: proje planı, kapsam taslağı, proje ekibi. *Kapı:* Üst yönetim kapsam onayı.
2. **Boşluk Analizi (2–4 hafta):** Girdi: mevcut dokümanlar, görüşmeler, saha gözlemi. Çıktı: boşluk raporu, iyileştirme yol haritası. *Kapı:* Eylem planı onayı.
3. **Risk & Temel Tasarım (2–4 hafta):** Girdi: varlık/süreç listesi. Çıktı: risk metodolojisi, risk envanteri, SoA (27001) veya BIA (22301). *Kapı:* Risk kabul kriteri ve SoA onayı.
4. **Dokümantasyon & Uygulama (2–5 ay):** Girdi: onaylı tasarım, kurumsal şablon/logo. Çıktı: politika/prosedür/talimat/formlar, eğitimler ve canlı kayıtlar (denetim pratiğinde genellikle en az ~3 ay uygulama kaydı beklenir). *Kapı:* Doküman yayın onayı.
5. **İç Tetkik & DÖF (2–4 hafta):** Girdi: tüm kayıtlar, iç tetkik programı. Çıktı: iç tetkik raporu, kapatılmış DÖF'ler. *Kapı:* Tetkik bulgu kapanışı.
6. **YGG (1 hafta):** Girdi: iç tetkik, KPI, risk, ilgili taraf girdileri. Çıktı: YGG tutanağı ve kararları. *Kapı:* Dış tetkike hazır onayı.
7. **Aşama 1 & Aşama 2 Dış Tetkik (1–2 ay):** Aşama 1'de bulgu/endişe alanları giderilir (tipik 2–8 hafta ara); Aşama 2'de uygunsuzluklar (genellikle 30–60 gün içinde) kapatılarak sertifika alınır.
8. **Gözetim & Yeniden Belgelendirme (Yıl 1–3):** Yıllık iç tetkik, YGG, değişikliklerin sisteme işlenmesi.

### 2. Müşteriden Bilgi Toplama ve Mevcut Boşluk
ISO danışmanlık projelerinde bilgi toplama; 30–60 dakikalık başlangıç (kickoff) toplantısı, yapılandırılmış görüşmeler, belge inceleme ve süreç gözlemiyle yürütülür. İlk talep paketi (PBC — *Provided By Client*) beş gruptan oluşur: **kurumsal kimlik** (logo PNG/SVG, `.docx`/`.xlsx` şablon), **yönetişim/kapsam** (organizasyon şeması, görev tanımları, ticaret sicil/başvuru formu, lokasyon/personel listesi, süreç haritası), **yasal/sözleşmesel** (tabi olunan mevzuat, müşteri SLA/sözleşme şablonları), **operasyonel/teknik** (varlık, tedarikçi, altyapı envanteri) ve **mevcut doküman/eski tetkik raporları**.

Mevcut `iso-skills` yapısındaki [gorusme-rehberi.md](file:///C:/Users/MSI/.agents/skills/iso-27001-dokuman-seti/references/gorusme-rehberi.md) yalnızca 6 soruluk tek seferlik açılış anketi ve koşullu belge listesi sunar; oturumlar arası PBC takibi, toplantı notu ayrıştırma (gereksinim/karar/aksiyon/açık soru) ve proje hafızası yoktur.

### 3. LLM Ajanları İçin Dosya Tabanlı Hafıza ve Bağlam Mühendisliği
Anthropic'in uzun süreli ajan araştırmaları iki temel risk tanımlar: uzun oturumlarda dikkat dağılması (*context rot*) ve oturum sıfırlanmasında bellek kaybı ([Effective Context Engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents); [Effective Harnesses](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)). Önerilen desenler:
- **Initializer / Worker ayrımı ve devir dosyaları:** İlk oturum proje iskeletini ve yapısal durum dosyasını kurar; sonraki oturumlar ham sohbet yerine özet durum dosyasından devam eder.
- **İndeks-önce ve *just-in-time* erişim:** Tüm klasörü bağlama yüklemek yerine küçük bir indeks okunur, detay dosyalar yalnız gerektiğinde açılır; eski araç çıktıları temizlenir/sıkıştırılır (*compaction*).
- **Claude Code hafızası:** İnsan yazımı `CLAUDE.md` her oturumda yüklenir (kısa tutulmalı, ~200–300 satır altı; kritik kurallar en üstte; göreve özel kurallar `.claude/rules/` altında). AI yazımı `MEMORY.md` oturum başında yalnız ilk **200 satır veya 25 KB** ile yüklenir. Bellek dosyaları yumuşak bağlamdır; kesin engeller hook/betikle zorlanmalıdır ([Claude Code Memory](https://code.claude.com/docs/en/memory)).
- **claude.ai Projects & Cowork:** Projects tek dosya 30 MB sınırıyla çalışır; ücretli planlarda bağlam dolunca otomatik RAG devreye girerek efektif kapasiteyi ~10 kata çıkarır ([Projects](https://support.anthropic.com/en/articles/9513065-what-are-projects); [RAG for Projects](https://support.claude.com/en/articles/9839462-retrieval-augmented-generation-rag-for-projects)). Cowork yerel klasöre doğrudan okuyup yazabilir ve proje bazlı bellek tutar ([Claude Cowork](https://support.claude.com/en/articles/10438312-get-started-with-claude-cowork)). API'deki istemci taraflı `memory_20250818` aracı `/memories` diziniyle 6 dosya komutu (`view/create/str_replace/insert/delete/rename`) sunar ve *path traversal* koruması gerektirir ([Memory Tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool)).
- **Karar Günlüğü (ADR):** Michael Nygard'ın *Başlık / Durum / Bağlam / Karar / Sonuçlar* formatı ([adr.github.io](https://adr.github.io/)) kararları silmeden *Superseded* (geçersiz kılındı) diyerek izlenebilir kılar.

### 4. Çoklu Standart ve Genişleme
ISO'nun Annex SL (resmî güncel adı **Harmonized Structure — HS**) yapısı Madde 4–10'u ortaklaştırır. **IAF MD 11:2023**, entegre yönetim sistemlerinde entegrasyon düzeyini değerlendirir ve gerçek entegrasyonda denetim süresinde **%20'ye kadar indirim** tanır ([IAF Mandatory Documents](https://iaf.nu/en/mandatory-documents/)). Ortak çekirdek kurulmadan yan yana üretilen sistemler "entegre" sayılmaz ([iso-entegre-yonetim-sistemi/SKILL.md](file:///C:/Users/MSI/.agents/skills/iso-entegre-yonetim-sistemi/SKILL.md)).

### 5. Gizlilik ve KVKK
Anthropic **Consumer (Free/Pro/Max)** planlarında proje dosyaları ve sohbetler varsayılan olarak model eğitiminde kullanılır (kapatılmazsa anonimleştirilmiş veriler 5 yıla kadar tutulabilir); **Commercial (Team/Enterprise/API)** planlarda veriler eğitime girmez ve DPA dahildir ([Commercial Terms](https://www.anthropic.com/legal/commercial-terms); [Model Training](https://privacy.claude.com/articles/model-training)).

6698 sayılı KVKK m.9 (7499 sayılı Kanun ve 10.07.2024 Yönetmeliği) gereği bulut/YZ servislerine düzenli kişisel veri yüklemek yurt dışına aktarımdır; sürekli aktarımlarda "açık rıza" geçersizdir. Yeterlilik kararı yoksa KVK Kurulu'nun değiştirilemez **Standart Sözleşme**si imzalanıp **5 iş günü içinde** [KVKK Bildirim Modülü](https://www.kvkk.gov.tr/Icerik/8043/Standart-Sozlesme-Bildirim-Modulu-Hakkinda-Kamuoyu-Duyurusu) üzerinden bildirilmelidir; ticari DPA bunun yerine geçmez. Anthropic'in Türkiye KVKK Standart Sözleşmesi imzalama süreçleri **doğrulanamadı**.

---

## (B) `iso-skills` İçin Somut Öneriler

### Öneri 1 — Standart Müşteri Proje Klasörü ve Dosya Tabanlı Hafıza Şeması | **Öncelik: Y**
- **Ne:** Her müşteri firmayı tek bir standart proje klasöründe yönetmek; hem Claude Code hem Cowork/Projects ile uyumlu, insan ve ajan okunabilir dosya tabanlı hafıza katmanı kurmak `[GÖRÜŞ]`.
- **Neden:** Oturumlar arası unutmayı ve çıktı tutarsızlığını bitirir; aynı proje Claude Code'da başlayıp Cowork'te veya yeni bir sohbette sıfır kayıpla devam eder.
- **Nasıl:** Yeni bir ortak `iso-proje-yonetimi` (Initializer) akışıyla proje başlatıldığında aşağıdaki klasör ağacı otomatik oluşturulur (`05_Denetim_Hazirlik` mevcut K2 kodsuz yol gösterici kuralıyla uyumludur):

```text
<MUSTERI_KODU>_ISO_Projesi/
├── CLAUDE.md                    # Claude Code giriş kuralları (<150 satır) + indeks
├── 00_HAFIZA/
│   ├── PROJE_PROFILI.yaml       # SSOT: unvan, kapsam, lokasyon, şablon, standartlar, roller
│   ├── DURUM.md                 # STATE: aktif faz, tamamlananlar, sıradaki adım (<100 satır)
│   ├── KARAR_GUNLUGU.md         # ADR formatında kapsam/hariç tutma/mimari kararları
│   ├── ACIK_SORULAR.md          # Çelişkiler, eksik bilgiler, müşteri onay bekleyenler
│   ├── PBC_TAKIP.md             # Talep edilen belgeler listesi ve teslim durumları
│   └── DOKUMAN_KUTUGU.xlsx      # SSOT Master List: kod, ad, rev, durum, standart eşlemesi
├── 01_GIRDILER/
│   ├── kurumsal/                # logo.png/svg, sablon.docx, renk/font bilgisi
│   ├── osint/                   # web/EKAP/faaliyet tarama özeti (tarihli, kaynaklı)
│   ├── mevcut_dokumanlar/       # müşteriden gelen ham dokümanlar (salt okunur)
│   └── toplantilar/             # YYYY-AA-GG_<konu>.md ham notlar + çıkarım özetleri
├── 02_BOSLUK_ANALIZI/           # boşluk raporu, başvuru formu çelişki notu
├── 03_YS_DOKUMANLARI/
│   ├── 00_Ortak_EYS/            # Annex SL Madde 4-10 ortak çekirdek
│   ├── 27001_BGYS/              # standarda özgü modüller (Ek A, SoA, risk vb.)
│   └── 22301_ISYS/              # sonradan eklenen standart modülü
├── 04_DENETIM_HAZIRLIK/         # KODSUZ yol göstericiler (madde-kanıt, soru listesi, öz-kontrol)
├── 05_UYGULAMA_TETKIK/          # iç tetkik, YGG, Aşama 1-2 bulgu ve DÖF takibi
└── 06_ARSIV/                    # _rev_gecmisi/, proje kapanış paketi
```

**Çekirdek Hafıza Dosya Şablonları (Zorunlu Alanlar):**
- `PROJE_PROFILI.yaml`: `proje_kodu`, `ticari_unvan`, `nace_sektor`, `lokasyonlar[]`, `calisan_sayisi` (toplam/kapsam), `standartlar[]` (`kod`, `surum`, `hedef_tarih`, `durum`), `kapsam_beyani` (`metin`, `onay_durumu`, `onay_tarihi`), `kurumsal_kimlik` (`logo_yolu`, `sablon_yolu`, `varsayilan_sablon_aktif`), `roller[]` (`unvan`, `sorumluluk`, `gercek_ad_maskeli`), `kodlama_kurali`, `gizlilik_sinifi`.
- `DURUM.md`: `aktif_faz`, `son_guncelleme`, `tamamlanan_kilometre_taslari[]`, `aktif_blokajlar[]`, `sonraki_oturum_ilk_3_adim[]`, `son_oturum_ozeti` (en fazla 10 satır).
- `KARAR_GUNLUGU.md`: `KARAR-NNN | Tarih | Durum (Önerildi/Onaylandı/Geçersiz: KARAR-XXX) | Bağlam | Karar | Etkilenen Dokümanlar | Onaylayan`.
- `ACIK_SORULAR.md`: `ID | Kategori (Kapsam/Teknik/Çelişki/PBC) | Soru | Varsayılan Öneri | Sahip | Durum (Açık/Çözüldü → KARAR-NNN)`.
- `DOKUMAN_KUTUGU.xlsx`: `Doküman Kodu`, `Doküman Adı`, `Tür (Kodlu/Yol Gösterici)`, `Standart Maddeleri`, `Revizyon`, `Yayın Tarihi`, `Dosya Yolu`, `Durum (Planlandı/Taslak/Onaylı/Arşiv)`, `Son Doğrulama`.

### Öneri 2 — Tek Doğruluk Kaynağı (SSOT) ve Çelişki Çözüm Kuralı | **Öncelik: Y**
- **Ne:** Her bilginin yalnız bir ana dosyada tutulması, otomatik güncelleme tetikleyicileri ve kaynak otorite sırası tanımlamak `[GÖRÜŞ]`.
- **Neden:** Mevcut sistemde aynı unvan/periyot farklı dokümanlarda sapıyor; "çalıştırmadan çalıştırmaya kalite değişimi" şikâyetinin kök nedeni SSOT eksikliğidir.
- **Nasıl:**
  - **SSOT Eşlemesi:** Firma/kapsam/unvan/şablon = `PROJE_PROFILI.yaml` (`ys_docx.py` ve `ys_xlsx.py` parametreleri buradan okur); kod/revizyon listesi = `DOKUMAN_KUTUGU.xlsx` (`OKUBENI.md` buradan üretilir); kararlar = `KARAR_GUNLUGU.md`; ilerleme = `DURUM.md`.
  - **Güncelleme Tetikleyicileri:** (1) Toplantı notu eklendiğinde, (2) Onay kapısı geçildiğinde, (3) Doküman üretildiğinde/revize edildiğinde, (4) Oturum kapanırken.
  - **Çelişki Çözüm Hiyerarşisi:** `1. Müşteri yazılı onayı / güncellenmiş başvuru formu` > `2. Onaylı KARAR_GUNLUGU kaydı` > `3. Müşteri ham belgesi (org. şeması, sözleşme)` > `4. OSINT bulgusu` > `5. LLM varsayımı`. Çelişki saptandığında Claude eski bilgiyi sessizce ezmez; `ACIK_SORULAR.md`'ye `[ÇELİŞKİ]` açar ve danışmandan onay ister.

### Öneri 3 — Bağlam Bütçesi ve Oturum Devir Protokolü | **Öncelik: Y**
- **Ne:** Bağlam penceresini şişirmeden sürekli çalışma için 3 katmanlı yükleme kuralı getirmek.
- **Neden:** Anthropic'in *context rot* bulgusu gereği tüm proje dosyalarını sohbete doldurmak doğruluğu düşürür ([Effective Context Engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)).
- **Nasıl:**
  - **Katman 1 (Her oturum başı, <300 satır):** `CLAUDE.md` + `DURUM.md` + `PROJE_PROFILI.yaml` + açık maddeler (`ACIK_SORULAR.md`).
  - **Katman 2 (İhtiyaç anında):** İlgili `KARAR_GUNLUGU.md` kayıtları, `DOKUMAN_KUTUGU.xlsx`, ilgili toplantı özeti.
  - **Katman 3 (Yalnız ilgili adımda/RAG):** Ham müşteri PDF'leri ve üretilmiş `.docx` içerikleri. `claude.ai` Projects'te Katman 1 dosyaları güncel kopya olarak Project Knowledge'da tutulur; büyük ham dosyalar Projects RAG katmanına bırakılır. Oturum sonunda zorunlu "Devir Bloğu" ile `DURUM.md` sıkıştırılır (eski oturum detayları `06_ARSIV/oturum_gunlugu.md`'ye taşınır).

### Öneri 4 — OSINT + PBC + Toplantı Notu Çıkarım Hattı | **Öncelik: Y**
- **Ne:** Mevcut 6 soruluk anketi; OSINT ön-taraması + somut PBC talep listesi + toplantı notu ayrıştırma iş akışına genişletmek `[GÖRÜŞ]`.
- **Neden:** Müşteriye bildiğimiz soruları tekrar sormayı önler; logo/şablon talebini ve toplantı kararlarını sistematik hale getirir.
- **Nasıl:**
  1. Claude önce OSINT taraması yapar (`01_GIRDILER/osint/YYYY-AA-GG_osint.md`), `PROJE_PROFILI.yaml`'ı taslak doldurur ve teyit soruları + **PBC Paketi** (logo, kurumsal şablon, org. şeması, süreç listesi, başvuru formu, mevcut dokümanlar) üretir.
  2. Danışman toplantı notunu `01_GIRDILER/toplantilar/YYYY-AA-GG_konu.md` olarak eklediğinde, Claude metni dört tabloya ayrıştırır: **Profil Değişiklikleri**, **Karar Adayları (ADR)**, **Aksiyonlar (Sahip+Termin)**, **Açık Sorular/Çelişkiler**. Danışman onayladığında ilgili `00_HAFIZA/` dosyaları güncellenir.

### Öneri 5 — Çoklu Standart ve Sonradan Standart Ekleme (Annex SL Modüler Genişleme) | **Öncelik: O**
- **Ne:** Tek standartla başlayan bir projeye sonradan ikinci/üçüncü standart (ör. önce 27001, 6 ay sonra 22301) eklendiğinde mevcut sistemi bozmadan genişletme protokolü tanımlamak `[GÖRÜŞ]`.
- **Neden:** Sıfırdan yeni proje açmak ortak politika/prosedürleri kopyalar, IAF MD 11 entegrasyon puanını ve %20'ye varan denetim süresi avantajını kaybettirir ([IAF MD 11](https://iaf.nu/en/mandatory-documents/)).
- **Nasıl:**
  1. `PROJE_PROFILI.yaml` → `standartlar[]` listesine yeni standart eklenir; yeni kapsam genişlemesi `KARAR_GUNLUGU.md`'ye işlenir.
  2. `03_YS_DOKUMANLARI/00_Ortak_EYS/` altındaki Madde 4–10 dokümanları (El Kitabı, Doküman Kontrol, İç Tetkik, YGG, DÖF) **silinmeden** taranır; yeni standardın ek şartları (ör. 22301 için iş sürekliliği hedefleri, tatbikat) revizyon `Rev.00 → Rev.01` ile eklenir, eski sürüm `06_ARSIV/_rev_gecmisi/` altına alınır.
  3. Yeni standarda özgü dokümanlar ayrı modül klasörüne (`22301_ISYS/`: BIA, RTO/RPO, İş Sürekliliği Planları) yazılır ve tek `DOKUMAN_KUTUGU.xlsx` üzerinden birleştirilir.

### Öneri 6 — KVKK/Gizlilik Kapısı ve Proje Kapanış Arşivi | **Öncelik: Y**
- **Ne:** Bulut YZ kullanımında kişisel veri maskeleme kapısı ve proje sonu arşiv/imha standardı oluşturmak `[GÖRÜŞ]`.
- **Neden:** KVKK m.9 (5 iş günü Standart Sözleşme bildirimi) ihlali ağır idari para cezası doğurur; Consumer planlarda müşteri verisinin eğitime girme riski vardır ([KVKK](https://www.kvkk.gov.tr/Icerik/8043/Standart-Sozlesme-Bildirim-Modulu-Hakkinda-Kamuoyu-Duyurusu); [Model Training](https://privacy.claude.com/articles/model-training)).
- **Nasıl:**
  - **Plan kuralı:** Müşteri işlerinde yalnız Commercial (Team/Enterprise/API) plan; yerel çalışma gerektiren hassas projelerde Claude Code + yerel disk tercih edilir.
  - **PII Maskeleme Kapısı:** Proje klasörüne çalışan TCKN, maaş, kişisel telefon/e-posta, müşteri sözleşme ekleri ham olarak konmaz; tüm dokümanlar unvan + yer tutucu (`[PERSONEL-01]`) ile üretilir. `tutarlilik_tarama.py`'ye basit PII regex uyarısı (11 haneli TCKN, IBAN, kişisel GSM) eklenebilir `[GÖRÜŞ]`.
  - **Kapanış & 3 Yıllık Arşiv:** Sertifika kararından sonra `06_ARSIV/<YIL>_Belgelendirme_Paketi/` dondurulur (salt okunur + şifreli yerel yedek). Gözetim 1–2 ve yeniden belgelendirme için 3 yıllık ISO döngüsü boyunca saklanır; müşteri NDA'sı gereği buluttaki `claude.ai` Project dosyaları kapanışta silinir.

---

### Uçtan Uca Proje Yaşam Döngüsü Akışı (`iso-skills`)

| Adım | Faz | Claude'un Yaptığı | Kullanıcıdan (Danışman/Müşteri) İstenen | Yazılan/Güncellenen Hafıza Dosyası | Onay Kapısı |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | Başlatma & OSINT | Proje klasörünü kurar; OSINT ile unvan, NACE, lokasyon, projeleri tarar; ön-doldurulmuş PBC hazırlar | Firma adı, web sitesi, hedef standart(lar), varsa başvuru formu | `CLAUDE.md`, `PROJE_PROFILI.yaml` (taslak), `osint/`, `PBC_TAKIP.md`, `DURUM.md` | Danışman OSINT özeti ve PBC listesini onaylar |
| **2** | Kickoff & Bilgi Toplama | Kickoff gündemi ve odaklı sorular üretir; gelen logo/şablonu (`sablon_analiz.py`) ve ham belgeleri analiz eder | Logo (`.png`/`.svg`), kurumsal şablon (`.docx`), org. şeması, süreç listesi, kickoff toplantı notu | `01_GIRDILER/kurumsal/`, `toplantilar/`, `PBC_TAKIP.md`, `ACIK_SORULAR.md` | Eksik/kritik PBC maddeleri ve kurumsal şablon tercihi onaylanır |
| **3** | Toplantı Ayrıştırma & Boşluk Analizi | Toplantı notlarından karar/aksiyon/çelişki çıkarır; başvuru formu çelişkisini ve standart boşluklarını raporlar | Çelişki ve açık sorulara müşteri yanıtı | `KARAR_GUNLUGU.md`, `ACIK_SORULAR.md`, `02_BOSLUK_ANALIZI/`, `DURUM.md` | **Kapı 1:** Boşluk raporu ve kapsam sınırları onaylanır |
| **4** | Mimari & Plan Taslağı | Tek ekranlık üretim planı sunar: kesin kapsam beyanı, kodlama kuralı, SoA hariç tutmaları, doküman listesi | Kapsam beyanı ve hariç tutmalar için yazılı teyit | `PROJE_PROFILI.yaml` (kapsam kilitli), `KARAR_GUNLUGU.md`, `DOKUMAN_KUTUGU.xlsx` (Planlandı) | **Kapı 2 (Zorunlu):** Üretim öncesi kapsam & plan onayı |
| **5** | Kontrollü Üretim | `PROJE_PROFILI.yaml`'dan beslenerek `ys_docx.py`/`ys_xlsx.py` ile sırayla ortak çekirdek + standart modüllerini üretir | Kritik ara çıktılarda (Risk/SoA/BIA) işletme doğrulaması | `03_YS_DOKUMANLARI/`, `DOKUMAN_KUTUGU.xlsx` (Taslak), `DURUM.md` | **Kapı 3:** Risk/SoA ve doküman taslakları onaylanır |
| **6** | Öz Denetim & Kalite Kapısı | `tutarlilik_tarama.py`, K1 Türkçe harf, PII taraması ve kodsuz denetim yol göstericilerini (`04_DENETIM_HAZIRLIK/`) üretir | `[DOLDURULACAK]` alanların ve örnek kayıtların gerçek veriye çevrilmesi | `04_DENETIM_HAZIRLIK/`, `DOKUMAN_KUTUGU.xlsx` (Onaylı), `DURUM.md` | **Kapı 4:** Yayın öncesi öz-kontrol geçer |
| **7** | Uygulama, İç Tetkik & YGG | İç tetkik programı/soru listesi, DÖF takibi ve YGG girdi/tutanak taslağını proje hafızasına göre üretir | Saha uygulama kayıtları, iç tetkik bulguları, YGG kararları | `05_UYGULAMA_TETKIK/`, `KARAR_GUNLUGU.md`, `DURUM.md` | **Kapı 5:** Dış tetkike hazır (YGG) onayı |
| **8** | Aşama 1–2 Dış Tetkik & DÖF | Aşama 1 endişe alanları ve Aşama 2 uygunsuzlukları için kök neden/DÖF ve ilgili doküman revizyonlarını (`Rev.01`) üretir | Belgelendirme kuruluşu tetkik raporları | `05_UYGULAMA_TETKIK/`, `DOKUMAN_KUTUGU.xlsx`, `06_ARSIV/_rev_gecmisi/` | **Kapı 6:** Belgelendirme kararı kayda alınır |
| **9** | Gözetim, Yeni Standart & Arşiv | Yıllık gözetim hatırlatma/güncelleme yapar; yeni standartta Annex SL genişleme modunu çalıştırır; kapanışta arşivi dondurur | Gözetim değişiklik bildirimi, yeni standart talebi, bulut temizleme onayı | `PROJE_PROFILI.yaml`, `06_ARSIV/`, `DURUM.md` | Bulut temizliği ve 3 yıllık arşiv devri onaylanır |

---

## (C) Riskler ve Yapılmaması Gerekenler

1. **Hafıza Şişkinliği (*Context Rot*):** Ham toplantı dökümlerini, 50 sayfalık eski prosedürleri veya tüm geçmiş sohbetleri `CLAUDE.md`/`DURUM.md` içine yığmak dikkat kalitesini bozar. Kural: `CLAUDE.md` <150 satır, `DURUM.md` <100 satır.
2. **Çift Gerçeklik (SSOT İhlali):** Kapsam beyanını veya unvanları `OKUBENI.md`, `PROJE_PROFILI.yaml` ve Word dosyalarında ayrı ayrı elle değiştirmek tutarsızlık üretir. Tüm metaveri `PROJE_PROFILI.yaml` ve `DOKUMAN_KUTUGU.xlsx`'ten türetilmelidir `[GÖRÜŞ]`.
3. **Yumuşak Kurallara Aşırı Güven:** `CLAUDE.md` veya `SKILL.md` yönergeleri kesin kural uygulaması değildir ([Claude Code Memory](https://code.claude.com/docs/en/memory)). Kod tutarlılığı, Türkçe büyük/küçük harf, PII sızıntısı ve eksik revizyon kontrolleri deterministik Python betikleriyle doğrulanmalıdır.
4. **KVKK ve Consumer Plan İhlali:** Çalışan kimlik/sağlık/maaş kayıtlarını veya müşteri sözleşmelerini maskelemeden Consumer `claude.ai` hesabına ya da KVKK m.9 uygun güvencesi olmayan buluta yüklemek hem hukuki ihlal hem eğitim verisi sızıntısı riskidir.
5. **Onaysız Varsayımın Gerçek Kayıt Gibi Dondurulması:** LLM'in ürettiği örnek risk/varlık satırlarının müşteri teyidi olmadan "uygulanan sistem" diye teslim edilmesi Aşama 2'de "yaşamayan sistem" majör uygunsuzluğuna yol açar.
6. **Sonradan Eklenen Standartta Eski Sistemi Ezmek:** Mevcut kodlu dokümanları silmek veya sıfırdan paralel prosedürler açmak doküman kontrol ihlali ve IAF MD 11 entegrasyon kaybı doğurur.

---

## (D) Kaynaklar

- Anthropic Engineering — *Effective context engineering for AI agents*: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- Anthropic Engineering — *Effective harnesses for long-running agents*: https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
- Claude Code Docs — *Manage Claude's memory (`CLAUDE.md` & Auto Memory)*: https://code.claude.com/docs/en/memory
- Claude Platform Docs — *Memory tool (`memory_20250818`)*: https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool
- Claude Help Center — *What are Projects*: https://support.anthropic.com/en/articles/9513065-what-are-projects
- Claude Help Center — *Retrieval augmented generation (RAG) for projects*: https://support.claude.com/en/articles/9839462-retrieval-augmented-generation-rag-for-projects
- Claude Help Center — *Get started with Claude Cowork*: https://support.claude.com/en/articles/10438312-get-started-with-claude-cowork
- Anthropic Legal & Privacy — *Commercial Terms*: https://www.anthropic.com/legal/commercial-terms | *Model Training*: https://privacy.claude.com/articles/model-training
- ISO — *ISO/IEC 17021-1:2015*: https://www.iso.org/standard/61651.html
- IAF — *Mandatory Documents (IAF MD 11:2023)*: https://iaf.nu/en/mandatory-documents/
- KVKK — *Standart Sözleşme Bildirim Modülü Kamuoyu Duyurusu*: https://www.kvkk.gov.tr/Icerik/8043/Standart-Sozlesme-Bildirim-Modulu-Hakkinda-Kamuoyu-Duyurusu
- Architecture Decision Records (ADR — M. Nygard): https://adr.github.io/
- Mevcut `iso-skills` incelemesi: [gorusme-rehberi.md](file:///C:/Users/MSI/.agents/skills/iso-27001-dokuman-seti/references/gorusme-rehberi.md), [iso-entegre-yonetim-sistemi/SKILL.md](file:///C:/Users/MSI/.agents/skills/iso-entegre-yonetim-sistemi/SKILL.md)
