# Enerji Gözden Geçirmesi, Gösterge ve Referans Çizgisi

## İçindekiler

- 1. Zincir
- 2. Enerji türleri ve tüketim
- 3. Önemli enerji kullanımını seçme
- 4. Her önemli kullanım için bulunacaklar
- 5. Fırsatları sıralama
- 6. Gösterge seçme
- 7. Referans çizgisi ve normalizasyon
- 8. Sapma ve iyileşmenin kanıtı
- 9. Ne zaman yenilenir

Yöntemler onaylı başlangıç önerisidir; standart belirli bir formül istemez. Firmanın çalışan bir yöntemi varsa korunur ve `YS-EN-PR-01` ile `YS-EN-PR-02` içine yazılır.

## 1. Zincir

Fatura ve sayaç (`YS-EN-LS-03`) → gözden geçirme ve önemli kullanımlar (`YS-EN-LS-01`) → gösterge ve referans çizgisi (`YS-EN-LS-02`) → hedef (`YS-FR-06`) → eylem planı (`YS-EN-PN-02`) → işletme ölçütü (`YS-EN-LS-05`) ve talimat → sapma incelemesi (`YS-EN-FR-03`) → yeniden gözden geçirme.

Zincirin bir halkası eksikse denetçi oradan sorar: hedefi olan ama göstergesi olmayan kullanım, göstergesi olan ama referansı olmayan sistem gibi.

## 2. Enerji türleri ve tüketim

- Sınırdan giren her tür yazılır: elektrik, doğal gaz, akaryakıt, kömür, LPG, satın alınan buhar veya ısı, yerinde üretilen güneş enerjisi, geri kazanılan ısı.
- En az son 12 ay, varsa son 36 ay kullanılır. Geçmiş ve bugünkü tüketim yan yana durur, gelecek yıl için tahmin ve dayanağı yazılır.
- Türleri toplamak için tek birim seçilir (kWh veya TEP). Çevrim katsayısının kaynağı ve tarihi kayıtta bulunur; kaynağı bilinmeyen katsayı kullanılmaz.
- Basınçlı hava ve tesiste üretilen buhar ayrı tür olarak ikinci kez toplanmaz; onları üreten elektrik veya gaz zaten sayılmıştır.
- Ölçüm yoksa tahmin yapılabilir: güç × çalışma saati × yük oranı. Satır "tahmin" diye işaretlenir ve veri planına ölçüm işi yazılır.

## 3. Önemli enerji kullanımını seçme

1. Kullanımlar tüketime göre büyükten küçüğe sıralanır.
2. Birikimli pay %80'e ulaşana kadar olanlar önemlidir. %80'i aşan ilk satır da dahildir.
3. Kalanlardan iyileştirme potansiyeli yüksek olanlar gerekçesiyle eklenir: eski ekipman, boşta çalışma, kaçak, hızlı geri ödeme.
4. Oran firmaya göre değişebilir; seçilen oran ve nedeni prosedürde yazar.

Kullanım; tesis, sistem, süreç veya ekipman düzeyinde tanımlanabilir. "Elektrik" bir enerji türüdür, kullanım değildir. "Kompresör odası" bir kullanımdır.

## 4. Her önemli kullanım için bulunacaklar

| Bilgi | Örnek |
|---|---|
| İlgili değişken: sık değişir, tüketimi belirgin etkiler | Üretim tonu, dış sıcaklık, çalışma saati |
| Statik faktör: seyrek değişir | Vardiya sayısı, bina alanı, ürün çeşidi |
| Bugünkü performans | 0,121 kWh/m³ basınçlı hava |
| Etkileyen kişiler (unvan, yüklenici dahil) | Bakım ustası, kompresör servis firması |
| Ölçüm noktası | Kompresör odası alt sayacı |

## 5. Fırsatları sıralama

Her fırsat için yıllık tasarruf (kWh, TEP ve TL), yatırım ve basit geri ödeme süresi hesaplanır: geri ödeme (yıl) = yatırım ÷ yıllık net tasarruf. Yasal zorunluluk öne alınır, sonra kısa geri ödeme gelir. Yatırımsız işler (ayar, kapatma, kaçak giderme) beklemeden eylem planına girer. Seçilmeyen fırsat silinmez, nedeni yazılır.

## 6. Gösterge seçme

| Durum | Gösterge |
|---|---|
| Tek ürün, sabit tüketim az | Birim tüketim: kWh/ton |
| Sabit tüketim yüksek veya değişken var | Model: beklenen tüketim = sabit + katsayı × değişken |
| Bina | Hava koşuluna göre düzeltilmiş tüketim, kWh/m² |
| Verim ölçülebilen ekipman | Çıktı ÷ girdi, ör. kazan verimi |

Birim tüketim sabit yükü gizler: üretim artınca kWh/ton verim değişmeden düşer. Sabit yük belirginse model kullanılır. Toplam tüketim tek başına, üretimi değişen tesiste gösterge olarak yetmez.

## 7. Referans çizgisi ve normalizasyon

- Dönem en az 12 aydır ve işin bütün mevsimlerini kapsar. Olağan dışı ay (uzun duruş, yangın) çıkarılırsa nedeni yazılır.
- Değişken belirgin etki yapıyorsa düzeltme yapılır. `YS-EN-LS-02` tek değişkenli doğrusal modeli hesaplar: sabit, katsayı ve R².
- R² 0,75'in altındaysa form "model zayıf" uyarısı verir. Bu sınır bizim önerimizdir. Zayıf model kullanılmaz; başka değişken, daha sık veri veya alt sayaç aranır.
- Katsayı ters işaretliyse (üretim arttıkça tüketim düşüyor) veride hata aranır.
- Birden çok değişken gerekiyorsa hesap ayrı dosyada yapılır; yöntem, veri ve sonuç `YS-EN-LS-02` içinde kaynak gösterilir.
- Gerçekleşen ile karşılaştırma aynı koşulda yapılır: o ayın değişkeni modele konur, çıkan beklenen tüketim gerçekleşenle karşılaştırılır.

Çizgi şu durumlarda yenilenir: gösterge artık performansı yansıtmıyor, statik faktör belirgin değişti (yeni hat, üçüncü vardiya) veya prosedürdeki dönem geldi. Eski çizgi silinmez; değişiklik tarihi, nedeni ve onaylayan unvan kaydedilir. Hedef tutmadığı için çizgi değiştirilmez.

## 8. Sapma ve iyileşmenin kanıtı

- Gerçekleşen tüketim beklenenden yazılı sınırdan fazla sapıyorsa `YS-EN-FR-03` açılır. Başlangıç önerisi %10'dur; firma kendi verisinin dalgalanmasına göre belirler.
- Aşağı yönlü büyük sapma da incelenir: sayaç arızası veya eksik fatura olabilir.
- İyileşme, göstergenin referans çizgisine göre düzelmesiyle gösterilir. Her göstergenin düzelmesi gerekmez; kapsamın bütününde iyileşme aranır.
- Üretim düştüğü için azalan tüketim iyileşme değildir.
- Güneş paneli kurmak satın alınan elektriği azaltır ama aynı iş için harcanan enerjiyi azaltmaz; tek başına performans iyileşmesi sayılmaz. Üretimi ayrı izlenir.

## 9. Ne zaman yenilenir

Yılda en az bir kez (öneri) ve tesis, ekipman, sistem veya enerji kullanan süreçte büyük değişiklik olduğunda. Bütün bölümler aynı anda yenilenmek zorunda değildir; her bölümde son güncelleme tarihi bulunur. Değişiklik `YS-PR-02` formundan tetiklenir.
