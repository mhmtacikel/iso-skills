#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kayit numaralari arasindaki baglar: tarama kurallari 23-26 (kayit_bagi.py)."""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest
from docx import Document
from openpyxl import Workbook

import kayit_bagi as kb
import tutarlilik_tarama as tt

KOK = Path(__file__).resolve().parents[1]
PROFIL = {"firma": {"unvan": "Çınaraltı Eğitim Ltd. Şti.", "kisa_ad": "Çınaraltı", "lokasyonlar": ["İzmir Bornova Ofis"]},
          "sistemler": [{"ad": "Fener Öğrenme Platformu", "tur": "uygulama"}, {"ad": "AWS Frankfurt", "tur": "bulut"}],
          "surecler": [{"kod": "SR-08", "ad": "Tedarikçi Yönetimi"}]}
OZGU = "Fener'in gece yedeği denenmediği için sınav kayıtları geri dönmez ve sertifika verilemez."


def _kitap(yol: Path, sayfa: str, basliklar: list[str], satirlar: list[list], ek: dict | None = None) -> Path:
    wb = Workbook()
    ws = wb.active
    ws.title = "Bilgi"
    for ad, bas, sat in [(sayfa, basliklar, satirlar), *[(a, b, s) for a, (b, s) in (ek or {}).items()]]:
        ws = wb.create_sheet(ad)
        ws["A1"] = ad
        for i, b in enumerate(bas, start=1):
            ws.cell(4, i, b)
        for r, satir in enumerate(sat, start=5):
            for i, d in enumerate(satir, start=1):
                ws.cell(r, i, d)
    yol.parent.mkdir(parents=True, exist_ok=True)
    wb.save(yol)
    return yol


def _varlik(kok: Path, satirlar: list[list], ad: str = "YS-BG-LS-01 Varlık Envanteri.xlsx") -> Path:
    return _kitap(kok / ad, "Varlık Envanteri", ["VG No", "Varlık Grubu", "Risk Görülmedi Gerekçesi"], satirlar)


def _risk(kok: Path, satirlar: list[list], ad: str = "YS-BG-FR-03 Risk Envanteri.xlsx") -> Path:
    return _kitap(kok / ad, "Risk Envanteri", ["Risk No", "Kaynak No", "Risk Senaryosu", "İlgili Risk No"], satirlar)


def _tara(kok: Path) -> dict:
    return tt.tara(str(kok), tt.profilden_sozluk(PROFIL))


def _bulgu(sonuc: dict, tur: str, no: str) -> list[str]:
    return [m for k, v in sonuc[tur].items() if k.startswith(no + " ") for m in v]


def test_kirik_numara_dosya_ve_satirla_bloker(tmp_path: Path):
    _varlik(tmp_path, [["VG-01", "Canlı ortam", ""]])
    _kitap(tmp_path / "YS-KV-LS-01 İşleme.xlsx", "İşleme Envanteri", ["İF No", "Faaliyet Adı"], [["İF-01", "Sınav"]])
    _risk(tmp_path, [["R-BG-001", "VG-01, İF-01", OZGU, ""], ["R-BG-002", "VG-99", OZGU, "R-BG-001"]])
    s = _bulgu(_tara(tmp_path), "bloker", "23")
    assert len(s) == 1 and "VG-99" in s[0] and "YS-BG-FR-03" in s[0] and "satır 6" in s[0]
    assert kb.kayit_numaralari(str(tmp_path))["VG-01"] == ("YS-BG-LS-01 Varlık Envanteri.xlsx", 5)


def test_ayni_numara_iki_kez_tanimliysa_bloker(tmp_path: Path):
    _varlik(tmp_path, [["VG-01", "Canlı", "yok"], ["VG-01", "Test", "yok"]])
    s = _bulgu(_tara(tmp_path), "bloker", "23")
    assert len(s) == 1 and "VG-01" in s[0] and "iki" in s[0]


def test_word_belgesindeki_kirik_numara_ve_eksik_envanter(tmp_path: Path):
    _varlik(tmp_path, [["VG-01", "Canlı", "yok"]])
    d = Document()
    d.add_paragraph("Örnek: VG-07 yayın hattıdır. YZ-01 puan önerir. Dosya: YS-YZ-FR-03.")
    d.save(tmp_path / "YS-BG-PR-23 Yöntem.docx")
    s = _bulgu(_tara(tmp_path), "bloker", "23")
    assert len(s) == 1 and "VG-07" in s[0]           # YZ envanteri sette yok: belge metni bloke etmez
    _risk(tmp_path, [["R-BG-001", "YZ-01", OZGU, ""]])
    assert any("YZ-01" in x for x in _bulgu(_tara(tmp_path), "bloker", "23"))      # formda bloke eder


def test_ed_numarasi_ve_ingilizce_set(tmp_path: Path):
    _kitap(tmp_path / "YS-KV-FR-03 DPIA.xlsx", "Değerlendirme", ["ED No", "İF No"], [["ED-KV-01", ""]],
           {"Kişiye Etkiler": (["ED No", "Zarar"], [["ED-KV-01", "a"], ["ED-KV-99", "b"]])})
    _kitap(tmp_path / "en" / "YS-KV-FR-03 EN DPIA.xlsx", "Evaluation", ["ED No", "İF No"], [["ED-KV-01", ""]])
    s = _bulgu(_tara(tmp_path), "bloker", "23")
    assert len(s) == 1 and "ED-KV-99" in s[0]          # Ingilizce kopya ikinci tanim sayilmaz


def test_riski_ve_gerekcesi_olmayan_kayit(tmp_path: Path):
    _varlik(tmp_path, [["VG-01", "Canlı", ""], ["VG-02", "Test", ""], ["VG-03", "Arşiv", "Kapalı kutu"]])
    _risk(tmp_path, [["R-BG-001", "VG-01", OZGU, ""]])
    s = _bulgu(_tara(tmp_path), "uyari", "24")
    assert len(s) == 1 and "VG-02" in s[0]


@pytest.mark.parametrize("cumle, uyarir", [
    ("Fidye yazılımı – veri kaybı", True), ("Yetkisiz erişim sonucu bilgi sızar.", True), (OZGU, False),
    ("AWS'yi bilen tek kişi ayrılınca kesinti iki gün sürer.", False),
    ("Kaynak kodu okuyan yüklenici anahtarı kopyalar.", False)])
def test_firmaya_ozgu_olmayan_senaryo(tmp_path: Path, cumle: str, uyarir: bool):
    _varlik(tmp_path, [["VG-01", "Kaynak kod ve yayın hattı", ""]])
    _risk(tmp_path, [["R-BG-001", "VG-01", cumle, ""]])
    s = _bulgu(_tara(tmp_path), "uyari", "25")
    assert bool(s) is uyarir and all("R-BG-001" in x for x in s)


def test_eski_yapida_yalniz_26(tmp_path: Path):
    _kitap(tmp_path / "YS-BG-FR-03 Risk Envanteri.xlsx", "Risk Envanteri",
           ["Risk No", "Varlık / Süreç", "Tehdit", "Açıklık", "Olasılık (1-5)", "Etki (1-5)", "Risk Skoru"],
           [["R-001", "VG-99 Sunucu", "Yangın", "Yok", 3, 3, 9]])
    s = _tara(tmp_path)
    assert len(_bulgu(s, "uyari", "26")) == 1
    assert not [_bulgu(s, t, n) for t in ("bloker", "uyari") for n in ("23", "24", "25") if _bulgu(s, t, n)]


@pytest.mark.parametrize("ad, sayfa, basliklar", [
    ("BGYS-FR-03 Risk Envanteri ve Risk Isleme Plani.xlsx", "Risk Envanteri",
     ["Risk No", "Varlık / Süreç", "Tehdit", "Açıklık", "Olasılık (1-5)", "Etki (1-5)", "Risk Skoru"]),
    ("İSYS-FR-03 Sureklilik Risk Degerlendirmesi.xlsx", "Risk Değerlendirmesi",
     ["Risk No", "İlgili Faaliyet No", "Kesinti Senaryosu", "Tehdit Kaynağı", "Olasılık (1-5)", "Etki (1-5)", "Risk Skoru"])])
def test_3x_formunda_baslik_ilk_satirda(tmp_path: Path, ad: str, sayfa: str, basliklar: list[str]):
    """3.x ureteci sutun basligini 1. satira yazardi; uyari gercek musteri dosyasinda da cikmali."""
    wb = Workbook()
    ws = wb.active
    ws.title = sayfa
    ws.append(basliklar)
    ws.append(["R-001", "Sunucu", "Yangın", "Yok", 3, 3, 9])
    wb.save(tmp_path / ad)
    assert len(_bulgu(_tara(tmp_path), "uyari", "26")) == 1


def test_3x_envanterindeki_ilk_kayitlar_tanim_sayilir(tmp_path: Path):
    """Baslik 1. satirdaysa 2-4. satirlardaki kayitlar atlanip kirik numara gorunmemeli."""
    wb = Workbook()
    ws = wb.active
    ws.title = "YZ Sistem Envanteri"
    ws.append(["Sistem No", "Sistem Adı", "Durum"])
    ws.append(["YZ-01", "Fener Asistan", "Aktif"])
    wb.save(tmp_path / "YZYS-LS-04 YZ Sistem Envanteri.xlsx")
    assert kb.kayit_numaralari(str(tmp_path))["YZ-01"] == ("YZYS-LS-04 YZ Sistem Envanteri.xlsx", 2)


@pytest.mark.parametrize("standart, anahtarlar", [
    ("27001", "varlik risk"), ("27701", "envanter dpia risk"), ("42001", "envanter kaynak veri saglayici etki risk"),
    ("22301", "bia risk"), ("20000", "katalog risk")])
def test_ureteclerin_sayfalari_taniniyor(tmp_path: Path, standart: str, anahtarlar: str):
    """Sayfa adlari degisirse bag denetimi sessizce kapanmasin; bos form da bulgu uretmesin."""
    betik = KOK / "skills" / f"iso-{standart.replace('20000', '20000-1')}-dokuman-seti" / "scripts"
    kod = ("import sys,json; sys.path.insert(0,sys.argv[1]); import importlib,kayit_bagi as kb\n"
           f"m=importlib.import_module('kayitlar_{standart}'); ur=getattr(m,'URETICILER',None) or m.URETICI; import openpyxl,os\n"
           "o=[]\n"
           f"for a in '{anahtarlar}'.split():\n"
           " f=os.path.join(sys.argv[2],a+'.xlsx'); ur[a][0]({'kurulus':'X'},f); o+=[w.title for w in openpyxl.load_workbook(f)]\n"
           "print(json.dumps([o,kb.bulgular(sys.argv[2],{},{})]))")
    r = subprocess.run([sys.executable, "-c", kod, str(betik), str(tmp_path)], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr[-800:]
    sayfalar, bulgu = json.loads(r.stdout)
    beklenen = {"27001": {"Varlık Envanteri", "Risk Envanteri"}, "27701": {"İşleme Envanteri", "Değerlendirme", "Risk Envanteri"},
                "42001": {"YZ Sistem Envanteri", "Sistem Bileşenleri", "Veri Kaynakları", "Sağlayıcılar", "Değerlendirme",
                          "Risk Envanteri"},
                "22301": {"BIA", "Risk Envanteri"}, "20000": {"Hizmet Kataloğu", "Risk Envanteri"}}[standart]
    assert beklenen <= set(sayfalar) & set(kb.TANIM_SAYFALARI)
    assert bulgu == {"bloker": {}, "uyari": {}}


def test_baska_listenin_kendi_numarasi_atif_sayilmaz(tmp_path: Path):
    _kitap(tmp_path / "YS-KY-LS-04 Sözleşme.xlsx", "Gözden Geçirme", ["Kayıt No", "Müşteri"], [["SG-01", "Kurum"]])
    assert _bulgu(_tara(tmp_path), "bloker", "23") == []
