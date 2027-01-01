"""River v3 Scene 2 — By hand. (335 frames)
Figure carries a bucket from the river up the slope to the high
field, pours it, trudges back down, starts up again. High wide."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.getcwd(), "blender"))
from diorama import set_keys  # noqa: E402
from river_common import bucket, figure, move_figure, rot_keys  # noqa: E402
from river_diorama import terrain_h  # noqa: E402
from river_v3_common import (
    camera_v3, render_v3, setup_world, tint_bucket,
)  # noqa: E402

FRAMES = 335
Y = -1.2
setup_world(FRAMES)

# walk path (frame, x): up, pour, down, up again
PATH = [(1, -3.0), (110, 5.4), (145, 5.4), (245, -3.0), (335, 2.2)]


def x_at(frame):
    for (f0, x0), (f1, x1) in zip(PATH, PATH[1:]):
        if f0 <= frame <= f1:
            return x0 + (x1 - x0) * (frame - f0) / max(1, f1 - f0)
    return PATH[-1][1]


fig_keys, bkt_keys = [], []
for f in list(range(1, FRAMES + 1, 12)) + [FRAMES]:
    x = x_at(f)
    bob = 0.05 * abs(math.sin(f * 0.45)) if 110 < f < 145 else \
        0.06 * abs(math.sin(f * 0.45))
    fig_keys.append((f, (x, Y, terrain_h(x, Y) + 0.48 + bob),
                     None, "LINEAR"))
    bkt_keys.append((f, (x + 0.5, Y, terrain_h(x, Y) + 0.35 + bob),
                     None, "LINEAR"))
body, helm = figure(fig_keys[0][1])
move_figure(body, helm, fig_keys)
bkt = tint_bucket(bucket("bucket"))
set_keys(bkt, "location", bkt_keys)
rot_keys(bkt, 1, [
    (1, 0.0, None, "LINEAR"), (112, 0.0, None, "LINEAR"),
    (128, 1.1, None, "LINEAR"), (140, 1.1, None, "LINEAR"),
    (152, 0.0, None, "LINEAR"), (FRAMES, 0.0, None, "LINEAR"),
])

camera_v3(FRAMES, (0.5, -15, 11), (1, -16, 11.5),
          (0.5, 0, 1.2), (1, 0, 1.4))
render_v3(FRAMES, 2)
print("River v3 scene 2 done")
