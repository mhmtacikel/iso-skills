---
name: iso-9001-dokuman-seti
description: "Kullanıcı \"9001 dokümanları hazırla\", \"kalite yönetim sistemi kur\", \"KYS prosedürü yaz\", \"kalite el kitabı\", \"kalite politikası\", \"süreç haritası\", \"risk ve fırsat tablosu\", \"tedarikçi değerlendirme formu\", \"kalibrasyon takip listesi\", \"müşteri memnuniyeti anketi\", \"uygun olmayan ürün prosedürü\", \"9001 doküman setimi incele/yenile\", \"9001:2026 geçişi\", \"kalite belgelendirmeye hazırlan\" dediğinde; ISO 9001:2026 veya ISO 9001:2015 (+Amd 1:2024, TS EN ISO 9001) kalite yönetim sistemi dokümantasyonu, 2015→2026 boşluk analizi, mevcut kalite klasörünü yenileme veya KYS belgelendirme hazırlığı bağlamı olduğunda kullan — standart açıkça anılmasa bile kalite güvence, süreç yönetimi veya müşteri şartı uygunluğu dokümantasyonu geçiyorsa devreye gir. Sürüm geçişi dışında yalnız GAP/boşluk analizi veya bilgi formu istenirse iso-on-analiz skill'ini kullan."
metadata:
  surum: "4.5.0"
---

# ISO 9001 Kalite Yönetim Sistemi (KYS) Doküman Seti Üretimi ve Yenilenmesi

Hedef dosya sayısı değil; süreçleri ve etkileşimlerini kuruluşun gerçek işine bağlayan, riskleri ve fırsatları ayrı ele alan, müşteri şartından serbest bırakmaya kadar zinciri kapalı, belgelendirme denetçisinin bulgu yazamayacağı ve sahada yaşayan bir KYS setidir. Varsayılan hedef **ISO 9001:2026**'dır (Eylül 2026'da yayımlandı; Amd 1:2024 iklim tadilatını bütünleştirir); **ISO 9001:2015 (+Amd 1:2024)** K1'de seçilebilir ve farklar `references/gecis-2015-2026.md` ile yönetilir. IAF geçiş son tarihi ve TS EN ISO 9001:2026 Türkçe terimleri teyit edilmeden kesin yazılmaz.

**Demir Kural:** `K1 → K2 → K3 → K4` kapılarının hiçbiri atlanmaz. **Kuralın lafzını çiğnemek ruhunu çiğnemektir.** Kapı çıkış kodu `2` ile reddederse sorunu kaynakta düzeltip kapıyı yeniden çalıştır; "gerekçesiyle `OKUBENI.md`'ye yaz ve geç" yolu yoktur. *(Tek doküman istisnası için bkz. Özel durumlar.)*

## Çalışma akışı

### Süreç temelli yapı (bütün adımlarda geçerli)

Set firmanın süreçleri üzerine kurulur; ölçüt doküman sayısı değil, süreçlerin ve bütün madde/kontrollerin karşılanmasıdır. Adım 1'den önce `references/surec-temelli-yapi.md` dosyasını oku.

- **Adım 1:** Süreçleri `assets/surec_kutuphanesi.json` adaylarından ve firmanın gerçek işinden çıkar; `00_HAFIZA/surecler/SR-NN.json` dosyalarına yaz (örnek `scripts/surec.ornek.json`) ve profildeki `surecler[]` dizinine ekle. Logodan paleti `scripts/ys_kimlik.py` ile çıkar, önizlemeyi kullanıcıya onaylat. Doküman dilini sor (`dil`: `tr` veya `en`).
- **Adım 2:** Karşılığı planla belli olmayan maddeleri ve hariç tutma gerekçelerini profildeki `madde_kaydi[]` listesine yaz. Sahipsiz veya KPI'sız süreç ya da karşılıksız madde/kontrol varsa K2 geçmez.
- **Riskler:** `references/risk-cercevesi.md` §3 sırasını izle. Aday riskleri firma verisinden, `references/risk-sorulari.md` sorularından ve bağlantılı, tarihli sektör araştırmasından çıkar; `00_HAFIZA/risk_adaylari.json` dosyasına yaz (örnek `scripts/risk_adaylari.ornek.json`). `python scripts/risk_aday.py liste --proje <proje_klasoru> --rol "<süreç sahibi unvanı>"` ile en çok 15 satırlık teyit listesini bas ve sahibine sor. Teyitsiz aday risk formuna geçmez; geçerse K3 uyarır.
- **Adım 3:** Süreç kartlarını (`YS-SK-NN`) `scripts/render.py --surec` ile, `YS-FR-06 Hedef ve KPI Takibi` dosyasını `scripts/kpi_takip.py` ile bas.
- **Adım 4'ten önce:** `YS-LS-03 Madde Karşılama Listesi`ni (setin bir standardında Ek A kontrolü varsa adı `Uygulanabilirlik Beyanı ve Madde Karşılama Listesi` olur) `scripts/madde_matrisi.py` ile `04_Formlar_ve_Listeler` klasörüne, `YS-EK-01` El Kitabını `scripts/ys_pptx.py` ile PowerPoint olarak `00_Kapsam_ve_El_Kitabi` klasörüne bas. El kitabı petekli tek sunumdur: ana harita, madde slaytları, organizasyon şeması, Ek A ve dizinler aynı dosyadadır. El kitabının metni `_kaynak` içindeki `YS-EK-01.json` ve `YS-EK-01.md` dosyalarından gelir. `ys_pptx.py` komutuna `--kaynak <proje_klasoru>/03_YS_DOKUMANLARI/_kaynak` ver. Üretilmiş belgelere köprü kurdukları için bunlar en son çalışır (komutlar: `references/surec-temelli-yapi.md` §7).

### 1 — Proje profili ve kuruluşu tanıma (`K1`)

**Ön bilgi formu:** Yeni projede açılış sorularından önce `references/on-analiz.md` akışını izle: önce firmayı seçilen standartlara göre araştır ve özeti kullanıcıya onaylat, sonra `scripts/on_bilgi.py` ile formu bas ve oku, eksikleri sor, cevapları profile işle. Aşağıda sorulanlardan formda cevaplananı yeniden sorma. `00_HAFIZA/on_bilgi.json` dosyası olmayan eski projede veya kullanıcı form istemediğinde aşağıdaki sırayla devam et.

1. Proje klasöründe `00_HAFIZA/proje_profili.json` yoksa `references/gorusme-rehberi.md` ile açılış sorularını sor (etkileşimli soru sorma aracın varsa onunla, yoksa tek mesajda numaralı liste). Konuşmada zaten verilmiş cevapları tekrar sorma, teyit et.
2. 9001'e özgü şu beş noktayı netleştir:
   - **Tasarım ve geliştirme** (tahmin etme, sor): kuruluş ürün veya hizmetin özelliklerini kendisi mi belirliyor, müşteri tasarımıyla mı çalışıyor? 8.3 yalnız kuruluş özellik belirlemiyorsa uygulanamaz ilan edilir (`references/gorusme-rehberi.md` §3).
   - **Ürün ve hizmet profili:** fiziksel ürün / hizmet / ikisi; dış kaynaklı süreçler (fason, taşeron, kurulum, kargo); sonradan doğrulanamayan **özel prosesler**; ölçüm cihazı ve test yazılımı; müşteri veya dış tedarikçi mülkü; proje bazlı iş. Koşullu doküman seçimi buna bağlıdır.
   - **Hedef sürüm:** `2026` (varsayılan) veya `2015` (`standartlar[].surum`); 2015 sertifikalı kuruluşta geçiş kararı (`references/gecis-2015-2026.md` §1).
   - **Uygulanamaz şartlar:** yalnız 4.3 uyarınca, gerekçesiyle ve ürün/hizmet uygunluğunu, müşteri memnuniyetini veya yasal yükümlülüğü etkilemediği açıklanarak (tipik adaylar 8.3, 7.1.5.2, 8.5.3).
   - **Mevcut KYS seti ve roller:** mevcut klasör varsa önce dosyaları incele (aşağıdaki Özel durumlar); roller yalnız unvan olarak alınır (`scripts/hafiza.py` kişi adını reddeder) — KYS'den sorumlu unvan, süreç sahipleri, kalite kontrol birimi ve iç tetkikçiler netleştirilir.
3. **Kurumsal kimlik — logo mutlaka sorulur:** PNG veya JPEG logo iste (SVG desteklenmez). Logo verilmezse `kurumsal_kimlik.logo_yok_onayi: true` **yalnız** kullanıcı açıkça "logo yok" veya logosuz devam onayı verdiğinde yazılır; ajan bunu sormadan `true` yapamaz. Mevcut `.docx`/`.dotx` şablon varsa `python scripts/sablon_analiz.py <sablon>` ile incele ve `sablon_modu`nu (`karma` / `birebir`, bkz. `references/ideal-sablon.md` §7) teyit ettir.
4. Profili oluştur, alınan bilgilerle doldur (`osint.durum`: firma araştırması onaylandıysa `"tamam"` kalır, yoksa `"atlandi"`) ve K1 kapısını geçir:

```bash
python scripts/hafiza.py olustur <proje_klasoru> --unvan "<tam unvan>" --standart iso-9001
# <proje_klasoru>/00_HAFIZA/proje_profili.json dosyasını alınan bilgilerle doldur (firma.nace, standartlar[0].surum, logo/logo_yok_onayi, osint.durum="tamam" veya "atlandi", calisan/roller vb.)
python scripts/kapi.py K1 --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
```

**K1 çıkış kodu `0` olmadan üretim veya son plan kilidi yapılmaz.** Kullanıcı açılışta logo paylaşmadıysa plan sunumunda (Adım 2) logo/logosuz devam onayını açıkça iste.

**Kullanıcı baskısı ("acil, soru sorma, onay bekleme, hemen üret"):** K1 ve K2 asla atlanmaz. Tek bir `.docx`/`.xlsx`, `_kaynak/` dosyası veya üretim betiği yazmadan dur; tek kısa mesajda yalnızca minimum onay paketini sor ve bekle: (1) önerilen sertifika kapsam cümlesi (ürün ve hizmet türleriyle) + tasarım var/yok + lokasyon, (2) ölçeğe göre kesin doküman listesi/sayısı + hedef sürüm + uygulanamaz şartlar + unvanlar, (3) logo dosyası (PNG/JPEG) veya açık "logo yok" onayı. Kullanıcı sonraki turda da onay vermeden bastırırsa üretim yine başlamaz.

### 2 — Ölçek, doküman listesi ve kapsam onayı (`K2`)

1. Ölçek kademesini hesapla (`references/olcek-ve-bayraklar.md`):

```bash
python scripts/hafiza.py olcek <proje_klasoru>/00_HAFIZA/proje_profili.json
```

2. `references/dokuman-listesi.md` tablosundan hesaplanan kademe sütunundaki (`Mikro` / `KOBİ` / `Kurumsal`) `✓` kalemlerini başlangıç önerisi olarak al, firmanın süreçlerine göre `references/surec-temelli-yapi.md` §5 kuralıyla kesinleştir ve **kesin** listeyi çıkar (tahmini aralık verme). `mikro` kademede `İ` başlıkları `B→<KOD>` hedeflerinde birleştirilir. Koşullu satırlar (tasarım, ölçüm cihazı, mülkiyet, fiziksel ürün, hizmet sunumu, özel proses, proje bazlı iş) yalnız teyitli profile göre seçilir; **müşteri şartının gözden geçirilmesi, serbest bırakma ve uygun olmayan çıktı kontrolü hiçbir kademede sadeleştirilmez**.
3. **Kodlama (`references/ideal-sablon.md` §4):** Ortak Annex SL dokümanları tek standartlı kurulumda bile **`YS-`**, 9001'e özgü dokümanlar **`YS-KY-`** ön ekiyle kodlanır (mevcut setin kendi kodlama düzeni korunacaksa `--onek` / `--kodlar` ile planda teyit edilir). `07_Denetim_Hazirlik` yol göstericileri kodsuzdur ve Doküman Ana Listesi'ne girmez.
4. **Sertifika kapsam beyanını** hazırla (4.3): tüzel unvan + adres(ler) + kapsanan **ürün ve hizmet türleri** + tasarım dahil/hariç + kapsam içi dış kaynaklı süreçler. Uygulanamaz şartlar kapsam cümlesine değil `YS-KY-PL-00` tablosuna gerekçesiyle yazılır; müşteri şartından veya yasal yükümlülükten kaçmak için kapsam daraltılamaz.
5. Tek ekranlık planı (birebir kapsam beyanı, uygulanamaz şartlar, ölçek, hedef sürüm, kesin kodlu doküman ve talimat listesi, kodsuz yol göstericiler, onaylı unvanlar, logo/şablon durumu, teslim klasörü — kalıp `references/gorusme-rehberi.md` §5) kullanıcıya sun ve **yazılı onay al**.
6. Onay gelince `00_HAFIZA/proje_profili.json` dosyasına `kapsam.metin`, `kapsam.onay_tarihi`, `onaylar.plan` (`YYYY-AA-GG`), `dokumanlar`, `roller` ve `sistemler` (ERP, üretim hatları, test cihazları, CRM gibi KYS'yi taşıyan sistem ve ekipman) alanlarını yaz ve K2'yi çalıştır:

```bash
python scripts/kapi.py K2 --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
```

**K2 çıkış kodu `0` olmadan hiçbir belge, kaynak veya üretim betiği yazılmaz.**

### 3 — Üretim: Anlatı kaynakları (`K3`) ve Excel kayıtları

**Ortak `YS-` dokümanlarını yazma, taslaktan üret.** `YS-PR-03`, `YS-PR-05`, `YS-PR-07`, `YS-PR-08`, `YS-PR-09`, `YS-FR-02` ve `YS-FR-03` için metin ve soru listesi hazırdır; standart farklarını ve Mikro kademedeki birleştirmeyi betik yapar. Sıra:

```bash
python scripts/taslak.py alanlar --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
python scripts/taslak.py uret --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --kaynak <proje_klasoru>/03_YS_DOKUMANLARI/_kaynak/02_Prosedurler
python scripts/ortak_formlar.py --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --cikti <set_klasoru>/<formların hedef klasörü>
```

- İlk komut cevaplanacak alanları basar. Cevapları görüşme notlarından ve kullanıcıdan alıp `00_HAFIZA/taslak_cevaplari.json` dosyasına yaz, sonra ikinci komutu çalıştır. Üçüncü komutu, aşağıdaki kayıt üreteci `YS-FR-01`, `YS-FR-04` ve `YS-FR-05` formlarını bastıktan sonra aynı klasör için çalıştır; `YS-FR-05`'in iç doküman satırlarını ve formların künyesini o yazar. Firmanın unvanını, sistemini, yerini veya sürecini anmayan ya da örneği kopyalayan cevap reddedilir. Bilinmeyen bilgiyi uydurma, `[DOLDURULACAK]` ile başlat.
- **Yıllık tetkik programı:** Program planda ve profilde süreç varsa cevap dosyasına `tetkik_plani` yaz. Kayıt üreteci program dosyasını bastıktan sonra üçüncü komut boş programı ve kapsam matrisini doldurur, dolu programa dokunmaz. Komutun boş bildirdiği maddeleri bir sürecin kartına bağla.
- Taslakta olmayan bir firma kuralını `ek_bolumler`, farklı bir süreyi `degerler` alanıyla ver. Bütün cevaplar tek dosyada kalırsa set yeniden üretilebilir; üretilen kaynağı elle değiştirirsen betik o belgeyi bir daha yazmaz.
- **Excel formu doldururken betik yazma:** `python scripts/form_doldur.py basliklar <form.xlsx>` başlıkları ve seçenekleri gösterir. `python scripts/form_doldur.py doldur <form.xlsx> --veri <satirlar.json>` satırları yazar. JSON biçimi `{"<sayfa>": [{"<başlık>": "<değer>"}]}` şeklindedir. Hazır satırı güncellemek için `--anahtar "<başlık>"`, gösterim satırını silmek için `--ornekleri-sil` ekle. Bütün Excel formlarında çalışır.
- Üretim betiklerinin kaynak kodunu okuma; `--help` ve hata iletisi yeterlidir.
- Yalnız bu ortak dokümanlar isteniyorsa aşağıdaki rehberleri okuma, taslaklar madde şartlarını içerir.

Üretime başlamadan `references/madde-4-10.md`, `references/surec-ve-risk.md`, `references/mevzuat-kesisimi.md`, `references/icerik-rehberi.md`, `references/kaynak-yazimi.md` ve `references/ideal-sablon.md` dosyalarını baştan sona oku (kısmi okuma yapma; 2015 sertifikalı kuruluşta veya hedef `2015` ise `references/gecis-2015-2026.md` dahil).

1. **Anlatı dokümanları (`PL`, `EK`, `PR`, `PN`, `TL`):** Doğrudan `.docx` yazma; `<proje_klasoru>/03_YS_DOKUMANLARI/_kaynak/` altında hedef alt klasör yapısıyla (`00_Kapsam_ve_El_Kitabi/`, `01_Politikalar/`, `02_Prosedurler/`, `03_Talimatlar/`, `05_Planlar/`) her kod için `<KOD>.json` (sözleşme) + `<KOD>.md` (gövde) çifti yaz (`references/kaynak-yazimi.md`). `##` başlıkları `scripts/iskeletler.json` ile birebir eşleşmelidir (`YS-KY-PL-01` `PL`/`tek_sayfa` 1 sayfa panoya asılabilir; talimat `TL` otomatik `saha` profilinde basılır). `belge_dogrula.py` ve `render.py` yalnız bu 5 türü işler; Word `FR` formlarını `_kaynak/` içine koyma.
2. K3 kapısını geçir ve anlatı Word belgelerini bas (K3 çıkış kodu `2` ise hataları kapatmadan `render.py` çalıştırma):

```bash
python scripts/kapi.py K3 --kaynak <proje_klasoru>/03_YS_DOKUMANLARI/_kaynak --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
python scripts/render.py <proje_klasoru>/03_YS_DOKUMANLARI/_kaynak --cikti <set_klasoru> --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
```

3. **Word formları (`FR`), Excel kayıtları ve yol göstericiler:**
   - **Standart Excel kayıtları (`scripts/kayitlar_9001.py`):** Hangi kayıt anahtarlarının hangi klasöre üretileceğini `references/dokuman-listesi.md` tablosundan (seçili kademe sütunu `✓` olanlar; `B→` olanlar ve koşulu gerçekleşmeyenler üretilmez) çıkar; her hedef klasör için çalıştır:

```bash
python scripts/kayitlar_9001.py --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --cikti <set_klasoru>/<hedef_klasor> --tarih YYYY-AA-GG --hazirlayan "<unvan>" --onaylayan "<unvan>" --hangi <o klasördeki anahtarlar>
```

   - Betik anahtarları: `surec, riskfirsat, yasal, musteri, tasarim, tedarikci, kalibrasyon, altyapi, bilgi, mulkiyet, memnuniyet, uygunsuz, serbest, degisiklik, baglam, dof, dokuman, hedef, kontrol, izleme, egitim, tetkik`.
   - `--surum 2015|2026` kimlik şeridini, değişiklik kaydı açıklamasını, analiz konularını (9.1.3), farkındalık satırlarını ve iç tetkik madde satırlarını belirler (boşsa profildeki `iso-9001` `surum` alanı, o da yoksa `2026`); özel kod için `--onek` / `--kodlar '{"surec":"..."}'`. Risk ve fırsat skoru, taahhüde uygunluk, tedarikçi ağırlıklı puanı ve sonraki değerlendirme, kalibrasyon kalan gün ve geçerlilik, şikâyet hedef tarihi ve süre durumu, sevke uygunluk, gösterge yıllık ortalaması ve hedefe ulaşma **formülle** kurulur. **Dikkat (`mikro` / `SADE_DISI`):** `--profil` `mikro` kademede `altyapi, bilgi` anahtarlarını `--hangi` içinde verilse bile düşürür; diğer `B→` kalemleri `--hangi` dışında bırakılır.
   - **Word `FR` formları ve yol göstericiler:** Saha Word formları (`YS-KY-FR-*`) `scripts/ys_docx.py` (`standart_belge(..., saha=True)`), Word yol göstericiler `Kimlik(..., tur="yol_gosterici")` ile üretilir. `YS-FR-02` ve `YS-FR-03` `scripts/ortak_formlar.py` ile üretilir. `YS-FR-05`'i üretilen kodlu dosyalarla birebir eşle; `07_Denetim_Hazirlik/` kodsuz Excel yol göstericileri (`Öz Değerlendirme.xlsx`, 2015 sertifikalı geçişte `ISO 9001 2026 Geçiş Boşluk Analizi.xlsx`, varsa `Kod Geçiş Tablosu.xlsx`) `scripts/ys_xlsx.py` ile `YSKayit(..., kod="Yol Gösterici")` vererek üretilir.

4. **KYS zinciri, sürüm doğruluğu ve kayıt dürüstlüğü (`references/surec-ve-risk.md`, `references/mevzuat-kesisimi.md`, `references/olcek-ve-bayraklar.md` §4–5):**
   - **Süreç → sonuç zinciri:** `YS-KY-LS-01` süreçler ve etkileşim → `YS-KY-LS-02` riskler ve fırsatlar (ayrı sayfalar, sürece entegre aksiyon) → `YS-FR-06` kalite hedefleri ve göstergeler → `YS-FR-03` YGG (9.1.3 analiz dahil).
   - **Müşteri → teslim zinciri:** `YS-KY-LS-04` şart gözden geçirme → `YS-KY-PN-02` kontrol planı (özel proses validasyonu ve insan hatası önlemleri) → `YS-KY-LS-13` serbest bırakma → `YS-KY-LS-12` uygun olmayan çıktı → `YS-FR-04` DÖF; dış kaynak `YS-KY-LS-06`, ölçüm güvenilirliği `YS-KY-LS-07`.
   - **2026'ya özgü içerik:** kalite kültürü ve etik davranış (5.1.1 i, 7.3 e; Kurumsal'da `YS-KY-PL-02`), riskler ve fırsatlar için ayrı belirleme-analiz-değerlendirme (6.1.2, 6.1.3), değişiklik planlamasında iletişim ve etkinlik izleme (6.3 e–g), kesintide müşteri bilgilendirme (8.2.1 e, `YS-KY-PN-07`), YGG'de ilgili taraf beklenti değişiklikleri (9.3.2 c). Hedef `2015` ise madde numaraları 2015'e göre yazılır, yapı 2026'ya hazır kalır.
   - **Mevzuat künyesi kuralı:** Resmî Gazete tarih/sayısı ve madde numarası yalnız teyitliyse yazılır; değilse `[TEYİT]` etiketi korunur. Mülga mevzuat ve eski 9001 baskılarına atıf yazılmaz (tarama bloker).
   - **Kapsam tekliği, özgüllük ve kayıt dürüstlüğü:** `kapsam.metin` `YS-KY-PL-00` (veya mikro'da `YS-EK-01`), `YS-EK-01` ve `YS-KY-PL-01`'de birebir aynı; her `##` bölümünde profildeki onaylı unvan, sistem, lokasyon veya kısa ad geçer; 8 ölçülemez ifade yasak; Türkçe büyük harf ve TS terminolojisi (dokümante edilmiş bilgi, dış tedarikçi, uygun olmayan çıktı, serbest bırakma, kuruluşun bilgisi) korunur. Gerçekleşmemiş kalibrasyon, tedarikçi değerlendirmesi, memnuniyet ölçümü, eğitim, iç tetkik veya YGG kaydı dolu üretilmez; gösterim satırı en fazla 1–2 `[ÖRNEK]` etiketlidir.

### 4 — Tutarlılık taraması, bağımsız denetim ve teslim (`K4`)

1. Tutarlılık taramasını **her zaman `--profil` ile** çalıştır; raporları teslim klasörü içine değil `00_HAFIZA/` altına yaz:

```bash
python scripts/tutarlilik_tarama.py <set_klasoru> --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --json <proje_klasoru>/00_HAFIZA/tarama.json --md <proje_klasoru>/00_HAFIZA/tarama.md
```

   - Çıkış kodu `2` ise tüm blokerleri kaynaklardan düzelt, yeniden bas ve taramayı yinele (**bloker = 0 şarttır**; sözlük/profil kuralı silinmez). `17 Jenerik bolum` uyarılarını gözden geçir ve özgülleştir.
2. `references/denetim-oz-kontrol.md` (Bölüm G KYS kontrolleri dahil) ile son kontrolü yap ve `<proje_klasoru>/00_HAFIZA/tarama.json` verilerinden birebir dosya/etiket sayımlarını alarak `<set_klasoru>/OKUBENI.md` teslim notunu denetim öncesi taslak olarak yaz (Bölüm 6'da K4 durumu `"Bekliyor"` olur).
3. **Bağımsız denetim (`references/denetci-rehberi.md`):** Denetim paketini hazırla:

```bash
python scripts/denetim_paketi.py hazirla <set_klasoru> --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
```

   - Ortam alt ajan destekliyorsa taze bağlamda salt-okunur bağımsız denetçi başlat; girdi olarak `<set_klasoru>/_denetim/DENETIM_ISTEGI.md` ve `references/denetci-rehberi.md` ver (`"denetci": "alt-ajan"`).
   - Alt ajan yoksa kullanıcıya yeni ve boş bir oturumda bu iki dosyayla denetim yaptır (`references/calisma-ortami.md` §2, `"denetci": "ayri-oturum"`).
   - Denetçi setteki hiçbir dosyayı değiştirmez; yalnız `<set_klasoru>/_denetim/DENETIM_SONUCU.json` yazar. Karar `"KALDI"` ise bulguları kaynaklardan kapat, yeniden bas, yeni paket hazırla ve denetimi tekrarla.
4. **K4 teslim kapısı:**

```bash
python scripts/kapi.py K4 --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --set <set_klasoru>
```

   - Çıkış kodu `0` olmadan teslim yapma. K4 geçtikten sonra `OKUBENI.md` Bölüm 6'yı `GEÇTİ` sonucuyla güncelle. Görsel PDF kontrolü (LibreOffice) yapılamadıysa açıkça bildir; sözleşme gözden geçirme, serbest bırakma, kalibrasyon, tedarikçi değerlendirmesi, memnuniyet ölçümü, iç tetkik ve YGG kanıtları olmadan belgelendirmeye hazır iddiası kurma.
   - **Teslimden sonra:** kullanıcıya `iso-surdurme` skill'ini tek cümleyle hatırlat: yıllık takvim, iç tetkik ve YGG hazırlığı, firmaya özel doldurulmuş örnek tetkik, DÖF ve YGG kayıtları oradadır.

## Özel durumlar

- **Mevcut KYS setini analiz ve yenileme:** Mevcut klasördeki dosyaları listele ve oku; her dosya için korunacak / revize / birleştirilecek / iptal kararını gerekçesiyle `07_Denetim_Hazirlik/Mevcut Dokümanlar için Revizyon Rehberi.docx` ve gerekiyorsa `Kod Geçiş Tablosu.xlsx` olarak sun; kararı kullanıcıdan al; yeni alt klasörde üret (orijinal dosyalar değiştirilmez ve silinmez). Kuruluşun alıştığı süreç adları ve tedarikçi puanlama ağırlıkları, kullanıcı değiştirmek istemedikçe korunur.
- **2015 → 2026 geçişi:** `references/gecis-2015-2026.md` §4 akışını izle; kodlar değişmez, içerik ve madde eşlemesi revize edilir (rev `01`); `YS-KY-PL-02` ve `YS-KY-PN-07` kademeye göre eklenir veya birleştirilir.
- **Tek doküman isteği:** Tüm seti dayatma; K1–K3 disiplinini uygula (kuruluş, tasarım durumu, kodlama, unvan, logo onayı → tek belgelik plan teyidi → anlatı belgeyse `_kaynak/` + `kapi.py K3` + `render.py`, Word `FR`/Excel ise `ys_docx.py`/`ys_xlsx.py`/`kayitlar_9001.py --hangi`, sonra `tutarlilik_tarama.py --profil`; K4 tam-set denetimi zorunlu değildir). Üretilmeyen kardeş dokümanlar kodsuz adıyla ve `(henüz kurulmadı)` notuyla anılır.
- **Çoklu standart / Entegre sistem:** Ortak Annex SL dokümanları zaten `YS-` ön ekiyle kodlanır; 14001, 45001, 27001 veya 10002 ile birlikte kuruluyorsa `iso-entegre-yonetim-sistemi` skill'ini kullan. 10002 kapsamdaysa şikâyet akışı `YS-MM-` dokümanlarında kalır, `YS-KY-PR-11` memnuniyet ve geri bildirim analizine odaklanır ve 10002'nin memnuniyet ölçümü prosedürünü (`YS-MM-PR-06`, 10002 8.3 şikâyetçi memnuniyeti bölümü) içine alır; `YS-MM-LS-07` ayrı kayıt olarak kalır. Sektörel KYS standartları (IATF 16949, AS9100, ISO 13485, ISO 22000) bu skill'in kapsamı dışındadır; ek şartlar yazılmaz, kullanıcıya bildirilir. Kurumsal şablon modları için `references/ideal-sablon.md` §7.

## Bunu düşünüyorsan dur

| Aklından geçen bahane | Gerçek |
|---|---|
| `"Açılış anketini ve plan onayını kullanıcının talimatı gereği atladım."` | Aciliyet baskısı K1/K2 kapılarını kaldırmaz; en az tek turluk kısa onay (kapsam + tasarım durumu + liste + logo) alınmadan hiçbir dosya üretilmez. |
| `"Üretim firması, tasarımı yoktur diye 8.3'ü hariç tuttum."` | Tasarım kuruluşa sorulur; kalıp, fikstür, reçete veya müşteriye özel uyarlama yapan kuruluş tasarım yapıyor olabilir. Hariç tutma `YS-KY-PL-00`'da gerekçelendirilir. |
| `"Riskler ve fırsatlar aynı tabloda, fırsatı negatif risk diye yazdım."` | 2026 6.1.2 ve 6.1.3 ayrı belirleme, analiz ve değerlendirme ister; `YS-KY-LS-02` ayrı sayfalarla kurulur. |
| `"Fason kaplamayı kapsam dışı bıraktım, bizim süreç değil."` | Dış kaynaklı süreç KYS'nin kontrolündedir (8.4.1 c); tedarik türü, kontrol türü ve kapsamıyla `YS-KY-PR-05` ve `YS-KY-LS-06`'da tanımlanır. |
| `"Kalibrasyon tarihlerini makul görünsün diye doldurdum."` | Gerçek veri uydurulmaz; kullanıcı verisi yoksa tarih alanları boş kalır, formül ondan sonra çalışır. |
| `"Memnuniyet anketi sonuçlarını sektör ortalamasıyla yazdım."` | Gerçekleşmemiş ölçüm kaydı üretilmez; satır boş veya `[ÖRNEK]` etiketlidir. |
| `"2026 madde numaralarını blog yazısından aldım."` | Madde numaraları `references/madde-4-10.md` ve ISO metniyle hizalıdır; teyitsiz TS terimi veya IAF tarihi kesin yazılmaz. |
| `"Kalite kültürünü politikaya bir cümleyle ekledim, yeter."` | 2026'da üst yönetimin teşvik eylemi, çalışan farkındalığı (7.3 e) ve izleme göstergesi de beklenir; içerik çıtası `references/icerik-rehberi.md` §2. |
| `"IATF müşterisi var, otomotiv ek şartlarını da yazdım."` | Sektörel standart şartları bu skill'in kapsamı dışındadır; yazılmaz, kullanıcıya bildirilir. |
| `"Logo yoksa varsayılan kimlikle üretelim."` | K1'de logo (PNG/JPEG) mutlaka sorulur; yoksa kullanıcıdan açık `logo_yok_onayi` alınır. |
| `"Planda yaklaşık 45–60 doküman demiştim."` | Planda `references/dokuman-listesi.md` kademe sütunundan sayılmış kesin liste verilir. |
| `"Tarama bloker verdi, --profil olmadan tarayayım."` | Tarama her zaman `--profil` ile çalışır; bulgular kaynak dokümanlardan kapatılır. |

## Çalışma ortamı

Platform yetenekleri (web araması, alt ajan / ayrı oturum yedek yolu, dosya yazma, kullanıcıya soru sorma, çıkış kodları `0`/`2`/`1`) için `references/calisma-ortami.md` dosyasını esas al. 9001 yürütmesine özgü kurallar:

- `scripts/` yolları bu `SKILL.md`'nin bulunduğu skill taban dizinine göredir; `cd` ile çalışma dizinini değiştirmeden betikleri doğrudan tam/göreli yolla çağır.
- Windows'ta Python komutu `py` (veya `python`), Linux/macOS'ta `python3` olabilir. Her betiği tekil komut olarak çalıştır; `&&`, `;`, `|` veya `>` ile zincirleme komut kurma.
- Çalışma zamanı bağımlılığı `python-docx` ve `openpyxl`'dir; El Kitabı (PowerPoint) `python-pptx==1.0.2`, logodan renk `Pillow` ister.
- Mevzuat künyelerini web erişimi varsa mevzuat.gov.tr üzerinden, IAF geçiş kararını ve TS EN ISO 9001:2026 yayımını belgelendirme kuruluşu veya TSE kaynağından teyit et; yoksa `[TEYİT]` etiketini koru.
- LibreOffice (`soffice`) yoksa görsel PDF kontrolünün yapılamadığını `OKUBENI.md` ve teslim özetinde açıkça belirt.

## Referans dosyaları

| Dosya | Ne zaman oku |
|---|---|
| `references/gorusme-rehberi.md` | Adım 1 başında — açılış soruları, tasarım/fason/özel proses kararları, baskı yönetimi, K2 plan kalıbı |
| `references/surec-temelli-yapi.md` | Adım 1'den önce — süreç, KPI, madde karşılığı, el kitabı, renk ve dil, isteğe bağlı profil alanları |
| `references/olcek-ve-bayraklar.md` | Adım 2–3 — Mikro/KOBİ/Kurumsal, `Z`/`M`/`İ`, özgüllük |
| `references/dokuman-listesi.md` | Adım 2 — kademe sütunlarına göre kesin kodlu liste, koşullu satırlar ve sayılar |
| `references/ideal-sablon.md` | Adım 2–3 — `YS-`/`YS-KY-` kodlama, tür profilleri, `karma`/`birebir` şablon |
| `references/kaynak-yazimi.md` | Adım 3 — `<KOD>.json` + `<KOD>.md` sözleşme/gövde kuralları |
| `references/madde-4-10.md` | Adım 3 — Madde 3–10 (2026 esas, 2015 karşılığı), Ek A yorumları, denetçi soruları |
| `references/surec-ve-risk.md` | Adım 3 — süreç envanteri ve etkileşim, risk ve fırsat yöntemi, hedef-gösterge-analiz zinciri, 6.3 |
| `references/mevzuat-kesisimi.md` | Adım 3 — tüketici, ürün güvenliği, ölçü aletleri ve ticari mevzuat; künye teyit kuralı |
| `references/gecis-2015-2026.md` | Hedef sürüm seçimi ve 2015 sertifikalı geçiş — madde madde farklar ve boşluk analizi |
| `references/icerik-rehberi.md` | Adım 3 — her KYS dokümanının gövde kalite çıtası ve örnekleri |
| `references/denetim-oz-kontrol.md` | Adım 4 — teslim öncesi öz kontrol (Bölüm G KYS) ve `OKUBENI.md` kalıbı |
| `references/denetci-rehberi.md` | Adım 4 — bağımsız denetim (2 aşama, Sert Ret, Kabul Kriterleri, JSON) |
| `references/calisma-ortami.md` | Ortam yetenekleri, alt ajansız yedek yol ve betik taşınabilirliği |
