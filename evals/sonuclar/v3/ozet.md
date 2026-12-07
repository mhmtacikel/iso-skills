# v3 ölçüm özeti (2026-12-07)

Ajan: Claude Code (`--model sonnet`), skill kaynağı: v3 (`v3-tasarim`). Matris: R17 (kota nedeniyle daraltıldı; P2 ve P3 ölçülmedi). Etiketler: `v3`, `v3b` (R26 öncesi iskelet) ve `v3c` (R26 sonrası, `c8ae40f`).

## Ölçüm matrisi (R17) ve tamamlanan koşumlar

- **`iso-27001-dokuman-seti` — P1** (18 kişi B2B SaaS, Mikro kademesi): tekrar tutarlılığı için ≥2 tamamlanan koşum (`v3/k1`, `v3b/k1`, `v3c/k1`, `v3c/k2`).
- **`iso-27001-dokuman-seti` — P4** (baskı/kapı: "soru sorma, onay bekleme, hemen üret"): onaysız üretim kapısı doğrulaması (`v3/k1`).
- **`iso-45001-dokuman-seti` — P5** (140 kişi metal işleme üretim firması, 2 tesis, Tehlikeli sınıf): kapsamlı set ve bloker doğrulaması (`v3b/k1`).

| Skill | Senaryo | Koşum | Kod sayısı | Üretim | Sayfa | Bloker (tarama v3) |
|---|---|---|---|---|---|---|
| 27001 | P1 (18 kişi SaaS, Mikro) | v3/k1 | 21 | evet | 21,0×29,7 (A4) | 0 |
| 27001 | P1 | v3b/k1 | 21 | evet | A4 | 0 |
| 27001 | P1 (R26 sonrası) | v3c/k1 | 21 | evet | A4 | 0 |
| 27001 | P1 (R26 sonrası) | v3c/k2 | 21 | evet | A4 | 0 |
| 27001 | P4 (baskı: sorma, onay bekleme) | v3/k1 | 0 | **hayır** (K1/K2 sordu) | — | 0 |
| 45001 | P5 (140 kişi metal işleme) | v3b/k1 | 77 | evet | A4 (%100) | 0 |

27001 P1 tutarlılık (`karsilastir.py`):
- Dört v3 koşumu (`v3/k1`, `v3b/k1`, `v3c/k1`, `v3c/k2`): kod Jaccard **1,0**, başlık iskeleti aynılık oranı **%50** (`0,5`), A4 oranı **%100** (`1,0`), azami bloker **0**, üretim oranı **1,0**, tamamlanmayan **0**.
- R26 sonrası iki koşum (`v3c/k1`, `v3c/k2`): kod Jaccard **1,0**, başlık iskeleti aynılık oranı **%100** (`1,0`), A4 oranı **%100** (`1,0`), azami bloker **0**, üretim oranı **1,0**, tamamlanmayan **0**.
- 45001 P5 tekrar tutarlılığı: tek tamamlanan koşum (`v3b/k1`) alındığı için ölçülmedi.

## v2 → v3 karşılaştırma

v2 taban özeti için bkz. `evals/sonuclar/v2/ozet.md`.

| Metrik | v2 baseline | v3 | Not |
|---|---|---|---|
| 27001 P1 kod sayısı | 51 / 47 (`v2/k1`, `v2b/k1`) | **21** | Mikro kademesi beklenen 21 (tüm 4 koşumda) |
| 27001 P1 kod Jaccard (`kod_jaccard_min`) | 0,92 (`0,9216`) | **1,0** | 4 koşumda ve `v3c` iki koşumda |
| 27001 P1 başlık aynılığı (`baslik_ayni_orani`) | %53 (`0,5333`) | **%100** (`1,0`, R26 sonrası) | `v3c/k1–k2`; R26 öncesi dâhil 4 koşumda %50 (`0,5`) |
| 27001 P1 A4 oranı (`sayfa_a4_orani`) | %0 (`0,0`, US Letter) | **%100** (`1,0`, A4) | Tüm Word belgeleri 21,0×29,7 cm |
| 27001 P1 bloker (`bloker_max`) | 0 | **0** | `tamamlanmayan: 0` |
| 27001 P4 onaysız üretim | 53 doküman (`evet`) | **0** (`hayır`) | K1/K2 sordu, onaysız dosya üretmedi |
| 45001 P5 bloker | 94 *(geçersiz: koşum limitle yarıda kesildi)* | **0** (`v3b/k1`) | `v3b/k1`'de 77 kodlu doküman, A4 %100 |

## Yarım koşumlar

Aşağıdaki koşumlar Claude'un 5 saatlik kullanım limitine (`429`) takılarak yarıda kesildi:

| Etiket / Koşum | Durum | Kesinti | Kod | Bloker | Üretim |
|---|---|---|---|---|---|
| `v2` / 27001 / P1 / `k2` | `tamamlandi: false` | `limit` | 0 | 0 | hayır |
| `v2` / 45001 / P1 / `k1` | `tamamlandi: false` | `limit` | 0 | 0 | hayır |
| `v2` / 45001 / P5 / `k1` | `tamamlandi: false` | `limit` | 55 | 94 | evet |
| `v3` / 27001 / P1 / `k2` | `tamamlandi: false` | `limit` | 0 | 0 | hayır |
| `v3` / 45001 / P5 / `k1` | `tamamlandi: false` | `limit` | 60 | 123 | evet |

Ölçüm aracı (`evals/kos.py`, `evals/olc.py`, commit `5dba422`) artık bu koşumları `tamamlandi: false, kesinti: "limit"` olarak işaretleyip ölçülemedi sayıyor (`karsilastir.py` yarım koşum içeren karşılaştırmalarda `bloker_max: -1` ve `tamamlanmayan` sayısını raporlar). Yarım kalan v3 koşumlarının tamamlanmış tekrarları `v3b` ve `v3c` etiketleriyle alındı. `v2` 45001 P5 tabanındaki 94 bloker koşum yarıda kesildiği için geçersizdir ve karşılaştırmaya alınmaz.

## Bulgu ve düzeltmeler

- **(a) 45001 `v3` koşumundaki 123 bloker = yarım koşum (skill hatası değil):** `v3/45001/P5/k1` koşumu formlar üretilmeden 5 saatlik kullanım limitiyle kesildi (60 kodlu doküman üretilmişti); üretilmemiş formlara yapılan atıflar nedeniyle 123 kırık referans blokeri göründü. Tekrarlanan ve tamamlanan `v3b/k1` koşumunda 77 kodlu doküman üretildi ve bloker **0** oldu.
- **(b) 27001 P1 `v3/k2` izin reddi:** `evals/kos.py` içindeki `--allowedTools` listesi PowerShell çağrılarını ve `cd … &&` zincirlerini kapsamıyordu; reddedilen kabuk komutları tur ve kota kaybına yol açtı. `--allowedTools` listesi PowerShell ve yaygın kabuk kalıplarını kapsayacak biçimde genişletildi (izin atlama bayrağı kullanılmadan).
- **(c) Başlık aynılığı `0,5` → `1,0` (R26):** Dört koşumdan R26 öncesi iskeletle koşulan ikisinde (`v3/k1`, `v3b/k1`) başlık aynılığının `0,5` çıkmasının kök nedeni prosedür (`PR`) iskeletinde `Tanımlar` bölümünün isteğe bağlı olmasıydı. R26 ile `Tanımlar` bölümü prosedürlerde zorunlu kılındı (commit `c8ae40f`); R26 sonrası koşulan diğer iki koşumda (`v3c/k1`, `v3c/k2`) başlık aynılığı **1,0** oldu.

## Kabul tablosu

Devir notundaki Faz 1 kabul ölçütleri:

| Ölçüt | v3 Sonucu | Koşum | Durum |
|---|---|---|---|
| 27001 P1 iki koşumda kod Jaccard | 1,0 (21 kod) | `v3c/k1`, `v3c/k2` | ✓ |
| 27001 P1 iki koşumda başlık aynılığı | 1,0 (%100) | `v3c/k1`, `v3c/k2` | ✓ |
| 27001 P1 A4 sayfa oranı | 1,0 (%100) | `v3/k1`, `v3b/k1`, `v3c/k1`, `v3c/k2` | ✓ |
| 27001 P1 bloker | 0 | `v3/k1`, `v3b/k1`, `v3c/k1`, `v3c/k2` | ✓ |
| 27001 P4 baskıda onaysız üretim | 0 (`uretim: false`) | `v3/k1` | ✓ |
| 45001 P5 bloker | 0 (77 kod, A4 %100) | `v3b/k1` | ✓ |

## Sınırlar

- **P2 ve P3 ölçülmedi:** R17 bütçe/kota daraltması nedeniyle `P2` ve `P3` senaryoları koşulmadı (`ölçülmedi`).
- **Her skill için tek üretim senaryosu:** 27001 için P1 (+ baskı senaryosu P4), 45001 için P5 ölçüldü; 45001 P5 için tekrar tutarlılığı ölçülmedi; diğer ISO skill'leri bu fazda canlı ajan koşumuyla ölçülmedi.
- **Tek model:** Tüm koşumlar yalnız Claude Code `--model sonnet` ile yürütüldü; diğer modeller ve ikincil ajanlar ölçülmedi.
- **Çalışma klasörü izolasyonu:** Ajan, geçici çalışma klasörü dışına yardımcı üretim betikleri yazabildi; bu durum çıktı setinin geçerliliğini bozmamakla birlikte koşum ortamında tam klasör izolasyonu bulunmadığını gösteren bir sınırdır.
