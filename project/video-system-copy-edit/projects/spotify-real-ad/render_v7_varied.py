import json,math,os,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
W,H,FPS,DUR=720,1280,30,30
BASE=os.path.expanduser('~/workspace/video-system-copy-edit/projects/spotify-real-ad')
assets=json.load(open(f'{BASE}/assets.json'))
covers=[Image.open(f'{BASE}/covers/{i:02d}.jpg').convert('RGB') for i in range(20)]
FB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; FR='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def font(s,b=True): return ImageFont.truetype(FB if b else FR,s)
def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def lerp(a,b,x): return a+(b-a)*ease(x)
def rr(d,box,r,fill=None,outline=None,width=1): d.rounded_rectangle(box,radius=r,fill=fill,outline=outline,width=width)
def txt(d,xy,s,f,fill='white',anchor='la'): d.text(xy,s,font=f,fill=fill,anchor=anchor)
def paste(im,img,x,y,w,h,r=16,alpha=255):
    img=img.resize((int(w),int(h)))
    m=Image.new('L',(int(w),int(h)),0); ImageDraw.Draw(m).rounded_rectangle([0,0,w-1,h-1],r,fill=alpha)
    im.paste(img,(int(x),int(y)),m)
def logo(d,cx,cy,r,word=False):
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(30,215,96))
    for i,yy in enumerate([-0.35,0,0.35]):
        d.arc([cx-r*0.62,cy+yy*r-r*0.45,cx+r*0.62,cy+yy*r+r*0.75],200,340,fill=(10,10,10),width=max(4,int(r*0.13)))
    if word: txt(d,(cx+r+18,cy),'Spotify',font(int(r*0.95)),'white','lm')
def bg(t,white=0):
    im=Image.new('RGB',(W,H),(245,245,245) if white>0.5 else (14,16,18))
    d=ImageDraw.Draw(im,'RGBA')
    if white<0.5:
        for i in range(12):
            c=covers[i].resize((120,120)).filter(ImageFilter.GaussianBlur(2))
            x=(i*173+t*18*(1+i%3))%900-90; y=(i*211)%1250
            paste(im,c,x,y,110,110,14,55)
        d.ellipse([-250,-250,450,450],fill=(30,215,96,35)); d.ellipse([400,850,950,1400],fill=(120,60,200,30))
        for k in range(3):
            pts=[(x,1050+k*45+35*math.sin(x/140+t*1.4+k)) for x in range(0,721,20)]
            d.line(pts,fill=(30,215,96,90),width=3)
    return im
def mini(d,t,idx=3):
    rr(d,[28,1135,692,1235],22,(35,38,40))
    paste_current=None
    txt(d,(145,1162),assets[idx]['title'][:24],font(24)); txt(d,(145,1196),assets[idx]['subtitle'][:28],font(19,False),(180,180,180))
    for i in range(4):
        h=12+18*abs(math.sin(t*6+i)); d.rectangle([610+i*14,1195-h,618+i*14,1195],fill=(30,215,96))
BOUNDS=[3,7,11.5,16,20.5,24.5,28]
def scene_of(t):
    return sum(1 for b in BOUNDS if t>=b)
def frame_raw(t,scene=None):
    if scene is None: scene=scene_of(t)
    # scene weights continuous crossfade via drawing next over with alpha handled by global fade at boundaries simplified: choose scene, add drift
    if scene==0:
        im=Image.blend(bg(t,white=1),bg(t,white=0),ease((t-1.3)/0.7)); d=ImageDraw.Draw(im,'RGBA')
        s=lerp(0.7,1.15,min(t,3)/3); logo(d,360,560,int(105*s))
        if t>1.6: txt(d,(360,760),'Find your sound',font(42),(30,215,96) if t>1.6 else (0,0,0),'ma')
        return im
    im=bg(t); d=ImageDraw.Draw(im,'RGBA')
    # headline per segment
    heads=[(3,7,'Looking for that\nexact sound?'),(7,11.5,'Search by mood.\nHit play.'),(11.5,16,'Albums, playlists,\nyour next obsession'),(16,20.5,'Made for\nright now'),(20.5,24.5,'Every artist.\nEvery era.'),(24.5,28,'')]
    _h={1:heads[0][2],2:heads[1][2],3:heads[2][2],4:heads[3][2],5:heads[4][2]}.get(scene,'')
    if _h: txt(d,(48,70),_h,font(46),'white')
    if scene==1: # search typing
        p=ease((t-3)/1); x=lerp(-650,48,p); rr(d,[x,300,x+624,392],46,(38,40,42))
        q='songs that feel like a dream'; n=int(len(q)*ease((t-3.7)/2.4)); txt(d,(x+38,330),q[:n]+('|' if int(t*2)%2 else ''),font(29,False))
        for i,lab in enumerate(['All','Songs','Artists','Playlists','Albums']):
            xx=48+i*128; rr(d,[xx,430,xx+112,482],26,(30,215,96) if i==0 else (45,48,50)); txt(d,(xx+56,444),lab,font(19),(0,0,0) if i==0 else 'white','ma')
    elif scene==2: # results
        for i in range(5):
            y=285+i*132+math.sin(t*2+i)*4; active=i==2
            rr(d,[42,y,678,y+112],20,(42,52,46) if active else (30,32,34))
            paste(im,covers[i],58,y+14,84,84,10); d=ImageDraw.Draw(im,'RGBA')
            txt(d,(162,y+24),assets[i]['title'][:26],font(25)); txt(d,(162,y+62),assets[i]['subtitle'][:30],font(19,False),(175,175,175))
            if active:
                for k in range(4):
                    h=14+24*abs(math.sin(t*7+k)); d.rectangle([600+k*15,y+78-h,608+k*15,y+78],fill=(30,215,96))
        mini(d,t,2); paste(im,covers[2],48,1152,68,68,10)
    elif scene==3: # album grid
        for i in range(9):
            col,row=i%3,i//3; x=48+col*216; y=285+row*250+math.sin(t*1.8+i)*6
            paste(im,covers[(i+4)%20],x,y,192,192,16); d=ImageDraw.Draw(im,'RGBA')
            if i==4: rr(d,[x-4,y-4,x+196,y+196],18,None,(30,215,96),5); d.ellipse([x+132,y+132,x+182,y+182],fill=(30,215,96)); d.polygon([(x+150,y+145),(x+150,y+170),(x+170,y+157)],fill=(0,0,0))
            txt(d,(x,y+202),assets[(i+4)%20]['title'][:18],font(18))
    elif scene==4: # playlist cascade
        names=[('Daily Mix 1',(30,215,96)),('Chill Hits',(245,140,40)),('Discover Weekly',(70,120,230)),('Heat Waves',(220,60,140)),('On Repeat',(140,80,220)),('Release Radar',(20,170,90))]
        for i,(n,c) in enumerate(names):
            y=270+i*128+math.sin(t*2+i)*5; x=48+i*14
            rr(d,[x,y,672,y+104],20,c); paste(im,covers[i+8],x+16,y+14,76,76,10); d=ImageDraw.Draw(im,'RGBA')
            txt(d,(x+116,y+34),n,font(30),'white')
    elif scene==5: # carousel
        off=math.sin(max(0,min(1,(t-20.5)/4))*math.pi)*120
        for i in range(5):
            x=-80+i*260-off; s=250 if i==2 else 210; y=430-(s-210)//2
            paste(im,covers[i+10],x,y,s,s,18); d=ImageDraw.Draw(im,'RGBA')
            if i==2: rr(d,[x-5,y-5,x+s+5,y+s+5],20,None,(30,215,96),6)
        txt(d,(360,735),assets[12]['title'],font(34),'white','ma'); txt(d,(360,785),assets[12]['subtitle'],font(24,False),(190,190,190),'ma')
        mini(d,t,12); paste(im,covers[12],48,1152,68,68,10)
    elif scene==6: # now playing to mosaic
        p=ease((t-24.5)/3.5)
        if p<0.55:
            s=lerp(300,430,p/0.55); paste(im,covers[3],360-s/2,300,s,s,22); d=ImageDraw.Draw(im,'RGBA')
            txt(d,(360,780),'Alfaaz',font(44),'white','ma'); txt(d,(360,840),'Hamza Malik, Zain Zohaib',font(24,False),(190,190,190),'ma')
            rr(d,[110,930,610,940],5,(80,80,80)); rr(d,[110,930,110+max(12,500*((t-24.5)/3.5)),940],5,(30,215,96))
            d.ellipse([325,985,395,1055],fill='white'); d.rectangle([348,1005,358,1035],fill=(0,0,0)); d.rectangle([366,1005,376,1035],fill=(0,0,0))
        else:
            q=(p-0.55)/0.45; size=int(lerp(170,88,q))
            for r in range(12):
                for c in range(8):
                    paste(im,covers[(r*8+c)%20],c*size-20,r*size-10,size-6,size-6,8)
            d=ImageDraw.Draw(im,'RGBA'); d.rectangle([0,980,W,1130],fill=(0,0,0,150)); txt(d,(360,1010),'Millions of songs',font(52),'white','ma')
    else: # outro
        im=Image.new('RGB',(W,H),(8,10,9)); d=ImageDraw.Draw(im,'RGBA')
        p=ease((t-28)/1.2); logo(d,int(lerp(360,245,p)),600,72,word=p>0.4)
        txt(d,(360,760),'Only on Spotify',font(34),(190,190,190),'ma')
        rr(d,[235,850,485,925],38,(30,215,96)); txt(d,(360,872),'Listen free',font(28),(0,0,0),'ma')
    # grain/vignette
    return im

def _xform(im,scale,dx,dy=0):
    nw,nh=int(W*scale),int(H*scale)
    r=im.resize((nw,nh),Image.LANCZOS)
    canvas=Image.new('RGB',(W,H),(12,14,16))
    canvas.paste(r,(int((W-nw)/2+dx),int((H-nh)/2+dy)))
    return canvas
def _flip(im,axis,amt):
    # amt 0..1 squash to edge-on
    k=max(0.02,abs(math.cos(amt*math.pi/2)))
    if axis=='x':
        r=im.resize((max(2,int(W*k)),H),Image.LANCZOS)
    else:
        r=im.resize((W,max(2,int(H*k))),Image.LANCZOS)
    c=Image.new('RGB',(W,H),(12,14,16)); c.paste(r,((W-r.width)//2,(H-r.height)//2)); return c
def frame(t):
    # Varied transitions per page (2026-12-14 rule): morph-zoom, bottom,
    # top, flip-x, side, morph-zoom, flip-y. Previous morph smoothness,
    # no sticking: both scenes play real-time, no freeze/time-remap,
    # no ghost double-headlines (sequential alpha for morphs, opaque
    # slides for directional), duration not squeezed.
    kinds=['morph','bottom','top','flipx','side','morph','flipy']
    for i,b in enumerate(BOUNDS):
        if b <= t < b+0.75:
            p=(t-b)/0.75
            e=4*p*p*p if p<0.5 else 1-((-2*p+2)**3)/2
            Araw=frame_raw(t,scene=i); Braw=frame_raw(t,scene=i+1)
            kind=kinds[i]
            if kind=='morph':
                # sequential: A shrinks+fades out first, B grows+fades in
                if p<0.5:
                    q=ease(p/0.5); base=Image.blend(_xform(Araw,1-0.10*q,0,-14*q),bg(t),0.85*q)
                else:
                    q=ease((p-0.5)/0.5); base=Image.blend(bg(t),_xform(Braw,0.90+0.10*q,0,14*(1-q)),0.15+0.85*q)
            elif kind in ('bottom','top','side'):
                A=_xform(Araw,1-0.02*e, -40*e if kind=='side' else 0, -40*e if kind=='bottom' else (40*e if kind=='top' else 0))
                B=_xform(Braw,0.985+0.015*e,0,0)
                base=A.copy()
                from PIL import ImageDraw as _D
                if kind=='bottom':
                    dy=int(H*(1-e)); sh=Image.new('RGBA',(W,H),(0,0,0,0)); _D.Draw(sh).rectangle([0,dy-26,W,dy],fill=(0,0,0,110))
                    base=Image.alpha_composite(base.convert('RGBA'),sh).convert('RGB'); base.paste(B.crop((0,0,W,H-dy)),(0,dy))
                elif kind=='top':
                    dy=int(-H*(1-e)); sh=Image.new('RGBA',(W,H),(0,0,0,0)); _D.Draw(sh).rectangle([0,dy+H,W,dy+H+26],fill=(0,0,0,110))
                    base=Image.alpha_composite(base.convert('RGBA'),sh).convert('RGB'); base.paste(B.crop((0,-dy,W,H)),(0,0))
                else: # side from left (variety vs v6 always-right)
                    dx=int(-W*(1-e)); sh=Image.new('RGBA',(W,H),(0,0,0,0)); _D.Draw(sh).rectangle([dx+W,0,dx+W+26,H],fill=(0,0,0,110))
                    base=Image.alpha_composite(base.convert('RGBA'),sh).convert('RGB'); base.paste(B.crop((-dx,0,W,H)),(0,0))
            else: # flip
                axis='x' if kind=='flipx' else 'y'
                if p<0.5: base=_flip(Araw,axis,ease(p/0.5))
                else: base=_flip(Braw,axis,1-ease((p-0.5)/0.5))
            break
    else:
        base=frame_raw(t)
    s=1.02+0.012*math.sin(t*0.5)
    return _xform(base,s,8*math.sin(t*0.4),6*math.cos(t*0.33))

# music: original chord pop 27s
import wave,struct
sr=44100; samples=[]
chords=[(261.6,329.6,392),(220,261.6,329.6),(174.6,220,261.6),(196,246.9,293.7)]
for n in range(sr*DUR):
    t=n/sr; bar=int(t//2)%4; beat=t%0.5
    v=0
    for f in chords[bar]: v+=0.10*math.sin(2*math.pi*f*t)*math.exp(-(t%2)*0.7)
    v+=0.16*math.sin(2*math.pi*chords[bar][0]/2*t)
    if beat<0.12: v+=0.22*math.sin(2*math.pi*70*t)*math.exp(-beat*25)
    if 0.25<beat<0.32: v+=0.05*math.sin(2*math.pi*6000*t)*math.exp(-(beat-0.25)*80)
    # melody
    notes=[523,587,659,784,659,587]
    f=notes[int(t*2)%6]; v+=0.07*math.sin(2*math.pi*f*t)*math.exp(-(t%0.5)*3)
    fade=min(1,t/0.5,(DUR-t)/1.5); samples.append(max(-0.9,min(0.9,v*fade)))
with wave.open(f'{BASE}/music_v7.wav','wb') as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
    wf.writeframes(b''.join(struct.pack('<h',int(s*32767)) for s in samples))
out=os.path.expanduser('~/workspace/your_files/spotify-ad-v7-varied.mp4')
cmd=['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',f'{BASE}/music_v7.wav','-c:v','libx264','-pix_fmt','yuv420p','-crf','19','-c:a','aac','-shortest',out]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
for i in range(FPS*DUR): p.stdin.write(frame(i/FPS).tobytes())
p.stdin.close(); p.wait(); print(out,p.returncode)
# contact + thumbnail + gifs later via ffmpeg
for tt in [1,3.35,5,7.35,9,11.85,13,16.35,18,20.85,22,24.85,26,28.35,29]:
    frame(tt).save(f'{BASE}/check-v7-{tt}.jpg')
