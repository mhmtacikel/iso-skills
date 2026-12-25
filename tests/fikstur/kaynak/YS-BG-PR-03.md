## Amaç

Bu prosedür, KuzeyBulut Yazılım Teknolojileri A.Ş. bünyesinde tespit edilen bilgi güvenliği vakalarının ve olaylarının bildirilmesi, önceliklendirilmesi, sınırlandırılması, çözümlenmesi ve olay sonrası derslerin kayıt altına alınması için izlenecek adımları belirler.

## Kapsam

Bu prosedür, İstanbul Ataşehir merkez ofisi ile üretim ve test bulut ortamlarındaki tüm bilgi sistemlerini, yazılım geliştirme altyapısını, çalışanları, yüklenicileri ve üçüncü taraf bakım personelini kapsar.

- Üretim bulut sunucuları, veri tabanları ve kaynak kod depoları
- Kurumsal e-posta, kimlik doğrulama ve ofis ağı bileşenleri
- Çalışan iş istasyonları, mobil cihazlar ve uzaktan erişim bağlantıları

## Tanımlar

{{tablo:tanimlar}}

## Roller ve Sorumluluklar

Olay müdahale sürecinde görev alan roller ve sorumlulukları aşağıdaki tabloda tanımlanmıştır.

{{tablo:roller}}

## Uygulama

### Bildirim ve Sınıflandırma

Herhangi bir güvenlik zafiyeti, olağandışı sistem davranışı veya veri ihlali şüphesi fark eden çalışan, olayı 15 dakika içinde kurumsal destek portalı veya acil güvenlik hattı üzerinden Destek Masası Sorumlusu'na bildirir.

1. Destek Masası Sorumlusu, bildirimi YS-BG-FR-12 Bilgi Güvenliği Olay Bildirim ve Takip Formu kaydına işler ve vaka numarası üretir.
2. Bilgi Güvenliği Sorumlusu, ilk değerlendirmeyi yaparak olayı aşağıdaki öncelik matrisine göre sınıflandırır.
3. Kritik (Ö1) ve Yüksek (Ö2) sınıfındaki olaylarda Teknoloji Direktörü en geç 30 dakika içinde bilgilendirilir.

{{tablo:oncelik_matrisi}}

### Sınırlama, Temizleme ve Kurtarma

Sistem ve Ağ Yöneticisi, olayın yayılmasını durdurmak amacıyla etkilenen hesapları askıya alır, ilgili ağ segmentini yalıtır ve güvenlik duvarı kurallarını günceller.

1. Etkilenen bileşenin belleği ve disk anlık görüntüsü alınmadan sistem yeniden başlatılmaz.
2. Zararlı bileşenler veya yetkisiz yapılandırma değişiklikleri temizlenir; parola ve erişim anahtarları yenilenir.
3. Servisler, bütünlüğü doğrulanmış son temiz yedekten geri yüklenir ve 24 saat boyunca artırılmış izleme altında tutulur.

### Kanıt Toplama ve Yasal Bildirim

Sistem ve Ağ Yöneticisi, olayla ilişkili erişim kütüklerini, uygulama günlüklerini ve sistem anlık görüntülerini SHA-256 özet değerleriyle birlikte BGYS-KY-07 Olay Müdahale Kanıt Zinciri Kaydı dosyasına işler.

Kişisel veri ihlali tespit edildiğinde Hukuk Danışmanı 48 saat içinde bildirim taslağını tamamlar; Bilgi Güvenliği Sorumlusu ve Genel Müdür onayıyla Kişisel Verileri Koruma Kurumu bildirimi en geç 72 saat içinde iletilir.

> Kanıt niteliği taşıyan dosyalar değiştirilmeden salt okunur arşive kopyalanır; inceleme yalnızca çalışma kopyası üzerinde yürütülür.

### Olay Sonrası Değerlendirme ve Ölçütler

Kritik (Ö1) ve Yüksek (Ö2) olayların kapanmasını izleyen 5 iş günü içinde Bilgi Güvenliği Sorumlusu liderliğinde değerlendirme toplantısı yapılır ve YS-BG-FR-13 Olay Sonrası Kök Neden ve Ders Çıkarma Raporu hazırlanır. Çıkarılan düzeltici faaliyetler risk değerlendirme kaydına işlenir.

{{tablo:olcutler}}

## Kayıtlar ve Saklama

Bu prosedürün uygulanması sırasında üretilen kayıtlar aşağıdaki tabloda belirtilen süreler boyunca erişim kontrollü dijital arşivde saklanır.

{{tablo:kayitlar}}

## İlgili Dokümanlar

- YS-BG-PL-01 — Bilgi Güvenliği Politikası
- YS-BG-PR-01 — Doküman Kontrol Prosedürü
- YS-BG-PR-05 — Risk Değerlendirme ve İşleme Prosedürü
- YS-BG-PN-02 — İş Sürekliliği ve Olağanüstü Durum Planı
- YS-BG-FR-12 — Bilgi Güvenliği Olay Bildirim ve Takip Formu
- YS-BG-FR-13 — Olay Sonrası Kök Neden ve Ders Çıkarma Raporu
