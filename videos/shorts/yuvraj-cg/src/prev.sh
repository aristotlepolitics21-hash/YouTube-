#!/bin/bash
# prev.sh width spp shot:frames ...   (two at a time)
W=$1; S=$2; shift 2
printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'x={}; s=${x%%:*}; f=${x#*:}; rm -rf /root/work/yprev/$s; /root/bl/bin/python yuvshots.py $s --frames $f --w '$W' --spp '$S' --out /root/work/yprev --threads 2 2>&1 | grep -E "BUILD|DONE|KICK|Error|  File|^[A-Z][a-zA-Z]*Error:" | tail -8'
