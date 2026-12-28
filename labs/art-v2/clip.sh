#!/bin/sh
# short clip of one look: clip.sh v1|v2 street.blend castdir OUTDIR
D=$(dirname "$0"); /tmp/w/v/bin/python $D/look.py $2 $4 --look $1 --res 720 --cam 0.6,95.9,2.3,0,320,4,38 --clear 108 --frames 1-71 --step 2 --cast $3 --pose walk --at -1.95,103.9 --to 2.06,103.9 --first 1 --last 72 > $4.log 2>&1
