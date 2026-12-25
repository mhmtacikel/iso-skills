# Mevzuat ve Sektör Katmanı — Tüketici, KVKK ve Düzenlenmiş Sektörler

## İçindekiler

- 1. Atıf kuralı (teyit zorunluluğu)
- 2. Profil tetikleyicileri
- 3. Çekirdek: tüketici mevzuatı
- 4. Çekirdek: kişisel verilerin korunması ve ticari ileti
- 5. Kamu kurumları
- 6. Düzenlenmiş sektörler
- 7. Süre ve parasal sınır teyit listesi
- 8. Dokümanlara yerleştirme

---

## 1. Atıf kuralı (teyit zorunluluğu)

- Resmî Gazete tarih/sayısı, madde numarası, **yanıt süresi** ve **parasal sınır**
  yalnız mevzuat.gov.tr, Resmî Gazete veya ilgili düzenleyici kurumun sitesinden
  teyit edildiyse yazılır; teyit edilmediyse `[TEYİT]` etiketi korunur ve
  `OKUBENI.md`'de sayılır.
- Tüketici hakem heyeti parasal sınırları **her yıl** güncellenir; dokümana sabit
  tutar yazılmaz, "Ticaret Bakanlığı'nın ilgili yıl için ilan ettiği sınır" ifadesi
  ve güncel değerin `YS-MM-LS-04`'teki satırına atıf kullanılır.
- Sektör mevzuatındaki şikâyet yanıt süreleri sık değişir; `YS-MM-EK-02` sektörel
  eki her satırda kaynak ve son teyit tarihini taşır.
- Mülga yönetmelik ve eski standart sürümü (`10002:2004`, `10002:2014`,
  `10001:2007`) atfı yazılmaz — tutarlılık taraması bloker verir.

## 2. Profil tetikleyicileri

| Profil bilgisi | Uygulanan katman | Dokümana etkisi |
|---|---|---|
| Tüketiciye (B2C) satış | §3 tamamı | `YS-MM-PR-08` hakem heyeti / mahkeme bilgisi, `YS-MM-FR-03` dış yol cümlesi |
| Uzaktan / e-ticaret satışı | Mesafeli Sözleşmeler, 6563, e-ticaret yönetmeliği | Cayma ve iade şikâyet kategorisi, online kanal talimatı (`YS-MM-TL-03`) |
| Garanti belgeli ürün / servis | Garanti Belgesi, Satış Sonrası Hizmetler | Onarım süresi takibi, yetki matrisinde değişim/iade |
| Abonelik hizmeti | Abonelik Sözleşmeleri | Fesih ve fatura şikâyetleri |
| Kişisel veri işleme (her kuruluş) | §4 | `YS-MM-PR-07`, aydınlatma metni, saklama süresi |
| Anket / bilgilendirme SMS-e-posta | 6563, İYS | `YS-MM-PR-06` onay kontrolü |
| Kamu kurumu | §5 | CİMER ve dilekçe süreleri, `YS-MM-EK-02` |
| Banka, ödeme, e-para, elektronik haberleşme, enerji, sigorta, sağlık | §6 | `firma.regule: true` → `kurumsal`; `YS-MM-EK-02` zorunlu |
| B2B (yalnız kurumsal müşteri) | Sözleşme ve SLA; 6502 genellikle uygulanmaz | Dış yol: sözleşmedeki uyuşmazlık çözümü, ticari arabuluculuk `[TEYİT]` |

## 3. Çekirdek: tüketici mevzuatı

| Mevzuat | Şikâyet süreciyle kesişim |
|---|---|
| 6502 sayılı Tüketicinin Korunması Hakkında Kanun | Ayıplı mal/hizmette seçimlik haklar; tüketici hakem heyeti ve tüketici mahkemesi; dış yol bilgisinin yanıt yazısında verilmesi (7.9) |
| Tüketici Hakem Heyetleri Yönetmeliği | Başvuru yolu (e-Devlet / TÜBİS üzerinden başvuru `[TEYİT]`), parasal sınır (yıllık), heyet kararına uyum |
| Tüketici uyuşmazlıklarında arabuluculuk düzenlemesi | Dava şartı arabuluculuk kapsamı `[TEYİT: tam ad ve kapsam]` |
| Mesafeli Sözleşmeler Yönetmeliği | Cayma hakkı ve iade süresi şikâyetleri |
| Garanti Belgesi Yönetmeliği / Satış Sonrası Hizmetler Yönetmeliği | Azami tamir süresi ve değişim hakkı `[TEYİT: süre]` |
| Ticari Reklam ve Haksız Ticari Uygulamalar Yönetmeliği | Davranış kodu ve web taahhütlerinin yanıltıcı olmaması |
| Abonelik Sözleşmeleri Yönetmeliği | Abonelik iptal ve fatura şikâyetleri |
| Elektronik ticarette aracı hizmet sağlayıcı yönetmeliği | Pazar yerinde satıcı şikâyetlerinin yönetimi |

Şikâyet platformları (özel şikâyet siteleri) resmi başvuru yolu değildir; yine de
kanal listesine (`YS-MM-LS-02`) girer ve yanıtlanır.

## 4. Çekirdek: kişisel verilerin korunması ve ticari ileti

| Mevzuat | Kesişim |
|---|---|
| 6698 sayılı KVKK | Şikâyet verisinin hukuki sebebi, aydınlatma, veri güvenliği, yurt dışı aktarım (bulut CRM), ilgili kişi başvurusu ve yanıt süresi `[TEYİT]` |
| Veri Sorumlusuna Başvuru Usul ve Esasları Hakkında Tebliğ | Şikâyetçinin kendi kaydını istemesi (8.1 d) |
| Aydınlatma Yükümlülüğü Tebliği | `YS-MM-FR-01` ve anket formu aydınlatma metni |
| Silme, Yok Etme, Anonimleştirme Yönetmeliği | Şikâyet kayıtlarının saklama/imha süresi |
| VERBİS yönetmeliği | Kayıt yükümlülüğü (eşik/istisna `[TEYİT]`) |
| 6563 sayılı Kanun + Ticari İletişim Yönetmeliği | Memnuniyet anketi ticari ileti değildir; ancak içine kampanya/tanıtım eklenirse İYS onayı aranır `[TEYİT]` |

Kişisel veri ihlali içeren şikâyet **Acil** önceliktir; KVKK ihlal bildirimi süreci
(Kurul'a bildirim süresi `[TEYİT]`) `YS-MM-TL-04`'te tetiklenir.

## 5. Kamu kurumları

- 3071 sayılı Dilekçe Hakkının Kullanılmasına Dair Kanun: dilekçeye yanıt süresi `[TEYİT]`.
- 4982 sayılı Bilgi Edinme Hakkı Kanunu: bilgi edinme başvurusu şikâyetten ayrılır.
- CİMER başvuruları: güncel genelge/usul `[TEYİT]`; CİMER'den gelen şikâyet
  `YS-MM-LS-01`'e kanal "CİMER" ile girer.
- Kamu kuruluşunda "müşteri" yerine "vatandaş / hizmet alan" terimi kullanılabilir;
  profilde `firma.regule: true`, `regule_aciklama: "Kamu"`.

## 6. Düzenlenmiş sektörler

Her sektör için `YS-MM-EK-02` sektörel ek satırı: düzenleyici kurum, ilgili mevzuat,
başvuru yolu, **yanıt süresi `[TEYİT]`**, raporlama yükümlülüğü, kayıt saklama süresi.

| Sektör | Düzenleyici | Mevzuat (ad; künye teyit edilir) | Şikâyet sürecine etkisi |
|---|---|---|---|
| Bankacılık | BDDK | 5411 sayılı Bankacılık Kanunu; 5464 sayılı Banka Kartları ve Kredi Kartları Kanunu; Finansal Tüketicilerden Alınacak Ücretlere İlişkin Usul ve Esaslar Hakkında Yönetmelik | Ücret itirazı, kart şikâyetleri; düzenleyiciye şikâyet yolu; yanıt süresi `[TEYİT]` |
| Ödeme / e-para | TCMB | Ödeme Hizmetleri ve Elektronik Para İhracı ile Ödeme Hizmeti Sağlayıcıları Hakkında Yönetmelik | Şikâyet yönetimi ve yanıt süresi şartı `[TEYİT]` |
| Elektronik haberleşme | BTK | 5809 sayılı Elektronik Haberleşme Kanunu; Elektronik Haberleşme Sektörüne İlişkin Tüketici Hakları Yönetmeliği | Abone başvuruları, yanıt süresi `[TEYİT]`, BTK'ya başvuru yolu |
| Enerji | EPDK | Elektrik Piyasası Tüketici Hizmetleri Yönetmeliği; Doğal Gaz Piyasası Tüketici Hizmetleri Yönetmeliği | Başvuru yanıt süresi `[TEYİT]`, tazminat yükümlülükleri |
| Sigorta | SEDDK | 5684 sayılı Sigortacılık Kanunu; Sigorta Tahkim Komisyonu | Hasar şikâyetleri, tahkim yolu bildirimi |
| Sağlık | Sağlık Bakanlığı | Hasta Hakları Yönetmeliği | Hasta hakları birimi ve kurulu; SABİM `[TEYİT]` |
| Hava yolu taşımacılığı | SHGM | Hava Yolu ile Seyahat Eden Yolcuların Haklarına Dair Yönetmelik | Tazminat ve başvuru süreleri |

Sektör satırı **yalnız kuruluş o sektörde faaliyet gösteriyorsa** uygulanabilir
işaretlenir; diğerleri "Hayır + gerekçe" ile listede kalır.

## 7. Süre ve parasal sınır teyit listesi

Aşağıdakiler dokümana yazılmadan önce teyit edilir; teyit edilemezse `[TEYİT]`:

- Tüketici hakem heyeti parasal sınırları (yıllık)
- Ayıplı mal/hizmet bildirim süresi ve zamanaşımı
- Cayma hakkı süresi ve iade ödeme süresi
- Garanti süresi ve azami tamir süresi
- KVKK ilgili kişi başvurusu yanıt süresi; ihlal bildirimi süresi
- Sektör düzenleyicilerinin şikâyet yanıt süreleri
- Dilekçe / CİMER yanıt süresi
- Şikâyet kayıtlarının saklama süresi (sektör şartı + zamanaşımı)

## 8. Dokümanlara yerleştirme

| Doküman | Ne yazılır |
|---|---|
| `YS-MM-PL-01` | Yasal şartlara uyum taahhüdü (5.3) |
| `YS-MM-LS-04` | Tüm satırlar; süre sütunu teyitli |
| `YS-MM-EK-02` | Sektörel ek (düzenlenmiş sektörde) |
| `YS-MM-PR-03` / `YS-MM-PR-08` | Dış başvuru yolları ve bildirim cümlesi |
| `YS-MM-PR-07` | KVKK hukuki sebep, aydınlatma, saklama, aktarım, ilgili kişi başvurusu |
| `YS-MM-FR-01` / `YS-MM-FR-05` | Aydınlatma metni; anket için İYS kontrolü |
| `YS-MM-FR-03` | Dış yol bilgisi: "Kararımızı kabul etmemeniz halinde ... başvurabilirsiniz." |
