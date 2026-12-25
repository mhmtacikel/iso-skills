"""Kurgusal firma pilotunda bulunan hatalarin testleri: entegre, mikro, surec temelli set."""
from __future__ import annotations

import json
import re

import pytest
from openpyxl import load_workbook

import hafiza
import tutarlilik_tarama as tt
from conftest import KOK
from excel_yardim import excel_gerekli, hesapla
from test_kayitlar import _betik_yolu, _calistir
from ys_xlsx import BASLIK_SATIRI, ILK_VERI


def _satirlar(yol, sayfa):
    tum = list(load_workbook(yol)[sayfa].iter_rows(values_only=True))
    basliklar = tum[BASLIK_SATIRI - 1]
    return [dict(zip(basliklar, x)) for x in tum[ILK_VERI - 1:] if x[0]]


def _docx_yaz_basit(yol, metin="Metin."):
    from docx import Document
    yol.parent.mkdir(parents=True, exist_ok=True)
    d = Document()
    d.add_paragraph(metin)
    d.save(str(yol))


@pytest.fixture
def proje(tmp_path):
    """Mikro kurulus, iki standart, bir surec; plan ozel dokuman kodlari tasir."""
    p = json.loads((KOK / "_ortak/scripts/proje_profili.ornek.json").read_text(encoding="utf-8"))
    s = json.loads((KOK / "_ortak/scripts/surec.ornek.json").read_text(encoding="utf-8"))
    p["firma"]["calisan_sayisi"] = 8
    p["kurumsal_kimlik"] = {"logo": None, "logo_yok_onayi": True, "sablon": None, "sablon_modu": "karma"}
    p["standartlar"] = [{"kod": "iso-9001", "surum": "2026", "durum": "planlandi"},
                        {"kod": "iso-27001", "surum": "2022", "durum": "planlandi"}]
    p["surecler"] = [{k: s[k] for k in ("no", "ad", "tur", "sahip_rol", "kart")}]
    p["roller"].append({"unvan": s["sahip_rol"], "sorumluluk": "Destek."})
    p["dokumanlar"] = [{"kod": "YS-BG-PR-05", "ad": "Erişim Yönetimi", "tur": "prosedur", "rev": "00", "durum": "planlandi",
                        "maddeler": ["iso-27001:A.5.15"]},
                       {"kod": "YS-KY-LS-08", "ad": "Altyapı Kaydı", "tur": "liste", "rev": "00", "durum": "planlandi"}]
    p["madde_kaydi"] = [{"madde": "iso-27001:A.5.18", "kanit": "Erişim kaydı", "kanit_tarihi": "2026-11-02"}]
    (tmp_path / "00_HAFIZA/surecler").mkdir(parents=True)
    (tmp_path / "00_HAFIZA/surecler/SR-06.json").write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")
    yol = tmp_path / "00_HAFIZA/proje_profili.json"
    yol.write_text(json.dumps(p, ensure_ascii=False), encoding="utf-8")
    return yol


def _uret(proje, skill, betik, hangi):
    cikti = proje.parent.parent / "out"
    r = _calistir(_betik_yolu(skill, betik), "--profil", str(proje), "--cikti", str(cikti), "--hangi", hangi)
    assert r.returncode == 0, r.stderr
    return cikti


def test_uygulanabilirlik_bildirgesi_projenin_dokumanlarini_yazar(proje):
    cikti = _uret(proje, "iso-27001-dokuman-seti", "kayitlar_27001.py", "soa")
    satir = {x["Kontrol No"]: x for x in _satirlar(next(cikti.glob("YS-BG-LS-02*")), "SoA")}
    assert satir["A.5.15"]["Uygulayan Doküman"] == "YS-BG-PR-05 Erişim Yönetimi"
    assert "YS-SK-06" in satir["A.5.18"]["Uygulayan Doküman"]
    assert satir["A.5.18"]["Sorumlu"] == "Müşteri Destek Sorumlusu"
    assert satir["A.5.18"]["Uygulama Durumu"] == "Uygulanıyor" and satir["A.5.15"]["Uygulama Durumu"] == "Planlandı"
    assert not satir["A.7.1"]["Uygulayan Doküman"] and satir["A.7.1"]["Uygulama Durumu"] == "Uygulanmıyor"


@pytest.mark.parametrize("skill, betik, std, surum, no", [
    ("iso-27701-dokuman-seti", "kayitlar_27701.py", "iso-27701", "2025", "A.1.2.2"),
    ("iso-42001-dokuman-seti", "kayitlar_42001.py", "iso-42001", "2023", "A.2.2")])
def test_diger_bildirgeler_de_projeden_beslenir(proje, skill, betik, std, surum, no):
    p = json.loads(proje.read_text(encoding="utf-8"))
    p["standartlar"].append({"kod": std, "surum": surum, "durum": "planlandi"})
    p["dokumanlar"].append({"kod": "YS-PL-01", "ad": "Ortak Politika", "tur": "politika", "rev": "00",
                            "durum": "planlandi", "maddeler": [f"{std}:{no}"]})
    proje.write_text(json.dumps(p, ensure_ascii=False), encoding="utf-8")
    cikti = _uret(proje, skill, betik, "soa")
    satir = {x["Kontrol No"]: x for x in _satirlar(next(cikti.glob("*Uygulanabilirlik*")), "SoA")}
    assert "YS-PL-01 Ortak Politika" in satir[no]["Uygulayan Doküman"]


def test_planda_olan_kayit_mikro_kurulusta_da_uretilir(proje):
    cikti = _uret(proje, "iso-9001-dokuman-seti", "kayitlar_9001.py", "altyapi,bilgi")
    assert [x.name[:11] for x in cikti.glob("*.xlsx")] == ["YS-KY-LS-08"]


def test_ortak_kayit_butun_standartlari_yazar(proje):
    cikti = _uret(proje, "iso-9001-dokuman-seti", "kayitlar_9001.py", "dof,uygunsuz")
    bilgi = {x.name[:8]: load_workbook(x)["Bilgi"] for x in cikti.glob("*.xlsx")}
    assert "9001" in bilgi["YS-FR-04"]["B4"].value and "27001" in bilgi["YS-FR-04"]["B4"].value
    assert "27001" not in bilgi["YS-KY-LS"]["B4"].value


def test_kodlu_matris_denetim_klasorunde_durabilir(tmp_path):
    for ad in ("YS-LS-03 Madde Karşılama Matrisi.docx", "YS-LS-03 EN Clause Coverage Matrix.docx"):
        _docx_yaz_basit(tmp_path / "07_Denetim_Hazirlik" / ad)
    assert "7 Yol gosterici kodlu (K2)" not in tt.tara(str(tmp_path), {})["bloker"]


def test_tanim_ve_atif_bolumleri_jenerik_sayilmaz(tmp_path):
    from ys_docx import Kimlik, standart_belge
    k = Kimlik(kurulus="X A.Ş.", ad="Deneme", kod="YS-PR-01", tarih="2026-12-24")
    standart_belge(k, [("h1", "Amaç"), ("p", "Metin."), ("h1", "Tanımlar"), ("p", "Metin."),
                       ("h1", "İlgili Dokümanlar"), ("p", "Metin.")]).kaydet(str(tmp_path / k.dosya_adi()))
    uyari = tt.tara(str(tmp_path), {"terimler": ["AWS Frankfurt"]})["uyari"]["17 Jenerik bolum"]
    assert len(uyari) == 1 and "Amaç" in uyari[0]


def test_kpi_kisaltmasi_uyari_degildir(tmp_path):
    _docx_yaz_basit(tmp_path / "YS-PR-01 Deneme.docx", "Sonuç KPI dosyasına yazılır.")
    assert "10 Kalan Ingilizce kisaltma (K3)" not in tt.tara(str(tmp_path), {})["uyari"]


def test_dosya_adlari_turkce_harfli():
    hatali = []
    for yol in KOK.glob("skills/*/scripts/kayitlar_*.py"):
        for ad in re.findall(r'"(YS-[^"]+)\.xlsx"', yol.read_text(encoding="utf-8")):
            if re.search(r"\b(Egitim|DOF|Dokuman|Kayit|Degisiklik|Plani|Surum|Kontrolu|Katalogu|Tedarikci|Is|Yillik|Programi|Isleme|Varlik|Ic|Kisisel|Imha|Ilgili|Ucuncu)\b", ad):
                hatali.append(ad)
    assert hatali == []


def test_beklenen_kanitlarda_cevrilmemis_kisaltma_yok():
    veri = json.loads((KOK / "_ortak/scripts/maddeler.json").read_text(encoding="utf-8"))
    kanitlar = [m["kanit"] for s in veri.values() for ms in s["surumler"].values() for m in ms]
    assert [k for k in kanitlar if re.search(r"\b(MFA|SLA|RTO|RPO|CCTV|DLP|SIEM)\b", k)] == []


def _render(tmp_path, alt="02_Prosedurler"):
    """Fikstur kaynagini alt klasorlu bir projede basar; (belge, cikti klasoru) doner."""
    import shutil

    import render
    from docx import Document
    p = json.loads((KOK / "_ortak/scripts/proje_profili.ornek.json").read_text(encoding="utf-8"))
    p["kurumsal_kimlik"] = {"logo": None, "logo_yok_onayi": True, "sablon": None, "sablon_modu": "karma"}
    p["dokumanlar"].append({"kod": "YS-FR-04", "ad": "Uygunsuzluk Takibi", "tur": "form", "rev": "00", "durum": "planlandi"})
    (tmp_path / "00_HAFIZA").mkdir()
    yol = tmp_path / "00_HAFIZA/proje_profili.json"
    yol.write_text(json.dumps(p, ensure_ascii=False), encoding="utf-8")
    kaynak = tmp_path / "_kaynak" / alt
    kaynak.mkdir(parents=True)
    for u in ("json", "md"):
        shutil.copy(KOK / f"tests/fikstur/kaynak/YS-BG-PR-03.{u}", kaynak)
    s = json.loads((kaynak / "YS-BG-PR-03.json").read_text(encoding="utf-8"))
    s["kimlik"]["standart_maddeleri"] = ["ISO/IEC 27001:2022 — 6.1.2", "ISO/IEC 27001:2022 — 8.2"]
    s["olcutler"][0]["deger"] = "<= 30"
    s["ilgili_dokumanlar"] = ["YS-FR-04", "YS-BG-LS-02"]
    (kaynak / "YS-BG-PR-03.json").write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")
    md = kaynak / "YS-BG-PR-03.md"
    metin = md.read_text(encoding="utf-8")
    for ad in ("olcutler", "ilgili_dokumanlar"):
        if f"{{{{tablo:{ad}}}}}" not in metin:
            metin = metin.rstrip() + f"\n\n{{{{tablo:{ad}}}}}\n"
    md.write_text(metin, encoding="utf-8")
    cikti = tmp_path / "Set"
    (cikti / "04_Formlar").mkdir(parents=True)
    (cikti / "04_Formlar/YS-FR-04 Uygunsuzluk Takibi.xlsx").write_bytes(b"x")
    assert render.main([str(tmp_path / "_kaynak"), "--cikti", str(cikti), "--profil", str(yol)]) == 0
    return Document(str(next((cikti / alt).glob("YS-BG-PR-03*.docx"))))


def test_ilgili_dokuman_adiyla_ve_kopruyle_yazilir(tmp_path):
    from urllib.parse import unquote
    d = _render(tmp_path)
    hedefler = [unquote(r.target_ref).replace("\\", "/") for r in d.part.rels.values() if r.is_external]
    assert "../04_Formlar/YS-FR-04 Uygunsuzluk Takibi.xlsx" in hedefler
    metin = "".join(t.text or "" for t in d.element.body.iter() if t.tag.endswith("}t"))
    assert "YS-FR-04 Uygunsuzluk Takibi" in metin and "YS-BG-LS-02" in metin


def test_kapak_standart_adini_bir_kez_yazar_ve_olcut_isareti_okunur(tmp_path):
    d = _render(tmp_path)
    hucreler = [c.text for t in d.tables for r in t.rows for c in r.cells]
    assert "ISO/IEC 27001:2022 — 6.1.2, 8.2" in hucreler
    assert "≤ 30" in hucreler and "<= 30" not in hucreler


def test_kisa_belgede_revizyon_tablosundan_sonra_bos_sayfa_yok(tmp_path):
    from docx.oxml.ns import qn
    d = _render(tmp_path)
    sonlar = [b for b in d.element.body.iter(qn("w:br")) if b.get(qn("w:type")) == "page"]
    assert len(sonlar) == 1          # yalniz kapaktan sonra


def test_ingilizce_unvan_kisi_adi_sayilmaz():
    unvanlar = ("Managing Director", "Management Systems Lead", "Operations Lead", "Chief Information Security Officer",
                "Internal Auditor", "Quality Manager", "Process Owner", "IT Administrator", "Software Engineer",
                "Team Leader", "Data Protection Officer", "Board Member", "HR Specialist", "Vice President")
    assert [u for u in unvanlar if hafiza._kisi_adi_mi(u)] == []
    assert all(hafiza._kisi_adi_mi(a) for a in ("John Smith", "Mary Ann Lee", "Ahmet Yılmaz"))


@pytest.mark.parametrize("hangi,baslik,secenek", [("saklama", "Periyodik İmha Dönemi", "Aylık"), ("envanter", "Durum", "Pilot")])
def test_27701_aylik_imha_ve_pilot_faaliyet_secilebilir(tmp_path, hangi, baslik, secenek):
    from test_risk import KV, _uret
    ws = next(w for w in load_workbook(_uret(tmp_path, *KV, hangi)) if any(c.value == baslik for c in w[BASLIK_SATIRI]))
    harf = next(c.column_letter for c in ws[BASLIK_SATIRI] if c.value == baslik)
    liste = next(d.formula1 for d in ws.data_validations.dataValidation if str(d.sqref).startswith(f"{harf}{ILK_VERI}"))
    assert secenek in liste.strip('"').split(",")


@excel_gerekli
def test_42001_kosullu_karar_kosulsuz_kalmaz(tmp_path):
    """Sistem kosulla kullanilacaksa kapsam, bitis tarihi ve durdurma kosulu yazilir."""
    from test_risk import YZ, _uret
    kosul, sonuc = "Koşul, Bitiş Tarihi ve Durdurma", "Önlem tamamlanınca kullanılabilir"
    s = hesapla(_uret(tmp_path, *YZ, "etki"), "Değerlendirme", [
        {"ED No": "ED-YZ-01", "Sonuç": sonuc}, {"ED No": "ED-YZ-02", "Sonuç": sonuc, kosul: "Üç kurum; 31.03.2027"},
        {"ED No": "ED-YZ-03", "Sonuç": "Kullanılabilir"}])
    assert ["Koşul, bitiş tarihi" in x["Uyarı"] for x in s] == [True, False, False]


def test_45001_egitim_yonetmeligi_guncel(proje):
    """RG 2.4.2026/33212 yeni yonetmeliktir; saglik konusunu hekim, guvenlik konusunu uzman verir."""
    cikti = _uret(proje, "iso-45001-dokuman-seti", "kayitlar_45001.py", "egitim")
    wb = load_workbook(next(cikti.glob("*.xlsx")))
    plan = [r for r in wb["Eğitim Planı"].iter_rows(min_row=5, values_only=True) if r[0]]
    egitici = {r[1]: r[6] for r in plan}
    assert next(v for k, v in egitici.items() if "sağlık" in k).startswith("İşyeri hekimi")
    assert next(v for k, v in egitici.items() if "teknik" in k) == "İş güvenliği uzmanı"
    assert any(r[3] == "İşe başlama" and r[5] == 2 for r in plan)
    for y in [*(KOK / "skills" / "iso-45001-dokuman-seti").rglob("*.md"), *(KOK / "skills/iso-45001-dokuman-seti").rglob("kayitlar_45001.py")]:
        assert "2 Nisan 2026 değişikli" not in y.read_text(encoding="utf-8"), y
