# iso-skills 4.0: süreç temelli yapı — Tasarım

Durum: danışman onayladı (24.12.2026) · Dal: `surec-temelli-yapi` · Örnekler: `2026-12-24-surec-temelli-ornekler/`

## 1. Niyet

Doküman seti, firmanın gerçek işleyişinden çıksın ve standardın bütün madde ve kontrollerini göstersin. Danışman aynı bilgiyi kartta, hedef tablosunda, matriste ve sunumda ayrı ayrı yazmasın. Set firmanın logosuyla uyumlu görünsün ve gerektiğinde İngilizce üretilsin.

**Başarı ölçütü:** Denetçi hangi maddeyi sorarsa sorsun, sunumdan iki tıklamayla süreç, doküman ve kanıta ulaşılır.

## 2. Hedef olmayanlar ve kaçınılacaklar

- Doküman sayısını azaltmak veya artırmak hedef değildir.
- Gerçek müşteri projesine uygulama ve OSINT adımı bu tasarımda yoktur.
- Ölçülmemiş KPI değeri, gerçekleşmemiş kanıt ve standart metni yazılmaz.
- Eski müşteri setlerinin kodları zorla değiştirilmez.

## 3. Danışmanın kararları

1. Ölçüt: organizasyon, süreç çeşitliliği, büyüklük ve tüm madde/kontrollerin karşılanması.
2. Süreç kartı Word'de, KPI takibi tek Excel'de.
3. Madde sırasıyla giden sunum bütün standartlarda.
4. Kod: ortak `YS-PR-01`, standarda özel `YS-BG-PR-09`.
5. Dil Türkçe veya İngilizce.
6. Logo rengi esas; görseller iki katman.
7. Önce kurgusal firma, sonra gerçek proje.

## 4. Yaklaşımlar

| Yaklaşım | Artı | Eksi | Sonuç |
|---|---|---|---|
| Süreç tanımı tek kaynak, çıktılar ondan üretilir | Çelişki oluşmaz; değişiklik tek yerde | Başta süreç verisini toplamak gerekir | **Seçildi** |
| Kart, KPI ve sunum ayrı ayrı yazılır, sonra tarama karşılaştırır | Mevcut motora en az dokunuş | Aynı bilgi dört kez yazılır; önceki bir projede görülen kopukluk sürer | Elendi |
| Her şey Excel'de, Word ondan üretilir | Danışman Excel'i kolay düzenler | Akış ve gerekçe metni zor yazılır, doğrulaması zayıf | Elendi |

## 5. Tek kaynak zinciri

```
00_HAFIZA/proje_profili.json  → surecler[]: no, ad, tür, sahip rol, kart kodu (dizin)
00_HAFIZA/surecler/SR-06.json → sürecin tamamı
        ├─ YS-SK-06 Süreç Kartı (Word)
        ├─ YS-FR-06 Hedef ve KPI Takibi (Excel)
        ├─ YS-LS-03 Madde Karşılama Matrisi (Excel)
        ├─ YS-FR-03 YGG tutanağı girdileri
        └─ YS-EK-01 El Kitabı ve YS-SN-01 Kontroller Eki (PowerPoint)
```

Profilde yalnız dizin tutulur; ayrıntı süreç başına ayrı dosyadadır. Böylece profil büyümez ve bir süreç değişince tek dosya değişir. `surecler` isteğe bağlıdır; `sema_surum` "1" ve eski profiller geçerli kalır.

**Aylık ölçümler korunur:** YS-FR-06 yeniden üretilirken mevcut dosyadaki ölçümler KPI numarasıyla okunup yeni dosyaya taşınır. Eşleşmeyen ölçüm varsa üretim durur, dosyanın üzerine yazılmaz.

## 6. Süreç kartı

| Bölüm | Alanlar |
|---|---|
| Kimlik | Amaç, sahip rol, birim, lokasyon, başlangıç, bitiş, önceki ve sonraki süreç |
| Akış | Adım (ad, yapan rol, iş), girdi, çıktı, süreç müşterisi, sistemler, yetkinlik, dış kaynak |
| Standart karşılığı | Standart, madde/kontrol, nasıl karşılandığı |
| Risk, fırsat, kontrol | Tür, olay, kontrol noktası, kabul ölçütü |
| Ölçüm | KPI no, ad, tür, formül, birim, yön, başlangıç, hedef, uyarı sınırı, sıklık, kaynak, sorumlu, madde |
| Kanıt | Kayıt, yeri, saklama süresi |

- Süreç başına 2–4 KPI. En az biri **iş sonucu**, en az biri **kontrol** türündedir.
- Durum: hedefe ulaştıysa "Hedefte"; hedef ile uyarı sınırı arasındaysa "Uyarı"; sınırın dışındaysa "Hedef dışı"; boşsa "Ölçüm yok". Boş ölçüm sıfır sayılmaz.
- Hedefi skill önerir (`hedef_onay: false`), süreç sahibi onaylar. Onaysız hedef K2'yi durdurmaz, `OKUBENI.md`'de listelenir; K4'ü durdurur.
- Her standardın skill'inde `assets/surec_kutuphanesi.json` bulunur: aday süreç, KPI ve madde bağları. Kart firmanın rol ve sistem adlarıyla yazılmadan geçmez.

## 7. Hangi konu ayrı doküman olur?

Üç soru sorulur: Sahibi farklı mı? Akışı farklı mı? Kullanan birim farklı mı? Birine "evet" ise ayrı doküman; hepsi "hayır" ise ilgili dokümanda bölüm.

- `dokuman-listesi.md`'deki kademe sütunları başlangıç önerisi olur, son sözü bu üç soru söyler. Gerekçe profilde `dokumanlar[].ayrim` alanına yazılır.
- `Z` ve geçerli `M` içerikler hiçbir durumda düşmez.
- Kaldırılacak çelişkiler: `surec-ve-risk.md`'deki "Mikro 5–8, KOBİ 8–14" süreç sayısı sınırı ve "süreç kartı ayrı doküman açılmaz" kuralı; listelerdeki "Sayısal beklenti" tabloları.
- `olcek_hesapla` ayrıntı düzeyi ve rol birleşmesi için kalır.

## 8. Madde karşılaması

- `YS-LS-03 Madde Karşılama Matrisi` bugünkü kodsuz "Madde-Kanıt Matrisi"nin yerini alır. Sütunlar: standart, madde/kontrol, kısa başlık, süreç, doküman ve bölüm, sorumlu, beklenen kanıt, durum.
- Madde listesi her skill'de `assets/maddeler.json` dosyasındadır: numara ve kendi kısa başlığımız. Uygulanabilirlik Bildirgesi 27001, 27701 ve 42001'de ayrıca kalır ve aynı eşlemeden beslenir.
- **Durum kuralı:** "Uygulanıyor" için gerçekleşmiş kanıtın adı ve tarihi gerekir. Doküman var ama kanıt yoksa "Planlandı"; kanıt eksikse "Kısmen".
- **K2:** sahipsiz süreç, KPI'sız süreç veya karşılıksız madde/kontrol varsa geçmez. 4.3 uyarınca gerekçeli uygulanamaz maddeler (9001) ve gerekçeli hariç kontroller karşılanmış sayılır.
- **K4:** atıf verilen doküman ve bölüm sette aranır, köprüler denetlenir.
- Süreç kaydı olmayan eski projelerde bu yeni denetimler çalışmaz, uyarı verilir.

## 9. Kodlar

- Biçim: `YS-[TÜR]-[NO]` veya `YS-[KIS]-[TÜR]-[NO]`; alt form eki `-NN` kalır.
- `KIS` kapalı listedir: BG 27001, KV 27701, KY 9001, ÇY 14001, İG 45001, İS 22301, HY 20000-1, YZ 42001, MM 10002. Hiçbiri tür koduyla çakışmaz.
- Yeni türler: `SK` süreç kartı, `SN` sunum. Süreç birden çok standarda hizmet ettiği için kart her zaman `YS-SK`.
- Geçiş yalnız ön ek değiştirir, numara korunur: `BGYS-PR-09` → `YS-BG-PR-09`.
- **KY ile KV tek harf farklıdır.** Bu yüzden atıflarda kod yanında doküman adı da yazılır; kod-ad uyuşmazlığı taramada bloker olur.
- Dokuz standardın hedef tabloları `YS-FR-06`'da birleşir: BGYS-FR-04, KVYS-FR-04, HYYS-FR-04, İSYS-FR-04, YZYS-FR-02, KYS-PN-01, KYS-PN-03, ÇYS-PN-02, İSGYS-PN-05, MMYS-PN-02. Eylem planı sütunları (kaynak, termin, faaliyet) aynı dosyada "Eylem Planı" sayfası olur. Ayrıntılı işletim kayıtları (SLA ölçümü, şikâyet eğilimi, enerji tüketimi) kalır ve KPI'nın veri kaynağı olur.
- Okuma tarafı eski `BGYS-…` ve noktalı `YS.KV.PR.03` kodlarını tanır. `evals/sonuclar` ve `DEGISIKLIKLER.md` geçmiş kayıttır, değiştirilmez.

## 10. Dil

- Profilde `dil: "tr" | "en"`, dokümanda `kimlik.dil` ile değiştirilebilir.
- Etiketler, bölüm adları, Excel sütunları ve liste değerleri `_ortak/scripts/dil.json` içindedir. Formüller liste değerlerini bu dosyadan alır; Türkçe sabit değer İngilizce dosyada kalmaz.
- İngilizce dosya adı: `YS-PR-01 EN Risk Management.docx`. Kod aynıdır, dil belgede `en-GB`.
- Üretim, eksik çeviri veya belgede kalan Türkçe metin bulursa durur. Özel adlar ve mevzuat adları profildeki istisna listesindedir.
- İki dil birlikte istenirse hangi sürümün esas olduğu kapakta yazar.

## 11. Görünüm

- `ys_kimlik.py` logodan ana, vurgu, açık zemin ve çizgi rengini çıkarır; metin kontrastı en az 4,5:1 olana kadar tonu koyulaştırır. Sonuç kullanıcıya gösterilir, onaydan sonra profile yazılır. Logo tek renkse vurgu, ana rengin koyu tonudur.
- Öncelik: onaylı palet > firma şablonu > varsayılan. `birebir` modda firma şablonuna dokunulmaz.
- Durum renkleri (yeşil, sarı, kırmızı) palete bağlı değildir ve her zaman yazıyla birlikte kullanılır.
- Kapak EK, PR ve PN'de; PL tek sayfa; SK 1–2 sayfa; TL, FR ve SK kapaksız.
- Excel: Bilgi sayfası, 4. satırda başlık, A4 yatay, tekrarlı başlık, alt bilgi.

### 11.1 Onay bilgisinin yeri

Onay bilgisi her dokümanda tek yerdedir, alt bilgide yer almaz (danışman kararı, 24.12.2026).

| Doküman | Hazırlayan / kontrol eden / onaylayan |
|---|---|
| EK, PR, PN | Kapaktaki doküman kontrol tablosu; belge sonunda tekrar edilmez |
| PL, SK | Belge sonunda küçük tablo |
| TL | Belge sonunda tek satır |
| FR | Formda yazmaz, `YS-FR-05`'te tutulur; formda yalnız dolduran ve onaylayan kişinin alanları bulunur |
| Excel | Bilgi sayfası |
| SN | Kapak slaydı |

- Alt bilgi: gizlilik, "Basılı kopya kontrolsüzdür", Sayfa X / Y. Kod, revizyon ve tarih üst bilgidedir.
- Yalnız unvan yazılır. Onay kanıtı `YS-FR-05`'tedir: onaylayan unvan, onay tarihi, onay kaydının yeri.
- Hazırlayan ile onaylayan aynı rolse gerekçe istenir; gerekçe yoksa tarama uyarı verir.
- Kalkanlar: `saha` profilindeki alt bilgi şeridi (`altbilgi_serit`) ve `kapakli` profilin belge sonu onay bloğu. `Sahip / Saklama` bilgisi TL'de onay satırına, FR'de `YS-FR-05`'e taşınır.
- `birebir` modda firma şablonunun düzeni korunur.

## 12. El Kitabı ve Kontroller Eki

**Değişiklik (2026-12-25, danışman kararı):** El kitabı PowerPoint'tir. İlk tasarımdaki Word el kitabı ile ayrı Denetim Sunumu kaldırıldı, çünkü ikisi aynı bilgiyi taşıyordu. Ek A kontrolleri el kitabını uzattığı için bağlantıyla açılan ek dosyaya taşındı.

- El Kitabı (`YS-EK-01`): kapak, içindekiler, kuruluş ve bağlamı, ilgili taraflar, kapsam ve hariç tutmalar, süreç haritası, görev ve iletişim, madde dizini, 4'ten 10'a maddeler, ilgili dokümanlar, doküman bilgisi. 10002 kendi madde yapısıyla gider.
- Kontroller Eki (`YS-SN-01`): 27001, 27701 ve 42001 Ek A kontrolleri. Bu standartlar kapsamda değilse üretilmez.
- Entegre sette ortak madde tek slayttır; üstte her standardın kendi madde numarası yazar. Standarda özel maddeler ayrı slayttır.
- Madde slaydı: ne yapıyoruz, sorumlu, süreç ve göstergeler, doküman köprüsü, kanıt ve yeri, durum.
- Ek A kontrolleri tema başına gruplanır; bir slaytta en çok 6 kontrol.
- Başlık gerçek yer tutucudur, gövde en az 12 pt'dir; sığmayan içerik sonraki slayta geçer.

## 13. Firmaya özel görsel

- **Katman 1 (`ys_gorsel.py`):** süreç haritası, petek ve bölüm görselleri düzenlenebilir PowerPoint şekilleridir. Firmanın kendi süreçlerinden ve paletinden çizilir; aynı girdi aynı sonucu verir.
- **Katman 2 (isteğe bağlı):** kapak ve bölüm ayraçları için `gorsel_tarifi.md` yazılır. Tarifte sektör, iş türü ve renkler bulunur; firma, müşteri ve kişi adı bulunmaz. Görselde yazı, logo ve gerçek kişi olmaz. Danışman onaylamadan sunuma girmez. Araç yoksa katman 1 kullanılır.

## 14. Riskler

| Risk | Önlem |
|---|---|
| Kod geçişi 9 skill'e yayılıyor | Önce okuma tarafı iki biçimi tanır, sonra skill skill geçiş; her adımda bütün testler |
| Excel başlığının 4. satıra inmesi formülleri bozar | Formüller başlık satırını sabitten değil motordan alır; formül testleri iki dilde |
| KPI'lar göstermelik kalır | İş sonucu + kontrol zorunluluğu, veri kaynağı ve sorumlu olmadan K2 geçmez |
| `python-pptx` 2024'ten beri güncellenmiyor | Yalnız `ys_pptx.py` içinde kullanılır, sürüm sabitlenir |

## 15. Uygulayıcıya bırakılanlar

JSON alan adları, simgelerin biçimi, renk çıkarma yöntemi, test dosyalarının bölünmesi.
