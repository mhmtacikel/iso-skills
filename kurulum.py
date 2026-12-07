#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
kurulum.py — skills/iso-* klasorlerini yerel ajan dizinlerine kurar ve
sapma/elle degisiklik kontrolu yapar.

Kullanim:
    python kurulum.py                          # claude ve agents hedeflerine kur
    python kurulum.py --hedef claude           # yalniz ~/.claude/skills
    python kurulum.py --hedef claude,agents    # her iki hedef (varsayilan)
    python kurulum.py --kontrol                # eksik/sapmis skill'leri denetle (cikis 1)
    python kurulum.py --zorla                  # elle degistirilmis skill'lerin uzerine yaz

Ortam degiskenleri:
    KURULUM_EV   Verilirse '~' bu dizine cozulur (testler ve yalitim icin).

Cikis kodlari:
    0  Basarili / sapma yok
    1  Kullanim hatasi veya --kontrol modunda eksik/sapma tespit edildi
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent
HEDEFLER = {
    "claude": "~/.claude/skills",
    "agents": "~/.agents/skills",
}
DAMGA_DOSYASI = ".iso-skills-surum"
HARIC_DIZINLER = {"__pycache__", ".git"}
HARIC_UZANTILAR = {".pyc", ".pyo"}


def _utf8_cikti() -> None:
    for akim in (sys.stdout, sys.stderr):
        if hasattr(akim, "reconfigure"):
            try:
                akim.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def ev_dizini() -> Path:
    """KURULUM_EV tanimliysa onu, degilse kullanicinin ev dizinini doner."""
    ev = os.environ.get("KURULUM_EV")
    if ev:
        return Path(ev)
    return Path.home()


def yolu_coz(sablon: str) -> Path:
    """Basindaki '~' ifadesini ev_dizini() ile cozer."""
    if sablon == "~":
        return ev_dizini()
    if sablon.startswith("~/") or sablon.startswith("~\\"):
        return ev_dizini() / sablon[2:]
    return Path(sablon)


def hedef_yolu(hedef_adi: str) -> Path:
    return yolu_coz(HEDEFLER[hedef_adi])


def surum_oku(kok: Path = KOK) -> str:
    """plugin.json icindeki surum bilgisini okur; okunamazsa 'bilinmiyor' doner."""
    plugin_json = kok / ".claude-plugin" / "plugin.json"
    try:
        veri = json.loads(plugin_json.read_text(encoding="utf-8"))
        surum = veri.get("version")
        return str(surum) if surum else "bilinmiyor"
    except Exception:
        return "bilinmiyor"


def git_ozeti(kok: Path = KOK) -> str:
    """git rev-parse --short HEAD ciktisini doner; hata olursa 'bilinmiyor'."""
    try:
        r = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=str(kok),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=5,
        )
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip()
    except Exception:
        pass
    return "bilinmiyor"


def dosya_ozeti(yol: Path) -> str:
    """Dosyanin CRLF->LF normalize edilmis iceriginin SHA-256 ozetini doner."""
    veri = yol.read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(veri).hexdigest()


def klasor_ozetleri(klasor: Path, damga_haric: bool = True) -> dict[str, str]:
    """Klasordeki tum dosyalar icin {goreli_posix_yol: sha256} sozlugu uretir."""
    ozetler: dict[str, str] = {}
    if not klasor.is_dir():
        return ozetler
    for kok_d, dizinler, dosyalar in os.walk(klasor):
        dizinler[:] = sorted(d for d in dizinler if d not in HARIC_DIZINLER)
        for ad in sorted(dosyalar):
            if damga_haric and ad == DAMGA_DOSYASI:
                continue
            if Path(ad).suffix.lower() in HARIC_UZANTILAR:
                continue
            tam = Path(kok_d) / ad
            goreli = tam.relative_to(klasor).as_posix()
            ozetler[goreli] = dosya_ozeti(tam)
    return dict(sorted(ozetler.items()))


def _kopya_haric(_dizin: str, adlar: list[str]) -> set[str]:
    haric: set[str] = set()
    for ad in adlar:
        if ad in HARIC_DIZINLER or ad == DAMGA_DOSYASI:
            haric.add(ad)
        elif Path(ad).suffix.lower() in HARIC_UZANTILAR:
            haric.add(ad)
    return haric


def elle_degisen_dosyalar(hedef_skill: Path) -> list[str]:
    """Son kurulum damgasina gore hedefte degisen/eklenen/silinen dosyalari doner.

    Damga dosyasi yoksa (henuz damgalanmamis eski kopya) bos liste doner.
    Damga bozuksa guvenlik geregi [DAMGA_DOSYASI] doner.
    """
    damga_yol = hedef_skill / DAMGA_DOSYASI
    if not hedef_skill.is_dir() or not damga_yol.is_file():
        return []
    try:
        damga = json.loads(damga_yol.read_text(encoding="utf-8"))
        kayitli = damga.get("dosya_ozetleri")
        if not isinstance(damga, dict) or not isinstance(kayitli, dict):
            return [DAMGA_DOSYASI]
    except Exception:
        return [DAMGA_DOSYASI]

    mevcut = klasor_ozetleri(hedef_skill, damga_haric=True)
    degisen = [
        k for k in sorted(set(mevcut) | set(kayitli))
        if mevcut.get(k) != kayitli.get(k)
    ]
    return degisen


_BAGLANTI_REPARSE_ETIKETLERI = frozenset({
    getattr(stat, "IO_REPARSE_TAG_SYMLINK", 0xA000000C),
    getattr(stat, "IO_REPARSE_TAG_MOUNT_POINT", 0xA0000003),
})


def _baglanti_mi(yol: Path) -> bool:
    """Hedefin sembolik baglanti veya Windows junction (kirik dahil) olup olmadigini doner."""
    if yol.is_symlink():
        return True
    is_junc = getattr(yol, "is_junction", None)
    if callable(is_junc):
        try:
            if is_junc():
                return True
        except OSError:
            pass
    try:
        st = os.lstat(yol)
        if getattr(st, "st_reparse_tag", 0) in _BAGLANTI_REPARSE_ETIKETLERI:
            return True
    except OSError:
        pass
    return False


def _baglanti_kaldir(yol: Path) -> None:
    """Sembolik baglanti veya junction'i hedef icerigine dokunmadan kaldirir."""
    try:
        os.rmdir(yol)
    except OSError:
        yol.unlink()


def _skill_kopyala(kaynak_skill: Path, hedef_skill: Path, surum: str, git_kisa: str) -> None:
    hedef_skill.parent.mkdir(parents=True, exist_ok=True)
    gecici = hedef_skill.parent / f".tmp-{hedef_skill.name}-{os.getpid()}"
    yedek = hedef_skill.parent / f".bak-{hedef_skill.name}-{os.getpid()}"
    if gecici.exists():
        shutil.rmtree(gecici)
    if yedek.exists():
        shutil.rmtree(yedek)

    yedeklendi = False
    try:
        shutil.copytree(kaynak_skill, gecici, ignore=_kopya_haric)
        ozetler = klasor_ozetleri(gecici, damga_haric=True)
        damga = {
            "surum": surum,
            "git": git_kisa,
            "dosya_ozetleri": ozetler,
        }
        (gecici / DAMGA_DOSYASI).write_text(
            json.dumps(damga, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        if _baglanti_mi(hedef_skill):
            _baglanti_kaldir(hedef_skill)
        elif hedef_skill.is_file():
            hedef_skill.unlink()
        elif hedef_skill.is_dir():
            os.rename(hedef_skill, yedek)
            yedeklendi = True
        os.rename(gecici, hedef_skill)
    except Exception:
        if gecici.exists():
            shutil.rmtree(gecici, ignore_errors=True)
        if yedeklendi and yedek.exists() and not hedef_skill.exists():
            try:
                os.rename(yedek, hedef_skill)
            except OSError:
                pass
        raise
    else:
        if yedeklendi and yedek.exists():
            shutil.rmtree(yedek, ignore_errors=True)


def cift_yukleme_uyarisi() -> str | None:
    """~/.claude/plugins/installed_plugins.json icinde iso-skills varken
    ~/.claude/skills/iso-* dizinleri de varsa uyari metni doner."""
    eklentiler = yolu_coz("~/.claude/plugins/installed_plugins.json")
    claude_skills = yolu_coz("~/.claude/skills")
    if not eklentiler.is_file() or not claude_skills.is_dir():
        return None
    try:
        icerik = eklentiler.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return None
    if "iso-skills" in icerik and any(p.is_dir() for p in claude_skills.glob("iso-*")):
        return (
            "UYARI: çift yükleme — ~/.claude/plugins/installed_plugins.json "
            "içinde 'iso-skills' kayıtlı ve ~/.claude/skills/iso-* dizinleri de mevcut."
        )
    return None


def kaynak_skilller(kok: Path = KOK) -> list[Path]:
    return sorted(p for p in (kok / "skills").glob("iso-*") if p.is_dir())


def kur(hedef_adlari: list[str], zorla: bool = False, kok: Path = KOK) -> int:
    skilller = kaynak_skilller(kok)
    if not skilller:
        print(f"HATA: {kok / 'skills'} altinda iso-* skill bulunamadi.", file=sys.stderr)
        return 1

    surum = surum_oku(kok)
    git_kisa = git_ozeti(kok)
    kurulan = 0
    atlanan = 0

    for hedef_ad in hedef_adlari:
        hedef_kok = hedef_yolu(hedef_ad)
        for kaynak_skill in skilller:
            hedef_skill = hedef_kok / kaynak_skill.name
            if not zorla:
                degisen = elle_degisen_dosyalar(hedef_skill)
                if degisen:
                    atlanan += 1
                    print(
                        f"ATLANDI (elle degistirilmis): {hedef_ad}/{kaynak_skill.name} "
                        f"({', '.join(degisen)}) — uzerine yazmak icin --zorla"
                    )
                    continue
            _skill_kopyala(kaynak_skill, hedef_skill, surum, git_kisa)
            kurulan += 1
            print(f"kuruldu: {hedef_ad}/{kaynak_skill.name} -> {hedef_skill}")

    uyari = cift_yukleme_uyarisi()
    if uyari:
        print(uyari)

    print(f"Kurulum tamamlandi: {kurulan} kuruldu, {atlanan} atlandi.")
    return 0


def kontrol_et(hedef_adlari: list[str], kok: Path = KOK) -> int:
    skilller = kaynak_skilller(kok)
    if not skilller:
        print(f"HATA: {kok / 'skills'} altinda iso-* skill bulunamadi.", file=sys.stderr)
        return 1

    kaynak_haritasi = {s.name: klasor_ozetleri(s, damga_haric=True) for s in skilller}
    sorun = 0

    for hedef_ad in hedef_adlari:
        hedef_kok = hedef_yolu(hedef_ad)
        for kaynak_skill in skilller:
            hedef_skill = hedef_kok / kaynak_skill.name
            if not hedef_skill.is_dir():
                sorun += 1
                print(f"EKSIK: {hedef_ad}/{kaynak_skill.name}")
                continue
            hedef_ozet = klasor_ozetleri(hedef_skill, damga_haric=True)
            kaynak_ozet = kaynak_haritasi[kaynak_skill.name]
            farklar = [
                k for k in sorted(set(hedef_ozet) | set(kaynak_ozet))
                if hedef_ozet.get(k) != kaynak_ozet.get(k)
            ]
            if farklar:
                sorun += 1
                print(f"SAPMA: {hedef_ad}/{kaynak_skill.name} ({', '.join(farklar)})")
            elif not (hedef_skill / DAMGA_DOSYASI).is_file():
                sorun += 1
                print(f"DAMGA EKSIK: {hedef_ad}/{kaynak_skill.name}")
            else:
                damga_fark = elle_degisen_dosyalar(hedef_skill)
                if damga_fark:
                    sorun += 1
                    print(
                        f"DAMGA UYUMSUZ: {hedef_ad}/{kaynak_skill.name} "
                        f"({', '.join(damga_fark)})"
                    )

    uyari = cift_yukleme_uyarisi()
    if uyari:
        print(uyari)

    print(f"Kontrol: {len(hedef_adlari)} hedef, {len(skilller)} skill; sorun: {sorun}")
    return 1 if sorun else 0


class _ArgumanAyristirici(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        print(f"HATA: {message}", file=sys.stderr)
        raise SystemExit(1)


def _hedefleri_coz(hedef_metni: str) -> list[str]:
    ham = [x.strip() for x in hedef_metni.split(",") if x.strip()]
    if not ham:
        raise ValueError("en az bir hedef belirtilmeli (gecerli: claude, agents)")
    secilen: list[str] = []
    for ad in ham:
        if ad not in HEDEFLER:
            gecerli = ", ".join(HEDEFLER)
            raise ValueError(f"gecersiz hedef: {ad} (gecerli: {gecerli})")
        if ad not in secilen:
            secilen.append(ad)
    return secilen


def main(argv: list[str] | None = None) -> int:
    _utf8_cikti()
    ap = _ArgumanAyristirici(
        prog="kurulum.py",
        description="iso-* skill'lerini yerel ajan dizinlerine kurar veya dogrular.",
    )
    ap.add_argument(
        "--hedef",
        default=",".join(HEDEFLER.keys()),
        help="Virgulle ayrilmis hedefler: claude,agents (varsayilan: ikisi de)",
    )
    ap.add_argument(
        "--kontrol",
        action="store_true",
        help="Kopyalama yapmadan eksik/sapmis skill'leri denetler (sorun varsa cikis 1)",
    )
    ap.add_argument(
        "--zorla",
        action="store_true",
        help="Elle degistirilmis skill'lerin de uzerine yazar",
    )
    args = ap.parse_args(argv)

    try:
        hedef_adlari = _hedefleri_coz(args.hedef)
    except ValueError as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 1

    try:
        if args.kontrol:
            return kontrol_et(hedef_adlari, kok=KOK)
        return kur(hedef_adlari, zorla=args.zorla, kok=KOK)
    except OSError as exc:
        print(f"HATA: dosya sistemi hatasi: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
