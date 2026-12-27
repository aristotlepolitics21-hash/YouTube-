#!/bin/bash
# all.sh out width spp : render every shot, two workers, longest first; existing frames are kept
printf '%s\n' ${SH:-cv r21 r08 r12 r20 r16 r10 r13 r17 r07 r05 r06 r04 r02 r19 r03 r01 r11 r09 r18 r14 r15} | xargs -P 2 -I{} bash -c '/root/bl/bin/python rshots.py {} --out '$1' --w '$2' --spp '$3' --threads 2 2>&1 | grep -E "^DONE|^BUILD|Error:"'
