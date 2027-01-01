"""Step 3 — Build Blender scene files from script.json.
Reads projects/<slug>/script.json + timings.json and writes one
Blender Python file per scene: projects/<slug>/blender/scene-01.py ...

Each scene file: imports template.py, adds the objects named in
blender_objects, animates them with blender_animation, sets frame
count = voice duration * 24 fps, and renders to video/scene-01.mp4.

This is a starter builder with the objects these videos need most.
Add new objects here as you learn new videos — do not rebuild the
template. Object names are simple on purpose: the API only has to
name them, not describe a perfect model.
"""
import json, sys
from pathlib import Path

OBJECT_BUILDERS = {
    # name in script.json -> Blender code (runs inside the scene file)
    "nail": 'bpy.ops.mesh.primitive_cylinder_add(radius=0.05, depth=0.6, location=(0, 0, 0.3))',
    "steel pile": 'bpy.ops.mesh.primitive_cylinder_add(radius=0.6, depth=8, location=(0, 0, 4))',
    "pile": 'bpy.ops.mesh.primitive_cylinder_add(radius=0.6, depth=8, location=(0, 0, 4))',
    "ram": 'bpy.ops.mesh.primitive_cube_add(size=1.2, location=(0, 0, 6))',
    "anvil": 'bpy.ops.mesh.primitive_cube_add(size=1.6, location=(0, 0, 1.2))',
    "guide rods": 'bpy.ops.mesh.primitive_cylinder_add(radius=0.08, depth=7, location=(0.8, 0, 3.5))',
    "hammer": 'bpy.ops.mesh.primitive_cube_add(size=0.8, location=(0, 0, 2))',
    "ground": '# ground already in template',
    "water": 'bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, 0.1))',
    "pipe": 'bpy.ops.mesh.primitive_cylinder_add(radius=0.3, depth=4, location=(0, 0, 0.5), rotation=(0, 1.5708, 0))',
    "terrace": 'bpy.ops.mesh.primitive_cube_add(size=6, location=(0, 0, 0.5))',
    "dragon spout": 'bpy.ops.mesh.primitive_cone_add(radius1=0.3, depth=1.0, location=(2, 0, 1.5), rotation=(0, 1.5708, 0))',
}

def _linear(obj_expr: str) -> list:
    """Force LINEAR interpolation on every fcurve of an object, so a
    fall reads as a hammer blow instead of an eased float."""
    return [
        f"if {obj_expr}.animation_data and {obj_expr}.animation_data.action:",
        f"    for _fc in {obj_expr}.animation_data.action.fcurves:",
        "        for _kp in _fc.keyframe_points:",
        "            _kp.interpolation = 'LINEAR'",
    ]

def animation_lines(s: dict, frames: int) -> list:
    """Keyframe animation for one scene, as lines of Blender Python.

    Only uses object names the builders already set, and every block
    is guarded with bpy.data.objects.get(...) so a missing object
    never crashes a render.
    - ram: rises slowly (~18 frames), falls fast (~6 frames), one
      hammer blow per second for the whole scene. Top Z 6.0, resting
      Z 2.6 (on top of the anvil: anvil centre 1.2 + half-size 0.8,
      plus ram half-size 0.6).
    - steel pile / pile + ram: sinks 0.15 in Z on every ram hit,
      keyframed at the hit frames.
    - nail + steel pile (scene 1): pile scales 0.1 -> 1.0 over the
      first half of the scene, so the 100x growth is visible.
    - no ram: the hammer (or iron block) drops once or twice instead
      of leaving the scene static.
    """
    objs = [o.lower() for o in s.get("blender_objects", [])]
    has_ram = "ram" in objs
    pile_name = "steel pile" if "steel pile" in objs else ("pile" if "pile" in objs else None)
    lines = ["# --- keyframe animation (built by blender/build_scene.py) ---"]
    if has_ram:
        lines += [
            'ram = bpy.data.objects.get("ram")',
            "if ram is not None:",
            "    ram.location = (0, 0, 2.6)",
            '    ram.keyframe_insert(data_path="location", frame=1)',
            "    _f = 1",
            f"    while _f + 24 <= {frames}:",
            "        ram.location = (0, 0, 6.0)",
            '        ram.keyframe_insert(data_path="location", frame=_f + 18)',
            "        ram.location = (0, 0, 2.6)",
            '        ram.keyframe_insert(data_path="location", frame=_f + 24)',
            "        _f += 24",
        ]
        lines += ["    " + l for l in _linear("ram")]
        if pile_name:
            lines += [
                f'pile = bpy.data.objects.get("{pile_name}")',
                "if pile is not None:",
                "    pile.location = (0, 0, 4.0)",
                '    pile.keyframe_insert(data_path="location", frame=1)',
                "    _f, _n = 1, 0",
                f"    while _f + 24 <= {frames}:",
                "        _n += 1",
                "        pile.location = (0, 0, 4.0 - 0.15 * _n)",
                '        pile.keyframe_insert(data_path="location", frame=_f + 24)',
                "        _f += 24",
            ]
            lines += ["    " + l for l in _linear("pile")]
    else:
        if "nail" in objs and pile_name:
            # Scene 1: the nail grows 100x into the steel pile.
            lines += [
                f'pile = bpy.data.objects.get("{pile_name}")',
                "if pile is not None:",
                "    pile.scale = (0.1, 0.1, 0.1)",
                '    pile.keyframe_insert(data_path="scale", frame=1)',
                "    pile.scale = (1.0, 1.0, 1.0)",
                f'    pile.keyframe_insert(data_path="scale", frame={max(2, frames // 2)})',
            ]
        # Drop the hammer / block once or twice instead of a static scene.
        lines += [
            'hammer = bpy.data.objects.get("hammer")',
            'if hammer is None:',
            '    hammer = bpy.data.objects.get("iron block")',
            'if hammer is None:',
            '    hammer = bpy.data.objects.get("block")',
            "if hammer is not None:",
            "    hammer.location = (0, 0, 4.0)",
            '    hammer.keyframe_insert(data_path="location", frame=1)',
            "    _f = 1",
            f"    while _f + 48 <= {frames}:",
            "        hammer.location = (0, 0, 1.0)",
            '        hammer.keyframe_insert(data_path="location", frame=_f + 12)',
            "        hammer.location = (0, 0, 4.0)",
            '        hammer.keyframe_insert(data_path="location", frame=_f + 48)',
            "        _f += 48",
        ]
        lines += ["    " + l for l in _linear("hammer")]
    return lines

def build(slug: str):
    proj = Path(f"projects/{slug}")
    script = json.loads((proj / "script.json").read_text())
    timings = {t["scene"]: t["duration_sec"] for t in json.loads((proj / "timings.json").read_text())}
    out_dir = proj / "blender"
    out_dir.mkdir(parents=True, exist_ok=True)
    for s in script["scenes"]:
        frames = int(timings[s["scene"]] * 24)
        cam = "CROSS_SECTION" if "cross" in s["camera"].lower() else ("CLOSEUP" if "close" in s["camera"].lower() else "WIDE")
        lines = [
            "import bpy, sys",
            "sys.path.insert(0, 'blender')",
            "from template import setup_scene, steel_material",
            f"scene = setup_scene(camera_preset='{cam}')",
            f"scene.frame_start = 1",
            f"scene.frame_end = {frames}",
            f"scene.render.filepath = 'projects/{slug}/video/scene-{s['scene']:02d}.mp4'",
            f"# Scene {s['scene']}: {s['on_screen_text']} — {s['blender_animation']}",
        ]
        for obj in s.get("blender_objects", []):
            code = OBJECT_BUILDERS.get(obj.lower())
            if code:
                lines.append(code)
                # Comment-only builders (e.g. "ground", already in the
                # template) create no new object — do NOT rename whatever
                # object happens to be active (bug: it renamed the pile).
                if not code.strip().startswith("#"):
                    lines.append("obj = bpy.context.active_object")
                    lines.append("obj.name = '" + obj + "'")
            else:
                lines.append(f"# TODO: add builder for object '{obj}' in blender/build_scene.py")
        lines.extend(animation_lines(s, frames))
        lines.append("bpy.ops.render.render(animation=True)")
        lines.append(f"print('Rendered scene {s['scene']}: {frames} frames')")
        (out_dir / f"scene-{s['scene']:02d}.py").write_text("\n".join(lines) + "\n")
        print(f"Built blender/scene-{s['scene']:02d}.py — {frames} frames ({timings[s['scene']]}s)")
    return out_dir

if __name__ == "__main__":
    build(sys.argv[1])
