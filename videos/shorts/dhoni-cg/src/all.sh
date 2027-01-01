#!/bin/bash
# all.sh out width spp : render every shot, two workers, longest first; existing frames are kept
export PYTHONHASHSEED=0
SH=${SH:-$(python3 -c "from fintable import SHOTS as s, REUSED as r; print(*sorted(set(s) - set(r), key=lambda k: s[k][0]-s[k][1]))")}
printf '%s\n' $SH | xargs -P 2 -I{} bash -c '/root/bl/bin/python $(case {} in f28|f29|f30|f31) echo beckshots.py;; *) echo finshots.py;; esac) {} --out '$1' --w '$2' --spp '$3' --threads 2 2>&1 | grep -E "^DONE|Error:"'
