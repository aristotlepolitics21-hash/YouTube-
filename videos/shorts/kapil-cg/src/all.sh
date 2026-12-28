#!/bin/bash
# all.sh out width spp : render every shot, two workers, longest first; existing frames are kept
printf '%s\n' ${SH:-k24 k19 k14 k05 k04 k08 k07 k18 k01 k06 k02 k09 k23 k15 k03 k13 k22 k20 k21 k11 k10 k17 k16 k12 cv} | xargs -P 2 -I{} bash -c '/root/bl/bin/python kshots.py {} --out '$1' --w '$2' --spp '$3' --threads 2 2>&1 | grep -E "^DONE|Error:"'
