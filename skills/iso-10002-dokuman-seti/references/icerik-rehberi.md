# İçerik Rehberi — Doküman Bazında Ne Yazılır (MMYS)

Genel iskelet (kapak, revizyon, amaç, kapsam, tanımlar, sorumluluklar, uygulama,
ilgili dokümanlar, madde ilişkisi, kayıtlar, onay) `ideal-sablon.md` §3'te ve
`scripts/iskeletler.json`'dadır. Burada her MMYS dokümanının **gövdesinde mutlaka
olması gerekenler** var.

## İçindekiler

1. Kapsam, El Kitabı ve Sektörel Ek
2. Politika ve Davranış Kodu
3. Prosedürler
4. Talimatlar
5. Formlar
6. Excel kayıtlarının içerik çıtası
7. Yazım: ölçülebilir müşteri dili

---

## 1. Kapsam (MMYS-PL-00), El Kitabı (YS-EK-01) ve Sektörel Ek (MMYS-EK-02)

Kapsam beyanı kalıbı:

> "[Unvan]'ın [adres/şubeler] üzerinden sunduğu [ürün/hizmet] satışı ve satış
> sonrası hizmetlerine ilişkin, [kanallar] aracılığıyla [tüketici ve kurumsal
> müşterilerden] alınan şikâyetlerin yönetimi ve müşteri memnuniyetinin ölçülmesi."

Kapsam dokümanında ayrıca (5.1): iç/dış hususların özeti, ilgili taraflar,
şikâyetçi grupları, kanallar, dış kaynaklı süreçler (çağrı merkezi, servis, kargo) ve
kontrol yöntemi, kapsam dışı konular (çalışan şikâyeti, tedarikçi uyuşmazlığı) ve
gerekçesi, varsa davranış kodu modülü.

El Kitabı: kuruluş tanıtımı, **şikâyet akış şeması** (Ek E), madde → doküman eşleme
(4.1–4.15 ilkeleri dahil), rol-yetki tablosu (üst yönetim, şikâyet yönetim
temsilcisi, birim yöneticileri, müşteriyle temas eden personel, tüm personel — 5.4.1–
5.4.5 maddeleriyle), KYS ile ilişki.

Sektörel Ek: sektör satırı başına düzenleyici kurum, mevzuat, başvuru yolu, yanıt
süresi (teyitli veya `[TEYİT]`), raporlama, saklama süresi, son teyit tarihi.

## 2. Politika (MMYS-PL-01) ve Davranış Kodu (MMYS-PL-02)

**Politika** — bir sayfa, müşteriye yayımlanabilir dilde (`tek_sayfa`). 5.3 ve 4'e göre:

- Müşteri odaklı açık taahhüt: şikâyetler değerlidir, iyileştirme kaynağıdır.
- Erişilebilirlik ve ücretsiz başvuru (4.5, 4.8); kanallar.
- Hedef süreler (alındı bildirimi ve yanıt) — Öncelik Kuralları ile aynı sayılar.
- Tarafsızlık ve gizlilik (4.7, 4.10); kişisel verilerin yalnız şikâyet için işlenmesi.
- Yasal ve düzenleyici şartlara uyum; dış başvuru yollarının bildirilmesi.
- Sürekli iyileştirme ve personel yetkinliği.
- Kalite politikasıyla uyum cümlesi (varsa); gözden geçirme sıklığı; tarih + onay.

**Davranış Kodu** — `references/davranis-kodu-10001.md` §3 ve §6: kapsam ve amaç,
numaralı ölçülebilir taahhütler ve sınırlamaları, tanımlar, kodla ilgili şikâyet
yolu, taahhüt tutulmazsa telafi.

## 3. Prosedürler

Her prosedürde akış tablosu (Adım | Faaliyet | Sorumlu | Girdi | Çıktı/Kayıt | Süre)
ve "Ölçüm ve izleme" bölümü bulunur.

**MMYS-PR-03 Şikâyet Yönetimi:** `sikayet-sureci.md` §1–§2 akışı; her kanal için kayda
aktarım; 7.2 kayıt alanları; alındı bildirimi; durum bilgisi verme (7.3 — ara süre
dolduğunda proaktif bilgi); karar bildirimi; kapanış ve ret kuralı (7.9); dış kaynaklı
çağrı merkezi için sözleşme şartları. Mikro'da: öncelik, yanıt/yetki, dış yol,
bağlam ve iletişim bölümleri burada (`B→`).

**MMYS-PR-04 Değerlendirme, Önceliklendirme ve Eskalasyon:** öncelik formülü ve
tablo (`MMYS-LS-01` Öncelik Kuralları ile birebir), "önemli şikâyet" tanımı ve üst
yönetime bildirim (5.4.1 g), eskalasyon seviyeleri (Ek H), inceleme derinliği (7.6).

**MMYS-PR-05 Yanıt, Çözüm ve Tazmin:** Ek G yanıt türleri, yetki matrisi
(`MMYS-LS-03`), yasal hakların yetki sınırına bağlanmaması, benzer müşterilere telafi
kararı, yanıt yazısı içeriği.

**MMYS-PR-06 Memnuniyet Ölçümü:** şikâyetçi memnuniyeti (8.3) ve genel müşteri
memnuniyeti ayrımı; örneklem (ör. kapanan şikâyetlerin %20'si veya ayda en az 30
yanıt), yöntem, soru seti (`MMYS-LS-07`), yanıt oranı hedefi, aydınlatma ve İYS
kontrolü, sonuçların YGG'ye aktarımı; kurumsal kademede gizli müşteri (`MMYS-FR-07`).
9001 ile entegre sette ayrı yazılmaz: `KYS-PR-11`'e birleştirilir ve orada 10002 8.3
şikâyetçi memnuniyeti bölümü olur; `MMYS-LS-07` ayrı kayıt olarak kalır.

**MMYS-PR-07 Gizlilik ve Kişisel Veriler:** veri kategorileri, hukuki sebep,
aydınlatma, erişim yetkileri (rol bazlı), saklama/imha süresi, yurt dışı aktarım
(bulut CRM), ilgili kişi başvurusu, ihlal halinde akış; Ek D tarafsızlık ve disiplin
ayrımı.

**MMYS-PR-08 Başvuru Yolları:** iç itiraz (bir üst seviye), dış yollar (tüketici
hakem heyeti / mahkeme / arabuluculuk, sektör düzenleyicisi, CİMER, KVKK Kurulu),
bildirim cümlesi kalıbı, hakem heyeti kararına uyum ve kaydı.

**MMYS-PR-09 Davranış Kodu Yönetimi:** `davranis-kodu-10001.md` §3–§4.

**MMYS-PR-10 Raporlama ve Kamuya Açıklama:** iç raporlama takvimi (aylık birim, üç
aylık üst yönetim), şikâyetçinin kayıt talebine yanıt kriterleri (8.1 d), kişisel
veri içermeyen istatistiğin yayımlanması (8.1 e) ve onayı.

**YS-PR-03 Yetkinlik:** temas eden personel eğitimi (iletişim, öfke yönetimi, kayıt
sistemi, yetki sınırları, KVKK), işe girişte ve yıllık; etkinlik değerlendirmesi
(çağrı dinleme, gizli müşteri); Ek I.3.2 göstergesi: eğitimli personel oranı.

**YS-PR-04 İletişim:** 7.1 bilgilendirme listesi ve yayımlandığı yerler
(`MMYS-LS-02`), personel farkındalığı (5.4.5), politika duyurusu.

**YS-PR-06 İzleme ve Analiz:** Ek I.3.2–I.3.3 göstergeleri, hedef değerler, aylık
trend ve kök neden; veri yorumu uyarısı (Ek I.3.3).

**YS-PR-07 İç Tetkik / YS-PR-08 YGG / YS-PR-09 DÖF:** Ek J; YGG girdileri 8.6.2'nin
tamamı, çıktılarda **ürün ve hizmet iyileştirme önerileri** (8.6.3); 8.7 en iyi
uygulama ve örnek davranışın takdiri.

## 4. Talimatlar

Tek sayfa, numaralı adımlar, saha dili. `MMYS-TL-01`: karşılama cümleleri, dinleme,
kayıt alanları, yerinde çözüm sınırı, yönlendirme, **yapılmayacaklar** (tartışma,
suçlama, kişisel veri isteme fazlalığı, sosyal medyada kişisel veri paylaşma), acil
şikâyette ne yapılır. `MMYS-TL-03`: herkese açık ilk yanıt kalıbı, özel mesaja taşıma,
yanıt süresi, kişisel verinin açık alanda istenmemesi.

## 5. Formlar

`MMYS-FR-01` (Ek C): şikâyetçi iletişim bilgisi (yalnız gerekli), ürün/hizmet,
tarih, açıklama, talep edilen çözüm, ekler, aydınlatma metni ve imza/onay.
`MMYS-FR-02` (Ek F): değerlendirme, inceleme, çözüm, takip alanları. `MMYS-FR-03`:
karar, gerekçe, uygulama tarihi, iç itiraz ve dış yol bilgisi. `MMYS-FR-05`: soru
seti (`MMYS-LS-07` "Soru Seti" ile aynı).

## 6. Excel kayıtlarının içerik çıtası

- `MMYS-LS-01`: öncelik, hedef tarihler ve süre durumu formülle; kişisel veri yok;
  "Yasal / Sektörel Süre Sonu" teyitli süreden girilir.
- `MMYS-LS-03`: tutar sınırları `[DOLDURULACAK]` veya üst yönetim onaylı değer.
- `MMYS-LS-04`: RG künyesi teyitli değilse `[TEYİT]`; uygulanmayan sektör satırı
  gerekçeli "Hayır".
- `MMYS-LS-06`: aylık sayılar `MMYS-LS-01` özetinden; oranlar formül.
- `MMYS-PN-02`: SMART hedef; göstergeler süre, ilk temasta çözüm, tekrar, memnuniyet
  (sayı azaltma hedefi değil).

## 7. Yazım: ölçülebilir müşteri dili

| Yasak / zayıf | Doğru |
|---|---|
| "Şikâyetler en kısa sürede çözülür." | "Yüksek öncelikli şikâyet 5 iş günü içinde yanıtlanır; süre `MMYS-LS-01`'de izlenir." |
| "Müşteri memnuniyeti esastır." | "Kapanan şikâyetlerin her ay en az %20'sine memnuniyet anketi uygulanır." |
| "Gerekli yetkililer karar verir." | "500 TL'ye kadar iyi niyet iadesine Mağaza Müdürü karar verir; üstü Bölge Müdürü onayıyla (`MMYS-LS-03`)." |
| "Yasal süreler içinde yanıt verilir." | "BTK'ya iletilen başvurular [TEYİT: süre] içinde yanıtlanır (`MMYS-EK-02` satır 2)." |

Müşteriye giden metinlerde (politika, kod, yanıt yazısı, form) sade dil; teknik
kısaltma ve kod numarası kullanılmaz.
