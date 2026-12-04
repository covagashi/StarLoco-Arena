#!/bin/bash
# sets.sh [SET…] — whole outfits (top, trousers, boots) worn on each coach, today and new:
# $OUT/r/<coach>-set_<set>-{now,new}.png. Default: the demo's two sets (S55b), kepika and sedforme.
set -e
source "$(dirname "$0")/common.sh"
SETS=${*:-kepika sedforme}
cd $G
for c in coach_7000 coach_7001; do
  coach $c
  for set in $SETS; do
    O=$OUT/out/$c/set_$set; mkdir -p $O $R; GS="torso_$set pants_$set boots_$set"
    blender -b --python-exit-code 1 -P tools/blender/characters/hd_garment.py -- $hd art/characters/out/$c.glb art/characters/out/${c}_mask.png $O/$c.glb $GS $opts > $O/log.txt 2>&1 || { tail -20 $O/log.txt; exit 1; }
    st=$(for g in $GS; do printf "%s," $O/$g.glb; done)
    render --coach=$c --hd=$O/$c.glb --out=$R/set_$set --frame=whole --pieces=none --static=${st%,}
    render --coach=$c --hd=$G/art/characters/out/hd/$c.glb --out=$R/set_${set}_now --frame=whole --pieces=${GS// /,}
    $PY $T/compose.py $R/set_$set/$c/whole $R/$c-set_$set-new.png torso_${set}_hd,pants_${set}_hd,boots_${set}_hd
    $PY $T/compose.py $R/set_${set}_now/$c/whole $R/$c-set_$set-now.png ${GS// /,}
    rm -f $O/*_body.glb
  done
done
