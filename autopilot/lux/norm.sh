#!/bin/bash
# two-pass loudness normalisation of mix.wav -> mix_norm.wav at -14 LUFS, -1.5 dBTP
cd "$1"
ffmpeg -v error -y -i mix.wav -af "alimiter=limit=0.89:attack=3:release=60:level=false" -ar 48000 mix_lim.wav
J=$(ffmpeg -hide_banner -i mix_lim.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')
g(){ echo "$J" | python3 -c "import json,sys; print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -i mix_lim.wav -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true" -ar 48000 mix_norm.wav
ffmpeg -nostats -i mix_norm.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+I:|Peak:" | tail -2
