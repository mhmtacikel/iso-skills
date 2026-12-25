# ISO/IEC 20000-1:2018 Madde 4–7, 9–10 — Yönetim Sistemi Gövdesi

## İçindekiler

- 4 — Kuruluşun bağlamı
- 5 — Liderlik
- 6 — Planlama
- 7 — Destek
- 9 — Performans değerlendirmesi
- 10 — İyileştirme
- Zorunlu dokümante bilgi — hızlı kontrol listesi

Madde 8 (hizmet yönetimi süreçleri) ayrı dosyadadır: `madde-8-surecler.md`.
Burada Annex SL gövdesi ve 20000-1'e özgü farkları var.

`Z` = dokümante edilmiş bilgi olarak açıkça istenen. Hiçbir madde hariç tutulamaz.

---

## 4 — Kuruluşun bağlamı

**İklim değişikliği (Amd 1:2024).** ISO/IEC 20000-1:2018/Amd 1:2024 (Şubat 2024, "Climate
action changes") iki ekleme yapar ve belgelendirme denetimlerinde aranır:
**4.1**'e "kuruluş iklim değişikliğinin ilgili bir husus olup olmadığını
belirler" şartı; **4.2**'ye "ilgili taraflar iklim değişikliğiyle ilgili
gerekliliklere sahip olabilir" notu. Bağlam Analizi'ne iklim değişikliğini
ayrı bir satır olarak koy ve ilgili olup olmadığına **gerekçeli** karar yaz
(ör. veri merkezi/bulut sağlayıcısının aşırı hava olaylarına dayanıklılığı,
enerji kesintisi, müşterinin sürdürülebilirlik şartları). "İlgili değildir"
kararı da geçerlidir ama gerekçesiz olamaz. İlgili taraflar tablosunda
iklimle ilgili gereklilik varsa işaretle.

| Madde | Gereklilik | Doküman | Denetçi ne sorar |
|---|---|---|---|
| 4.1 | İç ve dış hususlar | YS-HY-FR-01 Bağlam Analizi | "Hizmet sunumunuzu etkileyen dış etkenler neler?" |
| 4.2 | İlgili taraflar ve gereklilikleri | YS-LS-01 | "Müşterileriniz hangi hizmet seviyelerini bekliyor?" |
| 4.3 **Z** | HYYS kapsamı: hizmetler, lokasyon, **yönetişim gösterilebilirliği** | YS-HY-PL-00 Kapsam Dokümanı | "Bu hizmeti siz mi sunuyorsunuz, tedarikçi mi? Kontrolünüz nasıl?" |
| 4.4 | HYYS'nin kurulması ve sürekli iyileştirilmesi | YS-EK-01 | "Süreç haritanız ve süreç etkileşimleriniz?" |

**20000-1'e özgü:** Kapsam, kuruluşun hizmet yönetimi üzerinde yönetişim
gösterebildiği alanla sınırlıdır. Kapsam dokümanında şunlar açıkça yazılmalı:
kapsanan hizmetler (katalog referansıyla), lokasyonlar, kapsam dışı bırakılanlar
ve gerekçeleri, diğer taraflarca işletilen prosesler ve bunların yönetişimi (8.2.3).

---

## 5 — Liderlik

| Madde | Gereklilik | Doküman |
|---|---|---|
| 5.1 | Üst yönetimin liderlik ve taahhüdü; hizmet yönetiminin iş hedefleriyle uyumu | YGG tutanakları, bütçe |
| 5.2 **Z** | Hizmet yönetimi politikası: amaca uygun, hedeflere çerçeve, uyum ve sürekli iyileştirme taahhüdü; dokümante, duyurulmuş, erişilebilir | YS-HY-PL-01 |
| 5.3 | Rol, sorumluluk ve yetkiler; **hizmet sahipliği** ve süreç sahipliği | YS-EK-01 §Roller, görev tanımları |

**Yazarken:** 20000-1'de **hizmet sahibi** ve **süreç sahibi** ayrımı denetimde
sorulur. Hizmet sahibi bir hizmetin uçtan uca performansından, süreç sahibi bir
sürecin (örn. değişiklik yönetimi) tüm hizmetler genelinde işleyişinden
sorumludur. İkisini tek kişiye vermek mümkün ama tanımın ayrı olması gerekir.

---

## 6 — Planlama

| Madde | Gereklilik | Doküman |
|---|---|---|
| 6.1 | Risk ve fırsatların belirlenmesi ve ele alınması | YS-PR-01 + YS-HY-FR-16 |
| 6.2 **Z** | Hizmet yönetimi hedefleri: ölçülebilir, izlenen, duyurulan, güncellenen; ne/kaynak/kim/ne zaman/nasıl değerlendirilecek | YS-FR-06 |
| 6.3 | **Hizmet yönetim sisteminin planlanması** — HYYS'nin nasıl kurulacağı, kaynaklar, roller, süreç arayüzleri, zaman çizelgesi | YS-HY-PN-01 **Hizmet Yönetim Planı** |

**Hizmet Yönetim Planı (6.3)** bu standarda özgü ve önemli bir çıktıdır.
İçermesi gerekenler: HYYS'nin amaç ve kapsamı, hizmet yönetimi hedefleri,
roller ve sorumluluklar, süreçler ve aralarındaki arayüzler, kaynaklar,
teknoloji/araçlar, iyileştirme yaklaşımı, zaman çizelgesi. El kitabıyla
karıştırma — el kitabı sistemi tarif eder, plan onu nasıl kuracağını anlatır.

---

## 7 — Destek

| Madde | Gereklilik | Doküman |
|---|---|---|
| 7.1 | Kaynaklar (insan, teknoloji, bilgi, finansal) | Bütçe, kadro, araç envanteri |
| 7.2 **Z** | Yetkinlik ve **yetkinlik kanıtı** | YS-FR-01 Yetkinlik Matrisi |
| 7.3 | Farkındalık: politika, hedeflere katkı, uygunsuzluğun sonuçları | YS-HY-PN-02 |
| 7.4 | İletişim | YS-HY-PN-05 İletişim Planı |
| 7.5.1–7.5.3 **Z** | Dokümante bilgi: oluşturma, güncelleme, kontrol | YS-PR-05 |
| 7.5.4 | **Hizmet yönetim sistemi bilgisi** — bilginin belirlenmesi, sürdürülmesi ve erişilebilir kılınması | Bilgi bankası, bilinen hata veritabanı |

**7.5.4** diğer Annex SL standartlarında yoktur; 20000-1'e özgüdür. Bilgi
yönetimi (knowledge management) kastedilir: hizmet masası bilgi bankası,
bilinen hata veritabanı, çözüm makaleleri, SSS. Bu maddeyi karşılayan somut
bir yapı gösterilmeli — "Confluence'ta sayfalarımız var" yeterli değil,
oluşturma/gözden geçirme/güncelleme mekanizması tanımlı olmalı.

---

## 9 — Performans değerlendirmesi

| Madde | Gereklilik | Doküman |
|---|---|---|
| 9.1 **Z** | İzleme, ölçme, analiz ve değerlendirme: ne, yöntem, ne zaman, kim; **hizmet ve HYYS performansı** | YS-FR-06 + hizmet raporları |
| 9.2 **Z** | İç tetkik ve tetkik programı; tarafsızlık; sonuçların raporlanması | YS-PR-07 + YS-HY-PN-03 |
| 9.3 **Z** | YGG: girdiler ve kararlar | YS-FR-03 |
| 9.4 **Z** | **Hizmet raporlaması**: HYYS ve hizmet performansının raporlanması, rapora dayanan kararlar | YS-HY-PR-13 + YS-HY-FR-06 |

**YGG girdileri (9.3.2)** 20000-1'de hizmet odaklı ek başlıklar içerir:
önceki YGG durumu, iç/dış hususlardaki değişiklikler, hizmet performansı ve
SLA uyumu, müşteri geri bildirimi ve şikâyetleri, uygunsuzluk ve DÖF durumu,
izleme/ölçme sonuçları, tetkik sonuçları, tedarikçi performansı, kaynak
yeterliliği, risk ve fırsatların durumu, iyileştirme fırsatları.

**Müşteri geri bildirimi ve şikâyetleri** ayrı bir girdi başlığıdır — 8.3.2
iş ilişkileri yönetimiyle bağlantılıdır. Şikâyet kayıt mekanizması olmayan bir
HYYS bu girdiyi besleyemez.

---

## 10 — İyileştirme

| Madde | Gereklilik | Doküman |
|---|---|---|
| 10.1 **Z** | Uygunsuzluk ve düzeltici faaliyet: tepki, kök neden, benzerinin araştırılması, etkinlik gözden geçirmesi; **kayıt** | YS-PR-09 + YS-FR-04 |
| 10.2 | Sürekli iyileştirme; iyileştirme fırsatlarının değerlendirilmesi ve önceliklendirilmesi | YS-HY-FR-09 |

**İyileştirme kayıt defteri (CSI register)** 20000-1 uygulamalarında beklenen
bir yapıdır: her iyileştirme fikri kaydedilir, değerlendirilir,
önceliklendirilir, sahibi ve termini atanır, sonucu ölçülür. Kaynakları:
tetkik bulguları, problem analizleri, müşteri geri bildirimi, SLA ihlalleri,
tatbikat sonuçları, çalışan önerileri.

---

## Zorunlu dokümante bilgi — hızlı kontrol listesi

1. HYYS kapsamı (4.3)
2. Hizmet yönetimi politikası (5.2)
3. Hizmet yönetimi hedefleri (6.2)
4. Hizmet yönetim planı (6.3)
5. Yetkinlik kanıtı (7.2)
6. Gerekli görülen dokümante bilgi (7.5.1)
7. Hizmet kataloğu (8.2.4)
8. Konfigürasyon bilgisi / CMDB (8.2.6)
9. SLA'lar (8.3.3)
10. Diğer taraflarca işletilen proseslere ilişkin kayıtlar (8.2.3)
11. Hizmet raporları (9.4)
12. Kapasite planı ve kayıtları (8.4.3)
13. Değişiklik, sürüm, olay, talep, problem kayıtları (8.5, 8.6)
14. İzleme ve ölçme sonuçları (9.1)
15. İç tetkik programı ve sonuçları (9.2)
16. YGG sonuçları (9.3)
17. Uygunsuzluk ve düzeltici faaliyet kayıtları (10.1)
