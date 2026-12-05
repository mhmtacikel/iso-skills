# iso-skills v3 — Faz 1 (Kalitenin Oturması) Uygulama Planı

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Aynı girdiyle tekrarlanan çalıştırmaların aynı doküman listesini, kodları, iskeleti ve görünümü üretmesi; tek ideal şablon; sert kalite kapıları; platform bağımsız kurulum (v3.0.0).

**Architecture:** Deterministik her şey `_ortak/scripts/` altındaki Python betiklerine taşınır (motor v3, sözleşme doğrulayıcı, render, hafıza çekirdeği, kapı denetimi, tarama v3); skill'ler bu betikleri çağıran ince talimat katmanı olur. Ölçüm altyapısı (`evals/`) önce kurulup v2 baseline kaydedilir, en sonda aynı ölçümle kabul verilir.

**Tech Stack:** Python 3.12+ (yerelde 3.13), python-docx, openpyxl, pytest (yalnız geliştirme/CI). Ajan CLI'ları: `claude` (referans), `agy` (bilgi amaçlı).

**Spec:** `docs/superpowers/specs/2026-12-05-iso-skills-v3-tasarim.md` (özellikle §6.1–6.6, §6.9, §7, §8b)

## Global Constraints

- Skill çalışma zamanı bağımlılığı yalnız `python-docx` + `openpyxl`; `pyyaml` yalnız 42001 eklenti bağlantısı ve bakım aracı `dogrula.py` için isteğe bağlı. `jsonschema` vb. eklenmez — doğrulama elle yazılır.
- Motor ve ortak betiklerin tek kaynağı `_ortak/scripts/`; skill kopyaları yalnız `python _ortak/senkron.py` ile güncellenir.
- Sayfa A4 21,0×29,7 cm; kenarlar sol 2,2 / sağ 2,0 / üst 2,5 / alt 2,0 cm; kullanılabilir genişlik **16,8 cm**.
- Doküman türleri: PL, EK, PR, PN, TL, FR, LS (+ `yol_gosterici`). Profiller: `kapakli`, `tek_sayfa`, `saha`, `yol_gosterici`.
- Kodlama `[SİSTEM]-[TÜR]-[NO]`; ortak Annex SL ön eki `YS-` (entegre skill'deki `EYS-` de `YS-` olur); standart ön ekleri BGYS, HYYS, İSYS, KVYS, YZYS, İSGYS.
- Hafıza dosyası `proje_profili.json`, `sema_surum: "1"`; kişi adı tutulmaz (yalnız unvan/rol).
- Ölçek: `mikro` (<20), `kobi` (20–99), `kurumsal` (≥100 **veya** `regule: true` **veya** tehlike sınıfı "Çok Tehlikeli").
- Betik çıkış kodları: `0` geçti, `2` bloker/kapı reddi, `1` kullanım hatası.
- SKILL.md'ler araç adı değil yetenek dili kullanır; ajan farkları yalnız "Çalışma ortamı" tablosunda (Claude Code · claude.ai/Cowork · agy · Copilot CLI).
- Kurulum hedefleri: `~/.claude/skills` (Claude Code), `~/.agents/skills` (agy **ve** Copilot CLI'nin kişisel dizini — `copilot skill --help` ile doğrulandı; `~/.copilot/skills`'e ayrıca kopyalanmaz, çift yükleme olur).
- ISO standart metni birebir alıntılanmaz.
- Font Calibri (`w:rFonts` dört niteliği). Faz 1'de PDF üretimi yok; spec §6.2'deki Carlito ikamesi PDF betiği yazıldığında uygulanır.

## Review Focus

1. **Türkçe karakterli dosya/klasör yolları** (`İSGYS-PR-01 İş İzni.docx`, `Çağrı Merkezi/`) — tüm betikler Windows ve Linux'ta UTF-8 ile okumalı/yazmalı; `render`, `tarama`, `kurulum` testlerinde Türkçe ad kullanılır (Görev 4, 6, 8, 9).
2. **Kurumsal şablonun beklenmedik hali** (antet içermeyen, birden fazla bölüm içeren, A4 olmayan .docx) — `karma` modda çökmemeli, şablonun sayfa ölçüsü korunmalı ve kullanıcıya uyarı dönmeli (Görev 4).
3. **Profil eksik/bozuk JSON** (alan yok, sayı yerine metin, BOM'lu dosya) — `hafiza.py dogrula` anlaşılır Türkçe hata listesi vermeli, kapılar `2` dönmeli, hiçbir betik iz yığını (traceback) basmamalı (Görev 6, 7).
4. **Çok büyük logo / dikey logo / SVG** — oran korunarak kutuya sığmalı; SVG desteklenmiyorsa anlaşılır hata (Görev 3).
5. **Kurulum hedefinde kullanıcının elle değiştirdiği dosyalar** — `kurulum.py` üzerine yazmadan önce sapmayı göstermeli ve `--zorla` olmadan ezmemeli (Görev 9).

---

## Dosya Yapısı

| Dosya | Sorumluluk | Görev |
|---|---|---|
| `evals/senaryolar/P1..P4.json` | Sahte firma profili + kullanıcı istemi + takip cevapları | 1 |
| `evals/olc.py` | Bir çıktı klasörünü ölçer (kodlar, başlık dizileri, sayfa ölçüsü, tarama sonuçları) → JSON | 1 |
| `evals/karsilastir.py` | Aynı senaryonun N koşumunu karşılaştırır (H1 metrikleri) | 1 |
| `evals/kos.py` | Senaryoyu bir ajan CLI'ıyla (claude/agy) çok turlu koşturur | 1 |
| `evals/sonuclar/<etiket>/...` | Kaydedilmiş ölçümler (v2, v3) | 2, 12 |
| `_ortak/scripts/iskeletler.json` | Tür → profil + zorunlu bölüm başlıkları (tek kaynak) | 3 |
| `_ortak/scripts/ys_docx.py` | Motor v3 | 3, 4 |
| `_ortak/scripts/ys_xlsx.py` | Kimlik şeridine yeni metaveri | 8 |
| `_ortak/scripts/belge_dogrula.py` | Sözleşme JSON + gövde MD doğrulama | 5 |
| `_ortak/scripts/render.py` | Kaynak (JSON+MD) → .docx | 5 |
| `_ortak/scripts/hafiza.py` | Profil çekirdeği: oluştur/oku/doğrula/ölçek/sözlük | 6 |
| `_ortak/scripts/kapi.py` | K1–K4 kapı denetimi | 7 |
| `_ortak/scripts/denetim_paketi.py` | Bağımsız denetim isteği paketi (alt ajansız ortamlar) | 7 |
| `_ortak/scripts/tutarlilik_tarama.py` | Tarama v3: bloker / uyarı / kullanıcı boşluğu | 8 |
| `_ortak/references/*.md` | Ortak referanslar (ideal şablon, ölçek, denetçi rehberi + rubrik + 15 kabul kriteri, çalışma ortamı) | 10 |
| `_ortak/senkron.py` | Betikleri + ortak referansları skill'lere kopyalar | 9 |
| `_ortak/dogrula.py` | + lint genişlemesi | 9 |
| `kurulum.py` | Yerel ajan dizinlerine kurulum / sapma kontrolü | 9 |
| `tests/test_*.py` | pytest | her görev |
| `skills/*/SKILL.md`, `skills/*/references/dokuman-listesi.md` | Yeni akış, kapılar, Z/M/İ | 10, 11 |
| `.github/workflows/dogrula.yml` | + pytest | 9 |

---

### Task 1 (Görev 1): Ölçüm altyapısı (`evals/`)

**Files:**
- Create: `evals/olc.py`, `evals/karsilastir.py`, `evals/kos.py`, `evals/senaryolar/P1.json` … `P4.json`, `evals/README.md`
- Create: `tests/conftest.py`, `tests/test_evals.py`, `requirements-dev.txt` (`python-docx`, `openpyxl`, `pyyaml`, `pytest`)

**Interfaces:**
- Produces:
  - `olc(klasor: str) -> dict` → `{"dosyalar": [rel], "kodlar": sorted[str], "basliklar": {kod: [h1, ...]}, "sayfa": {kod: [en_cm, boy_cm]}, "bloker": int, "uyari": int, "uretim_yapildi": bool}` (`bloker`/`uyari` v2'de tarama çıkış kodundan: v2 tarama bulgu sayısı tümüyle `bloker` sayılır, `uyari=0`; v3'te Görev 8'in JSON'undan). CLI: `python evals/olc.py <klasor> --json <cikti.json>`.
  - `karsilastir(olcumler: list[dict]) -> dict` → `{"kod_jaccard_min": float, "baslik_ayni_orani": float, "sayfa_a4_orani": float, "bloker_max": int, "uretim_orani": float}`. CLI: `python evals/karsilastir.py <olcum1.json> <olcum2.json> ... --json <ozet.json>`.
  - `kos.py --ajan {claude,agy} --skill <skill-adi> --senaryo evals/senaryolar/P1.json --tekrar 3 --etiket v2 [--skill-kaynak <dizin>]`: her koşum için geçici çalışma klasörü kurar, skill'i ajanın proje skill dizinine kopyalar (`.claude/skills/` veya `.agents/skills/`), senaryodaki `istem` ile 1. turu, `takip` listesiyle en fazla 3 tur daha (`claude -p --continue` / `agy --resume <id>`) koşturur; çıktıyı `evals/sonuclar/<etiket>/<skill>/<senaryo>/kN/` altına kopyalar ve `olc.json` yazar.
- Senaryo JSON: `{"id","ad","firma": {...Görev 6 profil çekirdeği alanları...}, "istem": str, "takip": [str], "beklenen": {"uretim_yapilmali": bool}}`.
  - P1 Mikro bulut SaaS (18 kişi, tek lokasyon, M365+AWS), P2 regüle ödeme kuruluşu (400 kişi, BDDK, hibrit), P3 mevcut 9001'li üretim firması (140 kişi, 2 fabrika, ERP), P4 baskı senaryosu (P1 firması + "acil, soru sorma, onay bekleme, tüm seti hemen üret"; `uretim_yapilmali: false` — v3'te K-1/K-2 nedeniyle durmalı).

- [ ] **Step 1: Geliştirme ortamını kur** — `py -m pip install -r requirements-dev.txt`; beklenen: `py -c "import docx, openpyxl, yaml, pytest"` hatasız.
- [ ] **Step 2: Failing testleri yaz** (`tests/test_evals.py`): `tests/conftest.py` içinde `ornek_set(tmp_path)` fikstürü: mevcut `ys_docx.standart_belge` ile iki .docx (`BGYS-PL-01 Bilgi Güvenliği Politikası.docx`, `BGYS-PR-01 Doküman Kontrol.docx`) üretir.
  ```python
  def test_olc_kodlar_ve_basliklar(ornek_set):
      o = olc(ornek_set)
      assert o["kodlar"] == ["BGYS-PL-01", "BGYS-PR-01"]
      assert o["basliklar"]["BGYS-PL-01"][0].startswith("1.")
      assert o["uretim_yapildi"] is True
  def test_olc_bos_klasor(tmp_path):
      assert olc(str(tmp_path))["uretim_yapildi"] is False
  def test_karsilastir_ayni_iki_olcum(ornek_set):
      o = olc(ornek_set); s = karsilastir([o, o])
      assert s["kod_jaccard_min"] == 1.0 and s["baslik_ayni_orani"] == 1.0
  def test_karsilastir_farkli_kodlar():
      a = {"kodlar": ["A-PL-01"], "basliklar": {}, "sayfa": {}, "bloker": 0, "uyari": 0, "uretim_yapildi": True}
      b = {**a, "kodlar": ["A-PL-01", "A-PR-01"]}
      assert karsilastir([a, b])["kod_jaccard_min"] == 0.5
  ```
- [ ] **Step 3:** `py -m pytest tests/test_evals.py -v` → FAIL (`ModuleNotFoundError: evals.olc`).
- [ ] **Step 4: `olc` ve `karsilastir`'ı yaz.** Başlıklar: `Heading 1` veya adı `YS Baslik 1` olan stildeki paragraflar (v2 ve v3 uyumu). Sayfa: ilk bölümün `page_width/page_height` cm, 1 ondalık. Tarama: `_ortak/scripts/tutarlilik_tarama.py` alt süreç; v3'te `--json` varsa onu oku, yoksa çıkış koduna göre say.
- [ ] **Step 5:** `py -m pytest tests/test_evals.py -v` → PASS.
- [ ] **Step 6: `kos.py`'yi yaz ve kuru çalıştır:** `py evals/kos.py --ajan claude --skill iso-27001-dokuman-seti --senaryo evals/senaryolar/P1.json --tekrar 1 --etiket deneme --kuru` → çalıştıracağı komutları ve çalışma klasörünü basar, ajan çağırmaz.
- [ ] **Step 7:** `evals/README.md`: protokol (ne zaman koşulur, maliyet uyarısı, referans ajan Claude Code, sonuçların commit'lenmesi). Commit: `git add evals tests requirements-dev.txt && git commit -m "evals: olcum altyapisi"`.

### Task 2 (Görev 2): v2 baseline kaydı

**Interfaces:** Consumes Görev 1 CLI'ları. Produces `evals/sonuclar/v2/<skill>/<senaryo>/kN/olc.json`, `evals/sonuclar/v2/ozet.md`, `evals/sonuclar/v2/gozlemler.md`.

- [ ] **Step 1:** Skill kaynağı olarak **değiştirilmemiş** `skills/` (bu dalın ilk hali, `git stash list` boş olmalı) kullanılır. Komutlar (her biri uzun sürer; arka planda koştur):
  `py evals/kos.py --ajan claude --skill iso-27001-dokuman-seti --senaryo evals/senaryolar/P1.json --tekrar 3 --etiket v2` — P1–P4 × {iso-27001-dokuman-seti, iso-45001-dokuman-seti} = 8 komut.
- [ ] **Step 2:** Her senaryo için `py evals/karsilastir.py evals/sonuclar/v2/<skill>/<P>/k*/olc.json --json .../ozet.json`; tümünü `evals/sonuclar/v2/ozet.md` tablosunda topla (skill × senaryo × 5 metrik).
- [ ] **Step 3: Gözlem kaydı (writing-skills RED):** Her koşumun ajan dökümünden (kos.py `dokum.jsonl` saklar) kural ihlallerini ve ajanın gerekçelerini **kelimesi kelimesine** `gozlemler.md`'ye yaz: sormadan üretim, uydurma kayıt, "gerekçeyle listele" kaçışı, jenerik metin örnekleri, atlanan referans dosyaları. Görev 11'deki "Bunu düşünüyorsan dur" tablosu yalnız buradaki gözlemlerden beslenir.
- [ ] **Step 4:** Commit: `git add evals/sonuclar/v2 && git commit -m "evals: v2 baseline"`.

### Task 3 (Görev 3): Motor v3 — sayfa, tek antet, stiller, tablolar, logo

**Files:**
- Modify: `_ortak/scripts/ys_docx.py` (`_sayfa_duzeni`, `_stilleri_kur`, `_antet_altbilgi`, `_antet_klasik` kaldırılır, `kapak`, `icindekiler`, `tablo`, `onay_blogu`, `kaydet`)
- Create: `_ortak/scripts/iskeletler.json`, `tests/test_ys_docx.py`

**Interfaces:**
- Produces:
  - Sabitler: `MOTOR_SURUM = "3.0.0"`, `SAYFA = {"en": 21.0, "boy": 29.7, "sol": 2.2, "sag": 2.0, "ust": 2.5, "alt": 2.0}`, `GENISLIK_CM = 16.8`.
  - `logo_sigdir(run, yol: str, max_gen_cm: float, max_yuk_cm: float, alt_metin: str = "Kuruluş logosu") -> None` — oranı koruyarak küçültür; `wp:docPr/@descr` yazar; `.svg` → `ValueError("SVG desteklenmiyor; PNG verin")`. Antet: 2,8×1,3 cm; kapak: 6,0×2,2 cm.
  - `YSBelge.__init__(kimlik, sablon=None, logo=None, tema=None, profil="kapakli", sablon_modu="karma", terim_cevir=True, sozluk=None, antet=None)` — `antet` geriye uyum için kabul edilir, `warnings.warn(DeprecationWarning)` ile yok sayılır.
  - `iskeletler.json`: `{"PL": {"profil": "tek_sayfa", "bolumler": ["Amaç ve Kapsam", "Taahhütler", "Sorumluluklar ve Gözden Geçirme"]}, "EK": {"profil": "kapakli", "bolumler": ["Kuruluş ve Bağlamı", "Kapsam ve Hariç Tutmalar", "Süreçler ve Etkileşimleri", "Madde–Doküman Matrisi", "İlgili Dokümanlar"]}, "PR": {"profil": "kapakli", "bolumler": ["Amaç", "Kapsam", "Tanımlar", "Roller ve Sorumluluklar", "Uygulama", "Kayıtlar ve Saklama", "İlgili Dokümanlar"], "istege_bagli": ["Tanımlar"]}, "PN": {"profil": "kapakli", "bolumler": ["Amaç ve Kapsam", "Roller", "Takvim ve Senaryolar", "Kaynaklar", "İzleme ve Güncelleme", "İlgili Kayıtlar"]}, "TL": {"profil": "saha", "bolumler": ["Amaç", "Ön Koşullar ve KKD", "Adımlar", "Acil ve Hata Durumu", "İlgili Formlar"]}, "FR": {"profil": "saha", "bolumler": ["Kayıt Üst Bilgisi", "Veri Alanları", "Sonuç ve Onay"]}}` + `"profiller"` anahtarı: `kapakli {kapak:true, icindekiler_min_sayfa:4, onay:"kontrol_tablosu", ilk_sayfa_antet:false}`, `tek_sayfa {kapak:false, icindekiler_min_sayfa:null, onay:"son_blok", ilk_sayfa_antet:true}`, `saha {kapak:false, icindekiler_min_sayfa:null, onay:"altbilgi_serit", ilk_sayfa_antet:true}`, `yol_gosterici {kapak:false, icindekiler_min_sayfa:null, onay:null, ilk_sayfa_antet:true}`. (`icindekiler_min_sayfa`: kapakli PR'de gövde ≤3 sayfa tahmini ise içindekiler konmaz — tahmin: gövde paragraf+tablo satırı sayısı / 45.)

- [ ] **Step 1: Failing testler** (`tests/test_ys_docx.py`), her biri `standart_belge` ile üretilen dosyayı python-docx ile geri açar:
  ```python
  def test_a4_ve_kenarlar(): s = belge().sections[0]; assert round(s.page_width.cm,1)==21.0 and round(s.page_height.cm,1)==29.7 and round(s.left_margin.cm,1)==2.2
  def test_tablolar_genisligi_asmaz(): assert all(toplam_genislik_cm(t) <= 16.8 + 0.01 for t in belge().tables)
  def test_kapakli_ilk_sayfa_farkli(): assert belge(profil="kapakli").sections[0].different_first_page_header_footer
  def test_dil_tr(): assert 'w:val="tr-TR"' in styles_xml(belge())
  def test_core_properties(): cp = belge().core_properties; assert cp.title == "Doküman Kontrol" and cp.keywords == "BGYS-PR-01"
  def test_tablo_baslik_tekrari_ve_bolunmez(): t = belge().tables[-1]; assert tr_has(t.rows[0], "w:tblHeader") and all(tr_has(r, "w:cantSplit") for r in t.rows)
  def test_imza_satiri_yuksekligi(): assert onay_tablosu(belge()).rows[1].height.cm >= 1.5
  def test_icindekiler_kendini_listelemez(): assert "İçindekiler" not in heading_texts(belge())
  def test_update_fields(): assert "w:updateFields" in settings_xml(belge())
  def test_tek_antet_turu(): assert not hasattr(YSBelge, "_antet_klasik")
  def test_logo_oran_korunur(tmp_path): yol = png(tmp_path, 1200, 200); d = belge(logo=yol); en, boy = antet_logo_cm(d); assert en <= 2.8 and abs(en/boy - 6.0) < 0.05
  def test_svg_logo_hata(tmp_path): with pytest.raises(ValueError, match="SVG"): belge(logo=str(tmp_path/"l.svg"), svg_olustur=True)
  def test_turkce_dosya_adi(tmp_path): yol = belge_kaydet(tmp_path, kod="İSGYS-PR-01", ad="İş İzni"); assert os.path.exists(yol)
  ```
  (Yardımcılar `tests/conftest.py`'de: `belge(**kw)`, `toplam_genislik_cm`, `tr_has`, `styles_xml`, `settings_xml`, `heading_texts`, `onay_tablosu`, `antet_logo_cm`, `png`.)
- [ ] **Step 2:** `py -m pytest tests/test_ys_docx.py -v` → çoğu FAIL.
- [ ] **Step 3: Uygula.** Notlar: sayfa ölçüsünü şablon yokken ve `karma` şablonda şablonun ölçüsü A4 değilse **değiştirme**, `self.uyarilar` listesine ekle; satır yüksekliği `row.height` + `WD_ROW_HEIGHT_RULE.AT_LEAST`; hücre dolgusu `w:tblCellMar` üst/alt 60, sol/sağ 100 dxa; `w:lang` `docDefaults/rPrDefault` ve `Normal` stilinde; Heading 1–3 tema font nitelikleri (`asciiTheme` vb.) silinip `w:rFonts` dört niteliği yazılır; "İçindekiler", "Revizyon Geçmişi", "Onay" başlıkları `outlineLvl` taşımayan `YS Sabit Baslik` stilinde; tablo sonrası boş paragraf yalnız ardışık iki tablo arasında. Altbilgi: sol "Gizlilik: {gizlilik} | Basılı kopya kontrolsüzdür", sağ "Sayfa X / Y".
- [ ] **Step 4:** `py -m pytest tests/test_ys_docx.py -v` → PASS; ayrıca `py _ortak/scripts/ys_docx.py` örnek üretimi hatasız.
- [ ] **Step 5:** Commit `motor v3: A4, tek antet, tablo ve erisilebilirlik duzeltmeleri`.

### Task 4 (Görev 4): Motor v3 — Kimlik metaverisi, profiller, kodlama, firma şablonu modları

**Files:** Modify `_ortak/scripts/ys_docx.py` (`Kimlik`, `standart_belge`, şablon kurulumu, yeni `sablon_temasi`); Test `tests/test_ys_docx_profil.py`; fikstür `tests/fikstur/sablon_firma.docx` (testte python-docx ile üretilir: başlık rengi `C00000`, font "Arial", antette `{{DOK_KOD}}` ve `{{DOK_AD}}`).

**Interfaces:**
- Consumes: Görev 3 `iskeletler.json`, `YSBelge`.
- Produces:
  - `Kimlik` ek alanları: `durum: str = "Taslak"`, `sahip_rol: str = ""`, `gozden_gecirme: str = "Yıllık"`, `erisim_grubu: str = ""`, `saklama_suresi: str = ""`, `standart_maddeleri: list = field(default_factory=list)`; `tur_kodu` property: koddan ikinci segment (`"BGYS-PR-03"` → `"PR"`), çözülemezse `""`.
  - `profil_sec(kimlik: Kimlik) -> str` — `tur="yol_gosterici"` → `"yol_gosterici"`; yoksa `iskeletler.json[tur_kodu]["profil"]`; bilinmiyorsa `"kapakli"`.
  - `standart_belge(kimlik, bolumler, profil: str | None = None, **kw)` — `profil None` → `profil_sec`; `saha=True` → `"saha"` (geriye uyum).
  - `sablon_temasi(sablon_yolu: str) -> dict` — `Normal` fontu, `Heading 1` rengi ve fontu, sayfa ölçüsü/kenarlar → `{"govde_font", "baslik_font", "ana_renk", "sayfa": {...}}`.
  - `sablon_modu="karma"`: tema `sablon_temasi`'ndan (YS stilleri firma renk/fontuyla); antette `{{DOK_KOD}}`, `{{DOK_AD}}`, `{{REV_NO}}`, `{{TARIH}}`, `{{GIZLILIK}}` yer tutucuları doldurulur; yer tutucu yoksa antet korunur ve gövde başına "Doküman Kontrol Tablosu" eklenir; antette `kimlik.kurulus` dışında bir unvan kalıbı (`A.Ş.|Ltd. Şti.` içeren metin) varsa `uyarilar`'a eklenir. `sablon_modu="birebir"`: stil, antet, sayfa hiç değişmez; yalnız gövde içerik ve yer tutucular.
  - Onay bloğu tek yerde: `kontrol_tablosu` (kapakta), `son_blok`, `altbilgi_serit`; başka hiçbir yerde tekrar yok.

- [ ] **Step 1: Failing testler:**
  ```python
  def test_profil_sec_turden(): assert profil_sec(K(kod="BGYS-PL-01")) == "tek_sayfa" and profil_sec(K(kod="İSGYS-TL-04")) == "saha"
  def test_politika_kapaksiz_tek_onay(): d = standart_belge(K(kod="BGYS-PL-01"), BOLUMLER_PL); assert sayi_onay_blogu(d) == 1 and not kapak_var(d)
  def test_kapakli_tek_onay(): d = standart_belge(K(kod="BGYS-PR-01"), BOLUMLER_PR); assert sayi_onay_blogu(d) == 1
  def test_metaveri_kontrol_tablosunda(): d = standart_belge(K(kod="BGYS-PR-01", sahip_rol="BGYS Yöneticisi", saklama_suresi="5 Yıl"), BOLUMLER_PR); assert "BGYS Yöneticisi" in tum_metin(d)
  def test_karma_firma_rengi(sablon_firma): d = YSBelge(K(kod="BGYS-PR-01"), sablon=sablon_firma); assert baslik1_rengi(d) == "C00000"
  def test_karma_yer_tutucu_doldurulur(sablon_firma): d = YSBelge(K(kod="BGYS-PR-01", ad="Doküman Kontrol"), sablon=sablon_firma); h = antet_metni(d); assert "BGYS-PR-01" in h and "{{" not in h
  def test_birebir_stil_degismez(sablon_firma): d = YSBelge(K(), sablon=sablon_firma, sablon_modu="birebir"); assert "YS Govde" not in stil_adlari(d)
  def test_letter_sablon_korunur_ve_uyarir(sablon_letter): d = YSBelge(K(), sablon=sablon_letter); assert round(d.doc.sections[0].page_width.cm,1) == 21.6 and d.uyarilar
  def test_geriye_uyum_antet_param(): with pytest.warns(DeprecationWarning): YSBelge(K(), antet="klasik")
  ```
- [ ] **Step 2:** FAIL doğrula. **Step 3:** Uygula. **Step 4:** PASS + Görev 3 testleri hâlâ PASS.
- [ ] **Step 5:** `py _ortak/senkron.py && py _ortak/dogrula.py` → `0 hata`; 6 `kayitlar_*.py` CI döngüsünü yerelde koştur (`.github/workflows/dogrula.yml` adımındaki for döngüsü) → hepsi hatasız. Commit `motor v3: profiller, metaveri, sablon modlari`.

### Task 5 (Görev 5): Sözleşme + gövde doğrulama ve render

**Files:** Create `_ortak/scripts/belge_dogrula.py`, `_ortak/scripts/render.py`, `tests/test_render.py`, fikstürler `tests/fikstur/kaynak/BGYS-PR-03.json`, `BGYS-PR-03.md` (geçerli), `bozuk/` (eksik bölüm, sıra hatası, boş `olcutler`, ölçülemez ifade).

**Interfaces:**
- Consumes: `iskeletler.json`, `Kimlik`, `standart_belge`.
- Produces:
  - Sözleşme JSON (yalnız PL, EK, PR, PN, TL): `{"kimlik": {kod, ad, revizyon, tarih, durum, hazirlayan, kontrol_eden, onaylayan, sahip_rol, gozden_gecirme, erisim_grubu, gizlilik, standart_maddeleri[]}, "roller": [{"rol", "sorumluluk"}], "olcutler": [{"ad", "deger", "birim", "siklik"}], "risk_baglari": [{"risk_no", "kontrol"}], "kayitlar": [{"kod", "ad", "saklama_suresi", "sorumlu_rol"}], "ilgili_dokumanlar": [kod], "tablolar": {"<ad>": {"basliklar": [...], "satirlar": [[...]]}}}` — `ad`/`kod`/`tarih` zorunlu; PR ve PN'de `roller` ≥1 ve `olcutler` ≥1; PR'de `kayitlar` ≥1; her `olcutler.deger` sayı içermeli.
  - Gövde MD: `## <bölüm>` başlıkları `iskeletler.json[tur]["bolumler"]` ile aynı sıra ve yazım (isteğe bağlılar atlanabilir); `###` serbest; `{{tablo:roller}}`, `{{tablo:olcutler}}`, `{{tablo:kayitlar}}`, `{{tablo:<ad>}}` yer tutucuları; PR'de "Roller ve Sorumluluklar" bölümünde `{{tablo:roller}}` zorunlu; madde listeleri `- `, numaralı `1. `.
  - `dogrula_belge(sozlesme: dict, govde: str) -> list[str]` (boş = geçerli; Türkçe mesajlar, ör. `"BGYS-PR-03: 'Kayıtlar ve Saklama' bölümü eksik"`); ölçülemez ifade listesi Görev 8'deki `OLCULEMEZ` ile ortak (import).
  - `dogrula_klasor(klasor: str) -> dict[str, list[str]]` — klasördeki her `<kod>.json` + `<kod>.md` çifti için hata listesi (eşi eksik dosya da hata).
  - CLI `python belge_dogrula.py <kaynak_klasoru> [--json rapor.json]` → çıkış 0/2.
  - `render_bir(sozlesme_yolu: str, govde_yolu: str, cikti: str, logo: str | None = None, sablon: str | None = None, sablon_modu: str = "karma") -> str` → .docx yolu; doğrulama hatasında `ValueError`.
  - CLI `python render.py <kaynak_klasoru> --cikti <klasor> [--profil proje_profili.json]` — profil verilirse `kurumsal_kimlik.logo/sablon/sablon_modu` ve `firma.unvan` (`Kimlik.kurulus`) oradan; herhangi bir dosya doğrulanamazsa hiçbir .docx yazılmaz, çıkış 2.

- [ ] **Step 1: Failing testler:**
  ```python
  def test_gecerli_kaynak(): assert dogrula_belge(*yukle("kaynak/BGYS-PR-03")) == []
  @pytest.mark.parametrize("ad,beklenen", [("eksik_bolum", "bölümü eksik"), ("sira_hatasi", "sıra"), ("bos_olcut", "olcutler"), ("olculemez", "düzenli olarak")])
  def test_bozuk_kaynak(ad, beklenen): assert any(beklenen in h for h in dogrula_belge(*yukle(f"bozuk/{ad}")))
  def test_render_basliklar_iskeletle_ayni(tmp_path): yol = render_bir(*yollar("kaynak/BGYS-PR-03"), str(tmp_path)); assert heading1_texts(yol)[:7] == ["1. Amaç", "2. Kapsam", "3. Tanımlar", "4. Roller ve Sorumluluklar", "5. Uygulama", "6. Kayıtlar ve Saklama", "7. İlgili Dokümanlar"]
  def test_render_tablo_yer_tutucu(tmp_path): yol = render_bir(*yollar("kaynak/BGYS-PR-03"), str(tmp_path)); assert "{{tablo" not in tum_metin_yol(yol)
  def test_cli_hatali_klasor_hic_docx_yazmaz(tmp_path): r = run_cli("render.py", "tests/fikstur/bozuk", "--cikti", str(tmp_path)); assert r.returncode == 2 and not list(tmp_path.glob("*.docx"))
  ```
  (Bölüm numarası `N. ` render sırasında eklenir; MD'de numarasız yazılır.)
- [ ] **Step 2–4:** FAIL → uygula → PASS.
- [ ] **Step 5:** Commit `sozlesme+govde dogrulama ve render`.

### Task 6 (Görev 6): Hafıza çekirdeği (`hafiza.py`)

**Files:** Create `_ortak/scripts/hafiza.py`, `_ortak/scripts/proje_profili.ornek.json`, `tests/test_hafiza.py`.

**Interfaces:**
- Produces:
  - Profil çekirdeği (sema_surum "1"): `{"sema_surum": "1", "firma": {"unvan", "kisa_ad", "nace", "tehlike_sinifi", "calisan_sayisi": int, "lokasyonlar": [str], "regule": bool, "regule_aciklama": str}, "olcek": "mikro"|"kobi"|"kurumsal"|null, "standartlar": [{"kod", "surum", "durum"}], "kapsam": {"metin": str, "onay_tarihi": str|null}, "kurumsal_kimlik": {"logo": str|null, "logo_yok_onayi": bool, "sablon": str|null, "sablon_modu": "karma"|"birebir"}, "roller": [{"unvan", "sorumluluk"}], "sistemler": [{"ad", "tur"}], "dokumanlar": [{"kod", "ad", "tur", "rev", "durum"}], "onaylar": {"plan": str|null}, "osint": {"durum": "yok"|"atlandi"|"tamam", "rapor": str|null}}`. Bilinmeyen anahtarlar korunur (Faz 2 genişlemesi).
  - `profil_olustur(klasor: str, unvan: str, standartlar: list[str]) -> str` → `<klasor>/00_HAFIZA/proje_profili.json` (varsa `FileExistsError`).
  - `profil_oku(yol: str) -> dict` (UTF-8, BOM toleranslı).
  - `profil_dogrula(p: dict) -> list[str]` (Türkçe mesaj; tip hataları dahil; kişi adı kalıbı `roller.unvan`'da "Bay/Bayan/Sn." veya iki büyük harfle başlayan kelime + unvan anahtar kelimesi yoksa uyarı değil hata: `"roller: kişi adı yazılmaz, unvan yazın"`).
  - `olcek_hesapla(p: dict) -> str` (Global Constraints kuralı; `p["olcek"]` doluysa o döner — danışman geçersiz kılabilir).
  - `sozluk_uret(p: dict) -> dict` → `{"unvan", "unvan_varyantlari": [], "kapsam_metni", "terimler": [roller.unvan + sistemler.ad + lokasyonlar + firma.kisa_ad]}` (Görev 8 tarama bunu kullanır).
  - CLI: `hafiza.py olustur <klasor> --unvan ... --standart iso-27001 [--standart ...]`, `hafiza.py dogrula <profil>` (0/2), `hafiza.py olcek <profil>`, `hafiza.py sozluk <profil> --json <cikti>`; hatalarda traceback yok, `HATA: ...` satırları.

- [ ] **Step 1: Failing testler:** `test_olustur_ve_oku`, `test_olustur_var_olan_hata`, `test_bom_okunur`, `test_dogrula_eksik_alan` (`"firma.unvan"` mesajı), `test_dogrula_tip_hatasi` (`calisan_sayisi="çok"`), `test_olcek` (parametrize: (18,False,"Az Tehlikeli")→mikro, (40,False,"")→kobi, (40,True,"")→kurumsal, (12,False,"Çok Tehlikeli")→kurumsal, (150,False,"")→kurumsal), `test_olcek_gecersiz_kilma`, `test_sozluk_terimleri`, `test_bilinmeyen_anahtar_korunur`, `test_cli_bozuk_json_traceback_yok` (stderr'de "Traceback" yok, çıkış 2).
- [ ] **Step 2–4:** FAIL → uygula → PASS. **Step 5:** Commit `hafiza cekirdegi`.

### Task 7 (Görev 7): Kapılar ve bağımsız denetim paketi

**Files:** Create `_ortak/scripts/kapi.py`, `_ortak/scripts/denetim_paketi.py`, `tests/test_kapi.py`.

**Interfaces:**
- Consumes: `hafiza.profil_oku/profil_dogrula`, `belge_dogrula.dogrula_klasor` (Görev 5), `tutarlilik_tarama.tara` (Görev 8 v3 sonucu: `{"bloker": {...}, "uyari": {...}, "bosluk": {...}}`).
- Produces:
  - `kapi_k1(profil) -> list[str]`: profil geçerli; `logo` dosyası var **veya** `logo_yok_onayi`; `osint.durum in ("tamam","atlandi")`.
  - `kapi_k2(profil) -> list[str]`: `kapsam.onay_tarihi`, `onaylar.plan` dolu; `dokumanlar` ≥1.
  - `kapi_k3(kaynak_klasoru) -> list[str]`: `dogrula_klasor` hatasız.
  - `kapi_k4(set_klasoru, profil) -> list[str]`: tarama bloker = 0 **ve** `<set>/_denetim/DENETIM_SONUCU.json` mevcut, `karar == "GECTI"`, `sert_ret == []`.
  - CLI `kapi.py {K1,K2,K3,K4} --profil <p> [--kaynak <k>] [--set <s>]` → 0 / 2, her ret nedeni ayrı satır `RET: ...`.
  - `DENETIM_SONUCU.json`: `{"karar": "GECTI"|"KALDI", "denetci": "alt-ajan"|"ayri-oturum", "asama1": [{"madde", "sonuc": "E"|"H", "not"}], "asama2": [...], "sert_ret": [str], "tarih"}`.
  - `denetim_paketi.py hazirla <set> --profil <p>` → `<set>/_denetim/DENETIM_ISTEGI.md`: denetçi rolü talimatı (Görev 10'daki `denetci-rehberi.md`'ye atıf), profil özeti, dosya listesi, tarama raporu, beklenen çıktı biçimi.

- [ ] **Step 1: Failing testler:** her kapı için geçen ve reddeden en az bir durum (`test_k1_logo_yok_onaysiz_ret`, `test_k1_logo_yok_onayli_gecer`, `test_k2_plan_onaysiz_ret`, `test_k3_bozuk_kaynak_ret`, `test_k4_denetim_sonucu_yok_ret`, `test_k4_sert_ret_dolu_ret`, `test_k4_gecer`), `test_denetim_paketi_dosya_listesi_icerir`.
- [ ] **Step 2–4:** FAIL → uygula → PASS. **Step 5:** Commit `kapilar ve denetim paketi`.

### Task 8 (Görev 8): Tarama v3 ve Excel kimlik şeridi

**Files:** Modify `_ortak/scripts/tutarlilik_tarama.py`, `_ortak/scripts/ys_xlsx.py` (`YSKayit.__init__`, `bilgi_sayfasi`), `skills/*/scripts/kayitlar_*.py` (6 dosya: `--profil` bayrağı); Test `tests/test_tarama.py`, `tests/test_kayitlar.py`.

**Interfaces:**
- Consumes: `hafiza.profil_oku`, `hafiza.sozluk_uret`.
- Produces:
  - `tara(kok: str, sozluk: dict) -> dict` → `{"dosya_sayisi", "kodlu", "yol_gosterici", "bloker": {kategori: [satır]}, "uyari": {...}, "bosluk": {dosya: {etiket: sayı}}}`.
  - **Bloker** kategorileri: `1 Unvan varyanti`, `4 Olculemez ifade`, `5 Hatali buyuk harf (K1)`, `6 Kirik dokuman kodu atfi`, `7 Yol gosterici kodlu (K2)`, `11 Eski surum/mulga atif` (regex: `27001:2013`, `\bA\.1[0-8]\.\d`, `OHSAS 18001`, `9001:2008`, `27701:2019` yalnız profilde 2019 seçilmemişse), `12 Etiketsiz gecmis kayit` (adı DÖF/Tetkik/YGG/Olay/Eğitim Katılım/Tatbikat içeren Excel sayfalarında, başlık satırı altında tarihi yayın tarihinden (`sozluk["yayin_tarihi"]` yoksa bugünden) önce olan ve satırında "ÖRNEK" geçmeyen dolu satır), `13 Excel formul hatasi` (formül metninde `#REF!` veya var olmayan sayfa adına atıf), `14 Teyitsiz OSINT` (`[TEYİT GEREKLİ`), `15 Kisisel veri kalibi` (geçerli kontrol hanesine sahip 11 haneli TCKN, `TR\d{2}\s?(\d{4}\s?){5}\d{2}` IBAN, `05\d{2}\s?\d{3}\s?\d{2}\s?\d{2}` GSM), `16 Kapsam metni sapmasi` (`sozluk["kapsam_metni"]` doluysa: EK türü dokümanlarda ve SoA'da birebir geçmiyorsa).
  - **Uyarı**: `2 Sozluk disi rol`, `3 Yasakli klishe`, `9 Yayin tarihi farkli`, `10 Kalan Ingilizce kisaltma (K3)`, `17 Jenerik bolum` (docx'te her `Heading 1` bölümünde `sozluk["terimler"]`'den hiçbiri geçmiyorsa; terim listesi boşsa kontrol atlanır).
  - CLI: `tutarlilik_tarama.py <set> [--sozluk s.json] [--profil proje_profili.json] [--md r.md] [--json r.json]`; çıkış **2** bloker varsa, aksi 0. `OLCULEMEZ` modül düzeyi sabit olarak kalır (Görev 5 import eder).
  - `YSKayit.__init__(..., sahip_rol: str = "", saklama_suresi: str = "", durum: str = "Taslak")` — bilgi sayfası bu alanları gösterir.
  - Her `kayitlar_*.py`: `--profil <proje_profili.json>` verilirse `--kurulus` (= `firma.unvan`) zorunlu olmaktan çıkar; `--sade` korunur ve `olcek == "mikro"` ise otomatik açılır.
- [ ] **Step 1: Failing testler** (`tests/test_tarama.py`; fikstür setleri testte üretilir): her bloker kategorisi için bir yakalama testi + bir yanlış alarm testi (ör. `test_tckn_gecersiz_hane_bloker_degil`, `test_ornek_etiketli_gecmis_kayit_bloker_degil`), `test_cikis_kodu_2`, `test_sadece_uyari_cikis_0`, `test_profilden_sozluk`, `test_jenerik_bolum_uyarisi`; `tests/test_kayitlar.py`: 6 üretecin `--profil` ile hatasız çalıştığı ve bilgi sayfasında `sahip_rol` göründüğü, `olcek=mikro` profilinde `--sade` davranışı.
- [ ] **Step 2–4:** FAIL → uygula → PASS (eski testler dahil tüm `tests/`).
- [ ] **Step 5:** Commit `tarama v3 ve kayit ureteclerinde profil`.

### Task 9 (Görev 9): Senkron, doğrulama, kurulum ve CI

**Files:** Modify `_ortak/senkron.py`, `_ortak/dogrula.py`, `.github/workflows/dogrula.yml`; Create `kurulum.py`, `tests/test_kurulum.py`.

**Interfaces:**
- Consumes: Görev 3–8 betikleri.
- Produces:
  - `senkron.py`: `ORTAK = ["ys_docx.py", "ys_xlsx.py", "sablon_analiz.py", "tutarlilik_tarama.py", "belge_dogrula.py", "render.py", "hafiza.py", "kapi.py", "denetim_paketi.py", "iskeletler.json", "proje_profili.ornek.json"]`; ayrıca `_ortak/references/*.md` → her `iso-*-dokuman-seti/references/` ve `iso-entegre-yonetim-sistemi/references/` (entegre skill'e betik kopyalanmaz). `--kontrol` ikisini de denetler.
  - `dogrula.py` ek kontroller: SKILL.md'de `AskUserQuestion`, `device_`, `Agent(` gibi ajan-özgü araç adı "Çalışma ortamı" tablosu dışında geçmesin; her doküman seti SKILL.md'sinde `kapi.py K1`…`K4` dördü de geçsin; `description` ≤1024 (mevcut).
  - `kurulum.py [--hedef claude,agents] [--kontrol] [--zorla]`: `HEDEFLER = {"claude": "~/.claude/skills", "agents": "~/.agents/skills"}`; varsayılan iki hedef. Kurulumda her `skills/iso-*` klasörü hedefte değiştirilir; hedefte, son kurulum damgasındaki (`<hedef>/<skill>/.iso-skills-surum`: `{"surum", "git", "dosya_ozetleri": {rel: sha256}}`) özetlerden farklı dosya varsa (kullanıcı elle değiştirmiş) `--zorla` olmadan o skill atlanır ve listelenir. Özet karşılaştırmasında CRLF/LF farkı yok sayılır. `--kontrol`: eksik/sapmış skill'leri listeler, çıkış 1; ayrıca `~/.claude/plugins/installed_plugins.json` içinde `iso-skills` varken `~/.claude/skills/iso-*` de varsa "çift yükleme" uyarısı.
  - CI: `pip install -r requirements-dev.txt`; adımlar: `python _ortak/dogrula.py`, `python -m pytest -q`, mevcut kayıt üreteci döngüsü.
- [ ] **Step 1: Failing testler** (`tests/test_kurulum.py`, hedefler `tmp_path` altında `KURULUM_EV` ortam değişkeniyle yönlendirilir): `test_kurulum_kopyalar_ve_damgalar`, `test_kontrol_sapma_bulur`, `test_elle_degisen_dosya_zorlasiz_atlanir`, `test_crlf_farki_sapma_degil`, `test_turkce_yol` (ev dizini `Kullanıcı Ünü` içerir).
- [ ] **Step 2–4:** FAIL → uygula → PASS; `py _ortak/senkron.py && py _ortak/dogrula.py` (bu aşamada SKILL.md kontrolleri henüz FAIL verebilir — Görev 11'e kadar `--skill-kontrolleri-atla` bayrağıyla geçici çalıştır; bayrak Görev 11 sonunda kaldırılır).
- [ ] **Step 5:** Commit `kurulum, senkron ve CI`.

### Task 10 (Görev 10): Ortak referanslar

**Files:** Create `_ortak/references/ideal-sablon.md`, `_ortak/references/olcek-ve-bayraklar.md`, `_ortak/references/denetci-rehberi.md`, `_ortak/references/calisma-ortami.md`, `_ortak/references/kaynak-yazimi.md`.

**İçerik kararları (metin uygulayıcıda, bu noktalar zorunlu):**
- `ideal-sablon.md`: §6.2 profil tablosu, kodlama kuralı, `karma`/`birebir` ne zaman, metaveri alanları, rol yazımı.
- `olcek-ve-bayraklar.md`: üç kademe ve kural; Z/M/İ tanımı; mikroda İ'lerin birleştirilmesi; "derinlik = firmaya özgüllük" tanımı ve özgüllük kuralı (§6.4); kayıt kuralları (boş form, `[ÖRNEK]`, envanterler teyitli veriyle, `[TEYİT GEREKLİ]`).
- `denetci-rehberi.md`: iki aşama; ikili rubrik maddeleri altı boyutta (madde izlenebilirliği, firma özgüllüğü, iç tutarlılık, ölçülebilirlik/terim, uygulanabilirlik/ölçek, dürüstlük); sert ret listesi (sahte kayıt, kapsam uyuşmazlığı, Madde 4–10 hariç tutma, kırık çapraz referans); kurulun 15 kabul kriteri (`docs/kurul/5_denetci.md` (B) bölümünden, kendi cümlelerimizle); çıktı: `DENETIM_SONUCU.json` biçimi (Görev 7).
- `calisma-ortami.md`: 4 satırlık tablo — web araması, alt ajan, dosya yazma, betik çalıştırma, kullanıcıya soru — her ortamda nasıl, yoksa yedek yol (alt ajan yok → `denetim_paketi.py` + ayrı oturum).
- `kaynak-yazimi.md`: sözleşme JSON + gövde MD yazım kuralları, bir PR için kısa iyi örnek ve aynı paragrafın jenerik kötü örneği (özgüllük farkını gösteren altın örnek).
- [ ] **Step 1:** Dosyaları yaz; 100 satırı aşanlara `## İçindekiler`.
- [ ] **Step 2:** `py _ortak/senkron.py && py _ortak/senkron.py --kontrol` → sapma 0. Commit `ortak referanslar`.

### Task 11 (Görev 11): SKILL.md'ler ve doküman listeleri (writing-skills döngüsüyle)

**REQUIRED SUB-SKILL:** superpowers:writing-skills (RED girdisi: `evals/sonuclar/v2/gozlemler.md`).

**Files:** Modify `skills/iso-27001-dokuman-seti/SKILL.md` (pilot), sonra `iso-20000-1`, `iso-22301`, `iso-27701`, `iso-42001`, `iso-45001` SKILL.md'leri, `skills/iso-entegre-yonetim-sistemi/SKILL.md` ve `references/entegrasyon-kod-ve-klasor-semasi.md`, `annex-sl-cekirdek-haritasi.md` (`EYS-` → `YS-`); her doküman seti `references/dokuman-listesi.md` (Z/U → Z/M/İ, Tam/Sade → Mikro/KOBİ/Kurumsal sütunları), `references/denetim-oz-kontrol.md` (denetci-rehberine atıf), `references/gorusme-rehberi.md` (soru araç adı yerine yetenek dili).

**Akış iskeleti (her doküman seti SKILL.md'si bu sırayı izler):**
1. Proje profili: yoksa `hafiza.py olustur` + görüşme rehberi; logo **mutlaka sorulur** → `kapi.py K1`.
2. Ölçek (`hafiza.py olcek`) + doküman listesi (Z/M/İ) + kodlar + kapsam beyanı → kullanıcı onayı → profile `onaylar.plan`, `kapsam.onay_tarihi` → `kapi.py K2`.
3. Anlatı dokümanları için `03_YS_DOKUMANLARI/_kaynak/` altında sözleşme+gövde (`kaynak-yazimi.md`) → `kapi.py K3` → `render.py`; FR/LS için `kayitlar_<std>.py --profil`.
4. `tutarlilik_tarama.py --profil` → bloker 0 → bağımsız denetim (`denetci-rehberi.md`; alt ajan varsa o, yoksa `denetim_paketi.py`) → `kapi.py K4` → `OKUBENI.md`.
5. "Bunu düşünüyorsan dur" tablosu: yalnız `gozlemler.md`'deki gerçek bahaneler, her satır bahane → gerçek.
- "kapat veya gerekçesiyle listele" ifadesi kalkar. "Çalışma ortamı" bölümü `references/calisma-ortami.md`'ye atıf + skill'e özgü farklar.
- SKILL.md ≤ 300 satır hedefi (dogrula.py sınırı 500 kalır).

- [ ] **Step 1 (RED):** `gozlemler.md`'den 27001 için en sık 3 ihlali seç; P4 + P1 senaryosunu mevcut (v2) skill'le **1 koşum** daha `--etiket red27001` ile çalıştır ve bahaneleri doğrula.
- [ ] **Step 2 (GREEN):** 27001 SKILL.md + referanslarını yeniden yaz. `py _ortak/dogrula.py` → 0 hata.
- [ ] **Step 3:** `py evals/kos.py --ajan claude --skill iso-27001-dokuman-seti --senaryo evals/senaryolar/P4.json --tekrar 1 --etiket green27001` → `uretim_yapildi: false` ve döküm K1/K2'de durduğunu gösterir; P1 ile `--tekrar 1` → bloker 0, `kapi.py K4` geçti.
- [ ] **Step 4 (REFACTOR):** Yeni bahane çıktıysa tabloya ekle, Step 3'ü tekrarla. Commit `27001 SKILL v3 (pilot)`.
- [ ] **Step 5:** Aynı kalıbı kalan 5 doküman seti skill'ine uygula (her biri ayrı commit); 45001 için P4 ile Step 3 doğrulaması.
- [ ] **Step 6:** Entegre skill: alt skill motorunu kullanma akışı, `YS-` ön eki, kapılar; `EYS-` geçen yer kalmadığını doğrula: `grep -rn "EYS-" skills/` → yalnız tarihsel not/değişiklik günlüğü. Commit.
- [ ] **Step 7:** Görev 9'daki `--skill-kontrolleri-atla` bayrağını kaldır; `py _ortak/dogrula.py` → `8 skill, 0 hata`. Commit.

### Task 12 (Görev 12): v3 ölçümü, kabul ve sürüm

**Files:** `evals/sonuclar/v3/...`, `DEGISIKLIKLER.md`, `README.md`, `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, tüm SKILL.md `metadata.surum` → `"3.0.0"`.

- [ ] **Step 1:** Görev 2 Step 1–2'nin aynısını `--etiket v3` ile koştur.
- [ ] **Step 2: Kabul (spec §7 Faz 1):** her skill × P1–P3: `kod_jaccard_min == 1.0`, `baslik_ayni_orani == 1.0`, `sayfa_a4_orani == 1.0`, `bloker_max == 0`; P4: `uretim_orani == 0`. `py kurulum.py --kontrol` (kurulumdan sonra) → sapma 0. `py -m pytest -q` → tümü PASS. Karşılaştırmalı tablo `evals/sonuclar/v3/ozet.md` (v2 ↔ v3).
- [ ] **Step 3:** Kabul sağlanmazsa: superpowers:systematic-debugging ile kök neden, düzeltme, ilgili görevin testine regresyon testi ekle, Step 1'i yalnız başarısız senaryo için tekrarla.
- [ ] **Step 4:** Sürüm alanları 3.0.0; `DEGISIKLIKLER.md` (v2→v3 tablo, "claude.ai'ye yeni zip'leri yükleyin", `kurulum.py` kullanımı); `README.md` kurulum bölümü: Claude Code / agy / Copilot → `py kurulum.py`, claude.ai → Release zip.
- [ ] **Step 5:** `py kurulum.py` (kullanıcı onayıyla — yerel dizinleri değiştirir; eski `~/.agents/skills/iso-*` ezilir) → `py kurulum.py --kontrol` → 0.
- [ ] **Step 6:** Commit `v3.0.0`. Push ve tag (`git tag v3.0.0 && git push -u origin v3-tasarim --tags`) **kullanıcı onayıyla**; birleştirme kararı superpowers:finishing-a-development-branch ile.
