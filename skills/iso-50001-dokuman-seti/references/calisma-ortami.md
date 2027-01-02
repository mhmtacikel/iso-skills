# Çalışma Ortamı ve Platform Bağımsızlığı

## İçindekiler

- 1. Platform Yetenekleri ve Yedek Yollar
- 2. Alt Ajansız Ortamda Bağımsız Denetim (Yedek Yol)
- 3. Skill Dizinleri ve Kurulum
- 4. Betik Çalıştırma ve Taşınabilirlik Kuralları
- 5. Eşitlenen Klasörler ve Elle Değiştirilen Dosyalar

---

## 1. Platform Yetenekleri ve Yedek Yollar

Bu skill koleksiyonu tek bir araca bağlı değildir. `SKILL.md` talimatları araç adı değil **yetenek** tarif eder; bulunduğun ortama göre aşağıdaki karşılığı veya yedek yolu kullan.

| Ortam | Web Araması | Alt Ajan | Dosya Yazma | Betik Çalıştırma (`python` / `py`) | Kullanıcıya Soru Sorma |
|---|---|---|---|---|---|
| **Claude Code** | Yerleşik web arama/getirme aracı. Kapalıysa kullanıcıdan firma site özetini iste veya OSINT'i `"atlandi"` kaydet. | Taze bağlamda alt ajan aracı (`"denetci": "alt-ajan"`). | Proje klasörüne doğrudan dosya yazma/düzenleme araçları. | Yerel kabukta Windows'ta `py`, Linux/macOS'ta `python3`/`python` ile `scripts/*.py`. | Etkileşimli soru aracı veya düz metin; K-1/K-2 onayları metinle alınır. |
| **claude.ai / Cowork** | Web arama açıksa doğrudan. Kapalıysa kullanıcıdan URL içeriği/özeti iste veya OSINT'i `"atlandi"` kaydet. | Garanti değil → **Yedek yol:** `denetim_paketi.py hazirla` + yeni oturumda denetim (`"denetci": "ayri-oturum"`). | Cowork'te bağlı klasöre doğrudan; web sohbette kod yürütme alanında üretip indirilebilir dosya/zip olarak sun. | Kod yürütme ortamında `python3` ile çalıştır. Paket/çalıştırma kısıtı varsa komutu kullanıcıya ver. | Sohbette tek mesajda numaralı liste; kullanıcı yanıtı gelmeden kapı geçilmez. |
| **agy (Antigravity CLI)** | `search_web` aracı. Çevrimdışıysa kullanıcıdan bilgi iste veya OSINT'i `"atlandi"` kaydet. | `invoke_subagent` ile taze bağlamda denetçi (`"denetci": "alt-ajan"`). Kısıtlıysa `denetim_paketi.py` + ayrı oturum. | `write_file` / `edit_file` ile proje klasörüne doğrudan. | `run_command` ile Windows'ta `py`, Linux/macOS'ta `python3` (`scripts/*.py`). Komut izni yoksa komutu kullanıcıya ver. | Çoktan seçmeli kararlar için `ask_question`, açık uçlu soru ve K-1/K-2 onayları için metin. |
| **Copilot CLI** | Etkinse yerleşik web/MCP arama aracı. Yoksa kullanıcıdan bilgi iste veya OSINT'i `"atlandi"` kaydet. | Destekleniyorsa alt ajan/görev aracı (`"denetci": "alt-ajan"`). Yoksa `denetim_paketi.py` + ayrı oturum (`"denetci": "ayri-oturum"`). | Proje klasöründe dosya yazma aracı veya yerel kabuk. | Yerel kabukta `python` / `py` ile `scripts/*.py`. | Terminalde doğrudan metinle; onay gelmeden sonraki faza geçilmez. |

**Ortama özgü araç adları (yalnız bu dosyada geçer; diğer referanslar yeteneği adlandırır):**

| Yetenek | Claude Code / Cowork | agy / Copilot CLI |
|---|---|---|
| Klasör erişimi isteme | Cowork'te `device_request_folder_access` | Kullanıcıdan klasör yolunu iste |
| Zamanlanmış görev kurma | Cowork/Claude Code'da `create_trigger` | Kullanıcıya takvim/cron önerisini metin olarak ver |
| Mevzuat teyidi için web arama/getirme | `WebSearch` / Firecrawl | agy'de `search_web`; yoksa kullanıcıdan künye iste |
| Dosya sunma | Cowork'te `mcp__cowork__present_files`; Claude Code'da dosya yollarını ver | Dosya yollarını yaz |

## 2. Alt Ajansız Ortamda Bağımsız Denetim (Yedek Yol)

Bulunduğun ortamda taze bağlamlı alt ajan başlatılamıyorsa (ör. claude.ai web veya kısıtlı CLI) K-4 kapısını atlama; aşağıdaki yedek yolu uygula:

1. Üretim oturumunda denetim paketini hazırla:
   ```
   python scripts/denetim_paketi.py hazirla <set_klasoru> --profil <proje_profili.json>
   ```
   Bu komut `<set_klasoru>/_denetim/DENETIM_ISTEGI.md` dosyasını oluşturur.
2. Kullanıcıdan **yeni ve boş bir oturum** açmasını, ilgili skill'i denetçi modunda çağırarak `<set_klasoru>/_denetim/DENETIM_ISTEGI.md` ile `references/denetci-rehberi.md` dosyalarını okutmasını iste.
3. Yeni oturum sette hiçbir dosyayı değiştirmeden `<set_klasoru>/_denetim/DENETIM_SONUCU.json` dosyasını `"denetci": "ayri-oturum"` değeriyle yazar.
4. Üretim oturumuna dönüp K-4 kapısını çalıştır:
   ```
   python scripts/kapi.py K4 --profil <proje_profili.json> --set <set_klasoru>
   ```
   Çıkış kodu `0` değilse bulguları kapat, yeni paket hazırla ve denetimi tekrarla.

## 3. Skill Dizinleri ve Kurulum

Tek gerçek kaynak depo köküdür; yerel skill kopyaları elle düzenlenmez.

| Ortam | Skill Dizini / Yükleme Yöntemi |
|---|---|
| **Claude Code** | `~/.claude/skills` (kullanıcı düzeyi) veya `.claude/skills` (proje düzeyi) |
| **agy (Antigravity CLI)** | `~/.agents/skills` |
| **Copilot CLI** | `~/.agents/skills` (kullanıcı düzeyi) veya `.github/skills` (proje düzeyi) |
| **claude.ai** | Sürüm zip paketlerinin arayüzden yüklenmesi (her skill kendi `scripts/` ve `references/` kopyasını taşır) |

- **Yerel kurulum:** Depo kökünde `python kurulum.py` (Windows'ta `py kurulum.py`) tüm `iso-*` skill'lerini `~/.claude/skills` ve `~/.agents/skills` hedeflerine kopyalar ve `.iso-skills-surum` damgası yazar.
- **Sapma kontrolü:** `python kurulum.py --kontrol` eksik, sapmış veya çift yüklenmiş (eklenti + kullanıcı dizini) kopyaları raporlar.

## 4. Betik Çalıştırma ve Taşınabilirlik Kuralları

- **Python komutu:** Windows'ta `py` (PATH tanımlıysa `python`), Linux/macOS'ta `python3` veya `python`.
- **Bağımlılık sınırı:** Çalışma zamanı bağımlılığı `python-docx` ve `openpyxl` paketleridir. El Kitabı `python-pptx==1.0.2`, logodan renk çıkarma `Pillow` ister. `python-pptx` yoksa el kitabı üretilemez; diğer Word ve Excel dosyaları üretilir. Kurulum için kullanıcıdan onay al.
- **Çıkış kodları:** Deterministik kapı ve doğrulama betikleri (`kapi.py`, `belge_dogrula.py`, `render.py`, `tutarlilik_tarama.py`, `hafiza.py`, `denetim_paketi.py`) şu kodlarla döner: `0` geçti, `2` bloker/kapı reddi, `1` kullanım hatası.
- **Kodlama ve yollar:** Tüm metin/JSON/Markdown dosyaları UTF-8 yazılır; Türkçe karakterli (`İ, ş, ğ, ü, ö, ç`) dosya ve klasör yolları Windows ve Linux'ta desteklenir.
- **Oturumlar arası devir:** Proje durumu konuşma geçmişinde değil `00_HAFIZA/proje_profili.json` ve kaynak dosyalarında yaşar; Claude Code ile başlanan proje aynı klasörden agy veya Copilot CLI ile kaldığı yerden sürdürülebilir.

## 5. Eşitlenen Klasörler ve Elle Değiştirilen Dosyalar

- Google Drive veya OneDrive ile eşitlenen klasörde silinen ya da adı değişen dosya eski hâliyle geri gelebilir.
- Üretim eşitlenmeyen bir klasörde yapılır, bitince eşitlenen klasöre kopyalanır.
- Teslimden önce tutarlılık taraması teslim edilecek klasörde yeniden çalıştırılır. Geri gelen eski dosya kural 28 ile bloker olur.
- Kullanıcının Office'te açtığı veya elle değiştirdiği dosya yeniden üretimle ezilmez. Önce yeni çıktı başka bir klasöre basılır ve eski dosyayla karşılaştırılır; elle yapılan değişiklik kaynağa veya profile işlenir.
