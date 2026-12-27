#!/bin/bash
# Render the film shot by shot. Frames already on disk are kept, so it can be stopped and started again.
cd "$(dirname "$0")/.." || exit 1
B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}; OUT=${OUT:-film/out/frames}; mkdir -p "$OUT"
for s in ${@:-s8 s3 s1 s2 s7c s7b s4b s6 s4a s4c s5 s7a}; do
  PYTHONDONTWRITEBYTECODE=1 caffeinate -is "$B" -b --python film/opening.py -- $s --scale ${SCALE:-.75} --samples 16 --out "$OUT" 2>&1 | grep -E "Error|DONE|line [0-9]"
done
