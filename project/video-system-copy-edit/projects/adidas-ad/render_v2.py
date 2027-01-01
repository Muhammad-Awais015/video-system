import math, random, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
B="/home/hatch/workspace/video-system/projects/adidas-ad/"
burst=Image.open(B+"media-generation-adidas-burst-0-1f913732-66dd-486c-9b2d-8b53b5afc184.webp").convert("RGB")
sole=Image.open(B+"media-generation-adidas-sole-0-8d3bfe4e-b45a-4fde-9c7d-3bab56603893.webp").convert("RGB")
knit=Image.open(B+"media-generation-adidas-knit-0-b7aa9d38-fea2-4e21-a74d-601d8e7a5db1.webp").convert("RGB")
hero=Image.open(B+"media-generation-adidas-hero-0-08de049b-2305-46d3-9eff-ba705606856b.webp").convert("RGB")
W,H,FPS,DUR=720,1280,30,15
FB="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
random.seed(7)
shards=[(random.uniform(0,6.28),random.uniform(80,520),random.uniform(4,20)) for _ in range(70)]
def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def scene(img,t,t0,t1,z0,z1,cx=0.5,cy=0.5):
    u=ease((t-t0)/(t1-t0)); z=z0+(z1-z0)*u
    sw,sh=img.size; cw=min(sw,sw/z); ch=cw*16/9
    if ch>sh: ch=sh; cw=ch*9/16
    x0=max(0,min(sw-cw,sw*cx-cw/2)); y0=max(0,min(sh-ch,sh*cy-ch/2))
    return img.crop((int(x0),int(y0),int(x0+cw),int(y0+ch))).resize((W,H),Image.LANCZOS).convert("RGBA")
def blend(a,b,u): return Image.blend(a,b,ease(u))
def text(frame,t,start,end,l1,l2):
    if not(start<=t<end): return
    alpha=int(255*min(ease((t-start)/.45),ease((end-t)/.35)))
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov); y=1010
    d.rectangle([0,y-28,W,y+190],fill=(0,0,0,int(alpha*.55)))
    d.rectangle([36,y-28,46,y+190],fill=(255,255,255,alpha))
    d.text((70,y),l1,font=ImageFont.truetype(FB,54 if len(l1)>12 else 60),fill=(255,255,255,alpha))
    d.text((72,y+80),l2,font=ImageFont.truetype(FB,42),fill=(210,225,255,alpha))
    frame.alpha_composite(ov)
# exploded layer cards
def card(img,box):
    c=img.crop(box).resize((560,120),Image.LANCZOS).convert("RGBA")
    mask=Image.new("L",(560,120),0); ImageDraw.Draw(mask).rounded_rectangle([0,0,560,120],24,fill=255)
    c.putalpha(mask); return c
layers=[
 ("LACES + TONGUE — SECURE FIT",card(burst,(420,650,900,950))),
 ("PRIMEKNIT UPPER — BREATHABLE",card(knit,(80,500,1040,760))),
 ("INSOLE — SOFT COMFORT",card(sole,(430,1250,1050,1650))),
 ("BOOST MIDSOLE — ENERGY RETURN",card(sole,(120,250,520,1500))),
 ("CONTINENTAL — STRONG GRIP",card(hero,(80,820,1040,1150))),
]
def exploded(t):
    bg=hero.resize((W,H)).filter(ImageFilter.GaussianBlur(18)).convert("RGBA")
    dark=Image.new("RGBA",(W,H),(0,0,0,165)); bg.alpha_composite(dark)
    # spread 7.5-8.7, hold, snap 10.2-11
    if t<8.7: p=ease((t-7.5)/1.2)
    elif t<10.2: p=1
    else: p=1-ease((t-10.2)/0.8)
    d=ImageDraw.Draw(bg)
    d.text((60,30),"INSIDE THE SHOE",font=ImageFont.truetype(FB,44),fill=(255,255,255,255))
    for i,(label,c) in enumerate(layers):
        cy=285+i*195; y=int(cy+(i-2)*55*p-60)
        bg.alpha_composite(c,(80,y))
        d=ImageDraw.Draw(bg)
        d.line([80,y+120,640,y+120],fill=(255,255,255,120),width=2)
        if p>0.55:
            a=int(255*min(1,(p-.55)/.45))
            d.rectangle([80,y+126,80+18+len(label)*15,y+166],fill=(0,0,0,int(a*.7)))
            d.text((92,y+132),label,font=ImageFont.truetype(FB,26),fill=(255,255,255,a))
    return bg
# audio trap 15s
sr=44100;n=sr*DUR;audio=np.zeros(n)
def add(s,st,g=1):
    i=int(st*sr);j=min(n,i+len(s));audio[i:j]+=s[:j-i]*g
def tone(f,dur,dec=8):
    tt=np.arange(int(sr*dur))/sr;return np.sin(2*np.pi*f*tt)*np.exp(-dec*tt)
def noise(dur,dec=20):
    tt=np.arange(int(sr*dur))/sr;return np.random.default_rng(3).normal(0,1,len(tt))*np.exp(-dec*tt)
beat=60/140;notes=[55,55,65.4,49]
for bar in range(9):
    bt=bar*4*beat
    for b in range(4):
        t=bt+b*beat
        if t>=DUR:break
        add(tone(120,.18,18),t,.9);add(noise(.03,80),t,.25);add(tone(notes[bar%4],.42,5),t,.85)
        if b in(1,3):add(noise(.16,22),t,.5)
        for h in range(4):add(noise(.025,90),t+h*beat/4,.16 if h%2 else .24)
    for i,f in enumerate([440,523.25,659.25,523.25]):add(tone(f,.22,10),bt+i*beat,.12)
add(noise(.7,7),.95,.75)
for t in(2.4,4.9,7.4,10.9,12.9):
    tt=np.arange(int(sr*.5))/sr;add(np.random.default_rng(5).normal(0,1,len(tt))*np.sin(np.pi*tt/.5)**2,t,.28)
audio=np.clip(audio/np.max(np.abs(audio))*.89,-1,1)
with wave.open("/tmp/adidas2.wav","wb") as wf:
    wf.setnchannels(1);wf.setsampwidth(2);wf.setframerate(sr);wf.writeframes((audio*32767).astype(np.int16).tobytes())
OUT="/home/hatch/workspace/your_files/adidas-ad-v1.mp4"
proc=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i","/tmp/adidas2.wav","-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-preset","medium","-c:a","aac","-b:a","160k","-shortest",OUT],stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
for fi in range(FPS*DUR):
    t=fi/FPS
    if t<2.5: f=scene(burst,t,0,2.5,1.0,1.18,0.5,0.47)
    elif t<5: f=blend(scene(burst,t,0,2.5,1.0,1.18,0.5,0.47),scene(sole,t,2.5,5,1.0,1.25,0.45,0.45), (t-2.5)/0.6) if t<3.1 else scene(sole,t,2.5,5,1.0,1.25,0.45,0.45)
    elif t<7.5: f=blend(scene(sole,t,2.5,5,1.0,1.25,0.45,0.45),scene(knit,t,5,7.5,1.0,1.3,0.5,0.45),(t-5)/0.6) if t<5.6 else scene(knit,t,5,7.5,1.0,1.3,0.5,0.45)
    elif t<11: f=blend(scene(knit,t,5,7.5,1.0,1.3,0.5,0.45),exploded(t),(t-7.5)/0.6) if t<8.1 else exploded(t)
    elif t<13: f=blend(exploded(t),scene(hero,t,11,13,1.15,1.0,0.5,0.45),(t-11)/0.6) if t<11.6 else scene(hero,t,11,13,1.15,1.0,0.5,0.45)
    else: f=scene(hero,t,13,15,1.0,1.08,0.5,0.45)
    ov=Image.new("RGBA",(W,H),(0,0,0,0));d=ImageDraw.Draw(ov)
    if 0.7<t<3.0:
        p=(t-0.7)/2.3
        for a,dist,sz in shards:
            r=dist*ease(p);x=360+math.cos(a)*r;y=560+math.sin(a)*r*1.25;s=sz*(1-p*.4)
            d.polygon([(x,y-s),(x+s,y+s*.6),(x-s*.7,y+s)],outline=(255,255,255,int(220*(1-p))),width=2)
    if 0.95<t<1.25:d.rectangle([0,0,W,H],fill=(255,255,255,int(90*(1-abs(t-1.1)/.15))))
    f.alpha_composite(ov)
    text(f,t,2.7,5.0,"BOOST","ENERGY RETURN")
    text(f,t,5.2,7.5,"BREATHABLE","PRIMEKNIT")
    text(f,t,11.2,13.0,"DURABLE","CONTINENTAL GRIP")
    text(f,t,13.1,15.01,"adidas ULTRABOOST","Run The City")
    if fi in (45,105,180,270,330,390,435):f.convert("RGB").save(f"/tmp/ad2_{fi}.png")
    proc.stdin.write(f.convert("RGB").tobytes())
proc.stdin.close();proc.wait();print("done")
