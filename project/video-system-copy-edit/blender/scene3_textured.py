"""Scene 3 textured proof — Blender ONLY. No video generation, no images.

Diesel pile hammer, scene 3: ram + anvil + steel pile + guide rods,
in a construction-site diorama: dirt ground, concrete pad, yellow
scaffold/crane frame behind, wood plank stack, stones, barrels,
hi-vis worker. Procedural materials from blender/materials.py.

Run from ~/workspace/video-system:
  TEXTURED_MODE=stills  blender --background --python blender/scene3_textured.py
      -> renders frames 1, 19, 25 as PNGs to /tmp/look1/
  TEXTURED_MODE=video   blender --background --python blender/scene3_textured.py
      -> renders 144 frames (6 s, 24 fps) to
         output/diesel-scene3-textured-test.mp4

Works on Blender 4.0 (this machine) and 4.5 (Windows): Eevee engine
and capsule primitive are picked by what this Blender supports.
"""
import os
import random
import sys

import bpy

sys.path.insert(0, os.path.join(os.getcwd(), "blender"))
from materials import (  # noqa: E402
    cast_iron, concrete, dirt_ground, galvanised_steel, helmet_yellow,
    hivis_orange, painted_metal, polished_steel, rock, rusted_steel,
    safety_yellow, wood_plank,
)


def clear():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)


def add(mat, name):
    obj = bpy.context.active_object
    obj.name = name
    if mat is not None:
        obj.data.materials.append(mat)
    return obj


def box(name, mat, size, loc, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=size, location=loc, rotation=rot)
    return add(mat, name)


def cyl(name, mat, radius, depth, loc, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth,
                                        location=loc, rotation=rot)
    return add(mat, name)


def build():
    clear()
    scene = bpy.context.scene

    # --- world: sky blue, not flat dark grey ---
    world = bpy.data.worlds.new("SkyWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.55, 0.72, 0.90, 1.0)
    bg.inputs["Strength"].default_value = 0.6

    # --- ground: dirt 20x20 + concrete pad under the pile ---
    bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, 0))
    add(dirt_ground(), "DirtGround")
    box("ConcretePad", concrete(), 6, (0, 0, 0.05))
    bpy.context.active_object.scale = (1, 1, 0.033)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

    # --- the machine ---
    cyl("steel pile", galvanised_steel(), 0.6, 8, (0, 0, 4))
    box("anvil", cast_iron(), 1.6, (0, 0, 1.2))
    ram = box("ram", rusted_steel(), 1.2, (0, 0, 2.6))
    cyl("guide rod L", polished_steel(), 0.08, 7, (-0.9, 0, 3.5))
    cyl("guide rod R", polished_steel(), 0.08, 7, (0.9, 0, 3.5))

    # --- surroundings: scaffold / crane frame behind the pile ---
    cyl("scaffold L", safety_yellow(), 0.12, 8, (-3.5, 2.5, 4))
    cyl("scaffold R", safety_yellow(), 0.12, 8, (3.5, 2.5, 4))
    box("scaffold top", safety_yellow(), 0.3, (0, 2.5, 7.8))
    bpy.context.active_object.scale = (25, 1, 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    # Diagonal brace, rotated in the Y-Z plane.
    bpy.ops.mesh.primitive_cube_add(size=0.25, location=(0, 2.5, 4.0),
                                    rotation=(0.6, 0, 0))
    add(safety_yellow(), "scaffold brace")
    bpy.context.active_object.scale = (1, 1, 28)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

    # --- wood plank stack, left ---
    for i in range(4):
        p = box(f"plank {i+1}", wood_plank(), 0.12, (-3.5, -1.0, 0.2 + i * 0.14),
                rot=(0, 0, 0.05 * (i % 2)))
        p.scale = (18, 4, 1)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

    # --- stones, seeded so every run looks the same ---
    rng = random.Random(7)
    for i in range(10):
        ang = rng.uniform(0, 6.28)
        rad = rng.uniform(3.2, 6.0)
        x, y = rad * __import__("math").cos(ang), rad * __import__("math").sin(ang)
        s = rng.uniform(0.15, 0.4)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=s, location=(x, y, s * 0.5))
        st = add(rock(), f"stone {i+1}")
        st.scale = (1, rng.uniform(0.7, 1.3), 0.6)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

    # --- barrels, right ---
    cyl("barrel blue", painted_metal((0.1, 0.25, 0.7, 1.0), "BarrelBlue"),
        0.45, 1.1, (3.5, 1.5, 0.55))
    cyl("barrel red", painted_metal((0.7, 0.15, 0.1, 1.0), "BarrelRed"),
        0.45, 1.1, (4.3, 0.6, 0.55))

    # --- worker figure: orange body, yellow helmet (not a white egg) ---
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.22, location=(2.4, 2.0, 0.7))
    fig = add(hivis_orange(), "Figure")
    fig.scale = (1, 1, 2.2)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.18, location=(2.4, 2.0, 1.35))
    add(helmet_yellow(), "Helmet")

    # --- lights: warm sun + cool fill ---
    bpy.ops.object.light_add(type="SUN", location=(5, -6, 10))
    sun = bpy.context.active_object
    sun.data.energy = 2.5
    sun.data.color = (1.0, 0.85, 0.65)
    bpy.ops.object.light_add(type="AREA", location=(-5, -3, 5))
    fill = bpy.context.active_object
    fill.data.energy = 80
    fill.data.size = 5
    fill.data.color = (0.7, 0.8, 1.0)

    # --- camera: pulled back, tracked to the pile so the whole
    # ram travel (Z 2.6 -> 6.0) stays in frame ---
    bpy.ops.object.empty_add(location=(0, 0, 3.0))
    target = bpy.context.active_object
    target.name = "CameraTarget"
    bpy.ops.object.camera_add(location=(10, -13, 8.5))
    cam = bpy.context.active_object
    cam.name = "Camera"
    con = cam.constraints.new("TRACK_TO")
    con.target = target
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    scene.camera = cam

    # --- render: Eevee, version-safe, 720x720, 24 fps ---
    engines = [e.identifier for e in
               bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    scene.render.engine = ("BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines
                           else "BLENDER_EEVEE")
    try:
        scene.eevee.taa_render_samples = 4
    except Exception:
        pass
    scene.render.resolution_x = 720
    scene.render.resolution_y = 720
    scene.render.fps = 24

    # --- animation: one blow per second, ram rises slow, slams fast ---
    frames = 144
    pile = bpy.data.objects.get("steel pile")
    ram.location = (0, 0, 2.6)
    ram.keyframe_insert(data_path="location", frame=1)
    pile.location = (0, 0, 4.0)
    pile.keyframe_insert(data_path="location", frame=1)
    f, n = 1, 0
    while f + 24 <= frames:
        ram.location = (0, 0, 6.0)
        ram.keyframe_insert(data_path="location", frame=f + 18)
        ram.location = (0, 0, 2.6)
        ram.keyframe_insert(data_path="location", frame=f + 24)
        n += 1
        pile.location = (0, 0, 4.0 - 0.12 * n)
        pile.keyframe_insert(data_path="location", frame=f + 24)
        f += 24
    for obj in (ram, pile):
        if obj.animation_data and obj.animation_data.action:
            for fc in obj.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
    print(f"Scene 3 textured built: ram Z 2.6->6.0, pile sinks to "
          f"{4.0 - 0.12 * n:.2f} over {frames} frames")
    return scene


def main():
    scene = build()
    mode = os.environ.get("TEXTURED_MODE", "video")
    if mode == "stills":
        outdir = "/tmp/look1"
        os.makedirs(outdir, exist_ok=True)
        scene.render.image_settings.file_format = "PNG"
        for fr in (1, 19, 25):
            scene.frame_set(fr)
            scene.render.filepath = f"{outdir}/frame_{fr:03d}.png"
            bpy.ops.render.render(write_still=True)
            print(f"Still frame {fr} -> {outdir}/frame_{fr:03d}.png")
    else:
        out = os.environ.get("OUT", "output/diesel-scene3-textured-test.mp4")
        scene.frame_start = 1
        scene.frame_end = 144
        scene.render.image_settings.file_format = "FFMPEG"
        scene.render.ffmpeg.format = "MPEG4"
        scene.render.ffmpeg.codec = "H264"
        scene.render.filepath = out
        bpy.ops.render.render(animation=True)
        print(f"Rendered video -> {out}")


main()
