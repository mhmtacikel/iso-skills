# Teslim Öncesi Öz Kontrol ve K4 Hazırlığı (İSYS)

## İçindekiler

- 1. Öz Kontrol ve Bağımsız Denetim İlişkisi
- 2. Kontrol Listesi (A–G)
  - A — Bütünlük
  - B — Tutarlılık
  - C — Denetlenebilirlik ve BIA Zinciri
  - D — Biçim ve Görsel Kabuk
  - E — Dürüstlük ve Kayıt Kuralları
  - F — Ölçek ve Firmaya Özgüllük
  - G — 22301'e Özgü Kontroller
- 3. Deterministik Tarama ve K4 Kapısı Akışı
- 4. OKUBENI.md Kalıbı

---

## 1. Öz Kontrol ve Bağımsız Denetim İlişkisi

Bu liste, üretim oturumunun seti bağımsız denetime göndermeden önce yapacağı son kontroldür. **Üreten ajan kendi çıktısını onaylayamaz**; teslim için deterministik taramada bloker = `0` olması ve `references/denetci-rehberi.md` uyarınca yürütülen bağımsız denetimden `"GECTI"` kararının alınması zorunludur (`scripts/kapi.py K4`).

**Kesin ayrım:**
- **Deterministik blokerler, Sert Ret maddeleri ve Aşama 1 `"H"` bulguları** `OKUBENI.md`'ye yazılarak geçilemez — kaynaklardan kapatılır, yeniden basılır ve kapı tekrar çalıştırılır.
- **Müşterinin kapatacağı gerçek boşluklar** (`[DOLDURULACAK]`), doğrulama bekleyen `[ÖRNEK]` satırları ve Aşama 1–2 öncesi yürütülecek gerçek tatbikat / işletim kanıtları `OKUBENI.md` içinde şeffafça, betik sayımlarıyla raporlanır.

---

## 2. Kontrol Listesi (A–G)

### A — Bütünlük

- [ ] ISO 22301:2019'un zorunlu kıldığı tüm dokümante bilgi kalemleri (`references/madde-4-10.md`, `references/bia-ve-strateji.md`) sette karşılık buluyor.
- [ ] `00_HAFIZA/proje_profili.json` (`dokumanlar`), klasördeki kodlu dosyalar ve `YS-FR-05` Doküman Ana Listesi birebir örtüşüyor.
- [ ] Amd 1:2024 iklim değişikliği değerlendirmesi 4.1 bağlam ve 4.2 ilgili taraf kayıtlarında gerekçeli yer alıyor.
- [ ] `07_Denetim_Hazirlik` yol göstericileri kodsuz üretildi (Excel için `YSKayit(..., kod="Yol Gösterici")`, Word için `Kimlik(..., tur="yol_gosterici")`) ve `YS-FR-05` içine alınmadı.
- [ ] `OKUBENI.md` set kökünde ve dosya/etiket sayımları tarama çıktısıyla birebir uyumlu.

### B — Tutarlılık

- [ ] Onaylı `kapsam.metin` `YS-İS-PL-00`, `YS-EK-01` ve `YS-İS-PL-01` içinde **kelimesi kelimesine aynı**.
- [ ] Kuruluş unvanı ve onaylı rol unvanları `proje_profili.json` ile birebir aynı (eş anlamlı varyant veya kişi adı yok).
- [ ] Çapraz referans verilen tüm `YS-` / `YS-İS-` kodları sette mevcut (`YS-İS-` vs `ISYS-` dosya adı sapması yok); tarihler ve tatbikat/gözden geçirme sıklıkları çelişmiyor.

### C — Denetlenebilirlik ve BIA Zinciri

- [ ] Her prosedürde sorumlu **rol**, sayısal ölçütler (`olcutler` — 9.1), kayıtlar ve saklama süreleri (`kayitlar` — 7.5.3) tanımlı.
- [ ] Süreklilik zinciri kapalı: İş Etki Analizi (`YS-İS-FR-02`) → kurtarma hedefleri → strateji (`YS-İS-FR-05`) → kaynaklar (`YS-İS-FR-06`) → plan (`YS-İS-PN-03`) → tatbikat (`YS-İS-PN-04`).
- [ ] 8 yasak ölçülemez ifade (`references/kaynak-yazimi.md` §4) sıfır; tüm eşik ve süreler sayısal.

### D — Biçim ve Görsel Kabuk

- [ ] Her anlatı dokümanı `references/ideal-sablon.md` §3 ve `scripts/iskeletler.json` profiline uygun (`PL` tek sayfa, `EK`/`PR`/`PN` kapaklı, `TL` talimat, `FR` saha).
- [ ] Logo dosyası (`PNG`/`JPEG`) veya onaylı logosuz antet doğru basılmış; kurumsal şablon modu (`karma`/`birebir`) korunmuş.
- [ ] Türkçe büyük harf (K1) ve Türkçe terim (K3 — İngilizce kısaltma yalnız `Tanımlar` tablosunda) eksiksiz.
- [ ] Excel dosyalarında Bilgi sayfası, donmuş bölme, açılır listeler ve hatasız canlı formüller (`RTO < MTPD` kontrolü dahil) çalışıyor.
- [ ] LibreOffice (`soffice`) mevcutsa PDF görsel kontrolü yapıldı; yoksa `OKUBENI.md` ve teslim özetinde açıkça yazıldı.

### E — Dürüstlük ve Kayıt Kuralları

- [ ] İşlem kayıt formları (tatbikat raporu, olay kaydı, DÖF, iç tetkik, YGG) boş ama kuruluşa kurgulanmış; gerçekleşmemiş tatbikat/olay dolu veya geçmiş tarihli değil.
- [ ] Gösterim satırları en fazla 1–2 adet ve açık `[ÖRNEK]` etiketli; kapatılmamış `[TEYİT GEREKLİ]` **0**.
- [ ] Acil iletişim listesinde (`YS-İS-FR-09`) kişi adı veya kişisel GSM/TCKN/IBAN yok (`[DOLDURULACAK]` bırakıldı).

### F — Ölçek ve Firmaya Özgüllük

- [ ] Üretilen dosya sayısı `hafiza.py olcek` kademesi (`mikro` / `kobi` / `kurumsal`) ve onaylanan K2 planıyla birebir uyumlu.
- [ ] Her `##` bölümünde profildeki somut rol, sistem, lokasyon veya kısa ad operasyonel bağlamda geçiyor (`17 Jenerik bolum` uyarıları giderildi).
- [ ] Küçük ekipteki görevler ayrılığı çakışması Telafi Edici Kontrol Tablosu ile tanımlı.

### G — 22301'e Özgü Kontroller

- [ ] İş Etki Analizi'ndeki her satırda **Kurtarma Süresi Hedefi < Azami Tolere Edilebilir Kesinti Süresi** (`RTO < MTPD`) formülle doğrulanmış; `HATA` veren satır yok.
- [ ] `8.3.4` kapsamındaki 8 kaynak kategorisinin tamamı (`YS-İS-FR-06`) doldurulmuş/planlanmış.
- [ ] Müdahale yapısında (`YS-İS-PN-01`, `8.4.2`) karar yetkileri ve yedek karar vericiler tanımlı; uyarı ve iletişim planında (`YS-İS-PN-06`, `8.4.3`) alternatif iletişim kanalları var.
- [ ] Her iş sürekliliği planında (`YS-İS-PN-03`) **normale dönüş** (`8.4.5`) kriterleri ve adımları bulunuyor; tatbikat programı (`8.5`) ve değerlendirme (`8.6`) mekanizması mevcut.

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
# [Kuruluş Tam Unvanı] — ISO 22301:2019 (İSYS) Doküman Seti

- **Üretim tarihi:** YYYY-AA-GG
- **Ölçek kademesi:** [mikro | kobi | kurumsal]
- **Sertifika kapsam beyanı:** [proje_profili.json kapsam.metin birebir]
- **Durum:** Taslak set (tatbikat ve uygulama kanıtları olmadan belgelendirmeye hazır değildir)

## 1. Ne üretildi
[Klasör bazında kesin Word ve Excel dosya sayısı + kodlu dosya listesi + kodsuz yol göstericiler]

## 2. Aşama 1 ve Aşama 2 öncesi firmanın üretmesi gereken uygulama kanıtları
| Aşama | Faaliyet / Kanıt | İlgili Doküman | Sorumlu Rol | Hedef Termin |
|---|---|---|---|---|
| Aşama 1 | Kapsam, politika ve İş Etki Analizi üst yönetim onayı | YS-İS-PL-00, YS-İS-PL-01, YS-İS-FR-02 | Genel Müdür | [DOLDURULACAK: tarih] |
| Aşama 2 | Gerçek İş Etki Analizi doğrulaması, en az 1 tatbikat + sonuç raporu, güncel çağrı ağacı, iç tetkik, YGG | YS-İS-FR-07, YS-İS-FR-09, YS-FR-02, YS-FR-03 | İş Sürekliliği Yöneticisi | [DOLDURULACAK: tarih] |

## 3. [DOLDURULACAK] alanlar (tarama.json sayımı)
| Dosya | Adet | Kapatılacak Bilgi |
|---|---|---|

## 4. Doğrulanması gereken [ÖRNEK] satırlar ve tedarikçi/hukuk teyitleri
- [ÖRNEK etiketli satırların dosya bazında listesi]
- Teyit bekleyenler: kritik tedarikçi kurtarma taahhütleri, çağrı ağacı telefonları (`YS-İS-FR-09`)

## 5. Birleştirilen veya üretilmeyen dokümanlar
[Ölçek kademesine göre B-> hedefleri ve 4.3.2 kapsam dışı gerekçeleri]

## 6. Kalite kapısı ve görsel kontrol durumu
- Tutarlılık taraması (`tutarlilik_tarama.py --profil`): 0 bloker
- Bağımsız denetim (`kapi.py K4`): [Bekliyor — Adım 4.4'te `kapi.py K4` çıkış kodu `0` sonrası `GEÇTİ (_denetim/DENETIM_SONUCU.json)` olarak güncellenir]
- Görsel PDF kontrolü: [Yapıldı / Yapılamadı — ortamda LibreOffice bulunamadı]
```
