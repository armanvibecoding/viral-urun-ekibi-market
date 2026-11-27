# ChatGPT parçası: Viral Ürün Ekibi

Aynı ekibin ChatGPT sürümü: 9 beceri (5 iş akışı + 3 ekip rolü + bilgi bankası). Mağaza kolu tam çalışır (görsel üretimi sohbette,
Shopify ChatGPT'nin kendi bağlantısıyla, Çalışma modu şart). Betikler kod yorumlayıcıda koşar. Sürüm: 0.5.0.

## Hangi yoldan kuracağım?

| Ne istiyorsun? | Ne indir | Nereye yükle |
|---|---|---|
| **ChatGPT plugin** (önerilen) | [Releases](https://github.com/armanvibecoding/viral-urun-ekibi-market/releases/latest) → `viral-urun-ekibi-CHATGPT-v0.5.0.zip` (açma) | ChatGPT → **Plugins** → yükleme seçeneği |
| **Proje** (plugin yoksa; claude.ai'de de olur) | bu klasördeki [`proje-paketi/`](../tools/chatgpt/project-pack/KURULUM.md) | ChatGPT ya da claude.ai → **Projects** |

> **Güncelleme:** ChatGPT zip'i kendiliğinden güncellenmez. Yeni sürümde Releases'tan yeni zip'i indirip elle yükle; dosya adındaki `-vX.Y.Z` güncel sürümle aynı olmalı (Claude Code'da sürüm oturum açılışında yazılır).

## Plugin kurulumu (3 adım)

1. `viral-urun-ekibi-CHATGPT-v0.5.0.zip` dosyasını Releases'tan indir. ZIP'i açma.
2. ChatGPT → **Plugins** → yükleme seçeneği. İş alanında: yönetici konsolu → **Plugins** → **Add** → **Upload plugin**. Seçenek yoksa
   **Plugins → Skills → Create → Upload** ile ZIP'in içindeki `skills/` altındaki klasörleri tek tek yükle (önce `ekip-bilgi` ve `captain`).
   Kişisel hesapta hangi planın gerektiği belgelerde net değil.
3. Yeni sohbette yaz: `Ekibi başlat. Pazarım Türkiye.` Her cevabın sonunda DURUM bloğu çıkar; yeni sohbete geçerken onu yapıştır.

Plugin yüklenemezse Proje yolu (`proje-paketi/KURULUM.md`, 10 dakika) aynı bilgi bankasıyla çalışır.

## ChatGPT'de çalışmayan ya da senin yapman gereken adımlar

| Adım | Durum | Ne yapacaksın |
|---|---|---|
| Instagram'da gezinme, AliExpress/Meta Reklam Kütüphanesi tarama | Tarayıcı otomasyonu yok | Sayfayı sen açar, ekran görüntüsü ya da sayfa metnini sohbete yüklersin |
| iPhone Yansıtma modu | Yok | Kullanılamaz; ekran görüntüsü yükle |
| Google Flow ile klip üretimi | Otomatik yükleme yok | Ekip prompt verir, Flow'da sen üretirsin; klipleri sohbete yüklersin |
| ffmpeg kurgusu | Kod yorumlayıcıda | Klipleri yükle; ffmpeg'i kullanmadan önce `ffmpeg -version` ile ölçtür |
| Alt ajanlar, oturum kancası, otomatik `.ekip/` hafızası | Yok | Hafıza DURUM bloğu + DEVAM KARTI ile taşınır |
| Hareketli tasarım (HyperFrames, `viral-media` eklentisi) | Pakette yok | Yerel Node 22+ ve Chrome ister; Claude Code parçasını kullan |
| Shopify bağlantısı | ChatGPT'nin kendi bağlantısı | Çalışma modunda bağla; `.mcp.json` pakete girmez |

Tam liste `captain` becerisinin başındadır. Tam hat (otomatik gezinme, 3 ajan ve 28 mod, hafıza) için [Claude parçası](install-claude.md).

## ZIP'i kendin üretmek

ZIP depoda tutulmaz; her sürümde Releases'a yüklenir. Kendin üretmek için (depo kökünden):

```sh
sh tools/package.sh              # iki ZIP birden: dist/viral-urun-ekibi-CLAUDE-v<sürüm>.zip ve ...-CHATGPT-v<sürüm>.zip
sh tools/build_chatgpt.sh   # yalnız ChatGPT ZIP'i
sh tools/build_project_pack.sh     # proje-paketi/yuklenecek/ dosyalarını bilgi bankasından yeniden üretir
```

`proje-paketi/yuklenecek/` bilgi bankasının (`plugins/viral-urun-ekibi/core/`) üretilmiş kopyasıdır; elle düzenleme, betikle yeniden üret.

Ana sayfa: [../README.md](../README.md)

## Tarifler (betiksiz)
ChatGPT betik çalıştıramaz; paketin `skills/ekip-bilgi/references/chatgpt/playbooks/` klasörü her tarifin **betiksiz** sürümünü içerir: adım adım talimat, ölçülebilir kalite çıtası, kanca/sahne/pazar özeti (kanıt numaralı, `summary-hook-scene-market.md`), hazır görsel/video istemleri (`production-prompts.md`) ve her tarifte "kendi çıktını 10 maddeyle denetle" listesi. Video tarifleri (01, 02, 03, 10) önce **ön-üretim kartı** ister. Render ve ölçüm betikleri (HyperFrames, ffmpeg kapıları) ChatGPT'de yoktur: montajı kullanıcı CapCut/InShot'ta çizelgeyle yapar; hareketli katman eklentinin yerel kurulumunda üretilir.
