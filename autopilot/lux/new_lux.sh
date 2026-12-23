#!/bin/bash
# usage: bash autopilot/lux/new_lux.sh SLUG  -> /home/claude/SLUG with the full look (example = Sydney Opera House story)
set -e; H=$(cd "$(dirname "$0")" && pwd); P=/home/claude/$1; mkdir -p $P/logs /home/claude/s3d; cp $H/*.py $H/*.sh $H/script.txt $P/; cp $H/../fonts/Poppins-Bold.ttf /home/claude/s3d/; sed -i "s#/home/claude/PROJ#$P#g" $P/*.py $P/*.sh; chmod +x $P/*.sh; echo "ready: $P"
