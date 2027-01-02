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

Kurallar:
    23-26, 29 ve 30: kayit_bagi.py
    31 Karsilastirma tarihi dayanaksiz (uyari): "Son Karsilastirma" dolu, "Karsilastirma Kaydi" bos.
    32 Olmayan sayfaya atif (uyari): Word metni, kodu yazilan Excel dosyasinda olmayan bir sayfayi aniyor.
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
from urllib.parse import unquote

_BU_KLASOR = os.path.dirname(os.path.abspath(__file__))
if _BU_KLASOR not in sys.path:
    sys.path.insert(0, _BU_KLASOR)

import hafiza  # noqa: E402
import kayit_bagi  # noqa: E402
import standart_paketi  # noqa: E402
import ys_dil  # noqa: E402

KOD_RE = hafiza.DOKUMAN_KOD_METIN_RE
K1_HATALI = ["YÖNETIM", "BILGI", "POLITIKA", "ILGILI", "SISTEM", "TETKIK", "DEĞIŞIKLIK",
             "GÜVENLIĞI", "ERIŞIM", "EĞITIM", "KIMLIK", "IHLAL", "TEKNIK", "KRITIK",
             "HIZMET", "IŞ ", "GIZLILIK", "SÜREKLILIK", "IZLEME", "IYILEŞTIRME"]
KLISELER = ["kapsamlı bir şekilde", "titizlikle", "önemli ölçüde", "sağlam bir temel",
            "detaylı bir analiz sonucunda", "genel olarak değerlendirildiğinde",
            "ayrıca belirtmek gerekir ki", "büyük önem", "en üst düzeyde",
            "son derece", "etkin ve verimli bir şekilde"]
# 27: yazim-dili.md'de yasaklanan kaliplar. Liste kaliteyi kanitlamaz; okuyanin gozune yardim eder.
KALIP_IFADELER = tuple(re.compile(k, re.IGNORECASE) for k in (
    r"\b(?:yalnızca|yalnız|sadece)\b[^.;:\n]{1,120}\bdeğil[,;]?\s+aynı zamanda\b", r"\bgünümüz(?:ün|de|deki)?\s+(?:hızla|dijital|iş|rekabet|dünya)\w*",
    r"\bhızla (?:değişen|gelişen)\b", r"\bolmazsa olmaz\w*", r"\bvazgeçilmez\b", r"\bhayati önem\w*", r"\bkritik (?:bir )?öneme? (?:sahip|taş)\w*",
    r"\b(?:önemli|kilit|kritik) (?:bir )?rol oyna\w*", r"\bmihenk taş\w*", r"\btemel taş\w*", r"\bcan damar\w*", r"\bomurgası(?:dır|nı)\b",
    r"\bkalbi(?:dir|nde)\b", r"\bzincirin (?:baş|kanıt)\w*", r"\bmerkez kayd\w*", r"\bunutulmamalıdır\b", r"\bgöz ardı edilmemelidir\b",
    r"\baltını çizmek\b", r"\bbütüncül (?:bir )?(?:yaklaşım|bakış)\w*", r"\bsorunsuz bir şekilde\b", r"\buydurulmaz\b",
    r"\bnot only\b[^.;\n]{1,120}\bbut also\b", r"\bin today's\b[^.\n]{0,40}\b(?:world|landscape|environment)\b", r"\bever-(?:evolving|changing)\b",
    r"\bplays? an? (?:crucial|vital|pivotal|key) role\b", r"\bit is important to note\b", r"\b(?:cornerstone|backbone) of\b",
    r"\bholistic approach\b", r"\bseamless(?:ly)?\b", r"\btestament to\b", r"\bdelv(?:e|es|ing) into\b"))
#: (kalip, hangi turlerde, neden). "*" butun turler.
HUKUKI_YASAK = [
    (r"okudum\s*(?:,|ve)?\s*(?:anladım\s*(?:,|ve)\s*)?(?:kabul ediyorum|onaylıyorum|açık rıza veriyorum)", "*",
     "aydınlatma için onay istenemez; yalnız 'okudum ve anladım' yazılır (2026/347 sayılı ilke kararı)"),
    (r"açık rıza(?:m\w*)?\s+(?:veriyorum|gösteriyorum|göstermekteyim|bulunmaktadır)", "aydinlatma",
     "açık rıza beyanı aydınlatma metninde yer alamaz; ayrı metin kullanılır (2026/347, Tebliğ m.5/1-f)"),
    (r"sağlık ve cinsel hayat\w* dışındaki", "*", "KVKK m.6'nın 2024 öncesi metni; güncel şartlar m.6/3'tedir"),
    (r"yeterli (?:veri )?koruma(?:sı)?(?:nın)? (?:bulunmayan|bulunmadığı)|güvenli ülke", "*",
     "KVKK m.9'un 2024 öncesi düzeni; yeterlilik kararı, uygun güvence ve arızi hâl sırası uygulanır"),
    (r"5(?:\.|[’']?\s?inci)? ve 6(?:\.|[’'n]?\s?ncı)? madde\w* (?:belirtilen|sayılan|yer alan|öngörülen)", "aydinlatma",
     "hangi şarta dayanıldığı açıkça yazılır; genel atıf yetmez (2026/347, Tebliğ m.5/1-h)"),
    (r"(?:ve|veya) benzeri amaç|diğer amaçlarla|ileride (?:doğabilecek|başka)", "aydinlatma",
     "amaç belirli ve açık olmalı; ucu açık ifade kullanılmaz (Tebliğ m.5/1-g)"),
]


def hukuki_metin_hatalari(metin: str, tur: str) -> list[str]:
    """KVKK metnindeki eski veya hukuka aykiri kaliplar. tur: aydinlatma, riza, sozlesme, taahhut, form."""
    return [f"'{m.group()}': {neden}" for kalip, turler, neden in HUKUKI_YASAK if turler in ("*", tur)
            for m in [re.search(kalip, metin, re.IGNORECASE)] if m]


# Kisaltma olmayan, vurgu icin buyutulen sozcukler; yalniz kucuk harfli cumle icindeyse sayilir.
VURGU_SOZCUKLERI = frozenset(("AYRI AYNI SON HEM HER BİR TAM TAMAMEN OLARAK MUTLAKA ASLA KESİNLİKLE SADECE YALNIZ YALNIZCA ÖNCE SONRA ÖNCEDEN "
                              "YENİ TEKİL ZORUNLU BOŞ DEĞİL DEĞİLDİR NEDEN NASIL NEYİN KISA KISADIR SAAT BASILI MÜŞTERİNİN KURULUŞA KİŞİYE "
                              "KİŞİLER TOPLUM BAŞLAMADAN BULUNMALIDIR BIRAKILAMAZ BIRAKILMAZ KARIŞTIRILMAMALIDIR YAPILMAZ YAZILMAZ UYDURULMAZ "
                              "MUST ALWAYS NEVER ONLY SEPARATE SAME BOTH NOT").split())
OLCULEMEZ = ["düzenli olarak", "gerektiğinde", "en kısa sürede", "periyodik olarak",
             "yeterli düzeyde", "zamanında", "uygun aralıklarla", "makul sürede"]
KISALTMALAR = ["SoA", "DPIA", "PII", "BIA", "SLA", "OLA", "CMDB", "RTO", "RPO", "MTPD",
               "AIMS", "DLP", "SIEM", "CCTV", "IVR", "MFA", "SOC", "ISMS", "BCMS", "SMS",
               "PIMS", "OFI"]
# 07 klasorunde durabilen kodlu dokumanlar: madde karsilama listesi ve sunum
DENETIM_KODLARI = ("YS-LS-03 ",)
# 4.1'de YS-LS-03 icine alinan bildirge dosyalari; ikisi birlikte sette duramaz (kural 28)
BEYAN_KODU = "YS-LS-03"
# kaldirilan dosyanin kodu: icerigini alan dokuman (kural 28); yenisi sette yoksa bulgu olmaz
KALKAN_DOSYALAR = {**dict.fromkeys(("YS-BG-LS-02", "YS-KV-LS-11", "YS-YZ-LS-01"), BEYAN_KODU), "YS-SN-01": "YS-EK-01"}
# YS-LS-03'un guncel adlari (madde_matrisi.belge_adi ve Ingilizceleri); eski adli dosya bunlardan degildir
_BEYAN_ADLARI = ("Uygulanabilirlik Beyanı ve Madde Karşılama Listesi", "Madde Karşılama Listesi",
                 "EN Statement of Applicability and Clause Coverage List", "EN Clause Coverage List")
_GERI_GELMIS = "eşitlenen klasörden (OneDrive, Drive vb.) geri gelmiş olabilir; silin veya adı _ ile başlayan bir klasöre (_arsiv) taşıyın"
# Yalniz terim, kod, madde listesi veya bos form alani tasiyan bolumler; firma adi beklenmez (kural 17)
ATIF_BOLUMLERI = frozenset({"tanımlar", "ilgili dokümanlar", "ilgili formlar", "ilgili kayıtlar",
                            "kayıt üst bilgisi", "sonuç ve onay", "standart karşılığı", "risk, fırsat ve kontrol"})
ETIKETLER = ["[DOLDURULACAK", "[TEYİT]", "[ÖRNEK", "ÖRNEK —", "[DOĞRULANACAK",
             "[TO BE COMPLETED", "[EXAMPLE", "[TO BE VERIFIED", "[CONFIRM]"]
TARIH_RE = re.compile(r"\b(20\d{2}-\d{2}-\d{2}|\d{2}\.\d{2}\.20\d{2})\b")

# v3 kurallari
ESKI_SURUM_KALIPLARI = (
    ("27001:2013", re.compile(r"27001:2013")),
    ("OHSAS 18001", re.compile(r"\bOHSAS\s+18001\b", re.IGNORECASE)),
    ("9001:2008", re.compile(r"9001:2008")),
    ("14001:2004", re.compile(r"14001\s*:\s*2004")),
    ("10002:2014", re.compile(r"10002\s*:\s*(?:2004|2014)")),
    ("10001:2007", re.compile(r"10001\s*:\s*2007")),
    *((etiket, re.compile(desen)) for liste in standart_paketi.tablo("eski_surumler").values() for etiket, desen in liste),
)
ESKI_EK_A_RE = re.compile(r"\bA\.1[0-8]\.\d(?:\.\d+)*")
ESKI_27701_RE = re.compile(r"27701:2019")

GECMIS_KAYIT_SAYFALARI = (
    "döf", "dof", "tetkik", "ygg", "olay", "eğitim katılım", "egitim katilim", "tatbikat",
    "nonconformit", "audit", "management review", "incident", "training attendance", "drill",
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

_KOD_ONEKI = rf"(?:YS-(?:{'|'.join(hafiza.STANDART_KISALTMA)})|{hafiza.SISTEM_ONEK_DESENI})"
EK_DOSYA_RE = re.compile(
    rf"^{_KOD_ONEKI}-EK-\d{{2,3}}(?:-\d{{2}})?(?![0-9A-Za-zÇĞİÖŞÜçğıöşü_-])"
)
_YOL_GOSTERICI_KOD_RE = re.compile(
    rf"^{_KOD_ONEKI}-[A-ZÇĞİÖŞÜ]{{2,3}}-\d{{2,3}}(?:-\d{{2}})?(?![0-9A-Za-zÇĞİÖŞÜçğıöşü_-])"
)


def _tr_lower(metin: str) -> str:
    """Turkce I/i/İ/ı donusumunu dogru yapan kucuk harf cevirici."""
    return metin.replace("I\u0307", "i").replace("İ", "i").replace("I", "ı").lower()


def _bosluk_normalize(metin: str) -> str:
    return re.sub(r"\s+", " ", metin).strip()


def ingilizce_mi(rel: str) -> bool:
    """Dosya adinda koddan sonra (veya basta) 'EN ' varsa belge Ingilizcedir."""
    ad = os.path.basename(rel)
    m = KOD_RE.match(ad)
    return (ad[m.end():].lstrip() if m else ad).startswith("EN ")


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
    esikler = profil.get("risk_etki5_esikleri")
    sozluk["risk_etki5_esikleri"] = esikler if isinstance(esikler, list) else []
    standartlar = profil.get("standartlar")
    if isinstance(standartlar, list):
        sozluk["standartlar"] = standartlar
    sozluk["dokuman_adlari"] = {d["kod"]: d["ad"] for d in profil.get("dokumanlar") or []
                                if isinstance(d, dict) and d.get("kod") and isinstance(d.get("ad"), str)}
    sozluk["dil_istisnalari"] = ys_dil.profil_dili(profil)[1]
    firma = profil.get("firma") if isinstance(profil.get("firma"), dict) else {}
    sozluk["ozgu_adlar"] = [s["ad"] for s in profil.get("sistemler") or [] if isinstance(s, dict) and isinstance(s.get("ad"), str)
                            ] + _metin_listesi(firma.get("lokasyonlar"))
    sozluk["surec_adlari"] = [s["ad"] for s in profil.get("surecler") or [] if isinstance(s, dict) and isinstance(s.get("ad"), str)]
    if profil.get("yayin_tarihi"):
        sozluk["yayin_tarihi"] = profil["yayin_tarihi"]
    kapsam = profil.get("kapsam")
    sozluk["kapsam_metni_en"] = kapsam.get("metin_en") or "" if isinstance(kapsam, dict) else ""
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
        if "uygulanabilirlik" in ad_kucuk or "applicability" in ad_kucuk or "soa" in ad_kucuk:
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


def onay_rolleri(yol: str) -> tuple[str, str]:
    """Word belgesindeki (hazirlayan, onaylayan) unvanlari; bulunamayan bos metindir."""
    from docx import Document

    doc = Document(yol)
    haz, ona = (tuple(ys_dil.etiket(a, d) for d in ys_dil.DILLER) for a in ("Hazırlayan", "Onaylayan"))
    bulunan: dict[str, str] = {}
    for t in doc.tables:
        satirlar = [[c.text.strip() for c in r.cells] for r in t.rows]
        if len(satirlar) == 2 and satirlar[0][0] in haz:
            bulunan.update(zip(*satirlar))
        elif len(t.columns) == 2:
            bulunan.update({a: b for a, b in satirlar if a in haz + ona})
    for p in doc.paragraphs[-1:]:
        bulunan.update(x.split(": ", 1) for x in p.text.split(" | ") if ": " in x)
    return tuple(next((bulunan[a] for a in adlar if a in bulunan), "") for adlar in (haz, ona))


def docx_bolumler(yol: str) -> list[tuple[str, str]]:
    """Docx'teki Heading 1 basliklarini ve aralarindaki (paragraf + tablo) metni dondurur."""
    from docx import Document

    doc = Document(yol)
    p_harita = {p._p: p for p in doc.paragraphs}
    t_harita = {t._tbl: t for t in doc.tables}

    onay_etiketi = [ys_dil.etiket("Hazırlayan", d) for d in ys_dil.DILLER]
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
            if aktif_baslik is not None and p.text and not any(f"{a}: " in p.text for a in onay_etiketi):
                aktif_metin.append(p.text)
        elif cocuk in t_harita:
            t = t_harita[cocuk]
            # Sondaki onay tablosu/satiri bolum icerigi degildir; unvanlar terim sayilmaz.
            if aktif_baslik is not None and t.cell(0, 0).text not in onay_etiketi:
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


def pptx_metin(yol: str) -> str:
    """Slayt metinleri, paragraf basina bir satir. Sunum kutuphanesi gerektirmez."""
    a = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
    with zipfile.ZipFile(yol) as z:
        slaytlar = sorted((n for n in z.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)),
                          key=lambda n: int(re.findall(r"\d+", n)[0]))
        return "\n".join("".join(t.text or "" for t in p.iter(a + "t"))
                         for n in slaytlar for p in ET.fromstring(z.read(n)).iter(a + "p"))


def _k31_karsilastirma_tarihi(ws: Any, rel: str, uyari: dict[str, list[str]]) -> None:
    """31: Son Karsilastirma tarihini Karşılaştırma Kaydı ile çaprazlar."""
    baslik_satiri = kayit_bagi.BASLIK_SATIRI
    baslik_hucreleri = next(ws.iter_rows(
        min_row=baslik_satiri, max_row=baslik_satiri, values_only=True), ())
    basliklar = list(baslik_hucreleri)
    son_idx = next((i for i, b in enumerate(basliklar, start=1)
                    if str(b or "").strip() in ("Son Karşılaştırma", "Last Comparison")), None)
    if son_idx is None:
        return
    kayit_idx = next((i for i, b in enumerate(basliklar, start=1)
                      if str(b or "").strip() in ("Karşılaştırma Kaydı", "Comparison Record")), None)
    satirlar: list[int] = []
    for ri, row in enumerate(ws.iter_rows(min_row=baslik_satiri + 1, values_only=True), start=baslik_satiri + 1):
        if len(row) < son_idx or not _hucreden_tarihler(row[son_idx - 1]):
            continue
        kayit = row[kayit_idx - 1] if kayit_idx is not None and len(row) >= kayit_idx else None
        if not str(kayit or "").strip():
            satirlar.append(ri)
    if satirlar:
        uyari["31 Karsilastirma tarihi dayanaksiz"].append(
            f"{rel} [{ws.title} satır {', '.join(str(x) for x in satirlar)}]: "
            "Son Karşılaştırma dolu, Karşılaştırma Kaydı boş veya sütun yok"
        )


def _xlsx_tara(yol: str, rel: str, referans: datetime.date,
               bloker: dict[str, list[str]], uyari: dict[str, list[str]] | None = None) -> list[str]:
    """Bloker 12/13 ve uyari 31 kontrolleri; açılan kitabın sayfa adlarını döndürür."""
    from openpyxl import load_workbook
    from openpyxl.utils import get_column_letter

    wb = load_workbook(yol, read_only=True, data_only=False)
    try:
        sayfa_adlari = list(wb.sheetnames)
        sayfa_adlari_kucuk = {_tr_lower(ad) for ad in wb.sheetnames}
        for ws in wb.worksheets:
            sayfa_kucuk = _tr_lower(ws.title)
            gecmis_kontrol = any(k in sayfa_kucuk for k in GECMIS_KAYIT_SAYFALARI)
            baslik_goruldu = False
            if uyari is not None:
                _k31_karsilastirma_tarihi(ws, rel, uyari)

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
                if "örnek" in _tr_lower(satir_metni) or "[example" in satir_metni.lower():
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
    return sayfa_adlari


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
                elif f.lower().endswith(".pptx"):
                    metinler[rel] = pptx_metin(yol)
            except Exception as e:  # bozuk dosya blokerdir
                metinler[rel] = ""
                hatalar[rel] = str(e) or type(e).__name__
                print(f"UYARI: {rel} okunamadi: {e}", file=sys.stderr)
    return metinler, hatalar


_SAYFA_SOZU_RE = {False: re.compile(r"\b(?:sekme(?:si|leri)|sayfa(?:sı|ları))\w*"),
                  True: re.compile(r"\b(?:tab|sheet|worksheet)\b")}
# Kod ile sayfa adi arasinda gecen, ada ait olmayan sozcukler
_SAYFA_DOLGU = frozenset("""ve veya ile bir olan adlı içindeki içinde dosyasındaki dosyasının formundaki formunun
listesindeki kaydındaki üzerindeki kitabındaki tablosundaki ilgili the in of its on and""".split())
# Excel sekmesi olmayan "sayfa" anlatimlari
_SAYFA_DISI = frozenset("kapak web internet intranet portal ilk son imza onay her aynı ayrı cover first last".split())
_SOZCUK_RE = re.compile(r"[^\W_]+")


def _ayni_sozcuk(a: str, b: str) -> bool:
    """Ek almis bicimleri esler: risk/riskler, doküman/dokümanlar."""
    return a == b or (min(len(a), len(b)) >= 3 and (a[:5] == b[:5] or a.startswith(b) or b.startswith(a)))


def _sayfa_atif_bulgulari(metin: str, sayfalar: dict[str, list[str]], belge_adlari: dict[str, set[str]],
                          en: bool = False) -> list[str]:
    """Kural 32: kodu yazilan Excel dosyasinda bulunmayan sayfa adlari. Yalniz ayni cumle parcasina bakar."""
    kucult = str.lower if en else _tr_lower
    sonuc: list[str] = []
    for m in KOD_RE.finditer(metin):
        kod = m.group(1)
        if not sayfalar.get(kod):
            continue
        # koddan sonraki ek, kapanan parantez ve parantez icindeki belge adi atlanir
        kalan = re.sub(r"^(?:['’]\w+)?\)?(?:\s*\([^()\n]*\))?", "", metin[m.end():m.end() + 200])
        parca = re.split(r"[.,;:()\n]", kalan, maxsplit=1)[0]
        sayfa = _SAYFA_SOZU_RE[en].search(kucult(parca))
        if not sayfa or KOD_RE.search(parca[:sayfa.start()]):
            continue
        ara = [x for x in _SOZCUK_RE.findall(kucult(parca[:sayfa.start()])) if x not in _SAYFA_DOLGU]
        if any(x in _SAYFA_DISI or x.isdigit() for x in ara):
            continue
        adsiz = [x for x in ara if not any(_ayni_sozcuk(x, y) for y in belge_adlari.get(kod, ()))]
        if not 1 <= len(adsiz) <= 4:
            continue
        adlar = [_SOZCUK_RE.findall(kucult(ad)) for ad in sayfalar[kod]]
        if any(all(any(_ayni_sozcuk(x, y) for y in ad) for x in sozcukler) for ad in adlar for sozcukler in (ara, adsiz)):
            continue
        sonuc.append(f"{kod} '{' '.join(ara)}' sayfası dosyada yok; sayfalar: {', '.join(sayfalar[kod])}. "
                     "Atfı düzeltin")
    return list(dict.fromkeys(sonuc))


def dosyalari_oku(kok: str) -> dict[str, str]:
    metinler, _ = _dosyalari_oku_detayli(kok)
    return metinler


def eski_dosyalar(kok: str, dosyalar: list[str]) -> list[str]:
    """Kural 28: yerini alan dokumanin yaninda duran kaldirilmis dosya ve ayni kod ile dilde ikinci dosya.

    Adi _ ile baslayan klasorler (_arsiv, _calisma) set disidir, burada sayilmaz."""
    gruplar: dict[tuple[str, bool], list[str]] = defaultdict(list)
    for rel in dosyalar:
        if any(p.startswith("_") for p in re.split(r"[\\/]", rel)[:-1]):
            continue
        if m := KOD_RE.match(os.path.basename(rel)):
            gruplar[m.group(1), ingilizce_mi(rel)].append(rel)

    def guncellik(rel: str) -> tuple[bool, float, str]:
        ad = os.path.splitext(os.path.basename(rel))[0]
        return ad.removeprefix(BEYAN_KODU + " ") in _BEYAN_ADLARI, os.path.getmtime(os.path.join(kok, rel)), rel

    mevcut = {kod for kod, _ in gruplar}
    bulgu = [f"{rel}: kaldırılan eski dosya, içeriği {KALKAN_DOSYALAR[kod]} içindedir; {_GERI_GELMIS}"
             for (kod, _), liste in gruplar.items() if KALKAN_DOSYALAR.get(kod) in mevcut for rel in liste]
    for (kod, _), liste in gruplar.items():
        if len(liste) > 1:
            guncel, *eskiler = sorted(liste, key=guncellik, reverse=True)
            bulgu += [f"{rel}: {kod} kodlu eski dosya (güncel olan: {guncel}); {_GERI_GELMIS}" for rel in eskiler]
    return sorted(bulgu)


def kirik_kopruler(yol: str) -> list[str]:
    """Belgedeki yerel koprulerden hedefi bulunmayan veya mutlak yol olanlar."""
    kirik: dict[str, None] = {}
    with zipfile.ZipFile(yol) as z:
        for n in z.namelist():
            if not n.endswith(".rels"):
                continue
            for r in ET.fromstring(z.read(n)):
                if r.get("TargetMode") != "External" or not r.get("Type", "").endswith("/hyperlink"):
                    continue
                hedef = unquote(r.get("Target", "")).split("#")[0]
                if not hedef or re.match(r"(?i)(?!file:)[a-z][a-z0-9+.-]+:", hedef):   # http, mailto ...
                    continue
                if re.match(r"(?i)file:|[a-z]:|[\\/]", hedef):
                    kirik[f"{hedef} (mutlak yol)"] = None
                elif not os.path.exists(os.path.join(os.path.dirname(yol), hedef)):
                    kirik[hedef] = None
    return list(kirik)


def _ad_sade(metin: str) -> str:
    return " ".join(re.findall(r"\w+", _tr_lower(metin)))


def kod_ad_uyusmazliklari(metin: str, adlar: dict[str, str]) -> list[tuple[str, str]]:
    """Yaninda baska bir dokumanin adi yazan kodlar: [(yazilan kod, adin sahibi kod)].

    KY ile KV gibi tek harf farkli kodlarin karismasini yakalar. adlar: {kod: sade ad}.
    """
    bulgu: dict[tuple[str, str], None] = {}
    for m in KOD_RE.finditer(metin):
        ilerisi = metin[m.end():m.end() + 160].split("\n")[0]
        satirlar = metin[max(0, m.start() - 80):m.start()].split("\n")
        # Kod listesi hucresinin son kodu: yandaki hucre bu kodun adi degildir
        if (ilerisi.lstrip().startswith("|") and len(satirlar) > 1 and not satirlar[-1]
                and KOD_RE.fullmatch(satirlar[-2].split("| ")[-1].strip())):
            continue
        devam = _ad_sade(ilerisi).removeprefix("en ") + " "
        uyan = [(len(ad), kod) for kod, ad in adlar.items() if " " in ad and devam.startswith(ad + " ")]
        kendi, baska = adlar.get(m.group(1), ""), adlar.get(max(uyan)[1], "") if uyan else ""
        if uyan and kendi.startswith(baska + " ") and devam.startswith(kendi[:len(baska) + 4]):
            continue        # kendi adi ekle yazilmis: "... Ortamı Kaydı" yerine "... Ortamı Kaydına"
        if uyan and m.group(1) not in {k for n, k in uyan if n == max(uyan)[0]}:
            bulgu[m.group(1), max(uyan)[1]] = None
    return list(bulgu)


def kalip_ifadeler(metin: str) -> list[str]:
    """Metindeki kalip ifadeler ve vurgu icin buyuk yazilmis sozcukler, gectigi sirayla."""
    bulunan = [m.group(0) for desen in KALIP_IFADELER for m in desen.finditer(metin)]
    for cumle in re.split(r"[.!?;\n]+", metin):
        sozcukler = re.findall(r"[A-Za-zÇĞİÖŞÜçğıöşüâîû]+", cumle)
        if sum(s.islower() for s in sozcukler) >= 2:
            bulunan += [s for s in sozcukler if s in VURGU_SOZCUKLERI]
    return bulunan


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

    if eskiler := eski_dosyalar(kok, list(metinler)):
        bloker["28 Eski veya cift dosya"] += eskiler

    # Dosya adlari, sonra plandaki adlar (plan esastir)
    dokuman_adlari: dict[str, str] = {}
    for rel in metinler:
        ad = os.path.splitext(os.path.basename(rel))[0]
        if m := KOD_RE.match(ad):
            dokuman_adlari[m.group(1)] = _ad_sade(ad[m.end():]).removeprefix("en ")
    plan = sozluk.get("dokuman_adlari")
    for kod, ad in (plan if isinstance(plan, dict) else {}).items():
        dokuman_adlari[kod] = _ad_sade(re.sub(r"\([^)]*\)", "", str(ad)))

    izinli_27701_2019 = _surum_27701_2019_secili_mi(sozluk)
    izinli_a10 = _standart_secili_mi(sozluk, "42001")  # ISO 42001 Ek A'da A.10.x mesru
    unvan_varyantlari = _metin_listesi(sozluk.get("unvan_varyantlari"))
    hedef_unvan = sozluk.get("unvan") if isinstance(sozluk.get("unvan"), str) else "?"
    referans_tarih = _referans_tarih(sozluk)
    kapsam_ham = sozluk.get("kapsam_metni")
    kapsam_norm = _bosluk_normalize(kapsam_ham) if isinstance(kapsam_ham, str) else ""
    kapsam_en_norm = _bosluk_normalize(str(sozluk.get("kapsam_metni_en") or ""))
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
    # 12, 13 ve 31 burada denetlenir; sayfa adlari kural 32 icin {dil: {kod: [...]}} olarak toplanir
    xlsx_sayfalari: dict[bool, dict[str, list[str]]] = {False: {}, True: {}}
    xlsx_adlari: dict[bool, dict[str, set[str]]] = {False: {}, True: {}}
    for rel in metinler:
        if rel in okuma_hatalari or not rel.lower().endswith((".xlsx", ".xlsm")):
            continue
        try:
            adlar = _xlsx_tara(os.path.join(kok, rel), rel, referans_tarih, bloker, uyari)
        except Exception as e:
            hata = str(e) or type(e).__name__
            bloker["18 Okunamayan dosya"].append(f"{rel}: Excel taramasi basarisiz ({hata})")
            print(f"UYARI: {rel} Excel taramasi atlandi: {e}", file=sys.stderr)
            continue
        ad = os.path.splitext(os.path.basename(rel))[0]
        m = KOD_RE.match(ad)
        if m and not any(p.startswith("_") for p in rel.split(os.sep)):
            en = ingilizce_mi(rel)
            xlsx_sayfalari[en].setdefault(m.group(1), []).extend(adlar)
            xlsx_adlari[en].setdefault(m.group(1), set()).update(
                _SOZCUK_RE.findall(ad[m.end():].lower() if en else _tr_lower(ad[m.end():])))

    tarihler: Counter[str] = Counter()
    for rel, metin in metinler.items():
        if rel in okuma_hatalari:
            continue
        tam_yol = os.path.join(kok, rel)
        en = ingilizce_mi(rel)
        kucuk = metin.lower() if en else _tr_lower(metin)

        if rel.lower().endswith(".docx"):
            for atif in _sayfa_atif_bulgulari(metin, xlsx_sayfalari[en], xlsx_adlari[en], en):
                uyari["32 Olmayan sayfaya atif"].append(f"{rel}: {atif}")

        # 19 Ingilizce belgede Turkce kalinti (bloker)
        if en:
            kalan = ys_dil.turkce_kalinti(metin, _metin_listesi(sozluk.get("dil_istisnalari")))
            if kalan:
                bloker["19 Ingilizce belgede Turkce metin"].append(f"{rel}: {', '.join(kalan[:15])}")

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
        for k in ys_dil.OLCULEMEZ_EN if en else OLCULEMEZ:
            if k in kucuk:
                bloker["4 Olculemez ifade"].append(f"{rel}: '{k}' (sayi/siklik ver)")

        # 29 KVKK metninde eski veya hukuka aykiri kalip: metnin kendisinde bloker, anlatan belgede uyari
        if not en and (kvkk := re.match(r"YS-KV-(?:FR-0?(\d+))?", os.path.basename(rel))):
            tur = {"1": "aydinlatma", "2": "riza"}.get(kvkk.group(1) or "", "")
            hedef = bloker if tur or kvkk.group(1) in ("8", "9", "11", "13", "14", "15", "16") else uyari
            for h in hukuki_metin_hatalari(metin, tur):
                hedef["29 KVKK metninde eski veya aykiri kalip"].append(f"{rel}: {h}")

        # 27 kalip ifade ve buyuk harfle vurgu (uyari)
        if kaliplar := list(dict.fromkeys(kalip_ifadeler(metin))):
            uyari["27 Kalip ifade"].append(f"{rel}: " + ", ".join(f"'{k}'" for k in kaliplar[:8]))

        # 5 K1 hatali buyuk harf (bloker)
        for k in K1_HATALI:
            if re.search(r"(?<![A-ZÇĞİÖŞÜa-zçğıöşü])" + re.escape(k), metin):
                bloker["5 Hatali buyuk harf (K1)"].append(f"{rel}: '{k.strip()}'")

        # 6 kirik kod atiflari (bloker)
        for kod in sorted(set(KOD_RE.findall(metin))):
            if dosya_kodlari and kod not in dosya_kodlari and not rel.startswith(kod):
                bloker["6 Kirik dokuman kodu atfi"].append(f"{rel}: {kod} sette yok")

        # 21 kirik kopru (bloker)
        for hedef in kirik_kopruler(tam_yol):
            bloker["21 Kirik kopru"].append(f"{rel}: {hedef}")

        # 22 kod yaninda baska dokumanin adi (bloker)
        dosya_ad = os.path.splitext(os.path.basename(rel))[0]
        for kod, sahip in kod_ad_uyusmazliklari(f"{dosya_ad}\n{metin}", dokuman_adlari):
            bloker["22 Kod ve ad uyusmuyor"].append(f"{rel}: {kod} yanında {sahip} dokümanının adı yazıyor")

        # 7 yol gosterici kodlu (K2, bloker)
        if (any(p.startswith("07") for p in rel.split(os.sep)) and _YOL_GOSTERICI_KOD_RE.match(os.path.basename(rel))
                and not os.path.basename(rel).startswith(DENETIM_KODLARI)):
            bloker["7 Yol gosterici kodlu (K2)"].append(f"{rel}: denetim hazirlik dosyasi kodsuz olmali")

        # 8 etiket sayimi (bosluk)
        sayim[rel] = {e.strip("[] —"): metin.count(e) for e in ETIKETLER if metin.count(e)}

        # 9 tarih toplama (uyari — dongu sonunda kontrol)
        for t in TARIH_RE.findall(metin):
            tarihler[t] += 1

        # 10 kisaltmalar (K3, uyari — Tanimlar tablosundaki parantez ici kullanim haric)
        for k in () if en else KISALTMALAR:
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
        beklenen_kapsam = kapsam_en_norm if en else kapsam_norm
        if beklenen_kapsam and _ek_veya_soa_mi(rel):
            if beklenen_kapsam not in _bosluk_normalize(metin):
                bloker["16 Kapsam metni sapmasi"].append(
                    f"{rel}: profildeki kapsam metni birebir gecmiyor"
                )

        # 20 hazirlayan ile onaylayan ayni rol, gerekce yok (uyari)
        if rel.lower().endswith(".docx") and rel not in okuma_hatalari:
            hazirlayan, onaylayan = onay_rolleri(tam_yol)
            gerekceli = any(ys_dil.etiket("Onay Gerekçesi", d) in metin for d in ys_dil.DILLER)
            if hazirlayan and _tr_lower(hazirlayan) == _tr_lower(onaylayan) and not gerekceli:
                uyari["20 Hazirlayan ile onaylayan ayni rol"].append(f"{rel}: '{hazirlayan}' (gerekce yazin)")

        # 17 jenerik bolum (uyari — yalniz docx, terimler bos degilse)
        if terimler_kucuk and not en and rel.lower().endswith(".docx"):
            try:
                for baslik, bolum_metni in docx_bolumler(tam_yol):
                    if _tr_lower(baslik).lstrip("0123456789. ") in ATIF_BOLUMLERI:
                        continue
                    bolum_kucuk = _tr_lower(bolum_metni)
                    if not any(t in bolum_kucuk for t in terimler_kucuk):
                        uyari["17 Jenerik bolum"].append(
                            f"{rel} [{baslik}]: profil terimlerinden hicbiri gecmiyor"
                        )
            except Exception as e:
                hata = str(e) or type(e).__name__
                bloker["18 Okunamayan dosya"].append(f"{rel}: bolum taramasi basarisiz ({hata})")
                print(f"UYARI: {rel} bolum taramasi atlandi: {e}", file=sys.stderr)

    # 23-26 kayit numaralari arasindaki baglar
    bag = kayit_bagi.bulgular(kok, sozluk, metinler)
    for hedef, yeni in ((bloker, bag["bloker"]), (uyari, bag["uyari"])):
        for baslik, satirlar in yeni.items():
            hedef[baslik].extend(satirlar)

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
