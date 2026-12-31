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

Kullanim:
    python ortak_formlar.py --profil <proje_profili.json> --cikti <04_Formlar_ve_Listeler> [--hangi YS-FR-02,YS-FR-03]

Cikis kodlari: 0 tamam; 2 cevaplar eksik, dosya yazilmadi; 1 kullanim hatasi.
"""
from __future__ import annotations

import argparse
import glob
import os
import sys
from typing import Any

_BU_KLASOR = os.path.dirname(os.path.abspath(__file__))
if _BU_KLASOR not in sys.path:
    sys.path.insert(0, _BU_KLASOR)

import form_doldur  # noqa: E402
import hafiza  # noqa: E402
import madde_matrisi  # noqa: E402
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
_TUR = {"EK": "El Kitabı", "PL": "Politika", "PR": "Prosedür", "TL": "Talimat", "PN": "Plan", "FR": "Form", "LS": "Liste"}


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


def formlari_tamamla(profil: dict[str, Any], cevap: dict[str, Any], kok: str, klasor: str) -> list[str]:
    """Kayit ureteclerinin bastigi formlarin kunyesini ve YS-FR-05'in ic dokuman satirlarini yazar."""
    from openpyxl import load_workbook
    d = taslak._Doldurucu(profil, cevap)
    ana, notlar = d.bag("dokuman_listesi"), []
    for kod, (sahip, saklama) in _kayit_bilgisi(d).items():
        for yol in sorted(glob.glob(os.path.join(glob.escape(klasor), f"{kod} *.xlsx"))):
            wb = load_workbook(yol)
            degisti = _kunye_yaz(wb, cevap, sahip, saklama)
            if kod == ana:
                ad, (ws, satir) = next(iter(form_doldur._veri_sayfalari(wb).items()))
                if not form_doldur.oku(ws, satir):
                    basliklar = form_doldur.basliklar(ws, satir)
                    veri = [{b: x[_ANA_LISTE_BASLIKLARI[b]] for b in basliklar if b in _ANA_LISTE_BASLIKLARI}
                            for x in ana_liste_satirlari(profil, cevap, kok)]
                    _, atlanan = form_doldur.yaz(ws, satir, veri)
                    for r, _x in form_doldur.oku(ws, satir):
                        form_doldur._yukseklik_ver(ws, r)
                    notlar.append(f"{kod}: {ad} sayfasına {len(veri)} doküman yazıldı"
                                  + (f"; yazılamayan başlık: {', '.join(sorted(atlanan))}" if atlanan else ""))
                    degisti = True
            if degisti:
                wb.save(yol)
    if ana and not glob.glob(os.path.join(glob.escape(klasor), f"{ana} *.xlsx")):
        notlar.append(f"{ana}: form henüz yok; kayıt üretecini çalıştırdıktan sonra bu komutu yeniden çalıştırın")
    return notlar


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
            return 0
        secim = [x.strip() for x in a.hangi.split(",") if x.strip()]
        if bilinmeyen := [x for x in secim if x not in URETICI]:
            raise ValueError(f"bilinmeyen form: {', '.join(bilinmeyen)}")
        cevap = taslak._json_oku(a.cevap or os.path.join(hafiza.proje_koku(a.profil), "00_HAFIZA", taslak.CEVAP_DOSYASI))
        bilgi = hafiza.uretec_ek_bilgi(profil, a.profil)
    except (OSError, ValueError) as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 1
    if hatalar := taslak.cevap_hatalari(profil, cevap):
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
    print("\n".join(formlari_tamamla(profil, cevap, str(hafiza.proje_koku(a.profil)), a.cikti)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
