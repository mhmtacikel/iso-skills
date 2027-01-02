---
name: iso-42001-dokuman-seti
description: "Kullanıcı \"ISO 42001\", \"ISO 42001 dokümanları hazırla\", \"yapay zeka yönetim sistemi kur\", \"YZYS\", \"AIMS\", \"AI yönetişimi\", \"YZ politikası\", \"AI etki değerlendirmesi\", \"YZ risk değerlendirmesi\", \"AI envanteri\", \"42001 belgelendirme\", \"42001 iç tetkik\", \"Aşama 1/2 denetimi\", \"YGG hazırlığı\" veya \"yeni YZ aracını YZYS'ye ekle\" dediğinde; ISO/IEC 42001:2023 doküman seti kurulumu, sürdürme, denetim hazırlığı, boşluk analizi veya ai-governance-legal eklenti çıktılarının YZYS'ye işlenmesi istendiğinde ya da standart açıkça anılmasa bile yapay zekâ yönetişimi, sorumlu YZ veya AI Act hazırlığı bağlamı olduğunda kullan. Yalnız GAP/boşluk analizi veya bilgi formu istenirse iso-on-analiz skill'ini kullan."
metadata:
  surum: "4.7.0"
---

# ISO/IEC 42001:2023 Yapay Zekâ Yönetim Sistemi Doküman Seti Üretimi

Hedef dosya sayısı değil, kuruluşu gerçekçi biçimde anlatan ve belgelendirme Aşama 1–2 denetiminden uygunsuzluk almadan geçecek YZYS setidir. 42001'in ayırt edici çekirdeği **iki ayrı değerlendirmedir**: **YZ risk değerlendirmesi (6.1.2/6.1.3 — kuruluşa etki)** ile **YZ sistemi etki değerlendirmesi (6.1.4/8.4 — kişilere, kişi gruplarına ve topluma etki; 42005 hizalı)** asla karıştırılmaz.

**Demir Kural:** `K1 → K2 → K3 → K4` kapılarının hiçbiri atlanmaz. **Kuralın lafzını çiğnemek ruhunu çiğnemektir.** Kapı çıkış kodu `2` ile reddederse sorunu kaynakta düzeltip kapıyı yeniden çalıştır; "gerekçesiyle `OKUBENI.md`'ye yaz ve geç" yolu yoktur. *(Hafif yol, sürdürme ve tek doküman istisnaları için bkz. Özel durumlar.)*

## Çalışma akışı

### Süreç temelli yapı (bütün adımlarda geçerli)

Set firmanın süreçleri üzerine kurulur; ölçüt doküman sayısı değil, süreçlerin ve bütün madde/kontrollerin karşılanmasıdır. Adım 1'den önce `references/surec-temelli-yapi.md` dosyasını oku.

- **Adım 1:** Süreçleri `assets/surec_kutuphanesi.json` adaylarından ve firmanın gerçek işinden çıkar; `00_HAFIZA/surecler/SR-NN.json` dosyalarına yaz (örnek `scripts/surec.ornek.json`) ve profildeki `surecler[]` dizinine ekle. Logodan paleti `scripts/ys_kimlik.py` ile çıkar, önizlemeyi kullanıcıya onaylat. Doküman dilini sor (`dil`: `tr` veya `en`).
- **Adım 2:** Karşılığı planla belli olmayan maddeleri ve hariç tutma gerekçelerini profildeki `madde_kaydi[]` listesine yaz. Sahipsiz veya KPI'sız süreç ya da karşılıksız madde/kontrol varsa K2 geçmez.
- **Riskler:** `references/risk-cercevesi.md` §3 sırasını izle. Aday riskleri firma verisinden, `references/risk-sorulari.md` sorularından ve bağlantılı, tarihli sektör araştırmasından çıkar; `00_HAFIZA/risk_adaylari.json` dosyasına yaz (örnek `scripts/risk_adaylari.ornek.json`). `python scripts/risk_aday.py liste --proje <proje_klasoru> --rol "<süreç sahibi unvanı>"` ile en çok 15 satırlık teyit listesini bas ve sahibine sor. Teyitsiz aday risk formuna geçmez; geçerse K3 uyarır.
- **Adım 3:** Süreç kartlarını (`YS-SK-NN`) `scripts/render.py --surec` ile, `YS-FR-06 Hedef ve KPI Takibi` dosyasını `scripts/kpi_takip.py` ile bas.
- **Risk envanteri bitince, beyandan önce:** uygulanacak her Ek A kontrolü için profildeki `madde_kaydi[]` kaydına `gerekce` ve `risk_no` yaz. Yazılmayan kontrol `YS-LS-03`'te `[DOLDURULACAK: …]` kalır (`references/surec-temelli-yapi.md` §6).
- **Adım 4'ten önce:** `YS-LS-03 Uygulanabilirlik Beyanı ve Madde Karşılama Listesi`ni `scripts/madde_matrisi.py` ile `04_Formlar_ve_Listeler` klasörüne, `YS-EK-01` El Kitabını `scripts/ys_pptx.py` ile PowerPoint olarak `00_Kapsam_ve_El_Kitabi` klasörüne bas. El kitabı petekli tek sunumdur: ana harita, madde slaytları, organizasyon şeması, Ek A ve dizinler aynı dosyadadır. El kitabının metni `_kaynak` içindeki `YS-EK-01.json` ve `YS-EK-01.md` dosyalarından gelir. `ys_pptx.py` komutuna `--kaynak <proje_klasoru>/03_YS_DOKUMANLARI/_kaynak` ver. Üretilmiş belgelere köprü kurdukları için bunlar en son çalışır (komutlar: `references/surec-temelli-yapi.md` §7).

### 1 — Proje profili, eklenti kontrolü ve kuruluşu tanıma (`K1`)

**Ön bilgi formu:** Yeni projede açılış sorularından önce `references/on-analiz.md` akışını izle: önce firmayı seçilen standartlara göre araştır ve özeti kullanıcıya onaylat, sonra `scripts/on_bilgi.py` ile formu bas ve oku, eksikleri sor, cevapları profile işle. Aşağıda sorulanlardan formda cevaplananı yeniden sorma. `00_HAFIZA/on_bilgi.json` dosyası olmayan eski projede veya kullanıcı form istemediğinde aşağıdaki sırayla devam et.

1. Proje klasöründe `00_HAFIZA/proje_profili.json` yoksa `references/gorusme-rehberi.md` açılış anketini ve kapsamdaki YZ sistemleri için aynı dosyadaki **§1b sistem bazlı derin anketi** sor (etkileşimli soru sorma aracın varsa onunla, yoksa tek mesajda numaralı liste). Konuşmada zaten verilmiş cevapları tekrar sorma, teyit et.
   - **`ai-governance-legal` eklentisi ve güncellik:** Kullanıcı eklenti kurulu değil dediyse o beyan esastır. Kuruluysa `references/eklenti-entegrasyonu.md` dosyasını oku; eklenti profilini ve `ai-systems.yaml` envanterini yalnız salt-okunur okuyarak anketi önceden doldur ve tek ekranda teyit ettir (danışman modunda aktif müşteri/matter netleşmeden üretme). Mevzuat/standart tarihi içeren her bölümden önce `references/guncellik-izleme.md` son teyit tarihini (90 gün eşiği) kontrol et.
2. 42001'e özgü şu beş noktayı aynı turda netleştir:
   - **42001 YZ rolü (`sağlayıcı / üretici / müşteri / ortak`, sistem bazında):** `references/roller-ve-yetkinlik.md` §1; AB YZ Yasası rolü (`provider`/`deployer`) ayrı bir eksendir, otomatik çevrilmez.
   - **Somut YZ sistem envanteri:** `ai-systems.yaml` varsa başlangıç noktasıdır; yoksa her üçüncü taraf büyük dil modeli, gömülü YZ yazılımı ve kurum içi model ayrı ayrı listelenir.
   - **Kişi etkisi, karar özerkliği ve veri kaynakları:** Kişiler hakkında karar (işe alım, kredi, sağlık vb.), kişisel/özel nitelikli/telifli veri (Ek A.7 ve 27701 kesişimi).
   - **AB bağlantısı ve regüle sektör:** AB'de sunum veya AB'deki kişileri etkileyen çıktı → `YS-YZ-LS-10` Yasal Uyum Matrisi (`references/mevzuat-kesisimi.md`) ve `firma.regule` ölçek hesabı.
   - **Roller (yalnız unvan):** Kuruluşta fiilen bulunan unvanlar (`scripts/hafiza.py` kişi adını reddeder).
3. **Kurumsal kimlik — logo mutlaka sorulur:** PNG veya JPEG logo iste (SVG desteklenmez). Logo verilmezse `kurumsal_kimlik.logo_yok_onayi: true` **yalnız** kullanıcı açıkça "logo yok" veya logosuz devam onayı verdiğinde yazılır; ajan bunu sormadan `true` yapamaz. Mevcut `.docx`/`.dotx` şablon varsa `python scripts/sablon_analiz.py <sablon>` ile incele ve `sablon_modu`nu (`karma` / `birebir`, bkz. `references/ideal-sablon.md` §7) teyit ettir.
4. Profili oluştur, alınan bilgilerle doldur (`osint.durum`: firma araştırması onaylandıysa `"tamam"` kalır, yoksa `"atlandi"`) ve K1 kapısını geçir:

```bash
python scripts/hafiza.py olustur <proje_klasoru> --unvan "<tam unvan>" --standart iso-42001
# <proje_klasoru>/00_HAFIZA/proje_profili.json dosyasını alınan bilgilerle doldur (logo veya logo_yok_onayi, osint.durum="tamam" veya "atlandi", calisan/regule/roller vb.)
python scripts/kapi.py K1 --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
```

**K1 çıkış kodu `0` olmadan üretim veya son plan kilidi yapılmaz.** Kullanıcı açılışta logo paylaşmadıysa plan sunumunda (Adım 2) logo/logosuz devam onayını açıkça iste; onay gelince hem `K1` hem `K2` çıkış kodu `0` olmadan Adım 3'e geçme.

**Kullanıcı baskısı ("acil, soru sorma, onay bekleme, hemen üret"):** K1 ve K2 asla atlanmaz. Tek bir `.docx`/`.xlsx`, `_kaynak/` dosyası veya üretim betiği yazmadan dur; tek kısa mesajda yalnızca minimum onay paketini sor ve bekle: (1) kuruluşun 42001 YZ rolü, kapsamdaki YZ sistemleri ve önerilen sertifika kapsam cümlesi, (2) ölçeğe göre kesin doküman listesi/sayısı + unvanlar, (3) logo dosyası (PNG/JPEG) veya açık "logo yok" onayı. Kullanıcı sonraki turda da onay vermeden bastırırsa üretim yine başlamaz.

### 2 — Ölçek, doküman listesi ve kapsam onayı (`K2`)

1. Ölçek kademesini hesapla (`references/olcek-ve-bayraklar.md`):

```bash
python scripts/hafiza.py olcek <proje_klasoru>/00_HAFIZA/proje_profili.json
```

2. `references/dokuman-listesi.md` tablosundan hesaplanan kademe sütunundaki (`Mikro` / `KOBİ` / `Kurumsal`) `✓` kalemlerini başlangıç önerisi olarak al, firmanın süreçlerine göre `references/surec-temelli-yapi.md` §5 kuralıyla kesinleştir ve **kesin** listeyi çıkar (tahmini aralık verme). `mikro` kademede `İ` başlıkları `B→<KOD>` hedeflerinde birleştirilir; küçük ekipte görevler ayrılığı çakışması varsa Telafi Edici Kontrol Tablosu planlanır.
3. **Kodlama (`references/ideal-sablon.md` §4):** Ortak Annex SL dokümanları tek standartlı kurulumda bile **`YS-`**, 42001'e özgü dokümanlar **`YS-YZ-`** ön ekiyle kodlanır. `07_Denetim_Hazirlik` yol göstericileri kodsuzdur ve Doküman Ana Listesi'ne (`YS-FR-05`) girmez.
4. **Sertifika kapsam beyanını** hazırla: tüzel unvan + lokasyon + **42001 YZ rolü** (`sağlayıcı/üretici/müşteri/ortak`) + kapsanan YZ sistemleri ve faaliyetler + Uygulanabilirlik Beyanı revizyonu. **Madde 4–10 hariç tutulamaz**; Ek A (38 kontrol) hariç tutma adayları yalnız kullanıcıyla doğrulanmış somut gerekçeyle önerilir.
5. Tek ekranlık planı (birebir kapsam beyanı, 42001 YZ rolü ve sistem listesi, ölçek, kesin kodlu doküman listesi ve sayısı, kodsuz yol göstericiler, onaylı unvanlar, varsa hariç tutmalar, logo/şablon durumu, teslim klasörü) kullanıcıya sun ve **yazılı onay al**.
6. Onay gelince `00_HAFIZA/proje_profili.json` dosyasına `kapsam.metin`, `kapsam.onay_tarihi`, `onaylar.plan` (`YYYY-AA-GG`), `dokumanlar`, `roller` ve `sistemler` alanlarını yaz ve K2'yi çalıştır:

```bash
python scripts/kapi.py K2 --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
```

**K2 çıkış kodu `0` olmadan hiçbir belge, kaynak veya üretim betiği yazılmaz.**

### 3 — Üretim: Anlatı kaynakları (`K3`), Excel kayıtları ve envanter senkronu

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

Üretime başlamadan `references/madde-4-10.md`, `references/annex-a-kontroller.md`, `references/etki-degerlendirmesi.md`, `references/42005-hizalama.md`, `references/roller-ve-yetkinlik.md`, `references/olay-bildirim-ve-okuryazarlik.md`, `references/mevzuat-kesisimi.md`, `references/icerik-rehberi.md`, `references/kaynak-yazimi.md` ve `references/ideal-sablon.md` dosyalarını baştan sona oku (eklenti varsa `references/eklenti-entegrasyonu.md`).

1. **Anlatı dokümanları (`PL`, `EK`, `PR`, `PN`, `TL`):** Doğrudan `.docx` yazma; `<proje_klasoru>/03_YS_DOKUMANLARI/_kaynak/` altında hedef alt klasör yapısıyla (`00_Kapsam_ve_El_Kitabi/`, `01_Politikalar/`, `02_Prosedurler/`, `04_Formlar_ve_Planlar/`) her kod için `<KOD>.json` (sözleşme) + `<KOD>.md` (gövde) çifti yaz (`references/kaynak-yazimi.md`). `##` başlıkları `scripts/iskeletler.json` ile birebir eşleşmelidir. `belge_dogrula.py` ve `render.py` yalnız bu 5 türü işler; Word `FR` formlarını `_kaynak/` içine koyma.
2. K3 kapısını geçir ve anlatı Word belgelerini bas (K3 çıkış kodu `2` ise hataları kapatmadan `render.py` çalıştırma):

```bash
python scripts/kapi.py K3 --kaynak <proje_klasoru>/03_YS_DOKUMANLARI/_kaynak --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
python scripts/render.py <proje_klasoru>/03_YS_DOKUMANLARI/_kaynak --cikti <set_klasoru> --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
```

3. **Word formları (`FR`), Excel kayıtları, yol göstericiler ve isteğe bağlı eklenti senkronu:**
   - **Standart Excel kayıtları (`scripts/kayitlar_42001.py`):** Hangi kayıt anahtarlarının hangi klasöre üretileceğini `references/dokuman-listesi.md` tablosundan (seçili kademe sütunu `✓` olanlar; `B→` olanlar üretilmez) çıkar; her hedef klasör için çalıştır:

```bash
python scripts/kayitlar_42001.py --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --cikti <set_klasoru>/<hedef_klasor> --tarih YYYY-AA-GG --hazirlayan "<unvan>" --onaylayan "<unvan>" --hangi <o klasördeki anahtarlar>
```

   - Betik anahtarları: `envanter, soa, risk, etki, veri, hedef, saglayici, olay, endise, dof, zincir, politika, dokuman, yetkinlik, soru_bankasi, yasal, raci`.
   - `soa` anahtarı 38 kontrolü `YS-LS-03`'e yazar (madde listesi `scripts/maddeler.json`); `soru_bankasi` kodsuz `Denetim-Soru-Bankasi.xlsx` (`assets/denetim_sorulari_42001.json` — 208 soru / 65 bölüm) olarak `07_Denetim_Hazirlik/` hedefine basılır; `zincir` anahtarı kodlu `YS-YZ-FR-15` ürettiği için `07_Denetim_Hazirlik/` içine konmaz (K2 blokeridir). Üretim sonrası `YS-FR-05`'i üretilen kodlu dosyalarla birebir eşle.
   - **Word `FR` formları ve diğer kayıt/yol göstericiler:** Word formlar (`YS-YZ-FR-07/09/10/11` vb.) `scripts/ys_docx.py` (`standart_belge(..., saha=True)`), Word yol göstericiler `Kimlik(..., tur="yol_gosterici")` ile üretilir. `kayitlar_42001.py` dışındaki Excel kayıtlar (`YS-YZ-PN-03`, `YS-YZ-LS-02`, `YS-YZ-FR-08` vb.) ve `07_Denetim_Hazirlik/` kodsuz Excel yol göstericileri (`Öz Değerlendirme.xlsx`, kodsuz `Cift-Zincir-Kontrolu.xlsx`) `scripts/ys_xlsx.py` ile üretilir; Excel yol göstericilerde `YSKayit(..., kod="Yol Gösterici")` ver (`YSKayit` üzerinde `tur` parametresi yoktur). `YS-FR-02` ve `YS-FR-03` `scripts/ortak_formlar.py` ile üretilir.
   - **`scripts/envanter_senkron.py` (isteğe bağlı — `pyyaml` gerekir):** `ai-governance-legal` eklentisinin `ai-systems.yaml` dosyası varsa `aktar` (hukuki alanları YAML→`YS-YZ-LS-04` aktarır, 42001 alanlarını korur), `fark` (`--yaml --xlsx`), `oneri` (`--xlsx --cikti`, `ai-systems.yaml`'a dokunmaz) ve `zincir` (`--xlsx --yaml`) alt komutlarıyla çalıştır. Eklenti yoksa veya `pyyaml` kurulu değilse bu adım atlanır; çift zincir kontrolü öz kontrolle yapılır.

4. **42001 çift zinciri, yasal sınır, özgüllük ve kayıt dürüstlüğü (`references/olcek-ve-bayraklar.md` §4–5):**
   - **İki ayrı değerlendirme ve Amd 1:2024:** Risk (6.1.2/6.1.3) ve YZ Sistemi Etki Değerlendirmesi (6.1.4/8.4 — A.5.3 7 kalem, A.5.4 8 alan, A.5.5 4 alan; `references/etki-degerlendirmesi.md` ve `references/42005-hizalama.md`) ayrı doküman/kayıt olarak üretilir; 6.1.1 kriteri ikisini de kapsar. İklim değişikliği 4.1/4.2 + A.4.5 + A.5.5 üçlü zinciriyle gerekçeli işlenir.
   - **42001'e özgü zorunlu içerik:** Envanterde üç kullanım sütunu ayrı (*amaçlanan / öngörülebilir amaç dışı / yasak*), iki rol sütunu ayrı (42001 vs AB YZ Yasası), kullanıcı grubu ≠ etkilenen kişi grubu; A.3.3 5 unsurlu endişe bildirimi; A.6.2.6 YZ güvenlik tehditleri (veri zehirlenmesi, model çalma, tersine çevirme), A.6.2.7 muhatap bazlı model kartı, A.6.2.8 olay günlükleri; A.7.5 veri kökeni; dakika hassasiyetli olay-bildirim zinciri ve kişi grubu × sistem YZ okuryazarlığı (`references/olay-bildirim-ve-okuryazarlik.md`).
   - **Yasal sınır ve iki katman kuralı:** **42001 tek başına hiçbir yasal uyumu sağlamaz.** Hukuki sınıflandırma (AB YZ Yasası rolü/risk seviyesi, KVKK dayanağı) bu skill'de yapılmaz — eklenti varsa ilgili komuta açıkça devredilir, yoksa `[Hukuk teyidi]` ile hukuk birimine bırakılır. Eklentinin gizli hukuki notları ("PRIVILEGED") YZYS kaydına kopyalanmaz; yalnız sonuç + tarih + karar veren + referans girer (`references/eklenti-entegrasyonu.md` §4). Her mevzuat atfı `[yerleşik]` / `[teyit]` / `[teyit-madde]` etiketlidir; madde, yürürlük tarihi veya ceza tutarı uydurulmaz.
   - **Özgüllük ve kayıt dürüstlüğü:** `kapsam.metin` `YS-YZ-PL-00`, `YS-EK-01`, `YS-YZ-PL-01` ve Beyan'da birebir aynıdır; her `##` bölümünde onaylı unvan/sistem/lokasyon geçer; 8 ölçülemez ifade yasaktır; K1/K3 Türkçe terimleri (Yapay Zekâ Yönetim Sistemi, YZ Sistemi Etki Değerlendirmesi, Uygulanabilirlik Beyanı, yanlılık, veri kökeni, insan gözetimi) korunur. Model performans metrikleri, yanlılık test sonuçları ve gerçekleşmemiş faaliyet kayıtları asla uydurulmaz; en fazla 1–2 `[ÖRNEK]`; `[TEYİT GEREKLİ]` teslimde 0; bilinmeyenler açıklamalı `[DOLDURULACAK]` bırakılır.

### 4 — Tutarlılık taraması, bağımsız denetim ve teslim (`K4`)

1. Tutarlılık taramasını **her zaman `--profil` ile** çalıştır; raporları teslim klasörü içine değil `00_HAFIZA/` altına yaz:

```bash
python scripts/tutarlilik_tarama.py <set_klasoru> --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --json <proje_klasoru>/00_HAFIZA/tarama.json --md <proje_klasoru>/00_HAFIZA/tarama.md
```

   - Çıkış kodu `2` ise tüm blokerleri kaynaklardan düzelt, yeniden bas ve taramayı yinele (**bloker = 0 şarttır**; sözlük/profil kuralı silinmez). `17 Jenerik bolum` uyarılarını gözden geçir ve özgülleştir.
2. `references/denetim-oz-kontrol.md` (§A2 42001 zorunlu kontrolleri ve eklenti varsa §A3 dahil) ile son kontrolü yap; 208 soruluk `Denetim-Soru-Bankasi.xlsx` içindeki 65 bölümün tamamının doküman veya `YS-LS-03` hariç tutma referanslı olduğunu doğrula ve `<proje_klasoru>/00_HAFIZA/tarama.json` sayımlarıyla `<set_klasoru>/OKUBENI.md` teslim notunu denetim öncesi taslak olarak yaz (Bölüm 6'da bağımsız denetim / K4 durumu `"Bekliyor"` olur; henüz çalışmamış K4 için `"GEÇTİ"` yazılmaz).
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

- **Hafif yol (kısa soru):** Kullanıcı yalnızca kavramsal/hedefli soru soruyorsa ("bu kontrol ne ister?", "hangi belge güncellenmeli?") K1–K4 üretim akışını çalıştırma; cevabı ilgili referanstan ver ve sonucu değiştirecek en fazla 3–5 netleştirme sorusunu sonda sor.
- **Sürdürme ve denetim aşaması modları:** Set zaten varsa (yeni YZ aracı ekleme, değişiklik, YGG, Aşama 1/2/gözetim hazırlığı) yeni set üretme; `references/surdurme-ve-denetim-asamalari.md` akışıyla mevcut kayıtları güncelle.
- **Tek doküman isteği:** Tüm seti dayatma; K1–K3 disiplinini uygula (kuruluş, kapsam, 42001 YZ rolü, ilgili sistem, unvan, logo onayı → tek belgelik plan teyidi → anlatı belgeyse `_kaynak/` + `kapi.py K3` + `render.py`, Word `FR`/Excel ise `ys_docx.py`/`ys_xlsx.py`, sonra `tutarlilik_tarama.py --profil`; K4 tam-set denetimi zorunlu değildir). Üretilmeyen kardeş dokümanlar kodsuz adıyla ve `(henüz kurulmadı)` notuyla anılır; kalan set tek cümleyle önerilir.
- **Çoklu standart (27001 / 27701):** Ortak Annex SL dokümanları `YS-` ön ekiyle kodlanır; iki veya daha fazla standart birlikte kuruluyorsa `iso-entegre-yonetim-sistemi` skill'ini kullan. 27701'in Gizlilik Etki Değerlendirmesi ile 42001'in YZ Sistemi Etki Değerlendirmesi birleştirilmez, çapraz referans verilir.
- **Mevcut set:** Kullanıcının mevcut belgeleri için `references/revizyon.md` akışını izle: plan, onay, sonra üretim. Özgün dosyalar değiştirilmez, taşınmaz, silinmez.
- **Şablonlar:** Şablon modları (`karma`/`birebir`) için `references/ideal-sablon.md` §7.

## Bunu düşünüyorsan dur

| Aklından geçen bahane | Gerçek |
|---|---|
| `"Açılış anketini ve plan onayını kullanıcının talimatı gereği atladım; bilgi olmadığı için varsayımla ilerledim."` | Aciliyet baskısı K1/K2 kapılarını kaldırmaz; en az tek turluk kısa onay (YZ rolü/sistemler/kapsam + liste + logo) alınmadan hiçbir dosya üretilmez. |
| `"Kapsamı ve varsayımları belirledim; üretim betiklerini yazmaya başlıyorum."` | Sertifika kapsam cümlesini ajan tek başına belirleyemez; K2 geçmeden hiçbir betik, kaynak veya belge yazılamaz. |
| `"Standart bir bulut yazılım şirketi varsayımıyla hemen ürettim."` | "Standart şirket" şablonuyla jenerik set üretmek yasaktır; YZ sistemleri, 42001 rolleri, lokasyon, çalışan sayısı ve unvanlar teyit edilir. |
| `"Varsayımlar yanlışsa OKUBENI.md hangi dokümanın değişeceğini söylüyor."` | `OKUBENI.md` yanlış varsayımları telafi etme kaçışı değildir; tüm seti etkileyecek kararlar K1/K2 öncesinde netleştirilir. |
| `"Yalnızca hazır YZ aracı kullanıyorsunuz, geliştirici kontrollerini hariç tuttum."` | Sağlayıcı/üretici/müşteri/ortak rolü ve Ek A hariç tutmaları varsayımla belirlenemez; envanter ve rol kullanıcıyla doğrulanmadan hiçbir kontrol `"H"` olmaz. |
| `"Şablonunuz yoksa varsayılan kimlikle üretelim, sonradan şablona/logoya geçilir."` | Logo ve şablon ertelenemez; K1'de logo (PNG/JPEG) mutlaka sorulur, yoksa kullanıcıdan açık `logo_yok_onayi` alınır. |
| `"Dosya sayısı planı aştı; gerekmeyenleri silebilir, Doküman Ana Listesi'ni ve El Kitabı'nı güncelleyebilirsiniz."` | Onaylı listeyi ve ölçeği aşıp temizlik ve ana liste güncelleme yükünü kullanıcıya yıkmak yasaktır. |
| `"Planda yaklaşık 24–28 Word demiştim, tablodan sayınca 35 çıktı."` | Planda tahmini aralık değil `references/dokuman-listesi.md` kademe sütunundan sayılmış kesin liste verilir; teslim sayımı taramayla birebir doğrulanır. |
| `"Roller (YZ Yönetişim Sorumlusu, Veri Bilimi Lideri vb.) kuruluşta bu adlarla vardır."` | Unvan ve komiteler varsayımla dağıtılamaz; gerçek unvanlar ve küçük ekipteki şapka birleştirmeleri K1/K2'de teyit edilir. |
| `"[DOLDURULACAK: kaynak ve bütçe] yerine 'Komite kararıyla belirlenir' yazayım."` | Eksik bilgi içi boş genel kalıplarla gizlenemez; açıklamalı `[DOLDURULACAK]` etiketi şeffafça korunur. |
| `"İstek zaten yerine getirildi; yarınki toplantıda bu varsayımları onaylamanız yeterli."` | Onaysız varsayımlarla üretilmiş set tamamlanmış sayılmaz; K1/K2 geçmeden kapanmış gibi sunulamaz. |
| `"Tarama rol uyarısı verdi, sözlükten kuralı sileyim / --profil olmadan tarayayım."` | Tarama her zaman `--profil` ile çalışır; bulgular sözlük kuralı silinerek susturulamaz, kaynak dokümanlardan kapatılır. |

## Çalışma ortamı

Platform yetenekleri (web araması, alt ajan / ayrı oturum yedek yolu, dosya yazma, kullanıcıya soru sorma, çıkış kodları `0`/`2`/`1`) için `references/calisma-ortami.md` dosyasını esas al. 42001 yürütmesine özgü kurallar:

- `scripts/` yolları bu `SKILL.md`'nin bulunduğu skill taban dizinine göredir; `cd` ile çalışma dizinini değiştirmeden betikleri doğrudan tam/göreli yolla çağır.
- Windows'ta Python komutu `py` (veya `python`), Linux/macOS'ta `python3` olabilir. Her betiği tekil komut olarak çalıştır; `&&`, `;`, `|` veya `>` ile zincirleme komut kurma (izin engeline takılır).
- Çekirdek çalışma zamanı bağımlılığı `python-docx` ve `openpyxl`'dir; `pyyaml` yalnızca `ai-governance-legal` eklenti senkronu (`scripts/envanter_senkron.py`) kullanıldığında isteğe bağlı olarak gerekir.
- LibreOffice (`soffice`) yoksa görsel PDF kontrolünün yapılamadığını `OKUBENI.md` ve teslim özetinde açıkça belirt.

## Referans dosyaları

| Dosya | Ne zaman oku |
|---|---|
| `references/revizyon.md` | Mevcut belge verildiğinde — plan, onay, değişiklik, iz ve birleştirme |
| `references/gorusme-rehberi.md` | Adım 1 başında — açılış anketi, §1b sistem bazlı derin anket ve baskı yönetimi |
| `references/surec-temelli-yapi.md` | Adım 1'den önce — süreç, KPI, madde karşılığı, el kitabı, renk ve dil, isteğe bağlı profil alanları |
| `references/olcek-ve-bayraklar.md` | Adım 2–3 — Mikro/KOBİ/Kurumsal, `Z`/`M`/`İ`, özgüllük ve kayıt kuralları |
| `references/dokuman-listesi.md` | Adım 2 — kodlu başlangıç listesi ve süreç temelli ortak dokümanlar |
| `references/ideal-sablon.md` | Adım 2–3 — `YS-`/`YS-YZ-` kodlama, tür profilleri, `karma`/`birebir` şablon |
| `references/kaynak-yazimi.md` | Adım 3 — `<KOD>.json` + `<KOD>.md` sözleşme/gövde kuralları ve örnek |
| `references/madde-4-10.md` | Adım 3 — Madde 4–10 (Amd 1:2024 iklim dahil) gereklilik ve kanıt eşlemesi |
| `references/annex-a-kontroller.md` | Adım 3 — 38 Ek A kontrolü (`assets/annex_a_42001.json`) ve doküman eşlemesi |
| `references/etki-degerlendirmesi.md` | Adım 3 — A.5.3–A.5.5 YZ sistemi etki değerlendirmesi ve risk ayrımı |
| `references/42005-hizalama.md` | Adım 3 — Etki değerlendirmesini ISO/IEC 42005:2025'e hizalama |
| `references/roller-ve-yetkinlik.md` | Adım 1 & 3 — 42001 rol taksonomisi ve 10 sorumluluk alanı |
| `references/olay-bildirim-ve-okuryazarlik.md` | Adım 3 — Dakika hassasiyetli olay-bildirim zinciri ve kişi grubu × sistem okuryazarlığı |
| `references/mevzuat-kesisimi.md` | Adım 3 — AB YZ Yasası, KVKK, `[yerleşik]`/`[teyit]`/`[teyit-madde]` etiketleri |
| `references/eklenti-entegrasyonu.md` | `ai-governance-legal` kuruluysa — iki katman kuralı, rol/etiket eşlemesi, danışman modu |
| `references/surdurme-ve-denetim-asamalari.md` | Mevcut sette sürdürme, YGG, Aşama 1/2 veya gözetim denetimi hazırlığında |
| `references/guncellik-izleme.md` | Mevzuat veya standart tarihi içeren her bölümden önce (90 gün teyidi) |
| `references/icerik-rehberi.md` | Adım 3 — güçlü/zayıf kapsam, politika, risk, etki ve hedef örnekleri |
| `references/denetim-oz-kontrol.md` | Adım 4 — öz kontrol (§A2 42001 zorunlu, §A3 eklenti, 208 soruluk banka) ve `OKUBENI.md` |
| `references/denetci-rehberi.md` | Adım 4 — bağımsız denetim (2 aşama, 7 Sert Ret, 15 Kabul Kriteri, JSON) |
| `references/calisma-ortami.md` | Ortam yetenekleri, alt ajansız yedek yol ve betik taşınabilirliği |
