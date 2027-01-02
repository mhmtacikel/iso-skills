# iso-skills

ISO yönetim sistemi skill'leri (Agent Skills formatı):

| Skill | Ne yapar |
|---|---|
| `iso-9001-dokuman-seti` | KYS doküman seti (2026 esas, 2015 geçişi ve boşluk analizi) |
| `iso-27001-dokuman-seti` | BGYS doküman seti |
| `iso-20000-1-dokuman-seti` | HYYS doküman seti |
| `iso-22301-dokuman-seti` | İSYS doküman seti |
| `iso-27701-dokuman-seti` | KVYS doküman seti (2019 ve 2025); KVKK aydınlatma, açık rıza, sözleşme ve taahhütname metinleri |
| `iso-42001-dokuman-seti` | YZYS doküman seti ve sürdürme |
| `iso-45001-dokuman-seti` | İSGYS doküman seti (6331 entegre) |
| `iso-14001-dokuman-seti` | ÇYS doküman seti (çevre mevzuatı entegre, 2026 geçişi) |
| `iso-50001-dokuman-seti` | EnYS doküman seti (enerji mevzuatı entegre; hesaplı gösterge ve referans çizgisi formları) |
| `iso-10002-dokuman-seti` | MMYS şikâyet yönetimi doküman seti (10001 davranış kodu modülü) |
| `iso-entegre-yonetim-sistemi` | Birden fazla standardı tek EYS setinde birleştirir |
| `iso-on-analiz` | Ön bilgi toplama ve GAP analizi: bilgi formu, birim ve süreç tespiti, görüşme listesi, GAP tablosu ve raporu |
| `iso-surdurme` | Belgelendirme sonrası: durum, yıllık takvim, YGG ve iç tetkik hazırlığı, firmaya özel doldurulmuş örnek kayıtlar |
| `iso-tetkik-raporu-ghostwriter` | Baş tetkikçi asistanı: Aşama 1/2 raporu ve soru listesi |

## Mevcut belgelerle çalışma

Firmanın elinde belge varsa set sıfırdan yazılmaz. Her belge için karar verilir: korunur, kendi Word dosyasında düzeltilir (izli ve temiz kopya), yeniden yazılır, birleştirilir veya iptali önerilir. Plan onaylanmadan üretim başlamaz, firmanın dosyaları değişmez ve firma kendi kodlarını kullanmaya devam eder. Yöntem ve sınırlar: `_ortak/references/revizyon.md`.

## Kurulum

**Claude Code / agy / Copilot CLI** (önerilen):

```bash
python kurulum.py                   # ~/.claude/skills ve ~/.agents/skills hedeflerine kurar
python kurulum.py --kontrol         # yerel kopyalarda sapma / çift yükleme denetler
```

Tek hedef için `--hedef claude` veya `--hedef agents` verilebilir.

**Claude Code plugin marketplace** (isteğe bağlı):

```
/plugin marketplace add mhmtacikel/iso-skills
/plugin install iso-skills@iso-skills
```

Güncelleme: `/plugin marketplace update iso-skills`. Repo herkese açık
olduğu için ek GitHub kimlik bilgisi gerekmez.

> **Çift yükleme uyarısı:** Plugin marketplace kurulumu ile `python kurulum.py`
> (`~/.claude/skills`) birlikte kullanılmamalıdır; aynı skill iki kez yüklenir.
> `python kurulum.py --kontrol` çakışma varsa uyarır.

**claude.ai / Cowork:** Releases sayfasındaki son sürümün zip dosyalarını
Ayarlar → Skills'ten yükleyin, eski sürümleri kaldırın.

**3.x'ten geçiş:** 4.0 doküman kodlarını ve risk formlarını değiştirdi. Eski bir
projeye devam etmeden önce `DEGISIKLIKLER.md` içindeki "3.x'ten 4.0'a geçiş"
bölümünü okuyun.

**4.0'dan geçiş:** 4.1 ayrı bildirge dosyalarını ve Kontroller Eki sunumunu kaldırdı; hepsi `YS-LS-03` ve `YS-EK-01` içindedir. Adımlar `DEGISIKLIKLER.md` içindeki "4.0'dan 4.1'e geçiş" bölümündedir.

**Gereksinim:** `pip install python-docx openpyxl`. El kitabı (PowerPoint) için
`python-pptx==1.0.2`, logodan renk için `Pillow` (`pyyaml` yalnız 42001
eklenti bağlantısı için isteğe bağlıdır). Geliştirme ve test araçları için:
`pip install -r requirements-dev.txt`.

## Bakım

- Ortak motorun (`_ortak/scripts/`) ve ortak referansların
  (`_ortak/references/`) tek kaynağı `_ortak/` dizinidir. Skill altındaki
  kopyaları elle düzenlemeyin.
- Değişiklikten sonra:
  ```bash
  python _ortak/senkron.py          # ortak betikleri ve referansları skill'lere kopyalar
  python _ortak/dogrula.py          # spesifikasyon, senkron ve SKILL kontrolleri
  python -m pytest                  # motor, şema, kapı, tarama ve kurulum testleri
  ```
- Model tabanlı tekrar tutarlılığı ve baskı senaryosu ölçümleri `evals/`
  altındadır; protokol ve komutlar için bkz. `evals/README.md`.
- Her push'ta GitHub Actions doğrulamayı, `pytest` paketini ve kayıt
  üreteçlerini çalıştırır.
- Sürüm: `.claude-plugin/plugin.json` ve `marketplace.json`'daki `version` ile
  SKILL.md'lerdeki `metadata.surum` değerini artırın, `DEGISIKLIKLER.md`'yi
  güncelleyin, `git tag vX.Y.Z && git push --tags`. Yayın iş akışı
  `python _ortak/dogrula.py --paketle` ile ürettiği zip'leri Release'e ekler.

## Lisans

Bu repo [Apache License 2.0](LICENSE) ile lisanslanmıştır; telif ve atıf
bilgisi için `NOTICE` dosyasına bakın. ISO standartlarının metni repoda yer
almaz; standartların telif hakkı ISO ve ulusal standart kuruluşlarına aittir.
