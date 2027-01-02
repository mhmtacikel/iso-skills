#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""On bilgi formu, okuma, eksik listesi ve isleme testleri (kurgusal firma)."""
from __future__ import annotations

import datetime
import json
from pathlib import Path

import pytest
from openpyxl import load_workbook
from openpyxl.worksheet.cell_range import CellRange

import hafiza
import on_bilgi as ob
import soru_bankasi
import surec
from conftest import KOK, png

UNVAN = "Ardıç Metal Sanayi A.Ş."
BIRIMLER = [
    {"birim": "Genel Müdürlük", "bagli": "", "yonetici_rol": "Genel Müdür", "kisi": 2},
    {"birim": "Satış", "bagli": "Genel Müdürlük", "yonetici_rol": "Satış Müdürü", "kisi": 4},
    {"birim": "Üretim", "bagli": "Genel Müdürlük", "yonetici_rol": "Üretim Müdürü", "kisi": 12},
]


@pytest.fixture(autouse=True)
def banka(monkeypatch):
    """Yalniz ilk ortak sorular (S-001..S-018): banka buyudukce testler degismesin."""
    ortak = [s for s in soru_bankasi.yukle() if s["no"] <= "S-018"]
    monkeypatch.setattr(soru_bankasi, "yukle", lambda: list(ortak))
    return ortak


@pytest.fixture
def proje(tmp_path: Path) -> Path:
    hafiza.profil_olustur(tmp_path, UNVAN, ["iso-9001"])
    ob.arastirma_sonucsuz(tmp_path, "deneme")
    return tmp_path


def profil(proje: Path) -> dict:
    return hafiza.profil_oku(proje / "00_HAFIZA" / "proje_profili.json")


def satir_bul(wb, anahtar: str):
    for ws in wb.worksheets:
        for r in range(1, ws.max_row + 1):
            if ws.cell(r, 1).value == anahtar:
                return ws, r
    raise AssertionError(f"formda yok: {anahtar}")


def doldur(yol: Path, cevaplar: dict | None = None, durumlar: dict | None = None,
           tablolar: dict | None = None) -> Path:
    """Formu firmanin yapacagi gibi doldurur: cevap D sutununa, durum C sutununa."""
    wb = load_workbook(yol)
    for anahtar, deger in (cevaplar or {}).items():
        ws, r = satir_bul(wb, anahtar)
        ws.cell(r, 4).value = deger
    for anahtar, durum in (durumlar or {}).items():
        ws, r = satir_bul(wb, anahtar)
        ws.cell(r, 3).value = durum
    for anahtar, satirlar in (tablolar or {}).items():
        for i, satir in enumerate(satirlar, start=1):
            ws, r = satir_bul(wb, f"{anahtar}#{i}")
            baslar = sutun_baslari(ws, anahtar)
            for j, deger in enumerate(satir):
                ws.cell(r, baslar[j]).value = deger
    wb.save(yol)
    return yol


def sutun_baslari(ws, anahtar: str) -> list[int]:
    """Tablo sutunlarinin ilk hucreleri: baslik satirinda yazi olan hucreler."""
    _, r = satir_bul(ws.parent, f"{anahtar}#h")
    return [c for c in range(4, ws.max_column + 1) if ws.cell(r, c).value is not None]


def satir_ekle(ws, r: int) -> None:
    """Excel gibi satir ekler: alttaki birlestirmeler kayar, yeni satirda birlestirme olmaz."""
    alt = [m.coord for m in ws.merged_cells.ranges if m.min_row >= r]
    kayan = []
    for coord in alt:
        ws.unmerge_cells(coord)
        aralik = CellRange(coord)
        aralik.shift(0, 1)
        kayan.append(aralik.coord)
    ws.insert_rows(r)
    for coord in kayan:
        ws.merge_cells(coord)


BIRIM_TABLOSU = [
    ["Genel Müdürlük", "", "Genel Müdür", 2, "Gebze", ""],
    ["Satış", "Genel Müdürlük", "Satış Müdürü", "4", "Gebze", "teklif hazırlar; sipariş alır"],
    ["Üretim", "Genel Müdürlük", "Üretim Müdürü", 12, "Gebze", "parça üretir"],
]
ALANLAR = {"alan.yonetim": "Genel Müdürlük", "alan.ik": "Genel Müdürlük", "alan.satin_alma": "Üretim",
           "alan.bilgi_islem": "Bizde yok", "alan.operasyon": "üretim"}
BASLANGIC = {"S-001": UNVAN, "S-002": "Metal parça üretiyoruz.", "S-003": "Metal parça üretimi; Gebze fabrika.",
             "S-004": "Gebze fabrika; İzmir depo", "S-005": "18", "S-006": "Hayır", "S-017": "25.62",
             "S-012": datetime.datetime(2027, 9, 15)}


def baslangic_doldur(proje: Path, **ek) -> dict:
    yol = ob.form_uret(proje, "baslangic")
    doldur(yol, {**BASLANGIC, **ALANLAR, **ek.get("cevaplar", {})}, ek.get("durumlar"),
           {"S-010": BIRIM_TABLOSU, "S-011": [[1, "teklif hazırlar", "Satış", "Satış Uzmanı"]],
            **ek.get("tablolar", {})})
    return ob.form_oku(proje, yol)


def onayli_liste(proje: Path) -> dict:
    """Baslangic formunu okur, listeyi kurar, Satis disindaki kutuphane adaylarini 'yok' sayar ve onaylar."""
    baslangic_doldur(proje)
    ob.surec_listesi_kur(proje)
    for s in ob.oku_kayit(proje)["surecler"]:
        if s["ad"] == "Satış ve Sözleşme":
            ob.surec_karar(proje, s["no"], "var", birim="Satış")
        elif s["karar"] == "aday":
            ob.surec_karar(proje, s["no"], "yok", gerekce="Bu iş ayrı bir süreç değil.")
    ob.surec_onayla(proje)
    return ob.oku_kayit(proje)


def surec_bul(kayit: dict, ad: str) -> dict:
    return next(s for s in kayit["surecler"] if s["ad"] == ad)


def _dosyalar(proje: Path) -> dict:
    return {str(p.relative_to(proje)): p.read_bytes() for p in proje.rglob("*") if p.is_file()}


# ---------------------------------------------------------------- komut satiri ve baslangic formu

def test_profil_yoksa_cikis_1(tmp_path, capsys):
    assert ob.main(["form", "--proje", str(tmp_path), "--asama", "baslangic"]) == 1
    assert "proje_profili.json" in capsys.readouterr().err


def test_eksik_kullanim_cikis_1(proje):
    with pytest.raises(SystemExit) as hata:
        ob.main(["form", "--proje", str(proje)])
    assert hata.value.code == 1


def test_baslangic_formu_duzeni(proje, banka):
    yol = ob.form_uret(proje, "baslangic")
    assert yol.parent == proje / "00_HAFIZA" / "formlar"
    wb = load_workbook(yol)
    assert wb.sheetnames == ["Başlarken", "Firma", "Birimler", "İş Akışı", "Belgeler", "_form"]
    assert wb["_form"].sheet_state == "hidden"
    assert wb["Firma"].column_dimensions["A"].hidden
    metin = " ".join(str(h.value) for ws in wb.worksheets[:-1] for satir in ws.iter_rows()
                     for h in satir if h.column > 1 and h.value)
    assert "Kişi adı" in metin and "Bizde yok" in metin and "danışmanınıza" in metin
    assert "Yalnız" in metin                                  # S-007 kosul notu
    assert "Bu işi hangi birim yapar" in metin and "Bilgisayar, ağ ve yazılım" in metin
    assert "YS-" not in metin and "iso-9001:" not in metin and "temel" not in metin
    for s in banka:
        if s["asama"] == "baslangic":
            satir_bul(wb, s["no"])
    ws = wb["Firma"]
    assert ws.page_setup.orientation == "landscape" and ws.sheet_properties.pageSetUpPr.fitToPage


def test_ikinci_form_uzerine_yazmaz(proje):
    ilk = ob.form_uret(proje, "baslangic")
    icerik = ilk.read_bytes()
    ikinci = ob.form_uret(proje, "baslangic")
    assert ikinci != ilk and "(2)" in ikinci.name and ilk.read_bytes() == icerik


# ---------------------------------------------------------------- okuma

def test_doldurulan_cevap_aynen_doner(proje):
    sonuc = baslangic_doldur(proje)
    assert sonuc["hatali"] == []
    k = ob.oku_kayit(proje)
    c = {no: x["deger"] for no, x in k["cevaplar"].items()}
    assert c["S-001"] == UNVAN and c["S-002"] == "Metal parça üretiyoruz."
    assert c["S-005"] == 18 and c["S-006"] == "Hayır" and c["S-012"] == "2027-09-15"
    assert k["cevaplar"]["S-001"]["kaynak"] == "form" and k["cevaplar"]["S-001"]["durum"] == "cevap"
    assert c["S-011"] == [{"Sıra": 1, "Ne yapılır": "teklif hazırlar", "Hangi birim": "Satış",
                           "Hangi unvan": "Satış Uzmanı"}]
    assert [b["birim"] for b in k["birimler"]] == ["Genel Müdürlük", "Satış", "Üretim"]
    assert k["birimler"][1]["kisi"] == 4
    assert k["birimler"][1]["isler"] == ["teklif hazırlar", "sipariş alır"]
    assert k["alan_birim"]["operasyon"] == "Üretim" and k["alan_birim"]["bilgi_islem"] == "Bizde yok"
    assert k["alan_birim"]["finans"] == ""                    # gereken alan bos olsa da anahtardir


def test_ayni_form_ikinci_kez_okununca_degisiklik_yok(proje):
    yol = ob.form_uret(proje, "baslangic")
    doldur(yol, {**BASLANGIC, **ALANLAR}, tablolar={"S-010": BIRIM_TABLOSU})
    ob.form_oku(proje, yol)
    once = (proje / "00_HAFIZA" / "on_bilgi.json").read_bytes()
    assert ob.form_oku(proje, yol) == {"yeni": [], "farkli": [], "hatali": [], "uyari": []}
    assert (proje / "00_HAFIZA" / "on_bilgi.json").read_bytes() == once


def test_satir_sirasi_degisince_eslesme_bozulmaz(proje):
    yol = doldur(ob.form_uret(proje, "baslangic"), BASLANGIC, tablolar={"S-010": BIRIM_TABLOSU})
    wb = load_workbook(yol)
    ws, a = satir_bul(wb, "S-001")
    _, b = satir_bul(wb, "S-002")
    for sutun in (1, 2, 3, 4):                                # iki soru satiri yer degistirir
        ilk, ikinci = ws.cell(a, sutun).value, ws.cell(b, sutun).value
        ws.cell(a, sutun).value, ws.cell(b, sutun).value = ikinci, ilk
    ws, r = satir_bul(wb, "S-005")
    ws.delete_rows(r)                                         # silinen satir cevapsiz sayilir
    wb.save(yol)
    assert ob.form_oku(proje, yol)["hatali"] == []
    c = ob.oku_kayit(proje)["cevaplar"]
    assert c["S-001"]["deger"] == UNVAN and c["S-002"]["deger"] == BASLANGIC["S-002"] and "S-005" not in c


def test_tabloya_eklenen_satir_okunur_baska_yere_yazilan_hata_olur(proje):
    yol = doldur(ob.form_uret(proje, "baslangic"), tablolar={"S-010": BIRIM_TABLOSU})
    wb = load_workbook(yol)
    ws, r = satir_bul(wb, "S-010#2")
    satir_ekle(ws, r)
    ws.cell(r, 4).value = "Depo"
    ws, r = satir_bul(wb, "S-001")
    satir_ekle(ws, r + 1)
    ws.cell(r + 1, 4).value = "sahipsiz yazı"
    wb.save(yol)
    sonuc = ob.form_oku(proje, yol)
    assert [h["sayfa"] for h in sonuc["hatali"]] == ["Firma"]
    assert sonuc["hatali"][0]["satir"] > 0 and sonuc["hatali"][0]["neden"]
    assert [b["birim"] for b in ob.oku_kayit(proje)["birimler"]] == ["Genel Müdürlük", "Depo", "Satış", "Üretim"]


def test_gorusme_cevabi_formla_ezilmez(proje):
    yol = doldur(ob.form_uret(proje, "baslangic"), {"S-002": "Formdaki anlatım", "S-005": 16})
    ob.cevapla(proje, "S-002", "Görüşmede düzeltilen anlatım")
    sonuc = ob.form_oku(proje, yol)
    assert sonuc["farkli"] == ["S-002"] and sonuc["yeni"] == ["S-005"]
    k = ob.oku_kayit(proje)
    assert k["cevaplar"]["S-002"]["deger"] == "Görüşmede düzeltilen anlatım"
    assert k["cevaplar"]["S-002"]["kaynak"] == "gorusme"
    assert k["farklar"] == [{"soru": "S-002", "eski": "Görüşmede düzeltilen anlatım", "yeni": "Formdaki anlatım",
                             "kaynak": "form", "tarih": datetime.date.today().isoformat()}]
    assert ob.form_oku(proje, yol)["farkli"] == [] and len(ob.oku_kayit(proje)["farklar"]) == 1
    ob.cevapla(proje, "S-002", "Son anlatım")
    assert ob.oku_kayit(proje)["farklar"] == []               # gorusme farki kapatir


def test_form_cevabi_yeni_formla_guncellenir_ve_bildirilir(proje):
    yol = doldur(ob.form_uret(proje, "baslangic"), {"S-005": 16})
    ob.form_oku(proje, yol)
    doldur(yol, {"S-005": 20})
    assert ob.form_oku(proje, yol)["farkli"] == ["S-005"]
    assert ob.oku_kayit(proje)["cevaplar"]["S-005"]["deger"] == 20
    assert any(x["tur"] == "fark" and x["no"] == "S-005" for x in ob.eksikler(proje)["tamlik"])


def test_bilmiyorum_eksik_bizde_yok_degil(proje):
    yol = doldur(ob.form_uret(proje, "baslangic"), durumlar={"S-002": "Bilmiyorum", "S-008": "Bizde yok"},
                 cevaplar={"S-003": "bilmiyorum"})            # cevap hucresine yazilan da durum sayilir
    assert ob.form_oku(proje, yol)["hatali"] == []
    c = ob.oku_kayit(proje)["cevaplar"]
    assert c["S-002"]["durum"] == "bilmiyor" and c["S-008"]["durum"] == "yok" and c["S-003"]["durum"] == "bilmiyor"
    temel = [x["no"] for x in ob.eksikler(proje)["temel"]]
    assert "S-002" in temel and "S-003" in temel and "S-008" not in temel


def test_sayi_okuma(proje):
    yol = ob.form_uret(proje, "baslangic")
    for ham, beklenen in (("16", 16), (16.0, 16), (17, 17)):
        doldur(yol, {"S-005": ham})
        assert ob.form_oku(proje, yol)["hatali"] == []
        assert ob.oku_kayit(proje)["cevaplar"]["S-005"]["deger"] == beklenen
    doldur(yol, {"S-005": "16 kişi", "S-018": 7})
    sonuc = ob.form_oku(proje, yol)
    assert len(sonuc["hatali"]) == 1 and sonuc["hatali"][0]["sayfa"] == "Firma"
    c = ob.oku_kayit(proje)["cevaplar"]
    assert c["S-005"]["deger"] == 17 and c["S-018"]["deger"] == 7


def test_tarih_secenek_formul_ve_celiski_hatalari(proje):
    yol = doldur(ob.form_uret(proje, "baslangic"), {"S-012": "31.01.2027"})
    ob.form_oku(proje, yol)
    assert ob.oku_kayit(proje)["cevaplar"]["S-012"]["deger"] == "2027-01-31"
    doldur(yol, {"S-012": "ocak sonu", "S-006": "Belki", "S-005": "=8+8", "S-002": "Üretim"},
           {"S-002": "Bizde yok", "S-003": "Cevaplandı"})
    sonuc = ob.form_oku(proje, yol)
    assert len(sonuc["hatali"]) == 5
    assert set(ob.oku_kayit(proje)["cevaplar"]) == {"S-012"}


def test_unvan_yerine_kisi_adi_reddedilir(proje, capsys):
    tablo = [["Satış", "", "Ahmet Yılmaz", 4, "", ""], ["Mehmet Demir", "", "Depo Sorumlusu", 1, "", ""]]
    yol = doldur(ob.form_uret(proje, "baslangic"), tablolar={"S-010": tablo})
    assert ob.main(["oku", "--proje", str(proje), str(yol)]) == 0
    cikti = capsys.readouterr()
    kayit = (proje / "00_HAFIZA" / "on_bilgi.json").read_text(encoding="utf-8")
    for ad in ("Ahmet", "Mehmet"):
        assert ad not in kayit and ad not in cikti.out + cikti.err
    assert "kişi adı" in cikti.out
    assert ob.oku_kayit(proje)["birimler"] == [
        {"birim": "Satış", "bagli": "", "yonetici_rol": "", "kisi": 4, "lokasyon": ""}]


def test_ust_birim_yazimi_ve_kisi_adi(proje):
    tablo = [["Genel Müdürlük", "Yok", "Genel Müdür", 1, "", ""], ["Satış", "GENEL MÜDÜRLÜK", "Satış Müdürü", 2, "", ""],
             ["Depo", "Hasan Çelik", "Depo Sorumlusu", 1, "", ""]]
    yol = doldur(ob.form_uret(proje, "baslangic"), tablolar={"S-010": tablo})
    assert len(ob.form_oku(proje, yol)["hatali"]) == 1
    birimler = ob.oku_kayit(proje)["birimler"]
    assert [b["bagli"] for b in birimler] == ["", "Genel Müdürlük", ""]
    assert "Hasan" not in (proje / "00_HAFIZA" / "on_bilgi.json").read_text(encoding="utf-8")


@pytest.mark.parametrize("icerik", [b"bu bir excel degil", b""])
def test_bozuk_dosya_kaydi_degistirmez(proje, icerik):
    yol = proje / "bozuk.xlsx"
    yol.write_bytes(icerik)
    with pytest.raises(ValueError):
        ob.form_oku(proje, yol)
    assert ob.main(["oku", "--proje", str(proje), str(yol)]) == 2
    assert ob.oku_kayit(proje) is None


def test_form_olmayan_excel_reddedilir(proje):
    from openpyxl import Workbook
    yol = proje / "baska.xlsx"
    Workbook().save(yol)
    assert ob.main(["oku", "--proje", str(proje), str(yol)]) == 2
    assert ob.oku_kayit(proje) is None


# ---------------------------------------------------------------- birimler ve surec listesi

def test_birim_tablosu_yokken_birim_formu_basilmaz(proje, capsys):
    assert ob.main(["form", "--proje", str(proje), "--asama", "birim"]) == 2
    assert "birim tablosu" in capsys.readouterr().err


def test_sema_verilmis_ama_birimler_islenmemis(proje, capsys):
    ob.cevapla(proje, "S-009", "sema.pdf")
    assert ob.main(["form", "--proje", str(proje), "--asama", "birim"]) == 2
    assert "birimler --proje" in capsys.readouterr().err
    assert not {"S-009", "S-010"} & {x["no"] for x in ob.eksikler(proje)["temel"]}
    assert any("birimler" in x["soru"] for x in ob.eksikler(proje)["ajan"])


def test_birimler_komutu(proje, capsys):
    yol = proje / "birimler.json"
    yol.write_text(json.dumps([{"birim": "Satış", "bagli": "Ticaret", "yonetici_rol": "Ali Kaya"}]), encoding="utf-8")
    assert ob.main(["birimler", "--proje", str(proje), str(yol)]) == 2
    assert "Ali" not in capsys.readouterr().err and ob.oku_kayit(proje) is None
    yol.write_text(json.dumps(BIRIMLER, ensure_ascii=False), encoding="utf-8")
    assert ob.main(["birimler", "--proje", str(proje), str(yol)]) == 0
    k = ob.oku_kayit(proje)
    assert [b["birim"] for b in k["birimler"]] == ["Genel Müdürlük", "Satış", "Üretim"]
    assert k["alan_birim"]["operasyon"] == ""


def test_onaysiz_liste_ile_birim_formu_basilmaz(proje, capsys):
    baslangic_doldur(proje)
    assert ob.main(["surecler", "--proje", str(proje)]) == 0
    assert "SR-01" in capsys.readouterr().out
    assert ob.main(["form", "--proje", str(proje), "--asama", "birim"]) == 2
    assert "onay" in capsys.readouterr().err


def test_surec_kararlari_ve_onay(proje, capsys):
    p = ["surecler", "--proje", str(proje)]
    assert ob.main([*p, "--onayla"]) == 2                     # bos liste
    baslangic_doldur(proje)
    assert ob.main(p) == 0
    assert ob.main([*p, "--onayla"]) == 2                     # kararsiz aday var
    surecler = ob.oku_kayit(proje)["surecler"]
    adaylar = [s["no"] for s in surecler if s["karar"] == "aday"]
    assert ob.main([*p, "--karar", f"{adaylar[0]}=yok"]) == 2  # gerekce ister
    for no in adaylar:
        assert ob.main([*p, "--karar", f"{no}=yok", "--gerekce", "Ayrı süreç değil"]) == 0
    assert ob.main([*p, "--onayla"]) == 0
    onay = ob.oku_kayit(proje)["surec_listesi_onayi"]
    assert onay == datetime.date.today().isoformat()
    assert ob.main(p) == 0 and ob.oku_kayit(proje)["surec_listesi_onayi"] == onay   # yeni ad yok

    assert ob.main([*p, "--ekle", "Sevkiyat", "--birim", "Depo", "--rol", "Depo Sorumlusu"]) == 2
    assert ob.main([*p, "--ekle", "Sevkiyat", "--birim", "Üretim", "--rol", "Depo Sorumlusu"]) == 0
    k = ob.oku_kayit(proje)
    yeni = surec_bul(k, "Sevkiyat")
    assert yeni["karar"] == "var" and yeni["sahip_rol"] == "Depo Sorumlusu" and k["surec_listesi_onayi"] is None
    assert ob.main([*p, "--onayla"]) == 0
    assert ob.main([*p, "--birlestir", yeni["no"], surec_bul(k, "parça üretir")["no"]]) == 0
    k = ob.oku_kayit(proje)
    assert k["surec_listesi_onayi"] is None and "Sevkiyat" in surec_bul(k, "parça üretir")["birlesen"]


def test_akista_farkli_harfle_yazilan_birim_listedeki_adla_durur(proje):
    baslangic_doldur(proje, tablolar={"S-011": [[1, "sevkiyat yapılır", "ÜRETİM", "Üretim Müdürü"]]})
    ob.surec_listesi_kur(proje)
    assert surec_bul(ob.oku_kayit(proje), "sevkiyat yapılır")["birim"] == "Üretim"


def test_birimsiz_var_surec_onayi_engeller(proje):
    baslangic_doldur(proje)
    ob.surec_listesi_kur(proje)
    adaylar = [s["no"] for s in ob.oku_kayit(proje)["surecler"] if s["karar"] == "aday"]
    for no in adaylar[1:]:
        ob.surec_karar(proje, no, "yok", gerekce="Yok")
    ob.surec_karar(proje, adaylar[0], "var")
    with pytest.raises(ValueError, match="birim"):
        ob.surec_onayla(proje)
    ob.surec_karar(proje, adaylar[0], "var", birim="Üretim", rol="Üretim Müdürü")
    ob.surec_onayla(proje)


# ---------------------------------------------------------------- birim formu

def test_birim_formu_duzeni(proje, banka):
    kayit = onayli_liste(proje)
    yol = ob.form_uret(proje, "birim")
    wb = load_workbook(yol)
    adlar = wb.sheetnames
    assert adlar[0] == "Başlarken" and adlar[-2:] == ["Belgeler", "_form"]
    var = [s for s in kayit["surecler"] if s["karar"] == "var"]
    for s in var:
        ws, _ = satir_bul(wb, f"{s['no']}.amac")
        assert ws.title.startswith(f"{s['no']} ") and len(ws.title) <= 31
    assert {"Genel Müdürlük", "Satış", "Üretim"} <= set(adlar)
    assert satir_bul(wb, "S-016")[0].title == "Üretim"        # satin_alma -> Uretim
    with pytest.raises(AssertionError):                       # bilgi_islem: Bizde yok -> sorulmaz
        satir_bul(wb, "S-015")
    no = var[0]["no"]
    for anahtar, satir in ((f"{no}.adimlar", 7), (f"{no}.girdiler", 5), (f"{no}.riskler", 4),
                           (f"{no}.kpi", 3), (f"{no}.kanitlar", 5)):
        satir_bul(wb, f"{anahtar}#{satir}")
        with pytest.raises(AssertionError):
            satir_bul(wb, f"{anahtar}#{satir + 1}")
    ws, r = satir_bul(wb, f"{no}.adimlar#1")
    assert all(ws.cell(r, s).value is None for s in range(4, ws.max_column + 1))   # cevap onceden yazilmaz


def test_tek_birim_formu_ve_uzun_adlar(proje):
    baslangic_doldur(proje)
    ob.surec_listesi_kur(proje)
    for s in ob.oku_kayit(proje)["surecler"]:
        if s["karar"] == "aday":
            ob.surec_karar(proje, s["no"], "yok", gerekce="Yok")
    uzun = "Dış sevkiyat, gümrük ve depo/nakliye koordinasyon işleri"
    ob.surec_ekle(proje, uzun, "Satış", "Satış Müdürü")
    ob.surec_onayla(proje)
    wb = load_workbook(ob.form_uret(proje, "birim", "Satış"))
    assert "Satış" in wb.sheetnames and "Üretim" not in wb.sheetnames and "Genel Müdürlük" not in wb.sheetnames
    no = surec_bul(ob.oku_kayit(proje), uzun)["no"]
    ws, _ = satir_bul(wb, f"{no}.amac")
    assert len(ws.title) <= 31 and "/" not in ws.title and uzun in str(ws["B1"].value)
    with pytest.raises(ValueError):
        ob.form_uret(proje, "birim", "Muhasebe")


def surec_cevaplari(no: str, kpiler: list) -> dict:
    return {
        "cevaplar": {f"{no}.amac": "Müşterinin istediğini siparişe çevirir.",
                     f"{no}.baslangic": "Müşteri teklif ister.", f"{no}.bitis": "Sipariş onaylanır.",
                     f"{no}.sahip_rol": "Satış Müdürü", f"{no}.lokasyon": "Gebze"},
        "tablolar": {
            f"{no}.girdiler": [["teklif talebi", "Müşteri"]],
            f"{no}.ciktilar": [["onaylı sipariş", "Müşteri"]],
            f"{no}.adimlar": [["Teklif ver", "Satış Uzmanı", "Fiyatı ve süreyi yazar."],
                              ["Siparişi al", "Satış Uzmanı", "Onayı kaydeder."],
                              ["Üretime ver", "Satış Müdürü", "Siparişi iletir."]],
            f"{no}.riskler": [["Yetişmeyecek tarih verildi", "Kapasite kontrolü", "Geciken sipariş: 0"]],
            f"{no}.kpi": kpiler,
            f"{no}.kanitlar": [["Teklif kaydı", "ERP", "5 yıl"]],
        },
    }


def satis_kpileri() -> list:
    """Kutuphanedeki iki turden birer gosterge; kalan alanlari firma yazmis gibi."""
    yol = KOK / "skills" / "iso-9001-dokuman-seti" / "assets" / "surec_kutuphanesi.json"
    girdi = next(g for g in json.loads(yol.read_text(encoding="utf-8"))["surecler"] if g["ad"] == "Satış ve Sözleşme")
    secilen = [next(k for k in girdi["kpi"] if k["tur"] == tur) for tur in surec.KPI_TURLERI]
    yon = {"Yüksek iyi": "Yükselmesi iyi", "Düşük iyi": "Düşmesi iyi"}
    return [[k["ad"], k["formul"], k["birim"], yon[k["yon"]], k["hedef"], "", k["siklik"], "ERP teklif listesi"]
            for k in secilen]


def surec_formu_oku(proje: Path, kpiler: list | None = None) -> tuple[str, dict]:
    kayit = onayli_liste(proje)
    no = surec_bul(kayit, "Satış ve Sözleşme")["no"]
    yol = ob.form_uret(proje, "birim")
    c = surec_cevaplari(no, satis_kpileri() if kpiler is None else kpiler)
    doldur(yol, c["cevaplar"], tablolar=c["tablolar"])
    return no, ob.form_oku(proje, yol)


def test_surec_cevaplari_kayda_gecer(proje):
    no, sonuc = surec_formu_oku(proje)
    assert sonuc["hatali"] == []
    s = next(x for x in ob.oku_kayit(proje)["surecler"] if x["no"] == no)
    c = s["cevaplar"]
    assert c["amac"]["deger"] == "Müşterinin istediğini siparişe çevirir."
    assert c["adimlar"]["deger"][0] == {"ad": "Teklif ver", "kim": "Satış Uzmanı", "is": "Fiyatı ve süreyi yazar."}
    assert c["girdiler"]["deger"] == [{"ne": "teklif talebi", "kimden": "Müşteri"}]
    assert c["kpi"]["deger"][0]["yon"] in surec.KPI_YONLERI
    assert c["kanitlar"]["deger"] == [{"kayit": "Teklif kaydı", "yer": "ERP", "saklama": "5 yıl"}]


def test_surec_formunda_kisi_adi_reddedilir(proje):
    kayit = onayli_liste(proje)
    no = surec_bul(kayit, "Satış ve Sözleşme")["no"]
    yol = doldur(ob.form_uret(proje, "birim"), {f"{no}.sahip_rol": "Ayşe Kara"},
                 tablolar={f"{no}.adimlar": [["Teklif ver", "Fatma Öz", "Yazar."]]})
    sonuc = ob.form_oku(proje, yol)
    assert len(sonuc["hatali"]) == 2
    metin = (proje / "00_HAFIZA" / "on_bilgi.json").read_text(encoding="utf-8")
    assert "Ayşe" not in metin and "Fatma" not in metin


# ---------------------------------------------------------------- eksik ve gorusme

def _soru(no: str, onem: str, **ek) -> dict:
    return {"no": no, "std": ["*"], "asama": "baslangic", "alan": "kalite", "soru": f"{no} sorusu?", "neden": "n",
            "ornek": "o", "tur": "metin", "secenekler": [], "sutunlar": [], "belge": "", "kosul": None,
            "profil": "", "dokumanlar": ["YS-KY-PR-04"] if onem == "dokuman" else [], "maddeler": [], "onem": onem,
            **ek}


def test_gorusme_en_cok_15_ve_onem_sirasi(proje, banka, monkeypatch):
    ek = [_soru(f"S-9{i:02d}", "dokuman" if i < 10 else "yararli") for i in range(20)]
    temel = [s for s in banka if s["onem"] == "temel"]
    monkeypatch.setattr(soru_bankasi, "yukle", lambda: ek + temel)
    liste = ob.gorusme_listesi(proje)
    assert len(liste) == 15 and all(x["soru"] for x in liste)
    sira = [("temel", "tamlik", "dokuman", "yararli").index(x["onem"]) for x in liste]
    assert sira == sorted(sira) and liste[0]["onem"] == "temel" and liste[-1]["onem"] == "dokuman"
    asamalar = [x["asama"] for x in liste if x["onem"] == "temel"]
    assert asamalar == sorted(asamalar, key=("baslangic", "birim").index)


def test_bekleyen_dokumanlar(proje, banka, monkeypatch):
    ek = [_soru("S-901", "dokuman"), _soru("S-902", "dokuman"), _soru("S-903", "dokuman")]
    monkeypatch.setattr(soru_bankasi, "yukle", lambda: banka + ek)
    assert ob.bekleyen_dokumanlar(proje) == {}                # on bilgi kaydi olmayan proje etkilenmez
    ob.cevapla(proje, "S-902", "cevap")
    ob.cevapla(proje, "S-903", durum="yok")
    assert ob.bekleyen_dokumanlar(proje) == {"YS-KY-PR-04": ["S-901"]}
    ob.cevapla(proje, "S-901", durum="bilmiyor")
    assert ob.bekleyen_dokumanlar(proje) == {"YS-KY-PR-04": ["S-901"]}


def test_kosulu_saglanmayan_soru_eksik_sayilmaz(proje):
    ob.cevapla(proje, "S-006", "Hayır")
    assert "S-007" not in [x["no"] for x in ob.eksikler(proje)["temel"]]
    ob.cevapla(proje, "S-006", "Evet")
    assert "S-007" in [x["no"] for x in ob.eksikler(proje)["temel"]]


def test_onaysiz_surec_listesi_temel_eksik(proje):
    assert "SUREC-ONAYI" in [x["no"] for x in ob.eksikler(proje)["temel"]]
    onayli_liste(proje)
    assert "SUREC-ONAYI" not in [x["no"] for x in ob.eksikler(proje)["temel"]]


def test_alan_birim_gorusmede_duzeltilir(proje):
    baslangic_doldur(proje)
    def sahipsiz():
        return [x["no"] for x in ob.eksikler(proje)["tamlik"] if x["tur"] == "sahipsiz_gorev_alani"]
    assert "Finans" in sahipsiz()
    ob.cevapla(proje, "alan.finans", "Genel Müdürlük")
    assert "Finans" not in sahipsiz()


def test_ajanin_isi_firmaya_sorulmaz(proje, capsys):
    kpiler = [["Siparişe dönen teklif", "", "%", "Yükselmesi iyi", 40, 28, "aylık", "ERP"]]
    no, _ = surec_formu_oku(proje, kpiler)
    e = ob.eksikler(proje)
    ajan = " ".join(x["soru"] for x in e["ajan"] if x["no"] == no)
    assert "standart.nasil" in ajan and "kpi.formul" in ajan
    sorular = [x["soru"] for x in e["tamlik"] if x["no"].startswith(no)]
    assert any("hangi kayıttan" in s for s in sorular)        # kutuphaneden onerilen gostergenin kaynagi
    assert not any("standart." in s or "kpi." in s for s in sorular)
    assert ob.main(["eksik", "--proje", str(proje)]) == 0
    cikti = capsys.readouterr().out
    assert "GÖRÜŞME LİSTESİ" in cikti and "AJAN" in cikti


# ---------------------------------------------------------------- isleme

def test_isle_uygulamadan_dosya_yazmaz(proje):
    surec_formu_oku(proje)
    once = _dosyalar(proje)
    satirlar = ob.isle(proje)
    assert any("firma.calisan_sayisi" in s for s in satirlar)
    assert _dosyalar(proje) == once


def test_isle_dolu_profil_alanini_degistirmez(proje):
    ob.cevapla(proje, "S-001", "Ardıç Metal A.Ş.")
    ob.cevapla(proje, "S-005", "18")
    ob.cevapla(proje, "S-004", "Gebze fabrika; İzmir depo")
    ob.cevapla(proje, "S-006", "Evet")
    satirlar = ob.isle(proje, uygula=True)
    p = profil(proje)
    assert p["firma"]["unvan"] == UNVAN
    assert any(s.startswith("FARK:") and "firma.unvan" in s for s in satirlar)
    assert p["firma"]["calisan_sayisi"] == 18 and p["firma"]["regule"] is True
    assert p["firma"]["lokasyonlar"] == ["Gebze fabrika", "İzmir depo"]
    ob.cevapla(proje, "S-005", "20")
    assert any("firma.calisan_sayisi" in s for s in ob.isle(proje, uygula=True))
    assert profil(proje)["firma"]["calisan_sayisi"] == 18
    assert hafiza.profil_dogrula(profil(proje)) == []


def test_isle_logo(proje):
    ob.cevapla(proje, "S-008", "ardic-logo.png")
    assert any("logo dosyası bekleniyor" in s for s in ob.isle(proje, uygula=True))
    assert profil(proje)["kurumsal_kimlik"]["logo"] is None
    (proje / "gelen").mkdir()
    png(proje / "gelen", 40, 20, "ardic-logo.png")
    ob.isle(proje, uygula=True)
    assert profil(proje)["kurumsal_kimlik"]["logo"] == "gelen/ardic-logo.png"


def test_isle_logo_yok(proje):
    ob.cevapla(proje, "S-008", durum="yok")
    ob.isle(proje, uygula=True)
    assert profil(proje)["kurumsal_kimlik"]["logo_yok_onayi"] is True


def test_isle_sema_surecler_roller_ve_kart(proje):
    no, _ = surec_formu_oku(proje)
    satirlar = ob.isle(proje, uygula=True)
    p = profil(proje)
    assert hafiza.profil_dogrula(p) == []
    assert [b["birim"] for b in p["organizasyon"]] == ["Genel Müdürlük", "Satış", "Üretim"]
    assert {"Genel Müdür", "Satış Müdürü", "Üretim Müdürü"} <= {r["unvan"] for r in p["roller"]}
    assert not any("sorumluluk" in r for r in p["roller"])
    assert any("sorumluluk" in s for s in satirlar)
    assert [s["no"] for s in p["surecler"]] == [no]           # sahibi olmayan surec dizine girmez
    assert p["surecler"][0] == {"no": no, "ad": "Satış ve Sözleşme", "tur": "Ana süreç", "sahip_rol": "Satış Müdürü",
                                "birim": "Satış", "kart": f"YS-SK-{no[3:]}"}
    assert no in p["organizasyon"][1]["surecler"]

    klasor = proje / "00_HAFIZA" / "surecler"
    taslak = klasor / "taslak" / f"{no}.json"
    assert taslak.is_file() and not (klasor / f"{no}.json").exists()   # standart.nasil ajana kaldi
    once = _dosyalar(proje)
    ob.isle(proje, uygula=True)
    assert _dosyalar(proje) == once                                   # ikinci kosu degistirmez

    kart = json.loads(taslak.read_text(encoding="utf-8"))
    assert kart["standart"]
    for r in kart["standart"]:
        r["nasil"] = "Teklif kaydıyla yürür."
    taslak.write_text(json.dumps(kart, ensure_ascii=False), encoding="utf-8")
    ob.isle(proje, uygula=True)
    hazir = klasor / f"{no}.json"
    assert hazir.is_file() and not taslak.exists()
    assert surec.surec_dogrula(json.loads(hazir.read_text(encoding="utf-8"))) == []


def test_var_olan_kart_ezilmez(proje):
    no, _ = surec_formu_oku(proje)
    klasor = proje / "00_HAFIZA" / "surecler"
    klasor.mkdir(parents=True)
    (klasor / f"{no}.json").write_text('{"no": "%s", "amac": "elle yazılan"}' % no, encoding="utf-8")
    satirlar = ob.isle(proje, uygula=True)
    assert "elle yazılan" in (klasor / f"{no}.json").read_text(encoding="utf-8")
    assert any(s.startswith("FARK:") and no in s and "amac" in s for s in satirlar)


def test_isle_komutu(proje, capsys):
    assert ob.main(["isle", "--proje", str(proje)]) == 2      # kayit yok
    ob.cevapla(proje, "S-005", "18")
    assert ob.main(["isle", "--proje", str(proje)]) == 0
    assert "--uygula" in capsys.readouterr().out and profil(proje)["firma"]["calisan_sayisi"] == 0
    assert ob.main(["isle", "--proje", str(proje), "--uygula"]) == 0
    assert profil(proje)["firma"]["calisan_sayisi"] == 18


def test_cevapla_komutu(proje):
    assert ob.main(["cevapla", "--proje", str(proje), "S-005", "on iki"]) == 2
    assert ob.main(["cevapla", "--proje", str(proje), "S-999", "x"]) == 2
    assert ob.main(["cevapla", "--proje", str(proje), "S-005", "12"]) == 0
    assert ob.main(["cevapla", "--proje", str(proje), "S-002", "--durum", "bilmiyor"]) == 0
    c = ob.oku_kayit(proje)["cevaplar"]
    assert c["S-005"] == {"durum": "cevap", "deger": 12, "kaynak": "gorusme",
                          "tarih": datetime.date.today().isoformat()}
    assert c["S-002"]["durum"] == "bilmiyor"


# ---------------------------------------------------------------- cevap yeri disina yazilan

def _basilan_bul(wb, anahtar: str, kayma: int, sutun: int):
    ws, r = satir_bul(wb, anahtar)
    return ws, r + kayma, sutun


@pytest.mark.parametrize("yer", [
    ("S-002", 1, 4),        # aciklama satirinin ustu
    ("S-003", 0, 2),        # soru metninin ustu
    ("S-010", 0, 4),        # tablo sorusunun aciklamasi
    ("S-010#h", 0, 4),      # sutun basligi
    ("S-010#1", 0, 3),      # tablo satirinin durum hucresi
    ("S-014#1", 0, 12),     # cevap alaninin disi
    ("S-011#2", 0, 2),      # satir numarasi yerine metin
])
def test_cevap_yeri_disina_yazilan_bildirilir(proje, yer):
    yol = ob.form_uret(proje, "baslangic")
    wb = load_workbook(yol)
    ws, r, c = _basilan_bul(wb, *yer)
    ws.cell(r, c).value = "Depoda iki vardiya var"
    wb.save(yol)
    sonuc = ob.form_oku(proje, yol)
    (hata,) = sonuc["hatali"]
    assert (hata["sayfa"], hata["satir"]) == (ws.title, r) and "cevap yeri dışına" in hata["neden"]
    assert "vardiya" not in hata["neden"]


def test_baslarken_sayfasina_yazilan_bildirilir(proje):
    yol = ob.form_uret(proje, "baslangic")
    wb = load_workbook(yol)
    wb["Başlarken"]["F20"] = "Notum: cumartesi de çalışıyoruz"
    wb["Başlarken"]["F4"] = 3
    wb.save(yol)
    assert [(h["sayfa"], h["satir"]) for h in ob.form_oku(proje, yol)["hatali"]] == [
        ("Başlarken", 4), ("Başlarken", 20)]


def test_eklenen_tablo_satirindaki_sira_numarasi_hata_degil(proje):
    yol = doldur(ob.form_uret(proje, "baslangic"), tablolar={"S-010": BIRIM_TABLOSU})
    wb = load_workbook(yol)
    ws, r = satir_bul(wb, "S-010#2")
    satir_ekle(ws, r)
    ws.cell(r, 2).value, ws.cell(r, 4).value = 99, "Depo"
    wb.save(yol)
    assert ob.form_oku(proje, yol)["hatali"] == []


# ---------------------------------------------------------------- bos surec sayfalari

def _bos_donen(proje: Path) -> list[dict]:
    return [x for x in ob.eksikler(proje)["tamlik"] if "boş döndü" in x["soru"]]


def test_bos_surec_sayfalari_gorusme_listesini_doldurmaz(proje):
    var = [s for s in onayli_liste(proje)["surecler"] if s["karar"] == "var"]
    assert len(var) == 4
    assert _bos_donen(proje) == []                            # birim formu henuz donmedi
    (bekleyen,) = [x for x in ob.eksikler(proje)["tamlik"] if "birim formu bekleniyor" in x["soru"]]
    assert all(s["no"] in bekleyen["no"] for s in var)
    ob.form_oku(proje, ob.form_uret(proje, "birim"))          # bos dondu
    assert not any("bekleniyor" in x["soru"] for x in ob.eksikler(proje)["tamlik"])
    (hepsi,) = _bos_donen(proje)                              # ucten fazla: tek satir
    assert all(s["ad"] in hepsi["soru"] and s["no"] in hepsi["no"] for s in var)
    ob.surec_karar(proje, var[0]["no"], "yok", gerekce="Ayrı süreç değil")
    ob.surec_onayla(proje)
    satirlar = _bos_donen(proje)
    assert [x["no"] for x in satirlar] == [s["no"] for s in var[1:]]   # uc ve daha azi: surec basina bir
    assert all(s["ad"] in x["soru"] for s, x in zip(var[1:], satirlar))


def test_cevaplanan_surec_bos_sayilmaz(proje):
    no, _ = surec_formu_oku(proje)
    assert len(_bos_donen(proje)) == 3 and not any(no in x["no"] for x in _bos_donen(proje))


def test_tek_birimlik_formda_yalniz_okunan_surecler_bos_doner(proje):
    var = [s for s in onayli_liste(proje)["surecler"] if s["karar"] == "var"]
    satis = [s["no"] for s in var if s["birim"] == "Satış"]
    (uretim,) = [s["no"] for s in var if s["birim"] == "Üretim"]
    ob.form_oku(proje, ob.form_uret(proje, "birim", "Satış"))
    assert [x["no"] for x in _bos_donen(proje)] == satis
    (bekleyen,) = [x for x in ob.eksikler(proje)["tamlik"] if "birim formu bekleniyor" in x["soru"]]
    assert bekleyen["no"] == uretim and "Üretim" in bekleyen["soru"] and "Satış" not in bekleyen["soru"]
    ob.form_oku(proje, ob.form_uret(proje, "birim", "Üretim"))       # ikinci form oncekini silmez
    assert not any("bekleniyor" in x["soru"] for x in ob.eksikler(proje)["tamlik"])
    (hepsi,) = _bos_donen(proje)
    assert uretim in hepsi["no"] and all(no in hepsi["no"] for no in satis)


# ---------------------------------------------------------------- bilmiyorum gercek cevabi ezmez

def test_formdaki_bilmiyorum_gercek_cevabi_ezmez(proje):
    ob.form_oku(proje, doldur(ob.form_uret(proje, "baslangic"), {"S-002": "Metal parça"}))
    ikinci = doldur(ob.form_uret(proje, "baslangic"), durumlar={"S-002": "Bilmiyorum"})
    for _ in range(2):                                              # ayni form iki kez: tek fark
        ob.form_oku(proje, ikinci)
    k = ob.oku_kayit(proje)
    assert k["cevaplar"]["S-002"]["deger"] == "Metal parça" and k["cevaplar"]["S-002"]["durum"] == "cevap"
    assert [(f["soru"], f["eski"], f["yeni"]) for f in k["farklar"]] == [("S-002", "Metal parça", "bilmiyor")]
    ob.cevapla(proje, "S-002", durum="bilmiyor")                    # danismanin acik karari gecerlidir
    assert ob.oku_kayit(proje)["cevaplar"]["S-002"]["durum"] == "bilmiyor"


# ---------------------------------------------------------------- onizlemede eski ve yeni deger

def test_onizleme_degisen_varsayilani_eski_ve_yeni_degerle_gosterir(proje):
    assert profil(proje)["firma"]["regule"] is False
    ob.cevapla(proje, "S-006", "Evet")
    satirlar = ob.isle(proje)
    assert "DEĞİŞİR firma.regule: hayır → evet" in satirlar
    assert not any(s.startswith("EKLE:") and "firma.regule" in s for s in satirlar)


# ---------------------------------------------------------------- tablonun altina yazilan not

def test_tablodan_kopuk_satir_cevap_yeri_disi_hatasidir(proje):
    kayit = onayli_liste(proje)
    no = surec_bul(kayit, "Satış ve Sözleşme")["no"]
    yol = doldur(ob.form_uret(proje, "birim"), tablolar={f"{no}.kanitlar": [["Teklif kaydı", "ERP", "5 yıl"]]})
    wb = load_workbook(yol)
    ws, ilk = satir_bul(wb, f"{no}.kanitlar#1")
    son = ilk
    while str(ws.cell(son + 1, 1).value).startswith(f"{no}.kanitlar#"):
        son += 1
    for _ in range(3):
        satir_ekle(ws, son + 1)
    ws.cell(son + 1, 4).value = "Sözleşme"                           # bitisik: yeni tablo satiri
    ws.cell(son + 3, 4).value = "Not: arşiv taşınıyor"               # araya bos satir girdi
    wb.save(yol)
    (hata,) = ob.form_oku(proje, yol)["hatali"]
    assert hata["satir"] == son + 3 and "cevap yeri dışına" in hata["neden"]
    s = surec_bul(ob.oku_kayit(proje), "Satış ve Sözleşme")
    assert [r["kayit"] for r in s["cevaplar"]["kanitlar"]["deger"]] == ["Teklif kaydı", "Sözleşme"]


# ---------------------------------------------------------------- surec listesi onayi

def test_onay_eksigi_firmaya_soru_danismana_is_olarak_yazilir(proje):
    e = ob.eksikler(proje)
    (soru,) = [x["soru"] for x in e["temel"] if x["no"] == "SUREC-ONAYI"]
    assert soru == "Süreç listesi işinizi doğru anlatıyor mu, eksik veya fazla süreç var mı?"
    (is_,) = [x["soru"] for x in e["ajan"] if x["no"] == "SUREC-ONAYI"]
    assert "--onayla" in is_
    onayli_liste(proje)
    e = ob.eksikler(proje)
    assert not any(x["no"] == "SUREC-ONAYI" for x in [*e["temel"], *e["ajan"]])


# ---------------------------------------------------------------- firmada olmayan gorev alani

def test_bizde_yok_alaninin_sorusu_eksik_sayilmaz_tanimsiz_alaninki_sorulur(proje):
    onayli_liste(proje)                                       # bilgi_islem: Bizde yok
    assert "S-015" not in [x["no"] for x in ob.eksikler(proje)["yararli"]]
    ob.cevapla(proje, "alan.bilgi_islem", "Muhasebe")         # listede olmayan birim
    assert "S-015" in [x["no"] for x in ob.eksikler(proje)["yararli"]]
    ob.surec_onayla(proje)
    wb = load_workbook(ob.form_uret(proje, "birim"))
    ws, r = satir_bul(wb, "S-015")
    assert ws.title == "Genel Müdürlük"
    assert any("belli olmayan" in str(ws.cell(i, 2).value) for i in range(1, r))


def test_bizde_yok_alaninin_temel_sorusu_kendi_notuyla_basilir(proje, banka, monkeypatch):
    ek = _soru("S-904", "temel", asama="birim", alan="bilgi_islem")
    monkeypatch.setattr(soru_bankasi, "yukle", lambda: banka + [ek])
    onayli_liste(proje)                                       # bilgi_islem: Bizde yok
    wb = load_workbook(ob.form_uret(proje, "birim"))
    ws, r = satir_bul(wb, "S-904")
    assert ws.title == "Genel Müdürlük"
    assert not any("belli olmayan" in str(ws.cell(i, 2).value) for i in range(1, r))
    assert str(ws.cell(r + 1, 4).value).startswith("Bu işin sizde yapılmadığını yazdınız; yine de cevaplayın.")


# ---------------------------------------------------------------- uctan uca denemede bulunanlar

def _tamlik(proje: Path, tur: str) -> list[dict]:
    return [x for x in ob.eksikler(proje)["tamlik"] if x["tur"] == tur]


def test_kapsamdaki_kisi_toplamdan_buyukse_sorulur(proje):
    ob.cevapla(proje, "S-005", "86")
    ob.cevapla(proje, "S-018", "80")
    assert _tamlik(proje, "celiski") == []
    ob.cevapla(proje, "S-018", "95")
    (x,) = _tamlik(proje, "celiski")
    assert x["soru"] == "Toplam 86 kişi, sertifika kapsamında 95 kişi yazılmış. Hangisi doğru?"


@pytest.mark.parametrize("toplam, bos_birim, soruluyor", [
    ("18", False, False), ("17", False, True), ("30", False, True), ("17", True, False)])
def test_birim_toplami_calisan_sayisiyla_karsilastirilir(proje, toplam, bos_birim, soruluyor):
    birimler = [dict(b) for b in BIRIMLER]
    if bos_birim:
        del birimler[0]["kisi"]
    ob.birimleri_yaz(proje, birimler)
    ob.cevapla(proje, "S-005", toplam)
    sorular = [x["soru"] for x in _tamlik(proje, "celiski")]
    assert bool(sorular) == soruluyor
    if soruluyor:
        assert f"Toplam {toplam} kişi" in sorular[0] and "18 kişi" in sorular[0]


def _is_akisi(proje: Path, satirlar: list[list]) -> dict:
    """Ayni formun is akisi tablosunu (S-011) yeniden doldurup okutur."""
    yol = doldur(ob.form_uret(proje, "baslangic"), tablolar={"S-011": satirlar})
    return ob.form_oku(proje, yol)


def test_formda_yalniz_eklenen_satir_ve_hucre_fark_sayilmaz(proje):
    _is_akisi(proje, [[1, "teklif hazırlar", "Satış", ""]])
    sonuc = _is_akisi(proje, [[1, "teklif hazırlar", "Satış", "Satış Uzmanı"], [2, "parça üretir", "Üretim", ""]])
    assert sonuc["farkli"] == [] and sonuc["yeni"] == ["S-011"]
    k = ob.oku_kayit(proje)
    assert k["farklar"] == [] and len(k["cevaplar"]["S-011"]["deger"]) == 2


def test_tablo_farki_yalniz_farkli_satirlari_gosterir(proje):
    isler = ["teklif", "sipariş", "üretim", "sevkiyat", "fatura", "tahsilat"]
    _is_akisi(proje, [[i, ad, "Satış", ""] for i, ad in enumerate(isler, 1)])
    yeni = ["teklif", "satın alma", "montaj", "boya", "paketleme", "iade"]
    assert _is_akisi(proje, [[i, ad, "Satış", ""] for i, ad in enumerate(yeni, 1)])["farkli"] == ["S-011"]
    (x,) = _tamlik(proje, "fark")
    assert "(tablo)" not in x["soru"] and "teklif" not in x["soru"]
    assert "1. cevapta olup 2. cevapta olmayan satır: " in x["soru"] and "sipariş" in x["soru"]
    assert "2. cevapta olup 1. cevapta olmayan satır: " in x["soru"] and "montaj" in x["soru"]
    assert "ve 2 satır daha" in x["soru"] and "tahsilat" not in x["soru"]


def test_ayni_turden_cok_soru_tek_satirda_toplanir(proje, capsys):
    adlar = ["Bakım", "Depo", "Sevkiyat", "Kalıp"]
    for ad in adlar:
        ob.surec_ekle(proje, ad, None, None)
    assert len(_tamlik(proje, "sahipsiz_surec")) == 4                      # gercek konu sayisi degismez
    (x,) = [x for x in ob.gorusme_listesi(proje) if x.get("tur") == "sahipsiz_surec"]
    assert x["soru"] == "Şu süreçlerin sonucundan hangi unvan sorumlu? Bakım; Depo; Sevkiyat; Kalıp"
    sayi = len(ob.eksikler(proje)["tamlik"])
    assert ob.main(["eksik", "--proje", str(proje)]) == 0
    cikti = capsys.readouterr().out
    assert f"tamlik {sayi}," in cikti and x["soru"] in cikti
    assert f"[tamlik] Şu süreçlerin" in cikti


def test_ayni_kart_alani_ucten_cok_surecte_eksikse_tek_satir(proje):
    var = [s for s in onayli_liste(proje)["surecler"] if s["karar"] == "var"]
    for i, s in enumerate(var, 1):
        ob.cevapla(proje, f"{s['no']}.kpi", json.dumps([{"ad": f"Rakam {i}"}]))
    anahtarlar = [f"{s['no']}.kpi.kaynak" for s in var]
    tekil = [x["no"] for x in ob.eksikler(proje)["tamlik"] if x["no"].endswith(".kpi.kaynak")]
    assert tekil == anahtarlar and len(tekil) == 4                          # gercek konu sayisi degismez
    liste = ob._toplu(ob.eksikler(proje)["tamlik"])                         # 15'lik sinirdan once
    (x,) = [x for x in liste if "hangi kayıttan" in x["soru"]]
    assert x["no"] == ", ".join(anahtarlar) and x["tur"] == "kart"
    assert x["soru"].startswith("Şu rakamlar hangi kayıttan veya programdan alınır? ")
    assert all(f"{s['ad']}: Rakam {i}" in x["soru"] for i, s in enumerate(var, 1))   # kutuphane rakami da eklenebilir
    assert x["soru"].count(": Rakam ") == 4 and "süreci:" not in x["soru"]


def test_surec_adi_satirda_iki_kez_yazilmaz(proje, capsys):
    ob.surec_ekle(proje, "Bakım", None, None)
    assert ob.main(["eksik", "--proje", str(proje)]) == 0
    assert '[tamlik] "Bakım" sürecinin sonucundan' in capsys.readouterr().out


def test_olmayan_standardin_dokumani_beklemez(proje, banka, monkeypatch):
    ek = _soru("S-901", "dokuman", dokumanlar=["YS-BG-PR-01", "YS.YZ.PR.02", "YS-KY-PR-04", "YS-PR-07"])
    monkeypatch.setattr(soru_bankasi, "yukle", lambda: banka + [ek])
    ob.cevapla(proje, "S-002", "Metal parça")
    beklenen = {"YS-KY-PR-04": ["S-901"], "YS-PR-07": ["S-901"]}
    assert ob.bekleyen_dokumanlar(proje) == beklenen == ob.eksikler(proje)["bekleyen_dokumanlar"]


def test_semada_olmayan_birim_adi_soruda_yazilir(proje):
    baslangic_doldur(proje)
    ob.cevapla(proje, "alan.finans", "Muhasebe Birimi")
    (x,) = [x for x in _tamlik(proje, "sahipsiz_gorev_alani") if x["no"] == "Finans"]
    assert x["soru"].startswith("Muhasebe Birimi şemada yok. Finans işleri hangi birimde yapılıyor?")


def test_bizde_yok_alaninda_temel_soru_yine_sorulur(proje, banka, monkeypatch):
    ek = [_soru("S-901", "temel", alan="bilgi_islem", asama="birim"),
          _soru("S-902", "dokuman", alan="bilgi_islem", asama="birim")]
    monkeypatch.setattr(soru_bankasi, "yukle", lambda: banka + ek)
    onayli_liste(proje)
    e = ob.eksikler(proje)
    assert "S-901" in [x["no"] for x in e["temel"]] and "S-902" not in [x["no"] for x in e["dokuman"]]
    assert ob.bekleyen_dokumanlar(proje) == {}
    wb = load_workbook(ob.form_uret(proje, "birim"))
    satir_bul(wb, "S-901")
    with pytest.raises(AssertionError):
        satir_bul(wb, "S-902")


# ---------------------------------------------------------------- kisi adi uyarisi

def test_serbest_metinde_kisi_isareti_uyari_olur(proje, capsys):
    tablo = [["Satış", "", "Satış Müdürü", 4, "", "teklif hazırlar; Fatma Hanım'a onaylatır"]]
    yol = doldur(ob.form_uret(proje, "baslangic"),
                 {"S-002": "Üretimi Ahmet Bey yürütür.", "S-003": "Sayın Yıldız onayındaki işler"},
                 tablolar={"S-010": tablo})
    assert ob.main(["oku", "--proje", str(proje), str(yol)]) == 0
    cikti = capsys.readouterr().out
    assert cikti.count("UYARI:") == 3 and "unvana çevirin" in cikti and "HATALI" not in cikti
    kayit = (proje / "00_HAFIZA" / "on_bilgi.json").read_text(encoding="utf-8")
    for ad in ("Ahmet", "Yıldız", "Fatma"):
        assert ad not in cikti and ad not in kayit
    k = ob.oku_kayit(proje)
    assert k["cevaplar"]["S-002"]["deger"] == "Üretimi [unvan yazın] yürütür."
    assert k["cevaplar"]["S-003"]["deger"] == "[unvan yazın] onayındaki işler"
    assert k["birimler"][0]["isler"] == ["teklif hazırlar", "[unvan yazın]'a onaylatır"]


@pytest.mark.parametrize("yazilan,kalan", [
    ("Onayı Ahmet Yılmaz Bey verir", "[unvan yazın] verir"),     # emin degil: fazla silmek sizdirmaktan iyi
    ("Ayşe Nur Kaya Hanım onaylar", "[unvan yazın] onaylar"),
    ("formu Ayşe Nur Kaya Demir Hanım imzalar", "formu [unvan yazın] imzalar"),
    ("İnsan Kaynakları Ayşe Nur Kaya Hanım", "İnsan Kaynakları [unvan yazın]"),
    ("Sayın Ayşe Nur Kaya Demir imzalar", "[unvan yazın] imzalar"),
    ("Sayın Satış Müdürü onaylar", "Sayın Satış Müdürü onaylar"),
    ("Sayın Satış Müdürü Ayşe Kaya onaylar", "Sayın Satış Müdürü [unvan yazın] onaylar"),
    ("Deniz Kaynak Hanım'a sorulur", "[unvan yazın]'a sorulur"),
    ("SAYIN AHMET YILMAZ imzalar", "[unvan yazın] imzalar"),
    ("Sayın Ahmet Yılmaz Bey", "[unvan yazın]"),
    ("sayın ahmet yılmaz", "[unvan yazın]"),
    ("Satın Alma Sorumlusu Ayşe Hanım", "Satın Alma Sorumlusu [unvan yazın]"),
    ("Genel Müdür Bey onaylar", "Genel Müdür Bey onaylar"),
    ("Ürünleri sayın ve kaydedin", "Ürünleri sayın ve kaydedin"),
    ("Malzemeyi sayın irsaliye ile karşılaştırın", "Malzemeyi sayın irsaliye ile karşılaştırın"),
    ("Onaya Sayın Genel Müdür katılır", "Onaya Sayın Genel Müdür katılır"),
    ("Sayın Müdür Ahmet Yılmaz'a verilir", "Sayın Müdür [unvan yazın]'a verilir"),
])
def test_kisi_isareti_kayda_yazilmaz(proje, yazilan, kalan):
    ob.cevapla(proje, "S-002", yazilan)
    assert ob.oku_kayit(proje)["cevaplar"]["S-002"]["deger"] == kalan


def test_cevapla_kisi_adini_yazmaz_ve_uyarir(proje, capsys):
    assert ob.main(["cevapla", "--proje", str(proje), "S-002", "Üretimi Ahmet Bey yürütür."]) == 0
    cikti = capsys.readouterr().out
    assert "UYARI:" in cikti and "Ahmet" not in cikti
    tablo = json.dumps([{"Belge adı": "Mehmet Bey'in listesi"}], ensure_ascii=False)
    assert ob.main(["cevapla", "--proje", str(proje), "S-014", tablo]) == 0
    kayit = (proje / "00_HAFIZA" / "on_bilgi.json").read_text(encoding="utf-8")
    assert "Ahmet" not in kayit and "Mehmet" not in kayit and "UYARI:" in capsys.readouterr().out
    assert ob.main(["cevapla", "--proje", str(proje), "S-003", "Metal parça üretimi"]) == 0
    assert "UYARI:" not in capsys.readouterr().out


def test_bey_ve_sayin_gecen_olagan_metin_uyari_vermez(proje):
    yol = doldur(ob.form_uret(proje, "baslangic"),
                 {"S-002": "Beyaz eşya parçası; Beypazarı deposu", "S-003": "Parçaları sayıp sevk ederiz."})
    sonuc = ob.form_oku(proje, yol)
    assert sonuc["uyari"] == [] and sonuc["hatali"] == []


# ---------------------------------------------------------------- surec alanlari

def test_musteri_sorulmaz_ama_gorusmede_yazilabilir(proje):
    kayit = onayli_liste(proje)
    no = surec_bul(kayit, "Satış ve Sözleşme")["no"]
    wb = load_workbook(ob.form_uret(proje, "birim"))
    satir_bul(wb, f"{no}.yetkinlik")
    with pytest.raises(AssertionError):
        satir_bul(wb, f"{no}.musteri")
    ob.cevapla(proje, f"{no}.musteri", "Otomotiv yan sanayi firmaları")
    s = next(x for x in ob.oku_kayit(proje)["surecler"] if x["no"] == no)
    assert s["cevaplar"]["musteri"]["deger"] == "Otomotiv yan sanayi firmaları"


# ---------------------------------------------------------------- gorunum

def _tablo_genislikleri(ws, anahtar: str) -> list[int]:
    return [*(b - a for a, b in zip(sutun_baslari(ws, anahtar), sutun_baslari(ws, anahtar)[1:])),
            12 - sutun_baslari(ws, anahtar)[-1]]


def test_tablo_cevap_alaninin_tamamina_yayilir(proje):
    kayit = onayli_liste(proje)
    no = surec_bul(kayit, "Satış ve Sözleşme")["no"]
    wb = load_workbook(ob.form_uret(proje, "birim"))
    for alan, genislikler in (("girdiler", [4, 4]), ("adimlar", [2, 2, 4]), ("riskler", [3, 3, 2]),
                              ("kpi", [1] * 8), ("kanitlar", [3, 3, 2])):
        ws, r = satir_bul(wb, f"{no}.{alan}#1")
        assert _tablo_genislikleri(ws, f"{no}.{alan}") == genislikler, alan
        assert ws.row_dimensions[r].height >= 30
        assert all(ws.cell(r, c).alignment.horizontal == "left" for c in sutun_baslari(ws, f"{no}.{alan}"))
        assert ws.cell(r, 2).font.size <= 9 and ws.cell(r, 2).font.color.rgb == "FF808080"
    wb = load_workbook(ob.form_uret(proje, "baslangic"))
    for anahtar, genislikler in (("S-010", [2, 1, 1, 1, 1, 2]), ("S-011", [1, 3, 2, 2]), ("S-014", [3, 3, 2])):
        ws, _ = satir_bul(wb, f"{anahtar}#1")
        assert _tablo_genislikleri(ws, anahtar) == genislikler, anahtar


def test_cevap_hucreleri_sola_yasli_tarih_bicimli(proje):
    wb = load_workbook(ob.form_uret(proje, "baslangic"))
    for no in ("S-001", "S-005", "S-012"):
        ws, r = satir_bul(wb, no)
        assert ws.cell(r, 4).alignment.horizontal == "left", no
    assert ws.cell(r, 4).number_format == "DD.MM.YYYY"


def test_gorev_alani_satiri_tek_satir_ve_birim_listesinden_secilir(proje):
    wb = load_workbook(ob.form_uret(proje, "baslangic"))
    ws, r = satir_bul(wb, "alan.ik")
    assert ws.row_dimensions[r].height <= 20
    _, ilk = satir_bul(wb, "S-010#1")
    _, son = satir_bul(wb, "S-010#12")
    (liste,) = [d for d in ws.data_validations.dataValidation if f"D{r}" in d.sqref]
    assert liste.formula1 == f"$D${ilk}:$D${son}" and not liste.showErrorMessage


def test_notlarda_cift_nokta_yok(proje):
    onayli_liste(proje)
    wb = load_workbook(ob.form_uret(proje, "birim"))
    metinler = [str(h.value) for ws in wb.worksheets[:-1] for satir in ws.iter_rows() for h in satir if h.value]
    assert any("Bu işle ilgili örnek" in m for m in metinler) and not any(".." in m for m in metinler)


def test_sorusu_olmayan_birim_sayfasinda_bos_baslik_yok(proje):
    onayli_liste(proje)
    wb = load_workbook(ob.form_uret(proje, "birim"))
    ws = wb["Satış"]                                          # Satis'a ait birim sorusu yok
    metin = " ".join(str(h.value) for satir in ws.iter_rows() for h in satir if h.column > 1 and h.value)
    assert "Bu birim için ayrı soru yok; aşağıdaki süreç sayfalarını doldurun." in metin
    assert "Satış ve Sözleşme" in metin and ws["B3"].value is None and ws["C3"].value is None
    assert wb["Üretim"]["B3"].value == "Soru"


# ---------------------------------------------------------------- araya eklenen satir

def _tabloya_ek(proje: Path, hucreler: dict[int, object]) -> dict:
    yol = doldur(ob.form_uret(proje, "baslangic"), tablolar={"S-010": BIRIM_TABLOSU})
    wb = load_workbook(yol)
    ws, r = satir_bul(wb, "S-010#3")
    satir_ekle(ws, r)                                         # yeni satirda birlestirme yok
    for c, deger in hucreler.items():
        ws.cell(r, c).value = deger
    wb.save(yol)
    return ob.form_oku(proje, yol)


def test_eklenen_satirda_grubun_herhangi_bir_hucresi_o_sutundur(proje):
    # sutunlar: Birim D-E, ust birim F, yonetici G, kisi H, lokasyon I, isler J-K
    assert _tabloya_ek(proje, {5: "Depo", 7: "Depo Sorumlusu", 8: 3, 11: "ürün sevk eder"})["hatali"] == []
    assert ob.oku_kayit(proje)["birimler"][2] == {
        "birim": "Depo", "bagli": "", "yonetici_rol": "Depo Sorumlusu", "kisi": 3, "lokasyon": "",
        "isler": ["ürün sevk eder"]}


def test_ayni_sutuna_iki_hucre_yazilirsa_satir_hatali(proje):
    (hata,) = _tabloya_ek(proje, {4: "Depo", 10: "ürün sevk eder", 11: "sayım yapar"})["hatali"]
    assert "iki hücre" in hata["neden"] and "sevk" not in hata["neden"]
    assert "isler" not in ob.oku_kayit(proje)["birimler"][2]


# ---------------------------------------------------------------- diger yazma yollari

def test_gerekce_surec_adi_ve_sema_isleri_kisi_adi_tasimaz(proje):
    kayit = onayli_liste(proje)
    no = surec_bul(kayit, "Satış ve Sözleşme")["no"]
    ob.surec_karar(proje, no, "yok", "Bu işi Ahmet Bey dışarıda yaptırıyor")
    with pytest.raises(ValueError, match="kişi adı"):
        ob.surec_ekle(proje, "Ahmet Bey'in işleri", None, None)
    ob.birimleri_yaz(proje, [{"birim": "Depo", "isler": ["Fatma Hanım'a teslim eder"]}])
    metin = (proje / "00_HAFIZA" / "on_bilgi.json").read_text(encoding="utf-8")
    assert "Ahmet" not in metin and "Fatma" not in metin and metin.count("[unvan yazın]") == 2


# ---------------------------------------------------------------- surec adi

def test_surec_adi_degisir_eski_ad_baglantida_ve_yeniden_kosuda_kalir(proje, capsys):
    kayit = onayli_liste(proje)
    no = surec_bul(kayit, "teklif hazırlar")["no"]
    p = ["surecler", "--proje", str(proje)]
    assert ob.main([*p, "--ad", no, "Satış ve Teklif"]) == 0
    k = ob.oku_kayit(proje)
    s = surec_bul(k, "Satış ve Teklif")
    assert s["no"] == no and "teklif hazırlar" in s["birlesen"] and k["surec_listesi_onayi"] is None
    assert not any("teklif hazırlar" in x.get("benzer", []) for x in k["surecler"])
    ob.surec_listesi_kur(proje)
    assert [x["ad"] for x in ob.oku_kayit(proje)["surecler"]] == [x["ad"] for x in k["surecler"]]


@pytest.mark.parametrize("no,ad", [("SR-99", "Yeni"), ("SR-01", "  "), ("SR-01", "Satış ve Sözleşme"),
                                   ("SR-01", "Ahmet Bey'in işleri")])
def test_surec_adi_degistirme_reddi(proje, no, ad, capsys):
    once = onayli_liste(proje)
    assert surec_bul(once, "Satış ve Sözleşme")["no"] != "SR-01"
    assert ob.main(["surecler", "--proje", str(proje), "--ad", no, ad]) == 2
    assert ob.oku_kayit(proje) == once


# ---------------------------------------------------------------- kutuphaneler

def test_bozuk_kutuphane_dosyasi_uyari_verir_sonraki_adaya_gecer(tmp_path, monkeypatch, capsys):
    betik = tmp_path / "skills" / "iso-on-analiz" / "scripts"
    kopya = betik.parent / "assets" / "surec_kutuphaneleri"
    for klasor in (betik, kopya):
        klasor.mkdir(parents=True)
    (kopya / "iso-9001.json").write_text('{"std": "iso-9001", yarım', encoding="utf-8")
    (kopya.parent / "surec_kutuphanesi.json").write_text('{"std": "iso-9001", "surum": "2026", "surecler": []}',
                                                         encoding="utf-8")
    monkeypatch.setattr(ob, "KLASOR", betik)
    assert set(ob.kutuphaneler({"standartlar": [{"kod": "iso-9001"}]})) == {"iso-9001"}
    uyari = capsys.readouterr().err
    assert "UYARI:" in uyari and "iso-9001.json" in uyari

def test_kutuphane_skill_kopyasinda_bulunur(tmp_path, monkeypatch, capsys):
    betik = tmp_path / "skills" / "iso-on-analiz" / "scripts"
    kopya = betik.parent / "assets" / "surec_kutuphaneleri"
    kardes = tmp_path / "skills" / "iso-14001-dokuman-seti" / "assets"
    for klasor in (betik, kopya, kardes):
        klasor.mkdir(parents=True)
    (kopya / "iso-9001.json").write_text('{"std": "iso-9001", "surum": "2026", "surecler": []}', encoding="utf-8")
    (kardes / "surec_kutuphanesi.json").write_text('{"std": "iso-14001", "surum": "2015", "surecler": []}',
                                                   encoding="utf-8")
    monkeypatch.setattr(ob, "KLASOR", betik)
    p = {"standartlar": [{"kod": "iso-9001"}, {"kod": "iso-14001", "surum": "2026"}, {"kod": "iso-10002"}]}
    assert set(ob.kutuphaneler(p)) == {"iso-9001", "iso-14001"}
    uyari = capsys.readouterr().err
    assert "iso-10002" in uyari and "2015" in uyari


def test_sayi_sutununa_yazilan_bilmiyorum_hata_degil_durumdur(proje):
    yol = doldur(ob.form_uret(proje, "baslangic"), tablolar={"S-011": [["Bilmiyorum"]]})
    assert ob.form_oku(proje, yol)["hatali"] == []
    assert ob.oku_kayit(proje)["cevaplar"]["S-011"]["durum"] == "bilmiyor"


@pytest.mark.parametrize("kpi", [{"birim": "%"}, {"ad": "", "birim": "%"}, {"ad": None, "birim": "%"}])
def test_adi_olmayan_gosterge_eksik_listesini_bozmaz(proje, kpi):
    no, _ = surec_formu_oku(proje)
    kayit = ob.oku_kayit(proje)
    next(s for s in kayit["surecler"] if s["no"] == no)["cevaplar"]["kpi"] = {"durum": "cevap", "deger": [kpi], "kaynak": "form", "tarih": "2027-01-02"}
    (proje / "00_HAFIZA" / "on_bilgi.json").write_text(json.dumps(kayit, ensure_ascii=False), encoding="utf-8")
    sorular = [x["soru"] for x in ob.eksikler(proje)["tamlik"]]
    assert not any('""' in s for s in sorular)


@pytest.mark.parametrize("yazilan,durum", [("Bilmiyorum", "bilmiyor"), ("bizde yok", "yok"), ("Yok", "yok")])
def test_tablo_hucresine_yazilan_bilmiyorum_cevap_sayilmaz(proje, yazilan, durum):
    """Firma cogunlukla durum sutununu degil, tablonun ilk hucresini kullanir."""
    yol = doldur(ob.form_uret(proje, "baslangic"), tablolar={"S-014": [[yazilan]]})
    ob.form_oku(proje, yol)
    assert ob.oku_kayit(proje)["cevaplar"]["S-014"]["durum"] == durum

    yol = doldur(ob.form_uret(proje, "baslangic"), tablolar={"S-014": [["İzin formu", "Bilmiyorum", "Evet"]]})
    ob.form_oku(proje, yol)
    assert ob.oku_kayit(proje)["cevaplar"]["S-014"]["durum"] == "cevap"


def test_degismeyen_taslak_da_eksigiyle_bildirilir(proje):
    surec_formu_oku(proje)
    ob.isle(proje, uygula=True)
    ikinci = [x for x in ob.isle(proje, uygula=True) if x.startswith("TASLAK:")]
    assert ikinci and all("eksik: " in x for x in ikinci)


# ---------------------------------------------------------------- dal denetimi

def test_temel_soruda_bizde_yok_soruyu_kapatmaz(proje):
    ob.cevapla(proje, "S-005", durum="yok")
    ob.cevapla(proje, "S-008", durum="yok")
    acik = {x["no"] for x in ob.eksikler(proje)["temel"]}
    assert "S-005" in acik and "S-008" not in acik          # calisan sayisi sorulur, logo olmayabilir


def test_silinen_ve_yok_denen_surecin_celiskisi_sorulmaz(proje):
    kayit = onayli_liste(proje)
    a, b = [s["no"] for s in kayit["surecler"] if s["karar"] == "var"][:2]
    kayit["farklar"] = [{"soru": f"{n}.amac", "eski": "Bir", "yeni": "İki", "kaynak": "form", "tarih": "2027-01-02"}
                        for n in (a, b)]
    ob.yaz_kayit(proje, kayit)
    ob.surec_birlestir(proje, a, b)
    sorulan = {x["no"] for x in ob.eksikler(proje)["tamlik"]}
    assert f"{a}.amac" not in sorulan and f"{b}.amac" in sorulan
    ob.surec_karar(proje, b, "yok", "Firmada yapılmıyor")
    assert f"{b}.amac" not in {x["no"] for x in ob.eksikler(proje)["tamlik"]}


def test_formdaki_bilmiyorum_bizde_yok_cevabini_ezmez(proje):
    for durum in ("yok", "bilmiyor"):
        yol = doldur(ob.form_uret(proje, "baslangic"), durumlar={"S-008": {"yok": "Bizde yok",
                                                                         "bilmiyor": "Bilmiyorum"}[durum]})
        ob.form_oku(proje, yol)
    assert ob.oku_kayit(proje)["cevaplar"]["S-008"]["durum"] == "yok"


def test_gorev_alanina_yazilan_bilmiyorum_birim_adi_olmaz(proje):
    yol = doldur(ob.form_uret(proje, "baslangic"), {"alan.ik": "Bilmiyorum"})
    ob.form_oku(proje, yol)
    assert ob.oku_kayit(proje)["alan_birim"].get("ik", "") == ""


def test_gorev_alaninda_cevap_ve_bizde_yok_celiskisi_bildirilir(proje):
    yol = doldur(ob.form_uret(proje, "baslangic"), {"alan.ik": "Satış"}, {"alan.ik": "Bizde yok"})
    assert any("hem cevap" in h["neden"] for h in ob.form_oku(proje, yol)["hatali"])


def test_birim_adi_bos_tablo_kayitli_birimleri_silmez(proje):
    onayli_liste(proje)
    once = ob.oku_kayit(proje)
    yol = doldur(ob.form_uret(proje, "baslangic"), tablolar={"S-010": [["", "Genel Müdürlük", "Satış Müdürü"]]})
    ob.form_oku(proje, yol)
    sonra = ob.oku_kayit(proje)
    assert sonra["birimler"] == once["birimler"] and sonra["surec_listesi_onayi"] == once["surec_listesi_onayi"]


@pytest.mark.parametrize("ek", [["--karar", "SR-01=var", "--onayla"], ["--birim", "Satış"]])
def test_surecler_komutu_yok_sayilan_secenegi_reddeder(proje, ek, capsys):
    onayli_liste(proje)
    try:
        kod = ob.main(["surecler", "--proje", str(proje), *ek])
    except SystemExit as exc:
        kod = exc.code
    assert kod != 0


def test_sayfa_adi_kirpilinca_tirnakla_bitmez():
    assert not ob.fm._sayfa_adi("SR-01 Ar-Ge ve Tasarım Merkezi'nin Yönetimi", set()).endswith("'")
    assert not ob.fm._sayfa_adi("A" * 30 + "'nin", set()).endswith("'")


def test_profil_dizininde_olmayan_surecin_karti_taslakta_kalir(proje):
    no, _ = surec_formu_oku(proje)
    ob.isle(proje, uygula=True)
    p = profil(proje)
    p["surecler"] = [s for s in p["surecler"] if s["no"] != no]
    (proje / "00_HAFIZA" / "proje_profili.json").write_text(json.dumps(p, ensure_ascii=False), encoding="utf-8")
    klasor = proje / "00_HAFIZA" / "surecler"
    hazir, taslak = klasor / f"{no}.json", klasor / "taslak" / f"{no}.json"
    kart = json.loads((hazir if hazir.is_file() else taslak).read_text(encoding="utf-8"))
    kayit = ob.oku_kayit(proje)
    s = next(x for x in kayit["surecler"] if x["no"] == no)
    s["sahip_rol"] = ""
    s["cevaplar"].pop("sahip_rol", None)
    ob.yaz_kayit(proje, kayit)
    hazir.unlink(missing_ok=True)
    taslak.parent.mkdir(parents=True, exist_ok=True)
    taslak.write_text(json.dumps(kart, ensure_ascii=False), encoding="utf-8")
    ob.isle(proje, uygula=True)
    assert taslak.is_file() and not hazir.is_file()


# ---------------------------------------------------------------- kolay doldurma

def _metinler(ws) -> list[str]:
    return [str(h.value) for satir in ws.iter_rows(min_col=2) for h in satir if h.value is not None]


@pytest.mark.parametrize("asama", ["baslangic", "birim"])
def test_her_tabloda_sutunlari_dolu_ornek_satir_var(proje, asama):
    onayli_liste(proje)
    wb = load_workbook(ob.form_uret(proje, asama))
    tablo = 0
    for ws in wb.worksheets[1:-1]:
        for r in range(1, ws.max_row + 1):
            if str(ws.cell(r, 1).value).endswith("#h"):
                tablo += 1
                assert ws.cell(r + 1, 1).value.endswith("#ornek") and ws.cell(r + 1, 2).value.startswith("Örnek")
                assert all(ws.cell(r + 1, c).value for c in sutun_baslari(ws, ws.cell(r, 1).value[:-2]))
    assert tablo


def test_bos_formdaki_ornekler_cevap_sayilmaz(proje):
    yol = ob.form_uret(proje, "baslangic")
    sonuc = ob.form_oku(proje, yol)
    assert sonuc["yeni"] == [] and sonuc["hatali"] == []


def test_ornek_satirin_uzerine_yazilan_bildirilir(proje):
    yol = ob.form_uret(proje, "baslangic")
    wb = load_workbook(yol)
    ws, r = satir_bul(wb, "S-010#ornek")
    ws.cell(r, 4).value = "Kaynakhane"
    wb.save(yol)
    (hata,) = ob.form_oku(proje, yol)["hatali"]
    assert hata["satir"] == r and "örnek satırın üzerine" in hata["neden"]


def test_ornek_ile_ilk_satir_arasina_eklenen_satir_okunur(proje):
    yol = doldur(ob.form_uret(proje, "baslangic"), tablolar={"S-010": BIRIM_TABLOSU})
    wb = load_workbook(yol)
    ws, r = satir_bul(wb, "S-010#1")
    satir_ekle(ws, r)
    ws.cell(r, sutun_baslari(ws, "S-010")[0]).value = "Depo"
    wb.save(yol)
    assert ob.form_oku(proje, yol)["hatali"] == []
    assert "Depo" in [b["birim"] for b in ob.oku_kayit(proje)["birimler"]]


@pytest.mark.parametrize("asama", ["baslangic", "birim"])
def test_baslarken_nasil_doldurulacagini_ve_sayfalari_anlatir(proje, asama):
    onayli_liste(proje)
    wb = load_workbook(ob.form_uret(proje, asama))
    ws = wb["Başlarken"]
    metin = " ".join(_metinler(ws))
    for parca in ("Nasıl doldurulur?", "Doldurulmuş örnek", "Bilmiyorum", "Bizde yok", "unvan yazın", "PDF yapmayın"):
        assert parca in metin
    yerler = [h.hyperlink.location for satir in ws.iter_rows() for h in satir if h.hyperlink]
    assert yerler and {y.rsplit("!", 1)[0].strip("'").replace("''", "'") for y in yerler} <= set(wb.sheetnames)


def test_cevap_hucreleri_sari_ve_durum_listesi_iki_secenekli(proje):
    wb = load_workbook(ob.form_uret(proje, "baslangic"))
    ws, r = satir_bul(wb, "S-002")
    sari = ws.cell(r, 4).fill.fgColor.rgb
    ws2, r2 = satir_bul(wb, "S-010#1")
    assert sari == ws2.cell(r2, 4).fill.fgColor.rgb == "FF" + ob.fm._SARI
    (liste,) = [d for d in ws.data_validations.dataValidation if f"C{r}" in d.sqref]
    assert liste.formula1 == '"Bilmiyorum,Bizde yok"'


@pytest.mark.parametrize("deger", ["24", "Satış Uzmanı"])
def test_ornekteki_yazi_yanlis_yere_yazilirsa_bildirilir(proje, deger):
    yol = ob.form_uret(proje, "baslangic")
    wb = load_workbook(yol)
    ws, r = satir_bul(wb, "S-002")
    ws.cell(r, 2).value = deger                      # soru hucresinin uzerine
    wb.save(yol)
    (hata,) = ob.form_oku(proje, yol)["hatali"]
    assert hata["satir"] == r and "cevap yeri dışına" in hata["neden"]


def test_gorev_alaninda_soldan_secilen_bizde_yok_okunur(proje):
    yol = doldur(ob.form_uret(proje, "baslangic"), durumlar={"alan.bilgi_islem": "Bizde yok"},
                 tablolar={"S-010": BIRIM_TABLOSU})
    assert ob.form_oku(proje, yol)["hatali"] == []
    assert ob.oku_kayit(proje)["alan_birim"]["bilgi_islem"] == "Bizde yok"


def test_sozlukte_yalniz_formda_gecen_terim_var(proje):
    onayli_liste(proje)
    wb = load_workbook(ob.form_uret(proje, "birim"))
    sozluk = " ".join(_metinler(wb["Başlarken"]))
    formda = " ".join(m for ws in wb.worksheets[1:-1] for m in _metinler(ws)).casefold()
    assert ("Ramak kala" in sozluk) == ("ramak kala" in formda)
    assert "Süreç" in sozluk
