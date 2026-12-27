#!/bin/bash
# prev.sh width spp shot:frames ...   (two at a time)
W=$1; S=$2; shift 2
printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'x={}; s=${x%%:*}; f=${x#*:}; rm -rf /root/work/aprev/$s; /root/bl/bin/python ashots.py $s --frames $f --w '$W' --spp '$S' --out /root/work/aprev --threads 2 2>&1 | grep -E "BUILD|DONE|KICK|Error|  File|^[A-Z][a-zA-Z]*:" | tail -8'
