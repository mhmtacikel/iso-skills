---
name: iso-14001-dokuman-seti
description: "Kullanıcı \"14001 dokümanları hazırla\", \"çevre yönetim sistemi kur\", \"ÇYS prosedürü yaz\", \"çevre boyutları tablosu\", \"çevresel etki değerlendirmesi formu\", \"atık yönetim prosedürü\", \"uygunluk yükümlülükleri listesi\", \"çevre doküman setimi incele/yenile\", \"14001:2026 geçişi\", \"çevre belgelendirmeye hazırlan\" dediğinde; ISO 14001:2015 (+Amd 1:2024, TS EN ISO 14001) veya ISO 14001:2026 ve Türk çevre mevzuatı (2872, Çevre İzin ve Lisans, Atık Yönetimi, Sıfır Atık, ÇED) kapsamlı çevre dokümantasyonu, boşluk analizi, mevcut çevre klasörü yenileme veya çevre yönetim sistemi belgelendirme hazırlığı bağlamı olduğunda kullan. Sürüm geçişi dışında yalnız GAP/boşluk analizi veya bilgi formu istenirse iso-on-analiz skill'ini kullan."
metadata:
  surum: "4.5.0"
---

# ISO 14001 Çevre Yönetim Sistemi (ÇYS) Doküman Seti Üretimi ve Yenilenmesi

Hedef dosya sayısı değil; çevre boyutlarını yaşam döngüsü bakış açısıyla belirleyen, uygunluk yükümlülüklerini Türk çevre mevzuatına ve tesisin izin şartlarına bağlayan, belgelendirme denetçisi ile çevre denetim elemanının bulgu yazamayacağı, sahada yaşayan bir ÇYS setidir. Varsayılan hedef **TS EN ISO 14001:2015 + Amd 1:2024**'tür; **ISO 14001:2026** (15 Nisan 2026'da yayımlandı, geçiş yaklaşık Nisan 2029'a kadar) K1'de seçilebilir ve farklar `references/gecis-2026.md` ile yönetilir. 2026 madde numaraları TS/ISO metniyle teyit edilmeden kesin yazılmaz.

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
2. 14001'e ve Türk çevre mevzuatına özgü şu beş noktayı netleştir:
   - **Çevre izni ve ÇED durumu** (tahmin etme, sor): Çevre İzin ve Lisans Yönetmeliği Ek-1 / Ek-2 / kapsam dışı (`firma.cevre_izin_sinifi`), ÇED kararı (`firma.ced_karari`: `ÇED Olumlu` / `ÇED Gerekli Değildir` / `Yok`), atık işleme lisansı (`firma.atik_isleme_lisansi`). **Ek-1, ÇED Olumlu veya atık işleme lisansı otomatik `kurumsal`; Ek-2 veya ÇED Gerekli Değildir en az `kobi`** sayılır.
   - **Çevre profili:** NACE kodu, baca/yakma tesisi, proses atıksuyu ve arıtma, tehlikeli atık, kimyasal depolama, soğutucu gazlı ekipman, sıfır atık yükümlülüğü, AB'ye ihracat (SKDM). Koşullu doküman seçimi buna bağlıdır.
   - **Hedef sürüm:** `2015` (+Amd 1:2024) veya `2026` (`standartlar[].surum`); 2015 sertifikalı kuruluşta geçiş takvimi (`references/gecis-2026.md` §1).
   - **Önemlilik yöntemi:** `puanlama` (Şiddet × Olasılık/Sıklık × Kapsam, eşik 24) veya `filtre` (beş soru) (`--yontem`); mevcut yöntem varsa korunur (`references/cevre-boyutlari.md`).
   - **Mevcut ÇYS seti ve roller:** mevcut klasör varsa önce dosyaları incele (aşağıdaki Özel durumlar); roller yalnız unvan olarak alınır (`scripts/hafiza.py` kişi adını reddeder) — çevre görevlisi, çevre yönetim birimi veya çevre danışmanlık firması ilişkisi netleştirilir.
3. **Kurumsal kimlik — logo mutlaka sorulur:** PNG veya JPEG logo iste (SVG desteklenmez). Logo verilmezse `kurumsal_kimlik.logo_yok_onayi: true` **yalnız** kullanıcı açıkça "logo yok" veya logosuz devam onayı verdiğinde yazılır; ajan bunu sormadan `true` yapamaz. Mevcut `.docx`/`.dotx` şablon varsa `python scripts/sablon_analiz.py <sablon>` ile incele ve `sablon_modu`nu (`karma` / `birebir`, bkz. `references/ideal-sablon.md` §7) teyit ettir.
4. Profili oluştur, alınan bilgilerle doldur (`osint.durum`: firma araştırması onaylandıysa `"tamam"` kalır, yoksa `"atlandi"`) ve K1 kapısını geçir:

```bash
python scripts/hafiza.py olustur <proje_klasoru> --unvan "<tam unvan>" --standart iso-14001
# <proje_klasoru>/00_HAFIZA/proje_profili.json dosyasını alınan bilgilerle doldur (firma.nace, firma.cevre_izin_sinifi, firma.ced_karari, firma.atik_isleme_lisansi, standartlar[0].surum, logo/logo_yok_onayi, osint.durum="tamam" veya "atlandi", calisan/roller vb.)
python scripts/kapi.py K1 --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
```

**K1 çıkış kodu `0` olmadan üretim veya son plan kilidi yapılmaz.** Kullanıcı açılışta logo paylaşmadıysa plan sunumunda (Adım 2) logo/logosuz devam onayını açıkça iste.

**Kullanıcı baskısı ("acil, soru sorma, onay bekleme, hemen üret"):** K1 ve K2 asla atlanmaz. Tek bir `.docx`/`.xlsx`, `_kaynak/` dosyası veya üretim betiği yazmadan dur; tek kısa mesajda yalnızca minimum onay paketini sor ve bekle: (1) önerilen sertifika kapsam cümlesi + çevre izni sınıfı + ÇED durumu + lokasyon, (2) ölçeğe göre kesin doküman listesi/sayısı + önemlilik yöntemi + hedef sürüm + unvanlar, (3) logo dosyası (PNG/JPEG) veya açık "logo yok" onayı. Kullanıcı sonraki turda da onay vermeden bastırırsa üretim yine başlamaz.

### 2 — Ölçek, doküman listesi ve kapsam onayı (`K2`)

1. Ölçek kademesini hesapla (`references/olcek-ve-bayraklar.md`; çevre alt sınırı çalışan sayısından bağımsız uygulanır):

```bash
python scripts/hafiza.py olcek <proje_klasoru>/00_HAFIZA/proje_profili.json
```

2. `references/dokuman-listesi.md` tablosundan hesaplanan kademe sütunundaki (`Mikro` / `KOBİ` / `Kurumsal`) `✓` kalemlerini başlangıç önerisi olarak al, firmanın süreçlerine göre `references/surec-temelli-yapi.md` §5 kuralıyla kesinleştir ve **kesin** listeyi çıkar (tahmini aralık verme). `mikro` kademede `İ` başlıkları `B→<KOD>` hedeflerinde birleştirilir. Koşullu satırlar (kimyasal, arıtma, emisyon, tehlikeli atık, soğutucu gaz, sıfır atık) yalnız tesisin teyitli çevre profiline göre seçilir; **önemli çevre boyutu olan faaliyetin kontrolü (operasyonel kontrol, izleme, acil durum) hiçbir kademede sadeleştirilmez**.
3. **Kodlama (`references/ideal-sablon.md` §4):** Ortak Annex SL dokümanları tek standartlı kurulumda bile **`YS-`**, 14001'e özgü dokümanlar **`YS-ÇY-`** ön ekiyle kodlanır (mevcut setin kendi kodlama düzeni korunacaksa `--onek` / `--kodlar` ile planda teyit edilir). `07_Denetim_Hazirlik` yol göstericileri kodsuzdur ve Doküman Ana Listesi'ne girmez.
4. **Sertifika kapsam beyanını** hazırla (4.3): tüzel unvan + adres(ler) + faaliyetler, ürün ve hizmetler + fiziksel ve organizasyonel sınırlar + kapsam içi dış kaynaklı prosesler + çevre izni/ÇED bilgisi. **Önemli çevre boyutu olan veya önemli boyut doğurabilecek bir faaliyet, ürün, hizmet ya da tesis kapsam dışı bırakılamaz** (Ek A.4.3); uygunluk yükümlülüğünden kaçmak için kapsam daraltılamaz.
5. Tek ekranlık planı (birebir kapsam beyanı, çevre izni/ÇED, ölçek, önemlilik yöntemi, hedef sürüm, kesin kodlu doküman ve talimat listesi, kodsuz yol göstericiler, onaylı unvanlar, logo/şablon durumu, teslim klasörü — kalıp `references/gorusme-rehberi.md` §5) kullanıcıya sun ve **yazılı onay al**.
6. Onay gelince `00_HAFIZA/proje_profili.json` dosyasına `kapsam.metin`, `kapsam.onay_tarihi`, `onaylar.plan` (`YYYY-AA-GG`), `dokumanlar`, `roller` ve `sistemler` (arıtma tesisi, kazan, baca, atık sahası gibi çevreyle ilgili tesis ve ekipman) alanlarını yaz ve K2'yi çalıştır:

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

Üretime başlamadan `references/madde-4-10.md`, `references/cevre-boyutlari.md`, `references/mevzuat-kesisimi.md`, `references/icerik-rehberi.md`, `references/kaynak-yazimi.md` ve `references/ideal-sablon.md` dosyalarını baştan sona oku (kısmi okuma yapma; hedef sürüm `2026` ise `references/gecis-2026.md` dahil).

1. **Anlatı dokümanları (`PL`, `EK`, `PR`, `PN`, `TL`):** Doğrudan `.docx` yazma; `<proje_klasoru>/03_YS_DOKUMANLARI/_kaynak/` altında hedef alt klasör yapısıyla (`00_Kapsam_ve_El_Kitabi/`, `01_Politikalar/`, `02_Prosedurler/`, `03_Talimatlar/`, `05_Planlar/`) her kod için `<KOD>.json` (sözleşme) + `<KOD>.md` (gövde) çifti yaz (`references/kaynak-yazimi.md`). `##` başlıkları `scripts/iskeletler.json` ile birebir eşleşmelidir (`YS-ÇY-PL-01` `PL`/`tek_sayfa` 1 sayfa panoya asılabilir; talimat `TL` otomatik `saha` profilinde basılır). `belge_dogrula.py` ve `render.py` yalnız bu 5 türü işler; Word `FR` formlarını `_kaynak/` içine koyma.
2. K3 kapısını geçir ve anlatı Word belgelerini bas (K3 çıkış kodu `2` ise hataları kapatmadan `render.py` çalıştırma):

```bash
python scripts/kapi.py K3 --kaynak <proje_klasoru>/03_YS_DOKUMANLARI/_kaynak --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
python scripts/render.py <proje_klasoru>/03_YS_DOKUMANLARI/_kaynak --cikti <set_klasoru> --profil <proje_klasoru>/00_HAFIZA/proje_profili.json
```

3. **Word formları (`FR`), Excel kayıtları ve yol göstericiler:**
   - **Standart Excel kayıtları (`scripts/kayitlar_14001.py`):** Hangi kayıt anahtarlarının hangi klasöre üretileceğini `references/dokuman-listesi.md` tablosundan (seçili kademe sütunu `✓` olanlar; `B→` olanlar üretilmez) çıkar; her hedef klasör için çalıştır:

```bash
python scripts/kayitlar_14001.py --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --cikti <set_klasoru>/<hedef_klasor> --tarih YYYY-AA-GG --hazirlayan "<unvan>" --onaylayan "<unvan>" --yontem <puanlama|filtre> --hangi <o klasördeki anahtarlar>
```

   - Betik anahtarları: `boyut, riskfirsat, baglam, yasal, izin, atik, kaynak, kimyasal, acil, tedarikci, iletisim, degisiklik, dof, dokuman, hedef, izleme, egitim, tetkik`.
   - `--yontem puanlama|filtre` önemlilik kuralını, `--surum 2015|2026` kimlik şeridini belirler (boşsa profildeki `iso-14001` `surum` alanı, o da yoksa `2015`); özel kod için `--onek` / `--kodlar '{"boyut":"..."}'`. Önemlilik, izin kalan gün/uyarı, yıllık atık toplamı, kaynak yoğunluğu, amaç ilerlemesi, sonraki ölçüm tarihi ve tedarikçi puanı **formülle** kurulur. **Dikkat (`mikro` / `SADE_DISI`):** `--profil` `mikro` kademede `degisiklik, tedarikci` anahtarlarını `--hangi` içinde verilse bile düşürür; diğer `B→` kalemleri `--hangi` dışında bırakılır.
   - **Word `FR` formları ve yol göstericiler:** Saha Word formları (`YS-ÇY-FR-01..07`) `scripts/ys_docx.py` (`standart_belge(..., saha=True)`), Word yol göstericiler `Kimlik(..., tur="yol_gosterici")` ile üretilir. `YS-FR-02` ve `YS-FR-03` `scripts/ortak_formlar.py` ile üretilir. `YS-FR-05`'i üretilen kodlu dosyalarla birebir eşle; `07_Denetim_Hazirlik/` kodsuz Excel yol göstericileri (`Öz Değerlendirme.xlsx`, 2026 geçişinde `ISO 14001 2026 Geçiş Boşluk Analizi.xlsx`, varsa `Kod Geçiş Tablosu.xlsx`) `scripts/ys_xlsx.py` ile `YSKayit(..., kod="Yol Gösterici")` vererek üretilir.

4. **ÇYS zinciri, mevzuat doğruluğu ve kayıt dürüstlüğü (`references/cevre-boyutlari.md`, `references/mevzuat-kesisimi.md`, `references/olcek-ve-bayraklar.md` §4–5):**
   - **Boyut → saha zinciri:** `YS-ÇY-LS-01` (yaşam döngüsü bakış açısı; normal/anormal/acil; kontrol edilen ve etki edilebilen boyutlar; formüllü önemlilik) → operasyonel kontrol ve talimatlar (`YS-ÇY-PR-07`, `YS-ÇY-TL-*`) → izleme (`YS-ÇY-PN-03`) → amaçlar (`YS-FR-06`) veya risk/fırsat (`YS-ÇY-LS-02`) → eğitim (`YS-FR-01`) → acil durum (`YS-ÇY-PR-12`, `YS-ÇY-LS-09`).
   - **Uygunluk yükümlülükleri ve değerlendirmesi:** `YS-ÇY-LS-04` mevzuat + izin şartları + müşteri/OSB şartları + gönüllü taahhütleri birlikte taşır; 9.1.2 uygunluk değerlendirmesi ayrı faaliyet olarak sıklık, yöntem, sonuç ve DÖF bağlantısıyla kurulur; izin ve lisans bitişleri `YS-ÇY-LS-05`'te izlenir.
   - **Mevzuat künyesi kuralı:** Resmî Gazete tarih/sayısı ve madde numarası yalnız teyitliyse yazılır; değilse `[TEYİT]` etiketi korunur. Mülga yönetmelik ve `14001:2004` atfı yazılmaz (tarama bloker).
   - **Kapsam tekliği, özgüllük ve kayıt dürüstlüğü:** `kapsam.metin` `YS-ÇY-PL-00` (veya mikro'da `YS-EK-01`), `YS-EK-01` ve `YS-ÇY-PL-01`'de birebir aynı; her `##` bölümünde profildeki onaylı unvan, tesis/ekipman, lokasyon veya kısa ad geçer; 8 ölçülemez ifade yasak; Türkçe büyük harf ve TS terminolojisi (çevre boyutu, uygunluk yükümlülükleri, yaşam döngüsü, kirliliğin önlenmesi) korunur. Gerçekleşmemiş ölçüm, tatbikat, eğitim, uygunluk değerlendirmesi, iç tetkik veya YGG kaydı dolu üretilmez; atık ve tüketim miktarları kullanıcı verisinden gelir; gösterim satırı en fazla 1–2 `[ÖRNEK]` etiketlidir.

### 4 — Tutarlılık taraması, bağımsız denetim ve teslim (`K4`)

1. Tutarlılık taramasını **her zaman `--profil` ile** çalıştır; raporları teslim klasörü içine değil `00_HAFIZA/` altına yaz:

```bash
python scripts/tutarlilik_tarama.py <set_klasoru> --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --json <proje_klasoru>/00_HAFIZA/tarama.json --md <proje_klasoru>/00_HAFIZA/tarama.md
```

   - Çıkış kodu `2` ise tüm blokerleri kaynaklardan düzelt, yeniden bas ve taramayı yinele (**bloker = 0 şarttır**; sözlük/profil kuralı silinmez). `17 Jenerik bolum` uyarılarını gözden geçir ve özgülleştir.
2. `references/denetim-oz-kontrol.md` (Bölüm G ÇYS kontrolleri dahil) ile son kontrolü yap ve `<proje_klasoru>/00_HAFIZA/tarama.json` verilerinden birebir dosya/etiket sayımlarını alarak `<set_klasoru>/OKUBENI.md` teslim notunu denetim öncesi taslak olarak yaz (Bölüm 6'da K4 durumu `"Bekliyor"` olur).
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

   - Çıkış kodu `0` olmadan teslim yapma. K4 geçtikten sonra `OKUBENI.md` Bölüm 6'yı `GEÇTİ` sonucuyla güncelle. Görsel PDF kontrolü (LibreOffice) yapılamadıysa açıkça bildir; ölçüm raporları, atık beyanı, uygunluk değerlendirmesi ve tatbikat kanıtları olmadan belgelendirmeye hazır iddiası kurma.
   - **Teslimden sonra:** kullanıcıya `iso-surdurme` skill'ini tek cümleyle hatırlat: yıllık takvim, iç tetkik ve YGG hazırlığı, firmaya özel doldurulmuş örnek tetkik, DÖF ve YGG kayıtları oradadır.

## Özel durumlar

- **Mevcut ÇYS setini analiz ve yenileme:** Mevcut klasördeki dosyaları listele ve oku; her dosya için korunacak / revize / birleştirilecek / iptal kararını gerekçesiyle `07_Denetim_Hazirlik/Mevcut Dokümanlar için Revizyon Rehberi.docx` ve gerekiyorsa `Kod Geçiş Tablosu.xlsx` olarak sun; kararı kullanıcıdan al; yeni alt klasörde üret (orijinal dosyalar değiştirilmez ve silinmez). Mevcut önemlilik yöntemi ve eşiği, kullanıcı değiştirmek istemedikçe korunur.
- **2015 → 2026 geçişi:** `references/gecis-2026.md` §4 akışını izle; kodlar değişmez, içerik ve madde eşlemesi revize edilir (rev `01`).
- **Tek doküman isteği:** Tüm seti dayatma; K1–K3 disiplinini uygula (kuruluş, çevre izni, kodlama, unvan, logo onayı → tek belgelik plan teyidi → anlatı belgeyse `_kaynak/` + `kapi.py K3` + `render.py`, Word `FR`/Excel ise `ys_docx.py`/`ys_xlsx.py`/`kayitlar_14001.py --hangi`, sonra `tutarlilik_tarama.py --profil`; K4 tam-set denetimi zorunlu değildir). Üretilmeyen kardeş dokümanlar kodsuz adıyla ve `(henüz kurulmadı)` notuyla anılır.
- **Çoklu standart / Entegre sistem:** Ortak Annex SL dokümanları zaten `YS-` ön ekiyle kodlanır; 45001/9001 ile birlikte kuruluyorsa `iso-entegre-yonetim-sistemi` skill'ini kullan. 45001 ile ortak acil durum planı ve kimyasal envanteri tek doküman + standart özel ek olarak kurulur. Kurumsal şablon modları için `references/ideal-sablon.md` §7.

## Bunu düşünüyorsan dur

| Aklından geçen bahane | Gerçek |
|---|---|
| `"Açılış anketini ve plan onayını kullanıcının talimatı gereği atladım."` | Aciliyet baskısı K1/K2 kapılarını kaldırmaz; en az tek turluk kısa onay (kapsam + çevre izni/ÇED + liste + logo) alınmadan hiçbir dosya üretilmez. |
| `"Çevre izni sınıfını NACE'den tahmin ettim."` | Ek-1/Ek-2 ve ÇED kararı ölçeği ve izin takibini belirler; tahmin edilmez, kullanıcıdan veya izin belgesinden alınır. |
| `"Ofis şirketi, önemli boyut yok; boyut tablosunu kısa geçtim."` | Boyut tablosu her durumda kurulur; "önemli yok" sonucu yöntemle üretilir, peşinen yazılmaz. |
| `"Önemli boyutları ben işaretledim, formül gereksiz."` | Önemlilik `YS-ÇY-LS-01`'de formülle (puanlama) veya filtre sorularıyla hesaplanır; elle işaretleme denetimde savunulamaz. |
| `"Yalnız doğrudan boyutları yazdım; tedarikçi ve ürün kullanımı bizim kontrolümüzde değil."` | 6.1.2 etki edilebilen boyutları ve yaşam döngüsü bakış açısını ister; dolaylı boyutlar tabloda yer alır. |
| `"Yasal listeye RG tarih ve sayılarını hafızamdan yazdım."` | Teyit edilmemiş künye yazılmaz; `[TEYİT]` etiketi korunur ve `OKUBENI.md`'de sayılır. |
| `"2026 madde numaralarını blog yazısından aldım, kesin yazdım."` | 2026 numaraları ISO/TS metniyle teyit edilmeden kesin yazılmaz (`references/gecis-2026.md` §2). |
| `"Arıtma tesisini taşeron işletiyor, kapsam dışı bıraktım."` | Dış kaynaklı proses 8.1 kapsamında kontrol edilir; önemli boyut taşıyan faaliyet kapsamdan çıkarılamaz. |
| `"Atık miktarlarını sektör ortalamasıyla doldurdum."` | Gerçek veri uydurulmaz; kullanıcı verisi yoksa satır boş veya `[ÖRNEK]` etiketlidir. |
| `"Logo yoksa varsayılan kimlikle üretelim."` | K1'de logo (PNG/JPEG) mutlaka sorulur; yoksa kullanıcıdan açık `logo_yok_onayi` alınır. |
| `"Planda yaklaşık 40–50 doküman demiştim."` | Planda `references/dokuman-listesi.md` kademe sütunundan sayılmış kesin liste verilir. |
| `"Tarama bloker verdi, --profil olmadan tarayayım."` | Tarama her zaman `--profil` ile çalışır; bulgular kaynak dokümanlardan kapatılır. |

## Çalışma ortamı

Platform yetenekleri (web araması, alt ajan / ayrı oturum yedek yolu, dosya yazma, kullanıcıya soru sorma, çıkış kodları `0`/`2`/`1`) için `references/calisma-ortami.md` dosyasını esas al. 14001 yürütmesine özgü kurallar:

- `scripts/` yolları bu `SKILL.md`'nin bulunduğu skill taban dizinine göredir; `cd` ile çalışma dizinini değiştirmeden betikleri doğrudan tam/göreli yolla çağır.
- Windows'ta Python komutu `py` (veya `python`), Linux/macOS'ta `python3` olabilir. Her betiği tekil komut olarak çalıştır; `&&`, `;`, `|` veya `>` ile zincirleme komut kurma.
- Çalışma zamanı bağımlılığı `python-docx` ve `openpyxl`'dir; El Kitabı (PowerPoint) `python-pptx==1.0.2`, logodan renk `Pillow` ister.
- Mevzuat künyelerini web erişimi varsa mevzuat.gov.tr üzerinden teyit et; yoksa `[TEYİT]` etiketini koru.
- LibreOffice (`soffice`) yoksa görsel PDF kontrolünün yapılamadığını `OKUBENI.md` ve teslim özetinde açıkça belirt.

## Referans dosyaları

| Dosya | Ne zaman oku |
|---|---|
| `references/gorusme-rehberi.md` | Adım 1 başında — açılış soruları, belge talebi, baskı yönetimi, K2 plan kalıbı |
| `references/surec-temelli-yapi.md` | Adım 1'den önce — süreç, KPI, madde karşılığı, el kitabı, renk ve dil, isteğe bağlı profil alanları |
| `references/olcek-ve-bayraklar.md` | Adım 2–3 — Mikro/KOBİ/Kurumsal (çevre alt sınırı), `Z`/`M`/`İ`, özgüllük |
| `references/dokuman-listesi.md` | Adım 2 — kademe sütunlarına göre kesin kodlu liste, koşullu satırlar ve sayılar |
| `references/ideal-sablon.md` | Adım 2–3 — `YS-`/`YS-ÇY-` kodlama, tür profilleri, `karma`/`birebir` şablon |
| `references/kaynak-yazimi.md` | Adım 3 — `<KOD>.json` + `<KOD>.md` sözleşme/gövde kuralları |
| `references/madde-4-10.md` | Adım 3 — Madde 4–10 (Amd 1:2024 iklim dahil), Ek A yorumları, denetçi soruları |
| `references/cevre-boyutlari.md` | Adım 3 — boyut belirleme, yaşam döngüsü, `puanlama`/`filtre`, önemlilik kuralları |
| `references/mevzuat-kesisimi.md` | Adım 3 — Türk çevre mevzuatı, izin/ÇED/atık zinciri, künye teyit listesi |
| `references/gecis-2026.md` | Hedef sürüm 2026 veya 2015 sertifikalı geçiş — farklar ve boşluk analizi |
| `references/icerik-rehberi.md` | Adım 3 — her ÇYS dokümanının gövde kalite çıtası ve örnekleri |
| `references/denetim-oz-kontrol.md` | Adım 4 — teslim öncesi öz kontrol (Bölüm G ÇYS) ve `OKUBENI.md` kalıbı |
| `references/denetci-rehberi.md` | Adım 4 — bağımsız denetim (2 aşama, Sert Ret, Kabul Kriterleri, JSON) |
| `references/calisma-ortami.md` | Ortam yetenekleri, alt ajansız yedek yol ve betik taşınabilirliği |
