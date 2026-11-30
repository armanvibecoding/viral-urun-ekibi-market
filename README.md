> Bir ajana (Claude ya da Codex) bu bağlantıyı ver ve "Zenit'i kur" de: ajan [INSTALL.md](INSTALL.md) dosyasını okuyup kurar. Elle kurulum aşağıda.

# Zenit

Türkçe · [English](README.en.md)

**Zenit: e-ticaret için doğrudan çalışan ekip. Ürünü bulur, kreatifi üretir, mağazayı kurar.**

[![CI](https://github.com/armanvibecoding/viral-urun-ekibi-market/actions/workflows/ci.yml/badge.svg)](https://github.com/armanvibecoding/viral-urun-ekibi-market/actions/workflows/ci.yml)
![Sürüm 1.0.0](https://img.shields.io/badge/s%C3%BCr%C3%BCm-1.0.0-informational)
[![Lisans: MIT](https://img.shields.io/badge/lisans-MIT-informational)](LICENSE)

## Ne yapar

1. **Ürün bulur.** AliExpress, Trendyol, Instagram ve Meta reklamlarında henüz viral olmamış ürünü arar, kanıtla eler, SAT / İZLE / ELE diye sıralar.
2. **Kreatif üretir.** Senaryo, başlangıç kareleri, klipler, ffmpeg kurgusu; her adımda ölçüm kapısı.
3. **Mağaza kurar.** Plan, görseller, site metinleri ve Shopify kurulumu; sonunda site denetimi.

## Kurulum

```
/plugin marketplace add armanvibecoding/viral-urun-ekibi-market
/plugin install zenit@zenit
```

Hareketli yazı ve efekt için isteğe bağlı: `/plugin install zenit-media@zenit`. Kabuktan: `claude plugin marketplace add ...` ve `claude plugin install zenit@zenit`. claude.ai ve ChatGPT için ZIP yolu: [docs/install-claude.md](docs/install-claude.md), [docs/install-chatgpt.md](docs/install-chatgpt.md).

## Hızlı başlangıç

Proje klasöründe Claude Code'u aç ve `viral ürün bul` yaz. Giriş her zaman `captain`dir; işi `hunter`, `studio` ya da `builder`a verir. Kaldığın yer `.ekip/DURUM.md` dosyasındadır.

## Yapı

```
plugins/zenit/        eklenti: beceriler, ajanlar, core, kancalar
plugins/zenit-media/  isteğe bağlı: HyperFrames becerileri
tools/                kapılar ve paketleme
tests/                testler ve sınavlar
docs/                 dokümantasyon
```

## Dokümantasyon

[Dizin](docs/README.md) · [Başlarken](docs/getting-started.md) · [Mimari](docs/architecture.md) · [Kurallar](docs/conventions.md) · [Sürüm hazırlama](docs/releasing.md) · [Eski addan geçiş](docs/MIGRATION.md) · [Katkı](CONTRIBUTING.md) · [Güvenlik](SECURITY.md) · [Gizlilik](PRIVACY.md)

## Durum

Sürüm 1.0.0 (ön sürüm). Değişiklik geçmişi: [CHANGELOG.md](CHANGELOG.md). Bağımsız açık kaynak projedir; Instagram, Meta, AliExpress, Shopify, Google, OpenAI ve Anthropic ile bağlantısı yoktur. Ekip karar önerir, satış ya da sonuç garantisi vermez.

## Lisans

[MIT](LICENSE). İsteğe bağlı `zenit-media` eklentisindeki HyperFrames becerileri Apache-2.0: [THIRD_PARTY_NOTICES.md](plugins/zenit-media/THIRD_PARTY_NOTICES.md).
