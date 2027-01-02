#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Petekli el kitabi (YS-EK-01): ana harita, madde ve kontrol slaytlari, organizasyon semasi, gorseller."""
from __future__ import annotations

import copy
import json
import shutil
import re
from pathlib import Path

import pytest
from pptx import Presentation
from pptx.util import Pt

import hafiza
import madde_matrisi as mm
import on_bilgi
import soru_bankasi
import tutarlilik_tarama
import ys_dil
import ys_gorsel
import ys_pptx
from conftest import ORTAK_SCRIPTS, png
from ys_docx import Kimlik

ORNEK = json.loads((ORTAK_SCRIPTS / "surec.ornek.json").read_text(encoding="utf-8"))
UNVAN = "KuzeyBulut Yazılım Teknolojileri A.Ş."
PALET = {"ana": "0B4F5C", "vurgu": "A34700", "zemin": "EAF2F3", "cizgi": "B5CDD1"}


def _surecler(n: int = 1, ad: str = "", **ek) -> list[dict]:
    sonuc = []
    for i in range(1, n + 1):
        s = copy.deepcopy(ORNEK)
        s.update(no=f"SR-{i:02d}", kart=f"YS-SK-{i:02d}", ad=ad or f"{s['ad']} {i}", **ek)
        for j, k in enumerate(s["kpi"], start=1):
            k["no"] = f"KPI-{i:02d}-{j}"
        s["tur"] = hafiza.SUREC_TURLERI[i % 3] if n > 1 else s["tur"]
        sonuc.append(s)
    return sonuc


def _profil(standartlar=("iso-9001", "iso-27001"), dokumanlar=(("YS-PR-07", "İç Tetkik"),), **ek) -> dict:
    return {"standartlar": [{"kod": s} for s in standartlar],
            "firma": {"unvan": UNVAN, "kisa_ad": "KuzeyBulut", "sektor": "Yazılım"},
            "dokumanlar": [{"kod": k, "ad": a} for k, a in dokumanlar], **ek}


KAPSAM = "KuzeyBulut Yazılım Teknolojileri A.Ş. bulut yazılımı geliştirme ve destek hizmetleri."
ANLATI = [
    ("h1", "1. Kuruluş ve Bağlamı"), ("p", "KuzeyBulut 40 kişilik bir yazılım şirketidir."),
    ("h2", "İlgili taraflar"), ("madde", ["Müşteriler: hizmetin kesintisiz sürmesini bekler.", "Çalışanlar: güvenli araç ister.",
                                          "Tedarikçiler ayın 5. gününde ödeme bekler."]),
    ("h1", "2. Kapsam ve Hariç Tutmalar"), ("p", KAPSAM),
    ("h1", "3. Süreçler ve Etkileşimleri"), ("p", "İş, müşteri talebiyle başlar."),
    ("tablo", (["Süreç", "Sahibi"], [[f"Süreç {i}", "Genel Müdür"] for i in range(1, 30)], [11.0, 5.8])),
    ("h2", "İletişim"), ("numara", ["Karar yazılır.", "Karar duyurulur."]),
    ("h1", "4. Madde–Doküman Matrisi"), ("p", "Tam liste YS-LS-03 dosyasındadır."),
    ("h1", "5. İlgili Dokümanlar"), ("koprular", [("YS-PR-07", "YS-PR-07"), ("YS-PR-99", "YS-PR-99")])]


def _kimlik(**ek) -> Kimlik:
    return Kimlik(**{**dict(kurulus=UNVAN, ad="Yönetim Sistemi El Kitabı", kod="YS-EK-01", tarih="2026-12-24", hazirlayan="Kalite Sorumlusu",
                            kontrol_eden="Teknoloji Sorumlusu", onaylayan="Genel Müdür", sahip_rol="Genel Müdür", saklama_suresi="5 yıl"), **ek})


def _bagla(profil: dict, surecler: list[dict]) -> list[dict]:
    stdler = {x["kod"] for x in profil["standartlar"]}      # ornek surec 9001 ve 27001'e bagli
    return [{**s, "standart": [x for x in s["standart"] if x["std"] in stdler],
             "kpi": [k for k in s["kpi"] if all(m.split(":")[0] in stdler for m in k["madde"])]} for s in surecler]


def _uret(tmp_path: Path, profil: dict, surecler: list[dict], ad: str = "YS-EK-01 Yönetim Sistemi El Kitabı.pptx", kimlik=None,
          anlati=ANLATI, **ek):
    surecler = _bagla(profil, surecler)
    return Presentation(ys_pptx.el_kitabi_uret(profil, surecler, mm.matris_kur(profil, surecler), str(tmp_path / ad),
                                               kimlik or _kimlik(), anlati, **ek))


def _basliklar(p) -> list[str]:
    return [s.shapes.title.text_frame.text for s in p.slides]


def _metinler(sekiller):
    """(sekil, text_frame): kutular ve tablo hucreleri."""
    for x in sekiller:
        if x.has_text_frame:
            yield x, x.text_frame
        if getattr(x, "has_table", False) and x.has_table:
            for h in x.table.iter_cells():
                yield x, h.text_frame


@pytest.fixture(scope="module")
def sunum(tmp_path_factory):
    p = _profil()
    return _uret(tmp_path_factory.mktemp("s"), p, _surecler(4))


def test_anlati_eksiksiz_gorunur(sunum):
    """Kaynaktaki her paragraf, madde ve tablo satiri slaytlardadir; kapsam metni tek parca durur."""
    metin = "\n".join(t.text for s in sunum.slides for _, t in _metinler(s.shapes))
    for tip, veri in ANLATI:
        if tip == "p":
            assert veri in metin
        elif tip in ("madde", "numara"):
            assert all(parca.strip()[1:] in metin for x in veri for parca in x.split(": ", 1)), veri      # ilk harf buyutulebilir
        elif tip == "tablo":
            assert all(satir[0] in metin for satir in veri[1])
    assert len([b for b in _basliklar(sunum) if b.startswith("Süreçler ve Etkileşimleri")]) > 1       # 29 satir bolundu


def test_kitabin_kendi_bolumune_atif_slayta_gider(tmp_path):
    p = _profil(("iso-9001",), madde_kaydi=[{"madde": "iso-9001:7.4", "yer": [{"kod": "YS-EK-01", "bolum": "İletişim"}]}],
                dokumanlar=(("YS-EK-01", "Yönetim Sistemi El Kitabı"),))
    d = _uret(tmp_path, p, _surecler(), baglantilar={"YS-EK-01": "eski/YS-EK-01.pptx"})
    s = next(s for s in d.slides if s.shapes.title.text_frame.text.startswith("Madde 7.4"))
    kutu = next(x for x in s.shapes if x.has_text_frame and x.text_frame.text.startswith("YS-EK-01"))
    assert kutu.click_action.target_slide.shapes.title.text_frame.text == "İletişim"
    assert mm._bolum_var("İletişim", mm._basliklar(str(tmp_path / "YS-EK-01 Yönetim Sistemi El Kitabı.pptx")))


def test_dokuman_bilgisi_slaydinda_kontrol_alanlari(sunum):
    metin = "\n".join(t.text for _, t in _metinler(list(sunum.slides)[-1].shapes))
    for x in ("YS-EK-01", "2026-12-24", "Kalite Sorumlusu", "Teknoloji Sorumlusu", "Genel Müdür", "5 yıl", "Taslak"):
        assert x in metin, x


def test_kaynak_yoksa_anlasilir_hata(tmp_path, capsys):
    yol = _cli_proje(tmp_path)
    assert ys_pptx.main([yol, "--cikti", str(tmp_path / "x")]) == 2
    assert "YS-EK-01.json" in capsys.readouterr().err


def test_render_el_kitabini_word_basmaz_ama_kopru_kurar(tmp_path, capsys):
    import render
    yol = _cli_proje(tmp_path)
    kaynak = _cli_kaynak(tmp_path)
    assert render.main([str(kaynak), "--cikti", str(tmp_path / "set"), "--profil", yol]) == 0
    assert not list((tmp_path / "set").rglob("YS-EK-01*")) and "ys_pptx.py" in capsys.readouterr().out


def test_ortak_madde_tek_slayt_iki_numara(sunum):
    ic_tetkik = [s for s in sunum.slides if re.fullmatch(r"Madde 9\.2: İç tetkik", s.shapes.title.text_frame.text)]
    assert len(ic_tetkik) == 1
    metin = "\n".join(t.text for _, t in _metinler(ic_tetkik[0].shapes))
    assert "ISO 9001:2026  9.2" in metin and "ISO/IEC 27001:2022  9.2" in metin


def test_farkli_numarali_ortak_madde_birlesir(tmp_path):
    p = _uret(tmp_path, _profil(("iso-27001", "iso-22301")), _surecler())
    s = [s for s in p.slides if "Uygunsuzluk ve düzeltici faaliyet" in s.shapes.title.text_frame.text]
    assert len(s) == 1
    metin = "\n".join(t.text for _, t in _metinler(s[0].shapes))
    assert "ISO/IEC 27001:2022  10.2" in metin and "ISO 22301:2019  10.1" in metin


def test_10002_kendi_maddeleriyle(tmp_path):
    p = _uret(tmp_path, _profil(("iso-10002",)), _surecler(standart=[{"std": "iso-10002", "maddeler": ["7.2"], "nasil": "x"}],
                                                           kpi=[]))
    b = _basliklar(p)
    assert any("4.15" in x for x in b) and any("7.9" in x for x in b)


def _punto_ve_sinir(p):
    for i, s in enumerate(p.slides, start=1):
        for x in s.shapes:
            assert x.left >= 0 and x.top >= 0 and x.left + x.width <= p.slide_width and \
                x.top + x.height <= p.slide_height, (i, x.name)
        for x, t in _metinler(s.shapes):
            for r in (r for q in t.paragraphs for r in q.runs if r.text.strip()):
                assert r.font.size is not None and r.font.size >= Pt(12), (i, r.text)


def _sigar(p):
    """Tahmini metin yuksekligi kutusunu asmaz."""
    for i, s in enumerate(p.slides, start=1):
        for x in s.shapes:
            if x.has_text_frame and x.text_frame.text.strip():
                assert ys_pptx.metin_yuksekligi(x) <= x.height / 360000 + 0.05, (i, x.text_frame.text[:60])
            if getattr(x, "has_table", False) and x.has_table:
                assert x.top + x.height <= 17.7 * 360000, i


def test_uzun_icerik_sonraki_slayta_gecer(tmp_path):
    uzun = "Müşteri taleplerinin karşılanması, önceliklendirilmesi ve bilgi güvenliği olaylarının yönetimi"
    s = _surecler(9, ad=uzun)
    for x in s:
        x["standart"][0].update(std="iso-9001", maddeler=["8.5.1"], nasil=uzun * 6)
    p = _uret(tmp_path, _profil(("iso-9001",), [(f"YS-KY-TL-{i:02d}", uzun) for i in range(1, 9)]), s)
    ayni = [b for b in _basliklar(p) if b.startswith("Madde 8.5.1")]
    assert len(ayni) > 1 and "devam" in ayni[1]
    metin = "\n".join(t.text for sl in p.slides if sl.shapes.title.text_frame.text.startswith("Madde 8.5.1")
                      for _, t in _metinler(sl.shapes))
    assert all(x["no"] in metin for x in s)          # hicbir icerik dusmez
    _punto_ve_sinir(p)
    _sigar(p)


def test_kopruler_cozulur_ve_tarama_sunumu_okur(tmp_path):
    p = _profil(("iso-9001",))
    (tmp_path / "02").mkdir()
    from ys_docx import Kimlik, standart_belge
    k = Kimlik(kurulus=UNVAN, ad="İç Tetkik", kod="YS-PR-07", sistem="KYS", tarih="2026-12-24")
    standart_belge(k, [("h1", "1. Amaç"), ("p", "Tetkik yöntemi.")]).kaydet(str(tmp_path / "02" / k.dosya_adi()))
    _uret(tmp_path, p, [], baglantilar={"YS-PR-07": "02/YS-PR-07 İç Tetkik.docx"})
    sonuc = tutarlilik_tarama.tara(str(tmp_path))
    assert not [x for x in sonuc["bloker"] if x.startswith(("21", "18", "4 ", "5 "))], sonuc["bloker"]
    (tmp_path / "02" / k.dosya_adi()).unlink()
    assert any(x.startswith("21") for x in tutarlilik_tarama.tara(str(tmp_path))["bloker"])


def test_ayni_girdi_ayni_sekiller(tmp_path):
    def ozet(ad):
        return [[(x.name, x.left, x.top, x.width, x.height, x.has_text_frame and x.text_frame.text) for x in s.shapes]
                for s in _uret(tmp_path, _profil(), _surecler(3), ad).slides]
    assert ozet("a.pptx") == ozet("b.pptx")


def test_palet_ve_logo_kullanilir(tmp_path):
    logo = png(tmp_path, 200, 80)
    p = _profil(("iso-9001",), kurumsal_kimlik={"palet": {**PALET, "onay_tarihi": "2026-12-24"}})
    s = _uret(tmp_path, p, _surecler(), logo=str(logo)).slides[1]
    assert any(x.shape_type == 13 for x in s.shapes)
    assert str(s.shapes.title.text_frame.paragraphs[0].runs[0].font.color.rgb) == PALET["ana"]


def test_onaysiz_gorsel_sunuma_girmez(tmp_path):
    png(tmp_path, 160, 90, "kapak.png")
    def resim(**g):
        p = _profil(("iso-9001",), kurumsal_kimlik={"sunum_gorseli": {"yol": str(tmp_path / "kapak.png"), **g}})
        return sum(x.shape_type == 13 for x in _uret(tmp_path, p, _surecler(), "k.pptx").slides[0].shapes)
    assert resim() == 0 and resim(onay_tarihi="2026-12-24") == 1


def test_gorsel_tarifinde_firma_adi_yok():
    s = _surecler(2)
    s[0]["ad"] = "KuzeyBulut Platform İşletimi"
    p = _profil(kurumsal_kimlik={"palet": {**PALET, "onay_tarihi": "2026-12-24"}})
    metin = ys_gorsel.gorsel_tarifi(p, s)
    assert "kuzeybulut" not in metin.lower() and "Yazılım" in metin and PALET["ana"] in metin
    assert "Müşteri Destek 2" in metin and "Platform" not in metin
    assert re.search(r"no text", metin, re.I) and re.search(r"no logo", metin, re.I)
    assert metin == ys_gorsel.gorsel_tarifi(p, s)


def _cli_proje(tmp_path) -> str:
    kok = tmp_path / "proje"
    (kok / "00_HAFIZA").mkdir(parents=True, exist_ok=True)
    p = hafiza.profil_oku(str(ORTAK_SCRIPTS / "proje_profili.ornek.json"))
    p["kurumsal_kimlik"]["logo"] = None
    yol = str(kok / "00_HAFIZA" / "proje_profili.json")
    hafiza.profil_yaz(yol, p)
    return yol


def _cli_kaynak(tmp_path) -> Path:
    """Gecerli bir el kitabi kaynagi: _kaynak/00_Kapsam_ve_El_Kitabi/YS-EK-01.{json,md}"""
    k = tmp_path / "proje" / "_kaynak" / "00_Kapsam_ve_El_Kitabi"
    k.mkdir(parents=True, exist_ok=True)
    alan = {a: getattr(_kimlik(), a) for a in ("kurulus", "ad", "kod", "tarih", "hazirlayan", "kontrol_eden", "onaylayan", "sahip_rol",
                                              "saklama_suresi", "durum", "gizlilik", "gozden_gecirme", "revizyon")}
    alan.update(sistem="BGYS", erisim_grubu="Tüm Çalışanlar", standart="ISO/IEC 27001:2022", standart_maddeleri=["ISO/IEC 27001:2022 – 4.4"])
    soz = {"kimlik": alan, "roller": [], "olcutler": [], "kayitlar": [], "ilgili_dokumanlar": ["YS-PR-07"], "tablolar": {}}
    (k / "YS-EK-01.json").write_text(json.dumps(soz, ensure_ascii=False), encoding="utf-8")
    bolumler = json.loads((ORTAK_SCRIPTS / "iskeletler.json").read_text(encoding="utf-8"))["EK"]["bolumler"]
    (k / "YS-EK-01.md").write_text("\n\n".join(
        f"## {b}\n\n" + ("{{tablo:ilgili_dokumanlar}}" if b == "İlgili Dokümanlar" else f"KuzeyBulut {i}. bölümü burada anlatır.")
        for i, b in enumerate(bolumler, 1)) + "\n", encoding="utf-8")
    return k.parent


def test_yer_varken_devam_slaydi_acilmaz(tmp_path):
    """Bes dokuman ve iki sorumlu ayni slayta sigar; sag sutunda bos yer varken icerik tasmaz."""
    dok = tuple((f"YS-PR-{i:02d}", f"Prosedür {i}") for i in range(11, 16))
    s = _surecler(2)
    for x, rol in zip(s, ("Genel Müdür", "Kalite Sorumlusu")):
        x["sahip_rol"] = rol
    p = _uret(tmp_path, _profil(dokumanlar=dok, madde_kaydi=[
        {"madde": "iso-9001:9.2", "yer": [{"kod": k, "bolum": "Uygulama"} for k, _ in dok]}]), s)
    ayni = [b for b in _basliklar(p) if b.startswith("Madde 9.2")]
    assert len(ayni) == 1, ayni
    _sigar(p)


def test_haritada_kelime_ortadan_bolunmez():
    sunum = ys_pptx.Sunum(_profil(), None, _kimlik())
    sl = ys_pptx.Slayt(sunum, "Deneme")
    for g, yk, punto, tip, metin in ((3.6, 1.9, 16, "dikdortgen", "Management"), (4.6, 4.0, 14, "altigen", "Finance and Administration")):
        k = sl.kutu(1, 3, g, yk, metin, punto=punto, kalin=True, tip=tip, orta=True)
        r = k.text_frame.paragraphs[0].runs[0]
        ic = g * (ys_pptx._ALTIGEN_ORANI if tip == "altigen" else 1) - (k.text_frame.margin_left + k.text_frame.margin_right) / 360000
        assert max(ys_pptx._en(w, r.font.size.pt, True) for w in metin.split()) <= ic
        assert r.font.size.pt >= 12


def test_az_metinli_slayt_buyuk_punto_ve_buyuk_harf(tmp_path):
    """Tek paragraflik slayt okunur boydadir; kartta basliktan ayrilan aciklama buyuk harfle baslar; belge kendine kopru vermez."""
    d = _uret(tmp_path, _profil(("iso-9001",)), [], baglantilar={"YS-EK-01": "YS-EK-01 x.pptx"}, anlati=[
        ("h1", "1. Bağlam"), ("p", "Kısa bir tanıtım."), ("h2", "İletişim"), ("madde", ["Resmî kurumlara: işi Genel Müdür yürütür."]),
        ("h2", "Uzun"), ("madde", ["Uzun bir açıklama cümlesi burada durur ve satırı doldurur. " * 5] * 20)])
    def puntolar(ad):
        return {r.font.size.pt for s in d.slides if s.shapes.title.text_frame.text.startswith(ad) for x in s.shapes
                if x.has_text_frame and x.top < 17 * 360000 and x != s.shapes.title for q in x.text_frame.paragraphs for r in q.runs}
    assert max(puntolar("Bağlam")) == 20 and max(puntolar("Uzun")) == 14
    assert "İşi Genel Müdür yürütür." in [t.text for s in d.slides for _, t in _metinler(s.shapes)]
    son = list(d.slides)[-1]
    assert not [r for x in son.shapes if getattr(x, "has_table", False) and x.has_table for h in x.table.iter_cells()
                for q in h.text_frame.paragraphs for r in q.runs if r.hyperlink.address]
    _sigar(d)


def test_madde_slaydi_ilgisiz_sureci_kaydini_kanit_gostermez(tmp_path):
    """Surec kartindaki kayit yalniz bagli oldugu maddede gorunur; bagsizsa kart gosterilir."""
    s = _surecler(1)
    s[0]["kanitlar"] = [{"kayit": "Yoklama kaydı", "yer": "Fener", "saklama": "2 yıl"}]
    metin = lambda p: _metin(*p.slides)
    m = metin(_uret(tmp_path, _profil(), s, "a.pptx"))
    assert "Yoklama kaydı" not in m and "Kayıtların adı ve yeri: YS-SK-01" in m
    s[0]["kanitlar"][0]["maddeler"] = [f"{s[0]['standart'][0]['std']}:{s[0]['standart'][0]['maddeler'][0]}"]
    m = metin(_uret(tmp_path, _profil(), s, "b.pptx"))
    assert "Yoklama kaydı: Fener" in m
    assert "Kayıtların adı ve yeri" not in m      # kayitlari maddeye bagli kart, bagli olmayan maddede kanit yeri diye gosterilmez




# ------------------------------------------------------------------ petekli duzen

DORT = ("iso-9001", "iso-27001", "iso-14001", "iso-10002")


def _metin(*slaytlar) -> str:
    return "\n".join(t.text for s in slaytlar for _, t in _metinler(s.shapes))


def _slaytlar(p, on: str) -> list:
    return [s for s in p.slides if s.shapes.title.text_frame.text.startswith(on)]


def _kutular(slayt, metin: str) -> list:
    return [x for x in slayt.shapes if x.has_text_frame and x.text_frame.text == metin]


def _hedef(sekil) -> str:
    return sekil.click_action.target_slide.shapes.title.text_frame.text


def _altigenler(slayt) -> list:
    return [x for x in slayt.shapes if x.name.startswith("altigen")]


def _madde_ve_kontroller_eksiksiz(p, profil, surecler) -> None:
    """Her maddenin etiketi bir madde slaydinda, her kontrolun satiri bir tablodadir."""
    etiketler = {x.text_frame.text for s in p.slides for x in s.shapes if x.has_text_frame}
    hucreler = [h.text for s in p.slides for x in s.shapes if getattr(x, "has_table", False) and x.has_table
                for h in x.table.iter_cells()]
    for r in mm.matris_kur(profil, _bagla(profil, surecler)):
        if r.get("ek_onlem") or r["madde"][0] in "AB":
            assert any(h.startswith(f"{r['madde']} ") for h in hucreler), (r["std"], r["madde"])
        else:
            assert f"{r['standart']}  {r['madde']}" in etiketler, (r["std"], r["madde"])


def _baglantilar_saglam(p) -> None:
    """Kapak ve harita disinda her slaytta haritaya donen dugme; haritadaki her petek bir yere gider."""
    harita = p.slides[1]
    assert harita.shapes.title.text_frame.text.startswith(("Ana harita", "Main map"))
    for i, s in enumerate(list(p.slides)[2:], start=3):
        dugme = [x for x in _altigenler(s) if x.text_frame.text in ("Ana harita", "Main map")]
        assert len(dugme) == 1 and dugme[0].click_action.target_slide.slide_id == harita.slide_id, i
    assert all(x.click_action.target_slide is not None for x in _altigenler(harita)[1:])


@pytest.fixture(scope="module")
def dort(tmp_path_factory):
    p = _profil(DORT)
    return p, _uret(tmp_path_factory.mktemp("d"), p, _surecler(8))


@pytest.fixture(scope="module")
def ekli(tmp_path_factory):
    p = _profil(("iso-27001", "iso-27701", "iso-42001"))
    return p, _uret(tmp_path_factory.mktemp("k"), p, _surecler(8))


def test_sira_kapak_harita_bolumler_dizinler(dort):
    _, p = dort
    b = _basliklar(p)
    assert b[0] == "Yönetim Sistemi El Kitabı" and b[1] == "Ana harita" and b[-1] == "Doküman bilgisi"
    sira = [next(i for i, x in enumerate(b) if x.startswith(a)) for a in (
        "Bölüm 4", "Madde 4.1", "Bölüm 5", "Madde 5.1", "Bölüm 8", "Bölüm 10", "ISO 10002:2018 maddeleri",
        "ISO/IEC 27001:2022 Ek A", "Madde dizini", "Doküman dizini", "Doküman bilgisi")]
    assert sira == sorted(sira), list(zip(sira, b))
    assert not [x for x in b if x.startswith(("Süreç haritası", "İçindekiler"))]
    assert all(s.shapes.title.is_placeholder for s in p.slides)


def test_her_madde_ve_kontrolun_slaydi_var(dort, ekli):
    for profil, p in (dort, ekli):
        _madde_ve_kontroller_eksiksiz(p, profil, _surecler(8))
        _baglantilar_saglam(p)


def test_harita_yalniz_kapsamdakileri_gosterir(dort, ekli):
    def petekler(p):
        return "\n".join(x.text_frame.text for x in _altigenler(p.slides[1]))
    d, e = petekler(dort[1]), petekler(ekli[1])
    for no in ("4", "5", "6", "7", "8", "9", "10"):
        assert re.search(rf"^{no}$", d, re.M) and re.search(rf"^{no}$", e, re.M)
    assert "Bilgi güvenliği" in d and "Şikâyet yönetimi" in d and "Dizinler" in d
    assert "Kişisel veri" not in d and "Yapay zekâ" not in d
    assert "Kişisel veri" in e and "Yapay zekâ" in e and "Şikâyet" not in e


def test_dort_standart_ve_ekli_sette_tasma_yok(dort, ekli):
    for _, p in (dort, ekli):
        _punto_ve_sinir(p)
        _sigar(p)


@pytest.mark.parametrize("standart", ("iso-45001", "iso-10002"))
def test_tek_standart(tmp_path, standart):
    profil = _profil((standart,), dokumanlar=())
    s = _surecler(3, standart=[{"std": standart, "maddeler": ["7.2"], "nasil": "Kayıt açılır."}], kpi=[])
    p = _uret(tmp_path, profil, s)
    _madde_ve_kontroller_eksiksiz(p, profil, s)
    _baglantilar_saglam(p)
    _punto_ve_sinir(p)
    _sigar(p)
    harita = "\n".join(x.text_frame.text for x in _altigenler(p.slides[1]))
    assert "Ek A" not in harita and ("Şikâyet" in harita) == (standart == "iso-10002")
    assert not _slaytlar(p, "ISO/IEC")


@pytest.mark.parametrize("dil", ("tr", "en"))
def test_petekte_kelime_ortadan_bolunmez(tmp_path, dil):
    profil = _profil(("iso-9001", "iso-22301", "iso-20000-1", "iso-42001", "iso-45001", "iso-10002", "iso-27701"), dil=dil)
    sunum = ys_pptx.el_kitabi_uret(profil, [], mm.matris_kur(profil, []), str(tmp_path / "x.pptx"), _kimlik(dil=dil), [])
    for i, s in enumerate(Presentation(sunum).slides, start=1):
        for x in _altigenler(s):
            ic = x.width / 360000 * ys_pptx._ALTIGEN_ORANI - .1
            for r in (r for q in x.text_frame.paragraphs for r in q.runs):
                assert max(ys_pptx._en(w, r.font.size.pt, bool(r.font.bold)) for w in r.text.split()) <= ic + .01, (i, r.text)


def test_bolum_acilisi_alt_madde_petekleri_ve_desen(dort):
    _, p = dort
    s = _slaytlar(p, "Bölüm 9")[0]
    metinler = [x.text_frame.text for x in _altigenler(s)]
    assert [m for m in metinler if m.startswith("9.")] and "9.2\nİç tetkik" in metinler
    assert _hedef(next(x for x in _altigenler(s) if x.text_frame.text == "9.2\nİç tetkik")).startswith("Madde 9.2")
    assert metinler.count("") >= 7                                     # gorsel yerine petek deseni
    assert not any(x.shape_type == 13 for x in s.shapes)


def test_madde_slaydi_duzeni(tmp_path):
    s = _surecler(1)
    s[0]["standart"][0].update(std="iso-9001", maddeler=["9.2"], nasil="Yılda bir iç tetkik yapılır.")
    profil = _profil(("iso-9001",))
    p = _uret(tmp_path, profil, s, baglantilar={"YS-PR-07": "../03/YS-PR-07 İç Tetkik Prosedürü Çalışma Şekli.docx"})
    slayt = _slaytlar(p, "Madde 9.2")[0]
    metin = _metin(slayt)
    for x in ("Ne yapıyoruz?", "Yılda bir iç tetkik yapılır.", "Referans doküman", "Sorumlu", "Beklenen", "Durum", "SR-01"):
        assert x in metin, x
    kume = {x.text_frame.text: x for x in _altigenler(slayt)}
    renk = lambda x: str(x.fill.fore_color.rgb)
    assert renk(kume["9.2\nİç tetkik"]) != renk(kume["9.3\nGözden geçirme"])          # bulunulan madde vurgulu
    assert _hedef(kume["9.3\nGözden geçirme"]).startswith("Madde 9.3")
    cip = _kutular(slayt, "YS-PR-07")[0]
    from urllib.parse import unquote
    assert unquote(cip.click_action.hyperlink.address) == "../03/YS-PR-07 İç Tetkik Prosedürü Çalışma Şekli.docx"


def test_baglanti_rengi_palete_uyar(tmp_path):
    p = _uret(tmp_path, _profil(("iso-9001",), kurumsal_kimlik={"palet": {**PALET, "onay_tarihi": "2026-12-24"}}), [])
    tema = next(r.target_part for r in p.slide_master.part.rels.values() if r.reltype.endswith("/theme")).blob.decode("utf-8")
    assert re.search(rf'<a:hlink>\s*<a:srgbClr val="{PALET["vurgu"]}"', tema)


def test_kanitsiz_madde_uygulaniyor_gosterilmez(tmp_path):
    p = _profil(("iso-27001",))
    p2 = {**p, "madde_kaydi": [{"madde": "iso-27001:9.2", "kanit": "Tetkik raporu", "kanit_tarihi": "2026-11-02"}]}
    for i, (profil, beklenen) in enumerate(((p, "Planlandı"), (p2, "Uygulanıyor"))):
        s = _slaytlar(_uret(tmp_path, profil, [], f"{i}.pptx"), "Madde 9.2")[0]
        tablo = next(x.table for x in s.shapes if getattr(x, "has_table", False) and x.has_table)
        assert [r.cells[1].text for r in tablo.rows if r.cells[0].text == "Durum"] == [beklenen]


def test_anlati_maddesinin_altina_girer(tmp_path):
    anlati = [("h1", "1. Kuruluş ve Bağlamı"), ("p", "Tanıtım."), ("h2", "İlgili taraflar"), ("p", "Taraflar."),
              ("h2", "Ekler"), ("p", "Eşleşmeyen alt başlık."),
              ("h1", "2. Kapsam ve Hariç Tutmalar"), ("p", "Kapsam metni."), ("h1", "3. Süreçler"), ("p", "Süreç metni."),
              ("h2", "İletişim"), ("p", "İletişim metni."), ("h2", "Görev ve sorumluluklar"), ("p", "Görev metni."),
              ("h1", "4. Madde–Doküman Matrisi"), ("p", "Matris metni.")]
    b = _basliklar(_uret(tmp_path, _profil(("iso-9001",)), [], anlati=anlati))

    def yeri(baslik: str) -> str:
        i = b.index(baslik)
        return next(x for x in reversed(b[:i]) if x.startswith(("Madde ", "Bölüm ", "Madde dizini"))).split(":")[0].split(" (")[0]
    assert yeri("Kuruluş ve Bağlamı") == "Madde 4.1" and yeri("İlgili taraflar") == "Madde 4.2"
    assert yeri("Kapsam ve Hariç Tutmalar") == "Madde 4.3" and yeri("Süreçler").startswith("Madde 4.4")
    assert yeri("İletişim") == "Madde 7.4" and yeri("Görev ve sorumluluklar") == "Madde 5.3"
    assert b.index("Ekler") == b.index("Bölüm 5: Liderlik") - 1          # bolumunun sonunda
    assert yeri("Madde–Doküman Matrisi") == "Madde dizini"


def test_surec_listesi_4_4_altinda_karta_baglanir(tmp_path):
    p = _uret(tmp_path, _profil(("iso-9001",)), _surecler(9), baglantilar={f"YS-SK-{i:02d}": f"06/YS-SK-{i:02d}.docx" for i in range(1, 10)})
    b = _basliklar(p)
    assert b.index("Süreç listesi") > next(i for i, x in enumerate(b) if x.startswith("Madde 4.4"))
    adresler = [r.hyperlink.address for s in _slaytlar(p, "Süreç listesi") for x in s.shapes if getattr(x, "has_table", False) and x.has_table
                for h in x.table.iter_cells() for q in h.text_frame.paragraphs for r in q.runs if r.hyperlink.address]
    assert len(adresler) == 9
    _sigar(p)


def test_ek_a_tema_petekleri_tablolar_ve_haric(tmp_path):
    profil = _profil(("iso-27001",), madde_kaydi=[{"madde": "iso-27001:A.7.4", "haric_gerekce": "Ofis bulunmuyor."}])
    p = _uret(tmp_path, profil, _surecler(4))
    acilis = _slaytlar(p, "ISO/IEC 27001:2022 Ek A: kontroller")[0]
    temalar = [x for x in _altigenler(acilis) if x.text_frame.text.startswith("A.")]
    assert [x.text_frame.text.split("\n")[0] for x in temalar] == ["A.5", "A.6", "A.7", "A.8"]
    assert all(_hedef(x).startswith(f"ISO/IEC 27001:2022 Ek {x.text_frame.text.split()[0]} ") for x in temalar)
    tablo = next(x.table for x in _slaytlar(p, "ISO/IEC 27001:2022 Ek A.5")[0].shapes if getattr(x, "has_table", False) and x.has_table)
    assert [h.text for h in tablo.rows[0].cells] == ["Kontrol", "Nasıl uygulanıyor", "Doküman", "Sorumlu", "Durum"]
    haric = _slaytlar(p, "ISO/IEC 27001:2022 Ek A: hariç")
    assert len(haric) == 1 and "A.7.4 " in _metin(*haric) and "Ofis bulunmuyor." in _metin(*haric)
    assert "A.7.4 " not in _metin(*_slaytlar(p, "ISO/IEC 27001:2022 Ek A.7"))
    _madde_ve_kontroller_eksiksiz(p, profil, _surecler(4))


def test_ek_a_disindaki_onlem_kendi_bolumunde(tmp_path):
    profil = _profil(ek_onlemler=[{"std": "iso-27001", "ad": "Sertifikanın katılımcıya gönderilmesi", "gerekce": "R-1",
                                   "dokuman": ["YS-PR-07"], "sorumlu": "Genel Müdür"}])
    p = _uret(tmp_path, profil, [])
    assert "Sertifikanın katılımcıya gönderilmesi" in _metin(*_slaytlar(p, "ISO/IEC 27001:2022 Ek A dışından"))


def test_her_kpi_bagli_oldugu_yerde_gorunur(tmp_path):
    """KPI, maddeyi sahiplenmeyen surece ait olsa da maddesinde; kontrole bagliysa kontrol tablosunda gorunur."""
    s = _surecler(1)
    s[0]["kpi"][0]["madde"] = ["iso-9001:9.1.1"]
    s[0]["kpi"][1]["madde"] = ["iso-27001:A.8.13"]
    for x in s[0]["standart"]:
        x["maddeler"] = [m for m in x["maddeler"] if not m.startswith("9.1") and m != "A.8.13"] or ["8.1"]
    p = _uret(tmp_path, _profil(), s)
    yer = [[sl.shapes.title.text_frame.text for sl in p.slides if k["no"] in _metin(sl)] for k in s[0]["kpi"][:2]]
    assert any("9.1.1" in b for b in yer[0]) and any("Ek A.8" in b for b in yer[1])
    _sigar(p)


def test_devam_slaydi_hicbir_gostergeyi_dusurmez(tmp_path):
    s = _surecler(5)
    for x in s:
        for k in x["kpi"]:
            k["madde"] = ["iso-9001:9.1.1"]
    p = _uret(tmp_path, _profil(), s)
    ayni = _slaytlar(p, "Madde 9.1.1")
    assert len(ayni) == 2 and all(k["no"] in _metin(*ayni) for x in s for k in x["kpi"])
    _sigar(p)


def test_dokuman_dizini_kesmeden_baglar(tmp_path):
    uzun = "Kişisel Verilerin Saklanması, Silinmesi, Yok Edilmesi ve Anonim Hâle Getirilmesi Prosedürü " * 2
    dok = [(f"YS-PR-{i:02d}", f"{uzun.strip()} {i}") for i in range(1, 30)]
    p = _uret(tmp_path, _profil(("iso-9001",), dok), [], baglantilar={k: f"03/{k} Ğüzel Şık.docx" for k, _ in dok})
    dizin = _slaytlar(p, "Doküman dizini")
    kutular = [x for s in dizin for x in s.shapes if x.has_text_frame and x.text_frame.text.startswith("YS-PR-")]
    assert len(kutular) == 29 and all(x.click_action.hyperlink.address for x in kutular)
    assert not any("…" in x.text_frame.text for x in kutular) and len(dizin) > 1
    _sigar(p)
    _punto_ve_sinir(p)


def test_cozulmeyen_ic_baglanti_uretimi_durdurur(tmp_path):
    sunum = ys_pptx.Sunum(_profil(), None, _kimlik())
    ys_pptx.Slayt(sunum, "Deneme", harita=False).kutu(1, 3, 3, 1, "x", hedef="yok")
    with pytest.raises(ValueError, match="yok"):
        sunum.kaydet(str(tmp_path / "x.pptx"))


# ------------------------------------------------------------------ organizasyon semasi

def _sema(tmp_path, birimler, surec_sayisi=4, ad="o.pptx", **ek):
    s = _surecler(surec_sayisi)
    p = _uret(tmp_path, _profil(("iso-9001",), organizasyon=birimler), s, ad,
              baglantilar={f"YS-SK-{i:02d}": f"06/YS-SK-{i:02d}.docx" for i in range(1, surec_sayisi + 1)}, **ek)
    return p, s


def _ust(slayt, metin: str) -> int:
    return next(x.top for x in slayt.shapes if x.has_text_frame and x.text_frame.text == metin)


AGAC = [{"birim": "Genel Müdür"}, {"birim": "Kalite Sorumlusu", "bagli": "Genel Müdür", "surecler": ["SR-01"]},
        {"birim": "Teknoloji Müdürü", "bagli": "Genel Müdür", "bag": "teyit", "surecler": ["SR-02"]},
        {"birim": "Destek Ekibi", "bagli": "Teknoloji Müdürü", "bag": "kesik", "surecler": ["SR-03"]},
        {"birim": "Saha Ekibi", "bagli": "Destek Ekibi"}]


@pytest.mark.parametrize("duzey", (2, 3, 4))
def test_sema_duzeyleri(tmp_path, duzey):
    birimler = AGAC[:{2: 3, 3: 4, 4: 5}[duzey]]
    p, s = _sema(tmp_path, birimler)
    sema = _slaytlar(p, "Organizasyon şeması")
    assert len(sema) == 1
    slayt = sema[0]
    ustler = {b["birim"]: _ust(slayt, b["birim"]) for b in birimler}
    assert len(set(ustler.values())) == duzey and all(ustler[b["birim"]] > ustler[b["bagli"]] for b in birimler if b.get("bagli"))
    metin = _metin(slayt)
    assert "[teyit]" in metin and "Birimi belirtilmemiş süreçler" in metin and f"SR-04 {s[3]['ad']}" in metin
    kutu = next(x for x in slayt.shapes if x.has_text_frame and x.text_frame.text.startswith("SR-01"))
    assert kutu.click_action.hyperlink.address.endswith("YS-SK-01.docx")
    from pptx.enum.dml import MSO_LINE
    kesik = [x for x in slayt.shapes if x.shape_type == 9 and x.line.dash_style == MSO_LINE.DASH]
    assert len(kesik) == (1 if duzey == 2 else 2) * 3
    b = _basliklar(p)
    assert b.index("Organizasyon şeması") > next(i for i, x in enumerate(b) if x.startswith("Madde 5.3"))
    _punto_ve_sinir(p)
    _sigar(p)


def test_sema_kalabalikta_bolunur_ve_uzun_listeyi_dusurmez(tmp_path):
    birimler = [{"birim": "Genel Müdür"}] + [{"birim": f"{i}. Bölge Müdürü", "bagli": "Genel Müdür"} for i in range(1, 8)]
    birimler += [{"birim": f"{i}. Saha Ekibi", "bagli": f"{1 + i % 7}. Bölge Müdürü"} for i in range(1, 15)]
    birimler[1]["surecler"] = [f"SR-{i:02d}" for i in range(1, 21)]
    p, s = _sema(tmp_path, birimler, 24)
    sema = _slaytlar(p, "Organizasyon şeması")
    metin = _metin(*sema)
    assert len(sema) > 1 and all(b["birim"] in metin for b in birimler) and all(x["no"] in metin for x in s)
    _punto_ve_sinir(p)
    _sigar(p)


def test_sema_alani_yoksa_rol_tablosu(tmp_path):
    profil = _profil(("iso-9001",), roller=[{"unvan": "Genel Müdür", "sorumluluk": "Politikayı onaylar."}])
    p = _uret(tmp_path, profil, _surecler(2))
    assert not _slaytlar(p, "Organizasyon şeması")
    assert "Politikayı onaylar." in _metin(*_slaytlar(p, "Roller ve sorumluluklar"))
    p = _uret(tmp_path, _profil(("iso-9001",)), _surecler(2), "b.pptx")                  # rol de yoksa surec sahipleri
    assert _surecler(1)[0]["sahip_rol"] in _metin(*_slaytlar(p, "Roller ve sorumluluklar"))


def _dogrula(organizasyon) -> str:
    p = {"sema_surum": "1", "firma": {"unvan": UNVAN}, "standartlar": [{"kod": "iso-9001"}], "organizasyon": organizasyon,
         "surecler": [{"no": f"SR-0{i}", "ad": "A", "sahip_rol": "Genel Müdür", "tur": "Ana süreç", "kart": f"YS-SK-0{i}"} for i in (1, 2)]}
    return "\n".join(hafiza.profil_dogrula(p))


@pytest.mark.parametrize(("organizasyon", "hata"), [
    ([{"birim": "Genel Müdür"}, {"birim": "Kalite Sorumlusu", "bagli": "Yok Birimi"}], "Yok Birimi"),
    ([{"birim": "A Birimi", "bagli": "B Birimi"}, {"birim": "B Birimi", "bagli": "A Birimi"}], "döngü"),
    ([{"birim": "Genel Müdür", "surecler": ["SR-09"]}], "SR-09"),
    ([{"birim": "A Birimi", "surecler": ["SR-01"]}, {"birim": "B Birimi", "surecler": ["SR-01"]}], "birden çok"),
    ([{"birim": "Ayşe Yılmaz"}], "kişi adı"),
    ([{"birim": "Genel Müdür"}, {"birim": "Genel Müdür"}], "yineleniyor"),
    ([{"birim": "Genel Müdür", "bag": "cift"}], "bag"),
    ([{"birim": "Genel Müdür", "surec": []}], "tanınmayan"),
    ("Genel Müdür", "liste"),
])
def test_organizasyon_dogrulamasi(organizasyon, hata):
    assert hata in _dogrula(organizasyon)


def test_organizasyon_gecerli():
    assert not _dogrula([{"birim": "Genel Müdür"}, {"birim": "Kalite Sorumlusu", "bagli": "Genel Müdür", "bag": "duz", "surecler": ["SR-01"]}])


# ------------------------------------------------------------------ gorseller

def test_bolum_gorselleri_onayli_ve_kirpilarak(tmp_path):
    png(tmp_path, 400, 100, "genis.png")
    g = {"yol": str(tmp_path / "genis.png"), "onay_tarihi": "2026-12-24"}
    profil = _profil(("iso-27001",), kurumsal_kimlik={"sunum_gorselleri": {
        "kapak": g, "4": g, "27001": g, "5": {"yol": g["yol"]}, "6": {**g, "yol": str(tmp_path / "yok.png")}}})
    p = _uret(tmp_path, profil, _surecler(2))

    def resimler(on):
        return [x for x in _slaytlar(p, on)[0].shapes if x.shape_type == 13]
    for on in ("Yönetim Sistemi El Kitabı", "Bölüm 4", "ISO/IEC 27001:2022 Ek A: kontroller"):
        [r] = resimler(on)
        kirpik = (400 * (1 - r.crop_left - r.crop_right)) / (100 * (1 - r.crop_top - r.crop_bottom))
        assert abs(kirpik - r.width / r.height) < .01 and (r.crop_left > 0 or r.crop_top > 0)          # oran bozulmaz
        assert r._element.nvPicPr.cNvPr.get("descr")
    assert not resimler("Bölüm 5") and not resimler("Bölüm 6")
    _punto_ve_sinir(p)


def test_gorsel_profil_dogrulamasi():
    p = {"sema_surum": "1", "firma": {"unvan": UNVAN}, "standartlar": [{"kod": "iso-9001"}],
         "kurumsal_kimlik": {"sunum_gorselleri": {"11": {"yol": "a.png"}, "4": "a.png"}}}
    hatalar = "\n".join(hafiza.profil_dogrula(p))
    assert "sunum_gorselleri.11" in hatalar and "sunum_gorselleri.4" in hatalar


def test_gorsel_tarifi_her_bolume_istem_yazar():
    s = _surecler(2)
    s[0]["ad"] = "KuzeyBulut Platform İşletimi"
    p = _profil(("iso-27001", "iso-27701", "iso-42001", "iso-10002"), kurumsal_kimlik={"palet": {**PALET, "onay_tarihi": "2026-12-24"}})
    metin = ys_gorsel.gorsel_tarifi(p, s)
    bloklar = re.findall(r"```text\n(.*?)```", metin, re.S)
    assert len(bloklar) == 12 and "sunum_gorselleri" in metin and "kuzeybulut" not in metin.lower()
    for x in bloklar:
        assert PALET["ana"] in x and "no text" in x.lower() and "no logo" in x.lower() and "recognizable person" in x
    assert len(set(bloklar)) == 12
    assert len(re.findall(r"```text", ys_gorsel.gorsel_tarifi(_profil(("iso-45001",)), []))) == 8


# ------------------------------------------------------------------ dil ve komut satiri

def test_ingilizce_sunumda_turkce_kalmaz(tmp_path):
    p = _profil(("iso-27001", "iso-27701", "iso-9001", "iso-10002"), dil="en", dokumanlar=(("YS-PR-07", "Internal Audit"),),
                organizasyon=[{"birim": "Managing Director"}, {"birim": "Support Lead", "bagli": "Managing Director", "bag": "teyit",
                                                               "surecler": ["SR-01"]}],
                madde_kaydi=[{"madde": "iso-27001:A.7.4", "haric_gerekce": "There is no office."}])
    s = _surecler(2)
    for x in s:
        x.update(ad=f"Customer Support {x['no'][-1]}", sahip_rol="Support Lead",
                 standart=[{**y, "nasil": "Single support channel"} for y in x["standart"]],
                 kpi=[{**k, "ad": "Resolved on time"} for k in x["kpi"]],
                 kanitlar=[{**k, "kayit": "Ticket record", "yer": "Jira"} for k in x["kanitlar"]])
    d = _uret(tmp_path, p, s, "k.pptx", anlati=[("h1", "1. Organisation and Its Context"), ("p", "A software company.")],
              kimlik=_kimlik(dil="en", ad="Management System Manual", hazirlayan="Quality Lead", kontrol_eden="Technology Lead",
                             onaylayan="Managing Director", sahip_rol="Managing Director", saklama_suresi="5 years"))
    metin = _metin(*d.slides)
    assert not ys_dil.turkce_kalinti(metin, [UNVAN]) and "Clause 9.2" in metin and "Main map" in metin
    b = _basliklar(d)
    assert any(x.startswith("Section 4: ") for x in b) and "ISO 10002 Section 7: Process" in b
    assert not [x for x in b if x.startswith("Department")]          # "Bölüm" burada birim degil
    _punto_ve_sinir(d)
    _sigar(d)


def test_cli_tek_dosya_ve_tarif_yazar(tmp_path):
    yol = _cli_proje(tmp_path)
    _cli_kaynak(tmp_path)
    kok, tarif = tmp_path / "proje", tmp_path / "gorsel_tarifi.md"
    assert ys_pptx.main([yol, "--cikti", str(kok / "00"), "--tarif", str(tarif)]) == 0
    assert [x.name for x in (kok / "00").iterdir()] == ["YS-EK-01 Yönetim Sistemi El Kitabı.pptx"]
    assert "KuzeyBulut" not in tarif.read_text(encoding="utf-8")


def test_bilgi_bekleyen_el_kitabi_basilmaz(tmp_path, capsys):
    yol = _cli_proje(tmp_path)
    _cli_kaynak(tmp_path)
    kok = tmp_path / "proje"
    cevaplar = {s["no"]: {"durum": "cevap", "deger": "x", "kaynak": "form", "tarih": "2027-01-01"}
                for s in soru_bankasi.yukle() if s["no"] != "S-019"}
    on_bilgi.yaz_kayit(kok, {"sema_surum": "1", "cevaplar": cevaplar, "surec_listesi_onayi": "2027-01-01"})
    komut = [yol, "--cikti", str(kok / "00"), "--tarif", str(tmp_path / "tarif.md")]
    assert ys_pptx.main(komut) == 2
    cikti = capsys.readouterr().out
    assert "ATLANDI: YS-EK-01" in cikti and "S-019" in cikti
    assert not (kok / "00").exists() and not (tmp_path / "tarif.md").exists()

    (kok / "00_HAFIZA" / "on_bilgi.json").write_text("{bozuk", encoding="utf-8")
    assert ys_pptx.main(komut) == 1
    assert "Ön bilgi kaydı okunamadı" in capsys.readouterr().err

    on_bilgi.yaz_kayit(kok, {"sema_surum": "1", "cevaplar": cevaplar, "surec_listesi_onayi": "2027-01-01"})
    on_bilgi.cevapla(kok, "S-019", durum="yok")
    assert ys_pptx.main(komut) == 0


def test_kaynak_once_03_ys_dokumanlari_altinda_aranir(tmp_path, capsys):
    """Kokteki _kaynak bozuk olsa da 03_YS_DOKUMANLARI/_kaynak okunur."""
    yol = _cli_proje(tmp_path)
    kok = tmp_path / "proje"
    kaynak = _cli_kaynak(tmp_path)
    (kok / "03_YS_DOKUMANLARI").mkdir()
    shutil.copytree(kaynak, kok / "03_YS_DOKUMANLARI" / "_kaynak")
    (kaynak / "00_Kapsam_ve_El_Kitabi" / "YS-EK-01.json").write_text("{", encoding="utf-8")
    assert ys_pptx.main([yol, "--cikti", str(kok / "00")]) == 0, capsys.readouterr()


def test_eski_kontroller_eki_blokerdir(tmp_path):
    for ad in ("YS-EK-01 Yönetim Sistemi El Kitabı.pptx", "YS-SN-01 Kontroller Eki.pptx"):
        (tmp_path / ad).write_bytes(b"x")
    bulgu = tutarlilik_tarama.eski_dosyalar(str(tmp_path), ["YS-EK-01 Yönetim Sistemi El Kitabı.pptx", "YS-SN-01 Kontroller Eki.pptx"])
    assert len(bulgu) == 1 and bulgu[0].startswith("YS-SN-01") and "eşitlenen" in bulgu[0]
    assert not tutarlilik_tarama.eski_dosyalar(str(tmp_path), ["YS-SN-01 Kontroller Eki.pptx"])


def test_uzun_ne_yapiyoruz_tabloda_yer_varsa_devam_slaydi_acmaz(tmp_path):
    s = _surecler(5)
    for i, x in enumerate(s):
        x["standart"][0].update(std="iso-9001", maddeler=["7.2"],
                                nasil=f"{i + 1}. yöntem: işe girişte eğitim tamamlanır ve yetkinlik yılda bir değerlendirilir.")
    p = _uret(tmp_path, _profil(("iso-9001",)), s)
    ayni = _slaytlar(p, "Madde 7.2")
    assert len(ayni) == 1 and all(f"{i}. yöntem" in _metin(*ayni) for i in range(1, 6))
    _sigar(p)


def test_acilis_alt_bilgisi_kesilmez_yan_bolum_petegi_tam_adli(ekli):
    s = _slaytlar(ekli[1], "ISO/IEC 27001:2022 Ek A: kontroller")[0]
    assert any("İç Kullanım" in x.text_frame.text for x in s.shapes if x.has_text_frame)
    assert "Bilgi\ngüvenliği" in [x.text_frame.text for x in _altigenler(s)]
    _sigar(ekli[1])


# ------------------------------------------------------------------ gozle kontrol sonrasi duzeltmeler

@pytest.mark.parametrize("ad", (
    "İnsan Kaynakları", "Bilgi İşlem", "Satın Alma", "Mali İşler", "Yazılım Geliştirme", "Kalite Güvence", "Üst Yönetim",
    "Muhasebe ve Finans", "Satış Pazarlama", "Teknik Destek", "Depo Lojistik", "Müşteri İlişkileri", "İdari İşler",
    "Yönetim Kurulu", "Proje Yönetimi", "Bakım Onarım", "Ankara Şubesi", "Ege Bölgesi", "Eğitim Departmanı",
    "Human Resources", "Information Technology", "Quality Assurance", "Top Management", "Customer Support", "Legal Affairs"))
def test_olagan_birim_adi_kisi_sanilmaz(ad):
    assert not _dogrula([{"birim": ad}])


def test_birim_sozcukleri_kisi_adini_ve_rol_denetimini_degistirmez():
    assert "kişi adı" in _dogrula([{"birim": "Ayşe Yılmaz"}]) and "Birimi" not in _dogrula([{"birim": "Ayşe Yılmaz"}])
    p = {"sema_surum": "1", "firma": {"unvan": UNVAN}, "standartlar": [{"kod": "iso-9001"}],
         "roller": [{"unvan": "Bilgi İşlem", "sorumluluk": "x"}]}
    assert "Bilgi İşlem" in "\n".join(hafiza.profil_dogrula(p))


def _ozet_kutusu(p, on: str) -> str:
    return next(x.text_frame.text for x in _slaytlar(p, on)[0].shapes
                if x.has_text_frame and x.text_frame.text.startswith(("Madde sayısı", "Kontrol sayısı")))


def test_bolum_acilisinda_ortak_madde_bir_kez_sayilir(ekli):
    madde = _ozet_kutusu(ekli[1], "Bölüm 4")
    assert madde.startswith("Madde sayısı: 4\n") and madde.endswith("\nKarşılıksız: 4")           # en kotu durum, madde basina bir kez
    assert _ozet_kutusu(ekli[1], "ISO/IEC 27001:2022 Ek A: kontroller").startswith("Kontrol sayısı: 93\n")


def _desen_renkleri(slayt) -> tuple:
    return tuple(str(x.fill.fore_color.rgb) for x in _altigenler(slayt) if not x.text_frame.text and x.left >= 15 * 360000)


def test_petek_deseni_bolumden_bolume_degisir(tmp_path):
    p = _uret(tmp_path, _profil(("iso-27001", "iso-27701", "iso-42001", "iso-10002")), _surecler(4))
    desenler = [d for s in p.slides if len(d := _desen_renkleri(s)) == 7 and s.shapes.title.text_frame.text != "Yönetim Sistemi El Kitabı"]
    assert len(desenler) == 11 and len(set(desenler)) == 11


def test_madde_dizininde_maddeler_once_diger_girisler_sonda(ekli):
    girisler = [x.text_frame.text for s in _slaytlar(ekli[1], "Madde dizini") for x in s.shapes
                if x.has_text_frame and x.text_frame.text and x.width > 10 * 360000 and x != s.shapes.title and x.top < 17.5 * 360000]
    assert girisler[0].startswith("4.1 ")
    assert girisler[-3:] == ["Doküman dizini", "Doküman bilgisi", "Roller ve sorumluluklar"]


def test_10002_bolum_acilisinda_petekler_dusey_ortada(tmp_path):
    p = _uret(tmp_path, _profil(("iso-10002",)), _surecler(standart=[{"std": "iso-10002", "maddeler": ["7.2"], "nasil": "x"}], kpi=[]))
    for no in (4, 6, 8):
        petek = [x for x in _altigenler(_slaytlar(p, f"ISO 10002 Bölüm {no}")[0]) if x.text_frame.text.startswith(f"{no}.")]
        ust, alt = min(x.top for x in petek), max(x.top + x.height for x in petek)
        assert abs((ust + alt) / 2 / 360000 - (ys_pptx.UST + ys_pptx.ALT) / 2) < .05
    _punto_ve_sinir(p)
