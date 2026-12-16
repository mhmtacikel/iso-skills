#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tutarlilik_tarama.py — Uretilen dokuman setinin teslim oncesi tutarlilik taramasi (v3).

Neden var: denetci iki dokumani yan yana koydugunda farkli rol adi, farkli
siklik, "BILGI" gibi bozuk buyuk harf, eski surum atfi, etiketsiz gecmis
kayit, kirik Excel formulu veya var olmayan bir koda atif gorur ve "yasamayan
sistem" bulgusu yazar. Bu betik teslim kapisi K-4'un deterministik denetimidir.

Kullanim:
    python tutarlilik_tarama.py <set_klasoru> [--sozluk terimler.json] \\
        [--profil proje_profili.json] [--md rapor.md] [--json rapor.json]

--sozluk (istege bagli) JSON:
    {"unvan": "ACME Bilisim A.S.",
     "unvan_varyantlari": ["ACME A.S.", "Acme Bilisim"],
     "roller": {"Bilgi İşlem Şefi": "BT Müdürü"},        # yanlis -> dogru
     "yayin_tarihi": "2026-11-04",
     "kapsam_metni": "...",
     "terimler": ["Genel Müdür", "AWS Frankfurt"]}

--profil verilince sozluk hafiza.sozluk_uret(profil) ile uretilir ve
--sozluk ile birlestirilir (--sozluk alanlari ustundur).

Cikis kodlari:
    0  bloker yok (uyari veya bosluk olabilir)
    2  en az bir bloker var (teslim reddi)
    1  kullanim veya girdi hatasi
"""
from __future__ import annotations

import argparse
import datetime
import html
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict
from typing import Any

_BU_KLASOR = os.path.dirname(os.path.abspath(__file__))
if _BU_KLASOR not in sys.path:
    sys.path.insert(0, _BU_KLASOR)

import hafiza  # noqa: E402

KOD_RE = hafiza.DOKUMAN_KOD_METIN_RE
K1_HATALI = ["YÖNETIM", "BILGI", "POLITIKA", "ILGILI", "SISTEM", "TETKIK", "DEĞIŞIKLIK",
             "GÜVENLIĞI", "ERIŞIM", "EĞITIM", "KIMLIK", "IHLAL", "TEKNIK", "KRITIK",
             "HIZMET", "IŞ ", "GIZLILIK", "SÜREKLILIK", "IZLEME", "IYILEŞTIRME"]
KLISELER = ["kapsamlı bir şekilde", "titizlikle", "önemli ölçüde", "sağlam bir temel",
            "detaylı bir analiz sonucunda", "genel olarak değerlendirildiğinde",
            "ayrıca belirtmek gerekir ki", "büyük önem", "en üst düzeyde",
            "son derece", "etkin ve verimli bir şekilde"]
OLCULEMEZ = ["düzenli olarak", "gerektiğinde", "en kısa sürede", "periyodik olarak",
             "yeterli düzeyde", "zamanında", "uygun aralıklarla", "makul sürede"]
KISALTMALAR = ["SoA", "DPIA", "PII", "BIA", "SLA", "OLA", "CMDB", "RTO", "RPO", "MTPD",
               "AIMS", "DLP", "SIEM", "CCTV", "IVR", "MFA", "SOC", "ISMS", "BCMS", "SMS",
               "PIMS", "OFI", "KPI"]
ETIKETLER = ["[DOLDURULACAK", "[ÖRNEK", "ÖRNEK —", "[DOĞRULANACAK"]
TARIH_RE = re.compile(r"\b(20\d{2}-\d{2}-\d{2}|\d{2}\.\d{2}\.20\d{2})\b")

# v3 kurallari
ESKI_SURUM_KALIPLARI = (
    ("27001:2013", re.compile(r"27001:2013")),
    ("OHSAS 18001", re.compile(r"\bOHSAS\s+18001\b", re.IGNORECASE)),
    ("9001:2008", re.compile(r"9001:2008")),
    ("14001:2004", re.compile(r"14001\s*:\s*2004")),
    ("10002:2014", re.compile(r"10002\s*:\s*(?:2004|2014)")),
    ("10001:2007", re.compile(r"10001\s*:\s*2007")),
)
ESKI_EK_A_RE = re.compile(r"\bA\.1[0-8]\.\d(?:\.\d+)*")
ESKI_27701_RE = re.compile(r"27701:2019")

GECMIS_KAYIT_SAYFALARI = (
    "döf", "dof", "tetkik", "ygg", "olay", "eğitim katılım", "egitim katilim", "tatbikat",
)
_ISO_TARIH_RE = re.compile(r"\b((?:19|20)\d{2})-(\d{2})-(\d{2})\b")
_TR_TARIH_RE = re.compile(r"\b(\d{2})\.(\d{2})\.((?:19|20)\d{2})\b")

_FORMUL_STR_RE = re.compile(r'"(?:""|[^"])*"')
_TIRNAKLI_SAYFA_RE = re.compile(r"'((?:''|[^'])+)'!")
_HATA_SABIT_RE = re.compile(r"#[A-Z0-9/]+!", re.IGNORECASE)
_TIRNAKSIZ_SAYFA_RE = re.compile(r"(?<![A-Za-zÇĞİÖŞÜçğıöşü0-9_.'#])([A-Za-zÇĞİÖŞÜçğıöşü0-9_.]+)!")

ATLANACAK_KLASORLER = frozenset({".git", ".claude", ".agents", "__pycache__"})

TCKN_RE = re.compile(r"(?<!\d)(\d{11})(?!\d)")
IBAN_RE = re.compile(r"(?<![A-Za-z0-9])(TR\d{2}\s?(?:\d{4}\s?){5}\d{2})(?!\d)")
GSM_RE = re.compile(r"(?<!\d)(05\d{2}\s?\d{3}\s?\d{2}\s?\d{2})(?!\d)")

EK_DOSYA_RE = re.compile(
    rf"^(?:YS|{hafiza.SISTEM_ONEK_DESENI})-EK-\d{{2,3}}(?:-\d{{2}})?(?![0-9A-Za-zÇĞİÖŞÜçğıöşü_-])"
)
_YOL_GOSTERICI_KOD_RE = re.compile(
    rf"^(?:YS|{hafiza.SISTEM_ONEK_DESENI})-[A-ZÇĞİÖŞÜ]{{2,3}}-\d{{2,3}}(?:-\d{{2}})?(?![0-9A-Za-zÇĞİÖŞÜçğıöşü_-])"
)


def _tr_lower(metin: str) -> str:
    """Turkce I/i/İ/ı donusumunu dogru yapan kucuk harf cevirici."""
    return metin.replace("I\u0307", "i").replace("İ", "i").replace("I", "ı").lower()


def _bosluk_normalize(metin: str) -> str:
    return re.sub(r"\s+", " ", metin).strip()


def tckn_gecerli_mi(deger: str) -> bool:
    """11 haneli TCKN kontrol hanelerini dogrular."""
    if len(deger) != 11 or not deger.isdigit() or deger[0] == "0":
        return False
    h = [int(c) for c in deger]
    tek = h[0] + h[2] + h[4] + h[6] + h[8]
    cift = h[1] + h[3] + h[5] + h[7]
    onuncu = (tek * 7 - cift) % 10
    onbirinci = sum(h[:10]) % 10
    return h[9] == onuncu and h[10] == onbirinci


def profilden_sozluk(profil: dict[str, Any]) -> dict[str, Any]:
    """Profil sozlugunu uretir ve 27701:2019 istisnasi icin standart bilgisini ekler."""
    sozluk = hafiza.sozluk_uret(profil)
    standartlar = profil.get("standartlar")
    if isinstance(standartlar, list):
        sozluk["standartlar"] = standartlar
    return sozluk


def _surum_27701_2019_secili_mi(sozluk: dict[str, Any]) -> bool:
    standartlar = sozluk.get("standartlar")
    if isinstance(standartlar, list):
        for st in standartlar:
            if isinstance(st, dict):
                kod = str(st.get("kod", ""))
                surum = str(st.get("surum", ""))
                if "27701" in kod and "2019" in surum:
                    return True
                if "27701:2019" in kod:
                    return True
            elif isinstance(st, str) and "27701" in st and "2019" in st:
                return True
    for anahtar in ("27701_surum", "iso_27701_surum"):
        if str(sozluk.get(anahtar, "")).strip() == "2019":
            return True
    return False


def _standart_secili_mi(sozluk: dict[str, Any], kod_parcasi: str) -> bool:
    """Profilin standartlar[].kod listesinde kod_parcasi (or. '42001') geciyor mu?"""
    standartlar = sozluk.get("standartlar")
    if not isinstance(standartlar, list):
        return False
    for st in standartlar:
        if isinstance(st, dict):
            if kod_parcasi in str(st.get("kod", "")):
                return True
        elif isinstance(st, str) and kod_parcasi in st:
            return True
    return False


def _metin_listesi(deger: Any) -> list[str]:
    """Liste degilse bos, liste ise yalniz bos olmayan str ogeleri dondurur."""
    if not isinstance(deger, list):
        return []
    return [x for x in deger if isinstance(x, str) and x]


def _metinden_tarihler(metin: str) -> list[datetime.date]:
    sonuc: list[datetime.date] = []
    for y, a, g in _ISO_TARIH_RE.findall(metin):
        try:
            sonuc.append(datetime.date(int(y), int(a), int(g)))
        except ValueError:
            pass
    for g, a, y in _TR_TARIH_RE.findall(metin):
        try:
            sonuc.append(datetime.date(int(y), int(a), int(g)))
        except ValueError:
            pass
    return sonuc


def _hucreden_tarihler(deger: Any) -> list[datetime.date]:
    if isinstance(deger, datetime.datetime):
        return [deger.date()]
    if isinstance(deger, datetime.date):
        return [deger]
    if isinstance(deger, str):
        s = deger.strip()
        if not s or s.startswith("="):
            return []
        return _metinden_tarihler(s)
    return []


def _referans_tarih(sozluk: dict[str, Any]) -> datetime.date:
    ham = sozluk.get("yayin_tarihi")
    if isinstance(ham, datetime.datetime):
        return ham.date()
    if isinstance(ham, datetime.date):
        return ham
    if isinstance(ham, str) and ham.strip():
        bulunan = _metinden_tarihler(ham.strip())
        if bulunan:
            return bulunan[0]
    return datetime.date.today()


def _sayfa_var_mi(ad: str, sayfa_adlari_kucuk: set[str]) -> bool:
    k = _tr_lower(ad)
    if k in sayfa_adlari_kucuk:
        return True
    if ":" in ad:
        parcalar = ad.split(":", 1)
        if all(_tr_lower(p) in sayfa_adlari_kucuk for p in parcalar):
            return True
    return False


def _formul_hatalari(formul: str, sayfa_adlari_kucuk: set[str]) -> list[str]:
    hatalar: list[str] = []
    temiz = _FORMUL_STR_RE.sub("", formul)
    if "#REF!" in temiz.upper():
        hatalar.append("#REF!")

    bulunan: list[str] = []

    def _tirnakli_al(m: re.Match[str]) -> str:
        bulunan.append(m.group(1).replace("''", "'"))
        return " "

    kalan = _TIRNAKLI_SAYFA_RE.sub(_tirnakli_al, temiz)
    kalan = _HATA_SABIT_RE.sub(" ", kalan)
    for m in _TIRNAKSIZ_SAYFA_RE.finditer(kalan):
        bulunan.append(m.group(1))

    gorulen: set[str] = set()
    for ad in bulunan:
        if ad not in gorulen and not _sayfa_var_mi(ad, sayfa_adlari_kucuk):
            gorulen.add(ad)
            hatalar.append(f"var olmayan sayfa '{ad}'")
    return hatalar


def _ek_veya_soa_mi(rel: str) -> bool:
    dosya = os.path.basename(rel)
    kok_ad, uzanti = os.path.splitext(dosya)
    if EK_DOSYA_RE.match(kok_ad):
        return True
    if uzanti.lower() in (".xlsx", ".xlsm"):
        ad_kucuk = _tr_lower(dosya)
        if "uygulanabilirlik" in ad_kucuk or "soa" in ad_kucuk:
            return True
    return False


def docx_metin(yol: str) -> str:
    with zipfile.ZipFile(yol) as z:
        adlar = z.namelist()
        if "word/document.xml" not in adlar:
            raise ValueError("word/document.xml bulunamadı")
        parcalar = [n for n in adlar
                    if n.startswith("word/") and n.endswith(".xml")
                    and any(k in n for k in ("document", "header", "footer"))]
        xml_parcalari: list[str] = []
        for n in parcalar:
            ham = z.read(n)
            ET.fromstring(ham)  # bozuk/kesik XML'i yakala
            xml_parcalari.append(ham.decode("utf-8", "ignore"))
        xml = " ".join(xml_parcalari)
    xml = re.sub(r"</w:p>|<w:br[^>]*/?>", "\n", xml)
    xml = re.sub(r"<w:tab[^>]*/?>", " ", xml)
    return html.unescape(re.sub(r"<[^>]+>", "", xml))


def docx_bolumler(yol: str) -> list[tuple[str, str]]:
    """Docx'teki Heading 1 basliklarini ve aralarindaki (paragraf + tablo) metni dondurur."""
    from docx import Document

    doc = Document(yol)
    p_harita = {p._p: p for p in doc.paragraphs}
    t_harita = {t._tbl: t for t in doc.tables}

    bolumler: list[tuple[str, list[str]]] = []
    aktif_baslik: str | None = None
    aktif_metin: list[str] = []

    for cocuk in doc.element.body:
        if cocuk in p_harita:
            p = p_harita[cocuk]
            stil = p.style.name if p.style is not None else ""
            if stil == "Heading 1":
                if aktif_baslik is not None:
                    bolumler.append((aktif_baslik, aktif_metin))
                baslik = p.text.strip()
                if baslik:
                    aktif_baslik = baslik
                    aktif_metin = []
                else:
                    aktif_baslik = None
                    aktif_metin = []
                continue
            if stil == "YS Sabit Baslik":
                # Onay blogu vb. sabit basliklar onceki Heading 1 bolumune tasmasin
                if aktif_baslik is not None:
                    bolumler.append((aktif_baslik, aktif_metin))
                    aktif_baslik = None
                    aktif_metin = []
                continue
            if aktif_baslik is not None and p.text:
                aktif_metin.append(p.text)
        elif cocuk in t_harita:
            if aktif_baslik is not None:
                t = t_harita[cocuk]
                for row in t.rows:
                    for cell in row.cells:
                        if cell.text:
                            aktif_metin.append(cell.text)

    if aktif_baslik is not None:
        bolumler.append((aktif_baslik, aktif_metin))
    return [(baslik, "\n".join(parcalar)) for baslik, parcalar in bolumler]


def xlsx_metin(yol: str) -> str:
    from openpyxl import load_workbook

    wb = load_workbook(yol, read_only=True, data_only=True)
    try:
        satirlar = []
        for ws in wb.worksheets:
            for row in ws.iter_rows(values_only=True):
                satirlar.append(" | ".join(str(c) for c in row if c is not None))
        return "\n".join(satirlar)
    finally:
        wb.close()


def _xlsx_tara(yol: str, rel: str, referans: datetime.date, bloker: dict[str, list[str]]) -> None:
    """Bloker 12 (etiketsiz gecmis kayit) ve Bloker 13 (Excel formul hatasi) kontrolleri."""
    from openpyxl import load_workbook
    from openpyxl.utils import get_column_letter

    wb = load_workbook(yol, read_only=True, data_only=False)
    try:
        sayfa_adlari_kucuk = {_tr_lower(ad) for ad in wb.sheetnames}
        for ws in wb.worksheets:
            sayfa_kucuk = _tr_lower(ws.title)
            gecmis_kontrol = any(k in sayfa_kucuk for k in GECMIS_KAYIT_SAYFALARI)
            baslik_goruldu = False

            for ri, row in enumerate(ws.iter_rows(values_only=True), start=1):
                # 13: Excel formul hatalari (tum sayfalarda, tum hucrelerde)
                for ci, hucre in enumerate(row, start=1):
                    # ArrayFormula / dinamik dizi formulleri: metin .text icinde
                    if not isinstance(hucre, str) and isinstance(getattr(hucre, "text", None), str):
                        hucre = hucre.text
                    if isinstance(hucre, str):
                        s = hucre.strip()
                        if s.startswith("="):
                            hatalar = _formul_hatalari(s, sayfa_adlari_kucuk)
                            if hatalar:
                                ref = f"{get_column_letter(ci)}{ri}"
                                bloker["13 Excel formul hatasi"].append(
                                    f"{rel} [{ws.title} {ref}]: {', '.join(hatalar)}"
                                )
                        elif s.upper() == "#REF!":
                            ref = f"{get_column_letter(ci)}{ri}"
                            bloker["13 Excel formul hatasi"].append(
                                f"{rel} [{ws.title} {ref}]: #REF!"
                            )

                # 12: Etiketsiz gecmis kayit
                if not gecmis_kontrol:
                    continue
                dolu = [c for c in row if c is not None and str(c).strip() != ""]
                if not dolu:
                    continue
                if not baslik_goruldu:
                    baslik_goruldu = True
                    continue

                satir_metni = " ".join(str(c) for c in dolu)
                if "örnek" in _tr_lower(satir_metni):
                    continue

                for hucre in dolu:
                    tarihler = _hucreden_tarihler(hucre)
                    gecmis = [t for t in tarihler if t < referans]
                    if gecmis:
                        bloker["12 Etiketsiz gecmis kayit"].append(
                            f"{rel} [{ws.title} satır {ri}]: yayın tarihinden "
                            f"({referans.isoformat()}) önce tarih ({gecmis[0].isoformat()}) "
                            f"ve 'ÖRNEK' etiketi yok"
                        )
                        break
    finally:
        wb.close()


def _dosyalari_oku_detayli(kok: str) -> tuple[dict[str, str], dict[str, str]]:
    metinler: dict[str, str] = {}
    hatalar: dict[str, str] = {}
    for d, dirs, dosyalar in os.walk(kok):
        # Klasor ADI uzerinden ele (kok yolunun ust dizinleri etkilemesin)
        dirs[:] = sorted(alt for alt in dirs
                         if "_to_delete" not in alt and alt not in ATLANACAK_KLASORLER)
        for f in sorted(dosyalar):
            if f.startswith(("~$", ".")):
                continue
            yol = os.path.join(d, f)
            rel = os.path.relpath(yol, kok)
            try:
                if f.lower().endswith(".docx"):
                    metinler[rel] = docx_metin(yol)
                elif f.lower().endswith((".xlsx", ".xlsm")):
                    metinler[rel] = xlsx_metin(yol)
            except Exception as e:  # bozuk dosya blokerdir
                metinler[rel] = ""
                hatalar[rel] = str(e) or type(e).__name__
                print(f"UYARI: {rel} okunamadi: {e}", file=sys.stderr)
    return metinler, hatalar


def dosyalari_oku(kok: str) -> dict[str, str]:
    metinler, _ = _dosyalari_oku_detayli(kok)
    return metinler


def tara(kok: str, sozluk: dict[str, Any] | None = None) -> dict[str, Any]:
    sozluk = sozluk if isinstance(sozluk, dict) else {}
    metinler, okuma_hatalari = _dosyalari_oku_detayli(kok)
    bloker: dict[str, list[str]] = defaultdict(list)
    uyari: dict[str, list[str]] = defaultdict(list)
    sayim: dict[str, dict[str, int]] = {}

    for rel, hata in sorted(okuma_hatalari.items()):
        bloker["18 Okunamayan dosya"].append(f"{rel}: dosya okunamadi ({hata})")

    dosya_kodlari: set[str] = set()
    yol_gostericiler: list[str] = []
    for rel, metin in metinler.items():
        ad = os.path.splitext(os.path.basename(rel))[0]
        m = KOD_RE.match(ad)
        if m:
            dosya_kodlari.add(m.group(1))
        elif "Yol Gösterici" in metin or "YOL GÖSTERİCİ" in metin:
            yol_gostericiler.append(ad)

    izinli_27701_2019 = _surum_27701_2019_secili_mi(sozluk)
    izinli_a10 = _standart_secili_mi(sozluk, "42001")  # ISO 42001 Ek A'da A.10.x mesru
    unvan_varyantlari = _metin_listesi(sozluk.get("unvan_varyantlari"))
    hedef_unvan = sozluk.get("unvan") if isinstance(sozluk.get("unvan"), str) else "?"
    referans_tarih = _referans_tarih(sozluk)
    kapsam_ham = sozluk.get("kapsam_metni")
    kapsam_norm = _bosluk_normalize(kapsam_ham) if isinstance(kapsam_ham, str) else ""
    terimler_ham = sozluk.get("terimler")
    terimler_kucuk = [
        _tr_lower(t.strip())
        for t in (terimler_ham if isinstance(terimler_ham, list) else [])
        if isinstance(t, str) and t.strip()
    ]
    roller_sozluk = {
        k: v for k, v in (sozluk.get("roller") if isinstance(sozluk.get("roller"), dict) else {}).items()
        if isinstance(k, str) and k
    }

    tarihler: Counter[str] = Counter()
    for rel, metin in metinler.items():
        if rel in okuma_hatalari:
            continue
        tam_yol = os.path.join(kok, rel)
        kucuk = _tr_lower(metin)

        # 1 unvan varyantlari (bloker)
        for v in unvan_varyantlari:
            if v in metin:
                bloker["1 Unvan varyanti"].append(f"{rel}: '{v}' -> '{hedef_unvan}'")

        # 2 rol adlari (uyari)
        for yanlis, dogru in roller_sozluk.items():
            if yanlis and yanlis in metin:
                uyari["2 Sozluk disi rol"].append(f"{rel}: '{yanlis}' -> '{dogru}'")

        # 3 klisheler (uyari) / 4 olculemez (bloker)
        for k in KLISELER:
            if k in kucuk:
                uyari["3 Yasakli klishe"].append(f"{rel}: '{k}'")
        for k in OLCULEMEZ:
            if k in kucuk:
                bloker["4 Olculemez ifade"].append(f"{rel}: '{k}' (sayi/siklik ver)")

        # 5 K1 hatali buyuk harf (bloker)
        for k in K1_HATALI:
            if re.search(r"(?<![A-ZÇĞİÖŞÜa-zçğıöşü])" + re.escape(k), metin):
                bloker["5 Hatali buyuk harf (K1)"].append(f"{rel}: '{k.strip()}'")

        # 6 kirik kod atiflari (bloker)
        for kod in sorted(set(KOD_RE.findall(metin))):
            if dosya_kodlari and kod not in dosya_kodlari and not rel.startswith(kod):
                bloker["6 Kirik dokuman kodu atfi"].append(f"{rel}: {kod} sette yok")

        # 7 yol gosterici kodlu (K2, bloker)
        if any(p.startswith("07") for p in rel.split(os.sep)) and _YOL_GOSTERICI_KOD_RE.match(os.path.basename(rel)):
            bloker["7 Yol gosterici kodlu (K2)"].append(f"{rel}: denetim hazirlik dosyasi kodsuz olmali")

        # 8 etiket sayimi (bosluk)
        sayim[rel] = {e.strip("[ —"): metin.count(e) for e in ETIKETLER if metin.count(e)}

        # 9 tarih toplama (uyari — dongu sonunda kontrol)
        for t in TARIH_RE.findall(metin):
            tarihler[t] += 1

        # 10 kisaltmalar (K3, uyari — Tanimlar tablosundaki parantez ici kullanim haric)
        for k in KISALTMALAR:
            for _ in re.finditer(r"(?<![\w(])" + re.escape(k) + r"(?![\w)])", metin):
                uyari["10 Kalan Ingilizce kisaltma (K3)"].append(f"{rel}: '{k}'")
                break

        # 11 eski surum / mulga atif (bloker)
        for etiket, kalip in ESKI_SURUM_KALIPLARI:
            if kalip.search(metin):
                bloker["11 Eski surum/mulga atif"].append(f"{rel}: '{etiket}'")
        for ek_a in sorted(set(ESKI_EK_A_RE.findall(metin))):
            if izinli_a10 and ek_a.startswith("A.10."):
                continue
            bloker["11 Eski surum/mulga atif"].append(f"{rel}: '{ek_a}'")
        if not izinli_27701_2019 and ESKI_27701_RE.search(metin):
            bloker["11 Eski surum/mulga atif"].append(f"{rel}: '27701:2019'")

        # 12 etiketsiz gecmis kayit & 13 Excel formul hatasi (bloker)
        if rel.lower().endswith((".xlsx", ".xlsm")):
            try:
                _xlsx_tara(tam_yol, rel, referans_tarih, bloker)
            except Exception as e:
                hata = str(e) or type(e).__name__
                bloker["18 Okunamayan dosya"].append(f"{rel}: Excel taramasi basarisiz ({hata})")
                print(f"UYARI: {rel} Excel taramasi atlandi: {e}", file=sys.stderr)

        # 14 teyitsiz OSINT (bloker)
        teyit_adet = kucuk.count("[teyit gerekli")
        if teyit_adet:
            bloker["14 Teyitsiz OSINT"].append(
                f"{rel}: '[TEYİT GEREKLİ' etiketi kapatilmamis ({teyit_adet} adet)"
            )

        # 15 kisisel veri kalibi (bloker): IBAN, TCKN, GSM
        for iban in sorted(set(IBAN_RE.findall(metin))):
            temiz_iban = re.sub(r"\s+", "", iban)
            bloker["15 Kisisel veri kalibi"].append(
                f"{rel}: IBAN kalibi ({temiz_iban[:4]}...{temiz_iban[-4:]})"
            )
        metin_ibansiz = IBAN_RE.sub(" ", metin)
        for aday in sorted(set(TCKN_RE.findall(metin_ibansiz))):
            if tckn_gecerli_mi(aday):
                bloker["15 Kisisel veri kalibi"].append(
                    f"{rel}: TCKN kalibi ({aday[:3]}******{aday[-2:]})"
                )
        for gsm in sorted(set(GSM_RE.findall(metin_ibansiz))):
            temiz_gsm = re.sub(r"\s+", "", gsm)
            bloker["15 Kisisel veri kalibi"].append(
                f"{rel}: GSM kalibi ({temiz_gsm[:4]}...{temiz_gsm[-2:]})"
            )

        # 16 kapsam metni sapmasi (bloker)
        if kapsam_norm and _ek_veya_soa_mi(rel):
            if kapsam_norm not in _bosluk_normalize(metin):
                bloker["16 Kapsam metni sapmasi"].append(
                    f"{rel}: profildeki kapsam metni birebir gecmiyor"
                )

        # 17 jenerik bolum (uyari — yalniz docx, terimler bos degilse)
        if terimler_kucuk and rel.lower().endswith(".docx"):
            try:
                for baslik, bolum_metni in docx_bolumler(tam_yol):
                    bolum_kucuk = _tr_lower(bolum_metni)
                    if not any(t in bolum_kucuk for t in terimler_kucuk):
                        uyari["17 Jenerik bolum"].append(
                            f"{rel} [{baslik}]: profil terimlerinden hicbiri gecmiyor"
                        )
            except Exception as e:
                hata = str(e) or type(e).__name__
                bloker["18 Okunamayan dosya"].append(f"{rel}: bolum taramasi basarisiz ({hata})")
                print(f"UYARI: {rel} bolum taramasi atlandi: {e}", file=sys.stderr)

    # 9 yayin tarihi tutarliligi (uyari)
    beklenen = sozluk.get("yayin_tarihi")
    if isinstance(beklenen, datetime.date):  # datetime.datetime de date alt sinifidir
        beklenen = beklenen.isoformat()[:10]
    elif not isinstance(beklenen, str):
        beklenen = None
    if beklenen and tarihler:
        digerleri = {t: n for t, n in tarihler.items() if t != beklenen}
        if digerleri:
            uyari["9 Yayin tarihi farkli"].append(
                f"beklenen {beklenen}; ayrica gecen: "
                + ", ".join(f"{t} (x{n})" for t, n in digerleri.items())
            )

    return {
        "dosya_sayisi": len(metinler),
        "kodlu": len(dosya_kodlari),
        "yol_gosterici": len(yol_gostericiler),
        "bloker": dict(bloker),
        "uyari": dict(uyari),
        "bosluk": {k: v for k, v in sayim.items() if v},
    }


def _kategori_sira(baslik: str) -> int:
    try:
        return int(baslik.split()[0])
    except (ValueError, IndexError):
        return 999


def markdown(sonuc: dict[str, Any]) -> str:
    bloker = sonuc.get("bloker", {})
    uyari = sonuc.get("uyari", {})
    bosluk = sonuc.get("bosluk", {})
    bloker_n = sum(len(v) for v in bloker.values())
    uyari_n = sum(len(v) for v in uyari.values())

    s = [
        "## Tutarlılık taraması (v3)\n",
        (f"Taranan dosya: {sonuc['dosya_sayisi']} "
         f"(kodlu {sonuc['kodlu']}, yol gösterici {sonuc['yol_gosterici']}) | "
         f"Bloker: {bloker_n}, Uyarı: {uyari_n}\n"),
    ]
    if not bloker and not uyari:
        s.append("Bulgu yok.\n")
    if bloker:
        s.append("\n## Blokerler (teslim engeli)\n")
        for baslik in sorted(bloker, key=_kategori_sira):
            satirlar = bloker[baslik]
            s.append(f"\n### {baslik} — {len(satirlar)}\n")
            s += [f"- {x}" for x in satirlar[:200]]
    if uyari:
        s.append("\n## Uyarılar\n")
        for baslik in sorted(uyari, key=_kategori_sira):
            satirlar = uyari[baslik]
            s.append(f"\n### {baslik} — {len(satirlar)}\n")
            s += [f"- {x}" for x in satirlar[:200]]
    if bosluk:
        s.append("\n### 8 Etiket sayımı (kapatılması gereken boşluklar)\n")
        s.append("| Dosya | Etiketler |\n|---|---|")
        for rel, d in sorted(bosluk.items()):
            s.append(f"| {rel} | " + ", ".join(f"{k}: {v}" for k, v in d.items()) + " |")
    return "\n".join(s) + "\n"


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


def main(argv: list[str] | None = None) -> int:
    _utf8_konsol()
    ap = _ArgParser(description="Uretilen dokuman setinin teslim oncesi tutarlilik taramasi (v3).")
    ap.add_argument("klasor", help="Taranacak dokuman seti klasoru")
    ap.add_argument("--sozluk", help="unvan/rol/tarih/kapsam/terimler sozlugu (JSON)")
    ap.add_argument("--profil", help="proje_profili.json dosya yolu")
    ap.add_argument("--md", help="raporu bu Markdown dosyasina da yaz")
    ap.add_argument("--json", dest="json_cikti", help="sonucu bu JSON dosyasina da yaz")
    a = ap.parse_args(argv)

    if not os.path.isdir(a.klasor):
        print(f"HATA: Klasör bulunamadı: {a.klasor}", file=sys.stderr)
        return 1

    sozluk: dict[str, Any] = {}
    try:
        if a.profil:
            profil = hafiza.profil_oku(a.profil)
            sozluk = profilden_sozluk(profil)
        if a.sozluk:
            with open(a.sozluk, encoding="utf-8-sig") as f:
                ek_sozluk = json.load(f)
            if not isinstance(ek_sozluk, dict):
                raise ValueError("Sözlük JSON kökü nesne (dict) olmalı")
            sozluk.update(ek_sozluk)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"HATA: Girdi okunamadı: {exc}", file=sys.stderr)
        return 1

    sonuc = tara(a.klasor, sozluk)
    rapor = markdown(sonuc)

    try:
        if a.md:
            ust = os.path.dirname(os.path.abspath(a.md))
            if ust:
                os.makedirs(ust, exist_ok=True)
            with open(a.md, "w", encoding="utf-8", newline="\n") as f:
                f.write(rapor)
        if a.json_cikti:
            ust = os.path.dirname(os.path.abspath(a.json_cikti))
            if ust:
                os.makedirs(ust, exist_ok=True)
            with open(a.json_cikti, "w", encoding="utf-8", newline="\n") as f:
                json.dump(sonuc, f, ensure_ascii=False, indent=2)
                f.write("\n")
    except OSError as exc:
        print(f"HATA: Rapor yazılamadı: {exc}", file=sys.stderr)
        return 1

    print(rapor)
    return 2 if sonuc["bloker"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
