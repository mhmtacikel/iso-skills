#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Belgeler arasi capraz kontrol: tarama kurali 29 (kayit_bagi.py). Dosyalar gercek ureteclerle uretilir."""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from openpyxl import load_workbook

import tutarlilik_tarama as tt

KOK = Path(__file__).resolve().parents[1]

ENV = "YS-KV-LS-01 Kişisel Veri İşleme Envanteri.xlsx"
SAK = "YS-KV-LS-02 Saklama ve İmha Tablosu.xlsx"
AKT = "YS-KV-LS-04 Yurt Dışı Aktarım Envanteri.xlsx"
TED = "YS-KV-LS-09 Tedarikçi ve Alt Yüklenici Envanteri.xlsx"
DPIA = "YS-KV-FR-03 Gizlilik Etki Değerlendirmesi (DPIA).xlsx"
KVR = "YS-KV-FR-05 Kişisel Veri Risk Envanteri.xlsx"
BGR = "YS-BG-FR-03 Risk Envanteri.xlsx"
VAR = "YS-BG-LS-01 Varlık Envanteri.xlsx"
BEY = "YS-LS-03 Beyan.xlsx"

URETECLER = {"27701": "ENV:envanter SAK:saklama AKT:aktarim TED:altyuklenici DPIA:dpia KVR:risk BEY:soa",
             "27001": "BGR:risk_envanteri VAR:varlik_envanteri"}
URET = """
import sys, os, importlib
out, dil = sys.argv[1], sys.argv[2]
profil = {"firma": {"unvan": "KuzeyBulut"}, "dil": dil,
          "standartlar": [{"kod": "iso-27701", "surum": "2025", "rol": "her-ikisi"}, {"kod": "iso-27001"}]}
bilgi = {"kurulus": "KuzeyBulut", "dil": dil, "profil": profil}
std = sys.argv[3]
sys.path.insert(0, os.path.join("skills", f"iso-{std}-dokuman-seti", "scripts"))
m = importlib.import_module("kayitlar_" + std)
for isim in sys.argv[4:]:
    ad, fn = isim.split(":")
    getattr(m, fn)(bilgi, os.path.join(out, ad + ".xlsx"))
"""


def _uret(klasor: Path, dil: str, adlar: dict[str, str]) -> Path:
    for std, isler in URETECLER.items():      # iki skill'in modulleri ayni surecte karisir
        r = subprocess.run([sys.executable, "-c", URET, str(klasor), dil, std, *isler.split()], cwd=KOK,
                           capture_output=True, text=True, encoding="utf-8")
        assert r.returncode == 0, r.stderr[-1500:]
    for kisa, ad in adlar.items():
        (klasor / f"{kisa}.xlsx").rename(klasor / ad)
    return klasor


ADLAR = {"ENV": ENV, "SAK": SAK, "AKT": AKT, "TED": TED, "DPIA": DPIA, "KVR": KVR, "BGR": BGR, "VAR": VAR, "BEY": BEY}


def _basliklar(ws) -> dict[str, int]:
    return {str(c.value): c.column for c in ws[4] if c.value is not None}


def _yaz(yol: Path, sayfa: str, *satirlar: dict) -> None:
    """Veri satirlarini 5. satirdan baslayarak baslik adina gore yazar."""
    wb = load_workbook(yol)
    ws = wb[sayfa]
    sutun = _basliklar(ws)
    for r, satir in enumerate(satirlar, start=5):
        for b, d in satir.items():
            ws.cell(r, sutun[b]).value = d
    wb.save(yol)


def _degistir(yol: Path, sayfa: str, satir: int, **alanlar: str) -> None:
    """alanlar: {baslik: deger}."""
    wb = load_workbook(yol)
    ws = wb[sayfa]
    sutun = _basliklar(ws)
    for b, d in alanlar.items():
        ws.cell(satir, sutun[b]).value = d
    wb.save(yol)


def _beyan(yol: Path, sayfa: str, kontrol: str, baslik: str, deger: str) -> None:
    wb = load_workbook(yol)
    ws = wb[sayfa]
    sutun = _basliklar(ws)
    r = next(r for r in range(5, ws.max_row + 1) if ws.cell(r, 1).value == kontrol)
    ws.cell(r, sutun[baslik]).value = deger
    wb.save(yol)


def _doldur(k: Path) -> None:
    """Butun kurallari gecen kucuk, tutarli set."""
    _yaz(k / ENV, "İşleme Envanteri",
         {"İF No": "İF-01", "Faaliyet Adı": "Bordro", "Kuruluşun Rolü": "Veri sorumlusu", "Yurt Dışına Aktarım": "Var",
          "Aktarım No": "AK-01", "Etki Değerlendirmesi Gerekli mi": "Evet", "ED No": "ED-KV-01", "Durum": "Aktif"},
         {"İF No": "İF-02", "Faaliyet Adı": "Destek", "Kuruluşun Rolü": "Veri işleyen", "Yurt Dışına Aktarım": "Var",
          "Aktarım No": "AK-02", "Etki Değerlendirmesi Gerekli mi": "Hayır", "Durum": "Aktif"},
         {"İF No": "İF-03", "Faaliyet Adı": "Ziyaretçi", "Kuruluşun Rolü": "Veri sorumlusu", "Yurt Dışına Aktarım": "Yok",
          "Etki Değerlendirmesi Gerekli mi": "Hayır", "Durum": "Aktif"})
    _yaz(k / AKT, "Yurt Dışı Aktarım",
         {"Aktarım No": "AK-01", "İF No": "İF-01", "Alıcı (unvan)": "Bulut Deposu GmbH"},
         {"Aktarım No": "AK-02", "İF No": "İF-02", "Alıcı (unvan)": "Destek Masası Inc."})
    _yaz(k / SAK, "Saklama ve İmha", {"Sıra": "1", "İF No": "İF-01, İF-02"}, {"Sıra": "2", "İF No": "İF-03"})
    _yaz(k / TED, "Tedarikçi - Alt Yüklenici",
         {"Unvan": "Bulut Deposu GmbH", "İF No": "İF-01", "Yurt Dışı Aktarım Var mı": "Var"},
         {"Unvan": "Yerel Temizlik A.Ş.", "İF No": "İF-03", "Yurt Dışı Aktarım Var mı": "Yok"})
    _yaz(k / DPIA, "Değerlendirme", {"ED No": "ED-KV-01", "İF No": "İF-01"})
    _yaz(k / DPIA, "Kişiye Etkiler", {"ED No": "ED-KV-01", "Risk No": "R-KV-001"})
    _yaz(k / KVR, "Risk Envanteri", {"Risk No": "R-KV-001", "Kaynak No": "İF-01", "Risk Senaryosu": "Bordro sızar.",
                                     "ED No": "ED-KV-01", "İlgili Risk No": "R-BG-001"})
    _yaz(k / VAR, "Varlık Envanteri",
         {"VG No": "VG-01", "Varlık Grubu": "Bordro sunucusu", "Kişisel Veri": "Evet", "Risk Görülmedi Gerekçesi": ""},
         {"VG No": "VG-02", "Varlık Grubu": "Ağ cihazı", "Kişisel Veri": "Hayır",
          "Risk Görülmedi Gerekçesi": "R-BG-002 kapsamında izlenir."})
    _yaz(k / BGR, "Risk Envanteri",
         {"Risk No": "R-BG-001", "Kaynak No": "VG-01", "Risk Senaryosu": "Sunucu ele geçer.", "Kişisel Veri": "Evet",
          "İlgili Risk No": "R-KV-001"},
         {"Risk No": "R-BG-002", "Kaynak No": "VG-02", "Risk Senaryosu": "Ağ durur.", "Kişisel Veri": "Hayır"})
    for no, faaliyet in (("A.1.5.2", "İF-01"), ("A.1.5.3", "İF-01"), ("A.1.5.4", "İF-01"), ("A.2.5.2", "İF-02"),
                         ("A.2.5.3", "İF-02")):
        _beyan(k / BEY, "27701 Ek A", no, "İlgili İşleme Faaliyeti No", faaliyet)


@pytest.fixture(scope="module")
def bos(tmp_path_factory) -> Path:
    return _uret(tmp_path_factory.mktemp("bos"), "tr", ADLAR)


@pytest.fixture(scope="module")
def dolu(bos, tmp_path_factory) -> Path:
    k = tmp_path_factory.mktemp("dolu")
    shutil.copytree(bos, k, dirs_exist_ok=True)
    _doldur(k)
    return k


@pytest.fixture
def k(dolu, tmp_path: Path) -> Path:
    shutil.copytree(dolu, tmp_path, dirs_exist_ok=True)
    return tmp_path


def _bulgu(klasor: Path, no: str = "29", tur: str = "uyari") -> list[str]:
    return [m for ad, v in tt.tara(str(klasor))[tur].items() if ad.startswith(no + " ") for m in v]


def _tek(klasor: Path, *parcalar: str) -> str:
    s = _bulgu(klasor)
    assert len(s) == 1, s
    assert all(p in s[0] for p in parcalar), s[0]
    return s[0]


def test_bos_set_uyari_almaz(bos: Path):
    assert _bulgu(bos) == []


def test_tutarli_set_uyari_almaz(dolu: Path):
    assert _bulgu(dolu) == []
    assert _bulgu(dolu, "23", "bloker") == []


# 1 --------------------------------------------------------------------- yurt disi alani ile aktarim no
def test_var_iken_aktarim_no_bos(k: Path):
    _degistir(k / ENV, "İşleme Envanteri", 5, **{"Aktarım No": None})
    _tek(k, "İF-01", ENV, "satır 5", "Aktarım No")          # 2. kural ayni sorunu tekrar bildirmez


def test_yok_iken_aktarim_no_dolu(k: Path):
    _degistir(k / ENV, "İşleme Envanteri", 7, **{"Aktarım No": "AK-01"})
    _tek(k, "İF-03", "AK-01", "satır 7")


@pytest.mark.parametrize("deger", ["[DOLDURULACAK]", "[teyit]"])
def test_doldurulacak_satir_uyumsuzluk_sayilmaz(k: Path, deger: str):
    _degistir(k / ENV, "İşleme Envanteri", 5, **{"Aktarım No": deger})
    assert _bulgu(k) == []


# 2 --------------------------------------------------------------------- karsilikli baglar
def test_aktarim_satirindaki_faaliyet_no_karsiliksiz(k: Path):
    _degistir(k / AKT, "Yurt Dışı Aktarım", 5, **{"İF No": "İF-01, İF-02",      # alici tedarikci listesinde yok
                                                  "Alıcı (unvan)": "Başka GmbH"})
    _tek(k, "İF-02", "AK-01", ENV, "satır 6")


def test_faaliyetteki_aktarim_no_kayitta_yok(k: Path):
    _degistir(k / ENV, "İşleme Envanteri", 5, **{"Aktarım No": "AK-01, AK-09"})
    _tek(k, "İF-01", "AK-09", AKT)


def test_faaliyetteki_aktarim_satiri_faaliyeti_anmiyor(k: Path):
    _degistir(k / ENV, "İşleme Envanteri", 5, **{"Aktarım No": "AK-01, AK-02"})
    _tek(k, "İF-01", "AK-02", AKT, "satır 6")


# 3 --------------------------------------------------------------------- saklama
def test_faaliyet_saklama_tablosunda_yok(k: Path):
    _degistir(k / SAK, "Saklama ve İmha", 6, **{"İF No": "İF-01"})
    _tek(k, "İF-03", SAK)


def test_saklama_dosyasi_yoksa_kontrol_atlanir(k: Path):
    (k / SAK).unlink()
    assert _bulgu(k) == []


# 4 --------------------------------------------------------------------- etki degerlendirmesi
def test_gerekli_faaliyetin_ed_nosu_bos(k: Path):
    _degistir(k / ENV, "İşleme Envanteri", 5, **{"ED No": None})
    _tek(k, "İF-01", "ED No", "satır 5")


def test_degerlendirme_faaliyeti_icermiyor(k: Path):
    _degistir(k / DPIA, "Değerlendirme", 5, **{"İF No": "İF-03"})
    _tek(k, "İF-01", "ED-KV-01", DPIA)


def test_gerekli_degilken_ed_no_dolu(k: Path):
    _degistir(k / ENV, "İşleme Envanteri", 7, **{"ED No": "ED-KV-01"})
    _tek(k, "İF-03", "ED-KV-01", "satır 7")


def test_tanimsiz_ed_no_yalniz_23te(k: Path):
    _degistir(k / ENV, "İşleme Envanteri", 5, **{"ED No": "ED-KV-07"})
    assert _bulgu(k) == [] and any("ED-KV-07" in m for m in _bulgu(k, "23", "bloker"))


# 5 --------------------------------------------------------------------- risk -> etki satiri
def test_degerlendirmede_risk_satiri_yok(k: Path):
    _degistir(k / DPIA, "Kişiye Etkiler", 5, **{"Risk No": None})
    _tek(k, "R-KV-001", "ED-KV-01", DPIA)


# 6 --------------------------------------------------------------------- 27001 riski -> 27701 riski
def test_kisisel_veri_riskinin_ilgili_risk_nosu_bos(k: Path):
    _degistir(k / BGR, "Risk Envanteri", 5, **{"İlgili Risk No": None})
    _tek(k, "R-BG-001", BGR, "İlgili Risk No")


def test_karsi_satir_geri_baglanmiyor(k: Path):
    _degistir(k / KVR, "Risk Envanteri", 5, **{"İlgili Risk No": None})
    _tek(k, "R-BG-001", "R-KV-001", KVR)


def test_kaynak_varliklarda_kisisel_veri_yok(k: Path):
    _degistir(k / VAR, "Varlık Envanteri", 5, **{"Kişisel Veri": "Hayır"})
    _tek(k, "R-BG-001", "VG-01", VAR)


def test_27701_risk_formu_yoksa_ilgili_risk_aranmaz(k: Path):
    (k / KVR).unlink()
    (k / DPIA).unlink()
    _degistir(k / BGR, "Risk Envanteri", 5, **{"İlgili Risk No": None})
    assert _bulgu(k) == []


# 7 --------------------------------------------------------------------- varlik -> risk
def test_varlikta_anilan_risk_varligi_kaynak_gostermiyor(k: Path):
    _degistir(k / VAR, "Varlık Envanteri", 6, **{"Risk Görülmedi Gerekçesi": "R-BG-001 kapsamında izlenir."})
    _tek(k, "VG-02", "R-BG-001", BGR)


def test_kaynagi_faaliyet_olan_risk_varlikta_anilabilir(k: Path):
    _degistir(k / VAR, "Varlık Envanteri", 6, **{"Risk Görülmedi Gerekçesi": "R-KV-001 kapsamında izlenir."})
    assert _bulgu(k) == []


def test_birden_cok_risk_ayni_kisisel_veri_satirina_baglanabilir(k: Path):
    """Karsi satir R-BG risklerinden birini gosteriyorsa bag kurulmustur."""
    _degistir(k / KVR, "Risk Envanteri", 5, **{"İlgili Risk No": "R-BG-007"})
    assert _bulgu(k) == []


@pytest.mark.parametrize("deger", ["İF-01–İF-03", "İF-01 - İF-03", "Tümü", "Tüm faaliyetler"])
def test_saklama_tablosunda_aralik_ve_tumu_okunur(k: Path, deger: str):
    _degistir(k / SAK, "Saklama ve İmha", 5, **{"İF No": deger})
    _degistir(k / SAK, "Saklama ve İmha", 6, **{"İF No": None})
    assert _bulgu(k) == []


# 8 --------------------------------------------------------------------- beyan
@pytest.mark.parametrize("kontrol, faaliyet", [("A.1.5.2", "İF-01"), ("A.1.5.3", "İF-01"), ("A.1.5.4", "İF-01"),
                                               ("A.2.5.2", "İF-02"), ("A.2.5.3", "İF-02")])
def test_beyan_aktarim_yapan_faaliyeti_saymiyor(k: Path, kontrol: str, faaliyet: str):
    _beyan(k / BEY, "27701 Ek A", kontrol, "İlgili İşleme Faaliyeti No", "İF-03")
    _tek(k, kontrol, faaliyet, BEY)


def test_beyan_sutunu_bossa_veya_kontrol_haricse_atlanir(k: Path):
    _beyan(k / BEY, "27701 Ek A", "A.1.5.2", "İlgili İşleme Faaliyeti No", None)
    _beyan(k / BEY, "27701 Ek A", "A.1.5.3", "İlgili İşleme Faaliyeti No", "İF-03")
    _beyan(k / BEY, "27701 Ek A", "A.1.5.3", "Uygulanabilir (E/H)", "H")
    assert _bulgu(k) == []


# 9 --------------------------------------------------------------------- tedarikci
def test_tedarikci_faaliyeti_aktarim_kaydinda_yok(k: Path):
    _degistir(k / TED, "Tedarikçi - Alt Yüklenici", 5, **{"İF No": "İF-01, İF-02", "Unvan": "  bulut  deposu gmbh "})
    _tek(k, "İF-02", AKT, TED)


def test_tedarikcinin_yurt_ici_faaliyeti_aktarimda_aranmaz(k: Path):
    _degistir(k / TED, "Tedarikçi - Alt Yüklenici", 5, **{"İF No": "İF-01, İF-03"})
    assert _bulgu(k) == []


def test_aktarimdaki_faaliyet_tedarikcide_yok(k: Path):
    _degistir(k / TED, "Tedarikçi - Alt Yüklenici", 5, **{"İF No": "İF-02"})
    s = _bulgu(k)
    assert len(s) == 2 and all(TED in m for m in s) and {"İF-01" in m for m in s} == {True, False}


def test_unvan_tam_eslesmiyorsa_tahmin_edilmez(k: Path):
    _degistir(k / TED, "Tedarikçi - Alt Yüklenici", 5, **{"İF No": "İF-03", "Unvan": "Bulut Deposu"})
    assert _bulgu(k) == []


# Ingilizce set -----------------------------------------------------------------
def test_ingilizce_set(tmp_path: Path):
    adlar = {a: ad.replace(" ", " EN ", 1) for a, ad in ADLAR.items()}
    k = _uret(tmp_path, "en", adlar)
    assert _bulgu(k) == []
    _yaz(k / adlar["ENV"], "Processing Inventory",
         {"İF No": "İF-01", "Organisation's role": "Data controller", "Transfer abroad": "Present", "Transfer no.": "AK-01",
          "Impact assessment required": "No"})
    _yaz(k / adlar["AKT"], "Transfer Abroad", {"Transfer no.": "AK-01", "İF No": "İF-01", "Recipient (name)": "Cloud GmbH"})
    _yaz(k / adlar["SAK"], "Retention and Disposal", {"Order": "1", "İF No": "İF-01"})
    _yaz(k / adlar["TED"], "Supplier - Subcontractor", {"Legal name": "Cloud GmbH", "İF No": "İF-01"})
    for no in ("A.1.5.2", "A.1.5.3", "A.1.5.4"):
        _beyan(k / adlar["BEY"], "27701 Annex A", no, "Related processing activity no.", "İF-01")
    assert _bulgu(k) == []
    _degistir(k / adlar["ENV"], "Processing Inventory", 5, **{"Transfer no.": None})
    _tek(k, "İF-01", adlar["ENV"])
