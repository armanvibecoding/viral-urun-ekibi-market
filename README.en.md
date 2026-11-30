> Give this link to an agent (Claude or Codex) and say "install Zenit": it reads [INSTALL.md](INSTALL.md) and sets it up. Manual steps below.

# Zenit

[Türkçe](README.md) · English

**Zenit: a direct-working team for e-commerce. It finds the product, makes the creative, builds the store.**

[![CI](https://github.com/armanvibecoding/viral-urun-ekibi-market/actions/workflows/ci.yml/badge.svg)](https://github.com/armanvibecoding/viral-urun-ekibi-market/actions/workflows/ci.yml)
![Version 1.0.0](https://img.shields.io/badge/version-1.0.0-informational)
[![License: MIT](https://img.shields.io/badge/license-MIT-informational)](LICENSE)

## What it does

1. **Finds the product.** Searches AliExpress, Trendyol, Instagram and Meta ads for products that are not viral yet, rejects weak ones with evidence.
2. **Makes the creative.** Scripts, start frames, clips, ffmpeg edit; a measured gate at every step.
3. **Builds the store.** Plan, visuals, site copy and Shopify setup, then a site audit.

## Install

```
/plugin marketplace add armanvibecoding/viral-urun-ekibi-market
/plugin install zenit@zenit
```

Optional motion-design skills: `/plugin install zenit-media@zenit`. From a shell: `claude plugin marketplace add ...` and `claude plugin install zenit@zenit`. ZIP routes for claude.ai and ChatGPT: [docs/install-claude.md](docs/install-claude.md), [docs/install-chatgpt.md](docs/install-chatgpt.md) (Turkish).

## Quick start

Open Claude Code in a project folder and type `find a viral product` (Turkish works best). The entry point is always `captain`; it hands work to `hunter`, `studio` or `builder`. Progress lives in `.ekip/DURUM.md`.

## Layout

```
plugins/zenit/        the plugin: skills, agents, core, hooks
plugins/zenit-media/  optional: HyperFrames skills
tools/                gates and packaging
tests/                tests and exams
docs/                 documentation (Turkish)
```

## Documentation

[Index](docs/README.md) · [Getting started](docs/getting-started.md) · [Architecture](docs/architecture.md) · [Conventions](docs/conventions.md) · [Releasing](docs/releasing.md) · [Migration from the old name](docs/MIGRATION.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Privacy](PRIVACY.md)

## Status

Version 1.0.0 (pre-release). Changes: [CHANGELOG.md](CHANGELOG.md). Independent open-source project, not affiliated with Instagram, Meta, AliExpress, Shopify, Google, OpenAI or Anthropic. The team recommends; it guarantees no sales or results. User-facing text is Turkish; issues and PRs in English are welcome.

## License

[MIT](LICENSE). The optional `zenit-media` plugin ships HyperFrames skills under Apache-2.0: [THIRD_PARTY_NOTICES.md](plugins/zenit-media/THIRD_PARTY_NOTICES.md).
