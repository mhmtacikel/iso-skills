#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
surec.py — Surec tanimlarini (00_HAFIZA/surecler/SR-NN.json) okur ve dogrular.

Surec karti (YS-SK), Hedef ve KPI Takibi (YS-FR-06), Madde Karsilama Matrisi
(YS-LS-03) ve el kitabinin madde slaytlari (YS-EK-01) bu tek kaynaktan uretilir; ayni bilgi
ikinci kez elle yazilmaz. Bicim ornegi: surec.ornek.json

Kullanim:
    python surec.py dogrula <surec.json> [<surec.json> ...]
    python surec.py proje <proje_profili.json>

Cikis kodlari: 0 gecti, 1 kullanim hatasi, 2 dogrulama hatasi
"""
from __future__ import annotations

import json
import math
import os
import re
import sys
from typing import Any

_BU_KLASOR = os.path.dirname(os.path.abspath(__file__))
if _BU_KLASOR not in sys.path:
    sys.path.insert(0, _BU_KLASOR)

import hafiza  # noqa: E402
import standart_paketi  # noqa: E402

KPI_TURLERI = ("İş sonucu", "Kontrol")
KPI_YONLERI = ("Yüksek iyi", "Düşük iyi")
KPI_SAYISI = (2, 4)
DURUMLAR = ("Hedefte", "Uyarı", "Hedef dışı", "Ölçüm yok")

STANDART_ADI = {
    "iso-9001": "ISO 9001", "iso-14001": "ISO 14001", "iso-45001": "ISO 45001",
    "iso-22301": "ISO 22301", "iso-10002": "ISO 10002", "iso-27001": "ISO/IEC 27001",
    "iso-27701": "ISO/IEC 27701", "iso-42001": "ISO/IEC 42001", "iso-20000-1": "ISO/IEC 20000-1",
    **standart_paketi.tablo("ad"),
}
BELGE_ALANLARI = ("revizyon", "tarih", "durum", "hazirlayan", "kontrol_eden", "onaylayan", "onay_gerekcesi")

_ZORUNLU_METIN = ("ad", "sahip_rol", "amac", "baslangic", "bitis", "girdiler", "ciktilar")
_ISTEGE_BAGLI_METIN = ("birim", "lokasyon", "musteri", "kaynak", "yetkinlik", "dis_kaynak")
_LISTELER = {
    "adimlar": ("ad", "kim", "is"),
    "standart": ("std", "nasil"),
    "riskler": ("tur", "ne", "kontrol", "olcut"),
    "kanitlar": ("kayit", "yer", "saklama"),
}
_KPI_METIN = ("ad", "formul", "birim", "siklik", "kaynak", "sorumlu")
_MADDE_ATIF_RE = re.compile(r"^iso-[0-9-]+:\S+$")


def surec_oku(yol: str | os.PathLike[str]) -> dict[str, Any]:
    """Surec JSON dosyasini okur (UTF-8, BOM toleransli)."""
    with open(os.fspath(yol), encoding="utf-8-sig") as f:
        veri = json.load(f)
    if not isinstance(veri, dict):
        raise ValueError(f"{os.path.basename(os.fspath(yol))}: JSON kökü nesne (dict) olmalı")
    return veri


def _bos(deger: Any) -> bool:
    return not isinstance(deger, str) or not deger.strip()


def _sayi(deger: Any) -> bool:
    return isinstance(deger, (int, float)) and not isinstance(deger, bool) and math.isfinite(deger)


def _kpi_hatalari(kpiler: list[Any], no: str) -> list[str]:
    hatalar: list[str] = []
    onek = f"KPI-{no[3:]}-"
    gorulen: set[str] = set()
    for i, k in enumerate(kpiler):
        yer = f"{no}.kpi[{i}]"
        if not isinstance(k, dict):
            hatalar.append(f"{yer}: nesne (dict) olmalı")
            continue
        kno = k.get("no")
        if not isinstance(kno, str) or not re.fullmatch(re.escape(onek) + r"\d{1,2}", kno):
            hatalar.append(f"{yer}.no: '{onek}<sıra>' biçiminde olmalı")
        elif kno in gorulen:
            hatalar.append(f"{yer}.no: {kno} yineleniyor")
        else:
            gorulen.add(kno)
        hatalar += [f"{yer}.{a}: zorunlu alan eksik" for a in _KPI_METIN if _bos(k.get(a))]
        if k.get("tur") not in KPI_TURLERI:
            hatalar.append(f"{yer}.tur: {' veya '.join(KPI_TURLERI)} olmalı")
        if k.get("yon") not in KPI_YONLERI:
            hatalar.append(f"{yer}.yon: {' veya '.join(KPI_YONLERI)} olmalı")
        for alan in ("hedef", "uyari"):
            if not _sayi(k.get(alan)):
                hatalar.append(f"{yer}.{alan}: sayı olmalı")
        if _sayi(k.get("hedef")) and _sayi(k.get("uyari")):
            fark = k["hedef"] - k["uyari"]
            if (k.get("yon") == "Yüksek iyi" and fark < 0) or (k.get("yon") == "Düşük iyi" and fark > 0):
                hatalar.append(f"{yer}.uyari: hedefin iyi tarafında olamaz")
        if k.get("baslangic") is not None and not _sayi(k["baslangic"]):
            hatalar.append(f"{yer}.baslangic: sayı veya null olmalı (ölçülmediyse null)")
        if "hedef_onay" in k and not isinstance(k["hedef_onay"], bool):
            hatalar.append(f"{yer}.hedef_onay: mantıksal (bool) olmalı")
        maddeler = k.get("madde")
        if not isinstance(maddeler, list) or not maddeler:
            hatalar.append(f"{yer}.madde: en az 1 madde atfı olmalı")
        elif not all(isinstance(m, str) and _MADDE_ATIF_RE.match(m) for m in maddeler):
            hatalar.append(f"{yer}.madde: 'iso-…:madde' biçiminde olmalı (ör. iso-9001:9.1.1)")
    return hatalar


def surec_dogrula(s: Any) -> list[str]:
    """Surec tanimini dogrular; Turkce hata listesi doner (bos liste = gecerli)."""
    if not isinstance(s, dict):
        return ["süreç: nesne (dict) olmalı"]
    no = s.get("no")
    if not isinstance(no, str) or not hafiza.SUREC_NO_RE.fullmatch(no):
        return ["no: 'SR-06' biçiminde olmalı"]

    hatalar = [f"{no}.{a}: zorunlu alan eksik" for a in _ZORUNLU_METIN if _bos(s.get(a))]
    hatalar += [f"{no}.{a}: metin (str) olmalı" for a in _ISTEGE_BAGLI_METIN
                if a in s and not isinstance(s[a], str)]
    if s.get("tur") not in hafiza.SUREC_TURLERI:
        hatalar.append(f"{no}.tur: {', '.join(hafiza.SUREC_TURLERI)} değerlerinden biri olmalı")
    if not _bos(s.get("sahip_rol")) and hafiza._kisi_adi_mi(s["sahip_rol"]):
        hatalar.append(f"{no}.sahip_rol: kişi adı yazılmaz, unvan yazın")
    cozum = hafiza.kod_coz(s.get("kart"))
    if not cozum or cozum["tur"] != "SK":
        hatalar.append(f"{no}.kart: süreç kartı kodu olmalı (ör. YS-SK-06)")
    for alan in ("onceki", "sonraki"):
        deger = s.get(alan, [])
        if not isinstance(deger, list) or not all(
                isinstance(x, str) and hafiza.SUREC_NO_RE.fullmatch(x) for x in deger):
            hatalar.append(f"{no}.{alan}: süreç numaralarından oluşan liste olmalı")

    for alan, alt_alanlar in _LISTELER.items():
        deger = s.get(alan)
        if not isinstance(deger, list) or not deger:
            hatalar.append(f"{no}.{alan}: en az 1 kayıt olmalı")
            continue
        for i, oge in enumerate(deger):
            if not isinstance(oge, dict):
                hatalar.append(f"{no}.{alan}[{i}]: nesne (dict) olmalı")
                continue
            hatalar += [f"{no}.{alan}[{i}].{a}: zorunlu alan eksik" for a in alt_alanlar if _bos(oge.get(a))]
            if alan == "standart":
                m = oge.get("maddeler")
                if not isinstance(m, list) or not m or any(_bos(x) for x in m):
                    hatalar.append(f"{no}.standart[{i}].maddeler: en az 1 madde numarası olmalı")
            if alan == "kanitlar" and "maddeler" in oge:
                m = oge["maddeler"]
                if not isinstance(m, list) or not all(isinstance(x, str) and _MADDE_ATIF_RE.match(x) for x in m):
                    hatalar.append(f"{no}.kanitlar[{i}].maddeler: 'iso-…:madde' biçiminde olmalı (ör. iso-9001:8.6)")

    for i, oge in enumerate(s.get("ilgili") or [] if isinstance(s.get("ilgili", []), list) else [None]):
        if not isinstance(oge, dict) or hafiza.kod_coz(oge.get("kod")) is None or _bos(oge.get("ad")):
            hatalar.append(f"{no}.ilgili[{i}]: geçerli 'kod' ve 'ad' olmalı")

    belge = s.get("belge", {})   # kartin dokuman bilgisi (istege bagli)
    if not isinstance(belge, dict):
        hatalar.append(f"{no}.belge: nesne (dict) olmalı")
    else:
        hatalar += [f"{no}.belge.{a}: tanınmayan alan veya metin değil" for a, d in belge.items()
                    if a not in BELGE_ALANLARI or not isinstance(d, str)]
        hatalar += [f"{no}.belge.{a}: kişi adı yazılmaz, unvan yazın"
                    for a in ("hazirlayan", "kontrol_eden", "onaylayan")
                    if not _bos(belge.get(a)) and hafiza._kisi_adi_mi(belge[a])]

    kpiler = s.get("kpi")
    if not isinstance(kpiler, list) or not kpiler:
        hatalar.append(f"{no}.kpi: en az {KPI_SAYISI[0]} KPI olmalı")
        return hatalar
    if not KPI_SAYISI[0] <= len(kpiler) <= KPI_SAYISI[1]:
        hatalar.append(f"{no}.kpi: {KPI_SAYISI[0]}–{KPI_SAYISI[1]} KPI olmalı ({len(kpiler)} var)")
    turler = {k.get("tur") for k in kpiler if isinstance(k, dict) and isinstance(k.get("tur"), str)}
    hatalar += [f"{no}.kpi: en az 1 '{t}' türünde gösterge olmalı" for t in KPI_TURLERI if t not in turler]
    return hatalar + _kpi_hatalari(kpiler, no)


def surecleri_yukle(proje_koku: str | os.PathLike[str], profil: dict[str, Any]) -> list[dict[str, Any]]:
    """Profildeki surec dizinini okur; dosyalari dogrular ve dizin sirasiyla doner.

    Surec kaydi yoksa bos liste. Herhangi bir hata varsa hepsini iceren ValueError.
    """
    dizin = profil.get("surecler") or []
    if not isinstance(dizin, list):
        raise ValueError("surecler: liste olmalı")
    hatalar: list[str] = []
    surecler: list[dict[str, Any]] = []
    for kayit in dizin:
        no = str(kayit.get("no", "")) if isinstance(kayit, dict) else ""
        if not hafiza.SUREC_NO_RE.fullmatch(no):
            hatalar.append(f"surecler: geçersiz süreç no '{no}'")
            continue
        yol = os.path.join(os.fspath(proje_koku), "00_HAFIZA", "surecler", f"{no}.json")
        try:
            s = surec_oku(yol)
        except FileNotFoundError:
            hatalar.append(f"{no}: süreç dosyası yok (00_HAFIZA/surecler/{no}.json)")
            continue
        except (OSError, ValueError) as exc:
            hatalar.append(f"{no}: süreç dosyası okunamadı: {exc}")
            continue
        bulunan = surec_dogrula(s)
        hatalar += bulunan
        hatalar += [f"{no}.{a}: profil dizini ('{kayit.get(a)}') ile süreç dosyası ('{s.get(a)}') farklı"
                    for a in ("no", "ad", "tur", "sahip_rol", "kart") if kayit.get(a) != s.get(a)]
        if not bulunan:
            surecler.append(s)
    bilinen = {k.get("no") for k in dizin if isinstance(k, dict)}
    for s in surecler:
        for alan in ("onceki", "sonraki"):
            hatalar += [f"{s['no']}.{alan}: {x} profilde yok" for x in s.get(alan, []) if x not in bilinen]
    if hatalar:
        raise ValueError("\n".join(hatalar))
    return surecler


def standart_adi(kod: str) -> str:
    """'iso-27001' -> 'ISO/IEC 27001'."""
    return STANDART_ADI.get(kod, kod.replace("iso-", "ISO "))


def madde_metni(atiflar: list[str]) -> str:
    """['iso-9001:8.5.1', 'iso-9001:9.1.1'] -> '9001: 8.5.1, 9.1.1'."""
    grup: dict[str, list[str]] = {}
    for a in atiflar:
        std, madde = a.split(":", 1)
        grup.setdefault(std.removeprefix("iso-"), []).append(madde)
    return "; ".join(f"{std}: {', '.join(m)}" for std, m in grup.items())


def kpi_durumu(kpi: dict[str, Any], deger: float | None) -> str:
    """Olcumun durumu. Olculmemis deger (None) sifir sayilmaz."""
    if deger is None:
        return "Ölçüm yok"
    isaret = 1 if kpi["yon"] == "Yüksek iyi" else -1
    if deger * isaret >= kpi["hedef"] * isaret:
        return "Hedefte"
    return "Uyarı" if deger * isaret >= kpi["uyari"] * isaret else "Hedef dışı"


def hedef_metni(kpi: dict[str, Any], alan: str, dil: str = "tr") -> str:
    """Hedef veya uyari sinirini okunur yazar: '≥ %95', '≤ 30 dakika', '%100'."""
    sayi = f"{kpi[alan]:g}"
    if dil == "tr":
        sayi = sayi.replace(".", ",")
    yuzde = kpi["birim"] == "%"
    metin = (f"%{sayi}" if dil == "tr" else f"{sayi}%") if yuzde else f"{sayi} {kpi['birim']}"
    if yuzde and kpi["yon"] == "Yüksek iyi" and kpi[alan] == 100:
        return metin
    if kpi["yon"] == "Düşük iyi" and kpi[alan] == 0:
        return metin
    return f"{'≥' if kpi['yon'] == 'Yüksek iyi' else '≤'} {metin}"


def main(argv: list[str] | None = None) -> int:
    hafiza._utf8_konsol()
    arg = sys.argv[1:] if argv is None else list(argv)
    if len(arg) < 2 or arg[0] not in ("dogrula", "proje"):
        print("HATA: kullanım: surec.py dogrula <surec.json> ... | proje <proje_profili.json>", file=sys.stderr)
        return 1
    try:
        if arg[0] == "proje":
            n = len(surecleri_yukle(hafiza.proje_koku(arg[1]), hafiza.profil_oku(arg[1])))
            print(f"OK: {n} süreç geçerli.")
            return 0
        hatalar = [h for yol in arg[1:] for h in surec_dogrula(surec_oku(yol))]
    except (OSError, ValueError) as exc:
        hatalar = str(exc).splitlines()
    for h in hatalar:
        print(f"HATA: {h}", file=sys.stderr)
    if not hatalar:
        print(f"OK: {len(arg) - 1} süreç geçerli.")
    return 2 if hatalar else 0


if __name__ == "__main__":
    raise SystemExit(main())
