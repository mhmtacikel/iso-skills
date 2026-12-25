# Süreç Temelli Yapı (4.0) Implementation Plan

> **For agentic workers:** Bu plan `superpowers:executing-plans` ile oturum içinde uygulanır (danışman alt ajan istemedi). Adımlar `- [ ]` ile izlenir.

**Goal:** Tek süreç tanımından kart, KPI takibi, madde matrisi ve denetim sunumu üreten; yeni kodları, iki dili ve logo paletini destekleyen motor.

**Architecture:** Süreç verisi `00_HAFIZA/surecler/*.json` içindedir; `surec.py` okur ve doğrular, çıktı motorları (`ys_docx`, `ys_xlsx`, `ys_pptx`) yalnız bu veriyi çizer. Etiketler `ys_dil.py`, renkler `ys_kimlik.py` üzerinden gelir. Ortak dosyalar `_ortak/scripts`'te yazılır, `senkron.py` ile dağıtılır.

**Tech Stack:** Python 3.12, python-docx, openpyxl, python-pptx 1.0.2, Pillow, pytest

**Spec:** `docs/superpowers/specs/2026-12-24-surec-temelli-yapi-design.md`

## Global Constraints

- Kod biçimi `YS-[TÜR]-[NO]` / `YS-[KIS]-[TÜR]-[NO]`; KIS: BG KV KY ÇY İG İS HY YZ MM; yeni türler SK, SN.
- Eski `BGYS-PR-09` ve noktalı `YS.KV.PR.03` okunur; `evals/sonuclar`, `DEGISIKLIKLER.md`, `docs/` değiştirilmez.
- `sema_surum` "1"; `surecler`, `dil`, `kurumsal_kimlik.palet` isteğe bağlı; eski profiller geçerli.
- `python-pptx` ve `Pillow` yoksa Word/Excel üretimi sürer (geç import, Türkçe hata iletisi).
- Metin kontrastı ≥ 4,5:1; sunum gövdesi ≥ 12 pt; dosyalar UTF-8.
- Kişi adı yazılmaz; ölçülmemiş değer uydurulmaz; müşteri verisi repoya girmez.
- Commit yalnız `surec-temelli-yapi` dalında; push, etiket, kurulum yok.

## Review Focus

1. Süreç kaydı olmayan eski proje K2/K4'ten geçer: yeni denetim yalnız uyarı verir (T8).
2. Aylık ölçüm girilmiş YS-FR-06 yeniden üretilir: ölçümler korunur, eşleşmeyen KPI varsa üretim durur (T7).
3. Tek renkli, saydam veya çok açık renkli logo: okunur palet çıkar (T5).
4. `KY`/`KV` karışması: kod yanındaki ad ana listeyle uyuşmazsa bloker (T8).
5. Uzun süreç adı veya 6'dan çok kontrol: slaytta taşma yok, sonraki slayta geçer (T9).

## Görevler

### Task 1: Kod okuma
**Files:** `_ortak/scripts/{hafiza,ys_docx,tutarlilik_tarama}.py`; Test `tests/test_kod.py`
**Produces:** `hafiza.STANDART_KISALTMA: dict[str,str]` (kısaltma → standart kodu), `hafiza.kod_coz(kod) -> dict | None` (`onek, kisaltma, tur, no, alt`).
- [ ] Test: `kod_coz("YS-BG-PR-09") == {"onek":"YS","kisaltma":"BG","tur":"PR","no":"09","alt":""}`; `BGYS-PR-09`, `YS.KV.PR.03`, `YS-SK-06`, `YS-FR-01-01` çözülür; `YS-XX-PR-01` → None; metin deseni `YS-BG-PR-09` içinde yalnız tam kodu bulur; `Kimlik(kod="YS-BG-PR-09").tur_kodu == "PR"`
- [ ] Kırmızı → uygula → yeşil → commit

### Task 2: Kod geçişi
**Files:** `araclar/kod_gecir.py` (`--onek`), `skills/**`, `_ortak/**`, `tests/**`
**Produces:** `kod_gecir.onek_gecir(metin) -> (metin, sayı)`; eski→yeni ön ek tablosu.
- [ ] Test: `BGYS-PR-09`→`YS-BG-PR-09`, `BGYS-PL-01..03`, `İSYS-FR-06 X.xlsx` geçer; düz `BGYS` sözcüğü ve `YS-PR-01` değişmez; ikinci geçiş 0 değişiklik
- [ ] Bütün skill'lerde uygula; eski kod atfı 0 (tarihçe hariç); bütün testler ve 9 üreteç; commit

### Task 3: Süreç tanımı
**Files:** Create `_ortak/scripts/surec.py`, `surec.ornek.json`; Modify `hafiza.py`, `senkron.py`; Test `tests/test_surec.py`
**Produces:** `surec_oku(yol) -> dict`, `surec_dogrula(s) -> list[str]`, `surecleri_yukle(proje_koku, profil) -> list[dict]`, `kpi_durumu(kpi, deger) -> str`, `hedef_metni(kpi, alan, dil) -> str`.
- [ ] Test: örnek geçerli; sahipsiz, KPI'sız, yalnız "İş sonucu" KPI'lı ve 5 KPI'lı süreç hata verir; `kpi_durumu`: None→"Ölçüm yok", 95/95→"Hedefte", 92→"Uyarı", 89→"Hedef dışı", ters yönde 48/30/45→"Hedef dışı"; hedef 100 % → "%100"
- [ ] Kırmızı → uygula → yeşil → senkron → commit

### Task 4: Dil
**Files:** Create `_ortak/scripts/ys_dil.py`, `dil.json`; Modify `ys_docx.py`, `ys_xlsx.py`, `belge_dogrula.py`, `render.py`, `iskeletler.json`, `tutarlilik_tarama.py`; Test `tests/test_dil.py`
**Produces:** `etiket(anahtar, dil="tr") -> str` (eksikse `KeyError`), `turkce_kalinti(metin, istisnalar) -> list[str]`.
- [ ] Test: `dil.json`'da her anahtar iki dilde; İngilizce belge `en-GB`, antet/altbilgi İngilizce, `Kimlik.dosya_adi()` == `YS-PR-01 EN Risk Management.docx`; Türkçe cümle bloker, istisna adı geçer; Türkçe çıktı değişmez
- [ ] Kırmızı → uygula → yeşil → senkron → commit

### Task 5: Palet
**Files:** Create `_ortak/scripts/ys_kimlik.py`; Modify `hafiza.py`, `ys_docx.py`, `ys_xlsx.py`, `render.py`; Test `tests/test_kimlik.py`
**Produces:** `palet_cikar(logo_yolu) -> dict` (`ana, vurgu, zemin, cizgi`), `kontrast(a, b) -> float`, `profil_paleti(profil) -> dict | None`.
- [ ] Test: iki renkli logo iki rengi bulur; tek renk, saydam zemin, açık sarı logo → ana ve vurgu beyaz üstünde ≥ 4,5; aynı logo aynı palet; onaysız palet kullanılmaz; palet yoksa bugünkü renkler
- [ ] Kırmızı → uygula → yeşil → senkron → commit

### Task 6: Word: süreç kartı ve onay yeri
**Files:** `ys_docx.py`, `iskeletler.json`, `belge_dogrula.py`, `render.py`; Test `tests/test_surec_karti.py`, `test_ys_docx_profil.py`
**Produces:** `surec_karti(surec, kimlik, **kw) -> YSBelge`; `render.py --surec <json>`.
- [ ] Test: SK kapaksız, 7 bölüm sırayla, ilgili doküman köprülü; EK/PR/PN'de onay yalnız kapakta; PL/SK sonda tablo; TL sonda tek satır; FR'de yok; hiçbir alt bilgide "Hazırlayan" yok
- [ ] Kırmızı → uygula → yeşil → senkron → commit

### Task 7: Excel düzeni ve KPI dosyası
**Files:** `ys_xlsx.py`; Create `_ortak/scripts/kpi_takip.py`; Modify 9 `kayitlar_*.py`; Test `tests/test_kpi.py`, `test_kayitlar.py`
**Produces:** `ys_xlsx.BASLIK_SATIRI = 4`; `kpi_takip.uret(profil, surecler, yol, yil) -> str`.
- [ ] Test: başlık 4. satır, dondurma `A5`, A4 yatay, `print_title_rows`, altbilgi; üreteç formülleri ilk veri satırından başlar; KPI satırları süreçlerle bire bir; boş ölçüm "Ölçüm yok"; yeniden üretimde ölçüm korunur, silinen KPI'nın ölçümü varsa `ValueError` ve dosya değişmez
- [ ] Hedef üreteçleri YS-FR-06'ya taşınır; bütün üreteçler; senkron; commit

### Task 8: Madde karşılama ve kapılar
**Files:** Create `_ortak/scripts/madde_matrisi.py`, 9 × `assets/maddeler.json`; Modify `kapi.py`, `tutarlilik_tarama.py`, `denetim_paketi.py`; Test `tests/test_madde.py`, `test_kapi.py`
**Produces:** `matris_kur(profil, surecler, maddeler) -> list[dict]`, `karsiliksizlar(matris) -> list[str]`, `uret(...) -> str`.
- [ ] Test: her `maddeler.json` standardın bütün 4–10 maddelerini içerir (10002 kendi yapısı), 27001 + 93, 27701:2025 + 78, 42001 + 38 kontrol; karşılıksız madde K2'yi durdurur, gerekçeli hariç geçer; kanıt tarihi yoksa "Uygulanıyor" olmaz; eski proje geçer ve uyarır; kırık köprü ve kod-ad uyuşmazlığı bloker
- [ ] Kırmızı → uygula → yeşil → senkron → commit

### Task 9: Görsel ve sunum
**Files:** Create `_ortak/scripts/ys_gorsel.py`, `ys_pptx.py`; Modify `requirements-dev.txt`, `senkron.py`; Test `tests/test_sunum.py`
**Produces:** `surec_haritasi(slayt, surecler, palet, hedefler)`, `gorsel_tarifi(profil, surecler) -> str`, `sunum_uret(profil, surecler, matris, yol) -> str`.
- [ ] Test: madde sırası 4→10 sonra Ek A; başlık yer tutucusu dolu; punto ≥ 12; köprüler çözülür; şekiller slayt içinde; 7 kontrol → 2 slayt; aynı girdi aynı şekiller; tarifte firma adı yok
- [ ] Kırmızı → uygula → yeşil → senkron → commit

### Task 10: Referanslar ve süreç kütüphanesi
**Files:** 9 × `assets/surec_kutuphanesi.json`, `_ortak/references/*.md`, 9 × `dokuman-listesi.md` ve `SKILL.md`, `surec-ve-risk.md`; Test `tests/test_kutuphane.py`
- [ ] Test: her kütüphane şemaya uyar, madde numaraları `maddeler.json`'da var; "Sayısal beklenti" ve "Mikro 5–8" kalmamış; `dogrula.py` 0 hata
- [ ] Uygula; tam doğrulama; commit → İP-4 pilotu
