#!/bin/bash
# Renders every missing frame: two workers, two threads each. Safe to stop and start again.
cd "$(dirname "$0")"; PY=${PY:-$HOME/blender-venv/bin/python}
run(){ $PY src/render.py $1 --res 720x1280 --spp 7 --persist --threads 2 2>&1 | grep -E "^SHOT|Error|line"; }
run s01a,s12,s02,s04,s06,s08b,s11b,s13,s09 & run s01b,s07,s03,s05,s08a,s11a,s11c,s14,s10 & wait; echo ALLDONE
