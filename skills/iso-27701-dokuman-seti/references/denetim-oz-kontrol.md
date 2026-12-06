# Teslim Öncesi Öz Kontrol ve K4 Hazırlığı

## İçindekiler

- 1. Öz Kontrol ve Bağımsız Denetim İlişkisi
- 2. Kontrol Listesi (A–G)
  - A — Bütünlük
  - B — Tutarlılık
  - C — Denetlenebilirlik
  - D — Biçim ve Görsel Kabuk
  - E — Dürüstlük ve Kayıt Kuralları
  - F — Ölçek ve Firmaya Özgüllük
  - G — 27701 ve KVKK Zincir Kontrolleri
- 3. Deterministik Tarama ve K4 Kapısı Akışı
- 4. OKUBENI.md Kalıbı

---

## 1. Öz Kontrol ve Bağımsız Denetim İlişkisi

Bu liste, üretim oturumunun seti bağımsız denetime göndermeden önce yapacağı son kontroldür. **Üreten ajan kendi çıktısını onaylayamaz**; teslim için deterministik taramada bloker = `0` olması ve `references/denetci-rehberi.md` uyarınca yürütülen bağımsız denetimden `"GECTI"` kararının alınması zorunludur (`scripts/kapi.py K4`).

**Kesin ayrım:**
- **Deterministik blokerler, Sert Ret maddeleri ve Aşama 1 `"H"` bulguları** `OKUBENI.md`'ye yazılarak geçilemez — kaynaklardan (`.json`/`.md` veya Excel üreteci) kapatılır, yeniden basılır ve kapı tekrar çalıştırılır.
- **Müşterinin kapatacağı gerçek boşluklar** (`[DOLDURULACAK]`), doğrulama bekleyen `[ÖRNEK]` satırları, Aşama 1–2 öncesi üretilecek uygulama kanıtları ve hukuk teyidi bekleyen belgeler `OKUBENI.md` içinde şeffafça, betik sayımlarıyla raporlanır.

---

## 2. Kontrol Listesi (A–G)

### A — Bütünlük

- [ ] Seçilen sürümün (`references/surum-2019.md` veya `references/surum-2025.md`) zorunlu kıldığı tüm dokümante bilgi kalemleri üretilen bir dosyaya karşılık geliyor.
- [ ] `00_HAFIZA/proje_profili.json` içindeki `dokumanlar` listesi, klasördeki kodlu dosyalar ve `YS-FR-05` Doküman Ana Listesi birebir örtüşüyor.
- [ ] `07_Denetim_Hazirlik` yol göstericileri (`Envanter Zincir Kontrolu.xlsx`, `Kontrol-Kanıt Matrisi.xlsx`, `Öz Değerlendirme.xlsx`, varsa boşluk raporu / revizyon rehberleri) kodsuz üretildi (Excel için `YSKayit(..., kod="Yol Gösterici")`, Word için `Kimlik(..., tur="yol_gosterici")`) ve `YS-FR-05` içine alınmadı (listenin not alanında açıklandı).
- [ ] `OKUBENI.md` set kökünde ve dosya/etiket sayımları `00_HAFIZA/tarama.json` çıktısıyla birebir uyumlu.

### B — Tutarlılık

- [ ] Onaylı `kapsam.metin` `KVYS-PL-00`, `YS-EK-01`, `KVYS-PL-01` ve Uygulanabilirlik Bildirgesi içinde **kelimesi kelimesine aynı**.
- [ ] Seçilen sürümün (2019 vs 2025) kontrol numaralandırması tüm sette tutarlı; iki sürümün numaraları (`A.7.x` vs `A.1.x`) karıştırılmamış (`references/kontroller.md`).
- [ ] Kuruluş unvanı ve onaylı rol unvanları `proje_profili.json` ile birebir aynı (eş anlamlı varyant, sabit kodlanmış eski unvan veya kişi adı yok).
- [ ] Çapraz referans verilen tüm `YS-` / `KVYS-` kodları sette mevcut; tarihler ve süreç sıklıkları çelişmiyor.

### C — Denetlenebilirlik

- [ ] Her prosedürde sorumlu **rol**, sayısal ölçütler (`olcutler` — 9.1 zinciri), kayıtlar ve saklama süreleri (`kayitlar` — 7.5.3) tanımlı.
- [ ] Yönetim sistemi maddelerinden (2019 Madde 5–8 / 2025 Madde 4–10) hariç tutma yok; rol gereği veya operasyonel gerekçeyle uygulanmayan Ek A/B kontrolleri silinmemiş, kullanıcı onaylı gerekçeyle `"H"` işaretli.
- [ ] 8 yasak ölçülemez ifade (`references/kaynak-yazimi.md` §4) sıfır; tüm hedefler ve eşikler sayısal.

### D — Biçim ve Görsel Kabuk

- [ ] Her anlatı dokümanı `references/ideal-sablon.md` §3 ve `scripts/iskeletler.json` profiline uygun (`PL` tek sayfa, `EK`/`PR`/`PN` kapaklı, `TL`/`FR` saha).
- [ ] Logo dosyası (`PNG`/`JPEG`) veya onaylı logosuz antet doğru basılmış; kurumsal şablon verildiyse seçilen mod (`karma`/`birebir`) korunmuş.
- [ ] Türkçe büyük harf (K1) ve Türkçe terim (K3 — DPIA, PII, SoA gibi kısaltmalar yerine Türkçe karşılıkları; İngilizce karşılık yalnız `Tanımlar` tablosunda) eksiksiz.
- [ ] Excel dosyalarında Bilgi sayfası, donmuş bölme, açılır listeler ve hatasız canlı formüller çalışıyor (`#REF!` / `#N/A` yok).
- [ ] LibreOffice (`soffice`) mevcutsa PDF görsel kontrolü yapıldı; ortamda yoksa `OKUBENI.md` ve teslim özetinde açıkça yazıldı.

### E — Dürüstlük ve Kayıt Kuralları

- [ ] İşlem kayıt formları (ilgili kişi başvurusu, veri ihlali, imzalı rıza, DÖF, iç tetkik, YGG, eğitim katılım) boş ama firmaya göre kurgulanmış; gerçekleşmemiş faaliyet dolu, imzalı veya geçmiş tarihli değil.
- [ ] Gösterim amaçlı örnek satırlar en fazla 1–2 adet ve açık `[ÖRNEK]` etiketli.
- [ ] Kapatılmamış `[TEYİT GEREKLİ]` etiketi **0**; gerçek kişisel veri kalıbı (TCKN, IBAN, GSM) ve kişi adı **0**.
- [ ] Müşteriden beklenen boşluklar içi boş genel kalıplarla gizlenmemiş; açıklamalı `[DOLDURULACAK]` etiketiyle görünür ve `OKUBENI.md`'de dosya bazında listeli.

### F — Ölçek ve Firmaya Özgüllük

- [ ] Üretilen dosya sayısı `hafiza.py olcek` kademesi (`mikro` / `kobi` / `kurumsal`) ve onaylanan K2 planıyla birebir uyumlu.
- [ ] Her `##` bölümünde profildeki somut rol, sistem, lokasyon veya kısa ad operasyonel bağlamda geçiyor (`17 Jenerik bolum` uyarıları incelenip giderildi).
- [ ] Kuruluşta bulunmayan birim/kurul/yazılım yazılmamış; küçük ekipteki görevler ayrılığı çakışması Telafi Edici Kontrol Tablosu ile tanımlı.

### G — 27701 ve KVKK Zincir Kontrolleri

- [ ] `KVYS-LS-01` Kişisel Veri İşleme Envanteri VERBİS alan yapısına hizalı ve her işleme faaliyeti için **tekil** veri sorumlusu/işleyen rolü, KVKK m.5/m.6 hukuki sebebi, dayanaklı saklama süresi (kesinleşmemişlerde `[Hukuk Müşavirliğince teyit edilecek]`) ve aydınlatma referansı bağlı.
- [ ] Aydınlatma metni (KVKK m.10) ile açık rıza (KVKK m.5/1) ayrı belge ve ayrı kayıt olarak kurgulanmış; tek kutucukta birleştirilmemiş.
- [ ] Risk değerlendirmesi **hem kuruluşa hem ilgili kişiye** yönelik riski ayrı değerlendiriyor; ilgili kişiler ve Kurum ilgili taraf listesinde yer alıyor.
- [ ] Gizlilik Etki Değerlendirmesi tetikleyici eşiği somut kriterlerle yazılı (özel nitelikli veri, büyük ölçekli işleme, sistematik izleme, otomatik karar, yeni teknoloji, çocuk verisi).
- [ ] Veri ihlali prosedüründe KVKK m.12/5 72 saatlik **saat bazlı** akış, karar verici ve yedek karar verici tanımlı; yurt dışı aktarım (KVKK m.9/7499) dayanağı veya tarihli beyan + önleyici akış mevcut.
- [ ] 2019 sürümünde KVYS kapsamı BGYS kapsamı içinde/eşit ve 27002:2013→2022 eşlemesi (gerekiyorsa) mevcut; 2025'te 27001 varsa A.3 kontrolleri BGYS'ye atıfla bağlı; 42001 kesişiminde iki etki değerlendirmesi ayrı tutulmuş.

---

## 3. Deterministik Tarama ve K4 Kapısı Akışı

Elle sayım veya geçici `grep` komutları yerine standart v3 kapı zincirini çalıştır:

```bash
# 1) Deterministik tutarlılık taraması (bloker = 0 olana kadar yinele; sözlük kuralı silme)
python scripts/tutarlilik_tarama.py <set_klasoru> --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --json <proje_klasoru>/00_HAFIZA/tarama.json --md <proje_klasoru>/00_HAFIZA/tarama.md

# 2) Bağımsız denetim paketini hazırla (references/denetci-rehberi.md akışını izle)
python scripts/denetim_paketi.py hazirla <set_klasoru> --profil <proje_klasoru>/00_HAFIZA/proje_profili.json

# 3) Bağımsız denetçi _denetim/DENETIM_SONUCU.json yazdıktan sonra K4 teslim kapısı
python scripts/kapi.py K4 --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --set <set_klasoru>
```

Bağımsız denetim 2 aşamalı ikili yöntem, 7 Sert Ret ve 15 Kabul Kriteri ayrıntıları için `references/denetci-rehberi.md`, alt ajansız ortamda ayrı oturum yedek yolu için `references/calisma-ortami.md` §2 dosyasına bak.

---

## 4. OKUBENI.md Kalıbı

`OKUBENI.md` içindeki tüm dosya ve etiket sayımları tahminle değil `00_HAFIZA/tarama.json` ve gerçek klasör dökümüyle birebir üretilir:

```markdown
# [Kuruluş Tam Unvanı] — ISO/IEC 27701:[2019|2025] (KVYS) Doküman Seti

- **Üretim tarihi:** YYYY-AA-GG
- **Hedef sürüm ve rol:** ISO/IEC 27701:[2019|2025] · [Veri Sorumlusu | Veri İşleyen | Her İkisi]
- **Ölçek kademesi:** [mikro | kobi | kurumsal]
- **Sertifika kapsam beyanı:** [proje_profili.json kapsam.metin birebir]
- **Durum:** Taslak set (belgelendirmeye hazır değildir; aşağıdaki uygulama kanıtları, hukuk teyitleri ve boşluklar tamamlanmalıdır)

## 1. Ne üretildi
[Klasör bazında kesin Word ve Excel dosya sayısı + kodlu dosya listesi + kodsuz yol göstericiler]

## 2. Aşama 1 ve Aşama 2 öncesi firmanın üretmesi gereken uygulama kanıtları
| Aşama | Faaliyet / Kanıt | İlgili Doküman | Sorumlu Rol | Hedef Termin |
|---|---|---|---|---|
| Aşama 1 | Kapsam, politika ve irtibat kişisi/komite atamalarının üst yönetim onayı | KVYS-PL-00, KVYS-PL-01, YS-LS-02 | Genel Müdür | [DOLDURULACAK: tarih] |
| Aşama 2 | Gerçek veri işleme envanteri, VERBİS uyumu, risk/etki kaydı, iç tetkik, YGG, farkındalık kayıtları | KVYS-LS-01, KVYS-FR-05, YS-FR-02, YS-FR-03 | KVYS Sorumlusu | [DOLDURULACAK: tarih] |

## 3. [DOLDURULACAK] alanlar (tarama.json sayımı)
| Dosya | Adet | Kapatılacak Bilgi |
|---|---|---|

## 4. Doğrulanması gereken [ÖRNEK] satırlar ve hukuk teyidi
- [ÖRNEK etiketli satırların dosya bazında listesi]
- Hukuk teyidi bekleyenler: saklama süreleri/dayanakları, aydınlatma/açık rıza metinleri, yurt dışı aktarım dayanakları ve alt yüklenici veri işleme hükümleri.

## 5. Birleştirilen veya üretilmeyen dokümanlar
[Ölçek kademesine göre B-> hedefleri, rol gereği hariç tutulan Ek A/B kontrolleri ve revizyon rehberine bırakılan mevcut dokümanlar]

## 6. Kalite kapısı ve görsel kontrol durumu
- Tutarlılık taraması (`tutarlilik_tarama.py --profil`): 0 bloker
- Bağımsız denetim (`kapi.py K4`): [Bekliyor — Adım 4.4'te `kapi.py K4` çıkış kodu `0` sonrası `GEÇTİ (_denetim/DENETIM_SONUCU.json)` olarak güncellenir]
- Görsel PDF kontrolü: [Yapıldı / Yapılamadı — ortamda LibreOffice bulunamadı]
```
