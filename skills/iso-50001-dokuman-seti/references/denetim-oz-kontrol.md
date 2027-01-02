# Teslim Öncesi Öz Kontrol ve K4 Hazırlığı

## İçindekiler

- 1. Öz kontrol ve bağımsız denetim ilişkisi
- 2. Kontrol listesi (A–G)
  - A — Bütünlük
  - B — Tutarlılık
  - C — Denetlenebilirlik
  - D — Biçim ve görsel kabuk
  - E — Dürüstlük ve kayıt kuralları
  - F — Ölçek ve firmaya özgüllük
  - G — Enerjiye özgü kontroller
- 3. Deterministik tarama ve K4 kapısı
- 4. OKUBENI kalıbı

## 1. Öz Kontrol ve Bağımsız Denetim İlişkisi

Bu kontrolü üretim oturumu kendi setini teslimden önce uygular. Üreten çalışan çıktısını tek başına onaylayamaz. Teslim için deterministik taramada bloker sayısı sıfır ve bağımsız denetim sonucunun `"GECTI"` olması gerekir.

Deterministik bloklar, kesin ret maddeleri ve aşama 1 H bulguları tamamlanmadan kapatılmaz. Kaynak dosyada düzeltilir, set yeniden basılır ve tarama tekrar çalıştırılır.

Kullanıcıdan beklenen gerçek ölçüm, etüt, bildirim, uygunluk değerlendirmesi, tatbikat, eğitim, iç tetkik ve yönetim gözden geçirmesi kanıtları OKUBENI dosyasında açık tutulur.

## 2. Kontrol Listesi (A–G)

### A — Bütünlük

- [ ] Standardın 4.1–10.2 maddelerinden onaylı zorunlu bilgi ve kayıt kalemleri sette karşılık buluyor.
- [ ] `00_HAFIZA/proje_profili.json` içindeki `dokumanlar`, klasördeki kodlu dosyalar ve `YS-FR-05` Doküman Ana Listesi birbirini karşılıyor.
- [ ] Amd 1:2024 iklim değişikliği kararının 4.1 ve 4.2 ile ilişkili kayıtlarda gerekçeli bulundu.
- [ ] `07_Denetim_Hazirlik` yol göstericileri kodsuz üretildi ve `YS-FR-05` dışında tutuldu.
- [ ] `OKUBENI.md` set kökünde ve tarama sayımlarıyla uyumlu.

### B — Tutarlılık

- [ ] Onaylı kapsam metni kapsam dokümanı, el kitabı ve enerji politikasında kelimesi kelimesi aynı.
- [ ] Kuruluş unvanı ve onaylı rol unvanları `proje_profili.json` ile birebir.
- [ ] Önem ölçütü YS-EN-PR-01 içinde açıklanmış ve YS-EN-LS-01 sonuçlarıyla eşleşiyor.
- [ ] EnPG yöntemi YS-EN-PR-02 ile YS-EN-LS-02 kayıtlarında aynı.
- [ ] EnRÇ dönemi, ilgili değişkenler, normalizasyon yöntemi ve çizgi güncelleme kayıtları tutarlı.
- [ ] Veri sıklığı YS-EN-PN-01, YS-EN-LS-03 ve ölçüm cihazı listesi YS-EN-LS-04 arasında çelişmiyor.
- [ ] Standart sürümü ISO 50001:2018 (+ Amd 1:2024) kimliklerde aynı.

### C — Denetlenebilirlik

- [ ] Her prosedürde sorumlu rol, ölçüt, kayıt ve zaman aralığı bulunuyor.
- [ ] Enerji gözden geçirmesi → ÖEK → işletme ölçütü/talimat → veri kaydı → EnPG/EnRÇ → hedef/eylem planı zinciri kapalı.
- [ ] ÖEK → değişken ve kişi → EnPG → EnRÇ → normalizasyon → sapma inceleme zinciri izlenebilir.
- [ ] Yasal şart → uygunluk değerlendirme sonucu → uygun değil satırında DÖF numarası, YS-FR-04 kaydıyla bağlı.
- [ ] Özel talimat yalnız gözden geçirmede ÖEK olarak bulunana yazılmış.
- [ ] İç tetkik ile enerji etüdü ayrı kayıt ve sonuçlarla temsil edilmiş.

### D — Biçim ve Görsel Kabuk

- [ ] Anlatı belgeleri ilgili ideal şablonun başlık ve bölüm yapısını koruyor.
- [ ] Logo veya logosuz onaylı antet kullanılmış; firma şablonu modu korunmuş.
- [ ] Türkçe terimler ve sayılar tutarlı; açılımı ilk geçtiği yerde açıklanan EnYS, ÖEK, EnPG ve EnRÇ kullanılmış.
- [ ] Excel sayfalarında Bilgi bölümü, donmuş satır/sütun, açılır liste ve canlı formüller hatasız çalışıyor.
- [ ] LibreOffice mevcutsa PDF görsel kontrolü yapılmış; yoksa kontrol yapılmadığı açıklanmış.

### E — Dürüstlük ve Kayıt Kuralları

- [ ] Gerçekleşmemiş ölçüm, etüt, tatbikat, eğitim, uygunluk değerlendirmesi, iç tetkik veya yönetim gözden geçirmesi geçmiş tarihli kanıt olarak yazılmamış.
- [ ] Gerçek veri olmayan sütun `[ÖRNEK]` veya `[DOLDURULACAK]` işaretli.
- [ ] Mevzuat künyesi, tarih veya Resmî Gazete bilgisi teyit edilmemişse `[TEYİT]` işaretli.
- [ ] Kişi adı ve kişisel bilgi sıfır; sorumluluklar onaylı rol unvanıyla yazılmış.
- [ ] Gösterim satırı sayısı yetersiz kanıt yerine kullanılmamış; gerçek data eksikliği açık tutulmuş.

### F — Ölçek ve Firmaya Özgüllük

- [ ] Dosya sayısı ve ölçek kademesi onaylı K2 planıyla örtüşüyor.
- [ ] Yükümlülükte en az KOBİ profili uygulanmış; mikro etiketi yalnız onaylı alana göre kullanılmamış.
- [ ] Tesiste bulunmayan kazan, basınçlı hava, soğutma veya araç filosu için gereksiz talimat üretilmemiş.
- [ ] Her bölüme kuruluşun gerçek tesis, ekipman, ürün veya hizmeti eklenmiş.

### G — Enerjiye Özgü Kontroller

- [ ] Kapsam sınırı içindeki bütün enerji türleri, sayaçlar, alt sayaçlar ve ortak kullanım noktaları listeye alınmış.
- [ ] Önem ölçütü yalnız tüketim büyüklüğüyle sınırlı kalmamış; uygun olduğunda potansiyel ve yönetim fırsatı ayrıca gerekçelendirilmiş.
- [ ] Her ÖEK için ilgili değişken, sabit faktör, mevcut performans ve etki eden kişi veya rol bulunuyor.
- [ ] EnPG her seçilen ÖEK için firma verisiyle hesaplanmış; birim ve zaman aralığı tanımlı.
- [ ] EnPG ile EnRÇ aynı veri dönemi, normalizasyon ve karşılaştırma mantığına bağlı.
- [ ] Üretim, vardiya, hava sıcaklığı veya doluluk gibi ilgili değişkenlerin etkisi normalizasyon gerekçesiyle yazılmış.
- [ ] Normalizasyon kullanılmıyorsa neden, sabit faktörler ve veri yöntemi açıklanmış.
- [ ] Ölçüm cihazı doğruluğu, tekrarlanabilirlik kanıtı, doğrulama periyodu ve veri kaybı yöntemi kayıt altına alınmış.
- [ ] Belirgin sapma için tanım, inceleme sorumlusu, inceleme tarihi ve alınan faaliyetin kaydı bulunuyor.
- [ ] Tasarım veya yenileme kaydı kullanım ömrü, kabul testi ve şartnameye aktarılan enerji kriterini içeriyor.
- [ ] Tedarikçiye enerji performansı şartı yazılı; ilgili teklif, değerlendirme ve bildirimin kanıtı tutuluyor.
- [ ] Tasarrufın kanıtı fiili EnPG değişimi veya EnRÇ karşılaştırmasıyla gösterilmiş; ekipman yenileme tek başına kanıt sayılmamış.
- [ ] Enerji etüdü raporu gözden geçirme ve fırsat kaydıyla ilişkilendirilmiş; iç tetkik dışında ayrıca kayıt altında tutulmuş.
- [ ] İç tetkik sistemi maddelere, EnPG/EnRÇ yöntemlerine ve enerji sonuçlarına göre denetliyor.
- [ ] Su, buhar veya ısıtma gibi ara enerji türleri sözleşme veya sayaç sınırıyla birincil enerji türlerinden ayrılmış.

## 3. Deterministik Tarama ve K4 Kapısı

```bash
# 1) Deterministik tutarlılık taraması
python scripts/tutarlilik_tarama.py <set_klasoru> --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --json <proje_klasoru>/00_HAFIZA/tarama.json --md <proje_klasoru>/00_HAFIZA/tarama.md

# 2) Bağımsız denetim paketini hazırla
python scripts/denetim_paketi.py hazirla <set_klasoru> --profil <proje_klasoru>/00_HAFIZA/proje_profili.json

# 3) K4 teslim kapısı
python scripts/kapi.py K4 --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --set <set_klasoru>
```

## 4. OKUBENI Kalıbı

```markdown
# [Kuruluş Tam Unvanı] — ISO 50001:2018 (+ Amd 1:2024) EnYS Doküman Seti

- **Üretim tarihi:** YYYY-AA-GG
- **Enerji profili / Ölçek:** [NACE] · [mikro | kobi | kurumsal]
- **Sınırlar:** [tesis, adres, sistem sınırı]
- **TEP durumu:** [eşik altında | yükümlü kategori | teyit gerekli]
- **Durum:** [Gerçek veri ve kanıtlar tamamlanmadan belgelendirmeye hazırdır yazılmaz]

## 1. Ne üretildi
[Dosya sayıları, kodlu dosya listesi ve kodsuz yol göstericiler]

## 2. Üreticiden beklenen kanıtlar
| Aşama | Faaliyet veya Kanıt | İlgili Doküman | Sorumlu Rol | Hedef Tarih |
|---|---|---|---|---|
| Aşama 1 | Kapsam, politika, EnRÇ/EnPG yöntemi ve ÖEK kayıtlarının onayı | YS-EN-PL-00, YS-EN-PL-01, YS-EN-PR-01, YS-EN-PR-02, YS-EN-LS-01 | Üst yönetim | [DOLDURULACAK] |
| Aşama 2 | Veri, ölçüm doğrulama, uygunluk değerlendirmesi, enerji etüdü, iç tetkik ve yönetim gözden geçirmesi | YS-EN-LS-02, YS-EN-LS-03, YS-EN-LS-04, YS-EN-LS-06, YS-FR-02, YS-FR-03 | Enerji yönetim ekibi | [DOLDURULACAK] |

## 3. Açık alanlar
| Dosya | Adet | Kapatılacak bilgi |
|---|---|---|

## 4. Teyit beklenen bilgiler
- [Dosya bazında TEP hesabı, mevzuat künyeleri, sayaç doğrulama ve veri boşluğu]
- [ÖRNEK] satırları gerçek veriyle değiştirilmelidir.

## 5. Birleştirilen veya üretilmeyen dokümanlar
[Ölçek ve tesiste bulunmayan proses/talimat gerekçeleri]

## 6. Kalite kapısı durumu
- Tutarlılık taraması: [0 bloker hedefi]
- Bağımsız denetim: [Bekliyor / GECTI]
- Görsel PDF kontrolü: [Yapıldı / Yapılamadı]
```
