---
name: iso-on-analiz
description: "ISO yönetim sistemi kurmadan önce firmadan bilgi toplar, birim ve süreçleri çıkarır ve GAP analizi yapar: firmayı araştırır, Excel bilgi formu basar ve okur, eksikleri görüşme listesine döker, mevcut dokümanları inceler, madde bazlı GAP Tablosu ve GAP Raporu üretir. Kullanıcı \"GAP analizi\", \"boşluk analizi\", \"bilgi formu\", \"ön analiz\", \"mevcut dokümanlarımızı incele\", \"firmaya gönderilecek soru formu\", \"mevcut durum tespiti\" dediğinde kullan. Tek bir standardın dokümanlarını üretmek veya yenilemek için ilgili iso-*-dokuman-seti skill'ini, birden çok standardı tek sette kurmak için iso-entegre-yonetim-sistemi skill'ini kullan."
metadata:
  surum: "4.7.0"
---

# Ön Bilgi Toplama ve GAP Analizi

Firmadan gereken bilgi baştan alınır, mevcut durum madde madde görülür, doküman planı bu sonuca dayanır. Bu skill doküman seti yazmaz; sonunda işi ilgili standart skill'ine devreder.

**Demir Kural:** Belgesi görülmeyen madde "Var" yazılmaz. Firmanın vermediği bilgi uydurulmaz. Kişi adı, sağlık verisi ve parola hiçbir dosyaya yazılmaz; firmanın özgün dosyaları değiştirilmez.

## Çalışma akışı

Başlamadan `references/on-analiz.md` dosyasını baştan sona oku. Komutlar, birim ve süreç tespiti, tamlık bulguları ve GAP kuralları oradadır.

### 1 — Firma araştırması ve başlangıç formu

Bu adımın ve sonrakilerin ayrıntısı `references/on-analiz.md` §2'dedir.

1. Standartları netleştir. Belirsizse tek soruyla sor.
2. `00_HAFIZA/proje_profili.json` yoksa profili aç. Firmayı açık kaynaklardan ve seçilen standartlara göre araştır, `00_HAFIZA/firma_arastirmasi.json` dosyasını doldur, özeti kullanıcıya onaylat. Onaydan sonra başlangıç formunu bas:

```bash
python scripts/hafiza.py olustur <proje_klasoru> --unvan "<tam unvan>" --standart iso-9001
python scripts/on_bilgi.py arastirma --proje <proje_klasoru> --sablon
python scripts/on_bilgi.py arastirma --proje <proje_klasoru>
python scripts/on_bilgi.py arastirma --proje <proje_klasoru> --onayla
python scripts/on_bilgi.py form --proje <proje_klasoru> --asama baslangic
```

3. Kullanıcıya formun yolunu ver. Organizasyon şemasının ve logonun da gönderilmesini iste.
4. Dolu form gelince okut: `python scripts/on_bilgi.py oku --proje <proje_klasoru> <dolu_form.xlsx>`

### 2 — Birimler, süreçler ve birim formu

1. Şema geldiyse birimleri çıkar, firmaya teyit ettir ve `birimler` komutuyla yaz.
2. `surecler` ile aday listeyi kur. Firmayla karar ver, ekle, birleştir, adlandır ve onayla.
3. Birim formunu bas (`form --asama birim`), dönen formu okut.

### 3 — Görüşme ve işleme

1. `eksik` listesini bir turda en çok 15 soruyla sor, cevapları `cevapla` ile yaz.
2. `isle` önizlemesini kullanıcıya göster, onaydan sonra `--uygula` ile çalıştır.

### 4 — Mevcut dokümanlar ve GAP

1. Eski klasör varsa `scripts/envanter.py` ile tara, belgeleri oku, kararları `00_HAFIZA/mevcut_belgeler.json` dosyasına yaz.
2. `scripts/gap_analizi.py` ile `taslak`, `dogrula`, `tablo`, `rapor` ve `plan` adımlarını yürüt.
3. Kullanıcıya en önemli eksikleri, bekleyen bilgileri ve dosya yollarını söyle.

### 5 — Devretme

Kapıları çalıştır (`scripts/kapi.py K1` ve `scripts/kapi.py K2`). Plan onayı alındıktan sonra tek standartta ilgili `iso-*-dokuman-seti`, birden çok standartta `iso-entegre-yonetim-sistemi` skill'iyle üretime geç. Aynı proje klasörü kullanılır; cevaplar yeniden sorulmaz.

## Bunu düşünüyorsan dur

| Aklından geçen | Gerçek |
|---|---|
| "Prosedür varmış, maddeyi Var yazayım." | Belge okunmadan ve maddeyi karşıladığı görülmeden "Var" yazılmaz. |
| "Firma söyledi, o yüzden tamam." | Firma beyanı en fazla "Kısmen" olur. |
| "Sitede yazıyor, cevap belli." | Araştırma bulgusu öneridir; firma formda doğrulamadan cevap sayılmaz. |
| "Süreci ben tahmin edeyim, sonra düzeltiriz." | Süreç listesi firmayla onaylanmadan birim formu basılmaz. |
| "Rapora uygunluk yüzdesi koyarsam anlaşılır olur." | Yüzde verilmez; rapor belgelendirme denetimi yerine geçmez. |

## Çalışma ortamı

Platform yetenekleri için `references/calisma-ortami.md` dosyasını esas al.

- `scripts/` yolları bu `SKILL.md`'nin bulunduğu klasöre göredir.
- Windows'ta Python komutu `py` veya `python`, Linux/macOS'ta `python3` olabilir. Betikleri tek tek çalıştır, komut zincirleme.
- Gereksinim: `python-docx`, `openpyxl`.
- Formlar ve GAP çıktıları Türkçedir.

## Referans dosyaları

| Dosya | Ne zaman oku |
|---|---|
| `references/on-analiz.md` | İşe başlamadan |
| `references/revizyon.md` | Mevcut belge verildiğinde — karar, plan, uygulama ve denetim |
| `references/yazim-dili.md` | Kullanıcıya ve firmaya görünen her metinde |
| `references/calisma-ortami.md` | Ortam yetenekleri ve yedek yollar |
