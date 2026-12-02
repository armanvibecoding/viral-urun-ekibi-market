#!/bin/sh
# kalibre.sh: finds the iPhone Mirroring window, takes the first screenshot and writes konum.env (if missing) with defaults.
# There are no fixed screen coordinates: every click/swipe point is computed from the window position on each call.
# The place of the buttons INSIDE the window (back, username, search box) can change with the iPhone model:
# so open ip.png, look, and fix konum.env (CALIBRATION REQUIRED).
. "$(dirname "$0")/ortak.sh"
pencere || exit 1
echo "pencere (mantıksal nokta): x=$X y=$Y genişlik=$W yükseklik=$H"
if [ ! -f "$D/konum.env" ]; then
  cat > "$D/konum.env" <<KON
# coordinates of ip.png (900 px tall). Starting values were measured on a single iPhone: VERIFY on ip.png.
GERI_X=35; GERI_Y=120      # sol üst geri oku
HESAP_X=90; HESAP_Y=751    # Reels videosunda kullanıcı adı
ARAMA_X=190; ARAMA_Y=118   # Ara sekmesinde arama kutusu
KON
  echo "konum.env yazıldı (varsayılan): $D/konum.env"
  echo "KALİBRASYON UYARISI: bu başlangıç koordinatları TEK bir iPhone modelinde ölçüldü. Senin iPhone'un ekran oranı farklıysa tıklamalar yanlış yere gider; ip.png'yi aç, geri oku / kullanıcı adı / arama kutusunu kontrol et, gerekirse konum.env'yi düzelt."
fi
[ -f "$D/klavye" ] || echo us > "$D/klavye"
"$D/ekran.sh" || exit 1
echo "SIRADAKİ: $IP dosyasını aç; geri oku / kullanıcı adı / arama kutusu konum.env'deki noktalarda mı bak, değilse düzelt."
