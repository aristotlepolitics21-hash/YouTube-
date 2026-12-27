cd ~/pl; for s in s7 s4 s5 s6 s2 s3 s1; do echo "$s 0"; echo "$s 1"; done | xargs -P4 -L1 sh -c 'for k in 1 2 3; do nice -n 5 ~/bv/bin/python shots.py $0 960 540 6 /root/pl/fr $1 2 1 >> fr_$0_$1.log 2>&1 && break; done'
ls fr/*.jpg | grep -v tmp | wc -l
