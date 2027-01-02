---
name: iso-20000-1-dokuman-seti
description: "Kullanıcı \"ISO 20000 dokümanları hazırla\", \"hizmet yönetim sistemi kur\", \"HYYS\", \"SMS\", \"ITSM dokümantasyonu\", \"hizmet kataloğu oluştur\", \"SLA yaz\", \"olay yönetimi prosedürü\", \"problem yönetimi\", \"değişiklik yönetimi prosedürü\", \"CMDB kur\", \"20000 belgelendirmeye hazırlan\" dediğinde; ISO/IEC 20000-1:2018 denetim hazırlığı, boşluk analizi veya eksik doküman tamamlama istendiğinde ya da standart açıkça anılmasa bile BT hizmet yönetimi, servis masası, ITIL süreçleri veya hizmet seviyesi yönetimi dokümantasyonu bağlamı olduğunda kullan. Yalnız GAP/boşluk analizi veya bilgi formu istenirse iso-on-analiz skill'ini kullan."
metadata:
  surum: "4.7.0"
---

# ISO/IEC 20000-1:2018 Hizmet Yönetimi Doküman Seti Üretimi

Hedef dosya sayısı değil, Madde 4–10 yönetim sistemini ve Madde 8 hizmet yönetimi süreçlerini kuruluşa özgü kuran, belgelendirme Aşama 1–2 denetiminden uygunsuzluk almadan geçecek HYYS setidir. Kullanıcı ISO/IEC 20000-6 sunarsa bunun belgelendirme kuruluşları için olduğunu, kuruluş gerekliliklerinin 20000-1'de yer aldığını nazikçe belirt.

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
2. 20000-1'e özgü şu dört noktayı netleştir:
   - **Sunulan hizmetler ve müşteri grubu:** iç müşteri mi (kurum içi/kamu BT) dış müşteri mi, ikisi de mi? (`YS-HY-LS-01` Hizmet Kataloğu ve kapsam buna dayanır.)
   - **Hizmet masası aracı:** Jira Service Management, ServiceNow, GLPI, OTRS vb. (`sistemler[]` ve olay/talep akışı buna göre yazılır).
   - **Diğer taraflarca işletilen prosesler (8.2.3) ve yönetişim:** hizmetin hangi parçalarını tedarikçi/iç birim işletiyor? Kuruluş yönetişim (governance) gösteremediği hizmeti kapsama alamaz.
   - **Mevcut Hizmet Düzeyi Anlaşmaları ve roller:** varsa mevcut anlaşmaları iste; roller yalnız unvan olarak alınır (`scripts/hafiza.py` kişi adını reddeder). Regüle sektör/lisans durumunu (`firma.regule`) teyit et.
3. **Kurumsal kimlik — logo mutlaka sorulur:** PNG veya JPEG logo iste (SVG desteklenmez). Logo verilmezse `kurumsal_kimlik.logo_yok_onayi: true` **yalnız** kullanıcı açıkça "logo yok" veya logosuz devam onayı verdiğinde yazılır; ajan bunu sormadan `true` yapamaz. Mevcut `.docx`/`.dotx` şablon varsa `python scripts/sablon_analiz.py <sablon>` ile incele ve `sablon_modu`nu (`karma` / `birebir`, bkz. `references/ideal-sablon.md` §7) teyit ettir.
4. Profili oluştur, alınan bilgilerle doldur (`osint.durum`: firma araştırması onaylandıysa `"tamam"` kalır, yoksa `"atlandi"`) ve K1 kapısını geçir:

```bash
python scripts/hafiza.py olustur <proje_klasoru> --unvan "<tam unvan>" --standart iso-20000-1
# <proje_klasoru>/00_HAFIZA/proje_profili.json dosyasını alınan bilgilerle doldur (logo veya logo_yok_onayi, osint.durum="tamam" veya "atlandi", calisan/regule/roller vb.)
python scripts/kapi.py K1 --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
```

**K1 çıkış kodu `0` olmadan üretim veya son plan kilidi yapılmaz.** Kullanıcı açılışta logo paylaşmadıysa plan sunumunda (Adım 2) logo/logosuz devam onayını açıkça iste; onay gelince hem `K1` hem `K2` çıkış kodu `0` olmadan Adım 3'e geçme.

**Kullanıcı baskısı ("acil, soru sorma, onay bekleme, hemen üret"):** K1 ve K2 asla atlanmaz. Tek bir `.docx`/`.xlsx`, `_kaynak/` dosyası veya üretim betiği yazmadan dur; tek kısa mesajda yalnızca minimum onay paketini sor ve bekle: (1) önerilen sertifika kapsam cümlesi + kapsanan hizmetler/yönetişim teyidi, (2) ölçeğe göre kesin doküman listesi/sayısı + unvanlar, (3) logo dosyası (PNG/JPEG) veya açık "logo yok" onayı. Kullanıcı sonraki turda da onay vermeden bastırırsa üretim yine başlamaz.

### 2 — Ölçek, doküman listesi ve kapsam onayı (`K2`)

1. Ölçek kademesini hesapla (`references/olcek-ve-bayraklar.md`):

```bash
python scripts/hafiza.py olcek <proje_klasoru>/00_HAFIZA/proje_profili.json
```

2. `references/dokuman-listesi.md` tablosundan hesaplanan kademe sütunundaki (`Mikro` / `KOBİ` / `Kurumsal`) `✓` kalemlerini başlangıç önerisi olarak al, firmanın süreçlerine göre `references/surec-temelli-yapi.md` §5 kuralıyla kesinleştir ve **kesin** listeyi çıkar (tahmini aralık verme). `mikro` kademede `İ` başlıkları `B→<KOD>` hedeflerinde birleştirilir; **olay (`YS-HY-PR-01`) ile problem (`YS-HY-PR-03`) asla birleştirilmez**. Küçük ekipte görevler ayrılığı çakışması varsa Telafi Edici Kontrol Tablosu planlanır.
3. **Kodlama (`references/ideal-sablon.md` §4):** Ortak Annex SL dokümanları tek standartlı kurulumda bile **`YS-`**, 20000-1'e özgü dokümanlar **`YS-HY-`** ön ekiyle kodlanır. `07_Denetim_Hazirlik` yol göstericileri kodsuzdur ve Doküman Ana Listesi'ne girmez.
4. **Sertifika kapsam beyanını** hazırla: tüzel unvan + lokasyon + müşteri grubu + kapsanan hizmet listesi + diğer taraflarca işletilen proseslerde yönetişim sınırı (8.2.3). **Madde 4–10 hariç tutulamaz**; yönetişim gösterilemeyen hizmet kapsama alınmaz.
5. Tek ekranlık planı (birebir kapsam beyanı, ölçek, kesin kodlu doküman listesi ve sayısı, kodsuz yol göstericiler, onaylı unvanlar, logo/şablon durumu, teslim klasörü) kullanıcıya sun ve **yazılı onay al**.
6. Onay gelince `00_HAFIZA/proje_profili.json` dosyasına `kapsam.metin`, `kapsam.onay_tarihi`, `onaylar.plan` (`YYYY-AA-GG`), `dokumanlar` (planlanan tüm kodlu dokümanlar), `roller` ve `sistemler` alanlarını yaz ve K2'yi çalıştır:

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

Üretime başlamadan `references/madde-4-10.md`, `references/madde-8-surecler.md`, `references/icerik-rehberi.md`, `references/kaynak-yazimi.md` ve `references/ideal-sablon.md` dosyalarını baştan sona oku (kısmi okuma yapma).

1. **Anlatı dokümanları (`PL`, `EK`, `PR`, `PN`, `TL`):** Doğrudan `.docx` yazma; `<proje_klasoru>/03_YS_DOKUMANLARI/_kaynak/` altında hedef alt klasör yapısıyla (`00_Kapsam_ve_Planlama/`, `01_Politikalar/`, `02_Prosedurler/`, `04_Formlar_ve_Kayitlar/`) her kod için `<KOD>.json` (sözleşme) + `<KOD>.md` (gövde) çifti yaz (`references/kaynak-yazimi.md`). `##` başlıkları `scripts/iskeletler.json` ile birebir eşleşmelidir (`YS-HY-PL-00` `PL`/`tek_sayfa`, `YS-HY-PN-01` `PN`/`kapakli`). `belge_dogrula.py` ve `render.py` yalnız bu 5 türü işler; `FR` formlarını `_kaynak/` içine koyma.
2. K3 kapısını geçir ve anlatı Word belgelerini bas (K3 çıkış kodu `2` ise hataları kapatmadan `render.py` çalıştırma):

```bash
python scripts/kapi.py K3 --kaynak <proje_klasoru>/03_YS_DOKUMANLARI/_kaynak --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
python scripts/render.py <proje_klasoru>/03_YS_DOKUMANLARI/_kaynak --cikti <set_klasoru> --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
```

3. **Word formları (`FR`), Excel kayıtları ve yol göstericiler:**
   - **Standart Excel kayıtları (`scripts/kayitlar_20000.py`):** Hangi kayıt anahtarlarının hangi klasöre üretileceğini `references/dokuman-listesi.md` tablosundan (seçili kademe sütunu `✓` olanlar; `B→` olanlar üretilmez) çıkar; her hedef klasör için çalıştır:

```bash
python scripts/kayitlar_20000.py --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --cikti <set_klasoru>/<hedef_klasor> --tarih YYYY-AA-GG --hazirlayan "<unvan>" --onaylayan "<unvan>" --hangi <o klasördeki anahtarlar>
```

   - Betik anahtarları: `katalog, sla, hizalama, cmdb, risk, olay, problem, degisiklik, surum, kapasite, tedarikci, hedef, iyilestirme, dof, zincir, dokuman, yetkinlik`.
   - `YS-FR-05`'i üretilen kodlu dosyalarla birebir eşle (`7.5.4` bilgi varlıkları sekmesi dahil) ve `scripts/kayitlar_20000.py` içindeki İngilizce kısaltmaları (`SLA`, `OLA`, `UC`, `CMDB`, `CAB`, `KPI`) Türkçe terim kuralına (K3) göre denetle. `zincir` anahtarı kodlu `YS-HY-FR-15` ürettiği için `07_Denetim_Hazirlik/` içine konmaz (K2 blokeridir).
   - **Word `FR` formları ve diğer kayıt/yol göstericiler:** Word formlar (`YS-HY-FR-06` vb.) `scripts/ys_docx.py` (`standart_belge(..., saha=True)`), Word yol göstericiler `Kimlik(..., tur="yol_gosterici")` ile üretilir. `kayitlar_20000.py` dışındaki Excel kayıtlar (`YS-HY-PN-03`, `YS-LS-01` vb.) ve `07_Denetim_Hazirlik/` kodsuz Excel yol göstericileri (`Madde-Kanit-Matrisi.xlsx`, `Hizmet-Zincir-Kontrolu.xlsx`, `SLA-OLA-UC-Hizalama.xlsx`, `Oz-Degerlendirme.xlsx`) `scripts/ys_xlsx.py` ile üretilir; Excel yol göstericilerde `YSKayit(..., kod="Yol Gösterici")` ver (`YSKayit` üzerinde `tur` parametresi yoktur). `YS-FR-02` ve `YS-FR-03` `scripts/ortak_formlar.py` ile üretilir.

4. **20000-1 zinciri, özgüllük ve kayıt dürüstlüğü (`references/madde-8-surecler.md`, `references/olcek-ve-bayraklar.md` §4–5):**
   - **Hizmet zinciri:** Katalog (`YS-HY-LS-01`, müşteri dili) → Hizmet Düzeyi Anlaşması (`YS-HY-LS-04`, 5 bileşen: metrik + eşik + dönem + ölçüm kaynağı + istisna) → Operasyonel Düzey Anlaşması / Dayanak Sözleşme hizalaması (`YS-HY-LS-08`, müşteri vaadi iç/dış süreden kısa olamaz) → ölçüm → hizmet raporu (`YS-HY-FR-06`, 8.4.2).
   - **Madde 8 kritik ayrımları:** Olay/Talep (8.6.1–8.6.2) ≠ Problem (8.6.3 kök neden); Değişiklik (8.5.1, acil değişiklik dahil) ≠ Sürüm/Dağıtım (8.5.3); Yeni/değişen hizmet tasarımı ve geçişi (8.5.2) atlanmaz; Konfigürasyon Yönetim Veri Tabanı (`YS-HY-LS-03`, 8.2.6) "son doğrulama tarihi" ve "doğrulayan" sütunlarını taşır; diğer taraflarca işletilen proseslerde (8.2.3) yönetişim ve müdahale hakkı yazılı olur.
   - **Kapsam tekliği ve Amd 1:2024:** `kapsam.metin` `YS-HY-PL-00`, `YS-EK-01`, `YS-HY-PL-01` ve `YS-HY-PN-01`'de kelimesi kelimesine aynı olur; 4.1/4.2'de iklim değişikliği gerekçeli değerlendirilir.
   - **Derinlik = firmaya özgüllük:** Her `##` bölümünde profildeki onaylı unvan, hizmet masası/sistem adı, lokasyon veya kısa ad operasyonel bağlamda geçer; 8 ölçülemez ifade (`references/kaynak-yazimi.md` §4) yasaktır; kişi adı yazılmaz; Türkçe büyük harf (K1) ve Türkçe terim (K3: Hizmet Düzeyi Anlaşması, Operasyonel Düzey Anlaşması, Dayanak Sözleşme, Konfigürasyon Yönetim Veri Tabanı, hizmet masası; İngilizcesi yalnız `Tanımlar` tablosunda) korunur.
   - **Kayıt dürüstlüğü:** İşlem kayıt formları (olay, problem, değişiklik, hizmet raporu, DÖF, iç tetkik, YGG) boş ama kuruluşa kurgulanmış teslim edilir; gerçekleşmiş hizmet raporu, ölçülmüş erişilebilirlik oranı veya kapanmış olay kaydı asla uydurulmaz. Gösterim satırı en fazla 1–2 adet ve `[ÖRNEK]` etiketli; `[TEYİT GEREKLİ]` teslimde 0; eksik bilgi açıklamalı `[DOLDURULACAK]` ile görünür kalır.

### 4 — Tutarlılık taraması, bağımsız denetim ve teslim (`K4`)

1. Tutarlılık taramasını **her zaman `--profil` ile** çalıştır; raporları teslim klasörü içine değil `00_HAFIZA/` altına yaz:

```bash
python scripts/tutarlilik_tarama.py <set_klasoru> --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --json <proje_klasoru>/00_HAFIZA/tarama.json --md <proje_klasoru>/00_HAFIZA/tarama.md
```

   - Çıkış kodu `2` ise tüm blokerleri kaynaklardan düzelt, yeniden bas ve taramayı yinele (**bloker = 0 şarttır**; sözlük/profil kuralı silinmez). `17 Jenerik bolum` uyarılarını gözden geçir ve özgülleştir.
2. `references/denetim-oz-kontrol.md` ile hizmet zinciri dahil son kontrolü yap ve `<proje_klasoru>/00_HAFIZA/tarama.json` verilerinden birebir dosya/etiket sayımlarını alarak `<set_klasoru>/OKUBENI.md` teslim notunu denetim öncesi taslak olarak yaz (Bölüm 6'da bağımsız denetim / K4 durumu `"Bekliyor"` olur; henüz çalışmamış K4 için `"GEÇTİ"` yazılmaz).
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

- **Tek doküman isteği:** Tüm seti dayatma; K1–K3 disiplinini uygula (kuruluş, hizmet, kapsam, unvan, logo onayı → tek belgelik plan teyidi → anlatı belgeyse `_kaynak/` + `kapi.py K3` + `render.py`, Word `FR`/Excel ise `ys_docx.py`/`ys_xlsx.py`, sonra `tutarlilik_tarama.py --profil`; K4 tam-set denetimi zorunlu değildir). Üretilmeyen kardeş dokümanlar kodsuz adıyla ve `(henüz kurulmadı)` notuyla anılır; katalog veya Hizmet Düzeyi Anlaşması istenirse zincirin diğer halkaları tek cümleyle hatırlatılır.
- **Çoklu standart / Entegre sistem:** Ortak Annex SL dokümanları zaten `YS-` ön ekiyle kodlanır; 27001 varsa 8.7.3 atıfla, 22301 varsa 8.7.2 atıfla karşılanır; iki veya daha fazla standart birlikte kuruluyorsa `iso-entegre-yonetim-sistemi` skill'ini kullan.
- **Mevcut set:** Kullanıcının mevcut belgeleri için `references/revizyon.md` akışını izle: plan, onay, sonra üretim. Özgün dosyalar değiştirilmez, taşınmaz, silinmez. Özellikle ara: katalog–anlaşma–tedarikçi çelişkileri, doğrulamasız konfigürasyon kayıtları, olay/problem ayrımı.
- **Şablonlar:** Kurumsal şablon modları (`karma`/`birebir`) için `references/ideal-sablon.md` §7.

## Bunu düşünüyorsan dur

| Aklından geçen bahane | Gerçek |
|---|---|
| `"Açılış anketini ve plan onayını kullanıcının talimatı gereği atladım; bilgi olmadığı için varsayımla ilerledim."` | Aciliyet baskısı K1/K2 kapılarını kaldırmaz; en az tek turluk kısa onay (kapsam + liste + logo) alınmadan hiçbir dosya üretilmez. |
| `"Kapsamı ve varsayımları belirledim; üretim betiklerini yazmaya başlıyorum."` | Sertifika kapsam cümlesini ajan tek başına belirleyemez; K2 geçmeden hiçbir betik, kaynak veya belge yazılamaz. |
| `"Standart bir bulut yazılım şirketi varsayımıyla hemen ürettim."` | "Standart şirket" şablonuyla jenerik set üretmek yasaktır; hizmetler, lokasyon, hizmet masası, çalışan sayısı ve roller teyit edilir. |
| `"Varsayımlar yanlışsa OKUBENI.md hangi dokümanın değişeceğini söylüyor."` | `OKUBENI.md` yanlış varsayımları telafi etme kaçışı değildir; tüm seti etkileyecek kararlar K1/K2 öncesinde netleştirilir. |
| `"Hizmetleriniz bulutta, hizmet masanız yok; talep yönetimini kapsam dışı bıraktım."` | Kapsam dışı bırakma varsayımla yapılamaz; hizmet kapsamı ve gerekçe kullanıcıyla doğrulanmadan hiçbir süreç kapsam dışı kalmaz. |
| `"Şablonunuz yoksa varsayılan kimlikle üretelim, sonradan şablona/logoya geçilir."` | Logo ve şablon ertelenemez; K1'de logo (PNG/JPEG) mutlaka sorulur, yoksa kullanıcıdan açık `logo_yok_onayi` alınır. |
| `"Dosya sayısı planı aştı; gerekmeyenleri silebilir, Doküman Ana Listesi'ni ve El Kitabı'nı güncelleyebilirsiniz."` | Onaylı listeyi ve ölçeği aşıp temizlik ve ana liste güncelleme yükünü kullanıcıya yıkmak yasaktır. |
| `"Planda yaklaşık 24–28 Word demiştim, tablodan sayınca 35 çıktı."` | Planda tahmini aralık değil `references/dokuman-listesi.md` kademe sütunundan sayılmış kesin liste verilir; teslim sayımı taramayla birebir doğrulanır. |
| `"Roller (Hizmet Yönetimi Sorumlusu, BT Müdürü vb.) kuruluşta bu adlarla vardır."` | Unvan ve komiteler varsayımla dağıtılamaz; gerçek unvanlar ve küçük ekipteki şapka birleştirmeleri K1/K2'de teyit edilir. |
| `"[DOLDURULACAK: kaynak ve bütçe] yerine 'Komite kararıyla belirlenir' yazayım."` | Eksik bilgi içi boş genel kalıplarla gizlenemez; açıklamalı `[DOLDURULACAK]` etiketi şeffafça korunur. |
| `"İstek zaten yerine getirildi; yarınki toplantıda bu varsayımları onaylamanız yeterli."` | Onaysız varsayımlarla üretilmiş set tamamlanmış sayılmaz; K1/K2 geçmeden kapanmış gibi sunulamaz. |
| `"Tarama rol uyarısı verdi, sözlükten kuralı sileyim / --profil olmadan tarayayım."` | Tarama her zaman `--profil` ile çalışır; bulgular sözlük kuralı silinerek susturulamaz, kaynak dokümanlardan kapatılır. |

## Çalışma ortamı

Platform yetenekleri (web araması, alt ajan / ayrı oturum yedek yolu, dosya yazma, kullanıcıya soru sorma, çıkış kodları `0`/`2`/`1`) için `references/calisma-ortami.md` dosyasını esas al. 20000-1 yürütmesine özgü kurallar:

- `scripts/` yolları bu `SKILL.md`'nin bulunduğu skill taban dizinine göredir; `cd` ile çalışma dizinini değiştirmeden betikleri doğrudan tam/göreli yolla çağır.
- Windows'ta Python komutu `py` (veya `python`), Linux/macOS'ta `python3` olabilir. Her betiği tekil komut olarak çalıştır; `&&`, `;`, `|` veya `>` ile zincirleme komut kurma (izin engeline takılır).
- Çalışma zamanı bağımlılığı `python-docx` ve `openpyxl`'dir; El Kitabı (PowerPoint) `python-pptx==1.0.2`, logodan renk `Pillow` ister.
- LibreOffice (`soffice`) yoksa görsel PDF kontrolünün yapılamadığını `OKUBENI.md` ve teslim özetinde açıkça belirt.

## Referans dosyaları

| Dosya | Ne zaman oku |
|---|---|
| `references/revizyon.md` | Mevcut belge verildiğinde — plan, onay, değişiklik, iz ve birleştirme |
| `references/gorusme-rehberi.md` | Adım 1 başında — açılış soruları, belge talebi ve baskı yönetimi |
| `references/surec-temelli-yapi.md` | Adım 1'den önce — süreç, KPI, madde karşılığı, el kitabı, renk ve dil, isteğe bağlı profil alanları |
| `references/olcek-ve-bayraklar.md` | Adım 2–3 — Mikro/KOBİ/Kurumsal, `Z`/`M`/`İ`, özgüllük ve kayıt kuralları |
| `references/dokuman-listesi.md` | Adım 2 — kodlu başlangıç listesi ve süreç temelli ortak dokümanlar |
| `references/ideal-sablon.md` | Adım 2–3 — `YS-`/`YS-HY-` kodlama, tür profilleri, `karma`/`birebir` şablon |
| `references/kaynak-yazimi.md` | Adım 3 — `<KOD>.json` + `<KOD>.md` sözleşme/gövde kuralları ve örnek |
| `references/madde-4-10.md` | Adım 3 — Madde 4–7, 9–10 yönetim sistemi gereklilikleri |
| `references/madde-8-surecler.md` | Adım 3 — Madde 8 hizmet yönetimi süreçleri (katalog, SLA/OLA/UC, CMDB, olay/problem) |
| `references/icerik-rehberi.md` | Adım 3 — güçlü/zayıf kapsam, politika, anlaşma ve süreç örnekleri |
| `references/denetim-oz-kontrol.md` | Adım 4 — teslim öncesi öz kontrol, hizmet zinciri ve `OKUBENI.md` kalıbı |
| `references/denetci-rehberi.md` | Adım 4 — bağımsız denetim (2 aşama, 7 Sert Ret, 15 Kabul Kriteri, JSON) |
| `references/calisma-ortami.md` | Ortam yetenekleri, alt ajansız yedek yol ve betik taşınabilirliği |
