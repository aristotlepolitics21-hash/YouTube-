#!/bin/bash
# prev.sh width spp shot:frames ...   (two at a time)
export PYTHONHASHSEED=0; W=$1; S=$2; shift 2
printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'x={}; s=${x%%:*}; f=${x#*:}; rm -rf /root/work/bagprev/$s; /root/bl/bin/python bagshots.py $s --frames $f --w '$W' --spp '$S' --out /root/work/bagprev --threads 2 2>&1 | grep -E "DONE|Error|  File.*bagshots" | tail -5'
