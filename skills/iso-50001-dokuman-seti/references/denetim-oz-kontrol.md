# Teslim Öncesi Öz Kontrol ve K4 Hazırlığı

## İçindekiler

- 1. Öz kontrol ve bağımsız denetim
- 2. Kontrol listesi (A–G)
- 3. Tarama ve K4 kapısı
- 4. OKUBENI kalıbı

## 1. Öz kontrol ve bağımsız denetim

Bu listeyi seti üreten oturum teslimden önce uygular. Üreten kendi işini onaylayamaz: teslim için taramada bloker sayısının sıfır, bağımsız denetim sonucunun `"GECTI"` olması gerekir (`references/denetci-rehberi.md`). Bulgu, üretilmiş dosyada değil kaynağında düzeltilir; set yeniden basılır ve taranır.

## 2. Kontrol listesi (A–G)

### A: Bütünlük

- [ ] `references/dokuman-listesi.md` içinde seçilen kademenin bütün `Z` satırları sette var.
- [ ] Profildeki `dokumanlar`, klasördeki kodlu dosyalar ve `YS-FR-05` Doküman Ana Listesi birebir aynı.
- [ ] `YS-LS-03` Madde Karşılama Listesi'nde karşılıksız madde yok.
- [ ] İklim değişikliği kararı gerekçesiyle yazılmış (4.1, 4.2).
- [ ] `07_Denetim_Hazirlik` dosyaları kodsuz ve ana liste dışında.

### B: Tutarlılık

- [ ] Kapsam metni kapsam dokümanı, el kitabı ve politikada kelimesi kelimesine aynı.
- [ ] Unvan ve görev adları profildekiyle aynı; kişi adı yok.
- [ ] Önemli kullanımların adı `YS-EN-LS-01`, `02`, `05`, eylem planı ve eğitim matrisinde aynı.
- [ ] Prosedürde yazan önem oranı, sapma sınırı ve veri dönemi Excel dosyalarındakiyle aynı.
- [ ] Okuma sıklığı veri planı, veri kaydı ve prosedürde aynı.

### C: Denetlenebilirlik

- [ ] Her prosedür adımında sorumlu unvan, süre ve kayıt var.
- [ ] En büyük önemli kullanım baştan sona izlenebiliyor: veri → karar → gösterge → hedef → iş → işletme ölçütü → sapma kaydı.
- [ ] Uygun olmayan yasal şartın düzeltici faaliyet numarası var.
- [ ] "Standart istiyor" denen her belge gerçekten `Z` satırı.

### D: Biçim

- [ ] Logo, renk ve antet onaylı kimlikle aynı.
- [ ] Excel formüllerinde hata değeri görünmüyor; boş satırlar boş.
- [ ] Kısaltmalar ilk geçtiği yerde açılmış.
- [ ] PDF'e çevrilip gözle bakılmış; yapılamadıysa `OKUBENI.md` dosyasında yazıyor.

### E: Dürüstlük

- [ ] Tüketim ve üretim değerlerinin her birinin kaynağı var; tahminler işaretli.
- [ ] Yapılmamış ölçüm, eğitim, tetkik, değerlendirme veya toplantı yapılmış gibi yazılmamış.
- [ ] Resmî metinden okunmayan mevzuat bilgisi `[TEYİT]` etiketli.
- [ ] Gösterim satırları en fazla iki tane ve `ÖRNEK` diye işaretli.

### F: Ölçek ve firmaya özgülük

- [ ] Belge sayısı onaylı planla aynı.
- [ ] Yasal yükümlü kuruluş `mikro` kurulmamış.
- [ ] Firmada olmayan sistem (kazan, soğuk depo, filo) için talimat yazılmamış.
- [ ] Her bölümde firmanın kendi tesisi, ekipmanı veya işi geçiyor.

### G: Enerjiye özgü kontroller

- [ ] Sınırdan giren bütün enerji türleri listede; ortak kullanım ve kiracı payı ayrılmış.
- [ ] Kullanımların toplamı faturalarla karşılaştırılmış; büyük fark açıklanmış.
- [ ] Çevrim katsayılarının kaynağı ve tarihi yazılı.
- [ ] Önem kararı formülden geliyor; potansiyel nedeniyle eklenenin gerekçesi var.
- [ ] Her önemli kullanımın değişkeni, statik faktörü, bugünkü performansı ve etkileyen unvanları dolu.
- [ ] Her önemli kullanımı izleyen bir gösterge ve o göstergenin referans çizgisi var.
- [ ] Normalizasyon yapılmış veya neden gerekmediği yazılmış.
- [ ] Zayıf veya eksik verili modelden iyileşme sonucu çıkarılmamış.
- [ ] Ölçüm cihazlarının doğruluğunun nasıl gösterildiği ve sonraki doğrulama tarihi yazılı.
- [ ] `YS-EN-LS-07` içinde her risk ve fırsat puanlı; Yüksek olanların işi, sorumlusu ve termini dolu.
- [ ] Sapma sınırını aşan her dönem için inceleme formu var.
- [ ] Tasarım veya yenileme işinde enerji sonucu şartnameye girmiş.
- [ ] Tedarikçiye enerji performansının değerlendirildiği bildirilmiş.
- [ ] İyileşme üretim düşüşüne veya güneş paneline dayandırılmamış.
- [ ] Yükümlülük hesabı tarihli; yükümlü kuruluşta enerji yöneticisi, etüt, bildirim ve akredite belgelendirme satırları dolu.
- [ ] Enerji etüdü iç tetkik yerine gösterilmemiş.

## 3. Tarama ve K4 kapısı

```bash
# 1) Tutarlılık taraması
python scripts/tutarlilik_tarama.py <set_klasoru> --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --json <proje_klasoru>/00_HAFIZA/tarama.json --md <proje_klasoru>/00_HAFIZA/tarama.md

# 2) Bağımsız denetim paketini hazırla
python scripts/denetim_paketi.py hazirla <set_klasoru> --profil <proje_klasoru>/00_HAFIZA/proje_profili.json

# 3) K4 teslim kapısı
python scripts/kapi.py K4 --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --set <set_klasoru>
```

## 4. OKUBENI kalıbı

```markdown
# [Kuruluş Tam Unvanı] — ISO 50001:2018 (+ Amd 1:2024) EnYS Doküman Seti

- **Üretim tarihi:** YYYY-AA-GG
- **Ölçek:** [NACE] · [mikro | kobi | kurumsal]
- **Sınırlar:** [tesis, adres, sistem sınırı]
- **TEP durumu:** [eşik altında | yükümlü kategori | teyit gerekli]
- **Durum:** [gerçek veri ve kanıtlar tamamlanmadan "belgelendirmeye hazır" yazılmaz]

## 1. Ne üretildi
[Dosya sayıları, kodlu dosya listesi ve kodsuz yol göstericiler]

## 2. Firmadan beklenen kanıtlar
| Aşama | Faaliyet veya Kanıt | İlgili Doküman | Sorumlu Rol | Hedef Tarih |
|---|---|---|---|---|
| Aşama 1 | Kapsam, politika, EnRÇ/EnPG yöntemi ve ÖEK kayıtlarının onayı | YS-EN-PL-00, YS-EN-PL-01, YS-EN-PR-01, YS-EN-PR-02, YS-EN-LS-01 | Üst yönetim | [DOLDURULACAK] |
| Aşama 2 | Veri, ölçüm doğrulama, uygunluk değerlendirmesi, enerji etüdü, iç tetkik ve yönetim gözden geçirmesi | YS-EN-LS-02, YS-EN-LS-03, YS-EN-LS-04, YS-EN-LS-06, YS-FR-02, YS-FR-03 | Enerji yönetim ekibi | [DOLDURULACAK] |

## 3. Açık alanlar
| Dosya | Adet | Kapatılacak bilgi |
|---|---|---|

## 4. Teyit beklenen bilgiler
- [TEP hesabı, mevzuat bilgileri, sayaç doğrulamaları, veri boşlukları]
- [ÖRNEK] satırları gerçek veriyle değiştirilmelidir.

## 5. Birleştirilen veya üretilmeyen dokümanlar
[ölçek nedeniyle birleşenler, firmada bulunmayan sistemler]

## 6. Kalite kapısı durumu
- Tutarlılık taraması: [0 bloker hedefi]
- Bağımsız denetim: [Bekliyor / GECTI]
- Görsel PDF kontrolü: [Yapıldı / Yapılamadı]
```
