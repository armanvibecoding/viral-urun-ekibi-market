#!/bin/sh
# izle.sh NAME [frames=8] [interval_s=3]: captures frames while watching an open video and builds a contact sheet:
#   <project>/is/kesfet/kareler/NAME/sayfa.jpg  (NAME: account name, only letters/digits/-)
. "$(dirname "$0")/ortak.sh"
[ -n "$1" ] || { echo "kullanım: izle.sh AD [kare] [aralik_sn]" >&2; exit 2; }
N=${2:-8}; T=${3:-3}; O="$PROJE/is/kesfet/kareler/$1"; mkdir -p "$O"
pencere || exit 1
j=1; while [ $j -le "$N" ]; do
  /usr/sbin/screencapture -x -R"$X,$((Y + 40)),$W,$((H - 80))" "$O/k$(printf %02d $j).png"; sleep "$T"; j=$((j + 1))
done
python3 "$D/pano.py" "$O" "$O/sayfa.jpg"
