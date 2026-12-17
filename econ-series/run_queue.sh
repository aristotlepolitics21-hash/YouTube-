#!/bin/bash
# Build episodes in order; each writes to /home/user/videos. Usage: ./run_queue.sh ep06 ep07 ...
cd "$(dirname "$0")"
for ep in "$@"; do
  echo "=== $ep start $(date +%T)" >> queue.log
  python3 make.py $ep all >> $ep.log 2>&1
  echo "=== $ep done $(date +%T) $(tail -1 $ep.log)" >> queue.log
done
