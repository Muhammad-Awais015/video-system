"""River v3 Scene 5 — Wheels from wells. (335 frames)
Pulley wheels at the top and near the river turn; buckets rise on
the rope, then one wedges and sticks in the trough, shaking.
Camera wide, then pushes in on the jam."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.getcwd(), "blender"))
from diorama import set_keys  # noqa: E402
from river_common import bucket, figure, rot_keys  # noqa: E402
from river_v3_common import (  # noqa: E402
    bob_figure, camera_v3, path_point, pulley_v3, render_v3,
    rope_runs_v3, setup_world, tint_bucket, trough_v3,
)

FRAMES = 335
setup_world(FRAMES)
trough_v3()
rope_runs_v3()

top_wheel = pulley_v3((5.2, 0, 4.0), 0.85, "top pulley")
low_wheel = pulley_v3((-3.3, 0, 1.05), 0.6, "low pulley")
for wheel in (top_wheel, low_wheel):
    rot_keys(wheel, 1, [(1, 0.0, None, "LINEAR"),
                        (FRAMES, 3 * math.pi, None, "LINEAR")])

jam = path_point(0.78, 0.0, 0.62)
for i, t0 in enumerate((0.10, 0.35, 0.60)):
    b = tint_bucket(bucket(f"bucket {i+1}"))
    if i < 2:
        keys = [(1, path_point(t0, 0.0, 0.62), None, "LINEAR"),
                (FRAMES, path_point(t0 + 0.25, 0.0, 0.62), None, "LINEAR")]
    else:
        keys = [(1, path_point(t0, 0.0, 0.62), None, "LINEAR"),
                (250, jam, None, "LINEAR")]
        for f, dx in [(260, 0.06), (270, -0.06), (280, 0.06),
                      (290, -0.06), (335, 0.0)]:
            keys.append((f, (jam[0] + dx, 0, jam[2]), None, "LINEAR"))
    set_keys(b, "location", keys)

body, helm = figure((5.7, -1.3, 3.38))
bob_figure(body, helm, 5.7, -1.3, FRAMES, period=32, amp=0.04)

# wide, then push in on the jammed bucket (hold wide to f220 via
# a second camera move is approximated by the slow push)
camera_v3(FRAMES, (0, -15.5, 11), (2.5, -13, 9),
          (0.5, 0, 1.4), (jam[0], 0, jam[2]))
render_v3(FRAMES, 5)
print("River v3 scene 5 done")
