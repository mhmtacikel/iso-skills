#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""14001, 45001, 9001, 10002 ve entegre rehber: surec bagi, yontem sayfasi, kabul makami."""
from __future__ import annotations

from pathlib import Path

import openpyxl
import pytest

import ys_risk
from excel_yardim import excel_gerekli, hesapla
from test_risk import _uret

KOK = Path(__file__).resolve().parents[1]
CY, IG, KY, MM = (("iso-14001-dokuman-seti", "kayitlar_14001.py"), ("iso-45001-dokuman-seti", "kayitlar_45001.py"),
                  ("iso-9001-dokuman-seti", "kayitlar_9001.py"), ("iso-10002-dokuman-seti", "kayitlar_10002.py"))
IKI = ys_risk.MAKAM[1]


def _basliklar(yol: Path, sayfa: str) -> list[str]:
    return [c.value for c in openpyxl.load_workbook(yol)[sayfa][4] if c.value]


@pytest.mark.parametrize("uretec, hangi, sayfalar, ek", [
    (CY, "boyut", ["Çevre Boyutları"], ()), (CY, "boyut", ["Çevre Boyutları"], ("--yontem", "filtre")),
    (CY, "riskfirsat", ["Risk ve Fırsatlar"], ()), (IG, "risk", ["Risk Değerlendirme"], ()),
    (IG, "risk", ["Risk Değerlendirme"], ("--yontem", "fine-kinney")), (IG, "riskfirsat", ["Risk ve Fırsatlar"], ()),
    (KY, "riskfirsat", ["Riskler", "Fırsatlar"], ()), (MM, "riskfirsat", ["Risk ve Fırsatlar"], ())])
def test_surec_no_ve_yontem_sayfasi(tmp_path: Path, uretec, hangi: str, sayfalar: list[str], ek):
    yol = _uret(tmp_path, *uretec, hangi, *ek)
    for s in sayfalar:
        assert "Süreç No" in _basliklar(yol, s)
    satirlar = [[h.value for h in r] for r in openpyxl.load_workbook(yol)["Yöntem"].iter_rows(min_row=5)]
    assert len([r for r in satirlar if r[0]]) >= 6
    if hangi == "riskfirsat":       # olasilik tanimi butun setlerde aynidir
        assert {r[1]: r[2] for r in satirlar if r[0] == "Olasılık"} == ys_risk.OLASILIK_TANIMI


@excel_gerekli
@pytest.mark.parametrize("yontem, satirlar, beklenen", [
    ("l-matris", [(1, None, 1), (3, None, 3), (4, None, 4), (5, None, 5), (1, None, 5)],
     [ys_risk.MAKAM[0], ys_risk.MAKAM[0], IKI, "Kabul edilmez, iş durdurulur", IKI]),
    ("fine-kinney", [(1, 1, 3), (3, 6, 7), (6, 6, 7), (10, 10, 15), (0.2, 0.5, 40)],
     [ys_risk.MAKAM[0], ys_risk.MAKAM[0], IKI, "Kabul edilmez, iş durdurulur", IKI])])
def test_isg_kabul_makami(tmp_path: Path, yontem: str, satirlar, beklenen):
    yol = _uret(tmp_path, *IG, "risk", "--yontem", yontem)

    def satir(on: str, o, f, s) -> dict:
        return {f"{on}Olasılık": o, f"{on}Şiddet": s, **({f"{on}Frekans": f} if f else {})}
    once = hesapla(yol, "Risk Değerlendirme", [satir("", *x) for x in satirlar] + [{"Olasılık": 3}])
    assert [x["Kabul Makamı"] for x in once] == beklenen + [""]
    sonra = hesapla(yol, "Risk Değerlendirme", [{**satir("", *satirlar[3]), **satir("Kalan ", *satirlar[0])}])
    assert sonra[0]["Kabul Makamı"] == ys_risk.MAKAM[0]


@excel_gerekli
@pytest.mark.parametrize("uretec, sayfa, ikinci", [
    (CY, "Risk ve Fırsatlar", "Etki (1-5)"), (KY, "Riskler", "Etki (1-5)"), (MM, "Risk ve Fırsatlar", "Etki (1-5)")])
def test_eksik_puan_oncelikte_gorunur(tmp_path: Path, uretec, sayfa: str, ikinci: str):
    s = hesapla(_uret(tmp_path, *uretec, "riskfirsat"), sayfa,
                [{"Olasılık (1-5)": 3, ikinci: ""}, {"Olasılık (1-5)": 5, ikinci: 3}, {"Olasılık (1-5)": "", ikinci: ""}])
    assert [x["Öncelik"] for x in s] == ["EKSİK", "Yüksek", ""]


def test_9001_risk_ve_firsat_ayri_sikayette_risk_no(tmp_path: Path):
    assert {"Riskler", "Fırsatlar"} <= set(openpyxl.load_workbook(_uret(tmp_path / "k", *KY, "riskfirsat")).sheetnames)
    assert "Etkilediği Risk No" in _basliklar(_uret(tmp_path / "m", *MM, "sikayet"), "Şikâyetler")


def test_entegre_rehber_ayri_form_ve_ayri_yontem_der():
    kok = KOK / "skills" / "iso-entegre-yonetim-sistemi"
    skill = (kok / "SKILL.md").read_text(encoding="utf-8")
    harita = (kok / "references" / "annex-sl-cekirdek-haritasi.md").read_text(encoding="utf-8")
    assert "kendi risk formu ve kendi yöntemi" in skill
    for kod in ("YS-BG-PR-23", "YS-KV-PR-22", "YS-YZ-PR-17", "YS-HY-PR-18", "YS-İS-PR-03", "YS-ÇY-PR-03", "YS-İG-PR-03",
                "YS-HY-FR-16", "YS-KY-LS-02", "YS-MM-LS-05"):
        assert kod in harita, kod


def test_form_metinlerinde_eski_kalip_yok():
    for _, betik in (CY, IG, KY, MM):
        metin = next(KOK.glob(f"skills/*/scripts/{betik}")).read_text(encoding="utf-8")
        assert "bilinçli tercihtir" not in metin and "elle yazma" not in metin and "Elle değiştirme;" not in metin


@excel_gerekli
def test_ihlal_defteri_musteri_kurum_bildirimini_tutar(tmp_path: Path):
    """Veri isleyen, ihlali musteri kuruma sozlesmedeki surede bildirir; defter saatini ve uyumunu gosterir."""
    yol = _uret(tmp_path, "iso-27701-dokuman-seti", "kayitlar_27701.py", "ihlal")
    ogrenme = 46391.375       # 04.01.2027 09:00, Excel tarih sayisi

    def satir(saat: int | None, sure: int | None = 24) -> dict:
        s = {"Öğrenme Tarihi/Saati": ogrenme, "Müşteri Kurum": "ÖRNEK Kurum", "Sözleşmedeki Bildirim Süresi (saat)": sure}
        return s if saat is None else {**s, "Kuruma Bildirim Tarihi/Saati": ogrenme + saat / 24}
    sonuc = hesapla(yol, "İhlal Kayıtları", [satir(10), satir(24), satir(26), satir(None), satir(10, None),
                                           {"Öğrenme Tarihi/Saati": ogrenme}])
    assert [x["Kurum Bildirimi Uyumu"] for x in sonuc] == ["Uygun", "Uygun", "AŞILDI", "BEKLİYOR", "EKSİK", ""]


def test_veri_kaynagi_planlanan_olabilir(tmp_path: Path):
    """Izin beklenen veri seti hazir gibi gosterilmez; envanterde 'Planlanan' secilebilir."""
    ws = openpyxl.load_workbook(_uret(tmp_path, "iso-42001-dokuman-seti", "kayitlar_42001.py", "veri")).worksheets[1]
    sutun = next(c.column_letter for c in ws[4] if c.value == "Durum")
    liste = [d.formula1 for d in ws.data_validations.dataValidation if f"{sutun}5" in d.sqref]
    assert liste and "Planlanan" in liste[0]


def test_ifsa_defteri_onayi_tutar(tmp_path: Path):
    """Veriyi disari verme kararini kimin, ne zaman onayladigi defterden gosterilir."""
    bas = _basliklar(_uret(tmp_path, "iso-27701-dokuman-seti", "kayitlar_27701.py", "ifsa"), "İfşa Kayıtları")
    assert {"Onaylayan", "Onay Tarihi"} <= set(bas)


def test_saklama_tablosunda_haftalik_imha_secilir(tmp_path: Path):
    wb = openpyxl.load_workbook(_uret(tmp_path, "iso-27701-dokuman-seti", "kayitlar_27701.py", "saklama"))
    assert any("Haftalık" in str(d.formula1) for ws in wb for d in ws.data_validations.dataValidation)


def test_yetkinlik_degerlendirmesi_kisi_bazinda_tutulur(tmp_path: Path):
    """7.2 yetkinlik kaniti: matris yalniz istenen sarti yazar, kisinin sonucu ayri sayfadadir."""
    yol = _uret(tmp_path, *KY, "egitim")
    assert {"Kişi (unvan)", "Mevcut Yetkinlik", "Kanıt ve Yeri", "Sonuç", "Değerlendirme Tarihi"} <= set(
        _basliklar(yol, "Yetkinlik Değerlendirmesi"))


def test_kalite_riski_kabulu_gerekcesiyle_kaydedilir(tmp_path: Path):
    """YS-PR-01: Yuksek kalan veya etkisi 5 olan riskte gerekce ve kabul eden yazilir."""
    bas = _basliklar(_uret(tmp_path, *KY, "riskfirsat"), "Riskler")
    assert {"Kabul Gerekçesi", "Kabul Eden (rol)", "Kabul Tarihi"} <= set(bas)


def test_degisiklik_listesi_geri_donusu_ve_etki_numarasini_tutar(tmp_path: Path):
    bas = _basliklar(_uret(tmp_path, *KY, "degisiklik"), "Değişiklikler")
    assert {"Geri Dönüş Planı", "Etki Değerlendirmesi No"} <= set(bas)
