# Teslim Öncesi Öz Kontrol ve K4 Hazırlığı (MMYS)

## İçindekiler

- 1. Öz Kontrol ve Bağımsız Denetim İlişkisi
- 2. Kontrol Listesi (A–G)
  - A — Bütünlük
  - B — Tutarlılık
  - C — Denetlenebilirlik
  - D — Biçim ve Görsel Kabuk
  - E — Dürüstlük ve Kayıt Kuralları
  - F — Ölçek ve Firmaya Özgüllük
  - G — MMYS, Tüketici ve KVKK'ya Özgü Kontroller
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
- **Müşterinin kapatacağı gerçek boşluklar** (`[DOLDURULACAK]` tutar sınırları,
  başlangıç değerleri), `[TEYİT]` etiketli mevzuat künyeleri ve sektör süreleri,
  `[ÖRNEK]` satırları ve sahada üretilecek kanıtlar (şikâyet kayıtları, memnuniyet
  ölçümü, eğitim, iç tetkik, YGG) `OKUBENI.md` içinde şeffafça raporlanır.

---

## 2. Kontrol Listesi (A–G)

### A — Bütünlük

- [ ] ISO 10002 madde 4–8'in her biri için en az bir doküman/kayıt kanıtı var
      (`references/ilkeler-ve-maddeler.md`); 10001 modülü seçildiyse `YS-MM-PL-02`,
      `YS-MM-PR-09` (veya mikro'da PL-02 içinde bölüm) ve `YS-MM-LS-08` var.
- [ ] `proje_profili.json` (`dokumanlar`), klasördeki kodlu dosyalar ve `YS-FR-05`
      birebir örtüşüyor.
- [ ] Düzenlenmiş sektörde `YS-MM-EK-02` var ve `YS-MM-LS-04` sektör satırları dolu.
- [ ] `07_Denetim_Hazirlik` yol göstericileri kodsuz ve `YS-FR-05` dışında.
- [ ] `OKUBENI.md` set kökünde ve sayımlar tarama çıktısıyla birebir.

### B — Tutarlılık

- [ ] `kapsam.metin` `YS-MM-PL-00` (veya mikro'da `YS-EK-01`), `YS-EK-01` ve
      `YS-MM-PL-01`'de **kelimesi kelimesine aynı**.
- [ ] Kuruluş unvanı ve rol unvanları (şikâyet yönetim temsilcisi dahil) profil ile aynı.
- [ ] **Hedef süreler** politika, `YS-MM-PR-03/04`, `YS-MM-LS-01` Öncelik Kuralları,
      müşteri bilgilendirmesi (`YS-MM-LS-02`) ve davranış kodunda aynı sayılar.
- [ ] Yetki sınırları `YS-MM-PR-05` ile `YS-MM-LS-03` arasında aynı.
- [ ] Çapraz referans verilen tüm `YS-` / `YS-MM-` kodları sette mevcut.

### C — Denetlenebilirlik

- [ ] Her prosedürde sorumlu **rol**, sayısal ölçütler, kayıtlar ve saklama süreleri tanımlı.
- [ ] Zincir kapalı: kanal (`YS-MM-LS-02`) → kayıt (`YS-MM-LS-01`) → öncelik/süre →
      yanıt/yetki (`YS-MM-LS-03`) → kapanış/dış yol (`YS-MM-FR-03`) → memnuniyet
      (`YS-MM-LS-07`) → trend/DÖF (`YS-MM-LS-06`, `YS-FR-04`) → YGG (`YS-FR-03`).
- [ ] Ek I göstergelerinin hedef değerleri (`YS-MM-LS-06` Hedef Değerler) ve
      `YS-FR-06` hedefleri tutarlı.
- [ ] 8 yasak ölçülemez ifade sıfır (`references/kaynak-yazimi.md` §4).

### D — Biçim ve Görsel Kabuk

- [ ] Her anlatı dokümanı `ideal-sablon.md` §3 ve `scripts/iskeletler.json` profiline
      uygun (`YS-MM-PL-01` `tek_sayfa`, `TL` `talimat`, formlar `saha`).
- [ ] Logo veya onaylı logosuz antet doğru; şablon modu korunmuş.
- [ ] Türkçe büyük harf ve terminoloji (şikâyet, şikâyetçi, şikâyet yönetim temsilcisi,
      hedef yanıt süresi) eksiksiz; müşteriye giden metinlerde sade dil.
- [ ] Excel'de Bilgi sayfası, donmuş bölme, açılır listeler ve hatasız canlı formüller
      (öncelik, hedef tarihler, süre durumu, oranlar, memnuniyet ortalaması, kod
      taahhüdü karşılanma) çalışıyor; tarih sütunları tarih biçiminde.
- [ ] LibreOffice (`soffice`) mevcutsa PDF görsel kontrolü yapıldı; yoksa açıkça yazıldı.

### E — Dürüstlük ve Kayıt Kuralları

- [ ] Gerçekleşmemiş şikâyet kaydı, anket sonucu, eğitim, iç tetkik veya YGG kaydı
      dolu/geçmiş tarihli değil; gösterim satırı en fazla 1–2 ve `[ÖRNEK]` etiketli.
- [ ] Kapatılmamış `[TEYİT GEREKLİ]` **0**; mevzuat `[TEYİT]` etiketleri sayılmış.
- [ ] Kişi adı ve kişisel veri (TCKN, IBAN, GSM, e-posta, adres) hiçbir form örneği,
      kayıt veya analiz çıktısında **0**; şikâyetçi yalnız referans numarasıyla.

### F — Ölçek ve Firmaya Özgüllük

- [ ] Dosya sayısı `hafiza.py olcek` kademesi (düzenlenmiş sektör = `kurumsal`) ve
      onaylı K2 planıyla birebir; olmayan kanal için talimat üretilmemiş.
- [ ] Her `##` bölümünde profildeki somut rol, kanal/sistem (CRM, çağrı merkezi
      yazılımı), lokasyon veya kısa ad geçiyor (`17 Jenerik bolum` uyarıları giderildi).

### G — MMYS, Tüketici ve KVKK'ya Özgü Kontroller

- [ ] Politika 5.3 şartlarını taşıyor: müşteri odaklı, personele ve müşterilere
      erişilebilir, yasal şartlar ve paydaş girdisi dikkate alınmış, hedef süreler sayıyla.
- [ ] Şikâyet yönetim temsilcisi atanmış ve 5.4.2 sorumlulukları yazılı; "önemli
      şikâyet" tanımı ve üst yönetime bildirim yolu (5.4.1 g) var.
- [ ] Öncelik **formülle** (elle değil); sağlık/güvenlik/kişisel veri etkili şikâyet
      "Acil"; yasal/sektörel süre iç hedeften kısaysa geçerli olan yasal süre.
- [ ] Reddedilen şikâyet açık kalıyor ve **dış başvuru yolları** (hakem heyeti /
      mahkeme / düzenleyici) yanıt şablonunda yazılı (7.9); hakem heyeti parasal
      sınırı sabit tutar olarak yazılmamış.
- [ ] Yetki matrisi var; yasal tüketici hakları yetki sınırına bağlanmamış.
- [ ] Ek D tarafsızlık: şikâyet edilen personel karar vermiyor; şikâyet süreci
      disiplin sürecinden ayrı.
- [ ] KVKK: başvuru formu ve anket aydınlatma metni taşıyor; saklama/imha süresi
      tanımlı; anket ticari ileti içeriyorsa İYS kontrolü yazılı.
- [ ] Hedefler şikâyet sayısını azaltmaya değil süre, çözüm, tekrar ve memnuniyet
      göstergelerine dayalı (Ek I.3.3 yorum uyarısı).
- [ ] Davranış kodu (modülde): her taahhüt ölçülebilir, sınırlaması ve telafisi yazılı,
      yanıltıcı değil; `YS-MM-LS-08`'de göstergesi var.
- [ ] Eski sürüm atfı (`10002:2004`, `10002:2014`, `10001:2007`) **0** (Bloker).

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
# [Kuruluş Tam Unvanı] — ISO 10002:2018 [+ ISO 10001:2018] Müşteri Memnuniyeti ve Şikâyet Yönetim Sistemi Doküman Seti

- **Üretim tarihi:** YYYY-AA-GG
- **Profil / Ölçek:** [NACE] · [B2C | B2B | kamu] · [düzenlenmiş sektör ve kurum | yok] · [mikro | kobi | kurumsal]
- **Kapsam beyanı:** [proje_profili.json kapsam.metin birebir]
- **Durum:** Taslak set (gerçek şikâyet kayıtları, memnuniyet ölçümü, eğitim, iç tetkik ve YGG kanıtları olmadan belgelendirmeye hazır değildir)
- **Belge notu:** ISO 10002 kılavuz standarttır; belgenin akreditasyon kapsamı belgelendirme kuruluşundan teyit edilir.

## 1. Ne üretildi
[Klasör bazında kesin Word ve Excel dosya sayısı + kodlu dosya listesi + kodsuz yol göstericiler]

## 2. Aşama 1 ve Aşama 2 öncesi kuruluşun üretmesi gereken kanıtlar
| Aşama | Faaliyet / Kanıt | İlgili Doküman | Sorumlu Rol | Hedef Termin |
|---|---|---|---|---|
| Aşama 1 | Politika, kapsam, şikâyet yönetim temsilcisi ataması, süre kuralları ve yetki matrisinin onayı; politikanın müşteriye yayımlanması | YS-MM-PL-01, YS-MM-PL-00, YS-MM-LS-03 | Genel Müdür | [DOLDURULACAK: tarih] |
| Aşama 2 | En az [DOLDURULACAK] aylık gerçek şikâyet kaydı, memnuniyet ölçümü, temas eden personel eğitimi, iç tetkik, YGG | YS-MM-LS-01, YS-MM-LS-07, YS-FR-01, YS-FR-02, YS-FR-03 | [Şikâyet yönetim temsilcisi unvanı] | [DOLDURULACAK: tarih] |

## 3. [DOLDURULACAK] alanlar (tarama.json sayımı)
| Dosya | Adet | Kapatılacak Bilgi |
|---|---|---|

## 4. [TEYİT] etiketli mevzuat ve sektör süreleri, [ÖRNEK] satırlar
- [Dosya bazında [TEYİT] ve [ÖRNEK] sayısı; teyit edilecek süre ve parasal sınırlar]

## 5. Birleştirilen veya üretilmeyen dokümanlar
[Ölçek kademesine göre B-> hedefleri; olmayan kanal/sektör/modül gerekçeleri]

## 6. Kalite kapısı ve görsel kontrol durumu
- Tutarlılık taraması (`tutarlilik_tarama.py --profil`): 0 bloker
- Bağımsız denetim (`kapi.py K4`): [Bekliyor — `kapi.py K4` çıkış kodu `0` sonrası `GEÇTİ (_denetim/DENETIM_SONUCU.json)` olarak güncellenir]
- Görsel PDF kontrolü: [Yapıldı / Yapılamadı — ortamda LibreOffice bulunamadı]
```
