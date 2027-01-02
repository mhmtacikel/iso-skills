#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Etki 5 esigi uyumu (K1, K3, kural 30) ve ihlalde ilgili kisi bildirimi (K3) testleri."""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from openpyxl import Workbook

import belge_dogrula
import hafiza
import kapi
import kayit_bagi as kb
import ys_risk
from conftest import KOK, ORTAK_SCRIPTS

TABLOLAR = "\n\n".join(f"{{{{tablo:{a}}}}}" for a in ys_risk.RISK_TABLOLARI)
ORNEK_ESIK = {"olay": "Müşteri verisinin yetkisiz kişilere geçmesi", "anahtar": ["müşteri", "yetkisiz"]}


# ------------------------------------------------------------------ yardimcilar
def _temel_profil(**ek) -> dict:
    return {
        "sema_surum": "1",
        "firma": {
            "unvan": "KuzeyBulut Yazılım Teknolojileri A.Ş.",
            "kisa_ad": "KuzeyBulut",
            "nace": "62.01",
            "tehlike_sinifi": "Az Tehlikeli",
            "calisan_sayisi": 16,
            "lokasyonlar": ["İstanbul Ataşehir Merkez Ofis"],
            "regule": False,
            "regule_aciklama": "",
        },
        "olcek": None,
        "standartlar": [{"kod": "iso-27001", "surum": "2022", "durum": "planlandi"}],
        "kapsam": {"metin": "KuzeyBulut bulut yazılım hizmetleri.", "onay_tarihi": "2026-12-05"},
        "kurumsal_kimlik": {"logo": None, "logo_yok_onayi": True, "sablon": None, "sablon_modu": "karma"},
        "roller": [{"unvan": "Genel Müdür", "sorumluluk": "Yönetim"}],
        "sistemler": [{"ad": "AWS Frankfurt", "tur": "bulut"}],
        "dokumanlar": [{"kod": "YS-PR-01", "ad": "Risk Yönetimi Prosedürü", "tur": "PR", "rev": "00", "durum": "planlandi"}],
        "onaylar": {"plan": "2026-12-05"},
        "osint": {"durum": "tamam", "rapor": None},
        **ek,
    }


def _yontem_yaz(klasor: Path, kod: str, ek: str = TABLOLAR) -> None:
    fikstur = KOK / "tests" / "fikstur" / "kaynak" / "YS-BG-PR-03"
    s = json.loads(fikstur.with_suffix(".json").read_text(encoding="utf-8-sig"))
    s["kimlik"]["kod"] = kod
    s["kimlik"]["ad"] = f"Belge {kod}"
    govde = fikstur.with_suffix(".md").read_text(encoding="utf-8-sig")
    klasor.mkdir(exist_ok=True)
    (klasor / f"{kod}.json").write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")
    bas, son = govde.split("## Kayıtlar")
    (klasor / f"{kod}.md").write_text(f"{bas}{ek}\n\n## Kayıtlar{son}", encoding="utf-8")


def _risk_kitap(yol: Path, satirlar: list[list], sayfa: str = "Risk Envanteri",
                basliklar: list[str] | None = None) -> Path:
    wb = Workbook()
    ws = wb.active
    ws.title = "Bilgi"
    ws = wb.create_sheet(sayfa)
    ws["A1"] = sayfa
    bas = basliklar or ["Risk No", "Kaynak No", "Risk Senaryosu", "Kuruluşa Etki"]
    for i, b in enumerate(bas, start=1):
        ws.cell(4, i, b)
    for r, satir in enumerate(satirlar, start=5):
        for i, d in enumerate(satir, start=1):
            ws.cell(r, i, d)
    yol.parent.mkdir(parents=True, exist_ok=True)
    wb.save(yol)
    return yol


def _belge_tr(tur: str, kod: str, metin: str) -> tuple[dict, str]:
    sozlesme: dict = {
        "kimlik": {
            "kurulus": "KuzeyBulut Yazılım Teknolojileri A.Ş.",
            "kod": kod,
            "ad": "Olay ve İhlal Belgesi",
            "sistem": "BGYS",
            "standart": "ISO/IEC 27001:2022",
            "revizyon": "00",
            "tarih": "2026-12-05",
            "durum": "Yürürlükte",
            "hazirlayan": "Bilgi Güvenliği Yöneticisi",
            "kontrol_eden": "Teknoloji Direktörü",
            "onaylayan": "Genel Müdür",
        }
    }
    if tur in ("PR", "PN"):
        sozlesme["roller"] = [{"rol": "Genel Müdür", "sorumluluk": "Yasal bildirim kararını onaylar."}]
        sozlesme["olcutler"] = [{"ad": "İlk müdahale süresi", "deger": "<= 30", "birim": "dakika", "siklik": "Aylık"}]
    if tur == "PR":
        sozlesme["kayitlar"] = [{
            "kod": "YS-BG-FR-11", "ad": "Olay Bildirim Formu",
            "saklama_suresi": "5 yıl", "sorumlu_rol": "Bilgi Güvenliği Yöneticisi",
        }]
    if tur == "PR":
        govde = (
            "## Amaç\n\nKuzeyBulut olay ve ihlal adımlarını tanımlar.\n\n"
            "## Kapsam\n\nİstanbul Ataşehir ofisi ve AWS Frankfurt sistemlerini kapsar.\n\n"
            "## Tanımlar\n\n- BGYS: Bilgi Güvenliği Yönetim Sistemi.\n\n"
            "## Roller ve Sorumluluklar\n\n{{tablo:roller}}\n\n"
            f"## Uygulama\n\n{metin}\n\n"
            "## Kayıtlar ve Saklama\n\n{{tablo:kayitlar}}\n\n"
            "## İlgili Dokümanlar\n\n- YS-BG-PL-01\n"
        )
    elif tur == "PL":
        govde = (
            "## Amaç ve Kapsam\n\nKuzeyBulut bilgi güvenliği ilkelerini belirler.\n\n"
            f"## Taahhütler\n\n{metin}\n\n"
            "## Sorumluluklar ve Gözden Geçirme\n\nGenel Müdür yılda bir kez gözden geçirir.\n"
        )
    elif tur == "PN":
        govde = (
            "## Amaç ve Kapsam\n\nKuzeyBulut ihlal müdahale planıdır.\n\n"
            "## Roller\n\nGenel Müdür onay makamıdır.\n\n"
            f"## Takvim ve Senaryolar\n\n{metin}\n\n"
            "## Kaynaklar\n\nAWS Frankfurt yedek ortamı hazırdır.\n\n"
            "## İzleme ve Güncelleme\n\nPlan 6 ayda bir denenir.\n\n"
            "## İlgili Kayıtlar\n\n- YS-BG-FR-11\n"
        )
    elif tur == "TL":
        govde = (
            "## Amaç\n\nKuzeyBulut ihlal bildirim adımlarını tanımlar.\n\n"
            "## Ön Koşullar\n\nOlay kaydı açılmış olmalıdır.\n\n"
            f"## Adımlar\n\n{metin}\n\n"
            "## Acil ve Hata Durumu\n\nErişim kesilirse Teknoloji Direktörü bilgilendirilir.\n\n"
            "## İlgili Formlar\n\n- YS-BG-FR-11\n"
        )
    else:  # EK
        govde = (
            "## Kuruluş ve Bağlamı\n\nKuzeyBulut bulut yazılım hizmeti sunar.\n\n"
            "## Kapsam ve Hariç Tutmalar\n\nİstanbul Ataşehir ofisi kapsamdadır.\n\n"
            f"## Süreçler ve Etkileşimleri\n\n{metin}\n\n"
            "## Madde–Doküman Matrisi\n\nYS-LS-03 geçerlidir.\n\n"
            "## İlgili Dokümanlar\n\n- YS-BG-PL-01\n"
        )
    return sozlesme, govde


def _belge_en(metin: str) -> tuple[dict, str]:
    sozlesme = {
        "kimlik": {
            "kurulus": "KuzeyBulut Software Inc.",
            "kod": "YS-BG-PR-09",
            "ad": "Incident Management Procedure",
            "sistem": "ISMS",
            "standart": "ISO/IEC 27001:2022",
            "revizyon": "00",
            "tarih": "2026-12-05",
            "durum": "In Force",
            "dil": "en",
            "hazirlayan": "Information Security Manager",
            "kontrol_eden": "Technology Director",
            "onaylayan": "General Manager",
        },
        "roller": [{"rol": "General Manager", "sorumluluk": "Approves legal reporting decisions."}],
        "olcutler": [{"ad": "Initial response", "deger": "<= 30", "birim": "minutes", "siklik": "Monthly"}],
        "kayitlar": [{
            "kod": "YS-BG-FR-11", "ad": "Incident Record Form",
            "saklama_suresi": "5 years", "sorumlu_rol": "Information Security Manager",
        }],
    }
    govde = (
        "## Purpose\n\nDefines incident handling for KuzeyBulut Software Inc.\n\n"
        "## Scope\n\nCovers cloud systems operated by KuzeyBulut Software Inc.\n\n"
        "## Definitions\n\n- ISMS: Information Security Management System.\n\n"
        "## Roles and Responsibilities\n\n{{tablo:roller}}\n\n"
        f"## Procedure\n\n{metin}\n\n"
        "## Records and Retention\n\n{{tablo:kayitlar}}\n\n"
        "## Related Documents\n\n- YS-BG-PL-01\n"
    )
    return sozlesme, govde


# ------------------------------------------------ 1. Profil: risk_etki5_esikleri
def test_ornek_profil_etki5_esigi_tasir_ve_gecer():
    p = hafiza.profil_oku(ORTAK_SCRIPTS / "proje_profili.ornek.json")
    assert p.get("risk_etki5_esikleri")
    assert hafiza.profil_dogrula(p) == []


def test_profil_etki5_esigi_gecerli_ve_yokken_k1_gecer(tmp_path: Path):
    assert kapi.kapi_k1(_temel_profil(), tmp_path) == []
    assert kapi.kapi_k1(_temel_profil(risk_etki5_esikleri=[]), tmp_path) == []
    assert kapi.kapi_k1(_temel_profil(risk_etki5_esikleri=[ORNEK_ESIK]), tmp_path) == []


@pytest.mark.parametrize("deger", [
    "metin",
    {"olay": "x", "anahtar": ["a"]},
    ["nesne degil"],
    [{"olay": "", "anahtar": ["müşteri"]}],
    [{"olay": "   ", "anahtar": ["müşteri"]}],
    [{"olay": "Müşteri verisi", "anahtar": []}],
    [{"olay": "Müşteri verisi", "anahtar": ["müşteri", "  "]}],
    [{"olay": "Müşteri verisi", "anahtar": "müşteri"}],
    [{"olay": 123, "anahtar": ["müşteri"]}],
])
def test_profil_gecersiz_etki5_esigi_k1_reddeder(tmp_path: Path, deger):
    hatalar = hafiza.profil_dogrula(_temel_profil(risk_etki5_esikleri=deger))
    assert any("risk_etki5_esikleri" in h for h in hatalar)
    ret = kapi.kapi_k1(_temel_profil(risk_etki5_esikleri=deger), tmp_path)
    assert any("risk_etki5_esikleri" in r for r in ret)


# -------------------------------------------- 2. kayit_bagi Kural 30
def test_kural30_senaryo_esikle_ortusup_etki_kucukse_uyari(tmp_path: Path):
    esikler = [
        ORNEK_ESIK,
        {"olay": "Müşteri kiracı izolasyonunun zedelenmesi", "anahtar": ["müşteri", "kiracı", "izolasyon"]},
    ]
    _risk_kitap(tmp_path / "YS-BG-FR-03 Risk Envanteri.xlsx", [
        ["R-BG-002", "VG-01", "zafiyetli kod canlı ortama çıkar; müşteri kiracı izolasyonu zedelenir", 4],
        ["R-BG-004", "VG-01", "müşteri yazışmaları yetkisiz kişilerin eline geçer", 4],
    ])
    sonuc = kb.bulgular(str(tmp_path), {"risk_etki5_esikleri": esikler}, {})
    uyarilar = sonuc["uyari"].get("30 Etki 5 esigi ile puan uyusmuyor", [])
    assert len(uyarilar) == 2
    assert any(
        "YS-BG-FR-03 Risk Envanteri.xlsx" in u and "Risk Envanteri" in u and "satır 5" in u
        and "R-BG-002" in u and "Müşteri kiracı izolasyonunun zedelenmesi" in u
        and "5" in u and "netleştirin" in u
        for u in uyarilar
    )
    assert any("R-BG-004" in u and "satır 6" in u and ORNEK_ESIK["olay"] in u for u in uyarilar)


def test_kural30_turkce_buyuk_harf_ve_metin_puan(tmp_path: Path):
    esikler = [{"olay": "Müşteri verisinin ifşası", "anahtar": ["MÜŞTERİ", "İFŞA"]}]
    _risk_kitap(tmp_path / "YS-BG-FR-03 Risk Envanteri.xlsx", [
        ["R-BG-005", "VG-01", "KuzeyBulut müşteri verisinin yetkisiz ifşası gerçekleşir", "3"],
    ])
    uyarilar = kb.bulgular(str(tmp_path), {"risk_etki5_esikleri": esikler}, {})["uyari"].get(
        "30 Etki 5 esigi ile puan uyusmuyor", []
    )
    assert len(uyarilar) == 1 and "R-BG-005" in uyarilar[0]


def test_kural30_sinir_durumlari_uyari_vermez(tmp_path: Path):
    esikler = [
        ORNEK_ESIK,
        {"olay": "Etki kelimesi testi", "anahtar": ["etki"]},
    ]
    _risk_kitap(tmp_path / "YS-BG-FR-03 Risk Envanteri.xlsx", [
        ["R-BG-001", "VG-01", "müşteri yazışmaları yetkisiz kişilerin eline geçer", 5],
        ["R-BG-002", "VG-01", "müşteri yazışmaları yetkisiz kişilerin eline geçer", ""],
        ["R-BG-003", "VG-01", "müşteri destek bileti 48 saatte kapanır", 3],
        ["R-BG-004", "VG-01", "yetkisiz giriş denemesi günlüğe düşer", 2],
    ])
    _risk_kitap(tmp_path / "YS-BG-FR-03 EN Risk Register.xlsx", [
        ["R-BG-009", "VG-01", "müşteri yazışmaları yetkisiz kişilerin eline geçer", 4],
    ], sayfa="Risk Register", basliklar=["Risk No", "Source No", "Risk Scenario", "Impact on Organization"])
    sonuc = kb.bulgular(str(tmp_path), {"risk_etki5_esikleri": esikler}, {})
    assert "30 Etki 5 esigi ile puan uyusmuyor" not in sonuc["uyari"]
    assert "30 Etki 5 esigi ile puan uyusmuyor" not in kb.bulgular(str(tmp_path), {}, {})["uyari"]


# ------------------------------------ 3. belge_dogrula: risk_yontemi_denetimi
@pytest.mark.parametrize("cumle", [
    "**Etki 5** şu somut eşiklerden birinin gerçekleşmesidir: bir veya daha fazla kurumsal müşterinin "
    "verisinin yetkisiz ifşası, kaynak kodunun tamamının dışarı sızması, canlı hizmetin 24 saatten uzun "
    "kesintiye uğraması.",
    "Etki 5'in firmadaki karşılığı: canlı hizmetin 24 saatten uzun kesintiye uğramasıdır.",
])
def test_yontem_belgesinde_esik_var_profilde_yoksa_uyari(tmp_path: Path, cumle: str):
    _yontem_yaz(tmp_path, "YS-PR-01", f"{TABLOLAR}\n\n{cumle}")
    hatalar, uyarilar = belge_dogrula.risk_yontemi_denetimi(str(tmp_path), _temel_profil())
    assert hatalar == []
    assert len(uyarilar) == 1
    assert "YS-PR-01" in uyarilar[0] and "risk_etki5_esikleri" in uyarilar[0] and "profile" in uyarilar[0]


@pytest.mark.parametrize("cumle", [
    "Etki 5, en düşük olasılıkta bile en az Orta sayılır.",
    "Etki 5 hiçbir olasılıkta Düşük olamaz.",
    "Artık etkisi 5 olan risk, seviyesi Düşük veya Orta çıksa da üst yönetim onayı ister.",
])
def test_yontem_belgesi_etki5_kurali_esik_degil_uyari_yok(tmp_path: Path, cumle: str):
    _yontem_yaz(tmp_path, "YS-PR-01", f"{TABLOLAR}\n\n{cumle}")
    assert belge_dogrula.risk_yontemi_denetimi(str(tmp_path), _temel_profil()) == ([], [])


def test_profilde_esik_varsa_olay_belgede_aynen_gecmeli(tmp_path: Path):
    profil = _temel_profil(risk_etki5_esikleri=[ORNEK_ESIK])
    _yontem_yaz(tmp_path, "YS-PR-01", f"{TABLOLAR}\n\nEtki 5 eşiği: müşteri kayıtlarının sızması.")
    hatalar, uyarilar = belge_dogrula.risk_yontemi_denetimi(str(tmp_path), profil)
    assert uyarilar == []
    assert len(hatalar) == 1 and "YS-PR-01" in hatalar[0] and ORNEK_ESIK["olay"] in hatalar[0]
    assert kapi.kapi_k3(tmp_path, profil)

    _yontem_yaz(tmp_path, "YS-PR-01", f"{TABLOLAR}\n\nEtki 5 şu eşiklerden biridir: {ORNEK_ESIK['olay']}.")
    assert belge_dogrula.risk_yontemi_denetimi(str(tmp_path), profil) == ([], [])
    assert kapi.kapi_k3(tmp_path, profil) == []


def test_cok_standartta_olay_yontem_belgesinde_aranir(tmp_path: Path):
    profil = _temel_profil(
        standartlar=[{"kod": "iso-27001", "surum": "2022"}, {"kod": "iso-9001", "surum": "2015"}],
        dokumanlar=[{"kod": "YS-PR-01"}, {"kod": "YS-BG-PR-23"}],
        risk_etki5_esikleri=[ORNEK_ESIK],
    )
    _yontem_yaz(tmp_path, "YS-PR-01", "{{tablo:risk_olasilik}}\n\n{{tablo:risk_seviye}}\n\n{{tablo:risk_kabul}}")
    _yontem_yaz(tmp_path, "YS-BG-PR-23", f"{TABLOLAR}\n\nEtki 5 eşiği: {ORNEK_ESIK['olay']}.")
    assert belge_dogrula.risk_yontemi_denetimi(str(tmp_path), profil) == ([], [])

    _yontem_yaz(tmp_path, "YS-BG-PR-23", TABLOLAR)
    hatalar, _ = belge_dogrula.risk_yontemi_denetimi(str(tmp_path), profil)
    assert len(hatalar) == 1 and hatalar[0].startswith("YS-BG-PR-23:")


# ---------------------------- 4. belge_dogrula: ihlalde ilgili kisi bildirimi
ORNEK_EKSIK_IHLAL = (
    "Kişisel veri ihlali doğrulandığında Genel Müdür onayıyla en geç 72 saat içinde "
    "Kişisel Verileri Koruma Kurumu'na, USOM'a ve kurumsal müşterisine yazılı bildirim yapılır."
)


@pytest.mark.parametrize("tur, kod", [
    ("PR", "YS-BG-PR-09"),
    ("PL", "YS-BG-PL-07"),
    ("PN", "YS-BG-PN-02"),
    ("TL", "YS-BG-TL-03"),
])
def test_ihlal_ilgili_kisi_eksikse_dort_turde_hata(tur: str, kod: str):
    hatalar = belge_dogrula.dogrula_belge(*_belge_tr(tur, kod, ORNEK_EKSIK_IHLAL))
    assert any("ilgili" in h and "KVKK m.12/5" in h for h in hatalar), hatalar


def test_ihlal_yetmis_iki_saat_ve_basvuru_cumlesi_kurtarmaz():
    metin = (
        "Kişisel veri ihlali doğrulandığında yetmiş iki saat içinde KVKK'ya yazılı bildirim yapılır. "
        "İlgili kişi başvurusu en geç 30 gün içinde incelenir ve başvuru sahibine yazılı bildirim yapılır."
    )
    hatalar = belge_dogrula.dogrula_belge(*_belge_tr("PR", "YS-BG-PR-09", metin))
    assert any("KVKK m.12/5" in h for h in hatalar), hatalar


@pytest.mark.parametrize("metin", [
    "Kişisel veri ihlali doğrulandığında en geç 72 saat içinde Kuruma bildirilir. Etkilenen ilgili kişilere bildirilir.",
    "Kişisel veri ihlali tespit edilince 72 saat içinde Kişisel Verileri Koruma Kurumu'na bildirilir. "
    "Etkilenen kişilere doğrudan e-posta veya web sitesi üzerinden bildirim yapılır.",
    "Kişisel veri ihlali en geç 72 saat içinde Kurula ve ilgili kişilere bildirilir.",
])
def test_ihlal_ilgili_kisi_bildirimi_varsa_gecer(metin: str):
    assert belge_dogrula.dogrula_belge(*_belge_tr("PR", "YS-BG-PR-09", metin)) == []


def test_ihlal_kurali_ek_turunde_ve_ihlalsiz_belgede_calismaz():
    assert belge_dogrula.dogrula_belge(*_belge_tr("EK", "YS-EK-01", ORNEK_EKSIK_IHLAL)) == []
    ihlalsiz = "Kurum denetiminden sonra 72 saat içinde destek raporu paylaşılır."
    assert belge_dogrula.dogrula_belge(*_belge_tr("PR", "YS-BG-PR-09", ihlalsiz)) == []


@pytest.mark.parametrize("metin", [
    "KuzeyBulut yalnız veri işleyen rolündedir; kişisel veri ihlali tespit edildiğinde Kurul'a doğrudan "
    "bildirim yapmaz, veri sorumlusunun 72 saatlik Kurul bildirim süresine uyabilmesi için ihlali "
    "gecikmeksizin veri sorumlusuna bildirir.",
    "Veri işleyen olarak KuzeyBulut, kişisel veri ihlalini 24 saat içinde müşteri veri sorumlusuna bildirir; "
    "72 saatlik Kurum bildirimi veri sorumlusunun sorumluluğundadır.",
])
def test_ihlal_yalniz_veri_isleyen_belgesinde_calismaz(metin: str):
    assert belge_dogrula.dogrula_belge(*_belge_tr("PR", "YS-BG-PR-09", metin)) == []


def test_ihlal_ingilizce_belgede_hata_ve_kabul():
    eksik = (
        "When a personal data breach is confirmed, KuzeyBulut Software Inc. notifies the "
        "Personal Data Protection Authority within 72 hours. "
        "Data subject requests are answered within 30 days and the requester is notified in writing."
    )
    hatalar = belge_dogrula.dogrula_belge(*_belge_en(eksik), dil="en")
    assert any("KVKK m.12/5" in h for h in hatalar), hatalar

    tam_a = (
        "When a personal data breach is confirmed, the Board is notified within 72 hours "
        "and affected individuals are informed without undue delay."
    )
    tam_b = (
        "After confirming a personal data breach, KuzeyBulut Software Inc. reports to KVKK within 72 hours "
        "and notifies data subjects directly or via the corporate website."
    )
    isleyen = (
        "As a data processor, KuzeyBulut Software Inc. does not notify the Authority directly; "
        "it informs the data controller within 24 hours so the controller can meet the 72 hours Board deadline."
    )
    for metin in (tam_a, tam_b, isleyen):
        assert belge_dogrula.dogrula_belge(*_belge_en(metin), dil="en") == []


def test_ihlal_sure_ve_makam_ayri_cumlelerde():
    metin = ("Kişisel veri ihlalinin doğrulanmasından sonra en geç 72 saat içinde bildirim yapılır. "
             "Bildirim Kişisel Verileri Koruma Kurumu'na yapılır.")
    assert any("m.12/5" in h for h in belge_dogrula.dogrula_belge(*_belge_tr("PR", "YS-BG-PR-09", metin)))


def test_ihlal_kisisel_veri_gecmeyen_belgede_calismaz():
    metin = "Güvenlik ihlali doğrulandığında 72 saat içinde Kurum'a bildirim yapılır."
    assert belge_dogrula._ihlal_ilgili_kisi_hatasi("YS-BG-PR-09", {}, metin, "tr") == []
