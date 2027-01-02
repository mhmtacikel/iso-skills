#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Soru bankasi (soru_bankasi.py + soru_bankasi.json)."""
from __future__ import annotations

import json
import re
from collections import Counter

import pytest

import hafiza
import soru_bankasi as sb
from conftest import KOK, ORTAK_SCRIPTS

STANDARTLAR = list(hafiza.STANDART_KISALTMA.values())
_FIRMA_ADI = "Firma adı (şahıs firmasıysa iş türü)"
_CEVRE_ALANLARI = ("firma.cevre_izin_sinifi", "firma.ced_karari", "firma.atik_isleme_lisansi")


def _soru(no: int = 1, **ozel) -> dict:
    return {"no": f"S-{no:03d}", "std": ["*"], "asama": "baslangic", "alan": "yonetim",
            "soru": "Firmanın tam unvanı nedir?", "neden": "Belgelerin başlığına yazılır.",
            "ornek": "Fener Eğitim A.Ş.", "tur": "metin", "secenekler": [], "sutunlar": [], "belge": "",
            "kosul": None, "profil": "firma.unvan", "dokumanlar": [], "maddeler": [], "onem": "temel", **ozel}


def _nolar(sorular: list[dict]) -> list[str]:
    return [s["no"] for s in sorular]


def test_gecerli_soru_hata_vermez():
    assert sb.dogrula([_soru(1, dokumanlar=["YS-BG-PL-01"], maddeler=["iso-9001:8.3.1"]),
                       _soru(2, tur="secenek", secenekler=["Evet", "Hayır"], yerine="S-001",
                             kosul={"soru": "S-001", "deger": ["Evet"]})]) == []


def test_yinelenen_numara():
    hatalar = sb.dogrula([_soru(1), _soru(1)])
    assert len(hatalar) == 1 and "iki kez" in hatalar[0]


@pytest.mark.parametrize("ozel, beklenen", [
    ({"no": "S-1"}, "S-001 biçiminde"),
    ({"alan": "muhasebe"}, "alan"),
    ({"tur": "liste"}, "tur"),
    ({"onem": "acil"}, "onem"),
    ({"asama": "son"}, "asama"),
    ({"std": ["iso-1"]}, "iso-1"),
    ({"std": []}, "std"),
    ({"soru": " "}, "soru boş"),
    ({"neden": ""}, "neden boş"),
    ({"tur": "secenek"}, "seçenek"),
    ({"tur": "tablo"}, "sütun"),
    ({"kosul": {"soru": "S-099", "deger": ["Evet"]}}, "S-099"),
    ({"kosul": {"soru": "S-001"}}, "kosul"),
    ({"yerine": "S-099"}, "S-099"),
    ({"yerine": "S-001"}, "kendisi"),
    ({"dokumanlar": ["YS-XX-99"]}, "YS-XX-99"),
    ({"maddeler": ["iso-9001:99.9"]}, "iso-9001:99.9"),
    ({"maddeler": ["9001 8.1"]}, "9001 8.1"),
    ({"profil": "musteri.unvan"}, "musteri"),
    ({"fazla": 1}, "fazla"),
    ({"onem": "dokuman"}, "dokumanlar boş"),
    ({"maddeler": [None]}, "maddeler metin listesi"),
    ({"dokumanlar": [123]}, "dokumanlar metin listesi"),
    ({"std": [{}]}, "std metin listesi"),
    ({"varsa": "true"}, "varsa true veya false"),
    ({"varsa": 1}, "varsa true veya false"),
])
def test_hatali_soru(ozel, beklenen):
    hatalar = sb.dogrula([{**_soru(), **ozel}])
    assert len(hatalar) == 1 and beklenen in hatalar[0], hatalar


def test_eksik_alan_ve_bozuk_girdi_cokmez():
    eksik = _soru(1)
    del eksik["onem"]
    assert any("onem" in h for h in sb.dogrula([eksik]))
    assert sb.dogrula("liste değil")
    assert sb.dogrula([None])
    assert sb.dogrula([_soru(1, std="*", kosul="S-001", dokumanlar="x", maddeler=None, profil=3, alan=["ik"])])


@pytest.mark.parametrize("std", ["iso-9001", "iso-27001", "iso-45001"])
def test_ortak_soru_her_standartta_gelir(std):
    assert _nolar(sb.sec([_soru(1), _soru(2, std=["iso-14001"])], [std], "baslangic")) == ["S-001"]


def test_ortak_soru_uc_standartta_bir_kez_gelir():
    sorular = [_soru(1), _soru(2, std=["iso-27001", "iso-9001"]), _soru(3, asama="birim")]
    assert _nolar(sb.sec(sorular, ["iso-9001", "iso-27001", "iso-45001"], "baslangic")) == ["S-001", "S-002"]


@pytest.mark.parametrize("cevaplar, gelir", [
    (None, False),
    ({}, False),
    ({"S-001": {"durum": "cevap", "deger": "Hayır"}}, False),
    ({"S-001": {"durum": "bilmiyor", "deger": "Evet"}}, False),
    ({"S-001": {"durum": "cevap", "deger": "Evet"}}, True),
])
def test_kosul(cevaplar, gelir):
    sorular = [_soru(1), _soru(2, kosul={"soru": "S-001", "deger": ["Evet"]})]
    assert ("S-002" in _nolar(sb.sec(sorular, ["iso-9001"], "baslangic", cevaplar))) is gelir


@pytest.mark.parametrize("cevaplar, gelir", [
    (None, True),
    ({"S-001": {"durum": "bilmiyor", "deger": ""}}, True),
    ({"S-001": {"durum": "yok", "deger": ""}}, False),
    ({"S-001": {"durum": "cevap", "deger": "Hayır"}}, False),
    ({"S-001": {"durum": "cevap", "deger": "Evet"}}, True),
])
def test_form_kosullu_soruyu_cevapsizken_tutar(cevaplar, gelir):
    evet = {"soru": "S-001", "deger": ["Evet"]}
    sorular = [_soru(1), _soru(2, kosul=evet), _soru(3, kosul={"soru": "S-002", "deger": ["Evet"]})]
    nolar = _nolar(sb.form_sorulari(sorular, ["iso-9001"], "baslangic", cevaplar))
    assert ("S-002" in nolar) is gelir
    assert ("S-003" in nolar) is gelir
    assert nolar == sorted(nolar)
    if not gelir:
        assert nolar == ["S-001"]


def test_form_baska_asamadaki_veya_standarttaki_kosulu_tutmaz():
    evet = {"soru": "S-001", "deger": ["Evet"]}
    assert sb.form_sorulari([_soru(1), _soru(2, asama="birim", kosul=evet)], ["iso-9001"], "birim") == []
    assert sb.form_sorulari([_soru(1, std=["iso-14001"]), _soru(2, kosul=evet)], ["iso-9001"], "baslangic") == []


def test_banka_gecerli_ve_ortak():
    sorular = sb.yukle()
    assert sb.dogrula(sorular) == []
    assert 0 < sum(s["std"] == ["*"] for s in sorular) <= 19


def test_banka_duzeltme_1():
    sorular = sb.yukle()
    banka = {s["no"]: s for s in sorular}
    nolar = _nolar(sorular)
    assert nolar[nolar.index("S-002") + 1] == "S-017" and nolar[nolar.index("S-005") + 1] == "S-018"
    assert (banka["S-017"]["profil"], banka["S-017"]["onem"]) == ("firma.nace", "temel")
    assert (banka["S-018"]["tur"], banka["S-018"]["onem"], banka["S-018"]["profil"]) == ("sayi", "yararli", "")
    assert {banka[n]["onem"] for n in ("S-007", "S-008")} == {"temel"}
    assert {banka[n]["onem"] for n in ("S-012", "S-013", "S-015", "S-016")} == {"yararli"}
    assert "Yoksa" not in banka["S-013"]["soru"]
    assert banka["S-015"]["sutunlar"] == ["Program veya sistem", "Ne için kullanılıyor", "Kim yönetiyor (unvan)"]
    assert banka["S-016"]["sutunlar"] == ["Dış firmanın yaptığı iş", _FIRMA_ADI, "Sözleşme var mı"]
    assert {banka[n]["tur"] for n in ("S-015", "S-016")} == {"tablo"}
    assert not any("iriminiz" in banka[n]["soru"] for n in ("S-015", "S-016"))
    assert "S-007" in _nolar(sb.form_sorulari(sorular, ["iso-9001"], "baslangic"))


def test_banka_temel_sorular():
    sorular = sb.yukle()
    sema = next(s for s in sorular if s["tur"] == "dosya" and "organizasyon şema" in s["soru"].lower())
    birim = next(s for s in sorular if s["sutunlar"][:1] == ["Birim"])
    assert (sema["onem"], sema["yerine"], birim["yerine"]) == ("temel", birim["no"], sema["no"])
    assert birim["sutunlar"] == ["Birim", "Bağlı olduğu birim", "Yönetici unvanı", "Kişi sayısı", "Lokasyon",
                                 "Bu birim hangi işleri yapar"]
    assert ["Sıra", "Ne yapılır", "Hangi birim", "Hangi unvan"] in [s["sutunlar"] for s in sorular]


def test_banka_profil_yollari_ornek_profilde_var():
    ornek = json.loads((ORTAK_SCRIPTS / "proje_profili.ornek.json").read_text(encoding="utf-8"))
    yollar = [s["profil"] for s in sb.yukle() if s["profil"]]
    assert "firma.unvan" in yollar
    for yol in yollar:
        if yol in _CEVRE_ALANLARI:      # ornek profil BGYS firmasi; cevre alanlari orada yok
            continue
        deger = ornek
        for parca in yol.split("."):
            assert parca in deger, yol
            deger = deger[parca]


def test_banka_profil_secenekleri_profil_dogrulamasindan_gecer():
    ornek = (ORTAK_SCRIPTS / "proje_profili.ornek.json").read_text(encoding="utf-8")
    secenekli = {s["profil"]: s["secenekler"] for s in sb.yukle() if s["profil"] and s["secenekler"]}
    assert secenekli == {
        "firma.regule": ["Evet", "Hayır"],
        "firma.cevre_izin_sinifi": list(hafiza.GECERLI_CEVRE_IZIN),
        "firma.ced_karari": list(hafiza.GECERLI_CED),
        "firma.atik_isleme_lisansi": ["Evet", "Hayır"],
        "firma.tehlike_sinifi": ["Az Tehlikeli", "Tehlikeli", "Çok Tehlikeli"],
    }
    for yol, secenekler in secenekli.items():
        for secenek in secenekler:
            profil = json.loads(ornek)
            ust, son = yol.split(".")
            profil[ust][son] = secenek == "Evet" if secenekler == ["Evet", "Hayır"] else secenek
            assert hafiza.profil_dogrula(profil) == [], (yol, secenek)


def _ilgili(sorular: list[dict], standartlar) -> list[dict]:
    return [s for s in sorular if {"*", *standartlar}.intersection(s["std"])]


@pytest.mark.parametrize("std", STANDARTLAR)
def test_banka_her_standartta_ozgu_temel_soru_ve_soru_siniri(std):
    sorular = sb.yukle()
    assert any(std in s["std"] and s["onem"] == "temel" for s in sorular)
    assert len(_ilgili(sorular, [std])) <= 40


@pytest.mark.parametrize("standartlar", [STANDARTLAR, ["iso-9001", "iso-14001", "iso-45001"]])
def test_banka_entegre_projede_alan_basina_soru_siniri(standartlar):
    birim = [s["alan"] for s in _ilgili(sb.yukle(), standartlar) if s["asama"] == "birim"]
    assert max(Counter(birim).values()) <= 25, Counter(birim)


def _set_kodlari(std: str) -> set[str]:
    """Setin dokuman listesinde gecen kodlar; 27701'de liste surum dosyalarindadir."""
    klasor = KOK / "skills" / f"{std}-dokuman-seti" / "references"
    adlar = ("surum-2019.md", "surum-2025.md") if std == "iso-27701" else ("dokuman-listesi.md",)
    return {kod for ad in adlar
            for kod in hafiza.DOKUMAN_KOD_METIN_RE.findall((klasor / ad).read_text(encoding="utf-8"))}


def test_banka_dokuman_kodlari_listelerde_gecer():
    kodlar = {std: _set_kodlari(std) for std in STANDARTLAR}
    for s in sb.yukle():
        assert s["dokumanlar"] or s["onem"] != "dokuman", s["no"]
        for kod in s["dokumanlar"]:
            if s["std"] == ["*"]:
                assert all(kod in k for k in kodlar.values()), (s["no"], kod)
            else:
                assert any(kod in kodlar[std] for std in s["std"]), (s["no"], kod)


def test_banka_dokuman_sorusunda_her_standardin_kodu_var():
    kodlar = {std: _set_kodlari(std) for std in STANDARTLAR}
    ortak = set.intersection(*kodlar.values())
    kisaltma = {std: k for k, std in hafiza.STANDART_KISALTMA.items()}
    eksik = [(s["no"], std) for s in sb.yukle() if s["onem"] == "dokuman" and s["std"] != ["*"]
             for std in s["std"]
             if not any(k in ortak or (k in kodlar[std] and hafiza.kod_coz(k)["kisaltma"] == kisaltma[std])
                        for k in s["dokumanlar"])]
    # Tek istisna S-022: iki rehber de vardiyayi zorunlu sayiyor ama vardiyaya bagli kod yalniz 45001'de;
    # projenin planinda olmayan kod kapida gosterilmez.
    assert eksik == [("S-022", "iso-9001"), ("S-022", "iso-14001")]


# (standart, gorusme-rehberi.md §1 satiri) -> satiri karsilayan sorular
ZORUNLU_SATIRLAR = {
    ("iso-9001", "1"): ["S-001", "S-002", "S-017"],
    ("iso-9001", "2"): ["S-003", "S-004", "S-020"],
    ("iso-9001", "3"): ["S-005", "S-018", "S-006", "S-022"],
    ("iso-9001", "4"): ["S-021"],
    ("iso-9001", "9"): ["S-008"],
    ("iso-14001", "1"): ["S-001", "S-002", "S-017"],
    ("iso-14001", "2"): ["S-003", "S-004", "S-042"],
    ("iso-14001", "3"): ["S-005", "S-006", "S-022"],
    ("iso-14001", "4"): ["S-032", "S-033", "S-034"],
    ("iso-14001", "9"): ["S-008"],
    ("iso-45001", "1"): ["S-001", "S-002", "S-017", "S-044"],
    ("iso-45001", "2"): ["S-003", "S-004", "S-022"],
    ("iso-45001", "3"): ["S-005", "S-018", "S-006"],
    ("iso-45001", "5"): ["S-008"],
    ("iso-22301", "1"): ["S-001", "S-002", "S-052"],
    ("iso-22301", "2"): ["S-003", "S-004"],
    ("iso-22301", "3"): ["S-005", "S-018", "S-006"],
    ("iso-22301", "5"): ["S-008"],
    ("iso-10002", "1"): ["S-001", "S-002", "S-017"],
    ("iso-10002", "2"): ["S-003", "S-004", "S-059", "S-061"],
    ("iso-10002", "3"): ["S-005", "S-018", "S-006", "S-007"],
    ("iso-10002", "10"): ["S-008"],
    ("iso-27001", "1"): ["S-001", "S-002"],
    ("iso-27001", "2"): ["S-003", "S-004", "S-068"],
    ("iso-27001", "3"): ["S-005", "S-018", "S-006"],
    ("iso-27001", "5"): ["S-008"],
    ("iso-27701", "1"): ["S-001", "S-002"],
    ("iso-27701", "2"): ["S-003", "S-004", "S-076"],
    ("iso-27701", "3"): ["S-005", "S-018", "S-006"],
    ("iso-27701", "5"): ["S-008"],
    ("iso-27701", "6"): ["S-077", "S-078"],
    ("iso-42001", "1"): ["S-001", "S-002"],
    ("iso-42001", "2"): ["S-003", "S-004", "S-086"],
    ("iso-42001", "3"): ["S-005", "S-018", "S-006", "S-087"],
    ("iso-42001", "5"): ["S-008"],
    ("iso-20000-1", "1"): ["S-001", "S-002", "S-095", "S-096"],
    ("iso-20000-1", "2"): ["S-003", "S-004", "S-096"],
    ("iso-20000-1", "3"): ["S-005", "S-018", "S-006"],
    ("iso-20000-1", "5"): ["S-008"],
    ("iso-50001", "1"): ["S-001", "S-002"],
    ("iso-50001", "2"): ["S-003", "S-004", "S-203"],
    ("iso-50001", "3"): ["S-202"],
    ("iso-50001", "5"): ["S-005", "S-018", "S-006"],
    ("iso-50001", "9"): ["S-204"],
}
_ZORUNLU_IZI = re.compile(r"Zorunlu(?! değil)|mutlaka sorulur|teyit edilmeden üretime geçilmez")


def _rehber_zorunlu_satirlari(std: str) -> set[str]:
    yol = KOK / "skills" / f"{std}-dokuman-seti" / "references" / "gorusme-rehberi.md"
    bolum = re.search(r"^## 1\..*?(?=^## )", yol.read_text(encoding="utf-8"), re.M | re.S).group(0)
    satirlar = [[h.strip() for h in x.strip().strip("|").split("|")] for x in bolum.splitlines() if x.startswith("|")]
    return {h[0] for h in satirlar if any(_ZORUNLU_IZI.search(x) for x in h)}


@pytest.mark.parametrize("std", STANDARTLAR)
def test_banka_rehberdeki_zorunlu_satirlar_karsilanir(std):
    banka = {s["no"]: s for s in sb.yukle()}
    zorunlu = _rehber_zorunlu_satirlari(std)
    # esitlik: rehberde zorunlu satir eklenir de azalir da ise tablo bilerek guncellenir
    assert zorunlu == {satir for s, satir in ZORUNLU_SATIRLAR if s == std}
    karsiliklar = [nolar for (s, _), nolar in ZORUNLU_SATIRLAR.items() if s == std]
    for nolar in karsiliklar:
        assert all(no in banka and _ilgili([banka[no]], [std]) for no in nolar), nolar
        assert any(banka[no]["onem"] == "temel" for no in nolar), nolar
    # standarda ozgu temel soru yalniz rehberde zorunlu olan bilgi icindir
    eslenen = {no for nolar in karsiliklar for no in nolar}
    assert {s["no"] for s in banka.values() if std in s["std"] and s["onem"] == "temel"} <= eslenen


def test_banka_temel_sorular_baslangicta():
    assert {s["asama"] for s in sb.yukle() if s["onem"] == "temel"} == {"baslangic"}


def test_banka_kosul_zinciri_tek_adim():
    banka = {s["no"]: s for s in sb.yukle()}
    for s in banka.values():
        if not s["kosul"]:
            continue
        k = banka[s["kosul"]["soru"]]
        assert k["kosul"] is None, s["no"]
        assert k["std"] == ["*"] or set(s["std"]) <= set(k["std"]), s["no"]
        assert k["asama"] in ("baslangic", s["asama"]), s["no"]
        assert set(s["kosul"]["deger"]) <= set(k["secenekler"]), s["no"]


def test_banka_yeni_sorular_kisa_ve_tablo_dar():
    for s in sb.yukle():
        if s["no"] > "S-018":
            assert len(s["soru"].split()) <= 25, s["no"]
            assert len(s["sutunlar"]) <= 5, s["no"]


def test_banka_kim_sorulan_sutunda_unvan_ve_vardiya_kapsam_bekletmez():
    banka = {s["no"]: s for s in sb.yukle()}
    for s in banka.values():
        assert all("unvan" in x.lower() for x in s["sutunlar"] if x.startswith("Kim ")), s["no"]
    assert not any(k.endswith("PL-00") for k in banka["S-022"]["dokumanlar"])


def test_varsa_istege_bagli_mantiksal_alan():
    assert sb.dogrula([_soru(1, varsa=True), _soru(2, varsa=False)]) == []


def test_banka_varsa_isaretleri():
    banka = {s["no"]: s for s in sb.yukle()}
    assert all(banka[n].get("varsa") is True for n in ("S-024", "S-025", "S-081"))
    assert not any(banka[n].get("varsa") for n in ("S-019", "S-027", "S-055"))


def test_banka_secenekte_noktali_virgul_yok():
    assert [s["no"] for s in sb.yukle() if any(";" in x for x in s["secenekler"])] == []


def test_banka_bagimsiz_denetim_duzeltmeleri():
    banka = {s["no"]: s for s in sb.yukle()}
    assert banka["S-070"]["secenekler"] == ["Üçü ayrı", "Deneme ve canlı ayrı", "Ayrı deneme ortamı yok"]
    assert banka["S-106"]["secenekler"] == ["Evet", "Hayır"] and banka["S-106"]["kosul"] == banka["S-070"]["kosul"]
    assert banka["S-051"]["std"] == ["iso-22301", "iso-27001", "iso-20000-1"]
    assert "bilgi güvenliği" in banka["S-051"]["soru"]
    assert banka["S-107"]["std"] == ["iso-45001"] and "ramak kala" in banka["S-107"]["soru"]
    assert not any("özet" in x.lower() for x in banka["S-107"]["sutunlar"])
    assert {banka[n]["onem"] for n in ("S-051", "S-107")} == {"yararli"}
    assert "Henüz sağlanmıyor" in banka["S-045"]["secenekler"]
    assert "Çevre İzin ve Lisans Yönetmeliği" in banka["S-032"]["soru"]
    for std, kod in (("iso-14001", "YS-ÇY-LS-04"), ("iso-45001", "YS-İG-LS-04"), ("iso-10002", "YS-MM-LS-04")):
        assert std in banka["S-027"]["std"] and kod in banka["S-027"]["dokumanlar"]
    assert banka["S-022"]["std"] == ["iso-9001", "iso-14001", "iso-45001", "iso-50001"]
    assert "YS-EN-LS-03" in banka["S-039"]["dokumanlar"]
    assert "bilgi teknolojisi" in banka["S-105"]["soru"] and "iş ve hizmet" in banka["S-052"]["soru"]
    for no in ("S-016", "S-037", "S-057", "S-061", "S-075", "S-099"):
        assert _FIRMA_ADI in banka[no]["sutunlar"], no
    for no in ("S-083", "S-091"):
        assert any("şahıs firmasıysa" in x for x in banka[no]["sutunlar"]), no


def test_banka_duzeltme_2():
    banka = {s["no"]: s for s in sb.yukle()}
    assert banka["S-013"]["tur"] == "metin"
    assert banka["S-003"]["soru"].startswith("Sertifika ")
    assert banka["S-018"]["soru"].startswith("Sertifikanın ")
    assert "Sertifikanızın" in banka["S-003"]["neden"]


def test_tablo_ornekleri_sutunlara_bolunur():
    import on_bilgi_form as fm
    sorular = json.loads((ORTAK_SCRIPTS / "soru_bankasi.json").read_text(encoding="utf-8"))["sorular"]
    assert [s["no"] for s in sorular if s["tur"] == "tablo" and not fm.ornek_satirlari(s)] == []
