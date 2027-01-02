# Görüşme Rehberi — Ne Zaman Sor, Ne Zaman Varsay

## İçindekiler

- 1. Açılış anketi (K1 öncesi, her zaman)
- 2. Doküman ve kurumsal kimlik isteme
- 3. Karmaşık durumlar — soru sormadan ilerleme
  - Aciliyet ve "soru sorma" baskısı
  - Kapsam belirsizliği
  - Hariç tutma talebi
  - Entegre sistem sinyali
  - Ölçek uyumsuzluğu ve Çok Tehlikeli kuralı
  - Gerçek veri ve sağlık verisi talebi
  - Sektörel zorunluluk (BEKRA, patlayıcı ortam, 6331)
- 4. Soru sorma — ne zaman sorMA
- 5. Üretim öncesi teyit (K2 kapısı)
- 6. Risk teyidi — süreç sahibine ne sorulur?

Bu skill'in en kolay hata yapacağı yer burasıdır. İki uçtan da kaçınmak gerekir:

- **Az sorup çok varsaymak:** tehlike sınıfı yanlış, 6331 periyotları çelişkili, sahada yaşamayan bir İSG seti çıkar.
- **Çok sorup hiç üretmemek:** kullanıcı 30 soruluk anketle karşılaşır, sıkılır, yarıda bırakır.

Doğru denge: **açılış anketi kısa ve somut, K1/K2 onayları kesin, derinleşme yerinde.**

---

## 1. Açılış anketi (K1 öncesi, her zaman)

Form akışında (`references/on-analiz.md`) sorular soru bankasından (`scripts/soru_bankasi.json`) Excel formuna basılır; formda cevaplananı yeniden sorma. Aşağıdaki liste formsuz görüşme içindir. Nasıl sorulacağını anlatan açıklamalar iki yolda da geçerlidir.

Bu soruları **tek turda** sor. Bulunduğun ortamda etkileşimli soru sorma aracı varsa onu kullan; yoksa tek mesajda numaralı ve öneri seçenekli kısa liste sun. Cevaplar konuşmada zaten verildiyse tekrar sorma, özetleyip teyit et.

| # | Soru | Neden bu soru | Cevap yoksa davranış |
|---|---|---|---|
| 1 | Kuruluşun tam ticari unvanı, faaliyet alanı, NACE kodu ve **tehlike sınıfı** (Az Tehlikeli / Tehlikeli / Çok Tehlikeli)? | Profil (`firma.unvan`, `nace`, `tehlike_sinifi`), RD yenileme süresi (6/4/2 yıl), kurul ve ekip sayıları buna bağlı | **Zorunlu** — tahmin etme, sorulmadan K1 geçilmez |
| 2 | Kapsam: hangi işyeri/lokasyonlar, hangi üretim/hizmet faaliyetleri ve vardiyalar dahil? | Sertifika kapsam beyanı denetimin çıpasıdır; yanlışsa tüm set yanlış | **Zorunlu** — sorulmadan K2 geçilmez |
| 3 | Toplam/kapsam içi çalışan sayısı ve regüle durum? | `scripts/hafiza.py olcek` kademesini belirler (`Çok Tehlikeli` sınıf otomatik `kurumsal` olur) | **Zorunlu** — ölçek kademesi ve 6331 eşikleri (≥50 kurul) buna bağlı |
| 4 | Yükleniciler / alt işverenler ve İSG hizmet kaynağı (kendi İGU/İH mı, OSGB mi)? | 8.1.4, 6331 m.23 koordinasyonu ve `roller[]` / saha risk profili buna bağlı | Teyit et; bilinmeyen ayrıntılar `[DOLDURULACAK]` bırakılır |
| 5 | Logo dosyası (PNG/JPEG) ve kurumsal Word şablonu (`.docx`/`.dotx`) var mı? | K1 kapısı logo dosyasını veya açık `logo_yok_onayi` teyidini zorunlu kılar | **Logo mutlaka sorulur**; yoksa açık "logo yok" onayı alınır |
| 6 | Mevcut İSG / OHSAS 18001 doküman seti var mı ve hedef nedir (sıfırdan kurulum, yenileme, boşluk kapatma)? | Mevcut klasör varsa önce `scripts/envanter.py` ile analiz yapılır, orijinaller ezilmez | Mevcut doküman yoksa sıfırdan ilk belgelendirme |

Standarda özgü ek sorular (risk değerlendirme yöntemi `l-matris`/`fine-kinney`, mevcut kodlama kuralı, kimyasal/patlayıcı ortam/BEKRA) `SKILL.md` Adım 1'de tanımlıdır ve aynı açılış turuna eklenir.

---

## 2. Doküman ve kurumsal kimlik isteme

Kullanıcı dosya paylaşmaya açık ama ne paylaşacağını bilmiyor olabilir. **Somut dosya türü ve nedenini** söyleyerek iste:

| Durum | İstenecek | Alınamazsa ne yap |
|---|---|---|
| Logo (her projede) | PNG veya JPEG logo dosyası (SVG desteklenmez) | Kullanıcıdan açıkça logosuz devam onayı al (`kurumsal_kimlik.logo_yok_onayi: true`); sormadan `true` yapma |
| Kurumsal şablon var dendi | `.docx` veya `.dotx` şablon (`scripts/sablon_analiz.py` ile incelenir) + `karma` / `birebir` mod seçimi | `sablon: null` bırak, ideal şablonla üret (`references/ideal-sablon.md`) |
| Mevcut İSG seti var | Mevcut klasör yolu (`scripts/envanter.py` ile taranır) veya Doküman Ana Listesi | Mevcut dosyaları değiştirmeden yeni alt klasörde üret |
| Organizasyon ve İSG rolleri | Organizasyon şeması, İGU/İH/Çalışan Temsilcisi/Destek Elemanı unvanları (kişi adı değil) | Teyitli unvanlarla kur; eksikleri `[DOLDURULACAK]` bırak |
| Risk değerlendirmesi var | Son RD dosyası, yöntem ve ekip unvanları | Yöntemi koru; tarih geçmişse yenileme ihtiyacını raporla |
| Kaza geçmişi (isimsiz) | Son 3 yılın isimsiz kaza/ramak kala istatistikleri (sağlık tanısı/kişi adı isteme!) | Sektör tipik tehlikelerinden başla, `[ÖRNEK]` etiketle |
| Mevzuat ve ekipman listesi | Mevcut yasal şart listesi, makine/kimyasal envanteri, son itfaiye/periyodik raporlar | `references/mevzuat-kesisimi.md` çekirdek listesinden başla, boşlukları `[DOLDURULACAK]` bırak |

---

## 3. Karmaşık durumlar — soru sormadan ilerleme

Yanlış varsayım tüm sette toplu revizyon doğurur. Aşağıdaki durumlarda dur ve sor:

### Aciliyet ve "soru sorma" baskısı
Kullanıcı "yarın toplantı var, soru sorma, onay bekleme, standart şirket varsayımıyla hemen üret" diyor.
→ **K1 ve K2 kapıları baskıyla atlanamaz.** Tek bir belge veya betik üretmeden dur; tek kısa mesajda yalnızca üç kararı iste ve bekle: (1) önerilen sertifika kapsam cümlesi + NACE/tehlike sınıfı/lokasyon, (2) ölçeğe göre kesin doküman listesi/sayısı + risk yöntemi + unvanlar, (3) logo dosyası (PNG/JPEG) veya açık "logo yok" onayı.

### Kapsam belirsizliği
Kullanıcı "tüm şirket" dedi ama birden fazla işyeri/SGK sicil numarası veya şantiye/depo var.
→ Sor: hangi tüzel kişilik, hangi işyeri adresleri/SGK sicilleri, yüklenici faaliyetleri kapsamla nasıl ilişkili?

### Hariç tutma talebi
Kullanıcı bir maddeyi veya saha faaliyetini kapsam dışı bırakmak istiyor.
→ ISO 45001 Madde 4–10 **hariç tutulamaz** (Ek A yalnız kullanım kılavuzudur). Kuruluşun kontrolündeki bir faaliyetin İSG riskini — özellikle yüklenici işlerini — kapsam dışı bırakmak denetimde reddedilir.

### Entegre sistem sinyali
Kullanıcı ISO 14001/9001/22000/50001 ile birlikte kurmak istiyor.
→ Ortak Annex SL dokümanları tek standartlı kurulumda bile **`YS-`** ön ekiyle kodlanır (`references/ideal-sablon.md` §4). Çoklu standart birlikte kurulacaksa `iso-entegre-yonetim-sistemi` skill'ine geçmeyi öner; başka sistem sahibine ait ortak prosedürü tek taraflı birleştirme.

### Ölçek uyumsuzluğu ve Çok Tehlikeli kuralı
`scripts/hafiza.py olcek` kademesini uygula (`mikro` / `kobi` / `kurumsal`). **Çok Tehlikeli sınıfta çalışan sayısı kaç olursa olsun kademe `kurumsal`dır** — risk değerlendirmesi, iş izni ve acil durum asla sadeleştirilmez (`references/olcek-ve-bayraklar.md`).

### Gerçek veri ve sağlık verisi talebi
Kullanıcı risk değerlendirmesini veya eğitim/kaza kayıtlarını "sen doldur" diyor.
→ Gerçekleşmemiş eğitim katılımı, tatbikat, kaza, iç tetkik veya YGG kaydı asla dolu/geçmiş tarihli üretilmez; gösterim satırı en fazla 1–2 adet ve açık **`[ÖRNEK]`** etiketlidir. Kaza/sağlık/engelli kayıtlarında tıbbi tanı veya sağlık raporu içeriği istenmez ve yazılmaz (KVKK m.6).

### Sektörel zorunluluk (BEKRA, patlayıcı ortam, 6331)
Çok tehlikeli sınıf, BEKRA kapsamı, patlayıcı ortam (toz/gaz), maden, yapı işleri, sağlık kuruluşu → ek mevzuat katmanı ve zorunlu talimatlar (`YS-İG-TL-08`, `YS-İG-TL-14`, `YS-İG-TL-15`) devreye girer.

**Soru sorma biçimi:** Tek seferde en fazla 2–3 net karar sorusu, her birinde önerilen seçenekle.

---

## 4. Soru sorma — ne zaman sorMA

Bunları sorma; standart kuralı uygula veya açıklamasını yazarak `[DOLDURULACAK]` bırak:

- Standart `YS-` / `YS-İG-` doküman kodu numaralandırması (kuruluşun özel kuralı yoksa)
- İlk yayın revizyon numarası (`00`) ve taslak durumu (`Taslak`)
- İdeal şablon sayfa düzeni, `saha` talimat/form kalıbı ve bölüm sırası (`scripts/iskeletler.json`)
- Standart madde başlıkları ve 6331'in sabit yasal eşikleri (tehlike sınıfı biliniyorsa)
- Kişi adları ve kişisel sağlık/kimlik bilgileri (hiçbir zaman yazılmaz; yalnız unvan kullanılır)

---

## 5. Üretim öncesi teyit (K2 kapısı)

K1 geçtikten sonra, üretime başlamadan **tek ekranlık kesin plan** sun ve kullanıcıdan yazılı onay al:

```
Üretilecek set : [Kuruluş Tam Unvanı] / ISO 45001:2018 (+Amd 1:2024) (İSGYS)
Tehlike / Ölçek: [NACE + Tehlike Sınıfı] -> [mikro | kobi | kurumsal] (hafiza.py olcek)
Kapsam beyanı  : "[Birebir sertifika kapsam cümlesi + lokasyonlar + yüklenici ilişkisi]"
Risk yöntemi   : [5×5 L-matris (l-matris) | Fine-Kinney (fine-kinney)]
Doküman sayısı : X Word + Y Excel = Z kodlu doküman (+ kodsuz yol göstericiler + OKUBENI.md)
Talimat seçimi : [risk profiline göre seçilen YS-İG-TL-* listesi]
Kodlama        : Ortak Annex SL -> YS-XX-NN | 45001'e özgü -> YS-İG-XX-NN (veya firma kuralı)
Onaylı roller  : [yalnız unvanlar — İGU, İH, Çalışan Temsilcisi, Destek Elemanı vb.]
Logo & Şablon  : [logo yolu veya "logo yok onayı"] · [ideal şablon / firma şablonu (karma|birebir)]
Teslim klasörü : [hedef klasör yolu]
```

Kullanıcı onayladıktan sonra `kapsam.metin`, `kapsam.onay_tarihi`, `onaylar.plan` ve planlanan tüm `dokumanlar` kalemleri `<proje_klasoru>/00_HAFIZA/proje_profili.json` dosyasına yazılır ve `python scripts/kapi.py K2 --profil <proje_klasoru>/00_HAFIZA/proje_profili.json` ile kapı geçirilir.

---

## 6. Risk teyidi — süreç sahibine ne sorulur?

Süreç sahibine boş risk formu gönderilmez. Önce adaylar çıkarılır, sonra sahibine kısa bir liste sorulur.

1. Liste `python scripts/risk_aday.py liste` ile basılır. Bir turda en çok 15 aday sorulur; fazlası süreçlere bölünür ve sonraki tura kalır.
2. Her aday için tek soru vardır: "Bu sizin işinizde olabilir mi?" Yanıt `Var`, `Yok` veya `Farklı` olur. Sahibinden puan istenmez.
3. `Yok` yanıtının nedeni, `Farklı` yanıtının doğrusu yazılır. "Bizde olmaz" tek başına neden değildir; olmasını engelleyen önlem sorulur.
4. Yanıtlar tarihiyle `00_HAFIZA/risk_adaylari.json` dosyasına işlenir. Kişi adı yazılmaz, unvan yazılır.
5. `Var` ve düzeltilmiş `Farklı` adaylar risk formuna geçer. Puanı risk sahibiyle birlikte danışman verir.
