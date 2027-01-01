#!/usr/bin/env python3
"""Improved picture shoe ad v2: keep v1 house, add 3 windows.
1) Engaging intro (Problem hook -> reveal)
2) True dismantle exploded view (components separate, inside visible, not slice-cut)
3) Engaging outro CTA
All other v1 scenes/music/parallax/grade reused unchanged.
Structure captions: Intro -> Problem -> Use Case -> CTA
"""
import importlib.util, math, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

BASE = os.path.expanduser("~/workspace/video-system/projects/picture-shoe-ad/render.py")
spec = importlib.util.spec_from_file_location("v1", BASE)
v1 = importlib.util.module_from_spec(spec); spec.loader.exec_module(v1)
W,H,FPS,DUR = v1.W, v1.H, v1.FPS, v1.DUR
OUT = os.path.expanduser("~/workspace/your_files/picture-shoe-ad-v2-improved.mp4")
LAYERS_P = os.path.expanduser("~/workspace/proactivity/picture-ad-v3/media-generation-ultraboost-layers-0-7e415ee4-0fe5-4dc2-b0a0-ed7ffbe9849c.webp")

# ---- extract real components from exploded picture (remove warm beige bg) ----
def cutout(box):
    im = Image.open(LAYERS_P).convert("RGB").crop(box)
    a = np.asarray(im).astype(np.float32)
    # beige bg: warm, R>G>B with moderate saturation; white foam is near-neutral, black shoe is dark
    warm = (a[:,:,0]-a[:,:,2])  # beige ~50, white ~5, black ~0
    bright = a.mean(axis=2)
    alpha = np.ones(bright.shape, np.float32)
    bg = (warm > 34) & (bright > 95) & (bright < 238)
    alpha[bg] = 0
    # soft edge
    alpha_img = Image.fromarray((alpha*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6))
    out = im.convert("RGBA"); out.putalpha(alpha_img)
    # trim transparent borders
    bbox = alpha_img.getbbox()
    return out.crop(bbox) if bbox else out

# upper only (above its black sole), white Boost midsole (cavity visible), Continental outsole (tread visible)
upper   = cutout((30, 270, 1120, 660))
midsole = cutout((30, 1010, 1120, 1285))
outsole = cutout((30, 1470, 1120, 1720))
for name, im in [("upper",upper),("midsole",midsole),("outsole",outsole)]:
    print(name, im.size)

def scaled(im, w):
    return im.resize((w, int(im.height*w/im.width)), Image.LANCZOS)

def caption(fr, text, p=1.0):
    if p<=0: return fr
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); dr=ImageDraw.Draw(ov)
    f=v1.font(v1.F_MED,22); w=v1.text_w(dr,text,f,4)
    x=(W-w)/2; y=H-58
    dr.rounded_rectangle([x-16,y-8,x+w+16,y+34],18,fill=(5,6,8,int(150*p)))
    v1.draw_tracked(dr,(W/2,y),text,f,(220,224,228,int(255*p)),4)
    fr=fr.convert("RGBA"); fr.alpha_composite(ov); return fr.convert("RGB")

# ---- Window 1: engaging intro: Problem hook, unboxing-style reveal ----
def scene_hook2(t):
    # 0-1.1 problem: extreme macro, dark, question; 1.1-3.2 tear-open reveal to hero
    if t < 1.15:
        p=v1.seg(t,0,1.15)
        zoom=v1.lerp(2.3,1.95,v1.ease_inout(p))
        fr=v1.crop_frame(v1.macro,0.45,0.55,zoom)
        fr=ImageEnhance.Brightness(fr).enhance(v1.lerp(0.35,0.75,p))
        # heartbeat ring expanding
        ov=Image.new("RGBA",(W,H),(0,0,0,0)); dr=ImageDraw.Draw(ov)
        for k in range(2):
            rp=((t*0.9)+k*0.5)%1.0; r=60+rp*300
            dr.ellipse([W/2-r,560-r*0.62,W/2+r,560+r*0.62],outline=(245,246,247,int(120*(1-rp))),width=3)
        fr=fr.convert("RGBA"); fr.alpha_composite(ov); fr=fr.convert("RGB")
        fr=v1.headline(fr,["TIRED","LEGS?"],150,v1.seg(t,0.15,0.75),84,sub="EVERY RUN FEELS HEAVY")
        fr=caption(fr,"INTRO  ·  THE PROBLEM")
        return v1.finish(fr,t)
    p=v1.seg(t,1.15,3.2)
    # fast punch reveal then slow drift (speed ramp), shoe rises like unboxed
    zoom=v1.lerp(1.62,1.16,v1.ease_out_expo(v1.seg(t,1.15,2.0)))+0.04*v1.ease_inout(p)
    dy=v1.lerp(150,10,v1.ease_out_expo(v1.seg(t,1.15,2.1)))
    rot=v1.lerp(-6,0,v1.ease_out_expo(p))
    bright=v1.lerp(0.55,1.16,v1.ease_out_cubic(v1.seg(t,1.15,2.0)))
    fr=v1.picture_frame(v1.hero_bg,v1.hero_fit,v1.hero_mask,zoom,0,dy,rot,bright)
    # three-stripe wipe bars
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); dr=ImageDraw.Draw(ov)
    for i in range(3):
        bp=v1.ease_out_expo(v1.seg(t,1.55+i*0.14,2.15+i*0.14))
        x0=-220+bp*(W+440)
        dr.polygon([(x0,1030+i*44),(x0+150,1030+i*44),(x0+90,1062+i*44),(x0-60,1062+i*44)],fill=(245,246,247,235))
    fr=fr.convert("RGBA"); fr.alpha_composite(ov); fr=fr.convert("RGB")
    fr=v1.headline(fr,["EPIC","ENERGY"],110,v1.seg(t,1.95,2.65),78,sub="ULTRABOOST LIGHT")
    fr=caption(fr,"INTRO  ·  MEET ULTRABOOST LIGHT")
    return v1.finish(fr,t,sweep_p=v1.seg(t,1.3,2.6))

# ---- Window 2: true dismantle exploded view ----
def scene_dismantle(t):
    # assembled stack -> components separate staggered, inside mechanism visible -> hold drift
    fr=v1.hero_bg.copy()
    # assembled positions (centres), then exploded centres
    parts=[(upper,   620, 350, 15.7, 18.4, -4),
           (midsole, 640, 665, 16.1, 18.8,  2),
           (outsole, 640, 885, 16.5, 19.2,  5)]
    # guide dashed centre line appears as it opens
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); dr=ImageDraw.Draw(ov)
    gp=v1.seg(t,16.2,17.2)
    if gp>0:
        for y in range(300,int(300+620*gp),26):
            dr.line([W/2,y,W/2,y+13],fill=(230,233,236,110),width=2)
    fr=fr.convert("RGBA"); fr.alpha_composite(ov); fr=fr.convert("RGB")
    anchors=[]
    drift=6*math.sin(t*0.7)  # camera/frame never fully stops
    for im,w,cy_exp,a,b,rot_exp in parts:
        e=v1.ease_inout(v1.seg(t,a,b))
        # assembled centre ~640 for all (stacked), exploded = cy_exp
        cy=v1.lerp(640,cy_exp,e)+drift*(0.4+0.3*e)
        rot=v1.lerp(0,rot_exp,e)+1.2*math.sin(t*0.6+cy_exp)
        comp=scaled(im,int(w*(1+0.03*e)))
        # soft shadow under component
        sh=Image.new("RGBA",comp.size,(0,0,0,0))
        sh.putalpha(comp.getchannel("A").filter(ImageFilter.GaussianBlur(14)))
        sh=Image.composite(Image.new("RGBA",comp.size,(0,0,0,150)),Image.new("RGBA",comp.size,(0,0,0,0)),sh.getchannel("A"))
        if rot:
            comp_r=comp.rotate(rot,resample=Image.BICUBIC,expand=True)
            sh_r=sh.rotate(rot,resample=Image.BICUBIC,expand=True)
        else:
            comp_r,sh_r=comp,sh
        x=int((W-comp_r.width)/2); y=int(cy-comp_r.height/2)
        fr=fr.convert("RGBA")
        fr.alpha_composite(sh_r,(x,y+26))
        fr.alpha_composite(comp_r,(x,y))
        fr=fr.convert("RGB")
        anchors.append((int(W/2+comp_r.width*0.28),int(cy)))
    fr=v1.headline(fr,["INSIDE THE","MECHANISM"],76,v1.seg(t,15.3,16.1),48,sub="DISMANTLED  ·  EVERY PART VISIBLE")
    fr=v1.callout(fr,anchors[0],"PRIMEKNIT+ UPPER","breathable sock fit",v1.seg(t,18.2,18.9),side=1)
    fr=v1.callout(fr,anchors[1],"LIGHT BOOST CORE","30% lighter foam",v1.seg(t,18.9,19.6),side=1)
    fr=v1.callout(fr,anchors[2],"CONTINENTAL OUTSOLE","wet + dry grip tread",v1.seg(t,19.6,20.3),side=1)
    fr=caption(fr,"USE CASE  ·  EXPLODED VIEW")
    return v1.finish(fr,t,sweep_p=v1.seg(t,20.4,21.3))

# ---- Window 3: engaging outro ----
def scene_outro2(t):
    p=v1.seg(t,27.0,30.0)
    zoom=v1.lerp(1.30,1.14,v1.ease_inout(p))+0.015*math.sin(t*1.4)
    dy=v1.lerp(30,-70,v1.ease_out_expo(v1.seg(t,27,28.0)))
    fr=v1.picture_frame(v1.hero_bg,v1.hero_fit,v1.hero_mask,zoom,0,dy,1.5*math.sin(t*0.8))
    # expanding energy ring behind shoe
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); dr=ImageDraw.Draw(ov)
    for k in range(2):
        rp=((t-27)*0.45+k*0.5)%1.0; r=120+rp*330
        dr.ellipse([W/2-r,520-r*0.6,W/2+r,520+r*0.6],outline=(245,246,247,int(110*(1-rp))),width=3)
    fr=fr.convert("RGBA"); fr.alpha_composite(ov); fr=fr.convert("RGB")
    fr=v1.headline(fr,["READY TO","RUN?"],92,v1.seg(t,27.25,28.0),72,sub="ULTRABOOST LIGHT  ·  RUN WITH ENERGY")
    # CTA: bigger, pulsing, arrow, shadow
    bp=v1.seg(t,28.1,28.65)
    if bp>0:
        e=v1.ease_out_expo(bp); pulse=1+0.035*math.sin((t-28.65)*6)*v1.seg(t,28.65,29.2)
        s=(0.65+0.35*e)*pulse
        ov=Image.new("RGBA",(W,H),(0,0,0,0)); dr=ImageDraw.Draw(ov)
        bw,bh=330*s,84*s; cx,cy=W/2,1128
        dr.rounded_rectangle([cx-bw/2+5,cy-bh/2+9,cx+bw/2+5,cy+bh/2+9],42*s,fill=(0,0,0,160))
        dr.rounded_rectangle([cx-bw/2,cy-bh/2,cx+bw/2,cy+bh/2],42*s,fill=(245,246,247,255))
        v1.draw_tracked(dr,(cx-22*s,cy-21*s),"SHOP NOW",v1.font(v1.F_BOLD,int(36*s)),(10,11,13,255),tracking=3)
        ax=cx+118*s; dr.polygon([(ax,cy-13*s),(ax,cy+13*s),(ax+22*s,cy)],fill=(10,11,13,255))
        fr=fr.convert("RGBA"); fr.alpha_composite(ov); fr=fr.convert("RGB")
    fr=caption(fr,"CTA  ·  YOUR NEXT RUN STARTS HERE")
    return v1.finish(fr,t,sweep_p=v1.seg(t,27.5,28.8))

def with_caption(fn,text):
    def g(t): return caption(fn(t),text)
    return g

SCENES=[(0,3.2,scene_hook2),
        (3.2,7.2,with_caption(v1.scene_hero,"INTRO  ·  ULTRABOOST LIGHT")),
        (7.2,11.0,with_caption(v1.scene_knit,"USE CASE  ·  FEATHERLIGHT FIT")),
        (11.0,15.0,with_caption(v1.scene_boost,"USE CASE  ·  ENERGY RETURN")),
        (15.0,21.4,scene_dismantle),
        (21.4,24.2,with_caption(v1.scene_snap,"USE CASE  ·  SNAP BACK. TAKE OFF.")),
        (24.2,27.0,with_caption(v1.scene_macro2,"USE CASE  ·  SOFT LANDING")),
        (27.0,30.01,scene_outro2)]

def frame_at(t):
    for i,(a,b,fn) in enumerate(SCENES):
        if a<=t<b:
            fr=fn(t)
            if i+1<len(SCENES) and t>b-0.45:
                fr=Image.blend(fr,SCENES[i+1][2](t),v1.ease_inout(v1.seg(t,b-0.45,b)))
            return fr
    return SCENES[-1][2](t)

def main():
    wav=os.path.join(v1.PROJ,"audio.wav")  # reuse v1 music/SFX (already synced)
    os.makedirs(os.path.dirname(OUT),exist_ok=True)
    cmd=["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),
         "-i","-","-i",wav,"-c:v","libx264","-preset","medium","-crf","19",
         "-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",OUT]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    qa_times=[0.8,2.6,5.2,9.2,13.2,17.6,20.6,22.8,28.9]
    qa={}; total=int(FPS*DUR)
    for i in range(total):
        t=i/FPS; fr=frame_at(t)
        for qt in qa_times:
            if abs(t-qt)<0.5/FPS: qa[qt]=fr.copy()
        proc.stdin.write(np.asarray(fr,np.uint8).tobytes())
        if i%150==0: print(f"frame {i}/{total}",flush=True)
    proc.stdin.close(); proc.wait()
    thumbs=[qa[q].resize((270,480)) for q in qa_times if q in qa]
    sheet=Image.new("RGB",(270*3,480*3),(0,0,0))
    for i,th in enumerate(thumbs): sheet.paste(th,((i%3)*270,(i//3)*480))
    out_sheet=os.path.expanduser("~/workspace/video-system-copy-edit/projects/picture-shoe-ad/contact_v2_improved.png")
    sheet.save(out_sheet); print("done",OUT,out_sheet)

if __name__=="__main__":
    main()
