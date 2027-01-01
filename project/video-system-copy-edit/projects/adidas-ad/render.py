import math, random, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC="/home/hatch/workspace/video-system/projects/adidas-ad/media-generation-adidas-burst-0-1f913732-66dd-486c-9b2d-8b53b5afc184.webp"
OUT="/home/hatch/workspace/your_files/adidas-ad-v1.mp4"
W,H,FPS,DUR=720,1280,30,10
img=Image.open(SRC).convert("RGB")
SW,SH=img.size
FB="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
random.seed(7)
shards=[(random.uniform(0,6.28),random.uniform(80,520),random.uniform(4,20),random.uniform(0,6.28)) for _ in range(70)]
cracks=[]
for i in range(26):
    a=i/26*6.28+random.uniform(-.08,.08); pts=[(360,560)]; r=0
    for s in range(6):
        r+=random.uniform(35,85); aa=a+random.uniform(-.12,.12)
        pts.append((360+math.cos(aa)*r,560+math.sin(aa)*r))
    cracks.append(pts)

def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
keys=[(0,560,1120,1120),(1.8,560,1040,970),(3.8,505,1340,760),(5.8,585,1045,720),(7.8,525,1430,790),(10,560,1120,1120)]
def cam(t):
    for i in range(len(keys)-1):
        if keys[i][0]<=t<=keys[i+1][0]:
            a,b=keys[i],keys[i+1]; u=ease((t-a[0])/(b[0]-a[0]))
            return [a[j]+(b[j]-a[j])*u for j in (1,2,3)]
    return list(keys[-1][1:])

def text_block(frame,t,start,end,line1,line2,hero=False):
    if not(start<=t<end): return
    u=ease((t-start)/0.45); v=ease((end-t)/0.35); alpha=int(255*min(u,v))
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    y=1010 if not hero else 980
    slide=int((1-u)*70)
    d.rectangle([0,y-28,W,y+190],fill=(0,0,0,int(alpha*0.55)))
    d.rectangle([36,y-28,46,y+190],fill=(255,255,255,alpha))
    f1=ImageFont.truetype(FB,64 if not hero else 58)
    f2=ImageFont.truetype(FB,44 if not hero else 40)
    d.text((70+slide,y),line1,font=f1,fill=(255,255,255,alpha))
    d.text((72+slide,y+82),line2,font=f2,fill=(210,225,255,alpha))
    frame.alpha_composite(ov)

# audio
sr=44100; n=sr*DUR; audio=np.zeros(n)
def add(sig,start,gain=1.0):
    i=int(start*sr); j=min(n,i+len(sig)); audio[i:j]+=sig[:j-i]*gain
def tone(freq,dur,decay=8,typ="sin"):
    tt=np.arange(int(sr*dur))/sr
    s=np.sin(2*np.pi*freq*tt) if typ=="sin" else np.sign(np.sin(2*np.pi*freq*tt))*0.4
    return s*np.exp(-decay*tt)
def noise(dur,decay=20):
    tt=np.arange(int(sr*dur))/sr
    return np.random.default_rng(3).normal(0,1,len(tt))*np.exp(-decay*tt)
bpm=140; beat=60/bpm
bass_notes=[55,55,65.4,49]  # A1 A1 C2 G1
for bar in range(6):
    bt=bar*4*beat
    for b in range(4):
        t=bt+b*beat
        if t>=DUR: break
        add(tone(120,0.18,18),t,0.9)          # kick body
        add(noise(0.03,80),t,0.25)
        add(tone(bass_notes[bar%4],0.42,5),t,0.85)  # 808
        if b in (1,3): add(noise(0.16,22),t,0.5)    # snare/clap
        for h in range(4): add(noise(0.025,90),t+h*beat/4,0.16 if h%2 else 0.24)  # hats
    # dark pluck melody
    for i,f in enumerate([440,523.25,659.25,523.25]):
        add(tone(f,0.22,10),bt+i*beat,0.12)
add(noise(0.7,7),0.95,0.75)   # glass crack burst
add(noise(0.25,25),1.05,0.5)
for t in (3.7,5.7,7.7):       # whoosh: swelling noise
    tt=np.arange(int(sr*0.5))/sr
    add(np.random.default_rng(5).normal(0,1,len(tt))*np.sin(np.pi*tt/0.5)**2,t,0.28)
audio=np.clip(audio/np.max(np.abs(audio))*0.89,-1,1)
with wave.open("/tmp/adidas.wav","wb") as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
    wf.writeframes((audio*32767).astype(np.int16).tobytes())

proc=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),
 "-i","-","-i","/tmp/adidas.wav","-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-preset","medium",
 "-c:a","aac","-b:a","160k","-shortest",OUT],stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
for fi in range(FPS*DUR):
    t=fi/FPS; cx,cy,cw=cam(t); ch=cw*16/9
    x0=max(0,min(SW-cw,cx-cw/2)); y0=max(0,min(SH-ch,cy-ch/2))
    frame=img.crop((int(x0),int(y0),int(x0+cw),int(y0+ch))).resize((W,H),Image.LANCZOS).convert("RGBA")
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    if t<2.2:  # crack spread
        p=ease(t/1.4)
        for pts in cracks:
            m=max(2,int(len(pts)*p)); d.line(pts[:m],fill=(255,255,255,int(150*(1-t/2.4))),width=2)
    if 0.7<t<3.0:  # flying shards
        p=(t-0.7)/2.3
        for a,dist,sz,rot in shards:
            r=dist*ease(p); x=360+math.cos(a)*r; y=560+math.sin(a)*r*1.25
            al=int(220*(1-p)); s=sz*(1-p*0.4)
            d.polygon([(x,y-s),(x+s,y+s*0.6),(x-s*0.7,y+s)],outline=(255,255,255,al),width=2)
    if 0.95<t<1.25:  # flash
        d.rectangle([0,0,W,H],fill=(255,255,255,int(90*(1-abs(t-1.1)/0.15))))
    frame.alpha_composite(ov)
    text_block(frame,t,1.9,3.9,"BOOST","ENERGY RETURN")
    text_block(frame,t,3.9,5.9,"BREATHABLE","PRIMEKNIT")
    text_block(frame,t,5.9,7.9,"DURABLE","CONTINENTAL GRIP")
    text_block(frame,t,8.0,10.01,"adidas ULTRABOOST","Run The City",hero=True)
    if fi in (45,105,165,225,285): frame.convert("RGB").save(f"/tmp/adidas_{fi}.png")
    proc.stdin.write(frame.convert("RGB").tobytes())
proc.stdin.close(); proc.wait()
print("done",OUT)
