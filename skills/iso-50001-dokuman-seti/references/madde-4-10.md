# ISO 50001 Madde 4–10 Uygulama Rehberi

## İçindekiler

- Nasıl kullanılır
- Madde 4: Bağlam ve kapsam
- Madde 5: Liderlik
- Madde 6: Enerji planlaması
- Madde 7: Destek
- Madde 8: İşletme
- Madde 9: Performans
- Madde 10: İyileştirme
- Diğer standartlarla birlikte kurarken

## Nasıl kullanılır

Her madde için üç şey yazılıdır: sette nerede karşılandığı, içerikte mutlaka bulunacak firma bilgisi ve denetçinin soracağı soru. Maddelerin adları ve kanıtları `scripts/standartlar/iso-50001.json` paketindedir. Yazılı bilgi zorunluluğu `references/dokuman-listesi.md` içinde `Z` ile gösterilir; `İ` satırı için "standart bu belgeyi istiyor" denmez.

İki soru bütün sistemin omurgasıdır: **Enerjinin çoğu nereye gidiyor? İyileştiğimizi hangi hesapla gösteriyoruz?** Belgeler bu iki soruya firma verisiyle cevap veremiyorsa set tamamlanmış sayılmaz.

## Madde 4: Bağlam ve kapsam

| Madde | Yeri | Firmaya özgü bilgi | Denetçi sorar |
|---|---|---|---|
| 4.1 | `YS-LS-01` | Enerji fiyatı, arz kesintisi, ekipman yaşı, karbon maliyeti, iklim değişikliği kararı ve gerekçesi | Bu konulardan hangisi planınızı değiştirdi? |
| 4.2 | `YS-LS-01`, `YS-EN-LS-06` | Bakanlık, müşteri, grup şirketi, dağıtım şirketi, kiracı beklentileri; TEP hesabı ve yükümlülük sonucu | Hangi yasal şart sizi kapsıyor, nereden biliyorsunuz? |
| 4.3 | `YS-EN-PL-00` | Adres, bina, hat, araçlar; sınırdan giren enerji türleri; ortak kullanım ve ayrıldığı sayaç | Kazan dairesi başka firmayla ortaksa tüketimi nasıl ayırıyorsunuz? |
| 4.4 | `YS-EK-01`, süreç kartları | Enerji planlamasının bakım, üretim, satın alma ve yatırım süreçlerine bağlandığı yer | Bakım süreci enerji sonucunu nereden alıyor? |

Kapsam için iki engel vardır: kuruluşun yönetemediği enerji kapsama alınmış gibi yazılamaz; yönettiği bir enerji türü de dışarıda bırakılamaz.

## Madde 5: Liderlik

- **5.1:** Üst yönetimin kaynak kararı, onayladığı eylem planı ve kurduğu ekip kayıtla gösterilir (`YS-FR-03`, `YS-EN-FR-04`). "Yönetim destekler" cümlesi kanıt değildir.
- **5.2:** `YS-EN-PL-01` bir sayfadır. Firmanın işi, başlıca enerji türleri, hedef çerçevesi, kaynak ve yasal uyum sözü, iyileştirme sözü, verimli satın alma ve tasarım desteği bulunur. Yıllık sayısal hedef politikaya değil `YS-FR-06` dosyasına yazılır.
- **5.3:** Enerji yönetim ekibi unvanla kurulur: üretim, bakım, satın alma ve mali işler önerilir. Küçük firmada tek kişi olabilir. Yasaya göre görevlendirilen enerji yöneticisi ekipte yer alır; iki görev aynı yazıda ayrı başlıkla tanımlanır.

Denetçi sorar: Ekip en son hangi kararı aldı? Göstergelerin doğru olduğundan üst yönetim nasıl emin oluyor?

## Madde 6: Enerji planlaması

Setin en özgün kısmıdır. Yöntem: `references/enerji-gozden-gecirmesi.md`.

| Madde | Yeri | Firmaya özgü bilgi | Denetçi sorar |
|---|---|---|---|
| 6.1 | `YS-EN-LS-07` | Yöntem sonucunu veya sistemi tehlikeye atan olaylar ve fırsatlar; olasılık ve etki puanı, önceliğe göre yapılacak iş | Yaptığınız iş riski azalttı mı, nasıl anladınız? |
| 6.2 | `YS-FR-06`, `YS-EN-PN-02` | Hedefin göstergesi, referansı, bitiş tarihi; her işin kaynağı, sorumlusu ve doğrulama yöntemi | Tasarrufu ölçtünüz mü, yoksa tedarikçinin beyanı mı? |
| 6.3 | `YS-EN-PR-01`, `YS-EN-LS-01` | Tür ve kullanım dökümü, önem ölçütü, değişkenler, etkileyen unvanlar, sıralı fırsatlar, gelecek tahmini | Listede bir alttaki kullanım neden önemli değil? |
| 6.4 | `YS-EN-PR-02`, `YS-EN-LS-02` | Gösterge, birimi, neden uygun olduğu, güncelleme kuralı | Bu gösterge üretim değişince yanıltır mı? |
| 6.5 | `YS-EN-PR-02`, `YS-EN-LS-02` | Referans dönemi, düzeltme yöntemi, statik faktörler, çizgi değişiklikleri | Yeni hat gelince çizgiyi neden değiştirmediniz? |
| 6.6 | `YS-EN-PN-01`, `YS-EN-LS-04` | Ne, nereden, kim, ne sıklıkla; cihazın doğruluğu nasıl gösteriliyor | Bu sayacın doğru ölçtüğünü gösterin. |

6.3 değişiklik planlaması maddesi değildir. Başka standartlardaki 6.3 ile karıştırma; enerjide değişiklik 6.3 (gözden geçirmeyi yenileme) ve 8.1 içinde ele alınır.

## Madde 7: Destek

- **7.1:** Alt sayaç, yazılım ve ölçüm cihazı da kaynaktır; kararı `YS-FR-03` içinde görünür.
- **7.2:** Matriste önemli enerji kullanımını çalıştıran ve bakımını yapan unvanlar ile dış servis bulunur. Eğitimin işe yaradığı sahada kontrol edilir: ayar değeri doğru mu, kaçak bildirildi mi?
- **7.3:** Çalışan kendi işinin etkisini somut söyler: "Kompresör boşta çalışınca elektrik harcar, vardiya sonunda kapatırım."
- **7.4:** Çalışan önerisinin nereye yazıldığı ve ne zaman cevaplandığı belirlenir. Önerileri `YS-EN-LS-08` içinde tutmak bizim önerimizdir.
- **7.5:** Ortak `YS-PR-05` yeterlidir. Ekipman kataloğu, hava verisi, etüt raporu ve mevzuat dış kaynaklı belge olarak izlenir.

## Madde 8: İşletme

- **8.1:** Her önemli kullanım için `YS-EN-LS-05` satırı vardır: ayar değeri ve izin verilen aralık, çalışma saati, bakım işi ve sıklığı, sapınca yapılacak iş, bilgilendirilen unvan. Dışarıya işletilen kazan veya soğutma da listededir ve ölçüt sözleşmeye yazılır.
- **8.2:** `YS-EN-FR-01` yeni, değişen veya yenilenen tesis, ekipman ve süreç için doldurulur. Seçenekler, kullanım ömrü boyunca enerji tüketimi ve kararın şartnameye girişi yazılır. Tam bir yaşam döngüsü analizi gerekmez. Firma tasarım yapmıyor olsa da yatırım ve yenileme kararı bu maddeye girer.
- **8.3:** `YS-EN-FR-02` teklifleri ömür boyu enerji maliyetiyle karşılaştırır. Önemli kullanımı etkileyen alımda enerji ölçütünün tedarikçiye bildirildiği yazı saklanır. Enerji alımı için de (uygulanabiliyorsa) miktar, kalite ve süreklilik şartı yazılır.

Denetçi sorar: Bu ayar değerini kim belirledi? Son alınan motorda enerji karşılaştırmasını gösterin.

## Madde 9: Performans

- **9.1.1:** `YS-EN-LS-02` beklenen ve gerçekleşen tüketimi karşılaştırır. Sınırı aşan ay için `YS-EN-FR-03` açılır. Eylem planlarının sonucu aynı dönemde değerlendirilir.
- **9.1.2:** Uygunluk değerlendirmesi mevzuat listesini güncellemek değildir; her şart için kanıta bakılır, sonuç ve tarih yazılır.
- **9.2:** Tetkik hem sistemin şartlara uyduğunu hem performansın iyileşip iyileşmediğini inceler. Tetkikçi kendi işini tetkik etmez. Enerji etüdü raporu kanıt olabilir, tetkikin yerine geçmez.
- **9.3:** Tutanakta hedeflere ulaşma, gösterge sonucu ve eylem planı durumu ayrı girdi olarak bulunur. Kararlar gösterge, referans çizgisi, hedef, kaynak ve yetkinlik başlıklarını da kapsar.

## Madde 10: İyileştirme

- **10.1:** Tüketim sapması kendiliğinden uygunsuzluk değildir. Kural uygulanmamışsa veya sistemde eksik varsa `YS-FR-04` açılır.
- **10.2:** İyileşme kanıtı `YS-EN-LS-02` özetidir. Henüz karşılaştırılacak dönem oluşmadıysa bu açıkça yazılır; tahmini iyileşme gerçekleşmiş gibi gösterilmez. Yeni kurulan sistemde belgelendirme öncesi bu eksik kullanıcıya K2 planında söylenir.

## Diğer standartlarla birlikte kurarken

Ortak dokümanlar tek kalır. Çevre yönetimiyle birlikte kuruluyorsa tüketim verisi tek yerde, `YS-EN-LS-03` içinde tutulur ve çevre kaydı ona bağlanır. Enerji riskleri `YS-EN-LS-07` içinde kalır; puan ölçeği diğer setlerle aynı olduğu için öncelikler karşılaştırılabilir. Kalite sistemiyle birlikte tasarım ve satın alma formlarına enerji bölümü eklenebilir; ayrı form açmak gerekmez.
