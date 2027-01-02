#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""kurulum.py, _ortak/dogrula.py (yeni kontroller) ve _ortak/senkron.py testleri."""
from __future__ import annotations

import importlib.util
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

import kurulum
from conftest import KOK

KURULUM_PY = KOK / "kurulum.py"


def _modul_yukle(ad: str, yol: Path):
    spec = importlib.util.spec_from_file_location(ad, str(yol))
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _kurulum_cli(ev: Path, *arglar: str) -> subprocess.CompletedProcess[str]:
    env = {
        **os.environ,
        "KURULUM_EV": str(ev),
        "PYTHONUTF8": "1",
        "PYTHONIOENCODING": "utf-8",
    }
    return subprocess.run(
        [sys.executable, str(KURULUM_PY), *arglar],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
    )


def test_kurulum_kopyalar_ve_damgalar(tmp_path: Path) -> None:
    r = _kurulum_cli(tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr

    kaynaklar = kurulum.kaynak_skilller(KOK)
    assert len(kaynaklar) >= 1
    beklenen_surum = json.loads(
        (KOK / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
    )["version"]

    assert not (tmp_path / ".copilot").exists()

    for alt in (".claude/skills", ".agents/skills"):
        hedef_kok = tmp_path / alt
        assert hedef_kok.is_dir()
        for kaynak in kaynaklar:
            hedef_skill = hedef_kok / kaynak.name
            assert hedef_skill.is_dir()
            damga_yol = hedef_skill / kurulum.DAMGA_DOSYASI
            assert damga_yol.is_file()
            damga = json.loads(damga_yol.read_text(encoding="utf-8"))
            assert damga["surum"] == beklenen_surum
            assert isinstance(damga["git"], str) and len(damga["git"]) > 0
            ozetler = damga["dosya_ozetleri"]
            assert "SKILL.md" in ozetler
            assert kurulum.DAMGA_DOSYASI not in ozetler
            assert not any("__pycache__" in k or k.endswith(".pyc") for k in ozetler)
            assert ozetler == kurulum.klasor_ozetleri(hedef_skill, damga_haric=True)

    kontrol = _kurulum_cli(tmp_path, "--kontrol")
    assert kontrol.returncode == 0, kontrol.stdout + kontrol.stderr


def test_kontrol_sapma_bulur(tmp_path: Path) -> None:
    assert _kurulum_cli(tmp_path).returncode == 0

    kaynaklar = kurulum.kaynak_skilller(KOK)
    assert len(kaynaklar) >= 2
    s_sapma = kaynaklar[0].name
    s_eksik = kaynaklar[1].name

    hedef_md = tmp_path / ".claude" / "skills" / s_sapma / "SKILL.md"
    hedef_md.write_text(
        hedef_md.read_text(encoding="utf-8") + "\n# sapma testi\n",
        encoding="utf-8",
    )
    shutil.rmtree(tmp_path / ".agents" / "skills" / s_eksik)

    kontrol = _kurulum_cli(tmp_path, "--kontrol")
    assert kontrol.returncode == 1
    assert f"SAPMA: claude/{s_sapma}" in kontrol.stdout
    assert f"EKSIK: agents/{s_eksik}" in kontrol.stdout


def test_elle_degisen_dosya_zorlasiz_atlanir(tmp_path: Path) -> None:
    assert _kurulum_cli(tmp_path, "--hedef", "claude").returncode == 0

    s0 = kurulum.kaynak_skilller(KOK)[0].name
    hedef_md = tmp_path / ".claude" / "skills" / s0 / "SKILL.md"
    ozel_isaret = "# ELLE_DUZENLENDI_KORUNMALI"
    hedef_md.write_text(
        hedef_md.read_text(encoding="utf-8") + f"\n{ozel_isaret}\n",
        encoding="utf-8",
    )

    zorlasiz = _kurulum_cli(tmp_path, "--hedef", "claude")
    assert zorlasiz.returncode == 0
    assert "ATLANDI" in zorlasiz.stdout
    assert s0 in zorlasiz.stdout
    assert ozel_isaret in hedef_md.read_text(encoding="utf-8")

    zorla = _kurulum_cli(tmp_path, "--hedef", "claude", "--zorla")
    assert zorla.returncode == 0, zorla.stdout + zorla.stderr
    assert ozel_isaret not in hedef_md.read_text(encoding="utf-8")

    kontrol = _kurulum_cli(tmp_path, "--hedef", "claude", "--kontrol")
    assert kontrol.returncode == 0, kontrol.stdout + kontrol.stderr


def test_crlf_farki_sapma_degil(tmp_path: Path) -> None:
    assert _kurulum_cli(tmp_path, "--hedef", "claude").returncode == 0

    s0 = kurulum.kaynak_skilller(KOK)[0].name
    hedef_md = tmp_path / ".claude" / "skills" / s0 / "SKILL.md"
    ham = hedef_md.read_bytes()
    if b"\r\n" in ham:
        yeni = ham.replace(b"\r\n", b"\n")
    else:
        yeni = ham.replace(b"\n", b"\r\n")
    assert yeni != ham
    hedef_md.write_bytes(yeni)

    kontrol = _kurulum_cli(tmp_path, "--hedef", "claude", "--kontrol")
    assert kontrol.returncode == 0, kontrol.stdout + kontrol.stderr

    yeniden = _kurulum_cli(tmp_path, "--hedef", "claude")
    assert yeniden.returncode == 0, yeniden.stdout + yeniden.stderr
    assert "ATLANDI" not in yeniden.stdout


def test_turkce_yol(tmp_path: Path) -> None:
    ev = tmp_path / "Kullanıcı Ünü" / "Özel İsim"
    ev.mkdir(parents=True)

    r = _kurulum_cli(ev)
    assert r.returncode == 0, r.stdout + r.stderr

    s0 = kurulum.kaynak_skilller(KOK)[0].name
    assert (ev / ".claude" / "skills" / s0 / kurulum.DAMGA_DOSYASI).is_file()
    assert (ev / ".agents" / "skills" / s0 / kurulum.DAMGA_DOSYASI).is_file()

    kontrol = _kurulum_cli(ev, "--kontrol")
    assert kontrol.returncode == 0, kontrol.stdout + kontrol.stderr


def test_cift_yukleme_uyarisi(tmp_path: Path) -> None:
    assert _kurulum_cli(tmp_path, "--hedef", "claude").returncode == 0

    plugins_json = tmp_path / ".claude" / "plugins" / "installed_plugins.json"
    plugins_json.parent.mkdir(parents=True, exist_ok=True)
    plugins_json.write_text(
        json.dumps({"plugins": {"iso-skills@local": []}}),
        encoding="utf-8",
    )

    kontrol = _kurulum_cli(tmp_path, "--hedef", "claude", "--kontrol")
    assert kontrol.returncode == 0, kontrol.stdout + kontrol.stderr
    assert "çift yükleme" in kontrol.stdout


def test_hedef_secimi_ve_gecersiz_hedef(tmp_path: Path) -> None:
    r = _kurulum_cli(tmp_path, "--hedef", "agents")
    assert r.returncode == 0, r.stdout + r.stderr
    assert (tmp_path / ".agents" / "skills").is_dir()
    assert not (tmp_path / ".claude" / "skills").exists()

    hatali = _kurulum_cli(tmp_path, "--hedef", "copilot")
    assert hatali.returncode == 1
    assert "HATA:" in hatali.stderr
    assert "Traceback" not in hatali.stderr


def test_pycache_kopyalanmaz(tmp_path: Path, monkeypatch) -> None:
    depo = tmp_path / "depo"
    skill = depo / "skills" / "iso-deneme-dokuman-seti"
    (skill / "scripts" / "__pycache__").mkdir(parents=True)
    (skill / "SKILL.md").write_text("# Deneme\n", encoding="utf-8")
    (skill / "scripts" / "ornek.py").write_text("x = 1\n", encoding="utf-8")
    (skill / "scripts" / "__pycache__" / "ornek.cpython-312.pyc").write_bytes(b"pyc")
    (skill / "scripts" / "artik.pyc").write_bytes(b"pyc")

    ev = tmp_path / "ev"
    monkeypatch.setenv("KURULUM_EV", str(ev))

    assert kurulum.kur(["claude"], kok=depo) == 0
    hedef = ev / ".claude" / "skills" / "iso-deneme-dokuman-seti"
    assert not (hedef / "scripts" / "__pycache__").exists()
    assert not (hedef / "scripts" / "artik.pyc").exists()
    damga = json.loads((hedef / kurulum.DAMGA_DOSYASI).read_text(encoding="utf-8"))
    assert sorted(damga["dosya_ozetleri"]) == ["SKILL.md", "scripts/ornek.py"]
    assert kurulum.kontrol_et(["claude"], kok=depo) == 0


def _minimal_skill_olustur(kok: Path, ad: str, govde: str) -> Path:
    skill = kok / ad
    skill.mkdir(parents=True, exist_ok=True)
    icerik = (
        f"---\n"
        f"name: {ad}\n"
        f'description: "Deneme aciklamasi."\n'
        f"---\n\n"
        f"{govde}\n"
    )
    (skill / "SKILL.md").write_text(icerik, encoding="utf-8")
    return skill


def test_dogrula_ajan_araci_kontrolleri(tmp_path: Path) -> None:
    dogrula = _modul_yukle("dogrula_test", KOK / "_ortak" / "dogrula.py")

    gecerli_govde = """# Deneme Skill

## Çalışma ortamı

| İş | Araç |
|---|---|
| Soru | AskUserQuestion |
| Cihaz | device_info |
| Alt ajan | Agent(rol) |

### Alt başlık hala bölüm içinde

```bash
# Bu yorum yeni başlık sayılmamalı
```

Burada `AskUserQuestion` hala izinli.

## Çalışma akışı

- `kapi.py K1`
- `kapi.py K2`
- `kapi.py K3`
- `kapi.py K4`
"""
    d_ok = _minimal_skill_olustur(tmp_path, "iso-deneme-dokuman-seti", gecerli_govde)
    assert dogrula.dogrula(str(d_ok)) == []

    hatali_govde = gecerli_govde + "\nBurada `AskUserQuestion`, `device_read`, `Agent(` ve `mcp__cowork__present_files` disarida.\n"
    (d_ok / "SKILL.md").write_text(
        "---\nname: iso-deneme-dokuman-seti\ndescription: \"Deneme.\"\n---\n\n" + hatali_govde,
        encoding="utf-8",
    )
    hatalar = dogrula.dogrula(str(d_ok))
    birlesik = "\n".join(hatalar)
    assert "AskUserQuestion" in birlesik
    assert "device_" in birlesik
    assert "Agent(" in birlesik
    assert "mcp__" in birlesik

    # references/*.md: calisma-ortami.md disinda arac adi yasak
    (d_ok / "references").mkdir()
    (d_ok / "references" / "calisma-ortami.md").write_text("`mcp__x` serbest.\n", encoding="utf-8")
    (d_ok / "references" / "baska.md").write_text("`mcp__x` yasak.\n", encoding="utf-8")
    ref_hatalar = [h for h in dogrula.dogrula(str(d_ok)) if "references/" in h]
    assert len(ref_hatalar) == 1 and "baska.md" in ref_hatalar[0]
    (d_ok / "references" / "baska.md").unlink()
    (d_ok / "references" / "calisma-ortami.md").unlink()
    (d_ok / "references").rmdir()

    # ### seviyesindeki Çalışma ortamı bir sonraki ### veya ## ile kapanmali
    uc_seviye = """# Deneme

### Çalışma ortamı
`AskUserQuestion` burada serbest.

### Sonraki başlık
`AskUserQuestion` burada yasak.

kapi.py K1 kapi.py K2 kapi.py K3 kapi.py K4
"""
    d_h3 = _minimal_skill_olustur(tmp_path, "iso-h3-dokuman-seti", uc_seviye)
    h3_hatalar = dogrula.dogrula(str(d_h3))
    assert any("AskUserQuestion" in h for h in h3_hatalar)

    # Alt dize eslesmesi olmamali: "Çalışma ortamı gözetimi" muafiyet acmaz
    alan_basligi = """# Deneme

### Çalışma ortamı gözetimi
`AskUserQuestion` burada yasak olmali.

kapi.py K1 kapi.py K2 kapi.py K3 kapi.py K4
"""
    d_alan = _minimal_skill_olustur(tmp_path, "iso-alan-dokuman-seti", alan_basligi)
    assert any("AskUserQuestion" in h for h in dogrula.dogrula(str(d_alan)))

    # Kapanmamis frontmatter ve bozuk YAML traceback firlatmadan hata listesi donmeli
    d_acik = tmp_path / "iso-acik-dokuman-seti"
    d_acik.mkdir()
    (d_acik / "SKILL.md").write_text("---\nname: iso-acik-dokuman-seti\n", encoding="utf-8")
    assert any("kapatilmamis" in h for h in dogrula.dogrula(str(d_acik)))

    d_yaml = tmp_path / "iso-yaml-dokuman-seti"
    d_yaml.mkdir()
    (d_yaml / "SKILL.md").write_text("---\nname: [bozuk\n---\n# Govde\n", encoding="utf-8")
    assert any("YAML hatasi" in h for h in dogrula.dogrula(str(d_yaml)))


def test_dogrula_kapi_kontrolleri(tmp_path: Path) -> None:
    dogrula = _modul_yukle("dogrula_test_kapi", KOK / "_ortak" / "dogrula.py")

    d_eksik = _minimal_skill_olustur(
        tmp_path,
        "iso-kapi-dokuman-seti",
        "# Deneme\n\n`kapi.py K1` `kapi.py K2` `kapi.py K4`\n",
    )
    hatalar = dogrula.dogrula(str(d_eksik))
    assert any("kapi.py K3" in h for h in hatalar)

    d_entegre = _minimal_skill_olustur(
        tmp_path,
        "iso-entegre-yonetim-sistemi",
        "# Entegre\n\nBurada kapi referansi zorunlu degil.\n",
    )
    assert dogrula.dogrula(str(d_entegre)) == []


def test_senkron_betikler_ve_ortak_referanslar(tmp_path: Path) -> None:
    senkron = _modul_yukle("senkron_test", KOK / "_ortak" / "senkron.py")

    for gerekli in (
        "ys_docx.py",
        "ys_sablon.py",
        "ys_xlsx.py",
        "sablon_analiz.py",
        "tutarlilik_tarama.py",
        "belge_dogrula.py",
        "render.py",
        "hafiza.py",
        "kapi.py",
        "denetim_paketi.py",
        "iskeletler.json",
        "proje_profili.ornek.json",
    ):
        assert gerekli in senkron.ORTAK

    ortak_scripts = tmp_path / "_ortak" / "scripts"
    ortak_scripts.mkdir(parents=True)
    for ad in senkron.ORTAK:
        (ortak_scripts / ad).write_text(f"# {ad}\n", encoding="utf-8")

    dok_skill = tmp_path / "skills" / "iso-9999-dokuman-seti"
    (dok_skill / "scripts").mkdir(parents=True)
    entegre_skill = tmp_path / "skills" / "iso-entegre-yonetim-sistemi"
    entegre_skill.mkdir(parents=True)
    tetkik_skill = tmp_path / "skills" / "iso-tetkik-raporu-ghostwriter"
    tetkik_skill.mkdir(parents=True)

    # _ortak/references yokken de senkron ve --kontrol sorunsuz calismali
    sapma, _ = senkron.senkronla(str(tmp_path), kontrol=True)
    assert sapma == len(senkron.ORTAK)

    sapma_kur, _ = senkron.senkronla(str(tmp_path), kontrol=False)
    assert sapma_kur == 0
    assert not (entegre_skill / "scripts").exists()
    for ad in senkron.ORTAK:
        assert (dok_skill / "scripts" / ad).is_file()

    sapma_sonra, _ = senkron.senkronla(str(tmp_path), kontrol=True)
    assert sapma_sonra == 0

    # _ortak/references/*.md eklendiginde dokuman-seti + entegre'ye kopyalanir, ghostwriter'a degil
    ortak_ref = tmp_path / "_ortak" / "references"
    ortak_ref.mkdir(parents=True)
    (ortak_ref / "ortak-kurallar.md").write_text("# Ortak\n", encoding="utf-8")

    sapma_ref, _ = senkron.senkronla(str(tmp_path), kontrol=True)
    assert sapma_ref == 2

    assert senkron.senkronla(str(tmp_path), kontrol=False)[0] == 0
    assert (dok_skill / "references" / "ortak-kurallar.md").is_file()
    assert (entegre_skill / "references" / "ortak-kurallar.md").is_file()
    assert not (tetkik_skill / "references" / "ortak-kurallar.md").exists()
    assert senkron.senkronla(str(tmp_path), kontrol=True)[0] == 0


def test_hedef_dizin_sembolik_baglanti_degistirilir(tmp_path: Path, monkeypatch) -> None:
    depo = tmp_path / "depo"
    skill = depo / "skills" / "iso-deneme-dokuman-seti"
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text("# Yeni Kopya\n", encoding="utf-8")

    harici = tmp_path / "harici_hedef"
    harici.mkdir()
    (harici / "korunan.txt").write_text("silinmemeli\n", encoding="utf-8")

    ev = tmp_path / "ev"
    hedef_kok = ev / ".claude" / "skills"
    hedef_kok.mkdir(parents=True)
    hedef_skill = hedef_kok / "iso-deneme-dokuman-seti"
    try:
        os.symlink(harici, hedef_skill, target_is_directory=True)
    except OSError as exc:
        pytest.skip(f"dizin sembolik baglantisi olusturulamiyor: {exc}")

    monkeypatch.setenv("KURULUM_EV", str(ev))
    assert kurulum.kur(["claude"], kok=depo) == 0
    assert hedef_skill.is_dir() and not hedef_skill.is_symlink()
    assert (hedef_skill / "SKILL.md").read_text(encoding="utf-8") == "# Yeni Kopya\n"
    assert (hedef_skill / kurulum.DAMGA_DOSYASI).is_file()
    assert (harici / "korunan.txt").read_text(encoding="utf-8") == "silinmemeli\n"


def test_yeniden_adlandirma_hatasinda_eski_kurulum_korunur(tmp_path: Path, monkeypatch) -> None:
    depo = tmp_path / "depo"
    skill = depo / "skills" / "iso-deneme-dokuman-seti"
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text("# V1\n", encoding="utf-8")

    ev = tmp_path / "ev"
    monkeypatch.setenv("KURULUM_EV", str(ev))
    assert kurulum.kur(["claude"], kok=depo) == 0

    hedef_skill = ev / ".claude" / "skills" / "iso-deneme-dokuman-seti"
    (skill / "SKILL.md").write_text("# V2\n", encoding="utf-8")

    # 1) Ilk os.rename (hedef -> yedek) hata verirse eski kurulum bozulmamali
    gercek_rename = os.rename
    cagri_1 = {"n": 0}

    def ilk_cagrida_hata(src, dst):
        cagri_1["n"] += 1
        if cagri_1["n"] == 1:
            raise PermissionError("ilk rename kilitli")
        return gercek_rename(src, dst)

    monkeypatch.setattr(kurulum.os, "rename", ilk_cagrida_hata)
    with pytest.raises(PermissionError):
        kurulum.kur(["claude"], kok=depo)
    assert (hedef_skill / "SKILL.md").read_text(encoding="utf-8") == "# V1\n"
    assert not list(hedef_skill.parent.glob(".tmp-*"))
    assert not list(hedef_skill.parent.glob(".bak-*"))

    # 2) Ikinci os.rename (gecici -> hedef) hata verirse yedek geri yuklenmeli
    cagri_2 = {"n": 0}

    def ikinci_cagrida_hata(src, dst):
        cagri_2["n"] += 1
        if cagri_2["n"] == 2:
            raise PermissionError("ikinci rename kilitli")
        return gercek_rename(src, dst)

    monkeypatch.setattr(kurulum.os, "rename", ikinci_cagrida_hata)
    with pytest.raises(PermissionError):
        kurulum.kur(["claude"], kok=depo)
    assert (hedef_skill / "SKILL.md").read_text(encoding="utf-8") == "# V1\n"
    assert not list(hedef_skill.parent.glob(".tmp-*"))
    assert not list(hedef_skill.parent.glob(".bak-*"))


def test_kaynak_guncellenince_zorlasiz_yukseltilir(tmp_path: Path, monkeypatch) -> None:
    depo = tmp_path / "depo"
    skill = depo / "skills" / "iso-deneme-dokuman-seti"
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text("# Surum 1\n", encoding="utf-8")

    ev = tmp_path / "ev"
    monkeypatch.setenv("KURULUM_EV", str(ev))
    assert kurulum.kur(["claude"], kok=depo) == 0

    (skill / "SKILL.md").write_text("# Surum 2\n", encoding="utf-8")
    assert kurulum.kur(["claude"], zorla=False, kok=depo) == 0
    hedef_md = ev / ".claude" / "skills" / "iso-deneme-dokuman-seti" / "SKILL.md"
    assert hedef_md.read_text(encoding="utf-8") == "# Surum 2\n"
    assert kurulum.kontrol_et(["claude"], kok=depo) == 0


def test_kontrol_bozuk_damgayi_yakalar(tmp_path: Path, monkeypatch) -> None:
    depo = tmp_path / "depo"
    skill = depo / "skills" / "iso-deneme-dokuman-seti"
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text("# Deneme\n", encoding="utf-8")

    ev = tmp_path / "ev"
    monkeypatch.setenv("KURULUM_EV", str(ev))
    assert kurulum.kur(["claude"], kok=depo) == 0

    damga = ev / ".claude" / "skills" / "iso-deneme-dokuman-seti" / kurulum.DAMGA_DOSYASI
    damga.write_text("{bozuk json", encoding="utf-8")
    assert kurulum.kontrol_et(["claude"], kok=depo) == 1


def test_dogrula_gecici_bayrak_kaldirildi(capsys) -> None:
    import inspect

    dogrula = _modul_yukle("dogrula_bayraksiz", KOK / "_ortak" / "dogrula.py")
    assert list(inspect.signature(dogrula.dogrula).parameters) == ["d"]

    rc = dogrula.main(["--skill-kontrolleri-atla"])
    assert rc == 1
    assert "bilinmeyen arguman" in capsys.readouterr().err


def test_baglanti_mi_yalniz_symlink_ve_junction_reparse_etiketlerini_sayar(
    tmp_path: Path, monkeypatch
) -> None:
    from types import SimpleNamespace

    hedef = tmp_path / "onedrive_klasor"
    hedef.mkdir()

    monkeypatch.setattr(Path, "is_symlink", lambda self: False)
    if hasattr(Path, "is_junction"):
        monkeypatch.setattr(Path, "is_junction", lambda self: False)

    for etiket, beklenen in (
        (0xA000000C, True),   # IO_REPARSE_TAG_SYMLINK
        (0xA0000003, True),   # IO_REPARSE_TAG_MOUNT_POINT (junction)
        (0x9000001A, False),  # OneDrive / Cloud Files reparse tag
        (0x80000017, False),  # WOF dosya sikistirma reparse tag
        (0, False),
    ):
        monkeypatch.setattr(kurulum.os, "lstat", lambda _p, tag=etiket: SimpleNamespace(st_reparse_tag=tag))
        assert kurulum._baglanti_mi(hedef) is beklenen, f"reparse tag {hex(etiket)} hatali siniflandirildi"


ON_ANALIZ = KOK / "skills" / "iso-on-analiz"
ADIM_1_SKILLERI = sorted([*(KOK / "skills").glob("iso-*-dokuman-seti"),
                          KOK / "skills" / "iso-entegre-yonetim-sistemi", ON_ANALIZ], key=lambda y: y.name)


def test_on_dort_skill_paketlenir() -> None:
    adlar = [p.name for p in kurulum.kaynak_skilller(KOK)]
    assert len(adlar) == 14 and "iso-on-analiz" in adlar
    dogrula = _modul_yukle("dogrula_on_analiz", KOK / "_ortak" / "dogrula.py")
    assert dogrula.dogrula(str(ON_ANALIZ)) == []


@pytest.mark.parametrize("skill", ADIM_1_SKILLERI, ids=lambda y: y.name)
def test_adim_1_on_bilgi_akisina_baglanir(skill: Path) -> None:
    metin = (skill / "SKILL.md").read_text(encoding="utf-8")
    adim = re.search(r"^### 1 — .*?(?=^### 2 — )", metin, re.M | re.S)
    assert adim, "Adım 1 yok"
    assert "on_bilgi.py" in adim.group(0) and "references/on-analiz.md" in adim.group(0)
    assert (skill / "references" / "on-analiz.md").is_file()


def test_surum_her_yerde_ayni() -> None:
    surum = json.loads((KOK / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
    assert surum == "4.7.0"
    pazar = json.loads((KOK / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    assert [p["version"] for p in pazar["plugins"]] == [surum]
    for skill in kurulum.kaynak_skilller(KOK):
        assert f'surum: "{surum}"' in (skill / "SKILL.md").read_text(encoding="utf-8"), skill.name
    for ad in ("ys_docx.py", "ys_xlsx.py"):
        assert f'MOTOR_SURUM = "{surum}"' in (KOK / "_ortak" / "scripts" / ad).read_text(encoding="utf-8"), ad


def test_on_analiz_tek_basina_calisir(tmp_path: Path) -> None:
    """Skill yalniz kuruldugunda on standardin madde verisi ve surec kutuphanesi icinde bulunur."""
    skill = tmp_path / "iso-on-analiz"
    shutil.copytree(ON_ANALIZ, skill, ignore=shutil.ignore_patterns("__pycache__"))
    kod = (
        "import json, hafiza, madde_matrisi, on_bilgi\n"
        "stdler = sorted(madde_matrisi.madde_verisi())\n"
        "profil = {'standartlar': [{'kod': s} for s in stdler]}\n"
        "print(json.dumps([stdler, [len(madde_matrisi.maddeler_yukle(s)) for s in stdler],"
        " sorted(on_bilgi.kutuphaneler(profil))]))\n"
    )
    env = {**os.environ, "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": str(skill / "scripts")}
    r = subprocess.run([sys.executable, "-c", kod], capture_output=True, text=True, encoding="utf-8",
                       cwd=tmp_path, env=env)
    assert r.returncode == 0, r.stderr
    stdler, sayilar, kutuphaneli = json.loads(r.stdout)
    assert len(stdler) == 10 and all(sayilar) and kutuphaneli == stdler


def test_yonergedeki_komutlar_vardir() -> None:
    """on-analiz.md icindeki her on_bilgi.py ve gap_analizi.py komutu betigin tanidigi bir komuttur."""
    import gap_analizi
    import on_bilgi

    metin = (KOK / "_ortak" / "references" / "on-analiz.md").read_text(encoding="utf-8")
    komutlar = [x.strip() for x in metin.splitlines() if re.match(r"\s*python scripts/\w+\.py ", x)]
    bilgi = [k for k in komutlar if "scripts/on_bilgi.py" in k]
    gap = [k for k in komutlar if "scripts/gap_analizi.py" in k]
    assert {k.split()[2] for k in bilgi} == {"arastirma", "form", "oku", "birimler", "surecler", "cevapla", "eksik", "isle"}
    assert {k.split()[2] for k in gap} == {"taslak", "dogrula", "tablo", "rapor", "plan"}
    for k in bilgi:
        on_bilgi._arg_parser().parse_args(shlex.split(k, comments=True)[2:])
    for k in gap:
        gap_analizi._arg_parser().parse_args(shlex.split(k, comments=True)[2:])


def test_senkron_on_analize_betik_referans_ve_kutuphane_verir(tmp_path: Path) -> None:
    senkron = _modul_yukle("senkron_on_analiz_test", KOK / "_ortak" / "senkron.py")
    for alt in ("scripts", "references", "taslaklar"):
        (tmp_path / "_ortak" / alt).mkdir(parents=True)
    for ad in senkron.ORTAK + senkron.SURDURME:
        (tmp_path / "_ortak" / "scripts" / ad).write_text(ad, encoding="utf-8")
    for ad in (*senkron.ON_ANALIZ_REF, "baska.md"):
        (tmp_path / "_ortak" / "references" / ad).write_text(ad, encoding="utf-8")
    (tmp_path / "_ortak" / "taslaklar" / "YS-PR-07.md").write_text("govde", encoding="utf-8")
    dok = tmp_path / "skills" / "iso-9999-dokuman-seti"
    (dok / "assets").mkdir(parents=True)
    (dok / "assets" / "surec_kutuphanesi.json").write_text('{"std": "iso-9999"}', encoding="utf-8")
    yeni = tmp_path / "skills" / "iso-on-analiz"
    yeni.mkdir()
    (tmp_path / "skills" / "iso-surdurme").mkdir()

    assert senkron.senkronla(str(tmp_path), kontrol=False)[0] == 0
    assert (yeni / "scripts" / "on_bilgi.py").is_file()
    assert not (yeni / "scripts" / "surdurme.py").exists()
    assert (tmp_path / "skills" / "iso-surdurme" / "scripts" / "surdurme.py").is_file()
    assert not (yeni / "assets" / "taslaklar").exists()
    assert sorted(p.name for p in (yeni / "references").iterdir()) == sorted(senkron.ON_ANALIZ_REF)
    kopya = yeni / "assets" / "surec_kutuphaneleri" / "iso-9999.json"
    assert kopya.read_text(encoding="utf-8") == '{"std": "iso-9999"}'
    assert senkron.senkronla(str(tmp_path), kontrol=True)[0] == 0
    kopya.write_text("elle degisti", encoding="utf-8")
    sapma, satirlar = senkron.senkronla(str(tmp_path), kontrol=True)
    assert sapma == 1 and any("iso-9999.json" in s for s in satirlar)


def test_senkron_taslaklari_kopyalar_ve_sapmayi_bulur(tmp_path):
    senkron = _modul_yukle("senkron_taslak_test", KOK / "_ortak" / "senkron.py")
    for alt in ("scripts", "taslaklar"):
        (tmp_path / "_ortak" / alt).mkdir(parents=True)
    for ad in senkron.ORTAK:
        (tmp_path / "_ortak" / "scripts" / ad).write_text(ad, encoding="utf-8")
    (tmp_path / "_ortak" / "taslaklar" / "YS-PR-07.md").write_text("govde", encoding="utf-8")
    (tmp_path / "skills" / "iso-9999-dokuman-seti" / "scripts").mkdir(parents=True)
    kopya = tmp_path / "skills" / "iso-9999-dokuman-seti" / "assets" / "taslaklar" / "YS-PR-07.md"

    assert senkron.senkronla(str(tmp_path), kontrol=False)[0] == 0
    assert kopya.read_text(encoding="utf-8") == "govde"
    kopya.write_text("elle degisti", encoding="utf-8")
    sapma, satirlar = senkron.senkronla(str(tmp_path), kontrol=True)
    assert sapma == 1 and any("YS-PR-07.md" in s for s in satirlar)
