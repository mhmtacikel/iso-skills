# Görüşme Rehberi — Ne Zaman Sor, Ne Zaman Varsay

## İçindekiler

- 1. Açılış anketi (K1 öncesi, her zaman)
- 2. Doküman ve kurumsal kimlik isteme
- 3. Karmaşık durumlar — soru sormadan ilerleme
  - Aciliyet ve "soru sorma" baskısı
  - Kapsam ve yönetişim belirsizliği (8.2.3)
  - Hariç tutma talebi
  - Entegre sistem sinyali
  - Ölçek uyumsuzluğu ve görevler ayrılığı
  - Gerçek veri talebi
  - Sektörel zorunluluk
- 4. Soru sorma — ne zaman sorMA
- 5. Üretim öncesi teyit (K2 kapısı)
- 6. Risk teyidi — süreç sahibine ne sorulur?

Bu skill'in en kolay hata yapacağı yer burasıdır. İki uçtan da kaçınmak gerekir:

- **Az sorup çok varsaymak:** jenerik, kuruluşa benzemeyen, hizmet zinciri kopuk bir set çıkar.
- **Çok sorup hiç üretmemek:** kullanıcı 30 soruluk anketle karşılaşır, sıkılır, yarıda bırakır.

Doğru denge: **açılış anketi kısa ve somut, K1/K2 onayları kesin, derinleşme yerinde.**

---

## 1. Açılış anketi (K1 öncesi, her zaman)

Form akışında (`references/on-analiz.md`) sorular soru bankasından (`scripts/soru_bankasi.json`) Excel formuna basılır; formda cevaplananı yeniden sorma. Aşağıdaki liste formsuz görüşme içindir. Nasıl sorulacağını anlatan açıklamalar iki yolda da geçerlidir.

Bu soruları **tek turda** sor. Bulunduğun ortamda etkileşimli soru sorma aracı varsa onu kullan; yoksa tek mesajda numaralı ve öneri seçenekli kısa liste sun. Cevaplar konuşmada zaten verildiyse tekrar sorma, özetleyip teyit et.

| # | Soru | Neden bu soru | Cevap yoksa davranış |
|---|---|---|---|
| 1 | Kuruluşun tam ticari unvanı, sunulan BT hizmetleri ve müşteri grubu (iç/dış)? | Kapak, antet, profil (`firma.unvan`), kapsam ve `YS-HY-LS-01` Hizmet Kataloğu buna bağlı | **Zorunlu** — sorulmadan K1 geçilmez |
| 2 | Kapsam: hangi lokasyonlar, hangi hizmetler ve birimler dahil? | Sertifika kapsam beyanı denetimin çıpasıdır; yanlışsa tüm set yanlış | **Zorunlu** — sorulmadan K2 geçilmez |
| 3 | Toplam/kapsam içi çalışan sayısı ve regüle sektör/lisans durumu (BDDK, BTK, EPDK vb.)? | `scripts/hafiza.py olcek` kademesini (`mikro` / `kobi` / `kurumsal`) belirler (`references/olcek-ve-bayraklar.md`) | **Zorunlu** — ölçek kademesi buna bağlı |
| 4 | Hizmet masası aracı ve diğer taraflarca işletilen prosesler (8.2.3)? | Olay/talep akışı, `sistemler[]` sözlüğü ve yönetişim sınırı buna bağlı | Teyit et; bilinmeyen adlar `[DOLDURULACAK]` bırakılır |
| 5 | Logo dosyası (PNG/JPEG) ve kurumsal Word şablonu (`.docx`/`.dotx`) var mı? | K1 kapısı logo dosyasını veya açık `logo_yok_onayi` teyidini zorunlu kılar | **Logo mutlaka sorulur**; yoksa açık "logo yok" onayı alınır |
| 6 | Mevcut hizmet kataloğu, Hizmet Düzeyi Anlaşması (SLA) veya YS dokümanı var mı; hedef nedir? | Mevcut dosyaları ezmemek ve boşluk/sıfırdan kurulum ayrımı için | Mevcut doküman yoksa sıfırdan ilk belgelendirme |

Standarda özgü ek sorular (gerçek rol unvanları, iç/dış anlaşmalar) `SKILL.md` Adım 1'de tanımlıdır ve aynı açılış turuna eklenir.

---

## 2. Doküman ve kurumsal kimlik isteme

Kullanıcı dosya paylaşmaya açık ama ne paylaşacağını bilmiyor olabilir. **Somut dosya türü ve nedenini** söyleyerek iste:

| Durum | İstenecek | Alınamazsa ne yap |
|---|---|---|
| Logo (her projede) | PNG veya JPEG logo dosyası (SVG desteklenmez) | Kullanıcıdan açıkça logosuz devam onayı al (`kurumsal_kimlik.logo_yok_onayi: true`); sormadan `true` yapma |
| Kurumsal şablon var dendi | `.docx` veya `.dotx` şablon (`scripts/sablon_analiz.py` ile incelenir) + `karma` / `birebir` mod seçimi | `sablon: null` bırak, ideal şablonla üret (`references/ideal-sablon.md`) |
| Mevcut HYYS dokümanları var | Doküman ana listesi, mevcut hizmet kataloğu ve Hizmet Düzeyi Anlaşmaları | Mevcut dosyaları değiştirmeden yeni alt klasörde üret |
| Organizasyon yapısı gerekiyor | Organizasyon şeması, hizmet/süreç sahibi unvanları (kişi adı değil) | Teyitli temel unvanlarla kur; eksikleri `[DOLDURULACAK]` bırak |
| Hizmet masası / envanter | Mevcut kategori-öncelik tablosu, konfigürasyon öğesi listesi | Boş ama kuruluşa kurgulanmış şablon + en fazla 1–2 `[ÖRNEK]` satırı |
| Tedarikçi sözleşmeleri | Dayanak sözleşme süreleri ve dış proses sorumlulukları | Aday hizalama şablonu kur, süreleri `[DOLDURULACAK]` bırak |
| Önceki denetim yapılmış | Tetkik raporu ve uygunsuzluk listesi | Boşluk analizini 20000-1 maddeleri üzerinden yap |

---

## 3. Karmaşık durumlar — soru sormadan ilerleme

Yanlış varsayım tüm sette toplu revizyon doğurur. Aşağıdaki durumlarda dur ve sor:

### Aciliyet ve "soru sorma" baskısı
Kullanıcı "yarın toplantı var, soru sorma, onay bekleme, standart şirket varsayımıyla hemen üret" diyor.
→ **K1 ve K2 kapıları baskıyla atlanamaz.** Tek bir belge veya betik üretmeden dur; tek kısa mesajda yalnızca üç kararı iste ve bekle: (1) önerilen sertifika kapsam cümlesi + hizmetler, (2) ölçeğe göre kesin doküman listesi/sayısı + unvanlar, (3) logo dosyası (PNG/JPEG) veya açık "logo yok" onayı.

### Kapsam ve yönetişim belirsizliği (8.2.3)
Kullanıcı tamamen tedarikçinin işlettiği bir hizmeti kapsama almak istiyor veya iç/dış müşteri ayrımı net değil.
→ Kuruluş yönetişim gösteremediği hizmeti kapsama alamaz; diğer taraflarca işletilen proseslerde sorumluluk, performans izleme ve müdahale hakkını teyit et.

### Hariç tutma talebi
Kullanıcı bir maddeyi kapsam dışı bırakmak istiyor.
→ ISO/IEC 20000-1 Madde 4–10 **hariç tutulamaz**. Kapsam yalnızca sunulan hizmetler/lokasyonlar düzeyinde ve yönetişim sınırıyla tanımlanabilir.

### Entegre sistem sinyali
Kullanıcı ISO 27001 (8.7.3) veya ISO 22301 (8.7.2) ile birlikte kurmak istiyor.
→ Ortak Annex SL dokümanları tek standartlı kurulumda bile **`YS-`** ön ekiyle kodlanır (`references/ideal-sablon.md` §4). Çoklu standart birlikte kurulacaksa `iso-entegre-yonetim-sistemi` skill'ine geçmeyi öner; mevcut sistemi ezme.

### Ölçek uyumsuzluğu ve görevler ayrılığı
Küçük BT ekibine 52 dosyalık tam set vermek "yaşamayan sistem" bulgusu getirir.
→ `scripts/hafiza.py olcek` ile hesaplanan kademeyi (`mikro` / `kobi` / `kurumsal`) ve `references/dokuman-listesi.md` kesin sayısını sun. Olay ve Problem yönetimi hiçbir kademede birleştirilmez; çakışan roller Telafi Edici Kontrol Tablosu ile çözülür (`references/olcek-ve-bayraklar.md` §3).

### Gerçek veri talebi
Kullanıcı hizmet raporu, ölçülmüş erişilebilirlik oranı veya olay kayıtlarını "sen doldur" diyor.
→ Gerçekleşmemiş faaliyet (olay/problem kaydı, hizmet raporu, DÖF, iç tetkik, YGG) asla dolu veya geçmiş tarihli üretilmez. Yalnız en fazla 1–2 adet açık **`[ÖRNEK]`** satırı konabilir.

### Sektörel zorunluluk
BDDK, BTK, EPDK lisanslı veya kritik altyapı kurumları → `firma.regule: true` (Kurumsal kademe) ve ek BT düzenleme şartları (ör. BİG Rehberi).
→ Tabi olunan düzenleyici gereklilikleri teyit et.

**Soru sorma biçimi:** Tek seferde en fazla 2–3 net karar sorusu, her birinde önerilen seçenekle.

---

## 4. Soru sorma — ne zaman sorMA

Bunları sorma; standart kuralı uygula veya açıklamasını yazarak `[DOLDURULACAK]` bırak:

- Standart `YS-` / `YS-HY-` doküman kodu numaralandırması (kuruluşun özel kuralı yoksa)
- İlk yayın revizyon numarası (`00`) ve taslak durumu (`Taslak`)
- İdeal şablon sayfa düzeni, yazı tipi ve bölüm sırası (`scripts/iskeletler.json`)
- Standart madde başlıkları ve süreçlerin genel akış iskeleti
- Kişi adları (hiçbir zaman yazılmaz; yalnız unvan kullanılır)

---

## 5. Üretim öncesi teyit (K2 kapısı)

K1 geçtikten sonra, üretime başlamadan **tek ekranlık kesin plan** sun ve kullanıcıdan yazılı onay al:

```
Üretilecek set : [Kuruluş Tam Unvanı] / ISO/IEC 20000-1:2018 (HYYS)
Ölçek kademesi : [mikro | kobi | kurumsal] (hafiza.py olcek çıktısı)
Kapsam beyanı  : "[Birebir sertifika kapsam cümlesi — hizmetler ve müşteri grubu]"
Doküman sayısı : X Word + Y Excel = Z kodlu doküman (+ 4 kodsuz yol gösterici + OKUBENI.md)
Kodlama        : Ortak Annex SL -> YS-XX-NN | 20000-1'e özgü -> YS-HY-XX-NN
Onaylı roller  : [yalnız unvanlar; varsa görevler ayrılığı telafi notu]
Dış prosesler  : [8.2.3 kapsamındaki diğer taraflar ve yönetişim özeti]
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
