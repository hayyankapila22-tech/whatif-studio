#!/usr/bin/env bash
cd "$(dirname "$0")"
for s in c d; do SHOT=$s /home/claude/bpyenv/bin/python shots.py > shot_$s.log 2>&1; done
SHOT=c TRACK=1 /home/claude/bpyenv/bin/python shots.py > /dev/null 2>&1
touch RENDER_DONE
