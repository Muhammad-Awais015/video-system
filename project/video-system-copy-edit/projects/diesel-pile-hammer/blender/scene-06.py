import bpy, sys
sys.path.insert(0, 'blender')
from template import setup_scene, steel_material
scene = setup_scene(camera_preset='WIDE')
scene.frame_start = 1
scene.frame_end = 295
scene.render.filepath = 'projects/diesel-pile-hammer/video/scene-06.mp4'
# Scene 6: No spark. — ram falls slowly, compresses air, flash of ignition, ram rises
bpy.ops.mesh.primitive_cube_add(size=1.2, location=(0, 0, 6))
obj = bpy.context.active_object
obj.name = 'ram'
bpy.ops.mesh.primitive_cube_add(size=1.6, location=(0, 0, 1.2))
obj = bpy.context.active_object
obj.name = 'anvil'
bpy.ops.mesh.primitive_cylinder_add(radius=0.6, depth=8, location=(0, 0, 4))
obj = bpy.context.active_object
obj.name = 'steel pile'
# --- keyframe animation (built by blender/build_scene.py) ---
ram = bpy.data.objects.get("ram")
if ram is not None:
    ram.location = (0, 0, 2.6)
    ram.keyframe_insert(data_path="location", frame=1)
    _f = 1
    while _f + 24 <= 295:
        ram.location = (0, 0, 6.0)
        ram.keyframe_insert(data_path="location", frame=_f + 18)
        ram.location = (0, 0, 2.6)
        ram.keyframe_insert(data_path="location", frame=_f + 24)
        _f += 24
    if ram.animation_data and ram.animation_data.action:
        for _fc in ram.animation_data.action.fcurves:
            for _kp in _fc.keyframe_points:
                _kp.interpolation = 'LINEAR'
pile = bpy.data.objects.get("steel pile")
if pile is not None:
    pile.location = (0, 0, 4.0)
    pile.keyframe_insert(data_path="location", frame=1)
    _f, _n = 1, 0
    while _f + 24 <= 295:
        _n += 1
        pile.location = (0, 0, 4.0 - 0.15 * _n)
        pile.keyframe_insert(data_path="location", frame=_f + 24)
        _f += 24
    if pile.animation_data and pile.animation_data.action:
        for _fc in pile.animation_data.action.fcurves:
            for _kp in _fc.keyframe_points:
                _kp.interpolation = 'LINEAR'
bpy.ops.render.render(animation=True)
print('Rendered scene 6: 295 frames')
