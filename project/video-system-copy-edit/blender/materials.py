"""Procedural materials for the video-system — Blender ONLY.

No image textures, no downloads, no video generation. Every material
is a Principled BSDF with Noise / Musgrave / Voronoi nodes built in
bpy, so it works on Blender 4.0 (this test machine) and Blender 4.5
(the user's Windows PC) with the same code.

Usage (inside a Blender python script):
    import sys; sys.path.insert(0, 'blender')
    from materials import rusted_steel, dirt_ground, ...
    obj.data.materials.append(rusted_steel())
"""
import bpy


def _principled(mat):
    mat.use_nodes = True
    return mat.node_tree.nodes.get("Principled BSDF")


def _noise(tree, scale=5.0, detail=2.0, roughness=0.7, distortion=0.0):
    n = tree.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = roughness
    n.inputs["Distortion"].default_value = distortion
    return n


def _voronoi(tree, scale=8.0):
    v = tree.nodes.new("ShaderNodeTexVoronoi")
    v.inputs["Scale"].default_value = scale
    return v


def _bump(tree, strength=0.4, distance=0.5):
    b = tree.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = strength
    b.inputs["Distance"].default_value = distance
    return b


def _ramp(tree, stops):
    """stops: list of (position, (r, g, b, a)). Returns the ramp node."""
    r = tree.nodes.new("ShaderNodeValToRGB")
    cr = r.color_ramp
    # First element already exists; add the rest.
    while len(cr.elements) < len(stops):
        cr.elements.new(len(cr.elements) / max(1, len(stops) - 1))
    for el, (pos, col) in zip(cr.elements, stops):
        el.position = pos
        el.color = col
    return r


def _texcoord_mapping(tree, scale=(1.0, 1.0, 1.0)):
    tc = tree.nodes.new("ShaderNodeTexCoord")
    mp = tree.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale
    tree.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    return mp


def _finish(mat, bsdf, noise_node, bump_strength=0.4, ramp_node=None,
            output="Fac"):
    """Wire noise -> (ramp -> Base Color) and noise -> Bump -> Normal."""
    tree = mat.node_tree
    bump = _bump(tree, strength=bump_strength)
    tree.links.new(noise_node.outputs[output], bump.inputs["Height"])
    tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    if ramp_node is not None:
        tree.links.new(noise_node.outputs[output], ramp_node.inputs["Fac"])
        tree.links.new(ramp_node.outputs["Color"], bsdf.inputs["Base Color"])


def rusted_steel(name="RustedSteel"):
    mat = bpy.data.materials.new(name=name)
    bsdf = _principled(mat)
    bsdf.inputs["Metallic"].default_value = 0.9
    bsdf.inputs["Roughness"].default_value = 0.45
    tree = mat.node_tree
    noise = _noise(tree, scale=8.0, detail=3.0)
    ramp = _ramp(tree, [
        (0.0, (0.16, 0.16, 0.17, 1.0)),   # dark steel
        (0.55, (0.28, 0.27, 0.26, 1.0)),  # worn steel
        (0.8, (0.55, 0.25, 0.08, 1.0)),   # orange rust
        (1.0, (0.35, 0.15, 0.05, 1.0)),   # deep rust
    ])
    _finish(mat, bsdf, noise, bump_strength=0.4, ramp_node=ramp)
    return mat


def cast_iron(name="CastIron"):
    mat = bpy.data.materials.new(name=name)
    bsdf = _principled(mat)
    bsdf.inputs["Metallic"].default_value = 0.7
    bsdf.inputs["Roughness"].default_value = 0.65
    bsdf.inputs["Base Color"].default_value = (0.08, 0.08, 0.09, 1.0)
    tree = mat.node_tree
    noise = _noise(tree, scale=5.0, detail=2.0)
    _finish(mat, bsdf, noise, bump_strength=0.3)
    return mat


def galvanised_steel(name="GalvanisedSteel"):
    mat = bpy.data.materials.new(name=name)
    bsdf = _principled(mat)
    bsdf.inputs["Metallic"].default_value = 0.85
    bsdf.inputs["Roughness"].default_value = 0.5
    bsdf.inputs["Base Color"].default_value = (0.35, 0.40, 0.46, 1.0)
    tree = mat.node_tree
    mapping = _texcoord_mapping(tree, scale=(1.0, 1.0, 6.0))
    noise = _noise(tree, scale=4.0, detail=2.0)
    tree.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    _finish(mat, bsdf, noise, bump_strength=0.2)
    return mat


def polished_steel(name="PolishedSteel"):
    mat = bpy.data.materials.new(name=name)
    bsdf = _principled(mat)
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.25
    bsdf.inputs["Base Color"].default_value = (0.75, 0.78, 0.82, 1.0)
    tree = mat.node_tree
    noise = _noise(tree, scale=10.0, detail=2.0)
    _finish(mat, bsdf, noise, bump_strength=0.1)
    return mat


def dirt_ground(name="DirtGround"):
    mat = bpy.data.materials.new(name=name)
    bsdf = _principled(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 1.0
    tree = mat.node_tree
    noise = _noise(tree, scale=6.0, detail=3.0)
    ramp = _ramp(tree, [
        (0.0, (0.23, 0.15, 0.09, 1.0)),   # dark damp dirt
        (0.5, (0.38, 0.27, 0.16, 1.0)),   # dry dirt
        (1.0, (0.50, 0.38, 0.24, 1.0)),   # dusty light dirt
    ])
    _finish(mat, bsdf, noise, bump_strength=0.6, ramp_node=ramp)
    return mat


def concrete(name="Concrete"):
    mat = bpy.data.materials.new(name=name)
    bsdf = _principled(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.9
    bsdf.inputs["Base Color"].default_value = (0.32, 0.32, 0.31, 1.0)
    tree = mat.node_tree
    vor = _voronoi(tree, scale=12.0)
    _finish(mat, bsdf, vor, bump_strength=0.4, output="Distance")
    return mat


def wood_plank(name="WoodPlank"):
    mat = bpy.data.materials.new(name=name)
    bsdf = _principled(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.8
    tree = mat.node_tree
    mapping = _texcoord_mapping(tree, scale=(2.0, 12.0, 2.0))
    noise = _noise(tree, scale=3.0, detail=3.0)
    tree.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    ramp = _ramp(tree, [
        (0.0, (0.30, 0.18, 0.08, 1.0)),
        (0.5, (0.48, 0.30, 0.13, 1.0)),
        (1.0, (0.62, 0.42, 0.20, 1.0)),
    ])
    _finish(mat, bsdf, noise, bump_strength=0.3, ramp_node=ramp)
    return mat


def rock(name="Rock"):
    mat = bpy.data.materials.new(name=name)
    bsdf = _principled(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 1.0
    bsdf.inputs["Base Color"].default_value = (0.30, 0.29, 0.27, 1.0)
    tree = mat.node_tree
    vor = _voronoi(tree, scale=8.0)
    _finish(mat, bsdf, vor, bump_strength=0.5, output="Distance")
    return mat


def safety_yellow(name="SafetyYellow"):
    mat = bpy.data.materials.new(name=name)
    bsdf = _principled(mat)
    bsdf.inputs["Metallic"].default_value = 0.6
    bsdf.inputs["Roughness"].default_value = 0.5
    bsdf.inputs["Base Color"].default_value = (0.85, 0.60, 0.05, 1.0)
    tree = mat.node_tree
    noise = _noise(tree, scale=6.0, detail=2.0)
    _finish(mat, bsdf, noise, bump_strength=0.15)
    return mat


def painted_metal(color, name="PaintedMetal"):
    mat = bpy.data.materials.new(name=name)
    bsdf = _principled(mat)
    bsdf.inputs["Metallic"].default_value = 0.4
    bsdf.inputs["Roughness"].default_value = 0.5
    bsdf.inputs["Base Color"].default_value = color
    tree = mat.node_tree
    noise = _noise(tree, scale=6.0, detail=2.0)
    _finish(mat, bsdf, noise, bump_strength=0.15)
    return mat


def hivis_orange(name="HiVisOrange"):
    mat = bpy.data.materials.new(name=name)
    bsdf = _principled(mat)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.7
    bsdf.inputs["Base Color"].default_value = (0.95, 0.40, 0.05, 1.0)
    return mat


def helmet_yellow(name="HelmetYellow"):
    mat = bpy.data.materials.new(name=name)
    bsdf = _principled(mat)
    bsdf.inputs["Metallic"].default_value = 0.1
    bsdf.inputs["Roughness"].default_value = 0.4
    bsdf.inputs["Base Color"].default_value = (0.95, 0.80, 0.10, 1.0)
    return mat
