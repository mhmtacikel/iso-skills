# Envanter ve Risk Formları (4.0) Implementation Plan

> **For agentic workers:** Bu plan `superpowers:executing-plans` ile oturum içinde uygulanır (danışman alt ajan istemedi). Adımlar `- [ ]` ile izlenir.

**Goal:** Her standarda kendi envanterini, risk formunu ve yöntem belgesini veren; numarayla bağlanan, firmaya özgü risk üreten ve yanlış sonuç vermeyen formlar.

**Architecture:** Seviye kuralı tek yerde, `ys_risk.py` içindedir; üreteçler formülü oradan alır. Envanterler ayrı dosyadır, bağ yalnız kayıt numarasıdır ve `tutarlilik_tarama.py` denetler. Risk adayları projede araştırılır, `00_HAFIZA/risk_adaylari.json` dosyasında durur ve süreç sahibinin teyidiyle forma geçer.

**Tech Stack:** Python 3.12, openpyxl, python-docx, pytest; formül denemesi için Windows'ta Excel (COM)

**Spec:** `docs/superpowers/specs/2026-12-24-envanter-risk-formlari-design.md` — bölüm 0 bağlayıcıdır; sonraki bölümler onunla çelişirse bölüm 0 geçerlidir.

## Global Constraints

- Dal `surec-temelli-yapi`. Push, PR, etiket, kurulum ve yayın yok; ayrı onay ister.
- Ortak dosya `_ortak/` içinde yazılır, `senkron.py` ile dağıtılır; kopya elle değiştirilmez.
- Seviye adları `Düşük`, `Orta`, `Yüksek`; eksik puan `EKSİK`. Hiç puan yoksa hücre boştur.
- Ortak seviye tablosu, belge kodları ve numara ön ekleri tasarım bölüm 0'daki gibidir.
- 14001, 45001, 9001 ve 10002 kendi yöntemini korur; ortak tabloya zorlanmaz.
- Kişi adı, müşteri verisi ve ücretli standart metni repoya girmez. Sektör aramasında firma adı yazılmaz.
- Yeni her Türkçe form metninin İngilizce karşılığı `ceviri_en.json` veya `ceviri_ortak_en.json` içindedir.
- Test önce yazılır ve kırmızı görülür. Bütün testler: taban 705 geçti, 1 atlandı.
- Tam test, birbirinden bağımsız iki dosya grubu olarak aynı anda çalıştırılır (her biri `-n 3`).

## Review Focus

1. Puanı yarım bırakılmış satır: "Düşük", "OK" veya "Önemsiz" değil, "EKSİK" görünür (T2, T3).
2. Danışman matris hücresini değiştirir: mevcut bütün satırların seviyesi değişir (T2).
3. Risk satırındaki numara başka dosyada yok veya kayıt silinmiş: tarama dosya ve satırı söyler (T9).
4. Yalnız 27001 kuran firma: kişisel veri içeren riskte kişi etkisi istenir; 27701 varsa atıf istenir (T5).
5. 4.0 öncesi sütunlarla doldurulmuş müşteri formu: tarama çökmez, eski yapı uyarısı verir (T9).

## Görevler

### Task 1: Gerçek Excel'de formül denemesi
**Files:** Create `tests/excel_hesapla.ps1`, `tests/excel_yardim.py`; Test `tests/test_excel_yardim.py`
**Produces:** `excel_yardim.hesapla(dosya: Path, sayfa: str, satirlar: list[dict[str, object]]) -> list[dict[str, str]]` (başlık adıyla yazar, bütün satırın görünen metnini döndürür); `excel_gerekli` pytest işareti.
- [ ] Test: `=[A]{r}*[B]{r}` içeren geçici formda A=2, B=3 → `"6"`; Excel yoksa test atlanır, hata vermez
- [ ] Kırmızı → uygula → yeşil → commit
- Tek Excel oturumu dosya başına bir kez açılır; `RPC_E_CALL_REJECTED` en çok 5 kez yeniden denenir. Yalnız kendi açtığı Excel kapanır. Dosya geçici kopyadır.

### Task 2: Ortak seviye kuralı
**Files:** Create `_ortak/scripts/ys_risk.py`; Modify `_ortak/scripts/ys_xlsx.py`, `araclar/senkron.py`; Test `tests/test_risk.py`
**Produces:**
- `ys_risk.MATRIS: dict[int, tuple[str, ...]]`
- `seviye(olasilik: int | None, etkiler: list[int | None], yukselt: bool = False) -> str`
- `seviye_formulu(olasilik: str, etkiler: list[str], yukselt: str | None = None, zorunlu: dict[str, str] | None = None) -> str` (`zorunlu`: etki başlığı → doluluk koşulu)
- `kabul_formulu(seviye: str, etkiler: list[str]) -> str`, `gerekce_formulu(...) -> str`
- `matris_sayfasi(k: YSKayit, etki_tanimlari: dict[str, list[str]]) -> None` (sayfa adı `Seviye Tablosu`)
- `YSKayit.sayfa`: 255 karakteri aşan veya virgüllü liste `Listeler` sayfasındaki aralıktan okunur
- [ ] Test (Python): 25 hücre tasarım tablosuyla aynı; `seviye(5,[None,5]) == "EKSİK"`, `seviye(None,[None]) == ""`, `seviye(1,[5]) == "Orta"`, `seviye(2,[5]) == "Yüksek"`, `seviye(1,[2,4], yukselt=True) == "Orta"`; yükseltme "Yüksek"i aşmaz
- [ ] Test (Excel): 25 hücre ve eksik puan Python sonucuyla aynı; tabloda (2,2) `Orta` yapılınca satır `Orta` olur
- [ ] Test: 326 karakterlik liste `Listeler!$A$1:$A$n` aralığına bağlanır; İngilizce üretimde uzun liste hata vermez
- [ ] Kırmızı → uygula → yeşil → senkron → commit

### Task 3: Bugünkü hatalı sonuçlar
**Files:** Modify `kayitlar_{20000,45001,14001,27701}.py`; Test `tests/test_risk.py`
**Consumes:** T1 `hesapla`
- [ ] Test (Excel):
  - 20000-1: SLA 8, OLA 6, tedarikçi dolu, UC süresi boş → `EKSİK`; tedarikçi boşsa → `OK`
  - 45001 L: olasılık 1, şiddet 5 → `Orta`; Fine-Kinney: 0,2 × 0,5 × 40 → `Önemli`; şiddet 7 eski sonucunu korur
  - 45001 `YS-İG-LS-02`: yasal 3, diğerleri boş, olasılık 5 → `EKSİK`
  - 14001: skor boş, yükümlülük ve şikâyet "Hayır" → `EKSİK`; skor boş, şikâyet "Evet" → `Önemli`
- [ ] Test (metin): 27701 hukuki sebep listesinde `m.6/2` yok; m.6/3'ün a, b, c, ç, d, e, f, g bentleri var (kaynak: mevzuat.gov.tr, 6698 m.6)
- [ ] Kırmızı → uygula → yeşil → commit

### Task 4: Ortak çerçeve ve risk belirleme rehberi
**Files:** Create `_ortak/references/risk-cercevesi.md`, `skills/iso-<no>-dokuman-seti/references/risk-sorulari.md` (9 dosya); Modify `_ortak/scripts/maddeler.json`, 9 `dokuman-listesi.md` (27701'de `surum-*.md`), `araclar/senkron.py`; Test `tests/test_risk_rehberi.py`
**Produces:** `YS-PR-01` içeriği: seviye adları ve kabul yetkisi, roller, yeniden değerlendirme tetikleri, numara düzeni, atıf kuralı, yıllık onaylı kopya, beş belirleme adımı. Tek standartta yöntem bu belgede birleşir.
- [ ] Test: dört yeni yöntem belgesi (`YS-BG-PR-23`, `YS-KV-PR-22`, `YS-YZ-PR-17`, `YS-HY-PR-18`) doküman listesinde ve ilgili 6.1.2/6.1.3 (20000-1'de 6.1) maddelerinde geçer; 9 soru dosyası var ve her sorunun `Nereye bakılır` ve `Madde` alanı dolu; soru dosyasında hazır risk cümlesi yok (`R-` numarası veya puan geçmez)
- [ ] Kırmızı → uygula → yeşil → senkron → commit

### Task 5: 27001 formları ve yöntemi
**Files:** Modify `kayitlar_27001.py`, 27001 `references/{dokuman-listesi,icerik-rehberi}.md`, `assets/ceviri_en.json`; Test `tests/test_kayitlar.py`, `tests/test_risk.py`
**Produces:**
- `YS-BG-LS-01`: `VG No`, ana başlık, grup, üye sayısı, ayrıntılı liste yeri, süreç no, sahip, ortam, barındırma, G, B, E, kritiklik, sınıf, kişisel veri, dış erişim, tedarikçi, son karşılaştırma, risk görülmedi gerekçesi. "İlgili Riskler" ve "Saklama Süresi" kalkar.
- `YS-BG-FR-03`: baskıda 14 sütun (Risk No, Kaynak No, senaryo, G/B/E, sahip, olasılık, etki, seviye, karar, planlanan kontroller, termin, artık seviye, kabul makamı, onay); diğerleri baskı alanı dışında. Ayrı `Plan Onay Tarihi`, `Artık Kabul Tarihi`, `İlgili Risk No`, `Uyarı`. `Fırsatlar` ve `Risk Kartı` sayfaları.
- `YS-BG-LS-02`: `Kontrol Kaynağı` (Ek A / Diğer); `İlgili Risk No` birden çok numara alır. `YS-BG-FR-11` (Word kaynağı, `icerik-rehberi.md`) ve `YS-FR-04`: `Etkilediği Risk No`.
- [ ] Test (Excel): kabul seçilip kabul tarihi boşsa uyarı; artık etki 5, olasılık 1 → makam `Üst yönetim`; 27701 yok + kişisel veri "Evet" + kişi etkisi boş → `EKSİK`; 27701 var + `İlgili Risk No` boş → uyarı
- [ ] Test: baskı alanı 14 sütun, yatay A4, 1 sayfa eni; eşik "[DOLDURULACAK]" satırı yok
- [ ] Kırmızı → uygula → yeşil → commit

### Task 6: 27701 formları ve yöntemi
**Files:** Modify `kayitlar_27701.py`, 27701 `references/{surum-2025,surum-2019,kvkk-eslesme,icerik-rehberi}.md`, `assets/ceviri_en.json`; Test aynı dosyalar
**Produces:**
- `YS-KV-LS-01`: `İF No`, `Süreç No`, `VG No`, `Alıcı Grubu`, `Adına İşlenen Veri Sorumlusu`, `ED No`; zorunlu ve duruma bağlı sütun başlıkları iki ayrı renktedir. `VG No`, 27001 yoksa `Sistem / Ortam` metnini kabul eder.
- `YS-KV-FR-05`: T5 omurgası; `Kuruluşa Etki`, `Kişiye Etki`, `Kırılgan Grup`, `Seviye Gerekçesi`, `ED No`; artık puanlar da iki boyutlu; onayda `Reddedildi`.
- [ ] Test (Excel): olasılık 5, kişi 5, kuruluş boş → `EKSİK`; kuruluş 2, kişi 5, olasılık 1 → `Orta`; kırılgan + (1,1,1) → `Orta` ve gerekçe dolu; kırılgan + puansız satır → boş
- [ ] Kırmızı → uygula → yeşil → commit

### Task 7: 42001 formları ve yöntemi
**Files:** Modify `kayitlar_42001.py`, 42001 `references/{dokuman-listesi,icerik-rehberi}.md`, `assets/ceviri_en.json`; Test aynı dosyalar
**Produces:**
- `YS-YZ-LS-04`: `YZ No`, `Süreç No`, `İF No`, `VG No`, `ED No`.
- `YS-YZ-FR-03`: T5 omurgası; `Etki: Kuruluş`, `Etki: Birey/Grup`, `Etki: Toplum`; "kişilere etki yalnız FR-04'e yazılır" notu kalkar.
- `YS-YZ-FR-04`: `ED No`, `Fayda`; öncelik ortak tablodan. Kırılgan grup veya geri çevrilemez zarar (şiddet ≥ 4) seviyeyi toplam **bir** basamak yükseltir (geri çevrilemezlik kuralı danışman onayıyla). Kitle büyüklüğü açıklayıcı alandır, formüle girmez; bu başlık notunda yazar.
- [ ] Test (Excel): şiddet 5, olasılık 1, geri çevrilemez → `Yüksek`; şiddet 5, olasılık 1, geri çevrilebilir → `Orta`; kırılgan + 1×1 → `Orta`; toplum etkisi boş → `EKSİK`
- [ ] Kırmızı → uygula → yeşil → commit

### Task 8: Üç formun örneği → DUR
**Files:** `docs/superpowers/specs/2026-12-24-surec-temelli-ornekler/risk/` (altı Excel, üç yöntem belgesi)
- [ ] Kurgusal firmayla (Çınaraltı) doldur: beş belirleme adımı uygulanır, her riskte firmaya özgü kaynak, olay ve sonuç bulunur
- [ ] Gerçek Excel'de hata hücresi 0; A4 sayfa görüntüleri gözle incelenir; tam test
- [ ] Commit → **danışman incelemesi. T9 ve sonrası bu onaydan sonra başlar.**

### Task 8a: Kabul makamı, geri çevrilemez zarar ve YZ bileşenleri (K9, K12)
**Files:** `ys_risk.py`, `kayitlar_{27701,42001}.py`, `envanter_senkron.py`, `risk-cercevesi.md`, 42001 rehberleri, `maddeler.json`, çeviriler; Test `tests/test_risk.py`
- [x] Test (Excel): makam standarda göre; geri çevrilemez zarar bir basamak, cevap boşsa `EKSİK`; asgari bileşen uyarısı; ortak bileşen iki sistemde sayılır; büyük ölçekte tek ayrı dosya; senkron bileşeni korur

### Task 8b: Ayrı etki değerlendirmeleri (K10)
**Files:** `kayitlar_27701.py` `dpia`, `kayitlar_42001.py` `etki`, `zincir`; `maddeler.json`, rehberler, çeviriler; Test `tests/test_risk.py`
- [x] Test (Excel): her zarar ayrı satır ve seviye alır; 42001 B.5.3'ün yedi başlığı formda tek tek vardır; ön değerlendirme her faaliyet için sonuç tutar

### Task 8c: Dil kuralı ve kural 27 (K11)
**Files:** Create `_ortak/references/yazim-dili.md`; Modify `senkron.py`, `tutarlilik_tarama.py`, 9 setin form metinleri ve çevirileri; Test `tests/test_tarama.py`
- [x] Test: kalıp ifade yakalanır; olağan teknik cümle yanlış alarm vermez

### Task 8d: Örneklerin güncellenmesi
**Files:** `docs/superpowers/specs/2026-12-24-surec-temelli-ornekler/risk/`
- [x] Üç sistemin bileşenleri, YZ içeren iki işleme faaliyetinin `ED-KV` kayıtları, yeni numaralar; hata hücresi 0

### Task 8e: Araştırma ekibinin eleştirel incelemesi
- [x] Sonnet (baş denetçi) ve Qwen (formu ilk kez dolduran süreç sahibi) sırayla inceler, birbirine itiraz eder; her bulgu metin ve dosyayla sınanır, karar kayıt defterine yazılır

### Task 9: Bağ, kapsama ve özgüllük denetimi
**Files:** Modify `_ortak/scripts/tutarlilik_tarama.py`; Test `tests/test_tarama.py`
**Produces:** `kayit_numaralari(kok) -> dict[str, tuple[str, int]]`; kural 23 `Kirik kayit numarasi` (bloker), 24 `Riske baglanmayan kayit` (uyarı), 25 `Firmaya ozgu olmayan risk` (uyarı), 26 `Eski risk formu yapisi` (uyarı)
- [x] Test: olmayan `VG-99` → bloker, dosya ve satır yazılı; `VG-01, İF-01` ikisi de çözülür; aynı numara iki kez tanımlıysa bloker; riski ve gerekçesi olmayan varlık → 24; "Fidye yazılımı – veri kaybı" → 25, firmaya özgü cümle → bulgu yok; 3.2 sütunlu dosya → yalnız 26
- [x] Kural 25: senaryoda kaynak numarasının kayıt adı, profildeki ürün, sistem, yer veya süreç adı geçmiyorsa uyarır
- [x] Kırmızı → uygula → yeşil → senkron → commit

### Task 10: Risk adayları ve teyit
**Files:** Create `_ortak/scripts/risk_aday.py`, `risk_adaylari.ornek.json`; Modify `kapi.py`, `araclar/senkron.py`, 9 `SKILL.md` ve `gorusme-rehberi.md`; Test `tests/test_risk_aday.py`
**Produces:** `aday_dogrula(liste) -> list[str]`; `teyit_listesi(proje_koku, sahip_rol) -> Path` (kodsuz Excel: aday, kaynak, `Var / Yok / Farklı`, not); alanlar `standart, kaynak_no, senaryo, dayanak{tur,url,tarih}, durum, teyit_rol, teyit_tarihi`
- [x] Test: sektör dayanağında bağlantı veya tarih yoksa hata; `teyit_rol` kişi adıysa ret; teyitsiz aday forma geçtiyse K3 uyarır; "Yok" denen adayın gerekçesi boşsa hata; dosyası olmayan eski proje yalnız uyarı alır
- [x] Süreç sahibine en çok 15 aday tek seferde sorulur; fazlası süreçlere bölünür
- [x] Kırmızı → uygula → yeşil → senkron → commit

### Task 11: 22301 ve 20000-1
**Files:** Modify `kayitlar_{22301,20000}.py`, ilgili `references`, `ceviri_en.json`; Test `tests/test_kayitlar.py`, `tests/test_risk.py`
**Produces:** `YS-İS-FR-02` `FA No`, `Süreç No`; `YS-İS-FR-03` T5 omurgası ve artık puanlar; `YS-HY-LS-01` `HZ No`; `YS-HY-LS-03` `Tanım`; yeni `YS-HY-FR-16` ve üreteç anahtarı `risk`
- [x] Test (Excel): iki formda etki 5 × olasılık 1 → `Orta`; eksik puan → `EKSİK`; RTO ≥ MTPD uyarısı korunur
- [x] Kırmızı → uygula → yeşil → commit

### Task 12: 14001, 45001, 9001, 10002 ve entegre
**Files:** Modify ilgili `kayitlar_*.py`, `references`, `iso-entegre-yonetim-sistemi/{SKILL.md,references}`, `YS-MM-LS-01` şikâyet kaydı; Test `tests/test_kayitlar.py`
**Produces:** dört formda `Süreç No`; 9001 ve 10002'de `Yöntem` sayfası; 45001 ve 14001 seviyelerinin kabul yetkisi karşılığı; şikâyette `Etkilediği Risk No`
- [x] Test: 45001 Fine-Kinney ve L seçimleri çalışır; 14001 filtre yöntemi değişmez; 9001'de risk ve fırsat ayrı sayfadır; entegre rehber her standart için ayrı form ve ayrı yöntem der
- [x] Kırmızı → uygula → yeşil → commit

### Task 13: Pilotun genişletilmesi → DUR
**Files:** `docs/superpowers/specs/2026-12-24-surec-temelli-ornekler/pilot/**`; Test `tests/test_pilot.py`
- [x] Kurgusal firmaya 27701 ve 42001 eklenir; set, İngilizce seçki, madde matrisi ve sunum yeniden üretilir
- [x] K1–K4 geçer, tarama bloker 0; bağımsız denetim yeni set üzerinde yinelenir (eski denetim sonucu taşınmaz) — **sekizinci denetim, 25.12.2026: K1–K4 geçti, bloker 0; açık yüksek bulgu yok, 18 orta ve 3 düşük bulgu danışman kararında**
  - Ek (25.12.2026): orta ve düşük bulgular danışman onayıyla kapatıldı, bağımsız okuma üç kez yinelendi, K1–K4 yeniden geçti. Açık: 0 yüksek, 3 orta (6-9, 6-10, 11-12).
- [x] Form ve belge görüntüleri incelenir; tam test
- [x] Commit → **danışman incelemesi bekleniyor**

### Task 14: Sürüm hazırlığı → DUR
**Files:** `DEGISIKLIKLER.md`, `README.md`, 11 `SKILL.md`, `MOTOR_SURUM`
- [x] Eski sütun → yeni sütun tablosu ve eski sette gözden geçirilecek satırlar (eksik puan, etki 5) yazılır; doldurulmuş müşteri formu kendiliğinden dönüştürülmez
- [x] `dogrula.py`, tam test, bütün üreteçler iki dilde; commit
  - Ek (25.12.2026): 3.2.0 çıktısıyla karşılaştırma üç hata buldu ve düzeltildi. Kural 26 gerçek 3.x formunu tanımıyordu (başlık 1. satırdaydı). Mikro ölçekte İngilizce bildirge üretilemiyordu. Mikro listede varlık envanteri risk formuna birleşiyordu.
- [x] Bu planın ve önceki planın bütün `Ruling:` ve ertelenen küçük maddeleri danışmana listelenir
- [ ] **Push, PR, etiket, 4.0.0 yayını ve kurulum için ayrıca onay istenir**
