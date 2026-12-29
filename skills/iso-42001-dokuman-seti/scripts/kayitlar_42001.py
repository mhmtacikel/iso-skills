#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
kayitlar_42001.py — YZYS'nin tekrar eden Excel kayitlarini uretir.

En degerli ucu: YZ sistem envanteri (iki zincirin de girdisi), Ek A kontrollerini
hazir iceren SoA, ve etki degerlendirmesi tablosu. Bu ucu elle kurulunca hem
yavas hem eksik cikar.

Kullanim:
    python3 kayitlar_42001.py --kurulus "ACME A.S." --cikti "/yol/03_Envanter" \\
        --tarih 2026-08-11 --hangi envanter,kaynak,soa,risk,etki,veri,hedef,saglayici,\\
olay,endise,dof,zincir,dokuman,yetkinlik,politika,soru_bankasi,yasal,raci

Denetim hazirlik ucusu ayri uretilebilir:
    python3 kayitlar_42001.py --kurulus "ACME A.S." --cikti "/yol/07_Denetim_Hazirlik" \\
        --hangi soru_bankasi,yasal,raci

--hangi verilmezse TUM ureticiler calisir.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hafiza  # noqa: E402
import kpi_takip  # noqa: E402
import madde_matrisi  # noqa: E402
import ys_risk  # noqa: E402
from ys_xlsx import ILK_VERI, YSKayit, dosya_adi, guvenli_uret, kayit_ek  # noqa: E402

BURASI = os.path.dirname(os.path.abspath(__file__))
ANNEX = os.path.join(BURASI, "..", "assets", "annex_a_42001.json")
SORULAR = os.path.join(BURASI, "..", "assets", "denetim_sorulari_42001.json")
STANDART = "TS ISO/IEC 42001 (ISO/IEC 42001:2023)"

# ISO/IEC 22989 rol taksonomisi. YZ suje ve ilgili otorite kurulus rolu degil,
# ilgili taraftir; bu nedenle listede yok (bkz. references/roller-ve-yetkinlik.md).
ROLLER = ["YZ sağlayıcı", "YZ üreticisi", "YZ müşterisi", "YZ ortağı",
          "YZ üreticisi + sağlayıcı", "YZ sağlayıcı + müşteri"]
OZERKLIK = ["Destekleyici (YZ önerir / insan karar verir)",
            "Tamamlayıcı (paylaşımlı kontrol / insan onaylar)",
            "Otonom (insan onayı olmadan sonuç üretir)"]
ASAMALAR = ["Fikir/İnceleme", "Tasarım", "Geliştirme", "Doğrulama/Geçerleme",
            "Devreye alma", "İşletim", "Emekliye ayırma"]
YAKLASIMLAR = ["Makine öğrenmesi", "Derin öğrenme", "Doğal dil işleme",
               "Bilgisayarlı görü", "Pekiştirmeli öğrenme",
               "Üretken YZ (büyük dil modeli)", "Üretken YZ (görüntü/ses)",
               "Kural / uzman sistemi", "Karma"]
CEVAP = ["E", "H", "U/D"]


EK_DISI_NOT = "Ek A dışından seçilen önlem listenin sonuna Diğer-1, Diğer-2 numarasıyla eklenir."


def _kayit(bilgi: dict, ad: str, kod: str) -> YSKayit:
    return YSKayit(kurulus=bilgi.get("kurulus", "[KURULUŞ]"), ad=ad, kod=kod,
                   standart=STANDART, sistem="YZYS",
                   revizyon=bilgi.get("revizyon", "00"), tarih=bilgi.get("tarih", ""),
                   gizlilik=bilgi.get("gizlilik", "İç Kullanım"),
                   hazirlayan=bilgi.get("hazirlayan", ""), onaylayan=bilgi.get("onaylayan", ""),
                   sahip_rol=bilgi.get("sahip_rol", ""),
                   saklama_suresi=bilgi.get("saklama_suresi", ""),
                   durum=bilgi.get("durum", "Taslak"),
                   kapsam=bilgi.get("kapsam", ""),
                   **kayit_ek(bilgi))


def _annex() -> list:
    with open(ANNEX, encoding="utf-8") as fh:
        return json.load(fh)


def _sorular() -> dict:
    with open(SORULAR, encoding="utf-8") as fh:
        return json.load(fh)


# ------------------------------------------------------------------ envanter
ENVANTER_SUTUNLARI = [
    ("YZ No", 9), ("Sistem Adı", 26), ("Sağlayıcı", 18), ("Kuruluşun YZ Rolü", 18), ("Süreç No", 9),
    ("Amaçlanan Kullanım", 34), ("Kullanıcı Grubu", 18), ("Etkilenen Kişi Grubu", 20), ("Karar Özerkliği", 20),
    ("Kişisel Veri", 12), ("İF No", 10), ("VG No", 10), ("ED No", 10), ("Kritiklik", 10), ("Durum", 10),
    ("Bileşen Uyarısı", 34), ("Önemli Değişiklik Yapıldı mı?", 16), ("Model Tipi", 20), ("Teknik Yaklaşım", 22), ("Uygulama Alanı", 22),
    ("Öngörülebilir Amaç Dışı Kullanım", 40), ("Yasak Kullanım", 34), ("İşlenen Veri Tipleri", 30),
    ("Yaşam Döngüsü Aşaması", 20), ("Sistem Sahibi", 18), ("Teknik Sahip", 18), ("Risk Kaydı No", 15),
    ("Risk Görülmedi Gerekçesi", 32), ("AB Bağlantısı", 14), ("AB YZ Yasası Rolü", 20),
    ("AB YZ Yasası Risk Seviyesi", 22), ("Yasal Uyum Matrisi Ref", 18), ("Devreye Alma Tarihi", 17),
    ("Son Gözden Geçirme", 16), ("Sonraki Gözden Geçirme", 16), ("Eklenti Kaydı No", 14)]
ENVANTER_BASLIKLAR = [b for b, _ in ENVANTER_SUTUNLARI]

# Sistemin calismasini saglayan parcalar (A.4.2-A.4.6). Buyuk olcekte ayri dosyadir (YS-YZ-LS-02).
BILESEN_SAYFASI = "Sistem Bileşenleri"
KOD_KAYNAK = "YS-YZ-LS-02"
MODEL, VERI_SETI, BILGI, ALTYAPI, GOZETIM = ("Model veya karar kuralı", "Veri seti", "Bilgi kaynağı", "İşlem altyapısı",
                                             "İnsan gözetimi rolü")
BILESEN_TURLERI = [MODEL, VERI_SETI, BILGI, "Komut metni ve ayarlar", "Yazılım veya araç", "Bağlantı (API)", ALTYAPI,
                   "Güvenlik ve içerik filtresi", GOZETIM]
BILESEN_SUTUNLARI = [
    ("BL No", 9), ("YZ No", 13), ("Tür", 19), ("Bileşen Adı", 26), ("Ne İşe Yarar", 36), ("Sağlayıcı", 19), ("Sürüm", 15),
    ("Yaşam Döngüsü Aşaması", 20), ("Sorumlu", 18), ("Bağlı Kayıt No", 13), ("Değişirse Ne Yapılır", 22), ("Durum", 11),
    ("Uyarı", 36), ("Kaynağı Kim Sağlıyor", 15), ("Lisans veya Kullanım Koşulu", 28), ("Çalıştığı Yer", 20),
    ("Kişisel Veri Görüyor mu", 13), ("Değişikliği Nasıl Öğreniyoruz", 30), ("Deneme Ölçütü", 36), ("Yedek Seçenek", 28),
    ("Maliyet ve Çevreye Etki", 28), ("Son Kontrol Tarihi", 13), ("Not", 36)]
ASGARI_BILESEN = [((MODEL,), "Model veya karar kuralı yok."), ((VERI_SETI, BILGI), "Veri veya bilgi kaynağı yok."),
                  ((ALTYAPI,), "İşlem yeri yok."), ((GOZETIM,), "Gözetim rolü yok.")]


def bilesen_ayri(bilgi: dict) -> bool:
    """Bilesenler ayri dosyada mi: buyuk olcek, dokuman planinda YS-YZ-LS-02 veya acik secim."""
    p = bilgi.get("profil")
    return bool(bilgi.get("bilesen_ayri")) or hafiza.planli_mi(p, KOD_KAYNAK) or (
        isinstance(p, dict) and hafiza.olcek_hesapla(p) == "kurumsal")


def _bl(baslik: str) -> str:
    return ys_risk.aralik(BILESEN_SAYFASI, [b for b, _ in BILESEN_SUTUNLARI], baslik)


def _bilesen_eslesir(yz: str) -> str:
    """YZ No hucresinde "YZ-01, YZ-02" gibi birden cok numara olabilir; numaranin tamami aranir."""
    return f'ISNUMBER(SEARCH(","&SUBSTITUTE({yz}," ","")&",",","&SUBSTITUTE({_bl("YZ No")}," ","")&","))'


def bilesen_uyarisi() -> str:
    """Kullanimdaki sistemin asgari bilesenlerinden kayitli olmayanlari sayar; "Uygulanmaz" satiri kayit sayilir."""
    def yok(turler: tuple[str, ...]) -> str:
        tur = "+".join(f'({_bl("Tür")}="{t}")' for t in turler)
        durum = "+".join(f'({_bl("Durum")}="{d}")' for d in ("Aktif", "Uygulanmaz"))
        return f'SUMPRODUCT({_bilesen_eslesir("[YZ No]{r}")}*({tur})*({durum}))=0'
    parca = "&".join(f'IF({yok(t)},"{m} ","")' for t, m in ASGARI_BILESEN)
    return f'=IF(AND([YZ No]{{r}}<>"",OR([Durum]{{r}}="Aktif",[Durum]{{r}}="Pilot")),TRIM({parca}),"")'


def _kart_bilesenleri() -> list[tuple[str, str]]:
    """Sistem Kartı'nin altindaki bilesen satirlari."""
    return ys_risk.kart_satirlari("Bileşen", _bilesen_eslesir("$B$3"), [_bl(b) for b in ("BL No", "Tür", "Bileşen Adı", "Sürüm")],
                                  ("Diğer bileşenler", " bileşen daha var. Tamamı Sistem Bileşenleri sayfasındadır."), adet=12)


def bilesen_sayfasi(k: YSKayit, satirlar: list[dict] | None = None) -> None:
    bas = [b for b, _ in BILESEN_SUTUNLARI]
    aktif = '[Durum]{r}="Aktif"'
    model, veri_mi = f'[Tür]{{r}}="{MODEL}"', f'[Tür]{{r}}="{VERI_SETI}"'
    k.sayfa(BILESEN_SAYFASI, bas, [[x.get(b, "") for b in bas] for x in satirlar or []],
            genislikler=[g for _, g in BILESEN_SUTUNLARI],
            listeler={"Tür": BILESEN_TURLERI, "Yaşam Döngüsü Aşaması": ASAMALAR,
                      "Değişirse Ne Yapılır": ["Yalnız kaydet", "Yeniden dene", "Etki değerlendirmesini yenile"],
                      "Durum": ["Aktif", "Planlanan", "Emekli", "Uygulanmaz"],
                      "Kaynağı Kim Sağlıyor": ["Kuruluş", "Müşteri", "Üçüncü taraf"],
                      "Kişisel Veri Görüyor mu": ["Hayır", "Evet", "Bilinmiyor"]},
            formuller={"Uyarı": ys_risk.uyari_formulu("BL No", [
                ('[YZ No]{r}=""', "YZ No yazılmamış."),
                (f'AND({aktif},[Sorumlu]{{r}}="")', "Sorumlu yazılmamış."),
                (f'AND({aktif},{model},[Sürüm]{{r}}="")', "Sürüm yazılmamış."),
                (f'AND({aktif},{veri_mi},[Bağlı Kayıt No]{{r}}="")', "Veri seti numarası (VS) yazılmamış."),
                (f'AND([Değişirse Ne Yapılır]{{r}}="Yalnız kaydet",OR({model},{veri_mi},[Tür]{{r}}="{BILGI}"))',
                 "Model, veri veya bilgi kaynağı değişince sistem en az yeniden denenir."),
                (f'AND({aktif},[Değişirse Ne Yapılır]{{r}}="Yeniden dene",[Deneme Ölçütü]{{r}}="")', "Deneme ölçütü yazılmamış."),
                ('AND([Durum]{r}="Uygulanmaz",[Not]{r}="")', "Uygulanmaz denmesinin gerekçesi Not sütununa yazılmamış.")])},
            durum_sutunu="Durum", bos_satir=60,
            notlar={"BL No": "Bileşen numarası: BL-01, BL-02. Silinen numara yeniden kullanılmaz.",
                    "YZ No": "Bileşeni kullanan sistemler. Birden çok sistem kullanıyorsa hepsi yazılır: YZ-01, YZ-02. "
                             "Bileşen değişince etkilenen sistemler buradan bulunur.",
                    "Tür": "Kendi amacı, kullanıcısı ve etkilediği kişi olan şey sistemdir, YZ Sistem Envanteri'ne yazılır. "
                           "Yalnız bir sistemin çalışmasını sağlayan şey bileşendir.",
                    "Ne İşe Yarar": "Sistemin içinde yaptığı iş, tek cümle. Örnek: öğrencinin sorusuna yanıt metnini yazar.",
                    "Sürüm": "Model adı ve sürümü, belge tarihi veya komut metninin sürümü. Sağlayıcı söylemiyorsa "
                             "'Sağlayıcı açıklamıyor' yazılır, tahmin edilmez.",
                    "Bağlı Kayıt No": "Ayrıntının tutulduğu kayıt. Veri: VS-01 (YS-YZ-LS-03). Altyapı: VG-01 (YS-BG-LS-01). "
                                      "Sağlayıcı: SG-01 (YS-YZ-LS-06). Gözetim: YS-FR-01'deki rol.",
                    "Değişirse Ne Yapılır": "Bileşen değiştiğinde yapılacak iş. Model, veri veya bilgi kaynağı için en az "
                                            "'Yeniden dene' seçilir. Her gün gelen e-posta veya sınav yanıtı değişiklik "
                                            "sayılmaz; girdinin türü değişirse sistem denenir.",
                    "Durum": "Bu tür bileşen sistemde yoksa 'Uygulanmaz' seçilir ve nedeni Not sütununa yazılır.",
                    "Kaynağı Kim Sağlıyor": "Kaynağı kuruluşun kendisi, müşterisi veya üçüncü taraf sağlayabilir.",
                    "Değişikliği Nasıl Öğreniyoruz": "Örnek: sağlayıcının sürüm duyurusu, aylık sürüm kontrolü.",
                    "Deneme Ölçütü": "Hangi değişiklikte, neyle denenir ve hangi sonuç yeterlidir? Örnek: metin değişince 50 "
                                     "soruluk deneme; 2'den çok hatada önceki sürüme dönülür.",
                    "Yedek Seçenek": "Bileşen çalışmazsa iş nasıl sürer? Yoksa 'Yok' yazılır.",
                    "Maliyet ve Çevreye Etki": "Donanım ve işlem altyapısı için: aylık kullanım, tutar veya enerji bilgisi."})
    ys_risk.sutun_bicimi(k, BILESEN_SAYFASI, ["Son Kontrol Tarihi"])
    ys_risk.kosullu_basliklar(k, BILESEN_SAYFASI, ["Bağlı Kayıt No", "Lisans veya Kullanım Koşulu", "Maliyet ve Çevreye Etki", "Not"])
    k.baski_alani(BILESEN_SAYFASI, "Durum")


def envanter(bilgi: dict, cikti: str, satirlar: list[dict] | None = None, bilesenler: list[dict] | None = None) -> str:
    """satirlar, bilesenler: {baslik: deger} sozlukleri. Buyuk olcekte bilesenler YS-YZ-LS-02 dosyasindadir."""
    ayri = bilesen_ayri(bilgi)
    sutunlar = [s for s in ENVANTER_SUTUNLARI if not (ayri and s[0] == "Bileşen Uyarısı")]
    bas = [b for b, _ in sutunlar]
    k = _kayit(bilgi, "YZ Sistem Envanteri", bilgi.get("kod_env", "YS-YZ-LS-04"))
    k.bilgi_sayfasi(
        aciklama=("Kuruluşun kullandığı, geliştirdiği veya sağladığı YZ sistemlerinin listesi. Risk ve etki "
                  "değerlendirmesi kayıtları buradaki YZ numarasına bağlanır; her sistemin ikisinde de kaydı olur."),
        kullanim_notu=("'Kullanıcı Grubu' sistemi kullanan kişileri, 'Etkilenen Kişi Grubu' sonucundan etkilenen "
                       "kişileri gösterir. Örnek: işe alımda kullanan İK uzmanı, etkilenen adaydır."))
    k.sayfa("YZ Sistem Envanteri",
            bas, [[x.get(b, "") for b in bas] for x in satirlar or []],
            genislikler=[g for _, g in sutunlar], formuller={"Bileşen Uyarısı": bilesen_uyarisi()},
            listeler={"Kuruluşun YZ Rolü": ROLLER, "Karar Özerkliği": OZERKLIK,
                      "Yaşam Döngüsü Aşaması": ASAMALAR,
                      "Teknik Yaklaşım": YAKLASIMLAR,
                      "Önemli Değişiklik Yapıldı mı?": ["Hayır", "Evet — ince ayar",
                                                        "Evet — amaç değişikliği",
                                                        "Evet — kendi markası altında"],
                      "Kişisel Veri": ["Yok", "Var", "Özel nitelikli var"],
                      "AB Bağlantısı": ["Yok", "Var — AB'de sunuluyor",
                                        "Var — AB'deki kişileri etkiliyor",
                                        "Belirlenmedi"],
                      "Kritiklik": ["Kritik", "Yüksek", "Orta", "Düşük"],
                      "Durum": ["Aktif", "Pilot", "Planlanan", "Emekli"]},
            durum_sutunu="Durum", bos_satir=40,
            notlar={"Bileşen Uyarısı": "Kullanımdaki her sistemde en az bir model veya karar kuralı, bir veri ya da bilgi "
                                       "kaynağı, bir işlem yeri ve bir gözetim rolü kayıtlı olmalıdır.",
                    "İF No": "Kişisel veri işleniyorsa işleme envanterindeki faaliyet (YS-KV-LS-01).",
                    "VG No": "Sistemin üzerinde çalıştığı varlık grubu (YS-BG-LS-01).",
                    "ED No": "YZ etki değerlendirmesinin numarası: ED-YZ-01 (YS-YZ-FR-04).",
                    "Risk Görülmedi Gerekçesi": "Sisteme bağlı risk yoksa nedeni yazılır; ikisi birden boş kalmaz.",
                    "Eklenti Kaydı No": "Süreç sahibi doldurmaz. ai-governance-legal envanteri kullanılıyorsa oradaki kayıt numarası (sys-001).",
                    "Kuruluşun YZ Rolü": "Hazır aracı yalnız kullanıyorsanız YZ müşterisi. Modeli kendi yazılımınıza bağladıysanız "
                                          "YZ üreticisi. Sistemi başkasına sunuyorsanız YZ sağlayıcı. Rol her sistem için ayrı seçilir.",
                    "Kritiklik": "Sistem yanlış çalışırsa ne olur? Kritik: biri yaralanır veya işini kaybeder. Yüksek: kişi hakkındaki "
                                 "karar değişir. Orta: iş aksar. Düşük: yalnız iç metin düzeltilir.",
                    "Model Tipi": "Örnek: hazır dil modeli, kendi eğittiğimiz sınıflandırma modeli.",
                    "Uygulama Alanı": "Örnek: eğitim ve sınav, müşteri desteği, işe alım.",
                    "Önemli Değişiklik Yapıldı mı?": "Kuruluş hazır modeli kendi verisiyle eğitir, amacını değiştirir"
                                                     " veya kendi markasıyla sunarsa rolü değişebilir. Bu durumda "
                                                     "yönetim sistemi sorumlusuna haber verilir; Uygulanabilirlik Bildirgesi'ni o günceller.",
                    "Öngörülebilir Amaç Dışı Kullanım": "Yasaklanmamış ama olması beklenen sapma. Örnek: eğitmenin öneriyi "
                                                         "okumadan onaylaması.",
                    "Yasak Kullanım": "Bu sistemle yapılmasını yasakladığınız iş. Örnek: özete bakıp e-postayı "
                                      "okumadan müşteriye yanıt vermek.",
                    "Karar Özerkliği": "Özerklik düzeyinin değişmesi, etki değerlendirmesinin "
                                       "yeniden yapılmasını gerektiren bir tetikleyicidir.",
                    "Etkilenen Kişi Grubu": "Sistemin kararına maruz kalanlar. "
                                             "Kullanıcıdan farklıdır ve etki değerlendirmesinin odağıdır.",
                    "AB YZ Yasası Rolü": "[DOLDURULACAK — hukuk birimince sınıflandırılacak] AB YZ Yasası'ndaki rol, "
                                         "42001'deki rolden farklı olabilir.",
                    "AB YZ Yasası Risk Seviyesi": "[DOLDURULACAK — hukuk birimince sınıflandırılacak] Risk sınıfını "
                                                  "hukuk birimi belirler; bu form belirlemez."})
    ys_risk.kosullu_basliklar(k, "YZ Sistem Envanteri", [
        "İF No", "VG No", "ED No", "Risk Görülmedi Gerekçesi", "Eklenti Kaydı No"])
    ys_risk.sutun_bicimi(k, "YZ Sistem Envanteri", ["Devreye Alma Tarihi", "Son Gözden Geçirme", "Sonraki Gözden Geçirme"])
    k.baski_alani("YZ Sistem Envanteri", "Durum")
    ys_risk.risk_karti(k, "YZ Sistem Envanteri", ["Devreye Alma Tarihi", "Son Gözden Geçirme", "Sonraki Gözden Geçirme"], ad="Sistem Kartı",
                       ek=[] if ayri else _kart_bilesenleri())
    k.ozet_sayfasi("Özet", "YZ Sistem Envanteri", "Kritiklik",
                   ["Kritik", "Yüksek", "Orta", "Düşük"])
    if not ayri:
        bilesen_sayfasi(k, bilesenler)
    return k.kaydet(cikti)


def kaynak(bilgi: dict, cikti: str, satirlar: list[dict] | None = None, sistemler: list[dict] | None = None) -> str:
    """Buyuk olcekte bilesenlerin ayri dosyasi. sistemler: YZ No, Sistem Adı, Durum."""
    k = _kayit(bilgi, "YZ Kaynak Envanteri", bilgi.get("kod_kaynak", KOD_KAYNAK))
    k.bilgi_sayfasi(
        aciklama="YZ sistemlerini oluşturan bileşenlerin listesi (Ek A.4.2–A.4.6). Sistemlerin kendisi YS-YZ-LS-04'tedir.",
        kullanim_notu="Yeni bileşen eklendiğinde, sürüm değiştiğinde ve yılda en az bir kez güncellenir. Sistemler "
                      "sayfası, kullanımdaki sistemlerde eksik kalan bileşen türünü gösterir.")
    bilesen_sayfasi(k, satirlar)
    bas = ["YZ No", "Sistem Adı", "Durum", "Bileşen Uyarısı"]
    k.sayfa("Sistemler", bas, [[x.get(b, "") for b in bas] for x in sistemler or []], genislikler=[10, 40, 14, 60],
            listeler={"Durum": ["Aktif", "Pilot", "Planlanan", "Emekli"]}, formuller={"Bileşen Uyarısı": bilesen_uyarisi()},
            durum_sutunu="Durum", bos_satir=40, notlar={"YZ No": "YS-YZ-LS-04'teki numara, ad ve durum aynen yazılır."})
    return k.kaydet(cikti)


# ----------------------------------------------------------------------- SoA
def soa(bilgi: dict, cikti: str, uygulanmayan: dict | None = None) -> str:
    haric_kaydi = madde_matrisi.haricler(bilgi.get("profil"), "iso-42001")
    uygulanmayan = {**{n.removeprefix("A."): g for n, g in haric_kaydi.items()}, **(uygulanmayan or {})}
    basliklar = ["Kontrol No", "Kontrol Başlığı", "Uygulanabilir (E/H)",
                 "Dahil Etme Gerekçesi", "İlgili Risk / Etki No", "Uygulama Durumu",
                 "Uygulayan Doküman", "Sorumlu", "Doğrulama / Kanıt",
                 "Hariç Tutma Gerekçesi", "Son Gözden Geçirme"]
    satirlar = []
    proje = madde_matrisi.bildirge_bilgisi(bilgi, "iso-42001")
    for no, baslik, dokuman, kanit in _annex():
        haric = uygulanmayan.get(no)
        kayit = proje.get(f"A.{no}", {})
        satirlar.append([f"A.{no}", baslik, "H" if haric else "E",
                         "" if haric else "Risk ve etki değerlendirmesi sonucu",
                         "", "" if haric else kayit.get("durum", "Planlandı"),
                         "" if haric else kayit.get("dokuman", "" if proje else dokuman), kayit.get("sorumlu", ""),
                         "" if haric else kayit.get("kanit") or kayit.get("beklenen") or kanit, haric or "", bilgi.get("tarih", "")])
    satirlar += [[x["madde"], x["ad"], "E", x["gerekce"], x["risk"], x["durum"], x["dokuman"], x["sorumlu"], x["kanit"], "",
                  bilgi.get("tarih", "")] for x in madde_matrisi.bildirge_ekleri(bilgi, "iso-42001")]
    k = _kayit(bilgi, "Uygulanabilirlik Bildirgesi (SoA)", bilgi.get("kod_soa", "YS-YZ-LS-01"))
    k.bilgi_sayfasi(
        aciklama=("ISO/IEC 42001 Madde 6.1.3 gereği Uygulanabilirlik Bildirgesi. "
                  "Ek A kontrollerinin tamamı listelenmiştir; hariç tutulanlar için "
                  "gerekçe zorunludur."),
        kullanim_notu=("Hariç tutma gerekçesi iki soruyu yanıtlar: kontrol neden uygulanmıyor ve ilgili risk hangi "
                       "başka kontrolle karşılanıyor? Yalnız hazır YZ kullanan kuruluş geliştirme kontrollerini (A.6)"
                       " gerekçesini yazarak hariç tutabilir."))
    k.sayfa("SoA", basliklar, satirlar,
            genislikler=[11, 44, 13, 34, 18, 15, 40, 16, 44, 40, 15],
            listeler={"Uygulanabilir (E/H)": ["E", "H"],
                      "Uygulama Durumu": ["Planlandı", "Uygulanıyor", "Uygulandı",
                                          "Kısmen", "Uygulanmıyor"]},
            durum_sutunu="Uygulama Durumu",
            notlar={"Hariç Tutma Gerekçesi": "Kontrol uygulanmıyorsa ('Uygulanabilir' sütunu H) nedeni yazılır.",
                    "Kontrol No": EK_DISI_NOT})
    k.ozet_sayfasi("Özet", "SoA", "Uygulama Durumu",
                   ["Planlandı", "Uygulanıyor", "Uygulandı", "Kısmen", "Uygulanmıyor"])
    return k.kaydet(cikti)


# ---------------------------------------------------------------------- risk
def risk(bilgi: dict, cikti: str, satirlar: list[dict] | None = None) -> str:
    k = _kayit(bilgi, "YZ Risk Envanteri ve Risk İşleme Planı",
               bilgi.get("kod_risk", "YS-YZ-FR-03"))
    k.bilgi_sayfasi(
        aciklama=("Madde 6.1.2, 6.1.3, 8.2 ve 8.3 kapsamındaki kayıt. Riskin kuruluşa, bireye veya gruba ve "
                  "topluma etkisi ayrı ayrı puanlanır; seviyeyi en yüksek olan belirler. Etkinin ayrıntısı "
                  "YS-YZ-FR-04 Etki Değerlendirmesi'ndedir."),
        kullanim_notu=("Yılda en az bir kez, model güncellemesi ve olay sonrası güncellenir. Ortak kurallar "
                       "YS-PR-01'de, etki ölçütleri YZ risk değerlendirme yöntemindedir."))
    kirilgan = '[Kırılgan Grup]{r}="Evet"'
    geri = "Zarar Geri Çevrilebilir mi"
    agir = "MAX([Bireye / Gruba Etki]{r},[Topluma Etki]{r})>=4"       # yalniz kisi ve toplum etkisi
    donmez = f'AND([{geri}]{{r}}="Hayır",{agir})'
    ys_risk.risk_sayfasi(
        k, "Risk Envanteri", {"Kuruluşa Etki": ys_risk.ETKI_KURULUS, "Bireye / Gruba Etki": ys_risk.ETKI_KISI,
                              "Topluma Etki": ys_risk.ETKI_TOPLUM},
        satirlar=satirlar or [], orta=[("Kırılgan Grup", 10, ys_risk.EVET_HAYIR), (geri, 11, ["Evet", "Kısmen", "Hayır"])],
        sag=[("Risk Kategorisi", 18, ["Model davranışı", "Veri", "Güvenlik", "Şeffaflık", "Bağımlılık",
                                      "Yönetişim", "Uyum", "Kaynak"]), ("ED No", 9, None), *ys_risk.OZEL_SUTUNLAR],
        kontrol="Planlanan Kontroller (Ek A)", yukselt=f"OR({kirilgan},{donmez})", eksik=f'AND([{geri}]{{r}}="",{agir})',
        nedenler=[(kirilgan, "Kırılgan grup. "), (donmez, "Zarar geri çevrilemez. ")],
        uyarilar=[(f'AND([{geri}]{{r}}="",{agir})', "Zararın geri çevrilip çevrilemeyeceği yazılmamış."), *ys_risk.ozel_uyarilar()],
        makam=("Belirlenen yönetim", "Üst yönetim"),
        notlar={**ys_risk.OZEL_NOTLAR,
                geri: "Bireye veya topluma etki 4 ya da 5 ise yanıtlanır. Hayır seçilirse seviye bir basamak yükselir; "
                      "kırılgan grupla birlikte de toplam bir basamaktır.",
                "Kabul Makamı": "Belirlenen yönetimin hangi rol olduğu YZ risk değerlendirme yönteminde yazar.",
                "Kaynak No": "Envanterdeki YZ numarası.",
                "Risk Kategorisi": "Ek C potansiyel YZ risk kaynaklarını listeler.",
                "ED No": "Risk bir etki değerlendirmesinden geldiyse numarası: ED-YZ-01 (YS-YZ-FR-04)."})
    return k.kaydet(cikti)


# ----------------------------------------------------------------------- etki
# Kisi alanlari B.5.4 ve B.5.2, toplum alanlari B.5.5 konularidir; adlar bizim anlatimimizdir.
ETKI_ALANLARI = [
    "Kişi: Adillik ve ayrımcılık", "Kişi: Hesap verebilirlik", "Kişi: Şeffaflık ve açıklanabilirlik",
    "Kişi: Güvenlik ve mahremiyet", "Kişi: Emniyet ve sağlık", "Kişi: Maddi sonuçlar", "Kişi: Erişilebilirlik",
    "Kişi: İnsan hakları", "Kişi: Hukuki durum ve yaşam olanakları", "Kişi: Bedensel ve ruhsal iyilik",
    "Toplum: Çevre", "Toplum: Ekonomi", "Toplum: Kamu yönetimi ve seçimler", "Toplum: Halk sağlığı ve emniyeti",
    "Toplum: Kültür ve değerler"]
# Uygulanmayan toplum alanlari tek satirda toplanir; her alanin adi ve nedeni "Ekonomi: ..." biciminde yazilir.
ORTAK_TOPLUM = "Toplum: Uygulanmayan alanlar"
YZ_ETKI_SUTUNLARI = [
    ("ED No", 11), ("YZ No", 8), ("Etki Alanı", 20), ("Etkilenen Taraf", 18), ("Kırılgan Grup mu", 10), ("Fayda", 23),
    ("Potansiyel Olumsuz Etki", 34), ("Şiddet (1-5)", 9), ("Olasılık (1-5)", 9), ("Tersine Çevrilebilir mi", 12), ("Öncelik", 10),
    ("Azaltıcı Önlem", 32), ("Kalan Şiddet", 9), ("Kalan Olasılık", 9), ("Kalan Öncelik", 10), ("Risk No", 12),
    ("Uyarı", 36), ("Öncelik Gerekçesi", 32), ("Nasıl Ortaya Çıkar", 40),
    *((b, g) for b, g, _ in ys_risk.OZEL_SUTUNLAR), ("İzleme Metriği", 30), ("İzleme Sıklığı", 15), ("Durum", 12)]
YZ_DEG_SUTUNLARI = [
    ("ED No", 11), ("YZ No", 8), ("Kullanım Amacı", 28), ("Öngörülebilir Amaç Dışı Kullanım", 28), ("Sistemin Karmaşıklığı", 25),
    ("İnsanın Rolü", 25), ("İlgili Kişi Grupları", 22), ("İstihdam ve Beceriye Etki", 26), ("Kalan En Yüksek Seviye", 11),
    ("Sonuç", 18), ("Onaylayan", 14), ("Onay Tarihi", 11), ("Sonraki Gözden Geçirme", 12),
    ("Uyarı", 40), ("Yazılmayan Etki Alanları", 40), ("Sistem Adı", 24), ("Yenileme Nedeni", 20), ("Değişen Bileşen (BL No)", 14),
    ("İlgili ED No", 13), ("Etkilenen Kişilere Bilgi", 32), ("Değerlendiren", 18), ("Değerlendirme Tarihi", 14),
    ("Koşul, Bitiş Tarihi ve Durdurma", 40), ("Kaydın Saklama Süresi", 14), ("Durum", 14)]


def _sirali(basliklar: list[str], satirlar: list[dict] | None) -> list[list]:
    """{baslik: deger} satirlari; Sıra sutunu kendiliginden numaralanir."""
    return [[i if b == "Sıra" else x.get(b, "") for b in basliklar] for i, x in enumerate(satirlar or [], start=1)]


def etki(bilgi: dict, cikti: str, satirlar: list[dict] | None = None, degerlendirmeler: list[dict] | None = None,
         hatalar: list[dict] | None = None, gozetim: list[dict] | None = None, adillik: list[dict] | None = None) -> str:
    """satirlar: Etkiler, degerlendirmeler: Değerlendirme, hatalar: Öngörülebilir Hatalar, gozetim, adillik ({baslik: deger})."""
    k = _kayit(bilgi, "YZ Sistemi Etki Değerlendirmesi", bilgi.get("kod_etki", "YS-YZ-FR-04"))
    k.bilgi_sayfasi(
        aciklama="YZ sisteminin kişilere, kişi gruplarına ve topluma yararını ve zararını gösteren kayıt (Madde 6.1.4, 8.4 ve "
                 "Ek A.5). Sistem doğru çalışırken de birine zarar verebilir; bu kayıt onu arar.",
        kullanim_notu="1) Her sistem için Değerlendirme sayfasında bir ED-YZ numarası açılır. 2) Etkiler sayfasında her alan "
                      "yazılır; alan uygulanmıyorsa nedeni belirtilir. 3) Olabilecek hatalar ve insan gözetimi "
                      "doldurulur. Tasarım aşamasında başlar; model, veri, amaç veya kullanıcı grubu değişince ve olaydan sonra "
                      "yenilenir. Kişisel veri de işleniyorsa gizlilik etki değerlendirmesi ayrıca yapılır.")
    kirilgan = '[Kırılgan Grup mu]{r}="Evet"'
    s1 = ys_risk.S_ETKI

    def donmez(siddet: str) -> str:
        return f'AND([Tersine Çevrilebilir mi]{{r}}="Hayır",N([{siddet}]{{r}})>=4)'

    etki_bas = [b for b, _ in YZ_ETKI_SUTUNLARI]
    bas = [b for b, _ in YZ_DEG_SUTUNLARI]
    ed, alan, zarar = (ys_risk.aralik("Etkiler", etki_bas, b) for b in ("ED No", "Etki Alanı", "Potansiyel Olumsuz Etki"))

    def satir_sayisi(a: str) -> str:
        sayi = f'COUNTIFS({ed},[ED No]{{r}},{alan},"{a}")'
        if a.startswith("Toplum: "):
            sayi += f'+COUNTIFS({ed},[ED No]{{r}},{alan},"{ORTAK_TOPLUM}",{zarar},"*{a.removeprefix("Toplum: ")}:*")'
        return sayi

    yazilmayan = "&".join(f'IF({satir_sayisi(a)}=0,"{a}"&"; ","")' for a in ETKI_ALANLARI)
    sorulan = ["Kullanım Amacı", "Öngörülebilir Amaç Dışı Kullanım", "Sistemin Karmaşıklığı", "İnsanın Rolü", "İlgili Kişi Grupları",
               "İstihdam ve Beceriye Etki", "Kaydın Saklama Süresi"]
    bos = ",".join(f'[{b}]{{r}}=""' for b in sorulan)
    k.sayfa("Değerlendirme", bas, [[x.get(b, "") for b in bas] for x in degerlendirmeler or []],
            genislikler=[g for _, g in YZ_DEG_SUTUNLARI],
            listeler={"Sonuç": ["Kullanılabilir", "Önlem tamamlanınca kullanılabilir", "Kullanılamaz"],
                      "Yenileme Nedeni": ["İlk değerlendirme", "Bileşen değişti", "Amaç değişti", "Kullanıcı grubu değişti",
                                          "Olay sonrası", "Periyodik gözden geçirme"],
                      "Durum": ["Taslak", "Tamamlandı", "Gözden geçirilecek"]},
            formuller={"Kalan En Yüksek Seviye": ys_risk.en_yuksek_formulu("Etkiler", etki_bas),
                       "Yazılmayan Etki Alanları": f'=IF([ED No]{{r}}="","",IFERROR(LEFT({yazilmayan},LEN({yazilmayan})-2),""))',
                       "Uyarı": ys_risk.uyari_formulu("ED No", [
                           (f"OR({bos})", "Bir veya daha çok başlık boş; uygulanmıyorsa nedeni yazılır."),
                           ('[Yazılmayan Etki Alanları]{r}<>""', "Etkiler sayfasında yazılmayan alan var."),
                           ('AND([Yenileme Nedeni]{r}="Bileşen değişti",[Değişen Bileşen (BL No)]{r}="")', "BL No yazılmamış."),
                           ('AND([Sonuç]{r}<>"",[Onay Tarihi]{r}="")', "Onay tarihi yok."),
                           ('AND([Sonuç]{r}="Önlem tamamlanınca kullanılabilir",[Koşul, Bitiş Tarihi ve Durdurma]{r}="")',
                            "Koşul, bitiş tarihi ve durdurma koşulu yazılmamış."),
                           ('AND([Sonuç]{r}="Kullanılabilir",[Kalan En Yüksek Seviye]{r}="Yüksek")',
                            "Kalan seviye Yüksek iken sonuç Kullanılabilir olamaz.")])},
            durum_sutunu="Durum", bos_satir=20,
            notlar={"ED No": "ED-YZ-01, ED-YZ-02. Gizlilik etki değerlendirmesinin numarası ayrıdır (ED-KV-01).",
                    "Öngörülebilir Amaç Dışı Kullanım": "Yasak olmayan ama beklenebilecek sapma. Örnek: öğretmen, öneri "
                                                         "puanını doğrudan not olarak girer.",
                    "Sistemin Karmaşıklığı": "Sonucun nasıl oluştuğu açıklanabiliyor mu? Örnek: hazır dil modeli; neden bu "
                                             "yanıtı verdiği ayrıntılı açıklanamaz, bu yüzden yanıtlar örneklemle okunur.",
                    "İnsanın Rolü": "Sistem insanın kararını mı hazırlıyor, yerine mi geçiyor? Son sözü kim söylüyor?",
                    "İlgili Kişi Grupları": "Sistemin sonucu kimleri etkiliyor? Yaş, engellilik, dil ve iş ilişkisi ayrı düşünülür.",
                    "İstihdam ve Beceriye Etki": "Çalışanın işi nasıl değişiyor, hangi bilgi gerekiyor? Etki yoksa nedeni yazılır.",
                    "Kalan En Yüksek Seviye": "Formül. Etkiler sayfasındaki kalan önceliklerin en yükseği.",
                    "Yazılmayan Etki Alanları": "Formül. Etkiler sayfasında bu değerlendirme için satırı olmayan alanlar.",
                    "Etkilenen Kişilere Bilgi": "Kişiye ne, nerede söyleniyor? İtirazını nereye yapıyor?",
                    "İlgili ED No": "Kişisel veri işleniyorsa gizlilik etki değerlendirmesinin numarası: ED-KV-01.",
                    "Koşul, Bitiş Tarihi ve Durdurma": "Sistem koşulla kullanılacaksa üç şey yazılır: kimler kullanacak, hangi "
                                                       "tarihe kadar, ne olursa kapatılacak. Örnek: üç okul, 31.03.2027, bir "
                                                       "kişi zarar görürse aynı gün kapatılır.",
                    "Kaydın Saklama Süresi": "Bu değerlendirmenin ne kadar süre saklanacağı. Verinin saklama süresi değildir."})
    ys_risk.sutun_bicimi(k, "Değerlendirme", ["Onay Tarihi", "Sonraki Gözden Geçirme", "Değerlendirme Tarihi"])
    ys_risk.seviye_renklendir(k, "Değerlendirme", ["Kalan En Yüksek Seviye"])
    k.baski_alani("Değerlendirme", "Sonraki Gözden Geçirme")

    k.sayfa("Etkiler", etki_bas, [[x.get(b, "") for b in etki_bas] for x in satirlar or []],
            genislikler=[g for _, g in YZ_ETKI_SUTUNLARI],
            listeler={**ys_risk.ETKI_LISTELERI, "Etki Alanı": [*ETKI_ALANLARI, ORTAK_TOPLUM],
                      "Tersine Çevrilebilir mi": ["Evet", "Kısmen", "Hayır"]},
            formuller=ys_risk.etki_formulleri(
                lambda siddet: f"OR({kirilgan},{donmez(siddet)})", [(kirilgan, "Kırılgan grup. "), (donmez(s1), "Zarar geri çevrilemez. ")],
                eksik=lambda siddet: f'AND(N([{siddet}]{{r}})>=4,[Tersine Çevrilebilir mi]{{r}}="")'),
            durum_sutunu="Durum", bos_satir=90,
            notlar={**ys_risk.ETKI_NOTLARI,
                    "Etki Alanı": "Kişiyle ilgili her alan ayrı satırdır; uygulanmıyorsa Potansiyel Olumsuz Etki sütununa "
                                  "'Uygulanmıyor' ve nedeni yazılır, puan verilmez. Uygulanmayan toplum alanları tek satırda, "
                                  "'Toplum: Uygulanmayan alanlar' seçilerek toplanır. Örnek: 'Ekonomi: iki kişilik ekip kullanır; iş sayısı "
                                  "değişmez.'",
                    "Etkilenen Taraf": "Sistemin sonucundan etkilenen kişi veya grup. Sistemi kullanan kişiden farklı olabilir.",
                    "Tersine Çevrilebilir mi": "Zarar geri alınabilir mi? Şiddet 4 veya 5 iken Hayır seçilirse öncelik bir "
                                               "basamak yükselir. Örnek: haksız yere elenen aday işi kaçırır.",
                    "Fayda": "Sistemin bu kişilere sağladığı yarar; zararla birlikte değerlendirilir.",
                    "İzleme Metriği": "Zararın görülüp görülmediğini gösteren ölçü. Sistemin doğruluk ölçüsünden ayrıdır."})
    ys_risk.seviye_renklendir(k, "Etkiler", ["Öncelik", "Kalan Öncelik"])
    ys_risk.sutun_bicimi(k, "Etkiler", (), [s1, ys_risk.O_ETKI, "Kalan Şiddet", "Kalan Olasılık"])
    k.baski_alani("Etkiler", "Risk No")
    hata_bas = ["ED No", "YZ No", "Hata", "Nasıl Ortaya Çıkar", "Etkilenen Taraf", "Nasıl Fark Edilir", "Azaltıcı Önlem", "BL No",
                "Risk No", "Durum"]
    k.sayfa("Öngörülebilir Hatalar", hata_bas, [[x.get(b, "") for b in hata_bas] for x in hatalar or []],
            genislikler=[11, 8, 34, 40, 20, 34, 38, 10, 12, 10], listeler={"Durum": ys_risk.DURUM}, durum_sutunu="Durum", bos_satir=30,
            notlar={"Hata": "Sistem nasıl yanlış çalışabilir? Örnek: sağlayıcı modeli haber vermeden değiştirir.",
                    "BL No": "Hatanın çıktığı bileşen (YS-YZ-LS-04, Sistem Bileşenleri).",
                    "Risk No": "Hata risk formuna taşındıysa satır numarası."})
    goz_bas = ["Sıra", "YZ No", "Gözetim Rolü", "Gözeten Kişi/Birim", "Hangi Eşikte Devreye Girer", "Karara Müdahale Yetkisi",
               "İhtiyaç Duyulan Bilgi", "Müdahale Süresi", "Sistemi Durdurma Yetkisi", "Eğitim Durumu", "Müdahale Oranı (izleme)",
               "Son Gözden Geçirme"]
    k.sayfa("İnsan Gözetimi", goz_bas, _sirali(goz_bas, gozetim), genislikler=[7, 9, 20, 24, 30, 30, 30, 14, 15, 13, 38, 13],
            listeler={"Sistemi Durdurma Yetkisi": ["Var", "Yok", "Üst onayla"],
                      "Eğitim Durumu": ["Tamamlandı", "Planlandı", "Yok"]},
            bos_satir=25,
            notlar={"Hangi Eşikte Devreye Girer": "Kişinin işe ne zaman karıştığı. Örnek: her öneride, haftada 50 yanıtta, "
                                                  "fark 20 puanı geçince.",
                    "İhtiyaç Duyulan Bilgi": "Gözeten kişinin sonucu sorgulayabilmesi için görmesi gereken bilgi.",
                    "Müdahale Oranı (izleme)": "Gözeten kişinin sonucu değiştirdiği işlerin oranı. Hiç değiştirilmiyorsa "
                                                "gözetimin gerçekten yapılıp yapılmadığı araştırılır."})
    ys_risk.sutun_bicimi(k, "İnsan Gözetimi", ["Son Gözden Geçirme"])
    ad_bas = ["Sıra", "YZ No", "Seçilen Metrik", "Seçim Gerekçesi", "Kabul Edilen Ödünleşim", "Karşılaştırılan Gruplar",
              "Ölçüm Yöntemi", "Hedef Eşik", "Son Ölçüm Değeri", "Ölçüm Tarihi", "Sonuç", "Aksiyon"]
    k.sayfa("Adillik Ölçümleri", ad_bas, _sirali(ad_bas, adillik), genislikler=[7, 15, 26, 40, 40, 30, 30, 14, 17, 14, 14, 34],
            listeler={"Seçilen Metrik": ["Demografik parite", "Eşit fırsat",
                                          "Eşitlenmiş olasılıklar", "Kalibrasyon", "Diğer"],
                      "Sonuç": ["Uygun", "Sapma var", "Ölçülmedi"]},
            durum_sutunu="Sonuç", bos_satir=25,
            notlar={"Seçilen Metrik": "Sistem kişiler hakkında puan, sıra veya seçim üretiyorsa doldurulur; üretmiyorsa sayfa boş kalır. "
                                      "Demografik parite: gruplar aynı oranda olumlu sonuç alıyor mu? Eşit fırsat: hak edenler her "
                                      "grupta aynı oranda geçiyor mu? Eşitlenmiş olasılıklar: hata oranı gruplarda aynı mı? "
                                      "Kalibrasyon: aynı puan her grupta aynı anlama geliyor mu?",
                    "Seçim Gerekçesi": "Adilliğin tek bir ölçüsü yoktur, bazı ölçüler birbiriyle çelişir. Bu ölçünün neden "
                                        "seçildiği yazılır.",
                    "Son Ölçüm Değeri": "Ölçümü kuruluş yapar. Ölçülmediyse alan boş kalır ve Sonuç sütununda 'Ölçülmedi' "
                                        "seçilir."})
    ys_risk.sutun_bicimi(k, "Adillik Ölçümleri", ["Ölçüm Tarihi"])
    ys_risk.risk_karti(k, "Değerlendirme", ["Onay Tarihi", "Sonraki Gözden Geçirme", "Değerlendirme Tarihi"],
                       ad="Değerlendirme Kartı", ek=ys_risk.zarar_satirlari("Etkiler", etki_bas))
    ys_risk.matris_sayfasi(k, {"Bireye / Gruba Etki": ys_risk.ETKI_KISI, "Topluma Etki": ys_risk.ETKI_TOPLUM})
    return k.kaydet(cikti)


# ----------------------------------------------------------------------- veri
def veri(bilgi: dict, cikti: str, satirlar: list[dict] | None = None, kalite: list[dict] | None = None) -> str:
    k = _kayit(bilgi, "Veri Kaynakları ve Köken Envanteri", bilgi.get("kod_veri", "YS-YZ-LS-03"))
    k.bilgi_sayfasi(
        aciklama="Yapay zekâ sistemlerinde kullanılan veri setleri: nereden geldi, hangi izinle kullanılıyor, kalitesi nasıl ölçülüyor (Ek A.4.3, A.7.3–A.7.6).",
        kullanim_notu=("'Köken' ve 'Kullanım İzni / Lisans' sütunları A.7.5'in kanıtıdır. "
                       "Telifli, kazınmış veya belirsiz kaynaklı veri bu tabloda açığa çıkar."))
    sutunlar = [("Veri Seti No", 9), ("Veri Seti Adı", 22), ("YZ No", 9), ("Veri Kategorisi", 13), ("Kullanım Amacı", 26),
                ("Kaynak Türü", 17), ("Köken (nereden, nasıl elde edildi)", 36), ("Kullanım İzni / Lisans", 26), ("Kişisel Veri", 11),
                ("Bilinen Yanlılık", 34), ("Saklama Süresi", 16), ("Veri Sahibi", 18), ("Durum", 11),
                ("Hukuki Dayanak", 24), ("Hacim", 14), ("Zaman Aralığı", 16), ("Son Güncelleme", 13),
                ("Temsil Edicilik Değerlendirmesi", 34), ("Ön İşleme / Hazırlama Adımları", 40), ("Etiketleme Yöntemi", 26),
                ("Kalite Puanı", 13), ("İmha Yöntemi", 22), ("Son Doğrulama", 15)]
    bas = [b for b, _ in sutunlar]
    k.sayfa("Veri Kaynakları", bas, [[x.get(b, "") for b in bas] for x in satirlar or []],
            genislikler=[g for _, g in sutunlar],
            listeler={"Veri Kategorisi": ["Eğitim", "Doğrulama", "Test", "Üretim", "Birden çok"],
                      "Kaynak Türü": ["Kurum içi üretim", "Müşteri verisi", "Satın alınan",
                                       "Açık kaynak / kamu", "Web'den toplanan", "Sentetik",
                                       "Üçüncü taraf sağlayıcı"],
                      "Kişisel Veri": ["Yok", "Var", "Özel nitelikli var"],
                      "Durum": ["Planlanan", "Aktif", "Arşiv", "İmha edildi"]},
            durum_sutunu="Durum", bos_satir=40,
            notlar={"Veri Seti No": "VS-01, VS-02. Sistem Bileşenleri sayfasındaki veri satırı bu numaraya bağlanır.",
                    "Veri Kategorisi": "Verinin hangi aşamada kullanıldığı. Hazır model kullanan firmada çoğunlukla Üretim'dir.",
                    "Köken (nereden, nasıl elde edildi)":
                    "A.7.5 veri kökenini ister: verinin nereden geldiği, hangi izinle "
                    "kullanıldığı, yaşam döngüsü boyunca nasıl izlendiği.",
                    "Bilinen Yanlılık": "Veride eksik temsil edilen grup, geçmişteki ayrımcılığın izi veya örnekleme "
                                        "hatası var mı? Bilinmiyorsa 'değerlendirilmedi' yazılır."})
    tarihler = ["Son Güncelleme", "Son Doğrulama"]
    ys_risk.sutun_bicimi(k, "Veri Kaynakları", tarihler)
    k.baski_alani("Veri Kaynakları", "Durum")
    ys_risk.risk_karti(k, "Veri Kaynakları", tarihler, ad="Veri Seti Kartı")
    kal_bas = ["Sıra", "Veri Seti No", "Kalite Boyutu", "Kriter", "Ölçüm Yöntemi", "Hedef", "Ölçülen Değer", "Ölçüm Tarihi",
               "Sonuç", "Aksiyon"]
    boyutlar = ["Doğruluk", "Tamlık", "Tutarlılık", "Güncellik", "Temsil edicilik", "Dengelilik", "Etiket kalitesi", "Tekrarsızlık"]
    k.sayfa("Veri Kalitesi (A.7.4)", kal_bas, _sirali(kal_bas, kalite or [{"Kalite Boyutu": b} for b in boyutlar]),
            genislikler=[7, 15, 22, 34, 30, 14, 15, 14, 14, 34],
            listeler={"Sonuç": ["Uygun", "Sapma var", "Ölçülmedi"]},
            durum_sutunu="Sonuç", bos_satir=20)
    ys_risk.sutun_bicimi(k, "Veri Kalitesi (A.7.4)", ["Ölçüm Tarihi"])
    return k.kaydet(cikti)


def saglayici(bilgi: dict, cikti: str, satirlar: list[dict] | None = None, musteriler: list[dict] | None = None) -> str:
    k = _kayit(bilgi, "Üçüncü Taraf ve Model Sağlayıcı Envanteri",
               bilgi.get("kod_sag", "YS-YZ-LS-06"))
    k.bilgi_sayfasi(aciklama="Yapay zekâ bileşenini sağlayan firmalar ve sistemi kullanan müşterilerle iş paylaşımı (Ek A.10.2–A.10.4).",
                    kullanim_notu="Hangi işi kuruluş, hangisini sağlayıcı yapıyor? Örnek: hata bildirimini kuruluş "
                                  "açar, modeli sağlayıcı düzeltir (A.10.2).")
    sutunlar = [("Sağlayıcı No", 10), ("Sağlayıcı", 20), ("Sağlanan YZ Bileşeni", 20), ("YZ No", 11),
                ("Sorumluluk Paylaşımı (A.10.2)", 40), ("Veri Kullanım Şartları", 32), ("Sürüm Değişikliği Bildirimi", 22),
                ("Değerlendirme Sonucu", 15), ("Çıkış Stratejisi", 34), ("Sorumlu", 18), ("Durum", 14),
                ("Şart, Sorumlu ve Tarih", 34), ("Sözleşme No", 14), ("Sağlayıcının Beyanları", 34), ("Model Kartı / Teknik Doküman Var mı", 24),
                ("Değerlendirme Tarihi", 16)]
    bas = [b for b, _ in sutunlar]
    k.sayfa("Sağlayıcılar", bas, [[x.get(b, "") for b in bas] for x in satirlar or []], genislikler=[g for _, g in sutunlar],
            listeler={"Model Kartı / Teknik Doküman Var mı": ["Var", "Kısmen", "Yok"],
                      "Değerlendirme Sonucu": ["Uygun", "Şartlı uygun", "Uygun değil"],
                      "Durum": ["Aktif", "Değerlendirmede", "Sonlandırıldı"]},
            durum_sutunu="Durum", bos_satir=25,
            notlar={"Şart, Sorumlu ve Tarih": "Sonuç Şartlı uygun ise ne eksik, kim ne zamana kadar tamamlayacak?",
                    "Sağlayıcı No": "SG-01, SG-02. Sistem Bileşenleri sayfasındaki bileşen bu numaraya bağlanır.",
                    "Çıkış Stratejisi": "Sağlayıcı hizmeti sonlandırırsa veya modeli "
                                         "değiştirirse ne olacak? Bağımlılık riski buradan yönetilir."})
    ys_risk.sutun_bicimi(k, "Sağlayıcılar", ["Değerlendirme Tarihi"])
    k.baski_alani("Sağlayıcılar", "Durum")
    ys_risk.risk_karti(k, "Sağlayıcılar", ["Değerlendirme Tarihi"], ad="Sağlayıcı Kartı")
    mus_bas = ["Müşteri Grubu", "YZ No", "Müşterinin Yapacağı", "Kuruluşun Yapacağı", "Yasak Kullanım", "Nerede Bildirildi", "Son Kontrol"]
    k.sayfa("Müşteri Sorumlulukları", mus_bas, [[x.get(b, "") for b in mus_bas] for x in musteriler or []],
            genislikler=[24, 12, 44, 44, 40, 28, 14], bos_satir=15,
            notlar={"Müşteri Grubu": "Kuruluş YZ sistemini müşterisine sunuyorsa doldurulur (A.10.4). Sunmuyorsa boş kalır.",
                    "Müşterinin Yapacağı": "Örnek: çalışanlarına sistemi önceden duyurur, itirazı 5 iş günü bekler.",
                    "Nerede Bildirildi": "Sözleşme maddesi veya kullanım kılavuzu."})
    ys_risk.sutun_bicimi(k, "Müşteri Sorumlulukları", ["Son Kontrol"])
    return k.kaydet(cikti)


def olay(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "YZ Olay Kayıt Defteri", bilgi.get("kod_olay", "YS-YZ-FR-12"))
    k.bilgi_sayfasi(aciklama="Ek A.8.4 kapsamındaki kayıt.",
                    kullanim_notu="Nedenin veri, model, süreç, insan veya ortam kaynaklı olduğu seçilir. Aynı hata "
                                  "modelden de yanlış veriden de çıkabilir; alınacak önlem buna göre değişir.")
    k.sayfa("YZ Olayları",
            ["Olay No", "Tarih", "YZ No", "Olay Tipi", "Bildiren",
             "Olay Tanımı", "Etkilenen Taraf", "Etki Şiddeti", "Acil Müdahale",
             "Kök Neden Katmanı", "Kök Neden Analizi", "Kalıcı Çözüm",
             "Kullanıcılara Bildirim (A.8.4)", "Dış Bildirim Gerekti mi",
             "İlgili DÖF No", "Etki Değerlendirmesi Güncellendi mi",
             "Kapanış Tarihi", "Durum"],
            [], genislikler=[10, 13, 15, 24, 20, 44, 26, 14, 34, 20, 44, 40, 30, 20,
                             14, 26, 14, 12],
            listeler={"Olay Tipi": ["Hatalı çıktı", "Yanlılık tespiti", "Halüsinasyon",
                                     "Veri sızıntısı", "Güvenlik ihlali", "Model kayması",
                                     "Amaç dışı kullanım", "Erişilebilirlik", "Diğer"],
                      "Etki Şiddeti": ["Kritik", "Yüksek", "Orta", "Düşük"],
                      "Kök Neden Katmanı": ["Veri", "Model", "Süreç", "İnsan", "Ortam", "Karma"],
                      "Dış Bildirim Gerekti mi": ["Evet", "Hayır"],
                      "Etki Değerlendirmesi Güncellendi mi": ["Evet", "Hayır", "Gerekmedi"],
                      "Durum": ["Açık", "Devam", "Kapalı"]},
            durum_sutunu="Durum", bos_satir=40)
    return k.kaydet(cikti)


def endise(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Endişe Bildirim Kayıt Formu", bilgi.get("kod_end", "YS-YZ-FR-13"))
    k.bilgi_sayfasi(
        aciklama="Ek A.3.3 gereği: çalışanların YZ sistemleriyle ilgili endişelerini "
                 "bildirebileceği mekanizmanın kaydı.",
        kullanim_notu=("Bildirimi yapan çalışan bu nedenle işinde zarar görmez. Kimliğinin nasıl gizleneceği ve kaç "
                       "günde yanıt alacağı yazılır."))
    k.sayfa("Endişe Bildirimleri",
            ["Bildirim No", "Tarih", "Kanal", "Gizlilik Talebi", "YZ No",
             "Endişe Konusu", "Endişe Tanımı", "İlk Değerlendirme", "Sorumlu",
             "İncelemenin Sonucu", "Alınan Aksiyon", "Bildirene Geri Dönüş Tarihi",
             "İlgili DÖF / Etki Değerlendirmesi", "Kapanış", "Durum"],
            [], genislikler=[12, 13, 20, 16, 15, 24, 50, 34, 18, 40, 40, 20, 30, 14, 12],
            listeler={"Kanal": ["Yüz yüze", "E-posta", "Anonim form", "Yönetici", "Etik hattı"],
                      "Gizlilik Talebi": ["Evet", "Hayır"],
                      "Endişe Konusu": ["Adillik", "Mahremiyet", "Güvenlik", "Şeffaflık",
                                         "Amaç dışı kullanım", "Veri kalitesi", "Diğer"],
                      "Durum": ["Açık", "İncelemede", "Kapalı"]},
            durum_sutunu="Durum", bos_satir=25)
    return k.kaydet(cikti)


def dof(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Uygunsuzluk ve Düzeltici Faaliyet Takip Formu",
               bilgi.get("kod_dof", "YS-FR-04"))
    k.bilgi_sayfasi(aciklama="Madde 10.2 kapsamındaki kayıt.")
    k.sayfa("DÖF Takip",
            ["DÖF No", "Tespit Tarihi", "Kaynak", "Uygunsuzluk Tanımı", "İlgili Madde",
             "Sınıf", "Acil Düzeltme", "Kök Neden Katmanı",
             "Kök Neden Analizi (yöntem + sonuç)", "Benzer Uygunsuzluk Taraması",
             "Düzeltici Faaliyet", "Sorumlu", "Termin", "Tamamlanma",
             "Etkinlik Doğrulama Yöntemi", "Doğrulama Tarihi", "Doğrulayan",
             "YZYS Değişikliği Gerekti mi", "Durum", "Etkilediği Risk No"],
            [], genislikler=[10, 13, 22, 44, 14, 12, 34, 20, 44, 30, 44, 16, 12, 14,
                             34, 16, 16, 24, 12, 16],
            listeler={"Kaynak": ["İç tetkik", "Dış tetkik", "YZ olayı", "Endişe bildirimi",
                                  "Etki değerlendirmesi", "İzleme/ölçme", "YGG", "Diğer"],
                      "Sınıf": ["Majör", "Minör", "Gözlem"],
                      "Kök Neden Katmanı": ["Veri", "Model", "Süreç", "İnsan", "Ortam", "Karma"],
                      "YZYS Değişikliği Gerekti mi": ["Evet", "Hayır"],
                      "Durum": ["Açık", "Devam", "Kapalı"]},
            durum_sutunu="Durum", bos_satir=40)
    k.ozet_sayfasi("Özet", "DÖF Takip", "Durum", ["Açık", "Devam", "Kapalı"])
    return k.kaydet(cikti)


def zincir(bilgi: dict, cikti: str) -> str:
    """42001'e ozgu cift zincir kontrolu: her sistem hem risk hem etki zincirinde olmali."""
    k = _kayit(bilgi, "Çift Zincir Kontrolü", bilgi.get("kod_zin", "YS-YZ-FR-15"))
    k.bilgi_sayfasi(
        aciklama=("Envanterdeki her sistemin risk ve etki kayıtlarının tamamlanıp tamamlanmadığını gösterir. Denetçi "
                  "bir sistem seçer ve iki tarafın kayıtlarına da bakar."),
        kullanim_notu="'EKSİK' yazan tarafta hangi kaydın olmadığına bakın ve o kaydı tamamlayın.")
    k.sayfa("Çift Zincir",
            ["YZ No", "Sistem Adı", "Envanterde var mı", "Bileşenleri kayıtlı mı",
             "Risk kaydı var mı", "Risk işleme kararı var mı", "SoA'ya bağlı mı",
             "Risk Zinciri",
             "Etki değerlendirmesi var mı", "Azaltıcı önlem tanımlı mı",
             "İzleme metriği var mı", "Şeffaflık taahhüdü var mı",
             "Kişisel veri varsa ED-KV kaydı var mı", "Etki Zinciri",
             "Eksik Halka", "Aksiyon"],
            [], genislikler=[11, 30, 16, 16, 15, 20, 15, 14, 22, 22, 18, 20, 22, 14, 26, 40],
            listeler={"Kişisel veri varsa ED-KV kaydı var mı": ["Evet", "Hayır", "Gerekmiyor"],
                      **{x: ["Evet", "Hayır", "Kısmen"] for x in
                      ["Envanterde var mı", "Bileşenleri kayıtlı mı", "Risk kaydı var mı", "Risk işleme kararı var mı",
                       "SoA'ya bağlı mı", "Etki değerlendirmesi var mı",
                       "Azaltıcı önlem tanımlı mı", "İzleme metriği var mı",
                       "Şeffaflık taahhüdü var mı"]}},
            formuller={
                "Risk Zinciri": '=IF(COUNTIF([Envanterde var mı]{r}:[SoA\'ya bağlı mı]{r},'
                                '"Evet")=5,"OK",IF(COUNTBLANK([Envanterde var mı]{r}:'
                                '[SoA\'ya bağlı mı]{r})=5,"","EKSİK"))',
                "Etki Zinciri": '=IF(COUNTBLANK({0})=5,"",IF(COUNTIF({0},"Evet")+COUNTIF({0},"Gerekmiyor")=5,"OK","EKSİK"))'
                .replace("{0}", "[Etki değerlendirmesi var mı]{r}:[Kişisel veri varsa ED-KV kaydı var mı]{r}")},
            bos_satir=40)
    return k.kaydet(cikti)


def politika_uyum(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Politika Uyum Matrisi", bilgi.get("kod_pol", "YS-YZ-LS-08"))
    k.bilgi_sayfasi(
        aciklama="Ek A.2.3 gereği YZ politikasının diğer kurumsal politikalarla uyumu.",
        kullanim_notu="Çelişki tespit edilirse hangi politikanın güncelleneceği karara bağlanır.")
    k.sayfa("Politika Uyumu",
            ["Sıra", "İlgili Kurumsal Politika", "Sahibi", "Kesişim Konusu",
             "YZ Politikasındaki İlke", "Diğer Politikadaki Hüküm", "Uyum Durumu",
             "Çelişki Açıklaması", "Karar", "Sorumlu", "Termin", "Durum"],
            [["1", "Bilgi Güvenliği Politikası", "", "", "", "", "", "", "", "", "", ""],
             ["2", "Kişisel Verilerin Korunması Politikası", "", "", "", "", "", "", "", "", "", ""],
             ["3", "Etik Kurallar / Davranış Kuralları", "", "", "", "", "", "", "", "", "", ""],
             ["4", "Kalite Politikası", "", "", "", "", "", "", "", "", "", ""],
             ["5", "Satın Alma / Tedarikçi Politikası", "", "", "", "", "", "", "", "", "", ""],
             ["6", "İnsan Kaynakları Politikası", "", "", "", "", "", "", "", "", "", ""]],
            genislikler=[7, 34, 18, 30, 40, 40, 14, 40, 30, 18, 12, 12],
            listeler={"Uyum Durumu": ["Uyumlu", "Çelişki var", "Boşluk var", "Değerlendirilmedi"],
                      "Durum": ["Açık", "Devam", "Kapalı"]},
            durum_sutunu="Durum", bos_satir=15)
    return k.kaydet(cikti)


def dokuman_listesi(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Doküman Ana Listesi", bilgi.get("kod_dok", "YS-FR-05"))
    k.bilgi_sayfasi(aciklama="Madde 7.5.3 gereği dokümante bilgilerin kontrol listesi.")
    k.sayfa("İç Dokümanlar",
            ["Doküman No", "Doküman Adı", "Tip", "Revizyon", "Yayın Tarihi",
             "Son Revizyon", "Hazırlayan", "Onaylayan", "Dağıtım / Erişim",
             "Gizlilik", "Saklama Süresi", "Ortam", "İlgili Madde", "Durum"],
            [], genislikler=[13, 44, 10, 10, 13, 14, 18, 18, 24, 13, 14, 12, 20, 12],
            listeler={"Tip": ["El Kitabı", "Politika", "Prosedür", "Plan", "Form", "Liste", "Rapor"],
                      "Gizlilik": k.secenek("siniflandirma", ["Açık", "İç Kullanım", "Gizli"]),
                      "Ortam": ["Elektronik", "Basılı", "Her ikisi"],
                      "Durum": ["Yürürlükte", "Taslak", "Yürürlükten kalktı"]},
            durum_sutunu="Durum", bos_satir=50)
    return k.kaydet(cikti)


def yetkinlik(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Yetkinlik ve Eğitim Matrisi", bilgi.get("kod_yet", "YS-FR-01"))
    k.bilgi_sayfasi(
        aciklama="Madde 7.2, 7.3 ve Ek A.4.6 kapsamındaki kayıt.",
        kullanim_notu=("Etki değerlendirmesini yapacak kişinin teknik bilgi yanında hukuk, etik ve sistemin "
                       "kullanıldığı iş hakkında da bilgisi olmalıdır. Bu alanlar ayrı satırlarda izlenir."))
    k.sayfa("Yetkinlik Matrisi",
            ["Sıra", "Rol / Unvan", "Kişi", "YZYS'deki Görevi", "Teknik Yetkinlik",
             "Etik Yetkinlik", "Hukuki Yetkinlik", "Alan Bilgisi", "Yetkinlik Kanıtı",
             "Mevcut Durum", "Boşluk", "Planlanan Eğitim", "Termin", "Tamamlanma",
             "Etkinlik Değerlendirmesi", "Sonraki Tazeleme"],
            [], genislikler=[7, 22, 20, 26, 26, 22, 22, 22, 34, 14, 24, 28, 12, 14, 30, 16],
            listeler={x: ["Yeterli", "Kısmen", "Yetersiz", "Gerekli değil"] for x in
                      ["Teknik Yetkinlik", "Etik Yetkinlik", "Hukuki Yetkinlik", "Alan Bilgisi"]},
            bos_satir=40)
    return k.kaydet(cikti)


# ------------------------------------------------------- denetim soru bankasi
def soru_bankasi(bilgi: dict, cikti: str) -> str:
    """Belgelendirme kuruluşu kontrol listesinden türetilmiş denetçi soru bankası.

    İki işi birden görür: iç tetkik soru listesi (9.2) ve belgelendirme öncesi
    öz değerlendirme. 'Kanıt' sütunu sahada istenecek kanıt tipini gösterir.
    """
    veri = _sorular()
    basliklar = ["Sıra", "Tip", "Ref", "Başlık", "Denetçi Sorusu", "Cevap (E/H/U-D)",
                 "İlgili Doküman", "Kanıt Yeri / Dosya", "Sorumlu", "Bulgu / Not",
                 "Aksiyon Gerekli mi?", "Termin", "Durum"]
    satirlar = []
    sira = 0
    for b in veri["bolumler"]:
        tip = "Madde" if b["tip"] == "madde" else "Kontrol"
        for soru in b["sorular"]:
            sira += 1
            satirlar.append([sira, tip, b["ref"], b["baslik"], soru, "", "", "", "",
                             "", "", "", "Açık"])
        # Her bölümün sonuna kanıt hatırlatma satırı
        sira += 1
        satirlar.append([sira, tip, b["ref"], b["baslik"],
                         f"KANIT — sahada istenecekler: {b['kanit']}",
                         "", "", "", "", "", "", "", "Açık"])

    k = _kayit(bilgi, "Denetim Soru Bankası ve Öz Değerlendirme",
               bilgi.get("kod_soru", ""))
    k.bilgi_sayfasi(
        aciklama=("Belgelendirme kuruluşu tetkik kontrol listesinden uyarlanmış "
                  f"{sum(len(b['sorular']) for b in veri['bolumler'])} denetçi sorusu. "
                  "Madde 4-10 ve Ek A kontrollerinin tamamını kapsar. Hem iç tetkik "
                  "soru listesi (9.2) hem belgelendirme öncesi öz değerlendirme "
                  "olarak kullanılır."),
        kullanim_notu=("'U/D' (uygulanabilir değil) yalnız Ek A kontrollerinde seçilir; Madde 4-10 hariç tutulamaz. "
                       "'H' işaretlenen satır henüz karşılanmamıştır ve OKUBENI.md dosyasına yazılır. Referans "
                       "dokümanı boş olan satırın dokümanı daha hazırlanmamıştır."))
    k.sayfa("Soru Bankası", basliklar, satirlar,
            genislikler=[6, 9, 10, 34, 96, 14, 30, 30, 16, 44, 14, 12, 12],
            listeler={"Cevap (E/H/U-D)": CEVAP,
                      "Aksiyon Gerekli mi?": ["Evet", "Hayır"],
                      "Durum": ["Açık", "Devam", "Kapalı"]},
            durum_sutunu="Durum",
            notlar={"Cevap (E/H/U-D)": "U/D (uygulanabilir değil) yalnız Ek A kontrollerinde seçilir; Madde 4-10 "
                                       "hariç tutulamaz.",
                    "Kanıt Yeri / Dosya": "Dosyanın adı ve kanıtın bulunduğu bölüm. Örnek: YS-YZ-FR-04, Etkiler "
                                          "sayfası."})
    k.ozet_sayfasi("Özet", "Soru Bankası", "Cevap (E/H/U-D)", CEVAP)
    return k.kaydet(cikti)


# ------------------------------------------------------- yasal uyum matrisi
def yasal_uyum(bilgi: dict, cikti: str) -> str:
    """YS-YZ-LS-10 Yasal Uyum ve Yükümlülük Matrisi.

    42001 yasal uyumu garanti etmez; bu matris yasal yükümlülükleri 42001
    dokümanlarından AYRI izler. Her satır hukuk birimince doğrulanmalıdır.
    """
    k = _kayit(bilgi, "Yasal Uyum ve Yükümlülük Matrisi",
               bilgi.get("kod_yasal", "YS-YZ-LS-10"))
    k.bilgi_sayfasi(
        aciklama=("Tabi olunan mevzuattan doğan yükümlülüklerin, ilgili YZ sistemleri "
                  "ve 42001 dokümanlarıyla eşlendiği matris. Madde 4.1/4.2 ve Ek A.2.3 "
                  "ile bağlanır."),
        kullanim_notu=("Bu tablo hukuki görüş değildir. Her satırı hukuk birimi doğrular ve 'Doğrulayan (Hukuk)' "
                       "sütununa yazar. [teyit-madde] etiketi, madde numarasının resmî metinden henüz kontrol "
                       "edilmediğini gösterir. Tabloya tahmini madde numarası veya tarih, 'uyumludur' beyanı ve ceza "
                       "tutarı yazılmaz."))
    k.sayfa("Yasal Uyum Matrisi",
            ["Sıra", "Düzenleme / Mevzuat", "Dayanak (madde/karar)", "Kaynak Etiketi",
             "İlgili YZ Sistemi", "Yükümlülük Özeti", "İlgili 42001 Maddesi/Kontrolü",
             "Bunu Karşılayan Doküman", "Mevcut Durum", "Boşluk Tanımı", "Sorumlu",
             "Termin", "Doğrulayan (Hukuk)", "Doğrulama Tarihi", "Durum"],
            [], genislikler=[6, 30, 26, 16, 24, 54, 26, 32, 18, 44, 16, 12, 20, 15, 12],
            listeler={"Kaynak Etiketi": ["[yerleşik]", "[teyit]", "[teyit-madde]"],
                      "Mevcut Durum": ["Karşılanıyor", "Kısmen", "Karşılanmıyor",
                                       "Uygulanabilir değil", "Belirlenmedi"],
                      "Durum": ["Açık", "Devam", "Kapalı"]},
            durum_sutunu="Durum", bos_satir=40,
            notlar={"Kaynak Etiketi": "[yerleşik] uzun süredir yürürlükte · [teyit] "
                                       "güncelliği doğrulanmalı · [teyit-madde] madde "
                                       "numarası içeriyor, birincil kaynaktan doğrulanmalı.",
                    "Doğrulayan (Hukuk)": "Satırı doğrulayan hukuk biriminin yetkilisinin unvanı. Boşsa yükümlülük "
                                          "karşılanmış sayılmaz.",
                    "Mevcut Durum": "'Karşılanıyor' işareti hukuk doğrulaması olmadan "
                                     "konulamaz."})
    k.ozet_sayfasi("Özet", "Yasal Uyum Matrisi", "Mevcut Durum",
                   ["Karşılanıyor", "Kısmen", "Karşılanmıyor", "Uygulanabilir değil",
                    "Belirlenmedi"])
    return k.kaydet(cikti)


# --------------------------------------------------------------- RACI matrisi
RACI_FAALIYETLER = [
    ("YZ politikasının geliştirilmesi ve gözden geçirilmesi", "5.2, A.2.2, A.2.4"),
    ("YZ risk değerlendirmesi ve risk işleme", "6.1.2, 6.1.3, 8.2, 8.3"),
    ("YZ sistemi etki değerlendirmesi", "6.1.4, 8.4, A.5.2-A.5.5"),
    ("YZ sistem envanterinin sürdürülmesi", "4.3, 8.1"),
    ("Veri yönetişimi ve veri kalitesi", "A.7.2-A.7.6"),
    ("Veri kökeni kaydı", "A.7.5"),
    ("Sorumlu tasarım ve geliştirme", "A.6.1.3, A.6.2.2, A.6.2.3"),
    ("Doğrulama ve geçerleme (TEVV), yanlılık testi", "A.6.2.4"),
    ("Devreye alma ve geri alma", "A.6.2.5, 6.3"),
    ("İşletim, izleme, kayma ve adillik takibi", "A.6.2.6, 9.1"),
    ("Olay günlüklerinin tasarımı ve korunması", "A.6.2.8"),
    ("Teknik dokümantasyon / model kartı", "A.6.2.7"),
    ("İnsan gözetiminin tasarımı ve etkinliğinin izlenmesi", "A.9.3, A.5.4"),
    ("Şeffaflık, harici raporlama ve olay bildirimi", "A.8.3, A.8.4, A.8.5"),
    ("Endişe bildirimlerinin alınması ve eskalasyonu", "A.3.3"),
    ("Tedarikçi ve model sağlayıcı yönetimi", "A.10.2, A.10.3"),
    ("Müşteri bilgilendirmesi", "A.10.4"),
    ("Yetkinlik yönetimi ve farkındalık", "7.2, 7.3, A.4.6"),
    ("Yasal uyum matrisinin sürdürülmesi", "4.1, 4.2, A.2.3"),
    ("İç tetkik", "9.2"),
    ("Yönetimin gözden geçirmesi", "9.3"),
    ("Uygunsuzluk ve düzeltici faaliyet", "10.2"),
    ("Sürekli iyileştirme", "10.1"),
]


def raci(bilgi: dict, cikti: str) -> str:
    """YZYS rol ve sorumluluk (RACI) matrisi — A.3.2 kanıtı.

    A.3.2 rol ve sorumlulukların on alanı birden kapsamasını ister. Bu matris
    her faaliyet icin tam olarak bir 'A' bulunmasini zorunlu kilar.
    """
    roller = ["Üst Yönetim Sponsoru", "YZ Yönetişim ve Uyum Sorumlusu",
              "YZ Etik Sorumlusu", "Hukuk ve Politika Danışmanı", "Veri Sahibi",
              "Veri Bilimci / ML Mühendisi", "YZ Mühendisi", "MLOps / İşletim",
              "Siber Güvenlik ve Mahremiyet", "Tedarik Sorumlusu",
              "İç Tetkikçi", "İK / Eğitim"]
    basliklar = ["Sıra", "Faaliyet", "İlgili Madde/Kontrol"] + roller + ["Not"]
    satirlar = [[i, ad, ref] + [""] * len(roller) + [""]
                for i, (ad, ref) in enumerate(RACI_FAALIYETLER, start=1)]

    k = _kayit(bilgi, "YZYS Rol ve Sorumluluk (RACI) Matrisi",
               bilgi.get("kod_raci", "YS-LS-02"))
    k.bilgi_sayfasi(
        aciklama=("Madde 5.3 ve Ek A.3.2 kapsamındaki rol ve sorumluluk kaydı. "
                  "A.3.2 rol tanımlarının şu on alanı kapsamasını ister: risk yönetimi, "
                  "mahremiyet, güvenlik, emniyet, YZ sistemi etki değerlendirmesi, "
                  "performans, insan gözetimi, tedarikçi ilişkileri, uyum, veri "
                  "kalitesi yönetimi."),
        kullanim_notu=("R işi yapar, A sonuçtan sorumludur, C görüş verir, I bilgilendirilir. Her satırda bir tane A "
                       "olur. Rol sütunlarına kuruluşun kendi unvanları yazılır; küçük kuruluşta bir kişi birden çok "
                       "rol alabilir. İç tetkikçi, tetkik ettiği işte R veya A olamaz (Madde 9.2)."))
    k.sayfa("RACI", basliklar, satirlar,
            genislikler=[6, 52, 24] + [18] * len(roller) + [40],
            listeler={r: ["R", "A", "C", "I", "-"] for r in roller})
    return k.kaydet(cikti)


URETICILER = {
    "envanter": (envanter, "YS-YZ-LS-04 YZ Sistem Envanteri.xlsx"),
    "soa": (soa, "YS-YZ-LS-01 Uygulanabilirlik Bildirgesi.xlsx"),
    "risk": (risk, "YS-YZ-FR-03 YZ Risk Envanteri.xlsx"),
    "etki": (etki, "YS-YZ-FR-04 YZ Sistemi Etki Değerlendirmesi.xlsx"),
    "kaynak": (kaynak, "YS-YZ-LS-02 YZ Kaynak Envanteri.xlsx"),
    "veri": (veri, "YS-YZ-LS-03 Veri Kaynakları ve Köken Envanteri.xlsx"),
    "hedef": (kpi_takip.uretec, f"{kpi_takip.KOD} {kpi_takip.AD}.xlsx"),
    "saglayici": (saglayici, "YS-YZ-LS-06 Üçüncü Taraf ve Model Sağlayıcı Envanteri.xlsx"),
    "olay": (olay, "YS-YZ-FR-12 YZ Olay Kayıt Defteri.xlsx"),
    "endise": (endise, "YS-YZ-FR-13 Endişe Bildirim Kayıt Formu.xlsx"),
    "dof": (dof, "YS-FR-04 DÖF Takip Formu.xlsx"),
    "zincir": (zincir, "YS-YZ-FR-15 Çift Zincir Kontrolü.xlsx"),
    "politika": (politika_uyum, "YS-YZ-LS-08 Politika Uyum Matrisi.xlsx"),
    "dokuman": (dokuman_listesi, "YS-FR-05 Doküman Ana Listesi.xlsx"),
    "yetkinlik": (yetkinlik, "YS-FR-01 Yetkinlik ve Eğitim Matrisi.xlsx"),
    "soru_bankasi": (soru_bankasi, "Denetim-Soru-Bankasi.xlsx"),
    "yasal": (yasal_uyum, "YS-YZ-LS-10 Yasal Uyum ve Yükümlülük Matrisi.xlsx"),
    "raci": (raci, "YS-LS-02 Rol ve Sorumluluk RACI Matrisi.xlsx"),
}


def _utf8_konsol() -> None:
    for akis in (sys.stdout, sys.stderr):
        if hasattr(akis, "reconfigure"):
            try:
                akis.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


class _ArgParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        print(f"HATA: {message}", file=sys.stderr)
        raise SystemExit(1)


def main() -> None:
    _utf8_konsol()
    ap = _ArgParser(description="YZYS Excel kayitlarini uretir.")
    ap.add_argument("--kurulus", default="")
    ap.add_argument("--profil", default=None, help="proje_profili.json dosya yolu")
    ap.add_argument("--cikti", required=True)
    ap.add_argument("--tarih", default="")
    ap.add_argument("--revizyon", default="00")
    ap.add_argument("--hazirlayan", default="")
    ap.add_argument("--onaylayan", default="")
    ap.add_argument("--hangi", default=",".join(URETICILER))
    ap.add_argument("--sade", action="store_true", help="Sadelestirilmis set modu")
    a = ap.parse_args()

    try:
        kurulus, sade, profil = hafiza.uretec_kimligi(a.kurulus, a.profil, a.sade)
    except ValueError as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        raise SystemExit(1)

    bilgi = dict(kurulus=kurulus, tarih=a.tarih, revizyon=a.revizyon,
                 hazirlayan=a.hazirlayan, onaylayan=a.onaylayan, sade=sade)
    try:
        bilgi.update(hafiza.uretec_ek_bilgi(profil, a.profil))
    except ValueError as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        raise SystemExit(1)
    os.makedirs(a.cikti, exist_ok=True)
    for ad in [x.strip() for x in a.hangi.split(",") if x.strip()]:
        if ad not in URETICILER:
            print(f"  ! bilinmeyen: {ad}"); continue
        if ad == "kaynak" and not bilesen_ayri(bilgi):
            print("  - kaynak: bileşenler YS-YZ-LS-04 içindeki Sistem Bileşenleri sayfasındadır, ayrı dosya üretilmedi")
            continue
        fn, dosya = URETICILER[ad]
        guvenli_uret(fn, bilgi, os.path.join(a.cikti, dosya_adi(dosya, bilgi.get("dil", "tr"))))


if __name__ == "__main__":
    main()
