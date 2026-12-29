#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
kayitlar_27001.py — BGYS'nin tekrar eden Excel kayitlarini uretir.

Neden var: SoA'daki 93 kontrolu her seferinde elle yazmak hem yavas hem hataya
acik. Risk envanteri, varlik envanteri, hedef tablosu, dokuman ana listesi ve
yetkinlik matrisi de her kurulumda ayni iskeleti tasir. Bu script iskeleti
kurar; sen kurulusa ozgu satirlari doldurursun.

Kullanim:
    python3 kayitlar_27001.py --kurulus "ACME A.S." --cikti "/yol/04_Formlar" \\
        --tarih 2026-08-11 --hazirlayan "BG Yoneticisi" --onaylayan "Genel Mudur" \\
        --hangi soa,risk,varlik,hedef,dokuman,yetkinlik,dof,tetkik

Ya da Python'dan:
    from kayitlar_27001 import soa, risk_envanteri
    soa(bilgi, "/yol/YS-BG-LS-02 Uygulanabilirlik Bildirgesi.xlsx",
        uygulanmayan={"7.9": "Kuruluş dışına cihaz çıkarılmamaktadır. İlgili risk "
                             "A.8.1 uç nokta kontrolleriyle karşılanmaktadır."},
        risk_eslesme={"5.15": "R-003, R-012"},
        gerekce={"5.15": "R-003 ve R-012 numaralı riskler ile 6698 sayılı KVKK "
                         "m.12 kapsamındaki veri güvenliği yükümlülüğü gereği."},
        sorumlu={"5.15": "BT Müdürü"},
        sade=True)   # sade set uretiyorsan kod eslemesi otomatik yapilir

SoA notu: standart, TUM Ek A kontrollerinin listelenmesini ve hariç tutulanlarin
gerekcesinin yazilmasini ister (6.1.3 d). Bu yuzden 93 satirin hepsi her zaman
uretilir; hicbiri silinmez, sadece "Uygulanabilir" sutunu H yapilir.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hafiza  # noqa: E402
import kpi_takip  # noqa: E402
import madde_matrisi  # noqa: E402
import ys_risk  # noqa: E402
from ys_xlsx import YSKayit, dosya_adi, guvenli_uret, kayit_ek  # noqa: E402

BURASI = os.path.dirname(os.path.abspath(__file__))
ANNEX = os.path.join(BURASI, "..", "assets", "annex_a_93.json")
STANDART = "TS EN ISO/IEC 27001:2023 (ISO/IEC 27001:2022)"


def _kayit(bilgi: dict, ad: str, kod: str) -> YSKayit:
    return YSKayit(kurulus=bilgi.get("kurulus", "[KURULUŞ]"), ad=ad, kod=kod,
                   standart=STANDART, sistem="BGYS",
                   revizyon=bilgi.get("revizyon", "00"),
                   tarih=bilgi.get("tarih", ""),
                   gizlilik=bilgi.get("gizlilik", "İç Kullanım"),
                   hazirlayan=bilgi.get("hazirlayan", ""),
                   onaylayan=bilgi.get("onaylayan", ""),
                   sahip_rol=bilgi.get("sahip_rol", ""),
                   saklama_suresi=bilgi.get("saklama_suresi", ""),
                   durum=bilgi.get("durum", "Taslak"),
                   kapsam=bilgi.get("kapsam", ""),
                   **kayit_ek(bilgi))


def _annex() -> list:
    with open(ANNEX, encoding="utf-8") as fh:
        return json.load(fh)


# Mikro (--sade) sette birlestirilen dokumanlarin kod esleme tablosu.
# Neden var: annex_a_93.json Kurumsal (tam) set kodlarina atif verir. Mikro
# kademede I bayrakli dokumanlar ayri dosya uretilmez (references/dokuman-listesi.md
# Mikro sutunu B-> hedefleriyle birebir hizali); eski kodlarla dolu bir SoA
# "var olmayan dokumana atif" bulgusu uretir.
SADE_ESLEME = {
    # 00 — Baglam ve Ilgili Taraflar
    "YS-BG-FR-01": "YS-EK-01",
    "YS-LS-01": "YS-EK-01",
    # 01 — Politikalar (PL -> PL)
    "YS-BG-PL-02": "YS-BG-PL-01", "YS-BG-PL-03": "YS-BG-PL-01",
    "YS-BG-PL-04": "YS-BG-PL-01", "YS-BG-PL-05": "YS-BG-PL-01",
    "YS-BG-PL-06": "YS-BG-PL-01", "YS-BG-PL-08": "YS-BG-PL-01",
    "YS-BG-PL-09": "YS-BG-PL-01", "YS-BG-PL-10": "YS-BG-PL-01",
    "YS-BG-PL-11": "YS-BG-PL-01", "YS-BG-PL-12": "YS-BG-PL-01",
    "YS-BG-PL-13": "YS-BG-PL-01", "YS-BG-PL-14": "YS-BG-PL-01",
    "YS-BG-PL-15": "YS-BG-PL-01",
    # 02 — Prosedurler (PR -> kapakli PR/EK)
    "YS-BG-PR-04": "YS-EK-01",   "YS-BG-PR-05": "YS-EK-01",
    "YS-BG-PR-06": "YS-EK-01",   "YS-BG-PR-07": "YS-PR-05",
    "YS-BG-PR-08": "YS-EK-01",   "YS-BG-PR-11": "YS-PR-05",
    "YS-BG-PR-12": "YS-EK-01",   "YS-BG-PR-13": "YS-PR-07",
    "YS-BG-PR-14": "YS-BG-PR-09", "YS-BG-PR-15": "YS-BG-PR-19",
    "YS-BG-PR-16": "YS-BG-PR-19", "YS-BG-PR-17": "YS-BG-PR-19",
    "YS-BG-PR-18": "YS-BG-PR-19", "YS-BG-PR-20": "YS-EK-01",
    "YS-PR-02": "YS-EK-01",     "YS-PR-08": "YS-PR-07",
    # 03 — Talimatlar (TL -> kapakli PR/EK)
    "YS-BG-TL-01": "YS-PR-05",   "YS-BG-TL-02": "YS-BG-PR-09",
    "YS-BG-TL-03": "YS-EK-01",   "YS-BG-TL-04": "YS-EK-01",
    "YS-BG-TL-xx İşletim Talimatları": "YS-EK-01", "YS-BG-TL-xx": "YS-EK-01",
    # 04 — Formlar ve Listeler
    "YS-BG-LS-05": "YS-BG-FR-03",
    "YS-BG-FR-05": "YS-FR-01",   "YS-BG-FR-07": "YS-FR-01",
    "YS-BG-FR-08": "YS-BG-FR-09", "YS-BG-FR-10": "YS-BG-FR-09",
    "YS-BG-FR-11": "YS-FR-04",   "YS-BG-FR-14": "YS-FR-05",
    # 05 — Planlar
    "YS-BG-PN-01": "YS-BG-FR-03", "YS-BG-PN-02": "YS-FR-01",
    "YS-BG-PN-04": "YS-BG-PR-09", "YS-BG-PN-05": "YS-FR-06",
    "YS-BG-PN-06": "YS-EK-01",
}


def sade_kod(metin: str) -> str:
    """Tam set kodlarini sade set karsiliklariyla degistirir."""
    for tam, sade in SADE_ESLEME.items():
        metin = metin.replace(tam, sade)
    return metin


# ---------------------------------------------------------------------- SoA
def soa(bilgi: dict, cikti: str, uygulanmayan: dict | None = None,
        risk_eslesme: dict | None = None, gerekce: dict | None = None,
        sorumlu: dict | None = None, dokuman_ezme: dict | None = None,
        sade: bool = False) -> str:
    """Uygulanabilirlik Bildirgesi — 93 kontrolun tamami.

    uygulanmayan  : {"7.9": "hariç tutma gerekçesi"}  -> Uygulanabilir = H
    risk_eslesme  : {"5.15": "R-003, R-012"}           -> İlgili Risk No sütunu
    gerekce       : {"5.15": "R-003 ve KVKK m.12 ..."} -> Dahil Etme Gerekçesi
    sorumlu       : {"5.15": "BT Müdürü"}              -> Sorumlu sütunu
    dokuman_ezme  : {"5.15": "YS-BG-PL-02 §4"}          -> Uygulayan Doküman
    sade          : True ise dokuman kodlari sade set karsiliklarina cevrilir

    Gerekce sutunu bilerek BOS BIRAKILMAZ ama jenerik de doldurulmaz:
    `gerekce` verilmeyen kontrollerde `[DOLDURULACAK: ...]` yazilir. Sebebi
    icerik-rehberi.md §6'da: "Gerekli" / "Standart geregi" gibi jenerik
    gerekce denetimde bulgu uretir. Bos gorunen alan, yanlis dolu alandan
    daha durusttur ve kapatilmasi gerektigi belli olur.
    """
    haric_kaydi = madde_matrisi.haricler(bilgi.get("profil"), "iso-27001")
    uygulanmayan = {**{n.removeprefix("A."): g for n, g in haric_kaydi.items()}, **(uygulanmayan or {})}
    risk_eslesme = risk_eslesme or {}
    gerekce = gerekce or {}
    sorumlu = sorumlu or {}
    dokuman_ezme = dokuman_ezme or {}
    basliklar = ["Kontrol No", "Kontrol Başlığı", "Uygulanabilir (E/H)",
                 "Dahil Etme Gerekçesi", "İlgili Risk No", "Uygulama Durumu",
                 "Uygulayan Doküman", "Sorumlu", "Doğrulama / Kanıt",
                 "Hariç Tutma Gerekçesi", "Son Gözden Geçirme", "Kontrol Kaynağı"]
    satirlar = []
    proje = madde_matrisi.bildirge_bilgisi(bilgi, "iso-27001")
    for no, baslik, dokuman, kanit in _annex():
        haric = uygulanmayan.get(no)
        kayit = proje.get(f"A.{no}", {})
        if no in dokuman_ezme:
            dok = dokuman_ezme[no]
        elif proje:
            dok = kayit["dokuman"]
        else:
            dok = sade_kod(dokuman) if sade else dokuman
        if haric:
            g = ""
        elif no in gerekce:
            g = gerekce[no]
        elif risk_eslesme.get(no):
            g = f"{risk_eslesme[no]} numaralı risk(ler)in işlenmesi kapsamında gereklidir."
        else:
            g = ("[DOLDURULACAK: ilgili risk no ve/veya yasal/sözleşmesel dayanak]")
        satirlar.append([
            f"A.{no}", baslik, "H" if haric else "E", g,
            risk_eslesme.get(no, ""),
            "" if haric else kayit.get("durum", "Planlandı"),
            "" if haric else dok,
            sorumlu.get(no) or kayit.get("sorumlu", ""), "" if haric else kayit.get("kanit") or kayit.get("beklenen") or kanit,
            haric or "", bilgi.get("tarih", ""), "Ek A",
        ])
    satirlar += [[x["madde"], x["ad"], "E", x["gerekce"], x["risk"], x["durum"], x["dokuman"], x["sorumlu"], x["kanit"], "",
                  bilgi.get("tarih", ""), "Diğer"] for x in madde_matrisi.bildirge_ekleri(bilgi, "iso-27001")]
    k = _kayit(bilgi, "Uygulanabilirlik Bildirgesi (SoA)", bilgi.get("kod_soa", "YS-BG-LS-02"))
    k.bilgi_sayfasi(
        aciklama=("ISO/IEC 27001:2022 Madde 6.1.3 d) gereği hazırlanan Uygulanabilirlik "
                  "Bildirgesi. Ek A'daki 93 kontrolün tamamı listelenmiştir; hariç "
                  "tutulanlar için gerekçe zorunludur."),
        kullanim_notu=("Risk değerlendirmesi her güncellendiğinde bu bildirge gözden "
                       "geçirilir. Belgelendirme kuruluşuna sunulan sertifika kapsamı "
                       "bu bildirgenin revizyon numarasına atıf yapar."))
    k.sayfa("SoA", basliklar, satirlar,
            genislikler=[11, 42, 13, 30, 14, 15, 34, 16, 40, 34, 15, 12], bos_satir=10,
            listeler={"Kontrol Kaynağı": ["Ek A", "Diğer"],
                      "Uygulanabilir (E/H)": ["E", "H"],
                      "Uygulama Durumu": ["Planlandı", "Uygulanıyor", "Uygulandı",
                                          "Kısmen", "Uygulanmıyor"]},
            durum_sutunu="Uygulama Durumu",
            notlar={"İlgili Risk No": "Kontrol birden çok riski karşılıyorsa numaralar virgülle ayrılır.",
                    "Kontrol Kaynağı": "Ek A dışından seçilen kontrol (sözleşme, mevzuat, 27701 veya 42001) Diğer olarak "
                                       "listenin sonuna eklenir. Madde Karşılama Matrisi'nde de aynı numarayla görünür.",
                    "Dahil Etme Gerekçesi":
                    "Neden gerekli: risk değerlendirmesi / yasal gereklilik / sözleşme / iyi uygulama",
                    "Hariç Tutma Gerekçesi":
                    "Kontrol uygulanmıyorsa ('Uygulanabilir' sütunu H) nedeni yazılır."})
    k.ozet_sayfasi("Özet", "SoA", "Uygulama Durumu",
                   ["Planlandı", "Uygulanıyor", "Uygulandı", "Kısmen", "Uygulanmıyor"])
    return k.kaydet(cikti)


# ------------------------------------------------------------------- riskler
def risk_envanteri(bilgi: dict, cikti: str, ornek_satirlar: list[dict] | None = None) -> str:
    """ornek_satirlar: {baslik: deger} sozlukleri."""
    k = _kayit(bilgi, "Bilgi Güvenliği Risk Envanteri ve Risk İşleme Planı",
               bilgi.get("kod_risk", "YS-BG-FR-03"))
    k.bilgi_sayfasi(
        aciklama=("Madde 6.1.2 (risk değerlendirmesi), 6.1.3 (risk işleme), 8.2 ve 8.3 "
                  "kapsamındaki ana kayıt. Ortak kurallar YS-PR-01'de, etki ölçütleri ve hesap "
                  "bilgi güvenliği risk değerlendirme yöntemindedir."),
        kullanim_notu=("Yılda en az bir kez, ayrıca önemli değişiklik ve ciddi ihlal olayı sonrasında "
                       "güncellenir. Soldaki sütunlar basılır; ayrıntı sütunları sağda ve Risk Kartı "
                       "sayfasındadır. Plan onayı ile artık risk kabulü 6.1.3 f) gereği ayrı ayrı tarihlenir."))
    etkiler = {"Kuruluşa Etki": ys_risk.ETKI_KURULUS}
    kisisel = "[Kişisel Veri]{r}=\"Evet\""
    ek: dict = {}
    if ys_risk.standart_var(bilgi, "iso-27701"):
        # Kisiye etki 27701 formundadir; burada yalniz o satira atif istenir.
        ek = {"uyarilar": [(f'AND({kisisel},[İlgili Risk No]{{r}}="")', "27701 formundaki risk numarası yok.")]}
    else:
        etkiler["Kişiye Etki"] = ys_risk.ETKI_KISI
        ek = {"zorunlu": {"Kişiye Etki": kisisel}}
    ys_risk.risk_sayfasi(
        k, "Risk Envanteri", etkiler, satirlar=ornek_satirlar or [],
        orta=[("G / B / E", 8, ["G", "B", "E", "G B", "G E", "B E", "G B E"])],
        sag=[("Kişisel Veri", 10, ys_risk.EVET_HAYIR)], kontrol="Planlanan Kontroller (Ek A)",
        notlar={"G / B / E": "Riskin etkilediği özellik: gizlilik, bütünlük, erişilebilirlik.",
                "Kişisel Veri": "Evet ise kişiye etki de değerlendirilir. 27701 kapsamdaysa bu değerlendirme 27701 "
                                "risk formundadır ve İlgili Risk No yazılır."}, **ek)
    return k.kaydet(cikti)


# ------------------------------------------------------------------ varliklar
def varlik_envanteri(bilgi: dict, cikti: str, ornek_satirlar: list[dict] | None = None) -> str:
    k = _kayit(bilgi, "Bilgi Varlıkları Envanteri", bilgi.get("kod_varlik", "YS-BG-LS-01"))
    k.bilgi_sayfasi(
        aciklama=("Ek A.5.9 gereği bilgi ve ilgili varlıkların envanteri; sahipleri dahil. Aynı risk ve aynı "
                  "önlemi paylaşan varlıklar tek grup satırıdır; tek tek liste Ayrıntılı Liste Yeri sütunundaki "
                  "kaynakta tutulur."),
        kullanim_notu=("Yeni varlık edinildiğinde eklenir, altı ayda bir ayrıntılı listeyle karşılaştırılır. "
                       "Riskler YS-BG-FR-03'te VG numarasıyla bu listeye bağlanır."))
    gbe = ["Gizlilik", "Bütünlük", "Erişilebilirlik"]
    sutunlar = [("VG No", 9), ("Ana Başlık", 15), ("Varlık Grubu", 30), ("Üye Sayısı", 8), ("Ayrıntılı Liste Yeri", 24),
                ("Süreç No", 10), ("Varlık Sahibi", 17), ("Lokasyon / Ortam", 18), ("Barındırma", 14), ("Gizlilik", 9),
                ("Bütünlük", 9), ("Erişilebilirlik", 13), ("Kritiklik", 10), ("Sınıflandırma", 13), ("Kişisel Veri", 12),
                ("Dış Erişim", 10), ("Tedarikçi", 20), ("Son Karşılaştırma", 14), ("Risk Görülmedi Gerekçesi", 34)]
    bas = [b for b, _ in sutunlar]
    say = ",".join(f"[{x}]{{r}}" for x in gbe)
    k.sayfa("Varlık Envanteri", bas, [[s.get(b, "") for b in bas] for s in ornek_satirlar or []],
            genislikler=[g for _, g in sutunlar],
            listeler={"Ana Başlık": ["Bilgi/Veri", "Yazılım", "Donanım", "Hizmet", "Personel", "Fiziksel ortam",
                                     "Bulut hizmeti", "Maddi olmayan"],
                      **{x: [1, 2, 3] for x in gbe}, "Dış Erişim": ys_risk.EVET_HAYIR,
                      "Barındırma": k.secenek("barindirma", ["Kendi sunucusu", "Bulut", "Tedarikçi", "Kâğıt"]),
                      "Sınıflandırma": k.secenek("siniflandirma", ["Açık", "İç Kullanım", "Gizli", "Çok Gizli"]),
                      "Kişisel Veri": ["Evet", "Hayır", "Özel Nitelikli"]},
            formuller={"Kritiklik": f'=IF(COUNT({say})=0,"",IF(COUNT({say})<3,"EKSİK",'
                                    f'CHOOSE(MAX({say}),"Düşük","Orta","Yüksek")))'},
            bos_satir=60,
            notlar={"Varlık Grubu": "Sahibi, yeri, sınıfı veya önlemi farklı olan varlık ayrı gruba bölünür.",
                    "Ayrıntılı Liste Yeri": "Üyelerin tek tek göründüğü sistem veya dosya. Denetçi örneklemi buradan seçer.",
                    "Son Karşılaştırma": "Ayrıntılı liste ile bu satırın en son karşılaştırıldığı tarih.",
                    "Sınıflandırma": "YS-BG-PL-04 Bilgi Sınıflandırma Politikası'ndaki şemaya göre.",
                    "Varlık Sahibi": "Kişi adı yerine unvan yazılır; böylece çalışan değiştiğinde liste geçerli "
                                     "kalır.",
                    "Risk Görülmedi Gerekçesi": "Gruba bağlı risk yoksa nedeni yazılır; ikisi birden boş kalmaz."})
    ys_risk.sutun_bicimi(k, "Varlık Envanteri", ["Son Karşılaştırma"], ["Üye Sayısı", *gbe])
    ys_risk.seviye_renklendir(k, "Varlık Envanteri", ["Kritiklik"])
    k.baski_alani("Varlık Envanteri", "Kişisel Veri")
    k.ozet_sayfasi("Özet", "Varlık Envanteri", "Kritiklik", ["Yüksek", "Orta", "Düşük", "EKSİK"])
    return k.kaydet(cikti)


# ------------------------------------------------------------- dokuman listesi
def dokuman_listesi(bilgi: dict, cikti: str, dokumanlar: list | None = None) -> str:
    k = _kayit(bilgi, "Doküman Ana Listesi", bilgi.get("kod_dok", "YS-FR-05"))
    k.bilgi_sayfasi(
        aciklama="Madde 7.5.3 gereği yürürlükteki dokümante bilgilerin kontrol listesi.",
        kullanim_notu="Her yeni doküman ve revizyon burada kayıt altına alınır.")
    k.sayfa("İç Dokümanlar",
            ["Doküman No", "Doküman Adı", "Tip", "Revizyon", "Yayın Tarihi",
             "Son Revizyon Tarihi", "Hazırlayan", "Onaylayan", "Dağıtım / Erişim",
             "Gizlilik", "Saklama Süresi", "Ortam", "İlgili Madde/Kontrol", "Durum"],
            dokumanlar or [],
            genislikler=[13, 44, 10, 10, 13, 16, 18, 18, 24, 13, 14, 12, 26, 12],
            listeler={"Tip": ["El Kitabı", "Politika", "Prosedür", "Talimat", "Plan",
                              "Form", "Liste", "Rapor"],
                      "Gizlilik": k.secenek("siniflandirma", ["Açık", "İç Kullanım", "Gizli", "Çok Gizli"]),
                      "Ortam": ["Elektronik", "Basılı", "Her ikisi"],
                      "Durum": ["Yürürlükte", "Taslak", "Yürürlükten kalktı"]},
            durum_sutunu="Durum", bos_satir=40)
    k.sayfa("Dış Kaynaklı Dokümanlar",
            ["Sıra", "Doküman Adı", "Kaynak / Yayımlayan", "Sürüm / Tarih",
             "Neden Gerekli", "Erişim Yeri", "Sorumlu", "Güncellik Kontrolü"],
            [["1", "TS EN ISO/IEC 27001:2023", "TSE", "2023", "Yönetim sistemi gerekliliği",
              "[DOLDURULACAK]", "BGYS Yöneticisi", "Yıllık"],
             ["2", "6698 sayılı KVKK ve ikincil mevzuat", "Resmî Gazete / KVKK",
              "[DOLDURULACAK]", "Yasal yükümlülük", "mevzuat.gov.tr", "Hukuk", "Altı aylık"]],
            genislikler=[7, 40, 26, 16, 30, 26, 18, 18], bos_satir=20)
    return k.kaydet(cikti)


# ------------------------------------------------------------------ yetkinlik
def yetkinlik(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Yetkinlik ve Eğitim Matrisi", bilgi.get("kod_yet", "YS-FR-01"))
    k.bilgi_sayfasi(
        aciklama="Madde 7.2 (yetkinlik) ve 7.3 (farkındalık) kapsamındaki kayıt.",
        kullanim_notu="İşe giriş, görev değişikliği ve yıllık eğitim planı sonrası güncellenir.")
    k.sayfa("Yetkinlik Matrisi",
            ["Sıra", "Rol / Unvan", "Kişi", "BGYS'deki Görevi",
             "Gerekli Yetkinlik", "Yetkinlik Kanıtı (eğitim/deneyim/sertifika)",
             "Mevcut Durum", "Boşluk", "Planlanan Eğitim", "Termin", "Tamamlanma",
             "Etkinlik Değerlendirmesi", "Sonraki Tazeleme"],
            [], genislikler=[7, 22, 20, 26, 30, 38, 14, 24, 28, 12, 14, 30, 16],
            listeler={"Mevcut Durum": ["Yeterli", "Kısmen", "Yetersiz"]},
            bos_satir=40,
            notlar={"Etkinlik Değerlendirmesi":
                    ("Eğitimin işe yarayıp yaramadığı nasıl anlaşıldı? Örnek: sınav, iş başında gözlem. Katılım "
                    "listesi bunu göstermez (Madde 7.2).")})
    k.sayfa("Farkındalık Kayıtları",
            ["Tarih", "Faaliyet", "Konu", "Hedef Kitle", "Katılımcı Sayısı",
             "Katılım Oranı", "Ölçüm Yöntemi", "Sonuç", "Sorumlu", "Kanıt Dosyası"],
            [], genislikler=[13, 26, 32, 22, 15, 14, 24, 24, 18, 26], bos_satir=30)
    return k.kaydet(cikti)


# ----------------------------------------------------------------------- DOF
def dof(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Uygunsuzluk ve Düzeltici Faaliyet Takip Formu",
               bilgi.get("kod_dof", "YS-FR-04"))
    k.bilgi_sayfasi(
        aciklama="Madde 10.2 kapsamındaki uygunsuzluk ve düzeltici faaliyet kaydı.",
        kullanim_notu=("Kök neden analizi, benzer uygunsuzluk taraması ve etkinlik doğrulaması sütunları her kayıtta "
                       "doldurulur. Denetimlerde en çok bu üç alan eksik çıkar."))
    k.sayfa("DÖF Takip",
            ["DÖF No", "Tespit Tarihi", "Kaynak", "Uygunsuzluk Tanımı",
             "İlgili Madde/Kontrol", "Sınıf", "Acil Düzeltme (tepki)",
             "Kök Neden Analizi (yöntem + sonuç)", "Benzer Uygunsuzluk Taraması",
             "Düzeltici Faaliyet", "Sorumlu", "Termin", "Tamamlanma Tarihi",
             "Etkinlik Doğrulama Yöntemi", "Etkinlik Doğrulama Tarihi",
             "Doğrulayan", "BGYS Değişikliği Gerekti mi", "Durum", "Etkilediği Risk No"],
            [], genislikler=[10, 13, 20, 44, 20, 12, 34, 44, 30, 44, 16, 12, 15, 34, 17, 16, 22, 12, 16],
            listeler={"Kaynak": ["İç tetkik", "Dış tetkik", "İhlal olayı", "Müşteri şikâyeti",
                                  "YGG", "İzleme/ölçme", "Çalışan bildirimi", "Diğer"],
                      "Sınıf": ["Majör", "Minör", "Gözlem"],
                      "BGYS Değişikliği Gerekti mi": ["Evet", "Hayır"],
                      "Durum": ["Açık", "Devam", "Kapalı"]},
            durum_sutunu="Durum", bos_satir=40,
            notlar={"Etkilediği Risk No": "Olay veya uygunsuzluk hangi riski doğruladı ya da değiştirdi; risk formu da güncellenir.",
                    "Kök Neden Analizi (yöntem + sonuç)":
                    "Yöntem adı geçmeli (5 Neden, balık kılçığı, hata ağacı) ve sonucu yazılmalı.",
                    "Etkinlik Doğrulama Tarihi":
                    ("Kapatmadan sonra yapılan ikinci kontrolün tarihi. Aynı gün yapılan kontrol, düzeltmenin işe "
                    "yaradığını göstermez.")})
    k.ozet_sayfasi("Özet", "DÖF Takip", "Durum", ["Açık", "Devam", "Kapalı"])
    return k.kaydet(cikti)


# ---------------------------------------------------------------------- tetkik
def tetkik_programi(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Yıllık İç Tetkik Programı", bilgi.get("kod_tetkik", "YS-BG-PN-03"))
    k.bilgi_sayfasi(
        aciklama="Madde 9.2.2 gereği tetkik programı: sıklık, yöntem, sorumluluk, raporlama.",
        kullanim_notu=("Tetkikçinin kendi sorumluluk alanını tetkik etmemesi (tarafsızlık) "
                       "denetimde özellikle kontrol edilir."))
    k.sayfa("Tetkik Programı",
            ["Tetkik No", "Dönem", "Tetkik Edilen Süreç / Birim", "Tetkik Kriteri",
             "Kapsam", "Yöntem", "Baş Tetkikçi", "Tetkikçi(ler)",
             "Tarafsızlık Beyanı", "Planlanan Tarih", "Gerçekleşen Tarih",
             "Bulgu Sayısı (Majör/Minör/Gözlem)", "Rapor No", "Raporlandığı Merci", "Durum"],
            [], genislikler=[10, 12, 32, 30, 26, 16, 18, 24, 17, 15, 15, 26, 12, 22, 12],
            listeler={"Yöntem": ["Yerinde", "Uzaktan", "Karma", "Doküman incelemesi"],
                      "Tarafsızlık Beyanı": ["Alındı", "Beklemede"],
                      "Durum": ["Planlandı", "Devam", "Tamamlandı", "Gecikti"]},
            durum_sutunu="Durum", bos_satir=20)
    k.sayfa("Kapsam Matrisi",
            ["Standart Maddesi / Kontrol", "Q1", "Q2", "Q3", "Q4", "Not"],
            [[f"Madde {m}", "", "", "", "", ""] for m in
             ["4.1", "4.2", "4.3", "4.4", "5.1", "5.2", "5.3", "6.1.1", "6.1.2", "6.1.3",
              "6.2", "6.3", "7.1", "7.2", "7.3", "7.4", "7.5", "8.1", "8.2", "8.3",
              "9.1", "9.2", "9.3", "10.1", "10.2"]] +
            [[f"Ek A.{g}", "", "", "", "", ""] for g in ["5", "6", "7", "8"]],
            genislikler=[30, 8, 8, 8, 8, 40],
            notlar={"Standart Maddesi / Kontrol":
                    "Bir yıl içinde bütün maddeler tetkik edilir; her madde için satır doldurulur."})
    return k.kaydet(cikti)


URETICILER = {
    "soa": (soa, "YS-BG-LS-02 Uygulanabilirlik Bildirgesi.xlsx"),
    "risk": (risk_envanteri, "YS-BG-FR-03 Risk Envanteri ve Risk İşleme Planı.xlsx"),
    "varlik": (varlik_envanteri, "YS-BG-LS-01 Varlık Envanteri.xlsx"),
    "hedef": (kpi_takip.uretec, f"{kpi_takip.KOD} {kpi_takip.AD}.xlsx"),
    "dokuman": (dokuman_listesi, "YS-FR-05 Doküman Ana Listesi.xlsx"),
    "yetkinlik": (yetkinlik, "YS-FR-01 Yetkinlik ve Eğitim Matrisi.xlsx"),
    "dof": (dof, "YS-FR-04 DÖF Takip Formu.xlsx"),
    "tetkik": (tetkik_programi, "YS-BG-PN-03 Yıllık İç Tetkik Programı.xlsx"),
}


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


def main() -> None:
    _utf8_konsol()
    ap = _ArgParser(description="BGYS Excel kayitlarini uretir.")
    ap.add_argument("--kurulus", default="")
    ap.add_argument("--profil", default=None, help="proje_profili.json dosya yolu")
    ap.add_argument("--cikti", required=True)
    ap.add_argument("--tarih", default="")
    ap.add_argument("--revizyon", default="00")
    ap.add_argument("--hazirlayan", default="")
    ap.add_argument("--onaylayan", default="")
    ap.add_argument("--gizlilik", default="İç Kullanım")
    ap.add_argument("--hangi", default="soa,risk,varlik,hedef,dokuman,yetkinlik,dof,tetkik")
    ap.add_argument("--sade", action="store_true",
                    help="Sadelestirilmis set: SoA'daki dokuman kodlari birlestirilmis "
                         "karsiliklarina cevrilir (var olmayan dokumana atif olmaz).")
    a = ap.parse_args()

    try:
        kurulus, sade, profil = hafiza.uretec_kimligi(a.kurulus, a.profil, a.sade)
    except ValueError as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        raise SystemExit(1)

    bilgi = dict(kurulus=kurulus, tarih=a.tarih, revizyon=a.revizyon,
                 hazirlayan=a.hazirlayan, onaylayan=a.onaylayan, gizlilik=a.gizlilik)
    try:
        bilgi.update(hafiza.uretec_ek_bilgi(profil, a.profil))
    except ValueError as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        raise SystemExit(1)
    os.makedirs(a.cikti, exist_ok=True)
    for ad in [x.strip() for x in a.hangi.split(",") if x.strip()]:
        if ad not in URETICILER:
            print(f"  ! bilinmeyen: {ad}")
            continue
        fn, dosya = URETICILER[ad]
        ek = {"sade": True} if (ad == "soa" and sade) else {}
        guvenli_uret(fn, bilgi, os.path.join(a.cikti, dosya_adi(dosya, bilgi.get("dil", "tr"))), **ek)


if __name__ == "__main__":
    main()
