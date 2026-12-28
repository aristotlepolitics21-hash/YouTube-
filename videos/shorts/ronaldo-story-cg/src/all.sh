#!/bin/bash
# all.sh out width spp : render every shot with one worker on all cores (faster than two); existing frames are kept
for s in ${SH:-cv p01 p02 p03 p08 p09 p10 p11 p12 p13 p14 p15 p16 p17 p18 p19 p20 p21 p22 p23 p24 p25 p07 p05 p04 p06}; do /root/bl/bin/python pshots.py $s --out $1 --w $2 --spp $3 --threads 4 2>&1 | grep -E "^DONE|^BUILD|Error:"; done
