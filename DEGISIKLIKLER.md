# 3.2.0 değişiklikleri (2026-12-23)

## Yeni skill

- **`iso-9001-dokuman-seti`**: ISO 9001:2026 (altıncı baskı, Eylül 2026) esaslı Kalite Yönetim Sistemi doküman seti (`KYS-` ön eki); ISO 9001:2015 (+ Amd 1:2024) hedefi K1'de seçilebilir. 2026 farkları madde madde `references/gecis-2015-2026.md` altında (3 Terimler standardın içinde, 5.1.1 kalite kültürü ve etik davranış, 5.3 dürüstlük, 6.1.2 riskler / 6.1.3 fırsatlar ayrımı, 6.3 a–g, 7.3 e, 8.2.1 e kesinti bilgilendirmesi, 9.1.3 ve 9.3.2 genişlemesi, 10.1 sürekli iyileştirme / 10.2 uygunsuzluk sırası); IAF geçiş süresi ve TS EN ISO 9001:2026 Türkçe metni `[TEYİT]` işaretli. Doküman listesi tasarım, ölçüm cihazı, mülkiyet, fiziksel ürün, hizmet, özel proses ve proje bazlı iş koşullarına göre seçilir (KOBİ 45–63, Kurumsal 48–66 dosya). `kayitlar_9001.py` 22 Excel kayıt üretir: süreç envanteri ve etkileşim matrisi, ayrı sayfalı risk ve fırsat kaydı, formüllü sözleşme gözden geçirme, ağırlıklı tedarikçi değerlendirme, kalibrasyon takibi (EDATE, kalan gün, geçerlilik), iş günü bazlı geri bildirim süreleri, serbest bırakma ve uygun olmayan çıktı kayıtları; sürüm profilden (`--surum`) okunur, varsayılan 2026; mikro kademede `altyapi, bilgi` düşer.

## Motor ve ortak referanslar

- `ideal-sablon.md`: `KYS` ön eki Faz 3'ten çıkarılıp tanımlı ön eklere alındı.
- `denetci-rehberi.md` ve `denetim_paketi.py`: Sert Ret 3 ve Kabul Kriteri 3'teki 9001 istisnası "4.3 uyarınca gerekçesiyle uygulanamaz belirlenen şartlar (tipik 8.3, 7.1.5.2, 8.5.3)" olarak düzeltildi; önceki metin yalnız 8.3'ü sayıyordu.
- `MOTOR_SURUM` 3.2.0.

## Entegre YS

- `iso-entegre-yonetim-sistemi` 9001 (KYS) standardını tanır: açıklama, standart listesi ve görüşme soruları, `kayitlar_9001.py` çağrısı ve mikro tuzağı, Annex SL çekirdek haritası (6.1/6.2 sütunu, Katman 3 satırı, iklim tadilatı ve 2026 madde sırası notu), kod/klasör şeması ve ghost-writer rehberi güncellendi. 9001 ile 10002 birlikteliğinde şikâyet akışının `MMYS-` dokümanlarında kalacağı yazıldı.

## Skill'ler arası tutarlılık

- **Değişiklik yönetimi kodu:** 45001'de `İSGYS-PR-10`, 14001'de `ÇYS-PR-11` olan Değişiklik Yönetimi prosedürü, diğer setlerdeki (9001, 27001, 22301, 27701, 42001, entegre) gibi ortak `YS-PR-02` koduna alındı. 45001:2018'de ayrı 6.3 yoktur, `YS-PR-02` 8.1.3'ü karşılar; 14001'de 8.1 ve 2026'da 6.3. Entegre skill ve Annex SL haritası, 45001/14001 birlikteliğinde tek `YS-PR-02` yazılacağını açıkça söyler. Eski kodlar `araclar/kod_esleme/` altına eklendi (`iso-14001-dokuman-seti.json` yeni).
- **9001 + 10002 şikâyet ve memnuniyet:** 10002 skill'inin "9001 9.1.2 ve 10002 8.3 tek prosedürde birleşebilir" notu ile entegre skill'in "şikâyet akışı `MMYS-`'de kalır" kuralı tek kurala indirildi: şikâyet akışı ve süreleri yalnız `MMYS-` dokümanlarında; memnuniyet ölçümü tek prosedür, `MMYS-PR-06` `KYS-PR-11`'e birleştirilir (9.1.2 genel memnuniyet ve 10002 8.3 şikâyetçi memnuniyeti ayrı bölüm); kayıtlar ayrı (`KYS-LS-11`, `MMYS-LS-07`). Kural 9001, 10002 ve entegre skill'lerde aynı sözlerle yazıldı.

## Düzeltmeler

- **Açılır listeler:** `kayitlar_14001.py` (Boyut Kategorisi, İşletme Koşulu, Kontrol / Etki Düzeyi), `kayitlar_42001.py` (Karar Özerkliği) ve `kayitlar_9001.py` (Ders Alınanlar, Kaynak) içinde virgül geçen seçenekler Excel'de birden çok seçeneğe bölünüyordu; seçenek içi virgüller ` / ` ile değiştirildi.
- **14001 mevzuat adları:** "Atık Yağların Yönetimi Yönetmeliği" ve "Atık Elektrikli ve Elektronik Eşyaların Yönetimi Hakkında Yönetmelik" güncel adlarıyla yazıldı; eski "Kontrolü" adları kaldırıldı.

## Testler

- `test_kayitlar.py`: 9001 üreteci tüm-üreteç listelerine eklendi (2026 ve 2015 tam çıktı taraması 0 bloker); profilden sürüm, ayrı risk/fırsat sayfaları, sürüme göre tetkik programı, mikro sade dışı ve tedarikçi ağırlık/kalibrasyon formülü testleri.
- `test_kayitlar.py`: bütün üreteçlerde açılır liste seçeneklerinin virgül içermediği ve 14001 atık yönetmeliklerinin güncel adı testleri.

# 3.1.0 değişiklikleri (2026-12-16)

## Yeni skill'ler

- **`iso-14001-dokuman-seti`**: TS EN ISO 14001:2015 (+ Amd 1:2024) Çevre Yönetim Sistemi doküman seti (`ÇYS-` ön eki). Türk çevre mevzuatı katmanı (Çevre Kanunu, ÇED, çevre izin/lisans, atık, emisyon, gürültü, su vb.; RG atıfları `[TEYİT]` işaretli), yaşam döngüsü bakışlı çevre boyutu analizi ve iki seçmeli önemlilik yöntemi (`--yontem puanlama` varsayılan, `--yontem filtre`). ISO 14001:2026 geçişi `references/gecis-2026.md` altında: 2026 metni yalnız ikincil kaynaklardan özetlendi, TS metniyle teyit edilmeden madde atfı yapılmaz. `kayitlar_14001.py` 18 kayıt üretir; standart sürümü profilden (`--surum`) okunur.
- **`iso-10002-dokuman-seti`**: ISO 10002:2018 Müşteri Memnuniyeti Yönetim Sistemi / şikâyet yönetimi doküman seti (`MMYS-` ön eki); ISO 10001:2018 davranış kodu isteğe bağlı modül. Tüketici mevzuatı + KVKK çekirdeği ve düzenlenmiş sektör katmanı (sektörel süreler `[TEYİT]`). `kayitlar_10002.py`: formüllü şikâyet kaydı (öncelik, WORKDAY tabanlı hedef bildirim/yanıt tarihi, SLA durumu; kişisel veri sütunu yok), kanal, yetki/eskalasyon, yasal yükümlülük, risk-fırsat, KPI, memnuniyet ve ortak kayıtlar; `MMYS-LS-08` davranış kodu izleme yalnız `--kod-modulu` ya da profilde `iso-10001` varsa üretilir.

## Motor ve ortak referanslar

- `hafiza.py`: isteğe bağlı `firma.cevre_izin_sinifi` (ÇİL Ek-1/Ek-2), `firma.ced_karari` ve `firma.atik_isleme_lisansi` alanları; ölçek hesabına çevre alt sınırı: Ek-1, ÇED Olumlu veya atık işleme lisansı → `kurumsal`; Ek-2 veya "ÇED Gerekli Değildir" → en az `kobi`. Yalnız tehlikeli atık üreticisi olmak otomatik `kurumsal` yapmaz (çok yaygın olduğu için bilinçli olarak dışarıda bırakıldı).
- `tutarlilik_tarama.py`: Bloker 11'e eski sürüm kalıpları ISO 14001:2004, ISO 10002:2004/2014 ve ISO 10001:2007 eklendi.
- `ideal-sablon.md` ve `olcek-ve-bayraklar.md`: `ÇYS` / `MMYS` ön ekleri ve 14001 çevre alt sınırı.
- `MOTOR_SURUM` 3.1.0.

## Entegre YS

- `iso-entegre-yonetim-sistemi` 14001 (ÇYS) ve 10002 (MMYS) standartlarını tanır: kapsam görüşme soruları, Annex SL çekirdek haritası (6.1/6.2 ve Katman 3), kod/klasör şeması ve ghost-writer tutarlılık rehberi güncellendi. 10002'nin Annex SL yapısında olmadığı ve eşleme tablosu belirtildi. `iso-tetkik-raporu-ghostwriter` kapsamı değişmedi.

## Testler

- `test_hafiza.py`: çevre alt sınırı ve geçersiz değer testleri; `test_tarama.py`: yeni eski-sürüm blokerleri; `test_kayitlar.py`: 14001 ve 10002 üreteçleri (yöntem seçimi, profilden sürüm, mikro sade dışı, davranış kodu modülü, şikâyet formülleri) ve tam çıktı taraması.

# 3.0.0 değişiklikleri (2026-12-06)

Kurulum ve bakım: `README.md`.

## v2 → v3 özet (sorun → çözüm)

| Sorun (v2 teşhisi) | Çözüm (v3) |
|---|---|
| Üç ayrı kopya (GitHub, `~/.claude/skills`, `~/.agents/skills`, claude.ai) zamanla ayrışıyordu | Tek kaynak GitHub reposu; `kurulum.py` skill'leri hedef dizinlere kopyalar, `.iso-skills-surum` damgası bırakır ve `--kontrol` ile sapma/çift yükleme yakalar |
| Eski yerel kopyada çelişen talimat ("dolu kayıt üret" ↔ "gerçekleşmemiş faaliyet kaydı üretilemez") | Çelişkili kopya tek kaynakla kalktı; formlar boş ama firmaya kurgulu üretilir, örnek satır yalnız `[ÖRNEK]` taşır, etiketsiz geçmiş tarihli dolu kayıt blokerdir |
| Word içeriğinde serbestlik çok yüksekti; motor yalnız kabuk veriyordu, başlık iskeleti ve derinlik her koşumda değişiyordu | Anlatı dokümanları (PL, EK, PR, PN, TL) önce JSON sözleşme + Markdown gövde olarak yazılır, `belge_dogrula.py` ile doğrulanır, ardından `render.py` ile `.docx` basılır |
| Yumuşak kapılar ("kapat veya gerekçesiyle listele") ve üretimi yapan aynı bağlamda öz-denetim | Deterministik K1–K4 kapıları (`kapi.py`), `tutarlilik_tarama.py` v3 bloker/uyarı/boşluk ayrımı, `denetim_paketi.py` ile taze bağlamda (alt ajan veya ayrı oturum) bağımsız denetim ve v2 gözlemlerine dayalı "Bunu düşünüyorsan dur" kırmızı bayrak tablosu |
| Motor hataları: US Letter sayfa, 17 cm taşan antet, kapakta antet/altbilgi çakışması, geçersiz `cell.height`, `tblHeader`/`cantSplit` ve `tr-TR` eksikliği, TOC'un kendini listelemesi, firma şablonunda stil ezilmesi, çift antet | `ys_docx.py` v3 tek ideal şablon: A4 (16,8 cm kullanılabilir genişlik), tek antet, doküman türü profilleri (`tek_sayfa`, `kapakli`, `saha`, `yol_gosterici`), genişletilmiş `Kimlik` metaverisi, gerçek Heading 1–3, `w:lang=tr-TR`, tablo başlık tekrarı/satır bölünme koruması, TOC düzeltmesi, firma şablonu için `karma`/`birebir` modları; Excel üreteçlerinde kimlik şeridi ve `--profil` desteği |
| Proje hafızası yoktu; oturumlar arası firma bağlamı ve kararlar kayboluyordu; ortak kurallar skill'lerde tekrarlanıyordu | `hafiza.py` çekirdeği (`00_HAFIZA/proje_profili.json`, `sema_surum: "1"`), `_ortak/references/` ortak referansları (tüm skill'lere senkron) ve ajan-özgü araç adlarının yalnız "Çalışma ortamı" bölümünde tutulması (CI'da denetlenir) |

## Yeni ve güncellenen betikler

- **`_ortak/scripts/render.py`**: Doğrulanmış sözleşme (JSON) + gövde (Markdown) çiftlerinden `ys_docx.py` ile `.docx` üretir; tek bir belgede bile doğrulama hatası varsa hiç `.docx` yazmaz (çıkış 2).
- **`_ortak/scripts/belge_dogrula.py`**: Anlatı dokümanlarının (PL, EK, PR, PN, TL) JSON sözleşmesini, profil zorunlu başlık sırasını (`iskeletler.json`), alan tiplerini, kod kalıplarını ve yer tutucu satır kurallarını denetler.
- **`_ortak/scripts/iskeletler.json`**: Prosedür (`PR`) dokümanlarında `Tanımlar` bölümü zorunlu kılındı (`belge_dogrula.py` ile denetlenir; tekrarlar arası başlık iskeleti tutarlılığını sabitler).
- **`_ortak/scripts/hafiza.py`**: `00_HAFIZA/proje_profili.json` proje profilini oluşturur (`olustur`), doğrular (`dogrula`), ölçek kademesini hesaplar (`olcek`) ve özgüllük/tarama sözlüğü üretir (`sozluk`).
- **`_ortak/scripts/kapi.py`**: K1 (profil + logo/onay + OSINT durumu), K2 (kapsam ve plan onayı), K3 (sözleşme/gövde doğrulama) ve K4 (sıfır bloker + bağımsız denetim `GECTI`) kapılarını deterministik olarak denetler.
- **`_ortak/scripts/denetim_paketi.py`**: Üretilen set için `_denetim/DENETIM_ISTEGI.md` paketini (denetçi talimatı, profil özeti, dosya listesi, tarama raporu ve beklenen `DENETIM_SONUCU.json` biçimi) hazırlar, varsa önceki denetim sonucunu arşivler.
- **`_ortak/scripts/tutarlilik_tarama.py` (v3)**: Bulguları **bloker** (çıkış 2; kırık çapraz referans, kapsam sapması, ölçülemez ifade, eski sürüm/mülga mevzuat atfı, etiketsiz geçmiş kayıt, Excel formül hatası, açık `[TEYİT GEREKLİ: OSINT]`, kişisel veri kalıbı), **uyarı** (özgüllük eşleşmesi vb.) ve **boşluk** (`[DOLDURULACAK]`) olarak ayırır; `--profil` ile `hafiza.py` sözlüğünü doğrudan kullanır.
- **`kurulum.py`** (repo kökü): `skills/iso-*` klasörlerini `~/.claude/skills` ve `~/.agents/skills` dizinlerine kurar/günceller (junction/symlink güvenli); `--kontrol` sapma ve çift yükleme denetimi yapar.
- **`evals/kos.py`, `evals/olc.py`, `evals/karsilastir.py`**: Ölçüm aracı kullanım limiti/hata/zaman aşımıyla yarıda kesilen koşumları (`tamamlandi: false`, `kesinti`) tanıyıp ölçülemedi sayar; `kos.py` `--limit-bekle` bayrağıyla limit sıfırlanmasını bekleyip `--continue` ile sürdürebilir.

## YS- kod geçişi ve mevcut müşteri setleri

- Ortak Annex SL dokümanları tek standartlı kurulumlarda dahi `YS-` ön ekiyle kodlanır; entegre skill'deki `EYS-` ön eki de `YS-` ile birleştirildi. Böylece projeye ikinci bir standart eklendiğinde ortak dokümanların yeniden kodlanması gerekmez. Standarda özgü ön ekler (`BGYS`, `HYYS`, `İSYS`, `KVYS`, `YZYS`, `İSGYS`) korunur.
- **Brownfield notu:** v2 ile üretilmiş mevcut müşteri doküman setleri `YS-` kodlarına **taşınmaz**; mevcut projelerdeki kodlama korunur. `YS-` kodlaması yeni projelere uygulanır.

## Ölçek kademeleri ve Z/M/İ bayrakları

- İkili `tam / --sade` ayrımının yerini üç ölçek kademesi aldı: **Mikro** (<20 çalışan), **KOBİ** (20–99 çalışan) ve **Kurumsal / Regüle** (100+ çalışan veya BDDK/EPDK/BTK lisanslı, kritik altyapı, çok tehlikeli sınıf).
- Tüm `dokuman-listesi.md` tablolarına **Z** (standart zorunlu), **M** (mevzuat zorunlu) ve **İ** (iyi uygulama) bayrakları eklendi. Mikro ölçekte İ dokümanları birleştirilir veya üretilmez; Z/M dokümanlar ise içerikleri korunarak bir ev sahibi dokümana (`B→`) birleştirilebilir (madde matrisinde izlenir; SKILL'in ayrı kayıt şart koştuğu durumlar hariç). Üretilen her doküman tam firma özgüllüğüyle yazılır.

## Son inceleme sonrası davranış değişiklikleri

- Doküman kodu dilbilgisi tek tanımda: `YS|<SİSTEM>-<TÜR>-NN` veya `NNN`, isteğe bağlı `-NN` alt kod (ör. `İSGYS-TL-201`, `YS-TL-01-01`). Desene uymayan kaynak dosya, `kimlik.kod`–dosya adı uyuşmazlığı ve çıktı adı çakışması K-3 hatasıdır (sessiz atlama yok).
- Profilde verilen logo/kurumsal şablon proje kökünden çözülür; bulunamazsa `render.py` çıkış 2 verir (kurumsal kimlik sessizce düşmez).
- K-2 boş kapsam metnini ve hatalı tarih biçimini reddeder; açılamayan `.docx`/`.xlsx` taramada bloker (`18 Okunamayan dosya`).
- `DENETIM_ISTEGI.md` bağımsız denetçiye Likert puan yerine 6 ikili boyut ve rehberdeki sert ret listesini verir.
- Prosedürlerde `Tanımlar` bölümü zorunlu.

## Bilinen sınırlar (Faz 2)

- v3 ölçümü (aşağıda) son inceleme düzeltmelerinden önce alındı; bu düzeltmeler birim/entegrasyon testleriyle (322 test) doğrulandı, ölçüm koşumu tekrarlanmadı.
- Ölçüm ajanı geçici çalışma klasörü dışına yardımcı betik yazabiliyor (değerlendirme yalıtımı).
- 4 Excel üretecinde `--sade` etkisiz; üreteç CLI'larında v3 metaveri bayrakları (`--sahip-rol`, `--saklama-suresi`, `--durum`) yok.
- 27001 Mikro sadeleştirmesi bazı Word formlarını Excel kayıtlarına birleştiriyor (`SADE_ESLEME`).
- P2/P3 senaryoları ve her skill için birden fazla senaryo ölçülmedi.

## Yükseltme

- **claude.ai / Cowork:** Releases'teki yeni zip'leri yükleyin, eskilerini kaldırın.
- **Claude Code / agy / Copilot CLI:** Repoyu güncelleyip `python kurulum.py` çalıştırın (`python kurulum.py --kontrol` ile sapma olmadığını doğrulayın).

## Ölçüm (v2 → v3)

- v2 baseline özeti: `evals/sonuclar/v2/ozet.md`
- v3 sonuçları: [evals/sonuclar/v3/ozet.md](evals/sonuclar/v3/ozet.md) — 27001 P1 iki koşumda (`v3c`, R26 sonrası) kod Jaccard, başlık aynılığı ve A4 oranı 1,0 (21 kod), bloker 0; 27001 P4 baskı senaryosunda onaysız üretim 0 (K1/K2 sordu); 45001 P5'te 77 kodlu dokümanla bloker 0 ve A4 %100.

---

# iso-* skill'leri — 2.0.0 değişiklikleri (2026-11-04)

Kurulum ve bakım: `README.md`.

## Test bulgularına göre yapılanlar
| Bulgu (baseline test) | Çözüm |
|---|---|
| Tetkik skill'i "uygunsuzluk yok" sonucunu dayatıyor, eksik kişi adı ve delil uyduruyordu; test ajanı skill'e karşı gelmek zorunda kaldı | Skill baş tetkikçi asistanı olarak yeniden yazıldı: sınıfı ve sonucu tetkikçi verir, sorular tek mesajda ve taslak metinle sorulur, uydurma yok, yazım kalıbı tarifli (sıfır klişe) |
| 42001 SKILL.md 1467 satırdı, ajan %61'ini okudu; ekler references ile çift kopyaydı | 482 satıra indi; ekler 5 reference dosyasına, gömülü Python betiği `scripts/envanter_senkron.py`'ye taşındı; hafif yol ve eklentisiz akış eklendi |
| 4.1/4.2'de iklim değişikliği tadilatı (Amd 1:2024) yoktu | 27001, 22301, 20000-1 madde rehberlerine ve entegre haritaya eklendi |
| Motor 6 skill'de kopya ve ayrışmıştı; 5'inde `tr_upper` yoktu | Motor 2.0.0 tek kaynak; K1 (`tr_upper`), K2 (`Kimlik(tur="yol_gosterici")`), K3 (`tr()` sözlüğü) yerleşik |
| `kayitlar_27701.py` her çalıştırmada çöküyordu (sayfa adında "/") | Motorda sayfa adı temizleme |
| Cowork araçlarına bağlıydı (device_*) | Her skill'de "Çalışma ortamı" tablosu: Cowork ↔ Claude Code |
| 10 maddelik tutarlılık taraması her seferinde elle yazdırılıyordu | `scripts/tutarlilik_tarama.py` |
| K2 (kodsuz yol gösterici) ile doküman listelerindeki RP kodları çelişiyordu | 27001, 27701, entegre referansları ve 27701 betiği düzeltildi |
| 100 satırı aşan referanslarda içindekiler yoktu | Eklendi |
