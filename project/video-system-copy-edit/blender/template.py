"""Blender template — the reusable world for EVERY video.
Do not rebuild this per video. Every scene starts from here:
- diorama table / ground (10x10, warm brown)
- sun light + soft fill
- 3 camera presets: WIDE, CLOSEUP, CROSS_SECTION
- one small white figure (the "you" in the story)
- Eevee, 720x720, 24 fps

Scene builders import this file and only add their own objects.
"""
import bpy

def clear_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)

def make_ground():
    bpy.ops.mesh.primitive_cube_add(size=10, location=(0, 0, -0.5))
    g = bpy.context.active_object
    g.name = "Ground"
    g.scale = (1, 1, 0.1)
    mat = bpy.data.materials.new(name="GroundMat")
    mat.diffuse_color = (0.55, 0.45, 0.35, 1.0)
    g.data.materials.append(mat)
    return g

def make_lights():
    bpy.ops.object.light_add(type='SUN', location=(5, -5, 10))
    sun = bpy.context.active_object
    sun.data.energy = 3
    bpy.ops.object.light_add(type='AREA', location=(-4, -4, 6))
    fill = bpy.context.active_object
    fill.data.energy = 200
    fill.data.size = 5
    return sun, fill

def make_camera(preset="WIDE"):
    presets = {
        "WIDE": ((7, -9, 6), (1.05, 0, 0.65)),
        "CLOSEUP": ((3, -4, 2.5), (1.15, 0, 0.6)),
        "CROSS_SECTION": ((0, -10, 3), (1.35, 0, 0)),
    }
    loc, rot = presets.get(preset, presets["WIDE"])
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.active_object
    cam.rotation_euler = rot
    bpy.context.scene.camera = cam
    return cam

def make_figure(location=(1.5, 1.5, 0)):
    # One small white figure — the viewer / worker in the diorama.
    # Capsule primitives exist only in Blender 4.1+. On 4.0 (apt
    # version here) primitive_capsule_add does not exist, so fall
    # back to a stretched sphere — same look at this scale.
    try:
        bpy.ops.mesh.primitive_capsule_add(radius=0.18, depth=0.6, location=(location[0], location[1], 0.7))
    except Exception:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.22, location=(location[0], location[1], 0.7))
        bpy.context.active_object.scale = (1, 1, 2.2)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    fig = bpy.context.active_object
    fig.name = "Figure"
    mat = bpy.data.materials.new(name="FigureMat")
    mat.diffuse_color = (0.95, 0.95, 0.95, 1.0)
    fig.data.materials.append(mat)
    return fig

def steel_material(name="SteelMat"):
    mat = bpy.data.materials.new(name=name)
    mat.diffuse_color = (0.7, 0.7, 0.75, 1.0)
    mat.metallic = 0.8
    mat.roughness = 0.35
    return mat

def setup_scene(camera_preset="WIDE"):
    clear_scene()
    make_ground()
    make_lights()
    make_camera(camera_preset)
    make_figure()
    scene = bpy.context.scene
    # Eevee Next exists only in Blender 4.2+. Blender 4.0 (apt on
    # this machine, and 4.0-4.1 generally) only has BLENDER_EEVEE.
    # Pick whichever this Blender actually supports, or the whole
    # render fails with an invalid engine error.
    engines = [e.identifier for e in
               bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    scene.render.engine = ("BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines
                           else "BLENDER_EEVEE")
    # Speed: Eevee's default is 64 TAA render samples. For a simple
    # diorama (flat colours, few objects) a low sample count looks
    # the same and renders much faster. Measured on this machine
    # (Blender 4.0.2, shared CPU, no GPU): 16 samples took ~3.3 s
    # per frame at 720x720, which would make a 72 s video take
    # ~95 minutes. 4 samples is the tested compromise.
    # (Blender 4.0: eevee.taa_render_samples)
    try:
        scene.eevee.taa_render_samples = 4
    except Exception:
        pass
    scene.render.resolution_x = 720
    scene.render.resolution_y = 720
    scene.render.fps = 24
    scene.render.image_settings.file_format = 'FFMPEG'
    scene.render.ffmpeg.format = 'MPEG4'
    scene.render.ffmpeg.codec = 'H264'
    return scene
