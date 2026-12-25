# iso-skills v3 — Tasarım

Tarih: 2026-12-05 · Durum: Onaylandı (2026-12-05) · Girdi: araştırma kurulu raporları (6 uzman + eleştirmen, Gemini 4 / agy), danışmanla yapılan görüşme.

## 1. Niyet ve neden

Danışman (aynı zamanda baş tetkikçi) bu skill'lerle müşteri firmalara belgelendirme denetiminden geçecek Türkçe yönetim sistemi doküman setleri üretiyor. Sorunlar:

1. **Çıktı kalitesi çalıştırmadan çalıştırmaya değişiyor.**
2. Her standart ve her çalıştırma farklı görünümde doküman üretiyor; **tek, ideal bir şablon** yok.
3. Firma araştırılmadan, logo istenmeden, toplantı notları sisteme girmeden üretim yapılabiliyor.
4. Oturumlar arası **hafıza yok**; her oturum firmayı yeniden yorumluyor.
5. Yeni standartlar (9001:2026, 14001:2026, 50001 …) eklenecek; mevcut yapı kopyala-yapıştırla büyüyor.
6. Bugün Claude ile başlanan proje **yarın agy (Gemini) veya Copilot ile devam edebilmeli**.

**Derinlik tanımı (danışman kararı):** Derinlik sayfa/paragraf sayısıyla değil **firmaya özgüllükle** ölçülür. Firma adı çıkarıldığında başka firmaya da uyacak metin "jenerik" sayılır ve kalite kapısından geçemez.

## 2. Teşhis (kurul bulguları, doğrulanmış)

| # | Kök neden | Kanıt |
|---|---|---|
| T1 | Üç ayrı kopya: GitHub v2.0.0 (= `~/.claude/skills`), `~/.agents/skills` (2026-10-03, eski; agy bunu okuyor), claude.ai kopyası (bilinmiyor) | `diff` sonuçları |
| T2 | Eski kopyada çelişen talimat: "60–90 paragraf el kitabı, DÖF/değişiklik kayıtlarını dolu üret" ↔ "gerçekleşmemiş faaliyet kaydı üretilemez" | `~/.agents/skills/iso-27001-dokuman-seti/SKILL.md` başı |
| T3 | Word içeriğinde serbestlik çok yüksek: motor yalnız kabuk veriyor, bölüm iskeleti ve derinlik modele kalmış | `ys_docx.py`, SKILL.md adım 3 |
| T4 | Yumuşak kapılar: "kapat **veya** gerekçesiyle listele"; öz-denetim üretimi yapan aynı bağlamda | SKILL.md adım 4 |
| T5 | Motor hataları: sayfa US Letter (A4 değil); antet 17 cm (kullanılabilir 16,5); kapakta antet+altbilgi çakışması; `cell.height` geçersiz API (imza kutusu yüksekliği yok sayılıyor); `tblHeader`/`cantSplit` yok; `w:lang=tr-TR` yok; TOC kendini listeliyor; firma şablonu verilince `YS *` stilleri sabit lacivert/Calibri basıyor; `modern`/`klasik` iki antet iki görsel dil | Doküman mimarı raporu, `ys_docx.py` |
| T6 | Proje hafızası yok | — |

## 3. Hedefler, hedef olmayanlar, anti-hedefler

**Hedefler**
- H1 Aynı girdiyle iki çalıştırma aynı doküman listesini, aynı kodları, aynı bölüm iskeletini ve aynı görünümü üretir; farklar yalnız anlatı metninin ifadesindedir.
- H2 Tek ideal şablon (kabuk + doküman türü iskeleti) tüm standartlarda; firma şablonu verilmedikçe o.
- H3 Üretimden önce: pasif OSINT → logo/belge talebi → teyit → toplantı notları → kapsam/plan onayı.
- H4 Her firma bir proje klasörü; hafıza dosyalarda; herhangi bir ajan (Claude Code, claude.ai/Cowork, agy, Copilot CLI) kaldığı yerden devam eder.
- H5 Yeni standart eklemek kopyalama değil, veri paketi doldurma işi olur (Faz 3).

**Hedef olmayanlar**
- Belgelendirme sonrası doküman yönetim sistemi (QDMS benzeri) kurmak.
- Tüm standartları ve dış çerçeveleri (NIST, AI Act) kapsayan dev çapraz eşleme tablosu. Yalnız Annex SL ortak maddeleri ve birlikte satılan çiftler (9001-14001-45001, 27001-27701-42001).
- Her commit'te model tabanlı tam set testi (pahalı; tek kişilik bakım için sürdürülemez).

**Anti-hedefler (teknik olarak çalışsa bile başarısızlık sayılır)**
- Gerçekleşmemiş faaliyetin kaydı (iç tetkik, YGG, DÖF, eğitim, tatbikat) dolu üretilir.
- OSINT bulgusu firma teyidi olmadan olgu gibi dokümana girer.
- Çalışanlar hakkında kişisel veri toplanır ya da aktif tarama (port/zafiyet) yapılır.
- Tek ideal şablon "tek tip içerik"e dönüşür (denetçi "kopyala-yapıştır seti" der).
- Danışmanlık proje hafızası tetkik raporu skill'ine sızar (ISO/IEC 17021-1 tarafsızlık).
- Skill'ler tek bir ajana (Claude'a) bağımlı hale gelir.

## 4. Kısıtlar

- **Platform bağımsızlığı:** Skill'ler açık Agent Skills formatında (SKILL.md + references/ + scripts/) kalır. SKILL.md metinleri araç adı değil yetenek tarifi kullanır ("web arama aracın varsa", "alt ajan çalıştırabiliyorsan"). Her ajana özgü fark tek bir "Çalışma ortamı" tablosunda durur. Deterministik işler Python betiklerindedir (her ajan çalıştırabilir).
- claude.ai'de skill'ler birbirinin dosyasını okuyamaz → ortak motor ve ortak referanslar her skill'e kopyalanır (bugünkü `senkron.py` yaklaşımı sürer). Zip başına ≤200 dosya.
- claude.ai web'de alt ajan ve yerel klasör yazımı garanti değil → bağımsız denetim için yedek yol gerekir (bkz. 6.6).
- Claude Code'da skill açıklaması ≤1536 karakter, toplam katalog bütçesi sınırlı → açıklamalar kısa tutulur.
- ISO metni telifli → referanslarda madde numarası + kendi cümlemizle özet; birebir paragraf yok.
- KVKK: müşterinin ham belgeleri buluta gitmeden önce yerelde kişisel veri maskelenebilmeli.
- Bağımlılık: Python 3 + `python-docx` + `openpyxl`. Yeni bağımlılık eklenmez (YAML yerine JSON).
- Tek kişilik bakım: her ek altyapı bakım yüküyle tartılır.

## 5. Yaklaşımlar

| | Yaklaşım | Artı | Eksi |
|---|---|---|---|
| A | Mevcut 8 skill'i yerinde güçlendirmek | Hızlı, düşük risk | Her yeni standartla kural kopyası ve bakım borcu büyür |
| B | Doğrudan platform: `_ortak` çekirdek + `paketler/<std>` + build; Claude Code'da tek giriş skill'i | Uzun vadede en temiz | Ölçüm temeli olmadan büyük yeniden yazım, gerileme riski |
| **C (seçildi)** | **Aşamalı**: Faz 1 stabilizasyon ve ölçüm → Faz 2 proje katmanı → Faz 3 paket mimarisi (9001:2026 eklenirken) | Her faz tek başına değer üretir; büyük taşıma ölçüm temeli kurulduktan sonra | Toplamda B'den biraz uzun |

Danışman C'yi seçti. Ek şart: platform bağımsızlığı.

## 6. Tasarım

### 6.1 Tek kaynak ve kurulum (Faz 1 — T1'i kapatır)
- Tek gerçek kaynak GitHub reposu. Yerel kopyalar elle düzenlenmez.
- `kurulum.py` (repo kökü): skill'leri seçilen hedeflere kopyalar/günceller ve sürüm damgası (`.iso-skills-surum`) bırakır. Hedefler: `~/.claude/skills` (Claude Code kullanıcı skill'leri), `~/.agents/skills` (agy ve ortak ajan dizini), Copilot CLI skill dizini. `--kontrol` bayrağı yerel kopyaların repo sürümünden sapıp sapmadığını raporlar.
- claude.ai için Release zip'leri (mevcut `yayin.yml`) sürer; `DEGISIKLIKLER.md` her sürümde "claude.ai'ye yükle" hatırlatması taşır.
- Eski `~/.agents/skills` kopyasındaki çelişkili blok (T2) yeni sürümle ezilir; danışmanın niyeti (derinlik, firma araştırması) 6.4 ve 6.7'de doğru biçimde yaşar.

### 6.2 Tek ideal şablon — `ys_docx.py` v3 (Faz 1 — T5'i kapatır)
**Kabuk (tüm standartlarda aynı):**
- A4, kenarlar sol 2,2 / sağ 2,0 / üst 2,5 / alt 2,0 cm → tek kullanılabilir genişlik 16,8 cm; tüm tablolar bu sabite göre.
- Tek antet (iki antet türü kalkar): logo | doküman adı | kod, yürürlük tarihi, revizyon no/tarihi, gizlilik. Logo en-boy oranı korunarak kutuya sığdırılır, alternatif metin yazılır.
- Altbilgi: gizlilik + "Basılı kopya kontrolsüzdür" + Sayfa X / Y.
- `w:lang=tr-TR`, belge özellikleri (core properties) dolu, başlık stilleri gerçek Heading 1–3 (otomatik içindekiler ve PDF erişilebilirliği için), tablo başlık satırı tekrarı ve satır bölünme koruması, `updateFields`.
- Font: Calibri; LibreOffice/Linux ile PDF üretiminde metrik eşdeğer Carlito ikamesi (betik tarafında).
- Onay bloğu tek yerde (profil belirler). Sahip ve onaylayanlar **rol/unvan** olarak yazılır.

**Doküman türü profilleri** (şablon iskeleti; yalnız yapıyı sabitler, içeriği değil):

| Tür (kod) | Profil | Zorunlu bölümler | Olmayacaklar |
|---|---|---|---|
| Politika (PL) | tek_sayfa | Amaç ve kapsam · Taahhütler · Sorumluluklar ve gözden geçirme | Kapak, içindekiler, tanımlar tablosu |
| El kitabı / Kapsam (EK) | kapakli | Kuruluş ve bağlam (iklim dahil) · Kapsam ve hariç tutmalar · Süreç etkileşimi · Madde–doküman matrisi · İlgili dokümanlar | Prosedür metni tekrarı |
| Prosedür (PR) | kapakli (≤3 sayfa ise içindekiler yok) | Amaç · Kapsam · Tanımlar · Roller (RACI) · Uygulama · Kayıtlar ve saklama · İlgili dokümanlar | Standart metnini aktarmak |
| Plan (PN) | kapakli | Amaç ve kapsam · Roller · Takvim/senaryo · Kaynaklar · İzleme ve güncelleme · İlgili kayıtlar | Teorik anlatı |
| Talimat (TL) | saha | Amaç · Ön koşullar/KKD · Adımlar · Acil/hata durumu · İlgili form | Kapak, içindekiler |
| Form (FR) | saha | Kayıt üst bilgisi · Veri alanları · Sonuç ve onay | Amaç/kapsam bölümleri |
| Liste/Envanter (LS) | xlsx | Üst bilgi şeridi (kod, rev, sahip, gizlilik, saklama) + ana tablo | Serbest metin |
| Yol gösterici | yol_gosterici (kodsuz) | Amaç + kontrol listesi | Kod, onay; "yönetim sistemi dokümanı değildir" notu zorunlu |

> Değişiklik (2026-12-06, R26): `Tanımlar` prosedürlerde zorunlu — v3 ölçümünde isteğe bağlılık başlık tutarlılığını 0,5'e düşürdü.

**Kimlik metaverisi** genişler: `durum` (Taslak/Yürürlükte/İptal), `sahip_rol`, `gozden_gecirme` (ör. Yıllık), `erisim_grubu`, `saklama_suresi` (form/kayıt), `standart_maddeleri`.

**Kodlama:** `[SİSTEM]-[TÜR]-[NO]`. Ortak Annex SL dokümanları tek standartlı kurulumda bile `YS-` ön ekiyle başlar; ikinci standart eklendiğinde yeniden kodlama gerekmez. Standarda özgüler: BGYS, HYYS, İSYS, KVYS, YZYS, İSGYS, (Faz 3: KYS, ÇYS, EnYS). Türler: PL, EK, PR, PN, TL, FR, LS.

**Firma şablonu iki mod:**
- `karma` (varsayılan, şablon verildiğinde): görsel kimlik (renk, font, antet düzeni, logo) firmadan; bölüm iskeleti ve 7.5 metaverisi ideal şablondan. Şablonun anteninde `{{DOK_KOD}}` gibi yer tutucu varsa doldurulur; yoksa antet korunur ve kontrol tablosu eklenir; antette eski firma metni varsa kullanıcı uyarılır.
- `birebir`: firma kendi doküman kontrol sistemini (QDMS vb.) işletiyorsa şablon hiç değiştirilmez; yalnız içerik yazılır. Mod proje profilinde kayıtlıdır.

### 6.3 Karma ara temsil — içerik önce doğrulanır, sonra basılır (Faz 1 — T3)
- Her kodlu doküman iki parçadan oluşur: **sözleşme** (JSON: kimlik, profil, roller/RACI, KPI/periyotlar, risk–kontrol bağları, kayıt listesi, ilgili dokümanlar) + **gövde** (Markdown; bölüm başlıkları profilin zorunlu başlıklarıyla birebir).
- `_ortak/schemas/` altında tür başına JSON Schema; `_ortak/scripts/belge_dogrula.py` sözleşmeyi ve gövdedeki başlık sırasını denetler. Doğrulama geçmeden `ys_docx.py` .docx basmaz (`render.py` girişi).
- Tablolar ve sayısal alanlar JSON'da kilitlidir; anlatı Markdown'da serbesttir (Türkçe kalitesi korunur).
- Örnek: `03_YS_DOKUMANLARI/_kaynak/BGYS-PR-03.json` + `BGYS-PR-03.md` → `BGYS-PR-03.docx`. Kaynaklar projede kalır; revizyon kaynak üzerinden yapılır.

### 6.4 Firmaya özgüllük ve ölçek (Faz 1)
- **Ölçek kademeleri:** Mikro (<20), KOBİ (20–100), Kurumsal/Regüle (100+ veya BDDK/EPDK/BTK lisanslı, kritik altyapı, çok tehlikeli sınıf). Mevcut ikili `tam/--sade` bunun yerini alır.
- `dokuman-listesi.md` tablolarında bayrak: **Z** (standart zorunlu), **M** (mevzuat zorunlu: 6331, KVKK, BDDK…), **İ** (iyi uygulama). Mikro'da İ'ler birleştirilir ya da üretilmez. Kalan her doküman tam özgüllükle yazılır.
- **Özgüllük kuralı:** Her anlatı bölümü proje profilinden en az bir somut öğeye (birim, sistem/araç, lokasyon, mevzuat, toplantı kararı, sayısal eşik) dayanır. Doğrulayıcı bunu "profil sözlüğü eşleşmesi" ile sayar; eşleşmesiz bölüm bloker değil uyarıdır, bağımsız denetimde "jenerik" puanı düşürür.
- **Kayıtlar:** Formlar boş ama firmaya göre kurgulanmış. Örnek satır yalnız `[ÖRNEK]` etiketiyle. Envanterler (bağlam, ilgili taraflar, risk, varlık, yasal şartlar) teyitli profil verisiyle dolu; teyitsiz satırlar `[TEYİT GEREKLİ]`.

### 6.5 Sert kapılar (Faz 1 — T4)
Her doküman seti skill'inde dört kapı; kapı geçilmeden sonraki adıma geçilmez:
- **K-1 Girdi:** Proje profili var; logo var ya da kullanıcı "logo yok" dedi; OSINT raporu var ya da kullanıcı atladı (kayıtlı).
- **K-2 Plan:** Kapsam beyanı + doküman listesi + kodlar kullanıcı tarafından onaylandı (onay profilde tarihli).
- **K-3 Sözleşme:** Tüm doküman sözleşmeleri şema doğrulamasından geçti.
- **K-4 Teslim:** `tutarlilik_tarama.py` bloker sayısı 0 **ve** bağımsız denetim geçti.

`tutarlilik_tarama.py` çıkışı ikiye ayrılır: **Bloker** (çıkış kodu 2; kırık çapraz referans, kapsam metni sapması, ölçülemez ifade, eski sürüm/mülga mevzuat atfı, etiketsiz geçmiş tarihli dolu kayıt, Excel formül hatası, açık `[TEYİT GEREKLİ: OSINT]`, gerçek kişi verisi kalıbı: TCKN/IBAN/kişisel GSM) ve **Kullanıcı boşluğu** (çıkış 0 + rapor; `[DOLDURULACAK]` sayısı). "Gerekçeyle listele" kaçışı kalkar.
SKILL.md'lere Superpowers tarzı kısa "Bunu düşünüyorsan dur" tablosu eklenir — yalnız baseline testinde gözlenen gerçek kaçış bahaneleri için (uydurma tablo yazılmaz).

### 6.6 Bağımsız denetim (Faz 1)
- Ortam alt ajan destekliyorsa (Claude Code, Copilot CLI, agy): taze bağlamda **denetçi** alt ajanı iki aşamada çalışır: (1) şartname uyumu (kapsam, zorunlu doküman, madde izlenebilirliği), (2) rubrik.
- Desteklemiyorsa (claude.ai web): üretim oturumu `DENETIM_ISTEGI.md` paketi hazırlar; kullanıcı yeni bir oturumda "denetle" der; skill o modda yalnız denetçi rolüyle çalışır.
- **Rubrik** ikili (Evet/Hayır) maddelerden oluşur, Likert yok: madde izlenebilirliği, firma özgüllüğü, iç tutarlılık, ölçülebilirlik/terim, uygulanabilirlik/ölçek, dürüstlük (uydurma yok). Herhangi bir "sert ret" maddesi (sahte kayıt, kapsam uyuşmazlığı, Madde 4–10 hariç tutma) → teslim yok.
- Kurulun 15 maddelik kabul kriteri `denetim-oz-kontrol.md`'ye işlenir.

### 6.7 Proje katmanı — `iso-proje` skill'i (Faz 2)
Yeni bir skill; doküman seti skill'leri onu "kurulum/hafıza" adımı olarak kullanır (claude.ai'de dosya paylaşımı olmadığı için hafıza okuma/yazma betiği her skill'e de senkronlanır).

**Proje klasörü:**
```
<FIRMA_KODU>_ISO/
├── AGENTS.md            # her ajanın giriş noktası: proje nedir, hafıza nerede, kurallar (<120 satır)
├── CLAUDE.md            # yalnız "@AGENTS.md" (Claude Code içe aktarır)
├── GEMINI.md            # yalnız AGENTS.md'ye yönlendirme (agy)
├── 00_HAFIZA/
│   ├── proje_profili.json   # TEK DOĞRU KAYNAK
│   ├── DURUM.md             # proje_profili.json'dan üretilir (elle düzenlenmez)
│   └── DOKUMAN_KUTUGU.xlsx  # proje_profili.json'dan üretilir
├── 01_GIRDILER/ kurumsal/ (logo, şablon) · osint/ · toplantilar/ · mevcut_dokumanlar/
├── 02_BOSLUK_ANALIZI/
├── 03_YS_DOKUMANLARI/ _kaynak/ (JSON+MD) · YS/ · <standart>/
├── 04_DENETIM_HAZIRLIK/  # kodsuz yol göstericiler
└── 06_ARSIV/
```
**`proje_profili.json`** alanları: firma (unvan, kısa ad, NACE, tehlike sınıfı, çalışan sayısı, lokasyonlar, ölçek kademesi), standartlar[] (kod, sürüm, durum, hedef tarih), kapsam (metin, onay tarihi), kurumsal_kimlik (logo, şablon, şablon_modu), roller[] (unvan, sorumluluk — kişi adı yok), sistemler[] (ERP, bulut, bilet sistemi …), kararlar[] (no, tarih, karar, kaynak, etkilenen dokümanlar), acik_sorular[] (no, soru, öneri, durum), pbc[] (talep edilen belge, durum), osint_bulgulari[] (iddia, kaynak URL, tarih, güven derecesi, teyit durumu), dokumanlar[] (kod, ad, tür, rev, durum), faz, son_oturum_ozeti, sonraki_adimlar[].
`_ortak/scripts/hafiza.py`: oku / doğrula / güncelle / `DURUM.md` ve kütük üret / oturum sonu devir özeti. Ajanlar JSON'u elle değil bu betikle günceller.

**Çelişki önceliği:** müşteri yazılı onayı > profildeki onaylı karar > müşteri belgesi > OSINT > model varsayımı. Çelişki sessizce ezilmez; `acik_sorular`'a `[ÇELİŞKİ]` olarak açılır.

**Akış:**
1. **Başlat:** firma adı, web sitesi, hedef standart(lar) → klasör ve boş profil.
2. **Pasif OSINT** (`_ortak/references/osint-protokolu.md`): Katman 1 (doğrudan okunabilen: firma sitesi, KVKK aydınlatma metni, Resmî Gazete, KAP, sertifika veritabanları, crt.sh/DNS kayıtları) → Katman 2 (arama indeksi üzerinden: EKAP, kurul kararları, haberler) → Katman 3 (giriş gerektiren: Ticaret Sicil Gazetesi, MERSİS, SGK tehlike sınıfı, VERBİS → firmadan istenir). Her bulgu: kaynak URL, tarih, güven derecesi (Admiralty ölçeği). Kişi verisi toplanmaz; aktif tarama yapılmaz; CAPTCHA aşılmaz. Çıktı: `01_GIRDILER/osint/OSINT_RAPORU.md` + profile `osint_bulgulari`.
3. **Belge talebi ve teyit:** tek mesajda — logo (zorunlu soru), kurumsal şablon, organizasyon şeması, süreç listesi, belgelendirme başvuru formu, mevcut dokümanlar + OSINT'ten ön doldurulmuş teyit soruları ("Sitenizde X ve Y lokasyonu görünüyor; ikisi de kapsamda mı?"). Görüşme rehberi sıfırdan soru sormak yerine teyit ve keskinleştirme yapar.
4. **Toplantı notları:** `01_GIRDILER/toplantilar/YYYY-AA-GG_konu.md` eklendiğinde dört tabloya ayrıştırılır: profil değişiklikleri / karar adayları / aksiyonlar / çelişkiler. Kullanıcı onaylayınca profile yazılır. Notta uygunsuzluk itirafı varsa ("iç tetkiki kalite müdürü kendi birimine yapıyor") dokümana aynen yazılmaz, danışman uyarılır.
5. **Doküman yapısı önerisi:** profil + ölçek + Z/M/İ bayrakları → doküman listesi ve kodlar → K-2 onayı.
6. Üretim (6.3) → denetim (6.6) → teslim + `OKUBENI.md` (firmanın üretmesi gereken gerçek kayıtlar ve takvim).

**Modlar:** tam proje · `tek-dokuman` (proje profili varsa onu kullanır, yoksa minimum soru) · `brownfield` (mevcut dokümanları ezmeden boşluk analizi ve revizyon; 2015→2026 gibi geçişler) · `standart-ekle` (mevcut projeye ikinci standart: ortak YS- dokümanları revizyonla genişler).

**KVKK:** `_ortak/scripts/maskele.py` — müşteri belgeleri buluta yüklenmeden önce yerelde TCKN, IBAN, kişisel telefon/e-posta ve ad-soyad kalıplarını yer tutucuya çevirir (`[PERSONEL-01]`). Skill, ham belge yüklenmeden önce bunu önerir. Profilde kişi adı tutulmaz.

**Tarafsızlık duvarı:** `iso-tetkik-raporu-ghostwriter` bir proje klasöründe `00_HAFIZA/proje_profili.json` görürse durur ve uyarır: "Bu firmaya danışmanlık kaydı var; ISO/IEC 17021-1 gereği bu firmayı denetleyemezsiniz."

### 6.8 Platform bağımsızlık katmanı (Faz 1–2)
- Proje girişi `AGENTS.md`; `CLAUDE.md` ve `GEMINI.md` yalnız yönlendirir.
- SKILL.md'lerde "Çalışma ortamı" tablosu: Claude Code · claude.ai/Cowork · agy · Copilot CLI satırları (web araması, alt ajan, dosya yazma, betik çalıştırma için ne kullanılır / yoksa yedek yol).
- Hafıza ve kalite kapıları tamamen dosya + Python; hiçbir kapı tek bir ajanın özelliğine dayanmaz.
- Kabul: aynı proje klasöründe Claude Code ile başlanan bir proje, agy ile açıldığında `AGENTS.md` → `hafiza.py oku` ile doğru fazdan devam eder (Faz 2 kabul testi).

### 6.9 Kalite ölçümü ve test (Faz 1'den itibaren)
- **Deterministik (her push, CI, ücretsiz):** motor birim testleri (A4, genişlik, stiller, dil, logo sığdırma), şema testleri, `belge_dogrula.py` ve `tutarlilik_tarama.py` için altın fikstürler (bilerek bozulmuş dokümanlar bloker yakalanmalı), kayıt üreteçleri duman testi, SKILL.md linti (uzunluk, açıklama ≤1024 karakter, kırık referans), kopya sapma kontrolü.
- **Model tabanlı (yalnız motor/şablon/SKILL.md değişince, elle tetiklenir):** `evals/` altında sahte firma profilleri (Mikro SaaS, regüle fintech, mevcut 9001'li üretim firması, baskı senaryosu: "acil, onaysız tek seferde tüm set"). Aynı senaryo 3 kez koşulur; doküman listesi/kod/iskelet aynılığı (H1) ve bloker sayısı ölçülür. agy ile çalıştırılabilir (platform bağımsızlığını da test eder).
- **Superpowers writing-skills döngüsü:** her SKILL.md değişikliğinden önce baseline (değişiklik olmadan) baskı senaryosu; ajan kaçış bahaneleri kelimesi kelimesine kaydedilir; kural yalnız gözlenen bahaneyi kapatacak şekilde yazılır; sonra tekrar test.

### 6.10 Faz 3 — paket mimarisi (9001:2026 ile)
- `_ortak/` (çekirdek, motor, ortak referanslar) + `paketler/<std>/` (manifest.json, maddeler.json, dokuman_katalogu.json, kontroller.json, gorusme_ve_sektor.md, kayitlar_<std>.py, gecis_farklari.json) + `araclar/build.py` (skill'leri paketlerden derler; claude.ai için kendi kendine yeten zip'ler).
- Telif güvenli alanlar: `baslik_tr`, `ozgun_ozet`, `kanit_beklentisi`; uzun alıntı CI'da reddedilir.
- Sıra: 9001:2026 (2015→2026 geçiş dahil) → 14001:2026 → 50001. Ayrıca 37001:2025 geçişi 28.02.2027'de bittiği için talep olursa öne alınabilir.
- Mevcut 6 standart pakete taşınır; dağıtım şekli (Claude Code'da tek giriş skill'i mi, ayrı skill'ler mi) Faz 3 başında Faz 1–2 ölçümleriyle kararlaştırılır.

## 7. Fazlar ve kabul kriterleri

| Faz | Kapsam | Kabul |
|---|---|---|
| 1 | 6.1, 6.2, 6.3, 6.4, 6.5, 6.6, 6.9; mevcut 6 doküman seti skill'i + entegre skill güncellenir; v3.0.0 | Baseline'a göre: P1–P4 senaryolarında 3 koşumda doküman listesi/kod/iskelet aynı; bloker 0; motor testleri yeşil; `kurulum.py --kontrol` sapma 0 |
| 2 | 6.7, 6.8; `iso-proje` skill'i, `hafiza.py`, `maskele.py`, OSINT protokolü; tetkik skill'ine tarafsızlık duvarı; v3.1.0 | Uçtan uca örnek proje (kurgusal firma) Claude Code'da başlar, agy'de devam eder; OSINT raporu kaynaklı ve güven dereceli; logo talep edilir; toplantı notu profile işlenir |
| 3 | 6.10; paket mimarisi + 9001:2026; v4.0.0 | Yeni standart yalnız paket doldurarak eklenir; build çıktısı claude.ai limitlerine uyar |

### 7.1 Faz 1'den Faz 2'ye devreden işler (2026-12-07, v3.0.0 sonrası)

Faz 1, R17 bütçe kararıyla daraltılmış ölçüm matrisinde kabul edildi (`evals/sonuclar/v3/ozet.md`). Aşağıdakiler Faz 2'nin **ilk işleri** olarak, `iso-proje` çalışmasından önce ele alınır:

1. **v3 ölçümünü düzeltmelerle tekrarla:** v3 ölçümü son inceleme düzeltmelerinden (W1/W2: tek kod dilbilgisi, logo fail-closed, K-2 kapsam, okunamayan dosya blokeri, `Tanımlar` zorunlu, kod yeniden adlandırmaları) **önce** alındı. 27001 P1 ×2, 27001 P4 ×1, 45001 P5 ×1 yeniden koşulur (`kos.py --limit-bekle`). Kabul Faz 1 ile aynı.
2. **Ölçüm matrisini tamamla:** P2/P3 senaryoları (v3 şemasına güncellendi) ve 27001 dışındaki skill'ler için en az birer senaryo; mümkünse 3 koşum (Faz 1 kabulündeki asıl hedef).
3. **Değerlendirme yalıtımı:** ölçüm ajanı geçici çalışma klasörü dışına (ör. `Temp/iso_eval_araclar`) yardımcı betik yazabiliyor; `kos.py` çalışma klasörünü kilitlesin veya dışarı yazılan dosyaları tespit edip `olc.json`'a işlesin.
4. **Üreteç sadeleştirme:** 4 Excel üretecinde (`kayitlar_20000/22301/27701/42001.py`) `--sade` etkisiz; Mikro kademesi davranışı tanımlanıp uygulanır. Üreteç CLI'larına v3 metaveri bayrakları (`--sahip-rol`, `--saklama-suresi`, `--durum`) eklenir.
5. **27001 Mikro `SADE_ESLEME`:** bazı Word formlarını (`BGYS-FR-05/07/11/14`) Excel kayıtlarına birleştiriyor; format açısından doğal ev sahibi dokümanlara taşınır, `dokuman-listesi.md` ile birlikte güncellenir.
6. **Küçük kalıntılar (son inceleme, ertelenen):** `_ortak` örneklerinin `BGYS-` kodlu olması; 27701 `icerik-rehberi`/`ideal-sablon` örnek kodlarının kendi listesinde olmaması; entegre `YS-FR-02` ad farkı; `zincir` çıktısının kodlu üretilmesi; 42001 RACI'de `A` eksiği; `kvkk-eslesme` sütun sırası; `araclar/kod_gecir.py` `assets/*.json` kapsamı ve testi; 27701 `gecis` kitabının Bloker 11 etkileşimi.

## 8. Kararların sahipleri

**Danışmanın kararları:** C yaklaşımı; platform bağımsızlığı; derinlik = firmaya özgüllük; OSINT, logo talebi, toplantı notları, proje hafızası, tek ideal şablon istekleri.

**Benim (ekip lideri) kararlarım — itiraz edilebilir:**
- Hafıza tek JSON (YAML değil, ek bağımlılık yok); DURUM.md ve kütük türetilir.
- İçerik: JSON sözleşme + Markdown gövde (tam JSON değil).
- Firma şablonunda `karma` varsayılan, `birebir` seçenek.
- Üç ölçek kademesi; Z/M/İ bayrakları.
- Model tabanlı test elle tetiklenir, CI'da yalnız deterministik testler.
- Tarafsızlık duvarı ve maskeleme betiği.
- Font Calibri + Carlito ikamesi; kenar boşlukları 6.2'deki değerler.

## 8b. Uygulayıcı incelemesinden netleşenler (ekip lideri kararları)

1. **Faz 1'de profil:** Faz 1, `proje_profili.json`'un **çekirdek şemasını** (firma, ölçek, kapsam, kurumsal_kimlik, roller, sistemler, dokumanlar) ve `hafiza.py`'nin `oku/dogrula/olustur` komutlarını getirir. K-1, ölçek kademesi ve özgüllük kontrolü bu çekirdeğe dayanır. Faz 2 şemayı genişletir (kararlar, acik_sorular, pbc, osint_bulgulari, oturum devri); şema sürümlüdür (`sema_surum`), Faz 2 geriye uyumlu ekleme yapar. Faz 1'de OSINT raporu yoksa K-1 "atlandı" kaydıyla geçer.
2. **Sözleşme + gövde kapsamı:** Yalnız Word anlatı türleri (PL, EK, PR, PN, TL). FR ve LS mevcut `kayitlar_<std>.py` üreteçleriyle kalır; Faz 1'de üreteçler yalnız profilden kimlik/metaveri okuyacak ve yeni `Kimlik` alanlarını basacak şekilde güncellenir (yeniden yazım yok). K-3 yalnız anlatı türlerini denetler; Excel tarafını `tutarlilik_tarama.py` denetler.
3. **Kodlar:** Ortak Annex SL ön eki `YS-` olur; entegre skill'deki `EYS-` de `YS-`'ye geçer (tek ön ek). Standarda özgü ön ekler mevcut haliyle kalır (45001 için `İSGYS`; 6.2'deki "İSG" yazımı bu anlamdadır). Hangi dokümanların ortak sayıldığı entegre skill'in mevcut Katman 1 listesidir (`annex-sl-cekirdek-haritasi.md`). v2 ile üretilmiş müşteri setleri **taşınmaz**: brownfield modu mevcut kodları korur; v3 kodlaması yeni projelere uygulanır.
4. **Claude Code dağıtımı:** Bu makinede plugin kurulu değil; skill'ler `~/.claude/skills`'ten yükleniyor. `kurulum.py` bu dizini hedefler. Plugin marketplace yapısı başka makineler için seçenek olarak kalır; `kurulum.py --kontrol` aynı skill hem plugin hem kullanıcı dizininde varsa uyarır (çift yükleme).
5. **Faz 1 kabul testi:** P1–P4 = 6.9'daki dört sahte firma. Standartlar: 27001 ve 45001 (iki farklı aile). Referans ajan: Claude Code; agy ile ek koşum platform bağımsızlığı bilgisi içindir, kabul ölçütü değildir. **v2 baseline, hiçbir v3 değişikliğinden önce** kaydedilir (aynı senaryolar, 3 koşum).
6. **YAML:** `pyyaml` yalnız 42001'in `ai-governance-legal` eklenti bağlantısı için **isteğe bağlı** bağımlılık olarak kalır; proje hafızası JSON'dur.
7. Belge onaylandığında durum satırı "Onaylandı" olur.

## 9. Uygulayıcıya bırakılanlar
- JSON Schema'ların alan ayrıntıları ve `render.py` arayüzü.
- `tutarlilik_tarama.py` bloker kurallarının regex ayrıntıları.
- Copilot CLI ve agy'nin kesin skill dizinleri (`kurulum.py` hedefleri) — kurulu sürümlerden doğrulanacak.
- Rubrik maddelerinin tam metni (6.6 boyutlarına sadık kalarak).
- Testlerin dosya düzeni.
