"""Shared river diorama builders — Blender ONLY, river-water project.

Layout (shared by all 7 scenes so the world reads as one place):
- X: river on the left (water strip x -9..-3.5, z ~0.15), dirt bank,
  slope rising to the high field (x +4..+7.5, z 2.6).
- Y: along the river. Camera sits at -Y, looking +Y (side view).
- Slope path A=(-3.5, 0, 0.6) -> B=(4.6, 0, 3.0), angle ~0.287 rad.

All new objects are Blender primitives + procedural materials.
Water moves by animating the Mapping node offset of its noise texture
plus small pale flow streaks travelling along the water.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.join(os.getcwd(), "blender"))
from diorama import box, cyl, set_keys  # noqa: E402
from materials import (  # noqa: E402
    _finish, _noise, _principled, _ramp, _texcoord_mapping,
    dirt_ground, hivis_orange, helmet_yellow, rock, wood_plank,
)
from diorama import dirt_strong  # noqa: E402

FPS = 24

# slope endpoints (river edge -> high field edge)
A = (-3.5, 0.0, 0.6)
B = (4.6, 0.0, 3.0)
SLOPE_ANG = math.atan2(B[2] - A[2], B[0] - A[0])  # ~0.287 rad about Y
SLOPE_LEN = math.hypot(B[0] - A[0], B[2] - A[2])


def slope_pos(t):
    """Point on the slope path for t in [0, 1] (t may go slightly out)."""
    return (A[0] + (B[0] - A[0]) * t, 0.0, A[2] + (B[2] - A[2]) * t)


# ------------------------------------------------------------- materials
def slope_dirt(name="SlopeDirt"):
    """Fine-grain dirt for the big rotated slope box: the slope is
    scaled ~8x along X, so ordinary noise stretches into wood-like
    streaks. Noise scale 25 keeps the grain fine despite the stretch."""
    mat = bpy.data.materials.new(name=name)
    bsdf = _principled(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 1.0
    tree = mat.node_tree
    noise = _noise(tree, scale=25.0, detail=3.0)
    ramp = _ramp(tree, [
        (0.0, (0.12, 0.08, 0.04, 1.0)),
        (0.45, (0.34, 0.24, 0.13, 1.0)),
        (0.75, (0.46, 0.33, 0.19, 1.0)),
        (1.0, (0.58, 0.44, 0.28, 1.0)),
    ])
    _finish(mat, bsdf, noise, bump_strength=0.6, ramp_node=ramp)
    return mat


def water_mat(name="RiverWater"):
    """Blue, semi-glossy water. Returns (mat, mapping_node) — animate
    the mapping node's Location X to make the texture flow."""
    mat = bpy.data.materials.new(name=name)
    bsdf = _principled(mat)
    bsdf.inputs["Metallic"].default_value = 0.1
    bsdf.inputs["Roughness"].default_value = 0.15
    tree = mat.node_tree
    mapping = _texcoord_mapping(tree, scale=(1.0, 3.0, 1.0))
    noise = _noise(tree, scale=4.0, detail=3.0)
    tree.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    ramp = _ramp(tree, [
        (0.0, (0.05, 0.25, 0.55, 1.0)),
        (0.5, (0.10, 0.38, 0.68, 1.0)),
        (1.0, (0.25, 0.55, 0.80, 1.0)),
    ])
    _finish(mat, bsdf, noise, bump_strength=0.35, ramp_node=ramp)
    return mat, mapping


def grass_mat(name="FieldGrass"):
    mat = bpy.data.materials.new(name=name)
    bsdf = _principled(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 1.0
    tree = mat.node_tree
    noise = _noise(tree, scale=5.0, detail=3.0)
    ramp = _ramp(tree, [
        (0.0, (0.12, 0.30, 0.06, 1.0)),
        (0.5, (0.25, 0.48, 0.12, 1.0)),
        (1.0, (0.45, 0.62, 0.20, 1.0)),
    ])
    _finish(mat, bsdf, noise, bump_strength=0.5, ramp_node=ramp)
    return mat


def bamboo_mat(name="Bamboo"):
    mat = bpy.data.materials.new(name=name)
    bsdf = _principled(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.65
    bsdf.inputs["Base Color"].default_value = (0.72, 0.78, 0.42, 1.0)
    tree = mat.node_tree
    mapping = _texcoord_mapping(tree, scale=(1.0, 1.0, 4.0))
    noise = _noise(tree, scale=6.0, detail=2.0)
    tree.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    _finish(mat, bsdf, noise, bump_strength=0.25)
    return mat


def rope_mat(name="Rope"):
    mat = bpy.data.materials.new(name=name)
    bsdf = _principled(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 1.0
    bsdf.inputs["Base Color"].default_value = (0.45, 0.32, 0.15, 1.0)
    tree = mat.node_tree
    noise = _noise(tree, scale=9.0, detail=2.0)
    _finish(mat, bsdf, noise, bump_strength=0.3)
    return mat


def streak_mat(name="FlowStreak"):
    mat = bpy.data.materials.new(name=name)
    bsdf = _principled(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.3
    bsdf.inputs["Base Color"].default_value = (0.75, 0.88, 0.95, 1.0)
    return mat


# ------------------------------------------------------------- key helpers
def rot_keys(obj, index, keys):
    """Keyframe one rotation_euler component: keys = list of
    (frame, value, easing, interp)."""
    for frame, value, easing, interp in keys:
        obj.rotation_euler[index] = value
        obj.keyframe_insert(data_path="rotation_euler", index=index,
                            frame=frame)
    if not obj.animation_data or not obj.animation_data.action:
        return
    for fc in obj.animation_data.action.fcurves:
        if fc.data_path != "rotation_euler" or fc.array_index != index:
            continue
        for i, kp in enumerate(fc.keyframe_points):
            frame, value, easing, interp = keys[i]
            kp.interpolation = interp if interp else "BEZIER"
            if easing:
                kp.easing = easing
            kp.handle_left_type = "AUTO_CLAMPED"
            kp.handle_right_type = "AUTO_CLAMPED"


def animate_flow(mapping, frames, amount=3.0):
    """Slide the water texture along X over the scene (LINEAR)."""
    for frame, x in [(1, 0.0), (frames, amount)]:
        mapping.inputs["Location"].default_value = (x, 0.0, 0.0)
        mapping.inputs["Location"].keyframe_insert(data_path="default_value",
                                                   frame=frame)
    if mapping.id_data.animation_data:
        for fc in mapping.id_data.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


# ------------------------------------------------------------- the place
def ground_and_river():
    """Dirt ground, river strip on the left, bank stones, grass tufts.
    Returns dict with 'water_mat' mapping node for flow animation."""
    out = {}
    bpy.ops.mesh.primitive_plane_add(size=22, location=(0, 0, 0))
    g = bpy.context.active_object
    g.name = "DirtGround"
    g.data.materials.append(dirt_strong())

    # river: blue glossy box, x -9..-3.5, y -9..9, top z 0.25
    wmat, mapping = water_mat()
    river = box("river", wmat, 1.0, (-6.25, 0, 0.12))
    river.scale = (5.5, 18, 0.25)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    out["river"] = river
    out["water_mapping"] = mapping

    # riverbank: low dirt ridge along the river edge
    bank = box("riverbank", dirt_ground(), 1.0, (-3.2, 0, 0.25))
    bank.scale = (0.9, 18, 0.5)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

    # stones along the bank
    import random
    rng = random.Random(11)
    for i in range(10):
        y = rng.uniform(-8, 8)
        s = rng.uniform(0.15, 0.35)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=s,
                                             location=(-3.0, y, s * 0.5))
        st = bpy.context.active_object
        st.name = f"bank stone {i+1}"
        st.data.materials.append(rock())
        st.scale = (1, rng.uniform(0.7, 1.3), 0.6)
        bpy.ops.object.transform_apply(location=False, rotation=False,
                                       scale=True)
    return out


def slope_and_fields(high=True, low=True):
    """Dirt slope up to the high field (green), plus low green fields
    beside the river. Returns dict of objects."""
    out = {}
    # slope: rotated dirt box from A to B
    mid = ((A[0] + B[0]) / 2, 0, (A[2] + B[2]) / 2 - 0.15)
    slope = box("slope", slope_dirt(), 1.0, mid, rot=(0, -SLOPE_ANG, 0))
    slope.scale = (SLOPE_LEN + 0.6, 6.0, 0.3)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    out["slope"] = slope
    if high:
        hf = box("high field", grass_mat(), 1.0, (6.0, 0, 2.75))
        hf.scale = (3.4, 7.0, 0.3)
        bpy.ops.object.transform_apply(location=False, rotation=False,
                                       scale=True)
        out["high_field"] = hf
    if low:
        lf = box("low fields", grass_mat(), 1.0, (-0.8, 0, 0.15))
        lf.scale = (4.0, 8.0, 0.3)
        bpy.ops.object.transform_apply(location=False, rotation=False,
                                       scale=True)
        out["low_fields"] = lf
    return out


def figure(loc, name="Figure"):
    """Small worker: orange body + yellow helmet. Returns (body, helmet)."""
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.22, location=loc)
    body = bpy.context.active_object
    body.name = name
    body.data.materials.append(hivis_orange())
    body.scale = (1, 1, 2.2)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=0.18, location=(loc[0], loc[1], loc[2] + 0.65))
    helm = bpy.context.active_object
    helm.name = name + " helmet"
    helm.data.materials.append(helmet_yellow())
    return body, helm


def bucket(name="bucket", water=True):
    """Wooden bucket: open cylinder + blue water disc child."""
    b = cyl(name, wood_plank(), 0.32, 0.5, (0, 0, 0.25))
    if water:
        bpy.ops.mesh.primitive_cylinder_add(radius=0.27, depth=0.06,
                                            location=(0, 0, 0.42))
        w = bpy.context.active_object
        w.name = name + " water"
        wmat, _ = water_mat(name + "Water")
        w.data.materials.append(wmat)
        w.parent = b
        w.location = (0, 0, 0.17)
    return b


def bamboo_tube(name="bamboo tube"):
    """Lightweight bamboo tube: pale cylinder, capped ends."""
    return cyl(name, bamboo_mat(), 0.16, 0.9, (0, 0, 0.45))


def trough():
    """Wooden trough from the river up the slope to the high field:
    flat base plank + two side rails, rotated to the slope angle."""
    mid = ((A[0] + B[0]) / 2, 0, (A[2] + B[2]) / 2 + 0.15)
    base = box("trough base", wood_plank(), 1.0, mid, rot=(0, -SLOPE_ANG, 0))
    base.scale = (SLOPE_LEN + 0.4, 0.9, 0.12)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for side in (-0.45, 0.45):
        # rails sit above the base, offset sideways in the slope plane
        rx = mid[0] - math.sin(SLOPE_ANG) * 0.15
        rz = mid[2] + math.cos(SLOPE_ANG) * 0.15
        rail = box("trough rail", wood_plank(), 1.0, (rx, side, rz),
                   rot=(0, -SLOPE_ANG, 0))
        rail.scale = (SLOPE_LEN + 0.4, 0.12, 0.3)
        bpy.ops.object.transform_apply(location=False, rotation=False,
                                       scale=True)
    # support posts under the trough
    for t in (0.25, 0.55, 0.85):
        x, _, z = slope_pos(t)
        cyl(f"trough post {t}", wood_plank(), 0.09, z + 0.1,
            (x, 0, (z - 0.1) / 2 + 0.05))
    return base


def rope_runs(offset=0.35):
    """Two thin rope cylinders parallel to the slope (upper/lower runs
    of a loop), offset perpendicular to the slope by +/-offset."""
    nx, nz = -math.sin(SLOPE_ANG), math.cos(SLOPE_ANG)  # slope normal
    mid = ((A[0] + B[0]) / 2, 0, (A[2] + B[2]) / 2)
    runs = []
    for s in (1, -1):
        loc = (mid[0] + nx * offset * s, 0, mid[2] + nz * offset * s)
        r = cyl("rope run", rope_mat(), 0.05, SLOPE_LEN + 0.4, loc,
                rot=(0, -SLOPE_ANG + math.pi / 2, 0))
        runs.append(r)
    return runs


def _parent_keep(pivot, child):
    """Parent child to pivot, keeping the child's world transform
    (so it orbits the pivot when the pivot rotates)."""
    bpy.context.view_layer.update()
    child.parent = pivot
    child.matrix_parent_inverse = pivot.matrix_world.inverted()


def pulley(loc, radius, name="pulley"):
    """Wooden pulley wheel: torus rim + hub + 4 spokes, parented to a
    pivot empty at loc. Rotate pivot.rotation_euler[1] (Y axis) to turn
    it. Returns the pivot empty."""
    bpy.ops.object.empty_add(location=loc)
    pivot = bpy.context.active_object
    pivot.name = name + " pivot"
    bpy.ops.mesh.primitive_torus_add(major_radius=radius, minor_radius=0.12,
                                     location=loc)
    rim = bpy.context.active_object
    rim.name = name + " rim"
    rim.data.materials.append(wood_plank())
    _parent_keep(pivot, rim)
    hub = cyl(name + " hub", wood_plank(), 0.18, 0.5, loc,
              rot=(math.pi / 2, 0, 0))
    _parent_keep(pivot, hub)
    for i in range(4):
        ang = i * math.pi / 4
        sp = cyl(name + f" spoke {i}", wood_plank(), 0.07, radius * 2,
                 loc, rot=(0, 0, ang))
        # spoke lies in the X-Z plane: rotate about Y by ang
        sp.rotation_euler = (0, ang, 0)
        sp.location = loc
        _parent_keep(pivot, sp)
    return pivot


def waterwheel(loc, radius=2.2, name="waterwheel"):
    """Huge wooden waterwheel in the stream: rim + spokes + paddles +
    8 bamboo tubes angled around the rim, all parented to a pivot.
    Rotate pivot.rotation_euler[1] to turn it. Returns pivot."""
    bpy.ops.object.empty_add(location=loc)
    pivot = bpy.context.active_object
    pivot.name = name + " pivot"
    bpy.ops.mesh.primitive_torus_add(major_radius=radius, minor_radius=0.16,
                                     location=loc)
    rim = bpy.context.active_object
    rim.name = name + " rim"
    rim.data.materials.append(wood_plank())
    _parent_keep(pivot, rim)
    bpy.ops.mesh.primitive_torus_add(major_radius=radius * 0.55,
                                     minor_radius=0.12, location=loc)
    rim2 = bpy.context.active_object
    rim2.name = name + " inner rim"
    rim2.data.materials.append(wood_plank())
    _parent_keep(pivot, rim2)
    hub = cyl(name + " hub", wood_plank(), 0.25, 0.8, loc,
              rot=(math.pi / 2, 0, 0))
    _parent_keep(pivot, hub)
    for i in range(6):
        ang = i * math.pi / 3
        sp = cyl(name + f" spoke {i}", wood_plank(), 0.09, radius * 2,
                 loc, rot=(0, ang, 0))
        _parent_keep(pivot, sp)
        # paddle at the rim, sticking out along Y
        px = loc[0] + radius * math.cos(ang)
        pz = loc[2] + radius * math.sin(ang)
        pad = box(name + f" paddle {i}", wood_plank(), 0.15,
                  (px, loc[1], pz))
        pad.scale = (4.0, 5.0, 1)
        bpy.ops.object.transform_apply(location=False, rotation=False,
                                       scale=True)
        _parent_keep(pivot, pad)
        # bamboo tube angled around the rim (scoops water as it turns)
        tx = loc[0] + (radius - 0.1) * math.cos(ang + 0.4)
        tz = loc[2] + (radius - 0.1) * math.sin(ang + 0.4)
        tube = cyl(name + f" tube {i}", bamboo_mat(), 0.16, 0.9,
                   (tx, loc[1] + 0.35, tz), rot=(0.5, 0, ang))
        _parent_keep(pivot, tube)
    # support posts + axle beam
    for y in (-0.9, 0.9):
        cyl(name + " post", wood_plank(), 0.14, loc[2] + 0.5,
            (loc[0], y, (loc[2]) / 2))
    return pivot


def move_figure(body, helmet, keys):
    """Keyframe body + helmet along the same path. keys: list of
    (frame, (x, y, z), easing, interp) for the BODY centre; the
    helmet rides 0.65 above."""
    set_keys(body, "location", keys)
    hkeys = [(f, (x, y, z + 0.65), e, i) for f, (x, y, z), e, i in keys]
    set_keys(helmet, "location", hkeys)


def flow_streaks(a, b, n, frames, y=0.0, size=0.5, mat=None):
    """n pale streaks travelling a -> b once, staggered, over the scene.
    a, b are (x, y, z) points; streaks move linearly. Returns list."""
    m = mat or streak_mat()
    out = []
    for i in range(n):
        t0 = -i / n
        p0 = (a[0] + (b[0] - a[0]) * t0, y, a[2] + (b[2] - a[2]) * t0)
        p1 = (a[0] + (b[0] - a[0]) * (1 - i / n), y,
              a[2] + (b[2] - a[2]) * (1 - i / n))
        s = box(f"flow streak {i+1}", m, 0.2, p0)
        s.scale = (size * 2.5, 0.8, 1)
        bpy.ops.object.transform_apply(location=False, rotation=False,
                                       scale=True)
        set_keys(s, "location", [
            (1, p0, None, "LINEAR"),
            (frames, p1, None, "LINEAR"),
        ])
        out.append(s)
    return out
