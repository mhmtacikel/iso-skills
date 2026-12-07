#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dogrula.py — iso-* skill'lerini yayinlamadan once dogrular, istenirse paketler.

    python _ortak/dogrula.py                          # yalniz dogrula
    python _ortak/dogrula.py --paketle                # dogrula + dist/<skill>.zip uret

Kontroller (Agent Skills spesifikasyonu + Anthropic en iyi uygulamalari):
  - frontmatter yalniz name/description/license/compatibility/metadata/allowed-tools
  - name = klasor adi, kucuk harf-rakam-tire, <=64
  - description 1..1024 karakter, XML etiketi yok
  - SKILL.md govdesi <= 500 satir
  - 100 satiri asan references dosyalarinda "## İçindekiler"
  - SKILL.md'de atif verilen references/scripts/assets dosyalari mevcut
  - SKILL.md'de ajan-ozgu arac adlari (AskUserQuestion, device_, Agent(, mcp__)
    yalniz "Çalışma ortamı" bolumu icinde gecebilir; references/*.md dosyalarinda
    (calisma-ortami.md haric) hic gecemez
  - iso-*-dokuman-seti SKILL.md'lerinde kapi.py K1..K4 dordu de gecmeli
  - Python betikleri derleniyor; ortak motor ve referans kopyalari senkron
"""
from __future__ import annotations

import glob
import os
import py_compile
import re
import subprocess
import sys
import zipfile

import yaml

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IZINLI = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
AJAN_ARACLARI = ("AskUserQuestion", "device_", "Agent(", "mcp__")
KAPILAR = ("K1", "K2", "K3", "K4")
DOKUMAN_SETI_RE = re.compile(r"^iso-.+-dokuman-seti$")


def _utf8_cikti() -> None:
    for akim in (sys.stdout, sys.stderr):
        if hasattr(akim, "reconfigure"):
            try:
                akim.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def _tr_lower(metin: str) -> str:
    return metin.replace("I", "ı").replace("İ", "i").lower()


def _ajan_araci_kontrolleri(ad: str, icerik: str) -> list[str]:
    """SKILL.md'de ajan-ozgu arac adlarinin 'Çalışma ortamı' disinda gecmesini denetler."""
    satirlar = icerik.splitlines()
    fm_bitis = -1
    if satirlar and satirlar[0].strip() == "---":
        for idx in range(1, len(satirlar)):
            if satirlar[idx].strip() == "---":
                fm_bitis = idx
                break

    ortam_seviyesi: int | None = None
    kod_blogu: tuple[str, int] | None = None
    bulunan: dict[str, list[int]] = {}

    for idx, satir in enumerate(satirlar):
        satir_no = idx + 1
        if idx > fm_bitis:
            m_cit = re.match(r"^\s{0,3}(`{3,}|~{3,})(.*)$", satir)
            if m_cit:
                isaret, kalan = m_cit.group(1), m_cit.group(2)
                if kod_blogu is None:
                    if not (isaret[0] == "`" and "`" in kalan):
                        kod_blogu = (isaret[0], len(isaret))
                elif (
                    isaret[0] == kod_blogu[0]
                    and len(isaret) >= kod_blogu[1]
                    and not kalan.strip()
                ):
                    kod_blogu = None
            elif kod_blogu is None:
                m_baslik = re.match(r"^\s{0,3}(#{1,6})\s+(.*?)\s*$", satir)
                if m_baslik:
                    seviye = len(m_baslik.group(1))
                    baslik_metni = m_baslik.group(2).rstrip("#").strip()
                    if ortam_seviyesi is not None and seviye <= ortam_seviyesi:
                        ortam_seviyesi = None
                    if seviye in (2, 3) and _tr_lower(baslik_metni) == "çalışma ortamı":
                        ortam_seviyesi = seviye

        if ortam_seviyesi is None:
            for arac in AJAN_ARACLARI:
                if arac in satir:
                    bulunan.setdefault(arac, []).append(satir_no)

    hatalar = []
    for arac, no_listesi in bulunan.items():
        satir_bilgisi = ", ".join(str(n) for n in no_listesi)
        hatalar.append(
            f"{ad}: ajan-ozgu arac adi 'Çalışma ortamı' bolumu disinda geciyor: "
            f"{arac} (satir {satir_bilgisi})"
        )
    return hatalar


def _kapi_kontrolleri(ad: str, govde: str) -> list[str]:
    """iso-*-dokuman-seti SKILL.md govdesinde kapi.py K1..K4 dordunu de arar."""
    if not DOKUMAN_SETI_RE.fullmatch(ad):
        return []
    eksik = [k for k in KAPILAR if not re.search(rf"\bkapi\.py\s+{k}\b", govde)]
    if not eksik:
        return []
    eksik_metin = ", ".join(f"kapi.py {k}" for k in eksik)
    return [f"{ad}: SKILL.md icinde eksik kapi referansi: {eksik_metin}"]


def dogrula(d: str) -> list[str]:
    hatalar = []
    ad = os.path.basename(d)
    with open(os.path.join(d, "SKILL.md"), encoding="utf-8") as f:
        s = f.read()
    m_fm = re.match(r"^---\n(.*?\n)?---(?:\n|$)(.*)$", s, flags=re.DOTALL)
    if not m_fm:
        if not s.startswith("---\n"):
            return [f"{ad}: frontmatter ilk satirda degil"]
        return [f"{ad}: frontmatter kapatilmamis"]
    fm_txt, govde = m_fm.group(1) or "", m_fm.group(2)
    try:
        fm = yaml.safe_load(fm_txt)
    except yaml.YAMLError as e:
        ozet = str(e).splitlines()[0][:80]
        return [f"{ad}: frontmatter YAML hatasi: {ozet}"]
    if not isinstance(fm, dict):
        return [f"{ad}: frontmatter gecerli YAML nesnesi degil"]
    fazla = set(fm) - IZINLI
    if fazla:
        hatalar.append(f"{ad}: izinsiz alan {fazla}")
    if fm.get("name") != ad or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", ad) or len(ad) > 64:
        hatalar.append(f"{ad}: name gecersiz ({fm.get('name')})")
    desc = fm.get("description", "")
    if not (1 <= len(desc) <= 1024) or re.search(r"<[a-zA-Z/]", desc):
        hatalar.append(f"{ad}: description {len(desc)} karakter / XML")
    if len(govde.strip("\n").split("\n")) > 500:
        hatalar.append(f"{ad}: SKILL.md govdesi 500 satiri asiyor")
    for ref in sorted(set(re.findall(r"`((?:references|scripts|assets)/[\w\-./]+)`", s))):
        if "<" in ref or not os.path.exists(os.path.join(d, ref)):
            hatalar.append(f"{ad}: atif verilen dosya yok: {ref}")
    hatalar += _ajan_araci_kontrolleri(ad, s)
    hatalar += _kapi_kontrolleri(ad, govde)
    for r in glob.glob(os.path.join(d, "references", "*.md")):
        with open(r, encoding="utf-8") as rf:
            t = rf.read()
        if os.path.basename(r) != "calisma-ortami.md":
            for arac in AJAN_ARACLARI:
                if arac in t:
                    hatalar.append(
                        f"{ad}: ajan-ozgu arac adi references/{os.path.basename(r)} "
                        f"icinde geciyor (yalniz calisma-ortami.md'de olabilir): {arac}"
                    )
        if len(t.split("\n")) > 100 and "## İçindekiler" not in t:
            hatalar.append(f"{ad}: icindekiler yok: {os.path.basename(r)}")
    for py in glob.glob(os.path.join(d, "scripts", "*.py")):
        try:
            py_compile.compile(py, doraise=True)
        except py_compile.PyCompileError as e:
            hatalar.append(f"{ad}: derlenmiyor {os.path.basename(py)}: {e.msg[:80]}")
    return hatalar


def paketle(d: str) -> str:
    os.makedirs(os.path.join(KOK, "dist"), exist_ok=True)
    hedef = os.path.join(KOK, "dist", os.path.basename(d) + ".zip")
    with zipfile.ZipFile(hedef, "w", zipfile.ZIP_DEFLATED) as z:
        for kok, dizinler, dosyalar in os.walk(d):
            dizinler[:] = [x for x in dizinler if x not in ("__pycache__", ".git")]
            for f in dosyalar:
                if f.endswith(".pyc"):
                    continue
                yol = os.path.join(kok, f)
                z.write(yol, os.path.relpath(yol, os.path.dirname(d)).replace(os.sep, "/"))
    return hedef


def main(argv: list[str] | None = None) -> int:
    _utf8_cikti()
    args = sys.argv[1:] if argv is None else list(argv)
    gecerli_bayraklar = {"--paketle"}
    bilinmeyen = [a for a in args if a not in gecerli_bayraklar]
    if bilinmeyen:
        print(f"HATA: bilinmeyen arguman: {' '.join(bilinmeyen)}", file=sys.stderr)
        return 1
    paketle_istenmis = "--paketle" in args

    skilller = sorted(x for x in glob.glob(os.path.join(KOK, "skills", "iso-*")) if os.path.isdir(x))
    hatalar = []
    for d in skilller:
        hatalar += dogrula(d)
    env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
    r = subprocess.run(
        [sys.executable, os.path.join(KOK, "_ortak", "senkron.py"), "--kontrol"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
    )
    if r.returncode:
        detay = (r.stdout + r.stderr).strip()
        hatalar.append("ortak motor senkron degil:\n" + detay)
    for h in hatalar:
        print(f"HATA: {h}")
    print(f"{len(skilller)} skill, {len(hatalar)} hata")
    if hatalar:
        return 1
    if paketle_istenmis:
        for d in skilller:
            print("paket:", os.path.relpath(paketle(d), KOK))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
