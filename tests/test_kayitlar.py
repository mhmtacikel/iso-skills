#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Excel kimlik seridi (ys_xlsx.py) ve 6 kayit ureteci (--profil / --sade) testleri."""
from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest
from openpyxl import load_workbook

import hafiza
import tutarlilik_tarama as tt
from conftest import KOK
from ys_xlsx import YSKayit

SKILLS_DIR = KOK / "skills"

URETECLER = [
    ("iso-27001-dokuman-seti", "kayitlar_27001.py", "dof"),
    ("iso-20000-1-dokuman-seti", "kayitlar_20000.py", "katalog"),
    ("iso-22301-dokuman-seti", "kayitlar_22301.py", "bia"),
    ("iso-27701-dokuman-seti", "kayitlar_27701.py", "envanter"),
    ("iso-42001-dokuman-seti", "kayitlar_42001.py", "envanter"),
    ("iso-45001-dokuman-seti", "kayitlar_45001.py", "risk"),
]


def _betik_yolu(skill: str, dosya: str) -> Path:
    return SKILLS_DIR / skill / "scripts" / dosya


def _calistir(betik: Path, *arglar: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(betik), *arglar],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def _profil_yaz(yol: Path, calisan_sayisi: int = 40, olcek: str | None = None,
                unvan: str = "KuzeyBulut Yazılım Teknolojileri A.Ş.",
                tehlike_sinifi: str = "Az Tehlikeli",
                kapsam: str = "Bulut yazılım geliştirme ve işletim.",
                standart: str = "iso-27001") -> Path:
    p = {
        "sema_surum": "1",
        "firma": {
            "unvan": unvan,
            "kisa_ad": "KuzeyBulut",
            "nace": "62.01",
            "tehlike_sinifi": tehlike_sinifi,
            "calisan_sayisi": calisan_sayisi,
            "lokasyonlar": ["İstanbul Ataşehir Ofis"],
            "regule": False,
            "regule_aciklama": "",
        },
        "olcek": olcek,
        "standartlar": [{"kod": standart, "surum": "2022", "durum": "planlandi"}],
        "kapsam": {"metin": kapsam, "onay_tarihi": None},
        "kurumsal_kimlik": {
            "logo": None,
            "logo_yok_onayi": True,
            "sablon": None,
            "sablon_modu": "karma",
        },
        "roller": [
            {"unvan": "Genel Müdür", "sorumluluk": "Yönetim"},
            {"unvan": "Bilgi Güvenliği Yöneticisi", "sorumluluk": "BGYS"},
        ],
        "sistemler": [],
        "dokumanlar": [],
        "onaylar": {"plan": None},
        "osint": {"durum": "yok", "rapor": None},
    }
    hafiza.profil_yaz(yol, p)
    return yol


def _bilgi_alanlari(xlsx_yol: Path) -> tuple[str | None, dict[str, str]]:
    wb = load_workbook(str(xlsx_yol), data_only=True)
    try:
        assert "Bilgi" in wb.sheetnames
        ws = wb["Bilgi"]
        kurulus = ws["B2"].value
        alanlar: dict[str, str] = {}
        for r in range(6, 25):
            etiket = ws.cell(r, 2).value
            if not etiket:
                break
            deger = ws.cell(r, 3).value
            alanlar[str(etiket)] = "" if deger is None else str(deger)
        return kurulus, alanlar
    finally:
        wb.close()


# --------------------------------------------------- YSKayit kimlik seridi
def test_ys_kayit_bilgi_sayfasi_kimlik_seridi(tmp_path: Path):
    yol_dolu = tmp_path / "dolu.xlsx"
    k = YSKayit(
        kurulus="KuzeyBulut A.Ş.",
        ad="Bilgi Güvenliği Risk Envanteri",
        kod="BGYS-FR-03",
        standart="ISO/IEC 27001:2022",
        sistem="BGYS",
        tarih="2026-12-05",
        hazirlayan="Bilgi Güvenliği Yöneticisi",
        onaylayan="Genel Müdür",
        sahip_rol="Bilgi Güvenliği Yöneticisi",
        saklama_suresi="5 yıl",
        durum="Yürürlükte",
    )
    k.bilgi_sayfasi(aciklama="Test kaydı.").kaydet(str(yol_dolu))

    kurulus, alanlar = _bilgi_alanlari(yol_dolu)
    assert kurulus == "KuzeyBulut A.Ş."
    assert alanlar["Durum"] == "Yürürlükte"
    assert alanlar["Sahip (Rol)"] == "Bilgi Güvenliği Yöneticisi"
    assert alanlar["Saklama Süresi"] == "5 yıl"

    # Varsayilan/bos degerlerde de satirlar gorunmeli
    yol_bos = tmp_path / "bos.xlsx"
    k2 = YSKayit(kurulus="KuzeyBulut A.Ş.", ad="Boş Kayıt", kod="BGYS-FR-99")
    k2.bilgi_sayfasi().kaydet(str(yol_bos))

    _, alanlar_bos = _bilgi_alanlari(yol_bos)
    assert alanlar_bos["Durum"] == "Taslak"
    assert "Sahip (Rol)" in alanlar_bos and alanlar_bos["Sahip (Rol)"] == ""
    assert "Saklama Süresi" in alanlar_bos and alanlar_bos["Saklama Süresi"] == ""


def test_senkron_ortak_listesi_hafizayi_icerir():
    senkron_yol = KOK / "_ortak" / "senkron.py"
    spec = importlib.util.spec_from_file_location("senkron_mod", str(senkron_yol))
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert "hafiza.py" in mod.ORTAK
    assert "ys_xlsx.py" in mod.ORTAK
    assert "tutarlilik_tarama.py" in mod.ORTAK


# -------------------------------------------- 6 uretec: --profil ile calisma
@pytest.mark.parametrize(("skill", "dosya", "hangi"), URETECLER)
def test_alti_uretec_profil_ile_calisir(skill: str, dosya: str, hangi: str, tmp_path: Path):
    profil_yol = _profil_yaz(tmp_path / "proje_profili.json", calisan_sayisi=40)
    cikti_dir = tmp_path / f"Çıktı_{skill}"
    betik = _betik_yolu(skill, dosya)

    r = _calistir(
        betik,
        "--profil", str(profil_yol),
        "--cikti", str(cikti_dir),
        "--tarih", "2026-12-05",
        "--hangi", hangi,
    )
    assert r.returncode == 0, f"{dosya} hata verdi:\nSTDOUT:\n{r.stdout}\nSTDERR:\n{r.stderr}"

    xlsxler = sorted(cikti_dir.glob("*.xlsx"))
    assert len(xlsxler) == 1

    kurulus, alanlar = _bilgi_alanlari(xlsxler[0])
    assert kurulus == "KuzeyBulut Yazılım Teknolojileri A.Ş."
    assert alanlar["Durum"] == "Taslak"
    assert "Sahip (Rol)" in alanlar
    assert "Saklama Süresi" in alanlar


def test_uretec_bilgi_sozlugunden_sahip_rol_gorunur(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(sys, "path", list(sys.path))
    betik = _betik_yolu("iso-27001-dokuman-seti", "kayitlar_27001.py")
    spec = importlib.util.spec_from_file_location("kayitlar_27001_mod", str(betik))
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    cikti = tmp_path / "dof.xlsx"
    mod.dof(
        {
            "kurulus": "KuzeyBulut A.Ş.",
            "tarih": "2026-12-05",
            "sahip_rol": "Bilgi Güvenliği Yöneticisi",
            "saklama_suresi": "5 yıl",
            "durum": "Yürürlükte",
        },
        str(cikti),
    )
    _, alanlar = _bilgi_alanlari(cikti)
    assert alanlar["Sahip (Rol)"] == "Bilgi Güvenliği Yöneticisi"
    assert alanlar["Saklama Süresi"] == "5 yıl"
    assert alanlar["Durum"] == "Yürürlükte"


# ----------------------------------------- olcek == "mikro" -> otomatik --sade
def test_mikro_profilde_27001_sade_otomatik(tmp_path: Path):
    betik = _betik_yolu("iso-27001-dokuman-seti", "kayitlar_27001.py")
    mikro_profil = _profil_yaz(tmp_path / "mikro.json", calisan_sayisi=12)
    kobi_profil = _profil_yaz(tmp_path / "kobi.json", calisan_sayisi=45)

    out_mikro = tmp_path / "mikro_out"
    out_kobi = tmp_path / "kobi_out"

    r_mikro = _calistir(betik, "--profil", str(mikro_profil), "--cikti", str(out_mikro), "--hangi", "soa")
    r_kobi = _calistir(betik, "--profil", str(kobi_profil), "--cikti", str(out_kobi), "--hangi", "soa")
    assert r_mikro.returncode == 0, r_mikro.stderr
    assert r_kobi.returncode == 0, r_kobi.stderr

    def _soa_metni(klasor: Path) -> str:
        wb = load_workbook(str(klasor / "BGYS-LS-02 Uygulanabilirlik Bildirgesi.xlsx"), data_only=True)
        try:
            ws = wb["SoA"]
            return "\n".join(
                str(c) for row in ws.iter_rows(values_only=True) for c in row if c is not None
            )
        finally:
            wb.close()

    # SADE_ESLEME: BGYS-PL-05 -> BGYS-PL-02 (mikro'da otomatik uygulanir, kobi'de uygulanmaz)
    assert "BGYS-PL-05" not in _soa_metni(out_mikro)
    assert "BGYS-PL-05" in _soa_metni(out_kobi)


def test_mikro_profilde_45001_sade_otomatik(tmp_path: Path):
    betik = _betik_yolu("iso-45001-dokuman-seti", "kayitlar_45001.py")
    mikro_profil = _profil_yaz(tmp_path / "mikro.json", calisan_sayisi=10)
    kobi_profil = _profil_yaz(tmp_path / "kobi.json", calisan_sayisi=45)

    out_mikro = tmp_path / "mikro_out"
    out_kobi = tmp_path / "kobi_out"

    r_mikro = _calistir(betik, "--profil", str(mikro_profil), "--cikti", str(out_mikro))
    r_kobi = _calistir(betik, "--profil", str(kobi_profil), "--cikti", str(out_kobi))
    assert r_mikro.returncode == 0, r_mikro.stderr
    assert r_kobi.returncode == 0, r_kobi.stderr

    mikro_dosyalar = {p.name for p in out_mikro.glob("*.xlsx")}
    kobi_dosyalar = {p.name for p in out_kobi.glob("*.xlsx")}

    # SADE_DISI (degisiklik LS-09, katilim LS-11, kimyasal LS-13, ekipman LS-14) mikro'da atlanir
    assert len(kobi_dosyalar) == 18
    assert len(mikro_dosyalar) == 14
    for sade_disi_kod in ("İSGYS-LS-09", "İSGYS-LS-11", "İSGYS-LS-13", "İSGYS-LS-14"):
        assert any(ad.startswith(sade_disi_kod) for ad in kobi_dosyalar)
        assert not any(ad.startswith(sade_disi_kod) for ad in mikro_dosyalar)


# ----------------------------------------- Hata durumlari: cikis 1, HATA:
@pytest.mark.parametrize(("skill", "dosya", "hangi"), URETECLER)
def test_profil_ve_kurulus_yoksa_hata_cikis_1(skill: str, dosya: str, hangi: str, tmp_path: Path):
    betik = _betik_yolu(skill, dosya)
    r = _calistir(betik, "--cikti", str(tmp_path / "out"), "--hangi", hangi)
    assert r.returncode == 1
    assert "HATA:" in r.stderr
    assert "Traceback" not in r.stderr


def test_bozuk_profil_hata_cikis_1(tmp_path: Path):
    betik = _betik_yolu("iso-27001-dokuman-seti", "kayitlar_27001.py")
    bozuk = tmp_path / "bozuk.json"
    bozuk.write_text("{gecersiz", encoding="utf-8")

    r = _calistir(betik, "--profil", str(bozuk), "--cikti", str(tmp_path / "out"))
    assert r.returncode == 1
    assert "HATA:" in r.stderr
    assert "Traceback" not in r.stderr



# ------------------------------------------ Fix-1: kimlik cozumleme (hafiza)
def test_bosluk_yalniz_kurulus_profil_unvanina_duser(tmp_path: Path):
    betik = _betik_yolu("iso-27001-dokuman-seti", "kayitlar_27001.py")
    profil_yol = _profil_yaz(tmp_path / "p.json", calisan_sayisi=40)
    cikti = tmp_path / "out"

    r = _calistir(betik, "--kurulus", "   ", "--profil", str(profil_yol),
                  "--cikti", str(cikti), "--hangi", "dof")
    assert r.returncode == 0, r.stderr
    xlsx = sorted(cikti.glob("*.xlsx"))[0]
    kurulus, _ = _bilgi_alanlari(xlsx)
    assert kurulus == "KuzeyBulut Yazılım Teknolojileri A.Ş."


@pytest.mark.parametrize(("skill", "dosya", "hangi"), URETECLER)
def test_bosluk_yalniz_kurulus_profilsiz_hata_cikis_1(skill: str, dosya: str, hangi: str, tmp_path: Path):
    betik = _betik_yolu(skill, dosya)
    r = _calistir(betik, "--kurulus", "   ", "--cikti", str(tmp_path / "out"), "--hangi", hangi)
    assert r.returncode == 1
    assert "HATA:" in r.stderr
    assert "Traceback" not in r.stderr


@pytest.mark.parametrize(("skill", "dosya", "hangi"), URETECLER)
def test_bozuk_profil_alti_uretecte_hata_cikis_1(skill: str, dosya: str, hangi: str, tmp_path: Path):
    bozuk = tmp_path / "bozuk.json"
    bozuk.write_text("{gecersiz", encoding="utf-8")
    r = _calistir(_betik_yolu(skill, dosya), "--profil", str(bozuk),
                  "--cikti", str(tmp_path / "out"), "--hangi", hangi)
    assert r.returncode == 1
    assert "HATA:" in r.stderr
    assert "Traceback" not in r.stderr


# ------------------------------------- Fix-1: Bilgi sayfasi "Kapsam" satiri
def test_ys_kayit_kapsam_satiri_yalniz_doluysa_yazilir(tmp_path: Path):
    kapsam = "Bulut yazılım geliştirme\nve işletim  hizmetleri."
    dolu = tmp_path / "dolu.xlsx"
    YSKayit(kurulus="KuzeyBulut A.Ş.", ad="SoA", kod="BGYS-LS-02", kapsam=kapsam).bilgi_sayfasi().kaydet(str(dolu))
    _, alanlar = _bilgi_alanlari(dolu)
    assert alanlar["Kapsam"] == kapsam  # birebir

    bos = tmp_path / "bos.xlsx"
    YSKayit(kurulus="KuzeyBulut A.Ş.", ad="SoA", kod="BGYS-LS-02").bilgi_sayfasi().kaydet(str(bos))
    _, alanlar_bos = _bilgi_alanlari(bos)
    assert "Kapsam" not in alanlar_bos


SOA_URETECLER = [
    ("iso-27001-dokuman-seti", "kayitlar_27001.py", "iso-27001"),
    ("iso-27701-dokuman-seti", "kayitlar_27701.py", "iso-27701"),
    ("iso-42001-dokuman-seti", "kayitlar_42001.py", "iso-42001"),
]


@pytest.mark.parametrize(("skill", "dosya", "standart"), SOA_URETECLER)
def test_soa_profil_kapsami_taramada_bloker_16_vermez(skill: str, dosya: str, standart: str, tmp_path: Path):
    kapsam = "KuzeyBulut bulut yazılım geliştirme ve\nişletim hizmetleri  (İstanbul)."
    profil_yol = _profil_yaz(tmp_path / "p.json", calisan_sayisi=40, kapsam=kapsam, standart=standart)
    cikti = tmp_path / "set"

    r = _calistir(_betik_yolu(skill, dosya), "--profil", str(profil_yol),
                  "--cikti", str(cikti), "--tarih", "2026-12-05", "--hangi", "soa")
    assert r.returncode == 0, r.stderr
    soa_dosyalari = [p for p in cikti.glob("*.xlsx") if "Uygulanabilirlik" in p.name]
    assert len(soa_dosyalari) == 1

    _, alanlar = _bilgi_alanlari(soa_dosyalari[0])
    assert alanlar["Kapsam"] == kapsam

    sozluk = tt.profilden_sozluk(hafiza.profil_oku(str(profil_yol)))
    sonuc = tt.tara(str(cikti), sozluk)
    assert "16 Kapsam metni sapmasi" not in sonuc["bloker"]

    # Test gucunu kanitla: farkli bir kapsam metniyle ayni set bloker 16 verir
    sozluk_farkli = dict(sozluk, kapsam_metni="Tamamen başka bir kapsam metni.")
    assert "16 Kapsam metni sapmasi" in tt.tara(str(cikti), sozluk_farkli)["bloker"]


def test_soa_profil_kapsami_bossa_kapsam_satiri_yok(tmp_path: Path):
    profil_yol = _profil_yaz(tmp_path / "p.json", calisan_sayisi=40, kapsam="")
    cikti = tmp_path / "set"
    r = _calistir(_betik_yolu("iso-27001-dokuman-seti", "kayitlar_27001.py"),
                  "--profil", str(profil_yol), "--cikti", str(cikti), "--hangi", "soa")
    assert r.returncode == 0, r.stderr
    soa = next(cikti.glob("*Uygulanabilirlik*.xlsx"))
    _, alanlar = _bilgi_alanlari(soa)
    assert "Kapsam" not in alanlar

    # --profil verilmeden (yalniz --kurulus) de Kapsam satiri yazilmaz
    cikti2 = tmp_path / "set2"
    r2 = _calistir(_betik_yolu("iso-27001-dokuman-seti", "kayitlar_27001.py"),
                   "--kurulus", "ACME A.Ş.", "--cikti", str(cikti2), "--hangi", "soa")
    assert r2.returncode == 0, r2.stderr
    _, alanlar2 = _bilgi_alanlari(next(cikti2.glob("*Uygulanabilirlik*.xlsx")))
    assert "Kapsam" not in alanlar2
