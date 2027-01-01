"""River Scene 2 — By hand. (335 frames, 13.94 s)
Figure carries a bucket up the slope, pours it on the high field,
trudges back down empty-handed, repeats. Camera tracks the figure.
Blender only, textured diorama."""
import os
import sys

import bpy

sys.path.insert(0, os.path.join(os.getcwd(), "blender"))
from diorama import (  # noqa: E402
    clear, make_camera, render_or_stills, render_settings, set_keys,
    setup_world_lights,
)
from river_common import (  # noqa: E402
    animate_flow, bucket, figure, ground_and_river, move_figure,
    rot_keys, slope_and_fields, slope_pos,
)

FRAMES = 335
OUT = "projects/river-water/video/scene-02.mp4"

clear()
setup_world_lights()
g = ground_and_river()
slope_and_fields(high=True, low=False)

body, helm = figure(slope_pos(0.05)[:2] + (0.0,))
# figure path: up (1-130), pour (130-170), down (170-300), up again
path = [
    (1, 0.05), (130, 0.95), (170, 0.95), (300, 0.05), (335, 0.35),
]
fig_keys = []
for f, t in path:
    x, _, z = slope_pos(t)
    fig_keys.append((f, (x, 0.6, z + 0.48), None, "LINEAR"))
move_figure(body, helm, fig_keys)

# bucket rides beside the figure, tips to pour at the top
bkt = bucket("bucket")
bkeys = []
for f, t in path:
    x, _, z = slope_pos(t)
    bkeys.append((f, (x + 0.45, 0.6, z + 0.35), None, "LINEAR"))
bkeys += [(150, (slope_pos(0.95)[0] + 0.6, 0.6,
                 slope_pos(0.95)[2] + 0.55), None, "LINEAR")]
set_keys(bkt, "location", bkeys)
rot_keys(bkt, 1, [
    (1, 0.0, None, "LINEAR"),
    (130, 0.0, None, "LINEAR"),
    (150, 1.1, None, "LINEAR"),
    (165, 1.1, None, "LINEAR"),
    (175, 0.0, None, "LINEAR"),
    (FRAMES, 0.0, None, "LINEAR"),
])

animate_flow(g["water_mapping"], FRAMES, 3.0)

# --- camera: side view, target follows the figure up and down ---
cam, target = make_camera((0, -19, 6.0), (0, 0, 1.5))
set_keys(cam, "location", [
    (1, (0, -19, 6.0), None, None),
    (FRAMES, (2, -21, 7.0), None, None),
])
tkeys = []
for f, t in path:
    x, _, z = slope_pos(t)
    tkeys.append((f, (x, 0, z + 0.5), None, "LINEAR"))
set_keys(target, "location", tkeys)

scene = render_settings(FRAMES, OUT)
render_or_stills(scene, OUT, still_frames=(1, 130, 250, 335))
print("River scene 2 done")
