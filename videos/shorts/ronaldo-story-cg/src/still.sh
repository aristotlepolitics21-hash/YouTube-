#!/bin/bash
# still.sh out "shot:f1,f2 ..." : low-resolution stills, two shots at a time
printf '%s\n' $2 | xargs -P 3 -I{} bash -c 'x={}; /root/bl/bin/python pshots.py ${x%%:*} --frames ${x##*:} --out '$1' --w 288 --spp 6 --threads 2 2>&1 | grep -vE "INFO|WARN|Saved|Time:|^$|Fra:" | tail -4'
