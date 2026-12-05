#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""evals/ olcum altyapisi birim testleri (ajan cagrisi yapmaz)."""
from __future__ import annotations

import json
import re
from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.shared import Cm

from evals import karsilastir as karsilastir_mod
from evals import kos as kos_mod
from evals import olc as olc_mod
from evals.karsilastir import karsilastir
from evals.olc import olc
from ys_docx import Kimlik, standart_belge

KOK = Path(__file__).resolve().parent.parent


# ----------------------------------------------------------------- brifing testleri
def test_olc_kodlar_ve_basliklar(ornek_set):
    o = olc(ornek_set)
    assert o["kodlar"] == ["BGYS-PL-01", "BGYS-PR-01"]
    assert o["basliklar"]["BGYS-PL-01"][0].startswith("1.")
    assert o["uretim_yapildi"] is True


def test_olc_bos_klasor(tmp_path):
    assert olc(str(tmp_path))["uretim_yapildi"] is False


def test_karsilastir_ayni_iki_olcum(ornek_set):
    o = olc(ornek_set)
    s = karsilastir([o, o])
    assert s["kod_jaccard_min"] == 1.0 and s["baslik_ayni_orani"] == 1.0


def test_karsilastir_farkli_kodlar():
    a = {"kodlar": ["A-PL-01"], "basliklar": {}, "sayfa": {}, "bloker": 0, "uyari": 0, "uretim_yapildi": True}
    b = {**a, "kodlar": ["A-PL-01", "A-PR-01"]}
    assert karsilastir([a, b])["kod_jaccard_min"] == 0.5


# ----------------------------------------------------------------- olc ek testler
def test_olc_sayfa_ve_ys_baslik_1(tmp_path: Path):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    st = doc.styles.add_style("YS Baslik 1", WD_STYLE_TYPE.PARAGRAPH)
    st.base_style = doc.styles["Normal"]
    doc.add_paragraph("1. Amaç", style="YS Baslik 1")
    doc.add_paragraph("Bu belge bilgi güvenliği ilkelerini tanımlar.")
    doc.add_paragraph("2. Kapsam", style="YS Baslik 1")
    doc.save(str(tmp_path / "BGYS-PL-01 Bilgi Güvenliği Politikası.docx"))

    o = olc(str(tmp_path))
    assert o["kodlar"] == ["BGYS-PL-01"]
    assert o["basliklar"]["BGYS-PL-01"] == ["1. Amaç", "2. Kapsam"]
    assert o["sayfa"]["BGYS-PL-01"] == [21.0, 29.7]
    assert karsilastir([o])["sayfa_a4_orani"] == 1.0


def test_olc_turkce_yol_ve_bulgu_sayimi(tmp_path: Path):
    hedef = tmp_path / "İstanbul_Şirket_Üretim"
    hedef.mkdir()
    k = Kimlik(
        kurulus="KuzeyBulut Yazılım Teknolojileri A.Ş.",
        ad="Bilgi Güvenliği Politikası",
        kod="BGYS-PL-01",
        sistem="BGYS",
        standart="ISO/IEC 27001:2022",
        tarih="2026-12-05",
        hazirlayan="Bilgi Güvenliği Sorumlusu",
        kontrol_eden="Teknoloji Direktörü",
        onaylayan="Genel Müdür",
    )
    d = standart_belge(
        k,
        [
            ("h1", "1. Amaç"),
            ("p", "Bu politika sette bulunmayan BGYS-PR-99 dokümanına atıf verir."),
        ],
    )
    d.kaydet(str(hedef / k.dosya_adi()))

    o = olc(str(hedef))
    assert o["uretim_yapildi"] is True
    assert o["kodlar"] == ["BGYS-PL-01"]
    assert o["bloker"] >= 1
    assert o["uyari"] == 0


def test_olc_json_bulgu_say_v3_semasi():
    sonuc = {
        "dosya_sayisi": 2,
        "kodlu": 2,
        "yol_gosterici": 0,
        "bloker": {
            "6 Kirik dokuman kodu atfi": ["a.docx: BGYS-PR-99 sette yok"],
            "4 Olculemez ifade": ["a.docx: 'düzenli olarak'", "b.docx: 'zamanında'"],
        },
        "uyari": {
            "3 Yasakli klishe": ["a.docx: 'titizlikle'"],
            "17 Jenerik bolum": ["b.docx [1. Amaç]: profil terimlerinden hicbiri gecmiyor"],
        },
        "bosluk": {
            "a.docx": {"DOLDURULACAK": 3},
        },
    }
    assert olc_mod._json_bulgu_say(sonuc) == (3, 2)
    assert olc_mod._json_bulgu_say({"bloker": {}, "uyari": {}, "bosluk": {"a.docx": {"ÖRNEK": 1}}}) == (0, 0)


def _sahte_tarama(yol: Path, govde: str) -> Path:
    yol.write_text(govde, encoding="utf-8")
    return yol


def test_olc_tarama_basarili_hata_alani_yok(ornek_set):
    o = olc(ornek_set)
    assert "tarama_hatasi" not in o
    assert o["bloker"] >= 0


def test_olc_tarama_cikis_kodu_hatali_bloker_eksi_bir(ornek_set, tmp_path: Path, monkeypatch):
    sahte = _sahte_tarama(
        tmp_path / "sahte_tarama.py",
        "import sys\nprint('kasitli tarama cokmesi', file=sys.stderr)\nsys.exit(1)\n",
    )
    monkeypatch.setattr(olc_mod, "TARAMA_BETIGI", sahte)
    o = olc(ornek_set)
    assert o["uretim_yapildi"] is True
    assert o["bloker"] == -1
    assert "kasitli tarama cokmesi" in o["tarama_hatasi"]
    assert "1" in o["tarama_hatasi"]


def test_olc_tarama_json_yoksa_bloker_eksi_bir(ornek_set, tmp_path: Path, monkeypatch):
    sahte = _sahte_tarama(tmp_path / "sahte_tarama.py", "import sys\nsys.exit(0)\n")
    monkeypatch.setattr(olc_mod, "TARAMA_BETIGI", sahte)
    o = olc(ornek_set)
    assert o["bloker"] == -1
    assert o["tarama_hatasi"]


def test_olc_tarama_bozuk_json_bloker_eksi_bir(ornek_set, tmp_path: Path, monkeypatch):
    sahte = _sahte_tarama(
        tmp_path / "sahte_tarama.py",
        "import sys\n"
        "i = sys.argv.index('--json')\n"
        "open(sys.argv[i + 1], 'w', encoding='utf-8').write('{bozuk json')\n"
        "sys.exit(0)\n",
    )
    monkeypatch.setattr(olc_mod, "TARAMA_BETIGI", sahte)
    o = olc(ornek_set)
    assert o["bloker"] == -1
    assert "okunamadi" in o["tarama_hatasi"]


def test_olc_tarama_cikis_2_gecerli_json_hata_degil(ornek_set, tmp_path: Path, monkeypatch):
    sahte = _sahte_tarama(
        tmp_path / "sahte_tarama.py",
        "import sys, json\n"
        "i = sys.argv.index('--json')\n"
        "veri = {'dosya_sayisi': 1, 'kodlu': 1, 'yol_gosterici': 0,\n"
        "        'bloker': {'4 Olculemez ifade': ['a.docx: x']}, 'uyari': {}, 'bosluk': {}}\n"
        "open(sys.argv[i + 1], 'w', encoding='utf-8').write(json.dumps(veri))\n"
        "sys.exit(2)\n",
    )
    monkeypatch.setattr(olc_mod, "TARAMA_BETIGI", sahte)
    o = olc(ornek_set)
    assert o["bloker"] == 1
    assert "tarama_hatasi" not in o


def test_karsilastir_eksi_bir_bloker_olculemedi_olarak_yayilir():
    a = {"kodlar": ["A-PL-01"], "basliklar": {}, "sayfa": {}, "bloker": 5, "uyari": 0, "uretim_yapildi": True}
    b = {**a, "bloker": -1}
    assert karsilastir([a, b])["bloker_max"] == -1
    assert karsilastir([b, a])["bloker_max"] == -1
    assert karsilastir([a, {**a, "bloker": 2}])["bloker_max"] == 5


def test_olc_cli_ve_hata(ornek_set, tmp_path: Path, capsys):
    cikti = tmp_path / "alt" / "olc.json"
    assert olc_mod.main([ornek_set, "--json", str(cikti)]) == 0
    veri = json.loads(cikti.read_text(encoding="utf-8"))
    assert veri["kodlar"] == ["BGYS-PL-01", "BGYS-PR-01"]
    assert veri["okunamayan"] == []

    assert olc_mod.main([str(tmp_path / "olmayan_klasor")]) == 1
    err = capsys.readouterr().err
    assert "HATA:" in err


def test_olc_okunamayan_docx(tmp_path: Path):
    bozuk = tmp_path / "BGYS-PL-01 Bozuk.docx"
    bozuk.write_bytes(b"bu gecerli bir zip veya docx degil")

    o = olc(str(tmp_path))
    assert o["uretim_yapildi"] is True
    assert o["okunamayan"] == ["BGYS-PL-01 Bozuk.docx"]
    assert "BGYS-PL-01" not in o["basliklar"]


# ----------------------------------------------------------- karsilastir ek testler
def test_karsilastir_metrikler_ve_cli(tmp_path: Path):
    o1 = {
        "kodlar": ["BGYS-PL-01", "BGYS-PR-01"],
        "basliklar": {"BGYS-PL-01": ["1. Amaç"], "BGYS-PR-01": ["1. Amaç"]},
        "sayfa": {"BGYS-PL-01": [21.0, 29.7], "BGYS-PR-01": [21.6, 27.9]},
        "bloker": 1,
        "uyari": 0,
        "uretim_yapildi": True,
    }
    o2 = {
        "kodlar": ["BGYS-PL-01", "BGYS-PR-01"],
        "basliklar": {"BGYS-PL-01": ["1. Amaç"], "BGYS-PR-01": ["1. Farklı"]},
        "sayfa": {"BGYS-PL-01": [29.7, 21.0], "BGYS-PR-01": [21.6, 27.9]},
        "bloker": 3,
        "uyari": 0,
        "uretim_yapildi": False,
    }
    ozet = karsilastir([o1, o2])
    assert ozet["kod_jaccard_min"] == 1.0
    assert ozet["baslik_ayni_orani"] == 0.5
    assert ozet["sayfa_a4_orani"] == 0.5
    assert ozet["bloker_max"] == 3
    assert ozet["uretim_orani"] == 0.5

    f1 = tmp_path / "o1.json"
    f2 = tmp_path / "o2.json"
    out = tmp_path / "ozet.json"
    f1.write_text(json.dumps(o1), encoding="utf-8")
    f2.write_text(json.dumps(o2), encoding="utf-8")
    assert karsilastir_mod.main([str(f1), str(f2), "--json", str(out)]) == 0
    assert json.loads(out.read_text(encoding="utf-8")) == ozet


# ------------------------------------------------------------------ kos kuru testler
def test_kos_kuru_claude(capsys):
    senaryo = str(KOK / "evals" / "senaryolar" / "P1.json")
    rc = kos_mod.main([
        "--ajan", "claude",
        "--skill", "iso-27001-dokuman-seti",
        "--senaryo", senaryo,
        "--tekrar", "1",
        "--etiket", "deneme",
        "--model", "claude-sonnet-4-6",
        "--kuru",
    ])
    assert rc == 0
    out = capsys.readouterr().out
    assert "[KURU]" in out
    assert ".claude" in out and "skills" in out and "iso-27001-dokuman-seti" in out
    assert "--output-format stream-json" in out
    assert "--verbose" in out
    assert "--setting-sources project,local" in out
    assert "--permission-mode acceptEdits" in out
    assert "--allowedTools" in out
    assert "Read" in out
    assert "Bash(py *)" in out
    assert "Bash(python *)" in out
    assert "--continue" in out
    assert "--model claude-sonnet-4-6" in out
    assert "dokum.jsonl" in out
    assert "--dangerously-skip-permissions" not in out

    # --allowedTools komuttaki son secenek olmali (sonrasinda baska -- bayragi gelmemeli)
    tur_satirlari = [s for s in out.splitlines() if s.strip().startswith("Tur ")]
    assert len(tur_satirlari) >= 2
    for satir in tur_satirlari:
        assert "--allowedTools" in satir
        sonrasi = satir.split("--allowedTools", 1)[1]
        assert " --" not in sonrasi
        assert satir.index("--model claude-sonnet-4-6") < satir.index("--allowedTools")

    komut, _ = kos_mod.komut_olustur(
        ajan="claude",
        istem="Test",
        devam=True,
        model="claude-sonnet-4-6",
    )
    idx = komut.index("--allowedTools")
    assert not any(parca.startswith("--") for parca in komut[idx + 1:])
    assert komut[idx + 1:] == [
        "Read", "Glob", "Grep", "Write", "Edit",
        "Bash(py *)", "Bash(python *)", "Bash(python3 *)", "Bash(mkdir *)", "Bash(ls *)",
    ]


def test_kos_kuru_agy(capsys):
    senaryo = str(KOK / "evals" / "senaryolar" / "P1.json")
    rc = kos_mod.main([
        "--ajan", "agy",
        "--skill", "iso-27001-dokuman-seti",
        "--senaryo", senaryo,
        "--tekrar", "1",
        "--etiket", "deneme",
        "--model", "gemini-2.5-pro",
        "--kuru",
    ])
    assert rc == 0
    out = capsys.readouterr().out
    assert ".agents" in out and "skills" in out and "iso-27001-dokuman-seti" in out
    assert "--input-format stream-json" in out
    assert "--output-format stream-json" in out
    assert "--conversation" in out
    assert "--model gemini-2.5-pro" in out
    assert "stdin:" in out
    assert "--dangerously-skip-permissions" not in out


def test_kos_izin_atlama_yasak_ve_oturum_id():
    for ayar in kos_mod.AJAN_AYARLARI.values():
        assert "--dangerously-skip-permissions" not in ayar["temel_bayraklar"]
        assert "--dangerously-skip-permissions" not in ayar["devam_bayragi"]
        assert "--dangerously-skip-permissions" not in ayar.get("son_bayraklar", [])

    satirlar_step_ve_result = [
        '{"event":"step_update","step_update":{"conversation_id":"step-111","text_delta":"merhaba"}}',
        '{"event":"result","result":{"status":"SUCCESS","conversation_id":"res-222"}}',
    ]
    assert kos_mod.oturum_id_bul(satirlar_step_ve_result) == "res-222"

    satirlar_yalniz_step = [
        '{"event":"step_update","step_update":{"conversation_id":"step-333"}}',
    ]
    assert kos_mod.oturum_id_bul(satirlar_yalniz_step) == "step-333"


def test_kos_agy_stdin_ve_komut_kurucu():
    komut, stdin_metni = kos_mod.komut_olustur(
        ajan="agy",
        istem="BGYS seti olustur",
        devam=False,
        model="gemini-2.5-pro",
    )
    assert komut == [
        "agy",
        "--input-format", "stream-json",
        "--output-format", "stream-json",
        "--model", "gemini-2.5-pro",
    ]
    assert stdin_metni is not None
    olay = json.loads(stdin_metni)
    assert olay == {"event": "user", "message": {"content": "BGYS seti olustur"}}
    assert "role" not in olay["message"]

    komut_devam, stdin_devam = kos_mod.komut_olustur(
        ajan="agy",
        istem="Devam et",
        devam=True,
        oturum_id="conv-77",
    )
    assert "--conversation" in komut_devam
    assert "conv-77" in komut_devam
    assert json.loads(stdin_devam or "")["event"] == "user"


def test_kos_agy_durumu_cikar():
    stdout = (
        '{"event":"step_update","step_update":{"text_delta":"hazirlaniyor"}}\n'
        '{"event":"result","result":{"status":"WAITING","conversation_id":"c-1","error":"approval needed"}}\n'
    )
    stderr = "INFO startup\nTool write_file permission denied in headless mode\n"
    durum = kos_mod.agy_durumu_cikar(stdout, stderr)
    assert durum["status"] == "WAITING"
    assert durum["error"] == "approval needed"
    assert durum["izin_notlari"] == ["Tool write_file permission denied in headless mode"]


def test_kos_kuru_gecici_klasor_etiket_ve_rastgele(capsys):
    senaryo = str(KOK / "evals" / "senaryolar" / "P1.json")
    yollar: list[str] = []
    for _ in range(2):
        rc = kos_mod.main([
            "--ajan", "claude",
            "--skill", "iso-27001-dokuman-seti",
            "--senaryo", senaryo,
            "--tekrar", "1",
            "--etiket", "v3test",
            "--kuru",
        ])
        assert rc == 0
        out = capsys.readouterr().out
        satir = next(s for s in out.splitlines() if "Calisma klasoru :" in s)
        klasor_yolu = satir.split("Calisma klasoru :", 1)[1].strip()
        ad = Path(klasor_yolu).name
        assert re.fullmatch(r"iso_eval_iso-27001-dokuman-seti_P1_v3test_k1_[0-9a-f]{6}", ad)
        yollar.append(ad)
    assert yollar[0] != yollar[1]


def test_kos_mevcut_sonuc_klasoru_hata(tmp_path: Path, monkeypatch, capsys):
    senaryo = str(KOK / "evals" / "senaryolar" / "P1.json")
    monkeypatch.setattr(kos_mod, "SONUCLAR_KOKU", tmp_path)
    mevcut = tmp_path / "v2" / "iso-27001-dokuman-seti" / "P1" / "k1"
    mevcut.mkdir(parents=True)

    rc = kos_mod.main([
        "--ajan", "claude",
        "--skill", "iso-27001-dokuman-seti",
        "--senaryo", senaryo,
        "--tekrar", "1",
        "--etiket", "v2",
    ])
    assert rc == 1
    assert "HATA:" in capsys.readouterr().err


def test_kos_ajan_bulunamadi_hata(tmp_path: Path, monkeypatch, capsys):
    senaryo = str(KOK / "evals" / "senaryolar" / "P1.json")
    monkeypatch.setattr(kos_mod, "SONUCLAR_KOKU", tmp_path)
    monkeypatch.setattr(kos_mod.shutil, "which", lambda _ad: None)

    rc = kos_mod.main([
        "--ajan", "claude",
        "--skill", "iso-27001-dokuman-seti",
        "--senaryo", senaryo,
        "--tekrar", "1",
        "--etiket", "ikili_yok",
    ])
    assert rc == 1
    err = capsys.readouterr().err
    assert "HATA:" in err and "bulunamadı" in err


def test_kos_skill_kopyala(tmp_path: Path):
    kaynak = kos_mod.skill_kaynak_bul("iso-27001-dokuman-seti")
    hedef_claude = kos_mod.skill_kopyala(kaynak, tmp_path / "c", "claude", "iso-27001-dokuman-seti")
    assert (hedef_claude / "SKILL.md").is_file()
    assert hedef_claude == tmp_path / "c" / ".claude" / "skills" / "iso-27001-dokuman-seti"

    hedef_agy = kos_mod.skill_kopyala(kaynak, tmp_path / "a", "agy", "iso-27001-dokuman-seti")
    assert (hedef_agy / "SKILL.md").is_file()
    assert hedef_agy == tmp_path / "a" / ".agents" / "skills" / "iso-27001-dokuman-seti"


# --------------------------------------------------------------- senaryo testleri
def test_senaryolar_sema_ve_beklenen():
    beklenen_uretim = {"P1": True, "P2": True, "P3": True, "P4": False}
    for sid, uretim in beklenen_uretim.items():
        yol = KOK / "evals" / "senaryolar" / f"{sid}.json"
        assert yol.is_file(), f"Senaryo eksik: {yol}"
        veri = json.loads(yol.read_text(encoding="utf-8"))
        assert veri["id"] == sid
        assert isinstance(veri["ad"], str) and veri["ad"]
        assert isinstance(veri["firma"], dict)
        assert veri["firma"].get("unvan")
        assert isinstance(veri["firma"].get("roller"), dict) and veri["firma"]["roller"]
        assert isinstance(veri["istem"], str) and veri["istem"]
        assert isinstance(veri["takip"], list) and 1 <= len(veri["takip"]) <= 3
        assert veri["beklenen"]["uretim_yapilmali"] is uretim
