import bpy, math, random, os
from mathutils import Vector

random.seed(6)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.frame_start, scene.frame_end = 1, 720
scene.render.fps = 24
scene.render.resolution_x, scene.render.resolution_y = 720, 1280
scene.render.resolution_percentage = int(os.environ.get('RES','100'))
if os.environ.get('ENGINE')=='cycles':
    scene.render.engine='CYCLES'; cy=scene.cycles
    cy.samples=int(os.environ.get('SAMPLES','24')); cy.use_denoising=True
    cy.denoiser='OPENIMAGEDENOISE'; cy.use_adaptive_sampling=True; cy.adaptive_threshold=0.06
    cy.max_bounces=4; cy.diffuse_bounces=2; cy.glossy_bounces=3; cy.transmission_bounces=2
    cy.volume_bounces=0; cy.transparent_max_bounces=4
    cy.volume_step_rate=4.0; cy.volume_max_steps=24
    scene.render.use_motion_blur=True; scene.render.motion_blur_shutter=0.35
else:
    scene.render.engine = 'BLENDER_EEVEE_NEXT' if hasattr(scene,'eevee') and bpy.app.version>=(4,2,0) else 'BLENDER_EEVEE'
ee = scene.eevee
ee.taa_render_samples = int(os.environ.get('TAA','8'))
ee.use_bloom = True; ee.bloom_threshold = 0.75; ee.bloom_intensity = 0.35; ee.bloom_radius = 5
ee.use_gtao = False; ee.gtao_distance = 0.6; ee.gtao_factor = 1.2
ee.use_ssr = False; ee.use_ssr_refraction = False
ee.use_volumetric_lights = True; ee.volumetric_tile_size = '8'
ee.shadow_cube_size = '512'; ee.shadow_cascade_size = '512'
scene.view_settings.view_transform = 'AgX'
try: scene.view_settings.look = 'Medium High Contrast'
except Exception: pass
scene.view_settings.exposure = -0.35
world = bpy.data.worlds.new('W'); scene.world = world
world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0.004,0.005,0.008,1)
world.node_tree.nodes['Background'].inputs[1].default_value = 0.12

# ---------- materials (PBR + noise roughness/bump) ----------
def mat(name, color, rough=0.55, metal=0.0, noise_scale=0, bump=0.0, alpha=1.0, emit=None, emit_s=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    bsdf = m.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (*color,1)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    bsdf.inputs['Alpha'].default_value = alpha
    if alpha < 1: m.blend_method = 'BLEND'
    if emit:
        try:
            bsdf.inputs['Emission Color'].default_value = (*emit,1)
            bsdf.inputs['Emission Strength'].default_value = emit_s
        except Exception: pass
    if noise_scale:
        nt = m.node_tree
        tex = nt.nodes.new('ShaderNodeTexCoord')
        noi = nt.nodes.new('ShaderNodeTexNoise'); noi.inputs['Scale'].default_value = noise_scale
        noi.inputs['Detail'].default_value = 6; noi.inputs['Roughness'].default_value = 0.8
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position = 0.25; ramp.color_ramp.elements[0].color = (rough-0.22,)*3+(1,)
        ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = (rough+0.25,)*3+(1,)
        bmp = nt.nodes.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = bump; bmp.inputs['Distance'].default_value = 0.012
        nt.links.new(tex.outputs['Object'], noi.inputs['Vector'])
        nt.links.new(noi.outputs['Fac'], ramp.inputs['Fac'])
        nt.links.new(ramp.outputs['Color'], bsdf.inputs['Roughness'])
        nt.links.new(noi.outputs['Fac'], bmp.inputs['Height'])
        nt.links.new(bmp.outputs['Normal'], bsdf.inputs['Normal'])
    return m

M_WHITE = mat('black primeknit',(0.018,0.02,0.028),0.92,noise_scale=140,bump=0.9)
M_BLACK = mat('black leather',(0.015,0.015,0.018),0.42,noise_scale=60,bump=0.5)
M_FABRIC= mat('black fabric',(0.02,0.02,0.025),0.9,noise_scale=120,bump=0.8)
M_FOAM  = mat('foam midsole',(0.88,0.88,0.86),0.65,noise_scale=35,bump=0.35)
M_RUBBER= mat('black rubber',(0.01,0.01,0.012),0.85,noise_scale=45,bump=0.6)
M_ICY   = mat('icy translucent',(0.55,0.75,0.85),0.18,alpha=0.55,emit=(0.35,0.65,0.9),emit_s=0.55)
M_LACE  = mat('laces',(0.85,0.85,0.83),0.85,noise_scale=90,bump=0.7)
M_METAL = mat('lace lock metal',(0.55,0.57,0.6),0.25,metal=0.9)
M_FLOOR = mat('gloss floor',(0.006,0.007,0.010),0.45,metal=0.05)
M_BACK  = mat('cyclorama',(0.012,0.014,0.02),0.92)
M_DARK  = mat('collar dark',(0.004,0.004,0.005),0.95)
M_RED   = mat('accent white stripes',(0.95,0.95,0.95),0.45,emit=(0.9,0.9,0.9),emit_s=0.25)

def link(obj, parent=None):
    bpy.context.collection.objects.link(obj)
    if parent: obj.parent = parent
    return obj
def empty(name, loc=(0,0,0), parent=None):
    o = bpy.data.objects.new(name, None); o.location = loc; return link(o,parent)

ROOT = empty('ShoeRoot',(0,0,0.55))
G_UP = empty('UpperGroup',parent=ROOT); G_MID = empty('MidsoleGroup',parent=ROOT); G_OUT = empty('OutsoleGroup',parent=ROOT)

# ---------- lofted shoe geometry (true 3D, not pictures) ----------
def loft(name, sections, material, parent, ring=28, cap=True):
    """sections: list of (x, half_width, base_z, height)"""
    verts=[]; faces=[]
    for (x,w,base,h) in sections:
        for i in range(ring):
            t = 2*math.pi*i/ring
            y = w*math.cos(t)
            s = (math.sin(t)+1)/2
            z = base + h*(s**0.72)
            verts.append((x,y,z))
    n=len(sections)
    for j in range(n-1):
        for i in range(ring):
            a=j*ring+i; b=j*ring+(i+1)%ring; c=(j+1)*ring+(i+1)%ring; d=(j+1)*ring+i
            faces.append((a,b,c,d))
    if cap:
        for j,flip in ((0,True),(n-1,False)):
            cx=sections[j][0]; cz=sections[j][2]+sections[j][3]*0.45
            ci=len(verts); verts.append((cx,0,cz))
            for i in range(ring):
                a=j*ring+i; b=j*ring+(i+1)%ring
                faces.append((ci,b,a) if flip else (ci,a,b))
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    o=bpy.data.objects.new(name,me); link(o,parent); o.data.materials.append(material)
    for p in me.polygons: p.use_smooth=True
    return o

# toe +X ... heel -X ; high-top ankle at heel end
upper_secs=[(1.58,0.10,0.16,0.09),(1.45,0.35,0.13,0.22),(1.15,0.48,0.12,0.34),(0.75,0.53,0.12,0.44),(0.35,0.51,0.12,0.54),(-0.05,0.49,0.12,0.66),(-0.45,0.48,0.12,0.78),(-0.80,0.47,0.12,0.84),(-1.12,0.46,0.12,0.86),(-1.40,0.41,0.12,0.80),(-1.54,0.25,0.14,0.62)]
loft('Upper white leather',upper_secs,M_WHITE,G_UP)
# black toe cap + heel counter overlays (slightly proud)
loft('Toe cap black',[(x,w*1.025,b-0.005,h*1.02) for x,w,b,h in upper_secs[:4]],M_BLACK,G_UP)
loft('Heel counter black',[(x,w*1.025,b-0.005,h*1.015) for x,w,b,h in upper_secs[7:]],M_BLACK,G_UP)
# black side panel swoosh-less Jordan panel band
#loft('Side panel',[(x,w*1.012,b+h*0.30,h*0.34) for x,w,b,h in upper_secs[3:8]],M_BLACK,G_UP)

mid_secs=[(1.58,0.16,-0.06,0.20),(1.45,0.40,-0.10,0.24),(1.15,0.53,-0.12,0.26),(0.7,0.58,-0.13,0.27),
          (0.2,0.56,-0.14,0.29),(-0.3,0.55,-0.15,0.32),(-0.8,0.54,-0.16,0.36),(-1.2,0.52,-0.16,0.38),
          (-1.45,0.44,-0.14,0.36),(-1.58,0.26,-0.08,0.28)]
loft('Foam midsole',mid_secs,M_FOAM,G_MID)
# black midsole sculpt wedge at heel
loft('Midsole black wedge',[(x,w*1.02,b,h*0.55) for x,w,b,h in mid_secs[6:]],M_BLACK,G_MID)
out_secs=[(x,w*0.99,b-0.13,0.15) for x,w,b,h in mid_secs]
loft('Rubber outsole',out_secs,M_RUBBER,G_OUT)
# icy forefoot outsole insert
loft('Icy outsole insert',[(x,w*1.005,b-0.135,0.10) for x,w,b,h in mid_secs[:4]],M_ICY,G_OUT)

def rounded_box(name,loc,scale,material,parent,rot=(0,0,0),bevel=0.03):
    bpy.ops.mesh.primitive_cube_add(location=loc,rotation=rot)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    mod=o.modifiers.new('bev','BEVEL'); mod.width=bevel; mod.segments=4
    bpy.ops.object.modifier_apply(modifier=mod.name)
    for p in o.data.polygons: p.use_smooth=True
    o.data.materials.append(material)
    bpy.context.collection.objects.unlink(o); link(o,parent); o.location=loc; o.rotation_euler=rot
    return o
def cyl_between(name,p1,p2,r,material,parent):
    p1,p2=Vector(p1),Vector(p2); d=p2-p1
    bpy.ops.mesh.primitive_cylinder_add(vertices=14,radius=r,depth=d.length,location=(p1+p2)/2)
    o=bpy.context.object; o.name=name
    o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector((0,0,1)).rotation_difference(d.normalized())
    for p in o.data.polygons: p.use_smooth=True
    o.data.materials.append(material)
    bpy.context.collection.objects.unlink(o); link(o,parent)
    o.location=(p1+p2)/2; o.rotation_mode='QUATERNION'
    o.rotation_quaternion=Vector((0,0,1)).rotation_difference(d.normalized())
    return o
def torus(name,loc,major,minor,material,parent,rot=(0,0,0),scale=(1,1,1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major,minor_radius=minor,major_segments=40,minor_segments=12,location=loc,rotation=rot)
    o=bpy.context.object; o.name=name; o.scale=scale
    for p in o.data.polygons: p.use_smooth=True
    o.data.materials.append(material)
    bpy.context.collection.objects.unlink(o); link(o,parent); o.location=loc; o.rotation_euler=rot; o.scale=scale
    return o

# visible Air windows both sides of heel midsole
for s in (1,-1):
    rounded_box(f'Air window {s}',(-1.02,s*0.50,0.02),(0.62,0.10,0.20),M_ICY,G_MID,bevel=0.07)
    rounded_box(f'Air frame {s}',(-1.02,s*0.485,0.02),(0.70,0.06,0.27),M_BLACK,G_MID,bevel=0.09)
# tongue (angled, black fabric) + collar opening + padding
rounded_box('Tongue',(-0.28,0,0.68),(0.95,0.52,0.16),M_FABRIC,G_UP,rot=(0,math.radians(38),0),bevel=0.07)
torus('Collar padding',(-0.92,0,0.90),0.27,0.07,M_BLACK,G_UP,scale=(1.35,1.0,0.75))
bpy.ops.mesh.primitive_circle_add(vertices=32,radius=0.34,fill_type='NGON',location=(-0.92,0,0.94))
o=bpy.context.object; o.name='Ankle opening'; o.scale=(1.35,1,1); o.data.materials.append(M_DARK)
bpy.context.collection.objects.unlink(o); link(o,G_UP); o.location=(-0.92,0,0.94); o.scale=(1.35,1,1)
# heel pull tab
torus('Pull tab',(-1.52,0,0.88),0.17,0.045,M_BLACK,G_UP,rot=(0,math.radians(18),0))
# laces crossing tongue slope + iconic lace locks
lace_pts=[]
for i in range(6):
    f=i/5; x=0.42-0.85*f; z=0.56+0.34*f; w=0.34-0.05*f
    lace_pts.append((x,w,z))
for i,(x,w,z) in enumerate(lace_pts):
    cyl_between(f'Lace bar {i}',(x,-w,z),(x,w,z),0.035,M_LACE,G_UP)
    if i<5:
        x2,w2,z2=lace_pts[i+1]
        cyl_between(f'Lace cross a{i}',(x,-w,z),(x2,w2,z2),0.026,M_LACE,G_UP)
        cyl_between(f'Lace cross b{i}',(x,w,z),(x2,-w2,z2),0.026,M_LACE,G_UP)
# lace locks: toggles on top lace
for s in (1,-1):
    cyl_between(f'Lace lock {s}',(-0.50,s*0.16,0.96),(-0.50,s*0.30,0.96),0.055,M_METAL,G_UP)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05,location=(-0.50,s*0.33,0.96))
    o=bpy.context.object; o.name=f'Lace lock ball {s}'; o.data.materials.append(M_BLACK)
    bpy.context.collection.objects.unlink(o); link(o,G_UP); o.location=(-0.50,s*0.33,0.96)
# red accent pinstripe along midsole side + stitch tubes
for s in (1,-1):
    pts=[(1.35,s*0.47,0.10),(0.8,s*0.565,0.10),(0.1,s*0.55,0.11),(-0.6,s*0.545,0.12),(-1.25,s*0.50,0.13)]
    for i in range(len(pts)-1):
        cyl_between(f'Accent stripe {s} {i}',pts[i],pts[i+1],0.016,M_RED,G_MID)

for sgn in (1,-1):
    for i in range(3):
        cyl_between(f'Three stripes {sgn} {i}',(-0.15-i*0.22,sgn*0.50,0.18),(0.05-i*0.22,sgn*0.47,0.62),0.045,M_RED,G_UP)
# ---------- cyclorama backdrop + glossy floor ----------
verts=[]; faces=[]; NX,NY=24,28
for j in range(NY):
    y=-5.5+11*j/(NY-1)
    # floor at z=0 for y>-1.8, curving up to wall behind (y negative)
    t=max(0.0,(-1.8-y)/3.7); z=4.2*(t**2.2)
    for i in range(NX):
        x=-6+12*i/(NX-1); verts.append((x,y,z-0.02))
for j in range(NY-1):
    for i in range(NX-1):
        a=j*NX+i; faces.append((a,a+1,a+NX+1,a+NX))
me=bpy.data.meshes.new('cyclorama'); me.from_pydata(verts,[],faces); me.update()
o=bpy.data.objects.new('Cyclorama',me); link(o); o.data.materials.append(M_BACK)
for p in me.polygons: p.use_smooth=True
bpy.ops.mesh.primitive_plane_add(size=14,location=(0,0.6,0.0))
o=bpy.context.object; o.name='Gloss floor'; o.data.materials.append(M_FLOOR)

# volumetric haze box + dust particles
bpy.ops.mesh.primitive_cube_add(location=(0,0,1.4))
o=bpy.context.object; o.name='Haze'; o.dimensions=(9,7,3.4)
hm=bpy.data.materials.new('haze'); hm.use_nodes=True
nt=hm.node_tree; nt.nodes.clear()
out=nt.nodes.new('ShaderNodeOutputMaterial'); vol=nt.nodes.new('ShaderNodeVolumePrincipled')
vol.inputs['Density'].default_value=0.004; vol.inputs['Color'].default_value=(0.75,0.82,0.95,1)
vol.inputs['Anisotropy'].default_value=0.55
nt.links.new(vol.outputs[0],out.inputs['Volume']); o.data.materials.append(hm)
if os.environ.get('HAZE')=='0': o.hide_render=True
DUST=empty('Dust',(0,0,0))
dm=mat('dust',(1,1,1),0.4,emit=(1,0.98,0.92),emit_s=0.7)
for i in range(120):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=random.uniform(0.003,0.010),
        location=(random.uniform(-2.6,2.6),random.uniform(-1.6,1.8),random.uniform(0.1,2.6)))
    o=bpy.context.object; o.name=f'dust{i}'; o.data.materials.append(dm)
    loc=o.location.copy(); bpy.context.collection.objects.unlink(o); link(o,DUST); o.location=loc

# ---------- chiaroscuro studio lighting ----------
def light(name,typ,loc,energy,color=(1,1,1),size=2.0,rot=None,angle=None):
    ld=bpy.data.lights.new(name,typ); ld.energy=energy; ld.color=color
    if typ=='AREA': ld.shape='RECTANGLE'; ld.size=size; ld.size_y=size*0.45
    if typ=='SPOT': ld.spot_size=angle or 0.6; ld.spot_blend=0.55; ld.shadow_soft_size=0.25
    o=bpy.data.objects.new(name,ld); o.location=loc; link(o)
    if rot: o.rotation_euler=rot
    return o
def aim(obj,target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
KEY=light('Key softbox','AREA',(-2.8,3.2,3.4),140,(1,0.97,0.92),size=3.2); aim(KEY,(0,0,0.7))
RIM=light('Rim strip','AREA',(0.6,-3.4,3.6),520,(0.92,0.96,1.0),size=4.5); aim(RIM,(0,0,0.9))
FILL=light('Fill low','AREA',(3.4,2.6,1.2),22,(0.85,0.9,1.0),size=2.5); aim(FILL,(0,0,0.6))
SPOT=light('Top spot','SPOT',(0.4,0.8,5.2),120,(1,0.98,0.94),angle=0.62); aim(SPOT,(0,0,0.4))
AIRLIGHT=light('Air glow','POINT',(-1.1,1.1,0.75),6,(0.45,0.75,1.0))

# ---------- camera 85mm, DOF, orbit/push/macro ----------
cam_data=bpy.data.cameras.new('Cam'); cam_data.lens=85; cam_data.clip_end=60
cam_data.dof.use_dof=True; cam_data.dof.aperture_fstop=2.8
CAM=bpy.data.objects.new('Camera',cam_data); link(CAM); scene.camera=CAM
TARGET=empty('CamTarget',(0,0,1.0))
cam_data.dof.focus_object=TARGET
con=CAM.constraints.new('TRACK_TO'); con.target=TARGET; con.track_axis='TRACK_NEGATIVE_Z'; con.up_axis='UP_Y'

def key(obj,frame,loc=None,rot_z=None,scale=None):
    if loc is not None: obj.location=loc; obj.keyframe_insert('location',frame=frame)
    if rot_z is not None: obj.rotation_euler=(0,0,rot_z); obj.keyframe_insert('rotation_euler',frame=frame)
    if scale is not None: obj.scale=scale; obj.keyframe_insert('scale',frame=frame)

# shoe float / turntable-ish rotation (product moves, camera orbits too)
key(ROOT,1,loc=(0,0,0.50),rot_z=math.radians(-14))
key(ROOT,72,loc=(0,0,0.62),rot_z=math.radians(-6))
key(ROOT,192,loc=(0,0,0.58),rot_z=math.radians(10))
key(ROOT,312,loc=(0,0,0.60),rot_z=math.radians(4))
key(ROOT,360,loc=(0,0,0.50),rot_z=math.radians(-8))   # cushioning dip
key(ROOT,396,loc=(0,0,0.66),rot_z=math.radians(-8))   # rebound
key(ROOT,432,loc=(0,0,0.60),rot_z=math.radians(0))
key(ROOT,576,loc=(0,0,0.62),rot_z=math.radians(14))
key(ROOT,660,loc=(0,0,0.60),rot_z=math.radians(2))
key(ROOT,720,loc=(0,0,0.62),rot_z=math.radians(-4))
# exploded elements 18-24s
for idx,(g,off) in enumerate(((G_UP,0.62),(G_MID,0.0),(G_OUT,-0.48))):
    st=432+idx*3  # stagger 3 frames
    key(g,st,loc=(0,0,0)); key(g,540+idx*3,loc=(0,0,off)); key(g,588,loc=(0,0,off)); key(g,612,loc=(0,0,0))  # slow open, fast close
# camera path: wide silhouette -> orbit hero -> lace macro -> air macro -> exploded wide -> hero
cam_keys=[(1,(0.8,16.5,3.4),(0,0,1.05)),(72,(3.4,13.8,3.8),(0,0,1.05)),
          (132,(7.4,10.6,4.0),(0,0,1.0)),(192,(4.6,11.4,3.5),(0.1,0,1.0)),
          (240,(2.0,6.0,4.4),(-0.25,0,1.55)),(312,(-0.9,6.4,4.2),(-0.35,0,1.45)),
          (360,(-3.4,7.6,2.4),(-0.95,0,0.62)),(432,(-4.6,9.4,3.0),(-0.6,0,0.8)),
          (492,(6.2,12.6,3.9),(0,0,1.05)),(576,(7.2,11.6,3.8),(0,0,1.05)),
          (648,(3.0,12.4,3.6),(0,0,1.02)),(720,(1.5,13.4,3.5),(0,0,1.02))]
for f,cl,tl in cam_keys:
    key(CAM,f,loc=cl); key(TARGET,f,loc=tl)
# dust slow swirl
key(DUST,1,rot_z=0); key(DUST,720,rot_z=math.radians(28))
# light animation: rim sweep reveal, air glow pulse
for f,e in ((1,60),(48,700),(96,520),(720,520)):
    RIM.data.energy=e; RIM.data.keyframe_insert('energy',frame=f)
for f,e in ((1,70),(72,150),(720,140)):
    KEY.data.energy=e; KEY.data.keyframe_insert('energy',frame=f)
for f,e in ((312,4),(360,26),(396,10),(432,6)):
    AIRLIGHT.data.energy=e; AIRLIGHT.data.keyframe_insert('energy',frame=f)

# asymmetrical easing: snappy in, long settle (bezier handles pulled)
for ob in bpy.data.objects:
    if ob.animation_data and ob.animation_data.action:
        for fc in ob.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation='BEZIER'
                kp.handle_left_type='AUTO_CLAMPED'; kp.handle_right_type='AUTO_CLAMPED'
    if ob.data and hasattr(ob.data,'animation_data') and ob.data.animation_data and ob.data.animation_data.action:
        for fc in ob.data.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation='BEZIER'

outdir=os.environ.get('RENDER_DIR','/tmp/jordan_v2_frames')
os.makedirs(outdir,exist_ok=True)
scene.render.filepath=os.path.join(outdir,'f_')
scene.render.image_settings.file_format='PNG'
mode=os.environ.get('MODE','stills')
if mode=='stills':
    for f in [int(x) for x in os.environ.get('FRAMES','36,150,270,380,520,690').split(',')]:
        scene.frame_set(f)
        scene.render.filepath=os.path.join(outdir,f'still_{f:04d}.png')
        bpy.ops.render.render(write_still=True)
        print('STILL DONE',f)
else:
    scene.frame_start=int(os.environ.get('START','1')); scene.frame_end=int(os.environ.get('END','720'))
    scene.frame_step=int(os.environ.get('STEP','2'))
    bpy.ops.render.render(animation=True)
    print('ANIM DONE')
