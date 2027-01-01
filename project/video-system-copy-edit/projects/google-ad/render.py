import math, subprocess, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS,DUR=720,1280,30,50
BASE=os.path.expanduser("~/workspace/video-system/projects/google-ad")
phone=Image.open(f"{BASE}/media-generation-gemini-phone-0-4b827863-4146-47f3-bb8e-30f61a996c42.webp").convert("RGB")
aurora=Image.open(f"{BASE}/media-generation-alaska-aurora-0-9646fd7e-e18e-4676-85af-25dc6804e0e0.webp").convert("RGB")
FB="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; FR="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def font(s,b=True): return ImageFont.truetype(FB if b else FR,s)
def clamp(x): return max(0,min(1,x))
def ease(x): x=clamp(x); return 1-(1-x)**3
def easeio(x): x=clamp(x); return x*x*(3-2*x)
def seg(t,a,b): return easeio((t-a)/(b-a))
def lerp(a,b,x): return a+(b-a)*x
def cover(img,scale=1.0,cx=0.5,cy=0.5):
    s=max(W/img.width,H/img.height)*scale; nw,nh=int(img.width*s),int(img.height*s)
    im=img.resize((nw,nh),Image.LANCZOS); x=int((nw-W)*cx); y=int((nh-H)*cy)
    return im.crop((x,y,x+W,y+H))
def rounded_mask(w,h,r):
    m=Image.new("L",(w,h),0); ImageDraw.Draw(m).rounded_rectangle([0,0,w-1,h-1],r,fill=255); return m
def paste_card(base,img,box,r=36,alpha=255):
    x,y,w,h=box; im=img.resize((w,h),Image.LANCZOS).convert("RGBA")
    m=rounded_mask(w,h,r).point(lambda v:int(v*alpha/255)); base.paste(im,(x,y),m)
def text(d,xy,s,size,fill=(255,255,255),anchor="mm",bold=True,alpha=255):
    d.text(xy,s,font=font(size,bold),fill=fill+(alpha,),anchor=anchor)
def sparkle(d,cx,cy,r,alpha=255):
    pts=[]
    for i in range(8):
        ang=math.pi/4*i-math.pi/2; rad=r if i%2==0 else r*0.22
        pts.append((cx+math.cos(ang)*rad,cy+math.sin(ang)*rad))
    d.polygon(pts,fill=(150,180,255,alpha))
    d.ellipse([cx-r*0.18,cy-r*0.18,cx+r*0.18,cy+r*0.18],fill=(255,255,255,alpha))
def pill(base,cx,cy,w,h,label,alpha,scale=1.0,fill=(255,255,255),tc=(20,20,30)):
    w=int(w*scale);h=int(h*scale)
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    d.rounded_rectangle([cx-w//2,cy-h//2,cx+w//2,cy+h//2],h//2,fill=fill+(int(alpha),))
    text(d,(cx,cy),label,max(18,int(34*scale)),tc,alpha=int(alpha))
    base.alpha_composite(ov)
def card(base,x,y,w,h,title,sub,alpha,accent):
    if h>20: shadow(base,(x,y,w,h),32,int(alpha*0.5),16,14)
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    d.rounded_rectangle([x,y,x+w,y+h],32,fill=(18,22,38,int(alpha*0.92)),outline=accent+(int(alpha),),width=3)
    d.ellipse([x+28,y+28,x+58,y+58],fill=accent+(int(alpha),))
    text(d,(x+78,y+32),title,32,anchor="lm",alpha=int(alpha))
    text(d,(x+30,y+h-26),sub,23,(200,210,230),anchor="lm",bold=False,alpha=int(alpha))
    base.alpha_composite(ov)

def shadow(base,box,r=32,alpha=140,blur=18,dy=18):
    x,y,w,h=box; ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    d.rounded_rectangle([x,y+dy,x+w,y+h+dy],r,fill=(0,0,0,alpha))
    base.alpha_composite(ov.filter(ImageFilter.GaussianBlur(blur)))
def perspective(img,w,h,tilt=0.06):
    im=img.resize((w,h),Image.LANCZOS).convert("RGBA")
    im=im.rotate(-3,expand=False,resample=Image.BICUBIC)
    grad=Image.new("L",(w,1))
    for x in range(w): grad.putpixel((x,0),int(90+110*x/w))
    grad=grad.resize((w,h))
    black=Image.new("RGBA",(w,h),(0,0,20,70))
    return Image.composite(im,Image.alpha_composite(im,black),grad)
def paste_persp(base,img,cx,cy,w,h,tilt,alpha=255):
    if w<10 or h<10 or alpha<=0: return
    shadow(base,(cx-w//2,cy-h//2,w,h),40,int(alpha*0.55),24,26)
    im=perspective(img,w,h,tilt)
    m=rounded_mask(w,h,40).point(lambda v:int(v*alpha/255))
    base.paste(im,(cx-w//2,cy-h//2),m)
    # floor reflection
    ref=im.transpose(Image.FLIP_TOP_BOTTOM).crop((0,0,w,int(h*0.22)))
    ref.putalpha(ref.split()[3].point(lambda v:int(v*0.18*alpha/255)))
    base.alpha_composite(ref,(cx-w//2,cy+h//2+8))

random.seed(7); stars=[(random.random()*W,random.random()*H,random.random()*2+1,random.random()*6) for _ in range(90)]
def bg(t):
    # dark gradient morphing blue->purple->teal by time
    im=Image.new("RGB",(W,H),(5,6,18)); px=im.load()
    phase=(math.sin(t*0.25)+1)/2
    top=(int(lerp(8,22,phase)),int(lerp(10,8,phase)),int(lerp(34,52,phase)))
    bot=(int(lerp(20,8,phase)),int(lerp(8,28,phase)),int(lerp(44,40,phase)))
    for y in range(H):
        f=y/H; c=tuple(int(lerp(top[i],bot[i],f)) for i in range(3))
        for x in range(0,W,4):
            for dx in range(4): px[x+dx,y]=c
    im=im.convert("RGBA"); d=ImageDraw.Draw(im)
    for x,y,r,p in stars:
        yy=(y-t*12*(r))%H; a=int(90+80*math.sin(t*2+p))
        d.ellipse([x-r,yy-r,x+r,yy+r],fill=(180,200,255,max(20,a)))
    return im
# precompute bg every second and blend? simpler cache 50
bgs=[bg(i) for i in range(DUR+1)]
def frame(t):
    i=int(t); f=t-i; base=Image.blend(bgs[i].convert("RGB"),bgs[min(i+1,DUR)].convert("RGB"),f).convert("RGBA")
    d=ImageDraw.Draw(base)
    # 0-4 slow sparkle
    if t<5:
        p=seg(t,0,3.5); r=lerp(12,95,p)*(1+0.05*math.sin(t*3))
        # rainbow trail
        for k in range(28):
            a=k/28; ang=a*math.pi*1.4-2.2; rr=lerp(10,230,p)*a
            x=360+math.cos(ang)*rr; y=560+math.sin(ang)*rr*0.55
            cols=[(66,133,244),(234,67,53),(251,188,5),(52,168,83)]
            c=cols[k%4]; d.ellipse([x-7,y-7,x+7,y+7],fill=c+(int(200*p*(1-a*0.5)),))
        sparkle(d,360,560,r,int(255*seg(t,0.2,1.5)))
        text(d,(360,760),"Gemini",72,alpha=int(255*seg(t,1.6,3)))
        text(d,(360,830),"by Google",34,(190,200,225),bold=False,alpha=int(255*seg(t,2.2,3.6)))
    # 4-15 phone starter -> features
    if 3.8<t<16:
        p=seg(t,4,5.2); out=1-seg(t,14.2,15.4)
        scale=lerp(0.72,1.02,seg(t,4,9))+0.02*math.sin(t)
        pw=int(520*scale); ph=int(920*scale)
        paste_persp(base,phone,360+int(18*math.sin(t*0.8)),600,pw,ph,0.05+0.03*math.sin(t*0.7),int(255*p*out))
        d=ImageDraw.Draw(base)
        # typing pill
        pp=seg(t,5.2,6.2)*(1-seg(t,9,10))
        if pp>0:
            label="Ask anything"+"."*int((t*2)%4)
            pill(base,360,180,460,84,label,255*pp,0.7+0.3*pp)
        feats=[("Write","drafts in seconds",(66,133,244)),("Plan","trips, step by step",(234,67,53)),("Create","images from words",(251,188,5)),("Summarize","long docs, fast",(52,168,83))]
        for idx,(ttl,sub,acc) in enumerate(feats):
            a=seg(t,9.5+idx*0.9,10.3+idx*0.9)*(1-seg(t,14.2,15))
            if a>0:
                x=70 if idx%2==0 else 370; y=880+(idx//2)*150+int((1-a)*60)
                card(base,x,y,280,120,ttl,sub,255*a,acc)
        if t>8.8: text(d,(360,120),"Write. Plan. Create.",46,alpha=int(255*seg(t,8.8,9.8)*out))
    # 15-29 aurora reveal + trip
    if 14.8<t<30:
        p=seg(t,15,16.5); out=1-seg(t,28.5,29.8)
        img=cover(aurora,lerp(1.25,1.02,seg(t,15,28)),0.5,lerp(0.3,0.48,seg(t,15,28)))
        # expanding rounded mask reveal (starter->ending)
        mask=Image.new("L",(W,H),0); md=ImageDraw.Draw(mask)
        mw,mh=int(lerp(300,W,p)),int(lerp(420,H,p))
        md.rounded_rectangle([360-mw//2,640-mh//2,360+mw//2,640+mh//2],60,fill=int(255*out))
        base.paste(img,(0,0),mask)
        fg=cover(aurora,1.35,0.5,0.92); fg=fg.crop((0,H-360,W,H)).convert("RGBA")
        fg.putalpha(110); base.alpha_composite(fg,(int(-30+30*seg(t,15,28)),H-360))
        d=ImageDraw.Draw(base)
        text(d,(360,150),"Help me imagine Alaska",50,alpha=int(255*seg(t,16,17.2)*out))
        cards=[("Flight","to Fairbanks  ·  Mar 15",(66,133,244)),("Stay","Northern Lights lodge",(52,168,83)),("Plan","7 days, ready",(251,188,5))]
        for idx,(ttl,sub,acc) in enumerate(cards):
            a=seg(t,20+idx*1.4,21+idx*1.4)*(1-seg(t,27.5,28.6))
            if a>0:
                x=int(lerp(-520,80,a)); y=760+idx*145
                card(base,x,y,560,120,ttl,sub,255*a,acc)
        if 17<t<20.5:
            pill(base,360,1080,300,78,"Create  →",255*seg(t,17,18)*(1-seg(t,19.5,20.5)),1)
    # 29-43 circle search + google apps answer (aurora/phone blend)
    if 29<t<44:
        p=seg(t,29.5,31); out=1-seg(t,42.5,43.8)
        img=cover(aurora,1.05,0.5,0.35)
        base.alpha_composite(Image.blend(Image.new("RGBA",(W,H),(0,0,0,0)),img.convert("RGBA"),p*out))
        d=ImageDraw.Draw(base)
        # ring draws
        rp=seg(t,31,34)
        if rp>0:
            d.arc([110,300,610,700],-90,-90+360*rp,fill=(255,255,255,int(255*out)),width=10)
            sparkle(d,560,340,34,int(255*out))
        text(d,(360,170),"Circle to Search",54,alpha=int(255*seg(t,30,31.2)*out))
        a=seg(t,34.5,35.7)*(1-seg(t,36.8,37.8))
        if a>0: card(base,80,int(lerp(1250,860,a)),560,150,"Best spots","Northern Lights  ·  clear skies",255*a,(150,180,255))
        apps=[("Gmail","flight confirmed",(234,67,53)),("Calendar","Mar 15 – 22",(66,133,244)),("Drive","trip plan saved",(52,168,83))]
        for idx,(ttl,sub,acc) in enumerate(apps):
            aa=seg(t,37+idx*1.2,38+idx*1.2)*(1-seg(t,42,43))
            if aa>0: card(base,80,760+idx*0,560,0,ttl,sub,0,acc)  # placeholder no-op
            if aa>0:
                # stacked mini cards bottom
                card(base,60+idx*10,790+idx*105,600,92,ttl,sub,255*aa,acc)
        if t>40: text(d,(360,240),"Your trip is set",44,alpha=int(255*seg(t,40,41)*out))
    # 43-50 ending hero
    if t>42.8:
        p=seg(t,43,44.5)
        paste_persp(base,phone,360,880,int(430*p),int(760*p),0.04,int(150*p))
        d=ImageDraw.Draw(base)
        # Google G morph letters
        cols=[(66,133,244),(234,67,53),(251,188,5),(66,133,244),(52,168,83),(234,67,53)]
        word="Google"; 
        for i,ch in enumerate(word):
            a=seg(t,44+i*0.25,44.8+i*0.25)
            if a>0: text(d,(185+i*58,int(lerp(520,300,a)) ),ch,72,cols[i],alpha=int(255*a))
        text(d,(360,430),"Gemini",84,alpha=int(255*seg(t,45.5,46.8)))
        text(d,(360,520),"Ask anything. Create everything.",36,(220,228,245),bold=False,alpha=int(255*seg(t,46.5,47.8)))
        pp=seg(t,47.5,48.5)
        if pp>0: pill(base,360,650,340,92,"Try Gemini",255*pp,0.7+0.3*pp)
        sparkle(d,360,190,54*(1+0.08*math.sin(t*4)),int(255*p))
    # caption bottom
    caps=[(0,4,"Gemini by Google"),(4,9,"Ask anything"),(9,15,"Write · Plan · Create · Summarize"),(15,20,"Help me imagine Alaska"),(20,29,"Flights · stays · plan — done"),(29,37,"Circle to Search"),(37,43,"Gmail · Calendar · Drive together"),(43,50,"Try Gemini")]
    cap=[c for a,b,c in caps if a<=t<b]
    if cap:
        ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
        d.rounded_rectangle([90,1160,630,1225],32,fill=(0,0,0,150))
        text(d,(360,1192),cap[0],28,bold=False)
        base.alpha_composite(ov)
    vig=Image.new("RGBA",(W,H),(0,0,0,0)); vd=ImageDraw.Draw(vig)
    vd.ellipse([-220,-320,W+220,H+320],outline=(0,0,0,120),width=180)
    base.alpha_composite(vig.filter(ImageFilter.GaussianBlur(90)))
    return base.convert("RGB")

# audio
import wave, struct
SR=44100; N=SR*DUR; audio=[0.0]*N
def add_tone(start,freq,dur,amp,kind="sine"):
    s=int(start*SR)
    for i in range(int(dur*SR)):
        if s+i>=N: break
        tt=i/SR; env=math.exp(-tt*3)*(1-math.exp(-tt*40))
        v=math.sin(2*math.pi*freq*tt)+0.35*math.sin(4*math.pi*freq*tt)+0.12*math.sin(6*math.pi*freq*tt)
        audio[s+i]+=amp*env*v
def pop(start,amp=0.25,f=700):
    s=int(start*SR)
    for i in range(int(0.12*SR)):
        tt=i/SR; audio[s+i]+=amp*math.exp(-tt*35)*math.sin(2*math.pi*(f+900*tt)*tt)
def whoosh(start,dur=0.7,amp=0.16):
    s=int(start*SR); last=0
    for i in range(int(dur*SR)):
        tt=i/SR; env=math.sin(math.pi*tt/dur)**2
        noise=random.uniform(-1,1); last=last*0.82+noise*0.18
        audio[s+i]+=amp*env*last*2
def slide(start): whoosh(start,0.45,0.12); pop(start+0.35,0.15,900)
chords=[(220,261.6,329.6),(174.6,220,261.6),(261.6,329.6,392),(196,246.9,293.7)] # Am F C G
for bar in range(25):
    st=bar*2.0; ch=chords[bar%4]; inten=0.35 if st<4 else 1.0 if st<43 else 0.7
    for f in ch: add_tone(st,f,1.9,0.055*inten)
    add_tone(st,ch[0]/2,1.9,0.09*inten)
    # melody arp
    for k in range(4): add_tone(st+k*0.5,ch[k%3]*2,0.45,0.045*inten)
    if st>=4:
        for beat in range(4):
            s=int((st+beat*0.5)*SR)
            for i in range(int(0.09*SR)):
                tt=i/SR; audio[s+i]+=0.10*inten*math.exp(-tt*30)*math.sin(2*math.pi*(120-400*tt)*tt)
            # hat
            s2=int((st+beat*0.5+0.25)*SR)
            for i in range(int(0.03*SR)):
                audio[s2+i]+=0.025*inten*random.uniform(-1,1)*math.exp(-i/SR*120)
for t in [4,9.5,10.4,11.3,12.2,17,31,34.5,47.5]: pop(t)
for t in [4,15,29.5,43]: whoosh(t)
for t in [20,21.4,22.8,37,38.2,39.4]: slide(t)
mx=max(abs(x) for x in audio); scale=0.82/mx
os.makedirs(os.path.expanduser("~/workspace/your_files"),exist_ok=True)
wav="/tmp/google_ad.wav"
with wave.open(wav,"wb") as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
    wf.writeframes(b"".join(struct.pack("<h",int(max(-1,min(1,x*scale))*32767)) for x in audio))
out=os.path.expanduser("~/workspace/your_files/google-ad-v1.mp4")
proc=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",wav,"-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-preset","medium","-c:a","aac","-b:a","160k","-shortest",out],stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
for fr in range(FPS*DUR):
    proc.stdin.write(frame(fr/FPS).tobytes())
proc.stdin.close(); proc.wait()
print(out, proc.returncode)
# contact sheet
sheet=Image.new("RGB",(W*2,640*3),(0,0,0))
for i,t in enumerate([2,7,12,18,25,33,40,48]):
    pass
times=[2,7,12,18,25,33,40,48]
sheet=Image.new("RGB",(360*4,640*2),(0,0,0))
for i,t in enumerate(times):
    im=frame(t).resize((360,640)); sheet.paste(im,((i%4)*360,(i//4)*640))
sheet.save(f"{BASE}/contact-sheet.jpg",quality=88)
print("sheet done")
