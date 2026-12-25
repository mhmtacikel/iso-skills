#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""El Kitabi (YS-EK-01), Kontroller Eki (YS-SN-01) ve firmaya ozel gorsel testleri."""
from __future__ import annotations

import copy
import json
import re
from pathlib import Path

import pytest
from pptx import Presentation
from pptx.util import Pt

import hafiza
import madde_matrisi as mm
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


def _ek_uret(tmp_path: Path, profil: dict, surecler: list[dict], ad: str = "YS-SN-01 Kontroller Eki.pptx", kimlik=None, **ek):
    surecler = _bagla(profil, surecler)
    return Presentation(ys_pptx.kontroller_uret(profil, surecler, mm.matris_kur(profil, surecler), str(tmp_path / ad),
                                                kimlik or _kimlik(), **ek))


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


@pytest.fixture(scope="module")
def ek(tmp_path_factory):
    return _ek_uret(tmp_path_factory.mktemp("e"), _profil(), _surecler(4))


def test_kitap_sirasi_baglam_surec_madde(sunum):
    """Firma, baglam, taraflar, kapsam, surec haritasi, iletisim, 4-10 maddeler, ilgili dokumanlar, dokuman bilgisi."""
    b = _basliklar(sunum)
    nolar = [m.group(1) for x in b if (m := re.match(r"Madde ([\d.]+)", x))]
    sayilar = [[int(x) for x in n.split(".")] for n in nolar]
    assert sayilar == sorted(sayilar) and {x[0] for x in sayilar} == {4, 5, 6, 7, 8, 9, 10}
    sira = [next(i for i, x in enumerate(b) if x.startswith(a)) for a in (
        "Yönetim Sistemi El Kitabı", "İçindekiler", "Kuruluş ve Bağlamı", "İlgili taraflar", "Kapsam ve Hariç Tutmalar",
        "Süreç haritası", "Süreçler ve Etkileşimleri", "İletişim", "Madde–Doküman Matrisi", "Madde dizini", "Bölüm 4", "Bölüm 10",
        "İlgili Dokümanlar", "Doküman bilgisi")]
    assert sira == sorted(sira) and sira[:2] == [0, 1] and sira[-1] == len(b) - 1
    assert all(x.strip() for x in b) and all(s.shapes.title.is_placeholder for s in sunum.slides)


def test_kontroller_yalniz_ektedir(sunum, ek):
    assert not [x for x in _basliklar(sunum) if "Ek A" in x]
    b = _basliklar(ek)
    assert b[0] == "Kontroller Eki" and b[1].startswith("Kontrol dizini") and any("Ek A.5" in x for x in b)
    assert not [x for x in b if x.startswith(("Madde ", "Süreç haritası"))]


def test_kitap_ve_ek_birbirine_baglanir(sunum, ek):
    def adresler(p):
        return {x.click_action.hyperlink.address for s in p.slides for x in s.shapes if x.has_text_frame and x.click_action.hyperlink.address}
    from urllib.parse import unquote
    assert "YS-SN-01 Kontroller Eki.pptx" in {unquote(a) for a in adresler(sunum)}
    assert "YS-EK-01 Yönetim Sistemi El Kitabı.pptx" in {unquote(a) for a in adresler(ek)}


def test_kontrolu_olmayan_sette_ek_acilmaz(tmp_path):
    p = _profil(("iso-9001",))
    s = _bagla(p, _surecler())
    assert ys_pptx.kontroller_uret(p, s, mm.matris_kur(p, s), str(tmp_path / "x.pptx"), _kimlik()) is None
    assert not (tmp_path / "x.pptx").exists()
    kitap = _uret(tmp_path, p, _surecler())
    assert not any("Kontroller Eki" in t.text for s in kitap.slides for _, t in _metinler(s.shapes))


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


def test_punto_en_az_12_ve_sekiller_slayt_icinde(sunum, ek):
    _punto_ve_sinir(sunum)
    _punto_ve_sinir(ek)


def _sigar(p):
    """Tahmini metin yuksekligi kutusunu asmaz."""
    for i, s in enumerate(p.slides, start=1):
        for x in s.shapes:
            if x.has_text_frame and x.text_frame.text.strip():
                assert ys_pptx.metin_yuksekligi(x) <= x.height / 360000 + 0.05, (i, x.text_frame.text[:60])
            if getattr(x, "has_table", False) and x.has_table:
                assert x.top + x.height <= 17.7 * 360000, i


def test_metin_kutusuna_sigar(sunum, ek):
    _sigar(sunum)
    _sigar(ek)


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


def test_yedi_kontrol_iki_slayt(tmp_path):
    p = _profil(("iso-27001",))
    m = [x for x in mm.matris_kur(p, []) if x["madde"].startswith("A.5.")][:7]
    yol = ys_pptx.kontroller_uret(p, [], m, str(tmp_path / "x.pptx"), _kimlik())
    slaytlar = [s for s in Presentation(yol).slides if "A.5" in s.shapes.title.text_frame.text and
                any(getattr(x, "has_table", False) and x.has_table for x in s.shapes)]
    satirlar = [len(x.table.rows) - 1 for s in slaytlar for x in s.shapes if getattr(x, "has_table", False) and x.has_table]
    assert len(slaytlar) == 2 and sum(satirlar) == 7 and max(satirlar) <= 6


def test_kanitsiz_madde_uygulaniyor_gosterilmez(tmp_path):
    p = _profil(("iso-27001",))
    p2 = {**p, "madde_kaydi": [{"madde": "iso-27001:9.2", "kanit": "Tetkik raporu", "kanit_tarihi": "2026-11-02"}]}
    for i, (profil, beklenen) in enumerate(((p, "Planlandı"), (p2, "Uygulanıyor"))):
        s = next(s for s in _uret(tmp_path, profil, [], f"{i}.pptx").slides
                 if s.shapes.title.text_frame.text.startswith("Madde 9.2"))
        metin = "\n".join(t.text for _, t in _metinler(s.shapes))
        assert f"Durum: {beklenen}" in metin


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


def test_icindekiler_harita_ve_dizin_ic_kopruleri(sunum):
    for ad in ("İçindekiler", "Süreç haritası", "Madde dizini"):
        s = next(s for s in sunum.slides if s.shapes.title.text_frame.text.startswith(ad))
        assert len([x for x in s.shapes if x.has_text_frame and x.click_action.target_slide is not None]) >= 4, ad


def test_harita_kalabalik_surecte_bolunur_kimse_dusmez(tmp_path):
    p = _uret(tmp_path, _profil(("iso-9001",)), _surecler(40))
    haritalar = [s for s in p.slides if s.shapes.title.text_frame.text.startswith("Süreç haritası")]
    metin = "\n".join(t.text for s in haritalar for _, t in _metinler(s.shapes))
    assert len(haritalar) > 1 and all(f"SR-{i:02d}" in metin for i in range(1, 41))
    _punto_ve_sinir(p)
    _sigar(p)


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


def test_ingilizce_sunumda_turkce_kalmaz(tmp_path):
    p = _profil(dil="en", dokumanlar=(("YS-PR-07", "Internal Audit"),))
    s = _surecler(2)
    for x in s:                                   # icerik Ingilizce; sabit degerler (tur, birim) Turkce kalir
        x.update(ad=f"Customer Support {x['no'][-1]}", sahip_rol="Support Lead",
                 standart=[{**y, "nasil": "Single support channel"} for y in x["standart"]],
                 kpi=[{**k, "ad": "Resolved on time"} for k in x["kpi"]],
                 kanitlar=[{**k, "kayit": "Ticket record", "yer": "Jira"} for k in x["kanitlar"]])
    k = dict(kimlik=_kimlik(dil="en", ad="Management System Manual", hazirlayan="Quality Lead", kontrol_eden="Technology Lead",
                            onaylayan="Managing Director", sahip_rol="Managing Director", saklama_suresi="5 years"))
    d = [_uret(tmp_path, p, s, "k.pptx", anlati=[("h1", "1. Organisation and Its Context"), ("p", "A software company.")], **k),
         _ek_uret(tmp_path, p, s, "e.pptx", **k)]
    metin = "\n".join(t.text for x in d for sl in x.slides for _, t in _metinler(sl.shapes))
    assert not ys_dil.turkce_kalinti(metin, [UNVAN]) and "Clause 9.2" in metin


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


def test_petek_altigenleri_ust_uste_binmez():
    cizilen = []

    class Kagit:
        def kutu(self, x, y, g, yk, *_a, **_k):
            cizilen.append((x, y, g, yk))
    ys_gorsel.petek(Kagit(), _surecler(9), PALET, 0, 0)
    assert len(cizilen) == 7
    for i, (x1, y1, g, yk) in enumerate(cizilen):
        for x2, y2, *_ in cizilen[i + 1:]:
            egim = .25 * yk                      # altigenin yan ucgeni
            yan, dik = abs(x1 - x2), abs(y1 - y2)
            assert yan >= g or dik >= yk or (yan >= g - egim and dik >= yk / 2)


def test_kontrol_tablosu_sureci_bir_kez_yazar_dizin_kesilmez(ek):
    tablo = next(x.table for s in ek.slides for x in s.shapes if getattr(x, "has_table", False) and x.has_table
                 for h in x.table.iter_cells() if "YS-SK-01" in h.text)
    metin = "\n".join(h.text for h in tablo.iter_cells())
    assert "SR-01 " not in metin
    dizin = "\n".join(t.text for _, t in _metinler(s for s in ek.slides[1].shapes))
    assert "27001 A.5 Kurumsal kontroller" in dizin and "27001 A.8 Teknolojik kontroller" in dizin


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


def test_cli_kitap_ek_ve_tarif_yazar(tmp_path):
    yol = _cli_proje(tmp_path)
    _cli_kaynak(tmp_path)
    kok, tarif = tmp_path / "proje", tmp_path / "gorsel_tarifi.md"
    assert ys_pptx.main([yol, "--cikti", str(kok / "00"), "--tarif", str(tarif)]) == 0
    assert sorted(x.name for x in (kok / "00").iterdir()) == ["YS-EK-01 Yönetim Sistemi El Kitabı.pptx", "YS-SN-01 Kontroller Eki.pptx"]
    assert "KuzeyBulut" not in tarif.read_text(encoding="utf-8")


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


def test_her_kpi_bagli_oldugu_maddede_gorunur(tmp_path):
    """KPI, maddeyi sahiplenmeyen surece ait olsa da maddesinde; kontrole bagliysa Ek A tablosunda gorunur."""
    s = _surecler(1)
    s[0]["kpi"][0]["madde"] = ["iso-9001:9.1.1"]
    s[0]["kpi"][1]["madde"] = ["iso-27001:A.8.13"]
    for x in s[0]["standart"]:                       # surec bu iki maddeyi sahiplenmiyor
        x["maddeler"] = [m for m in x["maddeler"] if not m.startswith("9.1") and m != "A.8.13"] or ["8.1"]
    p, e = _uret(tmp_path, _profil(), s), _ek_uret(tmp_path, _profil(), s)
    yer = {k["no"]: [sl.shapes.title.text_frame.text for d in (p, e) for sl in d.slides
                     if any(k["no"] in t.text for _, t in _metinler(sl.shapes))] for k in s[0]["kpi"][:2]}
    assert any("9.1.1" in b for b in yer[s[0]["kpi"][0]["no"]])
    assert any("A.8" in b for b in yer[s[0]["kpi"][1]["no"]])
    _sigar(p)


def test_haritada_kelime_ortadan_bolunmez():
    sunum = ys_pptx.Sunum(_profil(), None, _kimlik(), [])
    sl = ys_pptx.Slayt(sunum, "Deneme")
    for g, yk, punto, tip, metin in ((3.6, 1.9, 16, "dikdortgen", "Management"), (4.6, 4.0, 14, "altigen", "Finance and Administration")):
        k = sl.kutu(1, 3, g, yk, metin, punto=punto, kalin=True, tip=tip, orta=True)
        r = k.text_frame.paragraphs[0].runs[0]
        ic = g * (ys_pptx._ALTIGEN_ORANI if tip == "altigen" else 1) - (k.text_frame.margin_left + k.text_frame.margin_right) / 360000
        assert max(ys_pptx._en(w, r.font.size.pt, True) for w in metin.split()) <= ic
        assert r.font.size.pt >= 12


def test_devam_slaydi_bastan_baslar_ve_yeri_kullanir(tmp_path):
    """Yirmi gosterge: ikinci slaytta blok en ustten baslar, ucuncu slayt acilmaz."""
    s = _surecler(5)
    for x in s:
        for k in x["kpi"]:
            k["madde"] = ["iso-9001:9.1.1"]
    p = _uret(tmp_path, _profil(), s)
    ayni = [sl for sl in p.slides if sl.shapes.title.text_frame.text.startswith("Madde 9.1.1")]
    adet = sum(len(x["kpi"]) for x in s)
    assert adet == 20 and len(ayni) == 2
    ust = min(x.top for x in ayni[1].shapes if x.has_text_frame and x.text_frame.text == "Süreç ve göstergeler")
    assert ust <= min(x.top for x in ayni[0].shapes if x.has_text_frame and x.text_frame.text == "Ne yapıyoruz?")
    metin = "\n".join(t.text for sl in ayni for _, t in _metinler(sl.shapes))
    assert all(k["no"] in metin for x in s for k in x["kpi"])
    _sigar(p)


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
    metin = lambda p: "\n".join(x.text_frame.text for sl in p.slides for x in sl.shapes if x.has_text_frame)
    m = metin(_uret(tmp_path, _profil(), s, "a.pptx"))
    assert "Yoklama kaydı" not in m and "Kayıtların adı ve yeri: YS-SK-01" in m
    s[0]["kanitlar"][0]["maddeler"] = [f"{s[0]['standart'][0]['std']}:{s[0]['standart'][0]['maddeler'][0]}"]
    m = metin(_uret(tmp_path, _profil(), s, "b.pptx"))
    assert "Yoklama kaydı: Fener" in m
    assert "Kayıtların adı ve yeri" not in m      # kayitlari maddeye bagli kart, bagli olmayan maddede kanit yeri diye gosterilmez


def test_ek_a_disindaki_onlem_kontroller_ekinde(tmp_path):
    p = _profil(ek_onlemler=[{"std": "iso-27001", "ad": "Sertifikanın katılımcıya gönderilmesi", "gerekce": "R-1", "dokuman": ["YS-PR-07"],
                              "sorumlu": "Genel Müdür"}])
    yol = str(tmp_path / "YS-SN-01 Kontroller Eki.pptx")
    ys_pptx.kontroller_uret(p, [], mm.matris_kur(p, []), yol, _kimlik())
    m = [x.text_frame.text for sl in Presentation(yol).slides for x in sl.shapes if x.has_text_frame]
    assert any("Ek A dışından seçilen önlemler" in x for x in m) and any("Ek A: kontroller" in x for x in m)
    m += [h.text for sl in Presentation(yol).slides for x in sl.shapes if x.has_table for r in x.table.rows for h in r.cells]
    assert any("Sertifikanın katılımcıya gönderilmesi" in x for x in m)
