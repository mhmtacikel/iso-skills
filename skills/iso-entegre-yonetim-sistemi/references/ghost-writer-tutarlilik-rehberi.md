# Ghost-Writer Tutarlılık Rehberi — Tüm Sete Tek Ses

## İçindekiler

- "İstikrarlı ghost-writer mantığı" ne demek
- Doküman türüne göre ses değişir, disiplin değişmez
- Her türde geçerli, hiçbirinde çiğnenmeyen beş kural
- Son geçiş — deterministik tarama ve anlam denetimi
- Dört soruluk son kontrol

---

## "İstikrarlı ghost-writer mantığı" ne demek

`iso-tetkik-raporu-ghostwriter` skill'i tek bir tür doküman (tetkik raporu) için tek bir baş tetkikçi ağzını taklit eder. Bu skill birden fazla standardın onlarca doküman türünü kapsadığı için "aynı kişinin kaleminden çıkmış gibi" ifadesi literal bir ses taklidi değil, **bir disiplin**dir: doküman türü değişse de (politika farklı yazılır, prosedür farklı, form farklı) aynı beş kural her zaman geçerli kalır ve hiçbir dosyada çiğnenmez. Birden çok standart ayrı çalıştırıldığında her biri kendi başına doğru görünse de aralarında görünmeyen kaymalar birikir: bir sette "BT Müdürü" denen rol ötekinde "Bilgi İşlem Şefi" olur; biri "üç ayda bir" derken öteki aynı faaliyet için "altı ayda bir" yazar. Bu rehber, üretimin sonunda **tüm sete** uygulanacak tek ses geçişinin kurallarıdır.

## Doküman türüne göre ses değişir, disiplin değişmez

| Doküman türü | Ses/kip | Kaynak |
|---|---|---|
| Politika, prosedür, talimat | Zorunluluk kipi, edilgen özneli ("... tarafından ... yapılır") | `references/ideal-sablon.md` §3, `references/kaynak-yazimi.md` |
| Form/kayıt gövdesi | Nötr, alan-değer | `references/ideal-sablon.md` §3 |
| Kapsam/gerekçe/YGG gibi anlatı metni | Kuruluşa özgü, somut, üçüncü tekil şahıs | Alt skill'lerin `icerik-rehberi.md` örnekleri |
| Yol gösterici (`07_Denetim_Hazirlik`) | Yönetime hitap eden, eylem ve sorumlu odaklı tek ses | `references/ideal-sablon.md` §4 |
| Tetkik raporu (bu skill'in kapsamı dışında) | Edilgen + geçmiş zaman, baş tetkikçi ağzı | `iso-tetkik-raporu-ghostwriter` |

## Her türde geçerli, hiçbirinde çiğnenmeyen beş kural

1. **Yasaklı klişe listesi tüm sette aynı ve sabit.** "Kapsamlı bir şekilde", "önemli ölçüde", "titizlikle", "genel olarak değerlendirildiğinde", "ayrıca belirtmek gerekir ki", "sağlam bir temel oluşturmaktadır" — hiçbir dosyada, hiçbir standardın setinde geçmez (liste `scripts/tutarlilik_tarama.py` içindeki `KLISELER`; `references/kaynak-yazimi.md` §4 yalnız 8 ölçülemez ifadeyi kapsar).
2. **Ölçülemez ifade yasak, her yerde aynı biçimde sayısallaştırılır.** 8 yasak ölçülemez ifade (`references/kaynak-yazimi.md` §4) sıfır olmalıdır. Aynı faaliyet birden fazla standardın dokümanında geçiyorsa (ör. erişim gözden geçirmesi hem BGYS hem KVYS dokümanında) **aynı sıklık ve eşik** yazılır.
3. **Kayıt dürüstlüğü ve etiket disiplini tüm sette aynı.** Gerçekleşmemiş faaliyetler dolu/imzalı üretilmez. Gösterim amaçlı örnek satır en fazla 1–2 adet ve açık `[ÖRNEK]` etiketlidir; teyitsiz bilgi `[TEYİT GEREKLİ]` teslimde `0` kalır; müşteriden beklenen bilinmeyen bilgi açıklamasını yazarak `[DOLDURULACAK]` bırakılır (`references/olcek-ve-bayraklar.md` §5).
4. **Kuruluşa özgü yaz, jenerik cümleyi çıkar.** Her `##` bölümünde profildeki onaylı rol, sistem, lokasyon veya kısa ad operasyonel bağlamda geçer; başka şirkete kopyalandığında anlamı değişmeyen jenerik paragraflar temizlenir.
5. **Terminoloji ve isimlendirme tek kaynaktan (`00_HAFIZA/proje_profili.json`) beslenir.** Kuruluş unvanının yazımı, onaylı rol unvanları (kişi adı değil), sistem adları, standart kod ön ekleri (`YS` / `KYS` / `BGYS` / `HYYS` / `İSYS` / `KVYS` / `YZYS` / `İSGYS` / `ÇYS` / `EnYS` / `MMYS`) ve K1/K3 Türkçe terim karşılıkları her dosyada birebir aynıdır.

## Son geçiş — deterministik tarama ve anlam denetimi

Set üretildikten sonra önce ortak profil üzerinden deterministik taramayı çalıştır (raporlar `00_HAFIZA/` altına yazılır):

```bash
python <alt skill taban dizini>/scripts/tutarlilik_tarama.py <set_klasoru> --profil <proje_klasoru>/00_HAFIZA/proje_profili.json --json <proje_klasoru>/00_HAFIZA/tarama.json --md <proje_klasoru>/00_HAFIZA/tarama.md
```

Bloker sayısı `0` olana kadar sorunları kaynaklardan (`.json`/`.md` veya Excel üreteci) kapat ve yeniden bas; sözlük/profil kuralı silinmez. Ardından betiğin yakalayamadığı **anlam tutarlılığı** için dosya dosya değil **konu konu** kontrol yap:

1. Aynı faaliyeti (iç tetkik, YGG, erişim gözden geçirme, yedekleme, farkındalık eğitimi, olay bildirimi, tedarikçi değerlendirmesi) birden fazla standardın dokümanında yan yana getir; sıklık, eşik ve sorumlu rol çakışması varsa gider.
2. Kapsam çekirdeğinin (`YS-PL-00`, `YS-EK-01`, `YS-PL-01` ve kapsamdaki Beyanlar) kelimesi kelimesine hizalı olduğunu doğrula.
3. `00_HAFIZA/tarama.json` etiket sayımlarını tek `<set_klasoru>/OKUBENI.md` tablosuna aktar; sonra `references/denetci-rehberi.md` uyarınca bağımsız denetimi yürütüp `<alt skill taban dizini>/scripts/kapi.py K4` kapısını geçir.

## Dört soruluk son kontrol

Her dokümanda şu dört soruyu sor:

1. Bu cümleyi başka bir şirkete kopyalasam anlamı değişir mi?
2. Denetçi "kanıtını gösterin" derse ne gösterilecek?
3. Bu sıklığı/eşiği kim, neye göre belirledi — savunulabilir mi, yoksa `[DOLDURULACAK]` mı bırakılmalı?
4. **Entegre sete özgü:** Bu bilgi setin başka bir standardının dokümanında farklı mı anlatılıyor? Cevap evetse, hangisinin doğru olduğunu kullanıcıya sor — kendi başına birini seçme.
