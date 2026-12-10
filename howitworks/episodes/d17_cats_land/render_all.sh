#!/usr/bin/env bash
# renders the four Blender shots one after another (2 CPUs: never in parallel)
cd "$(dirname "$0")"
for s in a b c d; do SHOT=$s /home/claude/bpyenv/bin/python shots.py > shot_$s.log 2>&1; done
touch RENDER_DONE
