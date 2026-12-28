#!/usr/bin/env bash
cd "$(dirname "$0")"
PY=/home/claude/bpyenv/bin/python
BL_SPP=8 BL_FRAMES=51-73,87-206,540-612 $PY shot.py > shot.log 2>&1
BL_SPP=8 BL_HEATSPLIT=1 BL_OUTDIR=shot_heat BL_FRAMES=0-52 $PY shot.py > shot_heat.log 2>&1
echo ALLDONE > rerender.done
