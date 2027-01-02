---
name: iso-50001-dokuman-seti
description: "Kullanıcı \"ISO 50001 dokümanları hazırla\", \"enerji yönetim sistemi kur\", \"EnYS\", \"enerji politikası yaz\", \"enerji gözden geçirmesi\", \"önemli enerji kullanımları\", \"enerji performans göstergesi\", \"enerji referans çizgisi\", \"enerji doküman setimi incele/yenile\", \"50001 belgelendirmeye hazırlan\" dediğinde; ISO 50001:2018 (+Amd 1:2024, TS EN ISO 50001) ve 5627 sayılı Enerji Verimliliği Kanunu kapsamlı enerji dokümantasyonu, mevcut enerji klasörünü yenileme veya enerji yönetim sistemi belgelendirme hazırlığı bağlamı olduğunda kullan. Yalnız GAP/boşluk analizi veya bilgi formu istenirse iso-on-analiz skill'ini kullan."
metadata:
  surum: "4.7.0"
---

# ISO 50001 Enerji Yönetim Sistemi (EnYS) Doküman Seti Üretimi ve Yenilenmesi

Hedef dosya sayısı değil; enerjinin çoğunun nereye gittiğini gösteren, iyileşmeyi hesapla kanıtlayan ve günlük işletmeye bağlanan bir EnYS setidir. Hedef sürüm **ISO 50001:2018 + Amd 1:2024**'tür. Her belge iki soruya firma verisiyle hizmet eder: enerjinin çoğu nereye gidiyor, iyileştiğimizi hangi hesapla gösteriyoruz?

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
2. Enerjiye ve Türk enerji mevzuatına özgü şu beş noktayı netleştir:
   - **Yasal yükümlülük** (tahmin etme, hesapla): son üç yılın ortalama tüketimi (TEP), inşaat alanı ve kuruluş türü `references/mevzuat-kesisimi.md` §2 eşikleriyle karşılaştırılır. Yükümlü kuruluş `mikro` kurulmaz: profilde `olcek` en az `"kobi"` yazılır, gerekçesi planda gösterilir.
   - **Sınır ve enerji türleri:** adresler, binalar, hatlar, araçlar; sınırdan giren bütün enerji türleri; ortak kullanılan veya kiracıya verilen enerji ve ayrıldığı sayaç.
   - **Veri durumu:** en az son 12 ayın faturaları, sayaç okumaları ve aynı dönemin üretim veya hizmet miktarları var mı; alt sayaç hangi sistemlerde var?
   - **Önem ölçütü:** varsayılan, toplam tüketimin %80'ini oluşturan kullanımlar ve iyileştirme potansiyeli yüksek olanlardır (`--esik 80`). Firmanın çalışan bir ölçütü varsa korunur (`references/enerji-gozden-gecirmesi.md` §3).
   - **Mevcut EnYS seti ve roller:** mevcut klasör varsa önce dosyaları incele (aşağıdaki Özel durumlar); roller yalnız unvan olarak alınır (`scripts/hafiza.py` kişi adını reddeder). Enerji yöneticisinin sertifikası, firma çalışanı olup olmadığı ve enerji yönetim ekibi netleştirilir.
3. **Kurumsal kimlik — logo mutlaka sorulur:** PNG veya JPEG logo iste (SVG desteklenmez). Logo verilmezse `kurumsal_kimlik.logo_yok_onayi: true` **yalnız** kullanıcı açıkça "logo yok" veya logosuz devam onayı verdiğinde yazılır; ajan bunu sormadan `true` yapamaz. Mevcut `.docx`/`.dotx` şablon varsa `python scripts/sablon_analiz.py <sablon>` ile incele ve `sablon_modu`nu (`karma` / `birebir`, bkz. `references/ideal-sablon.md` §7) teyit ettir.
4. Profili oluştur, alınan bilgilerle doldur (`osint.durum`: firma araştırması onaylandıysa `"tamam"` kalır, yoksa `"atlandi"`) ve K1 kapısını geçir:

```bash
python scripts/hafiza.py olustur <proje_klasoru> --unvan "<tam unvan>" --standart iso-50001
# <proje_klasoru>/00_HAFIZA/proje_profili.json dosyasını alınan bilgilerle doldur (firma.nace, yükümlü kuruluşta olcek, standartlar[0].surum="2018", logo/logo_yok_onayi, osint.durum="tamam" veya "atlandi", calisan/roller vb.)
python scripts/kapi.py K1 --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
```

**K1 çıkış kodu `0` olmadan üretim veya son plan kilidi yapılmaz.** Kullanıcı açılışta logo paylaşmadıysa plan sunumunda (Adım 2) logo/logosuz devam onayını açıkça iste.

**Kullanıcı baskısı ("acil, soru sorma, onay bekleme, hemen üret"):** K1 ve K2 asla atlanmaz. Tek bir `.docx`/`.xlsx`, `_kaynak/` dosyası veya üretim betiği yazmadan dur; tek kısa mesajda yalnız en az onay paketini sor ve bekle: (1) önerilen kapsam cümlesi + lokasyon + enerji türleri + yıllık tüketim veya yükümlülük durumu, (2) ölçeğe göre kesin doküman listesi/sayısı + önem ölçütü + unvanlar, (3) logo dosyası (PNG/JPEG) veya açık "logo yok" onayı. Kullanıcı sonraki turda da onay vermeden bastırırsa üretim yine başlamaz.

### 2 — Ölçek, doküman listesi ve kapsam onayı (`K2`)

1. Ölçek kademesini hesapla (`references/olcek-ve-bayraklar.md`; yükümlü kuruluşun alt sınırı yukarıdaki kuralla profile yazılmıştır):

```bash
python scripts/hafiza.py olcek <proje_klasoru>/00_HAFIZA/proje_profili.json
```

2. `references/dokuman-listesi.md` tablosundan hesaplanan kademe sütunundaki (`Mikro` / `KOBİ` / `Kurumsal`) `✓` kalemlerini başlangıç önerisi olarak al, firmanın süreçlerine göre `references/surec-temelli-yapi.md` §5 kuralıyla kesinleştir ve **kesin** listeyi çıkar (tahmini aralık verme). `mikro` kademede birleşen satırlar `B→<KOD>` hedefine yazılır. Talimatlar (`YS-EN-TL-*`) yalnız önemli çıkan kullanımlar için seçilir; gözden geçirme henüz yapılmadıysa planda "aday" diye gösterilir ve gözden geçirmeden sonra kesinleşir. **Önemli enerji kullanımının işletme ölçütü, ölçümü ve sapma incelemesi hiçbir kademede kaldırılmaz.**
3. **Kodlama (`references/ideal-sablon.md` §4):** Ortak dokümanlar tek standartlı kurulumda bile **`YS-`**, enerjiye özgü dokümanlar **`YS-EN-`** ön ekiyle kodlanır (mevcut setin kodlama düzeni korunacaksa `--onek` / `--kodlar` ile planda teyit edilir). `07_Denetim_Hazirlik` yol göstericileri kodsuzdur ve Doküman Ana Listesi'ne girmez.
4. **Sertifika kapsam beyanını** hazırla (4.3): tüzel unvan + adres(ler) + faaliyetler + fiziksel ve organizasyonel sınırlar + enerji türleri. **Sınır içindeki hiçbir enerji türü kapsam dışı bırakılamaz**; kuruluşun yönetemediği enerji de yönetiyormuş gibi kapsama yazılamaz.
5. Tek ekranlık planı (birebir kapsam beyanı, yükümlülük sonucu, ölçek, önem ölçütü, kesin kodlu doküman ve talimat listesi, kodsuz yol göstericiler, onaylı unvanlar, logo/şablon durumu, teslim klasörü — kalıp `references/gorusme-rehberi.md`) kullanıcıya sun ve **yazılı onay al**.
6. Onay gelince `00_HAFIZA/proje_profili.json` dosyasına `kapsam.metin`, `kapsam.onay_tarihi`, `onaylar.plan` (`YYYY-AA-GG`), `dokumanlar`, `roller` ve `sistemler` (kazan, kompresör, fırın, soğutma grubu, trafo gibi enerji kullanan tesis ve ekipman) alanlarını yaz ve K2'yi çalıştır:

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
- Taslakta olmayan bir firma kuralını `ek_bolumler`, farklı bir süreyi `degerler` alanıyla ver. Bütün cevaplar tek dosyada kalırsa set yeniden üretilebilir; üretilen kaynağı elle değiştirirsen betik o belgeyi bir daha yazmaz.
- **Excel formu doldururken betik yazma:** `python scripts/form_doldur.py basliklar <form.xlsx>` başlıkları ve seçenekleri gösterir. `python scripts/form_doldur.py doldur <form.xlsx> --veri <satirlar.json>` satırları yazar. JSON biçimi `{"<sayfa>": [{"<başlık>": "<değer>"}]}` şeklindedir. Hazır satırı güncellemek için `--anahtar "<başlık>"`, gösterim satırını silmek için `--ornekleri-sil` ekle. Bütün Excel formlarında çalışır.
- Üretim betiklerinin kaynak kodunu okuma; `--help` ve hata iletisi yeterlidir.
- Yalnız bu ortak dokümanlar isteniyorsa aşağıdaki rehberleri okuma, taslaklar madde şartlarını içerir.

Üretime başlamadan `references/madde-4-10.md`, `references/enerji-gozden-gecirmesi.md`, `references/mevzuat-kesisimi.md`, `references/icerik-rehberi.md`, `references/kaynak-yazimi.md` ve `references/ideal-sablon.md` dosyalarını baştan sona oku (kısmi okuma yapma).

1. **Anlatı dokümanları (`PL`, `EK`, `PR`, `PN`, `TL`):** Doğrudan `.docx` yazma; `<proje_klasoru>/03_YS_DOKUMANLARI/_kaynak/` altında hedef alt klasör yapısıyla (`00_Kapsam_ve_El_Kitabi/`, `01_Politikalar/`, `02_Prosedurler/`, `03_Talimatlar/`, `05_Planlar/`) her kod için `<KOD>.json` (sözleşme) + `<KOD>.md` (gövde) çifti yaz (`references/kaynak-yazimi.md`). `##` başlıkları `scripts/iskeletler.json` ile birebir eşleşmelidir (`YS-EN-PL-01` `PL`/`tek_sayfa` 1 sayfa panoya asılabilir; talimat `TL` otomatik `talimat` profilinde basılır). `belge_dogrula.py` ve `render.py` yalnız bu 5 türü işler; Word `FR` formlarını `_kaynak/` içine koyma.
2. K3 kapısını geçir ve anlatı Word belgelerini bas (K3 çıkış kodu `2` ise hataları kapatmadan `render.py` çalıştırma):

```bash
python scripts/kapi.py K3 --kaynak <proje_klasoru>/03_YS_DOKUMANLARI/_kaynak --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
python scripts/render.py <proje_klasoru>/03_YS_DOKUMANLARI/_kaynak --cikti <set_klasoru> --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
```

3. **Word formları (`FR`), Excel kayıtları ve yol göstericiler:**
   - **Standart Excel kayıtları (`scripts/kayitlar_50001.py`):** Hangi kayıt anahtarlarının hangi klasöre üretileceğini `references/dokuman-listesi.md` tablosundan (seçili kademe sütunu `✓` olanlar; `B→` olanlar üretilmez) çıkar; her hedef klasör için çalıştır:

```bash
python scripts/kayitlar_50001.py --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --cikti <set_klasoru>/<hedef_klasor> --tarih YYYY-AA-GG --hazirlayan "<unvan>" --onaylayan "<unvan>" --esik 80 --hangi <o klasördeki anahtarlar>
```

   - Betik anahtarları: `gozden, gosterge, veri, cihaz, isletme, yasal, riskfirsat, oneri, baglam, dof, dokuman, satinalma, veriplani, eylem, egitim, hedef, tetkik`.
   - `--esik` önem sınırını yüzde olarak belirler; `hedef` ile `kpi_takip.py` aynı `YS-FR-06` dosyasını basar, yalnız birini çalıştır; özel kod için `--onek` / `--kodlar '{"gozden":"..."}'` kullanılır. Birikimli pay ve önemlilik, geri ödeme süresi, doğrusal model, beklenen tüketim, sapma ve ömür boyu maliyet **formülle** kurulur; formül hücresine elle değer yazma. **Dikkat (`mikro` / `SADE_DISI`):** `--profil` `mikro` kademede `oneri, baglam` anahtarlarını `--hangi` içinde verilse bile düşürür.
   - **Word `FR` formları ve yol göstericiler:** `YS-EN-FR-01`, `YS-EN-FR-03` ve `YS-EN-FR-04` `scripts/ys_docx.py` (`standart_belge(..., saha=True)`), Word yol göstericiler `Kimlik(..., tur="yol_gosterici")` ile üretilir. `YS-FR-02` ve `YS-FR-03` `scripts/ortak_formlar.py` ile üretilir. `YS-FR-05`'i üretilen kodlu dosyalarla birebir eşle; `07_Denetim_Hazirlik/` kodsuz Excel yol göstericileri (`Öz Değerlendirme.xlsx`, varsa `Kod Geçiş Tablosu.xlsx`) `scripts/ys_xlsx.py` ile `YSKayit(..., kod="Yol Gösterici")` vererek üretilir.

4. **Enerji zinciri, mevzuat doğruluğu ve kayıt dürüstlüğü (`references/enerji-gozden-gecirmesi.md`, `references/mevzuat-kesisimi.md`, `references/olcek-ve-bayraklar.md` §4–5):**
   - **Veri → saha zinciri:** `YS-EN-LS-03` (veri) → `YS-EN-LS-01` (gözden geçirme, önemli kullanımlar, fırsatlar) → `YS-EN-LS-02` (gösterge ve referans çizgisi) → `YS-FR-06` (hedef) → `YS-EN-PN-02` (eylem planı) → `YS-EN-LS-05` ve `YS-EN-TL-*` (işletme ölçütü) → `YS-FR-01` (yetkinlik) → `YS-EN-FR-03` (sapma). Aynı kullanım bütün belgelerde aynı adla geçer.
   - **Yasal şartlar ve uygunluk değerlendirmesi:** `YS-EN-LS-06` mevzuat, müşteri ve grup şartlarını birlikte taşır; uygunluk değerlendirmesi ayrı faaliyet olarak sıklık, kanıt, sonuç ve DÖF bağlantısıyla kurulur. Enerji etüdü ve iç tetkik ayrı satır ve ayrı takvimdir.
   - **Mevzuat künyesi kuralı:** Resmî Gazete tarih/sayısı, eşik, süre ve ceza tutarı yalnız resmî metinden teyitliyse yazılır; değilse `[TEYİT]` etiketi korunur. `50001:2011` atfı yazılmaz (tarama bloker).
   - **Kapsam tekliği, özgüllük ve kayıt dürüstlüğü:** `kapsam.metin` `YS-EN-PL-00` (mikroda `YS-EK-01`), `YS-EK-01` ve `YS-EN-PL-01`'de birebir aynı; her `##` bölümünde profildeki onaylı unvan, tesis/ekipman, lokasyon veya kısa ad geçer; ölçülemez ifade yasaktır. Terimler `references/enerji-gozden-gecirmesi.md` ile aynıdır (önemli enerji kullanımı, enerji performans göstergesi, enerji referans çizgisi). Tüketim, üretim ve tasarruf değerleri yalnız fatura, sayaç veya kullanıcı verisinden gelir; tahmin edilen değer "tahmin" diye işaretlenir. Gerçekleşmemiş ölçüm, eğitim, uygunluk değerlendirmesi, iç tetkik veya YGG kaydı dolu üretilmez; gösterim satırı en fazla 1–2 `[ÖRNEK]` etiketlidir.

### 4 — Tutarlılık taraması, bağımsız denetim ve teslim (`K4`)

1. Tutarlılık taramasını **her zaman `--profil` ile** çalıştır; raporları teslim klasörü içine değil `00_HAFIZA/` altına yaz:

```bash
python scripts/tutarlilik_tarama.py <set_klasoru> --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --json <proje_klasoru>/00_HAFIZA/tarama.json --md <proje_klasoru>/00_HAFIZA/tarama.md
```

   - Çıkış kodu `2` ise tüm blokerleri kaynaklardan düzelt, yeniden bas ve taramayı yinele (**bloker = 0 şarttır**; sözlük/profil kuralı silinmez). `17 Jenerik bolum` uyarılarını gözden geçir ve özgülleştir.
2. `references/denetim-oz-kontrol.md` (Bölüm G enerji kontrolleri dahil) ile son kontrolü yap ve `<proje_klasoru>/00_HAFIZA/tarama.json` verilerinden birebir dosya/etiket sayımlarını alarak `<set_klasoru>/OKUBENI.md` teslim notunu denetim öncesi taslak olarak yaz (Bölüm 6'da K4 durumu `"Bekliyor"` olur).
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

   - Çıkış kodu `0` olmadan teslim yapma. K4 geçtikten sonra `OKUBENI.md` Bölüm 6'yı `GEÇTİ` sonucuyla güncelle. Görsel PDF kontrolü (LibreOffice) yapılamadıysa açıkça bildir; ölçüm verisi, referans çizgisi karşılaştırması, uygunluk değerlendirmesi, iç tetkik ve YGG kayıtları olmadan belgelendirmeye hazır iddiası kurma.
   - **Teslimden sonra:** kullanıcıya `iso-surdurme` skill'ini tek cümleyle hatırlat: yıllık takvim, iç tetkik ve YGG hazırlığı, firmaya özel doldurulmuş örnek tetkik, DÖF ve YGG kayıtları oradadır.

## Özel durumlar

- **Mevcut set:** Kullanıcının mevcut belgeleri için `references/revizyon.md` akışını izle: plan, onay, sonra üretim. Özgün dosyalar değiştirilmez, taşınmaz, silinmez. Mevcut önem ölçütü, göstergeler ve referans çizgileri, kullanıcı değiştirmek istemedikçe korunur.
- **Veri yok veya eksik:** Gözden geçirmeyi uydurma veriyle doldurma. Formları boş üret, `YS-EN-PN-01` veri planını önce devreye al ve referans çizgisinin en az 12 aylık veriyle kurulacağını planda yaz. Referans ve karşılaştırma dönemi oluşmadan performans iyileşmesi gösterilemez; bunu kullanıcıya K2'de söyle.
- **Tek doküman isteği:** Tüm seti dayatma; K1–K3 disiplinini uygula (kuruluş, sınır ve enerji türleri, kodlama, unvan, logo onayı → tek belgelik plan teyidi → anlatı belgeyse `_kaynak/` + `kapi.py K3` + `render.py`, Word `FR`/Excel ise `ys_docx.py`/`ys_xlsx.py`/`kayitlar_50001.py --hangi`, sonra `tutarlilik_tarama.py --profil`; K4 tam-set denetimi zorunlu değildir). Üretilmeyen kardeş dokümanlar kodsuz adıyla ve `(henüz kurulmadı)` notuyla anılır.
- **Çoklu standart / Entegre sistem:** Ortak dokümanlar zaten `YS-` ön ekiyle kodlanır; 9001, 14001 veya 45001 ile birlikte kuruluyorsa `iso-entegre-yonetim-sistemi` skill'ini kullan. Çevre setiyle birlikte enerji tüketimi tek yerde (`YS-EN-LS-03`) tutulur. Enerji riskleri `YS-EN-LS-07` içinde kalır; puanları başka standardın risk puanlarıyla karşılaştırılmaz. Kurumsal şablon modları için `references/ideal-sablon.md` §7.

## Bunu düşünüyorsan dur

| Aklından geçen bahane | Gerçek |
|---|---|
| `"Açılış anketini ve plan onayını kullanıcının talimatı gereği atladım."` | Aciliyet baskısı K1/K2 kapılarını kaldırmaz; en az tek turluk kısa onay (kapsam + enerji türleri ve yükümlülük + liste + logo) alınmadan hiçbir dosya üretilmez. |
| `"TEP değerini çalışan sayısından tahmin ettim."` | Yükümlülük faturadan hesaplanan üç yıllık ortalamayla belirlenir; veri yoksa kullanıcıya sorulur ve `[TEYİT]` bırakılır. |
| `"Ofis firması, önemli enerji kullanımı yok."` | Her sınırda enerjinin çoğunu harcayan bir kullanım vardır (iklimlendirme, aydınlatma, araç, sunucu). Sonuç yöntemle çıkar, peşinen yazılmaz. |
| `"Önemli kullanımları ben işaretledim, formül gereksiz."` | Önemlilik `YS-EN-LS-01` içinde tüketim payından hesaplanır; potansiyel nedeniyle eklenen kullanımın gerekçesi yazılır. |
| `"Gösterge olarak toplam tüketimi yazdım."` | Üretimi değişen yerde toplam tüketim verimi göstermez; birim tüketim veya model kullanılır. |
| `"Yasal listeye RG tarih ve sayılarını hafızamdan yazdım."` | Teyit edilmemiş künye yazılmaz; `[TEYİT]` etiketi korunur ve `OKUBENI.md`'de sayılır. |
| `"Enerji etüdü var, iç tetkik yapılmış sayılır."` | Etüt tesisin enerjisini, iç tetkik yönetim sistemini inceler; ikisi ayrı yapılır. |
| `"Kazanı dış firma işletiyor, kapsam dışı bıraktım."` | Sınır içindeki enerji kapsamdadır; dış firmanın işletme ölçütü sözleşmeye ve `YS-EN-LS-05`'e yazılır. |
| `"Eksik ayları sektör ortalamasıyla doldurdum."` | Gerçek veri uydurulmaz; kullanıcı verisi yoksa hücre boş kalır veya satır `[ÖRNEK]` etiketlidir. |
| `"Logo yoksa varsayılan kimlikle üretelim."` | K1'de logo (PNG/JPEG) mutlaka sorulur; yoksa kullanıcıdan açık `logo_yok_onayi` alınır. |
| `"Planda yaklaşık 30–40 doküman demiştim."` | Planda `references/dokuman-listesi.md` kademe sütunundan sayılmış kesin liste verilir. |
| `"Tarama bloker verdi, --profil olmadan tarayayım."` | Tarama her zaman `--profil` ile çalışır; bulgular kaynak dokümanlardan kapatılır. |

## Çalışma ortamı

Platform yetenekleri (web araması, alt ajan / ayrı oturum yedek yolu, dosya yazma, kullanıcıya soru sorma, çıkış kodları `0`/`2`/`1`) için `references/calisma-ortami.md` dosyasını esas al. 50001 yürütmesine özgü kurallar:

- `scripts/` yolları bu `SKILL.md`'nin bulunduğu skill taban dizinine göredir; `cd` ile çalışma dizinini değiştirmeden betikleri doğrudan tam/göreli yolla çağır.
- Windows'ta Python komutu `py` (veya `python`), Linux/macOS'ta `python3` olabilir. Her betiği tekil komut olarak çalıştır; `&&`, `;`, `|` veya `>` ile zincirleme komut kurma.
- Çalışma zamanı bağımlılığı `python-docx` ve `openpyxl`'dir; El Kitabı (PowerPoint) `python-pptx==1.0.2`, logodan renk `Pillow` ister.
- Mevzuat künyelerini web erişimi varsa mevzuat.gov.tr üzerinden teyit et; yoksa `[TEYİT]` etiketini koru.
- LibreOffice (`soffice`) yoksa görsel PDF kontrolünün yapılamadığını `OKUBENI.md` ve teslim özetinde açıkça belirt.

## Referans dosyaları

| Dosya | Ne zaman oku |
|---|---|
| `references/revizyon.md` | Mevcut belge verildiğinde — plan, onay, değişiklik, iz ve birleştirme |
| `references/gorusme-rehberi.md` | Adım 1 başında — açılış soruları, belge talebi, baskı yönetimi, K2 plan kalıbı |
| `references/surec-temelli-yapi.md` | Adım 1'den önce — süreç, KPI, madde karşılığı, el kitabı, renk ve dil, isteğe bağlı profil alanları |
| `references/olcek-ve-bayraklar.md` | Adım 2–3 — Mikro/KOBİ/Kurumsal, `Z`/`M`/`İ`, özgüllük |
| `references/dokuman-listesi.md` | Adım 2 — kademe sütunlarına göre kesin kodlu liste, koşullu satırlar ve sayılar |
| `references/ideal-sablon.md` | Adım 2–3 — `YS-`/`YS-EN-` kodlama, tür profilleri, `karma`/`birebir` şablon |
| `references/kaynak-yazimi.md` | Adım 3 — `<KOD>.json` + `<KOD>.md` sözleşme/gövde kuralları |
| `references/madde-4-10.md` | Adım 3 — Madde 4–10 (Amd 1:2024 iklim dahil), firmaya özgü bilgiler, denetçi soruları |
| `references/enerji-gozden-gecirmesi.md` | Adım 3 — tüketim dökümü, önemli kullanım seçimi, gösterge, referans çizgisi, normalizasyon, sapma |
| `references/mevzuat-kesisimi.md` | Adım 1 ve 3 — yükümlülük eşikleri, enerji yöneticisi, etüt, bildirim, belgelendirme şartı |
| `references/icerik-rehberi.md` | Adım 3 — her EnYS dokümanının gövde kalite çıtası ve örnekleri |
| `references/denetim-oz-kontrol.md` | Adım 4 — teslim öncesi öz kontrol (Bölüm G enerji) ve `OKUBENI.md` kalıbı |
| `references/denetci-rehberi.md` | Adım 4 — bağımsız denetim (2 aşama, Sert Ret, Kabul Kriterleri, JSON) |
| `references/calisma-ortami.md` | Ortam yetenekleri, alt ajansız yedek yol ve betik taşınabilirliği |
