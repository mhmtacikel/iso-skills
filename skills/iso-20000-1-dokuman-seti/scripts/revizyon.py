#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mevcut belgelere karar planlar ve profili revizyon onayindan uygular."""
from __future__ import annotations

import datetime
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

_BU_KLASOR = os.path.dirname(os.path.abspath(__file__))
if _BU_KLASOR not in sys.path:
    sys.path.insert(0, _BU_KLASOR)

import gap_analizi
import hafiza
import on_bilgi
import ys_kimlik
from ys_xlsx import YSKayit

BELGE_DOSYASI = os.path.join("00_HAFIZA", "mevcut_belgeler.json")
GAP_DOSYASI = os.path.join("00_HAFIZA", "gap.json")
REVIZYON_KLASORU = os.path.join("00_HAFIZA", "revizyon")
YONTEMLER = ("koru", "yerinde", "yeniden", "iptal")
KARARLAR = gap_analizi.KARARLAR
OKUNAMADI_ENGEL = "okunamadı; okunabilir kopya isteyin"
EXCEL_ENGEL = "Excel aktarımı 4.6.1'de; düzeltme elle yapılır"
HEDEF_ENGEL = "hedef yok; yeni belgenin üretim kodunu yazın (ör. YS-PR-04)"
_TARIH_ISO_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _metin(deger: Any) -> str:
    return deger.strip() if isinstance(deger, str) else ""


def _dosya_uzanti(ad: Any) -> str:
    return Path(_metin(ad)).suffix.lower()


def _json_liste(yol: Path, ad: str) -> list[dict[str, Any]]:
    """Nesne listesi okur; dosya yoksa bos liste."""
    if not yol.is_file():
        return []
    try:
        veri = json.loads(yol.read_text(encoding="utf-8-sig"))
    except ValueError as exc:
        raise ValueError(f"{ad} okunamadı: {exc}") from exc
    if not isinstance(veri, list) or not all(isinstance(x, dict) for x in veri):
        raise ValueError(f"{ad}: nesnelerden oluşan liste olmalı")
    return veri


def _kayit(proje: str | os.PathLike[str]) -> list[dict[str, Any]]:
    return _json_liste(Path(proje) / BELGE_DOSYASI, BELGE_DOSYASI)


def _kayit_yaz(proje: str | os.PathLike[str], kayit: list[dict[str, Any]]) -> None:
    on_bilgi._json_yaz(Path(proje) / BELGE_DOSYASI, kayit)


def _profil(proje: str | os.PathLike[str]) -> dict[str, Any]:
    return on_bilgi._profil(proje)


def _profil_yaz(proje: str | os.PathLike[str], profil: dict[str, Any]) -> None:
    on_bilgi._json_yaz(on_bilgi._profil_yolu(proje), profil)


def _son_kod(belge: dict[str, Any]) -> str:
    return _metin(belge.get("yeni_kod")) or _metin(belge.get("kod"))


def _kod_karsilastirma(deger: Any) -> str:
    return _metin(deger).replace(".", "-").upper()


def _gecerli_hedef(deger: Any) -> bool:
    return isinstance(deger, str) and bool(hafiza.DOKUMAN_KOD_RE.fullmatch(deger.strip()))


def degisiklik_dosyalari(proje: str | os.PathLike[str]) -> list[tuple[Path, dict[str, Any]]]:
    """00_HAFIZA/revizyon altindaki degisiklik listeleri; iz ve elle dosyalari girmez."""
    sonuc = []
    for yol in sorted((Path(proje) / REVIZYON_KLASORU).glob("*.json")):
        try:
            veri = json.loads(yol.read_text(encoding="utf-8-sig"))
        except ValueError as exc:
            raise ValueError(f"{yol.name} okunamadı: {exc}") from exc
        if not isinstance(veri, dict) or "degisiklikler" not in veri:
            continue
        if not isinstance(veri["degisiklikler"], list):
            raise ValueError(f"{yol.name}: degisiklikler liste olmalı")
        sonuc.append((yol, veri))
    return sonuc


def _dosya_adi(yol: Any) -> str:
    return re.split(r"[\\/]", _metin(yol))[-1].casefold()


def _degisiklik_sayisi(belge: dict[str, Any], dosyalar: list[dict[str, Any]], gap: list[dict[str, Any]]) -> int:
    """Degisiklik listesi varsa satir sayisi (once dosya adi, sonra kod esler), yoksa bagli GAP satirlari."""
    ad, kod = _dosya_adi(belge.get("yol") or belge.get("dosya")), _kod_karsilastirma(belge.get("kod"))
    for eslesir in (lambda d: ad and _dosya_adi(d.get("yol")) == ad,
                    lambda d: kod and not d.get("yol") and _kod_karsilastirma(d.get("kod")) == kod):
        for d in dosyalar:
            if eslesir(d):
                return len(d["degisiklikler"])
    return len(gap)


def _gap_baglantilari(belge: dict[str, Any], gap: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Belgenin maddesine veya koduna bagli "Yok" ve "Kismen" GAP satirlari."""
    maddeler, kod = set(belge.get("maddeler") or []), _kod_karsilastirma(belge.get("kod"))
    return [x for x in gap if x.get("durum") in ("Kısmen", "Yok")
            and (f"{x.get('std')}:{x.get('madde')}" in maddeler
                 or (kod and kod in map(_kod_karsilastirma, x.get("dokuman") or [])))]


def yontem_oner(belge: dict, degisiklik_sayisi: int) -> str:
    if not isinstance(belge, dict):
        return "yeniden"
    karar = _metin(belge.get("karar"))
    dosya = _metin(belge.get("dosya")).lower()
    uzanti = Path(dosya).suffix

    if karar == "Koru":
        eski = _metin(belge.get("kod"))
        yeni = _metin(belge.get("yeni_kod"))
        if yeni and eski and yeni != eski and uzanti == ".docx":
            return "yerinde"
        if yeni and eski and yeni != eski:
            return "yeniden"
        return "koru"
    if karar == "İptal önerisi":
        return "iptal"
    if karar == "Birleştir":
        return "yeniden"
    if karar == "Revize et":
        if uzanti == ".docx" and degisiklik_sayisi <= 10:
            return "yerinde"
        return "yeniden"
    return "yeniden"


def _satirlar(proje: str | os.PathLike[str]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    kayit = _kayit(proje)
    dosyalar = [v for _, v in degisiklik_dosyalari(proje)]
    gap = _json_liste(Path(proje) / GAP_DOSYASI, GAP_DOSYASI)
    satirlar: list[dict[str, Any]] = []
    for belge in kayit:
        dosya = _metin(belge.get("dosya"))
        mevcut_kod = _metin(belge.get("kod"))
        karar = _metin(belge.get("karar"))
        okundu = belge.get("okundu") is True
        gap_satirlar = _gap_baglantilari(belge, gap)
        method = yontem_oner(belge, _degisiklik_sayisi(belge, dosyalar, gap_satirlar))
        elle = _metin(belge.get("yontem"))
        uzanti = _dosya_uzanti(dosya)
        if uzanti in (".xlsx", ".xlsm") and karar in ("Revize et", "Birleştir"):
            method = "koru"
        elif elle in YONTEMLER:
            if uzanti in (".xlsx", ".xlsm") and elle == "yerinde":
                method = "koru"
            elif elle == "yerinde" and uzanti != ".docx":
                method = "yeniden"
            else:
                method = elle

        engel = ""
        durduran = False
        if not okundu:
            engel = OKUNAMADI_ENGEL
        elif uzanti in (".xlsx", ".xlsm") and karar in ("Revize et", "Birleştir"):
            engel = EXCEL_ENGEL
        if okundu and not karar:
            engel = "kararı boş okunmuş belge"
            durduran = True

        hedef = ""
        if okundu and method == "yeniden":
            hedef = _metin(belge.get("hedef")) or _metin(belge.get("yeni_kod"))
            if not _gecerli_hedef(hedef):
                hedef, engel, durduran = "", engel if durduran else HEDEF_ENGEL, True

        madde = ", ".join(dict.fromkeys(f"{x.get('std')}:{x.get('madde')}" for x in gap_satirlar)) \
            or ", ".join(str(x) for x in belge.get("maddeler") or [])
        gerekce = _metin(belge.get("gerekce"))
        gap_isleri = list(dict.fromkeys(
            _metin(s.get("yapilacak")) for s in gap_satirlar if _metin(s.get("yapilacak"))
        ))
        yapilacak = "; ".join(x for x in (gerekce, *gap_isleri) if x)
        satirlar.append({
            "Belge": dosya,
            "Mevcut Kod": mevcut_kod,
            "Karar": karar,
            "Yöntem": method,
            "Yapılacak Değişiklik": yapilacak,
            "Madde": madde,
            "Yeni Kod": _metin(belge.get("yeni_kod")),
            "Hedef": hedef,
            "Engel": engel,
            "_durduran_engel": durduran,
            "_okundu": okundu,
            "_kayit": belge,
        })

    aktif = [s for s in satirlar if s["_okundu"] and s["Yöntem"] != "iptal"]
    for alan in ("hedef", "son"):           # ayni uretim kodu, sonra firmadaki ayni son kod
        gruplar: dict[str, list[dict[str, Any]]] = {}
        for s in aktif:
            kod = _kod_karsilastirma(s["Hedef"] if alan == "hedef" else s["Yeni Kod"] or s["Mevcut Kod"])
            if kod:
                gruplar.setdefault(kod, []).append(s)
        for kod, grup in gruplar.items():
            hata = _ortaklik_hatasi(kod, grup) if len(grup) > 1 else ""
            for s in grup if hata else []:
                if hata not in s["Engel"]:
                    s["Engel"] = "; ".join(x for x in (s["Engel"], hata) if x)
                s["_durduran_engel"] = True
    return satirlar, kayit


def _ortaklik_hatasi(kod: str, grup: list[dict[str, Any]]) -> str:
    """Birden cok belge ancak tek hedefte birlestiriliyorsa ayni kodu paylasabilir."""
    if not (all(s["Yöntem"] == "yeniden" for s in grup) and any(s["Karar"] == "Birleştir" for s in grup)
            and len({_kod_karsilastirma(s["Hedef"]) for s in grup}) == 1):
        return f"kod çakışması: {kod}; belgelerden birine başka kod verin"
    if len({_kod_karsilastirma(s["Yeni Kod"] or s["Mevcut Kod"]) for s in grup}) > 1:
        return "birleştirmede hangi kod kullanılacak; hepsine aynı yeni_kod değerini yazın"
    return ""


def _yeni_yol(kok: Path, ad: str, uzanti: str) -> Path:
    kok.mkdir(parents=True, exist_ok=True)
    yol = kok / f"{ad}{uzanti}"
    n = 2
    while yol.exists():
        yol = kok / f"{ad} ({n}){uzanti}"
        n += 1
    return yol


def plan(proje: str | os.PathLike[str]) -> Path:
    profil = _profil(proje)
    satirlar, _ = _satirlar(proje)
    k = YSKayit(
        kurulus=(profil.get("firma") or {}).get("unvan", ""),
        ad="Revizyon Planı",
        kod="",
        standart="",
        tarih=datetime.date.today().isoformat(),
        palet=ys_kimlik.profil_paleti(profil),
        profil=profil,
    )
    k.bilgi_sayfasi(aciklama="Mevcut belgeler için karar, yöntem ve hedefler.",
                    kullanim_notu="Plan onaylanmadan belge üretimi yapılmaz.")
    basliklar = ["Belge", "Mevcut Kod", "Karar", "Yöntem", "Yapılacak Değişiklik",
                 "Madde", "Yeni Kod", "Hedef", "Engel"]
    k.sayfa("Revizyon Planı", basliklar,
            [[satir[x] for x in basliklar] for satir in satirlar],
            genislikler=[44, 16, 16, 12, 42, 30, 16, 16, 44])
    iptal = [[s["Belge"], s["Mevcut Kod"], s["Yapılacak Değişiklik"] or s["Engel"]]
             for s in satirlar if s["Karar"] == "İptal önerisi"]
    k.sayfa("İptal Önerilenler", ["Belge", "Mevcut Kod", "Gerekçe"], iptal,
            genislikler=[44, 16, 44])
    hedef = _yeni_yol(Path(proje) / REVIZYON_KLASORU, "Revizyon Planı", ".xlsx")
    return Path(k.kaydet(str(hedef)))


def plan_uygula(proje: str | os.PathLike[str]) -> list[str]:
    profil = _profil(proje)
    satirlar, kayit = _satirlar(proje)
    engelli = [s for s in satirlar if s["_durduran_engel"]]
    if engelli:
        raise ValueError("\n".join(
            f"{s['Belge']}: {s['Engel']}" for s in engelli
        ))

    eski_kayit = kayit
    yeni_kayit = [dict(x) for x in eski_kayit]
    degisimler: list[str] = []
    yeni_dokumanlar = [dict(x) if isinstance(x, dict) else x
                       for x in (profil.get("dokumanlar") or [])]
    mevcut_kodlar = {_kod_karsilastirma(x.get("kod")) for x in yeni_dokumanlar if isinstance(x, dict)}

    for kayit_bilgisi, satir in zip(yeni_kayit, satirlar):
        if not satir["_okundu"]:
            degisimler.append(f"atlandı: {satir['Belge']} okunamadı")
            continue
        method = satir["Yöntem"]
        hedef = _metin(satir["Hedef"])
        if kayit_bilgisi.get("yontem") != method:
            kayit_bilgisi["yontem"] = method
            degisimler.append(f"{satir['Belge']}: yöntem {method}")
        if method == "yeniden" and not _metin(kayit_bilgisi.get("hedef")) and hedef:
            kayit_bilgisi["hedef"] = hedef
            degisimler.append(f"{satir['Belge']}: hedef {hedef}")
        if method != "yeniden" and "hedef" in kayit_bilgisi:
            kayit_bilgisi.pop("hedef", None)
            degisimler.append(f"{satir['Belge']}: hedef alanı kaldırıldı")

        if method == "yeniden" and hedef:
            hedef_kod = _kod_karsilastirma(hedef)
            if hedef_kod not in mevcut_kodlar:
                son_kod = _son_kod(kayit_bilgisi)
                yeni_dokumanlar.append({
                    "kod": hedef,
                    "rev": "00",
                    "durum": "planlandi",
                    **({"firma_kodu": son_kod} if son_kod and _kod_karsilastirma(son_kod) != hedef_kod else {}),
                })
                mevcut_kodlar.add(hedef_kod)
                degisimler.append(f"{satir['Belge']}: hedef {hedef} doküman planına eklendi")
            else:
                son_kod = _son_kod(kayit_bilgisi)
                if son_kod and _kod_karsilastirma(son_kod) != hedef_kod:
                    for dok in yeni_dokumanlar:
                        if isinstance(dok, dict) and _kod_karsilastirma(dok.get("kod")) == hedef_kod:
                            if not _metin(dok.get("firma_kodu")):
                                dok["firma_kodu"] = son_kod
                                degisimler.append(f"{satir['Belge']}: firma_kodu {son_kod}")

    if yeni_kayit != eski_kayit:
        _kayit_yaz(proje, yeni_kayit)
    if yeni_dokumanlar != (profil.get("dokumanlar") or []):
        profil["dokumanlar"] = yeni_dokumanlar
        _profil_yaz(proje, profil)
    return degisimler


def k2_hatalari(profil: dict[str, Any], proje: str | os.PathLike[str]) -> list[str]:
    kok = Path(proje)
    kayit_yolu = kok / BELGE_DOSYASI
    if not kayit_yolu.is_file():
        return []
    ret: list[str] = []
    onaylar = profil.get("onaylar") if isinstance(profil.get("onaylar"), dict) else {}
    revizyon = onaylar.get("revizyon")
    if not isinstance(revizyon, str) or not _TARIH_ISO_RE.fullmatch(revizyon):
        ret.append("onaylar.revizyon: YYYY-AA-GG biçiminde geçerli tarih olmalı")
    else:
        try:
            datetime.date.fromisoformat(revizyon)
        except ValueError:
            ret.append("onaylar.revizyon: YYYY-AA-GG biçiminde geçerli tarih olmalı")

    for belge in _kayit(kok):
        dosya = _metin(belge.get("dosya")) or "adsız belge"
        if belge.get("okundu") is not True:
            continue
        method = _metin(belge.get("yontem"))
        if method not in YONTEMLER:
            ret.append(f"{dosya}: okunmuş belgede geçerli yontem alanı bulunmalı")
            continue
        uzanti = _dosya_uzanti(dosya)
        if method == "yerinde" and uzanti != ".docx":
            ret.append(f"{dosya}: yerinde yöntem yalnız .docx belgesi için geçerli")
        if method == "yeniden":
            hedef = _metin(belge.get("hedef"))
            if not hedef:
                ret.append(f"{dosya}: yeniden belgesi için hedef bulunmalı")
            elif not _gecerli_hedef(hedef):
                ret.append(f"{dosya}: hedef üretim kodu biçiminde olmalı (ör. YS-PR-04)")
    return ret


def _arg_parser() -> hafiza._ArgParser:
    ap = hafiza._ArgParser(prog="revizyon.py", description="Mevcut belge revizyon planı")
    alt = ap.add_subparsers(dest="komut", required=True)
    plan_ap = alt.add_parser("plan", help="Revizyon planı Excel dosyası üret")
    plan_ap.add_argument("--proje", required=True)
    plan_ap.add_argument("--uygula", action="store_true")
    return ap


def main(argv: list[str] | None = None) -> int:
    hafiza._utf8_konsol()
    try:
        args = _arg_parser().parse_args(argv)
        if args.komut == "plan":
            if args.uygula:
                for mesaj in plan_uygula(args.proje):
                    print(mesaj)
            yol = plan(args.proje)
            print(f"TAMAM: {yol}")
            return 0
        return 1
    except on_bilgi.ProfilYok as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 1
    except (OSError, ValueError) as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
