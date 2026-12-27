#!/bin/bash
# all.sh out width spp : render every shot, two workers, longest first; existing frames are kept
printf '%s\n' ${SH:-c17 c18 c05 c10 c07 c04 c01 c02 c12 c13 c08 c14 c03 c06 c09 c16 c11 c15} | xargs -P 2 -I{} bash -c '/root/bl/bin/python cshots.py {} --out '$1' --w '$2' --spp '$3' --threads 2 2>&1 | grep -E "^DONE|Error:"'
