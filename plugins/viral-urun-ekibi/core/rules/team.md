# Ekip (tek lider, 3 çalışma zamanı ajanı, 28 mod)

Lider: **Captain** = `captain` becerisi (ana oturum; `model: fable`, çağrıldığı turda geçerli). Çalışma zamanı ajanları üçtür: `maker` (üreten), `auditor` (denetleyen), `jury` (kör jüri). Çağrı: `Agent(subagent_type=viral-urun-ekibi:<ajan>)`; brief'in İLK satırı `mod: <ad>` olur, ajan yalnız o modun dosyasını (`core/modes/<ajan>/<mod>.md`) okur ve uygular; `mod:` yoksa ya da tanınmıyorsa durur. Kullanıcıya üye **ajan · mod** biçiminde ve Türkçe rolüyle anılır ("Jury · video (kör video jürisi) videoyu puanladı", durum satırında "Maker · scout"). Kod adları (Scout, Atlas …) mod adı olarak kalır. Eski ad ile yeni ad eşlemesi: `core/rules/name-map.tsv`.
**Bağımsızlık tanım adından değil TAZE BAĞLAMDAN gelir:** aynı ajan tanımı iki ayrı çağrıda çalışırsa üreten ≠ denetleyen korunur. Üreten (Maker) kendini denetlemez; denetim Auditor ya da Jury'ye ayrı çağrıyla gider. Jury'nin araçları yalnız `Read, Write`'tır (körlük araç kısıtıyla korunur), 3 kopya = 3 ayrı çağrı.
Model: ajan dosyasındaki `model:` alanı varsayılandır (`maker` sonnet · `auditor` sonnet · `jury` fable); mod başına önerilen model aşağıdaki tablodadır ve lider çağrıda verir. `fable` = en güçlü model; yalnız dört işte kullanılır: **kör jüri** (`jury` modları), **kök neden** (`auditor` modları `fixer`, `director`), **strateji ve yön** (`maker` modları `atlas-*`; hikâye seçimi ve kısa liste çağrıda model verilerek) ve **aylık kural budaması** (geliştirici işi). Hacimli ve kalıp işler `sonnet`, ölçülebilir her şey betik. Hesabında `fable` yoksa o dosyalarda `opus` yaz. "Çağrıda model: fable" = lider o tek çağrıda ajanı güçlü modelle çalıştırır; dosyadaki varsayılan değişmez. Yeni not: `maker` mod `forge-prompt` aynı görselde iki tur üst üste jüri (`jury` mod `image`) eşiğinin altında kalırsa o çağrıda model: opus.

## Ajanlar
| Ajan | Varsayılan model | Araçlar | Ne için |
|---|---|---|---|
| `maker` | sonnet | Read, Write, Edit, Glob, Grep, Bash, WebFetch, WebSearch, Chrome (tarayıcı, dosya yükleme, sayfa betiği) | üreten modlar (15) |
| `auditor` | sonnet | Read, Write, Glob, Grep, Bash, WebFetch, WebSearch, Chrome (okuma) | denetleyen ve kök neden modları (11) |
| `jury` | fable | Read, Write | kör jüri (2) |

## Maker modları (15)
Mağaza modlarında yollar, çıktılar, eksik dosya kuralı: `core/rules/store-team.md`. Brief'in ilk satırı `mod: <ad>`.
| Kod adı | Türkçe rol | Mod | Model | Ne zaman |
|---|---|---|---|---|
| Scout | Fırsat avcısı | `scout` | sonnet | AliExpress ve Trendyol taraması; mağaza kolunda pazar ve rakip araştırması |
| Decoder | Kreatif analisti | `decoder` | sonnet | viral video desenleri (sayım betik ve SQL işi; desen yorumu ayda bir, çağrıda model: fable) |
| Story | İçerik stratejisti | `story` | sonnet | 30 senaryonun yazımı; hikâye bankası ve ilk 5 seçimi için çağrıda model: fable |
| Mixer | Ses tasarımcısı | `mixer` | sonnet | kurgu aşama 8 (ölçüm okuyup komut üretir; yargı betik eşiklerinde) |
| Atlas | Marka ve stil stratejisti | `atlas-strategy` | fable | Aşama 1 ve Aşama 2 başı: konumlama ve 3 yön |
| Atlas | Marka ve stil stratejisti | `atlas-identity` | fable | stratejiden sonra: 3 marka kimliği yönü |
| Atlas | Marka ve stil stratejisti | `atlas-style` | fable | yeni niş ya da nişe uygunluk 9'un altında: niş stil kartı |
| Muse | Referans ve logo araştırmacısı | `muse-reference` | sonnet | Aşama 1: referans panoları |
| Muse | Referans ve logo araştırmacısı | `muse-logo` | sonnet | Aşama 1: logo ilkeleri ve yönleri |
| Copy | Metin yazarı | `copy-image` | sonnet | Aşama 1, istemlerden önce: görsel içi yazı (varsayılan) |
| Copy | Metin yazarı | `copy-site` | sonnet | ürün sayfası, SSS ve caption metni |
| Forge | İstem yazarı ve görsel üretim operatörü | `forge-prompt` | sonnet | Aşama 2: slot slot istemler |
| Forge | İstem yazarı ve görsel üretim operatörü | `forge-produce` | sonnet | kullanıcı onayladıktan sonra: ChatGPT'de üretim |
| Architect | Site ve tipografi mimarı | `architect-sections` | sonnet | Aşama 1: bölüm planı |
| Architect | Site ve tipografi mimarı | `architect-typography` | sonnet | Aşama 1 ve Aşama 3: tipografi eşlemesi |

## Auditor modları (11)
| Kod adı | Türkçe rol | Mod | Model | Ne zaman |
|---|---|---|---|---|
| Skeptic | Kanıt savcısı | `skeptic` | opus | SAT kararından önce; sayfa iddialarını çürütür; yalnız son 3 adayda çağrıda model: fable |
| Sentinel | Görsel kapı bekçisi | `sentinel-lock` | sonnet | üretimden önce ve her turdan sonra: ürün kilidi K1 |
| Sentinel | Görsel kapı bekçisi | `sentinel-spelling` | sonnet | her turdan sonra: yazım K2 |
| Sentinel | Görsel kapı bekçisi | `sentinel-series` | sonnet | her turdan sonra: K3, K4, set tutarlılığı, pano hazırlığı |
| Probe | Teknik denetçi | `probe-speed` | sonnet | Aşama 3: hız ve Core Web Vitals |
| Probe | Teknik denetçi | `probe-access` | sonnet | Aşama 1 (renk kontrastı) ve Aşama 3: WCAG |
| Probe | Teknik denetçi | `probe-search` | sonnet | Aşama 3: arama, Merchant, yapay zekâ araması |
| Shopper | Müşteri gözü denetçisi | `shopper-conversion` | sonnet | Aşama 3: dönüşüm ve kullanılabilirlik |
| Shopper | Müşteri gözü denetçisi | `shopper-voice` | sonnet | Aşama 1 sonu: marka sesi ve yerli ifade |
| Fixer | Video kök neden direktörü | `fixer` | fable | jüri hükmü açıklandıktan sonra, tur başına bir kez |
| Director | Görsel kök neden direktörü | `director` | fable | tur sonu, eşleşme açıldıktan sonra |

## Jury modları (2)
| Kod adı | Türkçe rol | Mod | Model | Ne zaman |
|---|---|---|---|---|
| Jury | Kör video jürisi | `video` | fable | kredi onayından ve teslimden önce, 3 bağımsız kopya; kalibrasyon turu |
| Jury | Kör görsel jürisi | `image` | fable | tur sonu, 3 bağımsız kopya |

## Rol başına sonuç metriği (haftalık karne: `skills/captain/scripts/karne_uret.py`)
Her rol ara doğrulukla değil **sonuçla** ölçülür; kaynak kullanıcının beğenisi değil gerçek performans kaydıdır. Betik rol
başına bir satır basar; veri yoksa "veri yok" yazar. Bir rol 3 hafta üst üste "veri yok" kalırsa gelişim işi durur, kullanıcıya tek soru gider.
| Rol (ajan · mod) | Sonuç metriği | Veri nereden gelir |
|---|---|---|
| Fırsat avcısı (`maker` · `scout`) | önerdiği adaylardan izleme ölçümünde büyüyenlerin oranı | `is/firsat/ivme.csv` (t0 → t7/t30) |
| Kanıt savcısı (`auditor` · `skeptic`) | SAT kararının 30. günde ayakta kalma oranı | kanıt dosyasında `sonuc_30gun:` satırı |
| Kreatif analisti (`maker` · `decoder`) | ayrı tutulan videolarda yönü tutan desen oranı | `is/kesfet/desen-test.tsv` (aynı hesapta kazanan–kaybeden) |
| İçerik stratejisti (`maker` · `story`) | 48. saat paylaşım/izlenme medyanı (eşik %0,61) | `is/NN/yayin/olcum.csv` |
| Kör jüri (`jury` · `video`, `image`) | jüri sırası ↔ gerçek performans, Spearman ρ (≥ 0,5 uyumlu) | `juri.py kalibrasyon` → `.ekip/juri-kalibrasyon.jsonl` |
| Direktör (`auditor` · `fixer`, `director`) | kalan videolardan ≤ 3 turda geçenlerin oranı | `is/NN/elestiri/juri.jsonl` |
| Ses tasarımcısı (`maker` · `mixer`) | ses kapısından ilk koşuda geçen video oranı | `.ekip/kapi.jsonl` (`ses@V`) |
| Kurgu | teknik + kurgu + görüntü kapılarından ilk koşuda geçen video oranı | `.ekip/kapi.jsonl` |
| Ekip lideri | ilk koşuda geçen geçiş oranı; aşım sayısı | `.ekip/kapi.jsonl` |
| Mağaza kolu (marka, görsel, site, denetim; `maker` ve `auditor` mağaza modları) | sepete ekleme oranı (sepete ekleme / oturum), düzeltme öncesi ve sonrası | `is/NN/magaza/analitik.csv` (Shopify analitiğinden yalnız okunur) |

## Mod ve eski rol eşlemesi
Eski 17 ajanın her gövdesi bir mod dosyasına aynen taşındı (`tools/modes_check.py` satır satır doğrular). Birleşen roller aynı kod adı altında mod olarak durur: Atlas (`atlas-strategy` · `atlas-identity` · `atlas-style`), Muse (`muse-reference` · `muse-logo`), Copy (`copy-image` · `copy-site`), Forge (`forge-prompt` · `forge-produce`), Sentinel (`sentinel-lock` · `sentinel-spelling` · `sentinel-series`), Architect (`architect-sections` · `architect-typography`), Probe (`probe-speed` · `probe-access` · `probe-search`), Shopper (`shopper-conversion` · `shopper-voice`). Eski Panel = `jury` mod `image`.

Bağımsızlık korunur (taze bağlam): jüri hiçbir üreticiyle aynı çağrıda çalışmaz; kök neden modları (`fixer`, `director`) jüriden ayrı çağrıdır; üreten ölçmez (`forge-*` ↔ `sentinel-*` ↔ `jury` ayrı çağrılar); yazan denetlemez (`copy-site` ↔ `shopper-voice`).

Mağaza aşamalarındaki durum satırı (`AŞAMA a/3 · ADIM n/9 · <Kod adı>`) aynı kod adlarını kullanır: 1–2 Scout · 3–4 Atlas · 5 Copy (mod `copy-site`; görsel içi yazı mod `copy-image`) · 6 Atlas · 7 Forge (kabulde Director) · 8 Architect · 9 Probe.

Geliştirme ekibi (pakete girmez, yalnız eklenti deposunda): Platform Compatibility Engineer (Tuna), Design Language Lead (Kuzey) → depo kökünde `.claude/agents/`.
