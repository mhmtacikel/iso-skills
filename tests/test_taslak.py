#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""taslak.py: ortak prosedurlerin taslaktan uretimi ve firmaya ozgulluk denetimi."""
from __future__ import annotations

import copy
import json
import re
from pathlib import Path

import pytest

import belge_dogrula
import kapi
import taslak
from tutarlilik_tarama import OLCULEMEZ

FIKSTUR = Path(__file__).parent / "fikstur" / "taslak"
HAZIR = sorted(taslak.KODLAR)


def _oku(ad: str) -> dict:
    return json.loads((FIKSTUR / ad).read_text(encoding="utf-8"))


@pytest.fixture(params=["cinarli", "defne"])
def firma(request):
    return _oku(f"{request.param}_profil.json"), _oku(f"{request.param}_cevap.json")


def _proje(tmp_path: Path, profil: dict, cevap: dict) -> tuple[Path, Path]:
    h = tmp_path / "00_HAFIZA"
    h.mkdir()
    (h / "proje_profili.json").write_text(json.dumps(profil, ensure_ascii=False), encoding="utf-8")
    (h / taslak.CEVAP_DOSYASI).write_text(json.dumps(cevap, ensure_ascii=False), encoding="utf-8")
    return h / "proje_profili.json", tmp_path / "03_YS_DOKUMANLARI" / "_kaynak" / "02_Prosedurler"


def _uret(profil_yolu: Path, kaynak: Path, *ek: str) -> int:
    return taslak.main(["uret", "--profil", str(profil_yolu), "--kaynak", str(kaynak), *ek])


@pytest.mark.parametrize("kod", HAZIR)
def test_taslak_yapisi(kod):
    t, govde = taslak.taslak_oku(kod)
    uygulama = taslak._bolum(govde, "Uygulama")
    kullanilan = taslak._ALAN_RE.findall(govde)
    assert taslak._ALAN_RE.findall(uygulama)                      # Uygulama'da en az bir firmaya ozel alan
    assert sorted(kullanilan) == sorted(t["alanlar"])
    assert all({"ne", "zayif", "guclu"} <= set(a) for a in t["alanlar"].values())
    assert {e["yer"] for e in t["ekler"]} <= set(taslak._EK_RE.findall(govde))
    assert not [x for a in t["alanlar"].values() for x in OLCULEMEZ if x in taslak._duz(a["guclu"])]
    ham = govde + json.dumps(t, ensure_ascii=False)
    assert {m[1] for m in taslak._ISARET_RE.findall(ham) if m[0] == "deger"} == set(t["degerler"])
    baglar = taslak.ortak()["dokuman_baglari"]
    assert {m[1] for m in taslak._ISARET_RE.findall(ham) if m[0] == "dok"} <= set(baglar)
    assert set(t["ilgili"]) | {k["bag"] for k in t["kayitlar"]} <= set(baglar)


def test_uret_k3ten_gecer(tmp_path, firma):
    profil, cevap = firma
    yol, kaynak = _proje(tmp_path, profil, cevap)
    assert _uret(yol, kaynak) == 0
    assert sorted(p.stem for p in kaynak.glob("*.json")) == HAZIR
    assert kapi.kapi_k3(kaynak, profil) == []
    plan = {d["kod"] for d in profil["dokumanlar"]}
    for kod in HAZIR:
        metin = (kaynak / f"{kod}.md").read_text(encoding="utf-8") + (kaynak / f"{kod}.json").read_text(encoding="utf-8")
        assert not taslak.ACIK_ISARET_RE.search(metin)
        assert set(re.findall(r"YS-(?:[A-ZÇİ]{2}-)?[A-Z]{2}-\d{2}", metin)) <= plan   # planda olmayan koda atif yok


def test_iki_firmanin_ozel_metni_farkli(tmp_path):
    govdeler = []
    for ad in ("cinarli", "defne"):
        p, c = _oku(f"{ad}_profil.json"), _oku(f"{ad}_cevap.json")
        govdeler.append({k: taslak.belge_kur(p, c, k, [])[1] for k in HAZIR})
    for kod in HAZIR:
        a, b = (set(g[kod].splitlines()) - {""} for g in govdeler)
        assert len(a - b) >= len(taslak.taslak_oku(kod)[0]["alanlar"])


@pytest.mark.parametrize("std", ["iso-9001", "iso-14001", "iso-45001", "iso-27001", "iso-27701", "iso-22301",
                                 "iso-20000-1", "iso-42001", "iso-10002", "iso-50001"])
@pytest.mark.parametrize("olcek", ["mikro", "kobi"])
def test_her_standart_tek_basina_gecerli(std, olcek):
    profil, cevap = _oku("cinarli_profil.json"), _oku("cinarli_cevap.json")
    profil["standartlar"] = [{"kod": std, "surum": "2018", "durum": "planlandi"}]
    profil["olcek"] = olcek
    if olcek == "mikro":
        profil["dokumanlar"] = [d for d in profil["dokumanlar"] if d["kod"] not in ("YS-PR-03", "YS-PR-07", "YS-PR-08", "YS-PR-09")]
    hedefler, _ = taslak.plan_coz(profil)
    if olcek == "mikro":                                     # tek belge, dort konu Uygulama'da alt baslik
        egitim = ["YS-PR-03"] if std in taslak._EGITIM_STANDARTLARI else []
        assert hedefler == {"YS-PR-05": [*egitim, "YS-PR-07", "YS-PR-08", "YS-PR-09"]}
    for kod, birlesen in hedefler.items():
        s, govde = taslak.belge_kur(profil, cevap, kod, birlesen)
        assert belge_dogrula.dogrula_belge(s, govde, isg=std == "iso-45001") == []


def test_entegre_projede_butun_ekler_girer():
    profil, cevap = _oku("cinarli_profil.json"), _oku("cinarli_cevap.json")
    profil["standartlar"] = [{"kod": k, "surum": s, "durum": "planlandi"}
                             for k, s in (("iso-9001", "2026"), ("iso-14001", "2026"), ("iso-45001", "2018"))]
    s, govde = taslak.belge_kur(profil, cevap, "YS-PR-07", [])
    assert "çevre boyutu" in govde and "çalışan temsilcisi" in govde and "iadesi" in govde
    assert "Uygulanabilirlik" not in govde
    assert [m for m in s["kimlik"]["standart_maddeleri"]] == [
        "ISO 9001:2026 — 9.2", "ISO 14001:2026 — 9.2", "ISO 45001:2018 — 9.2"]
    assert belge_dogrula.dogrula_belge(s, govde, isg=True) == []


@pytest.mark.parametrize("bozma, beklenen", [
    (lambda c, t: c["alanlar"]["YS-PR-07"].update(ornekleme=""), "cevap boş"),
    (lambda c, t: c["alanlar"]["YS-PR-07"].update(ornekleme=t["guclu"]), "örnek metnin aynısı"),
    (lambda c, t: c["alanlar"]["YS-PR-07"].update(ornekleme="Tetkikçi son üç ayın 10 kaydına bakar."), "geçmiyor"),
    (lambda c, t: c["alanlar"]["YS-PR-07"].update(ornekleme="Çınarlı Hidrolik son 10 kayda bakar."), "geçmiyor"),
    (lambda c, t: c["alanlar"]["YS-PR-07"].update(ornekleme=c["alanlar"]["YS-PR-07"]["tetkik_oncelikleri"]), "ile aynı"),
    (lambda c, t: c["alanlar"]["YS-PR-07"].update(yok="x"), "böyle bir alan yok"),
    (lambda c, t: c["roller"].update(ust_yonetim="CEO"), "unvanlardan değil"),
    (lambda c, t: c.update(tarih=""), "tarih: boş"),
    (lambda c, t: c.update(degerler={"yok": 3}), "böyle bir değer yok"),
])
def test_uygun_olmayan_cevap_reddedilir(tmp_path, capsys, bozma, beklenen):
    profil, cevap = _oku("cinarli_profil.json"), _oku("cinarli_cevap.json")
    bozma(cevap, taslak.taslak_oku("YS-PR-07")[0]["alanlar"]["ornekleme"])
    yol, kaynak = _proje(tmp_path, profil, cevap)
    assert _uret(yol, kaynak) == 2
    assert beklenen in capsys.readouterr().err
    assert not kaynak.exists()


def test_k3_cevap_dosyasini_da_denetler(tmp_path):
    profil, cevap = _oku("cinarli_profil.json"), _oku("cinarli_cevap.json")
    yol, kaynak = _proje(tmp_path, profil, cevap)
    assert _uret(yol, kaynak) == 0
    cevap["alanlar"]["YS-PR-07"]["ornekleme"] = "Yeterli kayda bakılır."
    (yol.parent / taslak.CEVAP_DOSYASI).write_text(json.dumps(cevap, ensure_ascii=False), encoding="utf-8")
    assert any("ornekleme" in h for h in kapi.kapi_k3(kaynak, profil))


def test_acik_isaret_her_belgede_reddedilir():
    s, govde = taslak.belge_kur(_oku("cinarli_profil.json"), _oku("cinarli_cevap.json"), "YS-PR-07", [])
    for isaret in ("[FİRMAYA ÖZEL: ornekleme]", "{{profil:unvan}}"):
        assert any(isaret in h for h in belge_dogrula.dogrula_belge(s, govde.replace("### Tetkikin", f"{isaret}\n\n### Tetkikin", 1)))


def test_elle_degisen_kaynak_korunur(tmp_path, capsys):
    yol, kaynak = _proje(tmp_path, _oku("cinarli_profil.json"), _oku("cinarli_cevap.json"))
    assert _uret(yol, kaynak) == 0
    assert _uret(yol, kaynak) == 0                                # degismemis dosya yeniden yazilir
    md = kaynak / "YS-PR-07.md"
    md.write_text(md.read_text(encoding="utf-8") + "\nEk satır.\n", encoding="utf-8")
    capsys.readouterr()
    assert _uret(yol, kaynak) == 0
    assert "YS-PR-07: korundu" in capsys.readouterr().out and "Ek satır." in md.read_text(encoding="utf-8")
    assert _uret(yol, kaynak, "--uzerine-yaz", "YS-PR-07") == 0
    assert "Ek satır." not in md.read_text(encoding="utf-8")


def test_birlesen_belgede_uygulama_ve_roller_tek():
    profil, cevap = _oku("cinarli_profil.json"), _oku("cinarli_cevap.json")
    s, govde = taslak.belge_kur(profil, cevap, "YS-PR-05", ["YS-PR-07", "YS-PR-08", "YS-PR-09"])
    uygulama = taslak._bolum(govde, "Uygulama")
    for baslik in ("### İç Tetkik\n", "### Yönetimin Gözden Geçirmesi\n", "### Uygunsuzluk ve Düzeltici Faaliyet\n"):
        assert baslik in uygulama
    assert "kaynak hattı" in uygulama.lower() and govde.count("{{tablo:olcutler}}") == 1
    roller = [r["rol"] for r in s["roller"]]
    assert len(roller) == len(set(roller))
    assert "ISO 9001:2026 — 9.3" in s["kimlik"]["standart_maddeleri"]


def test_45001_dof_prosedurunun_baska_belgede_olmasi_soylenir():
    profil = _oku("cinarli_profil.json")
    profil["dokumanlar"] = [d for d in profil["dokumanlar"] if d["kod"] != "YS-PR-09"] + [
        {"kod": "YS-İG-PR-16", "ad": "Olay", "tur": "prosedur", "rev": "00", "durum": "planlandi"}]
    hedefler, notlar = taslak.plan_coz(profil)
    assert "YS-PR-09" not in hedefler and any("YS-İG-PR-16" in n for n in notlar)


def test_ek_bolum_ve_deger_degisikligi_govdeye_girer():
    profil, cevap = _oku("cinarli_profil.json"), _oku("cinarli_cevap.json")
    cevap["ek_bolumler"] = {"YS-PR-07": "### Müşteri tetkikleri\n\nKalite Müdürü müşteri tetkikine eşlik eder."}
    cevap["degerler"] = {"major_kapanis_gun": 20}
    s, govde = taslak.belge_kur(profil, cevap, "YS-PR-07", [])
    assert "### Müşteri tetkikleri" in taslak._bolum(govde, "Uygulama")
    assert "20 gün" in json.dumps(s["tablolar"], ensure_ascii=False)
    assert "<= 20" in [o["deger"] for o in s["olcutler"]]


def test_alanlar_bos_iskelet_basar_ve_ingilizce_projede_durur(tmp_path, capsys):
    profil = _oku("cinarli_profil.json")
    yol, _ = _proje(tmp_path, profil, {})
    assert taslak.main(["alanlar", "--profil", str(yol)]) == 0
    out = capsys.readouterr().out
    iskelet = json.loads(out.split("Dosya biçimi:\n", 1)[1])
    assert set(iskelet["alanlar"]) == set(HAZIR)
    profil["dil"] = "en"
    profil["kapsam"]["metin_en"] = "Design and production of hydraulic cylinders."
    yol.write_text(json.dumps(profil, ensure_ascii=False), encoding="utf-8")
    assert taslak.main(["alanlar", "--profil", str(yol)]) == 0
    assert "yalnız Türkçe" in capsys.readouterr().out


def _cinarli() -> tuple[dict, dict]:
    k = Path(__file__).parent / "fikstur" / "taslak"
    return tuple(json.loads((k / f"cinarli_{a}.json").read_text(encoding="utf-8")) for a in ("profil", "cevap"))


def test_hazirlayan_kendini_kontrol_edemez():
    profil, cevap = _cinarli()
    assert not taslak.cevap_hatalari(profil, cevap, Path(__file__).parent)
    cevap["kontrol_eden"] = cevap["hazirlayan"]
    assert any(h.startswith("kontrol_eden") for h in taslak.cevap_hatalari(profil, cevap, Path(__file__).parent))


@pytest.mark.parametrize("deger", [None, [], ["Olmayan Unvan"]])
def test_birim_yoneticileri_profilden_gelir(deger):
    profil, cevap = _cinarli()
    cevap["birim_yoneticileri"] = deger
    assert any(h.startswith("birim_yoneticileri") for h in taslak.cevap_hatalari(profil, cevap, Path(__file__).parent))


def test_goreli_yil_reddedilir():
    profil, cevap = _cinarli()
    cevap["alanlar"]["YS-PR-07"]["tetkik_oncelikleri"] += " Depo bu yıl ilk kez tetkik edilir."
    assert any("yılı rakamla" in h for h in taslak.cevap_hatalari(profil, cevap, Path(__file__).parent))


def test_rol_tablosunda_gercek_unvanlar_var():
    profil, cevap = _cinarli()
    for kod in taslak.KODLAR:
        roller = " ".join(r["rol"] for r in taslak.belge_kur(profil, cevap, kod, [])[0]["roller"])
        assert "Satın Alma Sorumlusu" in roller, kod


def test_belge_isteyen_is_gozetimle_yapilamaz():
    profil, cevap = _cinarli()
    assert "çalışan o işi yapmaz" in taslak.belge_kur(profil, cevap, "YS-PR-03", [])[1]
    assert "stratejik yön" in taslak.belge_kur(profil, cevap, "YS-PR-08", [])[1]
