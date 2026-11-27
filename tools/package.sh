#!/bin/sh
# Tek komutla iki yükleme paketi üretir (dist/ altına; git'te tutulmaz, GitHub Releases'a yüklenir):
#   dist/viral-urun-ekibi-CLAUDE-v<sürüm>.zip   Claude: claude.ai / Claude uygulaması → Customize > Plugins > Add > Upload plugin
#                                               (ana eklenti: .claude-plugin + 5 beceri + ajanlar + kancalar + ortak)
#   dist/viral-media-CLAUDE-v<sürüm>.zip        İsteğe bağlı ek eklenti (HyperFrames becerileri, Apache-2.0); video efekti istenirse ayrıca yüklenir
#   dist/viral-urun-ekibi-CHATGPT-v<sürüm>.zip  ChatGPT: Plugins → yükle (tools/build_chatgpt.sh çıktısı)
# Kullanım: SINAV_CIKTI_KOK=<7 sınavın çıktı kökü> sh tools/package.sh   (önce tools/pre_release.sh çıkış 0 şart; PAKETLE_TASLAK=1 taslak)
# Claude ZIP biçimi (resmî doküman, claude.com/docs/plugins/build): manifest `.claude-plugin/plugin.json` ZIP kökünde ya da
# TEK üst klasörün içinde olmalı; üst düzey `bin/` klasörü claude.ai'de kurulumu engeller. Biz tek üst klasör (viral-urun-ekibi/) kullanırız.
set -e
KOK="$(cd "$(dirname "$0")/.." && pwd)"
E="$KOK/plugins/viral-urun-ekibi"
DIST="$KOK/dist"
command -v python3 >/dev/null || { echo "HATA: python3 gerekli"; exit 1; }
command -v zip >/dev/null || { echo "HATA: zip gerekli"; exit 1; }
# 0) Sürüm öncesi kapı (denetim 2026-11-25 #11): birim testleri + 7 sınav (--hepsi) + anonimlik hepsi GEÇMEDEN paket çıkmaz.
#    Sınav çıktı kökü: SINAV_CIKTI_KOK (+ isteğe SINAV_REFERANS_KOK, FFMPEG_DIZIN). Geliştirme taslağı için PAKETLE_TASLAK=1 (kapı atlanır, açık uyarı basılır).
if [ "${PAKETLE_TASLAK:-}" = "1" ]; then
  echo "UYARI: TASLAK PAKET — sürüm öncesi kapı (tools/pre_release.sh) ATLANDI; bu zip sürüm DEĞİLDİR."
else
  sh "$KOK/tools/pre_release.sh" || { echo "HATA: sürüm öncesi kapı geçmedi (çıkış $?): paket üretilmedi. Taslak için PAKETLE_TASLAK=1"; exit 1; }
fi
SURUM="$(python3 -I -c 'import json,sys;print(json.load(open(sys.argv[1],encoding="utf-8"))["version"])' "$E/.claude-plugin/plugin.json")"
[ -d "$E/bin" ] && { echo "HATA: eklentide üst düzey bin/ var; claude.ai kurulumu engellenir"; exit 1; }
CLAUDE_ZIP="$DIST/viral-urun-ekibi-CLAUDE-v$SURUM.zip"
CHATGPT_ZIP="$DIST/viral-urun-ekibi-CHATGPT-v$SURUM.zip"
mkdir -p "$DIST"
rm -f "$CLAUDE_ZIP" "$DIST"/viral-urun-ekibi-chatgpt.zip "$DIST"/viral-urun-ekibi-CHATGPT-*.zip

# 1) Claude paketi: eklenti klasörü tek üst klasör altında; YALNIZ çalışma zamanı dosyası girer. Testler, sınav fikstürleri ve çöp dosyalar
#    (kendi testlerimiz tests/ altındadır; üçüncü taraf *_test.py dosyaları ve imza listesindeki karşılıkları da ZIP'e girmez) hariç.
STAGE="$(mktemp -d)"; trap 'rm -rf "$STAGE"' EXIT
cp -R "$E" "$STAGE/viral-urun-ekibi"
find "$STAGE" \( -name '.DS_Store' -o -name '__pycache__' -o -name '*.pyc' -o -name '.pytest_cache' -o -name '*_test.py' -o -name 'kirma_testi*' \
  -o -name 'break_test.py' -o -name 'test_hikaye.py' \) -prune -exec rm -rf {} +
find "$STAGE" -type d \( -name tests -o -name exams \) -prune -exec rm -rf {} +
( cd "$STAGE" && zip -qr -X "$CLAUDE_ZIP" viral-urun-ekibi )
# Doğrulama: manifest yerinde mi, yasak bin/ yok mu, test/sınav dosyası sızmadı mı
unzip -l "$CLAUDE_ZIP" | grep -q ' viral-urun-ekibi/.claude-plugin/plugin.json$' || { echo "HATA: ZIP içinde manifest yok"; exit 1; }
unzip -l "$CLAUDE_ZIP" | grep -q ' viral-urun-ekibi/bin/' && { echo "HATA: ZIP içinde bin/ var"; exit 1; }
if unzip -Z1 "$CLAUDE_ZIP" | grep -E '_test\.py|kirma_testi|break_test|(^|/)exams/|(^|/)tests/|\.pytest_cache'; then
  echo "HATA: Claude ZIP'inde test/sınav dosyası var (yukarıdaki satırlar)"; exit 1
fi

# 1b) viral-media paketi (isteğe bağlı ek eklenti: HyperFrames becerileri, imzalı üçüncü taraf). Aynı temizlik; imza listesi
#     (licenses/hyperframes.sha256, `shasum -c`) ZIP'te kalan dosyalara göre süzülür, depodaki liste değişmez.
MEDIA="$KOK/plugins/viral-media"
MEDIA_ZIP=""
if [ -f "$MEDIA/.claude-plugin/plugin.json" ]; then
  MEDIA_SURUM="$(python3 -I -c 'import json,sys;print(json.load(open(sys.argv[1],encoding="utf-8"))["version"])' "$MEDIA/.claude-plugin/plugin.json")"
  MEDIA_ZIP="$DIST/viral-media-CLAUDE-v$MEDIA_SURUM.zip"
  rm -f "$DIST"/viral-media-CLAUDE-v*.zip
  STAGE2="$(mktemp -d)"; trap 'rm -rf "$STAGE" "$STAGE2"' EXIT
  cp -R "$MEDIA" "$STAGE2/viral-media"
  find "$STAGE2" \( -name '.DS_Store' -o -name '__pycache__' -o -name '*.pyc' -o -name '.pytest_cache' -o -name '*_test.py' \) -prune -exec rm -rf {} +
  find "$STAGE2" -type d \( -name tests -o -name exams \) -prune -exec rm -rf {} +
  python3 -I - "$STAGE2/viral-media" <<'PY'
import os, sys
kok = sys.argv[1]
yol = os.path.join(kok, "licenses", "hyperframes.sha256")
if os.path.isfile(yol):
    satirlar = open(yol, encoding="utf-8").read().splitlines()
    kalan = [s for s in satirlar if os.path.isfile(os.path.join(kok, s.split(None, 1)[1].strip()))]
    open(yol, "w", encoding="utf-8", newline="\n").write("\n".join(kalan) + "\n")
    print("imza listesi: %d -> %d satır (ZIP'e girmeyen test dosyaları çıkarıldı)" % (len(satirlar), len(kalan)))
PY
  ( cd "$STAGE2" && zip -qr -X "$MEDIA_ZIP" viral-media )
  unzip -l "$MEDIA_ZIP" | grep -q ' viral-media/.claude-plugin/plugin.json$' || { echo "HATA: viral-media ZIP içinde manifest yok"; exit 1; }
  if unzip -Z1 "$MEDIA_ZIP" | grep -E '_test\.py|(^|/)exams/|(^|/)tests/|\.pytest_cache'; then
    echo "HATA: viral-media ZIP'inde test dosyası var (yukarıdaki satırlar)"; exit 1
  fi
fi

# 2) ChatGPT paketi
sh "$KOK/tools/build_chatgpt.sh" >/dev/null
[ -f "$CHATGPT_ZIP" ] || { echo "HATA: ChatGPT ZIP üretilmedi: $CHATGPT_ZIP"; exit 1; }

for z in "$CLAUDE_ZIP" ${MEDIA_ZIP:+"$MEDIA_ZIP"} "$CHATGPT_ZIP"; do
  echo "$(basename "$z") · $(unzip -Z1 "$z" | grep -vc '/$') dosya · $(wc -c < "$z" | tr -d ' ') bayt"
done
