# KVKK Hukuki Metinleri

Aydınlatma, açık rıza, sözleşme, taahhütname ve başvuru metinlerini elle yazma. `scripts/hukuki_metin.py` bunları işleme envanterinden ve hazır hükümlerden basar. Üretilen her metin taslaktır; teslim notuna "Kullanılmadan önce hukukçu incelemelidir" yaz.

## İçindekiler

- 1. Üretim sırası
- 2. Metinler ve ne zaman üretildikleri
- 3. Yazım dili
- 4. Betiğin reddettiği durumlar
- 5. Mevzuat kaynakları ve güncellik

## 1. Üretim sırası

1. `YS-KV-LS-01` envanterini doldur. Yurt dışına aktarım varsa `YS-KV-LS-04` dosyasını da doldur. Veri kategorisini parantez içinde açıkça yaz: `Kimlik (ad, soyad)`.
2. Eksik bilgileri gör:

```bash
python scripts/hukuki_metin.py alanlar --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --envanter <YS-KV-LS-01….xlsx> --aktarim <YS-KV-LS-04….xlsx>
```

3. Cevapları kullanıcıdan alıp `00_HAFIZA/hukuki_cevaplar.json` dosyasına yaz. Sözleşmedeki süreleri, yetkili mahkemeyi ve karşı tarafı uydurma; kullanıcıya sor.
4. Metinleri bas:

```bash
python scripts/hukuki_metin.py uret --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --envanter <YS-KV-LS-01….xlsx> --aktarim <YS-KV-LS-04….xlsx> --cikti <set_klasoru>/<formların klasörü>
```

Çıkış kodu `2` ise hiçbir dosya yazılmaz. Sorunu envanterde veya cevap dosyasında düzelt. Envanter değişince metinleri yeniden bas; Word dosyasını elle değiştirme. Kullanıcının elindeki eski metni `python scripts/hukuki_metin.py kontrol <dosya.docx>` ile tara.

`aktarim_amaci` alanına her alıcı için ayrı amaç yaz. Banka ücreti hesaplamaz; amacı "Ücretin ödenmesi" olur. İşleme amacını buraya kopyalama.

## 2. Metinler ve ne zaman üretildikleri

| Kod | Metin | Koşul |
|---|---|---|
| `YS-KV-FR-01-01` … `06` | Çalışan, aday, müşteri, tedarikçi, ziyaretçi, internet sitesi ve çerez aydınlatma metinleri | Envanterde o kişi grubu varsa |
| `YS-KV-FR-01-07` … `11` | Misafir kablosuz ağ, çağrı merkezi, araç takip, etkinlik, iletişim kanallarının denetimi | Faaliyet `ek_aydinlatmalar` alanında bu koda yazılırsa. Genel metinde tekrarlanmaz, oradan ayrı metne atıf yapılır |
| `YS-KV-FR-02-NN` | Açık rıza metni; `NN` bağlı olduğu aydınlatma metniyle aynıdır | O metinde m.5/1 veya m.6/3-a dayanaklı faaliyet varsa |
| `YS-KV-FR-08-NN` | Veri işleyenle ek protokol | Her `veri_isleyenler` kaydı için |
| `YS-KV-FR-09-NN` | Ortak veri sorumlusu mutabakatı | Her `ortak_sorumlular` kaydı için |
| `YS-KV-FR-11-NN` | Firma veri işleyen ise müşteriyle sözleşme | Her `musteriler` kaydı için |
| `YS-KV-FR-13-01` | Çalışan gizlilik taahhütnamesi | Her zaman |
| `YS-KV-FR-13-02` … `04` | Yüklenici çalışanı, işyeri hekimi, iş sözleşmesi ek protokolü | `istege_bagli` alanında seçilirse |
| `YS-KV-FR-14-01` | İhlalin ilgili kişiye bildirimi (boş form) | Her zaman. Kurula bildirimde Kurumun kendi formu kullanılır |
| `YS-KV-FR-15` | Kısa metinler ve klozlar: levha, e-posta, eğitim formu, tutanak, zimmet, ilan | Her zaman. Eğitim, tutanak ve zimmet klozu yalnız çalışan envanterinde o faaliyet varsa basılır |
| `YS-KV-FR-16` | İlgili kişi başvuru formu | Her zaman |

Yurt dışına aktarımda standart sözleşmeyi yazma. Kurulun ilan ettiği metin değiştirilmeden kullanılır.

## 3. Yazım dili

- **Aydınlatma ve açık rıza:** hukuki yapı, açık ve sade cümle, "siz" hitabı. Ağır sözleşme dili kullanılmaz; Aydınlatma Tebliği m.5/1-ğ açık ve sade dil ister.
- **Sözleşme ve protokol:** `MADDE 1 –`, `(1)`, `a)` düzeni, tanımlı terimler, "… ile yükümlüdür".
- **Taahhütname:** aynı düzen, birinci tekil kişi, "… kabul, beyan ve taahhüt ederim".
- Politika, prosedür ve kayıtlar `yazim-dili.md` kurallarıyla yazılır; sözleşme dili oraya taşınmaz.

## 4. Betiğin reddettiği durumlar

| Durum | Dayanak |
|---|---|
| Hukuki sebep boş, bentsiz veya toplu yazılmış | Aydınlatma Tebliği m.5/1-h, 2026/347 |
| Açık rıza başka bir sebeple aynı satırda | 2026/347: başka şart varsa rıza metni sunulmaz |
| "Okudum ve kabul ediyorum" veya aydınlatma içinde rıza beyanı | 2026/347 |
| "Ve benzeri amaçlarla" gibi ucu açık amaç; altı açılmamış veri kategorisi | Tebliğ m.5/1-g, 2026/347 |
| Özel nitelikli veride m.6/3 bendi yok | KVKK m.6 |
| Yurt dışı aktarımın ülkesi veya m.9 dayanağı yok; sürekli aktarım arızi hâle dayandırılmış | KVKK m.9 |
| Mesai takibi için biyometrik veri, açık rıza olsa bile | 2026/921 |
| Başka amaçla biyometrik veri | Hazır metin yoktur; önce ölçülülük değerlendirmesi ve hukuk görüşü alınır |
| E-posta veya başka iletişim kanalının denetimi genel metinde ya da rızaya dayalı | 2026/2035 |
| Reklam çerezi rızasız; rızalı çerezin envanterde karşılığı yok | Çerez Uygulamaları Hakkında Rehber |
| İçeriğe erişilebilen denetimde envanterde ileti içeriği satırı yok | 2026/2035 |
| Alıcıya aktarma amacı yazılmamış; ortak sorumlu kuruluş alıcılar arasında yok | KVKK m.10/1-c |
| Meşru menfaat yazılmamış; rıza vermemenin sonucu yazılmamış | Denge değerlendirmesi ve rızanın bilgilendirmeye dayanması |

Betik sözcük kalıbına ve alanların dolu olmasına bakar. Seçilen hukuki sebebin doğru olduğunu, sürenin makul olduğunu veya menfaat dengesinin kurulduğunu doğrulamaz. Bunları hukukçu değerlendirir.

Envanteri doldururken şunlara dikkat et:

- m.5/2-c yalnız sözleşmenin tarafı olan gerçek kişi için kullanılır. Müşteri veya tedarikçi şirketin yetkilisi için çoğu zaman m.5/2-f uygundur; ayrı satır aç.
- Sözleşme bittikten sonraki saklama çoğu zaman m.5/2-ç veya m.5/2-e'ye dayanır.
- Aynı hesap için iki metinde farklı saklama süresi yazma.

Sözleşmelerde bulunmayan ve firmaya sorulacak ticari konular: sorumluluk üst sınırı, denetim sıklığı ve masrafı, alt işleyene itirazda fesih hakkı, idari para cezasında rücu. Firma isterse hukukçu ekler.

SMS doğrulama koduyla onay alan firmada 2025/1072 sayılı ilke kararını ayrıca uygula: kodun sonucu baştan söylenir, farklı işlemlerin onayı tek kodla alınmaz, ticari ileti izni hizmet için zorunlu gösterilmez.

## 5. Mevzuat kaynakları ve güncellik

Son kontrol: 2027-01-01. Kanun metni ile ilk üç karar resmî metinden okundu.

| Kaynak | Resmî yayın | Kullanıldığı yer |
|---|---|---|
| 6698 sayılı Kanun; son değişiklik 7499 sayılı Kanun (m.6, 9, 18), yürürlük 1/6/2024 | mevzuat.gov.tr | Bütün metinler |
| İlke kararı 2026/347, 18/02/2026: aydınlatma ve açık rızanın ayrılması | RG 24/3/2026, 33203 | `FR-01`, `FR-02` |
| İlke kararı 2026/921, 29/04/2026: mesai takibinde biyometrik veri | RG 2/6/2026 | Envanter kontrolü |
| İlke kararı 2026/2035, 16/09/2026: kurumsal e-posta ve iletişim kanallarının denetimi | RG 8/10/2026, 33394 | `FR-01-11`, `FR-13-04` |
| İlke kararı 2025/1072, 10/06/2025: SMS doğrulama kodu | RG 26/6/2025, 32938 | §4 |
| Aydınlatma Tebliği; son değişiklik RG 28/4/2019, 30758 | RG 10/3/2018, 30356 | `FR-01` |
| Veri Sorumlusuna Başvuru Tebliği | RG 10/3/2018, 30356 | `FR-16` |
| Kurul kararı 2019/10: ihlalde 72 saat ve ilgili kişiye bildirim | kvkk.gov.tr/Icerik/5362 | `FR-08`, `FR-11`, `FR-14-01` |
| Kurul kararı 2019/271: ilgili kişiye bildirimin asgari unsurları | kvkk.gov.tr/Icerik/5547 | `FR-14-01` |
| Çerez Uygulamaları Hakkında Rehber, Temmuz 2025 | kvkk.gov.tr | `FR-01-06`, `FR-02-06` |

Başvuru Tebliği'nin 2018'den sonra değişip değişmediği doğrulanamadı.

**Her projede:** web erişimi varsa üretimden önce `https://www.kvkk.gov.tr/Icerik/7201/ilke-kararlari` sayfasında son kontrol tarihinden sonra yayımlanan karar olup olmadığına bak. Metni etkileyen yeni karar varsa kullanıcıya bildir; hükmü resmî metinden okumadan metne ekleme. Erişim yoksa teslim notuna son kontrol tarihini yaz.

Sektöre özgü kararları da bu sayfadan kontrol et. Örnekler: konaklamada kimlik fotokopisi (2025/2120), sadakat kartı (2026/266), site yönetiminde borç listesi (2026/348), kamu kurumunun internette veri paylaşması (2026/1301).
