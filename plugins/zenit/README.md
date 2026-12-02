# zenit (eklenti)

Tek liderli Türkçe e-ticaret ekibi: ürün bul → doğrula → teklif → Shopify mağazasını kur → kreatif üret → yayınla. Beş beceri
(`captain`, `hunter`, `studio`, `builder`, `setup`; "Üç İş": ürün bul, kreatif üret, mağaza kur), 3 ajan, 28 mod (kadro: `core/rules/team.md`), kollar arası köprü (`core/contracts/` + `core/tools/bridge.py`) ve ortak bir bilgi bankası içerir.
Tek giriş `captain` becerisidir. Mağaza kolu Shopify bağlantısını (`.mcp.json`) getirir; özel tema paketi yoksa **temasız mod**da
çalışır (ürün, metin ve görseller mağazanın mevcut temasına yazılır). `skills/builder/` mağaza kolunun tek kaynağıdır.
Hareketli tasarım (video efekti) isteğe bağlıdır: HyperFrames becerileri ayrı `zenit-media` eklentisindedir (`/plugin install zenit-media@zenit`);
kurulu değilse yazı katmanı ffmpeg ile kalır.
Kurulum (Claude Code içinde):

```
/plugin marketplace add armanvibecoding/viral-urun-ekibi-market
/plugin install zenit@zenit
```

Başlamak için boş bir klasörde `/zenit:captain` çalıştır.

Her yetenek bir **tarif**tir: `core/playbooks/README.md` (video, seslendirme, Flow, ürün avı, Excel, geri bildirim, limit/devam).

Mağaza kolu (`builder` becerisi) aynı eklentinin içindedir; kollar dosya üzerinden çalışır:
bulunan ürün `urun-paketi.json` olarak mağaza koluna gider, kurulan mağaza `magaza-paketi.json` ile video ekibine döner,
videolar `video-paketi.json` ile mağazaya girer. Sözleşme ve doğrulayıcı: `core/contracts/`, yardımcı betik: `core/tools/bridge.py`.

Kurulum, ön koşullar ve kullanım: deponun `docs/install-claude.md` dosyası. Katkı: `CONTRIBUTING.md`. Lisans: MIT (isteğe bağlı `zenit-media` eklentisi Apache-2.0, © HeyGen, Inc.: kendi `THIRD_PARTY_NOTICES.md` dosyası).

Turkish-language Claude Code plugin for viral product research, AliExpress sourcing, AI product video generation and
ffmpeg editing. See the repository root README for setup.
