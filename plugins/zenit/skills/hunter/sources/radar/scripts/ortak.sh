# ortak.sh - shared part of the other iPhone scripts (not run directly; loaded with `. ortak.sh`).
# D = tool folder (where kur.sh copies), PROJE = the user's project folder, GECICI = temp files.
D=$(cd "$(dirname "$0")" && pwd)
PROJE=${CLAUDE_PROJECT_DIR:-$PWD}
GECICI=${KESFET_GECICI:-${TMPDIR:-/tmp}/kesfet}
mkdir -p "$GECICI"
IP="$GECICI/ip.png"
# Calibration values (written by kalibre.sh). Defaults if missing - always verify with a screenshot.
GERI_X=35; GERI_Y=120; HESAP_X=90; HESAP_Y=751; ARAMA_X=190; ARAMA_Y=118
[ -f "$D/konum.env" ] && . "$D/konum.env"

# pencere: logical position of the iPhone Mirroring window -> X Y W H variables. Returns 1 if not found.
pencere() {
  for ad in "iPhone Mirroring" "iPhone Yansıtma"; do
    B=$(osascript -e "tell application \"System Events\" to tell process \"$ad\" to get {position, size} of window 1" 2>/dev/null | tr -d ' ')
    [ -n "$B" ] && break
  done
  [ -n "$B" ] || { echo "HATA: iPhone Yansıtma penceresi bulunamadı (uygulama açık mı, iPhone kilitli/kullanımda mı?)" >&2; return 1; }
  X=$(echo "$B" | cut -d, -f1); Y=$(echo "$B" | cut -d, -f2); W=$(echo "$B" | cut -d, -f3); H=$(echo "$B" | cut -d, -f4)
}

# onde: returns 0 if the iPhone window is in front
onde() {
  for ad in "iPhone Mirroring" "iPhone Yansıtma"; do
    [ "$(osascript -e "tell application \"System Events\" to tell process \"$ad\" to get frontmost" 2>/dev/null)" = true ] && return 0
  done
  return 1
}

one_getir() { open -a "iPhone Mirroring" 2>/dev/null || open -a "iPhone Yansıtma" 2>/dev/null; sleep 1; }
