#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Excel kimlik seridi (ys_xlsx.py) ve 8 kayit ureteci (--profil / --sade) testleri."""
from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest
from docx import Document
from openpyxl import load_workbook

import hafiza
import tutarlilik_tarama as tt
import ys_xlsx
from conftest import KOK
from ys_xlsx import BASLIK_SATIRI, ILK_VERI, YSKayit

SKILLS_DIR = KOK / "skills"

URETECLER = [
    ("iso-27001-dokuman-seti", "kayitlar_27001.py", "dof"),
    ("iso-20000-1-dokuman-seti", "kayitlar_20000.py", "katalog"),
    ("iso-22301-dokuman-seti", "kayitlar_22301.py", "bia"),
    ("iso-27701-dokuman-seti", "kayitlar_27701.py", "envanter"),
    ("iso-42001-dokuman-seti", "kayitlar_42001.py", "envanter"),
    ("iso-45001-dokuman-seti", "kayitlar_45001.py", "risk"),
    ("iso-14001-dokuman-seti", "kayitlar_14001.py", "boyut"),
    ("iso-10002-dokuman-seti", "kayitlar_10002.py", "sikayet"),
    ("iso-9001-dokuman-seti", "kayitlar_9001.py", "surec"),
    ("iso-50001-dokuman-seti", "kayitlar_50001.py", "gozden"),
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
                standart: str = "iso-27001",
                surum: str = "2022") -> Path:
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
        "standartlar": [{"kod": standart, "surum": surum, "durum": "planlandi"}],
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


def _bilgi_standart(xlsx_yol: Path) -> str:
    """Bilgi sayfasında standart etiketi B4'e yazılır."""
    wb = load_workbook(str(xlsx_yol), data_only=True)
    try:
        return str(wb["Bilgi"]["B4"].value or "")
    finally:
        wb.close()


# --------------------------------------------------- YSKayit kimlik seridi
def test_ys_kayit_bilgi_sayfasi_kimlik_seridi(tmp_path: Path):
    yol_dolu = tmp_path / "dolu.xlsx"
    k = YSKayit(
        kurulus="KuzeyBulut A.Ş.",
        ad="Bilgi Güvenliği Risk Envanteri",
        kod="YS-BG-FR-03",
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
    k2 = YSKayit(kurulus="KuzeyBulut A.Ş.", ad="Boş Kayıt", kod="YS-BG-FR-99")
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
        wb = load_workbook(str(klasor / "YS-LS-03 Uygulanabilirlik Beyanı ve Madde Karşılama Listesi.xlsx"), data_only=True)
        try:
            ws = wb["27001 Ek A"]
            return "\n".join(
                str(c) for row in ws.iter_rows(values_only=True) for c in row if c is not None
            )
        finally:
            wb.close()

    # SADE_ESLEME: YS-BG-PL-05 -> YS-BG-PL-02 (mikro'da otomatik uygulanir, kobi'de uygulanmaz)
    assert "YS-BG-PL-05" not in _soa_metni(out_mikro)
    assert "İşletim Talimatları" not in _soa_metni(out_mikro)      # kod El Kitabi'na donunce eski ad yaninda kalmaz
    assert "YS-BG-PL-05" in _soa_metni(out_kobi)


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
    for sade_disi_kod in ("YS-İG-LS-09", "YS-İG-LS-11", "YS-İG-LS-13", "YS-İG-LS-14"):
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
    YSKayit(kurulus="KuzeyBulut A.Ş.", ad="SoA", kod="YS-LS-03", kapsam=kapsam).bilgi_sayfasi().kaydet(str(dolu))
    _, alanlar = _bilgi_alanlari(dolu)
    assert alanlar["Kapsam"] == kapsam  # birebir

    bos = tmp_path / "bos.xlsx"
    YSKayit(kurulus="KuzeyBulut A.Ş.", ad="SoA", kod="YS-LS-03").bilgi_sayfasi().kaydet(str(bos))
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


# ------------------------- W1: motor surumu, 22301 İSYS-, 6 uretec x tarama
def test_ys_xlsx_motor_surum_v3():
    assert ys_xlsx.MOTOR_SURUM == "4.6.0"


def test_kayitlar_22301_turkce_isys_dosya_adlari(tmp_path: Path):
    betik = _betik_yolu("iso-22301-dokuman-seti", "kayitlar_22301.py")
    cikti = tmp_path / "set_22301"
    r = _calistir(betik, "--kurulus", "KuzeyBulut A.Ş.", "--cikti", str(cikti), "--tarih", "2026-12-05")
    assert r.returncode == 0, r.stderr

    xlsxler = sorted(cikti.glob("*.xlsx"))
    assert len(xlsxler) == 11
    assert not any(p.name.startswith("ISYS-") for p in xlsxler)
    assert sum(1 for p in xlsxler if p.name.startswith("YS-İS-")) == 7
    assert any(p.name.startswith("YS-FR-06 ") for p in xlsxler)


# Excel satır içi listede virgül ayırıcıdır; virgüllü seçenek birden çok seçeneğe bölünür.
_LISTE_DENETCISI = """
import runpy, sys
sys.path.insert(0, sys.argv[1])
import ys_xlsx
asil = ys_xlsx.YSKayit.sayfa
def sayfa(self, ad, *a, **k):
    for sutun, secenekler in (k.get("listeler") or (a[3] if len(a) > 3 else None) or {}).items():
        for s in secenekler:
            if "," in str(s):
                print(f"VIRGULLU|{ad}|{sutun}|{s}")
    return asil(self, ad, *a, **k)
ys_xlsx.YSKayit.sayfa = sayfa
betik = sys.argv[2]
sys.argv = sys.argv[2:]
runpy.run_path(betik, run_name="__main__")
"""


TUM_URETEC_TARAMA = [
    ("iso-22301-dokuman-seti", "kayitlar_22301.py", "iso-22301", "2019", True),
    ("iso-20000-1-dokuman-seti", "kayitlar_20000.py", "iso-20000-1", "2018", True),
    ("iso-45001-dokuman-seti", "kayitlar_45001.py", "iso-45001", "2018", True),
    ("iso-27001-dokuman-seti", "kayitlar_27001.py", "iso-27001", "2022", False),
    ("iso-27701-dokuman-seti", "kayitlar_27701.py", "iso-27701", "2025", False),
    ("iso-42001-dokuman-seti", "kayitlar_42001.py", "iso-42001", "2023", False),
    ("iso-14001-dokuman-seti", "kayitlar_14001.py", "iso-14001", "2015", True),
    ("iso-10002-dokuman-seti", "kayitlar_10002.py", "iso-10002", "2018", True),
    ("iso-50001-dokuman-seti", "kayitlar_50001.py", "iso-50001", "2018", False),
    ("iso-9001-dokuman-seti", "kayitlar_9001.py", "iso-9001", "2026", True),
    ("iso-9001-dokuman-seti", "kayitlar_9001.py", "iso-9001", "2015", True),
]


@pytest.mark.parametrize(
    ("skill", "dosya", "standart", "surum", "dogrudan_sifir_bloker"),
    TUM_URETEC_TARAMA,
)
def test_alti_uretec_tam_cikti_taramada_sifir_bloker(
    skill: str,
    dosya: str,
    standart: str,
    surum: str,
    dogrudan_sifir_bloker: bool,
    tmp_path: Path,
):
    kapsam = "KuzeyBulut bulut yazılım geliştirme ve işletim hizmetleri (İstanbul)."
    profil_yol = _profil_yaz(
        tmp_path / "00_HAFIZA" / "proje_profili.json",
        calisan_sayisi=40,
        kapsam=kapsam,
        standart=standart,
        surum=surum,
    )
    cikti = tmp_path / f"set_{skill}"

    betik = _betik_yolu(skill, dosya)
    r = subprocess.run(
        [sys.executable, "-X", "utf8", "-c", _LISTE_DENETCISI, str(betik.parent), str(betik),
         "--profil", str(profil_yol), "--cikti", str(cikti), "--tarih", "2026-12-05"],
        capture_output=True, text=True, encoding="utf-8",
    )
    assert r.returncode == 0, f"{dosya} hata verdi:\nSTDOUT:\n{r.stdout}\nSTDERR:\n{r.stderr}"
    assert [x for x in r.stdout.splitlines() if x.startswith("VIRGULLU|")] == []

    xlsxler = sorted(cikti.glob("*.xlsx"))
    assert len(xlsxler) >= 8

    # Her kodlu calisma kitabinin dosya adi Bilgi sayfasindaki Dokuman No ile birebir ortusmeli
    uretilen_kodlar: set[str] = set()
    for xlsx_yol in xlsxler:
        _, alanlar = _bilgi_alanlari(xlsx_yol)
        dok_no = alanlar.get("Doküman No", "").strip()
        if hafiza.DOKUMAN_KOD_RE.fullmatch(dok_no):
            assert xlsx_yol.name.startswith(f"{dok_no} "), (
                f"{xlsx_yol.name}: Bilgi.Doküman No='{dok_no}' dosya adiyla uyusmuyor"
            )
            uretilen_kodlar.add(dok_no)

    sozluk = tt.profilden_sozluk(hafiza.profil_oku(str(profil_yol)))
    sonuc = tt.tara(str(cikti), sozluk)

    # Tum 6 uretecte Bloker 6 disindaki tum kategoriler (4 Olculemez, 5 K1, 11, 12, 13, 16, 18...) sifir olmali
    diger_bloker = {k: v for k, v in sonuc["bloker"].items() if k != "6 Kirik dokuman kodu atfi"}
    assert diger_bloker == {}, f"{dosya} beklenmeyen blokerler uretti: {diger_bloker}"

    if dogrudan_sifir_bloker:
        assert sonuc["bloker"] == {}, f"{dosya} taramada bloker uretti: {sonuc['bloker']}"
        return

    # 27001/27701/42001 SoA ve risk kitaplari ile 50001 yasal sartlar listesi Word/ek dokuman kodlarina atif verir;
    # kendi urettigi Excel kodlarindan hicbiri kirik olmamali ve eslesik Word kodlari eklenince bloker = 0 olmali.
    kirik_satirlar = sonuc["bloker"].get("6 Kirik dokuman kodu atfi", [])
    eksik_eslesikler: set[str] = set()
    for satir in kirik_satirlar:
        dosya_parcasi, detay = satir.split(": ", 1)
        assert any(x in dosya_parcasi for x in ("Uygulanabilirlik", "Risk Envanteri", "YS-EN-LS-06 Yasal")), (
            f"Beklenmeyen kitapta Bloker 6: {satir}"
        )
        atif_kodu = detay.split(" ", 1)[0]
        assert atif_kodu not in uretilen_kodlar, (
            f"Uretilen Excel kitabinin kendi kodu Bloker 6 verdi: {satir}"
        )
        eksik_eslesikler.add(atif_kodu)

    for kod in sorted(eksik_eslesikler):
        doc = Document()
        doc.add_paragraph(kapsam)
        doc.save(str(cikti / f"{kod} Eslesik Dokuman.docx"))

    sonuc_tam = tt.tara(str(cikti), sozluk)
    assert sonuc_tam["bloker"] == {}, f"{dosya} eslesik dokumanlarla bile bloker verdi: {sonuc_tam['bloker']}"


# ------------------------------------------ 3.1.0: 14001 ve 10002 üreteçleri
def _formul_hucreleri(xlsx_yol: Path, sayfa: str, baslik: str) -> list[str]:
    wb = load_workbook(str(xlsx_yol))
    try:
        ws = wb[sayfa]
        idx = {c.value: c.column for c in ws[BASLIK_SATIRI]}
        return [str(ws.cell(r, idx[baslik]).value or "") for r in range(ILK_VERI, ILK_VERI + 4)]
    finally:
        wb.close()


def test_kayitlar_14001_puanlama_ve_filtre_yontemi(tmp_path: Path):
    betik = _betik_yolu("iso-14001-dokuman-seti", "kayitlar_14001.py")
    for yontem in ("puanlama", "filtre"):
        cikti = tmp_path / yontem
        r = _calistir(betik, "--kurulus", "ÖRNEK Metal A.Ş.", "--cikti", str(cikti),
                      "--yontem", yontem, "--hangi", "boyut")
        assert r.returncode == 0, r.stderr
        xlsx = next(cikti.glob("YS-ÇY-LS-01 *.xlsx"))
        wb = load_workbook(str(xlsx))
        try:
            ws = wb["Çevre Boyutları"]
            basliklar = [c.value for c in ws[BASLIK_SATIRI]]
        finally:
            wb.close()
        hucreler = _formul_hucreleri(xlsx, "Çevre Boyutları", "Önemli mi?")
        if yontem == "puanlama":
            assert "Skor" in basliklar
            # "" >= 24 Excel'de TRUE döner; N() koruması şart
            assert all("N(" in h and ">=24" in h for h in hucreler)
        else:
            assert "S1 Yasal sınır / izin şartı var mı?" in basliklar
            assert all("COUNTIF(" in h for h in hucreler)


def test_kayitlar_14001_surum_profilden_okunur(tmp_path: Path):
    betik = _betik_yolu("iso-14001-dokuman-seti", "kayitlar_14001.py")
    profil = _profil_yaz(tmp_path / "p.json", standart="iso-14001", surum="2026")
    cikti = tmp_path / "out"
    r = _calistir(betik, "--profil", str(profil), "--cikti", str(cikti), "--hangi", "yasal")
    assert r.returncode == 0, r.stderr
    assert "14001:2026" in _bilgi_standart(next(cikti.glob("*.xlsx")))


def test_kayitlar_14001_mikro_sade_disi(tmp_path: Path):
    betik = _betik_yolu("iso-14001-dokuman-seti", "kayitlar_14001.py")
    mikro = _profil_yaz(tmp_path / "m.json", calisan_sayisi=8, standart="iso-14001", surum="2015")
    cikti = tmp_path / "out"
    r = _calistir(betik, "--profil", str(mikro), "--cikti", str(cikti),
                  "--hangi", "boyut,degisiklik,tedarikci")
    assert r.returncode == 0, r.stderr
    adlar = {p.name for p in cikti.glob("*.xlsx")}
    assert any(a.startswith("YS-ÇY-LS-01 ") for a in adlar)
    assert not any(a.startswith(("YS-ÇY-LS-10 ", "YS-ÇY-LS-12 ")) for a in adlar)


def test_kayitlar_10002_kod_modulu_yalniz_secilince(tmp_path: Path):
    betik = _betik_yolu("iso-10002-dokuman-seti", "kayitlar_10002.py")
    profil = _profil_yaz(tmp_path / "p.json", standart="iso-10002", surum="2018")

    varsayilan = tmp_path / "varsayilan"
    r = _calistir(betik, "--profil", str(profil), "--cikti", str(varsayilan))
    assert r.returncode == 0, r.stderr
    assert not any(p.name.startswith("YS-MM-LS-08 ") for p in varsayilan.glob("*.xlsx"))

    p = hafiza.profil_oku(str(profil))
    p["standartlar"].append({"kod": "iso-10001", "surum": "2018", "durum": "planlandi"})
    hafiza.profil_yaz(profil, p)
    modul = tmp_path / "modul"
    r = _calistir(betik, "--profil", str(profil), "--cikti", str(modul))
    assert r.returncode == 0, r.stderr
    kod_dosyasi = next(modul.glob("YS-MM-LS-08 *.xlsx"))
    assert "10001:2018" in _bilgi_standart(kod_dosyasi)


def test_kayitlar_10002_mikro_sade_disi(tmp_path: Path):
    betik = _betik_yolu("iso-10002-dokuman-seti", "kayitlar_10002.py")
    mikro = _profil_yaz(tmp_path / "m.json", calisan_sayisi=8, standart="iso-10002", surum="2018")
    cikti = tmp_path / "out"
    r = _calistir(betik, "--profil", str(mikro), "--cikti", str(cikti), "--hangi", "sikayet,kanal,yetki")
    assert r.returncode == 0, r.stderr
    adlar = {p.name for p in cikti.glob("*.xlsx")}
    assert any(a.startswith("YS-MM-LS-01 ") for a in adlar)
    assert not any(a.startswith(("YS-MM-LS-02 ", "YS-MM-LS-03 ")) for a in adlar)


def test_kayitlar_10002_sikayet_listesi_kisisel_veri_sutunu_yok_ve_formullu(tmp_path: Path):
    betik = _betik_yolu("iso-10002-dokuman-seti", "kayitlar_10002.py")
    cikti = tmp_path / "out"
    r = _calistir(betik, "--kurulus", "ÖRNEK Perakende A.Ş.", "--cikti", str(cikti), "--hangi", "sikayet")
    assert r.returncode == 0, r.stderr
    xlsx = next(cikti.glob("YS-MM-LS-01 *.xlsx"))
    wb = load_workbook(str(xlsx))
    try:
        assert {"Şikâyetler", "Öncelik Kuralları"} <= set(wb.sheetnames)
        basliklar = " ".join(str(c.value) for c in wb["Şikâyetler"][BASLIK_SATIRI]).lower()
        for yasak in ("ad soyad", "ad-soyad", "tckn", "telefon", "e-posta", "adres"):
            assert yasak not in basliklar
        kurallar = [[c.value for c in satir] for satir in wb["Öncelik Kuralları"].iter_rows(min_row=ILK_VERI, max_row=ILK_VERI + 3)]
        assert [s[0] for s in kurallar] == ["Acil", "Yüksek", "Orta", "Düşük"]
    finally:
        wb.close()
    for baslik, parca in (("Öncelik", '"Acil"'), ("Hedef Yanıt Tarihi", "WORKDAY("),
                          ("Süre Durumu", "Yasal Süre Aşıldı"), ("Yanıt Süresi (iş günü)", "NETWORKDAYS(")):
        assert all(parca in h for h in _formul_hucreleri(xlsx, "Şikâyetler", baslik)), baslik


# ------------------------------------------ 3.2.0: 9001 üreteci
def _sayfa_ilk_sutun(xlsx_yol: Path, sayfa: str) -> list[str]:
    wb = load_workbook(str(xlsx_yol))
    try:
        ws = wb[sayfa]
        return [str(r[0].value or "") for r in ws.iter_rows(min_row=ILK_VERI) if r[0].value]
    finally:
        wb.close()


def test_kayitlar_9001_surum_profilden_okunur_varsayilan_2026(tmp_path: Path):
    betik = _betik_yolu("iso-9001-dokuman-seti", "kayitlar_9001.py")
    profil = _profil_yaz(tmp_path / "p.json", standart="iso-9001", surum="2015")
    cikti = tmp_path / "out15"
    r = _calistir(betik, "--profil", str(profil), "--cikti", str(cikti), "--hangi", "yasal")
    assert r.returncode == 0, r.stderr
    assert "9001:2015" in _bilgi_standart(next(cikti.glob("*.xlsx")))

    varsayilan = tmp_path / "out26"
    r = _calistir(betik, "--kurulus", "ÖRNEK Makine A.Ş.", "--cikti", str(varsayilan), "--hangi", "yasal")
    assert r.returncode == 0, r.stderr
    assert "9001:2026" in _bilgi_standart(next(varsayilan.glob("*.xlsx")))


def test_kayitlar_9001_risk_ve_firsat_ayri_sayfalar(tmp_path: Path):
    betik = _betik_yolu("iso-9001-dokuman-seti", "kayitlar_9001.py")
    cikti = tmp_path / "out"
    r = _calistir(betik, "--kurulus", "ÖRNEK Makine A.Ş.", "--cikti", str(cikti), "--hangi", "riskfirsat")
    assert r.returncode == 0, r.stderr
    xlsx = next(cikti.glob("YS-KY-LS-02 *.xlsx"))
    wb = load_workbook(str(xlsx))
    try:
        assert {"Riskler", "Fırsatlar", "Yöntem"} <= set(wb.sheetnames)
    finally:
        wb.close()


def test_kayitlar_9001_tetkik_programi_surume_gore(tmp_path: Path):
    betik = _betik_yolu("iso-9001-dokuman-seti", "kayitlar_9001.py")
    satirlar = {}
    for surum in ("2015", "2026"):
        cikti = tmp_path / surum
        r = _calistir(betik, "--kurulus", "ÖRNEK Makine A.Ş.", "--cikti", str(cikti),
                      "--surum", surum, "--hangi", "tetkik")
        assert r.returncode == 0, r.stderr
        satirlar[surum] = _sayfa_ilk_sutun(next(cikti.glob("YS-KY-PN-05 *.xlsx")), "Program")
    assert "10.3 Sürekli iyileştirme" in satirlar["2015"]
    assert "6.1.3 Fırsatlar" in satirlar["2026"]
    assert "10.1 Sürekli iyileştirme" in satirlar["2026"]


def test_kayitlar_9001_mikro_sade_disi(tmp_path: Path):
    betik = _betik_yolu("iso-9001-dokuman-seti", "kayitlar_9001.py")
    mikro = _profil_yaz(tmp_path / "m.json", calisan_sayisi=8, standart="iso-9001", surum="2026")
    cikti = tmp_path / "out"
    r = _calistir(betik, "--profil", str(mikro), "--cikti", str(cikti), "--hangi", "surec,altyapi,bilgi")
    assert r.returncode == 0, r.stderr
    adlar = {p.name for p in cikti.glob("*.xlsx")}
    assert any(a.startswith("YS-KY-LS-01 ") for a in adlar)
    assert not any(a.startswith(("YS-KY-LS-08 ", "YS-KY-LS-09 ")) for a in adlar)


def test_kayitlar_9001_tedarikci_agirliklari_ve_formuller(tmp_path: Path):
    betik = _betik_yolu("iso-9001-dokuman-seti", "kayitlar_9001.py")
    cikti = tmp_path / "out"
    r = _calistir(betik, "--kurulus", "ÖRNEK Makine A.Ş.", "--cikti", str(cikti), "--hangi", "tedarikci,kalibrasyon")
    assert r.returncode == 0, r.stderr
    tedarikci = next(cikti.glob("YS-KY-LS-06 *.xlsx"))
    wb = load_workbook(str(tedarikci))
    try:
        ws = wb["Kriterler"]
        agirliklar = [ws.cell(r, 2).value for r in range(ILK_VERI, ILK_VERI + 7)]
        assert sum(int(a) for a in agirliklar) == 100
    finally:
        wb.close()
    kalibrasyon = next(cikti.glob("YS-KY-LS-07 *.xlsx"))
    assert all("EDATE(" in h for h in _formul_hucreleri(kalibrasyon, "Ölçüm Kaynakları", "Sonraki Kalibrasyon"))


# ------------------------------------------ mevzuat adları


def test_kayitlar_14001_atik_yonetmelikleri_guncel_ad(tmp_path: Path):
    betik = _betik_yolu("iso-14001-dokuman-seti", "kayitlar_14001.py")
    r = _calistir(betik, "--kurulus", "ÖRNEK Makine A.Ş.", "--cikti", str(tmp_path), "--hangi", "yasal")
    assert r.returncode == 0, r.stderr
    wb = load_workbook(str(next(tmp_path.glob("*.xlsx"))))
    try:
        adlar = {c.value for ws in wb for satir in ws.iter_rows() for c in satir}
    finally:
        wb.close()
    assert "Atık Yağların Yönetimi Yönetmeliği" in adlar
    assert "Atık Yağların Kontrolü Yönetmeliği" not in adlar
    assert "Atık Elektrikli ve Elektronik Eşyaların Yönetimi Hakkında Yönetmelik" in adlar
    assert "Atık Elektrikli ve Elektronik Eşyaların Kontrolü Yönetmeliği" not in adlar


def test_hedef_her_uretecte_ortak_kpi_dosyasidir(tmp_path: Path):
    """Bütün standartların hedefleri tek dosyada: aynı ad, aynı kod, süreçler proje klasöründen."""
    import json
    profil = _profil_yaz(tmp_path / "00_HAFIZA" / "proje_profili.json", standart="iso-9001", surum="2026")
    p = json.loads(profil.read_text(encoding="utf-8"))
    ornek = KOK / "_ortak" / "scripts" / "surec.ornek.json"
    surec = json.loads(ornek.read_text(encoding="utf-8"))
    p["surecler"] = [{a: surec.get(a) for a in ("no", "ad", "tur", "sahip_rol", "kart")}]
    hafiza.profil_yaz(profil, p)
    klasor = tmp_path / "00_HAFIZA" / "surecler"
    klasor.mkdir()
    (klasor / "SR-06.json").write_text(ornek.read_text(encoding="utf-8"), encoding="utf-8")
    cikti = tmp_path / "out"
    for skill, dosya in (("iso-9001-dokuman-seti", "kayitlar_9001.py"), ("iso-27001-dokuman-seti", "kayitlar_27001.py")):
        r = _calistir(_betik_yolu(skill, dosya), "--profil", str(profil), "--cikti", str(cikti),
                      "--hangi", "hedef", "--tarih", "2026-12-05")
        assert r.returncode == 0, r.stderr
    assert [x.name for x in cikti.iterdir()] == ["YS-FR-06 Hedef ve KPI Takibi.xlsx"]
    assert _sayfa_ilk_sutun(next(cikti.iterdir()), "Tanımlar")[0] == "KPI-06-1"


INGILIZCE_KIPLER = {
    "kayitlar_9001.py": [["--surum", "2015"], ["--surum", "2026"]],
    "kayitlar_14001.py": [["--yontem", "puanlama"], ["--yontem", "filtre"]],
    "kayitlar_45001.py": [["--yontem", "l-matris"], ["--yontem", "fine-kinney"]],
    "kayitlar_10002.py": [["--kod-modulu"]],
    "kayitlar_27701.py": [["--rol", x] for x in ("sorumlu", "isleyen", "her-ikisi")],
}


@pytest.mark.parametrize("calisan", [12, 45])          # mikro firmada kodlar ayrica cevrilir (SADE_ESLEME)
@pytest.mark.parametrize(("skill", "dosya", "kip"), [
    (skill, dosya, kip) for skill, dosya, _ in URETECLER for kip in INGILIZCE_KIPLER.get(dosya, [[]])])
def test_ingilizce_tam_uretim_turkce_birakmaz(skill: str, dosya: str, kip: list[str], calisan: int, tmp_path: Path):
    """Eksik çeviri üretimi durdurur; üretilen sette Türkçe kalıntı bloker olur."""
    import json
    standart = skill.removesuffix("-dokuman-seti")
    profil = _profil_yaz(tmp_path / "00_HAFIZA" / "proje_profili.json", standart=standart,
                         surum="2022", kapsam="Bulut hizmetleri.", calisan_sayisi=calisan)
    p = json.loads(profil.read_text(encoding="utf-8"))
    p["dil"], p["kapsam"]["metin_en"] = "en", "Cloud software development and operation services."
    hafiza.profil_yaz(profil, p)
    cikti = tmp_path / "out"
    r = _calistir(_betik_yolu(skill, dosya), "--profil", str(profil), "--cikti", str(cikti),
                  "--tarih", "2026-12-05", *kip)
    assert r.returncode == 0, r.stderr[-3000:]
    adlar = [x.name for x in cikti.glob("*.xlsx")]
    assert len(adlar) >= 8 and all(" EN " in x or x.startswith("EN ") for x in adlar), adlar
    sonuc = tt.tara(str(cikti), tt.profilden_sozluk(hafiza.profil_oku(str(profil))))
    kalinti = {k: v for k, v in sonuc["bloker"].items() if k != "6 Kirik dokuman kodu atfi"}
    assert kalinti == {}


@pytest.mark.parametrize("std,hangi,sayfa,sutunlar", [
    ("9001", "serbest", "Serbest Bırakma", ["Serbest Bırakan (ad ve görev)"]),
    ("9001", "degisiklik", "Değişiklikler", ["Onaylayan (rol)", "Uygulayan (ad ve görev)"]),
    ("20000", "degisiklik", "Değişiklikler", ["Onay Mercii", "Uygulayan (ad ve görev)"]),
    ("14001", "degisiklik", "Değişiklikler", ["Uygulayan (ad ve görev)"]),
    ("27701", "basvuru", "Başvurular", ["Adına İşlenen Veri Sorumlusu", "Veri Sorumlusuna İletim Tarihi"]),
])
def test_kaydi_yapan_kisi_ve_iletim_tarihi_gorunur(tmp_path: Path, monkeypatch, std, hangi, sayfa, sutunlar):
    klasor = "20000-1" if std == "20000" else std
    monkeypatch.syspath_prepend(str(KOK / "skills" / f"iso-{klasor}-dokuman-seti" / "scripts"))
    m = __import__(f"kayitlar_{std}")
    yol = str(tmp_path / "x.xlsx")

    getattr(m, hangi)({"kurulus": "KuzeyBulut", "tarih": "2026-12-24"}, yol)
    metin = {h for r in load_workbook(yol)[sayfa].iter_rows(values_only=True) for h in r if isinstance(h, str)}
    assert set(sutunlar) <= metin
