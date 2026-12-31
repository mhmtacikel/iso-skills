# İçerik Rehberi — Kalite Çıtası ve Örnek Metinler

## İçindekiler

- 1. Kapsam beyanı
- 2. Envanter kaydı
- 3. Risk ile etkinin ayrımı — aynı sistem, iki kayıt
- 4. İnsan gözetimi
- 5. Veri kökeni
- 6. Model kartı (A.6.2.7)
- 7. `[DOLDURULACAK]` ve `[ÖRNEK]`
- 8. Ton kontrolü

Her örneğin zayıf ve güçlü sürümü verilmiştir.

---

## 1. Kapsam beyanı

**Zayıf:** "Şirketimizde kullanılan yapay zekâ sistemleri YZYS kapsamındadır."

**Güçlü:**
> Bu yapay zekâ yönetim sistemi, ACME Sigorta A.Ş.'nin İstanbul Genel Müdürlük
> lokasyonunda;
>
> - **YZ sağlayıcı ve YZ üreticisi** sıfatıyla ürettiği **hasar dosyası ön
>   değerlendirme modeli** (YZS-001) ve **müşteri talep sınıflandırma modeli**
>   (YZS-002),
> - **YZ müşterisi** sıfatıyla işlettiği **üçüncü taraf büyük dil modeli tabanlı
>   müşteri asistanı** (YZS-003)
>
> sistemlerinin tasarım, geliştirme, devreye alma, işletim ve emekliye ayırma
> aşamalarını kapsar.
>
> **Kapsam dışı:** Pazarlama biriminin içerik taslağı üretiminde kullandığı genel
> amaçlı üretken YZ araçları, kişiler hakkında karar üretmemesi ve kurumsal veriye
> erişmemesi nedeniyle kapsam dışıdır; kullanımı YS-YZ-PL-03 Sorumlu Kullanım
> Politikası ile yönetilir.
>
> Uygulanabilirlik Beyanı YS-LS-03 Rev. 01 geçerlidir.

Rol ayrımını sistem bazında yapmak 42001'e özgüdür ve denetçinin hangi
gereklilikleri arayacağını netleştirir.

---

## 2. Envanter kaydı

**Zayıf:** `YZ-03 | ChatGPT | Müşteri hizmetleri | Aktif`

**Güçlü:**

| Alan | Değer |
|---|---|
| YZ No / Adı | YZ-03 / Müşteri Asistanı (poliçe bilgilendirme sohbet botu) |
| Sağlayıcı / Model tipi | [Sağlayıcı] · üçüncü taraf büyük dil modeli, RAG mimarisi ile poliçe dokümanlarına bağlı |
| Kuruluşun rolü | YZ müşterisi (model geliştirilmiyor; sistem entegrasyonu kuruluşa ait) |
| Amaçlanan kullanım | Mevcut poliçe sahiplerinin teminat kapsamı, prim ve yenileme tarihi sorularının yanıtlanması |
| **Yasak / amaç dışı kullanım** | Hasar kararı verme, teminat kapsamı dışı beyanı, tıbbi veya hukuki tavsiye, yeni poliçe satışı, fiyat taahhüdü |
| Kullanıcı grubu | Poliçe sahipleri (web ve mobil) |
| **Etkilenen kişi grubu** | Poliçe sahipleri ve lehtarları — yanlış bilgi maddi karar hatasına yol açabilir |
| Karar özerkliği | İçerik üretimi; bağlayıcı karar üretmez, her yanıtta insan desteğine yönlendirme bağlantısı bulunur |
| İşlenen veri | Poliçe numarası, teminat bilgisi, sohbet geçmişi — kişisel veri var, özel nitelikli yok |
| Yaşam döngüsü / Kritiklik | İşletim / Yüksek |
| İF No / VG No / Süreç No | İF-09 / VG-04 / SR-05 |
| Risk kaydı / Etki değerlendirmesi | R-YZ-014, R-YZ-019 / ED-YZ-03 |

"Yasak / amaç dışı kullanım" sütunu A.9.4'ün doğrudan kanıtıdır ve boş bırakılamaz.

### Sistem bileşenleri

YZ sistemi birçok parçadan oluşur: yanıtı üreten model, okuduğu belgeler, verilen komut metni, çalıştığı sunucu ve sonucu kontrol eden kişi. 42001'in A.4 kontrolleri bu parçaların belgelenmesini ister. Kayıt yeri `YS-YZ-LS-04` dosyasının "Sistem Bileşenleri" sayfasıdır. Büyük ölçekte aynı sayfa `YS-YZ-LS-02` adıyla ayrı dosya olur; ikisi birlikte tutulmaz.

**Sistem mi, bileşen mi?**

| Durum | Kayıt |
|---|---|
| Kendi amacı, kullanıcısı ve etkilediği kişi var | Sistem (`YZ-01`) |
| Yalnız bir sistemin çalışmasını sağlıyor | Bileşen (`BL-01`) |
| Hazır yazılımın içindeki YZ özelliği, kuruluşun bir işinde kullanılıyor | Ayrı sistem |
| Aynı modeli üç sistem kullanıyor | Tek bileşen; YZ No hücresine üç numara yazılır |

**Zayıf:** `BL-01 | Yapay zekâ modeli | Aktif`

**Güçlü** (müşteri asistanı YZ-03'ün bileşenleri):

| BL No | Tür | Bileşen adı ve sürümü | Ne işe yarar | Bağlı kayıt | Değişirse |
|---|---|---|---|---|---|
| BL-04 | Model veya karar kuralı | [Sağlayıcı] dil modeli, 2026-05 sürümü | Yanıt metnini yazar | SG-02 | Yeniden dene |
| BL-05 | Bilgi kaynağı | Poliçe genel şartları, Eylül 2026 baskısı | Yanıtın dayandığı metni sağlar | VS-04 | Yeniden dene |
| BL-06 | Komut metni ve ayarlar | Asistan komut metni v7 | Hangi soruya yanıt verilmeyeceğini belirler | YS-YZ-FR-04 | Yeniden dene |
| BL-07 | İşlem altyapısı | [Sağlayıcı] bulutu, Almanya | Modeli çalıştırır | VG-04 | Yalnız kaydet |
| BL-08 | İnsan gözetimi rolü | Müşteri Hizmetleri Uzmanı | Haftada 50 yanıtı okur, hatalıyı düzeltir | YS-FR-01 | Etki değerlendirmesini yenile |

- Aynı bilgi iki yere yazılmaz. Verinin nereden geldiği ve kalitesi `YS-YZ-LS-03`'te, sözleşme bilgisi `YS-YZ-LS-06`'da durur; bileşen satırı yalnız numarayı taşır.
- Hazır hizmet kullanan firma modelin eğitim verisini çoğu zaman bilmez. Hücreye "Sağlayıcı açıklamıyor" yazılır ve bilgi sağlayıcıdan istenir. Tahmin yazılmaz.
- Kullanımdaki her sistemde en az bir model veya karar kuralı, bir veri ya da bilgi kaynağı, bir işlem yeri ve bir gözetim rolü bulunur. Eksik olan tür "Bileşen Uyarısı" sütununda görünür. Tür gerçekten yoksa satır "Uygulanmaz" durumuyla açılır ve nedeni Not sütununa yazılır.

Alanlar G7 ülkelerinin Mayıs 2026 tarihli YZ bileşen listesi rehberiyle ve CycloneDX kılavuzuyla karşılaştırıldı. İkisi zorunlu değildir. Makinenin okuyacağı ayrıntılar (dosya özeti, paket kimliği) forma alınmadı; kendi modelini geliştiren firma bunları teknik dosyada tutar.

---

## 3. Risk ile etkinin ayrımı — aynı sistem, iki kayıt

**Zayıf:** Tek tabloda "Model yanlış cevap verebilir | Yüksek | İzleniyor."

**Güçlü:**

> **Risk R-YZ-019 (`YS-YZ-FR-03`)** — Kaynak: YZ-03 Müşteri Asistanı, ED-YZ-03.
> Senaryo: poliçe metnindeki istisna maddesi modele giden metnin dışında kaldığında
> asistan teminatı olduğundan geniş gösterir; poliçe sahibi karşılanmayacak bir masraf
> yapar, kuruluş uyuşmazlık ve itibar kaybıyla karşılaşır.
> Olasılık 3. Kuruluşa etki 3, bireye etki 4, topluma etki 1 → tablo Orta. Yapılan
> masraf geri alınamadığı için seviye bir basamak yükselir: **Yüksek**. Kırılgan grup:
> Hayır; zarar güç farkından değil, yanlış bilgiden doğuyor. Özel korunma gerektiren
> kişi: Yaşlı; yanıt büyük yazıyla gösterilir ve telefonla destek seçeneği sunulur.
> Karar: azalt. Kontroller: kaynak sınırlama (A.6.2.6), sınırlılık bildirimi (A.8.2),
> haftalık örneklem kontrolü. Artık: 1 / 3 / 4 / 1 → tablo Düşük, zarar geri
> çevrilemediği için Orta; kabul makamı belirlenen yönetim: Dijital Kanallar Müdürü.
>
> **Etki Değerlendirmesi ED-YZ-03 (`YS-YZ-FR-04`)** — Etki alanı: Kişi: Maddi sonuçlar.
> Etkilenen taraf: poliçe sahibi, özellikle yaşlı kullanıcılar. Fayda: mesai dışında
> teminat bilgisine erişim. Şiddet 4 × olasılık 3 → Yüksek; tersine çevrilebilir:
> **Hayır** (yapılan masraf geri alınamaz). Azaltıcı önlem: teminat sorularında istisna
> maddesinin yanıta zorunlu eklenmesi; tutar içeren her yanıtta müşteri temsilcisine
> yönlendirme. İzleme: aylık örneklemde istisna atlama oranı (hedef ≤ %1).

Etki değerlendirmesi kime, nasıl ve ne kadar zarar verildiğini ve faydayı çözümler.
Risk formu bu sonucu puanlar, kararı, sorumluyu ve artık risk kabulünü taşır. Biri
diğerinin yerine geçmez; aynı metin iki yere kopyalanmaz.

### YS-YZ-PR-17 YZ Risk Değerlendirme Yöntemi

En çok 3–4 sayfa. Tek standartta bu içerik `YS-PR-01`'in "Yöntem" bölümüdür.

Tablolar elle yazılmaz: `{{tablo:risk_olasilik}}`, `{{tablo:risk_etki}}`, `{{tablo:risk_seviye}}`, `{{tablo:risk_kabul}}` (`risk-cercevesi.md` §2).

1. **Değerlendirme birimi:** YZ sistemi (`YZ`) ve kullanım amacı; amaç değişince yeniden değerlendirme.
2. **Üç etki ölçeği:** kuruluş, birey veya grup, toplum; 1–5 her basamak için firmanın sistemlerinden örnek.
3. **Kırılgan grup ve geri çevrilemez zarar:** seviyenin en çok bir basamak yükselmesi. Kırılgan grup, zarar taraflar arasındaki güç farkından doğuyorsa seçilir. Geri çevrilemez zarar kuralı risk formunda bireye veya topluma etki 4 ve üstünde, etki değerlendirmesinde şiddet 4 ve üstünde uygulanır.
4. **Etki değerlendirmesi bağı:** `YS-YZ-FR-04`'te Orta veya Yüksek çıkan zarar risk formunda satır olur (6.1.4 sonucu 6.1.2'de dikkate alınır). Kişisel veri de varsa `YS-KV-FR-03` ayrıca yapılır.
5. **Kontrol seçimi:** Ek A ile karşılaştırma ve Uygulanabilirlik Beyanı.
6. **Onay ve tetikleyiciler:** onay ve kabul için belirlenen yönetimin hangi rol olduğu; Yüksek seviyede üst yönetim; model güncellemesi, yeni kullanıcı grubu, olay.
7. **Kayıtlar:** `YS-YZ-LS-04`, `YS-YZ-FR-03`, `YS-YZ-FR-04`, `YS-LS-03`.

---

## 4. İnsan gözetimi

**Zayıf:** "Sistem insan gözetimi altında çalışmaktadır."

**Güçlü:**
> **İnsan gözetimi (ED-YZ-01, İnsan Gözetimi sayfası):** Hasar ön değerlendirme modeli (YZS-001) hiçbir
> koşulda nihai karar üretmez; çıktısı bir öneri skorudur.
>
> - **Gözeten:** Hasar Eksperi (yetki seviyesi 2 ve üzeri).
> - **Devreye girme eşiği:** Tüm dosyalar eksper onayından geçer. Model skoru
>   ile eksper kararının uyuşmadığı dosyalar ayrıca Hasar Müdürü'ne düşer.
> - **Müdahale için sunulan bilgi:** Eksper ekranında model skoru, skoru en çok
>   etkileyen üç faktör ve modelin güven aralığı gösterilir; ham dosya her zaman
>   erişilebilirdir.
> - **Müdahale süresi:** Eksperin karar süresi dosya başına asgari 4 dakika
>   olacak şekilde iş akışı tasarlanmıştır; bu süre altındaki kararlar aylık
>   raporda işaretlenir.
> - **Sistemi durdurma:** Dijital Kanallar Müdürü tek başına modeli devre dışı
>   bırakabilir; bu durumda süreç tamamen manuel akışa döner (YS-YZ-PR-06 §9).
> - **Gözetim etkinliği izlemesi:** Eksperin model önerisinden saptığı dosya
>   oranı aylık izlenir. Oranın %2'nin altına düşmesi, gözetimin biçimselleştiği
>   sinyali olarak değerlendirilir ve incelemeye alınır.

Son madde ayırt edicidir: hiç müdahale edilmeyen bir gözetim mekanizması
çalışmıyor olabilir. Bunu izlemek denetçiye olgunluk gösterir.

---

## 5. Veri kökeni

**Zayıf:** `Eğitim verisi | Kurum içi | 500 bin kayıt`

**Güçlü:**

| Alan | Değer |
|---|---|
| Veri seti | VS-004 Geçmiş hasar dosyaları (2019–2025) |
| Kaynak türü | Kurum içi üretim (hasar yönetim sistemi) |
| **Köken** | 2019-01 – 2025-12 arası kapatılmış hasar dosyalarından, Hasar Yönetim Sistemi'nden 2026-02-14 tarihli tek seferlik dışa aktarımla alındı. Aktarım kaydı: DATA-EXP-2026-011. Kimlik bilgileri aktarım sırasında sözde-anonimleştirildi (eşleme tablosu Hukuk biriminde ayrı tutulur). |
| **Kullanım izni / hukuki dayanak** | Sigorta sözleşmesinin ifası ve meşru menfaat (KVKK m.5/2-c, 5/2-f); model geliştirme amacı VERBİS bildiriminde yer almaktadır. |
| Temsil edicilik | Coğrafi dağılım kurum portföyüyle uyumlu; **ancak 2020–2021 pandemi döneminde hasar tipi dağılımı atipiktir ve bu dönem ayrıca ağırlıklandırılmıştır.** |
| Bilinen yanlılık | Portföyde büyükşehir ağırlığı yüksek (%71); kırsal hasar tiplerinde örneklem seyrek — model bu segmentte daha düşük güven aralığı üretiyor, ED-YZ-02'de ele alındı. |
| Ön işleme | Aykırı değer temizliği (üst %0,5 tutar), eksik alan doldurma (medyan), metin alanlarında kişi adı maskeleme |
| Saklama / sahip | 10 yıl (mevzuat) / Hasar Veri Sahibi |

"Bilinen yanlılık" alanını boş bırakma. Bilinmiyorsa `[DOLDURULACAK:
temsil edicilik analizi yapılmamış — VS-004 için planlanmalı]` yaz. Yanlılık
olmadığını iddia etmek, olduğunu söylemekten çok daha risklidir.

---

## 6. Model kartı (A.6.2.7)

Teknik dokümantasyon gerekliliğini karşılamanın en temiz yolu. Asgari başlıklar:

```
1. Model kimliği        : ad, sürüm, tarih, sahibi, iletişim
2. Amaçlanan kullanım   : kapsam, kullanıcı, karar bağlamı
3. Uygun olmayan kullanım: açıkça yasaklananlar
4. Mimari ve yaklaşım   : model tipi, girdi/çıktı, temel bileşenler
5. Eğitim verisi        : kaynak, dönem, hacim, ön işleme, bilinen sınırlar
6. Performans           : metrikler, ölçüm koşulları, test seti tanımı
7. Adillik değerlendirmesi: seçilen metrik, gruplar, sonuçlar, ödünleşimler
8. Bilinen sınırlılıklar: nerede iyi çalışmaz, hangi girdilerde güvenilmez
9. İnsan gözetimi       : gözetim modeli, müdahale yolu
10. İzleme              : izlenen metrikler, kayma tespiti, yeniden eğitim tetikleyicisi
11. Sürüm geçmişi       : değişiklikler ve gerekçeleri
```

6. ve 7. maddelerdeki sayıları **asla uydurma.** Tablo iskeletini üret,
`[DOLDURULACAK: test seti üzerinde ölçülecek]` bırak.

---

## 7. `[DOLDURULACAK]` ve `[ÖRNEK]`

42001'de özellikle katı ol. **Uydurulamayacaklar:** model performans metrikleri,
adillik test sonuçları, doğruluk oranları, olay kayıtları, kullanıcı geri
bildirim skorları, veri kalitesi ölçümleri.

Sahte bir adillik metriği yalnızca denetimi değil, o sistemden etkilenen
kişileri de yanıltır. Bu skill'in üreteceği en zararlı çıktı budur; metodoloji
ve boş tablo üret, ölçümü kuruluş yapsın.

---

## 8. Ton kontrolü

1. **Her YZ sisteminin hem risk hem etki kaydı var mı?** Yoksa 42001 karşılanmadı.
2. **Etki değerlendirmesinde "etkilenen taraf" kullanıcıdan farklı mı?**
   Aynıysa muhtemelen dolaylı etkilenenleri atladın.
3. **İnsan gözetimi tarif edilmiş mi, yoksa sadece iddia mı edilmiş?**
4. **Amaç dışı kullanımlar yazılı mı?**
5. **Bu metinde uydurulmuş bir sayı var mı?** Varsa çıkar.
