#!/usr/bin/env bash
# Render a Blender hero shot in the background (resumable). Run inside the episode folder:
#   bash ../../tools/blender/render.sh shot_a.py            -> shot_a/0000.png ..., log in shot_a.log, shot_a/DONE when finished
#   BL_TEST=30 bash ../../tools/blender/render.sh shot_a.py -> one test frame shot_a/test_0030.png (foreground)
# Env: BL_PCT (render size %, default 50), BL_SPP (Cycles samples, default 10). Renders one shot at a time (2 CPUs):
# wait for DONE before starting the next shot, and never run ASR at the same time.
set -e
PY=/home/claude/bpyenv/bin/python
[ -x "$PY" ] || { echo "bpy not installed: run howitworks/tools/setup.sh"; exit 1; }
S="${1%.py}"
if [ -n "$BL_TEST" ]; then
  "$PY" "$1" 2>&1 | grep -E "^\[bl\]|Error|rror" || true
  ls -la "$S/test_$(printf %04d "$BL_TEST").png"
else
  nohup "$PY" "$1" > "$S.log" 2>&1 &
  echo "rendering $S in background (pid $!), log: $S.log"
fi
