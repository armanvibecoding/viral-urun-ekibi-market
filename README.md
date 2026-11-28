<p align="center">
  <img src="docs/assets/social-preview.png" alt="Viral Ürün Ekibi" width="720">
</p>

<h1 align="center">Viral Ürün Ekibi</h1>

<p align="center">
  <b>Viral ürünü bul, Shopify mağazanı kur, AI ürün videosunu üret:<br>tek komutla çalışan, Türkçe bir Claude Code ekibi.</b>
</p>

<p align="center">
  <a href="LICENSE"><img alt="Lisans: MIT" src="https://img.shields.io/badge/lisans-MIT-blue"></a>
  <img alt="Sürüm 1.0.0" src="https://img.shields.io/badge/s%C3%BCr%C3%BCm-1.0.0-brightgreen">
  <a href="https://github.com/armanvibecoding/viral-urun-ekibi-market/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/armanvibecoding/viral-urun-ekibi-market/actions/workflows/ci.yml/badge.svg"></a>
  <img alt="Claude Code eklentisi" src="https://img.shields.io/badge/Claude%20Code-eklenti-orange">
</p>

<p align="center">Türkçe · <a href="README.en.md">English</a></p>

**Viral Ürün Ekibi**, Claude Code için tek liderli bir e-ticaret ekibidir (eklenti = beceriler + ajanlar). Instagram'da viral ürünleri bulur,
AliExpress'te henüz patlamamış benzerlerini avlar, Shopify mağazanı kurar, ChatGPT + Google Flow ile ürün videosu üretir ve ffmpeg ile kurgular.
İçinde yüzlerce ürün ve viral video analizinden damıtılmış bir bilgi bankası ve proje başına kendiliğinden tutulan hafıza vardır.

## Hangi paketi indireceğim?

| Hangisini kullanıyorsun? | İndir (Releases) | Nereye yükle | Ayrıntı |
|---|---|---|---|
| **Claude Code** (terminal; önerilen, hattın tamamı) | ZIP gerekmez: `/plugin marketplace add armanvibecoding/viral-urun-ekibi-market` | Claude Code içinde | [docs/install-claude.md](docs/install-claude.md) |
| **claude.ai / Claude uygulaması** | [`viral-urun-ekibi-CLAUDE-v1.0.0.zip`](https://github.com/armanvibecoding/viral-urun-ekibi-market/releases/latest) | Customize → Plugins → Add → **Upload plugin** | [docs/install-claude.md](docs/install-claude.md) |
| **ChatGPT** | [`viral-urun-ekibi-CHATGPT-v1.0.0.zip`](https://github.com/armanvibecoding/viral-urun-ekibi-market/releases/latest) | ChatGPT → **Plugins** → yükle | [docs/install-chatgpt.md](docs/install-chatgpt.md) |
| **Proje** (kurulumsuz; claude.ai ya da ChatGPT Projesi) | [`tools/chatgpt/project-pack/`](tools/chatgpt/project-pack/KURULUM.md) klasörü | Projects → talimat + dosyalar | [tools/chatgpt/project-pack/KURULUM.md](tools/chatgpt/project-pack/KURULUM.md) |

İki ZIP'i karıştırma: **CLAUDE** olan yalnız Claude'a, **CHATGPT** olan yalnız ChatGPT'ye yüklenir. ZIP'ler depoda tutulmaz, her sürümde Releases'a eklenir.

**Kurulum iki satır:** (1) ana eklenti: `/plugin install viral-urun-ekibi@viral-urun-market` · (2) videoya hareketli yazı/efekt istiyorsan ek olarak (isteğe bağlı): `/plugin install viral-media@viral-urun-market` (claude.ai için Releases'taki `viral-media-CLAUDE-v0.1.0.zip`). Ana eklenti ikincisi olmadan da çalışır.

> **Claude'a yüklenecek dosya `viral-urun-ekibi-CLAUDE-vX.zip` (~2,5 MB).** Releases sayfasında "Assets" altından indir; **"Source code" (zip/tar.gz) bağlantısı yanlış dosyadır.** İndirdiğin dosya 18 kB gibi küçükse yanlış dosyadır (doğru dosya yaklaşık 4 MB).

## Ne yapar?

1. **Ürün bulur:** Instagram Reels/Keşfet'te viral ürün videolarını izler, ölçütlerle ayıklar, tabloya yazar.
2. **Fırsat avlar:** viral ürünlerin ortak DNA'sından AliExpress'te henüz viral olmamış adayları bulur, "zaten viral mi" kontrolü yapar, SAT / İZLE / ELE diye sıralar.
3. **Trendyol fırsatı avlar (`hunter`, kaynak Trendyol):** Trendyol'da ilgi gören, henüz viral olmamış ucuz ürünü bulur; net marj ve fiyat şeffaflığı riskini hesaplar.
4. **Mağaza kurar (`builder`):** 3 aşamada: Plan (araştırma, teklif, marka, site metinleri), Görseller, Site (Shopify kurulumu ve denetim). Mağaza kolu rolleri `maker` ve `auditor` ajanlarının modlarıdır; ekip toplam 3 ajan (maker, auditor, jury) ve 28 moddur.
5. **Video üretir:** ürün kartı, 30 senaryo, ChatGPT ile başlangıç kareleri, Google Flow ile klipler, ffmpeg ile kurgu ve teslim.

## Güncel sürüm nasıl kontrol edilir?

Claude Code oturumu açılırken "Eklenti sürümü: X" satırı yazılır (`/plugin` listesinde de görünür); yukarıdaki sürümle aynı değilse `/plugin` → Marketplaces → Update. **claude.ai ve ChatGPT zip'leri kendiliğinden güncellenmez:** yeni sürümde Releases'tan yeni zip'i indirip elle yükle; dosya adındaki `-vX.Y.Z` güncel sürümle aynı olmalı. Ayrıntı: [docs/install-claude.md](docs/install-claude.md#güncel-sürüm-nasıl-kontrol-edilir).

## Kimin için?

- **Kimin için:** Türkiye ya da ABD pazarında e-ticaret/dropshipping kuran, kod bilmeyen girişimci. Bilgisayarında Claude Code kurabilen yeter.
- **Kimin için değil:** hazır kazanç, garanti sonuç ya da şifre/hesap devri arayanlar. Ekip karar önerir, kanıtı gösterir; para harcayan her adım senin onayındır.

## Kutudan çıktığı hâliyle ne ölçülür, ne ölçülmez?

Ekip bir kapıyı ölçemiyorsa "geçti" demez, `olculemedi` yazar. Temiz kurulumda durum:

| Ölçülen (ek kurulum gerekmez) | Ölçülemeyen (ne eksik → ne olur) |
|---|---|
| Video süresi, çözünürlük, ses seviyesi ve müzik girişi, sıçrama, yazı konumu ve okunma süresi (`ffmpeg` + Python) | Türkçe harfli görsel yazısı (İ Ö Ş Ğ Ü Ç): Tesseract yok → `olculemedi`; Latin yazıda yalnız yazı var/yok ve fazla yazı ölçülür, yazım hatası ölçülmez (OCR kırma testi tutmadı) |
| Senaryo kuralları (çeşitlilik, kanca, yasak ifade), ürün avı tabloları, marj ve eşik hesapları | Kör jüri (video ve görsel zevk puanı): pazara uygun ≥ 3 gerçek referans yoksa → "jüri yapılamadı" notuyla teslim |
| Mağaza sözleşmesi ve köprü dosyaları (`urun-paketi.json` vb.) | Mağaza hızı ve erişilebilirlik (Probe): yerel Lighthouse/axe ölçümü yok → `olculemedi` (ölçüm betiği yazılacak) |
| Trendyol avı marj hesabı, Excel çıktısı (`openpyxl` varsa) | Ses kalitesini kulakla yargılama: ses yalnız ölçülür, dinlenmez |
| | HyperFrames render: Node 22+, Chrome ve `hyperframes` CLI yoksa hareketli yazı katmanı çalışmaz (isteğe bağlı `viral-media` eklentisi yoksa yazı ffmpeg ile kalır) |

### Gerekli araçlar (geliştirme makinesinde ölçülen sürümler)

| Araç | Ne için | Ölçülen sürüm | Yoksa |
|---|---|---|---|
| Python 3 | betikler, kapılar | 3.9.6 (betikler 3.8+ ister) | hiçbir kapı koşmaz |
| ffmpeg (+ ffprobe) | kurgu ve ses ölçümü | `imageio_ffmpeg` ikilisi v7.1 (PATH'te sistem ffmpeg'i yok; ffprobe yok → ölçüm `ffmpeg -i` çıktısından) | video kapıları `olculemedi` |
| Pillow · numpy | yazı katmanı, pano, ses | 11.3.0 · 2.0.2 | pano ve kurgu betikleri durur |
| openpyxl | Excel teslimi | bu makinede kurulu değil | Excel dosyası üretilemez |
| OCR sanal ortamı (`rapidocr-onnxruntime`) | görsel yazı kapısı K2 | 1.4.4 · Python 3.12.13 · onnxruntime 1.32.0 · ortam yolu `~/.local/share/viral-urun-ekibi/ocr-venv` | K2 yazı kapısı `olculemedi` |
| Tesseract | Türkçe harf doğrulaması | kurulu değil | TR görsel yazısı `olculemedi` |
| Node.js | HyperFrames, mağaza ölçümü | v22.20.0 (22+ şart) | hareketli yazı katmanı yok |
| `hyperframes` CLI | render | `npx` ile, sürüm sabitlenmedi | render yok |

Sürümler bu makinede ölçüldü; başka makinede farklı olabilir. Kapı eşikleri sürüme göre ayarlanmadı.

### Kurulum kontrolü (tek komut)

```
python3 plugins/viral-urun-ekibi/skills/setup/scripts/env_check.py
```

Windows'ta `python3` yerine `py -3`. Komut işletim sistemini, Python sürümünü ve temel araçları (ffmpeg, ffprobe, Node.js 22+, git) ölçer, eksik her araç için tek satır kurulum komutunu (Mac: `brew`, Windows: `winget`) yazar ve sonucu `.ekip/ortam.json` dosyasına kaydeder (yol ve kişisel veri yok). Çıkış 0 hepsi tamam · 2 eksik var · 3 çalıştırılamadı. Hiçbir şey kurmaz, ağa çıkmaz. Aynı işi `setup` becerisi oturum içinde yapar; `--izin-onerisi` izin listesini yazmadan gösterir. Daha ayrıntılı araç tablosu (OCR, HyperFrames, Lighthouse): `plugins/viral-urun-ekibi/skills/captain/references/kurulum-kontrol.md`. ffmpeg, font ve pazar durumu için ayrıca `python3 plugins/viral-urun-ekibi/skills/studio/scripts/ffaraclar.py`.

**Windows ve Mac aynı davranır:** oturum kancası ve çalıştırılan betikler Python'dur (kabuk betiği yok). Tek istisna `skills/hunter/sources/radar/scripts` altındaki `.sh` ve `.swift` dosyaları: yalnız Mac iPhone Yansıtma modu içindir, Windows'ta o mod zaten yoktur (ürün avı Chrome'da yapılır). Windows'ta betikleri `PYTHONUTF8=1` ile çalıştır (PowerShell: `$env:PYTHONUTF8=1`); aksi halde Türkçe ve ok işaretli çıktı konsolda hata verebilir.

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

Adım adım akış, beceri listesi ve mağaza kolu ayrıntısı: [docs/install-claude.md](docs/install-claude.md).

## Uyarı

Bu bağımsız bir açık kaynak projedir; Instagram, Meta, AliExpress, Shopify, Google, OpenAI ve Anthropic ile bağlantısı ya da onayı yoktur.
Bu servislerin kullanım şartlarına ve yerel mevzuata (reklam, tüketici hukuku, vergi) uymak sana aittir. Ekip karar önerir; satış, gelir
ya da sonuç garantisi vermez. Veri ve gizlilik: [PRIVACY.md](PRIVACY.md).

## Depo yapısı

```
.
├── plugins/viral-urun-ekibi/    Claude eklentisinin kendisi (beceriler, ajanlar, ortak bilgi, kancalar); katalog bunu gösterir
├── tools/                       geliştirici ve yayın araçları: kapılar (ad_check, budget_check, link_check, privacy_check.sh) · paketleme (package.sh, build_chatgpt.sh)
│   └── chatgpt/                 ChatGPT parçası: overlay/ (ChatGPT'ye özel tarifler) · project-pack/ (Proje yolu için yüklenecek dosyalar)
├── tests/                       eklenti dışı testler ve sınav fikstürleri (plugin/ · repo/ · exams/ · builder/)
├── docs/                        install-claude.md · install-chatgpt.md · SARTNAME.md (geliştirici şartnamesi) · tema-sozlesmesi.md (tema sahipleri) · assets/ (görseller)
├── .github/                     CI, issue ve PR şablonları
└── CHANGELOG.md · CONTRIBUTING.md · SECURITY.md · PRIVACY.md · CODE_OF_CONDUCT.md · LICENSE
```

## Katkı, güvenlik, lisans

- **Katkı:** yeni beceri, düzeltme ya da bilgi bankası katkısı Pull Request ile kabul edilir: [CONTRIBUTING.md](CONTRIBUTING.md) ·
  şartname ve sözlük: [docs/SARTNAME.md](docs/SARTNAME.md) · tema sahipleri için: [docs/tema-sozlesmesi.md](docs/tema-sozlesmesi.md) · değişiklik geçmişi: [CHANGELOG.md](CHANGELOG.md).
  PR öncesi `claude plugin validate plugins/viral-urun-ekibi`, `python3 tests/repo/contracts_test.py`, `python3 tools/budget_check.py` ve
  mağaza kolu testleri geçmeli; kişisel bilgi (ad, e-posta, mağaza, hesap, mutlak yol, API anahtarı) içermemeli.
- **Güvenlik açığı:** herkese açık issue açma, [SECURITY.md](SECURITY.md)'deki özel kanalı kullan. Davranış kuralları: [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
- **Lisans:** [MIT](LICENSE), © viral-urun-ekibi contributors.
  İsteğe bağlı `viral-media` eklentisi (HyperFrames becerileri: `hyperframes*`, `media-use`) Apache-2.0 lisanslıdır (© HeyGen, Inc.): [THIRD_PARTY_NOTICES.md](plugins/viral-media/THIRD_PARTY_NOTICES.md).

## Terimler

| Biz böyle yazıyoruz | Anlamı |
|---|---|
| eklenti | Claude Code plugin'i (bu paketin kendisi) |
| beceri | skill: tek bir işi yaptıran yönerge paketi (`skills/<ad>/SKILL.md`) |
| ajan | alt ajan: ekibin üç ajanından biri (`agents/<ad>.md`: maker, auditor, jury); işi mod dosyasıyla (`core/modes/<ajan>/<mod>.md`) belirlenir |
| eklenti kataloğu | marketplace: eklentiyi kurdurduğun depo |
| hedef ülke / pazar | satış yapılan ülke (Türkiye, ABD) |
