### (A) Temel Bulgular

#### 1. Türkiye’ye Özgü Açık Kaynakların Claude Erişilebilirliği ve İşlevi

Claude (`web_search` ve `web_fetch`) tarayıcı oturumu açamaz, e-Devlet girişi yapamaz ve CAPTCHA çözemez. Bu nedenle kaynaklar **üç erişim katmanında** sınıflanmalıdır `[GÖRÜŞ]`: **(K1)** Claude’un doğrudan çekebildiği açık kaynaklar, **(K2)** arama motoru indeksi üzerinden dolaylı/kısmi görülebilen ama arayüzü CAPTCHA/WAF engelli kaynaklar, **(K3)** yalnızca danışmanın veya firmanın temin edebileceği giriş/yetki gerektiren kaynaklar.

| Kaynak | İşlev (ISO Girdisi) | Claude Erişimi ve Engel Durumu | Katman |
| :--- | :--- | :--- | :--- |
| **Firma Web Sitesi** | Unvan, şube/adres, ürün/hizmet, KVKK aydınlatma, çerez, politikalar, sertifikalar | Tam açık (`web_fetch`); JS-ağır SPA sitelerde içerik eksik kalabilir | K1 |
| **Resmî Gazete** (`resmigazete.gov.tr`) | Yürürlükteki mevzuat, ihale yasaklılıkları, Bakanlık/Kurul idari kararları | Tam açık ve arama motorunca indekslenmiş | K1 |
| **KAP** (`kap.org.tr`) | BIST/KAP üyelerinde faaliyet raporu, ortaklık, iştirakler, risk dipnotları | Tam açık (web ve temel JSON uç noktaları; toplu API `apiportal.mkk.com.tr` kayıtlı) | K1 |
| **Pasif DNS & CT** (`crt.sh`, `dns.google/resolve`, `rdap.org`) | Alt alan adları (`crt.sh`), MX/SPF/TXT üzerinden bulut/SaaS izi (M365, Google, AWS) | Tam açık JSON; ancak `.tr` için IANA/TRABİS’te standart HTTPS RDAP tanımlı değil (`whois.trabis.gov.tr` port 43 / CAPTCHA’lı web arayüzü kullanılır) | K1 / K2 |
| **Düzenleyici Listeler** (`bddk.org.tr`, `spk.gov.tr`, `lisans.epdk.gov.tr`, `btk.gov.tr`) | Finans/enerji/telekom lisans durumu ve tabi olunan sektörel mevzuat | BDDK/SPK kurum listeleri açık; EPDK/BTK sorgu formlarının JS olmadan `web_fetch` ile doğrudan çalıştığı doğrulanamadı (arama indeksinden yakalanabiliyor) | K1–K2 |
| **TÜRKAK & IAF CertSearch** (`asist.turkak.org.tr`, `tbds.turkak.org.tr`, `iafcertsearch.org`) | Akredite ISO belgesi varlığı, kapsam ve NACE uyumu, belge durumu | `iafcertsearch.org` ve TBDS web sorgusu kamuya açık (SPA/formların `web_fetch` ile okunabilirliği doğrulanamadı; API’ler kurumsal/yetkili erişimli). TBDS ayrıca e-Devlet’ten sorgulanır | K2–K3 |
| **EKAP & KİK** (`ekap.kik.gov.tr`, `kik.gov.tr`) | Kamu ihaleleri, sonuç ilanları, iş ortaklıkları (JV), şantiye/faaliyet türü, kurul kararları | İhale bülten PDF’leri ve kararlar indekslenir (`web_search`); ancak EKAP sorgu arayüzlerinde rate-limit/CAPTCHA ve scraping engeli vardır | K2 |
| **Yargı & Kurul Kararları** (`kvkk.gov.tr`, `rekabet.gov.tr`, `kararlarbilgibankasi.anayasa.gov.tr`, `karararama.yargitay.gov.tr`) | Veri ihlali/ceza geçmişi, birleşme-devralma, ticari/iş hukuku içtihatları | Tüzel kişi adları Yargıtay ve KVKK’da kural olarak açık, gerçek kişiler maskelidir. KVKK/Rekabet/AYM indekslenir; Yargıtay formunun `web_fetch` erişimi doğrulanamadı | K1–K2 |
| **VERBİS** (`verbis.kvkk.gov.tr`) | İşlenen veri kategorileri, amaç, saklama süresi, aktarım alıcıları, tedbir kategorileri | KVKK m. 16 gereği kamuya açık, şifresiz; ancak en az 5 karakter + CAPTCHA ister, resmi API’si yoktur | K2–K3 |
| **TÜRKPATENT** (`turkpatent.gov.tr`, `epats.turkpatent.gov.tr`) | Marka, patent, tasarım portföyü (fikri mülkiyet varlıkları) | Araştırma ekranı açık ama CAPTCHA tetikleyebilir; EPATS e-Devlet girişi ister | K2–K3 |
| **LinkedIn, Şikayetvar, Kariyer Siteleri** | Birim/rol yapısı, iş ilanlarından ERP/bulut/İSG uzmanı izi, müşteri şikayet örüntüleri | LinkedIn ve `sikayetvar.com` auth duvarı, `robots.txt` ve Cloudflare/WAF nedeniyle `web_fetch`’i 403/challenge ile engeller; yalnız arama özetleri görülür | K2 |
| **TOBB / Oda Kayıtları** (`tobb.org.tr`, `ito.org.tr`) | Oda sicil durumu, sermaye, meslek grubu, kapasite raporu | İTO Bilgi Bankası firma sorgusu CAPTCHA ve dönemsel KVKK kısıtlı; TOBB Sanayi Veri Tabanı firma detayı üyelik ister | K2–K3 |
| **Ticaret Sicili Gazetesi** (`ticaretsicil.gov.tr`) | Kuruluş, ana sözleşme, NACE/amaç, şube, adres, imza yetkilileri | Eski üyelik kapatıldı; ücretsiz sorgu için **e-Devlet/e-imza + CAPTCHA** zorunlu | K3 |
| **MERSİS** (`mersis.ticaret.gov.tr`) | Güncel MERSİS no, yetkililer, tasfiye durumu | Firma sorgusu için **e-Devlet girişi zorunlu** | K3 |
| **SGK İşyeri & e-Devlet** (`turkiye.gov.tr`) | Firmanın kesin SGK NACE kodu, çalışan sayısı, işyeri tescili | **Herkese açık değil**; yalnızca eldeki barkodlu belgenin doğrulaması girişsizdir. Yalnız Tehlike Sınıfları Tebliği NACE listesi kamuya açıktır | K3 |

#### 2. Uluslararası OSINT ve Due Diligence Metodolojilerinin Öğrettikleri

- **OSINT Framework (`osintframework.com`)**: Araç odaklı değil, alan adı → altyapı → kurumsal kayıt → kamusal belge şeklinde kategorize edilmiş bir keşif ağacı sunar; kör arama yerine sistematik kapsam taramasını öğretir.
- **Bellingcat Metodolojisi (`bellingcat.com`)**: Tek kaynağa dayanmama (çoklu kaynakla çapraz doğrulama / triangülasyon), zaman-mekân doğrulaması (chronolocation/geolocation) ve uçucu web içeriklerinin silinmesine karşı Wayback Machine, Archive.today veya Auto Archiver (SHA-256 özetleme dahil) ile sabitlenmesini öğretir.
- **Berkeley Protocol (OHCHR & UC Berkeley, `ohchr.org`)**: Araştırmayı *Çevrimiçi Sorgu → Ön Değerlendirme → Toplama → Koruma → Doğrulama → Analiz* döngüsüne oturtur; **yasallık**, **veri minimizasyonu**, **nesnellik** (hem lehte hem aleyhte kanıt arama) ve **tasarımdan itibaren güvenlik** ilkelerini zorunlu kılar.
- **ISO 37001 Madde 8.2 & Kurumsal Due Diligence**: Risk temelli kademelendirme (düşük/orta/yüksek riskli firmaya orantılı araştırma), nihai gerçek faydalanıcı/ortaklık ağı, olumsuz medya taraması ve kararların zaman damgalı "denetim izi" (audit trail) ile dosyalanmasını öğretir.
- **Admiralty (NATO) Ölçeği**: Kaynak güvenilirliğini (A: Tam Güvenilir – F: Değerlendirilemez) bilgi doğruluğundan (1: Doğrulanmış – 6: Değerlendirilemez) ayırır. Örneğin Resmî Gazete/KAP kaydı **A1**, eski bir iş ilanı **C3**, anonim şikayet yorumu **E4/F6** olur `[GÖRÜŞ]`.

#### 3. KVKK, TCK ve Etik Sınırlar

- **Alenileştirme Sınırı (KVKK m. 5/2-d)**: KVK Kurulu, 18.12.2020 tarihli Alenileştirme Kamuoyu Duyurusu’nda kamuya açık verilerin dahi kişinin alenileştirme amacıyla sınırlı işlenebileceğini savunmuştur. Anayasa Mahkemesi ise 27.01.2026 tarihli 2020/32193 B.N. kararında (RG 16.06.2026-33282) kanunda açık "amaçla sınırlılık" hükmü bulunmadığı gerekçesiyle Kurul cezasında kanunilik ihlali tespit etmiştir. Buna karşın KVK Kurulu idari çizgisi, ölçülülük ve veri minimizasyonu ilkeleri gereği; **gerçek kişi çalışanların kişisel verilerinin** (telefon, e-posta, CV, özel hayat) toplanmaması, yalnızca tüzel kişiliğe ve kurumsal rollere odaklanılması en güvenli hukuki yaklaşımdır.
- **Pasif OSINT vs. Aktif Tarama (TCK m. 243)**: Pasif OSINT (`crt.sh`, `dns.google`, web araması) hedef sunucuya doğrudan tarama paketi göndermeden kamusal veriyi okur. Nmap port tarama, zafiyet tarama veya dizin zorlama gibi aktif taramalar yetkisiz yapıldığında TCK m. 243 ("bilişim sistemine girme") ve erişim engelleme riskleri doğurur; ISO doküman danışmanlığında kesinlikle yapılmamalıdır.
- **Şeffaflık ve Saklama**: Araştırmanın danışmanlık sözleşmesi/yetkisi kapsamında yapıldığı firmaya bildirilmeli, bulgular kaynak URL ve erişim tarihiyle saklanmalı, proje sonunda ham kişisel veri kalıntıları temizlenmelidir `[GÖRÜŞ]`.

#### 4. Bulguların ISO Dokümanlarına ve Mevzuata Eşlenmesi

| OSINT Bulgusu | İlgili ISO Maddesi / Çıktısı | Standarda Özgü Somut Etki |
| :--- | :--- | :--- |
| Sektör, kur, enerji/ihale, olumsuz haber, iklim/coğrafya riski | **Madde 4.1 (İç/Dış Hususlar)** + **ISO Amd 1:2024** | 23.02.2024 tarihli İklim Değişikliği Eki gereği 4.1’de iklimin ilgili husus olup olmadığı, tesis coğrafyası (sel, aşırı sıcak) üzerinden kanıtlanır |
| Düzenleyiciler (BDDK/EPDK/BTK/KVKK), büyük alıcılar, JV ortakları | **Madde 4.2 (İlgili Taraflar)** + **Amd 1:2024** | İhale şartnamelerindeki veya müşteri beklentilerindeki iklim/ESG ve regülasyon şartları işlenir |
| Şubeler, şantiyeler, hizmetler, NACE kodu | **Madde 4.3 (Kapsam)** + Başvuru Kontrolü | Firmanın beyan ettiği kapsamla web/EKAP’taki fiili şube/faaliyet çelişirse (ör. gizli kalmış şantiye) erken yakalanır |
| Sektörel lisanslar, NACE → Tehlike Sınıfı | **Yasal Şartlar Listesi** | 6331’de NACE→Tehlike Sınıfları Tebliği ile RD yenileme süresi (6/4/2 yıl), uzman sınıfı (C/B/A; 01.01.2025 itibarıyla <50 az tehlikelide de zorunlu) ve 50+ çalışan varsa İSG Kurulu (6331 m.22) türetilir |
| DNS MX/SPF, `crt.sh`, iş ilanları, aydınlatma metni | **Varlık Envanteri**, **Tedarikçi/Dış Kaynak**, **Risk Değerlendirmesi** | **27001/27701:** M365/AWS/bulut kullanımı ve yurt dışı aktarım; **42001:** AI ürün iddiaları; **22301/20000-1:** portal/SLA taahhütleri; **KVKK/KİK cezaları:** yüksek risk senaryoları |

---

### (B) `iso-skills` İçin Somut Öneriler

Mevcut skill’lerde (`iso-27001-dokuman-seti/SKILL.md`, `iso-45001-dokuman-seti/SKILL.md`, `iso-entegre-yonetim-sistemi/SKILL.md`) `search_web` zorunlu tutulmuş ancak hangi kaynakların erişilebilir olduğu, doğrulama düzeyi, KVKK sınırları ve `gorusme-rehberi.md` entegrasyonu tanımlanmamıştır `[GÖRÜŞ]`.

#### Öneri 1: Erişim Katmanlı OSINT Ön-Keşif Protokolü (`_ortak/references/osint-protokolu.md`)
- **Ne**: Tüm `iso-*-dokuman-seti` ve `iso-entegre-yonetim-sistemi` skill’lerine senkronize edilen standart bir pasif ön-keşif yönergesi eklenmesi `[GÖRÜŞ]`.
- **Neden**: Mevcut durumda Claude `ticaretsicil.gov.tr`, `mersis.ticaret.gov.tr`, `verbis.kvkk.gov.tr` veya `linkedin.com`’u doğrudan çekmeye çalışıp başarısız olabilir ya da eksik sonuçla yetinebilir.
- **Nasıl**: Claude önce **K1** kaynaklarını (firma web sitesi, politikalar/KVKK metinleri, Resmî Gazete, varsa KAP, `crt.sh`, `dns.google/resolve`) tarar; ardından **K2** kaynakları için hedefli `web_search` sorguları (EKAP/KİK, KVKK/Rekabet kararları, haber/şikayet özeti, `iafcertsearch`) çalıştırır; **K3** kaynakları (TTSG PDF’i, SGK NACE/tehlike sınıfı teyidi, VERBİS çıktısı) içinse açılışta firmadan/danışmandan belge ister.
- **Öncelik**: **Y (Yüksek)**

#### Öneri 2: Standart "Firma Profili ve OSINT Raporu" Şablonu ve Admiralty Puanlaması
- **Ne**: Üretim öncesi tüm bulguları tek yapılandırılmış şablonda toplayan ara çıktı (`00_Proje_Hafizasi/Firma_Profili_ve_OSINT_Raporu.md` veya `.json` + `.md`) `[GÖRÜŞ]`.
- **Neden**: Ham arama çıktılarını doğrudan El Kitabı’na yazmak tutarsızlığa ve bayat/yanlış verinin 40 dokümana yayılmasına yol açar.
- **Nasıl**: Şablon şu 7 sabit bölümden oluşur `[GÖRÜŞ]`:
  1. *Kimlik ve Kapsam Çıpası*: Tam unvan (TTSG/vergi levhası teyidi beklenen), alan adı, tespit edilen lokasyonlar/şubeler, tahmini NACE ve tehlike sınıfı, mevcut ISO belgeleri.
  2. *Operasyonel ve Teknolojik Ayak İzi*: Ürün/hizmetler, kamu ihaleleri/JV’ler (EKAP), tespit edilen bulut/SaaS/e-posta altyapısı (MX/SPF/CT), yazılım/AI beyanları.
  3. *Düzenleyici ve Yasal Çerçeve*: Tespit edilen lisanslar (EPDK/BDDK/SPK/BTK), KVKK/VERBİS/aydınlatma durumu, sektörel kanunlar.
  4. *Risk ve İtibar Sinyalleri*: Kurul kararları (KVKK/Rekabet/KİK), haber/şikayet örüntüleri, iklim/coğrafya maruziyeti (Amd 1:2024).
  5. *ISO Madde Eşleme Özeti*: 4.1, 4.2, 4.3, Yasal Şartlar, Risk ve Varlık envanteri için hazır aday maddeler.
  6. *Kaynak ve Güvenilirlik Tablosu*: Her bulgu için `Bulgu ID | İddia | Kaynak URL | Kaynak Tarihi | Erişim Tarihi | Admiralty (ör. A1, B2, C3)`.
  7. *Firmayla Doğrulanacaklar (Teyit Soruları)*: Çelişkili, bayat (>12 ay) veya K3 kapsamındaki maddeler.
- **Öncelik**: **Y (Yüksek)**

#### Öneri 3: Görüşme Rehberlerinin "Ön-Doldurulmuş Teyit" Modeline Evrilmesi
- **Ne**: `references/gorusme-rehberi.md` içindeki 6 soruluk açılış anketini sıfırdan soran yapıdan, OSINT raporundan ön-doldurulmuş **teyit + keskinleştirme** akışına çevirmek `[GÖRÜŞ]`.
- **Neden**: Mevcut `gorusme-rehberi.md` (Soru 1: unvan/faaliyet, Soru 2: lokasyon/birim, Soru 4: bulut/dış kaynak) kullanıcının zaten kamuya açık bilgileri tek tek yazmasını bekliyor; bu da sıkılma veya eksik cevap üretiyor.
- **Nasıl**:
  - **Azaltma**: Web sitesi + pasif DNS’ten unvan, faaliyet, şubeler ve M365/AWS gibi bulut sinyalleri zaten bulunmuşsa bunlar açık uçlu sorulmaz; tek mesajda özetlenip *"Web ve DNS kayıtlarınızdan X merkez, Y şube ve M365 bulut kullanımı görünüyor; kapsam bunların tamamı mı?"* şeklinde onaylanır.
  - **Keskinleştirme**: Jenerik *"Dış kaynak var mı?"* sorusu yerine tespit edilen gerçek bulguya odaklanılır (ör. *"EKAP’ta Z A.Ş. ile iş ortaklığınız ve `app.firma.com` bulut ortamınız görünüyor; bu ortaklık/altyapı belge kapsamına girecek mi?"*).
  - **K3 Boşluklarını Toplama**: Danışmandan yalnızca Claude’un göremediği kritik belgeler (TTSG son ilanı, SGK tehlike sınıfı/çalışan sayısı, logo `.png` ve varsa `.docx` şablon) tek seferde istenir.
- **Öncelik**: **Y (Yüksek)**

#### Öneri 4: Proje Hafızası ile Bütünleştirme ve Pasif Teknik Keşif Betiği
- **Ne**: Claude Code/Cowork çalışma klasöründe proje bazlı kalıcı `firma-profili.json` + `osint-raporu.md` tutulması ve istenirse danışman onaylı pasif teknik sorgu yardımcısı (`dns.google/resolve` + `crt.sh`) eklenmesi `[GÖRÜŞ]`.
- **Neden**: Danışmanın 6. hedefi olan oturumlar arası süreklilik için OSINT bulguları bir kez toplanıp versiyonlanmalı; sonraki standartlarda (ör. 27001 sonrası 45001/27701 eklenirken) tekrar sıfırdan araştırma yapılmamalıdır.
- **Nasıl**: `Firma_Profili_ve_OSINT_Raporu` onaylandıktan sonra proje klasörüne kaydedilir; `iso-entegre-yonetim-sistemi` ve `kayitlar_*.py` betikleri bu dosyadaki resmi unvan, kapsam lokasyonları, NACE/tehlike sınıfı ve tespit edilen bulut/tedarikçileri girdi olarak okur. (`C2/C3` etiketli maddeler üretim öncesi danışman onayına kilitlenir.)
- **Öncelik**: **O (Orta)**

#### Öneri 5: Öz Denetim Kontrolüne OSINT Doğrulama ve KVKK Kapısı Eklenmesi
- **Ne**: `references/denetim-oz-kontrol.md` ve `tutarlilik_tarama.py` kontrollerine OSINT kaynaklı verilerin teyit/etiket denetiminin eklenmesi `[GÖRÜŞ]`.
- **Neden**: Aksi halde doğrulanmamış C3/E4 bulguların veya iş ilanından çekilmiş eski unvanların El Kitabı’na kesin gerçekmiş gibi sızma riski vardır.
- **Nasıl**: Güvenilirliği `1` veya `2` (doğrulanmış/muhtemelen doğru) olmayan ya da tarihi 1 yıldan eski her OSINT çıkarımı dokümana yazılacaksa `[TEYİT: ...]` etiketi zorunlu tutulur; raporda gerçek kişi adı/telefonu geçip geçmediği taranır.
- **Öncelik**: **Y (Yüksek)**

---

### (C) Riskler ve Yapılmaması Gerekenler

1. **Aktif Tarama Kesinlikle Yapılmamalıdır**: Nmap port tarama, zafiyet tarama, dizin/alt alan adı kaba kuvveti (brute-force) ve kimlik doğrulama denemeleri **yasaktır**. Yazılı sızma testi yetkisi olmadan bu işlemler TCK m. 243 kapsamında hukuki risk doğurur.
2. **Çalışanlar Hakkında Kişisel Veri Toplanmamalıdır**: LinkedIn veya sosyal medyadan çalışanların adı, iletişim bilgisi, özgeçmişi, sendika/sağlık/siyasi eğilimi veya fotoğrafı çekilmemeli, proje dosyasına kaydedilmemelidir. KVKK m. 5/2-d alenileştirme hükümleri ve veri minimizasyonu ilkesi gereği yalnızca kurumsal roller (ör. *"BT Direktörlüğü birimi mevcut"*) not edilir.
3. **CAPTCHA / Giriş Duvarı Aşmaya Çalışılmamalıdır**: `ticaretsicil.gov.tr`, `mersis.ticaret.gov.tr`, `turkiye.gov.tr`, `verbis.kvkk.gov.tr` veya Cloudflare engelli sitelerde bot/otomasyon ile güvenlik duvarı atlatılmamalıdır; erişilemeyen veri "erişilemedi" olarak raporlanıp danışmandan istenmelidir.
4. **Bayat ve Doğrulanmamış Bilgi Gerçekmiş Gibi İşlenmemelidir**: Eski bir haberde geçen kapanmış şube veya eski iş ilanındaki teknoloji, firmayla teyit edilmeden 4.3 Kapsam ya da 27001 Ek A SoA dokümanına kesin hüküm olarak yazılmamalıdır.
5. **Tek Kaynaktan Olumsuz Yargı Üretilmemelidir**: Şikayetvar yorumları veya tekil haberler doğrudan "uygunsuzluk/risk" diye damgalanmamalı; Berkeley Protocol nesnellik ilkesi uyarınca yalnızca risk değerlendirmesine *aday sinyal* olarak konmalı ve tarih/güven derecesiyle sunulmalıdır `[GÖRÜŞ]`.
6. **Araştırma İzinsiz ve Sınırsız Saklanmamalıdır**: OSINT raporu yalnızca danışmanlık hizmeti kapsamındaki tüzel kişi için, hizmet süresince tutulmalı; proje teslimi sonrasında ham arşiv/izler temizlenmelidir `[GÖRÜŞ]`.

---

### (D) Kaynaklar

**Türkiye Açık Kaynakları ve Mevzuat**
- Türkiye Ticaret Sicili Gazetesi (e-Devlet girişi ve sorgu yapısı): https://www.ticaretsicil.gov.tr
- MERSİS (e-Devlet kimlik doğrulama zorunluluğu): https://mersis.ticaret.gov.tr
- Kamuyu Aydınlatma Platformu (KAP) & MKK API Portal: https://www.kap.org.tr , https://apiportal.mkk.com.tr
- KVKK VERBİS Sicil Sorgulama (kamuya açıklık, CAPTCHA): https://verbis.kvkk.gov.tr ; KVKK Kurul Kararları: https://www.kvkk.gov.tr
- İTO & TOBB Oda Kayıtları: https://www.ito.org.tr , https://www.tobb.org.tr
- Sektörel Düzenleyiciler: https://lisans.epdk.gov.tr , https://www.bddk.org.tr , https://www.spk.gov.tr , https://www.btk.gov.tr
- e-Devlet Kapısı (girişli sorgular ve barkodlu doğrulama): https://www.turkiye.gov.tr
- T.C. Resmî Gazete: https://www.resmigazete.gov.tr
- EKAP & Kamu İhale Kurumu: https://ekap.kik.gov.tr , https://www.kik.gov.tr
- TÜRKPATENT & EPATS: https://www.turkpatent.gov.tr , https://epats.turkpatent.gov.tr
- TÜRKAK (ASİST, TBDS) & IAF CertSearch: https://asist.turkak.org.tr , https://tbds.turkak.org.tr , https://www.iafcertsearch.org
- Yargı ve Rekabet Kararları: https://kararlarbilgibankasi.anayasa.gov.tr , https://karararama.yargitay.gov.tr , https://www.rekabet.gov.tr
- Anayasa Mahkemesi 2020/32193 B.N. Kararı (27.01.2026, RG 16.06.2026-33282 — KVKK m. 5/2-d kanunilik incelemesi): https://kararlarbilgibankasi.anayasa.gov.tr
- TRABİS `.tr` Alan Adı Whois: https://www.trabis.gov.tr (`whois.trabis.gov.tr`)

**Pasif Teknik Keşif, OSINT Metodolojileri ve ISO Standartları**
- Google Public DNS DoH JSON API: https://dns.google/resolve
- Certificate Transparency (crt.sh): https://crt.sh
- RDAP: https://rdap.org
- OSINT Framework: https://osintframework.com
- Bellingcat Online Investigation Toolkit & Auto Archiver: https://www.bellingcat.com
- Berkeley Protocol on Digital Open Source Investigations (OHCHR / UC Berkeley): https://www.ohchr.org
- ISO Climate Change Amendment 1:2024 & IAF/ISO Ortak Duyurusu: https://www.iaf.nu

**İncelenen Yerel `iso-skills` Dosyaları**
- `C:\Users\MSI\.agents\skills\iso-27001-dokuman-seti\SKILL.md`
- `C:\Users\MSI\.agents\skills\iso-27001-dokuman-seti\references\gorusme-rehberi.md`
- `C:\Users\MSI\.agents\skills\iso-45001-dokuman-seti\SKILL.md`
- `C:\Users\MSI\.agents\skills\iso-45001-dokuman-seti\references\gorusme-rehberi.md`
- `C:\Users\MSI\.agents\skills\iso-entegre-yonetim-sistemi\SKILL.md`
