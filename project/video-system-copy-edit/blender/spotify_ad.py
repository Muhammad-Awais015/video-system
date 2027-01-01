import bpy, math, os, random
from mathutils import Vector

random.seed(7)
# clean
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.frame_start, scene.frame_end = 1, 384
scene.render.fps = 24
scene.render.resolution_x, scene.render.resolution_y = 720, 1280
scene.render.resolution_percentage = 100
try: scene.render.engine = 'BLENDER_EEVEE_NEXT'
except Exception: scene.render.engine = 'BLENDER_EEVEE'
try:
    scene.eevee.taa_render_samples = 2
    scene.eevee.use_bloom = True
    scene.eevee.bloom_threshold = 0.85
    scene.eevee.bloom_intensity = 0.22
    scene.eevee.bloom_radius = 4.0
    scene.eevee.use_gtao = True
except Exception as e:
    print("eevee opts", e)
scene.view_settings.view_transform = 'AgX'
try: scene.view_settings.look = 'AgX - Punchy'
except Exception: pass
scene.view_settings.exposure = 0.15
world = bpy.data.worlds.new("W"); scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.004,0.006,0.005,1)
world.node_tree.nodes["Background"].inputs[1].default_value = 1.0

GREEN=(0.01,0.62,0.11,1); GREEN2=(0.005,0.32,0.055,1)
def mat(name,color,rough=0.4,metal=0.0,emit=0.0,emit_color=None):
    m=bpy.data.materials.new(name); m.use_nodes=True
    bs=m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value=color
    bs.inputs["Roughness"].default_value=rough
    bs.inputs["Metallic"].default_value=metal
    if emit>0:
        # Blender 4.0: Emission Color / Emission Strength (older: Emission)
        for k in ("Emission Color","Emission"):
            if k in bs.inputs: bs.inputs[k].default_value=emit_color or color; break
        if "Emission Strength" in bs.inputs: bs.inputs["Emission Strength"].default_value=emit
    return m

M = {
 'phone': mat("phone",(0.01,0.01,0.012,1),0.18,0.6),
 'screen': mat("screen",(0.015,0.015,0.018,1),0.35,0,0.55,(0.02,0.02,0.025,1)),
 'green': mat("green",GREEN,0.3,0,0.55,GREEN),
 'green_soft': mat("green_soft",GREEN2,0.4,0,0.4,GREEN),
 'white': mat("white",(1,1,1,1),0.4,0,0.42,(1,1,1,1)),
 'grey': mat("grey",(0.55,0.57,0.58,1),0.5,0,0.3,(0.5,0.52,0.53,1)),
 'dark': mat("dark",(0.008,0.01,0.009,1),0.6,0),
 'black': mat("black",(0,0,0,1),0.5,0,0.15,(0,0,0,1)),
 'cardbg': mat("cardbg",(0.05,0.05,0.06,1),0.4,0,0.5,(0.04,0.04,0.05,1)),
 'purple': mat("purple",(0.10,0.01,0.45,1),0.4,0,0.32,(0.14,0.02,0.6,1)),
 'pink': mat("pink",(0.80,0.05,0.24,1),0.4,0,0.32,(0.9,0.07,0.3,1)),
 'orange': mat("orange",(0.9,0.16,0.01,1),0.4,0,0.32,(0.95,0.2,0.02,1)),
 'blue': mat("blue",(0.01,0.09,0.85,1),0.4,0,0.32,(0.02,0.12,0.95,1)),
 'teal': mat("teal",(0,0.42,0.38,1),0.4,0,0.32,(0,0.55,0.5,1)),
 'yellow': mat("yellow",(1,0.8,0.1,1),0.4,0,0.32,(1,0.85,0.15,1)),
}

rig = bpy.data.objects.new("PhoneRig", None); scene.collection.objects.link(rig)

def finish(o, material=None, parent=None, bevel=0.0):
    if material: o.data.materials.append(material)
    if bevel>0:
        mod=o.modifiers.new("bev","BEVEL"); mod.width=bevel; mod.segments=3
    if parent: o.parent=parent
    return o

def box(name,loc,scale,material,parent=None,bevel=0.0,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return finish(o,material,parent,bevel)

def plane(name,loc,w,h,material,parent=None,rot_x=math.pi/2):
    bpy.ops.mesh.primitive_plane_add(location=loc, rotation=(rot_x,0,0))
    o=bpy.context.object; o.name=name; o.dimensions=(w,h,0)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return finish(o,material,parent)

def disc(name,loc,r,material,parent=None):
    bpy.ops.mesh.primitive_circle_add(vertices=48, radius=r, fill_type='NGON', location=loc, rotation=(math.pi/2,0,0))
    o=bpy.context.object; o.name=name
    return finish(o,material,parent)

def text(name,body,loc,size,material,parent=None,align='CENTER'):
    bpy.ops.object.text_add(location=loc, rotation=(math.pi/2,0,0))
    o=bpy.context.object; o.name=name; o.data.body=body; o.data.size=size
    o.data.align_x=align; o.data.align_y='CENTER'; o.data.extrude=0.004
    return finish(o,material,parent)

def arc(name,center,r,y,material,parent=None,width=0.035):
    # curved line like Spotify waves: arc opening downward, in XZ plane at fixed y
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=width; cu.bevel_resolution=3
    sp=cu.splines.new('POLY'); pts=[]
    for i in range(17):
        a=math.radians(200-140*i/16)  # sweep over the top
        pts.append((center[0]+r*math.cos(a), y, center[1]+r*math.sin(a)*0.72))
    sp.points.add(len(pts)-1)
    for p,co in zip(sp.points,pts): p.co=(*co,1)
    o=bpy.data.objects.new(name,cu); scene.collection.objects.link(o)
    return finish(o,material,parent)

# backdrop + floor glow disc
plane("backdrop",(0,2.6,0),18,18,M['dark'])
bpy.ops.mesh.primitive_circle_add(vertices=48,radius=2.6,fill_type='NGON',location=(0,0.4,-2.35))
finish(bpy.context.object, mat("floor",(0.01,0.03,0.018,1),0.25,0.2,0.35,(0.01,0.12,0.05,1)))

# ---- phone ----
box("phone",(0,0,0),(1.62,0.14,3.42),M['phone'],rig,bevel=0.09)
plane("screen",(0,-0.078,0),1.46,3.26,M['screen'],rig)
# notch pill
box("notch",(0,-0.09,1.52),(0.42,0.02,0.09),M['black'],rig,bevel=0.04)
FY=-0.095  # UI front y
# logo
disc("logo",(-0.42,FY,1.22),0.21,M['green'],rig)
for i,(r,dz) in enumerate([(0.135,0.055),(0.105,0.0),(0.075,-0.055)]):
    arc(f"wave{i}",(-0.42,1.22+dz),r,FY-0.012,M['black'],rig,width=0.020)
text("brand","Spotify",(0.18,FY,1.22),0.30,M['white'],rig)
text("greet","Good evening",(0,FY,0.82),0.17,M['white'],rig)
# main album card
box("album",(0,FY+0.01,0.08),(1.08,0.03,1.08),M['purple'],rig,bevel=0.05)
disc("album_disc",(0,FY-0.02,0.16),0.34,M['pink'],rig)
disc("album_hole",(0,FY-0.03,0.16),0.10,M['black'],rig)
# song
text("song","Midnight City Lights",(0,FY,-0.68),0.145,M['white'],rig)
text("artist","Nova Waves",(0,FY,-0.88),0.115,M['grey'],rig)
# progress
box("prog_bg",(0,FY,-1.08),(1.15,0.02,0.035),M['grey'],rig,bevel=0.015)
prog=box("prog_fill",(-0.57,FY-0.012,-1.08),(0.02,0.02,0.04),M['green'],rig,bevel=0.015)
prog.data.transform  # origin at centre; animate scale x + location in keyframes below
# controls
play=disc("play",(0,FY,-1.38),0.21,M['green'],rig)
_me=bpy.data.meshes.new("play_tri")
_me.from_pydata([(-0.07,FY-0.02,-1.38-0.10),(-0.07,FY-0.02,-1.38+0.10),(0.11,FY-0.02,-1.38)],[],[(0,1,2)])
_me.update()
tri=bpy.data.objects.new("play_tri",_me); scene.collection.objects.link(tri); finish(tri,M['black'],rig)
for sx in (-0.48,0.48):
    disc("skip",(sx,FY,-1.38),0.07,M['white'],rig)

# ---- floating album cards ----
cards=[]
card_specs=[(-1.22,0.55,1.05,'orange'),(1.22,0.55,0.85,'blue'),(-1.20,0.45,-0.75,'teal'),(1.20,0.45,-0.95,'pink')]
for i,(x,y,z,c) in enumerate(card_specs):
    g=bpy.data.objects.new(f"CardRig{i}",None); g.location=(x,y,z); scene.collection.objects.link(g)
    box(f"card{i}",(0,0,0),(0.72,0.04,0.72),M[c],g,bevel=0.06)
    disc(f"card_disc{i}",(0,-0.035,0.08),0.20,M['white'],g)
    disc(f"card_hole{i}",(0,-0.045,0.08),0.065,M['black'],g)
    box(f"card_line{i}",(0,-0.035,-0.24),(0.44,0.02,0.05),M['white'],g,bevel=0.02)
    cards.append(g)

# rings behind phone
rings=[]
for i,r in enumerate([1.55,1.95]):
    bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=0.018,major_segments=72,minor_segments=8,
        location=(0,0.55,0),rotation=(math.pi/2,0,0))
    o=bpy.context.object; o.name=f"ring{i}"; finish(o,M['green_soft'] if i else M['green']); rings.append(o)

# equalizer bars bottom left/right
bars=[]
for i in range(14):
    x=-1.55+i*0.24 if i<7 else 0.35+(i-7)*0.24
    # place across bottom behind phone, visible at sides
    x=-1.56+i*0.24
    b=box(f"eq{i}",(x,0.75,-2.05),(0.11,0.06,0.5),M['green'] if i%3 else M['green_soft'],bevel=0.03)
    bars.append(b)

# particles
parts=[]
for i in range(36):
    x=random.uniform(-2.2,2.2); z=random.uniform(-2.2,2.4); y=random.uniform(-0.4,1.2)
    if abs(x)<0.95 and abs(z)<1.85: x+= 1.3 if x>=0 else -1.3
    bpy.ops.mesh.primitive_uv_sphere_add(radius=random.uniform(0.015,0.045),location=(x,y,z))
    o=bpy.context.object; o.name=f"p{i}"; finish(o,M['green']); parts.append((o,z))

# text beats (in world, below phone)
t1=text("tagline","Music for everyone",(0,-0.3,-2.08),0.22,M['white'])
t2=text("endline","Listen free",(0,-0.3,-2.08),0.28,M['green'])

# lights
def light(name,typ,loc,energy,color,size=3):
    d=bpy.data.lights.new(name,typ); d.energy=energy; d.color=color
    if typ=='AREA': d.shape='DISK'; d.size=size
    o=bpy.data.objects.new(name,d); o.location=loc; scene.collection.objects.link(o); return o
key=light("key",'AREA',(-3,-5,3),650,(1,1,1),4)
for o in [key]:
    o.rotation_euler=(Vector((0,0,0))-Vector(o.location)).to_track_quat('-Z','Y').to_euler()
light("greenL",'POINT',(-3.2,-1.5,0.5),55,(0.1,1,0.35))
light("greenR",'POINT',(3.2,-1.5,-0.5),55,(0.1,1,0.35))
light("front",'POINT',(0,-4,0),25,(1,1,1))

# camera + target
cam_data=bpy.data.cameras.new("cam"); cam_data.lens=52
cam=bpy.data.objects.new("cam",cam_data); scene.collection.objects.link(cam); scene.camera=cam
target=bpy.data.objects.new("target",None); scene.collection.objects.link(target)
con=cam.constraints.new('TRACK_TO'); con.target=target; con.track_axis='TRACK_NEGATIVE_Z'; con.up_axis='UP_Y'

def key_loc(o,f,loc):
    o.location=loc; o.keyframe_insert("location",frame=f)
def key_scale(o,f,s):
    o.scale=s; o.keyframe_insert("scale",frame=f)
def key_rot(o,f,r):
    o.rotation_euler=r; o.keyframe_insert("rotation_euler",frame=f)

# camera path: logo close -> pull/orbit -> play push -> hero
cam_keys=[(1,(-0.55,-3.9,1.45),(0,0,1.05)),
          (72,(-2.2,-6.4,0.75),(0,0,0.15)),
          (150,(-1.4,-5.6,0.1),(0,0,-0.35)),
          (216,(0.55,-4.5,-0.65),(0,0,-1.05)),
          (300,(2.0,-6.2,0.55),(0,0,-0.1)),
          (384,(0,-8.0,0.3),(0,0,-0.35))]
for f,cl,tl in cam_keys:
    key_loc(cam,f,cl); key_loc(target,f,tl)

# phone sway / bob
for f in range(1,385,48):
    ph=(f-1)/48*math.pi/2
    key_rot(rig,f,(0,math.radians(6*math.sin(ph)),math.radians(2.5*math.sin(ph+0.6))))
    key_loc(rig,f,(0,0,0.07*math.sin(ph)))
key_rot(rig,384,(0,0,0)); key_loc(rig,384,(0,0,0))

# cards bob + in-from-sides
for i,g in enumerate(cards):
    x0,y0,z0=g.location
    key_loc(g,1,(x0*1.7,y0,z0-0.3)); key_scale(g,1,(0.6,0.6,0.6))
    key_loc(g,60+i*10,(x0,y0,z0)); key_scale(g,60+i*10,(1,1,1))
    for f in (140,220,300,384):
        key_loc(g,f,(x0,y0,z0+0.12*math.sin(f/40+i*1.7)))
        key_rot(g,f,(0,math.radians(8*math.sin(f/50+i)),math.radians(4*math.cos(f/60+i))))

# rings pulse/rotate
for i,r in enumerate(rings):
    for f in range(1,385,24):
        s=1+0.035*math.sin((f/12)*math.pi+i)
        key_scale(r,f,(s,s,s))

# eq bars beat pulse (12-frame beat)
for i,b in enumerate(bars):
    for f in range(1,385,6):
        h=0.45+0.85*abs(math.sin(f/12*math.pi+i*0.9))**1.5
        b.scale=(1,1,h); b.location.z=-2.30+0.25*h
        b.keyframe_insert("scale",frame=f); b.keyframe_insert("location",frame=f)

# particles rise/drift
for o,z0 in parts:
    key_loc(o,1,(o.location.x,o.location.y,z0-0.35))
    key_loc(o,384,(o.location.x+random.uniform(-0.2,0.2),o.location.y,z0+0.55))

# progress fill grows: scale x from small, keep left edge fixed approx
for f,frac in [(1,0.04),(216,0.55),(384,0.92)]:
    w=1.15*frac
    prog.scale=(w/0.02,1,1); prog.location.x=-0.575+w/2
    prog.keyframe_insert("scale",frame=f); prog.keyframe_insert("location",frame=f)

# play pulse on beats near push-in
for f in range(1,385,12):
    s=1.10 if (f//12)%2==0 else 1.0
    key_scale(play,f,(s,s,s))

# text beats scale in/out (clean, below phone)
key_scale(t1,1,(0.001,0.001,0.001)); key_scale(t1,80,(0.001,0.001,0.001))
key_scale(t1,105,(1,1,1)); key_scale(t1,250,(1,1,1)); key_scale(t1,275,(0.001,0.001,0.001)); key_scale(t1,384,(0.001,0.001,0.001))
key_scale(t2,1,(0.001,0.001,0.001)); key_scale(t2,295,(0.001,0.001,0.001))
key_scale(t2,322,(1,1,1)); key_scale(t2,384,(1,1,1))

# smooth interpolation everywhere
for o in bpy.data.objects:
    if o.animation_data and o.animation_data.action:
        for fc in o.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation='BEZIER'; kp.handle_left_type='AUTO_CLAMPED'; kp.handle_right_type='AUTO_CLAMPED'

still=os.environ.get("STILL_FRAME")
outdir=os.environ.get("OUTPUT_DIR","/tmp/spotify_frames")
os.makedirs(outdir,exist_ok=True)
scene.render.image_settings.file_format='PNG'
if still:
    scene.frame_set(int(still))
    scene.render.filepath=os.path.join(outdir,f"still_{still}.png")
    bpy.ops.render.render(write_still=True)
else:
    scene.frame_start=int(os.environ.get("FRAME_START","1"))
    scene.frame_end=int(os.environ.get("FRAME_END","384"))
    scene.render.filepath=os.path.join(outdir,"frame_")
    bpy.ops.render.render(animation=True)
print("DONE")
