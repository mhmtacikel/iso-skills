#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GAP analizi: taslak, dogrulama, tablo, rapor ve plana aktarma (kurgusal firma)."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from docx import Document
from openpyxl import load_workbook

import gap_analizi as ga
import hafiza
import madde_matrisi
import on_bilgi as ob
import soru_bankasi

UNVAN = "Ardıç Metal Sanayi A.Ş."
GORULDU, BEYAN = "belge görüldü", "firma beyanı"


def _soru(no: str, std: list[str], tur: str, metin: str, maddeler: list[str]) -> dict:
    return {"no": no, "std": std, "asama": "birim", "alan": "yonetim", "soru": metin, "neden": "Deneme.",
            "ornek": "", "tur": tur, "secenekler": ["Evet", "Hayır"] if tur == "secenek" else [],
            "sutunlar": ["Görev"] if tur == "tablo" else [], "belge": "", "kosul": None, "profil": "",
            "dokumanlar": [], "maddeler": maddeler, "onem": "yararli"}


SORULAR = [
    _soru("S-901", ["*"], "tablo", "Yönetim görevlerini hangi unvanlar yürütür?",
          ["iso-9001:5.3", "iso-27001:5.3"]),
    _soru("S-902", ["iso-27001"], "tablo", "Yedekleme nasıl yapılıyor?", ["iso-27001:A.8.13"]),
    _soru("S-903", ["iso-27001"], "secenek", "Uzaktan çalışma var mı?", ["iso-27001:4.3"]),
]


@pytest.fixture(autouse=True)
def banka(monkeypatch):
    """Banka degistikce testler degismesin."""
    monkeypatch.setattr(soru_bankasi, "yukle", lambda: list(SORULAR))


def _proje(tmp_path: Path, *stdler: str) -> Path:
    hafiza.profil_olustur(tmp_path, UNVAN, list(stdler))
    return tmp_path


@pytest.fixture
def proje(tmp_path: Path) -> Path:
    return _proje(tmp_path, "iso-27001")


def profil(proje: Path) -> dict:
    return hafiza.profil_oku(proje / "00_HAFIZA" / "proje_profili.json")


def profil_yaz(proje: Path, p: dict) -> None:
    hafiza.profil_yaz(proje / "00_HAFIZA" / "proje_profili.json", p)


def belge(dosya: str, maddeler: list[str], karar: str = "Koru", okundu: bool = True, **ek) -> dict:
    return {"dosya": dosya, "kod": "", "maddeler": maddeler, "karar": karar, "gerekce": "", "yeni_kod": "",
            "oncelik": "", "okundu": okundu, **ek}


def belgeler(proje: Path, *liste: dict) -> None:
    (proje / "00_HAFIZA" / "mevcut_belgeler.json").write_text(json.dumps(list(liste), ensure_ascii=False),
                                                             encoding="utf-8")


def cevaplar(proje: Path, **c: str) -> None:
    """cevaplar(S_901="cevap") -> on_bilgi.json."""
    kayit = {no.replace("_", "-"): {"durum": durum, "deger": [{"Görev": "Genel Müdür"}] if durum == "cevap" else None,
                                    "kaynak": "form", "tarih": "2027-01-02"} for no, durum in c.items()}
    ob.yaz_kayit(proje, {"sema_surum": "1", "cevaplar": kayit})


def sozluk(satirlar: list[dict]) -> dict:
    return {(s["std"], s["madde"]): s for s in satirlar}


def json_oku(proje: Path) -> list[dict]:
    return json.loads((proje / "00_HAFIZA" / "gap.json").read_text(encoding="utf-8"))


def json_yaz(proje: Path, satirlar: list[dict]) -> None:
    (proje / "00_HAFIZA" / "gap.json").write_text(json.dumps(satirlar, ensure_ascii=False), encoding="utf-8")


def degistir(proje: Path, madde: str, **alanlar) -> None:
    satirlar = json_oku(proje)
    next(s for s in satirlar if s["madde"] == madde).update(alanlar)
    json_yaz(proje, satirlar)


# ---------------------------------------------------------------- taslak

def test_satir_sayisi_madde_sayisina_esit(proje):
    satirlar = ga.taslak(proje)
    assert len(satirlar) == len(madde_matrisi.maddeler_yukle("iso-27001", "2022")) == 118
    assert json_oku(proje) == satirlar
    assert {s["durum"] for s in satirlar} == {"Değerlendirilmedi"}
    assert {s["dayanak"] for s in satirlar} == {""}
    assert {s["oncelik"] for s in satirlar} == {""}
    for alan in ("std", "madde", "ad", "durum", "dayanak", "kanit", "eksik", "yapilacak", "dokuman", "oncelik",
                 "sorumlu", "gerekce", "elle"):
        assert all(alan in s for s in satirlar), alan
    assert sozluk(satirlar)["iso-27001", "A.5.1"]["dokuman"] == ["YS-BG-PL-01"]
    assert ga.dogrula(satirlar) == []


def test_belge_kararlari(proje):
    belgeler(proje,
             belge("Politika.docx", ["iso-27001:5.2"], "Koru"),
             belge("Risk.docx", ["iso-27001:6.1.2"], "Revize et", gerekce="Ölçüt yok"),
             belge("Tetkik.docx", ["iso-27001:9.2"], "Birleştir", yeni_kod="YS-PR-07"),
             belge("Eski.docx", ["iso-27001:9.3"], "İptal önerisi"),
             belge("Bozuk.doc", ["iso-27001:7.2"], "Koru", okundu=False),
             belge("Rol A.docx", ["iso-27001:5.3"], "Koru"),
             belge("Rol B.docx", ["iso-27001:5.3"], "Revize et"))
    s = sozluk(ga.taslak(proje))
    var = s["iso-27001", "5.2"]
    assert (var["durum"], var["dayanak"], var["kanit"], var["yapilacak"]) == ("Var", GORULDU, "Politika.docx", "")
    risk = s["iso-27001", "6.1.2"]
    assert (risk["durum"], risk["dayanak"]) == ("Kısmen", GORULDU)
    assert "Ölçüt yok" in risk["eksik"] and "Risk.docx" in risk["yapilacak"]
    assert s["iso-27001", "9.2"]["durum"] == "Kısmen" and "YS-PR-07" in s["iso-27001", "9.2"]["yapilacak"]
    assert s["iso-27001", "9.3"]["durum"] == "Değerlendirilmedi"
    okunmayan = s["iso-27001", "7.2"]
    assert (okunmayan["durum"], okunmayan["dayanak"], okunmayan["kanit"]) == ("Değerlendirilmedi", "", "")
    assert "okunamadı" in okunmayan["eksik"]
    assert s["iso-27001", "5.3"]["durum"] == "Kısmen"
    assert ga.dogrula(list(s.values())) == []


def test_okundu_alani_yoksa_belge_dayanak_olmaz(proje):
    b = belge("Politika.docx", ["iso-27001:5.2"])
    del b["okundu"]
    belgeler(proje, b)
    assert sozluk(ga.taslak(proje))["iso-27001", "5.2"]["durum"] == "Değerlendirilmedi"


def test_firma_beyani_en_fazla_kismen(proje):
    cevaplar(proje, S_901="cevap", S_902="bilmiyor", S_903="cevap")
    s = sozluk(ga.taslak(proje))
    rol = s["iso-27001", "5.3"]
    assert (rol["durum"], rol["dayanak"]) == ("Kısmen", BEYAN)
    assert "S-901" in rol["kanit"] and rol["yapilacak"]
    assert s["iso-27001", "A.8.13"]["durum"] == "Değerlendirilmedi"       # bilmiyor bilgi degildir
    assert s["iso-27001", "4.3"]["durum"] == "Değerlendirilmedi"          # secim sorusu uygulama beyani degildir


def test_bizde_yok_cevabi(proje):
    cevaplar(proje, S_901="yok", S_902="yok")
    s = sozluk(ga.taslak(proje))
    rol = s["iso-27001", "5.3"]
    assert (rol["durum"], rol["dayanak"], rol["oncelik"]) == ("Yok", BEYAN, "Büyük uygunsuzluk adayı")
    assert "Yönetim görevlerini" in rol["eksik"] and rol["yapilacak"]
    kontrol = s["iso-27001", "A.8.13"]                                     # Ek A kontrolu zorunlu madde degil
    assert (kontrol["durum"], kontrol["oncelik"]) == ("Yok", "")
    belgeler(proje, belge("Görevler.docx", ["iso-27001:5.3"]))             # gorulen belge beyandan onde
    assert sozluk(ga.taslak(proje))["iso-27001", "5.3"]["durum"] == "Var"


@pytest.fixture
def karisik_banka(monkeypatch):
    sorular = [
        _soru("S-911", ["*"], "tablo", "A listesini yazın.", ["iso-27001:5.3"]),
        _soru("S-912", ["*"], "tablo", "B listesini yazın.", ["iso-27001:5.3"]),
        _soru("S-913", ["*"], "secenek", "Duyuru yapılıyor mu?", ["iso-27001:7.4"]),
        _soru("S-914", ["*"], "tablo", "C listesini yazın.", ["iso-27001:7.4"]),
        {**_soru("S-915", ["*"], "tablo", "Varsa özel işlemleri yazın.", ["iso-27001:8.1"]), "varsa": True},
        _soru("S-916", ["*"], "dosya", "Organizasyon şemasını ekleyin.", ["iso-27001:7.2"]),
    ]
    monkeypatch.setattr(soru_bankasi, "yukle", lambda: list(sorular))


def test_bir_kismi_yok_bir_kismi_dolu_kismen(proje, karisik_banka):
    cevaplar(proje, S_911="cevap", S_912="yok", S_913="cevap", S_914="yok")
    satirlar = ga.taslak(proje)
    s = sozluk(satirlar)
    for no, yok_sorusu in (("5.3", "B listesini"), ("7.4", "C listesini")):      # dolu cevap secim de olsa sayilir
        x = s["iso-27001", no]
        assert (x["durum"], x["dayanak"], x["oncelik"]) == ("Kısmen", BEYAN, ""), no
        assert yok_sorusu in x["eksik"] and x["yapilacak"]
    assert ga.dogrula(satirlar) == []


def test_hepsi_yok_ise_yok(proje, karisik_banka):
    cevaplar(proje, S_911="yok", S_912="yok")
    x = sozluk(ga.taslak(proje))["iso-27001", "5.3"]
    assert (x["durum"], x["oncelik"]) == ("Yok", "Büyük uygunsuzluk adayı")


def test_varsa_sorusunda_yok_eksik_sayilmaz(proje, karisik_banka):
    cevaplar(proje, S_915="yok")
    x = sozluk(ga.taslak(proje))["iso-27001", "8.1"]
    assert (x["durum"], x["dayanak"], x["oncelik"], x["yapilacak"]) == ("Değerlendirilmedi", "", "", "")
    assert ("Firma bu işin olmadığını bildirdi; maddenin uygulanıp uygulanmadığına karar verin" in x["eksik"])


def test_dosya_sorusunda_yok_tek_basina_sonuc_vermez(proje, karisik_banka):
    cevaplar(proje, S_916="yok")
    x = sozluk(ga.taslak(proje))["iso-27001", "7.2"]
    assert (x["durum"], x["dayanak"], x["oncelik"]) == ("Değerlendirilmedi", "", "")
    assert "S-916" in x["eksik"] and "Organizasyon şeması" in x["eksik"]


@pytest.mark.parametrize("cevap", ["yok", "cevap"])
def test_okunamayan_belge_varken_cevapla_sonuc_yazilmaz(proje, cevap):
    belgeler(proje, belge("Plan.doc", ["iso-27001:5.3"], "Revize et", okundu=False))
    cevaplar(proje, S_901=cevap)
    satirlar = ga.taslak(proje)
    x = sozluk(satirlar)["iso-27001", "5.3"]
    assert (x["durum"], x["dayanak"], x["kanit"], x["oncelik"], x["yapilacak"]) == ("Değerlendirilmedi", "", "", "", "")
    assert "Plan.doc belgesi var ama okunamadı; okunmadan sonuç yazılamaz" in x["eksik"]
    assert "S-901" in x["eksik"]                                             # cevap bilgisi kaybolmaz
    assert ga.dogrula(satirlar) == []


def test_oncelik_atamasi(proje):
    belgeler(proje,
             belge("Kontrol.docx", ["iso-27001:7.5"], "Revize et"),
             belge("Yasal.docx", ["iso-27001:A.5.31"], "Revize et", oncelik="Yasal risk"),
             belge("Rapor.docx", ["iso-27001:9.3"], "Revize et"))
    satirlar = ga.taslak(proje)
    s = sozluk(satirlar)
    assert s["iso-27001", "7.5"]["oncelik"] == "Doküman kontrolü"
    assert s["iso-27001", "A.5.31"]["oncelik"] == "Yasal risk"             # ajan belgeye yazdi
    assert s["iso-27001", "9.3"]["oncelik"] == ""
    assert [x["madde"] for x in satirlar if x["oncelik"] == "Yasal risk"] == ["A.5.31"]


def test_27701_rol_disi_kontroller_uygulanmaz(tmp_path):
    proje = _proje(tmp_path, "iso-27701")
    p = profil(proje)
    p["standartlar"][0]["rol"] = "sorumlu"
    profil_yaz(proje, p)
    satirlar = ga.taslak(proje)
    disi = [s for s in satirlar if s["durum"] == "Uygulanmaz"]
    assert disi and all(s["madde"].startswith(("A.2.", "B.8.")) and s["gerekce"] for s in disi)
    assert ga.dogrula(satirlar) == []


@pytest.mark.parametrize("icerik, ileti", [
    ("{", "okunamadı"),
    ('{"a": 1}', "liste"),
    (json.dumps([belge("a.docx", ["iso-27001:5.2"], "Sil")]), "karar"),
    (json.dumps([belge("a.docx", ["iso-27001:99.9"])]), "99.9"),
    (json.dumps([belge("a.docx", ["iso-9001:5.2"])]), "iso-9001"),
    (json.dumps([belge("a.docx", "iso-27001:5.2")]), "maddeler liste olmalı"),
])
def test_bozuk_mevcut_belgeler(proje, icerik, ileti):
    (proje / "00_HAFIZA" / "mevcut_belgeler.json").write_text(icerik, encoding="utf-8")
    with pytest.raises(ValueError, match=ileti):
        ga.taslak(proje)
    assert not (proje / "00_HAFIZA" / "gap.json").exists()


def test_bozuk_gap_json_ezilmez(proje, capsys):
    yol = proje / "00_HAFIZA" / "gap.json"
    yol.write_text("{bozuk", encoding="utf-8")
    for komut in ("taslak", "dogrula", "tablo", "rapor", "plan"):
        assert ga.main([komut, "--proje", str(proje)]) == 2, komut
        assert "gap.json" in capsys.readouterr().err
    assert yol.read_text(encoding="utf-8") == "{bozuk"


def test_elle_degistirilen_satir_korunur(proje, capsys):
    ga.taslak(proje)
    degistir(proje, "5.3", durum="Yok", yapilacak="Görev tanımı yazılacak.", sorumlu="Genel Müdür")   # isaretsiz
    degistir(proje, "A.5.1", elle=True, eksik="Görüşmede sorulacak.")
    belgeler(proje, belge("Görevler.docx", ["iso-27001:5.3"]), belge("Politika.docx", ["iso-27001:5.2"]))
    capsys.readouterr()
    assert ga.main(["taslak", "--proje", str(proje)]) == 0
    cikti = capsys.readouterr().out
    assert "FARK: iso-27001 5.3" in cikti and "A.5.1" not in cikti
    s = sozluk(json_oku(proje))
    assert (s["iso-27001", "5.3"]["durum"], s["iso-27001", "5.3"]["elle"]) == ("Yok", True)
    assert s["iso-27001", "A.5.1"]["eksik"] == "Görüşmede sorulacak."
    assert (s["iso-27001", "5.2"]["durum"], s["iso-27001", "5.2"]["elle"]) == ("Var", False)
    ga.taslak(proje)
    assert sozluk(json_oku(proje))["iso-27001", "5.3"]["durum"] == "Yok"


def test_surum_degisince_elle_satir_yedeklenir(tmp_path, capsys):
    proje = _proje(tmp_path, "iso-9001")
    p = profil(proje)
    p["standartlar"][0]["surum"] = "2015"
    profil_yaz(proje, p)
    ga.taslak(proje)
    degistir(proje, "5.3", elle=True, eksik="Elle not")
    p["standartlar"][0]["surum"] = "2026"
    profil_yaz(proje, p)
    capsys.readouterr()
    assert ga.main(["taslak", "--proje", str(proje)]) == 0
    assert "gap (2).json" in capsys.readouterr().out
    yedek = json.loads((proje / "00_HAFIZA" / "gap (2).json").read_text(encoding="utf-8"))
    assert any(s["eksik"] == "Elle not" for s in yedek)
    assert ga.dogrula(json_oku(proje), profil(proje)) == []


# ---------------------------------------------------------------- dogrula

@pytest.fixture
def satirlar(proje) -> list[dict]:
    return ga.taslak(proje)


@pytest.mark.parametrize("madde, alanlar, ileti", [
    ("5.2", {"durum": "Var"}, "belgesiz"),
    ("5.2", {"durum": "Var", "dayanak": BEYAN, "kanit": "sözlü"}, "belgesiz"),
    ("5.2", {"durum": "Var", "dayanak": GORULDU, "kanit": ""}, "belgesiz"),
    ("A.5.1", {"durum": "Uygulanmaz"}, "gerekçe"),
    ("6.1.2", {"durum": "Uygulanmaz", "gerekce": "İstemiyoruz."}, "hariç tutulamaz"),
    ("5.2", {"durum": "Tamam"}, "durum"),
    ("5.2", {"oncelik": "Acil"}, "öncelik"),
    ("5.2", {"dayanak": "duyum"}, "dayanak"),
    ("5.2", {"sorumlu": "Ahmet Yılmaz"}, "kişi adı"),
    ("5.2", {"durum": "Yok", "yapilacak": ""}, "yapilacak"),
    ("5.2", {"durum": "Kısmen", "yapilacak": " "}, "yapilacak"),
    ("5.2", {"dokuman": ["XX-1"]}, "doküman kodu"),
    ("5.2", {"dokuman": "YS-PR-01"}, "dokuman"),
])
def test_dogrula_ret(satirlar, madde, alanlar, ileti):
    next(s for s in satirlar if s["madde"] == madde).update(alanlar)
    hatalar = ga.dogrula(satirlar)
    assert len(hatalar) == 1 and ileti in hatalar[0] and madde in hatalar[0], hatalar


def test_dogrula_gerekceli_kontrol_ve_iki_unvan_kabul(satirlar):
    next(s for s in satirlar if s["madde"] == "A.5.1").update(durum="Uygulanmaz", gerekce="Bu iş yapılmıyor.")
    next(s for s in satirlar if s["madde"] == "5.2").update(sorumlu="Genel Müdür; Bilgi Güvenliği Yöneticisi")
    assert ga.dogrula(satirlar) == []


def test_dogrula_eksik_fazla_ve_tekrar(proje, satirlar):
    eksik = [s for s in satirlar if s["madde"] != "5.2"]
    assert any("5.2" in h and "yok" in h for h in ga.dogrula(eksik))
    assert any("iki kez" in h for h in ga.dogrula([*satirlar, dict(satirlar[0])]))
    assert any("99.9" in h for h in ga.dogrula([*satirlar, {**satirlar[0], "madde": "99.9"}]))
    p = profil(proje)
    p["standartlar"].append({"kod": "iso-9001", "surum": "", "durum": "planlandi"})
    assert any("iso-9001" in h for h in ga.dogrula(satirlar, p))
    assert ga.dogrula([]) and ga.dogrula({}) and ga.dogrula(["x"])


# ---------------------------------------------------------------- tablo

def _sayfa(wb, ad: str) -> tuple[list[str], list[list]]:
    ws = wb[ad]
    basliklar = [c.value for c in ws[4]]
    return basliklar, [[c.value for c in r] for r in ws.iter_rows(min_row=5) if any(c.value for c in r)]


def _tablo_metni(yol: Path) -> str:
    wb = load_workbook(yol)
    return "\n".join(str(c.value) for ws in wb.worksheets for r in ws.iter_rows() for c in r if c.value is not None)


def test_tablo_sayfalari(proje):
    belgeler(proje, belge("Politika.docx", ["iso-27001:5.2"]), belge("=Bozuk.doc", ["iso-27001:7.2"], okundu=False))
    ga.taslak(proje)
    yol = ga.tablo(proje)
    assert yol == proje / "00_HAFIZA" / "gap" / "GAP Tablosu.xlsx"
    wb = load_workbook(yol)
    assert wb.sheetnames == ["Bilgi", "Özet", "GAP Tablosu", "Mevcut Dokümanlar", "Firmadan Beklenenler"]
    basliklar, veri = _sayfa(wb, "Özet")
    sayi = {r[0]: r[-1] for r in veri}
    assert (sayi["Var"], sayi["Değerlendirilmedi"], sayi["Toplam"]) == (1, 117, 118)
    basliklar, veri = _sayfa(wb, "GAP Tablosu")
    assert basliklar[:3] == ["Madde", "Başlık", "Durum"] and len(veri) == 118
    _, veri = _sayfa(wb, "Mevcut Dokümanlar")
    assert [r[0] for r in veri] == ["Politika.docx", " =Bozuk.doc"]          # formul olmaz
    _, veri = _sayfa(wb, "Firmadan Beklenenler")
    metin = "\n".join(str(x) for r in veri for x in r)
    assert "Yedekleme nasıl yapılıyor?" in metin and "Bozuk.doc" in metin
    tum = _tablo_metni(yol)
    assert "%" not in tum and "yüzde" not in tum.lower() and "belgelendirme denetimi yerine geçmez" in tum


def test_tablo_entegrede_ortak_madde_tek_satir_ve_uzerine_yazmaz(tmp_path):
    proje = _proje(tmp_path, "iso-9001", "iso-27001")
    cevaplar(proje, S_901="cevap")
    toplam = len(ga.taslak(proje))
    ilk = ga.tablo(proje)
    icerik = ilk.read_bytes()
    assert ga.tablo(proje).name == "GAP Tablosu (2).xlsx" and ilk.read_bytes() == icerik
    basliklar, veri = _sayfa(load_workbook(ilk), "GAP Tablosu")
    assert basliklar[:5] == ["9001 Maddesi", "27001 Maddesi", "Başlık", "9001 Durumu", "27001 Durumu"]
    assert len(veri) < toplam
    ortak = next(r for r in veri if r[0] == r[1] == "5.3")
    assert ortak[3] == ortak[4] == "Kısmen"


def test_tablo_ve_rapor_gecersiz_taslagi_basmaz(proje):
    for komut in (ga.tablo, ga.rapor, ga.plana_aktar):
        with pytest.raises(ValueError, match="taslak"):
            komut(proje)
    ga.taslak(proje)
    degistir(proje, "5.2", durum="Var")
    for komut in (ga.tablo, ga.rapor, ga.plana_aktar):
        with pytest.raises(ValueError, match="belgesiz"):
            komut(proje)
    assert not (proje / "00_HAFIZA" / "gap").exists()


# ---------------------------------------------------------------- rapor

def _rapor_metni(yol: Path) -> str:
    d = Document(yol)
    parcalar = [p.text for p in d.paragraphs]
    parcalar += [c.text for t in d.tables for r in t.rows for c in r.cells]
    for s in d.sections:
        for bolum in (s.header, s.footer):
            parcalar += [p.text for p in bolum.paragraphs]
            parcalar += [c.text for t in bolum.tables for r in t.rows for c in r.cells]
    return "\n".join(parcalar)


def _tablo_bul(yol: Path, ilk_baslik: str) -> list[list[str]]:
    for t in Document(yol).tables:
        if t.rows[0].cells[0].text == ilk_baslik:
            return [[c.text for c in r.cells] for r in t.rows]
    raise AssertionError(f"tablo yok: {ilk_baslik}")


def test_rapor_bolumleri_ve_yuzdesiz(proje):
    belgeler(proje, belge("Politika.docx", ["iso-27001:5.2"]), belge("Risk.docx", ["iso-27001:6.1.2"], "Revize et"))
    cevaplar(proje, S_901="yok")
    ga.taslak(proje)
    yol = ga.rapor(proje)
    assert yol == proje / "00_HAFIZA" / "gap" / "GAP Raporu.docx"
    basliklar = [p.text for p in Document(yol).paragraphs if p.style.name == "Heading 1"]
    assert [b.split(". ", 1)[1] for b in basliklar] == [
        "Kapsam ve Yöntem", "Genel Durum", "Öncelikli Eksikler", "Mevcut Dokümanların Kararları",
        "Firmadan Beklenenler", "İş Sırası"]
    metin = _rapor_metni(yol)
    assert "Bu çalışma belgelendirme denetimi yerine geçmez." in metin
    assert "%" not in metin and "yüzde" not in metin.lower()
    assert "118 maddeden 115 tanesi henüz değerlendirilmedi" in metin
    assert "Politika.docx" in metin and "Yedekleme nasıl yapılıyor?" in metin
    assert [p.text for p in Document(yol).paragraphs[:2]] == [UNVAN, "GAP Raporu"]
    assert "Süreç listesini gözden geçirip onaylayın." in metin
    assert "SUREC-ONAYI" not in metin and "S-902" not in metin       # ic kodlar firmaya gitmez
    assert ga.rapor(proje).name == "GAP Raporu (2).docx"


def test_rapor_ilk_on_eksik_oncelik_sirasiyla(proje):
    ga.taslak(proje)
    sira = {"Biçim": "5.1", "Doküman kontrolü": "5.2", "Büyük uygunsuzluk adayı": "6.2", "Yasal risk": "9.3"}
    for oncelik, madde in sira.items():
        degistir(proje, madde, durum="Yok", oncelik=oncelik, yapilacak="Yapılacak.")
    for i in range(1, 13):
        degistir(proje, f"A.5.{i}", durum="Kısmen", yapilacak="Tamamlanacak.")
    veri = _tablo_bul(ga.rapor(proje), "Madde")
    assert len(veri) == 11
    assert [r[0].split()[-1] for r in veri[1:5]] == ["9.3", "6.2", "5.2", "5.1"]


def test_rapor_bilgi_yoksa_iyi_gorunmez(proje):
    ga.taslak(proje)
    metin = _rapor_metni(ga.rapor(proje))
    assert "Henüz hiçbir madde değerlendirilmedi" in metin
    assert "eksik olmadığı anlamına gelmez" in metin


# ---------------------------------------------------------------- plana aktarma

def test_rapor_numarali_listeleri(proje):
    belgeler(proje, *[belge(f"Eski {i}.doc", [], okundu=False) for i in range(4)])
    ga.taslak(proje)
    d = Document(ga.rapor(proje))
    listeler, bolum = {}, ""
    for p in d.paragraphs:
        if p.style.name == "Heading 1":
            bolum = p.text[:2]
        elif p.style.name == "List Number":
            listeler.setdefault(bolum, []).append(p._p.pPr.numPr.numId.val)
    bes, alti = listeler["5."], listeler["6."]
    assert len(bes) > 3 and len(set(bes)) == 1 and len(set(alti)) == 1 and bes[0] != alti[0]
    numbering = d.part.numbering_part.element

    def yeniden_baslatma(no):
        return [o.startOverride.val for o in numbering.num_having_numId(no).lvlOverride_lst]

    assert yeniden_baslatma(bes[0]) == []          # ilk liste zaten 1'den baslar
    assert yeniden_baslatma(alti[0]) == [1]


def test_tablo_dokuman_sutunu_kodu_bolmez(tmp_path):
    proje = _proje(tmp_path, "iso-9001", "iso-45001")
    ga.taslak(proje)
    ws = load_workbook(ga.tablo(proje))["GAP Tablosu"]
    sutun = next(c for c in ws[4] if c.value == "Doküman")
    assert ws.column_dimensions[sutun.column_letter].width >= 30
    degerler = [ws.cell(r, sutun.column).value for r in range(5, ws.max_row + 1)]
    satirlar = [x for d in degerler if d for x in d.split("\n")]
    assert any("\n" in d for d in degerler if d)
    assert all(re.fullmatch(r"(\d+: )?YS-[^\s,]+(, YS-[^\s,]+)?", x) for x in satirlar), satirlar


def test_plana_aktar(proje):
    p = profil(proje)
    eski = {"kod": "YS-BG-PL-01", "ad": "Bizim Politika", "tur": "politika", "rev": "03", "durum": "onayli"}
    p["dokumanlar"] = [eski]
    profil_yaz(proje, p)
    belgeler(proje, belge("Yedek.docx", ["iso-27001:A.8.13"]))
    ga.taslak(proje)
    yedek = next(s for s in json_oku(proje) if s["madde"] == "A.8.13")["dokuman"]
    satirlar = json_oku(proje)
    degistir(proje, "A.5.1", durum="Uygulanmaz", gerekce="Deneme.", dokuman=["YS-BG-PR-77"])
    once = (proje / "00_HAFIZA" / "proje_profili.json").read_bytes()
    rapor = ga.plana_aktar(proje)
    assert rapor and (proje / "00_HAFIZA" / "proje_profili.json").read_bytes() == once

    assert ga.plana_aktar(proje, uygula=True) == rapor
    yeni = profil(proje)
    kodlar = [d["kod"] for d in yeni["dokumanlar"]]
    assert yeni["dokumanlar"][0] == eski and len(kodlar) == len(set(kodlar))
    assert yeni["onaylar"] == p["onaylar"]
    assert "YS-BG-PR-77" not in kodlar
    diger = {k for s in satirlar if s["madde"] != "A.8.13" for k in s["dokuman"]}
    assert not [k for k in yedek if k not in diger and k in kodlar]          # yalniz "Var" maddenin dokumani
    assert all(d["durum"] == "planlandi" for d in yeni["dokumanlar"][1:])
    assert all(d.get("ad", "ad yok") for d in yeni["dokumanlar"])          # bos ad yazilmaz
    assert hafiza.profil_dogrula(yeni) == []
    assert ga.plana_aktar(proje, uygula=True) == []
    ys_ls = [d for d in yeni["dokumanlar"] if d["kod"] == "YS-LS-03"]
    assert not ys_ls or ys_ls[0]["ad"] == madde_matrisi.belge_adi(["iso-27001"])


# ---------------------------------------------------------------- komut satiri

def test_komut_satiri(proje, tmp_path, capsys):
    p = ["--proje", str(proje)]
    assert ga.main(["taslak", *p]) == 0
    assert "118 madde" in capsys.readouterr().out
    assert ga.main(["dogrula", *p]) == 0
    assert ga.main(["tablo", *p]) == 0 and ga.main(["rapor", *p]) == 0
    assert "GAP Raporu.docx" in capsys.readouterr().out
    assert ga.main(["plan", *p]) == 0
    assert "--uygula" in capsys.readouterr().out
    assert ga.main(["plan", *p, "--uygula"]) == 0
    degistir(proje, "5.2", durum="Var")
    assert ga.main(["dogrula", *p]) == 2
    assert "belgesiz" in capsys.readouterr().err
    assert ga.main(["taslak", "--proje", str(tmp_path / "yok")]) == 1
    with pytest.raises(SystemExit) as exc:
        ga.main(["sil", *p])
    assert exc.value.code == 1
