# Yazım Dili: Herkesin Anlayacağı Belge

Bu kurallar üretilen her metin için geçerlidir: Word belgesi, form açıklaması, sütun notu, sunum, müşteriye verilen dosya. İngilizce belgede de aynı kurallar uygulanır.

**İstisna:** İmzalanan veya ilgili kişiye sunulan KVKK metinleri (`YS-KV-FR-01`, `02`, `08`, `09`, `11`, `13`) hukuki metindir. Bunlar hazır hükümlerden basılır, dilleri `iso-27701-dokuman-seti` skill'indeki `hukuki-metinler.md` §3'te tanımlıdır. Sözleşme dili başka belgeye taşınmaz.

Ölçü şudur: işe yeni başlayan bir çalışan paragrafı bir kez okuduğunda ne yapacağını söyleyebilmelidir.

## İçindekiler

- 1. Kurallar
- 2. Kullanılmayan ifadeler
- 3. Zayıf ve iyi örnekler
- 4. İngilizce belgeler
- 5. Son okuma

## 1. Kurallar

1. **Kim, neyi, ne zaman yapar.** Uygulama anlatan her cümlede bu üç bilgi bulunur. "Yedekler kontrol edilir" yerine "Sistem Yöneticisi her pazartesi bir yedeği geri yükler" yazılır.
2. **Bir cümle bir iş anlatır.** İki iş varsa iki cümle kurulur.
3. **Terim ilk geçtiği yerde açıklanır.** Örnek: "artık risk, yani önlem alındıktan sonra kalan risk". Kısaltma, açılımı bir kez yazıldıktan sonra kullanılır.
4. **Soyut kural örnekle anlatılır.** Örnek firmanın kendi işinden seçilir ve bir iki cümleyi geçmez.
5. **Neden yazılır.** Okuyan için açık değilse kuralın nedeni aynı yerde bir cümleyle verilir.
6. **Sayı ve süre yazılır.** Ölçülemeyen ifadelerin listesi `kaynak-yazimi.md` §4'tedir.
7. **Boş kalabilecek alan söylenir.** Formda bir alan her zaman doldurulmuyorsa hangi durumda boş kalacağı yazılır.

## 2. Kullanılmayan ifadeler

| Kullanılmaz | Yerine |
|---|---|
| Övgü ve reklam dili: güçlü, kusursuz, hayati önem taşır, vazgeçilmez | Ne işe yaradığı |
| Benzetme: zincirin başı, sistemin omurgası, kalbi, mihenk taşı | Kaydın adı ve neye bağlandığı |
| "Yalnızca X değil, aynı zamanda Y" | "X ve Y" |
| İçi boş giriş: "Günümüzün hızla değişen dünyasında…" | Doğrudan konu |
| Boş kapanış: "Unutulmamalıdır ki…", "Sonuç olarak bu yaklaşım…" | Cümle silinir |
| Gereksiz üçlü sıralama: "etkin, verimli ve sürdürülebilir" | Ölçülen tek özellik |
| Vurgu için büyük harf: AYRI, HER, ZORUNLU | Normal yazı; gerekiyorsa cümlenin başına alınır |
| Aynı kalıpla başlayan ardışık cümleler: "Bu süreç… Bu süreç… Bu süreç…" | Özne değiştirilir veya liste yapılır |
| Sonradan eklenen açıklama için uzun çizgi: "zorunludur — aksi hâlde bulgu olur" | Nokta ve ikinci cümle |
| Denetçiyle korkutma: "denetimde en somut bulgudur" | Kuralın nedeni |

Uzun çizgi yalnız `ÖRNEK —` ve `[DOLDURULACAK — …]` etiketlerinde ve "Düşük — etkisi bir günde geçer" gibi seçenek açıklamalarında kalır.

## 3. Zayıf ve iyi örnekler

**Form açıklaması**

- Zayıf: "KVYS'nin merkez kaydı ve zincirin başı. 'Kuruluşun Rolü' her faaliyet için TEKİLDİR."
- İyi: "Kuruluşun hangi kişisel veriyi, ne amaçla ve hangi hukuki sebeple işlediğini gösteren liste. 'Kuruluşun Rolü' sütununda her faaliyet için tek rol seçilir."

**Sütun notu**

- Zayıf: "Yöntem adı boş bırakılamaz — 'araştırıldı' bir yöntem değildir."
- İyi: "Kullanılan yöntemin adı yazılır. Örnek: 5 Neden. 'Araştırıldı' bir yöntem adı değildir."

**Prosedür adımı**

- Zayıf: "Erişim hakları, bilgi güvenliğinin temel taşı olarak bütüncül bir yaklaşımla yönetilir."
- İyi: "İnsan Kaynakları, işten ayrılan çalışanı ayrılış günü Sistem Yöneticisine bildirir. Sistem Yöneticisi hesabı aynı gün kapatır ve kapattığı saati forma yazar."

**Risk cümlesi**

- Zayıf: "Yetkisiz erişim nedeniyle veri kaybı."
- İyi: "Ayrılan yazılımcının depo hesabı açık kalır; kaynak kod dışarıya kopyalanır."

**Yöntem belgesi**

- Zayıf: "Artık risk, risk iştahı çerçevesinde değerlendirilerek kabul edilir."
- İyi: "Önlem uygulandıktan sonra risk yeniden puanlanır. Düşük kalan riski risk sahibi kabul eder. Yüksek kalan riski risk sahibiyle birlikte Genel Müdür imzalar."

## 4. İngilizce belgeler

Aynı kurallar geçerlidir. "Not only … but also", "in today's world", "plays a crucial role", "holistic approach", "seamless" ve "it is important to note" kullanılmaz. Türkçe metin kelime kelime çevrilmez; aynı bilgi kısa ve düz bir İngilizce cümleyle verilir.

- Zayıf: "Backups play a crucial role in ensuring seamless continuity."
- İyi: "The System Administrator restores one backup every Monday and records the time it took."

## 5. Son okuma

`tutarlilik_tarama.py` belli kalıpları **27 Kalıp ifade** başlığında uyarı olarak gösterir. Listenin temiz çıkması metnin anlaşıldığını kanıtlamaz. Bu yüzden her belge teslimden önce şu dört soruyla okunur:

1. Konuyu bilmeyen biri bu paragrafı okuyunca ne yapacağını anlıyor mu?
2. Bir cümle silinse bilgi eksilir mi? Eksilmiyorsa cümle silinir.
3. Firma adı çıkarılınca metin başka bir firmaya da uyuyor mu? Uyuyorsa firmadan bir bilgi eklenir.
4. Açıklanmamış terim veya kısaltma var mı?

Standart metinlerinden cümle kopyalanmaz. Madde numarası verilir ve ne istendiği kendi sözlerimizle anlatılır.
