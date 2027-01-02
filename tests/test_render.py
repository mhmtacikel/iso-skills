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
import hafiza
import on_bilgi
import render
import soru_bankasi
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
    assert dogrula_belge(*yukle("kaynak/YS-BG-PR-03")) == []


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
    yol = render_bir(*yollar("kaynak/YS-BG-PR-03"), str(tmp_path))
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
    yol = render_bir(*yollar("kaynak/YS-BG-PR-03"), str(tmp_path))
    metin = tum_metin_yol(yol)
    assert "{{tablo" not in metin
    assert "Bilgi Güvenliği Sorumlusu" in metin
    assert "Kritik (Ö1)" in metin
    assert "YS-BG-FR-12" in metin


def test_cli_hatali_klasor_hic_docx_yazmaz(tmp_path):
    r = run_cli("render.py", "tests/fikstur/bozuk", "--cikti", str(tmp_path))
    assert r.returncode == 2 and not list(tmp_path.glob("*.docx"))
    assert "Traceback" not in r.stderr


def test_alt_basliklar_h2_numarasiz(tmp_path):
    yol = render_bir(*yollar("kaynak/YS-BG-PR-03"), str(tmp_path))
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
    sozlesme, govde = yukle("kaynak/YS-BG-PR-03")
    govde_tanimsiz = _bolum_cikar(govde, "Tanımlar")

    hatalar = dogrula_belge(sozlesme, govde_tanimsiz)
    assert any("'Tanımlar' bölümü eksik" in h for h in hatalar)

    j_yol = tmp_path / "YS-BG-PR-03.json"
    m_yol = tmp_path / "YS-BG-PR-03.md"
    j_yol.write_text(json.dumps(sozlesme, ensure_ascii=False), encoding="utf-8")
    m_yol.write_text(govde_tanimsiz, encoding="utf-8")
    cikti = tmp_path / "out"
    with pytest.raises(ValueError, match="'Tanımlar' bölümü eksik"):
        render_bir(str(j_yol), str(m_yol), str(cikti))
    assert not cikti.exists() or not list(cikti.glob("*.docx"))


def test_genel_istege_bagli_mekanizmasi_calisir(tmp_path, monkeypatch):
    sozlesme, govde = yukle("kaynak/YS-BG-PR-03")
    govde_tanimsiz = _bolum_cikar(govde, "Tanımlar")

    gecici_iskeletler = copy.deepcopy(belge_dogrula._iskeletleri_yukle())
    gecici_iskeletler["PR"]["istege_bagli"] = ["Tanımlar"]
    monkeypatch.setattr(belge_dogrula, "_iskeletleri_yukle", lambda: gecici_iskeletler)

    assert dogrula_belge(sozlesme, govde_tanimsiz) == []

    j_yol = tmp_path / "YS-BG-PR-03.json"
    m_yol = tmp_path / "YS-BG-PR-03.md"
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
    sozlesme, govde = yukle("kaynak/YS-BG-PR-03")
    bozuk_govde = govde.replace("{{tablo:roller}}", "Roller ekip içinde dağıtılır.")
    hatalar = dogrula_belge(sozlesme, bozuk_govde)
    assert any("{{tablo:roller}}" in h for h in hatalar)


def test_olcut_degeri_sayisiz_hata():
    sozlesme, govde = yukle("kaynak/YS-BG-PR-03")
    bozuk = copy.deepcopy(sozlesme)
    bozuk["olcutler"][0]["deger"] = "hızlı"
    hatalar = dogrula_belge(bozuk, govde)
    assert any("sayı içermeli" in h for h in hatalar)


def test_desteklenmeyen_tur_fr_reddedilir():
    sozlesme, govde = yukle("kaynak/YS-BG-PR-03")
    bozuk = copy.deepcopy(sozlesme)
    bozuk["kimlik"]["kod"] = "YS-BG-FR-01"
    hatalar = dogrula_belge(bozuk, govde)
    assert any("desteklenmeyen belge türü" in h for h in hatalar)


def test_render_bir_hatali_kaynak_value_error(tmp_path):
    with pytest.raises(ValueError, match="bölümü eksik"):
        render_bir(*yollar("bozuk/eksik_bolum"), str(tmp_path))
    assert not list(tmp_path.glob("*.docx"))


def test_dogrula_klasor_esi_eksik_dosya(tmp_path):
    (tmp_path / "YS-BG-PL-01.json").write_text("{}", encoding="utf-8")
    (tmp_path / "YS-BG-PL-02.md").write_text("## Amaç ve Kapsam\n", encoding="utf-8")
    sonuc = dogrula_klasor(str(tmp_path))
    assert any(".md" in h for h in sonuc["YS-BG-PL-01"])
    assert any(".json" in h for h in sonuc["YS-BG-PL-02"])


def test_cli_dogrula_gecerli_ve_json_rapor(tmp_path):
    rapor_yol = tmp_path / "rapor.json"
    r = run_cli("belge_dogrula.py", "tests/fikstur/kaynak", "--json", str(rapor_yol))
    assert r.returncode == 0
    veri = json.loads(rapor_yol.read_text(encoding="utf-8"))
    assert veri["durum"] == "GECTI"
    assert veri["hatali"] == 0
    assert veri["belgeler"]["YS-BG-PR-03"] == []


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
        shutil.copy(FIKSTUR / f"kaynak/YS-BG-PR-03{uz}", karisik / f"YS-BG-PR-03{uz}")
        shutil.copy(FIKSTUR / f"bozuk/YS-BG-PR-91{uz}", karisik / f"YS-BG-PR-91{uz}")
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
            "kod": "YS-BG-PL-01",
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
    j_yol = tr_klasor / "YS-BG-PL-01.json"
    m_yol = tr_klasor / "YS-BG-PL-01.md"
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
    sozlesme, govde = yukle("kaynak/YS-BG-PR-03")
    bozuk_govde = govde.replace("{{tablo:roller}}", satir)
    hatalar = dogrula_belge(sozlesme, bozuk_govde)
    assert any(
        "YS-BG-PR-03: {{tablo:roller}} yer tutucusu tek başına bir satırda olmalı" in h
        for h in hatalar
    )


def test_render_guvencesi_kalan_yer_tutucu_value_error(tmp_path, monkeypatch):
    sozlesme, govde = yukle("kaynak/YS-BG-PR-03")
    bozuk_govde = govde.replace("{{tablo:roller}}", "- {{tablo:roller}}")
    j_yol = tmp_path / "YS-BG-PR-03.json"
    m_yol = tmp_path / "YS-BG-PR-03.md"
    j_yol.write_text(json.dumps(sozlesme, ensure_ascii=False), encoding="utf-8")
    m_yol.write_text(bozuk_govde, encoding="utf-8")

    monkeypatch.setattr(render, "dogrula_belge", lambda *a, **kw: [])
    cikti = tmp_path / "out"
    with pytest.raises(ValueError, match=r"\{\{tablo"):
        render_bir(str(j_yol), str(m_yol), str(cikti))
    assert not cikti.exists() or not list(cikti.glob("*.docx"))


def test_yanlis_uzunlukta_genislikler_hata():
    sozlesme, govde = yukle("kaynak/YS-BG-PR-03")
    bozuk = copy.deepcopy(sozlesme)
    bozuk["tablolar"]["oncelik_matrisi"]["genislikler"] = [5.0, 5.0]
    hatalar = dogrula_belge(bozuk, govde)
    assert any("genislikler" in h and "uyuşmuyor" in h for h in hatalar)

    # Toplam 16.8'i asabilir (motor olcekler); uzunluk ve pozitif sayi yeterlidir.
    gecerli = copy.deepcopy(sozlesme)
    gecerli["tablolar"]["oncelik_matrisi"]["genislikler"] = [6.0, 6.0, 6.0, 6.0]
    assert dogrula_belge(gecerli, govde) == []


def test_sayi_olan_rol_ve_metin_alanlari_hata():
    sozlesme, govde = yukle("kaynak/YS-BG-PR-03")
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
    assert "HATA: YS-BG-PR-03:" in r.stderr
    assert "Traceback" not in r.stderr


def test_ilgisiz_dosyalar_yok_sayilir(tmp_path):
    kaynak = tmp_path / "kaynak"
    kaynak.mkdir()
    for uz in (".json", ".md"):
        shutil.copy(FIKSTUR / f"kaynak/YS-BG-PR-03{uz}", kaynak / f"YS-BG-PR-03{uz}")
    (kaynak / "README.md").write_text("# Notlar\n", encoding="utf-8")
    (kaynak / "notlar.txt").write_text("Yardimci metin\n", encoding="utf-8")

    assert dogrula_klasor(str(kaynak)) == {"YS-BG-PR-03": []}

    cikti = tmp_path / "cikti"
    r = run_cli("render.py", str(kaynak), "--cikti", str(cikti))
    assert r.returncode == 0, r.stderr
    assert len(list(cikti.glob("*.docx"))) == 1

    # Karar R28: README.md disinda belge kodu desenine uymayan .json/.md K-3 hatasidir
    for bozuk_ad, icerik in (
        ("proje_profili.json", '{"firma": {"unvan": "Test A.Ş."}}'),
        ("YS-BG-PR-1.json", "{}"),
        ("taslak.md", "## Not\n"),
    ):
        hatali_kaynak = tmp_path / f"hatali_{bozuk_ad.replace('.', '_')}"
        shutil.copytree(kaynak, hatali_kaynak)
        (hatali_kaynak / bozuk_ad).write_text(icerik, encoding="utf-8")
        sonuc = dogrula_klasor(str(hatali_kaynak))
        assert bozuk_ad in sonuc and sonuc[bozuk_ad]

        cikti_hata = tmp_path / f"cikti_{bozuk_ad.replace('.', '_')}"
        r_hata = run_cli("render.py", str(hatali_kaynak), "--cikti", str(cikti_hata))
        assert r_hata.returncode == 2
        assert "HATA:" in r_hata.stderr
        assert not cikti_hata.exists() or not list(cikti_hata.glob("*.docx"))


def test_tek_desen_ortak_import():
    assert render._BASLIK_H2_RE is belge_dogrula._BASLIK_H2_RE
    assert render._YER_TUTUCU_RE is belge_dogrula._YER_TUTUCU_RE
    assert render._YER_TUTUCU_BOZUK_RE is belge_dogrula._YER_TUTUCU_BOZUK_RE


def test_goreli_logo_ve_sablon_proje_kokunden_cozulur(tmp_path, monkeypatch):
    from docx.shared import RGBColor

    proje = tmp_path / "Şafak_Proje"
    hafiza_dir = proje / "00_HAFIZA"
    hafiza_dir.mkdir(parents=True)
    png(hafiza_dir, 300, 100, "firma_logo.png")

    sablon_yol = hafiza_dir / "kurumsal_sablon.docx"
    sdoc = Document()
    sdoc.styles["Heading 1"].font.color.rgb = RGBColor.from_string("C00000")
    sdoc.save(str(sablon_yol))

    profil_yol = hafiza_dir / "proje_profili.json"
    profil_yol.write_text(
        json.dumps(
            {
                "firma": {"unvan": "Şafak Teknoloji A.Ş."},
                "kurumsal_kimlik": {
                    "logo": "00_HAFIZA/firma_logo.png",
                    "sablon": "00_HAFIZA/kurumsal_sablon.docx",
                    "sablon_modu": "karma",
                },
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    # Baska bir calisma dizininden cagrilsa bile proje kokunden (00_HAFIZA'nin ustu) cozulmeli
    baska_cwd = tmp_path / "baska_calisma_dizini"
    baska_cwd.mkdir()
    cikti = tmp_path / "cikti_proje_koku"
    env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
    r = subprocess.run(
        [
            sys.executable,
            str(ORTAK_SCRIPTS / "render.py"),
            str(FIKSTUR / "kaynak"),
            "--cikti",
            str(cikti),
            "--profil",
            str(profil_yol),
        ],
        cwd=str(baska_cwd),
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
    )
    assert r.returncode == 0, r.stderr
    docxler = list(cikti.glob("*.docx"))
    assert len(docxler) == 1
    doc = Document(str(docxler[0]))
    en, boy = antet_logo_cm(doc)
    assert en > 0 and boy > 0
    assert str(doc.styles["Heading 1"].font.color.rgb) == "C00000"

    # expanduser (~) destegi
    sahte_ev = tmp_path / "ev"
    monkeypatch.setenv("HOME", str(sahte_ev))
    monkeypatch.setenv("USERPROFILE", str(sahte_ev))
    profil_ev = hafiza_dir / "profil_ev.json"
    profil_ev.write_text(
        json.dumps({"kurumsal_kimlik": {"logo": "~/logo.png", "sablon": "~/sablon.docx"}}),
        encoding="utf-8",
    )
    ayar = render._profil_oku(str(profil_ev))
    assert Path(ayar["logo"]) == sahte_ev / "logo.png"
    assert Path(ayar["sablon"]) == sahte_ev / "sablon.docx"


@pytest.mark.parametrize("alan,etiket", [("logo", "logo"), ("sablon", "şablon")])
def test_profilde_eksik_logo_veya_sablon_cikis_2(tmp_path, alan, etiket):
    proje = tmp_path / "proje"
    hafiza_dir = proje / "00_HAFIZA"
    hafiza_dir.mkdir(parents=True)
    profil_yol = hafiza_dir / "proje_profili.json"
    profil_yol.write_text(
        json.dumps(
            {
                "firma": {"unvan": "KuzeyBulut A.Ş."},
                "kurumsal_kimlik": {alan: f"00_HAFIZA/olmayan_{alan}.bin", "sablon_modu": "karma"},
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    cikti = tmp_path / f"cikti_{alan}"
    r = run_cli("render.py", "tests/fikstur/kaynak", "--cikti", str(cikti), "--profil", str(profil_yol))
    assert r.returncode == 2
    assert "HATA:" in r.stderr and etiket in r.stderr
    assert "Traceback" not in r.stderr
    assert not cikti.exists() or not list(cikti.glob("*.docx"))


def test_uc_haneli_ve_alt_kodlu_kaynaklar_dogrulanir_ve_basilir(tmp_path):
    kaynak = tmp_path / "kaynak"
    kaynak.mkdir()
    tl_govde = (
        "## Amaç\n\nCNC tezgahı güvenli kullanım adımlarını tanımlar.\n\n"
        "## Ön Koşullar ve KKD\n\n- Koruyucu gözlük ve çelik burunlu iş ayakkabısı giyilir.\n\n"
        "## Adımlar\n\n1. İşe başlamadan önce acil durdurma düğmesini kontrol edin.\n"
        "2. Koruyucu kapağı kapatmadan tezgahı çalıştırmayın.\n\n"
        "## Acil ve Hata Durumu\n\n- Anormal ses veya titreşimde acil durdurma düğmesine basın.\n\n"
        "## İlgili Formlar\n\n- YS-İG-LS-01 Tehlike Belirleme ve Risk Değerlendirme Tablosu.\n"
    )
    for kod, ad in (
        ("YS-İG-TL-201", "CNC Tezgahı Güvenlik Talimatı"),
        ("YS-TL-01-01", "Sunucu Odası Giriş Talimatı"),
    ):
        soz = {
            "kimlik": {
                "kurulus": "KuzeyBulut A.Ş.",
                "kod": kod,
                "ad": ad,
                "tarih": "2026-12-05",
                "hazirlayan": "İş Güvenliği Uzmanı",
                "kontrol_eden": "Üretim Müdürü",
                "onaylayan": "Genel Müdür",
            }
        }
        (kaynak / f"{kod}.json").write_text(json.dumps(soz, ensure_ascii=False), encoding="utf-8")
        (kaynak / f"{kod}.md").write_text(tl_govde, encoding="utf-8")

    assert dogrula_klasor(str(kaynak)) == {"YS-TL-01-01": [], "YS-İG-TL-201": []}

    cikti = tmp_path / "cikti"
    r = run_cli("render.py", str(kaynak), "--cikti", str(cikti))
    assert r.returncode == 0, r.stderr
    adlar = sorted(p.name for p in cikti.glob("*.docx"))
    assert adlar == [
        "YS-TL-01-01 Sunucu Odası Giriş Talimatı.docx",
        "YS-İG-TL-201 CNC Tezgahı Güvenlik Talimatı.docx",
    ]


def test_kimlik_kod_dosya_adi_uyusmazligi_ve_cikti_cakismasi(tmp_path):
    sozlesme, govde = yukle("kaynak/YS-BG-PR-03")

    # 1) Dosya adi ile kimlik.kod farkli -> K-3 ve render_bir reddetmeli
    uyusmaz = tmp_path / "uyusmaz"
    uyusmaz.mkdir()
    (uyusmaz / "YS-BG-PR-02.json").write_text(json.dumps(sozlesme, ensure_ascii=False), encoding="utf-8")
    (uyusmaz / "YS-BG-PR-02.md").write_text(govde, encoding="utf-8")
    sonuc_u = dogrula_klasor(str(uyusmaz))
    assert any("uyuşmuyor" in h for h in sonuc_u["YS-BG-PR-02"])

    with pytest.raises(ValueError, match="uyuşmuyor"):
        render_bir(str(uyusmaz / "YS-BG-PR-02.json"), str(uyusmaz / "YS-BG-PR-02.md"), str(tmp_path / "out_u"))

    r_u = run_cli("render.py", str(uyusmaz), "--cikti", str(tmp_path / "out_u_cli"))
    assert r_u.returncode == 2
    assert not (tmp_path / "out_u_cli").exists() or not list((tmp_path / "out_u_cli").glob("*.docx"))

    # 2) Iki kaynak ayni cikti dosya adini uretirse -> K-3 ve render.py reddetmeli (0 docx)
    cakisma = tmp_path / "cakisma"
    (cakisma / "alt1").mkdir(parents=True)
    (cakisma / "alt2").mkdir(parents=True)
    for alt in ("alt1", "alt2"):
        (cakisma / alt / "YS-BG-PR-03.json").write_text(
            json.dumps(sozlesme, ensure_ascii=False), encoding="utf-8"
        )
        (cakisma / alt / "YS-BG-PR-03.md").write_text(govde, encoding="utf-8")
    sonuc_c = dogrula_klasor(str(cakisma))
    assert any("çakışması" in h for hatalar in sonuc_c.values() for h in hatalar)

    cikti_c = tmp_path / "out_cakisma"
    r_c = run_cli("render.py", str(cakisma), "--cikti", str(cikti_c))
    assert r_c.returncode == 2
    assert "çakışması" in r_c.stderr
    assert not cikti_c.exists() or not list(cikti_c.rglob("*.docx"))


def test_bosluklu_tablo_yer_tutucu_dogrulanir_ve_basilir(tmp_path, monkeypatch):
    sozlesme, govde = yukle("kaynak/YS-BG-PR-03")

    # Tek basina satirda bosluklu {{ tablo:roller }} ve {{ tablo : roller }} gecer ve tabloya donusur
    for varyant in ("{{ tablo:roller }}", "{{ tablo : roller }}"):
        govde_bosluklu = govde.replace("{{tablo:roller}}", varyant)
        assert dogrula_belge(sozlesme, govde_bosluklu) == []
        j_yol = tmp_path / "YS-BG-PR-03.json"
        m_yol = tmp_path / "YS-BG-PR-03.md"
        j_yol.write_text(json.dumps(sozlesme, ensure_ascii=False), encoding="utf-8")
        m_yol.write_text(govde_bosluklu, encoding="utf-8")
        yol = render_bir(str(j_yol), str(m_yol), str(tmp_path / "out"))
        metin = tum_metin_yol(yol)
        assert "{{ tablo" not in metin and "{{tablo" not in metin
        assert "Bilgi Güvenliği Sorumlusu" in metin

    # Satir ici, tanimsiz, bos veya kapatilmamis bosluklu yer tutucular reddedilmeli
    assert any(
        "tek başına bir satırda olmalı" in h
        for h in dogrula_belge(sozlesme, govde.replace("{{tablo:roller}}", "- {{ tablo:roller }}"))
    )
    assert any(
        "tanımlı değil" in h
        for h in dogrula_belge(sozlesme, govde + "\n{{ tablo:olmayan }}\n")
    )
    assert any(
        "boş tablo yer tutucusu" in h
        for h in dogrula_belge(sozlesme, govde + "\n{{ tablo: }}\n")
    )
    assert any(
        "geçersiz veya kapatılmamış" in h
        for h in dogrula_belge(sozlesme, govde + "\n{{ tablo:roller\n")
    )

    # render.py guvencesi de bosluklu kalan yer tutucuyu yakalamali
    j_yol = tmp_path / "YS-BG-PR-03.json"
    m_yol = tmp_path / "YS-BG-PR-03.md"
    j_yol.write_text(json.dumps(sozlesme, ensure_ascii=False), encoding="utf-8")
    m_yol.write_text(govde.replace("{{tablo:roller}}", "- {{ tablo:roller }}"), encoding="utf-8")
    monkeypatch.setattr(render, "dogrula_belge", lambda *a, **kw: [])
    cikti_guvence = tmp_path / "out_guvence"
    with pytest.raises(ValueError, match=r"\{\{tablo"):
        render_bir(str(j_yol), str(m_yol), str(cikti_guvence))
    assert not cikti_guvence.exists() or not list(cikti_guvence.glob("*.docx"))


# ---------------------------------------------------------------- bilgi bekleyen belge

def _bekleyen_proje(tmp_path: Path, kodlar: tuple[str, ...]) -> tuple[Path, Path, Path]:
    """(proje, profil, kaynak). S-019 cevapsizdir; YS-PR-07 bu cevabi bekler."""
    proje = tmp_path / "proje"
    profil = Path(hafiza.profil_olustur(str(proje), "KuzeyBulut Yazılım A.Ş.", ["iso-27001"]))
    cevaplar = {s["no"]: {"durum": "cevap", "deger": "x", "kaynak": "form", "tarih": "2027-01-01"}
                for s in soru_bankasi.yukle() if s["no"] != "S-019"}
    on_bilgi.yaz_kayit(proje, {"sema_surum": "1", "cevaplar": cevaplar, "surec_listesi_onayi": "2027-01-01"})
    kaynak = tmp_path / "kaynak"
    kaynak.mkdir()
    sozlesme, _ = yukle("kaynak/YS-BG-PR-03")
    for kod in kodlar:
        sozlesme["kimlik"].update({"kod": kod, "ad": f"Belge {kod}"})
        sozlesme["ilgili_dokumanlar"] = [k for k in ("YS-BG-PR-03", "YS-PR-07") if k != kod]
        (kaynak / f"{kod}.json").write_text(json.dumps(sozlesme, ensure_ascii=False), encoding="utf-8")
        shutil.copy(FIKSTUR / "kaynak/YS-BG-PR-03.md", kaynak / f"{kod}.md")
    return proje, profil, kaynak


def _bas(kaynak: Path, profil: Path, cikti: Path) -> subprocess.CompletedProcess:
    return run_cli("render.py", str(kaynak), "--cikti", str(cikti), "--profil", str(profil))


def _baglantilar(yol: Path) -> list[str]:
    return [r.target_ref for r in Document(str(yol)).part.rels.values() if r.is_external]


def test_bekleyen_belge_atlanir_digeri_basilir(tmp_path):
    proje, profil, kaynak = _bekleyen_proje(tmp_path, ("YS-BG-PR-03", "YS-PR-07"))
    cikti = proje / "set"
    r = _bas(kaynak, profil, cikti)
    assert r.returncode == 0, r.stderr
    assert [p.name.split()[0] for p in cikti.glob("*.docx")] == ["YS-BG-PR-03"]
    assert "ATLANDI: YS-PR-07" in r.stdout and "S-019" in r.stdout and "eski kopya" not in r.stdout
    assert not any("PR-07" in b for b in _baglantilar(next(cikti.glob("*.docx"))))

    on_bilgi.cevapla(proje, "S-019", '[{"Görev": "İç denetim", "Unvan": "Kalite Müdürü"}]')
    r = _bas(kaynak, profil, cikti)
    assert r.returncode == 0 and "ATLANDI" not in r.stdout
    assert len(list(cikti.glob("*.docx"))) == 2


def test_eski_kopya_silinmez_ve_ona_baglanti_verilmez(tmp_path):
    proje, profil, kaynak = _bekleyen_proje(tmp_path, ("YS-BG-PR-03", "YS-PR-07"))
    cikti = proje / "set"
    cikti.mkdir()
    eski = cikti / "YS-PR-07 Belge YS-PR-07.docx"
    eski.write_bytes(b"eski")
    r = _bas(kaynak, profil, cikti)
    assert r.returncode == 0, r.stderr
    assert eski.read_bytes() == b"eski" and "eski kopya" in r.stdout
    assert not any("PR-07" in b for b in _baglantilar(next(cikti.glob("YS-BG-PR-03*.docx"))))


def test_hepsi_bekliyorsa_hicbir_sey_basilmaz(tmp_path):
    proje, profil, kaynak = _bekleyen_proje(tmp_path, ("YS-PR-07",))
    r = _bas(kaynak, profil, proje / "set")
    assert r.returncode == 2 and "S-019" in r.stdout and not (proje / "set").exists()


def test_bozuk_on_bilgi_render_cikis_1(tmp_path):
    proje, profil, kaynak = _bekleyen_proje(tmp_path, ("YS-BG-PR-03",))
    (proje / "00_HAFIZA" / "on_bilgi.json").write_text("{bozuk", encoding="utf-8")
    r = _bas(kaynak, profil, proje / "set")
    assert r.returncode == 1 and "Ön bilgi kaydı okunamadı" in r.stderr
    assert "Traceback" not in r.stderr and not (proje / "set").exists()


def test_profil_verilmese_de_bekleyen_belge_atlanir(tmp_path):
    proje, _, kaynak = _bekleyen_proje(tmp_path, ("YS-BG-PR-03", "YS-PR-07"))
    yeni = proje / "kaynak"
    shutil.move(str(kaynak), str(yeni))
    r = run_cli("render.py", str(yeni), "--cikti", str(proje / "set"))
    assert "ATLANDI: YS-PR-07" in r.stdout, r.stdout + r.stderr


@pytest.mark.parametrize("sure, hata", [
    ("Belirtilmemiş", True), ("belirlenmedi", True), ("-", True), ("5 yıl", False), ("Süresiz", False),
    ("BELİRTİLMEMİŞ", True), ("yok", True), ("Yok edilene kadar", False), ("Belirsiz süreli sözleşme boyunca + 10 yıl", False), ("Belirtilmedikçe 5 yıl", False), ("PR-06'ya göre", False),
])
def test_kayit_saklama_suresi_bos_sozle_gecilmez(sure, hata):
    sozlesme, govde = yukle("kaynak/YS-BG-PR-03")
    sozlesme["kayitlar"][0]["saklama_suresi"] = sure
    assert any("saklama süresi yazılmamış" in h for h in dogrula_belge(sozlesme, govde)) is hata
