# Yıllık Sürdürme ve Belgelendirme Takvimi

Bu dosya, üç yıllık belgelendirme döngüsünü ve denetim tarihinden geriye doğru önerilen hazırlık takvimini verir. Aksi açıkça belirtilmedikçe buradaki hafta ve ay sayıları uygulama **önerisidir**; ISO yönetim sistemi standartları bu işlerin planlı yapılmasını ister, kesin hafta sayısı koymaz.

## 1. Üç yıllık belgelendirme döngüsü

`00_HAFIZA/surdurme.json` dosyasında her standart için belge tarihi ve sonraki denetim türü tutulur. Bilinmeyen tarihler `null` kalır, tahmin edilmez; kesin denetim tarihini belgelendirme kuruluşu verir.

| Denetim türü (`surdurme.json` değeri) | Zamanlama | Denetimin odağı |
|---|---|---|
| Aşama 1 (`asama-1`) | İlk belgelendirme başlangıcı | Doküman seti hazır mı, kapsam ve süreçler kuruldu mu, iç tetkik ve YGG planlandı mı? |
| Aşama 2 (`asama-2`) | Aşama 1'den sonraki planlanan tarih | Yazılan süreçler sahada uygulanıyor mu, kayıtlar oluştu mu, iç tetkik ve YGG tamamlandı mı? |
| 1. Gözetim (`gozetim-1`) | Belgelendirme karar tarihinden sonra en geç 12 ay içinde; bu üst sınır belgelendirme kuruluşlarının uyduğu ISO/IEC 17021-1'den gelir, öneri değildir | Sistem yaşıyor mu, önceki bulgular etkin kapandı mı, yıllık tetkik ve YGG yapıldı mı? |
| 2. Gözetim (`gozetim-2`) | 1. gözetimden yaklaşık 12 ay sonra (belgelendirme döngüsünün 2. yılı) | Değişiklikler yönetildi mi, göstergeler izlendi mi, kalan süreçler tetkik edildi mi? |
| Yeniden belgelendirme (`yeniden-belgelendirme`) | 3 yıllık belge süresi dolmadan önce | Üç yıllık performans eğilimi, tüm kapsamın bütün olarak etkinliği ve kapsam güncelliği. |

## 2. Denetim tarihinden geriye hazırlık takvimi (öneri)

Aşağıdaki yedi adım Aşama 2, gözetim ve yeniden belgelendirme denetimleri için uygulama **önerisidir**. Firmanın kendi onaylı iç tetkik programı varsa tarih olarak o esas alınır. `surdurme.py takvim` komutu bu yedi adımın son tarihini denetim tarihinden geriye hesaplar.

| Denetimden önce (öneri) | İş | Sorumlu unvan türü | İlgili kayıt |
|---|---|---|---|
| 18 hafta önce (öneri) | Doküman gözden geçirme: politika, kapsam, süreç kartları, dış kaynaklı dokümanlar ve yürürlükteki revizyonların kontrolü | Doküman Kontrol Sorumlusu veya Yönetim Sistemi Sorumlusu | `YS-FR-05`, `YS-SK-NN`, kapsam ve politikalar |
| 16 hafta önce (öneri) | İç tetkik: kapsamdaki süreç ve maddelerin bağımsız tetkikçilerle incelenmesi | Baş Tetkikçi ve bağımsız Tetkikçiler (süreç sahibi hariç) | İç tetkik programı (`YS-*-PN-*`), `YS-FR-02` |
| 11 hafta önce (öneri) | DÖF kapatma: iç tetkik ve diğer kaynaklardan açılan DÖF'lerin kök neden, düzeltici faaliyet ve kanıtlarıyla kapatılması | DÖF Sorumlusu (ilgili süreç veya birim yöneticisi) | `YS-FR-04` |
| 8 hafta önce (öneri) | KPI ve hedef değerlendirme: eksik ayların tamamlanması, hedef dışı göstergelerin analiz edilmesi | Süreç Sahipleri ve Yönetim Sistemi Sorumlusu | `YS-FR-06` |
| 6 hafta önce (öneri) | Etkinlik doğrulama: kapatılan DÖF'lerin kapanış sonrası dönem kayıtları ve fiilî kontrollerle doğrulanması | Uygulamadan bağımsız doğrulayıcı rol (ör. Yönetim Sistemi Sorumlusu) | `YS-FR-04` |
| 4 hafta önce (öneri) | YGG: tüm standart girdilerinin sunulması, kaynak, değişiklik ve iyileştirme kararlarının alınması | Üst Yönetim (Genel Müdür) ve ilgili birim yöneticileri | `YS-FR-03` |
| 2 hafta önce (öneri) | Son kontrol: `surdurme.py durum` ile açık iş, eksik KPI, bozuk dosya ve kanıt klasörü taraması | Yönetim Sistemi Sorumlusu | `SURDURME_DURUMU.md`, `YS-LS-03` |

### Takvim neden geriye doğru kurulur?

YGG toplantısı, iç tetkik bulgularını, kapanmış DÖF sonuçlarını ve etkinlik doğrulamasını girdi olarak kullanır. Bu yüzden iç tetkik YGG'den yeterince önce biter; DÖF kapatma ve etkinlik doğrulama da YGG'ye veri verecek şekilde öne alınır. İç tetkik ile YGG'yi art arda sıkıştırmak, bulguların kapanmadan ve etkinliği doğrulanmadan masaya gelmesine yol açar.

## 3. Yıl içi tekrarlayan işler (öneri)

Belgelendirme denetimi yılda bir kez yapılır ama sistemin yaşaması yıl içi kayıtlarla sağlanır. Aşağıdaki sıklıklar genel uygulama **önerisidir**; mevzuatın koyduğu sabit süreler ayrı belirtilmiştir.

| Sıklık | İş | Sorumlu unvan türü | İlgili kayıt |
|---|---|---|---|
| Aylık (öneri) | KPI ölçümlerinin girilmesi ve hedef dışı göstergede aksiyon açılması | Süreç Sahipleri | `YS-FR-06` |
| 3 ayda bir (öneri) | Açık DÖF terminlerinin, risk aksiyonlarının ve değişiklik kayıtlarının gözden geçirilmesi | Yönetim Sistemi Sorumlusu | `YS-FR-04`, ilgili risk ve değişiklik kayıtları |
| En geç 6 ayda bir (mevzuat) / ara kontrol (öneri) | Periyodik kişisel veri imha işlemi (altı aylık üst sınır 27701'den değil İmha Yönetmeliği m.11/2'den gelir; saklama ve imha politikası hazırlamış her veri sorumlusu için geçerlidir); diğer standartlarda ara hedef kontrolü (öneri) | Kişisel Veri Sorumlu Rolü / Yönetim Sistemi Sorumlusu | `YS-KV-LS-02`, `YS-BG-PR-07`, `YS-FR-06` |
| Yılda en az bir (öneri / standart planı) | Bağlam ve ilgili taraf değerlendirmesi, risk değerlendirme yenilemesi, yetkinlik ve farkındalık eğitimi, enerji gözden geçirmesi (50001), uygunluk değerlendirmesi (14001/45001/50001), tatbikatlar (14001/45001/22301) | İlgili Süreç Sahipleri ve Yönetim Sistemi Sorumlusu | `YS-LS-01`, `YS-FR-01`, standart risk, uygunluk ve tatbikat kayıtları |

## 4. `surdurme.json` dosyasını güncel tutma

`surdurme.py durum` ve `surdurme.py takvim` komutları `00_HAFIZA/surdurme.json` dosyasını okur:

1. Her iç tetkik tamamlandığında `son_ic_tetkik`, her YGG tamamlandığında `son_ygg` alanını `YYYY-AA-GG` biçiminde güncelle.
2. Her belgelendirme denetimi bittiğinde `belgelendirme[]` içindeki `sonraki_denetim` türünü ve belgelendirme kuruluşunun verdiği yeni tarihi işle.
3. Henüz kesinleşmemiş tarihi `null` bırak; `durum` ve `takvim` raporları bu alanı "bilgi verilmedi" diye gösterir.
4. İç tetkik veya YGG üzerinden 12 aydan fazla geçtiyse `surdurme.py durum` bunu açık madde olarak raporlar; geçmişe dönük sahte tarih yazılmaz, yeni tarih planlanıp uygulanır.

## 5. Aşama 1 ile Aşama 2 arasındaki fark

İlk belgelendirmede Aşama 1 öncesi dokümanların tamamlanması, kapsamın onaylanması ve iç tetkik ile YGG tarihlerinin planlanması beklenir. Aşama 2 öncesinde ise en az bir tam iç tetkik döngüsünün, buna bağlı DÖF kayıtlarının ve en az bir YGG tutanağının oluşmuş olması gerekir; en az 3 aylık KPI ölçümü önerilir; standart ay sayısı vermez. İki aşama arasındaki süreyi belgelendirme kuruluşuyla netleştirip yukarıdaki geriye dönük takvimi Aşama 2 tarihine göre kurmak en az sürpriz yaratan yoldur.
