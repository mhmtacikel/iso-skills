# Görüşme Rehberi — Ne Zaman Sor, Ne Zaman Varsay (MMYS)

## İçindekiler

- 1. Açılış anketi (K1 öncesi, her zaman)
- 2. Doküman ve kurumsal kimlik isteme
- 3. Karmaşık durumlar — soru sormadan ilerleme
- 4. Soru sorma — ne zaman sorMA
- 5. Üretim öncesi teyit (K2 kapısı)
- 6. Risk teyidi — süreç sahibine ne sorulur?

İki uçtan da kaçın:

- **Az sorup çok varsaymak:** kanallar, sektör düzenleyicisi, yanıt süreleri ve tazmin
  yetkileri yanlış varsayılır; çağrı merkezinin gerçek akışıyla çelişen, yasal süreyi
  kaçıran bir set çıkar.
- **Çok sorup hiç üretmemek:** açılış anketi kısa ve somut, K1/K2 onayları kesin.

---

## 1. Açılış anketi (K1 öncesi, her zaman)

Form akışında (`references/on-analiz.md`) sorular soru bankasından (`scripts/soru_bankasi.json`) Excel formuna basılır; formda cevaplananı yeniden sorma. Aşağıdaki liste formsuz görüşme içindir. Nasıl sorulacağını anlatan açıklamalar iki yolda da geçerlidir.

Bu soruları **tek turda** sor (etkileşimli soru aracı varsa onunla, yoksa tek mesajda
numaralı ve öneri seçenekli kısa liste). Konuşmada verilen cevapları teyit et.

| # | Soru | Neden | Cevap yoksa |
|---|---|---|---|
| 1 | Tam ticari unvan, faaliyet alanı, NACE kodu? | `firma.unvan`, `firma.nace` | **Zorunlu** |
| 2 | Kapsam: hangi ürün/hizmetler, lokasyonlar/şubeler ve **şikâyetçi grupları** (tüketici, kurumsal müşteri, bayi, vatandaş)? Dış kaynaklı çağrı merkezi, servis ağı veya kargo var mı? | Kapsam beyanı (5.1); B2C ise tüketici katmanı | **Zorunlu** |
| 3 | Kapsam içi çalışan sayısı ve **düzenlenmiş sektör** mü (banka, ödeme/e-para, elektronik haberleşme, enerji, sigorta, sağlık, kamu)? Düzenleyici kurum? | `firma.calisan_sayisi`, `firma.regule` → ölçek; `YS-MM-EK-02` | **Zorunlu** |
| 4 | Şikâyet kanalları: mağaza, telefon/çağrı merkezi, e-posta, web formu, mobil uygulama, sosyal medya, şikâyet platformları, KEP, CİMER? Hangi yazılım/CRM? | `YS-MM-LS-02`, `YS-MM-TL-02/03` | Teyit et |
| 5 | Mevcut yanıt süresi hedefleri ve tazmin/iade yetkileri (kim, hangi tutara kadar)? | Öncelik Kuralları, `YS-MM-LS-03` | Önerilen varsayılan (`sikayet-sureci.md` §3) + `[DOLDURULACAK: tutar]` |
| 6 | **ISO 10001 davranış kodu modülü** isteniyor mu? Müşteriye yazılı hizmet taahhüdü veriliyor mu? | `standartlar` + `iso-10001`; `kayitlar_10002.py --kod-modulu` | Varsayılan: modül yok |
| 7 | Şikâyet yönetim temsilcisi olacak unvan, üst yönetim ve birim yöneticisi unvanları? | 5.4 roller | Unvanlar teyit edilir; kişi adı alınmaz |
| 8 | Memnuniyet ölçümü yapılıyor mu (anket, NPS, gizli müşteri)? | `YS-MM-PR-06`, `YS-MM-LS-07` | Kapanış sonrası örneklem anketi öner |
| 9 | ISO 9001 veya başka yönetim sistemi var mı? Belgelendirme kuruluşu ve hedef denetim tarihi? | Entegrasyon, `YS-` ortak dokümanlar | Tek başına kurulum |
| 10 | Logo (PNG/JPEG) ve kurumsal Word şablonu var mı? | K1 logo kuralı | **Logo mutlaka sorulur**; yoksa açık "logo yok" onayı |
| 11 | Mevcut şikâyet prosedürü / formu var mı? Hedef: sıfırdan, yenileme, boşluk kapatma? | Brownfield akışı | Sıfırdan kurulum |

Profil alanları:

```json
"firma": { "regule": true, "regule_aciklama": "Elektronik haberleşme — BTK" },
"standartlar": [
  { "kod": "iso-10002", "surum": "2018", "durum": "planlandi" },
  { "kod": "iso-10001", "surum": "2018", "durum": "planlandi" }
]
```

`iso-10001` satırı yalnız modül seçildiyse eklenir.

---

## 2. Doküman ve kurumsal kimlik isteme

| Durum | İstenecek | Alınamazsa |
|---|---|---|
| Logo (her projede) | PNG veya JPEG | Açık logosuz devam onayı (`logo_yok_onayi: true`) |
| Kurumsal şablon | `.docx` / `.dotx` (`scripts/sablon_analiz.py`) + `karma`/`birebir` | İdeal şablon |
| Mevcut şikâyet verisi | Son 12 ayın kategori bazında sayıları, ortalama yanıt süresi (kişisel veri olmadan) | Göstergeler boş; başlangıç değeri `[DOLDURULACAK]` |
| Web / sözleşme taahhütleri | Web sitesindeki hizmet taahhütleri, iade politikası, KVKK aydınlatma metni | Davranış kodu ve 7.1 bilgilendirmesi `[DOLDURULACAK]` |
| Sektör yazışmaları | Düzenleyiciden gelen şikâyet yazısı örneği (kişisel veri karartılmış) | `YS-MM-EK-02` genel şablonla, `[TEYİT]` |

Kullanıcı gerçek şikâyet kayıtlarını (isimli) paylaşırsa: içeriği yalnız kategori ve
süre analizi için kullan, kişisel veriyi hiçbir dokümana veya profile taşıma.

---

## 3. Karmaşık durumlar — soru sormadan ilerleme

### Aciliyet ve "soru sorma" baskısı
**K1 ve K2 atlanmaz.** Tek kısa mesajda yalnız üç kararı iste: (1) kapsam cümlesi +
şikâyetçi grupları + düzenlenmiş sektör durumu, (2) ölçeğe göre kesin doküman listesi
+ 10001 modülü + kanallar + unvanlar, (3) logo veya açık "logo yok" onayı.

### "Şikâyetimiz yok / çok az"
Ek I.3.3: az şikâyet çoğu zaman erişilemeyen süreçtir. Kanal ve bilgilendirme (7.1,
4.5) güçlendirilir; hedef "şikâyet sayısını azalt" olarak kurulmaz.

### Çalışan şikâyetleri, tedarikçi uyuşmazlıkları
10002 müşteri (dış) şikâyetleri içindir. Çalışan şikâyeti İK/etik hattı süreciyle,
tedarikçi uyuşmazlığı satın alma süreciyle yönetilir; kapsam dışı gerekçesi yazılır.
Etik/ihbar hattı isteniyorsa bu skill'in kapsamı dışında olduğunu söyle.

### Dış kaynaklı çağrı merkezi
Kapsam dışı bırakılmaz; sözleşmede kayıt, süre, kişisel veri, eğitim ve raporlama
şartları (`YS-MM-PR-03` dış kaynak bölümü) ve tetkik hakkı yazılır.

### Entegre sistem sinyali
9001 ile birlikte kuruluyorsa `iso-entegre-yonetim-sistemi` skill'ine geçmeyi öner;
Şikâyet akışı (kabul, kayıt, önceliklendirme, yanıt, kapanış) `YS-MM-` dokümanlarında
kalır. Memnuniyet ölçümü tek prosedürdür: `YS-MM-PR-06`, 9001'in `YS-KY-PR-11`'ine
birleştirilir; 9001 9.1.2 genel müşteri memnuniyeti ve 10002 8.3 şikâyetçi memnuniyeti
orada ayrı bölüm olur. Kayıtlar ayrı kalır (`YS-KY-LS-11` genel geri bildirim ve
memnuniyet, `YS-MM-LS-07` şikâyetçi memnuniyeti sonuçları).

### Gerçek veri talebi
"Anket sonuçlarını / göstergeleri sen doldur" → gerçekleşmemiş ölçüm, eğitim, iç
tetkik veya YGG kaydı dolu üretilmez; gösterim satırı en fazla 1–2 ve `[ÖRNEK]`.

**Soru sorma biçimi:** Tek seferde en fazla 2–3 net karar sorusu, her birinde önerilen seçenekle.

---

## 4. Soru sorma — ne zaman sorMA

- Standart `YS-` / `YS-MM-` numaralandırması (kuruluşun özel kuralı yoksa)
- İlk yayın revizyonu (`00`) ve `Taslak` durumu
- İdeal şablon düzeni ve bölüm sırası (`scripts/iskeletler.json`)
- Ek G yanıt türleri listesi, Ek I gösterge örnekleri
- Kişi adları (hiçbir zaman yazılmaz; yalnız unvan)

---

## 5. Üretim öncesi teyit (K2 kapısı)

K1 geçtikten sonra **tek ekranlık kesin plan** sun ve yazılı onay al:

```
Üretilecek set : [Kuruluş Tam Unvanı] / ISO 10002:2018 [+ ISO 10001:2018 modülü] (MMYS)
Profil         : [NACE] · [B2C | B2B | kamu] · Düzenlenmiş sektör: [Yok | sektör — kurum] -> [mikro | kobi | kurumsal]
Kapsam beyanı  : "[Birebir kapsam cümlesi + lokasyonlar + şikâyetçi grupları + dış kaynaklı süreçler]"
Kanallar       : [liste] -> koşullu talimatlar [YS-MM-TL-02 / YS-MM-TL-03]
Süre kuralları : Acil 0/1 · Yüksek 1/5 · Orta 1/10 · Düşük 2/15 iş günü (alındı / yanıt) [veya kuruluşun]
Doküman sayısı : X Word + Y Excel = Z kodlu doküman (+ kodsuz yol göstericiler + OKUBENI.md)
Kodlama        : Ortak -> YS-XX-NN | 10002/10001'e özgü -> YS-MM-XX-NN (veya firma kuralı)
Onaylı roller  : [yalnız unvanlar; şikâyet yönetim temsilcisi dahil]
Logo & Şablon  : [logo yolu veya "logo yok onayı"] · [ideal şablon / firma şablonu (karma|birebir)]
Teslim klasörü : [hedef klasör yolu]
```

Onaydan sonra `kapsam.metin`, `kapsam.onay_tarihi`, `onaylar.plan`, `dokumanlar`,
`roller` ve `sistemler` (CRM, çağrı merkezi yazılımı, web formu, sosyal medya izleme
aracı) alanları `<proje_klasoru>/00_HAFIZA/proje_profili.json` dosyasına yazılır ve
`python scripts/kapi.py K2 --profil <proje_klasoru>/00_HAFIZA/proje_profili.json`
ile kapı geçirilir.

---

## 6. Risk teyidi — süreç sahibine ne sorulur?

Süreç sahibine boş risk formu gönderilmez. Önce adaylar çıkarılır, sonra sahibine kısa bir liste sorulur.

1. Liste `python scripts/risk_aday.py liste` ile basılır. Bir turda en çok 15 aday sorulur; fazlası süreçlere bölünür ve sonraki tura kalır.
2. Her aday için tek soru vardır: "Bu sizin işinizde olabilir mi?" Yanıt `Var`, `Yok` veya `Farklı` olur. Sahibinden puan istenmez.
3. `Yok` yanıtının nedeni, `Farklı` yanıtının doğrusu yazılır. "Bizde olmaz" tek başına neden değildir; olmasını engelleyen önlem sorulur.
4. Yanıtlar tarihiyle `00_HAFIZA/risk_adaylari.json` dosyasına işlenir. Kişi adı yazılmaz, unvan yazılır.
5. `Var` ve düzeltilmiş `Farklı` adaylar risk formuna geçer. Puanı risk sahibiyle birlikte danışman verir.
