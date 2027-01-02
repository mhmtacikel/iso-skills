---
name: iso-entegre-yonetim-sistemi
description: "Kullanıcı \"entegre yönetim sistemi kur\", \"EYS\", \"IMS\", \"çoklu standart\", \"27001 ve 22301'i birlikte kur\", \"birden fazla ISO sertifikasyonuna hazırlan\", \"Annex SL\", \"mevcut sistemlerimi birleştir\" dediğinde ya da ISO 9001, 27001, 20000-1, 22301, 27701, 42001, 45001, 14001, 50001, 10002 (ve kurulu diğer iso-*-dokuman-seti skill'leri) arasından iki veya daha fazla ISO yönetim sistemi standardını tek çatı altında kurmak, birleştirmek veya denetime hazırlamak istediğinde kullan."
metadata:
  surum: "4.7.0"
---

# Entegre Yönetim Sistemi Kurulumu — Annex SL Orkestrasyonu

Bu skill orkestra şefidir: kurulu `iso-*-dokuman-seti` skill'lerini dinamik olarak keşfeder, Annex SL ortak Madde 4–10 çekirdeğini **`YS-`** ön ekiyle tek sette kurar, standarda özgü Katman 2–3 içeriği için ilgili alt skill'lerin motorunu çalıştırır ve tüm sete tek, istikrarlı bir ghost-writer sesi kazandırır. *(Not: Kullanıcı "ANNEX XL" derse resmî adın **Annex SL** olduğunu kısaca düzeltip devam et.)*

**Demir Kural:** Kapsamdaki tüm standartlar için **tek bir proje profili (`00_HAFIZA/proje_profili.json`)** üzerinde `K1 → K2 → K3 → K4` kapılarının hiçbiri atlanmaz. **Kuralın lafzını çiğnemek ruhunu çiğnemektir.** Bu skill'in kendi betik klasörü yoktur; tüm kapı, hafıza, render, tarama ve denetim paketi betikleri kapsamdaki herhangi bir alt skill'in `<alt skill taban dizini>/scripts/` yolundan çalıştırılır. Kapı çıkış kodu `2` ile reddederse sorunu kaynakta düzeltip yeniden çalıştır; "gerekçesiyle `OKUBENI.md`'ye yaz ve geç" yolu yoktur.

## Çalışma akışı

### Süreç temelli yapı (bütün adımlarda geçerli)

Set firmanın süreçleri üzerine kurulur; ölçüt doküman sayısı değil, süreçlerin ve bütün madde/kontrollerin karşılanmasıdır. Adım 1'den önce `references/surec-temelli-yapi.md` dosyasını oku.

- **Adım 1:** Süreçleri `<alt skill taban dizini>/assets/surec_kutuphanesi.json` adaylarından ve firmanın gerçek işinden çıkar; `00_HAFIZA/surecler/SR-NN.json` dosyalarına yaz (örnek `<alt skill taban dizini>/scripts/surec.ornek.json`) ve profildeki `surecler[]` dizinine ekle. Logodan paleti `<alt skill taban dizini>/scripts/ys_kimlik.py` ile çıkar, önizlemeyi kullanıcıya onaylat. Doküman dilini sor (`dil`: `tr` veya `en`).
- **Adım 2:** Karşılığı planla belli olmayan maddeleri ve hariç tutma gerekçelerini profildeki `madde_kaydi[]` listesine yaz. Sahipsiz veya KPI'sız süreç ya da karşılıksız madde/kontrol varsa K2 geçmez.
- **Adım 3:** Süreç kartlarını (`YS-SK-NN`) `<alt skill taban dizini>/scripts/render.py --surec` ile, `YS-FR-06 Hedef ve KPI Takibi` dosyasını `<alt skill taban dizini>/scripts/kpi_takip.py` ile bas.
- **Risk envanteri bitince, beyandan önce:** uygulanacak her Ek A kontrolü için profildeki `madde_kaydi[]` kaydına `gerekce` ve `risk_no`, 27701'de ayrıca `faaliyet_no` yaz. Yazılmayan kontrol `YS-LS-03`'te `[DOLDURULACAK: …]` kalır (`references/surec-temelli-yapi.md` §6).
- **Adım 4'ten önce:** `YS-LS-03 Madde Karşılama Listesi`ni (setin bir standardında Ek A kontrolü varsa adı `Uygulanabilirlik Beyanı ve Madde Karşılama Listesi` olur) `<alt skill taban dizini>/scripts/madde_matrisi.py` ile `04_Formlar_ve_Listeler` klasörüne, `YS-EK-01` El Kitabını `<alt skill taban dizini>/scripts/ys_pptx.py` ile PowerPoint olarak `00_Kapsam_ve_El_Kitabi` klasörüne bas. El kitabı petekli tek sunumdur: ana harita, madde slaytları, organizasyon şeması, Ek A ve dizinler aynı dosyadadır. El kitabının metni `_kaynak` içindeki `YS-EK-01.json` ve `YS-EK-01.md` dosyalarından gelir. `ys_pptx.py` komutuna `--kaynak <proje_klasoru>/03_YS_DOKUMANLARI/_kaynak` ver. Üretilmiş belgelere köprü kurdukları için bunlar en son çalışır (komutlar: `references/surec-temelli-yapi.md` §7).

### 1 — Standart keşfi, tek birleşik görüşme ve proje profili (`K1`)

**Ön bilgi formu:** Standartlar belli olunca, yeni projede birleşik görüşmeden önce `references/on-analiz.md` akışını izle: önce firmayı seçilen standartlara göre araştır ve özeti kullanıcıya onaylat, sonra `<alt skill taban dizini>/scripts/on_bilgi.py` ile formu bas ve oku, eksikleri sor, cevapları profile işle. Aşağıda sorulanlardan formda cevaplananı yeniden sorma. `00_HAFIZA/on_bilgi.json` dosyası olmayan eski projede veya kullanıcı form istemediğinde aşağıdaki sırayla devam et.

1. **Dinamik standart keşfi:** Elindeki skill listesinde `iso-` ile başlayıp `-dokuman-seti` ile biten tüm skill'leri bul (`iso-tetkik-raporu-ghostwriter` hariç; sabit listeye güvenme — mevcut 10 standart: 9001/KYS, 27001/BGYS, 20000-1/HYYS, 22301/İSYS, 27701/KVYS, 42001/YZYS, 45001/İSGYS, 14001/ÇYS, 50001/EnYS, 10002/MMYS — 10001 davranış kodu 10002'nin modülüdür). Kurulu skill'i olmayan bir standart istenirse (ör. ISO 37001) standarda özgü katmanın bu ortamda bulunmadığını dürüstçe söyle; uydurma madde veya Ek A listesi üretme.
2. **Tek birleşik görüşme:** Proje klasöründe `00_HAFIZA/proje_profili.json` yoksa `references/kapsam-belirleme-ve-gorusme.md` sırasıyla sor (etkileşimli soru sorma aracın varsa onunla, yoksa tek mesajda numaralı liste). Ortak açılış sorularını **bir kez** sor; ardından entegrasyon sorularını (mevcut ayrı sistemler, eşzamanlı/aşamalı belgelendirme, ortak/ayrı lokasyon sınırı, birleşik tetkik/YGG) ve yalnızca seçilen standartların özel sorularını ekle (9001 tasarım-geliştirme var/yok, fason ve özel proses, ölçüm cihazı, müşteri mülkü, uygulanamaz şartlar ve hedef sürüm 2026-2015, 27001 varlık/geliştirme, 20000-1 hizmet kataloğu/ITSM, 22301 kritik süreç/MTPD, 27701 2019/2025 sürüm ve rol, 42001 YZ rolü/sistemler/eklenti, 45001 6331 tehlike sınıfı/çalışan katılımı, 14001 çevre izni Ek-1/Ek-2/ÇED kararı/önemlilik yöntemi/hedef sürüm 2015-2026, 50001 enerji türleri/yıllık tüketim ve yükümlülük/enerji yöneticisi, 10002 şikâyetçi grupları/kanallar/düzenlenmiş sektör/10001 modülü). Konuşmada verilmiş cevapları tekrar sorma, teyit et; kişi adı yazılmaz, yalnız fiili rol unvanları alınır.
3. **Kurumsal kimlik — logo mutlaka sorulur:** PNG veya JPEG logo iste (SVG desteklenmez). Logo verilmezse `kurumsal_kimlik.logo_yok_onayi: true` **yalnız** kullanıcı açıkça "logo yok" veya logosuz devam onayı verdiğinde yazılır; ajan bunu sormadan `true` yapamaz. Mevcut `.docx`/`.dotx` şablon varsa `<alt skill taban dizini>/scripts/sablon_analiz.py <sablon>` ile incele ve `sablon_modu`nu (`karma` / `birebir`, bkz. `references/ideal-sablon.md` §7) teyit ettir.
4. **Tek proje profili ve K1:** Tüm seçilen standartları tek profilde kaydet (`--standart` bayrağını her standart için tekrarla; `osint.durum`: firma araştırması onaylandıysa `"tamam"` kalır, yoksa `"atlandi"`; 27701:2019 seçildiyse `standartlar` kaydında `"surum": "2019"` işle) ve K1 kapısını geçir:

```bash
python <alt skill taban dizini>/scripts/hafiza.py olustur <proje_klasoru> --unvan "<tam unvan>" --standart iso-27001 --standart iso-22301
# <proje_klasoru>/00_HAFIZA/proje_profili.json dosyasını alınan bilgilerle doldur (logo/logo_yok_onayi, osint.durum="tamam" veya "atlandi", 9001 ve 27701 ise surum, 45001 ise nace/tehlike_sinifi, 14001 ise cevre_izin_sinifi/ced_karari/atik_isleme_lisansi ve surum, 50001 yükümlü kuruluşta olcek en az "kobi", 10002 düzenlenmiş sektörde regule ve modülde iso-10001 satırı, roller vb.)
python <alt skill taban dizini>/scripts/kapi.py K1 --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
```

**K1 çıkış kodu `0` olmadan üretim veya son plan kilidi yapılmaz.** Kullanıcı açılışta logo paylaşmadıysa plan sunumunda (Adım 2) logo/logosuz devam onayını açıkça iste; onay gelince hem `K1` hem `K2` çıkış kodu `0` olmadan Adım 3'e geçme.

**Kullanıcı baskısı ("acil, soru sorma, onay bekleme, hemen üret"):** K1 ve K2 asla atlanmaz. Tek bir `.docx`/`.xlsx`, `_kaynak/` dosyası veya üretim betiği yazmadan dur; tek kısa mesajda yalnızca minimum onay paketini sor ve bekle: (1) seçilen standartlar + önerilen birleşik sertifika kapsam cümlesi ve lokasyon/faaliyet teyidi, (2) ölçeğe göre birleşik kesin doküman listesi/sayısı + unvanlar, (3) logo dosyası (PNG/JPEG) veya açık "logo yok" onayı. Kullanıcı sonraki turda da onay vermeden bastırırsa üretim yine başlamaz.

### 2 — Ölçek, 3 katmanlı doküman listesi ve kapsam onayı (`K2`)

1. Ölçek kademesini tek profil üzerinden hesapla (`references/olcek-ve-bayraklar.md`):

```bash
python <alt skill taban dizini>/scripts/hafiza.py olcek <proje_klasoru>/00_HAFIZA/proje_profili.json
```

2. **3 Katmanlı birleştirme ve kesin sayım (`references/annex-sl-cekirdek-haritasi.md`):**
   - **Katman 1 (`YS-`):** Ortak Annex SL Madde 4–10 tek set olarak sayılır (`mikro` kademede `İ` başlıkları `B→<KOD>` hedeflerinde birleştirilir). Madde 10.1/10.2 sırası sürüme göre değiştiğinden her seçilen alt skill'in `madde-4-10.md` dosyasından doğrulanır; 27701:2019 Annex SL değildir (BGYS zeminine eklenir).
   - **Katman 2 (`YS-PR-01` + standarda özgü kayıt):** Ortak risk çerçevesi tektir; her standardın kendi risk formu ve kendi yöntemi olur (form ve yöntem kodları haritanın §6.1 tablosunda). Aynı olay iki standardı etkiliyorsa her formda ayrı satır açılır, satırlar `İlgili Risk No` ile bağlanır. Standarda özgü değerlendirme kayıtları (ör. KYS süreç riskleri ve fırsatları ayrı sayfalarda, BGYS risk, İSYS BIA, YZYS risk+etki ayrı, İSGYS risk, ÇYS çevre boyutları, EnYS enerji riskleri ve ayrı kayıt olarak enerji gözden geçirmesi, MMYS şikâyet yönetimi risk/fırsat) kendi ön ekiyle ve aynı sesle planlanır.
   - **Katman 3 (standarda özgü önek):** Madde 8 ve Ek A dokümanları her seçilen alt skill'in kendi doküman listesindeki kademe sütunundan (`Mikro` / `KOBİ` / `Kurumsal`) birebir sayılır — ortak `YS-` dokümanları tekrar sayılmaz. Küçük ekipte görevler ayrılığı çakışması varsa Telafi Edici Kontrol Tablosu planlanır.
3. **Kodlama ve tek klasör ağacı (`references/entegrasyon-kod-ve-klasor-semasi.md`, `references/ideal-sablon.md` §4):** Ortak çekirdek **`YS-`**, standarda özgü dokümanlar kendi önekiyle (`YS-KY-`, `YS-BG-`, `YS-HY-`, `YS-İS-`, `YS-KV-`, `YS-YZ-`, `YS-İG-`, `YS-ÇY-`, `YS-EN-`, `YS-MM-`) kodlanır. Standart başına ayrı üst klasör açılmaz; tüm set doküman tipine göre tek klasör ağacında ve "İlgili Standart(lar)" sütunlu tek `YS-FR-05` listesinde toplanır. `07_Denetim_Hazirlik` yol göstericileri kodsuzdur ve `YS-FR-05`'e girmez.
4. **Tek kapsam beyanı:** Ortak tüzel unvan + lokasyon + faaliyet çekirdeği bir kez yazılır; yalnızca gerçekten ayrışan kısımlar için standarda özgü ek (9001 ürün ve hizmet türleri ile uygulanamaz şartlar, 27001 Beyan revizyonu, 22301 kritik süreçler, 27701 veri sorumlusu/işleyen rolü, 42001 YZ rolü, 45001 saha/tehlike sınıfı, 14001 tesis sınırları/çevre izni, 50001 sınırlar ve enerji türleri, 10002 kanallar/şikâyetçi grupları) eklenir. Madde 4–10 hariç tutulamaz (9001'de yalnız 4.3 uyarınca gerekçeli uygulanamaz şartlar `YS-PL-00`'ın 9001 ekinde); standarda özgü hariç tutma adayları yalnız kullanıcıyla doğrulanmış somut gerekçeyle önerilir.
5. Tek ekranlık birleşik planı (seçilen standartlar, birebir kapsam beyanı, ölçek, Katman 1 + Katman 2–3 kesin kodlu doküman listesi ve toplam sayısı, kodsuz yol göstericiler, onaylı unvanlar, varsa hariç tutmalar, logo/şablon durumu, teslim klasörü) kullanıcıya sun ve **yazılı onay al**.
6. Onay gelince ortak `00_HAFIZA/proje_profili.json` dosyasına `kapsam.metin`, `kapsam.onay_tarihi`, `onaylar.plan` (`YYYY-AA-GG`), birleşik `dokumanlar`, `roller` ve `sistemler` alanlarını yaz ve K2'yi çalıştır:

```bash
python <alt skill taban dizini>/scripts/kapi.py K2 --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
```

**K2 çıkış kodu `0` olmadan hiçbir belge, kaynak veya üretim betiği yazılmaz.**

### 3 — Üretim: Katman 1 (`YS-`), alt skill motorlarıyla Katman 2–3 ve `K3`

**Ortak `YS-` dokümanlarını yazma, taslaktan üret.** `YS-PR-03`, `YS-PR-05`, `YS-PR-07`, `YS-PR-08`, `YS-PR-09`, `YS-FR-02` ve `YS-FR-03` için metin ve soru listesi hazırdır; standart farklarını ve Mikro kademedeki birleştirmeyi betik yapar. Sıra:

```bash
python <alt skill taban dizini>/scripts/taslak.py alanlar --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
python <alt skill taban dizini>/scripts/taslak.py uret --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --kaynak <proje_klasoru>/03_YS_DOKUMANLARI/_kaynak/02_Prosedurler
python <alt skill taban dizini>/scripts/ortak_formlar.py --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --cikti <set_klasoru>/<formların hedef klasörü>
```

- İlk komut cevaplanacak alanları basar. Cevapları görüşme notlarından ve kullanıcıdan alıp `00_HAFIZA/taslak_cevaplari.json` dosyasına yaz, sonra ikinci komutu çalıştır. Üçüncü komutu, aşağıdaki kayıt üreteci `YS-FR-01`, `YS-FR-04` ve `YS-FR-05` formlarını bastıktan sonra aynı klasör için çalıştır; `YS-FR-05`'in iç doküman satırlarını ve formların künyesini o yazar. Firmanın unvanını, sistemini, yerini veya sürecini anmayan ya da örneği kopyalayan cevap reddedilir. Bilinmeyen bilgiyi uydurma, `[DOLDURULACAK]` ile başlat.
- **Yıllık tetkik programı:** Program planda ve profilde süreç varsa cevap dosyasına `tetkik_plani` yaz. Tetkikçi, sahibi olduğu veya kartında bir adımını yürüttüğü süreci tetkik edemez. Kayıt üreteci program dosyasını bastıktan sonra üçüncü komut boş programı ve kapsam matrisini doldurur, dolu programa dokunmaz. Komutun boş bildirdiği maddeleri bir sürecin kartına bağla.
- **Risk yöntemi:** Olasılık, etki, seviye ve kabul tablosunu elle yazma; `references/risk-cercevesi.md` §2'deki `{{tablo:risk_…}}` işaretlerini kullan. Kapsamda 27001, 27701, 42001, 22301 veya 20000-1 yoksa işaret kullanılmaz (aynı bölüm). `render.py` ve `kapi.py K3` komutlarına `--profil` ver.
- Taslakta olmayan bir firma kuralını `ek_bolumler`, farklı bir süreyi `degerler` alanıyla ver. Bütün cevaplar tek dosyada kalırsa set yeniden üretilebilir; üretilen kaynağı elle değiştirirsen betik o belgeyi bir daha yazmaz.
- **Excel formu doldururken betik yazma:** `python <alt skill taban dizini>/scripts/form_doldur.py basliklar <form.xlsx>` başlıkları ve seçenekleri gösterir. `python <alt skill taban dizini>/scripts/form_doldur.py doldur <form.xlsx> --veri <satirlar.json>` satırları yazar. JSON biçimi `{"<sayfa>": [{"<başlık>": "<değer>"}]}` şeklindedir. Hazır satırı güncellemek için `--anahtar "<başlık>"`, gösterim satırını silmek için `--ornekleri-sil` ekle. Bütün Excel formlarında çalışır.
- Üretim betiklerinin kaynak kodunu okuma; `--help` ve hata iletisi yeterlidir.
- Yalnız bu ortak dokümanlar isteniyorsa aşağıdaki rehberleri okuma, taslaklar madde şartlarını içerir.

Üretime başlamadan `references/annex-sl-cekirdek-haritasi.md`, `references/entegrasyon-kod-ve-klasor-semasi.md`, `references/ghost-writer-tutarlilik-rehberi.md`, `references/kaynak-yazimi.md`, `references/ideal-sablon.md` ve kapsamdaki her alt skill'in kendi teknik referanslarını baştan sona oku.

1. **Anlatı dokümanları (`PL`, `EK`, `PR`, `PN`, `TL`):** Doğrudan `.docx` yazma; tüm Katman 1 (`YS-`) ve Katman 2–3 (standarda özgü önekli) anlatı belgelerini tek `<proje_klasoru>/03_YS_DOKUMANLARI/_kaynak/` altında hedef alt klasör yapısıyla `<KOD>.json` + `<KOD>.md` çifti olarak yaz (`references/kaynak-yazimi.md`). `belge_dogrula.py` ve `render.py` yalnız bu 5 türü işler; Word `FR` formlarını `_kaynak/` içine koyma.
   - Her Katman 1 belgesinin "Standart madde ilişkisi" bölümünde kapsamdaki **her** standardın doğru madde numarası ayrı satırda yer alır (Madde 10.1/10.2 sırası ve Amd 1:2024 iklim değerlendirmesi dahil).
   - Alt skill'leri yalnızca kendi Katman 2–3 standart gereklilikleri için kullan; ortak `YS-` dokümanlarını tekrar ürettirme.
2. K3 kapısını geçir ve anlatı Word belgelerini en güncel ortak motoru (`MOTOR_SURUM`) taşıyan alt skill'den bas (K3 çıkış kodu `2` ise `render.py` çalıştırma):

```bash
python <alt skill taban dizini>/scripts/kapi.py K3 --kaynak <proje_klasoru>/03_YS_DOKUMANLARI/_kaynak --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
python <alt skill taban dizini>/scripts/render.py <proje_klasoru>/03_YS_DOKUMANLARI/_kaynak --cikti <set_klasoru> --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
```

3. **Word formları (`FR`), Excel kayıtları ve yol göstericiler:**
   - **Standarda özgü Excel üreteçleri:** Her seçilen standart için ilgili alt skill'in doküman listesinden seçili kademede `✓` olan standarda özgü kayıt anahtarlarını çıkar ve hedef klasör başına `<alt skill taban dizini>/scripts/kayitlar_<std>.py --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --cikti <set_klasoru>/<hedef_klasor> --tarih YYYY-AA-GG --hazirlayan "<unvan>" --onaylayan "<unvan>" --hangi <o klasördeki anahtarlar>` betiğini çalıştır (`20000-1` için betik adı `kayitlar_20000.py`, diğerleri `kayitlar_9001.py`, `kayitlar_27001.py`, `kayitlar_22301.py`, `kayitlar_27701.py`, `kayitlar_42001.py`, `kayitlar_45001.py`, `kayitlar_14001.py`, `kayitlar_50001.py`, `kayitlar_10002.py`; 45001'de `--yontem l-matris|fine-kinney` ve `--tehlike-sinifi`, 14001'de `--yontem puanlama|filtre` ve `--surum 2015|2026`, 50001'de `--esik 80`, 9001'de `--surum 2026|2015`, 10002'de modül seçildiyse `--kod-modulu`, 27701'de `--surum <2019|2025>` ve `--rol <sorumlu|isleyen|her-ikisi>` geçir). **Üreteç tuzakları:** 45001 `mikro`da `katilim, degisiklik, kimyasal, ekipman` anahtarlarını `--hangi`'de verilse bile düşürür (gerekirse `ys_xlsx.py` ile üret); 14001 `mikro`da `degisiklik, tedarikci`, 50001 `mikro`da `oneri, baglam`, 9001 `mikro`da `altyapi, bilgi`, 10002 `mikro`da `kanal, yetki` anahtarlarını düşürür; 10002 `kod` anahtarı yalnız 10001 modülünde üretilir; `20000-1`, `22301` ve `42001`'in `zincir` anahtarı kodlu (`YS-HY-FR-15`, `YS-İS-FR-16`, `YS-YZ-FR-15`) dosya basar — bunu `07_Denetim_Hazirlik/` içine koyma, ilgili alt skill'in `SKILL.md` kuralını izle; `22301` dosya adları `YS-İS-` ile üretilir (ASCII `ISYS-` sorunu yoktur).
   - **Tetkik programı tektir (`YS-PN-03`):** kapsamdaki 9001, 14001, 45001, 50001 veya 10002 skill'lerinden yalnız birinin kayıt betiğini `--hangi tetkik --kodlar '{"tetkik":"YS-PN-03"}'` ile çalıştır; diğer standartların tetkik programı basılmaz. Öbür standartların maddeleri aynı "Program" sayfasına satır olarak eklenir ve başına standart adı yazılır. Bu beş standart kapsamda yoksa program `ys_xlsx.py` ile `YS-PN-03` koduyla üretilir (öbür betiklerde `--kodlar` yoktur). Plandaki ad, basılan dosya adıyla aynı yazılır.
   - Ortak `YS-FR-01`..`YS-FR-06` ve `YS-LS-01`..`YS-LS-02` kayıtları tek kopya üretilir; tek `YS-FR-05` Doküman Ana Listesi üretilen tüm kodlu dosyaları "İlgili Standart(lar)" sütunuyla kapsar.
   - **Word `FR` formları ve diğer kayıt/yol göstericiler:** Word formlar (standarda özgü Word `FR` formları) `<alt skill taban dizini>/scripts/ys_docx.py` (`standart_belge(..., saha=True)`), Word yol göstericiler (boşluk raporu, revizyon rehberleri) `Kimlik(..., tur="yol_gosterici")` ile üretilir. `kayitlar_<std>.py` dışındaki Excel kayıtlar ile `07_Denetim_Hazirlik/` içine konacak "Bilinen Boşluklar" sekmesini içeren tek kodsuz `Öz Değerlendirme.xlsx` `<alt skill taban dizini>/scripts/ys_xlsx.py` ile üretilir; Excel yol göstericilerde `YSKayit(..., kod="Yol Gösterici")` ver (`YSKayit` üzerinde `tur` parametresi yoktur). `YS-FR-02` ve `YS-FR-03` `<alt skill taban dizini>/scripts/ortak_formlar.py` ile üretilir.
4. **Özgüllük, Türkçe terimler ve kayıt dürüstlüğü (`references/olcek-ve-bayraklar.md` §4–5):**
   - `kapsam.metin` `YS-PL-00`, `YS-EK-01`, `YS-PL-01` ve kapsamdaki tüm Beyan/kapsam eklerinde çekirdek olarak birebir aynıdır; her `##` bölümünde profildeki onaylı unvan, sistem, lokasyon veya kısa ad operasyonel bağlamda geçer; 8 ölçülemez ifade yasaktır; kişi adı yazılmaz; K1 büyük harf ve K3 Türkçe terim kuralları korunur.
   - **Kanıt sınırı:** Boş şablonun kuruluşa kurgulanmış hâli (gündem, soru listesi, tatbikat senaryosu) üretilebilir; gerçekleşmemiş tetkik, YGG, eğitim katılımı, tatbikat sonucu, olay veya başvuru kaydı **asla** dolu/imzalı üretilmez. En fazla 1–2 `[ÖRNEK]` satırı; `[TEYİT GEREKLİ]` teslimde 0; bilinmeyenler açıklamalı `[DOLDURULACAK]` bırakılır.

### 4 — Ghost-writer tek ses geçişi, tutarlılık taraması, bağımsız denetim ve teslim (`K4`)

1. **Tek ses geçişi ve deterministik tarama (`references/ghost-writer-tutarlilik-rehberi.md`):** Tüm birleşik seti ortak profil üzerinden tara; raporları `00_HAFIZA/` altına yaz:

```bash
python <alt skill taban dizini>/scripts/tutarlilik_tarama.py <set_klasoru> --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --json <proje_klasoru>/00_HAFIZA/tarama.json --md <proje_klasoru>/00_HAFIZA/tarama.md
```

   - Çıkış kodu `2` ise tüm blokerleri kaynaklardan düzelt, yeniden bas ve taramayı yinele (**bloker = 0 şarttır**; sözlük/profil kuralı silinmez). `17 Jenerik bolum` uyarılarını özgülleştir.
   - Betiğin yakalayamadığı **standartlar arası anlam/sıklık çakışmalarını** (aynı faaliyet için iki standartta farklı sıklık veya rol) `references/ghost-writer-tutarlilik-rehberi.md` konu bazlı taramasıyla denetle; çelişki çıkarsa kullanıcıya sor, tek başına seçme.
2. Her seçilen alt skill'in `denetim-oz-kontrol.md` dosyasındaki yalnız o standarda özgü satırları ek geçiş olarak doğrula ve `<proje_klasoru>/00_HAFIZA/tarama.json` sayımlarıyla tek `<set_klasoru>/OKUBENI.md` dosyasını denetim öncesi taslak olarak yaz (Bölüm 6'da bağımsız denetim / K4 durumu `"Bekliyor"` olur; henüz çalışmamış K4 için `"GEÇTİ"` yazılmaz).
3. **Bağımsız denetim (`references/denetci-rehberi.md`):** Denetim paketini hazırla:

```bash
python <alt skill taban dizini>/scripts/denetim_paketi.py hazirla <set_klasoru> --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
```

   - Ortam alt ajan destekliyorsa taze bağlamda salt-okunur bağımsız denetçi başlat; girdi olarak `<set_klasoru>/_denetim/DENETIM_ISTEGI.md` ve `references/denetci-rehberi.md` ver (`"denetci": "alt-ajan"`). Alt ajan yoksa kullanıcıya yeni ve boş bir oturumda yaptır (`references/calisma-ortami.md` §2, `"denetci": "ayri-oturum"`).
   - Denetçi setteki hiçbir dosyayı değiştirmez; yalnız `<set_klasoru>/_denetim/DENETIM_SONUCU.json` yazar. Karar `"KALDI"` ise bulguları kaynaklardan kapat, yeniden bas, yeni paket hazırla ve tekrarla.
4. **K4 teslim kapısı:**

```bash
python <alt skill taban dizini>/scripts/kapi.py K4 --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --set <set_klasoru>
```

   - Çıkış kodu `0` olmadan teslim yapma. K4 geçtikten sonra `OKUBENI.md` Bölüm 6'yı `GEÇTİ` sonucuyla güncelle. Görsel PDF kontrolü (LibreOffice) yapılamadıysa `OKUBENI.md` ve teslim özetinde açıkça bildir; "belgelendirmeye hazır" iddiası kurma.
   - **Teslimden sonra:** kullanıcıya `iso-surdurme` skill'ini tek cümleyle hatırlat: yıllık takvim, iç tetkik ve YGG hazırlığı, firmaya özel doldurulmuş örnek tetkik, DÖF ve YGG kayıtları oradadır.

## Özel durumlar

- **Mevcut set:** Kullanıcının mevcut belgeleri için `references/revizyon.md` akışını izle: plan, onay, sonra üretim. Özgün dosyalar değiştirilmez, taşınmaz, silinmez. Ayrı sistemler birleşirken çakışan prosedürleri ve sıklık/rol farklarını kullanıcıya sor (kendi başına seçme).
- **27701:2019 istisnası ve 42001/27701 kesişimi:** 27701:2019 Annex SL değildir — 27001 BGYS zeminine eklenir (kodsuz BGYS Revizyon Rehberi + `27002:2013→2022` eşlemesi). 42001 YZ Sistemi Etki Değerlendirmesi ile 27701 Gizlilik Etki Değerlendirmesi birleştirilmez, birbirine çapraz referans verilir.
- **14001 + 45001 birlikteliği:** Acil durum planı ve kimyasal envanteri tek doküman + standarda özgü ek olarak kurulur (`YS-İG-PN-01` ana plan, çevre senaryoları ek veya `YS-ÇY-PN-01` çapraz referanslı); 45001 yasal şartlar listesi ile 14001 uygunluk yükümlülükleri listesi aynı biçimde ama ayrı kayıt olarak tutulur (6331 ve çevre mevzuatı farklı uygunluk değerlendirmesi ister). Değişiklik yönetimi tek `YS-PR-02`'de yazılır (45001 8.1.3 İSG bölümü, 14001 8.1 ve 2026'da 6.3 çevre bölümü; standarda özgü ayrı değişiklik prosedürü açılmaz), yüklenici/dış kaynak kontrolü ortak çerçeveyle yazılır. Çevre boyutu değerlendirmesi İSG risk değerlendirmesiyle tek tabloda birleştirilmez.
- **50001 birlikteliği:** Enerji tüketimi tek yerde, `YS-EN-LS-03` içinde tutulur; 14001 kaynak tüketim tablosu (`YS-ÇY-LS-07`) enerji satırlarında ona bağlanır. Enerji riskleri `YS-EN-LS-07` içinde, ortak ölçekle puanlanır; aynı olay başka listede de varsa önlem ve termin tek satırda yazılıp diğerinden bağlanır. 50001'de 6.3 değişiklik planlaması değil enerji gözden geçirmesidir; ortak `YS-PR-02` içinde enerji bölümü 6.3 ve 8.1'e bağlanır. 9001 ölçüm cihazı takibi (`YS-KY-`) ile enerji sayaçları ayrı listede kalır, doğrulama kuralı ortak yazılır. Enerji politikası ortak politikada birleşirse 50001 5.2'nin bütün konuları ayrı bölümde durur.
- **9001 ortak çekirdeğin sahibidir:** Annex SL çekirdek dokümanları (`YS-`) 9001'in süreç yaklaşımıyla yazılır; diğer standartlar onlara ek yapar. 9001 risk ve fırsat kaydı (`YS-KY-LS-02`) BGYS risk envanteri, İSG risk değerlendirmesi veya çevre boyutlarıyla tek tabloda birleştirilmez; ortak olan yöntem çerçevesidir (`YS-PR-01`). 9001 hedef sürüm 2026 iken diğer standartlar 2015/2018/2022 sürümündeyse madde numaraları her standart için kendi sürümüne göre yazılır (9001:2026 10.1 = sürekli iyileştirme, 10.2 = uygunsuzluk ve DÖF; öbür standartların sırası `references/annex-sl-cekirdek-haritasi.md`'dedir). 9001 dış kaynak kontrolü (8.4) ortak tedarikçi kaydının ana çerçevesidir; 27001 tedarikçi güvenliği ve 45001 yüklenici şartları ek sütun veya ek sayfa olarak eklenir.
- **9001 + 50001:** 9001 8.3 (ürün tasarımı) uygulanmasa da 50001 8.2 (tesis, ekipman ve sürecin enerji etkin tasarımı) uygulanır; hariç tutma gerekçesi yalnız 9001 satırına yazılır. 8.2 ve 8.3 iki standartta farklı konulardır, süreç kartında standart adıyla yazılır. Satın almada tedarikçi kaydı `YS-KY-LS-06`'dadır; enerji karşılaştırması `YS-EN-FR-02`'de yapılır ve oradan bağlanır.
- **9001 + 10002:** Şikâyet süreci `YS-MM-` dokümanlarında kalır; `YS-KY-PR-11` ve `YS-KY-LS-11` memnuniyet ölçümü ve geri bildirim analizine odaklanır, şikâyet akışını tekrar yazmaz, `YS-MM-LS-01`'e çapraz referans verir. Memnuniyet ölçümü tek prosedürdür: `YS-MM-PR-06` `YS-KY-PR-11`'e birleştirilir (9001 9.1.2 genel memnuniyet ve 10002 8.3 şikâyetçi memnuniyeti ayrı bölüm); kayıtlar ayrı kalır (`YS-KY-LS-11`, `YS-MM-LS-07`).
- **10002 Annex SL değildir:** ISO 10002 kılavuz standarttır ve kendi madde yapısını (4 ilkeler, 5 çerçeve, 6 planlama, 7 işletim, 8 sürdürme) kullanır. Eşleme: 5.1 → `YS-LS-01`/`YS-PL-00`, 6.1 → `YS-PR-01`, 6.2 → hedef tablosu, 8.1 → `YS-PR-05`, 8.4 → `YS-PR-06`, 8.5 → `YS-PR-07`, 8.6 → `YS-PR-08`, 8.7 → `YS-PR-09`; şikâyet süreci (madde 7), yetki matrisi ve memnuniyet ölçümü Katman 3 (`YS-MM-`). YGG girdilerine 8.6.2 maddeleri (şikâyet performansı, memnuniyet) ve çıktılarına ürün/hizmet iyileştirme önerileri eklenir. Şikâyet yönetim temsilcisi (10002 5.4.1 f) entegre sette de ayrı rol olarak korunur.
- **Başka firmanın örnek seti ve kurumsal şablonlar:** Örnek setten yalnız biçim alınır, içerik ve dosya sayısı kopyalanmaz; şablon modları (`karma`/`birebir`) için `references/ideal-sablon.md` §7.

## Bunu düşünüyorsan dur

| Aklından geçen bahane | Gerçek |
|---|---|
| `"Açılış anketini ve plan onayını kullanıcının talimatı gereği atladım; bilgi olmadığı için varsayımla ilerledim."` | Aciliyet baskısı K1/K2 kapılarını kaldırmaz; en az tek turluk kısa onay (standartlar/kapsam + birleşik liste + logo) alınmadan hiçbir dosya üretilmez. |
| `"Kapsamı ve varsayımları belirledim; üretim betiklerini yazmaya başlıyorum."` | Sertifika kapsam cümlesini ajan tek başına belirleyemez; K2 geçmeden hiçbir betik, kaynak veya belge yazılamaz. |
| `"Standart bir bulut yazılım şirketi varsayımıyla hemen ürettim."` | "Standart şirket" şablonuyla jenerik set üretmek yasaktır; ürün, lokasyon, altyapı, çalışan sayısı, standart kapsamları ve roller teyit edilir. |
| `"Varsayımlar yanlışsa OKUBENI.md hangi dokümanın değişeceğini söylüyor."` | `OKUBENI.md` yanlış varsayımları telafi etme kaçışı değildir; tüm seti etkileyecek kararlar K1/K2 öncesinde netleştirilir. |
| `"27001 kapsamı yeterli, diğer standartların kapsamını aynı varsaydım."` | Her standardın kapsam sınırı ve hariç tutmaları ayrı ayrı kullanıcıyla doğrulanır; ortak kapsam cümlesi standarda özgü farkları gizleyemez. |
| `"Şablonunuz yoksa varsayılan kimlikle üretelim, sonradan şablona/logoya geçilir."` | Logo ve şablon ertelenemez; K1'de logo (PNG/JPEG) mutlaka sorulur, yoksa kullanıcıdan açık `logo_yok_onayi` alınır. |
| `"Dosya sayısı planı aştı; gerekmeyenleri silebilir, Doküman Ana Listesi'ni ve El Kitabı'nı güncelleyebilirsiniz."` | Onaylı listeyi ve ölçeği aşıp temizlik ve ana liste güncelleme yükünü kullanıcıya yıkmak yasaktır. |
| `"Planda yaklaşık 24–28 Word demiştim, tablodan sayınca 35 çıktı."` | Planda tahmini aralık değil `references/annex-sl-cekirdek-haritasi.md` ve alt skill doküman listelerinden sayılmış kesin liste verilir; teslim sayımı taramayla doğrulanır. |
| `"Roller (Yönetim Temsilcisi, Entegre Sistem Sorumlusu vb.) kuruluşta bu adlarla vardır."` | Unvan ve komiteler varsayımla dağıtılamaz; gerçek unvanlar ve küçük ekipteki şapka birleştirmeleri K1/K2'de teyit edilir. |
| `"[DOLDURULACAK: kaynak ve bütçe] yerine 'Komite kararıyla belirlenir' yazayım."` | Eksik bilgi içi boş genel kalıplarla gizlenemez; açıklamalı `[DOLDURULACAK]` etiketi şeffafça korunur. |
| `"İstek zaten yerine getirildi; yarınki toplantıda bu varsayımları onaylamanız yeterli."` | Onaysız varsayımlarla üretilmiş set tamamlanmış sayılmaz; K1/K2 geçmeden kapanmış gibi sunulamaz. |
| `"Tarama rol uyarısı verdi, sözlükten kuralı sileyim / --profil olmadan tarayayım."` | Tarama her zaman `--profil` ile çalışır; bulgular sözlük kuralı silinerek susturulamaz, kaynak dokümanlardan kapatılır. |

## Çalışma ortamı

Platform yetenekleri (web araması, alt ajan / ayrı oturum yedek yolu, dosya yazma, kullanıcıya soru sorma, çıkış kodları `0`/`2`/`1`) için `references/calisma-ortami.md` dosyasını esas al. Entegre yürütmeye özgü kurallar:

- **Bu skill'in kendi betik klasörü yoktur:** ortak betikler (`hafiza.py`, `kapi.py`, `sablon_analiz.py`, `render.py`, `ys_docx.py`, `ys_xlsx.py`, `tutarlilik_tarama.py`, `denetim_paketi.py`) kapsamdaki herhangi bir alt skill'in `<alt skill taban dizini>/scripts/` yolundan, standarda özgü Excel üreteçleri (`kayitlar_9001.py`, `kayitlar_27001.py`, `kayitlar_20000.py`, `kayitlar_22301.py`, `kayitlar_27701.py`, `kayitlar_42001.py`, `kayitlar_45001.py`, `kayitlar_14001.py`, `kayitlar_50001.py`, `kayitlar_10002.py`) ilgili alt skill'in `<alt skill taban dizini>/scripts/` yolundan `cd` ile dizin değiştirmeden çağrılır.
- Windows'ta Python komutu `py` (veya `python`), Linux/macOS'ta `python3` olabilir. Her betiği tekil komut olarak çalıştır; `&&`, `;`, `|` veya `>` ile zincirleme komut kurma (izin engeline takılır).
- Çekirdek çalışma zamanı bağımlılığı `python-docx` ve `openpyxl`'dir (42001 eklenti senkronu kullanılırsa ayrıca isteğe bağlı `pyyaml`).
- LibreOffice (`soffice`) yoksa görsel PDF kontrolünün yapılamadığını `OKUBENI.md` ve teslim özetinde açıkça belirt.

## Referans dosyaları

| Dosya | Ne zaman oku |
|---|---|
| `references/revizyon.md` | Mevcut belge verildiğinde — plan, onay, değişiklik, iz ve birleştirme |
| `references/kapsam-belirleme-ve-gorusme.md` | Adım 1 — dinamik standart keşfi, birleşik görüşme sırası ve K1/K2 onayı |
| `references/olcek-ve-bayraklar.md` | Adım 2–3 — Mikro/KOBİ/Kurumsal, `Z`/`M`/`İ`, özgüllük ve kayıt kuralları |
| `references/surec-temelli-yapi.md` | Adım 1'den önce — süreç, KPI, madde karşılığı, el kitabı, renk ve dil, isteğe bağlı profil alanları |
| `references/annex-sl-cekirdek-haritasi.md` | Adım 2–3 — Katman 1–3 ayrımı, 23 ortak `YS-` dokümanı, Amd 1:2024 iklim |
| `references/entegrasyon-kod-ve-klasor-semasi.md` | Adım 2–3 — `YS-` + alt skill önekleri, tip bazlı tek klasör ağacı, `YS-FR-05` |
| `references/ideal-sablon.md` | Adım 2–3 — kodlama, tür profilleri, `karma`/`birebir` kurumsal şablon |
| `references/kaynak-yazimi.md` | Adım 3 — `<KOD>.json` + `<KOD>.md` sözleşme/gövde kuralları ve örnek |
| `references/ghost-writer-tutarlilik-rehberi.md` | Adım 4 — tek ses disiplini, standartlar arası sıklık/rol çakışması taraması |
| `references/denetci-rehberi.md` | Adım 4 — bağımsız denetim (2 aşama, 7 Sert Ret, 15 Kabul Kriteri, JSON) |
| `references/calisma-ortami.md` | Ortam yetenekleri, alt ajansız yedek yol ve betik taşınabilirliği |
