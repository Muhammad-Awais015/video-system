#!/bin/bash
cd ~/workspace/video-system
START=$(date +%s)
for n in 04 05 06 07; do
  S=$(date +%s)
  echo "=== START scene $n $(date +%H:%M:%S) ==="
  blender --background --python blender/v2_scene_$n.py 2>&1 | grep -E "Rendered video|Error|Traceback" | head -5
  E=$(date +%s)
  echo "=== END scene $n: $((E-S))s ==="
done
END=$(date +%s)
echo "=== ALL DONE: $((END-START))s total ==="
ls -la projects/diesel-pile-hammer/video/
