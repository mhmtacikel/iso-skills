# Envanter ve risk formları: karar belgesi

**Durum:** Sekiz karar tamamlandı (bölüm 0); uygulama planı onaylandı (24.12.2026). Skill kodu değişmedi. · **Tarih:** 24.12.2026
**Hazırlık:** Claude Sonnet 5.6 ve Qwen3.8 Max ayrı ayrı araştırdı, sonra birbirini eleştirdi. Karara dayanak olan açık kaynakları ve formülleri Opus ayrıca kontrol etti.

**İşaretler:** **[D]** kaynağı açıldı veya formül gerçek Excel'de denendi · **[O]** formül okundu, denenmedi · **[T]** ücretli standart metni gerekir, danışman teyidi bekler

## 0. Verilen kararlar (24.12.2026)

Bu bölüm, aşağıdaki ilk önerilerle çeliştiği yerde geçerlidir.

| No | Karar |
|---|---|
| K1 | Envanterler ayrı tutulur, ortak numarayla bağlanır |
| K2 | Çoklu standartta da her envanter ayrı dosyadır. Dosyalar arası sayım formülü kurulmaz; numara bağlarını tarama adımının denetlemesi önerildi |
| K3 | Tek risk kaydı önerisi geri çekildi. Her standardın risk formu, etki ölçütü ve hesabı kendine aittir. Ortak çerçeve incedir: seviye adları, kabul yetkisi, roller, numara düzeni, gözden geçirme takvimi. Birden çok standardı ilgilendiren olay her formda ayrı satır alır, "İlgili Risk No" ile bağlanır; ortak önlem ve termin bir kez yazılır |
| K3a | Riskler standarda ve firmanın faaliyet alanına göre belirlenir. Sıra: firma verisi, standarda özgü sorular, projede kaynaklı sektör araştırması (aday riskler), süreç sahibi teyidi, kapsama kontrolü. Repoda hazır sektör risk kütüphanesi tutulmaz. Risk sayısı hedeflenmez; firma adı silinince başka firmaya aynen uyan cümle yeniden yazılır |
| K7 | `YS-PR-01` ortak çerçevedir. 27001, 27701, 42001, 22301, 20000-1, 14001 ve 45001'in ayrı, kendi kodlu yöntem belgesi olur; 9001 ve 10002'nin yöntemi formdaki "Yöntem" sayfasındadır. Tek standart kurulan firmada çerçeve ve yöntem `YS-PR-01` içinde birleşir, ikinci standart eklenince ayrılır |
| K4 | Varlık envanteri varlık grubu düzeyindedir; bölme kuralı aşağıdadır |
| K5 | Taban kuralı: etki 5 × olasılık 1 en az "Orta", etki 5 × olasılık 2 ve üstü "Yüksek". Artık etkisi 5 kalan riski üst yönetim kabul eder. 27001, 27701, 42001, 22301 ve 20000-1'de geçerlidir; "5" her standartta kendi ölçütüyle tanımlanır. 45001 kendi yöntemini korur, ancak ölüm veya kalıcı sakatlık olasılığı bulunan tehlike en düşük olasılıkta bile "Kabul Edilebilir" çıkmaz. 14001, 9001 ve 10002'de uygulanmaz |
| K6 | Kuruluşa ve kişiye etki ayrı puanlanır, toplanmaz; seviye yüksek olana göredir ve K5 uygulanır. 27701: kişi, kuruluş. 42001: birey veya grup, toplum, kuruluş. 27001: kuruluş; kişisel veri içeren risk 27701 satırına atıf yapar, 27701 yoksa kişi etkisi sütunu eklenir. Kırılgan grupta seviye bir basamak yükselir ve gerekçesi görünür. Eksik puan "EKSİK" sonucu verir |
| K8 | Ara sürüm yok; hepsi 4.0.0'da. Formül düzeltmeleri ilk iştir. 27001, 27701 ve 42001 formları bitince durulur ve danışman bakar; diğer standartlara sonra geçilir. Kapsam dışı: OSINT, Gerçek müşteri projesine uygulama, AB YZ Yasası sağlayıcı eki, 27701:2025 geçiş takvimi |
| K9 | **YZ bileşenleri.** `YS-YZ-LS-04` ikinci sayfa "Sistem Bileşenleri"; büyük ölçekte ayrı dosya `YS-YZ-LS-02`, ikisi birlikte tutulmaz. Kendi amacı, kullanıcısı ve etkilediği kişi olan sistemdir; yalnız sistemi çalıştıran bileşendir. Ortak bileşen bir kez yazılır, bütün `YZ` numaralarını taşır. Kullanımdaki sistemde en az model veya karar kuralı, veri ya da bilgi kaynağı, işlem yeri ve gözetim rolü bulunur |
| K10 | **Etki değerlendirmesi her standardın kendi formundadır.** 27701 `YS-KV-FR-03` (`ED-KV-01`), 42001 `YS-YZ-FR-04` (`ED-YZ-01`), 22301 `YS-İS-FR-02` (`FA-01`). 27001 ve 20000-1'e yeni form açılmaz. Hem kişisel veri hem YZ içeren faaliyette iki değerlendirme de yapılır, "İlgili ED No" ile bağlanır; ortak önlem ve termin yalnız risk formundadır |
| K11 | **Dil.** Belgeler `yazim-dili.md` kuralıyla yazılır: kim, neyi, ne zaman yapar; terim ilk geçtiği yerde açıklanır; kalıp ve süslü ifade kullanılmaz |
| K12 | **Kırılgan grup** yalnız zarar güç farkından doğuyorsa "Evet"; çocuk, yaşlı, engelli ve çalışan ayrıca yazılır. **Geri çevrilemez zarar** 42001 risk formunda da sorulur. Tehdit ve açıklık ayrı sütun olmaz, risk cümlesindedir |

### K4 bölme kuralı

1. **Kesin böl** (biri bile farklıysa): ana başlık; sahip; ortam (canlı, test, geliştirme, yedek); barındırma (yer, sağlayıcı, ülke); G, B veya E derecesi; bilgi sınıfı; kişisel veri (yok, var, özel nitelikli); dış erişim.
2. **Risk veya önlem değişiyorsa böl:** yönetim durumu (şirket / kişisel cihaz), üretici desteği, yetki düzeyi, kesintiye dayanma süresi, tedarikçi erişimi. Soru: "Bu gruba yazılan risk ve önlem her üye için doğru mu?"
3. **Bölme:** marka, model, seri no, alım tarihi, kullanıcı adı, adet. Kesin ölçütleri, riskleri ve önlemleri aynı olan iki grup birleştirilir.
4. **Denetlenebilirlik:** üye sayısı, ayrıntılı listenin yeri ve son karşılaştırma tarihi yazılır. Her varlık yalnız bir VG No taşır. Derece en yüksek üyeye göredir; dereceyi tek üye yükseltiyorsa ayrılır. Yokluğu kritik bir süreci tek başına durduran varlık tek üyeli gruptur.
5. **Yeniden değerlendirme:** yeni sistem, sahip değişikliği, taşıma, sınıf değişikliği, güvenlik olayı.

### Kararlardan türeyen ayrıntılar

**Varsayılan 5×5 seviye tablosu** (bugünkü 15/8 sınırı ve K5 tabanı; yönetim değiştirebilir):

| Etki \ Olasılık | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| 5 | Orta | Yüksek | Yüksek | Yüksek | Yüksek |
| 4 | Düşük | Orta | Orta | Yüksek | Yüksek |
| 3 | Düşük | Düşük | Orta | Orta | Yüksek |
| 2 | Düşük | Düşük | Düşük | Orta | Orta |
| 1 | Düşük | Düşük | Düşük | Düşük | Düşük |

**Kabul makamı:** Yüksek veya artık etki 5 → risk sahibi ve üst yönetim; diğerleri → risk sahibi (27001 ve 27701 6.1.3). 42001'de olağan makam belirlenen yönetim, Yüksek seviyede üst yönetim. Diğer yöntemlerin karşılığı: 45001 L matrisi Önemsiz ve Kabul Edilebilir → Düşük, Orta → Orta, Önemli ve Tolere Edilemez → Yüksek; Fine-Kinney Katlanılabilir ve Olası → Düşük, Önemli → Orta, Esaslı ve Tolere Edilemez → Yüksek.

**Yöntem belgeleri** (eski sistemde başka anlamı olan numaralar atlandı):

| Standart | Belge | Durum |
|---|---|---|
| 27001 | `YS-BG-PR-23` Bilgi Güvenliği Risk Değerlendirme Yöntemi | yeni |
| 27701 | `YS-KV-PR-22` Kişisel Veri Risk Değerlendirme Yöntemi | yeni |
| 42001 | `YS-YZ-PR-17` YZ Risk Değerlendirme Yöntemi | yeni |
| 20000-1 | `YS-HY-PR-18` Hizmet Riski Değerlendirme Yöntemi; risk formu `YS-HY-FR-16` | yeni |
| 22301, 14001, 45001 | `YS-İS-PR-03`, `YS-ÇY-PR-03`, `YS-İG-PR-03` | var, güncellenir |

**Kayıt numaraları:** varlık grubu `VG-01`, işleme faaliyeti `İF-01`, YZ sistemi `YZ-01`, etki değerlendirmesi `ED-01`, BIA faaliyeti `FA-01`, hizmet `HZ-01`; risk `R-BG-001`, `R-KV-001`, `R-YZ-001`, `R-İS-001`, `R-HY-001`.

**42001 geri çevrilemez zarar (onaylandı):** şiddet 4 veya 5 ve zarar geri çevrilemezse seviye bir basamak yükselir. Kırılgan grupla birlikte toplam yükseltme yine bir basamaktır.

**45001 tabanı:** L matrisinde şiddet 5, Fine-Kinney'de şiddet 15 ve üstü (kalıcı hasar, ölüm) en az "Orta" / "Önemli" çıkar.

## 1. Öneri

1. **Envanterler ayrı kalsın, numarayla bağlansın.** Varlık, işleme faaliyeti ve YZ sistemi farklı soruları yanıtlar. Tek dev tablo çoğu hücresi boş satırlar üretir.
2. **Risk tek kayıtta toplansın.** 27001, 27701 ve 42001 riskleri aynı sayfada durur; "Kapsam" sütunu standardı gösterir. Aynı olay üç kez yazılmaz.
3. **Bağ yalnız risk satırında yazılsın.** "Kaynak No" alanı VG, İF veya YZ numarası alır. Envanterdeki risk sayısı formülle gelir.
4. **Yöntem tek belge olsun:** `YS-PR-01`. Etki ölçütleri standarda göre ek bölümlerde durur. 14001 ve 45001 kendi yöntemini korur.
5. **Etki değerlendirmeleri ayrı kayıt kalsın.** DPIA, YZ etki değerlendirmesi ve BIA riskin yerine geçmez, riske kaynak olur.
6. **Önce formül hataları düzelsin.** Bölüm 3'tekiler bugünkü formlarda yanlış veya boş sonuç veriyor.

## 2. Bağ şeması

```
Süreç (SR) ─┬─ Varlık grubu (VG) ───────┐
            ├─ İşleme faaliyeti (İF) ───┼─→ Risk (R) ─→ Kontrol ─→ SoA satırı
            └─ YZ sistemi (YZ) ─────────┘      ↑
                 │  İF ─→ VG, YZ ─→ İF, VG     │
                 └─ Etki değerlendirmesi (ED) ─┘
```

- Risk satırı bir veya birkaç kaynak numarası taşır: `YZ-02, İF-01`.
- Bir risk belirli bir varlığa bağlı değilse kaynak olarak süreç numarası yazılır.
- 22301'de faaliyet, 20000-1'de hizmet numarası aynı "Kaynak No" alanına girer.

## 3. Mevcut formlardaki hatalar

| Form | Girdi | Bugünkü sonuç | Kanıt |
|---|---|---|---|
| `YS-KV-FR-05` | Olasılık 5, kişi etkisi 5, kuruluş etkisi boş | Genel seviye boş kalıyor | [D] |
| `YS-KV-FR-05` | Kırılgan grup "Evet", kişi etkisi boş, 1×1 | "Yüksek" | [D] |
| `YS-YZ-FR-04` | Şiddet 5, olasılık 1, geri çevrilemez | "Düşük" | [D] |
| `YS-YZ-FR-04` | Kitle büyüklüğü | Hiçbir formülde kullanılmıyor | [O] |
| `YS-BG-FR-03` | Kabul eşiği | Hücre boş; seviye 15 ve 8'i sabit kullanıyor | [O] |
| `YS-BG-FR-03` | Artık risk | Puanı var, seviyesi yok | [O] |
| `YS-HY-LS-08` | SLA 8, OLA 6, UC boş | "OK" | [D] |
| `YS-İG-LS-02` | Yasal etki 3, diğerleri boş, olasılık 5 | 15, "Düşük" | [D] |
| `YS-ÇY-LS-01` | Skor boş, yükümlülük ve şikâyet "Hayır" | "Önemsiz" | [O] |
| `YS-KV-LS-01` | Hukuki sebep listesi | m.6/2 yürürlükten kalktı; m.6/3 artık (a)–(g) bentlerinden oluşuyor | [D] |

**Açılır liste uzunluğu:** Dokuz setin formları tarandı. Üç liste 255 karakteri aşıyor: `YS-KV-LS-01` (326), `YS-KV-LS-06` (275), `YS-İG-LS-11` (314). `YS-KV-LS-01` denendi: dosya Excel'de açılıyor ve liste duruyor. Bu bir arıza değil. Yine de liste ayrı bir sayfadan okunmalı; böylece uzunluk sınırına bağlı kalmaz.

**Hata sayılmayan nokta:** "Etki 5, olasılık 1 = Düşük" tek başına yanlış değil. NIST SP 800-30 tablosu da çok düşük olasılıkta düşük sonuç verir [D]. Bu bir politika seçimidir; bugün seçim yazılı değil.

## 4. Standart × form

**Z** zorunlu dayanağı var · **Ö** önerilen · **İ** isteğe bağlı. Madde bağları açık içindekiler ve mevcut skill referanslarına dayanır; alan düzeyindeki zorunluluk [T].

| Standart | Kayıt | Z | Ö | İ |
|---|---|---|---|---|
| 27001 | Varlık envanteri (A.5.9) | No, varlık veya grup, sahip | Süreç No, G/B/E, sınıf, konum, kişisel veri, tedarikçi | Marka, seri no (teknik listede) |
| 27001 | Risk (6.1.2, 6.1.3, 8.2, 8.3) | Senaryo, G/B/E, sahip, olasılık, etki, seviye, karar, kontroller, plan onayı, artık risk kabulü | Kaynak No, açıklık, kabul makamı | Tehdit kataloğu kodu |
| 27701 | İşleme envanteri (A.1.2.9, A.2.2.7) | Amaç, hukuki sebep, veri kategorisi, **alıcı grubu**, kişi grubu, azami süre, yurt dışı aktarım, tedbirler (Sicil Yönetmeliği m.4 [D]) | Süreç No, VG No, rol, etki değerlendirmesi No | Toplama yöntemi |
| 27701 | İşleyen kaydı | Adına işlenen veri sorumlusu, işleme türü [T] | Talimat veya sözleşme No, alt işleyen | – |
| 27701 | DPIA (A.1.2.6) | Faaliyet, gereklilik ve ölçülülük, kişiye risk, önlem | Kişi görüşü, karar, tekrar tarihi | Kişi sayısı |
| 42001 | YZ sistem envanteri | Sistem, amaç, rol, sahip, kaynaklar [T] | Süreç No, İF No, özerklik, yasak kullanım, sağlayıcı, aşama | Model ayrıntısı |
| 42001 | YZ riski (6.1.2, 8.2) | 27001 ile aynı omurga; G/B/E yerine YZ hedefi | Kişi etkisi, ED No | – |
| 42001 | Etki değerlendirmesi (6.1.4, 8.4 [D]) | Birey, grup ve topluma etki; sonuç kaydı | Fayda, geri çevrilebilirlik, kitle, insan gözetimi | AB YZ Yasası m.27 alanları (yalnız kapsamdaysa) |
| 22301 | BIA (8.2.2 [D]) | Faaliyet, zamana göre etki, MTPD, RTO, kaynaklar | RPO, MBCO, bağımlılık, onay | Zirve dönem |
| 22301 | Süreklilik riski (8.2.3 [D]) | Kesinti senaryosu, seviye, karar | Kaynak No, strateji No | – |
| 20000-1 | Hizmet kataloğu (8.2.4), KÖ (8.2.6) | Hizmet, KÖ türü, **tanım**, ilişki, durum | VG No | Garanti bitişi |
| 20000-1 | Hizmet riski (6.1) | Bugün sette yok; ortak risk kaydına "HY" kapsamı eklenir | – | – |

## 5. Değişiklik listesi

| İşlem | Ne | Neden |
|---|---|---|
| **Ekle** | Senaryo cümlesi: kaynak, olay, sonuç | Etki puanının gerekçesi görünür |
| **Ekle** | Kaynak No, G/B/E, kabul makamı | Serbest metin bağı kopuyor |
| **Ekle** | Plan onay tarihi ve artık kabul tarihi, ayrı ayrı | Plan onaylanmış ama artık risk kabul edilmemiş olabilir |
| **Ekle** | 27701 ve 42001'e "Reddedildi" | Bugün ret kaydedilemiyor |
| **Ekle** | Alıcı grubu; işleyen için "Adına İşlenen" | Yönetmelik tanımı; veri işleyen rolü |
| **Ekle** | Uyarı sütunu | Olmayan numara, eksik puan ve eksik tarih görünür |
| **Ekle** | SoA'da kontrol kaynağı (Ek A / diğer) | Ek A dışı kontrol yazılacak yer yok |
| **Ekle** | Yıllık onaylı risk kopyası | Satırın üstüne yazılınca geçmiş kayboluyor |
| **Çıkar** | Envanterlerdeki elle yazılan "İlgili Riskler" | Aynı bağ iki yerde tutuluyor |
| **Taşı** | Varlık envanterindeki saklama süresi → işleme envanteri ve saklama tablosu | Süre veriye aittir, cihaza değil |
| **Taşı** | Açıklık, mevcut kontrol, tarihler → baskı dışı sütunlar | 22–29 sütun A4'te okunmuyor |
| **Düzelt** | Seviye, sabit sayı yerine matris tablosundan okunur | Eşik değişince sonuç da değişir |
| **Düzelt** | Eksik puan boş veya "OK" değil, "EKSİK" yazar | Eksik veri uygun görünmesin |
| **Düzelt** | Olasılık tanımı bütün setlerde aynı | 5, 27001'de aylık; 9001'de haftalık |
| **Düzelt** | KVKK m.6 seçenekleri | Güncel m.6/3 bentleri |

## 6. Ortak yöntem: `YS-PR-01`

1. Terimler, roller ve hangi olayda yeniden değerlendirme yapılacağı
2. Senaryo yazma kuralı ve kaynak numarası
3. Ortak olasılık ölçeği
4. 5×5 matris; her hücrenin seviyesini yönetim onaylar
5. Kabul: Düşük → risk sahibi; Orta → risk sahibi, gerekçeyle; Yüksek veya etki 5 → üst yönetim
6. İşleme planı, plan onayı, uygulama sonrası artık risk ve kabulü
7. **Ek BG:** G/B/E ve kuruluşa etki · **Ek KV:** kişiye etki, DPIA tetikleri · **Ek YZ:** birey, grup ve toplum; insan gözetimi · **Ek İS:** süreye bağlı etki · **Ek HY:** hizmet etkisi
8. 9001 ve 10002 aynı matrisi kullanabilir. 14001 önem ölçütü ve 45001 L matrisi veya Fine-Kinney ayrı kalır; yalnız roller ve gözden geçirme takvimi ortaktır.

**Kişi ve kuruluş etkisi:** ayrı puanlanır, toplanmaz. Satır seviyesi yüksek olana göre belirlenir. Kuruluşa etkisi küçük diye kişiye ağır zarar gizlenmez.

## 7. İyi uygulama örnekleri

| Örnek | Ne alıyoruz | Koşul |
|---|---|---|
| [Bilgi ve İletişim Güvenliği Rehberi v1.1, 2026](https://cdn.siberguvenlik.gov.tr/public/docs/bg_rehber.pdf), s. 21–26 | Altı ana başlık, **varlık grubu** düzeyinde envanter, 3 dereceli kritiklik | CC BY 4.0 [D] |
| [İrlanda DPC işleme kaydı](https://dataprotection.ie/sites/default/files/uploads/2023-04/Records%20of%20Processing%20Activities%20%28RoPA%29%20under%20Article%2030%20GDPR.pdf) | Zorunlu ve duruma bağlı sütunların renkle ayrılması, risk kaydı referansı | Lisans görülmedi; yalnız yapı fikri |
| [CNIL PIA şablonları](https://www.cnil.fr/sites/cnil/files/atoms/files/cnil-pia-2-en-templates.pdf) | Önlemden önce ve sonra ayrı ciddiyet ve olasılık | Lisans görülmedi; yalnız yapı fikri |
| [Microsoft RAI etki şablonu](https://msblogs.thesourcemediaassets.com/sites/5/2022/06/Microsoft-RAI-Impact-Assessment-Template.pdf) | Birim "sistem × amaçlanan kullanım"; fayda ile zarar yan yana | Lisans görülmedi; yalnız yapı fikri |
| [NHS England BIA](https://www.england.nhs.uk/wp-content/uploads/2014/03/app-3-1-bia-template-0314.pdf) | Etki ağırlıklı matris, kaynak ihtiyacı tablosu | Lisans görülmedi; yalnız yapı fikri |
| [NIST SP 800-30r1](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-30r1.pdf) | Matris tablosu; bireye zararın ayrı etki türü olması | ABD kamu yayını |
| [Kanada AIA](https://www.canada.ca/en/government/system/digital-government/digital-government-innovations/responsible-use-ai/algorithmic-impact-assessment.html) | Ham etki ile azaltımın ayrı tutulması | Yalnız Sonnet açabildi |

## 8. Küçük ve büyük firma

- **Küçük firma:** varlık **grubu** kaydedilir. 14 dizüstü bilgisayar tek satırdır; seri numaraları BT listesinde kalır.
- **Çok süreçli firma:** aynı sütunlar kullanılır, satırlar süreç numarasına göre süzülür. Gruplar sahip, konum veya koruma ihtiyacı farklıysa ayrılır.
- **Baskı:** en çok 14–16 sütunlu sayfa ve seçilen risk için tek sayfalık kart.
- Ölçüt satır sayısı değildir: her kapsam içi süreç en az bir envanter kaydına bağlı olmalı, her yüksek riskin onaylı planı bulunmalıdır.

## 9. Örnek Excel

Kurgusal firma: 5 süreç, 5 varlık grubu, 3 işleme faaliyeti, 2 YZ sistemi, 3 etki değerlendirmesi, 6 risk. Dosya kodu (`YS-FR-07`) geçicidir.

Gerçek Excel'de denendi [D]: dokuz sayfada hata hücresi yok. Olmayan numara, boş kişi etkisi ve silinen kabul tarihi uyarı veriyor. Artık etki 5 olunca kabul makamı "Genel Müdür" oluyor. Matriste bir hücre değişince risk seviyesi değişiyor.

**Örneğin sınırları:** risk ve envanter formülleri 60. satıra kadar sayar. Yıllık kopya, SoA bağı, BIA ve hizmet kaydı örnekte yok.

## 10. Danışman kararları

| No | Karar | Öneri | Diğer seçenek ve bedeli |
|---|---|---|---|
| K1 | Envanter yapısı | Ayrı sayfalar, ortak numara | Tek tablo: tek yerde görünür, çok boş hücre |
| K2 | Dosya düzeni | İki veya daha çok teknik standart varsa tek Excel dosyası | Ayrı dosyalar: erişim yetkisi kolay ayrılır, formül bağı kurulamaz |
| K3 | Risk kaydı | 27001, 27701, 42001, 22301 ve 20000-1 için tek kayıt | Standart başına kayıt: denetimde ayrı sunulur, aynı risk tekrarlanır |
| K4 | Varlık düzeyi | Varlık grubu | Tek tek varlık: ayrıntılı, güncel tutması zor |
| K5 | En ağır etki | Etki 5 en az "Orta" ve üst yönetim kabulü | Yalnız çarpım: basit, nadir ama ağır riski gizler |
| K6 | Kişi etkisi | Ayrı puan, seviye yüksek olana göre | Tek puan: kişiye zarar görünmez |
| K7 | Yöntem | Tek `YS-PR-01` ve standart ekleri | Ayrı prosedürler: ölçekler zamanla ayrışır |
| K8 | Formül hataları | Yapıdan bağımsız, ilk iş olarak düzeltilsin | Yeni yapıyla birlikte: hatalar o zamana kadar kalır |

## 11. İki modelin ayrıştığı ve hakemlik sonucu

| Konu | Sonuç |
|---|---|
| 42001 etki değerlendirmesinin maddesi | Sonnet doğru: 6.1.4 ve 8.4. 8.2 risk değerlendirmesidir [D] |
| 20000-1 formundaki 8.2.3 atfı | Form doğru, değişmeyecek [D] |
| 45001 aralıklarında 7, 14, 21 eksik | Hata değil; 5×5 çarpımında bu değerler oluşmaz |
| FR-05 çift puanı "doğru, korunsun" | Fikir doğru, formül hatalı [D] |
| Hukuki sebep listesi kesik | Kesik değil; ajanlara verdiğim özet kısaydı. Hukuki içerik ise eski [D] |
| Envanterdeki "İlgili Riskler" | Sonnet "çıkar", Qwen "formülle göster" dedi. İkisi birleşti: elle yazma kalkar, sayı formülle gelir |
| G/B/E sütunu | Sonnet "şart", Qwen "uygulama seçimi" dedi. Öneri iki durumda da aynı; şart olup olmadığı [T] |

İkinci turun sonunda yedi ana soruda iki model aynı yöne geldi. Karar değiştiren bir ayrılık kalmadığı için üçüncü tur yapılmadı.

**Qwen'in son turda eklediği, karara bağlanacak küçük konular (önerim: uygulama planına girsin):**
- Bir kontrol birden çok riski karşılar; SoA'daki "İlgili Risk No" çok değerli olmalı.
- Olay ve şikâyet kayıtlarına "Etkilediği Risk No" eklenmeli; olasılık puanı gerçek olaylarla sınanır.
- 27001 setinde fırsatlar için yer yok; ortak risk kaydına "Tür: Risk / Fırsat" eklenebilir.
- Kuruluş YZ **sağlayıcısıysa** AB YZ Yasası'nın sağlayıcı yükümlülükleri ayrı ek ister [T].
- 27701:2025'e geçiş takvimi araştırılmadı.

## 12. Danışman teyidi gerekenler

27001 (6.1.2, 6.1.3), 42001 (6.1.2–6.1.4, Ek A.4, A.5, B.4, B.5), 27701:2025 (6.1.3, A.1.2.6) ve 22301 (8.2.2) danışmandaki standart metinlerinden okundu; formlar buna göre düzeltildi. 27002 5.9 varlıkların tek listede tutulmasını şart koşmuyor. Açık kalanlar:

| Kaynak | Soru |
|---|---|
| AB YZ Yasası | 2026/1744 sayılı değişiklikle Ek III 02.12.2027, Ek I 02.08.2028; artificialintelligenceact.eu'dan okundu, belirli bir firmaya uygulanıp uygulanmadığını hukuk doğrular |

20000-1:2018 6.1.2 ve 8.2.6 25.12.2026'da standart metninden okundu. Risk formuna "Müşteriye Etkisi", KÖ listesine "KÖ Tipleri" sayfası eklendi.

## 13. Açılamayan kaynaklar

- EUR-Lex, ISO ve ICO sayfaları. KVKK sitesi de açılmadı; Kanun metni mevzuat.gov.tr'den okundu.
- [KVKK Kişisel Veri İşleme Envanteri Hazırlama Rehberi](https://www.kvkk.gov.tr/SharedFolderServer/CMSFiles/224af10e-ff71-4cc9-9e18-c6c142f8da05.pdf): örnek envanter eki var. Uygulamadan önce danışmanın tarayıcıdan indirmesi yararlı olur.
- 27005, 42001, 22301, 20000-1, 42005 ve 27701 için yalnız açık önizlemeler görüldü. 42005 ve 27701 önizlemeleri son taslak metindir.
