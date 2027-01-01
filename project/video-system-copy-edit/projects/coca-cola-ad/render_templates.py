"""Coca-Cola product ad test - Blender only, procedural, no downloaded assets.
Vertical 720x1280, 12s, 24fps. Env: MODE=still FRAME=270 | MODE=anim
Applies ADS_MODE product-commercial workflow: simple set, reflective table,
warm bulb bokeh, overhead/back/background/key/rim/blue-accent lights,
tinted glass, noise roughness, condensation droplets, label, camera
reveal -> glass orbit -> macro droplets -> hero.
"""
import bpy, os, math, random
from mathutils import Vector
random.seed(7)
MODE = os.environ.get("MODE", "still")
TEMPLATE = int(os.environ.get("TEMPLATE", "1"))
END = {1:288,2:240,3:240}[TEMPLATE]
FRAME = int(os.environ.get("FRAME", "270"))
OUT = os.path.dirname(os.path.abspath(__file__))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        scene.render.engine = eng; break
    except Exception:
        pass
scene.render.resolution_x, scene.render.resolution_y = 720, 1280
scene.render.resolution_percentage = int(os.environ.get("RES_PCT","100"))
scene.render.fps = 24
scene.frame_start, scene.frame_end = 1, END
scene.view_settings.view_transform = 'Filmic'
scene.view_settings.look = 'Medium High Contrast'
scene.view_settings.exposure = -0.4
ee = scene.eevee
for attr, val in [("taa_render_samples", int(os.environ.get("SAMPLES","2"))), ("use_shadow_high_bitdepth", True),
                  ("use_ssr", False), ("use_ssr_refraction", False),
                  ("use_bloom", False), ("use_soft_shadows", False)]:
    if hasattr(ee, attr):
        try: setattr(ee, attr, val)
        except Exception: pass
world = bpy.data.worlds.new("World"); scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.002, 0.004, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.55

def mat(name, color, rough=0.35, metal=0.0, alpha=1.0, emission=None, estr=0.0,
        noise_rough=False, transmission=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Alpha" in bsdf.inputs: bsdf.inputs["Alpha"].default_value = alpha
    for key in ("Transmission Weight", "Transmission"):
        if key in bsdf.inputs: bsdf.inputs[key].default_value = transmission
    if emission:
        for key in ("Emission Color", "Emission"):
            if key in bsdf.inputs: bsdf.inputs[key].default_value = (*emission, 1)
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = estr
    if alpha < 1:
        try: m.blend_method = 'BLEND'
        except Exception: pass
        try: m.shadow_method = 'NONE'
        except Exception: pass
    if noise_rough:  # tutorial: noise scale 7.2 + color ramp -> roughness
        nt = m.node_tree.nodes.new("ShaderNodeTexNoise")
        nt.inputs["Scale"].default_value = 7.2
        nt.inputs["Detail"].default_value = 4.0
        ramp = m.node_tree.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.25
        ramp.color_ramp.elements[0].color = (0.03, 0.03, 0.03, 1)
        ramp.color_ramp.elements[1].position = 0.75
        ramp.color_ramp.elements[1].color = (0.28, 0.28, 0.28, 1)
        m.node_tree.links.new(nt.outputs["Fac"], ramp.inputs["Fac"])
        m.node_tree.links.new(ramp.outputs["Color"], bsdf.inputs["Roughness"])
    return m

M = {
 "cola":   mat("cola", (0.016, 0.003, 0.001), 0.08, noise_rough=True),
 "bottle": mat("bottle_glass", (0.10, 0.02, 0.005), 0.06, alpha=0.42, noise_rough=True),
 "glass":  mat("glass", (0.85, 0.92, 1.0), 0.04, alpha=0.08),
 "red":    mat("label_red", (0.72, 0.008, 0.02), 0.28),
 "white":  mat("white", (1, 1, 1), 0.35, emission=(1, 1, 1), estr=0.25),
 "foam":   mat("foam", (0.96, 0.86, 0.68), 0.65),
 "ice":    mat("ice", (0.75, 0.88, 1.0), 0.12, alpha=0.72),
 "drop":   mat("droplet", (0.45, 0.58, 0.72), 0.03, alpha=0.55),
 "bubble": mat("bubble", (1.0, 0.82, 0.55), 0.1, alpha=0.75, emission=(1, 0.7, 0.4), estr=0.35),
 "table":  mat("table", (0.010, 0.007, 0.007), 0.42, metal=0.10),
 "bg":     mat("bg_red", (0.07, 0.002, 0.004), 0.85),
 "bulb":   mat("bulb", (1, 0.62, 0.22), 0.4, emission=(1, 0.55, 0.16), estr=2.6),
 "cap":    mat("cap", (0.75, 0.01, 0.02), 0.3, metal=0.55),
}

def link(obj, material=None, parent=None):
    if material: obj.data.materials.append(material)
    if parent: obj.parent = parent
    return obj

def lathe(name, profile, material, loc=(0, 0, 0), seg=48, parent=None):
    verts, faces = [], []
    for r, z in profile:
        for i in range(seg):
            a = 2 * math.pi * i / seg
            verts.append((r * math.cos(a), r * math.sin(a), z))
    for j in range(len(profile) - 1):
        for i in range(seg):
            a, b = j * seg + i, j * seg + (i + 1) % seg
            faces.append((a, b, b + seg, a + seg))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob)
    ob.location = loc
    for p in me.polygons: p.use_smooth = True
    return link(ob, material, parent)

def prim(kind, name, loc, scale, material, parent=None, rot=(0, 0, 0)):
    ops = {"cube": bpy.ops.mesh.primitive_cube_add,
           "sphere": bpy.ops.mesh.primitive_uv_sphere_add,
           "ico": bpy.ops.mesh.primitive_ico_sphere_add,
           "cyl": bpy.ops.mesh.primitive_cylinder_add,
           "plane": bpy.ops.mesh.primitive_plane_add,
           "torus": bpy.ops.mesh.primitive_torus_add}
    kw = {}
    if kind == "ico": kw["subdivisions"] = 1
    if kind == "sphere": kw.update(segments=20, ring_count=12)
    if kind == "cyl": kw["vertices"] = 40
    ops[kind](location=loc, **kw)
    ob = bpy.context.active_object; ob.name = name
    ob.scale = scale; ob.rotation_euler = rot
    if kind in ("sphere", "ico", "cyl"):
        for p in ob.data.polygons: p.use_smooth = True
    return link(ob, material, parent)

def empty(name, loc):
    ob = bpy.data.objects.new(name, None); scene.collection.objects.link(ob)
    ob.location = loc; return ob

# ---- set: reflective table + deep red background + bulb bokeh ----
prim("plane", "table", (0, 0.4, 0), (7, 5, 1), M["table"])
prim("plane", "background", (0, 2.6, 2.4), (8, 4.2, 1), M["bg"], rot=(math.radians(90), 0, 0))
# soft red glow disc behind product
prim("sphere", "red_glow", (0, 2.45, 1.7), (3.4, 0.18, 3.4),
     mat("glow", (0.13, 0.003, 0.006), 1, emission=(0.30, 0.006, 0.012), estr=0.22))
for i in range(16):
    x = -3.4 + (i % 9) * 0.85 + random.uniform(-.18, .18)
    z = 2.55 + (i // 9) * 0.75 + random.uniform(-.15, .15) - abs(x) * 0.08
    r = random.uniform(0.055, 0.13)
    prim("sphere", f"bulb{i}", (x, 2.25, z), (r, r, r), M["bulb"])

# ---- bottle (procedural contour lathe) ----
bottle = empty("bottle_group", (-0.50, 0, 0))
profile = [(0.001, 0.02), (0.26, 0.02), (0.325, 0.07), (0.335, 0.30),
           (0.30, 0.55), (0.325, 0.78), (0.335, 1.05), (0.31, 1.32),
           (0.24, 1.58), (0.145, 1.82), (0.115, 2.02), (0.115, 2.20),
           (0.135, 2.24), (0.135, 2.31), (0.001, 2.31)]
lathe("bottle_glass", profile, M["bottle"], parent=bottle)
inner = [(r * 0.92, z) for r, z in profile[:-3]] + [(0.001, 2.02)]
lathe("bottle_cola", inner, M["cola"], parent=bottle)
lathe("label", [(0.342, 0.72), (0.342, 1.28)], M["red"], parent=bottle)
lathe("neck_label", [(0.122, 1.92), (0.122, 2.10)], M["red"], parent=bottle)
prim("cyl", "cap", (0, 0, 2.345), (0.14, 0.14, 0.045), M["cap"], parent=bottle)
# label text, tangent to bottle front (-Y)
bpy.ops.object.text_add(location=(0, -0.352, 1.02), rotation=(math.radians(90), 0, 0))
txt = bpy.context.active_object; txt.name = "label_text"
txt.data.body = "Coca-Cola"; txt.data.align_x = 'CENTER'; txt.data.align_y = 'CENTER'
txt.data.size = 0.105; txt.data.extrude = 0.003
txt.data.materials.append(M["white"]); txt.parent = bottle
# condensation droplets on bottle surface
def bottle_r(z):
    for (r1, z1), (r2, z2) in zip(profile, profile[1:]):
        if z1 <= z <= z2:
            return r1 + (r2 - r1) * (z - z1) / max(z2 - z1, 1e-6)
    return 0.12
droplets = []
for i in range(65):
    z = random.uniform(0.12, 2.05); a = random.uniform(0, 2 * math.pi)
    r = bottle_r(z) + 0.004; s = random.uniform(0.009, 0.024)
    d = prim("ico", f"drop{i}", (r * math.cos(a), r * math.sin(a), z),
             (s, s, s * 1.35), M["drop"], parent=bottle)
    droplets.append(d)

# ---- glass of cola with ice, foam, bubbles ----
glass_g = empty("glass_group", (0.62, 0.05, 0))
lathe("glass_wall", [(0.001, 0.03), (0.30, 0.03), (0.33, 0.08), (0.40, 1.18),
                     (0.415, 1.24)], M["glass"], parent=glass_g)
lathe("glass_cola", [(0.001, 0.06), (0.29, 0.06), (0.375, 1.06), (0.001, 1.06)],
      M["cola"], parent=glass_g)
foam = []
for i in range(16):
    a = random.uniform(0, 2 * math.pi); rr = random.uniform(0, 0.30)
    s = random.uniform(0.06, 0.13)
    foam.append(prim("ico", f"foam{i}", (rr * math.cos(a), rr * math.sin(a),
                     1.08 + random.uniform(0, 0.07)), (s, s, s * 0.55), M["foam"], parent=glass_g))
ice = []
for i in range(6):
    a = i * 1.05; rr = 0.16 if i else 0.0
    c = prim("cube", f"ice{i}", (rr * math.cos(a), rr * math.sin(a), 1.06 + (i % 3) * 0.07),
             (0.082, 0.082, 0.082), M["ice"], parent=glass_g,
             rot=(random.uniform(0, .7), random.uniform(0, .7), random.uniform(0, .7)))
    ice.append(c)
bubbles = []
for i in range(36):
    a = random.uniform(0, 2 * math.pi); rr = random.uniform(0, 0.28)
    s = random.uniform(0.012, 0.035); z0 = random.uniform(0.12, 0.95)
    b = prim("ico", f"bubble{i}", (rr * math.cos(a), rr * math.sin(a), z0),
             (s, s, s), M["bubble"], parent=glass_g)
    b.keyframe_insert("location", frame=1)
    b.location.z = min(z0 + random.uniform(0.45, 0.85), 1.10)
    b.keyframe_insert("location", frame=288)
    bubbles.append(b)
# straw, red/white feel (single red)
prim("cyl", "straw", (0.16, 0, 1.45), (0.035, 0.035, 0.55), M["red"],
     parent=glass_g, rot=(0, math.radians(16), 0))

# ---- lights: tutorial rig ----
def area(name, loc, energy, color, size, target=(0, 0, 1.0), shadow=False):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy
    ld.color = color; ld.use_shadow = shadow; ld.shape = 'RECTANGLE'; ld.size = size; ld.size_y = size * 0.6
    ob = bpy.data.objects.new(name, ld); scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return ob
overhead = area("overhead_soft", (0, 0.7, 4.6), 70, (1, 0.9, 0.8), 3.2)
back     = area("back", (0, 1.9, 2.0), 130, (1, 0.55, 0.25), 2.4)
bg_light = area("background_light", (0, -1.5, 2.6), 18, (1, 0.35, 0.18), 3.0, target=(0, 2.6, 1.8))
key      = area("key_right", (3.0, -2.2, 2.2), 110, (1, 0.82, 0.62), 2.0, shadow=False)
rim      = area("rim", (-3.0, 0.9, 2.4), 170, (1, 0.6, 0.3), 1.6, shadow=False)
blue     = area("blue_accent", (-2.6, -2.0, 1.1), 55, (0.25, 0.5, 1.0), 1.8)

# ---- camera + target, one continuous move ----
target = empty("cam_target", (-0.5, 0, 0.8))
cam_data = bpy.data.cameras.new("cam"); cam_data.lens = 40
cam_data.dof.use_dof = False; cam_data.dof.focus_object = target
cam_data.dof.aperture_fstop = 3.2
cam = bpy.data.objects.new("cam", cam_data); scene.collection.objects.link(cam)
scene.camera = cam
con = cam.constraints.new('TRACK_TO'); con.target = target
con.track_axis = 'TRACK_NEGATIVE_Z'; con.up_axis = 'UP_Y'

cam_keys = [  # frame, cam loc, target loc
 (1,   (-0.15, -4.0, 0.55), (-0.50, 0, 0.70)),   # dark reveal, low
 (72,  (-0.75, -4.5, 1.75), (-0.35, 0, 1.20)),   # pan up, bottle spin done
 (144, ( 1.75, -3.1, 1.65), ( 0.62, 0, 0.85)),   # orbit/push to glass
 (216, (-0.42, -2.65, 1.55), (-0.50, 0, 1.22)),  # macro droplets/label
 (288, ( 0.00, -4.65, 1.50), ( 0.02, 0, 1.12)),   # hero pull-back
]
for f, cl, tl in cam_keys:
    cam.location = cl; cam.keyframe_insert("location", frame=f)
    target.location = tl; target.keyframe_insert("location", frame=f)

# bottle spin: label starts away, lands front, gentle sway, front at hero
for f, deg in [(1, -200), (72, 0), (144, 24), (216, -14), (288, 0)]:
    bottle.rotation_euler = (0, 0, math.radians(deg))
    bottle.keyframe_insert("rotation_euler", frame=f)
# glass slow turn so ice/bubbles catch light
for f, deg in [(1, 0), (144, -28), (288, -55)]:
    glass_g.rotation_euler = (0, 0, math.radians(deg))
    glass_g.keyframe_insert("rotation_euler", frame=f)
# light sweep reveal 0-3s, then settle; blue accent pulses at macro
for light, keys in [(key, [(1, 8), (48, 130), (288, 110)]),
                    (overhead, [(1, 12), (60, 85), (288, 85)]),
                    (rim, [(1, 25), (72, 170), (288, 170)]),
                    (blue, [(1, 10), (180, 42), (288, 28)])]:
    for f, e in keys:
        light.data.energy = e; light.data.keyframe_insert("energy", frame=f)
for f, x in [(1, -2.6), (60, 3.0), (288, 3.0)]:
    key.location.x = x; key.keyframe_insert("location", frame=f)
# ice bob + foam breathing
for i, c in enumerate(ice):
    z0 = c.location.z
    for f, dz in [(1, 0), (96, 0.025), (192, -0.015), (288, 0.02)]:
        c.location.z = z0 + dz; c.keyframe_insert("location", frame=f)
# a few droplets slide during macro
for d in droplets[:36]:
    z0 = d.location.z
    d.keyframe_insert("location", frame=144)
    d.location.z = max(z0 - random.uniform(0.08, 0.22), 0.08)
    d.keyframe_insert("location", frame=240)


# ---- TEMPLATE customization (improvements over v1 + 3 distinct templates) ----
def clear_anim(ob):
    if ob.animation_data: ob.animation_data_clear()
def set_cam(keys):
    clear_anim(cam); clear_anim(target)
    for f, cl, tl in keys:
        cam.location = cl; cam.keyframe_insert("location", frame=f)
        target.location = tl; target.keyframe_insert("location", frame=f)
def set_rot(ob, keys):
    clear_anim(ob)
    for f, e in keys:
        ob.rotation_euler = e; ob.keyframe_insert("rotation_euler", frame=f)
def bg_color(rgb, estr=0.0):
    bsdf = M["bg"].node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    for k in ("Emission Color","Emission"):
        if k in bsdf.inputs: bsdf.inputs[k].default_value = (*rgb, 1)
    if "Emission Strength" in bsdf.inputs: bsdf.inputs["Emission Strength"].default_value = estr
# glossy floor strips + halo ring + label wave (all templates, richer than v1)
prim("torus", "halo_ring", (0,2.35,1.65), (1.05,1.05,0.16),
     mat("ring", (0.9,0.03,0.04), 0.25, emission=(0.9,0.02,0.03), estr=1.1),
     rot=(math.radians(90),0,0))
# ORIGINAL TASTE small text
bpy.ops.object.text_add(location=(0,-0.355,0.90), rotation=(math.radians(90),0,0))
ot = bpy.context.active_object; ot.name="original_taste"
ot.data.body="ORIGINAL TASTE"; ot.data.align_x='CENTER'; ot.data.align_y='CENTER'
ot.data.size=0.045; ot.data.extrude=0.002
ot.data.materials.append(M["white"]); ot.parent=bottle

if TEMPLATE == 1:
    bg_color((0.045,0.001,0.003), 0.25)
    # keep original cinematic camera; add slow bottle rise feel via target already set
elif TEMPLATE == 2:
    bg_color((0.22,0.008,0.012), 0.55)
    bottle.location = (-0.72, 0.05, 0); glass_g.location = (0.58, -0.05, 0)
    set_rot(bottle, [(1,(0,math.radians(18),math.radians(-160))),(60,(0,math.radians(26),0)),
                     (120,(0,math.radians(20),math.radians(18))),(180,(0,math.radians(10),math.radians(-10))),
                     (240,(0,0,0))])
    set_rot(glass_g, [(1,(0,0,0)),(120,(0,0,math.radians(-35))),(240,(0,0,math.radians(-70)))])
    set_cam([(1,(-0.2,-4.6,1.5),(0,0,1.1)),(30,(0.7,-2.7,1.7),(0.55,0,1.0)),
             (60,(-0.9,-3.0,2.0),(-0.6,0,1.5)),(90,(0.9,-2.5,1.3),(0.58,0,0.9)),
             (120,(-0.3,-4.2,1.8),(0,0,1.15)),(160,(0.4,-2.8,1.6),(0.3,0,1.2)),
             (200,(-0.6,-3.4,1.9),(-0.4,0,1.3)),(240,(0,-4.7,1.55),(0,0,1.12))])
    # pour stream: spheres along arc bottle mouth -> glass, pulsing
    stream_m = mat("stream", (0.09,0.012,0.003), 0.05, alpha=0.92, emission=(0.25,0.03,0.01), estr=0.35)
    for i in range(44):
        t=i/43; x=-0.38+(0.58+0.38)*t; z=2.28+(1.22-2.28)*(t*t); y=-0.08+0.03*t
        s=0.020+0.022*t
        ob=prim("ico", f"stream{i}", (x,y,z), (s,s,s*1.5), stream_m)
        for f, sc in [(1,0.55),(45,1.15),(90,0.8),(150,1.2),(205,0.65),(240,0.25)]:
            ob.scale=(s*sc,s*sc,s*1.5*sc); ob.keyframe_insert("scale", frame=f)
    # splash crown droplets jumping around glass rim
    for i in range(46):
        a=random.uniform(0,2*math.pi); rr=random.uniform(0.18,0.48)
        x=0.58+rr*math.cos(a); y=-0.05+rr*math.sin(a)*0.7; z0=1.18+random.uniform(0,0.15)
        s=random.uniform(0.012,0.032)
        ob=prim("ico", f"splash{i}", (x,y,z0), (s,s,s*1.4), M["bubble"])
        ph=(i%4)*15
        for f, dz in [(1,0),(30+ph,random.uniform(0.25,0.65)),(75+ph,0.05),(130+ph,random.uniform(0.3,0.7)),(190+ph,0.02),(240,0.12)]:
            ob.location=(x+dz*0.18*math.cos(a), y, z0+dz); ob.keyframe_insert("location", frame=min(f,240))
    # flying / rotating ice cubes
    for i in range(9):
        a=i/9*2*math.pi; x=math.cos(a)*1.35; z=1.55+math.sin(a)*0.85
        ob=prim("cube", f"flyice{i}", (x,0.55,z), (0.075,0.075,0.075), M["ice"],
                rot=(random.uniform(0,1),random.uniform(0,1),random.uniform(0,1)))
        for f in (1,80,160,240):
            aa=a+(f-1)/239*math.pi*1.2
            ob.location=(math.cos(aa)*1.35, 0.55, 1.55+math.sin(aa)*0.85)
            ob.rotation_euler=(f*0.02+i, f*0.015, i)
            ob.keyframe_insert("location", frame=f); ob.keyframe_insert("rotation_euler", frame=f)
    for light, e in [(key,150),(overhead,110),(blue,45),(rim,190)]:
        clear_anim(light); clear_anim(light.data); light.data.energy=e
elif TEMPLATE == 3:
    bg_color((0.30,0.010,0.016), 0.7)
    bottle.location=(0,0.12,0); bottle.scale=(1.18,1.18,1.18)
    glass_g.location=(0.92,0.42,0); glass_g.scale=(0.82,0.82,0.82)
    set_rot(bottle, [(1,(0,0,math.radians(-35))),(80,(0,0,math.radians(12))),
                     (160,(0,0,math.radians(-8))),(240,(0,0,0))])
    set_cam([(1,(0,-5.2,1.65),(0,0,1.25)),(80,(-0.85,-4.3,1.8),(0,0,1.3)),
             (160,(0.85,-4.0,1.55),(0,0,1.25)),(240,(0,-4.85,1.6),(0,0,1.28))])
    # moving red/white agency panels behind product
    panel_r = mat("panel_red", (0.85,0.01,0.03), 0.35, emission=(0.7,0.01,0.02), estr=0.8)
    panel_w = mat("panel_white", (0.55,0.02,0.03), 0.35, emission=(0.45,0.015,0.02), estr=0.6)
    for i in range(7):
        x=-2.4+i*0.8
        ob=prim("cube", f"panel{i}", (x,2.05,1.7), (0.30,0.06,2.0), panel_w if i%2 else panel_r)
        for f, dx in [(1,0),(120,0.35 if i%2 else -0.35),(240,0)]:
            ob.location.x=x+dx; ob.keyframe_insert("location", frame=f)
    for light, e in [(key,140),(overhead,120),(blue,35),(rim,180)]:
        clear_anim(light); clear_anim(light.data); light.data.energy=e

# smooth interpolation everywhere
for ob in bpy.data.objects:
    if ob.animation_data and ob.animation_data.action:
        for fc in ob.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'BEZIER'; kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'

scene.render.image_settings.file_format = 'PNG'
if MODE == "still":
    scene.frame_set(FRAME)
    scene.render.filepath = os.path.join(OUT, f"still_t{TEMPLATE}_{FRAME:03d}.png")
    bpy.ops.render.render(write_still=True)
else:
    scene.render.filepath = os.path.join(OUT, f"frames_t{TEMPLATE}", "f_")
    bpy.ops.render.render(animation=True)
print("DONE", MODE, FRAME)
