import json
from pathlib import Path

import pytest
from docx import Document

import hafiza
import hukum_izi
import kapi
import revizyon


UNVAN = "KuzeyBulut Yazılım Teknolojileri A.Ş."


def _proje(tmp_path: Path) -> Path:
    hafiza.profil_olustur(tmp_path, UNVAN, ["iso-27001"])
    profil_yolu = tmp_path / "00_HAFIZA" / "proje_profili.json"
    profil = json.loads(profil_yolu.read_text(encoding="utf-8"))
    profil["roller"] = [
        {"unvan": "Genel Müdür", "sorumluluk": "Onaylar"},
        {"unvan": "İnsan Kaynakları Müdürü", "sorumluluk": "Personel yönetimi"},
    ]
    profil_yolu.write_text(json.dumps(profil, ensure_ascii=False), encoding="utf-8")
    return tmp_path


def _docx_yaz(yol: Path, baslik: str, paragraflar: list[str]) -> Path:
    yol.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()
    if baslik:
        doc.add_heading(baslik, level=1)
    for p in paragraflar:
        doc.add_paragraph(p)
    doc.save(yol)
    return yol


def _kayitlar_yaz(proje: Path, kayitlar: list[dict]) -> None:
    (proje / "00_HAFIZA" / "mevcut_belgeler.json").write_text(
        json.dumps(kayitlar, ensure_ascii=False), encoding="utf-8"
    )


def _kayit(proje: Path, dosya: str, kod: str, hedef: str, ozet: str = "") -> None:
    veri = [{
        "dosya": Path(dosya).name,
        "yol": dosya,
        "kod": kod,
        "karar": "Revize et",
        "okundu": True,
        "yontem": "yeniden",
        "hedef": hedef,
        **({"ozet": ozet} if ozet else {}),
    }]
    _kayitlar_yaz(proje, veri)


def _hedef_yaz(proje: Path, hedef: str, md: str, veri: dict | None = None) -> Path:
    klasor = proje / "03_YS_DOKUMANLARI" / "_kaynak"
    klasor.mkdir(parents=True, exist_ok=True)
    (klasor / f"{hedef}.md").write_text(md, encoding="utf-8")
    (klasor / f"{hedef}.json").write_text(
        json.dumps(veri or {"kimlik": {"kod": hedef}}, ensure_ascii=False), encoding="utf-8"
    )
    return klasor


def test_cumle_bolme_sayi_kisaltma_tarih():
    parcalar = hukum_izi.cumlelere_bol("İşlem yapılır. 30 gün içinde bildirilir.")
    assert len(parcalar) == 2
    assert parcalar[1].startswith("30 gün")

    birlesik = "50.000 TL üstünde Genel Müdür onaylar; acil durumda sözlü onay yeterlidir"
    assert len(hukum_izi.cumlelere_bol(birlesik)) == 2
    bulunan = dict(hukum_izi.ogeler(birlesik, ["Genel Müdür"]))
    assert "50.000 TL" in bulunan
    assert "Genel Müdür" in bulunan
    assert "acil durumda" in bulunan

    tek = "Kanun md. 5 ve m.12 ile vb. hükümler 5.2 bölümünde 02.01.2027 tarihinde uygulanır."
    assert len(hukum_izi.cumlelere_bol(tek)) == 1


@pytest.mark.parametrize("metin", [
    "Başarı oranı %95 olmalıdır.",
    "Başarı oranı % 95 olmalıdır.",
    "Başarı oranı 95% olmalıdır.",
    "Başarı oranı yüzde 95 olmalıdır.",
    "Başarı oranı Yüzde 95 olmalıdır.",
])
def test_yuzde_kaliplari_ayni_oge(metin):
    bulunan = [x for x, _ in hukum_izi.ogeler(metin)]
    assert "%95" in bulunan


def test_rol_cekim_eki_ve_tr_lower():
    roller = ["Genel Müdür", "İnsan Kaynakları Müdürü"]
    assert "Genel Müdür" in dict(hukum_izi.ogeler("Genel Müdürün onayı gerekir.", roller))
    assert "Genel Müdür" in dict(hukum_izi.ogeler("Genel Müdür'ün onayı gerekir.", roller))
    assert "Genel Müdür" not in dict(hukum_izi.ogeler("Genel Müdürlüğe iletilir.", roller))
    assert "İnsan Kaynakları Müdürü" in dict(
        hukum_izi.ogeler("İnsan Kaynakları Müdürüne bildirilir.", roller)
    )


@pytest.mark.parametrize("metin", [
    "Bölüm 5.2 incelenir.",
    "ISO 9001:2015 uygulanır.",
    "6331 sayılı Kanun geçerlidir.",
    "02.01.2027 tarihinde uygulanır.",
    "Sayfa 12 incelenir.",
])
def test_sayilmazlar_sayi_ogesi_degil(metin):
    bulunan = hukum_izi.ogeler(metin)
    assert not [x for x, _ in bulunan if not x.startswith("atıf:")]


def test_kodlar_atif_yazili_sure_ve_siklik():
    assert any(x == "PR-04" for x, _ in hukum_izi.ogeler("PR-04 uygulanır"))
    assert any(x == "FR.12" for x, _ in hukum_izi.ogeler("FR.12 doldurulur"))
    assert any(x == "01-PR-04" for x, _ in hukum_izi.ogeler("01-PR-04 geçerlidir"))
    assert not any(x in ("PR-04", "PR-041") for x, _ in hukum_izi.ogeler("PR-041 uygulanır"))
    assert any(x.startswith("atıf:") for x, _ in hukum_izi.ogeler("ISO 9001:2015"))
    assert any(x.startswith("atıf:") for x, _ in hukum_izi.ogeler("6331 sayılı"))
    sureler = dict(hukum_izi.ogeler("Kayıt yedi iş günü içinde ve altı ayda bir 85 dB altında +4 °C korunur."))
    assert "yedi iş günü" in sureler
    assert "altı ayda bir" in sureler
    assert "85 dB" in sureler
    assert "+4 °C" in sureler


def test_okunamayan_belge_value_error(tmp_path):
    bozuk = tmp_path / "bozuk.docx"
    bozuk.write_bytes(b"bozuk-docx-icerigi")
    with pytest.raises(ValueError):
        hukum_izi.hukumler(bozuk, [])
    with pytest.raises(ValueError):
        hukum_izi.hukumler(tmp_path / "yok.docx", [])

    proje = _proje(tmp_path / "proje")
    kaynak = tmp_path / "kaynak"
    kaynak.mkdir()
    (kaynak / "Bozuk.docx").write_bytes(b"bozuk")
    _kayit(proje, "Bozuk.docx", "PR-04", "YS-PR-04")
    with pytest.raises(ValueError):
        hukum_izi.taslak(proje, "YS-PR-04", kaynak)


def test_hukumler_revizyon_onay_tablosu_atlanir_kisi_adi_saklanir(tmp_path):
    yol = tmp_path / "eski.docx"
    doc = Document()
    doc.add_heading("5.2 Değerlendirme", level=1)
    doc.add_paragraph("Ahmet Yılmaz 30 gün içinde Genel Müdürün onayını alır.")

    normal = doc.add_table(rows=2, cols=2)
    normal.rows[0].cells[0].text = "Kriter"
    normal.rows[0].cells[1].text = "Süre"
    normal.rows[1].cells[0].text = "Tedarik"
    normal.rows[1].cells[1].text = "5 yıl"

    rev_tbl = doc.add_table(rows=3, cols=3)
    rev_tbl.rows[0].cells[0].text = "Revizyon No"
    rev_tbl.rows[0].cells[1].text = "Tarih"
    rev_tbl.rows[0].cells[2].text = "Açıklama"
    rev_tbl.rows[1].cells[0].text = "00"
    rev_tbl.rows[1].cells[1].text = "01.01.2025"
    rev_tbl.rows[1].cells[2].text = "İlk yayın"
    rev_tbl.rows[2].cells[0].text = "01"
    rev_tbl.rows[2].cells[1].text = "01.01.2026"
    rev_tbl.rows[2].cells[2].text = "15 gün süre eklendi"

    onay_tbl = doc.add_table(rows=3, cols=3)
    onay_tbl.rows[0].cells[0].text = "Hazırlayan"
    onay_tbl.rows[0].cells[1].text = "Kontrol Eden"
    onay_tbl.rows[0].cells[2].text = "Onaylayan"
    onay_tbl.rows[1].cells[0].text = "Kalite Uzmanı"
    onay_tbl.rows[1].cells[1].text = "Kalite Müdürü"
    onay_tbl.rows[1].cells[2].text = "Genel Müdür"
    onay_tbl.rows[2].cells[0].text = "İmza"
    onay_tbl.rows[2].cells[1].text = "İmza"
    onay_tbl.rows[2].cells[2].text = "İmza"
    doc.save(yol)

    satirlar = hukum_izi.hukumler(yol, ["Genel Müdür"])
    metinler = [x["hukum"] for x in satirlar]
    assert any("[ad]" in x for x in metinler)
    assert all("Ahmet" not in x and "Yılmaz" not in x for x in metinler)
    assert any("5 yıl" in x["ogeler"] and x["bolum"] == "5.2 Değerlendirme" for x in satirlar)
    assert all("15 gün" not in x for x in metinler)
    assert all("Kriter" not in x for x in metinler)
    assert all("Kalite Uzmanı" not in x for x in metinler)


def test_taslak_ozet_uyusmazlik_eksik_dosya_ve_goreli_yol(tmp_path):
    proje = _proje(tmp_path / "proje")
    kaynak = tmp_path / "kaynak"
    dosya = _docx_yaz(kaynak / "Alt" / "Eski.docx", "5.2 Süreç", ["Süre 30 gün içinde tamamlanır."])

    with pytest.raises(ValueError):
        hukum_izi.taslak(proje, "YS-PR-99", kaynak)

    _kayit(proje, "Alt/Yok.docx", "PR-04", "YS-PR-04")
    with pytest.raises(ValueError):
        hukum_izi.taslak(proje, "YS-PR-04", kaynak)

    _kayit(proje, "Alt/Eski.docx", "PR-04", "YS-PR-04", ozet="0" * 64)
    with pytest.raises(ValueError, match="plandan sonra değişmiş"):
        hukum_izi.taslak(proje, "YS-PR-04", kaynak)

    _kayit(proje, "Alt/Eski.docx", "PR-04", "YS-PR-04", ozet=revizyon._ozet(dosya))
    iz = json.loads(hukum_izi.taslak(proje, "YS-PR-04", kaynak).read_text(encoding="utf-8"))
    assert iz["kaynaklar"][0]["dosya"] == "Alt/Eski.docx"


def test_dogrula_silinen_satir_cift_cumle_ve_kaynakta_yok(tmp_path):
    proje = _proje(tmp_path / "proje")
    kaynak = tmp_path / "kaynak"
    dosya = _docx_yaz(
        kaynak / "Eski.docx",
        "5.2 Süreç",
        [
            "Tedarikçi 30 gün içinde değerlendirilir.",
            "Kayıtlar 5 yıl saklanır.",
            "Kayıtlar 5 yıl saklanır.",
        ],
    )
    _kayit(proje, "Eski.docx", "PR-04", "YS-PR-04", ozet=revizyon._ozet(dosya))
    iz_yolu = hukum_izi.taslak(proje, "YS-PR-04", kaynak)
    iz = json.loads(iz_yolu.read_text(encoding="utf-8"))
    assert len(iz["hukumler"]) == 3
    for h in iz["hukumler"]:
        h["yeni_yer"] = "5.2 Süreç"
        h["denetci"] = "uygun"
    iz_yolu.write_text(json.dumps(iz, ensure_ascii=False), encoding="utf-8")
    _hedef_yaz(proje, "YS-PR-04", "## Süreç\n\nTedarikçi 30 gün içinde değerlendirilir. Kayıtlar 5 yıl saklanır.")
    assert hukum_izi.dogrula(proje, "YS-PR-04", kaynak) == []

    # 1. Madde: silinen satir bildirilmeli
    silinmis = dict(iz, hukumler=iz["hukumler"][1:])
    iz_yolu.write_text(json.dumps(silinmis, ensure_ascii=False), encoding="utf-8")
    hatalar = hukum_izi.dogrula(proje, "YS-PR-04", kaynak)
    assert any("30 gün" in h and "eksik" in h for h in hatalar)

    # 1. Madde (Counter): belgede iki kez gecen cumlenin biri silinirse bildirilmeli
    tek_kopya = dict(iz, hukumler=iz["hukumler"][:2])
    iz_yolu.write_text(json.dumps(tek_kopya, ensure_ascii=False), encoding="utf-8")
    hatalar = hukum_izi.dogrula(proje, "YS-PR-04", kaynak)
    assert any("5 yıl" in h and "eksik" in h for h in hatalar)

    # 9. Madde: kaynak ozeti degismeden elle kaynakta_yok isaretlenirse yakalanmali
    isaretli = json.loads(json.dumps(iz))
    isaretli["hukumler"][0]["kaynakta_yok"] = True
    iz_yolu.write_text(json.dumps(isaretli, ensure_ascii=False), encoding="utf-8")
    hatalar = hukum_izi.dogrula(proje, "YS-PR-04", kaynak)
    assert any("30 gün" in h and "eksik" in h for h in hatalar)


def test_dogrula_bos_denetci_hata(tmp_path):
    proje = _proje(tmp_path / "proje")
    kaynak = tmp_path / "kaynak"
    dosya = _docx_yaz(kaynak / "Eski.docx", "5.2 Süreç", ["Tedarikçi 30 gün içinde değerlendirilir."])
    _kayit(proje, "Eski.docx", "PR-04", "YS-PR-04", ozet=revizyon._ozet(dosya))
    iz_yolu = hukum_izi.taslak(proje, "YS-PR-04", kaynak)
    iz = json.loads(iz_yolu.read_text(encoding="utf-8"))
    iz["hukumler"][0]["yeni_yer"] = "Süreç"
    iz["hukumler"][0]["denetci"] = ""
    iz_yolu.write_text(json.dumps(iz, ensure_ascii=False), encoding="utf-8")
    _hedef_yaz(proje, "YS-PR-04", "## Süreç\n\nTedarikçi 30 gün içinde değerlendirilir.")

    hatalar = hukum_izi.dogrula(proje, "YS-PR-04", kaynak)
    assert any("denetçi karşılaştırması yapılmamış" in h for h in hatalar)


def test_dogrula_her_oge_tam_eslesme_yuzde_ve_siklik(tmp_path):
    proje = _proje(tmp_path / "proje")
    kaynak = tmp_path / "kaynak"
    dosya = _docx_yaz(
        kaynak / "Eski.docx",
        "5.2 Süreç",
        ["Kayıtlar 5 yıl saklanır, 30 gün içinde ve her yıl %95 hedefiyle gözden geçirilir."],
    )
    _kayit(proje, "Eski.docx", "PR-04", "YS-PR-04", ozet=revizyon._ozet(dosya))
    iz_yolu = hukum_izi.taslak(proje, "YS-PR-04", kaynak)
    iz = json.loads(iz_yolu.read_text(encoding="utf-8"))
    iz["hukumler"][0]["yeni_yer"] = "Süreç"
    iz["hukumler"][0]["denetci"] = "uygun"
    iz_yolu.write_text(json.dumps(iz, ensure_ascii=False), encoding="utf-8")

    # "130 gün", "30 gün" yerine gecmez
    _hedef_yaz(proje, "YS-PR-04", "## Süreç\n\nKayıtlar 5 yıl saklanır, 130 gün içinde her yıl yüzde 95 incelenir.")
    hatalar = hukum_izi.dogrula(proje, "YS-PR-04", kaynak)
    assert any("30 gün" in h for h in hatalar)

    # Siklik ("her yıl") kaybolursa bildirilir
    _hedef_yaz(proje, "YS-PR-04", "## Süreç\n\nKayıtlar 5 yıl saklanır, 30 gün içinde yüzde 95 incelenir.")
    hatalar = hukum_izi.dogrula(proje, "YS-PR-04", kaynak)
    assert any("her yıl" in h for h in hatalar)

    # "30 (otuz) gün" ile "30 gün" ve "yüzde 95" ile "%95" esit sayilir
    _hedef_yaz(proje, "YS-PR-04", "## Süreç\n\nKayıtlar 5 yıl saklanır, 30 (otuz) gün içinde her yıl yüzde 95 incelenir.")
    assert hukum_izi.dogrula(proje, "YS-PR-04", kaynak) == []


def test_revizyon_iz_dogrula_taslak_cagirmaz(tmp_path):
    proje = _proje(tmp_path / "proje")
    kaynak = tmp_path / "kaynak"
    dosya = _docx_yaz(
        kaynak / "Eski.docx",
        "5.2 Süreç",
        ["Tedarikçi 30 gün içinde değerlendirilir.", "Kayıtlar 5 yıl saklanır."],
    )
    _kayit(proje, "Eski.docx", "PR-04", "YS-PR-04", ozet=revizyon._ozet(dosya))
    _hedef_yaz(proje, "YS-PR-04", "## Süreç\n\nTedarikçi 30 gün içinde değerlendirilir. Kayıtlar 5 yıl saklanır.")

    # Iz dosyasi yokken --dogrula dosya olusturmaz
    iz_yolu = proje / hukum_izi.IZ_KLASORU / "iz-YS-PR-04.json"
    kod_yok = revizyon.main(["iz", "--proje", str(proje), "--kaynak", str(kaynak), "--belge", "YS-PR-04", "--dogrula"])
    assert kod_yok == 2
    assert not iz_yolu.exists()

    # Taslak sonrasi bir satiri sil; --dogrula satiri geri koymaz ve 2 doner
    assert revizyon.main(["iz", "--proje", str(proje), "--kaynak", str(kaynak), "--belge", "YS-PR-04"]) == 0
    iz = json.loads(iz_yolu.read_text(encoding="utf-8"))
    iz["hukumler"] = iz["hukumler"][:1]
    iz["hukumler"][0]["yeni_yer"] = "Süreç"
    iz["hukumler"][0]["denetci"] = "uygun"
    onceki_icerik = json.dumps(iz, ensure_ascii=False)
    iz_yolu.write_text(onceki_icerik, encoding="utf-8")

    kod_ret = revizyon.main(["iz", "--proje", str(proje), "--kaynak", str(kaynak), "--belge", "YS-PR-04", "--dogrula"])
    assert kod_ret == 2
    assert iz_yolu.read_text(encoding="utf-8") == onceki_icerik


def test_elle_kaynak_denetimi_ve_taslak_korumasi(tmp_path):
    proje = _proje(tmp_path / "proje")
    kaynak = tmp_path / "kaynak"
    kaynak.mkdir()
    pdf = kaynak / "Eski.pdf"
    pdf.write_bytes(b"%PDF-kurgusal")
    _kayit(proje, "Eski.pdf", "PR-04", "YS-PR-04", ozet=revizyon._ozet(pdf))
    _hedef_yaz(proje, "YS-PR-04", "## Süreç\n\nOnay 10 gün içinde tamamlanır.")

    iz_yolu = hukum_izi.taslak(proje, "YS-PR-04", kaynak)
    iz = json.loads(iz_yolu.read_text(encoding="utf-8"))
    assert iz["kaynaklar"][0]["elle"] is True
    assert iz["hukumler"] == []

    # elle_tamam ve en az bir hukum olmadan dogrula gecmez
    hatalar = hukum_izi.dogrula(proje, "YS-PR-04", kaynak)
    assert any("elle_tamam" in h for h in hatalar)
    assert any("en az bir hüküm" in h for h in hatalar)

    # Elle hukum + elle_tamam ekle
    iz["kaynaklar"][0]["elle_tamam"] = True
    iz["hukumler"].append({
        "no": 1,
        "kaynak": "PR-04",
        "bolum": "1",
        "hukum": "Onay 10 gün içinde tamamlanır.",
        "ogeler": ["10 gün"],
        "yeni_yer": "Süreç",
        "cikarma_nedeni": "",
        "denetci": "uygun",
        "denetci_notu": "",
    })
    iz_yolu.write_text(json.dumps(iz, ensure_ascii=False), encoding="utf-8")
    assert hukum_izi.dogrula(proje, "YS-PR-04", kaynak) == []

    # taslak yeniden calisinca elle hukum kaynakta_yok olmaz ve elle_tamam korunur
    tekrar = json.loads(hukum_izi.taslak(proje, "YS-PR-04", kaynak).read_text(encoding="utf-8"))
    assert tekrar["kaynaklar"][0]["elle_tamam"] is True
    assert len(tekrar["hukumler"]) == 1
    assert tekrar["hukumler"][0].get("kaynakta_yok") is not True
    assert hukum_izi.dogrula(proje, "YS-PR-04", kaynak) == []


@pytest.mark.parametrize("neden,gecerli", [
    ("gereksiz", False),
    ("gereksiz ayrıntı", False),
    ("kısaltma yapıldı", False),
    ("sadeleştirme amaçlı", False),
    ("tekrar ediyor", False),
    ("Bu faaliyet 2026 yılında dış hizmete devredildi", True),
])
def test_cikarma_nedeni_denetimi(tmp_path, neden, gecerli):
    proje = _proje(tmp_path / "proje")
    kaynak = tmp_path / "kaynak"
    dosya = _docx_yaz(kaynak / "Eski.docx", "5.2 Süreç", ["Tedarikçi 30 gün içinde değerlendirilir."])
    _kayit(proje, "Eski.docx", "PR-04", "YS-PR-04", ozet=revizyon._ozet(dosya))
    _hedef_yaz(proje, "YS-PR-04", "## Süreç\n\nKapsam güncellendi.")
    iz_yolu = hukum_izi.taslak(proje, "YS-PR-04", kaynak)
    iz = json.loads(iz_yolu.read_text(encoding="utf-8"))
    iz["hukumler"][0]["cikarma_nedeni"] = neden
    iz["hukumler"][0]["denetci"] = "uygun"
    iz["hukumler"][0]["denetci_notu"] = "Müşteri onayı ile çıkarıldı"
    iz_yolu.write_text(json.dumps(iz, ensure_ascii=False), encoding="utf-8")

    hatalar = hukum_izi.dogrula(proje, "YS-PR-04", kaynak)
    assert (hatalar == []) is gecerli


def test_dogrula_kaynaksiz_ozet_ve_eksik_kaynak(tmp_path):
    proje = _proje(tmp_path / "proje")
    kaynak = tmp_path / "kaynak"
    a = _docx_yaz(kaynak / "A.docx", "5.2 Süreç", ["Süre 30 gün içinde tamamlanır."])
    b = _docx_yaz(kaynak / "B.docx", "5.2 Süreç", ["Tutar 50.000 TL için Genel Müdür onaylar."])
    kayitlar = [
        {"dosya": "A.docx", "yol": "A.docx", "kod": "PR-04", "okundu": True,
         "yontem": "yeniden", "hedef": "YS-PR-04", "ozet": revizyon._ozet(a)},
        {"dosya": "B.docx", "yol": "B.docx", "kod": "FR.12", "okundu": True,
         "yontem": "yeniden", "hedef": "YS-PR-04", "ozet": revizyon._ozet(b)},
    ]
    _kayitlar_yaz(proje, kayitlar)
    _hedef_yaz(proje, "YS-PR-04", "## Süreç\n\nSüre 30 gün içinde tamamlanır. Tutar 50.000 TL için onay alınır.")
    iz_yolu = hukum_izi.taslak(proje, "YS-PR-04", kaynak)
    iz = json.loads(iz_yolu.read_text(encoding="utf-8"))
    for h in iz["hukumler"]:
        h["yeni_yer"] = "Süreç"
        h["denetci"] = "uygun"
    iz_yolu.write_text(json.dumps(iz, ensure_ascii=False), encoding="utf-8")
    assert hukum_izi.dogrula(proje, "YS-PR-04") == []

    # kaynaklar icinden bir belge eksilirse kaynaksiz dogrula hata verir
    eksik_iz = dict(iz, kaynaklar=iz["kaynaklar"][:1])
    iz_yolu.write_text(json.dumps(eksik_iz, ensure_ascii=False), encoding="utf-8")
    assert any("FR.12" in h and "iz dosyasında yok" in h for h in hukum_izi.dogrula(proje, "YS-PR-04"))

    # mevcut_belgeler.json icindeki ozet degisirse kaynaksiz dogrula hata verir
    iz_yolu.write_text(json.dumps(iz, ensure_ascii=False), encoding="utf-8")
    kayitlar[0]["ozet"] = "f" * 64
    _kayitlar_yaz(proje, kayitlar)
    assert any("PR-04" in h and "tutmuyor" in h for h in hukum_izi.dogrula(proje, "YS-PR-04"))


def test_k3_tam_ad_tek_cagri_hedefsiz_atlama_ve_bozuk_json(tmp_path, monkeypatch):
    proje = _proje(tmp_path / "proje")
    profil = json.loads((proje / "00_HAFIZA" / "proje_profili.json").read_text(encoding="utf-8"))

    # Yalniz YS-PR-041 varken YS-PR-04 eslesmez
    klasor = _hedef_yaz(proje, "YS-PR-041", "## Süreç\n\nMetin 30 gün geçerlidir.")
    assert hukum_izi._yeni_metin(proje, "YS-PR-04") == (False, "")
    assert hukum_izi._basliklar(proje, "YS-PR-04") == set()

    _kayitlar_yaz(proje, [
        {"dosya": "A.docx", "yol": "A.docx", "kod": "PR-04", "okundu": True, "yontem": "yeniden", "hedef": "YS-PR-04"},
        {"dosya": "B.docx", "yol": "B.docx", "kod": "PR-05", "okundu": True, "yontem": "yeniden", "hedef": "YS-PR-04"},
        {"dosya": "C.docx", "yol": "C.docx", "kod": "PR-06", "okundu": True, "yontem": "yeniden", "yeni_kod": "YS-PR-041"},
    ])
    cagrilar: list[str] = []
    monkeypatch.setattr(hukum_izi, "dogrula", lambda kok, hedef, kaynak=None: cagrilar.append(hedef) or [])

    kapi.kapi_k3(str(klasor), profil)
    assert cagrilar == []

    # YS-PR-04 eklendiginde iki kayit olmasina ragmen dogrula yalniz bir kez cagirilir
    _hedef_yaz(proje, "YS-PR-04", "## Süreç\n\nMetin 30 gün geçerlidir.")
    kapi.kapi_k3(str(klasor), profil)
    assert cagrilar == ["YS-PR-04"]

    # Bozuk mevcut_belgeler.json (ValueError) K3'te ret olur
    (proje / "00_HAFIZA" / "mevcut_belgeler.json").write_text("{bozuk", encoding="utf-8")
    ret = kapi.kapi_k3(str(klasor), profil)
    assert any("hüküm izi denetimi çalıştırılamadı" in x for x in ret)


def test_k3_dosyasiz_mevcut_belge_sonucu_degismez(tmp_path):
    proje = _proje(tmp_path)
    profil = json.loads((proje / "00_HAFIZA" / "proje_profili.json").read_text(encoding="utf-8"))
    klasor = _hedef_yaz(proje, "YS-PR-04", "## Süreç\n\nMetin.")
    ret = kapi.kapi_k3(str(klasor), profil)
    assert "hüküm izi" not in "\n".join(ret)


def test_uctan_uca_iki_kaynak_birlestirme(tmp_path):
    proje = _proje(tmp_path / "proje")
    kaynak = tmp_path / "kaynak"
    a = _docx_yaz(
        kaynak / "A.docx",
        "5.2 Değerlendirme",
        ["Kayıtlar 5 yıl saklanır ve 30 gün içinde incelenir."],
    )
    b = _docx_yaz(
        kaynak / "B.docx",
        "5.3 Onay",
        ["Tutar 50.000 TL için Genel Müdür onaylar."],
    )
    _kayitlar_yaz(proje, [
        {"dosya": "A.docx", "yol": "A.docx", "kod": "PR-04", "karar": "Birleştir",
         "okundu": True, "yontem": "yeniden", "hedef": "YS-PR-04", "ozet": revizyon._ozet(a)},
        {"dosya": "B.docx", "yol": "B.docx", "kod": "FR.12", "karar": "Birleştir",
         "okundu": True, "yontem": "yeniden", "hedef": "YS-PR-04", "ozet": revizyon._ozet(b)},
    ])

    iz_yolu = hukum_izi.taslak(proje, "YS-PR-04", kaynak)
    iz = json.loads(iz_yolu.read_text(encoding="utf-8"))
    assert len(iz["kaynaklar"]) == 2
    assert len({h["kaynak"] for h in iz["hukumler"]}) == 2

    # Elle alanlari doldur ve taslagi ikinci kez calistir -> alanlar korunur
    for h in iz["hukumler"]:
        h["yeni_yer"] = "5.2 Süreç"
        h["denetci"] = "uygun"
    iz_yolu.write_text(json.dumps(iz, ensure_ascii=False), encoding="utf-8")
    iz = json.loads(hukum_izi.taslak(proje, "YS-PR-04", kaynak).read_text(encoding="utf-8"))
    assert all(h["yeni_yer"] == "5.2 Süreç" and h["denetci"] == "uygun" for h in iz["hukumler"])

    _hedef_yaz(
        proje,
        "YS-PR-04",
        "## 5.2 Süreç\n\nKayıtlar 5 yıl saklanır ve 30 gün içinde incelenir. Tutar 50.000 TL için onay alınır.",
    )
    assert hukum_izi.dogrula(proje, "YS-PR-04", kaynak) == []
    assert hukum_izi.dogrula(proje, "YS-PR-04") == []

    # Bir satiri sil -> dogrula bildirir
    silinmis = dict(iz, hukumler=iz["hukumler"][:1])
    iz_yolu.write_text(json.dumps(silinmis, ensure_ascii=False), encoding="utf-8")
    assert any("eksik" in h for h in hukum_izi.dogrula(proje, "YS-PR-04", kaynak))

    # Satiri geri koy; "5 yıl" kalsin, "30 gün" kaybolsun -> dogrula bildirir
    iz_yolu.write_text(json.dumps(iz, ensure_ascii=False), encoding="utf-8")
    _hedef_yaz(
        proje,
        "YS-PR-04",
        "## 5.2 Süreç\n\nKayıtlar 5 yıl saklanır. Tutar 50.000 TL için onay alınır.",
    )
    hatalar = hukum_izi.dogrula(proje, "YS-PR-04", kaynak)
    assert any("30 gün" in h for h in hatalar)

    # "30 gün" geri gelince hata listesi bos
    _hedef_yaz(
        proje,
        "YS-PR-04",
        "## 5.2 Süreç\n\nKayıtlar 5 yıl saklanır ve 30 gün içinde incelenir. Tutar 50.000 TL için onay alınır.",
    )
    assert hukum_izi.dogrula(proje, "YS-PR-04", kaynak) == []


def _tablo_hukumleri(tmp_path, satirlar):
    doc = Document()
    doc.add_heading("3. Yetkiler", 1)
    tablo = doc.add_table(rows=0, cols=len(satirlar[0]))
    for satir in satirlar:
        for hucre, metin in zip(tablo.add_row().cells, satir):
            hucre.text = metin
    yol = tmp_path / "t.docx"
    doc.save(str(yol))
    return [h["hukum"] for h in hukum_izi.hukumler(yol, ["Genel Müdür", "Birim Şefi"])]


def test_yetki_matrisi_imza_tablosu_sayilmaz(tmp_path):
    assert _tablo_hukumleri(tmp_path, [["İşlem", "Hazırlayan", "Onaylayan"], ["Satın alma", "Birim Şefi", "Genel Müdür"]]) \
        == ["Satın alma | Birim Şefi | Genel Müdür"]
    assert _tablo_hukumleri(tmp_path, [["Hazırlayan", "Onaylayan"], ["Birim Şefi", "Genel Müdür"]]) == []


def test_basliksiz_tablonun_ilk_satiri_atlanmaz(tmp_path):
    assert _tablo_hukumleri(tmp_path, [["Kayıt saklama", "5 yıl"], ["Yedekleme", "30 gün"]]) \
        == ["Kayıt saklama | 5 yıl", "Yedekleme | 30 gün"]


@pytest.mark.parametrize("yazi,sayi", [
    ("elli gün", "50 gün"), ("kırk sekiz saat", "48 saat"), ("yüz yirmi gün", "120 gün"),
    ("onbeş gün", "15 gün"), ("30 (otuz) gün", "30 gün")])
def test_yaziyla_sure_sayiyla_esit(yazi, sayi):
    ilk = [o for o, _ in hukum_izi.ogeler(f"Kayıtlar {yazi} içinde tutulur.")]
    assert [hukum_izi._oge_normal(o) for o in ilk] == [sayi]


def test_parantezdeki_kosul_silinmez():
    assert hukum_izi._oge_normal("30 (tatil hariç) gün") != hukum_izi._oge_normal("30 gün")


def test_asama_baslikli_imza_tablosu_hukum_sayilmaz(tmp_path):
    satirlar = [["Aşama", "Ad Soyad", "Unvan", "Tarih"], ["Hazırlayan", "", "Kalite Müdürü", "01.01.2024"],
                ["Onaylayan", "", "Genel Müdür", "01.01.2024"]]
    assert _tablo_hukumleri(tmp_path, satirlar) == []
    yetki = [["Aşama", "Yetkili", "Sınır"], ["Onaylayan", "Genel Müdür", "50.000 TL"]]
    assert _tablo_hukumleri(tmp_path, yetki)


def test_bozuk_iz_dosyasinin_uzerine_yazilmaz(tmp_path):
    proje, kaynak = _proje(tmp_path), tmp_path / "kaynak"
    _docx_yaz(kaynak / "PR-04.docx", "1. Kural", ["Talep 2 iş günü içinde onaylanır."])
    _kayit(proje, "PR-04.docx", "PR-04", "YS-PR-04")
    iz = proje / "00_HAFIZA" / "revizyon" / "iz-YS-PR-04.json"
    iz.parent.mkdir(parents=True, exist_ok=True)
    iz.write_text('{"hukumler": [],}', encoding="utf-8")
    with pytest.raises(ValueError, match="okunamadı"):
        hukum_izi.taslak(proje, "YS-PR-04", kaynak)
    assert iz.read_text(encoding="utf-8") == '{"hukumler": [],}'


def test_baslik_isaretli_yer_kabul_ve_bos_denetciler_tek_satir(tmp_path):
    proje, kaynak = _proje(tmp_path), tmp_path / "kaynak"
    _docx_yaz(kaynak / "PR-04.docx", "1. Kural", ["Talep 2 iş günü içinde onaylanır.", "Kayıt 5 yıl saklanır."])
    _kayit(proje, "PR-04.docx", "PR-04", "YS-PR-04")
    yol = hukum_izi.taslak(proje, "YS-PR-04", kaynak)
    _hedef_yaz(proje, "YS-PR-04", "## Uygulama\n\nTalep 2 iş günü içinde onaylanır. Kayıt 5 yıl saklanır.\n")
    veri = json.loads(yol.read_text(encoding="utf-8"))
    for h in veri["hukumler"]:
        h["yeni_yer"] = "## Uygulama"
    yol.write_text(json.dumps(veri, ensure_ascii=False), encoding="utf-8")
    assert hukum_izi.dogrula(proje, "YS-PR-04", kaynak) == ["1, 2: denetçi karşılaştırması yapılmamış (denetci boş)"]
