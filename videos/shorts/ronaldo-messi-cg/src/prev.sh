#!/bin/bash
# prev.sh width spp shot:frames ...   (two at a time)
W=$1; S=$2; shift 2
printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'x={}; s=${x%%:*}; f=${x#*:}; rm -rf /root/work/rprev/$s; /root/bl/bin/python rshots.py $s --frames $f --w '$W' --spp '$S' --out /root/work/rprev --threads 2 2>&1 | grep -v WARN | grep -E "BUILD|DONE|KICK|Error|  File|^[A-Z][a-zA-Z]*:" | tail -8'
