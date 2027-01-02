#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Risk yontemi tablolari tek kaynaktan basilir; K3 yontem belgesini denetler."""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from docx import Document

import belge_dogrula
import kapi
import render
import ys_risk
from conftest import KOK

TABLOLAR = "\n\n".join(f"{{{{tablo:{a}}}}}" for a in ys_risk.RISK_TABLOLARI)


def _yaz(klasor: Path, kod: str, ek: str = TABLOLAR, sozlesme_ek: dict | None = None, dil: str = "tr") -> None:
    fikstur = KOK / "tests" / "fikstur" / "kaynak" / "YS-BG-PR-03"
    s = json.loads(fikstur.with_suffix(".json").read_text(encoding="utf-8-sig"))
    s["kimlik"]["kod"] = kod
    s["kimlik"]["ad"] = f"Belge {kod}"
    s.update(sozlesme_ek or {})
    govde = fikstur.with_suffix(".md").read_text(encoding="utf-8-sig")
    klasor.mkdir(exist_ok=True)
    (klasor / f"{kod}.json").write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")
    bas, son = govde.split("## Kayıtlar")
    (klasor / f"{kod}.md").write_text(f"{bas}{ek}\n\n## Kayıtlar{son}", encoding="utf-8")


def _profil(*standartlar: str, plan=("YS-PR-01",), **ek) -> dict:
    return {"standartlar": [{"kod": s} for s in standartlar], "dokumanlar": [{"kod": k} for k in plan], **ek}


def _risk(klasor: Path, profil: dict) -> list[str]:
    return belge_dogrula.risk_yontemi_hatalari(str(klasor), profil)


def _tablolar(yol: str) -> list[list[list[str]]]:
    return [[[h.text for h in r.cells] for r in t.rows] for t in Document(yol).tables]


def _bas(tmp_path: Path, kod: str, standartlar, ek: str = TABLOLAR, dil: str = "tr"):
    k = tmp_path / "k"
    _yaz(k, kod, ek)
    return _tablolar(render.render_bir(str(k / f"{kod}.json"), str(k / f"{kod}.md"), str(tmp_path / "o"),
                                       standartlar=standartlar))


# ------------------------------------------------------------------ basim
def test_tablolar_kaynaktan_basilir(tmp_path):
    t = _bas(tmp_path, "YS-PR-01", ["iso-27001"])
    olasilik = next(x for x in t if x[0] == ["Olasılık", "Olasılık tanımı"])
    assert olasilik[1:] == [[str(p), ys_risk.OLASILIK_TANIMI[p]] for p in (5, 4, 3, 2, 1)]
    etki = next(x for x in t if x[0] == ["Etki", "Kuruluşa Etki", "Kişiye Etki"])
    assert etki[1] == ["5", ys_risk.ETKI_KURULUS[0], ys_risk.ETKI_KISI[0]]
    seviye = next(x for x in t if x[0] == ["Etki / Olasılık", "1", "2", "3", "4", "5"])
    assert seviye[1:] == [[str(e), *ys_risk.MATRIS[e]] for e in (5, 4, 3, 2, 1)]
    kabul = next(x for x in t if x[0] == ["Seviye", "Kabul Makamı"])
    assert kabul[1:] == [["Yüksek", ys_risk.MAKAM[1]], ["Orta", ys_risk.MAKAM[0]], ["Düşük", ys_risk.MAKAM[0]],
                         ["Artık Etki 5", ys_risk.MAKAM[1]]]


@pytest.mark.parametrize("kod, standartlar, sutunlar", [
    ("YS-BG-PR-23", ["iso-27001", "iso-27701"], ["Etki", "Kuruluşa Etki"]),
    ("YS-KV-PR-22", ["iso-27001", "iso-27701"], ["Etki", "Kuruluşa Etki", "Kişiye Etki"]),
])
def test_etki_sutunlari_formla_ayni(tmp_path, kod, standartlar, sutunlar):
    assert any(x[0] == sutunlar for x in _bas(tmp_path, kod, standartlar))


def test_ingilizce_basim(tmp_path):
    k = tmp_path / "k"
    k.mkdir()
    ogeler = render._govde_cozumle(TABLOLAR, {"kimlik": {"kod": "YS-PR-01"}}, "en", ["iso-27001"])
    metin = json.dumps(ogeler, ensure_ascii=False)
    for parca in ("Likelihood definition", "Expected monthly or more often", "Impact on Organization", "High",
                  "Risk owner + Top management", "Residual Impact 5"):
        assert parca in metin, parca
    assert "Yüksek" not in metin


def test_ayrilmis_tablo_adi_sozlesmede_tanimlanamaz(tmp_path):
    _yaz(tmp_path, "YS-PR-01", sozlesme_ek={"tablolar": {"risk_seviye": {"basliklar": ["a"], "satirlar": [["b"]]}}})
    hatalar = belge_dogrula.dogrula_klasor(str(tmp_path))["YS-PR-01"]
    assert any("tablolar.risk_seviye" in h for h in hatalar)


# ------------------------------------------------------------------ K3
def test_k3_tablosuz_yontem_belgesi_ret(tmp_path):
    _yaz(tmp_path, "YS-PR-01", "")
    hatalar = kapi.kapi_k3(tmp_path, _profil("iso-27001"))
    for ad in ys_risk.RISK_TABLOLARI:
        assert any(f"{{{{tablo:{ad}}}}}" in h and "yazın" in h for h in hatalar), (ad, hatalar)


def test_k3_tablolu_yontem_belgesi_gecer(tmp_path):
    _yaz(tmp_path, "YS-PR-01")
    assert kapi.kapi_k3(tmp_path, _profil("iso-27001")) == []


@pytest.mark.parametrize("standart", ["iso-9001", "iso-14001", "iso-45001", "iso-10002", "iso-50001"])
def test_k3_risk_disi_standartta_calismaz(tmp_path, standart):
    _yaz(tmp_path, "YS-PR-01", "Risk seviyesi Kritik olabilir.")
    assert _risk(tmp_path, _profil(standart)) == []


def test_k3_cok_standartta_yontem_belgesi_plandan_bulunur(tmp_path):
    profil = _profil("iso-27001", "iso-9001", plan=("YS-PR-01", "YS-BG-PR-23"))
    _yaz(tmp_path, "YS-PR-01", "{{tablo:risk_olasilik}}\n\n{{tablo:risk_seviye}}\n\n{{tablo:risk_kabul}}")
    _yaz(tmp_path, "YS-BG-PR-23", "")
    hatalar = _risk(tmp_path, profil)
    assert hatalar and all(h.startswith("YS-BG-PR-23:") for h in hatalar)
    _yaz(tmp_path, "YS-BG-PR-23")
    assert _risk(tmp_path, profil) == []
    _yaz(tmp_path, "YS-PR-01", "")
    assert any(h.startswith("YS-PR-01:") for h in _risk(tmp_path, profil))


@pytest.mark.parametrize("ek", [
    "Risk seviyesi Düşük, Orta, Yüksek veya Kritik olur.",
    "Kritik riskler 5 iş günü içinde üst yönetime bildirilir.",
    "Kritik seviyedeki risk için plan açılır.",
    "| Seviye | Puan |\n|---|---|\n| Kritik | 20-25 |\n| Yüksek | 12-19 |\n| Orta | 6-11 |",
    "Etki 5 olan risk en az Yüksek sayılır.",
    "Etki puanı 5 ise seviye doğrudan\nYüksek kabul edilir.",
])
def test_k3_farkli_ad_veya_kural_ret(tmp_path, ek):
    _yaz(tmp_path, "YS-PR-01", f"{TABLOLAR}\n\n{ek}")
    assert _risk(tmp_path, _profil("iso-27001")), ek


def test_k3_sozlesme_tablosundaki_farkli_ad_ret(tmp_path):
    tablo = {"basliklar": ["Risk Seviyesi", "Aksiyon"], "satirlar": [["Kritik", "a"], ["Yüksek", "b"], ["Orta", "c"]]}
    _yaz(tmp_path, "YS-PR-01", f"{TABLOLAR}\n\n{{{{tablo:kendi}}}}", {"tablolar": {"kendi": tablo}})
    assert _risk(tmp_path, _profil("iso-27001"))


@pytest.mark.parametrize("ek", [
    "Olay önceliği Kritik, Yüksek, Orta veya Düşük olur.",
    "Her kritik varlık grubu en az bir riske bağlıdır.",
    "Kritik açıklar 2 gün içinde kapatılır ve risk formuna yazılır.",
    "| Olay Önceliği | Süre |\n|---|---|\n| Kritik | 1 saat |\n| Yüksek | 4 saat |\n| Orta | 1 gün |",
    "Etki 5, en düşük olasılıkta bile en az Orta sayılır. Olasılık 2 ve üzerinde Yüksek olur.",
    "Etki 5 hiçbir olasılıkta Düşük olamaz.",
    "Varlık değeri Düşük, Orta, Yüksek veya Kritik olarak sınıflandırılır.",
    "| Varlık | Değer |\n|---|---|\n| Sunucu | Kritik |\n| Yazıcı | Düşük |\n| Dizüstü | Orta |",
    "Artık etkisi 5 olan risk, seviyesi Düşük veya Orta çıksa da üst yönetim onayı ister.",
])
def test_k3_yanlis_alarm_yok(tmp_path, ek):
    _yaz(tmp_path, "YS-PR-01", f"{TABLOLAR}\n\n{ek}")
    assert _risk(tmp_path, _profil("iso-27001")) == []


def test_k3_ingilizce(tmp_path):
    _yaz(tmp_path, "YS-PR-01", "A critical risk is reported in 5 days.")
    hatalar = _risk(tmp_path, _profil("iso-27001", dil="en"))
    assert any("{{tablo:risk_seviye}}" in h for h in hatalar) and any("critical" in h for h in hatalar)


def test_k3_ingilizce_basilamayan_tabloda_kural_calismaz(tmp_path):
    # 42001 etki basliklarinin karsiligi yalniz o skill'in sozlugundedir.
    _yaz(tmp_path, "YS-PR-01", "")
    assert _risk(tmp_path, _profil("iso-42001", dil="en")) == []


def test_cli_dogrulama_profille_denetler(tmp_path, capsys):
    k = tmp_path / "k"
    _yaz(k, "YS-PR-01", "")
    py = tmp_path / "profil.json"
    py.write_text(json.dumps(_profil("iso-27001"), ensure_ascii=False), encoding="utf-8")
    assert belge_dogrula.main([str(k), "--profil", str(py)]) == 2
    assert "tablo:risk_seviye" in capsys.readouterr().err
    assert render.main([str(k), "--cikti", str(tmp_path / "o"), "--profil", str(py)]) == 0


# ------------------------------------------------------------------ tur 2: tek kaynak
ORTAK_UC = "{{tablo:risk_olasilik}}\n\n{{tablo:risk_seviye}}\n\n{{tablo:risk_kabul}}"


def _betik(std: str, modul: str) -> str:
    return (KOK / "skills" / f"iso-{std}-dokuman-seti" / "scripts" / f"{modul}.py").read_text(encoding="utf-8")


@pytest.mark.parametrize("std, modul, ad, baslik", [
    ("22301", "kayitlar_22301", "KESINTI_ETKISI", "Kesinti Etkisi"),
    ("20000-1", "kayitlar_20000", "HIZMETE_ETKI", "Hizmete Etki"),
])
def test_etki_tanimi_form_ve_belgede_tek_kaynaktan(tmp_path, std, modul, ad, baslik):
    betik = _betik(std, modul)
    assert f'"{baslik}": ys_risk.{ad}' in betik and f"\n{ad} = [" not in betik
    # Word motoru kisaltmalari ilk geciste acar; bu yuzden basimdan onceki oge karsilastirilir.
    ogeler = render._govde_cozumle("{{tablo:risk_etki}}", {"kimlik": {"kod": "YS-PR-01"}}, "tr", [f"iso-{std}"])
    basliklar, satirlar, _ = ogeler[0][1]
    assert basliklar == ["Etki", baslik] and [s[1] for s in satirlar] == getattr(ys_risk, ad)
    assert _bas(tmp_path, "YS-PR-01", [f"iso-{std}"], "{{tablo:risk_etki}}")


def test_42001_formu_makami_kaynaktan_alir():
    betik = _betik("42001", "kayitlar_42001")
    assert "makam=ys_risk.MAKAM_YZ" in betik


def test_tek_42001_kabul_tablosu(tmp_path):
    t = _bas(tmp_path, "YS-PR-01", ["iso-42001"], "{{tablo:risk_kabul}}")
    assert any(["Yüksek", "Üst yönetim"] in x and ["Orta", "Belirlenen yönetim"] in x for x in t)


@pytest.mark.parametrize("diger", ["iso-27001", "iso-45001"])
def test_ortak_kabul_tablosu_42001_makamini_ayri_sutunda_gosterir(tmp_path, diger):
    t = _bas(tmp_path, "YS-PR-01", [diger, "iso-42001"], "{{tablo:risk_kabul}}")
    kabul = next(x for x in t if x[0] == ["Seviye", "Kabul Makamı", "Kabul Makamı (42001)"])
    assert kabul[2] == ["Orta", "Risk sahibi", "Belirlenen yönetim"]
    assert kabul[1] == ["Yüksek", "Risk sahibi + Üst yönetim", "Üst yönetim"]


def test_ust_yonetim_rolu_kabul_tablosuna_satir_olur(tmp_path):
    k = tmp_path / "k"
    _yaz(k, "YS-PR-01")
    py = tmp_path / "profil.json"
    profil = _profil("iso-27001", risk_kabul_ust_yonetim_rolleri=["Genel Müdür", "Direktör"])
    py.write_text(json.dumps(profil, ensure_ascii=False), encoding="utf-8")
    assert render.main([str(k), "--cikti", str(tmp_path / "o"), "--profil", str(py)]) == 0
    t = _tablolar(str(next((tmp_path / "o").glob("*.docx"))))
    kabul = next(x for x in t if x[0] == ["Seviye", "Kabul Makamı"])
    assert kabul[-1] == ["Risk sahibi Genel Müdür veya Direktör ise", "Risk sahibi + Üst yönetim"]


# ------------------------------------------------------------------ tur 2: K3 kurali
@pytest.mark.parametrize("standart", ["iso-22301", "iso-20000-1"])
def test_k3_22301_ve_20000_etki_tablosu_ister(tmp_path, standart):
    _yaz(tmp_path, "YS-PR-01", ORTAK_UC)
    hatalar = _risk(tmp_path, _profil(standart))
    assert len(hatalar) == 1 and "{{tablo:risk_etki}}" in hatalar[0]
    _yaz(tmp_path, "YS-PR-01")
    assert _risk(tmp_path, _profil(standart)) == []


@pytest.mark.parametrize("ek", [
    "15-25 Yüksek, 8-14 Orta, 1-7 Düşük.",
    "- Yüksek: 15-25\n- Orta: 8-14",
    "| Puan | Sonuç |\n|---|---|\n| 15-25 | Yüksek |\n| 8-14 | Orta |",
    "| Olasılık / Etki | 1 | 5 |\n|---|---|---|\n| 5 | Orta | Yüksek |",
    "| Öncelik | Risk | Süre |\n|---|---|---|\n| 1 | Kritik | 1 gün |\n| 2 | Yüksek | 5 gün |",
    "| Öncelik | Risk Seviyesi |\n|---|---|\n| 1 | Kritik |\n| 2 | Yüksek |",
    "Risk Kritik ise 1 gün içinde bildirilir.",
    "Etki 5 ise olasılık 1 olsa bile Yüksek.",
    "Etkisi 5 olan risk Yüksektir.",
    "Etki 5 olan risk en düşük olasılıkta bile Yüksek sayılır.",
])
def test_k3_elle_yazilan_seviye_ret(tmp_path, ek):
    _yaz(tmp_path, "YS-PR-01", f"{TABLOLAR}\n\n{ek}")
    assert _risk(tmp_path, _profil("iso-27001")), ek


@pytest.mark.parametrize("ek", [
    "Risk seviyesi Yüksek olan kritik sistemlerde geçici önlem uygulanır.",
    "CVSS puanına göre açıklar Kritik, Yüksek, Orta ve Düşük olarak ayrılır.",
    "Faaliyetin etki seviyesi Düşük, Orta, Yüksek veya Kritik yazılır.",
    "Etki 5 olan riskin olasılığı 2 ve üstündeyse Yüksek olur.",
    "Etki 5 olan risk kırılgan grubu ilgilendiriyorsa her zaman Yüksek olur.",
    "Artık seviye Yüksek veya etki 5 ise üst yönetim onayı gerekir.",
    "| Tedarikçi | Önem | Risk Sahibi |\n|---|---|---|\n| Bulut A.Ş. | Kritik | BT Müdürü |",
])
def test_k3_tur2_yanlis_alarm_yok(tmp_path, ek):
    _yaz(tmp_path, "YS-PR-01", f"{TABLOLAR}\n\n{ek}")
    assert _risk(tmp_path, _profil("iso-27001")) == []


# ------------------------------------------------------------------ tur 2: kapsam ve iletiler
def test_k3_eksik_yontem_belgeleri_icin_tek_ileti(tmp_path):
    _yaz(tmp_path, "YS-PR-01", "")
    hatalar = _risk(tmp_path, _profil("iso-27001", "iso-27701"))
    assert len(hatalar) == 1, hatalar
    assert "YS-BG-PR-23" in hatalar[0] and "YS-KV-PR-22" in hatalar[0] and "plana ekleyin" in hatalar[0]


def test_ortak_belgede_etki_isareti_ne_yapilacagini_soyler(tmp_path):
    with pytest.raises(ValueError, match="yöntem belgesine"):
        _bas(tmp_path, "YS-PR-01", ["iso-27001", "iso-27701"], "{{tablo:risk_etki}}")


def test_k3_pr01_yontem_belgesiyle_birlikte_de_denetlenir(tmp_path):
    profil = _profil("iso-22301", plan=("YS-PR-01", "YS-İS-PR-03"))
    _yaz(tmp_path, "YS-İS-PR-03")
    _yaz(tmp_path, "YS-PR-01", "")
    hatalar = _risk(tmp_path, profil)
    assert len(hatalar) == 3 and all(h.startswith("YS-PR-01:") for h in hatalar), hatalar
    _yaz(tmp_path, "YS-PR-01", ORTAK_UC)
    assert _risk(tmp_path, profil) == []


@pytest.mark.parametrize("plan", [("YS-PR-05",), ("YS-PR-01",)])
def test_k3_denetlenecek_belge_yoksa_reddetmez_ama_yazar(tmp_path, capsys, plan):
    k = tmp_path / "k"
    _yaz(k, "YS-PR-05", "")
    py = tmp_path / "profil.json"
    profil = _profil("iso-27001", plan=plan)
    py.write_text(json.dumps(profil, ensure_ascii=False), encoding="utf-8")
    assert _risk(k, profil) == []
    for calistir in (lambda: kapi.main(["K3", "--kaynak", str(k), "--profil", str(py)]),
                     lambda: belge_dogrula.main([str(k), "--profil", str(py)])):
        capsys.readouterr()
        calistir()
        assert "UYARI: risk yöntemi denetlenmedi" in capsys.readouterr().err


def test_k3_denetim_yapildiysa_uyari_yok(tmp_path):
    _yaz(tmp_path, "YS-PR-01")
    assert belge_dogrula.risk_yontemi_uyarilari(str(tmp_path), _profil("iso-27001")) == []
    assert belge_dogrula.risk_yontemi_uyarilari(str(tmp_path), _profil("iso-9001")) == []


# ------------------------------------------------------------------ tur 3
def test_k3_tablo_iletisi_ne_yapilacagini_soyler(tmp_path):
    _yaz(tmp_path, "YS-PR-01", f"{TABLOLAR}\n\n| Risk Seviyesi | Süre |\n|---|---|\n| Yüksek | 30 gün |\n| Orta | 90 gün |")
    ileti, = _risk(tmp_path, _profil("iso-27001"))
    for parca in ("Seviye tanımı ise", "{{tablo:risk_seviye}}", "süre", "aksiyon", "madde listesi"):
        assert parca in ileti, parca
    _yaz(tmp_path, "YS-PR-01",
         f"{TABLOLAR}\n\n- Yüksek risk: plan 30 gün içinde açılır.\n- Orta risk: plan 90 gün içinde açılır.")
    assert _risk(tmp_path, _profil("iso-27001")) == []


@pytest.mark.parametrize("yazilan, eksik", [("YS-İS-PR-03", "YS-PR-01"), ("YS-PR-01", "YS-İS-PR-03")])
def test_k3_yazilmamis_yontem_belgesi_uyarida_koduyla_gecer(tmp_path, yazilan, eksik):
    profil = _profil("iso-22301", plan=("YS-PR-01", "YS-İS-PR-03"))
    _yaz(tmp_path, yazilan)
    hatalar, uyarilar = belge_dogrula.risk_yontemi_denetimi(str(tmp_path), profil)
    assert hatalar == []
    uyari, = uyarilar
    assert uyari.startswith("risk yöntemi denetlenmedi:") and eksik in uyari and yazilan not in uyari
    _yaz(tmp_path, eksik)
    assert belge_dogrula.risk_yontemi_denetimi(str(tmp_path), profil) == ([], [])
