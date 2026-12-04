# common.sh — sourced by pass.sh and sets.sh: where things are, and the coach's original and options
G=$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)            # godot/
T=$G/tools/art/garments
OUT=${PIPPOP_TEMP:-$HOME/codigo/temp}/garments                       # throwaway: never in git
R=$OUT/r; PY=/usr/bin/python3
HDDIR=${PIPPOP_MESHY_HD:-$G/art/characters/originals/hd}
render() { gamescope --backend headless -W 1280 -H 720 -- godot --path "$G" -s tools/art/coach_portrait_hd.gd -- "$@" 2>&1 | grep "coach_portrait\] coach" || true; }
coach() {   # coach <coach>: sets hd (its full original) and opts (its figures.json opts)
  local src; src=$($PY -c "import json;f=json.load(open('$G/art/characters/figures.json'))['figures']['$1'];print(f['hd_src']);print(' '.join('--%s=%s'%kv for kv in f['opts'].items()))")
  hd=$HDDIR/$(echo "$src" | head -1).glb; opts=$(echo "$src" | tail -1)
}
