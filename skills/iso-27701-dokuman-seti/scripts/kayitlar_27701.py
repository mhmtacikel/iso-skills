#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
kayitlar_27701.py — KVYS'nin tekrar eden Excel kayitlarini uretir.

Iki surumu de destekler. En degerli ucu:
  * SoA  — surum (2019/2025) ve role (sorumlu/isleyen/her-ikisi) gore dogru
           kontrol setini ve DOGRU NUMARALANDIRMAYI uretir. Elle yapildiginda
           en sik hata numaralandirmayi karistirmaktir.
  * envanter — VERBIS alan yapisina hizali kisisel veri isleme envanteri;
           zincirin basi.
  * gecis — 2019 -> 2025 esleme ve bosluk analizi tablosu.

Kullanim:
    python3 kayitlar_27701.py --kurulus "ACME A.S." --cikti "/yol/03_Kayitlar" \\
        --surum 2025 --rol her-ikisi --tarih 2026-08-11 \\
        --hangi envanter,soa,risk,dpia,basvuru,saklama,aktarim,ihlal,riza,\\
ifsa,altyuklenici,hedef,dof,yetkinlik,dokuman,zincir,gecis,kvkk

Surum/rol bayraklari:
    --surum 2019 | 2025
    --rol   sorumlu | isleyen | her-ikisi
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
KONTROLLER = os.path.join(BURASI, "..", "assets", "kontroller_27701.json")

STANDART = {
    "2019": "TS ISO/IEC 27701:2019 (ISO/IEC 27701:2019) — ISO/IEC 27001 eklentisi",
    "2025": "ISO/IEC 27701:2025 — Bağımsız Kişisel Veri Yönetim Sistemi",
}

VERI_KATEGORILERI = ["Kimlik", "İletişim", "Özlük", "Finans", "Hukuki İşlem",
                     "Müşteri İşlem", "İşlem Güvenliği", "Fiziksel Mekân Güvenliği",
                     "Pazarlama", "Görsel/İşitsel Kayıt", "Mesleki Deneyim",
                     "Özel Nitelikli"]
ILGILI_KISI = ["Çalışan", "Çalışan adayı", "Eski çalışan", "Stajyer",
               "Müşteri", "Potansiyel müşteri", "Ziyaretçi", "Tedarikçi çalışanı",
               "Hissedar/ortak", "Müşteri çalışanı (işleyen rolü)", "Diğer"]
HUKUKI_SEBEP = [
    "m.5/1 Açık rıza",
    "m.5/2-a Kanunlarda açıkça öngörülme",
    "m.5/2-b Fiili imkânsızlık",
    "m.5/2-c Sözleşmenin kurulması/ifası",
    "m.5/2-ç Hukuki yükümlülük",
    "m.5/2-d İlgili kişinin alenileştirmesi",
    "m.5/2-e Hakkın tesisi/kullanılması/korunması",
    "m.5/2-f Meşru menfaat",
    "m.6/3-a Açık rıza (özel nitelikli)",
    "m.6/3-b Kanunlarda açıkça öngörülme (özel nitelikli)",
    "m.6/3-c Fiili imkânsızlık / hayat veya beden bütünlüğünün korunması (özel nitelikli)",
    "m.6/3-ç Alenileştirme iradesine uygun işleme (özel nitelikli)",
    "m.6/3-d Hakkın tesisi/kullanılması/korunması (özel nitelikli)",
    "m.6/3-e Sır saklama yükümlüsünce sağlık amaçlı işleme (özel nitelikli)",
    "m.6/3-f İstihdam / İSG / sosyal güvenlik yükümlülüğü (özel nitelikli)",
    "m.6/3-g Vakıf / dernek ve benzeri kuruluşun üyeleri (özel nitelikli)",
]


EK_DISI_NOT = "Ek A dışından seçilen önlem listenin sonuna Diğer-1, Diğer-2 numarasıyla eklenir."


def _kayit(bilgi: dict, ad: str, kod: str) -> YSKayit:
    return YSKayit(kurulus=bilgi.get("kurulus", "[KURULUŞ]"), ad=ad, kod=kod,
                   standart=STANDART[bilgi.get("surum", "2025")], sistem="KVYS",
                   revizyon=bilgi.get("revizyon", "00"), tarih=bilgi.get("tarih", ""),
                   gizlilik=bilgi.get("gizlilik", "İç Kullanım"),
                   hazirlayan=bilgi.get("hazirlayan", ""), onaylayan=bilgi.get("onaylayan", ""),
                   sahip_rol=bilgi.get("sahip_rol", ""),
                   saklama_suresi=bilgi.get("saklama_suresi", ""),
                   durum=bilgi.get("durum", "Taslak"),
                   kapsam=bilgi.get("kapsam", ""),
                   **kayit_ek(bilgi))


def _kontroller() -> dict:
    with open(KONTROLLER, encoding="utf-8") as fh:
        return json.load(fh)


# ---------------------------------------------------------------------- SoA
def soa(bilgi: dict, cikti: str, uygulanmayan: dict | None = None,
        gerekce: dict | None = None, sorumlu: dict | None = None) -> str:
    """Uygulanabilirlik Bildirgesi — surum ve role gore dogru kontrol seti.

    Rol geregi uygulanmayan kontroller SILINMEZ; 'Uygulanabilir' = H yapilir ve
    'rol gereği uygulanabilir değil' gerekcesi yazilir. Denetci tam listeyi
    gormek ister.
    """
    uygulanmayan = {**madde_matrisi.haricler(bilgi.get("profil"), "iso-27701"), **(uygulanmayan or {})}
    gerekce = gerekce or {}
    sorumlu = sorumlu or {}
    surum = bilgi.get("surum", "2025")
    rol = bilgi.get("rol", "her-ikisi")
    k27 = _kontroller()
    proje = madde_matrisi.bildirge_bilgisi(bilgi, "iso-27701")

    satirlar = []
    gruplar = [("controller", "Veri sorumlusu", rol in ("sorumlu", "her-ikisi")),
               ("processor", "Veri işleyen", rol in ("isleyen", "her-ikisi"))]
    if surum == "2025":
        gruplar.append(("security", "Bilgi güvenliği (A.3)", True))

    for anahtar, grup_adi, rol_uygun in gruplar:
        for c in k27[anahtar]:
            no = c["v2019"] if (surum == "2019" and "v2019" in c) else c["v2025"]
            if surum == "2019":
                on = "A." if anahtar == "controller" else "B."
                no = on + c["v2019"]
            haric = uygulanmayan.get(no)
            if not rol_uygun:
                haric = haric or ("Kuruluş bu işleme faaliyetlerinde bu rolde "
                                  "bulunmadığından uygulanabilir değildir.")
            if haric:
                g = ""
            elif no in gerekce:
                g = gerekce[no]
            else:
                g = "[DOLDURULACAK: ilgili işleme faaliyeti no ve/veya mevzuat dayanağı]"
            kayit = proje.get(no, {})
            satirlar.append([
                no, grup_adi, c["baslik"], "H" if haric else "E", g,
                "", "" if haric else kayit.get("durum", "Planlandı"),
                "" if haric else kayit.get("dokuman", "" if proje else c["dokuman"]),
                sorumlu.get(no) or kayit.get("sorumlu", ""),
                "" if haric else kayit.get("kanit") or kayit.get("beklenen") or c["kanit"], haric or "", bilgi.get("tarih", ""),
            ])

    satirlar += [[x["madde"], "Ek A dışından", x["ad"], "E", x["gerekce"], "", x["durum"], x["dokuman"], x["sorumlu"], x["kanit"], "",
                  bilgi.get("tarih", "")] for x in madde_matrisi.bildirge_ekleri(bilgi, "iso-27701")]
    k = _kayit(bilgi, f"Uygulanabilirlik Bildirgesi (SoA) — {surum}",
               bilgi.get("kod_soa", "YS-KV-LS-11"))
    k.bilgi_sayfasi(
        aciklama=(f"ISO/IEC 27701:{surum} kapsamındaki Uygulanabilirlik Bildirgesi. "
                  f"Kuruluşun rolü: {rol}. Kontrollerin tamamı listelenmiştir; "
                  "rol gereği veya başka sebeple uygulanmayanlar silinmez, "
                  "gerekçesiyle işaretlenir."
                  + (" 2019 sürümünde bu bildirge, BGYS Uygulanabilirlik "
                     "Bildirgesi'nin eki veya genişletilmiş hâlidir."
                     if surum == "2019" else "")),
        kullanim_notu=("Risk değerlendirmesi veya işleme envanteri değiştiğinde gözden geçirilir. 2019 ve 2025 "
                       "sürümlerinin kontrol numaraları farklıdır; dosyada yalnız seçilen sürümün numaraları "
                       "kullanılır."))
    k.sayfa("SoA",
            ["Kontrol No", "Kontrol Grubu", "Kontrol Başlığı", "Uygulanabilir (E/H)",
             "Dahil Etme Gerekçesi", "İlgili İşleme Faaliyeti No", "Uygulama Durumu",
             "Uygulayan Doküman", "Sorumlu", "Doğrulama / Kanıt",
             "Hariç Tutma Gerekçesi", "Son Gözden Geçirme"],
            satirlar,
            genislikler=[13, 20, 46, 13, 40, 20, 15, 40, 16, 44, 44, 15],
            listeler={"Uygulanabilir (E/H)": ["E", "H"],
                      "Uygulama Durumu": ["Planlandı", "Uygulanıyor", "Uygulandı",
                                          "Kısmen", "Uygulanmıyor"]},
            durum_sutunu="Uygulama Durumu",
            notlar={"Hariç Tutma Gerekçesi":
                    "Boş bırakılamaz. Rol gereği uygulanmayanlar da gerekçelendirilir.",
                    "Kontrol No": EK_DISI_NOT,
                    "İlgili İşleme Faaliyeti No":
                    "Faaliyetin YS-KV-LS-01 envanterindeki numarası."})
    k.ozet_sayfasi("Özet", "SoA", "Uygulama Durumu",
                   ["Planlandı", "Uygulanıyor", "Uygulandı", "Kısmen", "Uygulanmıyor"])
    return k.kaydet(cikti)


# ----------------------------------------------------------------- envanter
def envanter(bilgi: dict, cikti: str, satirlar: list[dict] | None = None) -> str:
    """satirlar: {baslik: deger} sozlukleri."""
    k = _kayit(bilgi, "Kişisel Veri İşleme Envanteri", bilgi.get("kod_env", "YS-KV-LS-01"))
    k.bilgi_sayfasi(
        aciklama=("Kuruluşun hangi kişisel veriyi, ne amaçla ve hangi hukuki sebeple işlediğini gösteren liste. "
                  "Aydınlatma, saklama, aktarım ve risk kayıtları buradaki numaraya bağlanır. Alanlar VERBİS "
                  "bildirimiyle aynı sıradadır; envanter VERBİS kaydıyla aynı bilgiyi verir."),
        kullanim_notu=("Koyu başlıklı sütunlar her faaliyette doldurulur, açık başlıklı sütunlar yalnız o durum "
                       "varsa. 'Kuruluşun Rolü' sütununda her faaliyet için tek rol seçilir. Tek faaliyetin bütün "
                       "alanları Faaliyet Kartı sayfasından basılır. Yılda en az bir kez ve yeni işleme faaliyeti "
                       "başladığında güncellenir."))
    sutunlar = [("İF No", 9), ("Faaliyet Adı", 26), ("Süreç No", 9), ("Süreç Sahibi Birim", 17), ("Kuruluşun Rolü", 13),
                ("İlgili Kişi Grubu", 18), ("Veri Kategorileri", 22), ("Özel Nitelikli Var mı", 11), ("İşleme Amacı", 28),
                ("Hukuki Sebep", 24), ("Alıcı Grubu", 19), ("Yurt Dışına Aktarım", 10), ("Saklama Süresi", 12),
                ("VG No", 12), ("ED No", 9),
                ("Uyarı", 34), ("Adına İşlenen Veri Sorumlusu", 24), ("Müşteri Talimatı Ref.", 20), ("Alt İşleyenler", 28), ("Meşru Menfaat Testi No", 14), ("Toplama Yöntemi", 26),
                ("Aktarılan Taraflar (yurt içi)", 30), ("Aktarım No", 13), ("Sürenin Başlangıcı", 24),
                ("Saklama Dayanağı", 34), ("İmha Yöntemi", 24), ("Teknik Tedbirler", 34), ("İdari Tedbirler", 30),
                ("Aydınlatma Metni Ref.", 22), ("Rıza Gerekiyor mu", 15), ("Etki Değerlendirmesi Gerekli mi", 15),
                ("Kayıt Sayısı (yaklaşık)", 17), ("Risk Görülmedi Gerekçesi", 32), ("Son Güncelleme", 13), ("Durum", 12)]
    bas = [b for b, _ in sutunlar]
    satirlar = [{("Etki Değerlendirmesi Gerekli mi" if b == "DPIA Gerekli mi" else b): v for b, v in s.items()}     # eski baslik
                for s in satirlar or []]
    k.sayfa("İşleme Envanteri", bas, [[s.get(b, "") for b in bas] for s in satirlar],
            genislikler=[g for _, g in sutunlar],
            listeler={"Kuruluşun Rolü": ["Veri sorumlusu", "Veri işleyen",
                                          "Ortak veri sorumlusu"],
                      "Özel Nitelikli Var mı": ["Yok", "Var"],
                      "Hukuki Sebep": HUKUKI_SEBEP,
                      "Yurt Dışına Aktarım": ["Yok", "Var"],
                      "Rıza Gerekiyor mu": ["Hayır", "Evet", "Kısmen"],
                      "Etki Değerlendirmesi Gerekli mi": ["Hayır", "Evet", "Değerlendirilmedi"],
                      "Durum": ["Aktif", "Pilot", "Planlanan", "Sonlandırıldı"]},
            formuller={"Uyarı": ys_risk.uyari_formulu("İF No", [
                ('AND([Kuruluşun Rolü]{r}="Veri işleyen",[Müşteri Talimatı Ref.]{r}="")', "Müşterinin talimatı veya sözleşmesi yazılmamış."),
                ('AND([Kuruluşun Rolü]{r}="Veri işleyen",[Alt İşleyenler]{r}="")', "Alt işleyen yazılmamış; yoksa Yok yazılır."),
                ('AND([Yurt Dışına Aktarım]{r}="Var",OR([Alıcı Grubu]{r}="",[Alıcı Grubu]{r}="Yok"))',
                 "Yurt dışına aktarım var, alıcı yazılmamış."),
                ('AND([Etki Değerlendirmesi Gerekli mi]{r}="Evet",[ED No]{r}="")', "ED No yazılmamış.")])},
            durum_sutunu="Durum", bos_satir=60,
            notlar={"Müşteri Talimatı Ref.": "Rol Veri işleyen ise verinin hangi sözleşme veya talimatla işlendiği.",
                    "Alt İşleyenler": "Müşteri adına işlenen veriyi gören hizmet sağlayıcılar. Örnek: bulut barındırma firması. "
                                      "Müşteriye bildirilen listeyle aynı olur.",
                    "Süreç No": "Süreç listesindeki numara.",
                    "Özel Nitelikli Var mı": "Sağlık, sendika, din, biyometri ve benzeri. Kişi bunu serbest metin alanına kendisi "
                                             "yazabiliyorsa da Var seçilir.",
                    "Teknik Tedbirler": "Bugün çalışan önlem. Planlanan önlem risk formuna yazılır.",
                    "İdari Tedbirler": "Bugün uygulanan kural. Planlanan kural risk formuna yazılır.",
                    "Kuruluşun Rolü": "Bu faaliyetteki rol. Kuruluş başka bir faaliyette farklı rolde olabilir; tek "
                                      "faaliyette bir rolü vardır. Var olan işe yeni araç eklemek yeni İF açmaz, satır güncellenir.",
                    "Adına İşlenen Veri Sorumlusu": "Rol Veri işleyen ise hangi müşteri veya müşteri grubu adına işlendiği.",
                    "Alıcı Grubu": "VERBİS'teki alıcı grubu. Veriyi bizim için saklayan bulut ve e-posta hizmeti de alıcıdır. Alıcının adı Aktarılan Taraflar sütununa yazılır.",
                    "VG No": "Verinin durduğu varlık grubu (YS-BG-LS-01). 27001 kapsamda değilse sistem veya ortam adı yazılır.",
                    "ED No": "Gizlilik etki değerlendirmesi yapıldıysa numarası: ED-KV-01 (YS-KV-FR-03).",
                    "Risk Görülmedi Gerekçesi": "Faaliyete bağlı risk yoksa nedeni yazılır; ikisi birden boş kalmaz.",
                    "Hukuki Sebep": "İş neden yapılıyor? Sebep hukuk desteğiyle seçilir. Açık rıza, başka bir hukuki sebep yoksa seçilir. Örnek: ücret bordrosu kanuni "
                                    "yükümlülüktür, rıza istenmez.",
                    "Meşru Menfaat Testi No": "m.5/2-f seçildiyse yazılı dengeleme testi zorunlu.",
                    "Aktarım No": "Yurt dışına aktarım kaydının numarası: AK-01. Hangi ülkeye, kime ve hangi güvenceyle gittiği o kayıttadır.",
                    "Toplama Yöntemi": "Verinin geldiği yol. Örnek: web formu, müşterinin gönderdiği liste.",
                    "İmha Yöntemi": "Süre dolunca ne yapılıyor? Örnek: sistemden otomatik silme, kâğıdın imha makinesinden geçirilmesi.",
                    "Aydınlatma Metni Ref.": "Kişiye verilen aydınlatma metninin numarası veya adı.",
                    "Saklama Dayanağı": "Sürenin dayandığı kanun maddesi, zamanaşımı veya sözleşme hükmü. Yalnız '10 "
                                        "yıl' yazmak yetmez.",
                    "Sürenin Başlangıcı": "Tetikleyici olay: sözleşme sonu, son işlem, "
                                           "hesap dönemi kapanışı..."})
    ys_risk.kosullu_basliklar(k, "İşleme Envanteri", [
        "ED No", "Adına İşlenen Veri Sorumlusu", "Müşteri Talimatı Ref.", "Alt İşleyenler", "Meşru Menfaat Testi No", "Aktarılan Taraflar (yurt içi)", "Aktarım No",
        "Kayıt Sayısı (yaklaşık)", "Risk Görülmedi Gerekçesi"])
    ys_risk.sutun_bicimi(k, "İşleme Envanteri", ["Son Güncelleme"])
    k.baski_alani("İşleme Envanteri", "ED No")
    ys_risk.risk_karti(k, "İşleme Envanteri", ["Son Güncelleme"], ad="Faaliyet Kartı")
    k.ozet_sayfasi("Özet — Rol", "İşleme Envanteri", "Kuruluşun Rolü",
                   ["Veri sorumlusu", "Veri işleyen", "Ortak veri sorumlusu"])
    return k.kaydet(cikti)


# --------------------------------------------------------------------- risk
def risk(bilgi: dict, cikti: str, satirlar: list[dict] | None = None) -> str:
    """27701'e ozgu: KURULUSA etki ve KISIYE etki AYRI puanlanir, toplanmaz."""
    k = _kayit(bilgi, "Kişisel Veri Risk Envanteri", bilgi.get("kod_risk", "YS-KV-FR-05"))
    k.bilgi_sayfasi(
        aciklama=("Her riskin iki etkisi ayrı puanlanır: kuruluşa etkisi ve kişiye etkisi. Seviyeyi yüksek olan "
                  "belirler."),
        kullanim_notu=("Kişiye etkisi yüksek olan risk, kuruluşa etkisi düşük olsa bile öne alınır. Kırılgan grup "
                       "seviyeyi bir basamak yükseltir. Puanlardan biri boşsa seviye EKSİK görünür. Ortak kurallar "
                       "YS-PR-01'de, etki ölçütleri kişisel veri risk değerlendirme yöntemindedir."))
    kirilgan = '[Kırılgan Grup]{r}="Evet"'
    ys_risk.risk_sayfasi(
        k, "Risk Envanteri", {"Kuruluşa Etki": ys_risk.ETKI_KURULUS, "Kişiye Etki": ys_risk.ETKI_KISI},
        satirlar=satirlar or [], kontrol="Planlanan Kontroller (Ek A)", orta=[("Kırılgan Grup", 10, ys_risk.EVET_HAYIR)],
        sag=[("Risk Kategorisi", 22, ["Yetkisiz erişim/ifşa", "Aşırı veri toplama", "Amaç dışı kullanım",
                                      "Saklama süresi aşımı", "Hatalı/güncel olmayan veri", "Hukuki sebep eksikliği",
                                      "Aktarım riski", "Veri kaybı", "İlgili kişi hakkının kullanılamaması",
                                      "Otomatik karar/profilleme", "Tedarikçi riski"]),
             ("ED No", 9, None), *ys_risk.OZEL_SUTUNLAR],
        yukselt=kirilgan, nedenler=[(kirilgan, "Kırılgan grup. ")],
        uyarilar=ys_risk.ozel_uyarilar(),
        notlar={**ys_risk.OZEL_NOTLAR, "Kaynak No": "İşleme envanterindeki İF numarası.",
                "Planlanan Kontroller (Ek A)": "Önlem ve Ek A numarası. A.1 veri sorumlusunun, A.2 veri işleyenin, A.3 ikisinin "
                                               "kontrolleridir. Ek A'da olmayan önleme Diğer yazılır.",
                "Kişiye Etki": "Mahremiyet ihlali, ayrımcılık, maddi kayıp, "
                               "itibar zedelenmesi, veri üzerinde kontrol kaybı.",
                "ED No": "Risk bir etki değerlendirmesinden geldiyse numarası: ED-KV-01 (YS-KV-FR-03)."})
    return k.kaydet(cikti)


# --------------------------------------------------------------------- DPIA
ON_SUTUNLAR = [
    ("İF No", 9), ("Faaliyet Adı", 30), ("Değerlendirme Nedeni", 20), ("Karşılanan Kriterler", 15), ("Sonuç", 15),
    ("Gerekçe", 50), ("ED No", 12), ("Değerlendiren", 20), ("Değerlendirme Tarihi", 14), ("Uyarı", 40)]
KISI_ETKI_SUTUNLARI = [
    ("ED No", 11), ("Etkilenen Taraf", 20), ("Potansiyel Olumsuz Etki", 38), ("Nasıl Ortaya Çıkar", 38), ("Kırılgan Grup mu", 10),
    ("Şiddet (1-5)", 9), ("Olasılık (1-5)", 9), ("Öncelik", 10), ("Azaltıcı Önlem", 36), ("Kalan Şiddet", 9),
    ("Kalan Olasılık", 9), ("Kalan Öncelik", 10), ("Risk No", 12),
    ("Uyarı", 36), ("Öncelik Gerekçesi", 32), *((b, g) for b, g, _ in ys_risk.OZEL_SUTUNLAR), ("Durum", 10)]
DEG_SUTUNLARI = [
    ("ED No", 11), ("İF No", 8), ("Faaliyet Adı", 20), ("İşleme Amacı", 26), ("Gereklilik", 32), ("Ölçülülük", 32),
    ("Daha Az Veri Seçeneği", 30), ("Etkilenen İlgili Kişi Grubu", 18), ("Kalan En Yüksek Seviye", 11), ("Sonuç", 18),
    ("Onaylayan", 14), ("Onay Tarihi", 11), ("Sonraki Gözden Geçirme", 12),
    ("Uyarı", 40), ("İşlemenin Tanımı", 40), ("İşlenen Veri Tipleri", 28), ("Tahmini Kişi Sayısı", 14),
    ("İlgili Kişilerin Görüşü", 30), ("Diğer Görüşler", 28), ("Kurul Görüşü Gerekli mi", 14), ("İlgili ED No", 13),
    ("Yenileme Nedeni", 20), ("Değerlendiren", 18), ("Değerlendirme Tarihi", 14), ("Kaydın Saklama Süresi", 14), ("Durum", 14)]


def dpia(bilgi: dict, cikti: str, satirlar: list[dict] | None = None, etkiler: list[dict] | None = None,
         on: list[dict] | None = None, esikler: dict[int, tuple[str, str, str]] | None = None) -> str:
    """satirlar: Değerlendirme, etkiler: Kişiye Etkiler, on: Ön Değerlendirme satirlari ({baslik: deger}).

    esikler: {kriter sirasi: (uygulanir mi, esik/tanim, not)}; verilmeyen kriter bos kalir.
    """
    k = _kayit(bilgi, "Gizlilik Etki Değerlendirmesi (DPIA) Kayıtları", bilgi.get("kod_dpia", "YS-KV-FR-03"))
    yz = ys_risk.standart_var(bilgi, "iso-42001")
    esik = ["Özel nitelikli kişisel veri işleniyor (KVKK m.6)",
            "Otomatik karar verme veya profilleme var",
            "Sistematik izleme (kamera, konum, aktivite izleme)",
            "Çocuklara ait veri işleniyor",
            "Büyük ölçekli işleme",
            "Yeni teknoloji kullanımı (biyometrik, YZ tabanlı analiz)",
            "Yeterlilik kararı bulunmayan ülkeye aktarım",
            "İki veya daha fazla veri setinin eşleştirilmesi"]
    k.bilgi_sayfasi(
        aciklama="Kişisel veri işlemenin gerekli ve ölçülü olup olmadığını, kişiye ne zarar verebileceğini gösteren kayıt "
                 "(2019: 7.2.5 / 2025: A.1.2.6).",
        kullanim_notu="1) Yeni veya değişen her işleme faaliyeti Ön Değerlendirme sayfasına yazılır. 2) Eşik kriterlerinden biri "
                      "karşılanıyorsa Değerlendirme sayfasında ED-KV numarası açılır ve iş başlamadan bitirilir. 3) Her zarar "
                      "Kişiye Etkiler sayfasında ayrı satırdır."
                      + (" Faaliyette yapay zekâ da varsa YZ etki değerlendirmesi ayrıca yapılır; "
                         "iki kayıt İlgili ED No ile bağlanır." if yz else ""))
    k.sayfa("Eşik Kriterleri", ["Sıra", "Kriter", "Kriter Kullanılıyor mu", "Eşik/Tanım", "Not"],
            [[i, e, *(esikler or {}).get(i, ("", "[DOLDURULACAK: kişi veya kayıt sayısı]" if i == 5 else "", ""))]
             for i, e in enumerate(esik, start=1)], genislikler=[7, 56, 22, 30, 40],
            listeler={"Kriter Kullanılıyor mu": ["Evet", "Hayır"]},
            notlar={"Eşik/Tanım": "'Büyük ölçekli' gibi ifadeler sayıyla yazılır. Örnek: 10.000'den fazla kişi."})
    yenileme = ["Yeni faaliyet", "Amaç değişti", "Veri değişti", "Teknoloji değişti", "Aktarım değişti", "Olay sonrası",
                "Periyodik gözden geçirme"]
    bas = [b for b, _ in ON_SUTUNLAR]
    s, kriter = "[Sonuç]{r}", "[Karşılanan Kriterler]{r}"
    k.sayfa("Ön Değerlendirme", bas, [[x.get(b, "") for b in bas] for x in on or []], genislikler=[g for _, g in ON_SUTUNLAR],
            listeler={"Değerlendirme Nedeni": yenileme, "Sonuç": ["Gerekli", "Gerekli değil"]}, bos_satir=60,
            formuller={"Uyarı": ys_risk.uyari_formulu("İF No", [
                (f'{s}=""', "Sonuç yazılmamış."),
                (f'AND({s}="Gerekli",[ED No]{{r}}="")', "ED No yazılmamış."),
                (f'AND({s}="Gerekli değil",[Gerekçe]{{r}}="")', "Gerekçe yazılmamış."),
                (f'AND({s}="Gerekli değil",{kriter}<>"")', "Eşik kriteri karşılanıyor, değerlendirme gerekir.")])},
            notlar={"Karşılanan Kriterler": "Eşik Kriterleri sayfasındaki sıra numaraları. Örnek: 2, 6. Hiçbiri yoksa boş bırakılır. "
                                             "Emin olunmayan kriter yazılır; yönetim sistemi sorumlusu kontrol eder.",
                    "Gerekçe": "Değerlendirme gerekmiyorsa nedeni tek cümleyle yazılır."})
    ys_risk.sutun_bicimi(k, "Ön Değerlendirme", ["Değerlendirme Tarihi"])
    k.baski_alani("Ön Değerlendirme", "Değerlendirme Tarihi")

    etki_bas = [b for b, _ in KISI_ETKI_SUTUNLARI]
    bas = [b for b, _ in DEG_SUTUNLARI]
    k.sayfa("Değerlendirme", bas, [[x.get(b, "") for b in bas] for x in satirlar or []], genislikler=[g for _, g in DEG_SUTUNLARI],
            listeler={"Sonuç": ["Kabul edilebilir", "Ek önlemle kabul edilebilir", "Kabul edilemez — işleme yapılmayacak"],
                      "Kurul Görüşü Gerekli mi": ["Hayır", "Evet", "Değerlendirilecek"], "Yenileme Nedeni": yenileme,
                      "Durum": ["Taslak", "Tamamlandı", "Gözden geçirilecek"]},
            formuller={"Kalan En Yüksek Seviye": ys_risk.en_yuksek_formulu("Kişiye Etkiler", etki_bas),
                       "Uyarı": ys_risk.uyari_formulu("ED No", [
                           ('OR([Gereklilik]{r}="",[Ölçülülük]{r}="",[Daha Az Veri Seçeneği]{r}="",[İlgili Kişilerin Görüşü]{r}="",'
                            '[Kaydın Saklama Süresi]{r}="")', "Bir veya daha çok başlık boş; uygulanmıyorsa nedeni yazılır."),
                           ('[Kalan En Yüksek Seviye]{r}=""', "Kişiye Etkiler sayfasında puanlanmış zarar yok."),
                           ('AND([Sonuç]{r}<>"",[Onay Tarihi]{r}="")', "Onay tarihi yok."),
                           ('AND([Sonuç]{r}="Kabul edilebilir",[Kalan En Yüksek Seviye]{r}="Yüksek")',
                            "Kalan seviye Yüksek iken sonuç Kabul edilebilir olamaz.")])},
            durum_sutunu="Durum", bos_satir=30,
            notlar={"ED No": "ED-KV-01, ED-KV-02." + (" YZ etki değerlendirmesinin numarası ayrıdır (ED-YZ-01)." if yz else ""),
                    "Gereklilik": "Bu veri işlenmezse amaç neden gerçekleşmez?",
                    "Ölçülülük": "İşlenen veri, kişi sayısı ve süre amaca göre fazla mı?",
                    "Daha Az Veri Seçeneği": "Daha az veriyle veya kimliksiz veriyle yapma seçeneği ve neden seçildiği ya da seçilmediği.",
                    "İlgili Kişilerin Görüşü": "Kişilerin veya temsilcilerinin görüşü. Alınmadıysa nedeni yazılır.",
                    "Diğer Görüşler": "Hukuk, bilgi güvenliği veya veri sorumlusu irtibat kişisinin görüşü.",
                    "İlgili ED No": ("Faaliyette yapay zekâ varsa YZ etki değerlendirmesinin numarası: ED-YZ-01." if yz else
                                     "Aynı faaliyetin önceki veya bağlı etki değerlendirmesinin numarası."),
                    "Kaydın Saklama Süresi": "Bu değerlendirmenin ne kadar süre saklanacağı. Verinin saklama süresi değildir.",
                    "Kalan En Yüksek Seviye": "Formül. Kişiye Etkiler sayfasındaki kalan önceliklerin en yükseği.",
                    "Sonraki Gözden Geçirme": "Amaç, veri veya teknoloji değiştiğinde ve en geç iki yılda bir."})
    ys_risk.sutun_bicimi(k, "Değerlendirme", ["Onay Tarihi", "Sonraki Gözden Geçirme", "Değerlendirme Tarihi"])
    ys_risk.seviye_renklendir(k, "Değerlendirme", ["Kalan En Yüksek Seviye"])
    k.baski_alani("Değerlendirme", "Sonraki Gözden Geçirme")

    kirilgan = '[Kırılgan Grup mu]{r}="Evet"'
    k.sayfa("Kişiye Etkiler", etki_bas, [[x.get(b, "") for b in etki_bas] for x in etkiler or []],
            genislikler=[g for _, g in KISI_ETKI_SUTUNLARI], listeler=ys_risk.ETKI_LISTELERI,
            formuller=ys_risk.etki_formulleri(lambda siddet: kirilgan, [(kirilgan, "Kırılgan grup. ")]),
            durum_sutunu="Durum", bos_satir=60, notlar=ys_risk.ETKI_NOTLARI)
    ys_risk.seviye_renklendir(k, "Kişiye Etkiler", ["Öncelik", "Kalan Öncelik"])
    ys_risk.sutun_bicimi(k, "Kişiye Etkiler", (), ["Şiddet (1-5)", "Olasılık (1-5)", "Kalan Şiddet", "Kalan Olasılık"])
    k.baski_alani("Kişiye Etkiler", "Risk No")
    ys_risk.risk_karti(k, "Değerlendirme", ["Onay Tarihi", "Sonraki Gözden Geçirme", "Değerlendirme Tarihi"],
                       ad="Değerlendirme Kartı", ek=ys_risk.zarar_satirlari("Kişiye Etkiler", etki_bas))
    ys_risk.matris_sayfasi(k, {"Kişiye Etki": ys_risk.ETKI_KISI})
    return k.kaydet(cikti)


# ----------------------------------------------------------------- basvuru
def basvuru(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "İlgili Kişi Başvuru Kayıt Defteri",
               bilgi.get("kod_bsv", "YS-KV-LS-06"))
    k.bilgi_sayfasi(
        aciklama="İlgili kişi (veri sahibi) taleplerinin kaydı. KVKK m.13: en geç 30 gün.",
        kullanim_notu=("'Kalan Gün' ve 'Süre Uyumu' formüldür. Başvurunun 20. gününde sorumluya, 25. gününde "
                       "yöneticiye uyarı gider; yanıt 30. günü geçmez."))
    k.sayfa("Başvurular",
            ["Başvuru No", "Geliş Tarihi", "Kanal", "Başvuran (ilgili kişi)",
             "Adına İşlenen Veri Sorumlusu", "Veri Sorumlusuna İletim Tarihi", "Kimlik Doğrulama", "Vekâleten mi", "Talep Tipi",
             "İF No", "Talep Özeti", "Sorumlu",
             "Son Tarih (30 gün)", "Kalan Gün", "Yapılan İşlem",
             "Sonuç", "Ret Gerekçesi", "Ücret Talep Edildi mi",
             "Yanıt Tarihi", "Süre Uyumu", "Üçüncü Taraflara Bildirim",
             "Kurul'a Şikâyet Oldu mu", "Durum"],
            [], genislikler=[12, 13, 22, 24, 24, 16, 17, 13, 26, 15, 44, 18, 16, 12, 40,
                             16, 34, 18, 14, 14, 22, 20, 12],
            listeler={"Kanal": ["Yazılı (ıslak imza)", "KEP", "Güvenli elektronik imza",
                                 "Mobil imza", "Kayıtlı e-posta adresi", "Sistemde kayıtlı e-posta",
                                 "Başvuru formu (web)"],
                      "Kimlik Doğrulama": ["Yapıldı", "Ek bilgi istendi", "Yapılamadı"],
                      "Vekâleten mi": ["Hayır", "Evet"],
                      "Talep Tipi": ["Bilgi talebi (m.11/1-a)", "Erişim (m.11/1-b)",
                                      "Amaca uygun kullanım (m.11/1-c)",
                                      "Yurt içi/dışı aktarım bilgisi (m.11/1-ç)",
                                      "Düzeltme (m.11/1-d)", "Silme/yok etme (m.11/1-e)",
                                      "Üçüncü tarafa bildirim (m.11/1-f)",
                                      "Otomatik karara itiraz (m.11/1-g)",
                                      "Zararın giderilmesi (m.11/1-ğ)", "Rıza geri çekme"],
                      "Sonuç": ["Kabul", "Kısmen kabul", "Ret", "Konusuz kalma"],
                      "Ücret Talep Edildi mi": ["Hayır", "Evet"],
                      "Üçüncü Taraflara Bildirim": ["Gerekmedi", "Yapıldı", "Bekliyor"],
                      "Kurul'a Şikâyet Oldu mu": ["Hayır", "Evet"],
                      "Durum": ["Açık", "İşlemde", "Kapalı"]},
            formuller={
                "Son Tarih (30 gün)": '=IF([Geliş Tarihi]{r}="","",[Geliş Tarihi]{r}+30)',
                "Kalan Gün": '=IF(OR([Geliş Tarihi]{r}="",[Yanıt Tarihi]{r}<>"",[Veri Sorumlusuna İletim Tarihi]{r}<>""),"",'
                             '[Son Tarih (30 gün)]{r}-TODAY())',
                "Süre Uyumu": '=IF(OR([Yanıt Tarihi]{r}="",[Geliş Tarihi]{r}=""),"",'
                              'IF([Yanıt Tarihi]{r}<=[Son Tarih (30 gün)]{r},"Uygun","AŞILDI"))',
            },
            durum_sutunu="Durum", bos_satir=50,
            notlar={"Kalan Gün": "Bugüne göre otomatik. Negatifse süre aşılmış demektir. Başvuru veri sorumlusuna iletildiyse boş kalır.",
                    "Adına İşlenen Veri Sorumlusu": "Veri başka bir kuruluş adına işleniyorsa o kuruluşun adı. Kendi verimizse boş kalır.",
                    "Veri Sorumlusuna İletim Tarihi": "Başvurunun, adına veri işlenen kuruluşa gönderildiği gün. Yanıtı o kuruluş verir; "
                                                       "bizden istediği bilgi Yapılan İşlem sütununa yazılır.",
                    "Ret Gerekçesi": "Ret de yazılı ve gerekçeli olmalı; hukuki dayanak belirtilmeli.",
                    "Talep Tipi": "KVKK m.11 bentlerine göre; her bent ayrı iş akışı gerektirebilir."})
    k.ozet_sayfasi("Özet", "Başvurular", "Süre Uyumu", ["Uygun", "AŞILDI"])
    return k.kaydet(cikti)


# ---------------------------------------------------------------- saklama
def saklama(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Saklama ve İmha Tablosu", bilgi.get("kod_sak", "YS-KV-LS-02"))
    k.bilgi_sayfasi(
        aciklama="Kişisel Veri Saklama ve İmha Politikası'nın veri tablosu.",
        kullanim_notu=("'Sürenin Başlangıcı' ve 'Saklama Dayanağı' her satırda yazılır. Silinen veri yedekte bir süre"
                       " daha durur; yedekten ne zaman çıkacağı ayrı sütunda gösterilir."))
    k.sayfa("Saklama ve İmha",
            ["Sıra", "Veri Kategorisi", "İF No", "Saklama Ortamı",
             "Saklama Süresi", "Birim", "Sürenin Başlangıcı (tetikleyici olay)",
             "Saklama Dayanağı (mevzuat/zamanaşımı/sözleşme)", "İmha Yöntemi",
             "Yedekten Düşme Süresi", "İmha Sorumlusu", "Periyodik İmha Dönemi",
             "Son İmha Tarihi", "Sonraki İmha Tarihi", "Not"],
            [], genislikler=[7, 30, 15, 24, 14, 12, 34, 44, 26, 20, 18, 20, 15, 16, 34],
            listeler={"Birim": ["Gün", "Ay", "Yıl"],
                      "İmha Yöntemi": ["Silme", "Yok etme", "Anonim hâle getirme"],
                      "Periyodik İmha Dönemi": ["Haftalık", "Aylık", "3 ayda bir", "6 ayda bir", "Yıllık"],
                      "Saklama Ortamı": ["Elektronik (uygulama)", "Elektronik (dosya sunucu)",
                                          "Bulut", "Fiziksel arşiv", "Yedek ortam", "Karma"]},
            bos_satir=50,
            notlar={"Saklama Dayanağı": "Kanunun adı ve madde numarası. Yalnız '10 yıl' yazmak yetmez.",
                    "Yedekten Düşme Süresi": "Yedek rotasyonu nedeniyle verinin yedekten "
                                              "ne kadar sürede tamamen çıkacağı.",
                    "Periyodik İmha Dönemi": "İmha Yönetmeliği periyodik imha öngörür; "
                                              "kuruluşun belirlediği periyot yazılır."})
    return k.kaydet(cikti)


# ---------------------------------------------------------------- aktarim
def aktarim(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Yurt Dışı Aktarım Envanteri", bilgi.get("kod_akt", "YS-KV-LS-04"))
    k.bilgi_sayfasi(
        aciklama="Yurt dışına kişisel veri aktarımlarının kaydı (KVKK m.9).",
        kullanim_notu=("Kullanılan her bulut hizmetinin sunucularının hangi ülkede olduğu sorulur. Sunucu yurt "
                       "dışındaysa bu bir yurt dışı aktarımdır ve listeye yazılır."))
    k.sayfa("Yurt Dışı Aktarım",
            ["Aktarım No", "İF No", "Alıcı (unvan)", "Alıcı Ülke",
             "Alıcının Rolü", "Aktarılan Veri Kategorileri", "Özel Nitelikli Var mı",
             "Aktarım Amacı", "Aktarım Sıklığı", "Hukuki Dayanak (m.9)",
             "Dayanak Belgesi / Referansı", "Kurul Bildirim/İzin Durumu",
             "Aktarım Kanalı ve Güvenlik Önlemi", "Sözleşme Referansı",
             "Başlangıç Tarihi", "Gözden Geçirme Tarihi", "Durum"],
            [], genislikler=[11, 15, 26, 16, 18, 30, 17, 34, 16, 34, 30, 22, 34, 20,
                             16, 17, 12],
            listeler={"Alıcının Rolü": ["Veri sorumlusu", "Veri işleyen", "Alt yüklenici"],
                      "Özel Nitelikli Var mı": ["Yok", "Var"],
                      "Aktarım Sıklığı": ["Sürekli", "Periyodik", "Tek seferlik", "Talep üzerine"],
                      "Hukuki Dayanak (m.9)": ["Yeterlilik kararı bulunan ülke",
                                                "Standart sözleşme",
                                                "Bağlayıcı şirket kuralları",
                                                "Taahhütname (Kurul izinli)",
                                                "İstisnai hâl",
                                                "[DOLDURULACAK: teyit edilecek]"],
                      "Kurul Bildirim/İzin Durumu": ["Gerekmedi", "Bildirildi", "İzin alındı",
                                                      "Beklemede", "[DOLDURULACAK]"],
                      "Durum": ["Aktif", "Sonlandırıldı", "Planlanan"]},
            durum_sutunu="Durum", bos_satir=40,
            notlar={"Hukuki Dayanak (m.9)": "Aktarımın dayanağı ve bildirim gerekip gerekmediği güncel Kurul "
                                            "düzenlemesinden kontrol edilir.",
                    "Alıcı Ülke": "Bulut hizmetlerinde veri barındırma bölgesi yazılır."})
    k.sayfa("İfşa Kayıtları",
            ["Tarih", "İF No", "Alıcı (unvan)", "Alıcı Türü", "Paylaşılan Veri", "Kişi Sayısı",
             "Amaç ve Hukuki Dayanak (KVKK m.8)", "Talep veya Sözleşme Referansı", "Paylaşım Kanalı", "Onaylayan", "Not"],
            [], genislikler=[13, 10, 30, 20, 34, 11, 36, 28, 24, 26, 30], bos_satir=40,
            listeler={"Alıcı Türü": ["Resmî makam", "Düzenli alıcı (ilk kayıt)", "Tek seferlik alıcı"]},
            notlar={"Alıcı Türü": "Düzenli alıcı bir kez yazılır, paylaşılan veri değişince yeni satır açılır. Resmî "
                                  "makama ve tek seferlik alıcıya yapılan her paylaşım ayrı satırdır.",
                    "İF No": "Yalnız veri sorumlusu olunan faaliyetler. Müşteri adına işlenen verinin paylaşımı "
                             "YS-KV-LS-07 İfşa ve Paylaşım Kayıt Defteri'ne yazılır."})
    return k.kaydet(cikti)


# ------------------------------------------------------------------- ihlal
def ihlal(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Veri İhlali Kayıt Defteri", bilgi.get("kod_ihl", "YS-KV-LS-10"))
    olaylar = ys_risk.standart_var(bilgi, "iso-27001")
    sure = ("Süre saat olarak hesaplanır, çünkü 72 saat takvim gününe yuvarlanamaz. '72 Saat Uyumu' "
            "formüldür.")
    k.bilgi_sayfasi(
        aciklama=("Bütün bilgi güvenliği olaylarının ve kişisel veri ihlallerinin kaydı (A.5.25, A.5.26, A.5.28; "
                  "KVKK m.12/5)." if olaylar else "Kişisel veri ihlallerinin kaydı (KVKK m.12/5)."),
        kullanim_notu=("Her olay önce Güvenlik Olayları sayfasına yazılır. Kişisel veri etkilendiyse İhlal Kayıtları "
                       "sayfasında da satır açılır ve iki kayıt numarayla bağlanır. " if olaylar else "") + sure)
    if olaylar:
        k.sayfa("Güvenlik Olayları",
                ["Olay No", "Bildirim Tarihi/Saati", "Bildiren (rol)", "Ne Oldu (özet)", "Etkilenen Sistem veya Varlık",
                 "Olay mı", "Önem", "Kişisel Veri Etkilendi mi", "İhlal No", "Müdahale Başlangıcı", "Yapılan İşlem",
                 "Kanıtın Yeri", "Kök Neden", "Düzeltici Faaliyet No", "Kapanış Tarihi", "Durum"],
                [], genislikler=[11, 18, 24, 44, 28, 14, 12, 16, 11, 18, 44, 32, 36, 14, 14, 12], bos_satir=40,
                durum_sutunu="Durum",
                listeler={"Olay mı": ["Olay", "Zayıflık", "Yanlış alarm"], "Önem": ["Kritik", "Yüksek", "Orta", "Düşük"],
                          "Kişisel Veri Etkilendi mi": ["Hayır", "Evet", "İnceleniyor"],
                          "Durum": ["Açık", "İncelemede", "Kapalı"]},
                notlar={"Kişisel Veri Etkilendi mi": "Evet ise İhlal Kayıtları sayfasında satır açılır; bildirim süreleri "
                                                     "öğrenme anından başlar."})
    k.sayfa("İhlal Kayıtları",
            ["İhlal No", "Tespit Tarihi/Saati", "Öğrenme Tarihi/Saati", "Kaynak",
             "İhlal Tipi", "Ne Oldu (özet)", "Etkilenen Veri Kategorileri",
             "Özel Nitelikli Var mı", "Etkilenen Kişi Sayısı",
             "Etkilenen İlgili Kişi Grubu", "İF No", "Olası Sonuçlar",
             "Acil Müdahale", "Kurul'a Bildirim Gerekli mi", "Bildirim Karar Gerekçesi",
             "Kurul Bildirim Tarihi/Saati", "Geçen Saat", "72 Saat Uyumu",
             "Müşteri Kurum", "Sözleşmedeki Bildirim Süresi (saat)",
             "Kuruma Bildirim Tarihi/Saati", "Kurum Bildirimi Uyumu",
             "İlgili Kişiye Bildirim", "Bildirim Yöntemi", "Kök Neden",
             "DÖF No", "Kapanış Tarihi", "Durum"],
            [], genislikler=[11, 18, 18, 22, 24, 44, 30, 17, 16, 26, 15, 34, 40, 22,
                             40, 20, 13, 15, 26, 18, 20, 16, 20, 22, 40, 12, 14, 12],
            listeler={"Kaynak": ["Çalışan bildirimi", "İzleme sistemi", "İlgili kişi şikâyeti",
                                  "Tedarikçi bildirimi", "Denetim", "Üçüncü taraf uyarısı"],
                      "İhlal Tipi": ["Gizlilik (yetkisiz erişim/ifşa)",
                                      "Bütünlük (yetkisiz değişiklik)",
                                      "Erişilebilirlik (kayıp/erişilemezlik)", "Karma"],
                      "Özel Nitelikli Var mı": ["Yok", "Var"],
                      "Kurul'a Bildirim Gerekli mi": ["Evet", "Hayır", "Değerlendiriliyor"],
                      "İlgili Kişiye Bildirim": ["Yapıldı", "Gerekmedi", "Bekliyor"],
                      "Durum": ["Açık", "İncelemede", "Kapalı"]},
            formuller={
                "Geçen Saat": '=IF(OR([Öğrenme Tarihi/Saati]{r}="",'
                              '[Kurul Bildirim Tarihi/Saati]{r}=""),"",'
                              'ROUND(([Kurul Bildirim Tarihi/Saati]{r}-'
                              '[Öğrenme Tarihi/Saati]{r})*24,1))',
                "72 Saat Uyumu": '=IF([Geçen Saat]{r}="","",'
                                 'IF([Geçen Saat]{r}<=72,"Uygun","AŞILDI"))',
                "Kurum Bildirimi Uyumu": '=IF([Müşteri Kurum]{r}="","",'
                                         'IF(OR([Öğrenme Tarihi/Saati]{r}="",'
                                         '[Sözleşmedeki Bildirim Süresi (saat)]{r}=""),"EKSİK",'
                                         'IF([Kuruma Bildirim Tarihi/Saati]{r}="","BEKLİYOR",'
                                         'IF(ROUND(([Kuruma Bildirim Tarihi/Saati]{r}-'
                                         '[Öğrenme Tarihi/Saati]{r})*24,1)<='
                                         '[Sözleşmedeki Bildirim Süresi (saat)]{r},"Uygun","AŞILDI"))))',
            },
            durum_sutunu="72 Saat Uyumu", bos_satir=40,
            notlar={"Öğrenme Tarihi/Saati": "72 saat, ihlalin öğrenildiği andan başlar. İhlalin gerçekleştiği an "
                                            "farklı olabilir.",
                    "Geçen Saat": "Otomatik. Tarih hücrelerini tarih-saat biçiminde girin.",
                    "Müşteri Kurum": "Veri müşteri kurum adına işleniyorsa yazılır. İhlal birden çok kurumu "
                                     "etkiliyorsa her kurum için ayrı satır açılır.",
                    "Bildirim Karar Gerekçesi": "Bildirim yapılmadıysa nedeni ve kararı verenin unvanı yazılır."})
    k.ozet_sayfasi("Özet", "İhlal Kayıtları", "72 Saat Uyumu", ["Uygun", "AŞILDI"])
    return k.kaydet(cikti)


# --------------------------------------------------------- diger kayitlar
def riza(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Açık Rıza Kayıt Defteri", bilgi.get("kod_riz", "YS-KV-LS-05"))
    k.bilgi_sayfasi(
        aciklama="Açık rıza kayıtları (2019: 7.2.4 / 2025: A.1.2.5).",
        kullanim_notu=("Açık rıza, başka bir hukuki sebep yoksa alınır. İşleme sözleşmenin ifası veya kanuni "
                       "yükümlülük için zaten gerekliyse rıza istenmez; istenirse kişi rızasını geri aldığında "
                       "işlemenin duracağını sanır. Kişi verdiği rızayı geri alabilmelidir."))
    k.sayfa("Rıza Kayıtları",
            ["Kayıt No", "İlgili Kişi (kimlik/ref)", "İF No", "Rıza Konusu",
             "Rıza Metni Sürümü", "Alınma Tarihi/Saati", "Alınma Kanalı",
             "Bilgilendirme Yapıldı mı", "Ayrı ve Özgür İrade Teyidi",
             "Geçerlilik Süresi", "Geri Çekildi mi", "Geri Çekilme Tarihi",
             "Geri Çekilme Sonrası İşlem", "Kanıt Referansı", "Durum"],
            [], genislikler=[11, 26, 15, 34, 18, 18, 22, 20, 24, 16, 15, 17, 34, 22, 12],
            listeler={"Alınma Kanalı": ["Web formu", "Mobil uygulama", "Islak imza",
                                         "Elektronik imza", "Çağrı merkezi (kayıtlı)", "Diğer"],
                      "Bilgilendirme Yapıldı mı": ["Evet", "Hayır"],
                      "Ayrı ve Özgür İrade Teyidi": ["Evet", "Hayır"],
                      "Geri Çekildi mi": ["Hayır", "Evet"],
                      "Durum": ["Geçerli", "Geri çekildi", "Süresi doldu"]},
            durum_sutunu="Durum", bos_satir=40,
            notlar={"Ayrı ve Özgür İrade Teyidi": "Rıza, aydınlatmayla veya hizmet şartıyla "
                                                   "aynı kutucuğa bağlanmışsa 'Hayır' işaretlenmeli "
                                                   "ve düzeltilmelidir."})
    return k.kaydet(cikti)


def ifsa(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "İfşa ve Paylaşım Kayıt Defteri", bilgi.get("kod_ifs", "YS-KV-LS-07"))
    k.bilgi_sayfasi(aciklama="Üçüncü taraflara yapılan kişisel veri ifşalarının kaydı.")
    k.sayfa("İfşa Kayıtları",
            ["Kayıt No", "Tarih", "İF No", "İfşa Edilen Taraf",
             "Taraf Tipi", "İfşa Edilen Veri", "Etkilenen Kişi Sayısı", "İfşa Amacı",
             "Hukuki Dayanak", "Talep Eden Makam (varsa)", "Talep Belgesi Ref.",
             "Hukuki İnceleme Yapıldı mı", "Müşteriye/İlgili Kişiye Bildirim",
             "Bildirim Yapılmadıysa Gerekçe", "Onaylayan", "Onay Tarihi", "Sorumlu", "Durum"],
            [], genislikler=[11, 13, 15, 26, 20, 34, 16, 34, 30, 26, 20, 22, 26, 34, 20, 13, 18, 12],
            listeler={"Taraf Tipi": ["Kamu kurumu", "Kolluk", "Yargı", "Tedarikçi",
                                      "İş ortağı", "Denetim kuruluşu", "Diğer"],
                      "Hukuki İnceleme Yapıldı mı": ["Evet", "Hayır"],
                      "Müşteriye/İlgili Kişiye Bildirim": ["Yapıldı", "Yasal engel var",
                                                            "Gerekmedi", "Bekliyor"],
                      "Durum": ["Tamamlandı", "İşlemde"]},
            bos_satir=40,
            notlar={"Müşteriye/İlgili Kişiye Bildirim": "Veri işleyen rolündeyseniz yasal "
                                                         "talepleri müşteriye bildirmeniz "
                                                         "beklenir (yasal engel yoksa)."})
    return k.kaydet(cikti)


def altyuklenici(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Tedarikçi ve Alt Yüklenici Envanteri",
               bilgi.get("kod_alt", "YS-KV-LS-09"))
    k.bilgi_sayfasi(
        aciklama="Veri işleyen ve alt yüklenici envanteri (2019: 8.5.6–8.5.8 / 2025: A.2.5.7–A.2.5.9).",
        kullanim_notu="Alt yüklenici değişmeden önce müşteriye bildirilir.")
    k.sayfa("Tedarikçi / Alt Yüklenici",
            ["Sıra", "Unvan", "Tip", "Sağlanan Hizmet", "İF No",
             "İşlenen Veri Kategorileri", "Özel Nitelikli Var mı", "Lokasyon / Ülke",
             "Yurt Dışı Aktarım Var mı", "Sözleşme No", "Veri İşleme Eki Var mı",
             "Gizlilik Taahhüdü", "Değerlendirme Tarihi", "Değerlendirme Sonucu",
             "Müşteri Onayı Alındı mı", "Değişiklik Bildirim Yükümlülüğü",
             "Denetim Hakkı", "Son Denetim", "Sözleşme Bitiş", "Çıkış/İmha Planı", "Durum"],
            [], genislikler=[7, 26, 18, 30, 15, 30, 17, 20, 20, 14, 20, 16, 16, 20,
                             20, 24, 15, 14, 14, 30, 12],
            listeler={"Tip": ["Veri işleyen", "Alt yüklenici", "Ortak veri sorumlusu",
                               "Bağımsız veri sorumlusu"],
                      "Özel Nitelikli Var mı": ["Yok", "Var"],
                      "Yurt Dışı Aktarım Var mı": ["Yok", "Var"],
                      "Veri İşleme Eki Var mı": ["Var", "Yok", "Hazırlanıyor"],
                      "Gizlilik Taahhüdü": ["Var", "Yok"],
                      "Değerlendirme Sonucu": ["Uygun", "Şartlı uygun", "Uygun değil"],
                      "Müşteri Onayı Alındı mı": ["Evet", "Hayır", "Gerekmedi"],
                      "Denetim Hakkı": ["Var", "Yok"],
                      "Durum": ["Aktif", "Değerlendirmede", "Sonlandırıldı"]},
            durum_sutunu="Durum", bos_satir=40)
    return k.kaydet(cikti)


def dof(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Uygunsuzluk ve Düzeltici Faaliyet Takip Formu",
               bilgi.get("kod_dof", "YS-FR-04"))
    k.bilgi_sayfasi(aciklama="Uygunsuzluk ve düzeltici faaliyet kayıtları.")
    k.sayfa("DÖF Takip",
            ["DÖF No", "Tespit Tarihi", "Kaynak", "Uygunsuzluk Tanımı",
             "İlgili Madde/Kontrol", "Sınıf", "Acil Düzeltme",
             "Kök Neden Analizi (yöntem + sonuç)", "Benzer Uygunsuzluk Taraması",
             "Düzeltici Faaliyet", "Sorumlu", "Termin", "Tamamlanma",
             "Etkinlik Doğrulama Yöntemi", "Doğrulama Tarihi", "Doğrulayan",
             "KVYS Değişikliği Gerekti mi", "Durum", "Etkilediği Risk No"],
            [], genislikler=[10, 13, 24, 44, 20, 12, 34, 44, 30, 44, 16, 12, 14,
                             34, 16, 16, 24, 12, 16],
            listeler={"Kaynak": ["İç tetkik", "Dış tetkik", "Veri ihlali",
                                  "İlgili kişi şikâyeti", "Kurul kararı/incelemesi",
                                  "DPIA sonucu", "İzleme/ölçme", "YGG", "Diğer"],
                      "Sınıf": ["Majör", "Minör", "Gözlem"],
                      "KVYS Değişikliği Gerekti mi": ["Evet", "Hayır"],
                      "Durum": ["Açık", "Devam", "Kapalı"]},
            durum_sutunu="Durum", bos_satir=40)
    k.ozet_sayfasi("Özet", "DÖF Takip", "Durum", ["Açık", "Devam", "Kapalı"])
    return k.kaydet(cikti)


def yetkinlik(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Yetkinlik ve Eğitim Matrisi", bilgi.get("kod_yet", "YS-FR-01"))
    k.bilgi_sayfasi(aciklama="Yetkinlik ve farkındalık kayıtları.",
                    kullanim_notu="Kişisel veri yetkinliği hukuki + teknik + süreç boyutludur.")
    k.sayfa("Yetkinlik Matrisi",
            ["Sıra", "Rol / Unvan", "Kişi", "KVYS'deki Görevi",
             "Hukuki Yetkinlik (KVKK)", "Teknik Yetkinlik", "Süreç Yetkinliği",
             "Yetkinlik Kanıtı", "Mevcut Durum", "Boşluk", "Planlanan Eğitim",
             "Termin", "Tamamlanma", "Etkinlik Değerlendirmesi", "Sonraki Tazeleme"],
            [], genislikler=[7, 22, 20, 26, 24, 22, 22, 34, 14, 24, 28, 12, 14, 30, 16],
            listeler={x: ["Yeterli", "Kısmen", "Yetersiz", "Gerekli değil"] for x in
                      ["Hukuki Yetkinlik (KVKK)", "Teknik Yetkinlik", "Süreç Yetkinliği"]},
            bos_satir=40)
    k.sayfa("Farkındalık Kayıtları",
            ["Tarih", "Faaliyet", "Konu", "Hedef Kitle", "Katılımcı Sayısı",
             "Katılım Oranı", "Ölçüm Yöntemi", "Sonuç", "Sorumlu", "Kanıt Dosyası"],
            [], genislikler=[13, 26, 32, 22, 15, 14, 24, 24, 18, 26], bos_satir=30)
    return k.kaydet(cikti)


def dokuman_listesi(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "Doküman Ana Listesi", bilgi.get("kod_dok", "YS-FR-05"))
    k.bilgi_sayfasi(aciklama="Dokümante bilgilerin kontrol listesi.")
    k.sayfa("İç Dokümanlar",
            ["Doküman No", "Doküman Adı", "Tip", "Revizyon", "Yayın Tarihi",
             "Son Revizyon", "Hazırlayan", "Onaylayan", "Dağıtım / Erişim",
             "Gizlilik", "Saklama Süresi", "Ortam", "İlgili Madde/Kontrol", "Durum"],
            [], genislikler=[13, 44, 10, 10, 13, 14, 18, 18, 24, 13, 14, 12, 24, 12],
            listeler={"Tip": ["El Kitabı", "Politika", "Prosedür", "Talimat", "Plan",
                              "Form", "Liste", "Rapor"],
                      "Gizlilik": k.secenek("siniflandirma", ["Açık", "İç Kullanım", "Gizli"]),
                      "Ortam": ["Elektronik", "Basılı", "Her ikisi"],
                      "Durum": ["Yürürlükte", "Taslak", "Yürürlükten kalktı"]},
            durum_sutunu="Durum", bos_satir=50)
    k.sayfa("Yayımlanan Metinler",
            ["Sıra", "Metin", "Hedef Grup", "Sürüm", "Yayım Tarihi", "Yayım Yeri",
             "Önceki Sürüm Arşivi", "Son Gözden Geçirme", "Sorumlu"],
            [["1", "Aydınlatma Metni — Çalışan", "Çalışan", "", "", "", "", "", ""],
             ["2", "Aydınlatma Metni — Çalışan Adayı", "Aday", "", "", "", "", "", ""],
             ["3", "Aydınlatma Metni — Müşteri", "Müşteri", "", "", "", "", "", ""],
             ["4", "Aydınlatma Metni — Ziyaretçi", "Ziyaretçi", "", "", "", "", "", ""],
             ["5", "Açık Rıza Metni", "Değişken", "", "", "", "", "", ""],
             ["6", "Çerez Aydınlatma Metni", "Web ziyaretçisi", "", "", "", "", "", ""]],
            genislikler=[7, 40, 22, 12, 14, 30, 24, 17, 18], bos_satir=15,
            notlar={"Önceki Sürüm Arşivi": "Bir ilgili kişiye hangi sürümün sunulduğunu "
                                            "kanıtlamak için eski sürümler saklanmalıdır."})
    return k.kaydet(cikti)


def zincir(bilgi: dict, cikti: str) -> str:
    """Envanter zincir kontrolu — denetcinin yapacagi testi onceden yapar."""
    k = _kayit(bilgi, "Envanter Zincir Kontrolü", bilgi.get("kod_zin", "Yol Gösterici"))
    k.bilgi_sayfasi(
        aciklama=("Denetçi envanterden bir faaliyet seçer ve sırayla şu kayıtlarına bakar: hukuki sebep, aydınlatma, "
                  "saklama, aktarım, gizlilik etki değerlendirmesi, Uygulanabilirlik Bildirgesi. Bu tablo aynı "
                  "kontrolü denetimden önce yapar."),
        kullanim_notu="Altı halkanın tamamı 'Evet' olmalıdır.")
    k.sayfa("Zincir Kontrolü",
            ["İF No", "Faaliyet Adı", "Hukuki sebep yazılı mı",
             "Aydınlatma metni var mı", "Saklama süresi + dayanak var mı",
             "Aktarım envanterinde var mı (gerekiyorsa)", "DPIA yapıldı mı (gerekiyorsa)",
             "SoA'ya bağlı mı", "Zincir Durumu", "Eksik Halka", "Aksiyon", "Sorumlu"],
            [], genislikler=[11, 34, 20, 20, 24, 28, 24, 15, 14, 26, 40, 18],
            listeler={x: ["Evet", "Hayır", "Gerekmiyor"] for x in
                      ["Hukuki sebep yazılı mı", "Aydınlatma metni var mı",
                       "Saklama süresi + dayanak var mı",
                       "Aktarım envanterinde var mı (gerekiyorsa)",
                       "DPIA yapıldı mı (gerekiyorsa)", "SoA'ya bağlı mı"]},
            formuller={"Zincir Durumu":
                       '=IF(COUNTBLANK([Hukuki sebep yazılı mı]{r}:[SoA\'ya bağlı mı]{r})=6,"",'
                       'IF(COUNTIF([Hukuki sebep yazılı mı]{r}:[SoA\'ya bağlı mı]{r},"Hayır")=0,'
                       '"OK","EKSİK"))'},
            bos_satir=50)
    return k.kaydet(cikti)


def kvkk(bilgi: dict, cikti: str) -> str:
    k = _kayit(bilgi, "KVKK Uyum Matrisi", bilgi.get("kod_kvkk", "YS-KV-LS-03"))
    k.bilgi_sayfasi(
        aciklama=("27701 kontrolleri ile 6698 sayılı KVKK ve ikincil mevzuat "
                  "yükümlülüklerinin eşlemesi."),
        kullanim_notu=("27701 kontrolleri ile KVKK maddelerinin hangi noktada aynı işi istediğini gösterir. 27701 "
                       "belgesi almak KVKK'ya uyulduğu anlamına gelmez. Hukuki yorum gereken satırda hukuk biriminin "
                       "görüşü alınır."))
    satirlar = [
        ["m.4", "Genel ilkeler (hukuka uygunluk, doğruluk, amaçla sınırlılık, ölçülülük, süre)", "", "", "", "", ""],
        ["m.5", "Kişisel verilerin işlenme şartları", "", "", "", "", ""],
        ["m.6", "Özel nitelikli kişisel verilerin işlenme şartları", "", "", "", "", ""],
        ["m.7", "Silme, yok etme, anonim hâle getirme", "", "", "", "", ""],
        ["m.8", "Yurt içi aktarım", "", "", "", "", ""],
        ["m.9", "Yurt dışına aktarım", "", "", "", "", ""],
        ["m.10", "Aydınlatma yükümlülüğü", "", "", "", "", ""],
        ["m.11", "İlgili kişinin hakları", "", "", "", "", ""],
        ["m.12", "Veri güvenliğine ilişkin yükümlülükler", "", "", "", "", ""],
        ["m.12/5", "Veri ihlali bildirimi (Kurul ve ilgili kişi)", "", "", "", "", ""],
        ["m.13", "İlgili kişinin başvurusu (30 gün)", "", "", "", "", ""],
        ["m.14", "Kurula şikâyet", "", "", "", "", ""],
        ["m.16", "Veri Sorumluları Sicili (VERBİS)", "", "", "", "", ""],
        ["m.28", "İstisnalar", "", "", "", "", ""],
        ["İkincil", "Aydınlatma Yükümlülüğünün Yerine Getirilmesi Tebliği", "", "", "", "", ""],
        ["İkincil", "Başvuru Usul ve Esasları Tebliği", "", "", "", "", ""],
        ["İkincil", "Silme, Yok Etme veya Anonim Hâle Getirme Yönetmeliği", "", "", "", "", ""],
        ["İkincil", "Veri Sorumluları Sicili Hakkında Yönetmelik", "", "", "", "", ""],
        ["Rehber", "Kurul Veri Güvenliği Rehberi", "", "", "", "", ""],
        ["Sektörel", "[DOLDURULACAK: tabi olunan sektörel düzenleme]", "", "", "", "", ""],
    ]
    k.sayfa("KVKK Uyum Matrisi",
            ["Mevzuat Referansı", "Yükümlülük", "İlgili 27701 Kontrolü",
             "Karşılayan Doküman", "Kanıt", "Uyum Durumu", "Boşluk / Aksiyon",
             "Sorumlu", "Termin", "Son Değerlendirme"],
            [s + ["", "", ""] for s in satirlar],
            genislikler=[18, 50, 26, 34, 40, 15, 40, 18, 12, 17],
            listeler={"Uyum Durumu": ["Uygun", "Kısmen", "Uygun değil", "Değerlendirilmedi"]},
            durum_sutunu="Uyum Durumu", bos_satir=20,
            notlar={"İlgili 27701 Kontrolü": "Sürüme göre doğru numaralandırmayı kullanın.",
                    "Yükümlülük": "İkincil mevzuatın güncel içeriği doğrulanmadan yazılmamalıdır."})
    k.sayfa("VERBİS Karşılaştırma",
            ["Sıra", "VERBİS Alanı", "Envanterdeki Karşılığı", "Tutarlı mı",
             "Fark Açıklaması", "Aksiyon", "Sorumlu", "Son Kontrol"],
            [[i + 1, a, b, "", "", "", "", ""] for i, (a, b) in enumerate([
                ("Veri kategorileri", "Veri Kategorileri"),
                ("Veri konusu kişi grubu", "İlgili Kişi Grubu"),
                ("Veri işleme amaçları", "İşleme Amacı"),
                ("Alıcı / alıcı grupları", "Aktarılan Taraflar"),
                ("Yabancı ülkelere aktarım", "Yurt Dışına Aktarım"),
                ("Azami saklama süresi", "Saklama Süresi"),
                ("Veri güvenliği tedbirleri", "Teknik ve İdari Tedbirler"),
            ])],
            genislikler=[7, 34, 34, 14, 40, 34, 18, 15],
            listeler={"Tutarlı mı": ["Evet", "Hayır", "Kısmen"]},
            notlar={"Tutarlı mı": "Envanter ile VERBİS bildirimi arasındaki çelişki hem "
                                   "27701 hem KVKK açısından bulgu üretir."})
    return k.kaydet(cikti)


def gecis(bilgi: dict, cikti: str) -> str:
    """2019 -> 2025 esleme ve bosluk analizi."""
    k27 = _kontroller()
    k = _kayit(bilgi, "2019 → 2025 Geçiş Boşluk Analizi",
               bilgi.get("kod_gec", "Yol Gösterici"))
    k.bilgi_sayfasi(
        aciklama=("ISO/IEC 27701:2019'dan 2025'e geçişte kontrollerin eşlemesi ve yapılacak işler. Kontrollerin "
                  "çoğunda yalnız numara değişir. Yeni iş A.3 tablosunda ve bağımsız yönetim sistemi maddelerindedir."),
        kullanim_notu=("Geçişin son tarihi belgelendirme kuruluşundan yazılı olarak alınır; bu tabloda tarih "
                       "verilmez."))
    satirlar = []
    for c in k27["controller"]:
        satirlar.append(["Kontrol", "A." + c["v2019"], c["v2025"], "Veri sorumlusu",
                         c["baslik"], "", "", "", "", "Yalnız numara değişimi",
                         "", "", "", "", ""])
    for c in k27["processor"]:
        satirlar.append(["Kontrol", "B." + c["v2019"], c["v2025"], "Veri işleyen",
                         c["baslik"], "", "", "", "", "Yalnız numara değişimi",
                         "", "", "", "", ""])
    for c in k27["security"]:
        satirlar.append(["Kontrol", "— (Madde 6 / 27002)", c["v2025"],
                         f"Bilgi güvenliği (27002 {c['iso27002']})", c["baslik"],
                         "", "", "", "", "Yeni tablo — 27001 varsa kanıt eşlemesi",
                         "", "", "", "", ""])
    for m, konu in [("5.2.1", "Rol belirleme → 2025 Madde 4.1"),
                    ("5.2.2", "İlgili taraflar → 4.2"),
                    ("5.2.3", "Kapsam → 4.3 (bağımsız yazılır)"),
                    ("5.2.4", "Yönetim sistemi → 4.4"),
                    ("5.3.1", "Liderlik → 5.1"),
                    ("5.3.2", "Politika → 5.2 (ayrı politika gerekir)"),
                    ("5.3.3", "Roller → 5.3"),
                    ("5.4.1", "Risk ve fırsatlar → 6.1"),
                    ("5.4.2", "Hedefler → 6.2"),
                    ("5.5.x", "Destek → 7.1–7.5"),
                    ("5.6.x", "İşletim → 8"),
                    ("5.7.x", "Performans → 9.1–9.3"),
                    ("5.8.x", "İyileştirme → 10")]:
        satirlar.append(["Yönetim sistemi", m, konu.split("→")[1].strip(), "—", konu,
                         "", "", "", "", "Yeni — bağımsız madde kurulacak",
                         "", "", "", "", ""])
    k.sayfa("Geçiş Boşluk Analizi",
            ["Kategori", "2019 Referansı", "2025 Referansı", "Grup", "Konu",
             "Mevcut Doküman", "Mevcut Kanıt", "Durum", "Boşluk Açıklaması",
             "Yapılacak İş", "Efor (gün)", "Sorumlu", "Termin", "Tamamlanma", "Durum2"],
            satirlar,
            genislikler=[16, 20, 15, 30, 50, 30, 34, 16, 40, 34, 12, 16, 12, 14, 12],
            listeler={"Durum": ["Karşılanıyor", "Kısmen", "Yok", "Rol gereği uygulanmaz"],
                      "Yapılacak İş": ["Yalnız numara değişimi", "Revizyon",
                                        "Yeni üretim", "Yeni — bağımsız madde kurulacak",
                                        "Yeni tablo — 27001 varsa kanıt eşlemesi",
                                        "Aksiyon gerekmiyor"],
                      "Durum2": ["Açık", "Devam", "Tamamlandı"]},
            durum_sutunu="Durum2", bos_satir=15,
            notlar={"Yapılacak İş": "27001 belgesi olan kuruluşta tipik dağılım: "
                                     "~%60 yalnız numara, ~%25 revizyon, ~%15 yeni üretim.",
                    "2019 Referansı": "'—' işaretli satırlar 2025 sürümünde eklenen gerekliliklerdir."})
    k.ozet_sayfasi("Özet", "Geçiş Boşluk Analizi", "Yapılacak İş",
                   ["Yalnız numara değişimi", "Revizyon", "Yeni üretim",
                    "Yeni — bağımsız madde kurulacak",
                    "Yeni tablo — 27001 varsa kanıt eşlemesi"])
    return k.kaydet(cikti)


URETICILER = {
    "envanter": (envanter, "YS-KV-LS-01 Kişisel Veri İşleme Envanteri.xlsx"),
    "soa": (soa, "YS-KV-LS-11 Uygulanabilirlik Bildirgesi.xlsx"),
    "risk": (risk, "YS-KV-FR-05 Kişisel Veri Risk Envanteri.xlsx"),
    "dpia": (dpia, "YS-KV-FR-03 Gizlilik Etki Değerlendirmesi (DPIA).xlsx"),
    "basvuru": (basvuru, "YS-KV-LS-06 İlgili Kişi Başvuru Kayıt Defteri.xlsx"),
    "saklama": (saklama, "YS-KV-LS-02 Saklama ve İmha Tablosu.xlsx"),
    "aktarim": (aktarim, "YS-KV-LS-04 Yurt Dışı Aktarım Envanteri.xlsx"),
    "ihlal": (ihlal, "YS-KV-LS-10 Veri İhlali Kayıt Defteri.xlsx"),
    "riza": (riza, "YS-KV-LS-05 Açık Rıza Kayıt Defteri.xlsx"),
    "ifsa": (ifsa, "YS-KV-LS-07 İfşa ve Paylaşım Kayıt Defteri.xlsx"),
    "altyuklenici": (altyuklenici, "YS-KV-LS-09 Tedarikçi ve Alt Yüklenici Envanteri.xlsx"),
    "hedef": (kpi_takip.uretec, f"{kpi_takip.KOD} {kpi_takip.AD}.xlsx"),
    "dof": (dof, "YS-FR-04 DÖF Takip Formu.xlsx"),
    "yetkinlik": (yetkinlik, "YS-FR-01 Yetkinlik ve Eğitim Matrisi.xlsx"),
    "dokuman": (dokuman_listesi, "YS-FR-05 Doküman Ana Listesi.xlsx"),
    "zincir": (zincir, "Envanter Zincir Kontrolu.xlsx"),
    "kvkk": (kvkk, "YS-KV-LS-03 KVKK Uyum Matrisi.xlsx"),
    "gecis": (gecis, "Gecis Bosluk Analizi.xlsx"),
}

VARSAYILAN = ("envanter,soa,risk,dpia,basvuru,saklama,aktarim,ihlal,riza,ifsa,"
              "altyuklenici,hedef,dof,yetkinlik,dokuman,zincir,kvkk")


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


def _profil_27701_surum(profil: dict) -> str | None:
    standartlar = profil.get("standartlar")
    if isinstance(standartlar, list):
        for st in standartlar:
            if isinstance(st, dict) and "27701" in str(st.get("kod", "")):
                surum = str(st.get("surum", "")).strip()
                if surum in ("2019", "2025"):
                    return surum
    return None


def main() -> None:
    _utf8_konsol()
    ap = _ArgParser(description="KVYS Excel kayitlarini uretir.")
    ap.add_argument("--kurulus", default="")
    ap.add_argument("--profil", default=None, help="proje_profili.json dosya yolu")
    ap.add_argument("--cikti", required=True)
    ap.add_argument("--surum", choices=["2019", "2025"], default=None,
                    help="27701 surumu. SoA numaralandirmasini ve kontrol setini belirler.")
    ap.add_argument("--rol", choices=["sorumlu", "isleyen", "her-ikisi"],
                    default="her-ikisi", help="Kurulusun rolu.")
    ap.add_argument("--tarih", default="")
    ap.add_argument("--revizyon", default="00")
    ap.add_argument("--hazirlayan", default="")
    ap.add_argument("--onaylayan", default="")
    ap.add_argument("--hangi", default=VARSAYILAN,
                    help="Uretilecek kayitlar. Gecis analizi icin 'gecis' ekleyin.")
    ap.add_argument("--sade", action="store_true", help="Sadelestirilmis set modu")
    a = ap.parse_args()

    try:
        kurulus, sade, profil = hafiza.uretec_kimligi(a.kurulus, a.profil, a.sade)
    except ValueError as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        raise SystemExit(1)

    surum = a.surum or (_profil_27701_surum(profil) if profil is not None else None) or "2025"
    bilgi = dict(kurulus=kurulus, tarih=a.tarih, revizyon=a.revizyon,
                 hazirlayan=a.hazirlayan, onaylayan=a.onaylayan,
                 surum=surum, rol=a.rol, sade=sade)
    try:
        bilgi.update(hafiza.uretec_ek_bilgi(profil, a.profil))
    except ValueError as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        raise SystemExit(1)
    os.makedirs(a.cikti, exist_ok=True)
    print(f"Sürüm: {surum} | Rol: {a.rol}")
    for ad in [x.strip() for x in a.hangi.split(",") if x.strip()]:
        if ad not in URETICILER:
            print(f"  ! bilinmeyen: {ad}")
            continue
        fn, dosya = URETICILER[ad]
        guvenli_uret(fn, bilgi, os.path.join(a.cikti, dosya_adi(dosya, bilgi.get("dil", "tr"))))


if __name__ == "__main__":
    main()
