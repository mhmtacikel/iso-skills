# Entegrasyon Kodlama ve Klasör Şeması

## İçindekiler

- Önek kuralı
- Klasör ağacı
- Doküman ana listesi — tek tablo, filtrelenebilir sütun
- Kanıt matrisi — birleşik format

Bu dosya, `references/ideal-sablon.md` §4'te tanımlı **`YS-`** ortak Annex SL
önek kuralının **çok standartlı kurulumda nasıl uygulanacağının** açılımıdır.
Tek standartlı kurulumda da ortak Madde 4–10 dokümanları `YS-` ön ekiyle
üretildiğinden, ileride ikinci bir ISO standardı eklendiğinde yeniden kodlama
gerekmez. Yeni kurulumlarda eski `EYS-` yerine `YS-` kullanılır; mevcut müşteri
setini koruyan `brownfield` çalışmalarda firmanın mevcut kodları değiştirilmez.

Ölçek kademeleri (**Mikro / KOBİ / Kurumsal**) ve bayrak kuralları (`Z / M / İ`)
için `references/olcek-ve-bayraklar.md` dosyasını esas al.

## Önek kuralı

| Önek | Ne zaman kullanılır |
|---|---|
| `YS-` | Katman 1 dokümanları (bkz. `annex-sl-cekirdek-haritasi.md`) — tek veya çoklu standartta ortak Annex SL Madde 4–10 dokümanları |
| `YS-KY-` / `YS-BG-` / `YS-İS-` / `YS-HY-` / `YS-KV-` / `YS-YZ-` / `YS-İG-` / `YS-ÇY-` / `YS-MM-` | Katman 3 dokümanları ve standarda özgü politikalar — yalnızca o standarda özgü, kendi Ek A/teknik alanından doğan doküman |
| Standarda özgü önek + `YS-` çapraz referansı | Katman 2 dokümanları — çerçeve `YS-PR-01` ile, standarda özgü kayıt seti kendi önekiyle, ikisi birbirine "İlgili dokümanlar" bölümünden bağlanır |

Kullanıcının kendi kurumsal kodlama kuralı varsa (görüşmede sorulur, bkz.
`kapsam-belirleme-ve-gorusme.md`) o kural `YS-` yerine geçer, mantık aynı kalır.

**Hangi standartlar kapsamdaysa, önek kısaltmasını görüşmenin başında bir kez
sabitle ve tüm üretim boyunca değiştirme.** İki farklı toplantıda "İSYS" bir kez
"BS" diye kısaltılırsa çapraz referanslar kopar.

## Klasör ağacı

```
[Kuruluş] - Entegre Yönetim Sistemi Doküman Seti/
├── 00_Kapsam_ve_ElKitabi/
│   ├── YS-PL-00 Entegre Kapsam Dokümanı (ana kapsam + standarda özgü ekler)
│   └── YS-EK-01 El Kitabı
├── 01_Politikalar/
│   ├── YS-PL-01 Ana Politika (taahhüt, ilkeler — tüm standartlara atıfla)
│   └── [standarda özgü politikalar kendi önekiyle, örn. YS-BG-PL-02 Erişim Kontrol Politikası]
├── 02_Prosedurler/
│   ├── YS-PR-01 Genel Risk ve Fırsat Yönetimi Çerçevesi
│   ├── YS-PR-02 Değişiklik Yönetimi (YS düzeyinde)
│   ├── YS-PR-03 Yetkinlik, Eğitim ve Farkındalık (Kurumsal; Mikro/KOBİ birleşir)
│   ├── YS-PR-04 İletişim (Kurumsal; Mikro/KOBİ birleşir)
│   ├── YS-PR-05 Doküman ve Kayıt Kontrolü
│   ├── YS-PR-06 Performans İzleme ve Ölçme (Kurumsal; Mikro/KOBİ birleşir)
│   ├── YS-PR-07 İç Tetkik
│   ├── YS-PR-08 Yönetimin Gözden Geçirmesi (Mikro'da YS-PR-07 ile birleşir)
│   ├── YS-PR-09 Uygunsuzluk ve Düzeltici Faaliyet
│   └── [standarda özgü prosedürler kendi önekiyle — Katman 3, madde 8]
├── 03_Talimatlar/
├── 04_Formlar_ve_Listeler/
│   ├── YS-LS-01 Bağlam ve İlgili Taraflar Analizi (Mikro'da YS-EK-01 ile birleşir)
│   ├── YS-LS-02 Rol ve Sorumluluklar Matrisi (Mikro'da YS-EK-01 ile birleşir)
│   ├── YS-FR-01 Yetkinlik ve Eğitim Kayıt Matrisi
│   ├── YS-FR-02 İç Tetkik Planı, Soru Listesi ve Raporu
│   ├── YS-FR-03 YGG Tutanağı Formu
│   ├── YS-FR-04 DÖF Takip Formu
│   ├── YS-FR-05 Doküman Ana Listesi (tüm setin tek listesi, "ilgili standart" sütunuyla filtrelenir)
│   ├── YS-FR-06 Hedef ve KPI Takibi (bütün standartların hedefleri)
│   └── [standarda özgü form/liste kendi önekiyle — SoA, BIA, DPIA, hizmet kataloğu, YZ sistem envanteri…]
├── 05_Planlar/
│   ├── YS-PN-01 Farkındalık ve Eğitim Planı (Mikro'da YS-FR-01 ile birleşir)
│   ├── YS-PN-02 İletişim Planı (Mikro'da YS-EK-01 ile birleşir)
│   ├── YS-PN-03 Yıllık İç Tetkik Programı (tek program, "hangi standart(lar)" sütunu)
│   └── [standarda özgü planlar — süreklilik/tatbikat planı, risk işleme planı…]
├── 06_Surec_Kartlari/
│   └── YS-SK-NN Süreç Kartı (süreç başına bir kart)
├── 07_Denetim_Hazirlik/
│   ├── YS-LS-03 Madde Karşılama Matrisi (madde → standart → süreç → doküman → kanıt → durum)
│   └── Öz Değerlendirme (yol gösterici, kodsuz) (ortak geçiş + her standardın kendine özgü geçişi)
└── OKUBENI.md
```

**Standart başına ayrı üst klasör açma.** `00_BGYS/`, `00_İSYS/` gibi bir yapı
tam olarak önlemeye çalıştığımız şeyi yeniden yaratır: standart sayısı kadar ayrı sistem görüntüsü.
Klasörler doküman **tipine** göre ayrılır (politika, prosedür, form…), standarda
göre değil; standart ayrımı dosya önekinde ve `YS-FR-05`'in "ilgili standart"
sütununda yaşar.

## Doküman ana listesi — tek tablo, filtrelenebilir sütun

`YS-FR-05 Doküman Ana Listesi` şu sütunları taşımalı:

```
Kod | Doküman Adı | Format | Tip | İlgili Standart(lar) | İlgili Madde(ler) | Rev No | Rev Tarihi | Onaylayan
```

"İlgili Standart(lar)" sütunu çoklu değer alabilir (örn. "27001, 22301, 42001")
— bu, Katman 1 dokümanlarının çoklu standarda hizmet ettiğini tek satırda
gösterir ve denetçiye "bu doküman standart başına ayrı ayrı değil bir kez yazıldı, kasıtlı"
mesajını verir.

## Kanıt matrisi — birleşik format

```
Madde | Gereklilik (kısa) | İlgili Standart(lar) | Doküman Kodu | Kanıt Türü | Sorumlu | Durum
```

Katman 1 satırları tek satırda birden fazla standardı işaretler (✓27001 ✓22301
✓42001). Katman 3 satırları yalnızca kendi standardını işaretler. Bu matris
`iso-*-dokuman-seti` skill'lerinin ayrı ayrı ürettiği kanıt matrislerinin yerine
geçer — kapsamdaki matrisleri yan yana koyma, tek matriste birleştir.
