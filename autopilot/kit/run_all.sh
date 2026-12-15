#!/bin/bash
cd /home/claude/PROJ
mkdir -p logs
rm -f logs/ALLDONE
cat jobs.txt | xargs -P 2 -L 1 bash -c 'THREADS=1 python3 render_set.py $0 $1 $2 540 960 3 > logs/$0_$1.log 2>&1'
echo ALLDONE > logs/ALLDONE
