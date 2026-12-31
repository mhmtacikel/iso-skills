#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Surdurme komutlari (surdurme.py), form doldurma (form_doldur.py) ve sutun eslemesi."""
from __future__ import annotations

import copy
import datetime
import hashlib
import importlib.util
import json
import re
import shutil
from functools import lru_cache
from pathlib import Path

import pytest
from docx import Document
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

import form_doldur
import hafiza
import madde_matrisi
import surdurme
import tutarlilik_tarama as tt
from conftest import KOK, ORTAK_SCRIPTS

BANT = "ÖRNEKTİR, KAYIT DEĞİLDİR"
STD = {"iso-27001": ("27001", "2022"), "iso-20000-1": ("20000", "2018"), "iso-22301": ("22301", "2019"),
       "iso-27701": ("27701", "2025"), "iso-42001": ("42001", "2023"), "iso-45001": ("45001", "2018"),
       "iso-14001": ("14001", "2026"), "iso-10002": ("10002", "2018"), "iso-9001": ("9001", "2026")}
PROGRAMLI = {"iso-27001", "iso-45001", "iso-14001", "iso-10002", "iso-9001"}
ROLLER = ["Genel Müdür", "Kalite Yöneticisi", "Destek Sorumlusu", "Sistem Yöneticisi"]


def _nolar(std: str) -> list[str]:
    return [m["no"] for m in madde_matrisi.maddeler_yukle(std, STD[std][1])]


def _ygg_maddesi(std: str) -> str:
    return next(m["no"] for m in madde_matrisi.maddeler_yukle(std, STD[std][1])
                if m["ad"] == "Yönetimin gözden geçirmesi")


def _surec(std: str) -> dict:
    s = json.loads((ORTAK_SCRIPTS / "surec.ornek.json").read_text(encoding="utf-8"))
    madde = _nolar(std)[0]
    s["sahip_rol"] = "Destek Sorumlusu"
    s["standart"] = [{"std": std, "maddeler": [madde], "nasil": "Talep kaydı tutulur"}]
    s["kpi"] = s["kpi"][:3]
    for k in s["kpi"]:
        k["madde"] = [f"{std}:{madde}"]
    s.pop("ilgili")
    return s


def _profil(std: str) -> dict:
    return {"sema_surum": "1",
            "firma": {"unvan": "Deneme Yazılım A.Ş.", "kisa_ad": "Deneme", "nace": "62.01",
                      "tehlike_sinifi": "Az Tehlikeli", "calisan_sayisi": 20, "lokasyonlar": ["İstanbul Ofis"],
                      "regule": False, "regule_aciklama": ""},
            "olcek": None, "standartlar": [{"kod": std, "surum": STD[std][1], "durum": "planlandi"}],
            "kapsam": {"metin": "Yazılım geliştirme ve destek.", "onay_tarihi": None},
            "kurumsal_kimlik": {"logo": None, "logo_yok_onayi": True, "sablon": None, "sablon_modu": "karma"},
            "roller": [{"unvan": r, "sorumluluk": "Görev"} for r in ROLLER], "sistemler": [], "dokumanlar": [],
            "surecler": [{a: _surec(std)[a] for a in ("no", "ad", "tur", "sahip_rol", "kart")}],
            "onaylar": {"plan": None}, "osint": {"durum": "yok", "rapor": None}}


def _senaryo(std: str) -> dict:
    madde = _nolar(std)[0]
    return {
        "sema_surum": "1", "donem": 2027, "surecler": ["SR-06"],
        "tetkik": {"no": "ÖRN-TT-01", "tarih": "2027-02-10", "bas_tetkikci_rol": "Kalite Yöneticisi",
                   "oturumlar": [{"surec": "SR-06", "tetkikci_rol": "Kalite Yöneticisi", "sorular": [
                       {"std": std, "madde": madde, "soru": "Son talep kaydını gösterir misiniz?",
                        "kanit": "Talep 14 kaydında kapanış onayı yok.", "sonuc": "Minör",
                        "bulgu_no": "ÖRN-B-01"}]}]},
        "bulgular": [{"no": "ÖRN-B-01", "sinif": "Minör", "surec": "SR-06", "std": std, "madde": madde,
                      "sart": "Kapanışta müşteri onayı alınır.", "bulgu": "10 kaydın 2 tanesinde onay yok.",
                      "kanit": "Talep 14 ve 19.", "dof_no": "ÖRN-DÖF-01"}],
        "dofler": [{"no": "ÖRN-DÖF-01", "bulgu_no": "ÖRN-B-01", "acilis": "2027-02-11",
                    "duzeltme": "İki kayıt için onay alındı.", "kok_neden_yontemi": "5 Neden",
                    "nedenler": ["Onay alanı boş", "Alan zorunlu değil", "Araç ayarı yapılmadı",
                                 "Kurulum listesinde yok", "Liste güncellenmiyor"],
                    "kok_neden": "Kurulum listesi güncellenmiyor.", "benzer": "Erişim kayıtlarında görülmedi.",
                    "faaliyet": "Onay alanı zorunlu yapılır.", "sorumlu_rol": "Destek Sorumlusu",
                    "termin": "2027-03-10", "kapanis": "2027-03-08", "etkinlik_yontemi": "20 kayıt örneklenir.",
                    "etkinlik_tarihi": "2027-04-12", "etkinlik_sonucu": "Etkin",
                    "dogrulayan_rol": "Kalite Yöneticisi", "risk_no": "R-01", "ys_degisikligi": "Hayır", "benzer_var_mi": "Hayır",
                    "durum": "Kapalı"}],
        "kpi_olcumleri": [{"kpi_no": "KPI-06-1", "degerler": {"1": 92, "2": 88}}],
        "ygg": {"no": "ÖRN-YGG-01", "tarih": "2027-04-20", "katilimci_roller": ["Genel Müdür", "Kalite Yöneticisi"],
                "girdiler": [{"baslik": "Tetkik sonuçları", "maddeler": [{"std": std, "madde": _ygg_maddesi(std)}],
                              "ozet": "Bir minör bulgu kapatıldı.", "kaynak": "ÖRN-TT-01"}],
                "kararlar": [{"no": "ÖRN-K-01", "karar": "Kurulum listesi her çeyrek güncellenir.",
                              "dayanak": ["ÖRN-DÖF-01"], "sorumlu_rol": "Sistem Yöneticisi",
                              "termin": "2027-06-30", "kaynak_ihtiyaci": "Yok"}]},
        "aciklamalar": {b: [{"zayif": "Kayıt eksik.", "guclu": "10 kaydın 2 tanesinde onay yok.",
                             "neden": "Sayı yazılınca tekrar kontrol edilebilir."}]
                        for b in ("tetkik", "dof", "kpi", "ygg")}}


def _json(yol: Path, veri) -> None:
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_text(json.dumps(veri, ensure_ascii=False), encoding="utf-8")


@lru_cache(maxsize=None)
def _uretec(std: str):
    betik = next((KOK / "skills").glob(f"{std}-dokuman-seti/scripts/kayitlar_{STD[std][0]}.py"))
    spec = importlib.util.spec_from_file_location(betik.stem, betik)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


@pytest.fixture(scope="module")
def projeler(tmp_path_factory):
    """Standart basina bir kez gercek ureteclerle kurulan proje (set = proje koku)."""
    import subprocess
    import sys
    hazir: dict[str, Path] = {}

    def kur(std: str) -> Path:
        if std not in hazir:
            kok = tmp_path_factory.mktemp(std.replace("-", ""))
            _json(kok / "00_HAFIZA" / "proje_profili.json", _profil(std))
            _json(kok / "00_HAFIZA" / "surecler" / "SR-06.json", _surec(std))
            hangi = "dof,hedef" + (",tetkik" if std in PROGRAMLI else "")
            betik = _uretec(std).__file__
            r = subprocess.run([sys.executable, betik, "--profil", str(kok / "00_HAFIZA" / "proje_profili.json"),
                                "--cikti", str(kok / "03_Kayitlar"), "--hangi", hangi, "--tarih", "2026-12-01"],
                               capture_output=True, text=True, encoding="utf-8")
            assert r.returncode == 0, r.stderr
            hazir[std] = kok
        return hazir[std]
    return kur


@pytest.fixture
def proje(projeler, tmp_path):
    def kopyala(std: str = "iso-27001", senaryo: dict | None = None) -> Path:
        hedef = tmp_path / "p"
        shutil.copytree(projeler(std), hedef)
        _json(hedef / "00_HAFIZA" / "ornek_senaryo.json", senaryo or _senaryo(std))
        return hedef
    return kopyala


def _calistir(komut: str, kok: Path, *ek: str) -> int:
    set_arg = [] if komut == "takvim" else ["--set", str(kok / "03_Kayitlar")]
    return surdurme.main([komut, "--proje", str(kok), *set_arg, *ek])


def _ozetler(kok: Path) -> dict[str, str]:
    return {str(p.relative_to(kok)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in kok.rglob("*") if p.is_file() and p.suffix in (".xlsx", ".docx")
            and not p.name.startswith("ÖRNEK")}


def _ornek(kok: Path, parca: str) -> Path:
    bulunan = [p for p in (kok / "05_ORNEKLER").iterdir() if parca in p.name]
    assert len(bulunan) == 1, [p.name for p in (kok / "05_ORNEKLER").iterdir()]
    return bulunan[0]


def _satirlar(ws) -> list[dict]:
    basliklar = [c.value for c in ws[4]]
    return [dict(zip(basliklar, s)) for s in ws.iter_rows(min_row=5, values_only=True)
            if any(v not in (None, "") and not str(v).startswith("=") for v in s)]


def _hucre_metni(yol: Path) -> str:
    wb = load_workbook(yol)
    return "\n".join(str(c.value) for ws in wb.worksheets for r in ws.iter_rows() for c in r if c.value is not None)


def _docx_metni(yol: Path) -> str:
    d = Document(str(yol))
    return "\n".join([p.text for p in d.paragraphs] + [c.text for t in d.tables for r in t.rows for c in r.cells])


# ------------------------------------------------------------------ form_doldur
def test_form_doldur_basliga_gore_yazar(tmp_path: Path):
    wb = Workbook()
    ws = wb.active
    ws.append(["Başlık"])
    ws.append(["No", "Durum", "Toplam", "Ad"])
    ws["C3"] = "=A3*2"
    dv = DataValidation(type="list", formula1='"Açık,Kapalı"')
    ws.add_data_validation(dv)
    dv.add("B3:B50")
    satirlar, atlanan = form_doldur.yaz(ws, 2, [{"Ad": "a", "No": 1, "Toplam": 9, "Durum": "Belirsiz", "Yok": "x"},
                                               {"No": 2, "Durum": "Açık"}])
    assert satirlar == [3, 4]
    assert [ws["A3"].value, ws["D3"].value, ws["C3"].value, ws["B3"].value] == [1, "a", "=A3*2", None]
    assert ws["B4"].value == "Açık" and ws["C4"].value == "=A4*2"
    assert atlanan == {"Yok", "Toplam", "Durum"}
    assert form_doldur.baslik_bul(ws, ["No", "Ad"])[0] == 2
    assert [r for r, _ in form_doldur.oku(ws, 2)] == [3, 4]


def test_form_doldur_surdurmeden_bagimsiz():
    metin = (ORTAK_SCRIPTS / "form_doldur.py").read_text(encoding="utf-8").lower()
    assert "surdurme" not in metin


# ------------------------------------------------------------------ ornek
def test_ornek_asil_formu_degistirmez_ve_etiketler(proje):
    kok = proje()
    once = _ozetler(kok)
    assert _calistir("ornek", kok) == 0
    assert _ozetler(kok) == once
    dosyalar = sorted((kok / "05_ORNEKLER").iterdir())
    assert len(dosyalar) == 5 and all(p.name.startswith("ÖRNEK - ") for p in dosyalar)
    for p in dosyalar:
        if p.suffix == ".xlsx":
            wb = load_workbook(p)
            for ws in wb.worksheets:
                if ws.sheet_state != "visible":
                    continue
                assert any(BANT in str(c.value) for r in ws.iter_rows(max_row=3) for c in r), (p.name, ws.title)
                assert BANT in (ws.oddHeader.center.text or "")
            bilgi = wb["Bilgi"]
            for r in bilgi.iter_rows():
                if r[1].value in ("Hazırlayan", "Kontrol Eden", "Onaylayan"):
                    assert not r[2].value
        else:
            d = Document(str(p))
            assert BANT in "".join(x.text for x in d.sections[0].header.paragraphs)
            for t in d.tables:
                for satir in t.rows[1:]:
                    assert any("[ÖRNEK]" in c.text for c in satir.cells), [c.text for c in satir.cells]
                basliklar = [c.text for c in t.rows[0].cells]
                if "İmza" in basliklar:
                    assert all(not r.cells[basliklar.index("İmza")].text for r in t.rows[1:])
            assert "İmza" in _docx_metni(p)
            assert "Neden böyle yazıldı" in _docx_metni(p)

    for parca, sayfa in (("DÖF", "DÖF Takip"), ("FR-02", "Sorular"), ("FR-02", "Bulgular"),
                         ("PN-03", "Tetkik Programı")):
        satirlar = _satirlar(load_workbook(_ornek(kok, parca))[sayfa])
        assert satirlar and all("[ÖRNEK]" in " ".join(map(str, s.values())) for s in satirlar), (parca, sayfa)
    for parca in ("DÖF", "FR-02", "PN-03", "FR-06"):
        assert "Neden böyle yazıldı" in load_workbook(_ornek(kok, parca)).sheetnames

    dof = _satirlar(load_workbook(_ornek(kok, "DÖF"))["DÖF Takip"])[0]
    assert dof["DÖF No"] == "ÖRN-DÖF-01" and dof["Sınıf"] == "Minör" and dof["Kaynak"] == "İç tetkik"
    assert dof["Termin"].date() == datetime.date(2027, 3, 10)
    assert "Kurulum listesi güncellenmiyor." in dof["Kök Neden Analizi (yöntem + sonuç)"]
    kpi = _satirlar(load_workbook(_ornek(kok, "FR-06"))["Ölçüm 2027"])[0]
    assert (kpi["Oca"], kpi["Şub"], kpi["Mar"]) == (92, 88, None)


def test_formuller_ve_listeler_korunur(proje):
    kok = proje()
    assert _calistir("ornek", kok) == 0
    # KPI dosyasina donem sayfasi eklenir ve ozet o yila doner; ayri denetlenir
    kpi = load_workbook(_ornek(kok, "FR-06"))
    assert "'Ölçüm 2027'!" in kpi["Süreç Özeti"]["C5"].value and kpi["Ölçüm 2027"]["S5"].value.startswith("=")
    for asil in (kok / "03_Kayitlar").glob("*.xlsx"):
        if "YS-FR-06" in asil.name:
            continue
        a, b = load_workbook(asil), load_workbook(kok / "05_ORNEKLER" / f"ÖRNEK - {asil.name}")
        assert "Bilgi" in b.sheetnames
        for ws in a.worksheets:
            if ws.title not in b.sheetnames:        # taninmayan sayfa gercek kayit tasiyabilir, kopyaya girmez
                assert ws.title in ("Kapsam Matrisi", "Tetkikçiler")
                continue
            yeni = b[ws.title]
            for satir in ws.iter_rows():
                for h in satir:
                    if str(h.value).startswith("="):
                        assert yeni[h.coordinate].value == h.value
            assert [(d.formula1, str(d.sqref)) for d in ws.data_validations.dataValidation] == \
                   [(d.formula1, str(d.sqref)) for d in yeni.data_validations.dataValidation]


def test_var_olan_ornek_ezilmez(proje, capsys):
    kok = proje()
    assert _calistir("ornek", kok) == 0
    dosya = _ornek(kok, "DÖF")
    dosya.write_bytes(b"elle")
    assert _calistir("ornek", kok) == 2
    assert dosya.read_bytes() == b"elle" and dosya.name in capsys.readouterr().err
    assert _calistir("ornek", kok, "--uzerine-yaz") == 0
    assert dosya.read_bytes() != b"elle"


def _boz(yol: str, deger):
    def uygula(s: dict) -> None:
        *ust, son = [int(x) if x.isdigit() else x for x in yol.split(".")]
        for a in ust:
            s = s[a]
        s[son] = deger
    return uygula


@pytest.mark.parametrize("yol,deger,beklenen", [
    ("dofler.0.sorumlu_rol", "Depo Şefi", "profildeki roller"),
    ("tetkik.oturumlar.0.sorular.0.std", "iso-9001", "projenin standartları"),
    ("bulgular.0.surec", "SR-09", "SR-09"),
    ("kpi_olcumleri.0.kpi_no", "KPI-06-9", "KPI-06-9"),
    ("bulgular.0.madde", "A.99.1", "A.99.1"),
    ("bulgular.0.dof_no", "ÖRN-DÖF-07", "ÖRN-DÖF-07"),
    ("tetkik.oturumlar.0.sorular.0.bulgu_no", None, "bulgu"),
    ("ygg.kararlar.0.dayanak", ["ÖRN-B-01"], "ÖRN-DÖF-01"),
    ("dofler.0.kapanis", "2027-02-01", "tarih sırası"),
    ("ygg.tarih", "2027-02-01", "YGG"),
    ("tetkik.oturumlar.0.tetkikci_rol", "Destek Sorumlusu", "kendi sürecini"),
    ("dofler.0.dogrulayan_rol", "Ayşe Yılmaz", "kişi adı"),
    ("dofler.0.faaliyet", "Kayıtlar düzenli olarak kontrol edilir.", "ölçülemez"),
    ("aciklamalar.kpi", [], "aciklamalar.kpi"),
    ("ygg.girdiler.0.maddeler", [], "gözden geçirme"),
    ("dofler.0.no", "DÖF-01", "ÖRN-"),
    ("bulgular.0.sinif", "Orta", "sinif"),
])
def test_gecersiz_senaryo_hic_dosya_yazmaz(proje, capsys, yol, deger, beklenen):
    senaryo = _senaryo("iso-27001")
    _boz(yol, deger)(senaryo)
    kok = proje(senaryo=senaryo)
    assert _calistir("ornek", kok) == 2
    assert beklenen in capsys.readouterr().err
    assert not (kok / "05_ORNEKLER").exists()


def test_eksik_alan_hata_listesi_verir(proje, capsys):
    senaryo = _senaryo("iso-27001")
    del senaryo["tetkik"]["tarih"], senaryo["dofler"][0]["nedenler"]
    senaryo["ygg"]["girdiler"] = "yok"
    kok = proje(senaryo=senaryo)
    assert _calistir("ornek", kok) == 2
    hata = capsys.readouterr().err
    assert "tetkik.tarih" in hata and "nedenler" in hata and "girdiler" in hata
    assert not (kok / "05_ORNEKLER").exists()


@pytest.mark.parametrize("std", list(STD))
def test_dokuz_standardin_formu_doldurulur_ve_okunur(proje, std, capsys):
    kok = proje(std)
    assert _calistir("ornek", kok) == 0
    cikti = capsys.readouterr().out
    assert ("Tetkik programı üretilmedi" in cikti) == (std not in PROGRAMLI)
    dof_yolu = _ornek(kok, "YS-FR-04")
    wb = load_workbook(dof_yolu)
    ws = wb["DÖF Takip" if "DÖF Takip" in wb.sheetnames else "DÖF"]
    (satir,) = _satirlar(ws)
    assert satir["DÖF No"] == "ÖRN-DÖF-01" and satir["Sorumlu"] == "Destek Sorumlusu"
    assert satir["Termin"].date() == datetime.date(2027, 3, 10)

    # Ayni bicimde gercek bir acik kayit, asil formda durum raporuna girer
    asil = kok / "03_Kayitlar" / dof_yolu.name.removeprefix("ÖRNEK - ")
    wb = load_workbook(asil)
    ws = wb[ws.title]
    basliklar = [c.value for c in ws[4]]
    for b, v in (("DÖF No", "DÖF-7"), ("Termin", datetime.date(2026, 1, 5)), ("Durum", "Açık")):
        ws.cell(5, basliklar.index(b) + 1).value = v
    wb.save(asil)
    assert _calistir("durum", kok, "--bugun", "2026-12-30") == 0
    rapor = (kok / "00_HAFIZA" / "SURDURME_DURUMU.md").read_text(encoding="utf-8")
    assert "DÖF-7" in rapor and "termini geçmiş" in rapor and f"{ws.title}, satır 5" in rapor


def test_tarama_sonucu_ayni_kalir(proje):
    kok = proje()
    sozluk = hafiza.sozluk_uret(_profil("iso-27001"))
    once = tt.tara(str(kok / "03_Kayitlar"), sozluk)
    assert _calistir("ornek", kok) == 0
    sonra = tt.tara(str(kok / "03_Kayitlar"), sozluk)
    assert (sonra["bloker"], sonra["uyari"]) == (once["bloker"], once["uyari"])


# ------------------------------------------------------------------ durum ve takvim
def test_durum_olcumsuz_kpi_dof_ve_eski_tetkik(proje):
    kok = proje()
    asil = next((kok / "03_Kayitlar").glob("YS-FR-06*"))
    wb = load_workbook(asil)
    ws = wb["Ölçüm 2026"]
    ws.cell(5, [c.value for c in ws[4]].index("Oca") + 1).value = 10
    wb.save(asil)
    dof = next((kok / "03_Kayitlar").glob("YS-FR-04*"))
    wb = load_workbook(dof)
    ws = wb["DÖF Takip"]
    basliklar = [c.value for c in ws[4]]
    for b, v in (("DÖF No", "DÖF-3"), ("Durum", "Kapalı"), ("Termin", "05.01.2026")):
        ws.cell(6, basliklar.index(b) + 1).value = v
    wb.save(dof)
    (kok / "03_Kayitlar" / "YS-BG-LS-09 Bozuk.xlsx").write_bytes(b"bozuk")
    _json(kok / "00_HAFIZA" / "surdurme.json", {
        "sema_surum": "1", "son_ic_tetkik": "2025-06-01", "son_ygg": None,
        "belgelendirme": [{"std": "iso-27001", "belge_tarihi": "2026-04-10",
                           "sonraki_denetim": {"tur": "gozetim-1", "tarih": "2027-03-15"}}]})
    assert _calistir("durum", kok, "--bugun", "2026-12-30") == 0
    rapor = (kok / "00_HAFIZA" / "SURDURME_DURUMU.md").read_text(encoding="utf-8")
    assert "KPI-06-1" in rapor and "Hedef dışı" in rapor and "Ölçüm 2026, satır 5" in rapor
    assert "ölçülmemiş" in rapor and "Şub" in rapor and "KPI-06-2" in rapor
    assert "DÖF-3" in rapor and "etkinliği doğrulanmamış" in rapor and "DÖF Takip, satır 6" in rapor
    assert "2025-06-01" in rapor and "bilgi verilmedi" in rapor and "75 gün" in rapor
    assert "YS-BG-LS-09 Bozuk.xlsx" in rapor


def test_takvim(proje):
    kok = proje()
    assert _calistir("takvim", kok, "--bugun", "2026-12-30") == 0
    yol = kok / "00_HAFIZA" / "SURDURME_TAKVIMI.md"
    assert "bilgi verilmedi" in yol.read_text(encoding="utf-8")
    _json(kok / "00_HAFIZA" / "surdurme.json", {
        "sema_surum": "1", "son_ic_tetkik": "2026-05-01", "son_ygg": "2026-06-01",
        "belgelendirme": [{"std": "iso-27001", "belge_tarihi": "2026-04-10",
                           "sonraki_denetim": {"tur": "gozetim-1", "tarih": "2027-03-15"}}]})
    assert _calistir("takvim", kok, "--bugun", "2026-12-30") == 0
    metin = yol.read_text(encoding="utf-8")
    for tarih in ("15.03.2027", "01.05.2027", "01.06.2027", "10.04.2029"):
        assert tarih in metin


def _takvim(kok: Path, denetimler: list[tuple[str, str]], bugun: str = "2026-12-30") -> str:
    _json(kok / "00_HAFIZA" / "surdurme.json", {
        "sema_surum": "1", "son_ic_tetkik": None, "son_ygg": None,
        "belgelendirme": [{"std": std, "belge_tarihi": None,
                           "sonraki_denetim": {"tur": "gozetim-1", "tarih": tarih}} for std, tarih in denetimler]})
    assert _calistir("takvim", kok, "--bugun", bugun) == 0
    return (kok / "00_HAFIZA" / "SURDURME_TAKVIMI.md").read_text(encoding="utf-8")


def _tablo(metin: str) -> list[list[str]]:
    return [[x.strip() for x in s.strip("|").split("|")] for s in metin.splitlines() if re.match(r"\| \d", s)]


ADIMLAR = [("09.11.2026", "Doküman gözden geçirme"), ("23.11.2026", "İç tetkik"), ("28.12.2026", "DÖF kapatma"),
           ("18.01.2027", "KPI"), ("01.02.2027", "Etkinlik doğrulama"),
           ("15.02.2027", "Yönetimin gözden geçirmesi"), ("01.03.2027", "Son kontrol")]
GECIKTI = "gecikti; hemen planlayın"


def test_takvim_yedi_adim_ve_gecikme(proje):
    satirlar = _tablo(_takvim(proje(), [("iso-27001", "2027-03-15")]))
    assert [s[0] for s in satirlar] == [t for t, _ in ADIMLAR] + ["15.03.2027"]
    for satir, (_, ad) in zip(satirlar, ADIMLAR):
        assert satir[2].startswith(ad), satir
    assert [s[1] for s in satirlar[:5]] == [GECIKTI] * 3 + ["19", "33"]


def test_takvim_geciken_adimlar_en_ustte(proje):
    kok = proje()
    # ikinci denetim daha uzak; yakin denetimin gecikmis adimlari butun tarihlerin ustunde
    satirlar = _tablo(_takvim(kok, [("iso-9001", "2027-09-01"), ("iso-27001", "2027-01-11")]))
    gecikme = [s[1] == GECIKTI for s in satirlar]
    assert gecikme == sorted(gecikme, reverse=True) and sum(gecikme) == 7
    assert len(satirlar) == 16


def test_takvim_ayni_gunku_denetimler_birlesir(proje):
    satirlar = _tablo(_takvim(proje(), [("iso-27001", "2027-03-15"), ("iso-9001", "2027-03-15")]))
    assert len(satirlar) == 8 and not any("ISO" in s[2] for s in satirlar)


def test_takvim_gecmis_denetim_acikca_yazilir(proje):
    metin = _takvim(proje(), [("iso-27001", "2026-11-02")])
    assert "denetim tarihi geçmiş" in metin and "02.11.2026" in metin
    assert "Doküman gözden geçirme" not in metin and "gecikti" not in metin


def test_takvim_sorumlu_profildeki_unvan_yoksa_rol_turu(proje):
    kok = proje()
    sorumlu = [s[3] for s in _tablo(_takvim(kok, [("iso-9001", "2027-03-15")]))]
    assert sorumlu[0] == "Kalite Yöneticisi"                          # dokuman: yonetim sistemi sorumlusu
    assert sorumlu[1].startswith("Baş Tetkikçi ve bağımsız Tetkikçiler")
    assert sorumlu[3] == "Süreç sahipleri, Kalite Yöneticisi"         # surec sahipleri + sistem sorumlusu
    assert sorumlu[2] == "Süreç sahipleri" and sorumlu[4] == "Kalite Yöneticisi"
    assert sorumlu[5] == "Genel Müdür ve ilgili birim yöneticileri" and sorumlu[6] == "Kalite Yöneticisi"

    profil = _profil("iso-27001")
    profil["roller"] = [{"unvan": "Destek Sorumlusu", "sorumluluk": "Destek"}]
    _json(kok / "00_HAFIZA" / "proje_profili.json", profil)
    sorumlu = [s[3] for s in _tablo(_takvim(kok, [("iso-9001", "2027-03-15")]))]
    assert sorumlu[0] == "Doküman Kontrol Sorumlusu veya Yönetim Sistemi Sorumlusu"
    assert sorumlu[3] == "Süreç sahipleri, Yönetim Sistemi Sorumlusu"
    assert sorumlu[5] == "Üst Yönetim (Genel Müdür) ve ilgili birim yöneticileri"


# ------------------------------------------------------------------ hazirlik
def test_numarasiz_dof_ve_bos_takvim(proje):
    kok = proje()
    dof = next((kok / "03_Kayitlar").glob("YS-FR-04*"))
    wb = load_workbook(dof)
    ws = wb["DÖF Takip"]
    ws.cell(5, [c.value for c in ws[4]].index("Uygunsuzluk Tanımı") + 1).value = "Yedek geri yüklenmedi."
    wb.save(dof)
    assert _calistir("durum", kok) == 0
    assert "Numarasız kayıt: açık" in (kok / "00_HAFIZA" / "SURDURME_DURUMU.md").read_text(encoding="utf-8")
    assert _calistir("takvim", kok) == 0
    metin = (kok / "00_HAFIZA" / "SURDURME_TAKVIMI.md").read_text(encoding="utf-8")
    assert "Takvime yazılacak tarih yok" in metin and "| Tarih |" not in metin


def test_kodsuz_tutanakta_bos_dokuman_no_yok(proje):
    kok = proje()
    assert _calistir("ornek", kok) == 0
    d = Document(str(_ornek(kok, "FR-03")))
    ust = " ".join(c.text for t in d.sections[0].header.tables for r in t.rows for c in r.cells)
    assert "Dok. No" not in ust and not any(p.text.startswith("NOT:") for p in d.paragraphs)


def test_hazirlik_bulgu_karar_ve_sonuc_bos(proje):
    kok = proje()
    once = _ozetler(kok)
    assert _calistir("hazirlik", kok, "--tur", "tetkik", "--bugun", "2026-12-30") == 0
    assert _calistir("hazirlik", kok, "--tur", "ygg", "--bugun", "2026-12-30") == 0
    assert {k: v for k, v in _ozetler(kok).items() if not k.startswith("06_")} == once
    xlsx = next((kok / "06_HAZIRLIK").glob("*.xlsx"))
    satirlar = _satirlar(load_workbook(xlsx)["Sorular"])
    assert len(satirlar) > 50 and any("SR-06" in str(s["Süreç"]) for s in satirlar)
    assert all(not s[a] for s in satirlar for a in ("Görülen Kanıt", "Sonuç", "Bulgu No"))
    d = Document(str(next((kok / "06_HAZIRLIK").glob("*.docx"))))
    assert "9.3" in _docx_metni(next((kok / "06_HAZIRLIK").glob("*.docx")))
    karar = next(t for t in d.tables if t.rows[0].cells[0].text == "Karar No")
    assert all(not c.text for r in karar.rows[1:] for c in r.cells)
    assert _calistir("hazirlik", kok, "--tur", "ygg") == 2


# ------------------------------------------------------------------ ortak
@pytest.mark.parametrize("komut,ek", [("durum", ()), ("takvim", ()), ("ornek", ()), ("hazirlik", ("--tur", "ygg"))])
def test_ingilizce_proje_cikis_2(proje, capsys, komut, ek):
    kok = proje()
    profil = copy.deepcopy(_profil("iso-27001"))
    profil["dil"] = "en"
    _json(kok / "00_HAFIZA" / "proje_profili.json", profil)
    assert _calistir(komut, kok, *ek) == 2
    assert "İngilizce" in capsys.readouterr().err
    assert not (kok / "05_ORNEKLER").exists() and not (kok / "06_HAZIRLIK").exists()


def test_kullanim_hatasi_cikis_1(tmp_path: Path):
    assert surdurme.main(["durum"]) == 1
    assert surdurme.main(["takvim", "--proje", str(tmp_path / "yok")]) == 1


def test_esleme_dokuz_standart():
    esleme = json.loads((ORTAK_SCRIPTS / "surdurme_esleme.json").read_text(encoding="utf-8"))
    assert set(esleme["standartlar"]) == set(STD)
    for std, kayit in esleme["standartlar"].items():
        assert bool(kayit["tetkik_programi"]) == (std in PROGRAMLI)
        assert kayit["tetkik_programi"] or kayit["tetkik_programi_notu"]


def test_esleme_basliklari_uretilen_formda_var(projeler):
    esleme = json.loads((ORTAK_SCRIPTS / "surdurme_esleme.json").read_text(encoding="utf-8"))
    for std, kayit in esleme["standartlar"].items():
        kok = projeler(std)
        dizin = hafiza.belge_dizini(kok)
        for form in filter(None, (kayit["dof"], kayit["tetkik_programi"])):
            ws = load_workbook(dizin[form["kod"]])[form["sayfa"]]
            eksik = set(form["sutunlar"].values()) - {c.value for c in ws[4]}
            assert not eksik, (std, form["kod"], eksik)


# ------------------------------------------------------------------ denetim bulgulari
def _ana(kok: Path, komut: str, set_dizini: Path, *ek: str) -> int:
    return surdurme.main([komut, "--proje", str(kok), "--set", str(set_dizini), *ek])


def _asil(kok: Path, kod: str) -> Path:
    bulunan = list((kok / "03_Kayitlar").glob(f"{kod}*"))
    assert len(bulunan) == 1, bulunan    # listeleme sirasi isletim sistemine gore degisir
    return bulunan[0]


def _basliklar(ws) -> list:
    return [c.value for c in ws[4]]


def _hucre(ws, satir: int, baslik: str):
    return ws.cell(satir, _basliklar(ws).index(baslik) + 1)


def _kaydet(yol: Path, sayfalar: dict[str, list[list]], liste: tuple[str, str, str] | None = None) -> Path:
    """sayfalar: {ad: [satirlar]}; liste: (sayfa, sqref, formula1)."""
    wb = Workbook()
    wb.remove(wb.active)
    for ad, satirlar in sayfalar.items():
        ws = wb.create_sheet(ad)
        for s in satirlar:
            ws.append(s)
    if liste:
        dv = DataValidation(type="list", formula1=liste[2])
        wb[liste[0]].add_data_validation(dv)
        dv.add(liste[1])
    wb.save(yol)
    return yol


@pytest.mark.parametrize("komut,ek", [("ornek", ()), ("hazirlik", ("--tur", "ygg"))])
@pytest.mark.parametrize("alt", [".", "03_Kayitlar/..", ""])
def test_hedef_set_icindeyse_reddedilir(proje, capsys, komut, ek, alt):
    kok = proje()
    hedef = kok / ("05_ORNEKLER" if komut == "ornek" else "06_HAZIRLIK")
    if not alt:
        hedef.mkdir()
    set_dizini = kok / alt if alt else hedef
    assert _ana(kok, komut, set_dizini, *ek) == 2
    assert "set klasör" in capsys.readouterr().err
    assert not hedef.exists() or not list(hedef.iterdir())


def test_sembolik_bag_reddedilir(proje, capsys, monkeypatch):
    kok = proje()
    monkeypatch.setattr(surdurme.os.path, "islink", lambda y: str(y).endswith("05_ORNEKLER"))
    assert _calistir("ornek", kok) == 2
    assert "sembolik bağ" in capsys.readouterr().err and not (kok / "05_ORNEKLER").exists()


def test_yerlestirme_yarida_kalirsa_eskiler_geri_gelir(proje, monkeypatch):
    kok = proje()
    assert _calistir("ornek", kok) == 0
    once = {p.name: p.read_bytes() for p in (kok / "05_ORNEKLER").iterdir()}
    for p in (kok / "05_ORNEKLER").iterdir():
        p.write_bytes(b"eski " + once[p.name][:20])
    once = {p.name: p.read_bytes() for p in (kok / "05_ORNEKLER").iterdir()}
    gercek, sayac = surdurme.os.replace, []

    def patla(a, b):
        sayac.append(1)
        if len(sayac) == 6:
            raise OSError("disk dolu")
        gercek(a, b)

    monkeypatch.setattr(surdurme.os, "replace", patla)
    assert _calistir("ornek", kok, "--uzerine-yaz") == 2
    assert {p.name: p.read_bytes() for p in (kok / "05_ORNEKLER").iterdir()} == once
    assert not list(kok.glob(".surdurme-*"))


def test_ornek_kopyada_gercek_kayit_kalmaz(proje):
    from openpyxl.comments import Comment
    kok = proje()
    for kod in ("YS-FR-04", "YS-BG-PN-03"):
        yol = _asil(kok, kod)
        wb = load_workbook(yol)
        wb.properties.creator = wb.properties.lastModifiedBy = "Ayşe Gerçek"
        wb.properties.description = wb.properties.keywords = "Ayşe Gerçek"
        ws = wb.worksheets[1]
        ws["A4"].comment = Comment("Ayşe Gerçek notu", "Ayşe Gerçek")
        ws["A5"].value = "Ayşe Gerçek kaydı"
        bilgi = wb["Bilgi"]
        for i, etiket in enumerate(("Hazırlayan:", "ONAYLAYAN :", "Onay Tarihi", "Kontrol eden"), start=60):
            bilgi.cell(i, 2).value, bilgi.cell(i, 3).value, bilgi.cell(i, 4).value = etiket, "Ayşe Gerçek", "Ayşe Gerçek"
        wb.create_sheet("Eski kayıtlar")["A1"] = "Ayşe Gerçek"
        gizli = wb.create_sheet("Yedek")
        gizli["A1"], gizli.sheet_state = "Ayşe Gerçek", "hidden"
        liste = wb.create_sheet("Listeler") if "Listeler" not in wb.sheetnames else wb["Listeler"]
        liste["Z1"], liste.sheet_state = "seçenek", "hidden"
        wb.save(yol)
    assert _calistir("ornek", kok) == 0
    for parca in ("FR-04", "PN-03"):
        wb = load_workbook(_ornek(kok, parca))
        assert "Ayşe" not in _hucre_metni(_ornek(kok, parca))
        assert not any(c.comment for ws in wb.worksheets for r in ws.iter_rows() for c in r)
        p = wb.properties
        assert "Ayşe" not in f"{p.creator} {p.lastModifiedBy} {p.description} {p.keywords}" and p.title
        assert not {"Eski kayıtlar", "Yedek"} & set(wb.sheetnames)
        assert wb["Listeler"].sheet_state == "hidden" and wb["Listeler"]["Z1"].value == "seçenek"


def test_tetkik_programi_hazir_satirlar_silinir(proje):
    kok = proje("iso-9001")
    assert _calistir("ornek", kok) == 0
    wb = load_workbook(_ornek(kok, "PN-05"))
    (satir,) = _satirlar(wb["Program"])
    assert "[ÖRNEK]" in satir["Madde / Süreç"] and satir["Bölüm"] == "Destek Sorumlusu"
    assert "Tetkikçiler" not in wb.sheetnames


def test_tetkik_programi_baslik_satiri_dort_varsayilmaz(proje):
    kok = proje("iso-9001")
    yol = _asil(kok, "YS-KY-PN-05")
    wb = load_workbook(yol)
    wb["Program"].insert_rows(1, 2)
    wb.save(yol)
    assert _calistir("ornek", kok) == 0
    ws = load_workbook(_ornek(kok, "PN-05"))["Program"]
    assert ws["A6"].value == "Madde / Süreç" and "[ÖRNEK]" in ws["A7"].value and not ws["A8"].value


@pytest.mark.parametrize("bozma", ["baslik", "sayfa"])
def test_tetkik_programi_taninmazsa_acik_hata(proje, capsys, bozma):
    kok = proje("iso-9001")
    _kaydet(_asil(kok, "YS-KY-PN-05"), {"Program" if bozma == "baslik" else "Plan": [["x"], ["Ad", "Soyad"]]})
    assert _calistir("ornek", kok) == 2
    hata = capsys.readouterr().err
    assert "YS-KY-PN-05" in hata and "tanınmadı" in hata and "Traceback" not in hata
    assert not (kok / "05_ORNEKLER").exists()


def test_eslemede_olmayan_tetkik_programi_soylenir(proje, capsys):
    kok = proje("iso-9001")
    _kaydet(kok / "03_Kayitlar" / "YS-PN-03 İç Tetkik Programı.xlsx", {"Program": [["x"]]})
    assert _calistir("ornek", kok) == 0
    assert "YS-PN-03 İç Tetkik Programı.xlsx" in capsys.readouterr().out


def test_bulgu_sayisi_oturum_ve_standarda_gore(proje):
    s = _senaryo("iso-27001")
    s["tetkik"]["oturumlar"].append({"surec": "SR-06", "tetkikci_rol": "Kalite Yöneticisi", "sorular": [
        {"std": "iso-27001", "madde": _nolar("iso-27001")[0], "soru": "Liste güncel mi?", "kanit": "Liste güncel.",
         "sonuc": "Uygun", "bulgu_no": None}]})
    profil = _profil("iso-27001")
    profil["standartlar"].append({"kod": "iso-9001", "surum": "2026", "durum": "planlandi"})
    ek = copy.deepcopy(s["tetkik"]["oturumlar"][1])
    ek["sorular"][0].update(std="iso-9001", madde=_nolar("iso-9001")[0])
    s["tetkik"]["oturumlar"].append(ek)
    s["ygg"]["girdiler"][0]["maddeler"].append({"std": "iso-9001", "madde": _ygg_maddesi("iso-9001")})
    kok = proje(senaryo=s)
    _json(kok / "00_HAFIZA" / "proje_profili.json", profil)
    assert _calistir("ornek", kok) == 0
    satirlar = _satirlar(load_workbook(_ornek(kok, "PN-03"))["Tetkik Programı"])
    assert [x["Bulgu Sayısı (Majör/Minör/Gözlem)"] for x in satirlar] == ["0/1/0", "0/0/0"]


def test_kpi_ornegi_temiz_uretilir(proje):
    kok = proje()
    profil = _profil("iso-27001")
    ikinci = _surec("iso-27001") | {"no": "SR-07", "ad": "Satın Alma"}
    for i, k in enumerate(ikinci["kpi"], start=1):
        k["no"] = f"KPI-07-{i}"
    profil["surecler"].append({a: ikinci[a] for a in ("no", "ad", "tur", "sahip_rol", "kart")})
    _json(kok / "00_HAFIZA" / "proje_profili.json", profil)
    _json(kok / "00_HAFIZA" / "surecler" / "SR-07.json", ikinci)
    yol = _asil(kok, "YS-FR-06")
    wb = load_workbook(yol)
    _hucre(wb["Eylem Planı"], 5, "Faaliyet").value = "Gerçek eylem"
    wb["Tanımlar"]["C20"] = "Gerçek gösterge"
    wb.save(yol)
    assert _calistir("ornek", kok) == 0
    dosya = _ornek(kok, "FR-06")
    wb = load_workbook(dosya)
    assert "Gerçek" not in _hucre_metni(dosya) and [n for n in wb.sheetnames if n.startswith("Ölçüm")] == ["Ölçüm 2027"]
    tanim = _satirlar(wb["Tanımlar"])
    assert [x["KPI No"] for x in tanim] == ["KPI-06-1", "KPI-06-2", "KPI-06-3"]
    assert all(x["Gösterge"].startswith("[ÖRNEK] ") for x in tanim)
    assert [wb["Ölçüm 2027"].cell(r, 1).value for r in (5, 6, 7)] == ["ÖRN-KPI-06-1", "ÖRN-KPI-06-2", "ÖRN-KPI-06-3"]


def test_yazilamayan_alan_listelenir_ve_cikis_3(proje, capsys):
    s = _senaryo("iso-9001")
    del s["dofler"][0]["benzer_var_mi"]
    kok = proje("iso-9001", s)
    yol = _asil(kok, "YS-FR-04")
    wb = load_workbook(yol)
    _hucre(wb["DÖF"], 4, "Sorumlu").value = "Kim"
    wb.save(yol)
    assert _calistir("ornek", kok) == 3
    cikti = capsys.readouterr().out
    for parca in (yol.name, "DÖF", "Sorumlu", "Destek Sorumlusu", "Benzer Uygunsuzluk", "Erişim kayıtlarında"):
        assert parca in cikti, parca
    assert len(list((kok / "05_ORNEKLER").iterdir())) == 5
    assert "3" in surdurme.__doc__.split("Cikis kodlari")[1]


@pytest.mark.parametrize("std", list(STD))
def test_eslenen_butun_sutunlar_dolar(proje, std):
    esleme = json.loads((ORTAK_SCRIPTS / "surdurme_esleme.json").read_text(encoding="utf-8"))["standartlar"][std]
    kok = proje(std)
    assert _calistir("ornek", kok) == 0
    wb = load_workbook(_ornek(kok, "FR-04"))
    (satir,) = _satirlar(wb[esleme["dof"]["sayfa"]])
    assert not [b for b in esleme["dof"]["sutunlar"].values() if satir[b] in (None, "")]
    metin = " ".join(map(str, satir.values()))
    for parca in ("Destek Sorumlusu", "SR-06", "Erişim kayıtlarında", "20 kayıt örneklenir", "Kalite Yöneticisi",
                  "Etkin", "R-01", "Minör"):
        assert parca in metin, parca
    if form := esleme["tetkik_programi"]:
        parca = form["kod"].split("-", 1)[1]
        (satir,) = _satirlar(load_workbook(_ornek(kok, parca))[form["sayfa"]])
        assert not [b for a, b in form["sutunlar"].items()
                    if (not a.startswith("ay_") or a == "ay_2") and satir[b] in (None, "")]


def test_serbest_metin_etkinlik_birlikte_yazilir(proje, capsys):
    kok = proje("iso-9001")
    yol = _asil(kok, "YS-FR-04")
    wb = load_workbook(yol)
    ws = wb["DÖF"]
    ws.data_validations.dataValidation = [d for d in ws.data_validations.dataValidation if "N5" not in d.sqref]
    wb.save(yol)
    assert _calistir("ornek", kok) == 0
    (satir,) = _satirlar(load_workbook(_ornek(kok, "FR-04"))["DÖF"])
    for parca in ("Etkin", "20 kayıt örneklenir.", "12.04.2027", "Kalite Yöneticisi"):
        assert parca in satir["Etkinlik Doğrulama"]
    assert satir["Risk ve Fırsatlar Güncellendi mi?"] == "Evet" and satir["İlgili Süreç"].startswith("SR-06")


def _sade_fr02(kok: Path) -> None:
    """Teslim setindeki gibi: tek 'Standart ve madde' sutunu, bulgu sayfasi yok, 'Tetkik Bilgisi' sayfasi."""
    ust = [["Sorular"], ["x"], [None]]
    alanlar = ["Rapor no", "Tetkik tarihi", "Tetkik edilen süreç ve görüşülen rol", "Tetkikçi",
               "Tetkikçi bu sürecin işini yapıyor mu? (Hayır olmalı)", "Kapsam: standart ve maddeler",
               "Uygunsuzluk sayısı ve YS-FR-04 numaraları", "Genel sonuç", "Genel Müdür'e bildirildiği tarih"]
    _kaydet(kok / "03_Kayitlar" / "YS-FR-02 İç Tetkik Soru Listesi ve Bulgu Formu.xlsx",
            {"Sorular": ust + [["Süreç", "Standart ve madde", "Soru", "İstenecek kanıt", "Sonuç", "Tetkikçi notu"],
                               ["SR-06", "ISO 9001: 4.1", "Gerçek soru?", "Gerçek kanıt"]],
             "Tetkik Bilgisi": ust + [["Alan", "Bilgi"], *([a, "Gerçek"] for a in alanlar)]},
            ("Sorular", "E5:E500", '"Uygun,Gözlem,Küçük uygunsuzluk,Büyük uygunsuzluk"'))


def test_teslim_setindeki_soru_listesi_dolar(proje, capsys):
    kok = proje("iso-9001")
    _sade_fr02(kok)
    assert _calistir("ornek", kok) == 0, capsys.readouterr().out
    dosya = _ornek(kok, "FR-02")
    wb = load_workbook(dosya)
    assert "Gerçek" not in _hucre_metni(dosya)
    (soru,) = _satirlar(wb["Sorular"])
    assert soru["Sonuç"] == "Küçük uygunsuzluk" and soru["Standart ve madde"] == f"ISO 9001: {_nolar('iso-9001')[0]}"
    assert soru["İstenecek kanıt"] and "Talep 14" in soru["Tetkikçi notu"] and "ÖRN-B-01" in soru["Tetkikçi notu"]
    (bulgu,) = _satirlar(wb["Bulgular (örnek)"])
    assert bulgu["Bulgu No"] == "ÖRN-B-01" and "[ÖRNEK]" in bulgu["Bulgu"]
    bilgi = {s["Alan"]: s["Bilgi"] for s in _satirlar(wb["Tetkik Bilgisi"])}
    assert "ÖRN-TT-01" in bilgi["Rapor no"] and "10.02.2027" in bilgi["Tetkik tarihi"]
    assert "ÖRN-DÖF-01" in bilgi["Uygunsuzluk sayısı ve YS-FR-04 numaraları"]
    assert not bilgi["Genel Müdür'e bildirildiği tarih"]
    assert all(v.startswith("[ÖRNEK] ") for v in bilgi.values() if v)


def test_dis_tetkikci_rolu_kabul_edilir(proje):
    s = _senaryo("iso-27001")
    s["tetkik"]["bas_tetkikci_rol"] = s["tetkik"]["oturumlar"][0]["tetkikci_rol"] = "Dış tetkikçi"
    assert _calistir("ornek", proje(senaryo=s)) == 0
    s["dofler"][0]["sorumlu_rol"] = "Dış tetkikçi"
    assert any("profildeki roller" in h for h in surdurme.dogrula(s, _profil("iso-27001"), [_surec("iso-27001")]))


def _soru(alan, deger):
    return _boz(f"tetkik.oturumlar.0.sorular.0.{alan}", deger)


@pytest.mark.parametrize("boz,beklenen", [
    (_boz("sema_surum", "2"), "sema_surum"),
    (_boz("donem", True), "donem"),
    (_boz("donem", 27), "donem"),
    (_soru("sonuc", "Uygun"), "Uygun sonuçta"),
    (_soru("sonuc", "Majör"), "ÖRN-B-01 ile aynı"),
    (_soru("madde", _nolar("iso-27001")[1]), "ÖRN-B-01 ile aynı"),
    (_boz("dofler.0.termin", "2027-01-01"), "termin açılıştan"),
    (_boz("ygg.kararlar.0.termin", "2027-04-01"), "YGG tarihinden"),
    (_boz("dofler.0.durum", "Bitti"), "durum"),
    (_boz("dofler.0.ys_degisikligi", "Belki"), "ys_degisikligi"),
    (_boz("dofler.0.etkinlik_sonucu", "İyi"), "etkinlik_sonucu"),
    (_boz("dofler.0.benzer_var_mi", "Belki"), "benzer_var_mi"),
    (_boz("bulgular.0.kanit", "ÖRN-B-09 kaydı"), "ÖRN-B-09"),
    (_boz("aciklamalar.dof.0.neden", "KPI-99-1 izlenir."), "KPI-99-1"),
    (_boz("kpi_olcumleri.0.degerler", {"4": 90}), "henüz bitmemiş"),
])
def test_senaryo_tutarliligi(boz, beklenen):
    s = _senaryo("iso-27001")
    boz(s)
    hatalar = surdurme.dogrula(s, _profil("iso-27001"), [_surec("iso-27001")])
    assert any(beklenen in h for h in hatalar), hatalar


def _durum(kok: Path, bugun: str = "2026-12-30") -> str:
    assert _calistir("durum", kok, "--bugun", bugun) == 0
    return (kok / "00_HAFIZA" / "SURDURME_DURUMU.md").read_text(encoding="utf-8")


def test_dof_satirinda_sorumlu_termin_ve_etkinlik(proje):
    kok = proje("iso-9001")
    yol = _asil(kok, "YS-FR-04")
    wb = load_workbook(yol)
    ws = wb["DÖF"]
    for r, (no, sonuc) in enumerate((("DÖF-1", "Etkin değil"), ("DÖF-2", "Etkin"), ("DÖF-3", None)), start=5):
        for b, v in (("DÖF No", no), ("Durum", "Kapalı"), ("Sorumlu", "Destek Sorumlusu"),
                     ("Termin", datetime.date(2026, 5, 1)), ("Etkinlik Doğrulama", sonuc)):
            _hucre(ws, r, b).value = v
    wb.save(yol)
    rapor = _durum(kok)
    satirlar = {n: next((x for x in rapor.splitlines() if n in x), "") for n in ("DÖF-1", "DÖF-2", "DÖF-3")}
    assert "etkin bulunmadı, yeniden ele alınmalı" in satirlar["DÖF-1"]
    assert "Destek Sorumlusu" in satirlar["DÖF-1"] and "01.05.2026" in satirlar["DÖF-1"]
    assert not satirlar["DÖF-2"] and "doğrulanmamış" in satirlar["DÖF-3"]


@pytest.mark.parametrize("tarih", ["2027-05-01", "yakında"])
def test_gelecek_veya_gecersiz_etkinlik_tarihi_dogrulama_saymaz(proje, tarih):
    kok = proje()
    yol = _asil(kok, "YS-FR-04")
    wb = load_workbook(yol)
    ws = wb["DÖF Takip"]
    for b, v in (("DÖF No", "DÖF-4"), ("Durum", "Kapalı"), ("Doğrulayan", "Kalite Yöneticisi"),
                 ("Etkinlik Doğrulama Tarihi", tarih)):
        _hucre(ws, 5, b).value = v
    wb.save(yol)
    assert "DÖF-4: etkinliği doğrulanmamış" in _durum(kok)


@pytest.mark.parametrize("siklik,dolu,eksik", [
    ("Altı ayda bir", ["Şub"], []), ("Yarıyıllık", ["Ağu"], ["Oca–Haz"]), ("6 AYLIK", ["Haz"], []),
    ("2 ayda bir", ["Oca", "Nis"], ["May–Haz", "Tem–Ağu"]), ("İki aylık", ["Ara"], ["Oca–Şub"]),
    ("Yıllık", [], []), ("12 ayda bir", [], []), ("3 aylık", ["Ağu"], ["Oca–Mar", "Nis–Haz"]),
])
def test_kpi_donemi(siklik, dolu, eksik):
    degerler = [1 if a in dolu else None for a in surdurme.kpi_takip.AYLAR]
    sonuc = surdurme._eksik_donemler(siklik, degerler, 8)        # Eylul ayindayiz
    assert sonuc[:len(eksik)] == eksik and (eksik or not sonuc)


def test_hedef_disi_en_guncel_tek_olcum_ve_sayfa_adi(proje):
    kok = proje()
    yol = _asil(kok, "YS-FR-06")
    wb = load_workbook(yol)
    ws = wb["Ölçüm 2026"]
    ws.title = "Ölçüm-2026"
    _hucre(ws, 5, "Oca").value = 10
    eski = wb.copy_worksheet(ws)
    eski.title = "Ölçüm 2025"
    _hucre(ws, 5, "Oca").value = None
    _hucre(ws, 5, "Oca").value = 999999
    wb.save(yol)
    rapor = _durum(kok, "2026-03-15")
    hedef = rapor.split("## Hedef dışı göstergeler")[1].split("##")[0]
    assert "2025" not in hedef and "Ölçüm-2026" in rapor


def test_profildeki_her_standart_gorunur(proje):
    kok = proje()
    profil = _profil("iso-27001")
    profil["standartlar"].append({"kod": "iso-9001", "surum": "2026", "durum": "planlandi"})
    _json(kok / "00_HAFIZA" / "proje_profili.json", profil)
    metin = _takvim(kok, [("iso-27001", "2027-03-15")])
    assert "ISO 9001 belge tarihi: bilgi verilmedi" in metin
    assert "ISO 9001 sonraki denetim tarihi: bilgi verilmedi" in metin
    assert "ISO 9001 denetimi: bilgi verilmedi" in _durum(kok)


@pytest.mark.parametrize("veri", [
    {"son_ygg": "2027-06-01"}, {"son_ic_tetkik": "2027-01-01"}, {"son_ygg": 2026}, [], {"belgelendirme": "yok"},
    {"belgelendirme": ["iso-27001"]}, {"belgelendirme": [{"std": "iso-27001", "sonraki_denetim": "mart"}]},
    {"belgelendirme": [{"std": ["iso-27001"]}]},
])
@pytest.mark.parametrize("komut", ["durum", "takvim"])
def test_surdurme_json_hatalari(proje, capsys, komut, veri):
    kok = proje()
    _json(kok / "00_HAFIZA" / "surdurme.json", veri)
    assert _calistir(komut, kok, "--bugun", "2026-12-30") == 2
    assert "surdurme.json" in capsys.readouterr().err


def test_butun_acilamayan_dosyalar_ve_excel_olmayan_form(proje):
    kok = proje()
    for kod in ("YS-FR-04", "YS-FR-06"):
        _asil(kok, kod + " ").unlink()
        Document().save(str(kok / "03_Kayitlar" / f"{kod} Liste.docx"))
    for ad in ("notlar.xlsx", "YS-FR-04 ikinci kopya.xlsx", "YS-EK-09 Sunum.pptx", "kapak.docx"):
        (kok / "03_Kayitlar" / ad).write_bytes(b"bozuk")
    rapor = _durum(kok)
    for ad in ("notlar.xlsx", "YS-FR-04 ikinci kopya.xlsx", "YS-EK-09 Sunum.pptx", "kapak.docx"):
        assert ad in rapor, ad
    assert "YS-FR-04 Liste.docx: Excel dosyası değil" in rapor
    assert "YS-FR-06 Liste.docx: Excel dosyası değil" in rapor


def test_takvim_yapilmis_tetkik_ve_ygg(proje):
    kok = proje()
    _json(kok / "00_HAFIZA" / "surdurme.json", {
        "son_ic_tetkik": "2026-11-01", "son_ygg": "2026-01-10",
        "belgelendirme": [{"std": "iso-27001", "sonraki_denetim": {"tur": "gozetim-1", "tarih": "2027-03-15"}}]})
    assert _calistir("takvim", kok, "--bugun", "2026-12-30") == 0
    satirlar = _tablo((kok / "00_HAFIZA" / "SURDURME_TAKVIMI.md").read_text(encoding="utf-8"))
    kalan = {s[2].split(":")[0].split(" (")[0]: s[1] for s in satirlar}
    assert kalan["İç tetkik"] == "yapıldı (01.11.2026)"
    assert kalan["Yönetimin gözden geçirmesi"] == "47"          # 14 ay once: sayilmaz


# ------------------------------------------------------------------ excel
def test_form_doldur_dizi_formulu_bos_sayfa_ve_listeler():
    from openpyxl.worksheet.formula import ArrayFormula
    bos = Workbook().active         # ayri kitap: oku() bakilan satiri olusturur
    assert form_doldur.baslik_bul(bos, ["No"]) is None and form_doldur.oku(bos, 4) == []
    wb = Workbook()
    ws = wb.active
    ws.append(["No", "A", "B", "C"])
    ws["B2"] = ArrayFormula("B2", "=SUM(1)")
    liste = wb.create_sheet("Liste")
    liste["A1"], liste["A2"] = "x", "y"
    for sqref, f in (("A2:A3", "Liste!$A$1:$A$2"), ("C2:C3", "=Liste!$A$1:$A$2"), ("D2:D3", '="x,y"')):
        dv = DataValidation(type="list", formula1=f)
        ws.add_data_validation(dv)
        dv.add(sqref)
    _, atlanan = form_doldur.yaz(ws, 1, [{"No": "z", "A": "1", "B": "z", "C": "z"}])
    assert atlanan == {"No", "A", "B", "C"} and isinstance(ws["B2"].value, ArrayFormula)
    form_doldur.temizle(ws, 1)
    assert isinstance(ws["B2"].value, ArrayFormula)
    form_doldur.yaz(ws, 1, [{"No": "x"}, {"No": "y"}, {"No": ("q", "x")}])
    assert ws["A4"].value == "x" and all("A4" in d.sqref for d in ws.data_validations.dataValidation
                                         if "A2" in d.sqref)


def test_bant_ustbilgiler_dolu_hucre_ve_satir_yuksekligi(proje):
    s = _senaryo("iso-27001")
    s["dofler"][0]["faaliyet"] = "Onay alanı zorunlu yapılır. " * 30
    kok = proje(senaryo=s)
    yol = _asil(kok, "YS-FR-04")
    wb = load_workbook(yol)
    wb["Özet"]["A3"] = "Dolu başlık"
    wb.save(yol)
    assert _calistir("ornek", kok) == 0
    wb = load_workbook(_ornek(kok, "FR-04"))
    ozet = wb["Özet"]
    assert ozet["A3"].value == "Dolu başlık" and ozet["A1"].value and BANT not in str(ozet["A1"].value)
    assert any(BANT in str(c.value) for r in ozet.iter_rows(max_row=3) for c in r)
    for ws in wb.worksheets:
        if ws.sheet_state == "visible":
            assert BANT == ws.firstHeader.center.text == ws.evenHeader.center.text
    assert wb["DÖF Takip"].row_dimensions[5].height > 60


# ------------------------------------------------------------------ basili gorunum
def _dof_ornegi(proje, std="iso-9001", dof_sayisi=1):
    s = _senaryo(std)
    s["dofler"][0]["nedenler"][-1] += "."
    if dof_sayisi == 2:
        s["bulgular"].append(s["bulgular"][0] | {"no": "ÖRN-B-02", "dof_no": "ÖRN-DÖF-02"})
        s["tetkik"]["oturumlar"][0]["sorular"].append(
            s["tetkik"]["oturumlar"][0]["sorular"][0] | {"bulgu_no": "ÖRN-B-02"})
        s["dofler"].append(s["dofler"][0] | {"no": "ÖRN-DÖF-02", "bulgu_no": "ÖRN-B-02"})
        s["ygg"]["kararlar"][0]["dayanak"].append("ÖRN-DÖF-02")
    kok = proje(std, s)
    assert _calistir("ornek", kok) == 0
    return kok


def test_okunur_gorunum_sayfasi(proje):
    wb = load_workbook(_ornek(_dof_ornegi(proje, dof_sayisi=2), "FR-04"))
    assert wb.sheetnames.index("Okunur görünüm") == wb.sheetnames.index("DÖF") + 1
    ws, form = wb["Okunur görünüm"], wb["DÖF"]
    basliklar = [c.value for c in form[4]]
    satirlar = [(a, b) for a, b in ws.iter_rows(min_row=4, max_col=2, values_only=True)]
    assert [a for a, _ in satirlar if a] == (["Alan", *basliklar]) * 2
    kayit = dict(satirlar[1:len(basliklar) + 1])
    assert kayit["DÖF No"] == "ÖRN-DÖF-01" and kayit["Termin"] == "10.03.2027"
    assert kayit["Uygunsuzluk Tanımı"] == _hucre(form, 5, "Uygunsuzluk Tanımı").value
    assert len(kayit["Kök Neden"].split("\n")) == 5 and ".." not in kayit["Kök Neden"]
    assert _hucre(form, 6, "DÖF No").value == "ÖRN-DÖF-02"           # asil satir formda da durur
    assert ws.page_setup.orientation == "portrait" and ws.page_setup.paperSize == 9
    assert ws.sheet_properties.pageSetUpPr.fitToPage and ws.page_setup.fitToHeight == 0


def test_bos_satirlar_sayfa_uretmez(proje):
    kok = proje("iso-9001")
    _sade_fr02(kok)
    yol = _asil(kok, "YS-FR-02")
    wb = load_workbook(yol)
    for r in range(6, 140):
        wb["Sorular"].cell(r, 1).value = "gerçek"
        wb["Sorular"].row_dimensions[r].height = 60
    wb.save(yol)
    assert _calistir("ornek", kok) == 0
    ws = load_workbook(_ornek(kok, "FR-02"))["Sorular"]
    assert ws.print_area.endswith("$F$8")           # veri satiri 5 + 3
    assert all(ws.row_dimensions[r].height is None for r in range(6, 140))
    wb = load_workbook(_ornek(kok, "FR-04"))
    assert wb["DÖF"].print_area.endswith("$8") and wb["DÖF"].row_dimensions[20].height is None


def _bant_hucresi(ws):
    return next(c for r in ws.iter_rows(max_row=3) for c in r if c.value == BANT)


def test_bant_kesilmeyen_yerde(proje):
    wb = load_workbook(_ornek(_dof_ornegi(proje), "FR-04"))
    for ws in wb.worksheets:
        if ws.sheet_state != "visible":
            continue
        h = _bant_hucresi(ws)
        genislik = 0
        for i in range(h.column, h.column + 20):
            if i > h.column and ws.cell(h.row, i).value not in (None, ""):
                break
            genislik += ws.column_dimensions[chr(64 + i)].width or 8.43
        assert genislik >= 28, (ws.title, h.coordinate, genislik)


@pytest.mark.parametrize("sayfa", ["Bulgular (örnek)", "Neden böyle yazıldı", "Okunur görünüm"])
def test_eklenen_sayfalar_bicimli(proje, sayfa):
    s = _senaryo("iso-9001")
    s["bulgular"][0]["sart"] = "Kapanışta müşteri onayı alınır ve kayda eklenir. " * 6
    kok = proje("iso-9001", s)
    _sade_fr02(kok)
    yol = _asil(kok, "YS-FR-02")
    wb = load_workbook(yol)
    for c in wb["Sorular"][4]:
        c.fill, c.font = PatternFill("solid", fgColor="1F3864"), Font(bold=True, color="FFFFFF")
    wb.save(yol)
    assert _calistir("ornek", kok) == 0
    wb = load_workbook(_ornek(kok, "FR-04" if sayfa == "Okunur görünüm" else "FR-02"))
    ws = wb[sayfa]
    form = wb["DÖF" if sayfa == "Okunur görünüm" else "Sorular"]
    assert ws["A4"].fill.fgColor.rgb == form["A4"].fill.fgColor.rgb
    assert ws["A4"].font.color.rgb == form["A4"].font.color.rgb
    assert all(c.border.left.style and c.border.bottom.style for r in ws.iter_rows(min_row=4, max_row=5) for c in r)
    assert ws.page_setup.paperSize == 9 and ws.sheet_properties.pageSetUpPr.fitToPage
    assert ws.page_setup.fitToWidth == 1 and ws.page_setup.fitToHeight == 0
    assert ws.page_setup.orientation == ("portrait" if sayfa == "Okunur görünüm" else "landscape")
    if sayfa == "Bulgular (örnek)":
        # 300 karakter, 30 genislikte sutun: en az 10 satir + pay
        assert ws.row_dimensions[5].height >= 140


def test_word_bandi_yalniz_ust_bilgide_kirmizi_kalin(proje):
    kok = proje()
    assert _calistir("ornek", kok) == 0
    d = Document(str(_ornek(kok, "FR-03")))
    assert BANT not in _docx_metni(_ornek(kok, "FR-03"))
    (bant,) = [p for p in d.sections[0].header.paragraphs if BANT in p.text]
    (run,) = bant.runs
    assert run.bold and str(run.font.color.rgb) == "C00000"


def test_takvim_tek_denetim_ustte_bir_kez_ve_donemler_birlesik(proje):
    kok = proje()
    _json(kok / "00_HAFIZA" / "surdurme.json", {"belgelendirme": [
        {"std": std, "belge_tarihi": "2026-03-20", "sonraki_denetim": {"tur": "gozetim-1", "tarih": "2027-03-15"}}
        for std in ("iso-9001", "iso-27001")]})
    assert _calistir("takvim", kok, "--bugun", "2026-12-30") == 0
    metin = (kok / "00_HAFIZA" / "SURDURME_TAKVIMI.md").read_text(encoding="utf-8")
    ust, tablo = metin.split("| Tarih |")
    assert "ISO 9001, ISO/IEC 27001 — 1. gözetim denetimi" in ust
    assert "gözetim denetimi" not in tablo and "1. gözetim dönemi" not in tablo
    satirlar = _tablo(metin)
    assert [s[2] for s in satirlar if "2. gözetim" in s[2]] == ["ISO 9001, ISO/IEC 27001 — 2. gözetim dönemi"]
    assert len(satirlar) == 7 + 1 + 2


def test_takvim_iki_denetimde_satirda_kisa_ad(proje):
    satirlar = _tablo(_takvim(proje(), [("iso-27001", "2027-03-15"), ("iso-9001", "2027-03-15"),
                                        ("iso-10002", "2027-09-01")]))
    assert sum("(ISO/IEC 27001, ISO 9001 — 1. gözetim denetimi)" in s[2] for s in satirlar) == 7
    assert sum("(ISO 10002 — 1. gözetim denetimi)" in s[2] for s in satirlar) == 7


def test_word_ciktilari_firma_paletini_kullanir(proje):
    """Onayli palet varken YGG tutanagi ve hazirlik belgesi varsayilan lacivertte kalmaz."""
    import zipfile
    kok = proje()
    yol = kok / "00_HAFIZA" / "proje_profili.json"
    profil = json.loads(yol.read_text(encoding="utf-8"))
    profil["kurumsal_kimlik"] = {**(profil.get("kurumsal_kimlik") or {}), "palet": {
        "ana": "1D5C4A", "vurgu": "985B1D", "zemin": "EBF0EF", "cizgi": "BBCEC9", "onay_tarihi": "2026-12-24"}}
    _json(yol, profil)
    assert _calistir("ornek", kok) in (0, 3)
    assert _calistir("hazirlik", kok, "--tur", "ygg", "--bugun", "2026-12-30") == 0
    for belge in (_ornek(kok, "FR-03"), next((kok / "06_HAZIRLIK").glob("*.docx"))):
        with zipfile.ZipFile(belge) as z:
            xml = z.read("word/document.xml").decode("utf-8") + z.read("word/styles.xml").decode("utf-8")
        assert "1D5C4A" in xml, belge.name
        assert "1F4E79" not in xml, belge.name


def test_ortak_formlarla_uretilen_soru_listesi_ornege_donusur(proje):
    """Set formu ortak_formlar.py'den gelince ornek ayni sayfalara yazilir, ek sayfa acilmaz."""
    import ortak_formlar
    kok = proje("iso-9001")
    profil = json.loads((kok / "00_HAFIZA" / "proje_profili.json").read_text(encoding="utf-8"))
    ad = "İç Tetkik Soru Listesi ve Bulgu Formu"
    profil["dokumanlar"] = [d for d in profil.get("dokumanlar") or [] if d["kod"] != "YS-FR-02"] + [
        {"kod": "YS-FR-02", "ad": ad, "tur": "form", "rev": "00", "durum": "planlandi"}]
    cevap = {"tarih": "2026-12-01", "hazirlayan": ROLLER[1], "kontrol_eden": ROLLER[2],
             "onaylayan": ROLLER[0], "tetkik_sorulari": [], "birim_yoneticileri": [ROLLER[2]],
             "roller": {"ust_yonetim": ROLLER[0], "sistem_sorumlusu": ROLLER[1], "egitim_sorumlusu": ROLLER[1],
                        "bt_sorumlusu": ROLLER[3]}}
    for eski in (kok / "03_Kayitlar").glob("YS-FR-02*"):
        eski.unlink()
    ortak_formlar.soru_listesi(profil, cevap, {"proje_koku": str(kok)}, str(kok / "03_Kayitlar" / f"YS-FR-02 {ad}.xlsx"))
    assert _calistir("ornek", kok) == 0
    wb = load_workbook(_ornek(kok, "FR-02"))
    assert {"Tetkik Bilgisi", "Sorular", "Bulgular"} <= set(wb.sheetnames) and "Bulgular (örnek)" not in wb.sheetnames
    ws = wb["Sorular"]
    assert _hucre(ws, 5, "Görülen Kanıt").value and _hucre(ws, 5, "Sonuç").value in surdurme.SONUCLAR
    assert str(wb["Tetkik Bilgisi"]["B5"].value).startswith("[ÖRNEK]")
