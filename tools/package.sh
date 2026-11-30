#!/bin/sh
# Builds the two upload packages with one command (into dist/; not tracked in git, uploaded to GitHub Releases):
#   dist/zenit-CLAUDE-v<version>.zip   Claude: claude.ai / Claude app -> Customize > Plugins > Add > Upload plugin
#                                               (main plugin: .claude-plugin + 5 skills + agents + hooks + core)
#   dist/zenit-media-CLAUDE-v<version>.zip      Optional extra plugin (HyperFrames skills, Apache-2.0); uploaded separately if video effects are wanted
#   dist/zenit-CHATGPT-v<version>.zip  ChatGPT: Plugins -> upload (output of tools/build_chatgpt.sh)
# Usage: SINAV_CIKTI_KOK=<output root of the 7 exams> sh tools/package.sh   (tools/pre_release.sh must exit 0 first; PAKETLE_TASLAK=1 = draft)
# Claude ZIP format (official doc, claude.com/docs/plugins/build): the manifest `.claude-plugin/plugin.json` must be at the ZIP root or
# inside a SINGLE top-level folder; a top-level `bin/` folder blocks installation on claude.ai. We use a single top-level folder (zenit/).
set -e
KOK="$(cd "$(dirname "$0")/.." && pwd)"
E="$KOK/plugins/zenit"
DIST="$KOK/dist"
command -v python3 >/dev/null || { echo "HATA: python3 gerekli"; exit 1; }
command -v zip >/dev/null || { echo "HATA: zip gerekli"; exit 1; }
# 0) Pre-release gate: unit tests + 7 exams (--hepsi) + anonymity must ALL pass or no package is built.
#    Exam output root: SINAV_CIKTI_KOK (+ optionally SINAV_REFERANS_KOK, FFMPEG_DIZIN). For a development draft use PAKETLE_TASLAK=1 (gate skipped, loud warning printed).
if [ "${PAKETLE_TASLAK:-}" = "1" ]; then
  echo "UYARI: TASLAK PAKET — sürüm öncesi kapı (tools/pre_release.sh) ATLANDI; bu zip sürüm DEĞİLDİR."
else
  sh "$KOK/tools/pre_release.sh" || { echo "HATA: sürüm öncesi kapı geçmedi (çıkış $?): paket üretilmedi. Taslak için PAKETLE_TASLAK=1"; exit 1; }
fi
SURUM="$(python3 -I -c 'import json,sys;print(json.load(open(sys.argv[1],encoding="utf-8"))["version"])' "$E/.claude-plugin/plugin.json")"
[ -d "$E/bin" ] && { echo "HATA: eklentide üst düzey bin/ var; claude.ai kurulumu engellenir"; exit 1; }
CLAUDE_ZIP="$DIST/zenit-CLAUDE-v$SURUM.zip"
CHATGPT_ZIP="$DIST/zenit-CHATGPT-v$SURUM.zip"
mkdir -p "$DIST"
rm -f "$CLAUDE_ZIP" "$DIST"/zenit-chatgpt.zip "$DIST"/zenit-CHATGPT-*.zip

# 1) Claude package: plugin folder under a single top-level folder; ONLY runtime files go in. Excludes tests, exam fixtures and junk files
#    (our own tests live under tests/; third-party *_test.py files and their entries in the signature list are also kept out of the ZIP).
STAGE="$(mktemp -d)"; trap 'rm -rf "$STAGE"' EXIT
cp -R "$E" "$STAGE/zenit"
find "$STAGE" \( -name '.DS_Store' -o -name '__pycache__' -o -name '*.pyc' -o -name '.pytest_cache' -o -name '*_test.py' -o -name 'kirma_testi*' \
  -o -name 'break_test.py' -o -name 'test_hikaye.py' \) -prune -exec rm -rf {} +
find "$STAGE" -type d \( -name tests -o -name exams \) -prune -exec rm -rf {} +
( cd "$STAGE" && zip -qr -X "$CLAUDE_ZIP" zenit )
# Verification: manifest in place, no forbidden bin/, no test/exam file leaked
unzip -l "$CLAUDE_ZIP" | grep -q ' zenit/.claude-plugin/plugin.json$' || { echo "HATA: ZIP içinde manifest yok"; exit 1; }
unzip -l "$CLAUDE_ZIP" | grep -q ' zenit/bin/' && { echo "HATA: ZIP içinde bin/ var"; exit 1; }
if unzip -Z1 "$CLAUDE_ZIP" | grep -E '_test\.py|kirma_testi|break_test|(^|/)exams/|(^|/)tests/|\.pytest_cache'; then
  echo "HATA: Claude ZIP'inde test/sınav dosyası var (yukarıdaki satırlar)"; exit 1
fi

# 1b) zenit-media package (optional extra plugin: HyperFrames skills, signed third-party). Same cleanup; the signature list
#     (licenses/hyperframes.sha256, `shasum -c`) is filtered to the files left in the ZIP; the list in the repo is unchanged.
MEDIA="$KOK/plugins/zenit-media"
MEDIA_ZIP=""
if [ -f "$MEDIA/.claude-plugin/plugin.json" ]; then
  MEDIA_SURUM="$(python3 -I -c 'import json,sys;print(json.load(open(sys.argv[1],encoding="utf-8"))["version"])' "$MEDIA/.claude-plugin/plugin.json")"
  MEDIA_ZIP="$DIST/zenit-media-CLAUDE-v$MEDIA_SURUM.zip"
  rm -f "$DIST"/zenit-media-CLAUDE-v*.zip
  STAGE2="$(mktemp -d)"; trap 'rm -rf "$STAGE" "$STAGE2"' EXIT
  cp -R "$MEDIA" "$STAGE2/zenit-media"
  find "$STAGE2" \( -name '.DS_Store' -o -name '__pycache__' -o -name '*.pyc' -o -name '.pytest_cache' -o -name '*_test.py' \) -prune -exec rm -rf {} +
  find "$STAGE2" -type d \( -name tests -o -name exams \) -prune -exec rm -rf {} +
  python3 -I - "$STAGE2/zenit-media" <<'PY'
import os, sys
kok = sys.argv[1]
yol = os.path.join(kok, "licenses", "hyperframes.sha256")
if os.path.isfile(yol):
    satirlar = open(yol, encoding="utf-8").read().splitlines()
    kalan = [s for s in satirlar if os.path.isfile(os.path.join(kok, s.split(None, 1)[1].strip()))]
    open(yol, "w", encoding="utf-8", newline="\n").write("\n".join(kalan) + "\n")
    print("imza listesi: %d -> %d satır (ZIP'e girmeyen test dosyaları çıkarıldı)" % (len(satirlar), len(kalan)))
PY
  ( cd "$STAGE2" && zip -qr -X "$MEDIA_ZIP" zenit-media )
  unzip -l "$MEDIA_ZIP" | grep -q ' zenit-media/.claude-plugin/plugin.json$' || { echo "HATA: zenit-media ZIP içinde manifest yok"; exit 1; }
  if unzip -Z1 "$MEDIA_ZIP" | grep -E '_test\.py|(^|/)exams/|(^|/)tests/|\.pytest_cache'; then
    echo "HATA: zenit-media ZIP'inde test dosyası var (yukarıdaki satırlar)"; exit 1
  fi
fi

# 2) ChatGPT paketi
sh "$KOK/tools/build_chatgpt.sh" >/dev/null
[ -f "$CHATGPT_ZIP" ] || { echo "HATA: ChatGPT ZIP üretilmedi: $CHATGPT_ZIP"; exit 1; }

for z in "$CLAUDE_ZIP" ${MEDIA_ZIP:+"$MEDIA_ZIP"} "$CHATGPT_ZIP"; do
  echo "$(basename "$z") · $(unzip -Z1 "$z" | grep -vc '/$') dosya · $(wc -c < "$z" | tr -d ' ') bayt"
done
