#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""K1–K4 kapilari (kapi.py) ve bagimsiz denetim paketi (denetim_paketi.py) testleri."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Callable

import pytest

import denetim_paketi
import hafiza
import kapi
import on_bilgi
import soru_bankasi
from conftest import ORTAK_SCRIPTS, png
from ys_docx import Kimlik, standart_belge

KAPI_PY = ORTAK_SCRIPTS / "kapi.py"
DENETIM_PAKETI_PY = ORTAK_SCRIPTS / "denetim_paketi.py"
FIKSTUR = Path(__file__).resolve().parent / "fikstur"
FIKSTUR_KAYNAK = FIKSTUR / "kaynak"
FIKSTUR_BOZUK = FIKSTUR / "bozuk"


def _cli(betik: Path, *arglar: str) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
    return subprocess.run(
        [sys.executable, str(betik), *arglar],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
    )


def _profil_hazirla(
    proje_dir: Path,
    duzenle: Callable[[dict], None] | None = None,
    unvan: str = "KuzeyBulut Yazılım Teknolojileri A.Ş.",
    standartlar: list[str] | None = None,
) -> tuple[Path, dict]:
    yol = Path(hafiza.profil_olustur(str(proje_dir), unvan, standartlar or ["iso-27001"]))
    p = hafiza.profil_oku(yol)
    p["standartlar"][0]["surum"] = "2022"
    p["firma"]["kisa_ad"] = "KuzeyBulut"
    p["firma"]["lokasyonlar"] = ["İstanbul Ataşehir Ofis"]
    p["roller"] = [
        {"unvan": "Genel Müdür", "sorumluluk": "Yönetim"},
        {"unvan": "Bilgi Güvenliği Sorumlusu", "sorumluluk": "BGYS işletimi"},
    ]
    p["sistemler"] = [{"ad": "AWS Frankfurt", "tur": "bulut"}]
    if duzenle is not None:
        duzenle(p)
    hafiza.profil_yaz(yol, p)
    return yol, p


def _kucuk_set_uret(
    set_dir: Path,
    bloker_metin: str | None = None,
    alt_klasor_pl: str | None = None,
) -> tuple[str, str]:
    """ys_docx ile iki kucuk .docx uretir; goreli dosya yollarini ('/' ayracli) doner."""
    set_dir.mkdir(parents=True, exist_ok=True)

    k1 = Kimlik(
        kurulus="KuzeyBulut Yazılım Teknolojileri A.Ş.",
        ad="Bilgi Güvenliği Politikası",
        kod="YS-BG-PL-01",
        sistem="BGYS",
        standart="ISO/IEC 27001:2022",
        revizyon="00",
        tarih="2026-12-05",
        hazirlayan="Bilgi Güvenliği Sorumlusu",
        kontrol_eden="Teknoloji Direktörü",
        onaylayan="Genel Müdür",
    )
    d1 = standart_belge(
        k1,
        [
            ("h1", "1. Amaç"),
            ("p", "Bu politika KuzeyBulut bilgi varlıklarını korumaya yönelik ilkeleri belirler."),
            ("h1", "2. Kapsam"),
            ("p", "İstanbul Ataşehir Ofis ve AWS Frankfurt ortamları kapsam içindedir."),
            ("h1", "3. Sorumluluklar"),
            ("p", bloker_metin or "Genel Müdür politikayı yılda bir kez gözden geçirir."),
        ],
    )
    pl_hedef = (set_dir / alt_klasor_pl / k1.dosya_adi()) if alt_klasor_pl else (set_dir / k1.dosya_adi())
    pl_hedef.parent.mkdir(parents=True, exist_ok=True)
    d1.kaydet(str(pl_hedef))

    k2 = Kimlik(
        kurulus="KuzeyBulut Yazılım Teknolojileri A.Ş.",
        ad="Doküman Kontrol",
        kod="YS-BG-PR-01",
        sistem="BGYS",
        standart="ISO/IEC 27001:2022",
        revizyon="00",
        tarih="2026-12-05",
        hazirlayan="Bilgi Güvenliği Sorumlusu",
        kontrol_eden="Teknoloji Direktörü",
        onaylayan="Genel Müdür",
    )
    d2 = standart_belge(
        k2,
        [
            ("h1", "1. Amaç"),
            ("p", "Bu prosedür YS-BG-PL-01 kapsamındaki kontrollü dokümanları düzenler."),
            ("h1", "2. Kapsam"),
            ("p", "Bilgi Güvenliği Sorumlusu dokümanları yılda bir kez gözden geçirir."),
        ],
    )
    pr_hedef = set_dir / k2.dosya_adi()
    d2.kaydet(str(pr_hedef))

    return (
        pl_hedef.relative_to(set_dir).as_posix(),
        pr_hedef.relative_to(set_dir).as_posix(),
    )


def _gecerli_denetim_sonucu(**ozel) -> dict:
    veri = {
        "karar": "GECTI",
        "denetci": "alt-ajan",
        "asama1": [
            {"madde": "ISO/IEC 27001:2022 madde 5.2", "sonuc": "E", "not": "YS-BG-PL-01 karşılıyor"},
            {"madde": "ISO/IEC 27001:2022 madde 7.5", "sonuc": "E", "not": "YS-BG-PR-01 karşılıyor"},
        ],
        "asama2": [
            {
                "madde": "Firma özgüllüğü",
                "sonuc": "E",
                "not": "Roller ve sistemler profille uyumlu",
            },
        ],
        "sert_ret": [],
        "tarih": "2026-12-05",
    }
    veri.update(ozel)
    return veri


def _denetim_sonucu_yaz(set_dir: Path, veri: dict) -> Path:
    hedef = set_dir / "_denetim" / "DENETIM_SONUCU.json"
    hedef.parent.mkdir(parents=True, exist_ok=True)
    hedef.write_text(json.dumps(veri, ensure_ascii=False, indent=2), encoding="utf-8")
    return hedef


# ---------------------------------------------------------------- K1 testleri


def test_k1_logo_yok_onaysiz_ret(tmp_path: Path):
    def duzenle(p: dict) -> None:
        p["kurumsal_kimlik"]["logo"] = None
        p["kurumsal_kimlik"]["logo_yok_onayi"] = False
        p["osint"]["durum"] = "tamam"

    yol, p = _profil_hazirla(tmp_path, duzenle)
    ret = kapi.kapi_k1(p, tmp_path)
    assert ret
    assert any("logo" in r for r in ret)

    r = _cli(KAPI_PY, "K1", "--profil", str(yol))
    assert r.returncode == 2
    assert "RET:" in r.stderr
    assert "Traceback" not in r.stderr


def test_k1_logo_yok_onayli_gecer(tmp_path: Path):
    def duzenle(p: dict) -> None:
        p["kurumsal_kimlik"]["logo"] = None
        p["kurumsal_kimlik"]["logo_yok_onayi"] = True
        p["osint"]["durum"] = "atlandi"

    yol, p = _profil_hazirla(tmp_path, duzenle)
    assert kapi.kapi_k1(p, tmp_path) == []

    r = _cli(KAPI_PY, "K1", "--profil", str(yol))
    assert r.returncode == 0
    assert "TAMAM:" in r.stdout


def test_k1_goreli_logo_proje_kokunden_cozulur(tmp_path: Path):
    proje_dir = tmp_path / "Şafak_Proje"
    yol, p = _profil_hazirla(proje_dir)
    png(proje_dir / "00_HAFIZA", 16, 16, "firma_logo.png")
    p["kurumsal_kimlik"]["logo"] = "00_HAFIZA/firma_logo.png"
    p["kurumsal_kimlik"]["logo_yok_onayi"] = False
    p["osint"]["durum"] = "tamam"
    hafiza.profil_yaz(yol, p)

    assert Path(kapi.proje_koku(yol)).resolve() == proje_dir.resolve()
    assert kapi.kapi_k1(p, kapi.proje_koku(yol)) == []

    r = _cli(KAPI_PY, "K1", "--profil", str(yol))
    assert r.returncode == 0


def test_k1_osint_yok_ve_gecersiz_profil_ret(tmp_path: Path):
    def duzenle(p: dict) -> None:
        p["kurumsal_kimlik"]["logo_yok_onayi"] = True
        p["osint"]["durum"] = "yok"

    _, p = _profil_hazirla(tmp_path / "p1", duzenle)
    ret_osint = kapi.kapi_k1(p, tmp_path / "p1")
    assert any("osint.durum" in r for r in ret_osint)

    p_bozuk = dict(p)
    p_bozuk["osint"] = {"durum": "tamam", "rapor": None}
    p_bozuk["firma"] = dict(p["firma"], calisan_sayisi="çok")
    ret_profil = kapi.kapi_k1(p_bozuk, tmp_path / "p1")
    assert any("profil geçersiz" in r for r in ret_profil)


# ---------------------------------------------------------------- K2 testleri


def test_k2_plan_onaysiz_ret(tmp_path: Path):
    def duzenle(p: dict) -> None:
        p["kapsam"]["metin"] = "KuzeyBulut bulut yazılım geliştirme ve işletim hizmetleri."
        p["kapsam"]["onay_tarihi"] = "2026-12-05"
        p["onaylar"]["plan"] = None
        p["dokumanlar"] = [
            {"kod": "YS-BG-PL-01", "ad": "Bilgi Güvenliği Politikası", "tur": "PL", "rev": "00", "durum": "planlandi"}
        ]

    yol, p = _profil_hazirla(tmp_path, duzenle)
    ret = kapi.kapi_k2(p)
    assert ret
    assert any("onaylar.plan" in r for r in ret)

    r = _cli(KAPI_PY, "K2", "--profil", str(yol))
    assert r.returncode == 2
    assert "RET:" in r.stderr
    assert "Traceback" not in r.stderr


def test_k2_kapsam_ve_dokuman_eksik_ret(tmp_path: Path):
    def duzenle(p: dict) -> None:
        p["kapsam"]["onay_tarihi"] = None
        p["onaylar"]["plan"] = "2026-12-05"
        p["dokumanlar"] = []

    _, p = _profil_hazirla(tmp_path, duzenle)
    ret = kapi.kapi_k2(p)
    assert any("kapsam.onay_tarihi" in r for r in ret)
    assert any("dokumanlar" in r for r in ret)


def test_k2_gecer(tmp_path: Path):
    def duzenle(p: dict) -> None:
        p["kapsam"]["metin"] = "KuzeyBulut bulut yazılım geliştirme ve işletim hizmetleri."
        p["kapsam"]["onay_tarihi"] = "2026-12-05"
        p["onaylar"]["plan"] = "2026-12-05"
        p["dokumanlar"] = [
            {"kod": "YS-BG-PL-01", "ad": "Bilgi Güvenliği Politikası", "tur": "PL", "rev": "00", "durum": "planlandi"}
        ]

    yol, p = _profil_hazirla(tmp_path, duzenle)
    assert kapi.kapi_k2(p) == []

    r = _cli(KAPI_PY, "K2", "--profil", str(yol))
    assert r.returncode == 0
    assert "TAMAM:" in r.stdout


# ---------------------------------------------------------------- K3 testleri


def test_k3_bozuk_kaynak_ret():
    ret = kapi.kapi_k3(FIKSTUR_BOZUK)
    assert ret
    assert any("YS-BG-PR-91" in r for r in ret)

    r = _cli(KAPI_PY, "K3", "--kaynak", str(FIKSTUR_BOZUK))
    assert r.returncode == 2
    assert "RET:" in r.stderr
    assert "Traceback" not in r.stderr


def test_k3_gecerli_kaynak_gecer():
    assert kapi.kapi_k3(FIKSTUR_KAYNAK) == []

    r = _cli(KAPI_PY, "K3", "--kaynak", str(FIKSTUR_KAYNAK))
    assert r.returncode == 0
    assert "TAMAM:" in r.stdout


def test_k3_bos_veya_olmayan_klasor_ret(tmp_path: Path):
    assert kapi.kapi_k3(tmp_path)
    assert kapi.kapi_k3(tmp_path / "olmayan_klasor")


# ---------------------------------------------------------------- K4 testleri


def test_k4_denetim_sonucu_yok_ret(tmp_path: Path):
    yol, p = _profil_hazirla(tmp_path / "proje")
    set_dir = tmp_path / "set"
    _kucuk_set_uret(set_dir)

    ret = kapi.kapi_k4(set_dir, p)
    assert ret
    assert any("DENETIM_SONUCU.json" in r for r in ret)

    r = _cli(KAPI_PY, "K4", "--profil", str(yol), "--set", str(set_dir))
    assert r.returncode == 2
    assert "RET:" in r.stderr
    assert "Traceback" not in r.stderr


def test_k4_sert_ret_dolu_ret(tmp_path: Path):
    yol, p = _profil_hazirla(tmp_path / "proje")
    set_dir = tmp_path / "set"
    _kucuk_set_uret(set_dir)
    _denetim_sonucu_yaz(
        set_dir,
        _gecerli_denetim_sonucu(sert_ret=["Var olmayan sisteme atıf: ERP-99"]),
    )

    ret = kapi.kapi_k4(set_dir, p)
    assert ret
    assert any("sert ret" in r and "ERP-99" in r for r in ret)

    r = _cli(KAPI_PY, "K4", "--profil", str(yol), "--set", str(set_dir))
    assert r.returncode == 2
    assert "RET:" in r.stderr


def test_k4_gecer(tmp_path: Path):
    yol, p = _profil_hazirla(tmp_path / "proje")
    set_dir = tmp_path / "set"
    _kucuk_set_uret(set_dir)
    _denetim_sonucu_yaz(set_dir, _gecerli_denetim_sonucu())

    assert kapi.kapi_k4(set_dir, p) == []

    r = _cli(KAPI_PY, "K4", "--profil", str(yol), "--set", str(set_dir))
    assert r.returncode == 0
    assert "TAMAM:" in r.stdout


def test_k4_asama1_hayir_ile_gecti_celiskisi_ret(tmp_path: Path):
    _, p = _profil_hazirla(tmp_path / "proje")
    set_dir = tmp_path / "set"
    _kucuk_set_uret(set_dir)
    _denetim_sonucu_yaz(
        set_dir,
        _gecerli_denetim_sonucu(
            karar="GECTI",
            asama1=[
                {"madde": "ISO/IEC 27001:2022 madde 5.2", "sonuc": "E", "not": "Var"},
                {"madde": "ISO/IEC 27001:2022 madde 6.1.3", "sonuc": "H", "not": "Eksik"},
            ],
        ),
    )

    ret = kapi.kapi_k4(set_dir, p)
    assert any("aşama 1 karşılanmamış madde var" in r for r in ret)


def test_k4_yuksek_bulgu_kalir_orta_bulgu_danismana_kalir(tmp_path: Path):
    yol, p = _profil_hazirla(tmp_path / "proje")
    set_dir = tmp_path / "set"
    _kucuk_set_uret(set_dir)
    orta = {"no": "B-02", "onem": "orta", "konu": "YS-FR-05 iki satırda sahip rolü eksik"}

    _denetim_sonucu_yaz(set_dir, _gecerli_denetim_sonucu(bulgular=[orta]))
    assert kapi.kapi_k4(set_dir, p) == []
    r = _cli(KAPI_PY, "K4", "--profil", str(yol), "--set", str(set_dir))
    assert r.returncode == 0 and "danışman kararı" in r.stdout and "B-02" in r.stdout

    _denetim_sonucu_yaz(set_dir, _gecerli_denetim_sonucu(bulgular=[orta, {**orta, "no": "B-01", "onem": "yuksek"}]))
    ret = kapi.kapi_k4(set_dir, p)
    assert len(ret) == 1 and "B-01" in ret[0] and "yüksek" in ret[0]

    _denetim_sonucu_yaz(set_dir, _gecerli_denetim_sonucu(bulgular=[{**orta, "onem": "kritik"}, {"no": "B-03", "onem": "orta"}, "x"]))
    assert len(kapi.kapi_k4(set_dir, p)) == 3


def test_k4_asama2_hayir_bulgu_listesi_ister(tmp_path: Path):
    _, p = _profil_hazirla(tmp_path / "proje")
    set_dir = tmp_path / "set"
    _kucuk_set_uret(set_dir)
    a2 = [{"madde": "İç tutarlılık", "sonuc": "H", "not": "Rol eksik"}]
    _denetim_sonucu_yaz(set_dir, _gecerli_denetim_sonucu(asama2=a2))
    assert any("bulgular" in r for r in kapi.kapi_k4(set_dir, p))
    _denetim_sonucu_yaz(set_dir, _gecerli_denetim_sonucu(asama2=a2, bulgular=[{"no": "B-01", "onem": "orta", "konu": "Rol eksik"}]))
    assert kapi.kapi_k4(set_dir, p) == []


def test_k4_karar_kaldi_ve_bozuk_bicim_ret(tmp_path: Path):
    _, p = _profil_hazirla(tmp_path / "proje")
    set_dir = tmp_path / "set"
    _kucuk_set_uret(set_dir)

    _denetim_sonucu_yaz(set_dir, _gecerli_denetim_sonucu(karar="KALDI"))
    ret_kaldi = kapi.kapi_k4(set_dir, p)
    assert any("KALDI" in r for r in ret_kaldi)

    _denetim_sonucu_yaz(
        set_dir,
        {
            "karar": "BELIRSIZ",
            "denetci": "yazar",
            "asama1": "liste-degil",
            "asama2": None,
            "sert_ret": "yok",
            "tarih": "",
        },
    )
    ret_bicim = kapi.kapi_k4(set_dir, p)
    metin = "\n".join(ret_bicim)
    for beklenen in ("karar", "denetci", "asama1", "asama2", "sert_ret", "tarih"):
        assert beklenen in metin

    hedef = set_dir / "_denetim" / "DENETIM_SONUCU.json"
    hedef.write_text("{bozuk json", encoding="utf-8")
    ret_bozuk = kapi.kapi_k4(set_dir, p)
    assert any("okunamadı" in r for r in ret_bozuk)


def test_k4_tarama_bloker_varsa_ret(tmp_path: Path):
    yol, p = _profil_hazirla(tmp_path / "proje")
    set_dir = tmp_path / "set"
    _kucuk_set_uret(set_dir, bloker_metin="Genel Müdür politikayı düzenli olarak gözden geçirir.")
    _denetim_sonucu_yaz(set_dir, _gecerli_denetim_sonucu())

    ret = kapi.kapi_k4(set_dir, p)
    assert any("tarama bloker" in r and "4 Olculemez ifade" in r for r in ret)

    r = _cli(KAPI_PY, "K4", "--profil", str(yol), "--set", str(set_dir))
    assert r.returncode == 2
    assert "RET:" in r.stderr


# --------------------------------------------------------- CLI hata testleri


def test_kapi_cli_kullanim_ve_profil_hatalari(tmp_path: Path):
    r_k1 = _cli(KAPI_PY, "K1")
    assert r_k1.returncode == 1
    assert "HATA:" in r_k1.stderr
    assert "Traceback" not in r_k1.stderr

    r_k3 = _cli(KAPI_PY, "K3")
    assert r_k3.returncode == 1
    assert "HATA:" in r_k3.stderr

    yol, _ = _profil_hazirla(tmp_path / "proje")
    r_k4 = _cli(KAPI_PY, "K4", "--profil", str(yol))
    assert r_k4.returncode == 1
    assert "HATA:" in r_k4.stderr

    # K3'te --profil verilse bile kabul edilmeli
    r_k3_profilli = _cli(KAPI_PY, "K3", "--profil", str(yol), "--kaynak", str(FIKSTUR_KAYNAK))
    assert r_k3_profilli.returncode == 0

    bozuk = tmp_path / "bozuk.json"
    bozuk.write_text("{gecersiz", encoding="utf-8")
    r_bozuk = _cli(KAPI_PY, "K1", "--profil", str(bozuk))
    assert r_bozuk.returncode == 2
    assert "RET:" in r_bozuk.stderr
    assert "Traceback" not in r_bozuk.stderr


# ---------------------------------------------------- Denetim paketi testleri


def test_denetim_paketi_dosya_listesi_icerir(tmp_path: Path):
    proje_dir = tmp_path / "Şafak_Müşteri_Örneği"
    kapsam_metni = "KuzeyBulut bulut yazılım geliştirme ve barındırma hizmetleri."

    def duzenle(p: dict) -> None:
        p["firma"]["calisan_sayisi"] = 35  # kobi
        p["kapsam"]["metin"] = kapsam_metni
        p["kapsam"]["onay_tarihi"] = "2026-12-05"

    profil_yol, _ = _profil_hazirla(proje_dir, duzenle)
    set_dir = proje_dir / "01_BGYS_Seti"
    pl_rel, pr_rel = _kucuk_set_uret(
        set_dir,
        bloker_metin="Genel Müdür politikayı düzenli olarak titizlikle [DOLDURULACAK] gözden geçirir.",
        alt_klasor_pl="01_Politikalar",
    )
    # _to_delete altindaki dosya listeye girmemeli
    silinecek = set_dir / "_to_delete" / "eski.docx"
    silinecek.parent.mkdir(parents=True, exist_ok=True)
    silinecek.write_text("eski", encoding="utf-8")

    r = _cli(DENETIM_PAKETI_PY, "hazirla", str(set_dir), "--profil", str(profil_yol))
    assert r.returncode == 0
    assert "Traceback" not in r.stderr

    hedef = set_dir / "_denetim" / "DENETIM_ISTEGI.md"
    assert hedef.is_file()
    metin = hedef.read_text(encoding="utf-8")

    # Denetci rolu ve iki asama + denetci-rehberi atfi
    assert "references/denetci-rehberi.md" in metin
    assert "Aşama 1" in metin
    assert "Aşama 2" in metin

    # Profil ozeti: unvan, olcek, kapsam metni, standartlar
    assert "KuzeyBulut Yazılım Teknolojileri A.Ş." in metin
    assert "kobi" in metin
    assert kapsam_metni in metin
    assert "iso-27001" in metin

    # Set dosya listesi (goreli yollar); _denetim ve _to_delete haric
    assert pl_rel in metin
    assert pr_rel in metin
    assert "eski.docx" not in metin
    assert "DENETIM_ISTEGI.md" not in metin

    # Tarama ozeti (bloker/uyari sayilari, bloker satirlari, uyari ve bosluk)
    assert "Bloker:" in metin
    assert "Uyarı:" in metin
    assert "4 Olculemez ifade" in metin
    assert "3 Yasakli klishe" in metin
    assert "DOLDURULACAK" in metin

    # Beklenen cikti bicimi ve ornegin kendi kurallariyla tutarliligi
    assert "_denetim/DENETIM_SONUCU.json" in metin
    assert '"karar"' in metin
    assert '"sert_ret"' in metin
    ornek_yol = tmp_path / "ornek_sonuc.json"
    ornek_yol.write_text(
        json.dumps(denetim_paketi._SONUC_ORNEGI, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    assert kapi.denetim_sonucu_dogrula(ornek_yol) == []


def test_denetim_paketi_hata_durumlari_traceback_yok(tmp_path: Path):
    profil_yol, _ = _profil_hazirla(tmp_path / "proje")

    r_set_yok = _cli(
        DENETIM_PAKETI_PY, "hazirla", str(tmp_path / "olmayan_set"), "--profil", str(profil_yol)
    )
    assert r_set_yok.returncode == 2
    assert "HATA:" in r_set_yok.stderr
    assert "Traceback" not in r_set_yok.stderr

    set_dir = tmp_path / "set"
    set_dir.mkdir()
    r_profil_yok = _cli(
        DENETIM_PAKETI_PY, "hazirla", str(set_dir), "--profil", str(tmp_path / "yok.json")
    )
    assert r_profil_yok.returncode == 2
    assert "HATA:" in r_profil_yok.stderr
    assert "Traceback" not in r_profil_yok.stderr

    r_kullanim = _cli(DENETIM_PAKETI_PY, "hazirla", str(set_dir))
    assert r_kullanim.returncode == 1
    assert "HATA:" in r_kullanim.stderr
    assert "Traceback" not in r_kullanim.stderr


# ===================================================== Duzeltme turu 1 testleri


def test_k2_gecersiz_profil_ret(tmp_path: Path):
    def duzenle(p: dict) -> None:
        p["kapsam"]["metin"] = "KuzeyBulut bulut yazılım hizmetleri."
        p["kapsam"]["onay_tarihi"] = "2026-12-05"
        p["onaylar"]["plan"] = "2026-12-05"
        p["dokumanlar"] = [
            {"kod": "YS-BG-PL-01", "ad": "Bilgi Güvenliği Politikası", "tur": "PL", "rev": "00", "durum": "planlandi"}
        ]
        p["firma"]["calisan_sayisi"] = "çok"

    _, p = _profil_hazirla(tmp_path, duzenle)
    ret = kapi.kapi_k2(p)
    assert any("profil geçersiz" in r and "calisan_sayisi" in r for r in ret)


def test_k4_gecersiz_ve_dict_olmayan_profil_ret(tmp_path: Path, monkeypatch, capsys):
    yol, p = _profil_hazirla(tmp_path / "proje")
    set_dir = tmp_path / "set"
    _kucuk_set_uret(set_dir)
    _denetim_sonucu_yaz(set_dir, _gecerli_denetim_sonucu())

    ret_tip = kapi.kapi_k4(set_dir, "dict-degil")  # type: ignore[arg-type]
    assert any("profil: nesne (dict) olmalı" in r for r in ret_tip)

    ret_bos = kapi.kapi_k4(set_dir, {})
    assert any("profil geçersiz" in r for r in ret_bos)

    def patlat(_profil):
        raise RuntimeError("sozluk hatasi")

    monkeypatch.setattr(kapi.tutarlilik_tarama, "profilden_sozluk", patlat)
    ret_hata = kapi.kapi_k4(set_dir, p)
    assert any("tutarlılık taraması çalıştırılamadı: sozluk hatasi" in r for r in ret_hata)

    # Beklenmeyen calisma hatasinda CLI cikisi 2 olmali (kullanim hatasi 1 degil)
    monkeypatch.setattr(
        kapi, "kapi_k1", lambda *_a, **_kw: (_ for _ in ()).throw(RuntimeError("beklenmeyen"))
    )
    kod = kapi.main(["K1", "--profil", str(yol)])
    err = capsys.readouterr().err
    assert kod == 2
    assert "HATA:" in err
    assert "Traceback" not in err


def test_k4_bos_gecti_ve_eksik_ustveri_ret(tmp_path: Path):
    _, p = _profil_hazirla(tmp_path / "proje")
    set_dir = tmp_path / "set"
    _kucuk_set_uret(set_dir)

    _denetim_sonucu_yaz(
        set_dir,
        {"karar": "GECTI", "asama1": [], "asama2": [], "sert_ret": []},
    )
    ret = kapi.kapi_k4(set_dir, p)
    metin = "\n".join(ret)
    assert "denetci" in metin
    assert "tarih" in metin
    assert "asama1 en az 1" in metin
    assert "asama2 en az 1" in metin

    for gecersiz_tarih in ("05.12.2026", "2026-02-29", "2026-13-01", ""):
        _denetim_sonucu_yaz(set_dir, _gecerli_denetim_sonucu(tarih=gecersiz_tarih))
        ret_t = kapi.kapi_k4(set_dir, p)
        assert any("tarih" in r for r in ret_t), f"Gecersiz tarih reddedilmedi: {gecersiz_tarih!r}"


def test_k4_asama1_ve_asama2_oge_alanlari_dogrulanir(tmp_path: Path):
    _, p = _profil_hazirla(tmp_path / "proje")
    set_dir = tmp_path / "set"
    _kucuk_set_uret(set_dir)

    _denetim_sonucu_yaz(
        set_dir,
        _gecerli_denetim_sonucu(
            asama1=[
                {"madde": None, "sonuc": "H", "not": 123},
                {"madde": "   ", "sonuc": "X"},
            ],
            asama2=[
                {"madde": "", "not": ["liste"]},
            ],
        ),
    )
    ret = kapi.kapi_k4(set_dir, p)
    metin = "\n".join(ret)
    assert "asama1[0].madde" in metin
    assert "asama1[0].not" in metin
    assert "asama1[1].madde" in metin
    assert "asama1[1].sonuc" in metin
    assert "asama2[0].madde" in metin
    assert "asama2[0].sonuc" in metin
    assert "asama2[0].not" in metin
    assert "#0" in metin
    assert "None" not in [r.split("var:")[-1] for r in ret if "karşılanmamış madde var" in r][0]

    # not alani istege bagli; dolu madde + gecerli sonuc ile gecmeli
    _denetim_sonucu_yaz(
        set_dir,
        _gecerli_denetim_sonucu(
            asama1=[{"madde": "Madde 5.2", "sonuc": "E"}],
            asama2=[{"madde": "Firmaya özgülük", "sonuc": "E"}],
        ),
    )
    assert kapi.kapi_k4(set_dir, p) == []


def test_cli_ret_satir_sayisi_ve_ozet_oneki(tmp_path: Path):
    def duzenle(p: dict) -> None:
        p["kapsam"]["onay_tarihi"] = None
        p["onaylar"]["plan"] = "2026-12-05"
        p["dokumanlar"] = []

    yol, p = _profil_hazirla(tmp_path, duzenle)
    beklenen_n = len(kapi.kapi_k2(p))
    assert beklenen_n == 3

    r = _cli(KAPI_PY, "K2", "--profil", str(yol))
    assert r.returncode == 2
    satirlar = r.stderr.splitlines()
    ret_satirlari = [s for s in satirlar if s.startswith("RET:")]
    ozet_satirlari = [s for s in satirlar if s.startswith("OZET:")]
    assert len(ret_satirlari) == beklenen_n
    assert len(ozet_satirlari) == 1


def test_denetim_paketi_eski_sonucu_arsivler(tmp_path: Path):
    profil_yol, p = _profil_hazirla(tmp_path / "proje")
    set_dir = tmp_path / "set"
    _kucuk_set_uret(set_dir)
    eski_veri = _gecerli_denetim_sonucu(tarih="2026-12-01")
    sonuc_yolu = _denetim_sonucu_yaz(set_dir, eski_veri)

    assert kapi.kapi_k4(set_dir, p) == []

    denetim_paketi.hazirla(set_dir, profil_yol)
    assert not sonuc_yolu.exists()
    arsivler = sorted((set_dir / "_denetim").glob("DENETIM_SONUCU.eski-*.json"))
    assert len(arsivler) == 1
    assert json.loads(arsivler[0].read_text(encoding="utf-8")) == eski_veri
    assert any("DENETIM_SONUCU.json" in r for r in kapi.kapi_k4(set_dir, p))

    # Ayni saniye icinde ikinci hazirla cagrisi mevcut arsivi ezmemeli
    _denetim_sonucu_yaz(set_dir, _gecerli_denetim_sonucu(tarih="2026-12-02"))
    denetim_paketi.hazirla(set_dir, profil_yol)
    arsivler2 = sorted((set_dir / "_denetim").glob("DENETIM_SONUCU.eski-*.json"))
    assert len(arsivler2) == 2


def test_k2_bos_kapsam_metni_ve_gecersiz_tarih_ret(tmp_path: Path):
    def duzenle_bos_kapsam(p: dict) -> None:
        p["kapsam"]["metin"] = "   "
        p["kapsam"]["onay_tarihi"] = "2026-12-05"
        p["onaylar"]["plan"] = "2026-12-05"
        p["dokumanlar"] = [
            {"kod": "YS-BG-PL-01", "ad": "Bilgi Güvenliği Politikası", "tur": "PL", "rev": "00", "durum": "planlandi"}
        ]

    _, p_bos = _profil_hazirla(tmp_path / "bos_kapsam", duzenle_bos_kapsam)
    ret_bos = kapi.kapi_k2(p_bos)
    assert any("kapsam.metin" in r for r in ret_bos)

    def duzenle_gecersiz_tarih(p: dict) -> None:
        p["kapsam"]["metin"] = "KuzeyBulut bulut yazılım geliştirme ve işletim hizmetleri."
        p["kapsam"]["onay_tarihi"] = "05.12.2026"
        p["onaylar"]["plan"] = "2026-02-29"
        p["dokumanlar"] = [
            {"kod": "YS-BG-PL-01", "ad": "Bilgi Güvenliği Politikası", "tur": "PL", "rev": "00", "durum": "planlandi"}
        ]

    _, p_tarih = _profil_hazirla(tmp_path / "gecersiz_tarih", duzenle_gecersiz_tarih)
    ret_tarih = kapi.kapi_k2(p_tarih)
    assert any("kapsam.onay_tarihi" in r and "YYYY-AA-GG" in r for r in ret_tarih)
    assert any("onaylar.plan" in r and "YYYY-AA-GG" in r for r in ret_tarih)


def test_denetim_paketi_rehberle_hizali_ikili_rubrik_ve_sert_ret(tmp_path: Path):
    profil_yol, _ = _profil_hazirla(
        tmp_path / "proje",
        lambda p: p["kapsam"].update({"metin": "KuzeyBulut bulut hizmetleri.", "onay_tarihi": "2026-12-05"}),
    )
    set_dir = tmp_path / "set"
    _kucuk_set_uret(set_dir)

    istek_yol = Path(denetim_paketi.hazirla(set_dir, profil_yol))
    metin = istek_yol.read_text(encoding="utf-8")

    # Likert / puanlama yok; ornek JSON'da puan alani yok
    assert "Likert puanlama (1–5) kullanılmaz" in metin
    assert '"puan"' not in metin
    assert all("puan" not in oge for oge in denetim_paketi._SONUC_ORNEGI["asama2"])

    # Alti ikili boyutun tamami hem metinde hem ornekte
    alti_boyut = (
        "Madde izlenebilirliği",
        "Firma özgüllüğü",
        "İç tutarlılık",
        "Ölçülebilirlik ve terim",
        "Uygulanabilirlik ve ölçek",
        "Dürüstlük",
    )
    ornek_boyutlar = [oge["madde"] for oge in denetim_paketi._SONUC_ORNEGI["asama2"]]
    assert ornek_boyutlar == list(alti_boyut)
    for boyut in alti_boyut:
        assert boyut in metin

    # Yedi sert ret maddesi ve aciklamali [DOLDURULACAK] muafiyeti
    for ifade in (
        "Sahte kayıt",
        "Kapsam uyuşmazlığı",
        "Madde 4–10 hariç tutma",
        "Kırık çapraz referans",
        "Kapatılmamış teyitsiz OSINT",
        "Eski standart sürümü",
        "Çözümlenmemiş şablon yer tutucusu",
        "müşteri boşlukları sert ret değildir",
    ):
        assert ifade in metin


# ---------------------------------------------------------------- on bilgi denetimi

KAYIT_UYARISI = "ön bilgi kaydı yok; soru denetimi yapılmadı"
GOREV_CEVABI = json.dumps([{"Görev": "İç denetim", "Unvan": "Kalite Müdürü"}], ensure_ascii=False)


def _on_bilgi_kaydi(proje: Path, acik: tuple[str, ...] = (), onay: str | None = "2027-01-01") -> None:
    """'acik' disindaki butun sorulari cevaplanmis kayit."""
    cevaplar = {s["no"]: {"durum": "cevap", "deger": "x", "kaynak": "form", "tarih": "2027-01-01"}
                for s in soru_bankasi.yukle() if s["no"] not in acik}
    on_bilgi.yaz_kayit(proje, {"sema_surum": "1", "cevaplar": cevaplar, "surec_listesi_onayi": onay})


def _gecer_proje(proje: Path) -> tuple[Path, dict]:
    """K1 ve K2'den gecen proje; planda YS-PR-07 var, ayni soruyu bekleyen YS-FR-01 yok."""
    def duzenle(p: dict) -> None:
        p["kurumsal_kimlik"]["logo_yok_onayi"] = True
        p["osint"]["durum"] = "atlandi"
        p["kapsam"].update({"metin": "KuzeyBulut bulut yazılım hizmetleri.", "onay_tarihi": "2026-12-05"})
        p["onaylar"]["plan"] = "2026-12-05"
        p["dokumanlar"] = [{"kod": kod, "ad": ad, "tur": "PR", "rev": "00", "durum": "planlandi"}
                           for kod, ad in (("YS.PR.07", "İç Tetkik"), ("YS-BG-PR-03", "Olay Yönetimi"))]

    return _profil_hazirla(proje, duzenle)


def _kaynak_klasoru(proje: Path) -> Path:
    """Iki gecerli kaynak belge; YS-PR-07 S-019 cevabini bekler."""
    kaynak = proje / "kaynak"
    kaynak.mkdir()
    for kod, ad, ilgili in (("YS-BG-PR-03", None, "YS-PR-07"), ("YS-PR-07", "İç Tetkik", "YS-BG-PR-03")):
        sozlesme = json.loads((FIKSTUR_KAYNAK / "YS-BG-PR-03.json").read_text(encoding="utf-8-sig"))
        sozlesme["kimlik"]["kod"] = kod
        sozlesme["kimlik"]["ad"] = ad or sozlesme["kimlik"]["ad"]
        sozlesme["ilgili_dokumanlar"] = [ilgili]
        (kaynak / f"{kod}.json").write_text(json.dumps(sozlesme, ensure_ascii=False), encoding="utf-8")
        shutil.copy(FIKSTUR_KAYNAK / "YS-BG-PR-03.md", kaynak / f"{kod}.md")
    return kaynak


def test_on_bilgi_kaydi_yoksa_kapi_sonuclari_ayni_yalniz_uyari(tmp_path: Path):
    yol, p = _gecer_proje(tmp_path)
    kaynak = _kaynak_klasoru(tmp_path)
    assert kapi.kapi_k1(p, tmp_path) == []
    assert kapi.kapi_k2(p, tmp_path) == []
    assert kapi.kapi_k3(kaynak, p) == []
    for ad in ("K1", "K2"):
        assert KAYIT_UYARISI in kapi.kapi_uyarilari(ad, p, tmp_path)
        assert KAYIT_UYARISI not in kapi.kapi_uyarilari(ad, p)      # proje koku yoksa denetim de uyari da yok
    for ad in ("K3", "K4"):
        assert KAYIT_UYARISI not in kapi.kapi_uyarilari(ad, p, tmp_path)
    r = _cli(KAPI_PY, "K1", "--profil", str(yol))
    assert r.returncode == 0 and f"UYARI: {KAYIT_UYARISI}" in r.stderr


def test_k1_k2_temel_soru_acikken_ret(tmp_path: Path):
    yol, p = _gecer_proje(tmp_path)
    _on_bilgi_kaydi(tmp_path, acik=("S-001",), onay=None)
    soru = next(s["soru"] for s in soru_bankasi.yukle() if s["no"] == "S-001")

    k1 = kapi.kapi_k1(p, tmp_path)
    assert len(k1) == 1 and "S-001" in k1[0] and soru in k1[0]            # surec onayi K1'i durdurmaz
    k2 = kapi.kapi_k2(p, tmp_path)
    assert len(k2) == 2 and "S-001" in k2[0] and "SUREC-ONAYI" in k2[1]
    assert KAYIT_UYARISI not in kapi.kapi_uyarilari("K1", p, tmp_path)

    r = _cli(KAPI_PY, "K1", "--profil", str(yol))
    assert r.returncode == 2 and "S-001" in r.stderr

    _on_bilgi_kaydi(tmp_path)
    assert kapi.kapi_k1(p, tmp_path) == [] and kapi.kapi_k2(p, tmp_path) == []


def test_k2_dokuman_eksiginde_gecer_ve_bekleyeni_bildirir(tmp_path: Path):
    _, p = _gecer_proje(tmp_path)
    _on_bilgi_kaydi(tmp_path, acik=("S-019",))
    assert {"YS-PR-07", "YS-FR-01"} <= set(on_bilgi.bekleyen_dokumanlar(tmp_path))

    assert kapi.kapi_k2(p, tmp_path) == []
    bekleyen = [u for u in kapi.kapi_uyarilari("K2", p, tmp_path) if "bekliyor" in u]
    assert len(bekleyen) == 1 and "YS-PR-07" in bekleyen[0] and "S-019" in bekleyen[0]   # planda olmayan yazilmaz


def test_k3_yalniz_kaynagi_yazilmis_bekleyen_dokumanda_ret(tmp_path: Path):
    _, p = _gecer_proje(tmp_path)
    kaynak = _kaynak_klasoru(tmp_path)
    _on_bilgi_kaydi(tmp_path, acik=("S-019",))

    ret = kapi.kapi_k3(kaynak, p)
    assert len(ret) == 1 and "YS-PR-07" in ret[0] and "S-019" in ret[0]
    assert kapi.kapi_k3(kaynak) == ret                                   # profil verilmese de denetlenir

    on_bilgi.cevapla(tmp_path, "S-019", GOREV_CEVABI)
    assert kapi.kapi_k3(kaynak, p) == []

    _on_bilgi_kaydi(tmp_path, acik=("S-019",))
    on_bilgi.cevapla(tmp_path, "S-019", durum="yok")                     # "Bizde yok" bekletmez
    assert kapi.kapi_k3(kaynak, p) == []


@pytest.mark.parametrize("icerik", ["{bozuk", '{"cevaplar": []}'])
def test_bozuk_on_bilgi_kapiyi_cokertmez(tmp_path: Path, icerik: str):
    yol, p = _gecer_proje(tmp_path)
    kaynak = _kaynak_klasoru(tmp_path)
    (tmp_path / "00_HAFIZA" / "on_bilgi.json").write_text(icerik, encoding="utf-8")

    for ret in (kapi.kapi_k1(p, tmp_path), kapi.kapi_k2(p, tmp_path), kapi.kapi_k3(kaynak, p)):
        assert len(ret) == 1 and "ön bilgi kaydı okunamadı" in ret[0]
    r = _cli(KAPI_PY, "K2", "--profil", str(yol))
    assert r.returncode == 2 and "okunamadı" in r.stderr and "Traceback" not in r.stderr
