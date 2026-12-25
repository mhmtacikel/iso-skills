# Hizmet yönetimi Risk Soruları

Bu sorular risk **bulmak** içindir; hazır risk listesi değildir. Her hizmet için sorulur, yanıt firmanın kendi kaydından doğrulanır. Beş adımın tamamı: `references/risk-cercevesi.md` bölüm 3.

## Sorular

| No | Soru | Nereye bakılır | Madde |
|---|---|---|---|
| 1 | Bu hizmetin son on iki ayda hedefi tutturamadığı aylar hangileri ve nedeni neydi? | SLA raporları, problem kayıtları | 6.1, 9.4 |
| 2 | Hizmet hangi yapılandırma öğesine bağlı ve bu öğenin kaydı güncel mi? | CMDB, son doğrulama tarihi | 8.2.6 |
| 3 | Tedarikçinin çözüm süresi müşteriye verdiğimiz süreden uzun mu? | SLA, OLA ve tedarikçi sözleşmesi hizalama tablosu | 8.3.3, 8.3.4 |
| 4 | Hizmet kapasitesi beklenen büyümede hangi ay yetmez? | Kapasite planı, kullanım eğilimi | 8.4.3 |
| 5 | Acil değişikliklerin kaçı kesintiye yol açtı? | Değişiklik ve olay kayıtları | 8.5.1 |
| 6 | Yayın başarısız olursa geri dönüş adımı denenmiş mi? | Yayın planı, geri dönüş denemesi | 8.5.3 |
| 7 | Tekrarlayan olaylardan hangisinin kök nedeni hâlâ bilinmiyor? | Olay ve problem kayıtları | 8.6.1, 8.6.3 |
| 8 | Hizmetin kullanılabilirlik ve süreklilik hedefi müşterinin gerçek ihtiyacıyla aynı mı? | Müşteri görüşmesi, SLA, kullanılabilirlik planı | 8.7.1, 8.7.2 |
| 9 | Hizmet hangi müşteri verisini tutuyor ve bu veri için güvenlik şartı var mı? | Hizmet kataloğu, sözleşme güvenlik eki | 8.7.3 |
| 10 | Hizmeti yalnız bir kişi veya ekip mi ayakta tutuyor? | Yetkinlik matrisi, nöbet listesi | 7.2, 6.1 |
| 11 | Devredilen veya kapatılan hizmette müşteri verisi ve lisanslar ne oluyor? | Hizmet geçiş planı, kapanış kontrol listesi | 8.5.2 |

Süreç sahibine soruların tamamı gönderilmez. Kayıtlardan yanıtlanabilenler önce danışman tarafından yanıtlanır; sahibine yalnız açık kalanlar ve teyit edilecek adaylar sorulur.

## Sektör araştırması

Firmanın faaliyet alanı ve kullandığı ürün türleriyle aranır; firma adı aramaya yazılmaz.

- **Bakılacak yerler:** Kullanılan bulut ve yazılım sağlayıcılarının kesinti raporları, benzer hizmet sağlayıcıların yayımladığı olay analizleri, BTK duyuruları.
- **Aday kaydı:** olayın özeti, bağlantı, yayın tarihi ve firmadaki karşılığı (hangi hizmet). Firmada karşılığı bulunmayan olay aday olmaz.
- **Güncellik:** son iki yılın kaynakları önceliklidir. Ulaşılamayan kaynak dayanak gösterilmez.
