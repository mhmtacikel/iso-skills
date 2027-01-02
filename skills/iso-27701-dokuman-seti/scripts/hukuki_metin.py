#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
hukuki_metin.py — KVKK hukuki metinlerini isleme envanterinden ve hazir hukumlerden uretir.

Amac, veri, hukuki sebep, alici, saklama ve toplama bilgisi YS-KV-LS-01'den; yurt disi aktarim
YS-KV-LS-04'ten gelir. Ajan metin yazmaz, yalniz 00_HAFIZA/hukuki_cevaplar.json dosyasini doldurur.

Kullanim:
    python hukuki_metin.py liste   --profil <proje_profili.json>
        Uretilebilecek metinleri, kodlarini ve karsiladiklari kontrolleri basar.

    python hukuki_metin.py alanlar --profil <proje_profili.json> --envanter <YS-KV-LS-01….xlsx>
        Cevap dosyasinin bicimini ve eksik alanlari basar.

    python hukuki_metin.py uret    --profil <proje_profili.json> --envanter <YS-KV-LS-01….xlsx>
                                   [--aktarim <YS-KV-LS-04….xlsx>] --cikti <klasor> [--hangi KOD,KOD]

    python hukuki_metin.py kontrol <dosya.docx> [<dosya.docx> ...]
        Elle yazilmis veya degistirilmis metinde eski ve hukuka aykiri kaliplari arar.

Cikis kodlari: 0 tamam; 2 hata var, dosya yazilmadi; 1 kullanim hatasi.
Uretilen her metin taslaktir; kullanilmadan once hukukcu inceler.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Any, Sequence

_BU_KLASOR = os.path.dirname(os.path.abspath(__file__))
if _BU_KLASOR not in sys.path:
    sys.path.insert(0, _BU_KLASOR)

import form_doldur  # noqa: E402
import hafiza  # noqa: E402
import ys_kimlik  # noqa: E402
from tutarlilik_tarama import hukuki_metin_hatalari as metin_hatalari  # noqa: E402
from ys_docx import Kimlik, standart_belge, tr_lower, tr_upper  # noqa: E402

METIN_KLASORU = os.path.join(_BU_KLASOR, "..", "assets", "hukuki_metinler")
CEVAP_DOSYASI = "hukuki_cevaplar.json"
_HARFLER = "abcçdefgğhıijklmnoöprsştuüvyz"
_ILETISIM = {"mersis": "MERSİS No", "adres": "Adres", "telefon": "Telefon", "eposta": "E-posta", "kep": "KEP",
             "web": "İnternet sitesi"}
_SEBEP_RE = re.compile(r"m\.?\s*(5/1|5/2-[a-fç]|6/3-[a-gç])(?![\w/-])", re.IGNORECASE)
_RIZA = {"m.5/1", "m.6/3-a"}
_ACIK_AMAC_RE = re.compile(r"benzeri|\bvb\b|\bvs\b|gibi amaç|diğer amaç|ileride|ve sair|her türlü", re.IGNORECASE)
_BIYOMETRIK_RE = re.compile(r"biyometrik|parmak izi|yüz tanıma|avuç içi|iris|retina", re.IGNORECASE)
_MESAI_RE = re.compile(r"mesai|puantaj|devam takib|çalışma süre", re.IGNORECASE)
_DENETIM_RE = re.compile(r"(?:e-?posta|yazışma|mesajlaşma|iletişim kanal|iletişim araç|internet kullanım)[^.;]{0,60}(?:denet|izle|gözet)"
                         r"|(?:denet|izle|gözet)[^.;]{0,60}(?:e-?posta|yazışma|mesajlaşma|iletişim kanal|internet kullanım)", re.IGNORECASE)
_BEKLIYOR_RE = re.compile(r"\[(?:DOLDURULACAK|TEYİT)")
_BOS_DEGER = {"", "yok", "-", "—"}


class MetinHatasi(ValueError):
    def __init__(self, hatalar: list[str]):
        super().__init__("\n".join(hatalar))
        self.hatalar = hatalar


# ------------------------------------------------------------------ okuma
def katalog() -> dict[str, Any]:
    with open(os.path.join(METIN_KLASORU, "katalog.json"), encoding="utf-8") as fh:
        return json.load(fh)


def _sayfa_oku(yol: str, sayfa: str, anahtar: str) -> list[dict[str, str]]:
    from openpyxl import load_workbook
    wb = load_workbook(yol, data_only=True)
    if sayfa not in wb.sheetnames:
        raise ValueError(f"{os.path.basename(yol)}: '{sayfa}' sayfası yok")
    bulunan = form_doldur.baslik_bul(wb[sayfa], [anahtar, "Durum", "İF No"])
    if not bulunan:
        raise ValueError(f"{os.path.basename(yol)}: '{sayfa}' sayfasında '{anahtar}' sütunu yok")
    satirlar = [{b: "" if v is None else str(v).strip() for b, v in s.items()}
                for _, s in form_doldur.oku(wb[sayfa], bulunan[0])]
    return [s for s in satirlar if s.get(anahtar) and not s[anahtar].startswith("ÖRNEK")]


def envanter_oku(yol: str) -> list[dict[str, str]]:
    return _sayfa_oku(yol, "İşleme Envanteri", "İF No")


def aktarim_oku(yol: str) -> list[dict[str, str]]:
    return _sayfa_oku(yol, "Yurt Dışı Aktarım", "Aktarım No")


# ------------------------------------------------------------------ yardimci
def parcala(metin: Any) -> list[str]:
    """Hucredeki liste: ';' veya satir sonu ayirir; ikisi de yoksa parantez disindaki virgul."""
    m = str(metin or "")
    ayrac = r"[;\n]" if re.search(r"[;\n]", m) else r",(?![^()]*\))"
    return [p.strip() for p in re.split(ayrac, m) if p.strip()]


def bent_harfi(i: int) -> str:
    return _HARFLER[i]


def _sebepler(satir: dict[str, str]) -> list[str]:
    return list(dict.fromkeys("m." + tr_lower(m) for m in _SEBEP_RE.findall(satir.get("Hukuki Sebep") or "")))


def riza_mi(satir: dict[str, str]) -> bool:
    return bool(_RIZA & set(_sebepler(satir)))


def _dolu(deger: Any) -> bool:
    return tr_lower(str(deger or "").strip()) not in _BOS_DEGER


def _yururlukte(s: dict[str, str]) -> bool:
    return s.get("Durum") not in ("Sonlandırıldı", "Planlanan")


def _sorumlu_satirlari(envanter: Sequence[dict[str, str]]) -> list[dict[str, str]]:
    """Kurulusun veri sorumlusu oldugu, yururlukteki faaliyetler. Musteri adina islenen veri girmez."""
    return [s for s in envanter if s.get("Kuruluşun Rolü") != "Veri işleyen" and _yururlukte(s)]


def _aktarimlar(satirlar: Sequence[dict[str, str]], aktarim: Sequence[dict[str, str]]) -> list[dict[str, str]]:
    nolar = {s["İF No"] for s in satirlar if s.get("Yurt Dışına Aktarım") == "Var"}
    return [a for a in aktarim if nolar & set(parcala(a.get("İF No"))) and a.get("Durum") not in ("Sonlandırıldı", "Planlanan")]


def _tarih_tr(tarih: str) -> str:
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", tarih or "")
    return f"{m[3]}.{m[2]}.{m[1]}" if m else tarih


def dosya_kodu(yol: str | os.PathLike[str]) -> str:
    return os.path.basename(os.fspath(yol)).split(" ", 1)[0]


# ------------------------------------------------------------------ metin listesi
def metinler(cevap: dict[str, Any], envanter: Sequence[dict[str, str]]) -> dict[str, dict[str, Any]]:
    """{kod: kayit} — bu firmada uretilecek metinler; kayittaki 'satirlar' metne giren faaliyetlerdir."""
    sorumlu, kat = _sorumlu_satirlari(envanter), katalog()["metinler"]
    ekler: dict[str, list[str]] = cevap.get("ek_aydinlatmalar") or {}
    ek_kodu = {no: kod for kod, nolar in ekler.items() for no in nolar}
    sonuc: dict[str, dict[str, Any]] = {}
    for kod, k in kat.items():
        if k.get("her"):
            for i, taraf in enumerate(cevap.get(k["her"]) or [], 1):
                nolar = taraf.get("faaliyetler") or []
                sonuc[f"{kod}-{i:02d}"] = {**k, "taraf": taraf, "satirlar": [s for s in envanter if s["İF No"] in nolar]}
        elif k["tur"] == "aydinlatma":
            if k.get("ek"):
                satirlar = [s for s in sorumlu if ek_kodu.get(s["İF No"]) == kod]
            else:
                grupta = [s for s in sorumlu if set(k["gruplar"]) & set(parcala(s.get("İlgili Kişi Grubu")))]
                satirlar = [s for s in grupta if s["İF No"] not in ek_kodu]
                k = {**k, "ek_metinler": list(dict.fromkeys(ek_kodu[s["İF No"]] for s in grupta if s["İF No"] in ek_kodu))}
            if satirlar:
                sonuc[kod] = {**k, "satirlar": satirlar}
        elif k["tur"] == "riza":
            for a_kod, a in list(sonuc.items()):
                rizali = [s for s in a["satirlar"] if riza_mi(s)]
                if a["tur"] == "aydinlatma" and rizali:       # riza dayanagi yoksa riza metni de yoktur
                    sonuc[a_kod.replace("FR-01", "FR-02")] = {
                        **k, "ad": a["ad"].replace("Aydınlatma", "Açık Rıza"), "aydinlatma": a_kod,
                        "aydinlatma_adi": a["ad"], "satirlar": rizali, "cevrimici": a.get("cevrimici", False)}
        elif not k.get("istege") or kod in (cevap.get("istege_bagli") or []):
            sonuc[kod] = {**k, "satirlar": []}
    return sonuc


def _secilen(cevap: dict[str, Any], envanter: Sequence[dict[str, str]],
             hangi: Sequence[str] | None) -> tuple[dict[str, dict[str, Any]], list[str]]:
    hepsi = metinler(cevap, envanter)
    if hangi is None:
        return hepsi, []
    return {k: hepsi[k] for k in hangi if k in hepsi}, [
        f"{k}: bu firmada üretilecek metinler arasında yok (olanlar: {', '.join(hepsi) or 'yok'})"
        for k in hangi if k not in hepsi]


# ------------------------------------------------------------------ kontrol
def _satir_hatalari(s: dict[str, str], aktarim: Sequence[dict[str, str]]) -> list[str]:
    hata: list[str] = []
    sebep, metin = _sebepler(s), (s.get("Hukuki Sebep") or "").strip()
    isleyen = s.get("Kuruluşun Rolü") == "Veri işleyen"      # hukuki sebebi musteri belirler
    genel, ozel = [x for x in sebep if x.startswith("m.5")], [x for x in sebep if x.startswith("m.6")]
    if isleyen:
        pass
    elif not metin or _BEKLIYOR_RE.search(metin):
        hata.append("hukuki sebep boş")
    elif not sebep:
        hata.append(f"hukuki sebep '{metin}' bent göstermiyor; örnek: m.5/2-c")
    if len(genel) > 2 or len(ozel) > 2:
        hata.append(f"toplu dayanak yazılmış ({', '.join(sebep)}); gerçekten dayanılan şartı bırakın")
    if _RIZA & set(sebep) and set(sebep) - _RIZA:
        hata.append("açık rıza başka bir hukuki sebeple aynı satırda; rıza gerektiren işlemeyi ayrı faaliyet yapın")
    if s.get("Özel Nitelikli Var mı") == "Var" and not ozel and not isleyen:
        hata.append("özel nitelikli veri var, KVKK m.6/3 bendi yazılmamış")
    if ozel and s.get("Özel Nitelikli Var mı") != "Var":
        hata.append("m.6/3 dayanağı yazılmış, 'Özel Nitelikli Var mı' Var değil")
    if m := _ACIK_AMAC_RE.search(s.get("İşleme Amacı") or ""):
        hata.append(f"işleme amacı ucu açık ('{m.group()}'); amaçları tek tek yazın")
    for alan in ("İşleme Amacı", "Veri Kategorileri", "Toplama Yöntemi", "Saklama Süresi", "Alıcı Grubu"):
        if not (s.get(alan) or "").strip() or _BEKLIYOR_RE.search(s[alan]):
            hata.append(f"{alan} boş")
    hata += [f"veri kategorisi '{v}' altındaki veriler açıkça yazılmamış; örnek: Kimlik (ad, soyad)"
             for v in parcala(s.get("Veri Kategorileri")) if "(" not in v]
    anlatim = " ".join(s.get(a) or "" for a in ("Faaliyet Adı", "İşleme Amacı", "Toplama Yöntemi"))
    biyometrik = _BIYOMETRIK_RE.search(f"{s.get('Veri Kategorileri') or ''} {anlatim}")
    if biyometrik and _MESAI_RE.search(anlatim):
        hata.append("mesai takibi için biyometrik veri işlenemez, açık rıza da yetmez (2026/921 sayılı ilke kararı); "
                    "kart, PIN veya imza çizelgesi kullanın")
    elif biyometrik:
        hata.append("biyometrik veri için hazır metin üretilmez; önce ölçülülük değerlendirmesi ve hukuk görüşü alın")
    if s.get("Yurt Dışına Aktarım") == "Var":
        kayitlar = _aktarimlar([s], aktarim)
        if not kayitlar:
            hata.append("yurt dışına aktarım var, YS-KV-LS-04'te ülkesi ve KVKK m.9 dayanağı yok")
        for a in kayitlar:
            dayanak = a.get("Hukuki Dayanak (m.9)") or ""
            if not dayanak or _BEKLIYOR_RE.search(dayanak):
                hata.append(f"{a['Aktarım No']}: KVKK m.9 dayanağı boş")
            elif dayanak == "İstisnai hâl" and a.get("Aktarım Sıklığı") in ("Sürekli", "Periyodik"):
                hata.append(f"{a['Aktarım No']}: m.9/6 yalnız arızi aktarımda kullanılır, aktarım "
                            f"{tr_lower(a['Aktarım Sıklığı'])} görünüyor")
            hata += [f"{a['Aktarım No']}: {alan} boş" for alan in ("Alıcı Ülke", "Aktarım Amacı") if not a.get(alan)]
    return [f"{s['İF No']}: {h}" for h in hata]


def hatalar(profil: dict[str, Any], cevap: dict[str, Any], envanter: Sequence[dict[str, str]],
            aktarim: Sequence[dict[str, str]], hangi: Sequence[str] | None = None) -> list[str]:
    """Uretimi durduran nedenler; bos liste = uretilebilir."""
    secilen, sonuc = _secilen(cevap, envanter, hangi)
    if not secilen and not sonuc:
        return ["envanterde metin üretilecek faaliyet yok"]
    unvanlar = {r.get("unvan") for r in profil.get("roller") or []}
    for alan in ("hazirlayan", "onaylayan"):
        if cevap.get(alan) not in unvanlar:
            sonuc.append(f"{alan}: '{cevap.get(alan) or ''}' profildeki unvanlardan değil")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(cevap.get("tarih") or "")):
        sonuc.append("tarih: YYYY-AA-GG biçiminde olmalı")
    iletisim = cevap.get("iletisim") or {}
    sonuc += [f"iletisim.{a}: boş" for a in ("adres", "eposta") if not iletisim.get(a)]
    bilinen_ek = {k for k, v in katalog()["metinler"].items() if v.get("ek")}
    sorumlu = {s["İF No"] for s in _sorumlu_satirlari(envanter)}
    for kod, nolar in (cevap.get("ek_aydinlatmalar") or {}).items():
        if kod not in bilinen_ek:
            sonuc.append(f"ek_aydinlatmalar.{kod}: kullanılabilecek kodlar {', '.join(sorted(bilinen_ek))}")
        if yok := [n for n in nolar if n not in sorumlu]:
            sonuc.append(f"ek_aydinlatmalar.{kod}: veri sorumlusu olunan, yürürlükteki faaliyet değil ({', '.join(yok)})")
    istege = {k for k, v in katalog()["metinler"].items() if v.get("istege")}
    sonuc += [f"istege_bagli: {k} seçilemez; seçenekler {', '.join(sorted(istege))}"
              for k in cevap.get("istege_bagli") or [] if k not in istege]
    gorulen: dict[str, None] = {}
    for kod, k in secilen.items():
        satirlar = k["satirlar"]
        gorulen.update(dict.fromkeys(h for s in satirlar for h in _satir_hatalari(s, aktarim)))
        if k["tur"] == "aydinlatma":
            sonuc += [f"aktarim_amaci.{s['İF No']}.{a}: bu alıcıya verinin neden aktarıldığı yazılmamış (KVKK m.10/1-c)"
                      for s in satirlar for a in _alicilar(s) if not _aktarim_amaci(cevap, s, a)]
            sonuc += [f"{s['İF No']}: ortak veri sorumlusu olan kuruluş Alıcı Grubu'nda görünmüyor"
                      for s in satirlar if s.get("Kuruluşun Rolü") == "Ortak veri sorumlusu" and not _alicilar(s)]
            if (cevap.get("toplama_bicimi") or {}).get(kod) not in katalog()["toplama_bicimi"]:
                sonuc.append(f"toplama_bicimi.{kod}: {', '.join(katalog()['toplama_bicimi'])} değerlerinden biri olmalı")
            sonuc += _ozel_hatalar(kod, k, cevap)
            sonuc += [f"mesru_menfaat.{s['İF No']}: gözetilen menfaat ve kişiyi koruyan sınır yazılmamış"
                      for s in satirlar if "m.5/2-f" in _sebepler(s)
                      and not (cevap.get("mesru_menfaat") or {}).get(s["İF No"])]
        elif k["tur"] == "riza":
            sonuc += [f"riza_sonucu.{s['İF No']}: rıza verilmezse ne olacağı yazılmamış"
                      for s in satirlar if not (cevap.get("riza_sonucu") or {}).get(s["İF No"])]
        elif k.get("taraf") is not None:
            taraf = k["taraf"]
            sonuc += [f"{kod} {a}: boş" for a in k["zorunlu"] if not taraf.get(a)]
            if not cevap.get("yetkili_mahkeme"):
                sonuc.append("yetkili_mahkeme: boş")
            if isinstance(taraf.get("ihlal_bildirim_saat"), int) and taraf["ihlal_bildirim_saat"] >= 72:
                sonuc.append(f"{kod} ihlal_bildirim_saat: 72 saatlik Kurul bildirimine süre kalmıyor; daha kısa yazın")
            bilinen = {s["İF No"] for s in envanter}
            sonuc += [f"{kod} faaliyetler: {s['İF No']} için rol '{s.get('Kuruluşun Rolü')}', bu sözleşmede "
                      f"{' veya '.join(k['roller'])} olmalı" for s in satirlar if s.get("Kuruluşun Rolü") not in k["roller"]]
            if "aydinlatan" in k["zorunlu"] and taraf.get("aydinlatan") not in (profil["firma"]["unvan"], taraf.get("unvan")):
                sonuc.append(f"{kod} aydinlatan: iki taraftan birinin unvanı olmalı")
            eksik = [n for n in taraf.get("faaliyetler") or [] if n not in bilinen]
            if eksik or not satirlar:
                sonuc.append(f"{kod} faaliyetler: envanterde olmayan veya boş faaliyet ({', '.join(eksik) or 'liste boş'})")
    return list(dict.fromkeys(sonuc)) + list(gorulen)


_ICERIK_RE = re.compile(r"içerik|içeriğ", re.IGNORECASE)


def _icerige_erisilir(cevap: dict[str, Any]) -> bool:
    return not tr_lower((cevap.get("iletisim_denetimi") or {}).get("icerik_halleri") or "").startswith("erişilmez")


_DENETIM_ALANLARI = {"kanallar": "Denetlenebilecek kanallar", "ozel_kullanim": "Özel amaçlı kullanım kuralı",
                     "trafik": "İncelenen trafik kayıtları", "icerik_halleri": "İçeriğe erişilebilecek hâller",
                     "yetkililer": "Verilere erişebilen görevliler", "ayrilma": "İşten ayrılanın hesabı"}


def _ozel_hatalar(kod: str, k: dict[str, Any], cevap: dict[str, Any]) -> list[str]:
    """Iletisim denetimi (2026/2035) ve cerez (Cerez Rehberi) kosullari."""
    hata: list[str] = []
    for s in k["satirlar"]:
        denetim = _DENETIM_RE.search(f"{s.get('Faaliyet Adı') or ''}. {s.get('İşleme Amacı') or ''}")
        if denetim and not k.get("denetim"):
            hata.append(f"{s['İF No']}: iletişim kanalı denetimi genel metinde anlatılamaz; faaliyeti ek_aydinlatmalar "
                        f"altında YS-KV-FR-01-11 koduna yazın (2026/2035 sayılı ilke kararı)")
        if k.get("denetim") and not set(_sebepler(s)) <= {"m.5/2-ç", "m.5/2-e", "m.5/2-f"}:
            hata.append(f"{s['İF No']}: iletişim denetimi m.5/2-ç, e veya f bendine dayanır; açık rıza esas alınmaz "
                        f"(2026/2035 sayılı ilke kararı)")
    if k.get("denetim"):
        d = cevap.get("iletisim_denetimi") or {}
        hata += [f"iletisim_denetimi.{a}: boş ({b})" for a, b in _DENETIM_ALANLARI.items() if not d.get(a)]
        if _icerige_erisilir(cevap) and not any(_ICERIK_RE.search(s.get("Veri Kategorileri") or "") for s in k["satirlar"]):
            hata.append(f"{kod}: içeriğe erişilebiliyor, envanterde ileti içeriğini işleyen faaliyet yok; ayrı satır açın "
                        f"veya iletisim_denetimi.icerik_halleri alanına 'Erişilmez' yazın")
    if k.get("cevrimici"):
        if "cerezler" not in cevap:
            return hata + ["cerezler: çerez listesi yazılmamış; çerez kullanılmıyorsa [] yazın"]
        for i, c in enumerate(cevap["cerezler"], 1):
            hata += [f"cerezler[{i}].{a}: boş" for a in ("ad", "saglayan", "amac", "sure") if not c.get(a)]
            if c.get("tur") not in _CEREZ_TURLERI:
                hata.append(f"cerezler[{i}].tur: {', '.join(_CEREZ_TURLERI)} değerlerinden biri olmalı")
            if not isinstance(c.get("riza"), bool):
                hata.append(f"cerezler[{i}].riza: true veya false olmalı")
            elif c.get("tur") == "reklam" and not c["riza"]:
                hata.append(f"cerezler[{i}]: reklam çerezi açık rıza gerektirir (Çerez Rehberi)")
        if any(c.get("riza") is True for c in cevap["cerezler"]) and not any(map(riza_mi, k["satirlar"])):
            hata.append(f"{kod}: rıza gerektiren çerez var, envanterde bu gruba ait m.5/1 dayanaklı faaliyet yok")
    return hata


_CEREZ_TURLERI = ("zorunlu", "işlevsel", "analitik", "reklam")


def uyarilar(envanter: Sequence[dict[str, str]], aktarim: Sequence[dict[str, str]],
             cevap: dict[str, Any] | None = None) -> list[str]:
    sonuc = []
    if cevap is not None:
        kapsanan = {s["İF No"] for k in metinler(cevap, envanter).values() if k["tur"] == "aydinlatma" for s in k["satirlar"]}
        sonuc = [f"{s['İF No']} ({s.get('İlgili Kişi Grubu')}): hiçbir aydınlatma metnine girmiyor; kişi grubunu düzeltin "
                 f"veya ek_aydinlatmalar altında bir koda yazın"
                 for s in _sorumlu_satirlari(envanter) if s["İF No"] not in kapsanan]
    return sonuc + [f"{a['Aktarım No']}: standart sözleşmenin imzadan itibaren beş iş günü içinde Kuruma bildirildiği görünmüyor "
            f"(KVKK m.9/5)" for a in _aktarimlar(envanter, aktarim)
            if a.get("Hukuki Dayanak (m.9)") == "Standart sözleşme" and a.get("Kurul Bildirim/İzin Durumu") != "Bildirildi"]


# ------------------------------------------------------------------ uretim
def _sebep_metni(s: dict[str, str]) -> str:
    adlar = katalog()["hukuki_sebepler"]
    return "; ".join(f"{adlar[x]} (KVKK {x})" for x in _sebepler(s))


def _alicilar(s: dict[str, str]) -> list[str]:
    return [a for a in parcala(s.get("Alıcı Grubu")) if _dolu(a) and not _BEKLIYOR_RE.search(a)]


def _aktarim_amaci(cevap: dict[str, Any], s: dict[str, str], alici: str) -> str:
    """Aktarma amaci isleme amacindan ayridir: banka ucreti hesaplamaz, yalniz odemeyi yapar."""
    amaclar = (cevap.get("aktarim_amaci") or {}).get(s["İF No"]) or {}
    return next((str(v).strip() for a, v in amaclar.items() if tr_lower(a.strip()) == tr_lower(alici)), "")


def _alici_tablosu(satirlar: Sequence[dict[str, str]], cevap: dict[str, Any]) -> list[list[str]]:
    gruplar: dict[str, list[str]] = {}
    for s in satirlar:
        for alici in _alicilar(s):
            gruplar.setdefault(tr_upper(alici[0]) + alici[1:], []).append(_aktarim_amaci(cevap, s, alici))
    return [[a, "; ".join(dict.fromkeys(x))] for a, x in gruplar.items()]


def _tablolar(k: dict[str, Any], cevap: dict[str, Any], unvan: str, satirlar: Sequence[dict[str, str]],
              aktarim: Sequence[dict[str, str]]) -> dict[str, tuple[str, Any]]:
    il = cevap["iletisim"]
    alan = lambda s, *ad: [s.get(a, "") for a in ad]  # noqa: E731
    return {
        "iletisim": ("bilgi", [["Unvan", unvan]] + [[b, str(il[a])] for a, b in _ILETISIM.items() if il.get(a)]),
        "isleme": ("tablo", (["İşleme amacı", "İşlenen kişisel veriler", "Hukuki sebep", "Saklama süresi"],
                             [[*alan(s, "İşleme Amacı", "Veri Kategorileri"), _sebep_metni(s), s["Saklama Süresi"]]
                              for s in satirlar], [4.2, 5.2, 4.6, 2.8])),
        "aktarim": ("tablo", (["Alıcı grubu", "Aktarılma amacı"], _alici_tablosu(satirlar, cevap), [6.0, 10.8])),
        "yurtdisi": ("tablo", (["Alıcı", "Ülke", "Aktarılma amacı", "KVKK m.9 dayanağı"],
                               [alan(a, "Alıcı (unvan)", "Alıcı Ülke", "Aktarım Amacı", "Hukuki Dayanak (m.9)")
                                for a in _aktarimlar(satirlar, aktarim)], [4.6, 2.8, 5.4, 4.0])),
        "cerez": ("tablo", (["Çerez", "Sağlayan", "Kullanım amacı", "Süre", "Açık rıza"],
                            [[c["ad"], c["saglayan"], c["amac"], c["sure"], "Gerekir" if c["riza"] else "Gerekmez"]
                             for c in cevap.get("cerezler") or []], [3.2, 3.6, 5.2, 2.6, 2.2])),
        "denetim": ("bilgi", [[b, str((cevap.get("iletisim_denetimi") or {}).get(a, ""))]
                              for a, b in _DENETIM_ALANLARI.items()]),
        "alt_isleyen": ("tablo", (["Alt İşleyen", "Verdiği hizmet", "Ülke"],
                                  [[a.get("unvan", ""), a.get("hizmet", ""), a.get("ulke", "")]
                                   for a in (k.get("taraf") or {}).get("alt_isleyenler") or []], [6.0, 7.6, 3.2])),
        "ek_isleme": ("tablo", (["Faaliyet", "İşleme amacı", "Kişisel veriler", "Hukuki sebep", "İlgili kişi grubu", "Saklama süresi"],
                                [[*alan(s, "İF No", "İşleme Amacı", "Veri Kategorileri"), _sebep_metni(s),
                                  *alan(s, "İlgili Kişi Grubu", "Saklama Süresi")] for s in satirlar],
                                [1.5, 3.6, 4.0, 3.5, 2.0, 2.2])) if k.get("her") == "ortak_sorumlular" else
                     ("tablo", (["Faaliyet", "İşleme amacı", "Kişisel veriler", "İlgili kişi grubu", "Veri Sorumlusunun saklama süresi"],
                                [alan(s, "İF No", "İşleme Amacı", "Veri Kategorileri", "İlgili Kişi Grubu",
                                      "Saklama Süresi") for s in satirlar], [1.8, 4.2, 5.2, 2.8, 2.8])),
    }


def _riza_bloklari(satirlar: Sequence[dict[str, str]], cevap: dict[str, Any]) -> list[tuple[str, Any]]:
    ogeler: list[tuple[str, Any]] = []
    for i, s in enumerate(satirlar, 1):
        alicilar = _alicilar(s)
        bilgi = [["Amaç", s["İşleme Amacı"]], ["Veriler", s["Veri Kategorileri"]],
                 ["Alıcılar", "; ".join(alicilar) or "Aktarılmaz"], ["Saklama", s["Saklama Süresi"]],
                 ["Rıza vermezseniz", cevap["riza_sonucu"][s["İF No"]]]]
        ogeler += [("h1", f"{i}. {s['Faaliyet Adı']}"), ("bilgi", bilgi),
                   ("p", "Yukarıda yazılı verilerimin, yalnız bu amaçla işlenmesine"
                         + (" ve yazılı alıcılarla paylaşılmasına" if alicilar else "") + ";"),
                   ("p", "☐  Açık rıza veriyorum          ☐  Açık rıza vermiyorum")]
    return ogeler


def _ortaklar(satirlar: Sequence[dict[str, str]], cevap: dict[str, Any]) -> list[str]:
    return [f"{s['İşleme Amacı']}: {t['unvan']}, {t.get('basvuru_adresi', '')}" for s in satirlar
            for t in cevap.get("ortak_sorumlular") or [] if s["İF No"] in (t.get("faaliyetler") or [])]


def _kisa_metinler(unvan: str, aydinlatmalar: dict[str, dict[str, Any]], erisim: str) -> list[tuple[str, Any]]:
    ogeler: list[tuple[str, Any]] = []
    for kod, k in aydinlatmalar.items():
        ogeler += [("h2", k["ad"].replace(" Aydınlatma Metni", "")),
                   ("p", f"{unvan}, kişisel verilerinizi veri sorumlusu olarak şu amaçlarla işler:"),
                   ("madde", [s["İşleme Amacı"] + (" (yalnız açık rıza verirseniz)" if riza_mi(s) else "")
                              for s in k["satirlar"]]),
                   ("p", f"Hukuki sebep, alıcılar, saklama süresi ve haklarınız için {k['ad']} ({kod}): {erisim}")]
    return ogeler


def _ogeler(k: dict[str, Any], alan: dict[str, str], kosul: dict[str, bool], ozel: dict[str, list[tuple[str, Any]]]
            ) -> list[tuple[str, Any]]:
    """Sablonu motor ogelerine cevirir. Sozlesmede '##' madde, paragraf fikra, '-' bent olur."""
    with open(os.path.join(METIN_KLASORU, k["sablon"]), encoding="utf-8") as fh:
        ham = fh.read()
    sozlesme = k["tur"] in ("sozlesme", "taahhut")
    for no, m in enumerate(re.finditer(r"^## .*$", ham, re.M), 1):
        if ad := re.search(r"\{#(\w+)\}", m.group()):
            alan[f"madde:{ad[1]}"] = str(no)

    def coz(metin: str) -> str:
        metin = re.sub(r"\{\{([\w.:]+)\}\}", lambda m: alan[m[1]], metin)
        return re.sub(r"\b(Ek|Madde) (\d)", "\\1\u00a0\\2", metin)      # satir sonunda bolunmez

    bolumler = [b.strip() for b in re.split(r"\n\s*\n", ham) if b.strip()]
    ogeler: list[tuple[str, Any]] = []
    madde, fikra, tablo_gecerli = 0, 0, True
    fikra_sayisi: list[int] = []
    for b in bolumler:
        if b.startswith("## "):
            fikra_sayisi.append(0)
        elif fikra_sayisi and not re.match(r"#|\{\{(?:tablo|liste|imza|sayfa)", b):
            fikra_sayisi[-1] += 1
    for b in bolumler:
        if m := re.match(r"\{\{\?(\w+)\}\}", b):
            tablo_gecerli = kosul[m[1]]         # kosul, hemen ardindaki tabloyu veya listeyi de kapsar
            if not tablo_gecerli:
                continue
            b = b[m.end():]
        elif m := re.fullmatch(r"\{\{(tablo:\w+|liste:\w+|imza:\w+|rizalar|kisa_metinler|sayfa)\}\}", b):
            if tablo_gecerli or not m[1].startswith(("tablo:", "liste:")):
                ogeler += ozel[m[1]]
            tablo_gecerli = True
            continue
        else:
            tablo_gecerli = True
        if b.startswith("## "):
            madde, fikra = madde + 1, 0
            baslik = re.sub(r"\s*\{#\w+\}", "", b[3:])
            ogeler.append(("h1", f"MADDE {madde} – {tr_upper(baslik)}" if sozlesme else f"{madde}. {tr_upper(baslik)}"))
            continue
        if b.startswith("# "):
            ogeler += [("metin_basligi", coz(x[2:])) for x in b.splitlines()]
            continue
        satirlar = b.splitlines()
        if not sozlesme and b.startswith("| "):
            ogeler.append(("bilgi", [[h.strip() for h in coz(x).strip().strip("|").split("|")] for x in satirlar]))
            continue
        if not sozlesme:
            ogeler.append(("p", coz(" ".join(satirlar))))
            continue
        fikra += 1
        metin = coz(satirlar[0])
        # Tek fikrali maddede fikra numarasi yazilmaz.
        ogeler.append(("fikra", (f"({fikra})", metin)) if fikra_sayisi[madde - 1] > 1 else ("p", metin))
        bent = 0
        for satir in satirlar[1:]:
            if satir.startswith("- "):
                ogeler.append(("bent", (f"{bent_harfi(bent)})", coz(satir[2:]))))
                bent += 1
            else:
                ogeler.append(("fikra", ("", coz(satir))))
    return ogeler


def _belge(kod: str, k: dict[str, Any], profil: dict[str, Any], cevap: dict[str, Any],
           envanter: Sequence[dict[str, str]], aktarim: Sequence[dict[str, str]],
           logo: str | None = None, sablon: str | None = None) -> tuple[Kimlik, Any]:
    kat, il, unvan = katalog(), cevap["iletisim"], profil["firma"]["unvan"]
    satirlar = k["satirlar"]
    ad = k["ad"]
    yurtdisi = _aktarimlar(satirlar, aktarim)
    alan = {"unvan": unvan, "ad_buyuk": tr_upper(k["ad"]), "hitap": k.get("hitap", ""),
            "tarih_tr": _tarih_tr(cevap["tarih"]),
            "adres": il["adres"], "eposta": il["eposta"], "mahkeme": cevap.get("yetkili_mahkeme", ""),
            "erisim": il.get("web") or il["adres"],
            **{a: str(il.get(a) or "Kullanılmıyor") for a in ("telefon", "web", "kep")}}
    alan["basvuru_yollari"] = (
        f"yazılı olarak {il['adres']} adresine" + (f", KEP ile {il['kep']} adresine" if il.get("kep") else "")
        + f" veya güvenli elektronik imza, mobil imza ya da sistemimizde kayıtlı elektronik posta adresinizi kullanarak "
          f"{il['eposta']} adresine")
    alan["aktarim_maddesi"] = "8. ve 9. maddelerine" if yurtdisi else "8. maddesine"
    alan["her_amac"] = "Her amaç için ayrı karar verebilirsiniz. " if len(satirlar) > 1 else ""
    alan["geri_alma"] = (f"sayfadaki çerez simgesinden veya {il['eposta']} adresine yazarak" if k.get("cevrimici") else
                         f"{il['eposta']} adresine veya {il['adres']} adresine yazarak")
    hepsi = metinler(cevap, envanter)
    aydinlatmalar = {n: x for n, x in hepsi.items() if x["tur"] == "aydinlatma"}
    for a, n in (("calisan_metni", "YS-KV-FR-01-01"), ("aday_metni", "YS-KV-FR-01-02")):
        alan[a] = f"{kat['metinler'][n]['ad']} ({n})"
    if k["tur"] == "aydinlatma":
        alan["toplama_bicimi"] = kat["toplama_bicimi"][cevap["toplama_bicimi"][kod]]
        kanallar = [x for s in satirlar for x in parcala(s["Toplama Yöntemi"])]
        alan["kanallar"] = ", ".join(dict.fromkeys(tr_lower(x[0]) + x[1:] for x in kanallar))
        alan["riza_metni"] = next((f"{x['ad']} ({n})" for n, x in hepsi.items()
                                   if x.get("aydinlatma") == kod), "açık rıza metni")
    if k["tur"] == "riza":
        alan["aydinlatma_metni"] = f"{k['aydinlatma_adi']} ({k['aydinlatma']})"
    for a, v in (k.get("taraf") or {}).items():
        alan[f"taraf.{a}"] = str(v)
    alan["taraf.ana_sozlesme_tarihi_tr"] = _tarih_tr(alan.get("taraf.ana_sozlesme_tarihi", ""))
    menfaat = [s for s in satirlar if "m.5/2-f" in _sebepler(s)]
    # Kloz yalniz tam metinde karsiligi olan amac icin basilir.
    calisan = tr_lower(" ".join(f"{s.get('İşleme Amacı')} {s.get('Toplama Yöntemi')}" for s in
                                aydinlatmalar.get("YS-KV-FR-01-01", {}).get("satirlar", [])))
    kosul = {**{a: b in calisan for a, b in (("egitim", "eğitim"), ("tutanak", "tutanak"), ("zimmet", "zimmet"))},
             "icerik": bool(k.get("denetim")) and _icerige_erisilir(cevap),
             "iceriksiz": bool(k.get("denetim")) and not _icerige_erisilir(cevap),
             "menfaat": bool(menfaat), "riza": any(map(riza_mi, satirlar)),
             "aktarim": any(map(_alicilar, satirlar)), "aktarimsiz": not any(map(_alicilar, satirlar)),
             "yurtdisi": bool(yurtdisi), "yurtici": not yurtdisi,
             "ortak": bool(_ortaklar(satirlar, cevap)), "ek_metin": bool(k.get("ek_metinler")),
             "cerez": bool(k.get("cevrimici") and cevap.get("cerezler")),
             "cerez_riza": bool(k.get("cevrimici") and any(c["riza"] for c in cevap.get("cerezler") or [])),
             "denetim": bool(k.get("denetim")), "cevrimici": bool(k.get("cevrimici")),
             "alt_isleyen": bool((k.get("taraf") or {}).get("alt_isleyenler")),
             "alt_isleyensiz": not (k.get("taraf") or {}).get("alt_isleyenler"),
             "alt_isleyen_eki": bool((k.get("taraf") or {}).get("alt_isleyenler")),
             "aday": "YS-KV-FR-01-02" in aydinlatmalar,
             "kamera": any("kamera" in tr_lower(s.get("Toplama Yöntemi") or "") for s in _sorumlu_satirlari(envanter)),
             "ozel_nitelikli": any(s.get("Özel Nitelikli Var mı") == "Var" for s in satirlar)}
    ozel: dict[str, list[tuple[str, Any]]] = {f"tablo:{a}": [v] for a, v in
                                              _tablolar(k, cevap, unvan, satirlar, aktarim).items()}
    ozel["liste:menfaat"] = [("madde", [f"{s['İşleme Amacı']}: {(cevap.get('mesru_menfaat') or {}).get(s['İF No'], '')}"
                                        for s in menfaat])]
    ozel["liste:ortak"] = [("madde", _ortaklar(satirlar, cevap))]
    ozel["liste:ek_metin"] = [("madde", [f"{kat['metinler'][n]['ad']} ({n})" for n in k.get("ek_metinler") or []])]
    ozel["kisa_metinler"] = _kisa_metinler(unvan, aydinlatmalar, alan["erisim"])
    ozel["sayfa"] = [("sayfa", None)]
    kisi = ["Ad Soyad", "Tarih", "İmza"]
    ozel["imza:okudum"] = [("imza", ([("İlgili kişi", kisi)],
                                     "Kişisel verilerimin işlenmesine yönelik aydınlatma metnini okudum ve anladım."))] \
        if k.get("imza") else []
    ozel["imza:ilgili_kisi"] = [] if k.get("cevrimici") else [("imza", ([("İlgili kişi", kisi)],))]
    ozel["imza:basvuru"] = [("imza", ([("Başvuru sahibi", kisi)],))]
    ozel["imza:taahhut"] = [("imza", ([("Taahhüt eden", ["Ad Soyad", "Görevi", "Tarih", "İmza"])],))]
    ozel["imza:taahhut_yuklenici"] = [("imza", ([("Taahhüt eden", ["Ad Soyad", "İşvereni", "Görevi", "Tarih", "İmza"])],))]
    ozel["imza:is_sozlesmesi"] = [("imza", ([(f"İşveren\n{unvan}", ["Ad Soyad", "Unvan", "Tarih", "Kaşe ve imza"]),
                                             ("Çalışan\n", ["Ad Soyad", "Görevi", "Tarih", "İmza"])],))]
    if k["tur"] == "riza":
        ozel["rizalar"] = _riza_bloklari(satirlar, cevap)
    if k.get("taraf"):
        yetkili = ["Ad Soyad", "Unvan", "Tarih", "Kaşe ve imza"]
        ozel["imza:taraflar"] = [("imza", ([(f"{k['taraflar'][0]}\n{unvan}", yetkili),
                                            (f"{k['taraflar'][1]}\n{k['taraf']['unvan']}", yetkili)],))]
    kimlik = Kimlik(kurulus=unvan, ad=ad, kod=kod, sistem="KVYS", standart="ISO/IEC 27701", tarih=cevap["tarih"],
                    hazirlayan=cevap["hazirlayan"], onaylayan=cevap["onaylayan"],
                    gizlilik="Halka Açık" if k["tur"] == "aydinlatma" or k.get("halka_acik") else "Gizli")
    ogeler = _ogeler(k, alan, kosul, ozel)
    kimlik_ayari = profil.get("kurumsal_kimlik") or {}
    belge = standart_belge(kimlik, ogeler, profil="hukuki", terim_cevir=False, logo=logo, sablon=sablon,
                           sablon_modu=kimlik_ayari.get("sablon_modu") or "karma",
                           tema=ys_kimlik.docx_temasi(ys_kimlik.profil_paleti(profil)))
    if k["tur"] == "riza":
        # Amac, aciklama ve secim kutusu ayni sayfada kalir; kisi neye karar verdigini gorur.
        for tablo in belge.doc.tables[:-1]:
            for p in (p for h in tablo._cells for p in h.paragraphs):
                p.paragraph_format.keep_with_next = True
        for p in belge.doc.paragraphs:
            if p.text.startswith("Yukarıda yazılı verilerimin"):
                p.paragraph_format.keep_with_next = True
    return kimlik, belge


def uret(profil: dict[str, Any], cevap: dict[str, Any], envanter: Sequence[dict[str, str]],
         aktarim: Sequence[dict[str, str]], cikti: str | os.PathLike[str], hangi: Sequence[str] | None = None,
         logo: str | None = None, sablon: str | None = None) -> list[str]:
    """Metinleri basar. Bir metinde bile hata varsa hicbir dosya yazilmaz."""
    if sorun := hatalar(profil, cevap, envanter, aktarim, hangi):
        raise MetinHatasi(sorun)
    belgeler = []
    for kod, k in _secilen(cevap, envanter, hangi)[0].items():
        kimlik, belge = _belge(kod, k, profil, cevap, envanter, aktarim, logo, sablon)
        sorun += [f"{kod}: {h}" for h in metin_hatalari(_docx_metni(belge.doc), k["tur"])]
        belgeler.append((_dosya_adi(kimlik, k), belge))
    if sorun:
        raise MetinHatasi(sorun)
    os.makedirs(cikti, exist_ok=True)
    return [b.kaydet(os.path.join(os.fspath(cikti), ad)) for ad, b in belgeler]


def _dosya_adi(kimlik: Kimlik, k: dict[str, Any]) -> str:
    """Karsi tarafin unvani antete degil yalniz dosya adina eklenir."""
    ad = kimlik.dosya_adi("")
    if k.get("taraf"):
        ad += " - " + re.sub(r'[<>:"/\\|?*]', "-", k["taraf"]["unvan"])
    return ad.rstrip(". ") + ".docx"


def _docx_metni(doc: Any) -> str:
    from docx.oxml.ns import qn
    return "\n".join("".join(t.text or "" for t in p.iter(qn("w:t"))) for p in doc.element.body.iter(qn("w:p")))


def metin_turu(ad: str) -> str:
    duz = tr_lower(ad)
    return "aydinlatma" if "aydınlatma" in duz else "riza" if "rıza" in duz else "sozlesme"


# ------------------------------------------------------------------ komut satiri
_CEVAP_BICIMI = {
    "tarih": "YYYY-AA-GG", "hazirlayan": "<profildeki unvan>", "onaylayan": "<profildeki unvan>",
    "iletisim": {"mersis": "", "adres": "zorunlu", "telefon": "", "eposta": "zorunlu", "kep": "", "web": ""},
    "toplama_bicimi": {"<aydınlatma kodu>": "otomatik | kismen | otomatik_olmayan"},
    "mesru_menfaat": {"<İF No>": "Şirketin menfaati ve kişiyi koruyan sınır. Yalnız m.5/2-f faaliyetleri."},
    "aktarim_amaci": {"<İF No>": {"<alıcı grubu, envanterdeki yazımıyla>": "Bu alıcıya neden aktarıldığı"}},
    "riza_sonucu": {"<İF No>": "Rıza verilmezse ne olur. Yalnız rıza dayanaklı faaliyetler."},
    "yetkili_mahkeme": "<il veya adliye>",
    "ek_aydinlatmalar": {"YS-KV-FR-01-07 … 11": ["<bu metinde anlatılacak İF No>"]},
    "iletisim_denetimi": dict.fromkeys(_DENETIM_ALANLARI, "yalnız YS-KV-FR-01-11 için"),
    "cerezler": [{"ad": "", "saglayan": "", "amac": "", "tur": " | ".join(_CEREZ_TURLERI), "sure": "", "riza": True}],
    "istege_bagli": ["YS-KV-FR-13-02 | 13-03 | 13-04"],
    "ortak_sorumlular": [{"unvan": "", "adres": "", "konu": "", "aydinlatan": "<iki taraftan birinin unvanı>",
                          "ihlal_bildirim_saat": 24, "basvuru_adresi": "<e-posta>", "faaliyetler": ["<İF No>"]}],
    "musteriler": [{"unvan": "", "adres": "", "ana_sozlesme": "", "ana_sozlesme_tarihi": "YYYY-AA-GG", "faaliyetler": ["<İF No>"],
                    "ihlal_bildirim_saat": 24, "iade_gun": 30, "alt_isleyenler": [{"unvan": "", "hizmet": "", "ulke": ""}]}],
    "veri_isleyenler": [{"unvan": "", "adres": "", "ana_sozlesme": "<sözleşmenin adı>", "ana_sozlesme_tarihi": "YYYY-AA-GG",
                         "faaliyetler": ["<İF No>"], "ihlal_bildirim_saat": 24, "iade_gun": 30}],
}


def _cevap_oku(profil_yolu: str, yol: str | None) -> dict[str, Any]:
    yol = yol or os.path.join(hafiza.proje_koku(profil_yolu), "00_HAFIZA", CEVAP_DOSYASI)
    if not os.path.isfile(yol):
        return {}
    with open(yol, encoding="utf-8-sig") as fh:
        veri = json.load(fh)
    if not isinstance(veri, dict):
        raise ValueError(f"{CEVAP_DOSYASI}: JSON nesnesi olmalı")
    return veri


def main(argv: list[str] | None = None) -> int:
    hafiza._utf8_konsol()
    ap = argparse.ArgumentParser(description="KVKK hukuki metinlerini isleme envanterinden uretir.")
    alt = ap.add_subparsers(dest="komut", required=True)
    for ad in ("liste", "alanlar", "uret"):
        p = alt.add_parser(ad)
        p.add_argument("--profil", required=True)
        if ad != "liste":
            p.add_argument("--envanter", required=True)
            p.add_argument("--aktarim")
            p.add_argument("--cevap")
            p.add_argument("--hangi")
        if ad == "uret":
            p.add_argument("--cikti", required=True)
    alt.add_parser("kontrol").add_argument("dosyalar", nargs="+")
    try:
        a = ap.parse_args(argv)
    except SystemExit as exc:
        return 1 if exc.code else 0
    try:
        if a.komut == "kontrol":
            from docx import Document
            bulunan = [f"{os.path.basename(y)}: {h}" for y in a.dosyalar
                       for h in metin_hatalari(_docx_metni(Document(y)), metin_turu(os.path.basename(y)))]
            print("\n".join(bulunan) or "Yasak kalıp yok.")
            return 2 if bulunan else 0
        profil = hafiza.profil_oku(a.profil)
        if a.komut == "liste":
            surum = next((str(s.get("surum")) for s in profil.get("standartlar") or []
                          if s.get("kod") == "iso-27701"), "2025")
            for kod, k in katalog()["metinler"].items():
                print(f"{kod} | {k['ad']} | {k['kontrol'].get(surum, k['kontrol']['2025'])}")
            return 0
        envanter = envanter_oku(a.envanter)
        aktarim = aktarim_oku(a.aktarim) if a.aktarim else []
        cevap = _cevap_oku(a.profil, a.cevap)
        hangi = [x.strip() for x in a.hangi.split(",") if x.strip()] if a.hangi else None
        for u in uyarilar(envanter, aktarim, cevap):
            print(f"UYARI: {u}")
        if a.komut == "alanlar":
            print(json.dumps(_CEVAP_BICIMI, ensure_ascii=False, indent=1))
            print("\nEksikler:\n" + ("\n".join(hatalar(profil, cevap, envanter, aktarim, hangi)) or "yok"))
            return 0
        kk = profil.get("kurumsal_kimlik") or {}
        kok = hafiza.proje_koku(a.profil)
        yol = lambda d: os.path.join(kok, d) if d and not os.path.isabs(d) else d  # noqa: E731
        for y in uret(profil, cevap, envanter, aktarim, a.cikti, hangi, yol(kk.get("logo")), yol(kk.get("sablon"))):
            print(f"yazildi: {y}")
        print("Metinler taslaktır; kullanılmadan önce hukukçu incelemelidir.")
        return 0
    except MetinHatasi as exc:
        print("Metin basılmadı:\n" + "\n".join(f"- {h}" for h in exc.hatalar), file=sys.stderr)
        return 2
    except (OSError, ValueError, KeyError) as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
