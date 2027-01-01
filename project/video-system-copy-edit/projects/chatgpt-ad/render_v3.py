from PIL import Image, ImageDraw, ImageFont
import math, os, subprocess
W,H,FPS,DUR=720,1280,30,28
FB="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def font(s,b=True): return ImageFont.truetype(FB if b else FR,s)
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def lerp(a,b,x): return a+(b-a)*x
cards=[("WRITE","Email drafted","#10a37f"),("CODE","def idea():","#202123"),("IMAGE","Art created","#7c5cff"),("SEARCH","Sources found","#2f80ed"),("DATA","Chart ready","#f2994a"),("VOICE","Talk naturally","#eb5757"),("PLAN","Steps sorted","#00b8a9"),("STORY","Once upon...","#bb6bd9")]
def rr(d,box,r,fill,outline=None,width=1):
 r=max(0,min(r,int((box[3]-box[1])//2)-2,int((box[2]-box[0])//2)-2))
 d.rounded_rectangle(box,radius=r,fill=fill,outline=outline,width=width)
def text(d,xy,s,f,fill,anchor="mm"): d.text(xy,s,font=f,fill=fill,anchor=anchor)
def dashboard(d,t,scale=1):
    w,h=640*scale,430*scale; x,y=(W-w)/2,300-(h-430)/2
    rr(d,[x,y,x+w,y+h],24,"#ffffff","#d9d9e3",2)
    d.rounded_rectangle([x,y,x+150*scale,y+h],radius=24,fill="#f7f7f8")
    d.rectangle([x+120*scale,y,x+150*scale,y+h],fill="#f7f7f8")
    text(d,(x+75*scale,y+38*scale),"ChatGPT",font(int(20*scale)),"#202123")
    for i,s in enumerate(["New chat","Ideas","Projects","Library"]):
        text(d,(x+75*scale,y+(95+i*48)*scale),s,font(int(15*scale),False),"#565869")
    text(d,(x+395*scale,y+80*scale),"What can I help with?",font(int(25*scale)),"#202123")
    prompt="Give me ideas for my next project..."
    n=int(len(prompt)*ease(t/3.2)) if t<4 else len(prompt)
    rr(d,[x+190*scale,y+300*scale,x+610*scale,y+365*scale],28,"#ffffff","#d9d9e3",2)
    text(d,(x+215*scale,y+332*scale),prompt[:n],font(int(16*scale),False),"#202123","lm")
    d.ellipse([x+555*scale,y+312*scale,x+595*scale,y+352*scale],fill="#202123")
    text(d,(x+575*scale,y+332*scale),"↑",font(int(20*scale)),"white")
def card(img,cx,cy,w,h,title,sub,color,alpha=255,rot=0):
    c=Image.new("RGBA",(int(w),int(h)),(0,0,0,0)); d=ImageDraw.Draw(c)
    rr(d,[2,2,w-2,h-2],min(22,int(h//3)),"#ffffff","#e5e5e5",2)
    d.ellipse([16,14,40,38],fill=color)
    text(d,(w/2,h/2-8),title,font(max(16,int(w/7))),"#202123")
    text(d,(w/2,h/2+30),sub,font(max(12,int(w/11)),False),"#6e6e80")
    if rot: c=c.rotate(rot,expand=True,resample=Image.BICUBIC)
    img.paste(c,(int(cx-c.width/2),int(cy-c.height/2)),c)
os.makedirs("/tmp/v3frames",exist_ok=True)
for fr in range(FPS*DUR):
    t=fr/FPS; img=Image.new("RGB",(W,H),"#f7f7f8"); d=ImageDraw.Draw(img)
    # soft teal blobs
    d.ellipse([-180,-120,260,320],fill="#e6f4f1"); d.ellipse([500,980,900,1380],fill="#ece9ff")
    if t<21:
        sc=1-0.18*ease((t-4)/3) if t>4 else 1
        dashboard(d,t,sc)
    if 3.6<t<21:
        p=ease((t-3.6)/3.4)
        order=list(range(8)); act=int((t-8)//2.15)%6 if t>=8 else -1
        if act>=0: order.remove(act); order.append(act)
        for i in order:
            title,sub,color=cards[i]
            ang=i/8*2*math.pi + (t-7)*0.12
            tx,ty=W/2+math.cos(ang)*255,560+math.sin(ang)*330
            cx,cy=lerp(W/2,tx,p),lerp(520,ty,p)
            # feature demo highlight 8-21
            active=int((t-8)//2.15)%6 if t>=8 else -1
            if i==active:
                q=ease(((t-8)%2.15)/0.5)
                cx,cy=lerp(cx,W/2,q),lerp(cy,930,q)
                w,h=lerp(190,430,q),lerp(120,240,q)
            else:
                w,h=lerp(60,190,p),lerp(40,120,p)
            card(img,cx,cy,w,h,title,sub,color,rot=math.sin(ang)*6*p)
        if t>=8:
            title=cards[int((t-8)//2.15)%6][0]
            text(d,(W/2,1120),title,font(44),"#202123")
    if 21<=t<25:
        p=ease((t-21)/3)
        dashboard(d,4,lerp(.82,1,p))
        order=list(range(8)); act=int((t-8)//2.15)%6 if t>=8 else -1
        if act>=0: order.remove(act); order.append(act)
        for i in order:
            title,sub,color=cards[i]
            ang=i/8*2*math.pi+(t-7)*0.12
            cx,cy=lerp(W/2+math.cos(ang)*255,W/2,p),lerp(560+math.sin(ang)*330,520,p)
            card(img,cx,cy,lerp(190,50,p),lerp(120,34,p),title,sub,color)
    if t>=25:
        p=ease((t-25)/1)
        d.ellipse([W/2-70,360,W/2+70,500],fill="#202123")
        text(d,(W/2,430),"◎",font(72),"white")
        text(d,(W/2,580),"ChatGPT",font(64),"#202123")
        text(d,(W/2,680),"Ask anything.",font(42),"#10a37f")
        text(d,(W/2,740),"Create everything.",font(42),"#202123")
    img.save(f"/tmp/v3frames/{fr:04d}.png")
print("frames done")
