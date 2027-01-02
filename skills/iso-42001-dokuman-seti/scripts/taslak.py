#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
taslak.py — Ortak YS- prosedurlerini hazir taslaktan ve firmaya ozel cevaplardan uretir.

Kapsam: YS-PR-03, YS-PR-05, YS-PR-07, YS-PR-08, YS-PR-09 (yalniz Turkce). Profildeki
dokumanlar[] listesinde olan taslaklar uretilir; planda olmayan taslak, birlestigi dokumanin
Uygulama bolumune alt baslik olarak girer.

Kullanim:
    python taslak.py alanlar --profil <proje_profili.json>
        Cevaplanacak firmaya ozel alanlari, zayif/guclu ornekleriyle ve cevap dosyasinin
        bicimini basar. Taslak metnini okumaya gerek yoktur.

    python taslak.py uret --profil <proje_profili.json> --kaynak <_kaynak/02_Prosedurler>
                          [--cevap <taslak_cevaplari.json>] [--uzerine-yaz KOD,KOD]
        <KOD>.json + <KOD>.md ciftlerini yazar. Elle degistirilmis cift korunur.
        --cevap verilmezse 00_HAFIZA/taslak_cevaplari.json okunur.

Cikis kodlari: 0 tamam; 2 cevaplar eksik veya firmaya ozel degil, dosya yazilmadi; 1 kullanim hatasi.
"""
from __future__ import annotations

import argparse
import copy
import difflib
import hashlib
import json
import os
import re
import sys
from typing import Any

_BU_KLASOR = os.path.dirname(os.path.abspath(__file__))
if _BU_KLASOR not in sys.path:
    sys.path.insert(0, _BU_KLASOR)

import hafiza  # noqa: E402
import standart_paketi  # noqa: E402
import surec  # noqa: E402
import ys_dil  # noqa: E402
from tutarlilik_tarama import OLCULEMEZ  # noqa: E402

_TASLAK_KLASORLERI = (os.path.join(_BU_KLASOR, "..", "taslaklar"),
                      os.path.join(_BU_KLASOR, "..", "assets", "taslaklar"))
KODLAR = ("YS-PR-03", "YS-PR-05", "YS-PR-07", "YS-PR-08", "YS-PR-09")
CEVAP_DOSYASI = "taslak_cevaplari.json"
ASGARI_SORU = 5                 # YS-FR-02'deki firmaya ozel soru sayisi
DIS_TETKIKCI = "Dış tetkikçi"     # profilde olmasa da tetkik planina yazilabilir
DURUM_DOSYASI = "taslak_durumu.json"
# Egitim prosedurunu mikro kademede YS-PR-05'e birlestiren standartlar; digerlerinde ayri belge istenmez
_EGITIM_STANDARTLARI = {
    "iso-9001", "iso-14001", "iso-45001", "iso-10002",
    *(k for k, v in standart_paketi.tablo("egitim_birlesir").items() if v),
}
_BENZERLIK = 0.9
_GORELI_YIL_RE = re.compile(r"\b(?:bu|geçen|önümüzdeki|gelecek) yıl\w*")
_GENEL_YER = {"fabrika", "fabrikası", "deposu", "merkez", "merkezi", "ofis", "ofisi", "şube", "şubesi", "tesis",
              "tesisi", "ortam", "ortamı", "çalışma", "uzaktan", "genel", "müdürlük", "binası", "sahası", "organize",
              "sanayi", "bölgesi", "atölye", "atölyesi", "mağaza", "mağazası"}

ACIK_ISARET_RE = re.compile(r"\[FİRMAYA ÖZEL|\{\{\s*(?:profil|dok|deger|ek)\s*:")
_ALAN_RE = re.compile(r"^\[FİRMAYA ÖZEL: ([a-z_]+)\]$", re.M)
_EK_RE = re.compile(r"^\{\{ek:([a-z_]+)\}\}$", re.M)
_ISARET_RE = re.compile(r"\{\{(profil|dok|deger):([a-z_.]+)\}\}")


# ------------------------------------------------------------------ yukleme
def _klasor() -> str:
    for k in _TASLAK_KLASORLERI:
        if os.path.isfile(os.path.join(k, "ortak.json")):
            return k
    raise FileNotFoundError("taslaklar klasörü bulunamadı")


def _json_oku(yol: str) -> Any:
    with open(yol, encoding="utf-8-sig") as f:
        return json.load(f)


def _taslak_ekleri_uygula(dosya: str, veri: dict[str, Any]) -> dict[str, Any]:
    for p in standart_paketi.paketler():
        for ek in p["taslak_ekleri"]:
            if ek["dosya"] != dosya:
                continue
            hedef: Any = veri
            for parca in ek["yol"].split("."):
                if not isinstance(hedef, dict) or parca not in hedef:
                    raise ValueError(f"{p['kod']}.json: taslak_ekleri yolu bulunamadı ({dosya}:{ek['yol']})")
                hedef = hedef[parca]
            oge = copy.deepcopy(ek["oge"])
            if isinstance(hedef, list):
                hedef.append(oge)
            elif isinstance(hedef, dict):
                if not isinstance(oge, dict):
                    raise ValueError(f"{p['kod']}.json: taslak_ekleri hedefi sözlük, oge sözlük olmalı ({dosya}:{ek['yol']})")
                for k, v in oge.items():
                    hedef.setdefault(k, v)
            else:
                raise ValueError(f"{p['kod']}.json: taslak_ekleri hedefi liste veya sözlük olmalı ({dosya}:{ek['yol']})")
    return veri


def ortak() -> dict[str, Any]:
    veri = _json_oku(os.path.join(_klasor(), "ortak.json"))
    for p in standart_paketi.paketler():
        veri["sistem_adlari"].setdefault(p["kod"], p["sistem_adi"])
        tp = p["tetkik_programi"]
        if tp and tp not in veri["dokuman_baglari"]["tetkik_programi"]:
            veri["dokuman_baglari"]["tetkik_programi"].append(tp)
    return _taslak_ekleri_uygula("ortak", veri)


def taslak_oku(kod: str) -> tuple[dict[str, Any], str]:
    with open(os.path.join(_klasor(), f"{kod}.md"), encoding="utf-8-sig") as f:
        return _taslak_ekleri_uygula(kod, _json_oku(os.path.join(_klasor(), f"{kod}.json"))), f.read()


def soru_bankasi() -> dict[str, str]:
    """{madde adi: ic tetkik sorusu} — butun standartlarin numarali maddeleri."""
    veri = _json_oku(os.path.join(_klasor(), "tetkik_sorulari.json"))
    for ek in standart_paketi.tablo("tetkik_sorulari").values():
        for k, v in ek.items():
            veri.setdefault(k, v)
    return _taslak_ekleri_uygula("tetkik_sorulari", veri)


# ------------------------------------------------------------------ plan
def _duz(metin: Any) -> str:
    return re.sub(r"\s+", " ", hafiza._tr_lower(str(metin))).strip()


def _plan(profil: dict[str, Any]) -> dict[str, str]:
    """{kod: ad} — plandaki dokumanlar."""
    return {str(d.get("kod", "")).replace(".", "-"): str(d.get("ad") or "")
            for d in profil.get("dokumanlar") or [] if isinstance(d, dict)}


def _standartlar(profil: dict[str, Any]) -> list[str]:
    return [s["kod"] for s in profil.get("standartlar") or [] if isinstance(s, dict) and s.get("kod")]


def plan_coz(profil: dict[str, Any]) -> tuple[dict[str, list[str]], list[str]]:
    """({uretilecek kod: [icine giren taslak kodlari]}, notlar)."""
    plan, stdlar = _plan(profil), _standartlar(profil)
    birlesme = ortak()["birlesme"]
    hedefler: dict[str, list[str]] = {k: [] for k in KODLAR if k in plan}
    notlar: list[str] = []
    for kod in KODLAR:
        if kod in plan or kod not in birlesme:
            continue
        if kod == "YS-PR-03" and not (_EGITIM_STANDARTLARI & set(stdlar)
                                      and hafiza.olcek_hesapla(profil) == "mikro" and len(stdlar) == 1):
            continue
        hedef = next((h for h in birlesme[kod] if h in plan), None)
        if hedef in hedefler:
            hedefler[hedef].append(kod)
        elif hedef:
            notlar.append(f"{kod} planda yok, içeriği {hedef} içine girer. {hedef} taslakla üretilmez; "
                          "bu bölümü o belgenin kaynağına siz yazın.")
    return hedefler, notlar


# ------------------------------------------------------------------ firmaya ozgulluk
def _firma_terimleri(profil: dict[str, Any]) -> set[str]:
    """Cevapta aranan adlar: unvan, sistem, yer, surec. Firma adi sayilmaz, her cumleye eklenebilir."""
    terimler = {_duz(r["unvan"]) for r in profil.get("roller") or [] if isinstance(r, dict) and r.get("unvan")}
    terimler |= {_duz(s["ad"]) for s in profil.get("surecler") or [] if isinstance(s, dict) and s.get("ad")}
    for s in profil.get("sistemler") or []:
        ad = _duz(s.get("ad") if isinstance(s, dict) else s)
        if ad:
            terimler |= {ad, " ".join(ad.split()[:2])}
    for yer in (profil.get("firma") or {}).get("lokasyonlar") or []:
        terimler |= {k for k in re.findall(r"\w+", _duz(yer)) if len(k) >= 5 and k not in _GENEL_YER}
    return terimler - {""}


def _alanlar(kodlar: list[str]) -> dict[str, dict[str, Any]]:
    return {k: taslak_oku(k)[0].get("alanlar", {}) for k in kodlar}


def _firmadan(duz: str, terimler: set[str]) -> bool:
    return any(re.search(rf"(?<!\w){re.escape(x)}", duz) for x in terimler)


def _soru_hatalari(profil: dict[str, Any], sorular: Any, terimler: set[str]) -> list[str]:
    if not isinstance(sorular, list) or len(sorular) < ASGARI_SORU:
        return [f"tetkik_sorulari: firmaya özel en az {ASGARI_SORU} soru yazılmalı"]
    import madde_matrisi
    maddeler = {f"{std}:{m['no']}" for std, surum in madde_matrisi._standartlar(profil).items()
                for m in madde_matrisi.maddeler_yukle(std, surum)}
    hatalar, gorulen = [], set()
    for i, q in enumerate(sorular, start=1):
        yer = f"tetkik_sorulari[{i}]"
        if not isinstance(q, dict) or any(not str(q.get(a) or "").strip() for a in ("madde", "surec", "soru", "kanit")):
            hatalar.append(f"{yer}: madde, surec, soru ve kanit dolu olmalı")
            continue
        if q["madde"] not in maddeler:
            hatalar.append(f"{yer}: '{q['madde']}' projedeki standartlarda yok (biçim: iso-9001:8.5.1)")
        if not _firmadan(_duz(f"{q['soru']} {q['kanit']}"), terimler):
            hatalar.append(f"{yer}: soruda firmanın hiçbir unvanı, sistemi, yeri veya süreci geçmiyor")
        if _duz(q["soru"]) in gorulen:
            hatalar.append(f"{yer}: soru tekrar ediyor")
        gorulen.add(_duz(q["soru"]))
    return hatalar


def tetkik_programlari(profil: dict[str, Any]) -> list[str]:
    """Plandaki yillik tetkik programlarinin kodlari."""
    plan = _plan(profil)
    return [k for k in ortak()["dokuman_baglari"]["tetkik_programi"] if k in plan]


def _gecen_unvanlar(metin: str, unvanlar: list[str]) -> set[str]:
    """Metinde gecen unvanlar. Uzun unvan once ayrilir: 'Genel Müdür' icindeki 'Müdür' sayilmaz."""
    kalan, bulunan = _duz(metin), set()
    for u in sorted(unvanlar, key=len, reverse=True):
        kalan, n = re.subn(rf"(?<!\w){re.escape(_duz(u))}(?!\w)", "|", kalan)
        if n:
            bulunan.add(u)
    return bulunan


def tetkikci_secenekleri(profil: dict[str, Any], kok: str | os.PathLike[str]) -> dict[str, tuple[list[str], set[str]]]:
    """{surec no: (tetkik edebilecek profil unvanlari, kartta adim yuruten unvanlar)}. Sahip ikisinde de yoktur."""
    unvanlar = [r["unvan"] for r in profil.get("roller") or [] if isinstance(r, dict) and r.get("unvan")]
    sonuc = {}
    for s in profil.get("surecler") or []:
        if not isinstance(s, dict):
            continue
        no, yuruten = s.get("no"), set()
        yol = os.path.join(os.fspath(kok), "00_HAFIZA", "surecler", f"{no}.json")
        if os.path.isfile(yol):
            try:
                adimlar = surec.surec_oku(yol).get("adimlar") or []
            except (OSError, ValueError) as exc:
                raise ValueError(f"{no}.json okunamadı ({exc})") from exc
            kimler = " | ".join(str(a.get("kim") or "") for a in adimlar if isinstance(a, dict))
            yuruten = _gecen_unvanlar(kimler, unvanlar) - {s.get("sahip_rol")}
        sonuc[no] = ([u for u in unvanlar if u != s.get("sahip_rol") and u not in yuruten], yuruten)
    return sonuc


def _tetkik_plani_hatalari(profil: dict[str, Any], plan: Any, unvanlar: set[str], tarih: str,
                           kok: str | os.PathLike[str]) -> list[str]:
    if not isinstance(plan, list) or not plan:
        return ['tetkik_plani: her süreç için {"surec", "ay", "tetkikci"} satırı yazın']
    sahipler = {s.get("no"): s.get("sahip_rol") for s in profil.get("surecler") or [] if isinstance(s, dict)}
    try:
        secenekler = tetkikci_secenekleri(profil, kok)
    except ValueError as exc:
        return [f"tetkik_plani: {exc}"]
    hatalar, yillar = [], []                    # yillar: (yil, surec)
    cevap_yili = tarih[:4] if re.match(r"\d{4}-\d{2}", tarih) else ""
    for i, x in enumerate(plan, start=1):
        yer = f"tetkik_plani[{i}]"
        if not isinstance(x, dict) or any(not isinstance(x.get(a), str) for a in ("surec", "ay", "tetkikci")):
            hatalar.append(f"{yer}: surec, ay ve tetkikci dolu olmalı")
            continue
        no, tetkikci = x["surec"], x["tetkikci"]
        if no not in sahipler:
            hatalar.append(f"{yer}: '{no}' profildeki süreçlerden değil")
        uygun, yuruten = secenekler.get(no, ([], set()))
        oneri = (f"Uygun unvanlar: {', '.join(uygun)}" if uygun
                 else f"Uygun profil unvanı yok; tetkikci alanına '{DIS_TETKIKCI}' yazın")
        if tetkikci == DIS_TETKIKCI:
            pass
        elif tetkikci not in unvanlar:
            hatalar.append(f"{yer}: '{tetkikci}' profildeki unvanlardan değil")
        elif tetkikci == sahipler.get(no):
            hatalar.append(f"{yer}: {tetkikci} kendi sürecini tetkik edemez ({no}): sürecin sahibi. {oneri}")
        elif tetkikci in yuruten:
            hatalar.append(f"{yer}: {tetkikci} {no} sürecini tetkik edemez: süreç kartında adım yürütüyor. {oneri}")
        if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", x["ay"]):
            hatalar.append(f"{yer}: ay YYYY-AA biçiminde olmalı (ör. 2027-03)")
            continue
        yillar.append((x["ay"][:4], no))
        if x["ay"][:4] < cevap_yili:
            hatalar.append(f"{yer}: ay {x['ay']} cevap tarihinin yılından önce; {cevap_yili} veya sonraki bir yılı yazın")
    ilk = min((yil for yil, _ in yillar), default="")
    planlanan = {no for yil, no in yillar if yil == ilk}
    return hatalar + [f"tetkik_plani: {no} {ilk} yılında planlanmamış; {ilk} için bir satır ekleyin"
                      for no in sahipler if ilk and no not in planlanan]


def cevap_hatalari(profil: dict[str, Any], cevap: Any, kok: str | os.PathLike[str]) -> list[str]:
    """Cevap dosyasinin ret nedenleri; bos liste = gecerli. kok: surec kartlarinin okunacagi proje klasoru."""
    if not isinstance(cevap, dict):
        return [f"{CEVAP_DOSYASI}: JSON nesnesi olmalı"]
    hatalar: list[str] = []
    unvanlar = {r.get("unvan") for r in profil.get("roller") or [] if isinstance(r, dict)}
    roller = cevap.get("roller") if isinstance(cevap.get("roller"), dict) else {}
    for rol, aciklama in ortak()["roller"].items():
        if not roller.get(rol):
            hatalar.append(f"roller.{rol}: boş ({aciklama})")
        elif roller[rol] not in unvanlar:
            hatalar.append(f"roller.{rol}: '{roller[rol]}' profildeki unvanlardan değil")
    if not isinstance(cevap.get("birim_yoneticileri"), list) or not cevap["birim_yoneticileri"]:
        hatalar.append("birim_yoneticileri: süreç yöneten unvanların listesi boş")
    else:
        hatalar += [f"birim_yoneticileri: '{u}' profildeki unvanlardan değil"
                    for u in cevap["birim_yoneticileri"] if u not in unvanlar]
    if cevap.get("kontrol_eden") and cevap["kontrol_eden"] == cevap.get("hazirlayan"):
        hatalar.append("kontrol_eden: hazırlayan kendi belgesini kontrol edemez; başka bir unvan yazın")
    for alan in ("tarih", "hazirlayan", "kontrol_eden", "onaylayan"):
        if not str(cevap.get(alan) or "").strip():
            hatalar.append(f"{alan}: boş")

    hedefler, _ = plan_coz(profil)
    kullanilan = [k for h, ekler in hedefler.items() for k in (h, *ekler)]
    verilen = cevap.get("alanlar") if isinstance(cevap.get("alanlar"), dict) else {}
    terimler = _firma_terimleri(profil)
    gorulen: dict[str, str] = {}
    for kod, tanimlar in _alanlar(kullanilan).items():
        kod_cevaplari = verilen.get(kod) if isinstance(verilen.get(kod), dict) else {}
        for ad in kod_cevaplari:
            if ad not in tanimlar:
                hatalar.append(f"{kod}.{ad}: taslakta böyle bir alan yok (olanlar: {', '.join(tanimlar)})")
        for ad, t in tanimlar.items():
            yer, metin = f"{kod}.{ad}", kod_cevaplari.get(ad)
            if not isinstance(metin, str) or not metin.strip():
                hatalar.append(f"{yer}: cevap boş")
                continue
            if metin.strip().startswith("[DOLDURULACAK]"):
                continue
            duz = _duz(metin)
            if any(difflib.SequenceMatcher(None, duz, _duz(t[o]), autojunk=False).ratio() >= _BENZERLIK
                   for o in ("zayif", "guclu")):
                hatalar.append(f"{yer}: cevap örnek metnin aynısı; firmanın kendi uygulamasını yazın")
            if not _firmadan(duz, terimler):
                hatalar.append(f"{yer}: cevapta firmanın hiçbir unvanı, sistemi, yeri veya süreci geçmiyor")
            if duz in gorulen:
                hatalar.append(f"{yer}: cevap {gorulen[duz]} ile aynı")
            gorulen.setdefault(duz, yer)
            if m := _GORELI_YIL_RE.search(duz):
                hatalar.append(f"{yer}: '{m.group()}' yerine yılı rakamla yazın")
            hatalar += [f"{yer}: ölçülemez ifade '{x}' (sayı veya sıklık verin)" for x in OLCULEMEZ if x in duz]
    if "YS-FR-02" in _plan(profil):
        hatalar += _soru_hatalari(profil, cevap.get("tetkik_sorulari"), terimler)
    tetkik_plani = cevap.get("tetkik_plani")
    if tetkik_plani is not None or (tetkik_programlari(profil) and profil.get("surecler")):
        hatalar += _tetkik_plani_hatalari(profil, tetkik_plani, unvanlar, str(cevap.get("tarih") or ""), kok)
    ek = cevap.get("ek_bolumler")
    if ek is not None and (not isinstance(ek, dict) or any(not isinstance(x, str) for x in ek.values())):
        hatalar.append("ek_bolumler: {\"<KOD>\": \"### Başlık\\n\\nmetin\"} biçiminde olmalı")
    elif ek:
        hatalar += [f"ek_bolumler.{k}: bu kod taslakla üretilmiyor" for k in ek if k not in hedefler]
    deger = cevap.get("degerler")
    if deger is not None:
        bilinen = {d for k in kullanilan for d in taslak_oku(k)[0].get("degerler", {})}
        if not isinstance(deger, dict):
            hatalar.append("degerler: nesne olmalı")
        else:
            hatalar += [f"degerler.{k}: taslakta böyle bir değer yok" for k in deger if k not in bilinen]
    return hatalar


def proje_cevap_hatalari(profil: dict[str, Any], proje_koku: str | os.PathLike[str]) -> list[str]:
    """K3 icin: projede cevap dosyasi varsa ret nedenleri. Dosya yoksa taslak kullanilmamistir."""
    yol = os.path.join(os.fspath(proje_koku), "00_HAFIZA", CEVAP_DOSYASI)
    if not os.path.isfile(yol):
        return []
    try:
        return [f"taslak cevabı: {h}" for h in cevap_hatalari(profil, _json_oku(yol), proje_koku)]
    except (OSError, ValueError) as exc:
        return [f"taslak cevabı: {CEVAP_DOSYASI} okunamadı ({exc})"]


# ------------------------------------------------------------------ uretim
class _Doldurucu:
    def __init__(self, profil: dict[str, Any], cevap: dict[str, Any]):
        from ys_xlsx import standart_yilli
        self.o, self.profil, self.cevap = ortak(), profil, cevap
        self.stdlar, self.plan = _standartlar(profil), _plan(profil)
        firma = profil["firma"]
        self.sistem = (self.o["sistem_adlari"].get(self.stdlar[0], "Yönetim Sistemi") if len(self.stdlar) == 1
                       else "Entegre Yönetim Sistemi")
        yerler = [str(x) for x in firma.get("lokasyonlar") or []]
        self.alan = {
            "unvan": firma["unvan"], "kisa_ad": firma.get("kisa_ad") or firma["unvan"], "sistem": self.sistem,
            "standartlar": standart_yilli(profil.get("standartlar") or []) or "yönetim sistemi",
            "lokasyonlar": ", ".join(yerler) or firma["unvan"],
            **{f"rol.{k}": v for k, v in cevap["roller"].items()},
        }

    def bag(self, ad: str) -> str | None:
        return next((k for k in self.o["dokuman_baglari"][ad] if k in self.plan), None)

    def metin(self, metin: str, degerler: dict[str, Any], kendisi: str = "") -> str:
        def koy(m: re.Match[str]) -> str:
            tur, ad = m.groups()
            if tur == "profil":
                return str(self.alan[ad])
            if tur == "deger":
                return str(degerler[ad])
            kod = self.bag(ad)
            return f" ({kod})" if kod and kod != kendisi else ""
        return _ISARET_RE.sub(koy, metin)

    def derin(self, veri: Any, degerler: dict[str, Any], kendisi: str) -> Any:
        if isinstance(veri, str):
            return self.metin(veri, degerler, kendisi)
        if isinstance(veri, list):
            return [self.derin(x, degerler, kendisi) for x in veri]
        if isinstance(veri, dict):
            return {k: self.derin(v, degerler, kendisi) for k, v in veri.items()}
        return veri

    def rol(self, ad: str) -> str:
        if not ad.startswith("="):
            return self.alan[f"rol.{ad}"]
        if ad[1:] in ("Süreç sahibi", "Birim yöneticisi"):
            return f"{ad[1:]} ({', '.join(self.cevap['birim_yoneticileri'])})"
        return ad[1:]


def standarda_uyan(ogeler: list[Any], stdlar: list[str]) -> list[Any]:
    """"standartlar" alani olmayan ogeler ortaktir; olanlar yalniz o standart kapsamdaysa kalir."""
    return [x for x in ogeler if not isinstance(x, dict) or not x.get("standartlar")
            or set(x["standartlar"]) & set(stdlar)]


def _maddeler(d: _Doldurucu, kod: str) -> list[str]:
    from ys_xlsx import standart_yilli
    tablo = d.o["standart_maddeleri"][kod]
    return [f"{standart_yilli([s])} — {no}" for s in d.profil.get("standartlar") or []
            for no in tablo.get(s.get("kod"), tablo["*"])]


def _parca(d: _Doldurucu, kod: str, hedef: str) -> tuple[dict[str, Any], str]:
    """Tek taslagi doldurur; sozlesme dizileri ve govde doner."""
    t, govde = taslak_oku(kod)
    degerler = {**t.get("degerler", {}), **{k: v for k, v in (d.cevap.get("degerler") or {}).items()
                                            if k in t.get("degerler", {})}}
    alanlar = (d.cevap.get("alanlar") or {}).get(kod) or {}
    govde = _ALAN_RE.sub(lambda m: str(alanlar[m.group(1)]).strip(), govde)

    def ekle(m: re.Match[str]) -> str:
        return "\n\n".join(x["metin"] for x in standarda_uyan(t.get("ekler", []), d.stdlar) if x["yer"] == m.group(1))
    govde = d.metin(_EK_RE.sub(ekle, govde), degerler, hedef)
    tablolar: dict[str, Any] = {}
    for ad, tablo in t.get("tablolar", {}).items():
        satirlar = [s if isinstance(s, list) else s["satir"] for s in standarda_uyan(tablo["satirlar"], d.stdlar)]
        tablolar[ad] = {**tablo, "satirlar": satirlar}
    roller: dict[str, str] = {}
    for r in standarda_uyan(t["roller"], d.stdlar):      # ayni unvan iki rol ustlenirse tek satirda birlesir
        ad = d.rol(r["rol"])
        roller[ad] = f"{roller[ad]} {r['sorumluluk']}" if ad in roller else r["sorumluluk"]
    kayitlar = [{"kod": d.bag(k["bag"]), "ad": k["ad"], "saklama_suresi": k["saklama_suresi"],
                 "sorumlu_rol": d.rol(k["sorumlu"])} for k in t["kayitlar"] if d.bag(k["bag"])]
    ilgili = [x for x in dict.fromkeys(d.bag(b) for b in t["ilgili"]) if x and x != hedef]
    sozlesme = d.derin({"roller": [{"rol": k, "sorumluluk": v} for k, v in roller.items()],
                        "olcutler": t["olcutler"], "kayitlar": kayitlar, "ilgili_dokumanlar": ilgili,
                        "tanimlar": t["tanimlar"], "tablolar": tablolar}, degerler, hedef)
    return sozlesme, re.sub(r"\n{3,}", "\n\n", govde)


def _bolum(govde: str, baslik: str) -> str:
    m = re.search(rf"^## {re.escape(baslik)}\n(.*?)(?=^## |\Z)", govde, re.S | re.M)
    return m.group(1).strip() if m else ""


def _uygulamaya_ekle(govde: str, ek: str) -> str:
    return re.sub(r"\n+(?=^## Kayıtlar ve Saklama)", lambda _: f"\n\n{ek.strip()}\n\n", govde, count=1, flags=re.M)


def belge_kur(profil: dict[str, Any], cevap: dict[str, Any], kod: str,
              birlesen: list[str]) -> tuple[dict[str, Any], str]:
    """Tek belgenin (sozlesme, govde) cifti; birlesen taslaklar Uygulama bolumune girer."""
    d = _Doldurucu(profil, cevap)
    t, _ = taslak_oku(kod)
    s, govde = _parca(d, kod, kod)
    maddeler = _maddeler(d, kod)
    for ek_kod in birlesen:
        ek_t, _ = taslak_oku(ek_kod)
        ek, ek_govde = _parca(d, ek_kod, kod)
        uygulama = re.sub(r"^### ", "#### ", _bolum(ek_govde, "Uygulama"), flags=re.M)
        # olcutler hedef belgenin tek tablosunda toplanir; tabloyu tanitan cumle de cikar
        uygulama = re.sub(r"[^\n]+\n+\{\{tablo:olcutler\}\}", "", uygulama)
        govde = _uygulamaya_ekle(govde, f"### {ek_t['ad'].removesuffix(' Prosedürü')}\n\n{uygulama}")
        for r in ek["roller"]:
            var = next((x for x in s["roller"] if x["rol"] == r["rol"]), None)
            if var:
                var["sorumluluk"] += " " + r["sorumluluk"]
            else:
                s["roller"].append(r)
        s["olcutler"] += ek["olcutler"]
        s["kayitlar"] += [k for k in ek["kayitlar"] if k["kod"] not in {x["kod"] for x in s["kayitlar"]}]
        s["tanimlar"] += [x for x in ek["tanimlar"] if x[0] not in {y[0] for y in s["tanimlar"]}]
        s["ilgili_dokumanlar"] += [x for x in ek["ilgili_dokumanlar"] if x not in s["ilgili_dokumanlar"]]
        s["tablolar"].update(ek["tablolar"])
        maddeler += [m for m in _maddeler(d, ek_kod) if m not in maddeler]
    if ek_metin := (cevap.get("ek_bolumler") or {}).get(kod):
        govde = _uygulamaya_ekle(govde, ek_metin)
    tanimlar = s.pop("tanimlar")
    kisaltma = re.search(r"\((\w+)\)$", d.sistem)
    if kisaltma:
        tanimlar.insert(0, [kisaltma.group(1), f"{d.sistem[:kisaltma.start()].strip()}: {d.alan['kisa_ad']} içinde "
                                               f"{d.alan['standartlar']} standardına göre kurulan kurallar ve kayıtlar."])
    kimlik = {
        "kurulus": d.alan["unvan"], "kod": kod, "ad": d.plan.get(kod) or t["ad"],
        "sistem": kisaltma.group(1) if kisaltma else d.sistem, "standart": d.alan["standartlar"],
        "revizyon": str(cevap.get("revizyon") or "00"), "tarih": cevap["tarih"],
        "durum": cevap.get("durum") or "Taslak", "hazirlayan": cevap["hazirlayan"],
        "kontrol_eden": cevap.get("kontrol_eden") or "", "onaylayan": cevap["onaylayan"],
        "sahip_rol": d.rol(t["sahip"]), "gozden_gecirme": "Yıllık", "erisim_grubu": t["erisim_grubu"],
        "gizlilik": "İç Kullanım", "saklama_suresi": t["saklama_suresi"], "standart_maddeleri": maddeler,
    }
    s["tablolar"] = {"tanimlar": {"basliklar": ["Terim", "Tanım"], "satirlar": tanimlar}, **s["tablolar"]}
    return {"kimlik": kimlik, **s}, govde.strip() + "\n"


def _ozet(json_metni: str, govde: str) -> str:
    return hashlib.sha256(f"{json_metni}\0{govde}".replace("\r\n", "\n").encode("utf-8")).hexdigest()


def uret(profil: dict[str, Any], cevap: dict[str, Any], kaynak: str, durum_yolu: str,
         uzerine: frozenset[str] = frozenset()) -> dict[str, str]:
    """Ciftleri yazar; {kod: "yazıldı" | "korundu"} doner. Elle degisen dosyaya dokunmaz."""
    hedefler, _ = plan_coz(profil)
    belgeler = {}
    for kod, birlesen in hedefler.items():       # once hepsi kurulur, hata varsa dosya yazilmaz
        sozlesme, govde = belge_kur(profil, cevap, kod, birlesen)
        belgeler[kod] = (json.dumps(sozlesme, ensure_ascii=False, indent=2) + "\n", govde)
    durum = _json_oku(durum_yolu) if os.path.isfile(durum_yolu) else {}
    os.makedirs(kaynak, exist_ok=True)
    sonuc: dict[str, str] = {}
    for kod, (json_metni, govde) in belgeler.items():
        yollar = [os.path.join(kaynak, kod + u) for u in (".json", ".md")]
        mevcut = []
        for y in yollar:
            if os.path.isfile(y):
                with open(y, encoding="utf-8-sig") as f:
                    mevcut.append(f.read())
        if mevcut and kod not in uzerine and (len(mevcut) < 2 or _ozet(*mevcut) != durum.get(kod)):
            sonuc[kod] = "korundu"
            continue
        for y, metin in zip(yollar, (json_metni, govde)):
            with open(y, "w", encoding="utf-8", newline="\n") as f:
                f.write(metin)
        durum[kod] = _ozet(json_metni, govde)
        sonuc[kod] = "yazıldı"
    with open(durum_yolu, "w", encoding="utf-8", newline="\n") as f:
        json.dump(durum, f, ensure_ascii=False, indent=2)
        f.write("\n")
    return sonuc


# ------------------------------------------------------------------ komut satiri
def alan_metni(profil: dict[str, Any], kok: str | os.PathLike[str]) -> str:
    hedefler, notlar = plan_coz(profil)
    if not hedefler:
        return "\n".join(["Planda taslakla üretilecek doküman yok.", *notlar])
    satirlar = [f"Cevapları 00_HAFIZA/{CEVAP_DOSYASI} dosyasına yazın. Her cevap bir ila dört cümledir; firmanın "
                "unvanını, sistemini, yerini veya sürecini adıyla anar. Örnekler başka firmadandır, kopyalanmaz.",
                "Bilinmeyen bilgi '[DOLDURULACAK] <ne istendiği>' olarak yazılır.", ""]
    alan_iskeleti: dict[str, dict[str, str]] = {}
    degerler: dict[str, Any] = {}
    for hedef, ekler in hedefler.items():
        for kod in (hedef, *ekler):
            t, _ = taslak_oku(kod)
            satirlar.append(f"{kod} {t['ad']}" + (f" ({hedef} içine girer)" if kod != hedef else ""))
            for ad, a in t["alanlar"].items():
                satirlar += [f"  {ad}: {a['ne']}", f"    zayıf: {a['zayif']}", f"    güçlü: {a['guclu']}"]
            alan_iskeleti[kod] = {ad: "" for ad in t["alanlar"]}
            degerler.update(t.get("degerler", {}))
    satirlar += ["", "Roller profildeki unvanlardan seçilir; bir unvan birden çok role yazılabilir:"]
    satirlar += [f"  {k}: {v}" for k, v in ortak()["roller"].items()]
    satirlar += ["", "birim_yoneticileri: süreç yöneten bütün unvanlar (metindeki \"süreç sahibi\" ve \"birim yöneticisi\").",
                 "kontrol_eden, hazırlayandan farklı bir unvandır.",
                 "Hazır değerler (firma farklı uyguluyorsa cevap dosyasında \"degerler\" altına yazılır): "
                 + ", ".join(f"{k}={v}" for k, v in degerler.items()),
                 "Bu belgelere giren başka başlık varsa \"ek_bolumler\": {\"<KOD>\": \"### Başlık\\n\\nmetin\"}.", ""]
    satirlar += notlar
    ek_iskelet: dict[str, Any] = {}
    if "YS-FR-02" in _plan(profil):
        satirlar += [f"YS-FR-02 için firmaya özel {ASGARI_SORU}-10 soru yazın (tetkik_sorulari). Her maddenin genel sorusu "
                     "hazırdır, tekrar etmeyin; görüşmede çıkan her sorunun ve önceki bulgunun giderilip giderilmediğini sorun.",
                     "  zayıf: Bakımlar yapılıyor mu?",
                     "  güçlü: Gebze deposundaki üç forkliftin aylık bakımı yapıldı mı? Netsis'teki son kaydı "
                     "araçtaki etiketle karşılaştırın."]
        ek_iskelet["tetkik_sorulari"] = [{"madde": f"{(_standartlar(profil) or ['iso-9001'])[0]}:7.2", "surec": "",
                                          "soru": "", "kanit": ""}]
    if (programlar := tetkik_programlari(profil)) and profil.get("surecler"):
        secenekler = tetkikci_secenekleri(profil, kok)
        satirlar += ["", f"{', '.join(programlar)} için yıllık tetkik planı yazın (tetkik_plani). Her süreç en az bir satırdadır; ay "
                     "YYYY-AA biçimindedir; yılı cevap tarihinin yılından küçük olamaz. Her süreç ilk program yılında en az bir kez planlanır. "
                     "Tetkikçi o sürecin sahibi olmayan ve süreç kartında adım yürütmeyen bir unvandır. Uygun unvan "
                     f"kalmıyorsa '{DIS_TETKIKCI}' yazılır.",
                     *(f"  {s['no']} {s['ad']} (sahibi: {s['sahip_rol']}; uygun tetkikçi: "
                       f"{', '.join(secenekler[s['no']][0]) or DIS_TETKIKCI})" for s in profil["surecler"])]
        ek_iskelet["tetkik_plani"] = [{"surec": s["no"], "ay": "", "tetkikci": ""} for s in profil["surecler"]]
    if "YS-FR-01" in _plan(profil):
        satirlar += ["", "YS-FR-01 doldururken: matrise profildeki her unvanı ve cevaplarda geçen her kritik görevi ayrı "
                     "satır yazın. Görüşmede söylenmeyen öğrenim ve deneyim şartı [DOLDURULACAK: ...] kalır. Yıllık plana "
                     "bilinen eğitimleri ve bütün çalışanların yıllık farkındalık eğitimini yazın."]
    if "YS-FR-05" in _plan(profil):
        satirlar += ["YS-FR-05'in iç doküman satırlarını ortak_formlar.py yazar. Siz yalnız dış kaynaklı satırları ekleyin: "
                     "standart, mevzuat ve müşteri belgeleri; sorumlu ve sıklık dis_dokumanlar cevabıyla aynı olsun."]
    iskelet = {"tarih": "", "hazirlayan": "", "kontrol_eden": "", "onaylayan": "",
               "roller": dict.fromkeys(ortak()["roller"], ""), "birim_yoneticileri": [], "alanlar": alan_iskeleti,
               **ek_iskelet}
    return "\n".join([*satirlar, "Dosya biçimi:", json.dumps(iskelet, ensure_ascii=False)])


class _ArgParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        print(f"HATA: {message}", file=sys.stderr)
        raise SystemExit(1)


def main(argv: list[str] | None = None) -> int:
    for akim in (sys.stdout, sys.stderr):
        if hasattr(akim, "reconfigure"):
            akim.reconfigure(encoding="utf-8", errors="replace")
    ap = _ArgParser(description="Ortak YS- prosedürlerini taslaktan üretir.")
    alt = ap.add_subparsers(dest="komut", required=True, parser_class=_ArgParser)
    a1 = alt.add_parser("alanlar")
    a2 = alt.add_parser("uret")
    for a in (a1, a2):
        a.add_argument("--profil", required=True)
    a2.add_argument("--kaynak", required=True, help="prosedür kaynaklarının yazılacağı klasör")
    a2.add_argument("--cevap")
    a2.add_argument("--uzerine-yaz", dest="uzerine", default="", help="elle değişmiş olsa da yeniden yazılacak kodlar")
    a = ap.parse_args(argv)
    try:
        profil = hafiza.profil_oku(a.profil)
        kok = hafiza.proje_koku(a.profil)
        if hatalar := hafiza.profil_dogrula(profil):
            raise ValueError("profil geçersiz: " + "; ".join(hatalar))
        if ys_dil.profil_dili(profil)[0] != "tr":
            print("Taslaklar yalnız Türkçedir. Bu projenin dili İngilizce; ortak prosedürleri "
                  "references/kaynak-yazimi.md'ye göre siz yazın.")
            return 0
        if a.komut == "alanlar":
            print(alan_metni(profil, kok))
            return 0
        cevap = _json_oku(a.cevap or os.path.join(kok, "00_HAFIZA", CEVAP_DOSYASI))
    except (OSError, ValueError) as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 1
    if hatalar := cevap_hatalari(profil, cevap, kok):
        print("\n".join(f"RET: {h}" for h in hatalar) + "\nHiçbir dosya yazılmadı.", file=sys.stderr)
        return 2
    try:
        sonuc = uret(profil, cevap, a.kaynak, os.path.join(kok, "00_HAFIZA", DURUM_DOSYASI),
                     frozenset(x.strip() for x in a.uzerine.split(",") if x.strip()))
    except OSError as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 1
    for kod, durum in sonuc.items():
        print(f"{kod}: {durum}" + (" (elle değiştirilmiş; yenilemek için --uzerine-yaz " + kod + ")"
                                   if durum == "korundu" else ""))
    for n in plan_coz(profil)[1]:
        print("NOT: " + n)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
