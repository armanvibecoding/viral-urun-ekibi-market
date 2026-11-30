#!/bin/sh
# Searches for traces that reveal who prepared the package. Prints file:line and exits 1 on a match; exits 0 if clean.
# The blacklist is NOT in the repo; it lives on the preparer's machine (the list itself would reveal identity):
#   ${YASAK_DOSYASI:-$HOME/.config/zenit/yasak.txt}   - one ERE pattern per line (case-insensitive)
#   ${IZIN_DOSYASI:-$HOME/.config/zenit/myshopify-izin.txt} - allowed other store subdomains (a|b|c)
# Usage: sh tools/privacy_check.sh [folder]   (default: the whole repo, .git excluded)
# Third-party (HyperFrames, Apache-2.0) files are exempt from the blacklist ONLY while they match their signatures:
#   plugins/zenit-media/licenses/hyperframes.sha256 (paths relative to the plugin root). A changed or missing file
#   counts as a violation; a new file not in the list is not exempt. After an intentional change, regenerate the signature:
#   cd plugins/zenit-media && find skills/hyperframes skills/hyperframes-cli skills/hyperframes-registry skills/media-use \
#     -type f | LC_ALL=C sort | xargs shasum -a 256 > licenses/hyperframes.sha256
# Second exemption (our own file, by content signature): tools/privacy-exempt.sha256, line: "<sha256>  <file name>".
#   Only a file whose name is listed AND whose content is byte-identical to that signature is exempt (path does not matter:
#   source, generated copy, dist). If the file changes the exemption drops by itself and the file is scanned normally.
#   Today's only entry: the store arm's theme setting dictionary (ayar-sozlugu.json); theme setting KEYS (English keys with a platform suffix)
#   come from the theme and cannot be renamed. Before adding an entry, scan the file against every blacklist pattern one by one:
#   any match other than a false alarm denies the exemption. Signature: shasum -a 256 <file> (reduce the output path to the file name).
KOK="$(cd "$(dirname "$0")/.." && pwd)"
HEDEF="${1:-$KOK}"
YASAK_DOSYASI="${YASAK_DOSYASI:-$HOME/.config/zenit/yasak.txt}"
IZIN_DOSYASI="${IZIN_DOSYASI:-$HOME/.config/zenit/myshopify-izin.txt}"
OLD_CONFIG="$HOME/.config/viral-urun-"ekibi
# legacy pre-rename config dir: used only when the new one does not have the file yet
[ -e "$YASAK_DOSYASI" ] || [ ! -e "$OLD_CONFIG/yasak.txt" ] || YASAK_DOSYASI="$OLD_CONFIG/yasak.txt"
[ -e "$IZIN_DOSYASI" ] || [ ! -e "$OLD_CONFIG/myshopify-izin.txt" ] || IZIN_DOSYASI="$OLD_CONFIG/myshopify-izin.txt"
if [ ! -s "$YASAK_DOSYASI" ]; then
  echo "HATA: kara liste yok: $YASAK_DOSYASI (kendi adın, e-postan, mağaza/proje adların — satır başına bir desen)"; exit 2
fi
IZIN="$(cat "$IZIN_DOSYASI" 2>/dev/null)"; [ -z "$IZIN" ] && IZIN='^$'
TMP="$(mktemp)"; MUAF="$(mktemp)"
EKLENTI="$KOK/plugins/zenit-media"; IMZA="$EKLENTI/licenses/hyperframes.sha256"
if [ -f "$IMZA" ]; then
  if command -v shasum >/dev/null; then SHA="shasum -a 256"; else SHA="sha256sum"; fi
  # A non-matching line = violation; the absolute path of a matching file goes to the exempt list.
  ( cd "$EKLENTI" && $SHA -c "$IMZA" 2>/dev/null ) | while IFS= read -r satir; do
    yol="${satir%: *}"; durum="${satir##*: }"
    if [ "$durum" = "OK" ]; then echo "$EKLENTI/$yol:" >> "$MUAF"; else echo "[üçüncü-taraf] imza tutmuyor ($durum): $yol"; fi
  done > "$TMP.ut"
fi
MUAF2="$KOK/tools/privacy-exempt.sha256"
if [ -f "$MUAF2" ]; then
  command -v shasum >/dev/null && SHA2="shasum -a 256" || SHA2="sha256sum"
  grep -v '^#' "$MUAF2" | while read -r imza ad; do
    [ -z "$ad" ] && continue
    find "$HEDEF" -name "$ad" -type f -not -path '*/.git/*' 2>/dev/null | while IFS= read -r f; do
      [ "$($SHA2 "$f" | awk '{print $1}')" = "$imza" ] && echo "$f:" >> "$MUAF"
    done
  done
fi
muaf_sil() { if [ -s "$MUAF" ]; then awk 'NR==FNR{m[++n]=$0;next}{for(i=1;i<=n;i++) if(index($0,m[i])==1) next; print}' "$MUAF" -; else cat; fi; }
while IFS= read -r desen; do
  [ -z "$desen" ] && continue
  grep -rnIiE --exclude-dir=.git -- "$desen" "$HEDEF" 2>/dev/null | muaf_sil | awk '{print "[eşleşme] " $0}'
done < "$YASAK_DOSYASI" > "$TMP"
[ -f "$TMP.ut" ] && cat "$TMP.ut" >> "$TMP"; rm -f "$TMP.ut" "$MUAF"
grep -rnIoiE --exclude-dir=.git -- '[a-z0-9-]+\.myshopify\.com' "$HEDEF" 2>/dev/null \
  | grep -viE "(^|:)($IZIN)\.myshopify\.com" | awk '{print "[myshopify] " $0}' >> "$TMP"
if [ -s "$TMP" ]; then
  cat "$TMP"; echo "---"; echo "ANONİMLİK İHLALİ: $(wc -l < "$TMP" | tr -d ' ') satır"; rm -f "$TMP"; exit 1
fi
rm -f "$TMP"; echo "temiz: $HEDEF"; exit 0
