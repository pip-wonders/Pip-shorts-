#!/bin/bash
# usage: bash autopilot/kit/new_project.sh SLUG   (SLUG = short lowercase name, e.g. "tower")
# makes /home/claude/SLUG with the whole pipeline, paths rewritten, plus audio.py/post.py templates
set -e
SLUG=$1; HERE=$(cd "$(dirname "$0")" && pwd); P=/home/claude/$SLUG
mkdir -p $P/logs /home/claude/s3d
cp $HERE/*.py $HERE/*.sh $P/
cp $HERE/../fonts/Poppins-Bold.ttf /home/claude/s3d/
cp $HERE/../example/audio8.py $P/audio.py; cp $HERE/../example/post8.py $P/post.py
sed -i "s#/home/claude/PROJ#$P#g" $P/*.py $P/*.sh
chmod +x $P/*.sh
echo "project ready at $P  (write $P/script.txt, ${SLUG}_shots.py, ${SLUG}_cuts.py next)"
