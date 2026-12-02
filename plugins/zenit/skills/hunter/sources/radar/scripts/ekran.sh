#!/bin/sh
# ekran.sh [file]: captures the iPhone Mirroring window, shrinks it to 900 px height (default: $GECICI/ip.png).
# The coordinates in this image are the ones dokun.sh uses.
. "$(dirname "$0")/ortak.sh"
O=${1:-$IP}
pencere || exit 1
/usr/sbin/screencapture -x -R"$X,$Y,$W,$H" "$O" || { echo "HATA: ekran yakalanamadı — Sistem Ayarları > Gizlilik > Ekran Kaydı izni gerekli" >&2; exit 1; }
sips -Z 900 "$O" >/dev/null && echo "$O (pencere=$X,$Y,$W,$H)"
