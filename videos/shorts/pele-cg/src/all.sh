#!/bin/bash
# all.sh out width spp : render every shot, two workers, longest first; existing frames are kept
printf '%s\n' ${SH:-s19 s15 s17 s08 s12 s09 s18 s05 s04 s13 s16 s01 s03 s06 s07 s02 s14 s10 s11} | xargs -P 2 -I{} bash -c '/root/bl/bin/python shots.py {} --out '$1' --w '$2' --spp '$3' --threads 2 2>&1 | grep -E "^DONE|Error:"'
