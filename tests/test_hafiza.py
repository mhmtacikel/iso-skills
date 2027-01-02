#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hafiza cekirdegi (hafiza.py) testleri."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

import hafiza
from conftest import ORTAK_SCRIPTS
from hafiza import (
    DOKUMAN_KOD_METIN_RE,
    DOKUMAN_KOD_RE,
    olcek_hesapla,
    profil_dogrula,
    profil_oku,
    profil_olustur,
    profil_yaz,
    profil_yolu_coz,
    proje_koku,
    sozluk_uret,
    uretec_kimligi,
)

HAFIZA_PY = ORTAK_SCRIPTS / "hafiza.py"
ORNEK_JSON = ORTAK_SCRIPTS / "proje_profili.ornek.json"


def _calistir(*arglar: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(HAFIZA_PY), *arglar],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def _temel_profil(
    calisan_sayisi: int = 18,
    regule: bool = False,
    tehlike_sinifi: str = "Az Tehlikeli",
    olcek: str | None = None,
) -> dict:
    return {
        "sema_surum": "1",
        "firma": {
            "unvan": "KuzeyBulut Yazılım Teknolojileri A.Ş.",
            "kisa_ad": "KuzeyBulut",
            "nace": "62.01",
            "tehlike_sinifi": tehlike_sinifi,
            "calisan_sayisi": calisan_sayisi,
            "lokasyonlar": ["İstanbul Ataşehir Ofis"],
            "regule": regule,
            "regule_aciklama": "",
        },
        "olcek": olcek,
        "standartlar": [{"kod": "iso-27001", "surum": "2022", "durum": "planlandi"}],
        "kapsam": {"metin": "Bulut yazılım geliştirme ve işletim.", "onay_tarihi": None},
        "kurumsal_kimlik": {
            "logo": None,
            "logo_yok_onayi": False,
            "sablon": None,
            "sablon_modu": "karma",
        },
        "roller": [],
        "sistemler": [],
        "dokumanlar": [],
        "onaylar": {"plan": None},
        "osint": {"durum": "yok", "rapor": None},
    }


def test_olustur_ve_oku(tmp_path: Path):
    yol = profil_olustur(str(tmp_path), "KuzeyBulut Yazılım A.Ş.", ["iso-27001", "iso-22301"])
    hedef = Path(yol)
    assert hedef == tmp_path / "00_HAFIZA" / "proje_profili.json"
    assert hedef.is_file()

    # UTF-8 BOM'suz, ensure_ascii=False, 2 bosluk girinti
    ham_bayt = hedef.read_bytes()
    assert not ham_bayt.startswith(b"\xef\xbb\xbf")
    ham_metin = ham_bayt.decode("utf-8")
    assert "KuzeyBulut Yazılım A.Ş." in ham_metin
    assert '\n  "sema_surum": "1"' in ham_metin

    p = profil_oku(yol)
    assert p["sema_surum"] == "1"
    assert p["firma"]["unvan"] == "KuzeyBulut Yazılım A.Ş."
    assert p["firma"]["calisan_sayisi"] == 0
    assert p["firma"]["regule"] is False
    assert p["olcek"] is None
    assert p["standartlar"] == [
        {"kod": "iso-27001", "surum": "", "durum": "planlandi"},
        {"kod": "iso-22301", "surum": "", "durum": "planlandi"},
    ]
    assert p["kapsam"] == {"metin": "", "onay_tarihi": None}
    assert p["kurumsal_kimlik"] == {
        "logo": None,
        "logo_yok_onayi": False,
        "sablon": None,
        "sablon_modu": "karma",
    }
    assert p["roller"] == []
    assert p["sistemler"] == []
    assert p["dokumanlar"] == []
    assert p["onaylar"] == {"plan": None}
    assert p["osint"] == {"durum": "yok", "rapor": None}
    assert profil_dogrula(p) == []


def test_olustur_var_olan_hata(tmp_path: Path):
    profil_olustur(str(tmp_path), "KuzeyBulut A.Ş.", ["iso-27001"])
    with pytest.raises(FileExistsError):
        profil_olustur(str(tmp_path), "KuzeyBulut A.Ş.", ["iso-27001"])


def test_bom_okunur(tmp_path: Path):
    dosya = tmp_path / "proje_profili.json"
    p = _temel_profil()
    dosya.write_bytes(b"\xef\xbb\xbf" + json.dumps(p, ensure_ascii=False, indent=2).encode("utf-8"))

    okunan = profil_oku(str(dosya))
    assert okunan["firma"]["unvan"] == "KuzeyBulut Yazılım Teknolojileri A.Ş."
    assert profil_dogrula(okunan) == []


def test_dogrula_eksik_alan():
    p = _temel_profil()
    del p["firma"]["unvan"]
    hatalar = profil_dogrula(p)
    assert any("firma.unvan" in h for h in hatalar)


def test_dogrula_tip_hatasi():
    p = _temel_profil()
    p["firma"]["calisan_sayisi"] = "çok"
    hatalar = profil_dogrula(p)
    assert any("firma.calisan_sayisi" in h for h in hatalar)


@pytest.mark.parametrize(
    ("calisan_sayisi", "regule", "tehlike_sinifi", "beklenen"),
    [
        (18, False, "Az Tehlikeli", "mikro"),
        (19, False, "", "mikro"),
        (20, False, "", "kobi"),
        (40, False, "", "kobi"),
        (99, False, "", "kobi"),
        (100, False, "", "kurumsal"),
        (40, True, "", "kurumsal"),
        (12, False, "Çok Tehlikeli", "kurumsal"),
        (150, False, "", "kurumsal"),
    ],
)
def test_olcek(calisan_sayisi: int, regule: bool, tehlike_sinifi: str, beklenen: str):
    p = _temel_profil(
        calisan_sayisi=calisan_sayisi,
        regule=regule,
        tehlike_sinifi=tehlike_sinifi,
        olcek=None,
    )
    assert olcek_hesapla(p) == beklenen


def test_olcek_gecersiz_kilma():
    p_mikro_zorla_kurumsal = _temel_profil(
        calisan_sayisi=10, regule=False, tehlike_sinifi="Az Tehlikeli", olcek="kurumsal"
    )
    assert olcek_hesapla(p_mikro_zorla_kurumsal) == "kurumsal"

    p_kurumsal_zorla_kobi = _temel_profil(
        calisan_sayisi=200, regule=True, tehlike_sinifi="Çok Tehlikeli", olcek="kobi"
    )
    assert olcek_hesapla(p_kurumsal_zorla_kobi) == "kobi"


def test_sozluk_terimleri():
    p = _temel_profil()
    p["roller"] = [
        {"unvan": "Genel Müdür", "sorumluluk": "Yönetim"},
        {"unvan": "Bilgi Güvenliği Yöneticisi", "sorumluluk": "BGYS"},
    ]
    p["sistemler"] = [
        {"ad": "AWS Frankfurt", "tur": "bulut"},
        {"ad": "GitHub Enterprise", "tur": "kod"},
    ]
    p["firma"]["lokasyonlar"] = ["İstanbul Ataşehir", "Ankara Ar-Ge"]
    p["firma"]["kisa_ad"] = "KuzeyBulut"
    p["kapsam"]["metin"] = "SaaS geliştirme ve barındırma."

    sozluk = sozluk_uret(p)
    assert sozluk["unvan"] == "KuzeyBulut Yazılım Teknolojileri A.Ş."
    assert sozluk["unvan_varyantlari"] == []
    assert sozluk["kapsam_metni"] == "SaaS geliştirme ve barındırma."
    assert sozluk["terimler"] == [
        "Genel Müdür",
        "Bilgi Güvenliği Yöneticisi",
        "AWS Frankfurt",
        "GitHub Enterprise",
        "İstanbul Ataşehir",
        "Ankara Ar-Ge",
        "KuzeyBulut",
    ]


def test_bilinmeyen_anahtar_korunur(tmp_path: Path):
    yol = profil_olustur(str(tmp_path), "KuzeyBulut A.Ş.", ["iso-27001"])
    p = profil_oku(yol)
    p["faz2_ozel"] = {"denetim_takvimi": ["2026-Q4"], "not": "korunmali"}
    p["firma"]["vergi_no"] = "1234567890"
    profil_yaz(yol, p)

    okunan = profil_oku(yol)
    assert okunan["faz2_ozel"] == {"denetim_takvimi": ["2026-Q4"], "not": "korunmali"}
    assert okunan["firma"]["vergi_no"] == "1234567890"
    assert profil_dogrula(okunan) == []


def test_cli_bozuk_json_traceback_yok(tmp_path: Path):
    bozuk = tmp_path / "bozuk.json"
    bozuk.write_text("{bozuk json", encoding="utf-8")

    sonuc = _calistir("dogrula", str(bozuk))
    assert sonuc.returncode == 2
    assert "Traceback" not in sonuc.stderr
    assert "Traceback" not in sonuc.stdout
    assert "HATA:" in sonuc.stderr


def test_dogrula_kisi_adi_ve_unvan():
    p_gecerli = _temel_profil()
    p_gecerli["roller"] = [
        {"unvan": "Genel Müdür", "sorumluluk": "Yönetim"},
        {"unvan": "Bilgi Güvenliği Yöneticisi", "sorumluluk": "BGYS"},
        {"unvan": "İSG Uzmanı", "sorumluluk": "İSG"},
        {"unvan": "İSG UZMANI", "sorumluluk": "Büyük harf Türkçe İ/I testi"},
    ]
    assert profil_dogrula(p_gecerli) == []

    for kisi_adi in ("Ahmet Yılmaz", "Sn. Yılmaz", "Bay Mehmet", "Bayan Ayşe", "Sayın Ali Kaya", "Ali Can Demir"):
        p_hatali = _temel_profil()
        p_hatali["roller"] = [{"unvan": kisi_adi, "sorumluluk": "Yönetim"}]
        hatalar = profil_dogrula(p_hatali)
        assert any("roller: kişi adı yazılmaz, unvan yazın" in h for h in hatalar), (
            f"Beklenen kisi adi hatasi gelmedi: {kisi_adi!r} -> {hatalar}"
        )


def test_amir_usta_memur_sofor_unvandir_kisi_adi_yine_yakalanir():
    for unvan in ("Vardiya Amiri", "Nöbetçi Amir", "Bakım Ustası", "Muhasebe Memuru", "Servis Şoförü"):
        assert not hafiza._kisi_adi_mi(unvan), unvan
    for ad in ("Ali Yılmaz", "Hasan Usta"):     # Usta yaygin bir soyadidir
        assert hafiza._kisi_adi_mi(ad), ad


def test_dogrula_enum_ve_zorunlu_alanlar():
    p = _temel_profil()
    p["sema_surum"] = ""
    p["standartlar"] = []
    p["olcek"] = "dev"
    p["kurumsal_kimlik"]["sablon_modu"] = "ozel"
    p["osint"]["durum"] = "bekliyor"
    p["firma"]["calisan_sayisi"] = True  # bool tam sayi sayilmamali

    hatalar = profil_dogrula(p)
    assert any("sema_surum" in h for h in hatalar)
    assert any("standartlar" in h for h in hatalar)
    assert any("olcek" in h for h in hatalar)
    assert any("kurumsal_kimlik.sablon_modu" in h for h in hatalar)
    assert any("osint.durum" in h for h in hatalar)
    assert any("firma.calisan_sayisi" in h for h in hatalar)


def test_ornek_profil_gecerli_ve_mikro():
    p = profil_oku(ORNEK_JSON)
    assert profil_dogrula(p) == []
    assert olcek_hesapla(p) == "mikro"
    sozluk = sozluk_uret(p)
    assert sozluk["unvan"] == p["firma"]["unvan"]
    assert "Genel Müdür" in sozluk["terimler"]
    assert p["firma"]["kisa_ad"] in sozluk["terimler"]


def test_turkce_yol_olustur_ve_oku(tmp_path: Path):
    klasor = tmp_path / "Örnek_Müşteri_İSG_Şirketi"
    yol = profil_olustur(str(klasor), "Şafak Çelik Ürünleri A.Ş.", ["iso-45001"])
    p = profil_oku(yol)
    assert p["firma"]["unvan"] == "Şafak Çelik Ürünleri A.Ş."
    assert profil_dogrula(p) == []


def test_cli_alt_komutlar(tmp_path: Path):
    # olustur
    r_olustur = _calistir(
        "olustur",
        str(tmp_path),
        "--unvan",
        "KuzeyBulut Yazılım A.Ş.",
        "--standart",
        "iso-27001",
        "--standart",
        "iso-22301",
    )
    assert r_olustur.returncode == 0
    profil_yol = Path(r_olustur.stdout.strip())
    assert profil_yol.is_file()

    # dogrula -> 0
    r_dogrula = _calistir("dogrula", str(profil_yol))
    assert r_dogrula.returncode == 0

    # olcek -> mikro
    r_olcek = _calistir("olcek", str(profil_yol))
    assert r_olcek.returncode == 0
    assert r_olcek.stdout.strip() == "mikro"

    # sozluk -> stdout JSON
    r_sozluk_stdout = _calistir("sozluk", str(profil_yol))
    assert r_sozluk_stdout.returncode == 0
    assert json.loads(r_sozluk_stdout.stdout)["unvan"] == "KuzeyBulut Yazılım A.Ş."

    # sozluk --json -> dosya
    cikti_json = tmp_path / "sozluk.json"
    r_sozluk_dosya = _calistir("sozluk", str(profil_yol), "--json", str(cikti_json))
    assert r_sozluk_dosya.returncode == 0
    assert json.loads(cikti_json.read_text(encoding="utf-8"))["unvan"] == "KuzeyBulut Yazılım A.Ş."

    # dogrula hatali profil -> cikis 2, HATA:, traceback yok
    p = profil_oku(profil_yol)
    p["roller"] = [{"unvan": "Ahmet Yılmaz", "sorumluluk": "Yönetim"}]
    profil_yaz(profil_yol, p)
    r_hatali = _calistir("dogrula", str(profil_yol))
    assert r_hatali.returncode == 2
    assert "HATA:" in r_hatali.stderr
    assert "Traceback" not in r_hatali.stderr

    # kullanim hatasi -> cikis 1, HATA:, traceback yok
    r_kullanim = _calistir("olustur", str(tmp_path))
    assert r_kullanim.returncode == 1
    assert "HATA:" in r_kullanim.stderr
    assert "Traceback" not in r_kullanim.stderr


def test_dogrula_null_olmayan_alanlar_reddedilir():
    # Null olamayacak alanlara acik None verilince hata donmeli
    p = _temel_profil()
    p["kurumsal_kimlik"]["sablon_modu"] = None
    p["osint"]["durum"] = None
    p["firma"]["calisan_sayisi"] = None
    p["roller"] = None
    p["firma"]["regule"] = None
    p["kapsam"] = None

    hatalar = profil_dogrula(p)
    assert any("kurumsal_kimlik.sablon_modu" in h for h in hatalar)
    assert any("osint.durum" in h for h in hatalar)
    assert any("firma.calisan_sayisi" in h for h in hatalar)
    assert any("roller" in h for h in hatalar)
    assert any("firma.regule" in h for h in hatalar)
    assert any("kapsam" in h for h in hatalar)

    # Null olabilen 6 alan None kabul etmeli; istege bagli anahtarlar yokken gecmeli
    minimal = {
        "sema_surum": "1",
        "firma": {"unvan": "KuzeyBulut A.Ş."},
        "olcek": None,
        "standartlar": [{"kod": "iso-27001"}],
        "kapsam": {"metin": "", "onay_tarihi": None},
        "kurumsal_kimlik": {"logo": None, "sablon": None, "sablon_modu": "birebir"},
        "onaylar": {"plan": None},
        "osint": {"durum": "atlandi", "rapor": None},
    }
    assert profil_dogrula(minimal) == []


def test_dogrula_sema_surum_birebir_bir():
    for gecersiz in ("2", "abc", "1.0"):
        p = _temel_profil()
        p["sema_surum"] = gecersiz
        hatalar = profil_dogrula(p)
        assert any("sema_surum" in h for h in hatalar)


def test_olcek_hesapla_gecersiz_olcek_ve_negatif_calisan(tmp_path: Path):
    for kotu_olcek in ("dev", "", 123):
        p = _temel_profil(olcek=None)
        p["olcek"] = kotu_olcek
        with pytest.raises(ValueError, match="olcek"):
            olcek_hesapla(p)

    p_neg = _temel_profil(calisan_sayisi=-1)
    with pytest.raises(ValueError, match="firma.calisan_sayisi"):
        olcek_hesapla(p_neg)

    # CLI olcek gecersiz olcek ile cikis 2 ve HATA: donmeli (traceback yok)
    bozuk_olcek = tmp_path / "gecersiz_olcek.json"
    p_cli = _temel_profil()
    p_cli["olcek"] = "dev"
    profil_yaz(bozuk_olcek, p_cli)
    r = _calistir("olcek", str(bozuk_olcek))
    assert r.returncode == 2
    assert "HATA:" in r.stderr
    assert "Traceback" not in r.stderr


def test_olustur_gecersiz_girdi_dosya_yazmaz(tmp_path: Path):
    hedef_1 = tmp_path / "bos_unvan"
    with pytest.raises(ValueError, match="firma.unvan"):
        profil_olustur(str(hedef_1), "   ", ["iso-27001"])
    assert not (hedef_1 / "00_HAFIZA").exists()

    hedef_2 = tmp_path / "bos_standart"
    with pytest.raises(ValueError, match="standartlar"):
        profil_olustur(str(hedef_2), "KuzeyBulut A.Ş.", [])
    assert not (hedef_2 / "00_HAFIZA").exists()

    hedef_3 = tmp_path / "bos_kod"
    with pytest.raises(ValueError, match="standartlar"):
        profil_olustur(str(hedef_3), "KuzeyBulut A.Ş.", [""])
    assert not (hedef_3 / "00_HAFIZA").exists()


def test_sozluk_liste_olmayan_alanlari_yok_sayar():
    p = _temel_profil()
    p["roller"] = 42
    p["sistemler"] = {"ad": "AWS"}
    p["firma"]["lokasyonlar"] = "İstanbul"
    p["firma"]["kisa_ad"] = "KuzeyBulut"

    sozluk = sozluk_uret(p)
    assert sozluk["terimler"] == ["KuzeyBulut"]


# ------------------------------------------------------------ uretec_kimligi
def test_uretec_kimligi_yalniz_kurulus_profilsiz():
    kurulus, sade, profil = uretec_kimligi("  ACME A.Ş.  ", None, False)
    assert kurulus == "ACME A.Ş."
    assert sade is False
    assert profil is None
    assert uretec_kimligi("ACME A.Ş.", None, True)[1] is True


def test_uretec_kimligi_profilden_unvan_ve_profil_dondurur(tmp_path: Path):
    yol = tmp_path / "p.json"
    profil_yaz(yol, _temel_profil(calisan_sayisi=45))
    kurulus, sade, profil = uretec_kimligi(None, str(yol), False)
    assert kurulus == "KuzeyBulut Yazılım Teknolojileri A.Ş."
    assert sade is False  # kobi
    assert isinstance(profil, dict) and profil["firma"]["unvan"] == kurulus

    # bosluk-yalniz kurulus profil unvanina duser
    kurulus2, _, _ = uretec_kimligi("   ", str(yol), False)
    assert kurulus2 == "KuzeyBulut Yazılım Teknolojileri A.Ş."

    # acik kurulus profil unvanindan ustundur
    kurulus3, _, _ = uretec_kimligi(" Baska A.Ş. ", str(yol), False)
    assert kurulus3 == "Baska A.Ş."


def test_uretec_kimligi_mikro_olcek_sadeyi_acar(tmp_path: Path):
    mikro = tmp_path / "mikro.json"
    profil_yaz(mikro, _temel_profil(calisan_sayisi=10))
    assert uretec_kimligi(None, str(mikro), False)[1] is True

    kobi = tmp_path / "kobi.json"
    profil_yaz(kobi, _temel_profil(calisan_sayisi=45))
    assert uretec_kimligi(None, str(kobi), False)[1] is False
    assert uretec_kimligi(None, str(kobi), True)[1] is True

    acik_mikro = tmp_path / "acik_mikro.json"
    profil_yaz(acik_mikro, _temel_profil(calisan_sayisi=500, olcek="mikro"))
    assert uretec_kimligi(None, str(acik_mikro), False)[1] is True


@pytest.mark.parametrize("kurulus", [None, "", "   ", "\t\n"])
def test_uretec_kimligi_ikisi_de_yoksa_value_error(kurulus):
    with pytest.raises(ValueError, match="--kurulus veya --profil"):
        uretec_kimligi(kurulus, None, False)


def test_uretec_kimligi_profilde_bos_unvan_ve_yalniz_bosluk_kurulus(tmp_path: Path):
    p = _temel_profil()
    p["firma"]["unvan"] = "   "
    yol = tmp_path / "bos_unvan.json"
    profil_yaz(yol, p)
    with pytest.raises(ValueError, match="--kurulus veya --profil"):
        uretec_kimligi("   ", str(yol), False)


def test_uretec_kimligi_bozuk_veya_eksik_profil_value_error(tmp_path: Path):
    bozuk = tmp_path / "bozuk.json"
    bozuk.write_text("{gecersiz", encoding="utf-8")
    with pytest.raises(ValueError, match="Profil okunamadı"):
        uretec_kimligi("ACME", str(bozuk), False)
    with pytest.raises(ValueError, match="Profil okunamadı"):
        uretec_kimligi("ACME", str(tmp_path / "yok.json"), False)

    gecersiz_olcek = _temel_profil()
    gecersiz_olcek["olcek"] = "dev"
    yol = tmp_path / "olcek.json"
    profil_yaz(yol, gecersiz_olcek)
    with pytest.raises(ValueError, match="Profil okunamadı"):
        uretec_kimligi("ACME", str(yol), False)


# ------------------------------------ tek dokuman kodu dilbilgisi ve yollar
@pytest.mark.parametrize(
    "kod",
    [
        "BGYS-PL-01",
        "BGYS-PR-03",
        "YS-EK-01",
        "YS-TL-01-01",
        "İSYS-FR-02",
        "İSYS-PN-04",
        "İSGYS-TL-201",
        "İSGYS-LS-14",
        "HYYS-LS-08",
        "KVYS-FR-05",
        "YZYS-LS-01",
        "EYS-PR-102-02",
    ],
)
def test_dokuman_kod_dilbilgisi_gecerliler(kod: str):
    assert DOKUMAN_KOD_RE.fullmatch(kod) is not None
    assert DOKUMAN_KOD_METIN_RE.findall(f"Bkz. ({kod}) ve {kod}.") == [kod, kod]


@pytest.mark.parametrize(
    "kod",
    [
        "BGYS-PR-1",
        "BGYS-PR-1234",
        "BGYS-RP-01",
        "TLS-AES-256",
        "KVYS-PR-12b",
        "BGYS-PR-03-1",
        "BGYS-PR-03-01-02",
        "proje_profili",
        "README",
    ],
)
def test_dokuman_kod_dilbilgisi_gecersizler(kod: str):
    assert DOKUMAN_KOD_RE.fullmatch(kod) is None
    assert DOKUMAN_KOD_METIN_RE.findall(f"Metin {kod} sonu") == []


def test_proje_koku_ve_profil_yolu_coz(tmp_path: Path, monkeypatch):
    proje = tmp_path / "Şafak_Proje"
    for alt in ("00_HAFIZA", "00_hafiza", "00_Hafıza"):
        p_yol = proje / alt / "proje_profili.json"
        assert Path(proje_koku(p_yol)).resolve() == proje.resolve()

    duz = tmp_path / "duz_klasor" / "proje_profili.json"
    assert Path(proje_koku(duz)).resolve() == (tmp_path / "duz_klasor").resolve()

    cozulen = profil_yolu_coz("00_HAFIZA/logo.png", proje)
    assert cozulen is not None and Path(cozulen) == proje / "00_HAFIZA" / "logo.png"

    sahte_ev = tmp_path / "ev"
    monkeypatch.setenv("HOME", str(sahte_ev))
    monkeypatch.setenv("USERPROFILE", str(sahte_ev))
    ev_logo = profil_yolu_coz("~/firma/logo.png", proje)
    assert ev_logo is not None and Path(ev_logo) == sahte_ev / "firma" / "logo.png"

    assert profil_yolu_coz(None, proje) is None
    assert profil_yolu_coz("   ", proje) is None
    assert hafiza.DOKUMAN_TURLERI == ("PL", "EK", "PR", "PN", "TL", "FR", "LS", "SK", "SN")


# ------------------------------- 3.1.0: ISO 14001 çevre alt sınırı (olcek)
@pytest.mark.parametrize(
    ("alanlar", "calisan", "beklenen"),
    [
        ({"cevre_izin_sinifi": "Ek-1"}, 5, "kurumsal"),
        ({"ced_karari": "ÇED Olumlu"}, 5, "kurumsal"),
        ({"atik_isleme_lisansi": True}, 5, "kurumsal"),
        ({"cevre_izin_sinifi": "Ek-2"}, 5, "kobi"),
        ({"ced_karari": "ÇED Gerekli Değildir"}, 5, "kobi"),
        ({"cevre_izin_sinifi": "Ek-2"}, 150, "kurumsal"),
        ({"cevre_izin_sinifi": "Yok", "ced_karari": "Yok", "atik_isleme_lisansi": False}, 5, "mikro"),
        ({"cevre_izin_sinifi": ""}, 5, "mikro"),
    ],
)
def test_olcek_cevre_alt_siniri(alanlar: dict, calisan: int, beklenen: str):
    p = _temel_profil(calisan_sayisi=calisan)
    p["firma"].update(alanlar)
    assert profil_dogrula(p) == []
    assert olcek_hesapla(p) == beklenen


def test_cevre_alanlari_gecersiz_deger_reddedilir():
    p = _temel_profil()
    p["firma"]["cevre_izin_sinifi"] = "Ek-3"
    p["firma"]["ced_karari"] = "Olumlu"
    p["firma"]["atik_isleme_lisansi"] = "evet"
    hatalar = "\n".join(profil_dogrula(p))
    assert "cevre_izin_sinifi" in hatalar
    assert "ced_karari" in hatalar
    assert "atik_isleme_lisansi" in hatalar
    with pytest.raises(ValueError):
        olcek_hesapla(p)


def test_belge_dizini_ayni_setteki_dosyayi_secer(tmp_path):
    """Eski surum klasoru de projedeyse kopru, ciktiyla ayni setteki dosyaya gider."""
    for s in ("Set_Rev01", "Set_Rev02"):
        (tmp_path / s / "02_Prosedurler").mkdir(parents=True)
        (tmp_path / s / "02_Prosedurler" / "YS-PR-01 Risk.docx").write_bytes(b"x")
    for s in ("Set_Rev01", "Set_Rev02"):
        cikti = tmp_path / s / "07_Denetim_Hazirlik"
        assert s in hafiza.belge_dizini(tmp_path, yakin=cikti)["YS-PR-01"]
    assert "Set_Rev01" in hafiza.belge_dizini(tmp_path)["YS-PR-01"]


@pytest.mark.parametrize("ad", [
    "Fabrika Müdürlüğü", "Genel Koordinatörlük", "Montaj Hattı", "Kesim Atölyesi", "Çağrı Merkezi", "Teknik Servis",
    "Öğrenci İşleri", "Saha Operasyonları", "Merkez Mutfak", "Kalıp Atölyesi", "Kontrol Laboratuvarı", "Ana Şantiye"])
def test_olagan_birim_adi_kisi_adi_sayilmaz(ad: str):
    assert not hafiza._kisi_adi_mi(ad, birim=True)


@pytest.mark.parametrize("unvan", [
    "Kalite Kontrol Elemanı", "Ön Muhasebe Elemanı", "Yazılım Geliştirici", "Kalite Kontrolcü", "Montaj İşçisi",
    "Mali Müşavir", "Kalite Laborantı", "Destek Personeli", "Sorumlu Hemşire", "Sınıf Öğretmeni", "Mutfak Aşçısı",
    "Veri Bilimci", "Arka Uç Geliştiricisi", "Depo Görevlisi", "Genel Sekreter", "Proje Mimarı"])
def test_olagan_unvan_kisi_adi_sayilmaz(unvan: str):
    assert not hafiza._kisi_adi_mi(unvan)


@pytest.mark.parametrize("ad", ["Ayşe Yılmaz", "Deniz Örnek", "Ali Can Demir", "Fatma Usta", "Ahmet Aşçı", "Ayşe Mimar", "Sayın Deniz Örnek"])
def test_kisi_adi_yakalanmaya_devam_eder(ad: str):
    assert hafiza._kisi_adi_mi(ad) and hafiza._kisi_adi_mi(ad, birim=True)
