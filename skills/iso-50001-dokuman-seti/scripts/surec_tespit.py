#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
surec_tespit.py — Birim yapisi ve surec tespiti.

Birim listesini denetler, surec listesini uc yoldan (is akisi, birim, kutuphane) cikarir,
cevaplardan surec karti taslagi kurar ve tamlik sorularini uretir. Dosya okumaz, yazmaz;
veriler 00_HAFIZA/on_bilgi.json bicimindedir.
"""
from __future__ import annotations

import copy
import re
from typing import Any

import hafiza
import surec


def _yazi(deger: Any) -> str:
    return "" if deger is None else str(deger).strip()


def _sade(deger: Any) -> str:
    """Karsilastirma anahtari: Turkce kucuk harf, noktalama ve fazla bosluk yok."""
    return " ".join(re.sub(r"[\W_]+", " ", hafiza._tr_lower(_yazi(deger))).split())


def _anahtar(unvan: Any) -> str:
    """Unvan karsilastirmasi yalniz buyuk-kucuk harf ve bosluk farkini yok sayar."""
    return " ".join(hafiza._tr_lower(_yazi(unvan)).split())


def _unvan(deger: Any, birim: bool = True) -> str:
    """Unvan; kisi adi gibi gorunuyorsa bos (kisi adi hicbir dosyaya yazilmaz)."""
    metin = _yazi(deger)
    return "" if metin and hafiza._kisi_adi_mi(metin, birim=birim) else metin


def _karar(kayit: dict[str, Any]) -> str:
    return _yazi(kayit.get("karar")) or "var"


def _durum(kayit: dict[str, Any], alan: str) -> str:
    c = (kayit.get("cevaplar") or {}).get(alan)
    return _yazi(c.get("durum")) or "cevap" if isinstance(c, dict) else ""


def _cevap(kayit: dict[str, Any], alan: str) -> Any:
    """Firmanin cevabi; 'bilmiyor' ve 'yok' cevap degeri tasimaz."""
    return kayit["cevaplar"][alan].get("deger") if _durum(kayit, alan) == "cevap" else None


def _satirlar(kayit: dict[str, Any], alan: str) -> list[dict[str, Any]]:
    """Tablo cevabinin dolu satirlari."""
    deger = _cevap(kayit, alan)
    return [r for r in (deger if isinstance(deger, list) else [])
            if isinstance(r, dict) and any(_yazi(x) for x in r.values())]


def _sahip(kayit: dict[str, Any]) -> str:
    return _yazi(_cevap(kayit, "sahip_rol")) or _yazi(kayit.get("sahip_rol"))


def _liste(deger: Any) -> list[Any]:
    """'kutuphane' degeri tek ad veya ad listesidir."""
    return [deger] if isinstance(deger, str) else list(deger or [])


def _birlikte(*listeler: Any) -> list[Any]:
    """Listeleri sirayla ekler; yinelenen oge bir kez kalir."""
    sonuc: list[Any] = []
    for liste in listeler:
        sonuc += [x for x in liste or [] if x not in sonuc]
    return sonuc


# ---------------------------------------------------------------- birimler

def birim_hatalari(birimler: list[dict[str, Any]]) -> list[str]:
    """Birim listesindeki hatalar; bos liste = gecerli.

    Birden cok kok kabul edilir: yonetim kurulu ile genel mudur yan yana durabilir, formda
    "bagli oldugu birim" bos kalabilir. Ayni unvan birden cok birimi yonetebilir.
    """
    if not isinstance(birimler, list) or not birimler or not all(isinstance(b, dict) for b in birimler):
        return ["birimler: en az 1 birim içeren liste olmalı"]
    sema = []
    for b in birimler:
        sema.append({"birim": _yazi(b.get("birim"))})
        if _yazi(b.get("bagli")):
            sema[-1]["bagli"] = _yazi(b["bagli"])
    hatalar = [h.replace("organizasyon", "birimler", 1)
               for h in hafiza._organizasyon_hatalari({"organizasyon": sema})]
    gorulen: dict[str, str] = {}
    for i, (b, s) in enumerate(zip(birimler, sema)):
        onceki = gorulen.setdefault(_sade(s["birim"]), s["birim"])
        if onceki != s["birim"]:        # ayni yazilanlari organizasyon denetimi bildirir
            hatalar.append(f"birimler[{i}].birim: '{s['birim']}' yineleniyor ('{onceki}' ile aynı)")
        unvan = _yazi(b.get("yonetici_rol"))
        if unvan and hafiza._kisi_adi_mi(unvan):
            hatalar.append(f"birimler[{i}].yonetici_rol: '{unvan}' kişi adı gibi görünüyor; unvan yazın")
        kisi = b.get("kisi")
        if kisi not in (None, "") and not (hafiza._tam_sayi_mi(kisi) and kisi >= 0):
            hatalar.append(f"birimler[{i}].kisi: kişi sayısı 0 veya daha büyük tam sayı olmalı")
    return hatalar


def organizasyon_kur(birimler: list[dict[str, Any]], surecler: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Profildeki organizasyon[] bicimi; yalniz teyitli ('var') surecler birime baglanir."""
    sonuc: list[dict[str, Any]] = []
    konan: set[str] = set()
    for b in birimler:
        ad = _yazi(b.get("birim"))
        if not ad:
            continue
        kayit: dict[str, Any] = {"birim": ad}
        if _yazi(b.get("bagli")):
            kayit["bagli"] = _yazi(b["bagli"])
        nolar = [s["no"] for s in surecler
                 if _karar(s) == "var" and _sade(s.get("birim")) == _sade(ad) and s["no"] not in konan]
        if nolar:
            kayit["surecler"] = nolar
            konan.update(nolar)
        sonuc.append(kayit)
    return sonuc


# ---------------------------------------------------------------- surec listesi

_HER_KURULUSTA = "Her kuruluşta"
# Iki surec adini benzer yapmayan sozcukler
_ORTAK_SOZCUKLER = frozenset("ve veya ile süreç süreci işi işleri işlemi işlemleri yönetim yönetimi "
                             "alınır yapılır edilir hazırlanır verilir kontrol müşteri ürün".split())


def surec_adaylari(akis: list[dict[str, Any]], birimler: list[dict[str, Any]],
                   kutuphaneler: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """Uc yoldan gelen surecleri birlestirir. Yalniz adi ayni olan birlesir; benzer ad 'benzer' alaninda durur.

    Akis ve birimden gelen surec 'var', yalniz kutuphaneden gelen 'aday'dir. Surec sahibi tahmin edilmez.
    """
    adaylar: dict[str, dict[str, Any]] = {}

    def ekle(ad: str, kaynak: str, birim: str = "") -> dict[str, Any] | None:
        anahtar = _sade(ad)
        if not anahtar:
            return None
        a = adaylar.setdefault(anahtar, {
            "no": "", "ad": ad, "tur": "", "birim": "", "sahip_rol": "", "kaynak": [], "karar": "aday",
            "gerekce": "", "ne_zaman": "", "kutuphane": {}, "benzer": [], "cevaplar": {}})
        if kaynak not in a["kaynak"]:
            a["kaynak"].append(kaynak)
        if birim and not a["birim"]:
            a["birim"] = birim
        elif birim and _sade(birim) not in {_sade(x) for x in [a["birim"], *a.get("ek_birimler", [])]}:
            a.setdefault("ek_birimler", []).append(birim)
        return a

    for satir in akis or []:
        if a := ekle(_yazi(satir.get("is")), "akis", _yazi(satir.get("birim"))):
            a.update(karar="var", tur="Ana süreç")
    for b in birimler or []:
        for is_ in b.get("isler") or []:
            if a := ekle(_yazi(is_), "birim", _yazi(b.get("birim"))):
                a.update(karar="var", tur=a["tur"] or "Destek süreci")
    zorunlu: set[str] = set()
    for std, kutuphane in (kutuphaneler or {}).items():
        for girdi in kutuphane.get("surecler") or []:
            if not (a := ekle(girdi["ad"], "kutuphane")):
                continue
            if not a["kutuphane"]:
                a["tur"] = girdi["tur"]
            a["kutuphane"][std] = girdi["ad"]
            if girdi["ne_zaman"] == _HER_KURULUSTA:
                zorunlu.add(_sade(girdi["ad"]))
            a["ne_zaman"] = "" if _sade(girdi["ad"]) in zorunlu else a["ne_zaman"] or girdi["ne_zaman"]

    sonuc = list(adaylar.values())
    if len(sonuc) > 99:
        raise ValueError(f"süreç listesi 99 süreci geçemez ({len(sonuc)} aday)")
    sozcukler = [set(_sade(a["ad"]).split()) - _ORTAK_SOZCUKLER for a in sonuc]
    for i, a in enumerate(sonuc):
        a["no"] = f"SR-{i + 1:02d}"
        a["benzer"] = [b["ad"] for j, b in enumerate(sonuc) if j != i and sozcukler[i] & sozcukler[j]]
    return sonuc


def kutuphane_girdileri(surec_kaydi: dict[str, Any],
                        kutuphaneler: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Kayittaki 'kutuphane' alanindan {standart: kutuphane surec girdisi} kurar.

    Ayni standarttan iki girdi varsa maddeleri birlesir; risk, kanit ve KPI onerileri art arda gelir.
    """
    sonuc: dict[str, dict[str, Any]] = {}
    for std, adlar in (surec_kaydi.get("kutuphane") or {}).items():
        aranan = [_sade(ad) for ad in _liste(adlar)]
        girdiler = [g for a in aranan
                    for g in (kutuphaneler.get(std) or {}).get("surecler") or [] if _sade(g.get("ad")) == a]
        if not girdiler:
            continue
        sonuc[std] = dict(girdiler[0], maddeler=_birlikte(*(g.get("maddeler") for g in girdiler)))
        for alan in ("riskler", "kanitlar", "kpi"):
            sonuc[std][alan] = [x for g in girdiler for x in g.get(alan) or []]
    return sonuc


# ---------------------------------------------------------------- birlestirme

_BOSTA_DOLAN = ("tur", "birim", "gerekce")


def birlestir(surecler: list[dict[str, Any]], kaynak_no: str, hedef_no: str) -> list[dict[str, Any]]:
    """Kaynak sureci hedefe katar ve yeni liste doner; girdi degismez, numaralar kaymaz.

    Hedefin adi, birimi, sahibi ve cevaplari kalir; bosluklar kaynaktan dolar. Ustte kalmayan
    kaynak cevabi 'birlesen_cevaplar' altinda durur.
    """
    sonuc = copy.deepcopy(surecler)
    nolar = {s.get("no"): s for s in sonuc}
    if kaynak_no == hedef_no:
        raise ValueError(f"{kaynak_no}: süreç kendisiyle birleştirilemez")
    if eksik := [no for no in (kaynak_no, hedef_no) if no not in nolar]:
        raise ValueError(f"süreç listesinde yok: {', '.join(eksik)}")
    kaynak, hedef = nolar[kaynak_no], nolar[hedef_no]
    ad = _yazi(kaynak.get("ad"))
    cevaplar = hedef.setdefault("cevaplar", {})
    sakli = hedef.setdefault("birlesen_cevaplar", {})
    for alan, liste in (kaynak.get("birlesen_cevaplar") or {}).items():
        sakli.setdefault(alan, []).extend(liste)

    def sakla(alan: str, cevap: dict[str, Any], kaynak_adi: str = ad) -> None:
        sakli.setdefault(alan, []).append({**cevap, "ad": kaynak_adi})

    for alan, cevap in (kaynak.get("cevaplar") or {}).items():
        mevcut = cevaplar.get(alan)
        if alan == "sahip_rol" and _sahip(hedef):
            sakla(alan, cevap)
        elif mevcut is None:
            cevaplar[alan] = cevap
        elif mevcut.get("durum") == "bilmiyor" and cevap.get("durum") != "bilmiyor":   # bilmiyorum cevap degil
            sakla(alan, mevcut, _yazi(hedef.get("ad")))
            cevaplar[alan] = cevap
        else:
            sakla(alan, cevap)
    diger_sahip = _yazi(kaynak.get("sahip_rol"))
    if diger_sahip and _sahip(hedef) and _anahtar(diger_sahip) != _anahtar(_sahip(hedef)):
        sakla("sahip_rol", {"durum": "cevap", "deger": diger_sahip})
    for alan in _BOSTA_DOLAN:
        if not _yazi(hedef.get(alan)):
            hedef[alan] = _yazi(kaynak.get(alan))
    if diger_sahip and not _sahip(hedef):       # cevapla verilen sahip de sahiptir
        hedef["sahip_rol"] = diger_sahip

    standart: dict[str, dict[str, Any]] = {}    # standart basina tek baglanti
    for g in copy.deepcopy([*(hedef.get("standart") or []), *(kaynak.get("standart") or [])]):
        onceki = standart.setdefault(g.get("std"), g)
        if onceki is g:
            continue
        onceki["maddeler"] = _birlikte(onceki.get("maddeler"), g.get("maddeler"))
        if not _yazi(onceki.get("nasil")):
            onceki["nasil"] = g.get("nasil") or ""
        elif _yazi(g.get("nasil")) and _yazi(g["nasil"]) != _yazi(onceki["nasil"]):
            sakla("standart", {"durum": "cevap", "deger": g})
    if standart:
        hedef["standart"] = list(standart.values())
    if not sakli:
        del hedef["birlesen_cevaplar"]

    if _karar(kaynak) == "var":
        hedef["karar"] = "var"
    hedef["kaynak"] = _birlikte(hedef.get("kaynak"), kaynak.get("kaynak"))
    kutuphane = hedef.setdefault("kutuphane", {})
    for std, adlar in (kaynak.get("kutuphane") or {}).items():
        birlesik = _birlikte(_liste(kutuphane.get(std)), _liste(adlar))
        kutuphane[std] = birlesik[0] if len(birlesik) == 1 else birlesik
    hedef["birlesen"] = _birlikte(hedef.get("birlesen"), [ad], kaynak.get("birlesen"))
    hedef["birlesen_no"] = _birlikte(hedef.get("birlesen_no"), [kaynak_no], kaynak.get("birlesen_no"))
    ek: dict[str, str] = {}
    for b in [*(hedef.get("ek_birimler") or []), kaynak.get("birim"), *(kaynak.get("ek_birimler") or [])]:
        if _sade(b) and _sade(b) != _sade(hedef["birim"]):
            ek.setdefault(_sade(b), b)
    if ek:
        hedef["ek_birimler"] = list(ek.values())
    else:
        hedef.pop("ek_birimler", None)

    sonuc.remove(kaynak)
    for s in sonuc:
        if "benzer" in s:
            s["benzer"] = [b for b in s["benzer"] if _sade(b) != _sade(ad)]
    return sonuc


def liste_birlestir(eski: list[dict[str, Any]], yeni: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """surec_adaylari yeniden kosulunca: eski kayit (numara, karar, cevap, sahip) kalir, yalniz yeni ad eklenir.

    Birlestirilmis ad geri gelmez. Yeni standart ve kaynak eklenir, bos birim ve sahip dolar, firmada
    goruldugu ogrenilen aday "var" olur; verilmis "yok" karari degismez.
    """
    sonuc = copy.deepcopy(eski)
    harita = _surec_haritasi(sonuc)
    birlesenler = {_sade(ad) for s in sonuc for ad in s.get("birlesen") or []}
    son = max((int(no[3:]) for s in sonuc for no in [s.get("no"), *(s.get("birlesen_no") or [])]
               if hafiza.SUREC_NO_RE.fullmatch(_yazi(no))), default=0)
    for y in yeni:
        kayit = harita.get(_sade(y.get("ad")))
        benzer = [b for b in y.get("benzer") or [] if _sade(b) not in birlesenler]
        if kayit is None:
            son += 1
            if son > 99:
                raise ValueError("süreç listesi 99 süreci geçemez")
            kayit = dict(copy.deepcopy(y), no=f"SR-{son:02d}", benzer=benzer)
            sonuc.append(kayit)
            harita[_sade(kayit.get("ad"))] = kayit
            continue
        # birlestirilen ad geri gelmez, ama getirdigi standart ve birim bilgisi surecin kendisine islenir
        for std, adlar in (y.get("kutuphane") or {}).items():
            kutuphane = kayit.get("kutuphane") or {}
            hepsi = _birlikte(_liste(kutuphane.get(std)), _liste(adlar))
            kayit["kutuphane"] = {**kutuphane, std: hepsi[0] if len(hepsi) == 1 else hepsi}
        kayit["kaynak"] = _birlikte(kayit.get("kaynak"), y.get("kaynak"))
        for alan in ("birim", "sahip_rol"):
            if _karar(kayit) != "yok" and not _yazi(kayit.get(alan)) and _yazi(y.get(alan)):
                kayit[alan] = y[alan]
        if _karar(kayit) == "aday" and _karar(y) == "var":
            kayit["karar"] = "var"
        if _sade(y.get("ad")) == _sade(kayit.get("ad")) and not kayit.get("benzer"):
            kayit["benzer"] = [b for b in benzer if _sade(b) != _sade(kayit.get("ad"))]
    return sonuc


# ---------------------------------------------------------------- surec sorulari

LISTEDEN_GELEN = ("no", "kart", "ad", "tur", "birim")      # surec listesinden gelir, sorulmaz
TURETILEN = ("musteri",)        # ciktilar.kime'den cikar, sorulmaz; kayitta acik cevap varsa o gecerli


def _soru(no: str, alanlar: tuple[str, ...], soru: str, neden: str, ornek: str,
          **sutunlar: tuple[str, ...]) -> dict[str, Any]:
    return {"no": no, "alanlar": list(alanlar), "soru": soru, "neden": neden, "ornek": ornek,
            "tur": "tablo" if sutunlar else "metin", "sutunlar": {a: list(s) for a, s in sutunlar.items()}}


SUREC_SORULARI: list[dict[str, Any]] = [
    _soru("P-01", ("amac",), "Bu iş firmaya ne sağlar?",
          "Süreç kartının amaç satırı bu cevaptan yazılır.",
          "Müşterinin istediğini teslim edilebilir bir siparişe çevirir."),
    _soru("P-02", ("baslangic", "bitis"), "Bu iş ne zaman başlar, ne zaman bitmiş sayılır?",
          "Sürecin nerede başlayıp bittiği belli olunca iki süreç arasında sahipsiz iş kalmaz.",
          "Başlar: müşteri teklif ister. Biter: sipariş onaylanır."),
    _soru("P-03", ("girdiler", "ciktilar"), "Bu işe kimden ne gelir, bu işten kime ne gider?",
          "Süreçlerin birbirine nasıl bağlandığı bu tablodan çıkar.",
          "Gelen: teklif talebi, müşteriden. Giden: onaylı sipariş, Üretim Planlama sürecine.",
          girdiler=("ne", "kimden"), ciktilar=("ne", "kime")),
    _soru("P-04", ("adimlar",), "Sırayla 3–7 adımda neler yapılır ve her adımı hangi unvan yapar?",
          "Kartın akış şeması ve sorumlulukları buradan çizilir. Kişi adı yazılmaz.",
          "Teklif ver: Satış Uzmanı fiyatı ve teslim süresini yazar.", adimlar=("ad", "kim", "is")),
    _soru("P-05", ("sahip_rol", "lokasyon"), "Sonuçtan hangi unvan sorumlu ve iş nerede yapılır?",
          "Her sürecin tek sorumlusu olur; işin yapıldığı yer de karta yazılır.", "Satış Müdürü, Gebze fabrika."),
    _soru("P-06", ("kaynak", "dis_kaynak"), "Hangi program, makine veya dış firma kullanılır?",
          "Kullanılan kaynak ve dış firma karta yazılır.", "ERP programı; nakliye dış firmada."),
    _soru("P-07", ("riskler",), "Bu işte en son ne ters gitti, nasıl önleniyor ve kabul edilemez sınır ne?",
          "Risk listesi firmanın yaşadığı olaylardan kurulur.",
          "Yetişmeyecek tarih verildi. Önlem: teklif öncesi kapasite kontrolü. Sınır: geciken sipariş olmamalı.",
          riskler=("ne", "kontrol", "olcut")),
    _soru("P-08", ("kpi",), "İyi gittiğini hangi rakamlardan anlıyorsunuz ve bugünkü değerleri ne?",
          "Hedef ve gösterge takibi bu rakamlardan kurulur.",
          "Siparişe dönen teklif, kabul edilen / verilen teklif, %, yüksek iyi, hedef 40, bugün 28, aylık, "
          "ERP teklif listesi.",
          kpi=("ad", "formul", "birim", "yon", "hedef", "baslangic", "siklik", "kaynak")),
    _soru("P-09", ("kanitlar",), "Yapıldığını hangi kayıt gösterir, kayıt nerede ve ne kadar saklanır?",
          "Denetimde sürecin işlediği bu kayıtlarla gösterilir.", "Teklif kaydı, ERP, 5 yıl.",
          kanitlar=("kayit", "yer", "saklama")),
    _soru("P-10", ("yetkinlik",), "Bu işi yapmak için hangi eğitim veya belge şart?",
          "Yetkinlik şartı karta ve eğitim planına yazılır.", "Ürün eğitimi."),
]


# ---------------------------------------------------------------- kart taslagi

_RISK_TURLERI = ("Risk", "Fırsat")

# 40, "32,5", "%95" okunur; "1.000" ve "yaklasik 80" okunmaz
_SAYI_RE = re.compile(r"-?\d+(,\d+)?|-?\d+\.\d{1,2}")


def _sayi(deger: Any) -> int | float | None:
    if isinstance(deger, str):
        metin = deger.strip().strip("%").strip()
        if not _SAYI_RE.fullmatch(metin):
            return None
        deger = float(metin.replace(",", "."))
        deger = int(deger) if deger.is_integer() else deger
    return deger if surec._sayi(deger) else None


def _surec_haritasi(surecler: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Surec adi ve numarasi -> surec kaydi; birlestirilen ad ve numara da hedef surece gider.

    Ayni adli kayitlardan 'var' olan kazanir.
    """
    harita = {_sade(x): s for s in surecler
              for x in [*(s.get("birlesen") or []), *(s.get("birlesen_no") or [])] if _sade(x)}
    sirali = sorted(surecler, key=lambda s: _karar(s) == "var")
    harita.update({_sade(s.get(a)): s for a in ("no", "ad") for s in sirali if _sade(s.get(a))})
    return harita


def _taraflar(metin: Any, harita: dict[str, dict[str, Any]]) -> list[tuple[str, dict[str, Any] | None]]:
    """'Müşteri, SR-02' -> [(ad, surec kaydi veya None)]."""
    metin = _yazi(metin)
    parcalar = [metin] if _sade(metin) in harita else [p.strip() for p in re.split(r"[,;]", metin) if p.strip()]
    return [(p, harita.get(_sade(p))) for p in parcalar]


def _akis_alanlari(kayit: dict[str, Any], surecler: list[dict[str, Any]] | None) -> dict[str, Any]:
    """Girdi ve cikti tablolarindan girdiler, ciktilar, onceki, sonraki ve musteri."""
    harita = _surec_haritasi(surecler or [])
    birimler = {_sade(b) for s in [*(surecler or []), kayit]
                for b in [s.get("birim"), *(s.get("ek_birimler") or [])]}
    sonuc: dict[str, Any] = {}
    dis: list[str] = []
    for alan, yan, bag in (("girdiler", "kimden", "onceki"), ("ciktilar", "kime", "sonraki")):
        metinler: list[str] = []
        nolar: list[str] = []
        for r in _satirlar(kayit, alan):
            ne = _yazi(r.get("ne"))
            if not ne:
                continue
            adlar = []
            for ad, hedef in _taraflar(r.get(yan), harita):
                if hedef:
                    adlar.append(hedef["ad"])
                    if _karar(hedef) == "var":
                        nolar.append(hedef["no"])
                    continue
                adlar.append(ad)
                if hafiza.SUREC_NO_RE.fullmatch(ad):
                    if surecler is None:
                        nolar.append(ad)
                elif alan == "ciktilar" and _sade(ad) not in birimler:
                    dis.append(ad)
            metinler.append(f"{ne} ({', '.join(adlar)})" if adlar else ne)
        deger = _cevap(kayit, alan)     # gorusmede duz metin yazilmis olabilir
        sonuc[alan] = ", ".join(metinler) or (deger.strip() if isinstance(deger, str) else "")
        sonuc[bag] = [n for n in dict.fromkeys(nolar) if n != kayit.get("no")]
    sonuc["musteri"] = _yazi(_cevap(kayit, "musteri")) or ", ".join(dict.fromkeys(dis))
    return sonuc


def _secenek(deger: str, secenekler: tuple[str, ...]) -> str:
    return next((s for s in secenekler if _sade(s) == _sade(deger)), deger)


def _kutuphane_kpi(std: str, k: dict[str, Any], sorumlu: str) -> dict[str, Any]:
    """Oneri: hedef onaysiz, baslangic olculmemis, kaynagini firma soyler."""
    return {**{a: k[a] for a in ("ad", "tur", "formul", "birim", "yon", "hedef", "uyari", "siklik")},
            "kaynak": "", "sorumlu": sorumlu, "madde": [f"{std}:{m}" for m in k["madde"]],
            "baslangic": None, "hedef_onay": False}


def _firma_kpi(r: dict[str, Any], adaylar: list[tuple[str, dict[str, Any]]], sahip: str) -> dict[str, Any]:
    """Firmanin gostergesi; bos alanlar ayni adli kutuphane gostergesinden tamamlanir, dolu alan ezilmez."""
    es = next((_kutuphane_kpi(s, k, sahip) for s, k in adaylar if _sade(k["ad"]) == _sade(r.get("ad"))), {})
    tur = _secenek(_yazi(r.get("tur")), surec.KPI_TURLERI) or es.get("tur") or surec.KPI_TURLERI[0]
    yon = _secenek(_yazi(r.get("yon")), surec.KPI_YONLERI) or es.get("yon", "")
    sinir = {a: _sayi(r.get(a)) if _yazi(r.get(a)) else es.get(a) for a in ("hedef", "uyari")}
    if not _yazi(r.get("uyari")) and None not in sinir.values():
        fark = sinir["hedef"] - sinir["uyari"]
        if (yon == "Yüksek iyi" and fark < 0) or (yon == "Düşük iyi" and fark > 0):
            sinir["uyari"] = None       # kutuphane siniri firmanin hedefiyle celisiyor
    maddeler = r.get("madde") or es.get("madde") or next(
        ([f"{s}:{m}" for m in k["madde"]] for s, k in adaylar if k["tur"] == tur), [])
    return {
        "ad": _yazi(r.get("ad")), "tur": tur,
        "formul": _yazi(r.get("formul")) or es.get("formul", ""),
        "birim": _yazi(r.get("birim")) or es.get("birim", ""),
        "yon": yon, **sinir,
        "siklik": _yazi(r.get("siklik")) or es.get("siklik", ""),
        "kaynak": _yazi(r.get("kaynak")),
        "sorumlu": _unvan(r.get("sorumlu"), birim=False) if _yazi(r.get("sorumlu")) else sahip,
        "madde": list(maddeler),
        "baslangic": _sayi(r.get("baslangic")),
        "hedef_onay": r.get("hedef_onay") is True and _sayi(r.get("hedef")) is not None,
    }


def _kpi_taslagi(kayit: dict[str, Any], kutuphane: dict[str, dict[str, Any]],
                 sahip: str) -> tuple[list[dict[str, Any]], list[str]]:
    """Firmanin gostergeleri; tur veya sayi eksigi kutuphaneden onerilir. (kpi, eksik)"""
    adaylar = [(std, k) for std, girdi in kutuphane.items() for k in girdi.get("kpi") or []]
    firma = _satirlar(kayit, "kpi")
    kpiler = [_firma_kpi(r, adaylar, sahip) for r in firma]
    eksik = ["kpi.baslangic" for r, k in zip(firma, kpiler) if _yazi(r.get("baslangic")) and k["baslangic"] is None]

    az, cok = surec.KPI_SAYISI

    def oner(uygun) -> None:
        adlar = {_sade(k["ad"]) for k in kpiler}
        for std, k in adaylar:
            if len(kpiler) < cok and _sade(k["ad"]) not in adlar and uygun(k):
                kpiler.append(_kutuphane_kpi(std, k, sahip))
                return

    for tur in surec.KPI_TURLERI:
        if all(k["tur"] != tur for k in kpiler):
            oner(lambda k, tur=tur: k["tur"] == tur)
    while len(kpiler) < az:
        onceki = len(kpiler)
        oner(lambda k: True)
        if len(kpiler) == onceki:
            break

    if not kpiler:
        return [], ["kpi"]
    if not az <= len(kpiler) <= cok:
        eksik.append("kpi")
    if not set(surec.KPI_TURLERI) <= {k["tur"] for k in kpiler}:
        eksik.append("kpi.tur")
    for i, k in enumerate(kpiler, start=1):
        k["no"] = f"KPI-{kayit['no'][3:]}-{i}"
        eksik += [f"kpi.{a}" for a in surec._KPI_METIN if not k[a]]
        eksik += [f"kpi.{a}" for a, gecerli in (("tur", surec.KPI_TURLERI), ("yon", surec.KPI_YONLERI))
                  if k[a] not in gecerli]
        eksik += [f"kpi.{a}" for a in ("hedef", "uyari") if k[a] is None]
        if not k["madde"]:
            eksik.append("kpi.madde")
        if k["hedef"] is not None and k["uyari"] is not None:
            fark = k["hedef"] - k["uyari"]
            if (k["yon"] == "Yüksek iyi" and fark < 0) or (k["yon"] == "Düşük iyi" and fark > 0):
                eksik.append("kpi.uyari")
    return kpiler, eksik


def kart_taslagi(surec_kaydi: dict[str, Any], kutuphane: dict[str, dict[str, Any]] | None,
                 surecler: list[dict[str, Any]] | None = None) -> tuple[dict[str, Any], list[str]]:
    """Surec kaydindan kart taslagi ve eksik alan adlari.

    kutuphane: kutuphane_girdileri() ciktisi veya None. surecler: surec listesi; verilirse girdi ve
    ciktidaki surec adlari onceki/sonraki olur. Firmanin vermedigi bilgi uydurulmaz.
    """
    kayit, kutuphane = surec_kaydi, kutuphane or {}
    no = kayit["no"]
    sahip = _unvan(_sahip(kayit), birim=False)
    akis = _akis_alanlari(kayit, surecler)

    def metin(alan: str) -> str:
        return _yazi(_cevap(kayit, alan)) or ("Yok" if _durum(kayit, alan) == "yok" else "")

    adimlar = [{a: _yazi(r.get(a)) for a in ("ad", "kim", "is")} for r in _satirlar(kayit, "adimlar")]
    for r in adimlar:
        r["kim"] = _unvan(r["kim"])
    riskler = [{a: _yazi(r.get(a)) for a in surec._LISTELER["riskler"]} for r in _satirlar(kayit, "riskler")]
    for r in riskler:       # soru "ne ters gitti" diye sorar; turu yazilmayan satir risktir
        tur = _secenek(r["tur"] or "Risk", _RISK_TURLERI)
        r["tur"] = tur if tur in _RISK_TURLERI else ""      # taninmayan tur eksik sayilir
    kanitlar = [{**{a: _yazi(r.get(a)) for a in surec._LISTELER["kanitlar"]},
                 **({"maddeler": r["maddeler"]} if r.get("maddeler") else {})}
                for r in _satirlar(kayit, "kanitlar")]
    standart = copy.deepcopy(kayit.get("standart")) or [
        {"std": std, "maddeler": list(g.get("maddeler") or []), "nasil": ""} for std, g in kutuphane.items()]
    kpiler, kpi_eksik = _kpi_taslagi(kayit, kutuphane, sahip)

    kart = {
        "no": no, "kart": kayit.get("kart") or f"YS-SK-{no[3:]}", "ad": _yazi(kayit.get("ad")),
        "tur": _yazi(kayit.get("tur")), "sahip_rol": sahip, "birim": _unvan(kayit.get("birim")),
        "lokasyon": metin("lokasyon"),
        **{a: _yazi(_cevap(kayit, a)) for a in ("amac", "baslangic", "bitis")},
        **akis,
        **{a: metin(a) for a in ("kaynak", "yetkinlik", "dis_kaynak")},
        "adimlar": adimlar, "standart": standart, "riskler": riskler, "kpi": kpiler, "kanitlar": kanitlar,
    }

    eksik = [a for a in surec._ZORUNLU_METIN if not kart[a]]
    if kart["tur"] not in hafiza.SUREC_TURLERI:
        eksik.append("tur")
    for alan, alt_alanlar in surec._LISTELER.items():
        if not kart[alan]:
            eksik.append(alan)
            continue
        eksik += [f"{alan}.{a}" for r in kart[alan] for a in alt_alanlar if not _yazi(r.get(a))]
        if alan == "standart" and any(not r.get("maddeler") for r in kart[alan]):
            eksik.append("standart.maddeler")
    return kart, list(dict.fromkeys(eksik + kpi_eksik))


# ---------------------------------------------------------------- tamlik

TAMLIK_TURLERI = ("surecsiz_birim", "sahipsiz_surec", "cift_sahip", "alicisiz_cikti", "kaynaksiz_girdi",
                  "semada_olmayan_unvan", "sahipsiz_madde", "eksik_zorunlu_surec", "sahipsiz_gorev_alani")
_ALAN_ADLARI = {
    "yonetim": "Yönetim", "kalite": "Kalite", "ik": "İnsan kaynakları", "bilgi_islem": "Bilgi işlem",
    "satin_alma": "Satın alma", "operasyon": "Operasyon", "satis": "Satış", "isg": "İş sağlığı ve güvenliği",
    "cevre": "Çevre", "hukuk": "Hukuk", "finans": "Finans",
}
_UNVAN_AYRACI = re.compile(r"\s*(?:/|,|&|\+|\bve\b)\s*", re.IGNORECASE)
_EN_COK_MADDE_ADI = 5


def _unvanlar(metin: str, sema: set[str]) -> list[str]:
    """'A / B' veya 'A ve B', ikisi de semadaysa iki unvan; 'Satış ve Pazarlama Müdürü' tek unvan."""
    if _anahtar(metin) in sema:
        return [metin]
    parcalar = [p for p in _UNVAN_AYRACI.split(metin) if p]
    return parcalar if len(parcalar) > 1 and all(_anahtar(p) in sema for p in parcalar) else [metin]


def tamlik(on_bilgi: dict[str, Any], kutuphaneler: dict[str, dict[str, Any]],
           maddeler: dict[str, list[dict[str, Any]]]) -> list[dict[str, str]]:
    """Birim ve surec listesindeki bosluklar: firmaya sorulacak {'tur', 'konu', 'soru'} satirlari.

    Yalniz teyitli ('var') surec surec sayilir; 'aday' ve 'yok' zorunlu sureci karsilamaz.
    """
    birimler = [b for b in on_bilgi.get("birimler") or [] if _yazi(b.get("birim"))]
    tum = on_bilgi.get("surecler") or []
    var = [s for s in tum if _karar(s) == "var"]
    satirlar: list[dict[str, str]] = []

    def sor(tur: str, konu: str, soru: str) -> None:
        satirlar.append({"tur": tur, "konu": konu, "soru": soru})

    # Surecsiz birim: kendisinde veya altinda surec olan birim sorulmaz
    dolu = {_sade(x) for s in var for x in [s.get("birim"), *(s.get("ek_birimler") or [])] if _sade(x)}
    ust = {_sade(b["birim"]): _sade(b.get("bagli")) for b in birimler}
    for anahtar in list(dolu):
        p = ust.get(anahtar)
        while p and p not in dolu:
            dolu.add(p)
            p = ust.get(p)
    for b in birimler:
        if _sade(b["birim"]) not in dolu:
            ad = _yazi(b["birim"])
            sor("surecsiz_birim", ad, f"\"{ad}\" biriminin işi süreç listesinde yok. Bu birim hangi işleri yapıyor?")

    # Sahip, cift sahip ve semadaki unvanlar
    sema = {_anahtar(u) for u in [*(b.get("yonetici_rol") for b in birimler),
                                  *(r.get("unvan") for r in on_bilgi.get("roller") or [])] if _yazi(u)}
    yabanci: dict[str, tuple[str, list[str]]] = {}
    gruplar: dict[str, list[dict[str, Any]]] = {}
    for s in var:
        ad, sahip = _yazi(s.get("ad")), _sahip(s)
        gruplar.setdefault(_sade(ad), []).append(s)
        sahipler = _unvanlar(sahip, sema) if sahip else []
        if not sahip and s.get("ek_birimler"):
            yazan = ", ".join([s.get("birim", ""), *s["ek_birimler"]])
            sor("cift_sahip", ad, f"\"{ad}\" işini birden çok birim yazmış: {yazan}. Sonuçtan hangi unvan sorumlu?")
        elif not sahip:
            sor("sahipsiz_surec", ad, f"\"{ad}\" sürecinin sonucundan hangi unvan sorumlu?")
        elif len(sahipler) > 1:
            sor("cift_sahip", ad, f"\"{ad}\" süreci için iki unvan yazılmış: {sahip}. Sonuçtan hangisi sorumlu?")
        unvanlar = sahipler + [_yazi(r.get(a)) for alan, a in (("adimlar", "kim"), ("kpi", "sorumlu"))
                               for r in _satirlar(s, alan)]
        for metin in unvanlar:
            for unvan in _unvanlar(metin, sema) if metin else []:
                if _anahtar(unvan) in sema:
                    continue
                adlar = yabanci.setdefault(_anahtar(unvan), (unvan, []))[1]
                if ad not in adlar:
                    adlar.append(ad)
    for grup in gruplar.values():
        yazilan = list({(_anahtar(_sahip(s)), _sade(s.get("birim"))): (_sahip(s), _yazi(s.get("birim")))
                        for s in grup}.values())
        if len(yazilan) > 1:
            ad = _yazi(grup[0].get("ad"))
            kimler = "; ".join(", ".join(x for x in cift if x) or "sahipsiz" for cift in yazilan)
            sor("cift_sahip", ad, f"\"{ad}\" süreci birden çok kez yazılmış ({kimler}). "
                                  "Bu tek süreç mi, sonuçtan hangi unvan sorumlu?")

    # Alicisiz cikti, kaynaksiz girdi
    harita = _surec_haritasi(tum)
    for s in var:
        ad = _yazi(s.get("ad"))
        for alan, yan, tur, soru, yon in (
                ("ciktilar", "kime", "alicisiz_cikti", "çıktısını kim alıyor?", "çıktısını alan olarak"),
                ("girdiler", "kimden", "kaynaksiz_girdi", "girdisi nereden geliyor?", "girdisini veren olarak")):
            for r in _satirlar(s, alan):
                ne = _yazi(r.get("ne"))
                if not ne:
                    continue
                taraflar = _taraflar(r.get(yan), harita)
                kopuk = not taraflar or any(_karar(hedef) == "yok" if hedef else hafiza.SUREC_NO_RE.fullmatch(metin)
                                            for metin, hedef in taraflar)
                teyitsiz = [h["ad"] for _, h in taraflar if h and _karar(h) != "var"]
                if kopuk:
                    sor(tur, f"{ad}: {ne}",
                        f"\"{ad}\" sürecinin \"{ne}\" {soru} Bir süreç, müşteri veya başka bir taraf yazın.")
                elif teyitsiz:
                    sor(tur, f"{ad}: {ne}",
                        f"\"{ad}\" sürecinin \"{ne}\" {yon} \"{teyitsiz[0]}\" süreci yazılmış; bu süreç henüz teyit "
                        "edilmedi. Sizde var mı?")

    for unvan, adlar in yabanci.values():
        sor("semada_olmayan_unvan", unvan,
            f"\"{unvan}\" unvanı organizasyon şemasında yok ({', '.join(adlar)}). "
            "Bu, şemadaki hangi unvan? Yoksa şemaya eklenecek mi?")

    # Hicbir surece dusmeyen madde
    for std, liste in maddeler.items():
        atiflar: set[str] = set()
        for s in var:
            atiflar.update(kutuphane_girdileri(s, kutuphaneler).get(std, {}).get("maddeler") or [])
            atiflar.update(m for r in s.get("standart") or [] if r.get("std") == std for m in r.get("maddeler") or [])
        bos = [m for m in liste if not any(m["no"] == a or m["no"].startswith(f"{a}.") for a in atiflar)]
        if bos:
            adlar = ", ".join(f"{m['no']} {m.get('ad', '')}".strip() for m in bos[:_EN_COK_MADDE_ADI])
            kalan = len(bos) - _EN_COK_MADDE_ADI
            adlar += f" ve {kalan} konu daha" if kalan > 0 else ""
            sor("sahipsiz_madde", f"{surec.standart_adi(std)}: {', '.join(m['no'] for m in bos)}",
                f"{surec.standart_adi(std)} için şu konular hiçbir süreçte görünmüyor: {adlar}. "
                "Bu işleri hangi süreç yapıyor?")

    # Her kurulusta beklenen ama listede olmayan surec
    zorunlu = {_sade(g["ad"]): g["ad"] for k in kutuphaneler.values() for g in k.get("surecler") or []
               if g.get("ne_zaman") == _HER_KURULUSTA}

    def karsilar(s: dict[str, Any], anahtar: str) -> bool:
        adlar = [s.get("ad"), *(s.get("birlesen") or []),
                 *(x for v in (s.get("kutuphane") or {}).values() for x in _liste(v))]
        return anahtar in {_sade(x) for x in adlar}

    var_adlari = {_yazi(s.get("ad")) for s in var}
    for anahtar, ad in zorunlu.items():
        if any(karsilar(s, anahtar) for s in var):
            continue
        kayit = next((s for s in tum if karsilar(s, anahtar)), {})
        benzer = [b for b in kayit.get("benzer") or [] if b in var_adlari]
        if kayit and _karar(kayit) == "yok":
            soru = (f"\"{ad}\" süreci için \"yok\" denmiş, ama her kuruluşta beklenir. "
                    "Bu işi sizde kim, hangi adla yapıyor?")
        elif benzer:
            soru = f"\"{ad}\" işini \"{benzer[0]}\" süreci mi karşılıyor, yoksa ayrı bir süreç mi?"
        elif kayit:
            soru = f"\"{ad}\" süreci sizde var mı? Bu iş her kuruluşta beklenir."
        else:
            soru = f"\"{ad}\" süreci listede yok. Bu işi sizde kim, hangi adla yapıyor?"
        sor("eksik_zorunlu_surec", ad, soru)

    # Birimi olmayan gorev alani
    birim_adlari = {_sade(b["birim"]) for b in birimler}
    for alan, birim in (on_bilgi.get("alan_birim") or {}).items():
        if _sade(birim) != "bizde yok" and _sade(birim) not in birim_adlari:
            ad, yazilan = _ALAN_ADLARI.get(alan, alan), _yazi(birim)
            sor("sahipsiz_gorev_alani", ad,
                (f"{yazilan} şemada yok. " if yazilan else "")
                + f"{ad} işleri hangi birimde yapılıyor? Şemadaki bir birim adını veya \"Bizde yok\" yazın.")

    return sorted(satirlar, key=lambda x: TAMLIK_TURLERI.index(x["tur"]))
