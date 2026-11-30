#!/bin/sh
# Copies the files to upload to a claude.ai / ChatGPT Project from core/ (single folder, flat structure).
# Usage: sh tools/build_project_pack.sh   (from the repo root)
set -e
KOK="$(cd "$(dirname "$0")/.." && pwd)"
E="$KOK/plugins/zenit"
H="$KOK/tools/chatgpt/project-pack/yuklenecek"
mkdir -p "$H"
rm -f "$H"/*.md
# No folders inside the Project: "../x.md" references become flat names, README becomes "bilgi-rehberi".
# Upload names stay Turkish (KURULUM.md and TALIMAT.md state them); source files have English names: they are mapped back when flattening.
duzle() { sed -e 's#\.\./rules/glossary\.md#sozluk.md#g' -e 's#\.\./\([a-z-]*\.md\)#\1#g' -e 's#`README.md`#`bilgi-rehberi.md`#g' \
  -e 's#product-catalog\.md#urun-katalogu.md#g' -e 's#creative-notes\.md#kreatif-notlar.md#g' -e 's#opportunity-history\.md#firsat-gecmisi.md#g' \
  -e 's#production-notes\.md#uretim-deneyimi.md#g' -e 's#lessons\.md#dersler.md#g' -e 's#brand-score\.md#marka-skoru.md#g' -e 's#glossary\.md#sozluk.md#g' "$1" > "$2"; }
duzle "$E/core/knowledge/README.md" "$H/bilgi-rehberi.md"
# upload name:source path (under core/ from the plugin root)
for ys in urun-katalogu:knowledge/product-catalog kreatif-notlar:knowledge/creative-notes firsat-gecmisi:knowledge/opportunity-history \
          uretim-deneyimi:knowledge/production-notes dersler:knowledge/lessons viral-dna:knowledge/viral-dna marka-skoru:knowledge/brand-score sozluk:rules/glossary; do
  f="${ys%%:*}"; k="${ys#*:}"
  if [ -f "$E/core/$k.md" ]; then duzle "$E/core/$k.md" "$H/$f.md"; else echo "EKSİK (eklenecek): core/$k.md"; fi
done
ADET=$(ls "$H"/*.md | wc -l | tr -d ' ')
BOYUT=$(cat "$H"/*.md | wc -c | tr -d ' ')
echo "dosya: $ADET (sınır 10) · toplam: $BOYUT bayt (sınır 1572864)"
[ "$ADET" -le 10 ] && [ "$BOYUT" -le 1572864 ] || { echo "SINIR AŞILDI"; exit 1; }
