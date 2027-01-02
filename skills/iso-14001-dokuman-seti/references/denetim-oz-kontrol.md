# Teslim Öncesi Öz Kontrol ve K4 Hazırlığı (ÇYS)

## İçindekiler

- 1. Öz Kontrol ve Bağımsız Denetim İlişkisi
- 2. Kontrol Listesi (A–G)
  - A — Bütünlük
  - B — Tutarlılık
  - C — Denetlenebilirlik
  - D — Biçim ve Görsel Kabuk
  - E — Dürüstlük ve Kayıt Kuralları
  - F — Ölçek ve Firmaya Özgüllük
  - G — ÇYS ve Çevre Mevzuatına Özgü Kontroller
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
  mevzuat künyeleri ve 2026 madde numaraları, doğrulama bekleyen `[ÖRNEK]` satırları
  ve sahada üretilecek kanıtlar (ölçüm raporları, atık beyanı, tatbikat, uygunluk
  değerlendirmesi, iç tetkik, YGG) `OKUBENI.md` içinde şeffafça, betik sayımlarıyla
  raporlanır.

---

## 2. Kontrol Listesi (A–G)

### A — Bütünlük

- [ ] Standardın zorunlu kıldığı tüm dokümante bilgi kalemleri (`references/madde-4-10.md`:
      4.3, 5.2, 6.1.1, 6.1.2, 6.1.3, 6.1.4 kanıtı, 6.2, 7.2, 7.3/7.4 kanıtı, 8.1, 8.2,
      9.1.1, 9.1.2, 9.2, 9.3, 10.2) sette karşılık buluyor.
- [ ] `00_HAFIZA/proje_profili.json` (`dokumanlar`), klasördeki kodlu dosyalar ve
      `YS-FR-05` Doküman Ana Listesi birebir örtüşüyor.
- [ ] Amd 1:2024 iklim değişikliği kararı 4.1 ve 4.2 kayıtlarında (`YS-LS-01`)
      gerekçeli yer alıyor.
- [ ] `07_Denetim_Hazirlik` yol göstericileri kodsuz üretildi ve `YS-FR-05`'e girmedi;
      2026 geçişi varsa `ISO 14001 2026 Geçiş Boşluk Analizi.xlsx` var.
- [ ] `OKUBENI.md` set kökünde ve sayımlar tarama çıktısıyla birebir uyumlu.

### B — Tutarlılık

- [ ] Onaylı `kapsam.metin` `YS-ÇY-PL-00` (veya mikro'da `YS-EK-01`), `YS-EK-01` ve
      `YS-ÇY-PL-01` içinde **kelimesi kelimesine aynı**.
- [ ] Kuruluş unvanı ve onaylı rol unvanları `proje_profili.json` ile birebir aynı.
- [ ] Önemlilik yöntemi ve eşiği `YS-ÇY-PR-03` ile `YS-ÇY-LS-01` Yöntem sayfasında aynı
      (`puanlama` eşik 24 **veya** `filtre` beş soru).
- [ ] Ölçüm periyotları `YS-ÇY-PN-03`, `YS-ÇY-LS-04` ve izin şartları (`YS-ÇY-LS-05`) arasında
      çelişmiyor; çapraz referans verilen tüm `YS-` / `YS-ÇY-` kodları sette mevcut.
- [ ] Standart sürümü (2015 + Amd 1:2024 veya 2026) tüm kimlik bloklarında ve Excel
      şeritlerinde aynı.

### C — Denetlenebilirlik

- [ ] Her prosedürde sorumlu **rol**, sayısal ölçütler, kayıtlar ve saklama süreleri tanımlı.
- [ ] Zincir kapalı: önemli boyut (`YS-ÇY-LS-01`) → operasyonel kontrol/talimat
      (`YS-ÇY-PR-07`, `YS-ÇY-TL-*`) → izleme (`YS-ÇY-PN-03`) → amaç (`YS-FR-06`) veya
      risk/fırsat (`YS-ÇY-LS-02`) → eğitim (`YS-FR-01`).
- [ ] Uygunluk yükümlülüğü (`YS-ÇY-LS-04`) → uygunluk değerlendirmesi sonucu → "Uygun
      Değil" satırında DÖF (`YS-FR-04`) numarası.
- [ ] 8 yasak ölçülemez ifade sıfır (`references/kaynak-yazimi.md` §4).

### D — Biçim ve Görsel Kabuk

- [ ] Her anlatı dokümanı `ideal-sablon.md` §3 ve `scripts/iskeletler.json` profiline
      uygun (`YS-ÇY-PL-01` `tek_sayfa`, `TL` `talimat`, saha formları `saha`).
- [ ] Logo veya onaylı logosuz antet doğru; şablon modu (`karma`/`birebir`) korunmuş.
- [ ] Türkçe büyük harf ve TS terminolojisi (çevre boyutu, uygunluk yükümlülükleri,
      yaşam döngüsü, kirliliğin önlenmesi) eksiksiz.
- [ ] Excel'de Bilgi sayfası, donmuş bölme, açılır listeler ve hatasız canlı formüller
      (önemlilik, kalan gün, yıllık atık toplamı, yoğunluk, ilerleme %, sonraki ölçüm,
      tedarikçi puanı) çalışıyor.
- [ ] LibreOffice (`soffice`) mevcutsa PDF görsel kontrolü yapıldı; yoksa açıkça yazıldı.

### E — Dürüstlük ve Kayıt Kuralları

- [ ] Gerçekleşmemiş ölçüm, tatbikat, eğitim, uygunluk değerlendirmesi, iç tetkik veya
      YGG kaydı dolu/geçmiş tarihli değil; atık ve tüketim miktarları kullanıcı verisinden
      ya da `[ÖRNEK]` etiketli.
- [ ] Gösterim satırları en fazla 1–2 ve `[ÖRNEK]` etiketli; kapatılmamış
      `[TEYİT GEREKLİ]` **0** (mevzuat `[TEYİT]` etiketleri `OKUBENI.md`'de sayılır).
- [ ] Kişi adı ve kişisel veri (TCKN, IBAN, GSM) **0**; şikâyetçi bilgisi yalnız gerekli
      ölçüde ve kayıt listesinde rol/kurum düzeyinde.

### F — Ölçek ve Firmaya Özgüllük

- [ ] Dosya sayısı `hafiza.py olcek` kademesi (Ek-1/ÇED Olumlu/atık lisansı = `kurumsal`;
      Ek-2/ÇED Gerekli Değildir ≥ `kobi`) ve onaylı K2 planıyla birebir; tesiste olmayan
      arıtma/emisyon/kimyasal için talimat üretilmemiş.
- [ ] Her `##` bölümünde profildeki somut rol, tesis/ekipman, lokasyon veya kısa ad
      geçiyor (`17 Jenerik bolum` uyarıları giderildi).

### G — ÇYS ve Çevre Mevzuatına Özgü Kontroller

- [ ] Politika (`YS-ÇY-PL-01`) 5.2'nin taahhütlerini içeriyor: **çevrenin korunması**
      (kirliliğin önlenmesi dahil), **uygunluk yükümlülükleri**, **sürekli iyileştirme**
      ve amaçlar için çerçeve; kuruluşun faaliyetine özgü.
- [ ] Boyut tablosu yaşam döngüsü bakış açısını taşıyor (hammadde, tasarım, taşıma,
      kullanım, ömür sonu satırları); normal/anormal/acil koşullar ve **etki edilebilen**
      (dolaylı) boyutlar var; önemlilik **formül** veya filtre ile, elle yazılmamış.
- [ ] Uygunluk değerlendirmesi (9.1.2) uygunluk yükümlülükleri listesinden ayrı bir
      faaliyet olarak sıklık, yöntem ve sonuçla kurulmuş.
- [ ] 8.1 dış kaynaklı proseslerin kontrol türü ve kapsamı tanımlı (`YS-ÇY-PR-10`).
- [ ] 7.4 dış iletişim: mevzuat bildirimleri (atık beyanı, ölçüm sonuçları, kaza
      bildirimi) ve ilgili taraf şikâyetleri kayıt altında (`YS-ÇY-LS-11`).
- [ ] Mevzuat künyelerinde uydurma Resmî Gazete tarih/sayısı yok; teyit edilemeyenler
      `[TEYİT]` etiketli; `14001:2004` atfı **0** (Bloker); 2026 madde numaraları
      teyitsizse etiketli (`references/gecis-2026.md` §2).
- [ ] Çevre izni / ÇED / atık lisansı bilgisi ile ölçek kademesi tutarlı; izin bitiş
      tarihleri `YS-ÇY-LS-05`'te ve uyarı formülü çalışıyor.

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
# [Kuruluş Tam Unvanı] — ISO 14001 [2015 (+Amd 1:2024) | 2026] ÇYS Doküman Seti

- **Üretim tarihi:** YYYY-AA-GG
- **Çevre profili / Ölçek:** [NACE] · Çevre izni [Ek-1 | Ek-2 | Yok] · ÇED [karar] · [mikro | kobi | kurumsal]
- **Önemlilik yöntemi:** [puanlama (eşik 24) | filtre (5 soru)]
- **Sertifika kapsam beyanı:** [proje_profili.json kapsam.metin birebir]
- **Durum:** Taslak set (ölçüm raporları, atık beyanı, uygunluk değerlendirmesi, tatbikat, iç tetkik ve YGG kanıtları olmadan belgelendirmeye hazır değildir)

## 1. Ne üretildi
[Klasör bazında kesin Word ve Excel dosya sayısı + kodlu dosya listesi + kodsuz yol göstericiler]

## 2. Aşama 1 ve Aşama 2 öncesi kuruluşun üretmesi gereken kanıtlar
| Aşama | Faaliyet / Kanıt | İlgili Doküman | Sorumlu Rol | Hedef Termin |
|---|---|---|---|---|
| Aşama 1 | Kapsam, Çevre Politikası, boyut değerlendirmesi ve uygunluk yükümlülükleri listesinin üst yönetim onayı | YS-ÇY-PL-00, YS-ÇY-PL-01, YS-ÇY-LS-01, YS-ÇY-LS-04 | Genel Müdür | [DOLDURULACAK: tarih] |
| Aşama 2 | Uygunluk değerlendirmesi, ölçüm raporları, atık kayıtları, çevresel acil durum tatbikatı, eğitimler, iç tetkik, YGG | YS-ÇY-LS-04, YS-ÇY-PN-03, YS-ÇY-LS-06, YS-ÇY-FR-03, YS-FR-01, YS-FR-02, YS-FR-03 | [ÇYS sorumlusu unvanı] | [DOLDURULACAK: tarih] |

## 3. [DOLDURULACAK] alanlar (tarama.json sayımı)
| Dosya | Adet | Kapatılacak Bilgi |
|---|---|---|

## 4. [TEYİT] etiketli mevzuat künyeleri ve [ÖRNEK] satırlar
- [Dosya bazında [TEYİT] ve [ÖRNEK] sayısı; mevzuat.gov.tr üzerinden teyit edilecek künyeler]
- 2026 hedefleniyorsa teyit bekleyen madde numaraları (`references/gecis-2026.md`)

## 5. Birleştirilen veya üretilmeyen dokümanlar
[Ölçek kademesine göre B-> hedefleri ve tesiste bulunmayan arıtma/emisyon/kimyasal gerekçeleri]

## 6. Kalite kapısı ve görsel kontrol durumu
- Tutarlılık taraması (`tutarlilik_tarama.py --profil`): 0 bloker
- Bağımsız denetim (`kapi.py K4`): [Bekliyor — `kapi.py K4` çıkış kodu `0` sonrası `GEÇTİ (_denetim/DENETIM_SONUCU.json)` olarak güncellenir]
- Görsel PDF kontrolü: [Yapıldı / Yapılamadı — ortamda LibreOffice bulunamadı]
- Hedef sürüm notu: [2015 sertifikası geçiş son tarihi belgelendirme kuruluşundan teyit edilecek]
```
