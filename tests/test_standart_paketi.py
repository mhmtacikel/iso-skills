#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""standart_paketi.py, motor tablo genislemeleri ve senkron/paketleme testleri."""
from __future__ import annotations

import copy
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Any

import pytest

from conftest import KOK

ORTAK = KOK / "_ortak"
FIKSTUR_TASLAK = Path(__file__).parent / "fikstur" / "taslak"

YERLESIK_KISALTMA = {
    "BG": "iso-27001",
    "KV": "iso-27701",
    "KY": "iso-9001",
    "ÇY": "iso-14001",
    "İG": "iso-45001",
    "İS": "iso-22301",
    "HY": "iso-20000-1",
    "YZ": "iso-42001",
    "MM": "iso-10002",
}
YERLESIK_SISTEM = {
    "BG": "BGYS",
    "KV": "KVYS",
    "KY": "KYS",
    "ÇY": "ÇYS",
    "İG": "İSGYS",
    "İS": "İSYS",
    "HY": "HYYS",
    "YZ": "YZYS",
    "MM": "MMYS",
}


def kurgusal_paket(
    kod: str = "iso-99999",
    kisaltma: str = "XQ",
    sistem: str = "XQYS",
    soru_no: str = "S-901",
    yan: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Testte kullanilan kurgusal 4-10 maddeli standart paketi."""
    return {
        "sema_surum": "1",
        "kod": kod,
        "ad": f"ISO {kod.removeprefix('iso-')}",
        "kisaltma": kisaltma,
        "sistem": sistem,
        "sistem_adi": f"Örnek Test Yönetim Sistemi ({sistem})",
        "maddeler": {
            "varsayilan": "2026",
            "surumler": {
                "2026": [
                    {"no": "4.1", "ad": "Kuruluş ve bağlamı", "ad_en": "Organization and its context",
                     "dokuman": ["YS-LS-01", "YS-PR-01"], "kanit": "Bağlam analizi", "kanit_en": "Context analysis"},
                    {"no": "5.1", "ad": "Liderlik ve taahhüt", "ad_en": "Leadership and commitment",
                     "dokuman": ["YS-FR-03"], "kanit": "Üst yönetim kararı", "kanit_en": "Top management decision"},
                    {"no": "6.1", "ad": "Risk ve fırsatlar: genel", "ad_en": "Risks and opportunities: general",
                     "dokuman": ["YS-PR-01", f"YS-{kisaltma}-PR-01"], "kanit": "Risk değerlendirmesi", "kanit_en": "Risk assessment"},
                    {"no": "6.3", "ad": "Örnek planlama gözden geçirmesi", "ad_en": "Sample planning review",
                     "dokuman": [f"YS-{kisaltma}-PR-01"], "kanit": "Gözden geçirme kaydı", "kanit_en": "Review record"},
                    {"no": "7.2", "ad": "Yetkinlik", "ad_en": "Competence",
                     "dokuman": ["YS-PR-03", "YS-FR-01"], "kanit": "Yetkinlik matrisi", "kanit_en": "Competence matrix"},
                    {"no": "7.5", "ad": "Dokümante bilgi", "ad_en": "Documented information",
                     "dokuman": ["YS-PR-05", "YS-FR-05"], "kanit": "Doküman listesi", "kanit_en": "Document register"},
                    {"no": "8.1", "ad": "Operasyonel planlama ve kontrol", "ad_en": "Operational planning and control",
                     "dokuman": [f"YS-{kisaltma}-PR-01"], "kanit": "İşletim kaydı", "kanit_en": "Operation record"},
                    {"no": "8.2", "ad": "Örnek tasarım şartları", "ad_en": "Sample design requirements",
                     "dokuman": [f"YS-{kisaltma}-PR-01"], "kanit": "Tasarım doğrulama kaydı", "kanit_en": "Design verification record"},
                    {"no": "9.2", "ad": "İç tetkik", "ad_en": "Internal audit",
                     "dokuman": ["YS-PR-07", "YS-FR-02"], "kanit": "Tetkik raporu", "kanit_en": "Audit report"},
                    {"no": "9.3", "ad": "Yönetimin gözden geçirmesi", "ad_en": "Management review",
                     "dokuman": ["YS-PR-08", "YS-FR-03"], "kanit": "YGG tutanağı", "kanit_en": "Management review minutes"},
                    {"no": "10.2", "ad": "Uygunsuzluk ve düzeltici faaliyet", "ad_en": "Nonconformity and corrective action",
                     "dokuman": ["YS-PR-09", "YS-FR-04"], "kanit": "DÖF kaydı", "kanit_en": "CAPA record"},
                ]
            },
        },
        "sorular": [
            {
                "no": soru_no,
                "std": [kod],
                "asama": "baslangic",
                "alan": "operasyon",
                "soru": "Örnek test ölçüm noktalarınız hangileridir?",
                "neden": "İzleme planı ve prosedür kapsamı bu noktalara göre kurulur.",
                "ornek": "Ana hat sayacı ve kazan dairesi ölçüm noktası.",
                "tur": "metin",
                "secenekler": [],
                "sutunlar": [],
                "belge": "",
                "kosul": None,
                "profil": "",
                "dokumanlar": [f"YS-{kisaltma}-PR-01"],
                "maddeler": [f"{kod}:8.1", f"{kod}:8.2"],
                "onem": "dokuman",
            }
        ],
        "ortak_sorular": {
            "S-022": [f"{kod}:6.3"],
        },
        "risk": {
            "yontem_belgesi": f"YS-{kisaltma}-PR-01",
            "etki_sutunlari": {
                "Örnek Etki": [
                    "Kritik düzeyde kalıcı performans kaybı",
                    "Yüksek sapma ve yasal bildirim gereği",
                    "Orta düzey sapma ve ek maliyet",
                    "Kısa süreli sınırlı sapma",
                    "Performans etkilenmez",
                ]
            },
        },
        "el_kitabi": {
            "petekler": {"8.2": ["Örnek tasarım", "Sample design"]},
            "yan": yan,
        },
        "surdurme": {
            "sozcukler": ["örnek test"],
            "esleme": {
                "dof": {
                    "kod": "YS-FR-04",
                    "sayfa": "DÖF Takip",
                    "sutunlar": {"no": "DÖF No", "durum": "Durum"},
                },
                "tetkik_programi": {
                    "kod": f"YS-{kisaltma}-PN-05",
                    "sayfa": "Tetkik Programı",
                    "sutunlar": {"no": "Tetkik No", "surec": "Tetkik Edilen Süreç / Birim"},
                },
                "tetkik_programi_notu": "",
            },
        },
        "egitim_birlesir": True,
        "tetkik_programi": f"YS-{kisaltma}-PN-05",
        "taslak_ekleri": [
            {
                "dosya": "YS-PR-03",
                "yol": "ekler",
                "oge": {
                    "yer": "yetkinlik",
                    "standartlar": [kod],
                    "metin": "Örnek ölçüm yapan personel yıllık doğrulama eğitimi alır.",
                },
            },
            {
                "dosya": "YS-PR-08",
                "yol": "tablolar.girdiler.satirlar",
                "oge": {
                    "standartlar": [kod],
                    "satir": ["Örnek performans sonuçları", "Ölçüm sapmaları ve iyileştirme kayıtları"],
                },
            },
            {
                "dosya": "ortak",
                "yol": "standart_maddeleri.YS-PR-03",
                "oge": {kod: ["7.2"]},
            },
        ],
        "tetkik_sorulari": {
            "Örnek planlama gözden geçirmesi": "Örnek gözden geçirme kaydı son 12 ayda kim tarafından güncellendi?",
            "Örnek tasarım şartları": "Yeni tasarım kararında örnek performans ölçütü nerede doğrulandı?",
        },
        "eski_surumler": [
            ["99999:2011", r"99999\s*:\s*2011"],
        ],
        "dil": {
            sistem: f"{kisaltma}MS",
        },
    }


def _motor_kopyala(hedef: Path, paketler: dict[str, Any] | None = None) -> Path:
    """_ortak/scripts ve _ortak/taslaklar'i gecici klasore kopyalar; yalniz verilen paketler bulunur."""
    ortak_dst = hedef / "_ortak"
    shutil.copytree(ORTAK / "scripts", ortak_dst / "scripts", ignore=shutil.ignore_patterns("standartlar", "__pycache__"))
    shutil.copytree(ORTAK / "taslaklar", ortak_dst / "taslaklar")
    if paketler:
        std_dir = ortak_dst / "scripts" / "standartlar"
        std_dir.mkdir(parents=True, exist_ok=True)
        for ad, icerik in paketler.items():
            yol = std_dir / ad
            if isinstance(icerik, str):
                yol.write_text(icerik, encoding="utf-8")
            else:
                yol.write_text(json.dumps(icerik, ensure_ascii=False, indent=2), encoding="utf-8")
    return ortak_dst / "scripts"


def _alt_surec(scripts_dir: Path, kod: str, ek_veri: dict[str, Any] | None = None) -> subprocess.CompletedProcess[str]:
    """Kopyalanmis motorla yalitilmis alt surec calistirir."""
    env = {
        **os.environ,
        "PYTHONPATH": str(scripts_dir),
        "PYTHONUTF8": "1",
        "PYTHONIOENCODING": "utf-8",
    }
    return subprocess.run(
        [sys.executable, "-c", kod],
        input=json.dumps(ek_veri, ensure_ascii=False) if ek_veri is not None else None,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        cwd=str(scripts_dir.parent.parent),
    )


def _json_calistir(scripts_dir: Path, kod: str, ek_veri: dict[str, Any] | None = None) -> Any:
    r = _alt_surec(scripts_dir, kod, ek_veri)
    assert r.returncode == 0, f"STDOUT:\n{r.stdout}\nSTDERR:\n{r.stderr}"
    return json.loads(r.stdout)


def _ret_bekle(tmp_path: Path, paketler: dict[str, Any], dosya_adi: str, alan_parcasi: str) -> None:
    scripts = _motor_kopyala(tmp_path, paketler)
    r = _alt_surec(
        scripts,
        "import standart_paketi\n"
        "try:\n"
        "    standart_paketi.paketler()\n"
        "except ValueError as e:\n"
        "    print(str(e))\n"
        "    raise SystemExit(0)\n"
        "raise SystemExit(99)\n",
    )
    assert r.returncode == 0, f"ValueError bekleniyordu. rc={r.returncode}\nstdout={r.stdout}\nstderr={r.stderr}"
    mesaj = r.stdout.strip()
    assert dosya_adi in mesaj, f"Dosya adi '{dosya_adi}' mesajda yok: {mesaj}"
    assert alan_parcasi in mesaj, f"Alan '{alan_parcasi}' mesajda yok: {mesaj}"


# ------------------------------------------------------------------ 1. Ret durumlari

def test_ret_bozuk_json(tmp_path: Path) -> None:
    _ret_bekle(tmp_path, {"iso-99999.json": "{bozuk json"}, "iso-99999.json", "json")


def test_ret_kok_dict_degil(tmp_path: Path) -> None:
    _ret_bekle(tmp_path, {"iso-99999.json": "[]"}, "iso-99999.json", "kök")


@pytest.mark.parametrize("silinecek", ["sistem_adi", "risk", "dil", "egitim_birlesir"])
def test_ret_eksik_alan(tmp_path: Path, silinecek: str) -> None:
    p = kurgusal_paket()
    del p[silinecek]
    _ret_bekle(tmp_path, {"iso-99999.json": p}, "iso-99999.json", silinecek)


def test_ret_taninmayan_ust_alan(tmp_path: Path) -> None:
    p = kurgusal_paket()
    p["fazla_alan"] = 1
    _ret_bekle(tmp_path, {"iso-99999.json": p}, "iso-99999.json", "fazla_alan")


@pytest.mark.parametrize("boz,alan", [
    (lambda p: p.__setitem__("sema_surum", "2"), "sema_surum"),
    (lambda p: p.__setitem__("egitim_birlesir", "evet"), "egitim_birlesir"),
    (lambda p: p["risk"]["etki_sutunlari"].__setitem__("Kısa", ["5", "4", "3", "2"]), "risk.etki_sutunlari"),
    (lambda p: p["el_kitabi"]["petekler"].__setitem__("8.2", ["Tek"]), "el_kitabi.petekler.8.2"),
    (lambda p: p["el_kitabi"].__setitem__("yan", {"ad": ["A", "B"], "yer": ["x", 1], "gorsel": ["A", "B"]}), "el_kitabi.yan.yer"),
    (lambda p: p.__setitem__("eski_surumler", [["99999:2011", "[bozuk"]]), "eski_surumler[0]"),
    (lambda p: p["surdurme"].__setitem__("sozcukler", "metin"), "surdurme.sozcukler"),
    (lambda p: p["maddeler"].__setitem__("varsayilan", "2099"), "maddeler.varsayilan"),
    (lambda p: p["dil"].__setitem__("XQYS", 123), "dil"),
])
def test_ret_yanlis_tur(tmp_path: Path, boz, alan: str) -> None:
    p = kurgusal_paket()
    boz(p)
    _ret_bekle(tmp_path, {"iso-99999.json": p}, "iso-99999.json", alan)


def test_ret_dosya_adi_kod_uyusmuyor(tmp_path: Path) -> None:
    p = kurgusal_paket(kod="iso-99999")
    _ret_bekle(tmp_path, {"iso-88888.json": p}, "iso-88888.json", "kod")


def test_ret_yerlesik_kod_cakismasi(tmp_path: Path) -> None:
    p = kurgusal_paket(kod="iso-9001", kisaltma="XQ")
    _ret_bekle(tmp_path, {"iso-9001.json": p}, "iso-9001.json", "kod")


def test_ret_yerlesik_kisaltma_cakismasi(tmp_path: Path) -> None:
    p = kurgusal_paket(kod="iso-99999", kisaltma="KY")
    _ret_bekle(tmp_path, {"iso-99999.json": p}, "iso-99999.json", "kisaltma")


def test_ret_yerlesik_soru_no_cakismasi(tmp_path: Path) -> None:
    p = kurgusal_paket(soru_no="S-001")
    _ret_bekle(tmp_path, {"iso-99999.json": p}, "iso-99999.json", "sorular[0].no")


def test_ret_iki_paket_kisaltma_cakismasi(tmp_path: Path) -> None:
    p1 = kurgusal_paket(kod="iso-99998", kisaltma="XQ", sistem="XAYS", soru_no="S-901")
    p2 = kurgusal_paket(kod="iso-99999", kisaltma="XQ", sistem="XBYS", soru_no="S-902")
    _ret_bekle(tmp_path, {"iso-99998.json": p1, "iso-99999.json": p2}, "iso-99999.json", "kisaltma")


def test_ret_iki_paket_soru_no_cakismasi(tmp_path: Path) -> None:
    p1 = kurgusal_paket(kod="iso-99998", kisaltma="XA", sistem="XAYS", soru_no="S-901")
    p2 = kurgusal_paket(kod="iso-99999", kisaltma="XQ", sistem="XQYS", soru_no="S-901")
    _ret_bekle(tmp_path, {"iso-99998.json": p1, "iso-99999.json": p2}, "iso-99999.json", "sorular[0].no")


def test_ret_olmayan_madde_atfi_sorular(tmp_path: Path) -> None:
    p = kurgusal_paket()
    p["sorular"][0]["maddeler"] = ["iso-99999:99.9"]
    _ret_bekle(tmp_path, {"iso-99999.json": p}, "iso-99999.json", "sorular[0].maddeler")


def test_ret_olmayan_madde_atfi_ortak_sorular(tmp_path: Path) -> None:
    p = kurgusal_paket()
    p["ortak_sorular"] = {"S-022": ["iso-99999:99.9"]}
    _ret_bekle(tmp_path, {"iso-99999.json": p}, "iso-99999.json", "ortak_sorular.S-022")


def test_ret_baska_standardin_belge_kodu_ortak_sorular(tmp_path: Path) -> None:
    p = kurgusal_paket()
    p["ortak_sorular"] = {"S-022": ["iso-99999:6.3", "YS-KY-LS-01"]}
    _ret_bekle(tmp_path, {"iso-99999.json": p}, "iso-99999.json", "ortak_sorular.S-022")


def test_ret_olmayan_yerlesik_ortak_soru(tmp_path: Path) -> None:
    p = kurgusal_paket()
    p["ortak_sorular"] = {"S-998": ["iso-99999:6.3"]}
    _ret_bekle(tmp_path, {"iso-99999.json": p}, "iso-99999.json", "ortak_sorular.S-998")


def test_ret_olmayan_madde_atfi_petekler(tmp_path: Path) -> None:
    p = kurgusal_paket()
    p["el_kitabi"]["petekler"] = {"8.9": ["Yok", "None"]}
    _ret_bekle(tmp_path, {"iso-99999.json": p}, "iso-99999.json", "el_kitabi.petekler.8.9")


# ------------------------------------------------------------------ 2. Paket yokken yerlesik tablolar ayni

def test_paket_yokken_tablolar_degismez(tmp_path: Path) -> None:
    scripts = _motor_kopyala(tmp_path)
    sonuc = _json_calistir(
        scripts,
        "import json, standart_paketi, hafiza, madde_matrisi, soru_bankasi, surec, "
        "ortak_formlar, ys_risk, ys_gorsel, tutarlilik_tarama, ys_dil, taslak\n"
        "print(json.dumps({\n"
        "  'paketler': standart_paketi.paketler(),\n"
        "  'tablo_ad': standart_paketi.tablo('ad'),\n"
        "  'standart_kisaltma': list(hafiza.STANDART_KISALTMA.items()),\n"
        "  'kisaltma_sistemi': list(hafiza.KISALTMA_SISTEMI.items()),\n"
        "  'gorsel_anahtarlari': list(hafiza.GORSEL_ANAHTARLARI),\n"
        "  'maddeler': list(madde_matrisi.madde_verisi().keys()),\n"
        "  'surec_ad': list(surec.STANDART_ADI.keys()),\n"
        "  'program_std': list(ortak_formlar._PROGRAM_STANDARDI.items()),\n"
        "  'risk_belge': list(ys_risk.YONTEM_BELGESI.keys()),\n"
        "  'risk_etki_bilinmeyen': ys_risk.etki_sutunlari('iso-99999', ['iso-99999']),\n"
        "  'bolum_anlami': list(ys_gorsel._BOLUM_ANLAMI.keys()),\n"
        "  'eski_surumler': [e for e, _ in tutarlilik_tarama.ESKI_SURUM_KALIPLARI],\n"
        "  'egitim': sorted(taslak._EGITIM_STANDARTLARI),\n"
        "  'sistem_adlari': list(taslak.ortak()['sistem_adlari'].keys()),\n"
        "  'tetkik_prog': taslak.ortak()['dokuman_baglari']['tetkik_programi'],\n"
        "  'soru_sayisi': len(soru_bankasi.yukle()),\n"
        "  'soru_dogrula': soru_bankasi.dogrula(soru_bankasi.yukle()),\n"
        "  'dil_bgys': ys_dil.deger('BGYS', 'en'),\n"
        "}, ensure_ascii=False))\n",
    )
    assert sonuc["paketler"] == []
    assert sonuc["tablo_ad"] == {}
    assert sonuc["standart_kisaltma"] == [[k, v] for k, v in YERLESIK_KISALTMA.items()]
    assert sonuc["kisaltma_sistemi"] == [[k, v] for k, v in YERLESIK_SISTEM.items()]
    assert sonuc["gorsel_anahtarlari"] == ["kapak", "4", "5", "6", "7", "8", "9", "10", "27001", "27701", "42001", "10002"]
    assert len(sonuc["maddeler"]) == 9
    assert set(sonuc["maddeler"]) == set(YERLESIK_KISALTMA.values())
    assert sonuc["surec_ad"] == [
        "iso-9001", "iso-14001", "iso-45001", "iso-22301", "iso-10002",
        "iso-27001", "iso-27701", "iso-42001", "iso-20000-1",
    ]
    assert dict(sonuc["program_std"]) == YERLESIK_KISALTMA
    assert sonuc["risk_belge"] == ["iso-27001", "iso-27701", "iso-42001", "iso-20000-1", "iso-22301"]
    assert sonuc["risk_etki_bilinmeyen"] == {}
    assert sonuc["bolum_anlami"] == ["4", "5", "6", "7", "8", "9", "10", "27001", "27701", "42001", "10002"]
    assert sonuc["eski_surumler"] == ["27001:2013", "OHSAS 18001", "9001:2008", "14001:2004", "10002:2014", "10001:2007"]
    assert sonuc["egitim"] == ["iso-10002", "iso-14001", "iso-45001", "iso-9001"]
    assert len(sonuc["sistem_adlari"]) == 9
    assert len(sonuc["tetkik_prog"]) == 10
    assert sonuc["soru_dogrula"] == []
    assert sonuc["dil_bgys"] == "ISMS"


# ------------------------------------------------------------------ 3. Paket varken 9001 projesi ayni

def test_paket_varken_9001_projesi_degismez(tmp_path: Path) -> None:
    profil = json.loads((FIKSTUR_TASLAK / "cinarli_profil.json").read_text(encoding="utf-8"))
    cevap = json.loads((FIKSTUR_TASLAK / "cinarli_cevap.json").read_text(encoding="utf-8"))
    profil["standartlar"] = [{"kod": "iso-9001", "surum": "2015", "durum": "planlandi"}]

    betik = (
        "import json, sys, soru_bankasi, madde_matrisi, taslak, ortak_formlar\n"
        "veri = json.loads(sys.stdin.read())\n"
        "profil, cevap = veri['profil'], veri['cevap']\n"
        "banka = soru_bankasi.yukle()\n"
        "baslangic = [(s['no'], s['soru']) for s in soru_bankasi.form_sorulari(banka, ['iso-9001'], 'baslangic')]\n"
        "birim = [(s['no'], s['soru']) for s in soru_bankasi.form_sorulari(banka, ['iso-9001'], 'birim')]\n"
        "matris = madde_matrisi.matris_kur(profil, [])\n"
        "hedefler, notlar = taslak.plan_coz(profil)\n"
        "belgeler = {k: taslak.belge_kur(profil, cevap, k, b) for k, b in hedefler.items()}\n"
        "ic_sorular = ortak_formlar.sorular(profil, cevap)\n"
        "print(json.dumps({\n"
        "  'baslangic': baslangic, 'birim': birim, 'matris': matris,\n"
        "  'hedefler': hedefler, 'notlar': notlar, 'belgeler': belgeler, 'ic_sorular': ic_sorular,\n"
        "}, ensure_ascii=False))\n"
    )
    scripts_yok = _motor_kopyala(tmp_path / "yok")
    scripts_var = _motor_kopyala(tmp_path / "var", {"iso-99999.json": kurgusal_paket()})

    girdi = {"profil": profil, "cevap": cevap}
    once = _json_calistir(scripts_yok, betik, girdi)
    sonra = _json_calistir(scripts_var, betik, girdi)
    assert sonra == once


# ------------------------------------------------------------------ 3b. Depodaki gercek paketler eski standartlari degistirmez

def test_gercek_paketler_yerlesik_standartlari_degistirmez(tmp_path: Path) -> None:
    gercek = {y.name: y.read_text(encoding="utf-8") for y in (ORTAK / "scripts" / "standartlar").glob("*.json")}
    assert gercek
    profil = json.loads((FIKSTUR_TASLAK / "cinarli_profil.json").read_text(encoding="utf-8"))
    cevap = json.loads((FIKSTUR_TASLAK / "cinarli_cevap.json").read_text(encoding="utf-8"))
    betik = (
        "import json, sys, hafiza, soru_bankasi, madde_matrisi, taslak, ys_risk, surdurme\n"
        "veri = json.loads(sys.stdin.read())\n"
        "banka, cikti = soru_bankasi.yukle(), {}\n"
        "for std in veri['standartlar']:\n"
        "    surum = madde_matrisi.madde_verisi()[std]['varsayilan']\n"
        "    profil = {**veri['profil'], 'standartlar': [{'kod': std, 'surum': surum, 'durum': 'planlandi'}]}\n"
        "    hedefler, notlar = taslak.plan_coz(profil)\n"
        "    cikti[std] = {\n"
        "        'sorular': [(s['no'], s['soru']) for a in ('baslangic', 'birim') for s in soru_bankasi.form_sorulari(banka, [std], a)],\n"
        "        'maddeler': madde_matrisi.maddeler_yukle(std), 'matris': madde_matrisi.matris_kur(profil, []),\n"
        "        'plan': [hedefler, notlar], 'risk': ys_risk.etki_sutunlari(std, [std]), 'esleme': surdurme._esleme()[std],\n"
        "        'belgeler': {k: taslak.belge_kur(profil, veri['cevap'], k, b) for k, b in hedefler.items()},\n"
        "    }\n"
        "print(json.dumps(cikti, ensure_ascii=False))\n"
    )
    girdi = {"profil": profil, "cevap": cevap, "standartlar": list(YERLESIK_KISALTMA.values())}
    once = _json_calistir(_motor_kopyala(tmp_path / "yok"), betik, girdi)
    sonra = _json_calistir(_motor_kopyala(tmp_path / "var", gercek), betik, girdi)
    assert len(once) == 9
    for std in once:
        for alan in once[std]:
            assert sonra[std][alan] == once[std][alan], f"{std}: {alan} değişti"


# ------------------------------------------------------------------ 4. iso-99999 tek basina ve iso-9001 ile

@pytest.mark.parametrize("standartlar", [["iso-99999"], ["iso-99999", "iso-9001"]])
def test_kurgusal_standart_uctan_uca(tmp_path: Path, standartlar: list[str]) -> None:
    yan = {"ad": ["Örnek bölüm", "Sample section"], "yer": [-1.5, 1], "gorsel": ["Örnek bölüm", "sample theme illustration"]}
    paket = kurgusal_paket(yan=yan)
    scripts = _motor_kopyala(tmp_path / "motor", {"iso-99999.json": paket})

    profil_sablon = json.loads((FIKSTUR_TASLAK / "cinarli_profil.json").read_text(encoding="utf-8"))
    cevap = json.loads((FIKSTUR_TASLAK / "cinarli_cevap.json").read_text(encoding="utf-8"))
    proje_dir = tmp_path / "proje"

    betik = (
        "import json, sys\n"
        "from pathlib import Path\n"
        "import hafiza, madde_matrisi, soru_bankasi, surec, ortak_formlar, ys_risk, ys_gorsel, "
        "tutarlilik_tarama, ys_dil, taslak, belge_dogrula\n"
        "g = json.loads(sys.stdin.read())\n"
        "stdler = g['standartlar']\n"
        "proje = Path(g['proje'])\n"
        "profil_yol = hafiza.profil_olustur(proje, 'Test Üretim A.Ş.', stdler)\n"
        "p_yeni = hafiza.profil_oku(profil_yol)\n"
        "profil_hatalar = hafiza.profil_dogrula(p_yeni)\n"
        "kod_cozum = hafiza.kod_coz('YS-XQ-PR-01')\n"
        "banka = soru_bankasi.yukle()\n"
        "banka_hatalar = soru_bankasi.dogrula(banka)\n"
        "form_nolar = [s['no'] for s in soru_bankasi.form_sorulari(banka, stdler, 'baslangic')]\n"
        "s022 = next(s for s in banka if s['no'] == 'S-022')\n"
        "profil = g['profil']\n"
        "profil['standartlar'] = [{'kod': s, 'surum': '2026' if s == 'iso-99999' else '2015', 'durum': 'planlandi'} for s in stdler]\n"
        "profil['dokumanlar'].append({'kod': 'YS-XQ-PR-01', 'ad': 'Örnek Risk ve İşletim Prosedürü'})\n"
        "profil['dokumanlar'].append({'kod': 'YS-XQ-PN-05', 'ad': 'Örnek Tetkik Programı'})\n"
        "matris = madde_matrisi.matris_kur(profil, [])\n"
        "matris_xlsx = str(proje / 'YS-LS-03.xlsx')\n"
        "madde_matrisi.uret(profil, matris, matris_xlsx)\n"
        "hedefler, _ = taslak.plan_coz(profil)\n"
        "s03, md03 = taslak.belge_kur(profil, g['cevap'], 'YS-PR-03', [])\n"
        "s08, md08 = taslak.belge_kur(profil, g['cevap'], 'YS-PR-08', [])\n"
        "dogrula03 = belge_dogrula.dogrula_belge(s03, md03)\n"
        "dogrula08 = belge_dogrula.dogrula_belge(s08, md08)\n"
        "tetkik_prog = taslak.tetkik_programlari(profil)\n"
        "ic_sorular = ortak_formlar.sorular(profil, g['cevap'])\n"
        "tarif = ys_gorsel.gorsel_tarifi(profil, [])\n"
        "etki = ys_risk.etki_sutunlari('iso-99999', stdler)\n"
        "risk_tablo = ys_risk.hazir_tablo('risk_etki', 'YS-XQ-PR-01', stdler)\n"
        "eski_yakala = any(r.search('ISO 99999:2011') for _, r in tutarlilik_tarama.ESKI_SURUM_KALIPLARI)\n"
        "print(json.dumps({\n"
        "  'profil_hatalar': profil_hatalar,\n"
        "  'kod_cozum': kod_cozum,\n"
        "  'sistem': hafiza.KISALTMA_SISTEMI['XQ'],\n"
        "  'gorsel_anahtar': '99999' in hafiza.GORSEL_ANAHTARLARI,\n"
        "  'std_ad': surec.standart_adi('iso-99999'),\n"
        "  'prog_std': ortak_formlar._PROGRAM_STANDARDI['XQ'],\n"
        "  'banka_hatalar': banka_hatalar,\n"
        "  'form_nolar': form_nolar,\n"
        "  's022_std': s022['std'],\n"
        "  's022_maddeler': s022['maddeler'],\n"
        "  'matris_stdler': sorted({x['std'] for x in matris}),\n"
        "  'matris_99999_nolar': [x['madde'] for x in matris if x['std'] == 'iso-99999'],\n"
        "  'matris_xlsx_var': Path(matris_xlsx).is_file(),\n"
        "  'dogrula03': dogrula03,\n"
        "  'dogrula08': dogrula08,\n"
        "  'md03_ek_var': 'Örnek ölçüm yapan personel yıllık doğrulama eğitimi alır.' in md03,\n"
        "  's03_maddeler': s03['kimlik']['standart_maddeleri'],\n"
        "  's08_girdi_var': any(r[0] == 'Örnek performans sonuçları' for r in s08['tablolar']['girdiler']['satirlar']),\n"
        "  's03_sistem': s03['kimlik']['sistem'],\n"
        "  's03_tanim0': s03['tablolar']['tanimlar']['satirlar'][0],\n"
        "  'ortak_sistem_adi': taslak.ortak()['sistem_adlari']['iso-99999'],\n"
        "  'tetkik_prog': tetkik_prog,\n"
        "  'egitim_birlesir': 'iso-99999' in taslak._EGITIM_STANDARTLARI,\n"
        "  'ic_soru_var': any('Örnek gözden geçirme kaydı' in s[5] for s in ic_sorular),\n"
        "  'tarif_99999': '(`99999`)' in tarif,\n"
        "  'bolum_anlami_99999': list(ys_gorsel._BOLUM_ANLAMI['99999']),\n"
        "  'yontem_belgesi': ys_risk.YONTEM_BELGESI['iso-99999'],\n"
        "  'etki': etki,\n"
        "  'risk_tablo_baslik': risk_tablo[0],\n"
        "  'eski_yakala': eski_yakala,\n"
        "  'dil_en': ys_dil.deger('XQYS', 'en'),\n"
        "}, ensure_ascii=False))\n"
    )
    sonuc = _json_calistir(
        scripts,
        betik,
        {"standartlar": standartlar, "proje": str(proje_dir), "profil": profil_sablon, "cevap": cevap},
    )

    assert sonuc["profil_hatalar"] == []
    assert sonuc["kod_cozum"] == {"onek": "YS", "kisaltma": "XQ", "tur": "PR", "no": "01", "alt": ""}
    assert sonuc["sistem"] == "XQYS"
    assert sonuc["gorsel_anahtar"] is True
    assert sonuc["std_ad"] == "ISO 99999"
    assert sonuc["prog_std"] == "iso-99999"
    assert sonuc["banka_hatalar"] == []
    assert "S-901" in sonuc["form_nolar"]
    assert "S-022" in sonuc["form_nolar"]
    assert "iso-99999" in sonuc["s022_std"]
    assert "iso-99999:6.3" in sonuc["s022_maddeler"]
    assert sonuc["matris_stdler"] == sorted(standartlar)
    assert "8.2" in sonuc["matris_99999_nolar"] and "4.1" in sonuc["matris_99999_nolar"]
    assert sonuc["matris_xlsx_var"] is True
    assert sonuc["dogrula03"] == []
    assert sonuc["dogrula08"] == []
    assert sonuc["md03_ek_var"] is True
    assert "ISO 99999:2026 — 7.2" in sonuc["s03_maddeler"]
    assert "ISO 99999:2026 — 7.3" not in sonuc["s03_maddeler"]
    assert sonuc["s08_girdi_var"] is True
    assert sonuc["ortak_sistem_adi"] == "Örnek Test Yönetim Sistemi (XQYS)"
    if len(standartlar) == 1:
        assert sonuc["s03_sistem"] == "XQYS"
        assert sonuc["s03_tanim0"][0] == "XQYS"
        assert "Örnek Test Yönetim Sistemi" in sonuc["s03_tanim0"][1]
    else:
        assert sonuc["s03_sistem"] == "Entegre Yönetim Sistemi"
    assert "YS-XQ-PN-05" in sonuc["tetkik_prog"]
    assert sonuc["egitim_birlesir"] is True
    assert sonuc["ic_soru_var"] is True
    assert sonuc["tarif_99999"] is True
    assert sonuc["bolum_anlami_99999"] == ["Örnek bölüm", "sample theme illustration"]
    assert sonuc["yontem_belgesi"] == "YS-XQ-PR-01"
    assert "Örnek Etki" in sonuc["etki"] and len(sonuc["etki"]["Örnek Etki"]) == 5
    assert sonuc["risk_tablo_baslik"] == ["Etki", "Örnek Etki"]
    assert sonuc["eski_yakala"] is True
    assert sonuc["dil_en"] == "XQMS"


def test_el_kitabi_ve_surdurme_pptx_ile(tmp_path: Path) -> None:
    pytest.importorskip("pptx", reason="python-pptx kurulu değil")
    yan = {"ad": ["Örnek bölüm", "Sample section"], "yer": [-1.5, 1], "gorsel": ["Örnek bölüm", "sample theme illustration"]}
    scripts = _motor_kopyala(tmp_path, {"iso-99999.json": kurgusal_paket(yan=yan)})
    sonuc = _json_calistir(
        scripts,
        "import json, ys_pptx, surdurme, madde_matrisi\n"
        "from ys_docx import Kimlik\n"
        "profil = {'standartlar': [{'kod': 'iso-99999'}, {'kod': 'iso-9001'}], 'firma': {'unvan': 'Test A.Ş.', 'kisa_ad': 'Test'}, 'dokumanlar': []}\n"
        "matris = madde_matrisi.matris_kur(profil, [])\n"
        "kimlik = Kimlik(kurulus='Test A.Ş.', ad='Yönetim Sistemi El Kitabı', kod='YS-EK-01', sistem='EYS', standart='ISO 99999:2026, ISO 9001:2026', tarih='2027-01-02')\n"
        "pptx_yol = str(r'" + str(tmp_path / "YS-EK-01.pptx").replace("\\", "\\\\") + "')\n"
        "ys_pptx.el_kitabi_uret(profil, [], matris, pptx_yol, kimlik, [('h1', '1. Kuruluş ve Bağlamı'), ('p', 'Test metni.')])\n"
        "s = ys_pptx.Sunum(profil, None, kimlik)\n"
        "b8 = next(b for b in ys_pptx._bolumleri_kur(s, matris) if b['anahtar'] == 'b8')\n"
        "print(json.dumps({\n"
        "  'petek_82': list(ys_pptx._STANDART_PETEGI['iso-99999']['8.2']),\n"
        "  'b8_petek_82': ['8.2', 'Örnek tasarım'] in [c[0] for c in b8['cocuklar']],\n"
        "  'yan_var': any(y[0] == 'iso-99999' and y[1] == 'XQ' for y in ys_pptx._YANLAR),\n"
        "  'surdurme_sozcuk': list(surdurme._SISTEM_SOZCUKLERI['iso-99999']),\n"
        "  'surdurme_esleme': surdurme._esleme()['iso-99999']['tetkik_programi']['kod'],\n"
        "}, ensure_ascii=False))\n",
    )
    assert sonuc["petek_82"] == ["Örnek tasarım", "Sample design"]
    assert sonuc["b8_petek_82"] is True
    assert sonuc["yan_var"] is True
    assert sonuc["surdurme_sozcuk"] == ["örnek test"]
    assert sonuc["surdurme_esleme"] == "YS-XQ-PN-05"
    assert (tmp_path / "YS-EK-01.pptx").is_file()


# ------------------------------------------------------------------ 5. senkron.py ve dogrula.py

def _modul_yukle(ad: str, yol: Path):
    spec = importlib.util.spec_from_file_location(ad, str(yol))
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


def test_senkron_standart_paketlerini_kopyalar_ve_sapmayi_bildirir(tmp_path: Path) -> None:
    senkron = _modul_yukle("senkron_paket_test", ORTAK / "senkron.py")
    assert "standart_paketi.py" in senkron.ORTAK

    (tmp_path / "_ortak" / "scripts" / "standartlar").mkdir(parents=True)
    for ad in senkron.ORTAK + senkron.SURDURME:
        (tmp_path / "_ortak" / "scripts" / ad).write_text(ad, encoding="utf-8")
    kaynak_paket = tmp_path / "_ortak" / "scripts" / "standartlar" / "iso-99999.json"
    kaynak_paket.write_text(json.dumps(kurgusal_paket(), ensure_ascii=False), encoding="utf-8")

    hedefler = [
        tmp_path / "skills" / "iso-9001-dokuman-seti",
        tmp_path / "skills" / "iso-surdurme",
        tmp_path / "skills" / "iso-on-analiz",
    ]
    for h in hedefler:
        h.mkdir(parents=True)

    # Kopyala
    assert senkron.senkronla(str(tmp_path), kontrol=False)[0] == 0
    for h in hedefler:
        assert (h / "scripts" / "standart_paketi.py").is_file()
        assert (h / "scripts" / "standartlar" / "iso-99999.json").is_file()
    assert senkron.senkronla(str(tmp_path), kontrol=True)[0] == 0

    # Degisen paket sapmasi
    hedef_paket = hedefler[0] / "scripts" / "standartlar" / "iso-99999.json"
    hedef_paket.write_text("{}", encoding="utf-8")
    sapma, satirlar = senkron.senkronla(str(tmp_path), kontrol=True)
    assert sapma == 1 and any("iso-99999.json" in s for s in satirlar)
    assert senkron.senkronla(str(tmp_path), kontrol=False)[0] == 0
    assert senkron.senkronla(str(tmp_path), kontrol=True)[0] == 0

    # Kaynakta artik olmayan paket --kontrol tarafindan bildirilir, senkronla temizlenir
    kaynak_paket.unlink()
    sapma2, satirlar2 = senkron.senkronla(str(tmp_path), kontrol=True)
    assert sapma2 == len(hedefler)
    assert all("kaynakta yok" in s for s in satirlar2 if "iso-99999.json" in s)
    assert senkron.senkronla(str(tmp_path), kontrol=False)[0] == 0
    assert senkron.senkronla(str(tmp_path), kontrol=True)[0] == 0
    for h in hedefler:
        assert not (h / "scripts" / "standartlar" / "iso-99999.json").exists()


def test_dogrula_paketle_standart_paketini_zipe_alir(tmp_path: Path) -> None:
    dogrula = _modul_yukle("dogrula_paket_test", ORTAK / "dogrula.py")
    skill = tmp_path / "skills" / "iso-99999-dokuman-seti"
    std_dir = skill / "scripts" / "standartlar"
    std_dir.mkdir(parents=True)
    (skill / "SKILL.md").write_text("---\nname: iso-99999-dokuman-seti\ndescription: Test.\n---\n", encoding="utf-8")
    (std_dir / "iso-99999.json").write_text(json.dumps(kurgusal_paket(), ensure_ascii=False), encoding="utf-8")

    eski_kok = dogrula.KOK
    try:
        dogrula.KOK = str(tmp_path)
        zip_yol = dogrula.paketle(str(skill))
    finally:
        dogrula.KOK = eski_kok

    with zipfile.ZipFile(zip_yol) as z:
        isimler = set(z.namelist())
    assert "iso-99999-dokuman-seti/scripts/standartlar/iso-99999.json" in isimler
