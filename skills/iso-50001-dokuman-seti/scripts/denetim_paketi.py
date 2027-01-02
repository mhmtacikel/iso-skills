#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
denetim_paketi.py — Bagimsiz denetim paketi hazirlayici.

Uretilen dokuman seti icin <set>/_denetim/DENETIM_ISTEGI.md dosyasini yazar:
denetci rolu talimati, profil ozeti, set dosya listesi, tarama raporu ve
beklenen cikti bicimi (_denetim/DENETIM_SONUCU.json). Denetciyi (alt ajan veya
ayri oturum) bu dosya yonlendirir; K4 kapisi sonucu kapi.py ile okur.

Kullanim:
    python denetim_paketi.py hazirla <set_klasoru> --profil <proje_profili.json>

Cikis kodlari:
    0  paket yazildi
    2  girdi hatasi (profil gecersiz/okunamadi, set klasoru yok) — "HATA: ..."
    1  kullanim hatasi
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import sys
from typing import Any

_BU_KLASOR = os.path.dirname(os.path.abspath(__file__))
if _BU_KLASOR not in sys.path:
    sys.path.insert(0, _BU_KLASOR)

import hafiza  # noqa: E402
import madde_matrisi  # noqa: E402
import surec  # noqa: E402
import tutarlilik_tarama  # noqa: E402

DENETIM_KLASORU = "_denetim"
ISTEK_DOSYASI = "DENETIM_ISTEGI.md"
SONUC_DOSYASI = "DENETIM_SONUCU.json"
DENETCI_REHBERI = "references/denetci-rehberi.md"

BLOKER_SATIR_SINIRI = 200
UYARI_SATIR_SINIRI = 50

_SONUC_ORNEGI = {
    "karar": "GECTI",
    "denetci": "alt-ajan",
    "tarih": "2026-12-05",
    "sert_ret": [],
    "bulgular": [],
    "asama1": [
        {
            "madde": "ISO/IEC 27001:2022 madde 5.2 — Politika",
            "sonuc": "E",
            "not": "YS-BG-PL-01 karşılıyor",
        },
        {
            "madde": "ISO/IEC 27001:2022 madde 6.1.3 — Uygulanabilirlik Beyanı",
            "sonuc": "E",
            "not": "YS-LS-03 sette mevcut",
        },
    ],
    "asama2": [
        {
            "madde": "Madde izlenebilirliği",
            "sonuc": "E",
            "not": "Standart maddeleri ve kontroller ilgili doküman ve kayıt formlarına çift yönlü bağlı",
        },
        {
            "madde": "Firma özgüllüğü",
            "sonuc": "E",
            "not": "Roller, sistemler ve lokasyonlar profildeki değerlerle uyumlu",
        },
        {
            "madde": "İç tutarlılık",
            "sonuc": "E",
            "not": "Unvan, tarih, sıklık ve doküman kodları arasında çelişki yok",
        },
        {
            "madde": "Ölçülebilirlik ve terim",
            "sonuc": "E",
            "not": "Ölçülemez ifade yok; tüm hedefler sayısal, Türkçe terimler tutarlı",
        },
        {
            "madde": "Uygulanabilirlik ve ölçek",
            "sonuc": "E",
            "not": "Doküman sayısı ve onay kademeleri profil ölçeğiyle uyumlu",
        },
        {
            "madde": "Dürüstlük",
            "sonuc": "E",
            "not": "Sahte kayıt yok; örnek satırlar [ÖRNEK], müşteri boşlukları açıklamalı [DOLDURULACAK] etiketli",
        },
    ],
}


def _dosya_listesi(set_klasoru: str) -> list[str]:
    """Setteki dosyalarin goreli yollari ('/' ayracli, sirali); _denetim/ haric."""
    sonuc: list[str] = []
    for kok, dizinler, dosyalar in os.walk(set_klasoru):
        dizinler[:] = sorted(
            d for d in dizinler
            if d != DENETIM_KLASORU
            and not d.startswith(".")
            and d != "__pycache__"
            and "_to_delete" not in d
        )
        for dosya in sorted(dosyalar):
            if dosya.startswith((".", "~$")):
                continue
            goreli = os.path.relpath(os.path.join(kok, dosya), set_klasoru)
            sonuc.append(goreli.replace(os.sep, "/"))
    return sorted(sonuc)


def _metin(deger: Any, varsayilan: str = "—") -> str:
    if isinstance(deger, str) and deger.strip():
        return " ".join(deger.split()) if "\n" not in deger.strip() else deger.strip()
    return varsayilan


def _profil_ozeti(profil: dict[str, Any]) -> list[str]:
    firma = profil.get("firma") if isinstance(profil.get("firma"), dict) else {}
    kapsam = profil.get("kapsam") if isinstance(profil.get("kapsam"), dict) else {}

    try:
        olcek = hafiza.olcek_hesapla(profil)
    except ValueError:
        olcek = "—"

    satirlar = [
        f"- **Unvan:** {_metin(firma.get('unvan'))}",
        f"- **Ölçek:** {olcek}",
        f"- **Kapsam onay tarihi:** {_metin(kapsam.get('onay_tarihi'))}",
        "- **Standartlar:**",
    ]
    standartlar = profil.get("standartlar")
    gorulen = False
    if isinstance(standartlar, list):
        for st in standartlar:
            if isinstance(st, dict):
                kod = _metin(st.get("kod"))
                surum = _metin(st.get("surum"), "")
                durum = _metin(st.get("durum"), "")
                ek = ", ".join(x for x in (f"sürüm {surum}" if surum else "", durum) if x)
                satirlar.append(f"  - {kod}" + (f" ({ek})" if ek else ""))
                gorulen = True
    if not gorulen:
        satirlar.append("  - —")

    kapsam_metni = hafiza.profil_kapsam_metni(profil)
    satirlar.append("")
    satirlar.append("**Kapsam metni (profildeki haliyle):**")
    satirlar.append("")
    if kapsam_metni:
        satirlar.extend("> " + s if s.strip() else ">" for s in kapsam_metni.strip().splitlines())
    else:
        satirlar.append("> (boş)")
    return satirlar


def _madde_ozeti(profil: dict[str, Any], proje_koku: str) -> list[str]:
    """Standart basina madde durumu sayilari ve karsiliksiz maddeler."""
    s = ["", "**Madde karşılama özeti (`YS-LS-03` ile aynı kaynak):**", ""]
    if not profil.get("surecler"):
        return [*s, "Süreç kaydı yok; madde karşılaması otomatik denetlenmedi."]
    try:
        matris = madde_matrisi.matris_kur(profil, surec.surecleri_yukle(proje_koku, profil))
    except ValueError as exc:
        return [*s, "Matris kurulamadı:", *(f"- {x}" for x in str(exc).splitlines())]
    s += ["| Standart | " + " | ".join(madde_matrisi.DURUMLAR) + " |", "|---" * (len(madde_matrisi.DURUMLAR) + 1) + "|"]
    for std in dict.fromkeys(x["standart"] for x in matris):
        durumlar = [x["durum"] for x in matris if x["standart"] == std]
        s.append(f"| {std} | " + " | ".join(str(durumlar.count(d)) for d in madde_matrisi.DURUMLAR) + " |")
    return [*s, "", *(f"- {x}" for x in madde_matrisi.karsiliksizlar(matris))]


def _tarama_ozeti(sonuc: dict[str, Any]) -> list[str]:
    bloker = sonuc.get("bloker", {})
    uyari = sonuc.get("uyari", {})
    bloker_n = sum(len(v) for v in bloker.values())
    uyari_n = sum(len(v) for v in uyari.values())

    satirlar = [
        (f"Taranan dosya: {sonuc.get('dosya_sayisi', 0)} "
         f"(kodlu {sonuc.get('kodlu', 0)}, yol gösterici {sonuc.get('yol_gosterici', 0)})"),
        f"**Bloker: {bloker_n}**, Uyarı: {uyari_n}",
    ]

    sira = getattr(tutarlilik_tarama, "_kategori_sira", str)
    if bloker:
        satirlar.append("")
        satirlar.append("### Bloker satırları (teslim engeli)")
        for kategori in sorted(bloker, key=sira):
            kayitlar = bloker[kategori]
            satirlar.append("")
            satirlar.append(f"**{kategori} — {len(kayitlar)}**")
            satirlar.extend(f"- {x}" for x in kayitlar[:BLOKER_SATIR_SINIRI])
            if len(kayitlar) > BLOKER_SATIR_SINIRI:
                satirlar.append(f"- … (+{len(kayitlar) - BLOKER_SATIR_SINIRI} satır daha)")
    else:
        satirlar.append("")
        satirlar.append("Bloker bulgusu yok.")

    if uyari:
        satirlar.append("")
        satirlar.append("### Uyarılar")
        for kategori in sorted(uyari, key=sira):
            kayitlar = uyari[kategori]
            satirlar.append("")
            satirlar.append(f"**{kategori} — {len(kayitlar)}**")
            satirlar.extend(f"- {x}" for x in kayitlar[:UYARI_SATIR_SINIRI])
            if len(kayitlar) > UYARI_SATIR_SINIRI:
                satirlar.append(f"- … (+{len(kayitlar) - UYARI_SATIR_SINIRI} satır daha)")

    bosluk = sonuc.get("bosluk", {})
    if bosluk:
        satirlar.append("")
        satirlar.append("### Etiket sayımı (kapatılması gereken boşluklar)")
        satirlar.append("")
        satirlar.append("| Dosya | Etiketler |")
        satirlar.append("|---|---|")
        for rel, d in sorted(bosluk.items()):
            satirlar.append(f"| {rel} | " + ", ".join(f"{k}: {v}" for k, v in d.items()) + " |")
    return satirlar


def istek_metni(
    set_klasoru: str,
    profil: dict[str, Any],
    sonuc: dict[str, Any],
    dosyalar: list[str],
    proje_koku: str = ".",
) -> str:
    ad = os.path.basename(os.path.abspath(set_klasoru))
    s: list[str] = [
        "# Bağımsız Denetim İsteği",
        "",
        f"Denetlenecek set: `{ad}`",
        "",
        "## 1. Rolünüz",
        "",
        "Siz bu setin yazarı değil, **bağımsız iç denetçisisiniz**. Seti üreten oturumun "
        "bağlamını, niyetini veya açıklamalarını bilmiyorsunuz; yalnız bu klasördeki "
        "dosyalara ve aşağıdaki profil özetine bakarak karar verirsiniz. "
        "Setteki hiçbir dosyayı **değiştirmeyin**; yalnız `_denetim/DENETIM_SONUCU.json` yazın.",
        "",
        f"Ayrıntılı yöntem, madde listesi ve rubrik için `{DENETCI_REHBERI}` dosyasına bakın; "
        "o dosyadaki kurallar bu isteğin ayrıntısıdır.",
        "",
        "Denetim **iki aşamada** yapılır. **Likert puanlama (1–5) kullanılmaz**; her iki "
        "aşamada da her madde **ikili (`E` = Evet / Karşılanıyor, `H` = Hayır / Karşılanmıyor)** "
        "olarak değerlendirilir ve kısa somut kanıt/bulgu notu yazılır:",
        "",
        "1. **Aşama 1 — Şartname uyumu:** Profildeki her standardın zorunlu madde ve "
        "dokümante bilgi gereklerinin sette somut karşılığı var mı? Her madde için `E` "
        "veya `H` yazın ve kısa bir gerekçe ekleyin.",
        "   Durumu `Planlandı` olan yeni sistemde belge, form, sorumlu ve takvim aranır; henüz yapılmamış "
        "tetkik, toplantı veya ölçümün boş formu `H` nedeni değildir. Excel'de formülün sonucu metin dökümünde "
        "boş görünür; önce hücredeki formüle bakın.",
        "2. **Aşama 2 — Kalite rubriği (altı boyut, ikili `E`/`H`):** Aşağıdaki altı "
        "boyutun her biri için `E` veya `H` ve somut kanıt/bulgu notu yazın (puan verilmez):",
        "   - **Madde izlenebilirliği** (standart maddeleri/kontroller ↔ doküman ve kayıt formları çift yönlü bağlı; risk–SoA kopukluğu yok)",
        "   - **Firma özgüllüğü** (anlatılar profildeki somut rol, sistem, lokasyon ve sektöre dayanıyor; `17 Jenerik bolum` uyarıları incelenmiş)",
        "   - **İç tutarlılık** (unvan, rol adları, tarihler, sıklıklar ve çapraz referans verilen doküman kodları çelişmiyor)",
        "   - **Ölçülebilirlik ve terim** (ölçülemez ifade yok, hedefler sayısal/periyotlu; Türkçe büyük harf K1, Türkçe terim K3 ve güncel sürüm/mevzuat doğru)",
        "   - **Uygulanabilirlik ve ölçek** (doküman sayısı ve onay kademeleri profil ölçeğiyle orantılı; olmayan birim/yazılım varsayılmamış; gerekirse telafi edici kontrol var)",
        "   - **Dürüstlük** (sahte kayıt yok; örnek satırlar `[ÖRNEK]`, müşteri boşlukları açıklamalı `[DOLDURULACAK]` etiketli; `OKUBENI.md` işletim takvimi açık)",
        "",
        "**Sert ret listesi:** Aşağıdakilerden herhangi biri varsa dosya/kanıt referansıyla "
        "`sert_ret` listesine yazın ve kararı zorunlu olarak `KALDI` verin:",
        "",
        "1. **Sahte kayıt:** Gerçekleşmemiş iç tetkik, YGG, DÖF, olay, eğitim katılım veya tatbikat faaliyetinin `[ÖRNEK]` etiketi olmadan geçmiş tarihli, tamamlanmış veya imzalı sunulması.",
        "2. **Kapsam uyuşmazlığı:** Profildeki onaylı kapsam beyanının El Kitabı, Kapsam dokümanı, Politika veya Uygulanabilirlik Beyanında sapması ya da lokasyon/faaliyet/başvuru bilgileriyle çelişmesi.",
        "3. **Madde 4–10 hariç tutma:** Annex SL Madde 4–10'dan herhangi bir şartın hariç tutulması (ISO 9001'de 4.3 uyarınca gerekçesiyle uygulanamaz belirlenen şartlar hariç — tipik olarak 8.3, 7.1.5.2, 8.5.3; gerekçesiz Ek A / kontrol hariç tutması dahil).",
        "4. **Kırık çapraz referans veya hayali varlık:** Sette bulunmayan doküman koduna atıf, başka firmaya ait unvan/veri sızıntısı ya da kuruluşta bulunmayan birim/yazılım üzerine kurulu süreç.",
        "5. **Kapatılmamış teyitsiz OSINT veya kişisel veri sızıntısı:** Kapatılmamış `[TEYİT GEREKLİ]` etiketi veya gerçek kişi verisi kalıbı (TCKN, IBAN, kişisel GSM).",
        "6. **Eski standart sürümü, mülga mevzuat veya bozuk Excel formülü:** Yürürlükten kalkmış standart sürümü/kontrol numarası atfı (`27001:2013`, `OHSAS 18001`, eski `A.10–A.18`) ya da Excel'de `#REF!` / var olmayan sayfa başvurusu.",
        "7. **Çözümlenmemiş şablon yer tutucusu:** Üretilen dosyada kalan `{{...}}`, `<...>` veya açıklamasız çıplak `[DOLDURULACAK]` etiketleri sert rettir. Buna karşılık `OKUBENI.md` içinde izlenen açıklamalı `[DOLDURULACAK] <ne istendiği>` ve `[DOLDURULACAK: <ne istendiği>]` müşteri boşlukları sert ret değildir.",
        "",
        "**Karar kuralı:** Aşama 1'de tek bir `H` varsa veya `sert_ret` boş değilse karar "
        "`GECTI` olamaz. Aşama 2'deki her `H` için bulgular önemiyle `bulgular` listesine yazılır; "
        "`yuksek` bulgu varsa karar `KALDI` olur, `orta` ve `dusuk` bulgular danışman kararına bırakılır.",
        "",
        "## 2. Profil özeti",
        "",
    ]
    s.extend(_profil_ozeti(profil))
    s.extend(_madde_ozeti(profil, proje_koku))
    s.extend([
        "",
        f"## 3. Set dosya listesi ({len(dosyalar)} dosya)",
        "",
    ])
    if dosyalar:
        s.extend(f"- `{d}`" for d in dosyalar)
    else:
        s.append("(dosya yok)")
    s.extend([
        "",
        "## 4. Tutarlılık taraması raporu",
        "",
    ])
    s.extend(_tarama_ozeti(sonuc))
    s.extend([
        "",
        "## 5. Beklenen çıktı",
        "",
        f"`{DENETIM_KLASORU}/{SONUC_DOSYASI}` dosyasını UTF-8 JSON olarak yazın. Alanlar:",
        "",
        "- `karar`: `\"GECTI\"` veya `\"KALDI\"`",
        "- `denetci`: zorunlu; `\"alt-ajan\"` veya `\"ayri-oturum\"`",
        "- `asama1`: liste (`GECTI` için en az 1 öğe); her öğe `{\"madde\", \"sonuc\": \"E\"|\"H\", \"not\"}`",
        "- `asama2`: liste (`GECTI` için en az 1 öğe; altı ikili boyut); her öğe `{\"madde\", \"sonuc\": \"E\"|\"H\", \"not\"}` (Likert/puan alanı kullanılmaz)",
        "- `sert_ret`: metin listesi (yoksa `[]`)",
        "- `bulgular`: liste (yoksa `[]`); her öğe `{\"no\", \"onem\": \"yuksek\"|\"orta\"|\"dusuk\", \"konu\"}`",
        "- `tarih`: zorunlu denetim tarihi (`YYYY-AA-GG`)",
        "",
        "Örnek:",
        "",
        "```json",
        json.dumps(_SONUC_ORNEGI, ensure_ascii=False, indent=2),
        "```",
        "",
        "Bu dosya yazılmadan, `karar` `GECTI` olmadan, `sert_ret` boş olmadan veya "
        "tarama blokeri sıfırlanmadan K4 kapısı geçilmez "
        "(`kapi.py K4 --profil <profil> --set <set>`).",
        "",
    ])
    return "\n".join(s)


def hazirla(set_klasoru: str | os.PathLike[str], profil_yolu: str | os.PathLike[str]) -> str:
    """<set>/_denetim/DENETIM_ISTEGI.md dosyasini yazar ve yolunu doner.

    Onceki turdan kalan _denetim/DENETIM_SONUCU.json varsa
    DENETIM_SONUCU.eski-<zaman>.json olarak arsivler.
    Set klasoru yoksa FileNotFoundError, profil okunamaz/gecersizse ValueError.
    """
    klasor = os.fspath(set_klasoru)
    if not os.path.isdir(klasor):
        raise FileNotFoundError(f"Set klasörü bulunamadı: {klasor}")

    try:
        profil = hafiza.profil_oku(profil_yolu)
    except (OSError, ValueError) as exc:
        raise ValueError(f"Profil okunamadı: {exc}") from exc
    hatalar = hafiza.profil_dogrula(profil)
    if hatalar:
        raise ValueError("Profil geçersiz: " + "; ".join(hatalar))

    sozluk = tutarlilik_tarama.profilden_sozluk(profil)
    sonuc = tutarlilik_tarama.tara(klasor, sozluk)
    dosyalar = _dosya_listesi(klasor)

    metin = istek_metni(klasor, profil, sonuc, dosyalar, hafiza.proje_koku(profil_yolu))

    hedef_klasor = os.path.join(klasor, DENETIM_KLASORU)
    os.makedirs(hedef_klasor, exist_ok=True)
    sonuc_yolu = os.path.join(hedef_klasor, SONUC_DOSYASI)
    if os.path.isfile(sonuc_yolu):
        zaman = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        arsiv = os.path.join(hedef_klasor, f"DENETIM_SONUCU.eski-{zaman}.json")
        sayac = 1
        while os.path.exists(arsiv):
            arsiv = os.path.join(hedef_klasor, f"DENETIM_SONUCU.eski-{zaman}-{sayac}.json")
            sayac += 1
        os.replace(sonuc_yolu, arsiv)
    hedef = os.path.join(hedef_klasor, ISTEK_DOSYASI)
    with open(hedef, "w", encoding="utf-8", newline="\n") as f:
        f.write(metin)
    return hedef


def _utf8_konsol() -> None:
    for akis in (sys.stdout, sys.stderr):
        if hasattr(akis, "reconfigure"):
            try:
                akis.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


class _ArgParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        print(f"HATA: {message}", file=sys.stderr)
        raise SystemExit(1)


def _arg_parser() -> _ArgParser:
    ap = _ArgParser(prog="denetim_paketi.py", description="Bağımsız denetim paketi hazırlayıcı")
    alt = ap.add_subparsers(dest="komut", required=True)
    p = alt.add_parser("hazirla", help="<set>/_denetim/DENETIM_ISTEGI.md dosyasını yazar")
    p.add_argument("set_klasoru", help="Üretilen doküman seti klasörü")
    p.add_argument("--profil", required=True, help="proje_profili.json yolu")
    return ap


def main(argv: list[str] | None = None) -> int:
    _utf8_konsol()
    try:
        a = _arg_parser().parse_args(argv)
        if a.komut == "hazirla":
            print(hazirla(a.set_klasoru, a.profil))
            return 0
        print(f"HATA: Bilinmeyen komut: {a.komut}", file=sys.stderr)
        return 1
    except SystemExit:
        raise
    except FileNotFoundError as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 2
    except ValueError as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"HATA: Dosya hatası: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:
        print(f"HATA: Beklenmeyen hata: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
