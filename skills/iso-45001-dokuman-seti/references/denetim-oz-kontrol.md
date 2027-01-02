# Teslim Öncesi Öz Kontrol ve K4 Hazırlığı (İSGYS)

## İçindekiler

- 1. Öz Kontrol ve Bağımsız Denetim İlişkisi
- 2. Kontrol Listesi (A–G)
  - A — Bütünlük
  - B — Tutarlılık
  - C — Denetlenebilirlik
  - D — Biçim ve Görsel Kabuk
  - E — Dürüstlük ve Kayıt Kuralları
  - F — Ölçek ve Firmaya Özgüllük
  - G — İSGYS ve 6331'e Özgü Kontroller
- 3. Deterministik Tarama ve K4 Kapısı Akışı
- 4. OKUBENI.md Kalıbı

---

## 1. Öz Kontrol ve Bağımsız Denetim İlişkisi

Bu liste, üretim oturumunun seti bağımsız denetime göndermeden önce yapacağı son kontroldür. **Üreten ajan kendi çıktısını onaylayamaz**; teslim için deterministik taramada bloker = `0` olması ve `references/denetci-rehberi.md` uyarınca yürütülen bağımsız denetimden `"GECTI"` kararının alınması zorunludur (`scripts/kapi.py K4`).

**Kesin ayrım:**
- **Deterministik blokerler, Sert Ret maddeleri ve Aşama 1 `"H"` bulguları** `OKUBENI.md`'ye yazılarak geçilemez — kaynaklardan kapatılır, yeniden basılır ve kapı tekrar çalıştırılır.
- **Müşterinin kapatacağı gerçek boşluklar** (`[DOLDURULACAK]`), doğrulama bekleyen `[ÖRNEK]` satırları, Aşama 1–2 öncesi sahada üretilecek kanıtlar (imzalı RD, eğitim, tatbikat, periyodik kontrol) ve ortak prosedür karar maddeleri `OKUBENI.md` içinde şeffafça, betik sayımlarıyla raporlanır.

---

## 2. Kontrol Listesi (A–G)

### A — Bütünlük

- [ ] ISO 45001:2018 (+Amd 1:2024) ve 6331 sayılı Kanun'un zorunlu kıldığı tüm dokümante bilgi kalemleri (`references/madde-4-10.md`, `references/mevzuat-kesisimi.md`) sette karşılık buluyor.
- [ ] `00_HAFIZA/proje_profili.json` (`dokumanlar`), klasördeki kodlu dosyalar ve `YS-FR-05` Doküman Ana Listesi birebir örtüşüyor.
- [ ] Amd 1:2024 iklim değişikliği değerlendirmesi 4.1 bağlam ve 4.2 ilgili taraf kayıtlarında gerekçeli yer alıyor.
- [ ] `07_Denetim_Hazirlik` yol göstericileri kodsuz üretildi (Excel için `YSKayit(..., kod="Yol Gösterici")`, Word için `Kimlik(..., tur="yol_gosterici")`) ve `YS-FR-05` içine alınmadı.
- [ ] `OKUBENI.md` set kökünde ve dosya/etiket sayımları tarama çıktısıyla birebir uyumlu.

### B — Tutarlılık

- [ ] Onaylı `kapsam.metin` `YS-İG-PL-00` (veya mikro'da `YS-EK-01`), `YS-EK-01` ve `YS-İG-PL-01` içinde **kelimesi kelimesine aynı**.
- [ ] Kuruluş unvanı ve onaylı rol unvanları (`İş Güvenliği Uzmanı`, `İşyeri Hekimi`, `Çalışan Temsilcisi`, `Destek Elemanı` vb.) `proje_profili.json` ile birebir aynı.
- [ ] Çapraz referans verilen tüm `YS-` / `YS-İG-` kodları sette mevcut; tarihler ve tehlike sınıfına bağlı periyotlar (RD yenileme 6/4/2 yıl, kurul sıklığı, muayene/eğitim) set genelinde çelişmiyor.

### C — Denetlenebilirlik

- [ ] Her prosedürde sorumlu **rol**, sayısal ölçütler (`olcutler` — 9.1), kayıtlar ve saklama süreleri (`kayitlar` — 7.5.3) tanımlı.
- [ ] RD (`YS-İG-LS-01`) → talimatlar, KKD matrisi (`YS-İG-LS-05`), iş izni (`YS-İG-PR-08`), eğitim (`YS-FR-01`) ve acil durum (`YS-İG-PN-01`) zinciri kapalı.
- [ ] 8 yasak ölçülemez ifade (`references/kaynak-yazimi.md` §4) sıfır; tüm eşik ve süreler sayısal.

### D — Biçim ve Görsel Kabuk

- [ ] Her anlatı dokümanı `references/ideal-sablon.md` §3 ve `scripts/iskeletler.json` profiline uygun (`YS-İG-PL-01` 1 sayfa `tek_sayfa`, `EK`/`PR`/`PN` `kapakli`, talimat `TL` `talimat`, saha formları `FR` `saha`).
- [ ] Logo dosyası (`PNG`/`JPEG`) veya onaylı logosuz antet doğru basılmış; kurumsal şablon modu (`karma`/`birebir`) korunmuş.
- [ ] Türkçe büyük harf (K1) ve Türkçe terim (K3: Kilitleme ve Etiketleme, KKD, ramak kala, Güvenlik Bilgi Formu, patlayıcı ortam; İngilizcesi yalnız `Tanımlar` tablosunda) eksiksiz.
- [ ] Excel dosyalarında Bilgi sayfası, donmuş bölme, açılır listeler ve hatasız canlı formüller (risk seviyesi, KSO/KAO, periyodik kontrol, eğitim son tarihi, yüklenici puanı) çalışıyor (`#REF!`/`#VALUE!` yok).
- [ ] LibreOffice (`soffice`) mevcutsa PDF görsel kontrolü yapıldı; yoksa `OKUBENI.md` ve teslim özetinde açıkça yazıldı.

### E — Dürüstlük ve Kayıt Kuralları

- [ ] İşlem kayıt formları (kaza/olay, eğitim katılımı, tatbikat, iş izni, DÖF, iç tetkik, YGG) boş ama işyerine kurgulanmış; gerçekleşmemiş faaliyet dolu/imzalı/geçmiş tarihli değil.
- [ ] Gösterim satırları en fazla 1–2 adet ve açık `[ÖRNEK]` etiketli; kapatılmamış `[TEYİT GEREKLİ]` **0**.
- [ ] Kişisel veri kalıbı (TCKN, IBAN, GSM), kişi adı ve sağlık verisi/tıbbi tanı (KVKK m.6) hiçbir form veya analiz çıktısında **0**.

### F — Ölçek ve Firmaya Özgüllük

- [ ] Üretilen dosya sayısı `hafiza.py olcek` kademesi (`Çok Tehlikeli` = `kurumsal`) ve onaylanan K2 planıyla birebir uyumlu; işyerinde bulunmayan tehlikeler için gereksiz talimat üretilmemiş.
- [ ] Her `##` bölümünde profildeki somut rol, ekipman/sistem, lokasyon veya kısa ad operasyonel bağlamda geçiyor (`17 Jenerik bolum` uyarıları giderildi).

### G — İSGYS ve 6331'e Özgü Kontroller

- [ ] Politika (`YS-İG-PL-01`) 5.2'nin dört taahhüdünü içeriyor: güvenli ve sağlıklı çalışma koşulları, yasal şartlara uyum, tehlikeleri ortadan kaldırma ve riskleri azaltma, **çalışanlarla danışma ve katılım** — ve hedefler için çerçeve.
- [ ] 5.4 için ayrı süreç (`YS-İG-PR-05`) var; yönetici olmayan çalışanların danışıldığı/katıldığı konular (5.4 d–e) tek tek kanal + kayıtla eşlenmiş; "İSG Kurulu = 5.4" eşitlemesi yapılmamış.
- [ ] Risk değerlendirme kaydında (`YS-İG-LS-01`) risk seviyesi **formül**, kontrol hiyerarşisi sütunu dolu, KKD tek önlem olan satırlar gerekçeli; rutin dışı işler, yükleniciler, ziyaretçiler, özel politika grupları, insan faktörleri, psikososyal riskler ve iklim kaynaklı tehlikeler (Amd 1:2024) temsil ediliyor.
- [ ] 8.1.3 değişiklik yönetimi ve 8.1.4 yüklenici/dış kaynak süreçleri eksiksiz (yalnız makine devreye alma veya ceza şartnamesi değil).
- [ ] Yasal şartlar listesinde (`YS-İG-LS-04`) mülga tüzük veya uydurma Resmî Gazete künyesi yok; 2 Nisan 2026 tarihli yeni eğitim yönetmeliği (33212) işlenmiş; SGK kaza bildirimi (3 iş günü) ve olay incelemesine çalışan katılımı (5.4 e) yazılı.
- [ ] OHSAS 18001 mirası (`OHSAS 18001` Bloker 11, `"önleyici faaliyet"`, zorunlu `"yönetim temsilcisi"`) tamamen temizlenmiş.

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

Bağımsız denetim yöntemi için `references/denetci-rehberi.md`, alt ajansız ortam yedek yolu için `references/calisma-ortami.md` §2 dosyasına bak.

---

## 4. OKUBENI.md Kalıbı

```markdown
# [Kuruluş Tam Unvanı] — ISO 45001:2018 (+Amd 1:2024) İSGYS Doküman Seti

- **Üretim tarihi:** YYYY-AA-GG
- **Tehlike sınıfı / Ölçek:** [NACE + Tehlike Sınıfı] · [mikro | kobi | kurumsal]
- **Sertifika kapsam beyanı:** [proje_profili.json kapsam.metin birebir]
- **Durum:** Taslak set (sahada onaylı RD, eğitim, tatbikat ve periyodik kontrol kanıtları olmadan belgelendirmeye hazır değildir)

## 1. Ne üretildi
[Klasör bazında kesin Word ve Excel dosya sayısı + kodlu dosya listesi + kodsuz yol göstericiler]

## 2. Aşama 1 ve Aşama 2 öncesi işyerinin üretmesi gereken uygulama kanıtları
| Aşama | Faaliyet / Kanıt | İlgili Doküman | Sorumlu Rol | Hedef Termin |
|---|---|---|---|---|
| Aşama 1 | Kapsam, İSG Politikası ve RD yönteminin üst yönetim onayı, çalışan temsilcisi/destek elemanı atamaları | YS-İG-PL-01, YS-İG-PR-03, YS-İG-FR-17 | Genel Müdür | [DOLDURULACAK: tarih] |
| Aşama 2 | RD ekip imzaları, temel İSG eğitimleri, acil durum tatbikatı, iş ekipmanı periyodik kontrolleri, iç tetkik, YGG | YS-İG-LS-01, YS-İG-FR-05, YS-İG-FR-08, YS-İG-PN-04, YS-FR-02, YS-FR-03 | İş Güvenliği Uzmanı | [DOLDURULACAK: tarih] |

## 3. [DOLDURULACAK] alanlar (tarama.json sayımı)
| Dosya | Adet | Kapatılacak Bilgi |
|---|---|---|

## 4. Doğrulanması gereken [ÖRNEK] satırlar ve karar maddeleri
- [ÖRNEK etiketli satırların dosya bazında listesi]
- Tahliye krokisi (`YS-İG-PN-01`), makine listesi (`YS-İG-TL-201`, `-202`, …), mevcut ortak prosedür birleştirme kararları (varsa)

## 5. Birleştirilen veya üretilmeyen dokümanlar
[Ölçek kademesine göre B-> hedefleri ve işyerinde bulunmayan tehlike/talimat gerekçeleri]

## 6. Kalite kapısı ve görsel kontrol durumu
- Tutarlılık taraması (`tutarlilik_tarama.py --profil`): 0 bloker
- Bağımsız denetim (`kapi.py K4`): [Bekliyor — Adım 4.4'te `kapi.py K4` çıkış kodu `0` sonrası `GEÇTİ (_denetim/DENETIM_SONUCU.json)` olarak güncellenir]
- Görsel PDF kontrolü: [Yapıldı / Yapılamadı — ortamda LibreOffice bulunamadı]
```
