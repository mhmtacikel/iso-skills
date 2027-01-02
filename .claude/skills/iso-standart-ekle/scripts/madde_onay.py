"""Madde, zorunlu bilgi ve terim listesini kullanıcı onayına çıkarır ve kararı okur.

python madde_onay.py yaz  <liste.json> <Madde Onayı.xlsx>
python madde_onay.py oku  <liste.json> <Madde Onayı.xlsx>   kararı okur; onaysa <liste>.onay.json yazar
python madde_onay.py sohbet <liste.json> <Madde Onayı.xlsx>  kullanıcı onayı sohbette verdiyse; karar hücresi boş olabilir
python madde_onay.py durum <liste.json>                     onay bugünkü listeye mi ait
Çıkış: 0 onaylı (yaz: yazıldı), 1 kullanım veya dosya hatası, 2 onay yok ya da düzeltme var.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import sys
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

KARARLAR = ("Onaylıyorum", "Düzeltmelerim var")
DUZELTME = "Düzeltmeniz (yalnız gerekiyorsa)"
KARAR_SAYFASI, KARAR_HUCRESI = "Karar", "B9"
# sayfa: (listedeki alan, [(başlık, anahtar, genişlik)])
SAYFALAR = {
    "Maddeler": ("maddeler", [("Madde", "no", 9), ("Başlık", "ad", 30), ("İngilizce başlık", "ad_en", 30),
                              ("Standart ne istiyor (kendi sözümüzle)", "gerek", 75)]),
    "Belge ve kayıtlar": ("zorunlular", [("Madde", "madde", 9), ("Yazılı olması gereken bilgi", "bilgi", 45),
                                         ("Türü", "tur", 11), ("Sette karşılığı", "karsilik", 55)]),
    "Terimler": ("terimler", [("İngilizce terim", "en", 40), ("Kullanacağımız karşılık", "tr", 34),
                              ("Kısaltma", "kisa", 13)]),
}


def liste_oku(yol: Path) -> dict:
    veri = json.loads(yol.read_text(encoding="utf-8-sig"))
    for alan, sutunlar in SAYFALAR.values():
        if not veri.get(alan):
            raise ValueError(f"{yol.name}: '{alan}' boş veya yok")
        for i, satir in enumerate(veri[alan], 1):
            eksik = [a for _, a, _ in sutunlar if not satir.get(a) and a != "kisa"]
            if eksik:
                raise ValueError(f"{yol.name}: {alan} {i}. satırda eksik: {', '.join(eksik)}")
    nolar = [m["no"] for m in veri["maddeler"]]
    if len(nolar) != len(set(nolar)):
        raise ValueError(f"{yol.name}: madde numarası yineleniyor")
    yabanci = {z["madde"] for z in veri["zorunlular"]} - set(nolar)
    if yabanci:
        raise ValueError(f"{yol.name}: madde listesinde olmayan atıf: {', '.join(sorted(yabanci))}")
    return veri


def ozet(veri: dict) -> str:
    return hashlib.sha256(json.dumps(veri, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def onay_yolu(liste: Path) -> Path:
    return liste.with_name(liste.stem + ".onay.json")


def onayli_mi(liste: Path) -> bool:
    yol = onay_yolu(liste)
    return yol.is_file() and json.loads(yol.read_text(encoding="utf-8")).get("ozet") == ozet(liste_oku(liste))


def yaz(liste: Path, hedef: Path) -> None:
    veri = liste_oku(liste)
    if hedef.exists():
        raise ValueError(f"{hedef.name} zaten var; içinde notunuz olabilir, başka ad verin")
    kitap = Workbook()
    ws = kitap.active
    ws.title = KARAR_SAYFASI
    ws.column_dimensions["A"].width, ws.column_dimensions["B"].width = 24, 90
    satirlar = [(f"{veri['standart']}: madde ve belge onayı", None), (None, None),
                ("Ne yapacaksınız", "Üç sayfaya bakın. Yanlış veya eksik bulduğunuz satırın son sütununa düzeltmenizi yazın."),
                ("", "Eksik madde veya belge varsa sayfanın altına yeni satır ekleyin."),
                ("", "Bitince aşağıdaki kararı seçip dosyayı kaydedin."),
                ("Belge / Kayıt / Öneri", "Belge: güncel tutulur. Kayıt: saklanır. Öneri: standart yazılı olmasını "
                 "istemez, biz eklemeyi öneriyoruz."), ("Neden önemli", "Onaylamadığınız hiçbir satır sete girmez."),
                (None, None), ("Kararınız", None)]
    for satir in satirlar:
        ws.append(satir)
    ws["A1"].font = Font(bold=True, size=14)
    for r in range(3, 10):
        ws.cell(r, 1).font = Font(bold=True)
        ws.cell(r, 2).alignment = Alignment(wrap_text=True, vertical="top")
    ws[KARAR_HUCRESI].fill = PatternFill("solid", fgColor="FFF2CC")
    secim = DataValidation(type="list", formula1=f'"{",".join(KARARLAR)}"', allow_blank=True)
    ws.add_data_validation(secim)
    secim.add(KARAR_HUCRESI)
    cizgi = Border(*[Side(style="thin", color="BFBFBF")] * 4)
    for ad, (alan, sutunlar) in SAYFALAR.items():
        ws = kitap.create_sheet(ad)
        ws.append([b for b, _, _ in sutunlar] + [DUZELTME])
        for satir in veri[alan]:
            ws.append([satir.get(a) or None for _, a, _ in sutunlar])
        for i, en in enumerate([g for _, _, g in sutunlar] + [42], 1):
            ws.column_dimensions[ws.cell(1, i).column_letter].width = en
        for satir in ws.iter_rows(min_row=1, max_row=ws.max_row, max_col=len(sutunlar) + 1):
            for h in satir:
                h.border, h.alignment = cizgi, Alignment(wrap_text=True, vertical="top")
                h.number_format = "@"
                if h.row == 1:
                    h.font, h.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="1F4E79")
                elif h.column == len(sutunlar) + 1:
                    h.fill = PatternFill("solid", fgColor="FFF2CC")
        ws.freeze_panes = "A2"
        ws.page_setup.orientation, ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = "landscape", 1, 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
    kitap.save(hedef)


def oku(liste: Path, dosya: Path) -> tuple[str, list[str]]:
    """(karar, düzeltmeler). Değişen, silinen ve eklenen satır da düzeltme sayılır."""
    veri, kitap = liste_oku(liste), load_workbook(dosya, data_only=True)
    karar = str(kitap[KARAR_SAYFASI][KARAR_HUCRESI].value or "").strip()
    notlar: list[str] = []
    for ad, (alan, sutunlar) in SAYFALAR.items():
        n = len(sutunlar)
        kalan = [tuple(str(s.get(a) or "") for _, a, _ in sutunlar) for s in veri[alan]]
        for r, hucreler in enumerate(kitap[ad].iter_rows(min_row=2, values_only=True), 2):
            degerler = tuple(str(h if h is not None else "").strip() for h in (*hucreler, *[None] * (n + 1))[:n + 1])
            if not any(degerler):
                continue
            satir, notu = degerler[:n], degerler[n]
            if satir in kalan:
                kalan.remove(satir)
            else:
                notlar.append(f"{ad}, satır {r}: metin değişmiş veya yeni eklenmiş: {' | '.join(satir)}")
            if notu:
                notlar.append(f"{ad}, satır {r} ({satir[0]}): {notu}")
        notlar += [f"{ad}: listede olan satır dosyada yok veya değişmiş: {' | '.join(s[:2])}" for s in kalan]
    return karar, notlar


def main(argv: list[str]) -> int:
    for akim in (sys.stdout, sys.stderr):
        akim.reconfigure(encoding="utf-8", errors="replace")
    if len(argv) != {"yaz": 3, "oku": 3, "sohbet": 3, "durum": 2}.get(argv[0] if argv else "", -1):
        print(__doc__, file=sys.stderr)
        return 1
    liste = Path(argv[1])
    try:
        if argv[0] == "yaz":
            yaz(liste, Path(argv[2]))
            print(f"yazıldı: {argv[2]}")
            return 0
        if argv[0] == "durum":
            tamam = onayli_mi(liste)
            print("onaylı" if tamam else "onay yok veya liste onaydan sonra değişti")
            return 0 if tamam else 2
        karar, notlar = oku(liste, Path(argv[2]))
        for n in notlar:
            print(n)
        sohbette = argv[0] == "sohbet" and not karar
        if notlar or not (karar == KARARLAR[0] or sohbette):
            print(f"onay yazılmadı; karar: {karar or 'boş'}, düzeltme: {len(notlar)}")
            return 2
        kayit = {"ozet": ozet(liste_oku(liste)), "tarih": datetime.date.today().isoformat(),
                 "yer": "sohbet" if sohbette else "dosya"}
        onay_yolu(liste).write_text(json.dumps(kayit, indent=1) + "\n", encoding="utf-8")
        print("onay kaydedildi")
        return 0
    except (OSError, ValueError, KeyError) as e:
        print(f"HATA: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
