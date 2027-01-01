#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""27701 hukuki metinleri: envanterden uretim, dayanak kontrolleri ve sayfa duzeni."""
from __future__ import annotations

import copy
import json
import subprocess
import sys
from pathlib import Path

import pytest
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

from conftest import KOK

SKILL = KOK / "skills" / "iso-27701-dokuman-seti"
if str(SKILL / "scripts") not in sys.path:
    sys.path.append(str(SKILL / "scripts"))

import hukuki_metin as hm  # noqa: E402

ORNEK = json.loads((KOK / "tests" / "fikstur" / "hukuki" / "kuzeybulut.json").read_text(encoding="utf-8"))


@pytest.fixture
def veri() -> dict:
    return copy.deepcopy(ORNEK)


def _hatalar(v: dict, *kodlar: str) -> str:
    return "\n".join(hm.hatalar(v["profil"], v["cevap"], v["envanter"], v["aktarim"], list(kodlar) or None))


def _uret(v: dict, hedef: Path, *kodlar: str) -> dict[str, Path]:
    yollar = hm.uret(v["profil"], v["cevap"], v["envanter"], v["aktarim"], hedef, list(kodlar) or None)
    return {hm.dosya_kodu(y): Path(y) for y in yollar}


def _metin(yol: Path) -> str:
    return "\n".join("".join(t.text or "" for t in p.iter(qn("w:t")))
                     for p in Document(str(yol)).element.body.iter(qn("w:p")))


# ------------------------------------------------------------------ dayanak
def test_ornek_veri_hatasizdir(veri):
    assert _hatalar(veri) == ""


@pytest.mark.parametrize("alan,deger,beklenen", [
    ("Hukuki Sebep", "", "hukuki sebep boş"),
    ("Hukuki Sebep", "KVKK m.5 ve m.6", "bent"),
    ("Hukuki Sebep", "m.5/2-a; m.5/2-c; m.5/2-ç; m.5/2-f", "toplu"),
    ("Hukuki Sebep", "m.5/1 Açık rıza; m.5/2-c Sözleşmenin kurulması/ifası", "ayrı faaliyet"),
    ("İşleme Amacı", "Bordro hazırlanması ve benzeri amaçlar", "ucu açık"),
    ("Veri Kategorileri", "Kimlik", "açıkça"),
    ("Toplama Yöntemi", "", "Toplama Yöntemi"),
    ("Özel Nitelikli Var mı", "Var", "m.6/3"),
    ("Veri Kategorileri", "Biyometrik (parmak izi)", "ölçülülük"),
])
def test_hatali_envanter_satiri_reddedilir(veri, alan, deger, beklenen):
    veri["envanter"][0][alan] = deger
    assert beklenen in _hatalar(veri)


def test_yurt_disi_aktarim_dayanaksiz_basilmaz(veri):
    satir = next(s for s in veri["envanter"] if s["Yurt Dışına Aktarım"] == "Var")
    veri["aktarim"] = []
    assert satir["İF No"] in _hatalar(veri) and "m.9" in _hatalar(veri)


def test_surekli_aktarim_istisnai_hale_dayanamaz(veri):
    veri["aktarim"][0].update({"Hukuki Dayanak (m.9)": "İstisnai hâl", "Aktarım Sıklığı": "Sürekli"})
    assert "arızi" in _hatalar(veri)


def test_standart_sozlesme_bildirimi_eksikse_uyarir(veri):
    veri["aktarim"][0]["Kurul Bildirim/İzin Durumu"] = "Beklemede"
    assert "beş iş günü" in "\n".join(hm.uyarilar(veri["envanter"], veri["aktarim"]))


def test_hata_varsa_dosya_yazilmaz(veri, tmp_path):
    veri["envanter"][0]["Hukuki Sebep"] = ""
    with pytest.raises(hm.MetinHatasi):
        _uret(veri, tmp_path)
    assert list(tmp_path.iterdir()) == []


# --------------------------------------------------------------- aydinlatma
def test_aydinlatma_envanterle_ayni_bilgiyi_verir(veri, tmp_path):
    yol = _uret(veri, tmp_path, "YS-KV-FR-01-01")["YS-KV-FR-01-01"]
    tablo = next(t for t in Document(str(yol)).tables if t.cell(0, 0).text == "İşleme amacı")
    beklenen = [s for s in veri["envanter"] if "Çalışan" in hm.parcala(s["İlgili Kişi Grubu"])
                and s["Kuruluşun Rolü"] != "Veri işleyen" and s["İF No"] not in ("İF-16", "İF-18")]
    assert [r.cells[0].text for r in tablo.rows[1:]] == [s["İşleme Amacı"] for s in beklenen]
    assert [r.cells[1].text for r in tablo.rows[1:]] == [s["Veri Kategorileri"] for s in beklenen]
    assert all("KVKK m." in r.cells[2].text for r in tablo.rows[1:])


def test_aydinlatma_onay_istemez_ve_baslik_sirasi_karardaki_gibidir(veri, tmp_path):
    yol = _uret(veri, tmp_path, "YS-KV-FR-01-01")["YS-KV-FR-01-01"]
    metin = _metin(yol)
    basliklar = [p.text for p in Document(str(yol)).paragraphs if p.style.name == "Heading 1"]
    assert [b.split(". ", 1)[0] for b in basliklar] == ["1", "2", "3", "4", "5"]
    assert "okudum ve anladım" in metin and "kabul ediyorum" not in metin
    assert "Açık rıza veriyorum" not in metin
    assert "11. maddesi" in metin and hm.metin_hatalari(metin, "aydinlatma") == []


def test_musteri_adina_islenen_veri_aydinlatmaya_girmez(veri, tmp_path):
    metin = _metin(_uret(veri, tmp_path, "YS-KV-FR-01-01")["YS-KV-FR-01-01"])
    isleyen = next(s for s in veri["envanter"] if s["Kuruluşun Rolü"] == "Veri işleyen")
    assert isleyen["İşleme Amacı"] not in metin


# --------------------------------------------------------------------- riza
def test_riza_yalniz_riza_dayanakli_faaliyeti_icerir(veri, tmp_path):
    metin = _metin(_uret(veri, tmp_path, "YS-KV-FR-02-01")["YS-KV-FR-02-01"])
    rizali = [s for s in veri["envanter"] if hm.riza_mi(s) and "Çalışan" in hm.parcala(s["İlgili Kişi Grubu"])]
    assert metin.count("Açık rıza veriyorum") == metin.count("Açık rıza vermiyorum") == len(rizali) > 0
    for s in veri["envanter"]:
        if not hm.riza_mi(s):
            assert s["İşleme Amacı"] not in metin
    assert "geri al" in metin and hm.metin_hatalari(metin, "riza") == []


def test_riza_dayanagi_yoksa_riza_metni_uretilmez(veri, tmp_path):
    veri["envanter"] = [s for s in veri["envanter"] if not hm.riza_mi(s)]
    veri["cevap"]["cerezler"] = []
    assert not any(k.startswith("YS-KV-FR-02") for k in _uret(veri, tmp_path))


def test_riza_vermemenin_sonucu_yazilmadan_basilmaz(veri):
    veri["cevap"]["riza_sonucu"] = {}
    assert "riza_sonucu" in _hatalar(veri, "YS-KV-FR-02-01")


# ---------------------------------------------------------------- sozlesme
def test_sozlesmede_madde_fikra_ve_bent_duzeni(veri, tmp_path):
    yol = _uret(veri, tmp_path, "YS-KV-FR-08-01")["YS-KV-FR-08-01"]
    d = Document(str(yol))
    maddeler = [p.text for p in d.paragraphs if p.text.startswith("MADDE ")]
    assert [m.split(" – ")[0] for m in maddeler] == [f"MADDE {i}" for i in range(1, len(maddeler) + 1)]
    bentler = [p.text.split("\t")[0] for p in d.paragraphs if p.style.name == "YS Bent"]
    assert bentler[:4] == ["a)", "b)", "c)", "ç)"]
    fikra = next(p for p in d.paragraphs if p.text.startswith("(1)"))
    assert fikra.style.paragraph_format.alignment == WD_ALIGN_PARAGRAPH.JUSTIFY
    assert "{{" not in _metin(yol) and "[FİRMAYA ÖZEL" not in _metin(yol)


def test_sozlesme_eki_yalniz_secilen_faaliyetleri_tasir(veri, tmp_path):
    metin = _metin(_uret(veri, tmp_path, "YS-KV-FR-08-01")["YS-KV-FR-08-01"])
    secilen = set(veri["cevap"]["veri_isleyenler"][0]["faaliyetler"])
    for s in veri["envanter"]:
        assert (s["İşleme Amacı"] in metin) == (s["İF No"] in secilen)


def test_harfler_turk_alfabesine_gore_ilerler():
    assert [hm.bent_harfi(i) for i in range(10)] == list("abcçdefgğh")


# -------------------------------------------------------------- sayfa duzeni
def test_antet_var_kapak_ve_kontrolsuz_kopya_ibaresi_yok(veri, tmp_path):
    for kod, yol in _uret(veri, tmp_path).items():
        d = Document(str(yol))
        s = d.sections[0]
        antet = "".join(t.text or "" for t in s.header._element.iter(qn("w:t")))
        alt = "".join(t.text or "" for t in s.footer._element.iter(qn("w:t")))
        assert kod in antet and not s.different_first_page_header_footer
        assert "kontrolsüz" not in alt and "Sayfa" in alt
        assert ("Halka Açık" in alt) == kod.startswith(("YS-KV-FR-01", "YS-KV-FR-16"))


# ------------------------------------------------------------- yasak kalip
@pytest.mark.parametrize("metin,tur", [
    ("Aydınlatma metnini okudum ve kabul ediyorum.", "aydinlatma"),
    ("Kişisel verilerimin işlenmesine açık rıza veriyorum.", "aydinlatma"),
    ("Sağlık ve cinsel hayat dışındaki kişisel veriler kanunlarda öngörülen hâllerde işlenir.", "sozlesme"),
    ("Yeterli koruma bulunmayan ülkelere aktarım için açık rızanız alınır.", "sozlesme"),
    ("Verileriniz KVKK'nın 5. ve 6. maddelerinde belirtilen işleme şartları kapsamında işlenir.", "aydinlatma"),
])
def test_eski_ve_hukuka_aykiri_kalip_yakalanir(metin, tur):
    assert hm.metin_hatalari(metin, tur)


def test_imza_alani_son_maddeden_ayrilmaz_ve_bos_sayfa_acmaz(veri, tmp_path):
    yollar = _uret(veri, tmp_path)
    d = Document(str(yollar["YS-KV-FR-08-01"]))
    son = [p for p in d.paragraphs if p.style.name == "YS Fikra"][-1]
    assert son.text.startswith("(2) İki nüsha") or "İki nüsha" in son.text
    assert son.paragraph_format.keep_with_next
    for yol in yollar.values():
        d = Document(str(yol))
        if d.element.body[-2].getprevious().tag == qn("w:tbl"):
            assert d.paragraphs[-1].paragraph_format.line_spacing.pt <= 1


# ------------------------------------------------------- sonraki metinler
EGE = json.loads((KOK / "tests" / "fikstur" / "hukuki" / "egedokum.json").read_text(encoding="utf-8"))
HEPSI = {f"YS-KV-FR-{k}" for k in (
    "01-01 01-02 01-03 01-04 01-05 01-06 01-07 01-11 02-01 02-02 02-06 08-01 09-01 11-01 "
    "13-01 13-02 13-03 13-04 14-01 15 16").split()}


def test_firmanin_butun_metinleri_uretilir_ve_isaret_kalmaz(veri, tmp_path):
    yollar = _uret(veri, tmp_path)
    assert set(yollar) == HEPSI
    for kod, yol in yollar.items():
        metin = _metin(yol)
        assert "{{" not in metin and "}}" not in metin and "DOLDURULACAK" not in metin, kod
        tur = hm.metinler(veri["cevap"], veri["envanter"])[kod]["tur"]
        assert hm.metin_hatalari(metin, tur) == [], kod


def test_uretilen_metinler_k4_taramasinda_bloker_vermez(veri, tmp_path):
    import tutarlilik_tarama as tt
    _uret(veri, tmp_path)
    bloker = tt.tara(str(tmp_path), {"unvan": veri["profil"]["firma"]["unvan"]})["bloker"]
    # Yalniz hukuki metinler basildi; envanter gibi baska dosyalara atiflar bu klasorde cozulemez.
    assert not {k: v for k, v in bloker.items() if not k.startswith(("5 ", "6 "))}, bloker


def test_tarama_elle_yazilmis_hukuka_aykiri_metni_bloker_yapar(tmp_path):
    import tutarlilik_tarama as tt
    d = Document()
    d.add_paragraph("Aydınlatma metnini okudum ve kabul ediyorum.")
    d.save(str(tmp_path / "YS-KV-FR-01-01 Çalışan Aydınlatma Metni.docx"))
    assert any(k.startswith("29 ") for k in tt.tara(str(tmp_path), {})["bloker"])


def test_iki_firmanin_metni_birbirinin_kopyasi_degildir(veri, tmp_path):
    kb, ege = _uret(veri, tmp_path / "a"), _uret(copy.deepcopy(EGE), tmp_path / "b")
    assert set(ege) == {f"YS-KV-FR-{k}" for k in ("01-01", "01-05", "01-09", "13-01", "14-01", "15", "16")}
    a, b = _metin(kb["YS-KV-FR-01-01"]), _metin(ege["YS-KV-FR-01-01"])
    assert "Döküm hattında" in b and "Döküm" not in a and "KuzeyBulut" not in b


def test_ayri_metne_alinan_faaliyet_genel_metinde_tekrarlanmaz(veri, tmp_path):
    yollar = _uret(veri, tmp_path, "YS-KV-FR-01-01", "YS-KV-FR-01-11")
    amac = next(s for s in veri["envanter"] if s["İF No"] == "İF-16")["İşleme Amacı"]
    genel = _metin(yollar["YS-KV-FR-01-01"])
    assert amac not in genel and "YS-KV-FR-01-11" in genel
    ayri = _metin(yollar["YS-KV-FR-01-11"])
    assert amac in ayri and "içeriğe erişimin zorunlu olduğu istisnai" in ayri and "somut" in ayri


def test_iletisim_denetimi_genel_metinde_kalamaz_ve_rizaya_dayanamaz(veri):
    v = copy.deepcopy(veri)
    v["cevap"]["ek_aydinlatmalar"].pop("YS-KV-FR-01-11")
    assert "2026/2035" in _hatalar(v)
    veri["envanter"][15]["Hukuki Sebep"] = "m.5/1 Açık rıza"
    assert "açık rıza esas alınmaz" in _hatalar(veri)
    veri["cevap"]["iletisim_denetimi"] = {}
    assert "iletisim_denetimi.icerik_halleri" in _hatalar(veri)


@pytest.mark.parametrize("sebep,nitelik", [("m.6/3-a Açık rıza (özel nitelikli)", "Var"), ("m.5/2-ç Hukuki yükümlülük", "Yok")])
def test_biyometrik_mesai_takibi_riza_olsa_da_reddedilir(veri, sebep, nitelik):
    veri["envanter"][0].update({"Faaliyet Adı": "Mesai takibi", "Hukuki Sebep": sebep, "Özel Nitelikli Var mı": nitelik,
                                "Veri Kategorileri": "Biyometrik (parmak izi)"})
    assert "2026/921" in _hatalar(veri)


def test_cerez_kurallari(veri):
    v = copy.deepcopy(veri)
    v["cevap"].pop("cerezler")
    assert "çerez listesi yazılmamış" in _hatalar(v)
    veri["cevap"]["cerezler"][1].update({"tur": "reklam", "riza": False})
    assert "reklam çerezi açık rıza gerektirir" in _hatalar(veri)
    veri["cevap"]["cerezler"][1]["riza"] = True
    veri["envanter"] = [s for s in veri["envanter"] if s["İF No"] != "İF-14"]
    assert "dayanaklı faaliyet yok" in _hatalar(veri)


def test_sozlesmede_rol_uyusmazligi_reddedilir(veri):
    veri["cevap"]["musteriler"][0]["faaliyetler"] = ["İF-02"]
    veri["cevap"]["ortak_sorumlular"][0]["aydinlatan"] = "Başkası"
    h = _hatalar(veri)
    assert "Veri işleyen olmalı" in h and "iki taraftan birinin unvanı" in h


def test_hicbir_metne_girmeyen_faaliyet_uyari_verir(veri):
    veri["envanter"][10]["İlgili Kişi Grubu"] = "Hissedar/ortak"
    assert any("İF-11" in u for u in hm.uyarilar(veri["envanter"], veri["aktarim"], veri["cevap"]))
    assert hm.uyarilar(ORNEK["envanter"], ORNEK["aktarim"], ORNEK["cevap"]) == []


def test_ortak_sorumlu_ve_alt_isleyen_metne_yansir(veri, tmp_path):
    y = _uret(veri, tmp_path, "YS-KV-FR-01-03", "YS-KV-FR-11-01")
    assert "Örnek Eğitim Danışmanlık A.Ş." in _metin(y["YS-KV-FR-01-03"])
    assert "EK 2" in _metin(y["YS-KV-FR-11-01"]) and "Örnek Veri Merkezi" in _metin(y["YS-KV-FR-11-01"])


def test_taahhut_ve_is_sozlesmesi_eki_riza_yerine_gecmez(veri, tmp_path):
    y = _uret(veri, tmp_path, "YS-KV-FR-13-01", "YS-KV-FR-13-04")
    assert "açık rıza niteliği taşımaz" in _metin(y["YS-KV-FR-13-01"])
    assert "açık rıza verdiği anlamına gelmez" in _metin(y["YS-KV-FR-13-04"])


def test_ihlal_bildirimi_kurulun_asgari_unsurlarini_tasir(veri, tmp_path):
    metin = _metin(_uret(veri, tmp_path, "YS-KV-FR-14-01")["YS-KV-FR-14-01"])
    for unsur in ("İhlalin başladığı tarih", "Kişisel veriler", "Özel nitelikli kişisel veriler", "doğabilecek sonuçlar",
                  "aldığı tedbirler", "alabileceğiniz tedbirler", "İrtibat kişisi"):
        assert unsur in metin


def test_komut_satiri_gercek_envanter_dosyasini_okur(tmp_path):
    """Envanter Excel'i uretecten cikar, doldurulur ve metin ondan basilir; sutun adi degisirse burada kirilir."""
    import form_doldur
    v = copy.deepcopy(EGE)
    kok = tmp_path / "proje"
    (kok / "00_HAFIZA").mkdir(parents=True)
    profil = kok / "00_HAFIZA" / "proje_profili.json"
    profil.write_text(json.dumps(v["profil"], ensure_ascii=False), encoding="utf-8")
    (kok / "00_HAFIZA" / hm.CEVAP_DOSYASI).write_text(json.dumps(v["cevap"], ensure_ascii=False), encoding="utf-8")
    satirlar = kok / "satirlar.json"
    satirlar.write_text(json.dumps({"İşleme Envanteri": v["envanter"]}, ensure_ascii=False), encoding="utf-8")
    subprocess.run([sys.executable, str(SKILL / "scripts" / "kayitlar_27701.py"), "--profil", str(profil), "--cikti", str(kok),
                    "--tarih", "2027-01-05", "--hazirlayan", "Personel Şefi", "--onaylayan", "Şirket Müdürü",
                    "--hangi", "envanter"], check=True, capture_output=True)
    envanter = next(kok.glob("YS-KV-LS-01*.xlsx"))
    assert form_doldur.main(["doldur", str(envanter), "--veri", str(satirlar), "--ornekleri-sil"]) == 0
    assert hm.main(["uret", "--profil", str(profil), "--envanter", str(envanter), "--cikti", str(kok / "set")]) == 0
    assert len(list((kok / "set").glob("YS-KV-FR-*.docx"))) == 7
    assert hm.main(["kontrol", *map(str, (kok / "set").glob("*.docx"))]) == 0


def test_imza_alani_beklenen_metinlerde_vardir(veri, tmp_path):
    imzasiz = {"YS-KV-FR-01-03", "YS-KV-FR-01-04", "YS-KV-FR-01-05", "YS-KV-FR-01-06", "YS-KV-FR-01-07",
               "YS-KV-FR-02-06", "YS-KV-FR-14-01", "YS-KV-FR-15"}
    for kod, yol in _uret(veri, tmp_path).items():
        assert ("Ad Soyad:" in _metin(yol)) == (kod not in imzasiz), kod


def test_birden_cok_fikrali_maddede_butun_fikralar_numaralidir(veri, tmp_path):
    for kod, yol in _uret(veri, tmp_path).items():
        if kod.startswith(("YS-KV-FR-08", "YS-KV-FR-09", "YS-KV-FR-11", "YS-KV-FR-13")):
            madde: list[str] = []
            for p in Document(str(yol)).paragraphs:
                if p.text.startswith("MADDE "):
                    madde = []
                elif p.text and p.style.name in ("YS Fikra", "YS Govde") and not p.text.startswith("\t"):
                    madde.append(p.text)
                    assert len(madde) == 1 or all(f.startswith("(") for f in madde), (kod, madde)


# ------------------------------------------------------- bagimsiz denetimde bulunanlar
def test_aktarma_amaci_isleme_amacindan_kopyalanmaz(veri, tmp_path):
    metin = _metin(_uret(veri, tmp_path, "YS-KV-FR-01-01")["YS-KV-FR-01-01"])
    assert "Ücretin ödenmesi" in metin and "8. ve 9. maddelerine" in metin
    del veri["cevap"]["aktarim_amaci"]["İF-02"]["Bankalar"]
    assert "aktarim_amaci.İF-02.Bankalar" in _hatalar(veri)


def test_ortak_sorumlu_alici_olarak_gosterilir_ve_ekte_hukuki_sebep_vardir(veri, tmp_path):
    metin = _metin(_uret(veri, tmp_path, "YS-KV-FR-09-01")["YS-KV-FR-09-01"])
    assert "Hukuki sebep" in metin and "m.5/2-c" in metin and "diğer tarafın kusuruna düşen kısım" in metin
    next(s for s in veri["envanter"] if s["İF No"] == "İF-17")["Alıcı Grubu"] = "Yok"
    assert "Alıcı Grubu'nda görünmüyor" in _hatalar(veri)


def test_icerik_incelemesi_envanterde_yoksa_denetim_metni_basilmaz(veri, tmp_path):
    veri["cevap"]["ek_aydinlatmalar"]["YS-KV-FR-01-11"] = ["İF-16"]
    veri["envanter"] = [s for s in veri["envanter"] if s["İF No"] != "İF-18"]
    assert "ileti içeriğini işleyen faaliyet yok" in _hatalar(veri)
    veri["cevap"]["iletisim_denetimi"]["icerik_halleri"] = "Erişilmez"
    metin = _metin(_uret(veri, tmp_path, "YS-KV-FR-01-11")["YS-KV-FR-01-11"])
    assert "İleti içeriğine erişilmez." in metin and "istisnai" not in metin


def test_kloz_yalniz_tam_metinde_karsiligi_varsa_basilir(veri, tmp_path):
    metin = _metin(_uret(veri, tmp_path, "YS-KV-FR-15")["YS-KV-FR-15"])
    assert "EĞİTİM KATILIM FORMU" in metin and "ZİMMET FORMU" in metin and "TUTANAK" not in metin
    assert "aday havuzunda tutulması (yalnız açık rıza verirseniz)" in metin


def test_telefon_basvuru_yolu_olarak_gosterilmez(veri, tmp_path):
    y = _uret(veri, tmp_path, "YS-KV-FR-01-01", "YS-KV-FR-14-01")
    for yol in y.values():
        assert "KEP ile kuzeybulut@hs01.kep.example adresine" in _metin(yol)
    assert "yukarıdaki adreslere iletebilirsiniz" not in _metin(y["YS-KV-FR-14-01"])
    assert "altmış gün" in _metin(y["YS-KV-FR-01-01"])


def test_cerez_rizasi_siteden_geri_alinir_tek_amacta_her_amac_yazilmaz(veri, tmp_path):
    y = _uret(veri, tmp_path, "YS-KV-FR-02-01", "YS-KV-FR-02-06")
    assert "çerez simgesinden" in _metin(y["YS-KV-FR-02-06"]) and "Her amaç için" not in _metin(y["YS-KV-FR-02-06"])
    assert "Her amaç için" in _metin(y["YS-KV-FR-02-01"]) and "çerez simgesinden" not in _metin(y["YS-KV-FR-02-01"])
