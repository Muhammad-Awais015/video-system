#!/usr/bin/env python3
"""Post: typography/callouts (safe margins, no clipping), grain/vignette/glare, music+SFX, encode."""
import os, glob, math, wave, struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FRAMES = os.environ.get('RENDER_DIR',os.path.expanduser('~/workspace/video-system/projects/jordan-ad/.frames'))
OUT = os.path.expanduser('~/workspace/your_files/professional-shoe-ad-v2.mp4')
W,H,FPS,DUR = 720,1280,24,30.0
def font(sz,bold=True):
    for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
              '/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf']:
        if os.path.exists(p): return ImageFont.truetype(p,sz)
    return ImageFont.load_default()
def ease(t): t=max(0,min(1,t)); return 1-(1-t)**4  # snappy in, long settle
def alpha_window(t,a,b,fade=0.35):
    if t<a or t>b: return 0.0
    return min(1,(t-a)/fade,(b-t)/fade)

# text beats: (start,end,kind,lines)
BEATS=[
 (0.4,2.9,'hero',['EPIC ENERGY.','LIGHTEST EVER.']),
 (3.2,7.8,'hero',['ULTRABOOST','LIGHT']),
 (8.3,12.8,'lower',['PRIMEKNIT+ FORGED','Sock-like fit, recycled yarn']),
 (13.3,17.8,'lower',['LIGHT BOOST','30% lighter, endless energy']),
 (24.4,29.7,'end',['ULTRABOOST LIGHT','Run with energy','SHOP NOW']),
]
CALLOUTS=[  # exploded 18.6-23.8 : label, y, side(-1 left text / +1 right), line end approx
 ('PRIMEKNIT+ UPPER',430,-1,(380,505)),
 ('LIGHT BOOST MIDSOLE',660,-1,(330,715)),
 ('ENERGY RETURN',775,1,(595,740)),
 ('CONTINENTAL RUBBER',915,-1,(320,875)),
]

def draw_text_block(d,t):
    for a,b,kind,lines in BEATS:
        al=alpha_window(t,a,b)
        if al<=0: continue
        slide=(1-ease((t-a)/0.55))*46
        if kind=='hero':
            y=150-slide
            for i,ln in enumerate(lines):
                f=font(64 if i==0 else 40)
                tw=d.textlength(ln,font=f)
                d.text(((W-tw)/2,y),ln,font=f,fill=(245,245,242,int(255*al)))
                y+=104 if i==0 else 58
            # red rule
            d.rectangle([W/2-70,y+6,W/2+70,y+13],fill=(255,255,255,int(255*al)))
        elif kind=='lower':
            y=1010+slide
            d.rectangle([56,y-14,64,y+118],fill=(255,255,255,int(255*al)))
            d.text((84,y),lines[0],font=font(52),fill=(245,245,242,int(255*al)))
            d.text((86,y+68),lines[1],font=font(31,False),fill=(205,210,218,int(255*al)))
        else: # end card lower third
            y=940+slide
            d.rounded_rectangle([70,y-24,W-70,y+196],radius=28,fill=(5,6,8,int(150*al)))
            for i,ln in enumerate(lines):
                f=font(38 if i<2 else 34)
                tw=d.textlength(ln,font=f)
                col=(255,255,255) if i==2 else (245,245,242)
                if i==2:
                    d.rounded_rectangle([(W-tw)/2-34,y-12,(W+tw)/2+34,y+58],radius=35,fill=(245,245,242,int(255*al)))
                    d.text(((W-tw)/2,y),ln,font=f,fill=(10,10,12,int(255*al)))
                else:
                    d.text(((W-tw)/2,y),ln,font=f,fill=col+(int(255*al),))
                y+=68 if i<2 else 60
    # exploded callouts with thin lines, labels kept inside 48px margins
    al=alpha_window(t,18.7,23.9,0.4)
    if al>0:
        f=font(30); prog=ease((t-18.7)/0.7)
        for label,y,side,(ex,ey) in CALLOUTS:
            tw=d.textlength(label,font=f)
            x = 52 if side<0 else W-52-tw
            lx = x+tw+14 if side<0 else x-14
            mx = lx+(ex-lx)*prog; my = (y+16)+(ey-(y+16))*prog
            d.line([lx,y+16,mx,my],fill=(235,238,242,int(200*al)),width=2)
            pr=5+2*math.sin(t*9)
            d.ellipse([mx-pr,my-pr,mx+pr,my+pr],outline=(255,255,255,int(255*al)),width=2)
            d.ellipse([mx-3,my-3,mx+3,my+3],fill=(255,255,255,int(255*al)))
            d.text((x,y),label,font=f,fill=(245,245,242,int(255*al)))

def post_frame(path,t,idx):
    im=Image.open(path).convert('RGB').resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2))
    # gentle glare: blurred bright pass screened back
    glow=im.filter(ImageFilter.GaussianBlur(10))
    im=Image.blend(im,Image.blend(im,glow,0.5),0.08)  # tamed glare
    ov=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    draw_text_block(d,t)
    im=Image.alpha_composite(im.convert('RGBA'),ov).convert('RGB')
    arr=np.asarray(im).astype(np.float32)
    # vignette
    yy,xx=np.mgrid[0:H,0:W]
    v=1-0.42*(((xx-W/2)/(W*0.72))**2+((yy-H/2)/(H*0.72))**2)
    arr*=np.clip(v,0.45,1)[...,None]
    # film grain
    rng=np.random.default_rng(idx)
    x=arr/255.0; arr=255*(x*x*(3-2*x)*0.35+x*0.65)  # gentle S-curve, deeper blacks
    arr+=rng.normal(0,2.6,(H,W,1))  # 1-2% fine grain
    return Image.fromarray(np.clip(arr,0,255).astype(np.uint8))

# ---------- music + SFX synth (dark piano / 808 / hats / whoosh / sub) ----------
def synth(path):
    sr=48000; n=int(sr*DUR); t=np.arange(n)/sr
    mix=np.zeros(n)
    def add(sig,start,gain=1.0):
        i=int(start*sr); j=min(n,i+len(sig))
        if i<n: mix[i:j]+=sig[:j-i]*gain
    def piano(freq,dur=1.6):
        tt=np.arange(int(sr*dur))/sr
        env=np.exp(-tt*2.6)*(1-np.exp(-tt*90))
        return env*(np.sin(2*np.pi*freq*tt)+0.45*np.sin(2*np.pi*freq*2*tt)+0.18*np.sin(2*np.pi*freq*3.01*tt))
    chords=[[220,261.63,329.63],[174.61,220,261.63],[196,246.94,293.66],[164.81,196,246.94]] # Am F G Em
    for bar in range(8):
        ch=chords[bar%4]; st=bar*3.75
        for k,f in enumerate(ch): add(piano(f*2,2.2),st+k*0.09,0.10)
        add(piano(ch[0]/2,2.6),st,0.16)
    def kick(dur=0.32):
        tt=np.arange(int(sr*dur))/sr; fr=120*np.exp(-tt*14)+42
        ph=np.cumsum(fr)/sr*2*np.pi; return np.sin(ph)*np.exp(-tt*9)
    def hat(dur=0.05):
        tt=np.arange(int(sr*dur))/sr
        return np.random.default_rng(1).normal(0,1,len(tt))*np.exp(-tt*90)
    for beat in range(64):
        st=3.0+beat*0.42
        if st>DUR-0.4: break
        if beat%4 in (0,2): add(kick(),st,0.55)
        add(hat(),st+0.21,0.05 if beat%2 else 0.09)
    def whoosh(dur=0.8,up=True):
        tt=np.arange(int(sr*dur))/sr
        noise=np.random.default_rng(2).normal(0,1,len(tt))
        # crude band sweep via cumulative smoothing varying window
        out=np.zeros_like(noise); a=0.0
        for i,x in enumerate(noise):
            k=0.02+0.25*(i/len(noise) if up else 1-i/len(noise))
            a+=k*(x-a); out[i]=a
        return out*np.sin(np.pi*tt/dur)**2*3.2
    def sub(dur=1.1):
        tt=np.arange(int(sr*dur))/sr
        return np.sin(2*np.pi*38*tt)*np.exp(-tt*3.2)
    for st in (2.9,7.9,12.9,17.9,23.9): add(whoosh(),st,0.35); add(sub(),st+0.55,0.5)
    add(sub(1.8),0.35,0.45)
    for st in (18.7,19.1,19.5,19.9):  # callout pops
        tt=np.arange(int(sr*0.09))/sr
        add(np.sin(2*np.pi*(700+900*tt)*tt)*np.exp(-tt*45),st,0.12)
    def hiss(dur=0.9):
        tt=np.arange(int(sr*dur))/sr
        return np.random.default_rng(7).normal(0,1,len(tt))*np.exp(-tt*4.5)*0.5
    add(hiss(),18.2,0.16)          # pneumatic hiss, layers separate
    add(sub(1.4),25.4,0.85)        # sub thump, snap back together
    add(hiss(1.6),9.0,0.05)        # fabric rustle, knit macro
    mix*=0.85/max(1e-6,np.max(np.abs(mix)))
    fade=int(sr*0.8); mix[-fade:]*=np.linspace(1,0,fade)
    with wave.open(path,'wb') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes((mix*32767).astype(np.int16).tobytes())

if __name__=='__main__':
    files=sorted(glob.glob(os.path.join(FRAMES,'f_*.png')))
    assert len(files)>=200, f'only {len(files)} frames'
    postdir=os.path.expanduser('~/workspace/video-system/projects/professional-shoe-ad/.post'); os.makedirs(postdir,exist_ok=True)
    for i,p in enumerate(files[:240]):
        post_frame(p,i/8.0,i).save(os.path.join(postdir,f'p_{i+1:04d}.png'))
        if i%120==0: print('post',i,flush=True)
    synth(os.path.expanduser('~/workspace/video-system/projects/professional-shoe-ad/.post.wav'))
    os.makedirs(os.path.dirname(OUT),exist_ok=True)
    os.system(f"ffmpeg -y -v error -framerate 8 -i {postdir}/p_%04d.png -i /home/hatch/workspace/video-system/projects/professional-shoe-ad/.post.wav -vf minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1 "
              f"-c:v libx264 -pix_fmt yuv420p -crf 18 -preset medium -c:a aac -b:a 160k -shortest '{OUT}'")
    print('DONE',OUT)
