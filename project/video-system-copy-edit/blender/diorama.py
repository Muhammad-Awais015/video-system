"""Shared textured-diorama builder for the diesel v2 scenes — Blender ONLY.

Fixes the known flaws of blender/scene3_textured.py:
- dirt ground: two-scale noise (large patches + fine grain) + scattered
  dirt clods, so the ground is visibly varied, not flat tan.
- guide rods: radius 0.08 -> 0.16, galvanised blue-grey steel instead of
  near-white polished steel, so they read on camera.
- scaffold diagonal brace: computed to connect the bottom of one post
  to the top of the other, in the scaffold plane (X-Z), not floating
  in mid-air in front of the frame.
- pile: depth 6 (top Z 6.0), not 8, and cameras are pulled back so the
  pile top stays in frame.
- anvil: lighter grey iron (0.34) instead of near-black cast iron.
- ram: rust ramp shifted so orange rust patches actually show.
- dust puff + impact flash helpers (cheap Eevee: scaling spheres).

Every v2 scene script imports this module and only adds its own
animation. Run from ~/workspace/video-system so the relative
sys.path insert finds blender/materials.py.
"""
import math
import os
import random
import sys

import bpy

sys.path.insert(0, os.path.join(os.getcwd(), "blender"))
from materials import (  # noqa: E402
    _finish, _noise, _principled, _ramp, cast_iron, concrete,
    galvanised_steel, helmet_yellow, hivis_orange, painted_metal,
    polished_steel, rock, rusted_steel, safety_yellow, wood_plank,
)

FPS = 24


# ------------------------------------------------------------------ helpers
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


def set_keys(obj, data_path, keys):
    """keys: list of (frame, value, easing_or_None, interp_or_None).
    Easing is set on the keyframe that STARTS the segment to the next
    key (Blender semantics). interp defaults to BEZIER."""
    for frame, value, easing, interp in keys:
        if data_path == "location":
            obj.location = value
        elif data_path == "scale":
            obj.scale = value
        obj.keyframe_insert(data_path=data_path, frame=frame)
    if not obj.animation_data or not obj.animation_data.action:
        return
    for fc in obj.animation_data.action.fcurves:
        if fc.data_path != data_path:
            continue
        for i, kp in enumerate(fc.keyframe_points):
            frame, value, easing, interp = keys[i]
            kp.interpolation = interp if interp else "BEZIER"
            if easing:
                kp.easing = easing
            kp.handle_left_type = "AUTO_CLAMPED"
            kp.handle_right_type = "AUTO_CLAMPED"


def emit_mat(name, color, strength):
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
    bsdf.inputs["Emission Strength"].default_value = strength
    return m


# ------------------------------------------------------- fixed materials
def dirt_strong(name="DirtGroundStrong"):
    """Two-scale dirt: large dark/light patches + fine grain, strong bump.
    The old dirt_ground() read as flat tan because its ramp sat in a
    narrow mid-range; this one spans dark damp (0.10) to dusty (0.58)."""
    mat = bpy.data.materials.new(name=name)
    bsdf = _principled(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 1.0
    tree = mat.node_tree
    n1 = _noise(tree, scale=3.0, detail=3.0)
    r1 = _ramp(tree, [
        (0.0, (0.10, 0.06, 0.03, 1.0)),
        (0.45, (0.32, 0.22, 0.12, 1.0)),
        (0.75, (0.45, 0.32, 0.18, 1.0)),
        (1.0, (0.58, 0.44, 0.28, 1.0)),
    ])
    tree.links.new(n1.outputs["Fac"], r1.inputs["Fac"])
    n2 = _noise(tree, scale=14.0, detail=2.0)
    r2 = _ramp(tree, [
        (0.0, (0.18, 0.12, 0.07, 1.0)),
        (0.5, (0.38, 0.27, 0.16, 1.0)),
        (1.0, (0.52, 0.40, 0.25, 1.0)),
    ])
    tree.links.new(n2.outputs["Fac"], r2.inputs["Fac"])
    mix = tree.nodes.new("ShaderNodeMixRGB")
    mix.blend_type = "MIX"
    mix.inputs[0].default_value = 0.5
    tree.links.new(r1.outputs["Color"], mix.inputs[1])
    tree.links.new(r2.outputs["Color"], mix.inputs[2])
    tree.links.new(mix.outputs["Color"], bsdf.inputs["Base Color"])
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.8
    bump.inputs["Distance"].default_value = 0.5
    tree.links.new(n1.outputs["Fac"], bump.inputs["Height"])
    tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def ram_steel(name="RamSteel"):
    """Rusted steel with the rust ramp shifted down so orange patches
    actually show (old rusted_steel() only rusted at Fac > 0.8, which
    Noise almost never reaches — the ram read as flat grey)."""
    mat = bpy.data.materials.new(name=name)
    bsdf = _principled(mat)
    bsdf.inputs["Metallic"].default_value = 0.85
    bsdf.inputs["Roughness"].default_value = 0.5
    tree = mat.node_tree
    noise = _noise(tree, scale=6.0, detail=3.0)
    ramp = _ramp(tree, [
        (0.0, (0.15, 0.15, 0.16, 1.0)),
        (0.35, (0.30, 0.28, 0.26, 1.0)),
        (0.55, (0.58, 0.28, 0.09, 1.0)),
        (0.75, (0.42, 0.18, 0.06, 1.0)),
        (1.0, (0.25, 0.12, 0.05, 1.0)),
    ])
    _finish(mat, bsdf, noise, bump_strength=0.4, ramp_node=ramp)
    return mat


def anvil_iron(name="AnvilIron"):
    """Lighter grey iron (0.34) — old cast_iron() at 0.08 was near-black."""
    mat = bpy.data.materials.new(name=name)
    bsdf = _principled(mat)
    bsdf.inputs["Metallic"].default_value = 0.7
    bsdf.inputs["Roughness"].default_value = 0.6
    bsdf.inputs["Base Color"].default_value = (0.34, 0.34, 0.36, 1.0)
    tree = mat.node_tree
    noise = _noise(tree, scale=5.0, detail=2.0)
    _finish(mat, bsdf, noise, bump_strength=0.3)
    return mat


def clod_mat(name="DirtClod"):
    mat = bpy.data.materials.new(name=name)
    bsdf = _principled(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 1.0
    bsdf.inputs["Base Color"].default_value = (0.26, 0.17, 0.09, 1.0)
    tree = mat.node_tree
    noise = _noise(tree, scale=8.0, detail=2.0)
    _finish(mat, bsdf, noise, bump_strength=0.5)
    return mat


def dust_mat(name="Dust"):
    mat = bpy.data.materials.new(name=name)
    bsdf = _principled(mat)
    bsdf.inputs["Base Color"].default_value = (0.62, 0.52, 0.38, 1.0)
    bsdf.inputs["Roughness"].default_value = 1.0
    return mat


# ------------------------------------------------------------- world/light
def setup_world_lights():
    scene = bpy.context.scene
    world = bpy.data.worlds.new("SkyWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.55, 0.72, 0.90, 1.0)
    bg.inputs["Strength"].default_value = 0.6
    bpy.ops.object.light_add(type="SUN", location=(5, -6, 10))
    sun = bpy.context.active_object
    sun.data.energy = 3.0
    sun.data.color = (1.0, 0.85, 0.65)
    bpy.ops.object.light_add(type="AREA", location=(-5, -3, 5))
    fill = bpy.context.active_object
    fill.data.energy = 120
    fill.data.size = 5
    fill.data.color = (0.7, 0.8, 1.0)
    return sun, fill


def make_camera(loc, target_loc):
    bpy.ops.object.empty_add(location=target_loc)
    target = bpy.context.active_object
    target.name = "CameraTarget"
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.active_object
    cam.name = "Camera"
    con = cam.constraints.new("TRACK_TO")
    con.target = target
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    bpy.context.scene.camera = cam
    return cam, target


def render_settings(frames, outpath):
    scene = bpy.context.scene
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
    scene.render.fps = FPS
    scene.frame_start = 1
    scene.frame_end = frames
    scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.filepath = outpath
    return scene


# -------------------------------------------------------------- the site
def site(figure=True, scaffold=True, barrels=True, planks=True,
         stones=10, clods=18):
    """Construction-site diorama. Returns dict of named objects."""
    out = {}
    bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, 0))
    out["ground"] = add(dirt_strong(), "DirtGround")
    pad = box("ConcretePad", concrete(), 6, (0, 0, 0.05))
    pad.scale = (1, 1, 0.033)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    out["pad"] = pad

    if scaffold:
        cyl("scaffold L", safety_yellow(), 0.12, 8, (-3.5, 2.5, 4))
        cyl("scaffold R", safety_yellow(), 0.12, 8, (3.5, 2.5, 4))
        top = box("scaffold top", safety_yellow(), 0.3, (0, 2.5, 7.8))
        top.scale = (25, 1, 1)
        bpy.ops.object.transform_apply(location=False, rotation=False,
                                       scale=True)
        # FIXED brace: connects bottom of left post (-3.5, 2.5, 0.3) to
        # top of right post (3.5, 2.5, 7.8), in the scaffold plane.
        # Length sqrt(7^2 + 7.5^2) = 10.26; rotation about Y by
        # asin(7/10.26) = 0.75 rad. Both ends touch a post.
        brace = box("scaffold brace", safety_yellow(), 0.25, (0, 2.5, 4.05),
                    rot=(0, 0.75, 0))
        brace.scale = (1, 1, 41.0)
        bpy.ops.object.transform_apply(location=False, rotation=False,
                                       scale=True)
        out["scaffold"] = brace

    if planks:
        for i in range(4):
            p = box(f"plank {i+1}", wood_plank(), 0.12,
                    (-3.5, -1.0, 0.2 + i * 0.14), rot=(0, 0, 0.05 * (i % 2)))
            p.scale = (18, 4, 1)
            bpy.ops.object.transform_apply(location=False, rotation=False,
                                           scale=True)

    rng = random.Random(7)
    for i in range(stones):
        ang = rng.uniform(0, 6.28)
        rad = rng.uniform(3.2, 6.0)
        x, y = rad * math.cos(ang), rad * math.sin(ang)
        s = rng.uniform(0.15, 0.4)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=s, location=(x, y, s * 0.5))
        st = add(rock(), f"stone {i+1}")
        st.scale = (1, rng.uniform(0.7, 1.3), 0.6)
        bpy.ops.object.transform_apply(location=False, rotation=False,
                                       scale=True)
    for i in range(clods):
        ang = rng.uniform(0, 6.28)
        rad = rng.uniform(3.2, 6.5)
        x, y = rad * math.cos(ang), rad * math.sin(ang)
        s = rng.uniform(0.12, 0.3)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=s, location=(x, y, s * 0.4))
        cl = add(clod_mat(), f"dirt clod {i+1}")
        cl.scale = (1, rng.uniform(0.7, 1.4), 0.45)
        bpy.ops.object.transform_apply(location=False, rotation=False,
                                       scale=True)

    if barrels:
        cyl("barrel blue", painted_metal((0.1, 0.25, 0.7, 1.0), "BarrelBlue"),
            0.45, 1.1, (3.5, 1.5, 0.55))
        cyl("barrel red", painted_metal((0.7, 0.15, 0.1, 1.0), "BarrelRed"),
            0.45, 1.1, (4.3, 0.6, 0.55))

    if figure:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.22,
                                             location=(2.4, 2.0, 0.7))
        fig = add(hivis_orange(), "Figure")
        fig.scale = (1, 1, 2.2)
        bpy.ops.object.transform_apply(location=False, rotation=False,
                                       scale=True)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.18,
                                             location=(2.4, 2.0, 1.35))
        helm = add(helmet_yellow(), "Helmet")
        out["figure"] = fig
        out["helmet"] = helm
    return out


# -------------------------------------------------------------- the machine
def machine(pile_depth=6.0, pile_z=3.0):
    """Ram + anvil + steel pile + guide rods. Pile top Z = pile_z +
    pile_depth/2 = 6.0 by default, so a pulled-back camera keeps it
    in frame. Rods are 0.16 radius galvanised steel (was 0.08
    near-white polished — barely visible)."""
    out = {}
    out["pile"] = cyl("steel pile", galvanised_steel(), 0.6, pile_depth,
                      (0, 0, pile_z))
    out["anvil"] = box("anvil", anvil_iron(), 1.6, (0, 0, 1.2))
    out["ram"] = box("ram", ram_steel(), 1.2, (0, 0, 2.6))
    out["rodL"] = cyl("guide rod L", galvanised_steel(), 0.16, 7,
                      (-0.9, 0, 3.5))
    out["rodR"] = cyl("guide rod R", galvanised_steel(), 0.16, 7,
                      (0.9, 0, 3.5))
    return out


# ------------------------------------------------------- flash + dust
def flash_obj(loc=(0, 0, 2.1), radius=0.7):
    """Impact flash: emissive orange sphere, invisible (scale 0.1)
    until keyed. Radius 0.7 and a slight offset toward the camera
    (y - 0.25) so the burst sticks out beyond the ram's +-0.6 face —
    the old 0.5 sphere sat entirely inside the ram/anvil overlap and
    was invisible at impact."""
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=radius, location=(loc[0], loc[1] - 0.25, loc[2]))
    fl = add(emit_mat("FlashMat", (1.0, 0.35, 0.05), 4.0), "Flash")
    fl.scale = (0.1, 0.1, 0.1)
    fl.keyframe_insert(data_path="scale", frame=1)
    return fl


def flash_keys(flash, impacts, peak=1.0, fade=6):
    """Pop the flash at each impact frame, fade over `fade` frames."""
    keys = [(1, (0.1, 0.1, 0.1), None, "LINEAR")]
    for f in impacts:
        keys += [(f - 1, (0.1, 0.1, 0.1), None, "LINEAR"),
                 (f, (peak, peak, peak), None, "LINEAR"),
                 (f + fade, (0.1, 0.1, 0.1), None, "LINEAR")]
    set_keys(flash, "scale", keys)


def dust_puffs(cx=0.0, cy=0.0):
    """3 pale dust spheres at the pile base, invisible until keyed."""
    puffs = []
    for i, (dx, dy, peak) in enumerate(
            [(0.8, 0.4, 1.0), (-0.7, 0.6, 0.8), (0.2, -0.8, 0.65)]):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.45,
                                             location=(cx + dx, cy + dy, 0.3))
        p = add(dust_mat(), f"DustPuff{i+1}")
        p.scale = (0.1, 0.1, 0.1)
        p.keyframe_insert(data_path="scale", frame=1)
        puffs.append((p, peak))
    return puffs


def dust_keys(puffs, impacts):
    """At each impact: puff scales up in 4 frames, fades by +10."""
    for p, peak in puffs:
        keys = [(1, (0.1, 0.1, 0.1), None, "LINEAR")]
        for f in impacts:
            keys += [(f - 1, (0.1, 0.1, 0.1), None, "LINEAR"),
                     (f + 4, (peak, peak, peak * 0.6), None, "LINEAR"),
                     (f + 10, (0.1, 0.1, 0.1), None, "LINEAR")]
        set_keys(p, "scale", keys)


def sink_keys(obj, start_z, impacts, step=0.25, frames_end=240, loc=(0, 0)):
    """Object sinks `step` in ONE frame at each impact (LINEAR, sudden),
    and never comes back up. `loc` is the object's fixed (x, y) —
    MUST be passed when the machine is not at the origin (scene 5's
    hammer set sits at x=-7; the old version hardcoded (0,0) and
    teleported its pile/anvil to the origin, through the engine)."""
    keys = [(1, (loc[0], loc[1], start_z), None, "LINEAR")]
    z = start_z
    for f in impacts:
        keys.append((f - 1, (loc[0], loc[1], z), None, "LINEAR"))
        z -= step
        keys.append((f, (loc[0], loc[1], z), None, "LINEAR"))
    keys.append((frames_end, (loc[0], loc[1], z), None, "LINEAR"))
    set_keys(obj, "location", keys)
    return z


# ------------------------------------------------------- render / stills
def render_or_stills(scene, outpath, still_frames=()):
    """If STILLS env var is set, render only the listed frames as PNGs
    to /tmp/v2check/ instead of the full video (framing check)."""
    stills = os.environ.get("STILLS")
    if stills:
        outdir = "/tmp/v2check"
        os.makedirs(outdir, exist_ok=True)
        scene.render.image_settings.file_format = "PNG"
        tag = os.path.basename(outpath).replace(".mp4", "")
        for fr in still_frames:
            scene.frame_set(fr)
            scene.render.filepath = f"{outdir}/{tag}_f{fr:03d}.png"
            bpy.ops.render.render(write_still=True)
            print(f"Still frame {fr} -> {outdir}/{tag}_f{fr:03d}.png")
        return
    bpy.ops.render.render(animation=True)
    print(f"Rendered video -> {outpath}")
