#!/bin/bash
# usage: bash autopilot/trend/studio/new.sh SLUG -> /home/claude/SLUG, a working copy of the Santa project to rewrite
set -e; H=$(cd "$(dirname "$0")" && pwd); P=/home/claude/$1; mkdir -p $P/logs /home/claude/s3d; cp $H/*.py $H/*.sh $H/script.txt $P/; cp $H/timing_example.json $P/timing.json; cp $H/../../fonts/Poppins-Bold.ttf /home/claude/s3d/; sed -i "s#/home/claude/PROJECT#$P#g" $P/*.py $P/*.sh; chmod +x $P/*.sh; echo "ready: $P"
