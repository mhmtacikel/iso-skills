---
name: iso-10002-dokuman-seti
description: "Kullanıcı \"10002 dokümanları hazırla\", \"müşteri memnuniyeti yönetim sistemi kur\", \"şikâyet yönetimi prosedürü yaz\", \"müşteri şikâyet formu\", \"şikâyet takip listesi\", \"müşteri memnuniyeti anketi\", \"davranış kodu / 10001 hazırla\", \"şikâyet doküman setimi incele/yenile\", \"10002 belgelendirmeye hazırlan\" dediğinde; ISO 10002:2018 müşteri memnuniyeti ve şikâyet yönetimi (isteğe bağlı ISO 10001:2018 davranış kodu modülü), 6502 sayılı Tüketici Kanunu, KVKK ve düzenlenmiş sektör (BDDK, BTK, EPDK, sigorta, sağlık, kamu) şikâyet süreçleri kapsamlı dokümantasyon, boşluk analizi veya belgelendirme hazırlığı bağlamı olduğunda kullan. Yalnız GAP/boşluk analizi veya bilgi formu istenirse iso-on-analiz skill'ini kullan."
metadata:
  surum: "4.5.0"
---

# ISO 10002:2018 Müşteri Memnuniyeti ve Şikâyet Yönetim Sistemi (MMYS) Doküman Seti

Hedef dosya sayısı değil; her kanaldan gelen şikâyeti tekil numarayla kaydeden, formülle önceliklendirip yasal ve iç süreler içinde yanıtlayan, reddedilen şikâyette dış başvuru yollarını bildiren, kişisel veriyi koruyan ve şikâyetten ürün/hizmet iyileştirmesine bağlanan, belgelendirme denetçisinin ve düzenleyici kurumun bulgu yazamayacağı bir şikâyet yönetim setidir. ISO 10002 bir **kılavuz** standarttır ("should"); belgelendirme kuruluşları uygunluk belgesi verir, belgenin akreditasyon kapsamı kullanıcının belgelendirme kuruluşundan teyit edilir. **ISO 10001 davranış kodu** isteğe bağlı modüldür.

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
2. 10002'ye ve Türk tüketici/KVKK mevzuatına özgü şu beş noktayı netleştir:
   - **Şikâyetçi grupları ve kapsam:** tüketici (B2C), kurumsal müşteri (B2B), bayi, vatandaş (kamu); şubeler; dış kaynaklı çağrı merkezi/servis/kargo. B2C'de tüketici katmanı (6502, hakem heyeti) uygulanır.
   - **Düzenlenmiş sektör** (tahmin etme, sor): banka, ödeme/e-para, elektronik haberleşme, enerji, sigorta, sağlık, kamu → `firma.regule: true` ve `regule_aciklama` (sektör — kurum); **regüle kuruluş otomatik `kurumsal`** sayılır ve `YS-MM-EK-02` sektörel ek üretilir.
   - **Kanallar ve sistemler:** mağaza, telefon/çağrı merkezi, e-posta, web, mobil, sosyal medya, şikâyet platformları, KEP, CİMER; CRM/çağrı yazılımı (`sistemler`). Koşullu talimatlar buna bağlıdır.
   - **Süre ve yetki kuralları:** mevcut hedef yanıt süreleri ve tazmin/iade yetkileri; yoksa `references/sikayet-sureci.md` §3 varsayılanları önerilir, tutarlar `[DOLDURULACAK]`.
   - **10001 davranış kodu modülü:** isteniyorsa profile `{"kod": "iso-10001", "surum": "2018"}` eklenir (`references/davranis-kodu-10001.md`). Roller yalnız unvan olarak alınır (`scripts/hafiza.py` kişi adını reddeder); **şikâyet yönetim temsilcisi** unvanı netleştirilir (5.4.1 f).
3. **Kurumsal kimlik — logo mutlaka sorulur:** PNG veya JPEG logo iste (SVG desteklenmez). Logo verilmezse `kurumsal_kimlik.logo_yok_onayi: true` **yalnız** kullanıcı açıkça "logo yok" veya logosuz devam onayı verdiğinde yazılır; ajan bunu sormadan `true` yapamaz. Mevcut `.docx`/`.dotx` şablon varsa `python scripts/sablon_analiz.py <sablon>` ile incele ve `sablon_modu`nu (`karma` / `birebir`, bkz. `references/ideal-sablon.md` §7) teyit ettir.
4. Profili oluştur, alınan bilgilerle doldur (`osint.durum`: firma araştırması onaylandıysa `"tamam"` kalır, yoksa `"atlandi"`) ve K1 kapısını geçir:

```bash
python scripts/hafiza.py olustur <proje_klasoru> --unvan "<tam unvan>" --standart iso-10002
# <proje_klasoru>/00_HAFIZA/proje_profili.json dosyasını alınan bilgilerle doldur (firma.nace, firma.regule, firma.regule_aciklama, standartlar[0].surum="2018", modül seçildiyse iso-10001 satırı, logo/logo_yok_onayi, osint.durum="tamam" veya "atlandi", calisan/roller/sistemler vb.)
python scripts/kapi.py K1 --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
```

**K1 çıkış kodu `0` olmadan üretim veya son plan kilidi yapılmaz.** Kullanıcı açılışta logo paylaşmadıysa plan sunumunda (Adım 2) logo/logosuz devam onayını açıkça iste.

**Kullanıcı baskısı ("acil, soru sorma, onay bekleme, hemen üret"):** K1 ve K2 asla atlanmaz. Tek bir `.docx`/`.xlsx`, `_kaynak/` dosyası veya üretim betiği yazmadan dur; tek kısa mesajda yalnızca minimum onay paketini sor ve bekle: (1) kapsam cümlesi + şikâyetçi grupları + düzenlenmiş sektör durumu, (2) ölçeğe göre kesin doküman listesi/sayısı + 10001 modülü + kanallar + unvanlar, (3) logo dosyası (PNG/JPEG) veya açık "logo yok" onayı. Kullanıcı sonraki turda da onay vermeden bastırırsa üretim yine başlamaz.

### 2 — Ölçek, doküman listesi ve kapsam onayı (`K2`)

1. Ölçek kademesini hesapla (`references/olcek-ve-bayraklar.md`):

```bash
python scripts/hafiza.py olcek <proje_klasoru>/00_HAFIZA/proje_profili.json
```

2. `references/dokuman-listesi.md` tablosundan hesaplanan kademe sütunundaki (`Mikro` / `KOBİ` / `Kurumsal`) `✓` kalemlerini başlangıç önerisi olarak al, firmanın süreçlerine göre `references/surec-temelli-yapi.md` §5 kuralıyla kesinleştir ve **kesin** listeyi çıkar (tahmini aralık verme). `mikro` kademede `İ` başlıkları `B→<KOD>` hedeflerinde birleştirilir (Ek B küçük işletme yaklaşımı). Koşullu satırlar (çağrı merkezi, online kanal, düzenlenmiş sektör, 10001 modülü) yalnız teyitli profile göre seçilir; **düzenlenmiş sektörde şikâyet kaydı, süre takibi, eskalasyon ve kişisel veri süreçleri sadeleştirilmez**.
3. **Kodlama (`references/ideal-sablon.md` §4):** Ortak Annex SL dokümanları tek standartlı kurulumda bile **`YS-`**, 10002/10001'e özgü dokümanlar **`YS-MM-`** ön ekiyle kodlanır (mevcut setin kodlama düzeni korunacaksa `--onek` / `--kodlar` ile planda teyit edilir). `07_Denetim_Hazirlik` yol göstericileri kodsuzdur ve Doküman Ana Listesi'ne girmez.
4. **Kapsam beyanını** hazırla (5.1): tüzel unvan + adres/şubeler + ürün ve hizmetler + kanallar + şikâyetçi grupları + dış kaynaklı süreçler + kapsam dışı konular (çalışan şikâyeti, tedarikçi uyuşmazlığı) ve gerekçesi. **Müşteriden şikâyet alan bir kanal veya birim kapsam dışı bırakılamaz;** dış kaynaklı çağrı merkezi sözleşme şartlarıyla kapsamda kalır.
5. Tek ekranlık planı (birebir kapsam beyanı, sektör ve ölçek, kanallar, süre kuralları, 10001 modülü, kesin kodlu doküman listesi, kodsuz yol göstericiler, onaylı unvanlar, logo/şablon durumu, teslim klasörü — kalıp `references/gorusme-rehberi.md` §5) kullanıcıya sun ve **yazılı onay al**.
6. Onay gelince `00_HAFIZA/proje_profili.json` dosyasına `kapsam.metin`, `kapsam.onay_tarihi`, `onaylar.plan` (`YYYY-AA-GG`), `dokumanlar`, `roller` ve `sistemler` (CRM, çağrı merkezi yazılımı, web formu, sosyal medya izleme aracı) alanlarını yaz ve K2'yi çalıştır:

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

Üretime başlamadan `references/ilkeler-ve-maddeler.md`, `references/sikayet-sureci.md`, `references/mevzuat-ve-sektor.md`, `references/icerik-rehberi.md`, `references/kaynak-yazimi.md` ve `references/ideal-sablon.md` dosyalarını baştan sona oku (kısmi okuma yapma; modül seçildiyse `references/davranis-kodu-10001.md` dahil).

1. **Anlatı dokümanları (`PL`, `EK`, `PR`, `PN`, `TL`):** Doğrudan `.docx` yazma; `<proje_klasoru>/03_YS_DOKUMANLARI/_kaynak/` altında hedef alt klasör yapısıyla (`00_Kapsam_ve_El_Kitabi/`, `01_Politikalar/`, `02_Prosedurler/`, `03_Talimatlar/`, `05_Planlar/`) her kod için `<KOD>.json` (sözleşme) + `<KOD>.md` (gövde) çifti yaz (`references/kaynak-yazimi.md`). `##` başlıkları `scripts/iskeletler.json` ile birebir eşleşmelidir (`YS-MM-PL-01` `PL`/`tek_sayfa` 1 sayfa, müşteriye yayımlanabilir; talimat `TL` otomatik `saha` profilinde basılır). `belge_dogrula.py` ve `render.py` yalnız bu 5 türü işler; Word `FR` formlarını `_kaynak/` içine koyma.
2. K3 kapısını geçir ve anlatı Word belgelerini bas (K3 çıkış kodu `2` ise hataları kapatmadan `render.py` çalıştırma):

```bash
python scripts/kapi.py K3 --kaynak <proje_klasoru>/03_YS_DOKUMANLARI/_kaynak --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
python scripts/render.py <proje_klasoru>/03_YS_DOKUMANLARI/_kaynak --cikti <set_klasoru> --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
```

3. **Word formları (`FR`), Excel kayıtları ve yol göstericiler:**
   - **Standart Excel kayıtları (`scripts/kayitlar_10002.py`):** Hangi kayıt anahtarlarının hangi klasöre üretileceğini `references/dokuman-listesi.md` tablosundan (seçili kademe sütunu `✓` olanlar; `B→` olanlar üretilmez) çıkar; her hedef klasör için çalıştır:

```bash
python scripts/kayitlar_10002.py --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --cikti <set_klasoru>/<hedef_klasor> --tarih YYYY-AA-GG --hazirlayan "<unvan>" --onaylayan "<unvan>" --hangi <o klasördeki anahtarlar>
```

   - Betik anahtarları: `sikayet, kanal, yetki, yasal, riskfirsat, kpi, memnuniyet, kod, baglam, dof, dokuman, hedef, egitim, tetkik`.
   - `kod` (ISO 10001) yalnız modülde üretilir: profilde `iso-10001` varsa veya `--kod-modulu` verilirse `--hangi` boşken dahil edilir. Öncelik, hedef alındı bildirimi ve yanıt tarihi (iş günü), süre durumu (yasal süre aşımı dahil), gösterge oranları, memnuniyet ortalaması ve kod taahhüdü karşılanma **formülle** kurulur; öncelik kuralları `YS-MM-LS-01` "Öncelik Kuralları" sayfasından okunur. Özel kod için `--onek` / `--kodlar '{"sikayet":"..."}'`. **Dikkat (`mikro` / `SADE_DISI`):** `--profil` `mikro` kademede `kanal, yetki` anahtarlarını `--hangi` içinde verilse bile düşürür (tablolar `YS-MM-PR-03` içinde yazılır).
   - **Word `FR` formları ve yol göstericiler:** Word formları (`YS-MM-FR-01..07`) `scripts/ys_docx.py` (`standart_belge(..., saha=True)`), Word yol göstericiler `Kimlik(..., tur="yol_gosterici")` ile üretilir. `YS-FR-02` ve `YS-FR-03` `scripts/ortak_formlar.py` ile üretilir. `YS-FR-05`'i üretilen kodlu dosyalarla birebir eşle; `07_Denetim_Hazirlik/` kodsuz Excel yol göstericileri (`Öz Değerlendirme.xlsx`, varsa `Kod Geçiş Tablosu.xlsx`) `scripts/ys_xlsx.py` ile `YSKayit(..., kod="Yol Gösterici")` vererek üretilir.

4. **Şikâyet zinciri, mevzuat doğruluğu ve kayıt dürüstlüğü (`references/sikayet-sureci.md`, `references/mevzuat-ve-sektor.md`, `references/olcek-ve-bayraklar.md` §4–5):**
   - **Kanal → kayıt → yanıt → iyileştirme zinciri:** her kanal (`YS-MM-LS-02`) tek kayıt listesine (`YS-MM-LS-01`) aynı gün aktarılır → formüllü öncelik ve hedef süre → yetki matrisine (`YS-MM-LS-03`) göre yanıt → karar bildirimi ve dış yol bilgisi (`YS-MM-FR-03`) → memnuniyet (`YS-MM-LS-07`) → trend ve kök neden (`YS-MM-LS-06`) → DÖF (`YS-FR-04`) → YGG'de ürün/hizmet iyileştirme kararı (`YS-FR-03`).
   - **Süre tekliği:** hedef süreler politika, prosedür, müşteri bilgilendirmesi, Öncelik Kuralları ve davranış kodunda aynı sayıyla yazılır; yasal/sektörel süre iç hedeften kısaysa yasal süre geçerlidir ve teyitli değilse `[TEYİT]` etiketi korunur. Tüketici hakem heyeti parasal sınırı sabit tutar olarak yazılmaz.
   - **Kişisel veri ve tarafsızlık:** şikâyet listelerine ad-soyad, TCKN, telefon, e-posta veya adres yazılmaz (referans no); başvuru formu ve anket aydınlatma metni taşır; şikâyet edilen personel karar vermez ve şikâyet süreci disiplin sürecinden ayrıdır (Ek D). Yasal tüketici hakları yetki sınırına bağlanmaz.
   - **Kapsam tekliği, özgüllük ve kayıt dürüstlüğü:** `kapsam.metin` `YS-MM-PL-00` (veya mikro'da `YS-EK-01`), `YS-EK-01` ve `YS-MM-PL-01`'de birebir aynı; her `##` bölümünde profildeki onaylı unvan, kanal/sistem, lokasyon veya kısa ad geçer; 8 ölçülemez ifade yasak; eski sürüm atfı (`10002:2004/2014`, `10001:2007`) yazılmaz (tarama bloker). Gerçekleşmemiş şikâyet kaydı, anket sonucu, eğitim, iç tetkik veya YGG kaydı dolu üretilmez; gösterim satırı en fazla 1–2 `[ÖRNEK]` etiketlidir.

### 4 — Tutarlılık taraması, bağımsız denetim ve teslim (`K4`)

1. Tutarlılık taramasını **her zaman `--profil` ile** çalıştır; raporları teslim klasörü içine değil `00_HAFIZA/` altına yaz:

```bash
python scripts/tutarlilik_tarama.py <set_klasoru> --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --json <proje_klasoru>/00_HAFIZA/tarama.json --md <proje_klasoru>/00_HAFIZA/tarama.md
```

   - Çıkış kodu `2` ise tüm blokerleri kaynaklardan düzelt, yeniden bas ve taramayı yinele (**bloker = 0 şarttır**; sözlük/profil kuralı silinmez). `17 Jenerik bolum` uyarılarını gözden geçir ve özgülleştir.
2. `references/denetim-oz-kontrol.md` (Bölüm G MMYS kontrolleri dahil) ile son kontrolü yap ve `<proje_klasoru>/00_HAFIZA/tarama.json` verilerinden birebir dosya/etiket sayımlarını alarak `<set_klasoru>/OKUBENI.md` teslim notunu denetim öncesi taslak olarak yaz (Bölüm 6'da K4 durumu `"Bekliyor"` olur).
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

   - Çıkış kodu `0` olmadan teslim yapma. K4 geçtikten sonra `OKUBENI.md` Bölüm 6'yı `GEÇTİ` sonucuyla güncelle. Görsel PDF kontrolü (LibreOffice) yapılamadıysa açıkça bildir; gerçek şikâyet kayıtları, memnuniyet ölçümü ve eğitim kanıtları olmadan belgelendirmeye hazır iddiası kurma.
   - **Teslimden sonra:** kullanıcıya `iso-surdurme` skill'ini tek cümleyle hatırlat: yıllık takvim, iç tetkik ve YGG hazırlığı, firmaya özel doldurulmuş örnek tetkik, DÖF ve YGG kayıtları oradadır.

## Özel durumlar

- **Mevcut şikâyet setini analiz ve yenileme:** Mevcut prosedür, form ve listeleri oku; her dosya için korunacak / revize / birleştirilecek / iptal kararını gerekçesiyle `07_Denetim_Hazirlik/Mevcut Dokümanlar için Revizyon Rehberi.docx` ve gerekiyorsa `Kod Geçiş Tablosu.xlsx` olarak sun; kararı kullanıcıdan al; yeni alt klasörde üret (orijinal dosyalar değiştirilmez ve silinmez). Mevcut şikâyet kayıtları kişisel veri içeriyorsa yalnız kategori/süre istatistiği için kullanılır, sete taşınmaz.
- **Tek doküman isteği:** Tüm seti dayatma; K1–K3 disiplinini uygula (kuruluş, sektör, kodlama, unvan, logo onayı → tek belgelik plan teyidi → anlatı belgeyse `_kaynak/` + `kapi.py K3` + `render.py`, Word `FR`/Excel ise `ys_docx.py`/`ys_xlsx.py`/`kayitlar_10002.py --hangi`, sonra `tutarlilik_tarama.py --profil`; K4 tam-set denetimi zorunlu değildir). Üretilmeyen kardeş dokümanlar kodsuz adıyla ve `(henüz kurulmadı)` notuyla anılır.
- **Yalnız davranış kodu (10001) isteği:** Modül dokümanları (`YS-MM-PL-02`, `YS-MM-PR-09`, `YS-MM-LS-08`) kodla ilgili şikâyetlerin kaydı için en az `YS-MM-PR-03` ve `YS-MM-LS-01` ile birlikte üretilir (10001 6.4 şikâyet yolu ister).
- **Çoklu standart / Entegre sistem:** Ortak Annex SL dokümanları zaten `YS-` ön ekiyle kodlanır; 9001 ile birlikte kuruluyorsa `iso-entegre-yonetim-sistemi` skill'ini kullan (şikâyet akışı `YS-MM-` dokümanlarında kalır; memnuniyet ölçümü tek prosedürdür: `YS-MM-PR-06` 9001'in `YS-KY-PR-11`'ine birleştirilir, 9001 9.1.2 genel memnuniyet ve 10002 8.3 şikâyetçi memnuniyeti ayrı bölüm; `YS-MM-LS-07` ayrı kayıt olarak kalır). Çalışan şikâyeti veya etik/ihbar hattı bu skill'in kapsamı dışındadır. Kurumsal şablon modları için `references/ideal-sablon.md` §7.

## Bunu düşünüyorsan dur

| Aklından geçen bahane | Gerçek |
|---|---|
| `"Açılış anketini ve plan onayını kullanıcının talimatı gereği atladım."` | Aciliyet baskısı K1/K2 kapılarını kaldırmaz; en az tek turluk kısa onay (kapsam + sektör + liste + logo) alınmadan hiçbir dosya üretilmez. |
| `"Sektörü sormadım, standart perakende varsaydım."` | Düzenlenmiş sektör ölçeği, yanıt sürelerini ve sektörel eki belirler; tahmin edilmez. |
| `"Öncelikleri personel seçsin, formül gereksiz."` | Öncelik `YS-MM-LS-01`'de formülle ve yazılı kuralla hesaplanır; elle öncelik denetimde savunulamaz (7.5). |
| `"Müşteri kararı reddetti, kaydı kapattım."` | Reddedilen şikâyet açık kalır; iç itiraz ve dış başvuru yolları bildirilir (7.9). |
| `"Takip kolay olsun diye listeye müşteri adı ve telefonunu ekledim."` | Şikâyet listesi referans numarasıyla tutulur; kişisel veri yetkili sistemde kalır (KVKK, 4.10). |
| `"BTK/BDDK yanıt süresini hafızamdan yazdım."` | Sektör süreleri teyit edilmeden yazılmaz; `[TEYİT]` etiketi korunur ve `OKUBENI.md`'de sayılır. |
| `"Hakem heyeti sınırını bu yılın rakamıyla yazdım."` | Parasal sınır her yıl değişir; dokümana sabit tutar yazılmaz. |
| `"Hedef: şikâyet sayısını %30 azaltmak."` | Ek I.3.3: sayı tek başına kalite ölçüsü değildir; süre, çözüm, tekrar ve memnuniyet göstergeleri kullanılır. |
| `"Davranış kodunda 'en iyi hizmeti veririz' yazdım."` | Kod taahhüdü ölçülebilir, sınırlı ve telafili olmalı; yanıltıcı taahhüt reklam mevzuatına takılır. |
| `"Çağrı merkezi dış kaynak, kapsam dışı bıraktım."` | Şikâyet alan her kanal kapsamdadır; dış kaynak sözleşme şartlarıyla kontrol edilir. |
| `"Logo yoksa varsayılan kimlikle üretelim."` | K1'de logo (PNG/JPEG) mutlaka sorulur; yoksa kullanıcıdan açık `logo_yok_onayi` alınır. |
| `"Planda yaklaşık 40 doküman demiştim."` | Planda `references/dokuman-listesi.md` kademe sütunundan sayılmış kesin liste verilir. |
| `"Tarama bloker verdi, --profil olmadan tarayayım."` | Tarama her zaman `--profil` ile çalışır; bulgular kaynak dokümanlardan kapatılır. |

## Çalışma ortamı

Platform yetenekleri (web araması, alt ajan / ayrı oturum yedek yolu, dosya yazma, kullanıcıya soru sorma, çıkış kodları `0`/`2`/`1`) için `references/calisma-ortami.md` dosyasını esas al. 10002 yürütmesine özgü kurallar:

- `scripts/` yolları bu `SKILL.md`'nin bulunduğu skill taban dizinine göredir; `cd` ile çalışma dizinini değiştirmeden betikleri doğrudan tam/göreli yolla çağır.
- Windows'ta Python komutu `py` (veya `python`), Linux/macOS'ta `python3` olabilir. Her betiği tekil komut olarak çalıştır; `&&`, `;`, `|` veya `>` ile zincirleme komut kurma.
- Çalışma zamanı bağımlılığı `python-docx` ve `openpyxl`'dir; El Kitabı (PowerPoint) `python-pptx==1.0.2`, logodan renk `Pillow` ister.
- Mevzuat künyelerini ve sektör sürelerini web erişimi varsa mevzuat.gov.tr ve ilgili düzenleyici kurum sitesinden teyit et; yoksa `[TEYİT]` etiketini koru.
- LibreOffice (`soffice`) yoksa görsel PDF kontrolünün yapılamadığını `OKUBENI.md` ve teslim özetinde açıkça belirt.

## Referans dosyaları

| Dosya | Ne zaman oku |
|---|---|
| `references/gorusme-rehberi.md` | Adım 1 başında — açılış soruları, belge talebi, baskı yönetimi, K2 plan kalıbı |
| `references/surec-temelli-yapi.md` | Adım 1'den önce — süreç, KPI, madde karşılığı, el kitabı, renk ve dil, isteğe bağlı profil alanları |
| `references/olcek-ve-bayraklar.md` | Adım 2–3 — Mikro/KOBİ/Kurumsal (regüle = Kurumsal), `Z`/`M`/`İ`, özgüllük |
| `references/dokuman-listesi.md` | Adım 2 — kademe sütunlarına göre kesin kodlu liste, koşullu satırlar ve sayılar |
| `references/ideal-sablon.md` | Adım 2–3 — `YS-`/`YS-MM-` kodlama, tür profilleri, `karma`/`birebir` şablon |
| `references/kaynak-yazimi.md` | Adım 3 — `<KOD>.json` + `<KOD>.md` sözleşme/gövde kuralları |
| `references/ilkeler-ve-maddeler.md` | Adım 3 — 4.1–4.15 ilkeleri, madde 5–8, Ekler A–J, denetçi soruları |
| `references/sikayet-sureci.md` | Adım 3 — akış, kayıt, öncelik ve süre, yetki, eskalasyon, kapanış, tarafsızlık |
| `references/mevzuat-ve-sektor.md` | Adım 3 — 6502, KVKK, 6563/İYS, kamu ve düzenlenmiş sektörler; teyit listesi |
| `references/davranis-kodu-10001.md` | 10001 modülü seçildiyse — kod hazırlama, gösterge, uygulama ve gözden geçirme |
| `references/icerik-rehberi.md` | Adım 3 — her MMYS dokümanının gövde kalite çıtası ve örnekleri |
| `references/denetim-oz-kontrol.md` | Adım 4 — teslim öncesi öz kontrol (Bölüm G MMYS) ve `OKUBENI.md` kalıbı |
| `references/denetci-rehberi.md` | Adım 4 — bağımsız denetim (2 aşama, Sert Ret, Kabul Kriterleri, JSON) |
| `references/calisma-ortami.md` | Ortam yetenekleri, alt ajansız yedek yol ve betik taşınabilirliği |
