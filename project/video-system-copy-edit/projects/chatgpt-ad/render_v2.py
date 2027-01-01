import math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS,DUR=720,1280,30,30
FB="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FM="/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
def f(p,s): return ImageFont.truetype(p,s)
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def rr(d,box,r,fill=None,outline=None,width=1): d.rounded_rectangle(box,r,fill=fill,outline=outline,width=width)
def txt(d,xy,s,font,fill=(255,255,255),anchor="la"): d.text(xy,s,font=font,fill=fill,anchor=anchor)
def wrap(d,s,font,maxw):
    words=s.split(); lines=[]; cur=""
    for w in words:
        t=(cur+" "+w).strip()
        if d.textlength(t,font=font)<=maxw: cur=t
        else: lines.append(cur); cur=w
    if cur: lines.append(cur)
    return lines

# pre-render generated art card
art=Image.new("RGB",(440,300),(20,30,60)); ad=ImageDraw.Draw(art,'RGBA')
for y in range(300):
    ad.line([(0,y),(440,y)],fill=(int(20+60*y/300),int(40+40*y/300),int(90+80*(1-y/300))))
ad.ellipse([300,30,380,110],fill=(255,220,150,255))
for i,(x,h,c) in enumerate([(0,160,(30,60,90)),(90,220,(25,50,80)),(200,180,(35,70,100)),(320,240,(20,45,75))]):
    ad.polygon([(x,300),(x+90,300-h),(x+180,300)],fill=c+(255,))
ad.polygon([(110,300),(220,90),(330,300)],fill=(45,90,120,255))
ad.polygon([(190,140),(220,90),(250,140),(235,150),(220,135),(205,150)],fill=(255,255,255,255))
art=art.filter(ImageFilter.GaussianBlur(0.6))

scenes=[(0,3,"ChatGPT"),(3,6,"ASK ANYTHING"),(6,9,"ANSWERS"),(9,12,"WRITE"),(12,15,"CODE"),(15,18,"SEARCH + SOURCES"),(18,21,"CREATE IMAGES"),(21,24,"TALK"),(24,27,"ANALYZE DATA"),(27,30,"")]
def frame(t):
    img=Image.new("RGB",(W,H),(247,247,245)); d=ImageDraw.Draw(img,'RGBA')
    # subtle vignette glow
    for r in range(420,0,-40):
        d.ellipse([360-r,640-r,360+r,640+r],fill=(16,163,127,4))
    si=[i for i,(a,b,_) in enumerate(scenes) if a<=t<b][0]
    a,b,call=scenes[si]; p=(t-a)/(b-a)
    # callout slides in from left, stable
    if call and si>0:
        x=-500+560*ease(min(1,p*3)); txt(d,(x,78),call,f(FB,44 if len(call)<14 else 36),(20,20,20))
        d.rectangle([x,140,x+70,146],fill=(16,163,127))
    if si==9: # end card
        al=ease(p*2)
        txt(d,(360,470),"ChatGPT",f(FB,76),(20,20,20),"ma")
        txt(d,(360,580),"Ask anything.",f(FR,40),(60,60,60),"ma")
        txt(d,(360,635),"Create everything.",f(FR,40),(16,200,160),"ma")
        chips=["Write","Code","Search","Images","Voice","Data"]
        for i,c in enumerate(chips):
            cx=150+(i%3)*210; cy=760+(i//3)*80
            rr(d,[cx-85,cy-28,cx+85,cy+28],28,fill=(255,255,255),outline=(210,210,205))
            txt(d,(cx,cy),c,f(FR,24),(30,30,30),"mm")
        return img
    # phone continuous, slight rise at start then stable
    py=int(210-40*ease(min(1,t/1.2))) if si==0 else 170
    px=110; pw=500; ph=880
    rr(d,[px-6,py-6,px+pw+6,py+ph+6],48,fill=(30,30,32))
    rr(d,[px,py,px+pw,py+ph],44,fill=(255,255,255))
    # header
    txt(d,(px+36,py+34),"ChatGPT",f(FB,30),(20,20,20)); txt(d,(px+pw-36,py+34),"+",f(FR,36),(90,90,90),"ra")
    d.line([(px+24,py+92),(px+pw-24,py+92)],fill=(230,230,226),width=2)
    cx0=px+36; cw=pw-72; y=py+130
    def bubble(s,yy,user=False):
        font=f(FR,25); lines=wrap(d,s,font,(cw-70-44) if user else cw-10); hh=len(lines)*34+30
        if user: rr(d,[px+pw-36-(cw-70),yy,px+pw-36,yy+hh],24,fill=(244,244,244))
        for i,l in enumerate(lines): txt(d,((px+pw-36-(cw-70)+22) if user else cx0,yy+16+i*34),l,font,(25,25,25))
        return yy+hh+22
    def card(yy,hh=300):
        rr(d,[cx0,yy,cx0+cw,yy+hh],22,fill=(249,249,247),outline=(225,225,220),width=2); return yy
    if si==0:
        txt(d,(360,py+300),"What can I help",f(FR,42),(25,25,25),"ma")
        txt(d,(360,py+355),"with?",f(FR,42),(25,25,25),"ma")
        chips=["Write an email","Explain simply","Plan my day","Create an image"]
        for i,c in enumerate(chips):
            yy=py+470+i*72; rr(d,[cx0,yy,cx0+cw,yy+56],28,outline=(220,220,215),width=2)
            txt(d,(cx0+26,yy+28),c,f(FR,24),(70,70,70),"lm")
    elif si==1:
        s="Plan a 3-day trip to Lahore"; n=int(len(s)*ease(p*1.15))
        y=bubble(s[:n]+("|" if int(t*2)%2 else ""),y,True)
        txt(d,(cx0,y+20),"Thinking…",f(FR,24),(130,130,130))
    elif si==2:
        y=bubble("Plan a 3-day trip to Lahore",y,True)
        items=["Day 1 — Old city & food street","Day 2 — Museum & gardens","Day 3 — Shopping & sunset"]
        for i,it in enumerate(items):
            if p>i/3.2:
                d.ellipse([cx0,y+4,cx0+30,y+34],fill=(16,163,127)); txt(d,(cx0+15,y+19),"✓",f(FB,20),(255,255,255),"mm")
                txt(d,(cx0+46,y+2),it,f(FR,24),(25,25,25)); y+=58
    elif si==3:
        y=bubble("Write a polite follow-up email",y,True); card(y,360)
        txt(d,(cx0+24,y+22),"Subject: Following up",f(FB,25),(25,25,25)); 
        lines=["Hello,", "I hope you are well. I wanted","to follow up on my application","and share my portfolio.", "", "Thank you for your time."]
        for i,l in enumerate(lines):
            if p>i/7: txt(d,(cx0+24,y+80+i*40),l,f(FR,24),(55,55,55))
    elif si==4:
        y=bubble("Write Python to sort names",y,True); card(y,340); rr(d,[cx0,y,cx0+cw,y+340],22,fill=(24,24,27))
        code=["names = ['Ali','Sara','Zain']","names.sort()","for n in names:","    print(n)","","# Ali, Sara, Zain  ✓"]
        cols=[(150,220,255),(255,200,130),(150,220,255),(240,240,240),(240,240,240),(120,230,170)]
        for i,l in enumerate(code):
            if p>i/7: txt(d,(cx0+24,y+26+i*46),l,f(FM,23),cols[i])
    elif si==5:
        y=bubble("Latest news with sources?",y,True)
        src=[("Reuters","Top story today"),("BBC News","World update"),("Dawn","Pakistan headline")]
        for i,(n,s) in enumerate(src):
            yy=y+i*118; off=int((1-ease(max(0,p*3-i*0.5)))*420)
            rr(d,[cx0+off,yy,cx0+cw+off,yy+96],20,fill=(249,249,247),outline=(225,225,220),width=2)
            d.ellipse([cx0+22+off,yy+22,cx0+74+off,yy+74],fill=(16,163,127)); txt(d,(cx0+48+off,yy+48),n[0],f(FB,26),(255,255,255),"mm")
            txt(d,(cx0+94+off,yy+18),n,f(FB,25),(25,25,25)); txt(d,(cx0+94+off,yy+52),s,f(FR,22),(120,120,120))
    elif si==6:
        y=bubble("Create a mountain sunrise",y,True)
        reveal=int(cw*ease(p*1.4))
        crop=art.resize((cw,300)).crop((0,0,max(1,reveal),300))
        img.paste(crop,(cx0,y)); d=ImageDraw.Draw(img,'RGBA')
        rr(d,[cx0,y,cx0+cw,y+300],22,outline=(220,220,215),width=2)
        txt(d,(cx0,y+322),"Image created",f(FR,23),(120,120,120))
    elif si==7:
        txt(d,(360,py+260),"Listening…",f(FR,34),(25,25,25),"ma")
        for i in range(24):
            h=30+90*abs(math.sin(t*4+i*0.7))*(0.5+0.5*math.sin(i))
            x=px+70+i*15; d.rounded_rectangle([x,py+470-h/2,x+8,py+470+h/2],4,fill=(16,200,160))
        y=bubble("“Explain it like I'm five”",py+580,True)
    elif si==8:
        y=bubble("Analyze this sales file",y,True)
        rr(d,[cx0,y,cx0+250,y+52],16,fill=(244,244,244)); txt(d,(cx0+22,y+26),"sales.csv",f(FR,24),(25,25,25),"lm"); y+=84
        vals=[0.45,0.7,0.55,0.95]
        for i,v in enumerate(vals):
            hh=int(260*v*ease(max(0,p*2.2-i*0.25))); x=cx0+30+i*105
            rr(d,[x,y+280-hh,x+64,y+280],10,fill=(16,163,127) if i==3 else (190,190,185))
        txt(d,(cx0,y+300),"Sales up 38% this month",f(FB,25),(25,25,25))
    # input bar always
    iy=py+ph-96; rr(d,[px+24,iy,px+pw-24,iy+64],32,fill=(244,244,244))
    txt(d,(px+52,iy+32),"Ask anything",f(FR,24),(140,140,140),"lm")
    d.ellipse([px+pw-92,iy+10,px+pw-48,iy+54],fill=(20,20,20)); txt(d,(px+pw-70,iy+32),"↑",f(FB,26),(255,255,255),"mm")
    return img

# audio: chords Am F C G, bass, drums, melody, pops/typing
sr=44100; N=sr*DUR; au=np.zeros(N)
def tone(freq,start,dur,vol=0.12,kind='sine'):
    i0=int(start*sr); i1=min(N,int((start+dur)*sr)); tt=np.arange(i1-i0)/sr
    env=np.minimum(1,tt*20)*np.exp(-tt*1.2)
    w=np.sin(2*np.pi*freq*tt)+0.3*np.sin(4*np.pi*freq*tt)
    au[i0:i1]+=vol*w*env
def noise(start,dur,vol,lp=0.2):
    i0=int(start*sr); i1=min(N,int((start+dur)*sr)); x=np.random.randn(i1-i0)
    y=np.convolve(x,np.ones(20)/20,mode='same'); au[i0:i1]+=vol*y*np.exp(-np.arange(i1-i0)/sr*30)
chords=[[220,261.6,329.6],[174.6,220,261.6],[261.6,329.6,392],[196,246.9,293.7]]
for bar in range(15):
    ch=chords[bar%4]; st=bar*2
    for fr in ch: tone(fr,st,2.0,0.045)
    tone(ch[0]/2,st,1.8,0.10); tone(ch[0]/2,st+1,0.9,0.07)
    if bar>=2:
        for beat in range(4):
            tone(55,st+beat*0.5,0.18,0.16)  # kick-ish
            noise(st+beat*0.5+0.25,0.05,0.05)
        noise(st+0.5,0.12,0.08); noise(st+1.5,0.12,0.08)
    mel=[440,523.2,659.2,587.3,523.2,440]
    for i,m in enumerate(mel):
        if bar>=3: tone(m*(1 if bar%2==0 else 0.89),st+i*0.33,0.32,0.05)
for s in range(3,30,3): noise(s,0.25,0.06)  # whoosh-ish transitions
for i in range(28): noise(3.2+i*0.09,0.03,0.10)  # typing
for s in [6.3,7.1,7.9,14.6,15.4,16.1,16.8,24.5,27.2]: tone(880,s,0.12,0.08)
au=np.clip(au,-0.9,0.9); au=au/max(1e-6,np.max(np.abs(au)))*0.62
pcm=(au*32767).astype(np.int16)
open('/tmp/cg_audio.raw','wb').write(pcm.tobytes())

proc=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-f','s16le','-ar',str(sr),'-ac','1','-i','/tmp/cg_audio.raw','-c:v','libx264','-pix_fmt','yuv420p','-crf','19','-c:a','aac','-b:a','160k','-shortest','/home/hatch/workspace/your_files/chatgpt-ad-v2.mp4'],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
for i in range(FPS*DUR):
    im=frame(i/FPS)
    if i in (60,150,240,330,420,510,600,690,780,870): im.save(f'/tmp/cg_still_{i//30}.png')
    proc.stdin.write(im.tobytes())
proc.stdin.close(); proc.wait(); print('done',proc.returncode)
