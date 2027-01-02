#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
kos.py — Belirtilen ajan ve senaryo ile ISO skill kosumunu yonetir,
ham dokumu (dokum.jsonl) ve olcumu (olc.json) kaydeder.

Kullanim:
    python evals/kos.py --ajan claude --skill iso-27001-dokuman-seti \
        --senaryo evals/senaryolar/P1.json --tekrar 3 --etiket v2 \
        [--skill-kaynak <dizin>] [--model <ad>] [--zaman-asimi 60] \
        [--uzerine-yaz] [--limit-bekle] [--kuru]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import secrets
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Iterable

KOK = Path(__file__).resolve().parent.parent
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from evals.olc import dokum_durumu_satirlar, olc

AZAMI_TAKIP_TURU = 3
VARSAYILAN_ZAMAN_ASIMI_DK = 60.0
SONUCLAR_KOKU = KOK / "evals" / "sonuclar"
KOPYALANMAYACAK_DIZINLER = {".claude", ".agents", ".git", "__pycache__"}
LIMIT_BEKLE_AZAMI_SN = 6 * 3600
LIMIT_AZAMI_DENEME = 2
DEVAM_ISTEMI = (
    "Kullanım limiti nedeniyle yarıda kaldın. "
    "Kaldığın yerden devam et; tamamlanmış işleri tekrarlama."
)
_uyu = time.sleep

# agy: calisma klasorune dosya yazma accept-edits ile, komutlar bu dar listeyle acilir.
# Ayar yalniz o oturumda gecerlidir (--settings); kullanicinin settings.json dosyasina yazilmaz.
# agy kurali komut satirinin tamamiyla karsilastirir; zincirin her parcasi izinli komutla baslamalidir,
# yoksa "py x.py; rm -rf y" de gecer. Tirnak disinda $, ` ve dosyaya yonlendirme kabul edilmez.
_IZINLI_KOMUTLAR = ("py|python|python3|ls|dir|cat|type|head|tail|wc|find|sort|mkdir|echo|cd|pwd|Get-ChildItem|"
                    "Get-Content|Select-String|Select-Object|Measure-Object|Sort-Object|Test-Path|Out-String|Set-Location")
_ARGUMAN = r"""(?:[^;&|"'`$<>\n]|"[^"`$]*"|'[^']*'|2>&1|2>\$null)*"""
_PARCA = rf"(?:{_IZINLI_KOMUTLAR})(?:\s{_ARGUMAN})?"
AGY_KOMUT_DESENI = rf"{_PARCA}(?:(?:;|&&|\|)\s*{_PARCA})*;?"
_AGY_AYARI = json.dumps({"permissions": {"allow": [f"command(regex:{AGY_KOMUT_DESENI})"]}})

# Ret agy turunu bitirir. Izin genisletilmez; ajan ayni oturumda izinli araclarla surdurulur.
AGY_ORTAM_NOTU = (
    "Ortam kuralı: terminalde yalnız `py <betik> ...` ve basit okuma komutları (ls, Get-ChildItem, Get-Content, "
    "Select-String, head, tail) çalışır. `{ }` blokları, `$` değişkenleri, `>` yönlendirmesi, silme ve kurulum "
    "komutları kapalıdır. Dosya okumak ve yazmak için dosya araçlarını kullan. Skill dosyalarını yalnız bu çalışma "
    "klasöründeki .agents/skills altından oku; bilgisayarda kurulu başka kopyayı açma.\n\n"
)
IZIN_DEVAM_ISTEMI = (
    "Son komut izin verilmediği için çalışmadı; aynı komutu yeniden deneme. "
    "Açık olan komutlar ve dosya araçlarıyla kaldığın yerden devam et."
)
IZIN_AZAMI_DEVAM = 8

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
            "--setting-sources", "project,local",
            "--permission-mode", "acceptEdits",
        ],
        "devam_bayragi": ["--continue"],
        "model_bayragi": "--model",
        # --allowedTools cok degerli oldugu icin diger bayraklari yutmamasi adina
        # komutun en sonuna eklenir.
        "son_bayraklar": [
            "--allowedTools",
            "Read",
            "Glob",
            "Grep",
            "Write",
            "Edit",
            "Bash(py *)",
            "Bash(python *)",
            "Bash(python3 *)",
            "Bash(mkdir *)",
            "Bash(ls *)",
            "Bash(cd *)",
            "Bash(echo *)",
            "Bash(head *)",
            "Bash(tail *)",
            "Bash(wc *)",
            "Bash(cat *)",
            "Bash(find *)",
            "Bash(sort *)",
            "PowerShell(py *)",
            "PowerShell(python *)",
            "PowerShell(Get-ChildItem *)",
            "PowerShell(Get-Content *)",
        ],
    },
    "agy": {
        "komut": "agy",
        "skill_dizini": (".agents", "skills"),
        "girdi_tipi": "stdin_stream_json",
        "temel_bayraklar": [
            "--input-format", "stream-json",
            "--output-format", "stream-json",
            "--mode", "accept-edits",
            "--settings", _AGY_AYARI,
        ],
        "devam_bayragi": ["--conversation"],
        "model_bayragi": "--model",
    },
}


def _yol_parca_temizle(deger: str) -> str:
    temiz = re.sub(r"[^A-Za-z0-9_-]+", "_", str(deger)).strip("_")
    return temiz or "x"


def gecici_klasor_adi(skill: str, senaryo_id: str, etiket: str, tekrar_no: int) -> str:
    """Paralel kosumlarda cakismayacak gecici calisma klasoru adi uretir."""
    return (
        f"iso_eval_{_yol_parca_temizle(skill)}"
        f"_{_yol_parca_temizle(senaryo_id)}"
        f"_{_yol_parca_temizle(etiket)}"
        f"_k{tekrar_no}_{secrets.token_hex(3)}"
    )


def stream_json_girdi(istem: str) -> str:
    """agy --input-format stream-json icin tek satirlik kullanici mesaji uretir."""
    olay = {"event": "user", "message": {"content": istem}}
    return json.dumps(olay, ensure_ascii=False) + "\n"


def _kimlik_ara(sozlukler: Iterable[dict[str, Any]]) -> str | None:
    anahtarlar = ("conversation_id", "conversationId", "session_id", "sessionId")
    for sozluk in sozlukler:
        for k in anahtarlar:
            val = sozluk.get(k)
            if isinstance(val, str) and val.strip():
                return val.strip()
    return None


def _claude_asistan_ciktisi_var(satirlar: Iterable[str]) -> bool:
    """Claude stream-json ciktisinda hatasiz gercek asistan/arac ciktisi var mi?"""
    for satir in satirlar:
        temiz = satir.strip()
        if not temiz or not temiz.startswith("{"):
            continue
        try:
            ev = json.loads(temiz)
        except json.JSONDecodeError:
            continue
        if not isinstance(ev, dict) or ev.get("type") != "assistant":
            continue
        if ev.get("error") or ev.get("is_error") is True or ev.get("isApiErrorMessage") is True:
            continue
        mesaj = ev.get("message")
        if isinstance(mesaj, dict):
            if mesaj.get("error") or mesaj.get("is_error") is True:
                continue
            icerik = mesaj.get("content")
        else:
            icerik = ev.get("content")
        if isinstance(icerik, str) and icerik.strip():
            return True
        if isinstance(icerik, list):
            for parca in icerik:
                if isinstance(parca, str) and parca.strip():
                    return True
                if isinstance(parca, dict):
                    tip = parca.get("type")
                    if tip in ("tool_use", "server_tool_use"):
                        return True
                    if tip == "text" and isinstance(parca.get("text"), str) and parca["text"].strip():
                        return True
                    if tip == "thinking" and isinstance(parca.get("thinking"), str) and parca["thinking"].strip():
                        return True
    return False


def oturum_id_bul(satirlar: Iterable[str]) -> str | None:
    """agy stream-json ciktisindaki result / step_update olaylarindan oturum kimligini cikarir."""
    step_aday: str | None = None
    yedek: str | None = None

    for satir in satirlar:
        satir = satir.strip()
        if not satir or not satir.startswith("{"):
            continue
        try:
            ev = json.loads(satir)
        except json.JSONDecodeError:
            continue
        if not isinstance(ev, dict):
            continue

        olay_adi = str(ev.get("event", "")).lower()
        if olay_adi == "result":
            adaylar = [d for d in (ev.get("result"), ev) if isinstance(d, dict)]
            bulunan = _kimlik_ara(adaylar)
            if bulunan:
                return bulunan
        elif olay_adi == "step_update":
            adaylar = [d for d in (ev.get("step_update"), ev) if isinstance(d, dict)]
            bulunan = _kimlik_ara(adaylar)
            if bulunan and step_aday is None:
                step_aday = bulunan
        else:
            adaylar = [ev]
            for alt in ("result", "step_update", "data", "init"):
                if isinstance(ev.get(alt), dict):
                    adaylar.append(ev[alt])
            bulunan = _kimlik_ara(adaylar)
            if bulunan and yedek is None:
                yedek = bulunan

    return step_aday or yedek


def agy_durumu_cikar(
    stdout: str,
    stderr: str,
    zaman_asimi: bool = False,
) -> dict[str, Any]:
    """agy ciktisindaki result status alanini ve stderr izin notlarini ayristirir."""
    result_nesnesi: dict[str, Any] | None = None
    step_durum: str | None = None

    for satir in (stdout or "").splitlines():
        satir = satir.strip()
        if not satir or not satir.startswith("{"):
            continue
        try:
            ev = json.loads(satir)
        except json.JSONDecodeError:
            continue
        if not isinstance(ev, dict):
            continue
        olay_adi = str(ev.get("event", "")).lower()
        if olay_adi == "result" and isinstance(ev.get("result"), dict):
            result_nesnesi = ev["result"]
        elif olay_adi == "step_update" and isinstance(ev.get("step_update"), dict):
            su = ev["step_update"]
            st = su.get("status") or su.get("state")
            if isinstance(st, str) and st.upper() in ("WAITING", "ERROR"):
                step_durum = st.upper()

    izin_notlari: list[str] = []
    gorulen: set[str] = set()
    for satir in (stderr or "").splitlines():
        kucuk = satir.lower()
        if "denied" in kucuk or "permission" in kucuk:
            temiz = satir.strip()
            if temiz and temiz not in gorulen:
                gorulen.add(temiz)
                izin_notlari.append(temiz)
                if len(izin_notlari) >= 20:
                    break

    if zaman_asimi:
        status = "TIMEOUT"
    elif result_nesnesi is not None and result_nesnesi.get("status"):
        status = str(result_nesnesi["status"])
    elif step_durum:
        status = step_durum
    else:
        status = "NO_RESULT"

    cikti: dict[str, Any] = {
        "status": status,
        "izin_notlari": izin_notlari,
    }
    if result_nesnesi is not None and result_nesnesi.get("error"):
        cikti["error"] = str(result_nesnesi["error"])
    return cikti


def _durumlari_birlestir(durumlar: list[dict[str, Any]]) -> dict[str, Any]:
    oncelik = {"TIMEOUT": 3, "ERROR": 2, "WAITING": 1}
    son_status = "NO_RESULT"
    en_yuksek = -1
    tum_izin: list[str] = []
    gorulen: set[str] = set()
    hata: str | None = None

    for d in durumlar:
        st = str(d.get("status") or "NO_RESULT")
        p = oncelik.get(st.upper(), 0)
        if p > en_yuksek or (p == 0 and en_yuksek <= 0):
            en_yuksek = p
            son_status = st
        if d.get("error") and not hata:
            hata = str(d["error"])
        for not_satiri in d.get("izin_notlari") or []:
            if not_satiri not in gorulen:
                gorulen.add(not_satiri)
                tum_izin.append(not_satiri)

    birlesik: dict[str, Any] = {"status": son_status, "izin_notlari": tum_izin}
    if hata:
        birlesik["error"] = hata
    return birlesik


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

    if ayar.get("son_bayraklar"):
        komut.extend(ayar["son_bayraklar"])

    return komut, stdin_metni


def skill_kaynak_bul(skill: str, skill_kaynak: str | None = None) -> Path:
    """Skill kaynak dizinini cozer ve SKILL.md varligini dogrular."""
    if skill_kaynak:
        verilen = Path(skill_kaynak)
        if (verilen / skill / "SKILL.md").is_file():
            return verilen / skill
        if (verilen / "SKILL.md").is_file():
            return verilen
        raise FileNotFoundError(f"Skill bulunamadı: {verilen} (aranan: {skill})")

    varsayilan = KOK / "skills" / skill
    if (varsayilan / "SKILL.md").is_file():
        return varsayilan
    raise FileNotFoundError(f"Skill bulunamadı: {varsayilan}")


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


def hazirlik_kopyala(senaryo: dict[str, Any], senaryo_yolu: str | os.PathLike[str], calisma: Path) -> None:
    """Senaryodaki `hazirlik` klasorunu (senaryo dosyasina gore) calisma klasorune kopyalar."""
    if not senaryo.get("hazirlik"):
        return
    kaynak = Path(senaryo_yolu).parent / str(senaryo["hazirlik"])
    if not kaynak.is_dir():
        raise FileNotFoundError(f"Hazırlık klasörü bulunamadı: {kaynak}")
    shutil.copytree(kaynak, calisma, dirs_exist_ok=True)


def _metinler(veri: Any) -> list[str]:
    if isinstance(veri, str):
        return [veri]
    if isinstance(veri, dict):
        veri = list(veri.values())
    return [m for x in veri for m in _metinler(x)] if isinstance(veri, list) else []


def dis_skill_okumalari(satirlar: Iterable[str], calisma: str | os.PathLike[str]) -> list[str]:
    """Calisma klasoru disindaki (bilgisayarda kurulu) ISO skill yollari. Dolu ise kosum o surumu olcmez."""
    ic = os.fspath(calisma).replace("\\", "/").rstrip("/").lower()
    bulunan: list[str] = []
    for satir in satirlar:
        try:                                  # kacis dizileri cozulmeden "\\n.agents" bir yol gibi gorunur
            metinler = _metinler(json.loads(satir))
        except ValueError:
            metinler = [satir]
        duz = "\n".join(re.sub(r"\\+", "/", m) for m in metinler)
        for yol in re.findall(r"(?<![A-Za-z])[A-Za-z]:/[^\"'<>|*?\r\n]*?/skills/iso-[a-z0-9-]+", duz):
            if not yol.lower().startswith(ic + "/") and yol not in bulunan:
                bulunan.append(yol)
    return bulunan


def senaryo_yukle(yol: str | os.PathLike[str]) -> dict[str, Any]:
    dosya = Path(yol)
    if not dosya.is_file():
        raise FileNotFoundError(f"Senaryo dosyası bulunamadı: {dosya}")
    veri = json.loads(dosya.read_text(encoding="utf-8"))
    for alan in ("id", "ad", "firma", "istem", "takip", "beklenen"):
        if alan not in veri:
            raise ValueError(f"Senaryoda zorunlu alan eksik ({dosya}): {alan}")
    if not isinstance(veri["takip"], list):
        raise ValueError(f"Senaryoda 'takip' liste olmalı: {dosya}")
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


def _sureci_sonlandir(proc: subprocess.Popen[bytes]) -> None:
    try:
        if os.name == "nt":
            subprocess.run(
                ["taskkill", "/T", "/F", "/PID", str(proc.pid)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        else:
            os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
    except Exception:
        try:
            proc.kill()
        except Exception:
            pass


def _tur_calistir(
    komut: list[str],
    calisma_klasoru: Path,
    stdin_metni: str | None = None,
    zaman_asimi_sn: float = VARSAYILAN_ZAMAN_ASIMI_DK * 60.0,
) -> tuple[int | None, str, str, bool]:
    """Tek bir ajan turunu zaman asimli calistirir: (cikis_kodu, stdout, stderr, zaman_asimi_oldu)."""
    ikili = shutil.which(komut[0])
    if not ikili:
        raise FileNotFoundError(f"Ajan ikilisi bulunamadı: {komut[0]}")

    if os.name == "nt" and ikili.lower().endswith((".cmd", ".bat")):
        calistirilacak = ["cmd.exe", "/d", "/s", "/c", ikili, *komut[1:]]
    else:
        calistirilacak = [ikili, *komut[1:]]

    env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
    kw: dict[str, Any] = {
        "cwd": str(calisma_klasoru),
        "stdin": subprocess.PIPE,
        "stdout": subprocess.PIPE,
        "stderr": subprocess.PIPE,
        "env": env,
    }
    if os.name == "nt":
        kw["creationflags"] = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
    else:
        kw["start_new_session"] = True

    try:
        proc = subprocess.Popen(calistirilacak, **kw)
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"Ajan ikilisi bulunamadı: {komut[0]}") from exc

    girdi_bayt = stdin_metni.encode("utf-8") if stdin_metni is not None else None
    try:
        out_b, err_b = proc.communicate(girdi_bayt, timeout=zaman_asimi_sn)
        zaman_asimi_oldu = False
    except subprocess.TimeoutExpired:
        _sureci_sonlandir(proc)
        try:
            out_b, err_b = proc.communicate(timeout=10)
        except Exception:
            out_b, err_b = b"", b""
        zaman_asimi_oldu = True

    out = (out_b or b"").decode("utf-8", errors="replace")
    err = (err_b or b"").decode("utf-8", errors="replace")
    return proc.returncode, out, err, zaman_asimi_oldu


def _kuru_yazdir(
    ajan: str,
    skill: str,
    kaynak: Path,
    senaryo: dict[str, Any],
    tekrar: int,
    etiket: str,
    model: str | None,
    sonuclar_koku: Path,
    zaman_asimi_dk: float,
    limit_bekle: bool = False,
) -> None:
    senaryo_id = str(senaryo["id"])
    takip_turlari = list(senaryo.get("takip", []))[:AZAMI_TAKIP_TURU]
    turlar = [str(senaryo["istem"]), *(str(t) for t in takip_turlari)]

    for i in range(1, tekrar + 1):
        gecici_yol = Path(tempfile.gettempdir()) / gecici_klasor_adi(skill, senaryo_id, etiket, i)
        hedef_skill = skill_hedef_yolu(gecici_yol, ajan, skill)
        sonuc_klasoru = sonuclar_koku / etiket / skill / senaryo_id / f"k{i}"

        print(f"[KURU] Tekrar {i}/{tekrar} — senaryo: {senaryo_id} ({senaryo['ad']})")
        print(f"  Calisma klasoru : {gecici_yol}")
        print(f"  Skill kaynak    : {kaynak}")
        print(f"  Skill hedef     : {hedef_skill}")
        print(f"  Sonuc klasoru   : {sonuc_klasoru}")
        print(f"  Dokum dosyasi   : {sonuc_klasoru / 'dokum.jsonl'}")
        print(f"  Olcum dosyasi   : {sonuc_klasoru / 'olc.json'}")
        print(f"  Zaman asimi     : {zaman_asimi_dk:g} dk")
        print(f"  Limit bekle     : {'evet' if limit_bekle else 'hayır'}")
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
    sonuclar_koku: Path | None = None,
    zaman_asimi_dk: float = VARSAYILAN_ZAMAN_ASIMI_DK,
    uzerine_yaz: bool = False,
    limit_bekle: bool = False,
) -> list[Path]:
    """Senaryoyu belirtilen tekrar sayisi kadar kosturur ve olc.json yollarini dondurur."""
    if tekrar < 1:
        raise ValueError("--tekrar en az 1 olmalı")
    if zaman_asimi_dk <= 0:
        raise ValueError("--zaman-asimi pozitif olmalı")

    hedef_kok = SONUCLAR_KOKU if sonuclar_koku is None else sonuclar_koku
    senaryo = senaryo_yukle(senaryo_yolu)
    kaynak = skill_kaynak_bul(skill, skill_kaynak)

    if kuru:
        _kuru_yazdir(
            ajan,
            skill,
            kaynak,
            senaryo,
            tekrar,
            etiket,
            model,
            hedef_kok,
            zaman_asimi_dk,
            limit_bekle=limit_bekle,
        )
        return []

    senaryo_id = str(senaryo["id"])

    # Mevcut sonuc klasorlerini baslamadan once denetle
    for i in range(1, tekrar + 1):
        sonuc_klasoru = hedef_kok / etiket / skill / senaryo_id / f"k{i}"
        if sonuc_klasoru.exists() and not uzerine_yaz:
            raise FileExistsError(
                f"Sonuç klasörü zaten mevcut: {sonuc_klasoru} "
                "(üzerine yazmak için --uzerine-yaz verin)"
            )

    takip_turlari = list(senaryo.get("takip", []))[:AZAMI_TAKIP_TURU]
    zaman_asimi_sn = zaman_asimi_dk * 60.0
    olcum_yollari: list[Path] = []

    for i in range(1, tekrar + 1):
        sonuc_klasoru = hedef_kok / etiket / skill / senaryo_id / f"k{i}"
        if sonuc_klasoru.exists() and uzerine_yaz:
            shutil.rmtree(sonuc_klasoru)

        dokum_parcalari: list[str] = []
        agy_durumlari: list[dict[str, Any]] = []
        onek = gecici_klasor_adi(skill, senaryo_id, etiket, i) + "_"

        with tempfile.TemporaryDirectory(prefix=onek) as gecici:
            calisma = Path(gecici)
            hazirlik_kopyala(senaryo, senaryo_yolu, calisma)
            skill_kopyala(kaynak, calisma, ajan, skill)

            turlar = [str(senaryo["istem"]), *(str(t) for t in takip_turlari)]
            oturum_id: str | None = None
            oturum_var = False

            for tur_no, istem in enumerate(turlar, start=1):
                aktif_devam = (tur_no > 1) or oturum_var
                aktif_istem = AGY_ORTAM_NOTU + istem if ajan == "agy" and tur_no == 1 else istem
                tur_asistan_ciktisi = False
                izin_devam = 0
                if aktif_devam and ajan == "agy" and not oturum_id:
                    print(
                        f"UYARI (k{i} tur {tur_no}): agy oturum kimliği bulunamadığı için takip turları atlandı.",
                        file=sys.stderr,
                    )
                    break

                limit_deneme = 0
                tur_durdur = False
                while True:
                    komut, stdin_metni = komut_olustur(
                        ajan=ajan,
                        istem=aktif_istem,
                        devam=aktif_devam,
                        oturum_id=oturum_id if aktif_devam else None,
                        model=model,
                    )
                    cikis_kodu, out, err, zaman_asimi_oldu = _tur_calistir(
                        komut,
                        calisma,
                        stdin_metni=stdin_metni,
                        zaman_asimi_sn=zaman_asimi_sn,
                    )
                    if out:
                        dokum_parcalari.append(out.rstrip("\n"))

                    if ajan == "agy":
                        durum = agy_durumu_cikar(out, err, zaman_asimi=zaman_asimi_oldu)
                        agy_durumlari.append(durum)
                        dokum_parcalari.append(
                            json.dumps(
                                {"kos_olay": "ajan_durumu", "tur": tur_no, "ajan_durumu": durum},
                                ensure_ascii=False,
                            )
                        )
                        if not oturum_id:
                            oturum_id = oturum_id_bul(out.splitlines())

                    if zaman_asimi_oldu:
                        dokum_parcalari.append(json.dumps({"kos_olay": "zaman_asimi"}, ensure_ascii=False))
                        print(
                            f"UYARI (k{i} tur {tur_no}): zaman aşımı ({zaman_asimi_dk:g} dk); sonraki tekrara geçiliyor.",
                            file=sys.stderr,
                        )
                        tur_durdur = True
                        break

                    if cikis_kodu not in (0, None) and err:
                        print(f"UYARI (k{i} tur {tur_no} çıkış={cikis_kodu}): {err.strip()}", file=sys.stderr)

                    if (ajan == "agy" and oturum_id and izin_devam < IZIN_AZAMI_DEVAM
                            and dokum_durumu_satirlar(dokum_parcalari[-2:][0].splitlines() + dokum_parcalari[-1:])
                            ["kesinti"] == "izin"):
                        izin_devam += 1
                        aktif_devam, aktif_istem = True, IZIN_DEVAM_ISTEMI
                        continue

                    if ajan == "claude":
                        cikti_satirlari = out.splitlines()
                        if _claude_asistan_ciktisi_var(cikti_satirlari):
                            tur_asistan_ciktisi = True
                            oturum_var = True
                        tur_durumu = dokum_durumu_satirlar(cikti_satirlari)
                        if tur_durumu["kesinti"] == "limit":
                            sifirlanma = tur_durumu["limit_sifirlanma"]
                            dokum_parcalari.append(
                                json.dumps(
                                    {"kos_olay": "limit", "tur": tur_no, "sifirlanma": sifirlanma},
                                    ensure_ascii=False,
                                )
                            )
                            if not limit_bekle:
                                print(
                                    f"UYARI (k{i} tur {tur_no}): kullanım limiti; kalan turlar atlandı.",
                                    file=sys.stderr,
                                )
                                tur_durdur = True
                                break
                            if sifirlanma is None:
                                print(
                                    f"UYARI (k{i} tur {tur_no}): kullanım limiti (sıfırlanma zamanı bilinmiyor); kalan turlar atlandı.",
                                    file=sys.stderr,
                                )
                                tur_durdur = True
                                break
                            if limit_deneme >= LIMIT_AZAMI_DENEME:
                                print(
                                    f"UYARI (k{i} tur {tur_no}): kullanım limiti azami yeniden deneme ({LIMIT_AZAMI_DENEME}) aşıldı; kalan turlar atlandı.",
                                    file=sys.stderr,
                                )
                                tur_durdur = True
                                break
                            bekle_sn = max(0, sifirlanma - time.time()) + 120
                            if bekle_sn > LIMIT_BEKLE_AZAMI_SN:
                                print(
                                    f"UYARI (k{i} tur {tur_no}): kullanım limiti bekleme süresi ({bekle_sn:.0f} sn) üst sınırı aştı; kalan turlar atlandı.",
                                    file=sys.stderr,
                                )
                                tur_durdur = True
                                break
                            print(
                                f"BILGI (k{i} tur {tur_no}): kullanım limiti; {bekle_sn:.0f} sn bekleniyor "
                                f"(deneme {limit_deneme + 1}/{LIMIT_AZAMI_DENEME}).",
                                file=sys.stderr,
                            )
                            _uyu(bekle_sn)
                            limit_deneme += 1
                            if tur_asistan_ciktisi:
                                aktif_devam = True
                                aktif_istem = DEVAM_ISTEMI
                            else:
                                aktif_devam = (tur_no > 1) or oturum_var
                                aktif_istem = istem
                            continue

                    oturum_var = True
                    break

                if tur_durdur:
                    break

            _ciktilari_kopyala(calisma, sonuc_klasoru)

        dokum_yolu = sonuc_klasoru / "dokum.jsonl"
        dokum_icerik = ("\n".join(dokum_parcalari) + "\n") if dokum_parcalari else ""
        dokum_yolu.write_text(dokum_icerik, encoding="utf-8")

        olcum = olc(sonuc_klasoru)
        olcum["dis_skill"] = dis_skill_okumalari(dokum_parcalari, gecici)
        if olcum["dis_skill"]:
            print(f"UYARI (k{i}): ajan kurulu skill kopyasını okudu, koşum karşılaştırmaya girmez: "
                  f"{olcum['dis_skill']}", file=sys.stderr)
        if ajan == "agy" and agy_durumlari:
            olcum["ajan_durumu"] = _durumlari_birlestir(agy_durumlari)
        olcum_yolu = sonuc_klasoru / "olc.json"
        olcum_yolu.write_text(json.dumps(olcum, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        olcum_yollari.append(olcum_yolu)
        yarim_ek = (
            f" (YARIM: {olcum.get('kesinti') or 'bilinmiyor'})"
            if olcum.get("tamamlandi") is False
            else ""
        )
        print(f"Tamamlandi k{i}/{tekrar}: {olcum_yolu}{yarim_ek}")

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
    ap.add_argument(
        "--zaman-asimi",
        dest="zaman_asimi",
        type=float,
        default=VARSAYILAN_ZAMAN_ASIMI_DK,
        help="Her ajan turu icin zaman asimi (dakika, varsayilan: 60)",
    )
    ap.add_argument(
        "--uzerine-yaz",
        dest="uzerine_yaz",
        action="store_true",
        help="Mevcut kN sonuc klasorunu temizleyip uzerine yazar",
    )
    ap.add_argument(
        "--limit-bekle",
        dest="limit_bekle",
        action="store_true",
        help="Claude kullanım limitine takılınca sıfırlanmayı bekleyip --continue ile sürdürür",
    )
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
            zaman_asimi_dk=args.zaman_asimi,
            uzerine_yaz=args.uzerine_yaz,
            limit_bekle=args.limit_bekle,
        )
    except Exception as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
