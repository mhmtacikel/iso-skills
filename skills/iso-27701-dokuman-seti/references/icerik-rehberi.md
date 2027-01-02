# İçerik Rehberi — Kalite Çıtası ve Örnek Metinler

## İçindekiler

- 1. Kapsam beyanı
- 2. İşleme envanteri satırı
- 3. Hukuki sebep ifadesi
- 4. Aydınlatma metni
- 5. DPIA eşiği ve kaydı
- 6. Saklama süresi
- 7. Veri ihlali kaydı
- 8. İlgili kişi başvurusu
- 9. `[DOLDURULACAK]` ve `[ÖRNEK]`
- 10. Ton kontrolü

Her örneğin zayıf ve güçlü sürümü verilmiştir. Zayıf sürümler gerçek
denetimlerde bulgu almış kalıplardır.

---

## 1. Kapsam beyanı

**Zayıf:** "Şirketimizde işlenen tüm kişisel veriler KVYS kapsamındadır."

**Güçlü (2025, her iki rol):**
> Bu kişisel veri yönetim sistemi, ACME İnsan Kaynakları A.Ş.'nin İstanbul
> Ümraniye Merkez Ofisi'nde;
>
> - **veri sorumlusu** sıfatıyla kendi çalışanları, iş başvurusu yapan adaylar,
>   tedarikçi çalışanları ve ziyaretçilerine ait kişisel verilerin işlenmesi,
> - **veri işleyen** sıfatıyla kurumsal müşterileri adına yürüttüğü bordro ve
>   özlük yönetimi hizmeti kapsamında müşteri çalışanlarına ait kişisel
>   verilerin işlenmesi
>
> faaliyetlerini kapsar. Kapsanan işleme faaliyetleri YS-KV-LS-01 Kişisel Veri
> İşleme Envanteri Rev. 02'de listelenmiştir.
>
> **Kapsam dışı:** Grup şirketi ACME Bilişim A.Ş. adına yürütülen faaliyetler,
> ayrı tüzel kişilik ve ayrı veri sorumlusu olması nedeniyle kapsam dışıdır.
>
> Uygulanabilirlik Beyanı YS-LS-03 Rev. 01 geçerlidir.

**Güçlü (2019 ek cümlesi):**
> Bu KVYS, YS-BG-PL-00 Rev. 03 ile tanımlanan bilgi güvenliği yönetim sisteminin
> bir uzantısı olup, kapsamı BGYS kapsamı içinde kalmaktadır.

Rolü **faaliyet grubuyla birlikte** yazmak 27701'e özgüdür ve denetçinin ilk
sorusunu peşinen yanıtlar.

---

## 2. İşleme envanteri satırı

**Zayıf:** `İK | Çalışan verileri | Özlük | Süresiz`

Rol yok, hukuki sebep yok, saklama dayanağı yok, "süresiz" saklama KVKK m.4/2-d
ile çelişir.

**Güçlü:**

| Alan | Değer |
|---|---|
| İF No | İF-12 |
| Süreç No | SR-07 |
| Faaliyet Adı | Çalışan özlük dosyasının oluşturulması ve yönetimi |
| Kuruluşun Rolü | Veri sorumlusu |
| İlgili Kişi Grubu | Kadrolu çalışanlar (istihdam süresi boyunca ve sonrasında) |
| Veri Kategorileri | Kimlik, iletişim, özlük, finans (banka/IBAN), eğitim, aile durumu (AGİ için) |
| Özel Nitelikli | Var — sağlık (işe giriş muayene raporu, rapor kayıtları) |
| İşleme Amacı | İş sözleşmesinin kurulması ve ifası, ücret ve yan hak yönetimi, yasal bildirimlerin yapılması (SGK, İŞKUR), iş sağlığı ve güvenliği yükümlülükleri |
| Hukuki Sebep | Genel veri: KVKK m.5/2-c (sözleşmenin ifası) ve m.5/2-a (kanunlarda öngörülme). Özel nitelikli sağlık verisi: m.6/3-f (istihdam, iş sağlığı ve güvenliği) çerçevesinde iş sağlığı ve güvenliği yükümlülüğü kapsamında; işyeri hekimi tarafından işlenir. **Açık rıza alınmaz** — hukuki sebep mevcuttur. |
| Toplama Yöntemi | İşe giriş formu (fiziksel), İK portalı (elektronik), işyeri hekimliği |
| Alıcı Grubu | Yetkili kamu kurumları, bankalar, hizmet alınan danışmanlar |
| Aktarılan Taraflar | SGK, İŞKUR, bankası (maaş ödemesi), mali müşavir (TED-003), işyeri hekimi |
| Yurt Dışına Aktarım | Yok |
| Saklama Süresi | İş sözleşmesinin sona ermesinden itibaren 10 yıl |
| Saklama Dayanağı | [DOLDURULACAK: hukuk birimince teyit edilecek — genel zamanaşımı ve iş mevzuatı kaynaklı süreler] |
| İmha Yöntemi | Fiziksel: kâğıt imha makinesi. Elektronik: güvenli silme + yedeklerden çıkarma |
| Teknik Tedbirler | Erişim kontrolü (yalnız İK ve yönetici), disk şifreleme, erişim log'u |
| İdari Tedbirler | Gizlilik taahhütnamesi, yıllık KVKK eğitimi, temiz masa |
| Aydınlatma Metni | YS-KV-FR-01/Çalışan Rev. 02 |
| Rıza Gerekiyor mu | Hayır — hukuki sebep m.5/2-c ve m.5/2-a |
| Etki Değerlendirmesi Gerekli mi | Evet — özel nitelikli veri işlendiği için. ED No: ED-KV-04 |
| VG No | VG-07 (İK portalı), VG-12 (özlük arşivi). 27001 kapsamda değilse sistem veya oda adı yazılır |
| Adına İşlenen Veri Sorumlusu | Boş — rol veri sorumlusu. Rol veri işleyen ise müşteri veya müşteri grubu yazılır |
| Son Güncelleme | 2026-08-11 |

Bu tek satır, denetçinin bir işleme faaliyeti hakkında soracağı soruların
neredeyse tamamını yanıtlar.

---

## 3. Hukuki sebep ifadesi

**Zayıf:** "Açık rıza"

Çoğu işlemede açık rıza **yanlış** hukuki sebeptir. Sözleşmenin ifası veya
kanunda öngörülme varken rıza almak, rızayı özgür irade olmaktan çıkarır ve
ilgili kişi rızayı geri çekince işlemenin dayanağı çöker.

**Güçlü:**
> **Hukuki sebep:** KVKK m.5/2-f (ilgili kişinin temel hak ve özgürlüklerine
> zarar vermemek kaydıyla, veri sorumlusunun meşru menfaati).
>
> **Meşru menfaat testi (özet):** İşyeri girişinde kamera kaydı, hırsızlık ve
> yetkisiz giriş risklerine karşı işletmenin ve çalışanların güvenliği için
> gereklidir. Dengeleme: kayıt yalnızca giriş-çıkış noktalarına yönlendirilmiş,
> çalışma alanları ve dinlenme alanları kapsam dışıdır; kayıtlar 30 gün sonra
> otomatik silinir; erişim Güvenlik Müdürü ile sınırlıdır; ilgili kişiler
> girişteki levha ve aydınlatma metniyle bilgilendirilmiştir. Bu önlemlerle
> ilgili kişinin temel hak ve özgürlüklerine zarar verilmediği değerlendirilmiştir.
> Test tarihi: 2026-03-14, Değerlendiren: Uyum Müdürü.

Meşru menfaate dayanıyorsan **dengeleme testini yaz.** Yazılı test olmadan meşru
menfaat savunulamaz ve denetimde en çok sorgulanan hukuki sebeptir.

---

## 4. Aydınlatma metni

**Zayıf:** "Kişisel verileriniz mevzuata uygun olarak işlenmektedir. Haklarınız
için bize başvurabilirsiniz."

Amaç yok, aktarım yok, hukuki sebep yok, haklar sayılmamış.

**Güçlü (yapı):**
> **ACME İnsan Kaynakları A.Ş. Çalışan Adayı Aydınlatma Metni**
>
> **1. Veri sorumlusu:** ACME İnsan Kaynakları A.Ş., [adres], [MERSİS/VKN].
> KVKK irtibat kişisi: [unvan], [e-posta].
>
> **2. İşlenen kişisel verileriniz:** Kimlik (ad, soyad, doğum tarihi),
> iletişim (telefon, e-posta, adres), eğitim ve mesleki deneyim bilgileri,
> referans bilgileri, varsa tarafınızca paylaşılan görsel (fotoğraf).
>
> **3. İşleme amacı:** Açık pozisyonlara uygunluğunuzun değerlendirilmesi,
> mülakat sürecinin yürütülmesi, işe alım kararının verilmesi ve olumsuz
> sonuçlanan başvurularda ileride açılacak pozisyonlar için havuzda tutulması.
>
> **4. Hukuki sebep:** Başvurunuzun değerlendirilmesi, KVKK m.5/2-c uyarınca
> sözleşmenin kurulmasıyla doğrudan ilgili olması sebebine dayanır. Başvuru
> havuzunda tutulması ise **açık rızanıza** dayanır ve rıza vermemeniz
> başvurunuzun değerlendirilmesini etkilemez.
>
> **5. Aktarım:** Verileriniz, başvurduğunuz pozisyonun bağlı olduğu birim
> yöneticisi ile paylaşılır. [Kullanılan işe alım platformu] altyapısı
> [ülke]'de barındırılmakta olup bu kapsamda yurt dışına aktarım söz konusudur;
> aktarım [KVKK m.9 dayanağı] çerçevesinde yapılmaktadır.
>
> **6. Toplama yöntemi:** Kariyer sayfamız üzerinden ilettiğiniz başvuru formu,
> tarafınızca gönderilen özgeçmiş ve mülakat notları aracılığıyla elektronik
> ortamda toplanır.
>
> **7. Saklama süresi:** Başvurunuz olumsuz sonuçlanırsa verileriniz [süre]
> sonunda imha edilir; havuzda tutulmasına rıza verdiyseniz [süre] boyunca
> saklanır.
>
> **8. Haklarınız (KVKK m.11):** [maddenin tüm bentleri sayılır]
>
> **9. Başvuru:** Taleplerinizi [kanallar] üzerinden iletebilirsiniz; en geç
> 30 gün içinde yanıtlanır.

**Kritik detay 4. maddede:** rıza gerektiren ve gerektirmeyen işlemenin
ayrıştırılması ve "rıza vermemeniz başvurunuzu etkilemez" ifadesi. Bu cümle
rızanın özgür iradeye dayandığının kanıtıdır.

---

## 5. DPIA eşiği ve kaydı

**Zayıf:** "Gerekli görülen hâllerde gizlilik etki değerlendirmesi yapılır."

**Güçlü:**
> **DPIA zorunluluk kriterleri (YS-KV-PR-03 §4)** — aşağıdakilerden **en az
> biri** varsa DPIA yapılır ve işleme başlamadan önce tamamlanır:
>
> 1. Özel nitelikli kişisel veri işleniyorsa (KVKK m.6)
> 2. Kişiler hakkında otomatik karar veriliyor veya profilleme yapılıyorsa
> 3. Sistematik izleme söz konusuysa (kamera, konum, çalışan aktivite izleme)
> 4. Çocuklara ait veri işleniyorsa
> 5. Büyük ölçekli işleme varsa — bu kuruluş için eşik: **10.000'den fazla
>    ilgili kişi** veya **50.000'den fazla kayıt**
> 6. Yeni bir teknoloji kullanılıyorsa (biyometrik, YZ tabanlı analiz)
> 7. Yurt dışına aktarım, yeterlilik kararı bulunmayan bir ülkeye yapılıyorsa
> 8. İki veya daha fazla veri setinin eşleştirilmesi/birleştirilmesi varsa
>
> Yeni veya değişen her faaliyet `YS-KV-FR-03` dosyasının "Ön Değerlendirme"
> sayfasına yazılır. Kriter karşılanmıyorsa sonuç "Gerekli değil" olur ve nedeni
> aynı satırda bir cümleyle açıklanır.
>
> **Yeniden değerlendirme:** İşleme amacı, veri kategorisi, aktarım yapısı veya
> kullanılan teknoloji değiştiğinde ve en geç iki yılda bir tekrarlanır.

5. maddedeki sayıyı kuruluşun ölçeğine göre belirle ve gerekçelendir. Sayı
vermeden "büyük ölçekli" demek ölçülemez.

### Değerlendirme nasıl yazılır (`YS-KV-FR-03`)

| Sayfa | Ne yazılır |
|---|---|
| Ön Değerlendirme | Faaliyet, karşılanan kriterin numarası, gerekli mi, neden |
| Değerlendirme | Her `ED-KV` için bir satır: amaç, gereklilik, ölçülülük, daha az veri seçeneği, görüşler, sonuç, onay |
| Kişiye Etkiler | Her zarar için bir satır: kime, nasıl, şiddet, olasılık, önlem, kalan seviye, risk formundaki satır |

**Zayıf:** `Gereklilik: Evet | Ölçülülük: Uygun | Risk: Veri sızıntısı`

**Güçlü** (İF-12, işyeri hekimi raporları, ED-KV-04):

> **Gereklilik:** Çalışanın işe uygunluğunu hekim belirler; rapor olmadan ağır işte çalıştırılamaz.
> **Ölçülülük:** Şirket teşhisi değil yalnız "uygun / uygun değil / şartlı uygun" sonucunu görür.
> **Daha az veri seçeneği:** Raporun tamamı yerine sonuç yazısı alınması denendi ve seçildi. Rapor hekimde kalır.
> **Görüş:** Çalışan temsilcisi 14.09.2026'da dinlendi; raporun e-postayla gönderilmemesini istedi, kabul edildi.
> **Zarar 1:** Bölüm müdürü çalışanın hastalığını öğrenir ve terfi kararında kullanır. Şiddet 4, olasılık 2. Risk formundaki satır: R-KV-006.

Faaliyette yapay zekâ da kullanılıyorsa `YS-YZ-FR-04` ayrıca doldurulur. İlk form verinin gerekli olup olmadığını ve gizliliği, ikincisi sistemin sonucunun kişiye ve topluma etkisini sorar. İki satır "İlgili ED No" ile birbirini gösterir.

---

### Kişisel veri risk satırı

| Alan | Değer |
|---|---|
| Risk No / Kaynak No | R-KV-006 / İF-12 |
| Risk senaryosu | ACME İK portalında ayrılan yöneticilerin yetkisi elle kapatıldığı için eski bir bölüm müdürü 140 çalışanın sağlık raporunu görmeyi sürdürür; çalışan işyerinde ayrımcılığa uğrar |
| Kırılgan grup | Evet — bilgiyi gören yönetici çalışanın işi hakkında karar verebiliyor; çalışan itiraz etmekten çekinir |
| Özel korunma gerektiren kişi | Çalışan — bölüm müdürü sağlık raporunu değil yalnız izin süresini görür |
| Olasılık / Kuruluşa etki / Kişiye etki | 2 / 3 / 4 → tablo Orta, kırılgan grup nedeniyle **Yüksek** |
| Artık (olasılık / kuruluş / kişi) | 1 / 3 / 4 → tablo Düşük, kırılgan grup nedeniyle Orta |
| İlgili Risk No | R-BG-009 (aynı yetki açığının bilgi güvenliği satırı; önlem ve termin orada) |

İki etki toplanmaz ve ortalaması alınmaz. Biri boşsa seviye `EKSİK` görünür.

### YS-KV-PR-22 Kişisel Veri Risk Değerlendirme Yöntemi

En çok 3–4 sayfa. Tek standartta bu içerik `YS-PR-01`'in "Yöntem" bölümüdür.

Tablolar elle yazılmaz: `{{tablo:risk_olasilik}}`, `{{tablo:risk_etki}}`, `{{tablo:risk_seviye}}`, `{{tablo:risk_kabul}}` (`risk-cercevesi.md` §2).

1. **Değerlendirme birimi:** işleme faaliyeti (`İF`); hangi veri sorumlusu veya işleyen rolüyle.
2. **Kişiye etki tanımları:** 1–5 her basamak için bu firmanın ilgili kişi gruplarından somut örnek; etki 5'in karşılığı.
3. **Kuruluşa etki tanımları:** idari yaptırım, sözleşme, itibar.
4. **Kırılgan grup:** firmada zararın güç farkından doğduğu durumlar, her biri için bir örnek; seviyenin bir basamak yükselmesi. Çocuk, yaşlı, engelli ve çalışanların özel ihtiyacının nasıl karşılandığı ayrıca yazılır.
5. **DPIA bağı:** hangi eşikte `YS-KV-PR-03` devreye girer; değerlendirmede bulunan zarar risk formunda hangi satıra yazılır; faaliyette yapay zekâ varsa `YS-YZ-FR-04` ile bağ.
6. **27001 bağı:** aynı olayın iki formda nasıl ayrı satır açtığı ve önlemin nerede yazıldığı.
7. **Onay ve kayıtlar:** kabul makamı; `YS-KV-LS-01`, `YS-KV-FR-05`, `YS-KV-FR-03`, `YS-LS-03`.

---

## 6. Saklama süresi

**Zayıf:** `Müşteri verileri | 10 yıl`

**Güçlü:**

| Alan | Değer |
|---|---|
| Veri kategorisi | Müşteri fatura ve ödeme kayıtları |
| İlgili faaliyet | İF-005 Satış ve tahsilat |
| Saklama süresi | 10 yıl |
| Sürenin başlangıcı | Faturanın düzenlendiği hesap döneminin kapanışı |
| Saklama dayanağı | [DOLDURULACAK: ticari defter ve belgelere ilişkin saklama yükümlülüğü — hukuk birimince madde numarasıyla teyit edilecek] |
| Saklama ortamı | ERP (Sistem-03), yedek: nesne depolama |
| İmha yöntemi | Elektronik: güvenli silme; yedeklerden 90 gün içinde düşer |
| Periyodik imha dönemi | 6 ayda bir (Haziran / Aralık) |
| Sorumlu | Mali İşler Müdürü |

**Yedekler satırını atlama.** "Sildik" diyen ama yedekte kopyası duran kuruluş,
ilgili kişinin silme talebini karşılamamış olur. Yedekten düşme süresi ve
yedekten geri yükleme hâlinde yeniden silme mekanizması yazılı olmalı.

---

## 7. Veri ihlali kaydı

**Zayıf:** "14 Mart'ta bir e-posta yanlış kişiye gitti, özür dilendi, kapatıldı."

**Güçlü:**
> **İhlal No:** İHL-2026-003
> **Tespit:** 2026-03-14 09:20 (gönderen çalışanın kendi bildirimi)
> **Öğrenme (72 saat başlangıcı):** 2026-03-14 09:20
> **Tip:** Gizlilik ihlali — yetkisiz ifşa
> **Ne oldu:** Bordro özet dosyası, otomatik tamamlama nedeniyle benzer adlı
> yanlış bir kurumsal alıcıya gönderildi.
> **Etkilenen veri:** Kimlik (ad-soyad), özlük (unvan), finans (net ücret).
> Özel nitelikli veri **yok**.
> **Etkilenen kişi sayısı:** 47 çalışan.
> **İlgili faaliyet:** İF-014 Bordro hazırlama
> **Olası sonuçlar:** Ücret bilgisinin üçüncü tarafça bilinmesi; maddi zarar
> beklenmiyor, ancak mahremiyet ve iş ilişkilerinde olumsuz etki riski var.
> **Acil müdahale:** 09:35'te alıcı telefonla arandı, dosyayı açmadan sildiğini
> teyit etti ve yazılı teyit gönderdi (Ek-1). E-posta geri çağırma denendi
> (başarısız).
> **Kurul'a bildirim değerlendirmesi:** Yapıldı — 2026-03-14 16:40, Veri İhlali
> Müdahale Ekibi kararı. Etkilenen kişi sayısı ve veri niteliği gereği bildirim
> yapılmasına karar verildi. **Bildirim: 2026-03-15 11:20 — 72 saat içinde ✓**
> **İlgili kişilere bildirim:** 2026-03-15 tarihinde 47 çalışana e-posta ile
> yapıldı; içerik Ek-2'de.
> **Kök neden:** E-posta istemcisinde harici alıcılar için uyarı mekanizması
> yok; bordro dosyaları şifresiz gönderiliyordu.
> **Düzeltici faaliyet (DÖF-2026-009):** (a) Harici alıcı uyarısı etkinleştirildi;
> (b) bordro dosyaları için parola koruması zorunlu hâle getirildi;
> (c) İK ekibine hedefli eğitim. Etkinlik doğrulama: 2026-06-15.
> **Kapanış:** 2026-03-28 · **Durum:** Kapalı

Kayıtta **saat** olmalı — 72 saat gün üzerinden hesaplanmaz.

---

## 8. İlgili kişi başvurusu

**Zayıf:** "Başvurular değerlendirilir ve yanıtlanır."

**Güçlü (prosedür maddesi):**
> **5.3 Süre yönetimi.** Başvurunun kuruluşa ulaştığı tarih, YS-KV-LS-06 Başvuru
> Kayıt Defteri'ne aynı iş günü içinde işlenir ve 30 günlük süre bu tarihten
> başlar. Kayıt defterindeki "Kalan Gün" sütunu otomatik hesaplanır; 20. günde
> sorumluya, 25. günde Uyum Müdürü'ne otomatik uyarı gider.
>
> Talebin yerine getirilmesi ayrı bir maliyet gerektiriyorsa, Tebliğ'de
> belirlenen sınırlar dâhilinde ücret alınabilir; ücret talebi de 30 günlük
> süre içinde iletilir ve süreyi durdurmaz.
>
> **5.4 Ret.** Talep reddedilecekse gerekçe yazılı olarak bildirilir; hangi
> hukuki dayanağa (KVKK m.28 istisnası, hakkın kapsamı dışı olması vb.)
> dayanıldığı belirtilir. İlgili kişiye Kurul'a şikâyet hakkı hatırlatılır.

---

## 9. `[DOLDURULACAK]` ve `[ÖRNEK]`

- `[DOLDURULACAK: hukuk birimince teyit edilecek saklama süresi ve mevzuat maddesi]`
- `[ÖRNEK — doğrulanacak]` — ürettiğin envanter satırları, örnek riskler

**27701'de özellikle katı ol.** Uydurulamayacaklar: gerçekleşmiş ilgili kişi
başvuruları, gerçek ihlal kayıtları, imzalı rıza kayıtları, VERBİS kayıt
numarası, Kurul bildirim referansı, tamamlanmış DPIA sonuçları.

**Mevzuat maddesi numarası uydurma.** KVKK'nın temel maddeleri (m.4, 5, 6, 7,
9, 10, 11, 12, 13, 16, 28) bilinen ve sabit hükümlerdir; bunlara atıf verebilirsin.
Ancak ikincil mevzuatın madde numaraları, süreler, eşikler ve Kurul kararları
zaman içinde değişir — bunları `[DOLDURULACAK: teyit edilecek]` bırak veya
kullanıcıya doğrulatmasını söyle. Yanlış madde numarası, doküman setinin
tümünün güvenilirliğini düşürür.

---

## 10. Ton kontrolü

1. **Envanterdeki her satırın hukuki sebebi yazılı mı?** Yoksa sistem çalışmıyor.
2. **Aydınlatma ile rıza ayrı dosyalarda mı?** Birleştirdiysen ayır.
3. **Her saklama süresinin başlangıcı ve dayanağı var mı?**
4. **Kontrol atıfları doğru sürümün numaralandırmasıyla mı?** (2019: `7.2.1`,
   2025: `A.1.2.2`)
5. **"İlgili kişi" ile "müşteri/kullanıcı" karıştırılmış mı?** İlgili kişi,
   verisi işlenen gerçek kişidir; müşteri tüzel kişi olabilir.
6. **Bu metinde uydurulmuş bir mevzuat maddesi, süre veya sayı var mı?**
