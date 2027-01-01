"""River v3 Scene 3 — A wooden trough. (302 frames)
One bucket slides up the terrain-hugging trough on a rope, tips into
the high field, slides back down. Figure at the top pulls."""
import os
import sys

sys.path.insert(0, os.path.join(os.getcwd(), "blender"))
from diorama import set_keys  # noqa: E402
from river_common import bucket, figure, rot_keys  # noqa: E402
from river_v3_common import (  # noqa: E402
    bob_figure, camera_v3, path_point, render_v3, rope_runs_v3,
    setup_world, tint_bucket, trough_v3,
)

FRAMES = 302
setup_world(FRAMES)
trough_v3()
rope_runs_v3()

body, helm = figure((5.5, 1.1, 3.38))
bob_figure(body, helm, 5.5, 1.1, FRAMES, period=24, amp=0.08)

bkt = tint_bucket(bucket("bucket"))
set_keys(bkt, "location", [
    (f, path_point(t, 0.0, 0.62), None, "LINEAR")
    for f, t in [(1, 0.02), (200, 0.96), (232, 0.96), (302, 0.02)]])
rot_keys(bkt, 1, [
    (1, 0.0, None, "LINEAR"), (200, 0.0, None, "LINEAR"),
    (215, 1.1, None, "LINEAR"), (226, 1.1, None, "LINEAR"),
    (238, 0.0, None, "LINEAR"), (FRAMES, 0.0, None, "LINEAR"),
])

camera_v3(FRAMES, (0, -15.5, 11), (0.5, -14.5, 10.5),
          (0.5, 0, 1.4), (1, 0, 1.6))
render_v3(FRAMES, 3)
print("River v3 scene 3 done")
