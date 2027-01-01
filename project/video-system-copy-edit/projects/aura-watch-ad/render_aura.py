import bpy, math, os, sys
from mathutils import Vector
D=os.path.dirname(os.path.abspath(__file__))
MODE=sys.argv[sys.argv.index("--")+1] if "--" in sys.argv else "still"
FRAME=int(sys.argv[sys.argv.index("--")+2]) if "--" in sys.argv and len(sys.argv)>sys.argv.index("--")+2 else 330
FPS=24; DUR=15; NF=FPS*DUR
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='BLENDER_EEVEE_NEXT' if hasattr(sc,'eevee') and bpy.app.version>=(4,2,0) else 'BLENDER_EEVEE'
sc.render.resolution_x=720; sc.render.resolution_y=1280; sc.render.resolution_percentage=100
sc.render.fps=FPS; sc.frame_start=1; sc.frame_end=NF
sc.view_settings.view_transform='Filmic'; sc.view_settings.look='Medium High Contrast'; sc.view_settings.exposure=0.15
try:
    sc.eevee.taa_render_samples=8; sc.eevee.use_bloom=True; sc.eevee.bloom_threshold=0.55
    sc.eevee.bloom_intensity=0.35; sc.eevee.bloom_radius=4
    sc.eevee.use_ssr=False
    sc.eevee.shadow_cube_size='512'; sc.eevee.shadow_cascade_size='512'
    sc.eevee.use_soft_shadows=True
except Exception as e: print("eevee",e)
world=bpy.data.worlds.new("W"); sc.world=world; world.use_nodes=True
world.node_tree.nodes["Background"].inputs[0].default_value=(0.004,0.008,0.02,1)
world.node_tree.nodes["Background"].inputs[1].default_value=0.55

def mat(name,color,metal=0,rough=0.4,emit=None,emit_str=0,alpha=1,tex=None,noise_rough=False):
    m=bpy.data.materials.new(name); m.use_nodes=True
    bs=m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value=(*color,1)
    bs.inputs["Metallic"].default_value=metal; bs.inputs["Roughness"].default_value=rough
    if alpha<1:
        bs.inputs["Alpha"].default_value=alpha; m.blend_method='BLEND'; m.shadow_method='NONE'
    if emit:
        try:
            bs.inputs["Emission Color"].default_value=(*emit,1); bs.inputs["Emission Strength"].default_value=emit_str
        except:
            bs.inputs["Emission"].default_value=(*emit,1); bs.inputs["Emission Strength"].default_value=emit_str
    if tex:
        t=m.node_tree.nodes.new("ShaderNodeTexImage"); t.image=bpy.data.images.load(os.path.join(D,tex))
        m.node_tree.links.new(t.outputs["Color"],bs.inputs["Base Color"])
        if emit is not None:
            try: m.node_tree.links.new(t.outputs["Color"],bs.inputs["Emission Color"])
            except: m.node_tree.links.new(t.outputs["Color"],bs.inputs["Emission"])
    if noise_rough:
        tc=m.node_tree.nodes.new("ShaderNodeTexCoord"); mp=m.node_tree.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value=(1,60,1)
        nz=m.node_tree.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=18; nz.inputs["Detail"].default_value=2
        ramp=m.node_tree.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position=0.35; ramp.color_ramp.elements[0].color=(0.18,0.18,0.18,1)
        ramp.color_ramp.elements[1].position=0.75; ramp.color_ramp.elements[1].color=(0.42,0.42,0.42,1)
        m.node_tree.links.new(tc.outputs["Object"],mp.inputs["Vector"]); m.node_tree.links.new(mp.outputs["Vector"],nz.inputs["Vector"])
        m.node_tree.links.new(nz.outputs["Fac"],ramp.inputs["Fac"]); m.node_tree.links.new(ramp.outputs["Color"],bs.inputs["Roughness"])
    return m

TITAN=mat("titanium",(0.42,0.46,0.52),1,0.3,noise_rough=True)
TITAN_D=mat("titanium_dark",(0.16,0.18,0.22),1,0.35,noise_rough=True)
BLACK=mat("black_gloss",(0.008,0.01,0.016),0.2,0.12)
STRAP=mat("strap",(0.006,0.012,0.03),0,0.58)
STRAP2=mat("strap_edge",(0.0,0.25,0.45),0,0.5)
GLASS=mat("glass",(0.7,0.9,1.0),0,0.05,alpha=0.02)
UI=mat("ui",(0,0,0),0,0.25,emit=(1,1,1),emit_str=0.85,tex="watch_ui.png")
BOARD=mat("board",(0.0,0.10,0.06),0.3,0.45)
CHIP=mat("chip",(0.02,0.02,0.03),0.6,0.3)
GOLD=mat("gold",(0.9,0.6,0.15),1,0.25)
COPPER=mat("copper",(0.75,0.35,0.12),1,0.3)
BATT=mat("battery",(0.1,0.1,0.1),0.4,0.4,tex="battery.png")
CYAN=mat("cyan_glow",(0,0.2,0.3),0,0.3,emit=(0,0.85,1),emit_str=5)
GREENLED=mat("led",(0,0.2,0.05),0,0.3,emit=(0.1,1,0.35),emit_str=7)
MAG=mat("mag_glow",(0.2,0,0.1),0,0.3,emit=(1,0.15,0.55),emit_str=3)
FLOOR=mat("floor",(0.008,0.012,0.025),0.85,0.16)
BACK=mat("backdrop",(0,0,0),0,0.9,emit=(1,1,1),emit_str=0.07,tex="backdrop.png")

def parent(o,p):
    if p: o.parent=p
def rbox(name,loc,dims,material,bevel=0.08,parent_obj=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc,rotation=rot); o=bpy.context.object; o.name=name
    o.dimensions=dims; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bevel>0:
        mod=o.modifiers.new("bev","BEVEL"); mod.width=min(bevel,min(dims)*0.48); mod.segments=6
        bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.ops.object.shade_smooth()
    if material: o.data.materials.append(material)
    parent(o,parent_obj); return o
def cyl(name,loc,radius,depth,material,parent_obj=None,rot=(0,0,0),verts=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=radius,depth=depth,location=loc,rotation=rot)
    o=bpy.context.object; o.name=name; bpy.ops.object.shade_smooth()
    if material: o.data.materials.append(material)
    parent(o,parent_obj); return o
def torus(name,loc,major,minor,material,parent_obj=None,rot=(0,0,0),scale=(1,1,1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major,minor_radius=minor,major_segments=72,minor_segments=16,location=loc,rotation=rot)
    o=bpy.context.object; o.name=name; o.scale=scale; bpy.ops.object.shade_smooth()
    if material: o.data.materials.append(material)
    parent(o,parent_obj); return o
def empty(name):
    e=bpy.data.objects.new(name,None); sc.collection.objects.link(e); return e


def rrect(name,loc,w,h,depth,radius,material,parent_obj=None):
    # rounded rectangle in XZ, extruded along Y, front face -Y with proper UVs
    pts=[]
    for cx,cz,a0 in [(w/2-radius,h/2-radius,0),(-w/2+radius,h/2-radius,90),(-w/2+radius,-h/2+radius,180),(w/2-radius,-h/2+radius,270)]:
        for i in range(9):
            a=math.radians(a0+i*11.25); pts.append((cx+radius*math.cos(a),cz+radius*math.sin(a)))
    n=len(pts); verts=[(x,-depth/2,z) for x,z in pts]+[(x,depth/2,z) for x,z in pts]
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    for i in range(n):
        j=(i+1)%n; faces.append((i,j,j+n,i+n))
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    uv=me.uv_layers.new(name="UV")
    for loop in me.loops:
        v=verts[loop.vertex_index]; uv.data[loop.index].uv=((v[0]/w)+0.5,(v[2]/h)+0.5)
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); o.location=loc
    mod=o.modifiers.new("bev","BEVEL"); mod.width=min(0.035,depth*0.4); mod.segments=3
    bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.ops.object.shade_smooth()
    # auto smooth-ish: keep flat front via split normals default in 4.0 shade_smooth ok
    if material: o.data.materials.append(material)
    parent(o,parent_obj); return o

root=empty("WatchRoot")
layers={k:empty("Layer_"+k) for k in ["glass","display","board","battery","sensor","case"]}
for e in layers.values(): e.parent=root
strap_e=empty("Strap"); strap_e.parent=root

# --- case (back shell + frame rim) ---
rrect("Case",(0,0.06,0),1.56,2.08,0.40,0.42,TITAN,layers["case"])
rrect("CaseInner",(0,-0.10,0),1.44,1.96,0.10,0.38,BLACK,layers["case"])
# crown + button (with case)
cyl("Crown",(0.88,0,0.52),0.17,0.20,TITAN_D,layers["case"],rot=(0,math.radians(90),0))
for i in range(3):
    torus(f"CrownRing{i}",(0.82+i*0.07,0,0.52),0.17,0.018,CYAN if i==1 else TITAN,layers["case"],rot=(0,math.radians(90),0))
rbox("SideButton",(0.82,0,-0.18),(0.10,0.20,0.52),TITAN_D,0.045,layers["case"])
# lugs
for sx in (-0.52,0.52):
    for sz in (-1.08,1.08):
        rbox("Lug",(sx,0.02,sz),(0.22,0.26,0.24),TITAN_D,0.07,layers["case"])
# --- display + glass ---
rrect("Display",(0,-0.20,0),1.38,1.88,0.07,0.36,UI,layers["display"])
rrect("Glass",(0,-0.27,0),1.42,1.92,0.045,0.38,GLASS,layers["glass"])
# --- board + chips ---
rrect("Board",(0,-0.02,0),1.42,1.76,0.06,0.32,BOARD,layers["board"])
rbox("MainChip",( -0.28,-0.09,0.32),(0.62,0.07,0.62),CHIP,0.03,layers["board"])
rbox("ChipGlow",(-0.28,-0.135,0.32),(0.34,0.015,0.34),CYAN,0.01,layers["board"])
for i,(x,z,w) in enumerate([(0.42,0.55,0.4),(0.45,0.05,0.34),(0.35,-0.45,0.5),(-0.42,-0.48,0.55),(-0.45,-0.05,0.3)]):
    rbox(f"Chip{i}",(x,-0.085,z),(w,0.06,w*0.75),CHIP,0.02,layers["board"])
for i in range(28):
    x=-0.62+(i%7)*0.2; z=-0.78+(i//7)*0.5
    cyl(f"Pin{i}",(x,-0.075,z),0.022,0.03,GOLD,layers["board"],rot=(math.radians(90),0,0),verts=12)
for i in range(6):
    torus(f"Coil{i}",(0.52,-0.09,-0.72+i*0.16),0.055,0.02,COPPER,layers["board"],rot=(math.radians(90),0,0))
# --- battery ---
rrect("Battery",(0,0.10,0),1.34,1.62,0.10,0.30,BATT,layers["battery"])
# --- sensor back ---
cyl("SensorDisc",(0,0.24,0),0.46,0.08,TITAN_D,layers["sensor"],rot=(math.radians(90),0,0))
cyl("SensorGlass",(0,0.30,0),0.42,0.05,BLACK,layers["sensor"],rot=(math.radians(90),0,0))
for i,(x,z) in enumerate([(0,0.22),(0,-0.22),(0.22,0),(-0.22,0),(0,0)]):
    cyl(f"LED{i}",(x,0.34,z),0.075 if i<4 else 0.11,0.04,GREENLED,layers["sensor"],rot=(math.radians(90),0,0))
# --- strap segments curving back ---
import random; random.seed(7)
def strap(sign):
    pts=[]
    for i in range(25):
        t=i/24; z=sign*(1.05+t*2.55); y=0.02+(t*t)*1.75; w=1.22-0.16*t
        pts.append((y,z,w))
    verts=[]; faces=[]
    for y,z,w in pts: verts += [(-w/2,y,z),(w/2,y,z)]
    for i in range(len(pts)-1): faces.append((2*i,2*i+1,2*i+3,2*i+2))
    me=bpy.data.meshes.new("strap"); me.from_pydata(verts,[],faces); me.update()
    o=bpy.data.objects.new(f"Strap{sign}",me); sc.collection.objects.link(o)
    sol=o.modifiers.new("sol","SOLIDIFY"); sol.thickness=0.09; sol.offset=0
    bev=o.modifiers.new("bev","BEVEL"); bev.width=0.03; bev.segments=3
    bpy.context.view_layer.objects.active=o
    bpy.ops.object.modifier_apply(modifier=sol.name); bpy.ops.object.modifier_apply(modifier=bev.name)
    bpy.ops.object.shade_smooth(); o.data.materials.append(STRAP); o.parent=strap_e
    if sign<0:
        for i in range(6):
            t=0.55+i*0.075; z=sign*(1.05+t*2.55); y=0.02+(t*t)*1.75-0.055
            cyl(f"Hole{i}",(0,y,z),0.055,0.03,BLACK,strap_e,rot=(math.radians(90)-sign*math.radians(20+t*30),0,0),verts=20)

strap(1); strap(-1)
# buckle on top strap end area
torus("BuckleHidden",(0,2.5,2.55),0.01,0.001,TITAN,strap_e,rot=(math.radians(35),0,0),scale=(1.45,1,0.75))

# --- studio ---
bpy.ops.mesh.primitive_plane_add(size=30,location=(0,0,-3.75)); fl=bpy.context.object; fl.name="Floor"; fl.data.materials.append(FLOOR)
bpy.ops.mesh.primitive_plane_add(size=26,location=(0,5.2,1.5),rotation=(math.radians(90),0,0)); bk=bpy.context.object; bk.name="Backdrop"; bk.data.materials.append(BACK)
ring_e=empty("Rings")
torus("Ring1",(0,1.6,0.2),2.55,0.018,CYAN,ring_e,rot=(math.radians(90),0,0))
torus("Ring2",(0,1.9,0.2),3.05,0.012,MAG,ring_e,rot=(math.radians(90),0,math.radians(18)))
# particles
for i in range(70):
    x=random.uniform(-3.4,3.4); y=random.uniform(-1,3); z=random.uniform(-3.2,3.6)
    if abs(x)<1.3 and abs(z)<1.5: x+=2.0
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=random.uniform(0.012,0.04),location=(x,y,z))
    o=bpy.context.object; o.data.materials.append(CYAN if i%4 else MAG); o.parent=ring_e

def light(name,loc,energy,color,size=4,rot=(0,0,0)):
    ld=bpy.data.lights.new(name,'AREA'); ld.energy=energy; ld.color=color; ld.shape='RECTANGLE'; ld.size=size; ld.size_y=size*0.5
    o=bpy.data.objects.new(name,ld); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; return o
def aim(o,target=(0,0,0)):
    d=Vector(target)-Vector(o.location); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
key=light("Key",(4.5,-5,4.5),650,(1,0.96,0.9),5); aim(key)
over=light("Overhead",(0,-1.5,7),380,(0.85,0.93,1),6); aim(over)
rim=light("CyanRim",(-5,2.5,2.5),650,(0,0.75,1),4); aim(rim)
rim2=light("MagRim",(5,3,-1.5),180,(1,0.2,0.6),3); aim(rim2)
front=light("FrontFill",(0,-7,0.5),110,(0.8,0.9,1),6); aim(front)
sweep=light("Sweep",(-4,-3,1),0,(0.6,0.95,1),1.2); aim(sweep)

cam_data=bpy.data.cameras.new("Cam"); cam_data.lens=52; cam_data.clip_end=60
cam=bpy.data.objects.new("Cam",cam_data); sc.collection.objects.link(cam); sc.camera=cam
target=empty("CamTarget")
con=cam.constraints.new('TRACK_TO'); con.target=target; con.track_axis='TRACK_NEGATIVE_Z'; con.up_axis='UP_Y'

def kf(o,frame,loc=None,rot=None):
    if loc is not None: o.location=loc; o.keyframe_insert("location",frame=frame)
    if rot is not None: o.rotation_euler=rot; o.keyframe_insert("rotation_euler",frame=frame)
# root motion: slight float + rotate
for f,rz,ry,z in [(1,-0.35,0.15,0.15),(72,-0.12,-0.28,0.0),(144,0.18,0.30,0.05),(200,0.30,0.45,0.1),(240,0.22,0.35,0.05),(288,0.0,0.0,0.0),(360,0.0,0.0,0.0)]:
    kf(root,f,loc=(0,0,z),rot=(0,ry,rz))
# layer explode along -Y (toward camera) + slight Z spread
offsets={"glass":-2.15,"display":-1.55,"board":-0.95,"battery":-0.38,"sensor":0.55,"case":0.95}
for name,e in layers.items():
    off=offsets[name]
    kf(e,1,loc=(0,0,0)); kf(e,144,loc=(0,0,0))
    kf(e,205,loc=(0,off,off*0.06)); kf(e,240,loc=(0,off,off*0.06))
    kf(e,272,loc=(0,0,0)); kf(e,360,loc=(0,0,0))
kf(strap_e,1,loc=(0,0,0)); kf(strap_e,144,loc=(0,0,0)); kf(strap_e,205,loc=(0,0.95,0)); kf(strap_e,240,loc=(0,0.95,0)); kf(strap_e,272,loc=(0,0,0)); kf(strap_e,360,loc=(0,0,0))
# rings slow rotate
kf(ring_e,1,rot=(0,0,0)); kf(ring_e,360,rot=(0,0,math.radians(28)))
# sweep light across 0-3s
for f,x,en in [(1,-4,0),(18,-2.5,1400),(55,2.5,1400),(72,4,0),(360,4,0)]:
    sweep.location=(x,-3,1); aim(sweep); sweep.keyframe_insert("location",frame=f); sweep.rotation_euler=sweep.rotation_euler; sweep.keyframe_insert("rotation_euler",frame=f)
    sweep.data.energy=en; sweep.data.keyframe_insert("energy",frame=f)
# camera path
cam_keys=[(1,(2.6,-6.2,1.6)),(72,(1.4,-7.6,0.7)),(144,(-3.4,-7.2,1.2)),(205,(-4.6,-8.6,1.8)),(240,(-3.8,-8.2,1.4)),(288,(0,-8.8,0.35)),(360,(0,-8.4,0.35))]
for f,loc in cam_keys: kf(cam,f,loc=loc)
for f,loc in [(1,(0.3,0,0.4)),(144,(0,0,0)),(240,(0,-0.4,0)),(360,(0,0,0.1))]: kf(target,f,loc=loc)
# ease: set bezier default fine
if MODE=="still":
    sc.frame_set(FRAME); sc.render.filepath=os.path.join(D,f"still_{FRAME}.png")
    bpy.ops.render.render(write_still=True)
else:
    sc.render.resolution_percentage=62
    sc.render.image_settings.file_format='PNG'
    sc.render.filepath=os.path.join(D,"frames","f_")
    os.makedirs(os.path.join(D,"frames"),exist_ok=True)
    bpy.ops.render.render(animation=True)
print("DONE",MODE)
