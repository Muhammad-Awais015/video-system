"""Scene 3 MOTION PROOF — Diesel Pile Hammer, "Blast it up."
NOT the old build_scene.py output. Written from MOTION_PLAN.md:
- 3 blows only (not a 1-second loop), each tied to a narration word.
- Rise = BEZIER + EASE_OUT (fast start, slow at top).
  Fall = BEZIER + EASE_IN (slow start, accelerating into impact).
- Impact = 2-frame hold + flash sphere + pile/anvil/ram-rest sink 0.25.
- Camera: pulled back so the ram's full travel is in frame, slow push-in.
- 10 s, 240 frames, 720x720, 24 fps, Eevee 4 samples (template default).

Run: blender --background --python blender/scene3_motion_test.py
Output: /tmp/motion/scene3_silent.mp4 (silent; combined with voice later)
"""
import bpy
import sys

sys.path.insert(0, 'blender')
from template import setup_scene, steel_material

FPS = 24
FRAMES = 240  # 10 s

# ---------------------------------------------------------------- helpers
def set_keys(obj, data_path, keys):
    """keys: list of (frame, value, easing_or_None, interp_or_None).
    easing is set on the keyframe that STARTS the segment to the next key."""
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
        # fcurves are per-component (x/y/z); keyframe order matches.
        for i, kp in enumerate(fc.keyframe_points):
            frame, value, easing, interp = keys[i]
            if interp:
                kp.interpolation = interp
            else:
                kp.interpolation = 'BEZIER'
            if easing:
                kp.easing = easing
            kp.handle_left_type = 'AUTO_CLAMPED'
            kp.handle_right_type = 'AUTO_CLAMPED'


def mat(name, color, metallic=0.0, roughness=0.6, emit=None):
    m = bpy.data.materials.new(name=name)
    m.diffuse_color = (*color, 1.0)
    m.metallic = metallic
    m.roughness = roughness
    if emit is not None:
        m.use_nodes = True
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 3.0
    return m


# ---------------------------------------------------------------- scene
scene = setup_scene(camera_preset='CLOSEUP')
scene.frame_start = 1
scene.frame_end = FRAMES
scene.render.filepath = '/tmp/motion/scene3_silent.mp4'

# Camera: replace the template CLOSEUP camera with one pulled back far
# enough that the ram's whole travel (Z 1.8 -> 5.4) is inside the frame.
cam = scene.camera
bpy.ops.object.empty_add(location=(0, 0, 2.8))
target = bpy.context.active_object
target.name = "CamTarget"
cam.location = (4.5, -6.5, 3.5)
track = cam.constraints.new(type='TRACK_TO')
track.target = target
track.track_axis = 'TRACK_NEGATIVE_Z'
track.up_axis = 'UP_Y'
# Slow push-in over the whole scene: camera creeps ~0.8 closer.
set_keys(cam, "location", [
    (1, (4.5, -6.5, 3.5), 'EASE_IN_OUT', None),
    (FRAMES, (4.0, -5.8, 3.3), None, None),
])

# Pile: short stub, top flush with the anvil's underside. It sinks into
# the ground on every impact and never comes back up (progression).
bpy.ops.mesh.primitive_cylinder_add(radius=0.6, depth=2.4, location=(0, 0, -0.8))
pile = bpy.context.active_object
pile.name = "Pile"
pile.data.materials.append(steel_material("PileMat"))

# Anvil: 1.6 cube, centre Z 1.2 (spans 0.4-2.0). Sinks with the pile.
bpy.ops.mesh.primitive_cube_add(size=1.6, location=(0, 0, 1.2))
anvil = bpy.context.active_object
anvil.name = "Anvil"
anvil.data.materials.append(mat("AnvilMat", (0.45, 0.45, 0.48), metallic=0.6, roughness=0.4))

# Ram: 1.2 cube. Starts as one block with the anvil (centre 1.8, spans
# 1.2-2.4, overlapping the anvil), splits up to rest 2.6, then blows.
bpy.ops.mesh.primitive_cube_add(size=1.2, location=(0, 0, 1.8))
ram = bpy.context.active_object
ram.name = "Ram"
ram.data.materials.append(mat("RamMat", (0.75, 0.25, 0.15), metallic=0.4, roughness=0.45))

# Guide rods, one each side of the ram (ram half-width 0.6, rods at +-0.9).
for x in (-0.9, 0.9):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.08, depth=7, location=(x, 0, 3.5))
    rod = bpy.context.active_object
    rod.name = "GuideRod"
    rod.data.materials.append(steel_material("RodMat"))

# Blast flash: orange emissive sphere between ram and anvil. Invisible
# (scale 0.1) except for a few frames around each impact.
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, location=(0, 0, 2.1))
flash = bpy.context.active_object
flash.name = "Flash"
flash.data.materials.append(mat("FlashMat", (1.0, 0.6, 0.1), emit=(1.0, 0.55, 0.1)))
flash.scale = (0.1, 0.1, 0.1)
flash.keyframe_insert(data_path="scale", frame=1)

# ---------------------------------------------------------------- motion
# Rest heights sink 0.25 per blow: rest 2.60 -> 2.35 -> 2.10 -> 1.85.
# Ram top = rest + 2.8. Anvil centre = rest - 1.4. Pile centre = -0.8 - sink.
# Blow timing (frames): B1 rise 61-72, fall 75-81, impact 81.
#                      B2 rise 120-131, fall 134-140, impact 140.
#                      B3 rise 180-191, fall 194-200, impact 200.
BEZ = None  # default BEZIER in set_keys
set_keys(ram, "location", [
    (1,   (0, 0, 1.80), 'EASE_OUT', BEZ),   # split: block opens up
    (60,  (0, 0, 2.60), None, BEZ),
    (61,  (0, 0, 2.60), 'EASE_OUT', BEZ),   # B1 rise: fast start, slow top
    (72,  (0, 0, 5.40), None, BEZ),
    (75,  (0, 0, 5.40), 'EASE_IN', BEZ),    # B1 fall: slow start, accelerating
    (81,  (0, 0, 2.35), None, BEZ),         # impact 1
    (84,  (0, 0, 2.35), None, BEZ),
    (120, (0, 0, 2.35), 'EASE_OUT', BEZ),   # B2 rise
    (131, (0, 0, 5.15), None, BEZ),
    (134, (0, 0, 5.15), 'EASE_IN', BEZ),    # B2 fall
    (140, (0, 0, 2.10), None, BEZ),         # impact 2
    (180, (0, 0, 2.10), 'EASE_OUT', BEZ),   # B3 rise
    (191, (0, 0, 4.90), None, BEZ),
    (194, (0, 0, 4.90), 'EASE_IN', BEZ),    # B3 fall
    (200, (0, 0, 1.85), None, BEZ),         # impact 3
    (FRAMES, (0, 0, 1.85), None, BEZ),      # rest at the end, lower than start
])

# Anvil + pile sink in ONE frame at each impact (LINEAR, sudden).
set_keys(anvil, "location", [
    (1,   (0, 0, 1.20), None, 'LINEAR'),
    (75,  (0, 0, 1.20), None, 'LINEAR'),
    (81,  (0, 0, 0.95), None, 'LINEAR'),
    (134, (0, 0, 0.95), None, 'LINEAR'),
    (140, (0, 0, 0.70), None, 'LINEAR'),
    (194, (0, 0, 0.70), None, 'LINEAR'),
    (200, (0, 0, 0.45), None, 'LINEAR'),
    (FRAMES, (0, 0, 0.45), None, 'LINEAR'),
])
set_keys(pile, "location", [
    (1,   (0, 0, -0.80), None, 'LINEAR'),
    (75,  (0, 0, -0.80), None, 'LINEAR'),
    (81,  (0, 0, -1.05), None, 'LINEAR'),
    (134, (0, 0, -1.05), None, 'LINEAR'),
    (140, (0, 0, -1.30), None, 'LINEAR'),
    (194, (0, 0, -1.30), None, 'LINEAR'),
    (200, (0, 0, -1.55), None, 'LINEAR'),
    (FRAMES, (0, 0, -1.55), None, 'LINEAR'),
])

# Flash: pop at each impact, fade in 6 frames.
set_keys(flash, "scale", [
    (1,   (0.1, 0.1, 0.1), None, 'LINEAR'),
    (80,  (0.1, 0.1, 0.1), None, 'LINEAR'),
    (81,  (1.0, 1.0, 1.0), None, 'LINEAR'),
    (87,  (0.1, 0.1, 0.1), None, 'LINEAR'),
    (139, (0.1, 0.1, 0.1), None, 'LINEAR'),
    (140, (1.0, 1.0, 1.0), None, 'LINEAR'),
    (146, (0.1, 0.1, 0.1), None, 'LINEAR'),
    (199, (0.1, 0.1, 0.1), None, 'LINEAR'),
    (200, (1.0, 1.0, 1.0), None, 'LINEAR'),
    (206, (0.1, 0.1, 0.1), None, 'LINEAR'),
    (FRAMES, (0.1, 0.1, 0.1), None, 'LINEAR'),
])

bpy.ops.render.render(animation=True)
print("Rendered scene 3 motion proof: 240 frames")
