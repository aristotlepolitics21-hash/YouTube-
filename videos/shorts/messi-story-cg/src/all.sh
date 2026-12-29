#!/bin/bash
# all.sh out width spp : render every shot with one worker on all cores (faster than two); existing frames are kept
for s in ${SH:-cv m01 m02 m03 m08 m06 m10 m04 m05 m07 m09 m11 m12 m13 m14 m15 m16 m17 m18 m19 m20 m21 m22 m23 m24 m25 m26}; do /root/bl/bin/python mshots.py $s --out $1 --w $2 --spp $3 --threads 4 2>&1 | grep -E "^DONE|^BUILD|Error:|KICK"; done
