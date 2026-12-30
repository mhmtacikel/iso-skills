# iso-surdurme (4.2.0) ortak sözleşme

Bu dosya işi paylaşan ajanların uyduğu arayüzdür. Değişiklik gerekiyorsa ekip liderine yazılır, tek taraflı değiştirilmez.

## Amaç

Teslim edilmiş yönetim sistemi setini yaşatmak: durum, takvim, hazırlık ve firmaya özel doldurulmuş örnek kayıtlar. Örnekler uygulayıcıya öğretir; gerçek kayıt değildir.

## Değişmez kurallar

1. Setteki asıl form değişmez. Örnekler yalnız `<proje>/05_ORNEKLER/` altına yazılır.
2. Örnek dosya adı `ÖRNEK - <asıl dosya adı>`. Her sayfada "ÖRNEKTİR, KAYIT DEĞİLDİR" bandı, her veri satırında `[ÖRNEK]`, numaralarda `ÖRN-` ön eki bulunur. İmza ve onay alanı boş kalır.
3. Kişi adı yok, yalnız unvan. Unvan, sistem ve süreç profilde bulunur.
4. Gerçekleşmemiş tetkik, YGG veya DÖF gerçek kayıt gibi yazılmaz. `hazirlik` çıktısında bulgu, karar ve sonuç alanları boştur.
5. Mevcut tarama kuralları gevşetilmez.
6. ISO metni kopyalanmaz; madde numarası ve kendi cümlemizle özet yazılır.
7. Yeni Python bağımlılığı eklenmez.
8. `dil: "en"` projede komutlar açık mesajla çıkış kodu 2 verir.

## Dosya sahipliği (çalışma klasörü: `C:/Users/MSI/iso-skills-4.2`)

| Ajan | Yazabileceği yer |
|---|---|
| `motor` | `_ortak/scripts/form_doldur.py`, `_ortak/scripts/surdurme.py`, `_ortak/scripts/surdurme_esleme.json`, `_ortak/scripts/kpi_takip.py` (yalnız `_eski_veri` için ortak ad), `tests/test_surdurme.py` |
| `icerik` | `skills/iso-surdurme/references/` altındaki dört dosya, `skills/iso-surdurme/assets/ornek_senaryo.ornek.json` |
| `mevzuat` | `skills/iso-27001-dokuman-seti/references/mevzuat-kesisimi.md` |
| lider | kalan her şey |

Kimse commit, push, etiket, kurulum, silme veya `senkron.py` çalıştırmaz.

## Komutlar

```
python surdurme.py durum    --proje <klasör> --set <set klasörü> [--bugun YYYY-AA-GG]
python surdurme.py takvim   --proje <klasör> [--bugun YYYY-AA-GG]
python surdurme.py ornek    --proje <klasör> --set <set klasörü> [--uzerine-yaz]
python surdurme.py hazirlik --proje <klasör> --set <set klasörü> --tur ygg|tetkik [--bugun YYYY-AA-GG]
```

Çıkış kodu: 0 tamam, 1 kullanım hatası, 2 doğrulama veya üretim hatası. Hata varsa hiçbir dosya yazılmaz.

| Komut | Çıktı |
|---|---|
| `durum` | `<proje>/00_HAFIZA/SURDURME_DURUMU.md` |
| `takvim` | `<proje>/00_HAFIZA/SURDURME_TAKVIMI.md` |
| `ornek` | `<proje>/05_ORNEKLER/ÖRNEK - ….xlsx` ve `.docx` |
| `hazirlik` | `<proje>/06_HAZIRLIK/` altında YGG girdi dosyası (Word) veya tetkik soru listesi (Excel) |

`05_ORNEKLER` veya `06_HAZIRLIK` içinde aynı adlı dosya varsa üzerine yazılmaz, çıkış 2; `ornek` için `--uzerine-yaz` bunu açar.

## `00_HAFIZA/surdurme.json`

Kullanıcının verdiği bilgidir. Bilinmeyen alan `null` kalır, rapor "bilgi verilmedi" yazar; tahmin edilmez.

```json
{
  "sema_surum": "1",
  "belgelendirme": [
    {"std": "iso-27001", "belge_tarihi": "2026-04-10", "sonraki_denetim": {"tur": "gozetim-1", "tarih": "2027-03-15"}}
  ],
  "son_ic_tetkik": null,
  "son_ygg": null
}
```

`tur`: `asama-1`, `asama-2`, `gozetim-1`, `gozetim-2`, `yeniden-belgelendirme`.

## `00_HAFIZA/ornek_senaryo.json`

```json
{
  "sema_surum": "1",
  "donem": 2027,
  "surecler": ["SR-06"],
  "tetkik": {
    "no": "ÖRN-TT-01", "tarih": "2027-02-10", "bas_tetkikci_rol": "…",
    "oturumlar": [{
      "surec": "SR-06", "tetkikci_rol": "…",
      "sorular": [{"std": "iso-27001", "madde": "A.5.18", "soru": "…", "kanit": "…", "sonuc": "Uygun", "bulgu_no": null}]
    }]
  },
  "bulgular": [{
    "no": "ÖRN-B-01", "sinif": "Minör", "surec": "SR-06", "std": "iso-27001", "madde": "A.5.18",
    "sart": "…", "bulgu": "…", "kanit": "…", "dof_no": "ÖRN-DÖF-01"
  }],
  "dofler": [{
    "no": "ÖRN-DÖF-01", "bulgu_no": "ÖRN-B-01", "acilis": "2027-02-11", "duzeltme": "…",
    "kok_neden_yontemi": "5 Neden", "nedenler": ["…", "…", "…", "…", "…"], "kok_neden": "…",
    "benzer": "…", "faaliyet": "…", "sorumlu_rol": "…", "termin": "2027-03-10", "kapanis": "2027-03-08",
    "etkinlik_yontemi": "…", "etkinlik_tarihi": "2027-04-12", "etkinlik_sonucu": "Etkin",
    "dogrulayan_rol": "…", "risk_no": null, "ys_degisikligi": "Hayır", "durum": "Kapalı"
  }],
  "kpi_olcumleri": [{"kpi_no": "…", "degerler": {"1": 92, "2": 88}}],
  "ygg": {
    "no": "ÖRN-YGG-01", "tarih": "2027-04-20", "katilimci_roller": ["…"],
    "girdiler": [{"baslik": "…", "maddeler": [{"std": "iso-27001", "madde": "9.3"}], "ozet": "…", "kaynak": "ÖRN-TT-01"}],
    "kararlar": [{"no": "ÖRN-K-01", "karar": "…", "dayanak": ["ÖRN-DÖF-01"], "sorumlu_rol": "…", "termin": "2027-06-30", "kaynak_ihtiyaci": "…"}]
  },
  "aciklamalar": {
    "tetkik": [{"zayif": "…", "guclu": "…", "neden": "…"}],
    "dof": [], "kpi": [], "ygg": []
  }
}
```

`sonuc`: `Uygun`, `Minör`, `Majör`, `Gözlem`. `Gözlem` için `dof_no` boş olabilir; `Minör` ve `Majör` için DÖF zorunludur.

### Doğrulama (hepsi listelenir, biri bile varsa dosya basılmaz)

- Unvanlar profildeki `roller[]` içinde; süreçler ve `kpi_no` gerçek süreç kayıtlarında.
- `madde`, o standardın profildeki sürümünde var (`madde_matrisi.maddeler_yukle`).
- Zincir tam: soru → bulgu → DÖF → YGG girdisi veya kararı. Boşta numara yok.
- Tarih sırası: tetkik ≤ DÖF açılışı ≤ kapanış < etkinlik; YGG tetkikten sonra.
- Tetkikçi rolü, tetkik ettiği sürecin sahibi değil.
- Kişi adı ve ölçülemez ifade yok (mevcut denetimler yeniden kullanılır).
- `aciklamalar` dört başlıkta da en az bir kayıt.
- YGG girdileri kapsamdaki her standardın gözden geçirme maddesini en az bir kez anar.

## Sütun eşlemesi: `surdurme_esleme.json`

Standart ve form başına mantıksal alan → gerçek sayfa ve başlık. Dokuz standardın bugün üretilen formlarından çıkarılır, tahmin edilmez. Eşlemede olmayan sütun varsa dosyada boş bırakılır ve komut çıktısında adıyla yazılır. Yeni standart yalnız bu dosyaya kayıt ekleyerek desteklenir.

`form_doldur.py` sürdürmeden bağımsızdır: verilen Excel kopyasında başlık adına göre satır yazar, formüle, açılır listeye ve biçime dokunmaz. 4.3'te asıl formlar için de kullanılacaktır; bu yüzden içinde "örnek" bilgisi bulunmaz.

## Durum raporu içeriği

Hedef dışı KPI; geçmiş ayı ölçülmemiş KPI; açık, termini geçmiş veya etkinliği doğrulanmamış DÖF; 12 aydan eski veya bilgisi olmayan iç tetkik ve YGG; sonraki denetime kalan gün. Her satırda dosya, sayfa ve satır yeri bulunur. Okunamayan dosya sessizce atlanmaz.

## Uygulama sırasında değişenler

Yukarıdaki metinle çelişirse bu bölüm geçerlidir.

- Çıkış kodu `3`: örnekler üretildi, bazı alanlar forma yazılamadı; alanlar listelenir.
- Hedef klasör (`05_ORNEKLER`, `06_HAZIRLIK`) set klasörünün içine düşüyorsa komut durur. Tarama kurallarına istisna eklenmedi.
- KPI örneği asıl dosyadan kopyalanmaz, süreç tanımlarından temiz üretilir.
- Takvim yedi adımdır: denetimden 18, 16, 11, 8, 6, 4 ve 2 hafta önce.
- Senaryoda isteğe bağlı `benzer_var_mi` alanı vardır; tetkikçi rolü olarak "Dış tetkikçi" kabul edilir.
- KPI değeri yalnız YGG tarihinden önce biten aylar için yazılır.
