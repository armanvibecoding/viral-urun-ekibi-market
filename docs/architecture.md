# Mimari

Zenit tek eklentidir (`plugins/zenit/`); isteğe bağlı ikinci eklenti `plugins/zenit-media/` yalnız hareketli tasarım becerilerini taşır. Ayrıntılı klasör sözleşmesi: [SARTNAME.md](SARTNAME.md).

## Parçalar

| Parça | Yol | Ne |
|---|---|---|
| 5 beceri | `plugins/zenit/skills/` | `captain` (lider, tek giriş) · `hunter` (ürün avı) · `studio` (video kreatif ve kurgu) · `builder` (Shopify mağaza) · `setup` (ortam) |
| 3 ajan | `plugins/zenit/agents/` | `maker` üretir · `auditor` bağımsız denetler · `jury` kör puanlar; iş **mod** dosyasıyla seçilir (`core/modes/<ajan>/<mod>.md`, toplam 28 mod) |
| core | `plugins/zenit/core/` | `rules/` (anayasa, karakter, ad haritası) · `modes/` · `knowledge/` (bilgi bankası) · `playbooks/` (tarifler) · `contracts/` (köprü dosyası şemaları) · `tools/` (ortak betikler) |
| kancalar | `plugins/zenit/hooks/` | `durum-yukle.py`: oturum başında anayasa + karakter + `.ekip/` durumunu yükler |
| tools | `tools/` | kapılar, paketleme, ChatGPT dönüşümü; eklentiye girmez |
| tests | `tests/` | `builder/`, `plugin/`, `repo/`, `exams/`; eklentiye girmez |

## Veri akışı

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

Kollar birbirleriyle yalnız köprü dosyalarıyla konuşur; şemalar `core/contracts/` altındadır. Kullanıcı verisi eklentiye yazılmaz; çalışma çıktısı kullanıcının proje klasöründe (`.ekip/`, `is/`) durur.

## Kapılar

Her kapı bir betiktir ve `--kendini-sina` ile kırılabildiğini kanıtlar.

| Kapı | Ne denetler |
|---|---|
| `ad_check.py` | ad sistemi: `core/rules/name-map.tsv` tek kaynak, eski adlar hiçbir yerde anılmaz |
| `budget_check.py` | talimat bütçesi (SKILL.md ve ajan boyutu) |
| `link_check.py` | `${CLAUDE_PLUGIN_ROOT}` ve `${CLAUDE_SKILL_DIR}` yolları gerçekten var mı |
| `modes_check.py`, `skills_check.py` | birleşimde eski gövdelerin satır kaybı yok (git geçmişi gerekir) |
| `constitution_check.py` | anayasa dosyası, bütçe, başlıklar, yasak sözcük, kanca çıktısı |
| `rename_check.py` | eski eklenti adı izinli dosyalar dışında geçmez |
| `privacy_check.sh` | kişisel veri, mutlak yol, anahtar yok |

Paket sınırı: Claude ZIP en çok 450 dosya. Yeni belge, test ve kök dosyalar paket dışıdır (`docs/`, `tests/`, `tools/`, kökteki `*.md`).
