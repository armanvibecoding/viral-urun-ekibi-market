# Kurulum kontrolü (ilk oturumda bir kez; sonucu .ekip/DURUM.md'ye "Ortam:" satırı olarak yaz)

Otomatik ölçüm: `setup` becerisi (`skills/setup/scripts/env_check.py`; sonuç `.ekip/ortam.json`, çıkış 0 tamam · 2 eksik · 3 çalıştırılamadı). Aşağıdaki tablo tam liste; betik yalnız temel araçları ölçer. Her satırı ölç, tahmin etme. Eksik olanı kullanıcıya tek listede, kurulum komutuyla bildir.

| Gereksinim | Ölçüm | Eksikse |
|---|---|---|
| İşletim sistemi | `uname -s` (Darwin=Mac) ya da Windows ortamı | — |
| ffmpeg | `ffmpeg -version` ya da `python3 -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())"` | Mac: `brew install ffmpeg` · Windows: `winget install Gyan.FFmpeg` |
| Python 3 | `python3 --version` (Windows: `py --version`) | python.org'dan kur |
| openpyxl (Excel) | `python3 -c "import openpyxl"` | `python3 -m pip install --user openpyxl` |
| Chrome + Claude eklentisi | tarayıcı araçları yanıt veriyor mu | Chrome'a "Claude" eklentisini kur, `/chrome` ile bağla |
| Bilgisayar kontrolü (yalnız Mac iPhone modu) | computer-use araçları var mı | `/mcp` → computer-use → Enable; Erişilebilirlik + Ekran Kaydı izni |
| iPhone Yansıtma (yalnız Mac) | uygulama açılıyor mu | macOS 15+, iPhone aynı Apple hesabında; yoksa "tarayıcı" modu kullanılır |
| Swift derleyici (yalnız Mac iPhone modu) | `swiftc --version` | `xcode-select --install` |
| Shopify bağlantısı (yalnız mağaza kolu) | `/mcp` listesinde `shopify` bağlı mı (eklenti `.mcp.json` ile gelir) | `/mcp` → shopify → giriş; giriş ekranını kullanıcı geçer |
| ffprobe | `ffprobe -version` (ffmpeg ile gelir) | ffmpeg ile birlikte kur; yoksa süre/çözünürlük ölçümü `ffmpeg -i` çıktısından yapılır |
| numpy (ses ve kurgu betikleri) | `python3 -c "import numpy"` | `python3 -m pip install --user numpy` (yoksa betik "kurulum eksik" der, çıkış 3) |
| Tesseract (Türkçe harfli görsel yazısı) | `tesseract --list-langs` (`tur` görünmeli) | Mac: `brew install tesseract tesseract-lang` · yoksa TR görsel yazısı `olculemedi` |
| RapidOCR sanal ortamı (görsel yazı kapısı K2) | `python3 "${CLAUDE_PLUGIN_ROOT}/core/tools/preflight.py" hepsi` | `preflight.py` kurulum komutunu yazar; yoksa K2 `olculemedi` (geçti sayılmaz) |
| ChatGPT / Google Flow / ElevenLabs hesabı | kullanıcı oturumu açık mı (tarayıcı) | Hesap yoksa ilgili kol girişte durur; kullanıcı açar (ekip hesap açmaz, şifre girmez); maliyet: `docs/install-claude.md` "Hesaplar ve maliyet" |
| Pillow ≥ 10 (mağaza görsel betikleri) | `python3 -c "import PIL; print(PIL.__version__)"` | `python3 -m pip install --user "pillow>=10"` |
| Web ölçümü (Lighthouse + axe) | `python3 "${CLAUDE_PLUGIN_ROOT}/core/tools/web_audit.py" kontrol` (Node ≥ 22.19 ve Chrome gerekir) | `web_audit.py kur` (sabit sürüm, ayrı klasör); Chrome yoksa kullanıcıya bildir, ölçüm `olculemedi` kalır |
| Node.js 22+ (hareketli tasarım, HyperFrames) | `node --version` · `npx --version` | nodejs.org'dan LTS (22+) · Mac: `brew install node` · Windows: `winget install OpenJS.NodeJS.LTS` |
| HyperFrames CLI | `npx --no-install hyperframes --version` (paket yoksa hata verir, indirmez) | Kullanıcı onayıyla: `npx hyperframes doctor --json` (ilk çağrı CLI'yi indirir) → `.ok` true olmalı; Chrome eksikse `npx hyperframes browser ensure` |

Windows notu: kancalar ve `.sh` betikleri için Git for Windows (Git Bash) gerekir; Python betikleri doğrudan çalışır.
iPhone modu Windows'ta yoktur; ürün avı Chrome'da instagram.com/reels ile yapılır.
HyperFrames notu: becerileri isteğe bağlı `viral-media` eklentisinde gelir (`viral-media:hyperframes` vb.; ana eklenti bunsuz çalışır); `npx hyperframes skills`,
`skills update` ya da `npx skills add` ÇALIŞTIRILMAZ (kişisel kopya kurar, eklentiyle çakışır). `init` her zaman `--skip-skills` ile.
CLI kullanım sayacı (telemetri) gönderir; kullanıcı isterse `npx hyperframes telemetry disable`. HyperFrames yoksa video yine
çıkar (yazı `hizli_kurgu.py` ile), ama `studio` hareketli katman kuralı karşılanmamış olur → raporda yaz.

## HyperFrames beceri adları (SKILL.md'den taşındı)
**Beceri adları:** HyperFrames becerileri (isteğe bağlı `viral-media` eklentisi, yüklüyse) `viral-media:hyperframes`, `viral-media:hyperframes-cli`,
   `viral-media:hyperframes-registry`, `viral-media:media-use` adıyla çağrılır. Kullanıcının `~/.claude/skills` altında
   aynı adlı kişisel kopyası olabilir (öneksiz `hyperframes`); ekip işinde öneklisini kullan, ajana da öneklisini yaz.
   Becerilerin içindeki `/hyperframes-cli` gibi atıflar = aynı paketteki öneklisi. Lisans: viral-media eklentisinin `THIRD_PARTY_NOTICES.md` dosyası (Apache-2.0).
