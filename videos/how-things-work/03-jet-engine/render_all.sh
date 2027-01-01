#!/bin/bash
# Renders every missing frame: two workers, two threads each. Safe to stop and start again. Dense interior shots use fewer samples.
cd "$(dirname "$0")"; PY=${PY:-$HOME/blender-venv/bin/python}
run(){ for s in $1; do case $s in s02a|s06a|s06b|s07|s08|s10a|s14) n=5;; *) n=7;; esac; $PY src/render.py $s --res 720x1280 --spp $n --threads 2 2>&1 | grep -E "^SHOT|Error:|line "; done; }
run "${A:-s08 s06b s01a s09 s11 s13 s04 s03 s10a s02b}" & run "${B:-s07 s14 s05 s06a s15 s02a s01b s12 s10b}" & wait; echo ALLDONE
