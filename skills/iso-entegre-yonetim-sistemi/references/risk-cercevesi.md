# Ortak Risk Çerçevesi

## İçindekiler

- 1. Ne ortak, ne standarda özgü
- 2. Seviye ve kabul yetkisi
- 3. Riskler nasıl belirlenir: beş adım
- 4. İyi risk cümlesi
- 5. Numara ve bağ düzeni
- 6. Yeniden değerlendirme ve onaylı kopya
- 7. YS-PR-01 içeriği

---

## 1. Ne ortak, ne standarda özgü

Her standardın envanteri, risk formu, etki ölçütü ve hesabı ayrıdır. Riskler tek dosyada toplanmaz.

| Ortak (`YS-PR-01`) | Standarda özgü (yöntem belgesi ve form) |
|---|---|
| Seviye adları, seviyeye göre kabul makamı | Etki ölçütleri ve tanımları |
| Roller, gözden geçirme takvimi | Hesap yöntemi (5×5 tablo, L matrisi, Fine-Kinney, boyut puanı) |
| Numara düzeni, atıf kuralı | Envanter alanları ve risk formu sütunları |
| Beş belirleme adımı | Standarda özgü sorular (`references/risk-sorulari.md`) |

Yöntem belgesi: 27001 `YS-BG-PR-23`, 27701 `YS-KV-PR-22`, 42001 `YS-YZ-PR-17`, 20000-1 `YS-HY-PR-18`, 22301 `YS-İS-PR-03`, 14001 `YS-ÇY-PR-03`, 45001 `YS-İG-PR-03`. 9001, 10002 ve 50001'de yöntem, formun "Yöntem" sayfasındadır.

**Tek standart varsa** çerçeve ve yöntem `YS-PR-01` içinde birleşir, ayrı yöntem belgesi açılmaz. İkinci standart eklenince yöntem kendi belgesine taşınır ve iki belge birlikte revize edilir.

## 2. Seviye ve kabul yetkisi

27001, 27701, 42001, 22301 ve 20000-1 aynı seviye tablosunu kullanır (`scripts/ys_risk.py`, formda "Seviye Tablosu" sayfası). Tabloyu üst yönetim onaylar.

- Etkiler toplanmaz ve ortalaması alınmaz; en yükseği seviyeyi belirler.
- Etki 5, en düşük olasılıkta bile en az Orta sayılır.
- Puanı yarım bırakılan satır "Düşük" görünmez, `EKSİK` yazar.

| Seviye | Kabul makamı | Beklenen |
|---|---|---|
| Yüksek | Risk sahibi ve Üst yönetim | Önlem planı ve termin; kabul ediliyorsa yazılı gerekçe |
| Orta | Risk sahibi | Önlem veya gerekçeli kabul |
| Düşük | Risk sahibi | İzleme |
| Artık etkisi 5 olan her risk | Risk sahibi ve Üst yönetim | Seviyesi Düşük veya Orta çıksa da yazılı kabul |

**Onayı kim verir?** 27001 ve 27701'de önlem planını risk sahibi onaylar, artık riski de risk sahibi kabul eder (6.1.3). Yüksek seviyede üst yönetimin onayı buna eklenir; risk sahibinin onayı kalkmaz. Formda iki tarih de yazılır. 42001'de onay ve kabul, kuruluşun belirlediği yönetimden alınır (6.1.3). Formda "Belirlenen yönetim" yazar; bunun hangi rol olduğunu `YS-YZ-PR-17` söyler. Yüksek seviyede bu makam üst yönetimdir.

**Kırılgan grup (27701, 42001).** "Evet" yalnız zarar, taraflar arasındaki güç farkından doğuyorsa seçilir ve seviye bir basamak yükselir. Örnek: çalışan, işten çıkarılma kaygısıyla izlemeye itiraz edemez. Kişinin çocuk, yaşlı, engelli veya çalışan olması ayrıca "Özel Korunma Gerektiren Kişi" sütununa yazılır. Bu bilgi seviyeyi tek başına değiştirmez, fakat özel ihtiyacın nasıl karşılandığı açıklanır. Kırılgan grup cevabı "Hayır" ise nedeni de aynı yere yazılır.

Diğer yöntemlerin karşılığı yalnız kabul yetkisi içindir, puan çevrilmez:

| Yöntem | Düşük | Orta | Yüksek |
|---|---|---|---|
| 45001 L matrisi | Önemsiz, Kabul Edilebilir | Orta | Önemli, Tolere Edilemez |
| 45001 Fine-Kinney | Katlanılabilir, Olası | Önemli | Esaslı, Tolere Edilemez |

**9001, 10002 ve 50001** bu tabloyu kullanmaz: formdaki "Yöntem" sayfasında olasılık × etki puanı ve eşikleri yazar. 14001 ve 45001 kendi yöntem belgesindeki ölçeği kullanır. Projede 27001, 27701, 42001, 22301 veya 20000-1 yoksa hiçbir belge aşağıdaki işaretleri taşımaz; yöntem metni formdaki eşikleri anlatır.

**Belgeye tabloyu elle yazma.** Kaynak `.md` dosyasında işaret tek başına bir satıra yazılır; `render.py` tabloyu formla aynı kaynaktan basar. `.json` içinde tablo tanımlanmaz.

| İşaret | Basılan tablo |
|---|---|
| `{{tablo:risk_olasilik}}` | Olasılık tanımları |
| `{{tablo:risk_etki}}` | Standardın etki tanımları |
| `{{tablo:risk_seviye}}` | Olasılık × etki seviye tablosu |
| `{{tablo:risk_kabul}}` | Seviye ve kabul makamı |

- Seviye tablosunu kullanan standardın yöntem belgesi dört işareti de taşır.
- Seviye tablosunu kullanan bir standart varsa `YS-PR-01`, `risk_olasilik`, `risk_seviye` ve `risk_kabul` işaretlerini taşır.
- Birden çok risk standardı varsa her birinin yöntem belgesi plana yazılır.
- `render.py` ve K3 `--profil` ile çalıştırılır. K3 şunları reddeder: eksik işaret, elle yazılmış seviye tablosu, puan aralığı, "Kritik" gibi ek seviye değeri, farklı etki 5 kuralı.
- **Etki 5 eşikleri:** Firmanın Etki 5 için somut eşikleri önce `proje_profili.json` dosyasındaki `risk_etki5_esikleri` alanına (`olay` ve senaryoda aranacak sözcük kökleri `anahtar`) yazılır. Yöntem belgesinde her eşiğin `olay` metni aynen kullanılır; risk formundaki `Kuruluşa Etki` puanları bu eşiklere göre verilir. K3 belgedeki eşik ile profili, K4 taraması (kural 30) senaryodaki eşik ile form puanını karşılaştırır.

## 3. Riskler nasıl belirlenir: beş adım

Hazır risk listesi kullanılmaz ve hedef risk sayısı verilmez. Riskler standarda ve firmanın faaliyet alanına göre çıkarılır.

1. **Firma verisi.** Profil, süreç kartları, envanterler, son iki yılın olay, şikâyet, uygunsuzluk ve ramak kala kayıtları okunur. Sözleşme ve müşteri denetimi şartları eklenir.
2. **Standarda özgü sorular.** `references/risk-sorulari.md` her süreç ve envanter kaydı için sorulur. "Evet" yanıtı risk değildir; araştırılacak yeri gösterir. Yapay zekâ bileşenleri için ayrıca "Bu bileşen yarın kapansa veya değişse ne olur?" diye sorulur.
3. **Sektör araştırması.** Firmanın faaliyet alanı için kurum duyuruları, kurul kararları, sektör raporları ve yaşanmış olaylar aranır. Her aday risk bağlantı ve tarih taşır. Aramaya firma adı, müşteri adı veya iç bilgi yazılmaz.
4. **Süreç sahibi teyidi.** Aday riskler sahibine "Var / Yok / Farklı" diye sorulur. "Yok" yanıtının gerekçesi, "Farklı" yanıtının düzeltmesi yazılır. Teyitsiz aday risk formuna geçmez. Liste `scripts/risk_aday.py` ile basılır; bir turda en çok 15 aday sorulur.
5. **Kapsama kontrolü.** Her süreç, kritik varlık grubu, işleme faaliyeti ve yapay zekâ sistemi en az bir riske bağlıdır veya envanterde "Risk Görülmedi Gerekçesi" doludur.

## 4. İyi risk cümlesi

Cümle üç şeyi söyler: hangi zayıflık veya durum (kaynak), ne olur (olay), kime ve neye zarar verir (sonuç).

**Özgüllük sınaması:** firma adını çıkar. Cümle başka bir firmaya da aynen uyuyorsa yeniden yaz. Sistem, ürün, yer, sözleşme veya süreç adı geçmeyen cümle genellikle bu sınamadan kalır.

Tek sözcüklük tehdit adı (saldırı, arıza, hata) risk cümlesi değildir. Aynı kaynak ve aynı sonuca götüren iki satır birleştirilir; önlemi veya sahibi farklıysa ayrı kalır.

## 5. Numara ve bağ düzeni

| Kayıt | Numara |
|---|---|
| Varlık grubu / işleme faaliyeti / yapay zekâ sistemi | `VG-01` / `İF-01` / `YZ-01` |
| YZ bileşeni / veri seti / model sağlayıcı (42001) | `BL-01` / `VS-01` / `SG-01` |
| Etki değerlendirmesi: 27701 / 42001 | `ED-KV-01` / `ED-YZ-01` |
| BIA faaliyeti / hizmet | `FA-01` / `HZ-01` |
| Risk | `R-BG-001`, `R-KV-001`, `R-YZ-001`, `R-İS-001`, `R-HY-001` |

- Dosyalar numarayla bağlanır; bir dosyadan diğerine formülle değer çekilmez. Kırık numarayı, risk veya gerekçesi olmayan envanter satırını ve firmaya özgü olmayan senaryoyu tarama adımı bulur (kural 23–25). Aynı olgu iki kayıtta farklı yazılmışsa (yurt dışı aktarım, saklama, etki değerlendirmesi, risk bağı, beyandaki faaliyet listesi, tedarikçi) tarama uyarır (kural 29). Bir `R-KV` satırı birden çok `R-BG` satırının karşılığı olabilir; `İlgili Risk No` sütununda bunlardan birine dönmesi yeter. Saklama tablosunda `İF-01–İF-05` gibi aralık ve "Tümü" okunur.
- Her standardın etki değerlendirmesi kendi formunda ve kendi numara sırasındadır. Faaliyet hem kişisel veri hem yapay zekâ içeriyorsa iki değerlendirme de yapılır ve `İlgili ED No` ile bağlanır. Önlemin sorumlusu ve termini iki formda da yazılmaz; risk formundaki satırda durur.
- Numara ön ekleri İngilizce sette de değişmez.
- Silinen kaydın numarası yeniden kullanılmaz.
- Bir olay birden çok standardı ilgilendiriyorsa her formda kendi etkisiyle ayrı satır açılır ve satırlar `İlgili Risk No` ile bağlanır. Ortak önlem ve termin yalnız bir satırda yazılır; diğer satır ona atıf verir. Olasılık ve kuruluşa etki puanı bütün satırlarda aynıdır; birden çok satıra bağlıysa en yüksek puan alınır. Farklı puan verilecekse olay da farklıdır ve senaryoda açıklanır.
- Mevcut önlem sütununa yalnız bugün çalışan ve kaydı gösterilebilen önlem yazılır. Planlanan önlem termini olan risk satırındadır.
- Yüksek riskte asıl önlem bitene kadar ne yapılacağı `Geçici Önlem` sütununa yazılır. Etki puanı düşüyorsa veya artık seviye Yüksek kalıyorsa nedeni `Artık Puan Gerekçesi` sütunundadır.

### Etki değerlendirmesi hangi standartta var?

| Standart | Sorduğu soru | Form |
|---|---|---|
| 27701 (A.1.2.6) | Bu veriyi işlemek gerekli ve ölçülü mü, kişiye ne zarar verebilir? | `YS-KV-FR-03` |
| 42001 (6.1.4, 8.4, A.5) | Bu sistem kişilere, gruplara ve topluma ne yarar ve zarar getirir? | `YS-YZ-FR-04` |
| 22301 (8.2.2) | Bu faaliyet durursa zaman geçtikçe ne olur? | `YS-İS-FR-02` |
| 27001, 20000-1 | Ayrı bir etki değerlendirmesi istemez | Etki ölçütü risk formunda ve yöntem belgesindedir |
| 14001, 45001 | Çevre boyutu ve tehlike değerlendirmesi bu işi görür | Kendi formu |

Etki değerlendirmesi zararı ve nedenini açıklar. Risk formu aynı zararı puanlar, önlemi, sorumluyu ve kabulü taşır. Etki değerlendirmesinde bulunan Orta ve Yüksek zararlar risk formunda satır olur.

### Yeni bir iş başlarken hangi sırayla doldurulur?

Yöntem belgesine bu sıra, haber verme süresi ve firmadan bir örnekle yazılır. Süreç sahibi hangi formu ne zaman dolduracağını buradan öğrenir.

| Sıra | Kayıt | Kim yazar |
|---|---|---|
| 1 | İşleme envanteri: faaliyet eklenir veya güncellenir | Süreç sahibi |
| 2 | YZ varsa sistem envanteri ve bileşenler | Süreç sahibi ve teknik sorumlu |
| 3 | Gizlilik ön değerlendirmesi, gerekiyorsa değerlendirme | Yönetim sistemi sorumlusu |
| 4 | YZ varsa etki değerlendirmesi | Süreç sahibi ve yönetim sistemi sorumlusu |
| 5 | Çıkan riskler | Risk sahibi |

Yöntemin kapsamı envanterdeki bütün sistemlerdir; bugünkü sistemlerin adları örnek olarak verilir. Böylece yeni sistem kapsam dışında kalmaz. Yayın koşulları tamamlanmadan kullanılan sistem için kapsamı, bitiş tarihi ve durdurma koşulu yazılı bir pilot kararı istenir.

## 6. Yeniden değerlendirme ve onaylı kopya

Risk formu yılda en az bir kez ve şu durumlarda yeniden değerlendirilir: yeni süreç, ürün, sistem, tedarikçi veya yer; önemli olay veya ihlal; mevzuat veya sözleşme değişikliği; iç tetkik veya dış denetim bulgusu; envanterde yeni kayıt.

Form canlı kayıttır. Yıllık değerlendirme bitince o günkü hâli onaylı kopya (PDF) olarak saklanır; denetçi yıllar arasındaki değişimi buradan görür. Risk işleme planının onayı ile artık riskin kabulü iki ayrı tarihtir.

## 7. YS-PR-01 içeriği

En çok 2–3 sayfa: amaç ve kapsam; seviye tablosu ve kabul yetkisi (bölüm 2); roller; beş belirleme adımı (bölüm 3); numara ve atıf düzeni (bölüm 5); yeniden değerlendirme (bölüm 6); yöntem belgelerinin listesi. Etki ölçütleri bu belgeye yazılmaz. Tek standartta etki ölçütleri ve hesap, "Yöntem" bölümü olarak eklenir.
