# Mevcut Belgelerin Revizyonu

## İçindekiler

1. Karar ve yöntem
2. Komut sırası
3. Değişiklik dosyası
4. Çıktılar ve elle yapılacak işler
5. Hüküm izi ve denetçi
6. Kodlar ve birleştirme

Firma elindeki belgeleri verdiğinde bu yöntem uygulanır. Amaç, firmanın işe yarayan belgesini korumak ve yalnız gereken yeri değiştirmektir. Belgelerin taranması ve karar verilmesi `on-analiz.md` §7'dedir; burası karardan sonrasını anlatır.

**Değişmeyen kurallar**

- Firmanın özgün dosyası değiştirilmez, taşınmaz, silinmez. Bütün çıktılar proje klasörüne yazılır.
- Kullanıcı revizyon planını onaylamadan belge üretilmez. Onay tarihini yalnız kullanıcı onay verince yaz.
- Dayanağı olmayan değişiklik yapılmaz. "Daha iyi yazılabilir" neden değildir.
- Firma belgesini başka bir sağlayıcının modeline veya dış hizmete göndermeden önce kullanıcıdan izin al.

## 1. Karar ve yöntem

| Karar | Yöntem | Ne olur |
|---|---|---|
| Koru | `koru` | Dosya olduğu gibi sete girer. Kodu değişecekse `.docx` belge `yerinde`, ötekiler `yeniden` olur |
| Revize et, `.docx`, en çok 10 değişiklik | `yerinde` | Firmanın kendi dosyasında yalnız ilgili paragraf ve satırlar değişir |
| Revize et, 10'dan çok değişiklik, PDF veya `.doc` | `yeniden` | Belge yeni biçimde yazılır, eski kuralları hüküm iziyle izlenir |
| Birleştir | `yeniden` | Birden çok belge tek hedefte toplanır |
| İptal önerisi | `iptal` | Belge sete girmez, planda ayrı sayfada listelenir |

- Yöntemi program önerir. Kullanıcı başka yöntem isterse `mevcut_belgeler.json` kaydındaki `yontem` alanına yaz ve §2'nin 2. adımını yeniden çalıştır.
- Excel listeleri (`.xlsx`, `.xlsm`) bu sürümde korunur; içinde değişiklik gerekiyorsa elle yapılır. Otomatik aktarım 4.6.1'dedir.
- Okunamayan belge için kullanıcıdan okunabilir kopya iste; içeriğini tahmin etme.
- `yeniden` yönteminde `hedef` zorunludur: yeni belgenin üretim kodu (ör. `YS-PR-04`).

## 2. Komut sırası

`P` proje klasörü, `K` firmanın eski belgelerinin klasörü.

1. `python scripts/revizyon.py plan --proje P` → `Revizyon Planı.xlsx`. Tabloyu kullanıcıya göster; "Engel" sütununu birlikte çözün.
2. `python scripts/revizyon.py plan --proje P --uygula --kaynak K` → yöntem, hedef ve dosya özetleri kayda geçer. `UYARI` satırlarını (antette yanlış kod, kabul edilmemiş izlenen değişiklik) onaydan önce kullanıcıya sor.
3. Kullanıcı onay verince `proje_profili.json` içinde `onaylar.plan` ve `onaylar.revizyon` alanlarına o günün tarihini yaz (`YYYY-AA-GG`), sonra K2'yi çalıştır.
4. `yerinde` belgeler için değişiklik dosyalarını yaz (§3), sonra `python scripts/revizyon.py uygula --proje P --kaynak K`. Tek belge için `--belge PR-04`.
5. `yeniden` belgeler için `python scripts/revizyon.py iz --proje P --kaynak K --belge YS-PR-04` → hüküm listesi (§5). Yeni belgeyi bu listeye bakarak yaz.
6. Ayrı denetçi listeyi doldursun; `… iz … --dogrula` hatasız olunca K3'ü çalıştır ve seti üret.
7. `python scripts/revizyon.py birlestir --proje P --kaynak K --set S --cikti C` → son set (`S` üretilen set, `C` boş klasör). Sonra K4.

Çıkış kodları: 0 tamam, 1 kullanım hatası, 2 ret. Ret iletisi ne yapılacağını söyler; kaydı elle değiştirip kapıyı geçmeye çalışma. Onaydan sonra dosya, karar, yöntem, hedef veya kod değişirse 2. adıma dön; onay düşer ve yeniden istenir.

## 3. Değişiklik dosyası

Her `yerinde` belge için `00_HAFIZA/revizyon/<sıra>-<kod>.json`:

```json
{
  "yol": "Prosedürler/PR-04 Satın Alma.docx",
  "kod": "PR-04",
  "revizyon": "02",
  "yeni_revizyon": "03",
  "aciklama": "Tedarikçi değerlendirme ölçütü eklendi.",
  "degisiklikler": [
    {
      "no": 1,
      "islem": "degistir",
      "bolum": "5.2 Değerlendirme",
      "eski": "Tedarikçiler yılda bir değerlendirilir.",
      "yeni": "Tedarikçiler yılda bir kalite, teslim süresi ve fiyat ölçütleriyle değerlendirilir; 60 puanın altında kalan tedarikçiden alım yapılmaz.",
      "neden": "iso-9001:8.4.1",
      "dayanak": "S-031 cevabı: firma 60 puan sınırını kullanıyor"
    }
  ]
}
```

| Alan | Kural |
|---|---|
| `islem` | `degistir`, `ekle` veya `sil` |
| `eski` | Paragrafın tamamı, belgedeki gibi. `ekle` işleminde yeni paragrafın ardına geleceği paragraf |
| `yeni` | Paragrafın yeni hâli. Tablo satırında `eski` ve `yeni`, hücre metinlerinin listesidir |
| `bolum` | Başlık metni. Aynı paragraf belgede birden çok yerde geçiyorsa zorunlu |
| `neden` | `iso-9001:8.4.1` (projedeki standardın maddesi), `mevzuat: 6331 sayılı Kanun madde 10`, `firma: S-031 cevabı` veya belgenin kodu değişiyorsa `kod` |
| `dayanak` | Nedeni kanıtlayan yer: GAP satırı, soru cevabı, mevzuat maddesi. "Öneri", "iyi uygulama" reddedilir |
| `yeni_revizyon` | Firmanın düzenine göre. Boşsa program artırır (`02`→`03`, `B`→`C`); anlayamazsa kullanıcıya sor |

Bir değişiklik bile hatalıysa o belge hiç üretilmez; öteki belgeler üretilir. Yeni metinde kişi adı, `[DOLDURULACAK]` ve `???` bulunamaz; kişi yerine unvan yaz.

**İyi ve kötü değişiklik**

| Durum | İyi | Kötü |
|---|---|---|
| Standart şartı eksik | Eksik ölçütü ilgili paragrafa ekle, maddeyi neden olarak yaz | Bütün bölümü kendi üslubunla yeniden yaz |
| Süre belgelerde çelişiyor | Kullanıcıya sor, cevabı dayanak yaz | Sana doğru görünen süreyi seç |
| Cümle uzun ama doğru | Dokunma | "Daha akıcı" diye değiştir |
| Sorumlu kişinin adı yazılı | Adı unvanla değiştir, nedeni `firma: …` | Yeni kişinin adını yaz |

## 4. Çıktılar ve elle yapılacak işler

- İzli kopya: `07_Denetim_Hazirlik/Izli_Kopyalar/`. Metin değişiklikleri Word'de tek tek kabul veya reddedilebilir.
- Temiz kopya: `00_HAFIZA/revizyon/temiz/`. Son sete bu girer.
- İki kopyada da revizyon numarası yenilenir; eski onaylayanların adı, imza ve yürürlük tarihi boşaltılır, unvan kalır. Bu alanlar izli kopyada değişiklik olarak **görünmez**; kullanıcıya söyle. Revizyon geçmişindeki eski satırlar kalır.
- Programın güvenle değiştiremediği yerler `00_HAFIZA/revizyon/elle.json` dosyasına yazılır: resim imza, metin kutusu, alan kodu, bulunamayan onay alanı, kalmış olabilecek kişi adı.
- Elle işi olan belge son sete girmez. İş temiz kopyada yapılıp kontrol edilince o belgenin `elle.json` kaydındaki satırı sil. Satır silinmiş ama temiz kopya hiç değişmemişse `birlestir` bunu `ELLE` olarak bildirir.
- Kişi adı denetimi yaygın ön adlara bakar; listede olmayan adı kaçırabilir. Temiz kopyayı okurken ad ara.

## 5. Hüküm izi ve denetçi

Hüküm izi, eski belgedeki süre, tutar, yetki, istisna ve yasakların yeni belgede nereye gittiğini gösterir: `00_HAFIZA/revizyon/iz-<hedef>.json`. Her satırda:

- `yeni_yer`: hükmün yeni belgedeki bölüm başlığı, **ya da** `cikarma_nedeni`: neden çıkarıldığı (tek sözcük yetmez). İkisinden yalnız biri dolar.
- `denetci`: `uygun`, `kayıp` veya `değişmiş`. `denetci_notu`: kanıt cümlesi. Süre veya tutar bilerek değiştiyse neden.
- Satır silme, satırı değiştirme. PDF ve `.doc` belgelerde hükümleri elle çıkar, bitince kaynağın `elle_tamam` alanını `true` yap.

Denetçinin saydığı dayanaksız ekler çıkarılır veya kullanıcıya sorulup dayanağı yazılır. Program bunları göremez.

`kayıp` ve `değişmiş` satırlar açık iştir: yeni belge düzeltilir, denetçi yeniden bakar. Program listenin tamlığını sınar, anlamı sınamaz; bu yüzden denetçi yeni belgeyi yazan bağlam olamaz. Ayrı ajan veya oturum açılamıyorsa kullanıcıya söyle ve karşılaştırmayı ondan iste. Denetçiye verilecek metin:

```text
Yeni belgeyi sen yazmadın; işin eski kuralların kaybolup kaybolmadığını bulmak.
Hüküm izi dosyasındaki her satır için eski hükmü ve "yeni_yer" bölümünü oku.
Aynı süre, tutar, yetkili, koşul ve istisna yeni bölümde varsa "uygun" yaz.
Yoksa "kayıp", farklıysa "değişmiş" yaz. Emin değilsen alanı boş bırak ve nedenini nota yaz.
"denetci_notu" alanına yeni belgeden kanıt cümlesini kopyala.
"cikarma_nedeni" dolu satırda nedenin gerçek bir dayanağı var mı bak.
Sonra yeni belgeyi baştan oku: eski belgelerde ve verilen kullanıcı cevaplarında dayanağı olmayan
süre, sayı, sorumlu, görev ve belge adı varsa cevabında tek tek say (dosyaya yazma).
Belgeyi düzeltme, satır silme, genel "kayıp yok" cümlesi yazma.
```

## 6. Kodlar ve birleştirme

- Firma kendi kodlarını kullanmaya devam eder. Yeni belgeler `YS-` koduyla üretilir; `birlestir` bunları profildeki `dokumanlar[].firma_kodu` değerine çevirir. Alan boşsa `YS-` kodu kalır.
- `birlestir`, hüküm izini firmanın özgün dosyasıyla yeniden karşılaştırır; eksik satır varsa set üretilmez. İz hiç yoksa bunu `ELLE` satırıyla bildirir: iz hazırlanmadan seti teslim etme.
- Yeni kod yalnız `mevcut_belgeler.json` kaydındaki `yeni_kod` alanına yazılır. Kod seçerken firmanın düzenine uy ve kullanıcıya sor. İki belgeye aynı kod verilemez; birleştirilen belgelerin hepsine aynı `yeni_kod` yazılır.
- `Kod Geçiş Tablosu.xlsx` eski ve yeni kodları, `Gözden Geçirilecekler.xlsx` programın düzeltemediği atıfları listeler (resim ve PDF içindeki kod, bölüm numaralı atıf). İkisini de kullanıcıya göster.
- Komut `EKSİK` yazıyorsa set tamam değildir. Eksikleri kullanıcıya say; seti tamamlanmış gibi sunma.
