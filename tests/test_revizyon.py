import json
import os
import sys
from pathlib import Path

import pytest
from openpyxl import load_workbook

import hafiza
import revizyon


UNVAN = "KuzeyBulut Yazılım Teknolojileri A.Ş."


def _proje(tmp_path: Path) -> Path:
    hafiza.profil_olustur(tmp_path, UNVAN, ["iso-27001"])
    return tmp_path


def _belge(dosya, karar="Revize et", kod="PR-04", maddeler=None, **ek):
    veri = {
        "dosya": dosya,
        "kod": kod,
        "maddeler": maddeler or ["iso-27001:5.2"],
        "karar": karar,
        "gerekce": "",
        "yeni_kod": "",
        "oncelik": "",
        "okundu": True,
    }
    veri.update(ek)
    return veri


def _belgeler_yaz(proje: Path, *belgeler):
    (proje / "00_HAFIZA" / "mevcut_belgeler.json").write_text(
        json.dumps(list(belgeler), ensure_ascii=False),
        encoding="utf-8",
    )


@pytest.mark.parametrize(
    "belge,sayi,beklenen",
    [
        (_belge("Politika.docx", "Koru"), 20, "koru"),
        (_belge("Eski.docx", "İptal önerisi"), 20, "iptal"),
        (_belge("Birleş.docx", "Birleştir"), 20, "yeniden"),
        (_belge("Revize.docx", "Revize et"), 10, "yerinde"),
        (_belge("Revize.docx", "Revize et"), 11, "yeniden"),
        (_belge("Revize.pdf", "Revize et"), 1, "yeniden"),
    ],
)
def test_yontem_oner(belge, sayi, beklenen):
    assert revizyon.yontem_oner(belge, sayi) == beklenen


def test_koru_kod_degistiriyorsa_yontem(tmp_path):
    assert revizyon.yontem_oner(
        _belge("Politika.docx", "Koru", yeni_kod="YS-BG-PL-01"),
        1,
    ) == "yerinde"
    assert revizyon.yontem_oner(
        _belge("Politika.pdf", "Koru", yeni_kod="YS-BG-PL-01"),
        1,
    ) == "yeniden"


def test_plan_excel_koru_kayit_cakisma_ve_uygula(tmp_path):
    proje = _proje(tmp_path)
    _belgeler_yaz(
        proje,
        _belge("Risk.xlsx", "Revize et", kod="FR-01"),
        _belge("A.docx", "Revize et", kod="PR-01", yeni_kod="YS-PR-01"),
        _belge("B.docx", "Revize et", kod="PR-02", yeni_kod="YS-PR-01"),
    )
    yol = revizyon.plan(proje)
    assert yol.exists()
    wb = load_workbook(yol)
    assert "Revizyon Planı" in wb.sheetnames
    ws = wb["Revizyon Planı"]
    satirlar = list(ws.iter_rows(min_row=5, values_only=True))
    risk = next(s for s in satirlar if s[0] == "Risk.xlsx")
    assert risk[3] == "koru"
    assert "Excel aktarımı" in risk[8]
    with pytest.raises(ValueError):
        revizyon.plan_uygula(proje)


def test_okunmamis_belge_engel_degil_atlanir(tmp_path):
    proje = _proje(tmp_path)
    _belgeler_yaz(
        proje,
        _belge("Bozuk.doc", "Revize et", okundu=False),
        _belge("Iyi.docx", "Revize et", yeni_kod="YS-PR-05"),
    )
    yol = revizyon.plan(proje)
    assert yol.exists()
    yapilan = revizyon.plan_uygula(proje)
    assert any("atlandı" in x and "Bozuk.doc" in x for x in yapilan)
    kayit = json.loads((proje / "00_HAFIZA" / "mevcut_belgeler.json").read_text(encoding="utf-8"))
    assert "yontem" not in kayit[0]
    assert kayit[1]["yontem"] in revizyon.YONTEMLER


def test_uygula_yontem_hedef_ve_ikinci_calisma(tmp_path):
    proje = _proje(tmp_path)
    _belgeler_yaz(
        proje,
        _belge("Prosedür.pdf", "Revize et", kod="PR-04", yeni_kod="YS-PR-04"),
    )
    revizyon.plan(proje)
    yapilan = revizyon.plan_uygula(proje)
    assert yapilan
    kayit = json.loads((proje / "00_HAFIZA" / "mevcut_belgeler.json").read_text(encoding="utf-8"))
    assert kayit[0]["yontem"] == "yeniden"
    assert kayit[0]["hedef"] == "YS-PR-04"
    profil = json.loads((proje / "00_HAFIZA" / "proje_profili.json").read_text(encoding="utf-8"))
    assert revizyon.plan_uygula(proje) == []
    assert sum(d.get("kod") == "YS-PR-04" for d in profil["dokumanlar"]) == 1


def test_eski_kayit_yontem_hedef_tasima(tmp_path):
    proje = _proje(tmp_path)
    eski = _belge("Eski.docx", "Koru")
    _belgeler_yaz(proje, eski)
    revizyon.plan(proje)
    revizyon.plan_uygula(proje)
    kayit = json.loads((proje / "00_HAFIZA" / "mevcut_belgeler.json").read_text(encoding="utf-8"))
    assert "yontem" in kayit[0]


def _plan_isle(proje):
    yol = revizyon._plan_yolu(proje)
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_text(json.dumps({"ozet": revizyon._plan_ozeti(revizyon._kayit(proje))}), encoding="utf-8")


def test_k2_revizyon_denetimi(tmp_path):
    proje = _proje(tmp_path)
    profil_yolu = proje / "00_HAFIZA" / "proje_profili.json"
    profil = json.loads(profil_yolu.read_text(encoding="utf-8"))
    profil["onaylar"]["revizyon"] = "2027-01-02"
    profil["dokumanlar"] = [{"kod": "YS-PR-04", "rev": "00", "durum": "planlandi"}]
    profil_yolu.write_text(json.dumps(profil, ensure_ascii=False), encoding="utf-8")
    _belgeler_yaz(
        proje,
        _belge("Prosedür.docx", "Revize et", yontem="yerinde", hedef="YS-PR-04"),
    )
    assert any("plan --uygula" in x for x in revizyon.k2_hatalari(profil, proje))
    _plan_isle(proje)
    assert revizyon.k2_hatalari(profil, proje) == []
    profil["onaylar"]["revizyon"] = "02.01.2027"
    assert any("onaylar.revizyon" in x for x in revizyon.k2_hatalari(profil, proje))


def test_plan_profili_kaydi_degistirmez_ikinci_eksi(tmp_path):
    proje = _proje(tmp_path)
    _belgeler_yaz(proje, _belge("Prosedür.docx", "Revize et", yeni_kod="YS-PR-04"))
    profil_yolu = proje / "00_HAFIZA" / "proje_profili.json"
    kayit_yolu = proje / "00_HAFIZA" / "mevcut_belgeler.json"
    profil_once = profil_yolu.read_bytes()
    kayit_once = kayit_yolu.read_bytes()
    bir = revizyon.plan(proje)
    iki = revizyon.plan(proje)
    assert bir.name == "Revizyon Planı.xlsx"
    assert iki.name == "Revizyon Planı (2).xlsx"
    assert profil_yolu.read_bytes() == profil_once
    assert kayit_yolu.read_bytes() == kayit_once


@pytest.mark.parametrize("ek,firma_kodu", [
    ({"yeni_kod": "YS-PR-04"}, None),        # firma yeni koda geciyor
    ({"hedef": "YS-PR-04"}, "PR-04"),        # firmanin kodu kaliyor
])
def test_hedef_ve_firma_kodu(tmp_path, ek, firma_kodu):
    proje = _proje(tmp_path)
    _belgeler_yaz(proje, _belge("Prosedür.pdf", kod="PR-04", **ek))
    revizyon.plan_uygula(proje)
    kayit = json.loads((proje / "00_HAFIZA" / "mevcut_belgeler.json").read_text(encoding="utf-8"))
    profil = json.loads((proje / "00_HAFIZA" / "proje_profili.json").read_text(encoding="utf-8"))
    assert kayit[0]["hedef"] == "YS-PR-04"
    satir = next(d for d in profil["dokumanlar"] if d["kod"] == "YS-PR-04")
    assert satir.get("firma_kodu") == firma_kodu


def test_hedef_kayit_planda_varsa_firma_kodu_eksikse_eklenir(tmp_path):
    proje = _proje(tmp_path)
    profil_yolu = proje / "00_HAFIZA" / "proje_profili.json"
    profil = json.loads(profil_yolu.read_text(encoding="utf-8"))
    profil["dokumanlar"] = [{"kod": "YS-PR-04", "ad": "Satın Alma", "rev": "02", "durum": "revize"}]
    profil_yolu.write_text(json.dumps(profil, ensure_ascii=False), encoding="utf-8")
    _belgeler_yaz(proje, _belge("Prosedür.pdf", "Revize et", kod="PR-04", hedef="YS-PR-04"))
    revizyon.plan_uygula(proje)
    sonuc = json.loads(profil_yolu.read_text(encoding="utf-8"))
    satir = next(d for d in sonuc["dokumanlar"] if d["kod"] == "YS-PR-04")
    assert satir["ad"] == "Satın Alma"
    assert satir["rev"] == "02"
    assert satir["firma_kodu"] == "PR-04"


def test_hedef_yok_ve_yeni_kod_gecersiz_engel(tmp_path):
    proje = _proje(tmp_path)
    _belgeler_yaz(proje, _belge("Yeniden.docx", "Birleştir", yeni_kod="PR-04"))
    revizyon.plan(proje)
    with pytest.raises(ValueError, match="hedef yok"):
        revizyon.plan_uygula(proje)


def test_ayni_son_kod_cakisma_engel(tmp_path):
    proje = _proje(tmp_path)
    _belgeler_yaz(
        proje,
        _belge("A.docx", "Revize et", kod="PR-01", yeni_kod="YS-PR-01"),
        _belge("B.docx", "Revize et", kod="PR-02", yeni_kod="YS-PR-01"),
    )
    with pytest.raises(ValueError, match="kod çakışması"):
        revizyon.plan_uygula(proje)


def test_iki_birlestirme_ayni_hedef_cakismasiz(tmp_path):
    proje = _proje(tmp_path)
    _belgeler_yaz(
        proje,
        _belge("A.docx", "Birleştir", kod="PR-01", yeni_kod="YS-PR-01", hedef="YS-PR-01"),
        _belge("B.docx", "Birleştir", kod="PR-02", yeni_kod="YS-PR-01", hedef="YS-PR-01"),
    )
    revizyon.plan_uygula(proje)


def test_birlestirme_farkli_son_kod_engeli(tmp_path):
    proje = _proje(tmp_path)
    _belgeler_yaz(
        proje,
        _belge("A.docx", "Birleştir", kod="PR-01", yeni_kod="YS-PR-A", hedef="YS-PR-01"),
        _belge("B.docx", "Birleştir", kod="PR-02", yeni_kod="YS-PR-B", hedef="YS-PR-01"),
    )
    with pytest.raises(ValueError, match="hangi kod kullanılacak"):
        revizyon.plan_uygula(proje)


def test_elle_yontem_koru_excel_yerinde(tmp_path):
    proje = _proje(tmp_path)
    _belgeler_yaz(
        proje,
        _belge("Liste.xlsx", "Revize et", yontem="yerinde"),
        _belge("Liste2.docx", "Revize et", yontem="koru"),
    )
    satirlar, _ = revizyon._satirlar(proje)
    assert satirlar[0]["Yöntem"] == "koru"
    assert satirlar[1]["Yöntem"] == "koru"


def test_degisiklik_dosyasi_gap_sayisindan_once_gelir(tmp_path):
    proje = _proje(tmp_path)
    rev = proje / "00_HAFIZA" / "revizyon"
    rev.mkdir(parents=True)
    _belgeler_yaz(proje, _belge("PR-04.docx"))
    gap = proje / "00_HAFIZA" / "gap.json"
    gap.write_text(json.dumps([{"std": "iso-27001", "madde": "5.2", "durum": "Kısmen", "dokuman": [],
                                "yapilacak": "Politikaya hedef ekleyin"}]), encoding="utf-8")
    assert revizyon._satirlar(proje)[0][0]["Yöntem"] == "yerinde"
    assert "hedef ekleyin" in revizyon._satirlar(proje)[0][0]["Yapılacak Değişiklik"]
    (rev / "1-PR-04.json").write_text(json.dumps(
        {"yol": "Prosedürler/PR-04.docx", "degisiklikler": [{"no": i} for i in range(11)]}), encoding="utf-8")
    (rev / "iz-YS-PR-04.json").write_text("[]", encoding="utf-8")
    satir = revizyon._satirlar(proje)[0][0]
    assert satir["Yöntem"] == "yeniden" and satir["_durduran_engel"]      # hedef yazilmamis


@pytest.mark.parametrize("dosya", ["gap.json", "mevcut_belgeler.json", "revizyon/1-PR-04.json"])
def test_bozuk_json_sessizce_gecilmez(tmp_path, dosya):
    proje = _proje(tmp_path)
    _belgeler_yaz(proje, _belge("PR-04.docx"))
    yol = proje / "00_HAFIZA" / dosya
    yol.parent.mkdir(exist_ok=True)
    yol.write_text("{", encoding="utf-8")
    with pytest.raises(ValueError, match="okunamadı"):
        revizyon.plan(proje)


def test_bugun_ayni_kodu_tasiyan_belgeler_cakisir_ve_dosya_degismez(tmp_path):
    proje = _proje(tmp_path)
    _belgeler_yaz(proje, _belge("A.docx", "Koru", kod="PR-01"), _belge("B.docx", kod="pr.01"))
    once = [(proje / "00_HAFIZA" / d).read_bytes() for d in ("mevcut_belgeler.json", "proje_profili.json")]
    with pytest.raises(ValueError, match="kod çakışması"):
        revizyon.plan_uygula(proje)
    assert once == [(proje / "00_HAFIZA" / d).read_bytes() for d in ("mevcut_belgeler.json", "proje_profili.json")]


def test_ayni_hedefe_giden_iki_revize_cakisir(tmp_path):
    proje = _proje(tmp_path)
    _belgeler_yaz(proje, _belge("A.pdf", kod="PR-01", hedef="YS-PR-01"), _belge("B.pdf", kod="PR-02", hedef="YS-PR-01"))
    with pytest.raises(ValueError, match="kod çakışması"):
        revizyon.plan_uygula(proje)


def test_iptal_edilen_belge_cakisma_sayilmaz(tmp_path):
    proje = _proje(tmp_path)
    _belgeler_yaz(proje, _belge("A.docx", "Koru", kod="PR-01"), _belge("B.docx", "İptal önerisi", kod="PR-01"))
    assert revizyon.plan_uygula(proje)


def test_k2_mevcut_belge_yoksa_sonuc_degismez(tmp_path):
    import kapi
    proje = _proje(tmp_path)
    profil = json.loads((proje / "00_HAFIZA" / "proje_profili.json").read_text(encoding="utf-8"))
    assert revizyon.k2_hatalari(profil, proje) == []
    once = kapi.kapi_k2(profil, proje)
    assert not any("revizyon" in x for x in once)
    _belgeler_yaz(proje, _belge("A.docx"))
    assert {x for x in kapi.kapi_k2(profil, proje) if x not in once} == set(revizyon.k2_hatalari(profil, proje))


def test_yeniden_k2_hedef_bicimi(tmp_path):
    proje = _proje(tmp_path)
    profil = json.loads((proje / "00_HAFIZA" / "proje_profili.json").read_text(encoding="utf-8"))
    _belgeler_yaz(proje, _belge("A.docx", "Revize et", yontem="yeniden", hedef="PR-04"))
    hatalar = revizyon.k2_hatalari(profil, proje)
    assert any("üretim kodu biçiminde" in h for h in hatalar)


def test_cli_cikis_kodlari(tmp_path):
    import subprocess

    betik = Path(__file__).resolve().parent.parent / "_ortak" / "scripts" / "revizyon.py"
    eksik = subprocess.run(
        [sys.executable, str(betik), "plan"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert eksik.returncode == 1

    proje = _proje(tmp_path)
    tamam = subprocess.run(
        [sys.executable, str(betik), "plan", "--proje", str(proje)],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert tamam.returncode == 0

    _belgeler_yaz(proje, _belge("A.docx", "Birleştir", yeni_kod="PR-04"))
    ret = subprocess.run(
        [sys.executable, str(betik), "plan", "--proje", str(proje), "--uygula"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert ret.returncode == 2

    _belgeler_yaz(proje, _belge("A.docx", kod="PR-01"), _belge("B.docx", kod="PR-01"))
    assert revizyon.main(["plan", "--proje", str(proje), "--uygula"]) == 2


def test_excel_ve_okunmamis_belge_digerlerini_durdurmaz(tmp_path):
    proje = _proje(tmp_path)
    _belgeler_yaz(proje, _belge("Risk.xlsx", kod="FR-01"), _belge("Bozuk.pdf", "", kod="", okundu=False),
                  _belge("A.pdf", kod="PR-01", hedef="YS-PR-01"))
    satirlar, _ = revizyon._satirlar(proje)
    assert [s["Yöntem"] for s in satirlar] == ["koru", "", "yeniden"]
    revizyon.plan_uygula(proje)
    kayit = revizyon._kayit(proje)
    assert kayit[0]["yontem"] == "koru" and "yontem" not in kayit[1] and kayit[2]["hedef"] == "YS-PR-01"


@pytest.mark.parametrize("dosya,karar,elle,beklenen", [
    ("R.xlsx", "Koru", "yerinde", "koru"), ("R.xlsx", "Revize et", "yeniden", "koru"),
    ("R.xlsx", "Revize et", "iptal", "iptal"), ("R.pdf", "Revize et", "yerinde", "yeniden"),
    ("R.docx", "Revize et", "yeniden", "yeniden")])
def test_elle_yazilan_yontem(tmp_path, dosya, karar, elle, beklenen):
    proje = _proje(tmp_path)
    _belgeler_yaz(proje, _belge(dosya, karar, yontem=elle, hedef="YS-PR-04"))
    assert revizyon._satirlar(proje)[0][0]["Yöntem"] == beklenen


def test_kodsuz_korunan_belgeye_kod_verilirse_yerinde():
    assert revizyon.yontem_oner(_belge("P.docx", "Koru", kod="", yeni_kod="PL-01"), 0) == "yerinde"
    assert revizyon.yontem_oner(_belge("R.xlsx", "Birleştir"), 0) == "koru"


def test_yazim_hatali_karar_durdurur(tmp_path):
    proje = _proje(tmp_path)
    _belgeler_yaz(proje, _belge("A.docx", "Güncelle", hedef="YS-PR-01"))
    with pytest.raises(ValueError, match="Revize et"):
        revizyon.plan_uygula(proje)


def test_ust_madde_alt_gap_satirlarina_baglanir(tmp_path):
    proje = _proje(tmp_path)
    _belgeler_yaz(proje, _belge("A.docx", maddeler=["iso-27001:6.1"]))
    (proje / "00_HAFIZA" / "gap.json").write_text(json.dumps([
        {"std": "iso-27001", "madde": m, "durum": "Yok", "dokuman": [], "yapilacak": f"iş {m}"}
        for m in ("6.1.1", "6.1.3", "7.4")]), encoding="utf-8")
    satir = revizyon._satirlar(proje)[0][0]
    assert "iş 6.1.1" in satir["Yapılacak Değişiklik"] and "iş 6.1.3" in satir["Yapılacak Değişiklik"]
    assert "iş 7.4" not in satir["Yapılacak Değişiklik"]


def test_hedef_korunan_belgenin_koduyla_cakisir(tmp_path):
    proje = _proje(tmp_path)
    _belgeler_yaz(proje, _belge("A.docx", "Koru", kod="YS-PR-01"), _belge("B.pdf", kod="PR-02", hedef="YS-PR-01"))
    with pytest.raises(ValueError, match="çakışma"):
        revizyon.plan_uygula(proje)


def test_turkce_i_farki_cakismayi_gizlemez():
    assert len({revizyon._kod_karsilastirma(x) for x in ("İSG-PR-01", "isg.pr.01", "ISG-PR-01", "ısg-pr-01")}) == 1


def test_iptal_sayfasi_yonteme_bakar_ve_formul_kacirilir(tmp_path):
    proje = _proje(tmp_path)
    _belgeler_yaz(proje, _belge("A.docx", "Revize et", kod="PR-01", yontem="iptal", gerekce="=Eski politika"),
                  _belge("B.docx", "İptal önerisi", kod="PR-02", yontem="koru"))
    ws = load_workbook(revizyon.plan(proje))["İptal Önerilenler"]
    hucreler = [h for s in ws.iter_rows() for h in s if h.value]
    assert any(h.value == "A.docx" for h in hucreler) and not any(h.value == "B.docx" for h in hucreler)
    assert not any(h.data_type == "f" for h in hucreler)


@pytest.mark.parametrize("ek", [{}, {"yontem": "yeniden", "yeni_kod": "YS-PR-04"}, {"yontem": "yerinde", "dosya": "A.pdf"}])
def test_k2_eksik_kayitlari_reddeder(tmp_path, ek):
    proje = _proje(tmp_path)
    _belgeler_yaz(proje, _belge(**{"dosya": "A.docx", **ek}))
    _plan_isle(proje)
    assert len(revizyon.k2_hatalari({"onaylar": {"revizyon": "2027-01-02"}}, proje)) == 1


@pytest.mark.parametrize("geri, beklenen", [("", "PR-04"), ("YS-PR-04", None)])
def test_geri_alinan_yeni_kod_plandan_da_kalkar(tmp_path, geri, beklenen):
    proje = _proje(tmp_path)
    kayit_yolu = proje / "00_HAFIZA" / "mevcut_belgeler.json"
    def firma_kodu():
        profil = json.loads((proje / "00_HAFIZA" / "proje_profili.json").read_text(encoding="utf-8"))
        return [d.get("firma_kodu") for d in profil["dokumanlar"] if d["kod"] == "YS-PR-04"]
    _belgeler_yaz(proje, _belge("A.docx", "Revize et", kod="PR-04", yontem="yeniden", hedef="YS-PR-04", yeni_kod="PR-14"))
    revizyon.plan_uygula(proje)
    assert firma_kodu() == ["PR-14"]
    kayit = json.loads(kayit_yolu.read_text(encoding="utf-8"))
    kayit[0]["yeni_kod"] = geri
    kayit_yolu.write_text(json.dumps(kayit, ensure_ascii=False), encoding="utf-8")
    revizyon.plan_uygula(proje)
    assert firma_kodu() == [beklenen]
