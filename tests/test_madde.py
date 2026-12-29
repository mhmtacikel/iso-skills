#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Madde Karsilama Matrisi (YS-LS-03), madde listesi, K2/K4 kapsama denetimi."""
from __future__ import annotations

import copy
import importlib
import json
import re
from pathlib import Path

import pytest
from openpyxl import load_workbook

import denetim_paketi
import hafiza
import kapi
import madde_matrisi as mm
import tutarlilik_tarama
import ys_dil
import ys_xlsx
from conftest import KOK, ORTAK_SCRIPTS
from ys_docx import Kimlik, standart_belge
from ys_xlsx import ILK_VERI

ORNEK_SUREC = json.loads((ORTAK_SCRIPTS / "surec.ornek.json").read_text(encoding="utf-8"))
SURUMLER = [(std, surum) for std, v in mm.madde_verisi().items() for surum in v["surumler"]]


def _nolar(std: str, surum: str | None = None) -> list[str]:
    return [m["no"] for m in mm.maddeler_yukle(std, surum)]


def _profil(standartlar=("iso-9001",), dokumanlar=(), **ek) -> dict:
    return {"standartlar": [{"kod": s} for s in standartlar],
            "firma": {"unvan": "KuzeyBulut Yazılım Teknolojileri A.Ş."},
            "dokumanlar": [{"kod": k, "ad": a} for k, a in dokumanlar], **ek}


def _surec(*standart, **ek) -> dict:
    return {"no": "SR-01", "ad": "Yönetim", "sahip_rol": "Genel Müdür", "kart": "YS-SK-01", "kpi": [],
            "standart": [{"std": s, "maddeler": list(m), "nasil": "x"} for s, m in standart], **ek}


def _satir(matris: list[dict], no: str) -> dict:
    return next(x for x in matris if x["madde"] == no)


# ------------------------------------------------------------------ madde listesi

def test_dokuz_standart_vardir():
    assert set(mm.madde_verisi()) == set(hafiza.STANDART_KISALTMA.values())


@pytest.mark.parametrize("std,surum", SURUMLER)
def test_madde_kaydi_eksiksiz_ve_tekildir(std, surum):
    maddeler = mm.maddeler_yukle(std, surum)
    nolar = [m["no"] for m in maddeler]
    assert len(nolar) == len(set(nolar))
    for m in maddeler:
        assert all(m[a].strip() for a in ("no", "ad", "ad_en", "kanit", "kanit_en")), m
        assert not ys_dil.turkce_kalinti(m["ad_en"] + " " + m["kanit_en"]), m
        assert all(hafiza.kod_coz(k) for k in m["dokuman"]), m


@pytest.mark.parametrize("std,surum", [x for x in SURUMLER if x[0] != "iso-10002" and x != ("iso-27701", "2019")])
def test_madde_4_10_basliklari_tam(std, surum):
    beklenen = {f"{a}.{b}" for a, son in ((4, 4), (5, 3), (6, 2), (7, 5), (9, 3), (10, 2)) for b in range(1, son + 1)}
    ikinci = {".".join(n.split(".")[:2]) for n in _nolar(std, surum) if not n.startswith("A.")}
    assert beklenen | {"8.1"} <= ikinci


def test_kontrol_sayilari():
    def say(std, surum, onek="A."):
        return sum(n.startswith(onek) for n in _nolar(std, surum))
    assert (say("iso-27001", "2022"), say("iso-27701", "2025"), say("iso-42001", "2023")) == (93, 78, 38)
    assert (say("iso-27701", "2019"), say("iso-27701", "2019", "B.")) == (31, 18)


def test_10002_kendi_yapisi():
    nolar = _nolar("iso-10002")
    assert {f"4.{i}" for i in range(1, 16)} | {f"7.{i}" for i in range(1, 10)} | {f"8.{i}" for i in range(1, 8)} <= set(nolar)
    assert not any(n.startswith(("9.", "10.")) for n in nolar)


def test_surume_ozel_basliklar():
    def ad(std, surum, no):
        return next(m["ad"] for m in mm.maddeler_yukle(std, surum) if m["no"] == no)
    assert "iyileştirme" in ad("iso-9001", "2026", "10.1") and "iyileştirme" in ad("iso-9001", "2015", "10.3")
    assert "fırsat" in ad("iso-14001", "2026", "6.1.4").lower()
    assert "6.3" not in _nolar("iso-14001", "2015") and "6.3" in _nolar("iso-14001", "2026")
    assert "uygunsuzluk" in ad("iso-22301", "2019", "10.1").lower()
    assert ad("iso-20000-1", "2018", "8.3.2").startswith("İş ilişkileri")
    assert ad("iso-20000-1", "2018", "8.4.2").startswith("Talep")
    assert ad("iso-20000-1", "2018", "9.4").startswith("Hizmet raporla")


@pytest.mark.parametrize("std,dosya", [("iso-27001", "annex_a_93.json"), ("iso-42001", "annex_a_42001.json")])
def test_kontrol_basliklari_bildirgeyle_ayni(std, dosya):
    veri = json.loads((KOK / "skills" / f"{std}-dokuman-seti" / "assets" / dosya).read_text(encoding="utf-8"))
    bizim = {m["no"]: m["ad"] for m in mm.maddeler_yukle(std)}
    assert {f"A.{x[0]}": x[1] for x in veri} == {n: a for n, a in bizim.items() if n.startswith("A.")}


@pytest.mark.parametrize("surum,no", [("2025", "A.1.5.2"), ("2019", "A.7.5.1")])
def test_yurt_disi_aktarim_kaniti_acik_rizayi_dayanak_saymaz(surum, no):
    """6698 m.9: acik riza surekli aktarimin dayanagi olamaz, yalniz arizi aktarimda istisnadir."""
    m = next(m for m in mm.maddeler_yukle("iso-27701", surum) if m["no"] == no)
    assert "standart sözleşme" in m["kanit"] and "açık rıza" not in m["kanit"]
    assert "standard contract" in m["kanit_en"] and "explicit consent" not in m["kanit_en"]
    bildirge = (KOK / "skills" / "iso-27701-dokuman-seti" / "assets" / "kontroller_27701.json").read_text(encoding="utf-8")
    assert m["kanit"] in bildirge


def test_bilinmeyen_surum_acik_hata():
    with pytest.raises(ValueError, match="2013"):
        mm.maddeler_yukle("iso-27001", "2013")


# ------------------------------------------------------------------ matris

def test_ust_madde_alt_maddeyi_kapsar_harf_ve_bent_okunur():
    m = mm.matris_kur(_profil(), [_surec(("iso-9001", ["8.3", "8.5.1 f)", "9.2.2"]))])
    for no in ("8.3.1", "8.3.6", "8.5.1", "9.2"):
        assert _satir(m, no)["surec"] == ["SR-01 Yönetim"] and _satir(m, no)["sorumlu"] == "Genel Müdür"
    assert _satir(m, "8.5.2")["durum"] == "Karşılıksız"


@pytest.mark.parametrize("no", ["8", "9.7", "A.5"])
def test_gecersiz_veya_fazla_genis_atif_hatadir(no):
    with pytest.raises(ValueError, match="SR-01"):
        mm.matris_kur(_profil(("iso-27001",)), [_surec(("iso-27001", [no]))])


def test_projede_olmayan_standart_atfi_hatadir():
    with pytest.raises(ValueError, match="iso-14001"):
        mm.matris_kur(_profil(), [_surec(("iso-14001", ["8.1"]))])


def test_bilinmeyen_kpi_maddesi_hatadir():
    s = _surec(("iso-9001", ["8.1"]), kpi=[{"no": "KPI-01-1", "madde": ["iso-9001:9.1.9"]}])
    with pytest.raises(ValueError, match="KPI-01-1"):
        mm.matris_kur(_profil(), [s])


def test_dokuman_varsayilan_eslemesi_ve_ek_maddeler():
    p = _profil(("iso-27001",), [("YS-PR-07", "İç Tetkik"), ("YS-EK-01", "BGYS El Kitabı")])
    p["dokumanlar"][1]["maddeler"] = ["iso-27001:5.1"]
    m = mm.matris_kur(p, [])
    assert _satir(m, "9.2")["dokuman"] == ["YS-PR-07 İç Tetkik"]
    assert _satir(m, "5.1")["dokuman"] == ["YS-EK-01 BGYS El Kitabı"]


def test_madde_kaydindaki_yer_bolumle_yazilir():
    p = _profil(("iso-27001",), [("YS-EK-01", "BGYS El Kitabı")],
                madde_kaydi=[{"madde": "iso-27001:7.4", "yer": [{"kod": "YS-EK-01", "bolum": "6. İletişim"}]}])
    assert _satir(mm.matris_kur(p, []), "7.4")["dokuman"] == ["YS-EK-01 BGYS El Kitabı (6. İletişim)"]


def test_plandaki_olmayan_dokumana_yer_hatadir():
    p = _profil(("iso-27001",), madde_kaydi=[{"madde": "iso-27001:7.4", "yer": [{"kod": "YS-EK-01"}]}])
    with pytest.raises(ValueError, match="YS-EK-01"):
        mm.matris_kur(p, [])


@pytest.mark.parametrize("kayit,durum", [
    ({}, "Planlandı"),
    ({"kanit": "Tetkik raporu"}, "Kısmen"),
    ({"kanit": "Tetkik raporu", "kanit_tarihi": "2026-11-02", "eksik": "Program yok"}, "Kısmen"),
    ({"kanit_tarihi": "2026-11-02"}, "Planlandı"),
    ({"kanit": "Tetkik raporu", "kanit_tarihi": "2999-01-01"}, "Kısmen"),
    ({"kanit": "Tetkik raporu", "kanit_tarihi": "2026-11-02"}, "Uygulanıyor"),
])
def test_durum_kurali(kayit, durum):
    p = _profil(("iso-27001",), [("YS-PR-07", "İç Tetkik")], madde_kaydi=[{"madde": "iso-27001:9.2", **kayit}])
    assert _satir(mm.matris_kur(p, []), "9.2")["durum"] == durum


def test_kanit_tek_basina_karsilama_sayilmaz():
    p = _profil(("iso-27001",), madde_kaydi=[{"madde": "iso-27001:9.2", "kanit": "x", "kanit_tarihi": "2026-11-02"}])
    assert _satir(mm.matris_kur(p, []), "9.2")["durum"] == "Karşılıksız"


def test_gerekceli_haric_kontrol_ve_9001_maddesi():
    p = _profil(("iso-27001", "iso-9001"), madde_kaydi=[
        {"madde": "iso-27001:A.7.9", "haric_gerekce": "Kuruluş dışına cihaz çıkarılmıyor."},
        {"madde": "iso-9001:8.3", "haric_gerekce": "Tasarım yapılmıyor."}])
    m = mm.matris_kur(p, [])
    assert _satir(m, "A.7.9")["durum"] == "Uygulanamaz" and _satir(m, "8.3.4")["durum"] == "Uygulanamaz"
    assert not any("A.7.9" in x or "8.3.4" in x for x in mm.karsiliksizlar(m))
    assert _satir(m, "A.7.9")["haric_gerekce"] == "Kuruluş dışına cihaz çıkarılmıyor."


@pytest.mark.parametrize("madde", ["iso-27001:9.2", "iso-9001:9.2"])
def test_haric_tutulamayan_madde_hatadir(madde):
    p = _profil((madde.split(":")[0],), madde_kaydi=[{"madde": madde, "haric_gerekce": "Yapılmıyor."}])
    with pytest.raises(ValueError, match="hariç tutulamaz"):
        mm.matris_kur(p, [])


def test_profil_madde_kaydi_dogrulanir():
    temel = _profil()
    for bozuk in ({"madde": "9.2"}, {"madde": "iso-9001:9.2", "kanit_tarihi": "02.11.2026"},
                  {"madde": "iso-9001:9.2", "yer": [{"kod": "ABC"}]}, {"madde": "iso-9001:9.2", "sorumlus": "x"}, "x"):
        assert any("madde_kaydi[0]" in h for h in hafiza.profil_dogrula({**temel, "madde_kaydi": [bozuk]})), bozuk
    iyi = {"madde": "iso-9001:9.2", "kanit": "x", "kanit_tarihi": "2026-11-02", "yer": [{"kod": "YS-EK-01", "bolum": "3"}]}
    assert not any("madde_kaydi" in h for h in hafiza.profil_dogrula({**temel, "madde_kaydi": [iyi]}))


# ------------------------------------------------------------------ dosya

@pytest.mark.parametrize("dil", ["tr", "en"])
def test_dosya_uretilir(tmp_path, dil):
    p = _profil(("iso-9001", "iso-27001"), [("YS-PR-07", "Internal Audit" if dil == "en" else "İç Tetkik")], dil=dil,
                madde_kaydi=[{"madde": "iso-9001:8.3", "haric_gerekce": "No design work." if dil == "en" else "Yok."}])
    matris = mm.matris_kur(p, [])
    yol = mm.uret(p, matris, str(tmp_path / "m.xlsx"), tarih="2026-12-24")
    wb = load_workbook(yol)
    ortak = mm.grupla(matris)[0]
    assert wb.worksheets[1].max_row == ILK_VERI + len(ortak) - 1      # ortak madde tek satir
    assert wb.worksheets[2].max_row == ILK_VERI + 93 - 1              # Ek A kontrolleri ayri sayfada
    metin = " ".join(str(c.value) for w in wb for r in w.iter_rows() for c in r if c.value)
    assert "YS-LS-03" in metin
    if dil == "en":
        assert not ys_dil.turkce_kalinti(metin, ["KuzeyBulut Yazılım Teknolojileri A.Ş."])
        assert "Not covered" in metin
    else:
        assert "Karşılıksız" in metin


# ------------------------------------------------------------------ kapilar

def _proje(tmp_path: Path, *, haric: bool = False, eksik: tuple[str, ...] = ()) -> tuple[Path, dict]:
    """ISO 9001 projesi: tek surec, eksik verilenler disinda butun maddeleri kapsar."""
    yol = Path(hafiza.profil_olustur(str(tmp_path), "KuzeyBulut Yazılım Teknolojileri A.Ş.", ["iso-9001"]))
    p = hafiza.profil_oku(yol)
    p["kapsam"] = {"metin": "Yazılım geliştirme.", "onay_tarihi": "2026-12-01"}
    p["onaylar"]["plan"] = "2026-12-02"
    p["dokumanlar"] = [{"kod": "YS-SK-01", "ad": "Süreç Kartı"}]
    s = copy.deepcopy(ORNEK_SUREC)
    std = [{"std": "iso-9001", "maddeler": [n for n in _nolar("iso-9001") if n not in eksik], "nasil": "x"}]
    s.update(standart=std, onceki=[], sonraki=[])
    for k in s["kpi"]:
        k["madde"] = ["iso-9001:9.1.1"]
    p["surecler"] = [{a: s[a] for a in ("no", "ad", "tur", "sahip_rol", "kart")}]
    p["dokumanlar"] = [{"kod": s["kart"], "ad": s["ad"]}]
    if haric:
        p["madde_kaydi"] = [{"madde": f"iso-9001:{n}", "haric_gerekce": "Tasarım yapılmıyor."} for n in eksik]
    hafiza.profil_yaz(yol, p)
    klasor = tmp_path / "00_HAFIZA" / "surecler"
    klasor.mkdir(exist_ok=True)
    (klasor / f"{s['no']}.json").write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")
    return yol, p


def test_k2_tam_kapsama_gecer(tmp_path):
    _, p = _proje(tmp_path)
    assert kapi.kapi_k2(p, tmp_path) == []


def test_k2_karsiliksiz_maddede_durur_gerekceli_haricle_gecer(tmp_path):
    _, p = _proje(tmp_path / "a", eksik=("8.3.4", "9.2"))
    ret = kapi.kapi_k2(p, tmp_path / "a")
    assert len(ret) == 2 and any("8.3.4" in x for x in ret) and any("9.2" in x for x in ret)
    _, p = _proje(tmp_path / "b", eksik=("8.3.4",), haric=True)
    assert kapi.kapi_k2(p, tmp_path / "b") == []


def test_k2_kpisiz_surecte_durur(tmp_path):
    _, p = _proje(tmp_path)
    dosya = next((tmp_path / "00_HAFIZA" / "surecler").glob("*.json"))
    s = json.loads(dosya.read_text(encoding="utf-8"))
    dosya.write_text(json.dumps({**s, "kpi": []}, ensure_ascii=False), encoding="utf-8")
    assert any("kpi" in x for x in kapi.kapi_k2(p, tmp_path))


def test_eski_proje_k2den_gecer_ve_uyarir(tmp_path, capsys):
    yol, p = _proje(tmp_path)
    del p["surecler"]
    hafiza.profil_yaz(yol, p)
    assert kapi.main(["K2", "--profil", str(yol)]) == 0
    assert "UYARI" in capsys.readouterr().err


def _belge(klasor: Path, kod: str, ad: str, basliklar=("1. Amaç",), paragraf="Metin.") -> Path:
    klasor.mkdir(parents=True, exist_ok=True)
    k = Kimlik(kurulus="KuzeyBulut", ad=ad, kod=kod, sistem="KYS", standart="ISO 9001:2026", tarih="2026-12-05",
               hazirlayan="Kalite Sorumlusu", onaylayan="Genel Müdür")
    d = standart_belge(k, [x for b in basliklar for x in (("h1", b), ("p", paragraf))])
    hedef = klasor / k.dosya_adi()
    d.kaydet(str(hedef))
    return hedef


def test_k4_atif_verilen_dokuman_ve_bolumu_arar(tmp_path):
    _, p = _proje(tmp_path)
    p["dokumanlar"] += [{"kod": "YS-EK-01", "ad": "El Kitabı"}, {"kod": "YS-PR-07", "ad": "İç Tetkik"}]
    p["madde_kaydi"] = [{"madde": "iso-9001:5.1", "yer": [{"kod": "YS-EK-01", "bolum": "Liderlik"}]},
                        {"madde": "iso-9001:7.4", "yer": [{"kod": "YS-EK-01", "bolum": "9"}]}]
    sett = tmp_path / "set"
    _belge(sett, p["surecler"][0]["kart"], p["surecler"][0]["ad"])
    _belge(sett, "YS-EK-01", "El Kitabı", ("1. Amaç", "2. Liderlik ve taahhüt"))
    ret = [x for x in kapi.kapi_k4(sett, p, tmp_path) if x.startswith("madde")]
    assert len(ret) == 2
    assert any("YS-PR-07" in x for x in ret) and any("YS-EK-01" in x and "'9'" in x for x in ret)


# ------------------------------------------------------------------ tarama

def _kategori(sonuc: dict, no: int) -> list[str]:
    return [x for k, v in sonuc["bloker"].items() if k.startswith(f"{no} ") for x in v]


def test_kirik_kopru_blokerdir(tmp_path):
    from ys_docx import YSBelge
    hedef = _belge(tmp_path, "YS-PR-07", "İç Tetkik")
    k = Kimlik(kurulus="KuzeyBulut", ad="El Kitabı", kod="YS-EK-01", sistem="KYS", tarih="2026-12-05")
    d = YSBelge(k)
    d.kopru("YS-PR-07 İç Tetkik", hedef.name)
    d.kopru("Site", "https://example.com")
    d.kopru("Kayıp", "alt/yok.docx")
    d.kopru("Mutlak", "C:/baska/yok.docx")
    d.kaydet(str(tmp_path / k.dosya_adi()))
    bulgu = _kategori(tutarlilik_tarama.tara(str(tmp_path)), 21)
    assert len(bulgu) == 2 and any("alt/yok.docx" in x for x in bulgu) and any("C:/baska" in x for x in bulgu)


def test_kod_ad_uyusmazligi_blokerdir(tmp_path):
    _belge(tmp_path, "YS-KV-PR-05", "Veri Kalitesi Prosedürü")
    _belge(tmp_path, "YS-KY-PR-05", "Dış Kaynak Kontrolü", paragraf="Ayrıntı YS-KY-PR-05 Veri Kalitesi Prosedürü içindedir.")
    _belge(tmp_path, "YS-PR-07", "İç Tetkik", paragraf="YS-KV-PR-05 Veri Kalitesi Prosedürü ve YS-KY-PR-05 uyarınca yürütülür.")
    bulgu = _kategori(tutarlilik_tarama.tara(str(tmp_path)), 22)
    assert len(bulgu) == 1 and "YS-KV-PR-05" in bulgu[0]


def test_dosya_adi_plandaki_baska_dokumanin_adiysa_blokerdir(tmp_path):
    _belge(tmp_path, "YS-KY-PR-05", "Veri Kalitesi Prosedürü")
    p = _profil(("iso-9001",), [("YS-KV-PR-05", "Veri Kalitesi Prosedürü"), ("YS-KY-PR-05", "Dış Kaynak Kontrolü")])
    assert len(_kategori(tutarlilik_tarama.tara(str(tmp_path), tutarlilik_tarama.profilden_sozluk(p)), 22)) == 1


@pytest.mark.parametrize("std,no", [("27001", "A.7.9"), ("27701", "A.1.3.11"), ("42001", "A.9.4")])
def test_haric_kaydi_uygulanabilirlik_bildirgesine_gecer(tmp_path, monkeypatch, std, no):
    klasor = KOK / "skills" / f"iso-{std}-dokuman-seti" / "scripts"
    monkeypatch.syspath_prepend(str(klasor))
    uretec = importlib.import_module(f"kayitlar_{std}")
    p = _profil((f"iso-{std}",), madde_kaydi=[{"madde": f"iso-{std}:{no}", "haric_gerekce": "Yapılmıyor."}])
    yol = str(tmp_path / "soa.xlsx")
    uretec.soa({"kurulus": "KuzeyBulut", "tarih": "2026-12-24", "profil": p}, yol)
    satir = next(r for w in load_workbook(yol) for r in w.iter_rows(values_only=True) if r[0] == no)
    assert "H" in satir and "Yapılmıyor." in satir


@pytest.mark.parametrize("std,no", [("27001", "A.7.4"), ("27701", "A.3.22"), ("42001", "A.4.5")])
def test_firmanin_tuttugu_kayit_matris_ve_bildirgeye_gecer(tmp_path, monkeypatch, std, no):
    """Genel kanit ornegi firmada olmayan bir kaydi (kamera, MDM, GPU) isteyebilir; profildeki metin onun yerine gecer."""
    kod, kayit = f"iso-{std}", [{"madde": f"iso-{std}:{no}", "beklenen_kanit": "Aylık ofis kontrol kaydı"}]
    p = _profil((kod,), madde_kaydi=kayit, surecler=[{"no": "SR-01"}])
    satir = _satir(mm.matris_kur(p, [_surec((kod, [no]))]), no)
    assert satir["beklenen_kanit"] == satir["beklenen_kanit_en"] == "Aylık ofis kontrol kaydı"
    assert satir["durum"] == "Planlandı"      # beklenen kanit, var olan kanit sayilmaz
    assert hafiza._madde_kaydi_hatalari(kayit) == []
    monkeypatch.setattr(mm.surec, "surecleri_yukle", lambda *a, **k: [_surec((kod, [no]))])
    monkeypatch.syspath_prepend(str(KOK / "skills" / f"iso-{std}-dokuman-seti" / "scripts"))
    yol = str(tmp_path / "soa.xlsx")
    importlib.import_module(f"kayitlar_{std}").soa({"kurulus": "KuzeyBulut", "tarih": "2026-12-24", "profil": p, "proje_koku": str(tmp_path)}, yol)
    bildirge = next(r for w in load_workbook(yol) for r in w.iter_rows(values_only=True) if r[0] == no)
    assert "Aylık ofis kontrol kaydı" in bildirge and "Planlandı" in bildirge


@pytest.mark.parametrize("dil", ["tr", "en"])
def test_matris_dosyasi_taramadan_gecer(tmp_path, dil):
    p = _profil(list(mm.madde_verisi()), dil=dil)
    ad = f"YS-LS-03 {mm.belge_adi(mm.madde_verisi())}.xlsx"
    ad = ys_xlsx.dosya_adi(ad, dil)
    mm.uret(p, mm.matris_kur(p, []), str(tmp_path / ad), tarih="2026-12-24")
    sozluk = {**tutarlilik_tarama.profilden_sozluk(p), "dil_istisnalari": ["KuzeyBulut Yazılım Teknolojileri A.Ş."]}
    assert tutarlilik_tarama.tara(str(tmp_path), sozluk)["bloker"] == {}


def test_denetim_paketi_madde_ozetini_verir(tmp_path):
    yol, _ = _proje(tmp_path, eksik=("9.2",))
    sett = tmp_path / "set"
    sett.mkdir()
    metin = Path(denetim_paketi.hazirla(sett, yol)).read_text(encoding="utf-8")
    assert "Madde karşılama özeti" in metin and "ISO 9001:2026 9.2" in metin
    assert re.search(r"\| ISO 9001:2026 \| 0 \| 0 \| 51 \| 1 \| 0 \|", metin)


# ------------------------------------------------------------------ Ek A disindan secilen onlem

EK_ONLEM = {"std": "iso-27701", "ad": "Sağlık ifadesinin gönderilmeden önce maskelenmesi", "gerekce": "R-KV-005 numaralı riskin işlenmesi",
            "risk": "R-KV-005", "dokuman": ["YS-KV-PR-03"], "sorumlu": "Teknoloji Sorumlusu", "beklenen_kanit": "Maskeleme denemesinin sonucu"}


def test_ek_a_disindaki_onlem_matrise_girer():
    p = _profil(("iso-27701",), [("YS-KV-PR-03", "Etki Değerlendirmesi")], ek_onlemler=[EK_ONLEM])
    satir = mm.matris_kur(p, [])[-1]
    assert (satir["madde"], satir["ad"], satir["durum"]) == ("Diğer-1", EK_ONLEM["ad"], "Planlandı")
    assert satir["dokuman"] == ["YS-KV-PR-03 Etki Değerlendirmesi"] and satir["beklenen_kanit"] == EK_ONLEM["beklenen_kanit"]
    assert mm.matris_kur({**p, "dil": "en"}, [])[-1]["madde"] == "Other-1"


def test_ek_onlemin_dokumani_planda_yoksa_hatadir():
    with pytest.raises(ValueError, match="YS-KV-PR-03"):
        mm.matris_kur(_profil(("iso-27701",), ek_onlemler=[EK_ONLEM]), [])


@pytest.mark.parametrize("std", ["27001", "27701", "42001"])
def test_ek_onlem_bildirgeye_girer(tmp_path, monkeypatch, std):
    monkeypatch.syspath_prepend(str(KOK / "skills" / f"iso-{std}-dokuman-seti" / "scripts"))
    p = _profil((f"iso-{std}",), [("YS-KV-PR-03", "Etki Değerlendirmesi")], ek_onlemler=[{**EK_ONLEM, "std": f"iso-{std}"}])
    yol = str(tmp_path / "soa.xlsx")
    importlib.import_module(f"kayitlar_{std}").soa({"kurulus": "KuzeyBulut", "tarih": "2026-12-24", "profil": p}, yol)
    satir = next(r for r in load_workbook(yol)[f"{std} Ek A"].iter_rows(values_only=True) if r[0] == "Diğer-1")
    assert {EK_ONLEM["ad"], "E", EK_ONLEM["gerekce"], "Planlandı", "Teknoloji Sorumlusu", EK_ONLEM["beklenen_kanit"]} <= set(satir)


def test_profil_ek_onlemler_dogrulanir():
    for bozuk in ({**EK_ONLEM, "std": "iso-9001"}, {**EK_ONLEM, "ad": ""}, {**EK_ONLEM, "dokuman": ["ABC"]}, {**EK_ONLEM, "sorumlus": "x"},
                  {**EK_ONLEM, "gerekce": ""}, "x"):
        assert any("ek_onlemler[0]" in h for h in hafiza.profil_dogrula({**_profil(), "ek_onlemler": [bozuk]})), bozuk
    assert not any("ek_onlemler" in h for h in hafiza.profil_dogrula({**_profil(), "ek_onlemler": [EK_ONLEM]}))


def test_haric_kontrolde_dokuman_gorunmez():
    p = _profil(("iso-27001",), [("YS-PR-10", "Tedarikçi")], madde_kaydi=[{"madde": "iso-27001:A.5.19", "haric_gerekce": "Tedarikçi yok."}])
    p["dokumanlar"][0]["maddeler"] = ["iso-27001:A.5.19"]
    satir = _satir(mm.matris_kur(p, []), "A.5.19")
    assert satir["durum"] == "Uygulanamaz" and satir["dokuman"] == satir["yerler"] == []


def test_surec_kaydi_yalniz_kendi_maddesinde_kanittir():
    s = _surec(("iso-9001", ["8.6", "8.7"]), kanitlar=[
        {"kayit": "Yoklama kaydı", "yer": "Fener", "saklama": "2 yıl", "maddeler": ["iso-9001:8.6"]}, {"kayit": "Ders listesi", "yer": "Jira", "saklama": "5 yıl"}])
    m = mm.matris_kur(_profil(), [s])
    assert _satir(m, "8.6")["kanitlar"] == ["Yoklama kaydı: Fener"] and _satir(m, "8.7")["kanitlar"] == []
    s["kanitlar"][0]["maddeler"] = ["iso-9001:99.9"]
    with pytest.raises(ValueError, match="99.9"):
        mm.matris_kur(_profil(), [s])
