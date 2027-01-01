import math, random, wave, struct
random.seed(3); sr=48000; dur=12.0; n=int(sr*dur)
out=[0.0]*n
# soft beat 120bpm: kick each beat, hat offbeat, warm bass notes
notes=[65.41,65.41,98.0,87.31]  # C2 C2 G2 F2 per bar-ish
for i in range(n):
    t=i/sr; beat=t*2.0; bt=beat-math.floor(beat)
    s=0.0
    if bt<0.18: s+=0.55*math.sin(2*math.pi*(58-30*bt)*t)*math.exp(-bt*16)  # kick
    ht=(beat+0.5)-math.floor(beat+0.5)
    if ht<0.05: s+=0.10*random.uniform(-1,1)*math.exp(-ht*70)  # hat
    bar=int(t//2)%4; f=notes[bar]
    s+=0.16*math.sin(2*math.pi*f*t)+0.06*math.sin(2*math.pi*f*2*t)
    # gentle sparkle arp
    step=int(t*4); af=[523.25,659.25,783.99,659.25][step%4]; st=t*4-step
    s+=0.045*math.sin(2*math.pi*af*t)*math.exp(-st*5)
    out[i]=s
# fizz: filtered noise bursts at reveal, glass, hero
for start,length,amp in [(0.4,1.6,0.20),(3.2,2.2,0.16),(9.2,2.0,0.18)]:
    prev=0.0
    for i in range(int(start*sr),min(n,int((start+length)*sr))):
        t=(i/sr-start)/length; env=max(0.0,math.sin(math.pi*min(t,1)))**1.5
        white=random.uniform(-1,1); prev=0.72*prev+0.28*white  # soften
        out[i]+=amp*env*(white-prev)*1.6
# fade in/out, normalize
peak=max(abs(x) for x in out)
with wave.open('/home/hatch/workspace/video-system/projects/coca-cola-ad/audio.wav','wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    for i,x in enumerate(out):
        t=i/sr; env=min(1,t/0.4,(dur-t)/0.8)
        w.writeframes(struct.pack('<h',int(max(-0.92,min(0.92,x/peak*0.85*env))*32767)))
print('audio done peak',peak)
