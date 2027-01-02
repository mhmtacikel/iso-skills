#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
madde_matrisi.py — Uygulanabilirlik Beyani ve Madde Karsilama Listesi (YS-LS-03).

Her standart maddesinin ve kontrolun hangi surec ve dokumanla karsilandigini,
Ek A kontrolu olan standartlarda hangi kontrolun neden uygulandigini veya haric
tutuldugunu tek dosyada gosterir. Ek'i olmayan sette adi "Madde Karsilama
Listesi"dir (belge_adi). Kaynaklar: maddeler.json (madde numaralari, kendi kisa basliklarimiz,
varsayilan dokumanlar), surec tanimlari ve proje profili:

    dokumanlar[].maddeler : ["iso-27001:5.1", ...]   varsayilan eslemeye ek maddeler
    madde_kaydi[]         : {"madde": "iso-27001:9.2", "sorumlu", "haric_gerekce",
                             "kanit", "kanit_tarihi": "YYYY-AA-GG", "eksik",
                             "gerekce" (kontrolu dahil etme), "risk_no", "faaliyet_no",
                             "beklenen_kanit": "firmanin gercekten tuttugu kaydin adi",
                             "yer": [{"kod": "YS-EK-01", "bolum": "6. Iletisim"}]}
    standartlar[].rol     : yalniz 27701: "sorumlu", "isleyen" veya "her-ikisi" (varsayilan)
    ek_onlemler[]         : Ek A disindan secilen onlemler (Diger-1, Diger-2 ...); bkz. hafiza.py

Ust madde alt maddeleri kapsar ("8.3" -> 8.3.1-8.3.6); bent ("8.5.1 f") maddesine sayilir.

Kullanim:
    python madde_matrisi.py <proje_profili.json> --cikti <klasor>

Cikis kodlari: 0 tamam, 1 kullanim hatasi, 2 uretim hatasi
"""
from __future__ import annotations

import argparse
import copy
import datetime
import functools
import json
import os
import re
import sys
from typing import Any, Callable, Iterable

from openpyxl.utils import get_column_letter

import hafiza
import standart_paketi
import surec
import ys_dil
import ys_kimlik
from ys_xlsx import ILK_VERI, YSKayit, dosya_adi, kayit_ek, standart_yilli, tarih_bicimi_sec

KOD = "YS-LS-03"
_SISTEM = {"iso-27001": "BGYS", "iso-27701": "KVYS", "iso-42001": "YZYS"}
_ROL_DISI = {"sorumlu": ("A.2.", "B.8."), "isleyen": ("A.1.", "A.7.")}   # rol geregi uygulanmayan kontrol onekleri
_ROL_GEREKCESI = ("Kuruluş bu işleme faaliyetlerinde bu rolde bulunmadığından uygulanabilir değildir.",
                  "The control is not applicable because the organization does not act in this role for these "
                  "processing activities.")
_EK_27001_ESLEME = {"A.3.10": "A.5.20"}     # adi birebir ayni olmayan tek ortak kontrol
# Basligi standarda gore degisen ortak maddeler: ayni numara tek satirdir. (standartlar, ortak baslik, ingilizcesi)
_ORTAK_NO = {"4.1": (None, "Kuruluş ve bağlamı", "Organization and its context"),
             "5.2": (None, "Politika", "Policy"),
             "6.1.2": (hafiza.KONTROL_EKLI, "Risk değerlendirmesi", "Risk assessment"),
             "6.1.3": (hafiza.KONTROL_EKLI, "Risk işleme", "Risk treatment")}
EK_DISI = "ek-disi"                         # Ek A disindan secilen onlemlerin temasi
DURUMLAR = ("Uygulanıyor", "Kısmen", "Planlandı", "Karşılıksız", "Uygulanamaz")
_VERI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "maddeler.json")
_VERI_SORUMLUSU = {"2": ("Toplama ve işleme koşulları", "Conditions for collection and processing"),
                   "3": ("Veri sahiplerine karşı yükümlülükler", "Obligations to data subjects"),
                   "4": ("Tasarımdan ve varsayılan olarak gizlilik", "Privacy by design and by default"),
                   "5": ("Paylaşım, aktarım ve açıklama", "Sharing, transfer and disclosure")}
_TEMALAR = {
    "iso-27001": {"A.5": ("Kurumsal kontroller", "Organizational controls"),
                  "A.6": ("Kişi kontrolleri", "People controls"),
                  "A.7": ("Fiziksel kontroller", "Physical controls"),
                  "A.8": ("Teknolojik kontroller", "Technological controls")},
    "iso-27701": {**{f"{on}.{no}": (f"{rol[0]}: {ad[0]}", f"{rol[1]}: {ad[1]}")
                     for on, rol in (("A.1", ("Veri sorumlusu", "PII controller")), ("A.7", ("Veri sorumlusu", "PII controller")),
                                     ("A.2", ("Veri işleyen", "PII processor")), ("B.8", ("Veri işleyen", "PII processor")))
                     for no, ad in _VERI_SORUMLUSU.items()},
                  "A.3": ("Ortak bilgi güvenliği kontrolleri", "Shared information security controls")},
    "iso-42001": {"A.2": ("YZ politikaları", "AI policies"), "A.3": ("İç organizasyon", "Internal organization"),
                  "A.4": ("YZ sistemi kaynakları", "AI system resources"),
                  "A.5": ("Etki değerlendirmesi", "Impact assessment"),
                  "A.6.1": ("Sorumlu geliştirme yönetimi", "Management of responsible development"),
                  "A.6.2": ("YZ sistemi yaşam döngüsü", "AI system life cycle"),
                  "A.7": ("YZ sistemi verileri", "AI system data"),
                  "A.8": ("İlgili taraflara bilgi", "Information for interested parties"),
                  "A.9": ("YZ sisteminin kullanımı", "Use of AI systems"),
                  "A.10": ("Üçüncü taraf ve müşteri ilişkileri", "Third-party and customer relationships")},
}
_NO_RE = re.compile(r"((?:[AB]\.)?\d+(?:\.\d+)*)(?:[\s(].*)?")


@functools.lru_cache(maxsize=1)
def madde_verisi() -> dict[str, Any]:
    with open(_VERI, encoding="utf-8") as f:
        return {**json.load(f), **standart_paketi.tablo("maddeler")}


def maddeler_yukle(std: str, surum: str | None = None) -> list[dict[str, Any]]:
    """Standardin en alt duzey madde ve kontrolleri; surum bossa varsayilan surum."""
    veri = madde_verisi().get(std)
    if veri is None:
        raise ValueError(f"{std}: madde listesi yok")
    surum = str(surum or veri["varsayilan"]).split("+")[0].strip()
    if surum not in veri["surumler"]:
        raise ValueError(f"{std}: '{surum}' sürümünün madde listesi yok ({', '.join(veri['surumler'])})")
    return veri["surumler"][surum]


def tema_adi(std: str, no: str, dil: str = "tr") -> str:
    """Kontrol grubunun ('A.5') kendi kisa adimiz; taninmayan grupta bos metin."""
    return _TEMALAR.get(std, {}).get(no, ("", ""))[dil != "tr"]


def _standartlar(profil: dict[str, Any]) -> dict[str, str]:
    """{'iso-9001': '2026'}: projenin standartlari ve surumleri."""
    sonuc = {}
    for x in profil.get("standartlar") or []:
        varsayilan = madde_verisi().get(x["kod"], {}).get("varsayilan", "")
        sonuc[x["kod"]] = str(x.get("surum") or varsayilan).split("+")[0].strip()
    return sonuc


def _eslesen(atif: str, nolar: list[str]) -> list[str]:
    """Atfin kapsadigi en alt duzey maddeler; taninmayan veya fazla genis atifta bos liste."""
    m = _NO_RE.fullmatch(atif.strip())
    if not m:
        return []
    no = m.group(1)
    if no.count(".") < (2 if no[0] in "AB" else 1):      # "8" veya "A.5" kapsama kaniti degildir
        return []
    return [n for n in nolar if n == no or n.startswith(no + ".") or no.startswith(n + ".")]


def _haric_tutulabilir(std: str, no: str) -> bool:
    """Kontroller ve ISO 9001'in 7.1 ile 8. madde sartlari gerekceyle haric tutulabilir."""
    return no[0] in "AB" or (std == "iso-9001" and no.startswith(("7.1.", "8.")))


def _gecmis_tarih(deger: Any) -> bool:
    try:
        return datetime.date.fromisoformat(str(deger)) <= datetime.date.today()
    except ValueError:
        return False


def _durum(satir: dict[str, Any], kayit: dict[str, Any]) -> str:
    if kayit.get("haric_gerekce"):
        return "Uygulanamaz"
    if not satir["surec"] and not satir["dokuman"]:
        return "Karşılıksız"
    if not kayit.get("kanit"):
        return "Planlandı"
    return "Uygulanıyor" if _gecmis_tarih(kayit.get("kanit_tarihi")) and not kayit.get("eksik") else "Kısmen"


def ek_onlemler(profil: dict[str, Any] | None) -> list[dict[str, Any]]:
    """Ek A disindan secilen onlemlerin matris satirlari."""
    profil = profil or {}
    std_surum, dil = _standartlar(profil), ys_dil.profil_dili(profil)[0]
    adlar = {str(d.get("kod", "")).replace(".", "-"): d.get("ad", "") for d in profil.get("dokumanlar") or []}
    satirlar: list[dict[str, Any]] = []
    for i, k in enumerate(profil.get("ek_onlemler") or []):
        kodlar = [x.replace(".", "-") for x in k["dokuman"]]
        eksik = [x for x in kodlar if x not in adlar]
        if eksik or k["std"] not in std_surum:
            raise ValueError(f"ek_onlemler[{i}]: " + (f"{', '.join(eksik)} doküman planında yok" if eksik
                                                      else f"{k['std']} projenin standartları arasında yok"))
        sira = 1 + sum(x["std"] == k["std"] for x in satirlar)
        satir = {"std": k["std"], "standart": f"{surec.standart_adi(k['std'])}:{std_surum[k['std']]}".rstrip(":"),
                 "madde": f"{'Diğer' if dil == 'tr' else 'Other'}-{sira}", "ek_onlem": True, "ad": k["ad"], "ad_en": k["ad"],
                 "gerekce": k["gerekce"], "risk_no": k.get("risk", ""), "faaliyet_no": "", "haric_gerekce": "", "surec": [], "yerler": [(x, "") for x in kodlar],
                 "dokuman": [f"{x} {adlar[x]}".strip() for x in kodlar], "nasil": [], "kpi": [], "kanitlar": [], "kanit_kartlari": [],
                 "sorumlu": k["sorumlu"], "beklenen_kanit": k.get("beklenen_kanit", ""), "beklenen_kanit_en": k.get("beklenen_kanit", ""),
                 "kanit": k.get("kanit", ""), "kanit_tarihi": k.get("kanit_tarihi", ""), "aciklama": k.get("eksik", "")}
        satirlar.append({**satir, "durum": _durum(satir, k)})
    return satirlar


def matris_kur(profil: dict[str, Any], surecler: list[dict[str, Any]],
               maddeler: dict[str, list[dict[str, Any]]] | None = None) -> list[dict[str, Any]]:
    """Projenin butun maddeleri icin satir listesi. Taninmayan atiflarin hepsini iceren ValueError verir."""
    std_surum, dil = _standartlar(profil), ys_dil.profil_dili(profil)[0]
    rol = next((x.get("rol") for x in profil.get("standartlar") or [] if x["kod"] == "iso-27701"), "")
    maddeler = maddeler or {s: maddeler_yukle(s, v) for s, v in std_surum.items()}
    nolar = {s: [m["no"] for m in ms] for s, ms in maddeler.items()}
    hatalar: list[str] = []

    def bul(yer: str, std: str, atif: str) -> list[tuple[str, str]]:
        if std not in nolar:
            hatalar.append(f"{yer}: {std} projenin standartları arasında yok")
            return []
        bulunan = _eslesen(atif, nolar[std])
        if not bulunan:
            hatalar.append(f"{yer}: '{atif}' {std} için geçerli bir madde veya kontrol numarası değil")
        return [(std, n) for n in bulunan]

    surec_of: dict[tuple[str, str], list[dict[str, Any]]] = {}
    kanit_of: dict[tuple[str, str], list[str]] = {}      # surec kartindaki kayit yalniz bagli oldugu maddenin kanitidir
    for s in surecler:
        for x in s.get("standart") or []:
            for atif in x["maddeler"]:
                for a in bul(f"{s['no']}.standart", x["std"], atif):
                    if s not in surec_of.setdefault(a, []):
                        surec_of[a].append(s)
        for k in s.get("kpi") or []:
            for atif in k["madde"]:
                bul(k["no"], *atif.split(":", 1))
        for x in s.get("kanitlar") or []:
            for atif in x.get("maddeler") or []:
                for a in bul(f"{s['no']}.kanitlar", *atif.split(":", 1)):
                    kanit_of.setdefault(a, []).append(f"{x['kayit']}: {x['yer']}")

    adlar = {}
    dokuman_of: dict[tuple[str, str], list[str]] = {}
    for d in profil.get("dokumanlar") or []:
        kod = str(d.get("kod", "")).replace(".", "-")
        adlar[kod] = d.get("ad", "")
        for std, ms in maddeler.items():
            for m in ms:
                if kod in m["dokuman"]:
                    dokuman_of.setdefault((std, m["no"]), []).append(kod)
        for atif in d.get("maddeler") or []:
            for a in bul(kod, *atif.split(":", 1)):
                dokuman_of.setdefault(a, []).append(kod)

    # Alt maddeye yazilan kayit, ust maddeye yazilani ezer: once kisa numaralar islenir.
    kayit_of: dict[tuple[str, str], dict[str, Any]] = {}
    for k in sorted(profil.get("madde_kaydi") or [], key=lambda x: x["madde"].count(".")):
        std, atif = k["madde"].split(":", 1)
        for y in k.get("yer") or []:
            if y["kod"].replace(".", "-") not in adlar:
                hatalar.append(f"madde_kaydi {k['madde']}: {y['kod']} doküman planında yok")
        for a in bul(f"madde_kaydi {k['madde']}", std, atif):
            if k.get("haric_gerekce") and not _haric_tutulabilir(*a):
                hatalar.append(f"madde_kaydi {k['madde']}: bu madde hariç tutulamaz")
            kayit_of[a] = {**kayit_of.get(a, {}), **k}
    if hatalar:
        raise ValueError("\n".join(dict.fromkeys(hatalar)))

    matris = []
    for std, ms in maddeler.items():
        for m in ms:
            a = (std, m["no"])
            kayit, sahipler = kayit_of.get(a, {}), surec_of.get(a, [])
            if std == "iso-27701" and not kayit.get("haric_gerekce") and m["no"].startswith(_ROL_DISI.get(rol, ())):
                kayit = {**kayit, "haric_gerekce": _ROL_GEREKCESI[dil != "tr"]}
            yerler = {(s["kart"], "") for s in sahipler} | {(k, "") for k in dokuman_of.get(a, [])}
            for y in kayit.get("yer") or []:
                yerler = {x for x in yerler if x != (y["kod"].replace(".", "-"), "")}
                yerler.add((y["kod"].replace(".", "-"), y.get("bolum", "")))
            if kayit.get("haric_gerekce"):       # uygulanmayan kontrolu uygulayan dokuman olmaz
                yerler = set()
            kart_adi = {s["kart"]: s["ad"] for s in sahipler}
            satir = {
                "std": std, "standart": f"{surec.standart_adi(std)}:{std_surum.get(std, '')}".rstrip(":"),
                "madde": m["no"], "ad": m["ad"], "ad_en": m["ad_en"],
                "surec": [f"{s['no']} {s['ad']}" for s in sahipler],
                "yerler": sorted(yerler),
                "dokuman": [f"{k} {adlar.get(k) or kart_adi.get(k, '')}".strip() + (f" ({b})" if b else "")
                            for k, b in sorted(yerler)],
                "nasil": list(dict.fromkeys(f"{s['no']}: {x['nasil']}" for s in sahipler for x in s.get("standart") or []
                                            if x["std"] == std and x.get("nasil")
                                            and any(m["no"] in _eslesen(atif, nolar[std]) for atif in x["maddeler"]))),
                "kpi": [k for s in surecler for k in s.get("kpi") or []
                        if any(b == std and m["no"] in _eslesen(atif, nolar[std])
                               for b, atif in (y.split(":", 1) for y in k["madde"]))],
                "kanitlar": list(dict.fromkeys(kanit_of.get(a, []))),
                "kanit_kartlari": list(dict.fromkeys(s["kart"] for s in sahipler      # kaydi maddeye baglanmis kart genel yer olarak gosterilmez
                                                   if s.get("kanitlar") and not any(k.get("maddeler") for k in s["kanitlar"]))),
                "sorumlu": kayit.get("sorumlu") or "; ".join(dict.fromkeys(s["sahip_rol"] for s in sahipler)),
                "beklenen_kanit": kayit.get("beklenen_kanit") or m["kanit"],
                "beklenen_kanit_en": kayit.get("beklenen_kanit") or m["kanit_en"],
                "kanit": kayit.get("kanit", ""), "kanit_tarihi": kayit.get("kanit_tarihi", ""),
                "aciklama": kayit.get("haric_gerekce") or kayit.get("eksik", ""),
                **{x: kayit.get(x, "") for x in ("gerekce", "risk_no", "faaliyet_no", "haric_gerekce")},
            }
            satir["durum"] = _durum(satir, kayit)
            matris.append(satir)
    return matris + ek_onlemler(profil)


def karsiliksizlar(matris: list[dict[str, Any]]) -> list[str]:
    """Sureci ve dokumani olmayan, gerekceyle haric de tutulmamis maddeler."""
    return [f"{x['standart']} {x['madde']} {x['ad']}: karşılayan süreç veya doküman yok"
            for x in matris if x["durum"] == "Karşılıksız"]


def belge_adi(standartlar: Iterable[str]) -> str:
    """YS-LS-03'un adi: sette Ek A kontrolu olan standart varsa beyan da bu dosyadir."""
    ek_var = any(s in hafiza.KONTROL_EKLI for s in standartlar)
    return "Uygulanabilirlik Beyanı ve Madde Karşılama Listesi" if ek_var else "Madde Karşılama Listesi"


def no_sirasi(no: str) -> list[int]:
    return [int(x) for x in re.findall(r"\d+", no)]


def kendi_yapisi(x: dict[str, Any]) -> bool:
    """10002 ve 27701:2019 ortak madde yapisini kullanmaz; ayri bolum olur."""
    return x["std"] == "iso-10002" or x["standart"] == "ISO/IEC 27701:2019"


def _ortak_no(x: dict[str, Any]) -> bool:
    return x["madde"] in _ORTAK_NO and (_ORTAK_NO[x["madde"]][0] is None or x["std"] in _ORTAK_NO[x["madde"]][0])


def grup_adi(grup: list[dict[str, Any]], ek: str = "") -> str:
    """Ortak madde grubunun basligi; tek standartli grupta standardin kendi basligi. ek: "" veya "_en"."""
    if len(grup) == 1:
        return grup[0]["ad" + ek]
    adlar = {x["ad" + ek] for x in grup}
    if len(adlar) > 1 and _ortak_no(grup[0]):
        return _ORTAK_NO[grup[0]["madde"]][2 if ek else 1]
    return grup[0]["ad" + ek].split(": genel")[0].split(": general")[0]


def grupla(matris: list[dict[str, Any]]) -> tuple[list[list[dict[str, Any]]], list[list[dict[str, Any]]],
                                                   dict[str, list[dict[str, Any]]]]:
    """(ortak madde gruplari, kendi yapisi olan maddeler, {kontrol temasi: kontroller})."""
    ortak: dict[str, list[dict[str, Any]]] = {}
    ayri, temalar = [], {}
    for x in matris:
        if x.get("ek_onlem"):
            temalar.setdefault(f"{x['standart']}|{EK_DISI}", []).append(x)
        elif x["madde"][0] in "AB":
            temalar.setdefault(f"{x['standart']}|{x['madde'].rsplit('.', 1)[0]}", []).append(x)
        elif kendi_yapisi(x):
            ayri.append([x])
        else:
            grup = ortak.setdefault(f"#{x['madde']}" if _ortak_no(x) else x["ad"].split(": genel")[0], [])
            if any(y["std"] == x["std"] for y in grup):
                ortak[f"{x['ad']}|{x['madde']}"] = [x]
            else:
                grup.append(x)
    return sorted(ortak.values(), key=lambda g: no_sirasi(g[0]["madde"])), ayri, temalar


def varsayilanlari_yaz(matris: list[dict[str, Any]], profil: dict[str, Any],
                       donustur: Callable[[str], str] | None = None) -> None:
    """Surec kaydi olmayan projede dokumani belli olmayan satira maddenin varsayilan dokumanlarini yazar.

    donustur: sade set kod eslemesi. Surec kaydi olmadigi icin "Karsiliksiz" denemez, durum Planlandi olur.
    """
    adlar = {str(d.get("kod", "")).replace(".", "-"): d.get("ad", "") for d in profil.get("dokumanlar") or []}
    veri = {(s, m["no"]): m["dokuman"] for s, v in _standartlar(profil).items() for m in maddeler_yukle(s, v)}
    for x in matris:
        if x["yerler"] or x["haric_gerekce"] or x.get("ek_onlem"):
            continue
        kodlar = list(dict.fromkeys((donustur or str)(k) for k in veri[x["std"], x["madde"]]))
        x["dokuman"] = [f"{k} {adlar.get(k, '')}".strip() for k in kodlar]
        if x["durum"] == "Karşılıksız":
            x["durum"] = _durum({"surec": [], "dokuman": x["dokuman"]}, x)


def _basliklar(yol: str) -> list[str]:
    """Word belgesinin basliklari, PowerPoint slayt basliklari veya Excel dosyasinin sayfa adlari."""
    if yol.lower().endswith(".pptx"):
        import zipfile
        from xml.etree import ElementTree
        p, a = (f"{{http://schemas.openxmlformats.org/{x}/2006/main}}" for x in ("presentationml", "drawingml"))
        with zipfile.ZipFile(yol) as z:
            kokler = [ElementTree.fromstring(z.read(n)) for n in z.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)]
        return ["".join(t.text or "" for t in sp.iter(a + "t")) for k in kokler for sp in k.iter(p + "sp")
                if any(x.get("type") in ("title", "ctrTitle") for x in sp.iter(p + "ph"))]
    if yol.lower().endswith(".docx"):
        from docx import Document
        return [p.text for p in Document(yol).paragraphs if p.style.name.startswith(("Heading", "Başlık"))]
    from openpyxl import load_workbook
    wb = load_workbook(yol, read_only=True)
    try:
        return list(wb.sheetnames)
    finally:
        wb.close()


def _bolum_var(bolum: str, basliklar: list[str]) -> bool:
    b = hafiza._tr_lower(bolum).strip(" .")
    for x in map(hafiza._tr_lower, basliklar):
        if re.match(re.escape(b) + r"(?![\w])(?!\.\d)", x) or (not b.replace(".", "").isdigit() and b in x):
            return True
    return False


def belge_hatalari(klasor: str | os.PathLike[str], matris: list[dict[str, Any]]) -> list[str]:
    """Matriste atif verilen dokuman ve bolumlerden sette bulunmayanlar."""
    dosyalar: dict[str, list[str]] = {}
    for kok, dizinler, adlar in os.walk(os.fspath(klasor)):
        dizinler[:] = [d for d in dizinler if not d.startswith((".", "_"))]
        for ad in adlar:
            m = hafiza.DOKUMAN_KOD_METIN_RE.match(ad)
            if m and ad.lower().endswith((".docx", ".xlsx", ".xlsm", ".pptx")):
                dosyalar.setdefault(m.group(1).replace(".", "-"), []).append(os.path.join(kok, ad))
    hatalar: dict[str, None] = {}
    okunan: dict[str, list[str]] = {}
    for x in matris:
        if x["durum"] == "Uygulanamaz":
            continue
        for kod, bolum in x["yerler"]:
            if kod not in dosyalar:
                hatalar[f"{kod} sette yok"] = None
            elif bolum:
                if kod not in okunan:
                    okunan[kod] = [b for y in dosyalar[kod] for b in _basliklar(y)]
                if not _bolum_var(bolum, okunan[kod]):
                    hatalar[f"{x['standart']} {x['madde']}: {kod} içinde '{bolum}' bölümü yok"] = None
    return list(hatalar)


# ------------------------------------------------------------------ dosya
_GENISLIK = {"Başlık": 30, "Kontrol Grubu": 18, "Kontrol Başlığı": 30, "Süreç": 26, "Bizde Nasıl Uygulanıyor": 48,
             "Uygulayan Doküman": 40, "Sorumlu": 22, "Beklenen Kanıt": 34, "Kanıt": 24, "Kanıt Tarihi": 13,
             "Açıklama": 34, "Uygulanabilir (E/H)": 13, "Dahil Etme Gerekçesi": 40, "İlgili Risk No": 16,
             "İlgili İşleme Faaliyeti No": 18, "Bağlı 27001 Kontrolü": 14, "Hariç Tutma Gerekçesi": 40,
             "Son Gözden Geçirme": 14}


def _tekil(degerler: Iterable[str]) -> str:
    return "\n".join(dict.fromkeys(x for x in degerler if x))


def _surecte_topla(cumleler: Iterable[str]) -> str:
    """Ayni surecin cumleleri tek satirda."""
    toplu: dict[str, list[str]] = {}
    for x in dict.fromkeys(cumleler):
        no, cumle = x.split(": ", 1)
        toplu.setdefault(no, []).append(cumle.rstrip("."))
    return "\n".join(f"{no}: {'. '.join(c)}." for no, c in toplu.items())


def _kisa(std: str) -> str:
    return std.removeprefix("iso-")


def _tarih(deger: str) -> Any:
    """'YYYY-AA-GG' metni gercek tarih hucresi olur; baska metin aynen kalir."""
    try:
        return datetime.date.fromisoformat(deger)
    except ValueError:
        return deger


def _sayfa_yaz(k: YSKayit, ad: str, basliklar: list[str], satirlar: list[list[Any]], durumlar: list[str],
               dondur: str, listeler: dict[str, Any] | None = None) -> None:
    """Sutun genisligi, acilir listeler, durum renkleri ve dondurulmus bolme; degerler cevrilmeden yazilir."""
    k.sayfa(ad, basliklar, genislikler=[_GENISLIK.get(b, 13 if "Durum" in b else 11) for b in basliklar],
            listeler={**{d: DURUMLAR for d in durumlar}, **(listeler or {})}, durum_sutunu=durumlar,
            bos_satir=len(satirlar))
    tarihli = [i for i, b in enumerate(basliklar) if tarih_bicimi_sec(b)]
    k.degerleri_yaz(ad, [[_tarih(v) if i in tarihli else v for i, v in enumerate(s)] for s in satirlar])
    k.sayfa_al(ad)[0].freeze_panes = f"{dondur}{ILK_VERI}"


def _ana_sayfa(k: YSKayit, ad: str, gruplar: list[list[dict[str, Any]]], ek: str) -> list[str]:
    """Madde sayfasi: ortak madde tek satir. Doner: durum sutunlari."""
    stdler = list(dict.fromkeys(x["std"] for g in gruplar for x in g))
    tek = len(stdler) == 1
    nolar = ["Madde"] if tek else [f"{_kisa(s)} Maddesi" for s in stdler]
    durumlar = ["Durum"] if tek else [f"{_kisa(s)} Durumu" for s in stdler]
    basliklar = [*nolar, "Başlık", "Süreç", "Bizde Nasıl Uygulanıyor", "Uygulayan Doküman", "Sorumlu",
                 "Beklenen Kanıt", "Kanıt", "Kanıt Tarihi", *durumlar, "Açıklama"]
    satirlar = []
    for g in gruplar:
        std_of = {x["std"]: x for x in g}
        satirlar.append([
            *(std_of[s]["madde"] if s in std_of else "" for s in stdler),
            grup_adi(g, ek),
            _tekil(y for x in g for y in x["surec"]),
            _surecte_topla(y for x in g for y in x["nasil"]),
            _tekil(y for x in g for y in x["dokuman"]),
            _tekil(x["sorumlu"] for x in g),
            _tekil(x["beklenen_kanit" + ek] for x in g),
            _tekil(x["kanit"] for x in g),
            max((x["kanit_tarihi"] for x in g), default=""),
            *(k.c(std_of[s]["durum"]) if s in std_of else "" for s in stdler),
            _tekil(x["aciklama"] if tek or len(g) == 1 else x["aciklama"] and f"{_kisa(x['std'])}: {x['aciklama']}"
                   for x in g),
        ])
    _sayfa_yaz(k, ad, basliklar, satirlar, durumlar, get_column_letter(len(nolar) + 2))
    return durumlar


def _gerekce(k: YSKayit, x: dict[str, Any]) -> str:
    """Dahil etme gerekcesi: yazilan metin, yoksa risk numarasina dayanan cumle, yoksa doldurulacak."""
    if x["haric_gerekce"]:
        return ""
    if x["gerekce"]:
        return x["gerekce"]
    if x["risk_no"]:
        return k.c("{0} numaralı risk(ler)in işlenmesi kapsamında gereklidir.").format(x["risk_no"])
    return k.c("[DOLDURULACAK: ilgili işleme faaliyeti no ve/veya mevzuat dayanağı]" if x["std"] == "iso-27701"
               else "[DOLDURULACAK: ilgili risk no ve/veya yasal/sözleşmesel dayanak]")


def _ek_sayfasi(k: YSKayit, ad: str, std: str, satirlar: list[dict[str, Any]], bagli: dict[str, str] | None,
                ek: str, tarih: str) -> None:
    """Bir standardin Ek A (veya B) kontrolleri; Ek disindan secilenler sonda."""
    eh = ("E", "H") if not ek else ("Y", "N")
    numaralar = (["İlgili İşleme Faaliyeti No"] if std == "iso-27701" else []) + ["İlgili Risk No"]
    basliklar = ["Kontrol No", "Kontrol Grubu", "Kontrol Başlığı", "Uygulanabilir (E/H)", "Dahil Etme Gerekçesi",
                 *numaralar, *(["Bağlı 27001 Kontrolü"] if bagli is not None else []), "Bizde Nasıl Uygulanıyor",
                 "Uygulayan Doküman", "Sorumlu", "Beklenen Kanıt", "Kanıt", "Kanıt Tarihi", "Durum",
                 "Hariç Tutma Gerekçesi", "Son Gözden Geçirme"]
    degerler = []
    for x in satirlar:
        haric = bool(x["haric_gerekce"])
        deger = {
            "Kontrol No": x["madde"],
            "Kontrol Grubu": k.c("Ek A dışından") if x.get("ek_onlem")
            else tema_adi(std, x["madde"].rsplit(".", 1)[0], k.dil),
            "Kontrol Başlığı": x["ad" + ek], "Uygulanabilir (E/H)": eh[haric],
            "Dahil Etme Gerekçesi": _gerekce(k, x),
            "İlgili İşleme Faaliyeti No": x["faaliyet_no"], "İlgili Risk No": x["risk_no"],
            "Bağlı 27001 Kontrolü": (bagli or {}).get(x["madde"], ""),
            "Bizde Nasıl Uygulanıyor": "" if haric else _surecte_topla(x["nasil"]),
            "Uygulayan Doküman": "" if haric else "\n".join(x["dokuman"]),
            "Sorumlu": "" if haric else x["sorumlu"],
            "Beklenen Kanıt": "" if haric else x["beklenen_kanit" + ek],
            "Kanıt": x["kanit"], "Kanıt Tarihi": x["kanit_tarihi"], "Durum": k.c(x["durum"]),
            "Hariç Tutma Gerekçesi": x["haric_gerekce"], "Son Gözden Geçirme": tarih,
        }
        degerler.append([deger[b] for b in basliklar])
    _sayfa_yaz(k, ad, basliklar, degerler, ["Durum"], "D", {"Uygulanabilir (E/H)": list(eh)})


def _bagli_27001(matris: list[dict[str, Any]]) -> dict[str, str]:
    """{27701 A.3 kontrolu: ayni adli 27001 kontrolu}."""
    adlar = {x[a].lower(): x["madde"] for x in matris if x["std"] == "iso-27001" and x["madde"][0] == "A"
             for a in ("ad", "ad_en")}
    return {x["madde"]: _EK_27001_ESLEME.get(x["madde"]) or adlar.get(x["ad"].lower()) or adlar.get(x["ad_en"].lower(), "")
            for x in matris if x["std"] == "iso-27701" and x["madde"].startswith("A.3.")}


def _ozet(k: YSKayit, kaynaklar: list[tuple[str, str]]) -> None:
    """Sayfa ve durum bazinda formullu sayilar. kaynaklar: (sayfa adi, durum sutunu)."""
    basliklar = [ad if sutun == "Durum" else f"{sutun.split()[0]} {ad}" for ad, sutun in kaynaklar]
    harfler = [get_column_letter(i) for i in range(2, len(kaynaklar) + 2)]
    satirlar = []
    for r, durum in enumerate(DURUMLAR, ILK_VERI):
        formuller = []
        for ad, sutun in kaynaklar:
            ws, idx = k.sayfa_al(ad)
            h = get_column_letter(idx[sutun])
            formuller.append(f"=COUNTIF('{ws.title}'!${h}${ILK_VERI}:${h}$500,A{r})")
        satirlar.append([k.c(durum), *formuller, f"=SUM({harfler[0]}{r}:{harfler[-1]}{r})"])
    son = ILK_VERI + len(DURUMLAR) - 1
    satirlar.append([k.c("Toplam"), *(f"=SUM({h}{ILK_VERI}:{h}{son})"
                                      for h in [*harfler, get_column_letter(len(kaynaklar) + 2)])])
    k.sayfa("Özet", ["Durum", *basliklar, "Toplam"], genislikler=[24, *[18] * len(basliklar), 12],
            bos_satir=len(satirlar))
    k.degerleri_yaz("Özet", satirlar)


def uret(profil: dict[str, Any], matris: list[dict[str, Any]], yol: str,
         logo: str | None = None, **kimlik: Any) -> str:
    """YS-LS-03 dosyasini yazar. Icerik tamamen profilden ve sureclerden gelir.

    kimlik: YSKayit alanlari (tarih, revizyon, hazirlayan ...); kurulus ve kapsam verilmezse profilden.
    """
    dil, _ = ys_dil.profil_dili(profil)
    ek = "" if dil == "tr" else "_en"
    std_surum = _standartlar(profil)
    kapsam = (profil.get("kapsam") or {}).get("metin" + ek) or ""
    yilli = standart_yilli([{"kod": s, "surum": v} for s, v in std_surum.items()])
    alanlar = {"kurulus": (profil.get("firma") or {}).get("unvan", ""), "kapsam": kapsam,
               "palet": ys_kimlik.profil_paleti(profil), "profil": profil,
               **{a: b for a, b in kimlik.items() if b}}
    k = YSKayit(ad=belge_adi(std_surum), kod=KOD, dil=dil, logo=logo, standart=yilli,
                sistem=next(iter(_SISTEM.get(s, "") for s in std_surum), "") if len(std_surum) == 1 else "",
                ortak_standart=yilli if len(std_surum) > 1 else "", **alanlar)
    ortak, ayri, temalar = grupla(matris)
    ekli = any(s in hafiza.KONTROL_EKLI for s in std_surum)
    k.bilgi_sayfasi(
        aciklama="Standartların her maddesinin ve kontrolünün hangi süreç, doküman ve kanıtla karşılandığını; "
                 "Ek A kontrollerinden hangisinin neden uygulandığını veya hariç tutulduğunu gösterir "
                 "(madde 6.1.3 d ve madde karşılama). Ana maddeler hariç tutulamaz; ISO 9001'in 7.1 ve 8. "
                 "madde şartları gerekçeyle kapsam dışı kalabilir."
        if ekli else
        "Standartların her maddesinin hangi süreç, doküman ve kanıtla karşılandığını gösterir.",
        kullanim_notu="Planlandı: karşılayan süreç veya doküman belli, kanıt henüz yok. Kısmen: kanıt var ama eksik "
                      "veya tarihi gelmedi. Uygulanıyor: gerçekleşmiş kanıtın adı ve tarihi yazılı. Uygulanamaz: "
                      "gerekçesiyle hariç. Karşılıksız: karşılayan süreç ve doküman yok. Dosya süreç tanımlarından "
                      "ve proje profilinden üretilir, elle değiştirilmez; kontrol, risk veya kapsam değiştiğinde "
                      "kaynak güncellenip yeniden basılır.")
    kaynaklar: list[tuple[str, str]] = []
    if ortak:
        kaynaklar += [("Ana Maddeler", d) for d in _ana_sayfa(k, "Ana Maddeler", ortak, ek)]
    for std in dict.fromkeys(g[0]["std"] for g in ayri):
        ad = f"{_kisa(std)} Maddeleri"
        kaynaklar += [(ad, d) for d in _ana_sayfa(k, ad, [g for g in ayri if g[0]["std"] == std], ek)]
    ekler: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for x in (y for liste in temalar.values() for y in liste):
        harf = "A" if x.get("ek_onlem") else x["madde"][0]
        ekler.setdefault((x["std"], harf), []).append(x)
    bagli = _bagli_27001(matris) if "iso-27001" in std_surum else None
    for (std, harf), satirlar in ekler.items():
        ad = f"{_kisa(std)} Ek {harf}"
        satirlar.sort(key=lambda x: (bool(x.get("ek_onlem")), no_sirasi(x["madde"])))
        _ek_sayfasi(k, ad, std, satirlar, bagli if std == "iso-27701" else None, ek,
                    k.meta["tarih"])
        kaynaklar.append((ad, "Durum"))
    _ozet(k, kaynaklar)
    return k.kaydet(yol)


def beyan_uret(bilgi: dict[str, Any], yol: str, std: str, kayitlar: dict[str, dict[str, str]] | None = None,
               donustur: Callable[[str], str] | None = None) -> str:
    """kayitlar_*.soa bagdastiricisi: uretec bilgisi ve parametreleriyle YS-LS-03'u yazar.

    kayitlar: {kontrol no: madde_kaydi alanlari}; profildeki madde_kaydi'ni ezer. Profil yoksa tek
    standartli kucuk bir profil kurulur. Profildeki butun standartlar yazilir.
    """
    profil = copy.deepcopy(bilgi.get("profil") or {"firma": {"unvan": bilgi.get("kurulus", "")}})
    stdler = profil.setdefault("standartlar", [])
    hedef = next((x for x in stdler if x["kod"] == std), None)
    if hedef is None:
        hedef = {"kod": std}
        stdler.append(hedef)
    hedef.update({a: bilgi[a] for a in ("surum", "rol") if bilgi.get(a)})
    if not profil.get("surecler"):       # surec kaydi olmayan eski profilde taninmayan surum uretimi durdurmaz
        for x in stdler:
            veri = madde_verisi().get(x["kod"])
            if veri and x.get("surum") and str(x["surum"]).split("+")[0].strip() not in veri["surumler"]:
                print(f"UYARI: {x['kod']} '{x['surum']}' sürümünün madde listesi yok; {veri['varsayilan']} yazıldı",
                      file=sys.stderr)
                del x["surum"]
    nolar = [m["no"] for m in maddeler_yukle(std, hedef.get("surum"))]
    ekler = []
    for no, alanlar in (kayitlar or {}).items():
        tam = no if no in nolar else f"A.{no}"
        ekler.append({"madde": f"{std}:{tam}", **alanlar})
    profil["madde_kaydi"] = [*(profil.get("madde_kaydi") or []), *ekler]
    surecler = surec.surecleri_yukle(bilgi.get("proje_koku") or ".", profil) if profil.get("surecler") else []
    matris = matris_kur(profil, surecler)
    if not surecler:
        varsayilanlari_yaz(matris, profil, donustur)
    kimlik = {a: bilgi.get(a, "") for a in ("kurulus", "tarih", "revizyon", "gizlilik", "hazirlayan", "onaylayan",
                                            "sahip_rol", "saklama_suresi", "durum", "kapsam", "kontrol_eden")}
    gorunum = kayit_ek(bilgi)
    return uret(profil, matris, yol, gorunum["logo"], palet=gorunum["palet"], **kimlik)


class _ArgParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        print(f"HATA: {message}", file=sys.stderr)
        raise SystemExit(1)


def main(argv: list[str] | None = None) -> int:
    hafiza._utf8_konsol()
    ap = _ArgParser(description="YS-LS-03 dosyasını (Uygulanabilirlik Beyanı ve Madde Karşılama Listesi) "
                                "profilden ve süreçlerden üretir.")
    ap.add_argument("profil", help="proje_profili.json")
    ap.add_argument("--cikti", required=True, help="Dosyanın yazılacağı klasör")
    alanlar = ("tarih", "revizyon", "hazirlayan", "onaylayan")
    for alan in alanlar:
        ap.add_argument(f"--{alan}", default="")
    a = ap.parse_args(argv)
    try:
        profil = hafiza.profil_oku(a.profil)
        hatalar = hafiza.profil_dogrula(profil)
        if hatalar:
            raise ValueError("\n".join(hatalar))
        kok = hafiza.proje_koku(a.profil)
        surecler = surec.surecleri_yukle(kok, profil)
        matris = matris_kur(profil, surecler)
        if not surecler:
            varsayilanlari_yaz(matris, profil)
        logo = hafiza.uretec_ek_bilgi(profil, a.profil)["logo"]
        ad = dosya_adi(f"{KOD} {belge_adi(_standartlar(profil))}.xlsx", ys_dil.profil_dili(profil)[0])
        yol = uret(profil, matris, os.path.join(a.cikti, ad), logo,
                   **{x: getattr(a, x) for x in alanlar})
    except (OSError, ValueError) as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 2
    print(f"TAMAM: {len(matris)} madde ve kontrol, {len(karsiliksizlar(matris))} karşılıksız -> {yol}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
