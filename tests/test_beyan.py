#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tek uygulanabilirlik beyani ve madde karsilama listesi (YS-LS-03)."""
from __future__ import annotations

import json
import os
import subprocess
import sys

import pytest
from openpyxl import load_workbook

import hafiza
import kapi
import madde_matrisi as mm
import tutarlilik_tarama as tt
import ys_dil
from conftest import KOK, ORTAK_SCRIPTS
from excel_yardim import excel_gerekli, hesapla
from ys_xlsx import BASLIK_SATIRI, ILK_VERI

UNVAN = "KuzeyBulut Yazılım Teknolojileri A.Ş."
EKLI_AD = "Uygulanabilirlik Beyanı ve Madde Karşılama Listesi"
DOSYA = f"YS-LS-03 {EKLI_AD}.xlsx"


def _profil(*standartlar: str, **ek) -> dict:
    return {"standartlar": [{"kod": s} for s in standartlar], "firma": {"unvan": UNVAN}, "dokumanlar": [], **ek}


def _bas(tmp_path, p: dict) -> object:
    yol = mm.uret(p, mm.matris_kur(p, []), str(tmp_path / "b.xlsx"), tarih="2026-12-24")
    return load_workbook(yol)


def _satirlar(wb, sayfa: str) -> list[dict]:
    tum = list(wb[sayfa].iter_rows(values_only=True))
    return [dict(zip(tum[BASLIK_SATIRI - 1], x)) for x in tum[ILK_VERI - 1:] if any(x)]


def _calistir(skill: str, *arglar: str) -> subprocess.CompletedProcess:
    betik = KOK / "skills" / f"iso-{skill}-dokuman-seti" / "scripts" / f"kayitlar_{skill}.py"
    return subprocess.run([sys.executable, str(betik), *arglar], capture_output=True, text=True, encoding="utf-8")


# ------------------------------------------------------------------ ad

@pytest.mark.parametrize("stdler,ad", [
    (("iso-27001",), EKLI_AD), (("iso-9001", "iso-42001"), EKLI_AD), (("iso-27701",), EKLI_AD),
    (("iso-45001",), "Madde Karşılama Listesi"), (("iso-9001", "iso-45001"), "Madde Karşılama Listesi")])
def test_belge_adi_kontrol_ekine_gore(tmp_path, stdler, ad):
    assert mm.belge_adi(stdler) == ad
    assert _bas(tmp_path, _profil(*stdler))["Bilgi"]["B3"].value == ad


def test_profil_sablonu_ayni_adi_tasir_ve_k2_yanlis_adi_uyarir():
    p = json.loads((ORTAK_SCRIPTS / "proje_profili.ornek.json").read_text(encoding="utf-8"))
    planda = next(d for d in p["dokumanlar"] if d["kod"] == "YS-LS-03")
    assert planda["ad"] == mm.belge_adi(x["kod"] for x in p["standartlar"])
    assert not any("YS-LS-03" in x for x in kapi.kapi_uyarilari("K2", p))
    planda["ad"] = "Madde Karşılama Matrisi"
    assert any("YS-LS-03" in x and EKLI_AD in x for x in kapi.kapi_uyarilari("K2", p))


# ------------------------------------------------------------------ sayfalar

def test_tek_standart_27001(tmp_path):
    wb = _bas(tmp_path, _profil("iso-27001"))
    assert wb.sheetnames == ["Bilgi", "Ana Maddeler", "27001 Ek A", "Özet"]
    ana = _satirlar(wb, "Ana Maddeler")
    assert {"Madde", "Durum", "Açıklama"} <= set(ana[0]) and "Uygulanabilir (E/H)" not in ana[0]
    ek = _satirlar(wb, "27001 Ek A")
    assert len(ek) == 93
    assert list(ek[0]) == ["Kontrol No", "Kontrol Grubu", "Kontrol Başlığı", "Uygulanabilir (E/H)",
                           "Dahil Etme Gerekçesi", "İlgili Risk No", "Bizde Nasıl Uygulanıyor", "Uygulayan Doküman",
                           "Sorumlu", "Beklenen Kanıt", "Kanıt", "Kanıt Tarihi", "Durum", "Hariç Tutma Gerekçesi",
                           "Son Gözden Geçirme"]
    assert ek[0]["Kontrol Grubu"] == "Kurumsal kontroller"
    assert ek[0]["Son Gözden Geçirme"].date().isoformat() == "2026-12-24"
    assert wb["27001 Ek A"].freeze_panes == f"D{ILK_VERI}" and wb["27001 Ek A"].data_validations.dataValidation


def test_27701_bagli_27001_kontrolu_ve_satir_sayisi(tmp_path):
    wb = _bas(tmp_path, _profil("iso-27001", "iso-27701"))
    ek = _satirlar(wb, "27701 Ek A")
    assert len(ek) == 78 and "İlgili İşleme Faaliyeti No" in ek[0] and "İlgili Risk No" in ek[0]
    bagli = {x["Kontrol No"]: x["Bağlı 27001 Kontrolü"] for x in ek}
    assert all(bagli[n] for n in bagli if n.startswith("A.3."))
    assert bagli["A.3.3"] == "A.5.1" and bagli["A.3.10"] == "A.5.20" and not bagli["A.1.2.2"]
    ana = _satirlar(wb, "Ana Maddeler")
    ortak = next(x for x in ana if x["27001 Maddesi"] == "9.2")
    assert ortak["27701 Maddesi"] and ortak["27001 Durumu"] and ortak["27701 Durumu"]
    assert "Bağlı 27001 Kontrolü" not in _satirlar(_bas(tmp_path, _profil("iso-27701")), "27701 Ek A")[0]


def test_27701_2019_iki_ek_sayfasi(tmp_path):
    p = _profil("iso-27701")
    p["standartlar"][0]["surum"] = "2019"
    wb = _bas(tmp_path, p)
    assert {"27701 Maddeleri", "27701 Ek A", "27701 Ek B"} <= set(wb.sheetnames)


def test_42001_satir_sayisi(tmp_path):
    wb = _bas(tmp_path, _profil("iso-27001", "iso-42001"))
    assert len(_satirlar(wb, "42001 Ek A")) == 38 and len(_satirlar(wb, "27001 Ek A")) == 93


def test_dort_standart_ve_kendi_yapisi(tmp_path):
    p = _profil("iso-9001", "iso-27001", "iso-14001", "iso-10002",
                madde_kaydi=[{"madde": "iso-9001:8.3", "haric_gerekce": "Tasarım yapılmıyor."}])
    wb = _bas(tmp_path, p)
    assert wb.sheetnames == ["Bilgi", "Ana Maddeler", "10002 Maddeleri", "27001 Ek A", "Özet"]
    ana = _satirlar(wb, "Ana Maddeler")
    assert {"9001 Maddesi", "27001 Maddesi", "14001 Maddesi", "9001 Durumu", "14001 Durumu"} <= set(ana[0])
    assert any(x["9001 Durumu"] == "Uygulanamaz" and "Tasarım yapılmıyor." in x["Açıklama"] for x in ana)
    assert "Durum" in _satirlar(wb, "10002 Maddeleri")[0]


def test_eksiz_set_yalniz_madde_sayfasi(tmp_path):
    wb = _bas(tmp_path, _profil("iso-45001"))
    assert wb.sheetnames == ["Bilgi", "Ana Maddeler", "Özet"]


def test_surec_cumleleri_tek_satirda(tmp_path):
    s = {"no": "SR-01", "ad": "Yönetim", "sahip_rol": "Genel Müdür", "kart": "YS-SK-01", "kpi": [],
         "standart": [{"std": "iso-27001", "maddeler": ["5.1"], "nasil": "Taahhüt yazılır."},
                      {"std": "iso-9001", "maddeler": ["5.1.1"], "nasil": "Hedefler izlenir."}]}
    p = _profil("iso-9001", "iso-27001")
    yol = mm.uret(p, mm.matris_kur(p, [s]), str(tmp_path / "s.xlsx"))
    hucreler = [x["Bizde Nasıl Uygulanıyor"] for x in _satirlar(load_workbook(yol), "Ana Maddeler")]
    assert any(x and x.startswith("SR-01: ") and x.count("SR-01") == 1 and "Taahhüt" in x and "Hedefler" in x
               for x in hucreler)


# ------------------------------------------------------------------ karar verisi

def test_gerekce_risk_haric_ve_ek_onlem(tmp_path):
    p = _profil("iso-27001", dokumanlar=[{"kod": "YS-BG-PR-05", "ad": "Erişim"}],
                madde_kaydi=[{"madde": "iso-27001:A.5.1", "gerekce": "Sözleşme gereği."},
                             {"madde": "iso-27001:A.5.2", "risk_no": "R-007"},
                             {"madde": "iso-27001:A.7.9", "haric_gerekce": "Cihaz dışarı çıkmıyor."}],
                ek_onlemler=[{"std": "iso-27001", "ad": "Ek maskeleme", "gerekce": "R-009", "risk": "R-009",
                              "sorumlu": "Sistem Yöneticisi", "dokuman": ["YS-BG-PR-05"]}])
    assert not any("madde_kaydi" in h for h in hafiza.profil_dogrula(p))
    ek = {x["Kontrol No"]: x for x in _satirlar(_bas(tmp_path, p), "27001 Ek A")}
    assert ek["A.5.1"]["Dahil Etme Gerekçesi"] == "Sözleşme gereği."
    assert ek["A.5.2"]["Dahil Etme Gerekçesi"].startswith("R-007 numaralı") and ek["A.5.2"]["İlgili Risk No"] == "R-007"
    assert ek["A.5.3"]["Dahil Etme Gerekçesi"].startswith("[DOLDURULACAK")
    haric = ek["A.7.9"]
    assert (haric["Uygulanabilir (E/H)"], haric["Durum"]) == ("H", "Uygulanamaz")
    assert haric["Hariç Tutma Gerekçesi"] == "Cihaz dışarı çıkmıyor." and not haric["Uygulayan Doküman"]
    assert not haric["Dahil Etme Gerekçesi"] and not haric["Beklenen Kanıt"]
    assert list(ek)[-1] == "Diğer-1" and ek["Diğer-1"]["Kontrol Grubu"] == "Ek A dışından"


@pytest.mark.parametrize("rol,haric_on,uygulanan_on", [("sorumlu", "A.2.", "A.1."), ("isleyen", "A.1.", "A.2.")])
def test_27701_rol_disi_kontroller(rol, haric_on, uygulanan_on):
    p = _profil("iso-27701")
    p["standartlar"][0]["rol"] = rol
    matris = [x for x in mm.matris_kur(p, []) if x["madde"][0] == "A"]
    assert len(matris) == 78
    assert all(x["durum"] == "Uygulanamaz" and x["haric_gerekce"] for x in matris if x["madde"].startswith(haric_on))
    assert not any(x["haric_gerekce"] for x in matris if x["madde"].startswith(uygulanan_on))
    assert any("rol" in h for h in hafiza.profil_dogrula({**p, "standartlar": [{"kod": "iso-27701", "rol": "x"}]}))


@excel_gerekli
def test_ozet_formulleri_excelde_toplar(tmp_path):
    p = _profil("iso-27001", "iso-27701", madde_kaydi=[{"madde": "iso-27001:A.7.9", "haric_gerekce": "Yok."}])
    matris = mm.matris_kur(p, [])
    yol = mm.uret(p, matris, str(tmp_path / "o.xlsx"))
    basliklar = [c.value for c in load_workbook(yol)["Özet"][BASLIK_SATIRI]]
    assert basliklar == ["Durum", "27001 Ana Maddeler", "27701 Ana Maddeler", "27001 Ek A", "27701 Ek A", "Toplam"]
    satirlar = {x["Durum"]: x for x in hesapla(yol, "Özet", [{}] * (len(mm.DURUMLAR) + 1))}
    assert satirlar["Uygulanamaz"]["27001 Ek A"] == "1"
    assert satirlar["Toplam"]["27001 Ek A"] == "93" and satirlar["Toplam"]["27701 Ek A"] == "78"
    assert int(satirlar["Toplam"]["Toplam"]) == len(matris)


def test_ingilizce_uretim(tmp_path):
    p = _profil("iso-9001", "iso-27001", "iso-27701", "iso-42001", "iso-10002", dil="en")
    p["standartlar"][2]["rol"] = "isleyen"
    yol = mm.uret(p, mm.matris_kur(p, []), str(tmp_path / "en.xlsx"), tarih="2026-12-24")
    wb = load_workbook(yol)
    assert {"Main Clauses", "10002 Clauses", "27001 Annex A", "27701 Annex A", "42001 Annex A", "Summary"} <= set(wb.sheetnames)
    metin = " ".join(str(c.value) for w in wb for r in w.iter_rows() for c in r if c.value)
    assert not ys_dil.turkce_kalinti(metin, [UNVAN])
    assert {x["Applicable (Y/N)"] for x in _satirlar(wb, "27701 Annex A")} == {"Y", "N"}


# ------------------------------------------------------------------ ureteclerden

@pytest.mark.parametrize("skill,sayfa,n", [("27001", "27001 Ek A", 93), ("27701", "27701 Ek A", 78),
                                           ("42001", "42001 Ek A", 38)])
def test_profilsiz_uretec_tek_beyan_yazar(tmp_path, skill, sayfa, n):
    r = _calistir(skill, "--kurulus", UNVAN, "--cikti", str(tmp_path), "--hangi", "soa")
    assert r.returncode == 0, r.stderr
    assert [x.name for x in tmp_path.glob("*.xlsx")] == [DOSYA]
    ek = _satirlar(load_workbook(tmp_path / DOSYA), sayfa)
    assert len(ek) == n and all(x["Uygulayan Doküman"] and x["Durum"] == "Planlandı" for x in ek)
    assert all(x["Dahil Etme Gerekçesi"].startswith("[DOLDURULACAK") for x in ek)


def test_profilsiz_sade_esleme(tmp_path):
    for ad, ek in (("tam", []), ("sade", ["--sade"])):
        r = _calistir("27001", "--kurulus", UNVAN, "--cikti", str(tmp_path / ad), "--hangi", "soa", *ek)
        assert r.returncode == 0, r.stderr
    metin = {a: " ".join(x["Uygulayan Doküman"] for x in _satirlar(load_workbook(tmp_path / a / DOSYA), "27001 Ek A"))
             for a in ("tam", "sade")}
    assert "YS-BG-PL-05" in metin["tam"] and "YS-BG-PL-05" not in metin["sade"]


def test_profilli_uretec_butun_standartlari_yazar_rol_komut_satirindan(tmp_path):
    p = json.loads((ORTAK_SCRIPTS / "proje_profili.ornek.json").read_text(encoding="utf-8"))
    p["standartlar"].append({"kod": "iso-27701", "surum": "2025", "durum": "planlandi"})
    yol = tmp_path / "p.json"
    yol.write_text(json.dumps(p, ensure_ascii=False), encoding="utf-8")
    r = _calistir("27701", "--profil", str(yol), "--cikti", str(tmp_path / "o"), "--hangi", "soa", "--rol", "isleyen")
    assert r.returncode == 0, r.stderr
    wb = load_workbook(tmp_path / "o" / DOSYA)
    assert {"27001 Ek A", "27701 Ek A"} <= set(wb.sheetnames)
    assert all(x["Uygulanabilir (E/H)"] == "H" for x in _satirlar(wb, "27701 Ek A") if x["Kontrol No"].startswith("A.1."))


def test_komut_satiri_adi_ve_dosyayi_verir(tmp_path):
    p = json.loads((ORTAK_SCRIPTS / "proje_profili.ornek.json").read_text(encoding="utf-8"))
    yol = tmp_path / "p.json"
    yol.write_text(json.dumps(p, ensure_ascii=False), encoding="utf-8")
    assert mm.main([str(yol), "--cikti", str(tmp_path)]) == 0
    assert (tmp_path / DOSYA).is_file()


# ------------------------------------------------------------------ tarama

def _dosya(klasor, ad: str, zaman: int = 0):
    from docx import Document
    klasor.mkdir(parents=True, exist_ok=True)
    d = Document()
    d.add_paragraph("Metin.")
    d.save(str(klasor / ad))
    if zaman:
        os.utime(klasor / ad, (zaman, zaman))


def _bulgular(klasor) -> list[str]:
    return tt.tara(str(klasor), {})["bloker"].get("28 Eski veya cift dosya", [])


@pytest.mark.parametrize("eski", ["YS-BG-LS-02 Uygulanabilirlik Bildirgesi", "YS-KV-LS-11 Uygulanabilirlik Bildirgesi",
                                  "YS-YZ-LS-01 Uygulanabilirlik Bildirgesi", "YS-LS-03 Madde Karşılama Matrisi"])
def test_eski_dosya_blokerdir(tmp_path, eski):
    _dosya(tmp_path, f"YS-LS-03 {EKLI_AD}.docx", 1_000_000)
    _dosya(tmp_path, eski + ".docx", 2_000_000)      # esitlemeden donen eski dosya daha yeni gorunse de
    bulgu = _bulgular(tmp_path)
    assert len(bulgu) == 1 and bulgu[0].startswith(eski) and "eşitlenen" in bulgu[0]


def test_kod_listesi_hucresinin_yani_ad_sayilmaz():
    adlar = {"YS-FR-05": "doküman ana listesi"}
    assert tt.kod_ad_uyusmazliklari("7.5 | YS-FR-05\nYS-PR-05 | Doküman ana listesi, erişim kayıtları", adlar) == []
    assert tt.kod_ad_uyusmazliklari("YS-PR-05 | Doküman ana listesi", adlar) == [("YS-PR-05", "YS-FR-05")]


def test_eski_dosya_kurali_yanlis_alarm_vermez(tmp_path):
    for ad in (f"YS-LS-03 {EKLI_AD}.docx", "YS-LS-03 EN Statement of Applicability and Clause Coverage List.docx",
               "YS-SK-01 SR-01 Yönetim.docx", "YS-SK-02 SR-02 Satış.docx", "YS-SK-01 EN SR-01 Management.docx"):
        _dosya(tmp_path, ad)
    for klasor in ("_to_delete", "_arsiv", ".gizli"):
        if klasor == "_to_delete" or klasor in tt.ATLANACAK_KLASORLER:
            _dosya(tmp_path / klasor, "YS-BG-LS-02 Eski.docx")
    assert _bulgular(tmp_path) == []


def test_basligi_farkli_ortak_madde_tek_satirdir():
    """27701'in kendi basligi ("Kisisel veri koruma politikasi") ayni numarali maddeyi ikiye bolmez."""
    def satir(std, no, ad):
        return {"std": std, "standart": std, "madde": no, "ad": ad, "ad_en": ad}
    matris = [satir("iso-27001", "5.2", "Politika"), satir("iso-27701", "5.2", "Kişisel veri koruma politikası"),
              satir("iso-27001", "6.1.2", "Bilgi güvenliği risk değerlendirmesi"),
              satir("iso-27701", "6.1.2", "Kişisel veri risk değerlendirmesi"),
              satir("iso-14001", "6.1.2", "Çevre boyutları")]
    ortak, _, _ = mm.grupla(matris)
    assert [[x["std"] for x in g] for g in ortak] == [["iso-27001", "iso-27701"], ["iso-27001", "iso-27701"],
                                                      ["iso-14001"]]
    assert [mm.grup_adi(g) for g in ortak] == ["Politika", "Risk değerlendirmesi", "Çevre boyutları"]


def test_set_disi_klasordeki_yedek_bloker_degildir(tmp_path):
    _dosya(tmp_path / "04_Formlar_ve_Listeler", "YS-FR-06 Hedef.docx")
    _dosya(tmp_path / "_arsiv" / "eski", "YS-FR-06 Hedef.docx")
    assert _bulgular(tmp_path) == []
    _dosya(tmp_path / "yedek", "YS-FR-06 Hedef.docx")
    assert len(_bulgular(tmp_path)) == 1
