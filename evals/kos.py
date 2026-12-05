#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
kos.py — Belirtilen ajan ve senaryo ile ISO skill kosumunu yonetir,
ham dokumu (dokum.jsonl) ve olcumu (olc.json) kaydeder.

Kullanim:
    python evals/kos.py --ajan claude --skill iso-27001-dokuman-seti \
        --senaryo evals/senaryolar/P1.json --tekrar 3 --etiket v2 \
        [--skill-kaynak <dizin>] [--model <ad>] [--kuru]
"""
from __future__ import annotations

import argparse
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Iterable

KOK = Path(__file__).resolve().parent.parent
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from evals.olc import olc

AZAMI_TAKIP_TURU = 3
SONUCLAR_KOKU = KOK / "evals" / "sonuclar"
KOPYALANMAYACAK_DIZINLER = {".claude", ".agents", ".git", "__pycache__"}

# Ajan CLI bayraklari tek bir sabit sozlukte tutulur.
# Izin atlama bayraklari (orn. --dangerously-skip-permissions) YASAKTIR.
AJAN_AYARLARI: dict[str, dict[str, Any]] = {
    "claude": {
        "komut": "claude",
        "skill_dizini": (".claude", "skills"),
        "girdi_tipi": "arg",
        "temel_bayraklar": [
            "--output-format", "stream-json",
            "--verbose",
            "--permission-mode", "acceptEdits",
            "--allowedTools", "Bash(py:*)", "Bash(python:*)",
        ],
        "devam_bayragi": ["--continue"],
        "model_bayragi": "--model",
    },
    "agy": {
        "komut": "agy",
        "skill_dizini": (".agents", "skills"),
        "girdi_tipi": "stdin_stream_json",
        "temel_bayraklar": [
            "--input-format", "stream-json",
            "--output-format", "stream-json",
        ],
        "devam_bayragi": ["--conversation"],
        "model_bayragi": "--model",
    },
}


def stream_json_girdi(istem: str) -> str:
    """agy --input-format stream-json icin tek satirlik kullanici mesaji uretir."""
    olay = {"type": "user", "message": {"role": "user", "content": istem}}
    return json.dumps(olay, ensure_ascii=False) + "\n"


def oturum_id_bul(satirlar: Iterable[str]) -> str | None:
    """agy stream-json ciktisindaki init/result olayindan oturum kimligini cikarir."""
    yedek: str | None = None
    anahtarlar = ("conversation_id", "conversationId", "session_id", "sessionId")

    for satir in satirlar:
        satir = satir.strip()
        if not satir or not satir.startswith("{"):
            continue
        try:
            veri = json.loads(satir)
        except json.JSONDecodeError:
            continue
        if not isinstance(veri, dict):
            continue

        olay_tipi = str(veri.get("type", "")).lower()
        aday_sozlukler = [veri]
        for alt in ("data", "result", "init"):
            if isinstance(veri.get(alt), dict):
                aday_sozlukler.append(veri[alt])

        bulunan: str | None = None
        for sozluk in aday_sozlukler:
            for k in anahtarlar:
                val = sozluk.get(k)
                if isinstance(val, str) and val.strip():
                    bulunan = val.strip()
                    break
            if bulunan:
                break

        if bulunan:
            if olay_tipi in ("init", "system", "result"):
                return bulunan
            if yedek is None:
                yedek = bulunan

    return yedek


def komut_olustur(
    ajan: str,
    istem: str,
    devam: bool = False,
    oturum_id: str | None = None,
    model: str | None = None,
) -> tuple[list[str], str | None]:
    """Secili ajan icin CLI komut listesini ve varsa stdin metnini olusturur."""
    if ajan not in AJAN_AYARLARI:
        raise ValueError(f"Desteklenmeyen ajan: {ajan}")

    ayar = AJAN_AYARLARI[ajan]
    komut: list[str] = [ayar["komut"]]
    stdin_metni: str | None = None

    if ayar["girdi_tipi"] == "arg":
        komut.extend(["-p", istem])
        if devam:
            komut.extend(ayar["devam_bayragi"])
        komut.extend(ayar["temel_bayraklar"])
    elif ayar["girdi_tipi"] == "stdin_stream_json":
        komut.extend(ayar["temel_bayraklar"])
        if devam:
            kimlik = oturum_id or "<oturum-id>"
            komut.extend([*ayar["devam_bayragi"], kimlik])
        stdin_metni = stream_json_girdi(istem)
    else:
        raise ValueError(f"Bilinmeyen girdi tipi: {ayar['girdi_tipi']}")

    if model:
        komut.extend([ayar["model_bayragi"], model])

    return komut, stdin_metni


def skill_kaynak_bul(skill: str, skill_kaynak: str | None = None) -> Path:
    """Skill kaynak dizinini cozer ve SKILL.md varligini dogrular."""
    if skill_kaynak:
        verilen = Path(skill_kaynak)
        if (verilen / skill / "SKILL.md").is_file():
            return verilen / skill
        if (verilen / "SKILL.md").is_file():
            return verilen
        raise FileNotFoundError(f"Skill bulunamadi: {verilen} (aranan: {skill})")

    varsayilan = KOK / "skills" / skill
    if (varsayilan / "SKILL.md").is_file():
        return varsayilan
    raise FileNotFoundError(f"Skill bulunamadi: {varsayilan}")


def skill_hedef_yolu(calisma_klasoru: Path, ajan: str, skill: str) -> Path:
    """Ajanin proje skill dizini altindaki hedef yolu dondurur."""
    parcalar = AJAN_AYARLARI[ajan]["skill_dizini"]
    return calisma_klasoru.joinpath(*parcalar, skill)


def skill_kopyala(kaynak: Path, calisma_klasoru: Path, ajan: str, skill: str) -> Path:
    """Skill'i calisma klasorundeki proje skill dizinine kopyalar."""
    hedef = skill_hedef_yolu(calisma_klasoru, ajan, skill)
    hedef.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(
        kaynak,
        hedef,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".git"),
        dirs_exist_ok=True,
    )
    return hedef


def senaryo_yukle(yol: str | os.PathLike[str]) -> dict[str, Any]:
    dosya = Path(yol)
    if not dosya.is_file():
        raise FileNotFoundError(f"Senaryo dosyasi bulunamadi: {dosya}")
    veri = json.loads(dosya.read_text(encoding="utf-8"))
    for alan in ("id", "ad", "firma", "istem", "takip", "beklenen"):
        if alan not in veri:
            raise ValueError(f"Senaryoda zorunlu alan eksik ({dosya}): {alan}")
    if not isinstance(veri["takip"], list):
        raise ValueError(f"Senaryoda 'takip' liste olmali: {dosya}")
    return veri


def _ciktilari_kopyala(calisma_klasoru: Path, sonuc_klasoru: Path) -> None:
    sonuc_klasoru.mkdir(parents=True, exist_ok=True)
    for oge in calisma_klasoru.iterdir():
        if oge.name in KOPYALANMAYACAK_DIZINLER or oge.name.startswith("."):
            continue
        hedef = sonuc_klasoru / oge.name
        if oge.is_dir():
            shutil.copytree(
                oge,
                hedef,
                ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".git"),
                dirs_exist_ok=True,
            )
        else:
            shutil.copy2(oge, hedef)


def _tur_calistir(
    komut: list[str],
    calisma_klasoru: Path,
    stdin_metni: str | None = None,
) -> subprocess.CompletedProcess[str]:
    ikili = shutil.which(komut[0]) or komut[0]
    calistirilacak = [ikili, *komut[1:]]
    env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
    try:
        return subprocess.run(
            calistirilacak,
            cwd=str(calisma_klasoru),
            input=stdin_metni,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
        )
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"Ajan komutu bulunamadi: {komut[0]}") from exc


def _kuru_yazdir(
    ajan: str,
    skill: str,
    kaynak: Path,
    senaryo: dict[str, Any],
    tekrar: int,
    etiket: str,
    model: str | None,
    sonuclar_koku: Path = SONUCLAR_KOKU,
) -> None:
    senaryo_id = str(senaryo["id"])
    takip_turlari = list(senaryo.get("takip", []))[:AZAMI_TAKIP_TURU]
    turlar = [str(senaryo["istem"]), *(str(t) for t in takip_turlari)]

    for i in range(1, tekrar + 1):
        gecici_yol = Path(tempfile.gettempdir()) / f"iso_eval_{senaryo_id}_k{i}"
        hedef_skill = skill_hedef_yolu(gecici_yol, ajan, skill)
        sonuc_klasoru = sonuclar_koku / etiket / skill / senaryo_id / f"k{i}"

        print(f"[KURU] Tekrar {i}/{tekrar} — senaryo: {senaryo_id} ({senaryo['ad']})")
        print(f"  Calisma klasoru : {gecici_yol}")
        print(f"  Skill kaynak    : {kaynak}")
        print(f"  Skill hedef     : {hedef_skill}")
        print(f"  Sonuc klasoru   : {sonuc_klasoru}")
        print(f"  Dokum dosyasi   : {sonuc_klasoru / 'dokum.jsonl'}")
        print(f"  Olcum dosyasi   : {sonuc_klasoru / 'olc.json'}")
        for tur_no, istem in enumerate(turlar, start=1):
            devam = tur_no > 1
            komut, stdin_metni = komut_olustur(
                ajan=ajan,
                istem=istem,
                devam=devam,
                oturum_id="<oturum-id>" if (devam and ajan == "agy") else None,
                model=model,
            )
            print(f"  Tur {tur_no}: {shlex.join(komut)}")
            if stdin_metni is not None:
                print(f"    stdin: {stdin_metni.strip()}")


def kos(
    ajan: str,
    skill: str,
    senaryo_yolu: str | os.PathLike[str],
    tekrar: int,
    etiket: str,
    skill_kaynak: str | None = None,
    model: str | None = None,
    kuru: bool = False,
    sonuclar_koku: Path = SONUCLAR_KOKU,
) -> list[Path]:
    """Senaryoyu belirtilen tekrar sayisi kadar kosturur ve olc.json yollarini dondurur."""
    if tekrar < 1:
        raise ValueError("--tekrar en az 1 olmali")

    senaryo = senaryo_yukle(senaryo_yolu)
    kaynak = skill_kaynak_bul(skill, skill_kaynak)

    if kuru:
        _kuru_yazdir(ajan, skill, kaynak, senaryo, tekrar, etiket, model, sonuclar_koku)
        return []

    senaryo_id = str(senaryo["id"])
    takip_turlari = list(senaryo.get("takip", []))[:AZAMI_TAKIP_TURU]
    olcum_yollari: list[Path] = []

    for i in range(1, tekrar + 1):
        sonuc_klasoru = sonuclar_koku / etiket / skill / senaryo_id / f"k{i}"
        dokum_parcalari: list[str] = []

        with tempfile.TemporaryDirectory(prefix=f"iso_eval_{senaryo_id}_k{i}_") as gecici:
            calisma = Path(gecici)
            skill_kopyala(kaynak, calisma, ajan, skill)

            # 1. tur
            komut1, stdin1 = komut_olustur(ajan=ajan, istem=str(senaryo["istem"]), devam=False, model=model)
            r1 = _tur_calistir(komut1, calisma, stdin1)
            if r1.stdout:
                dokum_parcalari.append(r1.stdout.rstrip("\n"))
            if r1.returncode != 0 and r1.stderr:
                print(f"UYARI (k{i} tur 1 cikis={r1.returncode}): {r1.stderr.strip()}", file=sys.stderr)

            oturum_id = oturum_id_bul((r1.stdout or "").splitlines()) if ajan == "agy" else None

            # Takip turlari (en fazla 3)
            for tur_no, takip_metni in enumerate(takip_turlari, start=2):
                if ajan == "agy" and not oturum_id:
                    print(
                        f"UYARI (k{i} tur {tur_no}): agy oturum kimligi bulunamadigi icin takip turlari atlandi.",
                        file=sys.stderr,
                    )
                    break
                komut_t, stdin_t = komut_olustur(
                    ajan=ajan,
                    istem=str(takip_metni),
                    devam=True,
                    oturum_id=oturum_id,
                    model=model,
                )
                rt = _tur_calistir(komut_t, calisma, stdin_t)
                if rt.stdout:
                    dokum_parcalari.append(rt.stdout.rstrip("\n"))
                if rt.returncode != 0 and rt.stderr:
                    print(f"UYARI (k{i} tur {tur_no} cikis={rt.returncode}): {rt.stderr.strip()}", file=sys.stderr)

            _ciktilari_kopyala(calisma, sonuc_klasoru)

        dokum_yolu = sonuc_klasoru / "dokum.jsonl"
        dokum_icerik = ("\n".join(dokum_parcalari) + "\n") if dokum_parcalari else ""
        dokum_yolu.write_text(dokum_icerik, encoding="utf-8")

        olcum = olc(sonuc_klasoru)
        olcum_yolu = sonuc_klasoru / "olc.json"
        olcum_yolu.write_text(json.dumps(olcum, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        olcum_yollari.append(olcum_yolu)
        print(f"Tamamlandi k{i}/{tekrar}: {olcum_yolu}")

    return olcum_yollari


def _utf8_cikti() -> None:
    for akis in (sys.stdout, sys.stderr):
        if hasattr(akis, "reconfigure"):
            try:
                akis.reconfigure(encoding="utf-8")
            except Exception:
                pass


def main(argv: list[str] | None = None) -> int:
    _utf8_cikti()

    ap = argparse.ArgumentParser(description="ISO skill degerlendirme kosucusu.")
    ap.add_argument("--ajan", required=True, choices=sorted(AJAN_AYARLARI), help="Calistirilacak ajan CLI")
    ap.add_argument("--skill", required=True, help="Skill klasor adi (orn. iso-27001-dokuman-seti)")
    ap.add_argument("--senaryo", required=True, help="Senaryo JSON dosya yolu")
    ap.add_argument("--tekrar", type=int, default=3, help="Tekrar sayisi (varsayilan: 3)")
    ap.add_argument("--etiket", required=True, help="Kosum etiketi (orn. v2, v3)")
    ap.add_argument("--skill-kaynak", dest="skill_kaynak", help="Alternatif skill kaynak dizini (varsayilan: depo skills/)")
    ap.add_argument("--model", help="Ajan CLI'ina gecirilecek model adi")
    ap.add_argument("--kuru", action="store_true", help="Ajani cagirmadan komutlari ve calisma klasorunu basar")
    args = ap.parse_args(argv)

    try:
        kos(
            ajan=args.ajan,
            skill=args.skill,
            senaryo_yolu=args.senaryo,
            tekrar=args.tekrar,
            etiket=args.etiket,
            skill_kaynak=args.skill_kaynak,
            model=args.model,
            kuru=args.kuru,
        )
    except Exception as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
