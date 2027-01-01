import json,math,pathlib,subprocess,wave
import numpy as np
from PIL import Image,ImageDraw,ImageFont
BASE=pathlib.Path(__file__).parent
assets=json.load(open(BASE/'assets.json')); covers=[Image.open(a['cover']).convert('RGB') for a in assets]
W,H,FPS,DUR=720,1280,30,26
FB="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; FR="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def font(s,b=True): return ImageFont.truetype(FB if b else FR,s)
def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
# clean black classy bg, subtle vignette, no grain shake
y,x=np.mgrid[0:H,0:W]; d=np.sqrt(((x-360)/520)**2+((y-640)/820)**2)
arr=np.clip(26-18*d,4,26).astype('uint8'); BG=Image.fromarray(np.dstack([arr,arr,arr+2]))
def rounded(img,size,rad=18):
    img=img.resize((size,size)); m=Image.new('L',(size,size),0); ImageDraw.Draw(m).rounded_rectangle([0,0,size,size],rad,fill=255)
    o=Image.new('RGBA',(size,size),(0,0,0,0)); o.paste(img,(0,0),m); return o
def plane(img,w,h,tilt):
    # thin plane perspective: top/bottom edges narrower by tilt
    src=rounded(img,400,24).resize((w,h))
    inset=int(abs(tilt)*w*0.35)
    if tilt>=0: quad=(inset,0,0,h,w,h,w-inset,0)
    else: quad=(0,0,inset,h,w-inset,h,w,0)
    return src.transform((w,h),Image.QUAD,quad,resample=Image.BICUBIC)
def paste(f,img,cx,cy,alpha=255):
    if alpha<255: img=img.copy(); img.putalpha(img.split()[3].point(lambda a:a*alpha//255))
    f.alpha_composite(img,(int(cx-img.width/2),int(cy-img.height/2)))
def text(d,s,cx,y,size,fill=(255,255,255)):
    d.text((cx,y),s,font=font(size),fill=fill,anchor='ma')
def scene(t):
    f=BG.convert('RGBA'); d=ImageDraw.Draw(f)
    if t<9:
        text(d,"Hot Hits Pakistan",360,70,52); text(d,"Your music.",360,140,40,(30,215,96))
        # 3D brick flow: 3 columns thin planes flowing downward, center column larger
        speed=t*0.55
        for col,cx in enumerate([150,360,570]):
            for row in range(6):
                p=((row+speed+col*0.33)%6)/6  # 0 top ->1 bottom
                cy=260+p*900
                scale=0.55+0.75*math.sin(p*math.pi)  # grows to center, shrinks bottom (going in)
                if col==1: scale*=1.25
                w=int(210*scale); h=int(210*scale)
                tilt=(p-0.5)*1.4  # top in, bottom in opposite
                idx=(row*3+col+int(speed))%20
                alpha=int(255*min(1,math.sin(p*math.pi)*1.6+0.15))
                paste(f,plane(covers[idx],w,h,tilt),cx,cy,alpha)
        if t>5: text(d,"Every mood.",360,1140,48)
    elif t<15:
        u=ease((t-9)/1.5); a=assets[3]
        # side planes recede smoothly
        for i,cx in enumerate([110,610]):
            paste(f,plane(covers[i],150,150,0.5 if i==0 else -0.5),cx,470,120)
        size=int(360+180*u); paste(f,rounded(covers[3],size,24),360,470)
        text(d,"Now Playing",360,70,42,(30,215,96))
        text(d,a['title'],360,800,64); text(d,a['subtitle'],360,880,34,(200,200,200))
        d.rounded_rectangle([90,970,630,982],6,fill=(70,70,70)); d.rounded_rectangle([90,970,90+540*((t-9)/6),982],6,fill=(30,215,96))
        for i in range(24):
            h=14+abs(math.sin(t*3+i*0.7))*30; xx=120+i*20; d.rounded_rectangle([xx,1060-h,xx+10,1060],4,fill=(30,215,96))
        d.ellipse([310,1100,410,1200],fill=(30,215,96)); d.polygon([(345,1128),(345,1172),(382,1150)],fill=(0,0,0))
    elif t<21:
        u=ease((t-15)/2.5); cell=int(280-128*u); cols=5; x0=(W-cols*cell)//2; y0=int(160+70*u)
        for i in range(20):
            paste(f,rounded(covers[i],cell-8,12),x0+(i%cols)*cell+cell//2,y0+(i//cols)*cell+cell//2)
        if t>16.2:
            a=ease((t-16.2)/0.8); text(d,"Millions",360,930,int(40+28*a)); text(d,"of songs",360,1010,int(40+28*a),(30,215,96))
    else:
        d.ellipse([235,300,485,550],fill=(30,215,96))
        for i,off in enumerate([0,42,84]): d.arc([285,350+off,435,500+off],200,340,fill=(0,0,0),width=20-i*3)
        text(d,"Spotify",360,600,84); text(d,"Music for everyone",360,720,46); text(d,"Listen free",360,790,40,(30,215,96))
        for i in range(6): paste(f,rounded(covers[i+4],130,16),80+i*112,1080)
    return f.convert('RGB')
def frame(t):
    for b in [9,15,21]:
        if abs(t-b)<0.5:
            a=ease((t-(b-0.5))/1.0)
            return Image.blend(scene(b-0.51),scene(b+0.51),a)
    return scene(t)
# light music, lower volume, changes: soft pads intro, gentle drums, melody center, drop mosaic soft
SR=44100; N=SR*DUR; audio=np.zeros(N)
chords=[(220,261.63,329.63),(174.61,220,261.63),(261.63,329.63,392),(196,246.94,293.66)]
for bar in range(13):
    ch=chords[bar%4]; start=int(bar*2*SR); tt=np.arange(2*SR)/SR
    vol=0.035 if bar<4 else 0.045
    for fq in ch: audio[start:start+2*SR]+=vol*np.sin(2*np.pi*fq*tt)*np.minimum(1,tt*3)*np.exp(-tt*0.5)
    for e in range(4):
        s=start+int(e*0.5*SR); t2=np.arange(int(0.45*SR))/SR
        audio[s:s+len(t2)]+=0.07*np.sin(2*np.pi*ch[0]/2*t2)*np.exp(-t2*5)
    if bar>=2:
        for beat in range(4):
            s=start+int(beat*0.5*SR); t2=np.arange(int(0.15*SR))/SR
            audio[s:s+len(t2)]+=0.12*np.sin(2*np.pi*(100-40*t2)*t2)*np.exp(-t2*16)
    if 4<=bar<8: # center song melody plays (original, preview unavailable)
        scale=[440,523.25,659.25,587.33,523.25,440,392,440]
        for e,fq in enumerate(scale):
            s=start+int(e*0.25*SR); t2=np.arange(int(0.24*SR))/SR
            audio[s:s+len(t2)]+=0.09*np.sin(2*np.pi*fq*t2)*np.exp(-t2*3)
# gentle fades
audio[:SR//2]*=np.linspace(0,1,SR//2); audio[-SR:]*=np.linspace(1,0,SR)
audio=np.clip(audio,-0.7,0.7)
wav=BASE/'music_v2.wav'
with wave.open(str(wav),'wb') as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((audio*32767).astype('<i2').tobytes())
out=pathlib.Path.home()/'workspace/your_files/spotify-real-ad-v2.mp4'
proc=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',str(wav),'-c:v','libx264','-pix_fmt','yuv420p','-crf','19','-c:a','aac','-b:a','160k','-shortest',str(out)],stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
for i in range(FPS*DUR): proc.stdin.write(frame(i/FPS).tobytes())
proc.stdin.close(); proc.wait(); print(out)
for sec in [2,6,12,18,23]: frame(sec).save(BASE/f'check-v2-{sec}.jpg')
