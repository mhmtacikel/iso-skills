#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tetkik_plani dogrulamasi ve ortak_formlar.py'nin yillik tetkik programini doldurmasi."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from openpyxl import Workbook, load_workbook

import form_doldur
import madde_matrisi
import ortak_formlar
import taslak
from conftest import KOK

FIKSTUR = Path(__file__).parent / "fikstur" / "taslak"
PLAN = [{"surec": "SR-01", "ay": "2027-03", "tetkikci": "Destek Ekip Lideri"},
        {"surec": "SR-02", "ay": "2027-10", "tetkikci": "Bilgi Güvenliği Sorumlusu"}]


def _oku(ad: str) -> dict:
    return json.loads((FIKSTUR / ad).read_text(encoding="utf-8"))


def _surec(no: str, ad: str, sahip: str, std: str, maddeler: list[str]) -> dict:
    s = json.loads((Path(taslak.__file__).parent / "surec.ornek.json").read_text(encoding="utf-8"))
    s.update(no=no, ad=ad, sahip_rol=sahip, kart=f"YS-SK-{no[3:]}", onceki=[], sonraki=[])
    s["standart"] = [{"std": std, "maddeler": maddeler, "nasil": "Jira kaydıyla yürür."}]
    for i, k in enumerate(s["kpi"], start=1):
        k["no"] = f"KPI-{no[3:]}-{i}"
    return s


def _proje(tmp_path: Path) -> tuple[dict, dict]:
    """Iki surecli Defne projesi; surec kartlari diske yazilir."""
    profil, cevap = _oku("defne_profil.json"), _oku("defne_cevap.json")
    surecler = [_surec("SR-01", "Yazılım geliştirme", "Yazılım Ekip Lideri", "iso-27001", ["8.1", "A.8.4"]),
                _surec("SR-02", "Destek", "Destek Ekip Lideri", "iso-27001", ["7.4", "9.1"])]
    profil["surecler"] = [{a: s[a] for a in ("no", "ad", "tur", "sahip_rol", "kart")} for s in surecler]
    cevap["tetkik_plani"] = [dict(x) for x in PLAN]
    klasor = tmp_path / "00_HAFIZA" / "surecler"
    klasor.mkdir(parents=True)
    for s in surecler:
        (klasor / f"{s['no']}.json").write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")
    return profil, cevap


def _calistir(tmp_path: Path, profil: dict, cevap: dict) -> tuple[int, Path]:
    h = tmp_path / "00_HAFIZA"
    h.mkdir(exist_ok=True)
    (h / "proje_profili.json").write_text(json.dumps(profil, ensure_ascii=False), encoding="utf-8")
    (h / taslak.CEVAP_DOSYASI).write_text(json.dumps(cevap, ensure_ascii=False), encoding="utf-8")
    cikti = tmp_path / "04_Formlar"
    return ortak_formlar.main(["--profil", str(h / "proje_profili.json"), "--cikti", str(cikti)]), cikti


def _program_bas(tmp_path: Path, std: str, cikti: Path) -> Path:
    betik = KOK / "skills" / f"iso-{std}-dokuman-seti" / "scripts" / f"kayitlar_{std}.py"
    subprocess.run([sys.executable, str(betik), "--profil", str(tmp_path / "00_HAFIZA" / "proje_profili.json"),
                    "--cikti", str(cikti), "--tarih", "2026-12-28", "--hangi", "tetkik"],
                   check=True, capture_output=True)
    return next(cikti.glob("*Tetkik Programı*.xlsx"))


def _satirlar(ws) -> list[dict]:
    return [d for _, d in form_doldur.oku(ws, 4)]


@pytest.mark.parametrize("bozma, beklenen", [
    (lambda p: p.pop(), "SR-02 2027 yılında planlanmamış"),
    (lambda p: p[1].update(ay="2028-01"), "SR-02 2027 yılında planlanmamış"),
    (lambda p: p[0].update(ay="2020-03"), "2026 veya sonraki bir yılı yazın"),
    (lambda p: p[0].update(surec="SR-09"), "'SR-09' profildeki süreçlerden değil"),
    (lambda p: p[0].update(tetkikci="Baş Tetkikçi"), "profildeki unvanlardan değil"),
    (lambda p: p[0].update(ay="Mart 2027"), "YYYY-AA"),
    (lambda p: p[0].update(ay="2027-13"), "YYYY-AA"),
    (lambda p: p[0].update(tetkikci="Yazılım Ekip Lideri"), "kendi sürecini tetkik edemez"),
    (lambda p: p.clear(), "tetkik_plani"),
])
def test_uygun_olmayan_plan_reddedilir(tmp_path, capsys, bozma, beklenen):
    profil, cevap = _proje(tmp_path)
    bozma(cevap["tetkik_plani"])
    kod, cikti = _calistir(tmp_path, profil, cevap)
    assert kod == 2 and beklenen in capsys.readouterr().err and not cikti.exists()


def test_program_yili_icinde_guncellenen_cevap_tarihi_gecmis_ayi_reddetmez(tmp_path):
    profil, cevap = _proje(tmp_path)
    cevap["tarih"] = "2027-08-15"              # plan 2027-03'te basliyor
    assert not taslak.cevap_hatalari(profil, cevap, tmp_path)


def _yurutenler(tmp_path: Path, no: str, *kimler: str) -> None:
    """Surec kartinin adimlarini yurutenleri degistirir."""
    yol = tmp_path / "00_HAFIZA" / "surecler" / f"{no}.json"
    s = json.loads(yol.read_text(encoding="utf-8"))
    s["adimlar"] = [{"ad": "Adım", "kim": kim, "is": "Kaydı açar."} for kim in kimler]
    yol.write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")


def _unvanlar(profil: dict, *unvanlar: str) -> None:
    profil["roller"] = [*profil["roller"], *({"unvan": u} for u in unvanlar)]


@pytest.mark.parametrize("kim", ["Destek Ekip Lideri", "destek ekip lideri",
                                 "Yazılım Ekip Lideri ve Destek Ekip Lideri", "Genel Müdür / Destek Ekip Lideri"])
def test_surecte_adim_yuruten_unvan_o_surece_tetkikci_olamaz(tmp_path, capsys, kim):
    profil, cevap = _proje(tmp_path)
    _yurutenler(tmp_path, "SR-01", kim)
    kod, cikti = _calistir(tmp_path, profil, cevap)
    err = capsys.readouterr().err
    assert kod == 2 and not cikti.exists()
    assert "Destek Ekip Lideri SR-01 sürecini tetkik edemez: süreç kartında adım yürütüyor" in err
    assert "Uygun unvanlar:" in err and "Bilgi Güvenliği Sorumlusu" in err
    assert any("tetkik edemez" in h for h in taslak.proje_cevap_hatalari(profil, tmp_path))      # K3
    assert taslak.main(["uret", "--profil", str(tmp_path / "00_HAFIZA" / "proje_profili.json"),
                        "--kaynak", str(tmp_path / "k")]) == 2 and not (tmp_path / "k").exists()


@pytest.mark.parametrize("uzun, kisa", [("Kalite Müdür Yardımcısı", "Kalite Müdür"),
                                        ("Genel Müdür", "Müdür")])
def test_unvan_baska_unvanin_parcasiysa_eslesmez(tmp_path, uzun, kisa):
    profil, cevap = _proje(tmp_path)
    _unvanlar(profil, uzun, kisa)
    cevap["tetkik_plani"][0]["tetkikci"] = kisa
    _yurutenler(tmp_path, "SR-01", uzun)
    assert not taslak.cevap_hatalari(profil, cevap, tmp_path)
    _yurutenler(tmp_path, "SR-01", f"{uzun}, {kisa}")
    assert any("tetkik edemez" in h for h in taslak.cevap_hatalari(profil, cevap, tmp_path))


def test_kart_yoksa_yalniz_sahip_denetlenir(tmp_path):
    profil, cevap = _proje(tmp_path)
    _yurutenler(tmp_path, "SR-01", "Destek Ekip Lideri")
    (tmp_path / "00_HAFIZA" / "surecler" / "SR-01.json").unlink()
    assert not taslak.cevap_hatalari(profil, cevap, tmp_path)


def test_bozuk_kart_sessizce_atlanmaz(tmp_path):
    profil, cevap = _proje(tmp_path)
    (tmp_path / "00_HAFIZA" / "surecler" / "SR-01.json").write_text("{", encoding="utf-8")
    assert any("SR-01.json okunamadı" in h for h in taslak.cevap_hatalari(profil, cevap, tmp_path))


def test_dis_tetkikci_kabul_edilir_ve_uygun_unvan_yoksa_onerilir(tmp_path):
    profil, cevap = _proje(tmp_path)
    _yurutenler(tmp_path, "SR-01", ", ".join(r["unvan"] for r in profil["roller"]))
    assert any("Dış tetkikçi" in h for h in taslak.cevap_hatalari(profil, cevap, tmp_path))
    cevap["tetkik_plani"][0]["tetkikci"] = "Dış tetkikçi"
    assert not taslak.cevap_hatalari(profil, cevap, tmp_path)


def test_alanlar_her_surecin_uygun_tetkikcilerini_gosterir(tmp_path, capsys):
    profil, _ = _proje(tmp_path)
    _yurutenler(tmp_path, "SR-01", ", ".join(r["unvan"] for r in profil["roller"]))
    _yurutenler(tmp_path, "SR-02", "Bilgi Güvenliği Sorumlusu")
    yol = tmp_path / "00_HAFIZA" / "proje_profili.json"
    yol.write_text(json.dumps(profil, ensure_ascii=False), encoding="utf-8")
    assert taslak.main(["alanlar", "--profil", str(yol)]) == 0
    satirlar = {x.split()[0]: x for x in capsys.readouterr().out.splitlines() if x.startswith("  SR-0")}
    assert satirlar["SR-01"].endswith("uygun tetkikçi: Dış tetkikçi)")
    uygun = satirlar["SR-02"].split("uygun tetkikçi: ")[1]
    assert "Yazılım Ekip Lideri" in uygun and "Destek Ekip Lideri" not in uygun
    assert "Bilgi Güvenliği Sorumlusu" not in uygun


def test_uret_ayni_kurali_kullanir(tmp_path, capsys):
    profil, cevap = _proje(tmp_path)
    del cevap["tetkik_plani"]
    h = tmp_path / "00_HAFIZA"
    (h / "proje_profili.json").write_text(json.dumps(profil, ensure_ascii=False), encoding="utf-8")
    (h / taslak.CEVAP_DOSYASI).write_text(json.dumps(cevap, ensure_ascii=False), encoding="utf-8")
    assert taslak.main(["uret", "--profil", str(h / "proje_profili.json"), "--kaynak", str(tmp_path / "k")]) == 2
    assert "tetkik_plani" in capsys.readouterr().err and not (tmp_path / "k").exists()


def test_programsiz_projede_eksik_alan_kabul_edilir():
    profil, cevap = _oku("defne_profil.json"), _oku("defne_cevap.json")
    profil["dokumanlar"] = [d for d in profil["dokumanlar"] if d["kod"] != "YS-BG-PN-03"]
    cevap.pop("tetkik_plani", None)
    assert not taslak.cevap_hatalari(profil, cevap, FIKSTUR)


def test_alanlar_surecleri_ve_sahiplerini_ister(tmp_path, capsys):
    profil, _ = _proje(tmp_path)
    (tmp_path / "00_HAFIZA" / "proje_profili.json").write_text(json.dumps(profil, ensure_ascii=False), encoding="utf-8")
    assert taslak.main(["alanlar", "--profil", str(tmp_path / "00_HAFIZA" / "proje_profili.json")]) == 0
    out = capsys.readouterr().out
    assert "SR-01 Yazılım geliştirme (sahibi: Yazılım Ekip Lideri; uygun tetkikçi: " in out
    assert json.loads(out.split("Dosya biçimi:\n", 1)[1])["tetkik_plani"] == [{"surec": "SR-01", "ay": "", "tetkikci": ""},
                                                                            {"surec": "SR-02", "ay": "", "tetkikci": ""}]


def test_27001_programi_ve_kapsam_matrisi_dolar(tmp_path, capsys):
    profil, cevap = _proje(tmp_path)
    _, cikti = _calistir(tmp_path, profil, cevap)
    yol = _program_bas(tmp_path, "27001", cikti)
    capsys.readouterr()
    assert _calistir(tmp_path, profil, cevap)[0] == 0
    out = capsys.readouterr().out
    wb = load_workbook(yol)
    ilk, ikinci = _satirlar(wb["Tetkik Programı"])
    assert ilk["Tetkik Edilen Süreç / Birim"] == "Yazılım geliştirme"
    assert (ilk["Dönem"], ilk["Planlanan Tarih"], ilk["Tetkikçi(ler)"], ilk["Durum"]) == (
        "2027 Q1", "03.2027", "Destek Ekip Lideri", "Planlandı")
    assert ilk["Tetkik Kriteri"].startswith("ISO/IEC 27001: 8.1, A.8.4") and ilk["Kapsam"]
    assert ikinci["Dönem"] == "2027 Q4"
    assert (ilk["Tetkik No"], ikinci["Tetkik No"]) == ("T-2027-01", "T-2027-02")
    for alan in ("Gerçekleşen Tarih", "Bulgu Sayısı (Majör/Minör/Gözlem)", "Rapor No", "Tarafsızlık Beyanı"):
        assert not ilk[alan] and not ikinci[alan]
    matris = {d["Standart Maddesi / Kontrol"]: "".join(q for q in ("Q1", "Q2", "Q3", "Q4") if d[q])
              for d in _satirlar(wb["Kapsam Matrisi"])}
    assert (matris["Madde 8.1"], matris["Ek A.8"], matris["Madde 7.4"], matris["Madde 9.1"]) == ("Q1", "Q1", "Q4", "Q4")
    assert matris["Madde 4.1"] == "" and "Madde 4.1" in out


def test_dolu_programa_dokunulmaz(tmp_path, capsys):
    profil, cevap = _proje(tmp_path)
    _, cikti = _calistir(tmp_path, profil, cevap)
    yol = _program_bas(tmp_path, "27001", cikti)
    _calistir(tmp_path, profil, cevap)
    once = yol.read_bytes()
    cevap["tetkik_plani"][0]["ay"] = "2027-05"
    capsys.readouterr()
    assert _calistir(tmp_path, profil, cevap)[0] == 0
    assert yol.read_bytes() == once and "dokunulmadı" in capsys.readouterr().out


@pytest.mark.parametrize("std, surum, kod", [
    ("9001", "2026", "YS-KY-PN-05"), ("14001", "2026", "YS-ÇY-PN-05"),
    ("45001", "2018", "YS-İG-PN-06"), ("10002", "2018", "YS-MM-PN-05"),
])
def test_aylik_izgara_programi_dolar(tmp_path, capsys, std, surum, kod):
    profil, cevap = _proje(tmp_path)
    profil["standartlar"] = [{"kod": f"iso-{std}", "surum": surum, "durum": "planlandi"}]
    profil["dokumanlar"] = [{**d, "kod": kod} if d["kod"] == "YS-BG-PN-03" else d for d in profil["dokumanlar"]]
    cevap["tetkik_sorulari"] = [{**q, "madde": f"iso-{std}:7.2"} for q in cevap["tetkik_sorulari"]]
    for i, maddeler in enumerate((["8.1", "8.5.1"], ["7.4", "9.1.1"]), start=1):     # 9001 izgarasinda 8.1 satiri yok
        yol = tmp_path / "00_HAFIZA" / "surecler" / f"SR-0{i}.json"
        s = json.loads(yol.read_text(encoding="utf-8"))
        s["standart"][0].update(std=f"iso-{std}", maddeler=maddeler)
        yol.write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")
    _, cikti = _calistir(tmp_path, profil, cevap)
    yol = _program_bas(tmp_path, std, cikti)
    capsys.readouterr()
    assert _calistir(tmp_path, profil, cevap)[0] == 0
    out = capsys.readouterr().out
    satirlar = _satirlar(load_workbook(yol)["Program"])
    ilk_sutun = next(iter(satirlar[0]))
    tetkikci = next(b for b in satirlar[0] if b.startswith("Tetkikçi"))
    surec = next(d for d in satirlar if d[ilk_sutun] == "Yazılım geliştirme")
    assert (surec["Mar"], surec[tetkikci]) == ("P", "Destek Ekip Lideri") and not surec["Eki"]
    assert not any(d["Rapor No"] or d["Bulgu Sayısı"] for d in satirlar)
    assert any(d["Mar"] == "P" for d in satirlar if str(d[ilk_sutun]).startswith("8."))
    assert "sütunu olmadığı için" in out and str(satirlar[0][ilk_sutun]) in out  # "4 ..." hicbir surecte gecmiyor


def test_tetkik_no_her_yil_birden_baslar(tmp_path):
    profil, cevap = _proje(tmp_path)
    cevap["tetkik_plani"].append({"surec": "SR-01", "ay": "2028-02", "tetkikci": "Destek Ekip Lideri"})
    _, cikti = _calistir(tmp_path, profil, cevap)
    yol = _program_bas(tmp_path, "27001", cikti)
    _calistir(tmp_path, profil, cevap)
    assert [d["Tetkik No"] for d in _satirlar(load_workbook(yol)["Tetkik Programı"])] == [
        "T-2027-01", "T-2027-02", "T-2028-01"]


def test_plandaki_butun_programlar_dolar(tmp_path):
    profil, cevap = _proje(tmp_path)
    profil["dokumanlar"].append({"kod": "YS-KY-PN-05", "ad": "İç Tetkik Programı", "tur": "plan", "rev": "00",
                                 "durum": "planlandi"})
    _, cikti = _calistir(tmp_path, profil, cevap)
    ilk = _program_bas(tmp_path, "27001", cikti)
    ikinci = cikti / "YS-KY-PN-05 İç Tetkik Programı.xlsx"
    shutil.copy(ilk, ikinci)
    assert _calistir(tmp_path, profil, cevap)[0] == 0
    for yol in (ilk, ikinci):
        assert len(_satirlar(load_workbook(yol)["Tetkik Programı"])) == 2


@pytest.mark.parametrize("klasor", ["Arşiv", "99_ARSIV/2025", "04_Formlar/Eski sürümler", "05_Planlar_eski",
                                    "_to_delete/05_Planlar"])
def test_arsiv_ve_eski_klasorune_dokunulmaz(tmp_path, capsys, klasor):
    profil, cevap = _proje(tmp_path)
    _, cikti = _calistir(tmp_path, profil, cevap)
    yol = _program_bas(tmp_path, "27001", cikti)
    eski = tmp_path / klasor / yol.name
    eski.parent.mkdir(parents=True)
    shutil.move(yol, eski)
    once = eski.read_bytes()
    capsys.readouterr()
    assert _calistir(tmp_path, profil, cevap)[0] == 0
    assert eski.read_bytes() == once and "program dosyası yok" in capsys.readouterr().out


@pytest.mark.parametrize("klasor", ["Eskişehir", "Keskin Hattı"])
def test_icinde_eski_harfleri_gecen_ad_eski_sayilmaz(tmp_path, klasor):
    profil, cevap = _proje(tmp_path)
    _, cikti = _calistir(tmp_path, profil, cevap)
    yol = _program_bas(tmp_path, "27001", cikti)
    hedef = tmp_path / klasor / yol.name
    hedef.parent.mkdir()
    shutil.move(yol, hedef)
    _calistir(tmp_path, profil, cevap)
    assert len(_satirlar(load_workbook(hedef)["Tetkik Programı"])) == 2


def test_program_dosyasi_yoksa_hata_vermez(tmp_path, capsys):
    profil, cevap = _proje(tmp_path)
    assert _calistir(tmp_path, profil, cevap)[0] == 0
    out = capsys.readouterr().out
    assert "YS-BG-PN-03: program dosyası yok" in out
    assert all(x in out for x in ("'Tetkik Edilen Süreç / Birim'", "'Standart Maddesi / Kontrol'", "Planlanan Tarih"))


def _atiflar(tmp_path: Path, no: str, **std_maddeler: list[str]) -> None:
    """Surec kartinin atiflarini degistirir: iso_27001=[...], iso_9001=[...]."""
    yol = tmp_path / "00_HAFIZA" / "surecler" / f"{no}.json"
    s = json.loads(yol.read_text(encoding="utf-8"))
    s["standart"] = [{"std": k.replace("_", "-"), "maddeler": v, "nasil": "Jira kaydıyla yürür."}
                     for k, v in std_maddeler.items()]
    yol.write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")


def _doldur(tmp_path: Path, profil: dict, cevap: dict, capsys, std: str = "27001", ad: str | None = None):
    """Programi basar, doldurur; (calisma kitabi, cikti metni). ad: dosyaya verilecek baska kod."""
    _, cikti = _calistir(tmp_path, profil, cevap)
    yol = _program_bas(tmp_path, std, cikti)
    if ad:
        yol = yol.rename(yol.with_name(f"{ad} İç Tetkik Programı.xlsx"))
    capsys.readouterr()
    assert _calistir(tmp_path, profil, cevap)[0] == 0
    return load_workbook(yol), capsys.readouterr().out


def _matris(wb) -> dict[str, str]:
    return {d["Standart Maddesi / Kontrol"]: "".join(q for q in ("Q1", "Q2", "Q3", "Q4") if d[q])
            for d in _satirlar(wb["Kapsam Matrisi"])}


@pytest.mark.parametrize("kod, beklenen", [("YS-BG-PN-03", ""), ("YS-PN-03", "Q1")])
def test_programa_yalniz_kendi_standardi_sayilir(tmp_path, capsys, kod, beklenen):
    profil, cevap = _proje(tmp_path)
    profil["standartlar"].append({"kod": "iso-9001", "surum": "2026", "durum": "planlandi"})
    profil["dokumanlar"] = [{**d, "kod": kod} if d["kod"] == "YS-BG-PN-03" else d for d in profil["dokumanlar"]]
    _atiflar(tmp_path, "SR-01", iso_27001=["A.8.4"], iso_9001=["8.2.1"])
    wb, _ = _doldur(tmp_path, profil, cevap, capsys, ad=kod)
    assert _matris(wb)["Madde 8.2"] == beklenen and _matris(wb)["Ek A.8"] == "Q1"
    assert ("ISO 9001" in _satirlar(wb["Tetkik Programı"])[0]["Tetkik Kriteri"]) == bool(beklenen)


def test_bentli_atif_maddesine_sayilir(tmp_path, capsys):
    profil, cevap = _proje(tmp_path)
    _atiflar(tmp_path, "SR-01", iso_27001=["6.1.3 f"])
    wb, _ = _doldur(tmp_path, profil, cevap, capsys)
    assert _matris(wb)["Madde 6.1.3"] == "Q1"


def test_grup_satirinda_eksik_alt_maddeler_adiyla_yazilir(tmp_path, capsys):
    profil, cevap = _proje(tmp_path)
    wb, out = _doldur(tmp_path, profil, cevap, capsys)
    adlar = {m["no"]: m["ad"] for m in madde_matrisi.maddeler_yukle("iso-27001", "2022")}
    assert _matris(wb)["Ek A.8"] == "Q1"
    satir = next(x for x in out.splitlines() if "alt maddeler" in x)
    assert f"A.8.1 {adlar['A.8.1']}" in satir and f"A.8.4 {adlar['A.8.4']}" not in satir


def test_izgara_grup_satirinda_eksik_alt_maddeler_yazilir(tmp_path, capsys):
    profil, cevap = _proje(tmp_path)
    profil["standartlar"] = [{"kod": "iso-9001", "surum": "2026", "durum": "planlandi"}]
    profil["dokumanlar"] = [{**d, "kod": "YS-KY-PN-05"} if d["kod"] == "YS-BG-PN-03" else d
                            for d in profil["dokumanlar"]]
    cevap["tetkik_sorulari"] = [{**q, "madde": "iso-9001:7.2"} for q in cevap["tetkik_sorulari"]]
    for no in ("SR-01", "SR-02"):
        _atiflar(tmp_path, no, iso_9001=["4.4"])
    _, out = _doldur(tmp_path, profil, cevap, capsys, std="9001")
    adlar = {m["no"]: m["ad"] for m in madde_matrisi.maddeler_yukle("iso-9001", "2026")}
    satir = next(x for x in out.splitlines() if "alt maddeler" in x)
    assert f"4.1 {adlar['4.1']}" in satir and "4.4 " not in satir


def test_matris_yalniz_ilk_program_yilindan_dolar(tmp_path, capsys):
    profil, cevap = _proje(tmp_path)
    cevap["tetkik_plani"].append({"surec": "SR-01", "ay": "2028-05", "tetkikci": "Destek Ekip Lideri"})
    wb, out = _doldur(tmp_path, profil, cevap, capsys)
    assert _matris(wb)["Madde 8.1"] == "Q1" and "2027" in out
    assert len(_satirlar(wb["Tetkik Programı"])) == 3      # Donem yili tasir, butun satirlar yazilir


def test_izgara_sonraki_yilin_satirini_yazmaz_ve_bildirir(tmp_path, capsys):
    profil, cevap = _proje(tmp_path)
    profil["standartlar"] = [{"kod": "iso-9001", "surum": "2026", "durum": "planlandi"}]
    profil["dokumanlar"] = [{**d, "kod": "YS-KY-PN-05"} if d["kod"] == "YS-BG-PN-03" else d
                            for d in profil["dokumanlar"]]
    cevap["tetkik_sorulari"] = [{**q, "madde": "iso-9001:7.2"} for q in cevap["tetkik_sorulari"]]
    cevap["tetkik_plani"].append({"surec": "SR-01", "ay": "2028-05", "tetkikci": "Destek Ekip Lideri"})
    for no in ("SR-01", "SR-02"):
        _atiflar(tmp_path, no, iso_9001=["8.5.1"])
    wb, out = _doldur(tmp_path, profil, cevap, capsys, std="9001")
    assert not any(d["May"] for d in _satirlar(wb["Program"]))
    assert "2028" in out and "yazılmadı" in out


def test_elle_ve_tetkikten_sonra_dolacak_sutunlar_listelenir(tmp_path, capsys):
    profil, cevap = _proje(tmp_path)
    _, out = _doldur(tmp_path, profil, cevap, capsys)
    assert "elle doldurulacak sütunlar: Yöntem, Baş Tetkikçi, Raporlandığı Merci\n" in out
    assert ("tetkikten sonra dolacak: Tarafsızlık Beyanı, Gerçekleşen Tarih, "
            "Bulgu Sayısı (Majör/Minör/Gözlem), Rapor No\n") in out


def test_ingilizce_projede_programin_doldurulmadigi_yazilir(tmp_path, capsys):
    profil, cevap = _proje(tmp_path)
    profil["dil"] = "en"
    assert _calistir(tmp_path, profil, cevap)[0] == 0
    assert "YS-BG-PN-03 doldurulmadı" in capsys.readouterr().out


def test_kilitli_program_dosyasinda_onceki_notlar_gorunur(tmp_path, capsys, monkeypatch):
    profil, cevap = _proje(tmp_path)
    _, cikti = _calistir(tmp_path, profil, cevap)
    betik = KOK / "skills" / "iso-27001-dokuman-seti" / "scripts" / "kayitlar_27001.py"
    subprocess.run([sys.executable, str(betik), "--profil", str(tmp_path / "00_HAFIZA" / "proje_profili.json"),
                    "--cikti", str(cikti), "--tarih", "2026-12-28", "--hangi", "dokuman"],
                   check=True, capture_output=True)
    _program_bas(tmp_path, "27001", cikti)
    kaydet = Workbook.save

    def kilitli(wb, yol):
        if "PN-03" in str(yol):
            raise PermissionError(13, "Permission denied", str(yol))
        kaydet(wb, yol)

    monkeypatch.setattr(Workbook, "save", kilitli)
    capsys.readouterr()
    assert _calistir(tmp_path, profil, cevap)[0] == 1
    cikan = capsys.readouterr()
    assert "doküman yazıldı" in cikan.out and "tetkik yazıldı" not in cikan.out and "PN-03" in cikan.err
