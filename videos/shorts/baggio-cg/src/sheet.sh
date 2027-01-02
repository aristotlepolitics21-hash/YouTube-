#!/bin/bash
# sheet.sh out shots...
O=$1; shift; L=(); for s in "$@"; do L+=($(ls /root/work/bagprev/$s/*.png)); done
A=(); for f in "${L[@]}"; do A+=(-i $f); done; n=${#L[@]}
ffmpeg -v error -y "${A[@]}" -filter_complex "$(for i in $(seq 0 $((n-1))); do printf "[$i:v]scale=330:-2,setsar=1[a$i];"; done)$(for i in $(seq 0 $((n-1))); do printf "[a$i]"; done)hstack=inputs=$n" $O
