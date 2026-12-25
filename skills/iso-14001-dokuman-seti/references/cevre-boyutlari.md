# Çevre Boyutları ve Önemlilik Değerlendirmesi (Madde 6.1.2)

## İçindekiler

- 1. Ne kayda girer — kapsam kuralı
- 2. Yaşam döngüsü bakış açısı
- 3. Sekiz boyut kategorisi ve tipik örnekler
- 4. Yöntem seçimi: `puanlama` veya `filtre`
- 5. Önemlilik kuralları (iki yöntemde ortak)
- 6. Önemli boyuttan sonraki zincir
- 7. Ekip, güncelleme tetikleyicileri ve kanıt
- 8. Sık yapılan hatalar

`YS-ÇY-LS-01` (`kayitlar_14001.py boyut`) ve `YS-ÇY-PR-03` bu dosyaya göre yazılır.
Mevcut yöntemi olan kuruluşta o yöntem korunur; yeni kurulumda `--yontem` K1'de sorulur.

---

## 1. Ne kayda girer — kapsam kuralı

- Kapsamdaki **tüm** faaliyet, ürün ve hizmetler (destek süreçleri dahil: yemekhane,
  idari ofis, araç filosu, bakım atölyesi, depolama, laboratuvar).
- **Kontrol edilebilen** (doğrudan) ve **etkilenebilen** (tedarikçi, taşeron, müşteri
  kullanımı, ömür sonu) boyutlar ayrı satırlarda.
- Üç işletme koşulu: **normal**, **anormal** (devreye alma, duruş, bakım, temizlik,
  arıza) ve **acil durum** (yangın, döküntü, sızıntı, sel). Geçmişte yaşanmış acil
  durumlar özellikle eklenir (Ek A.6.1.2).
- Mevcut **ve geçmiş** faaliyetler (ör. eski tank sahası kaynaklı toprak kirliliği),
  planlanan yeni gelişmeler ve değişen faaliyetler.
- Gruplama serbesttir: ortak karakteristiği olan ürün/faaliyetler tek satırda
  değerlendirilebilir; her parça veya malzeme için ayrı satır gerekmez.

## 2. Yaşam döngüsü bakış açısı

Ayrıntılı LCA gerekmez; kuruluşun **kontrol edebildiği veya etkileyebildiği**
aşamalar düşünülür. `Yaşam Döngüsü Aşaması` sütunu açılır listedir:

| Aşama | Kuruluşun tipik etki aracı | Bağlandığı süreç |
|---|---|---|
| Hammadde temini | Satın alma şartnamesi, tedarikçi seçimi | YS-ÇY-PR-10 |
| Tasarım ve geliştirme | Malzeme seçimi, ambalaj azaltma, enerji verimli tasarım | YS-ÇY-PR-07 (8.1 a) |
| Üretim / hizmet sunumu | Doğrudan operasyonel kontrol | YS-ÇY-PR-07, talimatlar |
| Depolama | Sızdırmaz alan, uyumluluk | YS-ÇY-PR-09 |
| Taşıma / teslimat | Lojistik firması seçimi, rota, tehlikeli madde sevkiyatı | YS-ÇY-PR-10 |
| Kullanım | Kullanım kılavuzu, müşteri bilgilendirme (8.1 d) | YS-ÇY-PR-07 |
| Ömür sonu işlem | Geri alma, ambalaj atığı yükümlülüğü | YS-ÇY-PR-08 |
| Nihai bertaraf | Bilgi sağlama, lisanslı bertaraf | YS-ÇY-PR-08 |

Hizmet kuruluşlarında (yazılım, danışmanlık, lojistik) "ürün" hizmettir: veri merkezi
enerjisi, servis araç filosu, sahada müşteri tesisinde üretilen atık gibi boyutlar
yazılır. **Ofis faaliyeti olan kuruluş için "önemli boyut yok" sonucu ancak puan/filtre
kayıtlarıyla gerekçelenirse kabul edilir.**

## 3. Sekiz boyut kategorisi ve tipik örnekler

Ek A.6.1.2 a–h kategorileri `Boyut Kategorisi` açılır listesidir:

| Kategori | Tipik boyut | Tipik çevresel etki |
|---|---|---|
| Havaya emisyon | Baca gazı, toz, uçucu organik bileşik, egzoz, soğutucu gaz kaçağı | Hava kalitesi, iklim değişikliği, ozon tabakası |
| Suya deşarj | Proses atıksuyu, evsel atıksu, yağmur suyu ile taşınan kirletici | Su kirliliği, ekosistem |
| Toprağa salım | Döküntü, sızıntı, yer altı tankı | Toprak ve yer altı suyu kirliliği |
| Hammadde ve doğal kaynak | Kâğıt, metal, plastik, kuyu suyu | Kaynak tükenmesi |
| Enerji kullanımı | Elektrik, doğal gaz, akaryakıt | Sera gazı, kaynak tükenmesi |
| Enerji salımı | Isı, gürültü, titreşim, ışık | Komşu rahatsızlığı, yaban hayatı |
| Atık ve yan ürün | Tehlikeli / tehlikesiz atık, ambalaj atığı, atık yağ | Bertaraf yükü, kirlilik |
| Alan kullanımı ve biyoçeşitlilik | Tesis genişlemesi, depolama sahası, ağaç kesimi | Habitat kaybı |

`Etki Yönü` **Olumlu** olabilir (ör. geri kazanılan atık, güneş enerjisi santrali,
ağaçlandırma) — olumlu önemli boyutlar fırsat olarak `YS-ÇY-LS-02`'ye taşınır.

## 4. Yöntem seçimi: `puanlama` veya `filtre`

### `puanlama` (varsayılan)

`Skor = Şiddet (1–5) × Olasılık / Sıklık (1–5) × Kapsam (1–3)` → 1–75; **eşik ≥ 24**.
Skala tanımları `YS-ÇY-LS-01` "Yöntem" sayfasındadır. Ek kriter sütunları:
`Uygunluk Yükümlülüğü Var mı?`, `Yükümlülük Uygunluğu`, `İlgili Taraf Şikâyeti / Endişesi`.

Uygun olduğu durum: çok satırlı (> 40 boyut) üretim tesisi, eğilim izlemek ve
yıllar arası karşılaştırma yapmak isteyen kuruluş.

### `filtre` (nitel karar ağacı)

Beş soru: S1 yasal sınır/izin şartı, S2 ilgili taraf şikâyeti, S3 geri dönüşümsüz
etki/tehlikeli madde, S4 kritik kaynak tüketimi (kuruluş toplamının ilk %80'i),
S5 acil durumda tesis dışına taşan etki. **Herhangi biri "Evet" ise önemli.**

Uygun olduğu durum: mikro/KOBİ hizmet kuruluşu, az sayıda (< 30) boyut, puan
skalasının "sayı uydurma" algısı yaratacağı durumlar.

Her iki yöntemde `Önemli mi?` sütunu **formüldür**; elle yazılmaz, değiştirilmez.
Yöntem `YS-ÇY-PR-03`'te sayısal eşik ve skala tanımlarıyla birebir yazılır;
`YS-ÇY-LS-01` ile prosedür arasında eşik farkı bloker sayılır (denetimde tutarsızlık).

## 5. Önemlilik kuralları (iki yöntemde ortak)

Ek A.6.1.2'den türetilen kurallar, formüllere işlenmiştir:

1. **Çevresel kriterler birincil ve asgari kriterdir.** Şiddet, sıklık ve kapsam
   (veya S3–S5) çevresel etkiye dayanır.
2. **Diğer kriterler yalnız yükseltir.** Yasal şart, ilgili taraf şikâyeti gibi
   kurumsal kriterler önemsiz bir boyutu önemliye çıkarabilir; çevresel açıdan önemli
   bir boyutu önemsiz yapmak için kullanılamaz.
3. **Yasal şartı olan ve uygunluğu "Uygun" olmayan boyut önemlidir** (puanlama).
   Yasal şartı olup uygunluğu sağlanmış boyut puanına göre değerlendirilir ama
   operasyonel kontrolü (8.1) yine zorunludur.
4. **Acil durum koşulunda şiddeti ≥ 4 olan boyut önemlidir** (puanlama); filtrede S5.
5. Önemsiz çıkan boyut kayıttan silinmez; yılda bir yeniden değerlendirilir.

## 6. Önemli boyuttan sonraki zincir

Her önemli boyut için tabloda şu sütunlar dolu olmalıdır — bağımsız denetçi bu
zinciri izler:

`Önemli boyut` → `İlgili Uygunluk Yükümlülüğü` (YS-ÇY-LS-04 satırı) → `Operasyonel
Kontrol (Doküman Kodu)` (prosedür/talimat, 8.1) → `İzleme Parametresi` (YS-ÇY-PN-03 /
YS-ÇY-LS-06 / YS-ÇY-LS-07, 9.1.1) → gerekiyorsa `Çevre Amacı No` (YS-FR-06, 6.2) →
acil durum ise senaryo (YS-ÇY-LS-09, 8.2) → yetkinlik/farkındalık (YS-FR-01, 7.2–7.3).

Her önemli boyut için ayrı çevre amacı zorunlu değildir (Ek A.6.2); ancak amaç
belirlemede yüksek öncelik verildiği YGG veya amaç kaydında görünür olmalıdır.
Önemli boyutlar ilgili birimlere duyurulur (6.1.2) — `YS-PR-04`'te kanalı yaz.

## 7. Ekip, güncelleme tetikleyicileri ve kanıt

- **Ekip (rol):** çevre sorumlusu/çevre görevlisi, ilgili bölüm sorumlusu, bakım,
  satın alma ve sahadaki bir operatör (farkındalık ve gerçekçilik için). Kişi adı
  değil, unvan yazılır.
- **Gözden geçirme:** yılda en az bir kez (YGG öncesi) **ve** şu tetikleyicilerde 30
  gün içinde: yeni ürün/proses/hammadde/kimyasal, tesis veya yerleşim değişikliği,
  yeni tedarikçi veya dış kaynak, mevzuat veya izin değişikliği, çevre olayı ya da
  ramak kala, ilgili taraf şikâyeti, iç/dış tetkik bulgusu.
- **Kanıt:** tablo revizyon geçmişi (`YS-FR-05`), ekip toplantı tutanağı, önemli
  boyutların duyuru kaydı.

## 8. Sık yapılan hatalar

| Hata | Sonuç | Önlem |
|---|---|---|
| Yalnız "normal" koşul | 6.1.2 b bulgusu | `İşletme Koşulu` sütununda her süreç için en az bir anormal/acil satırı düşün |
| Yaşam döngüsü sütunu boş veya hep "Üretim" | 6.1.2 / 8.1 bulgusu | Satın alma, taşıma, kullanım, ömür sonu satırları ekle |
| "Önemli" kararı elle yazılmış | Kriterden izlenemez | Formül sütununa dokunma |
| Önemli boyut var, operasyonel kontrol kodu yok | 8.1 bulgusu | Zincir sütunlarını doldur |
| Kapsam dışı bırakılan arıtma/atık sahası | Ek A.4.3 ret | Kapsamı daraltma; boyutu tabloya al |
| Atık "boyut", "etki" diye karıştırılmış | Yanlış değerlendirme | Boyut = neden (atık oluşumu), etki = sonuç (toprak kirliliği) |
