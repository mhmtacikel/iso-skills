#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Excel düzeni (ys_xlsx) ve Hedef ve KPI Takibi (YS-FR-06)."""
from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest
from openpyxl import load_workbook

import kpi_takip
import tutarlilik_tarama as tt
import ys_dil
import ys_xlsx
from conftest import ORTAK_SCRIPTS, png
from ys_xlsx import BASLIK_SATIRI, ILK_VERI, YSKayit

ORNEK = json.loads((ORTAK_SCRIPTS / "surec.ornek.json").read_text(encoding="utf-8"))
PALET = {"ana": "0B4F5C", "vurgu": "B8430F", "zemin": "E8F1F2", "cizgi": "B7CDD1"}


@pytest.fixture
def profil() -> dict:
    p = json.loads((ORTAK_SCRIPTS / "proje_profili.ornek.json").read_text(encoding="utf-8"))
    p["kurumsal_kimlik"]["logo"] = None
    return p


@pytest.fixture
def s() -> dict:
    return copy.deepcopy(ORNEK)


def _kayit(**ek) -> YSKayit:
    return YSKayit(**{"kurulus": "KuzeyBulut A.Ş.", "ad": "Risk Envanteri", "kod": "YS-BG-FR-03",
                      "tarih": "2026-12-24", "hazirlayan": "Müdür", "onaylayan": "Genel Müdür", **ek})


def _ornek(k: YSKayit) -> YSKayit:
    k.bilgi_sayfasi(aciklama="Amaç metni.")
    return k.sayfa("Risk / Envanter", ["Risk No", "Olasılık", "Etki", "Skor", "Durum"],
                   [["R-1", 2, 3, "", "Açık"]], bos_satir=2,
                   listeler={"Durum": ["Açık", "Kapalı"]},
                   formuller={"Skor": '=IF([Etki]{r}="","",[Olasılık]{r}*[Etki]{r})'},
                   isi_haritasi=["Skor"], durum_sutunu="Durum", notlar={"Skor": "Açıklama"}
                   ).ozet_sayfasi("Özet", "Risk / Envanter", "Durum", ["Açık", "Kapalı"])


# -------------------------------------------------------------- Excel düzeni
def test_sayfa_duzeni(tmp_path):
    wb = load_workbook(_ornek(_kayit(palet=PALET)).kaydet(str(tmp_path / "a.xlsx")))
    assert (BASLIK_SATIRI, ILK_VERI) == (4, 5)
    ws = wb["Risk - Envanter"]
    assert ws["A1"].value == "Risk - Envanter" and "YS-BG-FR-03" in ws["A2"].value
    assert [c.value for c in ws[4]][:5] == ["Risk No", "Olasılık", "Etki", "Skor", "Durum"]
    assert ws["A5"].value == "R-1" and ws["D5"].value == '=IF(C5="","",B5*C5)' and ws["D7"].value.startswith("=IF(C7")
    assert ws.freeze_panes == "A5" and ws.auto_filter.ref == "A4:E7"
    assert ws["A4"].fill.fgColor.rgb.endswith("0B4F5C")
    assert [str(d.sqref) for d in ws.data_validations.dataValidation] == ["E5:E500"]
    assert all(str(a.sqref).startswith(("D5", "E5")) for a in ws.conditional_formatting)
    for w in wb.worksheets:
        assert w.page_setup.paperSize == 9 and w.page_setup.fitToWidth == 1 and w.page_setup.fitToHeight == 0
        assert w.sheet_properties.pageSetUpPr.fitToPage
        assert "Basılı kopya kontrolsüzdür" in w.oddFooter.left.text and "&P / &N" in w.oddFooter.right.text
        assert "Hazırlayan" not in (w.oddFooter.left.text + w.oddFooter.right.text)
    assert ws.page_setup.orientation == "landscape" and ws.print_title_rows == "$4:$4"
    assert wb["Özet"]["B5"].value == "=COUNTIF('Risk - Envanter'!$E$5:$E$500,A5)"


def test_bilgi_sayfasi_onay_ve_kopruler(tmp_path):
    wb = load_workbook(_ornek(_kayit(kontrol_eden="Kalite Müdürü")).kaydet(str(tmp_path / "a.xlsx")))
    ws = wb["Bilgi"]
    alan = {ws.cell(r, 2).value: ws.cell(r, 3).value for r in range(1, ws.max_row + 1)}
    assert alan["Hazırlayan"] == "Müdür" and alan["Kontrol Eden"] == "Kalite Müdürü"
    assert alan["Onaylayan"] == "Genel Müdür"
    kopru = {c.value: c.hyperlink.location for r in ws.iter_rows() for c in r if c.hyperlink}
    assert kopru == {"Risk - Envanter": "'Risk - Envanter'!A1", "Özet": "'Özet'!A1"}


def test_logo_bilgi_sayfasinda(tmp_path):
    ws = load_workbook(_ornek(_kayit(logo=png(tmp_path, 300, 100))).kaydet(str(tmp_path / "a.xlsx")))["Bilgi"]
    assert len(ws._images) == 1


def test_tarih_bicimi_basliga_gore(tmp_path):
    k = _kayit().sayfa("Liste", ["No", "Termin"], [["1", "=TODAY()"]])
    ws = load_workbook(k.tarih_bicimi("Liste", ["Termin", "Olmayan"]).kaydet(str(tmp_path / "a.xlsx")))["Liste"]
    assert ws["B5"].number_format == "DD.MM.YYYY" and ws["A5"].number_format == "General"


# ------------------------------------------------------------------ çeviri
CEVIRI = {"Risk Envanteri": "Risk Register", "Risk / Envanter": "Risk Register", "Olasılık": "Likelihood",
          "Etki": "Impact", "Skor": "Score", "Açık": "Open", "Kapalı": "Closed", "Açıklama": "Description",
          "Amaç metni.": "Purpose text.", "Özet": "Summary", "Risk No": "Risk No", "Müdür": "Manager",
          "Genel Müdür": "General Manager", "Madde {0} gereği %{1}": "Required by clause {0}: {1}%",
          "Durum": "Status", "Yıl": "Year"}


def test_ingilizce_excel(tmp_path):
    k = _ornek(_kayit(dil="en", ceviri=CEVIRI, hazirlayan="Manager", onaylayan="Director"))
    k.sayfa("Yıl", ["Etki"], [["Madde 7.2 gereği %95"], ['=IF(\'Risk / Envanter\'!E5="Açık","Kapalı",Yıl!A5)'], ["YS-FR-06"]])
    yol = k.kaydet(str(tmp_path / "a.xlsx"))
    wb = load_workbook(yol)
    assert wb.sheetnames == ["Information", "Risk Register", "Summary", "Year"]
    ws = wb["Risk Register"]
    assert [c.value for c in ws[4]] == ["Risk No", "Likelihood", "Impact", "Score", "Status"]
    assert ws["D5"].value == '=IF(C5="","",B5*C5)' and ws["E5"].value == "Open"
    assert ws.data_validations.dataValidation[0].formula1 == '"Open,Closed"'
    assert any('"Open"' in str(r.formula) for a in ws.conditional_formatting for r in a.rules)
    assert wb["Summary"]["B5"].value == "=COUNTIF('Risk Register'!$E$5:$E$500,A5)"
    y = wb["Year"]
    assert y["A5"].value == "Required by clause 7.2: 95%" and y["A7"].value == "YS-FR-06"
    assert y["A6"].value == '=IF(\'Risk Register\'!E5="Open","Closed",Year!A5)'
    assert ys_dil.turkce_kalinti(tt.xlsx_metin(yol), ["KuzeyBulut A.Ş."]) == []


def test_eksik_ceviri_dosya_yazmaz_ve_hepsini_listeler(tmp_path):
    k = _ornek(_kayit(dil="en", ceviri=CEVIRI))
    k.sayfa("Karşılıksız Üç", ["Karşılıksız Bir", "Karşılıksız İki"])
    with pytest.raises(ValueError) as e:
        k.kaydet(str(tmp_path / "a.xlsx"))
    assert "Karşılıksız Bir" in str(e.value) and "Karşılıksız İki" in str(e.value) and not (tmp_path / "a.xlsx").exists()


def test_dosya_adi():
    assert ys_xlsx.dosya_adi("YS-BG-FR-03 Risk Envanteri.xlsx", "tr") == "YS-BG-FR-03 Risk Envanteri.xlsx"
    assert ys_xlsx.dosya_adi("YS-BG-FR-03 Risk Envanteri.xlsx", "en", CEVIRI) == "YS-BG-FR-03 EN Risk Register.xlsx"


# --------------------------------------------------------------------- KPI
def _uret(tmp_path, profil, surecler, yil=2027) -> Path:
    return Path(kpi_takip.uret(profil, surecler, str(tmp_path / "YS-FR-06 Hedef ve KPI Takibi.xlsx"), yil))


def _olcum(yol: Path, kpi: str, ay: int, deger, yil: int = 2027) -> None:
    wb = load_workbook(yol)
    ws = wb[f"Ölçüm {yil}"]
    ayri = {c.value: c.column for c in ws[4]}
    satir = next(r for r in range(5, ws.max_row + 1) if ws.cell(r, 1).value == kpi)
    ws.cell(satir, ayri["Oca"] + ay - 1).value = deger
    wb.save(yol)


def _degerler(yol: Path, kpi: str, yil: int = 2027) -> list:
    ws = load_workbook(yol)[f"Ölçüm {yil}"]
    ilk = {c.value: c.column for c in ws[4]}["Oca"]
    satir = next(r for r in range(5, ws.max_row + 1) if ws.cell(r, 1).value == kpi)
    return [ws.cell(satir, ilk + i).value for i in range(12)]


def test_kpi_satirlari_sureclerle_bire_bir(tmp_path, profil, s):
    s2 = json.loads(json.dumps(s, ensure_ascii=False).replace("SR-06", "SR-07").replace("KPI-06", "KPI-07"))
    s2.update(ad="Satış", kart="YS-SK-07")
    wb = load_workbook(_uret(tmp_path, profil, [s, s2]))
    assert wb.sheetnames == ["Bilgi", "Tanımlar", "Ölçüm 2027", "Süreç Özeti", "Eylem Planı"]
    t = wb["Tanımlar"]
    beklenen = [k["no"] for x in (s, s2) for k in x["kpi"]]
    assert [t.cell(r, 1).value for r in range(5, 5 + len(beklenen))] == beklenen and t.cell(13, 1).value is None
    baslik = {c.value: c.column for c in t[4]}
    satir = [t.cell(5, baslik[b]).value for b in ("Süreç", "Gösterge", "Hedef", "Uyarı sınırı", "Yön", "Madde", "Hedef onayı")]
    assert satir == ["SR-06 Müşteri Destek", "Süresinde çözülen talep", 95, 90, "Yüksek iyi", "9001: 8.5.1, 9.1.1", "Öneri"]
    assert t.cell(5, baslik["Başlangıç değeri"]).value == "[DOLDURULACAK: ilk ölçüm]"
    o = wb["Süreç Özeti"]
    assert [o.cell(r, 1).value for r in (5, 6)] == ["SR-06 Müşteri Destek", "SR-07 Satış"]


def test_bos_olcum_sifir_sayilmaz(tmp_path, profil, s):
    """Sonuçlar gerçek Excel'de sınandı; burada kuralın formülde kaldığı korunur."""
    ws = load_workbook(_uret(tmp_path, profil, [s]))["Ölçüm 2027"]
    f = {c.value: ws.cell(5, c.column).value for c in ws[4]}
    assert f["Son"].startswith('=IF(COUNT(') and '"Ölçüm yok"' in f["Durum"]
    assert "MATCH(" in f["Eğilim"]      # önceki ölçüm, arada boş ay olsa da bulunur


def test_yeniden_uretim_olcumu_ve_eylemi_korur(tmp_path, profil, s):
    yol = _uret(tmp_path, profil, [s])
    _olcum(yol, "KPI-06-2", 1, 4.1)
    _olcum(yol, "KPI-06-2", 3, 0)
    wb = load_workbook(yol)
    wb["Eylem Planı"]["A5"], wb["Eylem Planı"]["B5"] = "KPI-06-2", "Kapanış anketi kısaltılacak"
    wb.save(yol)
    s["kpi"][1]["hedef"] = 4.5
    s["kpi"].insert(0, s["kpi"].pop(1))                     # sıra değişse de ölçüm KPI'yı izler
    yol = _uret(tmp_path, profil, [s])
    assert _degerler(yol, "KPI-06-2")[:3] == [4.1, None, 0]
    assert load_workbook(yol)["Eylem Planı"]["B5"].value == "Kapanış anketi kısaltılacak"


def test_yeni_yil_eski_yili_silmez(tmp_path, profil, s):
    _olcum(_uret(tmp_path, profil, [s]), "KPI-06-1", 12, 97)
    yol = _uret(tmp_path, profil, [s], yil=2028)
    assert load_workbook(yol).sheetnames[2:4] == ["Ölçüm 2028", "Ölçüm 2027"]
    assert _degerler(yol, "KPI-06-1")[11] == 97 and _degerler(yol, "KPI-06-1", 2028) == [None] * 12


def test_olcumu_olan_kpi_silinemez(tmp_path, profil, s):
    yol = _uret(tmp_path, profil, [s])
    _olcum(yol, "KPI-06-4", 2, 28)
    once = yol.read_bytes()
    s["kpi"].pop()
    with pytest.raises(ValueError, match="KPI-06-4"):
        _uret(tmp_path, profil, [s])
    assert yol.read_bytes() == once
    s["kpi"].append(ORNEK["kpi"][3])
    s["kpi"].pop(1)                                          # ölçümü olmayan KPI silinebilir
    assert _degerler(_uret(tmp_path, profil, [s]), "KPI-06-4")[1] == 28


def test_surec_yoksa_bos_sablon_var_olan_dosya_korunur(tmp_path, profil):
    yol = _uret(tmp_path, profil, [])
    ws = load_workbook(yol)["Tanımlar"]
    assert ws["A5"].value in (None, "") and ws.max_row >= 20
    with pytest.raises(ValueError, match="süreç tanımı yok"):
        _uret(tmp_path, profil, [])


def test_kpi_dosyasi_taramadan_gecer(tmp_path, profil, s):
    _uret(tmp_path, profil, [s])
    assert tt.tara(str(tmp_path), tt.profilden_sozluk(profil))["bloker"] == {}


def test_komut(tmp_path, profil, s, capsys):
    import hafiza
    profil["surecler"] = [{a: s[a] for a in ("no", "ad", "tur", "sahip_rol", "kart")}]
    py = tmp_path / "00_HAFIZA" / "proje_profili.json"
    hafiza.profil_yaz(py, profil)
    (py.parent / "surecler").mkdir()
    (py.parent / "surecler" / "SR-06.json").write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")
    assert kpi_takip.main([str(py), "--cikti", str(tmp_path / "04"), "--yil", "2027"]) == 0
    assert (tmp_path / "04" / "YS-FR-06 Hedef ve KPI Takibi.xlsx").is_file()
    (py.parent / "surecler" / "SR-06.json").unlink()
    assert kpi_takip.main([str(py), "--cikti", str(tmp_path / "05")]) == 2
    assert not (tmp_path / "05").exists()


@pytest.mark.parametrize("cakisan", ["liste", "sayfa"])
def test_ayni_ingilizceye_dusen_metinler_durdurur(tmp_path, cakisan):
    """Çakışan ad seçenekleri ayırt edilemez yapar, formüldeki sayfa atfını bozar."""
    ceviri = {**CEVIRI, "Yayında": "Active", "Kullanımda": "Active", "Liste A": "List", "Liste B": "List"}
    k = _kayit(dil="en", ceviri=ceviri)
    with pytest.raises(ValueError, match="aynı İngilizce"):
        if cakisan == "liste":
            k.sayfa("Liste A", ["Durum"], listeler={"Durum": ["Yayında", "Kullanımda"]})
        else:
            k.sayfa("Liste A", ["Durum"])
            k.sayfa("Liste B", ["Durum"])
