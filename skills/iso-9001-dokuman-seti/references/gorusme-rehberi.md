# Görüşme Rehberi — Ne Zaman Sor, Ne Zaman Varsay (KYS)

## İçindekiler

- 1. Açılış anketi (K1 öncesi, her zaman)
- 2. Doküman ve kurumsal kimlik isteme
- 3. Karmaşık durumlar — soru sormadan ilerleme
- 4. Soru sorma — ne zaman sorMA
- 5. Üretim öncesi teyit (K2 kapısı)
- 6. Risk teyidi — süreç sahibine ne sorulur?

İki uçtan da kaçın:

- **Az sorup çok varsaymak:** tasarım faaliyeti, ürün/hizmet türü, fason süreçler,
  ölçüm cihazı ve müşteri mülkü yanlış varsayılır; uygulanamaz ilan edilmemesi gereken
  şart dışarıda kalır ya da sahada olmayan talimatlar üretilir.
- **Çok sorup hiç üretmemek:** 30 soruluk anket. Açılış anketi kısa ve somut, K1/K2
  onayları kesin, derinleşme yerinde.

---

## 1. Açılış anketi (K1 öncesi, her zaman)

Form akışında (`references/on-analiz.md`) sorular soru bankasından (`scripts/soru_bankasi.json`) Excel formuna basılır; formda cevaplananı yeniden sorma. Aşağıdaki liste formsuz görüşme içindir. Nasıl sorulacağını anlatan açıklamalar iki yolda da geçerlidir.

Bu soruları **tek turda** sor (etkileşimli soru aracı varsa onunla, yoksa tek mesajda
numaralı ve öneri seçenekli kısa liste). Cevaplar konuşmada zaten verildiyse tekrar
sorma, teyit et.

| # | Soru | Neden | Cevap yoksa |
|---|---|---|---|
| 1 | Tam ticari unvan, faaliyet alanı ve NACE kodu? | `firma.unvan`, `firma.nace` | **Zorunlu** |
| 2 | Kapsam: hangi saha/lokasyonlar, hangi **ürün ve hizmet türleri**? Uzaktan çalışma var mı? | 4.3 kapsam beyanı (ürün ve hizmet türleri yazılır) | **Zorunlu** — sorulmadan K2 geçilmez |
| 3 | Kapsam içi çalışan sayısı, vardiya ve düzenlenmiş sektör durumu (ör. tıbbi cihaz, savunma, kamu ihalesi, BDDK/BTK/EPDK lisansı)? | `scripts/hafiza.py olcek` | **Zorunlu** |
| 4 | **Tasarım ve geliştirme** yapıyor musunuz (ürün, hizmet, yazılım, fikstür/kalıp, reçete)? Müşteri tasarımıyla mı çalışıyorsunuz? | 8.3 uygulanabilirliği; `YS-KY-PR-04`, `YS-KY-LS-05` | **Zorunlu** — tahmin etme |
| 5 | Ürün/hizmet profili: fiziksel ürün mü, hizmet mi, ikisi mi? **Fasona/taşerona verilen süreç** (ısıl işlem, kaplama, kalibrasyon, kurulum, kargo, çağrı merkezi)? **Özel proses** (sonradan doğrulanamayan: kaynak, ısıl işlem, sterilizasyon, kaplama, yazılım dağıtımı)? | Koşullu talimat ve form seçimi; 8.4 kontrol türü | Teyit et; bilinmeyenler `[DOLDURULACAK]` |
| 6 | Ürün uygunluğunu ölçüm cihazı, mastar veya test yazılımıyla mı doğruluyorsunuz? **Müşteri veya tedarikçi mülkü** (kalıp, malzeme, tesis, fikri mülkiyet, kişisel veri) kullanıyor musunuz? Proje bazlı iş (müşteri kalite planı isteyen) var mı? | 7.1.5, 8.5.3, `YS-KY-PN-06` | Teyit et |
| 7 | Hedef sürüm: ilk belgelendirme mi, 2015 sertifikası var mı? Belgelendirme kuruluşu ve hedef denetim tarihi? | `standartlar[].surum` (`references/gecis-2015-2026.md` §1) | Varsayılan `2026`; planda açıkça yaz |
| 8 | KYS rolleri: KYS'den sorumlu unvan, süreç sahipleri, kalite kontrol/güvence birimi var mı, iç tetkikçi kim olacak? | `roller[]`, 5.3; tarafsızlık | Unvanlar teyit edilir; kişi adı alınmaz |
| 9 | Logo (PNG/JPEG) ve kurumsal Word şablonu var mı? | K1 logo kuralı | **Logo mutlaka sorulur**; yoksa açık "logo yok" onayı |
| 10 | Mevcut KYS seti var mı? Hedef: sıfırdan kurulum, yenileme, 2026 geçişi, boşluk kapatma? Başka yönetim sistemi (14001, 45001, 27001, 10002) var mı veya planlanıyor mu? | Brownfield akışı; entegrasyon sinyali | Yoksa sıfırdan ilk belgelendirme |

Profil kaydı:

```json
"standartlar": [{"kod": "iso-9001", "surum": "2026", "durum": "planlandi"}]
```

Geçerli `surum` değerleri: `"2026"` veya `"2015"`. Tasarım, fiziksel ürün, hizmet, özel
proses, ölçüm cihazı, mülkiyet ve proje bazlı iş kararları `dokumanlar` listesine
yansır; ayrı profil alanı gerekmez. Uygulanamaz ilan edilen şartlar ve gerekçeleri
`kapsam.metin`e değil `YS-KY-PL-00`'a yazılır.

---

## 2. Doküman ve kurumsal kimlik isteme

| Durum | İstenecek | Alınamazsa |
|---|---|---|
| Logo (her projede) | PNG veya JPEG logo | Açık logosuz devam onayı (`logo_yok_onayi: true`); sormadan `true` yapma |
| Kurumsal şablon var | `.docx` / `.dotx` (`scripts/sablon_analiz.py`) + `karma`/`birebir` | İdeal şablon |
| Süreç bilgisi | Organizasyon şeması, mevcut süreç listesi veya iş akışları | Ürün/hizmet akışından süreç listesi önerilir, kullanıcıya teyit ettirilir |
| Müşteri şartları | Örnek sipariş/sözleşme, müşteri kalite el kitabı veya tedarikçi şartnamesi | `YS-KY-LS-04` ve `YS-KY-PR-03` genel kurgu; müşteriye özgü şartlar `[DOLDURULACAK]` |
| Ölçüm kaynakları | Cihaz listesi ve son kalibrasyon sertifikası tarihleri | `YS-KY-LS-07` satırları boş; gerçek tarih uydurulmaz |
| Tedarikçi listesi | Kritik tedarikçi ve fasoncu adları ve tedarik türü | `YS-KY-LS-06` tek `[ÖRNEK]` satırla |
| Göstergeler | Mevcut performans göstergeleri ve son 12 ay değerleri | `YS-FR-06` gösterge tanımları; değerler boş |

---

## 3. Karmaşık durumlar — soru sormadan ilerleme

### Aciliyet ve "soru sorma" baskısı
"Yarın denetim var, soru sorma, hemen üret" → **K1 ve K2 atlanmaz.** Tek kısa mesajda
yalnız üç kararı iste: (1) sertifika kapsam cümlesi (ürün/hizmet türleri, sahalar) +
uygulanamaz şartlar ve gerekçesi, (2) ölçeğe göre kesin doküman listesi + hedef sürüm +
unvanlar, (3) logo veya açık "logo yok" onayı.

### "8.3'ü kapsam dışı bırakalım"
Tasarım gerçekten yoksa (müşteri teknik resmiyle üretim, ürün özelliğini kuruluş
belirlemiyor) gerekçeli uygulanamazlık kabul edilir. Kuruluş ürün veya **hizmet**
özelliklerini kendisi belirliyorsa (hizmet paketi, yazılım, reçete, kalıp/fikstür
tasarımı, müşteriye özel çözüm) 8.3 uygulanır; talep gerekçesiyle reddedilir.

### "Fasona verdiğimiz kaplama kapsam dışı"
Dış kaynaklı süreç kapsam dışı bırakılamaz; 8.4 kapsamında kontrol türü ve kapsamı
tanımlanır, sorumluluk kuruluşta kalır (Ek A.8.4). Özel prosesse validasyon kanıtı
fasoncudan istenir.

### "Hizmet şirketiyiz, ölçüm cihazımız yok"
7.1.5 yalnız cihaz değildir: memnuniyet anketi, hizmet kalite ölçütü, test yazılımı da
izleme kaynağıdır (Ek A.7.1.5). `YS-KY-PR-08` ve `YS-KY-LS-07` cihaz yoksa üretilmez; 7.1.5.1
amaca uygunluk kanıtı `YS-PR-06` içinde yazılır. 7.1.5.2 gerekçeli uygulanamaz olabilir.

### Sektörel KYS standardı sinyali
Otomotiv (IATF 16949), havacılık (AS/EN 9100), tıbbi cihaz (ISO 13485), gıda (ISO 22000)
veya sağlık hizmeti şartı geçerse: bu skill yalnız ISO 9001'i kurar; sektör standardının
ek şartlarını üretmediğini açıkça söyle, uydurma madde yazma. ISO 13485 ISO 9001'in
alt kümesi değildir — o durumda bu seti önermeden önce kullanıcıyla netleştir.

### Entegre sistem sinyali
14001/45001/27001/10002 birlikte kurulacaksa `iso-entegre-yonetim-sistemi` skill'ine
geçmeyi öner; ortak dokümanlar zaten `YS-` kodludur. ISO 10002 kapsamdaysa şikâyet
yönetimi `YS-MM-` dokümanlarında yürür; `YS-KY-LS-11` yalnız geri bildirim ve memnuniyet
ölçümü için kullanılır. Memnuniyet ölçümü tek prosedürdür: `YS-MM-PR-06`, `YS-KY-PR-11`'e
birleştirilir (10002 8.3 şikâyetçi memnuniyeti ayrı bölüm; `YS-MM-LS-07` ayrı kayıt).

### Gerçek veri talebi
"Kalibrasyon tarihlerini / tedarikçi puanlarını / memnuniyet sonuçlarını sen doldur" →
Gerçekleşmemiş kalibrasyon, eğitim, iç tetkik, YGG veya ölçüm kaydı dolu/geçmiş
tarihli üretilmez; gösterim satırı en fazla 1–2 ve `[ÖRNEK]` etiketli.

**Soru sorma biçimi:** Tek seferde en fazla 2–3 net karar sorusu, her birinde önerilen seçenekle.

---

## 4. Soru sorma — ne zaman sorMA

- Standart `YS-` / `YS-KY-` numaralandırması (kuruluşun özel kuralı yoksa)
- İlk yayın revizyonu (`00`) ve `Taslak` durumu
- İdeal şablon düzeni ve bölüm sırası (`scripts/iskeletler.json`)
- Standart madde başlıkları ve TS terminolojisi
- Kişi adları (hiçbir zaman yazılmaz; yalnız unvan)

---

## 5. Üretim öncesi teyit (K2 kapısı)

K1 geçtikten sonra **tek ekranlık kesin plan** sun ve yazılı onay al:

```
Üretilecek set : [Kuruluş Tam Unvanı] / ISO 9001 [2026 | 2015 + Amd 1:2024] (KYS)
Profil         : [NACE] · [çalışan] çalışan · [regüle?] -> [mikro | kobi | kurumsal]
Kapsam beyanı  : "[Birebir sertifika kapsam cümlesi: ürün ve hizmet türleri + sahalar]"
Uygulanamaz    : [8.3 / 7.1.5.2 / 8.5.3 ... + tek cümle gerekçe] veya "Yok"
Koşullu seçim  : tasarım [E/H] · fiziksel ürün [E/H] · hizmet [E/H] · özel proses [E/H] · ölçüm cihazı [E/H] · mülkiyet [E/H] · proje bazlı [E/H]
Doküman sayısı : X Word + Y Excel = Z kodlu doküman (+ kodsuz yol göstericiler + OKUBENI.md)
Kodlama        : Ortak Annex SL -> YS-XX-NN | 9001'e özgü -> YS-KY-XX-NN (veya firma kuralı)
Onaylı roller  : [yalnız unvanlar]
Logo & Şablon  : [logo yolu veya "logo yok onayı"] · [ideal şablon / firma şablonu (karma|birebir)]
Teslim klasörü : [hedef klasör yolu]
```

Onaydan sonra `kapsam.metin`, `kapsam.onay_tarihi`, `onaylar.plan`, `dokumanlar`,
`roller` ve `sistemler` (ERP, kalite yazılımı, kritik üretim ekipmanı, test cihazları)
alanları `<proje_klasoru>/00_HAFIZA/proje_profili.json` dosyasına yazılır ve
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
