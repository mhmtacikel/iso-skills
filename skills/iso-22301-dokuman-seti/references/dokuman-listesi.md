# ISO 22301:2019 — Üretilecek Doküman Listesi

## İçindekiler

- 00 — Kapsam ve El Kitabı
- 01 — Politikalar
- 02 — Prosedürler
- 03 — Analiz ve Değerlendirme (Excel)
  - BIA'nın zorunlu sütunları
- 04 — Planlar
- 05 — Formlar
- 07 — Denetim Hazırlık
- Süreç temelli ortak dokümanlar

Doküman mimarisi eski ikili *Tam / Sade* ayrımı yerine **üç ölçek kademesine**
oturur (**Mikro**, **KOBİ**, **Kurumsal**); hesaplama kuralı, bayrak tanımları ve
mikro sadeleştirme ilkeleri için `references/olcek-ve-bayraklar.md` dosyasını esas al.
Kademe `scripts/hafiza.py` içindeki `olcek_hesapla()` işleviyle otomatik belirlenir
(`mikro`: `< 20` çalışan, regüle değil, çok tehlikeli değil; `kobi`: `20–99` çalışan,
regüle değil, çok tehlikeli değil; `kurumsal`: `≥ 100` çalışan veya regüle sektör
— ör. BDDK, EPDK, BTK, kritik altyapı — veya çok tehlikeli sınıf).

**Bayraklar (`olcek-ve-bayraklar.md` §2):**
- `Z` — **Standart zorunlu:** ISO 22301:2019'un açıkça muhafaza edilmesini veya saklanmasını istediği doküman/kayıt.
- `M` — **Mevzuat zorunlu:** Sektörel süreklilik/acil durum mevzuatı (BDDK, EPDK, BTK, AFAD vb. düzenlemeler) gereği zorunlu tutulan kayıtlar; kısa dayanak parantezde verilir.
- `İ` — **İyi uygulama:** Ayrı belge zorunluluğu olmayan destekleyici doküman; mikro kademede ilgili `Z` dokümanına veya El Kitabına birleştirilir ya da üretilmez.

**Kademe hücreleri:** `✓` ayrı kontrollü doküman olarak üretilir · `B→<KOD>` belirtilen dokümanın alt bölümü/sekmesi olarak birleştirilir · `–` bu kademede üretilmez.

**Kodlama (`references/ideal-sablon.md` §4):** Madde 4–10'daki ortak Annex SL
dokümanları tek standartlı kurulumda bile **`YS-`** ön ekiyle kodlanır; ISO
22301'e özgü politika, BIA, süreklilik stratejisi, müdahale/süreklilik planları
ve tatbikat kayıtları **`YS-İS-`** ön ekini korur.

---

## 00 — Kapsam ve El Kitabı

| Kod | Doküman | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-EK-01 | İSYS El Kitabı | PowerPoint | 4.4 | İ | ✓ *(§3.1 çapa)* | ✓ | ✓ |
| YS-İS-PL-00 | İSYS Kapsam Dokümanı | Word | **4.3.1 Z**, 4.3.2 | Z | ✓ | ✓ | ✓ |
| YS-İS-FR-01 | Bağlam Analizi | Word | 4.1 | İ | B→YS-EK-01 | ✓ | ✓ |
| YS-LS-01 | İlgili Taraflar Analizi | Excel | 4.2.1 | İ | B→YS-EK-01 | ✓ | ✓ |
| YS-İS-LS-03 | Yasal ve Düzenleyici Yükümlülükler Matrisi | Excel | **4.2.2 Z** | Z *(regüle ise M: BDDK/EPDK/BTK/AFAD)* | ✓ | ✓ | ✓ |

Mikro kademede `YS-İS-FR-01` ve `YS-LS-01` içerikleri `YS-EK-01` (*Kuruluş ve
Bağlamı* bölümü) altında birleşir; `YS-EK-01` (`olcek-ve-bayraklar.md` §3.1
gereği) birleştirilen `İ` başlıkları için çapa doküman olarak korunur.

---

## 01 — Politikalar

| Kod | Doküman | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-İS-PL-01 | İş Sürekliliği Politikası | Word | **5.2.1 Z**, 5.2.2 | Z | ✓ | ✓ | ✓ |
| YS-İS-PL-02 | Risk İştahı ve Kabul Kriterleri Beyanı | Word | 4.3.2, 6.1 | İ | B→YS-İS-PL-01 | B→YS-İS-PL-01 | ✓ |

---

## 02 — Prosedürler

| Kod | Doküman | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-PR-05 | Doküman ve Kayıt Kontrol Prosedürü | Word | **7.5 Z** | Z | ✓ | ✓ | ✓ |
| YS-PR-01 | Risk ve Fırsat Yönetimi Prosedürü | Word | 6.1 | İ | B→YS-İS-PR-03 | B→YS-İS-PR-03 | ✓ |
| YS-İS-PR-03 | BIA ve Risk Değerlendirme Metodolojisi | Word | **8.2.1 Z** | Z | ✓ | ✓ | ✓ |
| YS-PR-09 | Uygunsuzluk ve Düzeltici Faaliyet Prosedürü | Word | **10.1 Z** | Z | ✓ | ✓ | ✓ |
| YS-PR-07 | İç Tetkik Prosedürü | Word | **9.2 Z** | Z | ✓ | ✓ | ✓ |
| YS-PR-08 | Yönetimin Gözden Geçirmesi Prosedürü | Word | **9.3 Z** | Z | B→YS-PR-07 | ✓ | ✓ |
| YS-İS-PR-07 | Tatbikat (Alıştırma) Prosedürü | Word | **8.5 Z** | Z | ✓ | ✓ | ✓ |
| YS-PR-02 | Değişiklik Yönetimi Prosedürü | Word | 6.3, 8.1 | İ | B→YS-PR-05 | ✓ | ✓ |
| YS-İS-PR-09 | Tedarikçi Süreklilik Yönetimi Prosedürü | Word | 8.1, 8.3.4 | İ | B→YS-EK-01 | ✓ | ✓ |
| YS-İS-PR-10 | Dokümantasyon ve Yetenek Değerlendirme Prosedürü | Word | **8.6 Z** | Z | B→YS-İS-PR-07 | B→YS-İS-PR-07 | ✓ |

---

## 03 — Analiz ve Değerlendirme (Excel)

| Kod | Doküman | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|
| YS-İS-FR-02 | **İş Etki Analizi (BIA)** | **8.2.2 Z** | Z | ✓ | ✓ | ✓ |
| YS-İS-FR-03 | Süreklilik Risk Değerlendirmesi | **8.2.3 Z** | Z | ✓ | ✓ | ✓ |
| YS-İS-FR-05 | Strateji Seçimi ve Boşluk Analizi | **8.3.2, 8.3.3 Z** | Z | ✓ | ✓ | ✓ |
| YS-İS-FR-06 | Kaynak Gereksinimleri Tablosu | **8.3.4 Z** | Z | ✓ | ✓ | ✓ |
| YS-İS-LS-01 | Kritik Kaynak ve Sistem Envanteri | 8.3.4 | İ | B→YS-İS-FR-06 | ✓ | ✓ |
| YS-İS-LS-02 | Tedarikçi Kritiklik ve Süreklilik Envanteri | 8.3.4 | İ | B→YS-İS-FR-06 | ✓ | ✓ |

### BIA'nın zorunlu sütunları
Ayrıntı için `bia-ve-strateji.md` §2. Özetle: faaliyet, sahip, zaman dilimlerine
göre etki, MTPD, RTO, RPO, MBCO, bağımlılıklar (personel/sistem/veri/tedarikçi/
lokasyon/diğer faaliyet), zirve dönem, mevcut yetenek, boşluk.

**RTO < MTPD** kuralını tabloya formülle koy; ihlal edilirse hücre kırmızıya dönsün.

---

## 04 — Planlar

| Kod | Doküman | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-İS-PN-01 | Olay Müdahale Yapısı ve Kriz Yönetim Planı | Word | **8.4.2 Z** | Z | ✓ | ✓ | ✓ |
| YS-İS-PN-03 | İş Sürekliliği Planları (faaliyet/senaryo bazlı) | Word | **8.4.1, 8.4.4, 8.4.5 Z** | Z | ✓ | ✓ | ✓ |
| YS-İS-PN-05 | BİT Süreklilik / Felaket Kurtarma Planı | Word | 8.3.4, 8.4.4 | İ | B→YS-İS-PN-03 | ✓ | ✓ |
| YS-İS-PN-06 | Uyarı ve İletişim Planı | Word | **8.4.3 Z**, 7.4 | Z | ✓ | ✓ | ✓ |
| YS-İS-PN-04 | Yıllık Tatbikat Programı | Excel | **8.5 Z** | Z | ✓ | ✓ | ✓ |
| YS-İS-PN-07 | Yıllık İç Tetkik Programı | Excel | **9.2.2 Z** | Z | ✓ | ✓ | ✓ |
| YS-İS-PN-02 | Farkındalık ve Eğitim Planı | Word + Excel | 7.3 | İ | B→YS-FR-01 | ✓ | ✓ |

**İş sürekliliği planı kaç tane olmalı?** Tek bir dev plan yerine, öncelikli
faaliyet gruplarına göre 3–6 plan üretmek denetimde ve gerçekte daha iyi çalışır.
Tipik ayrım: (1) BT/sistem kesintisi, (2) lokasyon erişilemezliği, (3) kilit
personel kaybı, (4) tedarikçi kesintisi. Kullanıcının BIA'sına göre belirle.

---

## 05 — Formlar

| Kod | Doküman | Format | Madde | Bayrak | Mikro | KOBİ | Kurumsal |
|---|---|---|---|---|---|---|---|
| YS-İS-FR-07 | Tatbikat Planlama ve Sonuç Raporu Formu | Word | **8.5 Z** | Z | ✓ | ✓ | ✓ |
| YS-İS-FR-08 | Olay Kayıt ve Müdahale Formu | Excel | 8.4.2 | İ | B→YS-FR-04 | ✓ | ✓ |
| YS-İS-FR-09 | Acil Durum İletişim Listesi (çağrı ağacı) | Excel | **8.4.3 Z** | Z | ✓ | ✓ | ✓ |
| YS-İS-FR-10 | İletişim Şablonları (çalışan/müşteri/medya/yetkili) | Word | 8.4.3 | İ | B→YS-İS-PN-06 | B→YS-İS-PN-06 | ✓ |
| YS-İS-FR-11 | Dokümantasyon ve Yetenek Değerlendirme Formu | Excel | **8.6 Z** | Z | B→YS-İS-PN-04 | B→YS-İS-PN-04 | ✓ |
| YS-FR-04 | Uygunsuzluk ve Düzeltici Faaliyet Takip Formu | Excel | **10.1 Z** | Z | ✓ | ✓ | ✓ |
| YS-FR-03 | Yönetimin Gözden Geçirmesi Formu | Word | **9.3 Z** | Z | ✓ | ✓ | ✓ |
| YS-FR-02 | İç Tetkik Soru Listesi ve Bulgu Formu | Excel | 9.2 | Z | ✓ | ✓ | ✓ |
| YS-FR-05 | Doküman Ana Listesi | Excel | 7.5.3 | Z | ✓ | ✓ | ✓ |
| YS-FR-01 | Yetkinlik ve Eğitim Matrisi | Excel | **7.2 Z** | Z | ✓ | ✓ | ✓ |
| YS-İS-FR-15 | Rol Kartı (kesinti anında kim ne yapar — cep kartı) | Word | 7.3 | İ | B→YS-İS-PN-03 | ✓ | ✓ |

İletişim listesi (`YS-İS-FR-09`) en hızlı bayatlayan dokümandır. Formda "son
doğrulama tarihi" sütunu ve üç aylık doğrulama notu bulunsun.

Rol kartı (`YS-İS-FR-15`) standartta adı geçmez ama 7.3 farkındalığının en güçlü
kanıtıdır: denetçi çalışana "kesinti olsa ne yaparsınız?" diye sorduğunda
cebinden kart çıkması sistemin yaşadığını gösterir.

---

## 07 — Denetim Hazırlık

| Dosya | İçerik |
|---|---|
| `Madde-Kanit-Matrisi.xlsx` | Madde → doküman → kanıt → sorumlu → durum |
| `BIA-Zincir-Kontrolu.xlsx` | Faaliyet → RTO → strateji → kaynak → plan bağlantı kontrolü |
| `Oz-Degerlendirme.xlsx` | Madde bazlı uygunluk durumu |
| `OKUBENI.md` | Ne üretildi, ne eksik, sonraki adımlar |

`BIA-Zincir-Kontrolu.xlsx` bu standarda özgü ve çok değerli: her öncelikli
faaliyetin zincirin sonuna kadar takip edilebildiğini gösterir. Denetçinin
yapacağı testi kullanıcı önceden kendisi yapmış olur. Bu klasördeki dosyalar K2
kuralı gereği **kodsuz yol göstericidir** ve Doküman Ana Listesi'ne (`YS-FR-05`)
girmez.

---

## Süreç temelli ortak dokümanlar

Bu dört kalem her kademede üretilir; kaynakları süreç dosyaları ve profildir (`references/surec-temelli-yapi.md`).

| Kod | Doküman | Format | Madde | Üretim |
|---|---|---|---|---|
| YS-SK-NN | Süreç Kartı *(süreç başına bir kart)* | Word | 4.4, 8.1 | `render.py --surec` |
| YS-FR-06 | Hedef ve KPI Takibi (`hedef`) | Excel | **6.2, 9.1 Z** | `kpi_takip.py` |
| YS-LS-03 | Madde Karşılama Matrisi | Excel | 4–10 | `madde_matrisi.py` |

Liste tamamdır, sayı hedefi yoktur: plan, firmanın bütün süreçlerini ve standardın bütün
madde ve kontrollerini karşıladığında yeterlidir. Koşulu gerçekleşmeyen satır plana girmez.
Yukarıdaki tablolardan seçilen satırları ve bu dört kalemi `00_HAFIZA/proje_profili.json`
`dokumanlar` listesine birebir yaz; eksik karşılığı K2 kapısı gösterir.

- Tek lokasyonlu ve regüle olmayan kuruluşta `YS-İS-FR-11`, `YS-İS-PN-04` içinde sayfa olarak tutulabilir.
