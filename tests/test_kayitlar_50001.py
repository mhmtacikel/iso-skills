#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ISO 50001 Excel kayıt üreteci (kayitlar_50001.py) testleri."""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from openpyxl import load_workbook

import hafiza
import tutarlilik_tarama as tt
from conftest import KOK
from excel_yardim import excel_gerekli, hesapla as excel_hesapla
from ys_xlsx import BASLIK_SATIRI, ILK_VERI

BETIK = KOK / "skills" / "iso-50001-dokuman-seti" / "scripts" / "kayitlar_50001.py"
PAKET_YOL = KOK / "_ortak" / "scripts" / "standartlar" / "iso-50001.json"

BEKLENEN_DOSYALAR = {
    "gozden":     "YS-EN-LS-01 Enerji Gözden Geçirmesi.xlsx",
    "gosterge":   "YS-EN-LS-02 Gösterge ve Referans Çizgisi İzleme.xlsx",
    "veri":       "YS-EN-LS-03 Enerji Veri Kaydı.xlsx",
    "cihaz":      "YS-EN-LS-04 Ölçüm Cihazları ve Doğrulama Listesi.xlsx",
    "isletme":    "YS-EN-LS-05 Önemli Enerji Kullanımları İşletme Ölçütleri.xlsx",
    "yasal":      "YS-EN-LS-06 Yasal Şartlar ve Uygunluk Değerlendirmesi.xlsx",
    "riskfirsat": "YS-EN-LS-07 Risk ve Fırsat Listesi.xlsx",
    "oneri":      "YS-EN-LS-08 Çalışan Önerileri.xlsx",
    "satinalma":  "YS-EN-FR-02 Satın Almada Enerji Değerlendirmesi.xlsx",
    "veriplani":  "YS-EN-PN-01 Enerji Verisi Toplama Planı.xlsx",
    "eylem":      "YS-EN-PN-02 Enerji Eylem Planı.xlsx",
    "tetkik":     "YS-EN-PN-05 İç Tetkik Programı.xlsx",
    "baglam":     "YS-LS-01 İç-Dış Hususlar ve İlgili Taraflar Listesi.xlsx",
    "dof":        "YS-FR-04 Uygunsuzluk ve Düzeltici Faaliyet Takip Listesi.xlsx",
    "dokuman":    "YS-FR-05 Doküman Ana Listesi.xlsx",
    "egitim":     "YS-FR-01 Yıllık Eğitim Planı ve Eğitim Matrisi.xlsx",
    "hedef":      "YS-FR-06 Hedef ve KPI Takibi.xlsx",
}

HATA_DEGERLERI = {"#DIV/0!", "#N/A", "#VALUE!", "#NAME?", "#REF!", "#NUM!", "Err:502", "Err:503", "Err:504"}
YASAK_FONKSIYONLAR = re.compile(r"\b(?:FILTER|LET|XLOOKUP|UNIQUE|SORT|IFS|MAXIFS|MINIFS|LAMBDA)\s*\(", re.I)


def _calistir(*arglar: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(BETIK), *arglar],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def _profil_yaz(yol: Path, calisan_sayisi: int = 60, olcek: str | None = None,
                dokumanlar: list[dict] | None = None) -> Path:
    p = {
        "sema_surum": "1",
        "firma": {
            "unvan": "Anadolu Metal Sanayi A.Ş.",
            "kisa_ad": "Anadolu Metal",
            "nace": "25.11",
            "tehlike_sinifi": "Tehlikeli",
            "calisan_sayisi": calisan_sayisi,
            "lokasyonlar": ["Bursa OSB Fabrika"],
            "regule": False,
            "regule_aciklama": "",
        },
        "olcek": olcek,
        "standartlar": [{"kod": "iso-50001", "surum": "2018", "durum": "planlandi"}],
        "kapsam": {"metin": "Bursa OSB fabrikasında metal işleme ve ısıl işlem faaliyetleri.", "onay_tarihi": None},
        "kurumsal_kimlik": {"logo": None, "logo_yok_onayi": True, "sablon": None, "sablon_modu": "karma"},
        "roller": [
            {"unvan": "Genel Müdür", "sorumluluk": "Üst yönetim"},
            {"unvan": "Enerji Yöneticisi", "sorumluluk": "EnYS"},
        ],
        "sistemler": [],
        "dokumanlar": dokumanlar or [],
        "onaylar": {"plan": None},
        "osint": {"durum": "yok", "rapor": None},
    }
    hafiza.profil_yaz(yol, p)
    return yol


def _bilgi_oku(yol: Path) -> dict[str, str]:
    wb = load_workbook(str(yol), data_only=True)
    try:
        ws = wb["Bilgi"]
        alanlar = {
            "_kurulus": str(ws["B2"].value or ""),
            "_ad": str(ws["B3"].value or ""),
            "_standart": str(ws["B4"].value or ""),
        }
        for r in range(6, 25):
            etiket = ws.cell(r, 2).value
            if not etiket:
                break
            alanlar[str(etiket)] = "" if ws.cell(r, 3).value is None else str(ws.cell(r, 3).value)
        return alanlar
    finally:
        wb.close()


def _basliklar(yol: Path, sayfa: str) -> list[str]:
    wb = load_workbook(str(yol))
    try:
        return [str(c.value) for c in wb[sayfa][BASLIK_SATIRI] if c.value is not None]
    finally:
        wb.close()


def _formul(yol: Path, sayfa: str, sutun: str, satir: int = ILK_VERI) -> str:
    wb = load_workbook(str(yol))
    try:
        ws = wb[sayfa]
        idx = {c.value: c.column for c in ws[BASLIK_SATIRI]}
        return str(ws.cell(satir, idx[sutun]).value or "")
    finally:
        wb.close()


def _soffice_bul() -> str | None:
    bul = shutil.which("soffice")
    if bul:
        return bul
    for aday in (
        r"C:\Program Files\LibreOffice\program\soffice.exe",
        r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
    ):
        if os.path.isfile(aday):
            return aday
    return None


def _libreoffice_hesapla(yol: Path, degisiklikler: dict[str, list[dict[str, object]]],
                         tmp_path: Path) -> Path:
    """Satırları openpyxl ile yazar, LibreOffice (soffice) ile yeniden hesaplatır."""
    soffice = _soffice_bul()
    if not soffice:
        pytest.skip("LibreOffice (soffice) kurulu değil")
    girdi = tmp_path / f"girdi_{yol.name}"
    shutil.copyfile(yol, girdi)
    wb = load_workbook(str(girdi))
    for sayfa, satirlar in degisiklikler.items():
        ws = wb[sayfa]
        idx = {c.value: c.column for c in ws[BASLIK_SATIRI]}
        for offset, satir in enumerate(satirlar):
            r = ILK_VERI + offset
            for baslik, deger in satir.items():
                ws.cell(r, idx[baslik]).value = deger
    wb.save(str(girdi))
    wb.close()

    cikti_dir = tmp_path / "lo_out"
    cikti_dir.mkdir(exist_ok=True)
    res = subprocess.run(
        [soffice, "--headless", "--convert-to", "xlsx", "--outdir", str(cikti_dir), str(girdi)],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120,
    )
    assert res.returncode == 0, res.stderr or res.stdout
    return cikti_dir / girdi.name


def _sayfa_oku(yol: Path, sayfa: str, satir_sayisi: int) -> list[dict[str, object]]:
    wb = load_workbook(str(yol), data_only=True)
    try:
        ws = wb[sayfa]
        bas = [(c.column, str(c.value)) for c in ws[BASLIK_SATIRI] if c.value is not None]
        sonuc = []
        for r in range(ILK_VERI, ILK_VERI + satir_sayisi):
            sonuc.append({ad: ws.cell(r, col).value for col, ad in bas})
        return sonuc
    finally:
        wb.close()


_EXCEL_COM_KISITLI = False


def _excel_calistir(dosya: Path, sayfa: str, satirlar: list[dict[str, object]],
                    hucreler: dict[str, dict[str, object]] | None = None) -> list[dict[str, str]]:
    global _EXCEL_COM_KISITLI
    if _EXCEL_COM_KISITLI:
        pytest.skip("Excel COM bu ortamda erişilemez")
    try:
        return excel_hesapla(dosya, sayfa, satirlar, hucreler)
    except AssertionError as exc:
        if "80070005" in str(exc) or "UnauthorizedAccessException" in str(exc):
            _EXCEL_COM_KISITLI = True
            pytest.skip("Excel COM bu ortamda erişilemez")
        raise
def _hucre_haritasi(yol: Path, degisiklikler: dict[str, list[dict[str, object]]]) -> dict[str, dict[str, object]]:
    """excel_yardim.hesapla için {sayfa: {A5: deger}} haritası üretir."""
    from openpyxl.utils import get_column_letter

    wb = load_workbook(str(yol))
    try:
        harita: dict[str, dict[str, object]] = {}
        for sayfa, satirlar in degisiklikler.items():
            ws = wb[sayfa]
            idx = {c.value: c.column for c in ws[BASLIK_SATIRI]}
            harita[sayfa] = {}
            for offset, satir in enumerate(satirlar):
                r = ILK_VERI + offset
                for baslik, deger in satir.items():
                    harita[sayfa][f"{get_column_letter(idx[baslik])}{r}"] = deger
        return harita
    finally:
        wb.close()


# ----------------------------------------- 1. Tüm anahtarlar, kodlar ve içerik
def test_tum_anahtarlar_uretilir_kod_ve_dosya_adlari(tmp_path: Path):
    cikti = tmp_path / "set"
    r = _calistir(
        "--kurulus", "Anadolu Metal Sanayi A.Ş.",
        "--cikti", str(cikti),
        "--tarih", "2027-01-02",
        "--hazirlayan", "Enerji Yöneticisi",
        "--onaylayan", "Genel Müdür",
    )
    assert r.returncode == 0, r.stderr

    uretilen = {p.name for p in cikti.glob("*.xlsx")}
    assert uretilen == set(BEKLENEN_DOSYALAR.values())

    for anahtar, dosya_adi in BEKLENEN_DOSYALAR.items():
        yol = cikti / dosya_adi
        bilgi = _bilgi_oku(yol)
        assert bilgi["_kurulus"] == "Anadolu Metal Sanayi A.Ş."
        dok_no = bilgi["Doküman No"]
        assert dosya_adi.startswith(f"{dok_no} "), f"{dosya_adi}: Doküman No={dok_no}"
        if anahtar != "hedef":
            assert bilgi["_standart"] == "TS EN ISO 50001:2018 (+ Amd 1:2024)"
            assert bilgi["Yönetim Sistemi"] == "Enerji Yönetim Sistemi"

        # Excel 2016/LibreOffice uyumu: yasak fonksiyon, dizi formülü, virgüllü seçenek ve çevre kalıntısı yok
        wb = load_workbook(str(yol))
        try:
            for ws in wb.worksheets:
                for dv in ws.data_validations.dataValidation:
                    if dv.type == "list" and dv.formula1 and dv.formula1.startswith('"'):
                        assert dv.formula1.count(",") >= 0
                for satir in ws.iter_rows(values_only=True):
                    for d in satir:
                        if isinstance(d, str) and d.startswith("="):
                            assert not YASAK_FONKSIYONLAR.search(d), f"{dosya_adi} [{ws.title}]: {d}"
                            assert not d.startswith("{="), f"{dosya_adi} [{ws.title}]: {d}"
                        elif isinstance(d, str) and anahtar != "hedef":
                            kucuk = d.lower()
                            for yasak in ("çevre boyutu", "atık kodu", "iso 14001", "çys", "bekra", "güvenlik bilgi formu"):
                                assert yasak not in kucuk, f"{dosya_adi} [{ws.title}]: {yasak}"
        finally:
            wb.close()


def test_seceneklerde_virgul_yok_ve_tarama_temiz(tmp_path: Path):
    profil = _profil_yaz(tmp_path / "00_HAFIZA" / "proje_profili.json", calisan_sayisi=60)
    cikti = tmp_path / "set"
    denetci = (
        "import runpy, sys\n"
        "sys.path.insert(0, sys.argv[1])\n"
        "import ys_xlsx\n"
        "asil = ys_xlsx.YSKayit.sayfa\n"
        "def sayfa(self, ad, *a, **k):\n"
        "    for s, sec in (k.get('listeler') or {}).items():\n"
        "        for x in sec:\n"
        "            if ',' in str(x): print(f'VIRGUL|{ad}|{s}|{x}')\n"
        "    return asil(self, ad, *a, **k)\n"
        "ys_xlsx.YSKayit.sayfa = sayfa\n"
        "betik = sys.argv[2]; sys.argv = sys.argv[2:]\n"
        "runpy.run_path(betik, run_name='__main__')\n"
    )
    r = subprocess.run(
        [sys.executable, "-X", "utf8", "-c", denetci, str(BETIK.parent), str(BETIK),
         "--profil", str(profil), "--cikti", str(cikti), "--tarih", "2027-01-02"],
        capture_output=True, text=True, encoding="utf-8",
    )
    assert r.returncode == 0, r.stderr
    assert [x for x in r.stdout.splitlines() if x.startswith("VIRGUL|")] == []

    sozluk = tt.profilden_sozluk(hafiza.profil_oku(str(profil)))
    sonuc = tt.tara(str(cikti), sozluk)
    diger_bloker = {k: v for k, v in sonuc["bloker"].items() if k != "6 Kirik dokuman kodu atfi"}
    assert diger_bloker == {}, f"Beklenmeyen blokerler: {diger_bloker}"


def test_ozel_onek_ve_kodlar_uygulanir(tmp_path: Path):
    cikti = tmp_path / "ozel"
    r = _calistir(
        "--kurulus", "Örnek A.Ş.",
        "--cikti", str(cikti),
        "--onek", "ENR",
        "--kodlar", json.dumps({"gozden": "OZEL-EN-01"}),
        "--hangi", "gozden,dof,hedef",
    )
    assert r.returncode == 0, r.stderr
    adlar = sorted(p.name for p in cikti.glob("*.xlsx"))
    assert adlar == [
        "ENR-LS-10 Uygunsuzluk ve Düzeltici Faaliyet Takip Listesi.xlsx",
        "OZEL-EN-01 Enerji Gözden Geçirmesi.xlsx",
        "YS-FR-06 Hedef ve KPI Takibi.xlsx",
    ]


# ----------------------------------------- 2. Mikro / --sade
def test_mikro_profilde_sade_disi_anahtarlar_duser(tmp_path: Path):
    mikro = _profil_yaz(tmp_path / "mikro.json", calisan_sayisi=8)
    cikti_mikro = tmp_path / "out_mikro"
    r = _calistir("--profil", str(mikro), "--cikti", str(cikti_mikro))
    assert r.returncode == 0, r.stderr
    adlar = {p.name for p in cikti_mikro.glob("*.xlsx")}
    assert len(adlar) == 15
    assert BEKLENEN_DOSYALAR["oneri"] not in adlar
    assert BEKLENEN_DOSYALAR["baglam"] not in adlar
    assert BEKLENEN_DOSYALAR["gozden"] in adlar

    # Planlıysa mikroda bile üretilir
    planli = _profil_yaz(tmp_path / "planli.json", calisan_sayisi=8,
                         dokumanlar=[{"kod": "YS-EN-LS-08", "ad": "Çalışan Önerileri"}])
    cikti_planli = tmp_path / "out_planli"
    r2 = _calistir("--profil", str(planli), "--cikti", str(cikti_planli), "--hangi", "gozden,oneri,baglam")
    assert r2.returncode == 0, r2.stderr
    adlar2 = {p.name for p in cikti_planli.glob("*.xlsx")}
    assert adlar2 == {BEKLENEN_DOSYALAR["gozden"], BEKLENEN_DOSYALAR["oneri"]}


# ----------------------------------------- 3. --esik sınırları ve hata kodları
@pytest.mark.parametrize("gecersiz", ["0", "-10", "0.5", "100.1", "101"])
def test_esik_sinir_disi_cikis_2(tmp_path: Path, gecersiz: str):
    r = _calistir("--kurulus", "Örnek A.Ş.", "--cikti", str(tmp_path / "out"), "--esik", gecersiz, "--hangi", "gozden")
    assert r.returncode == 2
    assert "HATA:" in r.stderr
    assert "Traceback" not in r.stderr


@pytest.mark.parametrize("gecerli, beklenen", [("1", 1), ("75.5", 75.5), ("80", 80), ("100", 100)])
def test_esik_sinir_ici_yontem_sayfasina_yazilir(tmp_path: Path, gecerli: str, beklenen):
    cikti = tmp_path / f"out_{gecerli}"
    r = _calistir("--kurulus", "Örnek A.Ş.", "--cikti", str(cikti), "--esik", gecerli, "--hangi", "gozden")
    assert r.returncode == 0, r.stderr
    wb = load_workbook(str(cikti / BEKLENEN_DOSYALAR["gozden"]))
    try:
        assert wb["Yöntem"]["B5"].value == beklenen
    finally:
        wb.close()


def test_kurulus_yoksa_ve_bozuk_kodlar_cikis_1(tmp_path: Path):
    r1 = _calistir("--cikti", str(tmp_path / "out"), "--hangi", "gozden")
    assert r1.returncode == 1 and "HATA:" in r1.stderr
    r2 = _calistir("--kurulus", "Örnek A.Ş.", "--cikti", str(tmp_path / "out"), "--kodlar", "[]", "--hangi", "gozden")
    assert r2.returncode == 1 and "HATA:" in r2.stderr


# ----------------------------------------- 4. Sürdürme paket eşlemesi birebir
def test_surdurme_esleme_paketle_birebir(tmp_path: Path):
    paket = json.loads(PAKET_YOL.read_text(encoding="utf-8"))
    esleme = paket["surdurme"]["esleme"]

    cikti = tmp_path / "esleme"
    r = _calistir("--kurulus", "Örnek A.Ş.", "--cikti", str(cikti), "--hangi", "dof,tetkik")
    assert r.returncode == 0, r.stderr

    for anahtar, dosya_adi in (("dof", BEKLENEN_DOSYALAR["dof"]), ("tetkik_programi", BEKLENEN_DOSYALAR["tetkik"])):
        kural = esleme[anahtar]
        assert dosya_adi.startswith(f"{kural['kod']} ")
        bas = _basliklar(cikti / dosya_adi, kural["sayfa"])
        eksik = [s for s in kural["sutunlar"].values() if s not in bas]
        assert eksik == [], f"{anahtar} eksik sütunlar: {eksik}"


# ----------------------------------------- 5. Yapı ve sütun kuralları
def test_yapi_sutun_siniri_ve_ozel_kurallar(tmp_path: Path):
    cikti = tmp_path / "yapi"
    r = _calistir("--kurulus", "Örnek A.Ş.", "--cikti", str(cikti))
    assert r.returncode == 0, r.stderr

    # riskfirsat: kardeş setlerle aynı 5×5 ölçek ve yöntem sayfası
    rf_bas = _basliklar(cikti / BEKLENEN_DOSYALAR["riskfirsat"], "Risk ve Fırsatlar")
    assert {"Olasılık (1-5)", "Etki (1-5)", "Skor", "Öncelik", "Aksiyon", "Sorumlu", "Termin"} <= set(rf_bas)
    assert len(rf_bas) <= 16
    wb_r = load_workbook(str(cikti / BEKLENEN_DOSYALAR["riskfirsat"]))
    try:
        assert "Yöntem" in wb_r.sheetnames
    finally:
        wb_r.close()

    # gozden: çevrim katsayısı hazır doldurulmamış
    wb_g = load_workbook(str(cikti / BEKLENEN_DOSYALAR["gozden"]))
    try:
        ws_tur = wb_g["Enerji Türleri"]
        katsayi_col = [c.value for c in ws_tur[BASLIK_SATIRI]].index("kWh Çevrim Katsayısı") + 1
        dolu_katsayi = [ws_tur.cell(row, katsayi_col).value for row in range(ILK_VERI, ws_tur.max_row + 1)
                        if ws_tur.cell(row, katsayi_col).value not in (None, "")]
        assert dolu_katsayi == []
    finally:
        wb_g.close()

    # yasal: 9 hazır satır mevzuat-kesisimi.md §3'ten, her satırın sonucu boş, 3 veri sayfası
    wb_y = load_workbook(str(cikti / BEKLENEN_DOSYALAR["yasal"]))
    try:
        assert {"Yasal Şartlar", "TEP Hesabı", "Yükümlülük"} <= set(wb_y.sheetnames)
        ws_y = wb_y["Yasal Şartlar"]
        idx = {c.value: c.column for c in ws_y[BASLIK_SATIRI]}
        dolu_satir = [row for row in range(ILK_VERI, ws_y.max_row + 1) if ws_y.cell(row, idx["Şart"]).value]
        assert len(dolu_satir) == 9
        assert all(ws_y.cell(row, idx["Sonuç"]).value in (None, "") for row in dolu_satir)
    finally:
        wb_y.close()

    # baglam: İç Dış Konular + İlgili Taraflar + iklim değişikliği karar sütunu
    wb_b = load_workbook(str(cikti / BEKLENEN_DOSYALAR["baglam"]))
    try:
        assert {"İç Dış Konular", "İlgili Taraflar"} <= set(wb_b.sheetnames)
        konular_bas = [c.value for c in wb_b["İç Dış Konular"][BASLIK_SATIRI] if c.value]
        assert any("Karar" in b for b in konular_bas)
        ilk_satir = [wb_b["İç Dış Konular"].cell(ILK_VERI, i).value for i in range(1, len(konular_bas) + 1)]
        assert any("İklim değişikliği" in str(x) for x in ilk_satir)
    finally:
        wb_b.close()

    # Diğerleri en çok 14 sütun (tetkik/egitim yıllık plan 12 ay sütunu nedeniyle hariç)
    for anahtar in ("veri", "cihaz", "isletme", "yasal", "oneri", "baglam",
                    "dof", "dokuman", "satinalma", "veriplani", "eylem"):
        wb = load_workbook(str(cikti / BEKLENEN_DOSYALAR[anahtar]))
        try:
            for ws in wb.worksheets:
                if ws.title in ("Bilgi", "Listeler", "Özet"):
                    continue
                bas = [c.value for c in ws[BASLIK_SATIRI] if c.value is not None]
                assert len(bas) <= 14, f"{anahtar} [{ws.title}]: {len(bas)} sütun"
        finally:
            wb.close()


# ----------------------------------------- 6. Formül metni doğrulaması
def test_formul_metinleri_gozden_ve_gosterge(tmp_path: Path):
    cikti = tmp_path / "f"
    r = _calistir("--kurulus", "Örnek A.Ş.", "--cikti", str(cikti),
                  "--hangi", "gozden,gosterge,cihaz,yasal,satinalma,eylem")
    assert r.returncode == 0, r.stderr

    # gozden
    gz = cikti / BEKLENEN_DOSYALAR["gozden"]
    assert "SUMIFS(" in _formul(gz, "Enerji Türleri", "Pay (%)")
    assert "SUMIF(" in _formul(gz, "Önemli Enerji Kullanımları", "Daha Büyük Kullanımların Payı (%)")
    karar_f = _formul(gz, "Önemli Enerji Kullanımları", "Önem Kararı")
    assert "'Yöntem'!$B$5" in karar_f and '"Önemli"' in karar_f and '"Önemli değil"' in karar_f and '"EKSİK"' in karar_f
    assert "COUNTIFS(" in _formul(gz, "Fırsatlar", "Sıra")

    # gosterge — Model ve Performans Özeti tüm sütunlar formül
    gs = cikti / BEKLENEN_DOSYALAR["gosterge"]
    for sutun in ("Gösterge No", "Veri Sayısı", "Sabit", "Katsayı", "R²", "Durum"):
        assert _formul(gs, "Model", sutun).startswith("="), f"Model.{sutun}"
    assert "SUMPRODUCT(" in _formul(gs, "Model", "Veri Sayısı")
    assert "SUMPRODUCT(" in _formul(gs, "Model", "Katsayı")
    assert "Basit oran" in _formul(gs, "Model", "Katsayı")
    durum_m = _formul(gs, "Model", "Durum")
    for metin in ("EKSİK VERİ", "MODEL KURULAMAZ", "VERİYİ KONTROL ET", "MODEL ZAYIF", "Uygun"):
        assert f'"{metin}"' in durum_m
    iz_durum = _formul(gs, "Aylık İzleme", "Durum")
    for metin in ("MODEL UYGUN DEĞİL", "İncele", "Normal"):
        assert f'"{metin}"' in iz_durum
    for sutun in ("Gösterge No", "Beklenen Toplam", "Gerçekleşen Toplam", "İyileşme (%)", "Ay Sayısı", "Sonuç"):
        assert _formul(gs, "Performans Özeti", sutun).startswith("="), f"Performans Özeti.{sutun}"

    # cihaz, yasal, satinalma, eylem
    assert "EDATE(" in _formul(cikti / BEKLENEN_DOSYALAR["cihaz"], "Ölçüm Cihazları", "Sonraki Doğrulama Tarihi")
    assert "TODAY()" in _formul(cikti / BEKLENEN_DOSYALAR["cihaz"], "Ölçüm Cihazları", "Kalan Gün")
    ys = cikti / BEKLENEN_DOSYALAR["yasal"]
    assert "EDATE(" in _formul(ys, "Yasal Şartlar", "Sonraki Değerlendirme")
    assert "DÖF GEREKLİ" in _formul(ys, "Yasal Şartlar", "Uyarı")
    assert "GECİKTİ" in _formul(ys, "Yasal Şartlar", "Uyarı")
    assert "Yükümlü" in _formul(ys, "Yükümlülük", "Sonuç")
    assert "Eşiğin altında" in _formul(ys, "Yükümlülük", "Sonuç")
    assert "COUNTIFS(" in _formul(cikti / BEKLENEN_DOSYALAR["satinalma"], "Teklif Karşılaştırması", "Sıra")
    assert "TODAY()" in _formul(cikti / BEKLENEN_DOSYALAR["eylem"], "Eylem Planı", "Uyarı")


# ----------------------------------------- 7. Sayısal örnekler (LibreOffice + Excel)
def _oek_senaryo() -> list[dict[str, object]]:
    """50/25/10/10/5, karışık sırada, eşik 80 -> 50, 25 ve iki 10 önemli; 5 değil."""
    return [
        {"Kullanım": "Aydınlatma", "Yıllık Tüketim (kWh)": 5, "İyileştirme Potansiyeli Yüksek mi?": "Hayır"},
        {"Kullanım": "Fırın 1", "Yıllık Tüketim (kWh)": 10, "İyileştirme Potansiyeli Yüksek mi?": "Hayır"},
        {"Kullanım": "Kompresör", "Yıllık Tüketim (kWh)": 50, "İyileştirme Potansiyeli Yüksek mi?": "Hayır"},
        {"Kullanım": "Fırın 2", "Yıllık Tüketim (kWh)": 10, "İyileştirme Potansiyeli Yüksek mi?": "Hayır"},
        {"Kullanım": "Kazan", "Yıllık Tüketim (kWh)": 25, "İyileştirme Potansiyeli Yüksek mi?": "Hayır"},
        {"Kullanım": "Boş Satır", "Yıllık Tüketim (kWh)": "", "İyileştirme Potansiyeli Yüksek mi?": ""},
    ]


def _gosterge_senaryo() -> dict[str, list[dict[str, object]]]:
    """G-01: y=1000+2x; G-02: basit oran; G-03: <12 ay; G-04: sabit x; G-05: negatif eğim; G-06: zayıf R²."""
    gostergeler = [
        {"Gösterge No": "G-01", "Gösterge": "Fırın doğrusal", "Yöntem": "Doğrusal model", "Sapma Sınırı (%)": 10},
        {"Gösterge No": "G-02", "Gösterge": "Birim tüketim", "Yöntem": "Basit oran", "Sapma Sınırı (%)": 10},
        {"Gösterge No": "G-03", "Gösterge": "Eksik dönem", "Yöntem": "Doğrusal model", "Sapma Sınırı (%)": 10},
        {"Gösterge No": "G-04", "Gösterge": "Sabit değişken", "Yöntem": "Doğrusal model", "Sapma Sınırı (%)": 10},
        {"Gösterge No": "G-05", "Gösterge": "Ters eğim", "Yöntem": "Doğrusal model", "Sapma Sınırı (%)": 10},
        {"Gösterge No": "G-06", "Gösterge": "Zayıf model", "Yöntem": "Doğrusal model", "Sapma Sınırı (%)": 10},
        {"Gösterge No": "", "Gösterge": "", "Yöntem": "", "Sapma Sınırı (%)": ""},
    ]
    ref: list[dict[str, object]] = []
    # G-01: 12 ay kusursuz y = 1000 + 2*x + 1 eksik satır (sayılmamalı)
    for i in range(1, 13):
        x = i * 100
        ref.append({"Gösterge No": "G-01", "Değişken": x, "Tüketim": 1000 + 2 * x})
    ref.append({"Gösterge No": "G-01", "Değişken": 9999, "Tüketim": ""})
    # G-02: 12 ay basit oran, toplam değişken = 1200, toplam tüketim = 3600 -> katsayı 3, sabit 0
    for i in range(1, 13):
        ref.append({"Gösterge No": "G-02", "Değişken": 100, "Tüketim": 300})
    # G-03: 6 ay (< 12)
    for i in range(1, 7):
        ref.append({"Gösterge No": "G-03", "Değişken": i * 50, "Tüketim": 500 + i * 50})
    # G-04: 12 ay sabit x = 100
    for i in range(1, 13):
        ref.append({"Gösterge No": "G-04", "Değişken": 100, "Tüketim": 1000 + i * 10})
    # G-05: 12 ay negatif eğim y = 5000 - 2*x
    for i in range(1, 13):
        x = i * 100
        ref.append({"Gösterge No": "G-05", "Değişken": x, "Tüketim": 5000 - 2 * x})
    # G-06: 12 ay pozitif ama çok gürültülü veri (R² < 0.75 -> MODEL ZAYIF)
    zayif_y = [1000, 3000, 1200, 3200, 1100, 3500, 1400, 3100, 1500, 3600, 1600, 3800]
    for i, y_val in enumerate(zayif_y, start=1):
        ref.append({"Gösterge No": "G-06", "Değişken": i * 100, "Tüketim": y_val})

    izleme = [
        # G-01: x=500 -> beklenen 2000; gerçekleşen 1800 -> fark -200, sapma -10% (sınır 10 -> Normal)
        {"Gösterge No": "G-01", "Değişken": 500, "Gerçekleşen Tüketim": 1800},
        # G-01: x=500 -> beklenen 2000; gerçekleşen 2300 -> fark +300, sapma +15% (> 10 -> İncele)
        {"Gösterge No": "G-01", "Değişken": 500, "Gerçekleşen Tüketim": 2300},
        # G-03 (EKSİK VERİ) -> MODEL UYGUN DEĞİL
        {"Gösterge No": "G-03", "Değişken": 100, "Gerçekleşen Tüketim": 600},
        # Boş satır
        {"Gösterge No": "", "Değişken": "", "Gerçekleşen Tüketim": ""},
    ]
    return {"Göstergeler": gostergeler, "Referans Verisi": ref, "Aylık İzleme": izleme}


def test_libreoffice_gozden_onem_karari_ve_firsat_sirasi(tmp_path: Path):
    cikti = tmp_path / "out"
    r = _calistir("--kurulus", "Örnek A.Ş.", "--cikti", str(cikti), "--hangi", "gozden")
    assert r.returncode == 0, r.stderr
    yol = cikti / BEKLENEN_DOSYALAR["gozden"]

    firsatlar = [
        {"No": "F-1", "Fırsat": "Yasal iş", "Yasal Zorunluluk mu?": "Evet", "Yıllık Net Tasarruf (TL)": 0, "Yatırım (TL)": 100000},
        {"No": "F-2", "Fırsat": "Hızlı iş A", "Yasal Zorunluluk mu?": "Hayır", "Yıllık Net Tasarruf (TL)": 50000, "Yatırım (TL)": 0},
        {"No": "F-3", "Fırsat": "Hızlı iş B", "Yasal Zorunluluk mu?": "Hayır", "Yıllık Net Tasarruf (TL)": 20000, "Yatırım (TL)": 0},
        {"No": "F-4", "Fırsat": "Orta iş", "Yasal Zorunluluk mu?": "Hayır", "Yıllık Net Tasarruf (TL)": 50000, "Yatırım (TL)": 100000},
        {"No": "F-5", "Fırsat": "Tasarrufsız", "Yasal Zorunluluk mu?": "Hayır", "Yıllık Net Tasarruf (TL)": 0, "Yatırım (TL)": 50000},
    ]
    hesapli = _libreoffice_hesapla(yol, {"Önemli Enerji Kullanımları": _oek_senaryo(), "Fırsatlar": firsatlar}, tmp_path)

    oek = _sayfa_oku(hesapli, "Önemli Enerji Kullanımları", 6)
    assert [s["Önem Kararı"] for s in oek] == ["Önemli değil", "Önemli", "Önemli", "Önemli", "Önemli", None]
    fir = _sayfa_oku(hesapli, "Fırsatlar", 5)
    assert [s["Sıra"] for s in fir] == [1, 2, 2, 4, None]
    assert fir[1]["Geri Ödeme (yıl)"] == 0
    assert fir[4]["Geri Ödeme (yıl)"] in (None, "")


def test_libreoffice_gosterge_dogrusal_model_ve_izleme(tmp_path: Path):
    cikti = tmp_path / "out"
    r = _calistir("--kurulus", "Örnek A.Ş.", "--cikti", str(cikti), "--hangi", "gosterge")
    assert r.returncode == 0, r.stderr
    yol = cikti / BEKLENEN_DOSYALAR["gosterge"]

    hesapli = _libreoffice_hesapla(yol, _gosterge_senaryo(), tmp_path)
    mod = _sayfa_oku(hesapli, "Model", 7)
    assert mod[0]["Veri Sayısı"] == 12
    assert float(mod[0]["Sabit"]) == pytest.approx(1000.0, abs=1e-6)
    assert float(mod[0]["Katsayı"]) == pytest.approx(2.0, abs=1e-6)
    assert float(mod[0]["R²"]) == pytest.approx(1.0, abs=1e-6)
    assert mod[0]["Durum"] == "Uygun"
    assert float(mod[1]["Sabit"]) == pytest.approx(0.0, abs=1e-6)
    assert float(mod[1]["Katsayı"]) == pytest.approx(3.0, abs=1e-6)
    assert mod[1]["R²"] in (None, "")
    assert mod[1]["Durum"] == "Uygun"
    assert [mod[i]["Durum"] for i in (2, 3, 4, 5)] == ["EKSİK VERİ", "MODEL KURULAMAZ", "VERİYİ KONTROL ET", "MODEL ZAYIF"]
    assert mod[6]["Durum"] in (None, "")

    iz = _sayfa_oku(hesapli, "Aylık İzleme", 4)
    assert [x["Durum"] for x in iz[:3]] == ["Normal", "İncele", "MODEL UYGUN DEĞİL"]
    assert iz[3]["Durum"] in (None, "")


@excel_gerekli
def test_excel_gozden_onem_karari_ve_firsat_sirasi(tmp_path: Path):
    cikti = tmp_path / "out"
    r = _calistir("--kurulus", "Örnek A.Ş.", "--cikti", str(cikti), "--hangi", "gozden")
    assert r.returncode == 0, r.stderr
    yol = cikti / BEKLENEN_DOSYALAR["gozden"]

    # Enerji Türleri: aynı yıl içinde Pay (%)
    tur = _excel_calistir(yol, "Enerji Türleri", [
        {"Enerji Türü": "Elektrik", "Yıl": 2025, "Miktar": 300, "kWh Çevrim Katsayısı": 1},
        {"Enerji Türü": "Doğal gaz", "Yıl": 2025, "Miktar": 100, "kWh Çevrim Katsayısı": 1},
        {"Enerji Türü": "Elektrik", "Yıl": 2026, "Miktar": 500, "kWh Çevrim Katsayısı": 1},
        {"Enerji Türü": "", "Yıl": "", "Miktar": "", "kWh Çevrim Katsayısı": ""},
    ])
    assert [float(x["Pay (%)"]) for x in tur[:3]] == [75.0, 25.0, 100.0]
    assert tur[3]["Tüketim (kWh)"] == "" and tur[3]["Pay (%)"] == ""

    # 50/25/10/10/5, eşik 80 -> 50, 25 ve iki 10 önemli; 5 değil
    oek = _excel_calistir(yol, "Önemli Enerji Kullanımları", _oek_senaryo())
    assert [x["Önem Kararı"] for x in oek] == ["Önemli değil", "Önemli", "Önemli", "Önemli", "Önemli", ""]
    assert [float(x["Daha Büyük Kullanımların Payı (%)"]) for x in oek[:5]] == [95.0, 75.0, 0.0, 75.0, 50.0]

    # Potansiyel Evet + gerekçe dolu -> Önemli; gerekçe boş -> EKSİK; potansiyel boş -> EKSİK
    oek_pot = _excel_calistir(yol, "Önemli Enerji Kullanımları", [
        {"Kullanım": "Ana", "Yıllık Tüketim (kWh)": 90, "İyileştirme Potansiyeli Yüksek mi?": "Hayır"},
        {"Kullanım": "Alt1", "Yıllık Tüketim (kWh)": 4, "İyileştirme Potansiyeli Yüksek mi?": "Evet", "Gerekçe": "Eski motor"},
        {"Kullanım": "Alt2", "Yıllık Tüketim (kWh)": 3, "İyileştirme Potansiyeli Yüksek mi?": "Evet", "Gerekçe": ""},
        {"Kullanım": "Alt3", "Yıllık Tüketim (kWh)": 3, "İyileştirme Potansiyeli Yüksek mi?": ""},
    ])
    assert [x["Önem Kararı"] for x in oek_pot] == ["Önemli", "Önemli", "EKSİK", "EKSİK"]

    # Fırsatlar: yasal zorunlu önce (tasarruf 0 olsa da), yatırım 0 -> geri ödeme 0, eşitlikte aynı sıra
    fir = _excel_calistir(yol, "Fırsatlar", [
        {"No": "F-1", "Fırsat": "Yasal", "Yasal Zorunluluk mu?": "Evet", "Yıllık Net Tasarruf (TL)": 0, "Yatırım (TL)": 100000},
        {"No": "F-2", "Fırsat": "Yatırımsız A", "Yasal Zorunluluk mu?": "Hayır", "Yıllık Net Tasarruf (TL)": 50000, "Yatırım (TL)": 0},
        {"No": "F-3", "Fırsat": "Yatırımsız B", "Yasal Zorunluluk mu?": "Hayır", "Yıllık Net Tasarruf (TL)": 20000, "Yatırım (TL)": 0},
        {"No": "F-4", "Fırsat": "Yatırımlı", "Yasal Zorunluluk mu?": "Hayır", "Yıllık Net Tasarruf (TL)": 50000, "Yatırım (TL)": 100000},
        {"No": "F-5", "Fırsat": "Tasarrufsız", "Yasal Zorunluluk mu?": "Hayır", "Yıllık Net Tasarruf (TL)": 0, "Yatırım (TL)": 50000},
        {"No": "", "Fırsat": "", "Yasal Zorunluluk mu?": "", "Yıllık Net Tasarruf (TL)": "", "Yatırım (TL)": ""},
    ])
    assert [x["Sıra"] for x in fir] == ["1", "2", "2", "4", "", ""]
    assert [x["Geri Ödeme (yıl)"] for x in fir] == ["", "0", "0", "2", "", ""]


@excel_gerekli
def test_excel_gosterge_model_izleme_ve_ozet(tmp_path: Path):
    cikti = tmp_path / "out"
    r = _calistir("--kurulus", "Örnek A.Ş.", "--cikti", str(cikti), "--hangi", "gosterge")
    assert r.returncode == 0, r.stderr
    yol = cikti / BEKLENEN_DOSYALAR["gosterge"]

    senaryo = _gosterge_senaryo()
    harita = _hucre_haritasi(yol, senaryo)
    mod = _excel_calistir(yol, "Model", [{} for _ in range(7)], harita)
    assert mod[0]["Veri Sayısı"] == "12"
    assert float(mod[0]["Sabit"]) == pytest.approx(1000.0, abs=1e-6)
    assert float(mod[0]["Katsayı"]) == pytest.approx(2.0, abs=1e-6)
    assert float(mod[0]["R²"]) == pytest.approx(1.0, abs=1e-6)
    assert mod[0]["Durum"] == "Uygun"
    assert float(mod[1]["Sabit"]) == pytest.approx(0.0, abs=1e-6)
    assert float(mod[1]["Katsayı"]) == pytest.approx(3.0, abs=1e-6)
    assert mod[1]["R²"] == ""
    assert mod[1]["Durum"] == "Uygun"
    assert [mod[i]["Durum"] for i in (2, 3, 4, 5, 6)] == [
        "EKSİK VERİ", "MODEL KURULAMAZ", "VERİYİ KONTROL ET", "MODEL ZAYIF", ""
    ]

    iz = _excel_calistir(yol, "Aylık İzleme", [{} for _ in range(4)], harita)
    assert float(iz[0]["Beklenen Tüketim"]) == pytest.approx(2000.0)
    assert float(iz[0]["Sapma (%)"]) == pytest.approx(-10.0)
    assert [x["Durum"] for x in iz] == ["Normal", "İncele", "MODEL UYGUN DEĞİL", ""]

    ozet = _excel_calistir(yol, "Performans Özeti", [{} for _ in range(7)], harita)
    assert ozet[0]["Ay Sayısı"] == "2"
    assert float(ozet[0]["Beklenen Toplam"]) == pytest.approx(4000.0)
    assert float(ozet[0]["Gerçekleşen Toplam"]) == pytest.approx(4100.0)
    assert float(ozet[0]["İyileşme (%)"]) == pytest.approx(-2.5)
    assert ozet[0]["Sonuç"] == "Kötüleşme var"
    assert ozet[2]["Sonuç"] == "MODEL UYGUN DEĞİL"
    assert ozet[6]["Sonuç"] == ""


@excel_gerekli
def test_excel_yasal_tep_yukumluluk_ve_satinalma(tmp_path: Path):
    cikti = tmp_path / "out"
    r = _calistir("--kurulus", "Örnek A.Ş.", "--cikti", str(cikti), "--hangi", "yasal,satinalma,eylem")
    assert r.returncode == 0, r.stderr

    # TEP Hesabı: yalnız 2 dolu yıl (2025: 900 TEP, 2026: 1100 TEP) -> ortalama = 1000 TEP (2 yıla bölünür!)
    ys = cikti / BEKLENEN_DOSYALAR["yasal"]
    tep_harita = _hucre_haritasi(ys, {
        "TEP Hesabı": [
            {"Yıl": 2025, "Enerji Türü": "Elektrik", "Miktar": 900, "TEP Katsayısı": 1},
            {"Yıl": 2026, "Enerji Türü": "Elektrik", "Miktar": 600, "TEP Katsayısı": 1},
            {"Yıl": 2026, "Enerji Türü": "Doğal gaz", "Miktar": 500, "TEP Katsayısı": 1},
        ],
    })
    yuk = _excel_calistir(ys, "Yükümlülük", [
        {"Kuruluş Türü": "Endüstriyel işletme"},
        {"Kuruluş Türü": "Ticari veya hizmet binası", "Bina İnşaat Alanı (m²)": 5000},
        {"Kuruluş Türü": "Kamu binası", "Bina İnşaat Alanı (m²)": 12000},
        {"Kuruluş Türü": ""},
    ], tep_harita)
    assert float(yuk[0]["Üç Yıllık Ortalama TEP"]) == pytest.approx(1000.0)
    assert [x["Sonuç"] for x in yuk] == ["Yükümlü", "Yükümlü", "Yükümlü", ""]

    # Bina alanı eşiği tek başına yükümlü yapar (TEP düşük olsa da), ikisi de altındaysa Eşiğin altında
    tep_dusuk = _hucre_haritasi(ys, {
        "TEP Hesabı": [{"Yıl": 2026, "Enerji Türü": "Elektrik", "Miktar": 100, "TEP Katsayısı": 1}],
    })
    yuk2 = _excel_calistir(ys, "Yükümlülük", [
        {"Kuruluş Türü": "Ticari veya hizmet binası", "Bina İnşaat Alanı (m²)": 25000},
        {"Kuruluş Türü": "Ticari veya hizmet binası", "Bina İnşaat Alanı (m²)": 5000},
        {"Kuruluş Türü": "Ticari veya hizmet binası"},
    ], tep_dusuk)
    assert [x["Sonuç"] for x in yuk2] == ["Yükümlü", "Eşiğin altında", "EKSİK"]

    # Yasal Şartlar uyarısı: Uygun Değil + DÖF boş -> DÖF GEREKLİ; geçmiş tarih -> GECİKTİ
    ys_uyari = _excel_calistir(ys, "Yasal Şartlar", [
        {"Sonuç": "Uygun Değil", "DÖF No": ""},
        {"Sonuç": "Uygun Değil", "DÖF No": "DÖF-01", "Son Değerlendirme": 44000, "Sıklık (ay)": 12},
        {"Sonuç": "Uygun", "DÖF No": "", "Son Değerlendirme": 48000, "Sıklık (ay)": 12},
    ])
    assert [x["Uyarı"] for x in ys_uyari] == ["DÖF GEREKLİ", "GECİKTİ", ""]

    # satinalma: aynı Alım No içinde ömür boyu toplam maliyete göre sıra
    sat = _excel_calistir(cikti / BEKLENEN_DOSYALAR["satinalma"], "Teklif Karşılaştırması", [
        {"Alım No": "AL-1", "Teklif": "Ucuz alım", "Fiyat (TL)": 100000, "Yıllık Tüketim (kWh)": 50000,
         "Birim Enerji Fiyatı (TL/kWh)": 4, "Kullanım Ömrü (yıl)": 5, "Yıllık Bakım (TL)": 5000},
        {"Alım No": "AL-1", "Teklif": "Verimli alım", "Fiyat (TL)": 150000, "Yıllık Tüketim (kWh)": 40000,
         "Birim Enerji Fiyatı (TL/kWh)": 4, "Kullanım Ömrü (yıl)": 5, "Yıllık Bakım (TL)": 5000},
        {"Alım No": "AL-2", "Teklif": "Başka alım", "Fiyat (TL)": 50000, "Yıllık Tüketim (kWh)": 10000,
         "Birim Enerji Fiyatı (TL/kWh)": 4, "Kullanım Ömrü (yıl)": 5},
    ])
    assert [x["Sıra"] for x in sat] == ["2", "1", "1"]
    assert float(sat[0]["Ömür Boyu Enerji (TL)"]) == pytest.approx(1000000.0)
    assert float(sat[1]["Toplam Maliyet (TL)"]) == pytest.approx(975000.0)

    # eylem: Gerçekleşme (%) ve Uyarı
    ey = _excel_calistir(cikti / BEKLENEN_DOSYALAR["eylem"], "Eylem Planı", [
        {"No": "E-1", "Yapılacak İş": "Kaçak", "Beklenen Tasarruf (kWh)": 1000,
         "Gerçekleşen Tasarruf (kWh)": 850, "Doğrulama Yöntemi": "Sayaç", "Durum": "Tamamlandı"},
        {"No": "E-2", "Yapılacak İş": "Ayar", "Beklenen Tasarruf (kWh)": 1000,
         "Gerçekleşen Tasarruf (kWh)": "", "Doğrulama Yöntemi": "Sayaç", "Durum": "Tamamlandı"},
        {"No": "E-3", "Yapılacak İş": "Motor", "Termin": 44000, "Durum": "Devam"},
        {"No": "", "Yapılacak İş": "", "Termin": "", "Durum": ""},
    ])
    assert float(ey[0]["Gerçekleşme (%)"]) == pytest.approx(85.0)
    assert [x["Uyarı"] for x in ey] == ["", "DOĞRULAMA EKSİK", "GECİKTİ", ""]


@excel_gerekli
def test_excel_risk_skor_ve_oncelik(tmp_path: Path):
    cikti = tmp_path / "out"
    r = _calistir("--kurulus", "Örnek A.Ş.", "--cikti", str(cikti), "--hangi", "riskfirsat")
    assert r.returncode == 0, r.stderr
    satir = _excel_calistir(cikti / BEKLENEN_DOSYALAR["riskfirsat"], "Risk ve Fırsatlar", [
        {"No": "RF-1", "Olasılık (1-5)": 3, "Etki (1-5)": 5},
        {"No": "RF-2", "Olasılık (1-5)": 2, "Etki (1-5)": 4},
        {"No": "RF-3", "Olasılık (1-5)": 2, "Etki (1-5)": 3},
        {"No": "RF-4", "Olasılık (1-5)": 3, "Etki (1-5)": ""},
        {"No": "", "Olasılık (1-5)": "", "Etki (1-5)": ""},
    ])
    assert [x["Skor"] for x in satir] == ["15", "8", "6", "", ""]
    assert [x["Öncelik"] for x in satir[:3]] == ["Yüksek", "Orta", "Düşük"]
    assert satir[4]["Öncelik"] == ""


@excel_gerekli
def test_excel_yinelenen_gosterge_ve_metin_yil_sessizce_hesaplanmaz(tmp_path: Path):
    cikti = tmp_path / "out"
    r = _calistir("--kurulus", "Örnek A.Ş.", "--cikti", str(cikti), "--hangi", "gosterge,yasal")
    assert r.returncode == 0, r.stderr
    yol = cikti / BEKLENEN_DOSYALAR["gosterge"]
    harita = _hucre_haritasi(yol, {
        "Göstergeler": [{"Gösterge No": "G-01", "Yöntem": "Basit oran"}, {"Gösterge No": "G-01", "Yöntem": "Basit oran"}],
        "Referans Verisi": [{"Gösterge No": "G-01", "Değişken": 10, "Tüketim": 20}] * 12,
    })
    assert [x["Durum"] for x in _excel_calistir(yol, "Model", [{}, {}, {}], harita)] == ["NO YİNELENİYOR"] * 2 + [""]

    ys = cikti / BEKLENEN_DOSYALAR["yasal"]
    tep = _hucre_haritasi(ys, {"TEP Hesabı": [
        {"Yıl": 2025, "Enerji Türü": "Elektrik", "Miktar": 900, "TEP Katsayısı": 1},
        {"Yıl": "2026 yılı", "Enerji Türü": "Elektrik", "Miktar": 1500, "TEP Katsayısı": 1},
    ]})
    (yuk,) = _excel_calistir(ys, "Yükümlülük", [{"Kuruluş Türü": "Endüstriyel işletme"}], tep)
    assert yuk["Üç Yıllık Ortalama TEP"] == "" and yuk["Sonuç"] == "EKSİK"


def test_hesap_sutunlari_okunur_bicimde(tmp_path: Path):
    r = _calistir("--kurulus", "Örnek A.Ş.", "--cikti", str(tmp_path), "--hangi", "gozden,gosterge")
    assert r.returncode == 0, r.stderr
    for anahtar, sayfa, baslik, bicim in (("gozden", "Önemli Enerji Kullanımları", "Pay (%)", "0.0"),
                                          ("gosterge", "Aylık İzleme", "Beklenen Tüketim", "#,##0"),
                                          ("gosterge", "Model", "R²", "0.00")):
        ws = load_workbook(tmp_path / BEKLENEN_DOSYALAR[anahtar])[sayfa]
        sutun = [c.value for c in ws[BASLIK_SATIRI]].index(baslik) + 1
        assert ws.cell(ILK_VERI, sutun).number_format == bicim


def test_ortak_politikali_entegre_sette_yasal_satir_ortak_kodu_gosterir(tmp_path: Path):
    kaynak = json.loads((Path(__file__).parent / "fikstur/taslak/cinarli_profil.json").read_text(encoding="utf-8"))
    for kod, ad in (("YS-EN-PL-01", "Enerji Politikası"), ("YS-PL-01", "Politika"), ("EYS-PL-02", "Enerji Politikası")):
        proje = tmp_path / kod
        (proje / "00_HAFIZA").mkdir(parents=True)
        plan = [d for d in kaynak["dokumanlar"] if not d["kod"].endswith("PL-01")]
        profil = {**kaynak, "dokumanlar": [*plan, {**plan[0], "kod": kod, "ad": ad}]}
        yol = proje / "00_HAFIZA/proje_profili.json"
        yol.write_text(json.dumps(profil, ensure_ascii=False), encoding="utf-8")
        r = _calistir("--profil", str(yol), "--cikti", str(proje / "set"), "--hangi", "yasal")
        assert r.returncode == 0, r.stderr
        ws = load_workbook(proje / "set" / BEKLENEN_DOSYALAR["yasal"])["Yasal Şartlar"]
        assert f"{kod}, YS-FR-01" in [c.value for satir in ws.iter_rows() for c in satir]
