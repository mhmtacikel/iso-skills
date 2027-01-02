# Yönetimin Gözden Geçirmesi (YGG) Girdileri ve Standart Farkları

Bu dosya, dokuz ISO yönetim sistemi standardının YGG girdilerini ve bu girdilerin geldiği kayıt kodlarını özetler. Standart metni aktarılmaz; madde numaraları, kayıt kodları ve **Şart / Öneri** ayrımları çalışma özetidir. Tutanağı onaylamadan önce etiketleri elindeki standart metninin gözden geçirme maddesiyle karşılaştır.

## 1. YGG maddesi ve ana kayıtlar

Dokuz standartta YGG maddesi **9.3**'tür (ISO/IEC 27701:2019 eklenti sürümünde **5.7.3**); ISO 10002'de **8.6**'dır (kılavuz standarttır; aşağıda "Şart" etiketi kılavuz çekirdeğini gösterir). Tüm standartlarda toplantı tutanağı `YS-FR-03` koduyla tutulur. Prosedür kodu 9001, 14001, 45001, 50001, 27001, 22301 ve 10002'de `YS-PR-08`; 20000-1, 27701 ve 42001'de `YS-PR-07` içindedir.

`surdurme.py hazirlik --tur ygg` komutu açık DÖF'leri, hedef dışı ve ölçülmemiş KPI'ları, 12 ayı aşan tetkik/YGG tarihlerini otomatik toplayıp `<proje>/06_HAZIRLIK/YGG Girdi Dosyası.docx` dosyasını üretir. Karar ve sonuç alanlarını boş bırakır; bu alanlar toplantıda doldurulur.

## 2. Dokuz standartta ortak girdiler

| Ortak girdi | Tür | İlgili madde | Kaynak kayıt kodu |
|---|---|---|---|
| Önceki YGG kararlarının durumu | Şart | 9.3 (10002: 8.6; 27701:2019: 5.7.3) | `YS-FR-03` |
| İç ve dış hususlardaki değişiklikler (iklim değişikliği dahil) | Şart | 4.1 (10002: 5.1; 27701:2019: 5.2.1) | `YS-LS-01` (27001: `YS-BG-FR-01`, 20000-1: `YS-HY-FR-01`, 22301: `YS-İS-FR-01`, 42001: `YS-YZ-FR-01`, 27701: `YS-KV-FR-00`) |
| İlgili tarafların ihtiyaç ve beklentilerindeki değişiklikler | Şart (9001:2026, 14001, 45001, 27001, 27701:2025, 42001) / Öneri (diğerleri) | 4.2 (22301: 4.2.1–4.2.2; 10002: 5.1; 27701:2019: 5.2.2) | `YS-LS-01` |
| Hedeflere ulaşma durumu, KPI ve izleme-ölçme sonuçları | Şart | 6.2, 9.1 / 9.1.1 (10002: 6.2, 8.4; 27701:2019: 5.4.2, 5.7.1) | `YS-FR-06` |
| Uygunsuzluklar ve düzeltici faaliyetlerin durumu | Şart | 10.2 (22301 ve 20000-1: 10.1; 10002: 8.7; 27701:2019: 5.8.1) | `YS-FR-04` |
| İç tetkik sonuçları | Şart | 9.2 (10002: 8.5; 27701:2019: 5.7.2) | `YS-FR-02` |
| Kaynak yeterliliği | Şart (9001, 14001, 45001, 20000-1) / Öneri (27001, 42001, 27701, 22301, 10002) | 7.1 (10002: 6.4; 27701:2019: 5.5.1) | `YS-FR-03`, `YS-FR-01` |
| Sürekli iyileştirme fırsatları | Şart | 10.1 / 10.3 (22301 ve 20000-1: 10.2; 10002: 8.7; 27701:2019: 5.8.2) | `YS-FR-03`, `YS-FR-06` |

Ortak çıktılar üç karar başlığında toplanır: iyileştirme fırsatları, yönetim sisteminde değişiklik ihtiyaçları ve kaynak kararları (`YS-FR-03`).

## 3. Standartlara özgü YGG farkları

### ISO 9001 (`9.3`, 2026 ve 2015)

- **Şart:** Müşteri memnuniyeti ve geri bildirimleri (`9.1.2`; `YS-KY-LS-11`, `YS-KY-FR-04`, `YS-KY-FR-05`); süreç performansı ve ürün/hizmet uygunluğu (`8.6`, `8.7`; `YS-KY-LS-12`, `YS-KY-LS-13`); dış tedarikçi performansı (`8.4.1`; `YS-KY-LS-06`); risk (`6.1.2`) ve fırsat (`6.1.3`) aksiyonlarının etkinliği (2026'da ayrı; `YS-KY-LS-02`); 2026'da ilgili tarafların ihtiyaç ve beklentilerindeki değişiklikler (`9.3.2 c`; `YS-LS-01`).
- **Öneri:** Kalite kültürü ve etik davranış değerlendirmesi (`YS-KY-PL-02`, `YS-FR-01`).

### ISO 14001 (`9.3`, 2026 ve 2015)

- **Şart:** Önemli çevre boyutlarındaki değişiklikler (`6.1.2`; `YS-ÇY-LS-01`); uygunluk yükümlülüklerindeki değişiklikler ve yerine getirilme durumu (`6.1.3`, `9.1.2`; `YS-ÇY-LS-04`, `YS-ÇY-LS-05`); risk ve fırsatlardaki değişiklikler (`6.1.1`; `YS-ÇY-LS-02`); şikâyetler dahil ilgili taraf bildirimleri (`7.4`; `YS-ÇY-LS-11`). Çıktılarda amaçlara ulaşılamadıysa faaliyet, iş süreçleriyle entegrasyon fırsatları ve stratejik yön çıkarımları (`YS-FR-03`).
- **Öneri:** Atık ve kaynak tüketimi ayrıntıları (`YS-ÇY-LS-06`, `YS-ÇY-LS-07`); acil durum tatbikat sonuçları (`8.2`; `YS-ÇY-LS-09`, `YS-ÇY-FR-03`).

### ISO 45001 (`9.3`, 2018)

- **Şart:** Olaylar, iş kazaları ve ramak kala eğilimleri (`10.2`; `YS-İG-LS-06`, `YS-İG-FR-01`, `YS-İG-FR-02`); çalışanların danışılması ve katılımı sonuçları (`5.4`; `YS-İG-LS-11`, `YS-İG-FR-12`); yasal ve diğer şartlara uygunluk değerlendirmesi (`6.1.3`, `9.1.2`; `YS-İG-LS-04`); İSG riskleri ve fırsatları (`6.1.2.1`–`6.1.2.3`; `YS-İG-LS-01`, `YS-İG-LS-02`); kaynak yeterliliği (`7.1`; `YS-FR-03`). Çıktı şartı: YGG'nin ilgili sonuçları çalışanlara ve çalışan temsilcilerine iletilir (`YS-FR-03`, `YS-İG-LS-11`).
- **Öneri:** Acil durum tatbikat sonuçları (`8.2`; `YS-İG-LS-12`, `YS-İG-FR-08`).

### ISO 50001 (`9.3`, 2018)

- **Şart:** Enerji politikasının uygunluğu (`5.2`; `YS-EN-PL-01`); amaç ve enerji hedeflerine ulaşma (`6.2`; `YS-FR-06`); göstergelerle izlenen enerji performansı ve iyileşme (`6.4`, `9.1.1`; `YS-EN-LS-02`); eylem planlarının durumu (`6.2`; `YS-EN-PN-02`); yasal ve diğer şartlara uygunluk ile bunlardaki değişiklikler (`9.1.2`; `YS-EN-LS-06`); risk ve fırsatlar (`6.1`; `YS-EN-LS-07`). Çıktılarda gösterge, referans çizgisi, hedef, eylem planı, kaynak ve yetkinlik kararları (`YS-FR-03`).
- **Öneri:** Açık enerji sapmaları (`YS-EN-FR-03`); çalışan önerileri (`7.4`; `YS-EN-LS-08`); enerji etüdü sonuçları.

### ISO/IEC 27001 (`9.3`, 2022)

- **Şart:** Bilgi güvenliği risk değerlendirme sonuçları (`8.2`) ve risk işleme planının durumu (`8.3`) (`YS-BG-FR-03`, `YS-BG-PN-01`); ilgili taraflardan gelen geri bildirim (`YS-LS-01`).
- **Öneri:** Kaynak yeterliliği (`YS-FR-03`); Uygulanabilirlik Beyanı güncelliği (`6.1.3`; `YS-LS-03`); bilgi güvenliği ihlal olayları özeti (`A.5.25`; `YS-BG-FR-11`); yasal/sözleşmesel yükümlülük ve tedarikçi durumu (`YS-BG-LS-03`, `YS-BG-LS-05`).

### ISO/IEC 27701 (`9.3` 2025 sürümü; `5.7.3` 2019 sürümü)

- **Şart:** İlgili taraflardan gelen geri bildirim (`YS-LS-01`); kuruluş ve ilgili kişi etkisini taşıyan risk değerlendirme ve işleme sonuçları (`YS-KV-FR-05`, 2019'da 27001 risk kaydıyla bağlantılı).
- **Öneri:** İlgili kişi başvuru istatistikleri ve 30 günlük yanıt süresi uyumu (`YS-KV-LS-06`); veri ihlalleri ve Kurul bildirimleri (`YS-KV-LS-10`, `YS-KV-FR-14`); Gizlilik Etki Değerlendirmesi (DPIA) sonuçları (`YS-KV-FR-03`); mevzuat ve yurt dışı aktarım değişiklikleri (`YS-KV-LS-03`, `YS-KV-LS-04`); saklama ve imha durumu (`YS-KV-LS-02`).

### ISO/IEC 42001 (`9.3`, 2023)

- **Şart:** İlgili taraf geri bildirimi (`YS-LS-01`); YZ risk değerlendirme sonuçları (`8.2`; `YS-YZ-FR-03`); risk değerlendirmesinden ayrı tutulan **YZ Sistemi Etki Değerlendirmesi sonuçları** (`8.4`; `YS-YZ-FR-04`).
- **Öneri:** Kaynak yeterliliği (`YS-FR-03`); YZ sistem envanteri değişimleri (`YS-YZ-LS-04`); diğer kurumsal politikalarla uyum (`A.2.3`; `YS-YZ-LS-08`); YZ olayları ve endişe bildirimleri (`A.8.4`, `A.3.3`; `YS-YZ-FR-12`, `YS-YZ-FR-13`); yasal uyum matrisi (`YS-YZ-LS-10`); sağlayıcı değerlendirmeleri (`YS-YZ-LS-06`).

### ISO 22301 (`9.3`, 2019)

- **Şart:** İlgili taraf geri bildirimi (`YS-LS-01`); İş Etki Analizi (BIA) ve süreklilik risk değerlendirmesinin güncellik durumu (`8.2.2`, `8.2.3`; `YS-İS-FR-02`, `YS-İS-FR-03`); tatbikat sonuçları (`8.5`; `YS-İS-PN-04`, `YS-İS-FR-07`).
- **Öneri:** Dokümantasyon ve yetenek değerlendirme sonuçları (`8.6`; `YS-İS-FR-11`); yasal yükümlülük değişiklikleri (`4.2.2`; `YS-İS-LS-03`); yaşanan kesinti ve olay kayıtları (`YS-İS-FR-08`).

### ISO/IEC 20000-1 (`9.3`, 2018)

- **Şart:** Hizmet performansı ve hizmet seviyesi anlaşması (SLA) uyumu (`8.3.3`, `9.4`; `YS-HY-FR-06`, `YS-HY-LS-04`); müşteri geri bildirimi ve şikâyetleri (`8.3.2`; `YS-HY-FR-11`); tedarikçi performansı (`8.2.3`, `8.3.4`; `YS-HY-LS-05`); risk ve fırsatların durumu (`6.1`; `YS-HY-FR-16`); kaynak yeterliliği (`7.1`; `YS-FR-03`).
- **Öneri:** Olay, problem, değişiklik ve kapasite eğilimleri (`YS-HY-FR-02`, `YS-HY-FR-03`, `YS-HY-FR-05`, `YS-HY-FR-10`); iyileştirme kayıt defteri (`10.2`; `YS-HY-FR-09`).

### ISO 10002 (`8.6`, 2018)

- **Şart (kılavuz çekirdeği):** Şikâyet süreci performansı (`8.2`, `8.4`; `YS-MM-LS-01`, `YS-MM-LS-06`); şikâyetçilerin süreçten memnuniyeti (`8.3`; `YS-MM-LS-07`, `YS-MM-FR-05`); geri bildirim, risk/fırsatlar ve aksiyon etkinliği (`6.1`; `YS-MM-LS-05`); iyileştirme önerileri. Çıktılarda süreç iyileştirme, **ürün ve hizmet iyileştirme önerileri**, kaynak ve eğitim kararları (`YS-FR-03`).
- **Öneri:** Yasal ve sektörel şart değişiklikleri (`5.3`; `YS-MM-LS-04`); ISO 10001 modülü seçiliyse davranış kodu performansı (`YS-MM-LS-08`).

## 4. Entegre yönetim sisteminde YGG

Birden çok standart birlikte işletiliyorsa tek YGG toplantısı ve tek `YS-FR-03` tutanağı yeterlidir. Gündem maddeleri her standardın kendine özgü girdisini ayrı satırda taşır ve tutanakta ilgili standart maddesi açıkça yazılır (ör. `ISO 9001 9.3`, `ISO/IEC 27001 9.3`, `ISO 10002 8.6`). Böylece bir standardın özel girdisi ortak özetin içinde kaybolmaz.
