---
name: iso-surdurme
description: "Teslim edilmiş bir ISO yönetim sistemi setini belgelendirmeden sonra yaşatır: sistemin durumunu çıkarır, denetim tarihinden geriye takvim kurar, YGG ve iç tetkik hazırlığını gerçek kayıtlardan yapar, tetkik, DÖF, KPI ve YGG formlarının firmaya özel doldurulmuş örneklerini üretir. Kullanıcı \"örnek doldurulmuş tetkik formu\", \"YGG formu nasıl doldurulur\", \"DÖF örneği\", \"gözetim denetimi geliyor\", \"YGG hazırlığı\", \"iç tetkik zamanı\", \"yıllık takvim\", \"sistemde ne eksik\", \"yeniden belgelendirme\" dediğinde kullan. Sıfırdan set kurmak için ilgili iso-*-dokuman-seti skill'ini, belgelendirme tetkik raporu yazmak için iso-tetkik-raporu-ghostwriter skill'ini kullan."
metadata:
  surum: "4.5.0"
---

# Yönetim Sistemini Sürdürme

Set teslim edilince iş bitmez. Denetçi gözetimde sistemin yaşadığını görmek ister: tetkik yapılmış mı, DÖF kapanmış mı, hedefler ölçülmüş mü, yönetim karar almış mı. Bu skill uygulayıcıya neyin eksik olduğunu, ne zaman yapılacağını ve kaydın nasıl doldurulacağını gösterir.

**Demir Kural:** Yapılmamış bir tetkik, YGG veya DÖF için gerçek kayıt yazılmaz. Dolu örnek yalnız `05_ORNEKLER` klasöründe ve "ÖRNEKTİR, KAYIT DEĞİLDİR" bandıyla durur. Gerçek forma yalnız kullanıcının verdiği bilgi girer.

## Hangi iş?

İstekten anla; belirsizse tek soruyla sor.

| İş | Kullanıcı ne der | Komut |
|---|---|---|
| **Durum** | "Ne eksik?", "Sistemin durumu ne?" | `surdurme.py durum` |
| **Takvim** | "Gözetim denetimi Mart'ta", "Yıllık plan çıkar" | `surdurme.py takvim` |
| **Hazırlık** | "YGG hazırlığı", "İç tetkik zamanı" | `surdurme.py hazirlik` |
| **Örnek** | "Bu formu nasıl dolduracağız?", "Örnek YGG tutanağı" | `surdurme.py ornek` |

Denetim yaklaşıyorsa sıra durum, takvim, hazırlık şeklindedir.

## 1. Projeyi oku

1. `<proje_klasoru>/00_HAFIZA/proje_profili.json` dosyasını ve teslim edilen set klasörünü bul. Profil yoksa bu skill çalışmaz: set başka yöntemle hazırlanmışsa bunu söyle ve ilgili `iso-*-dokuman-seti` skill'iyle profil kurmayı öner.
2. `00_HAFIZA/surdurme.json` yoksa şu dört bilgiyi tek mesajda sor: her standardın belge tarihi, sonraki denetimin türü ve tarihi, son iç tetkik tarihi, son YGG tarihi.
3. Bilinmeyen alanı `null` bırak. Tarih tahmin etme; rapor "bilgi verilmedi" yazar.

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

## 2. Durum

```bash
python scripts/surdurme.py durum --proje <proje_klasoru> --set <set_klasoru>
```

`00_HAFIZA/SURDURME_DURUMU.md` dosyasını oku ve kullanıcıya en önemli beş eksiği söyle: ne eksik, kim yapacak, hangi dosyada. Belge tarihi setin durumuyla çelişiyorsa (ör. set taslak, belge tarihi geçmişte) önce bunu sor. Kapatma işini kullanıcı yapar; ölçüm, bulgu veya kapanış tarihi yazma.

## 3. Takvim

```bash
python scripts/surdurme.py takvim --proje <proje_klasoru>
```

Süreler öneridir, standart şartı değildir (`references/yillik-takvim.md`). Sette onaylı tetkik programı varsa onun tarihleri esastır; takvimle çelişirse kullanıcıya söyle. Son tarihi geçmiş iş varsa kullanıcıya önce onu söyle. Kullanıcı isterse ortamın takvim veya zamanlanmış görev yeteneğiyle hatırlatma kur.

## 4. Hazırlık

```bash
python scripts/surdurme.py hazirlik --proje <proje_klasoru> --set <set_klasoru> --tur ygg
python scripts/surdurme.py hazirlik --proje <proje_klasoru> --set <set_klasoru> --tur tetkik
```

- **YGG:** girdi dosyası gerçek kayıtlardan dolar. Standartlara göre fark `references/ygg-girdileri.md` dosyasındadır. Karar, sorumlu ve termin toplantıda yazılır; boş bırak.
- **Tetkik:** soru listesi süreç kartlarından çıkar. `references/tetkik-sorulari.md` ile firmaya göre keskinleştir. Tetkikçi kendi işini tetkik edemez. Bulgu ve sonuç sütunları boş kalır.

## 5. Firmaya özel doldurulmuş örnek

Örnekler tek hikâyedir: tetkikte bir bulgu çıkar, DÖF açılır, ölçüm sonucu görülür, yönetim karar verir. Uygulayıcı kaydın nasıl aktığını böyle öğrenir.

1. `references/ornek-senaryo-rehberi.md` dosyasını oku.
2. Firmanın iki veya üç gerçek sürecini seç (`00_HAFIZA/surecler/SR-NN.json`). Bulguyu o sürecin kendi riskinden veya KPI'ından kur.
3. `00_HAFIZA/ornek_senaryo.json` dosyasını yaz (tam örnek: `assets/ornek_senaryo.ornek.json`). Unvan, sistem, süreç ve KPI numarası profilde ve süreç kayıtlarında geçenlerden seçilir. Kişi adı yazılmaz. DÖF'te `benzer_var_mi` alanına "Evet" veya "Hayır" yaz; KPI değerini yalnız YGG tarihinden önce biten aylar için ver.
4. Üret:

```bash
python scripts/surdurme.py ornek --proje <proje_klasoru> --set <set_klasoru>
```

| Çıkış kodu | Anlamı |
|---|---|
| `0` | Bütün örnekler üretildi |
| `2` | Hiçbir dosya yazılmadı. Listelenen hataları senaryoda düzelt, yeniden çalıştır |
| `3` | Örnekler üretildi, bazı alanlar forma yazılamadı. Listelenen alanları örnek dosyada elle tamamla |

Örnekler daha önce üretildiyse komut üzerine yazmaz. Yeniden üretmek için `--uzerine-yaz` ekle; örnekte elle yapılan ekler silinir.

5. Dosyaları aç ve bak: bant her sayfada mı, metin kesiliyor mu, imza alanı boş mu.
6. Kullanıcıya şunu söyle: örnek dosya setin içine taşınmaz ve denetçiye kayıt olarak verilmez; asıl form gerçek olay olduğunda doldurulur.

Senaryo firmanın gerçekten yaşadığı bir uygunsuzluğu anlatmaz. Kullanıcı gerçek bir olay anlatırsa onu örneğe değil, onayıyla asıl DÖF formuna yaz.

## Bunu düşünüyorsan dur

| Aklından geçen | Gerçek |
|---|---|
| "Denetim yarın, örneği asıl forma kopyalayalım" | Bu sahte kayıttır. Eksiği açıkça söyle; gerçek tetkik veya YGG için en erken tarihi planla. |
| "Tarih bilmiyorum, geçen yıl diye yazayım" | Tahmin yazılmaz. Alan `null` kalır ve kullanıcıya sorulur. |
| "Bantı kaldırırsam daha temiz görünür" | Bant kalkarsa örnek kayıt sanılır. Bant kalır. |

## Diğer skill'lerle ilişki

- **ISO 42001:** yeni YZ aracı, model değişikliği ve YZ olayı için `iso-42001-dokuman-seti` skill'inin sürdürme rehberi kullanılır. Ortak takvim, tetkik ve YGG bu skill'dedir.
- **Set değişikliği:** yeni doküman veya revizyon gerekiyorsa ilgili `iso-*-dokuman-seti` skill'ine geç; kapılar (K1-K4) orada çalışır.

## Çalışma ortamı

Platform yetenekleri için `references/calisma-ortami.md` dosyasını esas al.

- Windows'ta Python komutu `py` veya `python`, Linux/macOS'ta `python3` olabilir. Betikleri tek tek çalıştır, komut zincirleme.
- Gereksinim: `python-docx`, `openpyxl`.
- Bu sürümde yalnız Türkçe projeler desteklenir; `dil: "en"` olan projede komut açıklama yazıp durur.
- Set klasörünü bulut eşitlemesi açıkken değiştirme; örnek ve hazırlık dosyaları set dışına yazılır.

## Referans dosyaları

| Dosya | Ne zaman oku |
|---|---|
| `references/ornek-senaryo-rehberi.md` | Örnek senaryo yazmadan önce |
| `references/yillik-takvim.md` | Takvim ve denetim türü sorularında |
| `references/ygg-girdileri.md` | YGG hazırlığında |
| `references/tetkik-sorulari.md` | İç tetkik hazırlığında |
| `references/yazim-dili.md` | Kullanıcıya görünen her metinde |
| `references/calisma-ortami.md` | Ortam yetenekleri ve yedek yollar |
