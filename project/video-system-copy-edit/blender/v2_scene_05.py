"""v2 Scene 5 — Look at a Car Engine (202 frames, 8.43 s).
MOTION_PLAN: cut to a cutaway engine cylinder. Piston cycles 5x:
down fast on the spark (0.3 s, ease-in), up slow (0.8 s, ease-out),
spark flash at each down-stroke. At 6.5 s (frame 157) a hard cut
(timeline marker switches cameras) back to the pile hammer, and the
ram moves on the same fast rhythm as the piston — one blow. The
cut itself is motion. Blender only."""
import os
import sys

import bpy

sys.path.insert(0, os.path.join(os.getcwd(), "blender"))
from diorama import (  # noqa: E402
    box, clear, cyl, dust_keys, dust_puffs, emit_mat, flash_keys,
    flash_obj, machine, make_camera, ram_steel, render_or_stills,
    render_settings, set_keys, setup_world_lights, sink_keys, site,
)
from diorama import anvil_iron  # noqa: E402
from materials import galvanised_steel, painted_metal, polished_steel  # noqa: E402

FRAMES = 202
CUT = 157  # hard cut back to the hammer
OUT = "projects/diesel-pile-hammer/video/scene-05.mp4"

clear()
setup_world_lights()
site(scaffold=False, barrels=False, planks=False, stones=4, clods=6)

# ------------------------------------------------- engine cutaway (origin)
# Cross-section: back wall + two side walls + top plate, open front.
box("engine back", anvil_iron(), 0.3, (0, 1.0, 1.3)).scale = (7.3, 1, 8.7)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
for x in (-1.0, 1.0):
    w = box("engine wall", anvil_iron(), 0.3, (x, 0, 1.3))
    w.scale = (1, 7.3, 8.7)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
top = box("engine top", anvil_iron(), 0.3, (0, 0, 2.75))
top.scale = (7.3, 7.3, 1)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
# spark plug through the top plate
plug = cyl("spark plug", polished_steel(), 0.12, 0.9, (0, 0, 3.0))
# piston inside the bore — brass, so it reads against the dark iron
piston = cyl("piston", painted_metal((0.75, 0.55, 0.2, 1.0), "PistonBrass"),
             0.85, 0.6, (0, 0, 1.9))
# spark flash at the plug tip
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.22, location=(0, 0, 2.45))
spark = bpy.context.active_object
spark.name = "Spark"
spark.data.materials.append(emit_mat("SparkMat", (1.0, 0.9, 0.6), 5.0))
spark.scale = (0.1, 0.1, 0.1)
spark.keyframe_insert(data_path="scale", frame=1)

# piston cycles: down 7f (ease-in) / up 19f (ease-out), 5 cycles to f150
piston_keys = [(1, (0, 0, 1.9), None, None)]
for start in (20, 46, 72, 98, 124):
    piston_keys += [(start, (0, 0, 1.9), "EASE_IN", None),
                    (start + 7, (0, 0, 0.9), "EASE_OUT", None),
                    (start + 26, (0, 0, 1.9), None, None)]
piston_keys.append((FRAMES, (0, 0, 1.9), None, None))
set_keys(piston, "location", piston_keys)
# spark pops at the start of each down-stroke
spark_keys = [(1, (0.1, 0.1, 0.1), None, "LINEAR")]
for start in (20, 46, 72, 98, 124):
    spark_keys += [(start, (1.0, 1.0, 1.0), None, "LINEAR"),
                   (start + 3, (0.1, 0.1, 0.1), None, "LINEAR")]
spark_keys.append((FRAMES, (0.1, 0.1, 0.1), None, "LINEAR"))
set_keys(spark, "scale", spark_keys)

# ------------------------------------------------- hammer set (offset -7, 0)
HX = -7.0
pile = cyl("steel pile", galvanised_steel(), 0.6, 6, (HX, 0, 3.0))
anvil = box("anvil", anvil_iron(), 1.6, (HX, 0, 1.2))
ram = box("ram", ram_steel(), 1.2, (HX, 0, 2.6))
for x in (HX - 0.9, HX + 0.9):
    cyl("guide rod", galvanised_steel(), 0.16, 7, (x, 0, 3.5))
hflash = flash_obj(loc=(HX, 0, 1.9), radius=0.5)
hpuffs = dust_puffs(cx=HX, cy=0.0)

# --- one blow on the piston's rhythm: up fast 7f, fall fast 7f ---
set_keys(ram, "location", [
    (1, (HX, 0, 2.60), None, None),
    (CUT, (HX, 0, 2.60), "EASE_OUT", None),
    (CUT + 7, (HX, 0, 5.40), None, None),
    (CUT + 10, (HX, 0, 5.40), "EASE_IN", None),
    (CUT + 17, (HX, 0, 2.35), None, None),
    (FRAMES, (HX, 0, 2.35), None, None),
])
sink_keys(anvil, 1.20, (CUT + 17,), step=0.25, frames_end=FRAMES,
          loc=(HX, 0))
sink_keys(pile, 3.00, (CUT + 17,), step=0.25, frames_end=FRAMES,
          loc=(HX, 0))
flash_keys(hflash, [CUT + 17])
dust_keys(hpuffs, [CUT + 17])

# ------------------------------------------------- two cameras, hard cut
# NOTE: timeline markers did NOT switch cameras in the stills check
# (frames 1-156 rendered with the hammer camera, engine never seen),
# so this scene renders in two passes and concats with ffmpeg.
scene = bpy.context.scene
camA, _ = make_camera((0, -10, 3.0), (0, 0, 1.5))
camA.name = "CamEngine"
set_keys(camA, "location", [
    (1, (0, -10, 3.0), "EASE_IN_OUT", None),
    (CUT - 1, (0, -9.3, 2.8), None, None),
])
camB, _ = make_camera((HX + 7, -10.5, 6.8), (HX, 0, 3.0))
camB.name = "CamHammer"

scene = render_settings(FRAMES, OUT)
if os.environ.get("STILLS"):
    outdir = "/tmp/v2check"
    os.makedirs(outdir, exist_ok=True)
    scene.render.image_settings.file_format = "PNG"
    for fr in (1, 27, 100, 156, 164, 202):
        scene.camera = camA if fr < CUT else camB
        scene.frame_set(fr)
        scene.render.filepath = f"{outdir}/scene-05_f{fr:03d}.png"
        bpy.ops.render.render(write_still=True)
        print(f"Still frame {fr} -> {outdir}/scene-05_f{fr:03d}.png")
else:
    import subprocess
    scene.camera = camA
    scene.frame_start = 1
    scene.frame_end = CUT - 1
    scene.render.filepath = "/tmp/v2_s5a.mp4"
    bpy.ops.render.render(animation=True)
    scene.camera = camB
    scene.frame_start = CUT
    scene.frame_end = FRAMES
    scene.render.filepath = "/tmp/v2_s5b.mp4"
    bpy.ops.render.render(animation=True)
    with open("/tmp/v2_s5_concat.txt", "w") as f:
        f.write("file '/tmp/v2_s5a.mp4'\nfile '/tmp/v2_s5b.mp4'\n")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0",
                    "-i", "/tmp/v2_s5_concat.txt", "-c", "copy", OUT],
                   check=True)
    print(f"Rendered video -> {OUT}")
print("Scene 5 v2 done")
