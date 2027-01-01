"""River v3 Scene 1 — Let it flow. (333 frames)
Figure digs a gap in the riverbank; water runs down the dug channel
and spreads over the low field. High wide camera, slow pull-back."""
import os
import sys

import bpy

sys.path.insert(0, os.path.join(os.getcwd(), "blender"))
from diorama import box, dirt_strong, set_keys  # noqa: E402
from river_common import figure, flow_streaks  # noqa: E402
from river_diorama import dug_channel, terrain_h, water_v3  # noqa: E402
from river_v3_common import bob_figure, camera_v3, render_v3, setup_world  # noqa: E402

FRAMES = 333
setup_world(FRAMES)
dug_channel()  # y=-2, riverbank -> low field

# dirt mounds either side of the channel mouth
for i, y in enumerate((-3.1, -0.9)):
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=0.35, location=(-3.0, y, terrain_h(-3.0, y) + 0.12))
    m = bpy.context.active_object
    m.name = f"gap mound {i+1}"
    m.data.materials.append(dirt_strong())
    m.scale = (1, 1, 0.6)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

# water spreading over the low field: irregular flat puddle (jittered
# fan mesh, not a perfect disc) growing from the channel end
import math
import random

wmat, _ = water_v3("SpreadWater")
rng = random.Random(4)
verts = [(0.0, 0.0, 0.0)]
for k in range(14):
    ang = k / 14 * 2 * math.pi
    r = rng.uniform(0.65, 1.1)
    verts.append((r * math.cos(ang), r * math.sin(ang), 0.0))
faces = [(0, 1 + k, 1 + (k + 1) % 14) for k in range(14)]
mesh = bpy.data.meshes.new("SpreadMesh")
mesh.from_pydata(verts, [], faces)
mesh.update()
spread = bpy.data.objects.new("spreading water", mesh)
bpy.context.scene.collection.objects.link(spread)
spread.location = (-0.9, -2.0, 0.34)
spread.data.materials.append(wmat)
set_keys(spread, "scale", [
    (1, (0.4, 0.35, 1.0), None, None),
    (150, (1.1, 1.5, 1.0), "EASE_IN_OUT", None),
    (FRAMES, (1.7, 2.7, 1.0), None, None),
])
flow_streaks((-3.2, -2.0, 0.42), (-0.6, -2.0, 0.42), 4, FRAMES,
             y=-2.0, size=0.25)

body, helm = figure((-2.7, -1.0, terrain_h(-2.7, -1.0) + 0.48))
bob_figure(body, helm, -2.7, -1.0, FRAMES, period=24, amp=0.12)

camera_v3(FRAMES, (1, -15, 11.5), (1.5, -16.5, 12.5),
          (-1, 0.5, 0.8), (-0.8, 0.5, 0.9))
render_v3(FRAMES, 1)
print("River v3 scene 1 done")
