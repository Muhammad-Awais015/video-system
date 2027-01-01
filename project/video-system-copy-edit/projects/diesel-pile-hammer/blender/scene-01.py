import bpy, sys
sys.path.insert(0, 'blender')
from template import setup_scene, steel_material
scene = setup_scene(camera_preset='CLOSEUP')
scene.frame_start = 1
scene.frame_end = 367
scene.render.filepath = 'projects/diesel-pile-hammer/video/scene-01.mp4'
# Scene 1: 100x — nail scales up 100x into a giant pile; pile stays still
bpy.ops.mesh.primitive_cylinder_add(radius=0.05, depth=0.6, location=(0, 0, 0.3))
obj = bpy.context.active_object
obj.name = 'nail'
bpy.ops.mesh.primitive_cylinder_add(radius=0.6, depth=8, location=(0, 0, 4))
obj = bpy.context.active_object
obj.name = 'steel pile'
# ground already in template
bpy.ops.mesh.primitive_cube_add(size=0.8, location=(0, 0, 2))
obj = bpy.context.active_object
obj.name = 'hammer'
# --- keyframe animation (built by blender/build_scene.py) ---
pile = bpy.data.objects.get("steel pile")
if pile is not None:
    pile.scale = (0.1, 0.1, 0.1)
    pile.keyframe_insert(data_path="scale", frame=1)
    pile.scale = (1.0, 1.0, 1.0)
    pile.keyframe_insert(data_path="scale", frame=183)
hammer = bpy.data.objects.get("hammer")
if hammer is None:
    hammer = bpy.data.objects.get("iron block")
if hammer is None:
    hammer = bpy.data.objects.get("block")
if hammer is not None:
    hammer.location = (0, 0, 4.0)
    hammer.keyframe_insert(data_path="location", frame=1)
    _f = 1
    while _f + 48 <= 367:
        hammer.location = (0, 0, 1.0)
        hammer.keyframe_insert(data_path="location", frame=_f + 12)
        hammer.location = (0, 0, 4.0)
        hammer.keyframe_insert(data_path="location", frame=_f + 48)
        _f += 48
    if hammer.animation_data and hammer.animation_data.action:
        for _fc in hammer.animation_data.action.fcurves:
            for _kp in _fc.keyframe_points:
                _kp.interpolation = 'LINEAR'
bpy.ops.render.render(animation=True)
print('Rendered scene 1: 367 frames')
