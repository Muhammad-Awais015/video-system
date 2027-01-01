#!/usr/bin/env python3
"""Ultraboost picture ad v4 improved: keep v3 warm-beige house
(hero/Primeknit/Light Boost/layers/Continental/SHOP NOW, v3 music),
add 3 windows: engaging problem->reveal intro, true dismantle exploded
view (inside mechanism, staggered, not slice-cut), engaging outro.
Gemini fixes: constant drift (no frozen holds), staggered layers,
typography hierarchy, varied light. Structure Intro->Problem->UseCase->CTA.
"""
import math, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

W,H,FPS,DUR=720,1280,30,30.0
SRC=os.path.expanduser("~/workspace/proactivity/picture-ad-v3")
PROJ=os.path.expanduser("~/workspace/video-system-copy-edit/projects/ultraboost-picture-ad")
OUT=os.path.expanduser("~/workspace/your_files/ultraboost-picture-ad-v4-improved.mp4")
HERO_P=os.path.join(SRC,"media-generation-ultraboost-hero-0-925fd2d2-1210-4dc9-ad61-52400de57950.webp")
KNIT_P=os.path.join(SRC,"media-generation-ultraboost-knit-macro-0-23fc8ba9-c7fa-4a75-afdc-3bf1c653f6a1.webp")
SOLE_P=os.path.join(SRC,"media-generation-ultraboost-sole-macro-0-fdc57cfa-4709-422e-ad4c-1b6303e34ff3.webp")
LAYERS_P=os.path.join(SRC,"media-generation-ultraboost-layers-0-7e415ee4-0fe5-4dc2-b0a0-ed7ffbe9849c.webp")
F_BLACK="/usr/share/fonts/truetype/noto/NotoSansDisplay-Black.ttf"
F_BOLD="/usr/share/fonts/truetype/noto/NotoSansDisplay-CondensedBold.ttf"
F_MED="/usr/share/fonts/truetype/noto/NotoSansDisplay-Medium.ttf"
INK=(22,20,18); PAPER=(245,242,238)
def font(p,s): return ImageFont.truetype(p,s)
def clamp01(x): return max(0.0,min(1.0,x))
def lerp(a,b,t): return a+(b-a)*t
def seg(t,a,b): return clamp01((t-a)/(b-a))
def eo(t): return 1-2**(-10*clamp01(t))
def eio(t):
    t=clamp01(t); return 4*t**3 if t<.5 else 1-((-2*t+2)**3)/2
def eoc(t): return 1-(1-clamp01(t))**3

def load(p):
    im=Image.open(p).convert("RGB")
    im=ImageEnhance.Contrast(im).enhance(1.03); im=ImageEnhance.Color(im).enhance(0.94)
    return im
hero,knit,sole,layers=load(HERO_P),load(KNIT_P),load(SOLE_P),load(LAYERS_P)

def cover(im,zoom=1.0,cx=0.5,cy=0.5,bright=1.0):
    # crop window of aspect W:H from im, zoom>1 tighter
    iw,ih=im.size; ar=W/H
    cw=min(iw,ih*ar)/zoom; ch=cw/ar
    x=clamp01(cx)*(iw-cw); y=clamp01(cy)*(ih-ch)
    fr=im.crop((int(x),int(y),int(x+cw),int(y+ch))).resize((W,H),Image.LANCZOS)
    if bright!=1.0: fr=ImageEnhance.Brightness(fr).enhance(bright)
    return fr

def tracked(dr,center,text,f,fill,tracking=2):
    widths=[dr.textlength(c,font=f) for c in text]
    total=sum(widths)+tracking*(len(text)-1)
    x=center[0]-total/2
    for c,w in zip(text,widths):
        dr.text((x,center[1]),c,font=f,fill=fill); x+=w+tracking
    return total

def headline(fr,lines,y,p,size=64,sub=None,color=INK,align_center=True):
    if p<=0: return fr
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); dr=ImageDraw.Draw(ov)
    e=eo(p); dy=int((1-e)*46); a=int(255*e)
    f=font(F_BLACK,size)
    for i,ln in enumerate(lines):
        tracked(dr,(W/2,y+dy+i*(size+8)),ln,f,color+(a,),tracking=1)
    if sub:
        tracked(dr,(W/2,y+dy+len(lines)*(size+8)+6),sub,font(F_MED,24),color+(int(a*0.85),),tracking=4)
    fr=fr.convert("RGBA"); fr.alpha_composite(ov); return fr.convert("RGB")

def caption(fr,text):
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); dr=ImageDraw.Draw(ov)
    f=font(F_MED,21); w=sum(dr.textlength(c,font=f) for c in text)+4*(len(text)-1)
    x=(W-w)/2; y=H-56
    dr.rounded_rectangle([x-16,y-8,x+w+16,y+32],18,fill=(20,18,16,145))
    tracked(dr,(W/2,y),text,f,(238,234,228,255),tracking=4)
    fr=fr.convert("RGBA"); fr.alpha_composite(ov); return fr.convert("RGB")

def sweep(fr,p,alpha=64):
    if p<=0 or p>=1: return fr
    ov=Image.new("L",(W,H),0); dr=ImageDraw.Draw(ov)
    cx=lerp(-260,W+260,p)
    dr.polygon([(cx-150,H),(cx+40,0),(cx+190,0),(cx,H)],fill=alpha)
    ov=ov.filter(ImageFilter.GaussianBlur(46))
    return Image.composite(Image.new("RGB",(W,H),(255,252,246)),fr,ov)

def grain_vig(fr,t):
    a=np.asarray(fr).astype(np.float32)
    rng=np.random.default_rng(int(t*FPS)%97)
    a+=rng.normal(0,3.2,(H,W,1))
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))

# ---- dismantle components from layers picture ----
def cutout(box):
    im=Image.open(LAYERS_P).convert("RGB").crop(box)
    a=np.asarray(im).astype(np.float32)
    warm=a[:,:,0]-a[:,:,2]; bright=a.mean(axis=2)
    alpha=np.ones(bright.shape,np.float32)
    alpha[(warm>34)&(bright>95)&(bright<238)]=0
    ai=Image.fromarray((alpha*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6))
    out=im.convert("RGBA"); out.putalpha(ai)
    bb=ai.getbbox(); return out.crop(bb) if bb else out
upper=cutout((30,270,1120,660)); midsole=cutout((30,1010,1120,1285)); outsole=cutout((30,1470,1120,1720))
print("parts",upper.size,midsole.size,outsole.size)
_grad=np.zeros((H,W,3),np.float32)
for i in range(H):
    f=i/H; _grad[i,:,0]=lerp(238,206,f); _grad[i,:,1]=lerp(222,182,f); _grad[i,:,2]=lerp(200,152,f)
beige_bg=Image.fromarray(_grad.astype(np.uint8))
_ov=Image.new("RGBA",(W,H),(0,0,0,0)); _dr=ImageDraw.Draw(_ov)
_dr.ellipse([-180,900,W+180,1420],fill=(255,246,232,70))
beige_bg=Image.alpha_composite(beige_bg.convert("RGBA"),_ov.filter(ImageFilter.GaussianBlur(60))).convert("RGB")

def paste_part(fr,im,w,cx,cy,rot):
    comp=im.resize((int(w),int(im.height*w/im.width)),Image.LANCZOS)
    sh=Image.new("RGBA",comp.size,(0,0,0,0))
    sh.putalpha(comp.getchannel("A").filter(ImageFilter.GaussianBlur(8)))
    sh=Image.composite(Image.new("RGBA",comp.size,(60,45,30,65)),Image.new("RGBA",comp.size,(0,0,0,0)),sh.getchannel("A"))
    if rot:
        comp=comp.rotate(rot,resample=Image.BICUBIC,expand=True)
        sh=sh.rotate(rot,resample=Image.BICUBIC,expand=True)
    fr=fr.convert("RGBA")
    fr.alpha_composite(sh,(int(cx-comp.width/2),int(cy-comp.height/2)+13))
    fr.alpha_composite(comp,(int(cx-comp.width/2),int(cy-comp.height/2)))
    return fr.convert("RGB"),comp.width

def callout(fr,anchor,title,sub,p,side=1):
    if p<=0: return fr
    e=eo(p); ov=Image.new("RGBA",(W,H),(0,0,0,0)); dr=ImageDraw.Draw(ov)
    ax,ay=anchor; lx=ax+side*70*e; ly=ay-44
    dr.line([ax,ay,lx,ly+16],fill=INK+(int(200*e),),width=3)
    dr.ellipse([ax-6,ay-6,ax+6,ay+6],fill=INK+(int(255*e),))
    # label box, keep inside frame
    f1,f2=font(F_BOLD,30),font(F_MED,21)
    tw=max(dr.textlength(title,font=f1),dr.textlength(sub,font=f2))+28
    bx=lx if side>0 else lx-tw
    bx=max(18,min(W-tw-18,bx))
    dr.rounded_rectangle([bx,ly-8,bx+tw,ly+62],14,fill=(250,247,242,int(225*e)))
    dr.text((bx+14,ly),title,font=f1,fill=INK+(int(255*e),))
    dr.text((bx+14,ly+36),sub,font=f2,fill=(90,80,70,int(255*e)))
    fr=fr.convert("RGBA"); fr.alpha_composite(ov); return fr.convert("RGB")

# ---- scenes ----
def s_intro(t):  # Window 1: problem -> unboxing reveal
    if t<1.2:
        p=seg(t,0,1.2)
        fr=cover(sole,lerp(1.9,1.6,eio(p)),0.5,0.62,lerp(0.42,0.72,p))
        ov=Image.new("RGBA",(W,H),(0,0,0,0)); dr=ImageDraw.Draw(ov)
        for k in range(2):
            rp=((t*0.9)+k*0.5)%1.0; r=60+rp*300
            dr.ellipse([W/2-r,600-r*0.6,W/2+r,600+r*0.6],outline=(255,255,255,int(115*(1-rp))),width=3)
        fr=fr.convert("RGBA"); fr.alpha_composite(ov); fr=fr.convert("RGB")
        fr=headline(fr,["HEAVY","STEPS?"],140,seg(t,0.12,0.7),82,sub="EVERY RUN DRAINS YOU",color=PAPER)
        return caption(grain_vig(fr,t),"INTRO  ·  THE PROBLEM")
    p=seg(t,1.2,3.4)
    zoom=lerp(1.55,1.08,eo(seg(t,1.2,2.1)))+0.03*eio(p)
    cy=lerp(0.62,0.5,eo(seg(t,1.2,2.2)))
    fr=cover(hero,zoom,0.5,cy,lerp(0.6,1.05,eoc(seg(t,1.2,2.1))))
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); dr=ImageDraw.Draw(ov)
    for i in range(3):  # three-stripe wipe
        bp=eo(seg(t,1.6+i*0.14,2.2+i*0.14)); x0=-220+bp*(W+440)
        dr.polygon([(x0,1010+i*46),(x0+150,1010+i*46),(x0+90,1044+i*46),(x0-60,1044+i*46)],fill=(22,20,18,235))
    fr=fr.convert("RGBA"); fr.alpha_composite(ov); fr=fr.convert("RGB")
    fr=headline(fr,["EPIC ENERGY"],104,seg(t,2.0,2.7),66,sub="ULTRABOOST LIGHT")
    fr=sweep(fr,seg(t,1.35,2.7))
    return caption(grain_vig(fr,t),"INTRO  ·  MEET ULTRABOOST LIGHT")

def s_hero(t):
    p=seg(t,3.4,7.2)
    fr=cover(hero,lerp(1.08,1.22,eio(p)),lerp(0.5,0.46,p),0.5+0.012*math.sin(t*0.9))
    fr=headline(fr,["EPIC ENERGY"],104,1,66,sub="ULTRABOOST LIGHT")
    return caption(grain_vig(sweep(fr,seg(t,5.6,6.8),44),t),"INTRO  ·  ULTRABOOST LIGHT")

def s_knit(t):
    p=seg(t,7.2,11.0)
    fr=cover(knit,lerp(1.25,1.02,eio(p)),lerp(0.62,0.45,p),lerp(0.4,0.55,p))
    fr=headline(fr,["PRIMEKNIT+"],1000,seg(t,7.5,8.2),62,sub="SOCK-LIKE FIT · BREATHES WITH YOU",color=PAPER)
    return caption(grain_vig(fr,t),"USE CASE  ·  FEATHERLIGHT FIT")

def s_boost(t):
    p=seg(t,11.0,15.0)
    fr=cover(sole,lerp(1.35,1.05,eio(p)),lerp(0.35,0.55,p),0.55)
    fr=headline(fr,["LIGHT BOOST"],110,seg(t,11.3,12.0),64,sub="30% LIGHTER · ENERGY RETURNED")
    return caption(grain_vig(sweep(fr,seg(t,13.2,14.4),40),t),"USE CASE  ·  ENERGY RETURN")

def s_dismantle(t):  # Window 2
    fr=beige_bg.copy()
    parts=[(upper,600,360,15.6,18.2,-4),(midsole,620,680,16.0,18.6,2),(outsole,620,920,16.4,19.0,5)]
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); dr=ImageDraw.Draw(ov)
    gp=seg(t,16.0,17.2)
    if gp>0:
        for y in range(320,int(320+640*gp),26):
            dr.line([W/2,y,W/2,y+13],fill=(90,75,60,120),width=2)
    fr=fr.convert("RGBA"); fr.alpha_composite(ov); fr=fr.convert("RGB")
    anchors=[]; drift=6*math.sin(t*0.7)
    for im,w,cy_exp,a,b,rot_exp in parts:
        e=eio(seg(t,a,b))
        cy=lerp(650,cy_exp,e)+drift*(0.4+0.3*e)
        rot=lerp(0,rot_exp,e)+1.1*math.sin(t*0.6+cy_exp)
        fr,cw=paste_part(fr,im,w*(1+0.03*e),W/2,cy,rot)
        anchors.append((int(W/2+cw*0.26),int(cy)))
    fr=headline(fr,["INSIDE THE","MECHANISM"],64,seg(t,15.25,15.95),50,sub="DISMANTLED · EVERY PART VISIBLE")
    fr=callout(fr,anchors[0],"PRIMEKNIT+ UPPER","breathable sock fit",seg(t,18.1,18.8),side=1)
    fr=callout(fr,anchors[1],"LIGHT BOOST CORE","30% lighter foam",seg(t,18.8,19.5),side=1)
    fr=callout(fr,anchors[2],"CONTINENTAL OUTSOLE","wet + dry grip tread",seg(t,19.5,20.2),side=1)
    fr=sweep(fr,seg(t,20.5,21.4),38)
    return caption(grain_vig(fr,t),"USE CASE  ·  EXPLODED VIEW")

def s_snap(t):
    # fast reassemble then hero punch (speed control)
    if t<23.0:
        fr=beige_bg.copy(); p=eio(seg(t,21.6,22.9))
        for im,w,cy0 in [(upper,600,360),(midsole,620,680),(outsole,620,920)]:
            cy=lerp(cy0,650,p)+4*math.sin(t*2)
            fr,_=paste_part(fr,im,w,W/2,cy,lerp(3,0,p))
        fr=headline(fr,["EVERY LAYER.","A JOB."],80,seg(t,21.7,22.3),52,sub="KNIT · BOOST · GRIP")
        return caption(grain_vig(fr,t),"USE CASE  ·  SNAP BACK. TAKE OFF.")
    p=seg(t,23.0,24.4)
    fr=cover(hero,lerp(1.35,1.12,eo(p)),0.5,0.5)
    fr=headline(fr,["EVERY LAYER. A JOB."],100,seg(t,23.1,23.7),46,sub="KNIT · BOOST · GRIP")
    return caption(grain_vig(sweep(fr,seg(t,23.0,24.0)),t),"USE CASE  ·  SNAP BACK. TAKE OFF.")

def s_grip(t):
    p=seg(t,24.4,27.0)
    fr=cover(hero,lerp(1.12,1.3,eio(p)),0.5,lerp(0.5,0.62,p))
    fr=headline(fr,["CONTINENTAL RUBBER"],1010,seg(t,24.6,25.3),48,sub="GRIP, WET OR DRY")
    return caption(grain_vig(fr,t),"USE CASE  ·  GRIP, WET OR DRY")

def s_outro(t):  # Window 3
    p=seg(t,27.0,30.0)
    fr=cover(hero,lerp(1.3,1.1,eio(p))+0.012*math.sin(t*1.4),0.5,lerp(0.58,0.48,eo(seg(t,27,28.0))))
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); dr=ImageDraw.Draw(ov)
    for k in range(2):
        rp=((t-27)*0.45+k*0.5)%1.0; r=120+rp*330
        dr.ellipse([W/2-r,560-r*0.6,W/2+r,560+r*0.6],outline=(22,20,18,int(100*(1-rp))),width=3)
    fr=fr.convert("RGBA"); fr.alpha_composite(ov); fr=fr.convert("RGB")
    fr=headline(fr,["READY TO","RUN?"],84,seg(t,27.2,27.9),70,sub="ULTRABOOST LIGHT · RUN WITH ENERGY")
    bp=seg(t,28.05,28.6)
    if bp>0:
        e=eo(bp); pulse=1+0.035*math.sin((t-28.6)*6)*seg(t,28.6,29.15); s=(0.65+0.35*e)*pulse
        ov=Image.new("RGBA",(W,H),(0,0,0,0)); dr=ImageDraw.Draw(ov)
        bw,bh=340*s,86*s; cx,cy=W/2,1124
        dr.rounded_rectangle([cx-bw/2+5,cy-bh/2+9,cx+bw/2+5,cy+bh/2+9],43*s,fill=(60,45,30,160))
        dr.rounded_rectangle([cx-bw/2,cy-bh/2,cx+bw/2,cy+bh/2],43*s,fill=(22,20,18,255))
        tracked(dr,(cx-24*s,cy-22*s),"SHOP NOW",font(F_BOLD,int(37*s)),(250,247,242,255),tracking=3)
        ax=cx+122*s; dr.polygon([(ax,cy-13*s),(ax,cy+13*s),(ax+22*s,cy)],fill=(250,247,242,255))
        fr=fr.convert("RGBA"); fr.alpha_composite(ov); fr=fr.convert("RGB")
    fr=sweep(fr,seg(t,27.4,28.7),44)
    return caption(grain_vig(fr,t),"CTA  ·  YOUR NEXT RUN STARTS HERE")

SCENES=[(0,3.4,s_intro),(3.4,7.2,s_hero),(7.2,11.0,s_knit),(11.0,15.0,s_boost),
        (15.0,21.6,s_dismantle),(21.6,24.4,s_snap),(24.4,27.0,s_grip),(27.0,30.01,s_outro)]
def frame_at(t):
    for i,(a,b,fn) in enumerate(SCENES):
        if a<=t<b:
            fr=fn(t)
            if i+1<len(SCENES) and t>b-0.45:
                fr=Image.blend(fr,SCENES[i+1][2](t),eio(seg(t,b-0.45,b)))
            return fr
    return SCENES[-1][2](t)

def main():
    wav=os.path.join(PROJ,"audio_v3.wav")  # v3 music/SFX reused (same house)
    os.makedirs(os.path.dirname(OUT),exist_ok=True)
    cmd=["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),
         "-i","-","-i",wav,"-c:v","libx264","-preset","medium","-crf","19",
         "-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",OUT]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    qa_times=[0.8,2.7,5.2,9.2,13.2,17.6,20.6,22.8,25.8,28.9]; qa={}
    total=int(FPS*DUR)
    for i in range(total):
        t=i/FPS; fr=frame_at(t)
        for qt in qa_times:
            if abs(t-qt)<0.5/FPS: qa[qt]=fr.copy()
        proc.stdin.write(np.asarray(fr,np.uint8).tobytes())
        if i%150==0: print(f"frame {i}/{total}",flush=True)
    proc.stdin.close(); proc.wait()
    thumbs=[qa[q].resize((270,480)) for q in qa_times if q in qa]
    sheet=Image.new("RGB",(270*5,480*2),(0,0,0))
    for i,th in enumerate(thumbs): sheet.paste(th,((i%5)*270,(i//5)*480))
    sp=os.path.join(PROJ,"contact_v4_improved.png"); sheet.save(sp)
    print("done",OUT,sp)

if __name__=="__main__":
    main()
