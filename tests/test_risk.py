#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ortak seviye kurali (ys_risk) ve risk formlarinin hesap sonuclari."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import openpyxl
import pytest

import hafiza
import ys_risk
from excel_yardim import excel_gerekli, hesapla
from test_kayitlar import _profil_yaz
from ys_xlsx import YSKayit

KOK = Path(__file__).resolve().parents[1]
TABLO = {5: "OYYYY", 4: "DOOYY", 3: "DDOOY", 2: "DDDOO", 1: "DDDDD"}
AD = {"D": "Düşük", "O": "Orta", "Y": "Yüksek"}


def test_seviye_tablosu_tasarimla_ayni():
    for etki, satir in TABLO.items():
        for o, harf in enumerate(satir, start=1):
            assert ys_risk.seviye(o, [etki]) == AD[harf], (o, etki)


@pytest.mark.parametrize(("o", "etkiler", "yukselt", "beklenen"), [
    (5, [None, 5], False, "EKSİK"), (None, [None], False, ""), (None, [3], False, "EKSİK"),
    (1, [5], False, "Orta"), (2, [5], False, "Yüksek"), (1, [2, 4], True, "Orta"),
    (1, [2, 4], False, "Düşük"), (5, [5], True, "Yüksek"), (None, [None], True, ""),
])
def test_seviye_kurali(o, etkiler, yukselt, beklenen):
    assert ys_risk.seviye(o, etkiler, yukselt) == beklenen


def _deneme_formu(yol: Path) -> Path:
    k = YSKayit("Örnek", "Deneme", "YS-FR-99")
    e = ["Kuruluş", "Kişi"]
    k.sayfa("Riskler", ["O", *e, "Kırılgan", "Seviye", "Makam", "Gerekçe"], [], bos_satir=60, formuller={
        "Seviye": ys_risk.seviye_formulu("O", e, yukselt='[Kırılgan]{r}="Evet"', zorunlu={"Kişi": '[Kırılgan]{r}<>""'}),
        "Makam": ys_risk.kabul_formulu("Seviye", e),
        "Gerekçe": ys_risk.gerekce_formulu("Seviye", "O", e, [('[Kırılgan]{r}="Evet"', "Kırılgan grup")])})
    ys_risk.matris_sayfasi(k, {"Kuruluş": ["a", "b", "c", "d", "e"]})
    return Path(k.kaydet(str(yol)))


@excel_gerekli
def test_seviye_formulu_excelde_ayni_sonucu_verir(tmp_path: Path):
    yol = _deneme_formu(tmp_path / "r.xlsx")
    satirlar = [{"O": o, "Kuruluş": e} for e in TABLO for o in range(1, 6)]
    satirlar += [{"O": 5, "Kişi": 5}, {"Kırılgan": "Evet"}, {"O": 1, "Kuruluş": 1, "Kişi": 1, "Kırılgan": "Evet"},
                 {"O": 5, "Kuruluş": 5, "Kırılgan": "Hayır"}]
    s = hesapla(yol, "Riskler", satirlar)
    beklenen = [AD[h] for x in TABLO.values() for h in x] + ["EKSİK", "", "Orta", "EKSİK"]
    assert [x["Seviye"] for x in s] == beklenen
    assert s[0]["Makam"] == "Risk sahibi + Üst yönetim" and s[5]["Makam"] == "Risk sahibi" and s[25]["Makam"] == ""
    assert "Etki 5" in s[0]["Gerekçe"] and s[5]["Gerekçe"] == "" and "Kırılgan grup" in s[27]["Gerekçe"]


@excel_gerekli
def test_tablo_degisince_seviye_degisir(tmp_path: Path):
    yol = _deneme_formu(tmp_path / "r.xlsx")
    s = hesapla(yol, "Riskler", [{"O": 2, "Kuruluş": 2}], {"Seviye Tablosu": {"C8": "Orta"}})
    assert s[0]["Seviye"] == "Orta"


@pytest.mark.parametrize("dil", ["tr", "en"])
def test_uzun_liste_ayri_sayfadan_okunur(tmp_path: Path, dil: str):
    secenek = [f"Seçenek {i} " + "x" * 30 for i in range(12)]
    ceviri = {s: s.replace("Seçenek", "Option") for s in secenek}
    ceviri.update({"Kayıt": "Record", "Tür": "Type", "Deneme": "Trial", "Örnek": "Sample"})
    k = YSKayit("Acme", "Deneme", "YS-FR-99", dil=dil, ceviri=ceviri)
    k.sayfa("Kayıt", ["Tür"], [], listeler={"Tür": secenek})
    wb = openpyxl.load_workbook(k.kaydet(str(tmp_path / "l.xlsx")))
    liste = "Listeler" if dil == "tr" else "Lists"
    assert wb.sheetnames[-1] == liste
    f = wb.worksheets[0].data_validations.dataValidation[0].formula1
    assert f.replace("'", "") == f"{liste}!$A$2:$A$13"
    assert wb[liste]["A2"].value.startswith("Seçenek 0" if dil == "tr" else "Option 0")


def test_risk_karti_ve_baski_alani(tmp_path: Path):
    k = YSKayit("Örnek", "Deneme", "YS-FR-99")
    k.sayfa("Riskler", ["Risk No", "Ad", "Not"], [["R-1", "a", "b"]], bos_satir=5)
    k.baski_alani("Riskler", "Ad")
    ys_risk.risk_karti(k, "Riskler")
    wb = openpyxl.load_workbook(k.kaydet(str(tmp_path / "k.xlsx")))
    assert wb["Riskler"].print_area.replace("$", "").endswith("A1:B10")
    assert [wb["Risk Kartı"].cell(r, 1).value for r in (5, 6)] == ["Ad", "Not"]
    assert "MATCH(" in wb["Risk Kartı"]["B5"].value


# ------------------------------------------------ standart formlarinin hesap sonuclari
def _uret(tmp_path: Path, skill: str, betik: str, hangi: str, *ek: str) -> Path:
    r = subprocess.run([sys.executable, str(KOK / "skills" / skill / "scripts" / betik), "--kurulus", "Örnek A.Ş.",
                        "--cikti", str(tmp_path), "--tarih", "2026-12-24", "--hangi", hangi, *ek],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr[-2000:]
    dosyalar = [x for x in tmp_path.glob("*.xlsx") if not x.name.startswith("~$")]
    assert len(dosyalar) == 1, dosyalar
    return dosyalar[0]


@excel_gerekli
def test_sla_bos_tedarikci_suresi_ok_sayilmaz(tmp_path: Path):
    yol = _uret(tmp_path, "iso-20000-1-dokuman-seti", "kayitlar_20000.py", "hizalama")
    sla, ola, uc = "SLA Süresi (saat)", "OLA Süresi (saat)", "UC Süresi (saat)"
    s = hesapla(yol, "Hizalama", [
        {sla: 8, ola: 6, "UC / Tedarikçi": "Barındırma firması"}, {sla: 8, ola: 6},
        {sla: 8, ola: 6, "UC / Tedarikçi": "Barındırma firması", uc: 4},
        {sla: 8, uc: 4, "OLA Sahibi (iç birim)": "Altyapı"}, {sla: 8, "UC / Tedarikçi": "Barındırma firması"}])
    assert [x["Hizalama Kontrolü"] for x in s] == ["EKSİK", "OK", "ÇELİŞKİ", "EKSİK", "EKSİK"]
    assert [x["Tampon (saat)"] for x in s] == ["", "2", "-2", "", ""]


@excel_gerekli
def test_isg_olum_ihtimali_kabul_edilebilir_cikmaz(tmp_path: Path):
    yol = _uret(tmp_path / "l", "iso-45001-dokuman-seti", "kayitlar_45001.py", "risk")
    s = hesapla(yol, "Risk Değerlendirme", [{"Olasılık": o, "Şiddet": e, "Kalan Şiddet": e}
                                            for o, e in ((1, 5), (2, 5), (1, 4), (5, 5), (1, 1))])
    assert [x["Risk Seviyesi"] for x in s] == ["Orta", "Orta", "Kabul Edilebilir", "Tolere Edilemez", "Önemsiz"]
    assert {x["Kalan Seviye"] for x in s} == {"EKSİK"}


@excel_gerekli
def test_isg_fine_kinney_olum_tabani(tmp_path: Path):
    yol = _uret(tmp_path / "f", "iso-45001-dokuman-seti", "kayitlar_45001.py", "risk", "--yontem", "fine-kinney")
    ws = openpyxl.load_workbook(yol)["Risk Değerlendirme"]
    bas = [c.value for c in ws[4] if c.value]
    o, f, e = (next(b for b in bas if b.startswith(x)) for x in ("Olasılık", "Frekans", "Şiddet"))
    s = hesapla(yol, "Risk Değerlendirme", [{o: 0.2, f: 0.5, e: 40}, {o: 0.2, f: 0.5, e: 7}, {o: 10, f: 10, e: 100}])
    assert [x["Risk Seviyesi"] for x in s] == ["Önemli", "Katlanılabilir", "Tolere Edilemez"]


@excel_gerekli
def test_isg_riskfirsat_eksik_etki(tmp_path: Path):
    yol = _uret(tmp_path, "iso-45001-dokuman-seti", "kayitlar_45001.py", "riskfirsat")
    dort = ["Yasal Etki (1-3)", "Operasyonel Etki (1-3)", "Finansal Etki (1-3)", "İtibar Etkisi (1-3)"]
    s = hesapla(yol, "Risk ve Fırsatlar", [{"Olasılık (1-5)": 5, dort[0]: 3}, {"Olasılık (1-5)": 5, dort[1]: 3},
                                           {"Olasılık (1-5)": 5, **{d: 3 for d in dort}}, {}])
    assert [x["Öncelik"] for x in s] == ["EKSİK", "EKSİK", "Yüksek", ""]


@excel_gerekli
def test_cevre_puansiz_boyut_onemsiz_sayilmaz(tmp_path: Path):
    yol = _uret(tmp_path, "iso-14001-dokuman-seti", "kayitlar_14001.py", "boyut")
    y, t = "Uygunluk Yükümlülüğü Var mı?", "İlgili Taraf Şikâyeti / Endişesi"
    puan = {"Şiddet": 1, "Olasılık / Sıklık": 1, "Kapsam": 1}
    s = hesapla(yol, "Çevre Boyutları", [{y: "Hayır", t: "Hayır"}, {y: "Hayır", t: "Evet"},
                                         {y: "Hayır", t: "Hayır", **puan}])
    assert [x["Önemli mi?"] for x in s] == ["EKSİK", "Önemli", "Önemsiz"]


@excel_gerekli
def test_cevre_filtre_yarim_yanit(tmp_path: Path):
    yol = _uret(tmp_path, "iso-14001-dokuman-seti", "kayitlar_14001.py", "boyut", "--yontem", "filtre")
    soru = [c.value for c in openpyxl.load_workbook(yol)["Çevre Boyutları"][4] if str(c.value)[:2] in
            ("S1", "S2", "S3", "S4", "S5")]
    s = hesapla(yol, "Çevre Boyutları", [{soru[0]: "Hayır"}, {soru[0]: "Evet"}, {x: "Hayır" for x in soru}, {}])
    assert [x["Önemli mi?"] for x in s] == ["EKSİK", "Önemli", "Önemsiz", ""]


def test_kvkk_madde_6_guncel_bentler():
    metin = (KOK / "skills/iso-27701-dokuman-seti/scripts/kayitlar_27701.py").read_text(encoding="utf-8")
    assert "m.6/2" not in metin
    for bent in "abcçdefg":
        assert f"m.6/3-{bent}" in metin, bent


# ------------------------------------------------------------------------- 27001
def _profil(tmp_path: Path, *standartlar: str) -> Path:
    yol = _profil_yaz(tmp_path / "00_HAFIZA" / "proje_profili.json", standart=standartlar[0], surum="2022", kapsam="Kapsam.")
    p = json.loads(yol.read_text(encoding="utf-8"))
    p["standartlar"] = [{**p["standartlar"][0], "kod": s, "surum": {"iso-27001": "2022"}.get(s, "2025")} for s in standartlar]
    hafiza.profil_yaz(yol, p)
    return yol


def _basliklar(yol: Path, sayfa: str) -> list[str]:
    return [c.value for c in openpyxl.load_workbook(yol)[sayfa][4] if c.value]


def _baski_sutunu(ws) -> int:
    son = ws.print_area.replace("$", "").split(":")[1]
    return openpyxl.utils.column_index_from_string(openpyxl.utils.cell.coordinate_from_string(son)[0])


BG = ("iso-27001-dokuman-seti", "kayitlar_27001.py")


@excel_gerekli
def test_27001_risk_uyari_ve_kabul_makami(tmp_path: Path):
    yol = _uret(tmp_path / "c", *BG, "risk", "--profil", str(_profil(tmp_path, "iso-27001", "iso-27701")))
    tam = {"Risk No": "R-BG-001", "Kaynak No": "VG-01", "Risk Senaryosu": "x", "Olasılık": 3, "Kuruluşa Etki": 5,
           "Karar": "Azalt", "Planlanan Kontroller (Ek A)": "A.8.5", "Aksiyon Sorumlusu": "BT", "Termin": "2027-01-31",
           "Artık Olasılık": 1, "Artık Kuruluşa Etki": 5, "Kabul": "Onaylandı", "Plan Onay Tarihi": "2026-12-01",
           "Artık Kabul Tarihi": "2026-12-01", "Üst Yönetim Onay Tarihi": "2026-12-02"}
    s = hesapla(yol, "Risk Envanteri", [
        tam, {k: v for k, v in tam.items() if k != "Artık Kabul Tarihi"},
        {**tam, "Kişisel Veri": "Evet"}, {**tam, "Kişisel Veri": "Evet", "İlgili Risk No": "R-KV-002"},
        {"Risk No": "R-BG-005", "Kaynak No": "VG-02", "Olasılık": 2, "Kuruluşa Etki": 3, "Karar": "Kabul et"},
        {k: v for k, v in tam.items() if k != "Termin"}, {},
        {k: v for k, v in tam.items() if k != "Üst Yönetim Onay Tarihi"}])
    assert (s[0]["Risk Seviyesi"], s[0]["Artık Seviye"], s[0]["Kabul Makamı"], s[0]["Uyarı"]) == (
        "Yüksek", "Orta", "Risk sahibi + Üst yönetim", "")
    assert s[7]["Uyarı"] == "Üst yönetim onay tarihi yok."      # iki onay da kaydedilir
    assert "kabul tarihi" in s[1]["Uyarı"]
    assert "27701" in s[2]["Uyarı"] and s[3]["Uyarı"] == ""
    assert s[4]["Artık Seviye"] == "Düşük" and s[4]["Kabul Makamı"] == "Risk sahibi" and "kabul tarihi" in s[4]["Uyarı"]
    assert "termin" in s[5]["Uyarı"]
    assert {s[6][x] for x in ("Risk Seviyesi", "Artık Seviye", "Kabul Makamı", "Uyarı", "Seviye Gerekçesi")} == {""}


@excel_gerekli
def test_27001_tek_basina_kisi_etkisi_ister(tmp_path: Path):
    yol = _uret(tmp_path, *BG, "risk")
    p = {"Risk No": "R-BG-001", "Olasılık": 2, "Kuruluşa Etki": 2}
    s = hesapla(yol, "Risk Envanteri", [{**p, "Kişisel Veri": "Evet"}, {**p, "Kişisel Veri": "Evet", "Kişiye Etki": 5},
                                        {**p, "Kişisel Veri": "Hayır"}])
    assert [x["Risk Seviyesi"] for x in s] == ["EKSİK", "Yüksek", "Düşük"]


def test_27001_formlarin_yapisi(tmp_path: Path):
    yol = _uret(tmp_path / "r", *BG, "risk", "--profil", str(_profil(tmp_path, "iso-27001", "iso-27701")))
    wb = openpyxl.load_workbook(yol)
    assert {"Risk Envanteri", "Fırsatlar", "Seviye Tablosu", "Risk Kartı", "Özet"} <= set(wb.sheetnames)
    ws = wb["Risk Envanteri"]
    assert _baski_sutunu(ws) == 14 and ws.page_setup.orientation == "landscape" and ws.page_setup.fitToWidth == 1
    assert "Kişiye Etki" not in _basliklar(yol, "Risk Envanteri")
    assert not any("DOLDURULACAK" in str(c.value) for w in wb for r in w.iter_rows() for c in r)
    varlik = _basliklar(_uret(tmp_path / "v", *BG, "varlik"), "Varlık Envanteri")
    assert varlik[0] == "VG No" and {"Üye Sayısı", "Ayrıntılı Liste Yeri", "Süreç No", "Son Karşılaştırma",
                                     "Risk Görülmedi Gerekçesi"} <= set(varlik)
    assert not {"İlgili Riskler", "Saklama Süresi"} & set(varlik)
    assert "İlgili Risk No" in _basliklar(_uret(tmp_path / "s", *BG, "soa"), "27001 Ek A")
    assert "Etkilediği Risk No" in _basliklar(_uret(tmp_path / "d", *BG, "dof"), "DÖF Takip")


@excel_gerekli
def test_27001_varlik_kritikligi(tmp_path: Path):
    s = hesapla(_uret(tmp_path, *BG, "varlik"), "Varlık Envanteri", [
        {"Gizlilik": 1, "Bütünlük": 3, "Erişilebilirlik": 2}, {"Gizlilik": 3}, {}])
    assert [x["Kritiklik"] for x in s] == ["Yüksek", "EKSİK", ""]


# ------------------------------------------------------------------------- 27701
KV = ("iso-27701-dokuman-seti", "kayitlar_27701.py")


@excel_gerekli
def test_27701_iki_boyut_ve_kirilgan_grup(tmp_path: Path):
    o, ku, ki, kg = "Olasılık", "Kuruluşa Etki", "Kişiye Etki", "Kırılgan Grup"
    s = hesapla(_uret(tmp_path, *KV, "risk"), "Risk Envanteri", [
        {o: 5, ki: 5}, {o: 1, ku: 2, ki: 5}, {o: 1, ku: 1, ki: 1, kg: "Evet"}, {kg: "Evet"},
        {o: 1, ku: 1, ki: 1, kg: "Hayır", "Artık Olasılık": 1, "Artık Kuruluşa Etki": 1},
        {"Risk No": "R-KV-001", o: 1, ku: 1, ki: 1}])
    assert [x["Risk Seviyesi"] for x in s] == ["EKSİK", "Orta", "Orta", "", "Düşük", "Düşük"]
    assert "Kırılgan grup" in s[2]["Seviye Gerekçesi"] and s[1]["Kabul Makamı"] == "Risk sahibi + Üst yönetim"
    assert s[4]["Artık Seviye"] == "EKSİK" and "Kırılgan grup" in s[5]["Uyarı"]


def test_27701_formlarin_yapisi(tmp_path: Path):
    env = _uret(tmp_path / "e", *KV, "envanter")
    wb = openpyxl.load_workbook(env)
    bas = _basliklar(env, "İşleme Envanteri")
    assert bas[0] == "İF No" and {"Süreç No", "VG No", "Alıcı Grubu", "Adına İşlenen Veri Sorumlusu", "ED No",
                                  "Risk Görülmedi Gerekçesi"} <= set(bas)
    ws = wb["İşleme Envanteri"]
    renk = {c.value: c.fill.fgColor.rgb for c in ws[4] if c.value}
    assert renk["Hukuki Sebep"] == renk["İF No"] != renk["Adına İşlenen Veri Sorumlusu"] == renk["ED No"]
    assert _baski_sutunu(ws) <= 16 and "Faaliyet Kartı" in wb.sheetnames
    ws = openpyxl.load_workbook(_uret(tmp_path / "r", *KV, "risk"))["Risk Envanteri"]
    assert _baski_sutunu(ws) <= 16 and "ED No" in [c.value for c in ws[4]]
    assert "Etkilediği Risk No" in _basliklar(_uret(tmp_path / "d", *KV, "dof"), "DÖF Takip")
    yol = _uret(tmp_path / "p", *KV, "dpia")
    wb = openpyxl.load_workbook(yol)
    assert {"Eşik Kriterleri", "Ön Değerlendirme", "Değerlendirme", "Kişiye Etkiler", "Değerlendirme Kartı",
            "Seviye Tablosu"} <= set(wb.sheetnames)
    bas = _basliklar(yol, "Değerlendirme")
    assert bas[:2] == ["ED No", "İF No"] and {"Gereklilik", "Ölçülülük", "Daha Az Veri Seçeneği", "İlgili Kişilerin Görüşü",
                                               "İlgili ED No", "Onay Tarihi", "Kaydın Saklama Süresi"} <= set(bas)
    assert "Risk No" in _basliklar(yol, "Kişiye Etkiler")


# ------------------------------------------------------------------------- 42001
YZ = ("iso-42001-dokuman-seti", "kayitlar_42001.py")


@excel_gerekli
def test_42001_uc_etki_boyutu(tmp_path: Path):
    o, a, b, c = "Olasılık", "Kuruluşa Etki", "Bireye / Gruba Etki", "Topluma Etki"
    s = hesapla(_uret(tmp_path, *YZ, "risk"), "Risk Envanteri", [
        {o: 3, a: 2, b: 2}, {o: 3, a: 1, b: 1, c: 4, "Zarar Geri Çevrilebilir mi": "Evet"}, {o: 1, a: 1, b: 1, c: 1, "Kırılgan Grup": "Evet"}])
    assert [x["Risk Seviyesi"] for x in s] == ["EKSİK", "Orta", "Orta"]


@excel_gerekli
def test_42001_geri_cevrilemez_zarar_bir_basamak(tmp_path: Path):
    s_, o, t, k = "Şiddet (1-5)", "Olasılık (1-5)", "Tersine Çevrilebilir mi", "Kırılgan Grup mu"
    s = hesapla(_uret(tmp_path, *YZ, "etki"), "Etkiler", [
        {s_: 5, o: 1, t: "Hayır"}, {s_: 5, o: 1, t: "Evet"}, {s_: 1, o: 1, k: "Evet", t: "Evet"},
        {s_: 3, o: 1, t: "Hayır"}, {s_: 4, o: 1, t: "Hayır", k: "Evet"}, {s_: 4, o: 1}, {s_: 3}, {},
        {s_: 1, o: 1, t: "Evet", k: "Hayır"}])
    assert [x["Öncelik"] for x in s] == ["Yüksek", "Orta", "Orta", "Düşük", "Orta", "EKSİK", "EKSİK", "", "Düşük"]
    assert "geri çevrilemez" in s[0]["Öncelik Gerekçesi"].lower()


def test_42001_formlarin_yapisi(tmp_path: Path):
    env = _uret(tmp_path / "e", *YZ, "envanter")
    bas = _basliklar(env, "YZ Sistem Envanteri")
    assert bas[0] == "YZ No" and {"Süreç No", "İF No", "VG No", "ED No", "Risk Görülmedi Gerekçesi"} <= set(bas)
    assert _baski_sutunu(openpyxl.load_workbook(env)["YZ Sistem Envanteri"]) <= 16
    etki = _uret(tmp_path / "k", *YZ, "etki")
    wb = openpyxl.load_workbook(etki)
    assert {"Değerlendirme", "Etkiler", "Öngörülebilir Hatalar", "İnsan Gözetimi", "Adillik Ölçümleri",
            "Değerlendirme Kartı"} <= set(wb.sheetnames)
    bas = _basliklar(etki, "Değerlendirme")
    assert bas[:2] == ["ED No", "YZ No"]
    # B.5.3'un yedi basligi: olumlu/olumsuz etki Etkiler'de, hatalar Ongorulebilir Hatalar'da, kalani burada
    assert {"Kullanım Amacı", "Öngörülebilir Amaç Dışı Kullanım", "Sistemin Karmaşıklığı", "İnsanın Rolü",
            "İlgili Kişi Grupları", "İstihdam ve Beceriye Etki", "Kaydın Saklama Süresi", "Değişen Bileşen (BL No)",
            "İlgili ED No"} <= set(bas)
    assert {"Fayda", "Potansiyel Olumsuz Etki", "Kalan Öncelik", "Risk No"} <= set(_basliklar(etki, "Etkiler"))
    assert not {"Termin", "Sorumlu"} & set(_basliklar(etki, "Etkiler"))       # yalniz risk formunda yazilir
    assert {"Hata", "Nasıl Fark Edilir", "Azaltıcı Önlem", "BL No", "Risk No"} <= set(_basliklar(etki, "Öngörülebilir Hatalar"))
    ws = openpyxl.load_workbook(_uret(tmp_path / "r", *YZ, "risk"))["Risk Envanteri"]
    assert _baski_sutunu(ws) <= 17
    assert not any("YS-YZ-FR-04'e yazılır" in (c.comment.text if c.comment else "") for c in ws[4])
    assert "Etkilediği Risk No" in _basliklar(_uret(tmp_path / "d", *YZ, "dof"), "DÖF Takip")


def test_42001_eklenti_senkronu_yeni_numarayi_korur(tmp_path: Path):
    """aktar --mevcut: 4. satir basligi okunur, YZ No ve 42001 alanlari korunur, yeni sisteme sonraki no verilir."""
    betik = KOK / "skills/iso-42001-dokuman-seti/scripts/envanter_senkron.py"
    y = tmp_path / "ai-systems.yaml"

    def calistir(*a: str) -> None:
        r = subprocess.run([sys.executable, str(betik), *a], capture_output=True, text=True, encoding="utf-8",
                           env={**os.environ, "PYTHONUTF8": "1"})
        assert r.returncode == 0, r.stderr[-1500:]

    y.write_text("systems:\n- {id: sys-001, name: Asistan, status: in_production}\n", encoding="utf-8")
    bir, iki = tmp_path / "bir.xlsx", tmp_path / "iki.xlsx"
    calistir("aktar", "--yaml", str(y), "--kurulus", "Örnek", "--cikti", str(bir))
    wb = openpyxl.load_workbook(bir)
    ws = wb["YZ Sistem Envanteri"]
    idx = {c.value: c.column for c in ws[4]}
    assert ws.cell(5, idx["YZ No"]).value == "YZ-01" and ws.cell(5, idx["Eklenti Kaydı No"]).value == "sys-001"
    ws.cell(5, idx["Yasak Kullanım"]).value = "Hasar kararı"
    wb.save(bir)
    y.write_text("systems:\n- {id: sys-002, name: Sınıflandırıcı}\n- {id: sys-001, name: Asistan}\n", encoding="utf-8")
    calistir("aktar", "--yaml", str(y), "--kurulus", "Örnek", "--cikti", str(iki), "--mevcut", str(bir))
    ws = openpyxl.load_workbook(iki)["YZ Sistem Envanteri"]
    satir = {ws.cell(r, idx["Eklenti Kaydı No"]).value: r for r in (5, 6)}
    assert ws.cell(satir["sys-001"], 1).value == "YZ-01" and ws.cell(satir["sys-002"], 1).value == "YZ-02"
    assert ws.cell(satir["sys-001"], idx["Yasak Kullanım"]).value == "Hasar kararı"


@excel_gerekli
def test_gerekce_yalniz_gercek_yukseltmeyi_bir_kez_yazar(tmp_path: Path):
    s_, o, t, k = "Şiddet (1-5)", "Olasılık (1-5)", "Tersine Çevrilebilir mi", "Kırılgan Grup mu"
    s = [x["Öncelik Gerekçesi"] for x in hesapla(_uret(tmp_path, *YZ, "etki"), "Etkiler", [
        {s_: 4, o: 1, t: "Hayır", k: "Evet"}, {s_: 5, o: 2, t: "Hayır", k: "Hayır"}, {s_: 1, o: 1, t: "Evet", k: "Hayır"}])]
    assert s[0] == "Kırılgan grup. Zarar geri çevrilemez. Bir basamak yükseltildi."
    assert s[1] == "Zarar geri çevrilemez. Tablo sonucu zaten Yüksek."
    assert s[2] == ""


@pytest.mark.parametrize("uretec,hangi,sayfa,tarih", [
    (BG, "varlik", "Varlık Envanteri", "Son Karşılaştırma"), (KV, "envanter", "İşleme Envanteri", "Son Güncelleme"),
    (YZ, "envanter", "YZ Sistem Envanteri", "Devreye Alma Tarihi"),
    (YZ, "envanter", "Sistem Bileşenleri", "Son Kontrol Tarihi"), (YZ, "risk", "Risk Envanteri", "Termin"), (YZ, "etki", "Değerlendirme", "Onay Tarihi"),
    (YZ, "etki", "Etkiler", None), (KV, "dpia", "Değerlendirme", "Onay Tarihi"), (KV, "dpia", "Kişiye Etkiler", None),
    (KV, "dpia", "Ön Değerlendirme", "Değerlendirme Tarihi")])
def test_tarih_sutunu_bicimli_ve_sayfa_okunur(tmp_path: Path, uretec, hangi, sayfa, tarih):
    ws = openpyxl.load_workbook(_uret(tmp_path, *uretec, hangi))[sayfa]
    if tarih:
        h = next(c for c in ws[4] if c.value == tarih)
        assert ws.cell(5, h.column).number_format == "DD.MM.YYYY"
    genislik = sum(ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width for i in range(1, _baski_sutunu(ws) + 1))
    assert genislik <= 245, genislik          # daha genisi A4'te okunmayacak kadar kuculur


GERI = "Zarar Geri Çevrilebilir mi"


@excel_gerekli
def test_42001_risk_geri_cevrilemez_zarar_ve_makam(tmp_path: Path):
    """Kisi veya toplum etkisi 4-5 iken geri cevrilemeyen zarar bir basamak yukseltir; artik seviyede de gecerlidir."""
    o, a, b, c, kg = "Olasılık", "Kuruluşa Etki", "Bireye / Gruba Etki", "Topluma Etki", "Kırılgan Grup"
    p = {o: 3, a: 1, b: 4, c: 1}
    artik = {"Artık Olasılık": 1, "Artık Kuruluşa Etki": 1, "Artık Bireye / Gruba Etki": 4, "Artık Topluma Etki": 1}
    s = hesapla(_uret(tmp_path, *YZ, "risk"), "Risk Envanteri", [
        {**p, GERI: "Hayır"}, {**p, GERI: "Kısmen"}, p, {**p, b: 1, c: 5, o: 1, GERI: "Hayır"},
        {o: 1, a: 1, b: 4, c: 1, GERI: "Hayır", kg: "Evet"},           # ikisi birlikte yine bir basamak
        {**p, a: 5, b: 3, o: 1, GERI: "Hayır"},                         # yalniz kurulus etkisi yuksek: kural islemez
        {**p, b: 3}, {**p, GERI: "Hayır", **artik}, {**p, GERI: "Hayır", **artik, "Artık Bireye / Gruba Etki": 3}])
    assert [x["Risk Seviyesi"] for x in s] == [
        "Yüksek", "Orta", "EKSİK", "Yüksek", "Orta", "Orta", "Orta", "Yüksek", "Yüksek"]
    assert (s[7]["Artık Seviye"], s[8]["Artık Seviye"]) == ("Orta", "Düşük")
    assert "Zarar geri çevrilemez." in s[0]["Seviye Gerekçesi"] and "geri çevrilemez" not in s[5]["Seviye Gerekçesi"]
    assert (s[0]["Kabul Makamı"], s[1]["Kabul Makamı"]) == ("Üst yönetim", "Belirlenen yönetim")


@excel_gerekli
@pytest.mark.parametrize("uretec", [KV, YZ])
def test_ozel_korunma_aciklamasi_istenir(tmp_path: Path, uretec):
    kisi, ac, kg = "Özel Korunma Gerektiren Kişi", "Özel İhtiyaç ve Kırılgan Grup Açıklaması", "Kırılgan Grup"
    p = {"Risk No": "R-1", kg: "Hayır"}
    s = [x["Uyarı"] for x in hesapla(_uret(tmp_path, *uretec, "risk"), "Risk Envanteri", [
        {**p, kisi: "Çocuk"}, {**p, kisi: "Çocuk", ac: "Veli onayı alınır."}, {**p, kisi: "Yok"}])]
    assert "Özel ihtiyacın nasıl karşılandığı yazılmamış." in s[0] and s[1] == s[2] == ""


# ---------------------------------------------------------------- 42001 bilesenler
B = "Sistem Bileşenleri"
TAM = [{"BL No": "BL-01", "YZ No": "YZ-01, YZ-02", "Tür": "Model veya karar kuralı", "Bileşen Adı": "Dil modeli", "Sürüm": "2",
        "Sorumlu": "BT", "Değişirse Ne Yapılır": "Yeniden dene", "Durum": "Aktif"},
       {"BL No": "BL-02", "YZ No": "YZ-01", "Tür": "Bilgi kaynağı", "Bileşen Adı": "Ders notları", "Sorumlu": "BT", "Durum": "Aktif"},
       {"BL No": "BL-03", "YZ No": "YZ-01", "Tür": "İşlem altyapısı", "Bileşen Adı": "Bulut", "Sorumlu": "BT", "Durum": "Aktif"},
       {"BL No": "BL-04", "YZ No": "YZ-01", "Tür": "İnsan gözetimi rolü", "Bileşen Adı": "Uygulanmaz", "Durum": "Uygulanmaz",
        "Not": "Öneri yalnız ekranda kalır"}]


def _hucreler(yol: Path, sayfa: str, satirlar: list[dict]) -> dict[str, dict[str, object]]:
    from openpyxl.utils import get_column_letter
    bas = _basliklar(yol, sayfa)
    return {sayfa: {f"{get_column_letter(bas.index(a) + 1)}{r}": d for r, s in enumerate(satirlar, start=5) for a, d in s.items()}}


def _bilesen_hucreleri(satirlar: list[dict]) -> dict[str, dict[str, object]]:
    from openpyxl.utils import get_column_letter
    sys.path.insert(0, str(KOK / "skills" / YZ[0] / "scripts"))
    try:
        import kayitlar_42001 as K
    finally:
        sys.path.pop(0)
    bas = [x[0] for x in K.BILESEN_SUTUNLARI]
    return {B: {f"{get_column_letter(bas.index(a) + 1)}{r}": d for r, s in enumerate(satirlar, start=5) for a, d in s.items()}}


@excel_gerekli
def test_42001_bilesen_asgari_icerik(tmp_path: Path):
    """Ortak bilesen iki sisteme de sayilir; YZ-1 ile YZ-01, YZ-01 ile YZ-010 karismaz."""
    s = hesapla(_uret(tmp_path, *YZ, "envanter"), "YZ Sistem Envanteri", [
        {"YZ No": "YZ-01", "Durum": "Aktif"}, {"YZ No": "YZ-02", "Durum": "Aktif"}, {"YZ No": "YZ-010", "Durum": "Pilot"},
        {"YZ No": "YZ-04", "Durum": "Planlanan"}, {}], _bilesen_hucreleri(TAM))
    u = [x["Bileşen Uyarısı"] for x in s]
    assert u[0] == "" and u[3] == u[4] == ""
    assert u[1] == "Veri veya bilgi kaynağı yok. İşlem yeri yok. Gözetim rolü yok."
    assert u[2].startswith("Model veya karar kuralı yok.")


@excel_gerekli
def test_42001_bilesen_uyarilari(tmp_path: Path):
    p = {"BL No": "BL-01", "YZ No": "YZ-01", "Tür": "Model veya karar kuralı", "Sürüm": "Sağlayıcı açıklamıyor",
         "Sorumlu": "BT", "Durum": "Aktif"}
    s = [x["Uyarı"] for x in hesapla(_uret(tmp_path, *YZ, "envanter"), B, [
        p, {**p, "Değişirse Ne Yapılır": "Yalnız kaydet"}, {**p, "Sürüm": ""}, {**p, "YZ No": ""},
        {**p, "Tür": "Veri seti"}, {**p, "Tür": "Bağlantı (API)", "Değişirse Ne Yapılır": "Yalnız kaydet"},
        {"BL No": "BL-02", "YZ No": "YZ-01", "Durum": "Uygulanmaz"}, {}])]
    assert s[0] == s[5] == s[7] == ""
    assert "yeniden denenir" in s[1] and "Sürüm" in s[2] and "YZ No" in s[3] and "VS" in s[4] and "gerekçe" in s[6].lower()


@excel_gerekli
def test_42001_sistem_karti_bilesenleri_gosterir(tmp_path: Path):
    yol = _uret(tmp_path, *YZ, "envanter")
    ws = openpyxl.load_workbook(yol)["Sistem Kartı"]
    ilk = next(r for r in range(5, ws.max_row + 1) if ws.cell(r, 1).value == "Bileşen 1")
    h = _bilesen_hucreleri(TAM)
    h["YZ Sistem Envanteri"] = {"A5": "YZ-01", "A6": "YZ-02"}
    for no, beklenen in (("YZ-01", ["Dil modeli", "Ders notları", "Bulut", "Uygulanmaz", ""]), ("YZ-02", ["Dil modeli", ""])):
        h["Sistem Kartı"] = {"B3": no, "A4": "Alan", "B4": "Değer"}     # yardimci basliklari 4. satirdan okur
        s = hesapla(yol, "Sistem Kartı", [{} for _ in range(ws.max_row - 4)], h)
        goren = [x["Değer"] for x in s][ilk - 5:ilk - 5 + len(beklenen)]
        assert all((b in g) if b else g == "" for b, g in zip(beklenen, goren)), goren


def _olcekli(tmp_path: Path, olcek: str) -> Path:
    yol = _profil(tmp_path, "iso-42001")
    p = json.loads(yol.read_text(encoding="utf-8"))
    p["olcek"] = olcek
    yol.write_text(json.dumps(p, ensure_ascii=False), encoding="utf-8")
    return yol


def test_42001_bilesenler_tek_dosyada_tutulur(tmp_path: Path):
    """Buyuk olcekte ayri dosya (YS-YZ-LS-02), diger olceklerde envanterin ikinci sayfasi; ikisi birden olmaz."""
    betik = KOK / "skills" / YZ[0] / "scripts" / YZ[1]
    for olcek, ayri in (("kobi", False), ("kurumsal", True)):
        (tmp_path / olcek).mkdir()
        cikti = tmp_path / olcek / "c"
        r = subprocess.run([sys.executable, str(betik), "--profil", str(_olcekli(tmp_path / olcek, olcek)), "--cikti", str(cikti),
                            "--hangi", "envanter,kaynak"], capture_output=True, text=True, encoding="utf-8",
                           env={**os.environ, "PYTHONUTF8": "1"})
        assert r.returncode == 0, r.stderr[-1500:]
        env = openpyxl.load_workbook(next(cikti.glob("YS-YZ-LS-04*")))
        assert (B in env.sheetnames) is not ayri
        ls2 = list(cikti.glob("YS-YZ-LS-02*"))
        assert bool(ls2) is ayri
        if ayri:
            wb = openpyxl.load_workbook(ls2[0])
            assert {B, "Sistemler"} <= set(wb.sheetnames)
            assert "Bileşen Uyarısı" not in [c.value for c in env["YZ Sistem Envanteri"][4]]
        else:
            assert "YS-YZ-LS-04" in r.stdout          # neden uretilmedigi soylenir


def test_42001_bilesen_sayfasi_ve_kaynak_numaralari(tmp_path: Path):
    ws = openpyxl.load_workbook(_uret(tmp_path / "e", *YZ, "envanter"))[B]
    bas = [c.value for c in ws[4]]
    assert bas[:12] == ["BL No", "YZ No", "Tür", "Bileşen Adı", "Ne İşe Yarar", "Sağlayıcı", "Sürüm", "Yaşam Döngüsü Aşaması",
                        "Sorumlu", "Bağlı Kayıt No", "Değişirse Ne Yapılır", "Durum"]
    assert _baski_sutunu(ws) == 12
    assert {"Kaynağı Kim Sağlıyor", "Lisans veya Kullanım Koşulu", "Çalıştığı Yer", "Kişisel Veri Görüyor mu",
            "Değişikliği Nasıl Öğreniyoruz", "Yedek Seçenek", "Maliyet ve Çevreye Etki", "Son Kontrol Tarihi", "Not"} <= set(bas)
    veri = _basliklar(_uret(tmp_path / "v", *YZ, "veri"), "Veri Kaynakları")
    assert veri[0] == "Veri Seti No" and {"Veri Kategorisi", "Son Güncelleme", "İmha Yöntemi"} <= set(veri)
    assert _basliklar(_uret(tmp_path / "s", *YZ, "saglayici"), "Sağlayıcılar")[0] == "Sağlayıcı No"


def test_42001_senkron_bilesenleri_korur(tmp_path: Path):
    betik = KOK / "skills" / YZ[0] / "scripts" / "envanter_senkron.py"
    y, bir, iki = tmp_path / "a.yaml", tmp_path / "bir.xlsx", tmp_path / "iki.xlsx"
    y.write_text("systems:\n- {id: sys-001, name: Asistan}\n", encoding="utf-8")

    def aktar(*a: str) -> None:
        r = subprocess.run([sys.executable, str(betik), "aktar", "--yaml", str(y), "--kurulus", "Örnek", *a],
                           capture_output=True, text=True, encoding="utf-8", env={**os.environ, "PYTHONUTF8": "1"})
        assert r.returncode == 0, r.stderr[-1500:]

    aktar("--cikti", str(bir))
    wb = openpyxl.load_workbook(bir)
    for adres, d in _bilesen_hucreleri(TAM)[B].items():
        wb[B][adres] = d
    wb.save(bir)
    aktar("--cikti", str(iki), "--mevcut", str(bir))
    ws = openpyxl.load_workbook(iki)[B]
    assert [ws.cell(r, 1).value for r in range(5, 9)] == ["BL-01", "BL-02", "BL-03", "BL-04"] and ws["D6"].value == "Ders notları"


# ------------------------------------------------------- etki degerlendirmeleri
S, O, KS, KO = "Şiddet (1-5)", "Olasılık (1-5)", "Kalan Şiddet", "Kalan Olasılık"


@excel_gerekli
def test_27701_on_degerlendirme_her_faaliyet_icin_sonuc_ister(tmp_path: Path):
    p = {"İF No": "İF-01", "Değerlendirme Tarihi": "2026-12-01"}
    u = [x["Uyarı"] for x in hesapla(_uret(tmp_path, *KV, "dpia"), "Ön Değerlendirme", [
        p, {**p, "Sonuç": "Gerekli"}, {**p, "Sonuç": "Gerekli", "ED No": "ED-KV-01", "Karşılanan Kriterler": "2"},
        {**p, "Sonuç": "Gerekli değil"}, {**p, "Sonuç": "Gerekli değil", "Gerekçe": "x"},
        {**p, "Sonuç": "Gerekli değil", "Gerekçe": "x", "Karşılanan Kriterler": "3"}, {}])]
    assert "Sonuç" in u[0] and "ED No" in u[1] and u[2] == u[4] == u[6] == ""
    assert "Gerekçe" in u[3] and "kriter" in u[5].lower()


@excel_gerekli
@pytest.mark.parametrize("uretec,hangi,sayfa,no", [(KV, "dpia", "Kişiye Etkiler", "ED-KV-0"), (YZ, "etki", "Etkiler", "ED-YZ-0")])
def test_etki_satirlari_ve_kalan_en_yuksek(tmp_path: Path, uretec, hangi, sayfa, no):
    """Her zarar ayri satirdir; degerlendirme, kendi satirlarinin en yuksek kalan seviyesini gosterir."""
    yol = _uret(tmp_path, *uretec, hangi)
    z = {"Potansiyel Olumsuz Etki": "x", "Kırılgan Grup mu": "Hayır"}
    satir = [{**z, "ED No": no + "1", S: 3, O: 5, "Azaltıcı Önlem": "y", KS: 3, KO: 1}, {**z, "ED No": no + "1", S: 3, O: 3, KS: 3, KO: 3, "Risk No": "R-1"},
             {**z, "ED No": no + "2", S: 2, O: 1, KS: 2, KO: 1}, {**z, "ED No": no + "3", S: 3, O: 3, "Azaltıcı Önlem": "y", "Risk No": "R-3"},
             {**z, "ED No": no + "2", "Kırılgan Grup mu": "Evet", S: 1, O: 1, KS: 1, KO: 1, "Risk No": "R-2"},
             {**z, "ED No": no + "4", S: 2, O: 1}]                 # onlem yoksa seviye aynen kalir
    s = hesapla(yol, sayfa, satir)
    assert [x["Öncelik"] for x in s] == ["Yüksek", "Orta", "Düşük", "Orta", "Orta", "Düşük"]
    assert [x["Kalan Öncelik"] for x in s] == ["Düşük", "Orta", "Düşük", "", "Orta", "Düşük"]
    assert "Risk No" in s[0]["Uyarı"] and s[1]["Uyarı"] == s[2]["Uyarı"] == "" and "Kalan" in s[3]["Uyarı"]
    d = hesapla(yol, "Değerlendirme", [{"ED No": no + str(i)} for i in (1, 2, 3, 4)] + [{}], _hucreler(yol, sayfa, satir))
    assert [x["Kalan En Yüksek Seviye"] for x in d] == ["Orta", "Orta", "EKSİK", "Düşük", ""]


ORTAK_SATIR = "Toplum: Uygulanmayan alanlar"


@excel_gerekli
def test_42001_uygulanmayan_toplum_alanlari_tek_satirda(tmp_path: Path):
    """Nedeni ortak satirda yazilan toplum alani eksik sayilmaz; adi gecmeyen alan eksik kalir. Kisi alanlari birlestirilmez."""
    yol = _uret(tmp_path, *YZ, "etki")
    assert "Etkilenen Kitle Büyüklüğü" not in _basliklar(yol, "Etkiler")
    satir = [{"ED No": "ED-YZ-01", "Etki Alanı": ORTAK_SATIR,
              "Potansiyel Olumsuz Etki": "Uygulanmıyor. Ekonomi: pilot küçüktür. Kültür ve değerler: ders metni dışına çıkmaz. Adillik ve ayrımcılık: yok."}]
    d = hesapla(yol, "Değerlendirme", [{"ED No": "ED-YZ-01"}, {"ED No": "ED-YZ-02"}], _hucreler(yol, "Etkiler", satir))
    eksik = d[0]["Yazılmayan Etki Alanları"]
    assert "Ekonomi" not in eksik and "Kültür" not in eksik and "Toplum: Çevre" in eksik and "Kişi: Adillik" in eksik
    assert ORTAK_SATIR not in eksik and "Toplum: Ekonomi" in d[1]["Yazılmayan Etki Alanları"]


@excel_gerekli
def test_42001_degerlendirilmeyen_alanlar_ve_bos_baslik(tmp_path: Path):
    yol = _uret(tmp_path, *YZ, "etki")
    alanlar = next(dv for dv in openpyxl.load_workbook(yol)["Etkiler"].data_validations.dataValidation if "Listeler" in dv.formula1)
    wb = openpyxl.load_workbook(yol)
    ws = wb["Listeler"]
    sutun = alanlar.formula1.split("$")[1]
    liste = [c.value for c in ws[sutun][1:] if c.value]
    assert sum(x.startswith("Kişi: ") for x in liste) == 10 and sum(x.startswith("Toplum: ") for x in liste) == 6
    liste.remove(ORTAK_SATIR)
    hepsi = [{"ED No": "ED-YZ-01", "Etki Alanı": a} for a in liste]
    s = hesapla(yol, "Değerlendirme", [{"ED No": "ED-YZ-01"}, {"ED No": "ED-YZ-02"}], _hucreler(yol, "Etkiler", hepsi[:-1]))
    assert s[0]["Yazılmayan Etki Alanları"] == liste[-1] and s[1]["Yazılmayan Etki Alanları"].count("Kişi:") == 10
    assert "başlık boş" in s[0]["Uyarı"]


@excel_gerekli
@pytest.mark.parametrize("uretec,hangi,sayfa", [(KV, "dpia", "Kişiye Etkiler"), (YZ, "etki", "Etkiler")])
def test_degerlendirme_karti_zararlari_gosterir(tmp_path: Path, uretec, hangi, sayfa):
    yol = _uret(tmp_path, *uretec, hangi)
    ws = openpyxl.load_workbook(yol)["Değerlendirme Kartı"]
    ilk = next(r for r in range(5, ws.max_row + 1) if ws.cell(r, 1).value == "Zarar 1")
    h = _hucreler(yol, sayfa, [{"ED No": n, "Potansiyel Olumsuz Etki": z} for n, z in (("E-1", "aaa"), ("E-2", "bbb"), ("E-1", "ccc"))])
    h["Değerlendirme"] = {"A5": "E-1"}
    h["Değerlendirme Kartı"] = {"B3": "E-1", "A4": "Alan", "B4": "Değer"}
    d = [x["Değer"] for x in hesapla(yol, "Değerlendirme Kartı", [{} for _ in range(ws.max_row - 4)], h)][ilk - 5:]
    assert d[0].startswith("aaa") and d[1].startswith("ccc") and d[2] == ""


@excel_gerekli
def test_42001_cift_zincir_bilesen_ve_kisisel_veri(tmp_path: Path):
    e = "Evet"
    risk = dict.fromkeys(["Envanterde var mı", "Bileşenleri kayıtlı mı", "Risk kaydı var mı", "Risk işleme kararı var mı",
                          "SoA'ya bağlı mı"], e)
    etki = dict.fromkeys(["Etki değerlendirmesi var mı", "Azaltıcı önlem tanımlı mı", "İzleme metriği var mı",
                          "Şeffaflık taahhüdü var mı"], e)
    kv = "Kişisel veri varsa ED-KV kaydı var mı"
    s = hesapla(_uret(tmp_path, *YZ, "zincir"), "Çift Zincir", [
        {**risk, **etki, kv: "Gerekmiyor"}, {**risk, **etki, kv: "Hayır", "Bileşenleri kayıtlı mı": "Hayır"}, {}])
    assert [(x["Risk Zinciri"], x["Etki Zinciri"]) for x in s] == [("OK", "OK"), ("EKSİK", "EKSİK"), ("", "")]


def test_dpia_esik_cevaplari_ve_saglayici_satirlari(tmp_path: Path, monkeypatch):
    """Kurulusun esik karari ve saglayici satirlari uretimde forma yazilir."""
    import importlib
    for s in ("iso-27701-dokuman-seti", "iso-42001-dokuman-seti"):
        monkeypatch.syspath_prepend(str(KOK / "skills" / s / "scripts"))
    kv, yz = importlib.import_module("kayitlar_27701"), importlib.import_module("kayitlar_42001")
    a, b = tmp_path / "a.xlsx", tmp_path / "b.xlsx"
    kv.dpia({"kurulus": "X"}, str(a), esikler={5: ("Evet", "10.000 kişi", "")})
    ws = openpyxl.load_workbook(a)["Eşik Kriterleri"]
    assert [c.value for c in ws[9]][2:4] == ["Evet", "10.000 kişi"] and ws["B9"].value == "Büyük ölçekli işleme"
    yz.saglayici({"kurulus": "X"}, str(b), [{"Sağlayıcı No": "SG-01", "Sağlayıcı": "Y"}])
    assert [c.value for c in openpyxl.load_workbook(b)["Sağlayıcılar"][5]][:2] == ["SG-01", "Y"]


def test_uzun_metin_baslik_ve_liste_sayfasi_baskida_duzgun(tmp_path: Path):
    """Kartta uzun metin kirpilmaz, uc satirlik baslik sigar, secenek listesi ayri sayfa olarak basilmaz."""
    k = YSKayit(kurulus="Örnek", ad="Deneme", kod="YS-XX-FR-01", standart="ISO")
    uzun = "Bu cümle kartta kırpılmadan okunmalıdır. " * 6
    k.sayfa("Riskler", ["Risk No", "Karmaşıklık", "Kalan En Yüksek Seviye"], [["R-1", uzun, "a"]], genislikler=[10, 25, 11],
            listeler={"Kalan En Yüksek Seviye": ["a, b", "c"]})
    ys_risk.risk_karti(k, "Riskler")
    wb = openpyxl.load_workbook(k.kaydet(str(tmp_path / "x.xlsx")))
    assert wb[ys_risk.KART_SAYFASI].row_dimensions[5].height >= 14 * len(uzun) / 62
    assert wb["Riskler"].row_dimensions[4].height >= 42
    assert wb["Listeler"].sheet_state == "hidden"


@pytest.mark.parametrize("anahtar, sayfa, kart, tarih", [
    ("veri", "Veri Kaynakları", "Veri Seti Kartı", "Son Doğrulama"), ("saglayici", "Sağlayıcılar", "Sağlayıcı Kartı", "Değerlendirme Tarihi")])
def test_veri_ve_saglayici_baskida_okunur(tmp_path: Path, anahtar: str, sayfa: str, kart: str, tarih: str):
    """Basilan sutunlar bir sayfa genisligine sigar; kalan alanlar kartta okunur."""
    ws_yol = _uret(tmp_path, "iso-42001-dokuman-seti", "kayitlar_42001.py", anahtar)
    wb = openpyxl.load_workbook(ws_yol)
    ws = wb[sayfa]
    son = ws[ws.print_area.replace("$", "").split("!")[-1].split(":")[1]].column
    assert sum(ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width for i in range(1, son + 1)) <= 250
    basliklar = {ws.cell(4, i).value: i for i in range(1, ws.max_column + 1)}
    assert basliklar["Durum"] == son
    assert ws.cell(5, basliklar[tarih]).number_format == "DD.MM.YYYY"
    assert {wb[kart].cell(r, 1).value for r in range(5, wb[kart].max_row + 1)} >= set(basliklar) - {ws["A4"].value}


@excel_gerekli
def test_gecici_onlem_ve_artik_puan_gerekcesi_istenir(tmp_path: Path):
    """Yuksek riskte termine kadar ne yapildigi, dusen etkinin ve Yuksek kalan riskin nedeni yazilir."""
    ortak = {"Kaynak No": "VG-01", "Risk Sahibi": "a", "Karar": "Azalt", "Planlanan Kontroller (Ek A)": "A.5.1 x", "Termin": "2027-01-01",
             "Aksiyon Sorumlusu": "b", "Olasılık": 4, "Kuruluşa Etki": 4}
    s = [x["Uyarı"] for x in hesapla(_uret(tmp_path, *BG, "risk"), "Risk Envanteri", [
        {**ortak, "Risk No": "R-1", "Artık Olasılık": 1, "Artık Kuruluşa Etki": 4},
        {**ortak, "Risk No": "R-2", "Artık Olasılık": 1, "Artık Kuruluşa Etki": 4, "Geçici Önlem": "g"},
        {**ortak, "Risk No": "R-3", "Artık Olasılık": 1, "Artık Kuruluşa Etki": 2, "Geçici Önlem": "g"},
        {**ortak, "Risk No": "R-4", "Artık Olasılık": 4, "Artık Kuruluşa Etki": 4, "Geçici Önlem": "g"},
        {**ortak, "Risk No": "R-5", "Artık Olasılık": 1, "Artık Kuruluşa Etki": 2, "Geçici Önlem": "g", "Artık Puan Gerekçesi": "n"},
        {**ortak, "Risk No": "R-6", "Artık Olasılık": 1, "Artık Kuruluşa Etki": 4, "Durum": "Kapalı"}])]
    assert "geçici önlem" in s[0] and s[1] == "" and s[4] == "" and s[5] == ""
    assert "Artık puanın gerekçesi" in s[2] and "Artık puanın gerekçesi" in s[3]


@excel_gerekli
def test_isleme_envanteri_isleyen_ve_alici_uyarilari(tmp_path: Path):
    s = [x["Uyarı"] for x in hesapla(_uret(tmp_path, *KV, "envanter"), "İşleme Envanteri", [
        {"İF No": "İF-01", "Kuruluşun Rolü": "Veri işleyen", "Alt İşleyenler": "x"},
        {"İF No": "İF-02", "Kuruluşun Rolü": "Veri işleyen", "Alt İşleyenler": "x", "Müşteri Talimatı Ref.": "S-1"},
        {"İF No": "İF-03", "Kuruluşun Rolü": "Veri sorumlusu", "Alıcı Grubu": "Yok", "Yurt Dışına Aktarım": "Var"}])]
    assert "talimat" in s[0] and s[1] == "" and "alıcı" in s[2]


@excel_gerekli
def test_yeniden_denenecek_bilesende_olcut_istenir(tmp_path: Path):
    b = {"YZ No": "YZ-01", "Tür": "Komut metni ve ayarlar", "Sorumlu": "a", "Durum": "Aktif"}
    s = [x["Uyarı"] for x in hesapla(_uret(tmp_path, *YZ, "envanter"), "Sistem Bileşenleri", [
        {**b, "BL No": "BL-01", "Değişirse Ne Yapılır": "Yeniden dene"},
        {**b, "BL No": "BL-02", "Değişirse Ne Yapılır": "Yeniden dene", "Deneme Ölçütü": "50 soru, en çok 2 hata"},
        {**b, "BL No": "BL-03", "Değişirse Ne Yapılır": "Yalnız kaydet"}])]
    assert "Deneme ölçütü" in s[0] and s[1] == s[2] == ""


def test_gozetim_adillik_kalite_ve_musteri_satirlari(tmp_path: Path, monkeypatch):
    import importlib
    monkeypatch.syspath_prepend(str(KOK / "skills" / "iso-42001-dokuman-seti" / "scripts"))
    yz = importlib.import_module("kayitlar_42001")
    b = {"kurulus": "X"}
    yz.etki(b, str(tmp_path / "e.xlsx"), gozetim=[{"YZ No": "YZ-01", "Gözetim Rolü": "Eğitmen", "Son Gözden Geçirme": "2026-12-24"}],
            adillik=[{"YZ No": "YZ-01", "Hedef Eşik": "5 puan"}])
    yz.veri(b, str(tmp_path / "v.xlsx"), kalite=[{"Veri Seti No": "VS-01", "Kalite Boyutu": "Doğruluk", "Hedef": "10"}])
    yz.saglayici(b, str(tmp_path / "s.xlsx"), musteriler=[{"Müşteri Grubu": "Kurumlar", "YZ No": "YZ-01"}])

    def satir(dosya, sayfa):
        return [c.value for c in openpyxl.load_workbook(tmp_path / dosya)[sayfa][5]]
    assert satir("e.xlsx", "İnsan Gözetimi")[:3] == [1, "YZ-01", "Eğitmen"] and "5 puan" in satir("e.xlsx", "Adillik Ölçümleri")
    goz = openpyxl.load_workbook(tmp_path / "e.xlsx")["İnsan Gözetimi"]
    assert "yy" in goz.cell(5, 12).number_format.lower() and "yy" in goz.cell(20, 12).number_format.lower()    # tarih sayi gorunmez
    assert satir("v.xlsx", "Veri Kalitesi (A.7.4)")[:3] == [1, "VS-01", "Doğruluk"]
    assert satir("s.xlsx", "Müşteri Sorumlulukları")[:2] == ["Kurumlar", "YZ-01"]


def test_form_notlari_surec_sahibine_yol_gosterir(tmp_path: Path):
    """Ilk kez dolduran kisi YZ rolunu, aktarim numarasini ve adillik olcusunu nottan secebilir."""
    def notlar(yol, sayfa):
        return {c.value: c.comment.text for c in openpyxl.load_workbook(yol)[sayfa][4] if c.comment}
    env = notlar(_uret(tmp_path / "a", *YZ, "envanter"), "YZ Sistem Envanteri")
    assert "Hazır aracı" in env["Kuruluşun YZ Rolü"] and "taksonomi" not in env["Kuruluşun YZ Rolü"]
    assert {"Kritiklik", "Model Tipi", "Uygulama Alanı"} <= set(env)
    etki = _uret(tmp_path / "b", *YZ, "etki")
    assert "puan, sıra veya seçim" in notlar(etki, "Adillik Ölçümleri")["Seçilen Metrik"]
    assert "Örnek" in notlar(etki, "İnsan Gözetimi")["Hangi Eşikte Devreye Girer"]
    kv = notlar(_uret(tmp_path / "c", *KV, "envanter"), "İşleme Envanteri")
    assert {"Aktarım No", "Toplama Yöntemi", "İmha Yöntemi", "Aydınlatma Metni Ref."} <= set(kv)
