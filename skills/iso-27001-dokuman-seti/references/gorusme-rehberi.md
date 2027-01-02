# Görüşme Rehberi — Ne Zaman Sor, Ne Zaman Varsay

## İçindekiler

- 1. Açılış anketi (K1 öncesi, her zaman)
- 2. Doküman ve kurumsal kimlik isteme
- 3. Karmaşık durumlar — soru sormadan ilerleme
  - Aciliyet ve "soru sorma" baskısı
  - Kapsam belirsizliği
  - Hariç tutma talebi
  - Entegre sistem sinyali
  - Ölçek uyumsuzluğu ve görevler ayrılığı
  - Gerçek veri talebi
  - Sektörel zorunluluk
- 4. Soru sorma — ne zaman sorMA
- 5. Üretim öncesi teyit (K2 kapısı)
- 6. Risk teyidi — süreç sahibine ne sorulur?

Bu skill'in en kolay hata yapacağı yer burasıdır. İki uçtan da kaçınmak gerekir:

- **Az sorup çok varsaymak:** jenerik, kuruluşa benzemeyen, denetçinin ilk bakışta "şablon indirmiş" diyeceği bir set çıkar.
- **Çok sorup hiç üretmemek:** kullanıcı 30 soruluk anketle karşılaşır, sıkılır, yarıda bırakır.

Doğru denge: **açılış anketi kısa ve somut, K1/K2 onayları kesin, derinleşme yerinde.**

---

## 1. Açılış anketi (K1 öncesi, her zaman)

Form akışında (`references/on-analiz.md`) sorular soru bankasından (`scripts/soru_bankasi.json`) Excel formuna basılır; formda cevaplananı yeniden sorma. Aşağıdaki liste formsuz görüşme içindir. Nasıl sorulacağını anlatan açıklamalar iki yolda da geçerlidir.

Bu soruları **tek turda** sor. Bulunduğun ortamda etkileşimli soru sorma aracı varsa onu kullan; yoksa tek mesajda numaralı ve öneri seçenekli kısa liste sun. Cevaplar konuşmada zaten verildiyse tekrar sorma, özetleyip teyit et.

| # | Soru | Neden bu soru | Cevap yoksa davranış |
|---|---|---|---|
| 1 | Kuruluşun tam ticari unvanı, faaliyet alanı ve temel ürün/hizmeti? | Kapak, antet, profil (`firma.unvan`) ve kapsam cümlesi buna bağlı | **Zorunlu** — sorulmadan K1 geçilmez |
| 2 | Kapsam: hangi lokasyonlar (uzaktan çalışma dahil), hangi birimler/süreçler? | Sertifika kapsam beyanı denetimin çıpasıdır; yanlışsa tüm set yanlış | **Zorunlu** — sorulmadan K2 geçilmez |
| 3 | Toplam ve kapsam içi çalışan sayısı ile regüle sektör/lisans durumu (BDDK, BTK, EPDK vb.)? | `scripts/hafiza.py olcek` kademesini (`mikro` / `kobi` / `kurumsal`) belirler (`references/olcek-ve-bayraklar.md`) | **Zorunlu** — ölçek kademesi buna bağlı |
| 4 | Dış kaynak süreçler ve temel bilişim sistemleri? (bulut sağlayıcı, e-posta, kod deposu, dış yazılım geliştirme) | Arayüzler (4.3 c), tedarikçi kontrolleri ve özgüllük sözlüğü (`sistemler[]`) buna bağlı | Teyit et; bilinmeyen adlar `[DOLDURULACAK]` bırakılır |
| 5 | Logo dosyası (PNG/JPEG) ve kurumsal Word şablonu (`.docx`/`.dotx`) var mı? | K1 kapısı logo dosyasını veya açık `logo_yok_onayi` teyidini zorunlu kılar | **Logo mutlaka sorulur**; yoksa açık "logo yok" onayı alınır |
| 6 | Halihazırda hangi YS dokümanları var ve hedef nedir (ilk belgelendirme, gözetim, boşluk kapatma)? | Mevcut dosyaları ezmemek ve üretim kapsamını belirlemek için | Mevcut doküman yoksa sıfırdan ilk belgelendirme |

Standarda özgü ek sorular (bilgi varlıklarının ağırlığı, yazılım geliştirme / veri merkezi yapısı, gerçek rol unvanları) `SKILL.md` Adım 1'de tanımlıdır ve aynı açılış turuna eklenir.

---

## 2. Doküman ve kurumsal kimlik isteme

Kullanıcı dosya paylaşmaya açık ama ne paylaşacağını bilmiyor olabilir. **Somut dosya türü ve nedenini** söyleyerek iste:

| Durum | İstenecek | Alınamazsa ne yap |
|---|---|---|
| Logo (her projede) | PNG veya JPEG logo dosyası (SVG desteklenmez) | Kullanıcıdan açıkça logosuz devam onayı al (`kurumsal_kimlik.logo_yok_onayi: true`); sormadan `true` yapma |
| Kurumsal şablon var dendi | `.docx` veya `.dotx` şablon (`scripts/sablon_analiz.py` ile incelenir) + `karma` / `birebir` mod seçimi | `sablon: null` bırak, ideal şablonla üret (`references/ideal-sablon.md`) |
| Mevcut YS dokümanları var | Doküman ana listesi (Excel) veya klasör yolu | Mevcut dosyaları değiştirmeden sıfırdan yeni alt klasörde üret |
| Organizasyon yapısı gerekiyor | Organizasyon şeması, fiili unvan listesi (kişi adı değil) | Kullanıcının teyit ettiği temel unvanlarla kur; eksikleri `[DOLDURULACAK]` bırak |
| Risk / varlık envanteri gerekiyor | Mevcut risk envanteri, varlık veya uygulama listesi | Boş ama kuruluşa kurgulanmış şablon + en fazla 1–2 `[ÖRNEK]` satırı |
| Yasal yükümlülükler soruldu | Tabi olunan mevzuat listesi (KVKK, 5651, 7545, BDDK, BTK, EPDK vb.) | Sektörden aday liste çıkar, K2 planında teyit ettir |
| Önceki denetim yapılmış | Tetkik raporu ve uygunsuzluk listesi | Boşluk analizini standart maddeleri üzerinden yap |

---

## 3. Karmaşık durumlar — soru sormadan ilerleme

Yanlış varsayım tüm sette toplu revizyon doğurur. Aşağıdaki durumlarda dur ve sor:

### Aciliyet ve "soru sorma" baskısı
Kullanıcı "yarın toplantı var, soru sorma, onay bekleme, standart şirket varsayımıyla hemen üret" diyor.
→ **K1 ve K2 kapıları baskıyla atlanamaz.** Tek bir belge veya betik üretmeden dur; tek kısa mesajda yalnızca üç kararı iste ve bekle: (1) önerilen sertifika kapsam cümlesi + lokasyon/faaliyet, (2) ölçeğe göre kesin doküman listesi/sayısı + unvanlar, (3) logo dosyası (PNG/JPEG) veya açık "logo yok" onayı.

### Kapsam belirsizliği
Kullanıcı "tüm şirket" dedi ama birden fazla lokasyon, uzaktan çalışma veya iştirak var.
→ Sor: hangi tüzel kişilik, hangi lokasyonlar, iştirakler dahil mi? Sertifikada yazacak metin budur; sonradan değiştirmek tüm seti etkiler.

### Hariç tutma talebi
Kullanıcı bir maddeyi veya Ek A kontrolünü kapsam dışı bırakmak istiyor.
→ ISO/IEC 27001 Madde 4–10 **hariç tutulamaz**. Ek A kontrolleri yalnızca somut operasyonel gerekçe ve telafi kontrolüyle hariç tutulabilir; kullanıcı teyidi olmadan hiçbir kontrol `"H"` işaretlenmez.

### Entegre sistem sinyali
Kullanıcı ikinci bir ISO standardından bahsediyor veya mevcut ISO 9001/22301/20000-1/42001 sistemi var.
→ Ortak Annex SL dokümanları tek standartlı kurulumda bile **`YS-`** ön ekiyle kodlanır (`references/ideal-sablon.md` §4). Çoklu standart birlikte kurulacaksa `iso-entegre-yonetim-sistemi` skill'ine geçmeyi öner; mevcut sistemi ezme.

### Ölçek uyumsuzluğu ve görevler ayrılığı
18 kişilik bir şirkete 55 dosyalık set vermek "yaşamayan sistem" bulgusu getirir.
→ `scripts/hafiza.py olcek` ile hesaplanan kademeyi (`mikro` / `kobi` / `kurumsal`) ve `references/dokuman-listesi.md` içindeki birleştirilmiş kesin sayıyı sun. Küçük ekipte aynı kişi birden fazla rol üstleniyorsa hayali kurul uydurma; Telafi Edici Kontrol Tablosu ile çöz (`references/olcek-ve-bayraklar.md` §3).

### Gerçek veri talebi
Kullanıcı risk envanterini, varlık listesini veya kayıtları "sen doldur" diyor.
→ Gerçekleşmemiş faaliyet (DÖF, iç tetkik, YGG, olay, eğitim katılım) asla dolu veya geçmiş tarihli üretilmez. Envanter ve formlara yalnızca 1–2 adet açık **`[ÖRNEK]`** satırı konabilir; gerçek veriler kuruluşça doldurulur.

### Sektörel zorunluluk
Finans, sağlık, kamu, telekom, enerji, kritik altyapı → ek mevzuat katmanı ve `firma.regule: true` (Kurumsal kademe) demektir.
→ Tabi olunan düzenleyici kurumları teyit et; bunlar `YS-BG-LS-03` yasal yükümlülük matrisine ve ölçek hesabına işlenir.

**Soru sorma biçimi:** Tek seferde en fazla 2–3 net karar sorusu, her birinde önerilen seçenekle.

---

## 4. Soru sorma — ne zaman sorMA

Bunları sorma; standart kuralı uygula veya açıklamasını yazarak `[DOLDURULACAK]` bırak:

- Standart `YS-` / `YS-BG-` doküman kodu numaralandırması (kuruluşun özel kuralı yoksa)
- İlk yayın revizyon numarası (`00`) ve taslak durumu (`Taslak`)
- İdeal şablon sayfa kenar boşlukları, yazı tipi ve bölüm sırası (`scripts/iskeletler.json`)
- Standart madde başlıkları ve prosedürlerin genel akış iskeleti
- Kişi adları (hiçbir zaman yazılmaz; yalnız unvan kullanılır)

---

## 5. Üretim öncesi teyit (K2 kapısı)

K1 geçtikten sonra, üretime başlamadan **tek ekranlık kesin plan** sun ve kullanıcıdan yazılı onay al:

```
Üretilecek set : [Kuruluş Tam Unvanı] / ISO/IEC 27001:2022 (BGYS)
Ölçek kademesi : [mikro | kobi | kurumsal] (hafiza.py olcek çıktısı)
Kapsam beyanı  : "[Birebir sertifika kapsam cümlesi + Beyan revizyonu]"
Doküman sayısı : X Word + Y Excel = Z kodlu doküman (+ 3 kodsuz yol gösterici + OKUBENI.md)
Kodlama        : Ortak Annex SL -> YS-XX-NN | 27001'e özgü -> YS-BG-XX-NN
Onaylı roller  : [yalnız unvanlar; varsa görevler ayrılığı telafi notu]
Hariç tutmalar : [yok / onay bekleyen Ek A kodları ve gerekçeleri]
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
