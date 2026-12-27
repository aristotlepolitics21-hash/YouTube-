#!/bin/bash
# all.sh out width spp : render every shot, two workers, longest first; existing frames are kept
printf '%s\n' ${SH:-a18 a05 a08 a13 a16 a01 a09 a06 a10 a03 a07 a17 a14 a15 a12 a04 a02 a11 cv} | xargs -P 2 -I{} bash -c '/root/bl/bin/python ashots.py {} --out '$1' --w '$2' --spp '$3' --threads 2 2>&1 | grep -E "^DONE|Error:"'
