# Mevcut Dokümanı Olan Projeler Uygulama Planı

> **Ajanlar için:** Bu plan görev görev, `superpowers:subagent-driven-development` düzeniyle uygulanır. Alt ajan yerine Herdr'deki agy ve Copilot kullanılır: biri yazar, öbürü inceler, testi ve commit'i lider yapar. Adımlar `- [ ]` ile izlenir.

**Amaç:** 4.5'in belge kararlarını (Koru, Revize et, Birleştir, İptal önerisi) uygulayıp firmaya tek bir doküman seti vermek.

**Mimari:** Word düzenleme motoru `docx_duzelt.py`, kural karşılaştırması `hukum_izi.py`, komutlar ve akış `revizyon.py` içindedir. Yeni belgeler bugünkü hatta `YS-` kodlarıyla üretilir ve kapılardan geçer; firmanın kodlarına çevirme ve korunan belgelerle birleştirme en son adımdır. Böylece mevcut kapılar ve taramalar değişmez.

**Teknoloji:** Python 3.13, python-docx, lxml, openpyxl, pytest. Yeni bağımlılık yok.

**Tasarım:** `docs/superpowers/specs/2027-01-02-mevcut-dokuman-design.md` (2027-01-02'de onaylandı)

## Genel kısıtlar

- Ortak kod yalnız `_ortak/` altında değişir; sonra `py -3.13 _ortak/senkron.py`, `--kontrol`, `_ortak/dogrula.py`.
- Komşu betiklerin biçimi: kısa fonksiyon, Türkçe ad ve ileti, çıkış kodu 0 tamam, 1 kullanım hatası, 2 ret.
- Firmanın özgün dosyası değişmez, silinmez, taşınmaz. Var olan çıktının üzerine yazılmaz.
- Kişi adı, sağlık verisi ve parola çalışma dosyasına yazılmaz.
- `00_HAFIZA/mevcut_belgeler.json` olmayan projede hiçbir kapının ve komutun sonucu değişmez.
- Excel listeleri olduğu gibi korunur; aktarım 4.6.1'dedir. İngilizce belge revizyonu yoktur.
- Test ve örneklerde yalnız kurgusal firma kullanılır. Push, etiket, kurulum yapılmaz.

## İnceleme odağı

1. Firma belgesi Word'de yıllarca düzenlenmiş, cümle çok parçaya bölünmüş, bölünmez boşluk ve kıvrık tırnak var: eşleşme yine bulunur (Görev 1).
2. Aynı cümle belgede iki kez geçiyor: bölüm adıyla ayrılır, ayrılamazsa hiçbir kopya yazılmaz (Görev 1).
3. İmza resim olarak konmuş: silinmez, "elle yapılacak" yazılır, belge son sete girmez (Görev 2).
4. Plan onaylandıktan sonra firma dosyayı değiştirmiş: dosya özeti (SHA-256) tutmaz, `uygula` reddeder (Görev 4).
5. Kısa kod başka metnin içinde geçiyor (`PR-04` ile `PR-041`, `01-PR-04`): yalnız tam kod değişir (Görev 6).

## Dosya haritası

| Dosya | Sorumluluk |
|---|---|
| `_ortak/scripts/docx_duzelt.py` | Ön kontrol, paragraf ve satır değişikliği, izli ve temiz kopya, onay alanlarını boşaltma |
| `_ortak/scripts/hukum_izi.py` | Eski belgenin kural listesi ve yeni belgedeki karşılığı |
| `_ortak/scripts/revizyon.py` | `plan`, `uygula`, `iz`, `birlestir` komutları |
| `_ortak/scripts/kapi.py` | K2'ye revizyon planı onayı, K3'e hüküm izi |
| `_ortak/references/revizyon.md` | Yöntem; dokuz standart skill'i ve entegre skill buraya bağlanır |
| `tests/test_docx_duzelt.py`, `test_hukum_izi.py`, `test_revizyon.py` | Testler |

## Veri biçimleri

`mevcut_belgeler.json` kaydına eklenen isteğe bağlı alanlar: `yol` (taranan klasöre göre), `ozet` (SHA-256), `revizyon`, `yontem` (`koru | yerinde | yeniden | iptal`), `hedef` (birleştirme ve yeniden yazmada yeni belgenin kodu).

`00_HAFIZA/revizyon/<sıra>-<kod>.json`:

```json
{"yol": "Prosedürler/PR-04 Satın Alma.docx", "kod": "PR-04", "yeni_kod": "PR-04",
 "revizyon": "02", "yeni_revizyon": "03", "aciklama": "Tedarikçi değerlendirme ölçütü eklendi.",
 "degisiklikler": [
  {"no": 1, "islem": "degistir", "bolum": "5.2 Değerlendirme", "eski": "<paragrafın tamamı>", "yeni": "…",
   "neden": "iso-9001:8.4.1", "dayanak": "firma cevabı S-031"}]}
```

- `islem`: `degistir | ekle | sil`. `ekle` işleminde `eski`, yeni paragrafın ardına geleceği paragraftır.
- Tablo satırında `eski` ve `yeni` hücre metinlerinin listesidir.
- `bolum` boş olabilir; aynı metin birden çok yerde geçiyorsa zorunludur.

## Görev 1: Word düzenleme motoru (deneme ve çekirdek)

Yazan: agy `gemini-4-neon-high`. İnceleyen: Copilot.

**Arayüz:**
- `onkontrol(yol: str) -> list[str]`: engeller. Açık izlenen değişiklik (`w:ins`, `w:del`, `w:moveFrom`), parola, düzenleme kısıtı (`w:documentProtection`), açılamayan dosya.
- `birimler(doc) -> list[Birim]`; `Birim(tur: "paragraf" | "satir", bolum: str, metin: str | tuple[str, ...], oge)`. Gövde ve gövdedeki tablolar; bölüm, önceki başlıktır.
- `uygula(kaynak: str, degisiklikler: list[dict], izli: str, temiz: str, yazar: str = "Doküman revizyonu") -> list[str]`: hata listesi. Hata varsa iki dosya da yazılmaz.

- [ ] Testler: `test_parcali_paragraf_bulunur` (6 run, `w:proofErr`, `\u00a0`, `’`), `test_izli_ve_temiz_metin` (izlide eski metin `w:del/w:delText`, yeni metin `w:ins`; temizde yalnız yeni metin), `test_ekle_ve_sil`, `test_tablo_satiri_degisir_eklenir_silinir` (`w:trPr` içinde `w:ins`/`w:del`), `test_bicim_ve_numara_korunur` (`w:pPr` aynı, yeni run ilk run'ın `w:rPr`'sini alır), `test_tekrarlayan_metin_bolumle_ayrilir`, `test_bolumsuz_tekrar_hicbir_sey_yazmaz`, `test_bir_hata_hepsini_durdurur`, `test_kopru_alan_resim_iceren_paragraf_reddedilir`, `test_ozgun_dosya_degismez` (SHA-256), `test_onkontrol_engelleri`, `test_dokunulmayan_birimler_ayni` (değişmeyen paragrafların XML'i bayt bayt aynı).
- [ ] Testlerin kaldığını gör, motoru yaz, testleri geçir.
- [ ] Lider: beş kurgusal belgenin izli kopyasını Word'de aç; onarım uyarısı çıkmamalı. "Tümünü kabul et" sonucu temiz kopyayla, "tümünü reddet" sonucu özgün belgeyle aynı metni vermeli. Tutmazsa dur ve kullanıcıya bildir: yedek yol değişiklik tablosudur.
- [ ] Commit.

## Görev 2: Onay alanları ve revizyon numarası

Yazan: agy. İnceleyen: Copilot. Görev 1'e dayanır.

**Arayüz:** (`docx_duzelt.py`)
- `revizyon_arttir(metin: str) -> str | None`: `"02"→"03"`, `"2"→"3"`, `"09"→"10"`, `"Rev.3"→"Rev.4"`, `"B"→"C"`, `"Rev.B"→"Rev.C"`; `"1.2"`, `"Z"` ve boş metin `None` (sorulur).
- `onay_bosalt(doc, yeni_revizyon: str, aciklama: str) -> list[str]`: elle yapılacak işler. Antet, kapak ve gövdedeki etiketli hücrelerde revizyon no yenilenir, yürürlük ve onay tarihi, ad ve imza hücreleri boşaltılır. Revizyon tablosu varsa satır eklenir; tarih hücresi boş kalır, eski satırlar değişmez.

- [ ] Testler: numara örnekleri tek tek; antetteki ve kapaktaki alanlar; revizyon tarihçesindeki eski tarihlerin kalması; `test_resim_imza_elle_yapilacak`; `test_hazirlayan_unvani_kalir_adi_silinir` (`hafiza._kisi_adi_mi` ile ayrılır); etiket bulunamayınca elle yapılacak iş.
- [ ] Testlerin kaldığını gör, yaz, geçir, commit.

## Görev 3: Revizyon planı ve K2

Yazan: Copilot. İnceleyen: agy. Görev 1 ile aynı anda yürüyebilir.

**Arayüz:** (`revizyon.py`)
- `yontem_oner(belge: dict, degisiklik_sayisi: int) -> str`: Koru → `koru`; İptal önerisi → `iptal`; Birleştir → `yeniden`; Revize et → `.docx` ve 10 veya daha az değişiklikse `yerinde`, aksi hâlde `yeniden`.
- `plan(proje) -> Path`: `00_HAFIZA/revizyon/Revizyon Planı.xlsx`. Sütunlar: Belge, Mevcut Kod, Karar, Yöntem, Yapılacak Değişiklik, Madde, Yeni Kod, Hedef, Engel. Ayrı sayfa: İptal Önerilenler.
- `plan_uygula(proje) -> list[str]`: yöntemi `mevcut_belgeler.json` dosyasına, yeni ve yeniden yazılacak belgeleri profildeki `dokumanlar` listesine yazar.
- Komut: `revizyon.py plan --proje <klasör> [--uygula]`.
- K2: `mevcut_belgeler.json` varsa `onaylar.revizyon` geçerli tarih olmalı; her okunmuş belgede `yontem`, `yeniden` belgede `hedef` bulunmalı.

- [ ] Testler: her karar için yöntem; 10 ve 11 değişiklik sınırı; PDF ve `.doc` `yeniden`; kodu değişecek "Koru" belgesi `yerinde` olur; kod çakışması; `plan` profile dokunmaz, `--uygula` bir kez ekler; eski kayıtlar (yeni alanlar yok) okunur; dosyası olmayan projede K2 sonucu aynı.
- [ ] Testlerin kaldığını gör, yaz, geçir, commit.

## Görev 4: `uygula` komutu

Yazan: Copilot. İnceleyen: agy. Görev 1–3'e dayanır.

**Arayüz:** `revizyon.py uygula --proje <klasör> --kaynak <eski klasör> [--belge <kod>]`; `degisiklik_dogrula(veri, belge, profil) -> list[str]`.
- Çıktı: izli kopya `07_Denetim_Hazirlik/Izli_Kopyalar/`, temiz kopya `00_HAFIZA/revizyon/temiz/`. Elle yapılacak işler `00_HAFIZA/revizyon/elle.json`.
- Ret nedenleri: K2 onayı yok; dosya özeti değişmiş; `neden` veya `dayanak` boş; `neden` projede geçerli madde, GAP satırı veya mevzuat değil; yeni metinde kişi adı; engel var.

- [ ] Testler: her ret nedeni ayrı; `[DOLDURULACAK` kalan belge temiz klasöre yazılmaz; ikinci çalıştırma üzerine yazmaz; yol klasör dışına çıkamaz (`..`).
- [ ] Testlerin kaldığını gör, yaz, geçir, commit.

## Görev 5: Hüküm izi ve K3

Yazan: agy. İnceleyen: Copilot. Görev 3'e dayanır.

**Arayüz:** (`hukum_izi.py`)
- `ogeler(metin: str) -> list[tuple[str, str]]`: (öğe, içinde geçtiği cümle). Öğe: sayı ve birim, süre, tutar, belge kodu, profildeki rol.
- `taslak(proje, kod) -> Path`: `00_HAFIZA/revizyon/iz-<hedef>.json`; satır: `{"kaynak", "hukum", "ogeler", "yeni_yer": "", "cikarma_nedeni": "", "denetci": ""}`.
- `dogrula(proje, kod) -> list[str]`: kaynak belgedeki her öğe bir satırda olmalı; her satırda `yeni_yer` veya `cikarma_nedeni` dolu; `yeni_yer` yeni belgede bulunan bir bölüm; `denetci` alanı `uygun | kayıp | değişmiş` değerlerinden biri ve `uygun` dışındakiler kapatılmış.
- Komut: `revizyon.py iz --proje … --belge … [--dogrula]`. K3, `yeniden` yöntemli belgede `dogrula` sonucunu ekler.

- [ ] Testler: "50.000 TL üstünde Genel Müdür onaylar; acil durumda sözlü onay yeterlidir" iki hüküm verir; silinen satır hata; iki kaynaklı birleştirme; boş `denetci` K3'te ret; `mevcut_belgeler.json` olmayan projede K3 aynı.
- [ ] Testlerin kaldığını gör, yaz, geçir, commit.

## Görev 6: Birleştirme ve kod geçişi

Yazan: agy. İnceleyen: Copilot. Görev 4 ve 5'e dayanır.

**Arayüz:** `revizyon.py birlestir --proje … --kaynak … --set <üretilen set> --cikti <son set>`; `kod_degistir(metin: str, esleme: dict[str, str]) -> str`.
- `koru` belgeler bayt bayt, `yerinde` belgeler temiz klasörden, yeni belgeler üretilen setten gelir.
- Firmanın kodları kalıyorsa üretilen belgelerde `YS-` kodu firma koduna çevrilir: metin, antet, köprü hedefi ve dosya adı. Eşleme profildeki `dokumanlar[].firma_kodu` alanındadır; alan boşsa kod değişmez.
- `Kod Geçiş Tablosu.xlsx` ve `Gözden Geçirilecekler.xlsx` (bölüm numaralı atıf, resim ve PDF içindeki eski kod, elle yapılacak işler) `07_Denetim_Hazirlik` altına yazılır. Ana liste (`YS-FR-05`) bütün belgeleri içerir.

- [ ] Testler: tam kod eşleşmesi (`PR-04`, `PR-041`, `01-PR-04`); zincirleme değişim olmaz (`A→B`, `B→C` aynı anda); revizyon tarihçesindeki eski kod kalır; korunan dosya özeti aynı; kırık kod atfı bildirilir; elle işi kalan belge sete girmez ve listelenir; köprüler çalışır.
- [ ] Testlerin kaldığını gör, yaz, geçir, commit.

## Görev 7: Yönergeler ve sürüm

Yazan: Copilot. İnceleyen: agy.

- [ ] `_ortak/references/revizyon.md` (en çok 200 satır): karar tablosu, komut sırası, değişiklik dosyası örneği, iyi ve kötü değişiklik örneği, denetçi istemi, firma belgesini başka sağlayıcıya göndermeden önce izin kuralı.
- [ ] `on-analiz.md` §7 ve §9, on doküman skill'inin "Mevcut set" maddesi ve 45001 `mevcut-set-analizi.md` buraya bağlanır. Çelişen eski cümleler (ör. "`_to_delete/` altına taşı") düzeltilir.
- [ ] `senkron.py` listesi, sürüm numaraları `4.6.0`, `DEGISIKLIKLER.md`, README. `dogrula.py`: 0 hata.
- [ ] Commit.

## Görev 8: Uçtan uca deneme ve son inceleme

- [ ] Kurgusal üretim firması (9001, 14001, 45001) için 12 eski belge: eski standart atfı, çift kod, çelişen süre, eksik madde, dolu imza, resim imza, açık izlenen değişiklik, parçalı metin, PDF, `.doc`, iki birleştirilecek talimat, korunacak belge.
- [ ] Ajan baştan sona yürütür. Ölç: düzelen kusur, kaybolan hüküm (hedef 0), istenmeyen değişiklik (hedef 0).
- [ ] PDF'e çevir, sayfa sayfa bak. Örnekleri kullanıcıya göster.
- [ ] Yazmayan modelle bütün dal incelemesi; tam Windows testi; ardından WSL testi.
- [ ] Kullanıcıya rapor. Yayın ve kurulum ayrı onay ister.
