# Claude parçası: Zenit eklentisi

Hattın tamamı burada çalışır: Instagram'da ürün bulma, AliExpress ve Trendyol tarama, Shopify mağaza kurulumu ve site denetimi (3 ajan, 28 mod),
Google Flow'da üretim, ffmpeg ile kurgu, kendiliğinden tutulan hafıza. Eklentinin kendisi `plugins/zenit/` klasöründedir
(katalog `.claude-plugin/marketplace.json` bunu gösterir). Sürüm: 1.0.0. Güncelledikten sonra oturumu yeniden başlat.

## Güncel sürüm nasıl kontrol edilir?

- **Claude Code:** oturum açılışında eklenti sürümü bir satır olarak yazılır ("Eklenti sürümü: X"); `/plugin` listesinde de görünür. Güncel sürüm yukarıda yazandır; eskiyse `/plugin` → Marketplaces → Update (ya da auto-update aç) ve oturumu yeniden başlat. Eski sürümde çözülmüş hatalar geri gelir.
- **claude.ai / ChatGPT zip'i:** zip kendiliğinden GÜNCELLENMEZ. Yeni sürümde Releases'tan yeni zip'i indirip eskisinin yerine elle yükle; yüklediğin dosyanın adındaki sürüm (`-vX.Y.Z`) yukarıdaki sürümle aynı olmalı.

## Hangi yoldan kuracağım?

| Nerede kullanıyorsun? | Ne indir / yaz | Nereye yükle |
|---|---|---|
| **Claude Code** (terminal, önerilen) | ZIP gerekmez: aşağıdaki iki `/plugin` komutu | Claude Code içinde |
| **claude.ai veya Claude uygulaması** | [Releases](https://github.com/armanvibecoding/viral-urun-ekibi-market/releases/latest) → `zenit-CLAUDE-v1.0.0.zip` (açma) | **Customize → Plugins → Add → Upload plugin** |

Claude ZIP'inde tam ana eklenti vardır (5 beceri, ajanlar, kancalar, ortak bilgi). Video efekti (HyperFrames) isteğe bağlı ayrı pakettir: `zenit-media-CLAUDE-v0.1.0.zip`. Ajanlar ve kancalar Cowork ile Claude Code'da çalışır;
claude.ai sohbeti bunları hata vermeden yok sayar (resmî doküman: [claude.com/docs/plugins/build](https://claude.com/docs/plugins/build)).
Bu yüzden hattın tamamı için Claude Code önerilir.

> **Claude'a yüklenecek dosya `zenit-CLAUDE-vX.zip` (~2,5 MB).** Releases → Assets altından indir; GitHub'ın otomatik "Source code" arşivi yanlış dosyadır. Dosya 18 kB gibi küçükse yanlış dosyayı indirmişsin demektir. ZIP'in boyut sınırı resmî dokümanda kişisel hesap için belirtilmemiş; yükleme reddederse
Claude Code yolunu kullan.

## Claude Code kurulumu (3 adım)

1. Claude Code'u kur, `claude` → `/login` ile giriş yap.
2. Eklentiyi kur:
   ```
   /plugin marketplace add armanvibecoding/viral-urun-ekibi-market
   /plugin install zenit@zenit
   ```
   Video efekti (hareketli yazı/geçiş) istiyorsan ek olarak: `/plugin install zenit-media@zenit` (isteğe bağlı; ana eklenti bunsuz da çalışır).
   Güncellemeleri kendiliğinden almak için: `/plugin` → Marketplaces → Enable auto-update.
3. Boş bir klasörde `claude` çalıştır ve yaz: `/zenit:captain`. Lider hafıza klasörünü (`.ekip/`) kurar, eksik araçları kontrol eder ve hedef ülkeni (Türkiye/ABD) sorar.

## Ürün bulma: ilk komut ve beklenti

Kurulumdan sonra boş bir klasörde `claude` aç ve şunu yaz (niş ve pazarı kendine göre değiştir):

```
/zenit:captain Türkiye için ürün bul, niş: ev ve evcil hayvan, kredi harcama
```

- Güncel kurulum: `/plugin marketplace add armanvibecoding/viral-urun-ekibi-market` ve `/plugin install zenit@zenit`. Eski adla (`viral-urun-ekibi`) kurduysan `/plugin` listesinden kaldırıp bunları yeniden çalıştır.
- Ürün kapıları sıkıdır: ithalat ürünü marjı ≥ %50 tutmalı ve satış fiyatı ≥ 900 TL olmalı. 1–5 $'lık ucuz ürünler genelde elenir; bu hata değil kuraldır. Taramadan önce `python3 "<eklenti>/skills/hunter/scripts/urun_skor.py" --esik 2,5` gibi bir komutla tedarik fiyatına göre asgari satış fiyatını görebilirsin.
- Ürün 900 TL üstü satılabilen, yerli ya da pazarda boşluğu olan türden seçilirse SAT çıkma şansı artar. Sıfır SAT çıkarsa captain en yakın 3 adayı ve eşiğe uzaklığı gösterir.
- Meta Reklam Kütüphanesi aracı aktif reklam hesabı ister; hesabın yoksa o kaynak hata verir, AliExpress/Trendyol kaynağı çalışır.
- Takılırsan ekran görüntüsünü ve hata satırını olduğu gibi paylaş. SSH anahtarı olmayan makinede marketplace klonu takılabilir; o durumda `/plugin marketplace add https://github.com/armanvibecoding/viral-urun-ekibi-market.git` dene.

## Gereksinimler

- Claude Pro, Max veya Ultra planı · Google Chrome (Chrome'a "Claude" eklentisini kur, Claude Code'da `/chrome` ile bağla).
- Mac: `brew install ffmpeg` ve `python3 -m pip install --user openpyxl pillow imageio-ffmpeg numpy`.
- Mac + iPhone modu: `/mcp` → computer-use → Enable; Sistem Ayarları'nda Erişilebilirlik ve Ekran Kaydı izni; iPhone Yansıtma'yı bir kez elle aç. Windows'ta iPhone modu yok, tarayıcı modu çalışır.
- Hareketli tasarım (HyperFrames, isteğe bağlı `zenit-media` eklentisi) için yerelde Node 22+ ve Chrome.
- Ölçüm araçları: `ffprobe` (ffmpeg ile gelir), Türkçe harfli görsel yazısı için **Tesseract** (`brew install tesseract tesseract-lang`), görsel yazı kapısı için **RapidOCR** (`core/tools/preflight.py` kurulum komutunu yazar; yoksa kapı `olculemedi` kalır, "geçti" sayılmaz). Eksik Python paketi (numpy, Pillow) betik başında "kurulum eksik: pip install …" mesajı ve çıkış 3 verir.
- **İlk iş:** `python3 plugins/zenit/core/tools/preflight.py hepsi` (eklentiyi kurduysan `${CLAUDE_PLUGIN_ROOT}` yolu) hangi araç ve kapının eksik olduğunu tek listede gösterir; hiçbir şey kurmaz.

### Hesaplar ve maliyet

| Kol | Hesap / oturum | Maliyet |
|---|---|---|
| Ürün avı (`hunter`: AliExpress, Trendyol, Instagram, Meta reklam kaynakları) | Chrome; Instagram/TikTok izlenmesi için giriş gerekebilir (girişsizse `dogrulanamadi-giris` + risk notu) | Ücretsiz; kendi hesabın kısıtlanabilir, risk senin |
| Mağaza (`builder`) | Shopify hesabı (`/mcp` → shopify girişi) | Shopify planın |
| Görsel/başlangıç karesi (`studio`) | ChatGPT hesabı (oturum açık, kendi planın) | Planına bağlı; kota ChatGPT'dedir |
| Video klip (`studio`) | Google Flow hesabı (Omni, kredi) | Kredi harcar; tavanı sen onaylarsın, aşılmaz |
| Seslendirme (`studio` kurgu aşaması, isteğe bağlı) | ElevenLabs hesabı | Planına bağlı; yoksa müziksiz/ses efektli akış |
| Reklam/test | Reklam hesabı ZORUNLU DEĞİL (organik test yolu: `studio/references/olcum-ve-test-plani.md`) | — |

Oturum yoksa ekip girişte durur; senin yerine hesap açmaz, şifre girmez.

### Pazar kapsamı (dürüst not)

`core/knowledge/` ürün kataloğu ağırlıkla ABD pazarı ve Instagram Keşfet taramasından gelir; Türkiye'ye özgü veri sınırlıdır. Türkiye'de çalışıyorsan bu katalogu ilham olarak kullan, karar için Trendyol/Meta TR verisine (`hunter`, kaynak Trendyol) ve ilk 20 üründen sonra kendi satış sonuçlarına güven.

<details>
<summary>Windows kurulumu</summary>

PowerShell'de sırayla `winget install Git.Git`, `winget install Python.Python.3.12`, `winget install Gyan.FFmpeg`,
sonra `py -m pip install --user openpyxl pillow imageio-ffmpeg numpy`. Komutlarda `python3` yerine `py -3` kullanılır
(`python3` yazmak Microsoft Store'u açar). Oturum kancası da `python3`, olmazsa `py -3` dener; betikleri `PYTHONUTF8=1` ile çalıştır. Kurulumdan sonra `setup` becerisini (ya da `python3 plugins/zenit/skills/setup/scripts/env_check.py`) çalıştır: eksik araçları ve çözüm komutunu yazar.
</details>

Depo herkese açıktır; ayrı erişim gerekmez. Kendi çatalını (fork) kuracaksan komuttaki depo adını kendininkiyle değiştir.

## Beceriler, ajanlar ve ortak bilgi

**Beceriler** (`plugins/zenit/skills/`)

| Beceri | Ne yapar |
|---|---|
| `captain` | Ekibin TEK lideri ve tek girişi: işi doğru kola verir, `.ekip/` hafızasını tutar, kollar arası köprü dosyalarını yazar, eksik araçları kontrol eder. |
| `builder` | Mağaza kolu: ürün fotoğrafı + ülkeden ya da ekibin `urun-paketi.json` dosyasından Shopify mağazası (3 aşama: ① Plan = araştırma, teklif, marka, site metinleri; ② Görseller; ③ Site = kurulum ve denetim). Tema paketi yoksa temasız modda çalışır. |
| `hunter` | Ürün avı, tek giriş "ürün bul". Kaynaklar: AliExpress (viral DNA'dan henüz viral olmamış aday + "zaten viral mi" kontrolü), Trendyol (aşağıda), Instagram Reels/Keşfet (viral ürün videolarını izler, ölçütlerle ayıklar, Excel'e kaydeder; Mac: iPhone Yansıtma, her yerde: Chrome) ve Meta Reklam Kütüphanesi (niş niş US/TR/AB kazanan reklam ve ürün taraması; mağaza → AliExpress eşleme). |
| `studio` | Ürün kartı, 30 senaryo, ChatGPT ile başlangıç kareleri, Google Flow ile klip üretimi ve kurgu: klip kalite kontrolü, ekran üstü yazı, efekt, ses normalizasyonu, teslim (aşama 7–9). |
| `hunter` (Trendyol) | Trendyol'da ilgi gören, henüz viral olmamış, ucuz ürünü bulur; net marj, tedarik ve fiyat şeffaflığı riskini hesaplar. Satış senin Shopify mağazanda. |
| `zenit-media` eklentisi (isteğe bağlı): `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use` | Hareketli tasarım katmanı (HeyGen'in açık kaynak HyperFrames paketi, Apache-2.0, değiştirilmeden): HTML'den video, kinetik yazı, geçiş, altyazı, ~450 hazır blok; render yerelde Node 22+ ve Chrome ister. `studio` aşama 8b'de, yüklüyse çağrılır; yoksa ffmpeg yolu. |

**Ajanlar** (`plugins/zenit/agents/`, 3 ajan, 28 mod): `maker` (üreten: `scout`, `story`, `decoder`, `mixer`, `atlas-*`, `muse-*`, `copy-*`, `forge-*`, `architect-*`), `auditor` (denetleyen: `skeptic`, `sentinel-*`, `probe-*`, `shopper-*`, `fixer`, `director`) ve `jury` (kör video ve görsel jürisi: `video`, `image`).
Brief'in ilk satırı `mod: <ad>` olur; ajan o modun dosyasını (`core/modes/<ajan>/<mod>.md`) okur. Her modun kod adı,
Türkçe rolü ve modeli: `plugins/zenit/core/rules/team.md`. Eski adlar için: `core/rules/name-map.tsv`. 1.0.0'de eski beceri adları kaldırıldı (`core/rules/name-map.tsv` `alias=kaldirildi`); yalnız Trendyol avının eski adı bir sürüm daha `hunter`'a (kaynak Trendyol) yönlendirir.

**Ortak bilgi** (`plugins/zenit/core/`): marka skoru, viral DNA, sözlük ve `core/knowledge/` altında ürün kataloğu,
kreatif notlar, fırsat geçmişi, üretim deneyimi, dersler.

### Mağaza kolu nasıl çalışır?

- **Tek giriş:** "mağaza kur" da dahil her iş `captain` ile başlar. Ürün ekipten geldiyse kanıt, rakipler ve onaylı teklif
  `urun-paketi.json` ile mağazaya taşınır; hiçbir şey yeniden sorulmaz. Doğrudan fotoğraf + ülke vermek de yeterlidir.
- **Fiyatın tek kaynağı:** teklif tablosunda `bizim` satırı varsa o; yoksa sabit kural (2'li %10, 3'lü %18).
- **Tema:** mağaza aşaması özel bir tema paketiyle (tam mod) çalışacak biçimde yazıldı; paket bu depoda yok. Paketin yoksa
  **temasız mod** devreye girer: ürün, metin, görsel, sayfalar ve indirim Shopify'a, mağazanın mevcut temasına yazılır; tema
  şablonu yazılmaz ve senden tema istenmez.
- **Shopify bağlantısı:** eklenti Shopify'ın uzak bağlantısını (`.mcp.json`) getirir; ilk kullanımda `/mcp` → shopify ile giriş yaparsın.
- **Video mağazayla aynı sistemde:** altyazı ve kapak mağazanın yazı ailesini ve renklerini kullanır; videoda yalnız mağazanın
  onaylı iddiaları söylenir (kapı: `kurgu_kontrol.py --magaza-paketi`).
- **Model:** lider en güçlü modelle çalışmalı: oturumu `/model fable` ile aç (yoksa opus). En güçlü model yalnız kör jüri, kök neden ve strateji rollerinde
  (`model: fable`; hesabında yoksa o dosyalarda `opus` yaz); hacimli işler `sonnet`, ölçülebilir her şey betik (`core/rules/team.md`).
- Claude görsel üretmez: mağazanın görsel adımında görseller ChatGPT'de üretilip sohbete eklenir.

## Nasıl çalışır?

Tek giriş `captain`dir; işi doğru kola verir ve kollar birbirleriyle dosyayla konuşur:

```mermaid
flowchart LR
    A["Ürün kolu<br/>bul, doğrula, teklif"] -- urun-paketi.json --> B["Mağaza kolu<br/>marka, görsel, metin, Shopify"]
    B -- magaza-paketi.json --> C["Video kolu<br/>senaryo, klip, kurgu"]
    C -- video-paketi.json --> B
    L(("captain")) -.yönetir.-> A
    L -.-> B
    L -.-> C
    H[(".ekip/ hafıza")] -.kaldığın yerden.-> L
```

1. `AliExpress'ten ürün bul` → SAT kararını onayla → ekip `is/NN-urun-adi/urun-paketi.json` yazar (`core/tools/bridge.py urun-yaz`).
2. `Bu ürün için mağaza kur` → mağaza kolu fotoğraf + ülke sormadan başlar, sonunda `is/NN-urun-adi/magaza-paketi.json` verir.
3. `Bu ürüne video yap` → ekip mağaza paketini okur (`bridge.py magaza-oku` → `marka-kilidi.md`): aynı renkler, aynı yazı ailesi,
   yalnız onaylı iddialar, mağaza linki. Teslimde `teslim/video-paketi.json` çıkar (`bridge.py video-yaz`).
4. `pdp-galeri` / `hero` işaretli videolar ürün sayfası galerisine girer; `reklam` işaretliler mağazaya yüklenmez.

Üç dosyanın şeması ve doğrulayıcısı: `plugins/zenit/core/contracts/` (alan tablosu: `interface-contract.md`).
Üretim yapmadan uçtan uca deneme: `python3 tests/repo/contracts_test.py`.

## Kullanım örnekleri

- "Instagram'dan bugün 20 viral ürün bul."
- "Bulduğumuz ürünlerin ortak noktasına göre AliExpress'ten 5 yeni ürün getir."
- "Şu ürün için ABD pazarına 30 video planı yap: <link>"
- "V01–V05'in kliplerini kurgula ve teslim et."
- "Bu ürün için mağaza kur. Ülke: Türkiye." (ürün fotoğrafını ekle)
- "SAT olan ürünü Shopify'a aç, sonra videosunu mağazanın renkleriyle yap."
- "Kurulu mağazayı denetle: hız, arama, erişilebilirlik, satın alma kutusu."
- "Nerede kalmıştık?"

## Hafıza nasıl çalışır?

Her proje klasöründe `.ekip/` vardır: `DURUM.md` (nerede kaldık, sıradaki adım), `KARARLAR.md` (verdiğin kararlar),
`DERSLER.md` (öğrenilen dersler). Oturum açıldığında veya sohbet sıkıştırıldığında bu dosyalar Claude'a otomatik
yeniden okutulur; yeni oturumda kaldığı yerden devam eder. Ürün çıktıları `is/` klasöründedir. Bunlar senin proje klasöründe kalır, eklentiye yazılmaz.

## Kırmızı çizgiler (ekip bunlara uyar)

- Flow kredisi, sipariş, reklam gibi para harcayan her adımdan önce onay ister.
- Şifre girmez; giriş ekranında sana devreder.
- Instagram'da takip, yorum, DM, satın alma yapmaz.
- Başka markaların logosunu videolarda kullanmaz; doğrulayamadığı sayıyı uydurmaz.

## Bilinen sınırlar

- iPhone modu yalnız Mac (macOS 15+, iPhone Yansıtma). Ekran noktaları ilk kullanımda kalibrasyon ister.
- Google Flow arayüzü değişirse otomatik yükleme bozulabilir; o durumda ekip senden tek bir sürükle-bırak ister.
- ChatGPT, kendi tarayıcı eklentisi modunda dosyaları Flow'a yükleyemez; ChatGPT ile video üretiminde bulut tarayıcıda Google girişi gerekir.

Ana sayfa: [../README.md](../README.md) · ChatGPT parçası: [../chatgpt/README.md](install-chatgpt.md)
