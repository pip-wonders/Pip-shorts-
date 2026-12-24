#!/bin/bash
# render every line of jobs.txt ("ink s01 1080 1920 5" / "env s01 648 1152 8"), 2 at a time; frames that exist are skipped, so just run it again after a restart
cd /home/claude/PROJECT; rm -f logs/ALL; cat jobs.txt | TH=1 xargs -P 2 -L 1 bash -c 'python3 rshot.py $0 $1 $2 $3 $4 > logs/$0_$1.log 2>&1'; echo done > logs/ALL
