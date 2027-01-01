"""River v3 Scene 6 — The chain pump. (417 frames)
Lightweight bamboo tubes ride the rope loop: up the trough, tip and
pour at the top, back down the camera-side return run. The figure
turns the top wheel by hand. High wide, slow push-in."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.getcwd(), "blender"))
from diorama import box, set_keys  # noqa: E402
from river_common import (  # noqa: E402
    bamboo_tube, figure, rot_keys, water_mat,
)
from river_v3_common import (  # noqa: E402
    bob_figure, camera_v3, path_point, pulley_v3, render_v3,
    rope_runs_v3, setup_world, trough_v3,
)

FRAMES = 417
BASE_ROT = 1.25  # tube axis roughly along the slope
setup_world(FRAMES)
trough_v3()
rope_runs_v3()

top_wheel = pulley_v3((5.2, 0, 4.0), 0.85, "top pulley")
low_wheel = pulley_v3((-3.3, 0, 1.05), 0.6, "low pulley")
for wheel in (top_wheel, low_wheel):
    rot_keys(wheel, 1, [(1, 0.0, None, "LINEAR"),
                        (FRAMES, 4 * math.pi, None, "LINEAR")])


def loop_pos(s):
    """s in [0,2): s<1 upper run in trough, s>=1 return run (y=-0.85)."""
    if s <= 1.0:
        return path_point(s, 0.0, 0.62)
    return path_point(2.0 - s, -0.85, 0.2)


wmat, _ = water_mat("PourWater")
splash = box("pour splash", wmat, 0.3, (5.45, 0, 3.45))
splash_keys = [(1, (0.1, 0.1, 0.1), None, "LINEAR")]
for i in range(6):
    tube = bamboo_tube(f"bamboo tube {i+1}")
    s0 = i / 6.0 * 2.0  # spread around the whole loop
    pkeys = []
    for f in range(1, FRAMES + 1, 15):
        s = (s0 + (f - 1) / (FRAMES - 1) * 1.5) % 2.0
        pkeys.append((f, loop_pos(s), None, "LINEAR"))
    pkeys.append((FRAMES, loop_pos((s0 + 1.5) % 2.0), None, "LINEAR"))
    set_keys(tube, "location", pkeys)
    # tip each time the tube reaches the top (s crosses 1.0)
    rot = [(1, BASE_ROT, None, "LINEAR")]
    dist = (1.0 - s0) % 2.0
    while dist <= 1.5:
        f_tip = int(1 + dist / 1.5 * (FRAMES - 1))
        rot += [(max(1, f_tip - 8), BASE_ROT, None, "LINEAR"),
                (f_tip, BASE_ROT + 1.2, None, "LINEAR"),
                (min(FRAMES, f_tip + 14), BASE_ROT + 1.2, None, "LINEAR"),
                (min(FRAMES, f_tip + 24), BASE_ROT, None, "LINEAR")]
        splash_keys += [
            (max(1, f_tip - 2), (0.1, 0.1, 0.1), None, "LINEAR"),
            (f_tip, (1.4, 1.0, 1.0), None, "LINEAR"),
            (min(FRAMES, f_tip + 15), (0.1, 0.1, 0.1), None, "LINEAR"),
        ]
        dist += 2.0
    rot.append((FRAMES, BASE_ROT, None, "LINEAR"))
    rot.sort(key=lambda k: k[0])
    rot_keys(tube, 1, rot)
splash_keys.append((FRAMES, (0.1, 0.1, 0.1), None, "LINEAR"))
splash_keys.sort(key=lambda k: k[0])
set_keys(splash, "scale", splash_keys)

body, helm = figure((5.7, -1.3, 3.38))
bob_figure(body, helm, 5.7, -1.3, FRAMES, period=24, amp=0.09)

camera_v3(FRAMES, (0, -15.5, 11), (0.5, -14.5, 10.5),
          (0.5, 0, 1.4), (1, 0, 1.6))
render_v3(FRAMES, 6)
print("River v3 scene 6 done")
