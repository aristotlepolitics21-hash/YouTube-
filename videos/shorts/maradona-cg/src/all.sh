#!/bin/bash
# all.sh out width spp : render every shot, two workers, longest first; existing frames are kept
printf '%s\n' ${SH:-m04 m19 m13 m06 m18 m07 m16 m12 m08 m17 m03 m15 m09 m05 m14 m01 m10 m02 m11 cv} | xargs -P 2 -I{} bash -c '/root/bl/bin/python mshots.py {} --out '$1' --w '$2' --spp '$3' --threads 2 2>&1 | grep -E "^DONE|Error:"'
