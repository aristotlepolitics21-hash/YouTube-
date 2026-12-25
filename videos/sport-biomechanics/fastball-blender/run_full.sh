# resumable: renders every missing frame, two workers with disjoint frames
cd /tmp/claude-0/s/110851164536/scratchpad
ALL=$(bl/bin/python -c "import shots;print(','.join(['s03']+[k for k in shots.S if k!='s03']))")
for i in 0 1; do bl/bin/python rs.py $ALL 576 10 work/full $i/2 > work/f$i.log 2>&1 & done; wait; ls work/full | wc -l
