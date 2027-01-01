from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np, subprocess, math, random, os
random.seed(7)
W,H,FPS,DUR=720,1280,30,20
base="/home/hatch/workspace/video-system/projects/adidas-ad/"
burst=Image.open(base+"media-generation-adidas-burst-0-1f913732-66dd-486c-9b2d-8b53b5afc184.webp").convert("RGB")
hero=Image.open(base+"media-generation-adidas-hero-0-08de049b-2305-46d3-9eff-ba705606856b.webp").convert("RGB")
sole=Image.open(base+"media-generation-adidas-sole-0-8d3bfe4e-b45a-4fde-9c7d-3bab56603893.webp").convert("RGB")
expl=Image.open("/home/hatch/workspace/user/media_library/image/image-ebeae349.png").convert("RGB")
def font(s,b=True):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf","/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        try: return ImageFont.truetype(p,s)
        except: pass
def cover(img,scale=1.0,cx=0.5,cy=0.5):
    w,h=img.size; s=max(W/w,H/h)*scale; nw,nh=int(w*s),int(h*s)
    im=img.resize((nw,nh),Image.LANCZOS)
    x=int((nw-W)*cx); y=int((nh-H)*cy); return im.crop((x,y,x+W,y+H))
def ease(t): return t*t*(3-2*t)
def clamp(t): return max(0,min(1,t))
def text(d,xy,s,f,fill=(255,255,255),anchor="mm"):
    d.text((xy[0]+2,xy[1]+2),s,font=f,fill=(0,0,0),anchor=anchor)
    d.text(xy,s,font=f,fill=fill,anchor=anchor)
# layer bands from exploded image: crop central shoe area
ew,eh=expl.size
expl_c=expl.crop((int(ew*0.08),int(eh*0.02),int(ew*0.92),int(eh*0.98))).resize((560,980),Image.LANCZOS)
bands=[]
labels=[("LACES","SECURE FIT"),("PRIMEKNIT UPPER","BREATHABLE"),("INSOLE","SOFT COMFORT"),("BOOST MIDSOLE","ENERGY RETURN"),("CONTINENTAL","STRONG GRIP")]
band_h=[190,300,150,190,150]
y=0
for bh in band_h:
    bands.append(expl_c.crop((0,y,560,y+bh))); y+=bh
shards=[(random.uniform(-1,1),random.uniform(-1,1),random.uniform(4,18),random.uniform(0,6.28)) for _ in range(90)]

proc=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-c:v","libx264","-pix_fmt","yuv420p","-crf","18","/tmp/adidas_v2_silent.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
for fi in range(FPS*DUR):
    t=fi/FPS
    if t<3: # intact phone
        img=Image.new("RGB",(W,H),(12,12,16)); d=ImageDraw.Draw(img,"RGBA")
        # glow
        for r in range(300,0,-40): d.ellipse([360-r,640-r,360+r,640+r],fill=(40,40,55,18))
        # phone
        d.rounded_rectangle([150,140,570,1140],55,fill=(25,25,30),outline=(180,180,190),width=4)
        d.rounded_rectangle([170,165,550,1115],40,fill=(18,18,24))
        # UI
        d.ellipse([195,195,235,235],outline=(255,255,255),width=3)
        text(d,(320,215),"adidas",font(30),anchor="mm")
        text(d,(360,560),"ULTRABOOST",font(54))
        text(d,(360,620),"tap to run",font(28),(170,170,180))
        for i,x in enumerate([230,360,490]): d.ellipse([x-16,1040,x+16,1072],outline=(255,255,255),width=3)
        # crack lines appear 2-3s
        if t>2:
            p=ease(clamp((t-2)/0.8)); cx,cy=360,600
            for a in np.linspace(0,6.28,14):
                L=(120+80*math.sin(a*3))*p
                d.line([cx,cy,cx+math.cos(a)*L,cy+math.sin(a)*L],fill=(255,255,255,220),width=3)
                mx,my=cx+math.cos(a)*L*0.6,cy+math.sin(a)*L*0.6
                d.line([mx,my,mx+math.cos(a+0.7)*L*0.35,my+math.sin(a+0.7)*L*0.35],fill=(220,220,230,180),width=2)
            img=img.filter(ImageFilter.GaussianBlur(0)) 
            # shake tiny at crack end
            if t>2.8:
                off=int(math.sin(t*90)*4); img=img.transform((W,H),Image.AFFINE,(1,0,-off,0,1,0))
    elif t<7: # burst
        p=ease(clamp((t-3)/1.2)); scale=0.75+0.45*p
        img=cover(burst,scale,0.5,0.45); d=ImageDraw.Draw(img,"RGBA")
        if t<3.25: d.rectangle([0,0,W,H],fill=(255,255,255,int(200*(1-(t-3)/0.25))))
        # shards flying
        sp=clamp((t-3)/2.5)
        for vx,vy,sz,rot in shards:
            x=360+vx*(80+520*ease(sp)); y=600+vy*(80+620*ease(sp))+180*sp*sp
            pts=[(x+math.cos(rot+i*2.1)*sz,y+math.sin(rot+i*2.1)*sz) for i in range(3)]
            d.polygon(pts,fill=(200,225,255,170),outline=(255,255,255,200))
        if t>4.2: text(d,(360,150),"BREAK THROUGH",font(58))
        if t>5.2: text(d,(360,1140),"ULTRABOOST",font(64))
    elif t<9.5: # sole macro settle
        p=ease(clamp((t-7)/2.5)); img=cover(sole,1.15-0.12*p,0.5,0.5); d=ImageDraw.Draw(img,"RGBA")
        d.rectangle([0,980,W,1280],fill=(0,0,0,120))
        text(d,(360,1080),"BOOST",font(72)); text(d,(360,1160),"ENERGY RETURN",font(40),(255,210,80))
    elif t<16.5: # layers separate
        img=Image.new("RGB",(W,H),(238,238,240)); d=ImageDraw.Draw(img,"RGBA")
        text(d,(360,70),"INSIDE THE SHOE",font(46),(20,20,25))
        sep=ease(clamp((t-9.5)/2.0))  # separate
        if t>15: sep=1-ease(clamp((t-15)/1.2)) # snap back
        total=sum(band_h)+int(sep*160)
        y0=(H-total)//2+30
        y=y0
        for i,(band,(a,b)) in enumerate(zip(bands,labels)):
            img.paste(band,(80,y))
            if sep>0.35:
                ly=y+band_h[i]//2
                d.line([500,ly,560,ly],fill=(30,80,160),width=3)
                # label right small, alternate left to avoid clip
                if i%2==0:
                    text(d,(625,ly-18),a,font(17),(20,20,25))
                    text(d,(625,ly+14),b,font(15),(30,80,160))
                else:
                    text(d,(95,ly-18),a,font(17),(20,20,25))
                    text(d,(95,ly+14),b,font(15),(30,80,160))
            y+=band_h[i]+int(sep*40)
        d=ImageDraw.Draw(img,"RGBA")
    else: # hero
        p=ease(clamp((t-16.5)/3.5)); img=cover(hero,1.12-0.1*p,0.5,0.45); d=ImageDraw.Draw(img,"RGBA")
        d.rectangle([0,960,W,1280],fill=(0,0,0,130))
        text(d,(360,1060),"adidas ULTRABOOST",font(56))
        text(d,(360,1140),"RUN THE CITY",font(42),(255,210,80))
    # fade transitions
    for cut in [3,7,9.5,16.5]:
        if abs(t-cut)<0.18:
            a=int(255*(1-abs(t-cut)/0.18)*0.7); ov=Image.new("RGB",(W,H),(0,0,0)); img=Image.blend(img,ov,a/255)
    proc.stdin.write(np.asarray(img).tobytes())
    if fi in (60,105,150,240,360,480,570): img.save(f"/tmp/adidas_v2_{fi}.jpg")
proc.stdin.close(); proc.wait()
# audio trap
sr=44100; dur=DUR; n=sr*dur; audio=np.zeros(n)
def add(start,sig,vol=1):
    i=int(start*sr); j=min(n,i+len(sig)); audio[i:j]+=sig[:j-i]*vol
for beat in np.arange(0,dur,0.5):
    tt=np.arange(int(0.25*sr))/sr; add(beat,np.sin(2*np.pi*(55*np.exp(-tt*8)+40)*tt)*np.exp(-tt*10),0.9) # 808
    if int(beat*2)%2==1:
        tt=np.arange(int(0.15*sr))/sr; add(beat,np.random.randn(len(tt))*np.exp(-tt*30),0.35)
for beat in np.arange(0,dur,0.25):
    tt=np.arange(int(0.05*sr))/sr; add(beat,np.random.randn(len(tt))*np.exp(-tt*80),0.12)
notes=[220,261.6,329.6,196]
for i,beat in enumerate(np.arange(0,dur,0.5)):
    tt=np.arange(int(0.4*sr))/sr; f=notes[i%4]; add(beat,np.sin(2*np.pi*f*tt)*np.exp(-tt*6),0.18)
# crack + whoosh
tt=np.arange(int(0.6*sr))/sr; add(3.0,np.random.randn(len(tt))*np.exp(-tt*8),0.8)
tt=np.arange(int(1.2*sr))/sr; add(3.0,np.sin(2*np.pi*(200+800*tt)*tt)*np.exp(-tt*2),0.15)
audio=np.clip(audio/np.max(np.abs(audio))*0.85,-1,1)
import wave,struct
with wave.open("/tmp/adidas_v2.wav","wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(struct.pack("<%dh"%len(audio),*(audio*32767).astype(int)))
subprocess.run(["ffmpeg","-y","-i","/tmp/adidas_v2_silent.mp4","-i","/tmp/adidas_v2.wav","-c:v","copy","-c:a","aac","-shortest","/home/hatch/workspace/your_files/adidas-ad-v2.mp4"],check=True)
print("done")
