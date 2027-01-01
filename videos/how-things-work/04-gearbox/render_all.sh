#!/bin/bash
# Renders every missing frame: two workers, two threads each. Safe to stop and start again.
cd "$(dirname "$0")"; PY=${PY:-$HOME/blender-venv/bin/python}
run(){ for s in $1; do $PY src/render.py $s --res 720x1280 --spp ${SPP:-8} --threads 2 2>&1 | grep -E "^SHOT|Error:|line "; done; }
run "${A:-s02 s12 s04 s05a s14b s08 s15 s01a s11 s06}" & run "${B:-s09 s13 s10 s05b s07 s16 s01b s03 s14a}" & wait; echo ALLDONE
