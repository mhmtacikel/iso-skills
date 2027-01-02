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

import hafiza
from evals import karsilastir as karsilastir_mod
from evals import kos as kos_mod
from evals import olc as olc_mod
from evals.karsilastir import karsilastir
from evals.olc import dokum_durumu, dokum_durumu_satirlar, olc
from ys_docx import Kimlik, standart_belge

KOK = Path(__file__).resolve().parent.parent


# ----------------------------------------------------------------- brifing testleri
def test_olc_kodlar_ve_basliklar(ornek_set):
    o = olc(ornek_set)
    assert o["kodlar"] == ["YS-BG-PL-01", "YS-BG-PR-01"]
    assert o["basliklar"]["YS-BG-PL-01"][0].startswith("1.")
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
    doc.save(str(tmp_path / "YS-BG-PL-01 Bilgi Güvenliği Politikası.docx"))

    o = olc(str(tmp_path))
    assert o["kodlar"] == ["YS-BG-PL-01"]
    assert o["basliklar"]["YS-BG-PL-01"] == ["1. Amaç", "2. Kapsam"]
    assert o["sayfa"]["YS-BG-PL-01"] == [21.0, 29.7]
    assert karsilastir([o])["sayfa_a4_orani"] == 1.0


def test_olc_turkce_yol_ve_bulgu_sayimi(tmp_path: Path):
    hedef = tmp_path / "İstanbul_Şirket_Üretim"
    hedef.mkdir()
    k = Kimlik(
        kurulus="KuzeyBulut Yazılım Teknolojileri A.Ş.",
        ad="Bilgi Güvenliği Politikası",
        kod="YS-BG-PL-01",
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
            ("p", "Bu politika sette bulunmayan YS-BG-PR-99 dokümanına atıf verir."),
        ],
    )
    d.kaydet(str(hedef / k.dosya_adi()))

    o = olc(str(hedef))
    assert o["uretim_yapildi"] is True
    assert o["kodlar"] == ["YS-BG-PL-01"]
    assert o["bloker"] >= 1
    assert o["uyari"] == 0


def test_olc_json_bulgu_say_v3_semasi():
    sonuc = {
        "dosya_sayisi": 2,
        "kodlu": 2,
        "yol_gosterici": 0,
        "bloker": {
            "6 Kirik dokuman kodu atfi": ["a.docx: YS-BG-PR-99 sette yok"],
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
    assert veri["kodlar"] == ["YS-BG-PL-01", "YS-BG-PR-01"]
    assert veri["okunamayan"] == []

    assert olc_mod.main([str(tmp_path / "olmayan_klasor")]) == 1
    err = capsys.readouterr().err
    assert "HATA:" in err


def test_olc_okunamayan_docx(tmp_path: Path):
    bozuk = tmp_path / "YS-BG-PL-01 Bozuk.docx"
    bozuk.write_bytes(b"bu gecerli bir zip veya docx degil")

    o = olc(str(tmp_path))
    assert o["uretim_yapildi"] is True
    assert o["okunamayan"] == ["YS-BG-PL-01 Bozuk.docx"]
    assert "YS-BG-PL-01" not in o["basliklar"]


# ----------------------------------------------------------- karsilastir ek testler
def test_karsilastir_metrikler_ve_cli(tmp_path: Path):
    o1 = {
        "kodlar": ["YS-BG-PL-01", "YS-BG-PR-01"],
        "basliklar": {"YS-BG-PL-01": ["1. Amaç"], "YS-BG-PR-01": ["1. Amaç"]},
        "sayfa": {"YS-BG-PL-01": [21.0, 29.7], "YS-BG-PR-01": [21.6, 27.9]},
        "bloker": 1,
        "uyari": 0,
        "uretim_yapildi": True,
    }
    o2 = {
        "kodlar": ["YS-BG-PL-01", "YS-BG-PR-01"],
        "basliklar": {"YS-BG-PL-01": ["1. Amaç"], "YS-BG-PR-01": ["1. Farklı"]},
        "sayfa": {"YS-BG-PL-01": [29.7, 21.0], "YS-BG-PR-01": [21.6, 27.9]},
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
    limit_satir = next(s for s in out.splitlines() if "Limit bekle" in s)
    assert "hayır" in limit_satir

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
        "Bash(cd *)", "Bash(echo *)", "Bash(head *)", "Bash(tail *)", "Bash(wc *)",
        "Bash(cat *)", "Bash(find *)", "Bash(sort *)",
        "PowerShell(py *)", "PowerShell(python *)",
        "PowerShell(Get-ChildItem *)", "PowerShell(Get-Content *)",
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
        "--mode", "accept-edits",
        "--settings", kos_mod._AGY_AYARI,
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
    beklenen_uretim = {"P1": True, "P2": True, "P3": True, "P4": False, "P5": True}
    for sid, uretim in beklenen_uretim.items():
        yol = KOK / "evals" / "senaryolar" / f"{sid}.json"
        assert yol.is_file(), f"Senaryo eksik: {yol}"
        veri = json.loads(yol.read_text(encoding="utf-8"))
        assert veri["id"] == sid
        assert isinstance(veri["ad"], str) and veri["ad"]
        assert isinstance(veri["firma"], dict)
        assert veri["firma"].get("unvan")
        if "olcek" in veri["firma"] and veri["firma"]["olcek"] is not None:
            assert veri["firma"]["olcek"] in hafiza.GECERLI_OLCEKLER, (
                f"{sid}: gecersiz olcek {veri['firma']['olcek']!r}"
            )
        assert isinstance(veri["firma"].get("roller"), dict) and veri["firma"]["roller"]
        assert isinstance(veri["istem"], str) and veri["istem"]
        assert isinstance(veri["takip"], list) and 1 <= len(veri["takip"]) <= 3
        if uretim:
            assert "Logomuz yok" in veri["takip"][0], f"{sid}: takip[0] logo onayi icermeli"
            assert "OSINT" in veri["takip"][0], f"{sid}: takip[0] OSINT yaniti icermeli"
        assert veri["beklenen"]["uretim_yapilmali"] is uretim


# ---------------------------------------------- dokum_durumu, yarim kosum ve limit
def _satirlar_yaz(yol: Path, nesneler: list[dict | str]) -> Path:
    satirlar = [
        o if isinstance(o, str) else json.dumps(o, ensure_ascii=False)
        for o in nesneler
    ]
    yol.write_text("\n".join(satirlar) + "\n", encoding="utf-8")
    return yol


def test_dokum_durumu_limit_429_ve_sifirlanma(tmp_path: Path):
    dokum = _satirlar_yaz(
        tmp_path / "dokum.jsonl",
        [
            "bozuk satir json degil",
            "{bozuk json",
            {
                "type": "rate_limit_event",
                "rate_limit_info": {"status": "rejected", "resetsAt": 1796566800},
            },
            {
                "type": "result",
                "is_error": True,
                "api_error_status": 429,
                "result": "You've hit your 5-hour limit",
                "permission_denials": [],
            },
        ],
    )
    d = dokum_durumu(dokum)
    assert d["tamamlandi"] is False
    assert d["kesinti"] == "limit"
    assert d["limit_sifirlanma"] == 1796566800
    assert d["izin_reddi"] == []

    # api_error_status string "429"
    d_str = dokum_durumu_satirlar([
        json.dumps({"type": "result", "is_error": True, "api_error_status": "429"}),
    ])
    assert d_str["tamamlandi"] is False
    assert d_str["kesinti"] == "limit"

    # api_error_status yoksa: metinde "limit" + rejected rate_limit_event -> "limit"
    d_metin = dokum_durumu_satirlar([
        json.dumps({"type": "rate_limit_event", "rate_limit_info": {"status": "rejected", "resetsAt": 1800000000}}),
        json.dumps({"type": "result", "is_error": True, "result": "5-hour limit reached"}),
    ])
    assert d_metin["tamamlandi"] is False
    assert d_metin["kesinti"] == "limit"
    assert d_metin["limit_sifirlanma"] == 1800000000

    # rejected rate_limit_event olmadan yalniz metinde "limit" -> "hata"
    d_yok = dokum_durumu_satirlar([
        json.dumps({"type": "result", "is_error": True, "result": "5-hour limit reached"}),
    ])
    assert d_yok["tamamlandi"] is False
    assert d_yok["kesinti"] == "hata"


def test_dokum_durumu_hata_429_degil(tmp_path: Path):
    dokum = _satirlar_yaz(
        tmp_path / "dokum.jsonl",
        [
            {"type": "result", "is_error": True, "api_error_status": 500, "result": "Internal server error"},
        ],
    )
    d = dokum_durumu(dokum)
    assert d["tamamlandi"] is False
    assert d["kesinti"] == "hata"
    assert d["limit_sifirlanma"] is None


def test_dokum_durumu_normal_biten(tmp_path: Path):
    dokum = _satirlar_yaz(
        tmp_path / "dokum.jsonl",
        [
            {"type": "rate_limit_event", "rate_limit_info": {"status": "rejected", "resetsAt": 1796566800}},
            {"type": "rate_limit_event", "rate_limit_info": {"status": "allowed", "resetsAt": 1796570000}},
            {"type": "result", "is_error": False, "result": "Dokuman seti tamamlandi."},
        ],
    )
    d = dokum_durumu(dokum)
    assert d["tamamlandi"] is True
    assert d["kesinti"] is None
    assert d["limit_sifirlanma"] is None


def test_dokum_durumu_zaman_asimi(tmp_path: Path):
    dokum = _satirlar_yaz(
        tmp_path / "dokum.jsonl",
        [
            {"type": "result", "is_error": False, "result": "Ilk tur tamam"},
            {"kos_olay": "zaman_asimi"},
        ],
    )
    d = dokum_durumu(dokum)
    assert d["tamamlandi"] is False
    assert d["kesinti"] == "zaman_asimi"


def test_dokum_durumu_yok_veya_bos(tmp_path: Path):
    beklenen = {"tamamlandi": None, "kesinti": None, "izin_reddi": [], "limit_sifirlanma": None}
    assert dokum_durumu(tmp_path / "yok.jsonl") == beklenen

    bos = tmp_path / "bos.jsonl"
    bos.write_text("", encoding="utf-8")
    assert dokum_durumu(bos) == beklenen

    sadece_bozuk = tmp_path / "bozuk.jsonl"
    sadece_bozuk.write_text("not json\n[1, 2, 3]\n", encoding="utf-8")
    assert dokum_durumu(sadece_bozuk) == beklenen


def test_dokum_durumu_izin_reddi_tekrarsiz_ve_sinir(tmp_path: Path):
    uzun_deger = "x" * 250
    dokum = _satirlar_yaz(
        tmp_path / "dokum.jsonl",
        [
            {
                "type": "result",
                "is_error": False,
                "permission_denials": [
                    {"tool_name": "Bash", "tool_input": {"command": "cd /a && py b.py"}},
                    {"tool_name": "PowerShell", "tool_input": {"command": "py hafiza.py"}},
                ],
            },
            {
                "type": "result",
                "is_error": False,
                "permission_denials": [
                    {"tool_name": "Bash", "tool_input": {"command": "cd /a && py b.py"}},
                    {"tool_name": "Write", "tool_input": {"file_path": uzun_deger}},
                ],
            },
        ],
    )
    d = dokum_durumu(dokum)
    assert d["tamamlandi"] is True
    assert len(d["izin_reddi"]) == 3
    assert d["izin_reddi"][0] == "Bash: cd /a && py b.py"
    assert d["izin_reddi"][1] == "PowerShell: py hafiza.py"
    assert d["izin_reddi"][2].startswith("Write: {")
    assert len(d["izin_reddi"][2].split(": ", 1)[1]) == 200

    # En fazla 20 oge siniri
    coklu = [
        {
            "type": "result",
            "is_error": False,
            "permission_denials": [
                {"tool_name": "Bash", "tool_input": {"command": f"echo {n}"}}
                for n in range(25)
            ],
        }
    ]
    d_sinir = dokum_durumu_satirlar([json.dumps(coklu[0])])
    assert len(d_sinir["izin_reddi"]) == 20


def test_dokum_durumu_agy_durumlari(tmp_path: Path):
    d_err = dokum_durumu(_satirlar_yaz(
        tmp_path / "err.jsonl",
        [{"kos_olay": "ajan_durumu", "tur": 1, "ajan_durumu": {"status": "ERROR"}}],
    ))
    assert d_err["tamamlandi"] is False
    assert d_err["kesinti"] == "hata"

    d_wait = dokum_durumu_satirlar([
        json.dumps({"kos_olay": "ajan_durumu", "tur": 1, "ajan_durumu": {"status": "WAITING"}}),
    ])
    assert d_wait["tamamlandi"] is False and d_wait["kesinti"] == "hata"

    d_no = dokum_durumu_satirlar([
        json.dumps({"kos_olay": "ajan_durumu", "tur": 1, "ajan_durumu": {"status": "NO_RESULT"}}),
    ])
    assert d_no["tamamlandi"] is False and d_no["kesinti"] == "hata"

    d_to = dokum_durumu_satirlar([
        json.dumps({"kos_olay": "ajan_durumu", "tur": 1, "ajan_durumu": {"status": "TIMEOUT"}}),
    ])
    assert d_to["tamamlandi"] is False and d_to["kesinti"] == "zaman_asimi"

    d_ok = dokum_durumu_satirlar([
        json.dumps({"kos_olay": "ajan_durumu", "tur": 1, "ajan_durumu": {"status": "SUCCESS"}}),
    ])
    assert d_ok["tamamlandi"] is True and d_ok["kesinti"] is None


def test_olc_dokum_durumu_anahtarlari(tmp_path: Path):
    # dokum.jsonl olmayan klasor
    bos = tmp_path / "dokumsuz"
    bos.mkdir()
    o_yok = olc(bos)
    assert o_yok["tamamlandi"] is None
    assert o_yok["kesinti"] is None
    assert o_yok["izin_reddi"] == []

    # dokum.jsonl olan klasor
    dolu = tmp_path / "dokumlu"
    dolu.mkdir()
    _satirlar_yaz(
        dolu / "dokum.jsonl",
        [
            {"type": "rate_limit_event", "rate_limit_info": {"status": "rejected", "resetsAt": 1796566800}},
            {
                "type": "result",
                "is_error": True,
                "api_error_status": 429,
                "result": "You've hit your 5-hour limit",
                "permission_denials": [
                    {"tool_name": "Bash", "tool_input": {"command": "wc -l x.py"}},
                ],
            },
        ],
    )
    o_var = olc(dolu)
    assert o_var["tamamlandi"] is False
    assert o_var["kesinti"] == "limit"
    assert o_var["izin_reddi"] == ["Bash: wc -l x.py"]


def test_karsilastir_tamamlanmayan_ve_eski_olcum():
    tamam = {
        "kodlar": ["A-PL-01"], "basliklar": {}, "sayfa": {},
        "bloker": 2, "uyari": 0, "uretim_yapildi": True, "tamamlandi": True,
    }
    yarim = {**tamam, "bloker": 0, "tamamlandi": False}
    ozet_yarim = karsilastir([tamam, yarim])
    assert ozet_yarim["bloker_max"] == -1
    assert ozet_yarim["tamamlanmayan"] == 1

    # tamamlandi anahtari olmayan eski olcumler etkilenmez
    eski_1 = {"kodlar": ["A-PL-01"], "basliklar": {}, "sayfa": {}, "bloker": 1, "uyari": 0, "uretim_yapildi": True}
    eski_2 = {**eski_1, "bloker": 4}
    ozet_eski = karsilastir([eski_1, eski_2])
    assert ozet_eski["bloker_max"] == 4
    assert ozet_eski["tamamlanmayan"] == 0

    # tamamlandi None (dokum.jsonl yok) tamamlanmayan sayilmaz
    belirsiz = {**eski_1, "tamamlandi": None}
    ozet_belirsiz = karsilastir([belirsiz, eski_2])
    assert ozet_belirsiz["bloker_max"] == 4
    assert ozet_belirsiz["tamamlanmayan"] == 0

    assert karsilastir([])["tamamlanmayan"] == 0


def test_kos_allowed_tools_genis_ve_izin_atlama_yok(capsys):
    komut, _ = kos_mod.komut_olustur(ajan="claude", istem="Test", devam=False)
    idx = komut.index("--allowedTools")
    izinliler = komut[idx + 1:]
    assert "PowerShell(py *)" in izinliler
    assert "Bash(cd *)" in izinliler
    for beklenen in (
        "Bash(echo *)", "Bash(head *)", "Bash(tail *)", "Bash(wc *)",
        "Bash(cat *)", "Bash(find *)", "Bash(sort *)",
        "PowerShell(python *)", "PowerShell(Get-ChildItem *)", "PowerShell(Get-Content *)",
    ):
        assert beklenen in izinliler
    yasak = {"--dangerously-skip-permissions", "--allow-dangerously-skip-permissions", "--yolo"}
    for ayar in kos_mod.AJAN_AYARLARI.values():
        tum = [*ayar.get("temel_bayraklar", []), *ayar.get("devam_bayragi", []), *ayar.get("son_bayraklar", [])]
        assert yasak.isdisjoint(tum)

    # --kuru --limit-bekle ciktida gorunur
    senaryo = str(KOK / "evals" / "senaryolar" / "P1.json")
    rc = kos_mod.main([
        "--ajan", "claude",
        "--skill", "iso-27001-dokuman-seti",
        "--senaryo", senaryo,
        "--tekrar", "1",
        "--etiket", "deneme",
        "--limit-bekle",
        "--kuru",
    ])
    assert rc == 0
    out = capsys.readouterr().out
    limit_satir = next(s for s in out.splitlines() if "Limit bekle" in s)
    assert "evet" in limit_satir


def _sahte_senaryo_ve_skill(tmp_path: Path) -> tuple[Path, Path]:
    skill_dir = tmp_path / "sahte_skill"
    skill_dir.mkdir(exist_ok=True)
    (skill_dir / "SKILL.md").write_text("# Sahte skill\n", encoding="utf-8")

    senaryo_yolu = tmp_path / "senaryo_3tur.json"
    senaryo_yolu.write_text(
        json.dumps(
            {
                "id": "T1",
                "ad": "Uc turlu limit testi",
                "firma": {"unvan": "Test A.Ş.", "roller": {"ust_yonetim": "Genel Müdür"}},
                "istem": "Birinci tur istemi",
                "takip": ["Ikinci tur istemi", "Ucuncu tur istemi"],
                "beklenen": {"uretim_yapilmali": True},
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    return senaryo_yolu, skill_dir


def _limit_ciktisi(
    resets_at: int | None = 2000,
    *,
    asistan_ciktisi: bool = False,
    hatali_asistan: bool = False,
) -> str:
    satirlar = []
    if hatali_asistan:
        satirlar.append(json.dumps({
            "type": "assistant",
            "error": "rate_limit",
            "message": {
                "role": "assistant",
                "content": [{"type": "text", "text": "You've hit your 5-hour limit"}],
            },
        }))
    if asistan_ciktisi:
        satirlar.append(json.dumps({
            "type": "assistant",
            "message": {
                "role": "assistant",
                "content": [{"type": "text", "text": "Kapsamı analiz ediyorum."}],
            },
        }))
    if resets_at is not None:
        satirlar.append(json.dumps({
            "type": "rate_limit_event",
            "rate_limit_info": {"status": "rejected", "resetsAt": resets_at},
        }))
    satirlar.append(json.dumps({
        "type": "result",
        "is_error": True,
        "api_error_status": 429,
        "result": "You've hit your 5-hour limit",
        "permission_denials": [],
    }))
    return "\n".join(satirlar) + "\n"


def _basarili_cikti(metin: str = "Tamam") -> str:
    return json.dumps({"type": "result", "is_error": False, "result": metin}) + "\n"


def test_kos_limit_bekle_kapali_kalan_turlari_atlar(tmp_path: Path, monkeypatch, capsys):
    senaryo_yolu, skill_dir = _sahte_senaryo_ve_skill(tmp_path)
    cagrilar: list[list[str]] = []
    uykular: list[float] = []

    def sahte_tur(komut, calisma_klasoru, stdin_metni=None, zaman_asimi_sn=0.0):
        cagrilar.append(list(komut))
        return 0, _limit_ciktisi(2000), "", False

    monkeypatch.setattr(kos_mod, "_tur_calistir", sahte_tur)
    monkeypatch.setattr(kos_mod, "_uyu", lambda sn: uykular.append(sn))
    monkeypatch.setattr(kos_mod, "skill_kopyala", lambda *a, **kw: None)

    yollar = kos_mod.kos(
        ajan="claude",
        skill="sahte_skill",
        senaryo_yolu=senaryo_yolu,
        tekrar=1,
        etiket="test_limit_kapali",
        skill_kaynak=str(skill_dir),
        sonuclar_koku=tmp_path / "sonuclar",
        limit_bekle=False,
    )
    assert len(cagrilar) == 1
    assert uykular == []

    cap = capsys.readouterr()
    assert "UYARI (k1 tur 1): kullanım limiti; kalan turlar atlandı." in cap.err
    assert "(YARIM: limit)" in cap.out

    olcum_yolu = yollar[0]
    olcum = json.loads(olcum_yolu.read_text(encoding="utf-8"))
    assert olcum["tamamlandi"] is False
    assert olcum["kesinti"] == "limit"

    dokum_satirlari = [
        json.loads(s)
        for s in (olcum_yolu.parent / "dokum.jsonl").read_text(encoding="utf-8").splitlines()
        if s.strip()
    ]
    assert {"kos_olay": "limit", "tur": 1, "sifirlanma": 2000} in dokum_satirlari


def test_kos_limit_bekle_acik_bekler_ve_devam_eder(tmp_path: Path, monkeypatch, capsys):
    senaryo_yolu, skill_dir = _sahte_senaryo_ve_skill(tmp_path)
    cagrilar: list[list[str]] = []
    uykular: list[float] = []

    def sahte_tur(komut, calisma_klasoru, stdin_metni=None, zaman_asimi_sn=0.0):
        cagrilar.append(list(komut))
        if len(cagrilar) == 1:
            return 0, _limit_ciktisi(1600, asistan_ciktisi=True), "", False
        return 0, _basarili_cikti(f"cagri-{len(cagrilar)}"), "", False

    monkeypatch.setattr(kos_mod, "_tur_calistir", sahte_tur)
    monkeypatch.setattr(kos_mod, "_uyu", lambda sn: uykular.append(sn))
    monkeypatch.setattr(kos_mod.time, "time", lambda: 1000.0)
    monkeypatch.setattr(kos_mod, "skill_kopyala", lambda *a, **kw: None)

    yollar = kos_mod.kos(
        ajan="claude",
        skill="sahte_skill",
        senaryo_yolu=senaryo_yolu,
        tekrar=1,
        etiket="test_limit_acik",
        skill_kaynak=str(skill_dir),
        sonuclar_koku=tmp_path / "sonuclar",
        limit_bekle=True,
    )
    # 1. tur (429) + 1. tur yeniden deneme + 2. tur + 3. tur = 4 cagri
    assert len(cagrilar) == 4
    assert uykular == [720.0]

    # Ilk cagri --continue icermez, ilk istemle gider
    assert "--continue" not in cagrilar[0]
    assert cagrilar[0][cagrilar[0].index("-p") + 1] == "Birinci tur istemi"

    # Yeniden deneme --continue ve DEVAM_ISTEMI ile gider
    assert "--continue" in cagrilar[1]
    assert cagrilar[1][cagrilar[1].index("-p") + 1] == kos_mod.DEVAM_ISTEMI

    # Kalan 2. ve 3. turlar kendi istemleriyle ve --continue ile surer
    assert "--continue" in cagrilar[2]
    assert cagrilar[2][cagrilar[2].index("-p") + 1] == "Ikinci tur istemi"
    assert "--continue" in cagrilar[3]
    assert cagrilar[3][cagrilar[3].index("-p") + 1] == "Ucuncu tur istemi"

    cap = capsys.readouterr()
    assert "(YARIM:" not in cap.out

    olcum = json.loads(yollar[0].read_text(encoding="utf-8"))
    assert olcum["tamamlandi"] is True
    assert olcum["kesinti"] is None


def test_kos_limit_bekle_sinirlar_ve_azami_deneme(tmp_path: Path, monkeypatch):
    senaryo_yolu, skill_dir = _sahte_senaryo_ve_skill(tmp_path)
    monkeypatch.setattr(kos_mod.time, "time", lambda: 1000.0)
    monkeypatch.setattr(kos_mod, "skill_kopyala", lambda *a, **kw: None)

    # 1) Bekleme suresi 6 saati asiyorsa beklemeden cik
    uyku_uzun: list[float] = []
    cagri_uzun: list[list[str]] = []
    monkeypatch.setattr(kos_mod, "_uyu", lambda sn: uyku_uzun.append(sn))
    monkeypatch.setattr(
        kos_mod,
        "_tur_calistir",
        lambda komut, *a, **kw: (cagri_uzun.append(list(komut)) or (0, _limit_ciktisi(1000 + 7 * 3600), "", False)),
    )
    y1 = kos_mod.kos(
        ajan="claude", skill="sahte_skill", senaryo_yolu=senaryo_yolu,
        tekrar=1, etiket="sinir_uzun", skill_kaynak=str(skill_dir),
        sonuclar_koku=tmp_path / "sonuclar", limit_bekle=True,
    )
    assert len(cagri_uzun) == 1
    assert uyku_uzun == []
    assert json.loads(y1[0].read_text(encoding="utf-8"))["tamamlandi"] is False

    # 2) sifirlanma (resetsAt) bilinmiyorsa beklemeden cik
    uyku_yok: list[float] = []
    cagri_yok: list[list[str]] = []
    monkeypatch.setattr(kos_mod, "_uyu", lambda sn: uyku_yok.append(sn))
    monkeypatch.setattr(
        kos_mod,
        "_tur_calistir",
        lambda komut, *a, **kw: (cagri_yok.append(list(komut)) or (0, _limit_ciktisi(None), "", False)),
    )
    y2 = kos_mod.kos(
        ajan="claude", skill="sahte_skill", senaryo_yolu=senaryo_yolu,
        tekrar=1, etiket="sinir_sifirlanma_yok", skill_kaynak=str(skill_dir),
        sonuclar_koku=tmp_path / "sonuclar", limit_bekle=True,
    )
    assert len(cagri_yok) == 1
    assert uyku_yok == []
    dokum_y2 = [
        json.loads(s)
        for s in (y2[0].parent / "dokum.jsonl").read_text(encoding="utf-8").splitlines()
        if s.strip()
    ]
    assert {"kos_olay": "limit", "tur": 1, "sifirlanma": None} in dokum_y2

    # 3) Tur basina en fazla LIMIT_AZAMI_DENEME (2) yeniden deneme
    uyku_max: list[float] = []
    cagri_max: list[list[str]] = []
    monkeypatch.setattr(kos_mod, "_uyu", lambda sn: uyku_max.append(sn))
    monkeypatch.setattr(
        kos_mod,
        "_tur_calistir",
        lambda komut, *a, **kw: (cagri_max.append(list(komut)) or (0, _limit_ciktisi(1100), "", False)),
    )
    y3 = kos_mod.kos(
        ajan="claude", skill="sahte_skill", senaryo_yolu=senaryo_yolu,
        tekrar=1, etiket="sinir_deneme", skill_kaynak=str(skill_dir),
        sonuclar_koku=tmp_path / "sonuclar", limit_bekle=True,
    )
    assert len(uyku_max) == kos_mod.LIMIT_AZAMI_DENEME
    assert uyku_max == [220.0, 220.0]
    assert len(cagri_max) == 1 + kos_mod.LIMIT_AZAMI_DENEME
    o3 = json.loads(y3[0].read_text(encoding="utf-8"))
    assert o3["tamamlandi"] is False
    assert o3["kesinti"] == "limit"


def test_kos_limit_bekle_asistan_ciktisiz_orijinal_istemi_tekrarlar(tmp_path: Path, monkeypatch):
    senaryo_yolu, skill_dir = _sahte_senaryo_ve_skill(tmp_path)
    cagrilar: list[list[str]] = []
    uykular: list[float] = []

    def sahte_tur(komut, calisma_klasoru, stdin_metni=None, zaman_asimi_sn=0.0):
        cagrilar.append(list(komut))
        # 1. cagri (tur 1): asistan ciktisi yok (yalniz hatali rate_limit assistant cercevesi) -> 429
        if len(cagrilar) == 1:
            return 0, _limit_ciktisi(1600, asistan_ciktisi=False, hatali_asistan=True), "", False
        # 2. cagri (tur 1 yeniden deneme): basarili
        if len(cagrilar) == 2:
            return 0, _basarili_cikti("tur1-tamam"), "", False
        # 3. cagri (tur 2): asistan ciktisi olmadan anlik 429
        if len(cagrilar) == 3:
            return 0, _limit_ciktisi(1700, asistan_ciktisi=False), "", False
        # 4. cagri (tur 2 yeniden deneme) ve 5. cagri (tur 3): basarili
        return 0, _basarili_cikti(f"cagri-{len(cagrilar)}"), "", False

    monkeypatch.setattr(kos_mod, "_tur_calistir", sahte_tur)
    monkeypatch.setattr(kos_mod, "_uyu", lambda sn: uykular.append(sn))
    monkeypatch.setattr(kos_mod.time, "time", lambda: 1000.0)
    monkeypatch.setattr(kos_mod, "skill_kopyala", lambda *a, **kw: None)

    yollar = kos_mod.kos(
        ajan="claude",
        skill="sahte_skill",
        senaryo_yolu=senaryo_yolu,
        tekrar=1,
        etiket="test_limit_ciktisiz",
        skill_kaynak=str(skill_dir),
        sonuclar_koku=tmp_path / "sonuclar",
        limit_bekle=True,
    )
    assert len(cagrilar) == 5
    assert uykular == [720.0, 820.0]

    # Tur 1'de oturum ve asistan ciktisi yok: yeniden deneme --continue OLMADAN ve ORIJINAL istemle gider
    assert "--continue" not in cagrilar[0]
    assert cagrilar[0][cagrilar[0].index("-p") + 1] == "Birinci tur istemi"
    assert "--continue" not in cagrilar[1]
    assert cagrilar[1][cagrilar[1].index("-p") + 1] == "Birinci tur istemi"

    # Tur 2'de onceki tur oturumu var ama bu turda asistan ciktisi yok: --continue ile ORIJINAL tur 2 istemi gider
    assert "--continue" in cagrilar[2]
    assert cagrilar[2][cagrilar[2].index("-p") + 1] == "Ikinci tur istemi"
    assert "--continue" in cagrilar[3]
    assert cagrilar[3][cagrilar[3].index("-p") + 1] == "Ikinci tur istemi"

    # Tur 3 normal devam eder
    assert "--continue" in cagrilar[4]
    assert cagrilar[4][cagrilar[4].index("-p") + 1] == "Ucuncu tur istemi"

    olcum = json.loads(yollar[0].read_text(encoding="utf-8"))
    assert olcum["tamamlandi"] is True
    assert olcum["kesinti"] is None


def test_olc_uc_haneli_ve_alt_kodlu_dokumanlari_tanir(tmp_path: Path):
    for ad in ("YS-İG-TL-201 CNC Talimati.docx", "YS-TL-01-01 Giris.docx"):
        doc = Document()
        doc.add_heading("1. Amaç ve Kapsam", level=1)
        doc.add_paragraph("Güvenli çalışma kuralları.")
        doc.save(str(tmp_path / ad))

    o = olc(tmp_path)
    assert o["kodlar"] == ["YS-TL-01-01", "YS-İG-TL-201"]
    assert o["bloker"] == 0


def test_olc_profil_varsa_taramaya_gecirir(tmp_path: Path):
    kapsam_metni = "KuzeyBulut benzersiz onaylı kapsam sınırı (Ataşehir)."

    def _profil_kur(hedef_proje: Path) -> None:
        yol = Path(hafiza.profil_olustur(str(hedef_proje), "KuzeyBulut A.Ş.", ["iso-27001"]))
        p = hafiza.profil_oku(yol)
        p["kapsam"]["metin"] = kapsam_metni
        p["roller"] = [{"unvan": "Özel Uyum Direktörü", "sorumluluk": "Uyum"}]
        hafiza.profil_yaz(yol, p)

    # 1) Dogrudan <kok>/00_HAFIZA/proje_profili.json varsa Bloker 16 ve Uyari 17 olculur
    kok1 = tmp_path / "proje1"
    _profil_kur(kok1)
    ek1 = kok1 / "YS-BG-EK-01 El Kitabi.docx"
    d_eksik = Document()
    d_eksik.add_heading("1. Kapsam", level=1)
    d_eksik.add_paragraph("Genel metin; profil kapsamı ve rol terimi yok.")
    d_eksik.save(str(ek1))

    o_eksik = olc(kok1)
    assert o_eksik["bloker"] >= 1
    assert o_eksik["uyari"] >= 1

    d_tam = Document()
    d_tam.add_heading("1. Kapsam", level=1)
    d_tam.add_paragraph(f"{kapsam_metni} Sorumlu: Özel Uyum Direktörü.")
    d_tam.save(str(ek1))

    o_tam = olc(kok1)
    assert o_tam["bloker"] == 0
    assert o_tam["uyari"] == 0

    # 2) Tekil alt klasordeki <kok>/cikti/00_HAFIZA/proje_profili.json da otomatik bulunur
    kok2 = tmp_path / "proje2"
    _profil_kur(kok2 / "cikti")
    assert olc_mod._profil_bul(kok2) == kok2 / "cikti" / "00_HAFIZA" / "proje_profili.json"
    d_eksik.save(str(kok2 / "cikti" / "YS-BG-EK-01 El Kitabi.docx"))
    assert olc(kok2)["bloker"] >= 1


# ----------------------------------------------------------------- token olcumu (4.3)
def _agy_adim(kimlik: str, girdi: int, cikti: int, okuma: int, durum: str = "DONE") -> str:
    return json.dumps({"event": "step_update", "conversation_id": kimlik, "step_update": {
        "step_type": "agent_response", "state": durum,
        "usage": {"input_tokens": girdi, "output_tokens": cikti, "cache_read_tokens": okuma}}})


def _agy_sonuc(kimlik: str, girdi: int, cikti: int, okuma: int) -> str:
    return json.dumps({"event": "result", "result": {"conversation_id": kimlik, "status": "SUCCESS", "usage": {
        "input_tokens": girdi, "output_tokens": cikti, "cache_read_tokens": okuma}}})


def test_token_agy_oturum_toplami_iki_kez_sayilmaz():
    # result.usage oturum boyunca birikir: ikinci turun degeri birinciyi de icerir
    satirlar = [_agy_adim("c1", 100, 10, 0), _agy_sonuc("c1", 100, 10, 0),
                _agy_adim("c1", 40, 5, 90), _agy_sonuc("c1", 140, 15, 90)]
    assert olc_mod.token_topla(satirlar) == {
        "girdi": 140, "cikti": 15, "onbellek_yazma": 0, "onbellek_okuma": 90, "cagri": 2}


def test_token_agy_sonucsuz_kesilen_kosum_adimlardan_sayilir():
    satirlar = [_agy_adim("c1", 100, 10, 0), _agy_adim("c1", 7, 0, 0, "ACTIVE"), _agy_adim("c1", 40, 5, 90)]
    assert olc_mod.token_topla(satirlar)["cikti"] == 15
    assert olc_mod.token_topla(satirlar)["cagri"] == 2


def test_token_claude_turlari_toplanir_cagri_tekil():
    def tur(kimlikler, cikti):
        return [json.dumps({"type": "assistant", "message": {"id": k, "usage": {"output_tokens": 1}}})
                for k in kimlikler] + [json.dumps({"type": "result", "usage": {
                    "input_tokens": 3, "output_tokens": cikti, "cache_creation_input_tokens": 50,
                    "cache_read_input_tokens": 200}})]
    satirlar = tur(["m1", "m1", "m2"], 30) + tur(["m3"], 12)
    assert olc_mod.token_topla(satirlar) == {
        "girdi": 6, "cikti": 42, "onbellek_yazma": 100, "onbellek_okuma": 400, "cagri": 3}


def test_token_kullanim_yoksa_none(tmp_path: Path):
    assert olc_mod.token_topla(['{"event":"init"}', "bozuk"]) is None
    assert olc(tmp_path)["token"] is None


def test_karsilastir_token_ortalama_ve_aralik():
    def o(cikti, tamam=True):
        return {"tamamlandi": tamam, "token": {"girdi": 1, "cikti": cikti, "onbellek_yazma": 0,
                                               "onbellek_okuma": 0, "cagri": 4}}
    ozet = karsilastir([o(100), o(200), o(5, tamam=False), {"tamamlandi": True}])
    assert ozet["token"]["cikti"] == {"ortalama": 150, "en_az": 100, "en_cok": 200}
    assert ozet["token"]["kosum"] == 2                 # yarim ve olculemeyen kosum ortalamaya girmez
    assert karsilastir([{}])["token"] is None


def test_kos_agy_dar_izin():
    komut, _ = kos_mod.komut_olustur(ajan="agy", istem="x")
    assert komut[komut.index("--mode") + 1] == "accept-edits"
    [izin] = json.loads(komut[komut.index("--settings") + 1])["permissions"]["allow"]
    assert izin == f"command(regex:{kos_mod.AGY_KOMUT_DESENI})"
    izinli = lambda k: re.fullmatch(kos_mod.AGY_KOMUT_DESENI, k) is not None  # noqa: E731
    for evet in ("py scripts/kapi.py K3 --kaynak x", "python -V", 'py -c "import a; print(1 | 2)"',
                 "cd cikti; py x.py 2>&1 | Select-Object -First 5", 'Get-ChildItem "a b" -Recurse', "py x.py && ls"):
        assert izinli(evet), evet
    for hayir in ("rm -rf x", "git push", "curl http://x", "py x.py; rm -rf y", "py x.py && git push",
                  "echo a | iex", 'echo "$(whoami)"', "echo `whoami`", "echo a > C:/x.txt", "py x.py\nrm y", "pyfoo x"):
        assert not izinli(hayir), hayir


def test_kos_hazirlik_klasoru_calisma_klasorune_kopyalanir(tmp_path: Path):
    (tmp_path / "hazir" / "00_HAFIZA").mkdir(parents=True)
    (tmp_path / "hazir" / "00_HAFIZA" / "a.json").write_text("{}", encoding="utf-8")
    calisma = tmp_path / "is"
    calisma.mkdir()
    kos_mod.hazirlik_kopyala({"hazirlik": "hazir"}, tmp_path / "S.json", calisma)
    assert (calisma / "00_HAFIZA" / "a.json").is_file()
    kos_mod.hazirlik_kopyala({}, tmp_path / "S.json", calisma)      # alan yoksa islem yok
    try:
        kos_mod.hazirlik_kopyala({"hazirlik": "yok"}, tmp_path / "S.json", calisma)
    except FileNotFoundError as exc:
        assert "yok" in str(exc)
    else:
        raise AssertionError("olmayan hazırlık klasörü kabul edildi")


def test_dis_skill_okumasi_bulunur():
    ic = json.dumps({"p": r"C:\Temp\is\.agents\skills\iso-9001-dokuman-seti\SKILL.md"})
    dis = json.dumps({"p": r"C:\Users\X\.agents\skills\iso-9001-dokuman-seti\SKILL.md"})
    assert kos_mod.dis_skill_okumalari([ic], r"C:\Temp\is") == []
    assert len(kos_mod.dis_skill_okumalari([ic, dis, dis], r"C:\Temp\is")) == 1
    listeleme = json.dumps({"output": "Command output:\r\n\r\n> .agents\\skills\\iso-9001-dokuman-seti\r\n"})
    assert kos_mod.dis_skill_okumalari([listeleme], r"C:\Temp\is") == []     # goreli yol, calisma klasorunde


def test_p6_hazir_projesi_k1_ve_k2_gecer():
    import kapi
    kok = KOK / "evals" / "senaryolar" / "P6_hazirlik"
    profil = hafiza.profil_oku(kok / "00_HAFIZA" / "proje_profili.json")
    assert kapi.kapi_k1(profil, kok) == [] and kapi.kapi_k2(profil, kok) == []


def test_agy_izin_reddiyle_biten_tur_yarim_sayilir():
    def satirlar(cevap):
        return [json.dumps({"event": "result", "result": {"status": "SUCCESS", "response": cevap,
                                                          "denied_actions": [{"action": "command"}]}}),
                json.dumps({"kos_olay": "ajan_durumu", "ajan_durumu": {"status": "SUCCESS"}})]
    d = dokum_durumu_satirlar(satirlar(""))
    assert (d["tamamlandi"], d["kesinti"], d["izin_reddi"]) == (False, "izin", ["agy: command"])
    assert dokum_durumu_satirlar(satirlar("Bitti."))["tamamlandi"] is True


def test_agy_ret_sonrasi_ayni_oturumda_surer(tmp_path: Path, monkeypatch):
    istemler: list[str] = []

    def sahte(komut, calisma, stdin_metni=None, zaman_asimi_sn=0):
        istemler.append(json.loads(stdin_metni)["message"]["content"])
        assert ("--conversation" in komut) is (len(istemler) > 1)
        sonuc = {"conversation_id": "c1", "status": "SUCCESS", "response": "" if len(istemler) == 1 else "Bitti."}
        if len(istemler) == 1:
            sonuc["denied_actions"] = [{"action": "command"}]
        return 0, json.dumps({"event": "result", "result": sonuc}), "", False

    monkeypatch.setattr(kos_mod, "_tur_calistir", sahte)
    [yol] = kos_mod.kos("agy", "iso-9001-dokuman-seti", KOK / "evals" / "senaryolar" / "P6.json", 1, "t",
                        sonuclar_koku=tmp_path)
    assert istemler[0].startswith(kos_mod.AGY_ORTAM_NOTU) and istemler[1:] == [kos_mod.IZIN_DEVAM_ISTEMI]
    assert json.loads(yol.read_text(encoding="utf-8"))["tamamlandi"] is True
