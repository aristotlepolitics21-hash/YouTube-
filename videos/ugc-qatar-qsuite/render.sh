#!/bin/bash
# renders all frames; safe to re-run (finished frames are skipped)
cd "$(dirname "$0")"; PY=${BLENDER_PYTHON:-python}
for s in s1 s2 s6 s3 s5 s4; do for k in 0 1 2 3; do echo $s $k/4; done; done | xargs -P4 -L1 bash -c "$PY scene.py \$0 build/frames --res 720x1280 --spp 8 --threads 1 --step \$1 >> build/render.log 2>&1"
