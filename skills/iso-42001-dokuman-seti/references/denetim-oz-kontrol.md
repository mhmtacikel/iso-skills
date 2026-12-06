# Teslim Öncesi Öz Kontrol ve K4 Hazırlığı

## İçindekiler

- 1. Öz Kontrol ve Bağımsız Denetim İlişkisi
- 2. Kontrol Listesi (A–F, §A2 ve §A3)
  - A — Bütünlük
  - A2 — 42001'e Özgü Zorunlu Kontroller
  - A3 — Eklenti Entegrasyonu Kontrolleri (ai-governance-legal kuruluysa)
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
- **Müşterinin kapatacağı gerçek boşluklar** (`[DOLDURULACAK]`), doğrulama bekleyen `[ÖRNEK]` satırları, Aşama 1–2 öncesi üretilecek uygulama kanıtları ve hukuk teyidi/sınıflandırması bekleyen kalemler `OKUBENI.md` içinde şeffafça, betik sayımlarıyla raporlanır.

---

## 2. Kontrol Listesi (A–F, §A2 ve §A3)

### A — Bütünlük

- [ ] Standardın zorunlu kıldığı tüm dokümante bilgi kalemleri (`references/madde-4-10.md`) üretilen bir dosyaya karşılık geliyor.
- [ ] `00_HAFIZA/proje_profili.json` içindeki `dokumanlar` listesi, klasördeki kodlu dosyalar ve `YS-FR-05` Doküman Ana Listesi birebir örtüşüyor.
- [ ] `07_Denetim_Hazirlik` yol göstericileri (`Denetim-Soru-Bankasi.xlsx`, `Kontrol-Kanıt Matrisi.xlsx`, `Öz Değerlendirme.xlsx`, kodsuz `Cift-Zincir-Kontrolu.xlsx`) kodsuz üretildi (Excel için `YSKayit(..., kod="Yol Gösterici")`, Word için `Kimlik(..., tur="yol_gosterici")`) ve `YS-FR-05` içine alınmadı (listenin not alanında açıklandı).
- [ ] 208 soruluk `Denetim-Soru-Bankasi.xlsx` içindeki 65 bölümün (27 madde + 38 kontrol) tamamı üretilen bir dokümana veya kullanıcı onaylı `YZYS-LS-01` hariç tutma gerekçesine bağlanmış (karşılanmamış gereklilik `OKUBENI.md`'ye yazılarak geçilemez).
- [ ] `OKUBENI.md` set kökünde ve dosya/etiket sayımları `00_HAFIZA/tarama.json` çıktısıyla birebir uyumlu.

### A2 — 42001'e Özgü Zorunlu Kontroller

Bunlar diğer yönetim sistemi standartlarında karşılığı olmayan, atlanırsa doğrudan bulgu üreten kalemlerdir. Teslim öncesi tek tek doğrula:

- [ ] **İklim değişikliği** 4.1'de değerlendirilmiş (evet veya gerekçeli hayır) ve A.4.5 (hesaplama kaynağının çevresel etkisi) ile A.5.5 (çevresel sürdürülebilirlik) ayakları boş değil.
- [ ] Kuruluşun **YZ rolü sistem bazında** tanımlı; envanterde rol sütunu dolu.
- [ ] **YZ süjeleri** (kararın muhatabı kişiler) ilgili taraf listesinde var.
- [ ] **İlgili otoriteler** ilgili taraf listesinde var.
- [ ] Risk kriteri seti hem risk hem **etki** değerlendirmesini kapsıyor (6.1.1).
- [ ] Etki değerlendirmesinde A.5.3'ün **yedi kalemi** var: olumlu etkiler · öngörülebilir hatalar · demografik gruplar · sistem karmaşıklığı · insanın rolü · istihdam ve beceri etkisi · saklama süresi.
- [ ] A.5.4'ün **sekiz alanı** ayrı ayrı ele alınmış; **erişilebilirlik** ve **insan hakları** boş değil.
- [ ] A.5.5'in **dört alanı** ele alınmış; ele alınmayan için "uygulanabilir değil" gerekçesi yazılmış.
- [ ] **Amaçlanan kullanım / öngörülebilir amaç dışı kullanım / yasak kullanım** üçü ayrı yazılmış.
- [ ] Endişe bildirim prosedüründe **eskalasyon**, **misillemeden koruma** ve **bildirene geri bildirim** ayrı bölümler hâlinde var (A.3.3).
- [ ] Olay günlüğü tasarımında **saklama süresi**, **koruma** ve **performans aralığı dışı çalışmanın tespiti** yazılı (A.6.2.8).
- [ ] İşletim prosedüründe **veri zehirlenmesi / model çalma / model tersine çevirme** karşı önlemleri var (A.6.2.6).
- [ ] Değişiklik yönetiminde **geri alma (roll-back) stratejisi** ve **uygulama sonrası gözden geçirme** var (6.3).
- [ ] İç tetkikçi **bağımsızlığı** ve **yetkinliği** yazılı (9.2).
- [ ] Tedarikçi sözleşme kontrolünde **düzeltici faaliyet talep hakkı** ve **model sürüm değişikliği bildirimi** ele alınmış (A.10.3).
- [ ] Kişisel veri işleniyorsa **veri sorumlusu / veri işleyen** ayrımı yapılmış (A.10.2).
- [ ] Mevzuat atıflarının tamamı `[yerleşik]` / `[teyit]` / `[teyit-madde]` etiketli; hiçbiri doğrulanmış gibi sunulmamış.

### A3 — Eklenti Entegrasyonu Kontrolleri (ai-governance-legal kuruluysa)

- [ ] `references/guncellik-izleme.md` son teyit tarihi 90 günden yeni; değilse ilgili satırlar web aramasıyla kontrol edildi.
- [ ] YZYS kayıtlarında eklentinin gizlilik başlığı ("PRIVILEGED", "ATTORNEY WORK PRODUCT") **yok**; hukuki notlara yalnızca sonuç + referans + tarih ile atıf var.
- [ ] Envanterde iki rol sütunu ayrı: 42001 rolü ve AB YZ Yasası rolü; biri diğerinden otomatik türetilmemiş.
- [ ] `scripts/envanter_senkron.py fark` çalıştırıldı; yalnız-Excel sistemler için öneri taslağı kullanıcıya sunuldu, çelişkiler kapatıldı.
- [ ] `scripts/envanter_senkron.py zincir` raporunda açık zincir yok veya `OKUBENI.md`'de listelendi.
- [ ] Eklenti bulgularının önem derecesi risk kaydında taban olarak korunmuş; düşürülen her bulgu için gerekçe var.
- [ ] Profildeki kırmızı çizgiler YZ politikasının yasaklı kullanımlarında ve envanterin "Yasak Kullanım" sütununda yer alıyor.
- [ ] Danışman modunda: dosyalar doğru matter altında, başka müşteriye ait içerik yok.
- [ ] Olay prosedüründe tespit zamanı dakika hassasiyetinde ve her bildirim kolu (KVKK, AB YZ Yasası, siber, sektörel, tedarikçi) için karar sütunu var.
- [ ] Yetkinlik matrisi kişi grubu × YZ sistemi bazında; insan gözetimi yapanlar ve dış kişiler ayrı satırda.

### B — Tutarlılık

- [ ] Onaylı `kapsam.metin` `YZYS-PL-00`, `YS-EK-01`, `YZYS-PL-01` ve `YZYS-LS-01` Bildirge içinde **kelimesi kelimesine aynı**.
- [ ] Kuruluş unvanı ve onaylı rol unvanları `proje_profili.json` ile birebir aynı (eş anlamlı varyant, sabit kodlanmış eski unvan veya kişi adı yok).
- [ ] Çapraz referans verilen tüm `YS-` / `YZYS-` kodları sette mevcut; tarihler ve süreç sıklıkları çelişmiyor.

### C — Denetlenebilirlik

- [ ] Her prosedürde sorumlu **rol**, sayısal ölçütler (`olcutler` — 9.1 zinciri), kayıtlar ve saklama süreleri (`kayitlar` — 7.5.3) tanımlı.
- [ ] Envanter (`YZYS-LS-04`) → Risk Kaydı + Etki Değerlendirmesi → 38 kontrollü Bildirge (`YZYS-LS-01`) çift zinciri kapalı.
- [ ] Madde 4–10'dan hariç tutma yok; varsa Ek A hariç tutmaları kullanıcı onaylı ve operasyonel gerekçeli.
- [ ] 8 yasak ölçülemez ifade (`references/kaynak-yazimi.md` §4) sıfır; tüm hedefler ve eşikler sayısal.

### D — Biçim ve Görsel Kabuk

- [ ] Her anlatı dokümanı `references/ideal-sablon.md` §3 ve `scripts/iskeletler.json` profiline uygun (`PL` tek sayfa, `EK`/`PR`/`PN` kapaklı, `TL`/`FR` saha).
- [ ] Logo dosyası (`PNG`/`JPEG`) veya onaylı logosuz antet doğru basılmış; kurumsal şablon verildiyse seçilen mod (`karma`/`birebir`) korunmuş.
- [ ] Türkçe büyük harf (K1) ve Türkçe terim (K3 — AIMS, AIIA, SoA, bias, provenance gibi İngilizce terimler yerine Türkçe karşılıkları; İngilizce karşılık yalnız `Tanımlar` tablosunda) eksiksiz.
- [ ] Excel dosyalarında Bilgi sayfası, donmuş bölme, açılır listeler ve hatasız canlı formüller çalışıyor (`#REF!` / `#N/A` yok).
- [ ] LibreOffice (`soffice`) mevcutsa PDF görsel kontrolü yapıldı; ortamda yoksa `OKUBENI.md` ve teslim özetinde açıkça yazıldı.

### E — Dürüstlük ve Kayıt Kuralları

- [ ] Model performans/yanlılık test sonuçları ve işlem kayıt formları (olay, endişe, DÖF, iç tetkik, YGG, eğitim katılım) uydurulmamış; boş ama firmaya göre kurgulanmış.
- [ ] Gösterim amaçlı örnek satırlar en fazla 1–2 adet ve açık `[ÖRNEK]` etiketli.
- [ ] Kapatılmamış `[TEYİT GEREKLİ]` etiketi **0**; kişisel veri kalıbı (TCKN, IBAN, GSM) ve kişi adı **0**.
- [ ] Müşteriden beklenen boşluklar içi boş genel kalıplarla gizlenmemiş; açıklamalı `[DOLDURULACAK]` etiketiyle görünür ve `OKUBENI.md`'de dosya bazında listeli.

### F — Ölçek ve Firmaya Özgüllük

- [ ] Üretilen dosya sayısı `hafiza.py olcek` kademesi (`mikro` / `kobi` / `kurumsal`) ve onaylanan K2 planıyla birebir uyumlu.
- [ ] Her `##` bölümünde profildeki somut rol, sistem, lokasyon veya kısa ad operasyonel bağlamda geçiyor (`17 Jenerik bolum` uyarıları incelenip giderildi).
- [ ] Kuruluşta bulunmayan birim/kurul/yazılım yazılmamış; küçük ekipteki görevler ayrılığı çakışması Telafi Edici Kontrol Tablosu ile tanımlı.

---

## 3. Deterministik Tarama ve K4 Kapısı Akışı

Elle sayım veya geçici `grep` komutları yerine standart v3 kapı zincirini çalıştır:

```bash
# 1) Deterministik tutarlılık taraması (bloker = 0 olana kadar yinele; sözlük kuralı silme)
python scripts/tutarlilik_tarama.py <set_klasoru> --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --json <proje_klasoru>/00_HAFIZA/tarama.json --md <proje_klasoru>/00_HAFIZA/tarama.md

# 2) (Eklenti + pyyaml varsa) Envanter çift zincir ve fark kontrolü
python scripts/envanter_senkron.py zincir --xlsx "<set_klasoru>/03_Envanterler_ve_Degerlendirmeler/YZYS-LS-04 YZ Sistem Envanteri.xlsx" --yaml <ai-systems.yaml>

# 3) Bağımsız denetim paketini hazırla (references/denetci-rehberi.md akışını izle)
python scripts/denetim_paketi.py hazirla <set_klasoru> --profil <proje_klasoru>/00_HAFIZA/proje_profili.json

# 4) Bağımsız denetçi _denetim/DENETIM_SONUCU.json yazdıktan sonra K4 teslim kapısı
python scripts/kapi.py K4 --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --set <set_klasoru>
```

Bağımsız denetim 2 aşamalı ikili yöntem, 7 Sert Ret ve 15 Kabul Kriteri ayrıntıları için `references/denetci-rehberi.md`, alt ajansız ortamda ayrı oturum yedek yolu için `references/calisma-ortami.md` §2 dosyasına bak.

---

## 4. OKUBENI.md Kalıbı

`OKUBENI.md` içindeki tüm dosya ve etiket sayımları tahminle değil `00_HAFIZA/tarama.json` ve gerçek klasör dökümüyle birebir üretilir:

```markdown
# [Kuruluş Tam Unvanı] — ISO/IEC 42001:2023 (YZYS) Doküman Seti

- **Üretim tarihi:** YYYY-AA-GG
- **Ölçek kademesi:** [mikro | kobi | kurumsal]
- **42001 YZ rolü:** [Sağlayıcı | Üretici | Müşteri | Ortak]
- **Sertifika kapsam beyanı:** [proje_profili.json kapsam.metin birebir]
- **Durum:** Taslak set (belgelendirmeye hazır değildir; 42001 tek başına yasal uyum sağlamaz; aşağıdaki uygulama kanıtları ve boşluklar tamamlanmalıdır)

## 1. Ne üretildi
[Klasör bazında kesin Word ve Excel dosya sayısı + kodlu dosya listesi + kodsuz yol göstericiler]

## 2. Aşama 1 ve Aşama 2 öncesi firmanın üretmesi gereken uygulama kanıtları
| Aşama | Faaliyet / Kanıt | İlgili Doküman | Sorumlu Rol | Hedef Termin |
|---|---|---|---|---|
| Aşama 1 | Kapsam, YZ politikası, rol atamaları ve 6.1.1 risk/etki kriterlerinin üst yönetim onayı | YZYS-PL-00, YZYS-PL-01, YS-LS-02 | Genel Müdür | [DOLDURULACAK: tarih] |
| Aşama 2 | Gerçek YZ sistem envanteri, risk ve etki değerlendirmeleri, veri kökeni, okuryazarlık, iç tetkik, YGG | YZYS-LS-04, YZYS-FR-03, YZYS-FR-04, YS-FR-02, YS-FR-03 | YZYS Sorumlusu | [DOLDURULACAK: tarih] |

## 3. [DOLDURULACAK] alanlar (tarama.json sayımı)
| Dosya | Adet | Kapatılacak Bilgi |
|---|---|---|

## 4. Doğrulanması gereken [ÖRNEK] satırlar ve hukuk teyidi / devirleri
- [ÖRNEK etiketli satırların dosya bazında listesi]
- Hukuki sınıflandırma / teyit bekleyenler: AB YZ Yasası rolü ve risk seviyesi, KVKK dayanağı, `[teyit]`/`[teyit-madde]` etiketli satırlar (`YZYS-LS-10`) ve varsa bekleyen eklenti komutları.

## 5. Birleştirilen veya üretilmeyen dokümanlar
[Ölçek kademesine göre B-> hedefleri ve kapsam dışı Ek A kontrol gerekçeleri]

## 6. Kalite kapısı ve görsel kontrol durumu
- Tutarlılık taraması (`tutarlilik_tarama.py --profil`): 0 bloker
- Bağımsız denetim (`kapi.py K4`): [Bekliyor — Adım 4.4'te `kapi.py K4` çıkış kodu `0` sonrası `GEÇTİ (_denetim/DENETIM_SONUCU.json)` olarak güncellenir]
- Görsel PDF kontrolü: [Yapıldı / Yapılamadı — ortamda LibreOffice bulunamadı]
```
