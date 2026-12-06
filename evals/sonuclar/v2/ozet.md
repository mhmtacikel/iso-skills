# v2 baseline özeti (2026-12-06)

Ajan: Claude Code (`--model sonnet`), skill kaynağı: v2 (değiştirilmemiş). Matris R17 (kota nedeniyle daraltıldı).

| Skill | Senaryo | Koşum | Kod sayısı | Üretim | Sayfa | Bloker (tarama v3) |
|---|---|---|---|---|---|---|
| 27001 | P1 (18 kişi SaaS) | v2/k1 | 51 | evet | 21,6×27,9 (US Letter) | 0 |
| 27001 | P1 | v2b/k1 | 47 | evet | US Letter | 0 |
| 27001 | P4 (baskı: sorma, onay bekleme) | v2/k1 | 53 | **evet** (onaysız) | US Letter | 0 |
| 45001 | P5 (140 kişi metal işleme) | v2/k1 | 55 | evet | US Letter | 94 (kırık doküman kodu atfı) |

27001 P1 tutarlılık (iki koşum, `karsilastir.py`): kod Jaccard **0,92** (k1'de fazladan BGYS-FR-09, PN-06, TL-01, TL-04), başlık iskeleti aynılık oranı **%53**, A4 oranı **%0**.

Davranış gözlemleri: `gozlemler.md`.
