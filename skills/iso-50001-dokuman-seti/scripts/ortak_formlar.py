#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ortak_formlar.py — YS-FR-02 Ic Tetkik Soru Listesi (Excel) ve YS-FR-03 YGG Tutanagi (Word).

Iki form da bos kayit formudur: sorular, istenecek kanit, gundem ve katilimci unvanlari hazirdir;
gorulen kanit, sonuc, bulgu ve karar alanlari tetkikte ve toplantida doldurulur.
Firmaya ozel sorular 00_HAFIZA/taslak_cevaplari.json icindeki "tetkik_sorulari"ndan gelir.

Klasorde kayit ureteclerinin bastigi YS-FR-01, YS-FR-04, YS-FR-05 varsa bos sahip ve saklama suresi
hucreleri dolar; YS-FR-05'in ic dokuman sayfasina plandaki dokumanlar "Taslak" durumuyla yazilir.
Bu nedenle kayitlar_<std>.py'den sonra calistirilir.

Plandaki yillik tetkik programi bossa "tetkik_plani"ndan doldurulur; kapsam matrisi surec kartlarindaki
maddelerden isaretlenir. Gerceklesen tarih, bulgu, rapor no ve tarafsizlik beyani yazilmaz.

Kullanim:
    python ortak_formlar.py --profil <proje_profili.json> --cikti <04_Formlar_ve_Listeler> [--hangi YS-FR-02,YS-FR-03]

Cikis kodlari: 0 tamam; 2 cevaplar eksik, dosya yazilmadi; 1 kullanim hatasi.
"""
from __future__ import annotations

import argparse
import collections
import glob
import os
import re
import sys
from typing import Any

_BU_KLASOR = os.path.dirname(os.path.abspath(__file__))
if _BU_KLASOR not in sys.path:
    sys.path.insert(0, _BU_KLASOR)

import form_doldur  # noqa: E402
import hafiza  # noqa: E402
import madde_matrisi  # noqa: E402
import standart_paketi  # noqa: E402
import surec  # noqa: E402
import taslak  # noqa: E402
import ys_dil  # noqa: E402
import ys_kimlik  # noqa: E402
from ys_docx import Kimlik, standart_belge  # noqa: E402
from ys_xlsx import YSKayit, dosya_adi, kayit_ek, standart_yilli  # noqa: E402

SONUCLAR = ["Uygun", "Minör", "Majör", "Gözlem"]
SORU_BASLIKLARI = ["No", "Süreç", "Tetkikçi", "Standart", "Madde", "Soru", "İstenecek kanıt", "Doküman",
                   "Görülen Kanıt", "Sonuç", "Bulgu No"]
BULGU_BASLIKLARI = ["Bulgu No", "Sınıf", "Süreç", "Standart", "Madde", "Şart", "Bulgu", "Kanıt", "DÖF No"]


# Surec kaydi olmayan projede genel sorunun Surec sutunu: maddenin bolumu
_BOLUM = {"4": "Sistem ve kapsam", "5": "Üst yönetim", "6": "Planlama", "7": "Destek", "8": "İşletim",
          "9": "İzleme ve değerlendirme", "10": "İyileştirme"}
_BOLUM_10002 = {**_BOLUM, "7": "Şikâyet süreci", "8": "İzleme ve iyileştirme"}


def _surec_adi(stdlar: list[str], no: str, surecler: list[dict[str, Any]]) -> str:
    adlar = [s["ad"] for s in surecler for x in s.get("standart") or []
             if x.get("std") in stdlar and no in (x.get("maddeler") or [])]
    bolum = _BOLUM_10002 if stdlar == ["iso-10002"] else _BOLUM
    return ", ".join(dict.fromkeys(adlar)) or bolum.get(no.split(".")[0], "")


def sorular(profil: dict[str, Any], cevap: dict[str, Any], surecler: list[dict[str, Any]] = ()) -> list[list[str]]:
    """Once firmaya ozel sorular, sonra madde sirasiyla hazir sorular. Ortak madde tek satirdir."""
    plan, banka = taslak._plan(profil), taslak.soru_bankasi()
    satirlar: list[list[str]] = []
    for q in cevap.get("tetkik_sorulari") or []:
        std, madde = q["madde"].split(":", 1)
        satirlar.append([q["surec"], surec.standart_adi(std), madde, q["soru"], q["kanit"], ""])
    birlesik: dict[tuple[str, str], dict[str, Any]] = {}
    for std, surum in madde_matrisi._standartlar(profil).items():
        for m in madde_matrisi.maddeler_yukle(std, surum):
            if m["ad"] not in banka or not m["no"][:1].isdigit():
                continue
            x = birlesik.setdefault((m["no"], m["ad"]), {"std": [], "kod": [], "kanit": m["kanit"], "dok": []})
            x["std"].append(surec.standart_adi(std))
            x["kod"].append(std)
            x["dok"] += [d for d in m["dokuman"] if d in plan and d not in x["dok"]]
    for (no, ad), x in sorted(birlesik.items(), key=lambda t: [int(p) for p in t[0][0].split(".")]):
        satirlar.append([_surec_adi(x["kod"], no, surecler), ", ".join(x["std"]), no, banka[ad], x["kanit"], ", ".join(x["dok"])])
    return [[f"S-{i:03d}", s[0], "", *s[1:], "", "", ""] for i, s in enumerate(satirlar, start=1)]


def soru_listesi(profil: dict[str, Any], cevap: dict[str, Any], bilgi: dict[str, Any], yol: str) -> None:
    kod = "YS-FR-02"
    sahip, saklama = _kayit_bilgisi(taslak._Doldurucu(profil, cevap)).get(kod, ("", ""))
    surecler = surec.surecleri_yukle(bilgi["proje_koku"], profil) if profil.get("surecler") else []
    k = YSKayit(kurulus=profil["firma"]["unvan"], ad=taslak._plan(profil)[kod], kod=kod, tarih=cevap["tarih"],
                hazirlayan=cevap["hazirlayan"], onaylayan=cevap["onaylayan"],
                standart=standart_yilli(profil.get("standartlar") or []),
                **{**kayit_ek(bilgi), "kontrol_eden": cevap["kontrol_eden"], "sahip_rol": sahip,
                   "saklama_suresi": saklama, "sistem": taslak._Doldurucu(profil, cevap).sistem})
    k.bilgi_sayfasi(
        aciklama="İç tetkikte sorulacak soruları, görülen kanıtı ve bulguları tutar.",
        kullanim_notu="Her tetkikte dosyanın bir kopyası açılır. Tetkikçi, Süreç sütununda tetkik edeceği sürecin "
                      "adı yazan soruları bırakır. Süreç adı yerine genel bölüm adı (Destek, İşletim gibi) yazan "
                      "sorulardan o süreci ilgilendirenleri de bırakır, kalan satırları siler. \"Uygun\" sonucunda da görülen kanıt yazılır. "
                      "Bulgu No yalnız Minör, Majör ve Gözlem sonuçlarında doldurulur.")
    k.sayfa("Tetkik Bilgisi", ["Alan", "Bilgi"],
            [[a, ""] for a in ("Rapor No", "Tetkik Tarihi", "Tetkik Edilen Süreç ve Yer", "Tetkikçi",
                               "Tetkikçi bu işi yapıyor veya yönetiyor mu? (Hayır olmalı)", "Amaç", "Ölçüt (standart maddeleri ve firma kuralları)", "Kapsam",
                               "Uygunsuzluk Sayısı", "Genel Sonuç")], genislikler=[44, 70])
    k.sayfa("Sorular", SORU_BASLIKLARI, sorular(profil, cevap, surecler), bos_satir=10,
            genislikler=[8, 24, 20, 18, 9, 52, 34, 18, 38, 11, 12], listeler={"Sonuç": SONUCLAR},
            notlar={"Soru": "İlk satırlar firmaya özel sorulardır. Diğerleri maddelerin genel sorularıdır; tetkikçi "
                            "gördüğü kayda göre soruyu genişletir.",
                    "Görülen Kanıt": "Kaydın adı, numarası, tarihi ve yeri yazılır. Örnek: Sipariş 1204, 12.03.2027, ERP.",
                    "Bulgu No": "Sonuç Uygun ise boş kalır."})
    k.sayfa("Bulgular", BULGU_BASLIKLARI, bos_satir=20, genislikler=[12, 11, 22, 18, 9, 34, 44, 34, 12],
            listeler={"Sınıf": SONUCLAR[1:]},
            notlar={"Şart": "Uyulmayan kural kendi sözlerimizle yazılır.",
                    "Bulgu": "Ne görüldüğü, kaç örnekten kaçında görüldüğüyle yazılır.",
                    "DÖF No": "Düzeltici faaliyet listesindeki numara. Gözlemde boş kalabilir."})
    k.kaydet(yol)


# YGG konusu -> bilginin geldigi kayit (taslaklar/ortak.json dokuman_baglari)
_KONU_KAYNAGI = {"Önceki kararların durumu": "ygg_tutanagi", "Hedefler ve göstergeler": "hedefler",
                 "Uygunsuzluklar ve düzeltici faaliyetler": "dof", "İç ve dış tetkik sonuçları": "tetkik_formu",
                 "Kaynakların yeterliliği": "yetkinlik"}


def ygg_tutanagi(profil: dict[str, Any], cevap: dict[str, Any], bilgi: dict[str, Any], yol: str) -> None:
    kod = "YS-FR-03"
    d = taslak._Doldurucu(profil, cevap)
    konular = [s if isinstance(s, list) else s["satir"] for s in
               taslak.standarda_uyan(taslak.taslak_oku("YS-PR-08")[0]["tablolar"]["girdiler"]["satirlar"], d.stdlar)]
    baskan = cevap["roller"]["ust_yonetim"]
    kaynaklar = ((cevap.get("alanlar") or {}).get("YS-PR-08") or {}).get("gosterge_kaynaklari")
    unvanlar = [baskan, *(r["unvan"] for r in profil["roller"] if r["unvan"] != baskan)]
    bolumler = [
        ("h1", "1. Toplantı bilgisi"),
        ("tablo", (["Alan", "Bilgi"], [["Toplantı No", ""], ["Tarih ve saat", ""], ["Yer", ""],
                                       ["Toplantı başkanı", baskan],
                                       ["Tutanağı yazan", cevap["roller"]["sistem_sorumlusu"]],
                                       ["İncelenen dönem", ""]], [5.0, 11.8])),
        ("h1", "2. Katılımcılar"),
        ("tablo", (["Unvan", "Katılım (yerinde / görüntülü / yok)", "İmza"], [[u, "", ""] for u in unvanlar], [6.4, 5.0, 5.4])),
        ("h1", "3. Girdiler"),
        ("p", f"{baskan}, her konunun ele alındığını kontrol eder. Değişiklik olmayan konuda \"değişiklik yok\" yazılır. "
              "Özet sütununa rakam ve kayıt numarası girilir."),
        *([("p", kaynaklar)] if kaynaklar else []),
        ("tablo", (["Girdi", "Bakılan bilgi", "Kaynak", "Özet"],
                   [[a, b, (d.bag(_KONU_KAYNAGI[a]) or "") if a in _KONU_KAYNAGI else "", ""] for a, b in konular],
                   [4.0, 4.8, 2.4, 5.6])),
        ("h1", "4. Sistemin değerlendirilmesi"),
        ("p", f"Aşağıdaki üç soruyu {baskan} cevaplar."),
        ("tablo", (["Soru", "Cevap (E/H)", "Gerekçe"],
                   [["Sistem firmanın bugünkü işine ve stratejik yönüne uyuyor mu?", "", ""],
                    ["Kurallar ve kaynaklar yeterli mi?", "", ""],
                    ["Sistem hedeflenen sonucu veriyor mu?", "", ""]], [6.4, 2.6, 7.8])),
        ("h1", "5. Kararlar"),
        ("p", f"{baskan}; iyileştirme, sistem değişikliği ve kaynak konularında karar verir. Her karar bir girdiye dayanır."),
        ("tablo", (["Karar No", "Karar", "Dayanak", "Sorumlu", "Termin", "Kaynak İhtiyacı", "Durum"],
                   [[""] * 7 for _ in range(6)], [1.8, 4.6, 2.4, 2.4, 1.8, 2.2, 1.6])),
        ("h1", "6. Sonraki toplantı ve onay"),
        ("tablo", (["Alan", "Bilgi"], [["Sonraki toplantı tarihi", ""], [f"Onay ({baskan}), tarih ve imza", ""]],
                   [6.4, 10.4])),
    ]
    kimlik = Kimlik(kurulus=profil["firma"]["unvan"], ad=d.plan[kod], kod=kod, tarih=cevap["tarih"],
                    standart=d.alan["standartlar"], hazirlayan=cevap["hazirlayan"], kontrol_eden=cevap["kontrol_eden"], onaylayan=cevap["onaylayan"])
    ek = {"logo": bilgi["logo"]} if bilgi.get("logo") else {}
    standart_belge(kimlik, bolumler, saha=True, tema=ys_kimlik.docx_temasi(ys_kimlik.profil_paleti(profil)),
                   **ek).kaydet(yol)


# ------------------------------------------------------------------ YS-FR-05 ve form kunyeleri
_TUR = {"EK": "El Kitabı", "PL": "Politika", "PR": "Prosedür", "TL": "Talimat", "PN": "Plan", "FR": "Form", "LS": "Liste",
        "SK": "Süreç Kartı"}


def _kayit_bilgisi(d: taslak._Doldurucu) -> dict[str, tuple[str, str]]:
    """{form kodu: (sahip unvan, saklama suresi)} — prosedurlerin kayit tablosuyla ayni."""
    sonuc: dict[str, tuple[str, str]] = {}
    for kod in taslak.KODLAR:
        for k in taslak.taslak_oku(kod)[0]["kayitlar"]:
            if form := d.bag(k["bag"]):
                sonuc[form] = (d.rol(k["sorumlu"]), k["saklama_suresi"])
    return sonuc


def _kaynak_kimlikleri(kok: str) -> dict[str, dict[str, Any]]:
    """{kod: kimlik} — _kaynak altindaki belgelerin kunyesi; sahip ve saklama suresi oradan gelir."""
    sonuc = {}
    for yol in sorted(glob.glob(os.path.join(glob.escape(kok), "03_YS_DOKUMANLARI", "_kaynak", "**", "*.json"), recursive=True)):
        veri = taslak._json_oku(yol)
        kimlik = veri.get("kimlik") if isinstance(veri, dict) else None
        if isinstance(kimlik, dict) and kimlik.get("kod"):
            sonuc[kimlik["kod"]] = kimlik
    return sonuc


def ana_liste_satirlari(profil: dict[str, Any], cevap: dict[str, Any], kok: str) -> list[dict[str, Any]]:
    """Plandaki her dokuman bir satirdir. Onay kaydi olmadigi icin durum Taslak, yururluk tarihi bostur."""
    d = taslak._Doldurucu(profil, cevap)
    kayit, kimlikler = _kayit_bilgisi(d), _kaynak_kimlikleri(kok)
    sistem = next((s["ad"] for s in profil.get("sistemler") or [] if isinstance(s, dict) and s.get("tur") == "dokuman"), "")
    maddeler: dict[str, list[str]] = {}
    for std, surum in madde_matrisi._standartlar(profil).items():
        for m in madde_matrisi.maddeler_yukle(std, surum):
            for dok in m["dokuman"]:
                maddeler.setdefault(dok, []).append(m["no"])
    satirlar = []
    for kod, ad in d.plan.items():
        k = kimlikler.get(kod, {})
        sahip, saklama = kayit.get(kod, (cevap["roller"]["sistem_sorumlusu"], "5 yıl"))
        tur = next((v for p, v in _TUR.items() if p in kod.split("-")), "Form")
        if ad == "Kapsam Beyanı" or tur in ("Form", "Liste"):
            erisim = sahip if kod == d.bag("yetkinlik") else "Süreç sahipleri"
        else:
            erisim = k.get("erisim_grubu") or "Tüm Çalışanlar"
        erisim = f"{erisim} ({sistem})" if sistem else erisim
        satirlar.append({
            "kod": kod, "ad": ad, "tur": tur, "sahip": k.get("sahip_rol") or sahip, "revizyon": k.get("revizyon") or "00",
            "erisim": erisim, "saklama": k.get("saklama_suresi") or saklama, "gizlilik": k.get("gizlilik") or "İç Kullanım",
            "madde": ", ".join(dict.fromkeys(maddeler.get(kod, []))), "hazirlayan": k.get("hazirlayan") or cevap["hazirlayan"],
            "onaylayan": k.get("onaylayan") or cevap["onaylayan"], "durum": "Taslak", "ortam": "Elektronik"})
    return satirlar


# Uretecler ayni bilgiye farkli baslik verir
_ANA_LISTE_BASLIKLARI = {
    "Doküman Kodu": "kod", "Doküman No": "kod", "Doküman Adı": "ad", "Tür": "tur", "Tip": "tur", "Sahibi": "sahip",
    "Revizyon No": "revizyon", "Revizyon": "revizyon", "Dağıtım": "erisim", "Dağıtım / Erişim": "erisim",
    "Saklama Süresi": "saklama", "Gizlilik": "gizlilik", "İlgili Madde": "madde", "İlgili Madde/Kontrol": "madde",
    "Hazırlayan": "hazirlayan", "Onaylayan": "onaylayan", "Durum": "durum", "Ortam": "ortam"}


def _kunye_yaz(wb: Any, cevap: dict[str, Any], sahip: str, saklama: str) -> bool:
    """Bilgi sayfasindaki bos sahip, saklama suresi ve onay hucrelerini doldurur."""
    alanlar = {"Sahip (Rol)": sahip, "Saklama Süresi": saklama, "Hazırlayan": cevap["hazirlayan"],
               "Kontrol Eden": cevap["kontrol_eden"], "Onaylayan": cevap["onaylayan"]}
    degisti = False
    for satir in wb.worksheets[0].iter_rows(min_row=1, max_row=30, min_col=2, max_col=3):
        deger = alanlar.get(satir[0].value)
        if deger and not satir[1].value:
            satir[1].value, degisti = deger, True
    return degisti


# ------------------------------------------------------------------ yillik tetkik programi
_AYLAR = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]
_IZGARA_SUTUNLARI = ("Madde / Süreç", "Madde / Süreç / Alan", "Madde / Süreç / Kanal")
_MATRIS_SUTUNU = "Standart Maddesi / Kontrol"
_PROGRAM_BASLIKLARI = {
    "Tetkik No": "no", "Tetkik Edilen Süreç / Birim": "süreç", **dict.fromkeys(_IZGARA_SUTUNLARI, "süreç"), "Dönem": "dönem",
    "Planlanan Tarih": "planlanan tarih", "Tetkik Kriteri": "ölçüt", "Kapsam": "kapsam", "Tetkikçi": "tetkikçi",
    "Tetkikçi (rol)": "tetkikçi", "Tetkikçi(ler)": "tetkikçi", "Bölüm": "birim", "Birim": "birim", "Durum": "durum"}
# Programin standardi kodundaki alan kisaltmasindan bulunur; YS-PN-03 (entegre ortak program) hepsini sayar
_PROGRAM_STANDARDI = {"BG": "iso-27001", "KY": "iso-9001", "ÇY": "iso-14001", "İG": "iso-45001", "MM": "iso-10002",
                      "İS": "iso-22301", "HY": "iso-20000-1", "YZ": "iso-42001", "KV": "iso-27701",
                      **{p["kisaltma"]: p["kod"] for p in standart_paketi.paketler()}}
_SONRADAN = ("Gerçekleşen", "Bulgu", "Rapor No", "Tarafsızlık")     # tetkik yapildiktan sonra dolan sutunlar
_PROGRAM_YARDIMI = (
    "Sayfada 'Tetkik Edilen Süreç / Birim' veya 'Madde / Süreç' başlığı olmalı ve başlık satırı dondurulmalı. "
    "Tanınan diğer başlıklar: Tetkik No, Dönem, Planlanan Tarih, Tetkik Kriteri, Kapsam, Tetkikçi, Durum. "
    "Kapsam matrisi sayfasında 'Standart Maddesi / Kontrol', Q1, Q2, Q3, Q4 başlıkları olur.")


def _satir_maddeleri(etiket: str) -> list[str]:
    """'Ek A.5' -> ['A.5']; '7.2–7.4 Yetkinlik' -> ['7.2', '7.3', '7.4']."""
    metin = re.sub(r"^(?:Madde|Ek) ", "", etiket)
    if aralik := re.match(r"(\d+(?:\.\d+)*)\.(\d+)\s*[-–]\s*(?:\d+\.)*(\d+)", metin):
        ust, ilk, son = aralik.groups()
        return [f"{ust}.{i}" for i in range(int(ilk), int(son) + 1)]
    m = madde_matrisi._NO_RE.fullmatch(metin)
    return [m.group(1)] if m else []


def _atiflar(plan: list[dict[str, str]], surecler: dict[str, dict[str, Any]], std: str | None,
             ek_a: bool) -> list[tuple[str, str, int]]:
    """[(standart, atif, ay)]; std verilmisse yalniz o standart. Ek A satirlari yalniz ISO/IEC 27001'indir."""
    return [(o["std"], atif, int(x["ay"][5:])) for x in plan for o in surecler[x["surec"]]["standart"]
            if std in (None, o["std"]) and (not ek_a or o["std"] == "iso-27001") for atif in o["maddeler"]]


def _satiri_coz(etiket: str, plan: list[dict[str, str]], surecler: dict[str, dict[str, Any]], std: str | None,
                surumler: dict[str, str]) -> tuple[list[int], list[str]]:
    """(satirin isaretlenecegi aylar, satir isaretliyse kartlarda gecmeyen alt maddeler)."""
    aranan = _satir_maddeleri(etiket)
    atiflar = _atiflar(plan, surecler, std, etiket.startswith("Ek A"))
    aylar = sorted({ay for _, atif, ay in atiflar if madde_matrisi._eslesen(atif, aranan)})
    if not aylar:
        return [], []
    eksik = []
    for s in [std] if std else list(surumler):
        if etiket.startswith("Ek A") and s != "iso-27001" or s not in surumler:
            continue
        maddeler = {m["no"]: m["ad"] for m in madde_matrisi.maddeler_yukle(s, surumler[s])}
        altlar = [n for n in maddeler if any(n == a or n.startswith(a + ".") for a in aranan)]
        gecen = {n for x, atif, _ in atiflar if x == s for n in madde_matrisi._eslesen(atif, altlar)}
        eksik += [f"{n} {maddeler[n]}" for n in altlar if n not in gecen]
    return aylar, eksik


def _program_satiri(x: dict[str, str], s: dict[str, Any], std: str | None) -> dict[str, str]:
    olcut = [f"{surec.standart_adi(o['std'])}: {', '.join(o['maddeler'])}" for o in s["standart"]
             if std in (None, o["std"])]
    yil, ay = x["ay"].split("-")
    return {"süreç": s["ad"], "dönem": f"{yil} Q{(int(ay) + 2) // 3}", "planlanan tarih": f"{ay}.{yil}",
            "ölçüt": "; ".join([*olcut, f"{s['kart']} süreç kartı"]), "kapsam": f"{s['baslangic']} – {s['bitis']}",
            "tetkikçi": x["tetkikci"], "birim": s.get("birim") or s["sahip_rol"], "durum": "Planlandı"}


def _programi_yaz(wb: Any, kod: str, plan: list[dict[str, str]], surecler: dict[str, dict[str, Any]],
                  surumler: dict[str, str]) -> tuple[list[str], bool]:
    """Bos programi ve kapsam matrisini doldurur; (notlar, dosya degisti mi)."""
    program, matris, dolu = None, None, False
    for ws, satir in form_doldur._veri_sayfalari(wb).values():
        basliklar = form_doldur.basliklar(ws, satir)
        etiket = next((b for b in (*_IZGARA_SUTUNLARI, _MATRIS_SUTUNU) if b in basliklar), None)
        if etiket == _MATRIS_SUTUNU:
            matris = (ws, satir, basliklar, etiket)
        elif etiket or "Tetkik Edilen Süreç / Birim" in basliklar:
            program = (ws, satir, basliklar, etiket)
        else:
            continue
        dolu = dolu or any(not form_doldur._bos(v) for _, d in form_doldur.oku(ws, satir)
                           for b, v in d.items() if b != etiket)
    if not program:
        return [f"{kod}: tanınan program sayfası yok, doldurulmadı. {_PROGRAM_YARDIMI}"], False
    if dolu:
        return [f"{kod}: program dolu, dokunulmadı"], False

    ws, satir, basliklar, etiket = program
    std = _PROGRAM_STANDARDI.get(kod.split("-")[1])
    ilk_yil = plan[0]["ay"][:4]                 # plan aya gore sirali
    ilk_yilin = [x for x in plan if x["ay"].startswith(ilk_yil)]
    ay_sutunlu = set(_AYLAR) <= set(basliklar)  # ay sutunu yili tasimaz: yalniz ilk yil yazilir
    yazilacak = ilk_yilin if ay_sutunlu else plan
    notlar, bos, alt_eksik = [], [], []
    if etiket:                                  # aylik izgara: madde satirlari kapsam matrisidir
        for r, d in form_doldur.oku(ws, satir):
            ad = str(d[etiket])
            aylar, eksik_alt = _satiri_coz(ad, ilk_yilin, surecler, std, surumler)
            aylar = [a for a in aylar if _AYLAR[a - 1] in basliklar]
            for a in aylar:
                ws.cell(r, basliklar[_AYLAR[a - 1]]).value = "P"
            if not aylar:
                bos.append(ad)
            alt_eksik += eksik_alt
    kayitlar, sira = [], collections.Counter()
    for x in yazilacak:
        yil = x["ay"][:4]
        sira[yil] += 1
        degerler = {**_program_satiri(x, surecler[x["surec"]], std), "no": f"T-{yil}-{sira[yil]:02d}"}
        kayit = {b: degerler[a] for b, a in _PROGRAM_BASLIKLARI.items() if b in basliklar}
        if (ay := _AYLAR[int(x["ay"][5:]) - 1]) in basliklar:
            kayit[ay] = "P"
        kayitlar.append(kayit)
    yazilan, atlanan = form_doldur.yaz(ws, satir, kayitlar)
    for r in yazilan:
        form_doldur._yukseklik_ver(ws, r)
    notlar.append(f"{kod}: {len(yazilan)} tetkik yazıldı")

    var = {a for b, a in _PROGRAM_BASLIKLARI.items() if b in basliklar}
    eksik = [a for a in ("dönem", "planlanan tarih", "ölçüt", "kapsam", "tetkikçi", "durum") if a not in var]
    if ay_sutunlu:                              # ay sutunu tarihi tasir, yili tasimaz
        eksik = [a for a in eksik if a not in ("dönem", "planlanan tarih")] + ["yıl"]
    if eksik:
        notlar.append(f"{kod}: sütunu olmadığı için yazılmadı: {', '.join(eksik)}")
    if atlanan:
        notlar.append(f"{kod}: yazılamayan başlık: {', '.join(sorted(atlanan))}")

    if matris:
        ws, satir, basliklar, etiket = matris
        for r, d in form_doldur.oku(ws, satir):
            ad = str(d[etiket])
            aylar, eksik_alt = _satiri_coz(ad, ilk_yilin, surecler, std, surumler)
            for a in aylar:
                ws.cell(r, basliklar[f"Q{(a + 2) // 3}"]).value = "X"
            if not aylar:
                bos.append(ad)
            alt_eksik += eksik_alt
    if len(ilk_yilin) < len(plan):
        sonraki = ", ".join(sorted({x["ay"][:4] for x in plan} - {ilk_yil}))
        notlar.append(f"{kod}: kapsam matrisi yalnız {ilk_yil} yılından dolduruldu"
                      + (f"; {sonraki} satırları yazılmadı, o yılın programına ekleyin" if ay_sutunlu else ""))
    if bos:
        notlar.append(f"{kod}: hiçbir süreç kartında geçmeyen satır boş bırakıldı: {'; '.join(bos)}")
    if alt_eksik:
        notlar.append(f"{kod}: satırı işaretlendi ama süreç kartlarında geçmeyen alt maddeler: "
                      f"{'; '.join(dict.fromkeys(alt_eksik))}")

    ws, satir, basliklar, etiket = program
    yazilan_basliklar = {b for k in kayitlar for b in k} | set(_AYLAR) | {etiket}
    bos_sutunlar = [b for b in basliklar if b not in yazilan_basliklar]
    elle = [b for b in bos_sutunlar if not b.startswith(_SONRADAN)]
    sonradan = [b for b in bos_sutunlar if b.startswith(_SONRADAN)]
    if elle:
        notlar.append(f"{kod}: elle doldurulacak sütunlar: {', '.join(elle)}")
    if sonradan:
        notlar.append(f"{kod}: tetkikten sonra dolacak: {', '.join(sonradan)}")
    return notlar, True


_FORM_KLASORLERI = ("04_Formlar_ve_Listeler", "05_Planlar", "00_Kapsam_ve_El_Kitabi")


def _arsivde(yol: str, kok: str) -> bool:
    """kok altinda '_to_delete' klasoru ya da 'arşiv' / 'eski' ile baslayan sozcuk var mi (Eskişehir sayilmaz)."""
    ad = hafiza._tr_lower(os.path.dirname(os.path.relpath(yol, kok))).replace("ı", "i").replace("ş", "s")
    return bool(re.search(r"(?<![^\W\d_])(?:arsiv|eski(?!sehir))|_to_delete", ad))


def _form_dosyalari(kod: str, klasor: str) -> list[str]:
    """Form komutun klasorunde, yoksa yanindaki set klasorlerindedir. Ust klasorun kalanina (firmanin ozgun
    belgeleri, ornekler, baska set) bakilmaz: bulunan dosyanin uzerine yazilir."""
    klasor = os.path.abspath(klasor)
    for yer in (klasor, *(os.path.join(os.path.dirname(klasor), ad) for ad in _FORM_KLASORLERI)):
        if yollar := sorted(glob.glob(os.path.join(glob.escape(yer), f"{kod} *.xlsx"))):
            return yollar
    return []


def _program_dosyalari(kod: str, klasor: str) -> list[str]:
    """Program formlardan ayri klasorde durabilir (05_Planlar): once klasor, sonra set klasoru."""
    klasor = os.path.abspath(klasor)
    set_klasoru = os.path.dirname(klasor)
    for kok in (klasor, set_klasoru):
        bulunan = glob.glob(os.path.join(glob.escape(kok), "**", f"{kod} *.xlsx"), recursive=True)
        if yollar := sorted(y for y in bulunan if not _arsivde(y, set_klasoru)):
            return yollar
    return []


def tetkik_programini_doldur(profil: dict[str, Any], cevap: dict[str, Any], kok: str, klasor: str,
                             notlar: list[str]) -> None:
    """Plandaki yillik tetkik programlarini tetkik_plani'ndan doldurur; iletileri notlar'a ekler."""
    from openpyxl import load_workbook
    for kod in taslak.tetkik_programlari(profil):
        yollar = _program_dosyalari(kod, klasor)
        if not yollar:
            notlar.append(f"{kod}: program dosyası yok. Dosyanın adı '{kod} ' ile başlar ve uzantısı .xlsx olur. "
                          f"{_PROGRAM_YARDIMI} Dosyayı ürettikten sonra bu komutu yeniden çalıştırın.")
        elif not cevap.get("tetkik_plani"):
            notlar.append(f"{kod}: profilde süreç kaydı yok, program doldurulmadı")
        else:
            surecler = {s["no"]: s for s in surec.surecleri_yukle(kok, profil)}
            plan = sorted(cevap["tetkik_plani"], key=lambda x: x["ay"])
            for yol in yollar:
                wb = load_workbook(yol)
                yeni, degisti = _programi_yaz(wb, kod, plan, surecler, madde_matrisi._standartlar(profil))
                if degisti:
                    wb.save(yol)
                notlar += yeni


def formlari_tamamla(profil: dict[str, Any], cevap: dict[str, Any], kok: str, klasor: str,
                     notlar: list[str]) -> None:
    """Kayit ureteclerinin bastigi formlarin kunyesini ve YS-FR-05'in ic dokuman satirlarini yazar.

    Iletiler notlar'a yazildikca eklenir; bir dosya kaydedilemezse oncekiler kaybolmaz.
    """
    from openpyxl import load_workbook
    d = taslak._Doldurucu(profil, cevap)
    ana = d.bag("dokuman_listesi")
    for kod, (sahip, saklama) in _kayit_bilgisi(d).items():
        for yol in _form_dosyalari(kod, klasor):       # YS-FR-01 05_Planlar klasöründedir
            wb = load_workbook(yol)
            degisti = _kunye_yaz(wb, cevap, sahip, saklama)
            ileti = ""
            if kod == ana:
                ad, (ws, satir) = next(iter(form_doldur._veri_sayfalari(wb).items()))
                if not form_doldur.oku(ws, satir):
                    basliklar = form_doldur.basliklar(ws, satir)
                    veri = [{b: x[_ANA_LISTE_BASLIKLARI[b]] for b in basliklar if b in _ANA_LISTE_BASLIKLARI}
                            for x in ana_liste_satirlari(profil, cevap, kok)]
                    _, atlanan = form_doldur.yaz(ws, satir, veri)
                    for r, _x in form_doldur.oku(ws, satir):
                        form_doldur._yukseklik_ver(ws, r)
                    ileti = (f"{kod}: {ad} sayfasına {len(veri)} doküman yazıldı"
                             + (f"; yazılamayan başlık: {', '.join(sorted(atlanan))}" if atlanan else ""))
                    degisti = True
            if degisti:
                wb.save(yol)
            if ileti:
                notlar.append(ileti)
    if ana and not _form_dosyalari(ana, klasor):
        notlar.append(f"{ana}: form henüz yok; kayıt üretecini çalıştırdıktan sonra bu komutu yeniden çalıştırın")
    tetkik_programini_doldur(profil, cevap, kok, klasor, notlar)


URETICI = {"YS-FR-02": (soru_listesi, ".xlsx"), "YS-FR-03": (ygg_tutanagi, ".docx")}


class _ArgParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        print(f"HATA: {message}", file=sys.stderr)
        raise SystemExit(1)


def main(argv: list[str] | None = None) -> int:
    for akim in (sys.stdout, sys.stderr):
        if hasattr(akim, "reconfigure"):
            akim.reconfigure(encoding="utf-8", errors="replace")
    ap = _ArgParser(description="YS-FR-02 ve YS-FR-03 boş kayıt formlarını üretir.")
    ap.add_argument("--profil", required=True)
    ap.add_argument("--cikti", required=True)
    ap.add_argument("--cevap", help="varsayılan: 00_HAFIZA/taslak_cevaplari.json")
    ap.add_argument("--hangi", default=",".join(URETICI))
    a = ap.parse_args(argv)
    try:
        profil = hafiza.profil_oku(a.profil)
        if ys_dil.profil_dili(profil)[0] != "tr":
            print("Bu üretici yalnız Türkçedir. İngilizce projede YS-FR-02 ve YS-FR-03'ü siz üretin.")
            if programlar := taslak.tetkik_programlari(profil):
                print(f"Yıllık tetkik programı {', '.join(programlar)} doldurulmadı; programı ve kapsam matrisini "
                      "elle doldurun.")
            return 0
        secim = [x.strip() for x in a.hangi.split(",") if x.strip()]
        if bilinmeyen := [x for x in secim if x not in URETICI]:
            raise ValueError(f"bilinmeyen form: {', '.join(bilinmeyen)}")
        cevap = taslak._json_oku(a.cevap or os.path.join(hafiza.proje_koku(a.profil), "00_HAFIZA", taslak.CEVAP_DOSYASI))
        bilgi = hafiza.uretec_ek_bilgi(profil, a.profil)
    except (OSError, ValueError) as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 1
    if hatalar := taslak.cevap_hatalari(profil, cevap, hafiza.proje_koku(a.profil)):
        print("\n".join(f"RET: {h}" for h in hatalar) + "\nHiçbir dosya yazılmadı.", file=sys.stderr)
        return 2
    os.makedirs(a.cikti, exist_ok=True)
    plan = taslak._plan(profil)
    for kod in secim:
        if kod not in plan:
            print(f"{kod}: planda yok, atlandı")
            continue
        uret, uzanti = URETICI[kod]
        yol = os.path.join(a.cikti, dosya_adi(f"{kod} {plan[kod]}{uzanti}"))
        if os.path.exists(yol):
            print(f"{kod}: korundu, dosya var ({yol})")
            continue
        try:
            uret(profil, cevap, bilgi, yol)
        except ValueError as exc:
            print(f"HATA: {kod}: {exc}", file=sys.stderr)
            return 1
        print(f"{kod}: {yol}")
    notlar: list[str] = []
    try:
        formlari_tamamla(profil, cevap, str(hafiza.proje_koku(a.profil)), a.cikti, notlar)
    except (OSError, ValueError) as exc:
        print("\n".join(notlar))
        print(f"HATA: {exc}. Dosya Excel'de açıksa kapatıp komutu yeniden çalıştırın." if isinstance(exc, PermissionError)
              else f"HATA: {exc}", file=sys.stderr)
        return 1
    print("\n".join(notlar))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
