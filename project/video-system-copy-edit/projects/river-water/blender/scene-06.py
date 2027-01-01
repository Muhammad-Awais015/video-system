"""River Scene 6 — The chain pump. (417 frames, 17.37 s)
Lightweight bamboo tubes ride the endless rope loop: up the trough,
tip and pour at the top, back down the lower run. The figure turns
the top wheel by hand. Camera: side view of the rope loop, slow
push-in. Blender only."""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.join(os.getcwd(), "blender"))
from diorama import (  # noqa: E402
    box, clear, make_camera, render_or_stills, render_settings,
    set_keys, setup_world_lights,
)
from river_common import (  # noqa: E402
    SLOPE_ANG, animate_flow, bamboo_tube, figure, ground_and_river,
    move_figure, pulley, rope_runs, rot_keys, slope_and_fields,
    slope_pos, trough, water_mat,
)

FRAMES = 417
OUT = "projects/river-water/video/scene-06.mp4"
BASE_ROT = math.pi / 2 - SLOPE_ANG  # tube axis along the slope

clear()
setup_world_lights()
g = ground_and_river()
slope_and_fields(high=True, low=False)
trough()
rope_runs()

top_wheel = pulley((4.6, 0, 3.6), 0.9, "top pulley")
rot_keys(top_wheel, 1, [(1, 0.0, None, "LINEAR"),
                        (FRAMES, -4 * math.pi, None, "LINEAR")])

nx, nz = -math.sin(SLOPE_ANG), math.cos(SLOPE_ANG)


def loop_pos(s):
    """Position on the rope loop for phase s in [0, 2): s<1 upper run
    (river->top), s>=1 lower run (top->river)."""
    if s <= 1.0:
        x, _, z = slope_pos(s)
        return (x + nx * 0.35, 0, z + nz * 0.35 + 0.3)
    x, _, z = slope_pos(2.0 - s)
    return (x - nx * 0.35, 0, z - nz * 0.35 + 0.3)


# pour splash at the top: pops each time a tube tips
wmat, _ = water_mat("PourWater")
splash = box("pour splash", wmat, 0.3, (4.9, 0, 3.35))
splash_keys = [(1, (0.1, 0.1, 0.1), None, "LINEAR")]
tip_frames = []
for i in range(6):
    tube = bamboo_tube(f"bamboo tube {i+1}")
    s0 = i / 6.0
    # position samples every 20 frames: s goes s0 -> s0+1.5
    pkeys = []
    for f in range(1, FRAMES + 1, 20):
        s = s0 + (f - 1) / (FRAMES - 1) * 1.5
        pkeys.append((f, loop_pos(min(s, 1.99)), None, "LINEAR"))
    pkeys.append((FRAMES, loop_pos(min(s0 + 1.5, 1.99)), None, "LINEAR"))
    set_keys(tube, "location", pkeys)
    # tip when the tube reaches the top (s = 1)
    f_tip = int(1 + (1.0 - s0) / 1.5 * (FRAMES - 1))
    tip_frames.append(f_tip)
    tube.rotation_euler[1] = BASE_ROT
    rot_keys(tube, 1, [
        (1, BASE_ROT, None, "LINEAR"),
        (max(1, f_tip - 8), BASE_ROT, None, "LINEAR"),
        (f_tip, BASE_ROT + 1.2, None, "LINEAR"),
        (min(FRAMES, f_tip + 14), BASE_ROT + 1.2, None, "LINEAR"),
        (min(FRAMES, f_tip + 24), BASE_ROT, None, "LINEAR"),
        (FRAMES, BASE_ROT, None, "LINEAR"),
    ])
for f_tip in tip_frames:
    splash_keys += [
        (max(1, f_tip - 2), (0.1, 0.1, 0.1), None, "LINEAR"),
        (f_tip, (1.4, 1.0, 1.0), None, "LINEAR"),
        (min(FRAMES, f_tip + 15), (0.1, 0.1, 0.1), None, "LINEAR"),
    ]
splash_keys.append((FRAMES, (0.1, 0.1, 0.1), None, "LINEAR"))
set_keys(splash, "scale", splash_keys)

# figure at the top turns the wheel by hand: steady bob
top = slope_pos(0.98)
body, helm = figure((top[0] + 0.6, 1.0, top[2] + 0.48))
turn = [(1, (top[0] + 0.6, 1.0, top[2] + 0.48), None, "LINEAR")]
for k in range(1, 18):
    turn.append((k * 24, (top[0] + 0.6, 1.0,
                          top[2] + (0.38 if k % 2 else 0.48)), None,
                 "LINEAR"))
turn.append((FRAMES, (top[0] + 0.6, 1.0, top[2] + 0.48), None, "LINEAR"))
move_figure(body, helm, turn)

animate_flow(g["water_mapping"], FRAMES, 3.0)

# --- camera: side view of the rope loop, slow push-in ---
cam, target = make_camera((-1, -19, 6.0), (0.5, 0, 1.8))
set_keys(cam, "location", [
    (1, (-1, -19, 6.0), None, None),
    (FRAMES, (0, -21, 7.0), None, None),
])
set_keys(target, "location", [
    (1, (0.5, 0, 1.8), None, None),
    (FRAMES, (1.0, 0, 2.0), None, None),
])

scene = render_settings(FRAMES, OUT)
render_or_stills(scene, OUT, still_frames=(1, 140, 280, 417))
print("River scene 6 done")
