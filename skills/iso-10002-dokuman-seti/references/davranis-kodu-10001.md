# ISO 10001:2018 Davranış Kodu Modülü

## İçindekiler

- 1. Modül ne zaman seçilir
- 2. Modülün dokümanları
- 3. Kod hazırlama kuralları (10001 madde 6)
- 4. Uygulama, izleme ve gözden geçirme (madde 7–8)
- 5. 10002 ile bağlantı noktaları
- 6. Yazım hataları ve yasal sınırlar

---

## 1. Modül ne zaman seçilir

ISO 10001 "Kalite yönetimi — Müşteri memnuniyeti — Kuruluşlar için davranış
kodlarına yönelik kılavuz" standardıdır. Davranış kodu, kuruluşun müşterilere verdiği
**ölçülebilir taahhütler** (ör. "siparişler 3 iş günü içinde kargoya verilir",
"iade bedeli 7 gün içinde ödenir", "telefonla ulaşan müşteriye 60 saniyede yanıt")
ve bu taahhütler tutulmazsa ne olacağıdır.

Modül K1'de sorulur ve yalnız şu durumlarda önerilir:
- Kuruluş müşterilere zaten yazılı hizmet taahhütleri veriyor (web sitesi, sözleşme,
  reklam) ve bunları sistematik yönetmek istiyor.
- Sektör birliği veya müşteri bir davranış kodu bekliyor.
- Kuruluş 10002 belgesiyle birlikte 10001'e uygunluk beyanı istiyor.

Seçildiyse profilde `standartlar` listesine `{"kod": "iso-10001", "surum": "2018"}`
eklenir; `kayitlar_10002.py` bunu görünce `kod` kaydını otomatik üretir (veya
`--kod-modulu`).

## 2. Modülün dokümanları

| Kod | Doküman | 10001 maddesi |
|---|---|---|
| `YS-MM-PL-02` | Müşteri Memnuniyeti Davranış Kodu (müşteriye yayımlanan metin) | 6.4, Ek H |
| `YS-MM-PR-09` | Davranış Kodu Yönetim Prosedürü (mikro'da `YS-MM-PL-02` içinde bölüm) | 5.2, 6.6–6.8, 7, 8 |
| `YS-MM-LS-08` | Davranış Kodu Taahhüt ve Performans Takip Listesi (`kod`) | 6.5, 7, 8.2 |

Kod iletişim planı (6.7) `YS-MM-LS-08` "İletişim Planı" sayfasındadır; kodla ilgili
şikâyetler ayrı liste açılmadan `YS-MM-LS-01`'e "Davranış kodu taahhüdü" kategorisiyle
işlenir; kodla ilgili memnuniyet (8.3) `YS-MM-LS-07`'de ayrı satırla ölçülür.

## 3. Kod hazırlama kuralları (10001 madde 6)

1. **Amaç belirleme (6.1):** kodun çözmek istediği müşteri sorunu ve ölçülebilir amaç.
2. **Bilgi toplama (6.2):** sorunlar nasıl ortaya çıkıyor, başka kuruluşlar ne yapıyor,
   kaynak etkisi, yasal şartlar, riskler/fırsatlar. Girdi: şikâyet trendi
   (`YS-MM-LS-06`).
3. **İlgili taraf girdisi (6.3):** müşteri, bayi, tüketici örgütü, personel görüşü;
   kaydı tutulur.
4. **Kod metni (6.4):** açık, kısa, doğru, **yanıltıcı olmayan**, hedef kitlenin
   dilinde. İçerik: kapsam ve amaç; **yerine getirilebilir taahhütler ve
   sınırlamaları**; tanımlar; kodla ilgili soru ve şikâyetin kime/nasıl iletileceği;
   taahhüt tutulmazsa yapılacak işlem (telafi).
5. **Performans göstergeleri (6.5):** her taahhüdün göstergesi, hedefi ve ölçüm
   yöntemi (`YS-MM-LS-08` Taahhütler sayfası).
6. **Prosedürler (6.6):** kodun duyurulması, personel eğitimi, taahhüt tutulmadığında
   çözüm, kayıt, performans değerlendirme, kod yerine getirme bilgisinin açıklanması.
7. **İletişim planı (6.7)** ve **kaynaklar (6.8):** telafi bütçesi dahil.

Kod yayımlanmadan önce **test** edilir (6.4 son paragraf): bir dönem iç ölçümle
taahhüdün tutulabildiği gösterilmeden yayımlanmaz.

## 4. Uygulama, izleme ve gözden geçirme (madde 7–8)

- 7: prosedürler uygulanır; telafi sunulur; uymama hızla ele alınır. Kayıtlar: kaynak
  kullanımı, kod eğitimi, iletişim planının uygulanması, kodla ilgili soru/şikâyetler
  ve telafiler.
- 8.2: taahhüt bazında performans (`Karşılandı mı?` formülü); **kod öncesi değer**
  ile karşılaştırma ("Önce-Sonra" sayfası); kodla ilgili şikâyetlerin trend analizi;
  kodu anmayan ama kodla ilgili şikâyetlerin de değerlendirilmesi.
- 8.3: kodla ilgili müşteri memnuniyeti (anket, izin veriliyorsa simülasyon).
- 8.4: kod ve çerçevesinin düzenli gözden geçirilmesi — YGG gündemine bağlanır
  (`YS-FR-03`): yasal değişiklikler, rakip uygulamaları, toplumsal beklentiler,
  taahhüt yerine getirme, risk/fırsat, DÖF, geri bildirim.
- 8.5: sürekli iyileştirme; başka kuruluşun kodu kullanılıyorsa sorunların o kuruluşa
  bildirilmesi.

## 5. 10002 ile bağlantı noktaları

| 10001 | 10002 karşılığı | Ortak doküman |
|---|---|---|
| 4 İlkeler | 4 İlkeler | `YS-MM-PL-01` |
| 5.1 Bağlam | 5.1 | `YS-LS-01` |
| 5.3 Entegrasyon | 6.3 KYS bağlantısı | El Kitabı |
| 6.4 Kodla ilgili şikâyet yolu | 7.1–7.9 | `YS-MM-PR-03`, `YS-MM-LS-01` |
| 8.2 Analiz | 8.2 | `YS-MM-LS-06` |
| 8.3 Memnuniyet | 8.3 | `YS-MM-LS-07` |
| 8.4 Gözden geçirme | 8.6 YGG | `YS-FR-03` |

## 6. Yazım hataları ve yasal sınırlar

| Hata | Doğrusu |
|---|---|
| "En hızlı hizmeti veririz" | Ölçülebilir: "Arıza bildirimine 24 saat içinde teknik ekip yönlendirilir (resmi tatiller hariç)." |
| Sınırlama yazılmamış | Her taahhüdün kapsamı ve istisnası açık (stok, bölge, mücbir sebep) |
| Telafi yazılmamış | "Taahhüt tutulmazsa ..." cümlesi zorunlu |
| Yasal hakkı "ayrıcalık" gibi sunmak | 6502'deki yasal haklar kod taahhüdü gibi pazarlanamaz; kod yasal hakların **üstünde** taahhüt verir — yanıltıcı ticari uygulama riski (`YS-MM-LS-04`) |
| Ölçülmeyen taahhüt | Her taahhüdün `YS-MM-LS-08`'de göstergesi ve sorumlusu var |
| Kod metni yalnız iç dokümanda | Müşteriye yayımlanır (web, mağaza, sözleşme eki) |
