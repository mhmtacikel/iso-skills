"""docx_duzelt.py Word duzenleme motoru testleri."""
from __future__ import annotations

import hashlib
import io
import os
import re
import zipfile
from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from lxml import etree

import docx_duzelt as dd
from conftest import png


def _kaydet(doc: Document, yol: Path) -> Path:
    doc.save(str(yol))
    return yol


def _sha256(yol: Path) -> str:
    return hashlib.sha256(yol.read_bytes()).hexdigest()


def _unwrap(el) -> None:
    ust = el.getparent()
    if ust is None:
        return
    konum = ust.index(el)
    for cocuk in list(el):
        el.remove(cocuk)
        ust.insert(konum, cocuk)
        konum += 1
    ust.remove(el)


def _kabul_et(doc: Document) -> list[tuple[str, str | tuple[str, ...]]]:
    """Izli kopyada Word'un 'Tumunu kabul et' davranisini uygular."""
    govde = doc.element.body
    for tbl in list(govde.findall(qn("w:tbl"))):
        for tr in list(tbl.findall(qn("w:tr"))):
            trpr = tr.find(qn("w:trPr"))
            if trpr is not None and trpr.find(qn("w:del")) is not None:
                tbl.remove(tr)
                continue
            if trpr is not None:
                for ins in list(trpr.findall(qn("w:ins"))):
                    trpr.remove(ins)
        if not tbl.findall(qn("w:tr")):
            govde.remove(tbl)

    for p in list(govde.iter(qn("w:p"))):
        ppr = p.find(qn("w:pPr"))
        p_rpr = ppr.find(qn("w:rPr")) if ppr is not None else None
        isaret_sil = p_rpr is not None and p_rpr.find(qn("w:del")) is not None
        if p_rpr is not None:
            for tag in (qn("w:ins"), qn("w:del")):
                for el in list(p_rpr.findall(tag)):
                    p_rpr.remove(el)
        for del_el in list(p.findall(qn("w:del"))):
            p.remove(del_el)
        for ins_el in list(p.findall(qn("w:ins"))):
            _unwrap(ins_el)
        if isaret_sil:
            ust = p.getparent()
            if ust is not None and not (ust.tag == qn("w:tc") and len(ust.findall(qn("w:p"))) <= 1):
                ust.remove(p)

    return [(b.tur, b.metin) for b in dd.birimler(doc)]


def _reddet(doc: Document) -> list[tuple[str, str | tuple[str, ...]]]:
    """Izli kopyada Word'un 'Tumunu reddet' davranisini uygular."""
    govde = doc.element.body
    for tbl in list(govde.findall(qn("w:tbl"))):
        for tr in list(tbl.findall(qn("w:tr"))):
            trpr = tr.find(qn("w:trPr"))
            if trpr is not None and trpr.find(qn("w:ins")) is not None:
                tbl.remove(tr)
                continue
            if trpr is not None:
                for del_el in list(trpr.findall(qn("w:del"))):
                    trpr.remove(del_el)
        if not tbl.findall(qn("w:tr")):
            govde.remove(tbl)

    for p in list(govde.iter(qn("w:p"))):
        ppr = p.find(qn("w:pPr"))
        p_rpr = ppr.find(qn("w:rPr")) if ppr is not None else None
        isaret_ekle = p_rpr is not None and p_rpr.find(qn("w:ins")) is not None
        if p_rpr is not None:
            for tag in (qn("w:ins"), qn("w:del")):
                for el in list(p_rpr.findall(tag)):
                    p_rpr.remove(el)
        for ins_el in list(p.findall(qn("w:ins"))):
            p.remove(ins_el)
        for del_el in list(p.findall(qn("w:del"))):
            for dt in list(del_el.iter(qn("w:delText"))):
                t = OxmlElement("w:t")
                t.text = dt.text
                if dt.get(dd.XML_SPACE):
                    t.set(dd.XML_SPACE, dt.get(dd.XML_SPACE))
                dt.getparent().replace(dt, t)
            _unwrap(del_el)
        if isaret_ekle:
            ust = p.getparent()
            if ust is not None:
                ust.remove(p)

    return [(b.tur, b.metin) for b in dd.birimler(doc)]


def _zip_parca_ekle(yol: Path, parca_adi: str, icerik: str) -> None:
    buf = io.BytesIO()
    with zipfile.ZipFile(yol, "r") as zin, zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            if item.filename != parca_adi:
                zout.writestr(item, zin.read(item.filename))
        zout.writestr(parca_adi, icerik.encode("utf-8"))
    yol.write_bytes(buf.getvalue())


def _yer_imi_ekle(p_el, kimlik: str, ad: str) -> None:
    bas = OxmlElement("w:bookmarkStart")
    bas.set(qn("w:id"), kimlik)
    bas.set(qn("w:name"), ad)
    son = OxmlElement("w:bookmarkEnd")
    son.set(qn("w:id"), kimlik)
    konum = 1 if len(p_el) > 0 and p_el[0].tag == qn("w:pPr") else 0
    p_el.insert(konum, bas)
    p_el.append(son)


def test_parcali_paragraf_bulunur(tmp_path: Path):
    doc = Document()
    doc.add_heading("1. Amaç", level=1)
    p = doc.add_paragraph()
    parcalar = ["Kuzey", "Bulut", "’un\u00a0", "tedarik", "\u00adçi ", "kuralı."]
    for i, parca in enumerate(parcalar):
        if i == 2:
            pe = OxmlElement("w:proofErr")
            pe.set(qn("w:type"), "spellStart")
            p._p.append(pe)
        p.add_run(parca)
        if i == 3:
            pe = OxmlElement("w:proofErr")
            pe.set(qn("w:type"), "spellEnd")
            p._p.append(pe)
    kaynak = _kaydet(doc, tmp_path / "parcali.docx")
    izli = tmp_path / "izli.docx"
    temiz = tmp_path / "temiz.docx"

    hatalar = dd.uygula(
        str(kaynak),
        [{
            "no": 1,
            "islem": "degistir",
            "eski": "KuzeyBulut'un  tedarikçi kuralı.",
            "yeni": "KuzeyBulut tedarikçi değerlendirme kuralı.",
        }],
        str(izli),
        str(temiz),
    )

    assert hatalar == []
    temiz_doc = Document(str(temiz))
    assert temiz_doc.paragraphs[1].text == "KuzeyBulut tedarikçi değerlendirme kuralı."


def test_izli_ve_temiz_metin(tmp_path: Path):
    doc = Document()
    doc.add_heading("1. Kapsam", level=1)
    doc.add_paragraph("KuzeyBulut yılda bir kez gözden geçirir.")
    kaynak = _kaydet(doc, tmp_path / "kaynak.docx")
    izli = tmp_path / "izli.docx"
    temiz = tmp_path / "temiz.docx"

    hatalar = dd.uygula(
        str(kaynak),
        [{
            "no": 1,
            "islem": "degistir",
            "eski": "KuzeyBulut yılda bir kez gözden geçirir.",
            "yeni": "KuzeyBulut altı ayda bir kez gözden geçirir.",
        }],
        str(izli),
        str(temiz),
        yazar="Kalite Birimi",
    )

    assert hatalar == []

    izli_doc = Document(str(izli))
    p_el = izli_doc.paragraphs[1]._p
    deller = p_el.findall(qn("w:del"))
    insler = p_el.findall(qn("w:ins"))
    assert len(deller) == 1 and len(insler) == 1
    assert deller[0].get(qn("w:author")) == "Kalite Birimi"
    assert insler[0].get(qn("w:author")) == "Kalite Birimi"
    assert re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$", insler[0].get(qn("w:date")) or "")
    assert deller[0].get(qn("w:id")) != insler[0].get(qn("w:id"))

    del_metin = "".join(t.text or "" for t in deller[0].iter(qn("w:delText")))
    ins_metin = "".join(t.text or "" for t in insler[0].iter(qn("w:t")))
    assert del_metin == "KuzeyBulut yılda bir kez gözden geçirir."
    assert ins_metin == "KuzeyBulut altı ayda bir kez gözden geçirir."
    assert len(insler[0].findall(qn("w:r"))) == 1
    assert list(deller[0].iter(qn("w:t"))) == []

    temiz_doc = Document(str(temiz))
    assert temiz_doc.paragraphs[1].text == "KuzeyBulut altı ayda bir kez gözden geçirir."
    assert not list(temiz_doc.element.body.iter(qn("w:ins")))
    assert not list(temiz_doc.element.body.iter(qn("w:del")))


def test_ekle_ve_sil(tmp_path: Path):
    doc = Document()
    doc.add_heading("1. İlkeler", level=1)
    doc.add_paragraph("KuzeyBulut kayıtları beş yıl saklar.")
    doc.add_paragraph("Eski kural artık geçerli değildir.")
    kaynak = _kaydet(doc, tmp_path / "kaynak.docx")
    izli = tmp_path / "izli.docx"
    temiz = tmp_path / "temiz.docx"

    hatalar = dd.uygula(
        str(kaynak),
        [
            {
                "no": 1,
                "islem": "ekle",
                "eski": "KuzeyBulut kayıtları beş yıl saklar.",
                "yeni": "Yedekler aylık olarak doğrulanır.",
            },
            {
                "no": 2,
                "islem": "sil",
                "eski": "Eski kural artık geçerli değildir.",
            },
        ],
        str(izli),
        str(temiz),
    )

    assert hatalar == []

    temiz_doc = Document(str(temiz))
    assert [p.text for p in temiz_doc.paragraphs] == [
        "1. İlkeler",
        "KuzeyBulut kayıtları beş yıl saklar.",
        "Yedekler aylık olarak doğrulanır.",
    ]

    izli_doc = Document(str(izli))
    eklenen_p = izli_doc.paragraphs[2]._p
    silinen_p = izli_doc.paragraphs[3]._p
    assert eklenen_p.find(qn("w:pPr")).find(qn("w:rPr")).find(qn("w:ins")) is not None
    assert eklenen_p.find(qn("w:ins")) is not None
    assert silinen_p.find(qn("w:pPr")).find(qn("w:rPr")).find(qn("w:del")) is not None
    assert silinen_p.find(qn("w:del")) is not None


def test_tablo_satiri_degisir_eklenir_silinir(tmp_path: Path):
    doc = Document()
    doc.add_heading("2. Sorumluluklar", level=1)
    tbl = doc.add_table(rows=3, cols=2)
    veriler = [
        ("Rol", "Görev"),
        ("Kalite Sorumlusu", "Denetimi yılda bir planlar."),
        ("Eski Komite", "Kaldırılacak satır."),
    ]
    for r_i, (c0, c1) in enumerate(veriler):
        tbl.cell(r_i, 0).text = c0
        tbl.cell(r_i, 1).text = c1
    kaynak = _kaydet(doc, tmp_path / "tablo.docx")
    izli = tmp_path / "izli.docx"
    temiz = tmp_path / "temiz.docx"

    hatalar = dd.uygula(
        str(kaynak),
        [
            {
                "no": 1,
                "islem": "degistir",
                "eski": ["Kalite Sorumlusu", "Denetimi yılda bir planlar."],
                "yeni": ["Kalite Sorumlusu", "Denetimi altı ayda bir planlar."],
            },
            {
                "no": 2,
                "islem": "ekle",
                "eski": ["Kalite Sorumlusu", "Denetimi yılda bir planlar."],
                "yeni": ["Bilgi Güvenliği Sorumlusu", "Riskleri izler."],
            },
            {
                "no": 3,
                "islem": "sil",
                "eski": ["Eski Komite", "Kaldırılacak satır."],
            },
        ],
        str(izli),
        str(temiz),
    )

    assert hatalar == []

    temiz_doc = Document(str(temiz))
    temiz_satirlar = [tuple(c.text for c in r.cells) for r in temiz_doc.tables[0].rows]
    assert temiz_satirlar == [
        ("Rol", "Görev"),
        ("Kalite Sorumlusu", "Denetimi altı ayda bir planlar."),
        ("Bilgi Güvenliği Sorumlusu", "Riskleri izler."),
    ]

    izli_doc = Document(str(izli))
    izli_tbl = izli_doc.tables[0]
    assert len(izli_tbl.rows) == 4

    # Satir 1 degisti: yalniz 2. hucre izlenir, 1. hucre dokunulmaz.
    degisen_tr = izli_tbl.rows[1]._tr
    hucreler = degisen_tr.findall(qn("w:tc"))
    assert not list(hucreler[0].iter(qn("w:del"))) and not list(hucreler[0].iter(qn("w:ins")))
    assert list(hucreler[1].iter(qn("w:del"))) and list(hucreler[1].iter(qn("w:ins")))

    # Satir 2 eklendi: w:trPr/w:ins ve hucrelerde w:ins.
    eklenen_tr = izli_tbl.rows[2]._tr
    assert eklenen_tr.find(qn("w:trPr")).find(qn("w:ins")) is not None
    assert all(list(tc.iter(qn("w:ins"))) for tc in eklenen_tr.findall(qn("w:tc")))

    # Satir 3 silindi: w:trPr/w:del ve hucrelerde w:del.
    silinen_tr = izli_tbl.rows[3]._tr
    assert silinen_tr.find(qn("w:trPr")).find(qn("w:del")) is not None
    assert all(list(tc.iter(qn("w:del"))) for tc in silinen_tr.findall(qn("w:tc")))


def test_bicim_ve_numara_korunur(tmp_path: Path):
    doc = Document()
    p = doc.add_paragraph()
    ppr = p._p.get_or_add_pPr()
    num_pr = OxmlElement("w:numPr")
    ilvl = OxmlElement("w:ilvl")
    ilvl.set(qn("w:val"), "0")
    num_id = OxmlElement("w:numId")
    num_id.set(qn("w:val"), "1")
    num_pr.append(ilvl)
    num_pr.append(num_id)
    ppr.append(num_pr)

    # Bos ilk run atlanmali; ilk metinli run'in rPr'si alinmali.
    r_bos = p.add_run("")
    r_bos.italic = True
    r1 = p.add_run("KuzeyBulut ")
    r1.bold = True
    r1.font.size = Pt(11)
    r1.font.color.rgb = RGBColor(0x10, 0x30, 0x60)
    r2 = p.add_run("numaralı maddesi.")
    r2.italic = True

    kaynak = _kaydet(doc, tmp_path / "bicim.docx")
    ozgun_ppr = etree.tostring(Document(str(kaynak)).paragraphs[0]._p.find(qn("w:pPr")))
    ozgun_rpr = etree.tostring(Document(str(kaynak)).paragraphs[0]._p.findall(qn("w:r"))[1].find(qn("w:rPr")))

    izli = tmp_path / "izli.docx"
    temiz = tmp_path / "temiz.docx"
    hatalar = dd.uygula(
        str(kaynak),
        [{
            "no": 1,
            "islem": "degistir",
            "eski": "KuzeyBulut numaralı maddesi.",
            "yeni": "KuzeyBulut güncel numaralı maddesi.",
        }],
        str(izli),
        str(temiz),
    )

    assert hatalar == []
    izli_p = Document(str(izli)).paragraphs[0]._p
    temiz_p = Document(str(temiz)).paragraphs[0]._p

    assert etree.tostring(izli_p.find(qn("w:pPr"))) == ozgun_ppr
    assert etree.tostring(temiz_p.find(qn("w:pPr"))) == ozgun_ppr

    izli_yeni_rpr = izli_p.find(qn("w:ins")).find(qn("w:r")).find(qn("w:rPr"))
    temiz_yeni_run = [
        r for r in temiz_p.findall(qn("w:r"))
        if "".join(t.text or "" for t in r.findall(qn("w:t"))) == "güncel "
    ][0]
    temiz_yeni_rpr = temiz_yeni_run.find(qn("w:rPr"))
    assert etree.tostring(izli_yeni_rpr) == ozgun_rpr
    assert etree.tostring(temiz_yeni_rpr) == ozgun_rpr
    assert _kabul_et(Document(str(izli))) == [(b.tur, b.metin) for b in dd.birimler(Document(str(temiz)))]
    assert _reddet(Document(str(izli))) == [(b.tur, b.metin) for b in dd.birimler(Document(str(kaynak)))]


def test_tekrarlayan_metin_bolumle_ayrilir(tmp_path: Path):
    doc = Document()
    doc.add_heading("1. Amaç", level=1)
    doc.add_paragraph("KuzeyBulut bu kuralı uygular.")
    doc.add_heading("2. Kapsam", level=1)
    doc.add_paragraph("KuzeyBulut bu kuralı uygular.")
    kaynak = _kaydet(doc, tmp_path / "tekrar.docx")
    izli = tmp_path / "izli.docx"
    temiz = tmp_path / "temiz.docx"

    hatalar = dd.uygula(
        str(kaynak),
        [{
            "no": 1,
            "islem": "degistir",
            "bolum": "2. Kapsam",
            "eski": "KuzeyBulut bu kuralı uygular.",
            "yeni": "KuzeyBulut bu kuralı tüm birimlerde uygular.",
        }],
        str(izli),
        str(temiz),
    )

    assert hatalar == []
    temiz_doc = Document(str(temiz))
    assert temiz_doc.paragraphs[1].text == "KuzeyBulut bu kuralı uygular."
    assert temiz_doc.paragraphs[3].text == "KuzeyBulut bu kuralı tüm birimlerde uygular."


def test_bolumsuz_tekrar_hicbir_sey_yazmaz(tmp_path: Path):
    doc = Document()
    doc.add_heading("1. Amaç", level=1)
    doc.add_paragraph("KuzeyBulut ortak metni.")
    doc.add_heading("2. Kapsam", level=1)
    doc.add_paragraph("KuzeyBulut ortak metni.")
    kaynak = _kaydet(doc, tmp_path / "tekrar.docx")
    izli = tmp_path / "izli.docx"
    temiz = tmp_path / "temiz.docx"

    hatalar = dd.uygula(
        str(kaynak),
        [{
            "no": 7,
            "islem": "degistir",
            "eski": "KuzeyBulut ortak metni.",
            "yeni": "Yeni metin.",
        }],
        str(izli),
        str(temiz),
    )

    assert len(hatalar) == 1
    assert "7" in hatalar[0]
    assert not izli.exists() and not temiz.exists()


def test_bir_hata_hepsini_durdurur(tmp_path: Path):
    doc = Document()
    doc.add_paragraph("KuzeyBulut birinci kural.")
    doc.add_paragraph("KuzeyBulut ikinci kural.")
    kaynak = _kaydet(doc, tmp_path / "coklu.docx")
    izli = tmp_path / "izli.docx"
    temiz = tmp_path / "temiz.docx"

    hatalar = dd.uygula(
        str(kaynak),
        [
            {"no": 1, "islem": "degistir", "eski": "KuzeyBulut birinci kural.", "yeni": "Güncel."},
            {"no": 2, "islem": "degistir", "eski": "Belgede olmayan cümle.", "yeni": "Yok."},
            {"no": 3, "islem": "degistir", "eski": "KuzeyBulut ikinci kural.", "yeni": "Satır\nsonu."},
        ],
        str(izli),
        str(temiz),
    )

    assert len(hatalar) == 2
    assert any("2" in h for h in hatalar)
    assert any("3" in h for h in hatalar)
    assert not izli.exists() and not temiz.exists()


def test_kopru_alan_resim_iceren_paragraf_reddedilir(tmp_path: Path):
    doc = Document()

    # 1. Kopru
    p_kopru = doc.add_paragraph("Ayrıntı: ")
    hl = OxmlElement("w:hyperlink")
    hl.set(qn("w:anchor"), "Kapsam")
    r_hl = OxmlElement("w:r")
    t_hl = OxmlElement("w:t")
    t_hl.text = "KuzeyBulut portalı"
    r_hl.append(t_hl)
    hl.append(r_hl)
    p_kopru._p.append(hl)

    # 2. fldSimple alan
    p_alan1 = doc.add_paragraph("Sayfa no: ")
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), " PAGE ")
    r_f = OxmlElement("w:r")
    t_f = OxmlElement("w:t")
    t_f.text = "1"
    r_f.append(t_f)
    fld.append(r_f)
    p_alan1._p.append(fld)

    # 3. fldChar + instrText alan
    p_alan2 = doc.add_paragraph("Atıf: ")
    for tip in ("begin", "separate", "end"):
        if tip == "separate":
            ri = OxmlElement("w:r")
            it = OxmlElement("w:instrText")
            it.text = " REF _Ref1 "
            ri.append(it)
            p_alan2._p.append(ri)
        rf = OxmlElement("w:r")
        fc = OxmlElement("w:fldChar")
        fc.set(qn("w:fldCharType"), tip)
        rf.append(fc)
        p_alan2._p.append(rf)
        if tip == "separate":
            rt = OxmlElement("w:r")
            tt = OxmlElement("w:t")
            tt.text = "Madde 4"
            rt.append(tt)
            p_alan2._p.append(rt)

    # 4. Resim
    p_resim = doc.add_paragraph("KuzeyBulut amblemi ")
    logo_yol = png(tmp_path, 4, 4, "kuzeybulut.png")
    p_resim.add_run().add_picture(logo_yol, width=Cm(1.0))

    kaynak = _kaydet(doc, tmp_path / "zengin.docx")
    izli = tmp_path / "izli.docx"
    temiz = tmp_path / "temiz.docx"

    hatalar = dd.uygula(
        str(kaynak),
        [
            {"no": 1, "islem": "degistir", "eski": "Ayrıntı: KuzeyBulut portalı", "yeni": "Düz."},
            {"no": 2, "islem": "sil", "eski": "Sayfa no: 1"},
            {"no": 3, "islem": "degistir", "eski": "Atıf: Madde 4", "yeni": "Madde 5"},
            {"no": 4, "islem": "sil", "eski": "KuzeyBulut amblemi"},
        ],
        str(izli),
        str(temiz),
    )

    assert len(hatalar) == 4
    assert "köprü" in hatalar[0].lower()
    assert "alan" in hatalar[1].lower()
    assert "alan" in hatalar[2].lower()
    assert "resim" in hatalar[3].lower()
    assert not izli.exists() and not temiz.exists()


def test_ozgun_dosya_degismez(tmp_path: Path):
    doc = Document()
    doc.add_paragraph("KuzeyBulut özgün paragrafı.")
    kaynak = _kaydet(doc, tmp_path / "ozgun.docx")
    onceki_ozet = _sha256(kaynak)

    hatalar = dd.uygula(
        str(kaynak),
        [{"no": 1, "islem": "degistir", "eski": "KuzeyBulut özgün paragrafı.", "yeni": "Yeni metin."}],
        str(tmp_path / "izli.docx"),
        str(tmp_path / "temiz.docx"),
    )

    assert hatalar == []
    assert _sha256(kaynak) == onceki_ozet


def test_onkontrol_engelleri(tmp_path: Path):
    # 1. .docx olmayan dosya
    eski_doc = tmp_path / "belge.doc"
    eski_doc.write_bytes(b"eski bicim")
    engeller = dd.onkontrol(str(eski_doc))
    assert engeller and ".docx" in engeller[0]

    # 2. Bozuk dosya
    bozuk = tmp_path / "bozuk.docx"
    bozuk.write_bytes(b"gecersiz icerik")
    engeller = dd.onkontrol(str(bozuk))
    assert engeller and "bozuk" in engeller[0].lower()

    # 3. Parolali (OLE2 sifreli) dosya
    sifreli = tmp_path / "sifreli.docx"
    sifreli.write_bytes(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\x00" * 64)
    engeller = dd.onkontrol(str(sifreli))
    assert engeller and "parola" in engeller[0].lower()

    # 4. w:documentProtection (enforcement acik vs kapali)
    d_koruma = Document()
    d_koruma.add_paragraph("KuzeyBulut korunan belge.")
    koruma = OxmlElement("w:documentProtection")
    koruma.set(qn("w:edit"), "readOnly")
    koruma.set(qn("w:enforcement"), "1")
    d_koruma.settings.element.append(koruma)
    koruma_yol = _kaydet(d_koruma, tmp_path / "koruma.docx")
    engeller = dd.onkontrol(str(koruma_yol))
    assert engeller and "documentProtection" in engeller[0]

    d_pasif = Document()
    d_pasif.add_paragraph("KuzeyBulut koruma kapali.")
    koruma_kapali = OxmlElement("w:documentProtection")
    koruma_kapali.set(qn("w:enforcement"), "0")
    d_pasif.settings.element.append(koruma_kapali)
    assert dd.onkontrol(str(_kaydet(d_pasif, tmp_path / "koruma_kapali.docx"))) == []

    # 5. Govdede w:ins, w:del, w:moveFrom, w:moveTo, w:rPrChange, w:pPrChange
    for ad, etiket in (
        ("ins", "w:ins"),
        ("del", "w:del"),
        ("movefrom", "w:moveFrom"),
        ("moveto", "w:moveTo"),
        ("rprchange", "w:rPrChange"),
        ("pprchange", "w:pPrChange"),
    ):
        d = Document()
        p = d.add_paragraph("KuzeyBulut")
        iz = OxmlElement(etiket)
        iz.set(qn("w:id"), "1")
        iz.set(qn("w:author"), "KuzeyBulut")
        if etiket == "w:rPrChange":
            rpr = p.runs[0]._r.get_or_add_rPr()
            rpr.append(iz)
        elif etiket == "w:pPrChange":
            p._p.get_or_add_pPr().append(iz)
        else:
            p._p.append(iz)
        engeller = dd.onkontrol(str(_kaydet(d, tmp_path / f"iz_{ad}.docx")))
        assert engeller and "gövde" in engeller[0]

    # 6. Ust bilgi, alt bilgi ve dipnotta izlenen degisiklik
    d_ust = Document()
    d_ust.add_paragraph("KuzeyBulut")
    ust_p = d_ust.sections[0].header.paragraphs[0]
    ust_ins = OxmlElement("w:ins")
    ust_ins.set(qn("w:id"), "1")
    ust_p._p.append(ust_ins)
    engeller = dd.onkontrol(str(_kaydet(d_ust, tmp_path / "ust_iz.docx")))
    assert engeller and "üst bilgi" in engeller[0]

    d_alt = Document()
    d_alt.add_paragraph("KuzeyBulut")
    alt_p = d_alt.sections[0].footer.paragraphs[0]
    alt_del = OxmlElement("w:del")
    alt_del.set(qn("w:id"), "1")
    alt_p._p.append(alt_del)
    engeller = dd.onkontrol(str(_kaydet(d_alt, tmp_path / "alt_iz.docx")))
    assert engeller and "alt bilgi" in engeller[0]

    d_dip = Document()
    d_dip.add_paragraph("KuzeyBulut")
    dip_yol = _kaydet(d_dip, tmp_path / "dip_iz.docx")
    _zip_parca_ekle(
        dip_yol,
        "word/footnotes.xml",
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:footnotes xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        '<w:footnote w:id="1"><w:p><w:ins w:id="3" w:author="KuzeyBulut">'
        '<w:r><w:t>Not</w:t></w:r></w:ins></w:p></w:footnote></w:footnotes>',
    )
    engeller = dd.onkontrol(str(dip_yol))
    assert engeller and "dipnot" in engeller[0]


def test_dokunulmayan_birimler_ayni(tmp_path: Path):
    doc = Document()
    doc.add_heading("1. Amaç", level=1)
    doc.add_paragraph("Dokunulmayan ilk paragraf.")
    doc.add_paragraph("Değişecek paragraf.")
    doc.add_paragraph("Dokunulmayan son paragraf.")
    tbl = doc.add_table(rows=2, cols=2)
    tbl.cell(0, 0).text = "Rol"
    tbl.cell(0, 1).text = "Süre"
    tbl.cell(1, 0).text = "Genel Müdür"
    tbl.cell(1, 1).text = "30 gün"
    kaynak = _kaydet(doc, tmp_path / "kaynak.docx")
    izli = tmp_path / "izli.docx"
    temiz = tmp_path / "temiz.docx"

    ozgun = Document(str(kaynak))
    beklenen = {
        "p0": etree.tostring(ozgun.paragraphs[0]._p),
        "p1": etree.tostring(ozgun.paragraphs[1]._p),
        "p3": etree.tostring(ozgun.paragraphs[3]._p),
        "r0": etree.tostring(ozgun.tables[0].rows[0]._tr),
        "r1c0": etree.tostring(ozgun.tables[0].rows[1]._tr.findall(qn("w:tc"))[0]),
    }

    hatalar = dd.uygula(
        str(kaynak),
        [
            {"no": 1, "islem": "degistir", "eski": "Değişecek paragraf.", "yeni": "Değişti."},
            {"no": 2, "islem": "degistir", "eski": ["Genel Müdür", "30 gün"], "yeni": ["Genel Müdür", "15 gün"]},
        ],
        str(izli),
        str(temiz),
    )

    assert hatalar == []
    for cikti in (izli, temiz):
        d = Document(str(cikti))
        assert etree.tostring(d.paragraphs[0]._p) == beklenen["p0"]
        assert etree.tostring(d.paragraphs[1]._p) == beklenen["p1"]
        assert etree.tostring(d.paragraphs[3]._p) == beklenen["p3"]
        assert etree.tostring(d.tables[0].rows[0]._tr) == beklenen["r0"]
        assert etree.tostring(d.tables[0].rows[1]._tr.findall(qn("w:tc"))[0]) == beklenen["r1c0"]


def test_izli_kabul_ve_ret(tmp_path: Path):
    doc = Document()
    doc.add_heading("1. Amaç", level=1)
    doc.add_paragraph("KuzeyBulut eski amaç metni.")
    doc.add_paragraph("Silinecek paragraf.")
    doc.add_heading("2. Yetkiler", level=1)
    tbl = doc.add_table(rows=3, cols=2)
    for i, (a, b) in enumerate([
        ("Rol", "Limit"),
        ("Tedarik Sorumlusu", "10.000 TL"),
        ("Eski Birim", "5.000 TL"),
    ]):
        tbl.cell(i, 0).text = a
        tbl.cell(i, 1).text = b
    kaynak = _kaydet(doc, tmp_path / "kaynak.docx")
    izli = tmp_path / "izli.docx"
    temiz = tmp_path / "temiz.docx"

    hatalar = dd.uygula(
        str(kaynak),
        [
            {"no": 1, "islem": "degistir", "eski": "KuzeyBulut eski amaç metni.", "yeni": "KuzeyBulut güncel amaç metni."},
            {"no": 2, "islem": "ekle", "eski": "KuzeyBulut eski amaç metni.", "yeni": "Ek açıklama cümlesi."},
            {"no": 3, "islem": "sil", "eski": "Silinecek paragraf."},
            {"no": 4, "islem": "degistir", "eski": ["Tedarik Sorumlusu", "10.000 TL"], "yeni": ["Tedarik Sorumlusu", "25.000 TL"]},
            {"no": 5, "islem": "ekle", "eski": ["Tedarik Sorumlusu", "10.000 TL"], "yeni": ["Genel Müdür", "Sınırsız"]},
            {"no": 6, "islem": "sil", "eski": ["Eski Birim", "5.000 TL"]},
        ],
        str(izli),
        str(temiz),
    )

    assert hatalar == []

    ozgun_metin = [(b.tur, b.metin) for b in dd.birimler(Document(str(kaynak)))]
    temiz_metin = [(b.tur, b.metin) for b in dd.birimler(Document(str(temiz)))]

    assert _kabul_et(Document(str(izli))) == temiz_metin
    assert _reddet(Document(str(izli))) == ozgun_metin


def test_ayni_birime_iki_degisiklik_reddedilir(tmp_path: Path):
    doc = Document()
    doc.add_paragraph("KuzeyBulut tekil paragraf.")
    doc.add_paragraph("KuzeyBulut silinecek paragraf.")
    kaynak = _kaydet(doc, tmp_path / "kaynak.docx")
    izli = tmp_path / "izli.docx"
    temiz = tmp_path / "temiz.docx"

    hatalar = dd.uygula(
        str(kaynak),
        [
            {"no": 1, "islem": "degistir", "eski": "KuzeyBulut tekil paragraf.", "yeni": "İlk yeni."},
            {"no": 2, "islem": "degistir", "eski": "KuzeyBulut tekil paragraf.", "yeni": "İkinci yeni."},
            {"no": 3, "islem": "sil", "eski": "KuzeyBulut silinecek paragraf."},
            {"no": 4, "islem": "ekle", "eski": "KuzeyBulut silinecek paragraf.", "yeni": "Ardına ek."},
        ],
        str(izli),
        str(temiz),
    )

    assert len(hatalar) == 2
    assert any("2" in h for h in hatalar)
    assert any("4" in h for h in hatalar)
    assert not izli.exists() and not temiz.exists()


def test_cikti_varsa_uzerine_yazmaz(tmp_path: Path):
    doc = Document()
    doc.add_paragraph("KuzeyBulut kuralı.")
    kaynak = _kaydet(doc, tmp_path / "kaynak.docx")
    izli = tmp_path / "izli.docx"
    temiz = tmp_path / "temiz.docx"
    izli.write_bytes(b"mevcut izli icerik")

    hatalar = dd.uygula(
        str(kaynak),
        [{"no": 1, "islem": "degistir", "eski": "KuzeyBulut kuralı.", "yeni": "Yeni kural."}],
        str(izli),
        str(temiz),
    )

    assert hatalar and any("zaten var" in h for h in hatalar)
    assert izli.read_bytes() == b"mevcut izli icerik"
    assert not temiz.exists()


def test_yer_imi_goback_toc_korunur_digeri_reddedilir(tmp_path: Path):
    doc = Document()
    h = doc.add_heading("1. Amaç", level=1)
    _yer_imi_ekle(h._p, "1", "_Toc998877")

    p1 = doc.add_paragraph("KuzeyBulut izinli yer imli paragraf.")
    _yer_imi_ekle(p1._p, "2", "_GoBack")

    p2 = doc.add_paragraph("KuzeyBulut özel yer imli paragraf.")
    _yer_imi_ekle(p2._p, "3", "OzelAtif")

    kaynak = _kaydet(doc, tmp_path / "yerimi.docx")

    # _GoBack ve _Toc basariyla degisir ve korunur.
    izli = tmp_path / "izli.docx"
    temiz = tmp_path / "temiz.docx"
    hatalar = dd.uygula(
        str(kaynak),
        [
            {"no": 1, "islem": "degistir", "eski": "1. Amaç", "yeni": "1. Amaç ve Hedef"},
            {"no": 2, "islem": "degistir", "eski": "KuzeyBulut izinli yer imli paragraf.", "yeni": "Güncel paragraf."},
        ],
        str(izli),
        str(temiz),
    )
    assert hatalar == []
    for yol in (izli, temiz):
        d = Document(str(yol))
        adlar = [bm.get(qn("w:name")) for bm in d.element.body.iter(qn("w:bookmarkStart"))]
        assert "_Toc998877" in adlar and "_GoBack" in adlar

    # Ozel yer imi reddedilir.
    hatalar_ozel = dd.uygula(
        str(kaynak),
        [{"no": 3, "islem": "degistir", "eski": "KuzeyBulut özel yer imli paragraf.", "yeni": "Yeni."}],
        str(tmp_path / "izli2.docx"),
        str(tmp_path / "temiz2.docx"),
    )
    assert len(hatalar_ozel) == 1 and "yer imi" in hatalar_ozel[0].lower()


def test_sdt_satir_sonu_sekme_dipnot_yorum_reddedilir(tmp_path: Path):
    doc = Document()

    # w:sdt
    p_sdt = doc.add_paragraph("Kontrol: ")
    sdt = OxmlElement("w:sdt")
    sdt_c = OxmlElement("w:sdtContent")
    r = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = "KuzeyBulut"
    r.append(t)
    sdt_c.append(r)
    sdt.append(sdt_c)
    p_sdt._p.append(sdt)

    # satir sonu (w:br) ve sekme (w:tab)
    doc.add_paragraph("Birinci satır\nİkinci satır")
    doc.add_paragraph("Sütun bir\tSütun iki")

    # dipnot atfi
    p_dip = doc.add_paragraph("Dipnotlu cümle.")
    r_dip = OxmlElement("w:r")
    fn = OxmlElement("w:footnoteReference")
    fn.set(qn("w:id"), "1")
    r_dip.append(fn)
    p_dip._p.append(r_dip)

    # yorum atfi
    p_yor = doc.add_paragraph("Yorumlu cümle.")
    r_yor = OxmlElement("w:r")
    cm = OxmlElement("w:commentReference")
    cm.set(qn("w:id"), "1")
    r_yor.append(cm)
    p_yor._p.append(r_yor)

    kaynak = _kaydet(doc, tmp_path / "engeller.docx")
    hatalar = dd.uygula(
        str(kaynak),
        [
            {"no": 1, "islem": "degistir", "eski": "Kontrol: KuzeyBulut", "yeni": "Düz"},
            {"no": 2, "islem": "sil", "eski": "Birinci satır İkinci satır"},
            {"no": 3, "islem": "degistir", "eski": "Sütun bir Sütun iki", "yeni": "Düz"},
            {"no": 4, "islem": "degistir", "eski": "Dipnotlu cümle.", "yeni": "Yeni"},
            {"no": 5, "islem": "sil", "eski": "Yorumlu cümle."},
        ],
        str(tmp_path / "izli.docx"),
        str(tmp_path / "temiz.docx"),
    )

    assert len(hatalar) == 5
    assert "w:sdt" in hatalar[0]
    assert "satır sonu" in hatalar[1].lower()
    assert "sekme" in hatalar[2].lower()
    assert "dipnot" in hatalar[3].lower()
    assert "yorum" in hatalar[4].lower()


def test_birlesik_hucreli_satir_reddedilir(tmp_path: Path):
    doc = Document()
    tbl = doc.add_table(rows=3, cols=2)
    tbl.cell(0, 0).text = "Birleşik Başlık"
    tbl.cell(0, 0).merge(tbl.cell(0, 1))
    tbl.cell(1, 0).text = "Dikey"
    tbl.cell(1, 1).text = "Değer 1"
    tbl.cell(2, 1).text = "Değer 2"
    tbl.cell(1, 0).merge(tbl.cell(2, 0))
    kaynak = _kaydet(doc, tmp_path / "birlesik.docx")

    hatalar = dd.uygula(
        str(kaynak),
        [
            {"no": 1, "islem": "degistir", "eski": ["Birleşik Başlık"], "yeni": ["Yeni Başlık"]},
            {"no": 2, "islem": "sil", "eski": ["Dikey", "Değer 1"]},
            {"no": 3, "islem": "ekle", "eski": ["Dikey", "Değer 1"], "yeni": ["Yeni", "Değer 3"]},
        ],
        str(tmp_path / "izli.docx"),
        str(tmp_path / "temiz.docx"),
    )

    assert len(hatalar) == 3
    assert all("birleşik hücre" in h.lower() for h in hatalar)


def test_ayni_birime_degistir_ve_coklu_ekle(tmp_path: Path):
    doc = Document()
    doc.add_paragraph("KuzeyBulut temel ilkesi.")
    kaynak = _kaydet(doc, tmp_path / "coklu_ekle.docx")
    izli = tmp_path / "izli.docx"
    temiz = tmp_path / "temiz.docx"

    hatalar = dd.uygula(
        str(kaynak),
        [
            {"no": 1, "islem": "ekle", "eski": "KuzeyBulut temel ilkesi.", "yeni": "Birinci ek."},
            {"no": 2, "islem": "degistir", "eski": "KuzeyBulut temel ilkesi.", "yeni": "KuzeyBulut güncel ilkesi."},
            {"no": 3, "islem": "ekle", "eski": "KuzeyBulut temel ilkesi.", "yeni": "İkinci ek."},
        ],
        str(izli),
        str(temiz),
    )

    assert hatalar == []
    assert [p.text for p in Document(str(temiz)).paragraphs] == [
        "KuzeyBulut güncel ilkesi.",
        "Birinci ek.",
        "İkinci ek.",
    ]
    assert _kabul_et(Document(str(izli))) == [(b.tur, b.metin) for b in dd.birimler(Document(str(temiz)))]
    assert _reddet(Document(str(izli))) == [(b.tur, b.metin) for b in dd.birimler(Document(str(kaynak)))]


def test_ikinci_cikti_yazilamazsa_birincisi_kalmaz(tmp_path: Path, monkeypatch):
    doc = Document()
    doc.add_paragraph("KuzeyBulut atomik test.")
    kaynak = _kaydet(doc, tmp_path / "kaynak.docx")
    degisiklikler = [{"no": 1, "islem": "degistir", "eski": "KuzeyBulut atomik test.", "yeni": "Yeni."}]

    # A: ikinci klasor yok
    izli_a = tmp_path / "izli_a.docx"
    temiz_a = tmp_path / "olmayan_klasor" / "temiz_a.docx"
    hatalar_a = dd.uygula(str(kaynak), degisiklikler, str(izli_a), str(temiz_a))
    assert hatalar_a
    assert not izli_a.exists() and not temiz_a.exists()
    assert not list(tmp_path.glob(".tmp_*"))

    # B: ikinci tasima sirasinda hata
    izli_b = tmp_path / "izli_b.docx"
    temiz_b = tmp_path / "temiz_b.docx"
    gercek_replace = os.replace
    cagri = [0]

    def _ikincide_hata(src, dst):
        cagri[0] += 1
        if cagri[0] == 2:
            raise OSError("ikinci cikti yazilamadi")
        return gercek_replace(src, dst)

    monkeypatch.setattr(dd.os, "replace", _ikincide_hata)
    hatalar_b = dd.uygula(str(kaynak), degisiklikler, str(izli_b), str(temiz_b))
    assert hatalar_b
    assert not izli_b.exists() and not temiz_b.exists()
    assert not list(tmp_path.glob(".tmp_*"))

    # C: kayit OSError disinda bir hatayla duser
    def _kayit_hatasi(*_):
        raise ValueError("kayit hatasi")

    monkeypatch.setattr(dd.os, "replace", _kayit_hatasi)
    assert dd.uygula(str(kaynak), degisiklikler, str(izli_b), str(temiz_b))
    assert not izli_b.exists() and not temiz_b.exists()
    assert not list(tmp_path.glob(".tmp_*"))


def test_sema_sirasi_ve_benzersiz_id(tmp_path: Path):
    doc = Document()
    p = doc.add_paragraph("KuzeyBulut bölüm sonu paragrafı.")
    ppr = p._p.get_or_add_pPr()
    p_rpr = OxmlElement("w:rPr")
    p_rpr.append(OxmlElement("w:b"))
    ppr.append(p_rpr)
    ppr.append(OxmlElement("w:sectPr"))

    p2 = doc.add_paragraph("KuzeyBulut eklenecek yer.")
    _yer_imi_ekle(p2._p, "10", "_GoBack")

    kaynak = _kaydet(doc, tmp_path / "sema.docx")
    izli = tmp_path / "izli.docx"
    temiz = tmp_path / "temiz.docx"

    hatalar = dd.uygula(
        str(kaynak),
        [
            {"no": 1, "islem": "sil", "eski": "KuzeyBulut bölüm sonu paragrafı."},
            {"no": 2, "islem": "ekle", "eski": "KuzeyBulut eklenecek yer.", "yeni": "Ek satır."},
        ],
        str(izli),
        str(temiz),
    )

    assert hatalar == []
    izli_doc = Document(str(izli))

    # w:pPr icinde w:rPr, w:sectPr'den once; w:pPr/w:rPr icinde w:del, w:b'den once.
    sil_ppr = izli_doc.paragraphs[0]._p.find(qn("w:pPr"))
    etiketler = [c.tag for c in sil_ppr]
    assert etiketler.index(qn("w:rPr")) < etiketler.index(qn("w:sectPr"))
    sil_rpr = sil_ppr.find(qn("w:rPr"))
    rpr_etiketler = [c.tag for c in sil_rpr]
    assert rpr_etiketler.index(qn("w:del")) < rpr_etiketler.index(qn("w:b"))

    # Belgedeki tum revizyon w:id degerleri benzersiz ve mevcut yer imi id=10 ile cakismiyor.
    rev_idler = [
        el.get(qn("w:id"))
        for el in izli_doc.element.body.iter()
        if el.tag in (qn("w:ins"), qn("w:del"))
    ]
    assert len(rev_idler) == len(set(rev_idler))
    assert "10" not in rev_idler


def test_birimler_bolum_ve_outline_lvl(tmp_path: Path):
    doc = Document()
    doc.add_paragraph("Giriş metni.")
    doc.add_heading("1. Amaç", level=1)
    doc.add_paragraph("Amaç paragrafı.")

    baslik_stili = doc.styles.add_style("Başlık 1", WD_STYLE_TYPE.PARAGRAPH)
    doc.add_paragraph("2. Kapsam", style=baslik_stili)
    tbl = doc.add_table(rows=1, cols=2)
    tbl.cell(0, 0).text = "Birim"
    tbl.cell(0, 1).text = "KuzeyBulut"

    p_ol = doc.add_paragraph("3. Sorumluluk")
    ol = OxmlElement("w:outlineLvl")
    ol.set(qn("w:val"), "0")
    p_ol._p.get_or_add_pPr().append(ol)
    doc.add_paragraph("Sorumluluk paragrafı.")

    liste = dd.birimler(doc)
    assert [(b.tur, b.bolum, b.metin) for b in liste] == [
        ("paragraf", "", "Giriş metni."),
        ("paragraf", "1. Amaç", "1. Amaç"),
        ("paragraf", "1. Amaç", "Amaç paragrafı."),
        ("paragraf", "2. Kapsam", "2. Kapsam"),
        ("satir", "2. Kapsam", ("Birim", "KuzeyBulut")),
        ("paragraf", "3. Sorumluluk", "3. Sorumluluk"),
        ("paragraf", "3. Sorumluluk", "Sorumluluk paragrafı."),
    ]


def test_tablo_hucresi_son_paragraf_silinmez(tmp_path: Path):
    doc = Document()
    tbl = doc.add_table(rows=1, cols=2)
    tbl.cell(0, 0).text = "KuzeyBulut"
    tbl.cell(0, 1).text = "Eski not"
    kaynak = _kaydet(doc, tmp_path / "hucre.docx")
    izli = tmp_path / "izli.docx"
    temiz = tmp_path / "temiz.docx"

    hatalar = dd.uygula(
        str(kaynak),
        [{"no": 1, "islem": "degistir", "eski": ["KuzeyBulut", "Eski not"], "yeni": ["KuzeyBulut", ""]}],
        str(izli),
        str(temiz),
    )

    assert hatalar == []
    temiz_tc = Document(str(temiz)).tables[0].rows[0]._tr.findall(qn("w:tc"))[1]
    assert len(temiz_tc.findall(qn("w:p"))) == 1
    assert temiz_tc.find(qn("w:p")).findall(qn("w:r")) == []
    assert _kabul_et(Document(str(izli))) == [(b.tur, b.metin) for b in dd.birimler(Document(str(temiz)))]
    assert _reddet(Document(str(izli))) == [(b.tur, b.metin) for b in dd.birimler(Document(str(kaynak)))]


def _run_metin(r_el) -> str:
    return "".join(t.text or "" for t in r_el.findall(qn("w:t")))


def _koyu_mu(r_el) -> bool:
    rpr = r_el.find(qn("w:rPr"))
    if rpr is None:
        return False
    b = rpr.find(qn("w:b"))
    if b is None:
        return False
    return (b.get(qn("w:val")) or "1").lower() not in ("0", "false")


def _italik_mi(r_el) -> bool:
    rpr = r_el.find(qn("w:rPr"))
    if rpr is None:
        return False
    i = rpr.find(qn("w:i"))
    if i is None:
        return False
    return (i.get(qn("w:val")) or "1").lower() not in ("0", "false")


def _kabul_ret_dogrula(kaynak: Path, izli: Path, temiz: Path) -> None:
    ozgun_metin = [(b.tur, b.metin) for b in dd.birimler(Document(str(kaynak)))]
    temiz_metin = [(b.tur, b.metin) for b in dd.birimler(Document(str(temiz)))]
    assert _kabul_et(Document(str(izli))) == temiz_metin
    assert _reddet(Document(str(izli))) == ozgun_metin


def test_karisik_bicimli_paragrafta_etiket_korunur(tmp_path: Path):
    doc = Document()
    p = doc.add_paragraph()
    r_etiket = p.add_run("Amaç:")
    r_etiket.bold = True
    p.add_run(" Bu prosedür satın almayı anlatır.")

    kaynak = _kaydet(doc, tmp_path / "etiket.docx")
    ozgun_etiket_xml = etree.tostring(Document(str(kaynak)).paragraphs[0]._p.findall(qn("w:r"))[0])
    izli = tmp_path / "izli.docx"
    temiz = tmp_path / "temiz.docx"

    hatalar = dd.uygula(
        str(kaynak),
        [{
            "no": 1,
            "islem": "degistir",
            "eski": "Amaç: Bu prosedür satın almayı anlatır.",
            "yeni": "Amaç: Bu prosedür tedarikçi seçimini anlatır.",
        }],
        str(izli),
        str(temiz),
    )

    assert hatalar == []

    izli_p = Document(str(izli)).paragraphs[0]._p
    izli_dogrudan_runlar = izli_p.findall(qn("w:r"))
    assert len(izli_dogrudan_runlar) == 1
    assert etree.tostring(izli_dogrudan_runlar[0]) == ozgun_etiket_xml
    assert _koyu_mu(izli_dogrudan_runlar[0])

    del_el = izli_p.find(qn("w:del"))
    ins_el = izli_p.find(qn("w:ins"))
    assert del_el is not None and ins_el is not None
    assert "".join(t.text or "" for t in del_el.iter(qn("w:delText"))) == " Bu prosedür satın almayı anlatır."
    ins_r = ins_el.find(qn("w:r"))
    assert _run_metin(ins_r) == " Bu prosedür tedarikçi seçimini anlatır."
    assert not _koyu_mu(ins_r)

    temiz_p = Document(str(temiz)).paragraphs[0]._p
    temiz_runlar = temiz_p.findall(qn("w:r"))
    assert len(temiz_runlar) == 2
    assert etree.tostring(temiz_runlar[0]) == ozgun_etiket_xml
    assert _koyu_mu(temiz_runlar[0])
    assert _run_metin(temiz_runlar[1]) == " Bu prosedür tedarikçi seçimini anlatır."
    assert not _koyu_mu(temiz_runlar[1])
    assert Document(str(temiz)).paragraphs[0].text == "Amaç: Bu prosedür tedarikçi seçimini anlatır."

    _kabul_ret_dogrula(kaynak, izli, temiz)


def test_sondaki_run_korunur(tmp_path: Path):
    doc = Document()
    p0 = doc.add_paragraph()
    p0.add_run("KuzeyBulut eski kuralı ")
    r_son0 = p0.add_run("(Zorunlu)")
    r_son0.italic = True
    r_son0.font.color.rgb = RGBColor(0x80, 0x00, 0x00)

    p1 = doc.add_paragraph()
    r_bas1 = p1.add_run("Not:")
    r_bas1.bold = True
    p1.add_run(" eski kayıt ")
    r_son1 = p1.add_run("(Arşiv)")
    r_son1.italic = True

    kaynak = _kaydet(doc, tmp_path / "son_run.docx")
    ozgun_doc = Document(str(kaynak))
    ozgun_son0 = etree.tostring(ozgun_doc.paragraphs[0]._p.findall(qn("w:r"))[1])
    ozgun_bas1 = etree.tostring(ozgun_doc.paragraphs[1]._p.findall(qn("w:r"))[0])
    ozgun_son1 = etree.tostring(ozgun_doc.paragraphs[1]._p.findall(qn("w:r"))[2])

    izli = tmp_path / "izli.docx"
    temiz = tmp_path / "temiz.docx"
    hatalar = dd.uygula(
        str(kaynak),
        [
            {
                "no": 1,
                "islem": "degistir",
                "eski": "KuzeyBulut eski kuralı (Zorunlu)",
                "yeni": "KuzeyBulut güncel kuralı (Zorunlu)",
            },
            {
                "no": 2,
                "islem": "degistir",
                "eski": "Not: eski kayıt (Arşiv)",
                "yeni": "Not: güncel kayıt (Arşiv)",
            },
        ],
        str(izli),
        str(temiz),
    )

    assert hatalar == []

    izli_doc = Document(str(izli))
    temiz_doc = Document(str(temiz))

    # Paragraf 0: sondaki run bayt bayt korunur, degisen kisma italik bulasmaz.
    izli_p0 = izli_doc.paragraphs[0]._p
    assert len(izli_p0.findall(qn("w:r"))) == 1
    assert etree.tostring(izli_p0.findall(qn("w:r"))[0]) == ozgun_son0
    assert not _italik_mi(izli_p0.find(qn("w:ins")).find(qn("w:r")))

    temiz_p0_runlar = temiz_doc.paragraphs[0]._p.findall(qn("w:r"))
    assert len(temiz_p0_runlar) == 2
    assert etree.tostring(temiz_p0_runlar[1]) == ozgun_son0
    assert not _italik_mi(temiz_p0_runlar[0])

    # Paragraf 1: hem bastaki hem sondaki run korunur.
    izli_p1 = izli_doc.paragraphs[1]._p
    izli_p1_runlar = izli_p1.findall(qn("w:r"))
    assert len(izli_p1_runlar) == 2
    assert etree.tostring(izli_p1_runlar[0]) == ozgun_bas1
    assert etree.tostring(izli_p1_runlar[1]) == ozgun_son1

    temiz_p1_runlar = temiz_doc.paragraphs[1]._p.findall(qn("w:r"))
    assert len(temiz_p1_runlar) == 3
    assert etree.tostring(temiz_p1_runlar[0]) == ozgun_bas1
    assert _run_metin(temiz_p1_runlar[1]) == " güncel kayıt "
    assert not _koyu_mu(temiz_p1_runlar[1]) and not _italik_mi(temiz_p1_runlar[1])
    assert etree.tostring(temiz_p1_runlar[2]) == ozgun_son1

    _kabul_ret_dogrula(kaynak, izli, temiz)


def test_saf_ekleme_ve_saf_silme(tmp_path: Path):
    doc = Document()

    # 0: Ortada saf ekleme (soldaki run bicimi alinir, w:del yazilmaz).
    p0 = doc.add_paragraph()
    r0_a = p0.add_run("KuzeyBulut ")
    r0_a.bold = True
    r0_b = p0.add_run("kuralı.")
    r0_b.italic = True

    # 1: Basta saf ekleme (soldaki run yok, sagdaki run bicimi alinir, w:del yazilmaz).
    p1 = doc.add_paragraph()
    r1_a = p1.add_run("Kural uygulanır.")
    r1_a.italic = True

    # 2: Saf silme (aradaki yeni metin bos, w:ins yazilmaz).
    p2 = doc.add_paragraph()
    r2_a = p2.add_run("KuzeyBulut ")
    r2_a.bold = True
    p2.add_run("eski ")
    r2_c = p2.add_run("kuralı.")
    r2_c.italic = True

    kaynak = _kaydet(doc, tmp_path / "saf.docx")
    izli = tmp_path / "izli.docx"
    temiz = tmp_path / "temiz.docx"

    hatalar = dd.uygula(
        str(kaynak),
        [
            {"no": 1, "islem": "degistir", "eski": "KuzeyBulut kuralı.", "yeni": "KuzeyBulut güncel kuralı."},
            {"no": 2, "islem": "degistir", "eski": "Kural uygulanır.", "yeni": "Önemli: Kural uygulanır."},
            {"no": 3, "islem": "degistir", "eski": "KuzeyBulut eski kuralı.", "yeni": "KuzeyBulut kuralı."},
        ],
        str(izli),
        str(temiz),
    )

    assert hatalar == []
    izli_doc = Document(str(izli))
    temiz_doc = Document(str(temiz))

    # p0: w:del yok, w:ins koyu (soldaki run)
    ip0 = izli_doc.paragraphs[0]._p
    assert ip0.findall(qn("w:del")) == []
    assert len(ip0.findall(qn("w:ins"))) == 1
    assert _run_metin(ip0.find(qn("w:ins")).find(qn("w:r"))) == "güncel "
    assert _koyu_mu(ip0.find(qn("w:ins")).find(qn("w:r")))
    tp0_runlar = temiz_doc.paragraphs[0]._p.findall(qn("w:r"))
    assert [_run_metin(r) for r in tp0_runlar] == ["KuzeyBulut ", "güncel ", "kuralı."]
    assert _koyu_mu(tp0_runlar[1]) and _italik_mi(tp0_runlar[2])

    # p1: w:del yok, w:ins italik (sagdaki run)
    ip1 = izli_doc.paragraphs[1]._p
    assert ip1.findall(qn("w:del")) == []
    assert len(ip1.findall(qn("w:ins"))) == 1
    assert _run_metin(ip1.find(qn("w:ins")).find(qn("w:r"))) == "Önemli: "
    assert _italik_mi(ip1.find(qn("w:ins")).find(qn("w:r")))
    tp1_runlar = temiz_doc.paragraphs[1]._p.findall(qn("w:r"))
    assert [_run_metin(r) for r in tp1_runlar] == ["Önemli: ", "Kural uygulanır."]
    assert _italik_mi(tp1_runlar[0])

    # p2: w:ins yok, yalniz ortadaki run w:del icinde
    ip2 = izli_doc.paragraphs[2]._p
    assert ip2.findall(qn("w:ins")) == []
    assert len(ip2.findall(qn("w:del"))) == 1
    assert "".join(t.text or "" for t in ip2.find(qn("w:del")).iter(qn("w:delText"))) == "eski "
    tp2_runlar = temiz_doc.paragraphs[2]._p.findall(qn("w:r"))
    assert [_run_metin(r) for r in tp2_runlar] == ["KuzeyBulut ", "kuralı."]

    _kabul_ret_dogrula(kaynak, izli, temiz)


def test_tekrarli_harflerde_bas_son_binmez(tmp_path: Path):
    doc = Document()
    doc.add_heading("1. Birinci", level=1)
    p0 = doc.add_paragraph()
    p0.add_run("a")
    p0.add_run("a")
    p0.add_run("a")

    doc.add_heading("2. İkinci", level=1)
    p1 = doc.add_paragraph()
    p1.add_run("a")
    p1.add_run("aa")

    p2 = doc.add_paragraph()
    p2.add_run("b")
    p2.add_run("b")

    kaynak = _kaydet(doc, tmp_path / "tekrarli.docx")
    izli = tmp_path / "izli.docx"
    temiz = tmp_path / "temiz.docx"

    hatalar = dd.uygula(
        str(kaynak),
        [
            {"no": 1, "islem": "degistir", "bolum": "1. Birinci", "eski": "aaa", "yeni": "aa"},
            {"no": 2, "islem": "degistir", "bolum": "2. İkinci", "eski": "aaa", "yeni": "aa"},
            {"no": 3, "islem": "degistir", "bolum": "2. İkinci", "eski": "bb", "yeni": "bbb"},
        ],
        str(izli),
        str(temiz),
    )

    assert hatalar == []
    izli_doc = Document(str(izli))
    temiz_doc = Document(str(temiz))

    # p0: "a"+"a" korunur, ucuncu "a" silinir, w:ins yok.
    assert temiz_doc.paragraphs[1].text == "aa"
    ip0 = izli_doc.paragraphs[1]._p
    assert len(ip0.findall(qn("w:r"))) == 2
    assert len(ip0.findall(qn("w:del"))) == 1
    assert ip0.findall(qn("w:ins")) == []

    # p1: ilk "a" korunur, "aa" silinir, "a" eklenir.
    assert temiz_doc.paragraphs[3].text == "aa"
    ip1 = izli_doc.paragraphs[3]._p
    assert len(ip1.findall(qn("w:r"))) == 1
    assert "".join(t.text or "" for t in ip1.find(qn("w:del")).iter(qn("w:delText"))) == "aa"
    assert _run_metin(ip1.find(qn("w:ins")).find(qn("w:r"))) == "a"

    # p2: "bb" -> "bbb" saf ekleme, w:del yok.
    assert temiz_doc.paragraphs[4].text == "bbb"
    ip2 = izli_doc.paragraphs[4]._p
    assert ip2.findall(qn("w:del")) == []
    assert _run_metin(ip2.find(qn("w:ins")).find(qn("w:r"))) == "b"

    _kabul_ret_dogrula(kaynak, izli, temiz)


def test_baskin_bicim_secilir(tmp_path: Path):
    doc = Document()

    # 0: En uzun silinen run (italik) secilir.
    p0 = doc.add_paragraph()
    r0_a = p0.add_run("Not:")
    r0_a.bold = True
    r0_b = p0.add_run(" bu uzun açıklama metnidir.")
    r0_b.italic = True
    r0_c = p0.add_run(" (ek)")
    r0_c.underline = True

    # 1: Esit uzunlukta ilk run (koyu) secilir.
    p1 = doc.add_paragraph()
    r1_a = p1.add_run("Alfa")
    r1_a.bold = True
    r1_b = p1.add_run("Beta")
    r1_b.italic = True

    # 2: En uzun silinen run bicimsizse yeni run da bicimsiz olur.
    p2 = doc.add_paragraph()
    r2_a = p2.add_run("Uyarı:")
    r2_a.bold = True
    p2.add_run(" uzun düz gövde metni.")

    kaynak = _kaydet(doc, tmp_path / "baskin.docx")
    izli = tmp_path / "izli.docx"
    temiz = tmp_path / "temiz.docx"

    hatalar = dd.uygula(
        str(kaynak),
        [
            {"no": 1, "islem": "degistir", "eski": "Not: bu uzun açıklama metnidir. (ek)", "yeni": "Tamamen yeni metin."},
            {"no": 2, "islem": "degistir", "eski": "AlfaBeta", "yeni": "Gama"},
            {"no": 3, "islem": "degistir", "eski": "Uyarı: uzun düz gövde metni.", "yeni": "Düz yeni metin."},
        ],
        str(izli),
        str(temiz),
    )

    assert hatalar == []
    izli_doc = Document(str(izli))
    temiz_doc = Document(str(temiz))

    for p_r in (
        izli_doc.paragraphs[0]._p.find(qn("w:ins")).find(qn("w:r")),
        temiz_doc.paragraphs[0]._p.find(qn("w:r")),
    ):
        assert _italik_mi(p_r) and not _koyu_mu(p_r)

    for p_r in (
        izli_doc.paragraphs[1]._p.find(qn("w:ins")).find(qn("w:r")),
        temiz_doc.paragraphs[1]._p.find(qn("w:r")),
    ):
        assert _koyu_mu(p_r) and not _italik_mi(p_r)

    for p_r in (
        izli_doc.paragraphs[2]._p.find(qn("w:ins")).find(qn("w:r")),
        temiz_doc.paragraphs[2]._p.find(qn("w:r")),
    ):
        assert p_r.find(qn("w:rPr")) is None

    _kabul_ret_dogrula(kaynak, izli, temiz)


def test_ayni_metin_reddedilir(tmp_path: Path):
    doc = Document()
    doc.add_paragraph("KuzeyBulut değişmeyen kural.")
    doc.add_paragraph("KuzeyBulut’un\u00a0kuralı.")
    tbl = doc.add_table(rows=1, cols=2)
    tbl.cell(0, 0).text = "Rol"
    tbl.cell(0, 1).text = "30 gün"

    kaynak = _kaydet(doc, tmp_path / "ayni.docx")
    izli = tmp_path / "izli.docx"
    temiz = tmp_path / "temiz.docx"

    hatalar = dd.uygula(
        str(kaynak),
        [
            {"no": 1, "islem": "degistir", "eski": "KuzeyBulut değişmeyen kural.", "yeni": "KuzeyBulut değişmeyen kural."},
            {"no": 2, "islem": "degistir", "eski": ["Rol", "30 gün"], "yeni": ["Rol", "30 gün"]},
        ],
        str(izli),
        str(temiz),
    )

    assert len(hatalar) == 2
    assert all("değişiklik yok" in h.lower() for h in hatalar)
    assert not izli.exists() and not temiz.exists()

    # Ham metin farki (kivrik tirnak / bolunmez bosluk) fark sayilir ve uygulanir.
    izli2 = tmp_path / "izli2.docx"
    temiz2 = tmp_path / "temiz2.docx"
    hatalar2 = dd.uygula(
        str(kaynak),
        [{"no": 3, "islem": "degistir", "eski": "KuzeyBulut'un kuralı.", "yeni": "KuzeyBulut'un kuralı."}],
        str(izli2),
        str(temiz2),
    )
    assert hatalar2 == []
    assert Document(str(temiz2)).paragraphs[1].text == "KuzeyBulut'un kuralı."
    _kabul_ret_dogrula(kaynak, izli2, temiz2)


def test_hucrede_karisik_bicim(tmp_path: Path):
    doc = Document()
    tbl = doc.add_table(rows=2, cols=2)
    tbl.cell(0, 0).text = "Alan"
    tbl.cell(0, 1).text = "Açıklama"
    tbl.cell(1, 0).text = "KuzeyBulut"
    p_h = tbl.cell(1, 1).paragraphs[0]
    r_etiket = p_h.add_run("Kapsam:")
    r_etiket.bold = True
    p_h.add_run(" Eski şube listesi.")

    kaynak = _kaydet(doc, tmp_path / "hucre_karisik.docx")
    ozgun_tr = Document(str(kaynak)).tables[0].rows[1]._tr
    ozgun_tc0_xml = etree.tostring(ozgun_tr.findall(qn("w:tc"))[0])
    ozgun_etiket_xml = etree.tostring(ozgun_tr.findall(qn("w:tc"))[1].find(qn("w:p")).findall(qn("w:r"))[0])

    izli = tmp_path / "izli.docx"
    temiz = tmp_path / "temiz.docx"
    hatalar = dd.uygula(
        str(kaynak),
        [{
            "no": 1,
            "islem": "degistir",
            "eski": ["KuzeyBulut", "Kapsam: Eski şube listesi."],
            "yeni": ["KuzeyBulut", "Kapsam: Güncel şube listesi."],
        }],
        str(izli),
        str(temiz),
    )

    assert hatalar == []

    izli_tr = Document(str(izli)).tables[0].rows[1]._tr
    temiz_tr = Document(str(temiz)).tables[0].rows[1]._tr
    assert etree.tostring(izli_tr.findall(qn("w:tc"))[0]) == ozgun_tc0_xml
    assert etree.tostring(temiz_tr.findall(qn("w:tc"))[0]) == ozgun_tc0_xml

    izli_p = izli_tr.findall(qn("w:tc"))[1].find(qn("w:p"))
    assert len(izli_p.findall(qn("w:r"))) == 1
    assert etree.tostring(izli_p.findall(qn("w:r"))[0]) == ozgun_etiket_xml
    assert _koyu_mu(izli_p.findall(qn("w:r"))[0])
    izli_yeni_r = izli_p.find(qn("w:ins")).find(qn("w:r"))
    assert _run_metin(izli_yeni_r) == " Güncel şube listesi."
    assert not _koyu_mu(izli_yeni_r)

    temiz_runlar = temiz_tr.findall(qn("w:tc"))[1].find(qn("w:p")).findall(qn("w:r"))
    assert len(temiz_runlar) == 2
    assert etree.tostring(temiz_runlar[0]) == ozgun_etiket_xml
    assert _koyu_mu(temiz_runlar[0])
    assert _run_metin(temiz_runlar[1]) == " Güncel şube listesi."
    assert not _koyu_mu(temiz_runlar[1])

    _kabul_ret_dogrula(kaynak, izli, temiz)


def test_basliktan_sonra_eklenen_govde_bicimi(tmp_path: Path):
    doc = Document()
    govde_stili = doc.styles.add_style("GovdeStili", WD_STYLE_TYPE.PARAGRAPH)

    # Bolum 1: baslik -> numarali madde -> numarasiz govde paragrafi (stil, aralik, sectPr, run bicimi)
    doc.add_heading("1. Amaç", level=1)
    p_num1 = doc.add_paragraph()
    num_pr1 = OxmlElement("w:numPr")
    ilvl1 = OxmlElement("w:ilvl")
    ilvl1.set(qn("w:val"), "0")
    num_id1 = OxmlElement("w:numId")
    num_id1.set(qn("w:val"), "1")
    num_pr1.append(ilvl1)
    num_pr1.append(num_id1)
    p_num1._p.get_or_add_pPr().append(num_pr1)
    r_num1 = p_num1.add_run("Numaralı ilk madde.")
    r_num1.bold = True

    p_govde = doc.add_paragraph(style=govde_stili)
    p_govde.paragraph_format.space_before = Pt(4)
    p_govde.paragraph_format.space_after = Pt(8)
    p_govde._p.get_or_add_pPr().append(OxmlElement("w:sectPr"))
    r_govde = p_govde.add_run("KuzeyBulut gövde metni.")
    r_govde.font.name = "Calibri"
    r_govde.font.size = Pt(10)
    r_govde.font.color.rgb = RGBColor(0x22, 0x33, 0x44)

    # Bolum 2: yalniz numarali paragraf var; baska bolumun govdesi alinmamali.
    doc.add_heading("2. Kapsam", level=1)
    p_num2 = doc.add_paragraph()
    num_pr2 = OxmlElement("w:numPr")
    ilvl2 = OxmlElement("w:ilvl")
    ilvl2.set(qn("w:val"), "0")
    num_id2 = OxmlElement("w:numId")
    num_id2.set(qn("w:val"), "1")
    num_pr2.append(ilvl2)
    num_pr2.append(num_id2)
    p_num2._p.get_or_add_pPr().append(num_pr2)
    p_num2.add_run("Yalnız numaralı kapsam.")

    doc.add_heading("3. Sonuç", level=1)
    p_baska = doc.add_paragraph(style=govde_stili)
    r_baska = p_baska.add_run("Üçüncü bölüm gövdesi.")
    r_baska.font.size = Pt(12)

    kaynak = _kaydet(doc, tmp_path / "baslik_ekle.docx")
    ozgun_govde_p = Document(str(kaynak)).paragraphs[2]._p
    ozgun_spacing_xml = etree.tostring(ozgun_govde_p.find(qn("w:pPr")).find(qn("w:spacing")))
    ozgun_rpr_xml = etree.tostring(ozgun_govde_p.find(qn("w:r")).find(qn("w:rPr")))

    izli = tmp_path / "izli.docx"
    temiz = tmp_path / "temiz.docx"
    hatalar = dd.uygula(
        str(kaynak),
        [
            {"no": 1, "islem": "ekle", "eski": "1. Amaç", "yeni": "Amaç giriş cümlesi."},
            {"no": 2, "islem": "ekle", "eski": "2. Kapsam", "yeni": "Kapsam giriş cümlesi."},
        ],
        str(izli),
        str(temiz),
    )

    assert hatalar == []
    izli_doc = Document(str(izli))
    temiz_doc = Document(str(temiz))

    # Bolum 1'de eklenen paragraf (indeks 1): govde stili, aralik ve run bicimini alir; sectPr/numPr yok.
    for ek_p, izli_mi in ((izli_doc.paragraphs[1]._p, True), (temiz_doc.paragraphs[1]._p, False)):
        ppr = ek_p.find(qn("w:pPr"))
        assert ppr is not None
        assert ppr.find(qn("w:pStyle")).get(qn("w:val")) == govde_stili.style_id
        assert etree.tostring(ppr.find(qn("w:spacing"))) == ozgun_spacing_xml
        assert ppr.find(qn("w:sectPr")) is None
        assert ppr.find(qn("w:numPr")) is None
        yeni_r = ek_p.find(qn("w:ins")).find(qn("w:r")) if izli_mi else ek_p.find(qn("w:r"))
        assert etree.tostring(yeni_r.find(qn("w:rPr"))) == ozgun_rpr_xml

    # Bolum 2'de eklenen paragraf (indeks 5): uygun govde yok, bugunku davranis (duz paragraf).
    temiz_ek2 = temiz_doc.paragraphs[5]._p
    assert temiz_ek2.find(qn("w:pPr")) is None
    assert temiz_ek2.find(qn("w:r")).find(qn("w:rPr")) is None

    izli_ek2 = izli_doc.paragraphs[5]._p
    izli_ek2_ppr = izli_ek2.find(qn("w:pPr"))
    assert izli_ek2_ppr.find(qn("w:pStyle")) is None
    assert izli_ek2_ppr.find(qn("w:spacing")) is None
    assert izli_ek2.find(qn("w:ins")).find(qn("w:r")).find(qn("w:rPr")) is None

    _kabul_ret_dogrula(kaynak, izli, temiz)


def test_simge_ve_denklem_reddedilir(tmp_path: Path):
    math_ns = "http://schemas.openxmlformats.org/officeDocument/2006/math"
    doc = Document()

    p_sym = doc.add_paragraph("KuzeyBulut onay işareti ")
    r_sym = OxmlElement("w:r")
    sym = OxmlElement("w:sym")
    sym.set(qn("w:font"), "Wingdings")
    sym.set(qn("w:char"), "F0FC")
    r_sym.append(sym)
    p_sym._p.append(r_sym)

    p_math = doc.add_paragraph("KuzeyBulut formülü: ")
    omath = etree.Element(f"{{{math_ns}}}oMath", nsmap={"m": math_ns})
    mr = etree.SubElement(omath, f"{{{math_ns}}}r")
    mt = etree.SubElement(mr, f"{{{math_ns}}}t")
    mt.text = "x+1"
    p_math._p.append(omath)

    kaynak = _kaydet(doc, tmp_path / "simge_denklem.docx")
    izli_ret = tmp_path / "izli_ret.docx"
    temiz_ret = tmp_path / "temiz_ret.docx"

    hatalar = dd.uygula(
        str(kaynak),
        [
            {"no": 1, "islem": "degistir", "eski": "KuzeyBulut onay işareti", "yeni": "Düz metin."},
            {"no": 2, "islem": "sil", "eski": "KuzeyBulut onay işareti"},
            {"no": 3, "islem": "degistir", "eski": "KuzeyBulut formülü:", "yeni": "Düz formül."},
            {"no": 4, "islem": "sil", "eski": "KuzeyBulut formülü:"},
        ],
        str(izli_ret),
        str(temiz_ret),
    )

    assert len(hatalar) == 4
    assert "simge" in hatalar[0].lower()
    assert "simge" in hatalar[1].lower()
    assert "denklem" in hatalar[2].lower()
    assert "denklem" in hatalar[3].lower()
    assert not izli_ret.exists() and not temiz_ret.exists()

    # Ardina ekleme (ekle) serbesttir ve kabul/ret tutarlidir.
    izli_ek = tmp_path / "izli_ek.docx"
    temiz_ek = tmp_path / "temiz_ek.docx"
    hatalar_ek = dd.uygula(
        str(kaynak),
        [{"no": 5, "islem": "ekle", "eski": "KuzeyBulut formülü:", "yeni": "Formül açıklaması."}],
        str(izli_ek),
        str(temiz_ek),
    )
    assert hatalar_ek == []
    _kabul_ret_dogrula(kaynak, izli_ek, temiz_ek)
