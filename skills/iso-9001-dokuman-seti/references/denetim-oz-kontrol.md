# Teslim Öncesi Öz Kontrol ve K4 Hazırlığı (KYS)

## İçindekiler

- 1. Öz Kontrol ve Bağımsız Denetim İlişkisi
- 2. Kontrol Listesi (A–G)
  - A — Bütünlük
  - B — Tutarlılık
  - C — Denetlenebilirlik
  - D — Biçim ve Görsel Kabuk
  - E — Dürüstlük ve Kayıt Kuralları
  - F — Ölçek ve Firmaya Özgüllük
  - G — KYS'ye Özgü Kontroller
- 3. Deterministik Tarama ve K4 Kapısı Akışı
- 4. OKUBENI.md Kalıbı

---

## 1. Öz Kontrol ve Bağımsız Denetim İlişkisi

Bu liste, üretim oturumunun seti bağımsız denetime göndermeden önce yapacağı son
kontroldür. **Üreten ajan kendi çıktısını onaylayamaz**; teslim için deterministik
taramada bloker = `0` olması ve `references/denetci-rehberi.md` uyarınca yürütülen
bağımsız denetimden `"GECTI"` kararının alınması zorunludur (`scripts/kapi.py K4`).

**Kesin ayrım:**
- **Deterministik blokerler, Sert Ret maddeleri ve Aşama 1 `"H"` bulguları**
  `OKUBENI.md`'ye yazılarak geçilemez — kaynaklardan kapatılır, yeniden basılır ve
  kapı tekrar çalıştırılır.
- **Müşterinin kapatacağı gerçek boşluklar** (`[DOLDURULACAK]`), `[TEYİT]` etiketli
  mevzuat künyeleri ve TS 2026 terimleri, doğrulama bekleyen `[ÖRNEK]` satırları ve
  sahada üretilecek kanıtlar (sözleşme gözden geçirme, kalibrasyon, tedarikçi
  değerlendirmesi, memnuniyet ölçümü, iç tetkik, YGG) `OKUBENI.md` içinde şeffafça,
  betik sayımlarıyla raporlanır.

---

## 2. Kontrol Listesi (A–G)

### A — Bütünlük

- [ ] Standardın zorunlu kıldığı tüm dokümante bilgi kalemleri (`references/madde-4-10.md`
      `Z` satırları: 4.3, 5.2, 6.2, 7.1.5, 7.2, 8.2.3.2, 8.3.2–8.3.6, 8.4.1, 8.5.2 d,
      8.5.3, 8.5.6, 8.6, 8.7.2, 9.1.1, 9.2.2, 9.3.3, 10.2.2) sette karşılık buluyor.
- [ ] `00_HAFIZA/proje_profili.json` (`dokumanlar`), klasördeki kodlu dosyalar ve
      `YS-FR-05` Doküman Ana Listesi birebir örtüşüyor.
- [ ] İklim değişikliği kararı `YS-LS-01` İklim Kararı sayfasında gerekçeli yer alıyor.
- [ ] `07_Denetim_Hazirlik` yol göstericileri kodsuz üretildi ve `YS-FR-05`'e girmedi;
      2026 geçişi varsa `ISO 9001 2026 Geçiş Boşluk Analizi.xlsx` var.
- [ ] `OKUBENI.md` set kökünde ve sayımlar tarama çıktısıyla birebir uyumlu.

### B — Tutarlılık

- [ ] Onaylı `kapsam.metin` `YS-KY-PL-00` (veya mikro'da `YS-EK-01`), `YS-EK-01` ve
      `YS-KY-PL-01` içinde **kelimesi kelimesine aynı**; ürün ve hizmet türleri aynı terimlerle.
- [ ] Kuruluş unvanı ve onaylı rol unvanları `proje_profili.json` ile birebir aynı.
- [ ] Risk ve fırsat ölçekleri ve eşikleri `YS-PR-01` ile `YS-KY-LS-02` Yöntem sayfasında aynı.
- [ ] Tedarikçi kriter ağırlıkları `YS-KY-PR-05` ile `YS-KY-LS-06` Kriterler sayfasında aynı;
      şikâyet yanıt süreleri `YS-KY-PR-11` ile `YS-KY-LS-11` formülünde aynı (2/5/10 iş günü
      veya kuruluşun seçtiği değerler); 10002 kapsamdaysa süreler yalnız `YS-MM-`
      dokümanlarında yazılır, `YS-KY-PR-11` onlara atıf verir.
- [ ] Standart sürümü (2026 veya 2015 + Amd 1:2024) tüm kimlik bloklarında, Excel
      şeritlerinde ve madde ilişkisi tablolarında aynı (2026'da 6.1.3 ve 10.1 = sürekli
      iyileştirme; 2015'te 6.1.2 ve 10.3); çapraz referans verilen tüm `YS-` / `YS-KY-`
      kodları sette mevcut.

### C — Denetlenebilirlik

- [ ] Her prosedürde sorumlu **rol**, sayısal ölçütler, kayıtlar ve saklama süreleri tanımlı.
- [ ] Zincir kapalı: süreç (`YS-KY-LS-01`) → gösterge (`YS-FR-06`) → kalite hedefi
      (`YS-FR-06`) → risk/fırsat (`YS-KY-LS-02`) → analiz (9.1.3) → YGG (`YS-FR-03`).
- [ ] Müşteri şartı (`YS-KY-LS-04`) → kontrol planı kabul kriteri (`YS-KY-PN-02`) → serbest
      bırakma (`YS-KY-LS-13`) → uygun olmayan çıktı (`YS-KY-LS-12`) → DÖF (`YS-FR-04`).
- [ ] 8 yasak ölçülemez ifade sıfır (`references/kaynak-yazimi.md` §4).

### D — Biçim ve Görsel Kabuk

- [ ] Her anlatı dokümanı `ideal-sablon.md` §3 ve `scripts/iskeletler.json` profiline
      uygun (`YS-KY-PL-01` `tek_sayfa`, `TL` `talimat`, saha formları `saha`).
- [ ] Logo veya onaylı logosuz antet doğru; şablon modu (`karma`/`birebir`) korunmuş.
- [ ] Türkçe büyük harf ve TS terminolojisi eksiksiz; "süreç/proses" tercihi set boyunca tek.
- [ ] Excel'de Bilgi sayfası, donmuş bölme, açılır listeler ve hatasız canlı formüller
      (risk/fırsat skoru, taahhüde uygunluk, sonraki değerlendirme/kalibrasyon/bakım,
      kalan gün, şikâyet hedef tarihi ve süre durumu, sevke uygunluk, ilerleme %, yıllık
      ortalama) çalışıyor.
- [ ] LibreOffice (`soffice`) mevcutsa PDF görsel kontrolü yapıldı; yoksa açıkça yazıldı.

### E — Dürüstlük ve Kayıt Kuralları

- [ ] Gerçekleşmemiş kalibrasyon, tedarikçi değerlendirmesi, eğitim, iç tetkik, YGG,
      memnuniyet ölçümü veya serbest bırakma kaydı dolu/geçmiş tarihli değil.
- [ ] Gösterim satırları en fazla 1–2 ve `[ÖRNEK]` etiketli; kapatılmamış
      `[TEYİT GEREKLİ]` **0** (mevzuat `[TEYİT]` etiketleri `OKUBENI.md`'de sayılır).
- [ ] Kişi adı ve kişisel veri (TCKN, IBAN, GSM) **0**; müşteri geri bildiriminde yalnız
      kurum/segment.

### F — Ölçek ve Firmaya Özgüllük

- [ ] Dosya sayısı `hafiza.py olcek` kademesi ve onaylı K2 planıyla birebir; koşulu
      gerçekleşmeyen (tasarım, ölçüm cihazı, mülkiyet, fiziksel ürün, hizmet, özel proses,
      proje) satırlar üretilmemiş.
- [ ] Her `##` bölümünde profildeki somut rol, sistem, lokasyon veya kısa ad geçiyor
      (`17 Jenerik bolum` uyarıları giderildi).

### G — KYS'ye Özgü Kontroller

- [ ] Uygulanamaz şartlar `YS-KY-PL-00`'da gerekçeli; 8.3 uygulanamaz ise kuruluşun ürün
      veya hizmet özelliği belirlemediği açık; uygulanamazlık uygunluğu, memnuniyeti veya
      yasal yükümlülüğü etkilemiyor (Ek A.3).
- [ ] Politika (`YS-KY-PL-01`) 5.2.1 a–e unsurlarını taşıyor; 2026'da kalite kültürü ve
      etik davranış beklentisi politikada veya `YS-KY-PL-02`'de; 7.3 e farkındalık satırı
      `YS-FR-01`'de.
- [ ] Riskler ve fırsatlar ayrı belirlenmiş, analiz ve değerlendirme ölçütü var, aksiyon
      sürece entegre ve etkinlik yöntemi yazılı (2026 6.1.2–6.1.3).
- [ ] Değişiklik kaydı 6.3 a–g (2015'te a–d zorunlu) ve 8.5.6 kanıt alanlarını taşıyor.
- [ ] 8.4: dış kaynaklı süreçler tedarik türü, kontrol türü ve kapsamı ile tanımlı;
      iletilen şartlar 8.4.3 a–f; tedarikçinin kendi kontrollerinin etkinliği değerlendirmede.
- [ ] 8.5.1 f özel proses validasyonu ve g insan hatasını önleme kontrol planında; 8.6
      serbest bırakan role izlenebilirlik; 8.7.2 karar veren yetkili.
- [ ] 9.3.2 YGG gündeminde c) ilgili taraf beklenti değişiklikleri ile g) ve h) risk ve
      fırsat aksiyonlarının etkinliği (2026) ayrı kalem.
- [ ] Mevzuat künyelerinde uydurma Resmî Gazete tarih/sayısı yok; mülga mevzuat yok;
      `9001:2008` atfı **0** (Bloker); TS 2026 terimleri teyitsizse `OKUBENI.md`'de not.

---

## 3. Deterministik Tarama ve K4 Kapısı Akışı

```bash
# 1) Deterministik tutarlılık taraması (bloker = 0 olana kadar yinele; sözlük kuralı silme)
python scripts/tutarlilik_tarama.py <set_klasoru> --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --json <proje_klasoru>/00_HAFIZA/tarama.json --md <proje_klasoru>/00_HAFIZA/tarama.md

# 2) Bağımsız denetim paketini hazırla (references/denetci-rehberi.md akışını izle)
python scripts/denetim_paketi.py hazirla <set_klasoru> --profil <proje_klasoru>/00_HAFIZA/proje_profili.json

# 3) Bağımsız denetçi _denetim/DENETIM_SONUCU.json yazdıktan sonra K4 teslim kapısı
python scripts/kapi.py K4 --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --set <set_klasoru>
```

---

## 4. OKUBENI.md Kalıbı

```markdown
# [Kuruluş Tam Unvanı] — ISO 9001 [2026 | 2015 (+Amd 1:2024)] KYS Doküman Seti

- **Üretim tarihi:** YYYY-AA-GG
- **Profil / Ölçek:** [NACE] · [çalışan] çalışan · [mikro | kobi | kurumsal]
- **Sertifika kapsam beyanı:** [proje_profili.json kapsam.metin birebir]
- **Uygulanamaz şartlar:** [madde + gerekçe] veya "Yok"
- **Durum:** Taslak set (sözleşme gözden geçirme, kalibrasyon, tedarikçi değerlendirmesi, memnuniyet ölçümü, iç tetkik ve YGG kanıtları olmadan belgelendirmeye hazır değildir)

## 1. Ne üretildi
[Klasör bazında kesin Word ve Excel dosya sayısı + kodlu dosya listesi + kodsuz yol göstericiler]

## 2. Aşama 1 ve Aşama 2 öncesi kuruluşun üretmesi gereken kanıtlar
| Aşama | Faaliyet / Kanıt | İlgili Doküman | Sorumlu Rol | Hedef Termin |
|---|---|---|---|---|
| Aşama 1 | Kapsam, Kalite Politikası, süreç envanteri, risk ve fırsat listesi ve kalite hedeflerinin üst yönetim onayı | YS-KY-PL-00, YS-KY-PL-01, YS-KY-LS-01, YS-KY-LS-02, YS-FR-06 | Genel Müdür | [DOLDURULACAK: tarih] |
| Aşama 2 | Sözleşme gözden geçirme ve serbest bırakma kayıtları, kalibrasyon, tedarikçi değerlendirmesi, memnuniyet ölçümü, eğitimler, iç tetkik, YGG | YS-KY-LS-04, YS-KY-LS-13, YS-KY-LS-07, YS-KY-LS-06, YS-KY-LS-11, YS-FR-01, YS-FR-02, YS-FR-03 | [KYS sorumlusu unvanı] | [DOLDURULACAK: tarih] |

## 3. [DOLDURULACAK] alanlar (tarama.json sayımı)
| Dosya | Adet | Kapatılacak Bilgi |
|---|---|---|

## 4. [TEYİT] etiketli mevzuat künyeleri ve [ÖRNEK] satırlar
- [Dosya bazında [TEYİT] ve [ÖRNEK] sayısı; mevzuat.gov.tr üzerinden teyit edilecek künyeler]
- TS EN ISO 9001:2026 Türkçe terimleri ve IAF geçiş son tarihi teyidi

## 5. Birleştirilen veya üretilmeyen dokümanlar
[Ölçek kademesine göre B-> hedefleri ve koşulu gerçekleşmeyen satırların gerekçesi]

## 6. Kalite kapısı ve görsel kontrol durumu
- Tutarlılık taraması (`tutarlilik_tarama.py --profil`): 0 bloker
- Bağımsız denetim (`kapi.py K4`): [Bekliyor — `kapi.py K4` çıkış kodu `0` sonrası `GEÇTİ (_denetim/DENETIM_SONUCU.json)` olarak güncellenir]
- Görsel PDF kontrolü: [Yapıldı / Yapılamadı — ortamda LibreOffice bulunamadı]
- Hedef sürüm notu: [2015 sertifikası geçiş son tarihi belgelendirme kuruluşundan teyit edilecek]
```
