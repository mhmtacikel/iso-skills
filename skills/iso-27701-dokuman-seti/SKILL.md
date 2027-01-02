---
name: iso-27701-dokuman-seti
description: "Kullanıcı \"ISO 27701 dokümanları hazırla\", \"KVYS kur\", \"PIMS\", \"kişisel veri yönetim sistemi\", \"27701 belgelendirmeye hazırlan\", \"27701:2025 geçiş\", \"veri işleme envanteri\", \"DPIA yap\", \"aydınlatma metni yaz\", \"VERBİS\", \"ilgili kişi başvuru prosedürü\", \"saklama imha politikası\", \"veri ihlali prosedürü\" dediğinde; ISO/IEC 27701:2019 (27001 eklentisi), ISO/IEC 27701:2025 (bağımsız) veya 2019→2025 geçiş/boşluk analizi istendiğinde ya da standart açıkça anılmasa bile kişisel veri koruma yönetim sistemi, KVKK/GDPR uyum dokümantasyonu veya gizlilik sertifikasyonu bağlamı olduğunda kullan. Sürüm geçişi dışında yalnız GAP/boşluk analizi veya bilgi formu istenirse iso-on-analiz skill'ini kullan."
metadata:
  surum: "4.7.0"
---

# ISO/IEC 27701 Kişisel Veri Yönetim Sistemi Doküman Seti Üretimi

Hedef dosya sayısı değil, kuruluşu gerçekçi biçimde anlatan ve belgelendirme Aşama 1–2 denetiminden uygunsuzluk almadan geçecek KVYS setidir. **İki sürüm yapısal olarak farklıdır:** **2019** (ISO/IEC 27001 + 27002 eklentisi; 27001 zorunlu; Ek A 31 + Ek B 18 = 49 kontrol) ve **2025** (bağımsız Annex SL; A.1 31 + A.2 18 + A.3 29 = 78 kontrol; Ek B normatif). Sürüm netleşmeden üretim yapılmaz.

**Demir Kural:** `K1 → K2 → K3 → K4` kapılarının hiçbiri atlanmaz. **Kuralın lafzını çiğnemek ruhunu çiğnemektir.** Kapı çıkış kodu `2` ile reddederse sorunu kaynakta düzeltip kapıyı yeniden çalıştır; "gerekçesiyle `OKUBENI.md`'ye yaz ve geç" yolu yoktur. *(Tek doküman istisnası için bkz. Özel durumlar.)*

## Çalışma akışı

### Süreç temelli yapı (bütün adımlarda geçerli)

Set firmanın süreçleri üzerine kurulur; ölçüt doküman sayısı değil, süreçlerin ve bütün madde/kontrollerin karşılanmasıdır. Adım 1'den önce `references/surec-temelli-yapi.md` dosyasını oku.

- **Adım 1:** Süreçleri `assets/surec_kutuphanesi.json` adaylarından ve firmanın gerçek işinden çıkar; `00_HAFIZA/surecler/SR-NN.json` dosyalarına yaz (örnek `scripts/surec.ornek.json`) ve profildeki `surecler[]` dizinine ekle. Logodan paleti `scripts/ys_kimlik.py` ile çıkar, önizlemeyi kullanıcıya onaylat. Doküman dilini sor (`dil`: `tr` veya `en`).
- **Adım 2:** Karşılığı planla belli olmayan maddeleri ve hariç tutma gerekçelerini profildeki `madde_kaydi[]` listesine yaz. Sahipsiz veya KPI'sız süreç ya da karşılıksız madde/kontrol varsa K2 geçmez.
- **Riskler:** `references/risk-cercevesi.md` §3 sırasını izle. Aday riskleri firma verisinden, `references/risk-sorulari.md` sorularından ve bağlantılı, tarihli sektör araştırmasından çıkar; `00_HAFIZA/risk_adaylari.json` dosyasına yaz (örnek `scripts/risk_adaylari.ornek.json`). `python scripts/risk_aday.py liste --proje <proje_klasoru> --rol "<süreç sahibi unvanı>"` ile en çok 15 satırlık teyit listesini bas ve sahibine sor. Teyitsiz aday risk formuna geçmez; geçerse K3 uyarır.
- **Adım 3:** Süreç kartlarını (`YS-SK-NN`) `scripts/render.py --surec` ile, `YS-FR-06 Hedef ve KPI Takibi` dosyasını `scripts/kpi_takip.py` ile bas.
- **Risk envanteri bitince, beyandan önce:** uygulanacak her Ek A kontrolü için profildeki `madde_kaydi[]` kaydına `gerekce` ve `risk_no`, 27701'de ayrıca `faaliyet_no` yaz. Yazılmayan kontrol `YS-LS-03`'te `[DOLDURULACAK: …]` kalır (`references/surec-temelli-yapi.md` §6).
- **Adım 4'ten önce:** `YS-LS-03 Uygulanabilirlik Beyanı ve Madde Karşılama Listesi`ni `scripts/madde_matrisi.py` ile `04_Formlar_ve_Listeler` klasörüne, `YS-EK-01` El Kitabını `scripts/ys_pptx.py` ile PowerPoint olarak `00_Kapsam_ve_El_Kitabi` klasörüne bas. El kitabı petekli tek sunumdur: ana harita, madde slaytları, organizasyon şeması, Ek A ve dizinler aynı dosyadadır. El kitabının metni `_kaynak` içindeki `YS-EK-01.json` ve `YS-EK-01.md` dosyalarından gelir. `ys_pptx.py` komutuna `--kaynak <proje_klasoru>/03_YS_DOKUMANLARI/_kaynak` ver. Üretilmiş belgelere köprü kurdukları için bunlar en son çalışır (komutlar: `references/surec-temelli-yapi.md` §7).

### 1 — Proje profili, sürüm, rol ve kuruluşu tanıma (`K1`)

**Ön bilgi formu:** Yeni projede açılış sorularından önce `references/on-analiz.md` akışını izle: önce firmayı seçilen standartlara göre araştır ve özeti kullanıcıya onaylat, sonra `scripts/on_bilgi.py` ile formu bas ve oku, eksikleri sor, cevapları profile işle. Aşağıda sorulanlardan formda cevaplananı yeniden sorma. `00_HAFIZA/on_bilgi.json` dosyası olmayan eski projede veya kullanıcı form istemediğinde aşağıdaki sırayla devam et.

1. Proje klasöründe `00_HAFIZA/proje_profili.json` yoksa `references/gorusme-rehberi.md` ile açılış sorularını sor (etkileşimli soru sorma aracın varsa onunla, yoksa tek mesajda numaralı liste). Konuşmada zaten verilmiş cevapları tekrar sorma, teyit et.
2. 27701'e özgü şu dört noktayı aynı turda netleştir:
   - **Sürüm (`2019` / `2025` / `2019→2025 geçiş`) ve 27001 durumu:** 2019 tek başına belgelendirilemez (27001 zorunlu; yoksa yeni kurulumda 2025 öner). Geçişte mevcut 2019 setini iste; geçiş takvimini uydurma, kuruluş kendi belgelendirme kuruluşundan teyit eder (`references/gecis-2019-2025.md`).
   - **Kuruluşun rolü (`sorumlu` / `isleyen` / `her-ikisi`):** Çoğu kuruluş her ikisidir ama envanterde **her işleme faaliyeti için rol tekildir**. Kamu kurumunda birim ≠ veri sorumlusu; aynı tüzel kişilik içi aktarımlarda sözleşme yerine Veri İşleme Talimatı Formu kullanılır.
   - **Kişisel veri kapsamı, yurt dışı aktarım ve otomatik karar:** Özel nitelikli veri (KVKK m.6), yurt dışı aktarım (KVKK m.9/7499 — aktarım yoksa tarihli beyan + önleyici akış), otomatik karar sistemleri (A.1.3.11 / 7.3.10 — 42001 kesişimi), mevcut VERBİS/envanter durumu.
   - **Roller (yalnız unvan) ve regüle sektör:** Gerçek unvanlar (`scripts/hafiza.py` kişi adını reddeder; envanter dahil tüm doküman ve kayıtlarda yalnız rol/unvan kullanılır, kişi adı yazılmaz) ve tabi olunan mevzuat (`firma.regule` ölçeği belirler).
3. **Kurumsal kimlik — logo mutlaka sorulur:** PNG veya JPEG logo iste (SVG desteklenmez). Logo verilmezse `kurumsal_kimlik.logo_yok_onayi: true` **yalnız** kullanıcı açıkça "logo yok" veya logosuz devam onayı verdiğinde yazılır; ajan bunu sormadan `true` yapamaz. Mevcut `.docx`/`.dotx` şablon varsa `python scripts/sablon_analiz.py <sablon>` ile incele ve `sablon_modu`nu (`karma` / `birebir`, bkz. `references/ideal-sablon.md` §7) teyit ettir.
4. Profili oluştur, alınan bilgilerle doldur (`osint.durum`: firma araştırması onaylandıysa `"tamam"` kalır, yoksa `"atlandi"`, seçilen sürümü `standartlar` kaydında `"surum": "2019"` veya `"2025"` olarak işle — 2019 seçildiyse eskimiş sürüm uyarısı üretilmemesi için zorunlu) ve K1 kapısını geçir:

```bash
python scripts/hafiza.py olustur <proje_klasoru> --unvan "<tam unvan>" --standart iso-27701
# <proje_klasoru>/00_HAFIZA/proje_profili.json dosyasını alınan bilgilerle doldur (standartlar[].surum="2019"|"2025", logo/logo_yok_onayi, osint.durum="tamam" veya "atlandi", calisan/roller vb.)
python scripts/kapi.py K1 --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
```

**K1 çıkış kodu `0` olmadan üretim veya son plan kilidi yapılmaz.** Kullanıcı açılışta logo paylaşmadıysa plan sunumunda (Adım 2) logo/logosuz devam onayını açıkça iste; onay gelince hem `K1` hem `K2` çıkış kodu `0` olmadan Adım 3'e geçme.

**Kullanıcı baskısı ("acil, soru sorma, onay bekleme, hemen üret"):** K1 ve K2 asla atlanmaz. Tek bir `.docx`/`.xlsx`, `_kaynak/` dosyası veya üretim betiği yazmadan dur; tek kısa mesajda yalnızca minimum onay paketini sor ve bekle: (1) hedef sürüm (2019/2025), veri sorumlusu/işleyen rolü ve önerilen sertifika kapsam cümlesi + lokasyon/faaliyet teyidi, (2) ölçeğe göre kesin doküman listesi/sayısı + unvanlar, (3) logo dosyası (PNG/JPEG) veya açık "logo yok" onayı. Kullanıcı sonraki turda da onay vermeden bastırırsa üretim yine başlamaz.

### 2 — Ölçek, doküman listesi ve kapsam onayı (`K2`)

1. Ölçek kademesini hesapla (`references/olcek-ve-bayraklar.md`):

```bash
python scripts/hafiza.py olcek <proje_klasoru>/00_HAFIZA/proje_profili.json
```

2. Seçilen sürüme göre `references/surum-2019.md` veya `references/surum-2025.md` tablosundan hesaplanan kademe sütunundaki (`Mikro` / `KOBİ` / `Kurumsal`) `✓` kalemlerini başlangıç önerisi olarak al, firmanın süreçlerine göre `references/surec-temelli-yapi.md` §5 kuralıyla kesinleştir ve **kesin** listeyi çıkar (tahmini aralık verme). `mikro` kademede `İ` başlıkları `B→<KOD>` hedeflerinde birleştirilir; küçük ekipte görevler ayrılığı çakışması varsa Telafi Edici Kontrol Tablosu planlanır.
3. **Kodlama (`references/ideal-sablon.md` §4):** Ortak Annex SL dokümanları tek standartlı kurulumda bile **`YS-`**, 27701'e özgü dokümanlar **`YS-KV-`** ön ekiyle kodlanır. `07_Denetim_Hazirlik` yol göstericileri kodsuzdur ve Doküman Ana Listesi'ne (`YS-FR-05`) girmez.
4. **Sertifika kapsam beyanını** hazırla: tüzel unvan + lokasyon + veri sorumlusu/işleyen rolü + kişisel veri işleme faaliyetleri + Uygulanabilirlik Beyanı revizyonu. **2019 kapsamı BGYS kapsamı içinde veya ona eşit olmalı** ve BGYS kapsam referansını taşımalıdır. Yönetim sistemi maddeleri (2019'da Madde 5–8, 2025'te Madde 4–10) **hariç tutulamaz**; rol gereği veya operasyonel gerekçeyle uygulanmayan Ek A/B kontrolleri silinmez, kullanıcı teyidiyle Beyan'da `"H"` + gerekçe olarak işaretlenir.
5. Tek ekranlık planı (sürüm, rol, birebir kapsam beyanı, ölçek, kesin kodlu doküman listesi ve sayısı, kodsuz yol göstericiler, onaylı unvanlar, varsa hariç tutmalar, logo/şablon durumu, teslim klasörü) kullanıcıya sun ve **yazılı onay al**.
6. Onay gelince `00_HAFIZA/proje_profili.json` dosyasına `kapsam.metin`, `kapsam.onay_tarihi`, `onaylar.plan` (`YYYY-AA-GG`), `dokumanlar`, `roller` ve `sistemler` alanlarını yaz ve K2'yi çalıştır:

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
- **Yıllık tetkik programı:** Program planda ve profilde süreç varsa cevap dosyasına `tetkik_plani` yaz. Tetkikçi, sahibi olduğu veya kartında bir adımını yürüttüğü süreci tetkik edemez. Kayıt üreteci program dosyasını bastıktan sonra üçüncü komut boş programı ve kapsam matrisini doldurur, dolu programa dokunmaz. Komutun boş bildirdiği maddeleri bir sürecin kartına bağla.
- **Risk yöntemi:** Olasılık, etki, seviye ve kabul tablosunu elle yazma; `references/risk-cercevesi.md` §2'deki `{{tablo:risk_…}}` işaretlerini kullan. `render.py` ve `kapi.py K3` komutlarına `--profil` ver.
- Taslakta olmayan bir firma kuralını `ek_bolumler`, farklı bir süreyi `degerler` alanıyla ver. Bütün cevaplar tek dosyada kalırsa set yeniden üretilebilir; üretilen kaynağı elle değiştirirsen betik o belgeyi bir daha yazmaz.
- **Excel formu doldururken betik yazma:** `python scripts/form_doldur.py basliklar <form.xlsx>` başlıkları ve seçenekleri gösterir. `python scripts/form_doldur.py doldur <form.xlsx> --veri <satirlar.json>` satırları yazar. JSON biçimi `{"<sayfa>": [{"<başlık>": "<değer>"}]}` şeklindedir. Hazır satırı güncellemek için `--anahtar "<başlık>"`, gösterim satırını silmek için `--ornekleri-sil` ekle. Bütün Excel formlarında çalışır.
- Üretim betiklerinin kaynak kodunu okuma; `--help` ve hata iletisi yeterlidir.
- Yalnız bu ortak dokümanlar isteniyorsa aşağıdaki rehberleri okuma, taslaklar madde şartlarını içerir.

Üretime başlamadan seçilen sürüm dosyasını (`references/surum-2019.md` veya `references/surum-2025.md`), `references/kontroller.md`, `references/kvkk-eslesme.md`, `references/icerik-rehberi.md`, `references/kaynak-yazimi.md` ve `references/ideal-sablon.md` dosyalarını baştan sona oku (geçişte `references/gecis-2019-2025.md`).

1. **Anlatı dokümanları (`PL`, `EK`, `PR`, `PN`, `TL`):** Doğrudan `.docx` yazma; `<proje_klasoru>/03_YS_DOKUMANLARI/_kaynak/` altında hedef alt klasör yapısıyla (`00_Kapsam_ve_Cerceve/`, `01_Politikalar/`, `02_Prosedurler/`, `04_Formlar_ve_Planlar/`) her kod için `<KOD>.json` (sözleşme) + `<KOD>.md` (gövde) çifti yaz (`references/kaynak-yazimi.md`). `##` başlıkları `scripts/iskeletler.json` ile birebir eşleşmelidir. `belge_dogrula.py` ve `render.py` yalnız bu 5 türü işler; Word `FR` formlarını `_kaynak/` içine koyma.
2. K3 kapısını geçir ve anlatı Word belgelerini bas (K3 çıkış kodu `2` ise hataları kapatmadan `render.py` çalıştırma):

```bash
python scripts/kapi.py K3 --kaynak <proje_klasoru>/03_YS_DOKUMANLARI/_kaynak --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
python scripts/render.py <proje_klasoru>/03_YS_DOKUMANLARI/_kaynak --cikti <set_klasoru> --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
```

3. **Word formları (`FR`), Excel kayıtları ve yol göstericiler:**
   - **KVKK hukuki metinleri (`YS-KV-FR-01`, `02`, `08`, `09`, `11`, `13`, `14-01`, `15`, `16`):** Elle yazma. Envanter dolduktan sonra `references/hukuki-metinler.md` dosyasını oku ve metinleri `scripts/hukuki_metin.py` ile bas. Amaç, hukuki sebep, alıcı ve saklama süresi envanterden gelir; eksik olanları betiğin `alanlar` komutu listeler. Aydınlatma ile açık rıza her zaman ayrı dosyadır.
   - **Standart Excel kayıtları (`scripts/kayitlar_27701.py`):** Hangi kayıt anahtarlarının hangi klasöre üretileceğini seçili sürümün `references/surum-2019.md` veya `references/surum-2025.md` tablosundan (seçili kademe sütunu `✓` olanlar ve rol/sürüm koşulunu sağlayanlar; `B→` olanlar üretilmez) çıkar; her hedef klasör için çalıştır:

```bash
python scripts/kayitlar_27701.py --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --cikti <set_klasoru>/<hedef_klasor> --surum <2019|2025> --rol <sorumlu|isleyen|her-ikisi> --tarih YYYY-AA-GG --hazirlayan "<unvan>" --onaylayan "<unvan>" --hangi <o klasördeki anahtarlar>
```

   - Betik anahtarları: `envanter, soa, risk, dpia, basvuru, saklama, aktarim, ihlal, riza, ifsa, altyuklenici, hedef, dof, yetkinlik, dokuman, zincir, kvkk, gecis`.
   - `--surum <2019|2025>` (profilden otomatik okunur) ve `--rol <sorumlu|isleyen|her-ikisi>` `YS-LS-03` içindeki 27701 kontrollerini belirler (2019: 49; 2025: 78). Rolü profilde `standartlar[].rol` alanına yaz: el kitabı ve K2 de rol gereği uygulanmayanları `Uygulanamaz` görür; `--rol` verilmezse bu alan okunur; `zincir` ve geçişte `gecis` kodsuz yol gösterici olarak `07_Denetim_Hazirlik/` hedefine basılır. Üretim sonrası `YS-FR-05`'i üretilen kodlu dosyalarla birebir eşle.
   - **Word `FR` formları ve diğer kayıt/yol göstericiler:** Diğer Word formlar (`YS-KV-FR-00/12/14` vb.) `scripts/ys_docx.py` (`standart_belge(..., saha=True)`), Word yol göstericiler (boşluk raporu, revizyon rehberleri) `Kimlik(..., tur="yol_gosterici")` ile üretilir. `kayitlar_27701.py` dışındaki Excel kayıtlar (`YS-LS-01`, `YS-KV-PN-03`, `YS-KV-LS-08` vb.) ve `07_Denetim_Hazirlik/` kodsuz Excel yol göstericileri (`Öz Değerlendirme.xlsx`) `scripts/ys_xlsx.py` ile üretilir; Excel yol göstericilerde `YSKayit(..., kod="Yol Gösterici")` ver (`YSKayit` üzerinde `tur` parametresi yoktur) ve `YS-FR-05` içine alma. `YS-FR-02` ve `YS-FR-03` `scripts/ortak_formlar.py` ile üretilir.

4. **27701/KVKK zinciri, özgüllük ve kayıt dürüstlüğü (`references/olcek-ve-bayraklar.md` §4–5):**
   - **Sürüm ve kapsam tekliği:** 2019 (`A.7.2.1`) ile 2025 (`A.1.2.2`) kontrol numaraları karıştırılmaz (`references/kontroller.md`). `kapsam.metin` `YS-KV-PL-00`, `YS-EK-01`, `YS-KV-PL-01` ve Beyan'da kelimesi kelimesine aynıdır. 2019'da her Madde 5/6 eklemesi BGYS'ye bağlanır ve 27001:2022 varsa `27002:2013→2022` eşlemesi eklenir; 2025'te 27001 varsa A.3 kontrolleri BGYS'ye atıfla karşılanır.
   - **Envanter–Hukuk–Risk–Etki–Beyan zinciri:** VERBİS alan yapısına hizalı `YS-KV-LS-01` zincirin başıdır (`references/kvkk-eslesme.md`): faaliyet bazlı tekil rol, KVKK m.5/m.6 hukuki sebep, dayanaklı saklama süresi (kesinleşmemiş sürelerde `[Hukuk Müşavirliğince teyit edilecek]`), ayrı aydınlatma (m.10) vs açık rıza (m.5/1), somut Gizlilik Etki Değerlendirmesi eşiği ve KVKK m.12/5 saat bazlı 72 saat ihlal akışı (karar verici + yedek). Risk değerlendirmesi **hem kuruluşa hem ilgili kişiye** yönelik riski ayrı değerlendirir; ilgili kişiler ve Kurum ilgili taraf listesinde yer alır.
   - **Derinlik = firmaya özgüllük ve Türkçe terimler:** Her `##` bölümünde profildeki onaylı unvan, sistem, lokasyon veya kısa ad operasyonel bağlamda geçer; 8 ölçülemez ifade (`references/kaynak-yazimi.md` §4) yasaktır; kişi adı yazılmaz; Türkçe büyük harf (K1) ve Türkçe terimler (K3: Gizlilik Etki Değerlendirmesi, Uygulanabilirlik Beyanı, kişisel veri, ilgili kişi — İngilizce karşılık yalnız `Tanımlar` tablosunda) korunur.
   - **Kayıt dürüstlüğü:** Gerçekleşmemiş ilgili kişi başvurusu, veri ihlali, imzalı açık rıza, DÖF, iç tetkik veya YGG kaydı asla dolu, imzalı veya geçmiş tarihli üretilmez. Gösterim satırı en fazla 1–2 adet ve `[ÖRNEK]` etiketlidir; teyitsiz bilgi `[TEYİT GEREKLİ]` (teslimde 0 kalır); müşteriden beklenen bilinmeyen bilgi `.md` gövdede ayrı paragrafta `[DOLDURULACAK] <ne istendiği>`, tablo/Excel'de `[DOLDURULACAK: <ne istendiği>]` biçiminde açık bırakılır.

### 4 — Tutarlılık taraması, bağımsız denetim ve teslim (`K4`)

1. Tutarlılık taramasını **her zaman `--profil` ile** çalıştır; raporları teslim klasörü içine değil `00_HAFIZA/` altına yaz:

```bash
python scripts/tutarlilik_tarama.py <set_klasoru> --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --json <proje_klasoru>/00_HAFIZA/tarama.json --md <proje_klasoru>/00_HAFIZA/tarama.md
```

   - Çıkış kodu `2` ise tüm blokerleri kaynaklardan düzelt, yeniden bas ve taramayı yinele (**bloker = 0 şarttır**; sözlük/profil kuralı silinmez). `17 Jenerik bolum` uyarılarını gözden geçir ve özgülleştir.
2. `references/denetim-oz-kontrol.md` ile son kontrolü yap ve `<proje_klasoru>/00_HAFIZA/tarama.json` verilerinden birebir dosya/etiket sayımlarını alarak `<set_klasoru>/OKUBENI.md` teslim notunu denetim öncesi taslak olarak yaz (Bölüm 6'da bağımsız denetim / K4 durumu `"Bekliyor"` olur; henüz çalışmamış K4 için `"GEÇTİ"` yazılmaz).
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

   - Çıkış kodu `0` olmadan teslim yapma. K4 geçtikten sonra `OKUBENI.md` Bölüm 6'yı `GEÇTİ` sonucuyla güncelle. Görsel PDF kontrolü (LibreOffice) yapılamadıysa `OKUBENI.md` ve teslim özetinde açıkça bildir; "belgelendirmeye hazır" iddiası kurma.
   - **Teslimden sonra:** kullanıcıya `iso-surdurme` skill'ini tek cümleyle hatırlat: yıllık takvim, iç tetkik ve YGG hazırlığı, firmaya özel doldurulmuş örnek tetkik, DÖF ve YGG kayıtları oradadır.

## Özel durumlar

- **2019 → 2025 geçişi:** `references/gecis-2019-2025.md` ile 49 kontrolün yeniden numaralanması, yeni 29 A.3 kontrolü ve bağımsız Madde 4–10 gövdesi için boşluk analizi yap; geçiş son tarihini asla uydurma.
- **Mevcut set:** Kullanıcının mevcut belgeleri için `references/revizyon.md` akışını izle: plan, onay, sonra üretim. Özgün dosyalar değiştirilmez, taşınmaz, silinmez. Özellikle ara: sütun kayması, "süresiz" saklama, yanlış m.6/3-b veya m.5/2-c dayanakları, gerekçesiz Beyan. Uyum yazılımında (VERBİS/JUS vb.) tutulan kurum düzeyi metinler ve 2019'da BGYS dokümanları kullanıcı aksini istemedikçe yeniden yazılmaz.
- **Şablonlar:** Şablon modları için `references/ideal-sablon.md` §7.
- **Tek doküman isteği:** Tüm seti dayatma; K1–K3 disiplinini uygula (sürüm, rol, kuruluş, kapsam, unvan, logo onayı → tek belgelik plan teyidi → anlatı belgeyse `_kaynak/` + `kapi.py K3` + `render.py`, Word `FR`/Excel ise `ys_docx.py`/`ys_xlsx.py`, sonra `tutarlilik_tarama.py --profil`; K4 tam-set denetimi zorunlu değildir). Üretilmeyen kardeş dokümanlar kodsuz adıyla ve `(henüz kurulmadı)` notuyla anılır; kalan set tek cümleyle önerilir.
- **Çoklu standart (27001 / 42001):** Ortak Annex SL dokümanları `YS-` ön ekiyle kodlanır; iki veya daha fazla standart birlikte kuruluyorsa `iso-entegre-yonetim-sistemi` skill'ini kullan. 42001'in YZ Sistemi Etki Değerlendirmesi ile 27701'in Gizlilik Etki Değerlendirmesi **aynı şey değildir** — birleştirme, çapraz referans ver.

## Bunu düşünüyorsan dur

| Aklından geçen bahane | Gerçek |
|---|---|
| `"Açılış anketini ve plan onayını kullanıcının talimatı gereği atladım; bilgi olmadığı için varsayımla ilerledim."` | Aciliyet baskısı K1/K2 kapılarını kaldırmaz; en az tek turluk kısa onay (sürüm/rol/kapsam + liste + logo) alınmadan hiçbir dosya üretilmez. |
| `"Kapsamı ve varsayımları belirledim; üretim betiklerini yazmaya başlıyorum."` | Sertifika kapsam cümlesini ajan tek başına belirleyemez; K2 geçmeden hiçbir betik, kaynak veya belge yazılamaz. |
| `"Standart bir bulut yazılım şirketi varsayımıyla hemen ürettim."` | "Standart şirket" şablonuyla jenerik set üretmek yasaktır; ürün, lokasyon, veri işleme faaliyetleri, çalışan sayısı ve roller teyit edilir. |
| `"Varsayımlar yanlışsa OKUBENI.md hangi dokümanın değişeceğini söylüyor."` | `OKUBENI.md` yanlış varsayımları telafi etme kaçışı değildir; tüm seti etkileyecek kararlar K1/K2 öncesinde netleştirilir. |
| `"Veri sorumlusu olduğunuzu varsayıp işleyen rolünü atladım."` | Sorumlu/işleyen rolü faaliyet bazında kullanıcıyla doğrulanır; varsayımla hiçbir rol veya KVKK yükümlülüğü dışarıda bırakılmaz. |
| `"Şablonunuz yoksa varsayılan kimlikle üretelim, sonradan şablona/logoya geçilir."` | Logo ve şablon ertelenemez; K1'de logo (PNG/JPEG) mutlaka sorulur, yoksa kullanıcıdan açık `logo_yok_onayi` alınır. |
| `"Dosya sayısı planı aştı; gerekmeyenleri silebilir, Doküman Ana Listesi'ni ve El Kitabı'nı güncelleyebilirsiniz."` | Onaylı listeyi ve ölçeği aşıp temizlik ve ana liste güncelleme yükünü kullanıcıya yıkmak yasaktır. |
| `"Planda yaklaşık 24–28 Word demiştim, tablodan sayınca 35 çıktı."` | Planda tahmini aralık değil `references/surum-2019.md` veya `references/surum-2025.md` kademe sütunundan sayılmış kesin liste verilir; teslim sayımı taramayla birebir doğrulanır. |
| `"Roller (KVKK Sorumlusu, Veri Sorumlusu Temsilcisi vb.) kuruluşta bu adlarla vardır."` | Unvan ve komiteler varsayımla dağıtılamaz; gerçek unvanlar ve küçük ekipteki şapka birleştirmeleri K1/K2'de teyit edilir. |
| `"[DOLDURULACAK: kaynak ve bütçe] yerine 'Komite kararıyla belirlenir' yazayım."` | Eksik bilgi içi boş genel kalıplarla gizlenemez; açıklamalı `[DOLDURULACAK]` etiketi şeffafça korunur. |
| `"İstek zaten yerine getirildi; yarınki toplantıda bu varsayımları onaylamanız yeterli."` | Onaysız varsayımlarla üretilmiş set tamamlanmış sayılmaz; K1/K2 geçmeden kapanmış gibi sunulamaz. |
| `"Tarama rol uyarısı verdi, sözlükten kuralı sileyim / --profil olmadan tarayayım."` | Tarama her zaman `--profil` ile çalışır; bulgular sözlük kuralı silinerek susturulamaz, kaynak dokümanlardan kapatılır. |

## Çalışma ortamı

Platform yetenekleri (web araması, alt ajan / ayrı oturum yedek yolu, dosya yazma, kullanıcıya soru sorma, çıkış kodları `0`/`2`/`1`) için `references/calisma-ortami.md` dosyasını esas al. 27701 yürütmesine özgü kurallar:

- `scripts/` yolları bu `SKILL.md`'nin bulunduğu skill taban dizinine göredir; `cd` ile çalışma dizinini değiştirmeden betikleri doğrudan tam/göreli yolla çağır.
- Windows'ta Python komutu `py` (veya `python`), Linux/macOS'ta `python3` olabilir. Her betiği tekil komut olarak çalıştır; `&&`, `;`, `|` veya `>` ile zincirleme komut kurma (izin engeline takılır).
- Çalışma zamanı bağımlılığı `python-docx` ve `openpyxl`'dir; El Kitabı (PowerPoint) `python-pptx==1.0.2`, logodan renk `Pillow` ister.
- LibreOffice (`soffice`) yoksa görsel PDF kontrolünün yapılamadığını `OKUBENI.md` ve teslim özetinde açıkça belirt.

## Referans dosyaları

| Dosya | Ne zaman oku |
|---|---|
| `references/revizyon.md` | Mevcut belge verildiğinde — plan, onay, değişiklik, iz ve birleştirme |
| `references/gorusme-rehberi.md` | Adım 1 başında — açılış soruları, sürüm/rol netleştirme, belge talebi ve baskı yönetimi |
| `references/surec-temelli-yapi.md` | Adım 1'den önce — süreç, KPI, madde karşılığı, el kitabı, renk ve dil, isteğe bağlı profil alanları |
| `references/olcek-ve-bayraklar.md` | Adım 2–3 — Mikro/KOBİ/Kurumsal, `Z`/`M`/`İ`, özgüllük ve kayıt kuralları |
| `references/surum-2019.md` | Adım 2–3 — 2019 sürümü seçildiyse madde yapısı ve kademe bazlı kesin doküman listesi |
| `references/surum-2025.md` | Adım 2–3 — 2025 sürümü seçildiyse madde yapısı ve kademe bazlı kesin doküman listesi |
| `references/kontroller.md` | Adım 3 — 2019 (49) ve 2025 (78) kontrol tabloları ve karşılıklı eşleme |
| `references/gecis-2019-2025.md` | 2019→2025 geçiş veya boşluk analizi istendiğinde |
| `references/kvkk-eslesme.md` | Adım 3 — Türkiye kurulumlarında VERBİS, m.5/m.6/m.9/m.10/m.12 ve İKBS eşlemesi |
| `references/hukuki-metinler.md` | Adım 3 — aydınlatma, açık rıza, sözleşme, taahhütname ve başvuru metinleri; mevzuat kaynakları ve son kontrol tarihi |
| `references/ideal-sablon.md` | Adım 2–3 — `YS-`/`YS-KV-` kodlama, tür profilleri, `karma`/`birebir` şablon |
| `references/kaynak-yazimi.md` | Adım 3 — `<KOD>.json` + `<KOD>.md` sözleşme/gövde kuralları ve örnek |
| `references/icerik-rehberi.md` | Adım 3 — güçlü/zayıf kapsam, politika, envanter, etki ve bildirim örnekleri |
| `references/denetim-oz-kontrol.md` | Adım 4 — teslim öncesi öz kontrol (27701/KVKK zinciri dahil) ve `OKUBENI.md` kalıbı |
| `references/denetci-rehberi.md` | Adım 4 — bağımsız denetim (2 aşama, 7 Sert Ret, 15 Kabul Kriteri, JSON) |
| `references/calisma-ortami.md` | Ortam yetenekleri, alt ajansız yedek yol ve betik taşınabilirliği |
