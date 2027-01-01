import math, random, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W,H,FPS,DUR=720,1280,30,20
BASE="/home/hatch/workspace/video-system/projects/jellyfish-ad/"
hero=Image.open(BASE+"media-generation-jellyfish-hero-0-752367f6-5f80-4582-9d2a-286c5c9cc533.webp").convert("RGB")
sole=Image.open(BASE+"media-generation-jellyfish-sole-0-ff9b21ea-0e44-4062-ba09-caea6424a752.webp").convert("RGB")
FB="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def font(p,s): return ImageFont.truetype(p,s)
def cover(img,scale,cx=0.5,cy=0.5):
    # scale relative to filling frame
    s=max(W/img.width,H/img.height)*scale
    nw,nh=int(img.width*s),int(img.height*s)
    im=img.resize((nw,nh),Image.LANCZOS)
    x=int((nw-W)*cx); y=int((nh-H)*cy)
    x=max(0,min(nw-W,x)); y=max(0,min(nh-H,y))
    return im.crop((x,y,x+W,y+H))
def ease(a,b,t):
    t=max(0,min(1,t)); t=t*t*(3-2*t); return a+(b-a)*t
def alpha(t,a,b,c,d):
    if t<a or t>d: return 0
    if t<b: return (t-a)/(b-a)
    if t>c: return 1-(t-c)/(d-c)
    return 1
random.seed(7)
bubbles=[(random.random()*W,random.random()*H,random.uniform(2,9),random.uniform(18,55),random.random()*6.28) for _ in range(90)]
def draw_bubbles(d,t):
    for x,y,r,sp,ph in bubbles:
        yy=(y-sp*t)%(H+40)-20
        xx=x+math.sin(t*0.8+ph)*8
        a=int(70+60*math.sin(t+ph))
        d.ellipse([xx-r,yy-r,xx+r,yy+r],outline=(170,235,255,a),width=1)
        d.ellipse([xx-r*0.35,yy-r*0.45,xx-r*0.05,yy-r*0.15],fill=(255,255,255,a))
def trails(img,t,strength=1.0):
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    for k in range(5):
        pts=[]
        base_y=820+k*85
        for x in range(-20,W+21,16):
            y=base_y+math.sin(x*0.012+t*1.4+k*1.3)*42+math.sin(x*0.03-t*2+k)*10
            pts.append((x,y))
        for wd,al in [(9,28),(4,55),(2,110)]:
            d.line(pts,fill=(80,230,255,int(al*strength)),width=wd)
    ov=ov.filter(ImageFilter.GaussianBlur(3))
    return Image.alpha_composite(img.convert("RGBA"),ov)
_grad=None
def gradient(img):
    global _grad
    if _grad is None:
        a=np.zeros((H,1),dtype=np.uint8)
        for y in range(H):
            v=0
            if y<260: v=int(150*(1-y/260))
            if y>H-430: v=max(v,int(190*(y-(H-430))/430))
            a[y]=v
        arr=np.zeros((H,W,4),dtype=np.uint8); arr[:,:,1]=5; arr[:,:,2]=12; arr[:,:,3]=np.repeat(a,W,axis=1)
        _grad=Image.fromarray(arr,"RGBA")
    return Image.alpha_composite(img.convert("RGBA"),_grad)
def text(d,txt,y,f,fill=(255,255,255),spacing=0):
    if spacing:
        widths=[d.textlength(c,font=f) for c in txt]
        total=sum(widths)+spacing*(len(txt)-1); x=(W-total)/2
        for c,w in zip(txt,widths):
            d.text((x,y),c,font=f,fill=fill); x+=w+spacing
    else:
        w=d.textlength(txt,font=f); d.text(((W-w)/2,y),txt,font=f,fill=fill)
def frame(t):
    pulse=1+0.018*math.sin(t*math.pi)  # 2s heartbeat pulse
    drift_y=0.5+0.018*math.sin(t*0.7)
    if t<9:
        scale=ease(1.14,1.04,t/9)*pulse
        img=cover(hero,scale,0.5,drift_y)
    elif t<14:
        # crossfade hero->sole 9-10, sole pan, back 13-14 handled below
        s_img=cover(sole,ease(1.05,1.16,(t-9)/5),0.5,ease(0.62,0.38,(t-9)/5))
        if t<10:
            h_img=cover(hero,1.04*pulse,0.5,drift_y)
            img=Image.blend(h_img,s_img,ease(0,1,t-9))
        elif t>13:
            h_img=cover(hero,1.10*pulse,0.5,drift_y)
            img=Image.blend(s_img,h_img,ease(0,1,t-13))
        else: img=s_img
    else:
        scale=ease(1.10,1.02,(t-14)/6)*pulse
        img=cover(hero,scale,0.5,drift_y)
    # fade in from deep dark
    if t<1.6:
        img=ImageEnhance.Brightness(img).enhance(ease(0.08,1,t/1.6))
    img=trails(img,t,0.55 if 9<t<14 else 1.0)
    img=gradient(img)
    d=ImageDraw.Draw(img,"RGBA")
    draw_bubbles(d,t)
    # texts
    a=alpha(t,0.6,1.4,3.2,4.0)
    if a: text(d,"FROM THE DEEP",105,font(FB,40),(210,245,255,int(255*a)),8)
    a=alpha(t,4.2,5.0,8.2,9.0)
    if a:
        text(d,"ADISTAR JELLYFISH",92,font(FB,46),(255,255,255,int(255*a)),3)
        text(d,"by Pharrell",152,font(FR,34),(170,235,255,int(255*a)),2)
    a=alpha(t,9.6,10.4,12.8,13.6)
    if a:
        text(d,"SCULPTED SOLE",1010,font(FB,44),(255,255,255,int(255*a)),4)
        text(d,"Black · Core Black · Carbon",1072,font(FR,30),(190,240,255,int(255*a)))
    a=alpha(t,14.4,15.4,20,20.01)
    if a:
        text(d,"adidas Originals",905,font(FR,32),(190,240,255,int(255*a)),4)
        text(d,"VIRGINIA ADISTAR",952,font(FB,50),(255,255,255,int(255*a)),2)
        text(d,"JELLYFISH",1012,font(FB,50),(255,255,255,int(255*a)),8)
        text(d,"by Pharrell",1080,font(FR,34),(220,245,255,int(255*a)))
        text(d,"$300",1132,font(FB,44),(255,255,255,int(255*a)),2)
    return img.convert("RGB")

# audio
sr=44100; n=sr*DUR; tt=np.arange(n)/sr
audio=np.zeros(n)
for f,amp in [(55,.16),(82.41,.11),(110,.09),(164.81,.05),(220,.03)]:
    audio+=amp*np.sin(2*np.pi*f*tt)*(0.75+0.25*np.sin(2*np.pi*0.07*tt+f))
# sub heartbeat pulse every 2s
for start in np.arange(0,DUR,2.0):
    idx=(tt>=start)&(tt<start+0.9); x=tt[idx]-start
    audio[idx]+=0.5*np.sin(2*np.pi*46*x)*np.exp(-x*4.5)
    idx2=(tt>=start+0.32)&(tt<start+0.9); x2=tt[idx2]-start-0.32
    audio[idx2]+=0.22*np.sin(2*np.pi*58*x2)*np.exp(-x2*6)
# shimmer notes
notes=[523.25,587.33,659.25,783.99,880,1046.5]
random.seed(3)
for i,start in enumerate(np.arange(1.0,DUR-1,1.7)):
    f=notes[i%len(notes)]; idx=(tt>=start)&(tt<start+1.4); x=tt[idx]-start
    audio[idx]+=0.055*np.sin(2*np.pi*f*x)*np.exp(-x*2.2)
# bubble pops
for _ in range(36):
    start=random.uniform(0.3,DUR-0.4); f0=random.uniform(600,1400)
    idx=(tt>=start)&(tt<start+0.12); x=tt[idx]-start
    audio[idx]+=0.05*np.sin(2*np.pi*(f0+900*x)*x)*np.exp(-x*28)
audio*=np.minimum(1,tt/1.2)*np.minimum(1,(DUR-tt)/1.5)
audio=audio/np.max(np.abs(audio))*0.82
with wave.open("/tmp/jellyfish.wav","wb") as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
    wf.writeframes((audio*32767).astype(np.int16).tobytes())

import os
os.makedirs("/home/hatch/workspace/your_files",exist_ok=True)
cmd=["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
     "-i","/tmp/jellyfish.wav","-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-preset","medium",
     "-c:a","aac","-b:a","160k","-shortest","/home/hatch/workspace/your_files/jellyfish-ad-v1.mp4"]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
for i in range(FPS*DUR):
    p.stdin.write(frame(i/FPS).tobytes())
p.stdin.close(); p.wait()
print("done",p.returncode)
# stills
for t,name in [(2,"still1"),(6.5,"still2"),(11.5,"still3"),(17.5,"still4")]:
    frame(t).save(f"/tmp/jellyfish-{name}.png")
