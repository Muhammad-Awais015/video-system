import math, subprocess, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W,H,FPS,DUR=720,1280,30,60
FR="/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
FB="/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
def font(s,b=False): return ImageFont.truetype(FB if b else FR,s)
def clamp(x): return max(0,min(1,x))
def ease(x): x=clamp(x); return 1-(1-x)**3
def eio(x): x=clamp(x); return x*x*(3-2*x)
def seg(t,a,b): return clamp((t-a)/(b-a))
def lerp(a,b,x): return a+(b-a)*x
def mix(c1,c2,x): return tuple(int(lerp(c1[i],c2[i],x)) for i in range(3))
BLUE=(66,133,244); RED=(234,67,53); YEL=(251,188,5); GRN=(52,168,83)
COLS=[BLUE,RED,YEL,GRN,(155,114,203),(255,122,89)]

def text(d,xy,s,f,fill=(255,255,255),anchor="mm"):
    d.text(xy,s,font=f,fill=fill,anchor=anchor)
def rrect(d,box,r,fill=None,outline=None,width=1):
    d.rounded_rectangle(box,radius=r,fill=fill,outline=outline,width=width)
def sparkle(d,cx,cy,r,col=(255,255,255)):
    pts=[]
    for i in range(8):
        ang=math.pi/4*i-math.pi/2
        rad=r if i%2==0 else r*0.18
        pts.append((cx+rad*math.cos(ang),cy+rad*math.sin(ang)))
    d.polygon(pts,fill=col)
def grad_bg(top,bottom):
    a=np.zeros((H,W,3),dtype=np.uint8)
    for y in range(H):
        a[y,:]=mix(top,bottom,y/H)
    return Image.fromarray(a)
BG_BLACK=grad_bg((5,5,12),(12,10,28))
BG_WHITE=grad_bg((248,249,255),(232,238,255))
BG_PASTEL=grad_bg((255,244,230),(220,235,255))

def pill(d,cx,cy,w,h,label,fill=(255,255,255),tc=(30,30,40),fs=34):
    rrect(d,[cx-w/2,cy-h/2,cx+w/2,cy+h/2],h//2,fill=fill)
    text(d,(cx,cy),label,font(fs,True),tc)

def card(d,cx,cy,w,h,title,sub,accent):
    rrect(d,[cx-w/2,cy-h/2,cx+w/2,cy+h/2],28,fill=(255,255,255))
    d.ellipse([cx-w/2+24,cy-34,cx-w/2+92,cy+34],fill=accent)
    text(d,(cx-w/2+58,cy),title[0],font(34,True),(255,255,255))
    text(d,(cx-w/2+112,cy-24),title,font(30,True),(25,25,35),"lm")
    text(d,(cx-w/2+112,cy+24),sub,font(24),(110,115,130),"lm")

def frame(t):
    # background crossfade zones
    if t<23: img=BG_BLACK.copy()
    elif t<31: img=Image.blend(BG_BLACK,BG_PASTEL,ease(seg(t,23,25)))
    elif t<53: img=BG_WHITE.copy() if t>32 else Image.blend(BG_PASTEL,BG_WHITE,ease(seg(t,31,33)))
    else: img=Image.blend(BG_WHITE,BG_BLACK,ease(seg(t,53,55)))
    d=ImageDraw.Draw(img,'RGBA')
    cx,cy=W//2,H//2
    # ambient dots parallax always subtle
    for i in range(40):
        x=(i*173+ t*12*(1+i%3))%W; y=(i*291+math.sin(t+i)*10)%H
        d.ellipse([x,y,x+4,y+4],fill=(255,255,255,50 if t<23 or t>53 else 0))
    if t<5: # slow start
        p=ease(seg(t,0.5,4.5)); r=lerp(6,90,p)
        for k,col in enumerate(COLS[:4]):
            sparkle(d,cx,cy-80,r*(1-k*0.12),col+(int(70*p),))
        sparkle(d,cx,cy-80,r*0.55,(255,255,255,int(255*p)))
        if t>2.5: text(d,(cx,cy+70),"Gemini",font(64,True),(255,255,255,int(255*seg(t,2.5,4))))
        if t>3.8: text(d,(cx,cy+140),"by Google",font(30),(180,190,220,int(255*seg(t,3.8,5))))
    elif t<10: # trail -> Ask anything
        p=ease(seg(t,5,7))
        for i in range(60):
            x=lerp(60,cx+220,i/60); y=cy-180+math.sin(i/6+t*3)*40*(1-p)
            col=COLS[i%4]; rr=lerp(14,4,i/60)
            d.ellipse([x-rr,y-rr,x+rr,y+rr],fill=col+(200,))
        w=lerp(120,560,ease(seg(t,6.5,8.5)))
        pill(d,cx,cy,w,96,"",fill=(28,28,42))
        sparkle(d,cx-w/2+52,cy,26,(155,180,255))
        typed="Ask anything"[:int(12*seg(t,7.5,9.5))]
        text(d,(cx-w/2+100,cy),typed,font(38),(255,255,255),"lm")
        if t>8.8: text(d,(cx,cy+150),"Type. Talk. Create.",font(34,True),(200,210,255))
    elif t<16: # color sweep + icon field
        p=ease(seg(t,10,12))
        for i,col in enumerate(COLS):
            x=lerp(-300,W+100,p)-i*90
            d.polygon([(x,0),(x+220,0),(x-80,H),(x-300,H)],fill=col+(90,))
        icons=["G","M","P","D","C","Y","S","H","K","A","N","W"]
        for i,ic in enumerate(icons):
            col_i=i%4; row=i//4
            x=110+col_i*170+math.sin(t*1.2+i)*14 - seg(t,10,16)*60
            y=380+row*230+math.cos(t+i)*16
            s=ease(seg(t,11+i*0.25,12+i*0.25))
            if s<=0: continue
            r=62*s
            d.ellipse([x-r,y-r,x+r,y+r],fill=COLS[i%6]+(235,))
            text(d,(x,y),ic,font(int(44*s),True),(255,255,255))
        text(d,(cx,210),"Everything Google,",font(52,True))
        text(d,(cx,275),"working together",font(52,True),(170,200,255))
    elif t<23: # floating UI
        sparkle(d,cx,cy-40,110+math.sin(t*2)*10,(170,190,255))
        sparkle(d,cx,cy-40,60,(255,255,255))
        labels=[("Templates",150,380),("Generate",570,430),("Find",150,760),("Entrance",570,800),("Create",cx,930)]
        for i,(lab,x,y) in enumerate(labels):
            p=ease(seg(t,16.5+i*0.7,17.5+i*0.7)); yy=y+math.sin(t*1.5+i*2)*16
            if p>0: pill(d,x,lerp(yy+80,yy,p),240*p+1,72,lab if p>0.6 else "",fill=(32,38,70),tc=(220,230,255),fs=30)
        text(d,(cx,220),"One spark.",font(56,True))
        text(d,(cx,285),"Endless ideas.",font(56,True),(170,200,255))
    elif t<31: # Alaska
        text(d,(cx,250),"Help me imagine",font(54,True),(30,30,50))
        text(d,(cx,320),"Alaska",font(84,True),(90,60,180))
        # dot wave
        for ix in range(24):
            for iy in range(6):
                x=40+ix*28; y=470+iy*28+math.sin(ix/3+t*2)*18
                d.ellipse([x,y,x+10,y+10],fill=(140,90,220,180))
        p=ease(seg(t,26,29))
        if p>0:
            # mountain card reveal
            x0,y0,x1,y1=90,700,630,1080
            rrect(d,[x0,y0,x1,lerp(y0,y1,p)],36,fill=(180,215,255))
            if p>0.4:
                d.polygon([(x0,y1),(260,760),(420,y1)],fill=(70,100,160))
                d.polygon([(300,y1),(470,720),(x1,y1)],fill=(50,80,140))
                d.polygon([(430,780),(470,720),(515,780),(485,760),(460,785)],fill=(255,255,255))
                d.ellipse([520,730,580,790],fill=YEL)
            pill(d,cx,1130,220,68,"Create",fill=BLUE,tc=(255,255,255),fs=30)
    elif t<39: # dots -> phone + cards
        p=ease(seg(t,31,34))
        for i in range(18):
            x=lerp(60+i*36,cx, p); y=lerp(300+math.sin(i+t*3)*60,cy-260,p)
            d.ellipse([x-8,y-8,x+8,y+8],fill=(0,180,190))
        # phone
        pw,ph=340,620; px,py=cx,cy-60
        rrect(d,[px-pw/2,py-ph/2,px+pw/2,py+ph/2],44,fill=(20,20,30))
        rrect(d,[px-pw/2+14,py-ph/2+14,px+pw/2-14,py+ph/2-14],34,fill=(245,248,255))
        sparkle(d,px,py-190,44,(120,140,255))
        text(d,(px,py-110),"Ask Gemini",font(36,True),(30,30,50))
        pill(d,px,py+230,260,64,"Ask anything",fill=(225,232,255),tc=(60,70,120),fs=26)
        cards=[("Flight","to Fairbanks · FAI",BLUE,36.5),("Stay","Reserve your cabin",GRN,37.3),("Plan","3-day itinerary",RED,38.1)]
        for i,(ti,su,ac,st) in enumerate(cards):
            q=ease(seg(t,st,st+1))
            if q>0:
                x=lerp(W+260,cx,q); y=880+i*0  # stacked slide, offset
                card(d,x,860+i*8,520,110,ti,su,ac)
        text(d,(cx,190),"It plans the trip",font(50,True),(30,30,50))
    elif t<47: # Hi Jordan + aurora + circle search
        text(d,(cx,230),"Hi Jordan",font(72,True),(30,30,50))
        # waveform -> prompt
        for i in range(28):
            x=90+i*20; h=20+abs(math.sin(i/2+t*4))*70
            d.rounded_rectangle([x,360-h/2,x+10,360+h/2],5,fill=COLS[i%4])
        text(d,(cx,470),"“Best spots for Northern Lights?”",font(34,True),(70,70,100))
        p=ease(seg(t,42,44.5))
        if p>0:
            x0,y0,x1,y1=70,560,650,1010
            # aurora card
            for yy in range(y0,y1,4):
                col=mix((10,20,60),(30,120,110),(yy-y0)/(y1-y0))
                d.line([(x0,yy),(x1,yy)],fill=col,width=4)
            for i in range(70):
                x=x0+(i*97)%(x1-x0); y=y0+(i*61)%260
                d.ellipse([x,y,x+3,y+3],fill=(255,255,255))
            for k in range(3):
                pts=[(x0+i*20,650+k*50+math.sin(i/4+t+k)*40) for i in range(30)]
                d.line(pts,fill=[(80,255,180),(120,200,255),(200,120,255)][k],width=10)
            d.polygon([(x0,y1),(220,860),(380,y1)],fill=(15,25,50))
            d.polygon([(320,y1),(500,830),(x1,y1)],fill=(10,20,45))
            # circle to search ring
            q=seg(t,44,46)
            if q>0:
                d.arc([cx-190,600,cx+190,960],-90,-90+360*q,fill=(255,255,255),width=8)
                pill(d,cx,1060,360,66,"Circle to Search",fill=(255,255,255),tc=(30,30,50),fs=28)
    elif t<53: # Gmail Calendar answer
        text(d,(cx,230),"“When is my flight?”",font(48,True),(30,30,50))
        items=[("Gmail","Flight to Fairbanks confirmed",RED,47.5),("Calendar","March 15 – 22 · Alaska trip",BLUE,48.5),("Drive","Itinerary & bookings saved",YEL,49.5)]
        for i,(ti,su,ac,st) in enumerate(items):
            q=ease(seg(t,st,st+1.2))
            if q>0: card(d,lerp(-300,cx,q),430+i*170,560,130,ti,su,ac)
        if t>50.5:
            pill(d,cx,1010,600,96,"Your trip is set · Mar 15–22",fill=(30,30,50),tc=(255,255,255),fs=32)
    else: # icon morph to G
        icons=[("M",BLUE),("G",RED),("P",(155,114,203)),("C",BLUE),("D",GRN),("H",RED),("K",YEL)]
        idx=min(6,int((t-53)/0.75)); frac=((t-53)/0.75)%1
        ic,col=icons[idx]
        s=1+math.sin(frac*math.pi)*0.25
        r=120*s
        d.ellipse([cx-r,cy-160-r,cx+r,cy-160+r],fill=col)
        text(d,(cx,cy-160),ic,font(110,True),(255,255,255))
        if t>58:
            p=ease(seg(t,58,59))
            # G
            d.ellipse([cx-110,cy-270,cx+110,cy-50],fill=(255,255,255))
            text(d,(cx,cy-160),"G",font(150,True),BLUE)
            text(d,(cx,cy+60),"Gemini",font(72,True),(255,255,255,int(255*p)))
            text(d,(cx,cy+140),"Ask anything. Create everything.",font(34),(190,200,230,int(255*p)))
    # caption bottom small
    caps=[(0,"Gemini by Google"),(5,"Ask anything"),(10,"Google apps, together"),(16,"Create with a spark"),(23,"Imagine Alaska"),(31,"Plan the whole trip"),(39,"Circle to Search"),(47,"Answers from your apps"),(53,"Gemini")]
    cap=[c for a,c in caps if t>=a][-1]
    d.rounded_rectangle([cx-190,H-92,cx+190,H-38],27,fill=(0,0,0,140))
    text(d,(cx,H-65),cap,font(26),(255,255,255))
    return img

# music
sr=44100; dur=DUR; tt=np.arange(sr*dur)/sr
audio=np.zeros_like(tt)
chords=[(261.6,329.6,392),(220,261.6,329.6),(174.6,220,261.6),(196,246.9,293.7)]
for bar in range(30):
    st=bar*2; inten=0.35+0.65*min(1,bar/8) if bar<25 else 0.8
    ch=chords[bar%4]
    m=(tt>=st)&(tt<st+2); lt=tt[m]-st
    for f in ch: audio[m]+=0.06*inten*np.sin(2*np.pi*f*lt)*np.exp(-lt*0.7)
    audio[m]+=0.12*inten*np.sin(2*np.pi*ch[0]/2*lt)*np.exp(-lt*2)
    for beat in range(4):
        bm=(tt>=st+beat*0.5)&(tt<st+beat*0.5+0.12); bt=tt[bm]-(st+beat*0.5)
        audio[bm]+=0.10*inten*np.sin(2*np.pi*90*bt)*np.exp(-bt*25)
    # sparkle arp
    for n in range(8):
        nm=(tt>=st+n*0.25)&(tt<st+n*0.25+0.2); nt=tt[nm]-(st+n*0.25)
        audio[nm]+=0.035*inten*np.sin(2*np.pi*ch[n%3]*2*nt)*np.exp(-nt*8)
audio=np.clip(audio*2.6,-0.92,0.92)
import wave,struct
os.makedirs("/tmp/qb",exist_ok=True)
with wave.open("/tmp/qb/music.wav","wb") as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
    wf.writeframes((audio*32767).astype(np.int16).tobytes())

proc=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i","/tmp/qb/music.wav","-c:v","libx264","-pix_fmt","yuv420p","-crf","19","-c:a","aac","-shortest","/home/hatch/workspace/your_files/quality-bar-demo-v2.mp4"],stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
for i in range(FPS*DUR):
    proc.stdin.write(frame(i/FPS).tobytes())
proc.stdin.close(); proc.wait()
print("done",proc.returncode)
# contact sheet
sheet=Image.new("RGB",(720*3,1280//2*3),(0,0,0))
for i,tt2 in enumerate([2,7,13,19,27,35,43,50,58]):
    im=frame(tt2).resize((720,640))
    sheet.paste(im,((i%3)*720,(i//3)*640))
sheet.save("/tmp/qb/contact.jpg",quality=85)
print("sheet")
