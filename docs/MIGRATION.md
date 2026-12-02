# Eski addan Zenit'e geçiş

Eklentinin eski adı `viral-urun-ekibi`, isteğe bağlı ortam eklentisinin eski adı `viral-media` idi. Sürüm numarası değişmedi (1.0.0); yalnız ad değişti. Ad değişince Claude Code eklentiyi başka bir eklenti sayar: yeniden kurulum gerekir.

## Ad haritası

| Eski | Yeni |
|---|---|
| eklenti `viral-urun-ekibi` | `zenit` |
| ortam eklentisi `viral-media` | `zenit-media` |
| katalog `viral-urun-market` | `zenit` |
| ajan çağrısı `viral-urun-ekibi:maker` (auditor, jury) | `zenit:maker` (auditor, jury) |
| beceri çağrısı `viral-urun-ekibi:captain` vb. | `zenit:captain` vb. |
| `viral-urun-ekibi-CLAUDE-vX.zip` | `zenit-CLAUDE-vX.zip` |
| `viral-urun-ekibi-CHATGPT-vX.zip` | `zenit-CHATGPT-vX.zip` |
| `viral-media-CLAUDE-vX.zip` | `zenit-media-CLAUDE-vX.zip` |
| `~/.local/share/viral-urun-ekibi/` | `~/.local/share/zenit/` |
| `~/.config/viral-urun-ekibi/` | `~/.config/zenit/` |

Kod adları (Captain, Hunter, Studio, Builder, Setup; maker, auditor, jury) aynı kaldı. GitHub deposunun adı şimdilik aynı; kurulum komutundaki `owner/repo` kısmı depo adına bağlıdır.

## Adımlar

1. Eskiyi kaldır: `/plugin uninstall viral-urun-ekibi@viral-urun-market` (ve varsa `viral-media`), sonra `/plugin marketplace remove viral-urun-market`.
2. Yeniyi ekle:
   ```
   /plugin marketplace add armanvibecoding/viral-urun-ekibi-market
   /plugin install zenit@zenit
   ```
   İsteğe bağlı: `/plugin install zenit-media@zenit`.
3. Oturumu yeniden başlat ya da `/reload-plugins` çalıştır.
4. Proje klasörlerindeki `.ekip/` ve `is/` dosyaları değişmez; yeni oturum onları aynen okur.

## Kullanıcı dizini

Kodda geriye uyum vardır: `~/.local/share/zenit/...` yoksa ve eski yol varsa eski yol kullanılır (OCR, Excel ve web ölçüm ortamları). Taşımak istersen klasörü yeniden adlandır: `mv ~/.local/share/viral-urun-ekibi ~/.local/share/zenit`. Kişisel kara liste için aynı kural: `~/.config/zenit/yasak.txt` yoksa eski klasör okunur.
