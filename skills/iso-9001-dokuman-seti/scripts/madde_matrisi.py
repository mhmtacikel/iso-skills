#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
madde_matrisi.py — Madde Karsilama Matrisi (YS-LS-03).

Her standart maddesinin ve kontrolun hangi surec ve dokumanla karsilandigini
gosterir. Kaynaklar: maddeler.json (madde numaralari, kendi kisa basliklarimiz,
varsayilan dokumanlar), surec tanimlari ve proje profili:

    dokumanlar[].maddeler : ["iso-27001:5.1", ...]   varsayilan eslemeye ek maddeler
    madde_kaydi[]         : {"madde": "iso-27001:9.2", "sorumlu", "haric_gerekce",
                             "kanit", "kanit_tarihi": "YYYY-AA-GG", "eksik",
                             "beklenen_kanit": "firmanin gercekten tuttugu kaydin adi",
                             "yer": [{"kod": "YS-EK-01", "bolum": "6. Iletisim"}]}
    ek_onlemler[]         : Ek A disindan secilen onlemler (Diger-1, Diger-2 ...); bkz. hafiza.py

Ust madde alt maddeleri kapsar ("8.3" -> 8.3.1-8.3.6); bent ("8.5.1 f") maddesine sayilir.

Kullanim:
    python madde_matrisi.py <proje_profili.json> --cikti <klasor>

Cikis kodlari: 0 tamam, 1 kullanim hatasi, 2 uretim hatasi
"""
from __future__ import annotations

import argparse
import datetime
import functools
import json
import os
import re
import sys
from typing import Any

import hafiza
import surec
import ys_dil
import ys_kimlik
from ys_xlsx import YSKayit, dosya_adi

KOD, AD = "YS-LS-03", "Madde Karşılama Matrisi"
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
        return json.load(f)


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
    """Ek A disindan secilen onlemlerin matris satirlari; bildirge de ayni satirlari kullanir."""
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
                 "gerekce": k["gerekce"], "risk": k.get("risk", ""), "surec": [], "yerler": [(x, "") for x in kodlar],
                 "dokuman": [f"{x} {adlar[x]}".strip() for x in kodlar], "nasil": [], "kpi": [], "kanitlar": [], "kanit_kartlari": [],
                 "sorumlu": k["sorumlu"], "beklenen_kanit": k.get("beklenen_kanit", ""), "beklenen_kanit_en": k.get("beklenen_kanit", ""),
                 "kanit": k.get("kanit", ""), "kanit_tarihi": k.get("kanit_tarihi", ""), "aciklama": k.get("eksik", "")}
        satirlar.append({**satir, "durum": _durum(satir, k)})
    return satirlar


def bildirge_ekleri(bilgi: dict[str, Any], std: str) -> list[dict[str, Any]]:
    """Uygulanabilirlik Bildirgesinin sonuna yazilacak, Ek A disindan secilmis onlemler."""
    return [{**x, "dokuman": "\n".join(x["dokuman"]), "kanit": x["kanit"] or x["beklenen_kanit"]}
            for x in ek_onlemler(bilgi.get("profil")) if x["std"] == std]


def matris_kur(profil: dict[str, Any], surecler: list[dict[str, Any]],
               maddeler: dict[str, list[dict[str, Any]]] | None = None) -> list[dict[str, Any]]:
    """Projenin butun maddeleri icin satir listesi. Taninmayan atiflarin hepsini iceren ValueError verir."""
    std_surum = _standartlar(profil)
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
            }
            satir["durum"] = _durum(satir, kayit)
            matris.append(satir)
    return matris + ek_onlemler(profil)


def karsiliksizlar(matris: list[dict[str, Any]]) -> list[str]:
    """Sureci ve dokumani olmayan, gerekceyle haric de tutulmamis maddeler."""
    return [f"{x['standart']} {x['madde']} {x['ad']}: karşılayan süreç veya doküman yok"
            for x in matris if x["durum"] == "Karşılıksız"]


def haricler(profil: dict[str, Any] | None, std: str) -> dict[str, str]:
    """{kontrol no: haric tutma gerekcesi}: Uygulanabilirlik Bildirgesi ayni kayittan beslenir."""
    kayitlar = [(k["madde"].split(":", 1)[1], k["haric_gerekce"]) for k in (profil or {}).get("madde_kaydi") or []
                if k["madde"].startswith(std + ":") and k.get("haric_gerekce")]
    if not kayitlar:
        return {}
    nolar = [m["no"] for m in maddeler_yukle(std, _standartlar(profil).get(std))]
    return {n: gerekce for atif, gerekce in sorted(kayitlar, key=lambda x: x[0].count("."))
            for n in _eslesen(atif, nolar) if n[0] in "AB"}


def bildirge_bilgisi(bilgi: dict[str, Any], std: str) -> dict[str, dict[str, str]]:
    """{kontrol no: {dokuman, sorumlu, durum, kanit, beklenen}}: Uygulanabilirlik Bildirgesi matrisle ayni kayittan
    beslenir. Surec kaydi veya bu standardi olmayan projede bos doner (uretecin kendi onerileri kalir)."""
    profil = bilgi.get("profil") or {}
    if not profil.get("surecler") or std not in _standartlar(profil):
        return {}
    matris = matris_kur(profil, surec.surecleri_yukle(bilgi.get("proje_koku") or ".", profil))
    kayitli = {k["madde"]: k.get("beklenen_kanit", "") for k in profil.get("madde_kaydi") or []}
    return {x["madde"]: {"dokuman": "\n".join(x["dokuman"]), "sorumlu": x["sorumlu"],
                         "durum": "Uygulanmıyor" if x["durum"] == "Karşılıksız" else x["durum"], "kanit": x["kanit"],
                         "beklenen": kayitli.get(f"{std}:{x['madde']}", "")}
            for x in matris if x["std"] == std and x["madde"][0] in "AB"}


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


def uret(profil: dict[str, Any], matris: list[dict[str, Any]], yol: str,
         logo: str | None = None, **kimlik: str) -> str:
    """YS-LS-03 dosyasini yazar. Icerik tamamen profilden ve sureclerden gelir."""
    dil, _ = ys_dil.profil_dili(profil)
    ek = "" if dil == "tr" else "_en"
    k = YSKayit(kurulus=(profil.get("firma") or {}).get("unvan", ""), ad=AD, kod=KOD, dil=dil, logo=logo,
                palet=ys_kimlik.profil_paleti(profil),
                standart=", ".join(dict.fromkeys(x["standart"] for x in matris)), **kimlik)
    k.bilgi_sayfasi(
        aciklama="Standartların her maddesinin ve kontrolünün hangi süreç, doküman ve kanıtla "
                 "karşılandığını gösterir.",
        kullanim_notu="Dosya süreç tanımlarından ve proje profilinden üretilir; elle değiştirilmez. "
                      "Uygulanıyor durumu, gerçekleşmiş kanıtın adını ve tarihini gerektirir.")
    k.sayfa("Matris",
            ["Standart", "Madde / Kontrol", "Başlık", "Süreç", "Doküman ve bölüm", "Sorumlu", "Beklenen kanıt",
             "Kanıt", "Kanıt tarihi", "Durum", "Açıklama"],
            genislikler=[20, 11, 34, 28, 42, 24, 38, 28, 12, 13, 32],
            listeler={"Durum": DURUMLAR}, durum_sutunu="Durum", bos_satir=len(matris))
    k.degerleri_yaz("Matris", [
        [x["standart"], x["madde"], x["ad" + ek], "\n".join(x["surec"]), "\n".join(x["dokuman"]), x["sorumlu"],
         x["beklenen_kanit" + ek], x["kanit"], x["kanit_tarihi"], k.c(x["durum"]), x["aciklama"]] for x in matris])
    k.ozet_sayfasi("Özet", "Matris", "Durum", list(DURUMLAR))
    return k.kaydet(yol)


class _ArgParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        print(f"HATA: {message}", file=sys.stderr)
        raise SystemExit(1)


def main(argv: list[str] | None = None) -> int:
    hafiza._utf8_konsol()
    ap = _ArgParser(description="Madde Karşılama Matrisi dosyasını profilden ve süreçlerden üretir.")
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
        matris = matris_kur(profil, surec.surecleri_yukle(kok, profil))
        logo = hafiza.profil_yolu_coz((profil.get("kurumsal_kimlik") or {}).get("logo"), kok)
        yol = uret(profil, matris, os.path.join(a.cikti, dosya_adi(f"{KOD} {AD}.xlsx", ys_dil.profil_dili(profil)[0])),
                   logo, **{x: getattr(a, x) for x in alanlar if getattr(a, x)})
    except (OSError, ValueError) as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 2
    print(f"TAMAM: {len(matris)} madde ve kontrol, {len(karsiliksizlar(matris))} karşılıksız -> {yol}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
