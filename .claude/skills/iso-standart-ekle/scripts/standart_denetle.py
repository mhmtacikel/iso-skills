"""Yeni standart paketini ve skill klasörünü denetler.

python standart_denetle.py <kod> [--depo <kök>] [--metin <standardın düz metni>]
Çıkış: 0 temiz (yalnız UYARI olabilir), 1 kullanım hatası, 2 HATA var.
Benzerlik bulgusu yalnız bizim dosyamızın satırını ve sözcük sayısını yazar; ortak ifade ve metnin yolu basılmaz.
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

METIN_ALANLARI = ("sema_surum", "kod", "ad", "kisaltma", "sistem", "sistem_adi", "tetkik_programi")
DOLU_ALANLAR = ("maddeler", "sorular", "risk", "el_kitabi", "surdurme", "tetkik_sorulari", "dil")
BOS_OLABILIR = ("ortak_sorular", "egitim_birlesir", "taslak_ekleri", "eski_surumler")
MADDE_ALANLARI = ("no", "ad", "ad_en", "dokuman", "kanit", "kanit_en")
ANA_MADDELER = {str(n) for n in range(4, 11)}
REHBERLER = ("denetim-oz-kontrol.md", "dokuman-listesi.md", "gorusme-rehberi.md", "icerik-rehberi.md",
             "madde-4-10.md", "mevzuat-kesisimi.md", "risk-sorulari.md")
UZANTILAR = {".md", ".json", ".py", ".txt"}
OZGUNLUK_SINIRI = 0.40
_HARF = "A-Za-zÇĞİÖŞÜçğıöşü"
_KOD_RE = re.compile(r"YS(?:-[A-ZÇĞİÖŞÜ]{2,5})?-[A-Z]{2}-\d{2,3}")
_AYRAC = "¦"                # sayılmayan başlığın yerine konur; sözcük dizisini böler


def _paket_yolu(depo: Path, kod: str) -> Path:
    return depo / "_ortak" / "scripts" / "standartlar" / f"{kod}.json"


def _skill_yolu(depo: Path, kod: str) -> Path:
    return depo / "skills" / f"{kod}-dokuman-seti"


def _json(yol: Path, tur: type):
    """(veri, hata)"""
    if not yol.is_file():
        return None, "dosya yok"
    try:
        veri = json.loads(yol.read_text(encoding="utf-8-sig"))
    except ValueError as e:
        return None, f"okunamadı ({e.__class__.__name__})"
    return (veri, "") if isinstance(veri, tur) else (None, "beklenen yapıda değil")


def _surumler(paket: dict | None) -> dict[str, list[dict]]:
    maddeler = (paket or {}).get("maddeler")
    surumler = maddeler.get("surumler") if isinstance(maddeler, dict) else None
    if not isinstance(surumler, dict):
        return {}
    return {s: [m for m in liste if isinstance(m, dict)] for s, liste in surumler.items() if isinstance(liste, list)}


def _ozgun_dosyalar(depo: Path, kod: str) -> list[Path]:
    """Skill'in ortak motordan gelmeyen metin dosyaları ve paket."""
    ortak = {p.name for p in (depo / "_ortak").rglob("*") if p.is_file()}
    dosyalar = [p for p in sorted(_skill_yolu(depo, kod).rglob("*"))
                if p.is_file() and p.suffix in UZANTILAR and p.name not in ortak and "__pycache__" not in p.parts]
    paket = _paket_yolu(depo, kod)
    return dosyalar + ([paket] if paket.is_file() else [])


def paket_denetle(depo: Path, kod: str) -> list[str]:
    yol = _paket_yolu(depo, kod)
    on = f"paket: {yol.relative_to(depo).as_posix()}:1:"
    paket, hata = _json(yol, dict)
    if hata:
        return [f"HATA: {on} {hata}"]
    bulgular = [f"HATA: {on} alan yok: {a}" for a in (*METIN_ALANLARI, *DOLU_ALANLAR, *BOS_OLABILIR) if a not in paket]
    bulgular += [f"HATA: {on} alan boş: {a}" for a in (*METIN_ALANLARI, *DOLU_ALANLAR) if a in paket and not paket[a]]
    if paket.get("kod") not in (None, kod):
        bulgular.append(f"HATA: {on} kod dosya adıyla uyuşmuyor: {paket['kod']}")
    if not isinstance(paket.get("maddeler", {}), dict):
        return [*bulgular, f"HATA: {on} maddeler nesne (dict) olmalı"]
    surumler = _surumler(paket)
    varsayilan = (paket.get("maddeler") or {}).get("varsayilan")
    if varsayilan not in surumler:
        bulgular.append(f"HATA: {on} varsayılan sürümün madde listesi yok: {varsayilan}")
    for surum, maddeler in surumler.items():
        for m in maddeler:
            bulgular += [f"HATA: {on} {surum} madde {m.get('no', '?')}: {a} boş" for a in MADDE_ALANLARI if not m.get(a)]
        sayim = Counter(str(m.get("no")) for m in maddeler)
        bulgular += [f"HATA: {on} {surum}: madde numarası yineleniyor: {no}" for no, n in sayim.items() if n > 1]
        eksik = ANA_MADDELER - {no.split(".")[0] for no in sayim}
        if eksik:
            bulgular.append(f"HATA: {on} {surum}: ana madde yok: {', '.join(sorted(eksik, key=int))}")
    return bulgular


def motor_denetle(depo: Path, kod: str) -> list[str]:
    """Paketi motorun kendi yükleyicisiyle okur; iç alanların biçimini tek yer denetler."""
    if not _paket_yolu(depo, kod).is_file():
        return []
    sonuc = subprocess.run(
        [sys.executable, "-c", "import sys, standart_paketi\ntry:\n    standart_paketi.paketler()\n"
                               "except ValueError as e:\n    print(e)\n    sys.exit(2)"],
        cwd=depo / "_ortak" / "scripts", capture_output=True, text=True, encoding="utf-8", errors="replace",
        env={**os.environ, "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1"})
    if sonuc.returncode == 0:
        return []
    neden = (sonuc.stdout.strip() if sonuc.returncode == 2 else sonuc.stderr.strip()).splitlines()
    return [f"HATA: motor: {_paket_yolu(depo, kod).relative_to(depo).as_posix()}:1: {neden[-1] if neden else 'yüklenemedi'}"]


def skill_denetle(depo: Path, kod: str) -> list[str]:
    skill = _skill_yolu(depo, kod)
    beklenen = ["SKILL.md", "assets/ceviri_en.json", "assets/surec_kutuphanesi.json",
                f"scripts/kayitlar_{kod.split('-')[1]}.py", *(f"references/{r}" for r in REHBERLER)]
    kok = skill.relative_to(depo).as_posix()
    bulgular = [f"HATA: skill: {kok}/{b}:1: dosya yok" for b in beklenen if not (skill / b).is_file()]
    paket, _ = _json(_paket_yolu(depo, kod), dict)
    surumler = _surumler(paket)
    liste = skill / "references" / "dokuman-listesi.md"
    if liste.is_file():
        yazili = set(_KOD_RE.findall(liste.read_text(encoding="utf-8")))
        istenen = {k for ms in surumler.values() for m in ms for k in _KOD_RE.findall(str(m.get("dokuman")))}
        bulgular += [f"HATA: skill: {kok}/references/dokuman-listesi.md:1: maddede geçen belge listede yok: {k}"
                     for k in sorted(istenen - yazili)]
    surec_yolu = skill / "assets" / "surec_kutuphanesi.json"
    if not surec_yolu.is_file():
        return bulgular
    on = f"skill: {kok}/assets/surec_kutuphanesi.json:1:"
    veri, hata = _json(surec_yolu, dict)
    if hata:
        return [*bulgular, f"HATA: {on} {hata}"]
    if veri.get("std") != kod:
        bulgular.append(f"HATA: {on} std {kod} olmalı")
    if veri.get("surum") not in surumler:
        return [*bulgular, f"HATA: {on} sürüm pakette yok: {veri.get('surum')}"]
    nolar = {m.get("no") for m in surumler[veri["surum"]]}
    surecler = [s for s in veri.get("surecler") or [] if isinstance(s, dict)]
    surecte = {no for s in surecler for no in s.get("maddeler") or []}
    anilan = surecte | {no for s in surecler for k in s.get("kpi") or [] for no in k.get("madde") or []}
    bulgular += [f"HATA: {on} pakette olmayan madde: {no}" for no in sorted(anilan - nolar)]
    bulgular += [f"UYARI: {on} hiçbir süreçte geçmeyen madde: {no}" for no in sorted(nolar - surecte)]
    return bulgular


def _yerlesik(depo: Path, ad: str) -> dict[str, str]:
    """hafiza.py içindeki sözlük; modül çalıştırılmadan okunur."""
    agac = ast.parse((depo / "_ortak" / "scripts" / "hafiza.py").read_text(encoding="utf-8"))
    for dugum in agac.body:
        hedefler = dugum.targets if isinstance(dugum, ast.Assign) else [getattr(dugum, "target", None)]
        if any(isinstance(h, ast.Name) and h.id == ad for h in hedefler) and isinstance(dugum.value, ast.Dict):
            return {k.value: v.value for k, v in zip(dugum.value.keys, dugum.value.values)
                    if isinstance(k, ast.Constant) and isinstance(v, ast.Constant)}
    raise ValueError(f"hafiza.py: {ad} sözlüğü bulunamadı")


def tasma_denetle(depo: Path, kod: str) -> list[str]:
    standartlar, sistemler = _yerlesik(depo, "STANDART_KISALTMA"), _yerlesik(depo, "KISALTMA_SISTEMI")
    for yol in sorted(_paket_yolu(depo, kod).parent.glob("*.json")):
        diger, _ = _json(yol, dict)
        if diger and diger.get("kisaltma"):
            standartlar[diger["kisaltma"]], sistemler[diger["kisaltma"]] = yol.stem, str(diger.get("sistem"))
    yabanci = {k: s for k, s in standartlar.items() if s != kod}
    desenler = []
    if yabanci:
        nolar = sorted({s.split("-")[1] for s in yabanci.values()} - {kod.split("-")[1]}, key=len, reverse=True)
        adlar = sorted({sistemler[k] for k in yabanci if k in sistemler}, key=len, reverse=True)
        desenler = [rf"YS-(?:{'|'.join(yabanci)})-", rf"(?<!\d)(?:{'|'.join(nolar)})(?!\d)",
                    rf"(?<![{_HARF}])(?:{'|'.join(adlar)})(?![{_HARF}])"]
    desen = re.compile("|".join(d for d in desenler if "(?:)" not in d) or r"(?!)")

    izin_yolu = depo / ".claude" / "skills" / "iso-standart-ekle" / "izinler" / f"{kod}.json"
    izinler, bulgular = [], []
    if izin_yolu.is_file():
        on = f"HATA: taşma: {izin_yolu.relative_to(depo).as_posix()}:1:"
        veri, hata = _json(izin_yolu, list)
        if hata:
            return [f"{on} {hata}"]
        for i, izin in enumerate(veri, 1):
            if isinstance(izin, dict) and all(str(izin.get(a) or "").strip() for a in ("dosya", "ifade", "neden")):
                izinler.append((izin["dosya"], izin["ifade"]))
            else:
                bulgular.append(f"{on} {i}. izinde dosya, ifade ve neden dolu olmalı")
    for yol in _ozgun_dosyalar(depo, kod):
        ad = yol.relative_to(depo).as_posix()
        for n, satir in enumerate(yol.read_text(encoding="utf-8").splitlines(), 1):
            bulgular += [f"HATA: taşma: {ad}:{n}: başka standardın izi: {ifade}"
                         for ifade in sorted(set(desen.findall(satir)))
                         if (ad, ifade) not in izinler and ("*", ifade) not in izinler]
    return bulgular


def _sozcukler(metin: str) -> list[str]:
    metin = metin.translate(str.maketrans("İIı", "iii")).lower()
    return re.findall(rf"[^\W\d_]+|{_AYRAC}", metin)


def _tirele(metin: str) -> str:
    """Satır sonunda tireyle bölünmüş sözcüğü birleştirir; satır sayısı korunur."""
    return re.sub(r"([^\W\d_])-[ \t]*\r?\n[ \t]*([^\W\d_]+)", r"\1\2\n", metin)


def _diziler(sozcukler: list[str], n: int) -> set[tuple[str, ...]]:
    return {tuple(sozcukler[i:i + n]) for i in range(len(sozcukler) - n + 1)}


def benzerlik_denetle(depo: Path, kod: str, metin: str, esik: int = 8) -> list[str]:
    # Tireli bölünme iki türlü okunur: "be-/lirle" tek sözcük, "energy-/using" iki sözcük
    kaynak = _diziler(_sozcukler(metin), esik) | _diziler(_sozcukler(_tirele(metin)), esik)
    paket, _ = _json(_paket_yolu(depo, kod), dict)
    basliklar = {m[a] for ms in _surumler(paket).values() for m in ms for a in ("ad", "ad_en") if m.get(a)}
    bulgular = []
    for yol in _ozgun_dosyalar(depo, kod):
        ham = yol.read_text(encoding="utf-8")
        for b in sorted(basliklar, key=len, reverse=True) if yol == _paket_yolu(depo, kod) else ():
            ham = ham.replace(f'"{b}"', _AYRAC)
        sozcukler, satirlar = [], []
        for n, satir in enumerate(_tirele(ham).split("\n"), 1):
            yeni = _sozcukler(satir)
            sozcukler += yeni
            satirlar += [n] * len(yeni)
        bas = None
        for i in range(len(sozcukler) - esik + 2):
            ortak = tuple(sozcukler[i:i + esik]) in kaynak
            if ortak and bas is None:
                bas = i
            elif not ortak and bas is not None:
                bulgular.append(f"HATA: benzerlik: {yol.relative_to(depo).as_posix()}:{satirlar[bas]}: "
                                f"standart metniyle art arda {i - bas + esik - 1} ortak sözcük")
                bas = None
    return bulgular


def _cumleler(metin: str) -> list[str]:
    parcalar = (_sozcukler(p) for p in re.split(r"[.!?|\n]+", metin))
    return [" ".join(p) for p in parcalar if len(p) >= 6]


def ozgunluk_denetle(depo: Path, kod: str) -> list[str]:
    skill, bulgular = _skill_yolu(depo, kod), []
    for yol in _ozgun_dosyalar(depo, kod):
        cumleler = _cumleler(yol.read_text(encoding="utf-8")) if yol.parent == skill / "references" else []
        if not cumleler:
            continue
        oranlar = []
        for diger in sorted((depo / "skills").glob(f"*/references/{yol.name}")):
            if diger != yol:
                onlar = set(_cumleler(diger.read_text(encoding="utf-8")))
                oranlar.append((sum(c in onlar for c in cumleler) / len(cumleler), diger.parents[1].name))
        if oranlar and max(oranlar)[0] > OZGUNLUK_SINIRI:
            oran, ad = max(oranlar)
            bulgular.append(f"UYARI: özgünlük: {yol.relative_to(depo).as_posix()}:1: "
                            f"cümlelerin %{round(oran * 100)}'i {ad} ile aynı")
    return bulgular


def main(argv: list[str] | None = None) -> int:
    for akim in (sys.stdout, sys.stderr):
        akim.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("kod")
    p.add_argument("--depo", type=Path, default=Path(__file__).resolve().parents[4])
    p.add_argument("--metin", type=Path)
    try:
        a = p.parse_args(argv)
    except SystemExit as e:
        return 1 if e.code else 0
    if not re.fullmatch(r"iso-\d+(?:-\d+)?", a.kod) or not (a.depo / "_ortak" / "scripts" / "hafiza.py").is_file():
        print("HATA: kod 'iso-50001' biçiminde, --depo bu deponun kökü olmalı", file=sys.stderr)
        return 1
    metin = None
    if a.metin:
        try:
            metin = a.metin.read_text(encoding="utf-8", errors="replace")
        except OSError:
            metin = ""
        if len(_sozcukler(metin)) < 100:                 # taranmış PDF'in boş çıktısı "temiz" sayılmasın
            print("HATA: standart metni okunamadı veya neredeyse boş", file=sys.stderr)
            return 1
    a.depo = a.depo.resolve()
    bulgular = [b for f in (paket_denetle, motor_denetle, skill_denetle, tasma_denetle) for b in f(a.depo, a.kod)]
    bulgular += ozgunluk_denetle(a.depo, a.kod)
    if metin is None:
        bulgular.append("UYARI: benzerlik: standart metni verilmedi, denetlenmedi")
    else:
        bulgular += benzerlik_denetle(a.depo, a.kod, metin)
    print("\n".join(bulgular) or "bulgu yok")
    return 2 if any(b.startswith("HATA") for b in bulgular) else 0


if __name__ == "__main__":
    sys.exit(main())
