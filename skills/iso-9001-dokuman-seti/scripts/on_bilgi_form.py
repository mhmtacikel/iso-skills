#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
on_bilgi_form.py — On bilgi formunun Excel sayfalari: yerlesim, cizim ve ham okuma.

on_bilgi.py kullanir. Eslesme yalniz gizli A sutunundaki anahtarla yapilir:
'S-001' soru, 'S-010#3' tablo satiri, 'S-010#ornek' doldurulmus ornek satir, 'SR-01.amac' surec alani, 'alan.ik' gorev alani, '-' aciklama.
Sutunlar sabittir: B soru, C durum, D ve sonrasi cevap.
"""
from __future__ import annotations

import json
import os
import re
from typing import Any

import firma_arastirma
import soru_bankasi
import surec_tespit

FORM_IMZASI = "on-bilgi-formu"
SEMA_SURUM = "1"
DURUMLAR = {"Cevaplandı": "cevap", "Bilmiyorum": "bilmiyor", "Bizde yok": "yok"}
FORMUL = object()          # formul hucresi: metin sayilmaz

SEMA_SORUSU, BIRIM_SORUSU, AKIS_SORUSU, BELGE_LISTESI = "S-009", "S-010", "S-011", "S-014"
OZEL_SAYFA = "Size Özel Sorular"
_TABLO_SATIRI = {BIRIM_SORUSU: 12, AKIS_SORUSU: 15, BELGE_LISTESI: 15}
_VARSAYILAN_SATIR = 8
CEVAP_SUTUNU = 8              # cevap alani bu kadar dar sutundur; tablo sutunlari hucre birlestirerek paylasir
# sutun anahtarlari -> pay; listede olmayan tablo esit bolunur (metin sutunu genis olsun diye yazilanlar)
_PAYLAR = {
    ("Birim", "Bağlı olduğu birim", "Yönetici unvanı", "Kişi sayısı", "Lokasyon", "Bu birim hangi işleri yapar"):
        (2, 1, 1, 1, 1, 2),
    ("Sıra", "Ne yapılır", "Hangi birim", "Hangi unvan"): (1, 3, 2, 2),
    ("ad", "kim", "is"): (2, 2, 4),
}

ALAN_ETIKETLERI = {
    "yonetim": "Yönetim işleri (hedef, karar, toplantı)",
    "kalite": "Kalite ve belge işleri",
    "ik": "İşe alma, eğitim ve personel işleri",
    "bilgi_islem": "Bilgisayar, ağ ve yazılım işleri",
    "satin_alma": "Satın alma ve dış firma işleri",
    "operasyon": "Ürün üretme veya hizmet verme işleri",
    "satis": "Satış ve müşteri işleri",
    "isg": "İş sağlığı ve güvenliği işleri",
    "cevre": "Çevre ve atık işleri",
    "hukuk": "Hukuk, sözleşme ve kişisel veri işleri",
    "finans": "Muhasebe ve para işleri",
}
ALAN_ADLARI = {
    "amac": "Bu işin firmaya sağladığı", "baslangic": "Ne zaman başlar?", "bitis": "Ne zaman bitmiş sayılır?",
    "girdiler": "Bu işe gelenler", "ciktilar": "Bu işten gidenler",
    "musteri": "Bu işin sonucunu kim kullanır?", "adimlar": "Adımlar",
    "sahip_rol": "Sonuçtan sorumlu unvan", "lokasyon": "Nerede yapılır?",
    "kaynak": "Kullanılan program veya makine", "dis_kaynak": "İşi yapan dış firma",
    "yetkinlik": "Şart olan eğitim veya belge", "riskler": "Riskler", "kpi": "Takip edilen rakamlar",
    "kanitlar": "Tutulan kayıtlar",
}
_SUTUN_ADLARI = {
    "girdiler": {"ne": "Ne gelir", "kimden": "Kimden"},
    "ciktilar": {"ne": "Ne gider", "kime": "Kime"},
    "adimlar": {"ad": "Adımın adı", "kim": "Yapan unvan", "is": "Ne yapar"},
    "riskler": {"ne": "Ne ters gitti veya gidebilir", "kontrol": "Nasıl önleniyor",
                "olcut": "Kabul edilemez sınır"},
    "kpi": {"ad": "Rakamın adı", "formul": "Nasıl hesaplanır", "birim": "Ölçü (%, adet, gün)",
            "yon": "Hangisi iyi", "hedef": "Hedef", "baslangic": "Bugünkü değer", "siklik": "Ne sıklıkla bakılır",
            "kaynak": "Nereden alınır"},
    "kanitlar": {"kayit": "Kayıt", "yer": "Nerede durur", "saklama": "Ne kadar saklanır"},
}
# firmaya gorunen sutun adi; kayitta bankadaki ad durur (okuma siraya goredir)
_GORUNEN = {"Bağlı olduğu birim": "Hangi birime bağlı", "Yönetici unvanı": "Yöneticisinin unvanı",
            "Kişi sayısı": "Kaç kişi", "Lokasyon": "Bulunduğu yer"}
# surec sayfasinin ornekleri: tabloda sutun basina bir deger, tek hucrede metin
_SUREC_ORNEKLERI: dict[str, list[tuple[str, ...]]] = {
    "girdiler": [("Teklif talebi", "Müşteri")],
    "ciktilar": [("Onaylanan sipariş", "Üretim Planlama")],
    "adimlar": [("Teklif ver", "Satış Uzmanı", "Fiyatı ve teslim süresini yazıp müşteriye gönderir"),
                ("Siparişi onayla", "Satış Müdürü", "Müşteri kabul edince siparişi programa girer")],
    "riskler": [("Yetişmeyecek bir teslim tarihi verildi", "Teklif vermeden önce üretimin doluluğuna bakılıyor",
                 "Hiçbir sipariş geç teslim edilmemeli")],
    "kpi": [("Siparişe dönen teklif", "Kabul edilen teklif / verilen teklif", "%", "Yükselmesi iyi", "40", "28",
             "Ayda bir", "ERP teklif listesi")],
    "kanitlar": [("Teklif kaydı", "ERP programı", "5 yıl")],
}
_SUREC_HUCRE_ORNEKLERI = {
    "amac": "Müşterinin istediğini teslim edilebilir bir siparişe çevirir.",
    "baslangic": "Müşteri teklif isteyince.", "bitis": "Sipariş onaylanınca.",
    "sahip_rol": "Satış Müdürü", "lokasyon": "Gebze fabrika", "kaynak": "ERP programı",
    "dis_kaynak": "Nakliyeyi dış firma yapıyor.", "yetkinlik": "Ürün eğitimi",
}
_NASIL = {"secenek": "Sarı hücreye tıklayın, sağında çıkan oktan birini seçin.",
          "sayi": "Yalnız rakam yazın.", "tarih": "Gün.ay.yıl olarak yazın.",
          "dosya": "Dosyayı formla birlikte gönderin, buraya dosyanın adını yazın."}
_SUREC_SATIRI = {"adimlar": 7, "girdiler": 5, "ciktilar": 5, "riskler": 4, "kpi": 3, "kanitlar": 5}
_SUTUN_SECENEKLERI = {"yon": ["Yükselmesi iyi", "Düşmesi iyi"]}


def surec_alanlari() -> dict[str, dict[str, Any]]:
    """Surec sayfasinin alanlari: {alan: {'soru', 'sutunlar': [anahtar]}}; sutun yoksa tek hucre."""
    return {a: {"soru": s, "sutunlar": s["sutunlar"].get(a, [])}
            for s in surec_tespit.SUREC_SORULARI for a in s["alanlar"]}


def sutun_paylari(anahtarlar: list[str]) -> list[int]:
    """Her tablo sutununun kapladigi hucre sayisi; okurken de ayni kural kullanilir."""
    if pay := _PAYLAR.get(tuple(anahtarlar)):
        return list(pay)
    tam, kalan = divmod(max(CEVAP_SUTUNU, len(anahtarlar)), len(anahtarlar))
    return [tam + (i < kalan) for i in range(len(anahtarlar))]


# ---------------------------------------------------------------- yerlesim

def _buyuk_harfle(metin: str) -> str:
    return ("İ" if metin[:1] == "i" else metin[:1].upper()) + metin[1:]


def ornek_satirlari(s: dict[str, Any]) -> list[tuple[str, ...]]:
    """Tablo sorusunun "a; b; c (başka örnek: d; e; f)" ornegi sutunlara bolunur; sayi tutmazsa bos."""
    m = re.fullmatch(r"(.*?)\s*\(başka örnek: (.*)\)", s["ornek"])
    satirlar = [tuple(_buyuk_harfle(x.strip()) for x in metin.split(";")) for metin in (m.groups() if m else [s["ornek"]])]
    return satirlar if all(len(x) == len(s["sutunlar"]) for x in satirlar) else []


def _bulgu_notu(s: dict[str, Any], x: dict[str, Any]) -> str:
    """Arastirmada bulunan bilgi ve firmanin ne yapacagi; bulgu cevap hucresine yazilmaz."""
    metin = f"Sizin için bulduğumuz bilgi: {x['bulgu']} ({firma_arastirma.kaynak_notu(x)})"
    if s["no"].startswith("F-") or x.get("oneri") in (None, ""):
        return metin
    if s["tur"] == "secenek":
        return f"{metin}\nDoğruysa listeden \"{x['oneri']}\" seçin, değilse size uyanı seçin."
    oneri = x["oneri"]
    if s["tur"] == "tarih" and (m := re.fullmatch(r"(\d{4})-(\d\d)-(\d\d)", str(oneri))):
        oneri = ".".join(reversed(m.groups()))
    return (f"{metin}\nÖnerimiz: {oneri}\nÖneri doğruysa sarı hücrede \"Doğru\" seçin, değilse doğrusunu yazın.")


def _soru_blogu(s: dict[str, Any], hepsi: dict[str, dict[str, Any]],
                bulgu: dict[str, Any] | None = None) -> dict[str, Any]:
    notlar = [_bulgu_notu(s, bulgu)] if bulgu else []
    if s["kosul"] and s["kosul"]["soru"] in hepsi:
        cevap = " veya ".join(str(x) for x in s["kosul"]["deger"])
        notlar.append(f"Yalnız \"{hepsi[s['kosul']['soru']]['soru']}\" sorusuna {cevap} dediyseniz doldurun.")
    ornekler = ornek_satirlari(s) if s["tur"] == "tablo" else []
    oneri = None if s["no"].startswith("F-") else (bulgu or {}).get("oneri") or None
    if s["tur"] in _NASIL and (oneri is None or s["tur"] == "secenek"):
        notlar.append(_NASIL[s["tur"]])
    if s["ornek"] and not ornekler and oneri is None:       # oneri varken baska firmanin ornegi karistirir
        notlar.append(f"Örnek: {s['ornek']}")
    notlar.append(f"Neden soruluyor: {s['neden']}")
    if s["belge"]:
        notlar.append(f"İstenen belge: {s['belge']}")
    if s["tur"] == "tablo":
        return {"tur": "tablo", "anahtar": s["no"], "metin": s["soru"], "not": "\n".join(notlar),
                "sutunlar": [(_GORUNEN.get(x, x), []) for x in s["sutunlar"]], "pay": sutun_paylari(s["sutunlar"]),
                "ornekler": ornekler,
                "satir": _TABLO_SATIRI.get(s["no"], _VARSAYILAN_SATIR)}
    return {"tur": "soru", "anahtar": s["no"], "metin": s["soru"], "not": "\n".join(notlar),
            "secenekler": s["secenekler"] or (["Doğru"] if oneri is not None else []),
            "oneri": None if s["tur"] == "secenek" else oneri, "bicim": "DD.MM.YYYY" if s["tur"] == "tarih" else ""}


def _baslik(metin: str, notu: str = "") -> dict[str, Any]:
    return {"tur": "baslik", "metin": metin, "not": notu}


def _belge_listesi(sorular: list[dict[str, Any]]) -> list[dict[str, Any]]:
    belgeler = list(dict.fromkeys(s["belge"] for s in sorular if s["belge"]))
    if not belgeler:
        return []
    return [_baslik("Formla birlikte gönderilecek belgeler"),
            *({"tur": "bilgi", "metin": b} for b in belgeler)]


def baslangic_sayfalari(sorular: list[dict[str, Any]], alanlar: list[str],
                        arastirma: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    """Baslangic formunun sayfalari. alanlar: 'hangi birim yapar' tablosunun gorev alanlari.
    arastirma: onayli bulgular ve firmaya ozel sorular."""
    arastirma = arastirma or {}
    bulgular = {**{x["soru"]: x for x in arastirma.get("bulgular") or []},
                **{x["no"]: x for x in arastirma.get("ozel_sorular") or []}}
    hepsi = {s["no"]: s for s in sorular}
    ozel = {BIRIM_SORUSU: "Birimler", AKIS_SORUSU: "İş Akışı"}
    bloklar: dict[str, list[dict[str, Any]]] = {"Firma": [], OZEL_SAYFA: [], "Birimler": [], "İş Akışı": [],
                                               "Belgeler": []}
    for s in sorular:
        belge_sorusu = s["tur"] == "dosya" or s["no"] == BELGE_LISTESI
        sayfa = OZEL_SAYFA if s["no"].startswith("F-") else ozel.get(s["no"]) or ("Belgeler" if belge_sorusu else "Firma")
        bloklar[sayfa].append(_soru_blogu(s, hepsi, bulgular.get(s["no"])))
    bloklar["Birimler"] += [
        _baslik("Bu işi hangi birim yapar?",
                "Her işin karşısındaki sarı hücreye, yukarıdaki tabloya yazdığınız birimlerden birini seçin. Bu iş "
                "firmada yapılmıyorsa sarı hücreyi boş bırakıp solundaki sütundan \"Bizde yok\" seçin."),
        *({"tur": "soru", "anahtar": f"alan.{a}", "metin": ALAN_ETIKETLERI[a], "not": "", "secenekler": [],
           "liste": BIRIM_SORUSU} for a in alanlar)]      # tek satir; birim tablosundan secilir
    bloklar["Belgeler"] += _belge_listesi(sorular)
    aciklamalar = {
        "Firma": "Firmanızı tanıtan kısa sorular. Cevabı sorunun karşısındaki sarı hücreye yazın; bir iki cümle yeter.",
        OZEL_SAYFA: "Bu soruları firmanızı internetten araştırdıktan sonra yalnız sizin için hazırladık. Bulduğumuz "
                    "bilgi yanlışsa veya eskiyse cevabınızda bunu yazın.",
        "Birimler": "Firmanızdaki bölümleri yazın; her bölüm bir satır. Gri satırlar örnektir, siz altındaki sarı "
                    "satırlara yazın. Birim adına firma veya kişi adı yazmayın; küçük firmada \"Merkez\" veya "
                    "\"Yönetim\" yazabilirsiniz. Birimin işlerini virgülle ayırın.",
        "İş Akışı": "Bir müşterinin sizi aradığını düşünün: ilk ne yapılır, sonra ne yapılır, iş ne zaman biter? Her "
                    "işi, yapıldığı sırayla ayrı bir sarı satıra yazın.",
        "Belgeler": "Dosyaları formla birlikte gönderin; sarı hücreye dosyanın adını yazın.",
    }
    kim = {"Firma": "Firmayı genel olarak bilen yönetici", OZEL_SAYFA: "Sorulan işi bilen yönetici",
           "Birimler": "Yönetim veya insan kaynakları",
           "İş Akışı": "İşin baştan sona nasıl yürüdüğünü bilen yönetici", "Belgeler": "Belgelerin yerini bilen kişi"}
    return [{"ad": ad, "baslik": ad, "aciklama": aciklamalar[ad], "kim": kim[ad], "bloklar": b}
            for ad, b in bloklar.items() if b or ad != OZEL_SAYFA]


def _ipuclari(alan: str, girdiler: dict[str, dict[str, Any]]) -> str:
    """Kutuphane girdisinden 'ornek' notu; cevap hucresine yazilmaz."""
    if alan == "amac":
        degerler = [g.get("amac") for g in girdiler.values()]
    elif alan == "riskler":
        degerler = [r.get("ne") for g in girdiler.values() for r in g.get("riskler") or []]
    elif alan == "kpi":
        degerler = [k.get("ad") for g in girdiler.values() for k in g.get("kpi") or []]
    elif alan == "kanitlar":
        degerler = [x for g in girdiler.values() for x in g.get("kanitlar") or []]
    else:
        return ""
    degerler = list(dict.fromkeys(x.rstrip(" .") for x in degerler if isinstance(x, str) and x))[:4]
    return f"Bu işle ilgili örnek (sizde yoksa yazmayın): {'; '.join(degerler)}." if degerler else ""


def _surec_sayfasi(s: dict[str, Any], kutuphaneler: dict[str, dict[str, Any]]) -> dict[str, Any]:
    girdiler = surec_tespit.kutuphane_girdileri(s, kutuphaneler)
    bloklar: list[dict[str, Any]] = []
    for soru in surec_tespit.SUREC_SORULARI:
        notu = f"Neden soruluyor: {soru['neden']}"
        # tek alanli soru kendi metniyle durur; cok alanli soruda once baslik, sonra alan satirlari
        tek = len(soru["alanlar"]) == 1
        if not tek:
            bloklar.append(_baslik(soru["soru"], notu))
        for alan in soru["alanlar"]:
            anahtar = f"{s['no']}.{alan}"
            metin = soru["soru"] if tek else ALAN_ADLARI[alan]
            hucre = f"Örnek (satış işi için): {_SUREC_HUCRE_ORNEKLERI[alan]}" if alan in _SUREC_HUCRE_ORNEKLERI else ""
            if hucre and not hucre.endswith("."):
                hucre += "."
            alt = "\n".join(x for x in (hucre, _ipuclari(alan, girdiler), (notu if tek else "")) if x)
            sutunlar = soru["sutunlar"].get(alan)
            if sutunlar:
                bloklar.append({"tur": "tablo", "anahtar": anahtar, "metin": metin, "not": alt,
                                "sutunlar": [(_SUTUN_ADLARI[alan][x], _SUTUN_SECENEKLERI.get(x, []))
                                             for x in sutunlar],
                                "ornekler": _SUREC_ORNEKLERI[alan], "ornek_adi": "Örnek (satış işi için)",
                                "pay": sutun_paylari(sutunlar), "satir": _SUREC_SATIRI[alan]})
            else:
                bloklar.append({"tur": "soru", "anahtar": anahtar, "metin": metin, "not": alt, "secenekler": []})
    ustbilgi = [f"Bu sayfa yalnız \"{s['ad']}\" işini sorar; bu işi her gün yapan kişi doldursun ({s['no']} bizim takip "
                f"numaramızdır)", f"Birim: {s.get('birim')}"]
    if s.get("sahip_rol"):
        ustbilgi.append(f"Bildiğimiz sorumlu: {s['sahip_rol']} (farklıysa doğrusunu yazın)")
    return {"ad": f"{s['no']} {s['ad']}", "baslik": f"{s['no']} {s['ad']}",
            "aciklama": ". ".join(ustbilgi) + ". Kişi adı yazmayın, unvan yazın.",
            "kim": s.get("sahip_rol") or s.get("birim") or "", "bloklar": bloklar}


_YOK_NOTU = "Bu işin sizde yapılmadığını yazdınız; yine de cevaplayın."


def birim_sayfalari(kayit: dict[str, Any], sorular: list[dict[str, Any]],
                    kutuphaneler: dict[str, dict[str, Any]], birim: str | None = None) -> list[dict[str, Any]]:
    """Birim formunun sayfalari: her birim, ardindan o birimin surecleri; sonda belgeler."""
    sade = surec_tespit._sade
    birimler = kayit["birimler"]
    tepe = next((b for b in birimler if not b.get("bagli")), birimler[0])
    adlar = {sade(b["birim"]): b["birim"] for b in birimler}
    alan_birim = kayit.get("alan_birim") or {}
    secilen = [b for b in birimler if birim is None or sade(b["birim"]) == sade(birim)]
    if not secilen:
        raise ValueError(f"'{birim}' birim listesinde yok")

    hepsi = {s["no"]: s for s in sorular}
    sayfalar: list[dict[str, Any]] = []
    belge_sorulari: list[dict[str, Any]] = []
    for b in secilen:
        ad = b["birim"]
        kendi = [s for s in sorular if adlar.get(sade(alan_birim.get(s["alan"]))) == ad]
        belirsiz = [s for s in sorular if sade(alan_birim.get(s["alan"])) not in adlar] if b is tepe else []
        # "Bizde yok" alaninin temel sorusu belirsiz degildir: tepe birimin kendi sorulari arasinda, notuyla
        yok = [s for s in belirsiz if sade(alan_birim.get(s["alan"])) == "bizde yok"]
        belirsiz = [s for s in belirsiz if s not in yok]
        bloklar = [_soru_blogu(s, hepsi) for s in kendi if s["tur"] != "dosya"]
        for s in yok:
            if s["tur"] != "dosya":
                blok = _soru_blogu(s, hepsi)
                bloklar.append({**blok, "not": f"{_YOK_NOTU}\n{blok['not']}".strip()})
        if acik := [s for s in belirsiz if s["tur"] != "dosya"]:
            bloklar.append(_baslik("Hangi birime ait olduğu belli olmayan sorular",
                                   "Bilen birime iletin veya \"Bilmiyorum\" seçin."))
            bloklar += [_soru_blogu(s, hepsi) for s in acik]
        belge_sorulari += kendi + yok + belirsiz
        surecler = [s for s in kayit.get("surecler") or []
                    if s.get("karar") == "var" and sade(s.get("birim")) == sade(ad)]
        sorusuz = not bloklar            # bos soru tablosu basligi yerine kisa cumle
        if not sorusuz:
            aciklama = "Cevabı sorunun karşısındaki sarı hücreye yazın. Gri satırlar örnektir."
        elif surecler:
            aciklama = "Bu birim için ayrı soru yok; aşağıdaki süreç sayfalarını doldurun."
        else:
            aciklama = "Bu birim için ayrı soru yok."
        if surecler:
            bloklar.append(_baslik("Bu birimin süreç sayfaları",
                                   "; ".join(f"{s['no']} {s['ad']}" for s in surecler)))
        sayfalar.append({"ad": ad, "baslik": f"{ad} birimi", "aciklama": aciklama, "sorusuz": sorusuz,
                         "kim": "" if sorusuz else b.get("yonetici_rol") or ad,
                         "bloklar": bloklar})
        sayfalar += [_surec_sayfasi(s, kutuphaneler) for s in surecler]
    bloklar = [_soru_blogu(s, hepsi) for s in belge_sorulari if s["tur"] == "dosya"]
    sayfalar.append({"ad": "Belgeler", "baslik": "Belgeler",
                     "aciklama": "Dosyaları formla birlikte gönderin; sarı hücreye dosyanın adını yazın.",
                     "kim": "Belgelerin yerini bilen kişi",
                     "bloklar": bloklar + _belge_listesi(belge_sorulari)})
    return sayfalar


# ---------------------------------------------------------------- cizim

_GIRIS = ("Bu form, belgelerinizi sizin işinize göre hazırlamak için doldurulur. Uzun yazmanız gerekmez; günlük "
          "konuşma dilinizle kısa cevap yeter. Doğru veya yanlış cevap yoktur, bugün nasıl çalıştığınızı yazın.")
_ADIMLAR = (
    "1. Bu sayfanın sonundaki listeye bakın; her sayfayı, o işi en iyi bilen kişiye doldurtun.",
    "2. Solda soruyu okuyun, sağındaki sarı hücreye cevabınızı yazın. Yalnız sarı hücreler sizindir.",
    "3. Takılırsanız gri yazıya bakın: nasıl doldurulacağını ve bir örneği gösterir. Örnekler başka firmadandır.",
    "4. Tablolarda gri \"Örnek\" satırına bakın, kendi bilginizi altındaki sarı satırlara yazın. Bütün satırları "
    "doldurmanız gerekmez.",
    "5. Cevabınız yoksa boş bırakmak yerine \"Cevabınız yoksa seçin\" sütunundan birini seçin.",
    "6. Bitince dosyayı Excel olarak kaydedin (PDF yapmayın) ve istenen belgelerle birlikte danışmanınıza gönderin.",
)
_ONERI_ADIMI = ("7. Bazı soruların altında internette sizin için bulduğumuz bilgi yazar. Öneri doğruysa sarı hücrede "
                "\"Doğru\" seçin, yanlışsa doğrusunu yazın. Siz doğrulamadan hiçbirini kullanmayız.")
_MINI_ORNEK = (
    ("Firmanızda toplam kaç kişi çalışıyor?", "", "24", "Cevabı biliyor: sarı hücreye yazdı."),
    ("Faaliyet kodunuz nedir?", "Bilmiyorum", "", "Bilmiyor: listeden seçti, cevabı boş bıraktı."),
    ("Yazılı bir izin formunuz var mı?", "Bizde yok", "", "Firmada yok: listeden seçti. Bu da bir cevaptır."),
)
_DURUMDA = (
    ("Cevabı bilmiyorum", "\"Bilmiyorum\" seçin. Sonra birlikte konuşuruz."),
    ("Bu iş veya belge bizde yok", "\"Bizde yok\" seçin. Eksik çıkması sorun değildir."),
    ("Emin değilim", "Bildiğinizi yazın, sonuna \"emin değilim\" ekleyin."),
    ("Cevabı başka biri biliyor", "Soruyu o kişiye sorun veya dosyayı ona iletin."),
    ("Tabloda satır yetmedi", "Son sarı satırın üstüne yeni satır ekleyin. Sütun eklemeyin, silmeyin."),
    ("Kişi adı yazmam gerekiyor", "Ad yerine unvan yazın (Satış Müdürü gibi). Sağlık bilgisi ve parola da yazmayın."),
)
_SOZLUK = {
    "baslangic": (
        ("Birim", "Firmadaki bölüm: Satış, Üretim, Muhasebe gibi."),
        ("Unvan", "Kişinin görev adı: Satış Müdürü, Depo Sorumlusu gibi."),
        ("Organizasyon şeması", "Kimin kime bağlı olduğunu gösteren kutulu çizim."),
        ("Sertifikanın kapsamı", "Sertifikanın geçerli olacağı işler ve adresler."),
    ),
    "birim": (
        ("Unvan", "Kişinin görev adı: Satış Müdürü, Depo Sorumlusu gibi."),
        ("Süreç", "Başı ve sonu belli, düzenli yapılan iş: satın alma, bakım, teklif verme gibi."),
        ("Kayıt", "İşin yapıldığını gösteren şey: form, e-posta, programdaki kayıt, imzalı liste."),
        ("İç denetim (iç tetkik)", "Firmanın kendi kurallarına uyup uymadığını kendi içinde kontrol etmesi."),
        ("Düzeltici faaliyet", "Çıkan bir sorunun nedenini bulup bir daha olmaması için yapılan iş."),
        ("Yönetimin gözden geçirmesi", "Yönetimin sonuçlara toplu olarak bakıp karar aldığı toplantı."),
        ("Serbest bırakma", "Kontrolü geçen ürüne \"gönderilebilir\" onayı verilmesi."),
        ("Çevre boyutu", "İşinizin çevreye dokunan yanı: enerji, su, atık, koku, gürültü gibi."),
        ("Uyum yükümlülüğü", "Uymak zorunda olduğunuz yasa, izin veya sözleşme şartı."),
        ("Ramak kala", "Kaza olmadan atlatılan tehlikeli olay."),
        ("KKD", "Kişisel koruyucu donanım: baret, eldiven, maske gibi."),
        ("Hedef", "O rakamın ulaşmasını istediğiniz değer: teklifin %40'ı siparişe dönsün gibi."),
    ),
}
# bu terimler yalniz formda geciyorsa aciklanir: terim -> formda aranan kok
_KOSULLU = {"İç denetim (iç tetkik)": "tetkik", "Düzeltici faaliyet": "düzeltici faaliyet",
            "Yönetimin gözden geçirmesi": "gözden geçir", "Serbest bırakma": "serbest bırak",
            "Çevre boyutu": "çevre boyut", "Uyum yükümlülüğü": "uyum yüküm", "Ramak kala": "ramak kala", "KKD": "KKD"}
_DURUM_BASLIGI, _CEVAP_BASLIGI = "Cevabınız yoksa seçin", "Cevabınız (sarı hücreye yazın)"
_SARI, _ACIK_GRI = "FFF9E5", "F2F2F2"
_YASAK_SAYFA = re.compile(r"[\[\]:*?/\\]")


def _duz(deger: Any) -> str:
    """Basilan metinle hucreyi karsilastirmak icin: bosluk ve satir sonu farki sayilmaz."""
    return " ".join(str(deger).split())


def _sayfa_adi(ad: str, kullanilan: set[str]) -> str:
    """Excel kurali: 31 karakter, yasak karakter yok, ad tekrari yok."""
    temiz = _YASAK_SAYFA.sub("-", ad).strip().strip("'") or "Sayfa"
    aday, n = temiz[:31].rstrip(" '"), 2
    while aday.casefold() in kullanilan:
        ek = f" ({n})"
        aday, n = temiz[:31 - len(ek)].rstrip() + ek, n + 1
    kullanilan.add(aday.casefold())
    return aday


def ciz(asama: str, unvan: str, sayfalar: list[dict[str, Any]], ana: str, zemin: str) -> Any:
    """Sayfa tanimlarindan openpyxl calisma kitabi."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation
    from openpyxl.worksheet.hyperlink import Hyperlink

    cizgi = Side(style="thin", color="FFBFBFBF")
    kenar = Border(left=cizgi, right=cizgi, top=cizgi, bottom=cizgi)
    ust = Alignment(vertical="top", wrap_text=True)
    sola = Alignment(horizontal="left", vertical="top", wrap_text=True)       # cevap: sayi ve tarih de sola
    wb = Workbook()
    gizli = wb.active
    gizli.title = "_form"
    gizli["A1"], gizli["B1"], gizli["C1"] = FORM_IMZASI, asama, SEMA_SURUM
    listeler: dict[str, str] = {}      # uzun secenek listesi -> _form araligi
    kullanilan = {"_form", "başlarken", "history"}
    basilan: dict[str, None] = {}      # bastigimiz metinler; disina yazilani okurken bulmak icin

    oneriler: dict[str, Any] = {}      # firmaya gosterilen oneriler; "Doğru" cevabi bunlari onaylar

    def dolgu(renk: str) -> Any:
        return PatternFill("solid", fgColor="FF" + renk)

    def yaz(ws, r: int, c: int, deger: Any, **stil: Any) -> Any:
        h = ws.cell(r, c, deger)
        if isinstance(deger, str):
            yer = stil.pop("yer", "")      # ornek yazi yalniz kendi yerinde taninir: "24" baska yerde cevaptir
            basilan[f"{yer}|{_duz(deger)}" if yer else _duz(deger)] = None
            if deger.startswith("="):
                h.data_type = "s"      # formul olarak calismasin
        stil.pop("yer", None)
        h.alignment = stil.pop("hiza", ust)
        for ad, x in stil.items():
            setattr(h, ad, x)
        return h

    def formul_listesi(secenekler: list[str]) -> str:
        metin = ",".join(secenekler)
        if len(metin) <= 255 and not any("," in x or '"' in x for x in secenekler):
            return f'"{metin}"'
        if metin not in listeler:
            harf = get_column_letter(5 + len(listeler))
            for i, x in enumerate(secenekler, start=1):
                gizli[f"{harf}{i}"] = x
            listeler[metin] = f"_form!${harf}$1:${harf}${len(secenekler)}"
        return listeler[metin]

    def sayfa_ayari(ws, son_sutun: int, son_satir: int, baslik_satiri: str | None) -> None:
        ws.page_setup.orientation, ws.page_setup.paperSize, ws.page_setup.fitToHeight = "landscape", 9, 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.print_area = f"A1:{get_column_letter(son_sutun)}{son_satir}"
        ws.page_margins.left = ws.page_margins.right = 0.4
        if baslik_satiri:
            ws.print_title_rows = baslik_satiri

    def yukseklik(*parcalar: tuple[str, int]) -> float:
        """(metin, genislik) ciftlerinden satir yuksekligi."""
        satir = max(sum(-(-len(p) // max(1, int(g * 1.1))) or 1 for p in str(m).split("\n")) for m, g in parcalar)
        return 15.0 * max(1, satir) + 3

    def baslarken(ws, adlar: list[str]) -> None:
        for harf, g in (("A", 3), ("B", 46), ("C", 24), ("D", 40), ("E", 46)):
            ws.column_dimensions[harf].width = g
        ws.column_dimensions["A"].hidden = True
        r = 4

        def genis(metin: str, **stil: Any) -> None:
            nonlocal r
            yaz(ws, r, 2, metin, **stil)
            ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=5)
            ws.row_dimensions[r].height = yukseklik((metin, 150))
            r += 1

        def bolum(metin: str) -> None:
            nonlocal r
            r += 1
            genis(metin, font=Font(size=13, bold=True, color="FF" + ana))
            ws.row_dimensions[r - 1].height = 21

        def sira(degerler: tuple[str, ...], dolgular: tuple[str, ...] = (), **stil: Any) -> None:
            """Bir tablo satiri; iki sutunlu tabloda aciklama C-E'ye yayilir."""
            nonlocal r
            for c, x in enumerate(degerler, start=2):
                yaz(ws, r, c, x or None, border=kenar, yer=ws.title, **stil)
                if dolgular and dolgular[c - 2]:
                    ws.cell(r, c).fill = dolgu(dolgular[c - 2])
            genislikler = (46, 24, 40, 46)
            if len(degerler) == 2:
                for c in (4, 5):
                    ws.cell(r, c).border = kenar
                ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=5)
                genislikler = (46, 110)
            ws.row_dimensions[r].height = yukseklik(*zip(degerler, genislikler))
            r += 1

        beyaz = {"font": Font(bold=True, color="FFFFFFFF"), "fill": dolgu(ana)}
        yaz(ws, 1, 2, "Ön Bilgi Formu", font=Font(size=16, bold=True, color="FF" + ana))
        yaz(ws, 2, 2, unvan, font=Font(size=12, bold=True))
        genis(_GIRIS)
        bolum("Nasıl doldurulur?")
        for metin in _ADIMLAR:
            genis(metin)
        if oneriler:
            genis(_ONERI_ADIMI)
        bolum("Doldurulmuş örnek")
        sira(("Soru", _DURUM_BASLIGI, _CEVAP_BASLIGI, "Ne yaptı?"), **beyaz)
        for satir_ in _MINI_ORNEK:
            sira(satir_, ("", "", _SARI, _ACIK_GRI))
        bolum("Böyle olursa ne yapmalı?")
        sira(("Durum", "Ne yapın"), **beyaz)
        for satir_ in _DURUMDA:
            sira(satir_)
        bolum("Formda geçen sözcükler")
        formda = " ".join([*basilan, *(str(x) for s in sayfalar for x in (s["baslik"], s["aciklama"]))]).casefold()
        for terim, anlami in _SOZLUK[asama]:
            if terim not in _KOSULLU or _KOSULLU[terim].casefold() in formda:
                sira((terim, anlami))
        bolum("Hangi sayfayı kim doldurmalı?")
        sira(("Sayfa (tıklayınca açılır)", "Kim doldurmalı"), **beyaz)
        for ad, sayfa in zip(adlar, sayfalar):
            if sayfa.get("sorusuz"):
                continue                # doldurulacak yeri olmayan birim sayfasi
            sira((sayfa["baslik"], sayfa.get("kim") or "Bu işi en iyi bilen kişi"))
            hedef = ad.replace("'", "''")
            ws.cell(r - 1, 2).hyperlink = Hyperlink(ref=f"B{r - 1}", location=f"'{hedef}'!B1")
            ws.cell(r - 1, 2).font = Font(color="FF0563C1", underline="single")
        sayfa_ayari(ws, 5, r - 1, None)

    kapak = wb.create_sheet("Başlarken", 0)
    sayfa_adlari: list[str] = []
    for sayfa in sayfalar:
        ws = wb.create_sheet(_sayfa_adi(sayfa["ad"], kullanilan), len(wb.sheetnames) - 1)
        sayfa_adlari.append(ws.title)
        n = max([CEVAP_SUTUNU, *(sum(b["pay"]) for b in sayfa["bloklar"] if b["tur"] == "tablo")])
        son = 3 + n
        genislik = max(13, 100 // n)
        toplam = genislik * n
        ws.column_dimensions["A"].width, ws.column_dimensions["A"].hidden = 14, True
        ws.column_dimensions["B"].width, ws.column_dimensions["C"].width = 46, 16
        for c in range(4, son + 1):
            ws.column_dimensions[get_column_letter(c)].width = genislik
        dogrulamalar: dict[str, Any] = {}

        def liste_ekle(formul: str, hucre: str) -> None:
            if formul not in dogrulamalar:
                dogrulamalar[formul] = DataValidation(type="list", formula1=formul, allow_blank=True)
                ws.add_data_validation(dogrulamalar[formul])
            dogrulamalar[formul].add(hucre)

        def birlestir(r: int, deger: Any, bas: int = 4, pay: int = 0, **stil: Any) -> None:
            """bas sutunundan pay hucre (pay yoksa sona kadar) tek hucre olur."""
            bitis = bas + pay - 1 if pay else son
            yaz(ws, r, bas, deger, **stil)
            for c in range(bas, bitis + 1):
                ws.cell(r, c).border = kenar
            if bitis > bas:
                ws.merge_cells(start_row=r, start_column=bas, end_row=r, end_column=bitis)

        def satir(r: int, anahtar: str) -> None:
            ws.cell(r, 1, anahtar)

        gri = Font(size=10, color="FF595959")
        yaz(ws, 1, 2, sayfa["baslik"], font=Font(size=14, bold=True, color="FF" + ana), hiza=Alignment(vertical="top"))
        yaz(ws, 2, 2, sayfa["aciklama"])
        ws.merge_cells(start_row=2, start_column=2, end_row=2, end_column=son)
        ws.row_dimensions[2].height = yukseklik((sayfa["aciklama"], 60 + toplam))
        basliksiz = sayfa.get("sorusuz")
        if not basliksiz:
            for c, metin in ((2, "Soru"), (3, _DURUM_BASLIGI), (4, _CEVAP_BASLIGI)):
                yaz(ws, 3, c, metin, font=Font(bold=True, color="FFFFFFFF"), fill=dolgu(ana), border=kenar)
            for c in range(5, son + 1):
                ws.cell(3, c).fill, ws.cell(3, c).border = dolgu(ana), kenar
            ws.merge_cells(start_row=3, start_column=4, end_row=3, end_column=son)
            ws.row_dimensions[3].height = 33
        for r in (1, 2, 3):
            satir(r, "-")
        r = 4
        tablolar: dict[str, tuple[int, int]] = {}          # anahtar -> ilk ve son veri satiri
        for b in sayfa["bloklar"]:
            if b["tur"] in ("baslik", "bilgi"):
                satir(r, "-")
                kalin = b["tur"] == "baslik"
                yaz(ws, r, 2, b["metin"], font=Font(bold=kalin, color="FF" + ana if kalin else "FF000000"))
                if b.get("not"):
                    birlestir(r, b["not"], font=gri)
                ws.row_dimensions[r].height = yukseklik((b["metin"], 46), (b.get("not", ""), toplam))
                r += 1
                continue
            satir(r, b["anahtar"])
            yaz(ws, r, 2, b["metin"], border=kenar, font=Font(bold=b["tur"] == "tablo"))
            yaz(ws, r, 3, None, border=kenar)
            liste_ekle(formul_listesi([ad for ad in DURUMLAR if ad != "Cevaplandı"]), f"C{r}")
            if b["tur"] == "soru":
                if b.get("oneri") is not None:
                    oneriler[b["anahtar"]] = b["oneri"]
                birlestir(r, None, hiza=sola, fill=dolgu(_SARI))
                if b.get("bicim"):
                    ws.cell(r, 4).number_format = b["bicim"]
                if b["secenekler"]:
                    liste_ekle(formul_listesi(b["secenekler"]), f"D{r}")
                if b.get("liste") in tablolar:      # listede olmayan da yazilabilir ("Bizde yok")
                    ilk, son_satir = tablolar[b["liste"]]
                    liste_ekle(f"$D${ilk}:$D${son_satir}", f"D{r}")
                    ws.row_dimensions[r].height = yukseklik((b["metin"], 46))
                else:       # birlesik hucre kendiliginden buyumez: uc satirlik yer birak
                    ws.row_dimensions[r].height = max(48.0, yukseklik((b["metin"], 46)))
                r += 1
                if b["not"]:
                    satir(r, "-")
                    birlestir(r, b["not"], font=gri)
                    ws.row_dimensions[r].height = yukseklik((b["not"], toplam))
                    r += 1
                continue
            if b["not"]:
                birlestir(r, b["not"], font=gri)
            ws.row_dimensions[r].height = yukseklik((b["metin"], 46), (b["not"], toplam))
            r += 1
            satir(r, f"{b['anahtar']}#h")
            baslar = [4 + sum(b["pay"][:i]) for i in range(len(b["pay"]))]
            for c, pay, (ad, _) in zip(baslar, b["pay"], b["sutunlar"]):
                birlestir(r, ad, c, pay, font=Font(bold=True), fill=dolgu(zemin))
            ws.row_dimensions[r].height = yukseklik(*((ad, genislik * p) for p, (ad, _) in zip(b["pay"], b["sutunlar"])))
            r += 1
            for ornek in b["ornekler"]:
                satir(r, f"{b['anahtar']}#ornek")
                yaz(ws, r, 2, b.get("ornek_adi", "Örnek"), hiza=Alignment(horizontal="right", vertical="top"), font=gri)
                for c, pay, x in zip(baslar, b["pay"], ornek):
                    birlestir(r, x, c, pay, font=gri, fill=dolgu(_ACIK_GRI), yer=f"{b['anahtar']}#ornek")
                ws.row_dimensions[r].height = yukseklik(*((x, genislik * p) for p, x in zip(b["pay"], ornek)))
                r += 1
            tablolar[b["anahtar"]] = (r, r + b["satir"] - 1)
            for i in range(1, b["satir"] + 1):
                satir(r, f"{b['anahtar']}#{i}")
                yaz(ws, r, 2, i, hiza=Alignment(horizontal="right", vertical="top"),
                    font=Font(size=8, color="FF808080"))
                for c, pay, (_, secenekler) in zip(baslar, b["pay"], b["sutunlar"]):
                    birlestir(r, None, c, pay, hiza=sola, fill=dolgu(_SARI))
                    if secenekler:
                        liste_ekle(formul_listesi(secenekler), f"{get_column_letter(c)}{r}")
                ws.row_dimensions[r].height = 30          # iki satir yazi sigsin
                r += 1
        ws.freeze_panes = "B4"
        sayfa_ayari(ws, son, r - 1, None if basliksiz else "3:3")
    baslarken(kapak, sayfa_adlari)
    for i, metin in enumerate(basilan, start=1):
        gizli.cell(i, 4, metin).data_type = "s"
    gizli["B2"] = json.dumps(oneriler, ensure_ascii=False)
    gizli["B2"].data_type = "s"
    gizli.sheet_state = "hidden"
    wb.active = 0
    return wb


# ---------------------------------------------------------------- okuma

def satirlari_oku(yol: str | os.PathLike[str]) -> list[dict[str, Any]]:
    """Doldurulmus formun satirlari: {'sayfa','satir','anahtar','soru','durum','degerler','yabanci'}.

    'yabanci': B ve sonrasinda bizim basmadigimiz bir sey yazan sutun numaralari. Hangisinin cevap
    hucresi oldugunu cagiran bilir. Bozuk veya on bilgi formu olmayan dosyada ValueError.
    """
    from openpyxl import load_workbook

    try:
        wb = load_workbook(os.fspath(yol), data_only=False)
    except FileNotFoundError:
        raise
    except Exception as exc:          # bozuk zip, eski bicim, sifreli dosya
        raise ValueError(f"{os.path.basename(os.fspath(yol))} okunamadı; .xlsx olarak kaydedilmiş form olmalı") from exc
    if "_form" not in wb.sheetnames or wb["_form"]["A1"].value != FORM_IMZASI:
        raise ValueError(f"{os.path.basename(os.fspath(yol))} bir ön bilgi formu değil")
    if str(wb["_form"]["C1"].value) != SEMA_SURUM:
        raise ValueError(f"{os.path.basename(os.fspath(yol))}: formun şema sürümü tanınmıyor")

    def deger(h: Any) -> Any:
        return FORMUL if h.data_type == "f" else h.value

    basilan = {_duz(h.value) for h in wb["_form"]["D"] if h.value is not None}

    try:            # onerisi olmayan eski formda hucre bostur
        oneriler = json.loads(wb["_form"]["B2"].value or "{}")
    except (TypeError, ValueError):
        oneriler = {}

    def yabanci(h: Any, yer: str) -> bool:
        if h.data_type == "f":
            return True
        metin = "" if h.value is None else _duz(h.value)
        return metin != "" and metin not in basilan and f"{yer}|{metin}" not in basilan

    satirlar: list[dict[str, Any]] = []
    for ws in wb.worksheets:
        if ws.title == "_form":
            continue
        son = max(4, ws.max_column)
        for r in range(1, ws.max_row + 1):
            anahtar = str(ws.cell(r, 1).value or "").strip()
            yer = anahtar or ws.title
            satirlar.append({"sayfa": ws.title, "satir": r, "anahtar": anahtar, "oneri": oneriler.get(anahtar),
                             "soru": ws.cell(r, 2).value, "durum": deger(ws.cell(r, 3)),
                             "degerler": [deger(ws.cell(r, c)) for c in range(4, son + 1)],
                             "yabanci": [c for c in range(2, son + 1) if yabanci(ws.cell(r, c), yer)]})
    return satirlar


def bankadan_alanlar(sorular: list[dict[str, Any]], standartlar: list[str],
                     cevaplar: dict[str, Any]) -> list[str]:
    """Projede gereken gorev alanlari (iki asamanin sorularindan), banka sirasinda."""
    gereken = {s["alan"] for asama in soru_bankasi.ASAMALAR
               for s in soru_bankasi.form_sorulari(sorular, standartlar, asama, cevaplar)}
    return [a for a in soru_bankasi.ALANLAR if a in gereken]
