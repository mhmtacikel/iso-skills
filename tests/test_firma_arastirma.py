"""Firma arastirmasi: denetim, onay, formda gosterim, dogrulama ve GAP'a gecis."""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest
from openpyxl import load_workbook

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_ortak" / "scripts"))

import firma_arastirma as fa
import gap_analizi
import hafiza
import on_bilgi as ob
import on_bilgi_form as fm

KAYNAK = {"kaynak": "https://www.ardic-metal.example/iletisim", "tarih": "2027-01-01"}
VERI = {
    "site": "https://www.ardic-metal.example", "taranan": ["https://www.ardic-metal.example/iletisim"],
    "bulgular": [
        {"soru": "S-004", "bulgu": "Sitenizde Gebze ve İzmir adresleri görünüyor.",
         "oneri": "Gebze fabrika; İzmir depo", **KAYNAK},
        {"soru": "S-005", "bulgu": "Sitenizde 40 kişi çalıştığı yazıyor.", "oneri": "40", **KAYNAK},
        {"soru": "S-006", "bulgu": "Özel izin gerektiren bir iş görünmüyor.", "oneri": "Hayır", **KAYNAK},
        {"soru": "S-010", "bulgu": "Sitenizde Satış ve Üretim bölümleri görünüyor.", **KAYNAK}],
    "ozel_sorular": [
        {"soru": "Gıdayla temas eden ürünleriniz için hangi izin veya testleriniz var?",
         "neden": "Uymanız gereken kurallar belgelere yazılır.", "ornek": "Yılda bir test raporu", "tur": "metin",
         "maddeler": ["iso-9001:8.2.2"], "bulgu": "Sitenizde gıda kalıbı ürettiğiniz yazıyor.", **KAYNAK},
        {"soru": "Yurt dışına satış yapıyor musunuz?", "neden": "Müşteri şartları buna göre yazılır.",
         "tur": "secenek", "secenekler": ["Evet", "Hayır"], "maddeler": ["iso-9001:4.2"],
         "bulgu": "Siteniz İngilizce de yayımlanıyor.", **KAYNAK}],
    "bulunamayan": ["Faaliyet kodu"]}


@pytest.fixture
def proje(tmp_path: Path) -> Path:
    hafiza.profil_olustur(tmp_path, "Ardıç Metal Sanayi A.Ş.", ["iso-9001"])
    return tmp_path


def yaz(proje: Path, **ek) -> dict:
    veri = {**copy.deepcopy(VERI), **ek}
    (proje / fa.DOSYA).write_text(json.dumps(veri, ensure_ascii=False), encoding="utf-8")
    return veri


def onayli_form(proje: Path, **ek) -> Path:
    yaz(proje, **ek)
    ob.arastirma_onayla(proje)
    return ob.form_uret(proje, "baslangic")


def bul(wb, anahtar: str):
    return next((ws, r) for ws in wb.worksheets[:-1] for r in range(1, ws.max_row + 1)
                if ws.cell(r, 1).value == anahtar)


def doldur(yol: Path, **cevaplar) -> Path:
    wb = load_workbook(yol)
    for anahtar, deger in cevaplar.items():
        ws, r = bul(wb, anahtar.replace("_", "-"))
        ws.cell(r, 4).value = deger
    wb.save(yol)
    return yol


def osint(proje: Path) -> dict:
    return hafiza.profil_oku(proje / "00_HAFIZA" / "proje_profili.json")["osint"]


def test_arastirma_karari_olmadan_form_basilmaz(proje, capsys):
    assert ob.main(["form", "--proje", str(proje), "--asama", "baslangic"]) == 2
    assert "Önce firmayı araştırın" in capsys.readouterr().err
    yaz(proje)                                                  # taslak yetmez, onay gerekir
    with pytest.raises(ValueError, match="Önce firmayı araştırın"):
        ob.form_uret(proje, "baslangic")
    assert not (proje / "00_HAFIZA" / "formlar").exists()


def test_sonucsuz_arastirmada_form_bankadaki_sorularla_basilir(proje):
    assert ob.main(["arastirma", "--proje", str(proje), "--sonucsuz", "Firmanın sitesi yok"]) == 0
    assert osint(proje)["durum"] == "atlandi" and osint(proje)["neden"] == "Firmanın sitesi yok"
    assert ob.oku_kayit(proje) is None                          # form istemeyen projede K1 kilitlenmez
    assert not hafiza.profil_dogrula(hafiza.profil_oku(proje / "00_HAFIZA" / "proje_profili.json"))
    wb = load_workbook(ob.form_uret(proje, "baslangic"))
    assert fm.OZEL_SAYFA not in wb.sheetnames
    assert not any("7. Bazı" in str(h.value) for s in wb["Başlarken"].iter_rows() for h in s)


@pytest.mark.parametrize("osint_", [{"durum": "atlandi"}, {"durum": "tamam", "rapor": "00_HAFIZA/osint.md"}])
def test_eski_projede_form_durmaz(proje, osint_):
    yol = proje / "00_HAFIZA" / "proje_profili.json"
    p = hafiza.profil_oku(yol)
    p["osint"].update(osint_)
    hafiza.profil_yaz(yol, p)
    assert ob.form_uret(proje, "baslangic").is_file()


def test_ozet_ve_onay_komutlari(proje, capsys):
    assert ob.main(["arastirma", "--proje", str(proje), "--sablon"]) == 0
    assert "S-004 (metin)" in capsys.readouterr().out
    yaz(proje)
    assert ob.main(["arastirma", "--proje", str(proje)]) == 0
    cikti = capsys.readouterr().out
    assert "Gebze fabrika; İzmir depo" in cikti and "iso-9001:8.2.2" in cikti and "Faaliyet kodu" in cikti
    assert osint(proje)["durum"] == "yok"                       # ozet onay degildir
    assert ob.main(["arastirma", "--proje", str(proje), "--sablon"]) == 0
    assert json.loads((proje / fa.DOSYA).read_text(encoding="utf-8"))["bulgular"]      # dolu dosya ezilmez
    assert ob.main(["arastirma", "--proje", str(proje), "--onayla"]) == 0
    assert osint(proje) == {"durum": "tamam", "rapor": fa.DOSYA}
    assert ob.oku_kayit(proje) is None and ob.bekleyen_dokumanlar(proje) == {}      # kapilar formu beklemez


def test_yanlis_firma_arastirmasi_geri_alinir(proje):
    onayli_form(proje)
    ob.arastirma_sonucsuz(proje, "Araştırılan firma başkaymış")
    wb = load_workbook(ob.form_uret(proje, "baslangic"))
    assert fm.OZEL_SAYFA not in wb.sheetnames
    assert "Gebze ve İzmir" not in " ".join(str(h.value) for s in wb["Firma"].iter_rows() for h in s)


def test_onayli_arastirmanin_dosyasi_silinirse_form_basilmaz(proje):
    onayli_form(proje)
    (proje / fa.DOSYA).unlink()
    with pytest.raises(ValueError, match="silinmiş"):
        ob.form_uret(proje, "baslangic")


def test_yalniz_secenekli_oneride_dogru_adimi_basilmaz(proje):
    wb = load_workbook(onayli_form(proje, bulgular=[VERI["bulgular"][2]]))
    assert not any("7. Bazı" in str(h.value) for s in wb["Başlarken"].iter_rows() for h in s)
    ws, r = bul(wb, "S-006")
    assert "listeden \"Hayır\" seçin" in ws.cell(r + 1, 4).value


def test_listeden_cikan_cevapli_ozel_soru_kaybolmaz(proje):
    onayli_form(proje)
    ob.cevapla(proje, "F-01", "Her yıl test yaptırıyoruz")
    yaz(proje, ozel_sorular=[])
    ob.arastirma_onayla(proje)
    assert "F-01" in {x["madde"]: x for x in gap_analizi.taslak(proje)}["8.2.2"]["kanit"]


def test_unvan_sorusunda_kisi_adi_onerilemez(proje, monkeypatch):
    import soru_bankasi
    banka = [{**s, "soru": "Kaliteden hangi unvan sorumlu?"} if s["no"] == "S-004" else s for s in soru_bankasi.yukle()]
    monkeypatch.setattr(soru_bankasi, "yukle", lambda: list(banka))
    yaz(proje, bulgular=[{**VERI["bulgular"][0], "oneri": "Ahmet Yılmaz"}])
    with pytest.raises(ValueError, match="kişi adı"):
        ob.arastirma_onayla(proje)


def test_onaydan_sonra_degisen_dosya_yeniden_onay_ister(proje):
    onayli_form(proje)
    yaz(proje, bulgular=VERI["bulgular"][:1])
    with pytest.raises(ValueError, match="onaydan sonra değişmiş"):
        ob.form_uret(proje, "baslangic")
    ob.arastirma_onayla(proje)
    assert ob.form_uret(proje, "baslangic").is_file()


def test_formda_bulgu_kaynak_ve_ozel_sayfa(proje):
    wb = load_workbook(onayli_form(proje))
    ws, r = bul(wb, "S-004")
    notu = ws.cell(r + 1, 4).value
    assert "Gebze ve İzmir adresleri" in notu and "kaynak: ardic-metal.example, 01.01.2027" in notu
    assert "\"Doğru\" seçin" in notu and ws.cell(r, 4).value is None      # cevap hucresi bos kalir
    assert "Örnek:" not in notu
    ws, r = bul(wb, "F-01")
    assert ws.title == fm.OZEL_SAYFA and "gıda kalıbı" in ws.cell(r + 1, 4).value
    metin = " ".join(str(h.value) for s in wb["Başlarken"].iter_rows() for h in s if h.value)
    assert "Siz doğrulamadan hiçbirini kullanmayız" in metin and fm.OZEL_SAYFA in metin
    assert "iso-9001:" not in " ".join(str(h.value) for x in wb.worksheets[:-1] for s in x.iter_rows() for h in s)


def test_dogrulanmayan_bulgu_cevap_sayilmaz(proje):
    yol = onayli_form(proje)
    sonuc = ob.form_oku(proje, yol)
    assert sonuc["yeni"] == [] and sonuc["hatali"] == [] and ob.oku_kayit(proje) is None
    eksik = {x["no"] for g in ("temel", "dokuman", "yararli") for x in ob.eksikler(proje)[g]}
    assert {"S-004", "S-005", "F-01"} <= eksik


def test_dogru_cevabi_gosterilen_oneriyi_kaydeder(proje):
    yol = doldur(onayli_form(proje), S_004="Doğru", S_005="doğru", S_006="Hayır", F_01="Yılda bir test", F_02="Evet")
    assert ob.form_oku(proje, yol)["hatali"] == []
    c = {k: v["deger"] for k, v in ob.oku_kayit(proje)["cevaplar"].items()}
    assert c == {"S-004": "Gebze fabrika; İzmir depo", "S-005": 40, "S-006": "Hayır", "F-01": "Yılda bir test",
                 "F-02": "Evet"}


def test_firma_duzeltirse_duzeltme_gecer(proje):
    yol = doldur(onayli_form(proje), S_004="Yalnız Gebze fabrika")
    ob.form_oku(proje, yol)
    assert ob.oku_kayit(proje)["cevaplar"]["S-004"]["deger"] == "Yalnız Gebze fabrika"


def test_eski_formdaki_dogru_eski_oneriyi_onaylar(proje):
    """Arastirma form gonderildikten sonra degisse de firmanin gordugu bilgi kaydedilir."""
    yol = doldur(onayli_form(proje), S_005="Doğru")
    yaz(proje, bulgular=[{**VERI["bulgular"][1], "oneri": "55"}])
    ob.arastirma_onayla(proje)
    ob.form_oku(proje, yol)
    assert ob.oku_kayit(proje)["cevaplar"]["S-005"]["deger"] == 40


def test_ozel_soru_numarasi_baska_soruya_verilmez(proje):
    onayli_form(proje)
    a, b = VERI["ozel_sorular"]
    yeni = {**a, "soru": "Kalıpların bakımını kim yapıyor?"}
    yaz(proje, ozel_sorular=[yeni, b])
    assert [x["no"] for x in ob.arastirma_onayla(proje)["ozel_sorular"]] == ["F-03", "F-02"]
    yaz(proje, ozel_sorular=[a])
    assert [x["no"] for x in ob.arastirma_onayla(proje)["ozel_sorular"]] == ["F-01"]


def test_ozel_soru_gorusmede_cevaplanir_ve_gapta_beyan_olur(proje):
    onayli_form(proje)
    once = {x["madde"]: x for x in gap_analizi.taslak(proje)}["8.2.2"]
    ob.cevapla(proje, "F-01", "Her yıl test yaptırıyoruz")
    satir = {x["madde"]: x for x in gap_analizi.taslak(proje)}["8.2.2"]
    assert "F-01" not in once["kanit"]
    assert satir["durum"] == "Kısmen" and satir["dayanak"] == gap_analizi.BEYAN and "F-01" in satir["kanit"]


@pytest.mark.parametrize("alan, sira, ek, beklenen", [
    ("bulgular", 0, {"soru": "S-999"}, "böyle bir soru yok"),
    ("bulgular", 0, {"kaynak": "firma söyledi"}, "https://"),
    ("bulgular", 0, {"kaynak": ""}, "kaynak boş"),
    ("bulgular", 0, {"tarih": "2999-01-01"}, "gelecekte"),
    ("bulgular", 1, {"oneri": "kırk"}, "oneri"),
    ("bulgular", 2, {"oneri": "Belki"}, "listeden seçin"),
    ("bulgular", 3, {"oneri": "Satış"}, "tablo veya dosya"),
    ("bulgular", 0, {"bulgu": "Yetkili Ayşe Hanım görünüyor."}, "kişi adı"),
    ("bulgular", 0, {"bulgu": "İletişim: satis@ardic.example.com"}, "kişi adı"),
    ("bulgular", 0, {"bulgu": "Hat: 0532-123-45-67"}, "cep telefonu"),
    ("bulgular", 1, {"oneri": 40}, "tırnak içinde"),
    ("bulgular", 2, {"oneri": False}, "tırnak içinde"),
    ("bulgular", 0, {"oneri": "   "}, "tırnak içinde"),
    ("bulgular", 0, {"oneri": {"ad": "x"}}, "tırnak içinde"),
    ("ozel_sorular", 1, {"secenekler": ["Ahmet Bey", "Hayır"]}, "kişi adı"),
    ("ozel_sorular", 0, {"maddeler": ["iso-14001:6.1.2"]}, "projede olmayan standart"),
    ("ozel_sorular", 0, {"maddeler": ["iso-9001:99.9"]}, "olmayan madde"),
    ("ozel_sorular", 0, {"maddeler": []}, "en az bir standart maddesi"),
    ("ozel_sorular", 0, {"tur": "tablo"}, "tur şunlardan biri"),
    ("ozel_sorular", 1, {"secenekler": []}, "seçenek"),
])
def test_hatali_arastirma_onaylanmaz(proje, alan, sira, ek, beklenen):
    veri = copy.deepcopy(VERI)
    veri[alan][sira].update(ek)
    yaz(proje, **{alan: veri[alan]})
    with pytest.raises(ValueError, match=beklenen):
        ob.arastirma_onayla(proje)
    assert osint(proje)["durum"] == "yok"


def test_en_cok_on_ozel_soru(proje):
    yaz(proje, ozel_sorular=[{**VERI["ozel_sorular"][0], "soru": f"{i}. soru nedir?"} for i in range(11)])
    with pytest.raises(ValueError, match="en çok 10"):
        ob.arastirma_onayla(proje)


def test_bos_arastirma_onaylanmaz(proje):
    yaz(proje, bulgular=[], ozel_sorular=[])
    with pytest.raises(ValueError, match="sonucsuz"):
        ob.arastirma_onayla(proje)
