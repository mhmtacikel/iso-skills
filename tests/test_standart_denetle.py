"""iso-standart-ekle: standart_denetle.py eksik, taşan ve kopyalanmış içeriği bulur."""
import json
import shutil
import sys
import time
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / ".claude" / "skills" / "iso-standart-ekle" / "scripts"))
import standart_denetle as sd  # noqa: E402

KOD = "iso-99999"
NOLAR = [str(n) for n in range(4, 11)]
METIN = "the quick brown fox jumps over the lazy dog while seven small birds sing near an old river bank"


def _yaz(yol, icerik):
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_text(icerik if isinstance(icerik, str) else json.dumps(icerik, ensure_ascii=False, indent=1),
                   encoding="utf-8")


def _paket():
    def maddeler():
        return [{"no": n, "ad": f"Başlık {n}", "ad_en": f"Title {n}", "dokuman": ["YS-XQ-PR-01"], "kanit": "Kayıt",
                 "kanit_en": "Record"} for n in NOLAR]
    return {"sema_surum": "1", "kod": KOD, "ad": "ISO 99999", "kisaltma": "XQ", "sistem": "XQYS",
            "sistem_adi": "Deneme Sistemi", "maddeler": {"varsayilan": "2030", "surumler": {"2030": maddeler(), "2020": maddeler()}},
            "sorular": [{"no": "S-900"}], "ortak_sorular": {}, "risk": {"yontem_belgesi": None}, "el_kitabi": {"yan": None},
            "surdurme": {"sozcukler": ["deneme"]}, "egitim_birlesir": False, "tetkik_programi": "YS-XQ-PN-05",
            "taslak_ekleri": [], "tetkik_sorulari": {"Başlık 4": "Nasıl?"}, "eski_surumler": [], "dil": {"XQYS": "XQMS"}}


@pytest.fixture
def depo(tmp_path):
    _yaz(tmp_path / "_ortak/scripts/hafiza.py",
         'STANDART_KISALTMA = {"ÇY": "iso-14001", "HY": "iso-20000-1"}\nKISALTMA_SISTEMI = {"ÇY": "ÇYS", "HY": "HYYS"}\n')
    _yaz(tmp_path / f"_ortak/scripts/standartlar/{KOD}.json", _paket())
    _yaz(tmp_path / "_ortak/references/revizyon.md", "ortak")
    skill = tmp_path / f"skills/{KOD}-dokuman-seti"
    for r in sd.REHBERLER:
        _yaz(skill / "references" / r, "# Rehber\nYS-XQ-PR-01 belgesinde 1 satır ve 1. adım var.\n")
    _yaz(skill / "references/revizyon.md", "ortak ISO 14001 ÇYS")          # motordan kopya: denetlenmez
    _yaz(skill / "SKILL.md", "# Deneme\n")
    _yaz(skill / "assets/ceviri_en.json", {})
    _yaz(skill / "assets/surec_kutuphanesi.json", {"std": KOD, "surum": "2030", "surecler": [{"ad": "A", "maddeler": NOLAR}]})
    _yaz(skill / "scripts/kayitlar_99999.py", "")
    return tmp_path


def _skill(depo):
    return depo / f"skills/{KOD}-dokuman-seti"


def _hepsi(depo):
    return [b for f in (sd.paket_denetle, sd.skill_denetle, sd.tasma_denetle, sd.ozgunluk_denetle) for b in f(depo, KOD)]


def test_temiz_depo(depo):
    """İki sürümlü paket yineleme, '1' rakamı 20000-1 sayılmaz."""
    assert _hepsi(depo) == []
    assert sd.benzerlik_denetle(depo, KOD, METIN) == []


@pytest.mark.parametrize("boz,beklenen", [
    (lambda p: p.pop("dil"), "alan yok: dil"),
    (lambda p: p.update(sorular=[]), "alan boş: sorular"),
    (lambda p: p.update(kod="iso-1"), "dosya adıyla uyuşmuyor"),
    (lambda p: p["maddeler"].update(varsayilan="1999"), "varsayılan sürümün"),
    (lambda p: p["maddeler"]["surumler"]["2030"][0].update(kanit_en=""), "madde 4: kanit_en boş"),
    (lambda p: p["maddeler"]["surumler"]["2030"][1].update(no="4"), "yineleniyor: 4"),
    (lambda p: p["maddeler"]["surumler"]["2030"].pop(), "ana madde yok: 10"),
])
def test_paket_bozuk(depo, boz, beklenen):
    paket = _paket()
    boz(paket)
    _yaz(sd._paket_yolu(depo, KOD), paket)
    assert any(beklenen in b for b in sd.paket_denetle(depo, KOD))


@pytest.mark.parametrize("bozuk", [[], "bozuk", {"varsayilan": "2030", "surumler": []}])
def test_maddeler_yanlis_turde(depo, bozuk):
    paket = _paket() | {"maddeler": bozuk}
    _yaz(sd._paket_yolu(depo, KOD), paket)
    assert any(b.startswith("HATA") for b in _hepsi(depo))


def test_motor_denetle(depo):
    """İç alanları motorun yükleyicisi denetler; hatası tek satır bulgu olur."""
    motor = Path(__file__).resolve().parents[1] / "_ortak/scripts"
    for ad in ("standart_paketi.py", "soru_bankasi.json"):
        shutil.copy2(motor / ad, depo / "_ortak/scripts" / ad)
    bulgular = sd.motor_denetle(depo, KOD)
    assert len(bulgular) == 1 and bulgular[0].startswith("HATA: motor:") and f"{KOD}.json" in bulgular[0]
    shutil.copy2(motor / "standartlar/iso-50001.json", depo / "_ortak/scripts/standartlar/iso-50001.json")
    sd._paket_yolu(depo, KOD).unlink()
    assert sd.motor_denetle(depo, "iso-50001") == []


@pytest.mark.parametrize("icerik,beklenen", [("{", "okunamadı"), ("[]", "beklenen yapıda değil")])
def test_paket_json_bozuk(depo, icerik, beklenen):
    _yaz(sd._paket_yolu(depo, KOD), icerik)
    assert beklenen in sd.paket_denetle(depo, KOD)[0]


def test_skill_eksik_dosya_ve_belge(depo):
    (_skill(depo) / "references/risk-sorulari.md").unlink()
    _yaz(_skill(depo) / "references/dokuman-listesi.md", "YS-XQ-PR-011")
    metin = "\n".join(sd.skill_denetle(depo, KOD))
    assert "risk-sorulari.md:1: dosya yok" in metin and "listede yok: YS-XQ-PR-01" in metin


def test_surec_kutuphanesi(depo):
    _yaz(_skill(depo) / "assets/surec_kutuphanesi.json", {"std": "iso-14001", "surum": "2030", "surecler": [
        {"ad": "A", "maddeler": [n for n in NOLAR if n != "7"], "kpi": [{"madde": ["11.1"]}]}]})
    bulgular = sd.skill_denetle(depo, KOD)
    assert [b.split(":")[0] for b in bulgular] == ["HATA", "HATA", "UYARI"]
    assert "std iso-99999 olmalı" in bulgular[0] and "11.1" in bulgular[1] and bulgular[2].endswith("madde: 7")


@pytest.mark.parametrize("satir,ifade", [("Bkz. YS-ÇY-PR-03", "YS-ÇY-"), ("ISO 14001:2026", "14001"),
                                         ("ISO/IEC 20000-1", "20000"), ("ÇYS kurulur", "ÇYS")])
def test_tasma_ve_izin(depo, satir, ifade):
    _yaz(_skill(depo) / "SKILL.md", f"# Deneme\n{satir}\n")
    (bulgu,) = sd.tasma_denetle(depo, KOD)
    assert bulgu.startswith(f"HATA: taşma: skills/{KOD}-dokuman-seti/SKILL.md:2:") and bulgu.endswith(ifade)
    izin = depo / f".claude/skills/iso-standart-ekle/izinler/{KOD}.json"
    kayit = {"dosya": f"skills/{KOD}-dokuman-seti/SKILL.md", "ifade": ifade, "neden": "Entegre kurulum anlatımı"}
    _yaz(izin, [kayit])
    assert sd.tasma_denetle(depo, KOD) == []
    _yaz(izin, [{**kayit, "neden": " "}])
    assert len(sd.tasma_denetle(depo, KOD)) == 2
    _yaz(izin, "{")
    assert "okunamadı" in sd.tasma_denetle(depo, KOD)[0]


def test_sistem_adi_sozcuk_icinde_aranmaz(depo):
    _yaz(_skill(depo) / "SKILL.md", "ÇYSx 114001 140011")
    assert sd.tasma_denetle(depo, KOD) == []


def test_benzerlik_bulgulari_ayri_ve_ifadesiz(depo):
    _yaz(_skill(depo) / "SKILL.md", "Giriş\nThe QUICK, brown fox\njumps over the lazy dog!\nkendi sözümüz\n"
                                    "seven small birds sing near an old river bank\n")
    bulgular = sd.benzerlik_denetle(depo, KOD, METIN)
    assert [b.split("SKILL.md:")[1] for b in bulgular] == [
        "2: standart metniyle art arda 9 ortak sözcük", "5: standart metniyle art arda 9 ortak sözcük"]
    assert not any(s in " ".join(bulgular) for s in ("quick", "birds"))


@pytest.mark.parametrize("bizim,metin,var", [
    ("the quick brown fox jumps over the", METIN, False),                                   # 7 sözcük
    ("ISI İLE ÇALIŞAN IŞIK KAYNAĞI İÇİN ÖLÇÜM YAPILIR", "ısı ile çalışan ışık kaynağı için ölçüm yapılır", True),
    ("bir iki üç dört beş altı yedi-sekiz", "bir iki üç dört beş altı yedi sekiz", True),
    ("bir iki üç dört beş altı yedi sekizler", "bir iki üç dört beş altı yedi se-\nkizler", True),
    ("bir iki üç dört beş altı energy using", "bir iki üç dört beş altı energy-\nusing", True),
    ("bir iki üç\n```\ndört beş altı\n```\nyedi sekiz", "bir iki üç dört beş altı yedi sekiz", True),
])
def test_benzerlik_yazim_farklari(depo, bizim, metin, var):
    _yaz(_skill(depo) / "SKILL.md", bizim)
    assert bool(sd.benzerlik_denetle(depo, KOD, metin)) is var


def test_madde_basligi_benzerlik_sayilmaz(depo):
    paket = _paket()
    paket["maddeler"]["surumler"]["2030"][0]["ad_en"] = METIN
    _yaz(sd._paket_yolu(depo, KOD), paket)
    assert sd.benzerlik_denetle(depo, KOD, METIN) == []
    paket["maddeler"]["surumler"]["2030"][0]["kanit_en"] = "x " + METIN
    _yaz(sd._paket_yolu(depo, KOD), paket)
    assert len(sd.benzerlik_denetle(depo, KOD, METIN)) == 1


def test_benzerlik_hizi(depo):
    _yaz(_skill(depo) / "SKILL.md", "kendi sözümüzle yazılmış uzun bir rehber " * 7500)
    bas = time.perf_counter()
    sd.benzerlik_denetle(depo, KOD, METIN * 800)
    assert time.perf_counter() - bas < 10


def test_ozgunluk(depo):
    cumle = "Bu cümle başka setten olduğu gibi alınmış bir cümledir.\n"
    _yaz(_skill(depo) / "references/icerik-rehberi.md", cumle + "Bu ise yalnız bu set için yazılmış özgün cümledir.\n")
    _yaz(depo / "skills/iso-14001-dokuman-seti/references/icerik-rehberi.md", cumle)
    (bulgu,) = sd.ozgunluk_denetle(depo, KOD)
    assert bulgu.startswith("UYARI") and "%50" in bulgu and "iso-14001-dokuman-seti" in bulgu


def test_komut(depo, tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(sd, "motor_denetle", lambda *_: [])          # kurgusal depoda motor yok
    metin = tmp_path / "gizli-ad.txt"
    _yaz(metin, METIN * 10)
    assert sd.main([KOD, "--depo", str(depo), "--metin", str(metin)]) == 0
    assert sd.main([KOD, "--depo", str(depo)]) == 0 and "denetlenmedi" in capsys.readouterr().out
    _yaz(_skill(depo) / "SKILL.md", METIN)
    assert sd.main([KOD, "--depo", str(depo), "--metin", str(metin)]) == 2
    assert "gizli-ad" not in capsys.readouterr().out
    _yaz(metin, "")
    assert sd.main([KOD, "--depo", str(depo), "--metin", str(metin)]) == 1
    assert sd.main(["50001", "--depo", str(depo)]) == 1 and sd.main([]) == 1


def test_yerlesik_standart_sozlukleri_okunur():
    assert sd._yerlesik(KOK, "STANDART_KISALTMA")["ÇY"] == "iso-14001"
    assert sd._yerlesik(KOK, "KISALTMA_SISTEMI")["ÇY"] == "ÇYS"
