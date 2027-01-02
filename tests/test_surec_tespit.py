#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Birim ve surec tespiti testleri (kurgusal firma)."""
from __future__ import annotations

import copy
import json

import pytest

import hafiza
import madde_matrisi
import surec
import surec_tespit as st
from conftest import KOK

BIRIMLER = [
    {"birim": "Genel Müdürlük", "bagli": "", "yonetici_rol": "Genel Müdür", "kisi": 2},
    {"birim": "Satış", "bagli": "Genel Müdürlük", "yonetici_rol": "Satış Müdürü", "kisi": 4},
    {"birim": "Üretim", "bagli": "Genel Müdürlük", "yonetici_rol": "Üretim Müdürü", "kisi": 12},
]


def _kutuphane(std: str = "iso-9001") -> dict:
    yol = KOK / "skills" / f"{std}-dokuman-seti" / "assets" / "surec_kutuphanesi.json"
    return json.loads(yol.read_text(encoding="utf-8"))


def _birimler(**isler) -> list[dict]:
    """BIRIMLER kopyasi; isler: {birim adi: [is]}."""
    birimler = copy.deepcopy(BIRIMLER)
    for b in birimler:
        if b["birim"] in isler:
            b["isler"] = isler[b["birim"]]
    return birimler


# ---------------------------------------------------------------- birimler

def test_gecerli_birim_listesi_hatasiz():
    assert st.birim_hatalari(BIRIMLER) == []


def test_tek_birimli_firma_kabul_edilir():
    assert st.birim_hatalari([{"birim": "Merkez Ofis", "bagli": "", "yonetici_rol": "Firma Sahibi"}]) == []


def test_bir_unvan_iki_birimi_yonetebilir():
    birimler = _birimler()
    birimler[2]["yonetici_rol"] = "Satış Müdürü"
    assert st.birim_hatalari(birimler) == []


def test_birden_cok_kok_kabul_edilir():
    birimler = _birimler()
    birimler[1]["bagli"] = ""
    assert st.birim_hatalari(birimler) == []


def test_bos_birim_listesi_reddedilir():
    assert st.birim_hatalari([])


def test_dongulu_baglilik_reddedilir():
    birimler = _birimler()
    birimler[0]["bagli"] = "Satış"
    assert any("döngü" in h for h in st.birim_hatalari(birimler))


def test_olmayan_ust_birim_reddedilir():
    birimler = _birimler()
    birimler[1]["bagli"] = "Ticaret"
    assert any("Ticaret" in h for h in st.birim_hatalari(birimler))


@pytest.mark.parametrize("ad", ["Satış", "SATIŞ", "  satış ", ""])
def test_bos_veya_yinelenen_birim_adi_reddedilir(ad):
    assert st.birim_hatalari(BIRIMLER + [{"birim": ad, "bagli": "Genel Müdürlük"}])


@pytest.mark.parametrize("alan,deger", [("birim", "Ali Yılmaz"), ("yonetici_rol", "Ayşe Demir")])
def test_kisi_adi_reddedilir(alan, deger):
    birimler = _birimler()
    birimler[1][alan] = deger
    assert any("kişi adı" in h for h in st.birim_hatalari(birimler))


@pytest.mark.parametrize("kisi", [-1, "16 kişi", "16", True, 2.5])
def test_gecersiz_kisi_sayisi_reddedilir(kisi):
    birimler = _birimler()
    birimler[1]["kisi"] = kisi
    assert any("kisi" in h for h in st.birim_hatalari(birimler))


def test_kisi_sayisi_bos_olabilir():
    birimler = _birimler()
    birimler[1]["kisi"] = None
    del birimler[2]["kisi"]
    assert st.birim_hatalari(birimler) == []


def test_organizasyon_profil_bicimine_cevrilir():
    surecler = [{"no": "SR-01", "ad": "Satış", "birim": "Satış", "karar": "var"},
                {"no": "SR-02", "ad": "Tasarım", "birim": "Üretim", "karar": "aday"},
                {"no": "SR-03", "ad": "Bakım", "birim": "Üretim", "karar": "yok"},
                {"no": "SR-04", "ad": "Üretim", "birim": "üretim", "karar": "var"}]
    org = st.organizasyon_kur(BIRIMLER, surecler)
    assert org == [
        {"birim": "Genel Müdürlük"},
        {"birim": "Satış", "bagli": "Genel Müdürlük", "surecler": ["SR-01"]},
        {"birim": "Üretim", "bagli": "Genel Müdürlük", "surecler": ["SR-04"]},
    ]
    assert hafiza._organizasyon_hatalari({"organizasyon": org, "surecler": surecler}) == []


# ---------------------------------------------------------------- surec adaylari

def _bul(adaylar: list[dict], ad: str) -> dict:
    return next(a for a in adaylar if a["ad"] == ad)


def test_ayni_surec_birlestirilir_ve_kaynagi_gosterilir():
    akis = [{"sira": 1, "is": "Teklif Hazırlama", "birim": "Satış", "rol": "Satış Uzmanı"}]
    adaylar = st.surec_adaylari(akis, _birimler(Satış=["teklif hazırlama"]), {})
    assert len(adaylar) == 1
    a = adaylar[0]
    assert (a["no"], a["ad"], a["birim"], a["karar"]) == ("SR-01", "Teklif Hazırlama", "Satış", "var")
    assert a["kaynak"] == ["akis", "birim"] and a["tur"] == "Ana süreç" and a["cevaplar"] == {}
    assert a["sahip_rol"] == ""     # adimi yapan unvan surec sahibi sayilmaz
    assert "ek_birimler" not in a


def test_noktalama_ve_turkce_harf_farki_ayni_surec():
    akis = [{"sira": 1, "is": "SATIŞ  VE SÖZLEŞME.", "birim": "Satış"}]
    adaylar = st.surec_adaylari(akis, BIRIMLER, {"iso-9001": _kutuphane()})
    a = _bul(adaylar, "SATIŞ  VE SÖZLEŞME.")
    assert a["kaynak"] == ["akis", "kutuphane"] and a["karar"] == "var"
    assert a["kutuphane"] == {"iso-9001": "Satış ve Sözleşme"}
    assert not [x for x in adaylar if x["ad"] == "Satış ve Sözleşme"]


def test_kutuphaneden_gelen_surec_aday_kalir_ve_kosulu_yazilir():
    adaylar = st.surec_adaylari([], BIRIMLER, {"iso-9001": _kutuphane()})
    tasarim = _bul(adaylar, "Tasarım ve Geliştirme")
    assert tasarim["karar"] == "aday" and tasarim["kaynak"] == ["kutuphane"]
    assert tasarim["ne_zaman"] == "Ürün veya hizmet özelliklerini kuruluş belirliyorsa"
    assert tasarim["tur"] == "Ana süreç" and tasarim["birim"] == ""
    assert _bul(adaylar, "Satış ve Sözleşme")["ne_zaman"] == ""
    assert [a["no"] for a in adaylar] == [f"SR-{i:02d}" for i in range(1, len(adaylar) + 1)]


def test_benzer_ad_birlestirilmez_bildirilir():
    akis = [{"sira": 1, "is": "Satış", "birim": "Satış"}]
    adaylar = st.surec_adaylari(akis, BIRIMLER, {"iso-9001": _kutuphane()})
    assert "Satış ve Sözleşme" in _bul(adaylar, "Satış")["benzer"]
    assert "Satış" in _bul(adaylar, "Satış ve Sözleşme")["benzer"]
    assert _bul(adaylar, "Bakım ve Altyapı")["benzer"] == []


def test_yalniz_baglac_veya_yonetim_sozcugu_benzerlik_saymaz():
    akis = [{"is": "Depo ve Sevkiyat Yönetimi"}, {"is": "Bordro ve İzin Yönetimi"}]
    adaylar = st.surec_adaylari(akis, BIRIMLER, {})
    assert [a["benzer"] for a in adaylar] == [[], []]


def test_birim_isi_destek_sureci_taslagi_olur():
    adaylar = st.surec_adaylari([], _birimler(Satış=["Fuar Katılımı"]), {})
    assert (adaylar[0]["tur"], adaylar[0]["kaynak"], adaylar[0]["karar"]) == ("Destek süreci", ["birim"], "var")


def test_ayni_isi_iki_birim_yaziyorsa_ikinci_birim_saklanir():
    adaylar = st.surec_adaylari([], _birimler(Satış=["Sevkiyat"], Üretim=["Sevkiyat"]), {})
    assert len(adaylar) == 1
    assert adaylar[0]["birim"] == "Satış" and adaylar[0]["ek_birimler"] == ["Üretim"]


def test_dokuz_kutuphane_birlikte_sigar_ve_onerilen_gostergeler_tamdir():
    kutuphaneler = {std: _kutuphane(std) for std in madde_matrisi.madde_verisi()}
    adaylar = st.surec_adaylari([], BIRIMLER, kutuphaneler)
    assert len(adaylar) <= 99
    for a in adaylar:
        _, eksik = st.kart_taslagi(dict(a, sahip_rol="Genel Müdür"), st.kutuphane_girdileri(a, kutuphaneler))
        assert {x for x in eksik if x.startswith("kpi")} == {"kpi.kaynak"}, (a["ad"], eksik)
    maddeler = {std: madde_matrisi.maddeler_yukle(std) for std in kutuphaneler}
    hepsi_var = {"birimler": BIRIMLER, "surecler": [dict(a, karar="var") for a in adaylar]}
    assert not [s for s in st.tamlik(hepsi_var, kutuphaneler, maddeler)
                if s["tur"] in ("sahipsiz_madde", "eksik_zorunlu_surec")]


# ---------------------------------------------------------------- surec sorulari

def test_surec_sorulari_kartin_alanlarini_kapsar():
    sorulan = [a for s in st.SUREC_SORULARI for a in s["alanlar"]]
    gereken = {*surec._ZORUNLU_METIN, *surec._ISTEGE_BAGLI_METIN, *surec._LISTELER, "kpi"} - {"standart"}
    assert gereken <= set(sorulan) | set(st.LISTEDEN_GELEN) | set(st.TURETILEN)
    assert len(sorulan) == len(set(sorulan)) and not set(sorulan) & set(st.LISTEDEN_GELEN)
    assert 0 < len(st.SUREC_SORULARI) <= 10
    assert len({s["no"] for s in st.SUREC_SORULARI}) == len(st.SUREC_SORULARI)


def test_surec_sorularinin_bicimi():
    for s in st.SUREC_SORULARI:
        assert s["soru"].endswith((".", "?")) and s["neden"] and s["ornek"] and s["tur"] in ("metin", "tablo"), s["no"]
        tablolar = set(s["alanlar"]) & {*surec._LISTELER, "kpi", "girdiler", "ciktilar"}
        assert set(s["sutunlar"]) == tablolar and (s["tur"] == "tablo") == bool(tablolar), s["no"]


def test_gosterge_tablosunda_firmanin_bilemeyecegi_sutun_sorulmaz():
    (soru,) = [s for s in st.SUREC_SORULARI if "kpi" in s["alanlar"]]
    assert soru["sutunlar"]["kpi"] == ["ad", "formul", "birim", "yon", "hedef", "baslangic", "siklik", "kaynak"]
    assert set(surec._KPI_METIN) - set(soru["sutunlar"]["kpi"]) == {"sorumlu"}     # surec sahibinden gelir


# ---------------------------------------------------------------- kart taslagi

def _c(deger, durum="cevap"):
    return {"durum": durum, "deger": deger, "kaynak": "form", "tarih": "2027-01-01"}


def _tam_kayit() -> dict:
    return {
        "no": "SR-01", "ad": "Satış ve Sözleşme", "tur": "Ana süreç", "birim": "Satış", "sahip_rol": "",
        "kaynak": ["akis"], "karar": "var", "kutuphane": {"iso-9001": "Satış ve Sözleşme"},
        "standart": [{"std": "iso-9001", "maddeler": ["8.2.3"], "nasil": "Teklif onaylanmadan sipariş açılmaz."}],
        "cevaplar": {
            "sahip_rol": _c("Satış Müdürü"),
            "amac": _c("Müşterinin istediğini teslim edilebilir siparişe çevirmek."),
            "baslangic": _c("Müşteri teklif ister"),
            "bitis": _c("Sipariş onaylanır"),
            "lokasyon": _c("Gebze fabrika"),
            "girdiler": _c([{"ne": "Teklif talebi", "kimden": "Müşteri"}, {"ne": "Fiyat listesi", "kimden": "SR-03"}]),
            "ciktilar": _c([{"ne": "Onaylı sipariş", "kime": "Üretim Planlama"},
                            {"ne": "Sipariş teyidi", "kime": "Müşteri"}]),
            "kaynak": _c("ERP programı"),
            "dis_kaynak": _c("", "yok"),
            "yetkinlik": _c("Ürün eğitimi"),
            "adimlar": _c([{"ad": "Al", "kim": "Satış Uzmanı", "is": "Talebi ERP'ye girer."},
                           {"ad": "Teklif ver", "kim": "Satış Uzmanı", "is": "Fiyat ve süre yazar."},
                           {"ad": "Onayla", "kim": "Satış Müdürü", "is": "Kapasiteyi kontrol edip onaylar."}]),
            "riskler": _c([{"tur": "", "ne": "Yetişmeyecek tarih verildi", "kontrol": "Kapasite kontrolü",
                            "olcut": "Geciken sipariş: 0"}]),
            "kpi": _c([{"ad": "Siparişe dönen teklif", "formul": "Kabul edilen / verilen teklif × 100", "birim": "%",
                        "yon": "Yüksek iyi", "hedef": "40", "uyari": "32,5", "baslangic": "28", "siklik": "Aylık",
                        "kaynak": "ERP teklif listesi", "hedef_onay": True},
                       {"ad": "Gözden geçirilen sipariş", "tur": "Kontrol", "formul": "Kontrol edilen / sipariş × 100",
                        "birim": "%", "yon": "Yüksek iyi", "hedef": 100, "uyari": 98, "baslangic": "",
                        "siklik": "Aylık", "kaynak": "ERP sipariş kaydı"}]),
            "kanitlar": _c([{"kayit": "Teklif kaydı", "yer": "ERP", "saklama": "5 yıl"}]),
        },
    }


SURECLER = [{"no": "SR-02", "ad": "Üretim Planlama", "birim": "Üretim", "karar": "var"},
            {"no": "SR-03", "ad": "Fiyatlandırma", "birim": "Satış", "karar": "var"}]


def _girdiler(kayit: dict) -> dict:
    return st.kutuphane_girdileri(kayit, {"iso-9001": _kutuphane()})


def test_kutuphane_girdileri_standart_basina_surecin_girdisini_verir():
    assert _girdiler(_tam_kayit())["iso-9001"]["ad"] == "Satış ve Sözleşme"
    assert st.kutuphane_girdileri({"no": "SR-01"}, {"iso-9001": _kutuphane()}) == {}


def test_tam_kayittan_gecerli_kart_cikar():
    kayit = _tam_kayit()
    kart, eksik = st.kart_taslagi(kayit, _girdiler(kayit), SURECLER)
    assert surec.surec_dogrula(kart) == [] and eksik == []
    assert (kart["no"], kart["kart"], kart["ad"], kart["birim"]) == ("SR-01", "YS-SK-01", "Satış ve Sözleşme", "Satış")
    assert kart["sahip_rol"] == "Satış Müdürü" and kart["dis_kaynak"] == "Yok"
    assert kart["girdiler"] == "Teklif talebi (Müşteri), Fiyat listesi (Fiyatlandırma)"
    assert kart["ciktilar"] == "Onaylı sipariş (Üretim Planlama), Sipariş teyidi (Müşteri)"
    assert (kart["onceki"], kart["sonraki"], kart["musteri"]) == (["SR-03"], ["SR-02"], "Müşteri")
    assert kart["riskler"][0]["tur"] == "Risk"
    assert kart["standart"] == kayit["standart"]


def test_kart_kpi_degerleri_firmadan_gelir():
    kayit = _tam_kayit()
    kart, _ = st.kart_taslagi(kayit, _girdiler(kayit), SURECLER)
    ilk, ikinci = kart["kpi"]
    assert (ilk["no"], ilk["hedef"], ilk["uyari"], ilk["baslangic"]) == ("KPI-01-1", 40, 32.5, 28)
    assert ilk["tur"] == "İş sonucu" and ilk["sorumlu"] == "Satış Müdürü" and ilk["hedef_onay"] is True
    assert ilk["madde"] == ["iso-9001:9.1.1"]                       # ayni turdeki kutuphane gostergesinden
    assert ikinci["baslangic"] is None and ikinci["hedef_onay"] is False


def test_acik_musteri_cevabi_turetileni_gecer():
    kayit = _tam_kayit()
    kayit["cevaplar"]["musteri"] = _c("Otomotiv yan sanayi firmaları")
    kart, _ = st.kart_taslagi(kayit, None, SURECLER)
    assert kart["musteri"] == "Otomotiv yan sanayi firmaları"


def test_bos_kayitta_eksik_alanlar_doner_ve_uydurma_yok():
    kart, eksik = st.kart_taslagi({"no": "SR-04", "ad": "Bakım", "tur": "Destek süreci"}, None)
    assert {"sahip_rol", "amac", "baslangic", "bitis", "girdiler", "ciktilar", "adimlar", "standart", "riskler",
            "kanitlar", "kpi"} <= set(eksik)
    assert len(eksik) == len(set(eksik))
    assert kart["amac"] == "" and kart["adimlar"] == [] and kart["kpi"] == []
    assert surec.surec_dogrula(kart)


def test_kutuphaneden_kpi_onerilir_hedef_onaysiz():
    kayit = _tam_kayit()
    del kayit["cevaplar"]["kpi"]
    del kayit["standart"]
    kart, eksik = st.kart_taslagi(kayit, _girdiler(kayit), SURECLER)
    assert [k["ad"] for k in kart["kpi"]] == ["Tekliften siparişe dönüş", "Şartı gözden geçirilen sipariş"]
    assert all(k["hedef_onay"] is False and k["baslangic"] is None for k in kart["kpi"])
    assert kart["kpi"][1]["madde"] == ["iso-9001:8.2.3", "iso-9001:9.1.1"]
    assert kart["kpi"][0]["sorumlu"] == "Satış Müdürü" and kart["kpi"][0]["kaynak"] == ""
    assert "kpi.kaynak" in eksik and "standart.nasil" in eksik
    assert kart["standart"] == [{"std": "iso-9001", "maddeler": ["5.1.2", "8.2.1", "8.2.2", "8.2.3", "8.2.4"],
                                 "nasil": ""}]


def test_yalniz_sonuc_gostergesi_verilirse_kontrol_gostergesi_eklenir_hedef_ezilmez():
    kayit = _tam_kayit()
    kayit["cevaplar"]["kpi"] = _c([{"ad": "Tekliften siparişe dönüş", "hedef": 55, "kaynak": "ERP"}])
    kart, eksik = st.kart_taslagi(kayit, _girdiler(kayit), SURECLER)
    assert [k["tur"] for k in kart["kpi"]] == ["İş sonucu", "Kontrol"]
    ilk = kart["kpi"][0]
    assert (ilk["hedef"], ilk["uyari"], ilk["kaynak"], ilk["hedef_onay"]) == (55, 20, "ERP", False)
    assert ilk["formul"] == "Kabul edilen / verilen teklif × 100"
    assert "kpi.hedef" not in eksik


def test_kutuphanede_karsiligi_olmayan_kpi_alanlari_eksik_kalir():
    kayit = _tam_kayit()
    kayit["cevaplar"]["kpi"] = _c([{"ad": "Fuarda görüşme sayısı", "hedef": "yaklaşık 80", "baslangic": "az"}])
    kart, eksik = st.kart_taslagi(kayit, None, SURECLER)
    assert len(kart["kpi"]) == 1 and kart["kpi"][0]["hedef"] is None and kart["kpi"][0]["baslangic"] is None
    assert {"kpi", "kpi.tur", "kpi.formul", "kpi.birim", "kpi.yon", "kpi.hedef", "kpi.uyari", "kpi.siklik",
            "kpi.kaynak", "kpi.madde", "kpi.baslangic"} <= set(eksik)


def test_hedefin_iyi_tarafinda_kalan_kutuphane_uyarisi_alinmaz():
    kayit = _tam_kayit()
    kayit["cevaplar"]["kpi"] = _c([{"ad": "Tekliften siparişe dönüş", "hedef": 10}])
    kart, eksik = st.kart_taslagi(kayit, _girdiler(kayit), SURECLER)
    assert kart["kpi"][0]["uyari"] is None and "kpi.uyari" in eksik


def test_kutuphane_risk_ve_kaniti_cevap_yerine_gecmez():
    kayit = _tam_kayit()
    del kayit["cevaplar"]["riskler"]
    kayit["cevaplar"]["kanitlar"] = _c("", "bilmiyor")
    kart, eksik = st.kart_taslagi(kayit, _girdiler(kayit), SURECLER)
    assert kart["riskler"] == [] and kart["kanitlar"] == []
    assert {"riskler", "kanitlar"} <= set(eksik)


def test_bilmiyorum_cevap_sayilmaz():
    kayit = _tam_kayit()
    kayit["cevaplar"]["amac"] = _c("sonra bakarız", "bilmiyor")
    kart, eksik = st.kart_taslagi(kayit, _girdiler(kayit), SURECLER)
    assert kart["amac"] == "" and eksik == ["amac"]


def test_eksik_tablo_hucresi_adiyla_doner():
    kayit = _tam_kayit()
    kayit["cevaplar"]["adimlar"]["deger"][1]["kim"] = ""
    kayit["cevaplar"]["kanitlar"]["deger"][0]["saklama"] = ""
    _, eksik = st.kart_taslagi(kayit, _girdiler(kayit), SURECLER)
    assert eksik == ["adimlar.kim", "kanitlar.saklama"]


def test_kisi_adi_karta_yazilmaz():
    kayit = _tam_kayit()
    kayit["cevaplar"]["sahip_rol"] = _c("Ali Yılmaz")
    kayit["cevaplar"]["adimlar"]["deger"][0]["kim"] = "Ayşe Demir"
    kart, eksik = st.kart_taslagi(kayit, _girdiler(kayit), SURECLER)
    assert "Ali Yılmaz" not in json.dumps(kart, ensure_ascii=False)
    assert "Ayşe Demir" not in json.dumps(kart, ensure_ascii=False)
    assert {"sahip_rol", "adimlar.kim", "kpi.sorumlu"} <= set(eksik)


# ---------------------------------------------------------------- tamlik

KUTUPHANE = {"iso-9001": {"std": "iso-9001", "surecler": [
    {"ad": "Satış ve Sözleşme", "tur": "Ana süreç", "ne_zaman": "Her kuruluşta", "maddeler": ["8.2.1"], "kpi": []},
    {"ad": "Tasarım ve Geliştirme", "tur": "Ana süreç", "ne_zaman": "Tasarım yapılıyorsa", "maddeler": ["8.3.1"],
     "kpi": []},
]}}
MADDELER = {"iso-9001": [{"no": "8.2.1", "ad": "Müşteriyle iletişim"}, {"no": "8.5.1", "ad": "Üretimin kontrolü"}]}


def _temiz() -> dict:
    """Hicbir tamlik sorusu cikarmayan on bilgi."""
    return {
        "birimler": _birimler(),
        "roller": [{"unvan": "Kalite Sorumlusu"}],
        "alan_birim": {"satis": "Satış", "cevre": "Bizde yok"},
        "surecler": [
            {"no": "SR-01", "ad": "Satış ve Sözleşme", "birim": "Satış", "sahip_rol": "Satış Müdürü", "karar": "var",
             "kutuphane": {"iso-9001": "Satış ve Sözleşme"}, "benzer": [],
             "cevaplar": {"girdiler": _c([{"ne": "Teklif talebi", "kimden": "Müşteri"}]),
                          "ciktilar": _c([{"ne": "Sipariş", "kime": "Üretim"}])}},
            {"no": "SR-02", "ad": "Üretim", "birim": "Üretim", "sahip_rol": "Üretim Müdürü", "karar": "var",
             "kutuphane": {}, "benzer": [],
             "standart": [{"std": "iso-9001", "maddeler": ["8.5"], "nasil": "İş emriyle."}],
             "cevaplar": {"girdiler": _c([{"ne": "Sipariş", "kimden": "SR-01"}]),
                          "ciktilar": _c([{"ne": "Ürün", "kime": "Müşteri"}])}},
        ],
    }


def _tamlik(veri: dict, tur: str | None = None) -> list[dict]:
    satirlar = st.tamlik(veri, KUTUPHANE, MADDELER)
    assert all(set(s) == {"tur", "konu", "soru"} and s["konu"] and s["soru"].endswith((".", "?")) for s in satirlar)
    return [s for s in satirlar if tur is None or s["tur"] == tur]


def test_temiz_kayitta_tamlik_sorusu_yok():
    assert _tamlik(_temiz()) == []


def test_bos_kayit_cokmez():
    assert {s["tur"] for s in _tamlik({})} == {"sahipsiz_madde", "eksik_zorunlu_surec"}


def test_sureci_olmayan_birim_sorulur():
    veri = _temiz()
    veri["birimler"].append({"birim": "Muhasebe", "bagli": "Genel Müdürlük", "yonetici_rol": "Muhasebe Müdürü"})
    (satir,) = _tamlik(veri, "surecsiz_birim")
    assert satir["konu"] == "Muhasebe" and "Muhasebe" in satir["soru"]


def test_yok_denen_surec_surec_sayilmaz():
    veri = _temiz()
    veri["surecler"][1]["karar"] = "yok"
    assert [s["konu"] for s in _tamlik(veri, "surecsiz_birim")] == ["Üretim"]


def test_sahipsiz_surec_sorulur_firma_cevabi_sahip_sayilir():
    veri = _temiz()
    veri["surecler"][1]["sahip_rol"] = ""
    (satir,) = _tamlik(veri, "sahipsiz_surec")
    assert satir["konu"] == "Üretim" and "Üretim" in satir["soru"]
    veri["surecler"][1]["cevaplar"]["sahip_rol"] = _c("Üretim Müdürü")
    assert _tamlik(veri) == []


@pytest.mark.parametrize("sahip", ["Satış Müdürü / Üretim Müdürü", "Satış Müdürü ve Üretim Müdürü"])
def test_sahip_alaninda_iki_unvan(sahip):
    veri = _temiz()
    veri["surecler"][0]["sahip_rol"] = sahip
    satirlar = _tamlik(veri)
    assert [s["tur"] for s in satirlar] == ["cift_sahip"] and sahip in satirlar[0]["soru"]


def test_ve_iceren_tek_unvan_cift_sahip_degil():
    veri = _temiz()
    veri["birimler"][1]["yonetici_rol"] = "Satış ve Pazarlama Müdürü"
    veri["surecler"][0]["sahip_rol"] = "Satış ve Pazarlama Müdürü"
    assert _tamlik(veri) == []


def test_ayni_surec_iki_sahiple_yazilmis():
    veri = _temiz()
    veri["surecler"].append(dict(veri["surecler"][1], no="SR-03", ad="üretim", birim="Satış",
                                 sahip_rol="Satış Müdürü"))
    (satir,) = _tamlik(veri, "cift_sahip")
    assert "Üretim Müdürü" in satir["soru"] and "Satış Müdürü" in satir["soru"]


def test_iki_birimin_yazdigi_is_sahibi_yoksa_sorulur():
    veri = _temiz()
    veri["surecler"][1].update(sahip_rol="", ek_birimler=["Satış"])
    (satir,) = _tamlik(veri)
    assert satir["tur"] == "cift_sahip" and "Üretim" in satir["soru"] and "Satış" in satir["soru"]
    veri["surecler"][1]["sahip_rol"] = "Üretim Müdürü"
    assert _tamlik(veri) == []


@pytest.mark.parametrize("kime", ["", "SR-09"])
def test_alicisi_olmayan_cikti(kime):
    veri = _temiz()
    veri["surecler"][1]["cevaplar"]["ciktilar"] = _c([{"ne": "Ürün", "kime": kime}])
    (satir,) = _tamlik(veri)
    assert satir["tur"] == "alicisiz_cikti" and "Ürün" in satir["soru"]


@pytest.mark.parametrize("kimden", ["", "SR-09"])
def test_kaynagi_olmayan_girdi(kimden):
    veri = _temiz()
    veri["surecler"][1]["cevaplar"]["girdiler"] = _c([{"ne": "Sipariş", "kimden": kimden}])
    (satir,) = _tamlik(veri)
    assert satir["tur"] == "kaynaksiz_girdi" and "Sipariş" in satir["soru"]


def test_yok_denen_surecten_gelen_girdi_kaynaksizdir():
    veri = _temiz()
    veri["surecler"].append({"no": "SR-03", "ad": "Depo", "birim": "Üretim", "karar": "yok"})
    veri["surecler"][1]["cevaplar"]["girdiler"] = _c([{"ne": "Malzeme", "kimden": "Depo"}])
    assert [s["tur"] for s in _tamlik(veri)] == ["kaynaksiz_girdi"]


def test_semada_olmayan_unvan_her_unvan_icin_bir_kez_sorulur():
    veri = _temiz()
    veri["surecler"][0]["sahip_rol"] = "Bilgi İşlem Müdürü"
    veri["surecler"][1]["cevaplar"]["adimlar"] = _c([{"ad": "Kes", "kim": "Bilgi İşlem Müdürü", "is": "Keser."},
                                                     {"ad": "Bük", "kim": "Operatör", "is": "Büker."}])
    veri["surecler"][1]["cevaplar"]["kpi"] = _c([{"ad": "Fire", "sorumlu": "Vardiya Amiri"}])
    satirlar = _tamlik(veri, "semada_olmayan_unvan")
    assert [s["konu"] for s in satirlar] == ["Bilgi İşlem Müdürü", "Operatör", "Vardiya Amiri"]
    assert "Satış ve Sözleşme" in satirlar[0]["soru"] and "Üretim" in satirlar[0]["soru"]


def test_harf_bosluk_farki_ve_rol_listesi_semada_sayilir():
    veri = _temiz()
    veri["surecler"][0]["sahip_rol"] = "satış  MÜDÜRÜ"
    veri["surecler"][1]["sahip_rol"] = "Kalite Sorumlusu"
    assert _tamlik(veri) == []


def test_hicbir_surece_dusmeyen_madde():
    veri = _temiz()
    del veri["surecler"][1]["standart"]
    (satir,) = _tamlik(veri)
    assert satir["tur"] == "sahipsiz_madde" and satir["konu"] == "ISO 9001: 8.5.1"
    assert "Üretimin kontrolü" in satir["soru"]


@pytest.mark.parametrize("karar", ["yok", "aday", None])
def test_her_kurulusta_beklenen_surec_yoksa_sorulur(karar):
    veri = _temiz()
    if karar is None:
        del veri["surecler"][0]
    else:
        veri["surecler"][0]["karar"] = karar
    (satir,) = _tamlik(veri, "eksik_zorunlu_surec")
    assert satir["konu"] == "Satış ve Sözleşme" and "Satış ve Sözleşme" in satir["soru"]


def test_benzer_adli_surec_eksik_sorusunda_anilir():
    veri = _temiz()
    veri["surecler"][0].update(ad="Satış", kutuphane={})
    veri["surecler"].append({"no": "SR-03", "ad": "Satış ve Sözleşme", "karar": "aday",
                             "kutuphane": {"iso-9001": "Satış ve Sözleşme"}, "benzer": ["Satış"]})
    (satir,) = _tamlik(veri, "eksik_zorunlu_surec")
    assert "\"Satış\"" in satir["soru"]


@pytest.mark.parametrize("deger", ["", None, "İnsan Kaynakları"])
def test_sahipsiz_gorev_alani(deger):
    veri = _temiz()
    veri["alan_birim"]["ik"] = deger
    (satir,) = _tamlik(veri)
    assert satir["tur"] == "sahipsiz_gorev_alani" and satir["konu"] == "İnsan kaynakları"


# ---------------------------------------------------------------- birlestirme

def _liste() -> list[dict]:
    """Akistan iki satir ve kutuphane adayi: danisman ucunu tek surec yapar."""
    return [
        {"no": "SR-01", "ad": "Teklif Hazırlama", "tur": "", "birim": "", "sahip_rol": "", "kaynak": ["akis"],
         "karar": "aday", "kutuphane": {"iso-9001": "Satış ve Sözleşme"}, "benzer": ["Sipariş Alma"],
         "cevaplar": {"amac": _c("Teklif vermek"), "bitis": _c("", "bilmiyor")}},
        {"no": "SR-02", "ad": "Sipariş Alma", "tur": "Ana süreç", "birim": "Satış", "sahip_rol": "Satış Müdürü",
         "kaynak": ["akis", "birim"], "karar": "var", "kutuphane": {"iso-9001": "Teslimat ve Teslim Sonrası"},
         "benzer": ["Teklif Hazırlama"],
         "cevaplar": {"amac": _c("Sipariş almak"), "bitis": _c("Sipariş onaylanır"), "baslangic": _c("Teklif")}},
        {"no": "SR-03", "ad": "Üretim", "tur": "Ana süreç", "birim": "Üretim", "sahip_rol": "Üretim Müdürü",
         "kaynak": ["akis"], "karar": "var", "kutuphane": {}, "benzer": ["Sipariş Alma", "Teklif Hazırlama"],
         "cevaplar": {}},
    ]


def test_birlestir_hedefi_korur_bos_alanlari_kaynaktan_doldurur():
    surecler = _liste()
    onceki = copy.deepcopy(surecler)
    sonuc = st.birlestir(surecler, "SR-02", "SR-01")
    assert surecler == onceki                                   # girdi degismez
    assert [s["no"] for s in sonuc] == ["SR-01", "SR-03"]
    h = sonuc[0]
    assert (h["ad"], h["tur"], h["birim"], h["sahip_rol"], h["karar"]) == (
        "Teklif Hazırlama", "Ana süreç", "Satış", "Satış Müdürü", "var")
    assert h["kaynak"] == ["akis", "birim"]
    assert h["kutuphane"] == {"iso-9001": ["Satış ve Sözleşme", "Teslimat ve Teslim Sonrası"]}
    assert h["birlesen"] == ["Sipariş Alma"] and h["birlesen_no"] == ["SR-02"] and "ek_birimler" not in h
    assert h["benzer"] == [] and sonuc[1]["benzer"] == ["Teklif Hazırlama"]


def test_birlestir_cevaplari_kaybetmez():
    h = st.birlestir(_liste(), "SR-02", "SR-01")[0]
    assert h["cevaplar"]["amac"]["deger"] == "Teklif vermek"            # hedefin cevabi kalir
    assert h["cevaplar"]["baslangic"]["deger"] == "Teklif"              # hedefte olmayan tasinir
    assert h["cevaplar"]["bitis"]["deger"] == "Sipariş onaylanır"       # "bilmiyor" cevap sayilmaz
    sakli = h["birlesen_cevaplar"]
    assert [(x["ad"], x["deger"]) for x in sakli["amac"]] == [("Sipariş Alma", "Sipariş almak")]
    assert sakli["bitis"][0]["durum"] == "bilmiyor"
    assert sakli["bitis"][0]["ad"] == "Teklif Hazırlama"               # saklanan kayit hedefindir


def test_birlestirmede_farkli_sahip_ve_birim_saklanir():
    surecler = _liste()
    surecler[0].update(birim="Satış", sahip_rol="Satış Müdürü")
    surecler[1].update(birim="Üretim", sahip_rol="Üretim Müdürü")
    surecler[1]["cevaplar"]["sahip_rol"] = _c("Depo Sorumlusu")
    h = st.birlestir(surecler, "SR-02", "SR-01")[0]
    assert h["sahip_rol"] == "Satış Müdürü" and "sahip_rol" not in h["cevaplar"]
    assert [x["deger"] for x in h["birlesen_cevaplar"]["sahip_rol"]] == ["Depo Sorumlusu", "Üretim Müdürü"]
    assert h["ek_birimler"] == ["Üretim"]


@pytest.mark.parametrize("kaynak,hedef", [("SR-09", "SR-01"), ("SR-01", "SR-09"), ("SR-01", "SR-01")])
def test_birlestir_gecersiz_numarayi_reddeder(kaynak, hedef):
    with pytest.raises(ValueError):
        st.birlestir(_liste(), kaynak, hedef)


def test_ayni_standarttan_iki_girdinin_maddeleri_ve_onerileri_birlesir():
    h = st.birlestir(_liste(), "SR-02", "SR-01")[0]
    girdi = st.kutuphane_girdileri(h, {"iso-9001": _kutuphane()})["iso-9001"]
    assert {"8.2.3", "8.5.5"} <= set(girdi["maddeler"]) and len(girdi["maddeler"]) == len(set(girdi["maddeler"]))
    assert [k["ad"] for k in girdi["kpi"]] == ["Tekliften siparişe dönüş", "Şartı gözden geçirilen sipariş",
                                               "Termininde teslim", "Süresinde kapanan servis talebi"]
    assert len(girdi["riskler"]) == 2
    kart, _ = st.kart_taslagi(h, {"iso-9001": girdi})
    assert kart["standart"][0]["maddeler"] == girdi["maddeler"] and len(kart["kpi"]) == 2


def test_birlestirilen_kutuphane_sureci_tamlikta_karsilanmis_sayilir():
    veri = _temiz()
    veri["surecler"][0]["kutuphane"] = {}
    veri["surecler"][0]["ad"] = "Teklif"
    veri["surecler"].append({"no": "SR-03", "ad": "Satış ve Sözleşme", "karar": "aday", "kaynak": ["kutuphane"],
                             "kutuphane": {"iso-9001": "Satış ve Sözleşme"}, "cevaplar": {}})
    veri["surecler"] = st.birlestir(veri["surecler"], "SR-03", "SR-01")
    assert _tamlik(veri) == []
    veri["surecler"][0]["kutuphane"] = {"iso-9001": ["Tasarım ve Geliştirme", "Satış ve Sözleşme"]}
    del veri["surecler"][0]["birlesen"]
    assert _tamlik(veri) == []


def test_birlesen_ad_ve_numara_hedef_surece_cozulur():
    veri = _temiz()
    veri["surecler"].append({"no": "SR-03", "ad": "Sevkiyat", "birim": "Üretim", "karar": "var", "cevaplar": {}})
    veri["surecler"] = st.birlestir(veri["surecler"], "SR-03", "SR-02")
    for kime in ("Sevkiyat", "SR-03"):
        veri["surecler"][0]["cevaplar"]["ciktilar"] = _c([{"ne": "Sipariş", "kime": kime}])
        assert _tamlik(veri) == []
        kart, _ = st.kart_taslagi(veri["surecler"][0], None, veri["surecler"])
        assert (kart["ciktilar"], kart["sonraki"], kart["musteri"]) == ("Sipariş (Üretim)", ["SR-02"], "")


def test_ek_birim_musteri_sayilmaz():
    kayit = {"no": "SR-01", "ad": "Satış", "ek_birimler": ["Depo"],
             "cevaplar": {"ciktilar": _c([{"ne": "Sipariş", "kime": "Depo"}])}}
    kart, _ = st.kart_taslagi(kayit, None, [kayit])
    assert kart["musteri"] == ""


# ---------------------------------------------------------------- listeyi yeniden kurma

def test_yeniden_kurulan_liste_birlestirilen_adi_geri_getirmez():
    akis = [{"is": "Teklif Hazırlama", "birim": "Satış"}, {"is": "Sipariş Alma", "birim": "Satış"}]
    kutuphaneler = {"iso-9001": _kutuphane()}
    ilk = st.surec_adaylari(akis, BIRIMLER, kutuphaneler)
    no = {s["ad"]: s["no"] for s in ilk}
    eski = st.birlestir(ilk, no["Sipariş Alma"], no["Teklif Hazırlama"])
    eski = st.birlestir(eski, no["Satış ve Sözleşme"], no["Teklif Hazırlama"])
    onceki = copy.deepcopy(eski)
    yeni = st.surec_adaylari(akis, BIRIMLER, kutuphaneler)
    sonuc = st.liste_birlestir(eski, yeni)
    assert eski == onceki and sonuc == onceki


def test_yeniden_kurulan_listede_eski_korunur_yeni_ad_sona_eklenir():
    eski = st.birlestir(_liste(), "SR-03", "SR-02")
    eski[0].update(karar="yok", gerekce="Satışı bayi yapıyor", kaynak=[], kutuphane={}, benzer=[])
    eski[0]["cevaplar"] = {"amac": _c("Eski cevap")}
    yeni = [
        {"no": "SR-01", "ad": "teklif hazırlama", "karar": "var", "sahip_rol": "Genel Müdür", "kaynak": ["birim"],
         "kutuphane": {"iso-9001": "Satış ve Sözleşme"}, "benzer": ["Bakım", "Üretim"], "cevaplar": {}},
        {"no": "SR-02", "ad": "Üretim", "karar": "var", "kaynak": ["akis"], "kutuphane": {}, "benzer": [],
         "cevaplar": {}},
        {"no": "SR-03", "ad": "Bakım", "karar": "aday", "kaynak": ["kutuphane"], "kutuphane": {},
         "benzer": ["Üretim", "Teklif Hazırlama"], "cevaplar": {}},
    ]
    sonuc = st.liste_birlestir(eski, yeni)
    assert [(s["no"], s["ad"]) for s in sonuc] == [
        ("SR-01", "Teklif Hazırlama"), ("SR-02", "Sipariş Alma"), ("SR-04", "Bakım")]   # SR-03 yeniden verilmez
    ilk = sonuc[0]
    assert (ilk["karar"], ilk["gerekce"], ilk["sahip_rol"]) == ("yok", "Satışı bayi yapıyor", "")
    assert ilk["cevaplar"]["amac"]["deger"] == "Eski cevap"
    assert ilk["kaynak"] == ["birim"] and ilk["kutuphane"] == {"iso-9001": "Satış ve Sözleşme"}
    assert ilk["benzer"] == ["Bakım"]                   # birlesen ad benzer listesine donmez
    assert sonuc[1]["kaynak"] == ["akis", "birim"]      # dolu alan ezilmez
    assert sonuc[2]["benzer"] == ["Teklif Hazırlama"]


# ---------------------------------------------------------------- benzer adlar

def test_genel_sozcukler_tek_basina_benzerlik_saymaz():
    akis = [{"is": ad, "birim": "Satış"} for ad in
            ("sipariş alınır", "müşteri şikâyeti alınır", "ürün kontrol edilir", "ürün hazırlanır",
             "belge verilir", "bakım yapılır", "kayıt verilir", "sayım yapılır", "kontrol yapılır")]
    adaylar = st.surec_adaylari(akis, [], {})
    assert [a["benzer"] for a in adaylar] == [[]] * len(akis)


def test_ozgul_sozcuk_benzerligi_surer():
    akis = [{"is": "malzeme satın alınır", "birim": "Satış"}, {"is": "Satın Alma ve Dış Kaynak", "birim": "Satış"}]
    ilk, _ = st.surec_adaylari(akis, [], {})
    assert ilk["benzer"] == ["Satın Alma ve Dış Kaynak"]


# ---------------------------------------------------------------- denetim bulgulari

@pytest.mark.parametrize("alan,yan,tur", [("ciktilar", "kime", "alicisiz_cikti"),
                                          ("girdiler", "kimden", "kaynaksiz_girdi")])
def test_teyit_edilmemis_surece_giden_baglanti_sorulur(alan, yan, tur):
    veri = _temiz()
    veri["surecler"].append({"no": "SR-03", "ad": "Tasarım ve Geliştirme", "birim": "Üretim", "karar": "aday",
                             "ne_zaman": "Tasarım yapılıyorsa", "cevaplar": {}})
    veri["surecler"][1]["cevaplar"][alan] = _c([{"ne": "Şartname", yan: "Tasarım ve Geliştirme"}])
    (satir,) = _tamlik(veri, tur)
    assert "\"Tasarım ve Geliştirme\"" in satir["soru"] and "teyit edilmedi" in satir["soru"]


def test_birlestirmede_cevapla_verilen_sahip_kaynagin_sahibiyle_ezilmez():
    surecler = _liste()
    surecler[0]["cevaplar"]["sahip_rol"] = _c("Satış Müdürü")
    surecler[1].update(sahip_rol="Üretim Müdürü")
    h = st.birlestir(surecler, "SR-02", "SR-01")[0]
    assert h["sahip_rol"] == "" and h["cevaplar"]["sahip_rol"]["deger"] == "Satış Müdürü"
    assert [x["deger"] for x in h["birlesen_cevaplar"]["sahip_rol"]] == ["Üretim Müdürü"]


def test_gosterge_sorumlusunda_kisi_adi_birim_kokuyle_gecmez_adimda_birim_adi_kalir():
    kayit = _tam_kayit()
    kayit["cevaplar"]["kpi"]["deger"][0]["sorumlu"] = "Deniz Kaynak"
    kayit["cevaplar"]["adimlar"]["deger"][0]["kim"] = "Kalite Kontrol"
    kart, eksik = st.kart_taslagi(kayit, _girdiler(kayit), SURECLER)
    assert "Deniz" not in json.dumps(kart, ensure_ascii=False) and "kpi.sorumlu" in eksik
    assert kart["adimlar"][0]["kim"] == "Kalite Kontrol"


def test_risk_sorusunda_tur_sutunu_yok_olcu_sorulur():
    (soru,) = [s for s in st.SUREC_SORULARI if "riskler" in s["alanlar"]]
    assert soru["sutunlar"]["riskler"] == ["ne", "kontrol", "olcut"] and "sınır" in soru["soru"]


@pytest.mark.parametrize("yazilan,beklenen", [("", "Risk"), ("risk", "Risk"), ("FIRSAT", "Fırsat"), ("Tehlike", "")])
def test_risk_turu_risk_veya_firsattir(yazilan, beklenen):
    kayit = _tam_kayit()
    kayit["cevaplar"]["riskler"]["deger"][0]["tur"] = yazilan
    kart, eksik = st.kart_taslagi(kayit, _girdiler(kayit), SURECLER)
    assert kart["riskler"][0]["tur"] == beklenen
    assert ("riskler.tur" in eksik) == (beklenen == "")


def test_on_soru_yetkinlik_ayri_musteri_sorulmaz():
    sorular = {s["no"]: s for s in st.SUREC_SORULARI}
    assert len(sorular) == 10 and sorular["P-10"]["alanlar"] == ["yetkinlik"]
    assert sorular["P-06"]["alanlar"] == ["kaynak", "dis_kaynak"] and "eğitim" not in sorular["P-06"]["soru"]
    assert "yer" in sorular["P-05"]["neden"]
    assert sorular["P-03"]["alanlar"] == ["girdiler", "ciktilar"] and st.TURETILEN == ("musteri",)


def test_ayni_standardin_iki_baglantisi_tek_satirda_birlesir():
    surecler = _liste()
    surecler[0]["standart"] = [{"std": "iso-9001", "maddeler": ["8.2.3"], "nasil": "A"}]
    surecler[1]["standart"] = [{"std": "iso-9001", "maddeler": ["8.5.5"], "nasil": "B"},
                               {"std": "iso-45001", "maddeler": ["8.1"], "nasil": "C"}]
    h = st.birlestir(surecler, "SR-02", "SR-01")[0]
    assert h["standart"] == [{"std": "iso-9001", "maddeler": ["8.2.3", "8.5.5"], "nasil": "A"},
                             {"std": "iso-45001", "maddeler": ["8.1"], "nasil": "C"}]
    assert h["birlesen_cevaplar"]["standart"][0]["deger"]["nasil"] == "B"
    assert surecler[0]["standart"][0]["maddeler"] == ["8.2.3"]            # girdi degismez


def test_ayni_adli_yok_kaydi_etkin_sureci_ezmez():
    surecler = SURECLER + [{"no": "SR-04", "ad": "Üretim Planlama", "karar": "yok"}]
    kart, _ = st.kart_taslagi(_tam_kayit(), None, surecler)
    assert kart["sonraki"] == ["SR-02"]
    veri = _temiz()
    veri["surecler"].append({"no": "SR-03", "ad": "Üretim", "karar": "yok"})
    assert _tamlik(veri) == []


def test_ek_birimler_harf_farkiyla_yinelenmez():
    akis = [{"is": "Sevkiyat", "birim": b} for b in ("Satış", "Üretim", "üretim")]
    (aday,) = st.surec_adaylari(akis, [], {})
    assert aday["ek_birimler"] == ["Üretim"]
    surecler = [{"no": "SR-01", "ad": "Sevk", "birim": "", "ek_birimler": ["Satış"], "cevaplar": {}},
                {"no": "SR-02", "ad": "Teslim", "birim": "Satış", "ek_birimler": ["satış"], "cevaplar": {}}]
    h = st.birlestir(surecler, "SR-02", "SR-01")[0]
    assert h["birim"] == "Satış" and "ek_birimler" not in h


def test_buyuk_harfle_yazilan_ve_iki_unvandir_harf_farki_cift_sahip_degildir():
    veri = _temiz()
    veri["surecler"][0]["sahip_rol"] = "Satış Müdürü VE Üretim Müdürü"
    assert [s["tur"] for s in _tamlik(veri)] == ["cift_sahip"]
    veri = _temiz()
    veri["surecler"].append(dict(veri["surecler"][1], no="SR-03", birim="üretim", sahip_rol="üretim müdürü"))
    assert _tamlik(veri, "cift_sahip") == []


def test_karttaki_birimde_kisi_adi_yazilmaz():
    kart, _ = st.kart_taslagi({"no": "SR-01", "ad": "Satış", "tur": "Ana süreç", "birim": "Ali Yılmaz"}, None)
    assert kart["birim"] == ""


def test_yeniden_kurulan_liste_yeni_birim_ve_standardi_isler():
    kit = {"iso-9001": {"surecler": [{"ad": "Satın Alma", "tur": "Destek süreci", "ne_zaman": "Her kuruluşta"}]}}
    kit2 = {**kit, "iso-27001": {"surecler": [{"ad": "Satın Alma", "tur": "Destek süreci", "ne_zaman": "Her kuruluşta"}]}}
    eski = st.surec_adaylari([], [], kit)
    assert eski[0]["karar"] == "aday"
    birim = [{"birim": "Depo", "yonetici_rol": "Depo Müdürü", "isler": ["Satın Alma"]}]
    s = st.liste_birlestir(eski, st.surec_adaylari([], birim, kit2))[0]
    assert (s["karar"], s["birim"]) == ("var", "Depo") and set(s["kutuphane"]) == {"iso-9001", "iso-27001"}
    assert set(s["kaynak"]) == {"kutuphane", "birim"}

    yok = st.liste_birlestir([{**eski[0], "karar": "yok", "gerekce": "Merkez yapar"}],
                             st.surec_adaylari([], birim, kit2))[0]
    assert yok["karar"] == "yok"                       # firmanin karari degismez


def test_birlesen_adin_yeni_standart_maddeleri_kaybolmaz():
    kit = {"iso-27001": {"surecler": [{"ad": "Tedarik", "tur": "Destek süreci", "ne_zaman": "Her kuruluşta"}]}}
    eski = [{"no": "SR-01", "ad": "Satın Alma", "karar": "var", "birim": "Depo", "birlesen": ["Tedarik"],
             "kaynak": ["birim"], "kutuphane": {}}]
    sonuc = st.liste_birlestir(eski, st.surec_adaylari([], [], kit))
    assert len(sonuc) == 1 and sonuc[0]["kutuphane"] == {"iso-27001": "Tedarik"} and sonuc[0]["birim"] == "Depo"


def test_birlestirmede_hedefin_sahibi_bilmiyorum_cevabiyla_ezilmez():
    liste = [{"no": "SR-01", "ad": "Montaj", "cevaplar": {"sahip_rol": {"durum": "cevap", "deger": "Montaj Şefi"}}},
             {"no": "SR-02", "ad": "Üretim", "sahip_rol": "Üretim Müdürü",
              "cevaplar": {"sahip_rol": {"durum": "bilmiyor", "deger": None}}}]
    hedef = st.birlestir(liste, "SR-01", "SR-02")[0]
    assert st._sahip(hedef) == "Üretim Müdürü"
    assert hedef["birlesen_cevaplar"]["sahip_rol"][0]["deger"] == "Montaj Şefi"
