# Tema notları: şablon yazımı ve bölüm bilgisi

Bölüm listesi, bölüm tipi ve adı, şablon sırası, yuva adları ve görsel ölçüleri TEMADAN okunur; bu dosyada tutulmaz (tema değişince bayatlamasın). Bu dosya temadan çıkarılamayan insan bilgisini taşır: kurallar, bölümün işi, boşken ne olur, uyarılar. Hem `metinler` hem `shopify-kurulum` bu dosyayı okur (tek kopya).

## 1. Temayı oku (kurulumdan ve plandan önce, bir kez)
1. Betik `core/tools/theme_manifest.py` (eklenti kökünde; ChatGPT paketinde `skills/ekip-bilgi/references/tools/`). Yeri: `find / -name theme_manifest.py 2>/dev/null | head -1`. Tema zip'i ya da çıkarılmış klasörü ver: `python3 <theme_manifest.py> <tema> --cikti .ekip/tema-manifest.json`. Betik bulunamazsa ya da kod aracı yoksa haritayı tema editöründen elle çıkar, yuva uydurma. Çıkış 0 temiz · 2 uyarılı (etiketsiz görsel yuvası ya da tanınmayan bölüm tipi) · 3 okunamadı (bozuk tema ya da zip).
2. Haritayı oradan oku. JSON büyüktür, sohbete tamamını okuma: `--goster index` ya da `--goster product.nis-<niş>` her bölümü sırayla, tipi, adı, kapalı mı ve yuvalarıyla (yama yolu, tip, boş ya da dolu, `[rol | oran | px]`) basar. Yuvanın `yama_yolu` değeri `t4_yama.py` yoludur.
3. Sunucudan okuduğun şablon manifestteki bölüm sırası, tip ya da blok yapısından farklıysa o dosyaya YAZMA: dur ve "Şablon bozuk; temiz Ana Tema zip'ini yeniden yükleyin" de.
4. Eski tema (`tema.json` `eski_kabul`): `ai-gorsel` etiketi yoktur, manifest çıkış 2 verir; "eski tema, görsel yuvası listesi elle" diye raporla ve görsel yuvalarını `references/gorsel-dosya-adlari-t3.md` ile elle çıkar.

## 2. Yeni bölüm eklemek: yalnız kütüphane
- Yalnız manifest `kutuphane` listesindeki bölüm tipleri eklenir; başka tip uydurulmaz. Genel kap tipleri (`section`, `_blocks`, `custom-liquid`) eklenmez: işlev adlı bölüm kullan.
- Eklenen bölüm tarafsızdır. Geri sayım bitişi, stok, yorum gibi değerler danışandan gelir ya da gerçek veriden okunur; eklenti uydurma değer yazmaz (sahte süre, stok sayacı, yorum yok). Değer yoksa bölüm boş ya da kapalı kalır.
- Kütüphanede ihtiyaç duyulan kalıp yoksa durma: mevcut en yakın bölüm kullanılır, eksik "tema değişikliği önerisi" olarak raporlanır.
- `t4_yama.py` bölüm eklemeyi henüz desteklemez: şablon JSON'una elle bölüm yazılmaz. Eklenecek bölüm ve yeri "tema editörü listesi"ne yazılır; danışan editörden ekler.

## 3. Görsel yuva listesi (görseller aşamasına)
- Boş görsel yuvaları manifestten okunur: `ai.tur` = `gorsel` ve `dolu` = `false`. Her biri rol, oran ve px ile "yuva listesi" olarak görseller aşamasına (studio ya da forge, `core/modes/maker/forge-prompt.md`) verilir. Üretilemeyen yuva boş kalır.
- `ai` etiketi olmayan görsel yuvası için kurucuya "etiketsiz yuva" uyarısı ver; o yuvaların listesini elle çıkar.

## 4. Şablon yazma kuralları (T4)
T4. Şablon haritası (`themeFilesUpsert`)
Yol yazımı: `bölüm/blok/altblok.ayar` = JSON'da `sections.<bölüm>.blocks.<blok>.blocks.<altblok>.settings.<ayar>`; `bölüm.ayar` = `sections.<bölüm>.settings.<ayar>`. `N` = 1, 2, 3…
Kod dosyaları DOKUNULMAZ: `sections/*.liquid`, `blocks/`, `snippets/`, `assets/`, `layout/`, `locales/` ve `config/settings_schema.json` okunabilir ama ASLA yazılmaz; `themeFilesDelete` ASLA kullanılmaz. Yazılabilecek dosyalar YALNIZ şunlardır: `templates/*.json`, `sections/footer-group.json`, `sections/mt-cart-drawer-group.json`, `config/settings_data.json`. Bir bölüm ya da blok "gereksiz", "boş" ya da "bozuk" görünse bile silinmez, yerine yenisi yazılmaz. Gizlemek gerekiyorsa yalnız `"disabled": true` yapılır.
Yazma kuralı: şablonu sıfırdan yazmak, bölüm ya da blok silmek YASAK; var olan bölümler kalır, verisi olmayan boş bırakılır. Yeni bölüm yalnız 2. başlıktaki kütüphane kuralıyla eklenir. Her şablon T4.5 tarifiyle yazılır: önce `themeFilesCopy` ile yedek alınır, dosya okunur ve kod aracında (Python) ayrıştırılır, YALNIZ tablodaki ayarlar ve bölümün `disabled` alanı değişir, bölüm/blok haritası kontrol edilir, dosya GİRİNTİSİZ (tek satır) yazılır, tekrar okunup yeniden kontrol edilir. Girintisiz yazım dosyayı yarıya indirir; Shopify kabul eder. `order`, `block_order`, `type`, `name`, anahtarlar ve tasarım ayarları (`mt_kalip`, `font*`, `width*`, `padding-*`, `gap`, `color*`, `background*`, `border*`, `*_radius`, `*_alignment*`, `custom_*`) değişmez. Tek istisna: S.S.S. `faq` bölümüne yeni `question` / `category` bloğu eklenebilir (`block_order` sonuna, adı `Soru · <soru>`).
Satın alma kutusu: bütün niş şablonlarında `volume_tiers` açık gelir (adet indirimi, T6), `gift` kapalı gelir ve kapalı kalır. `sub` bloğu yalnız abonelik varsa açılır.
Metin (`.text`) HTML'dir: başlık `<h2>…</h2>` / `<h3>…</h3>`, kart başlığı `<p><strong>…</strong></p>`, paragraf `<p>…</p>`. Boş = `""` (boş metin vitrinde hiçbir şey basmaz). `{{ closest.product.title }}` gibi dinamik kaynaklara dokunma. Değer tipleri: ürün → handle; sayfa → handle; link → `shopify://pages/<handle>` / `shopify://products/<handle>` / `/policies/<tip>`; görsel → `shopify://shop_images/<dosya>`; ikon → bloğun seçeneklerinden biri. İletişim linki sabit yazılmaz (temada bloktan gelir).
Temiz paketin `index.json`'u boş başlangıçtır; ana sayfa için niş kopyası gerekmez. Ürün sayfası şablonu ürünün `templateSuffix`'inden gelir (`product.nis-<niş>.json`); yazacağın dosya odur.

## 5. Bölümün işi (T4.0)
Bir bölümü "üretmek" şu demek: bölüm ve blokları zaten şablonda var. Sen yalnız manifestteki yuvaların değerini yazarsın, gerekirse `disabled`'ı değiştirirsin. Mevcut blok silmezsin, `order` ve `block_order` sırasını değiştirmezsin. Yazmadan önce ve yazdıktan sonra bölüm kimlikleri, tipleri ve blok sayıları manifestle aynı olmalı. Yeni bölüm yalnız 2. başlıktaki kuralla eklenir.
Ana sayfa bölümleri (niş şablonlarında aynı kimlikler):
- `e-hero-a`: Banner görseli (masaüstü + mobil)
- `e-hero-b`: H1 vaat, puan satırı, satın al butonu
- `e-serit`: 4'lü güven şeridi (kargo, iade, ödeme, destek)
- `e-mini`: Ana sayfada satın alma kutusu
- `n-pc`: Sorun → çözüm
- `e-fayda3`: Görselli 3 fayda kartı
- `e-spec`: Etiket / teknik bilgiler
- `n-ugc`: Müşteri videosu (veri yoksa gizli)
- `e-yorum`: Gerçek yorumlar (yoksa gizli)
- `e-kars`: Karşılaştırma tablosu (veri yoksa gizli)
- `e-hikaye`: Marka hikâyesi
- `e-garanti`: Son çağrı ve iade güvencesi

## 6. Ana sayfa: ne yazılır, boşken ne olur (T4.1)
- `e-hero-a` Banner: link ürün adresidir (`shopify://products/<handle>`). Boşken: Görsel yoksa basılmaz
- `e-hero-b` Vitrin şeridi: H1 (sayfanın tek H1'i), `<h1>…</h1>` ile yazılır; ürün ve buton yazısı. Boşken: H1 boşsa ürün adı basılır
- `e-serit` Güven şeridi: her hücrede ikon, başlık ve alt metin ya da politika linki; yalnız c1–c3. c4 iletişim linki; `text` yok. Hücreler: c1 kargo, c2 iade, c3 ödeme, c4 destek. Boşken: Politika yoksa link gizli
- `e-mini` Mini satın alma: ürün handle'ı (ZORUNLU); teslim süresi alanları ürün sayfasıyla aynı. Boşken: Ürün yoksa basılmaz
- `n-pc` Problem → çözüm: a1 = sorun, a2 = çözüm; her adımda üst etiket, başlık `<h3>` ve metin. Boşken: Gizli
- `e-fayda3` 3 fayda kartı: kart görseli dikey görsel, isteğe bağlı. Üç kartın üçü de başlık + metinle dolmalı. Boşken: Gizli
- `e-spec` Etiket bilgileri: liste satırı her satır "Ad: değer"; görsel isteğe bağlı. Boşken: Gizli
- `n-ugc` Müşteri videosu: medya tipi video. Yalnız gerçek, izinli video. Boşken: Gizli
- `e-yorum` Yorumlar: Veri: `mt_theme.reviews` (yalnız gerçek yorum). Boşken: Gizli
- `e-kars` Karşılaştırma: kip `own_models` / `method`; satır değerleri `yes`/`no`/`text`; (r1–r3). Rakip marka adı yok. Boşken: Gizli
- `e-hikaye` Marka hikâyesi: bağlantı `shopify://pages/hakkimizda`; görsel isteğe bağlı. Boşken: Gizli
- `e-garanti` Son çağrı: başlık `<h2>`, ürün, ikon. Boşken: Politika yoksa link gizli

## 7. Ürün sayfası satın alma kutusu (T4.2)
T4.2 Ürün sayfası satın alma kutusu (`main/product-details/…`). Ürün adı, açıklama, fiyat, varyant, galeri ürün verisinden gelir; `title`, `price`, `variants`, `buy`, `breadcrumb`, `info/about`, `info/shipping`, `payments` bloklarına dokunma.
- `volume_tiers`: adet indirimi kutusu; veri `mt_theme.volume_offer` (T6). `.layout` `list` kalır, `.option_name` `Paket` kalır. `.eyebrow`, `.heading`, `.subheading` boşsa tema pazar dilinde varsayılanı yazar (TR: "Birlikte al, avantajı büyüt" / "Size en uygun paketi seçin" / alt metin kademelerden); yalnız marka sesine göre değiştirmek istersen yaz.
- `return_line` (satın al butonunun altı): `.text` inline HTML, ör. `<strong>14 gün iade</strong> · Kanuni istisnalar saklıdır.`; süre iade sayfasıyla aynı; boş = basılmaz. Başka pazarda o pazarın iade kuralı.
- `delivery`: `.transit_min`, `.transit_max`, `.processing_days`, `.cutoff_hour`. Süre bilinmiyorsa `.transit_max` = `0` yaz (tahmin satırı kapanır; alanı boş bırakma, varsayılan 3 "1–3 iş günü" basar). `.shipping_tr` boş kalır (kargo metni tek kaynak: ayar `mt_consent_shipping_text`). `.shipping_tr_express` yalnız gerçek hızlı kargoda.
- `benefits`: şablona dokunma; veri `mt_theme.benefit_1..3`.
- `payment_info`: `.show_cod` = ayar `mt_cod_enabled`; `.show_installments` gıda ve kozmetikte `false`.
- `sub`: `.enabled` yalnız abonelik uygulaması ve satış planı varsa `true`.
- `addons`: `.product_N`, `.label_N` yalnız gerçek eklenti ürünüyle.
- `info/how/t.text`: "Nasıl kullanılır" (`<p>`).
- `size_guide` (moda): link `/pages/olcu-rehberi` sabit; ölçü tablosu sayfası açılmadıysa `.text` = `""` (atlanamaz; yoksa 404).

## 8. Ürün sayfası alt bölümleri (T4.3)
T4.3 Ürün sayfası alt bölümleri. Şablon: G güzellik, S sağlık, D gadget, E ev, M moda; (K) = o şablonda kapalı gelir, gerçek veri varsa doldur ve `disabled: false` yap. Hangi nişte hangi bölüm hangi sırada: manifestte (`product.nis-<niş>`).
- `e-serit` Güven şeridi (hepsi): (c1–c4). Her hücrenin ikonu içeriğine uygun seçilir (kargo → kamyon, iade → ok, ödeme → kilit/kart, kumaş/malzeme → yaprak ya da etiket, süre → saat). Boşken: Boş hücre gizlenmez: gerçek bilgiyle yaz ya da bölümü kapat
- `n-neden` Neden buradan (hepsi, K): (p1–p4). Boşken: Boş kart gizli
- `e-faydayan` Görsel + 3 fayda (hepsi): görsel (galeriden farklı) olmalı. Boşken: Boş madde gizli; hepsi boşsa kapat
- `e-zaman` Siparişten kapına (hepsi): (a1–a4). Süreler `delivery` ve iade politikasıyla aynı. Boşken: Boş adım gizli
- `e-spec` Özellikler / Kutuda ne var (D E M): Veri `mt_theme.specs`; görsel isteğe bağlı. Görsel yok diye kapatma. Boşken: Veri yoksa gizli
- `e-kars` Karşılaştırma (G S D E, K): T4.1'deki gibi (r1–r3). Sağlık beyanı karşılaştırması: Bilgi notu (kullanıcının sorumluluğu). Boşken: Etiketsiz satır gizli
- `e-sss` S.S.S. (hepsi): (q1–q3). Boşken: Gizlenmez: gerçek bilgiyle yaz ya da kapat
- `e-yorum` Yorumlar (hepsi): Veri `mt_theme.reviews`. Boşken: Gizli
- `e-oneri` Öneriler (hepsi): Tek ürünlü mağazada boş görünüyorsa `disabled: true`. Boşken: Ürün yoksa gizli
- `n-abone` Abonelik (hepsi, K): `sub.enabled` ile birlikte açılır. Boşken: Kapalı
- `n-os` Önce/sonra (G, K): önce ve sonra fotoğrafı (yalnız gerçek fotoğraf). Boşken: Kapalı
- `n-sonuc` Kullandıkça ne beklenir (G S): adım üst etiketi (dönem adı, sayı yok). Boşken: Boş adım gizli
- `n-icerik` İçerik kartları (G): kartlar (ana içerik, liste, cilt tipi, kullanım). G'de etiket bilgisi buraya ve ürün açıklamasına yazılır; S'de yalnız ürün açıklamasına. Boşken: Boş kart gizli
- `n-pc` Problem / ihtiyaç (S): Boşken: Metin yoksa kapat
- `n-otorite` Kanıt / Test-sertifika / Basında (S; E M, K): (+ S'de test adı, tarih, kurum; E M'de). Boşken: Kaynak yoksa kapat
- `n-icermez` İçermez şeridi (S, K): Yalnız etikette yazan bilgi. Boşken: Kapalı
- `n-uzman` Uzman görüşü (S, K): Gerçek, izinli. Boşken: Kapalı
- `n-nasil` Nasıl çalışır (D): Boşken: Boş adım gizli
- `n-ugc` Kullanım videosu (D, K): T4.1'deki gibi. Boşken: Kapalı
- `n-bakim` Kullanım ve bakım (E): Boşken: Boş adım gizli
- `e-hikaye` Malzeme ve üretim (M): Boşken: Metin yoksa kapat
Teslim süresi ya da kesim saati değişirse (bilinmiyorsa da) şu yerler birlikte yazılır: ürün `delivery`, ana sayfa `e-mini/product-details/delivery`, `e-zaman/adimlar/a2–a4/s.text` ve `a3/p.text`, ürün sayfası `e-serit/c4/t/s.text`, `n-neden/grid/p3/p.text` (açıksa), `e-sss/acc/q1/t.text`, Hakkımızda `degerler/kartlar/d2/p.text`, S.S.S. `q_teslim.answer`. Süre yoksa "ürün sayfasında yazar" diyen cümle kalmaz.

## 9. Sayfa şablonları (T4.4)
T4.4 Sayfa şablonları
- Hakkımızda (`page.about`): `sayfa-bas` (H1 = sayfa adı; giriş = ayar `mt_brand_description`); `gorsel` geniş görsel 21:9 KAPALI (`gorsel/gorsel.image` verilirse aç); `neden` = sayfa gövdesi (gerçek hikâye; gövdede başlık etiketi yok, başlık yalnız `neden/h.text`'te, ikisi aynı cümle olmaz) + `neden/h.text`; `degerler`: başlık `<h2>Alışveriş bilgileri</h2>` ve 3 kart başlığı sabit, yalnız `degerler/kartlar/dN/p.text` yazılır; `e-garanti/panel/h.text`, `/p.text`, `cta.label`.
- İletişim (`page.contact`): gövde = kısa giriş; `ilet-form/panel/form.mt_subject_options` (virgüllü konu listesi).
- S.S.S. (`page.faq`): sayfa GÖVDESİ yalnız 1 cümlelik giriştir ("Sık sorulan soruların yanıtları aşağıda."); soru-cevaplar gövdeye YAZILMAZ, yalnız `faq` bölümüne. `faq/<kategori>.title`; `faq/<soru>.question`, `.answer` (`<p>`). Mağazaya uymayan hazır sorunun cevabı `""` (cevabı boş soru basılmaz). Taksit sorusu: gıda ve kozmetikte taksit yok. `sss-yardim/panel/metin/h.text`, `/p.text`, `sss-yardim/panel/buton.label`.
- `404`: `main/title.text`, `main/text.text`, `main/actions/buy.label`.
- Koleksiyon (`collection`): `lander.products` (önce ana ürün); `ozellik/cN/i.icon`, `/m/b.text`, `/m/s.text` (c1–c3 = ana sayfa güven şeridi c1–c3).
- Sepet (`cart`): `cart-section/mt_cart_upsell.enabled`, `.products`, `.heading` (yalnız gerçek tamamlayıcı ürün). Çekmece: `sections/mt-cart-drawer-group.json` → `cart_drawer/upsell.products`, `.heading`.
- Footer (`sections/footer-group.json`): `footer/newsletter/newsletter_text.text`, `utilities/social.instagram_url` ve diğer `*_url` (yalnız gerçek hesap). Header'a dokunma.
