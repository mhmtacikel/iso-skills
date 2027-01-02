#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ortak_formlar.py: YS-FR-02 soru listesi ve YS-FR-03 tutanak formu."""
from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest
from docx import Document
from openpyxl import load_workbook

import form_doldur
import madde_matrisi
import ortak_formlar
import taslak
from conftest import surec_kartlari_yaz

FIKSTUR = Path(__file__).parent / "fikstur" / "taslak"


def _oku(ad: str) -> dict:
    return json.loads((FIKSTUR / ad).read_text(encoding="utf-8"))


def _calistir(tmp_path: Path, profil: dict, cevap: dict) -> tuple[int, Path]:
    h = tmp_path / "00_HAFIZA"
    h.mkdir(exist_ok=True)
    (h / "proje_profili.json").write_text(json.dumps(profil, ensure_ascii=False), encoding="utf-8")
    (h / taslak.CEVAP_DOSYASI).write_text(json.dumps(cevap, ensure_ascii=False), encoding="utf-8")
    surec_kartlari_yaz(tmp_path, profil)
    cikti = tmp_path / "03_YS_DOKUMANLARI" / "04_Formlar_ve_Listeler"
    return ortak_formlar.main(["--profil", str(h / "proje_profili.json"), "--cikti", str(cikti)]), cikti


def test_her_maddenin_sorusu_var():
    banka = taslak.soru_bankasi()
    maddeler = madde_matrisi.madde_verisi()
    adlar = {m["ad"] for v in maddeler.values() for l in v["surumler"].values() for m in l if m["no"][0].isdigit()}
    assert adlar == set(banka) and all(s.endswith((".", "?")) for s in banka.values())


@pytest.mark.parametrize("firma", ["cinarli", "defne"])
def test_iki_form_uretilir_ve_surdurme_basliklari_tanir(tmp_path, firma):
    profil, cevap = _oku(f"{firma}_profil.json"), _oku(f"{firma}_cevap.json")
    kod, cikti = _calistir(tmp_path, profil, cevap)
    assert kod == 0
    wb = load_workbook(next(cikti.glob("YS-FR-02*.xlsx")))
    ws = wb["Sorular"]
    satir, basliklar = form_doldur.baslik_bul(ws, ("Soru", "Sonuç"))
    assert satir == 4 and {"Soru", "Sonuç", "Görülen Kanıt"} <= set(basliklar)
    satirlar = [d for _, d in form_doldur.oku(ws, satir)]
    assert satirlar[0]["Soru"] == cevap["tetkik_sorulari"][0]["soru"]
    assert not any(d.get("Görülen Kanıt") or d.get("Sonuç") for d in satirlar)      # yapilmamis tetkik kanit tasimaz
    plan = {d["kod"] for d in profil["dokumanlar"]}
    assert all(set(d["Doküman"].split(", ")) <= plan for d in satirlar if d.get("Doküman"))
    assert form_doldur.baslik_bul(wb["Bulgular"], ("Bulgu No", "Bulgu", "Sınıf"))[0] == 4
    d = Document(str(next(cikti.glob("YS-FR-03*.docx"))))
    metin = "\n".join(c.text for t in d.tables for r in t.rows for c in r.cells)
    assert all(r["unvan"] in metin for r in profil["roller"]) and "Karar No" in metin
    assert ("Bilgi güvenliği riskleri" in metin) == (firma == "defne")


def test_entegre_projede_ortak_madde_tek_satir():
    profil, cevap = _oku("cinarli_profil.json"), _oku("cinarli_cevap.json")
    profil["standartlar"].append({"kod": "iso-14001", "surum": "2026", "durum": "planlandi"})
    dokuz = [s for s in ortak_formlar.sorular(profil, cevap) if s[4] == "9.2"]
    assert len(dokuz) == 1 and dokuz[0][3] == "ISO 9001, ISO 14001"


def test_doldurulmus_form_ezilmez(tmp_path, capsys):
    profil, cevap = _oku("cinarli_profil.json"), _oku("cinarli_cevap.json")
    _, cikti = _calistir(tmp_path, profil, cevap)
    yol = next(cikti.glob("YS-FR-02*.xlsx"))
    once = yol.read_bytes()
    assert _calistir(tmp_path, profil, cevap)[0] == 0
    assert yol.read_bytes() == once and "korundu" in capsys.readouterr().out


@pytest.mark.parametrize("bozma, beklenen", [
    (lambda q: q.clear(), "en az 5"),
    (lambda q: q[0].update(madde="iso-9001:99"), "standartlarda yok"),
    (lambda q: q[0].update(soru="Bakımlar yapılıyor mu?", kanit="Bakım kaydı"), "geçmiyor"),
    (lambda q: q.append(copy.deepcopy(q[0])), "tekrar"),
])
def test_uygun_olmayan_soru_reddedilir(tmp_path, capsys, bozma, beklenen):
    profil, cevap = _oku("cinarli_profil.json"), _oku("cinarli_cevap.json")
    bozma(cevap["tetkik_sorulari"])
    kod, cikti = _calistir(tmp_path, profil, cevap)
    assert kod == 2 and beklenen in capsys.readouterr().err and not cikti.exists()


def _ana_liste(cikti: Path) -> list[dict]:
    ws = load_workbook(next(cikti.glob("YS-FR-05*.xlsx"))).worksheets[1]
    return [d for _, d in form_doldur.oku(ws, 4)]


@pytest.mark.parametrize("firma,std,dok", [("cinarli", "9001", "dokuman"), ("defne", "27001", "dokuman")])
def test_ana_liste_plandan_taslak_durumuyla_dolar(tmp_path, firma, std, dok):
    import subprocess
    import sys
    from conftest import KOK
    profil, cevap = _oku(f"{firma}_profil.json"), _oku(f"{firma}_cevap.json")
    _, cikti = _calistir(tmp_path, profil, cevap)
    betik = KOK / "skills" / f"iso-{std}-dokuman-seti" / "scripts" / f"kayitlar_{std}.py"
    subprocess.run([sys.executable, str(betik), "--profil", str(tmp_path / "00_HAFIZA" / "proje_profili.json"),
                    "--cikti", str(cikti), "--tarih", cevap["tarih"], "--hangi", dok], check=True, capture_output=True)
    _calistir(tmp_path, profil, cevap)
    satirlar = _ana_liste(cikti)
    kod = "Doküman Kodu" if firma == "cinarli" else "Doküman No"
    assert [d[kod] for d in satirlar] == [d["kod"] for d in profil["dokumanlar"]]
    assert {d["Durum"] for d in satirlar} == {"Taslak"}          # onaylanmamis belge yururlukte gorunmez
    assert not any(d.get("Yürürlük Tarihi") or d.get("Yayın Tarihi") for d in satirlar)
    sureler = {d[kod]: d["Saklama Süresi"] for d in satirlar}
    assert sureler["YS-FR-03"] == "10 yıl"                       # YS-PR-08 kayit tablosuyla ayni
    # ikinci calistirma kullanicinin duzenledigi listeye dokunmaz
    yol = next(cikti.glob("YS-FR-05*.xlsx"))
    wb = load_workbook(yol)
    wb.worksheets[1]["B5"].value = "Elle değişti"
    wb.save(yol)
    _calistir(tmp_path, profil, cevap)
    assert load_workbook(yol).worksheets[1]["B5"].value == "Elle değişti"


def test_her_sorunun_sureci_var():
    satirlar = ortak_formlar.sorular(_oku("cinarli_profil.json"), _oku("cinarli_cevap.json"))
    assert all(s[1] for s in satirlar)


def test_plan_klasorundeki_form_ve_surec_karti_turu(tmp_path):
    """YS-FR-01 05_Planlar klasöründeyken de künyesi dolar; süreç kartı ana listede "Form" görünmez."""
    from ys_xlsx import YSKayit
    profil, cevap = _oku("cinarli_profil.json"), _oku("cinarli_cevap.json")
    formlar, planlar = tmp_path / "set/04_Formlar_ve_Listeler", tmp_path / "set/05_Planlar"
    formlar.mkdir(parents=True), planlar.mkdir()
    k = YSKayit("Çınarlı", "YS-FR-01", "Yıllık Eğitim Planı")
    k.bilgi_sayfasi()
    k.sayfa("Plan", ["No", "Eğitim"], [["1", ""]])
    yol = planlar / "YS-FR-01 Yıllık Eğitim Planı.xlsx"
    k.kaydet(str(yol))
    ortak_formlar.formlari_tamamla(profil, cevap, str(tmp_path), str(formlar), [])
    kunye = {r[0].value: r[1].value for r in load_workbook(yol).worksheets[0].iter_rows(min_col=2, max_col=3)}
    assert kunye["Hazırlayan"] and kunye["Onaylayan"]

    profil["dokumanlar"].append({**profil["dokumanlar"][0], "kod": "YS-SK-01", "ad": "Satış Süreç Kartı"})
    turler = {x["kod"]: x["tur"] for x in ortak_formlar.ana_liste_satirlari(profil, cevap, str(tmp_path))}
    assert turler["YS-SK-01"] == "Süreç Kartı"


def test_set_disindaki_ayni_kodlu_dosyaya_dokunulmaz(tmp_path: Path):
    """Firmanin ozgun belgesi, ornekler ve baska set ust klasorde dursa da form diye acilmaz."""
    formlar = tmp_path / "set/04_Formlar_ve_Listeler"
    plan = tmp_path / "set/05_Planlar"
    for klasor in (formlar, plan, tmp_path / "set/01_MEVCUT_DOKUMANLAR", tmp_path / "set/en/04_Formlar_ve_Listeler"):
        klasor.mkdir(parents=True)
    for yol in ("01_MEVCUT_DOKUMANLAR/YS-FR-05 Eski.xlsx", "en/04_Formlar_ve_Listeler/YS-FR-05 List.xlsx"):
        (tmp_path / "set" / yol).write_bytes(b"x")
    assert ortak_formlar._form_dosyalari("YS-FR-05", str(formlar)) == []
    (plan / "YS-FR-05 Liste.xlsx").write_bytes(b"x")
    assert ortak_formlar._form_dosyalari("YS-FR-05", str(formlar)) == [str(plan / "YS-FR-05 Liste.xlsx")]


def test_ana_liste_turleri_butun_ureteclerin_acilir_listesinde_var():
    """Listede olmayan tür hücreye yazılamaz ve "Tip" boş kalır."""
    import re
    kok = Path(__file__).parents[1] / "skills"
    listeler = {y.name: re.findall(r'"Tip": \[("El Kitabı".*?)\]', y.read_text(encoding="utf-8"), re.S)
                for y in kok.glob("*/scripts/kayitlar_*.py")}
    dolu = {ad: x[0] for ad, x in listeler.items() if x}
    assert len(dolu) >= 5
    assert [ad for ad, x in dolu.items() if '"Süreç Kartı"' not in x] == []
