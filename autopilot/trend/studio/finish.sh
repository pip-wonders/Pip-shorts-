#!/bin/bash
# composite + encode + sound -> OUT.mp4 (usage: bash finish.sh Title_With_Underscores)
cd /home/claude/PROJECT; python3 audio.py > logs/audio.txt 2>&1; bash norm.sh /home/claude/PROJECT >> logs/audio.txt 2>&1
N=$(python3 -c "import json;print(round((json.load(open('timing.json'))['end']+.35)*30))"); H=$((N/2)); python3 final.py enc 0 $H p1.mp4 > logs/f1.txt 2>&1 & 
N=$(python3 -c "import json;print(round((json.load(open('timing.json'))['end']+.35)*30))"); H=$((N/2)); python3 final.py enc $H $N p2.mp4 > logs/f2.txt 2>&1; wait
printf "file p1.mp4\nfile p2.mp4\n" > cc.txt; ffmpeg -v error -y -f concat -safe 0 -i cc.txt -i mix_norm.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest "$1.mp4"; ls -la "$1.mp4"
