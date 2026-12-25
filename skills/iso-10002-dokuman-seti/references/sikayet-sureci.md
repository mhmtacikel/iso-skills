# Şikâyet Süreci — Tasarım ve Uygulama Kuralları

## İçindekiler

- 1. Uçtan uca akış (Ek E)
- 2. Kayıt ve veri minimizasyonu (7.2, 8.1, KVKK)
- 3. Önceliklendirme ve süre kuralları (7.4, 7.5, 4.15)
- 4. İnceleme ve kök neden (7.6, 8.2)
- 5. Yanıt, çözüm ve yetki (7.7, Ek G)
- 6. Eskalasyon (Ek H) ve kapanış (7.9)
- 7. Tarafsızlık ve gizlilik (Ek D)
- 8. Şikâyet ≠ talep ≠ öneri ayrımı
- 9. Sık yapılan hatalar

---

## 1. Uçtan uca akış (Ek E)

| Adım | Faaliyet | Sorumlu (rol) | Kayıt | Süre |
|---|---|---|---|---|
| 1 | Şikâyetin alınması (her kanal) | İlk temas personeli | `YS-MM-LS-01` satırı, `YS-MM-FR-01` | Aynı gün kayda aktarım |
| 2 | Tekil numara ve kayıt (7.2 alanları) | İlk temas personeli | `YS-MM-LS-01` | Anında |
| 3 | Alındı bildirimi (7.4) | İlk temas personeli | Bildirim tarihi | Öncelik Kuralları |
| 4 | İlk değerlendirme ve öncelik (7.5) | İlk temas / birim yöneticisi | Öncelik formülü | Alış günü |
| 5 | Yerinde çözüm mümkün mü? (yetki matrisi) | İlk temas personeli | Çözüm türü | — |
| 6 | İnceleme (7.6) | Sorumlu birim | `YS-MM-FR-02` | Hedef yanıt süresi içinde |
| 7 | Yanıt ve çözüm önerisi (7.7) | Yetkili rol | Karar | Hedef yanıt tarihi |
| 8 | Kararın bildirilmesi (7.8) | Sorumlu birim | `YS-MM-FR-03` | Karar günü |
| 9 | Şikâyetçi kabul etti mi? | — | Kabul alanı | — |
| 10a | Kabul: uygula, kaydet, kapat (7.9) | Sorumlu birim | `YS-MM-FR-04`, kapanış tarihi | — |
| 10b | Ret: açık tut, eskalasyon ve dış yol bilgisi (7.9, Ek H) | Şikâyet yönetim temsilcisi | Dış başvuru yolu alanı | — |
| 11 | Memnuniyet ölçümü (8.3) | Şikâyet yönetim temsilcisi | `YS-MM-LS-07` | Kapanış sonrası örneklem |
| 12 | Analiz, trend, DÖF (8.2, 8.7) | Şikâyet yönetim temsilcisi | `YS-MM-LS-06`, `YS-FR-04` | Aylık |

Mikro kuruluşta (Ek B) adımlar aynıdır; roller birleşir (ör. tüm adımlar Genel Müdür
ve bir müşteri temsilcisi), kayıt yine tekil numaralıdır.

## 2. Kayıt ve veri minimizasyonu (7.2, 8.1, KVKK)

- Şikâyet listesine (`YS-MM-LS-01`) **ad-soyad, TCKN, telefon, e-posta, adres
  yazılmaz**; şikâyetçi müşteri/başvuru referans numarasıyla izlenir. Kimlik ve
  iletişim verisi yetkili sistemde (CRM, çağrı kayıt sistemi) erişim kontrollü tutulur.
- Başvuru formu (`YS-MM-FR-01`) yalnız çözüm için gerekli veriyi ister; **aydınlatma
  metni** formun parçasıdır; özel nitelikli veri (sağlık vb.) istenmez, şikâyetçi
  kendiliğinden verirse yalnız şikâyet amacıyla işlenir.
- Saklama süresi yasal zamanaşımı ve sektör şartına göre belirlenir (`[TEYİT]`);
  süre sonunda silme/yok etme/anonimleştirme `YS-PR-05` ve KVKK imha politikasına
  bağlanır.
- 8.1 d: şikâyetçinin kendi kaydını talep etmesi KVKK ilgili kişi başvurusu olarak
  da değerlendirilir (yanıt süresi `YS-MM-LS-04`'te teyitli).
- 8.1 e: kamuya açıklanan istatistik kişi tanımlayıcı veri içermez; onay kaydı
  `YS-MM-LS-06` "Kamuya Açıklama" sayfasındadır.

## 3. Önceliklendirme ve süre kuralları (7.4, 7.5, 4.15)

`kayitlar_10002.py` öncelik kuralı (kuruluş değiştirebilir, ama formülle):

| Öncelik | Koşul | Alındı bildirimi | Hedef yanıt | Eskalasyon |
|---|---|---|---|---|
| Acil | Sağlık, güvenlik veya kişisel veri etkisi | Aynı gün (0 iş günü) | 1 iş günü | Aynı gün üst yönetim (5.4.1 g) |
| Yüksek | Şiddet × Yaygınlık ≥ 6 | 1 iş günü | 5 iş günü | Birim yöneticisi + temsilci |
| Orta | 3–5 | 1 iş günü | 10 iş günü | Temsilci |
| Düşük | 1–2 | 2 iş günü | 15 iş günü | İlk temas noktası |

- **Yasal / sektörel süre iç hedeften kısaysa geçerli olan yasal süredir.** Bu süre
  `YS-MM-LS-04`'te teyitli olarak yazılır ve şikâyet satırına "Yasal / Sektörel Süre
  Sonu" olarak girilir; formül aşımı "Yasal Süre Aşıldı" olarak işaretler.
- Süreler politika (`YS-MM-PL-01`), müşteri bilgilendirmesi (7.1) ve prosedürde
  **aynı** sayılarla yazılır.
- "Önemli şikâyet" (5.4.1 g, 5.4.5) tanımı yazılıdır: Acil öncelik, toplu/sistematik
  şikâyet, düzenleyici kurum veya hakem heyeti yazısı, medya/sosyal medyada
  yayılan şikâyet, belirlenen tutarı aşan tazmin talebi.

## 4. İnceleme ve kök neden (7.6, 8.2)

- İnceleme derinliği ciddiyet, sıklık ve şiddetle orantılıdır: Düşük öncelikte kısa
  doğrulama yeterli; Yüksek/Acil'de kök neden (5 Neden, balık kılçığı) ve kanıt.
- Her şikâyet bir kategoriyle sınıflandırılır; aylık trend (`YS-MM-LS-06`) sistematik,
  tekrarlayan ve tekil problemleri ayırır. Sistematik/tekrarlayan → DÖF (`YS-FR-04`).
- Ek G: aynı problemden etkilenen ama şikâyet etmemiş müşterilere telafi gerekip
  gerekmediği DÖF'te karar alanıdır.

## 5. Yanıt, çözüm ve yetki (7.7, Ek G)

- Yanıt türleri (Ek G): para iadesi, değişim, onarım/yeniden işlem, ikame, teknik
  destek, bilgilendirme, yönlendirme, mali yardım, tazminat, özür, iyi niyet jesti,
  süreç/ürün değişikliği.
- **Yetki matrisi** (`YS-MM-LS-03`): her yanıt türü için yerinde karar yetkisi olan rol,
  tutar/kapsam üst sınırı ve aşımda onaylayan. Ek I.3.2: temas eden personelin
  yerinde çözüm yetkisi ve takdir sınırı ölçüt olarak izlenir.
- **Yasal hak yetki sınırına bağlanamaz:** ayıplı mal/hizmette 6502'deki seçimlik
  haklar, cayma hakkı, garanti kapsamındaki onarım her seviyede kullandırılır.
- Yanıt yazısı (`YS-MM-FR-03`): şikâyetin tüm yönlerine cevap, karar gerekçesi, uygulama
  tarihi, kabul etmezse iç itiraz ve **dış başvuru yolları** (tüketici hakem heyeti
  veya tüketici mahkemesi; parasal sınırlar `[TEYİT]`; sektör düzenleyicisi).

## 6. Eskalasyon (Ek H) ve kapanış (7.9)

- Seviyeler: 1 İlk temas → 2 Birim/uzman → 3 Şikâyet yönetim temsilcisi → 4 Üst
  yönetim → Dış yol. Tetikleyiciler: yetki aşımı, süre aşımı riski, ret, önemli
  şikâyet.
- Şikâyetçi kararı reddederse şikâyet **açık kalır**; ret kaydedilir, iç itiraz ve
  dış yollar bildirilir; tüm makul yollar tükenene veya şikâyetçi memnun olana kadar
  izlenir. "Müşteri yanıt vermedi → kapattık" ancak yazılı süre (ör. 15 gün) ve
  bildirimle mümkündür; kural prosedürde yazılı olur.
- ISO 10003 (kuruluş dışı uyuşmazlık çözümü) kullanılıyorsa (arabulucu, sektör
  ombudsmanı) `YS-MM-PR-08`'de anılır.

## 7. Tarafsızlık ve gizlilik (Ek D)

- Hakkında şikâyet olan personel şikâyeti incelemez ve karar vermez (D.2).
- Şikâyet süreci disiplin sürecinden ayrıdır (D.3): şikâyet kaydı personel
  cezalandırma aracı olarak kullanılmaz; personel hatası varsa İK süreci ayrı işler.
- Gizlilik (D.4): şikâyetçi kimliği yalnız çözüm için gerekenlerle paylaşılır; iç
  raporlar anonimleştirilir.
- Tarafsızlık izleme (D.5): tetkikte örneklem şikâyetlerde karar verenle şikâyet
  edilen birimin ayrılığı kontrol edilir.

## 8. Şikâyet ≠ talep ≠ öneri ayrımı

- Bilgi talebi, sipariş değişikliği veya genel öneri şikâyet değildir; ancak
  memnuniyetsizlik ifadesi içeriyorsa şikâyet olarak kaydedilir (tanım: yanıt
  "açıkça veya örtük olarak" beklenir).
- Ayrım kuralı `YS-MM-TL-01`'de örneklerle yazılır; şikâyet sayısını düşük göstermek
  için şikâyetin "talep" olarak kaydedilmesi denetimde ciddi bulgudur (4.9).
- Ek I.3.3 uyarısı: yeni süreçten sonra şikâyet sayısındaki artış etkin süreç
  göstergesi olabilir; hedefler "şikâyet sayısını azalt" yerine "süresinde yanıt",
  "ilk temasta çözüm", "tekrar oranı" gibi göstergelerle kurulur.

## 9. Sık yapılan hatalar

| Hata | Doğrusu |
|---|---|
| Öncelik elle seçiliyor | Öncelik formülle (`YS-MM-LS-01`) ve yazılı kuralla |
| Süreler politika, web ve prosedürde farklı | Tek kaynak: Öncelik Kuralları; diğerleri atıf yapar |
| Reddedilen şikâyet kapatılıyor | Açık kalır, dış yol bildirilir (7.9) |
| Şikâyet listesinde telefon/e-posta | Referans numarası; kişisel veri yetkili sistemde |
| Sosyal medya şikâyetleri kayda girmiyor | Her kanal tek listeye aktarılır (`YS-MM-LS-02`) |
| Hedef "şikâyet sayısını %20 azalt" | Süre, çözüm, tekrar ve memnuniyet göstergeleri |
| Şikâyet edilen personel kararı veriyor | Ek D tarafsızlık; karar bir üst rol |
| Tazmin yetkisi tanımsız | Yetki matrisi; aşımda onay kaydı |
