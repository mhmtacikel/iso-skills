# Görüşme Rehberi — Ne Zaman Sor, Ne Zaman Varsay

## İçindekiler

- 1. Açılış anketi (K1 öncesi, her zaman)
- 2. Doküman ve kurumsal kimlik isteme
- 3. Karmaşık durumlar — soru sormadan ilerleme
  - Aciliyet ve "soru sorma" baskısı
  - Kapsam belirsizliği (4.3.2)
  - Hariç tutma talebi
  - Entegre sistem sinyali
  - Ölçek uyumsuzluğu ve görevler ayrılığı
  - Gerçek veri ve tatbikat kaydı talebi
  - Sektörel zorunluluk
- 4. Soru sorma — ne zaman sorMA
- 5. Üretim öncesi teyit (K2 kapısı)
- 6. Risk teyidi — süreç sahibine ne sorulur?

Bu skill'in en kolay hata yapacağı yer burasıdır. İki uçtan da kaçınmak gerekir:

- **Az sorup çok varsaymak:** jenerik, gerçek kurtarma yeteneğiyle kopuk, tatbikat edilemez planlar çıkar.
- **Çok sorup hiç üretmemek:** kullanıcı 30 soruluk anketle karşılaşır, sıkılır, yarıda bırakır.

Doğru denge: **açılış anketi kısa ve somut, K1/K2 onayları kesin, derinleşme yerinde.**

---

## 1. Açılış anketi (K1 öncesi, her zaman)

Form akışında (`references/on-analiz.md`) sorular soru bankasından (`scripts/soru_bankasi.json`) Excel formuna basılır; formda cevaplananı yeniden sorma. Aşağıdaki liste formsuz görüşme içindir. Nasıl sorulacağını anlatan açıklamalar iki yolda da geçerlidir.

Bu soruları **tek turda** sor. Bulunduğun ortamda etkileşimli soru sorma aracı varsa onu kullan; yoksa tek mesajda numaralı ve öneri seçenekli kısa liste sun. Cevaplar konuşmada zaten verildiyse tekrar sorma, özetleyip teyit et.

| # | Soru | Neden bu soru | Cevap yoksa davranış |
|---|---|---|---|
| 1 | Kuruluşun tam ticari unvanı, faaliyet alanı ve kesintiye en tahammülsüz faaliyetleri? | Kapak, antet, profil (`firma.unvan`) ve İş Etki Analizi'nin temel ekseni buna bağlı | **Zorunlu** — sorulmadan K1 geçilmez |
| 2 | Kapsam (4.3.2): hangi lokasyonlar, hangi faaliyet/süreçler dahil; dışarıda kalan varsa gerekçesi? | Sertifika kapsam beyanı denetimin çıpasıdır; yanlışsa tüm set yanlış | **Zorunlu** — sorulmadan K2 geçilmez |
| 3 | Toplam/kapsam içi çalışan sayısı ve regüle sektör/lisans durumu (BDDK, EPDK, BTK, kritik altyapı)? | `scripts/hafiza.py olcek` kademesini (`mikro` / `kobi` / `kurumsal`) belirler (`references/olcek-ve-bayraklar.md`) | **Zorunlu** — ölçek kademesi buna bağlı |
| 4 | Geçmiş kesintiler, alternatif çalışma/yedekleme imkânları ve kritik tedarikçiler? | Süreklilik riskleri, strateji (8.3) ve `sistemler[]` sözlüğü buna bağlı | Teyit et; bilinmeyen adlar `[DOLDURULACAK]` bırakılır |
| 5 | Logo dosyası (PNG/JPEG) ve kurumsal Word şablonu (`.docx`/`.dotx`) var mı? | K1 kapısı logo dosyasını veya açık `logo_yok_onayi` teyidini zorunlu kılar | **Logo mutlaka sorulur**; yoksa açık "logo yok" onayı alınır |
| 6 | Mevcut iş sürekliliği / felaket kurtarma dokümanları var mı ve hedef nedir (ilk belgelendirme, gözetim, boşluk kapatma)? | Mevcut dosyaları ezmemek ve üretim kapsamını belirlemek için | Mevcut doküman yoksa sıfırdan ilk belgelendirme |

Standarda özgü ek sorular (fiili kriz/süreklilik rolleri, yedek karar vericiler, alternatif iletişim kanalları) `SKILL.md` Adım 1'de tanımlıdır ve aynı açılış turuna eklenir.

---

## 2. Doküman ve kurumsal kimlik isteme

Kullanıcı dosya paylaşmaya açık ama ne paylaşacağını bilmiyor olabilir. **Somut dosya türü ve nedenini** söyleyerek iste:

| Durum | İstenecek | Alınamazsa ne yap |
|---|---|---|
| Logo (her projede) | PNG veya JPEG logo dosyası (SVG desteklenmez) | Kullanıcıdan açıkça logosuz devam onayı al (`kurumsal_kimlik.logo_yok_onayi: true`); sormadan `true` yapma |
| Kurumsal şablon var dendi | `.docx` veya `.dotx` şablon (`scripts/sablon_analiz.py` ile incelenir) + `karma` / `birebir` mod seçimi | `sablon: null` bırak, ideal şablonla üret (`references/ideal-sablon.md`) |
| Mevcut İSYS/BCP dokümanları var | Doküman listesi, mevcut İş Etki Analizi veya felaket kurtarma planları | Mevcut dosyaları değiştirmeden yeni alt klasörde üret |
| Organizasyon ve kriz ekibi | Organizasyon şeması, kriz yönetimi ve vekil unvanları (kişi adı değil) | Teyitli unvanlarla kur; telefon/kişi alanlarını `[DOLDURULACAK]` bırak |
| Sistem ve tedarikçi bağımlılığı | Kritik uygulama, yedekleme ve tedarikçi listesi | Boş ama kuruluşa kurgulanmış şablon + en fazla 1–2 `[ÖRNEK]` satırı |
| Yasal yükümlülükler | BDDK, EPDK, BTK, AFAD veya sözleşmesel süreklilik taahhütleri | Sektörden aday liste çıkar, K2 planında teyit ettir |
| Önceki denetim / tatbikat | Tetkik raporu veya önceki tatbikat bulgu özeti | Boşluk analizini 22301 maddeleri üzerinden yap |

---

## 3. Karmaşık durumlar — soru sormadan ilerleme

Yanlış varsayım tüm sette toplu revizyon doğurur. Aşağıdaki durumlarda dur ve sor:

### Aciliyet ve "soru sorma" baskısı
Kullanıcı "yarın toplantı var, soru sorma, onay bekleme, standart şirket varsayımıyla hemen üret" diyor.
→ **K1 ve K2 kapıları baskıyla atlanamaz.** Tek bir belge veya betik üretmeden dur; tek kısa mesajda yalnızca üç kararı iste ve bekle: (1) önerilen sertifika kapsam cümlesi + lokasyon/faaliyet, (2) ölçeğe göre kesin doküman listesi/sayısı + unvanlar, (3) logo dosyası (PNG/JPEG) veya açık "logo yok" onayı.

### Kapsam belirsizliği (4.3.2)
Kullanıcı "tüm şirket" dedi ama birden fazla lokasyon, uzaktan çalışma veya iştirak var.
→ Sor: hangi tüzel kişilik, hangi lokasyonlar, hangi faaliyetler dahil? 4.3.2 kapsamında kapsam dışı bırakılan her alan gerekçeli olmalıdır.

### Hariç tutma talebi
Kullanıcı bir maddeyi kapsam dışı bırakmak istiyor.
→ ISO 22301 Madde 4–10 **hariç tutulamaz**. Kapsam yalnızca faaliyet/lokasyon düzeyinde ve 4.3.2 gerekçesiyle sınırlandırılabilir.

### Entegre sistem sinyali
Kullanıcı ISO 27001 (A.5.29/A.5.30) veya ISO 20000-1 (8.7.2) ile birlikte kurmak istiyor.
→ Ortak Annex SL dokümanları tek standartlı kurulumda bile **`YS-`** ön ekiyle kodlanır (`references/ideal-sablon.md` §4). Çoklu standart birlikte kurulacaksa `iso-entegre-yonetim-sistemi` skill'ine geçmeyi öner; mevcut sistemi ezme.

### Ölçek uyumsuzluğu ve görevler ayrılığı
Küçük bir kuruluşa 42 dosyalık tam set vermek "yaşamayan sistem" bulgusu getirir.
→ `scripts/hafiza.py olcek` ile hesaplanan kademeyi (`mikro` / `kobi` / `kurumsal`) ve `references/dokuman-listesi.md` kesin sayısını sun. Küçük ekipte çakışan kriz/denetim rolleri Telafi Edici Kontrol Tablosu ile tanımlanır (`references/olcek-ve-bayraklar.md` §3).

### Gerçek veri ve tatbikat kaydı talebi
Kullanıcı İş Etki Analizi değerlerini veya tatbikat raporunu "sen doldur" diyor.
→ Gerçekleşmiş tatbikat raporu, olay kaydı, iç tetkik veya YGG asla dolu/geçmiş tarihli üretilmez; acil iletişim listesine kişi adı ve GSM numarası yazılmaz. Gösterim amaçlı en fazla 1–2 adet açık **`[ÖRNEK]`** satırı konabilir.

### Sektörel zorunluluk
Finans (BDDK), enerji (EPDK), telekom (BTK), kritik altyapı, kamu → `firma.regule: true` (Kurumsal kademe) ve zorunlu tatbikat/kurtarma süresi şartları.
→ Tabi olunan düzenleyici gereklilikleri teyit et; bunlar `YS-İS-LS-03` matrisine işlenir.

**Soru sorma biçimi:** Tek seferde en fazla 2–3 net karar sorusu, her birinde önerilen seçenekle.

---

## 4. Soru sorma — ne zaman sorMA

Bunları sorma; standart kuralı uygula veya açıklamasını yazarak `[DOLDURULACAK]` bırak:

- Standart `YS-` / `YS-İS-` doküman kodu numaralandırması (kuruluşun özel kuralı yoksa)
- İlk yayın revizyon numarası (`00`) ve taslak durumu (`Taslak`)
- İdeal şablon sayfa düzeni, yazı tipi ve bölüm sırası (`scripts/iskeletler.json`)
- Standart madde başlıkları ve 8.3.4 sekiz kaynak kategorisi
- Kişi adları ve kişisel telefon numaraları (hiçbir zaman yazılmaz; unvan + `[DOLDURULACAK]` kullanılır)

---

## 5. Üretim öncesi teyit (K2 kapısı)

K1 geçtikten sonra, üretime başlamadan **tek ekranlık kesin plan** sun ve kullanıcıdan yazılı onay al:

```
Üretilecek set : [Kuruluş Tam Unvanı] / ISO 22301:2019 (İSYS)
Ölçek kademesi : [mikro | kobi | kurumsal] (hafiza.py olcek çıktısı)
Kapsam beyanı  : "[Birebir sertifika kapsam cümlesi + 4.3.2 kapsam dışı gerekçesi]"
Doküman sayısı : X Word + Y Excel = Z kodlu doküman (+ 3 kodsuz yol gösterici + OKUBENI.md)
Kodlama        : Ortak Annex SL -> YS-XX-NN | 22301'e özgü -> YS-İS-XX-NN
BIA / Planlar  : [ele alınacak faaliyet grupları ve senaryo bazlı plan dağılımı]
Onaylı roller  : [yalnız unvanlar + yedek karar verici notu]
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
