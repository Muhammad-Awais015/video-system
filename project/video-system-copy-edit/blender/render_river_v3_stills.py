"""Render the two river-v3 proof stills (Scene 1 and Scene 7),
720x720 Eevee. Run from ~/workspace/video-system:

    blender -b --python blender/render_river_v3_stills.py
"""
import os
import sys

import bpy

sys.path.insert(0, os.path.join(os.getcwd(), "blender"))
from diorama import clear, make_camera  # noqa: E402
from river_common import figure  # noqa: E402
from river_diorama import (  # noqa: E402
    aqueduct, build_environment, dug_channel, render_still, setup_sky,
    waterwheel_v3,
)

OUT = os.path.join(os.getcwd(), "output")


def camera_high_wide(loc, target, lens=35):
    cam, tgt = make_camera(loc, target)
    cam.data.lens = lens
    return cam, tgt


# ---- Scene 1: river + lower field, dug channel, figure at the bank ----
clear()
setup_sky()
build_environment()
dug_channel()
figure((-1.0, -2.9, 0.3), name="Figure")
camera_high_wide((1, -15, 11.5), (-1, 0.5, 0.8))
render_still(os.path.join(OUT, "river-v3-still-scene1.png"), samples=48)

# ---- Scene 7: waterwheel + aqueduct to the high field ----
clear()
setup_sky()
build_environment()
waterwheel_v3((-5.5, 0, 2.0), radius=2.2)
aqueduct()
figure((5.5, -1.0, 3.0), name="Figure")
camera_high_wide((0, -16, 10), (-1.5, 0.5, 1.6))
render_still(os.path.join(OUT, "river-v3-still-scene7.png"), samples=48)

print("river v3 stills done")
