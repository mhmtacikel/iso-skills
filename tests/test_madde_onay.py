"""iso-standart-ekle: madde onay dosyası yazılır, okunur; liste değişince onay düşer."""
import json
import sys
from pathlib import Path

import pytest
from openpyxl import load_workbook

KOK = Path(__file__).resolve().parents[1]
SKILL = KOK / ".claude" / "skills" / "iso-standart-ekle"
sys.path.insert(0, str(SKILL / "scripts"))
import madde_onay as mo  # noqa: E402

LISTE = {
    "standart": "ISO 99999:2030",
    "maddeler": [{"no": "4.1", "ad": "Bağlam", "ad_en": "Context", "gerek": "Konular bulunur."},
                 {"no": "10.1", "ad": "İyileştirme", "ad_en": "Improvement", "gerek": "İyileştirilir."}],
    "zorunlular": [{"madde": "4.1", "bilgi": "Konular", "tur": "Belge", "karsilik": "YS-XQ-PL-00"}],
    "terimler": [{"en": "Thing", "tr": "Şey", "kisa": ""}],
}


@pytest.fixture
def dosyalar(tmp_path):
    liste = tmp_path / "iso-99999.json"
    liste.write_text(json.dumps(LISTE, ensure_ascii=False), encoding="utf-8")
    xlsx = tmp_path / "Madde Onayı.xlsx"
    assert mo.main(["yaz", str(liste), str(xlsx)]) == 0
    return liste, xlsx


def _degistir(xlsx, sayfa, hucre, deger, karar=mo.KARARLAR[0]):
    kitap = load_workbook(xlsx)
    kitap[mo.KARAR_SAYFASI][mo.KARAR_HUCRESI] = karar
    if sayfa:
        kitap[sayfa][hucre] = deger
    kitap.save(xlsx)


def test_karar_bossa_onay_yok(dosyalar):
    liste, xlsx = dosyalar
    assert mo.main(["oku", str(liste), str(xlsx)]) == 2
    assert not mo.onayli_mi(liste)


def test_onay_ve_liste_degisince_dusme(dosyalar):
    liste, xlsx = dosyalar
    _degistir(xlsx, None, None, None)
    assert mo.main(["oku", str(liste), str(xlsx)]) == 0
    assert mo.main(["durum", str(liste)]) == 0
    liste.write_text(liste.read_text(encoding="utf-8").replace("Konular bulunur", "Konular yazılır"), encoding="utf-8")
    assert mo.main(["durum", str(liste)]) == 2


def test_sohbette_verilen_onay(dosyalar):
    """Boş karar hücresi yeter; dosyadaki not veya 'Düzeltmelerim var' sohbet onayını durdurur."""
    liste, xlsx = dosyalar
    _degistir(xlsx, None, None, None, karar=mo.KARARLAR[1])
    assert mo.main(["sohbet", str(liste), str(xlsx)]) == 2
    _degistir(xlsx, "Maddeler", "E2", "Başlık eksik", karar=None)
    assert mo.main(["sohbet", str(liste), str(xlsx)]) == 2
    _degistir(xlsx, "Maddeler", "E2", None, karar=None)
    assert mo.main(["sohbet", str(liste), str(xlsx)]) == 0
    assert json.loads(mo.onay_yolu(liste).read_text(encoding="utf-8"))["yer"] == "sohbet"


@pytest.mark.parametrize("sayfa,hucre,deger,beklenen", [
    ("Maddeler", "E2", "Başlık eksik", "Başlık eksik"),                 # not
    ("Maddeler", "B3", "Başka başlık", "Başka başlık"),                 # hücre değişmiş
    ("Belge ve kayıtlar", "A5", "9.9", "yeni eklenmiş"),                # yeni satır
])
def test_duzeltme_varsa_onay_yazilmaz(dosyalar, capsys, sayfa, hucre, deger, beklenen):
    liste, xlsx = dosyalar
    _degistir(xlsx, sayfa, hucre, deger)
    assert mo.main(["oku", str(liste), str(xlsx)]) == 2
    assert beklenen in capsys.readouterr().out
    assert not mo.onayli_mi(liste)


def test_silinen_satir_gorulur(dosyalar, capsys):
    liste, xlsx = dosyalar
    kitap = load_workbook(xlsx)
    kitap[mo.KARAR_SAYFASI][mo.KARAR_HUCRESI] = mo.KARARLAR[0]
    kitap["Maddeler"].delete_rows(3)
    kitap.save(xlsx)
    assert mo.main(["oku", str(liste), str(xlsx)]) == 2
    assert "10.1" in capsys.readouterr().out


def test_sayi_olarak_kaydedilen_madde_no(dosyalar):
    """Excel '4.1'i sayıya çevirirse satır değişmiş sayılmaz."""
    liste, xlsx = dosyalar
    _degistir(xlsx, "Maddeler", "A2", 4.1)
    assert mo.oku(liste, xlsx)[1] == []


def test_var_olan_dosyanin_ustune_yazilmaz(dosyalar):
    liste, xlsx = dosyalar
    assert mo.main(["yaz", str(liste), str(xlsx)]) == 1


def test_bozuk_liste(tmp_path, capsys):
    bozuk = json.loads(json.dumps(LISTE))
    bozuk["zorunlular"][0]["madde"] = "5.5"
    yol = tmp_path / "x.json"
    yol.write_text(json.dumps(bozuk), encoding="utf-8")
    assert mo.main(["yaz", str(yol), str(tmp_path / "x.xlsx")]) == 1
    assert "5.5" in capsys.readouterr().err


@pytest.mark.parametrize("yol", sorted(p for p in (SKILL / "standartlar").glob("*.json")
                                       if not p.name.endswith(".onay.json")), ids=lambda p: p.stem)
def test_depodaki_listeler_gecerli(yol):
    mo.liste_oku(yol)
