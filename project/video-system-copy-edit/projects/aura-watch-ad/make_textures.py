from PIL import Image, ImageDraw, ImageFont
import math, os
D=os.path.dirname(os.path.abspath(__file__))
def font(s,b=True):
    p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if b else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p,s)
# Watch UI 800x980
W,H=800,980
im=Image.new("RGB",(W,H),(2,4,10)); d=ImageDraw.Draw(im,"RGBA")
# radial glow
for r in range(420,0,-8):
    a=int(28*(1-r/420)); d.ellipse([W/2-r,H*0.42-r,W/2+r,H*0.42+r],fill=(0,180,255,a))
# rings
cx,cy=400,410
for rad,col,frac,w in [(250,(0,229,255),0.82,26),(205,(255,45,150),0.64,24),(162,(120,255,170),0.45,22)]:
    d.arc([cx-rad,cy-rad,cx+rad,cy+rad],-90,270,fill=(40,50,70,255),width=w)
    d.arc([cx-rad,cy-rad,cx+rad,cy+rad],-90,-90+360*frac,fill=col+(255,),width=w)
def center(txt,y,f,fill):
    bb=d.textbbox((0,0),txt,font=f); d.text(((W-(bb[2]-bb[0]))/2,y),txt,font=f,fill=fill)
center("TUE 9 DEC",92,font(34),(170,200,220))
center("10:09",300,font(128),(255,255,255))
center("AURA",452,font(40),(0,229,255))
# heart + stats
d.ellipse([150,730,205,785],fill=(255,45,90)); d.ellipse([195,730,250,785],fill=(255,45,90))
d.polygon([(155,765),(245,765),(200,830)],fill=(255,45,90))
d.text((275,735),"72",font=font(72),fill=(255,255,255)); d.text((390,765),"BPM",font=font(34),fill=(170,200,220))
center("8,432 steps  •  98% SpO2",862,font(36,False),(190,215,230))
im.save(f"{D}/watch_ui.png")
# battery label
im=Image.new("RGB",(600,700),(28,32,38)); d=ImageDraw.Draw(im)
d.rounded_rectangle([30,30,570,670],40,outline=(0,229,255),width=6)
def c2(t,y,f,fill=(230,240,250)):
    bb=d.textbbox((0,0),t,font=f); d.text(((600-(bb[2]-bb[0]))/2,y),t,font=f,fill=fill)
c2("AURA CELL",150,font(58)); c2("Li-ion  3.85V",280,font(44)); c2("48H",400,font(110),(0,229,255))
im.save(f"{D}/battery.png")
# backdrop radial
W,H=900,1600; im=Image.new("RGB",(W,H),(3,5,12)); d=ImageDraw.Draw(im,"RGBA")
for r in range(800,0,-10):
    a=int(38*(1-r/800)); d.ellipse([W/2-r,H*0.42-r*1.2,W/2+r,H*0.42+r*1.2],fill=(0,45,75,a))
im.save(f"{D}/backdrop.png")
print("textures done")
