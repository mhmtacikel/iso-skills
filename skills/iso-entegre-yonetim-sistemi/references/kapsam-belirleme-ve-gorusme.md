# Kapsam Belirleme ve Birleşik Görüşme

## İçindekiler

- Adım 1 — Standart keşfi (ilk iş)
- Adım 2 — Ortak açılış soruları ve K1 kurumsal kimlik (bir kez sor)
- Adım 3 — Entegrasyona özgü ek sorular (her kurulumda sor)
- Adım 4 — Standarda özgü ek sorular (yalnızca seçilenler için)
- Soru sırası ve baskı yönetimi (K1/K2)

---

## Adım 1 — Standart keşfi (ilk iş)

Elindeki skill listesinde `iso-` ile başlayıp `-dokuman-seti` ile biten her skill'i bul (`iso-tetkik-raporu-ghostwriter` hariç). Bunu her çalışmada tekrar yap, sabit bir listeye güvenme — yeni bir standart skill'i eklendiyse otomatik yakalanmalıdır. Bulduklarını kullanıcıya kısa adlarıyla sun:

- `iso-9001-dokuman-seti` → ISO 9001 — Kalite (KYS)
- `iso-27001-dokuman-seti` → ISO/IEC 27001 — Bilgi Güvenliği (BGYS)
- `iso-20000-1-dokuman-seti` → ISO/IEC 20000-1 — Hizmet Yönetimi (HYYS)
- `iso-22301-dokuman-seti` → ISO 22301 — İş Sürekliliği (İSYS)
- `iso-27701-dokuman-seti` → ISO/IEC 27701 — Kişisel Veri (KVYS)
- `iso-42001-dokuman-seti` → ISO/IEC 42001 — Yapay Zekâ (YZYS)
- `iso-45001-dokuman-seti` → ISO 45001 — İş Sağlığı ve Güvenliği (İSGYS)
- `iso-14001-dokuman-seti` → ISO 14001 — Çevre (ÇYS)
- `iso-50001-dokuman-seti` → ISO 50001 — Enerji (EnYS)
- `iso-10002-dokuman-seti` → ISO 10002 — Müşteri Memnuniyeti ve Şikâyet Yönetimi (MMYS; ISO 10001 davranış kodu modülü dahil)

Bulunduğun ortamda etkileşimli soru sorma aracı varsa çoklu seçimle sor; yoksa tek mesajda numaralı liste sun. Kullanıcı listede olmayan bir standart isterse (ISO 37001 gibi) dürüstçe söyle: o standardın doküman listesi ve Ek A/madde eşlemesi bu ortamda mevcut değil; genel Annex SL metodolojisiyle yalnızca doğrulanmamış bir Madde 4–10 iskeleti kurulabileceğini belirt, uydurma standarda özgü içerik (Ek A listesi, madde numaraları) üretme.

## Adım 2 — Ortak açılış soruları ve K1 kurumsal kimlik (bir kez sor)

Seçilen alt skill'lerin `references/gorusme-rehberi.md` dosyası aynı temel açılış anketini taşır; bunu standart başına değil **yalnızca bir kez** sor ve cevapları tek `00_HAFIZA/proje_profili.json` dosyasında topla:

1. **Kuruluş unvanı, faaliyet alanı, temel ürün/hizmet** (`firma.unvan` — zorunlu).
2. **Lokasyonlar (uzaktan çalışma dahil) ve kapsam sınırı** (zorunlu).
3. **Toplam/kapsam içi çalışan sayısı ve regüle sektör durumu** (`hafiza.py olcek` ile `mikro` / `kobi` / `kurumsal` kademesini belirler, bkz. `references/olcek-ve-bayraklar.md`).
4. **Dış kaynak süreçler, temel bilişim sistemleri ve fiili rol unvanları** (kişi adı yazılmaz).
5. **Logo dosyası (PNG/JPEG) ve kurumsal Word şablonu (`.docx`/`.dotx`):** Logo **mutlaka sorulur** (SVG desteklenmez); verilmezse kullanıcıdan açık "logo yok" onayı (`kurumsal_kimlik.logo_yok_onayi: true`) alınır. Şablon varsa `<alt skill taban dizini>/scripts/sablon_analiz.py` ile incelenir ve `karma`/`birebir` modu teyit edilir (`references/ideal-sablon.md` §7).
6. **Mevcut dokümanlar ve hedef** (ilk belgelendirme, birleştirme, gözetim, boşluk kapatma).

## Adım 3 — Entegrasyona özgü ek sorular (her kurulumda sor)

Bunlar yalnızca birden fazla standart birlikte kurulduğunda anlamlıdır ve standarda özgü sorulardan **önce** sorulur:

1. **Zaten ayrı ayrı kurulmuş bir sistem var mı?** Varsa mevcut dosyaları değiştirmeden `SKILL.md` içindeki "Mevcut ayrı sistemleri birleştirme (brownfield)" akışına geç.
2. **Standartlar aynı anda mı sertifikalandırılacak, yoksa aşamalı mı?** (ör. önce 27001, altı ay sonra 22301). Aşamalıysa Katman 1 (`YS-`) dokümanlarının şimdiden ikinci standardı da karşılayacak genişlikte yazılıp yazılmayacağını teyit et.
3. **Standartlar arasında ortak organizasyonel sınır var mı, yoksa farklı birimler/lokasyonlar mı kapsıyor?** (ör. BGYS tüm şirketi, İSGYS yalnız üretim sahasını kapsayabilir) — tek kapsam çekirdeği + standarda özgü ekler buna göre yazılır.
4. **İç tetkik ve YGG tek programda mı birleşecek, yoksa farklı dönemlerde mi yürütülecek?**

## Adım 4 — Standarda özgü ek sorular (yalnızca seçilenler için)

Yalnız kapsama alınan standartların ek sorularını sor, kapsam dışındakileri sorma:

- **9001 (KYS):** Tasarım ve geliştirme yapılıyor mu (ürün, hizmet, yazılım, kalıp/reçete)? Fiziksel ürün mü hizmet mi? Fason/taşeron süreçler ve sonradan doğrulanamayan özel prosesler? Ölçüm cihazı, müşteri veya tedarikçi mülkü, proje bazlı iş? Gerekçeli uygulanamaz şart adayları ve hedef sürüm (2026 / 2015 + Amd 1:2024)?
- **27001 (BGYS):** Bilgi varlıklarının ağırlığı (müşteri verisi, fikri mülkiyet, kişisel/finansal/sağlık verisi)? Yazılım geliştirme (A.8.25–A.8.34) ve kendi veri merkezi/bulut yapısı (A.7)?
- **20000-1 (HYYS):** Hizmet kataloğu var mı, iç/dış müşteri tipi ve kullanılan BT hizmet yönetimi (ITSM) aracı ne?
- **22301 (İSYS):** Kritik süreçler hangileri, Azami Tolere Edilebilir Kesinti Süresi (MTPD) beklentisi ve geçmiş kesinti/tatbikat deneyimi?
- **27701 (KVYS):** Hedef sürüm (2019 eklenti / 2025 bağımsız / geçiş), veri sorumlusu/işleyen rolü, özel nitelikli veri, yurt dışı aktarım ve mevcut VERBİS/envanter durumu?
- **42001 (YZYS):** 42001 YZ rolü (`sağlayıcı/üretici/müşteri/ortak`), somut YZ sistem listesi, kişi etkisi, karar özerkliği, AB bağlantısı ve `ai-governance-legal` eklenti durumu?
- **45001 (İSGYS):** 6331 tehlike sınıfı (Az Tehlikeli / Tehlikeli / Çok Tehlikeli), OSGB/İSG profesyonelleri, tercih edilen risk değerlendirme yöntemi (`l-matris` [5×5] / `fine-kinney`), yüksek riskli iş izni faaliyetleri ve çalışan temsilcisi/kurul yapısı (Madde 5.4)?
- **14001 (ÇYS):** Çevre izni sınıfı (Ek-1 / Ek-2 / kapsam dışı), ÇED kararı, atık işleme lisansı, çevre profili (baca, atıksu/arıtma, tehlikeli atık, kimyasal, soğutucu gaz, sıfır atık), önemlilik yöntemi (`puanlama` / `filtre`) ve hedef sürüm (2015 + Amd 1:2024 / 2026)?
- **50001 (EnYS):** Sınırdaki enerji türleri, son üç yılın tüketimi ve yasal yükümlülük (TEP, inşaat alanı), en çok enerji harcayan sistemler, sayaçlar, 12 aylık üretim veya hizmet verisi, enerji yöneticisi ve enerji yönetim ekibi?
- **10002 (MMYS):** Şikâyetçi grupları (tüketici / kurumsal / bayi / vatandaş), şikâyet kanalları ve CRM, düzenlenmiş sektör ve düzenleyici kurum, mevcut yanıt süreleri ve tazmin yetkileri, şikâyet yönetim temsilcisi unvanı ve ISO 10001 davranış kodu modülü isteniyor mu?

## Soru sırası ve baskı yönetimi (K1/K2)

1. Standart keşfi ve seçim (Adım 1)
2. Ortak açılış soruları ve logo/şablon teyidi (Adım 2) → `kapi.py K1`
3. Entegrasyona özgü dört soru (Adım 3)
4. Seçilen her standart için özel sorular (Adım 4)
5. Tek ekranlık birleşik plan (kapsam beyanı, ölçek, Katman 1 + Katman 2–3 kesin dosya sayısı, unvanlar, hariç tutmalar, logo) ve yazılı onay → `kapi.py K2`

**Aciliyet baskısı ("soru sorma, hemen üret"):** K1 ve K2 asla atlanmaz. Tek bir belge veya betik üretmeden dur; tek kısa mesajda yalnızca seçilen standartlar + birleşik kapsam beyanı, ölçeğe göre kesin doküman listesi/sayısı + unvanlar ve logo/logosuz devam onayını isteyip bekle.
