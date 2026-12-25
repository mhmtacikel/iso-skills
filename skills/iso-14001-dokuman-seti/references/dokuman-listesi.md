# ISO 14001 (2015 + Amd 1:2024 / 2026 geçişi) — Üretilecek Doküman Listesi

## İçindekiler

- 00 — Kapsam ve El Kitabı
- 01 — Politikalar
- 02 — Prosedürler
- 03 — Talimatlar (önemli çevre boyutlarına göre seçilir — hepsi değil)
- 04 — Kayıtlar ve Formlar
  - Kayıtlar (Excel, `kayitlar_14001.py`)
  - Formlar (Word — sahada doldurulur, kısa tut)
- 05 — Planlar
- 07 — Denetim Hazırlık (kodsuz, Yol Gösterici — K2)
- Süreç temelli ortak dokümanlar

Doküman mimarisi üç ölçek kademesine oturur (**Mikro**, **KOBİ**, **Kurumsal**);
hesaplama kuralı, bayrak tanımları ve mikro sadeleştirme ilkeleri için
`references/olcek-ve-bayraklar.md` dosyasını esas al. Kademe `scripts/hafiza.py`
içindeki `olcek_hesapla()` işleviyle belirlenir:

- **Mikro:** `< 20` çalışan **ve** `regule == false` **ve** çevre alt sınırı yok.
- **KOBİ:** `20–99` çalışan **veya** `firma.cevre_izin_sinifi == "Ek-2"` **veya** `firma.ced_karari == "ÇED Gerekli Değildir"` (Ek-2 tesisi 5 çalışanlı olsa da KOBİ'dir).
- **Kurumsal:** `≥ 100` çalışan **VEYA** `regule == true` **VEYA** `firma.cevre_izin_sinifi == "Ek-1"` **VEYA** `firma.ced_karari == "ÇED Olumlu"` **VEYA** `firma.atik_isleme_lisansi == true`. Bu tesislerde çevre boyutları, uygunluk yükümlülükleri, atık ve acil durum süreçleri asla sadeleştirilmez.

**Bayraklar (`olcek-ve-bayraklar.md` §2):**
- `Z` — **Standart zorunlu:** ISO 14001'in açıkça muhafaza edilmesini veya saklanmasını istediği doküman/kayıt.
- `M` — **Mevzuat zorunlu:** 2872 sayılı Çevre Kanunu, 7552 sayılı İklim Kanunu ve alt yönetmelikleri (Çevre İzin ve Lisans, Atık Yönetimi, Sıfır Atık, Sanayi Kaynaklı Hava Kirliliği, Su Kirliliği Kontrolü vb.) gereği bulunması gereken doküman/kayıt. Denetçi bunları Madde 6.1.3 ve 9.1.2 altında ister.
- `İ` — **İyi uygulama:** Ayrı belge zorunluluğu olmayan destekleyici doküman; mikro kademede ilgili `Z`/`M` dokümanına birleştirilir veya faaliyet yoksa üretilmez.

**Kademe hücreleri:** `✓` ayrı kontrollü doküman olarak üretilir · `B→<KOD>` belirtilen dokümanın alt bölümü/sekmesi olarak birleştirilir · `–` bu kademede üretilmez. `✓ *(… varsa)*` koşullu üretimdir: koşul yoksa üretilmez ve sayıdan düşülür.

**Kodlama (`references/ideal-sablon.md` §4):** Madde 4–10'daki ortak Annex SL
dokümanları tek standartlı kurulumda bile **`YS-`** ön ekiyle kodlanır; ISO 14001'e
ve çevre mevzuatına özgü politika, prosedür, talimat, envanter, form ve planlar
**`YS-ÇY-`** ön ekini alır. Kayıtlar (`LS`/`PN` Excel) `scripts/kayitlar_14001.py`
ile üretilir; kod değişikliklerinde script ve liste birlikte güncel tutulur.

---

## 00 — Kapsam ve El Kitabı

| Kod | Doküman | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-ÇY-PL-00 | ÇYS Kapsam Dokümanı | Word | **4.3 Z** | Z | B→YS-EK-01 | ✓ | ✓ |
| YS-EK-01 | ÇYS El Kitabı *(süreç etkileşimi, madde-doküman eşlemesi, rol tablosu, organizasyon şeması)* | PowerPoint | 4.4, 5.3 | İ | ✓ *(§3.1 çapa)* | ✓ | ✓ |
| YS-LS-01 | İç-Dış Hususlar ve İlgili Taraflar Listesi (`baglam`) | Excel | 4.1, 4.2 | İ | B→YS-EK-01 | ✓ | ✓ |

Kapsam dokümanında: tüzel kişilik, adres(ler), faaliyetler, NACE kodu, çevre izni
durumu (Ek-1/Ek-2/geçici faaliyet belgesi), ÇED kararı, fiziksel ve yönetimsel
sınırlar, kontrol/etki yetkisi (4.3 e), kapsam içindeki dış kaynaklı prosesler. Amd
1:2024 gereği "iklim değişikliği ilgili bir husus mudur" sorusunun gerekçeli cevabı
4.1'de yazılı olur. **Kapsam, önemli çevre boyutu olan bir faaliyeti veya tesisi
hariç tutmak ya da uygunluk yükümlülüğünden kaçmak için kullanılamaz (Ek A.4.3).**

---

## 01 — Politikalar

| Kod | Doküman | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-ÇY-PL-01 | **Çevre Politikası** | Word | **5.2 Z** | Z | ✓ | ✓ | ✓ |

Politika 1 sayfaya sığar, üst yönetim imzalı ve tarihlidir; ilgili taraflara
erişilebilir olur (web sitesi veya resepsiyon). 45001/9001 ile entegre ise ortak
politika `YS-PL-01` olur; çevre taahhütleri ayrı paragrafta korunur.

---

## 02 — Prosedürler

| Kod | Doküman | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-PR-05 | Doküman ve Kayıtların Kontrolü *(Mikro'da Birleşik Yönetim Sistemi Prosedürü çapa dokümanı)* | Word | **7.5 Z** | Z | ✓ | ✓ | ✓ |
| YS-PR-01 | Bağlam, İlgili Taraflar, Risk ve Fırsatların Yönetimi | Word | 4.1, 4.2, 6.1.1, 6.1.4 | Z *(6.1.1 proses)* | B→YS-ÇY-PR-03 | ✓ | ✓ |
| YS-ÇY-PR-03 | Çevre Boyutlarının Belirlenmesi ve Değerlendirilmesi *(yaşam döngüsü bakış açısı, normal/anormal/acil)* | Word | **6.1.2 Z** | Z | ✓ | ✓ | ✓ |
| YS-ÇY-PR-04 | Uygunluk Yükümlülükleri ve Uygunluk Değerlendirmesi | Word | **6.1.3 Z, 9.1.2 Z** | Z | ✓ | ✓ | ✓ |
| YS-PR-03 | Yetkinlik, Eğitim ve Farkındalık | Word | 7.2, 7.3 | Z *(7.2 kanıt)* | B→YS-PR-05 | ✓ | ✓ |
| YS-PR-04 | İç ve Dış İletişim *(neyle, ne zaman, kiminle, nasıl; şikâyetlere yanıt)* | Word | **7.4** | Z *(7.4.1 proses)* | B→YS-PR-05 | ✓ | ✓ |
| YS-ÇY-PR-07 | Operasyonel Planlama, Kontrol ve Yaşam Döngüsü | Word | **8.1 Z** | Z | ✓ | ✓ | ✓ |
| YS-ÇY-PR-08 | Atık Yönetimi *(sıfır atık, ayrıştırma, geçici depolama, lisanslı firma, beyan)* | Word | 8.1 | M (Atık Yönetimi Yön., Sıfır Atık Yön.) | ✓ | ✓ | ✓ |
| YS-ÇY-PR-09 | Tehlikeli Madde ve Kimyasal Yönetimi | Word | 8.1, 8.2 | M (KKDİK, GBF Yön.) | B→YS-ÇY-PR-07 | ✓ *(kimyasal varsa)* | ✓ *(kimyasal varsa)* |
| YS-ÇY-PR-10 | Satın Alma, Dış Kaynak ve Tedarikçi Çevre Kontrolü | Word | 8.1 (dış kaynak, b–c) | Z *(8.1 kontrol türü tanımlı)* | B→YS-ÇY-PR-07 | ✓ | ✓ |
| YS-PR-02 | Değişiklik Yönetimi *(ortak Annex SL dokümanı; 2026 geçişinde 6.3)* | Word | 8.1, 6.1.2 a; 2026: **6.3** | İ | B→YS-ÇY-PR-07 | ✓ | ✓ |
| YS-ÇY-PR-12 | Acil Duruma Hazırlık ve Müdahale | Word | **8.2 Z** | Z | ✓ | ✓ | ✓ |
| YS-ÇY-PR-13 | Enerji, Su ve Sera Gazı Yönetimi | Word | 6.1.2, 9.1.1 | İ / M (7552, Sera Gazı İzleme Yön. kapsamındaysa) | – | B→YS-ÇY-PR-07 | ✓ |
| YS-PR-06 | İzleme, Ölçme, Analiz ve Değerlendirme *(kalibrasyon dahil)* | Word | **9.1.1 Z** | Z | B→YS-PR-05 | ✓ | ✓ |
| YS-PR-07 | İç Tetkik | Word | **9.2 Z** | Z | B→YS-PR-05 | ✓ | ✓ |
| YS-PR-08 | Yönetimin Gözden Geçirmesi | Word | **9.3 Z** | Z | B→YS-PR-05 | ✓ | ✓ |
| YS-PR-09 | Uygunsuzluk ve Düzeltici Faaliyet *(çevre olayları dahil)* | Word | **10.2 Z**, 10.3 | Z | B→YS-PR-05 | ✓ | ✓ |

7.5 bir prosedür istemez, dokümante bilginin kontrolünü ister; ama 9001/45001 ile
ortak çalışan kuruluşlarda tek `YS-PR-05` en az sürtünmeli yoldur ve **tek** olmalı.
Mevcut sette birden çok doküman kontrol prosedürü varsa birleştirme diğer sistem
sahiplerinin onayını gerektirir; bunu `OKUBENI.md`'de karar maddesi yap.

Mikro kademede `YS-PR-05` + `YS-PR-03` + `YS-PR-04` + `YS-PR-06` + `YS-PR-07` +
`YS-PR-08` + `YS-PR-09` → **`YS-PR-05` Birleşik Yönetim Sistemi Prosedürü**;
`YS-ÇY-PR-07` + `YS-ÇY-PR-09` + `YS-ÇY-PR-10` + `YS-PR-02` → **`YS-ÇY-PR-07`**;
`YS-PR-01` → **`YS-ÇY-PR-03`** altında toplanır. Sonuç: 17 prosedür Mikro'da 6'ya,
KOBİ'de 16'ya (kimyasal yoksa 15'e) iner.

---

## 03 — Talimatlar (önemli çevre boyutlarına göre seçilir — hepsi değil)

Talimat listesi sabit değildir: **önemli** çıkan her çevre boyutunun ya bir
talimatı ya da ilgili prosedürde operasyonel kriteri (8.1) olmalı.

| Kod | Talimat | Format | Madde / Koşul | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-ÇY-TL-01 | Atık Ayrıştırma ve Geçici Depolama Talimatı *(her zaman)* | Word | 8.1 | M (Atık Yönetimi Yön.) | ✓ | ✓ | ✓ |
| YS-ÇY-TL-02 | Kimyasal ve Yağ Döküntüsüne Müdahale Talimatı | Word | 8.2 (kimyasal/yağ varsa) | İ | ✓ *(kimyasal varsa)* | ✓ *(kimyasal varsa)* | ✓ *(kimyasal varsa)* |
| YS-ÇY-TL-03 | Tehlikeli Atık Sevkiyatı ve Mobil Atık Takip Formu İşlemleri | Word | 8.1 (tehlikeli atık varsa) | M (Atık Yönetimi Yön.) | B→YS-ÇY-TL-01 | ✓ *(tehlikeli atık varsa)* | ✓ *(tehlikeli atık varsa)* |
| YS-ÇY-TL-04 | Atıksu Arıtma Tesisi İşletme Talimatı | Word | 8.1 (arıtma tesisi varsa) | M (Su Kirliliği Kontrolü Yön.) | ✓ *(arıtma varsa)* | ✓ *(arıtma varsa)* | ✓ *(arıtma varsa)* |
| YS-ÇY-TL-05 | Emisyon Kaynakları İşletme ve Bakım Talimatı *(baca, filtre, kazan)* | Word | 8.1 (baca/emisyon varsa) | M (Sanayi Kaynaklı Hava Kirliliği Yön.) | ✓ *(emisyon varsa)* | ✓ *(emisyon varsa)* | ✓ *(emisyon varsa)* |
| YS-ÇY-TL-06 | Enerji ve Su Tasarrufu Talimatı | Word | 8.1 | İ | B→YS-ÇY-TL-01 | ✓ | ✓ |
| YS-ÇY-TL-07 | Soğutucu Gaz İçeren Ekipman Kaçak Kontrol Talimatı | Word | 8.1 (soğutma/iklimlendirme ekipmanı varsa) | M (Florlu Sera Gazları Yön.) | B→YS-ÇY-TL-01 | ✓ *(ekipman varsa)* | ✓ *(ekipman varsa)* |
| YS-ÇY-TL-08 | Taşeron, Tedarikçi ve Ziyaretçi Çevre Kuralları | Word | 8.1 c, 7.3 | İ | B→YS-ÇY-TL-01 | ✓ | ✓ |

---

## 04 — Kayıtlar ve Formlar

### Kayıtlar (Excel, `kayitlar_14001.py`)

| Kod | Doküman (anahtar) | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-ÇY-LS-01 | Çevre Boyutları ve Etkileri Değerlendirme Tablosu (`boyut`) | Excel | **6.1.2 Z** | Z | ✓ | ✓ | ✓ |
| YS-ÇY-LS-02 | ÇYS Risk ve Fırsat Listesi (`riskfirsat`) | Excel | **6.1.1 Z** | Z | ✓ | ✓ | ✓ |
| YS-ÇY-LS-04 | Uygunluk Yükümlülükleri Listesi ve Uygunluk Değerlendirmesi (`yasal`) | Excel | **6.1.3 Z, 9.1.2 Z** | Z | ✓ | ✓ | ✓ |
| YS-ÇY-LS-05 | Çevre İzin, Lisans ve Belge Takip Listesi (`izin`) | Excel | 6.1.3, 9.1.2 | M (Çevre İzin ve Lisans Yön.) | ✓ | ✓ | ✓ |
| YS-ÇY-LS-06 | Atık Envanteri ve Atık Takip Tablosu (`atik`) | Excel | 8.1, 9.1.1 | M (Atık Yönetimi Yön.) | ✓ | ✓ | ✓ |
| YS-ÇY-LS-07 | Enerji, Su ve Kaynak Tüketimi İzleme Tablosu (`kaynak`) | Excel | **9.1.1 Z** | Z | ✓ | ✓ | ✓ |
| YS-ÇY-LS-08 | Tehlikeli Madde ve Kimyasal Envanteri (`kimyasal`) | Excel | 6.1.2, 8.2 | M (KKDİK, GBF Yön.) | ✓ *(kimyasal varsa)* | ✓ *(kimyasal varsa)* | ✓ *(kimyasal varsa)* |
| YS-ÇY-LS-09 | Çevresel Acil Durum Senaryoları ve Tatbikat Takip Listesi (`acil`) | Excel | **6.1.1, 8.2 Z** | Z | ✓ | ✓ | ✓ |
| YS-ÇY-LS-10 | Tedarikçi ve Dış Kaynak Çevre Değerlendirme Listesi (`tedarikci`) | Excel | 8.1 | İ | B→YS-ÇY-LS-06 | ✓ | ✓ |
| YS-ÇY-LS-11 | Çevre İletişimi ve İlgili Taraf Bildirimleri Kayıt Listesi (`iletisim`) | Excel | **7.4 Z**, 9.3 f | Z | ✓ | ✓ | ✓ |
| YS-ÇY-LS-12 | Değişiklik Yönetimi Kayıt Listesi (`degisiklik`) | Excel | 8.1 | İ | B→YS-ÇY-LS-02 | ✓ | ✓ |
| YS-FR-04 | Uygunsuzluk ve Düzeltici Faaliyet Takip Listesi (`dof`) | Excel | **10.2 Z** | Z | ✓ | ✓ | ✓ |
| YS-FR-05 | Doküman Ana Listesi (`dokuman`) | Excel | 7.5 | Z | ✓ | ✓ | ✓ |

`YS-LS-01` (`baglam`) 00 bölümünde sayılmıştır; Mikro'da El Kitabı ekidir ve üretilmez.

### Formlar (Word — sahada doldurulur, kısa tut)

| Kod | Form | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-ÇY-FR-01 | Çevre Olayı / Döküntü Bildirim ve İnceleme Formu | Word | 10.2 | Z | ✓ | ✓ | ✓ |
| YS-ÇY-FR-02 | Çevre Saha Denetim Kontrol Listesi | Word | 9.1.1 | İ | B→YS-FR-02 | ✓ | ✓ |
| YS-ÇY-FR-03 | Çevresel Acil Durum Tatbikat Raporu | Word | 8.2 d | Z | ✓ | ✓ | ✓ |
| YS-ÇY-FR-04 | Değişiklik Çevre Değerlendirme Formu | Word | 8.1 | İ | B→YS-ÇY-PR-07 | ✓ | ✓ |
| YS-ÇY-FR-05 | Tedarikçi / Taşeron Çevre Taahhüt ve Bilgilendirme Formu | Word | 8.1 c | İ | B→YS-ÇY-TL-01 | ✓ | ✓ |
| YS-ÇY-FR-06 | Eğitim Katılım Formu | Word | 7.2 | Z *(yeterlilik kanıtı)* | ✓ | ✓ | ✓ |
| YS-ÇY-FR-07 | Atık Sahası Haftalık Kontrol Formu | Word | 8.1, 9.1.1 | İ | B→YS-ÇY-TL-01 | ✓ | ✓ |
| YS-FR-03 | Yönetimin Gözden Geçirme Toplantı Tutanağı | Word | **9.3 Z** | Z | ✓ | ✓ | ✓ |
| YS-FR-02 | İç Tetkik Soru Listesi ve Bulgu Formu | Excel | **9.2 Z** | Z | ✓ | ✓ | ✓ |

---

## 05 — Planlar

| Kod | Plan | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal | Not |
|---|---|---|---|---|---|---|---|---|
| YS-ÇY-PN-01 | Çevresel Acil Durum Planı | Word | **8.2 Z** | Z | B→YS-ÇY-PR-12 | ✓ | ✓ | 45001 ile entegre ise İSG Acil Durum Planı'nın çevre eki olur |
| YS-ÇY-PN-03 | İzleme, Ölçme ve Kalibrasyon Planı (`izleme`) | Excel | **9.1.1 Z** | Z | ✓ | ✓ | ✓ | Ölçüm periyotları izin şartından teyit edilir |
| YS-FR-01 | Yıllık Eğitim Planı ve Eğitim Matrisi (`egitim`) | Excel | **7.2 Z** | Z | ✓ | ✓ | ✓ | |
| YS-ÇY-PN-05 | İç Tetkik Programı (`tetkik`) | Excel | **9.2 Z** | Z | ✓ | ✓ | ✓ | |
| YS-ÇY-PN-06 | Sıfır Atık Yönetim Planı | Word | 8.1 | M (Sıfır Atık Yön., kapsamdaysa) | ✓ *(kapsamdaysa)* | ✓ *(kapsamdaysa)* | ✓ *(kapsamdaysa)* | Sıfır atık belgesi yükümlülüğü kapsamı ve kademesi teyit edilir |

---

## 07 — Denetim Hazırlık (kodsuz, Yol Gösterici — K2)

| Dosya | İçerik |
|---|---|
| Öz Değerlendirme.xlsx | Belgelendirme öncesi kontrol listesi (`references/denetim-oz-kontrol.md` Bölüm G dahil) |
| ISO 14001 2026 Geçiş Boşluk Analizi.xlsx | Yalnız 2015 sertifikalı kuruluş 2026'ya geçiyorsa (`references/gecis-2026.md`) |
| Mevcut Dokümanlar için Revizyon Rehberi.docx | Mevcut set varsa: korunacak / revize / birleştirilecek / iptal + gerekçe |
| Kod Geçiş Tablosu.xlsx | Mevcut set yeniden kodlanıyorsa eski kod → yeni kod |

Bu klasördeki dosyalar K2 kuralı gereği **kodsuz yol göstericidir** ve Doküman Ana
Listesi'ne (`YS-FR-05`) girmez.

---

## Süreç temelli ortak dokümanlar

Bu dört kalem her kademede üretilir; kaynakları süreç dosyaları ve profildir (`references/surec-temelli-yapi.md`).

| Kod | Doküman | Format | Madde | Üretim |
|---|---|---|---|---|
| YS-SK-NN | Süreç Kartı *(süreç başına bir kart)* | Word | 4.4, 8.1 | `render.py --surec` |
| YS-FR-06 | Hedef ve KPI Takibi (`hedef`) | Excel | **6.2, 9.1.1 Z** | `kpi_takip.py` |
| YS-LS-03 | Madde Karşılama Matrisi | Excel | 4–10 | `madde_matrisi.py` |

Liste tamamdır, sayı hedefi yoktur: plan, firmanın bütün süreçlerini ve standardın bütün
madde ve kontrollerini karşıladığında yeterlidir. Koşulu gerçekleşmeyen satır plana girmez.
Yukarıdaki tablolardan seçilen satırları ve bu dört kalemi `00_HAFIZA/proje_profili.json`
`dokumanlar` listesine birebir yaz; eksik karşılığı K2 kapısı gösterir.
