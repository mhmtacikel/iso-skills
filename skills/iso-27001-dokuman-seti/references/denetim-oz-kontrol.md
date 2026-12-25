# Teslim Öncesi Öz Kontrol ve K4 Hazırlığı

## İçindekiler

- 1. Öz Kontrol ve Bağımsız Denetim İlişkisi
- 2. Kontrol Listesi (A–F)
  - A — Bütünlük
  - B — Tutarlılık
  - C — Denetlenebilirlik
  - D — Biçim ve Görsel Kabuk
  - E — Dürüstlük ve Kayıt Kuralları
  - F — Ölçek ve Firmaya Özgüllük
- 3. Deterministik Tarama ve K4 Kapısı Akışı
- 4. OKUBENI.md Kalıbı

---

## 1. Öz Kontrol ve Bağımsız Denetim İlişkisi

Bu liste, üretim oturumunun seti bağımsız denetime göndermeden önce yapacağı son kontroldür. **Üreten ajan kendi çıktısını onaylayamaz**; teslim için deterministik taramada bloker = `0` olması ve `references/denetci-rehberi.md` uyarınca yürütülen bağımsız denetimden `"GECTI"` kararının alınması zorunludur (`scripts/kapi.py K4`).

**Kesin ayrım:**
- **Deterministik blokerler, Sert Ret maddeleri ve Aşama 1 `"H"` bulguları** `OKUBENI.md`'ye yazılarak geçilemez — kaynaklardan (`.json`/`.md` veya Excel üreteci) kapatılır, yeniden basılır ve kapı tekrar çalıştırılır.
- **Müşterinin kapatacağı gerçek boşluklar** (`[DOLDURULACAK]`), doğrulama bekleyen `[ÖRNEK]` satırları, Aşama 1–2 öncesi üretilecek uygulama kanıtları ve hukuk teyidi bekleyen belgeler `OKUBENI.md` içinde şeffafça, betik sayımlarıyla raporlanır.

---

## 2. Kontrol Listesi (A–F)

### A — Bütünlük

- [ ] Standardın zorunlu kıldığı 15 dokümante bilgi kaleminin tamamı (`references/madde-4-10.md`) üretilen bir dosyaya karşılık geliyor.
- [ ] `00_HAFIZA/proje_profili.json` içindeki `dokumanlar` listesi, klasördeki kodlu dosyalar ve `YS-FR-05` Doküman Ana Listesi birebir örtüşüyor.
- [ ] Amd 1:2024 iklim değişikliği değerlendirmesi 4.1 bağlam ve 4.2 ilgili taraf kayıtlarında gerekçeli yer alıyor.
- [ ] `07_Denetim_Hazirlik` yol göstericileri kodsuz üretildi (Excel için `YSKayit(..., kod="Yol Gösterici")`, Word için `Kimlik(..., tur="yol_gosterici")`) ve `YS-FR-05` içine alınmadı (listenin not alanında açıklandı).
- [ ] `OKUBENI.md` set kökünde ve dosya/etiket sayımları tarama çıktısıyla birebir uyumlu.

### B — Tutarlılık

- [ ] Onaylı `kapsam.metin` `YS-BG-PL-00`, `YS-EK-01`, `YS-BG-PL-01` ve `YS-BG-LS-02` içinde **kelimesi kelimesine aynı**.
- [ ] Kuruluş unvanı ve onaylı rol unvanları `proje_profili.json` ile birebir aynı (eş anlamlı varyant, sabit kodlanmış eski unvan veya kişi adı yok).
- [ ] Çapraz referans verilen tüm `YS-` / `YS-BG-` kodları sette mevcut (mikro kademede birleştirilmemiş eski koda atıf yok).
- [ ] Tarihler (kapak, revizyon geçmişi, onay bloğu) ve süreç sıklıkları set genelinde çelişmiyor.

### C — Denetlenebilirlik

- [ ] Her prosedürde sorumlu **rol**, sayısal ölçütler (`olcutler` — 9.1 zinciri), kayıtlar ve saklama süreleri (`kayitlar` — 7.5.3) tanımlı.
- [ ] Risk envanteri (`YS-BG-FR-03`) → 93 kontrollü Uygulanabilirlik Bildirgesi (`YS-BG-LS-02`) → prosedür/kayıt zinciri kapalı; jenerik "standart gereği" gerekçesi yok.
- [ ] Madde 4–10'dan hariç tutma yok; varsa Ek A hariç tutmaları kullanıcı onaylı, operasyonel gerekçeli ve telafi kontrollü.
- [ ] 8 yasak ölçülemez ifade (`references/kaynak-yazimi.md` §4) sıfır; tüm hedefler ve eşikler sayısal.

### D — Biçim ve Görsel Kabuk

- [ ] Her anlatı dokümanı `references/ideal-sablon.md` §3 ve `scripts/iskeletler.json` profiline uygun (`PL` tek sayfa, `EK`/`PR`/`PN` kapaklı, `TL`/`FR` saha).
- [ ] Logo dosyası (`PNG`/`JPEG`) veya onaylı logosuz antet doğru basılmış; kurumsal şablon verildiyse seçilen mod (`karma`/`birebir`) korunmuş.
- [ ] Türkçe büyük harf (K1) ve Türkçe terim (K3 — İngilizce kısaltma yalnız `Tanımlar` tablosunda) eksiksiz; `assets/annex_a_93.json` kaynaklı İngilizce kısaltmalar temizlenmiş.
- [ ] Excel dosyalarında Bilgi sayfası, donmuş bölme, açılır listeler ve hatasız canlı formüller çalışıyor (`#REF!` / kırık sayfa atfı yok).
- [ ] LibreOffice (`soffice`) mevcutsa PDF görsel kontrolü yapıldı; ortamda yoksa `OKUBENI.md` ve teslim özetinde açıkça yazıldı.

### E — Dürüstlük ve Kayıt Kuralları

- [ ] İşlem kayıt formları (DÖF, iç tetkik, YGG, olay, eğitim katılım) boş ama firmaya göre kurgulanmış; gerçekleşmemiş faaliyet dolu, imzalı veya geçmiş tarihli değil.
- [ ] Gösterim amaçlı örnek satırlar en fazla 1–2 adet ve açık `[ÖRNEK]` etiketli.
- [ ] Kapatılmamış `[TEYİT GEREKLİ]` etiketi **0**; kişisel veri kalıbı (TCKN, IBAN, GSM) ve kişi adı **0**.
- [ ] Müşteriden beklenen boşluklar içi boş genel kalıplarla gizlenmemiş; açıklamalı `[DOLDURULACAK]` etiketiyle görünür ve `OKUBENI.md`'de dosya bazında listeli.

### F — Ölçek ve Firmaya Özgüllük

- [ ] Üretilen dosya sayısı `hafiza.py olcek` kademesi (`mikro` / `kobi` / `kurumsal`) ve onaylanan K2 planıyla birebir uyumlu.
- [ ] Her `##` bölümünde profildeki somut rol, sistem, lokasyon veya kısa ad operasyonel bağlamda geçiyor (`17 Jenerik bolum` uyarıları incelenip giderildi).
- [ ] Kuruluşta bulunmayan birim/kurul/yazılım (ör. 18 kişilik firmada 7/24 SOC) yazılmamış; küçük ekipteki görevler ayrılığı çakışması Telafi Edici Kontrol Tablosu ile tanımlı.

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
# [Kuruluş Tam Unvanı] — ISO/IEC 27001:2022 (BGYS) Doküman Seti

- **Üretim tarihi:** YYYY-AA-GG
- **Ölçek kademesi:** [mikro | kobi | kurumsal]
- **Sertifika kapsam beyanı:** [proje_profili.json kapsam.metin birebir]
- **Durum:** Taslak set (belgelendirmeye hazır değildir; aşağıdaki uygulama kanıtları ve boşluklar tamamlanmalıdır)

## 1. Ne üretildi
[Klasör bazında kesin Word ve Excel dosya sayısı + kodlu dosya listesi + kodsuz yol göstericiler]

## 2. Aşama 1 ve Aşama 2 öncesi firmanın üretmesi gereken uygulama kanıtları
| Aşama | Faaliyet / Kanıt | İlgili Doküman | Sorumlu Rol | Hedef Termin |
|---|---|---|---|---|
| Aşama 1 | Kapsam, politika ve risk kriterlerinin üst yönetim onayı | YS-BG-PL-00, YS-BG-PL-01, YS-PR-01 | Genel Müdür | [DOLDURULACAK: tarih] |
| Aşama 2 | Gerçek risk/varlık kaydı, iç tetkik, YGG, farkındalık ve işletim kanıtları (en az 3 ay) | YS-BG-FR-03, YS-BG-LS-02, YS-FR-02, YS-FR-03 | Bilgi Güvenliği Sorumlusu | [DOLDURULACAK: tarih] |

## 3. [DOLDURULACAK] alanlar (tarama.json sayımı)
| Dosya | Adet | Kapatılacak Bilgi |
|---|---|---|

## 4. Doğrulanması gereken [ÖRNEK] satırlar ve hukuk teyidi
- [ÖRNEK etiketli satırların dosya bazında listesi]
- Hukuk teyidi bekleyenler: YS-BG-FR-09 (Gizlilik Taahhütnamesi), YS-BG-LS-03 (Yasal Yükümlülükler Matrisi) vb.

## 5. Birleştirilen veya üretilmeyen dokümanlar
[Ölçek kademesine göre B-> hedefleri ve kapsam dışı faaliyet gerekçeleri]

## 6. Kalite kapısı ve görsel kontrol durumu
- Tutarlılık taraması (`tutarlilik_tarama.py --profil`): 0 bloker
- Bağımsız denetim (`kapi.py K4`): [Bekliyor — Adım 4.4'te `kapi.py K4` çıkış kodu `0` sonrası `GEÇTİ (_denetim/DENETIM_SONUCU.json)` olarak güncellenir]
- Görsel PDF kontrolü: [Yapıldı / Yapılamadı — ortamda LibreOffice bulunamadı]
```
