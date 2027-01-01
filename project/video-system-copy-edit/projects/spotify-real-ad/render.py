import json, math, pathlib, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
BASE=pathlib.Path(__file__).parent
assets=json.load(open(BASE/'assets.json'))
covers=[Image.open(a['cover']).convert('RGB') for a in assets]
W,H,FPS,DUR=720,1280,30,26
FB="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def font(s,b=True): return ImageFont.truetype(FB if b else FR,s)
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def pop(x): x=max(0,min(1,x)); return 1+2.7*(x-1)**3+1.7*(x-1)**2 if x<1 else 1
def bg(c1,c2):
    y=np.linspace(0,1,H)[:,None]; x=np.linspace(0,1,W)[None,:]
    t=(y*0.7+x*0.3)
    arr=np.zeros((H,W,3))
    for i in range(3): arr[:,:,i]=c1[i]*(1-t)+c2[i]*t
    rng=np.random.default_rng(7); arr+=rng.normal(0,7,(H,W,1))
    return Image.fromarray(np.clip(arr,0,255).astype('uint8'))
BGS=[bg((45,10,80),(10,90,45)),bg((15,15,18),(70,20,90)),bg((18,18,20),(25,60,40)),bg((10,10,12),(20,80,45)),bg((18,18,18),(18,18,18))]
def rounded(img,size,rad=24):
    img=img.resize((size,size)); m=Image.new('L',(size,size),0); ImageDraw.Draw(m).rounded_rectangle([0,0,size,size],rad,fill=255)
    out=Image.new('RGBA',(size,size),(0,0,0,0)); out.paste(img,(0,0),m); return out
def paste(frame,img,cx,cy,angle=0):
    if angle: img=img.rotate(angle,expand=True,resample=Image.BICUBIC)
    frame.alpha_composite(img,(int(cx-img.width/2),int(cy-img.height/2)))
def text(d,s,cx,y,size,fill=(255,255,255),anchor='ma'):
    d.text((cx,y),s,font=font(size),fill=fill,anchor=anchor,stroke_width=2,stroke_fill=(0,0,0))
def scene(t):
    if t<4: f=BGS[0].convert('RGBA'); d=ImageDraw.Draw(f)
    elif t<9: f=BGS[1].convert('RGBA'); d=ImageDraw.Draw(f)
    elif t<15: f=BGS[2].convert('RGBA'); d=ImageDraw.Draw(f)
    elif t<21: f=BGS[3].convert('RGBA'); d=ImageDraw.Draw(f)
    else: f=BGS[4].convert('RGBA'); d=ImageDraw.Draw(f)
    if t<4:
        text(d,"Hot Hits",360,90,84); text(d,"Pakistan",360,185,84,(30,215,96))
        for i in range(6):
            p=pop((t-i*0.35)/0.6); 
            if p<=0: continue
            size=int(360*p); cx=360+(i-2.5)*55; cy=720+(i%2)*70-40
            paste(f,rounded(covers[i],size),cx,cy,(i-2.5)*6)
        text(d,"Your music.",360,1080,58)
    elif t<9:
        u=(t-4)/5; text(d,"Every mood.",360,110,76)
        for i in range(10):
            cx=360+(i-u*7)*330; cy=620+math.sin(t*2+i)*18
            if -220<cx<940:
                sz=430 if abs(cx-360)<170 else 340
                paste(f,rounded(covers[i],sz),cx,cy)
                if abs(cx-360)<170:
                    text(d,assets[i]['title'][:28],360,900,42); text(d,assets[i]['subtitle'][:36],360,955,30,(200,200,200))
        text(d,"Real songs. Real covers.",360,1080,40,(30,215,96))
    elif t<15:
        u=ease((t-9)/1.2); a=assets[3]  # Alfaaz
        size=int(340+220*u); paste(f,rounded(covers[3],size),360,470)
        text(d,a['title'],360,800,64); text(d,a['subtitle'],360,880,34,(200,200,200))
        # progress + EQ + controls
        d.rounded_rectangle([90,970,630,982],6,fill=(80,80,80)); d.rounded_rectangle([90,970,90+540*((t-9)/6),982],6,fill=(30,215,96))
        for i in range(24):
            h=18+abs(math.sin(t*6+i))*46; x=120+i*20; d.rounded_rectangle([x,1060-h,x+10,1060],4,fill=(30,215,96))
        d.ellipse([310,1100,410,1200],fill=(30,215,96)); d.polygon([(345,1128),(345,1172),(382,1150)],fill=(0,0,0))
        text(d,"Now Playing",360,70,44,(30,215,96))
    elif t<21:
        u=ease((t-15)/2.5); cols=5; cell=int(300-140*u)
        total_w=cols*cell; x0=(W-total_w)//2; y0=int(180+80*u)
        for i in range(20):
            cx=x0+(i%cols)*cell+cell//2; cy=y0+(i//cols)*cell+cell//2
            paste(f,rounded(covers[i],cell-8,12),cx,cy)
        if t>16.2:
            s=int(62*pop((t-16.2)/0.7)); text(d,"Millions",360,930,s); text(d,"of songs",360,930+s+10,s,(30,215,96))
    else:
        # logo
        d.ellipse([235,300,485,550],fill=(30,215,96))
        for i,off in enumerate([0,42,84]):
            d.arc([285,350+off,435,500+off],200,340,fill=(0,0,0),width=20-i*3)
        text(d,"Spotify",360,600,84); text(d,"Music for everyone",360,720,46); text(d,"Listen free",360,790,40,(30,215,96))
        for i in range(6): paste(f,rounded(covers[i+4],130,16),80+i*112,1080)
    return f.convert('RGB')
def frame(t):
    # one continuous flow: seamless zoom-blend transitions, no jump cuts
    bounds=[4,9,15,21]
    base=scene(t)
    for b in bounds:
        if abs(t-b)<0.45:
            a=ease((t-(b-0.45))/0.9)
            before=scene(b-0.46); after=scene(b+0.46)
            # camera push: scale before up, after settles from slight zoom
            def zoom(img,z):
                nw,nh=int(W*z),int(H*z); im=img.resize((nw,nh))
                x=(nw-W)//2; y=(nh-H)//2; return im.crop((x,y,x+W,y+H))
            return Image.blend(zoom(before,1+0.12*a),zoom(after,1.12-0.12*a),a)
    # gentle continuous camera drift
    z=1.02+0.015*math.sin(t*0.7)
    nw,nh=int(W*z),int(H*z); im=base.resize((nw,nh))
    x=(nw-W)//2+int(6*math.sin(t*0.5)); y=(nh-H)//2
    return im.crop((x,y,x+W,y+H))
# audio
SR=44100; N=SR*DUR; audio=np.zeros(N)
chords=[(220,261.63,329.63),(174.61,220,261.63),(261.63,329.63,392),(196,246.94,293.66)]
for bar in range(13):
    ch=chords[bar%4]; start=int(bar*2*SR)
    for fq in ch:
        tt=np.arange(2*SR)/SR; env=np.minimum(1,tt*4)*np.exp(-tt*0.7)
        audio[start:start+2*SR]+=0.08*np.sin(2*np.pi*fq*tt)*env+0.03*np.sin(2*np.pi*fq*2*tt)*env
    # bass eighth notes
    for e in range(8):
        s=start+int(e*0.25*SR); tt=np.arange(int(0.24*SR))/SR
        audio[s:s+len(tt)]+=0.16*np.sin(2*np.pi*ch[0]/2*tt)*np.exp(-tt*6)
    # drums after 4s, full after 15
    if bar>=2:
        for beat in range(8):
            s=start+int(beat*0.25*SR)
            if beat%2==0: # kick
                tt=np.arange(int(0.18*SR))/SR; audio[s:s+len(tt)]+=0.35*np.sin(2*np.pi*(120-60*tt)*tt)*np.exp(-tt*18)
            else: # hat
                rng=np.random.default_rng(bar*10+beat); seg=rng.normal(0,0.06,int(0.05*SR)); audio[s:s+len(seg)]+=seg*np.exp(-np.arange(len(seg))/800)
            if beat in (2,6):
                rng=np.random.default_rng(99+bar); seg=rng.normal(0,0.12,int(0.12*SR)); audio[s:s+len(seg)]+=seg*np.exp(-np.arange(len(seg))/2500)
    # melody from 9s
    if bar>=4:
        scale=[440,523.25,587.33,659.25,783.99,659.25,587.33,523.25]
        for e,fq in enumerate(scale):
            s=start+int(e*0.25*SR); tt=np.arange(int(0.24*SR))/SR
            vol=0.14 if bar<8 else 0.18
            audio[s:s+len(tt)]+=vol*np.sin(2*np.pi*fq*tt)*np.exp(-tt*4)
audio=np.clip(audio,-0.95,0.95)
wav=BASE/'music.wav'
with wave.open(str(wav),'wb') as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((audio*32767).astype('<i2').tobytes())
# render pipe
out=pathlib.Path.home()/'workspace/your_files/spotify-real-ad-v1.mp4'
proc=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',str(wav),'-c:v','libx264','-pix_fmt','yuv420p','-crf','19','-c:a','aac','-b:a','160k','-shortest',str(out)],stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
for i in range(FPS*DUR):
    proc.stdin.write(frame(i/FPS).tobytes())
proc.stdin.close(); proc.wait(); print(out)
for sec in [2,6,12,18,23]:
    frame(sec).save(BASE/f'check-{sec}.jpg')
