#!/bin/bash
# all.sh out width spp : render every shot, two workers, longest first; existing frames are kept
SH=${SH:-$(python3 -c "from semitable import SHOTS as s; print(*sorted(s, key=lambda k: s[k][0]-s[k][1]))")}
printf '%s\n' $SH | xargs -P 2 -I{} bash -c '/root/bl/bin/python semishots.py {} --out '$1' --w '$2' --spp '$3' --threads 2 2>&1 | grep -E "^DONE|Error:"'
