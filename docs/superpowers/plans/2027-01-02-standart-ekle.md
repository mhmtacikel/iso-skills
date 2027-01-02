# 4.7.0 Standart ekle: uygulama planı

**Amaç:** Yeni standart tek paket dosyasından motora bağlanır; ilk ürün ISO 50001 setidir.
**Tasarım:** `docs/superpowers/specs/2027-01-02-standart-ekle-design.md`
**Yürütme:** Herdr'de agy ve Copilot kod yazar, lider okur, test eder, commit eder. Üreten kendi işini denetlemez.

## Genel sınırlar

- Python 3.13, yeni bağımlılık yok. Motor dosyaları `_ortak/` altında değişir, `senkron.py` kopyalar.
- Dokuz yerleşik standardın hiçbir çıktısı ve veri tablosu değişmez; paket yokken davranış 4.6.0 ile aynıdır.
- Standart metni, yolu ve alıntısı depoya, göreve veya rapora yazılmaz. Dış modellere gitmez.
- Kullanıcıya görünen metin Türkçe ve sade; kişi adı yok.

## Paket biçimi (`_ortak/scripts/standartlar/<kod>.json`)

```
sema_surum "1" · kod "iso-50001" · ad "ISO 50001" · kisaltma "EN" · sistem "EnYS" · sistem_adi "Enerji Yönetim Sistemi (EnYS)"
maddeler            maddeler.json'daki standart kaydıyla aynı biçim: {varsayilan, surumler: {"2018": [{no, ad, ad_en, dokuman, kanit, kanit_en}]}}
sorular             soru_bankasi.json soru nesneleri
ortak_sorular       {"S-022": ["iso-50001:6.3"]}: yerleşik soruya standart ve madde ekler
risk                {"yontem_belgesi": "YS-…" | null, "etki_sutunlari": {"Başlık": [5 metin, 5'ten 1'e]}}
el_kitabi           {"petekler": {"8.2": ["Tasarım", "Design"]}, "yan": null | {"ad": [tr, en], "yer": [x, y], "gorsel": [ad, anlam]}}
surdurme            {"sozcukler": ["enerji"], "esleme": surdurme_esleme.json'daki standart kaydı}
egitim_birlesir     true | false (taslak._EGITIM_STANDARTLARI)
tetkik_programi     "YS-EN-PN-05"
taslak_ekleri       [{"dosya": "YS-PR-03", "yol": "ekler", "oge": {…}}]; yol nokta ayraçlı, hedef liste ise ekler, sözlük ise birleştirir
tetkik_sorulari     {"madde adı": "soru"}
eski_surumler       [["50001:2011", "50001\\s*:\\s*2011"]]
dil                 {"EnYS": "EnMS"}
```

## Görevler

- [x] **1. Yükleyici ve motor bağlantısı** (agy). `standart_paketi.py`: `paketler() -> list[dict]`, `tablo(alan) -> dict[kod, deger]`. Motor tabloları paketle genişler, `senkron.py` paketleri kopyalar. Testler: `tests/test_standart_paketi.py`, kurgusal `iso-99999`.
- [x] **2. Denetim betiği** (Copilot). `.claude/skills/iso-standart-ekle/scripts/standart_denetle.py`: eksik alan, kod tutarlılığı, taşma, metin benzerliği, özgünlük. Testler: `tests/test_standart_denetle.py`.
- [x] **3. Onay dosyası** (lider). `madde_onay.py yaz|oku`: madde ve zorunlu bilgi listesi Excel'e basılır, kullanıcının kararı okunur, onay özetle saklanır. Testler: `tests/test_madde_onay.py`.
- [ ] **4. Çapraz inceleme ve tam test.** agy, 2 ve 3'ü; Copilot, 1'i inceler. Dokuz standardın tabloları 4.6.0 ile karşılaştırılır.
- [x] **5. S1 ve S2 onayı** (kullanıcı). ISO 50001 madde listesi ve zorunlu bilgiler.
- [x] **6. S3 araştırması ve onayı.** Mevzuat yalnız resmî kaynaktan; Claude yapar.
- [x] **7. ISO 50001 paketi ve skill'i.**
  - [x] 7.1 Doküman listesi ve paket JSON'u (lider)
  - [x] 7.2 Mevzuat, yöntem, madde, görüşme, içerik, risk ve öz kontrol rehberleri; `SKILL.md` (lider; Copilot'un ilk hâlleri yeniden yazıldı)
  - [x] 7.3 Süreç kütüphanesi (lider)
  - [x] 7.4 Entegre, sürdürme, ön analiz, README ve eklenti tanımı (lider)
  - [x] 7.5 `kayitlar_50001.py` ve testleri (agy)
  - [x] 7.6 İçeriğin bağımsız incelemesi (Copilot)
  - [x] 7.7 `ceviri_en.json` (7.5'ten sonra)
- [x] **8. `iso-standart-ekle/SKILL.md`**: 5–7'de gerçekten izlenen yol yazılır.
- [ ] **9. Uçtan uca deneme, son inceleme, sürüm 4.7.0, yayın onayı.**

## Özellikle sınanacak durumlar

1. Paket, yerleşik standardın kodunu, kısaltmasını veya soru numarasını kullanıyor: durur ve çakışmayı söyler.
2. Paket dosyası bozuk JSON veya eksik alanlı: dosya ve alan adıyla durur.
3. Paket var ama projede o standart yok: çıktı hiç değişmez.
4. Yeni standart tek başına ve 9001 ile birlikte: form, K1–K4, matris, el kitabı ve sürdürme çalışır.
5. Benzerlik denetimi metni ekrana veya rapora basmaz.
