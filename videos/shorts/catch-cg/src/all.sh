#!/bin/bash
# all.sh out width spp : render every shot, two workers, longest first; existing frames are kept
printf '%s\n' ${SH:-c24 c21 c15 c05 c01 c02 c12 c06 c07 c23 c20 c18 c03 c04 c11 c08 c14 c10 c19 c09 c17 c13 c22 c16 cv} | xargs -P 2 -I{} bash -c '/root/bl/bin/python catchshots.py {} --out '$1' --w '$2' --spp '$3' --threads 2 2>&1 | grep -E "^DONE|Error:"'
