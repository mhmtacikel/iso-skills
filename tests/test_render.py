#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sozlesme (JSON) + govde (Markdown) dogrulama ve render testleri."""
from __future__ import annotations

import copy
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from docx import Document

import belge_dogrula
import render
from belge_dogrula import dogrula_belge, dogrula_klasor
from conftest import KOK, ORTAK_SCRIPTS, antet_logo_cm, png
from render import render_bir
from tutarlilik_tarama import docx_metin

FIKSTUR = Path(__file__).resolve().parent / "fikstur"


def yollar(goreli: str) -> tuple[str, str]:
    kok = FIKSTUR / goreli
    return str(kok.with_suffix(".json")), str(kok.with_suffix(".md"))


def yukle(goreli: str) -> tuple[dict, str]:
    json_yol, md_yol = yollar(goreli)
    with open(json_yol, encoding="utf-8-sig") as f:
        sozlesme = json.load(f)
    with open(md_yol, encoding="utf-8-sig") as f:
        govde = f.read()
    return sozlesme, govde


def heading1_texts(yol: str) -> list[str]:
    doc = Document(yol)
    return [p.text for p in doc.paragraphs if p.style.name == "Heading 1"]


def heading2_texts(yol: str) -> list[str]:
    doc = Document(yol)
    return [p.text for p in doc.paragraphs if p.style.name == "Heading 2"]


def tum_metin_yol(yol: str) -> str:
    return docx_metin(yol)


def run_cli(betik: str, *args: str) -> subprocess.CompletedProcess:
    env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
    return subprocess.run(
        [sys.executable, str(ORTAK_SCRIPTS / betik), *args],
        cwd=str(KOK),
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
    )


def test_gecerli_kaynak():
    assert dogrula_belge(*yukle("kaynak/BGYS-PR-03")) == []


@pytest.mark.parametrize(
    "ad,beklenen",
    [
        ("eksik_bolum", "bölümü eksik"),
        ("sira_hatasi", "sıra"),
        ("bos_olcut", "olcutler"),
        ("olculemez", "düzenli olarak"),
    ],
)
def test_bozuk_kaynak(ad, beklenen):
    assert any(beklenen in h for h in dogrula_belge(*yukle(f"bozuk/{ad}")))


def test_render_basliklar_iskeletle_ayni(tmp_path):
    yol = render_bir(*yollar("kaynak/BGYS-PR-03"), str(tmp_path))
    assert heading1_texts(yol)[:7] == [
        "1. Amaç",
        "2. Kapsam",
        "3. Tanımlar",
        "4. Roller ve Sorumluluklar",
        "5. Uygulama",
        "6. Kayıtlar ve Saklama",
        "7. İlgili Dokümanlar",
    ]


def test_render_tablo_yer_tutucu(tmp_path):
    yol = render_bir(*yollar("kaynak/BGYS-PR-03"), str(tmp_path))
    metin = tum_metin_yol(yol)
    assert "{{tablo" not in metin
    assert "Bilgi Güvenliği Sorumlusu" in metin
    assert "Kritik (Ö1)" in metin
    assert "BGYS-FR-12" in metin


def test_cli_hatali_klasor_hic_docx_yazmaz(tmp_path):
    r = run_cli("render.py", "tests/fikstur/bozuk", "--cikti", str(tmp_path))
    assert r.returncode == 2 and not list(tmp_path.glob("*.docx"))
    assert "Traceback" not in r.stderr


def test_alt_basliklar_h2_numarasiz(tmp_path):
    yol = render_bir(*yollar("kaynak/BGYS-PR-03"), str(tmp_path))
    h2ler = heading2_texts(yol)
    assert "Bildirim ve Sınıflandırma" in h2ler
    assert "Sınırlama, Temizleme ve Kurtarma" in h2ler
    assert all(not h[0].isdigit() for h in h2ler)


def _bolum_cikar(govde: str, baslik: str) -> str:
    satirlar = []
    atla = False
    hedef = f"## {baslik}"
    for s in govde.splitlines():
        if s.strip() == hedef:
            atla = True
            continue
        if atla and s.startswith("## "):
            atla = False
        if not atla:
            satirlar.append(s)
    return "\n".join(satirlar) + "\n"


def test_pr_tanimlar_bolumu_zorunlu(tmp_path):
    sozlesme, govde = yukle("kaynak/BGYS-PR-03")
    govde_tanimsiz = _bolum_cikar(govde, "Tanımlar")

    hatalar = dogrula_belge(sozlesme, govde_tanimsiz)
    assert any("'Tanımlar' bölümü eksik" in h for h in hatalar)

    j_yol = tmp_path / "BGYS-PR-03.json"
    m_yol = tmp_path / "BGYS-PR-03.md"
    j_yol.write_text(json.dumps(sozlesme, ensure_ascii=False), encoding="utf-8")
    m_yol.write_text(govde_tanimsiz, encoding="utf-8")
    cikti = tmp_path / "out"
    with pytest.raises(ValueError, match="'Tanımlar' bölümü eksik"):
        render_bir(str(j_yol), str(m_yol), str(cikti))
    assert not cikti.exists() or not list(cikti.glob("*.docx"))


def test_genel_istege_bagli_mekanizmasi_calisir(tmp_path, monkeypatch):
    sozlesme, govde = yukle("kaynak/BGYS-PR-03")
    govde_tanimsiz = _bolum_cikar(govde, "Tanımlar")

    gecici_iskeletler = copy.deepcopy(belge_dogrula._iskeletleri_yukle())
    gecici_iskeletler["PR"]["istege_bagli"] = ["Tanımlar"]
    monkeypatch.setattr(belge_dogrula, "_iskeletleri_yukle", lambda: gecici_iskeletler)

    assert dogrula_belge(sozlesme, govde_tanimsiz) == []

    j_yol = tmp_path / "BGYS-PR-03.json"
    m_yol = tmp_path / "BGYS-PR-03.md"
    j_yol.write_text(json.dumps(sozlesme, ensure_ascii=False), encoding="utf-8")
    m_yol.write_text(govde_tanimsiz, encoding="utf-8")
    cikti = tmp_path / "out"
    yol = render_bir(str(j_yol), str(m_yol), str(cikti))
    assert heading1_texts(yol) == [
        "1. Amaç",
        "2. Kapsam",
        "3. Roller ve Sorumluluklar",
        "4. Uygulama",
        "5. Kayıtlar ve Saklama",
        "6. İlgili Dokümanlar",
    ]


def test_pr_roller_tablosu_zorunlu():
    sozlesme, govde = yukle("kaynak/BGYS-PR-03")
    bozuk_govde = govde.replace("{{tablo:roller}}", "Roller ekip içinde dağıtılır.")
    hatalar = dogrula_belge(sozlesme, bozuk_govde)
    assert any("{{tablo:roller}}" in h for h in hatalar)


def test_olcut_degeri_sayisiz_hata():
    sozlesme, govde = yukle("kaynak/BGYS-PR-03")
    bozuk = copy.deepcopy(sozlesme)
    bozuk["olcutler"][0]["deger"] = "hızlı"
    hatalar = dogrula_belge(bozuk, govde)
    assert any("sayı içermeli" in h for h in hatalar)


def test_desteklenmeyen_tur_fr_reddedilir():
    sozlesme, govde = yukle("kaynak/BGYS-PR-03")
    bozuk = copy.deepcopy(sozlesme)
    bozuk["kimlik"]["kod"] = "BGYS-FR-01"
    hatalar = dogrula_belge(bozuk, govde)
    assert any("desteklenmeyen belge türü" in h for h in hatalar)


def test_render_bir_hatali_kaynak_value_error(tmp_path):
    with pytest.raises(ValueError, match="bölümü eksik"):
        render_bir(*yollar("bozuk/eksik_bolum"), str(tmp_path))
    assert not list(tmp_path.glob("*.docx"))


def test_dogrula_klasor_esi_eksik_dosya(tmp_path):
    (tmp_path / "BGYS-PL-01.json").write_text("{}", encoding="utf-8")
    (tmp_path / "BGYS-PL-02.md").write_text("## Amaç ve Kapsam\n", encoding="utf-8")
    sonuc = dogrula_klasor(str(tmp_path))
    assert any(".md" in h for h in sonuc["BGYS-PL-01"])
    assert any(".json" in h for h in sonuc["BGYS-PL-02"])


def test_cli_dogrula_gecerli_ve_json_rapor(tmp_path):
    rapor_yol = tmp_path / "rapor.json"
    r = run_cli("belge_dogrula.py", "tests/fikstur/kaynak", "--json", str(rapor_yol))
    assert r.returncode == 0
    veri = json.loads(rapor_yol.read_text(encoding="utf-8"))
    assert veri["durum"] == "GECTI"
    assert veri["hatali"] == 0
    assert veri["belgeler"]["BGYS-PR-03"] == []


def test_cli_dogrula_bozuk_cikis_2():
    r = run_cli("belge_dogrula.py", "tests/fikstur/bozuk")
    assert r.returncode == 2
    assert "HATA:" in r.stderr
    assert "Traceback" not in r.stderr


def test_cli_render_gecerli_ve_profil(tmp_path):
    logo_yol = png(tmp_path, 300, 100, "firma_logo.png")
    profil_yol = tmp_path / "proje_profili.json"
    profil_yol.write_text(
        json.dumps(
            {
                "firma": {"unvan": "Anadolu Veri Sistemleri A.Ş."},
                "kurumsal_kimlik": {
                    "logo": logo_yol,
                    "sablon": None,
                    "sablon_modu": "karma",
                },
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    cikti = tmp_path / "cikti"
    r = run_cli(
        "render.py",
        "tests/fikstur/kaynak",
        "--cikti",
        str(cikti),
        "--profil",
        str(profil_yol),
    )
    assert r.returncode == 0, r.stderr
    docxler = list(cikti.glob("*.docx"))
    assert len(docxler) == 1
    assert "Anadolu Veri Sistemleri A.Ş." in tum_metin_yol(str(docxler[0]))
    en, boy = antet_logo_cm(Document(str(docxler[0])))
    assert en > 0 and boy > 0


def test_cli_render_karisik_klasor_hic_docx_yazmaz(tmp_path):
    karisik = tmp_path / "karisik"
    karisik.mkdir()
    for uz in (".json", ".md"):
        shutil.copy(FIKSTUR / f"kaynak/BGYS-PR-03{uz}", karisik / f"BGYS-PR-03{uz}")
        shutil.copy(FIKSTUR / f"bozuk/BGYS-PR-91{uz}", karisik / f"BGYS-PR-91{uz}")
    cikti = tmp_path / "cikti"
    r = run_cli("render.py", str(karisik), "--cikti", str(cikti))
    assert r.returncode == 2
    assert not cikti.exists() or not list(cikti.glob("*.docx"))


def test_turkce_klasor_yolu_ve_pl_profili(tmp_path):
    tr_klasor = tmp_path / "Üçüncü_Şube_İSG"
    tr_klasor.mkdir()
    sozlesme = {
        "kimlik": {
            "kurulus": "KuzeyBulut Yazılım Teknolojileri A.Ş.",
            "kod": "BGYS-PL-01",
            "ad": "Bilgi Güvenliği Politikası",
            "sistem": "BGYS",
            "standart": "ISO/IEC 27001:2022",
            "revizyon": "00",
            "tarih": "2026-12-05",
            "durum": "Yürürlükte",
            "hazirlayan": "Bilgi Güvenliği Sorumlusu",
            "kontrol_eden": "Teknoloji Direktörü",
            "onaylayan": "Genel Müdür",
            "sahip_rol": "Bilgi Güvenliği Sorumlusu",
            "gozden_gecirme": "Yıllık",
            "erisim_grubu": "Tüm Çalışanlar",
            "gizlilik": "Genel",
            "standart_maddeleri": ["5.2"],
        }
    }
    govde = (
        "## Amaç ve Kapsam\n\n"
        "Bu politika tüm bilgi varlıklarının gizlilik, bütünlük ve erişilebilirliğini korur.\n\n"
        "## Taahhütler\n\n"
        "- Yasal mevzuat ve müşteri sözleşme şartlarına tam uyum sağlanır.\n"
        "- Yıllık en az bir kez yönetim gözden geçirmesi yapılır.\n\n"
        "## Sorumluluklar ve Gözden Geçirme\n\n"
        "Genel Müdür politikayı her yıl Ocak ayında gözden geçirir.\n"
    )
    j_yol = tr_klasor / "BGYS-PL-01.json"
    m_yol = tr_klasor / "BGYS-PL-01.md"
    j_yol.write_text(json.dumps(sozlesme, ensure_ascii=False), encoding="utf-8")
    m_yol.write_text(govde, encoding="utf-8")

    assert dogrula_belge(sozlesme, govde) == []
    cikti = tr_klasor / "Çıktı_Sürüm"
    yol = render_bir(str(j_yol), str(m_yol), str(cikti))
    assert os.path.exists(yol)
    doc = Document(yol)
    assert not doc.sections[0].different_first_page_header_footer
    assert heading1_texts(yol) == [
        "1. Amaç ve Kapsam",
        "2. Taahhütler",
        "3. Sorumluluklar ve Gözden Geçirme",
    ]


@pytest.mark.parametrize(
    "satir",
    [
        "- {{tablo:roller}}",
        "1. {{tablo:roller}}",
        "> {{tablo:roller}}",
        "Ön metin {{tablo:roller}} son metin",
        "```\n{{tablo:roller}}\n```",
    ],
)
def test_madde_veya_blok_icinde_yer_tutucu_hata(satir):
    sozlesme, govde = yukle("kaynak/BGYS-PR-03")
    bozuk_govde = govde.replace("{{tablo:roller}}", satir)
    hatalar = dogrula_belge(sozlesme, bozuk_govde)
    assert any(
        "BGYS-PR-03: {{tablo:roller}} yer tutucusu tek başına bir satırda olmalı" in h
        for h in hatalar
    )


def test_render_guvencesi_kalan_yer_tutucu_value_error(tmp_path, monkeypatch):
    sozlesme, govde = yukle("kaynak/BGYS-PR-03")
    bozuk_govde = govde.replace("{{tablo:roller}}", "- {{tablo:roller}}")
    j_yol = tmp_path / "BGYS-PR-03.json"
    m_yol = tmp_path / "BGYS-PR-03.md"
    j_yol.write_text(json.dumps(sozlesme, ensure_ascii=False), encoding="utf-8")
    m_yol.write_text(bozuk_govde, encoding="utf-8")

    monkeypatch.setattr(render, "dogrula_belge", lambda *a, **kw: [])
    cikti = tmp_path / "out"
    with pytest.raises(ValueError, match=r"\{\{tablo"):
        render_bir(str(j_yol), str(m_yol), str(cikti))
    assert not cikti.exists() or not list(cikti.glob("*.docx"))


def test_yanlis_uzunlukta_genislikler_hata():
    sozlesme, govde = yukle("kaynak/BGYS-PR-03")
    bozuk = copy.deepcopy(sozlesme)
    bozuk["tablolar"]["oncelik_matrisi"]["genislikler"] = [5.0, 5.0]
    hatalar = dogrula_belge(bozuk, govde)
    assert any("genislikler" in h and "uyuşmuyor" in h for h in hatalar)

    # Toplam 16.8'i asabilir (motor olcekler); uzunluk ve pozitif sayi yeterlidir.
    gecerli = copy.deepcopy(sozlesme)
    gecerli["tablolar"]["oncelik_matrisi"]["genislikler"] = [6.0, 6.0, 6.0, 6.0]
    assert dogrula_belge(gecerli, govde) == []


def test_sayi_olan_rol_ve_metin_alanlari_hata():
    sozlesme, govde = yukle("kaynak/BGYS-PR-03")
    bozuk_rol = copy.deepcopy(sozlesme)
    bozuk_rol["roller"][0]["rol"] = 123
    assert any("roller[0].rol" in h and "str" in h for h in dogrula_belge(bozuk_rol, govde))

    bozuk_kimlik = copy.deepcopy(sozlesme)
    bozuk_kimlik["kimlik"]["hazirlayan"] = 42
    assert any("kimlik.hazirlayan" in h for h in dogrula_belge(bozuk_kimlik, govde))

    # olcutler.deger sayisal olabilir
    sayisal_deger = copy.deepcopy(sozlesme)
    sayisal_deger["olcutler"][0]["deger"] = 30
    assert dogrula_belge(sayisal_deger, govde) == []


def test_cli_beklenmeyen_render_hatasi_traceback_yok(tmp_path):
    svg_logo = tmp_path / "logo.svg"
    svg_logo.write_text("<svg xmlns='http://www.w3.org/2000/svg'/>", encoding="utf-8")
    profil_yol = tmp_path / "proje_profili.json"
    profil_yol.write_text(
        json.dumps(
            {
                "firma": {"unvan": "KuzeyBulut A.Ş."},
                "kurumsal_kimlik": {"logo": str(svg_logo), "sablon_modu": "karma"},
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    cikti = tmp_path / "cikti"
    r = run_cli(
        "render.py",
        "tests/fikstur/kaynak",
        "--cikti",
        str(cikti),
        "--profil",
        str(profil_yol),
    )
    assert r.returncode == 2
    assert "HATA: BGYS-PR-03:" in r.stderr
    assert "Traceback" not in r.stderr


def test_ilgisiz_dosyalar_yok_sayilir(tmp_path):
    kaynak = tmp_path / "kaynak"
    kaynak.mkdir()
    for uz in (".json", ".md"):
        shutil.copy(FIKSTUR / f"kaynak/BGYS-PR-03{uz}", kaynak / f"BGYS-PR-03{uz}")
    (kaynak / "README.md").write_text("# Notlar\n", encoding="utf-8")
    (kaynak / "proje_profili.json").write_text('{"firma": {"unvan": "Test A.Ş."}}', encoding="utf-8")

    assert dogrula_klasor(str(kaynak)) == {"BGYS-PR-03": []}

    cikti = tmp_path / "cikti"
    r = run_cli("render.py", str(kaynak), "--cikti", str(cikti))
    assert r.returncode == 0, r.stderr
    assert len(list(cikti.glob("*.docx"))) == 1


def test_tek_desen_ortak_import():
    assert render._BASLIK_H2_RE is belge_dogrula._BASLIK_H2_RE
    assert render._YER_TUTUCU_RE is belge_dogrula._YER_TUTUCU_RE
