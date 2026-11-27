# Viral Medya (viral-media) — isteğe bağlı ek eklenti

Ana eklenti **Viral Ürün Ekibi** bunsuz çalışır. Bu eklenti yalnızca videoya **hareketli tasarım katmanı** (kinetik yazı, geçiş,
sayaç, UI kartı, altyazı) eklemek istediğinde gerekir. İçeriği HeyGen'in açık kaynak HyperFrames becerileridir
(Apache-2.0, © HeyGen, Inc.), **değiştirilmeden** alınmıştır.

## Kurulum (iki satır)
1. Ana eklenti: `/plugin marketplace add armanvibecoding/viral-urun-ekibi-market` → `/plugin install viral-urun-ekibi@viral-urun-market`
2. Video efekti istiyorsan ek olarak: `/plugin install viral-media@viral-urun-market`

Ön koşul: Node.js 22+ ve Chrome (render yerelde yapılır; `npx hyperframes`). Ana eklentideki `setup` becerisi bunları ölçer ve
viral-media'nın kurulu olup olmadığını "isteğe bağlı" satırı olarak gösterir.

## İçindekiler
| Beceri | İş |
|---|---|
| `hyperframes` | HTML'den video: yazım, kompozisyon, render sözleşmesi |
| `hyperframes-cli` | CLI: kur, kontrol et, kareye bak, önizle, render |
| `hyperframes-registry` | ~450 hazır blok ve bileşen (geçiş, kinetik yazı, grafik, 3B) |
| `media-use` | Müzik, ses efekti, seslendirme, görsel, transkript, renk; HeyGen ya da yerel araçlarla |

Çağrı adları `viral-media:hyperframes` vb. Ana eklentideki `studio` becerisi (aşama 8b) bunları **yüklüyse** kullanır;
yüklü değilse yazı katmanı ffmpeg ile (`hizli_kurgu.py`) kalır ve teslim raporunda "hareketli katman yok" yazılır.

## Lisans
Apache-2.0 (© HeyGen, Inc.): [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), [licenses/APACHE-2.0.txt](licenses/APACHE-2.0.txt).
Her dosyanın SHA-256 imzası `licenses/hyperframes.sha256` içindedir ("değişiklik yok" iddiası buradan sınanır:
`cd plugins/viral-media && shasum -a 256 -c licenses/hyperframes.sha256`). "HyperFrames" ve "HeyGen" adları sahiplerine aittir;
bu eklenti HeyGen tarafından yapılmamış ya da onaylanmamıştır.
