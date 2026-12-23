#!/bin/bash
cd /home/claude/PROJ; cat jobs.txt | TH=1 xargs -P 2 -L 1 bash -c 'python3 rshot.py $0 $1 $2 $3 $4 > logs/$0_$1.log 2>&1'; echo done > logs/ALL
