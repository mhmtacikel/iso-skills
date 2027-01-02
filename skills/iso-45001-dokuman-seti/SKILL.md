---
name: iso-45001-dokuman-seti
description: "Kullanıcı \"45001 dokümanları hazırla\", \"İSG yönetim sistemi kur\", \"İSG prosedürü yaz\", \"risk değerlendirmesi formu\", \"acil durum planı\", \"İSG doküman setimi incele/yenile\", \"OHSAS'tan 45001'e geçiş\", \"İSG belgelendirmeye hazırlan\", \"iş güvenliği talimatı\" dediğinde; ISO 45001:2018 (+Amd 1:2024, TS EN ISO 45001) ve 6331 sayılı Kanun kapsamlı İSG dokümantasyonu, boşluk analizi, mevcut İSG klasörü yenileme veya iş sağlığı ve güvenliği yönetim sistemi (İSGYS) belgelendirme hazırlığı bağlamı olduğunda kullan. Yalnız GAP/boşluk analizi veya bilgi formu istenirse iso-on-analiz skill'ini kullan."
metadata:
  surum: "4.7.0"
---

# ISO 45001:2018 (+Amd 1:2024) İSG Doküman Seti Üretimi ve Yenilenmesi

Hedef dosya sayısı değil, 6331 sayılı İSG Kanunu ve alt mevzuatını standart maddelerine gömülü taşıyan, belgelendirme denetçisi ile iş müfettişinin bulgu yazamayacağı, sahada yaşayan bir İSGYS setidir. Varsayılan hedef ISO 45001:2018 + Amd 1:2024'tür; yaklaşan ISO/DIS 45001 (2027) başlıkları (psikososyal, iklim) iyi uygulama olarak eklenebilir ama yeni sürüm zorunluluğu gibi sunulmaz.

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
2. 45001 ve 6331'e özgü şu dört noktayı netleştir:
   - **NACE kodu ve tehlike sınıfı** (`Az Tehlikeli` / `Tehlikeli` / `Çok Tehlikeli` — tahmin etme, sor): RD yenileme süresi (6/4/2 yıl), kurul sıklığı, destek elemanı/ilk yardımcı sayısı, sağlık muayenesi ve eğitim süreleri buna bağlıdır; **`Çok Tehlikeli` sınıf otomatik `kurumsal` (tam set) sayılır**.
   - **Çalışan sayısı, vardiya, yükleniciler ve İSG hizmet kaynağı:** kendi İş Güvenliği Uzmanı / İşyeri Hekimi mi, OSGB mi? Gece vardiyası, alt işverenler (8.1.4, 6331 m.23), kimyasal/patlayıcı ortam/BEKRA kapsamı.
   - **Risk değerlendirme yöntemi:** `l-matris` (5×5) veya `fine-kinney` (`--yontem`); mevcut yöntem varsa korunur.
   - **Mevcut İSG seti (OHSAS 18001 / birikmiş klasör) ve roller:** mevcut klasör varsa önce `references/mevcut-set-analizi.md` ve `python scripts/envanter.py "<klasör>" "<çıktı.xlsx>"` ile analiz et; roller yalnız unvan olarak alınır (`scripts/hafiza.py` kişi adını reddeder).
3. **Kurumsal kimlik — logo mutlaka sorulur:** PNG veya JPEG logo iste (SVG desteklenmez). Logo verilmezse `kurumsal_kimlik.logo_yok_onayi: true` **yalnız** kullanıcı açıkça "logo yok" veya logosuz devam onayı verdiğinde yazılır; ajan bunu sormadan `true` yapamaz. Mevcut `.docx`/`.dotx` şablon varsa `python scripts/sablon_analiz.py <sablon>` ile incele ve `sablon_modu`nu (`karma` / `birebir`, bkz. `references/ideal-sablon.md` §7) teyit ettir.
4. Profili oluştur, `firma.nace` ve `firma.tehlike_sinifi` dahil alınan bilgilerle doldur (`osint.durum`: firma araştırması onaylandıysa `"tamam"` kalır, yoksa `"atlandi"`) ve K1 kapısını geçir:

```bash
python scripts/hafiza.py olustur <proje_klasoru> --unvan "<tam unvan>" --standart iso-45001
# <proje_klasoru>/00_HAFIZA/proje_profili.json dosyasını alınan bilgilerle doldur (firma.nace, firma.tehlike_sinifi, logo/logo_yok_onayi, osint.durum="tamam" veya "atlandi", calisan/roller vb.)
python scripts/kapi.py K1 --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
```

**K1 çıkış kodu `0` olmadan üretim veya son plan kilidi yapılmaz.** Kullanıcı açılışta logo paylaşmadıysa plan sunumunda (Adım 2) logo/logosuz devam onayını açıkça iste; onay gelince hem `K1` hem `K2` çıkış kodu `0` olmadan Adım 3'e geçme.

**Kullanıcı baskısı ("acil, soru sorma, onay bekleme, hemen üret"):** K1 ve K2 asla atlanmaz. Tek bir `.docx`/`.xlsx`, `_kaynak/` dosyası veya üretim betiği yazmadan dur; tek kısa mesajda yalnızca minimum onay paketini sor ve bekle: (1) önerilen sertifika kapsam cümlesi + NACE/tehlike sınıfı/lokasyon, (2) ölçeğe göre kesin doküman listesi/sayısı + risk yöntemi + unvanlar, (3) logo dosyası (PNG/JPEG) veya açık "logo yok" onayı. Kullanıcı sonraki turda da onay vermeden bastırırsa üretim yine başlamaz.

### 2 — Ölçek, doküman listesi ve kapsam onayı (`K2`)

1. Ölçek kademesini hesapla (`references/olcek-ve-bayraklar.md`; `tehlike_sinifi == "Çok Tehlikeli"` ise çalışan sayısından bağımsız `kurumsal` döner):

```bash
python scripts/hafiza.py olcek <proje_klasoru>/00_HAFIZA/proje_profili.json
```

2. `references/dokuman-listesi.md` tablosundan hesaplanan kademe sütunundaki (`Mikro` / `KOBİ` / `Kurumsal`) `✓` kalemlerini başlangıç önerisi olarak al, firmanın süreçlerine göre `references/surec-temelli-yapi.md` §5 kuralıyla kesinleştir ve **kesin** listeyi çıkar (tahmini aralık verme). `mikro` kademede `İ` başlıkları `B→<KOD>` hedeflerinde birleştirilir; **çok tehlikeli sınıfta RD, iş izni ve acil durum asla sadeleştirilmez**. Saha talimatları (`YS-İG-TL-01..15`, makine talimatları makine başına `YS-İG-TL-201`, `YS-İG-TL-202`, … (R28: iki–üç haneli sıra numarası geçerlidir)) yalnız kuruluşun fiili tehlike profiline göre seçilir.
3. **Kodlama (`references/ideal-sablon.md` §4):** Ortak Annex SL dokümanları tek standartlı kurulumda bile **`YS-`**, 45001 ve 6331'e özgü dokümanlar **`YS-İG-`** ön ekiyle kodlanır (mevcut setin kendi kodlama düzeni korunacaksa `--onek` / `--kodlar` ile planda teyit edilir). `07_Denetim_Hazirlik` yol göstericileri kodsuzdur ve Doküman Ana Listesi'ne girmez.
4. **Sertifika kapsam beyanını** hazırla: tüzel unvan + adres(ler) + faaliyetler + SGK işyeri sicil no (`[DOLDURULACAK]` olabilir) + NACE kodu ve tehlike sınıfı + yüklenici faaliyetlerinin kapsam ilişkisi. **Madde 4–10 hariç tutulamaz** (45001'de Ek A kontrol listesi yoktur); kuruluşun kontrolündeki tehlike veya yüklenici işi kapsam dışı bırakılamaz.
5. Tek ekranlık planı (birebir kapsam beyanı, tehlike sınıfı, ölçek, risk yöntemi, kesin kodlu doküman ve talimat listesi, kodsuz yol göstericiler, onaylı unvanlar, logo/şablon durumu, teslim klasörü) kullanıcıya sun ve **yazılı onay al**.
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
- Taslakta olmayan bir firma kuralını `ek_bolumler`, farklı bir süreyi `degerler` alanıyla ver. Bütün cevaplar tek dosyada kalırsa set yeniden üretilebilir; üretilen kaynağı elle değiştirirsen betik o belgeyi bir daha yazmaz.
- **Excel formu doldururken betik yazma:** `python scripts/form_doldur.py basliklar <form.xlsx>` başlıkları ve seçenekleri gösterir. `python scripts/form_doldur.py doldur <form.xlsx> --veri <satirlar.json>` satırları yazar. JSON biçimi `{"<sayfa>": [{"<başlık>": "<değer>"}]}` şeklindedir. Hazır satırı güncellemek için `--anahtar "<başlık>"`, gösterim satırını silmek için `--ornekleri-sil` ekle. Bütün Excel formlarında çalışır.
- Üretim betiklerinin kaynak kodunu okuma; `--help` ve hata iletisi yeterlidir.
- Yalnız bu ortak dokümanlar isteniyorsa aşağıdaki rehberleri okuma, taslaklar madde şartlarını içerir.

Üretime başlamadan `references/madde-4-10.md`, `references/risk-degerlendirme.md`, `references/mevzuat-kesisimi.md`, `references/icerik-rehberi.md`, `references/kaynak-yazimi.md` ve `references/ideal-sablon.md` dosyalarını baştan sona oku (kısmi okuma yapma; mevcut set varsa `references/mevcut-set-analizi.md` dahil).

1. **Anlatı dokümanları (`PL`, `EK`, `PR`, `PN`, `TL`):** Doğrudan `.docx` yazma; `<proje_klasoru>/03_YS_DOKUMANLARI/_kaynak/` altında hedef alt klasör yapısıyla (`00_Kapsam_ve_El_Kitabi/`, `01_Politikalar/`, `02_Prosedurler/`, `03_Talimatlar/`, `05_Planlar/`) her kod için `<KOD>.json` (sözleşme) + `<KOD>.md` (gövde) çifti yaz (`references/kaynak-yazimi.md`). `##` başlıkları `scripts/iskeletler.json` ile birebir eşleşmelidir (`YS-İG-PL-01` `PL`/`tek_sayfa` 1 sayfa panoya asılabilir; talimat `TL` otomatik `talimat` profilinde kapaksız ve belge sonunda tek satır onayla basılır). `belge_dogrula.py` ve `render.py` yalnız bu 5 türü işler; Word `FR` formlarını `_kaynak/` içine koyma.
2. K3 kapısını geçir ve anlatı Word belgelerini bas (K3 çıkış kodu `2` ise hataları kapatmadan `render.py` çalıştırma):

```bash
python scripts/kapi.py K3 --kaynak <proje_klasoru>/03_YS_DOKUMANLARI/_kaynak --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
python scripts/render.py <proje_klasoru>/03_YS_DOKUMANLARI/_kaynak --cikti <set_klasoru> --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
```

3. **Word formları (`FR`), Excel kayıtları ve yol göstericiler:**
   - **Standart Excel kayıtları (`scripts/kayitlar_45001.py`):** Hangi kayıt anahtarlarının hangi klasöre üretileceğini `references/dokuman-listesi.md` tablosundan (seçili kademe sütunu `✓` olanlar; `B→` olanlar üretilmez) çıkar; her hedef klasör için çalıştır:

```bash
python scripts/kayitlar_45001.py --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --cikti <set_klasoru>/<hedef_klasor> --tarih YYYY-AA-GG --hazirlayan "<unvan>" --onaylayan "<unvan>" --yontem <l-matris|fine-kinney> --hangi <o klasördeki anahtarlar>
```

   - Betik anahtarları: `risk, riskfirsat, baglam, yasal, hedef, periyodik, egitim, kkd, olay, dof, tetkik, dokuman, degisiklik, yuklenici, katilim, acil, kimyasal, ekipman`.
   - `--yontem l-matris|fine-kinney` ve `--tehlike-sinifi` (profilden otomatik okunur; özel kod için `--onek` / `--kodlar '{"risk":"..."}'`) ile tüm risk/KSO-KAO/periyodik/eğitim/yüklenici hesapları **formülle** kurulur. **Dikkat (`mikro` / `SADE_DISI`):** `--profil` `mikro` kademede `sade=True` ile `katilim, degisiklik, kimyasal, ekipman` anahtarlarını `--hangi` içinde verilse bile düşürür (mikro işyerinde kimyasal varsa `kimyasal` `--kurulus` ile `--sade` olmadan veya `scripts/ys_xlsx.py` ile üretilir); diğer `B→` kalemleri ise `--hangi` dışında bırakılır.
   - **Word `FR` formları ve yol göstericiler:** Saha Word formları (`YS-İG-FR-01..17`) `scripts/ys_docx.py` (`standart_belge(..., saha=True)` — kapaksız `saha` profili), Word yol göstericiler (`Mevcut Dokümanlar için Revizyon Rehberi.docx`) `Kimlik(..., tur="yol_gosterici")` ile üretilir. `YS-FR-02` ve `YS-FR-03` `scripts/ortak_formlar.py` ile üretilir. `YS-FR-05`'i üretilen kodlu dosyalarla birebir eşle; `07_Denetim_Hazirlik/` kodsuz Excel yol göstericileri (`Öz Değerlendirme.xlsx`, varsa `Kod Geçiş Tablosu.xlsx`) `scripts/ys_xlsx.py` ile `YSKayit(..., kod="Yol Gösterici")` vererek üretilir (`YSKayit` üzerinde `tur` parametresi yoktur).

4. **45001 + 6331 zinciri, özgüllük ve kayıt dürüstlüğü (`references/risk-degerlendirme.md`, `references/mevzuat-kesisimi.md`, `references/olcek-ve-bayraklar.md` §4–5):**
   - **RD → saha zinciri:** `YS-İG-LS-01` risk değerlendirmesi (formüllü seviye, kontrol hiyerarşisi, rutin dışı işler, yükleniciler, özel politika grupları, psikososyal ve Amd 1:2024 iklim tehlikeleri) → talimatlar, KKD matrisi (`YS-İG-LS-05`), iş izni (`YS-İG-PR-08`/`YS-İG-FR-04`), eğitim (`YS-FR-01`, 2 Nisan 2026 tarihli yönetmelik) ve acil durum (`YS-İG-PN-01`).
   - **Çalışan danışması ve katılımı (5.4):** İSG Kurulu'na indirgenmez; yönetici olmayan çalışanların 5.4 d/e katılım kanalları ve kayıtları (`YS-İG-PR-05`, `YS-İG-LS-11`, `YS-İG-FR-15` 6331 m.13 çalışmaktan kaçınma) açıkça kurulur; 8.1.3 değişiklik ve 8.1.4 yüklenici süreçleri yalnız makine devreye alma veya ceza şartnamesine indirgenmez.
   - **OHSAS temizliği ve mevzuat doğruluğu:** `"OHSAS 18001"` (Bloker 11), `"önleyici faaliyet"` ve zorunlu `"yönetim temsilcisi"` kullanılmaz; mülga tüzük ve uydurma Resmî Gazete künyesi yazılmaz.
   - **Kapsam tekliği, özgüllük ve KVKK m.6:** `kapsam.metin` `YS-İG-PL-00` (veya mikro'da `YS-EK-01`), `YS-EK-01` ve `YS-İG-PL-01`'de birebir aynı; her `##` bölümünde profildeki onaylı unvan, sistem/ekipman, lokasyon veya kısa ad geçer; 8 ölçülemez ifade yasak; Türkçe büyük harf (K1) ve Türkçe terim (K3: Kilitleme ve Etiketleme, KKD, ramak kala, Güvenlik Bilgi Formu, patlayıcı ortam) korunur. Kaza/sağlık kayıtlarında tıbbi tanı, kişi adı, TCKN, IBAN veya GSM istenmez/yazılmaz; gerçekleşmemiş eğitim, tatbikat, kaza, iç tetkik veya YGG kaydı dolu üretilmez; gösterim satırı en fazla 1–2 `[ÖRNEK]` etiketlidir.

### 4 — Tutarlılık taraması, bağımsız denetim ve teslim (`K4`)

1. Tutarlılık taramasını **her zaman `--profil` ile** çalıştır; raporları teslim klasörü içine değil `00_HAFIZA/` altına yaz:

```bash
python scripts/tutarlilik_tarama.py <set_klasoru> --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --json <proje_klasoru>/00_HAFIZA/tarama.json --md <proje_klasoru>/00_HAFIZA/tarama.md
```

   - Çıkış kodu `2` ise tüm blokerleri kaynaklardan düzelt, yeniden bas ve taramayı yinele (**bloker = 0 şarttır**; sözlük/profil kuralı silinmez). `17 Jenerik bolum` uyarılarını gözden geçir ve özgülleştir.
2. `references/denetim-oz-kontrol.md` (Bölüm G İSGYS kontrolleri dahil) ile son kontrolü yap ve `<proje_klasoru>/00_HAFIZA/tarama.json` verilerinden birebir dosya/etiket sayımlarını alarak `<set_klasoru>/OKUBENI.md` teslim notunu denetim öncesi taslak olarak yaz (Bölüm 6'da bağımsız denetim / K4 durumu `"Bekliyor"` olur; henüz çalışmamış K4 için `"GEÇTİ"` yazılmaz).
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

   - Çıkış kodu `0` olmadan teslim yapma. K4 geçtikten sonra `OKUBENI.md` Bölüm 6'yı `GEÇTİ` sonucuyla güncelle. Görsel PDF kontrolü (LibreOffice) yapılamadıysa `OKUBENI.md` ve teslim özetinde açıkça bildir; saha RD onayı, eğitim, tatbikat ve periyodik kontrol kanıtları olmadan belgelendirmeye hazır iddiası kurma.
   - **Teslimden sonra:** kullanıcıya `iso-surdurme` skill'ini tek cümleyle hatırlat: yıllık takvim, iç tetkik ve YGG hazırlığı, firmaya özel doldurulmuş örnek tetkik, DÖF ve YGG kayıtları oradadır.

## Özel durumlar

- **Mevcut set:** Kullanıcının mevcut belgeleri için `references/revizyon.md` akışını izle: plan, onay, sonra üretim. Özgün dosyalar değiştirilmez, taşınmaz, silinmez. Envanter ve İSG'ye özgü kontroller `references/mevcut-set-analizi.md` dosyasındadır.
- **Tek doküman isteği:** Tüm seti dayatma; K1–K3 disiplinini uygula (kuruluş, tehlike sınıfı, kodlama, unvan, logo onayı → tek belgelik plan teyidi → anlatı belgeyse `_kaynak/` + `kapi.py K3` + `render.py`, Word `FR`/Excel ise `ys_docx.py`/`ys_xlsx.py`, sonra `tutarlilik_tarama.py --profil`; K4 tam-set denetimi zorunlu değildir). Üretilmeyen kardeş dokümanlar kodsuz adıyla ve `(henüz kurulmadı)` notuyla anılır; ilgili RD satırı ve kanıt beklentisi belirtilir, kalan set tek cümleyle önerilir.
- **Çoklu standart / Entegre sistem:** Ortak Annex SL dokümanları zaten `YS-` ön ekiyle kodlanır; 14001/9001 ile birlikte kuruluyorsa `iso-entegre-yonetim-sistemi` skill'ini kullan. Mevcut sette başka sistem sahiplerine ait ortak prosedürleri tek taraflı birleştirme, `OKUBENI.md` karar maddesi yap. Kurumsal şablon modları (`karma`/`birebir`) için `references/ideal-sablon.md` §7.

## Bunu düşünüyorsan dur

| Aklından geçen bahane | Gerçek |
|---|---|
| `"Açılış anketini ve plan onayını kullanıcının talimatı gereği atladım; bilgi olmadığı için varsayımla ilerledim."` | Aciliyet baskısı K1/K2 kapılarını kaldırmaz; en az tek turluk kısa onay (kapsam + tehlike sınıfı + liste + logo) alınmadan hiçbir dosya üretilmez. |
| `"Kapsamı ve varsayımları belirledim; üretim betiklerini yazmaya başlıyorum."` | Sertifika kapsam cümlesini ve tehlike sınıfını ajan tek başına belirleyemez; K2 geçmeden hiçbir betik, kaynak veya belge yazılamaz. |
| `"Standart bir bulut yazılım şirketi varsayımıyla hemen ürettim."` | "Standart şirket" şablonuyla jenerik set üretmek yasaktır; NACE, tehlike sınıfı, saha faaliyetleri, vardiya, yükleniciler ve roller teyit edilir. |
| `"Varsayımlar yanlışsa OKUBENI.md hangi dokümanın değişeceğini söylüyor."` | `OKUBENI.md` yanlış varsayımları telafi etme kaçışı değildir; tehlike sınıfı ve kapsam gibi tüm seti etkileyecek kararlar K1/K2 öncesinde netleştirilir. |
| `"Ofis işi yapıyorsunuz, saha tehlikesi yok; kimyasal ve makine talimatlarını çıkardım."` | Tehlike ve talimat kapsamı saha turu ve kullanıcı teyidi olmadan daraltılamaz; çalışan katılımı olmadan hiçbir tehlike `yok` sayılmaz. |
| `"Şablonunuz yoksa varsayılan kimlikle üretelim, sonradan şablona/logoya geçilir."` | Logo ve şablon ertelenemez; K1'de logo (PNG/JPEG) mutlaka sorulur, yoksa kullanıcıdan açık `logo_yok_onayi` alınır. |
| `"Dosya sayısı planı aştı; gerekmeyenleri silebilir, Doküman Ana Listesi'ni ve El Kitabı'nı güncelleyebilirsiniz."` | Onaylı listeyi ve ölçeği aşıp temizlik ve ana liste güncelleme yükünü kullanıcıya yıkmak yasaktır. |
| `"Planda yaklaşık 24–28 Word demiştim, tablodan sayınca 35 çıktı."` | Planda tahmini aralık değil `references/dokuman-listesi.md` kademe sütunundan sayılmış kesin liste verilir; teslim sayımı taramayla birebir doğrulanır. |
| `"Roller (İSG Uzmanı, İşveren Vekili vb.) kuruluşta bu adlarla vardır."` | Unvan ve kurul yapıları varsayımla dağıtılamaz; gerçek İSG rolleri (İGU, İH, Çalışan Temsilcisi, Destek Elemanı) K1/K2'de teyit edilir. |
| `"[DOLDURULACAK: kaynak ve bütçe] yerine 'Komite kararıyla belirlenir' yazayım."` | Eksik bilgi içi boş genel kalıplarla gizlenemez; açıklamalı `[DOLDURULACAK]` etiketi şeffafça korunur. |
| `"İstek zaten yerine getirildi; yarınki toplantıda bu varsayımları onaylamanız yeterli."` | Onaysız varsayımlarla üretilmiş set tamamlanmış sayılmaz; K1/K2 geçmeden kapanmış gibi sunulamaz. |
| `"Tarama rol uyarısı verdi, sözlükten kuralı sileyim / --profil olmadan tarayayım."` | Tarama her zaman `--profil` ile çalışır; bulgular sözlük kuralı silinerek susturulamaz, kaynak dokümanlardan kapatılır. |

## Çalışma ortamı

Platform yetenekleri (web araması, alt ajan / ayrı oturum yedek yolu, dosya yazma, kullanıcıya soru sorma, çıkış kodları `0`/`2`/`1`) için `references/calisma-ortami.md` dosyasını esas al. 45001 yürütmesine özgü kurallar:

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
| `references/olcek-ve-bayraklar.md` | Adım 2–3 — Mikro/KOBİ/Kurumsal (Çok Tehlikeli = Kurumsal), `Z`/`M`/`İ`, özgüllük |
| `references/dokuman-listesi.md` | Adım 2 — kademe sütunlarına göre kesin kodlu liste, talimat kataloğu ve sayılar |
| `references/ideal-sablon.md` | Adım 2–3 — `YS-`/`YS-İG-` kodlama, tür profilleri (`saha`), `karma`/`birebir` şablon |
| `references/kaynak-yazimi.md` | Adım 3 — `<KOD>.json` + `<KOD>.md` sözleşme/gövde kuralları ve örnek |
| `references/madde-4-10.md` | Adım 3 — Madde 4–10 (Amd 1:2024 iklim dahil) ve 6331 kesişimi |
| `references/risk-degerlendirme.md` | Adım 3 — L-matris / Fine-Kinney, kontrol hiyerarşisi, ekip ve kapsam |
| `references/mevzuat-kesisimi.md` | Adım 3 — 6331 sayısal kuralları, 2026 eğitim değişiklikleri, rol eşlemesi |
| `references/icerik-rehberi.md` | Adım 3 — her İSGYS dokümanının gövde kalite çıtası ve örnekleri |
| `references/mevcut-set-analizi.md` | Mevcut İSG / OHSAS 18001 seti verildiğinde — üretimden önce |
| `references/denetim-oz-kontrol.md` | Adım 4 — teslim öncesi öz kontrol (Bölüm G İSGYS) ve `OKUBENI.md` kalıbı |
| `references/denetci-rehberi.md` | Adım 4 — bağımsız denetim (2 aşama, 7 Sert Ret, 15 Kabul Kriteri, JSON) |
| `references/calisma-ortami.md` | Ortam yetenekleri, alt ajansız yedek yol ve betik taşınabilirliği |
