"""River v3 — rebuilt shared environment, Blender ONLY.

Closes the gaps listed in RIVER_GAP.md. What changed vs river_common.py:

- Terrain is ONE displaced mesh, not boxes: a winding riverbed, dirt
  banks, a grassy slope and dirt fields flow into each other, so nothing
  reads as a floating plank and there is no dark shadow slab under a
  field box. Per-face materials: dirt / grass / riverbed sand.
- The river WINDS (sine curve along Y), is wider, more saturated blue,
  and has white foam streaks + rocks poking out of the water.
- Fields are brown dirt with HUNDREDS of individual rice tufts
  (small tilted cones, two greens, in neat rows) — not a green slab.
- The world is lived in: a house with a tiled roof + stone wall, wooden
  picket fences, trees, a garden, rocks, grass tufts, dirt paths, sky
  with clouds, warm sun.
- Camera is HIGH and WIDE, looking down at the diorama like the
  original — not a low side view with half the frame empty sky.
- The waterwheel is thicker (rim, spokes, paddles, hub, bamboo tubes
  actually ON the rim) with a wooden aqueduct channel that carries
  blue water to the high field, on posts that reach the ground.

Layout keeps river_common's coordinates (river x ~-9..-3, slope up to
high field x +4..+7.5) so the 7 scene scripts can adopt it later.

Mass scatter (rice tufts, grass, rocks, trees) uses linked copies of a
few shared meshes — fast to build, light to render.
"""
import math
import os
import random
import sys

import bpy

sys.path.insert(0, os.path.join(os.getcwd(), "blender"))
from diorama import box, clear, cyl, make_camera  # noqa: E402
from materials import (  # noqa: E402
    _finish, _noise, _principled, _ramp, dirt_ground, rock, wood_plank,
)
from river_common import grass_mat, slope_dirt, water_mat  # noqa: E402

FPS = 24

# river centreline: xc(y) = -6.2 + sin(y * 0.35)
RIVER_CX = -6.2
RIVER_HALF = 3.0   # water ribbon half-width
RIVER_BED = -0.5
WATER_Z = 0.18


def river_cx(y):
    return RIVER_CX + 1.0 * math.sin(y * 0.35)


# ---------------------------------------------------------------- materials
def water_v3(name="RiverWaterV3"):
    """More saturated blue than river_common's water: the original's
    river is vivid, ours was pale. Roughness 0.08 for a glossy look."""
    mat, mapping = water_mat(name)
    tree = mat.node_tree
    bsdf = tree.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.08
    ramp = None
    for node in tree.nodes:
        if node.type == "VALTORGB":
            ramp = node
    if ramp is not None:
        stops = [(0.0, (0.01, 0.18, 0.55, 1.0)),
                 (0.5, (0.05, 0.35, 0.80, 1.0)),
                 (1.0, (0.12, 0.50, 0.92, 1.0))]
        cr = ramp.color_ramp
        while len(cr.elements) < len(stops):
            cr.elements.new(0.5)
        for el, (pos, col) in zip(cr.elements, stops):
            el.position = pos
            el.color = col
    return mat, mapping


def foam_mat(name="FoamWhite", alpha=1.0):
    mat = bpy.data.materials.new(name=name)
    bsdf = _principled(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.35
    bsdf.inputs["Base Color"].default_value = (0.96, 0.98, 1.0, 1.0)
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
        mat.blend_method = "BLEND"
    return mat


def leaf_mat(name="LeafGreen"):
    mat = bpy.data.materials.new(name=name)
    bsdf = _principled(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.9
    tree = mat.node_tree
    noise = _noise(tree, scale=4.0, detail=2.0)
    ramp = _ramp(tree, [
        (0.0, (0.10, 0.28, 0.05, 1.0)),
        (0.5, (0.20, 0.45, 0.10, 1.0)),
        (1.0, (0.32, 0.58, 0.16, 1.0)),
    ])
    _finish(mat, bsdf, noise, bump_strength=0.3, ramp_node=ramp)
    return mat


def rice_mat_a(name="RiceGreen"):
    mat = bpy.data.materials.new(name=name)
    bsdf = _principled(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.85
    bsdf.inputs["Base Color"].default_value = (0.32, 0.55, 0.12, 1.0)
    return mat


def rice_mat_b(name="RiceYellowGreen"):
    mat = bpy.data.materials.new(name=name)
    bsdf = _principled(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.85
    bsdf.inputs["Base Color"].default_value = (0.55, 0.62, 0.18, 1.0)
    return mat


def trunk_mat(name="TrunkBrown"):
    mat = bpy.data.materials.new(name=name)
    bsdf = _principled(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 1.0
    bsdf.inputs["Base Color"].default_value = (0.35, 0.22, 0.12, 1.0)
    return mat


def wall_mat(name="CreamWall"):
    mat = bpy.data.materials.new(name=name)
    bsdf = _principled(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.9
    bsdf.inputs["Base Color"].default_value = (0.92, 0.87, 0.76, 1.0)
    return mat


def roof_mat(name="RoofGrey"):
    mat = bpy.data.materials.new(name=name)
    bsdf = _principled(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.85
    tree = mat.node_tree
    noise = _noise(tree, scale=6.0, detail=3.0)
    ramp = _ramp(tree, [
        (0.0, (0.25, 0.27, 0.32, 1.0)),
        (0.5, (0.38, 0.40, 0.46, 1.0)),
        (1.0, (0.52, 0.54, 0.58, 1.0)),
    ])
    _finish(mat, bsdf, noise, bump_strength=0.4, ramp_node=ramp)
    return mat


def slope_mat(name="SlopeGrassyDirt"):
    """FIX 1 — the old slope was one flat green material and read as a
    green carpet / ramp. This one is patchy: dirt and grass mixed by
    large-scale noise, so the hillside reads as grassy dirt."""
    mat = bpy.data.materials.new(name=name)
    bsdf = _principled(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 1.0
    tree = mat.node_tree
    n1 = _noise(tree, scale=2.0, detail=3.0)
    r1 = _ramp(tree, [
        (0.0, (0.28, 0.20, 0.11, 1.0)),   # dirt patches
        (0.45, (0.30, 0.30, 0.12, 1.0)),  # dry grass
        (0.75, (0.20, 0.38, 0.10, 1.0)),  # green grass
        (1.0, (0.14, 0.32, 0.07, 1.0)),   # dark green
    ])
    tree.links.new(n1.outputs["Fac"], r1.inputs["Fac"])
    n2 = _noise(tree, scale=10.0, detail=2.0)
    r2 = _ramp(tree, [
        (0.0, (0.20, 0.16, 0.09, 1.0)),
        (0.5, (0.32, 0.30, 0.13, 1.0)),
        (1.0, (0.24, 0.40, 0.12, 1.0)),
    ])
    tree.links.new(n2.outputs["Fac"], r2.inputs["Fac"])
    mix = tree.nodes.new("ShaderNodeMixRGB")
    mix.blend_type = "MIX"
    mix.inputs[0].default_value = 0.5
    tree.links.new(r1.outputs["Color"], mix.inputs[1])
    tree.links.new(r2.outputs["Color"], mix.inputs[2])
    tree.links.new(mix.outputs["Color"], bsdf.inputs["Base Color"])
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.7
    bump.inputs["Distance"].default_value = 0.5
    tree.links.new(n1.outputs["Fac"], bump.inputs["Height"])
    tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def sand_mat(name="RiverbedSand"):
    mat = bpy.data.materials.new(name=name)
    bsdf = _principled(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 1.0
    tree = mat.node_tree
    noise = _noise(tree, scale=8.0, detail=3.0)
    ramp = _ramp(tree, [
        (0.0, (0.16, 0.12, 0.08, 1.0)),
        (0.5, (0.30, 0.23, 0.14, 1.0)),
        (1.0, (0.45, 0.36, 0.23, 1.0)),
    ])
    _finish(mat, bsdf, noise, bump_strength=0.5, ramp_node=ramp)
    return mat


# ------------------------------------------------------------------- helpers
def _linked(mesh, mat, name, loc, rot=(0, 0, 0), scale=(1, 1, 1)):
    """Cheap scatter: a new object sharing `mesh` (one mesh, many
    objects). Materials live on the mesh, so each mesh carries exactly
    one material — pass mat the first time a mesh is used."""
    if mat is not None and len(mesh.materials) == 0:
        mesh.materials.append(mat)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = rot
    obj.scale = scale
    return obj


def _base_mesh(kind, name):
    """Create one throwaway primitive and keep its mesh as the shared
    template for linked copies."""
    if kind == "cone":
        bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.05,
                                        radius2=0.0, depth=0.55)
    elif kind == "rock":
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0)
    elif kind == "trunk":
        bpy.ops.mesh.primitive_cylinder_add(radius=0.16, depth=1.6)
    elif kind == "canopy":
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0)
    elif kind == "post":
        bpy.ops.mesh.primitive_cube_add(size=1.0)
    obj = bpy.context.active_object
    obj.name = name
    mesh = obj.data
    bpy.data.objects.remove(obj, do_unlink=True)
    return mesh


# ------------------------------------------------------------------- terrain
def terrain_h(x, y):
    """Height of the single terrain mesh."""
    xc = river_cx(y)
    d = abs(x - xc)
    if d < 2.2:
        return RIVER_BED
    base = 0.25
    if x > 1.0:
        t = min(1.0, (x - 1.0) / 4.0)
        s = t * t * (3 - 2 * t)
        base = 0.25 + s * (2.9 - 0.25)
    if x > 5.0:
        base = 2.9
    if d < 3.2:
        t = (d - 2.2) / 1.0
        base = RIVER_BED + t * (base - RIVER_BED)
    base += (0.12 * math.sin(x * 1.3 + 0.5) * math.cos(y * 1.1)
             + 0.08 * math.sin(x * 2.7) * math.sin(y * 2.3))
    return base


def build_terrain():
    """One displaced mesh over x -11..9, y -10..10. Per-face materials:
    0 dirt (fields/banks), 1 patchy grass-dirt (the slope), 2 sand
    (riverbed). Plus a skirt: the border ring drops to z=-1.2 so the
    diorama reads as a solid block, not a floating slab with sky
    showing underneath (FIX 3)."""
    nx, ny = 56, 48
    xs = [-11.0 + 20.0 * i / (nx - 1) for i in range(nx)]
    ys = [-10.0 + 20.0 * j / (ny - 1) for j in range(ny)]
    verts = [(x, y, terrain_h(x, y)) for y in ys for x in xs]
    faces = []
    for j in range(ny - 1):
        for i in range(nx - 1):
            a = j * nx + i
            faces.append((a, a + 1, a + nx + 1, a + nx))
    mesh = bpy.data.meshes.new("TerrainMesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("Terrain", mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(slope_dirt("TerrainDirt"))
    obj.data.materials.append(slope_mat())
    obj.data.materials.append(sand_mat())
    # skirt: duplicate the border ring at z=-1.2, quads down the sides
    border = []
    border += [j * nx + i for j, i in [(0, i) for i in range(nx)]]
    border += [j * nx + (nx - 1) for j in range(1, ny)]
    border += [(ny - 1) * nx + i for i in range(nx - 2, -1, -1)]
    border += [j * nx for j in range(ny - 2, 0, -1)]
    skirt_base = len(verts)
    for idx in border:
        x, y, _ = verts[idx]
        verts.append((x, y, -1.2))
    skirt_faces = []
    nb = len(border)
    for k in range(nb):
        a = border[k]
        b = border[(k + 1) % nb]
        sa = skirt_base + k
        sb = skirt_base + (k + 1) % nb
        skirt_faces.append((a, sa, sb, b))
    mesh2 = bpy.data.meshes.new("TerrainMesh2")
    mesh2.from_pydata(verts, [], faces + skirt_faces)
    mesh2.update()
    mesh2.materials.append(slope_dirt("TerrainDirt"))
    mesh2.materials.append(slope_mat())
    mesh2.materials.append(sand_mat())
    obj.data = mesh2
    bpy.data.meshes.remove(mesh)
    mesh = mesh2
    for poly in mesh.polygons:
        cx = poly.center.x
        cy = poly.center.y
        d = abs(cx - river_cx(cy))
        if poly.center.z < -0.6:
            poly.material_index = 0  # skirt: dirt
        elif d < 2.4:
            poly.material_index = 2
        elif 1.0 < cx < 5.0 and d > 3.2:
            poly.material_index = 1
        else:
            poly.material_index = 0
    for poly in mesh.polygons:
        poly.use_smooth = True
    return obj


def build_river():
    """Winding water ribbon following the river centreline, plus foam
    streaks and rocks poking out of the water. Returns (water, mapping)
    so the flow can be animated like before."""
    wmat, mapping = water_v3()
    verts, faces = [], []
    steps = 40
    for k in range(steps + 1):
        y = -10.0 + 20.0 * k / steps
        xc = river_cx(y)
        verts.append((xc - RIVER_HALF, y, WATER_Z))
        verts.append((xc + RIVER_HALF, y, WATER_Z))
    for k in range(steps):
        a = 2 * k
        faces.append((a, a + 1, a + 3, a + 2))
    mesh = bpy.data.meshes.new("RiverMesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    water = bpy.data.objects.new("RiverWater", mesh)
    bpy.context.scene.collection.objects.link(water)
    water.data.materials.append(wmat)

    foam = foam_mat(alpha=0.7)
    rockm = rock()
    rng = random.Random(23)
    # FIX 2 — white foam as irregular flattened blobs, not paper
    # rectangles: the old thin boxes read as strips of paper on the
    # water. 12 blobs, random size/rotation, hugging the surface.
    foam_mesh = _base_mesh("rock", "FoamStreakMesh")
    for i in range(12):
        y = rng.uniform(-9, 9)
        xc = river_cx(y) + rng.uniform(-1.8, 1.8)
        _linked(foam_mesh, foam, f"foam streak {i+1}",
                (xc, y, WATER_Z + 0.02),
                rot=(0, 0, rng.uniform(0, 6.28)),
                scale=(rng.uniform(0.3, 0.7), rng.uniform(0.12, 0.28), 0.06))
    # foam blobs where the water hits rocks (separate mesh: one mesh
    # carries exactly one material)
    rock_mesh = _base_mesh("rock", "RiverRockMesh")
    foam_mesh = _base_mesh("rock", "FoamBlobMesh")
    for i in range(7):
        y = rng.uniform(-9, 9)
        xc = river_cx(y) + rng.uniform(-1.8, 1.8)
        r = rng.uniform(0.25, 0.55)
        _linked(rock_mesh, rockm, f"river rock {i+1}",
                (xc, y, WATER_Z - r * 0.35),
                rot=(0, 0, rng.uniform(0, 3)),
                scale=(r, r * rng.uniform(0.7, 1.2), r * 0.75))
        _linked(foam_mesh, foam, f"foam blob {i+1}",
                (xc + rng.uniform(-0.2, 0.2), y + 0.4, WATER_Z + 0.02),
                scale=(r * 0.65, r * 0.38, 0.09))
    return water, mapping


# --------------------------------------------------------------------- crops
def rice_tuft(x, y, z, mesh_a, mesh_b, rng, scale=1.0):
    """One rice plant: 6 tilted blades around a centre blade."""
    for k in range(6):
        ang = k * math.pi / 3 + rng.uniform(-0.2, 0.2)
        mesh = mesh_a if k % 2 == 0 else mesh_b
        _linked(mesh, None, "rice blade",
                (x + 0.10 * math.cos(ang), y + 0.10 * math.sin(ang),
                 z + 0.24 * scale),
                rot=(rng.uniform(0.15, 0.4) * math.cos(ang),
                     rng.uniform(0.15, 0.4) * math.sin(ang),
                     rng.uniform(0, 6.28)),
                scale=(scale, scale, scale * rng.uniform(0.85, 1.15)))
    _linked(mesh_a, None, "rice blade",
            (x, y, z + 0.26 * scale),
            rot=(rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.1), 0),
            scale=(scale, scale, scale * 1.1))


def crop_rows(mesh_a, mesh_b, rng, x0, x1, y0, y1, rows, cols,
               scale=1.0, jitter=0.08):
    """Neat rows of rice tufts on brown dirt, like the original's
    fields. Rows run along Y; tufts spaced along X and Y."""
    for r in range(rows):
        x = x0 + (x1 - x0) * r / max(1, rows - 1)
        for c in range(cols):
            y = y0 + (y1 - y0) * c / max(1, cols - 1)
            jx = x + rng.uniform(-jitter, jitter)
            jy = y + rng.uniform(-jitter, jitter)
            rice_tuft(jx, jy, terrain_h(jx, jy) + 0.02, mesh_a, mesh_b,
                      rng, scale=scale * rng.uniform(0.9, 1.1))


def grass_tufts(mesh_a, rng, count, x0, x1, y0, y1, scale=0.7):
    """Small 3-blade grass tufts scattered on the slope and banks."""
    for _ in range(count):
        x = rng.uniform(x0, x1)
        y = rng.uniform(y0, y1)
        z = terrain_h(x, y)
        for k in range(3):
            ang = rng.uniform(0, 6.28)
            _linked(mesh_a, None, "grass blade",
                    (x + 0.08 * math.cos(ang), y + 0.08 * math.sin(ang),
                     z + 0.16 * scale),
                    rot=(rng.uniform(0.2, 0.5) * math.cos(ang),
                         rng.uniform(0.2, 0.5) * math.sin(ang), 0),
                    scale=(scale, scale, scale))


# ----------------------------------------------------------------- the farm
def build_house(loc=(5.6, 7.6, 2.9)):
    """Small farmhouse: cream walls, grey tiled roof (two sloped
    slabs), door, windows, chimney. Sits on the high field, back."""
    x, y, z = loc
    walls = box("house walls", wall_mat(), 1.0, (x, y, z + 0.8))
    walls.scale = (2.6, 2.0, 1.6)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    roofm = roof_mat()
    for s in (-1, 1):
        r = box("house roof", roofm, 1.0,
                (x, y + s * 0.55, z + 1.95), rot=(s * 0.6, 0, 0))
        r.scale = (2.9, 1.5, 0.12)
        bpy.ops.object.transform_apply(location=False, rotation=False,
                                       scale=True)
    dark = dirt_ground("DarkWood")
    door = box("house door", dark, 1.0, (x, y - 1.02, z + 0.55))
    door.scale = (0.7, 0.06, 1.1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for dx in (-0.8, 0.8):
        win = box("house window", dark, 1.0, (x + dx, y - 1.02, z + 0.9))
        win.scale = (0.5, 0.06, 0.5)
        bpy.ops.object.transform_apply(location=False, rotation=False,
                                       scale=True)
    chim = box("house chimney", roofm, 1.0, (x + 0.9, y + 0.4, z + 2.4))
    chim.scale = (0.35, 0.35, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    # low stone wall in front of the house
    wall = box("garden wall", rock(), 1.0, (x, y - 2.2, z + 0.25))
    wall.scale = (3.4, 0.5, 0.5)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return walls


def build_fence(y=-6.5, x0=-2.5, x1=6.5, z_base=0.25):
    """Wooden picket fence: posts + two rails, following the terrain."""
    post_mesh = _base_mesh("post", "FencePostMesh")
    wood = wood_plank()
    n = int((x1 - x0) / 0.9) + 1
    for i in range(n):
        x = x0 + (x1 - x0) * i / max(1, n - 1)
        z = terrain_h(x, y)
        _linked(post_mesh, wood, f"fence post {i+1}",
                (x, y, z + 0.45), scale=(0.12, 0.12, 0.9))
    for dz in (0.3, 0.65):
        # rails in short segments so they follow the terrain height
        for i in range(n - 1):
            xa = x0 + (x1 - x0) * i / max(1, n - 1)
            xb = x0 + (x1 - x0) * (i + 1) / max(1, n - 1)
            xm = (xa + xb) / 2
            zm = (terrain_h(xa, y) + terrain_h(xb, y)) / 2 + dz
            rail = box("fence rail", wood, 1.0, (xm, y, zm))
            rail.scale = ((xb - xa) + 0.05, 0.07, 0.09)
            bpy.ops.object.transform_apply(location=False, rotation=False,
                                           scale=True)


def build_tree(loc, scale=1.0):
    """Trunk + two canopy blobs."""
    x, y, z = loc
    trunk_mesh = _base_mesh("trunk", "TreeTrunkMesh")
    canopy_mesh = _base_mesh("canopy", "TreeCanopyMesh")
    leaf = leaf_mat()
    trunk = trunk_mat()
    _linked(trunk_mesh, trunk, "tree trunk",
            (x, y, z + 0.8 * scale), scale=(scale, scale, scale))
    _linked(canopy_mesh, leaf, "tree canopy",
            (x, y, z + (1.7 + 0.4) * scale),
            scale=(1.0 * scale, 1.0 * scale, 0.85 * scale))
    _linked(canopy_mesh, leaf, "tree canopy 2",
            (x + 0.5 * scale, y + 0.2 * scale, z + 1.35 * scale),
            scale=(0.7 * scale, 0.7 * scale, 0.6 * scale))
    _linked(canopy_mesh, leaf, "tree canopy 3",
            (x - 0.55 * scale, y - 0.15 * scale, z + 1.5 * scale),
            scale=(0.65 * scale, 0.65 * scale, 0.55 * scale))
    _linked(canopy_mesh, leaf, "tree canopy 4",
            (x + 0.1 * scale, y - 0.45 * scale, z + 1.85 * scale),
            scale=(0.6 * scale, 0.6 * scale, 0.5 * scale))


def build_rocks(rng, count=18):
    """Scattered grey boulders on banks and around the fields."""
    rock_mesh = _base_mesh("rock", "BoulderMesh")
    rockm = rock()
    for i in range(count):
        # keep off the river and off the crop rows
        x = rng.choice([rng.uniform(-10.5, -9.0), rng.uniform(-3.4, -2.6),
                        rng.uniform(1.2, 2.0), rng.uniform(7.6, 8.8),
                        rng.uniform(-2.0, 7.0)])
        y = rng.uniform(-9.5, 9.5)
        if -2.5 < x < 0.5 and -7 < y < 7:
            continue  # low-field crop rows
        r = rng.uniform(0.25, 0.7)
        z = terrain_h(x, y)
        _linked(rock_mesh, rockm, f"boulder {i+1}",
                (x, y, z + r * 0.25),
                rot=(0, 0, rng.uniform(0, 3)),
                scale=(r, r * rng.uniform(0.7, 1.3), r * 0.6))


def build_clouds():
    """A few flattened white blobs high up — the original has a blue
    sky with soft clouds, ours had a flat grey-blue void."""
    mat = foam_mat("CloudMat")
    rng = random.Random(5)
    for i in range(4):
        x = rng.uniform(-8, 8)
        y = rng.uniform(-8, 8)
        z = rng.uniform(12, 15)
        c = bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0,
                                                 location=(x, y, z))
        cl = bpy.context.active_object
        cl.name = f"cloud {i+1}"
        cl.data.materials.append(mat)
        cl.scale = (rng.uniform(2.5, 4.0), rng.uniform(1.2, 2.0), 0.7)
        bpy.ops.object.transform_apply(location=False, rotation=False,
                                       scale=True)


# ------------------------------------------------------------------- sky/sun
def setup_sky():
    scene = bpy.context.scene
    world = bpy.data.worlds.new("RiverSky")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.35, 0.62, 0.96, 1.0)
    bg.inputs["Strength"].default_value = 0.9
    bpy.ops.object.light_add(type="SUN", location=(6, -8, 12))
    sun = bpy.context.active_object
    sun.name = "WarmSun"
    sun.data.energy = 5.0
    sun.data.color = (1.0, 0.88, 0.72)
    sun.rotation_euler = (math.radians(50), 0, math.radians(30))
    bpy.ops.object.light_add(type="AREA", location=(-6, -4, 6))
    fill = bpy.context.active_object
    fill.name = "SkyFill"
    fill.data.energy = 150
    fill.data.size = 6
    fill.data.color = (0.75, 0.85, 1.0)
    return sun, fill


# ------------------------------------------------------- improved waterwheel
def waterwheel_v3(loc=(-5.5, 0, 2.0), radius=2.2):
    """Thicker, warmer wheel: fat rim, 8 thick spokes, big paddles,
    bamboo tubes actually ON the rim, A-frame supports with an axle.
    Rotate pivot.rotation_euler[1] to turn it."""
    from river_common import _parent_keep, bamboo_mat
    bpy.ops.object.empty_add(location=loc)
    pivot = bpy.context.active_object
    pivot.name = "waterwheel pivot"
    wood = wood_plank()
    bamboo = bamboo_mat()
    # rims rotated into the X-Z wheel plane (torus default is X-Y,
    # which tumbles instead of turning when the pivot rotates about Y)
    bpy.ops.mesh.primitive_torus_add(major_radius=radius, minor_radius=0.22,
                                     location=loc,
                                     rotation=(math.pi / 2, 0, 0))
    rim = bpy.context.active_object
    rim.name = "waterwheel rim"
    rim.data.materials.append(wood)
    _parent_keep(pivot, rim)
    bpy.ops.mesh.primitive_torus_add(major_radius=radius * 0.55,
                                     minor_radius=0.14, location=loc,
                                     rotation=(math.pi / 2, 0, 0))
    rim2 = bpy.context.active_object
    rim2.name = "waterwheel inner rim"
    rim2.data.materials.append(wood)
    _parent_keep(pivot, rim2)
    hub = cyl("waterwheel hub", wood, 0.28, 1.0, loc, rot=(math.pi / 2, 0, 0))
    _parent_keep(pivot, hub)
    for i in range(8):
        ang = i * math.pi / 4
        sp = cyl(f"waterwheel spoke {i}", wood, 0.11, radius * 2,
                 loc, rot=(0, ang, 0))
        _parent_keep(pivot, sp)
        px = loc[0] + radius * math.cos(ang)
        pz = loc[2] + radius * math.sin(ang)
        pad = box(f"waterwheel paddle {i}", wood, 0.18, (px, loc[1], pz))
        pad.scale = (3.2, 4.0, 1)
        bpy.ops.object.transform_apply(location=False, rotation=False,
                                       scale=True)
        _parent_keep(pivot, pad)
        tx = loc[0] + (radius - 0.05) * math.cos(ang + 0.35)
        tz = loc[2] + (radius - 0.05) * math.sin(ang + 0.35)
        tube = cyl(f"waterwheel tube {i}", bamboo, 0.17, 1.0,
                   (tx, loc[1] + 0.4, tz), rot=(0.45, 0, ang))
        _parent_keep(pivot, tube)
    # A-frame supports + axle beam (not part of the turning pivot)
    for y in (-1.0, 1.0):
        for s in (-1, 1):
            post = cyl("wheel support", wood, 0.16, 3.4,
                       (loc[0] + s * 0.9, y, 1.55), rot=(0, s * 0.35, 0))
    axle = cyl("wheel axle", wood, 0.14, 2.6, loc, rot=(math.pi / 2, 0, 0))
    return pivot


def aqueduct(y=1.6, x0=-4.2, x1=4.8, z_top=3.35):
    """Wooden channel from the wheel to the high field: base + two side
    walls + a blue water strip inside, on posts that reach the terrain.
    Gently slopes down toward the fields."""
    wood = wood_plank()
    wmat, _ = water_v3("AqueductWater")
    n = 6
    for i in range(n):
        t0 = i / n
        t1 = (i + 1) / n
        xa = x0 + (x1 - x0) * t0
        xb = x0 + (x1 - x0) * t1
        xm = (xa + xb) / 2
        za = z_top - 0.35 * t0
        zb = z_top - 0.35 * t1
        zm = (za + zb) / 2
        ang = math.atan2(za - zb, xb - xa)
        base = box("aqueduct base", wood, 1.0, (xm, y, zm),
                   rot=(0, -ang, 0))
        base.scale = ((xb - xa) + 0.1, 0.9, 0.1)
        bpy.ops.object.transform_apply(location=False, rotation=False,
                                       scale=True)
        for s in (-0.45, 0.45):
            wall = box("aqueduct wall", wood, 1.0, (xm, y + s, zm + 0.18),
                       rot=(0, -ang, 0))
            wall.scale = ((xb - xa) + 0.1, 0.1, 0.35)
            bpy.ops.object.transform_apply(location=False, rotation=False,
                                           scale=True)
        wat = box("aqueduct water", wmat, 1.0, (xm, y, zm + 0.1),
                  rot=(0, -ang, 0))
        wat.scale = ((xb - xa) + 0.05, 0.7, 0.06)
        bpy.ops.object.transform_apply(location=False, rotation=False,
                                       scale=True)
        # support post down to the terrain
        gz = terrain_h(xm, y)
        h = zm - gz
        if h > 0.2:
            cyl("aqueduct post", wood, 0.11, h, (xm, y, gz + h / 2))


# ------------------------------------------------------------------- scenes
def build_environment(seed=23):
    """The full shared world. Returns dict of key objects."""
    rng = random.Random(seed)
    out = {}
    out["terrain"] = build_terrain()
    out["water"], out["water_mapping"] = build_river()
    # shared blade meshes (one per material)
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.05, radius2=0.0,
                                    depth=0.55)
    blade = bpy.context.active_object
    blade.name = "RiceBladeTemplate"
    mesh_a = blade.data
    mesh_a.materials.append(rice_mat_a())
    bpy.data.objects.remove(blade, do_unlink=True)
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.05, radius2=0.0,
                                    depth=0.55)
    blade2 = bpy.context.active_object
    blade2.name = "RiceBladeTemplateB"
    mesh_b = blade2.data
    mesh_b.materials.append(rice_mat_b())
    bpy.data.objects.remove(blade2, do_unlink=True)

    # crop rows: low field beside the river, high field on top
    crop_rows(mesh_a, mesh_b, rng, -2.4, 0.4, -7.0, 7.0,
              rows=4, cols=15, scale=1.0)
    crop_rows(mesh_a, mesh_b, rng, 5.4, 7.6, -6.5, 6.5,
              rows=3, cols=13, scale=1.0)
    # garden rows near the house (smaller, darker green)
    crop_rows(mesh_a, mesh_b, rng, 3.6, 5.0, 4.6, 6.4,
              rows=3, cols=5, scale=0.6)
    # grass on the slope and banks (FIX 1: denser, breaks the carpet)
    grass_tufts(mesh_a, rng, 150, 1.2, 4.8, -8.5, 8.5, scale=0.7)
    grass_tufts(mesh_a, rng, 40, -3.4, -2.4, -8.5, 8.5, scale=0.6)
    # dirt clods on the slope: lumps break the flat ramp read
    from diorama import clod_mat
    clod_mesh = _base_mesh("rock", "SlopeClodMesh")
    for i in range(24):
        x = rng.uniform(1.2, 4.8)
        y = rng.uniform(-8.5, 8.5)
        r = rng.uniform(0.15, 0.35)
        _linked(clod_mesh, clod_mat(), f"slope clod {i+1}",
                (x, y, terrain_h(x, y) + r * 0.2),
                rot=(0, 0, rng.uniform(0, 3)),
                scale=(r, r * rng.uniform(0.7, 1.3), r * 0.5))

    build_house()
    build_fence(y=-6.5, x0=-2.5, x1=6.5)
    build_fence(y=8.2, x0=-2.0, x1=7.5)
    for loc, sc in [((-8.6, 7.5, 0.3), 1.2), ((7.8, -7.5, 2.9), 1.1),
                    ((8.4, 5.5, 2.9), 0.9), ((-1.0, 9.2, 0.3), 1.0),
                    ((8.6, -2.5, 2.9), 1.0), ((-9.0, -7.0, 0.3), 1.1)]:
        build_tree(loc, scale=sc)
    build_rocks(rng)
    build_clouds()
    return out


def dug_channel(y=-2.0, x0=-3.3, x1=-0.6):
    """Scene 1: the gap dug in the riverbank, with water running down
    it into the low field. Dark wet dirt strip + thin water ribbon
    following the terrain."""
    wet = slope_dirt("WetChannelDirt")
    wmat, _ = water_v3("ChannelWater")
    foam = foam_mat(alpha=0.7)
    n = 5
    for i in range(n):
        t0 = i / n
        t1 = (i + 1) / n
        xa = x0 + (x1 - x0) * t0
        xb = x0 + (x1 - x0) * t1
        xm = (xa + xb) / 2
        za = terrain_h(xa, y) + 0.04
        zb = terrain_h(xb, y) + 0.04
        zm = (za + zb) / 2
        ang = math.atan2(za - zb, xb - xa)
        strip = box("dug channel dirt", wet, 1.0, (xm, y, zm - 0.02),
                    rot=(0, -ang, 0))
        strip.scale = ((xb - xa) + 0.08, 1.1, 0.08)
        bpy.ops.object.transform_apply(location=False, rotation=False,
                                       scale=True)
        wat = box("dug channel water", wmat, 1.0, (xm, y, zm + 0.04),
                  rot=(0, -ang, 0))
        wat.scale = ((xb - xa) + 0.05, 0.65, 0.05)
        bpy.ops.object.transform_apply(location=False, rotation=False,
                                       scale=True)
    # foam where the channel meets the river
    f = box("channel foam", foam, 0.3, (x0 - 0.2, y, WATER_Z + 0.04))
    f.scale = (3.0, 2.0, 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)


def render_still(outpath, samples=48):
    """Cycles CPU: this machine has no EGL/GPU libs, so Eevee cannot
    open a render context headless (libEGL.so.1 missing) and crashes.
    Cycles CPU renders the same Principled materials; slower, but
    with softer shadows and richer light — fine for stills."""
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    try:
        scene.cycles.use_denoising = True
    except Exception:
        pass
    scene.render.resolution_x = 720
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = outpath
    bpy.ops.render.render(write_still=True)
    print(f"Still -> {outpath}")
