# Görüşme Rehberi — Ne Zaman Sor, Ne Zaman Varsay (ÇYS)

## İçindekiler

- 1. Açılış anketi (K1 öncesi, her zaman)
- 2. Doküman ve kurumsal kimlik isteme
- 3. Karmaşık durumlar — soru sormadan ilerleme
- 4. Soru sorma — ne zaman sorMA
- 5. Üretim öncesi teyit (K2 kapısı)
- 6. Risk teyidi — süreç sahibine ne sorulur?

İki uçtan da kaçın:

- **Az sorup çok varsaymak:** çevre izni sınıfı, atık türleri, arıtma/emisyon varlığı
  yanlış varsayılır; sahada yaşamayan, mevzuatla çelişen bir ÇYS çıkar.
- **Çok sorup hiç üretmemek:** 30 soruluk anket. Açılış anketi kısa ve somut, K1/K2
  onayları kesin, derinleşme yerinde.

---

## 1. Açılış anketi (K1 öncesi, her zaman)

Form akışında (`references/on-analiz.md`) sorular soru bankasından (`scripts/soru_bankasi.json`) Excel formuna basılır; formda cevaplananı yeniden sorma. Aşağıdaki liste formsuz görüşme içindir. Nasıl sorulacağını anlatan açıklamalar iki yolda da geçerlidir.

Bu soruları **tek turda** sor (etkileşimli soru aracı varsa onunla, yoksa tek mesajda
numaralı ve öneri seçenekli kısa liste). Cevaplar konuşmada zaten verildiyse
tekrar sorma, teyit et.

| # | Soru | Neden | Cevap yoksa |
|---|---|---|---|
| 1 | Tam ticari unvan, faaliyet alanı ve NACE kodu? | `firma.unvan`, `firma.nace`; sektör tipik boyutları | **Zorunlu** |
| 2 | Kapsam: hangi tesis/lokasyonlar, hangi faaliyet, ürün ve hizmetler? Kapsam içinde taşerona verilmiş proses (arıtma işletmesi, yemekhane, bakım) var mı? | Sertifika kapsam beyanı; 4.3 ve 8.1 dış kaynak | **Zorunlu** — sorulmadan K2 geçilmez |
| 3 | Kapsam içi çalışan sayısı, vardiya ve regüle durum? | `scripts/hafiza.py olcek` | **Zorunlu** |
| 4 | **Çevre izni durumu:** Çevre İzin ve Lisans Yönetmeliği'ne göre Ek-1 mi, Ek-2 mi, kapsam dışı mı? Geçici faaliyet belgesi / çevre izni konuları? **ÇED kararı** var mı? Atık işleme lisansı var mı? | `firma.cevre_izin_sinifi`, `firma.ced_karari`, `firma.atik_isleme_lisansi` → ölçek alt sınırı; YS-ÇY-LS-05 | **Zorunlu** — tahmin etme |
| 5 | Çevre profili: baca/yakma tesisi, proses atıksuyu/arıtma, tehlikeli atık, kimyasal depolama, soğutucu gazlı ekipman, piyasaya ambalajlı ürün, AB'ye ihracat (SKDM ürünleri)? | Koşullu talimat/prosedür/envanter seçimi (`dokuman-listesi.md`) | Teyit et; bilinmeyenler `[DOLDURULACAK]` |
| 6 | Hedef sürüm: ilk belgelendirme mi, 2015 sertifikası var mı, belgelendirme kuruluşu ve denetim tarihi? | `standartlar[].surum` (`references/gecis-2026.md` §1) | Varsayılan `2015` + 2026'ya hazır yapı; planda açıkça yaz |
| 7 | Önemlilik yöntemi: mevcut yöntem var mı? Yoksa `puanlama` (Şiddet × Olasılık × Kapsam) mı `filtre` (beş soru) mu? | `kayitlar_14001.py --yontem`; `YS-ÇY-PR-03` | Mevcut yöntem korunur; yoksa `puanlama` öner |
| 8 | Çevre rolleri: çevre görevlisi / çevre yönetim birimi / çevre danışmanlık firması? ÇYS'den sorumlu unvan? | `roller[]`, 5.3 | Unvanlar teyit edilir; kişi adı alınmaz |
| 9 | Logo (PNG/JPEG) ve kurumsal Word şablonu var mı? | K1 logo kuralı | **Logo mutlaka sorulur**; yoksa açık "logo yok" onayı |
| 10 | Mevcut ÇYS seti var mı? Hedef: sıfırdan kurulum, yenileme, 2026 geçişi, boşluk kapatma? | Brownfield akışı | Yoksa sıfırdan ilk belgelendirme |

Profil alanları (ölçek hesabına girer):

```json
"firma": {
  "cevre_izin_sinifi": "Ek-2",
  "ced_karari": "ÇED Gerekli Değildir",
  "atik_isleme_lisansi": false
}
```

Geçerli değerler: `cevre_izin_sinifi` → `"Ek-1"`, `"Ek-2"`, `"Yok"` veya `""`;
`ced_karari` → `"ÇED Olumlu"`, `"ÇED Gerekli Değildir"`, `"Yok"` veya `""`.

---

## 2. Doküman ve kurumsal kimlik isteme

| Durum | İstenecek | Alınamazsa |
|---|---|---|
| Logo (her projede) | PNG veya JPEG logo | Açık logosuz devam onayı (`logo_yok_onayi: true`); sormadan `true` yapma |
| Kurumsal şablon var | `.docx` / `.dotx` (`scripts/sablon_analiz.py`) + `karma`/`birebir` | İdeal şablon |
| Çevre izni / ÇED | İzin belgesi ve ÇED kararının konu ve geçerlilik bilgisi (belge numarası dahil) | `YS-ÇY-LS-05` satırları `[DOLDURULACAK]` |
| Atık verisi | Son yıl atık beyanı özeti (atık kodları ve miktarlar), lisanslı firma listesi | Sektör tipik atıklarıyla başla, `[ÖRNEK]` etiketle |
| Ölçüm raporları | Son emisyon, atıksu, gürültü ölçüm raporlarının parametre ve sınır değerleri | `YS-ÇY-PN-03` satırları `[TEYİT: izin şartı]` |
| Tüketim verisi | Son 12 ay elektrik, doğal gaz, su faturası toplamları | `YS-ÇY-LS-07` boş kalır; gerçek veri uydurulmaz |
| Mevcut boyut tablosu | Mevcut tablo, yöntem ve eşik | Yöntemi koru; eşik farkını raporla |

---

## 3. Karmaşık durumlar — soru sormadan ilerleme

### Aciliyet ve "soru sorma" baskısı
"Yarın denetim var, soru sorma, hemen üret" → **K1 ve K2 atlanmaz.** Tek kısa mesajda
yalnız üç kararı iste: (1) sertifika kapsam cümlesi + çevre izni sınıfı + ÇED durumu,
(2) ölçeğe göre kesin doküman listesi + önemlilik yöntemi + hedef sürüm + unvanlar,
(3) logo veya açık "logo yok" onayı.

### Kapsam daraltma talebi
"Atık sahasını / arıtmayı / depoyu kapsam dışı bırakalım" → Ek A.4.3: kapsam, önemli
çevre boyutu olan faaliyet veya tesisi dışlamak ya da uygunluk yükümlülüğünden kaçmak
için kullanılamaz. Bu talebi reddet ve gerekçesini yaz; ayrı tüzel kişi veya ayrı
adres gerçekten kuruluşun kontrolü dışındaysa gerekçeli dışlama kapsam dokümanına girer.

### "Ofis şirketiyiz, önemli boyut yok"
Boyut tablosunu yine kur (elektrik, kâğıt, e-atık, araç filosu, veri merkezi/bulut
enerjisi, iş seyahati). Sonuç "önemli yok" ise bu sonuç **yöntemle** üretilir, peşinen
yazılmaz.

### Entegre sistem sinyali
9001/45001 birlikte kurulacaksa `iso-entegre-yonetim-sistemi` skill'ine geçmeyi öner;
ortak dokümanlar zaten `YS-` kodludur. 45001 ile ortak acil durum planı ve kimyasal
envanteri için tek doküman + standart özel ek tercih edilir.

### Ölçek uyumsuzluğu
`hafiza.py olcek` Ek-1/ÇED Olumlu/atık lisansında `kurumsal`, Ek-2/ÇED Gerekli
Değildir'de en az `kobi` döner. Danışman `olcek` alanıyla geçersiz kılarsa gerekçesini
planda yaz.

### Gerçek veri talebi
"Atık miktarlarını / ölçüm sonuçlarını sen doldur" → Gerçekleşmemiş ölçüm, tatbikat,
eğitim, iç tetkik veya YGG kaydı dolu/geçmiş tarihli üretilmez; gösterim satırı en
fazla 1–2 ve `[ÖRNEK]` etiketli. Tüketim ve atık verisi kullanıcı dosyasından gelir.

**Soru sorma biçimi:** Tek seferde en fazla 2–3 net karar sorusu, her birinde önerilen seçenekle.

---

## 4. Soru sorma — ne zaman sorMA

- Standart `YS-` / `YS-ÇY-` numaralandırması (kuruluşun özel kuralı yoksa)
- İlk yayın revizyonu (`00`) ve `Taslak` durumu
- İdeal şablon düzeni ve bölüm sırası (`scripts/iskeletler.json`)
- Standart madde başlıkları ve TS terminolojisi
- Kişi adları (hiçbir zaman yazılmaz; yalnız unvan)

---

## 5. Üretim öncesi teyit (K2 kapısı)

K1 geçtikten sonra **tek ekranlık kesin plan** sun ve yazılı onay al:

```
Üretilecek set : [Kuruluş Tam Unvanı] / ISO 14001 [2015 + Amd 1:2024 | 2026] (ÇYS)
Çevre profili  : [NACE] · Çevre izni [Ek-1 | Ek-2 | Yok] · ÇED [karar] -> [mikro | kobi | kurumsal]
Kapsam beyanı  : "[Birebir sertifika kapsam cümlesi + tesis adresleri + dış kaynaklı prosesler]"
Önemlilik      : [puanlama (eşik 24) | filtre (5 soru)]
Doküman sayısı : X Word + Y Excel = Z kodlu doküman (+ kodsuz yol göstericiler + OKUBENI.md)
Koşullu seçim  : [kimyasal / arıtma / emisyon / tehlikeli atık / soğutucu gaz / sıfır atık -> seçilen satırlar]
Kodlama        : Ortak Annex SL -> YS-XX-NN | 14001'e özgü -> YS-ÇY-XX-NN (veya firma kuralı)
Onaylı roller  : [yalnız unvanlar]
Logo & Şablon  : [logo yolu veya "logo yok onayı"] · [ideal şablon / firma şablonu (karma|birebir)]
Teslim klasörü : [hedef klasör yolu]
```

Onaydan sonra `kapsam.metin`, `kapsam.onay_tarihi`, `onaylar.plan`, `dokumanlar`,
`roller` ve `sistemler` (ör. arıtma tesisi, kazan, baca, atık sahası — çevre ile ilgili
tesis/ekipman) alanları `<proje_klasoru>/00_HAFIZA/proje_profili.json` dosyasına yazılır
ve `python scripts/kapi.py K2 --profil <proje_klasoru>/00_HAFIZA/proje_profili.json`
ile kapı geçirilir.

---

## 6. Risk teyidi — süreç sahibine ne sorulur?

Süreç sahibine boş risk formu gönderilmez. Önce adaylar çıkarılır, sonra sahibine kısa bir liste sorulur.

1. Liste `python scripts/risk_aday.py liste` ile basılır. Bir turda en çok 15 aday sorulur; fazlası süreçlere bölünür ve sonraki tura kalır.
2. Her aday için tek soru vardır: "Bu sizin işinizde olabilir mi?" Yanıt `Var`, `Yok` veya `Farklı` olur. Sahibinden puan istenmez.
3. `Yok` yanıtının nedeni, `Farklı` yanıtının doğrusu yazılır. "Bizde olmaz" tek başına neden değildir; olmasını engelleyen önlem sorulur.
4. Yanıtlar tarihiyle `00_HAFIZA/risk_adaylari.json` dosyasına işlenir. Kişi adı yazılmaz, unvan yazılır.
5. `Var` ve düzeltilmiş `Farklı` adaylar risk formuna geçer. Puanı risk sahibiyle birlikte danışman verir.
