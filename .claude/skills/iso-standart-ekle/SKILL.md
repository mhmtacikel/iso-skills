---
name: iso-standart-ekle
description: "iso-skills deposuna yeni bir ISO standardı ekler: madde listesini ve mevzuatı onaya çıkarır, standart paketini ve iso-<numara>-dokuman-seti skill'ini yazdırır, denetler ve dener. Geliştirici bu depoda \"yeni standart ekle\", \"ISO 50001 ekle\", \"ISO 37001 seti yaz\", \"standart paketi hazırla\" dediğinde kullan. Bir firma için doküman üretirken kullanma; onun için ilgili iso-*-dokuman-seti skill'i vardır."
---

# Yeni Standart Ekleme

Yalnız bu depoda çalışan geliştirici aracıdır; kurulumla dağıtılmaz. Örnek alınacak bitmiş iş ISO 50001'dir.

**Değişmez kural:** Madde listesi, zorunlu bilgiler ve mevzuat özeti kullanıcı onayı olmadan içeriğe dönüşmez. Üreten kendi işini denetlemez.

## Standart metni

- Metni kullanıcı verir. Yalnız Claude okur; başka modele, başka servise ve depoya gitmez. Yolu rapora, commit'e veya dosyaya yazılmaz.
- Düz metne çevrilmiş hâli geçici klasörde durur, iş bitince silinir.
- Sete cümle çevirisi veya alıntı girmez. Gerek, kendi sözümüzle yazılır.
- Metin yoksa çalışma başlamaz; madde listesi bellekten veya internetteki özetlerden yazılmaz.
- Taranmış PDF'te metin seçilmiyorsa bunu söyle ve kullanıcıdan seçilebilir kopya iste.

## Aşamalar

| Aşama | İş | Çıktı | Kim |
|---|---|---|---|
| S1 | Maddeler, başlıklar, gerekler | `standartlar/<kod>.json` | Claude |
| S2 | Zorunlu belge ve kayıtlar, terimler, belge kodları | aynı dosya | Claude |
| Onay | Liste kullanıcıya sunulur | `standartlar/<kod>.onay.json` | Kullanıcı |
| S3 | Mevzuat ve yöntem önerileri | `standartlar/<kod>-alan.md` | Claude |
| Onay | Özet kullanıcıya sunulur | özetin başında onay satırı | Kullanıcı |
| S4 | Paket ve skill | aşağıda | Lider ve ajanlar |
| S5 | Kurgusal firmayla uçtan uca deneme, bağımsız inceleme | deneme kaydı | Lider, başka model |

### S1–S2: liste ve onay

1. `standartlar/iso-50001.json` biçiminde listeyi yaz: `maddeler`, `zorunlular`, `terimler`. "Standart istiyor" ile "biz öneriyoruz" ayrı yazılır.
2. Standardın yeni baskısı veya değişikliği var mı, ISO sitesinden bak. Bakamadıysan kullanıcıya söyle.
3. Onay dosyasını üret ve kullanıcıya ver:

```bash
py -3.13 .claude/skills/iso-standart-ekle/scripts/madde_onay.py yaz  <liste.json> "<Madde Onayı.xlsx>"
py -3.13 .claude/skills/iso-standart-ekle/scripts/madde_onay.py oku  <liste.json> "<Madde Onayı.xlsx>"
py -3.13 .claude/skills/iso-standart-ekle/scripts/madde_onay.py durum <liste.json>
```

Kullanıcı onayı sohbette verdiyse `oku` yerine `sohbet` kullan; karar hücresini onun yerine doldurma. Liste sonradan değişirse `durum` onayın düştüğünü söyler ve yeniden onay gerekir.

### S3: alan özeti

- Mevzuat yalnız resmî kaynaktan okunur (mevzuat.gov.tr, Resmî Gazete, kurum sitesi). Her satırda madde numarası ve tarih bulunur. Okunamayan hüküm "ayrıca okunacak" diye ayrılır.
- Yöntem önerileri gerekçesiyle sunulur: risk yöntemi, öncelik ölçütü, hesap biçimi. Başka setlerle karşılaştırma yapıyorsan o setin dosyasını aç ve doğrula.

### S4: paket ve skill

Sıra önemlidir; kodlar kesinleşmeden başka parça yazılmaz.

1. `references/dokuman-listesi.md`: bütün kodlar, kademeler, bayraklar.
2. `_ortak/scripts/standartlar/<kod>.json`: motorun okuduğu paket. Biçimi `_ortak/scripts/standart_paketi.py` denetler. Soru numaraları boş bir aralıktan seçilir. Motor koduna standart adı yazılmaz; paket yetmiyorsa önce paket biçimi genişletilir.
3. `references/`: `mevzuat-kesisimi.md`, `madde-4-10.md`, `gorusme-rehberi.md`, `risk-sorulari.md`, `icerik-rehberi.md`, `denetim-oz-kontrol.md` ve standardın yöntem rehberi.
4. `assets/surec_kutuphanesi.json`: her madde en az bir süreçte geçer; KPI hedefleri gerçekçi sayıdır.
5. `scripts/kayitlar_<numara>.py` ve testi: formüller boş satırda boş kalır, hata değeri göstermez, LibreOffice ile hesaplatılarak denenir.
6. `assets/ceviri_en.json`: kayıtların İngilizce karşılıkları.
7. `SKILL.md`.
8. Standart listesi taşıyan yerler: `iso-entegre-yonetim-sistemi`, `iso-surdurme/references`, `_ortak/references` (`ideal-sablon.md`, `on-analiz.md`, `risk-cercevesi.md`), `README.md`, `.claude-plugin/plugin.json`.
9. `py -3.13 _ortak/senkron.py` ile dağıt.

Ajanlara yalnız onaylı liste, alan özeti, kod ve kurgusal veri verilir. Ajanın "bitti" demesi kanıt değildir: çıktıyı oku, testi kendin koş. Ajandan gelen rehber metninin Türkçesi ayrıca okunur.

### Denetim

```bash
py -3.13 .claude/skills/iso-standart-ekle/scripts/standart_denetle.py <kod> --metin "<standardın düz metni>"
```

Eksik dosya ve alanı, motorun kabul etmediği paketi, başka standarttan kalan izi, standart metnine fazla benzeyen cümleyi ve kardeş setten kopya içeriği bulur. Başka standardın adı gerçekten gerekiyorsa `izinler/<kod>.json` dosyasına dosya, ifade ve neden yazılır. `HATA` varken S5'e geçilmez.

### S5: deneme

1. Kurgusal bir firmayla K1'den K4'e bütün akış çalıştırılır. Veriler elle hesaplanabilir seçilir ve form sonuçları elle hesapla karşılaştırılır.
2. İkinci deneme entegre kurulumdur: yeni standart ve en az bir eski standart.
3. Eski standartların çıktısı değişmemiş olmalıdır (`tests/test_standart_paketi.py`).
4. İçeriği yazan modelden farklı bir model bağımsız inceler.
5. Bütün testler Windows ve Linux'ta geçer.

Yayın, etiket ve kurulum ayrıca kullanıcı onayı ister.
