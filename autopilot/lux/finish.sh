#!/bin/bash
cd /home/claude/PROJ
python3 audio.py > logs/audio.txt 2>&1; bash norm.sh /home/claude/PROJ >> logs/audio.txt 2>&1
N=$(python3 -c "import json;print(round((json.load(open('timing.json'))['end']+.35)*30))"); H=$((N/2)); python3 final.py enc 0 $H p1.mp4 > logs/f1.txt 2>&1 & 
cd /home/claude/PROJ; N=$(python3 -c "import json;print(round((json.load(open('timing.json'))['end']+.35)*30))"); H=$((N/2)); python3 final.py enc $H $N p2.mp4 > logs/f2.txt 2>&1; wait
printf "file p1.mp4\nfile p2.mp4\n" > cc.txt; ffmpeg -v error -y -f concat -safe 0 -i cc.txt -i mix_norm.wav -c:v libx264 -preset veryfast -b:v 9M -maxrate 12M -bufsize 18M -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest Sydney_Opera_House_Its_An_Orange.mp4; echo fin > logs/FIN
