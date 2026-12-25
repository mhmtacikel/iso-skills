# ISO 14001:2026 Geçişi

## İçindekiler

- 1. Durum ve hedef sürüm kararı
- 2. Kaynak güvenilirliği kuralı
- 3. Beklenen değişiklik başlıkları
- 4. Geçiş boşluk analizi akışı
- 5. Sette yapılacak değişiklikler
- 6. Yapılmayacaklar

---

## 1. Durum ve hedef sürüm kararı

- **ISO 14001:2026** 15 Nisan 2026'da yayımlandı. Belgelendirme kuruluşlarının
  duyurularına göre geçiş süresi yaklaşık **36 ay**; 2015 sertifikalarının
  geçerliliği **Nisan 2029** civarında sona erer (kesin son gün sertifikanın
  düzenlenme tarihine ve belgelendirme kuruluşu kurallarına bağlıdır — kullanıcının
  belgelendirme kuruluşundan teyit edilir).
- Bu skill'in elindeki birincil Türkçe metin **TS EN ISO 14001:2015**'tir (TSE, TK29).
  2026'nın TS EN Türkçe metni proje klasörüne konmadıkça 2026 madde ifadeleri
  doğrudan alıntılanmaz.
- **Hedef sürüm K1'de sorulur ve `standartlar[].surum` alanına yazılır:**

| Durum | Önerilen hedef | `surum` | `kayitlar_14001.py --surum` |
|---|---|---|---|
| İlk belgelendirme, denetim 2027 sonundan önce, belgelendirme kuruluşu 2015'e hâlâ ilk belge veriyor | 2015 (+Amd 1:2024) + 2026'ya hazır yapı | `"2015"` | `2015` |
| İlk belgelendirme, belgelendirme kuruluşu yalnız 2026'ya belge veriyor veya denetim 2027 sonrası | 2026 | `"2026"` | `2026` |
| 2015 sertifikalı, geçiş istiyor | 2026 + geçiş boşluk analizi (§4) | `"2026"` | `2026` |
| 2015 sertifikalı, geçiş henüz planlanmıyor | 2015; OKUBENI'de geçiş son tarihi uyarısı | `"2015"` | `2015` |

Hangi sürüm seçilirse seçilsin set **Uyumlaştırılmış Yapı (Harmonized Structure)**
mantığıyla kurulur: değişikliklerin planlanması ayrı bir süreç (`YS-PR-02`) olarak
zaten vardır; iklim değişikliği 4.1'de gerekçeli değerlendirilir. Böylece 2015 seti
2026'ya küçük revizyonla geçer.

## 2. Kaynak güvenilirliği kuralı

- **Madde numaraları ve başlıkları** ISO 14001:2026'nın herkese açık önizlemesindeki
  içindekiler sayfasından doğrulanmıştır (24.12.2026): 6.1.4 Risk ve fırsatlar,
  6.1.5 Faaliyetlerin planlanması, 6.3 Değişikliklerin planlanması, 10.1 Sürekli
  iyileştirme, 10.2 Uygunsuzluk ve düzeltici faaliyet. 10.3 yoktur.
- §3 tablosundaki **şart özetleri** belgelendirme kuruluşlarının yayımladığı ikincil
  kaynaklara dayanır; ISO/TS EN metniyle teyit edilir. Teyit edilmemiş bir şart
  dokümana yazılırken `[TEYİT: ISO 14001:2026 madde no]` etiketi korunur.
- Kullanıcı 2026 metnini (PDF) proje klasörüne koyarsa önce onu oku; §3'ü o metne göre
  düzelt ve `OKUBENI.md`'de "2026 madde eşlemesi resmi metinden yapıldı" diye belirt.
- 2015 sertifikalı kuruluşa "2015 artık geçersiz" deme; geçiş süresi içinde
  geçerlidir.

## 3. Beklenen değişiklik başlıkları

| Konu | 2015 + Amd 1:2024 | 2026'da beklenen | Sette etkisi |
|---|---|---|---|
| Yapı | Annex SL (2012 yüksek seviye yapı) | Uyumlaştırılmış Yapı (Harmonized Structure) ile hizalama | Madde başlıkları ve eşleme tablosu (`YS-EK-01` madde matrisi) güncellenir |
| İklim değişikliği | Amd 1:2024 ile 4.1/4.2'ye eklendi | Metne bütünleşik; çevresel durumlar (iklim, biyoçeşitlilik, kirlilik, kaynak erişimi) vurgusu güçlü | `YS-LS-01` çevresel durum satırları; 6.1 risk/fırsat bağlantısı |
| Değişikliklerin planlanması | 8.1 ve Ek A.1 içinde dağınık | Ayrı alt madde (Uyumlaştırılmış Yapı 6.3) | `YS-PR-02` 6.3'e eşlenir; YGG ve 4.4'e bağlanır |
| Risk ve fırsatlar | 6.1.1 içinde boyut/yükümlülük ile birlikte | Boyutlar, uygunluk yükümlülükleri ve risk/fırsat belirleme alt maddeleri daha net ayrıştırıldı | `YS-PR-01` ve `YS-ÇY-LS-02` bölüm başlıkları; risk ve fırsatlar 6.1.4, faaliyet planı 6.1.5 |
| Yaşam döngüsü ve dış kaynak | 8.1 a–d | Dışarıdan temin edilen prosesler ve değer zinciri kontrolüne açıklık | `YS-ÇY-PR-10` kontrol türü ve kapsamı tablosu |
| İyileştirme sırası | 10.1 Genel, 10.2 Uygunsuzluk, 10.3 Sürekli iyileştirme | 10.1 Sürekli iyileştirme, 10.2 Uygunsuzluk ve düzeltici faaliyet | Yalnız madde matrisi |
| Ek A | Kullanım kılavuzu | Genişletilmiş açıklamalar | Yorum referansı güncellenir |

## 4. Geçiş boşluk analizi akışı

2015 sertifikalı kuruluş 2026'ya geçiyorsa:

1. Mevcut seti ve son dış tetkik raporunu iste; sertifika tarihini ve belgelendirme
   kuruluşunun geçiş denetimi takvimini sor.
2. `07_Denetim_Hazirlik/ISO 14001 2026 Geçiş Boşluk Analizi.xlsx` yol göstericisini
   `scripts/ys_xlsx.py` ile `YSKayit(..., kod="Yol Gösterici")` vererek üret. Sütunlar:
   `Konu | 2015 Madde | 2026 Madde [TEYİT] | Değişiklik Özeti | Mevcut Doküman |
   Boşluk | Aksiyon | Sorumlu | Termin | Durum`.
3. Her §3 satırı için boşluk kararını kullanıcıyla teyit et; yeni doküman gerekmiyorsa
   revizyon notu yaz.
4. Değişen dokümanları `_kaynak/` üzerinden revize et (rev `01`), `YS-FR-05`'te
   revizyon geçmişini güncelle.
5. Geçiş için farkındalık eğitimi (`YS-FR-01` satırı) ve geçiş sonrası iç tetkik
   (`YS-ÇY-PN-05`) planla; YGG'de geçiş kararını kayıt altına al (`YS-FR-03`).

## 5. Sette yapılacak değişiklikler

- Kimlik bloğundaki `standart` alanı: `TS EN ISO 14001:2015 (+ Amd 1:2024)` veya
  `ISO 14001:2026` (TS EN 2026 yayımlandıysa onun künyesi teyit edilerek).
- `YS-EK-01` Madde–Doküman Matrisi: seçili sürümün madde numaraları; 2026'da
  teyit edilmemiş numaralar etiketli.
- Excel kayıtlarında `--surum` ile kimlik şeridi.
- `OKUBENI.md`: hedef sürüm, geçiş son tarihinin belgelendirme kuruluşundan teyit
  edileceği notu.

## 6. Yapılmayacaklar

- 2026 madde metnini veya numarasını ikincil kaynaktan kesinmiş gibi yazmak.
- 2015 sürümüne mülga/eski sürüm muamelesi yapmak (tarama `14001:2004` atfını
  blokerler; `14001:2015` atfı geçerlidir).
- Geçiş adı altında tüm seti yeniden kodlamak: kodlar değişmez, yalnız içerik ve
  madde eşlemesi revize edilir.
