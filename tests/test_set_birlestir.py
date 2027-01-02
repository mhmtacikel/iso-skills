import hashlib
import json
import struct
import zipfile
import zlib
from pathlib import Path

import pytest
from docx import Document
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from lxml import etree
from openpyxl import Workbook, load_workbook
from openpyxl.worksheet.hyperlink import Hyperlink

import docx_duzelt
import hafiza
import revizyon
import set_birlestir
import tutarlilik_tarama
from ys_xlsx import YSKayit


UNVAN = "KuzeyBulut Yazılım Teknolojileri A.Ş."


def _png_yaz(yol: Path, genislik: int = 8, yukseklik: int = 8) -> Path:
    def parca(tip: bytes, veri: bytes) -> bytes:
        govde = tip + veri
        return struct.pack(">I", len(veri)) + govde + struct.pack(">I", zlib.crc32(govde) & 0xFFFFFFFF)

    ham = b"".join(b"\x00" + b"\x80" * genislik for _ in range(yukseklik))
    veri = (
        b"\x89PNG\r\n\x1a\n"
        + parca(b"IHDR", struct.pack(">IIBBBBB", genislik, yukseklik, 8, 0, 0, 0, 0))
        + parca(b"IDAT", zlib.compress(ham))
        + parca(b"IEND", b"")
    )
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_bytes(veri)
    return yol


def _proje(tmp_path: Path, dokumanlar: list[dict] | None = None, revizyon_onay: str | None = "2027-01-02") -> Path:
    proje = tmp_path / "proje"
    hafiza.profil_olustur(proje, UNVAN, ["iso-27001"])
    profil_yolu = proje / "00_HAFIZA" / "proje_profili.json"
    profil = json.loads(profil_yolu.read_text(encoding="utf-8"))
    profil["onaylar"]["plan"] = "2027-01-02"
    if revizyon_onay is not None:
        profil["onaylar"]["revizyon"] = revizyon_onay
    if dokumanlar is not None:
        profil["dokumanlar"] = dokumanlar
    profil_yolu.write_text(json.dumps(profil, ensure_ascii=False), encoding="utf-8")
    return proje


def _kayit_yaz(proje: Path, kayitlar: list[dict]) -> None:
    (proje / "00_HAFIZA" / "mevcut_belgeler.json").write_text(
        json.dumps(kayitlar, ensure_ascii=False), encoding="utf-8"
    )
    plan = revizyon._plan_yolu(proje)
    plan.parent.mkdir(parents=True, exist_ok=True)
    plan.write_text(json.dumps({"ozet": revizyon._plan_ozeti(revizyon._kayit(proje))}), encoding="utf-8")


def _docx_yaz(yol: Path, paragraflar: list[str], baslik: str = "1. Amaç") -> Path:
    yol.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()
    if baslik:
        doc.add_heading(baslik, level=1)
    for metin in paragraflar:
        doc.add_paragraph(metin)
    doc.save(str(yol))
    return yol


def _dipnot_ekle(docx_yol: Path, metin: str) -> None:
    """Kaydedilmiş .docx içine geçerli bir word/footnotes.xml parçası ekler."""
    footnotes_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:footnotes xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f'<w:footnote w:id="1"><w:p><w:r><w:t>{metin}</w:t></w:r></w:p></w:footnote>'
        "</w:footnotes>"
    ).encode("utf-8")
    gecici = docx_yol.with_suffix(".tmp.docx")
    with zipfile.ZipFile(docx_yol, "r") as zin, zipfile.ZipFile(gecici, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            veri = zin.read(item.filename)
            if item.filename == "[Content_Types].xml":
                kok = etree.fromstring(veri)
                ov = etree.SubElement(kok, "{http://schemas.openxmlformats.org/package/2006/content-types}Override")
                ov.set("PartName", "/word/footnotes.xml")
                ov.set("ContentType", "application/vnd.openxmlformats-officedocument.wordprocessingml.footnotes+xml")
                veri = etree.tostring(kok, xml_declaration=True, encoding="UTF-8", standalone=True)
            elif item.filename == "word/_rels/document.xml.rels":
                kok = etree.fromstring(veri)
                rel = etree.SubElement(kok, "{http://schemas.openxmlformats.org/package/2006/relationships}Relationship")
                rel.set("Id", "rId999")
                rel.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/footnotes")
                rel.set("Target", "footnotes.xml")
                veri = etree.tostring(kok, xml_declaration=True, encoding="UTF-8", standalone=True)
            zout.writestr(item, veri)
        zout.writestr("word/footnotes.xml", footnotes_xml)
    gecici.replace(docx_yol)


def _ana_liste_yaz(yol: Path, satirlar: list[list[str]]) -> Path:
    k = YSKayit(UNVAN, "Doküman Ana Listesi", "YS-FR-05", tarih="2027-01-02")
    k.bilgi_sayfasi(aciklama="Geçerli doküman listesi.")
    k.sayfa(
        "İç Dokümanlar",
        ["Doküman Kodu", "Doküman Adı", "Revizyon No", "Yayın Tarihi", "Durum"],
        satirlar,
        genislikler=[18, 36, 12, 16, 14],
        listeler={"Durum": ["Taslak", "Yürürlükte", "İptal"]},
        bos_satir=0,
    )
    return Path(k.kaydet(str(yol)))


def _temel_senaryo(tmp_path: Path):
    """Koru, yerinde, yeniden, iptal, okunamayan ve YS-FR-05 içeren kurgusal KuzeyBulut projesi."""
    proje = _proje(
        tmp_path,
        dokumanlar=[
            {"kod": "YS-PR-04", "ad": "Satın Alma Prosedürü", "rev": "03", "firma_kodu": "PR-04"},
            {"kod": "YS-FR-05", "ad": "Doküman Ana Listesi", "rev": "00", "firma_kodu": "FR-05"},
        ],
    )
    kaynak = tmp_path / "kaynak"
    uretilen = tmp_path / "uretilen"
    cikti = tmp_path / "cikti"

    koru_yol = _docx_yaz(kaynak / "Prosedürler" / "PR-01 Politika.docx", ["PR-01 yürürlüktedir. Bkz. PR-04."])
    yerinde_kaynak = _docx_yaz(kaynak / "Prosedürler" / "PR-02 Yedekleme.docx", ["Eski yedekleme metni."])
    yeniden_kaynak = _docx_yaz(kaynak / "Prosedürler" / "PR-04 Satın Alma.docx", ["Eski satın alma metni."])
    iptal_kaynak = _docx_yaz(kaynak / "Talimatlar" / "TL-09 Eski.docx", ["İptal edilecek talimat."])
    bozuk_kaynak = kaynak / "Bozuk.pdf"
    bozuk_kaynak.parent.mkdir(parents=True, exist_ok=True)
    bozuk_kaynak.write_bytes(b"%PDF-bozuk")

    temiz_yol = _docx_yaz(
        proje / "00_HAFIZA" / "revizyon" / "temiz" / "PR-02 Yedekleme.docx",
        ["Yeni yedekleme metni. YS-PR-04 yerinde belgede değişmez."],
    )
    rev_klasor = proje / "00_HAFIZA" / "revizyon"
    (rev_klasor / "1-PR-02.json").write_text(
        json.dumps(
            {
                "yol": "Prosedürler/PR-02 Yedekleme.docx",
                "kod": "PR-02",
                "revizyon": "02",
                "yeni_revizyon": "03",
                "aciklama": "Yedekleme sıklığı eklendi.",
                "degisiklikler": [{"no": 1, "islem": "degistir", "eski": "a", "yeni": "b", "neden": "iso-27001:8.1", "dayanak": "S-1"}],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    _kayit_yaz(
        proje,
        [
            {
                "dosya": "PR-01 Politika.docx",
                "yol": "Prosedürler/PR-01 Politika.docx",
                "kod": "PR-01",
                "karar": "Koru",
                "yontem": "koru",
                "revizyon": "01",
                "okundu": True,
                "ozet": revizyon._ozet(koru_yol),
            },
            {
                "dosya": "PR-02 Yedekleme.docx",
                "yol": "Prosedürler/PR-02 Yedekleme.docx",
                "kod": "PR-02",
                "karar": "Revize et",
                "yontem": "yerinde",
                "revizyon": "02",
                "okundu": True,
                "ozet": revizyon._ozet(yerinde_kaynak),
            },
            {
                "dosya": "PR-04 Satın Alma.docx",
                "yol": "Prosedürler/PR-04 Satın Alma.docx",
                "kod": "PR-04",
                "karar": "Revize et",
                "yontem": "yeniden",
                "hedef": "YS-PR-04",
                "revizyon": "02",
                "okundu": True,
                "ozet": revizyon._ozet(yeniden_kaynak),
            },
            {
                "dosya": "TL-09 Eski.docx",
                "yol": "Talimatlar/TL-09 Eski.docx",
                "kod": "TL-09",
                "karar": "İptal önerisi",
                "yontem": "iptal",
                "gerekce": "Süreç kapatıldı.",
                "okundu": True,
                "ozet": revizyon._ozet(iptal_kaynak),
            },
            {
                "dosya": "Bozuk.pdf",
                "yol": "Bozuk.pdf",
                "kod": "TL-10",
                "karar": "",
                "okundu": False,
            },
        ],
    )

    # Üretilen set: YS-PR-04 (köprülü), YS-FR-05 ana listesi ve bir ek dosya
    yeni_pr_yol = uretilen / "02_Prosedurler" / "YS-PR-04 Satın Alma Prosedürü.docx"
    yeni_pr_yol.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()
    doc.add_heading("1. Amaç", level=1)
    doc.add_paragraph("YS-PR-04 kapsamında kayıtlar YS-FR-05 listesinde izlenir.")
    p_link = doc.add_paragraph("Bağlantı: ")
    r_id = doc.part.relate_to("../04_Formlar/YS-FR-05%20Dok%C3%BCman%20Ana%20Listesi.xlsx", RT.HYPERLINK, is_external=True)
    hl = OxmlElement("w:hyperlink")
    hl.set(qn("r:id"), r_id)
    r_el = OxmlElement("w:r")
    t_el = OxmlElement("w:t")
    t_el.text = "YS-FR-05 Doküman Ana Listesi"
    r_el.append(t_el)
    hl.append(r_el)
    p_link._p.append(hl)
    doc.save(str(yeni_pr_yol))

    _ana_liste_yaz(
        uretilen / "04_Formlar" / "YS-FR-05 Doküman Ana Listesi.xlsx",
        [
            ["YS-PR-04", "Satın Alma Prosedürü", "03", "", "Taslak"],
            ["YS-FR-05", "Doküman Ana Listesi", "00", "", "Taslak"],
        ],
    )
    ek_dosya = uretilen / "06_Ekler" / "KuzeyBulut_Ek.txt"
    ek_dosya.parent.mkdir(parents=True, exist_ok=True)
    ek_dosya.write_text("Ek bilgi", encoding="utf-8")

    return proje, kaynak, uretilen, cikti, koru_yol, temiz_yol


# ------------------------------------------------------------------ kod_degistir


def test_kod_degistir_tam_kod_sinirlari_ve_ekler():
    esleme = {"PR-04": "KY-PR-04"}
    assert set_birlestir.kod_degistir("PR-04 uygulanır.", esleme) == "KY-PR-04 uygulanır."
    assert set_birlestir.kod_degistir("PR-041 uygulanır.", esleme) == "PR-041 uygulanır."
    assert set_birlestir.kod_degistir("01-PR-04 uygulanır.", esleme) == "01-PR-04 uygulanır."
    assert set_birlestir.kod_degistir("YS-PR-04 uygulanır.", esleme) == "YS-PR-04 uygulanır."
    assert set_birlestir.kod_degistir("PR-04-01 uygulanır.", esleme) == "PR-04-01 uygulanır."
    assert set_birlestir.kod_degistir("PR-04'e, PR-04’e, PR-04., (PR-04), PR-04_Ad", esleme) == (
        "KY-PR-04'e, KY-PR-04’e, KY-PR-04., (KY-PR-04), KY-PR-04_Ad"
    )


def test_kod_degistir_zincirleme_olmaz_ve_uzun_kod_once():
    assert set_birlestir.kod_degistir("A ve B ve C", {"A": "B", "B": "C"}) == "B ve C ve C"
    assert set_birlestir.kod_degistir(
        "YS-PR-04 ve YS-PR-04-01",
        {"YS-PR-04": "PR-04", "YS-PR-04-01": "PR-04-01"},
    ) == "PR-04 ve PR-04-01"


# ------------------------------------------------------------------ belge_kodlarini_degistir (.docx & .xlsx)


def test_belge_kodlarini_degistir_docx_tum_bolgeler_bolunmus_run_kopru_ve_tarihce(tmp_path):
    kaynak = tmp_path / "YS-PR-04.docx"
    hedef = tmp_path / "PR-04.docx"
    doc = Document()
    doc.core_properties.title = "YS-PR-04 Satın Alma"
    doc.core_properties.subject = "YS-PR-04 Kapsamı"
    doc.core_properties.keywords = "YS-PR-04"

    # Üst ve alt bilgi
    doc.sections[0].header.paragraphs[0].text = "Dok. No: YS-PR-04"
    doc.sections[0].footer.paragraphs[0].text = "YS-PR-04 | YS-PR-041"

    # Bölünmüş run (biçim korunmalı)
    p_run = doc.add_paragraph()
    r0 = p_run.add_run("Bkz. ")
    r0.bold = True
    r1 = p_run.add_run("YS")
    r1.italic = True
    r2 = p_run.add_run("-PR-")
    r2.italic = True
    r3 = p_run.add_run("04")
    r3.italic = True
    p_run.add_run(" ve 01-YS-PR-04.")

    # Normal tablo
    t_norm = doc.add_table(rows=2, cols=2)
    t_norm.rows[0].cells[0].text = "Belge"
    t_norm.rows[0].cells[1].text = "Kod"
    t_norm.rows[1].cells[0].text = "Satın Alma"
    t_norm.rows[1].cells[1].text = "YS-PR-04"

    # Revizyon tarihçesi tablosu (kod DEĞİŞMEMELİ)
    t_rev = doc.add_table(rows=2, cols=3)
    t_rev.rows[0].cells[0].text = "Rev. No"
    t_rev.rows[0].cells[1].text = "Tarih"
    t_rev.rows[0].cells[2].text = "Değişiklik Açıklaması"
    t_rev.rows[1].cells[0].text = "00"
    t_rev.rows[1].cells[1].text = "02.01.2027"
    t_rev.rows[1].cells[2].text = "YS-PR-04 ilk yayın"

    # Metin kutusu
    p_tb = doc.add_paragraph()
    r_tb = p_tb.add_run()
    r_tb._r.append(
        etree.fromstring(
            '<w:pict xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
            'xmlns:v="urn:schemas-microsoft-com:vml">'
            '<v:shape id="s1"><v:textbox><w:txbxContent>'
            "<w:p><w:r><w:t>Kutu: YS-PR-04</w:t></w:r></w:p>"
            "</w:txbxContent></v:textbox></v:shape></w:pict>"
        )
    )

    # w:hyperlink (_rels Target) + w:fldSimple HYPERLINK + karmaşık HYPERLINK alanı
    p_hl = doc.add_paragraph()
    r_id = doc.part.relate_to("../02/YS-PR-04%20Sat%C4%B1n%20Alma.docx", RT.HYPERLINK, is_external=True)
    hl = OxmlElement("w:hyperlink")
    hl.set(qn("r:id"), r_id)
    r_hl = OxmlElement("w:r")
    t_hl = OxmlElement("w:t")
    t_hl.text = "YS-PR-04 Bağlantı"
    r_hl.append(t_hl)
    hl.append(r_hl)
    p_hl._p.append(hl)

    p_fs = doc.add_paragraph()
    fs = OxmlElement("w:fldSimple")
    fs.set(qn("w:instr"), ' HYPERLINK "02/YS-PR-04.docx" ')
    r_fs = OxmlElement("w:r")
    t_fs = OxmlElement("w:t")
    t_fs.text = "YS-PR-04"
    r_fs.append(t_fs)
    fs.append(r_fs)
    p_fs._p.append(fs)

    p_cf = doc.add_paragraph()
    for tip, ic in (
        ("begin", None),
        ("instr", ' HYPERLINK "../02/YS-PR-04 Satın Alma.docx" '),
        ("separate", None),
        ("t", "YS-"),
        ("t", "PR-04 ve YS-PR-04"),
        ("end", None),
    ):
        rr = OxmlElement("w:r")
        if tip in ("begin", "separate", "end"):
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), tip)
            rr.append(fc)
        elif tip == "instr":
            it = OxmlElement("w:instrText")
            it.set(docx_duzelt.XML_SPACE, "preserve")
            it.text = ic
            rr.append(it)
        else:
            tt = OxmlElement("w:t")
            tt.text = ic
            rr.append(tt)
        p_cf._p.append(rr)

    # Gömülü resim (uyarı üretmeli)
    doc.add_picture(str(_png_yaz(tmp_path / "sema.png")))
    doc.save(str(kaynak))
    _dipnot_ekle(kaynak, "Dipnot: YS-PR-04 geçerlidir.")

    kaynak_ozet = revizyon._ozet(kaynak)
    uyarilar = set_birlestir.belge_kodlarini_degistir(kaynak, hedef, {"YS-PR-04": "PR-04"})

    assert revizyon._ozet(kaynak) == kaynak_ozet
    assert any("resim" in u for u in uyarilar)

    son = Document(str(hedef))
    assert son.core_properties.title == "PR-04 Satın Alma"
    assert son.core_properties.subject == "PR-04 Kapsamı"
    assert son.core_properties.keywords == "PR-04"
    assert son.sections[0].header.paragraphs[0].text == "Dok. No: PR-04"
    assert son.sections[0].footer.paragraphs[0].text == "PR-04 | YS-PR-041"

    # Bölünmüş run: metin değişti, italik biçim korundu, 01-YS-PR-04 değişmedi
    assert son.paragraphs[0].text == "Bkz. PR-04 ve 01-YS-PR-04."
    assert son.paragraphs[0].runs[0].bold is True
    assert son.paragraphs[0].runs[1].text == "PR-04"
    assert son.paragraphs[0].runs[1].italic is True

    # Normal tablo değişti, revizyon tarihçesi değişmedi
    assert son.tables[0].rows[1].cells[1].text == "PR-04"
    assert son.tables[1].rows[1].cells[2].text == "YS-PR-04 ilk yayın"

    # Metin kutusu ve dipnot değişti
    txbx_metin = "".join(t.text or "" for t in son.element.body.iter(qn("w:txbxContent")) for t in t.iter(qn("w:t")))
    assert txbx_metin == "Kutu: PR-04"
    with zipfile.ZipFile(hedef, "r") as zf:
        dipnot_xml = zf.read("word/footnotes.xml").decode("utf-8")
        rels_xml = zf.read("word/_rels/document.xml.rels").decode("utf-8")
    assert "Dipnot: PR-04 geçerlidir." in dipnot_xml
    assert "../02/PR-04%20Sat%C4%B1n%20Alma.docx" in rels_xml

    # w:hyperlink, w:fldSimple ve karmaşık HYPERLINK alanı değişti
    assert "PR-04 Bağlantı" in docx_duzelt._paragraf_metni(son.paragraphs[2]._p)
    fs_son = son.paragraphs[3]._p.find(qn("w:fldSimple"))
    assert fs_son is not None and "02/PR-04.docx" in (fs_son.get(qn("w:instr")) or "")
    instr_son = "".join(el.text or "" for el in son.paragraphs[4]._p.iter(qn("w:instrText")))
    assert "../02/PR-04 Satın Alma.docx" in instr_son
    assert docx_duzelt._paragraf_metni(son.paragraphs[4]._p) == "PR-04 ve PR-04"


def test_belge_kodlarini_degistir_xlsx_hucre_formul_kopru_ustbilgi_ve_31_siniri(tmp_path):
    kaynak = tmp_path / "YS-FR-01.xlsx"
    hedef = tmp_path / "FR-01.xlsx"
    wb = Workbook()
    ws1 = wb.active
    ws1.title = "YS-PR-04 Uzun Tedarikçi Listesi"  # 31 karakter
    ws1["A1"] = "YS-PR-04 ve YS-PR-041"
    ws1["A2"] = "YS-PR-04 Bağlantı"
    ws1["A2"].hyperlink = "../02/YS-PR-04%20Sat%C4%B1n%20Alma.docx"
    ws1.oddHeader.left.text = "Kod: YS-PR-04"
    ws1.oddFooter.right.text = "YS-PR-04"

    ws2 = wb.create_sheet("Özet")
    ws2["A1"] = "='YS-PR-04 Uzun Tedarikçi Listesi'!A1"
    ws2["A2"] = "='[YS-PR-04 Kayıt.xlsx]Veri'!B2"
    ws2["A3"] = '=IF(A1="YS-PR-04","OK","")'
    ws2["A4"] = "Git"
    ws2["A4"].hyperlink = Hyperlink(ref="A4", location="'YS-PR-04 Uzun Tedarikçi Listesi'!A1")
    wb.save(str(kaynak))

    esleme = {"YS-PR-04": "KBLT-KY-PR-04"}  # daha uzun -> sayfa adı 31 karakteri aşar
    uyarilar = set_birlestir.belge_kodlarini_degistir(kaynak, hedef, esleme)
    assert any("31 karakter" in u for u in uyarilar)

    son = load_workbook(str(hedef))
    yeni_sayfa = son.sheetnames[0]
    assert yeni_sayfa.startswith("KBLT-KY-PR-04")
    assert len(yeni_sayfa) <= 31
    assert son[yeni_sayfa]["A1"].value == "KBLT-KY-PR-04 ve YS-PR-041"
    assert son[yeni_sayfa]["A2"].hyperlink.target == "../02/KBLT-KY-PR-04%20Sat%C4%B1n%20Alma.docx"
    assert son[yeni_sayfa].oddHeader.left.text == "Kod: KBLT-KY-PR-04"
    assert son[yeni_sayfa].oddFooter.right.text == "KBLT-KY-PR-04"
    assert son["Özet"]["A1"].value == f"='{yeni_sayfa}'!A1"
    assert son["Özet"]["A2"].value == "='[KBLT-KY-PR-04 Kayıt.xlsx]Veri'!B2"
    assert son["Özet"]["A3"].value == '=IF(A1="KBLT-KY-PR-04","OK","")'
    assert son["Özet"]["A4"].hyperlink.location == f"'{yeni_sayfa}'!A1"
    son.close()


# ------------------------------------------------------------------ birlestir uçtan uca ve kurallar


def test_birlestir_tam_akis_koru_yerinde_yeni_ana_liste_ve_kopruler(tmp_path):
    proje, kaynak, uretilen, cikti, koru_yol, temiz_yol = _temel_senaryo(tmp_path)
    kaynak_ozetleri = {p.relative_to(kaynak).as_posix(): revizyon._ozet(p) for p in kaynak.rglob("*") if p.is_file()}

    sonuc = set_birlestir.birlestir(proje, kaynak, uretilen, cikti)
    assert sonuc["eksik"] == []

    # Korunan dosya bayt bayt aynı ve göreli alt klasörü korunmuş
    cikti_koru = cikti / "Prosedürler" / "PR-01 Politika.docx"
    assert cikti_koru.is_file()
    assert hashlib.sha256(cikti_koru.read_bytes()).hexdigest() == hashlib.sha256(koru_yol.read_bytes()).hexdigest()

    # Yerinde dosya temiz klasörden bayt bayt gelir ve kod geçişi uygulanmaz
    cikti_yerinde = cikti / "Prosedürler" / "PR-02 Yedekleme.docx"
    assert cikti_yerinde.is_file()
    assert cikti_yerinde.read_bytes() == temiz_yol.read_bytes()
    assert "YS-PR-04 yerinde belgede değişmez." in Document(str(cikti_yerinde)).paragraphs[1].text

    # İptal ve okunamayan belgeler sete girmez
    assert not (cikti / "Talimatlar" / "TL-09 Eski.docx").exists()
    assert not (cikti / "Bozuk.pdf").exists()

    # Üretilen belge ve ekler yeni dosya adıyla girdi; köprüler çalışır
    cikti_pr04 = cikti / "02_Prosedurler" / "PR-04 Satın Alma Prosedürü.docx"
    cikti_fr05 = cikti / "04_Formlar" / "FR-05 Doküman Ana Listesi.xlsx"
    assert cikti_pr04.is_file()
    assert cikti_fr05.is_file()
    assert (cikti / "06_Ekler" / "KuzeyBulut_Ek.txt").is_file()
    assert tutarlilik_tarama.kirik_kopruler(str(cikti_pr04)) == []

    # Ana liste (YS-FR-05 -> FR-05): korunan ve yerinde belgeler eklendi, biçim korundu, tarih uydurulmadı
    wb = load_workbook(str(cikti_fr05))
    ws = wb["İç Dokümanlar"]
    satirlar = {ws.cell(r, 1).value: [ws.cell(r, c).value for c in range(1, 6)] for r in range(5, ws.max_row + 1)}
    assert "PR-04" in satirlar and "FR-05" in satirlar
    assert satirlar["PR-01"][1] == "Politika"
    assert satirlar["PR-01"][2] == "01"
    assert satirlar["PR-01"][3] in (None, "")
    assert satirlar["PR-02"][1] == "Yedekleme"
    assert satirlar["PR-02"][2] == "03"
    assert satirlar["PR-02"][3] in (None, "")
    assert ws.cell(7, 1).border.bottom.style == "thin"
    wb.close()

    # Kod Geçiş Tablosu.xlsx iptal ve okunamayanları da içerir
    gecis_wb = load_workbook(str(cikti / "07_Denetim_Hazirlik" / "Kod Geçiş Tablosu.xlsx"))
    gecis_satirlar = list(gecis_wb["Kod Geçiş Tablosu"].iter_rows(min_row=5, values_only=True))
    assert any(s[0] == "TL-09" and s[3] == "iptal" for s in gecis_satirlar)
    assert any(s[0] == "PR-04" and s[1] == "PR-04" and s[3] == "yeniden" for s in gecis_satirlar)
    assert any(s[2] == "Bozuk.pdf" and s[3] == "okunamadı" for s in gecis_satirlar)
    gecis_wb.close()

    # Kaynak klasör değişmedi
    assert {p.relative_to(kaynak).as_posix(): revizyon._ozet(p) for p in kaynak.rglob("*") if p.is_file()} == kaynak_ozetleri


def test_on_kosul_k2_ve_ozet_hatasi_cikti_olusturmaz(tmp_path):
    proje, kaynak, uretilen, cikti, koru_yol, _ = _temel_senaryo(tmp_path)

    # K2 hatası: revizyon onayı yok
    profil_yolu = proje / "00_HAFIZA" / "proje_profili.json"
    profil = json.loads(profil_yolu.read_text(encoding="utf-8"))
    profil["onaylar"]["revizyon"] = None
    profil_yolu.write_text(json.dumps(profil, ensure_ascii=False), encoding="utf-8")
    with pytest.raises(ValueError, match="onaylar.revizyon"):
        set_birlestir.birlestir(proje, kaynak, uretilen, cikti)
    assert not cikti.exists()

    # K2 düzelt, kaynak dosya özetini boz
    profil["onaylar"]["revizyon"] = "2027-01-02"
    profil_yolu.write_text(json.dumps(profil, ensure_ascii=False), encoding="utf-8")
    koru_yol.write_bytes(koru_yol.read_bytes() + b"\x00")
    with pytest.raises(ValueError, match="özeti"):
        set_birlestir.birlestir(proje, kaynak, uretilen, cikti)
    assert not cikti.exists()


def test_dolu_cikti_reddedilir_ve_bozulmaz(tmp_path):
    proje, kaynak, uretilen, cikti, _, _ = _temel_senaryo(tmp_path)
    cikti.mkdir()
    varolan = cikti / "eski.txt"
    varolan.write_text("dokunma", encoding="utf-8")
    with pytest.raises(ValueError, match="boş değil"):
        set_birlestir.birlestir(proje, kaynak, uretilen, cikti)
    assert varolan.read_text(encoding="utf-8") == "dokunma"

    # Boş var olan çıktı klasörü kabul edilir
    bos_cikti = tmp_path / "bos_cikti"
    bos_cikti.mkdir()
    sonuc = set_birlestir.birlestir(proje, kaynak, uretilen, bos_cikti)
    assert sonuc["eksik"] == []
    assert (bos_cikti / "07_Denetim_Hazirlik" / "Kod Geçiş Tablosu.xlsx").is_file()


def test_kod_esleme_ve_yol_cakismalari_valueerror(tmp_path):
    proje, kaynak, uretilen, cikti, _, _ = _temel_senaryo(tmp_path)
    profil_yolu = proje / "00_HAFIZA" / "proje_profili.json"
    profil = json.loads(profil_yolu.read_text(encoding="utf-8"))

    # İki kod aynı firma koduna gidiyor
    profil["dokumanlar"] = [
        {"kod": "YS-PR-04", "firma_kodu": "PR-04"},
        {"kod": "YS-FR-05", "firma_kodu": "PR-04"},
    ]
    profil_yolu.write_text(json.dumps(profil, ensure_ascii=False), encoding="utf-8")
    with pytest.raises(ValueError, match="çakışma"):
        set_birlestir.birlestir(proje, kaynak, uretilen, cikti)
    assert not cikti.exists()

    # Firma kodu setteki korunan başka belgenin kodu (PR-01)
    profil["dokumanlar"] = [{"kod": "YS-PR-04", "firma_kodu": "PR-01"}]
    profil_yolu.write_text(json.dumps(profil, ensure_ascii=False), encoding="utf-8")
    with pytest.raises(ValueError, match="başka belgenin kodu"):
        set_birlestir.birlestir(proje, kaynak, uretilen, cikti)
    assert not cikti.exists()

    # İki kaynaktan aynı göreli yol
    profil["dokumanlar"] = [
        {"kod": "YS-PR-04", "firma_kodu": "PR-04"},
        {"kod": "YS-FR-05", "firma_kodu": "FR-05"},
    ]
    profil_yolu.write_text(json.dumps(profil, ensure_ascii=False), encoding="utf-8")
    _docx_yaz(uretilen / "Prosedürler" / "PR-01 Politika.docx", ["Çakışan kopya"])
    with pytest.raises(ValueError, match="yol çakışması"):
        set_birlestir.birlestir(proje, kaynak, uretilen, cikti)
    assert not cikti.exists()


def test_elle_isi_eksik_temiz_ve_eksik_yeniden_sete_girmez_ve_listelenir(tmp_path):
    proje, kaynak, uretilen, cikti, _, temiz_yol = _temel_senaryo(tmp_path)

    # 1. elle.json içinde PR-02 işi var -> PR-02 sete girmez, eksik listesinde, kişi adı maskelenir
    elle_yol = proje / "00_HAFIZA" / "revizyon" / "elle.json"
    elle_yol.write_text(
        json.dumps({"PR-02": ["Ahmet Yılmaz imzası resim olarak kalmış, kaldırın"]}, ensure_ascii=False),
        encoding="utf-8",
    )
    # 2. yeniden hedef YS-PR-04 üretilen setten çıkarılsın -> eksik
    (uretilen / "02_Prosedurler" / "YS-PR-04 Satın Alma Prosedürü.docx").unlink()

    sonuc = set_birlestir.birlestir(proje, kaynak, uretilen, cikti)
    assert not (cikti / "Prosedürler" / "PR-02 Yedekleme.docx").exists()
    assert any("PR-02" in x and "elle" in x for x in sonuc["eksik"])
    assert any("YS-PR-04" in x for x in sonuc["eksik"])
    assert all("Ahmet" not in x and "Yılmaz" not in x for x in sonuc["eksik"] + sonuc["elle"])

    wb = load_workbook(str(cikti / "07_Denetim_Hazirlik" / "Gözden Geçirilecekler.xlsx"))
    metin = "\n".join(str(h) for s in wb["Gözden Geçirilecekler"].iter_rows(min_row=5, values_only=True) for h in s if h)
    assert "Ahmet" not in metin and "Yılmaz" not in metin
    assert "Eksik belge" in metin and "Elle yapılacak iş" in metin
    wb.close()

    # 3. elle.json temizlenir ama temiz kopya silinirse yine eksik olur
    elle_yol.unlink()
    temiz_yol.unlink()
    cikti2 = tmp_path / "cikti2"
    sonuc2 = set_birlestir.birlestir(proje, kaynak, uretilen, cikti2)
    assert not (cikti2 / "Prosedürler" / "PR-02 Yedekleme.docx").exists()
    assert any("temiz kopya" in x for x in sonuc2["eksik"])


def test_gozden_gecir_kirik_atif_bolum_atfi_resim_ve_pdf(tmp_path):
    proje, kaynak, uretilen, cikti, koru_yol, _ = _temel_senaryo(tmp_path)

    # Korunan belgede: iptal edilmiş TL-09'a kırık atıf, bölüm numaralı atıf, gömülü resim
    doc = Document()
    doc.add_heading("5. Uygulama", level=1)
    doc.add_paragraph("Eski TL-09 talimatı ve PR-04 madde 5.2 esas alınır.")
    doc.add_picture(str(_png_yaz(tmp_path / "akis.png")))
    doc.save(str(koru_yol))

    # Kaynakta korunan bir PDF de olsun
    pdf_yol = kaynak / "Ekler" / "Kılavuz.pdf"
    pdf_yol.parent.mkdir(parents=True, exist_ok=True)
    pdf_yol.write_bytes(b"%PDF-1.4 kurgusal")

    kayit = revizyon._kayit(proje)
    kayit[0]["ozet"] = revizyon._ozet(koru_yol)
    kayit.append({
        "dosya": "Kılavuz.pdf",
        "yol": "Ekler/Kılavuz.pdf",
        "kod": "KL-01",
        "karar": "Koru",
        "yontem": "koru",
        "okundu": True,
        "ozet": revizyon._ozet(pdf_yol),
    })
    _kayit_yaz(proje, kayit)

    set_birlestir.birlestir(proje, kaynak, uretilen, cikti)
    wb = load_workbook(str(cikti / "07_Denetim_Hazirlik" / "Gözden Geçirilecekler.xlsx"))
    satirlar = list(wb["Gözden Geçirilecekler"].iter_rows(min_row=5, values_only=True))
    wb.close()

    assert any(s[0] == "Kırık kod atfı" and s[2] == "5. Uygulama" and s[3] == "TL-09" for s in satirlar)
    assert any(s[0] == "Bölüm numaralı atıf" and s[3] == "PR-04" for s in satirlar)
    assert any(s[0] == "Resim/PDF eski kod uyarısı" and "PR-01" in (s[1] or "") for s in satirlar)
    assert any(s[0] == "Resim/PDF eski kod uyarısı" and "Kılavuz.pdf" in (s[1] or "") for s in satirlar)


def test_cli_birlestir_cikis_kodlari_ve_mesajlar(tmp_path, capsys):
    proje, kaynak, uretilen, cikti, _, temiz_yol = _temel_senaryo(tmp_path)

    # Kullanım hatası -> çıkış 1
    with pytest.raises(SystemExit) as exc:
        revizyon.main(["birlestir", "--proje", str(proje)])
    assert exc.value.code == 1

    # Tamam -> çıkış 0
    kod = revizyon.main([
        "birlestir", "--proje", str(proje), "--kaynak", str(kaynak),
        "--set", str(uretilen), "--cikti", str(cikti),
    ])
    out = capsys.readouterr().out
    assert kod == 0
    assert "TAMAM: 1 korundu, 1 yerinde, 3 yeni" in out
    assert "ELLE:" in out  # Bozuk.pdf okunamayan bildirimi

    # Dolu çıktı -> çıkış 2
    assert revizyon.main([
        "birlestir", "--proje", str(proje), "--kaynak", str(kaynak),
        "--set", str(uretilen), "--cikti", str(cikti),
    ]) == 2
    capsys.readouterr()

    # Eksik varsa çıkış 2 ama set yine yazılır ve EKSİK: satırları basılır
    temiz_yol.unlink()
    cikti2 = tmp_path / "cikti_eksik"
    kod2 = revizyon.main([
        "birlestir", "--proje", str(proje), "--kaynak", str(kaynak),
        "--set", str(uretilen), "--cikti", str(cikti2),
    ])
    out2 = capsys.readouterr().out
    assert kod2 == 2
    assert cikti2.is_dir()
    assert "EKSİK SET:" in out2
    assert "EKSİK:" in out2


def _profil_degistir(proje, islem):
    yol = proje / "00_HAFIZA" / "proje_profili.json"
    profil = json.loads(yol.read_text(encoding="utf-8"))
    islem(profil)
    yol.write_text(json.dumps(profil, ensure_ascii=False), encoding="utf-8")


def test_dokuman_plani_onaysizsa_birlesmez(tmp_path):
    proje, kaynak, uretilen, cikti, _, _ = _temel_senaryo(tmp_path)
    _profil_degistir(proje, lambda p: p["onaylar"].update(plan=None))
    with pytest.raises(ValueError, match="onaylar.plan"):
        set_birlestir.birlestir(proje, kaynak, uretilen, cikti)
    assert not cikti.exists()


@pytest.mark.parametrize("kod", ["../../kaynak/PR-04", "C:/x/PR-04"])
def test_firma_koduyla_disari_yazilamaz(tmp_path, kod):
    proje, kaynak, uretilen, cikti, _, _ = _temel_senaryo(tmp_path)
    ozetler = {p: revizyon._ozet(p) for p in kaynak.rglob("*") if p.is_file()}
    _profil_degistir(proje, lambda p: p["dokumanlar"][0].update(firma_kodu=kod))
    with pytest.raises(ValueError, match="firma_kodu geçersiz"):
        set_birlestir.birlestir(proje, kaynak, uretilen, cikti)
    assert {p: revizyon._ozet(p) for p in kaynak.rglob("*") if p.is_file()} == ozetler


def test_yeniden_yazilan_belgenin_izi_denetlenir(tmp_path):
    proje, kaynak, uretilen, cikti, _, _ = _temel_senaryo(tmp_path)
    sonuc = set_birlestir.birlestir(proje, kaynak, uretilen, tmp_path / "c1")
    assert any("hüküm izi yok" in x for x in sonuc["elle"])
    iz = proje / "00_HAFIZA" / "revizyon" / "iz-YS-PR-04.json"
    iz.write_text(json.dumps({"hedef": "YS-PR-04", "kaynaklar": [], "hukumler": []}), encoding="utf-8")
    with pytest.raises(ValueError, match="YS-PR-04: PR-04: hedefe bağlı kaynak belge iz dosyasında yok"):
        set_birlestir.birlestir(proje, kaynak, uretilen, cikti)
    assert not cikti.exists()


def test_kapatilan_ama_yapilmayan_elle_is_bildirilir(tmp_path):
    proje, kaynak, uretilen, cikti, _, temiz = _temel_senaryo(tmp_path)
    (proje / "00_HAFIZA" / "revizyon" / "uretim.json").write_text(json.dumps({
        "Prosedürler/PR-02 Yedekleme.docx": {"ozet": revizyon._ozet(temiz), "elle": ["resim imzayı kaldırın"]}}), encoding="utf-8")
    sonuc = set_birlestir.birlestir(proje, kaynak, uretilen, cikti)
    assert any("temiz kopya değişmemiş: resim imzayı kaldırın" in x for x in sonuc["elle"])


def test_formul_metnindeki_yuzde_bozulmaz():
    f = '=IF(A1>0,"YS-PR-04 %80 hedefi, şimdi","")'
    assert set_birlestir._xlsx_formul_degistir(f, {"YS-PR-04": "PR-04"}, {}) == '=IF(A1>0,"PR-04 %80 hedefi, şimdi","")'


@pytest.mark.parametrize("ad", ["YS-PR-04 A.docx", "YS-FR-05 A.xlsx", "YS-EK-01 A.pptx"])
def test_bozuk_belge_anlasilir_hata_verir(tmp_path, ad):
    (tmp_path / ad).write_bytes(b"bozuk")
    with pytest.raises(ValueError, match="bozuk olabilir"):
        set_birlestir.belge_kodlarini_degistir(tmp_path / ad, tmp_path / "c" / ad, {"YS-PR-04": "PR-04"})


def test_sunumda_kod_degisir(tmp_path):
    from pptx import Presentation
    from pptx.util import Inches
    s = Presentation()
    slayt = s.slides.add_slide(s.slide_layouts[6])
    p = slayt.shapes.add_textbox(0, 0, Inches(4), Inches(1)).text_frame.paragraphs[0]
    for parca in ("Bkz. YS-", "PR-04."):
        p.add_run().text = parca
    slayt.shapes.add_table(1, 1, 0, Inches(2), Inches(4), Inches(1)).table.cell(0, 0).text = "YS-PR-041 ve YS-PR-04"
    s.save(str(tmp_path / "a.pptx"))
    set_birlestir.belge_kodlarini_degistir(tmp_path / "a.pptx", tmp_path / "b.pptx", {"YS-PR-04": "PR-04"})
    sekiller = list(Presentation(str(tmp_path / "b.pptx")).slides[0].shapes)
    assert sekiller[0].text_frame.text == "Bkz. PR-04."
    assert sekiller[1].table.cell(0, 0).text == "YS-PR-041 ve PR-04"


def _antetli(yol, rev):
    doc = Document()
    t = doc.add_table(2, 2)
    for r, (a, b) in enumerate([("Doküman No", "PR-01"), ("Rev. No", rev)]):
        t.cell(r, 0).text, t.cell(r, 1).text = a, b
    doc.add_heading("1. Amaç", 1)
    yol.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(yol))
    return yol


def test_ana_listeye_yeni_belge_ve_antetteki_revizyon_girer(tmp_path):
    proje, kaynak, uretilen, cikti, koru_yol, _ = _temel_senaryo(tmp_path)
    _antetli(koru_yol, "07")
    _antetli(uretilen / "02_Prosedurler" / "YS-PR-06 Arşiv Prosedürü.docx", "00")
    _profil_degistir(proje, lambda p: p["dokumanlar"].append({"kod": "YS-PR-06", "ad": "Arşiv", "firma_kodu": "PR-06"}))
    kayit = revizyon._kayit(proje)
    kayit[0].update(ozet=revizyon._ozet(koru_yol), revizyon="")
    _kayit_yaz(proje, kayit)
    set_birlestir.birlestir(proje, kaynak, uretilen, cikti)
    wb = load_workbook(str(cikti / "04_Formlar" / "FR-05 Doküman Ana Listesi.xlsx"))
    satirlar = [[h.value for h in s] for s in wb["İç Dokümanlar"].iter_rows(min_row=5) if s[0].value]
    wb.close()
    assert [s[1:3] for s in satirlar if s[0] == "PR-01"] == [["Politika", "07"]]
    assert [s[1:3] for s in satirlar if s[0] == "PR-06"] == [["Arşiv Prosedürü", "00"]]
    assert sorted(s[0] for s in satirlar) == ["FR-05", "PR-01", "PR-02", "PR-04", "PR-06"]
    wb = load_workbook(str(cikti / "07_Denetim_Hazirlik" / "Kod Geçiş Tablosu.xlsx"))
    assert not any("YS-" in str(h) for s in wb["Kod Geçiş Tablosu"].iter_rows(values_only=True) for h in s)
    wb.close()


@pytest.mark.parametrize("kod, ad, tur", [
    ("PL-01", "Acil_Durum_Planı", "Plan"), ("PL-01", "Acil Durum Planı (2026)", "Plan"), ("PL-01", "Acil Durum Planı Rev.02", "Plan"),
    ("PL-01", "Acil Durum Planı", "Plan"), ("PL-01", "Kalite Politikası", "Politika"), ("PR-04", "Satın Alma", "Prosedür"), ("", "", ""),
])
def test_belge_turu_once_addan_okunur(kod, ad, tur):
    assert set_birlestir._belge_turu(kod, ad) == tur


@pytest.mark.parametrize("metin, rev", [
    ("Rev. B / 2027-01-02", "B"), ("Rev. B", "B"), ("Revizyon: 15/03/2026", ""), ("Revizyon No: Rev. 04", "04"),
    ("Rev. 01 / 2027-01-02", "01"), ("Rev. No: 03", "03"), ("Revizyon: B", "B"), ("Rev. 2024 sürümü", "")])
def test_antet_revizyonu_bicimleri(tmp_path, metin, rev):
    doc = Document()
    doc.sections[0].header.add_table(1, 1, 3000000).cell(0, 0).text = metin
    doc.save(str(tmp_path / "a.docx"))
    assert revizyon.antet_revizyonu(tmp_path / "a.docx") == rev


@pytest.mark.parametrize("yeni_rev, uyari", [("03", False), ("02", True), ("00", True)])
def test_yeniden_yazilan_belgenin_tarihcesi_ve_revizyonu(tmp_path, yeni_rev, uyari):
    proje, kaynak, uretilen, cikti, _, _ = _temel_senaryo(tmp_path)
    yol = uretilen / "02_Prosedurler" / "YS-PR-04 Satın Alma Prosedürü.docx"
    _antetli(yol, yeni_rev)
    doc = Document(str(yol))
    t = doc.add_table(2, 2)
    for r, (a, b) in enumerate([("Rev. No", "Değişiklik Açıklaması"), (yeni_rev, "İlk yayın")]):
        t.cell(r, 0).text, t.cell(r, 1).text = a, b
    doc.save(str(yol))
    sonuc = set_birlestir.birlestir(proje, kaynak, uretilen, cikti)
    doc = Document(str(cikti / "02_Prosedurler" / "PR-04 Satın Alma Prosedürü.docx"))
    assert doc.tables[-1].cell(1, 1).text == "PR-04 Rev. 02 yerine yeniden yazıldı"
    assert any("revizyonunu ilerletin" in s for s in sonuc["elle"]) is uyari


@pytest.mark.parametrize("eski, yeni, geri", [
    ("02", "03", False), ("02", "02", True), ("Revizyon 02", "00", True), ("R. 02", "01", True), ("1.2", "1.0", True),
    ("1.2", "2", False), ("B", "A", True), ("B", "C", False), ("B", "00", True), ("B", "01", False), ("", "00", False),
])
def test_revizyon_gerilemesi_bicimleri(eski, yeni, geri):
    assert set_birlestir._revizyon_geriledi(eski, yeni) is geri


def test_antet_revizyonu_onekli_deger_ve_tarihce_tablosu(tmp_path):
    doc = Document()
    doc.sections[0].header.add_table(1, 1, 3000000).cell(0, 0).text = "Rev. 02 / 2027-01-02"
    kapak = doc.add_table(1, 2)
    kapak.cell(0, 0).text, kapak.cell(0, 1).text = "Revizyon No", "Rev. 02"
    doc.add_paragraph("")
    tarihce = doc.add_table(3, 3)
    for r, satir in enumerate([("Rev. No", "Tarih", "Açıklama"), ("Rev. 00", "01.01.2024", "İlk yayın"), ("Rev. 01", "01.01.2025", "Düzeltme")]):
        for c, metin in enumerate(satir):
            tarihce.cell(r, c).text = metin
    doc.add_heading("1. Amaç", 1)
    doc.save(str(tmp_path / "a.docx"))
    assert revizyon.antet_revizyonu(tmp_path / "a.docx") == "02"


def test_eski_revizyon_kendi_dosyasindan_okunur(tmp_path):
    proje, kaynak, uretilen, cikti, koru_yol, _ = _temel_senaryo(tmp_path)
    _antetli(koru_yol, "09")
    eski = _antetli(kaynak / "Prosedürler" / "PR-04 Satın Alma.docx", "05")
    kayit = revizyon._kayit(proje)
    kayit[0].update(ozet=revizyon._ozet(koru_yol))
    kayit[2].update(ozet=revizyon._ozet(eski), revizyon="")
    _kayit_yaz(proje, kayit)
    yol = uretilen / "02_Prosedurler" / "YS-PR-04 Satın Alma Prosedürü.docx"
    _antetli(yol, "06")
    doc = Document(str(yol))
    govde = doc.add_table(2, 2)                     # tarihce olmayan tablo degismez
    govde.cell(0, 0).text, govde.cell(1, 1).text = "Aşama", "İlk yayın"
    doc.add_paragraph("")
    t = doc.add_table(2, 2)
    t.cell(0, 0).text, t.cell(1, 1).text = "Rev. No", "İlk yayın"
    doc.save(str(yol))
    sonuc = set_birlestir.birlestir(proje, kaynak, uretilen, cikti)
    doc = Document(str(cikti / "02_Prosedurler" / "PR-04 Satın Alma Prosedürü.docx"))
    assert doc.tables[-1].cell(1, 1).text == "PR-04 Rev. 05 yerine yeniden yazıldı"
    assert doc.tables[-2].cell(1, 1).text == "İlk yayın"
    assert not any("revizyonunu ilerletin" in s for s in sonuc["elle"])


def test_bozuk_belgenin_revizyonu_bos_doner(tmp_path):
    (tmp_path / "a.docx").write_bytes(b"bozuk")
    assert set_birlestir._dosya_revizyonu(tmp_path / "a.docx") == ""


def test_kapatilan_elle_isi_yolsuz_kayitta_bulunur_ve_ad_sizmaz(tmp_path):
    proje, kaynak, uretilen, cikti, _, temiz_yol = _temel_senaryo(tmp_path)
    (proje / "00_HAFIZA" / "revizyon" / "uretim.json").write_text(json.dumps({"PR-02": {
        "ozet": revizyon._ozet(temiz_yol), "elle": ["kişi adı olabilir (4. Ahmet Yılmaz Yetkileri)"]}}), encoding="utf-8")
    kayit = revizyon._kayit(proje)
    kayit[1].pop("yol")
    _kayit_yaz(proje, kayit)
    degisiklik = proje / "00_HAFIZA" / "revizyon" / "1-PR-02.json"
    veri = json.loads(degisiklik.read_text(encoding="utf-8"))
    veri["yol"] = "PR-02 Yedekleme.docx"
    degisiklik.write_text(json.dumps(veri, ensure_ascii=False), encoding="utf-8")
    elle = set_birlestir.birlestir(proje, kaynak, uretilen, cikti)["elle"]
    assert any("elle işi kapatılmış" in x for x in elle)
    assert not any("Ahmet" in x for x in elle)


def test_noktali_hedefin_izi_atlanmaz(tmp_path):
    proje, kaynak, uretilen, cikti, _, _ = _temel_senaryo(tmp_path)
    kayit = revizyon._kayit(proje)
    kayit[2]["hedef"] = "YS.PR.04"
    _kayit_yaz(proje, kayit)
    (proje / "00_HAFIZA" / "revizyon" / "iz-YS-PR-04.json").write_text('{"hukumler": "bozuk"}', encoding="utf-8")
    with pytest.raises(ValueError, match="iz dosyası"):
        set_birlestir.birlestir(proje, kaynak, uretilen, cikti)
    assert not cikti.exists()
