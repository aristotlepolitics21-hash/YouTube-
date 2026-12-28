#!/bin/bash
# all.sh out width spp : render every shot, two workers, longest first; existing frames are kept
printf '%s\n' ${SH:-z21 z20 z05 z19 z14 z08 z03 z18 z09 z10 z13 z06 z11 z04 z17 z12 z07 z02 z16 z01 z15 cv} | xargs -P 2 -I{} bash -c '/root/bl/bin/python zshots.py {} --out '$1' --w '$2' --spp '$3' --threads 2 2>&1 | grep -E "^DONE|Error:"'
