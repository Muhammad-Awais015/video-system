"""River v3 Scene 4 — Too heavy. (342 frames)
Several full buckets creep slowly up the trough together; the figure
strains on the rope at the top. Camera closer, then pulls wide."""
import os
import sys

sys.path.insert(0, os.path.join(os.getcwd(), "blender"))
from diorama import set_keys  # noqa: E402
from river_common import bucket, figure  # noqa: E402
from river_v3_common import (  # noqa: E402
    bob_figure, camera_v3, path_point, render_v3, rope_runs_v3,
    setup_world, tint_bucket, trough_v3,
)

FRAMES = 342
setup_world(FRAMES)
trough_v3()
rope_runs_v3()

for i, t0 in enumerate((0.15, 0.40, 0.65)):
    b = tint_bucket(bucket(f"bucket {i+1}"))
    set_keys(b, "location", [
        (1, path_point(t0, 0.0, 0.62), None, "LINEAR"),
        (FRAMES, path_point(t0 + 0.18, 0.0, 0.62), None, "LINEAR"),
    ])

body, helm = figure((5.5, 1.1, 3.38))
bob_figure(body, helm, 5.5, 1.1, FRAMES, period=16, amp=0.1, sway=0.06)

camera_v3(FRAMES, (2.5, -12.5, 9), (0.5, -16, 11),
          (2.5, 0, 2.0), (0.5, 0, 1.4))
render_v3(FRAMES, 4)
print("River v3 scene 4 done")
