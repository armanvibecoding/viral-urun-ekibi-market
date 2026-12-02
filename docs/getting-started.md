# Başlarken

Zenit'i kurduktan sonra ilk bir saat. Kurulum için önce [install-claude.md](install-claude.md) ya da [install-chatgpt.md](install-chatgpt.md).

## İlk oturum

1. Proje klasöründe Claude Code'u aç.
2. `Zenit'i başlat` ya da `viral ürün bul` yaz. Giriş her zaman `captain`dir; işi doğru kola verir.
3. Ortamı ölç: `python3 plugins/zenit/skills/setup/scripts/env_check.py` (Windows: `py -3`). Eksik araçlar tek satır komutla listelenir.
4. Kaldığın yer `.ekip/DURUM.md` dosyasındadır; yeni oturum onu okuyarak devam eder.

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
| | HyperFrames render: Node 22+, Chrome ve `hyperframes` CLI yoksa hareketli yazı katmanı çalışmaz (isteğe bağlı `zenit-media` eklentisi yoksa yazı ffmpeg ile kalır) |

## Gerekli araçlar (geliştirme makinesinde ölçülen sürümler)

| Araç | Ne için | Ölçülen sürüm | Yoksa |
|---|---|---|---|
| Python 3 | betikler, kapılar | 3.9.6 (betikler 3.8+ ister) | hiçbir kapı koşmaz |
| ffmpeg (+ ffprobe) | kurgu ve ses ölçümü | `imageio_ffmpeg` ikilisi v7.1 (PATH'te sistem ffmpeg'i yok; ffprobe yok → ölçüm `ffmpeg -i` çıktısından) | video kapıları `olculemedi` |
| Pillow · numpy | yazı katmanı, pano, ses | 11.3.0 · 2.0.2 | pano ve kurgu betikleri durur |
| openpyxl | Excel teslimi | bu makinede kurulu değil | Excel dosyası üretilemez |
| OCR sanal ortamı (`rapidocr-onnxruntime`) | görsel yazı kapısı K2 | 1.4.4 · Python 3.12.13 · onnxruntime 1.32.0 · ortam yolu `~/.local/share/zenit/ocr-venv` | K2 yazı kapısı `olculemedi` |
| Tesseract | Türkçe harf doğrulaması | kurulu değil | TR görsel yazısı `olculemedi` |
| Node.js | HyperFrames, mağaza ölçümü | v22.20.0 (22+ şart) | hareketli yazı katmanı yok |
| `hyperframes` CLI | render | `npx` ile, sürüm sabitlenmedi | render yok |

Sürümler bu makinede ölçüldü; başka makinede farklı olabilir. Kapı eşikleri sürüme göre ayarlanmadı.

## Kurulum kontrolü (tek komut)

```
python3 plugins/zenit/skills/setup/scripts/env_check.py
```

Windows'ta `python3` yerine `py -3`. Komut işletim sistemini, Python sürümünü ve temel araçları (ffmpeg, ffprobe, Node.js 22+, git) ölçer, eksik her araç için tek satır kurulum komutunu (Mac: `brew`, Windows: `winget`) yazar ve sonucu `.ekip/ortam.json` dosyasına kaydeder (yol ve kişisel veri yok). Çıkış 0 hepsi tamam · 2 eksik var · 3 çalıştırılamadı. Hiçbir şey kurmaz, ağa çıkmaz. Aynı işi `setup` becerisi oturum içinde yapar; `--izin-onerisi` izin listesini yazmadan gösterir. Daha ayrıntılı araç tablosu (OCR, HyperFrames, Lighthouse): `plugins/zenit/skills/captain/references/kurulum-kontrol.md`. ffmpeg, font ve pazar durumu için ayrıca `python3 plugins/zenit/skills/studio/scripts/ffaraclar.py`.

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

Adım adım akış, beceri listesi ve mağaza kolu ayrıntısı: [docs/install-claude.md](install-claude.md).

## Güncel sürüm nasıl kontrol edilir?

Claude Code oturumu açılırken "Eklenti sürümü: X" satırı yazılır (`/plugin` listesinde de görünür); yukarıdaki sürümle aynı değilse `/plugin` → Marketplaces → Update. **claude.ai ve ChatGPT zip'leri kendiliğinden güncellenmez:** yeni sürümde Releases'tan yeni zip'i indirip elle yükle; dosya adındaki `-vX.Y.Z` güncel sürümle aynı olmalı. Ayrıntı: [docs/install-claude.md](install-claude.md#güncel-sürüm-nasıl-kontrol-edilir).

## Uyarı

Bu bağımsız bir açık kaynak projedir; Instagram, Meta, AliExpress, Shopify, Google, OpenAI ve Anthropic ile bağlantısı ya da onayı yoktur.
Bu servislerin kullanım şartlarına ve yerel mevzuata (reklam, tüketici hukuku, vergi) uymak sana aittir. Ekip karar önerir; satış, gelir
ya da sonuç garantisi vermez. Veri ve gizlilik: [PRIVACY.md](../PRIVACY.md).

## Terimler

| Biz böyle yazıyoruz | Anlamı |
|---|---|
| eklenti | Claude Code plugin'i (bu paketin kendisi) |
| beceri | skill: tek bir işi yaptıran yönerge paketi (`skills/<ad>/SKILL.md`) |
| ajan | alt ajan: ekibin üç ajanından biri (`agents/<ad>.md`: maker, auditor, jury); işi mod dosyasıyla (`core/modes/<ajan>/<mod>.md`) belirlenir |
| eklenti kataloğu | marketplace: eklentiyi kurdurduğun depo |
| hedef ülke / pazar | satış yapılan ülke (Türkiye, ABD) |
