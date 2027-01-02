#!/bin/bash
# grid.sh out columns shots... : labelled sheet of previews
O=$1; C=$2; shift 2; T=$(mktemp -d); i=0; for s in "$@"; do for f in $(ls /root/work/bagprev/$s/*.png); do ffmpeg -v error -y -i $f -vf "scale=216:384,drawtext=text='$s $(basename $f .png)':x=6:y=6:fontsize=20:fontcolor=yellow:box=1:boxcolor=black" $T/$(printf %03d $i).png; i=$((i+1)); done; done
ffmpeg -v error -y -i $T/%03d.png -vf "tile=${C}x$(( (i+C-1)/C ))" -frames:v 1 $O; rm -r $T
