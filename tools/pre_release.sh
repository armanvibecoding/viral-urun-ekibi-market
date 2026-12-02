#!/bin/sh
# Single pre-release gate: unit tests + 7 exams (--hepsi) + anonymity. No package ships until ALL PASS.
# Usage: sh tools/pre_release.sh [EXAM_OUTPUT_ROOT] [--referans-kok FOLDER]
#   EXAM_OUTPUT_ROOT  output root of the 7 exams laid out as <root>/<feature>/<round>/<case>/ (an env var also works). Missing: exit 2, an unmeasured exam is never green.
#   --referans-kok    folder against which the paths in referanslar.tsv are resolved (env: SINAV_REFERANS_KOK)
#   FFMPEG_DIZIN      folder holding ffmpeg/ffprobe (if not on PATH); the OCR env ~/.local/share/zenit/ocr-venv is used if present.
# Exit: 0 all PASSED, 1 at least one KALDI, 2 usage error (no exam output root), 3 no KALDI but something unmeasured/pending (NOT enough for a release).
# (geri_test.py needs arguments and is not a test on its own: excluded.) A unit-test exit 3 = unmeasured (e.g. missing tool); counted separately in the one-line summary and blocks the release.
KOK="$(cd "$(dirname "$0")/.." && pwd)"
SINAV_KOK="${1:-$SINAV_CIKTI_KOK}"
[ "$#" -gt 0 ] && shift
REF="${SINAV_REFERANS_KOK:-}"
while [ "$#" -gt 0 ]; do case "$1" in --referans-kok) REF="$2"; shift 2;; *) echo "HATA: bilinmeyen bağımsız değişken: $1"; exit 2;; esac; done
[ -n "$FFMPEG_DIZIN" ] && PATH="$FFMPEG_DIZIN:$PATH"
export PATH
if [ -z "$SINAV_KOK" ] || [ ! -d "$SINAV_KOK" ]; then
  echo "SÜRÜM ÖNCESİ: KALDI — sınav çıktı kökü yok (SINAV_CIKTI_KOK ya da ilk bağımsız değişken). 7 sınav koşulmadan sürüm çıkmaz."; exit 2
fi
GECTI=0; KALDI=0; OLCULEMEDI=0; LISTE=""
TMP="$(mktemp)"
find "$KOK" \( -name '*_test.py' -o -name 'break_test.py' -o -name 'test_hikaye.py' \) \
  -not -path '*/dist/*' -not -path '*/node_modules/*' -not -path '*/media-use/*' -not -path '*/hf-templates/*' -not -name 'geri_test.py' | sort > "$TMP"
while read -r T; do
  ( cd "$(dirname "$T")" && python3 "$(basename "$T")" >/dev/null 2>&1 </dev/null ); RC=$?
  case $RC in
    0) GECTI=$((GECTI+1));;
    3) OLCULEMEDI=$((OLCULEMEDI+1)); LISTE="$LISTE\n  olculemedi: ${T#$KOK/}";;
    *) KALDI=$((KALDI+1)); LISTE="$LISTE\n  KALDI(çıkış $RC): ${T#$KOK/}";;
  esac
done < "$TMP"
rm -f "$TMP"
echo "BİRİM TESTLERİ: GEÇTİ $GECTI · KALDI $KALDI · ölçülemedi $OLCULEMEDI"
[ -n "$LISTE" ] && printf "$LISTE\n"
HEPSI_ARG=""; [ -n "$REF" ] && HEPSI_ARG="--referans-kok $REF"
python3 "$KOK/tools/exam_runner.py" --hepsi "$SINAV_KOK" $HEPSI_ARG; SRC=$?
sh "$KOK/tools/privacy_check.sh" >/dev/null 2>&1; ARC=$?
python3 "$KOK/tools/style_check.py" >/dev/null 2>&1; STC=$?
echo "STİL KAPISI: $([ $STC -eq 0 ] && echo GEÇTİ || echo "KALDI (çıkış $STC)")"
echo "ANONİMLİK: $([ $ARC -eq 0 ] && echo GEÇTİ || echo "KALDI (çıkış $ARC)")"
CIKIS=0
[ "$KALDI" -gt 0 ] || [ "$SRC" -eq 1 ] || [ "$SRC" -eq 2 ] || [ "$ARC" -ne 0 ] || [ "$STC" -ne 0 ] && CIKIS=1
if [ "$CIKIS" -eq 0 ] && { [ "$OLCULEMEDI" -gt 0 ] || [ "$SRC" -eq 3 ]; }; then CIKIS=3; fi
case $CIKIS in 0) SONUC="GEÇTİ";; 3) SONUC="TAMAMLANMADI (ölçülemeyen/bekleyen var; sürüm için yeterli değil)";; *) SONUC="KALDI";; esac
echo "SÜRÜM ÖNCESİ: $SONUC · birim ($GECTI/$KALDI/$OLCULEMEDI) · sınav çıkış $SRC · anonimlik çıkış $ARC · çıkış $CIKIS"
exit $CIKIS
