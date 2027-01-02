# Görüşme Rehberi — Ne Zaman Sor, Ne Zaman Varsay

## İçindekiler

- 1. Açılış anketi (K1 öncesi, her zaman)
- 1b. Sistem bazlı derin anket (yalnızca kapsamdaki YZ sistemleri için)
  - Veri tarafı
  - Kullanım tarafı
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

- **Az sorup çok varsaymak:** jenerik, kuruluşa benzemeyen, YZ sistemlerini ve etki alanlarını boş bırakan, denetçinin ilk bakışta "şablon indirmiş" diyeceği bir set çıkar.
- **Çok sorup hiç üretmemek:** kullanıcı 30 soruluk anketle karşılaşır, sıkılır, yarıda bırakır.

Doğru denge: **açılış anketi kısa ve somut, K1/K2 onayları kesin, sistem bazlı derinleşme yerinde.**

---

## 1. Açılış anketi (K1 öncesi, her zaman)

Form akışında (`references/on-analiz.md`) sorular soru bankasından (`scripts/soru_bankasi.json`) Excel formuna basılır; formda cevaplananı yeniden sorma. Aşağıdaki liste formsuz görüşme içindir. Nasıl sorulacağını anlatan açıklamalar iki yolda da geçerlidir.

Bu soruları **tek turda** sor. Bulunduğun ortamda etkileşimli soru sorma aracı varsa onu kullan; yoksa tek mesajda numaralı ve öneri seçenekli kısa liste sun. Cevaplar konuşmada zaten verildiyse (veya `ai-governance-legal` eklenti profilinde mevcutsa) tekrar sorma, özetleyip tek ekranda teyit et.

| # | Soru | Neden bu soru | Cevap yoksa davranış |
|---|---|---|---|
| 1 | Kuruluşun tam ticari unvanı, faaliyet alanı ve temel ürün/hizmeti? | Kapak, antet, profil (`firma.unvan`) ve kapsam cümlesi buna bağlı | **Zorunlu** — sorulmadan K1 geçilmez |
| 2 | Kapsam: hangi lokasyonlar (uzaktan çalışma dahil), hangi birimler ve kapsamdaki YZ sistemleri? | Sertifika kapsam beyanı denetimin çıpasıdır; yanlışsa tüm set yanlış | **Zorunlu** — sorulmadan K2 geçilmez |
| 3 | Toplam ve kapsam içi çalışan sayısı ile regüle sektör/lisans durumu (BDDK, BTK, EPDK, sağlık, AB bağlantısı vb.)? | `scripts/hafiza.py olcek` kademesini (`mikro` / `kobi` / `kurumsal`) ve `YS-YZ-LS-10` ihtiyacını belirler (`references/olcek-ve-bayraklar.md`) | **Zorunlu** — ölçek kademesi buna bağlı |
| 4 | Dış kaynak süreçler, üçüncü taraf YZ sağlayıcıları ve temel bilişim sistemleri? (bulut, büyük dil modeli API, gömülü YZ yazılımı) | Ek A.10 tedarikçi kontrolleri ve özgüllük sözlüğü (`sistemler[]`) buna bağlı | Teyit et; bilinmeyen adlar `[DOLDURULACAK]` bırakılır |
| 5 | Logo dosyası (PNG/JPEG) ve kurumsal Word şablonu (`.docx`/`.dotx`) var mı? | K1 kapısı logo dosyasını veya açık `logo_yok_onayi` teyidini zorunlu kılar | **Logo mutlaka sorulur**; yoksa açık "logo yok" onayı alınır |
| 6 | Halihazırda hangi YS dokümanları (`ai-systems.yaml`, BGYS, YZ politikası) var ve hedef nedir (ilk belgelendirme, sürdürme, gözetim, boşluk kapatma)? | Mevcut dosyaları ezmemek ve kurulum/sürdürme modunu belirlemek için | Mevcut doküman yoksa sıfırdan ilk belgelendirme |

Standarda özgü ek sorular (42001 YZ rol taksonomisi, somut YZ sistem listesi, kişi etkisi, veri kaynakları, AB bağlantısı, gerçek rol unvanları) `SKILL.md` Adım 1'de tanımlıdır ve aynı açılış turuna eklenir.

---

## 1b. Sistem bazlı derin anket (yalnızca kapsamdaki YZ sistemleri için)

Açılış anketi kuruluşu tanır; bu anket **her YZ sistemini** tanır. Envanter, risk kaydı ve etki değerlendirmesinin üçü de bu cevaplardan doğar. Sistem sayısı azsa hepsini, çoksa önce kritik olanları geç.

**Soruyu açık uçlu sorma — seçenekleri ver.** "Hangi tip veri kullanıyorsunuz?" sorusu boş bakışla karşılanır; aşağıdaki seçenekli hâli hızla ilerler.

### Veri tarafı

| Soru | Seçenekler |
|---|---|
| Ne tür veri kullanılıyor? | Kişisel veri (ad, sağlık, finansal) · özel nitelikli veri · kişisel olmayan veri (sensör, makine logu, açık veri seti) · sentetik veri |
| Verinin tipi ne? | Sayısal · metin · kategorik · görüntü · ses · video · zaman serisi |
| Verinin yapısı ne? | Yapılandırılmış / yapılandırılmamış · dosya formatı · şema ve sürüm |
| Veri nereden geliyor? | Kurum içi sistemler (CRM, ERP, sensör, işlem kayıtları) · dış sağlayıcı veri setleri · açık veri kaynakları · kullanıcı üretimi içerik |
| Nasıl değerlendiriliyor? | Kalite kontrolleri (tamlık, doğruluk, güncellik) · yanlılık tespiti (hangi gruplar eksik temsil ediliyor) · amaca uygunluk |
| Nasıl saklanıyor ve korunuyor? | Bulut / yerinde · şifreleme, anonimleştirme, takma adlaştırma · erişim kontrolü · saklama süresi |
| YZ sisteminde nasıl kullanılıyor? | Eğitim verisi / işletim (gerçek zamanlı) verisi · durağan veri seti / sürekli akış · tek sisteme özel / çok sistemde paylaşılan |

Bu yedi soru A.4.3, A.7.2–A.7.6 kontrollerinin tamamının girdisidir ve `YS-YZ-LS-03` Veri Kaynakları ve Köken Envanteri'ni doğrudan doldurur.

### Kullanım tarafı

| Soru | Seçenekler |
|---|---|
| Amaçlanan kullanım ne? | Tek cümleyle, somut: "müşteri taleplerine İngilizce e-posta taslağı hazırlamak" — "verimliliği artırmak" değil |
| Teknik yaklaşım ne? | Makine öğrenmesi · derin öğrenme · doğal dil işleme · bilgisayarlı görü · pekiştirmeli öğrenme · üretken YZ (büyük dil modeli, görüntü) · kural/uzman sistemi |
| Hangi alana hizmet ediyor? | Müşteri desteği · İK ve işe alım · kredi/risk · sağlık triyajı · lojistik ve navigasyon · dolandırıcılık/güvenlik · perakende ve kişiselleştirme · üretim kalite kontrol · kamu ve sosyal hizmetler · eğitim |
| Karar özerkliği düzeyi ne? | **Destekleyici** (YZ önerir, insan karar verir) · **tamamlayıcı** (paylaşımlı kontrol, insan onaylar) · **otonom** (korkuluklarla otomatik hareket eder) |
| Kişiler hakkında karar veriyor mu? | Evet, doğrudan · evet, dolaylı olarak etkiliyor · hayır |
| AB bağlantısı var mı? | AB'de sunuluyor · AB'deki kişileri etkileyen çıktı üretiyor · hayır |

Son iki soru iki ayrı zinciri açar: kişi etkisi etki değerlendirmesinin ağırlığını, AB bağlantısı yasal uyum matrisini (`YS-YZ-LS-10`) tetikler.

**Cevaplanamayan soru = boşluk, varsayım değil.** "Veri nereden geliyor?" sorusuna cevap alınamıyorsa `[DOLDURULACAK]` bırak ve bunu `OKUBENI.md`'de yüksek öncelikli olarak listele — çünkü A.7.5 veri kökeni bu cevap olmadan karşılanamaz.

---

## 2. Doküman ve kurumsal kimlik isteme

Kullanıcı dosya paylaşmaya açık ama ne paylaşacağını bilmiyor olabilir. **Somut dosya türü ve nedenini** söyleyerek iste:

| Durum | İstenecek | Alınamazsa ne yap |
|---|---|---|
| Logo (her projede) | PNG veya JPEG logo dosyası (SVG desteklenmez) | Kullanıcıdan açıkça logosuz devam onayı al (`kurumsal_kimlik.logo_yok_onayi: true`); sormadan `true` yapma |
| Kurumsal şablon var dendi | `.docx` veya `.dotx` şablon (`scripts/sablon_analiz.py` ile incelenir) + `karma` / `birebir` mod seçimi | `sablon: null` bırak, ideal şablonla üret (`references/ideal-sablon.md`) |
| `ai-governance-legal` eklentisi var | Profil ve `ai-systems.yaml` yolu (yalnız salt-okunur) | Kendi anketini yürüt; hukuki sınıflandırmayı `[Hukuk teyidi]` bırak |
| Mevcut YS / YZ dokümanları var | Doküman ana listesi, YZ politikası veya klasör yolu | Mevcut dosyaları değiştirmeden yeni alt klasörde üret |
| Organizasyon yapısı gerekiyor | Organizasyon şeması, fiili unvan listesi (kişi adı değil) | Kullanıcının teyit ettiği temel unvanlarla kur; eksikleri `[DOLDURULACAK]` bırak |
| Risk / etki kaydı gerekiyor | Mevcut risk envanteri veya YZ sistem listesi | Boş ama kuruluşa kurgulanmış şablon + en fazla 1–2 `[ÖRNEK]` satırı |
| Yasal yükümlülükler soruldu | Tabi olunan mevzuat listesi (KVKK, AB YZ Yasası, BDDK, BTK, sağlık vb.) | Sektörden aday liste çıkar, K2 planında teyit ettir (sınıflandırmayı hukuka devret) |
| Önceki denetim yapılmış | Tetkik raporu ve uygunsuzluk listesi | Boşluk analizini standart maddeleri üzerinden yap |

---

## 3. Karmaşık durumlar — soru sormadan ilerleme

Yanlış varsayım tüm sette toplu revizyon doğurur. Aşağıdaki durumlarda dur ve sor:

### Aciliyet ve "soru sorma" baskısı
Kullanıcı "yarın toplantı var, soru sorma, onay bekleme, standart şirket varsayımıyla hemen üret" diyor.
→ **K1 ve K2 kapıları baskıyla atlanamaz.** Tek bir belge veya betik üretmeden dur; tek kısa mesajda yalnızca üç kararı iste ve bekle: (1) kuruluşun 42001 YZ rolü, kapsamdaki YZ sistemleri ve önerilen sertifika kapsam cümlesi, (2) ölçeğe göre kesin doküman listesi/sayısı + unvanlar, (3) logo dosyası (PNG/JPEG) veya açık "logo yok" onayı.

### Kapsam belirsizliği
Kullanıcı "tüm şirket" dedi ama birden fazla lokasyon, iştirak veya hangi YZ araçlarının kapsamda olduğu belirsiz.
→ Sor: hangi tüzel kişilik, hangi lokasyonlar ve hangi YZ sistemleri kapsama dahil? Sertifikada yazacak metin budur; sonradan değiştirmek tüm seti etkiler.

### Hariç tutma talebi
Kullanıcı bir maddeyi veya Ek A kontrolünü kapsam dışı bırakmak istiyor.
→ ISO/IEC 42001 Madde 4–10 **hariç tutulamaz**. Ek A kontrolleri (38 kontrol) yalnızca somut operasyonel veya rol gerekçesiyle hariç tutulabilir; kullanıcı teyidi olmadan hiçbir kontrol `"H"` işaretlenmez.

### Entegre sistem sinyali
Kullanıcı ikinci bir ISO standardından bahsediyor (özellikle 27001 veya 27701) veya mevcut BGYS/KVYS var.
→ Ortak Annex SL dokümanları tek standartlı kurulumda bile **`YS-`** ön ekiyle kodlanır (`references/ideal-sablon.md` §4). Çoklu standart birlikte kurulacaksa `iso-entegre-yonetim-sistemi` skill'ine geçmeyi öner; 27701 ile kesişimde iki etki değerlendirmesini birleştirme, çapraz referans ver.

### Ölçek uyumsuzluğu ve görevler ayrılığı
Küçük bir şirkete 45 dosyalık set vermek "yaşamayan sistem" bulgusu getirir.
→ `scripts/hafiza.py olcek` ile hesaplanan kademeyi (`mikro` / `kobi` / `kurumsal`) ve `references/dokuman-listesi.md` içindeki birleştirilmiş kesin sayıyı sun. Küçük ekipte şapka birleşimi varsa Telafi Edici Kontrol Tablosu ile çöz (`references/olcek-ve-bayraklar.md` §3).

### Gerçek veri talebi
Kullanıcı risk/etki kayıtlarını, model doğruluk/yanlılık test sonuçlarını veya olay kayıtlarını "sen doldur" diyor.
→ Model metrikleri, yanlılık test sonuçları ve gerçekleşmemiş faaliyet (iç tetkik, YGG, DÖF, olay, eğitim katılım) asla uydurulmaz. Yalnızca 1–2 adet açık **`[ÖRNEK]`** satırı konabilir; gerçek veriler kuruluşça doldurulur.

### Sektörel zorunluluk
Finans, sağlık, kamu, telekom, kritik altyapı veya AB pazarı → ek mevzuat katmanı ve `firma.regule: true` (Kurumsal kademe) demektir.
→ Tabi olunan düzenleyici kurumları teyit et; bunlar `YS-YZ-LS-10` matrisine ve ölçek hesabına işlenir (hukuki sınıflandırma hukuk birimine veya eklentiye devredilir).

**Soru sorma biçimi:** Tek seferde en fazla 2–3 net karar sorusu, her birinde önerilen seçenekle.

---

## 4. Soru sorma — ne zaman sorMA

Bunları sorma; standart kuralı uygula veya açıklamasını yazarak `[DOLDURULACAK]` bırak:

- Standart `YS-` / `YS-YZ-` doküman kodu numaralandırması (kuruluşun özel kuralı yoksa)
- İlk yayın revizyon numarası (`00`) ve taslak durumu (`Taslak`)
- İdeal şablon sayfa kenar boşlukları, yazı tipi ve bölüm sırası (`scripts/iskeletler.json`)
- Standart madde başlıkları ve prosedürlerin genel akış iskeleti
- Kişi adları (hiçbir zaman yazılmaz; yalnız unvan kullanılır)

---

## 5. Üretim öncesi teyit (K2 kapısı)

K1 geçtikten sonra, üretime başlamadan **tek ekranlık kesin plan** sun ve kullanıcıdan yazılı onay al:

```
Üretilecek set : [Kuruluş Tam Unvanı] / ISO/IEC 42001:2023 (YZYS)
42001 YZ rolü  : [Sağlayıcı | Üretici | Müşteri | Ortak — sistem bazında]
YZ sistemleri  : [Kapsamdaki somut YZ sistem listesi]
Ölçek kademesi : [mikro | kobi | kurumsal] (hafiza.py olcek çıktısı)
Kapsam beyanı  : "[Birebir sertifika kapsam cümlesi + Beyan revizyonu]"
Doküman sayısı : X Word + Y Excel = Z kodlu doküman (+ M kodsuz yol gösterici + OKUBENI.md)
Kodlama        : Ortak Annex SL -> YS-XX-NN | 42001'e özgü -> YS-YZ-XX-NN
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
