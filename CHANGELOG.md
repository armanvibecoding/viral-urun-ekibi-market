# Değişiklik günlüğü

Bu eklenti v1.0.0 ile tek ve temiz bir sürüm olarak yeniden yayınlandı; önceki sürümlerin geçmişi git kayıtlarında kalır.

## [1.0.0] - 2026-11-28

Üç iş: **iyi ürün bul, iyi kreatif üret, iyi mağaza kur.**

### Yapı
- Eklenti: `agents/` (3 ajan: `maker` üretir, `auditor` bağımsız denetler, `jury` kör puanlar; iş **mod** ile seçilir), `skills/` (5 beceri: `captain` lider, `hunter` ürün avı, `studio` video kreatif ve kurgu, `builder` mağaza kurucu, `setup` ortam), `core/` (kurallar, bilgi, tarifler, mod dosyaları, araçlar), `hooks/`.
- Testler, sınavlar ve geliştirici araçları eklentinin dışında (`tests/`, `tools/`, `docs/`); yayın paketinde test yok.
- Ad: **Zenit**. Eski ad `viral-urun-ekibi` (ortam eklentisi `viral-media`); yeniden kurulum gerekir: `/plugin marketplace add armanvibecoding/viral-urun-ekibi-market`, `/plugin install zenit@zenit` (ayrıntı: `docs/MIGRATION.md`). Kullanıcı dizini `~/.local/share/viral-urun-ekibi/` yerine `~/.local/share/zenit/`; eski yol varsa geri uyum için kullanılır.
- HyperFrames ve media-use ayrı, isteğe bağlı `zenit-media` eklentisi.

### Ürün avı (hunter)
- AliExpress, Trendyol, Instagram ve Meta reklam kaynakları tek becerede.
- Kullanıcıya etiket değil açıklama gider: her ürün için "neden güçlü" ve "Google'da viral olmuş mu" cümlesi zorunlu.
- Türkiye ithalatı için marj eşik tablosu (gümrük, KDV, paket başı beyanname).

### Mağaza kurucu (builder)
- Tema bölüm bildirimi `core/tools/theme_manifest.py` ile temadan üretilir; görsel yuvaları `[ai-gorsel: rol | oran | px]` etiketinden okunur.
- Yeni tema (`Master-Tema-v2`) sabitlenir; tema sözleşmesi `docs/theme-contract.md`.
- Shopify MCP yokken yönetici arayüzü yolu (`yonetici-arayuzu-yolu.md`); varyant görseli ve site denetimi (QA) kontrolleri.

### Taşınabilirlik
- Çalışma anayasası her oturumda kancayla yüklenir; `setup` becerisi ortamı denetler (Windows ve Mac).
- Kapılar betikte: ad, bütçe, bağlantı, mod, beceri, anayasa, gizlilik; CI matrisi macOS, Windows, Ubuntu.
- Sınırlar: model davranışı kopyalanamaz; Windows'ta yerel doğrulama yapılmadı (CI ilk koşuda görülür).
