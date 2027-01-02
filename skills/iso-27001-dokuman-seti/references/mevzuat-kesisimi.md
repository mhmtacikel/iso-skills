# Mevzuat Kesişimi: ISO/IEC 27001 ve Türk Mevzuatı

## İçindekiler

- 1. Kullanım kuralı
- 2. Her firma: kişisel veri (6698)
- 3. Her firma: kayıt, yazılım, imza ve saklama
- 4. İnternet hizmeti veren veya sunan firma (5651)
- 5. Siber güvenlik (7545)
- 6. Yalnız düzenlenen sektörler
- 7. Saklama ve bildirim süreleri özeti
- 8. Açık noktalar
- 9. Resmî kaynaklar

## 1. Kullanım kuralı

Bu dosya hukuki görüş yerine geçmez; hangi satırın firmaya uygulandığını sektöre göre hukuk birimine teyit ettirin.

- Uygulanan satırlar `YS-BG-LS-03` Yasal ve Sözleşmesel Yükümlülükler Matrisi'ne taşınır (A.5.31). Uygulanmayan sektör satırı gerekçesiyle yazılır.
- Matrise dayanak, sorumlu unvanı, kontrol sıklığı ve son kontrol tarihi girilir.
- Tüm satırlar **30.12.2026** tarihinde kontrol edildi. Köşeli parantezdeki `[K..]` numarası §9'daki bağlantıdır.
- Belge verirken bağlantıdaki güncel metin yeniden açılır.

## 2. Her firma: kişisel veri (6698)

Kişisel veri işleyen her firmaya uygulanır. Çalışan kaydı da kişisel veridir.

| Yükümlülük | Dayanak | Madde / Ek A | Sette karşılığı |
|---|---|---|---|
| Hukuka aykırı işlemeyi ve erişimi önleyen, veriyi koruyan teknik ve idari tedbirler alınır | 6698 m.12/1 [K1] | 6.1.3, A.5.15, A.8.3, A.8.24 | `YS-BG-FR-03` risk envanteri, `YS-LS-03`, `YS-BG-PL-07` |
| Veriyi başkası işliyorsa veri sorumlusu tedbirlerden onunla birlikte sorumludur | m.12/2 [K1] | A.5.19, A.5.20, A.5.23 | `YS-BG-PR-08`, `YS-BG-FR-10`, `YS-BG-LS-05` |
| Veri sorumlusu gerekli denetimi yapar veya yaptırır | m.12/3 [K1] | 9.2, A.5.35, A.5.36 | `YS-PR-07`, `YS-BG-PN-03`, `YS-FR-02` |
| Öğrenilen veri açıklanmaz; yükümlülük işten ayrılınca da sürer | m.12/4 [K1] | A.6.5, A.6.6 | `YS-BG-FR-09`, `YS-BG-FR-07` |
| İhlal Kurula gecikmeden ve en geç 72 saatte, ilgili kişiye makul en kısa sürede bildirilir. Veri işleyen, veri sorumlusuna gecikmeden haber verir. İhlal kaydı ve müdahale planı tutulur | m.12/5; Kurul 2019/10 [K1] [K2] | A.5.24–A.5.27, A.6.8 | `YS-BG-PR-09`, `YS-BG-FR-11`, `YS-FR-04` |
| Özel nitelikli veride (sağlık, biyometrik vb.) ek önlem: ayrı politika ve prosedür, düzenli eğitim, gizlilik sözleşmesi, şifreleme, hareket kaydı, uzaktan erişimde en az iki aşamalı doğrulama | m.6/4; Kurul 2018/10 [K1] [K3] | A.5.34, A.6.3, A.6.6, A.8.5, A.8.15, A.8.24 | `YS-BG-PL-07`, `YS-BG-PL-05`, `YS-BG-PL-15`, `YS-BG-PR-19` |
| İşleme sebebi ortadan kalkan veri silinir, yok edilir veya anonim hale getirilir. İşlem kaydı en az 3 yıl saklanır | m.7; İmha Yön. m.7/3 [K1] [K4] | A.8.10, A.7.14 | `YS-BG-PR-07` ve imha tutanağı |
| VERBİS'e kayıtlı olmak zorunda olan firma saklama ve imha politikası hazırlar. Periyodik imha aralığı 6 ayı geçmez. Politika yükümlüsü olmayan firma veriyi 3 ay içinde imha eder | İmha Yön. m.5, m.11 [K4] | A.5.33, A.8.10 | `YS-PR-05` saklama tablosu, `YS-BG-PR-07` |
| VERBİS kaydı. İstisna: çalışanı 50'den az ve bilançosu 100 milyon TL'den az olup ana işi özel nitelikli veri işlemek olmayan; ana işi bu olup çalışanı 10'dan az ve bilançosu 10 milyon TL'den az olan. Bilanço tutmayanda yalnız çalışan sayısına bakılır. Başka istisnalar da vardır | m.16/2; Kurul 2018/87 (2025/1572 ve 2025/2393 ile) [K1] [K5] | A.5.34 | `YS-BG-LS-03` satırında VERBİS durumu |
| Yurt dışına aktarım (bulut ve yurt dışı e-posta dahil) yeterlilik kararı, uygun güvence veya arızi istisnaya dayanır. Standart sözleşme imzadan sonra 5 iş günü içinde Kuruma bildirilir | m.9; Aktarım Yön. (RG 10.07.2024/32598) [K1] [K6] | A.5.14, A.5.20, A.5.23 | `YS-BG-PL-06`, `YS-BG-LS-05`, `YS-BG-FR-10` |
| İlgili kişi başvurusu en geç 30 günde sonuçlandırılır | m.13/2 [K1] | A.5.34 | `YS-BG-PL-07` başvuru adımı |
| Aydınlatma yapılır; açık rıza metni aydınlatma metninden ayrı düzenlenir | m.10; İlke Kararı 2026/347 [K1] [K7] | A.5.34 | `YS-BG-PL-07` ekindeki metinler |
| Mesai takibinde parmak izi, yüz tanıma gibi biyometrik yöntem açık rıza olsa da ölçülü sayılmaz; kart veya PIN gibi yöntem kullanılır | İlke Kararı 2026/921 [K8] | A.7.2, A.5.34 | `YS-BG-PR-06`, `YS-BG-FR-03` |
| Kurumsal e-posta ve mesajlaşma denetiminden önce çalışana kapsamı, yöntemi ve saklama süresi anlatılır. İçeriğe ancak trafik kaydı yetmiyorsa ve somut şüphe varsa bakılır. Erişen kişiler sınırlanır ve erişim kaydedilir | İlke Kararı 2026/2035 [K9] | A.5.10, A.8.12, A.8.16 | `YS-BG-PL-03`, `YS-BG-PL-13`, `YS-BG-PR-19` |

## 3. Her firma: kayıt, yazılım, imza ve saklama

| Yükümlülük | Dayanak | Madde / Ek A | Sette karşılığı |
|---|---|---|---|
| Bilgisayar programı eser olarak korunur; izinsiz çoğaltma, dağıtma ve kişisel kullanım dışında bulundurma suçtur | 5846 m.2, m.71 [K10] | A.5.32, A.8.19 | `YS-BG-PL-03` fikri mülkiyet bölümü, `YS-BG-LS-01` lisans kaydı |
| Programı yasal yoldan edinen, kullanım için gerekiyorsa bir yedek kopya alabilir | 5846 m.38 [K10] | A.8.13 | `YS-BG-PR-18` |
| Aksi sözleşmeden veya işin niteliğinden anlaşılmadıkça çalışanın iş sırasında ürettiği eserde mali hakları işveren kullanır. Dış yüklenici için hak devri sözleşmeye yazılır | 5846 m.18 [K10] | A.5.32, A.6.2, A.8.30 | `YS-BG-FR-08`, `YS-BG-FR-10` |
| Güvenli elektronik imza elle atılan imza ile aynı sonucu doğurur. Resmî şekle bağlı işlemler ve bazı teminat sözleşmeleri bu imzayla yapılamaz | 5070 m.5 [K11] | A.5.31, A.5.33, A.8.24 | `YS-PR-05` elektronik onay kuralı |
| Tacir ticari defterlerini, yazışmalarını ve dayanak belgelerini 10 yıl saklar | 6102 m.82 [K12] | 7.5.3, A.5.33 | `YS-PR-05` saklama tablosu |
| Defter tutan mükellef defter ve belgeleri, ilgili yılı izleyen yıldan başlayarak 5 yıl saklar | 213 m.253 [K13] | A.5.33 | `YS-PR-05` saklama tablosu |
| İşveren her işçi için özlük dosyası tutar ve gizli kalmasında işçinin haklı çıkarı olan bilgiyi açıklamaz | 4857 m.75 [K14] | A.5.33, A.5.34, A.6.1 | `YS-BG-PR-04` |

TTK ile Vergi Usul Kanunu süreleri aynı belgeye birlikte uygulanıyorsa uzun olanı yazın.

## 4. İnternet hizmeti veren veya sunan firma (5651)

Önce firmanın rolü belirlenir: yer sağlayıcı (barındırma), erişim sağlayıcı veya toplu kullanım sağlayıcı. Rolü olmayan firmaya bu bölüm uygulanmaz. 7590 sayılı Kanunla (31.07.2026'da yürürlükte) 5651'deki birçok "Kurum" görevi Siber Güvenlik Başkanlığı'na geçti; bildirim muhatabını güncel metinden alın [K15].

| Kime | Yükümlülük | Dayanak | Ek A | Sette karşılığı |
|---|---|---|---|---|
| Yer sağlayıcı | Trafik bilgisini 1 yıldan az, 2 yıldan çok olmayan sürede saklar; doğruluk, bütünlük ve gizliliğini sağlar. Yönetmelik metni hâlâ "altı ay" yazdığı için süreyi hukuk birimine teyit ettirin | 5651 m.5/3 [K15] [K16] | A.8.15, A.8.17 | `YS-BG-PR-19` |
| Erişim sağlayıcı | Trafik bilgisini Kanundaki 6 ay–2 yıl aralığında saklar; süre için bkz. §8. Vekil sunucu hizmeti veriyorsa o trafik bilgisini 1 yıl saklar. Faaliyetine son verirken geriye doğru bir yıllık trafik kaydını teslim eder | 5651 m.6/1-b; Yönetmelik m.8/1-c, e [K15] [K16] | A.8.15, A.8.17 | `YS-BG-PR-19` |
| Toplu kullanım sağlayıcı (ör. ziyaretçiye internet açan işyeri; kapsamı hukukla teyit edin) | Erişim kayıtlarını (iç IP, MAC, zaman, hedef IP, port) 2 yıl saklar, içerik filtresi kullanır. Kamuya açık alanda kullanıcıyı SMS gibi yöntemle tanımlar | 5651 m.7/2; Toplu Kullanım Yön. m.3, m.4 (RG 11.04.2017/30035) [K15] [K17] | A.8.15, A.8.20, A.8.23 | `YS-BG-PR-19`, `YS-BG-PL-14` |
| Ticari amaçlı toplu kullanım sağlayıcı | Mülki amirden izin alır, sabit IP kullanır, kayıt bütünlüğünü günlük teyit eder ve 2 yıl saklar | 5651 m.7/1; Yön. m.5 [K15] [K17] | A.5.31, A.8.15 | `YS-BG-LS-03`, `YS-BG-PR-19` |

Trafik bilgisine kaynak ve hedef port bilgisi dahildir (m.2/1-j). Kayıt formatı buna göre kurulur.

## 5. Siber güvenlik (7545)

Kanun siber uzayda faaliyet gösteren kamu ve özel tüm kişi ve kuruluşları kapsar (m.2) [K18].

| Kime | Yükümlülük | Dayanak | Ek A | Sette karşılığı |
|---|---|---|---|---|
| Bilişim sistemiyle hizmet sunan, veri toplayan veya işleyen her kuruluş | Başkanlığın istediği bilgi, belge, donanım ve yazılımı zamanında verir | m.7/1-a | A.5.5, A.5.31 | `YS-BG-LS-03`, `YS-BG-PR-09` yetkili iletişimi |
| Aynı | Mevzuattaki tedbirleri alır; hizmet alanında gördüğü zafiyet ve siber olayı gecikmeden Başkanlığa bildirir. Kanunda saat sınırı yoktur | m.7/1-b | A.5.24, A.6.8, A.8.8 | `YS-BG-PR-09`, `YS-BG-PR-16` |
| Kamu kurumu ve kritik altyapı | Siber güvenlik ürün ve hizmetini Başkanlıkça yetkilendirilmiş sağlayıcıdan alır | m.7/1-c | A.5.19, A.5.21 | `YS-BG-PR-08`, `YS-BG-LS-05` |
| Kanun kapsamında denetime tabi tutulan her kişi ve kuruluş | Cihaz, sistem, yazılım ve donanımı verilen sürede denetime açar, denetim için gerekli altyapıyı çalışır durumda tutar | m.8/4 | A.8.34 | `YS-PR-07` tetkik sırasında sistem koruması |
| Siber güvenlik ürünü üreten veya satan | Sertifikasyona tabi faaliyette ön onay alır; yurt dışı satış ve pay devrinde Kanundaki bildirim ve onaylara uyar | m.7/1-ç, m.18 | A.5.31 | `YS-BG-LS-03` |

m.7/1-a, b, c ihlalinde 1–10 milyon TL idari para cezası vardır (m.16/10). m.8/4 ihlalinde ceza 100 bin–1 milyon TL'dir; ticari şirkette en az 100 bin TL olmak üzere bağımsız denetimden geçmiş yıllık brüt satış hasılatının %5'ine kadar çıkar (m.16/11).

**İkincil düzenleme:** Siber Güvenlik Başkanlığı 18.11.2026'da Siber Dayanıklılık Yönetmeliği ve Denetim Yönetmeliği taslaklarını görüşe açtı [K19]. 2026 yılının 30.12.2026'ya kadarki Resmî Gazete ana sayılarının fihristinde bu yönetmelikler görülmedi. Taslaktaki süre ve şartlar matrise yükümlülük olarak yazılmaz; "izlenen taslak" satırı açılır.

## 6. Yalnız düzenlenen sektörler

| Kime | Yükümlülük | Dayanak | Ek A / madde | Sette karşılığı |
|---|---|---|---|---|
| Elektronik haberleşme işletmecisi (BTK yetkilendirmeli) | Yetkilendirilen tüm hizmet ve kritik sistemleri kapsayan BGYS için 27001 belgesi alır ve Kuruma gönderir | Şebeke ve Bilgi Güvenliği Yön. m.36 [K20] | 4.3, 6.1 | `YS-BG-PL-00`, `YS-LS-03` |
| Aynı | Yılda en az bir risk değerlendirmesi; her yıl Mart sonuna kadar rapor, 5 yıl saklanır | m.10, m.37 [K20] | 6.1.2, 8.2 | `YS-BG-FR-03` |
| Aynı | Kritik sistem giriş çıkış kaydı ve sistem kayıtları en az 2 yıl saklanır | m.17, m.29 [K20] | A.7.2, A.8.15 | `YS-BG-PR-06`, `YS-BG-PR-19` |
| Aynı | Abonelerin %5'inden fazlasını etkileyen ihlal ve kesinti en kısa sürede Kuruma bildirilir | m.38 [K20] | A.5.24–A.5.26 | `YS-BG-PR-09` |
| Banka (BDDK) | Kritik erişim ve işlem iz kayıtları en az 5 yıl saklanır | Bankaların BS ve Elektronik Bankacılık Hizmetleri Yön. (RG 15.03.2020/31069) m.13 [K21] | A.8.15, A.5.33 | `YS-BG-PR-19` |
| Banka | Kurumsal SOME kurulur, siber olaylar Kuruma raporlanır; yılda en az bir bağımsız sızma testi yaptırılır | m.18 [K21] | A.5.24, A.8.8, A.8.29 | `YS-BG-PR-09`, `YS-BG-PR-16` |
| Banka | Birincil ve ikincil sistemler yurt içinde bulunur | m.25 [K21] | A.5.23, A.8.14 | `YS-BG-PN-04`, `YS-BG-PL-06` |
| Ödeme ve elektronik para kuruluşu (denetleyen TCMB) | Birincil, ikincil sistemler ve yedekleme merkezleri yurt içindedir; siber olay sınıflandırılır ve TCMB'ye bildirilir | TCMB Tebliği (RG 01.12.2021/31676, 04.09.2026 değişikliğiyle) m.7, m.21 [K22] | A.5.24, A.8.14 | `YS-BG-PR-09`, `YS-BG-PN-04` |
| Enerji: elektrik iletim ve dağıtım, 100 MWe ve üzeri üretim, doğal gaz iletim, depolama ve sevkiyat merkezli dağıtım, ham petrol iletim, rafineri lisansı; yönetmelikteki özel santraller (OSB lisansları hariç) | Endüstriyel kontrol sistemlerinde yetkinlik modeli uygulanır; TS ISO/IEC 27001 uyumu sürdürülür. Yükümlülük kritiklik derecesi tebliğ edilince başlar; öz denetim 3 ay içinde biter | Enerji Sektöründe Siber Güvenlik Yetkinlik Modeli Yön. (RG 06.06.2023/32213) m.2, m.5, m.9, m.10 [K23] | 4.3, A.5.31, A.8.20–A.8.22 | `YS-BG-PL-00`, `YS-BG-LS-01`, `YS-LS-03` |

BDDK denetimindeki banka dışı kuruluşların ve sermaye piyasası kuruluşlarının bilgi sistemleri düzenlemeleri bu tabloda yoktur. Böyle bir firmada satır hukuk biriminden istenir.

## 7. Saklama ve bildirim süreleri özeti

`YS-PR-05` saklama tablosu ve `YS-BG-PR-09` bildirim tablosu için:

| Kayıt veya olay | Süre | Kime uygulanır |
|---|---|---|
| Kişisel veri ihlali bildirimi (Kurul) | En geç 72 saat | Veri sorumlusu |
| Kişisel veri ihlali bildirimi (etkilenen ilgili kişiler) | Etkilenen kişiler belirlenince makul olan en kısa sürede; iletişim adresi biliniyorsa doğrudan, bilinmiyorsa web sitesi gibi uygun yolla | Veri sorumlusu |
| Kişisel veri ihlali bildirimi (veri sorumlusuna) | Gecikmeksizin | Veri işleyen |
| Siber olay ve zafiyet bildirimi (7545) | Gecikmeksizin | §5'teki kapsam |
| İmha işlem kaydı | En az 3 yıl | Veri sorumlusu |
| Vergi defter ve belgeleri | 5 yıl | Defter tutan mükellef |
| Ticari defter ve belgeler | 10 yıl | Tacir |
| Banka iz kayıtları | En az 5 yıl | Banka |
| BTK işletmecisi sistem kayıtları | En az 2 yıl | İşletmeci |
| Toplu kullanım erişim kayıtları | 2 yıl | Toplu kullanım sağlayıcı |
| Yer / erişim sağlayıcı trafik bilgisi | 1–2 yıl / 6 ay–2 yıl (Kanun aralığı) | 5651 rolü olan |

## 8. Açık noktalar

- Erişim sağlayıcının genel saklama süresini belirleyen yönetmelik hükmü (m.8/1-b) Danıştay kararıyla iptal edildi. Yönetmelikte genel bir süre yoktur; Kanundaki 6 ay–2 yıl aralığı içinde süreyi hukuk birimine belirletin [K16].
- BTK yönetmeliği mevzuat.gov.tr'de yayımda. 7590 sayılı Kanun 5809'da bazı görevleri Başkanlığa geçirdi; bildirimin muhatabını (BTK veya Başkanlık) hukuk birimine teyit ettirin [K24].

## 9. Resmî kaynaklar (kontrol tarihi 30.12.2026)

- [K1] 6698 sayılı Kanun: https://www.mevzuat.gov.tr/MevzuatMetin/1.5.6698.pdf
- [K2] İhlal bildirimi, Kurul 2019/10: https://kvkk.gov.tr/Icerik/5362/Veri-Ihlali-Bildirimi
- [K3] Kurul 2018/10: https://www.kvkk.gov.tr/Icerik/4110/2018-10
- [K4] Silme, Yok Etme, Anonim Hale Getirme Yön.: https://mevzuat.gov.tr/File/GeneratePdf?mevzuatNo=24038&mevzuatTertip=5&mevzuatTur=7
- [K5] VERBİS istisnası: https://kvkk.gov.tr/Icerik/8577/kisisel-verileri-koruma-kurulunun-04-09-2025-tarihli-ve-2025-1572-sayili-kararinin-uygulama-esaslarina-iliskin-kamuoyu-duyurusu
- [K6] Yurt Dışına Aktarım Yön.: https://resmigazete.gov.tr/eskiler/2024/07/20240710-2.htm
- [K7] İlke Kararı 2026/347: https://www.resmigazete.gov.tr/eskiler/2026/03/20260324-3.pdf
- [K8] İlke Kararı 2026/921: https://www.resmigazete.gov.tr/eskiler/2026/06/20260602-3.pdf
- [K9] İlke Kararı 2026/2035: https://www.resmigazete.gov.tr/eskiler/2026/10/20261008-6.pdf
- [K10] 5846 sayılı Kanun: https://www.mevzuat.gov.tr/MevzuatMetin/1.3.5846.pdf
- [K11] 5070 sayılı Kanun: https://www.mevzuat.gov.tr/MevzuatMetin/1.5.5070.pdf
- [K12] 6102 sayılı Kanun: https://www.mevzuat.gov.tr/MevzuatMetin/1.5.6102.pdf
- [K13] 213 sayılı Kanun: https://www.mevzuat.gov.tr/MevzuatMetin/1.4.213.pdf
- [K14] 4857 sayılı Kanun: https://www.mevzuat.gov.tr/MevzuatMetin/1.5.4857.pdf
- [K15] 5651 sayılı Kanun: https://www.mevzuat.gov.tr/MevzuatMetin/1.5.5651.pdf
- [K16] 5651 uygulama yönetmeliği: https://mevzuat.gov.tr/MevzuatMetin/yonetmelik/7.5.11746.pdf
- [K17] İnternet Toplu Kullanım Sağlayıcıları Yön.: https://www.mevzuat.gov.tr/File/GeneratePdf?mevzuatNo=23501&mevzuatTertip=5&mevzuatTur=KurumVeKurulusYonetmeligi
- [K18] 7545 sayılı Kanun: https://www.mevzuat.gov.tr/MevzuatMetin/1.5.7545.pdf
- [K19] Yönetmelik taslağı duyurusu: https://siberguvenlik.gov.tr/haberler/detay/dayaniklilik-yonetmeligi
- [K20] Elektronik Haberleşme Şebeke ve Bilgi Güvenliği Yön.: https://mevzuat.gov.tr/File/GeneratePdf?mevzuatNo=19880&mevzuatTertip=5&mevzuatTur=KurumVeKurulusYonetmeligi
- [K21] BDDK banka yönetmeliği: https://mevzuat.gov.tr/File/GeneratePdf?mevzuatNo=34360&mevzuatTertip=5&mevzuatTur=KurumVeKurulusYonetmeligi
- [K22] TCMB Tebliği: https://www.mevzuat.gov.tr/File/GeneratePdf?mevzuatNo=39081&mevzuatTertip=5&mevzuatTur=Teblig
- [K23] EPDK yetkinlik modeli yönetmeliği: https://mevzuat.gov.tr/MevzuatMetin/yonetmelik/7.5.40224.pdf
- [K24] 5809 sayılı Kanun: https://www.mevzuat.gov.tr/MevzuatMetin/1.5.5809.pdf
