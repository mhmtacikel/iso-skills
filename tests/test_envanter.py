#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mevcut dokuman klasorunun envanteri (envanter.py)."""
from __future__ import annotations

import hashlib
import importlib.util
import os
import subprocess
import sys
from pathlib import Path

import docx
import openpyxl
import pytest

from conftest import KOK, ORTAK_SCRIPTS

YOL_45001 = KOK / "skills" / "iso-45001-dokuman-seti" / "scripts" / "envanter.py"


def _yukle(yol: Path, ad: str):
    """Yola gore yukler: skill kopyalari sys.path sirasina gore karismasin."""
    tanim = importlib.util.spec_from_file_location(ad, yol)
    modul = importlib.util.module_from_spec(tanim)
    tanim.loader.exec_module(modul)
    return modul


def _docx(yol: Path, kod: str = "", rev: str = "") -> None:
    yol.parent.mkdir(parents=True, exist_ok=True)
    d = docx.Document()
    t = d.add_table(rows=2, cols=2)
    t.rows[0].cells[0].text, t.rows[0].cells[1].text = "Doküman Kodu", kod
    t.rows[1].cells[0].text, t.rows[1].cells[1].text = "Revizyon No", rev
    d.save(yol)


def _xlsx(yol: Path) -> None:
    yol.parent.mkdir(parents=True, exist_ok=True)
    wb = openpyxl.Workbook()
    wb.active["A1"] = "Liste"
    wb.save(yol)


def _ornek_klasor(kok: Path) -> Path:
    _docx(kok / "1000-11-PR-014 Risk Rev.02.docx", "1000-11-PR-014", "02")
    _docx(kok / "İSG-PR-01 Acil Durum.docx", "İSG-PR-02", "01")
    _docx(kok / "ARŞİV" / "İSG-PR-01 Acil Durum Rev.00.docx", "İSG-PR-01", "00")
    _xlsx(kok / "Formlar" / "01-PR-004 Eğitim.xlsx")
    _xlsx(kok / "Formlar" / "Kopya 01-PR-004 Eğitim.xlsx")
    _xlsx(kok / "Formlar" / "İSG-FR-03 Tutanak 2019.xlsx")
    (kok / "11-ŞT-002 Talimat.doc").write_bytes(b"eski")
    (kok / "notlar.pdf").write_bytes(b"pdf")
    (kok / "~$gecici.docx").write_bytes(b"x")
    return kok


KODLAR = {
    "1000-11-PR-014 Risk Rev.02.docx": ("1000-11-PR-014", "FFFF-BB-TT-SSS (firma kodlu)"),
    "İSG-PR-01 Acil Durum.docx": ("İSG-PR-01", "ÖNEK-TT-SS"),
    "İSG-PR-01 Acil Durum Rev.00.docx": ("İSG-PR-01", "ÖNEK-TT-SS"),
    "01-PR-004 Eğitim.xlsx": ("01-PR-004", "BB-TT-SSS (birim kodlu, eski)"),
    "Kopya 01-PR-004 Eğitim.xlsx": ("01-PR-004", "BB-TT-SSS (birim kodlu, eski)"),
    "İSG-FR-03 Tutanak 2019.xlsx": ("İSG-FR-03", "ÖNEK-TT-SS"),
    "11-ŞT-002 Talimat.doc": ("11-ŞT-002", "BB-TT-SSS (birim kodlu, eski)"),
    "notlar.pdf": ("", "KODSUZ"),
}

BULGULAR = [
    ("Adında yıl geçen form", "Formlar/İSG-FR-03 Tutanak 2019.xlsx"),
    ("Dosya adı ↔ antet kod farkı", "İSG-PR-01 Acil Durum.docx"),
    ("Eski dosya biçimi", "11-ŞT-002 Talimat.doc"),
    ("Kodsuz doküman", "notlar.pdf"),
    ("Kopya / varyant dosya", "Formlar/Kopya 01-PR-004 Eğitim.xlsx"),
    ("Revizyon bilgisi yok", "11-ŞT-002 Talimat.doc"),
    ("Revizyon bilgisi yok", "Formlar/01-PR-004 Eğitim.xlsx"),
    ("Revizyon bilgisi yok", "Formlar/Kopya 01-PR-004 Eğitim.xlsx"),
    ("Revizyon bilgisi yok", "Formlar/İSG-FR-03 Tutanak 2019.xlsx"),
    ("Çöp / geçici dosya", "~$gecici.docx"),
]


def test_45001_ciktisi_tasima_oncesi_ile_ayni(tmp_path):
    ev = _yukle(YOL_45001, "envanter_45001")
    kayitlar, bulgular, cakisma, duzenler = ev.tara(str(_ornek_klasor(tmp_path / "set")))
    assert {k["Dosya"]: (k["Koddan Kod"], k["Kod Düzeni"]) for k in kayitlar} == KODLAR
    assert sorted((b[0], b[1].replace("\\", "/")) for b in bulgular) == sorted(BULGULAR)
    assert sorted((c[0], c[1], c[2].replace("\\", "/")) for c in cakisma) == [
        ("01-PR-004", "Aynı doküman, birden çok sürüm aktif klasörde", "Formlar/01-PR-004 Eğitim.xlsx"),
        ("01-PR-004", "Aynı doküman, birden çok sürüm aktif klasörde", "Formlar/Kopya 01-PR-004 Eğitim.xlsx"),
    ]
    assert dict(duzenler) == {"FFFF-BB-TT-SSS (firma kodlu)": 1, "ÖNEK-TT-SS": 3,
                              "BB-TT-SSS (birim kodlu, eski)": 3, "KODSUZ": 1}
    cikti = ev.yaz(kayitlar, bulgular, cakisma, duzenler, str(tmp_path / "envanter.xlsx"))
    wb = openpyxl.load_workbook(cikti)
    assert wb["Bilgi"]["B2"].value == "[KURULUŞ]"
    assert wb["Bilgi"]["B4"].value == "ISO 45001:2018 Madde 7.5"
    assert wb.sheetnames[:4] == ["Bilgi", "Envanter", "Bulgular", "Kod Çakışmaları"]


# ---------------------------------------------------------------- ortak envanter
@pytest.fixture
def ev():
    return _yukle(ORTAK_SCRIPTS / "envanter.py", "envanter_ortak")


def _ozetler(kok: Path) -> dict:
    return {p.relative_to(kok).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in kok.rglob("*") if p.is_file()}


def test_ys_kodlari_tam_taninir(ev, tmp_path):
    adlar = {
        "YS-BG-PR-09 Yedekleme.docx": "YS-BG-PR-09",
        "YS-PR-03 İç Tetkik_Rev01.docx": "YS-PR-03",
        "Taslak_YS-ÇY-LS-05 Atık.docx": "YS-ÇY-LS-05",
    }
    for ad, kod in adlar.items():
        _docx(tmp_path / ad, kod, "00")
    kayitlar, bulgular, _, duzenler = ev.tara(str(tmp_path))
    assert {k["Dosya"]: k["Koddan Kod"] for k in kayitlar} == adlar
    assert dict(duzenler) == {"YS (yönetim sistemi kodu)": 3}
    assert not [b for b in bulgular if b[0] in ("Kodsuz doküman", "Dosya adı ↔ antet kod farkı")]


def test_tarama_dosyalari_degistirmez(ev, tmp_path):
    kok = _ornek_klasor(tmp_path / "set")
    once = _ozetler(kok)
    ev.yaz(*ev.tara(str(kok)), str(tmp_path / "envanter.xlsx"))
    assert _ozetler(kok) == once


@pytest.mark.parametrize("cikti", ["set/envanter.xlsx", "set/Yeni/Alt/envanter.xlsx", "set"])
def test_cikti_taranan_klasorun_icindeyse_ret(ev, tmp_path, cikti, capsys):
    kok = _ornek_klasor(tmp_path / "set")
    once = _ozetler(kok)
    with pytest.raises(ValueError, match="içinde"):
        ev.cikti_denetle(str(kok), str(tmp_path / cikti))
    assert ev.main([str(kok), str(tmp_path / cikti)]) == 2
    assert "içinde" in capsys.readouterr().err
    assert _ozetler(kok) == once
    assert not (kok / "Yeni").exists()


def test_cikti_buyuk_kucuk_harf_farkiyla_da_ret(ev, tmp_path):
    kok = _ornek_klasor(tmp_path / "set")
    if not (tmp_path / "SET").exists():
        pytest.skip("dosya sistemi büyük-küçük harfe duyarlı")
    with pytest.raises(ValueError):
        ev.cikti_denetle(str(kok), str(tmp_path / "SET" / "envanter.xlsx"))


def test_cikti_klasore_isaret_eden_bagdan_ret(ev, tmp_path):
    kok = _ornek_klasor(tmp_path / "set")
    bag = tmp_path / "bag"
    try:
        bag.symlink_to(kok, target_is_directory=True)
    except OSError:
        pytest.skip("simgesel bağ açma yetkisi yok")
    with pytest.raises(ValueError, match="içinde"):
        ev.cikti_denetle(str(kok), str(bag / "envanter.xlsx"))


def test_scripts_yolda_degilken_yuklenir(tmp_path):
    kod = ("import importlib.util, sys\n"
           "t = importlib.util.spec_from_file_location('ev', sys.argv[1])\n"
           "t.loader.exec_module(importlib.util.module_from_spec(t))\n")
    ortam = {a: d for a, d in os.environ.items() if a != "PYTHONPATH"}
    r = subprocess.run([sys.executable, "-c", kod, str(ORTAK_SCRIPTS / "envanter.py")], cwd=tmp_path, env=ortam,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert r.returncode == 0, r.stderr


def test_cikti_disaridaysa_kabul(ev, tmp_path):
    kok = _ornek_klasor(tmp_path / "set")
    ev.cikti_denetle(str(kok), str(kok / ".." / "envanter.xlsx"))
    ev.cikti_denetle(str(kok), str(tmp_path / "set-envanter.xlsx"))


def test_komut_satiri(ev, tmp_path, capsys):
    kok = _ornek_klasor(tmp_path / "set")
    cikti = tmp_path / "envanter.xlsx"
    assert ev.main([str(kok), str(cikti), "--kurulus", "KuzeyBulut Yazılım A.Ş.",
                    "--standart", "ISO 9001:2015 Madde 7.5"]) == 0
    ws = openpyxl.load_workbook(cikti)["Bilgi"]
    assert (ws["B2"].value, ws["B4"].value) == ("KuzeyBulut Yazılım A.Ş.", "ISO 9001:2015 Madde 7.5")
    assert "8 dosya" in capsys.readouterr().out
    assert ev.main([str(kok)]) == 1
    assert ev.main([str(tmp_path / "yok"), str(tmp_path / "a.xlsx")]) == 2
    assert "Klasör bulunamadı" in capsys.readouterr().err


def test_ortak_kopyada_varsayilan_standart_yok(ev, tmp_path):
    cikti = ev.yaz(*ev.tara(str(_ornek_klasor(tmp_path / "set"))), str(tmp_path / "e.xlsx"))
    assert openpyxl.load_workbook(cikti)["Bilgi"]["B4"].value is None


def test_var_olan_dosyanin_uzerine_yazmaz(ev, tmp_path):
    r = ev.tara(str(_ornek_klasor(tmp_path / "set")))
    (tmp_path / "e.xlsx").write_bytes(b"eski")
    assert Path(ev.yaz(*r, str(tmp_path / "e.xlsx"))).name == "e (2).xlsx"
    assert Path(ev.yaz(*r, str(tmp_path / "e.xlsx"))).name == "e (3).xlsx"
    assert (tmp_path / "e.xlsx").read_bytes() == b"eski"


def test_bozuk_docx_okunamayan_dosya(ev, tmp_path):
    (tmp_path / "YS-PR-03 Bozuk.docx").write_bytes(b"bu bir docx degil")
    kayitlar, bulgular, _, _ = ev.tara(str(tmp_path))
    assert len(kayitlar) == 1
    assert "Okunamayan dosya" in [b[0] for b in bulgular]


@pytest.mark.parametrize("klasor,arsiv", [
    ("Doldurulmuş Formlar", False), ("New Folder", False), ("Eskişehir Şubesi", False),
    ("Eski", True), ("Eskiler", True), ("ARŞİV 2019", True), ("İptal Edilenler", True), ("01_old", True)])
def test_arsiv_klasoru_sozcukten_taninir(ev, klasor, arsiv):
    assert bool(ev.ARSIV.search(klasor)) is arsiv


def test_diyez_ile_baslayan_baslik_formul_hatasi_degildir(ev, tmp_path):
    for ad, deger in (("a.xlsx", "#"), ("b.xlsx", "#REF!")):
        wb = openpyxl.Workbook()
        wb.active["A1"] = deger
        wb.save(tmp_path / ad)
    assert "formul_hatasi" not in ev._antet(str(tmp_path / "a.xlsx"))
    assert ev._antet(str(tmp_path / "b.xlsx"))["formul_hatasi"] == "#REF!"
