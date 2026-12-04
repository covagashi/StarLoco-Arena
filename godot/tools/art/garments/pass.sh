#!/bin/bash
# pass.sh COACH GARMENT[,GARMENT…] — the coach's original posed once with those garments made from it
# (hd_garment.py), each garment with its own body (<g>_body.glb); then per garment the picture of today
# and the new one, composed into $OUT/r/<coach>-<g>-{now,new}.png (sheet.py puts them on pages).
# SKIP_BLENDER=1 renders again from the last pass; KEEP_BODY=1 keeps the bodies (37 MB each).
set -e
source "$(dirname "$0")/common.sh"
c=$1; GS=${2//,/ }; O=$OUT/out/$c
mkdir -p $O $R; cd $G; coach $c
if [ -z "$SKIP_BLENDER" ]; then
  blender -b --python-exit-code 1 -P tools/blender/characters/hd_garment.py -- $hd art/characters/out/$c.glb art/characters/out/${c}_mask.png $O/$c.glb $GS $opts > $O/log.txt 2>&1 || { tail -30 $O/log.txt; exit 1; }
  grep "\[tick\]" $O/log.txt | grep -v "^\[tick\]   " || true
fi
render --coach=$c --hd=$G/art/characters/out/hd/$c.glb --out=$R/now --frame=whole --pieces=$2
for g in $GS; do
  render --coach=$c --hd=$O/${g}_body.glb --out=$R/new/$g --frame=whole --pieces=none --static=$O/$g.glb
  $PY $T/compose.py $R/now/$c/whole $R/$c-$g-now.png $g
  $PY $T/compose.py $R/new/$g/$c/whole $R/$c-$g-new.png ${g}_hd
  [ -n "$KEEP_BODY" ] || rm -f $O/${g}_body.glb
done
