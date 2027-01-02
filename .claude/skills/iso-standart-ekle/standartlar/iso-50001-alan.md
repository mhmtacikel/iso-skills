# ISO 50001: alan özeti (S3)

Durum: kullanıcı onayladı (2027-01-02, sohbet). Okuma tarihi: 2027-01-02. Tarihler ve sayılar aşağıdaki resmî metinlerden okundu.

## Kaynaklar

- Kanun: 5627 sayılı Enerji Verimliliği Kanunu, https://www.mevzuat.gov.tr/MevzuatMetin/1.5.5627.pdf
- Yönetmelik: Enerji Kaynaklarının ve Enerjinin Kullanımında Verimliliğin Artırılmasına Dair Yönetmelik (RG 27/10/2011-28097, son değişiklik RG 21/9/2024-32669), https://www.mevzuat.gov.tr/MevzuatMetin/yonetmelik/7.5.15437.pdf
- Ceza tebliği: 2027/2 (RG 30/12/2026-33476), https://www.mevzuat.gov.tr/MevzuatMetin/yonetmelik/9.5.47470.pdf

## Kim yükümlü

| Kuruluş | Eşik | Dayanak |
|---|---|---|
| Endüstriyel işletme | Yıllık 1.000 TEP ve üzeri | Yön. md. 9/1 |
| Ticari bina, hizmet binası | 20.000 m² veya 500 TEP ve üzeri | Yön. md. 9/2 |
| Kamu binası | 10.000 m² veya 250 TEP ve üzeri | Yön. md. 9/2 |
| Elektrik üretim tesisi | 100 MW ve üzeri | Yön. md. 25/1 |
| Organize sanayi bölgesi | En az 50 faal işletme (enerji yönetim birimi) | Yön. md. 9/3 |

Tüketimde son üç yılın ortalaması esas alınır. Yeni kurulan yerde ilk yıl tüketimi sınırın iki katını aşarsa ortalama beklenmez (md. 9/6). Takip kuruluşun kendi sorumluluğundadır.

## Yükümlülükler

| Yükümlülük | Süre | Dayanak |
|---|---|---|
| ISO 50001 kurmak ve TÜRKAK'ın akredite ettiği kuruluş aracılığıyla belgelendirmek | 2023 sonunda doldu | Yön. md. 8/2, geçici md. 14 |
| Sertifikalı enerji yöneticisi görevlendirmek ve bildirmek | Ayrılışı 15 iş günü, yenisini 60 takvim günü içinde | Yön. md. 9 |
| 50.000 TEP ve üzeri özel sektör işletmesinde enerji yönetim birimi kurmak | Sürekli | Yön. md. 9/4 |
| Enerji tüketim bilgilerini Bakanlığa bildirmek | Her yıl mart sonu | Kanun md. 7, Yön. md. 9/A |
| Enerji etüdü | Endüstriyel işletme 4 yılda bir, bina 7 yılda bir; rapor izleyen yılın mart sonuna kadar | Yön. md. 10/1 |
| Etütte kalibrasyonlu cihaz kullanmak | Her etütte | Kanun md. 7/1-g |

Enerji yönetimi yükümlülüğüne uyulmazsa önce ihtar verilir; 30 günde giderilmezse 2027 için idari para cezası 829.150 TL'dir (Kanun md. 10/1-a-8). Ceza enerji harcamasının %20'si veya gelirin %5'i ile sınırlanabilir. Aynı fiil bir yıl içinde tekrarlanırsa artırılır.

Eşiğin altındaki kuruluşta ISO 50001 bu yönetmeliğe göre zorunlu değildir; set gönüllü kuruluş için de çalışır.

## Koşula bağlı mevzuat (S4'te resmî metinden okunacak)

Binalarda Enerji Performansı Yönetmeliği, 7552 sayılı İklim Kanunu, 3516 sayılı Ölçüler ve Ayar Kanunu. Bu özette ayrıntısı doğrulanmış sayılmaz. TEP çevrim katsayıları Bakanlığın yayımladığı hesap yönteminden alınacak.

## Yöntem önerileri (standart şartı değil, bizim seçimimiz)

1. **Risk ve fırsat:** Olasılık (1-5) × Etki (1-5) puanlıdır; öncelik eşikleri 9001 ve 14001 setleriyle aynıdır (15 ve üstü Yüksek, 8–14 Orta, 7 ve altı Düşük). Kullanıcı ilk onayladığı puansız öneriyi 2027-01-02'de sohbette puanlıya çevirdi. Puanlama standart şartı değildir.
2. **Önemli enerji kullanımı:** Tüketimi büyükten küçüğe sıralayıp toplamın %80'ini oluşturanlar seçilir. Bunun dışında kalıp iyileştirme potansiyeli yüksek olan da gerekçesiyle eklenir. Oranı firma değiştirebilir.
3. **Fırsat sıralaması:** Yıllık tasarruf (TEP ve TL), yatırım ve geri ödeme süresi hesaplanır; yasal zorunluluk varsa öne alınır.
4. **Gösterge ve referans çizgisi:** Değişken etkisi yoksa basit oran, varsa Excel'de doğrusal model. En az 12 aylık veri aranır; model veriyi yeterince açıklamıyorsa form uyarır ve kullanılmaz.
5. **Enerji etüdü ve iç tetkik** ayrı kayıtlardır; etüt, gözden geçirmeye veri olarak bağlanır.
