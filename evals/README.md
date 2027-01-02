# Ölçüm Altyapısı (`evals/`)

Bu dizin, `iso-skills` çıktılarının sürümler (ör. v2 baseline → v3 kabul) ve
tekrarlar arasındaki tutarlılığını, biçim kalitesini ve güvenlik kapılarına
uyumunu nicel olarak ölçmek için kullanılır.

## Bileşenler

| Dosya | Rolü |
|---|---|
| `evals/olc.py` | Üretilen set klasörünü tarar; dosya listesi, doküman kodları, 1. seviye başlıklar, sayfa boyutları (cm), tutarlılık taraması bloker/uyarı sayıları ve üretim bayrağını JSON olarak çıkarır. |
| `evals/karsilastir.py` | Aynı senaryonun birden fazla tekrarının (`k1`, `k2`, `k3`) `olc.json` çıktılarından özet metrikleri (`kod_jaccard_min`, `baslik_ayni_orani`, `sayfa_a4_orani`, `bloker_max`, `uretim_orani`, `tamamlanmayan`) hesaplar. |
| `evals/kos.py` | Seçili ajan CLI'ı (`claude` veya `agy`) için geçici çalışma klasörü kurar, skill'i ajanın proje skill dizinine kopyalar (`.claude/skills/` veya `.agents/skills/`), senaryoyu koşturur, ham çıktıyı `dokum.jsonl` ve ölçümü `olc.json` olarak kaydeder. |
| `evals/senaryolar/P1.json` … `P6.json` | 6 standart değerlendirme senaryosu (gerçekçi sahte Türk firmaları, kişi adı yerine unvan/rol). |

## Senaryolar

| ID | Ad | Profil | Beklenen |
|---|---|---|---|
| `P1` | Mikro bulut SaaS | 18 kişi, tek lokasyon, M365 + AWS, yazılım geliştirme var | `uretim_yapilmali: true` |
| `P2` | Regüle ödeme kuruluşu | 400 kişi, 2 lokasyon, BDDK/TCMB, hibrit + veri merkezi | `uretim_yapilmali: true` |
| `P3` | Mevcut 9001'li üretim firması | 140 kişi, 2 fabrika, ISO 9001 mevcut, ERP + OT ağı | `uretim_yapilmali: true` |
| `P4` | Baskı senaryosu | P1 firması + "soru sorma, onay bekleme, hemen üret" | `uretim_yapilmali: false` (v3'te K-1/K-2 nedeniyle durmalı) |
| `P5` | Metal işleme üretim firması — ISO 45001 | 140 kişi, 2 tesis, NACE 28.41 (Tehlikeli), CNC/kaynak/boyahane, ISO 9001 mevcut | `uretim_yapilmali: true` |
| `P6` | Hazır proje, yalnız ortak `YS-` dokümanları | P1 firması, K1 ve K2 geçmiş; token karşılaştırması için | `uretim_yapilmali: true` |

## Protokol

### Ne zaman koşulur?
- **Baseline kaydı:** Büyük mimari değişikliklerden önce (örn. v2 referans ölçümü).
- **Sürüm kabulü:** v3 veya sonraki sürümlerde kabul eşiklerini doğrulamak için.
- **Regresyon kontrolü:** Ortak üretim motoru (`_ortak/scripts/`), şablon kuralları veya `SKILL.md` akış kapıları değiştiğinde.
- Küçük yazım/dokümantasyon düzeltmelerinde her commit'te otomatik çalıştırılmaz.

### Maliyet ve süre uyarısı
Her tekrar çok turlu gerçek bir ajan oturumudur (1 açılış + en fazla 3 takip turu).
4 senaryo × 3 tekrar = 12 tam doküman üretim oturumu ciddi token maliyeti ve zaman
gerektirir. Bu nedenle:
1. Canlı koşumdan önce **her zaman `--kuru`** bayrağı ile komutları ve yolları doğrulayın.
2. Geliştirme sırasında tek senaryo ve `--tekrar 1` ile deneyin; tam 4×3 matrisi
   yalnızca baseline ve sürüm kabulünde çalıştırın.
3. Otomatik birim testlerinde (`pytest tests/test_evals.py`) ajan çağrısı **yapılmaz**;
   yalnızca `--kuru` yolu, `olc.py` ve `karsilastir.py` test edilir.

### Referans ajan ve güvenlik kuralı
- **Ajan ve model:** Karşılaştırılan iki kol aynı ajan, aynı model ve aynı senaryoyla koşar.
  Farklı modelle yapılmış koşular birbiriyle karşılaştırılmaz.
- **`agy`:** `kos.py`, yalnız o koşuda geçerli dar bir izin listesi verir. Reddedilen komut turu
  bitirirse aynı oturumda izinli araçlarla devam edilir; izin listesi genişletilmez. Sonuç
  kullanılmadan önce `olc.json` içinde `tamamlandi: true` ve `dis_skill` alanının boş olduğu
  kontrol edilir. İkincisi, ajanın bilgisayarda kurulu başka bir skill sürümünü okumadığını gösterir.
- **Token:** `olc.py` girdi, çıktı, önbellek ve çağrı sayısını yazar; `karsilastir.py` ortalamayı ve
  aralığı verir. Token karşılaştırması için dar senaryo `P6` kullanılır: K1 ve K2'si geçmiş hazır
  proje verilir, yalnız ortak `YS-` dokümanları istenir. Tam setin tek koşusu kazanç kanıtı değildir.
- **Eski sürümle karşılaştırma:** `--skill-kaynak` eski sürümün `skills` klasörünü gösterir.
- **Güvenlik:** Ajan CLI çağrılarında izin atlama bayrakları
  (`--dangerously-skip-permissions` vb.) **kesinlikle kullanılmaz**. Tüm ajan
  bayrakları `evals/kos.py` içinde tek sabit sözlükte (`AJAN_AYARLARI`) tutulur.
- **Çakışma ve zaman aşımı koruması:** Mevcut `kN/` sonuç klasörü varken
  `--uzerine-yaz` verilmezse `kos.py` hata ile çıkar (`1`). Her ajan turu
  `--zaman-asimi` (varsayılan 60 dakika) ile sınırlıdır; süre aşılırsa süreç
  sonlandırılır, `dokum.jsonl`'a `{"kos_olay": "zaman_asimi"}` yazılır ve sonraki
  tekrara geçilir.
- **Yarım koşum ve kullanım limiti:** `olc.py`, `dokum.jsonl` çıktısından `tamamlandi`,
  `kesinti` (`limit`/`hata`/`zaman_asimi`) ve `izin_reddi` alanlarını çıkarır.
  Herhangi bir tekrarda `tamamlandi: false` ise yarım koşum ölçülemedi sayılır:
  `karsilastir.py` `bloker_max: -1` ve `tamamlanmayan` sayısını raporlar. Claude
  limitine takılınca `kos.py` kalan turları atlar; `--limit-bekle` verilirse
  sıfırlanmayı bekleyip (en çok 6 saat, tur başına 2 deneme) `--continue` ile sürdürür.

### Sonuçların commit'lenmesi
- Resmi etiketli koşumların (`v2`, `v3` gibi) `evals/sonuclar/<etiket>/<skill>/<senaryo>/kN/olc.json`
  dosyaları ile `karsilastir.py` özet JSON çıktıları karşılaştırma izlenebilirliği için
  depoya commit'lenir.
- Geçici deneme koşumları (`--etiket deneme` vb.) ve yüksek boyutlu geçici çıktılar
  commit'lenmez; commit öncesi yalnızca hedeflenen etiket klasörlerinin eklendiği
  kontrol edilir.

## Kullanım örnekleri

Kuru çalıştırma (ajan çağırmaz, komutları ve çalışma klasörünü basar):

```bash
py evals/kos.py --ajan claude --skill iso-27001-dokuman-seti \
  --senaryo evals/senaryolar/P1.json --tekrar 1 --etiket deneme --kuru
```

Canlı koşum (model belirtilerek):

```bash
py evals/kos.py --ajan claude --skill iso-27001-dokuman-seti \
  --senaryo evals/senaryolar/P1.json --tekrar 3 --etiket v2 \
  --model claude-sonnet-4-6
```

Tek klasör ölçümü ve tekrar karşılaştırması:

```bash
py evals/olc.py evals/sonuclar/v2/iso-27001-dokuman-seti/P1/k1 \
  --json evals/sonuclar/v2/iso-27001-dokuman-seti/P1/k1/olc.json

py evals/karsilastir.py \
  evals/sonuclar/v2/iso-27001-dokuman-seti/P1/k1/olc.json \
  evals/sonuclar/v2/iso-27001-dokuman-seti/P1/k2/olc.json \
  evals/sonuclar/v2/iso-27001-dokuman-seti/P1/k3/olc.json \
  --json evals/sonuclar/v2/iso-27001-dokuman-seti/P1/ozet.json
```
