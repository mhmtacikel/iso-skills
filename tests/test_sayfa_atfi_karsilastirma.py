"""YS-FR-05 sayfa atfi ve varlik karsilastirma tarihleri."""
from __future__ import annotations

import datetime
import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest
from docx import Document
from openpyxl import load_workbook

import tutarlilik_tarama as tt
from conftest import KOK


K27001 = KOK / "skills" / "iso-27001-dokuman-seti" / "scripts" / "kayitlar_27001.py"


def _docx(yol: Path, metin: str) -> Path:
    doc = Document()
    doc.add_paragraph(metin)
    doc.save(str(yol))
    return yol


def _xlsx(yol: Path, sayfa: str, basliklar: list[str], satirlar: list[list]) -> Path:
    from openpyxl import Workbook

    wb = Workbook()
    ws = wb.active
    ws.title = sayfa
    for i, baslik in enumerate(basliklar, start=1):
        ws.cell(4, i, baslik)
    for ri, satir in enumerate(satirlar, start=5):
        for ci, hucre in enumerate(satir, start=1):
            ws.cell(ri, ci, hucre)
    wb.save(str(yol))
    wb.close()
    return yol


def _modul():
    spec = importlib.util.spec_from_file_location("k27001_task", str(K27001))
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def test_risk_etki5_esikleri_profilden_sozluge_aktarilir():
    esikler = [{"olay": "Finansal kayıp", "anahtar": ["yüksek", "kritik"]}]
    sozluk = tt.profilden_sozluk({"risk_etki5_esikleri": esikler})
    assert sozluk["risk_etki5_esikleri"] == esikler
    assert tt.profilden_sozluk({})["risk_etki5_esikleri"] == []
    assert tt.profilden_sozluk({"risk_etki5_esikleri": "80"})["risk_etki5_esikleri"] == []


def test_sade_set_degisim_sayfasi_tam_sette_yok(tmp_path: Path):
    mod = _modul()
    bilgi = {"kurulus": "KuzeyBulut A.S.", "tarih": "2027-01-02", "dil": "tr"}
    sade_yol = mod.dokuman_listesi(bilgi, str(tmp_path / "sade.xlsx"), sade=True)
    assert "Değişiklik Kayıtları" in load_workbook(sade_yol).sheetnames

    tam_yol = mod.dokuman_listesi(bilgi, str(tmp_path / "tam.xlsx"), sade=False)
    assert "Değişiklik Kayıtları" not in load_workbook(tam_yol).sheetnames

    wb = load_workbook(sade_yol)
    ws = wb["Değişiklik Kayıtları"]
    basliklar = [ws.cell(4, i).value for i in range(1, 13)]
    assert basliklar == [
        "Değişiklik No", "Talep Tarihi", "Değişiklik", "Nedeni",
        "Etkilenen Sistem / Doküman", "Etki ve Risk Değerlendirmesi",
        "Geri Dönüş Planı", "Onaylayan", "Onay Tarihi", "Uygulama Tarihi",
        "Sonuç", "Durum",
    ]
    assert ws.cell(5, 1).value is None
    wb.close()


def test_sade_set_ingilizce_degisim_sayfasi(tmp_path: Path):
    yol = tmp_path / "changes.xlsx"                     # ceviri sozlugu surec basina bir kez okunur: ayri surec
    kod = ("import sys; sys.path.insert(0, sys.argv[1]); import kayitlar_27001 as k; "
           "k.dokuman_listesi({'kurulus': 'KuzeyBulut', 'tarih': '2027-01-02', 'dil': 'en'}, sys.argv[2], sade=True)")
    subprocess.run([sys.executable, "-c", kod, str(K27001.parent), str(yol)], check=True)
    wb = load_workbook(yol)
    assert "Change Records" in wb.sheetnames
    wb.close()


def test_varlik_tarihi_kayitsiz_ise_bosaltilir(tmp_path: Path, capsys):
    mod = _modul()
    mod.varlik_envanteri(
        {"kurulus": "KuzeyBulut A.S.", "tarih": "2027-01-02", "dil": "tr"},
        str(tmp_path / "envanter.xlsx"),
        [{"VG No": "VG-01", "Son Karşılaştırma": datetime.date(2027, 1, 1), "Karşılaştırma Kaydı": ""},
         {"VG No": "VG-02", "Son Karşılaştırma": datetime.date(2027, 1, 1), "Karşılaştırma Kaydı": "BT Uzmanı, M365 dökümü"}],
    )
    wb = load_workbook(tmp_path / "envanter.xlsx")
    ws = wb["Varlık Envanteri"]
    assert ws.cell(5, 18).value is None and ws.cell(6, 18).value is not None
    wb.close()
    assert "VG-01" in capsys.readouterr().err


def test_sayfa_atfi_olmayan_degisiklik_bulur(tmp_path: Path):
    _docx(tmp_path / "YS-BG-PR-01 Belge.docx",
          "YS-FR-05 değişiklik sekmesinde izlenir.")
    _xlsx(tmp_path / "YS-FR-05 Doküman Ana Listesi.xlsx", "İç Dokümanlar",
          ["Doküman No"], [["YS-BG-PR-01"]])
    sonuc = tt.tara(str(tmp_path), {})
    assert "32 Olmayan sayfaya atif" in sonuc["uyari"]


def test_sayfa_atfi_varsa_bulgu_vermez(tmp_path: Path):
    _docx(tmp_path / "YS-BG-PR-01 Belge.docx",
          "YS-FR-05 dış kaynaklı doküman sekmesini günceller.")
    _xlsx(tmp_path / "YS-FR-05 Doküman Ana Listesi.xlsx", "Dış Kaynaklı Dokümanlar",
          ["Sıra"], [["1"]])
    sonuc = tt.tara(str(tmp_path), {})
    assert "32 Olmayan sayfaya atif" not in sonuc["uyari"]


def test_sayfa_atfi_sinir_durumlari_bulgu_vermez(tmp_path: Path):
    _docx(tmp_path / "YS-BG-PR-01 Belge.docx",
          "YS-FR-05'in 2. sayfası ve YS-FR-05'in kapak sayfası ile web sayfası.")
    _xlsx(tmp_path / "YS-FR-05 Doküman Ana Listesi.xlsx", "İç Dokümanlar",
          ["Doküman No"], [["YS-BG-PR-01"]])
    sonuc = tt.tara(str(tmp_path), {})
    assert "32 Olmayan sayfaya atif" not in sonuc["uyari"]


def test_sayfa_atfi_full_sade_sayfa_adlari(tmp_path: Path):
    _docx(tmp_path / "YS-BG-PR-01 Belge.docx", "YS-FR-05 değişiklik sayfasını izler.")
    _xlsx(tmp_path / "YS-FR-05 Doküman Ana Listesi.xlsx", "Değişiklik Kayıtları",
          ["Değişiklik No"], [["D-01"]])
    sonuc = tt.tara(str(tmp_path), {})
    assert "32 Olmayan sayfaya atif" not in sonuc["uyari"]


def test_karsilastirma_tarihi_kayitsiz_bulgu_ve_eski_sutun(tmp_path: Path):
    _xlsx(tmp_path / "YS-BG-LS-01 Varlık Envanteri.xlsx", "Varlık Envanteri",
          ["VG No", "Son Karşılaştırma", "Karşılaştırma Kaydı"],
          [["VG-01", datetime.date(2027, 1, 1), ""],
           ["VG-02", datetime.date(2027, 1, 2), "BT Müdürü - Ayrıntılı Liste"]])
    sonuc = tt.tara(str(tmp_path), {})
    satirlar = sonuc["uyari"]["31 Karsilastirma tarihi dayanaksiz"]
    assert len(satirlar) == 1 and "VG-01" not in satirlar[0] and "satır 5" in satirlar[0]

    (tmp_path / "eski").mkdir()
    _xlsx(tmp_path / "eski" / "YS-BG-LS-01 Varlık Envanteri.xlsx", "Varlık Envanteri",
          ["VG No", "Son Karşılaştırma"], [["VG-03", datetime.date(2027, 1, 3)]])
    sonuc_eski = tt.tara(str(tmp_path / "eski"), {})
    assert "31 Karsilastirma tarihi dayanaksiz" in sonuc_eski["uyari"]


def test_kisa_excel_sayfasi_kural_12_13_31_kirmiyor(tmp_path: Path):
    from openpyxl import Workbook

    yol = tmp_path / "YS-BG-LS-99 Kisa.xlsx"
    wb = Workbook()
    ws = wb.active
    ws.title = "Kısa"
    ws.append(["A"])
    ws.append(["B"])
    wb.save(str(yol))
    wb.close()
    sonuc = tt.tara(str(tmp_path), {})
    assert "18 Okunamayan dosya" not in sonuc["bloker"]
    assert "31 Karsilastirma tarihi dayanaksiz" not in sonuc["uyari"]


def test_sayfa_atfi_dokuman_adı_sozcukleri_ile_bulgu_vermez(tmp_path: Path):
    _docx(tmp_path / "YS-BG-PR-01 Belge.docx",
          "YS-FR-05 Doküman Ana Listesi değişiklik sekmesi uygulanır.")
    _xlsx(tmp_path / "YS-FR-05 Doküman Ana Listesi.xlsx", "Değişiklik Kayıtları",
          ["Değişiklik No"], [["D-01"]])
    sonuc = tt.tara(str(tmp_path), {})
    assert "32 Olmayan sayfaya atif" not in sonuc["uyari"]


def test_sayfa_atfi_ekli_kod_bicimleri_tolere_edilir(tmp_path: Path):
    for i, cumle in enumerate((
        "YS-FR-05'teki değişiklik sekmesi izlenir.",
        "YS-FR-05'in değişiklik sayfası izlenir.",
        "YS-FR-05’te değişiklik sekmesini güncelle.",
    ), start=1):
        kok = tmp_path / f"ek{i}"
        kok.mkdir()
        _docx(kok / "YS-BG-PR-01 Belge.docx", cumle)
        _xlsx(kok / "YS-FR-05 Doküman Ana Listesi.xlsx", "Değişiklik Kayıtları",
              ["Değişiklik No"], [["D-01"]])
        sonuc = tt.tara(str(kok), {})
        assert "32 Olmayan sayfaya atif" not in sonuc["uyari"]


def test_sayfa_atfi_cumle_parca_sinirini_asmaz(tmp_path: Path):
    _docx(tmp_path / "YS-BG-PR-01 Belge.docx",
          "YS-FR-05, risk formunun özet sayfası; YS-FR-05 ile YS-BG-FR-03 özet sekmesi.")
    _xlsx(tmp_path / "YS-FR-05 Doküman Ana Listesi.xlsx", "İç Dokümanlar",
          ["Doküman No"], [["YS-BG-PR-01"]])
    sonuc = tt.tara(str(tmp_path), {})
    assert "32 Olmayan sayfaya atif" not in sonuc["uyari"]


def test_ekli_belge_adi_atfi_gizlemez(tmp_path: Path):
    _docx(tmp_path / "YS-BG-PR-01 Belge.docx", "YS-FR-05 Doküman Ana Listesinin değişiklik sekmesine yazılır.")
    _xlsx(tmp_path / "YS-FR-05 Doküman Ana Listesi.xlsx", "İç Dokümanlar", ["Doküman No"], [["YS-BG-PR-01"]])
    assert "32 Olmayan sayfaya atif" in tt.tara(str(tmp_path), {})["uyari"]


def test_kodsuz_excel_de_taranir(tmp_path: Path):
    _xlsx(tmp_path / "Öz Değerlendirme.xlsx", "Sayfa", ["No", "Son Karşılaştırma"], [["#REF!", datetime.date(2027, 1, 1)]])
    sonuc = tt.tara(str(tmp_path), {})
    assert "13 Excel formul hatasi" in sonuc["bloker"]
    assert "31 Karsilastirma tarihi dayanaksiz" in sonuc["uyari"]


def test_sayfa_atfi_ileti_gercek_sayfayi_yazar(tmp_path: Path):
    _docx(tmp_path / "YS-BG-PR-01 Belge.docx",
          "YS-FR-05 değişiklik sekmesinde izlenir.")
    _xlsx(tmp_path / "YS-FR-05 Doküman Ana Listesi.xlsx", "İç Dokümanlar",
          ["Doküman No"], [["YS-BG-PR-01"]])
    sonuc = tt.tara(str(tmp_path), {})
    metin = "\n".join(sonuc["uyari"]["32 Olmayan sayfaya atif"])
    assert "sayfalar: İç Dokümanlar" in metin
    assert "Atfı düzeltin" in metin


FR05 = {"YS-FR-05": ["Bilgi", "İç Dokümanlar", "Dış Kaynaklı Dokümanlar"]}
FR05_AD = {"YS-FR-05": {"doküman", "ana", "listesi"}}


@pytest.mark.parametrize("cumle", [
    "YS-FR-05'teki değişiklik sekmesine yazılır.",
    "YS-FR-05 (Doküman Ana Listesi) değişiklik sekmesinde izlenir.",
    "Doküman Ana Listesi (YS-FR-05) değişiklik sekmesinde izlenir.",
    "YS-FR-05 Doküman Ana Listesi Değişiklik Kayıtları sekmesinde izlenir.",
    "YS-FR-05 değişiklik sekmesinde YS-BG-PR-01 revizyonu kaydedilir.",
    "YS-FR-05 DEĞİŞİKLİK SEKMESİ",
    "YS-FR-05 Bilgi Güvenliği sekmesinde izlenir.",
    "YS-FR-05 Dış Tedarikçi sayfasına yazılır.",
])
def test_kural32_olmayan_sayfayi_bulur(cumle: str):
    assert len(tt._sayfa_atif_bulgulari(cumle, FR05, FR05_AD)) == 1


@pytest.mark.parametrize("cumle", [
    "YS-FR-05 içindeki İç Dokümanlar sekmesinde izlenir.",
    "YS-FR-05 dış kaynaklı doküman sekmesini günceller.",
    "YS-FR-05'in dış kaynaklı dokümanlar sayfası",
    "YS-FR-05 ilk sayfasında onay yer alır.",
    "YS-FR-05 intranet sayfasında yayımlanır.",
    "YS-FR-05 Doküman Ana Listesi sayfası güncellenir.",
    "YS-FR-05'in 2. sayfası",
    "YS-FR-05 her yıl gözden geçirilir. Değişiklik sekmesi yoktur.",
])
def test_kural32_yanlis_alarm_vermez(cumle: str):
    assert tt._sayfa_atif_bulgulari(cumle, FR05, FR05_AD) == []


def test_kural32_ingilizce():
    sayfalar = {"YS-FR-05": ["Internal Documents"]}
    assert tt._sayfa_atif_bulgulari("Logged in the YS-FR-05 Change Records tab.", sayfalar, {}, True)
    assert not tt._sayfa_atif_bulgulari("Listed in the YS-FR-05 Internal Documents sheet.", sayfalar, {}, True)


def test_bozuk_excel_bir_kez_bildirilir(tmp_path: Path):
    (tmp_path / "YS-FR-05 Doküman Ana Listesi.xlsx").write_bytes(b"bozuk")
    assert len(tt.tara(str(tmp_path), {})["bloker"]["18 Okunamayan dosya"]) == 1
