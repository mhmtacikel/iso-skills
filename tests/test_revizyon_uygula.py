import hashlib
import json
from pathlib import Path

import pytest
from docx import Document

import hafiza
import revizyon


UNVAN = "KuzeyBulut Yazılım Teknolojileri A.Ş."


def _proje(tmp_path: Path) -> Path:
    hafiza.profil_olustur(tmp_path, UNVAN, ["iso-27001"])
    return tmp_path


def _onayla(proje: Path) -> None:
    """Kayit elle degistikten sonra kullanicinin plani yeniden onaylamasi."""
    yol = revizyon._plan_yolu(proje)
    yol.write_text(json.dumps({"ozet": revizyon._plan_ozeti(revizyon._kayit(proje))}), encoding="utf-8")
    profil_yolu = proje / "00_HAFIZA" / "proje_profili.json"
    profil = json.loads(profil_yolu.read_text(encoding="utf-8"))
    profil["onaylar"]["revizyon"] = "2027-01-02"
    profil_yolu.write_text(json.dumps(profil, ensure_ascii=False), encoding="utf-8")


def _kaydet_docx(yol: Path, metin: str = "Eski metin.") -> Path:
    yol.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()
    doc.add_heading("Politika", level=1)
    doc.add_paragraph(metin)
    doc.save(str(yol))
    return yol


def _hazirla(tmp_path: Path, ad: str = "PR-04 Politika.docx", kod: str = "PR-04"):
    proje = _proje(tmp_path)
    kaynak = tmp_path / "kaynak"
    kaynak_yol = _kaydet_docx(kaynak / "Prosedürler" / ad)
    kayit = [{
        "dosya": ad,
        "kod": kod,
        "karar": "Revize et",
        "okundu": True,
        "yontem": "yerinde",
        "revizyon": "02",
        "maddeler": ["iso-27001:5.2"],
    }]
    (proje / "00_HAFIZA" / "mevcut_belgeler.json").write_text(
        json.dumps(kayit, ensure_ascii=False), encoding="utf-8")
    profil_yolu = proje / "00_HAFIZA" / "proje_profili.json"
    profil = json.loads(profil_yolu.read_text(encoding="utf-8"))
    profil["onaylar"]["revizyon"] = "2027-01-02"
    profil["onaylar"]["plan"] = "2027-01-02"
    profil_yolu.write_text(json.dumps(profil, ensure_ascii=False), encoding="utf-8")
    revizyon.plan_uygula(proje, kaynak)
    _onayla(proje)
    rev = proje / "00_HAFIZA" / "revizyon"
    rev.mkdir(parents=True, exist_ok=True)
    degisim = {
        "yol": "Prosedürler/" + ad,
        "kod": kod,
        "revizyon": "02",
        "yeni_revizyon": "03",
        "aciklama": "Değerlendirme ölçütü güncellendi.",
        "degisiklikler": [{
            "no": 1,
            "islem": "degistir",
            "bolum": "Politika",
            "eski": "Eski metin.",
            "yeni": "Yeni metin.",
            "neden": "iso-27001:5.2",
            "dayanak": "firma cevabı S-031",
        }],
    }
    (rev / f"1-{kod}.json").write_text(
        json.dumps(degisim, ensure_ascii=False), encoding="utf-8")
    return proje, kaynak, kaynak_yol


def test_plan_uygula_kaynak_yol_ozet_ve_tekrar(tmp_path):
    proje, kaynak, kaynak_yol = _hazirla(tmp_path)
    kayit = revizyon._kayit(proje)[0]
    assert kayit["yol"].startswith("Prosedürler/")
    assert kayit["ozet"] == hashlib.sha256(kaynak_yol.read_bytes()).hexdigest()
    once = (proje / "00_HAFIZA" / "mevcut_belgeler.json").read_bytes()
    assert revizyon.plan_uygula(proje, kaynak) == []
    assert (proje / "00_HAFIZA" / "mevcut_belgeler.json").read_bytes() == once


def test_uygula_temiz_izli_ozgun_degismez(tmp_path):
    proje, kaynak, kaynak_yol = _hazirla(tmp_path)
    once = hashlib.sha256(kaynak_yol.read_bytes()).hexdigest()
    sonuc = revizyon.uygula(proje, kaynak)
    assert sonuc["PR-04"]["hatalar"] == []
    elle = sonuc["PR-04"]["elle"]               # belgede revizyon no ve onay alani yok
    assert len(elle) == 2 and not any(x.startswith("elle:") for x in elle)
    assert json.loads((proje / "00_HAFIZA" / "revizyon" / "elle.json").read_text(encoding="utf-8")) == {"PR-04": elle}
    assert hashlib.sha256(kaynak_yol.read_bytes()).hexdigest() == once
    assert (proje / "07_Denetim_Hazirlik" / "Izli_Kopyalar" / "PR-04 Politika.docx").is_file()
    assert (proje / "00_HAFIZA" / "revizyon" / "temiz" / "PR-04 Politika.docx").is_file()


def test_ikinci_calisma_uzerine_yazmaz(tmp_path):
    proje, kaynak, _ = _hazirla(tmp_path)
    assert revizyon.uygula(proje, kaynak)["PR-04"]["hatalar"] == []
    sonuc = revizyon.uygula(proje, kaynak)
    assert sonuc["PR-04"]["hatalar"] == ["zaten var; yeniden üretmek için silin veya taşıyın"]


def test_reddedilirken_ikinci_belge_uretilir(tmp_path):
    proje, kaynak, _ = _hazirla(tmp_path)
    kayit = revizyon._kayit(proje)
    kayit.append({
        "dosya": "PR-05 Politika.docx", "kod": "PR-05", "karar": "Revize et",
        "okundu": True, "yontem": "yerinde", "revizyon": "02",
        "maddeler": ["iso-27001:5.2"],
    })
    (proje / "00_HAFIZA" / "mevcut_belgeler.json").write_text(
        json.dumps(kayit, ensure_ascii=False), encoding="utf-8")
    _kaydet_docx(kaynak / "PR-05 Politika.docx")
    revizyon.plan_uygula(proje, kaynak)
    _onayla(proje)
    rev = proje / "00_HAFIZA" / "revizyon"
    (rev / "2-PR-05.json").write_text(json.dumps({
        "yol": "PR-05 Politika.docx", "kod": "PR-05", "yeni_revizyon": "03",
        "aciklama": "Ölçüt güncellendi.",
        "degisiklikler": [{
            "no": 1, "islem": "degistir", "eski": "Eski metin.",
            "yeni": "Yeni metin.", "neden": "iso-27001:5.2",
            "dayanak": "firma cevabı S-032",
        }],
    }, ensure_ascii=False), encoding="utf-8")
    kayit = revizyon._kayit(proje)
    kayit[0]["ozet"] = "0" * 64
    (proje / "00_HAFIZA" / "mevcut_belgeler.json").write_text(
        json.dumps(kayit, ensure_ascii=False), encoding="utf-8")
    _onayla(proje)
    sonuc = revizyon.uygula(proje, kaynak)
    assert sonuc["PR-04"]["hatalar"]
    assert sonuc["PR-05"]["hatalar"] == []


def test_k2_onay_yoksa_hicbir_sey_uretilmez(tmp_path):
    proje, kaynak, _ = _hazirla(tmp_path)
    profil_yolu = proje / "00_HAFIZA" / "proje_profili.json"
    profil = json.loads(profil_yolu.read_text(encoding="utf-8"))
    profil["onaylar"].pop("plan", None)
    profil_yolu.write_text(json.dumps(profil), encoding="utf-8")
    with pytest.raises(ValueError, match="onaylar.plan"):
        revizyon.uygula(proje, kaynak)


@pytest.mark.parametrize("alan", ["aciklama", "degisiklikler"])
def test_bos_aciklama_ve_degisiklikler(tmp_path, alan):
    proje, kaynak, _ = _hazirla(tmp_path)
    yol = next((proje / "00_HAFIZA" / "revizyon").glob("1-*.json"))
    veri = json.loads(yol.read_text(encoding="utf-8"))
    veri[alan] = "" if alan == "aciklama" else []
    yol.write_text(json.dumps(veri), encoding="utf-8")
    assert revizyon.uygula(proje, kaynak)["PR-04"]["hatalar"]


def test_neden_dayanak_no_ve_placeholder_retleri(tmp_path):
    proje, kaynak, _ = _hazirla(tmp_path)
    yol = next((proje / "00_HAFIZA" / "revizyon").glob("1-*.json"))
    veri = json.loads(yol.read_text(encoding="utf-8"))
    veri["degisiklikler"][0].update(
        no=None,
        neden="daha iyi yazılabilir",
        dayanak="öneri",
        yeni="[DOLDURULACAK: ölçüt]",
    )
    yol.write_text(json.dumps(veri), encoding="utf-8")
    bulgu = "; ".join(revizyon.uygula(proje, kaynak)["PR-04"]["hatalar"])
    assert "no eksik" in bulgu and "neden" in bulgu
    assert "dayanak" in bulgu and "tamamlanmamış" in bulgu


def test_kisi_adi_retleri(tmp_path):
    proje, kaynak, _ = _hazirla(tmp_path)
    yol = next((proje / "00_HAFIZA" / "revizyon").glob("1-*.json"))
    veri = json.loads(yol.read_text(encoding="utf-8"))
    veri["degisiklikler"][0]["yeni"] = "Ahmet Yılmaz değerlendirme yapar."
    yol.write_text(json.dumps(veri), encoding="utf-8")
    assert "kişi adı" in "; ".join(revizyon.uygula(proje, kaynak)["PR-04"]["hatalar"])


def test_ozet_degisti_yolu_disina_cikma_ve_yanlis_kod(tmp_path):
    proje, kaynak, kaynak_yol = _hazirla(tmp_path)
    kayit = revizyon._kayit(proje)[0]
    kayit["ozet"] = "0" * 64
    (proje / "00_HAFIZA" / "mevcut_belgeler.json").write_text(
        json.dumps([kayit]), encoding="utf-8")
    _onayla(proje)
    assert "dosya plandan sonra" in "; ".join(revizyon.uygula(proje, kaynak)["PR-04"]["hatalar"])
    kayit["ozet"] = hashlib.sha256(kaynak_yol.read_bytes()).hexdigest()
    kayit["yol"] = "../gizli.docx"
    liste = next((proje / "00_HAFIZA" / "revizyon").glob("1-*.json"))
    liste.write_text(json.dumps({**json.loads(liste.read_text(encoding="utf-8")), "yol": "../gizli.docx"}), encoding="utf-8")
    (proje / "00_HAFIZA" / "mevcut_belgeler.json").write_text(
        json.dumps([kayit]), encoding="utf-8")
    _onayla(proje)
    assert "kaynak" in "; ".join(revizyon.uygula(proje, kaynak)["PR-04"]["hatalar"])
    with pytest.raises(ValueError, match="yanlış belge kodu"):
        revizyon.uygula(proje, kaynak, "YOK")


def test_ret_sonrasi_elle_kaydi_korunur(tmp_path):
    proje, kaynak, _ = _hazirla(tmp_path)
    elle = proje / "00_HAFIZA" / "revizyon" / "elle.json"
    elle.write_text(json.dumps({"PR-04": ["resim imza elle yapılacak"]}, ensure_ascii=False),
                    encoding="utf-8")
    kayit = revizyon._kayit(proje)
    kayit[0]["ozet"] = "0" * 64
    (proje / "00_HAFIZA" / "mevcut_belgeler.json").write_text(
        json.dumps(kayit), encoding="utf-8")
    _onayla(proje)
    revizyon.uygula(proje, kaynak)
    assert json.loads(elle.read_text(encoding="utf-8"))["PR-04"]


def test_bozuk_elle_json_valueerror(tmp_path):
    proje, kaynak, _ = _hazirla(tmp_path)
    elle = proje / "00_HAFIZA" / "revizyon" / "elle.json"
    elle.write_text("{", encoding="utf-8")
    with pytest.raises(ValueError, match="elle.json"):
        revizyon.uygula(proje, kaynak)


def test_bozuk_degisiklik_json_butun_komutu_durdurur(tmp_path):
    proje, kaynak, _ = _hazirla(tmp_path)
    yol = next((proje / "00_HAFIZA" / "revizyon").glob("1-*.json"))
    yol.write_text("{", encoding="utf-8")
    with pytest.raises(ValueError, match="okunamadı"):
        revizyon.uygula(proje, kaynak)


def test_ozet_degisim_onayi_dusurur(tmp_path):
    proje, kaynak, kaynak_yol = _hazirla(tmp_path)
    kaynak_yol.write_bytes(kaynak_yol.read_bytes() + b"\n")
    degisimler = revizyon.plan_uygula(proje, kaynak)
    assert any("revizyon planını yeniden onaylatın" in x for x in degisimler)
    profil = json.loads((proje / "00_HAFIZA" / "proje_profili.json").read_text(encoding="utf-8"))
    assert profil["onaylar"]["revizyon"] is None
    with pytest.raises(ValueError, match="onaylar.revizyon"):
        revizyon.uygula(proje, kaynak)


def test_bulunamayan_dosya_profil_kayit_bayt_bayt_aynidir(tmp_path):
    proje, kaynak, _ = _hazirla(tmp_path)
    kayit = revizyon._kayit(proje)
    kayit[0]["dosya"] = "Olmayan.docx"
    kayit[0].pop("yol", None)
    profil_yolu = proje / "00_HAFIZA" / "proje_profili.json"
    kayit_yolu = proje / "00_HAFIZA" / "mevcut_belgeler.json"
    kayit_yolu.write_text(json.dumps(kayit), encoding="utf-8")
    profil_once, kayit_once = profil_yolu.read_bytes(), kayit_yolu.read_bytes()
    with pytest.raises(ValueError, match="kaynak klasörde"):
        revizyon.plan_uygula(proje, kaynak)
    assert profil_yolu.read_bytes() == profil_once
    assert kayit_yolu.read_bytes() == kayit_once


def test_kisi_kontrolu_isimler_birimleri_gecirir(tmp_path):
    proje, kaynak, _ = _hazirla(tmp_path)
    yol = next((proje / "00_HAFIZA" / "revizyon").glob("1-*.json"))
    veri = json.loads(yol.read_text(encoding="utf-8"))
    veri["degisiklikler"][0]["yeni"] = (
        "Satın Alma birimi Risk Envanteri kaydını günceller. "
        "Tedarikçi Değerlendirme Formu doldurulur."
    )
    yol.write_text(json.dumps(veri), encoding="utf-8")
    sonuc = revizyon.uygula(proje, kaynak)
    assert sonuc["PR-04"]["hatalar"] == []


@pytest.mark.parametrize("metin,var", [
    ("Ahmet Yılmaz değerlendirme yapar.", True),
    ("Onay Ayşe KAYA tarafından verilir.", True),
    ("Sayın Yılmaz onaylar.", True),
    ("Satın Alma birimi Risk Envanteri kaydını günceller.", False),
    ("Tedarikçi Değerlendirme Formu doldurulur.", False),
    ("Can Güvenliği ve İş Kanunu hükümleri uygulanır.", False),
    ("Genel Müdür onaylar.", False),
])
def test_kisi_adi_duz_metinde(metin, var):
    assert revizyon._kisi_adi_var(metin) is var


def test_dosya_adinda_yalniz_tam_kod_degisir(tmp_path):
    proje, kaynak, _ = _hazirla(tmp_path, ad="PR-041 Ek.docx")
    kayit = revizyon._kayit(proje)
    kayit[0]["yeni_kod"] = "PR-09"
    (proje / "00_HAFIZA" / "mevcut_belgeler.json").write_text(json.dumps(kayit), encoding="utf-8")
    _onayla(proje)
    assert revizyon.uygula(proje, kaynak)["PR-04"]["hatalar"] == []
    assert (proje / "00_HAFIZA" / "revizyon" / "temiz" / "PR-041 Ek.docx").is_file()


def test_yolu_yazilmamis_liste_kodla_eslesir():
    belge = {"dosya": "A.docx", "yol": "01/A.docx", "kod": "PR-04"}
    assert revizyon._degisiklik_eslesmeleri(belge, [(Path("1.json"), {"kod": "pr.04", "degisiklikler": [1]})])
    assert not revizyon._degisiklik_eslesmeleri(
        belge, [(Path("1.json"), {"yol": "02/A.docx", "kod": "PR-04", "degisiklikler": [1]})])


def test_temiz_kopyada_kalan_ad_elle_is_olur(tmp_path):
    doc = Document()
    doc.add_heading("7. Dağıtım", 1)
    doc.add_paragraph("Kopya Ahmet Yılmaz tarafından saklanır.")
    yol = tmp_path / "a.docx"
    doc.save(str(yol))
    assert revizyon._kalan_adlar(yol) == ["7. Dağıtım"]


def test_antetteki_yanlis_kod_bildirilir(tmp_path, capsys):
    proje, kaynak, belge = _hazirla(tmp_path)
    doc = Document(str(belge))
    t = doc.sections[0].header.add_table(1, 2, 3000000)
    t.rows[0].cells[0].text, t.rows[0].cells[1].text = "Doküman No", "PR-02"
    doc.save(str(belge))
    assert revizyon._antet_kodlari(belge) == ["PR-02"]
    assert revizyon._yanlis_antet_kodlari(belge, "PR-02") == []
    assert revizyon._yanlis_antet_kodlari(belge, "PR-04") == ["PR-02"]
    assert any(x.startswith("UYARI: PR-04 Politika.docx: antette PR-02") for x in revizyon.plan_uygula(proje, kaynak))
    profil_yolu = proje / "00_HAFIZA" / "proje_profili.json"
    profil = json.loads(profil_yolu.read_text(encoding="utf-8"))
    profil["onaylar"]["revizyon"] = "2027-01-02"
    profil_yolu.write_text(json.dumps(profil, ensure_ascii=False), encoding="utf-8")
    assert revizyon.main(["uygula", "--proje", str(proje), "--kaynak", str(kaynak)]) == 0
    assert "ELLE: PR-04: antette PR-02 yazıyor, belgenin kodu PR-04" in capsys.readouterr().out


def test_planda_acik_izlenen_degisiklik_bildirilir(tmp_path):
    proje, kaynak, belge = _hazirla(tmp_path)
    assert not any("izlenen değişiklik" in x for x in revizyon.plan_uygula(proje, kaynak))
    doc = Document(str(belge))
    ins = doc.paragraphs[1]._p.makeelement(revizyon.qn("w:ins"), {})
    ins.append(doc.paragraphs[1].runs[0]._r)
    doc.paragraphs[1]._p.append(ins)
    doc.save(str(belge))
    assert any("izlenen değişiklik" in x for x in revizyon.plan_uygula(proje, kaynak))


def _kayit_degistir(proje, **alanlar):
    kayit = revizyon._kayit(proje)
    kayit[0].update(alanlar)
    revizyon._kayit_yaz(proje, kayit)


def _profil(proje):
    return json.loads((proje / "00_HAFIZA" / "proje_profili.json").read_text(encoding="utf-8"))


def test_onaydan_sonra_plan_degisirse_onay_duser(tmp_path):
    proje, kaynak, _ = _hazirla(tmp_path)
    _kayit_degistir(proje, yontem="iptal", karar="İptal önerisi")
    with pytest.raises(ValueError, match="revizyon planı değişmiş"):
        revizyon.uygula(proje, kaynak)
    assert any("yeniden onaylatın" in x for x in revizyon.plan_uygula(proje, kaynak))
    assert _profil(proje)["onaylar"]["revizyon"] is None


def test_programin_onerdigi_yontem_kilitlenmez(tmp_path):
    proje, kaynak, _ = _hazirla(tmp_path)
    kayit = revizyon._kayit(proje)
    kayit[0].pop("yontem")
    kayit[0].update(karar="Koru")
    revizyon._kayit_yaz(proje, kayit)
    revizyon.plan_uygula(proje, kaynak)
    assert revizyon._kayit(proje)[0]["yontem"] == "koru"
    _kayit_degistir(proje, yeni_kod="PR-09")
    revizyon.plan_uygula(proje, kaynak)
    assert revizyon._kayit(proje)[0]["yontem"] == "yerinde"
    _kayit_degistir(proje, yontem="iptal")          # kullanicinin secimi kalir
    revizyon.plan_uygula(proje, kaynak)
    assert revizyon._kayit(proje)[0]["yontem"] == "iptal"


def test_yontem_ve_kod_degisince_dokuman_plani_guncellenir(tmp_path):
    proje, kaynak, _ = _hazirla(tmp_path)
    _kayit_degistir(proje, yontem="yeniden", hedef="YS-PR-04")
    revizyon.plan_uygula(proje, kaynak)
    assert [d["firma_kodu"] for d in _profil(proje)["dokumanlar"]] == ["PR-04"]
    _kayit_degistir(proje, yeni_kod="PR-14")
    revizyon.plan_uygula(proje, kaynak)
    assert [d["firma_kodu"] for d in _profil(proje)["dokumanlar"]] == ["PR-14"]
    _kayit_degistir(proje, yontem="yerinde", yeni_kod="")
    revizyon.plan_uygula(proje, kaynak)
    assert _profil(proje)["dokumanlar"] == []


@pytest.mark.parametrize("alan, deger, ileti", [
    ("neden", "kod", "neden geçersiz"), ("dayanak", "İyi uygulama", "dayanak geçersiz"), ("dayanak", "Öneri.", "dayanak geçersiz"),
])
def test_dayanaksiz_degisiklik_reddedilir(tmp_path, alan, deger, ileti):
    proje, kaynak, _ = _hazirla(tmp_path)
    yol = next((proje / "00_HAFIZA" / "revizyon").glob("1-*.json"))
    veri = json.loads(yol.read_text(encoding="utf-8"))
    veri["degisiklikler"][0][alan] = deger
    yol.write_text(json.dumps(veri, ensure_ascii=False), encoding="utf-8")
    assert ileti in "; ".join(revizyon.uygula(proje, kaynak)["PR-04"]["hatalar"])


def test_yeni_kod_yalniz_kayitta_yazilir(tmp_path):
    proje, kaynak, _ = _hazirla(tmp_path)
    yol = next((proje / "00_HAFIZA" / "revizyon").glob("1-*.json"))
    veri = {**json.loads(yol.read_text(encoding="utf-8")), "yeni_kod": "PR-09"}
    yol.write_text(json.dumps(veri, ensure_ascii=False), encoding="utf-8")
    assert "mevcut_belgeler.json kaydına" in "; ".join(revizyon.uygula(proje, kaynak)["PR-04"]["hatalar"])


def test_belge_secimi_yerinde_degilse_hata_verir(tmp_path):
    proje, kaynak, _ = _hazirla(tmp_path)
    _kayit_degistir(proje, yontem="koru")
    _onayla(proje)
    with pytest.raises(ValueError, match="yöntemi koru"):
        revizyon.uygula(proje, kaynak, "PR-04")


@pytest.mark.parametrize("kod", ["../../disari/PR-04", "C:\\x\\PR-04", "a/PR-04"])
def test_kodla_klasor_disina_yazilamaz(tmp_path, kod):
    proje, kaynak, _ = _hazirla(tmp_path)
    _kayit_degistir(proje, yeni_kod=kod)
    with pytest.raises(ValueError, match="kullanılamayan karakter"):
        revizyon.plan_uygula(proje, kaynak)
    _onayla(proje)
    with pytest.raises(ValueError, match="kullanılamayan karakter"):
        revizyon.uygula(proje, kaynak)


def test_ayni_adli_belgeler_ayri_klasorde_durur():
    a = {"yol": "IK/Talimat.docx", "kod": "", "yontem": "yerinde"}
    b = {"yol": "BT/Talimat.docx", "kod": "", "yontem": "yerinde"}
    assert revizyon.temiz_goreli(a, [a, b], "Talimat.docx") == Path("IK/Talimat.docx")
    assert revizyon.temiz_goreli(b, [a, b], "Talimat.docx") == Path("BT/Talimat.docx")
    assert revizyon.temiz_goreli(a, [a], "Talimat.docx") == Path("Talimat.docx")
    assert revizyon._hedef_adi({"kod": "", "yeni_kod": "TL-05"}, "Talimat.docx") == "TL-05 Talimat.docx"
