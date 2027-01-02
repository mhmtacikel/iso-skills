#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
on_bilgi.py — On bilgi toplama: form, okuma, eksik listesi ve profile isleme.

Kayit <proje>/00_HAFIZA/on_bilgi.json dosyasindadir. Standartlar profilden gelir.

Kullanim:
    python on_bilgi.py arastirma --proje <klasor> [--sablon | --onayla | --sonucsuz NEDEN]
    python on_bilgi.py form     --proje <klasor> --asama baslangic|birim [--birim AD]
    python on_bilgi.py oku      --proje <klasor> <dolu_form.xlsx>
    python on_bilgi.py birimler --proje <klasor> <birimler.json>
    python on_bilgi.py surecler --proje <klasor> [--karar SR-03=var|yok] [--gerekce M] [--birim AD] [--rol UNVAN]
                                [--ekle AD] [--birlestir KAYNAK HEDEF] [--onayla]
    python on_bilgi.py cevapla  --proje <klasor> S-014|SR-01.amac|alan.ik [DEGER] [--durum bilmiyor|yok]
    python on_bilgi.py eksik    --proje <klasor>
    python on_bilgi.py isle     --proje <klasor> [--uygula]

Cikis kodlari: 0 tamam, 1 kullanim hatasi, 2 ret
"""
from __future__ import annotations

import copy
import datetime
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

import firma_arastirma
import hafiza
import madde_matrisi
import on_bilgi_form as fm
import soru_bankasi
import surec
import surec_tespit
import ys_kimlik

KLASOR = Path(__file__).resolve().parent
DOSYA = os.path.join("00_HAFIZA", "on_bilgi.json")
KAYNAKLAR = ("form", "gorusme", "belge")
EN_COK = 15
SEMA_ZEMINI = "D9E2F3"
ONAY_EKSIGI = "SUREC-ONAYI"
TOPLAM_SORUSU, KAPSAM_SORUSU = "S-005", "S-018"      # toplam calisan, sertifika kapsamindaki calisan
_BOS = ("", None, [], {})
_sade = surec_tespit._sade


class ProfilYok(Exception):
    """Proje profili acilmamis: kullanim hatasi."""


def _bugun() -> str:
    return datetime.date.today().isoformat()


# ---------------------------------------------------------------- kayit ve profil

def _json_yaz(yol: Path, veri: Any) -> None:
    """Yarim dosya birakmaz: gecici dosyaya yazip yerine koyar."""
    gecici = yol.with_name(yol.name + ".gecici")
    hafiza.profil_yaz(gecici, veri)
    os.replace(gecici, yol)


def _json_oku(yol: Path) -> dict[str, Any]:
    veri = json.loads(yol.read_text(encoding="utf-8-sig"))
    if not isinstance(veri, dict):
        raise ValueError(f"{yol.name}: JSON kökü nesne olmalı")
    return veri


def _profil_yolu(proje: str | os.PathLike[str]) -> Path:
    return Path(proje) / "00_HAFIZA" / "proje_profili.json"


def _profil(proje: str | os.PathLike[str]) -> dict[str, Any]:
    yol = _profil_yolu(proje)
    if not yol.is_file():
        raise ProfilYok(f"{yol} yok; önce `hafiza.py olustur` ile proje açın")
    return hafiza.profil_oku(yol)


def _standartlar(profil: dict[str, Any]) -> list[str]:
    return [s["kod"] for s in profil.get("standartlar") or [] if isinstance(s, dict) and s.get("kod")]


def oku_kayit(proje: str | os.PathLike[str]) -> dict[str, Any] | None:
    """On bilgi kaydi; dosya yoksa None. Bozuk dosyada ValueError."""
    yol = Path(proje) / DOSYA
    return _json_oku(yol) if yol.is_file() else None


def yaz_kayit(proje: str | os.PathLike[str], kayit: dict[str, Any]) -> None:
    """Onayli arastirma kendi dosyasinda durur, kayda yazilmaz."""
    _json_yaz(Path(proje) / DOSYA, {a: x for a, x in kayit.items() if a != "arastirma"})


def _kayit(proje: str | os.PathLike[str]) -> dict[str, Any]:
    """Kayit; yoksa bos iskelet. Eksik anahtarlar tamamlanir."""
    kayit = oku_kayit(proje) or {}
    bos = {"sema_surum": "1", "cevaplar": {}, "alan_cevaplari": {}, "alan_birim": {}, "birimler": [],
           "surecler": [], "surec_listesi_onayi": None, "farklar": [], "okunan_surecler": []}
    yol = Path(proje) / firma_arastirma.ONAYLI_DOSYA
    return {**bos, **kayit, **({"arastirma": _json_oku(yol)} if yol.is_file() else {})}


def _banka(kayit: dict[str, Any]) -> list[dict[str, Any]]:
    """Soru bankasi ve onayli arastirmadan gelen firmaya ozel sorular."""
    a, cevaplar = kayit.get("arastirma") or {}, kayit.get("cevaplar") or {}
    # listeden cikan soru cevaplanmissa kalir: firmanin verdigi bilgi kaybolmaz
    ozel = [*(a.get("ozel_sorular") or []), *(x for x in a.get("eski_sorular") or [] if x["no"] in cevaplar)]
    return soru_bankasi.yukle() + [firma_arastirma.banka_kaydi(x, x["no"]) for x in ozel]


# ---------------------------------------------------------------- surec kutuphaneleri

def _kutuphane_adaylari(std: str) -> list[Path]:
    """Betik bir skill'in scripts/ klasorunde kopya olarak veya depoda calisir."""
    kok = KLASOR.parent
    kardes = Path(f"{std}-dokuman-seti") / "assets" / "surec_kutuphanesi.json"
    return [kok / "assets" / "surec_kutuphaneleri" / f"{std}.json", kok / "assets" / "surec_kutuphanesi.json",
            kok.parent / kardes, kok.parent / "skills" / kardes]


def kutuphaneler(profil: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Secili standartlarin surec kutuphaneleri; bulunamayan ve surumu tutmayan icin uyari yazar."""
    sonuc: dict[str, dict[str, Any]] = {}
    for st in profil.get("standartlar") or []:
        std = st.get("kod") if isinstance(st, dict) else None
        if not std:
            continue
        for yol in _kutuphane_adaylari(std):
            try:
                veri = _json_oku(yol) if yol.is_file() else {}
            except ValueError as exc:
                print(f"UYARI: {yol} okunamadı, atlandı: {exc}", file=sys.stderr)
                continue
            if veri.get("std") == std:
                sonuc[std] = veri
                break
        else:
            print(f"UYARI: {std} için süreç kütüphanesi bulunamadı", file=sys.stderr)
            continue
        istenen = str(st.get("surum") or "").split("+")[0].strip()
        if istenen and istenen != str(sonuc[std].get("surum")):
            print(f"UYARI: {std} süreç kütüphanesi {sonuc[std].get('surum')} sürümünde, proje {istenen}",
                  file=sys.stderr)
    return sonuc


def _maddeler(profil: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    sonuc = {}
    for st in profil.get("standartlar") or []:
        try:
            sonuc[st["kod"]] = madde_matrisi.maddeler_yukle(st["kod"], st.get("surum"))
        except (KeyError, ValueError) as exc:
            print(f"UYARI: {exc}", file=sys.stderr)
    return sonuc


# ---------------------------------------------------------------- deger okuma

def _metin(ham: Any) -> str:
    if ham is None:
        return ""
    if isinstance(ham, bool):
        return "Evet" if ham else "Hayır"
    if isinstance(ham, float) and ham.is_integer():
        ham = int(ham)
    if isinstance(ham, datetime.datetime):
        ham = ham.date()
    return str(ham).strip()


def _sayi(ham: Any) -> int | float:
    sayi = surec_tespit._sayi(ham)
    if sayi is None or sayi < 0:
        raise ValueError("sayı olmalı; yalnız rakam yazın (örnek: 16)")
    return int(sayi) if float(sayi).is_integer() else sayi


def _tarih(ham: Any) -> str:
    if isinstance(ham, datetime.date):
        return _metin(ham)[:10]
    for bicim in ("%Y-%m-%d", "%d.%m.%Y"):
        try:
            return datetime.datetime.strptime(_metin(ham), bicim).date().isoformat()
        except ValueError:
            pass
    raise ValueError("tarih olmalı (örnek: 31.01.2027)")


def _listeden(ham: Any, secenekler: list[str]) -> str:
    for s in secenekler:
        if _sade(s) == _sade(_metin(ham)):
            return s
    raise ValueError(f"listeden seçin: {', '.join(secenekler)}")


_YONLER = {"yükselmesi iyi": "Yüksek iyi", "yüksek iyi": "Yüksek iyi",
           "düşmesi iyi": "Düşük iyi", "düşük iyi": "Düşük iyi"}
_KISI_HATASI = "kişi adı yazılmış gibi görünüyor; unvan yazın"

# serbest metinde acik kisi isareti: "Sayin X", "X Bey", "X Hanim"; yakalanan parca kayda yazilmaz
_AD = r"[A-ZÇĞİÖŞÜ][^\W\d_]*"                            # buyuk harfle baslayan sozcuk
_AD_DEGIL = r"(?!(?:ve|ile|veya|sonra)\b)"                # "urunleri sayin ve ..."
_SAYIN_RE = re.compile(rf"\b(?:[Ss]ayın|SAYIN)[ \t]+(?:{_AD}(?:[ \t]+{_AD})*"
                       rf"|{_AD_DEGIL}[^\W\d_]{{2,}}(?:[ \t]+{_AD_DEGIL}[^\W\d_]{{2,}})?)")
_BEY_RE = re.compile(rf"(?:\b{_AD}[ \t]+)*\b[^\W\d_]{{2,}}[ \t]+(?:[Bb]ey|BEY|[Hh]anım|HANIM)\b")
_KISI_YERINE = "[unvan yazın]"
_KISI_UYARISI = f"kişi adı olabilir; ad kayda alınmadı, yerine \"{_KISI_YERINE}\" yazıldı; unvana çevirin."


def _unvan_sozcugu(sozcuk: str) -> bool:
    return hafiza._tr_lower(sozcuk) in hafiza.UNVAN_ANAHTAR_KELIMELER


def _korunur(sozcuk: str) -> bool:
    """Unvan ve birim sozcugu adin parcasi sayilmaz."""
    return _unvan_sozcugu(sozcuk) or hafiza._birim_sozcugu_mu(sozcuk)


def _sayin_yerine(eslesme: re.Match) -> str:
    """'Sayin Satis Muduru' ad degildir. Kucuk harfli ad yalniz cumle basinda sayilir ('malzemeyi sayin ve')."""
    sayin, *sozcukler = eslesme.group(0).split()
    oncesi = eslesme.string[:eslesme.start()].rstrip()
    if not sozcukler[0][0].isupper() and oncesi and oncesi[-1] not in ".!?:;":
        return eslesme.group(0)
    i = 0
    while i < len(sozcukler) and _korunur(sozcukler[i]):
        i += 1
    if i == len(sozcukler):
        return eslesme.group(0)
    return " ".join([sayin, *sozcukler[:i], _KISI_YERINE] if i else [_KISI_YERINE])


def _bey_yerine(eslesme: re.Match) -> str:
    """'Genel Mudur Bey' ad degildir. Ada bitisik buyuk harfli sozcukler, unvan veya birim sozcugune kadar adin
    parcasi sayilir: emin olunamayan durumda fazla silmek, ad sizdirmaktan iyidir."""
    sozcukler = eslesme.group(0).split()
    i = len(sozcukler) - 2                                   # "Bey" oncesindeki sozcuk
    if _unvan_sozcugu(sozcukler[i]):
        return eslesme.group(0)
    while i and not _korunur(sozcukler[i - 1]):
        i -= 1
    return " ".join([*sozcukler[:i], _KISI_YERINE])


def _kisi_temizle(metin: str) -> str:
    return _BEY_RE.sub(_bey_yerine, _SAYIN_RE.sub(_sayin_yerine, metin))


def _temizle(deger: Any) -> Any:
    """Cevaptaki butun metinlerden kisi adini cikarir (kisi adi hicbir dosyaya yazilmaz)."""
    if isinstance(deger, str):
        return _kisi_temizle(deger)
    if isinstance(deger, list):
        return [_temizle(x) for x in deger]
    if isinstance(deger, dict):
        return {a: _temizle(x) for a, x in deger.items()}
    return deger


def _tek_deger(ham: Any, tur: str, secenekler: list[str]) -> Any:
    """Tek hucrelik cevap; okunamazsa ValueError."""
    if ham is fm.FORMUL:
        raise ValueError("formül yazılmış; değeri elle yazın")
    if tur == "sayi":
        return _sayi(ham)
    if tur == "tarih":
        return _tarih(ham)
    if tur == "secenek":
        return _listeden(ham, secenekler)
    metin = _metin(ham)
    if tur == "unvan" and hafiza._kisi_adi_mi(metin):
        raise ValueError(_KISI_HATASI)
    if tur == "dosya" and re.match(r"([A-Za-z]:)?[\\/]", metin):     # tam yolda kullanici adi bulunur
        metin = re.split(r"[\\/]", metin.rstrip("\\/"))[-1]
    return metin


def _hucre(ham: Any, tur: str) -> Any:
    """Tablo hucresi; bos hucre ''."""
    if ham is fm.FORMUL:
        raise ValueError("formül yazılmış; değeri elle yazın")
    if not _metin(ham):
        return ""
    if tur == "sayi":
        return _sayi(ham)
    if tur == "ham":                         # hedef ve bugunku deger: sayi ise sayi kalir
        return ham if isinstance(ham, (int, float)) and not isinstance(ham, bool) else _metin(ham)
    if tur == "yon":
        if _metin(ham).lower() not in _YONLER:
            raise ValueError("\"Yükselmesi iyi\" veya \"Düşmesi iyi\" seçin")
        return _YONLER[_metin(ham).lower()]
    metin = _metin(ham)
    if tur in ("unvan", "kim", "birim", "birim_adi") and hafiza._kisi_adi_mi(metin, birim=tur != "unvan"):
        raise ValueError(_KISI_HATASI)
    return metin


_BIRIM_SUTUNLARI = ("Bağlı olduğu birim", "Hangi birim", "Hangi birim kullanıyor")


def _bank_sutunu(no: str, ad: str) -> str:
    if ad in ("Kişi sayısı", "Sıra"):
        return "sayi"
    if no == fm.BIRIM_SORUSU and ad == "Birim":
        return "birim_adi"
    if ad in _BIRIM_SUTUNLARI:
        return "birim"
    return "unvan" if "unvan" in _sade(ad) else "metin"


def _tanim(anahtar: str, sorular: dict[str, dict[str, Any]], kayit: dict[str, Any]) -> dict[str, Any] | None:
    """Anahtarin cevap turu: {'tur','secenekler','sutunlar': [(anahtar, tur)]}; taninmiyorsa None."""
    if anahtar.startswith("alan."):
        return {"tur": "alan", "secenekler": [], "sutunlar": []} if anahtar[5:] in soru_bankasi.ALANLAR else None
    if s := sorular.get(anahtar):
        tur = s["tur"]
        if tur == "metin" and any(x in s["soru"].lower() for x in ("hangi unvan", "(unvan)")):
            tur = "unvan"
        return {"tur": tur, "secenekler": s["secenekler"],
                "sutunlar": [(x, _bank_sutunu(anahtar, x)) for x in s["sutunlar"]]}
    no, _, alan = anahtar.partition(".")
    alanlar = fm.surec_alanlari()
    # turetilen alan sorulmaz ama gorusmede yazilabilir
    if alan not in (*alanlar, *surec_tespit.TURETILEN) or all(s.get("no") != no for s in kayit["surecler"]):
        return None
    ozel = {"kim": "kim", "hedef": "ham", "baslangic": "ham", "yon": "yon"}
    sutunlar = [(x, ozel.get(x, "metin")) for x in alanlar.get(alan, {}).get("sutunlar", [])]
    tur = "tablo" if sutunlar else "unvan" if alan == "sahip_rol" else "metin"
    return {"tur": tur, "secenekler": [], "sutunlar": sutunlar}


def _bos_satir(r: dict[str, Any]) -> bool:
    return not any(_metin(x) for x in [r["durum"], *r["degerler"]])


def _tablo_satirlari(tanim: dict[str, Any], grup: dict[str, Any], hata) -> list[dict[str, Any]]:
    """Dolu tablo satirlari. Hatali hucre bos birakilir; adi kisi olan birim satiri alinmaz."""
    sonuc = []
    for r in grup["satirlar"]:
        satir: dict[str, Any] = {}
        atla = False
        for i, (ad, tur) in enumerate(tanim["sutunlar"]):
            ham = r["degerler"][i] if i < len(r["degerler"]) else None
            try:
                satir[ad] = _hucre(ham, tur)
            except ValueError as exc:
                hata(r, f"{ad}: {exc}")
                satir[ad] = ""
                atla = atla or tur == "birim_adi"
        if not atla and any(x != "" for x in satir.values()):
            sonuc.append(satir)
    return sonuc


_TABLO_DURUMU = {"bilmiyorum": "bilmiyor", "bilmiyoruz": "bilmiyor", "bizde yok": "yok", "yok": "yok"}


def _coz(tanim: dict[str, Any], grup: dict[str, Any], hata) -> tuple[str, Any] | None:
    """Bir sorunun satirlarindan (durum, deger); cevapsiz veya hataliysa None."""
    ana = grup["ana"] or grup["satirlar"][0]
    durum = ""
    if yazilan := _metin(grup["ana"]["durum"] if grup["ana"] else None):
        durum = next((k for ad, k in fm.DURUMLAR.items() if _sade(ad) == _sade(yazilan)), "")
        if not durum:
            hata(ana, f"Durum şunlardan biri olmalı: {', '.join(fm.DURUMLAR)}")
            return None
    deger: Any = None
    if tanim["tur"] == "tablo":
        # tabloda yalniz "Bilmiyorum" veya "Bizde yok" yaziyorsa bu bir satir degil, sorunun durumudur
        yazilar = {_sade(_metin(x)) for r in grup["satirlar"] for x in r["degerler"] if _metin(x)}
        if not durum and len(yazilar) == 1 and (d := _TABLO_DURUMU.get(next(iter(yazilar)))):
            durum = d
        else:
            deger = _tablo_satirlari(tanim, grup, hata) or None
    else:
        ham = ana["degerler"][0]
        if not durum and _sade(_metin(ham)) in ("bilmiyorum", "bizde yok"):
            durum, ham = ("bilmiyor" if _sade(_metin(ham)) == "bilmiyorum" else "yok"), None
        if ham is fm.FORMUL or _metin(ham):
            try:
                deger = _tek_deger(ham, tanim["tur"], tanim["secenekler"])
            except ValueError as exc:
                hata(ana, str(exc))
                return None
    if tanim["tur"] == "alan":
        if deger is not None and hafiza._kisi_adi_mi(deger, birim=True):
            hata(ana, _KISI_HATASI)
            return None
        if durum == "yok" and (deger is None or _sade(deger) == "bizde yok"):
            return "cevap", "Bizde yok"
    if durum in ("bilmiyor", "yok"):
        if deger is not None:
            hata(ana, "hem cevap yazılmış hem \"Bilmiyorum/Bizde yok\" seçilmiş; birini silin")
            return None
        return durum, None
    if deger is None:
        if durum == "cevap":
            hata(ana, "\"Cevaplandı\" seçilmiş ama cevap boş")
        return None
    return "cevap", _temizle(deger)


# ---------------------------------------------------------------- birlestirme

def _birim_kayitlari(satirlar: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """S-010 tablo cevabindan birimler[]."""
    sonuc = []
    for r in satirlar:
        al = lambda ad: r.get(ad, "")
        if not al("Birim"):
            continue
        b = {"birim": al("Birim"), "bagli": al("Bağlı olduğu birim"), "yonetici_rol": al("Yönetici unvanı"),
             "lokasyon": al("Lokasyon")}
        if al("Kişi sayısı") != "":
            b["kisi"] = al("Kişi sayısı")
        if isler := [x.strip() for x in re.split(r"[;,\n]", al("Bu birim hangi işleri yapar")) if x.strip()]:
            b["isler"] = isler
        sonuc.append(b)
    adlar = {_sade(b["birim"]): b["birim"] for b in sonuc}
    for b in sonuc:         # ust birim listedeki yazimla durur; "-" ve "Yok" ust birim degildir
        ust = _sade(b["bagli"])
        b["bagli"] = adlar.get(ust, "" if ust in ("", "yok", "bizde yok") else b["bagli"])
    return sonuc


def _alan_birimini_kur(kayit: dict[str, Any]) -> None:
    adlar = {_sade(b["birim"]): b["birim"] for b in kayit["birimler"]}
    for anahtar, c in kayit["alan_cevaplari"].items():
        deger = c.get("deger") or ""
        kayit["alan_birim"][anahtar] = adlar.get(_sade(deger), deger)


def _hedef(kayit: dict[str, Any], anahtar: str) -> tuple[dict[str, Any], str]:
    """Anahtarin cevabinin durdugu sozluk."""
    if anahtar.startswith("alan."):
        return kayit["alan_cevaplari"], anahtar[5:]
    no, _, alan = anahtar.partition(".")
    if alan:
        return next(s for s in kayit["surecler"] if s["no"] == no).setdefault("cevaplar", {}), alan
    return kayit["cevaplar"], anahtar


def _yalniz_eklenmis(eski: Any, yeni: Any) -> bool:
    """Eski tablonun butun satirlari yenide duruyor mu (yalniz satir veya bos hucreye deger eklenmis)."""
    if not (isinstance(eski, list) and isinstance(yeni, list)):
        return False
    kalan = list(yeni)
    for satir in sorted(eski, key=lambda r: -sum(x != "" for x in r.values())):      # dolu satir once eslesir
        es = next((r for r in kalan if all(x in ("", r.get(a)) for a, x in satir.items())), None)
        if es is None:
            return False
        kalan.remove(es)
    return True


def _birlestir_cevap(kayit: dict[str, Any], anahtar: str, durum: str, deger: Any, kaynak: str,
                     sonuc: dict[str, list[Any]]) -> None:
    """Kaynak onceligi: gorusme cevabi formla ezilmez, gercek cevap formdaki "Bilmiyorum" ile ezilmez;
    farkli olan farklar'a yazilir."""
    sozluk, ad = _hedef(kayit, anahtar)
    eski = sozluk.get(ad)
    yeni = {"durum": durum, "deger": deger, "kaynak": kaynak, "tarih": _bugun()}
    if eski and eski.get("durum") == durum and eski.get("deger") == deger:
        return
    genisledi = (eski and kaynak == "form" == eski.get("kaynak") and durum == "cevap" == eski.get("durum")
                 and _yalniz_eklenmis(eski.get("deger"), deger))
    if eski is None or eski.get("durum") == "bilmiyor" or genisledi:
        sozluk[ad] = yeni
        sonuc["yeni"].append(anahtar)
        return
    korunur = kaynak != "gorusme" and (eski.get("kaynak") == "gorusme"
                                       or (durum == "bilmiyor" and eski.get("durum") in ("cevap", "yok")))
    fark = {"soru": anahtar, "eski": eski.get("deger") if eski.get("durum") == "cevap" else eski.get("durum"),
            "yeni": deger if durum == "cevap" else durum, "kaynak": kaynak, "tarih": _bugun()}
    if korunur and any(f["soru"] == anahtar and f["yeni"] == fark["yeni"] for f in kayit["farklar"]):
        return
    if kaynak != "gorusme":
        kayit["farklar"].append(fark)
    sonuc["farkli"].append(anahtar)
    if not korunur:
        sozluk[ad] = yeni


def _uygula(kayit: dict[str, Any], cozulen: dict[str, tuple[str, Any]], kaynak: str) -> dict[str, list[Any]]:
    sonuc: dict[str, list[Any]] = {"yeni": [], "farkli": []}
    onceki = copy.deepcopy(kayit["cevaplar"].get(fm.BIRIM_SORUSU))
    for anahtar, (durum, deger) in cozulen.items():
        _birlestir_cevap(kayit, anahtar, durum, deger, kaynak, sonuc)
    tablo = kayit["cevaplar"].get(fm.BIRIM_SORUSU)
    if tablo != onceki and tablo.get("durum") == "cevap":
        birimler = _birim_kayitlari(tablo["deger"])
        if birimler and birimler != kayit["birimler"]:
            kayit["birimler"], kayit["surec_listesi_onayi"] = birimler, None
    _alan_birimini_kur(kayit)
    return sonuc


def _alan_yok(kayit: dict[str, Any], soru: dict[str, Any]) -> bool:
    """Firmada yapilmayan gorev alaninin sorusu sorulmaz ve eksik sayilmaz; temel soru yine sorulur."""
    return soru["onem"] != "temel" and _sade((kayit.get("alan_birim") or {}).get(soru["alan"])) == "bizde yok"


def _alan_anahtarlari(kayit: dict[str, Any], profil: dict[str, Any]) -> None:
    """Projede gereken butun gorev alanlari bos da olsa anahtardir; sahipsiz alan boyle bulunur."""
    for alan in fm.bankadan_alanlar(soru_bankasi.yukle(), _standartlar(profil), kayit["cevaplar"]):
        kayit["alan_birim"].setdefault(alan, "")


# ---------------------------------------------------------------- firma arastirmasi

def _arastirma_sorulari(profil: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Bulgu yazilabilecek sorular: projenin baslangic formundaki banka sorulari."""
    return {s["no"]: s for s in soru_bankasi.form_sorulari(soru_bankasi.yukle(), _standartlar(profil), "baslangic")}


def arastirma_oku(proje: str | os.PathLike[str]) -> dict[str, Any]:
    """Denetlenmis taslak; dosya yoksa veya hataliysa ValueError."""
    yol = Path(proje) / firma_arastirma.DOSYA
    if not yol.is_file():
        raise ValueError(f"{firma_arastirma.DOSYA} yok; önce `arastirma --sablon` ile açıp doldurun")
    veri = _json_oku(yol)
    profil = _profil(proje)
    sorular = _arastirma_sorulari(profil)

    def coz(no: str, deger: Any) -> Any:        # donen formla ayni tur: unvan sorusunda kisi adi onerilemez
        tanim = _tanim(no, sorular, {"surecler": []})
        return _tek_deger(deger, tanim["tur"], tanim["secenekler"])

    if hatalar := firma_arastirma.dogrula(veri, _standartlar(profil), sorular, coz, _kisi_temizle):
        raise ValueError("\n".join(hatalar))
    return veri


def arastirma_sablonu(proje: str | os.PathLike[str]) -> Path:
    """Bos arastirma dosyasi; varsa dokunmaz."""
    yol = Path(proje) / firma_arastirma.DOSYA
    if not yol.exists():
        _json_yaz(yol, firma_arastirma.sablon())
    return yol


def _osint_yaz(proje: str | os.PathLike[str], durum: str, rapor: str | None, **ek: str) -> None:
    profil = _profil(proje)
    profil["osint"] = {"durum": durum, "rapor": rapor, **ek}
    _json_yaz(_profil_yolu(proje), profil)


def arastirma_onayla(proje: str | os.PathLike[str]) -> dict[str, Any]:
    """Kullanicinin onayladigi taslagi kayda alir; form bundan basilir."""
    veri, kayit = arastirma_oku(proje), _kayit(proje)
    if not (veri.get("bulgular") or veri.get("ozel_sorular")):
        raise ValueError("Araştırmada bulgu ve özel soru yok; bilgi bulunamadıysa --sonucsuz \"<neden>\" kullanın")
    onceki = kayit.get("arastirma") or {}
    ozel, sayac = firma_arastirma.numarala(veri.get("ozel_sorular") or [], onceki)
    nolar = {x["no"] for x in ozel}
    eski = {x["no"]: x for x in [*onceki.get("eski_sorular", []), *onceki.get("ozel_sorular", [])]}
    sonuc = {"durum": "onaylı", "tarih": _bugun(), "taslak": veri, "bulgular": veri.get("bulgular") or [],
             "ozel_sorular": ozel, "eski_sorular": [x for no, x in eski.items() if no not in nolar], "sayac": sayac}
    _json_yaz(Path(proje) / firma_arastirma.ONAYLI_DOSYA, sonuc)
    _osint_yaz(proje, "tamam", firma_arastirma.DOSYA)
    return sonuc


def arastirma_sonucsuz(proje: str | os.PathLike[str], neden: str) -> None:
    """Bilgi bulunamadi veya arastirma yapilamadi; form yalniz bankadaki sorularla basilir.
    Onceden onaylanan (ornegin yanlis firmaya ait) bulgular forma basilmaz olur; numaralar saklanir."""
    if not _metin(neden):
        raise ValueError("--sonucsuz için nedeni yazın")
    if onceki := _kayit(proje).get("arastirma"):
        eski = [*onceki.get("eski_sorular", []), *onceki.get("ozel_sorular", [])]
        _json_yaz(Path(proje) / firma_arastirma.ONAYLI_DOSYA,
                  {"durum": "sonuçsuz", "tarih": _bugun(), "bulgular": [], "ozel_sorular": [], "eski_sorular": eski,
                   "sayac": onceki.get("sayac", 0)})
    # on bilgi kaydi acilmaz: kayit acilirsa form istemeyen projede K1 formun cevaplarini bekler
    _osint_yaz(proje, "atlandi", None, neden=_temizle(neden), tarih=_bugun())


def _arastirma_karari(proje: str | os.PathLike[str], profil: dict[str, Any], kayit: dict[str, Any]) -> None:
    """Baslangic formu onayli arastirma veya yazili 'sonucsuz' karari olmadan basilmaz."""
    a = kayit.get("arastirma") or {}
    yol = Path(proje) / firma_arastirma.DOSYA
    if a.get("durum") == "onaylı":
        if not yol.is_file() or _json_oku(yol) != a.get("taslak"):
            raise ValueError("Araştırma dosyası onaydan sonra değişmiş veya silinmiş. Özeti kullanıcıya gösterin, sonra "
                             "`arastirma --onayla` ile yeniden onaylayın.")
        return
    # sonucsuz karari, baska yolla tamamlanmis eski arastirma veya baslamis eski proje durdurulmaz
    osint = profil.get("osint") or {}
    eski_rapor = osint.get("durum") == "tamam" and osint.get("rapor") != firma_arastirma.DOSYA
    if kayit["cevaplar"] or kayit["birimler"] or osint.get("durum") == "atlandi" or eski_rapor:
        return
    raise ValueError("Önce firmayı araştırın: `arastirma --sablon` ile dosyayı açın, doldurun, özeti kullanıcıya "
                     "gösterip `arastirma --onayla` ile kaydedin. Bilgi bulunamadıysa `arastirma --sonucsuz "
                     "\"<neden>\"` yazın.")


# ---------------------------------------------------------------- form ve okuma

def form_uret(proje: str | os.PathLike[str], asama: str, birim: str | None = None) -> Path:
    """00_HAFIZA/formlar/ altina bos form. Var olan dosyanin uzerine yazmaz."""
    profil = _profil(proje)
    kayit = _kayit(proje)
    if asama not in soru_bankasi.ASAMALAR:
        raise ValueError(f"aşama {' veya '.join(soru_bankasi.ASAMALAR)} olmalı")
    sorular = _banka(kayit)
    if asama == "baslangic":
        _arastirma_karari(proje, profil, kayit)
    secili = [s for s in soru_bankasi.form_sorulari(sorular, _standartlar(profil), asama, kayit["cevaplar"])
              if not _alan_yok(kayit, s)]
    if asama == "baslangic":
        if birim:
            raise ValueError("--birim yalnız birim formunda kullanılır")
        sayfalar = fm.baslangic_sayfalari(
            secili, fm.bankadan_alanlar(sorular, _standartlar(profil), kayit["cevaplar"]), kayit.get("arastirma"))
    else:
        if not kayit["birimler"]:
            if (kayit["cevaplar"].get(fm.SEMA_SORUSU) or {}).get("durum") == "cevap":
                raise ValueError("Organizasyon şeması verilmiş ama birimler kayda işlenmemiş. Şemayı okuyup "
                                 "birim listesini `birimler --proje P birimler.json` ile kayda yazın.")
            raise ValueError("Birim formu için organizasyon şeması veya birim tablosu gerekir.")
        if hatalar := surec_tespit.birim_hatalari(kayit["birimler"]):
            raise ValueError("\n".join(hatalar))
        if not kayit["surec_listesi_onayi"]:
            raise ValueError("Süreç listesi onaylanmadı; önce `surecler` ile listeyi gözden geçirip onaylayın.")
        sayfalar = fm.birim_sayfalari(kayit, secili, kutuphaneler(profil), birim)

    palet = ys_kimlik.profil_paleti(profil) or {}
    unvan = (profil.get("firma") or {}).get("unvan", "")
    wb = fm.ciz(asama, unvan, sayfalar, palet.get("ana", ys_kimlik.VARSAYILAN_ANA), palet.get("zemin", SEMA_ZEMINI))
    klasor = Path(proje) / "00_HAFIZA" / "formlar"
    klasor.mkdir(parents=True, exist_ok=True)
    ek = birim or {"baslangic": "Başlangıç", "birim": "Birimler"}[asama]
    ad = re.sub(r'[\\/:*?"<>|]', "-", f"Ön Bilgi Formu - {ek}")
    yol, n = klasor / f"{ad}.xlsx", 2
    while yol.exists():
        yol, n = klasor / f"{ad} ({n}).xlsx", n + 1
    wb.save(yol)
    return yol


def form_oku(proje: str | os.PathLike[str], yol: str | os.PathLike[str], kaynak: str = "form") -> dict[str, Any]:
    """Dolu formu kayda isler: {'yeni': [anahtar], 'farkli': [anahtar], 'hatali': [{'sayfa','satir','neden'}],
    'uyari': [{'sayfa','satir'}]}. 'uyari': cevap alindi ama metinde kisi adi olabilir.
    """
    if kaynak not in KAYNAKLAR:
        raise ValueError(f"kaynak şunlardan biri olmalı: {', '.join(KAYNAKLAR)}")
    profil = _profil(proje)
    satirlar = fm.satirlari_oku(yol)
    kayit = _kayit(proje)
    once = copy.deepcopy(kayit)
    sorular = {s["no"]: s for s in _banka(kayit)}
    hatali: list[dict[str, Any]] = []

    def hata(r: dict[str, Any], neden: str) -> None:
        hatali.append({"sayfa": r["sayfa"], "satir": r["satir"], "neden": neden})

    def disarida(r: dict[str, Any], cevap_sutunlari: Any = (), numarali: bool = False) -> None:
        """Cevap hucresi olmayan bir yere yazilan sessizce kaybolmasin. numarali: B'de satir numarasi olur."""
        sira = numarali and isinstance(r["soru"], (int, float))
        if [c for c in r["yabanci"] if c not in cevap_sutunlari and not (c == 2 and sira)]:
            hata(r, "cevap yeri dışına yazılmış; sorunun karşısındaki sarı hücreye yazın")

    gruplar: dict[str, dict[str, Any]] = {}
    acik: tuple[str, str] | None = None          # (sayfa, tablo anahtari): bitisik eklenen satir buraya gider
    formdaki: set[str] = set()                   # sayfasi bu formda olan surecler

    def tablo_satiri(r: dict[str, Any], grup: dict[str, Any]) -> None:
        """Birlestirilmis grubun herhangi bir hucresine yazilan o sutunundur (eklenen satirda birlestirme olmaz)."""
        sutunlar = [a for a, _ in grup["tanim"]["sutunlar"]]
        paylar = fm.sutun_paylari(sutunlar)
        disarida(r, range(4, 4 + sum(paylar)), numarali=True)
        degerler, bas = [], 0
        for ad, pay in zip(sutunlar, paylar):
            dolu = [x for x in r["degerler"][bas:bas + pay] if x is fm.FORMUL or _metin(x)]
            if len(dolu) > 1:
                hata(r, f"{ad}: aynı sütunda iki hücre dolu; tek hücreye yazın")
            degerler.append(dolu[0] if len(dolu) == 1 else None)
            bas += pay
        grup["satirlar"].append({**r, "degerler": degerler})

    for r in satirlar:
        if not r["anahtar"]:
            if _bos_satir(r) and not r["yabanci"]:
                acik = None              # araya bos satir girdi: altina yazilan tablo satiri degildir
            elif acik and acik[0] == r["sayfa"]:
                tablo_satiri(r, gruplar[acik[1]])
            else:
                disarida(r)
            continue
        kok, _, ek = r["anahtar"].partition("#")
        tanim = None if kok == "-" else _tanim(kok, sorular, kayit)
        if tanim and "." in kok and not kok.startswith("alan."):
            formdaki.add(kok.partition(".")[0])
        if tanim is None:
            acik = None
            if kok == "-":
                disarida(r)
            elif not _bos_satir(r):
                hata(r, "bu soru veya süreç listede yok")
        elif tanim["tur"] == "tablo":
            grup = gruplar.setdefault(kok, {"tanim": tanim, "ana": None, "satirlar": []})
            acik = (r["sayfa"], kok)
            if not ek:
                grup["ana"] = grup["ana"] or r
                disarida(r, (3,))
            elif ek == "h":
                disarida(r)
            elif ek == "ornek":
                if r["yabanci"]:
                    hata(r, "örnek satırın üzerine yazılmış; cevabı altındaki sarı satıra yazın")
            else:
                tablo_satiri(r, grup)
        else:
            acik = None
            disarida(r, (3, 4))
            if kok not in gruplar:
                gruplar[kok] = {"tanim": tanim, "ana": r, "satirlar": []}
            elif not _bos_satir(r):
                hata(r, "aynı soru iki satırda; ilk satır alındı")

    cozulen = {}
    for grup in gruplar.values():       # "Doğru": firma formda gordugu bulguyu onayliyor
        ana = grup["ana"]
        if ana and grup["tanim"]["tur"] != "tablo" and _sade(_metin(ana["degerler"][0])) == _sade("Doğru"):
            if ana["oneri"] is not None:
                ana["degerler"] = [ana["oneri"], *ana["degerler"][1:]]
    for anahtar, grup in gruplar.items():
        if (grup["ana"] or grup["satirlar"]) and (cevap := _coz(grup["tanim"], grup, hata)):
            cozulen[anahtar] = cevap
    sonuc = _uygula(kayit, cozulen, kaynak)
    if any(a.startswith("alan.") or a in sorular for a in cozulen):
        _alan_anahtarlari(kayit, profil)
    # bos surec sayfasi ancak sayfasi okunan surec icin "bos dondu"
    kayit["okunan_surecler"] = sorted({*kayit["okunan_surecler"], *formdaki})
    if kayit != once:
        yaz_kayit(proje, kayit)
    return {**sonuc, "hatali": hatali, "uyari": _kisi_uyarilari(gruplar, cozulen)}


def _kisi_uyarilari(gruplar: dict[str, dict[str, Any]], cozulen: dict[str, Any]) -> list[dict[str, Any]]:
    """Kisi adi cikarilan cevaplarin satirlari; ad iletiye yazilmaz."""
    sonuc: dict[tuple[str, int], None] = {}
    for anahtar in cozulen:
        grup = gruplar[anahtar]
        tablo = grup["tanim"]["tur"] == "tablo"
        for r in grup["satirlar"] if tablo else [grup["ana"]]:
            if any(isinstance(x, str) and _kisi_temizle(x) != x for x in r["degerler"]):
                sonuc[(r["sayfa"], r["satir"])] = None
    return [{"sayfa": sayfa, "satir": satir} for sayfa, satir in sonuc]


def cevapla(proje: str | os.PathLike[str], anahtar: str, deger: str | None = None,
            durum: str | None = None) -> bool:
    """Gorusmede alinan cevap. Tablo cevabi JSON satir listesidir. O sorunun farklari kapanir.

    True: cevapta kisi adi vardi, kayda yazilmadi.
    """
    profil = _profil(proje)
    kayit = _kayit(proje)
    sorular = {s["no"]: s for s in _banka(kayit)}
    tanim = _tanim(anahtar, sorular, kayit)
    if tanim is None:
        raise ValueError(f"{anahtar}: böyle bir soru veya süreç alanı yok")
    if bool(deger) == bool(durum):
        raise ValueError("ya cevabı ya da --durum bilmiyor|yok verin")
    if durum:
        if durum not in ("bilmiyor", "yok"):
            raise ValueError("--durum bilmiyor veya yok olmalı")
        cevap = ("cevap", "Bizde yok") if tanim["tur"] == "alan" and durum == "yok" else (durum, None)
    else:
        hatalar: list[str] = []

        def satir(degerler: list[Any]) -> dict[str, Any]:
            return {"sayfa": "görüşme", "satir": 0, "anahtar": anahtar, "durum": "", "degerler": degerler}

        if tanim["tur"] == "tablo":
            liste = json.loads(deger)
            if not isinstance(liste, list) or not all(isinstance(x, dict) for x in liste):
                raise ValueError(f"{anahtar}: tablo cevabı JSON satır listesi olmalı")
            adlar = [a for a, _ in tanim["sutunlar"]]
            if yabanci := sorted({a for x in liste for a in x} - set(adlar)):
                raise ValueError(f"{anahtar}: tanınmayan sütun {', '.join(yabanci)}; sütunlar: {', '.join(adlar)}")
            grup = {"ana": None, "satirlar": [satir([x.get(a) for a in adlar]) for x in liste]}
        else:
            grup = {"ana": satir([deger]), "satirlar": []}
        cevap = _coz(tanim, grup, lambda r, neden: hatalar.append(neden))
        if hatalar or not cevap:
            raise ValueError(f"{anahtar}: {'; '.join(hatalar) or 'cevap boş'}")
    _uygula(kayit, {anahtar: cevap}, "gorusme")
    kayit["farklar"] = [f for f in kayit["farklar"] if f["soru"] != anahtar]
    _alan_anahtarlari(kayit, profil)
    yaz_kayit(proje, kayit)
    if not deger:
        return False
    metinler = [x.get(a) for x in liste for a in x] if tanim["tur"] == "tablo" else [deger]
    return any(isinstance(m, str) and _kisi_temizle(m) != m for m in metinler)


def birimleri_yaz(proje: str | os.PathLike[str], birimler: Any) -> None:
    """Semadan okunan birim listesini denetleyip kayda yazar."""
    profil = _profil(proje)
    if isinstance(birimler, dict):
        birimler = birimler.get("birimler")
    if not isinstance(birimler, list) or not all(isinstance(b, dict) for b in birimler):
        raise ValueError("birimler: en az 1 birim içeren liste olmalı")
    alanlar = ("birim", "bagli", "yonetici_rol", "kisi", "lokasyon", "isler")
    # kisi adi iletiye yazilmasin diye birim_hatalari'ndan once bakilir
    hatalar = [f"birimler[{i}].{a}: {_KISI_HATASI}" for i, b in enumerate(birimler)
               for a, birim_mi in (("birim", True), ("bagli", True), ("yonetici_rol", False))
               if hafiza._kisi_adi_mi(_metin(b.get(a)), birim=birim_mi)]
    hatalar += [f"birimler[{i}].{a}: tanınmayan alan" for i, b in enumerate(birimler) for a in b if a not in alanlar]
    if hatalar := hatalar or surec_tespit.birim_hatalari(birimler):
        raise ValueError("\n".join(hatalar))
    birimler = _temizle(birimler)
    kayit = _kayit(proje)
    if birimler != kayit["birimler"]:
        kayit["birimler"], kayit["surec_listesi_onayi"] = birimler, None
    _alan_birimini_kur(kayit)
    _alan_anahtarlari(kayit, profil)
    yaz_kayit(proje, kayit)


# ---------------------------------------------------------------- surec listesi

def _surec_yaz(proje: str | os.PathLike[str], kayit: dict[str, Any], surecler: list[dict[str, Any]]) -> None:
    """Listeyi yazar; degistiyse onay duser."""
    if surecler != kayit["surecler"]:
        kayit["surecler"], kayit["surec_listesi_onayi"] = surecler, None
        yaz_kayit(proje, kayit)


def _surec_bul(surecler: list[dict[str, Any]], no: str) -> dict[str, Any]:
    for s in surecler:
        if s.get("no") == no:
            return s
    raise ValueError(f"{no}: süreç listede yok")


def _birim_ve_rol(kayit: dict[str, Any], birim: str | None, rol: str | None) -> dict[str, str]:
    alanlar: dict[str, str] = {}
    if birim:
        adlar = {_sade(b["birim"]): b["birim"] for b in kayit["birimler"]}
        if _sade(birim) not in adlar:
            raise ValueError(f"'{birim}' birim listesinde yok")
        alanlar["birim"] = adlar[_sade(birim)]
    if rol:
        if hafiza._kisi_adi_mi(rol):
            raise ValueError(f"--rol: {_KISI_HATASI}")
        alanlar["sahip_rol"] = rol.strip()
    return alanlar


def surec_listesi_kur(proje: str | os.PathLike[str]) -> list[dict[str, Any]]:
    """Akis, birim ve kutuphaneden listeyi kurar; var olan numara ve kararlar korunur."""
    profil = _profil(proje)
    kayit = _kayit(proje)
    c = kayit["cevaplar"].get(fm.AKIS_SORUSU) or {}
    satirlar = c.get("deger") if c.get("durum") == "cevap" else []
    sira = lambda r: r["Sıra"] if isinstance(r.get("Sıra"), (int, float)) else 10 ** 6
    adlar = {_sade(b["birim"]): b["birim"] for b in kayit["birimler"]}
    akis = [{"sira": r.get("Sıra"), "is": r.get("Ne yapılır", ""), "rol": r.get("Hangi unvan", ""),
             "birim": adlar.get(_sade(r.get("Hangi birim")), r.get("Hangi birim", ""))}
            for r in sorted(satirlar, key=sira)]
    yeni = surec_tespit.surec_adaylari(akis, kayit["birimler"], kutuphaneler(profil))
    _surec_yaz(proje, kayit, surec_tespit.liste_birlestir(kayit["surecler"], yeni))
    return kayit["surecler"]


def surec_karar(proje: str | os.PathLike[str], no: str, karar: str, gerekce: str | None = None,
                birim: str | None = None, rol: str | None = None) -> None:
    kayit = _kayit(proje)
    surecler = copy.deepcopy(kayit["surecler"])
    s = _surec_bul(surecler, no)
    if karar not in ("var", "yok"):
        raise ValueError("karar var veya yok olmalı")
    if karar == "yok" and not _metin(gerekce):
        raise ValueError(f"{no}: \"yok\" kararı gerekçe ister (--gerekce)")
    s.update(_birim_ve_rol(kayit, birim, rol), karar=karar, gerekce=_kisi_temizle(_metin(gerekce)))
    _surec_yaz(proje, kayit, surecler)


def surec_ekle(proje: str | os.PathLike[str], ad: str, birim: str | None, rol: str | None,
               tur: str = "Destek süreci") -> str:
    """Elle surec ekler ve numarasini doner."""
    kayit = _kayit(proje)
    if not _metin(ad):
        raise ValueError("süreç adı boş")
    if _kisi_temizle(ad) != ad:
        raise ValueError(f"süreç adında {_KISI_HATASI}")
    if any(_sade(s["ad"]) == _sade(ad) for s in kayit["surecler"]):
        raise ValueError(f"'{ad}' süreç listesinde zaten var")
    yeni = {"no": "", "ad": ad.strip(), "tur": tur, "birim": "", "sahip_rol": "", "kaynak": ["elle"],
            "karar": "var", "gerekce": "", "ne_zaman": "", "kutuphane": {}, "benzer": [], "cevaplar": {},
            **_birim_ve_rol(kayit, birim, rol)}
    surecler = surec_tespit.liste_birlestir(kayit["surecler"], [yeni])
    if len(surecler) == len(kayit["surecler"]):
        raise ValueError(f"'{ad}' daha önce başka bir süreçle birleştirilmiş")
    _surec_yaz(proje, kayit, surecler)
    return surecler[-1]["no"]


def surec_birlestir(proje: str | os.PathLike[str], kaynak_no: str, hedef_no: str) -> list[str]:
    """Iki sureci birlestirir; silinmeyen taslak dosyasini bildirir."""
    kayit = _kayit(proje)
    _surec_yaz(proje, kayit, surec_tespit.birlestir(kayit["surecler"], kaynak_no, hedef_no))
    klasor = Path(proje) / "00_HAFIZA" / "surecler"
    return [f"BILGI: {yol} silinmedi; {hedef_no} ile birleştirildiği için artık kullanılmıyor"
            for yol in (klasor / f"{kaynak_no}.json", klasor / "taslak" / f"{kaynak_no}.json") if yol.is_file()]


def surec_adlandir(proje: str | os.PathLike[str], no: str, ad: str) -> None:
    """Surec adini degistirir; eski ad 'birlesen' listesinde durur, baglantilar ve yeniden kurma bozulmaz."""
    kayit = _kayit(proje)
    surecler = copy.deepcopy(kayit["surecler"])
    s = _surec_bul(surecler, no)
    ad = " ".join(_metin(ad).split())
    if not ad:
        raise ValueError("süreç adı boş")
    if _kisi_temizle(ad) != ad:
        raise ValueError(f"{no}: {_KISI_HATASI}")
    if any(x is not s and _sade(ad) in {_sade(a) for a in [x["ad"], *(x.get("birlesen") or [])]} for x in surecler):
        raise ValueError(f"'{ad}' süreç listesinde zaten var")
    eski = s["ad"]
    if ad == eski:
        return
    s["ad"] = ad
    s["birlesen"] = [a for a in dict.fromkeys([*(s.get("birlesen") or []), eski]) if _sade(a) != _sade(ad)]
    for x in surecler:
        if "benzer" in x:
            x["benzer"] = [ad if _sade(b) == _sade(eski) else b for b in x["benzer"]]
    _surec_yaz(proje, kayit, surecler)


def surec_onayla(proje: str | os.PathLike[str]) -> None:
    kayit = _kayit(proje)
    var = [s for s in kayit["surecler"] if s.get("karar") == "var"]
    hatalar = surec_tespit.birim_hatalari(kayit["birimler"])
    if not var:
        hatalar.append("süreç listesi boş")
    hatalar += [f"{s['no']} {s['ad']}: karar verilmemiş (--karar {s['no']}=var|yok)"
                for s in kayit["surecler"] if s.get("karar") == "aday"]
    adlar = {_sade(b.get("birim")) for b in kayit["birimler"]}
    hatalar += [f"{s['no']} {s['ad']}: birimi yok (--karar {s['no']}=var --birim AD)"
                for s in var if _sade(s.get("birim")) not in adlar]
    if hatalar:
        raise ValueError("\n".join(hatalar))
    kayit["surec_listesi_onayi"] = _bugun()
    yaz_kayit(proje, kayit)


# ---------------------------------------------------------------- eksikler

# Kart eksiklerinde firmanin bilecegi alanlar; listede olmayan eksigi ajan tamamlar
_KART_SORULARI = {
    "amac": "bu iş firmaya ne sağlar?",
    "baslangic": "iş ne zaman başlar?",
    "bitis": "iş ne zaman bitmiş sayılır?",
    "girdiler": "bu işe kimden ne gelir?",
    "ciktilar": "bu işten kime ne gider?",
    "adimlar": "sırayla 3–7 adımda neler yapılır ve her adımı hangi unvan yapar?",
    "adimlar.ad": "adımların adı nedir?",
    "adimlar.kim": "her adımı hangi unvan yapar?",
    "adimlar.is": "her adımda ne yapılır?",
    "riskler": "en son ne ters gitti ve nasıl önleniyor?",
    "riskler.ne": "bu işte ne ters gidebilir?",
    "riskler.kontrol": "yazdığınız sorunlar nasıl önleniyor?",
    "riskler.olcut": "yazdığınız sorunlar için kabul edilemez sınır ne?",
    "kpi": "iyi gittiğini hangi iki rakamdan anlıyorsunuz ve bugünkü değerleri ne?",
    "kpi.ad": "takip ettiğiniz rakamın adı nedir?",
    "kpi.birim": "{kpi} rakamının ölçü birimi nedir?",
    "kpi.yon": "{kpi} rakamının yükselmesi mi düşmesi mi iyi?",
    "kpi.hedef": "{kpi} için hedefiniz kaç?",
    "kpi.siklik": "{kpi} rakamına ne sıklıkla bakılır?",
    "kpi.kaynak": "{kpi} rakamı hangi kayıttan veya programdan alınır?",
    "kpi.baslangic": "{kpi} rakamının bugünkü değeri kaç? Yalnız sayı yazın.",
    "kanitlar": "yapıldığını hangi kayıt gösterir, nerede ve ne kadar saklanır?",
    "kanitlar.kayit": "yapıldığını hangi kayıt gösterir?",
    "kanitlar.yer": "kayıtlar nerede duruyor?",
    "kanitlar.saklama": "kayıtlar ne kadar saklanıyor?",
}
_BASKA_YERDE = ("sahip_rol", "kpi.sorumlu")     # tamlik 'sahipsiz surec' olarak sorar
# ayni alan ucten cok surecte eksikse tek soru; surec (ve rakam) adlari sorunun sonuna yazilir
_KART_TOPLU = {
    "amac": "Şu işler firmaya ne sağlar?",
    "baslangic": "Şu işler ne zaman başlar?",
    "bitis": "Şu işler ne zaman bitmiş sayılır?",
    "girdiler": "Şu işlere kimden ne gelir?",
    "ciktilar": "Şu işlerden kime ne gider?",
    "adimlar": "Şu işlerde sırayla 3–7 adımda neler yapılır ve her adımı hangi unvan yapar?",
    "adimlar.ad": "Şu işlerde adımların adı nedir?",
    "adimlar.kim": "Şu işlerde her adımı hangi unvan yapar?",
    "adimlar.is": "Şu işlerde her adımda ne yapılır?",
    "riskler": "Şu işlerde en son ne ters gitti ve nasıl önleniyor?",
    "riskler.ne": "Şu işlerde ne ters gidebilir?",
    "riskler.kontrol": "Şu işlerde yazdığınız sorunlar nasıl önleniyor?",
    "riskler.olcut": "Şu işlerde yazdığınız sorunlar için kabul edilemez sınır ne?",
    "kpi": "Şu işlerin iyi gittiğini hangi iki rakamdan anlıyorsunuz ve bugünkü değerleri ne?",
    "kpi.ad": "Şu işlerde takip ettiğiniz rakamın adı nedir?",
    "kpi.birim": "Şu rakamların ölçü birimi nedir?",
    "kpi.yon": "Şu rakamların yükselmesi mi düşmesi mi iyi?",
    "kpi.hedef": "Şu rakamlar için hedefiniz kaç?",
    "kpi.siklik": "Şu rakamlara ne sıklıkla bakılır?",
    "kpi.kaynak": "Şu rakamlar hangi kayıttan veya programdan alınır?",
    "kpi.baslangic": "Şu rakamların bugünkü değeri kaç? Yalnız sayı yazın.",
    "kanitlar": "Şu işlerin yapıldığını hangi kayıt gösterir, nerede ve ne kadar saklanır?",
    "kanitlar.kayit": "Şu işlerin yapıldığını hangi kayıt gösterir?",
    "kanitlar.yer": "Şu işlerin kayıtları nerede duruyor?",
    "kanitlar.saklama": "Şu işlerin kayıtları ne kadar saklanıyor?",
}


def _cevapli(cevaplar: dict[str, Any], no: str) -> bool:
    return (cevaplar.get(no) or {}).get("durum") == "cevap"


_YOK_OLABILIR = {"S-007", "S-008"}      # denetleyen kurum ve logo; oteki temel sorular "Bizde yok" ile kapanmaz


def _eksik_sorular(profil: dict[str, Any], kayit: dict[str, Any]) -> list[dict[str, Any]]:
    """Cevapsiz veya 'bilmiyor' sorular (kosulu saglananlar); 'yok' temel soru disinda eksik degildir."""
    sorular, cevaplar = _banka(kayit), kayit["cevaplar"]
    sonuc: list[dict[str, Any]] = []
    listede: set[str] = set()

    def yok(no: str) -> bool:
        return (cevaplar.get(no) or {}).get("durum") == "yok"

    for asama in soru_bankasi.ASAMALAR:
        for s in soru_bankasi.sec(sorular, _standartlar(profil), asama, cevaplar):
            no, es = s["no"], s.get("yerine")
            if _cevapli(cevaplar, no) or _alan_yok(kayit, s):
                continue
            if es:        # sema ile birim tablosu: biri yeter
                kayitli = no in (fm.SEMA_SORUSU, fm.BIRIM_SORUSU) and kayit["birimler"]
                if kayitli or _cevapli(cevaplar, es) or es in listede or (yok(no) and not yok(es)):
                    continue
            elif yok(no) and (s["onem"] != "temel" or no in _YOK_OLABILIR):
                continue
            listede.add(no)
            sonuc.append(s)
    return sonuc


def _bekleyen(sorular: list[dict[str, Any]], stdler: list[str]) -> dict[str, list[str]]:
    """Projede olmayan standardin dokumani (YS-BG-..) beklemez; ortak kodlar (YS-PR-..) kalir."""
    sonuc: dict[str, list[str]] = {}
    for s in sorular:
        if s["onem"] == "dokuman":
            for kod in s["dokumanlar"]:
                std = hafiza.STANDART_KISALTMA.get((hafiza.kod_coz(kod) or {}).get("kisaltma", ""))
                if std is None or std in stdler:
                    sonuc.setdefault(kod, []).append(s["no"])
    return sonuc


def bekleyen_dokumanlar(proje: str | os.PathLike[str]) -> dict[str, list[str]]:
    """{dokuman kodu: [cevapsiz soru]}. On bilgi kaydi olmayan projede bos."""
    if oku_kayit(proje) is None:
        return {}
    profil = _profil(proje)
    return _bekleyen(_eksik_sorular(profil, _kayit(proje)), _standartlar(profil))


def _kart_yollari(proje: str | os.PathLike[str], no: str) -> tuple[Path, Path]:
    klasor = Path(proje) / "00_HAFIZA" / "surecler"
    return klasor / f"{no}.json", klasor / "taslak" / f"{no}.json"


def _dolu_alan(kart: dict[str, Any], yol: str) -> bool:
    """'kpi.kaynak' kartta (ajan veya gorusme) doldurulmus mu."""
    alan, _, alt = yol.partition(".")
    deger = kart.get(alan)
    if not alt:
        return deger not in _BOS
    return isinstance(deger, list) and bool(deger) and all(
        isinstance(r, dict) and r.get(alt) not in _BOS for r in deger)


def _kart_eksikleri(proje, kayit: dict[str, Any], kitapliklar) -> tuple[list[dict], list[dict]]:
    """Surec kartlarinin eksikleri: (firmaya sorulacaklar, ajanin tamamlayacaklari)."""
    firma: list[dict[str, Any]] = []
    ajan: list[dict[str, Any]] = []
    bos: list[dict[str, Any]] = []               # hic cevaplanmamis surecler
    for s in kayit["surecler"]:
        cevaplar = s.get("cevaplar") or {}
        if s.get("karar") != "var" or not (kayit["surec_listesi_onayi"] or cevaplar):
            continue
        no, ad = s["no"], s["ad"]
        hazir, taslak = _kart_yollari(proje, no)
        mevcut = _json_oku(hazir) if hazir.is_file() else _json_oku(taslak) if taslak.is_file() else {}
        if hazir.is_file() and not surec.surec_dogrula(mevcut):
            continue
        if s.get("birlesen_cevaplar"):
            ajan.append({"no": no, "soru": f"{no} {ad}: birleştirilen süreçten gelen cevapları (birlesen_cevaplar: "
                                           f"{', '.join(s['birlesen_cevaplar'])}) karta elle ekleyin"})
        if not cevaplar and not mevcut:
            bos.append(s)
            continue
        kart, eksik = surec_tespit.kart_taslagi(s, surec_tespit.kutuphane_girdileri(s, kitapliklar),
                                                kayit["surecler"])
        ajanin: list[str] = []
        for e in eksik:
            if mevcut and _dolu_alan(mevcut, e):
                continue
            if e in _BASKA_YERDE:
                continue
            temel, _, alt = e.partition(".")
            if (cevaplar.get(temel) or {}).get("durum") == "yok":
                ajanin.append(f"{e} (firma \"Bizde yok\" dedi)")
            elif e in _KART_SORULARI:
                rakamlar = [_metin(k.get("ad")) for k in kart["kpi"] if k.get(alt) in _BOS and _metin(k.get("ad"))] \
                    if temel == "kpi" and alt else []
                adlar = ", ".join(f"\"{r}\"" for r in rakamlar)
                firma.append({"no": f"{no}.{e}", "tur": "kart", "alan": e,
                              "ad": f"{ad}: {', '.join(rakamlar)}" if rakamlar else ad,
                              "soru": f"\"{ad}\" süreci: {_KART_SORULARI[e].format(kpi=adlar or 'Bu')}"})
            else:
                ajanin.append(e)
        if ajanin:
            ajan.append({"no": no, "soru": f"{no} {ad} kartında tamamlanacak: {', '.join(ajanin)}"})
    # bos surecler gorusme listesini doldurmaz: formu donmeyenler tek satir, bos donen ucten fazlaysa tek satir
    if bekleyen := [s for s in bos if s["no"] not in kayit["okunan_surecler"]]:
        birimler = ", ".join(dict.fromkeys(s.get("birim") or "birimi belirsiz" for s in bekleyen))
        firma.append({"no": ", ".join(s["no"] for s in bekleyen), "tur": "kart",
                      "soru": f"Süreç bilgileri için {birimler} birim formu bekleniyor."})
    bos = [s for s in bos if s["no"] in kayit["okunan_surecler"]]
    if len(bos) > 3:
        firma.append({"no": ", ".join(s["no"] for s in bos), "tur": "kart",
                      "soru": f"{len(bos)} süreç sayfası boş döndü: {', '.join(s['ad'] for s in bos)}. "
                              "Bu süreçlerde sırayla neler yapılıyor?"})
    else:
        firma += [{"no": s["no"], "tur": "kart",
                   "soru": f"\"{s['ad']}\" süreç sayfası boş döndü: ne zaman başlar, sırayla neler yapılır, "
                           "hangi kayıt tutulur?"} for s in bos]
    return firma, ajan


def _satir_yazisi(satir: dict[str, Any]) -> str:
    return ", ".join(_metin(x) for x in satir.values() if _metin(x))


def _tablo_farki(eski: list[dict], yeni: list[dict]) -> str:
    """Iki tablonun yalniz farkli satirlari; her yanda en cok 3 satir."""
    parcalar = []
    for yer, bu, diger in (("1. cevapta olup 2. cevapta", eski, yeni), ("2. cevapta olup 1. cevapta", yeni, eski)):
        fazla = list(bu)
        for r in diger:
            if r in fazla:
                fazla.remove(r)
        if fazla:
            ek = f" ve {len(fazla) - 3} satır daha" if len(fazla) > 3 else ""
            parcalar.append(f"{yer} olmayan satır: {'; '.join(map(_satir_yazisi, fazla[:3]))}{ek}.")
    return " ".join(parcalar) or "Satırların sırası farklı."


def _celiski_sorulari(kayit: dict[str, Any]) -> list[dict[str, Any]]:
    """Birbirini tutmayan kisi sayilari: toplam, sertifika kapsami ve birim tablosu."""
    def sayi(no: str) -> float | None:
        c = kayit["cevaplar"].get(no) or {}
        return surec_tespit._sayi(c.get("deger")) if c.get("durum") == "cevap" else None

    def yaz(x: float) -> str:
        return str(int(x) if float(x).is_integer() else x)

    toplam = sayi(TOPLAM_SORUSU)
    if toplam is None:
        return []
    sonuc = []
    if (kapsam := sayi(KAPSAM_SORUSU)) is not None and kapsam > toplam:
        sonuc.append({"no": KAPSAM_SORUSU, "tur": "celiski",
                      "soru": f"Toplam {yaz(toplam)} kişi, sertifika kapsamında {yaz(kapsam)} kişi yazılmış. "
                              "Hangisi doğru?"})
    kisiler = [surec_tespit._sayi(b.get("kisi")) for b in kayit["birimler"]]
    if kisiler and None not in kisiler and sum(kisiler) != toplam:
        sonuc.append({"no": fm.BIRIM_SORUSU, "tur": "celiski",
                      "soru": f"Toplam {yaz(toplam)} kişi yazılmış, birim tablosundaki sayıların toplamı "
                              f"{yaz(sum(kisiler))} kişi. Hangisi doğru?"})
    return sonuc


def _fark_sorulari(kayit: dict[str, Any], sorular: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    son = {f["soru"]: f for f in kayit["farklar"]}
    adlar = {s["no"]: s["ad"] for s in kayit["surecler"] if s.get("karar") != "yok"}

    def goster(x: Any) -> str:
        return "(tablo)" if isinstance(x, list) else f"\"{x}\""

    sonuc = []
    for anahtar, f in son.items():
        no, _, alan = anahtar.partition(".")
        if anahtar in sorular:
            konu = sorular[anahtar]["soru"]
        elif no == "alan":
            konu = fm.ALAN_ETIKETLERI.get(alan, alan)
        elif no not in adlar:           # birlestirilen veya "yok" denen surec
            continue
        else:
            konu = f"{adlar[no]}: {fm.ALAN_ADLARI.get(alan, alan)}"
        eski, yeni = f["eski"], f["yeni"]
        ayrinti = (f". {_tablo_farki(eski, yeni)}" if isinstance(eski, list) and isinstance(yeni, list)
                   else f": {goster(eski)} ve {goster(yeni)}.")
        sonuc.append({"no": anahtar, "tur": "fark",
                      "soru": f"\"{konu}\" için iki farklı cevap var{ayrinti} Hangisi doğru?"})
    return sonuc


def _tamlik_satirlari(profil, kayit, kitapliklar) -> list[dict[str, Any]]:
    surecler = kayit["surecler"]
    if not (surecler or kayit["birimler"]):
        return []
    veri = {**kayit, "roller": kayit.get("roller") or profil.get("roller")}
    satirlar = surec_tespit.tamlik(veri, kitapliklar, _maddeler(profil) if surecler else {})
    if not surecler:        # liste kurulmadan yalniz sahipsiz gorev alani anlamlidir
        satirlar = [x for x in satirlar if x["tur"] == "sahipsiz_gorev_alani"]
    # birlesik soruda gorev alaninin yaninda semada olmayan yazilan birim de durur
    adlar_ = surec_tespit._ALAN_ADLARI
    yazilan = {adlar_.get(a, a): f"{adlar_.get(a, a)} (yazılan \"{b}\" şemada yok)"
               for a, b in kayit["alan_birim"].items() if b}
    sonuc = [{"no": x["konu"], "tur": x["tur"], "soru": x["soru"],
              "ad": yazilan.get(x["konu"], x["konu"]) if x["tur"] == "sahipsiz_gorev_alani" else x["konu"]}
             for x in satirlar]
    sorulan = {x["konu"] for x in satirlar if x["tur"] == "eksik_zorunlu_surec"}
    adlar = {_sade(b.get("birim")) for b in kayit["birimler"]}
    for s in surecler:
        if s.get("karar") == "var" and _sade(s.get("birim")) not in adlar:
            sonuc.append({"no": s["no"], "tur": "birimsiz_surec", "ad": s["ad"],
                          "soru": f"\"{s['ad']}\" işi hangi birimde yapılıyor?"})
        elif s.get("karar") == "aday" and s["ad"] not in sorulan:
            kosul = f" (genellikle şu durumda olur: {s['ne_zaman']})" if s.get("ne_zaman") else ""
            sonuc.append({"no": s["no"], "tur": "aday_surec", "ad": s["ad"] + kosul,
                          "soru": f"\"{s['ad']}\" süreci sizde var mı?{kosul}"})
    return sonuc


def eksikler(proje: str | os.PathLike[str]) -> dict[str, Any]:
    """{'temel','dokuman','yararli','tamlik','ajan': [{'no','soru',...}], 'bekleyen_dokumanlar': {kod: [no]}}."""
    profil, kayit = _profil(proje), _kayit(proje)
    eksik = _eksik_sorular(profil, kayit)
    sonuc: dict[str, Any] = {"temel": [], "dokuman": [], "yararli": []}
    for s in eksik:
        sonuc[s["onem"]].append({"no": s["no"], "soru": s["soru"], "asama": s["asama"]})
    if not kayit["surec_listesi_onayi"]:
        sonuc["temel"].append({"no": ONAY_EKSIGI, "asama": "birim",
                               "soru": "Süreç listesi işinizi doğru anlatıyor mu, eksik veya fazla süreç var mı?"})
    for liste in (sonuc["temel"], sonuc["dokuman"], sonuc["yararli"]):
        liste.sort(key=lambda x: soru_bankasi.ASAMALAR.index(x["asama"]))
    kitapliklar = kutuphaneler(profil) if kayit["surecler"] or kayit["birimler"] else {}
    firma, ajan = _kart_eksikleri(proje, kayit, kitapliklar)
    sorular = {s["no"]: s for s in _banka(kayit)}
    sonuc["tamlik"] = (_celiski_sorulari(kayit) + _tamlik_satirlari(profil, kayit, kitapliklar)
                       + _fark_sorulari(kayit, sorular) + firma)
    if not kayit["surec_listesi_onayi"]:
        ajan.append({"no": ONAY_EKSIGI, "soru": "Süreç listesini firmayla gözden geçirip `surecler --onayla` ile "
                                               "onaylayın"})
    if not kayit["birimler"] and _cevapli(kayit["cevaplar"], fm.SEMA_SORUSU):
        ajan.insert(0, {"no": fm.SEMA_SORUSU, "soru": "Organizasyon şemasını okuyup birimleri `birimler` komutuyla "
                                                      "kayda işleyin"})
    sonuc["ajan"] = ajan
    sonuc["bekleyen_dokumanlar"] = _bekleyen(eksik, _standartlar(profil))
    return sonuc


# ayni turden ucten cok tamlik sorusu gorusme listesinde tek satir olur; adlar sorunun sonuna yazilir
_TOPLU_SORULAR = {
    "surecsiz_birim": "Şu birimlerin işi süreç listesinde yok. Bu birimler hangi işleri yapıyor?",
    "sahipsiz_surec": "Şu süreçlerin sonucundan hangi unvan sorumlu?",
    "cift_sahip": "Şu süreçlerde birden çok sorumlu yazılmış. Her birinin sonucundan hangi unvan sorumlu?",
    "alicisiz_cikti": "Şu çıktıları kim alıyor?",
    "kaynaksiz_girdi": "Şu girdiler nereden geliyor?",
    "semada_olmayan_unvan": "Şu unvanlar organizasyon şemasında yok. Şemadaki hangi unvanlar bunlar, "
                            "yoksa şemaya eklenecek mi?",
    "eksik_zorunlu_surec": "Şu süreçler her kuruluşta beklenir. Bu işleri sizde kim, hangi adla yapıyor?",
    "sahipsiz_gorev_alani": "Şu işler hangi birimde yapılıyor? Şemadaki bir birim adını veya \"Bizde yok\" yazın:",
    "birimsiz_surec": "Şu işler hangi birimde yapılıyor?",
    "aday_surec": "Şu süreçler sizde var mı?",
}


def _toplu(satirlar: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Ayni turden (kart sorusunda ayni alandan) ucten cok satiri tek satira indirir."""
    def anahtar(x: dict[str, Any]) -> tuple[str, str]:
        return x["tur"], x.get("alan", "")

    gruplar: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for x in satirlar:
        gruplar.setdefault(anahtar(x), []).append(x)
    sonuc, yazilan = [], set()
    for x in satirlar:
        tur, alan = k = anahtar(x)
        soru = _KART_TOPLU.get(alan) if tur == "kart" else _TOPLU_SORULAR.get(tur)
        if not soru or len(gruplar[k]) <= 3:
            sonuc.append(x)
        elif k not in yazilan:
            yazilan.add(k)
            sonuc.append({"no": ", ".join(y["no"] for y in gruplar[k]), "tur": tur,
                          "soru": f"{soru} {'; '.join(y['ad'] for y in gruplar[k])}"})
    return sonuc


def _gorusme(e: dict[str, Any]) -> list[dict[str, Any]]:
    e = {**e, "tamlik": _toplu(e["tamlik"])}
    return [{**x, "onem": onem} for onem in ("temel", "tamlik", "dokuman", "yararli") for x in e[onem]][:EN_COK]


def gorusme_listesi(proje: str | os.PathLike[str]) -> list[dict[str, Any]]:
    """Bir turda sorulacak en cok 15 soru: temel, tamlik ve farklar, dokuman, yararli."""
    return _gorusme(eksikler(proje))


# ---------------------------------------------------------------- isleme

_EVET_HAYIR_ALANLARI = ("firma.regule", "firma.atik_isleme_lisansi")


def _dosya_bul(proje: str | os.PathLike[str], ad: str) -> str | None:
    """Projede adi verilen dosya; profile yazilacak goreli yol."""
    aranan = os.path.basename(ad.replace("\\", "/"))
    for klasor, altlar, dosyalar in os.walk(os.fspath(proje)):
        altlar.sort()
        if aranan in dosyalar:
            return Path(klasor, aranan).relative_to(proje).as_posix()
    return None


def _profile_cevaplar(proje, profil: dict[str, Any], kayit: dict[str, Any], rapor: list[str]) -> None:
    """'profil' yolu olan cevaplar. Bos alan doldurulur, dolu alan degistirilmez."""
    for s in soru_bankasi.yukle():
        yol, c = s["profil"], kayit["cevaplar"].get(s["no"]) or {}
        if not yol or c.get("durum") not in ("cevap", "yok"):
            continue
        *ust, son = yol.split(".")
        hedef: Any = profil
        for parca in ust:
            hedef = hedef.setdefault(parca, {}) if isinstance(hedef, dict) else None
        if yol == "kurumsal_kimlik.logo":
            if c.get("durum") == "yok" and not hedef.get(son) and not hedef.get("logo_yok_onayi"):
                hedef["logo_yok_onayi"] = True
                rapor.append("EKLE: kurumsal_kimlik.logo_yok_onayi = true (firma logo olmadığını bildirdi)")
        if c.get("durum") != "cevap":
            continue
        if not isinstance(hedef, dict) or isinstance(hedef.get(son), dict):
            rapor.append(f"BILGI: {s['no']} cevabı profile elle işlenmeli ({yol})")
            continue
        deger, eski = c["deger"], hedef.get(son)
        if yol == "kurumsal_kimlik.logo":
            bulunan = _dosya_bul(proje, deger)
            if not bulunan:
                if not eski:
                    rapor.append(f"BILGI: logo dosyası bekleniyor: {deger}")
                continue
            deger = bulunan
        elif isinstance(eski, bool) or yol in _EVET_HAYIR_ALANLARI:
            deger = deger == "Evet"
        elif isinstance(eski, list) and isinstance(deger, str):
            deger = [x.strip() for x in re.split(r"[;\n]", deger) if x.strip()]
        if deger == eski:
            continue
        if eski in (None, "", [], 0, False):        # bos veya varsayilan
            hedef[son] = deger
            if eski in (0, False):      # varsayilan mi bilincli mi ayirt edilemez: eski deger de gorunsun
                goster = lambda x: {True: "evet", False: "hayır"}[x] if isinstance(x, bool) else x
                rapor.append(f"DEĞİŞİR {yol}: {goster(eski)} → {goster(deger)}")
            else:
                rapor.append(f"EKLE: {yol} = {json.dumps(deger, ensure_ascii=False)}")
        else:
            rapor.append(f"FARK: {yol} profilde {json.dumps(eski, ensure_ascii=False)}, formda "
                         f"{json.dumps(deger, ensure_ascii=False)}; profil değiştirilmedi")


def _profile_surecler(profil: dict[str, Any], kayit: dict[str, Any], rapor: list[str]) -> set[str]:
    """Onayli listeyi surecler[] dizinine ekler; kart yazilabilecek surec numaralarini doner."""
    if not kayit["surec_listesi_onayi"]:
        if kayit["surecler"]:
            rapor.append("BILGI: süreç listesi onaylanmadığı için süreçler işlenmedi")
        return set()
    dizin = profil.get("surecler") or []
    mevcut = {x.get("no"): x for x in dizin if isinstance(x, dict)}
    uygun = set()
    for s in kayit["surecler"]:
        if s.get("karar") != "var":
            continue
        no, sahip = s["no"], surec_tespit._unvan(surec_tespit._sahip(s), birim=False)
        eski = mevcut.get(no)
        if eski and _sade(eski.get("ad")) != _sade(s["ad"]):
            rapor.append(f"FARK: {no} profilde \"{eski.get('ad')}\", listede \"{s['ad']}\"; süreç işlenmedi")
            continue
        uygun.add(no)
        if eski:
            if sahip and eski.get("sahip_rol") != sahip:
                rapor.append(f"FARK: {no} sorumlusu profilde \"{eski.get('sahip_rol')}\", formda \"{sahip}\"; "
                             "profil değiştirilmedi")
            continue
        if not sahip or s.get("tur") not in hafiza.SUREC_TURLERI:
            rapor.append(f"BILGI: {no} {s['ad']} süreç dizinine eklenmedi: "
                         f"{'sorumlu unvan' if not sahip else 'süreç türü'} yok")
            continue
        yeni = {"no": no, "ad": s["ad"], "tur": s["tur"], "sahip_rol": sahip, "birim": s.get("birim", ""),
                "kart": s.get("kart") or f"YS-SK-{no[3:]}"}
        profil["surecler"] = dizin = [*dizin, yeni]
        rapor.append(f"EKLE: surecler {no} {s['ad']}")
    return uygun


def _profile_sema(profil: dict[str, Any], kayit: dict[str, Any], rapor: list[str]) -> None:
    """organizasyon[] ve roller[]. Sorumluluk metni uydurulmaz."""
    if not kayit["birimler"]:
        return
    dizinde = {x.get("no") for x in profil.get("surecler") or []}
    sema = surec_tespit.organizasyon_kur(kayit["birimler"], [s for s in kayit["surecler"] if s["no"] in dizinde])
    eski = profil.get("organizasyon")
    if not eski:
        profil["organizasyon"] = sema
        rapor.append(f"EKLE: organizasyon ({len(sema)} birim)")
    elif [(b.get("birim"), b.get("bagli")) for b in eski] != [(b.get("birim"), b.get("bagli")) for b in sema]:
        rapor.append("FARK: profildeki organizasyon şeması birim listesinden farklı; profil değiştirilmedi")
    else:
        konan = {no for b in eski for no in b.get("surecler") or []}
        for hedef, b in zip(eski, sema):
            if ek := [no for no in b.get("surecler") or [] if no not in konan]:
                hedef["surecler"] = [*(hedef.get("surecler") or []), *ek]
                rapor.append(f"EKLE: organizasyon {b['birim']} süreçleri {', '.join(ek)}")

    var = {surec_tespit._anahtar(r.get("unvan")) for r in profil.get("roller") or []}
    yeni = []
    for b in kayit["birimler"]:
        unvan = surec_tespit._unvan(b.get("yonetici_rol"), birim=False)
        if unvan and surec_tespit._anahtar(unvan) not in var:
            var.add(surec_tespit._anahtar(unvan))
            yeni.append(unvan)
    if yeni:
        profil.setdefault("roller", []).extend({"unvan": u} for u in yeni)
        rapor.append(f"EKLE: roller {', '.join(yeni)}")
        rapor.append(f"BILGI: {len(yeni)} rolün sorumluluk metni yazılmadı; ajan yazacak")


def _taslakla_birlestir(yeni: dict[str, Any], eski: dict[str, Any], son: dict[str, Any] | None) \
        -> tuple[dict[str, Any], list[str]]:
    """Taslaktaki elle degisiklik korunur, dokunulmayan alan tazelenir: (kart, uygulanmayan yeni alanlar)."""
    kart, kalan = {}, []
    for alan in [*yeni, *(a for a in eski if a not in yeni)]:
        deger = eski.get(alan)
        dokunulmus = deger not in _BOS and (son is None or deger != son.get(alan))
        if not dokunulmus:
            kart[alan] = yeni.get(alan, deger)
            continue
        kart[alan] = deger
        aday = yeni.get(alan)
        if aday not in _BOS and aday != deger and (son is None or aday != son.get(alan)):
            kalan.append(alan)
    return kart, kalan


def _kartlar(proje, kayit: dict[str, Any], uygun: set[str], dizin: set[str], kitapliklar, rapor: list[str]) \
        -> list[tuple[Path, dict[str, Any], Path | None]]:
    """Yazilacak kartlar: (yol, kart, kaldirilacak taslak). Var olan kart dosyasi ezilmez."""
    yazilacak = []
    for s in kayit["surecler"]:
        no = s["no"]
        hazir, taslak = _kart_yollari(proje, no)
        if no not in uygun or not (s.get("cevaplar") or taslak.is_file()):
            continue
        yeni, _ = surec_tespit.kart_taslagi(s, surec_tespit.kutuphane_girdileri(s, kitapliklar), kayit["surecler"])
        son = s.get("son_taslak")
        if hazir.is_file():
            esas = son or _json_oku(hazir)
            if farkli := [a for a, d in yeni.items() if d not in _BOS and d != esas.get(a)]:
                rapor.append(f"FARK: {no} süreç kartı var, değiştirilmedi. Formdan gelen farklı alanlar: "
                             f"{', '.join(farkli)}")
            continue
        eski = _json_oku(taslak) if taslak.is_file() else None
        kart = yeni
        if eski is not None:
            kart, kalan = _taslakla_birlestir(yeni, eski, son)
            if kalan:
                rapor.append(f"FARK: {no} taslağında elle yazılan alanlar korundu; formdan gelen yeni bilgi: "
                             f"{', '.join(kalan)}")
        s["son_taslak"] = yeni
        hatalar = surec.surec_dogrula(kart)
        if no not in dizin:
            hatalar.append(f"{no}.sahip_rol: süreç listesinde sorumlu yok (surecler --karar {no}=var --rol UNVAN)")
        if hatalar:
            if kart != eski:
                yazilacak.append((taslak, kart, None))
            ilk = hatalar[0].removeprefix(f"{no}.")
            rapor.append(f"TASLAK: {no} {s['ad']} kartı taslak klasöründe ({len(hatalar)} eksik: {ilk}"
                         f"{' …' if len(hatalar) > 1 else ''})")
        else:
            yazilacak.append((hazir, kart, taslak))
            rapor.append(f"KART: {no} {s['ad']} tamamlandı")
    return yazilacak


def isle(proje: str | os.PathLike[str], uygula: bool = False) -> list[str]:
    """Cevaplari profile ve surec kartlarina isler; uygula=False yalniz yapilacaklari listeler."""
    profil = _profil(proje)
    if oku_kayit(proje) is None:
        raise ValueError("Ön bilgi kaydı yok; önce formu okutun (`oku`) veya `cevapla` kullanın.")
    kayit = _kayit(proje)
    once_kayit = copy.deepcopy(kayit)
    yeni = copy.deepcopy(profil)
    rapor: list[str] = []
    _profile_cevaplar(proje, yeni, kayit, rapor)
    uygun = _profile_surecler(yeni, kayit, rapor)
    _profile_sema(yeni, kayit, rapor)
    if hatalar := sorted(set(hafiza.profil_dogrula(yeni)) - set(hafiza.profil_dogrula(profil))):
        raise ValueError("\n".join(["İşlem yapılmadı; profil şu hataları verirdi:", *hatalar]))
    kartlar = _kartlar(proje, kayit, uygun, {x["no"] for x in yeni.get("surecler") or []}, kutuphaneler(profil) if uygun else {}, rapor)
    if uygula:
        if yeni != profil:
            _json_yaz(_profil_yolu(proje), yeni)
        for yol, kart, eski_taslak in kartlar:
            yol.parent.mkdir(parents=True, exist_ok=True)
            _json_yaz(yol, kart)
            if eski_taslak and eski_taslak.is_file():
                eski_taslak.unlink()          # taslak surecler/ altina gecti
        if kayit != once_kayit:
            yaz_kayit(proje, kayit)
    return rapor


# ---------------------------------------------------------------- komut satiri

def _arg_parser() -> hafiza._ArgParser:
    ap = hafiza._ArgParser(prog="on_bilgi.py", description="On bilgi formu, eksik listesi ve profile isleme.")
    alt = ap.add_subparsers(dest="komut", required=True)
    komutlar = {ad: alt.add_parser(ad) for ad in
                ("arastirma", "form", "oku", "birimler", "surecler", "cevapla", "eksik", "isle")}
    for p in komutlar.values():
        p.add_argument("--proje", required=True)
    a = komutlar["arastirma"].add_mutually_exclusive_group()
    a.add_argument("--sablon", action="store_true")
    a.add_argument("--onayla", action="store_true")
    a.add_argument("--sonucsuz", metavar="NEDEN")
    komutlar["form"].add_argument("--asama", required=True, choices=soru_bankasi.ASAMALAR)
    komutlar["form"].add_argument("--birim")
    komutlar["oku"].add_argument("dosya")
    komutlar["oku"].add_argument("--kaynak", default="form", choices=KAYNAKLAR)
    komutlar["birimler"].add_argument("dosya")
    s = komutlar["surecler"]
    is_ = s.add_mutually_exclusive_group()
    is_.add_argument("--karar", metavar="SR-NN=var|yok")
    s.add_argument("--gerekce")
    s.add_argument("--birim")
    s.add_argument("--rol")
    is_.add_argument("--ekle", metavar="AD")
    s.add_argument("--tur", default="Destek süreci", choices=hafiza.SUREC_TURLERI)
    is_.add_argument("--birlestir", nargs=2, metavar=("KAYNAK", "HEDEF"))
    is_.add_argument("--ad", nargs=2, metavar=("SR-NN", "AD"))
    is_.add_argument("--onayla", action="store_true")
    komutlar["cevapla"].add_argument("anahtar")
    komutlar["cevapla"].add_argument("deger", nargs="?")
    komutlar["cevapla"].add_argument("--durum", choices=("bilmiyor", "yok"))
    komutlar["isle"].add_argument("--uygula", action="store_true")
    return ap


def _arastirma_komutu(a) -> None:
    sorular = _arastirma_sorulari(_profil(a.proje))
    if a.sablon:
        yol = arastirma_sablonu(a.proje)
        print("BULGU YAZILABİLECEK SORULAR")
        for no, s in sorular.items():
            ek = f" [{' | '.join(s['secenekler'])}]" if s["secenekler"] else ""
            print(f"  {no} ({s['tur']}) {s['soru']}{ek}")
        print(f"TAMAM: {yol}")
    elif a.sonucsuz is not None:
        arastirma_sonucsuz(a.proje, a.sonucsuz)
        print("TAMAM: araştırmanın sonuçsuz kaldığı kaydedildi; form yalnız bankadaki sorularla basılır.")
    elif a.onayla:
        sonuc = arastirma_onayla(a.proje)
        print(f"TAMAM: araştırma onaylandı; {len(sonuc['bulgular'])} bulgu, {len(sonuc['ozel_sorular'])} özel soru.")
    else:
        for satir in firma_arastirma.ozet(arastirma_oku(a.proje), sorular):
            print(satir)
        print("Özeti kullanıcıya gösterin; onay verirse `arastirma --onayla` çalıştırın.")


def _surec_komutu(a) -> None:
    if (a.birim or a.rol or a.gerekce) and not (a.karar or a.ekle):
        raise ValueError("--birim, --rol ve --gerekce yalnız --karar veya --ekle ile kullanılır")
    if a.karar:
        no, ayrac, karar = a.karar.partition("=")
        if not ayrac:
            raise ValueError("--karar SR-NN=var veya SR-NN=yok biçiminde olmalı")
        surec_karar(a.proje, no, karar, a.gerekce, a.birim, a.rol)
    elif a.ekle:
        surec_ekle(a.proje, a.ekle, a.birim, a.rol, a.tur)
    elif a.birlestir:
        for satir in surec_birlestir(a.proje, *a.birlestir):
            print(satir)
    elif a.ad:
        surec_adlandir(a.proje, *a.ad)
    elif a.onayla:
        surec_onayla(a.proje)
        print("TAMAM: süreç listesi onaylandı.")
    else:
        surec_listesi_kur(a.proje)
    kaynaklar = {"akis": "akış", "birim": "birim", "kutuphane": "kütüphane", "elle": "elle"}
    for s in _kayit(a.proje)["surecler"]:
        ek = f"  benzer: {', '.join(s['benzer'])}" if s.get("benzer") else ""
        print(f"{s['no']}  {s.get('karar', ''):<5} {s['ad']}  ({s.get('birim') or 'birim yok'}"
              f"{', ' + s['sahip_rol'] if s.get('sahip_rol') else ''})  "
              f"[{', '.join(kaynaklar.get(x, x) for x in s.get('kaynak') or [])}]{ek}")


def _eksik_komutu(proje: str) -> None:
    e = eksikler(proje)
    liste = _gorusme(e)
    print(f"GÖRÜŞME LİSTESİ ({len(liste)} soru)")
    for i, x in enumerate(liste, start=1):
        # tamlik sorusu adi kendi icinde tasir; basa bir daha yazilmaz
        bas = "" if x.get("tur") in surec_tespit.TAMLIK_TURLERI else f"{x['no']}: "
        print(f"{i:>3}. [{x['onem']}] {bas}{x['soru']}")
    if e["bekleyen_dokumanlar"]:
        print("BEKLEYEN DOKÜMANLAR")
        for kod, nolar in e["bekleyen_dokumanlar"].items():
            print(f"  {kod}: {', '.join(nolar)}")
    if e["ajan"]:
        print("AJANIN TAMAMLAYACAKLARI (firmaya sorulmaz)")
        for x in e["ajan"]:
            print(f"  {x['soru']}")
    print("OZET: " + ", ".join(f"{k} {len(e[k])}" for k in ("temel", "tamlik", "dokuman", "yararli")))


def main(argv: list[str] | None = None) -> int:
    hafiza._utf8_konsol()
    a = _arg_parser().parse_args(argv)
    try:
        _profil(a.proje)
        if a.komut == "arastirma":
            _arastirma_komutu(a)
        elif a.komut == "form":
            print(f"TAMAM: {form_uret(a.proje, a.asama, a.birim)}")
        elif a.komut == "oku":
            sonuc = form_oku(a.proje, a.dosya, a.kaynak)
            for h in sonuc["hatali"]:
                print(f"HATALI: {h['sayfa']} sayfası {h['satir']}. satır: {h['neden']}")
            for u in sonuc["uyari"]:
                print(f"UYARI: {u['sayfa']} sayfası {u['satir']}. satır: {_KISI_UYARISI}")
            if sonuc["farkli"]:
                print(f"FARKLI: {', '.join(sonuc['farkli'])}")
            print(f"TAMAM: {len(sonuc['yeni'])} yeni, {len(sonuc['farkli'])} farklı, "
                  f"{len(sonuc['hatali'])} hatalı satır.")
        elif a.komut == "birimler":
            birimleri_yaz(a.proje, json.loads(Path(a.dosya).read_text(encoding="utf-8-sig")))
            print("TAMAM: birimler kayda yazıldı.")
        elif a.komut == "surecler":
            _surec_komutu(a)
        elif a.komut == "cevapla":
            if cevapla(a.proje, a.anahtar, a.deger, a.durum):
                print(f"UYARI: {a.anahtar}: {_KISI_UYARISI}")
            print(f"TAMAM: {a.anahtar} kaydedildi.")
        elif a.komut == "eksik":
            _eksik_komutu(a.proje)
        else:
            for satir in isle(a.proje, a.uygula):
                print(satir)
            print("TAMAM: işlendi." if a.uygula else "Bir şey yazılmadı; uygulamak için --uygula ekleyin.")
        return 0
    except ProfilYok as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 1
    except (OSError, ValueError) as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
