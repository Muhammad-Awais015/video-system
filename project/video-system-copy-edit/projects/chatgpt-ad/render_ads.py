#!/usr/bin/env python3
import math, os, subprocess, sys
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W,H,FPS,DUR=720,1280,30,30.0
FB="/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
FR="/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
def font(s,b=True): return ImageFont.truetype(FB if b else FR,int(s))
def clamp(x,a=0,b=1): return max(a,min(b,x))
def ease(x): x=clamp(x); return 1-(1-x)**3
def back(x):
 x=clamp(x); s=1.7; return 1+(s+1)*(x-1)**3+s*(x-1)**2
def lerp(a,b,x): return a+(b-a)*x
def rr(d,box,r,fill=None,outline=None,width=1): d.rounded_rectangle(box,radius=r,fill=fill,outline=outline,width=width)
def text(d,xy,s,size,fill=(255,255,255),bold=True,anchor="la",spacing=6):
 d.multiline_text(xy,s,font=font(size,bold),fill=fill,anchor=anchor,spacing=spacing)
def wrap(s,n):
 words=s.split(); lines=[]; cur=""
 for w in words:
  if len(cur)+len(w)+1>n: lines.append(cur); cur=w
  else: cur=(cur+" "+w).strip()
 if cur: lines.append(cur)
 return "\n".join(lines)
@lru_cache(maxsize=8)
def grad(top,bottom):
 a=np.array(top,float); b=np.array(bottom,float)
 arr=np.linspace(0,1,H)[:,None,None]*(b-a)+a
 return Image.fromarray(np.repeat(arr,W,axis=1).astype('uint8'))
def glow_circle(img,cx,cy,r,color,alpha=90):
 ov=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
 d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=color+(alpha,))
 ov=ov.filter(ImageFilter.GaussianBlur(60)); img.alpha_composite(ov)
def paste_scaled(base,layer,cx,cy,scale,alpha=255):
 if scale<=0.01: return
 nw,nh=max(1,int(layer.width*scale)),max(1,int(layer.height*scale))
 im=layer.resize((nw,nh),Image.LANCZOS)
 if alpha<255:
  a=im.getchannel('A').point(lambda v:int(v*alpha/255)); im.putalpha(a)
 base.alpha_composite(im,(int(cx-nw/2),int(cy-nh/2)))
def big_word(base,word,t0,t, y=150,color=(255,255,255),accent=(16,163,127),size=64):
 p=clamp((t-t0)/0.45)
 if p<=0: return
 layer=Image.new('RGBA',(W,180),(0,0,0,0)); d=ImageDraw.Draw(layer)
 # measure approx, shrink if long
 sz=size
 while sz>30 and d.textlength(word,font=font(sz))>640: sz-=4
 text(d,(360,72),word,sz,color,True,"mm")
 rr(d,[330,132,390,140],4,fill=accent+(255,))
 paste_scaled(base,layer,360,y,0.7+0.3*back(p),int(255*ease(p)))
def phone(base,x=70,y=250,w=580,h=850,fill=(250,250,248)):
 d=ImageDraw.Draw(base)
 rr(d,[x-8,y-8,x+w+8,y+h+8],52,fill=(20,20,24,255))
 rr(d,[x,y,x+w,y+h],46,fill=fill+(255,))
 rr(d,[x+w/2-70,y+14,x+w/2+70,y+34],10,fill=(20,20,24,255))
 return x,y,w,h
def chip(d,x,y,s,fill,fg=(255,255,255),size=24):
 w=d.textlength(s,font=font(size))+36
 rr(d,[x,y,x+w,y+48],24,fill=fill); text(d,(x+w/2,y+24),s,size,fg,True,"mm"); return w
@lru_cache(maxsize=128)
def cover(size,c1,c2,label,seed=0):
 im=Image.new('RGBA',(size,size),(0,0,0,255)); a=np.zeros((size,size,3),float)
 for i in range(size):
  f=i/size; a[i,:,:]=np.array(c1)*(1-f)+np.array(c2)*f
 im=Image.fromarray(a.astype('uint8')).convert('RGBA'); d=ImageDraw.Draw(im)
 # abstract shapes deterministic
 for i in range(5):
  cx=(seed*97+i*83)%size; cy=(seed*61+i*71)%size; r=size*(0.14+0.05*((i+seed)%3))
  d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(255,255,255,55))
 for i in range(6):
  yy=size*0.55+i*size*0.09; d.line([(0,yy),(size,yy-size*0.25)],fill=(255,255,255,45),width=max(3,size//45))
 d.ellipse([size*0.58,size*0.12,size*0.92,size*0.46],fill=(255,255,255,80))
 text(d,(18,size-42),label,24,(255,255,255),True,"la")
 return im

# ---------- CHATGPT ----------
def chat_frame(t):
 img=grad((7,18,16),(13,42,36)).convert('RGBA')
 glow_circle(img,600,180,260,(16,163,127),70); glow_circle(img,80,1050,300,(30,120,200),45)
 d=ImageDraw.Draw(img)
 # feature word mapping
 feats=[(5.5,"ANSWERS"),(8.5,"WRITE"),(11.7,"CODE"),(14.9,"SEARCH + SOURCES"),(18.1,"CREATE IMAGES"),(21.3,"TALK"),(24.5,"ANALYZE DATA")]
 if t<2.5: big_word(img,"ChatGPT",0.1,t,130,size=72)
 else:
  cur=[f for f in feats if t>=f[0]]
  if cur and t<27.7: big_word(img,cur[-1][1],cur[-1][0],t,130,size=58)
 if t>=27.7:
  # end card
  p=ease((t-27.7)/0.6)
  # logo knot-like: overlapping rounded petals
  cx,cy=360,430
  for i in range(6):
   ang=i*math.pi/3 + t*0.15; x=cx+math.cos(ang)*52*p; y=cy+math.sin(ang)*52*p
   d.ellipse([x-58,y-58,x+58,y+58],outline=(255,255,255,255),width=13)
  text(d,(360,620),"ChatGPT",76,(255,255,255),True,"mm")
  text(d,(360,720),"Ask anything.\nCreate everything.",44,(190,240,220),True,"mm")
  labels=["Write","Code","Search","Images","Voice","Data"]
  for i,s in enumerate(labels):
   pp=clamp((t-28.0-i*0.12)/0.4); x=95+(i%3)*190; y=880+(i//3)*80
   if pp>0: chip(d,x,y-20*back(pp),s,(16,163,127,255),size=23)
  return img.convert('RGB')
 x,y,w,h=phone(img,70,250,580,850,(252,252,250)); d=ImageDraw.Draw(img)
 text(d,(105,300),"≡",30,(30,30,30),True,"la"); text(d,(360,300),"ChatGPT  ▾",28,(25,25,25),True,"mm"); text(d,(610,300),"+",28,(30,30,30),True,"ra")
 # content per beat, slide offset
 def slide(t0): return int((1-ease((t-t0)/0.5))*620)
 if t<5.5:
  text(d,(360,470),"What can I\nhelp with?",52,(20,20,20),True,"mm")
  chips=["Write an email","Explain simply","Plan my week","Create image"]
  for i,s in enumerate(chips):
   p=clamp((t-0.5-i*0.25)/0.4)
   if p>0: chip(d,120+(i%2)*270,620+(i//2)*75-int(20*back(p)),s,(235,240,238,255),(35,60,52),21)
 elif t<8.5:
  # user bubble + streaming answer
  rr(d,[255,360,610,485],28,fill=(238,238,236,255))
  text(d,(280,380),wrap("Plan my study week and write a polite email to my teacher",24),24,(25,25,25),False,"la")
  lines=["Here is a simple plan:","✓ Mon–Tue: revise notes","✓ Wed: practice questions","✓ Thu: weak topics","✓ Fri: mock test + rest"]
  n=int(clamp((t-5.9)/2.2)*len(lines)+0.999)
  yy=530
  for i,s in enumerate(lines[:n]):
   text(d,(115,yy),s,27,(25,45,40) if i else (20,20,20),i==0,"la"); yy+=52
  if t<8.2: d.ellipse([115,yy+8,133,yy+26],fill=(16,163,127,255))
 elif t<11.7:
  off=slide(8.5); rr(d,[105+off,350,615+off,900],30,fill=(255,255,255,255),outline=(220,225,222,255),width=2)
  text(d,(135+off,385),"> Email draft",30,(16,120,95),True,"la")
  body="Subject: Request for guidance\n\nDear Teacher,\nI hope you are well. I am\npreparing for my exam and\nwould be grateful for your\nguidance on the important\ntopics.\n\nThank you,\nAwais"
  chars=int(clamp((t-9.0)/2.2)*len(body)); text(d,(135+off,455),body[:chars],27,(35,35,35),False,"la",spacing=8)
 elif t<14.9:
  off=slide(11.7); rr(d,[105+off,350,615+off,900],30,fill=(18,24,32,255))
  text(d,(135+off,385),"</>  Python",29,(120,230,190),True,"la")
  code="def study_plan(days):\n    for day in days:\n        print(day, 'revise')\n    return 'Ready!'\n\nstudy_plan(['Mon','Tue'])"
  chars=int(clamp((t-12.0)/2.0)*len(code)); text(d,(135+off,460),code[:chars],26,(220,240,255),False,"la",spacing=10)
  if t>14.0: chip(d,135+off,800,"✓ Runs successfully",(16,163,127,255),size=23)
 elif t<18.1:
  text(d,(115,365),"Search: Latest study tips 2026",27,(25,25,25),True,"la")
  src=[("Source 1","Evidence-based revision"),("Source 2","Spaced practice guide"),("Source 3","Exam timetable tips")]
  for i,(a,b) in enumerate(src):
   p=clamp((t-15.3-i*0.45)/0.45); yy=455+i*155-int(30*back(p))
   if p>0:
    rr(d,[105,yy,615,yy+125],26,fill=(240,248,245,255),outline=(180,220,205,255),width=2)
    text(d,(135,yy+28),a,26,(16,120,95),True,"la"); text(d,(135,yy+72),b,25,(40,40,40),False,"la")
 elif t<21.3:
  text(d,(115,360),"Image: “A calm study desk at sunrise”",24,(25,25,25),True,"la")
  p=ease((t-18.6)/1.2); art=cover(500,(255,170,80),(70,130,220),"",7)
  # sun/mountains drawn in cover; reveal by crop height
  crop=art.crop((0,0,500,int(500*p))) if p>0 else art.crop((0,0,500,1))
  img.alpha_composite(crop,(110,430)); d=ImageDraw.Draw(img)
  rr(d,[110,430,610,930],28,outline=(255,255,255,255),width=3)
  if t>20.2: chip(d,230,955,"Image created ✓",(16,163,127,255),size=24)
 elif t<24.5:
  cx,cy=360,610; pulse=1+0.08*math.sin(t*7)
  for r,a in [(170,45),(135,70),(100,110)]:
   rr_=r*pulse; d.ellipse([cx-rr_,cy-rr_,cx+rr_,cy+rr_],fill=(16,163,127,a))
  d.ellipse([cx-72,cy-72,cx+72,cy+72],fill=(16,163,127,255))
  for i in range(9):
   hh=18+42*abs(math.sin(t*6+i)); xx=cx-64+i*16
   d.rounded_rectangle([xx,cy-hh/2,xx+8,cy+hh/2],radius=4,fill=(255,255,255,255))
  text(d,(360,860),"“Explain this topic\nlike I am five…”",30,(30,30,30),False,"mm")
 elif t<27.7:
  chip(d,120,370,"File: marks.csv",(235,240,238,255),(35,60,52),24)
  text(d,(115,455),"Your data, explained",31,(20,20,20),True,"la")
  vals=[0.45,0.65,0.55,0.85,1.0]; labels=["Mon","Tue","Wed","Thu","Fri"]
  for i,v in enumerate(vals):
   p=ease((t-25.1-i*0.28)/0.6); bh=300*v*p; xx=140+i*92
   rr(d,[xx,900-bh,xx+58,900],12,fill=(16,163,127,255))
   text(d,(xx+29,930),labels[i],22,(60,60,60),True,"mm")
  d.line([120,900,620,900],fill=(180,180,180,255),width=3)
 # input bar (except end)
 if t<27.7:
  rr(d,[100,990,620,1070],40,fill=(255,255,255,255),outline=(215,220,218,255),width=2)
  if 2.5<=t<5.5:
   prompt="Plan my study week and write a polite email to my teacher"
   chars=int(clamp((t-2.7)/2.3)*len(prompt)); shown=prompt[max(0,chars-24):chars]
   text(d,(130,1030),shown+"▌",23,(30,30,30),False,"lm")
  else:
   text(d,(130,1030),"Message ChatGPT",24,(140,140,140),False,"lm")
  # send button, click zoom near 5.3
  sc=1+ (0.35*math.sin(clamp((t-5.25)/0.35)*math.pi) if 5.25<t<5.6 else 0)
  r=int(30*sc); d.ellipse([590-r,1030-r,590+r,1030+r],fill=(20,20,20,255))
  text(d,(590,1030),"↑",30,(255,255,255),True,"mm")
 return img.convert('RGB')

# ---------- SPOTIFY ----------
PALETTES=[((255,90,60),(120,20,80)),((30,215,96),(10,80,50)),((70,130,255),(30,20,120)),((255,200,60),(200,90,20)),((190,90,255),(70,20,140)),((60,220,220),(10,90,120)),((255,110,180),(140,30,90)),((150,230,80),(40,110,40))]
SONGS=[("Midnight Drive","Nova Waves"),("Golden Hour","Aria Lane"),("Electric Heart","Pulse City"),("Ocean Eyes","Mira Sol"),("Fireflies","The North"),("Neon Skyline","Vector Club")]
def spot_frame(t):
 img=grad((5,8,7),(10,32,20)).convert('RGBA')
 glow_circle(img,620,170,280,(30,215,96),60); glow_circle(img,60,1120,280,(120,60,220),40)
 d=ImageDraw.Draw(img)
 if t>=25.5:
  p=ease((t-25.5)/0.7); cx,cy=360,440
  d.ellipse([cx-110*p,cy-110*p,cx+110*p,cy+110*p],fill=(30,215,96,255))
  for i,ww in enumerate([130,105,78]):
   yy=cy-42+i*42; d.arc([cx-ww/2,yy-28,cx+ww/2,yy+42],200,340,fill=(0,0,0,255),width=13)
  text(d,(360,640),"Spotify",74,(255,255,255),True,"mm")
  text(d,(360,735),"Music for everyone",42,(190,255,210),True,"mm")
  chip(d,255,830,"▶  Listen free",(30,215,96,255),(0,0,0),28)
  for i in range(6):
   ang=t*0.35+i*math.pi/3; xx=360+math.cos(ang)*300; yy=560+math.sin(ang)*390
   paste_scaled(img,cover(110,*PALETTES[i], "",i),xx,yy,0.75)
  return img.convert('RGB')
 if 15<=t<19:
  # mosaic zoom out
  p=ease((t-15)/1.4); scale=lerp(1.45,1.0,p); size=int(150*scale)
  for row in range(8):
   for col in range(5):
    idx=(row*5+col)%8; xx=col*150-15; yy=row*165-20
    # center scale around middle
    xx=int(360+(xx-360)*scale); yy=int(640+(yy-640)*scale)
    paste_scaled(img,cover(150,*PALETTES[idx],"",idx+row),xx+75,yy+75,scale)
  ov=Image.new('RGBA',(W,H),(0,0,0,105)); img.alpha_composite(ov)
  big_word(img,"Millions of songs",15.7,t,600,size=66,accent=(30,215,96))
  text(d,(360,720),"100M+ songs  •  millions of podcasts",30,(255,255,255),True,"mm")
  return img.convert('RGB')
 # big feature words
 if 10.5<=t<15: big_word(img,"NOW PLAYING",10.6,t,130,size=58,accent=(30,215,96))
 elif 19<=t<22.5: big_word(img,"MADE FOR YOU",19.1,t,130,size=60,accent=(30,215,96))
 elif 22.5<=t<25.5: big_word(img,"PODCASTS + OFFLINE",22.6,t,130,size=50,accent=(30,215,96))
 x,y,w,h=phone(img,70,250,580,850,(18,18,18)); d=ImageDraw.Draw(img)
 # header
 d.ellipse([105,292,145,332],fill=(30,215,96,255)); text(d,(160,312),"Spotify",27,(255,255,255),True,"lm")
 text(d,(610,312),"•••",26,(220,220,220),True,"rm")
 if t<7:
  text(d,(105,380),"Good evening",42,(255,255,255),True,"la")
  names=["Chill Vibes","Top Hits","Workout","Focus","Road Trip","New Music"]
  for i,s in enumerate(names):
   p=clamp((t-0.4-i*0.28)/0.5); xx=105+(i%2)*265-int((1-ease(p))*500); yy=465+(i//2)*150
   if p>0:
    rr(d,[xx,yy,xx+250,yy+125],22,fill=(42,42,42,255))
    paste_scaled(img,cover(105,*PALETTES[i],"",i),xx+62,yy+62,1); d=ImageDraw.Draw(img)
    text(d,(xx+130,yy+62),wrap(s,9),25,(255,255,255),True,"lm")
  if t>5.8: # tap ripple on first playlist
   r=int(20+70*clamp((t-5.8)/0.8)); d.ellipse([230-r,527-r,230+r,527+r],outline=(30,215,96,255),width=5)
 elif t<10.5:
  paste_scaled(img,cover(300,*PALETTES[0],"",0),360,500,1); d=ImageDraw.Draw(img)
  text(d,(360,690),"Chill Vibes",40,(255,255,255),True,"mm")
  for i,(s,a) in enumerate(SONGS[:4]):
   yy=760+i*82; hl=(i==0 and t>9.6)
   if hl: rr(d,[100,yy-32,620,yy+32],18,fill=(35,70,48,255))
   text(d,(120,yy),f"{i+1}",24,(180,180,180),True,"lm")
   text(d,(165,yy-14),s,26,(30,215,96) if hl else (255,255,255),True,"lm")
   text(d,(165,yy+20),a,21,(170,170,170),False,"lm")
 elif t<15:
  paste_scaled(img,cover(430,*PALETTES[0],"MIDNIGHT",0),360,590,1); d=ImageDraw.Draw(img)
  text(d,(360,860),"Midnight Drive",38,(255,255,255),True,"mm")
  text(d,(360,910),"Nova Waves",26,(180,180,180),False,"mm")
  # progress + eq
  rr(d,[130,955,590,963],4,fill=(80,80,80,255)); rr(d,[130,955,130+460*clamp((t-10.5)/4.5),963],4,fill=(30,215,96,255))
  for i in range(18):
   hh=10+34*abs(math.sin(t*7+i*0.9)); xx=150+i*24
   d.rectangle([xx,1082-hh*0.55,xx+10,1082],fill=(30,215,96,255))
  d.ellipse([320,970,400,1050],fill=(30,215,96,255)); text(d,(360,1010),"||",28,(0,0,0),True,"mm")
 elif t<22.5:
  cards=[("Discover Weekly","Your weekly mix"),("Daily Mix","Made for your taste"),("Release Radar","New songs first")]
  for i,(s,a) in enumerate(cards):
   p=clamp((t-19.3-i*0.55)/0.5); yy=430+i*205-int(40*back(p))
   if p>0:
    rr(d,[105,yy,615,yy+170],28,fill=(38,38,38,255))
    paste_scaled(img,cover(140,*PALETTES[i+1],"",i+2),190,yy+85,1); d=ImageDraw.Draw(img)
    text(d,(285,yy+62),wrap(s,13),31,(255,255,255),True,"lm")
    text(d,(285,yy+112),a,23,(180,180,180),False,"lm")
 else:
  text(d,(105,380),"Podcasts",42,(255,255,255),True,"la")
  for i,s in enumerate(["Daily Stories","Tech Talk","True Crime"]):
   p=clamp((t-22.8-i*0.4)/0.45); yy=470+i*150
   if p>0:
    rr(d,[105,yy,615,yy+125],24,fill=(38,38,38,255))
    paste_scaled(img,cover(105,*PALETTES[i+3],"",i+4),168,yy+62,1); d=ImageDraw.Draw(img)
    text(d,(240,yy+62),s,29,(255,255,255),True,"lm")
  p=clamp((t-24.2)/0.5)
  if p>0: chip(d,190,940-int(25*back(p)),"↓ Download • Offline",(30,215,96,255),(0,0,0),25)
 # bottom nav
 if not (10.5<=t<15):
  rr(d,[90,1035,630,1090],24,fill=(28,28,28,255))
  for i,s in enumerate(["⌂ Home","Search","Library"]):
   text(d,(170+i*190,1062),s,22,(30,215,96) if i==0 else (200,200,200),True,"mm")
 return img.convert('RGB')

# ---------- AUDIO ----------
SR=48000
def tone(buf,start,dur,freq,vol=0.15,kind='sine',slide=None):
 n=int(dur*SR); s=int(start*SR); tt=np.arange(n)/SR
 f=np.linspace(freq,slide,n) if slide else freq
 ph=2*np.pi*np.cumsum(np.full(n,f) if np.isscalar(f) else f)/SR
 wave=np.sin(ph) if kind=='sine' else np.sign(np.sin(ph))*0.6
 env=np.minimum(1,tt/0.01)*np.exp(-tt/(dur*0.7))
 end=min(len(buf),s+n); buf[s:end]+=wave[:end-s]*env[:end-s]*vol
def noise(buf,start,dur,vol=0.08,seed=1):
 rng=np.random.default_rng(seed); n=int(dur*SR); s=int(start*SR)
 x=rng.normal(0,1,n); x=np.convolve(x,np.ones(40)/40,mode='same')
 env=np.sin(np.pi*np.arange(n)/n)**2; end=min(len(buf),s+n)
 buf[s:end]+=x[:end-s]*env[:end-s]*vol
def music(buf,vol=0.10,base=0,bright=False):
 chords=[[261.6,329.6,392],[220,261.6,329.6],[174.6,220,261.6],[196,246.9,293.7]]
 for bar in range(8):
  st=bar*4
  for f in chords[bar%4]: tone(buf,st,3.8,f,vol*0.35)
  tone(buf,st,3.8,chords[bar%4][0]/2,vol*0.5)
  for beat in range(8):
   tone(buf,st+beat*0.5,0.18,chords[bar%4][beat%3]*2,vol*(0.55 if bright else 0.35))
   if beat%2==0: tone(buf,st+beat*0.5,0.12,90,vol*0.8,slide=55)
def make_audio(kind,path):
 buf=np.zeros(int(DUR*SR))
 if kind=='chat':
  music(buf,0.085)
  for tt in np.arange(2.7,5.0,0.09): noise(buf,tt,0.035,0.05,int(tt*100))
  for tt in [0.6,0.95,1.3,1.65,5.35,8.6,11.8,15.0,18.2,21.4,24.6,27.9]:
   tone(buf,tt,0.22,880,0.13,slide=1320); noise(buf,tt,0.18,0.035,int(tt*10))
  for tt in [6.2,6.9,7.6,14.1,25.4,26.1,26.8]: tone(buf,tt,0.15,1174,0.10)
  for i,f in enumerate([523,659,784,1046]): tone(buf,28.0+i*0.18,0.5,f,0.12)
 else:
  music(buf,0.075)
  for tt in [0.5,1.0,1.5,6.2,9.8,15.2,19.4,20.0,20.6,22.9,23.4,23.9,24.4,25.7]:
   tone(buf,tt,0.22,740,0.12,slide=1180); noise(buf,tt,0.2,0.04,int(tt*10))
  # tapped song melody louder 10.5-15
  notes=[440,523,659,784,659,523,587,880,784,659]
  for i,f in enumerate(notes): tone(buf,10.6+i*0.42,0.38,f,0.20); tone(buf,10.6+i*0.42,0.15,100,0.14,slide=60)
  # beat drop mosaic
  for i in range(8): tone(buf,15.2+i*0.45,0.2,95,0.20,slide=52)
  for i,f in enumerate([392,523,659,784]): tone(buf,26.0+i*0.2,0.6,f,0.13)
 buf=np.tanh(buf*1.4)*0.88
 import wave,struct
 with wave.open(path,'wb') as wf:
  wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
  wf.writeframes((buf*32767).astype('<i2').tobytes())

def render(kind,out,still_dir=None):
 if out: os.makedirs(os.path.dirname(out),exist_ok=True)
 audio=f"/tmp/{kind}.wav"; make_audio(kind,audio)
 if still_dir:
  os.makedirs(still_dir,exist_ok=True)
  times=[1,4,7,10,13,16,20,23,26,29] if kind=='chat' else [2,5.5,9,12.5,17,21,24,28]
  fn=chat_frame if kind=='chat' else spot_frame
  for tt in times: fn(tt).save(f"{still_dir}/t{tt}.png")
  print("stills",still_dir); return
 fn=chat_frame if kind=='chat' else spot_frame
 cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',audio,'-c:v','libx264','-crf','19','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-shortest',out]
 p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 for i in range(int(DUR*FPS)):
  p.stdin.write(fn(i/FPS).tobytes())
  if i%150==0: print(kind,i,flush=True)
 p.stdin.close(); p.wait(); print(kind,"done",p.returncode)

if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='stills':
  render('chat','', '/tmp/chat-stills'); render('spot','', '/tmp/spot-stills')
 elif mode=='chat': render('chat',os.path.expanduser('~/workspace/your_files/chatgpt-ad-v1.mp4'))
 elif mode=='spot': render('spot',os.path.expanduser('~/workspace/your_files/spotify-ad-v3.mp4'))
