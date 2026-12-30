#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
kpi_takip.py — Hedef ve KPI Takibi (YS-FR-06) dosyasini surec tanimlarindan uretir.

Gosterge tanimi surec dosyasindan gelir; kullanici yalniz olcum degerini ve eylem
planini yazar. Yeniden uretimde bunlar korunur: olcum KPI numarasini izler, eski
yillarin sayfalari kalir. Olcumu olan bir KPI surecten silinmisse dosya degismez.

Kullanim:
    python kpi_takip.py <proje_profili.json> --cikti <klasor> [--yil 2027]

Cikis kodlari: 0 tamam, 1 kullanim hatasi, 2 uretim hatasi
"""
from __future__ import annotations

import argparse
import datetime
import os
import re
import sys
from typing import Any

import hafiza
import surec
import ys_dil
import ys_kimlik
from ys_xlsx import BASLIK_SATIRI, ILK_VERI, YSKayit, dosya_adi, standart_yilli

KOD, AD = "YS-FR-06", "Hedef ve KPI Takibi"
AYLAR = ("Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara")
EYLEM_SUTUNLARI = ("KPI No", "Faaliyet", "Sorumlu", "Gerekli Kaynak", "Termin", "Durum", "Değerlendirme")
_BOS_KPI, _BOS_EYLEM = 20, 30
_OLCUM_SAYFA_RE = re.compile(r"(\d{4})$")


def _dolu(deger: Any) -> bool:
    return deger is not None and str(deger).strip() != ""


def _eski_veri(yol: str, dil: str) -> tuple[dict[int, dict[str, list]], list[list]]:
    """Var olan dosyadan ({yil: {KPI no: 12 aylik deger}}, eylem satirlari)."""
    from openpyxl import load_workbook

    wb = load_workbook(yol)
    onek, eylem_adi, ilk_ay = (ys_dil.etiket(x, dil) for x in ("Ölçüm", "Eylem Planı", "Oca"))
    olcumler: dict[int, dict[str, list]] = {}
    eylemler: list[list] = []
    for ws in wb.worksheets:
        m = _OLCUM_SAYFA_RE.search(ws.title)
        if ws.title.startswith(onek) and m:
            basliklar = [c.value for c in ws[BASLIK_SATIRI]]
            if ilk_ay not in basliklar:
                raise ValueError(f"{os.path.basename(yol)} [{ws.title}]: ay sütunları bulunamadı; dosya değiştirilmedi")
            ay = basliklar.index(ilk_ay)
            satirlar = ws.iter_rows(min_row=ILK_VERI, values_only=True)
            olcumler[int(m.group(1))] = {
                str(s[0]).strip(): list(s[ay:ay + 12]) for s in satirlar
                if any(_dolu(x) for x in s[ay:ay + 12])}
        elif ws.title == eylem_adi:
            eylemler = [list(s[:len(EYLEM_SUTUNLARI)]) for s in ws.iter_rows(min_row=ILK_VERI, values_only=True)
                        if any(_dolu(x) for x in s)]
    return olcumler, eylemler


def _durum_formulu() -> str:
    def yon(isaret: str) -> str:
        return (f'IF([Son]{{r}}{isaret}[Hedef]{{r}},"Hedefte",'
                f'IF([Son]{{r}}{isaret}[Uyarı sınırı]{{r}},"Uyarı","Hedef dışı"))')
    return f'=IF([Son]{{r}}="","Ölçüm yok",IF([Yön]{{r}}="Yüksek iyi",{yon(">=")},{yon("<=")}))'


def _egilim_formulu() -> str:
    aylar = "[Oca]{r}:[Ara]{r}"
    onceki = f"LOOKUP(9E+99,[Oca]{{r}}:INDEX({aylar},MATCH(9E+99,{aylar})-1))"
    return (f'=IF(COUNT({aylar})<2,"—",IF([Son]{{r}}={onceki},"→ Aynı",'
            f'IF(([Son]{{r}}>{onceki})=([Yön]{{r}}="Yüksek iyi"),"▲ İyileşti","▼ Kötüleşti")))')


def uret(profil: dict[str, Any], surecler: list[dict[str, Any]], yol: str, yil: int,
         logo: str | None = None, **kimlik: str) -> str:
    """YS-FR-06 dosyasini uretir. yol varsa olcumler ve eylem plani korunur.

    surecler bossa kullanicinin elle dolduracagi bos sablon uretir; var olan dosyanin
    uzerine bos sablon yazmaz. kimlik: tarih, revizyon, hazirlayan, onaylayan ...
    """
    dil, _ = ys_dil.profil_dili(profil)
    olcumler: dict[int, dict[str, list]] = {}
    eylemler: list[list] = []
    if os.path.exists(yol):
        if not surecler:
            raise ValueError(f"{os.path.basename(yol)}: süreç tanımı yok; var olan dosya değiştirilmedi")
        olcumler, eylemler = _eski_veri(yol, dil)
    kpiler = [(s, k) for s in surecler for k in s["kpi"]]
    bilinen = {k["no"] for _, k in kpiler}
    sahipsiz = sorted({no for yillik in olcumler.values() for no in yillik} - bilinen)
    if sahipsiz:
        raise ValueError(f"{os.path.basename(yol)}: ölçümü olan gösterge süreçlerde yok: {', '.join(sahipsiz)}. "
                         "Göstergeyi sürece geri ekleyin veya ölçümünü önce arşivleyin; dosya değiştirilmedi")

    firma = profil.get("firma") or {}
    standartlar = standart_yilli(profil.get("standartlar") or [])
    kapsam = hafiza.profil_kapsam_metni(profil) if dil == "tr" else (profil.get("kapsam") or {}).get("metin_en")
    if kapsam:
        kimlik.setdefault("kapsam", kapsam)
    k = YSKayit(kurulus=firma.get("unvan", ""), ad=AD, kod=KOD, dil=dil, logo=logo,
                palet=ys_kimlik.profil_paleti(profil), standart=standartlar, **kimlik)
    k.bilgi_sayfasi(
        aciklama="Süreç göstergelerinin tanımı, ölçümü ve hedefe göre durumu (Madde 6.2 ve 9.1).",
        kullanim_notu="Tanımlar süreç dosyalarından gelir. Yalnız ölçüm sayfasındaki ay sütunlarına ve "
                      "Eylem Planı sayfasına yazılır. Ölçülmeyen ay boş bırakılır; sıfır yazılmaz.")
    # Girilen degerler (ad, formul, rol) surec dosyasinin dilindedir; yalniz secenekler cevrilir.
    d = lambda metin: ys_dil.deger(metin, dil)  # noqa: E731
    e = lambda metin: ys_dil.etiket(metin, dil)  # noqa: E731
    k.sayfa("Tanımlar",
            ["KPI No", "Süreç", "Gösterge", "Tür", "Formül", "Birim", "Yön", "Hedef", "Uyarı sınırı",
             "Başlangıç değeri", "Sıklık", "Veri kaynağı", "Sorumlu", "Madde", "Hedef onayı"],
            genislikler=[11, 22, 28, 12, 38, 9, 12, 9, 9, 18, 10, 20, 24, 20, 11],
            listeler={"Tür": surec.KPI_TURLERI, "Yön": surec.KPI_YONLERI, "Hedef onayı": ["Onaylı", "Öneri"]},
            bos_satir=len(kpiler) or _BOS_KPI)
    k.degerleri_yaz("Tanımlar", [
        [x["no"], f"{s['no']} {s['ad']}", x["ad"], d(x["tur"]), x["formul"], d(x["birim"]), d(x["yon"]),
         x["hedef"], x["uyari"],
         x["baslangic"] if x.get("baslangic") is not None else f"{e('[DOLDURULACAK]')[:-1]}: {e('ilk ölçüm')}]",
         d(x["siklik"]), x["kaynak"], x["sorumlu"], surec.madde_metni(x["madde"]),
         e("Onaylı" if x.get("hedef_onay") else "Öneri")] for s, x in kpiler])

    aylar = list(AYLAR)
    kaynak = {"KPI No": "A", "Süreç": "B", "Gösterge": "C", "Yön": "G", "Hedef": "H", "Uyarı sınırı": "I"}
    for y in sorted({yil, *olcumler}, reverse=True):
        ad = f"Ölçüm {y}"
        k.sayfa(ad, ["KPI No", "Süreç", "Gösterge", "Yön", "Hedef", "Uyarı sınırı", *aylar, "Son", "Durum", "Eğilim"],
                genislikler=[11, 22, 28, 11, 9, 9] + [7] * 12 + [9, 13, 14],
                formuller={**{b: f'=IF(Tanımlar!{h}{{r}}="","",Tanımlar!{h}{{r}})' for b, h in kaynak.items()},
                           "Son": '=IF(COUNT([Oca]{r}:[Ara]{r})=0,"",LOOKUP(9E+99,[Oca]{r}:[Ara]{r}))',
                           "Durum": _durum_formulu(), "Eğilim": _egilim_formulu()},
                durum_sutunu="Durum", bos_satir=len(kpiler) or _BOS_KPI)
        if kpiler:      # KPI numarasi sabit yazilir: yeniden uretimde olcumun kime ait oldugu okunur
            k.degerleri_yaz(ad, [[x["no"]] for _, x in kpiler])
        for i, (_, x) in enumerate(kpiler):
            for j, deger in enumerate(olcumler.get(y, {}).get(x["no"], [])):
                k.hucre(ad, i, aylar[j], deger)

    olcum = f"'Ölçüm {yil}'!"
    durum_harf, surec_harf = "T", "B"
    son = ILK_VERI + max(len(kpiler), _BOS_KPI) - 1

    def say(durum: str) -> str:
        return (f'=IF([Süreç]{{r}}="","",COUNTIFS({olcum}${surec_harf}${ILK_VERI}:${surec_harf}${son},[Süreç]{{r}},'
                f'{olcum}${durum_harf}${ILK_VERI}:${durum_harf}${son},"{durum}"))')

    k.sayfa("Süreç Özeti", ["Süreç", "Süreç sahibi", *surec.DURUMLAR], bos_satir=len(surecler) or 10,
            genislikler=[32, 28, 13, 13, 13, 13], formuller={x: say(x) for x in surec.DURUMLAR})
    k.degerleri_yaz("Süreç Özeti", [[f"{s['no']} {s['ad']}", s["sahip_rol"]] for s in surecler])
    k.sayfa("Eylem Planı", list(EYLEM_SUTUNLARI), bos_satir=len(eylemler) + _BOS_EYLEM,
            genislikler=[11, 48, 26, 26, 13, 13, 40],
            listeler={"Durum": ["Açık", "Devam", "Tamamlandı", "Gecikti"]}, durum_sutunu="Durum")
    k.degerleri_yaz("Eylem Planı", eylemler)
    k.tarih_bicimi("Eylem Planı", ["Termin"])
    return k.kaydet(yol)


def uretec(bilgi: dict[str, Any], yol: str) -> str:
    """Kayit ureteclerinin (kayitlar_*.py) "hedef" anahtari. Surec tanimi yoksa bos sablon uretir."""
    profil = bilgi.get("profil") or {"firma": {"unvan": bilgi.get("kurulus", "")}}
    surecler = surec.surecleri_yukle(bilgi["proje_koku"], profil) if bilgi.get("proje_koku") else []
    if not surecler and os.path.exists(yol):
        print(f"UYARI: süreç tanımı yok; var olan {os.path.basename(yol)} değiştirilmedi", file=sys.stderr)
        return yol
    yil = str(bilgi.get("tarih") or "")[:4]
    kimlik = {a: bilgi[a] for a in ("tarih", "revizyon", "hazirlayan", "kontrol_eden", "onaylayan", "kapsam")
              if bilgi.get(a)}
    return uret(profil, surecler, yol, int(yil) if yil.isdigit() else datetime.date.today().year,
                bilgi.get("logo"), **kimlik)


class _ArgParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        print(f"HATA: {message}", file=sys.stderr)
        raise SystemExit(1)


def main(argv: list[str] | None = None) -> int:
    hafiza._utf8_konsol()
    ap = _ArgParser(description="Hedef ve KPI Takibi dosyasını süreç tanımlarından üretir.")
    ap.add_argument("profil", help="proje_profili.json")
    ap.add_argument("--cikti", required=True, help="Dosyanın yazılacağı klasör")
    ap.add_argument("--yil", type=int, default=datetime.date.today().year, help="Ölçüm yılı (varsayılan: bu yıl)")
    for alan in ("tarih", "revizyon", "hazirlayan", "onaylayan"):
        ap.add_argument(f"--{alan}", default="")
    a = ap.parse_args(argv)
    try:
        profil = hafiza.profil_oku(a.profil)
        kok = hafiza.proje_koku(a.profil)
        surecler = surec.surecleri_yukle(kok, profil)
        dil, _ = ys_dil.profil_dili(profil)
        kimlik = {x: getattr(a, x) for x in ("tarih", "revizyon", "hazirlayan", "onaylayan") if getattr(a, x)}
        logo = hafiza.profil_yolu_coz((profil.get("kurumsal_kimlik") or {}).get("logo"), kok)
        yol = uret(profil, surecler, os.path.join(a.cikti, dosya_adi(f"{KOD} {AD}.xlsx", dil)), a.yil, logo, **kimlik)
    except (OSError, ValueError) as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 2
    print(f"TAMAM: {len(surecler)} süreç -> {yol}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
