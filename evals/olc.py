#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
olc.py — Uretilen ISO dokuman seti klasorunden nicel olcum cikarir.

Kullanim:
    python evals/olc.py <klasor> [--json <cikti.json>]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Iterable

from docx import Document

KOK = Path(__file__).resolve().parent.parent
TARAMA_BETIGI = KOK / "_ortak" / "scripts" / "tutarlilik_tarama.py"

sys.path.insert(0, str(TARAMA_BETIGI.parent))
import hafiza  # noqa: E402

KOD_RE = re.compile(
    rf"^({hafiza.DOKUMAN_KOD_PARCA})"
    r"(?![0-9A-Za-zÇĞİÖŞÜçğıöşü_-])"
)
BASLIK1_STILLERI = {"Heading 1", "YS Baslik 1", "YS Başlık 1"}
# ys_docx.standart_belge'nin otomatik ekledigi iskelet basliklari
ISKELET_BASLIKLAR = {
    "Revizyon Geçmişi",
    "İçindekiler",
    "Hazırlayan / Kontrol Eden / Onaylayan",
}
ATLANACAK_DIZINLER = {"_to_delete", "__pycache__", ".git", ".claude", ".agents"}
BELGE_UZANTILARI = {".docx", ".xlsx", ".xlsm"}


def _kategori_say(bolum: Any) -> int:
    if not isinstance(bolum, dict):
        return 0
    return sum(len(satirlar) for satirlar in bolum.values() if isinstance(satirlar, list))


def _json_bulgu_say(veri: dict[str, Any]) -> tuple[int, int]:
    """tutarlilik_tarama.py v3 JSON ciktisindan (bloker, uyari) sayilarini okur."""
    return _kategori_say(veri.get("bloker")), _kategori_say(veri.get("uyari"))


def _stderr_ozeti(stderr: str | None, cikis_kodu: int | None = None) -> str:
    """Alt surec stderr'ini tek satirlik kisa bir ozete indirger."""
    ozet = re.sub(r"\s+", " ", stderr or "").strip()
    if len(ozet) > 300:
        ozet = ozet[:300] + "..."
    if cikis_kodu is not None:
        on_ek = f"cikis kodu {cikis_kodu}"
        return f"{on_ek}: {ozet}" if ozet else on_ek
    return ozet


def _profil_bul(kok: Path) -> Path | None:
    """Taranan klasorde 00_HAFIZA/proje_profili.json varsa yolunu doner.

    Once kok/00_HAFIZA/proje_profili.json aranir; yoksa gizli ve atlanacak
    dizinler haricinde tekil bir alt klasordeki 00_HAFIZA/proje_profili.json
    kullanilir (birden fazla profil varsa belirsizlikten kacinmak icin None).
    """
    dogrudan = kok / "00_HAFIZA" / "proje_profili.json"
    if dogrudan.is_file():
        return dogrudan

    adaylar: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(kok):
        dirnames[:] = sorted(
            d for d in dirnames if not d.startswith(".") and d not in ATLANACAK_DIZINLER
        )
        if "proje_profili.json" in filenames:
            ust_ad = os.path.basename(dirpath)
            ust_kucuk = ust_ad.replace("I\u0307", "i").replace("İ", "i").replace("I", "ı").lower()
            if ust_kucuk in ("00_hafıza", "00_hafiza"):
                adaylar.append(Path(dirpath) / "proje_profili.json")
    if len(adaylar) == 1:
        return adaylar[0]
    return None


def _tarama_calistir(kok: Path) -> tuple[int, int, str | None]:
    """_ortak/scripts/tutarlilik_tarama.py alt surecini calistirir.

    Doner: (bloker, uyari, hata). Tarama calismazsa / cikis kodu 0 ya da 2 degilse /
    JSON okunamazsa bloker -1 ("olculemedi") ve hata ozeti doner; bozuk tarama
    asla "temiz" sayilmaz.
    """
    if not TARAMA_BETIGI.exists():
        return -1, 0, f"tarama betigi bulunamadi: {TARAMA_BETIGI}"

    env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
    profil_yol = _profil_bul(kok)

    with tempfile.TemporaryDirectory(prefix="iso_olc_") as gecici:
        json_yol = Path(gecici) / "tarama.json"
        komut = [sys.executable, str(TARAMA_BETIGI), str(kok), "--json", str(json_yol)]
        if profil_yol is not None:
            komut.extend(["--profil", str(profil_yol)])
        try:
            r = subprocess.run(
                komut,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                env=env,
            )
        except OSError as exc:
            return -1, 0, f"tarama calistirilamadi: {exc}"
        if r.returncode not in (0, 2):
            return -1, 0, _stderr_ozeti(r.stderr, r.returncode)
        if not json_yol.exists() or json_yol.stat().st_size == 0:
            return -1, 0, _stderr_ozeti(r.stderr) or "tarama JSON ciktisi uretmedi"
        try:
            veri = json.loads(json_yol.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError, OSError) as exc:
            return -1, 0, f"tarama JSON ciktisi okunamadi: {exc}"
        if not isinstance(veri, dict):
            return -1, 0, "tarama JSON ciktisi nesne (dict) degil"
        bloker, uyari = _json_bulgu_say(veri)
        return bloker, uyari, None


def _docx_incele(yol: Path) -> tuple[list[str], list[float] | None]:
    doc = Document(str(yol))
    basliklar: list[str] = []
    for p in doc.paragraphs:
        stil_adi = p.style.name if p.style is not None else ""
        if stil_adi in BASLIK1_STILLERI:
            metin = p.text.strip()
            if metin and metin not in ISKELET_BASLIKLAR:
                basliklar.append(metin)

    sayfa: list[float] | None = None
    if doc.sections:
        sec = doc.sections[0]
        if sec.page_width is not None and sec.page_height is not None:
            sayfa = [round(sec.page_width.cm, 1), round(sec.page_height.cm, 1)]
    return basliklar, sayfa


def _izin_reddi_bicimle(red: dict[str, Any]) -> str:
    tool_name = str(red.get("tool_name") or "").strip()
    tool_input = red.get("tool_input")
    if isinstance(tool_input, dict):
        komut = tool_input.get("command")
        if isinstance(komut, str) and komut:
            return f"{tool_name}: {komut}"
    ham_json = json.dumps(tool_input if tool_input is not None else {}, ensure_ascii=False)[:200]
    return f"{tool_name}: {ham_json}"


def dokum_durumu_satirlar(satirlar: Iterable[str]) -> dict[str, Any]:
    """Stream-json dokum satirlarindan kosum tamamlanma durumunu cikarir."""
    zaman_asimi = False
    agy_ret = False         # agy: son tur izin reddiyle, cevap yazmadan bitti
    son_sonuc: dict[str, Any] | None = None
    son_ajan_durumu: dict[str, Any] | None = None
    son_rate_limit_info: dict[str, Any] | None = None
    rejected_rate_limit_var = False
    izin_reddi: list[str] = []
    gorulen_redler: set[str] = set()

    for satir in satirlar:
        temiz = satir.lstrip("\ufeff").strip()
        if not temiz or not temiz.startswith("{"):
            continue
        try:
            ev = json.loads(temiz)
        except json.JSONDecodeError:
            continue
        if not isinstance(ev, dict):
            continue

        kos_olay = ev.get("kos_olay")
        if kos_olay == "zaman_asimi":
            zaman_asimi = True
        elif kos_olay == "ajan_durumu" and isinstance(ev.get("ajan_durumu"), dict):
            son_ajan_durumu = ev["ajan_durumu"]

        if ev.get("event") == "result" and isinstance(ev.get("result"), dict):
            redler = ev["result"].get("denied_actions") or []
            agy_ret = bool(redler) and not str(ev["result"].get("response") or "").strip()
            for red in redler:
                oge = f"agy: {red.get('action', '?')}" if isinstance(red, dict) else f"agy: {red}"
                if oge not in gorulen_redler:
                    gorulen_redler.add(oge)
                    izin_reddi.append(oge)

        ev_tip = ev.get("type")
        if ev_tip == "rate_limit_event":
            rli = ev.get("rate_limit_info")
            son_rate_limit_info = rli if isinstance(rli, dict) else None
            if isinstance(rli, dict) and rli.get("status") == "rejected":
                rejected_rate_limit_var = True
        elif ev_tip == "result":
            son_sonuc = ev
            redler = ev.get("permission_denials")
            if isinstance(redler, list) and len(izin_reddi) < 20:
                for red in redler:
                    if not isinstance(red, dict):
                        continue
                    oge = _izin_reddi_bicimle(red)
                    if oge not in gorulen_redler:
                        gorulen_redler.add(oge)
                        izin_reddi.append(oge)
                        if len(izin_reddi) >= 20:
                            break

    limit_sifirlanma: int | None = None
    if isinstance(son_rate_limit_info, dict) and son_rate_limit_info.get("status") == "rejected":
        resets_at = son_rate_limit_info.get("resetsAt")
        if isinstance(resets_at, (int, float)) and not isinstance(resets_at, bool):
            limit_sifirlanma = int(resets_at)
        elif isinstance(resets_at, str) and resets_at.strip().isdigit():
            limit_sifirlanma = int(resets_at.strip())

    if zaman_asimi:
        tamamlandi: bool | None = False
        kesinti: str | None = "zaman_asimi"
    elif son_sonuc is not None:
        if son_sonuc.get("is_error") is True:
            api_status = son_sonuc.get("api_error_status")
            status_429 = api_status == 429 or (
                isinstance(api_status, str) and api_status.strip() == "429"
            )
            sonuc_metni = str(son_sonuc.get("result") or "").lower()
            if status_429 or ("limit" in sonuc_metni and rejected_rate_limit_var):
                kesinti = "limit"
            else:
                kesinti = "hata"
            tamamlandi = False
        else:
            tamamlandi = True
            kesinti = None
    elif son_ajan_durumu is not None:
        st = str(son_ajan_durumu.get("status") or "NO_RESULT").strip().upper()
        if st == "TIMEOUT":
            tamamlandi = False
            kesinti = "zaman_asimi"
        elif st in ("ERROR", "WAITING", "NO_RESULT"):
            tamamlandi = False
            kesinti = "hata"
        elif agy_ret:
            tamamlandi = False
            kesinti = "izin"
        else:
            tamamlandi = True
            kesinti = None
    else:
        tamamlandi = None
        kesinti = None

    return {
        "tamamlandi": tamamlandi,
        "kesinti": kesinti,
        "izin_reddi": izin_reddi,
        "limit_sifirlanma": limit_sifirlanma,
    }


TOKEN_TURLERI = ("girdi", "cikti", "onbellek_yazma", "onbellek_okuma")
_USAGE_ALANLARI = {
    "claude": ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"),
    "agy": ("input_tokens", "output_tokens", "cache_write_tokens", "cache_read_tokens"),
}


def token_topla(satirlar: Iterable[str]) -> dict[str, int] | None:
    """Dokumdeki token kullanimi ve model cagrisi sayisi; kullanim bilgisi yoksa None.

    Claude: her tur ayri `result` yazar, turlar toplanir. agy: `result.usage` oturum boyunca
    birikir, bu yuzden oturumun en buyuk degeri alinir; sonuc yazmadan kesilen kosumda adimlar toplanir.
    agy onbellege yazmayi ayri bildirmez, o tur 0 kalir (deger `girdi` icindedir).
    """
    def oku(usage: dict[str, Any], ajan: str) -> list[int]:
        return [int(usage.get(a) or 0) for a in _USAGE_ALANLARI[ajan]]

    claude = [0, 0, 0, 0]
    claude_var = False
    claude_cagri: set[str] = set()
    adimlar: dict[str, list[int]] = {}
    sonuclar: dict[str, list[int]] = {}
    agy_cagri = 0
    for satir in satirlar:
        temiz = satir.lstrip("\ufeff").strip()
        if not temiz.startswith("{"):
            continue
        try:
            ev = json.loads(temiz)
        except json.JSONDecodeError:
            continue
        if ev.get("type") == "assistant" and isinstance(ev.get("message"), dict):
            if ev["message"].get("id"):
                claude_cagri.add(ev["message"]["id"])
        elif ev.get("type") == "result" and isinstance(ev.get("usage"), dict):
            claude_var = True
            claude = [a + b for a, b in zip(claude, oku(ev["usage"], "claude"))]
        elif ev.get("event") in ("step_update", "result"):
            ic = ev.get(ev["event"])
            if not isinstance(ic, dict) or not isinstance(ic.get("usage"), dict):
                continue
            kimlik = str(ic.get("conversation_id") or ev.get("conversation_id") or "")
            deger = oku(ic["usage"], "agy")
            if ev["event"] == "result":
                sonuclar[kimlik] = [max(x) for x in zip(sonuclar.get(kimlik, deger), deger)]
            elif ic.get("state") == "DONE":
                agy_cagri += 1
                adimlar[kimlik] = [a + b for a, b in zip(adimlar.get(kimlik, [0] * 4), deger)]
    if claude_var:
        return {**dict(zip(TOKEN_TURLERI, claude)), "cagri": len(claude_cagri)}
    if not adimlar and not sonuclar:
        return None
    toplam = [0, 0, 0, 0]
    for kimlik in {*adimlar, *sonuclar}:
        toplam = [a + max(b, c) for a, b, c in zip(toplam, adimlar.get(kimlik, [0] * 4), sonuclar.get(kimlik, [0] * 4))]
    return {**dict(zip(TOKEN_TURLERI, toplam)), "cagri": agy_cagri}


def dokum_token(dokum_yolu: Path | str) -> dict[str, int] | None:
    yol = Path(dokum_yolu)
    if not yol.is_file():
        return None
    with yol.open("r", encoding="utf-8", errors="replace") as f:
        return token_topla(f)


def dokum_durumu(dokum_yolu: Path | str) -> dict[str, Any]:
    """Verilen dokum.jsonl dosyasini okuyup kosum tamamlanma durumunu dondurur."""
    yol = Path(dokum_yolu)
    if not yol.is_file():
        return {
            "tamamlandi": None,
            "kesinti": None,
            "izin_reddi": [],
            "limit_sifirlanma": None,
        }
    try:
        with yol.open("r", encoding="utf-8", errors="replace") as f:
            return dokum_durumu_satirlar(f)
    except OSError:
        return {
            "tamamlandi": None,
            "kesinti": None,
            "izin_reddi": [],
            "limit_sifirlanma": None,
        }


def olc(klasor: str | os.PathLike[str]) -> dict[str, Any]:
    """Verilen klasordeki dokuman setini olcer ve ozet sozluk dondurur."""
    kok = Path(klasor)
    if not kok.exists() or not kok.is_dir():
        raise FileNotFoundError(f"Klasor bulunamadi: {kok}")

    dosyalar: list[str] = []
    kodlar_set: set[str] = set()
    basliklar: dict[str, list[str]] = {}
    sayfa: dict[str, list[float]] = {}
    okunamayan: list[str] = []

    for kok_dizin, alt_dizinler, dosya_adlari in os.walk(kok):
        alt_dizinler[:] = sorted(
            d for d in alt_dizinler
            if d not in ATLANACAK_DIZINLER and not d.startswith(".")
        )
        for ad in sorted(dosya_adlari):
            if ad.startswith(("~$", ".")):
                continue
            yol = Path(kok_dizin) / ad
            if yol.suffix.lower() not in BELGE_UZANTILARI:
                continue
            rel = os.path.relpath(yol, kok).replace(os.sep, "/")
            dosyalar.append(rel)

            eslesme = KOD_RE.match(yol.stem)
            kod = eslesme.group(1) if eslesme else None
            if kod:
                kodlar_set.add(kod)

            if yol.suffix.lower() == ".docx":
                try:
                    h1_list, boyut = _docx_incele(yol)
                    if kod:
                        basliklar[kod] = h1_list
                        if boyut is not None:
                            sayfa[kod] = boyut
                except Exception:
                    okunamayan.append(rel)

    dosyalar.sort()
    okunamayan.sort()
    uretim_yapildi = bool(dosyalar)
    tarama_hatasi: str | None = None
    if uretim_yapildi:
        bloker, uyari, tarama_hatasi = _tarama_calistir(kok)
    else:
        bloker, uyari = 0, 0

    durum = dokum_durumu(kok / "dokum.jsonl")

    sonuc: dict[str, Any] = {
        "dosyalar": dosyalar,
        "kodlar": sorted(kodlar_set),
        "basliklar": dict(sorted(basliklar.items())),
        "sayfa": dict(sorted(sayfa.items())),
        "bloker": bloker,
        "uyari": uyari,
        "uretim_yapildi": uretim_yapildi,
        "okunamayan": okunamayan,
        "tamamlandi": durum["tamamlandi"],
        "kesinti": durum["kesinti"],
        "izin_reddi": durum["izin_reddi"],
        "token": dokum_token(kok / "dokum.jsonl"),
    }
    if tarama_hatasi is not None:
        sonuc["tarama_hatasi"] = tarama_hatasi
    return sonuc


def _utf8_cikti() -> None:
    for akis in (sys.stdout, sys.stderr):
        if hasattr(akis, "reconfigure"):
            try:
                akis.reconfigure(encoding="utf-8")
            except Exception:
                pass


def main(argv: list[str] | None = None) -> int:
    _utf8_cikti()

    ap = argparse.ArgumentParser(description="ISO dokuman seti klasorunu olcer.")
    ap.add_argument("klasor", help="Olculecek dokuman seti klasoru")
    ap.add_argument("--json", dest="json_cikti", help="Olcum ciktisini yazilacak JSON dosyasi")
    args = ap.parse_args(argv)

    try:
        sonuc = olc(args.klasor)
    except Exception as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 1

    metin = json.dumps(sonuc, ensure_ascii=False, indent=2)
    if args.json_cikti:
        hedef = Path(args.json_cikti)
        hedef.parent.mkdir(parents=True, exist_ok=True)
        hedef.write_text(metin + "\n", encoding="utf-8")
    else:
        print(metin)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
