#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""4.1.0 motor duzeltmeleri: numarali liste, talimat basliklari, Excel tarih ve satir yuksekligi,
Bilgi sayfasi, secenek listeleri, kendi riskini kabul, 27701 sayfalari."""
from __future__ import annotations

import copy
import datetime
import importlib.util
import json

import pytest
from docx import Document
from openpyxl import load_workbook

import belge_dogrula
import hafiza
import kpi_takip
import render
import ys_risk
import ys_xlsx
from conftest import KOK, ORTAK_SCRIPTS
from excel_yardim import excel_gerekli, hesapla
from ys_docx import Kimlik, standart_belge
from ys_xlsx import ILK_VERI, YSKayit

ORNEK_SUREC = json.loads((ORTAK_SCRIPTS / "surec.ornek.json").read_text(encoding="utf-8"))
KURULUS = "KuzeyBulut A.Ş."


def _uretec(skill: str, ad: str):
    yol = KOK / "skills" / skill / "scripts" / f"{ad}.py"
    spec = importlib.util.spec_from_file_location(ad, yol)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


K27001 = _uretec("iso-27001-dokuman-seti", "kayitlar_27001")
K27701 = _uretec("iso-27701-dokuman-seti", "kayitlar_27701")


def _profil(*standartlar: str, **ek) -> dict:
    surumler = {"iso-27001": "2022", "iso-27701": "2025", "iso-42001": "2023", "iso-45001": "2018"}
    return {"firma": {"unvan": KURULUS},
            "standartlar": [{"kod": s, "surum": surumler[s]} for s in standartlar], **ek}


def _bilgi(profil: dict | None = None) -> dict:
    return {"kurulus": KURULUS, "tarih": "2026-12-05", "revizyon": "00", "hazirlayan": "Sorumlu",
            "onaylayan": "Genel Müdür", "surum": "2025", "rol": "her-ikisi", "sade": False,
            **({"profil": profil} if profil else {})}


def _basliklar(ws) -> list:
    return [c.value for c in ws[4]]


def _sutun(ws, baslik: str, satir: int = ILK_VERI):
    return ws.cell(satir, _basliklar(ws).index(baslik) + 1)


def _liste(ws, baslik: str) -> str:
    hucre = _sutun(ws, baslik)
    return next(d.formula1 for d in ws.data_validations.dataValidation if hucre.coordinate in d.sqref)


# ------------------------------------------------------------ 1. numarali liste
def _num_idleri(yol) -> list[tuple[str, int]]:
    """Numarali maddeler: (metin, numId)."""
    d = Document(str(yol))
    sonuc = []
    for p in d.paragraphs:
        if p.style.name == "List Number":
            numPr = p._p.pPr.numPr
            sonuc.append((p.text, numPr.numId.val if numPr is not None else None))
    return sonuc


def _bas(tmp_path, govde: str):
    kimlik = Kimlik(kurulus=KURULUS, ad="Deneme", kod="YS-BG-TL-01", tarih="2026-12-05")
    yol = tmp_path / "a.docx"
    standart_belge(kimlik, render._govde_cozumle(govde, {})).kaydet(str(yol))
    return yol


def test_her_numarali_liste_birden_baslar(tmp_path):
    yol = _bas(tmp_path, "## Bir\n\n1. a\n2. b\n\nAra paragraf.\n\n1. c\n\n## İki\n\n1. d\n\n2. e\n")
    idler = dict(_num_idleri(yol))
    assert idler["a"] == idler["b"] and idler["d"] == idler["e"]      # bos satir listeyi bolmez
    assert len({idler["a"], idler["c"], idler["d"]}) == 3
    numbering = Document(str(yol)).part.numbering_part.element
    for no in {idler["a"], idler["c"], idler["d"]}:
        assert numbering.num_having_numId(no).xpath("./w:lvlOverride/w:startOverride/@w:val") == ["1"]


def test_girintili_alt_madde_listeyi_yeniden_baslatmaz(tmp_path):
    idler = dict(_num_idleri(_bas(tmp_path, "## Bir\n\n1. a\n   - alt\n2. b\n\n- ayrı\n\n1. c\n")))
    assert idler["a"] == idler["b"] != idler["c"]


# ----------------------------------------------- 2-3. talimat basliklari
def _tl(baslik: str) -> tuple[dict, str]:
    soz = {"kimlik": {"kod": "YS-BG-TL-01", "ad": "Deneme Talimatı", "tarih": "2026-12-05",
                      "hazirlayan": "Sorumlu", "kontrol_eden": "Müdür", "onaylayan": "Genel Müdür"}}
    govde = (f"## Amaç\n\nx\n\n## {baslik}\n\nx\n\n## Adımlar\n\n### 1. Hazırlık\n\nx\n\n"
             "## Acil ve Hata Durumu\n\nx\n\n## İlgili Formlar\n\nx\n")
    return soz, govde


@pytest.mark.parametrize("isg", [True, False, None])
def test_on_kosullar_kaynakta_iki_bicimde_gecer(isg):
    for baslik in ("Ön Koşullar", "Ön Koşullar ve KKD"):
        assert belge_dogrula.dogrula_belge(*_tl(baslik), isg=isg) == []


@pytest.mark.parametrize("dil,kisa,uzun", [("tr", "Ön Koşullar", "Ön Koşullar ve KKD"),
                                          ("en", "Prerequisites", "Prerequisites and PPE")])
def test_on_kosullar_ciktida_kapsama_gore_yazilir(tmp_path, dil, kisa, uzun):
    for kaynak in (kisa, uzun):
        soz, govde = _tl("Ön Koşullar")
        if dil == "en":
            soz["kimlik"].update(ad="Test Work Instruction", hazirlayan="Officer", kontrol_eden="Manager",
                                 onaylayan="General Manager")
            govde = "".join(f"## {x}\n\nx\n\n" for x in ("Purpose", kaynak, "Steps", "Emergency and Failure",
                                                          "Related Forms"))
        else:
            govde = govde.replace("## Ön Koşullar", f"## {kaynak}")
        (tmp_path / "s.json").write_text(json.dumps(soz, ensure_ascii=False), encoding="utf-8")
        (tmp_path / "s.md").write_text(govde, encoding="utf-8")
        for isg, beklenen in ((True, uzun), (False, kisa), (None, kaynak)):
            _, ogeler = render.belge_oku(str(tmp_path / "s.json"), str(tmp_path / "s.md"), "KuzeyBulut", dil, isg=isg)
            assert [b for t, b in ogeler if t == "h1"][1] == f"2. {beklenen}"


def test_isg_kapsami_profilden_okunur():
    assert belge_dogrula.isg_kapsami(None) is None
    assert belge_dogrula.isg_kapsami(_profil("iso-27001")) is False
    assert belge_dogrula.isg_kapsami(_profil("iso-27001", "iso-45001")) is True


@pytest.mark.parametrize("dil,kod,beklenen", [
    ("tr", "YS-BG-TL-01", "Adım 1: Hazırlık"),
    ("en", "YS-BG-TL-01", "Step 1: Preparation"),
    ("tr", "YS-BG-PR-01", "1. Hazırlık"),
])
def test_talimat_adim_basligi(tmp_path, dil, kod, beklenen):
    ad = "Preparation" if dil == "en" else "Hazırlık"
    d = standart_belge(Kimlik(kurulus=KURULUS, ad="Deneme", kod=kod, dil=dil),
                       [("h1", "3. Adımlar"), ("h2", f"1. {ad}")])
    basliklar = [p.text for p in d.doc.paragraphs if p.style.name.startswith("Heading")]
    assert basliklar[-2:] == ["3. Adımlar", beklenen]


# ------------------------------------------------------------ 4. Excel tarihleri
def test_tarih_sutunlari_ve_formulleri_tarih_gorunur(tmp_path):
    k = YSKayit(KURULUS, "Deneme", "YS-FR-01", tarih="2026-12-05")
    k.bilgi_sayfasi()
    bas = ["Termin", "Sonraki Bakım", "Tespit Tarihi/Saati", "Geçen Saat", "Son Ölçüm Değeri", "Serbest"]
    k.sayfa("Kayıt", bas, [["", "", "", "", 46000, datetime.date(2026, 12, 5)]], bos_satir=2,
            formuller={"Sonraki Bakım": "=[Termin]{r}+30"})
    ws = load_workbook(k.kaydet(str(tmp_path / "a.xlsx")))["Kayıt"]
    for r in (ILK_VERI, ILK_VERI + 2):
        assert _sutun(ws, "Termin", r).number_format == "DD.MM.YYYY"
        assert _sutun(ws, "Sonraki Bakım", r).number_format == "DD.MM.YYYY"
        assert _sutun(ws, "Tespit Tarihi/Saati", r).number_format == "DD.MM.YYYY HH:MM"
    assert _sutun(ws, "Geçen Saat").number_format == _sutun(ws, "Son Ölçüm Değeri").number_format == "General"
    assert _sutun(ws, "Serbest").number_format == "DD.MM.YYYY"


def test_bilgi_yayin_tarihi_tarih_hucresi(tmp_path):
    k = YSKayit(KURULUS, "Deneme", "YS-FR-01", tarih="2026-12-05")
    k.bilgi_sayfasi()
    ws = load_workbook(k.kaydet(str(tmp_path / "a.xlsx")))["Bilgi"]
    h = next(ws.cell(r, 3) for r in range(6, 20) if ws.cell(r, 2).value == "Yayın / Revizyon Tarihi")
    assert h.value == datetime.datetime(2026, 12, 5) and h.number_format == "DD.MM.YYYY"


# ------------------------------------------------------------ 5. satir yuksekligi
def test_satir_yuksekligi_metni_gosterir_bos_satiri_kilitlemez(tmp_path):
    kapsam = "Bulut yazılım geliştirme, barındırma ve destek hizmetleri. " * 12
    k = YSKayit(KURULUS, "Deneme", "YS-FR-01", kapsam=kapsam)
    k.bilgi_sayfasi()
    k.sayfa("Kayıt", ["No", "Metin"], [["1", "uzun bir açıklama metni " * 10], ["2", "kısa"]],
            genislikler=[8, 20], bos_satir=3)
    k.degerleri_yaz("Kayıt", [["1"], ["2"], ["3", "sonradan yazılan uzun metin " * 8]])
    wb = load_workbook(k.kaydet(str(tmp_path / "a.xlsx")))
    ws = wb["Kayıt"]
    assert ws.row_dimensions[ILK_VERI].height >= 13 * 12
    assert ws.row_dimensions[ILK_VERI + 2].height >= 13 * 10
    assert ws.row_dimensions[ILK_VERI + 1].height is None and ws.row_dimensions[ILK_VERI + 3].height is None
    b = wb["Bilgi"]
    r = next(r for r in range(6, 25) if b.cell(r, 2).value == "Kapsam")
    assert 13 * 7 <= b.row_dimensions[r].height <= 409


def test_satir_yuksekligi_ust_siniri(tmp_path):
    k = YSKayit(KURULUS, "Deneme", "YS-FR-01")
    k.sayfa("Kayıt", ["Metin"], [["sözcük " * 900]], genislikler=[10])
    ws = load_workbook(k.kaydet(str(tmp_path / "a.xlsx")))["Kayıt"]
    assert ws.row_dimensions[ILK_VERI].height == 409


# ------------------------------------------------------------ 6. sayfa listesi
def test_bilgi_sayfa_listesi_butun_gorunur_sayfalari_gosterir(tmp_path):
    yol = K27701.envanter(_bilgi(), str(tmp_path / "a.xlsx"))
    wb = load_workbook(yol)
    b = wb["Bilgi"]
    bas = next(r for r in range(1, b.max_row + 1) if b.cell(r, 2).value == "Sayfalar")
    listede = [b.cell(r, 2) for r in range(bas + 1, b.max_row + 1) if b.cell(r, 2).value]
    gorunur = [w.title for w in wb.worksheets[1:] if w.sheet_state == "visible"]
    assert "Faaliyet Kartı" in gorunur
    assert [c.value for c in listede] == gorunur
    assert all(c.hyperlink.location == f"'{c.value}'!A1" for c in listede)


# ------------------------------------------------------------ 7. YS-FR-06 kimligi
def test_kpi_bilgi_sayfasinda_kapsam_ve_standart_yili(tmp_path):
    profil = _profil("iso-27001", "iso-27701", kapsam={"metin": "Bulut yazılım hizmetleri."})
    yol = str(tmp_path / "kpi.xlsx")
    surecler = [copy.deepcopy(ORNEK_SUREC)]
    kpi_takip.uret(profil, surecler, yol, 2026)
    wb = load_workbook(yol)
    wb["Ölçüm 2026"]["G5"] = 7
    wb.save(yol)
    kpi_takip.uret(profil, surecler, yol, 2026)
    wb = load_workbook(yol)
    b = wb["Bilgi"]
    assert b["B4"].value == "ISO/IEC 27001:2022, ISO/IEC 27701:2025"
    metinler = [c.value for row in b.iter_rows() for c in row]
    assert "Bulut yazılım hizmetleri." in metinler
    assert wb["Ölçüm 2026"]["G5"].value == 7


# ------------------------------------------------------------ 8. secenek listeleri
def test_secenekler_profilden_okunur(tmp_path):
    profil = _profil("iso-27001", secenekler={"siniflandirma": ["Genel", "Gizli"], "barindirma": ["Bulut", "Cihazda"]})
    wb = load_workbook(K27001.varlik_envanteri(_bilgi(profil), str(tmp_path / "v.xlsx")))
    ws = wb["Varlık Envanteri"]
    assert _liste(ws, "Sınıflandırma") == '"Genel,Gizli"' and _liste(ws, "Barındırma") == '"Bulut,Cihazda"'
    for i, modul in enumerate((K27001, K27701)):
        yol = modul.dokuman_listesi(_bilgi(profil), str(tmp_path / f"d{i}.xlsx"))
        assert _liste(load_workbook(yol)["İç Dokümanlar"], "Gizlilik") == '"Genel,Gizli"'
    ws = load_workbook(K27001.varlik_envanteri(_bilgi(), str(tmp_path / "y.xlsx")))["Varlık Envanteri"]
    assert _liste(ws, "Sınıflandırma") == '"Açık,İç Kullanım,Gizli,Çok Gizli"'


@pytest.mark.parametrize("skill,betik", [
    ("iso-20000-1-dokuman-seti", "kayitlar_20000"), ("iso-22301-dokuman-seti", "kayitlar_22301"),
    ("iso-42001-dokuman-seti", "kayitlar_42001")])
def test_dokuman_listesi_gizlilik_profilden(tmp_path, skill, betik):
    profil = _profil("iso-27001", secenekler={"siniflandirma": ["Genel", "Gizli"]})
    fn = _uretec(skill, betik).URETICILER["dokuman"][0]
    wb = load_workbook(fn(_bilgi(profil), str(tmp_path / "d.xlsx")))
    ws = next(w for w in wb.worksheets[1:] if "Gizlilik" in _basliklar(w))
    assert _liste(ws, "Gizlilik") == '"Genel,Gizli"'


def test_profil_secenek_ve_rol_dogrulamasi():
    taban = json.loads((ORTAK_SCRIPTS / "proje_profili.ornek.json").read_text(encoding="utf-8"))
    iyi = {**taban, "secenekler": {"siniflandirma": ["Genel"], "barindirma": ["Bulut"]},
           "risk_kabul_ust_yonetim_rolleri": ["Genel Müdür"]}
    assert hafiza.profil_dogrula(iyi) == []
    for kotu in ({"secenekler": {"siniflandirma": ["A, B"]}}, {"secenekler": {"barindirma": []}},
                 {"secenekler": {"renk": ["A"]}}, {"secenekler": []},
                 {"risk_kabul_ust_yonetim_rolleri": "Genel Müdür"}, {"risk_kabul_ust_yonetim_rolleri": ['a"b']}):
        assert hafiza.profil_dogrula({**taban, **kotu}), kotu


# ------------------------------------------------------------ 9. kendi riskini kabul
def test_ust_yonetim_rolu_kendi_riskini_tek_basina_kabul_edemez(tmp_path):
    profil = _profil("iso-27001", risk_kabul_ust_yonetim_rolleri=["BGYS Temsilcisi", "Direktör"])
    ws = load_workbook(K27701.risk(_bilgi(profil), str(tmp_path / "r.xlsx")))["Risk Envanteri"]
    f = _sutun(ws, "Kabul Makamı").value
    sahip = _sutun(ws, "Risk Sahibi").coordinate
    assert f'{sahip}="BGYS Temsilcisi"' in f and f'{sahip}="Direktör"' in f
    assert f'"{ys_risk.MAKAM[1]}","{ys_risk.MAKAM[0]}"' in f
    ws = load_workbook(K27701.risk(_bilgi(), str(tmp_path / "s.xlsx")))["Risk Envanteri"]
    assert _sutun(ws, "Risk Sahibi").coordinate + '="' not in _sutun(ws, "Kabul Makamı").value


@excel_gerekli
def test_kabul_makami_excelde(tmp_path):
    profil = _profil("iso-27001", risk_kabul_ust_yonetim_rolleri=["Direktör"])
    yol = K27701.risk(_bilgi(profil), str(tmp_path / "r.xlsx"))
    dusuk = {"Olasılık": 1, "Kuruluşa Etki": 1, "Kişiye Etki": 1}
    s = hesapla(yol, "Risk Envanteri", [{**dusuk, "Risk Sahibi": "Direktör"}, {**dusuk, "Risk Sahibi": "Sorumlu"}])
    assert [x["Kabul Makamı"] for x in s] == list(reversed(ys_risk.MAKAM))


def test_ust_yonetim_rolu_ingilizce_uretimi_durdurmaz():
    k = YSKayit(KURULUS, "Risk Envanteri", "YS-BG-FR-03", dil="en",
                ust_yonetim_rolleri=["Operations Lead"])
    ys_risk.risk_sayfasi(k, "Risk Envanteri", {"Kuruluşa Etki": ys_risk.ETKI_KURULUS})
    ws, idx = k.sayfa_al("Risk Envanteri")
    assert '="Operations Lead"' in ws.cell(ILK_VERI, idx["Kabul Makamı"]).value
    assert "Operations Lead" not in k.c.eksik


# ------------------------------------------------------------ 10-11. 27701
def test_envanter_etki_degerlendirmesi_sutunu_eski_basligi_okur(tmp_path):
    yol = K27701.envanter(_bilgi(), str(tmp_path / "e.xlsx"), [{"İF No": "İF-01", "DPIA Gerekli mi": "Evet"}])
    ws = load_workbook(yol)["İşleme Envanteri"]
    assert "DPIA Gerekli mi" not in _basliklar(ws)
    assert _sutun(ws, "Etki Değerlendirmesi Gerekli mi").value == "Evet"


@pytest.mark.parametrize("standartlar,var", [(("iso-27701",), False), (("iso-27701", "iso-42001"), True)])
def test_dpia_notlari_yz_formuna_yalniz_42001_varsa_atif_yapar(tmp_path, standartlar, var):
    wb = load_workbook(K27701.dpia(_bilgi(_profil(*standartlar)), str(tmp_path / "d.xlsx")))
    metin = " ".join([str(c.value) for c in (x for row in wb["Bilgi"].iter_rows() for x in row)]
                     + [c.comment.text for c in wb["Değerlendirme"][4] if c.comment])
    assert ("YZ etki" in metin or "ED-YZ" in metin) is var


def test_ifsa_kayitlari_sayfasi(tmp_path):
    wb = load_workbook(K27701.aktarim(_bilgi(), str(tmp_path / "a.xlsx")))
    assert _basliklar(wb["İfşa Kayıtları"])[:4] == ["Tarih", "İF No", "Alıcı (unvan)", "Alıcı Türü"]


@pytest.mark.parametrize("standartlar,var", [(("iso-27701",), False), (("iso-27001", "iso-27701"), True)])
def test_guvenlik_olaylari_sayfasi(tmp_path, standartlar, var):
    wb = load_workbook(K27701.ihlal(_bilgi(_profil(*standartlar)), str(tmp_path / "i.xlsx")))
    assert ("Güvenlik Olayları" in wb.sheetnames) is var
    if var:
        assert wb.sheetnames.index("Güvenlik Olayları") < wb.sheetnames.index("İhlal Kayıtları")
        assert _sutun(wb["Güvenlik Olayları"], "Bildirim Tarihi/Saati").number_format == "DD.MM.YYYY HH:MM"


# ------------------------------------------------------------ 12. yazim
def test_maddeler_yazimi():
    assert "Erişim kontrolu" not in (ORTAK_SCRIPTS / "maddeler.json").read_text(encoding="utf-8")
