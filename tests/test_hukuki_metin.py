#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""27701 hukuki metinleri: envanterden uretim, dayanak kontrolleri ve sayfa duzeni."""
from __future__ import annotations

import copy
import json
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
    ("Veri Kategorileri", "Biyometrik (parmak izi)", "biyometrik"),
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
                and s["Kuruluşun Rolü"] != "Veri işleyen"]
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
        assert ("Halka Açık" in alt) == kod.startswith("YS-KV-FR-01")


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
