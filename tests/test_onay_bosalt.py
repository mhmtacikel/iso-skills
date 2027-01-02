"""docx_duzelt.py onay alanlari, revizyon numarasi ve revize_et testleri."""
from __future__ import annotations

import hashlib
from pathlib import Path

import pytest
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from lxml import etree

import docx_duzelt as dd
import hafiza
from conftest import png
from ys_docx import Kimlik, standart_belge


def _kaydet(doc: Document, yol: Path) -> Path:
    doc.save(str(yol))
    return yol


def _sha256(yol: Path) -> str:
    return hashlib.sha256(yol.read_bytes()).hexdigest()


def _sayfa_alani_ekle(paragraf, kod: str = "PAGE", onbellek: str = "1") -> None:
    for tip in ("begin", "separate", "end"):
        if tip == "separate":
            ri = OxmlElement("w:r")
            it = OxmlElement("w:instrText")
            it.set(dd.XML_SPACE, "preserve")
            it.text = f" {kod} "
            ri.append(it)
            paragraf._p.append(ri)
        rf = OxmlElement("w:r")
        fc = OxmlElement("w:fldChar")
        fc.set(qn("w:fldCharType"), tip)
        rf.append(fc)
        paragraf._p.append(rf)
        if tip == "separate" and onbellek:
            rt = OxmlElement("w:r")
            tt = OxmlElement("w:t")
            tt.text = onbellek
            rt.append(tt)
            paragraf._p.append(rt)


def _metin_kutusu_ekle(paragraf, satirlar: list[str]) -> None:
    pict = OxmlElement("w:pict")
    shape = etree.SubElement(pict, "{urn:schemas-microsoft-com:vml}shape")
    textbox = etree.SubElement(shape, "{urn:schemas-microsoft-com:vml}textbox")
    txbx = OxmlElement("w:txbxContent")
    for metin in satirlar:
        p = OxmlElement("w:p")
        r = OxmlElement("w:r")
        t = OxmlElement("w:t")
        t.text = metin
        r.append(t)
        p.append(r)
        txbx.append(p)
    textbox.append(txbx)
    run = OxmlElement("w:r")
    run.append(pict)
    paragraf._p.append(run)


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


def _reddet(doc: Document) -> list[tuple[str, str | tuple[str, ...]]]:
    """Izli kopyanin govdesinde Word'un 'Tumunu reddet' sonucunu hesaplar."""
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


@pytest.mark.parametrize(
    ("girdi", "beklenen"),
    [
        ("02", "03"),
        ("2", "3"),
        ("09", "10"),
        ("99", "100"),
        ("00", "01"),
        ("Rev.3", "Rev.4"),
        ("Rev. 03", "Rev. 04"),
        ("B", "C"),
        ("Rev.B", "Rev.C"),
        ("Rev. B", "Rev. C"),
        ("1.2", None),
        ("Z", None),
        ("Rev.Z", None),
        ("", None),
        ("-", None),
        ("Rev", None),
        ("Rev.", None),
    ],
)
def test_revizyon_arttir_ornekleri(girdi: str, beklenen: str | None):
    assert dd.revizyon_arttir(girdi) == beklenen


def test_antet_ve_kapak_alanlari():
    doc = Document()
    sec = doc.sections[0]
    sec.different_first_page_header_footer = True

    # Varsayilan ust bilgi: tablo + bicim korumasi (Rev. 02 -> Rev. 03)
    htbl = sec.header.add_table(rows=2, cols=4, width=Cm(16.0))
    htbl.cell(0, 0).text = "Doküman No"
    htbl.cell(0, 1).text = "PR-04"
    htbl.cell(0, 2).text = "REVİZYON NO:"
    htbl.cell(0, 3).text = "Rev. 02"
    htbl.cell(1, 0).text = "Yayın Tarihi"
    htbl.cell(1, 1).text = "01.01.2020"
    htbl.cell(1, 2).text = "YURURLUK TARIHI"
    htbl.cell(1, 3).text = "15.03.2022"

    # Ilk sayfa ve cift sayfa ust bilgileri
    sec.first_page_header.paragraphs[0].text = "Rev. No: 02"
    sec.even_page_header.paragraphs[0].text = "Revizyon: 02 | Rev. Tarihi: 15.03.2022"

    # Kapak tablosu
    kapak = doc.add_table(rows=7, cols=2)
    satirlar = [
        ("İlk Yayın Tarihi", "01.01.2020"),
        ("Revizyon Tarihi", "15.03.2022"),
        ("Onay Tarihi", "16.03.2022"),
        ("Onaylanma Tarihi:", "17.03.2022"),
        ("DOKUMAN DURUMU:", "Yürürlükte"),
        ("Durum", "Onaylı"),
        ("Onaylayan", "Genel Müdür"),
    ]
    for i, (k, v) in enumerate(satirlar):
        kapak.cell(i, 0).text = k
        kapak.cell(i, 1).text = v

    elle = dd.onay_bosalt(doc, "03", "Kapsam güncellendi.")

    assert elle == []
    assert htbl.cell(0, 3).text == "Rev. 03"
    assert htbl.cell(1, 1).text == "01.01.2020"
    assert htbl.cell(1, 3).text == ""
    assert sec.first_page_header.paragraphs[0].text == "Rev. No: 03"
    assert sec.even_page_header.paragraphs[0].text == "Revizyon: 03 | Rev. Tarihi:"

    assert kapak.cell(0, 1).text == "01.01.2020"
    assert kapak.cell(1, 1).text == ""
    assert kapak.cell(2, 1).text == ""
    assert kapak.cell(3, 1).text == ""
    assert kapak.cell(4, 1).text == "Taslak"
    assert kapak.cell(5, 1).text == "Taslak"
    assert kapak.cell(6, 1).text == "Genel Müdür"


def test_sagdaki_ve_alttaki_hucre_ve_birlesik_hucre():
    doc = Document()

    # Ust satirda yan yana etiketler -> sagdaki hucre baska etiket, deger altta
    t_ust = doc.add_table(rows=2, cols=3)
    t_ust.cell(0, 0).text = "Doküman No"
    t_ust.cell(0, 1).text = "Rev. No"
    t_ust.cell(0, 2).text = "Rev. Tarihi"
    t_ust.cell(1, 0).text = "PR-04"
    t_ust.cell(1, 1).text = "02"
    t_ust.cell(1, 2).text = "15.03.2022"

    # Yatay birlesik etiket + birlesik deger hucreleri
    t_imza = doc.add_table(rows=3, cols=2)
    t_imza.cell(0, 0).text = "Hazırlayan"
    t_imza.cell(0, 1).text = "Kontrol Eden"
    t_imza.cell(1, 0).text = "Ayşe Yılmaz"
    t_imza.cell(1, 1).text = "Kalite Müdürü"
    birlesik = t_imza.cell(2, 0).merge(t_imza.cell(2, 1))
    birlesik.text = "A.Y."

    elle = dd.onay_bosalt(doc, "03", "Güncelleme.")

    assert t_ust.cell(0, 2).text == "Rev. Tarihi"
    assert t_ust.cell(1, 1).text == "03"
    assert t_ust.cell(1, 2).text == ""
    assert t_imza.cell(1, 0).text == ""
    assert t_imza.cell(1, 1).text == "Kalite Müdürü"
    # Birlesik hucre iki kez islenmez ve tek elle isi uretir
    assert t_imza.cell(2, 0).text == "A.Y."
    assert len(elle) == 1
    assert "A.Y." not in elle[0]


def test_hazirlayan_unvani_kalir_adi_silinir():
    assert hafiza._kisi_adi_mi("Ayşe Yılmaz", birim=True)
    assert not hafiza._kisi_adi_mi("Kalite Müdürü", birim=True)

    doc = Document()
    doc.sections[0].header.paragraphs[0].text = "Revizyon No: 02"

    tbl = doc.add_table(rows=7, cols=2)
    satirlar = [
        ("Hazırlayan", "Ayşe Yılmaz"),
        ("Kontrol Eden", "Kalite Müdürü"),
        ("Gözden Geçiren", "Ayşe Yılmaz - Bilgi Güvenliği Sorumlusu"),
        ("Onaylayan", "Genel Müdür (Fatma Kaya)"),
        ("Ad Soyad", "Mehmet Demir"),
        ("Onay", "Üst Yönetim"),
        ("Adı Soyadı", "Ahmet"),
    ]
    for i, (k, v) in enumerate(satirlar):
        tbl.cell(i, 0).text = k
        tbl.cell(i, 1).text = v

    # Cok paragrafli hucre: ad + unvan + tarih bir arada
    t_cok = doc.add_table(rows=2, cols=1)
    t_cok.cell(0, 0).text = "Hazırlayan"
    c = t_cok.cell(1, 0)
    c.paragraphs[0].text = "Ayşe Yılmaz"
    c.add_paragraph("Kalite Sorumlusu")
    c.add_paragraph("15.03.2022")

    elle = dd.onay_bosalt(doc, "03", "Güncelleme.")

    assert tbl.cell(0, 1).text == ""
    assert tbl.cell(1, 1).text == "Kalite Müdürü"
    assert tbl.cell(2, 1).text == "Bilgi Güvenliği Sorumlusu"
    assert tbl.cell(3, 1).text == "Genel Müdür"
    assert tbl.cell(4, 1).text == ""
    assert tbl.cell(5, 1).text == "Üst Yönetim"
    # Ayirt edilemeyen tek sozcuklu hucre degismez, elle isi olur, kisi adi iletide gecmez
    assert tbl.cell(6, 1).text == "Ahmet"
    assert t_cok.cell(1, 0).text == "Kalite Sorumlusu"
    assert len(elle) == 1
    assert "ayırt edilemedi" in elle[0].lower()
    assert all(ad not in " ".join(elle) for ad in ("Ayşe", "Yılmaz", "Mehmet", "Demir", "Fatma", "Kaya", "Ahmet"))


def test_altbilgi_kod_rev_tarih_bicimi():
    doc = Document()
    ftr_p = doc.sections[0].footer.paragraphs[0]
    ftr_p.add_run("PR-04/")
    ftr_p.add_run("02")
    ftr_p.add_run("/15.03.2022\tSayfa ")
    _sayfa_alani_ekle(ftr_p, "PAGE", "1")
    ftr_p.add_run(" / ")
    _sayfa_alani_ekle(ftr_p, "NUMPAGES", "5")

    tbl = doc.add_table(rows=1, cols=2)
    tbl.cell(0, 0).text = "Onaylayan"
    tbl.cell(0, 1).text = "Genel Müdür"

    elle = dd.onay_bosalt(doc, "03", "Altbilgi testi.")

    assert elle == []
    metin = dd._paragraf_metni(ftr_p._p)
    assert "PR-04/03\tSayfa " in metin
    assert "15.03.2022" not in metin
    instrlar = [el.text.strip() for el in ftr_p._p.iter(qn("w:instrText")) if el.text]
    assert instrlar == ["PAGE", "NUMPAGES"]


def test_revizyon_tarihcesi_tablosu():
    doc = Document()
    doc.sections[0].header.paragraphs[0].text = "Rev. No: 02"

    t_rev = doc.add_table(rows=2, cols=4)
    for i, baslik in enumerate(["Rev. No", "Tarih", "Değişiklik Açıklaması", "Yapan"]):
        t_rev.cell(0, i).text = baslik
    eski_satir = ["02", "15.03.2022", "Önceki güncelleme", "Ayşe Yılmaz"]
    for i, deger in enumerate(eski_satir):
        p = t_rev.cell(1, i).paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(deger)
        r.italic = True
        r.font.size = Pt(9)

    eski_satir_xml = etree.tostring(t_rev.rows[1]._tr)

    t_onay = doc.add_table(rows=1, cols=2)
    t_onay.cell(0, 0).text = "Onaylayan"
    t_onay.cell(0, 1).text = "Genel Müdür"

    elle = dd.onay_bosalt(doc, "03", "Tedarikçi ölçütü eklendi.")

    assert elle == []
    assert len(t_rev.rows) == 3
    # Eski satir hic degismez (XML bayt bayt ayni; eski tarih ve yapan kalir)
    assert etree.tostring(t_rev.rows[1]._tr) == eski_satir_xml
    # Yeni satir: no = yeni_revizyon, tarih bos, aciklama, obur sutun bos
    assert [c.text for c in t_rev.rows[2].cells] == ["03", "", "Tedarikçi ölçütü eklendi.", ""]
    # Son satirin bicimi korunur
    yeni_p = t_rev.rows[2].cells[0].paragraphs[0]
    assert yeni_p.alignment == WD_ALIGN_PARAGRAPH.CENTER
    assert yeni_p.runs[0].italic is True
    assert yeni_p.runs[0].font.size == Pt(9)


def test_resim_imza_elle_yapilacak(tmp_path: Path):
    doc = Document()
    logo_yol = png(tmp_path, 8, 8, "kuzeybulut_logo.png")
    imza_yol = png(tmp_path, 12, 6, "imza.png")

    # Ust bilgideki logo imza hucresi disindadir: bulgu sayilmaz
    htbl = doc.sections[0].header.add_table(rows=1, cols=2, width=Cm(16.0))
    htbl.cell(0, 0).paragraphs[0].add_run().add_picture(logo_yol, width=Cm(1.5))
    htbl.cell(0, 1).text = "Rev. No: 02"

    # Onay tablosunda resim imza
    t_onay = doc.add_table(rows=2, cols=2)
    t_onay.cell(0, 0).text = "Hazırlayan"
    t_onay.cell(0, 1).text = "Onaylayan"
    t_onay.cell(1, 0).text = "Kalite Sorumlusu"
    t_onay.cell(1, 1).paragraphs[0].add_run().add_picture(imza_yol, width=Cm(2.0))

    # w:sigLine ve o:signatureline
    p_sig1 = doc.add_paragraph()
    p_sig1._p.append(OxmlElement("w:sigLine"))
    p_sig2 = doc.add_paragraph()
    pict = OxmlElement("w:pict")
    shape = etree.SubElement(pict, "{urn:schemas-microsoft-com:vml}shape")
    etree.SubElement(shape, "{urn:schemas-microsoft-com:office:office}signatureline")
    r_sig = OxmlElement("w:r")
    r_sig.append(pict)
    p_sig2._p.append(r_sig)

    elle = dd.onay_bosalt(doc, "03", "İmza testi.")

    # Resim imza silinmemis olmali
    assert list(t_onay.cell(1, 1)._tc.iter(qn("w:drawing")))
    assert any("Onaylayan" in e and "resim imza" in e and "kaldırın" in e for e in elle)
    assert any("imza satırı" in e and "resim imza" in e for e in elle)
    # Logo icin bulgu uretilmez
    assert not any("logo" in e.lower() for e in elle)


def test_metin_kutusu_elle_yapilacak():
    doc = Document()
    _metin_kutusu_ekle(
        doc.sections[0].header.paragraphs[0],
        ["Revizyon No: 02", "Onaylayan: Ayşe Yılmaz"],
    )

    elle = dd.onay_bosalt(doc, "03", "Metin kutusu testi.")

    txbx_metin = [
        dd._paragraf_metni(p)
        for txbx in doc.sections[0].header._element.iter(qn("w:txbxContent"))
        for p in txbx.iter(qn("w:p"))
    ]
    # Metin kutusu icindeki deger degistirilmez
    assert txbx_metin == ["Revizyon No: 02", "Onaylayan: Ayşe Yılmaz"]
    assert any("metin kutusu" in e.lower() and "Revizyon No" in e for e in elle)
    assert any("metin kutusu" in e.lower() and "Onaylayan" in e for e in elle)
    assert all("Ayşe" not in e and "Yılmaz" not in e for e in elle)


def test_etiket_bulunamayinca_elle_ve_yinelenmeme():
    doc_bos = Document()
    doc_bos.add_paragraph("Yalnız gövde metni.")
    elle_bos = dd.onay_bosalt(doc_bos, "03", "Açıklama.")
    assert len(elle_bos) == 2
    assert any("revizyon no" in e.lower() for e in elle_bos)
    assert any("onay alanı" in e.lower() for e in elle_bos)

    # Sadece revizyon no varsa yalniz onay alani elle isi doner
    doc_rev = Document()
    doc_rev.sections[0].header.paragraphs[0].text = "Rev. No: 02"
    elle_rev = dd.onay_bosalt(doc_rev, "03", "Açıklama.")
    assert len(elle_rev) == 1
    assert "onay alanı" in elle_rev[0].lower()

    # Sadece onay alani varsa yalniz revizyon no elle isi doner
    doc_onay = Document()
    t = doc_onay.add_table(rows=1, cols=2)
    t.cell(0, 0).text = "Onaylayan"
    t.cell(0, 1).text = "Genel Müdür"
    elle_onay = dd.onay_bosalt(doc_onay, "03", "Açıklama.")
    assert len(elle_onay) == 1
    assert "revizyon no" in elle_onay[0].lower()


def test_bicim_ve_alan_kodu_korunur():
    doc = Document()
    tbl = doc.add_table(rows=3, cols=2)

    # 1. Paragraf ve ilk run bicimi korunur
    tbl.cell(0, 0).text = "Revizyon No"
    p_rev = tbl.cell(0, 1).paragraphs[0]
    p_rev.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r_rev = p_rev.add_run("02")
    r_rev.bold = True
    r_rev.font.size = Pt(10)
    r_rev.font.color.rgb = RGBColor(0x1F, 0x4E, 0x79)
    ozgun_ppr = etree.tostring(p_rev._p.find(qn("w:pPr")))
    ozgun_rpr = etree.tostring(r_rev._r.find(qn("w:rPr")))

    # 2. Ayni paragrafta PAGE alani bozulmaz
    p_sayfa = doc.sections[0].header.paragraphs[0]
    p_sayfa.add_run("Rev. No: 02\tSayfa ")
    _sayfa_alani_ekle(p_sayfa, "PAGE", "2")
    tbl.cell(1, 0).text = "Onaylayan"
    tbl.cell(1, 1).text = "Genel Müdür"

    # 3. Alan kodu (DOCPROPERTY) icindeki deger degistirilmez, elle isi olur
    tbl.cell(2, 0).text = "Revizyon Tarihi"
    p_alan = tbl.cell(2, 1).paragraphs[0]
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), " DOCPROPERTY RevDate ")
    rf = OxmlElement("w:r")
    tf = OxmlElement("w:t")
    tf.text = "15.03.2022"
    rf.append(tf)
    fld.append(rf)
    p_alan._p.append(fld)

    elle = dd.onay_bosalt(doc, "03", "Biçim testi.")

    assert tbl.cell(0, 1).text == "03"
    assert etree.tostring(p_rev._p.find(qn("w:pPr"))) == ozgun_ppr
    assert etree.tostring(p_rev._p.findall(qn("w:r"))[0].find(qn("w:rPr"))) == ozgun_rpr
    assert "Rev. No: 03\tSayfa " in dd._paragraf_metni(p_sayfa._p)
    assert any(el.text and "PAGE" in el.text for el in p_sayfa._p.iter(qn("w:instrText")))
    # Alan kodu icindeki tarih bozulmaz ve elle isi uretilir
    assert dd._paragraf_metni(p_alan._p) == "15.03.2022"
    assert any("alan kodu" in e.lower() and "Revizyon Tarihi" in e for e in elle)


def test_kapak_ve_imza_paragraflari():
    doc = Document()
    doc.add_paragraph("Revizyon No: 02")
    doc.add_paragraph("Yürürlük Tarihi: 15.03.2022")
    doc.add_paragraph("Durum: Yürürlükte")
    doc.add_heading("1. Amaç", level=1)
    doc.add_paragraph("Onay: Genel Müdür onayı olmadan tedarikçi listesine ekleme yapılmaz.")
    doc.add_paragraph("Sahip: Kalite Müdürü | Hazırlayan: Ayşe Yılmaz | Onaylayan: Genel Müdür")

    elle = dd.onay_bosalt(doc, "03", "Paragraf testi.")

    assert elle == []
    assert doc.paragraphs[0].text == "Revizyon No: 03"
    assert doc.paragraphs[1].text == "Yürürlük Tarihi:"
    assert doc.paragraphs[2].text == "Durum: Taslak"
    # Govdedeki duz yazi cumlesi bozulmaz
    assert doc.paragraphs[4].text == "Onay: Genel Müdür onayı olmadan tedarikçi listesine ekleme yapılmaz."
    assert doc.paragraphs[5].text == "Sahip: Kalite Müdürü | Hazırlayan: | Onaylayan: Genel Müdür"


def test_ys_docx_belgesinde_calisir(tmp_path: Path):
    logo_yol = png(tmp_path, 16, 8, "kuzeybulut.png")
    kimlik = Kimlik(
        kurulus="KuzeyBulut Yazılım Teknolojileri A.Ş.",
        ad="Doküman Kontrol Prosedürü",
        kod="YS-KY-PR-01",
        sistem="KYS",
        standart="ISO 9001:2015",
        revizyon="00",
        tarih="2026-12-05",
        durum="Yürürlükte",
        hazirlayan="Ayşe Yılmaz - Kalite Sorumlusu",
        kontrol_eden="Kalite Müdürü",
        onaylayan="Genel Müdür",
    )
    belge = standart_belge(
        kimlik,
        [
            ("h1", "1. Amaç"),
            ("p", "Bu prosedür kontrollü dokümanların yönetimini düzenler."),
        ],
        logo=logo_yol,
    )
    yol = Path(belge.kaydet(str(tmp_path / kimlik.dosya_adi())))
    doc = Document(str(yol))

    elle = dd.onay_bosalt(doc, "01", "İç tetkik sıklığı güncellendi.")

    assert elle == []
    # Ust bilgi: Rev. 00 / 2026-12-05 -> Rev. 01
    antet_tbl = doc.sections[0].header.tables[0]
    assert antet_tbl.cell(1, 2).text == "Rev. 01"
    # Alt bilgi PAGE/NUMPAGES korunur
    ftr_instr = [el.text.strip() for el in doc.sections[0].footer._element.iter(qn("w:instrText")) if el.text]
    assert ftr_instr == ["PAGE", "NUMPAGES"]

    # Kapak tablosu
    kapak_sozluk = {r.cells[0].text.strip(): r.cells[1].text.strip() for r in doc.tables[0].rows}
    assert kapak_sozluk["Revizyon No"] == "01"
    assert kapak_sozluk["Yayın / Revizyon Tarihi"] == ""
    assert kapak_sozluk["Durum"] == "Taslak"
    assert kapak_sozluk["Hazırlayan"] == "Kalite Sorumlusu"
    assert kapak_sozluk["Kontrol Eden"] == "Kalite Müdürü"
    assert kapak_sozluk["Onaylayan"] == "Genel Müdür"

    # Revizyon tarihcesi: ilk satir ayni, ikinci satir yeni revizyonla eklendi
    rev_tbl = doc.tables[1]
    assert len(rev_tbl.rows) == 3
    assert [c.text for c in rev_tbl.rows[1].cells] == [
        "00",
        "2026-12-05",
        "İlk yayın",
        "Ayşe Yılmaz - Kalite Sorumlusu",
    ]
    assert [c.text for c in rev_tbl.rows[2].cells] == ["01", "", "İç tetkik sıklığı güncellendi.", ""]


def test_revize_et_hata_varken_dosya_yazmaz(tmp_path: Path):
    doc = Document()
    doc.sections[0].header.paragraphs[0].text = "Rev. No: 02"
    doc.add_paragraph("KuzeyBulut mevcut kuralı.")
    kaynak = _kaydet(doc, tmp_path / "kaynak.docx")
    izli = tmp_path / "izli.docx"
    temiz = tmp_path / "temiz.docx"

    hatalar, elle = dd.revize_et(
        str(kaynak),
        [{"no": 1, "islem": "degistir", "eski": "Belgede olmayan metin.", "yeni": "Yeni."}],
        str(izli),
        str(temiz),
        "03",
        "Güncelleme.",
    )

    assert hatalar
    assert elle == []
    assert not izli.exists()
    assert not temiz.exists()


def test_revize_et_izli_ve_temiz_tumunu_ret(tmp_path: Path):
    doc = Document()
    htbl = doc.sections[0].header.add_table(rows=2, cols=2, width=Cm(16.0))
    htbl.cell(0, 0).text = "Revizyon No"
    htbl.cell(0, 1).text = "02"
    htbl.cell(1, 0).text = "Hazırlayan"
    htbl.cell(1, 1).text = "Ayşe Yılmaz"
    doc.sections[0].footer.paragraphs[0].text = "PR-04/02/15.03.2022"

    doc.add_heading("1. Kapsam", level=1)
    doc.add_paragraph("KuzeyBulut yılda bir kez gözden geçirir.")
    doc.add_paragraph("Silinecek eski madde.")

    kaynak = _kaydet(doc, tmp_path / "kaynak.docx")
    ozgun_ozet = _sha256(kaynak)
    izli = tmp_path / "izli.docx"
    temiz = tmp_path / "temiz.docx"

    hatalar, elle = dd.revize_et(
        str(kaynak),
        [
            {
                "no": 1,
                "islem": "degistir",
                "eski": "KuzeyBulut yılda bir kez gözden geçirir.",
                "yeni": "KuzeyBulut altı ayda bir kez gözden geçirir.",
            },
            {
                "no": 2,
                "islem": "sil",
                "eski": "Silinecek eski madde.",
            },
        ],
        str(izli),
        str(temiz),
        "03",
        "Gözden geçirme sıklığı güncellendi.",
    )

    assert hatalar == []
    assert elle == []
    assert _sha256(kaynak) == ozgun_ozet
    assert izli.exists() and temiz.exists()

    for yol in (izli, temiz):
        d = Document(str(yol))
        assert d.sections[0].header.tables[0].cell(0, 1).text == "03"
        assert d.sections[0].header.tables[0].cell(1, 1).text == ""
        assert d.sections[0].footer.paragraphs[0].text == "PR-04/03"

    # Izli kopyanin govdesinde tumunu ret ozgun metni verir
    ozgun_birimler = [(b.tur, b.metin) for b in dd.birimler(Document(str(kaynak)))]
    assert _reddet(Document(str(izli))) == ozgun_birimler
    assert [p.text for p in Document(str(temiz)).paragraphs] == [
        "1. Kapsam",
        "KuzeyBulut altı ayda bir kez gözden geçirir.",
    ]


def _tablolu(satirlar, baslik=False):
    doc = Document()
    if baslik:
        doc.add_heading("1. Amaç", 1)
    tablo = doc.add_table(rows=0, cols=len(satirlar[0]))
    for satir in satirlar:
        for hucre, metin in zip(tablo.add_row().cells, satir):
            hucre.text = metin
    return doc, tablo


@pytest.mark.parametrize("satirlar,baslik", [
    ([["Doküman", "Rev. No", "Yayın Tarihi"], ["TS EN 1090", "02", "12.05.2020"], ["Şartname", "05", "01.02.2024"]], False),
    ([["Doküman", "Rev. No", "Yürürlük Tarihi"], ["TS EN 1090", "02", "12.05.2020"]], True),
    ([["Doküman", "Rev. No", "Yayınlayan"], ["TS EN 1090", "02", "TSE"], ["Şartname", "05", "Müşteri"]], False),
    ([["Doküman", "Sürüm"], ["TS EN 1090", "Rev. 02"], ["Şartname", "Rev. 05"]], False),
    ([["Doküman", "Sürüm"], ["TS EN 1090", "Rev. 02"], ["Şartname", "Rev. 05"]], True),
])
def test_baska_belgelerin_revizyonu_degismez(satirlar, baslik):
    doc, tablo = _tablolu(satirlar, baslik)
    elle = dd.onay_bosalt(doc, "03", "Açıklama")
    assert [[h.text for h in s.cells] for s in tablo.rows] == satirlar
    assert any("revizyon no alanı bulunamadı" in x for x in elle)


def test_kapakta_sutun_basligi_altindaki_revizyon_degisir():
    doc, tablo = _tablolu([["Doküman No", "Rev. No"], ["PR-04", "02"]])
    dd.onay_bosalt(doc, "03", "Açıklama")
    assert tablo.cell(1, 1).text == "03"


def test_tarih_satirinin_altindaki_ad_silinir():
    doc, tablo = _tablolu([["Hazırlayan", "Onaylayan"], ["Tarih: 15.03.2022", "Tarih: 15.03.2022"],
                           ["Ayşe Yılmaz", "Mehmet Kaya"]], True)
    dd.onay_bosalt(doc, "03", "Açıklama")
    metin = " ".join(h.text for s in tablo.rows for h in s.cells)
    assert not any(k in metin for k in ("Yılmaz", "Kaya", "2022"))


def test_kapaktaki_liste_gorunumlu_revizyon_bildirilir():
    doc, _ = _tablolu([["Doküman No", "Rev. No"], ["PR-04", "02"], ["Sayfa", "1/4"]])
    assert any("sütunu değiştirilmedi" in x for x in dd.onay_bosalt(doc, "03", "Açıklama"))
