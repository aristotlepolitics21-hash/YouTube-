cd /tmp/claude-0/s/110851164536/scratchpad
ALL=$(wh/bin/python -c "import json;print(','.join(json.load(open('work/extra.json'))))")
for i in 0 1; do bl/bin/python rs.py $ALL 576 10 work/full @work/extra.json:$i/2 > work/x$i.log 2>&1 & done; wait; ls work/full | wc -l
