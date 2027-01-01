import math, random, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS,DUR=720,1280,30,24
random.seed(7)
def font(s,b=True):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if b else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        try: return ImageFont.truetype(p,s)
        except: pass
    return ImageFont.load_default()
PAL=[(30,215,96),(255,90,60),(80,140,255),(255,200,60),(200,90,255),(255,110,180),(60,220,200),(255,140,40)]
TITLES=["Midnight Drive","Golden Hour","Neon Rain","Summer Love","Deep Focus","Party Mix","Chill Vibes","Top Hits","Indie Wave","Lo-Fi Beats","Rock Legends","Jazz Cafe"]
def cover(i,size=360):
    c1,c2=PAL[i%len(PAL)],PAL[(i+3)%len(PAL)]
    im=Image.new("RGB",(size,size),c1); d=ImageDraw.Draw(im,'RGBA')
    for y in range(size):
        t=y/size; d.line([(0,y),(size,y)],fill=tuple(int(c1[k]*(1-t)+c2[k]*t) for k in range(3)))
    # art motifs
    m=i%4
    if m==0:
        for r in range(150,20,-28): d.ellipse([size//2-r,size//2-r-20,size//2+r,size//2+r-20],outline=(255,255,255,200),width=6)
    elif m==1:
        for k in range(7): d.polygon([(0,size),(size*k/6,size*0.35+30*math.sin(k+i)),(size*(k+1)/6,size)],fill=(0,0,0,70))
        d.ellipse([size*0.62,size*0.12,size*0.82,size*0.32],fill=(255,255,255,230))
    elif m==2:
        for k in range(9):
            h=40+110*abs(math.sin(k*1.3+i)); d.rounded_rectangle([30+k*36,size*0.65-h,52+k*36,size*0.65],10,fill=(255,255,255,220))
    else:
        for k in range(5): d.rounded_rectangle([40+k*18,40+k*18,size-40-k*18,size-90-k*10],24,outline=(255,255,255,160),width=5)
    d.rectangle([0,size-64,size,size],fill=(0,0,0,150))
    d.text((18,size-48),TITLES[i%len(TITLES)],font=font(26),fill="white")
    return im
COVERS=[cover(i) for i in range(12)]
def ease(t): t=max(0,min(1,t)); return 1-(1-t)**3
def bg(t):
    im=Image.new("RGB",(W,H),(10,12,14)); d=ImageDraw.Draw(im,'RGBA')
    # color blocks + glow
    d.rectangle([0,0,W,300],fill=(30,215,96,255))
    d.ellipse([-200,700,500,1400],fill=(90,30,160,120))
    d.ellipse([350,-150,950,450],fill=(255,90,60,90))
    im=im.filter(ImageFilter.GaussianBlur(2)); return im
def paste(im,img,x,y,scale=1,rot=0):
    s=int(img.width*scale); r=img.resize((s,s),Image.LANCZOS)
    if rot: r=r.rotate(rot,expand=True,resample=Image.BICUBIC)
    im.paste(r,(int(x-r.width/2),int(y-r.height/2)))
def text(im,s,x,y,size,color="white",anchor="mm"):
    ImageDraw.Draw(im).text((x,y),s,font=font(size),fill=color,anchor=anchor,stroke_width=2,stroke_fill=(0,0,0))
def frame(t):
    im=bg(t); d=ImageDraw.Draw(im,'RGBA')
    if t<3: # stack
        text(im,"Your music.",360,150,64,(0,0,0))
        for i in range(5):
            p=ease((t-i*0.35)/0.6); y=1050-p*430+i*18
            paste(im,COVERS[i],360+(i-2)*26,y,0.95,(i-2)*4*p)
    elif t<7: # carousel
        text(im,"Every mood.",360,150,64,(0,0,0))
        off=(t-3)*260
        for i in range(8):
            x=360+i*330-off
            if -220<x<940: paste(im,COVERS[i%12],x,640,0.92,0)
        text(im,"Playlists for you",360,1020,40)
    elif t<12: # now playing zoom
        p=ease((t-7)/0.8); s=0.7+0.45*p
        text(im,"Now Playing",360,150,54,(0,0,0))
        paste(im,COVERS[0],360,560,s,0)
        text(im,"Midnight Drive",360,900,46); text(im,"AURA Waves",360,955,32,(180,180,180))
        # progress + eq
        d.rounded_rectangle([90,1010,630,1022],6,fill=(80,80,80)); d.rounded_rectangle([90,1010,90+540*((t-7)/5),1022],6,fill=(30,215,96))
        for k in range(18):
            h=18+46*abs(math.sin(t*6+k)); d.rounded_rectangle([120+k*27,1160-h,138+k*27,1160],6,fill=(30,215,96))
    elif t<17: # mosaic
        p=ease((t-12)/1.2)
        for r in range(6):
            for c in range(4):
                i=(r*4+c)%12; x=90+c*180; y=330+r*150
                paste(im,COVERS[i],360+(x-360)*p,640+(y-640)*p,0.42*p+0.05,0)
        text(im,"Millions",360,130,76,(0,0,0)); text(im,"of songs",360,215,76,(0,0,0))
    elif t<21: # made for you
        text(im,"Made for you",360,150,60,(0,0,0))
        labels=["Discover Weekly","Daily Mix","Release Radar"]
        for i,l in enumerate(labels):
            p=ease((t-17-i*0.7)/0.6); y=430+i*270
            d.rounded_rectangle([70,y-105,650,y+105],36,fill=PAL[i*2]+(255,))
            if p>0.3: text(im,l,360,y,44,(0,0,0))
    else: # logo
        p=ease((t-21)/0.8)
        d.ellipse([360-130*p,430-130*p,360+130*p,430+130*p],fill=(30,215,96))
        for k,r in enumerate([78,58,38]):
            d.arc([360-r,430-r+18,360+r,430+r+18],200,340,fill=(0,0,0),width=16)
        text(im,"Spotify",360,650,84); text(im,"Music for everyone",360,760,44)
        d.rounded_rectangle([180,860,540,950],45,fill=(30,215,96)); text(im,"Listen free",360,905,40,(0,0,0))
    # grain
    n=np.random.randint(0,14,(H,W,1),dtype=np.uint8)
    arr=np.clip(np.asarray(im).astype(int)+n-7,0,255).astype(np.uint8)
    return Image.fromarray(arr)
# music
SR=44100; N=SR*DUR; audio=np.zeros(N)
def tone(f,start,dur,amp=0.2,kind='sine'):
    s=int(start*SR); e=min(N,s+int(dur*SR)); tt=np.arange(e-s)/SR
    env=np.minimum(1,tt*20)*np.exp(-tt*1.2)
    w=np.sin(2*np.pi*f*tt)+(0.3*np.sin(4*np.pi*f*tt) if kind=='lead' else 0)
    audio[s:e]+=amp*env*w
def kick(start):
    s=int(start*SR); e=min(N,s+int(0.25*SR)); tt=np.arange(e-s)/SR
    audio[s:e]+=0.7*np.exp(-tt*18)*np.sin(2*np.pi*(120-70*tt)*tt)
def noise(start,dur,amp,hp=False):
    s=int(start*SR); e=min(N,s+int(dur*SR)); x=np.random.randn(e-s)
    if hp: x=np.diff(np.concatenate([[0],x]))
    audio[s:e]+=amp*x*np.exp(-np.arange(e-s)/SR*30)
chords=[[220,261.6,329.6],[174.6,220,261.6],[130.8,196,261.6],[196,246.9,293.7]] # Am F C G
roots=[110,87.3,65.4,98]
for bar in range(12): # 2s per bar, 120bpm
    st=bar*2; ch=chords[bar%4]
    for f in ch: tone(f,st,2.0,0.07)
    if bar>=1:
        for b in range(4): tone(roots[bar%4]*(2 if b%2 else 1),st+b*0.5,0.45,0.22)
    if bar>=2:
        for b in range(4): kick(st+b*0.5)
        for b in range(8): noise(st+b*0.25,0.05,0.06,True)
        noise(st+0.5,0.12,0.12); noise(st+1.5,0.12,0.12)
# lead melody now playing 7-12 + drop 12-17
mel=[440,523.3,659.3,523.3,587.3,659.3,783.99,659.3]
for i,f in enumerate(mel): tone(f,7+i*0.6,0.55,0.25,'lead')
for i,f in enumerate(mel): tone(f,12.2+i*0.55,0.5,0.18,'lead')
for tt in [0.4,1.2,2.0,3.1,7.1,12.1,17.2,18.0,18.8,21.1]: noise(tt,0.18,0.10,True) # pops/whoosh
audio=np.clip(audio/np.max(np.abs(audio))*0.89,-1,1)
with wave.open("/tmp/campaign.wav","wb") as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
    wf.writeframes((audio*32767).astype(np.int16).tobytes())
# stills
import os; os.makedirs("/tmp/stills",exist_ok=True)
for tt in [1.5,5,9.5,14.5,19,22.5]: frame(tt).save(f"/tmp/stills/{tt}.png")
proc=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i","/tmp/campaign.wav","-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac","-shortest","/home/hatch/workspace/your_files/best-campaign-ad-v1.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
for i in range(FPS*DUR): proc.stdin.write(frame(i/FPS).tobytes())
proc.stdin.close(); proc.wait(); print("done",proc.returncode)
