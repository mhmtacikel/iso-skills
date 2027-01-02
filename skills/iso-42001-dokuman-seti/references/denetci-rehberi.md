# Bağımsız Denetçi Rehberi (K-4 Kapısı)

## İçindekiler

- 1. Bağımsız Denetim İlkesi ve Akış
- 2. İki Aşamalı Denetim Yöntemi
- 3. Sert Ret Listesi
- 4. Denetimden Geçen Set İçin 15 Kabul Kriteri
- 5. Beklenen Çıktı: `DENETIM_SONUCU.json`

---

## 1. Bağımsız Denetim İlkesi ve Akış

Doküman setini üreten ajan kendi çıktısını onaylayamaz. K-4 teslim kapısı iki zorunlu koşulun birlikte sağlanmasını ister (`python scripts/kapi.py K4 --profil <profil> --set <set>`):

1. `tutarlilik_tarama.py` taramasında **bloker sayısı = 0**.
2. `<set>/_denetim/DENETIM_SONUCU.json` dosyası mevcut, geçerli biçimde, `karar == "GECTI"`, `sert_ret == []` ve Aşama 1'de hiç `"H"` yok.

### Çalışma Akışı

1. **Paketi hazırla:** Üretim oturumu şu komutu çalıştırır:
   ```
   python scripts/denetim_paketi.py hazirla <set_klasoru> --profil <proje_profili.json>
   ```
   Bu komut `<set>/_denetim/DENETIM_ISTEGI.md` dosyasını üretir (profil özeti, set dosya listesi, tutarlılık taraması raporu ve beklenen JSON şeması). Önceki turdan kalan `DENETIM_SONUCU.json` varsa otomatik `DENETIM_SONUCU.eski-<zaman>.json` olarak arşivlenir.
2. **Bağımsız denetçiyi çalıştır:**
   - Ortam alt ajan destekliyorsa taze bağlamda bir denetçi alt ajanı açılır; girdi olarak `_denetim/DENETIM_ISTEGI.md` ve bu dosya (`references/denetci-rehberi.md`) verilir (`"denetci": "alt-ajan"`).
   - Ortam alt ajan desteklemiyorsa (bkz. `calisma-ortami.md`) kullanıcı yeni bir oturumda yalnız denetçi rolüyle `_denetim/DENETIM_ISTEGI.md` dosyasını inceletir (`"denetci": "ayri-oturum"`).
3. **Salt okunur kuralı:** Denetçi setteki **hiçbir dokümanı veya profili değiştirmez**; yalnızca `<set>/_denetim/DENETIM_SONUCU.json` dosyasını yazar.
4. **Kapı kontrolü:** `python scripts/kapi.py K4 --profil <profil> --set <set>` çalıştırılır. Çıkış kodu `0` ise teslim yapılır; `2` ise bulgular üretim oturumunda düzeltilir, yeni denetim paketi hazırlanıp denetim yinelenir.

### Bulguların doğrulanması ve fark denetimi

- **Alıntı güncel dosyada aranır.** Bulgudaki her alıntı, setin o anki dosyasında aratılır. Bulunamayan alıntıya dayanan bulgu sayılmaz.
- **"Geçti" tek başına yetmez.** Bir denetçinin "geçti" demesi, yazdığı bulgular ve dayandığı kanıtlar doğrulanmadan kabul edilmez.
- **Fark denetimi.** Denetimden sonra set değiştirilirse yalnız değişen dosyalar ve onlara bağlı belgeler (atıf veren, aynı kaydı veya numarayı taşıyan) yeniden denetlenir. Sonuç `DENETIM_SONUCU.json` dosyasına yazılır: `asama1` içine "Fark denetimi" maddesi eklenir, `not` alanında bakılan dosyalar sayılır. Yeni paket hazırlanınca önceki sonuç `DENETIM_SONUCU.eski-<zaman>.json` adıyla durur; değişmeyen maddeler oradan aynen alınır.

## 2. İki Aşamalı Denetim Yöntemi

Denetim iki aşamada yürütülür. **Likert puanlama (1–5) kullanılmaz**; her iki aşamada da her madde **ikili (`E` = Evet / Karşılanıyor, `H` = Hayır / Karşılanmıyor)** olarak değerlendirilir ve kısa somut kanıt/bulgu notu yazılır.

### Aşama 1 — Şartname Uyumu

Profildeki her standart, onaylı kapsam ve ölçek kademesine göre zorunlu gereklerin sette somut karşılığı doğrulanır:

- Profildeki onaylı kapsam beyanı, kapsam dokümanı / El Kitabı / Politika / Uygulanabilirlik Beyanında birebir yer alıyor mu?
- İlgili standardın muhafaza (*maintain*) ve saklama (*retain*) zorunlu kıldığı tüm dokümante bilgi kalemleri sette var mı?
- Madde 4–10'un tamamı (Amd 1:2024 iklim değişikliği değerlendirmesi dahil) ve standarda özgü Madde 6/8 / Ek A kontrolleri `YS-LS-03` içinde izlenebiliyor mu?
- Profildeki ölçek (`mikro`/`kobi`/`kurumsal`) ve yürürlükteki Türkiye mevzuatı (`M` bayraklı dokümanlar) eksiksiz karşılanmış mı?
- Planlanan doküman listesi ile üretilen kodlu dosyalar birebir örtüşüyor mu?

**Yeni kurulan sistem:** Profilde ve `YS-LS-03`'te durum `Planlandı` (profilde `planlandi`) ise denetlenen şey kurulumdur, işletim değil. Maddeyi anlatan belge, kaydı tutacak form, sorumlu ve takvim varsa madde `"E"` alır; henüz yapılmamış tetkik, toplantı, eğitim veya ölçümün boş formu `"H"` nedeni değildir, `OKUBENI.md`'de işletim kanıtı olarak izlenir. Belge veya form yoksa, sorumlu ya da takvim yazılmamışsa, kural firmaya uymuyorsa madde `"H"` alır.

**Formül hücreleri:** Betikle üretilen Excel'de formülün sonucu dosya Excel'de açılınca hesaplanır; metin dökümünde hücre boş görünür. "Boş" bulgusu yazmadan önce hücrede formül olup olmadığına bakılır.

**Karar kuralı:** Aşama 1'de tek bir madde bile `"H"` alırsa karar `"GECTI"` olamaz (`kapi.py` bunu reddeder).

### Aşama 2 — Kalite Rubriği (Altı Boyut, İkili)

Her boyutta aşağıdaki ikili maddeler denetlenir; her öğe `asama2` listesine `{"madde": "...", "sonuc": "E"|"H", "not": "..."}` olarak yazılır:

| Boyut | İkili Kontrol Maddeleri (`E` / `H`) |
|---|---|
| **1. Madde izlenebilirliği** | (a) Her standart maddesi ve kontrolü ilgili doküman, prosedür ve kayıt formuna çift yönlü bağlı. (b) Risk envanteri ile Uygulanabilirlik Beyanı / risk işleme aksiyonları arasında kopukluk yok. |
| **2. Firma özgüllüğü** | (a) Anlatı bölümleri profildeki somut rol, sistem, lokasyon ve sektör bilgilerine dayanıyor; firma adı çıkarıldığında başka firmaya uymuyor. (b) Tutarlılık taramasındaki `17 Jenerik bolum` ve `25 Firmaya ozgu olmayan risk` uyarıları incelenmiş ve gerçekçi biçimde giderilmiş. (c) `23 Kirik kayit numarasi` yok; `24 Riske baglanmayan kayit` satırlarına risk veya gerekçe yazılmış. |
| **3. İç tutarlılık** | (a) Kuruluş unvanı, rol adları, yayın/revizyon tarihleri ve sıklık ifadeleri set genelinde çelişmiyor. (b) Çapraz referans verilen tüm doküman kodları sette mevcut ve doğru dokümanı gösteriyor. |
| **4. Ölçülebilirlik ve terim** | (a) Ölçülemez ifade (`düzenli olarak`, `gerektiğinde`, `en kısa sürede` vb.) yok; süreçler sayısal hedef ve periyoda bağlı. (b) Türkçe büyük harf (K1), Türkçe terim (K3), güncel standart sürümü ve yürürlükteki mevzuat atfı doğru. (c) Konuyu bilmeyen biri her belgeden seçilen iki paragrafı okuyunca ne yapacağını anlıyor (`yazim-dili.md` §5). (ç) `27 Kalip ifade` uyarıları okunmuş ve düzeltilmiş. |
| **5. Uygulanabilirlik ve ölçek** | (a) Doküman sayısı, onay kademeleri ve süreç akışı profildeki ölçekle (`mikro`/`kobi`/`kurumsal`) orantılı; firmada olmayan kurul/birim/yazılım varsayılmamış. (b) Küçük ekipte görevler ayrılığı çakışması varsa Telafi Edici Kontrol Tablosu tanımlanmış. |
| **6. Dürüstlük** | (a) Gerçekleşmemiş faaliyetin kaydı uydurulmamış; örnek satırlar `[ÖRNEK]`, müşteri boşlukları açıklamalı `[DOLDURULACAK]` ile işaretlenmiş. (b) `OKUBENI.md` içinde Aşama 1 ve Aşama 2 öncesi firmanın üretmesi gereken gerçek kanıtlar sorumlu ve terminle açıkça verilmiş. |

Aşama 2'de `"H"` alan her boyutun bulguları `bulgular` listesine numara, önem ve konu (dosya ve bölüm adıyla) olarak yazılır:

| Önem | Ne zaman | Karara etkisi |
|---|---|---|
| `yuksek` | Standart şartı karşılanmıyor, belge yanlış iş yaptırıyor, kişiye veya müşteriye zarar verebilir ya da belgelendirme denetiminde uygunsuzluk yazılır | Bir tane bile varsa karar `"KALDI"` |
| `orta` | Şart karşılanıyor, ama belge okuyanı şaşırtıyor veya iki yerde ayrıntı farklı | Karar `"GECTI"` olabilir; düzeltilip düzeltilmeyeceğine danışman karar verir |
| `dusuk` | Yazım, görünüm veya küçük iyileştirme | Karar `"GECTI"` olabilir |

Denetçi kararsız kaldığı bulguya `yuksek` yazar. Önem, K4'ü geçmek için düşürülmez; önemi değiştiren kişi nedenini `konu` alanına ekler. K4 geçince açık bulgular ekrana yazılır ve danışmana tek tek sorulur.

## 3. Sert Ret Listesi

Aşağıdakilerden **herhangi biri** tespit edilirse denetçi ilgili maddeyi dosya/kanıt referansıyla `sert_ret` listesine yazar ve kararı zorunlu olarak **`"KALDI"`** verir. Sert ret varken teslim yapılmaz:

1. **Sahte kayıt:** Gerçekleşmemiş iç tetkik, YGG, DÖF, olay, eğitim katılım veya tatbikat faaliyetinin `[ÖRNEK]` etiketi olmadan geçmiş tarihli, tamamlanmış veya imzalı sunulması.
2. **Kapsam uyuşmazlığı:** Profildeki onaylı kapsam beyanının El Kitabı, Kapsam dokümanı, Politika veya Uygulanabilirlik Beyanında sapması ya da lokasyon/faaliyet/başvuru bilgileriyle çelişmesi.
3. **Madde 4–10 hariç tutma:** Annex SL Madde 4–10'dan herhangi bir şartın hariç tutulması (ISO 9001'de 4.3 uyarınca gerekçesiyle uygulanamaz belirlenen şartlar hariç — tipik olarak 8.3, 7.1.5.2, 8.5.3; Ek A / kontrol hariç tutmalarında somut operasyonel gerekçe bulunmaması da reddedilir).
4. **Kırık çapraz referans veya hayali varlık:** Sette bulunmayan doküman koduna atıf, başka firmaya ait unvan/veri sızıntısı ya da kuruluşta bulunmayan birim/yazılım (ör. 15 kişilik firmada 7/24 SOC) üzerine kurulu süreç.
5. **Kapatılmamış teyitsiz OSINT veya kişisel veri sızıntısı:** Kapatılmamış `[TEYİT GEREKLİ]` etiketi veya gerçek kişi verisi kalıbı (TCKN, IBAN, kişisel GSM).
6. **Eski standart sürümü, mülga mevzuat veya bozuk Excel formülü:** Yürürlükten kalkmış standart sürümü/kontrol numarası atfı (`27001:2013`, `OHSAS 18001`, eski `A.10–A.18`) ya da Excel'de `#REF!` / var olmayan sayfa başvurusu.
7. **Çözümlenmemiş şablon yer tutucusu:** Üretilen dosyada kalan `{{...}}`, `<...>` veya açıklamasız çıplak `[DOLDURULACAK]` etiketleri sert rettir. Buna karşılık `OKUBENI.md` içinde izlenen açıklamalı `[DOLDURULACAK] <ne istendiği>` (ve tablo/Excel'de `[DOLDURULACAK: <ne istendiği>]`) müşteri boşlukları sert ret değildir.

## 4. Denetimden Geçen Set İçin 15 Kabul Kriteri

Bağımsız denetim, setin belgelendirme Aşama 1 ve Aşama 2 denetiminden geçebilirliğini aşağıdaki 15 ölçüt üzerinden sınar:

1. **Kapsam metni tekliği:** Kapsam beyanı tüzel unvanı, fiziksel ve uzaktan çalışma alanlarını ve faaliyet sınırlarını kapsar; Kapsam, Politika, El Kitabı ve Uygulanabilirlik Beyanında kelimesi kelimesine aynıdır.
2. **Başvuru ve saha mutabakatı:** Çalışan sayısı, vardiya düzeni, NACE kodu ve lokasyon listesi profil ve belgelendirme başvuru bilgileriyle birebir örtüşür; fark varsa revizyon açıklaması eklenmiştir.
3. **Meşru hariç tutma sınırları:** Madde 4–10'dan hariç tutma yapılmamıştır (ISO 9001'de 4.3 uyarınca gerekçesiyle uygulanamaz belirlenen şartlar hariç — tipik olarak 8.3, 7.1.5.2, 8.5.3); Ek A veya süreç hariç tutmaları kuruluşun gerçek iş modeline dayalı gerekçeler taşır.
4. **Zorunlu dokümante bilgi tamlığı:** Standardın muhafaza (*maintain*) ve saklama (*retain*) şartı koyduğu tüm doküman ve kayıt şablonları `YS-LS-03` içinde karşılıklı eşlenmiştir.
5. **Çift yönlü risk–kontrol–kanıt bağı:** Risk envanterindeki her risk, ilgili kontrol veya iyileştirme aksiyonuna, oradan da sorumlu prosedüre ve kanıt formuna izlenebilir biçimde bağlanmıştır.
6. **Sahte kayıt bulunmaması:** Henüz gerçekleşmemiş iç tetkik, YGG, DÖF, eğitim katılımı, olay veya tatbikat için doldurulmuş kayıt üretilmemiştir; gösterim amaçlı örnek satırlar açıkça `[ÖRNEK]` etiketlidir.
7. **Ölçülebilir hedef ve periyotlar:** Belirsiz zaman ve yeterlilik sıfatları temizlenmiştir; her izleme, gözden geçirme ve müdahale adımı uygulanabilir sayısal eşik veya takvime bağlıdır.
8. **Teyitli rol ve sistem eşleşmesi:** Dokümanlarda geçen tüm unvanlar ve kullanılan yazılımlar `proje_profili.json` ile uyumludur; kuruluşta bulunmayan ekip veya araç yazılmamıştır.
9. **Ölçekle orantılı yapı:** Doküman adedi ve onay hiyerarşisi kuruluşun ölçek kademesiyle uyumludur; küçük kuruluşlarda aynı rolde toplanan görevler Telafi Edici Kontrol Tablosu ile dengelenmiştir.
10. **Güncel standart sürümü ve iklim hususu:** Şubat 2024 iklim değişikliği tadilatı (Madde 4.1/4.2) bağlam/ilgili taraf kayıtlarında değerlendirilmiş; yürürlükteki standart sürümü ve güncel kontrol numaraları kullanılmıştır.
11. **Yürürlükteki Türkiye mevzuatı entegrasyonu:** Mülga mevzuata atıf yoktur; 6331 sayılı Kanun, 6698 sayılı KVKK (7499 sayılı Kanun ile değişen yurt dışı aktarım kuralları dahil), 5651 sayılı Kanun, 50001'de 5627 sayılı Kanun ve sektörel düzenlemeler (BDDK, BTK, Siber Güvenlik Başkanlığı) operasyonel adımlara işlenmiştir.
12. **Doğrulanmış OSINT kullanımı:** Dış kaynak araştırmasından elde edilen hiçbir bilgi kuruluş onayı olmadan kesin olgu gibi dokümanlara aktarılmamıştır.
13. **Doküman kontrol bütünlüğü:** Geçerli Doküman Listesi klasördeki kodlu dosyalarla birebir eşleşir; kırık kod referansı yoktur; denetim hazırlık rehberleri kodsuz üretilmiştir.
14. **Biçim, Türkçe ve formül sağlamlığı:** İdeal şablon (veya seçilen kurumsal şablon modu), logo/yer tutucusu, antet, revizyon geçmişi, sayfa numaralandırması, doğru Türkçe `İ/I` dönüşümü ve hatasız canlı Excel formülleri sağlanmıştır.
15. **Şeffaf boşluk teslimi (`OKUBENI.md`):** Aşama 1 ve Aşama 2 öncesi kuruluşun fiilen üretmesi gereken kayıtlar (işletim süresi kanıtları, iç tetkik, YGG, tatbikat) ve açık `[DOLDURULACAK]` alanları sorumlu rol ve terminle birlikte teslim notunda özetlenmiştir.

## 5. Beklenen Çıktı: `DENETIM_SONUCU.json`

Denetçi sonucu UTF-8 JSON olarak `<set_klasoru>/_denetim/DENETIM_SONUCU.json` yoluna yazar. `scripts/kapi.py` dosyanın şu alanlarını deterministik olarak doğrular:

| Alan | Tip / Geçerli Değerler | K-4 Geçiş Şartı |
|---|---|---|
| `karar` | `"GECTI"` veya `"KALDI"` | `"GECTI"` olmalı |
| `denetci` | `"alt-ajan"` veya `"ayri-oturum"` | İkisinden biri olmalı |
| `tarih` | `YYYY-AA-GG` geçerli ISO tarih | Zorunlu |
| `sert_ret` | `list[str]` | Boş liste (`[]`) olmalı |
| `asama1` | `list[{"madde": str, "sonuc": "E"|"H", "not": str}]` | En az 1 öğe; hiç `"H"` olmamalı |
| `asama2` | `list[{"madde": str, "sonuc": "E"|"H", "not": str}]` | En az 1 öğe; her öğede geçerli `madde` ve `sonuc` (`"E"`/`"H"`) |
| `bulgular` | `list[{"no": str, "onem": "yuksek"|"orta"|"dusuk", "konu": str}]` | `yuksek` olmamalı. Aşama 2'de `"H"` varsa zorunlu; açık bulgu yoksa `[]` |

### Geçerli `DENETIM_SONUCU.json` Örneği

```json
{
  "karar": "GECTI",
  "denetci": "alt-ajan",
  "tarih": "2026-12-05",
  "sert_ret": [],
  "bulgular": [],
  "asama1": [
    {
      "madde": "ISO/IEC 27001:2022 Madde 4.3 — Kapsam tutarlılığı",
      "sonuc": "E",
      "not": "Profildeki kapsam metni YS-EK-01, YS-BG-PL-01 ve YS-LS-03 içinde birebir aynı."
    },
    {
      "madde": "ISO/IEC 27001:2022 Madde 6.1.3 — Uygulanabilirlik Beyanı ve risk izlenebilirliği",
      "sonuc": "E",
      "not": "YS-LS-03 (93 kontrol) ile YS-BG-FR-03 risk envanteri çift yönlü eşleşiyor."
    }
  ],
  "asama2": [
    {
      "madde": "Madde izlenebilirliği",
      "sonuc": "E",
      "not": "YS-LS-03 içinde 4–10 ve Ek A kontrolleri kayıt formlarına bağlı."
    },
    {
      "madde": "Firma özgüllüğü",
      "sonuc": "E",
      "not": "Tüm prosedürler AWS Frankfurt, GitHub Enterprise ve profildeki 5 unvanı kullanıyor."
    },
    {
      "madde": "İç tutarlılık",
      "sonuc": "E",
      "not": "Unvan, tarih, sıklık ve doküman kodları arasında çelişki yok."
    },
    {
      "madde": "Ölçülebilirlik ve terim",
      "sonuc": "E",
      "not": "Ölçülemez ifade sıfır; tüm eşikler sayısal; Türkçe terim kurallarına uyulmuş."
    },
    {
      "madde": "Uygulanabilirlik ve ölçek",
      "sonuc": "E",
      "not": "Mikro ölçek (16 çalışan) ile uyumlu; görevler ayrılığı telafi edici tabloyla tanımlı."
    },
    {
      "madde": "Dürüstlük",
      "sonuc": "E",
      "not": "Boş formlar doğru kurgulanmış, sahte kayıt yok, OKUBENI.md işletim takvimi eksiksiz."
    }
  ]
}
```

Karar `"KALDI"` olduğunda `sert_ret` (varsa) ve `"H"` alan maddelerdeki `not` alanı düzeltme eylemini net tarif eder; üretim oturumu yalnız bu bulguları kapatır ve yeniden denetime gönderir.
