"""Shared helpers for the 7 river v3 scenes — Blender ONLY.

World: river_diorama.setup_sky() + build_environment() (approved stills).
The trough/rope/bucket path follows the NEW terrain (terrain_h): a
segmented trough hugging the ground from the riverbank (x=-3.2) up the
grassy slope to the high field (x=5.2), instead of the old straight
slope_pos() line which would float metres above the low field.

Render contract (env vars):
  (none)              full scene -> projects/river-water/video-v3/scene-0X.mp4
  RIVER_STILL=1       1 PNG at mid frame -> /tmp/v3still-sceneX.png
  RIVER_FRAMES=A:B    frame range -> .../scene-0X-partA-B.mp4
  RIVER_TAA=N         Eevee taa_render_samples (default 1)
Eevee (BLENDER_EEVEE on 4.0.2), 720x720, 24fps, FFMPEG MPEG4/H264.
Run from ~/workspace/video-system.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.join(os.getcwd(), "blender"))
from diorama import box, clear, cyl, make_camera, set_keys  # noqa: E402
from materials import painted_metal, wood_plank  # noqa: E402
from river_common import (  # noqa: E402
    _parent_keep, animate_flow, move_figure, rope_mat,
)
from river_diorama import (  # noqa: E402
    RIVER_BED, build_environment, river_cx, setup_sky, terrain_h,
)

FPS = 24
PATH_X0, PATH_X1 = -3.2, 5.2   # trough path: riverbank -> high field


# ------------------------------------------------------------------- world
def setup_world(frames):
    """Clear, sky/sun, full diorama, animated river flow. Returns env."""
    clear()
    setup_sky()
    env = build_environment()
    animate_flow(env["water_mapping"], frames, 3.0)
    return env


def ground_z(x, y=0.0):
    """Smooth terrain height (terrain_h without its noise wobble), so
    paths/trough segments don't jitter."""
    d = abs(x - river_cx(y))
    if d < 2.2:
        return RIVER_BED
    base = 0.25
    if x > 1.0:
        t = min(1.0, (x - 1.0) / 4.0)
        base = 0.25 + t * t * (3 - 2 * t) * (2.9 - 0.25)
    if x > 5.0:
        base = 2.9
    if d < 3.2:
        base = RIVER_BED + (d - 2.2) * (base - RIVER_BED)
    return base


def fig_z(x, y):
    """Figure body-centre height standing on the actual terrain."""
    return terrain_h(x, y) + 0.48


def path_point(t, y=0.0, lift=0.35):
    """Point on the trough path, t in [0,1] riverbank -> high field."""
    x = PATH_X0 + (PATH_X1 - PATH_X0) * t
    return (x, y, ground_z(x, y) + lift)


# ------------------------------------------------------------------- props
def beam(p1, p2, radius, mat, name="beam"):
    """Cylinder between two points (ropes, posts, braces)."""
    a, b = Vector(p1), Vector(p2)
    mid = (a + b) / 2
    obj = cyl(name, mat, radius, (b - a).length, tuple(mid))
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(
        (b - a).normalized())
    return obj


def trough_v3(y=0.0, lift=0.35, segments=14):
    """Segmented wooden trough following the terrain: base + 2 rails
    per segment, posts down to the ground."""
    wood = wood_plank()
    pts = [path_point(i / segments, y, lift) for i in range(segments + 1)]
    for i in range(segments):
        a, b = pts[i], pts[i + 1]
        mx, mz = (a[0] + b[0]) / 2, (a[2] + b[2]) / 2
        ang = math.atan2(b[2] - a[2], b[0] - a[0])
        seg_len = math.hypot(b[0] - a[0], b[2] - a[2]) + 0.08
        base = box("trough base", wood, 1.0, (mx, y, mz), rot=(0, -ang, 0))
        base.scale = (seg_len, 0.7, 0.1)
        bpy.ops.object.transform_apply(location=False, rotation=False,
                                       scale=True)
        for side in (-0.35, 0.35):
            rail = box("trough rail", wood, 1.0,
                       (mx, y + side, mz + 0.16), rot=(0, -ang, 0))
            rail.scale = (seg_len, 0.1, 0.32)
            bpy.ops.object.transform_apply(location=False, rotation=False,
                                           scale=True)
    for i in range(0, segments + 1, 3):
        x, _, z = pts[i]
        gz = terrain_h(x, y)
        if z - gz > 0.15:
            cyl("trough post", wood, 0.09, z - gz, (x, y, (z + gz) / 2))
    return pts


def rope_runs_v3(segments=14):
    """Rope loop: upper run over the trough centre (y=0, lift 0.62),
    return run on the camera side (y=-0.85, lift 0.2) so it stays
    visible instead of hiding under the slope."""
    rope = rope_mat()
    for y, lift in ((0.0, 0.62), (-0.85, 0.2)):
        pts = [path_point(i / segments, y, lift)
               for i in range(segments + 1)]
        for i in range(segments):
            beam(pts[i], pts[i + 1], 0.035, rope, "rope run")


def pulley_v3(loc, radius, name="pulley"):
    """Wooden pulley with the rim in the X-Z plane (facing camera),
    parented to a pivot; rotate pivot.rotation_euler[1] to turn.
    A-frame posts down to the terrain. Returns pivot."""
    bpy.ops.object.empty_add(location=loc)
    pivot = bpy.context.active_object
    pivot.name = name + " pivot"
    wood = wood_plank()
    bpy.ops.mesh.primitive_torus_add(major_radius=radius, minor_radius=0.12,
                                     location=loc,
                                     rotation=(math.pi / 2, 0, 0))
    rim = bpy.context.active_object
    rim.name = name + " rim"
    rim.data.materials.append(wood)
    _parent_keep(pivot, rim)
    hub = cyl(name + " hub", wood, 0.18, 0.55, loc, rot=(math.pi / 2, 0, 0))
    _parent_keep(pivot, hub)
    for i in range(4):
        ang = i * math.pi / 4
        sp = cyl(name + f" spoke {i}", wood, 0.07, radius * 2, loc,
                 rot=(0, ang, 0))
        _parent_keep(pivot, sp)
    for dy in (-0.45, 0.45):
        for dx in (-0.55, 0.55):
            foot = (loc[0] + dx, loc[1] + dy,
                    terrain_h(loc[0] + dx, loc[1] + dy))
            beam(foot, (loc[0], loc[1] + dy, loc[2]), 0.09, wood,
                 name + " support")
    return pivot


def bob_figure(body, helm, x, y, frames, period=24, amp=0.08, sway=0.0):
    """Figure standing at (x, y), bobbing (digging / pulling / straining)."""
    z0 = fig_z(x, y)
    keys = [(1, (x, y, z0), None, "LINEAR")]
    f = period // 2
    k = 0
    while f < frames:
        keys.append((f, (x + (sway if k % 2 else -sway), y,
                         z0 - (amp if k % 2 == 0 else 0.0)),
                     None, "LINEAR"))
        f += period // 2
        k += 1
    keys.append((frames, (x, y, z0), None, "LINEAR"))
    move_figure(body, helm, keys)


# ------------------------------------------------------------------ camera
def camera_v3(frames, loc1, loc2, tgt1, tgt2, lens=35):
    """High wide camera (approved-still style) with a slow move."""
    cam, target = make_camera(loc1, tgt1)
    cam.data.lens = lens
    set_keys(cam, "location", [(1, loc1, None, None),
                               (frames, loc2, None, None)])
    set_keys(target, "location", [(1, tgt1, None, None),
                                  (frames, tgt2, None, None)])
    return cam, target


# ------------------------------------------------------------------ render
def render_v3(frames, scene_no):
    """Eevee render per the env-var contract in the module docstring."""
    outdir = os.path.join(os.getcwd(), "projects/river-water/video-v3")
    os.makedirs(outdir, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = int(os.environ.get("RIVER_TAA", "1"))
    scene.render.resolution_x = 720
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.fps = FPS
    scene.frame_start = 1
    scene.frame_end = frames

    if os.environ.get("RIVER_STILL") == "1":
        mid = max(1, frames // 2)
        scene.frame_set(mid)
        scene.render.image_settings.file_format = "PNG"
        scene.render.filepath = f"/tmp/v3still-scene{scene_no}.png"
        bpy.ops.render.render(write_still=True)
        print(f"Still frame {mid} -> {scene.render.filepath}")
        return

    rng = os.environ.get("RIVER_FRAMES")
    if rng:
        start, end = (int(v) for v in rng.split(":"))
        scene.frame_start, scene.frame_end = start, end
        out = os.path.join(
            outdir, f"scene-{scene_no:02d}-part{start}-{end}.mp4")
    else:
        out = os.path.join(outdir, f"scene-{scene_no:02d}.mp4")
    scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.filepath = out
    bpy.ops.render.render(animation=True)
    print(f"Rendered -> {out}")


def tint_bucket(b):
    """Dark-stained bucket so it reads against the pale trough."""
    b.data.materials[0] = painted_metal((0.42, 0.18, 0.07, 1.0),
                                        "BucketDarkWood")
    return b
