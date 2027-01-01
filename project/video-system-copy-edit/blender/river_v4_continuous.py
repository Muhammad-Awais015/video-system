"""River v4 — ONE continuous clip, Blender ONLY.

One world (river_diorama environment, seed 23), one camera + target
rig, one timeline of 2,532 frames (24 fps, 105.5 s) covering all 7
beats. No per-scene cameras, no cuts: the camera glides/zooms gently
between beats (zoom 1.25x-1.85x vs the v3 wide framing, subject in
context, high oblique so ground fills the frame, sky <= ~10%),
props are built/revealed in place while the camera travels, and
things once built stay unless the story replaces them
(buckets -> bamboo tubes -> waterwheel).

Beat frame ranges (from projects/river-water/timings.json):
  1 channel      1-333     5 pulley wheels 1313-1647
  2 hand-carry   334-668   6 chain pump    1648-2064
  3 trough       669-970   7 waterwheel    2065-2532
  4 too heavy    971-1312

Motion constants are lifted from blender/v3_scene_01..07.py with
global frame offsets (those scripts are top-level and cannot be
imported). Key helpers here are frame-matched (set_keys_safe /
rot_keys_safe) because diorama.set_keys / river_common.rot_keys
assume they own the whole fcurve and break on a second call.

Env contract (run from ~/workspace/video-system):
  (none)               full render -> projects/river-water/video-v4/
                       river-continuous.mp4
  RIVER_FRAMES=A:B     absolute subrange of the SAME timeline ->
                       video-v4/parts/part-A-B.mp4 (parallel render
                       of one timeline; joins are seamless)
  RIVER_STILLS=f1,f2   PNG stills -> $RIVER_STILL_DIR (default /tmp)
                       v4still-<frame>.png
  RIVER_TAA=N          Eevee taa_render_samples (default 2; TAA4 measured ~2h wall in 4-way parallel)
  RIVER_VIEW / RIVER_LOOK / RIVER_EXPOSURE / RIVER_FILL / RIVER_GTAO
                       colour A/B knobs (defaults chosen from stills)
"""
import math
import os
import random
import sys

import bpy

sys.path.insert(0, os.path.join(os.getcwd(), "blender"))
from diorama import box, clear, dirt_strong, make_camera  # noqa: E402
from river_common import (  # noqa: E402
    _parent_keep, animate_flow, bamboo_tube, bucket, figure,
    streak_mat, water_mat,
)
from river_diorama import (  # noqa: E402
    aqueduct, build_environment, dug_channel, setup_sky, terrain_h,
    water_v3, waterwheel_v3,
)
from river_v3_common import (  # noqa: E402
    fig_z, path_point, pulley_v3, rope_runs_v3, tint_bucket, trough_v3,
)

FPS = 24
TOTAL = 2532
BEATS = [(1, 333), (334, 668), (669, 970), (971, 1312),
         (1313, 1647), (1648, 2064), (2065, 2532)]


# ------------------------------------------------------------ safe helpers
def _dedupe(keys):
    """Sort by frame; on duplicate frames the last key wins."""
    by_frame = {}
    for k in keys:
        by_frame[k[0]] = k
    return [by_frame[f] for f in sorted(by_frame)]


def _apply_interp(obj, data_path, keys, index=None):
    """Set interpolation/easing matching keyframe points BY FRAME."""
    if not obj.animation_data or not obj.animation_data.action:
        return
    interp = {k[0]: (k[2], k[3]) for k in keys}
    for fc in obj.animation_data.action.fcurves:
        if fc.data_path != data_path:
            continue
        if index is not None and fc.array_index != index:
            continue
        for kp in fc.keyframe_points:
            easing, mode = interp.get(int(round(kp.co.x)), (None, None))
            kp.interpolation = mode if mode else "BEZIER"
            if easing:
                kp.easing = easing
            kp.handle_left_type = "AUTO_CLAMPED"
            kp.handle_right_type = "AUTO_CLAMPED"


def set_keys_safe(obj, data_path, keys):
    """keys: (frame, tuple_value, easing, interp). One consolidated,
    sorted list per object+path; safe to call once per path."""
    keys = _dedupe(keys)
    for frame, value, _e, _i in keys:
        setattr(obj, data_path, value)
        obj.keyframe_insert(data_path=data_path, frame=frame)
    _apply_interp(obj, data_path, keys)
    return keys


def rot_keys_safe(obj, index, keys):
    """keys: (frame, scalar_value, easing, interp) for one euler axis."""
    keys = _dedupe(keys)
    for frame, value, _e, _i in keys:
        obj.rotation_euler[index] = value
        obj.keyframe_insert(data_path="rotation_euler", index=index,
                            frame=frame)
    _apply_interp(obj, "rotation_euler", keys, index=index)
    return keys


def hide_keys(objs, keys):
    """keys: (frame, hidden_bool). CONSTANT interpolation, applied to
    every object (hide_render is not inherited by children)."""
    keys = _dedupe([(f, h, None, "CONSTANT") for f, h in keys])
    for obj in objs:
        for frame, hidden, _e, _i in keys:
            obj.hide_render = hidden
            obj.keyframe_insert(data_path="hide_render", frame=frame)
        _apply_interp(obj, "hide_render", keys)


def capture(fn, *args, **kwargs):
    """Run a builder; return (result, new objects in creation order).
    Builders return almost no handles and names collide, so assemblies
    are captured by diffing bpy.data.objects, never by name lookup."""
    before = set(bpy.data.objects)
    result = fn(*args, **kwargs)
    new = [o for o in bpy.data.objects if o not in before]
    return result, new


def reveal_empty(objs, loc, name):
    """Parent the top-level pieces of an assembly to an empty at loc
    (already-parented children keep their pivot). Scaling the empty
    grows/shrinks the assembly from loc = built in place."""
    bpy.ops.object.empty_add(location=loc)
    empty = bpy.context.active_object
    empty.name = name
    members = set(objs)
    for obj in objs:
        if obj.parent is None or obj.parent not in members:
            _parent_keep(empty, obj)
    return empty


def pop_keys(f_in, dur=16, f_out=None, dur_out=14):
    """Scale keys: grow in at f_in, optionally shrink out at f_out."""
    keys = [(1, (0.001, 0.001, 0.001), None, "CONSTANT"),
            (f_in, (0.001, 0.001, 0.001), "EASE_OUT", "BEZIER"),
            (f_in + dur, (1.0, 1.0, 1.0), None, "BEZIER")]
    if f_out is not None:
        keys += [(f_out, (1.0, 1.0, 1.0), "EASE_IN", "BEZIER"),
                 (f_out + dur_out, (0.001, 0.001, 0.001), None, "BEZIER"),
                 (TOTAL, (0.001, 0.001, 0.001), None, "CONSTANT")]
    else:
        keys.append((TOTAL, (1.0, 1.0, 1.0), None, "CONSTANT"))
    return keys


def streaks(a, b, n, f_start, f_end, size=0.25, cycle=96):
    """Repeating flow streaks a->b (v3's flow_streaks traverse once
    per scene; in one timeline they must loop). Staggered phases,
    1-frame jump back at each cycle boundary."""
    mat = streak_mat()
    objs = []
    for i in range(n):
        s = box(f"flow streak {i+1}", mat, 0.2, a)
        s.scale = (size * 2.5, 0.8, 1)
        bpy.ops.object.transform_apply(location=False, rotation=False,
                                       scale=True)
        phase = i * cycle // n
        keys = []
        f = f_start - phase
        while f < f_end:
            keys.append((max(1, f), a, None, "LINEAR"))
            keys.append((min(TOTAL, f + cycle), b, None, "LINEAR"))
            f += cycle + 1
        keys.append((TOTAL, keys[-1][1], None, "CONSTANT"))
        set_keys_safe(s, "location", keys)
        objs.append(s)
    return objs


# ------------------------------------------------------------------- world
clear()
_sun, _fill = setup_sky()
env = build_environment(seed=23)
# v3 flow speed was 3.0 texture units per ~335f beat -> ~22 over 2532f
animate_flow(env["water_mapping"], TOTAL, 22.0)

# ------------------------------------------------- beat 1 props (visible)
_, channel_objs = capture(dug_channel)  # y=-2, riverbank -> low field
for i, y in enumerate((-3.1, -0.9)):  # dirt mounds at the gap
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=0.35, location=(-3.0, y, terrain_h(-3.0, y) + 0.12))
    m = bpy.context.active_object
    m.name = f"gap mound {i+1}"
    m.data.materials.append(dirt_strong())
    m.scale = (1, 1, 0.6)
    bpy.ops.object.transform_apply(location=False, rotation=False,
                                   scale=True)

# water spreading over the low field (jittered fan, grows, then stays)
wmat, _ = water_v3("SpreadWater")
rng = random.Random(4)
verts = [(0.0, 0.0, 0.0)]
for k in range(14):
    ang = k / 14 * 2 * math.pi
    r = rng.uniform(0.65, 1.1)
    verts.append((r * math.cos(ang), r * math.sin(ang), 0.0))
faces = [(0, 1 + k, 1 + (k + 1) % 14) for k in range(14)]
mesh = bpy.data.meshes.new("SpreadMesh")
mesh.from_pydata(verts, [], faces)
mesh.update()
spread = bpy.data.objects.new("spreading water", mesh)
bpy.context.scene.collection.objects.link(spread)
spread.location = (-0.9, -2.0, 0.34)
spread.data.materials.append(wmat)
set_keys_safe(spread, "scale", [
    (1, (0.4, 0.35, 1.0), None, None),
    (150, (1.1, 1.5, 1.0), "EASE_IN_OUT", None),
    (333, (1.7, 2.7, 1.0), None, None),
    (TOTAL, (1.7, 2.7, 1.0), None, "CONSTANT"),
])
streaks((-3.2, -2.0, 0.42), (-0.6, -2.0, 0.42), 4, 1, TOTAL, size=0.25)

# ------------------------------------------- trough + rope (beat 3 build)
_, trough_objs = capture(trough_v3)
_, rope_objs = capture(rope_runs_v3)
# trough sweep-builds river->field over f669..697 (14 segments x
# base+2 rails in creation order, then posts); rope follows f700..727
for i, obj in enumerate(trough_objs):
    if i < 42:
        f_show = 669 + (i // 3) * 2
    else:  # posts, created every 3rd segment
        f_show = 669 + (i - 42) * 6
    hide_keys([obj], [(1, True), (f_show, False)])
for i, obj in enumerate(rope_objs):
    hide_keys([obj], [(1, True), (700 + i, False)])

# ------------------------------------------------------- pulley wheels
top_wheel, top_objs = capture(pulley_v3, (5.2, 0, 4.0), 0.85,
                              "top pulley")
low_wheel, low_objs = capture(pulley_v3, (-3.3, 0, 1.05), 0.6,
                              "low pulley")
for wheel, objs, base in (
        (top_wheel, top_objs, (5.2, 0, terrain_h(5.2, 0))),
        (low_wheel, low_objs, (-3.3, 0, terrain_h(-3.3, 0)))):
    empty = reveal_empty(objs, base, "pulley reveal")
    # pop in at beat 5, pop down as the waterwheel takes over (beat 7)
    set_keys_safe(empty, "scale", pop_keys(1313, 18, f_out=2065))
    hide_keys(objs, [(1, True), (1313, False), (2080, True)])
    # cumulative rotation, never reset: +3pi beat 5, +4pi beat 6
    rot_keys_safe(wheel, 1, [
        (1312, 0.0, None, "LINEAR"),
        (1647, 3 * math.pi, None, "LINEAR"),
        (2064, 7 * math.pi, None, "CONSTANT"),
    ])

# ------------------------------------------------------------- buckets
# A: hand-carried (beat 2), trough (3), several (4), pulleys (5).
# B/C join at beat 4. All swap out for bamboo tubes at beat 6.
bucket_objs = []
buckets = []
for name in ("bucket A", "bucket B", "bucket C"):
    b, objs = capture(lambda n=name: tint_bucket(bucket(n)))
    buckets.append(b)
    bucket_objs.append(objs)
bkt_a, bkt_b, bkt_c = buckets

Y = -1.2  # hand-carry path (v3 scene 2)
PATH = [(334, -3.0), (443, 5.4), (478, 5.4), (578, -3.0), (668, 2.2)]


def carry_x(frame):
    for (f0, x0), (f1, x1) in zip(PATH, PATH[1:]):
        if f0 <= frame <= f1:
            return x0 + (x1 - x0) * (frame - f0) / max(1, f1 - f0)
    return PATH[-1][1]


def pp(t):
    return path_point(t, 0.0, 0.62)


a_keys = [(300, (-2.5, Y, terrain_h(-2.5, Y) + 0.35), None, "LINEAR")]
for f in list(range(334, 669, 12)) + [668]:
    x = carry_x(f)
    bob = 0.06 * abs(math.sin(f * 0.45))
    a_keys.append((f, (x + 0.5, Y, terrain_h(x, Y) + 0.35 + bob),
                   None, "LINEAR"))
a_keys += [
    (705, pp(0.02), None, "LINEAR"),          # placed at trough bottom
    (880, pp(0.96), None, "LINEAR"),          # hauled up (beat 3)
    (915, pp(0.96), None, "LINEAR"),          # tips
    (970, pp(0.02), None, "LINEAR"),          # slides back down
    (1006, pp(0.15), None, "LINEAR"),         # joins the line (beat 4)
    (1264, pp(0.31), None, "LINEAR"),         # heavy creep
    (1312, pp(0.10), None, "LINEAR"),         # reset for pulleys
    (1647, pp(0.35), None, "LINEAR"),         # rises (beat 5)
    (TOTAL, pp(0.35), None, "CONSTANT"),
]
set_keys_safe(bkt_a, "location", a_keys)
rot_keys_safe(bkt_a, 1, [  # pour (beat 2) + tip (beat 3), then upright
    (334, 0.0, None, "LINEAR"), (445, 0.0, None, "LINEAR"),
    (461, 1.1, None, "LINEAR"), (473, 1.1, None, "LINEAR"),
    (485, 0.0, None, "LINEAR"), (880, 0.0, None, "LINEAR"),
    (895, 1.1, None, "LINEAR"), (906, 1.1, None, "LINEAR"),
    (918, 0.0, None, "LINEAR"), (TOTAL, 0.0, None, "CONSTANT"),
])
set_keys_safe(bkt_a, "scale", pop_keys(318, 16, f_out=1648, dur_out=12))
hide_keys(bucket_objs[0], [(1, True), (318, False), (1661, True)])

jam = pp(0.78)
for b, objs, t_join, t_creep, t_reset, jammed in (
        (bkt_b, bucket_objs[1], 0.40, 0.56, 0.35, False),
        (bkt_c, bucket_objs[2], 0.65, 0.81, 0.60, True)):
    keys = [(971, pp(t_join), None, "LINEAR"),
            (1264, pp(t_creep), None, "LINEAR"),
            (1312, pp(t_reset), None, "LINEAR")]
    if jammed:  # wedges at t=0.78 and shakes (v3 scene 5)
        keys.append((1562, jam, None, "LINEAR"))
        for f, dx in [(1572, 0.06), (1582, -0.06), (1592, 0.06),
                      (1602, -0.06), (1647, 0.0)]:
            keys.append((f, (jam[0] + dx, 0, jam[2]), None, "LINEAR"))
    else:
        keys.append((1647, pp(t_reset + 0.25), None, "LINEAR"))
    keys.append((TOTAL, keys[-1][1], None, "CONSTANT"))
    set_keys_safe(b, "location", keys)
    set_keys_safe(b, "scale", pop_keys(971, 14, f_out=1648, dur_out=12))
    hide_keys(objs, [(1, True), (971, False), (1661, True)])

# ------------------------------------------------- bamboo tubes (beat 6)
BASE_ROT = 1.25  # tube axis roughly along the slope (v3 scene 6)


def loop_pos(s):
    if s <= 1.0:
        return path_point(s, 0.0, 0.62)
    return path_point(2.0 - s, -0.85, 0.2)


wmat2, _ = water_mat("PourWater")
splash, splash_objs = capture(
    lambda: box("pour splash", wmat2, 0.3, (5.45, 0, 3.45)))
splash_keys = [(1648, (0.1, 0.1, 0.1), None, "LINEAR")]
for i in range(6):
    tube, tube_objs = capture(lambda n=f"bamboo tube {i+1}":
                              bamboo_tube(n))
    s0 = i / 6.0 * 2.0
    pkeys = []
    for f in range(1648, 2065, 15):
        s = (s0 + (f - 1648) / 416.0 * 1.5) % 2.0
        pkeys.append((f, loop_pos(s), None, "LINEAR"))
    pkeys.append((2064, loop_pos((s0 + 1.5) % 2.0), None, "LINEAR"))
    pkeys.append((TOTAL, pkeys[-1][1], None, "CONSTANT"))
    set_keys_safe(tube, "location", pkeys)
    rot = [(1648, BASE_ROT, None, "LINEAR")]
    dist = (1.0 - s0) % 2.0
    while dist <= 1.5:
        f_tip = int(1648 + dist / 1.5 * 416)
        rot += [(max(1648, f_tip - 8), BASE_ROT, None, "LINEAR"),
                (f_tip, BASE_ROT + 1.2, None, "LINEAR"),
                (min(2064, f_tip + 14), BASE_ROT + 1.2, None, "LINEAR"),
                (min(2064, f_tip + 24), BASE_ROT, None, "LINEAR")]
        splash_keys += [
            (max(1648, f_tip - 2), (0.1, 0.1, 0.1), None, "LINEAR"),
            (f_tip, (1.4, 1.0, 1.0), None, "LINEAR"),
            (min(2064, f_tip + 15), (0.1, 0.1, 0.1), None, "LINEAR"),
        ]
        dist += 2.0
    rot.append((TOTAL, BASE_ROT, None, "CONSTANT"))
    rot_keys_safe(tube, 1, rot)
    # staggered pop-in as buckets swap out; pop down for waterwheel
    set_keys_safe(tube, "scale",
                  pop_keys(1648 + i * 3, 12, f_out=2065, dur_out=12))
    hide_keys(tube_objs, [(1, True), (1648 + i * 3, False),
                          (2078, True)])
splash_keys.append((TOTAL, (0.1, 0.1, 0.1), None, "CONSTANT"))
set_keys_safe(splash, "scale", splash_keys)
hide_keys(splash_objs, [(1, True), (1648, False), (2065, True)])

# ---------------------------------------------- waterwheel + aqueduct
wheel, wheel_objs = capture(waterwheel_v3, (-5.5, 0, 2.0), 2.2)
wheel_empty = reveal_empty(wheel_objs, (-5.5, 0, 0.1), "wheel reveal")
set_keys_safe(wheel_empty, "scale", pop_keys(2075, 26))
hide_keys(wheel_objs, [(1, True), (2075, False)])
rot_keys_safe(wheel, 1, [  # ease in, then steady 4pi over the beat
    (2075, 0.0, None, "BEZIER"),
    (2180, 0.7, None, "LINEAR"),
    (2532, 4 * math.pi, None, "CONSTANT"),
])

_, aqua_objs = capture(aqueduct)  # y=1.6, wheel -> high field
for obj in aqua_objs:  # sweep-build wheel->field by x position
    f_show = 2090 + int(max(0.0, obj.location.x + 4.2) / 9.0 * 30)
    hide_keys([obj], [(1, True), (f_show, False)])
aqua_streaks = streaks((-4.0, 1.6, 3.5), (4.6, 1.6, 3.15), 4,
                       2110, TOTAL, size=0.22)
hide_keys(aqua_streaks, [(1, True), (2110, False)])

# splash puffs at the wheel base, pulsing (v3 scene 7)
smat = streak_mat("SplashMat")
for i, (dx, dy) in enumerate([(0.7, 0.8), (-0.7, -0.7)]):
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=0.4, location=(-5.5 + dx, dy, 0.35))
    p = bpy.context.active_object
    p.name = f"wheel splash {i+1}"
    p.data.materials.append(smat)
    keys = [(2065, (0.1, 0.1, 0.1), None, "LINEAR")]
    for k in range(1, 12):
        keys.append((2064 + k * 40,
                     (1.0, 1.0, 0.7) if k % 2 else (0.1, 0.1, 0.1),
                     None, "LINEAR"))
    keys.append((TOTAL, (0.1, 0.1, 0.1), None, "CONSTANT"))
    set_keys_safe(p, "scale", keys)
    hide_keys([p], [(1, True), (2065, False)])

# ---------------------------------------------------------------- figure
# ONE figure, ONE consolidated location list for all 2,532 frames:
# dig -> walk to bucket -> carry up/down/up -> climb to trough top ->
# pull/strain -> crank -> watch. Bob/walk sampled, LINEAR.
fig_keys = []


def bob(f0, f1, x, y, period=24, amp=0.08, sway=0.0):
    z0 = fig_z(x, y)
    f, k = f0, 0
    while f < f1:
        fig_keys.append((f, (x + (sway if k % 2 else -sway), y,
                             z0 - (amp if k % 2 else 0.0)),
                         None, "LINEAR"))
        f += period // 2
        k += 1
    fig_keys.append((f1, (x, y, z0), None, "LINEAR"))


def walk(f0, f1, p0, p1):
    f = f0
    while f < f1:
        t = (f - f0) / max(1, f1 - f0)
        x = p0[0] + (p1[0] - p0[0]) * t
        y = p0[1] + (p1[1] - p0[1]) * t
        fig_keys.append((f, (x, y, fig_z(x, y)
                             + 0.06 * abs(math.sin(f * 0.45))),
                         None, "LINEAR"))
        f += 12
    fig_keys.append((f1, (p1[0], p1[1], fig_z(p1[0], p1[1])),
                     None, "LINEAR"))


bob(1, 300, -2.7, -1.0, period=24, amp=0.12)          # digs the gap
walk(300, 334, (-2.7, -1.0), (-3.0, Y))               # to the bucket
for f in list(range(334, 669, 12)) + [668]:           # carry (v3 S2)
    x = carry_x(f)
    fig_keys.append((f, (x, Y, terrain_h(x, Y) + 0.48
                         + 0.06 * abs(math.sin(f * 0.45))),
                     None, "LINEAR"))
walk(668, 730, (2.2, Y), (5.5, 1.1))                  # up to trough top
bob(730, 970, 5.5, 1.1, period=24, amp=0.08)          # pulls rope
bob(971, 1312, 5.5, 1.1, period=16, amp=0.1, sway=0.06)  # strains
walk(1312, 1360, (5.5, 1.1), (5.7, -1.3))             # to the wheel
bob(1360, 1647, 5.7, -1.3, period=32, amp=0.04)       # watches jam
bob(1648, 2064, 5.7, -1.3, period=24, amp=0.09)       # cranks
walk(2064, 2120, (5.7, -1.3), (5.5, -1.0))            # steps back
bob(2120, TOTAL, 5.5, -1.0, period=48, amp=0.03)      # watches wheel

body, helm = figure(fig_keys[0][1])
fig_keys = _dedupe(fig_keys)
set_keys_safe(body, "location", fig_keys)
set_keys_safe(helm, "location",
              [(f, (x, y, z + 0.65), e, i)
               for f, (x, y, z), e, i in fig_keys])

# ---------------------------------------------------------------- camera
# One rig, lens 35 constant (dolly, not focal zoom). Keys are
# (frame, target, zoom vs v3 wide, elevation deg, x-offset).
# v3 distance ~18.2 units; zoom z -> distance 18.2/z (1.25..1.85).
# High oblique (42-48 deg down): ground fills the frame, sky <=10%.
# Pattern per beat: arrive medium -> push a little while it works ->
# pull/travel into the next beat. Boundary keys are shared, so beat
# changes are invisible. Action sits centre/upper; bottom ~15% is
# kept for the small bottom captions.
CAM_KEYS = [
    # beat 1 channel: 1.25 -> push 1.55 on the gap -> ease to high field
    (1,    (-1.8, -0.8, 0.6), 1.25, 50, -0.8),
    (240,  (-1.7, -1.2, 0.5), 1.55, 52, -0.4),
    (333,  (-0.4, -0.8, 0.9), 1.40, 51, 0.0),
    # beat 2 hand-carry: track the figure+bucket up, down, up (1.70)
    (445,  (3.4, -1.0, 2.2),  1.70, 52, 0.6),
    (545,  (-0.6, -1.0, 1.0), 1.65, 52, 0.2),
    (668,  (-0.8, -0.6, 0.9), 1.50, 51, 0.0),
    # beat 3 trough: follow the bucket up the diagonal (1.75)
    (790,  (0.8, -0.2, 1.4),  1.70, 52, 0.4),
    (880,  (3.0, 0.0, 2.2),   1.75, 52, 0.6),
    (970,  (2.6, 0.0, 2.0),   1.60, 51, 0.4),
    # beat 4 several buckets: closest resting framing, max 1.85
    (1120, (2.2, 0.0, 1.9),   1.85, 53, 0.4),
    (1312, (0.9, 0.0, 1.5),   1.55, 51, 0.0),
    # beat 5 pulleys: wide enough for both wheels, push to the jam
    (1400, (0.9, 0.0, 1.6),   1.45, 51, -0.2),
    (1562, (2.9, 0.0, 2.2),   1.70, 52, 0.5),
    (1647, (2.4, 0.0, 2.1),   1.55, 51, 0.3),
    # beat 6 chain pump: push/track the tube loop, then to the river
    (1850, (1.6, -0.2, 1.8),  1.75, 52, 0.3),
    (1980, (0.2, -0.2, 1.4),  1.62, 51, 0.0),
    (2064, (-2.4, 0.0, 1.1),  1.50, 51, -0.5),
    # beat 7 waterwheel: hero push 1.65, final pull-back 1.25
    (2200, (-3.0, 0.4, 1.9),  1.65, 50, -0.8),
    (2330, (-3.0, 0.4, 1.9),  1.60, 50, -0.5),
    (2532, (-1.0, 0.3, 1.4),  1.25, 49, -0.2),
]
cam_loc_keys, tgt_keys = [], []
for frame, target, zoom, elev, xoff in CAM_KEYS:
    dist = 18.2 / zoom
    el = math.radians(elev)
    loc = (target[0] + xoff,
           target[1] - dist * math.cos(el),
           target[2] + dist * math.sin(el))
    cam_loc_keys.append((frame, loc, None, "BEZIER"))
    tgt_keys.append((frame, target, None, "BEZIER"))
cam, cam_target = make_camera(cam_loc_keys[0][1], tgt_keys[0][1])
cam.data.lens = 35
set_keys_safe(cam, "location", cam_loc_keys)
set_keys_safe(cam_target, "location", tgt_keys)

# ---------------------------------------------------------------- render
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = int(os.environ.get("RIVER_TAA", "2"))
scene.render.resolution_x = 720
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.fps = FPS
scene.frame_start = 1
scene.frame_end = TOTAL

# colour: v3 set nothing (AgX default + strong fill = pale wash).
# Defaults below chosen from A/B stills; env knobs keep A/B possible.
try:
    scene.view_settings.view_transform = os.environ.get("RIVER_VIEW",
                                                        "AgX")
    scene.view_settings.look = os.environ.get("RIVER_LOOK", "AgX - Punchy")
except Exception as exc:  # invalid look name for the transform
    print(f"colour look fallback: {exc}")
scene.view_settings.exposure = float(os.environ.get("RIVER_EXPOSURE",
                                                    "-0.1"))
_fill.data.energy = float(os.environ.get("RIVER_FILL", "90"))
try:
    scene.eevee.use_gtao = os.environ.get("RIVER_GTAO", "1") == "1"
    scene.eevee.gtao_distance = 0.4
except Exception as exc:
    print(f"GTAO unavailable: {exc}")

outdir = os.path.join(os.getcwd(), "projects/river-water/video-v4")
os.makedirs(outdir, exist_ok=True)

stills = os.environ.get("RIVER_STILLS")
if stills:
    still_dir = os.environ.get("RIVER_STILL_DIR", "/tmp")
    os.makedirs(still_dir, exist_ok=True)
    scene.render.image_settings.file_format = "PNG"
    for f in (int(v) for v in stills.split(",")):
        scene.frame_set(f)
        scene.render.filepath = os.path.join(still_dir,
                                             f"v4still-{f}.png")
        bpy.ops.render.render(write_still=True)
        print(f"Still frame {f} -> {scene.render.filepath}")
else:
    rng = os.environ.get("RIVER_FRAMES")
    if rng:
        start, end = (int(v) for v in rng.split(":"))
        scene.frame_start, scene.frame_end = start, end
        os.makedirs(os.path.join(outdir, "parts"), exist_ok=True)
        out = os.path.join(outdir, "parts", f"part-{start}-{end}.mp4")
    else:
        out = os.path.join(outdir, "river-continuous.mp4")
    scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
    scene.render.filepath = out
    bpy.ops.render.render(animation=True)
    print(f"Rendered -> {out}")
print("River v4 continuous done")
