#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ys_risk.py — Ortak seviye kurali: 5x5 tablo, kabul makami, gerekce ve risk karti.

27001, 27701, 42001, 22301 ve 20000-1 risk formlari seviyeyi buradan alir. Etki olcutleri
her standardin kendi formundadir; burada yalniz puandan seviyeye gecis vardir.

Kurallar: etkiler toplanmaz, en yuksegi alinir. Eksik puan "EKSİK" sonucu verir. Etki 5
hicbir olasilikta "Düşük" olamaz. Kirilgan grup gibi nedenler seviyeyi en cok bir basamak
yukseltir. Tablo formun "Seviye Tablosu" sayfasindadir; hucre degisince seviyeler degisir.
"""
from __future__ import annotations

from typing import Sequence

from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

import standart_paketi
from ys_xlsx import GRI, ILK_VERI, KIRMIZI, SARI, YESIL, Cevirmen, YSKayit, satir_sayisi, tarih_bicimi_sec

DUSUK, ORTA, YUKSEK, EKSIK = "Düşük", "Orta", "Yüksek", "EKSİK"
MATRIS: dict[int, tuple[str, ...]] = {      # etki: olasilik 1..5
    5: (ORTA, YUKSEK, YUKSEK, YUKSEK, YUKSEK),
    4: (DUSUK, ORTA, ORTA, YUKSEK, YUKSEK),
    3: (DUSUK, DUSUK, ORTA, ORTA, YUKSEK),
    2: (DUSUK, DUSUK, DUSUK, ORTA, ORTA),
    1: (DUSUK, DUSUK, DUSUK, DUSUK, DUSUK),
}
OLASILIK_TANIMI = {5: "Ayda bir veya daha sık beklenir", 4: "Çeyrekte bir beklenir", 3: "Yılda bir beklenir",
                   2: "2-5 yılda bir beklenir", 1: "5 yılda birden az beklenir"}
TABLO_SAYFASI = "Seviye Tablosu"
KART_SAYFASI = "Risk Kartı"
MAKAM = ("Risk sahibi", "Risk sahibi + Üst yönetim")      # planı ve artık riski risk sahibi onaylar (27001 6.1.3 f)
SEVIYE_RENKLERI = {YUKSEK: KIRMIZI, ORTA: SARI, DUSUK: YESIL, EKSIK: GRI}
_TABLO = f"'{TABLO_SAYFASI}'!$B${ILK_VERI}:$F${ILK_VERI + 4}"


def seviye(olasilik: int | None, etkiler: Sequence[int | None], yukselt: bool = False) -> str:
    """Excel formulunun Python karsiligi; butun etkiler zorunlu sayilir."""
    puanlar = [olasilik, *etkiler]
    if all(p is None for p in puanlar):
        return ""
    if any(p is None for p in puanlar):
        return EKSIK
    sonuc = MATRIS[max(etkiler)][olasilik - 1]
    return {DUSUK: ORTA}.get(sonuc, YUKSEK) if yukselt else sonuc


def _h(baslik: str) -> str:
    return f"[{baslik}]{{r}}"


def _maks(etkiler: Sequence[str]) -> str:
    return f"MAX({','.join(map(_h, etkiler))})"


def _tablo_sonucu(olasilik: str, etkiler: Sequence[str]) -> str:
    return f"INDEX({_TABLO},6-{_maks(etkiler)},{_h(olasilik)})"


def seviye_formulu(olasilik: str, etkiler: Sequence[str], yukselt: str | None = None,
                   zorunlu: dict[str, str] | None = None, eksik: str | None = None) -> str:
    """zorunlu: {etki basligi: kosul}; kosul saglanmiyorsa o etkinin bos olmasi eksik sayilmaz.

    eksik: puanlar tam olsa da sonucu "EKSİK" yapan ek kosul (yanitlanmamis soru).
    """
    zorunlu = zorunlu or {}
    bos = [f'{_h(olasilik)}=""'] + [f'AND({zorunlu[e]},{_h(e)}="")' if e in zorunlu else f'{_h(e)}=""'
                                    for e in etkiler]
    if set(etkiler) <= set(zorunlu):
        bos.append(f"COUNT({','.join(map(_h, etkiler))})=0")
    bos += [eksik] if eksik else []
    tablo = _tablo_sonucu(olasilik, etkiler)
    if yukselt:
        tablo = f'IF({yukselt},IF({tablo}="{DUSUK}","{ORTA}","{YUKSEK}"),{tablo})'
    return (f'=IF(COUNT({",".join(map(_h, [olasilik, *etkiler]))})=0,"",'
            f'IF(OR({",".join(bos)}),"{EKSIK}",{tablo}))')


def _sonucsuz(seviye_basligi: str) -> str:
    return f'OR({_h(seviye_basligi)}="",{_h(seviye_basligi)}="{EKSIK}")'


def kabul_formulu(seviye_basligi: str, etkiler: Sequence[str], makam: tuple[str, str] = MAKAM,
                  gecerli: str = "", en_yuksek: str = "", ust_roller: Sequence[str] = ()) -> str:
    """makam: (olagan, Yüksek veya etki 5). gecerli / en_yuksek: artik puan varsa kullanilacak ifadeler.

    ust_roller: Risk Sahibi bunlardan biriyse seviye ne olursa olsun makam[1] (kendi riskini tek basina kabul edemez).
    """
    sahip = "".join(f',{_h("Risk Sahibi")}="{r}"' for r in ust_roller)
    return (f'=IF({_sonucsuz(seviye_basligi)},"",IF(OR({gecerli or _h(seviye_basligi)}="{YUKSEK}",'
            f'{en_yuksek or _maks(etkiler)}=5{sahip}),"{makam[1]}","{makam[0]}"))')


def gerekce_formulu(seviye_basligi: str, olasilik: str, etkiler: Sequence[str],
                    nedenler: Sequence[tuple[str, str]] = (), yukselt: str | None = None) -> str:
    """Seviyenin tablo disi nedeni: etki 5 tabani veya bir basamak yukseltme (yukseltme bir kez yazilir)."""
    parca = [f'IF(AND({_maks(etkiler)}=5,{_h(olasilik)}=1),"Etki 5 en az Orta sayılır. ","")']
    parca += [f'IF({kosul},"{metin}","")' for kosul, metin in nedenler]
    if yukselt:
        parca.append(f'IF({yukselt},IF({_tablo_sonucu(olasilik, etkiler)}="{YUKSEK}",'
                     '"Tablo sonucu zaten Yüksek. ","Bir basamak yükseltildi. "),"")')
    return f'=IF({_sonucsuz(seviye_basligi)},"",TRIM({"&".join(parca)}))'


def uyari_formulu(no: str, kosullar: Sequence[tuple[str, str]]) -> str:
    return f'=IF({_h(no)}="","",TRIM({"&".join(f"""IF({k},"{m} ","")""" for k, m in kosullar)}))'


def seviye_renklendir(k: YSKayit, sayfa: str, basliklar: Sequence[str]) -> None:
    ws, idx = k.sayfa_al(sayfa)
    for b in basliklar:
        harf = get_column_letter(idx[b])
        _renk(k, ws, f"{harf}{ILK_VERI}:{harf}500")


def _renk(k: YSKayit, ws, aralik: str) -> None:
    for ad, renk in SEVIYE_RENKLERI.items():
        ws.conditional_formatting.add(aralik, CellIsRule(
            operator="equal", formula=[f'"{k.c(ad)}"'], fill=PatternFill("solid", fgColor=renk, bgColor=renk)))


def matris_sayfasi(k: YSKayit, etki_tanimlari: dict[str, Sequence[str]]) -> None:
    """etki_tanimlari: {sutun basligi: [5, 4, 3, 2, 1 icin tanim]}."""
    satirlar = [[e, *MATRIS[e], f"{e}: ", *("" for _ in etki_tanimlari)] for e in range(5, 0, -1)]
    k.sayfa(TABLO_SAYFASI, ["Etki / Olasılık", "1", "2", "3", "4", "5", "Olasılık tanımı", *etki_tanimlari],
            satirlar, genislikler=[12, 9, 9, 9, 9, 9, 32, *[42] * len(etki_tanimlari)],
            notlar={"Etki / Olasılık": "Seviye hücrelerini üst yönetim onaylar. Hücre değişince bütün satırların "
                                       "seviyesi değişir. Etki 5 satırına Düşük yazılmaz."})
    ws, _ = k.sayfa_al(TABLO_SAYFASI)
    for i, e in enumerate(range(5, 0, -1)):
        for j, metin in enumerate([OLASILIK_TANIMI[e], *(t[i] for t in etki_tanimlari.values())], start=7):
            ws.cell(ILK_VERI + i, j).value = f"{e}: {k.c(metin)}"
        for j in range(1, 7):
            ws.cell(ILK_VERI + i, j).alignment = Alignment(horizontal="center", vertical="center")
    dv = DataValidation(type="list", formula1='"' + ",".join(k.c(x) for x in (DUSUK, ORTA, YUKSEK)) + '"')
    ws.add_data_validation(dv)
    dv.add(f"B{ILK_VERI}:F{ILK_VERI + 4}")
    _renk(k, ws, f"B{ILK_VERI}:F{ILK_VERI + 4}")


def sutun_bicimi(k: YSKayit, sayfa: str, tarihler: Sequence[str] = (), puanlar: Sequence[str] = ()) -> None:
    """Tarih sutunlarina tarih bicimi verir, puanlari ortalar."""
    ws, idx = k.sayfa_al(sayfa)
    for r in range(ILK_VERI, ws.max_row + 1):
        for t in tarihler:
            ws.cell(r, idx[t]).number_format = "DD.MM.YYYY"
        for p in puanlar:
            ws.cell(r, idx[p]).alignment = Alignment(horizontal="center", vertical="top")


def kosullu_basliklar(k: YSKayit, sayfa: str, basliklar: Sequence[str]) -> None:
    """Yalniz durum varsa doldurulan sutunlarin basligini vurgu rengiyle ayirir."""
    ws, idx = k.sayfa_al(sayfa)
    for b in basliklar:
        ws.cell(ILK_VERI - 1, idx[b]).fill = PatternFill("solid", fgColor=k.palet["vurgu"])


def risk_karti(k: YSKayit, sayfa: str, tarihler: Sequence[str] = (), ad: str = KART_SAYFASI,
               ek: Sequence[tuple[str, str]] = ()) -> None:
    """Secilen kaydin butun alanlarini tek dikey sayfada gosterir.

    ek: alanlarin altina eklenen (etiket, formul) satirlari; secilen numara $B$3 hucresindedir.
    """
    kaynak, idx = k.sayfa_al(sayfa)
    no, *alanlar = idx
    ws = k.wb.create_sheet(k.c.sayfa(ad))
    k._yazdirma(ws, yatay=False)
    son = kaynak.max_row
    ws["A1"] = k.c(ad)
    ws["A1"].font = Font(size=16, bold=True, color=k.palet["ana"])
    ws["A3"], ws["B3"] = k.c(no), kaynak.cell(ILK_VERI, 1).value or None
    ws["A3"].font = ws["B3"].font = Font(size=12, bold=True)
    ws["B3"].border = k._kenar
    dv = DataValidation(type="list", formula1=f"'{kaynak.title}'!$A${ILK_VERI}:$A${son}")
    ws.add_data_validation(dv)
    dv.add("B3")
    for r, alan in enumerate(alanlar, start=ILK_VERI):
        harf = get_column_letter(idx[alan])
        deger = (f"INDEX('{kaynak.title}'!${harf}${ILK_VERI}:${harf}${son},"
                 f"MATCH($B$3,'{kaynak.title}'!$A${ILK_VERI}:$A${son},0))")
        ws.cell(r, 1, k.c(alan)).font = Font(size=10, bold=True, color="FFFFFF")
        ws.cell(r, 1).fill = k._ana_dolgu
        ws.cell(r, 2, f'=IF($B$3="","",IFERROR(IF({deger}="","—",{deger}),""))').font = Font(size=10)
        if alan in tarihler or tarih_bicimi_sec(alan):
            ws.cell(r, 2).number_format = tarih_bicimi_sec(alan) or "DD.MM.YYYY"
        genis = (kaynak.column_dimensions[harf].width or 0) >= 26
        satir = max((satir_sayisi(kaynak.cell(i, idx[alan]).value, 56) for i in range(ILK_VERI, son + 1)
                     if not str(kaynak.cell(i, idx[alan]).value or "").startswith("=")), default=1)
        ws.row_dimensions[r].height = max(42 if genis else 19, 14 * satir + 5)
    for r, (etiket, formul) in enumerate(ek, start=ILK_VERI + len(alanlar)):
        ws.cell(r, 1, k.c(etiket)).font = Font(size=10, bold=True, color=k.palet["ana"])
        ws.cell(r, 2, k.c.formul(formul)).font = Font(size=10)
        ws.row_dimensions[r].height = 28
    for r in range(ILK_VERI, ILK_VERI + len(alanlar) + len(ek)):
        for c in (1, 2):
            ws.cell(r, c).border = k._kenar
            ws.cell(r, c).alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws.column_dimensions["A"].width, ws.column_dimensions["B"].width = 34, 62
    ws.page_setup.fitToHeight = 1


# ------------------------------------------------------------ carpimli liste (9001, 10002, 14001, 45001)
def oncelik_formulu(skor: str, puanlar: Sequence[str], yuksek: int = 15, orta: int = 8) -> str:
    """Skor bos ama puanlardan biri doluysa EKSİK; seviye esiklerden okunur."""
    s = _h(skor)
    return (f'=IF({s}="",IF(COUNT({",".join(map(_h, puanlar))})=0,"","{EKSIK}"),'
            f'IF({s}>={yuksek},"{YUKSEK}",IF({s}>={orta},"{ORTA}","{DUSUK}")))')


def yontem_sayfasi(k: YSKayit, satirlar: Sequence[Sequence]) -> None:
    """Risk ve firsat listesinin puanlama yontemi; olasilik tanimi butun setlerde aynidir."""
    k.sayfa("Yöntem", ["Parametre", "Değer", "Tanım"],
            [*(["Olasılık", p, OLASILIK_TANIMI[p]] for p in range(1, 6)), *map(list, satirlar)], genislikler=[18, 18, 80])


# ------------------------------------------------------------------ ortak form omurgasi
KARAR = ["Azalt", "Kabul et", "Aktar", "Kaçın"]
KABUL = ["Onaylandı", "Beklemede", "Reddedildi"]
DURUM = ["Açık", "Devam", "Kapalı"]
EVET_HAYIR = ["Evet", "Hayır"]
# Kirilgan grup sorusu (27701, 42001): seviyeyi yalniz guc farkindan dogan zarar yukseltir.
OZEL_KISI, OZEL_ACIKLAMA = "Özel Korunma Gerektiren Kişi", "Özel İhtiyaç ve Kırılgan Grup Açıklaması"
OZEL_SUTUNLAR = [(OZEL_KISI, 14, ["Yok", "Çocuk", "Yaşlı", "Engelli", "Çalışan", "Birden çok grup"]), (OZEL_ACIKLAMA, 36, None)]
OZEL_NOTLAR = {
    "Kırılgan Grup": "Zarar, taraflar arasındaki güç farkından doğuyorsa Evet seçilir. Örnek: çalışan, işten çıkarılma "
                     "kaygısıyla izlemeye itiraz edemiyor. Evet seçilince seviye bir basamak yükselir.",
    OZEL_KISI: "Zararı görecek kişi çocuk, yaşlı, engelli veya çalışan ise seçilir. Bu seçim tek başına seviyeyi değiştirmez.",
    OZEL_ACIKLAMA: "Bu kişilerin ihtiyacı nasıl karşılanıyor? Kırılgan Grup cevabı Hayır ise nedeni de buraya yazılır."}
PUAN = [1, 2, 3, 4, 5]
ETKI_KURULUS = ["Faaliyet durur, ağır yaptırım veya kalıcı müşteri kaybı", "Yasal yaptırım riski, ciddi itibar kaybı",
                "Hizmet aksar, müşteri şikâyeti ve orta düzey kayıp", "Kısa aksama, sınırlı maddi kayıp",
                "Faaliyet etkilenmez, maddi kayıp yok"]
ETKI_TOPLUM = ["Kamu güvenliği, seçim, sağlık veya temel hizmette yaygın ve kalıcı zarar",
               "Büyük bir kesimde ayrımcılık, yanlış bilgi veya çevre zararı", "Belirli bir kesimde fark edilir olumsuz etki",
               "Sınırlı ve kısa süreli olumsuz etki", "Toplumda etkisi görülmez"]
ETKI_KISI = ["Can güvenliği, özgürlük, geçim veya geri döndürülemez hak kaybı",
             "Ayrımcılık, kimlik hırsızlığı, ciddi maddi veya itibar kaybı",
             "Belirgin sıkıntı, düzeltilmesi emek isteyen zarar", "Kısa süreli rahatsızlık, kolay düzeltilir",
             "Fark edilmez veya önemsiz"]
KESINTI_ETKISI = ["Kesinti MTPD süresini aşar veya can güvenliği tehlikeye girer",
                  "RTO aşılır, kesinti MTPD süresine yaklaşır; yasal süre veya önemli müşteri kaybedilir",
                  "RTO aşılır, asgari hizmet (MBCO) elle veya yedekle sürdürülür",
                  "Kesinti RTO içinde giderilir, hizmet kısa süre aksar", "Faaliyet durmaz, aksama dışarıdan fark edilmez"]
HIZMETE_ETKI = ["Hizmet uzun süre verilemez; müşteri sözleşmeyi bitirir veya can güvenliği tehlikeye girer",
                "SLA hedefi tutmaz; ceza ödenir veya yazılı müşteri şikâyeti gelir",
                "SLA hedefi zorlanır, birden çok kullanıcı grubu etkilenir", "Kısa aksama olur, SLA hedefi tutar",
                "Kullanıcı aksamayı fark etmez"]
Sutun = tuple[str, float, "Sequence | None"]      # (baslik, genislik, acilir liste)


# ------------------------------------------------------- yontem belgesine basilan hazir tablolar
YONTEM_BELGESI = {"iso-27001": "YS-BG-PR-23", "iso-27701": "YS-KV-PR-22", "iso-42001": "YS-YZ-PR-17",
                  "iso-20000-1": "YS-HY-PR-18", "iso-22301": "YS-İS-PR-03",
                  **{k: r["yontem_belgesi"] for k, r in standart_paketi.tablo("risk").items() if r["yontem_belgesi"]}}
MAKAM_YZ = ("Belirlenen yönetim", "Üst yönetim")      # 42001 6.1.3
RISK_TABLOLARI = ("risk_olasilik", "risk_etki", "risk_seviye", "risk_kabul")


def belge_standardi(kod: str, standartlar: Sequence[str]) -> str | None:
    """Yontem belgesi kendi standardinindir; YS-PR-01 projedeki tek risk standardinindir."""
    for standart, belge in YONTEM_BELGESI.items():
        if belge == kod:
            return standart
    riskli = [s for s in standartlar if s in YONTEM_BELGESI]
    return riskli[0] if len(riskli) == 1 else None


def etki_sutunlari(standart: str | None, standartlar: Sequence[str]) -> dict[str, list[str]]:
    """Risk formundaki etki sutunlari; standart bilinmiyorsa bos doner."""
    kurulus = {"Kuruluşa Etki": ETKI_KURULUS}
    if standart == "iso-27001":          # 27701 varsa kisiye etki onun formundadir
        return kurulus if "iso-27701" in standartlar else {**kurulus, "Kişiye Etki": ETKI_KISI}
    if standart == "iso-27701":
        return {**kurulus, "Kişiye Etki": ETKI_KISI}
    if standart == "iso-42001":
        return {**kurulus, "Bireye / Gruba Etki": ETKI_KISI, "Topluma Etki": ETKI_TOPLUM}
    if standart == "iso-22301":
        return {"Kesinti Etkisi": KESINTI_ETKISI}
    if standart == "iso-20000-1":
        return {"Hizmete Etki": HIZMETE_ETKI}
    risk = standart_paketi.tablo("risk").get(standart or "")
    return {k: list(v) for k, v in risk["etki_sutunlari"].items()} if risk and risk["etki_sutunlari"] else {}


def hazir_tablo(ad: str, kod: str, standartlar: Sequence[str], dil: str = "tr",
                ust_roller: Sequence[str] = ()) -> tuple[list, list, list]:
    """{{tablo:risk_*}} icin (basliklar, satirlar, genislikler); formdaki metin ve ceviriyle aynidir."""
    c = Cevirmen(dil)
    standart = belge_standardi(kod, standartlar)
    puanlar = range(5, 0, -1)
    if ad == "risk_olasilik":
        tablo = (["Olasılık", "Olasılık tanımı"], [[str(p), OLASILIK_TANIMI[p]] for p in puanlar], [2.5, 14.3])
    elif ad == "risk_etki":
        etkiler = etki_sutunlari(standart, standartlar)
        if not etkiler:
            raise ValueError(f"{kod}: '{{{{tablo:risk_etki}}}}' bu belgede basılamaz. Ortak belgeye etki ölçütü "
                             "yazılmaz; işareti silip standardın yöntem belgesine yazın. Tek standartlı projede "
                             "--profil verin.")
        tablo = (["Etki", *etkiler], [[str(p), *(t[5 - p] for t in etkiler.values())] for p in puanlar],
                 [1.5, *[15.3 / len(etkiler)] * len(etkiler)])
    elif ad == "risk_seviye":
        tablo = (["Etki / Olasılık", "1", "2", "3", "4", "5"], [[str(e), *MATRIS[e]] for e in puanlar],
                 [3.8, *[2.6] * 5])
    else:
        # Cok standartli projede YS-PR-01 ortaktir: 42001 makami ayri sutunda durur.
        ortak = kod == "YS-PR-01" and len(standartlar) > 1
        makamlar = [MAKAM_YZ if standart == "iso-42001" and not ortak else MAKAM]
        basliklar = ["Seviye", "Kabul Makamı"]
        if ortak and "iso-42001" in standartlar:
            makamlar.append(MAKAM_YZ)
            basliklar.append(f"{c('Kabul Makamı')} (42001)")
        artik = f"{c('Artık Etki')} 5"
        satirlar = [[seviye, *(m[ust] for m in makamlar)]
                    for seviye, ust in ((YUKSEK, 1), (ORTA, 0), (DUSUK, 0), (artik, 1))]
        ek = [artik, *basliklar[2:]]
        if ust_roller:                            # formdaki kural: kendi riskini tek basina kabul edemez
            roller = " veya ".join(ust_roller)
            ek.append(f"Risk sahibi {roller} ise" if dil == "tr" else f"{c('Risk sahibi')}: {', '.join(ust_roller)}")
            satirlar.append([ek[-1], *(m[1] for m in makamlar)])
        c.serbest.update(ek)                      # ceviriden sonra birlesen metin ikinci kez aranmaz
        tablo = (basliklar, satirlar, [6.0, *[10.8 / len(makamlar)] * len(makamlar)])
    basliklar, satirlar, genislikler = tablo
    sonuc = [c(b) for b in basliklar], [[c(h) for h in s] for s in satirlar], genislikler
    if c.eksik:
        raise ValueError(f"{kod}: '{{{{tablo:{ad}}}}}' İngilizce basılamıyor, karşılığı yok: "
                         f"{', '.join(list(c.eksik)[:3])}. Belgeyi bu standardın skill'indeki render.py ile basın.")
    return sonuc


def ozel_uyarilar(seviye_basligi: str = "Risk Seviyesi", kirilgan: str = "Kırılgan Grup") -> list[tuple[str, str]]:
    return [(f'AND({_h(seviye_basligi)}<>"",{_h(kirilgan)}="")', "Kırılgan grup sorusu yanıtlanmamış."),
            (f'AND({_h(OZEL_KISI)}<>"",{_h(OZEL_KISI)}<>"Yok",{_h(OZEL_ACIKLAMA)}="")',
             "Özel ihtiyacın nasıl karşılandığı yazılmamış.")]


# ---------------------------------------------------------- ayni dosyadaki iki sayfanin bagi
def aralik(sayfa: str, basliklar: Sequence[str], baslik: str, satir: int = 500) -> str:
    """Baska sayfadaki sutunun sabit araligi; sutun harfi basliktan bulunur."""
    harf = get_column_letter(list(basliklar).index(baslik) + 1)
    return f"'{sayfa}'!${harf}${ILK_VERI}:${harf}${ILK_VERI + satir - 1}"


def kart_satirlari(etiket: str, esles: str, alanlar: Sequence[str], fazla: tuple[str, str], adet: int = 10) -> list[tuple[str, str]]:
    """risk_karti `ek` satirlari: kartta secilen numaraya ($B$3) bagli kayitlar, satir basina bir kayit.

    esles: satir basina DOGRU/YANLIS veren aralik ifadesi; alanlar: gosterilecek araliklar;
    fazla: (etiket, metin) sigmayan kayitlarin sayisini bildiren son satir.
    """
    def satir(n: int) -> str:
        sira = f"_xlfn.AGGREGATE(15,6,(ROW({alanlar[0]})-{ILK_VERI - 1})/({esles}),{n})"
        ilk, *diger = (f"INDEX({a},{sira})" for a in alanlar)
        return f'=IF($B$3="","",IFERROR({ilk}{"".join(f"""&IF({d}="",""," | "&{d})""" for d in diger)},""))'
    sayi = f"SUMPRODUCT(--({esles}))"
    return [*((f"{etiket} {n}", satir(n)) for n in range(1, adet + 1)),
            (fazla[0], f'=IF($B$3="","",IF({sayi}>{adet},{sayi}-{adet}&"{fazla[1]}",""))')]


# ------------------------------------------------------------------ etki satirlari (27701, 42001)
S_ETKI, O_ETKI = "Şiddet (1-5)", "Olasılık (1-5)"


def en_yuksek_formulu(sayfa: str, basliklar: Sequence[str], no: str = "ED No") -> str:
    """Degerlendirmenin etki satirlarindaki en yuksek kalan seviye; biri puanlanmamissa EKSİK."""
    n, o, k = (aralik(sayfa, basliklar, b) for b in (no, "Öncelik", "Kalan Öncelik"))
    var = lambda kosul: f"SUMPRODUCT(({n}={_h(no)})*{kosul})>0"  # noqa: E731
    ic = "".join(f'IF({var(f"""({k}="{s}")""")},"{s}",' for s in (YUKSEK, ORTA, DUSUK)) + '""' + ")" * 3
    eksik_k, bos_k = var(f'({k}="{EKSIK}")'), var(f'({o}<>"")*({k}="")')
    return f'=IF({_h(no)}="","",IF(OR({eksik_k},{bos_k}),"{EKSIK}",{ic}))'


def zarar_satirlari(sayfa: str, basliklar: Sequence[str]) -> list[tuple[str, str]]:
    """Değerlendirme Kartı'nda secilen degerlendirmenin zararlari."""
    al = [aralik(sayfa, basliklar, b) for b in ("Potansiyel Olumsuz Etki", "Kalan Öncelik", "Risk No")]
    return kart_satirlari("Zarar", f'({aralik(sayfa, basliklar, "ED No")}=$B$3)', al,
                          ("Diğer zararlar", " zarar daha var. Tamamı etki sayfasındadır."))


def etki_formulleri(yukselt, nedenler, eksik=lambda siddet: None) -> dict[str, str]:
    """Öncelik, Kalan Öncelik, Öncelik Gerekçesi, Uyarı. yukselt ve eksik, siddet basligini alan islevlerdir."""
    ks, ko, onlem = "Kalan Şiddet", "Kalan Olasılık", _h("Azaltıcı Önlem")
    puansiz = f"COUNT({_h(ks)},{_h(ko)})=0"
    kalan = seviye_formulu(ko, [ks], yukselt(ks), eksik=eksik(ks))[1:]
    onc, kal = _h("Öncelik"), _h("Kalan Öncelik")
    return {
        "Öncelik": seviye_formulu(O_ETKI, [S_ETKI], yukselt(S_ETKI), eksik=eksik(S_ETKI)),
        "Kalan Öncelik": f'=IF(AND({puansiz},{onlem}=""),{onc},{kalan})',       # onlem yoksa seviye degismez
        "Öncelik Gerekçesi": gerekce_formulu("Öncelik", O_ETKI, [S_ETKI], nedenler, yukselt(S_ETKI)),
        "Uyarı": uyari_formulu("ED No", [
            (f'OR({onc}="{EKSIK}",{kal}="{EKSIK}")', "Puan veya geri çevrilebilirlik cevabı eksik."),
            (f'AND({onlem}<>"",{puansiz})', "Kalan puanlar yazılmamış."),
            (f'AND({_h("Risk No")}="",OR({onlem}<>"",{onc}="{ORTA}",{onc}="{YUKSEK}"))', "Risk No yazılmamış."),
            *ozel_uyarilar("Öncelik", "Kırılgan Grup mu")])}


ETKI_LISTELERI = {S_ETKI: PUAN, O_ETKI: PUAN, "Kalan Şiddet": PUAN, "Kalan Olasılık": PUAN,
                  "Kırılgan Grup mu": EVET_HAYIR, OZEL_KISI: OZEL_SUTUNLAR[0][2], "Durum": DURUM}
ETKI_NOTLARI = {
    "ED No": "Değerlendirme sayfasındaki numara. Her zarar ayrı satıra yazılır.",
    "Potansiyel Olumsuz Etki": "Kişinin başına gelebilecek zarar, tek cümle. Firmadaki işi ve kişiyi anlatır.",
    "Öncelik": "Formül. Şiddet ve olasılık Seviye Tablosu sayfasından okunur. Öncelik Gerekçesi sütunu seviyenin neden yükseldiğini yazar.",
    "Kalan Öncelik": "Önlem uygulandıktan sonra beklenen seviye. Önlem yazılmadıysa mevcut seviye aynen kalır.",
    "Risk No": "Zararın risk formundaki satırı. Önlemin sorumlusu ve termini yalnız orada yazılır.",
    "Kırılgan Grup mu": OZEL_NOTLAR["Kırılgan Grup"], OZEL_KISI: OZEL_NOTLAR[OZEL_KISI], OZEL_ACIKLAMA: OZEL_NOTLAR[OZEL_ACIKLAMA]}


def standart_var(bilgi: dict, kod: str) -> bool:
    """Projenin profilinde bu standart kapsamda mi (ör. "iso-27701")."""
    return any(isinstance(s, dict) and s.get("kod") == kod for s in (bilgi.get("profil") or {}).get("standartlar") or [])


def risk_sayfasi(k: YSKayit, sayfa: str, etkiler: dict[str, Sequence[str]], *, satirlar: Sequence[dict] = (),
                 orta: Sequence[Sutun] = (), sag: Sequence[Sutun] = (), kontrol: str = "Planlanan Kontroller",
                 yukselt: str | None = None, nedenler: Sequence[tuple[str, str]] = (),
                 zorunlu: dict[str, str] | None = None, uyarilar: Sequence[tuple[str, str]] = (),
                 notlar: dict[str, str] | None = None, bos_satir: int = 60, eksik: str | None = None,
                 makam: tuple[str, str] = MAKAM) -> None:
    """Risk formu: soldaki sutunlar A4'e basilir, sagdakiler dosyada ve risk kartinda kalir.

    etkiler: {etki sutunu: [5..1 tanimlari]}; orta: senaryodan sonra basilan sutunlar;
    yukselt / eksik kosullari mevcut etki basliklariyla yazilir; artik seviyede "Artık ..." basliklarina cevrilir.
    satirlar: {baslik: deger} sozlukleri. Ayrica Fırsatlar, Seviye Tablosu, Risk Kartı ve Özet sayfalari acilir.
    """
    e = list(etkiler)
    artik = [f"Artık {x}" for x in e]
    # Makam iki tarafliysa (risk sahibi + ust yonetim) ikinci onayin tarihi de tutulur.
    ust_onay: list[Sutun] = [("Üst Yönetim Onay Tarihi", 13, None)] if "+" in makam[1] else []
    tarih = ["Termin", "Plan Onay Tarihi", "Artık Kabul Tarihi", *(s[0] for s in ust_onay), "Değerlendirme Tarihi",
             "Sonraki Gözden Geçirme"]

    def artikta(kosul: str | None) -> str | None:
        for x in e if kosul else ():
            kosul = kosul.replace(f"[{x}]", f"[Artık {x}]")
        return kosul

    basilan: list[Sutun] = [
        ("Risk No", 10, None), ("Kaynak No", 10, None), ("Risk Senaryosu", 46, None), *orta,
        ("Risk Sahibi", 17, None), ("Olasılık", 9, PUAN), *((x, 10, PUAN) for x in e), ("Risk Seviyesi", 10, None),
        ("Karar", 10, KARAR), (kontrol, 32, None), ("Termin", 11, None), ("Artık Seviye", 10, None),
        ("Kabul Makamı", 13, None), ("Kabul", 12, KABUL)]
    saklanan: list[Sutun] = [
        ("Uyarı", 34, None), ("Seviye Gerekçesi", 30, None), ("Süreç No", 10, None), ("Mevcut Kontroller", 32, None),
        ("Geçici Önlem", 32, None), *sag,
        ("Aksiyon Sorumlusu", 17, None), ("Artık Olasılık", 9, PUAN), *((x, 11, PUAN) for x in artik),
        ("Artık Puan Gerekçesi", 34, None), ("Plan Onay Tarihi", 12, None), ("Artık Kabul Tarihi", 12, None), *ust_onay, ("İlgili Risk No", 14, None),
        ("Değerlendirme Tarihi", 13, None), ("Sonraki Gözden Geçirme", 13, None), ("Durum", 10, DURUM)]
    sutunlar = basilan + saklanan
    bas = [s[0] for s in sutunlar]
    sv, asv, karar, kabul = _h("Risk Seviyesi"), _h("Artık Seviye"), _h("Karar"), _h("Kabul")
    artik_var = f'COUNT({",".join(map(_h, ["Artık Olasılık", *artik]))})>0'
    artik_formul = seviye_formulu("Artık Olasılık", artik, artikta(yukselt),
                                  {f"Artık {x}": c for x, c in (zorunlu or {}).items()}, artikta(eksik))[1:]
    gecerli = f'IF(OR({asv}="",{asv}="{EKSIK}"),{sv},{asv})'
    kosullar = [
        (f'{sv}="{EKSIK}"', "Puan eksik."),
        (f'AND({sv}<>"",{karar}="")', "Karar yazılmamış."),
        (f'AND({karar}<>"",{_h("Kaynak No")}="")', "Kaynak No yazılmamış."),
        (f'AND({karar}<>"",{karar}<>"Kabul et",OR({_h(kontrol)}="",{_h("Aksiyon Sorumlusu")}="",{_h("Termin")}=""))',
         "Önlem, sorumlu veya termin eksik."),
        (f'AND({sv}="{YUKSEK}",{karar}<>"",{karar}<>"Kabul et",{kabul}<>"Onaylandı",{_h("Durum")}<>"Kapalı",{_h("Geçici Önlem")}="")',
         "Termine kadar uygulanacak geçici önlem yazılmamış."),
        (f'{asv}="{EKSIK}"', "Artık puan eksik."),
        (f'AND({artik_var},{_h("Artık Puan Gerekçesi")}="",OR({asv}="{YUKSEK}",{_maks(artik)}<{_maks(e)}))',
         "Artık puanın gerekçesi yazılmamış."),
        (f'AND({kabul}="Onaylandı",{asv}="")', "Artık risk puanlanmamış."),
        (f'AND({kabul}="Onaylandı",{karar}<>"Kabul et",{_h("Plan Onay Tarihi")}="")', "Plan onay tarihi yok."),
        (f'AND(OR({karar}="Kabul et",{kabul}="Onaylandı"),{_h("Artık Kabul Tarihi")}="")', "Artık risk kabul tarihi yok."),
        *((f'AND({kabul}="Onaylandı",{_h("Kabul Makamı")}="{makam[1]}",{_h(s[0])}="")', "Üst yönetim onay tarihi yok.")
          for s in ust_onay),
        *uyarilar]
    formuller = {
        "Risk Seviyesi": seviye_formulu("Olasılık", e, yukselt, zorunlu, eksik),
        "Artık Seviye": f'=IF(AND({karar}="Kabul et",NOT({artik_var})),{sv},{artik_formul})',
        "Kabul Makamı": kabul_formulu("Risk Seviyesi", e, makam, gecerli, f"IF({artik_var},{_maks(artik)},{_maks(e)})",
                                      k.ust_yonetim_rolleri),
        "Seviye Gerekçesi": gerekce_formulu("Risk Seviyesi", "Olasılık", e, nedenler, yukselt),
        "Uyarı": uyari_formulu("Risk No", kosullar)}
    k.sayfa(sayfa, bas, [[s.get(b, "") for b in bas] for s in satirlar], genislikler=[s[1] for s in sutunlar],
            listeler={s[0]: s[2] for s in sutunlar if s[2]}, formuller=formuller, durum_sutunu="Durum", bos_satir=bos_satir,
            notlar={"Risk Senaryosu": "Zayıflık veya durum, olay ve sonuç tek cümlede. Firma adı çıkarılınca başka firmaya "
                                      "da uyan cümle yeterli değildir.",
                    "Kaynak No": "Riskin çıktığı envanter kaydı. Birden çoksa virgülle ayrılır.",
                    "Risk Seviyesi": "Formül. Etkilerin en yükseği ve olasılık Seviye Tablosu sayfasından okunur.",
                    "Artık Seviye": "Önlem uygulandıktan sonra beklenen seviye. Karar Kabul et ise mevcut seviye taşınır.",
                    "Geçici Önlem": "Asıl önlem bitene kadar ne yapılıyor? Örnek: geri yükleme denenene kadar her cuma "
                                    "ikinci bir kopya alınır. Yüksek riskte yazılır.",
                    "Mevcut Kontroller": "Bugün çalışan ve kaydı gösterilebilen önlem. Henüz başlamamış önlem buraya yazılmaz.",
                    "Artık Olasılık": "Önlem bittiğinde beklenen puan. Önlem denendikten sonra puana yeniden bakılır; kabul "
                                      "tarihi o zaman yazılır.",
                    "Artık Puan Gerekçesi": "Etki puanı neden düşüyor? Artık seviye Yüksek kalıyorsa neden kabul ediliyor? "
                                            "Yalnız olasılık düşüyorsa boş kalabilir.",
                    "Kabul": "Artık riskin kabulü. Kabul Makamı sütununda yazan verir; iki makam yazıyorsa ikisinin onayı ve tarihi "
                             "aranır. Plan onayının tarihi ayrıdır.",
                    "İlgili Risk No": "Aynı olayın başka standart formundaki satırı. Ortak önlem ve termin tek satırda yazılır.",
                    **(notlar or {})})
    sutun_bicimi(k, sayfa, tarih, ["Olasılık", *e, "Artık Olasılık", *artik])
    seviye_renklendir(k, sayfa, ["Risk Seviyesi", "Artık Seviye"])
    k.baski_alani(sayfa, "Kabul")
    k.sayfa("Fırsatlar", ["Fırsat No", "Fırsat", "Kaynak", "Beklenen Fayda", "Karar", "Aksiyon", "Sorumlu", "Termin",
                          "Etkinlik Değerlendirmesi", "Durum"], [],
            genislikler=[10, 38, 24, 30, 12, 34, 17, 12, 30, 10],
            listeler={"Karar": ["Değerlendirilecek", "Uygulanacak", "Vazgeçildi"], "Durum": DURUM},
            durum_sutunu="Durum", bos_satir=15)
    matris_sayfasi(k, etkiler)
    risk_karti(k, sayfa, tarihler=tarih)
    k.ozet_sayfasi("Özet", sayfa, "Risk Seviyesi", [YUKSEK, ORTA, DUSUK, EKSIK])
