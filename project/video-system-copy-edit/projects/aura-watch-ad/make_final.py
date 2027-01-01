import math,wave,struct,random,os,subprocess
D=os.path.dirname(os.path.abspath(__file__)); sr=48000; dur=15.0; n=int(sr*dur); random.seed(3)
# synth: 120bpm pulse bass, arp, pads, whoosh at explode/snap, clicks
notes=[220,261.63,329.63,392,523.25,659.25]
with wave.open(f"{D}/audio.wav","wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    for i in range(n):
        t=i/sr; s=0.0
        beat=t*2  # 120bpm
        if beat%1<0.18: s+=0.35*math.sin(2*math.pi*55*t)*math.exp(-(beat%1)*14)
        if beat%0.5<0.08: s+=0.05*random.uniform(-1,1)*math.exp(-(beat%0.5)*40)
        arp=notes[int(t*4)%len(notes)]
        s+=0.07*math.sin(2*math.pi*arp*t)*math.exp(-(t*4%1)*3)
        s+=0.05*math.sin(2*math.pi*110*t)+0.035*math.sin(2*math.pi*164.8*t)
        for wt in (6.0,10.8):  # whoosh
            dt=t-wt
            if 0<dt<0.9: s+=0.16*random.uniform(-1,1)*math.sin(math.pi*dt/0.9)*(0.5+dt)
        for ct in (0.5,3.0,12.0):  # clicks
            dt=t-ct
            if 0<dt<0.06: s+=0.25*math.sin(2*math.pi*2400*t)*math.exp(-dt*90)
        env=min(1,t/0.4,(dur-t)/1.2); v=max(-0.92,min(0.92,s*env))
        w.writeframes(struct.pack('<h',int(v*32767)))
ass="""[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Big,DejaVu Sans,64,&H00FFFFFF,&H000000FF,&H00000000,&H64000000,-1,0,0,0,100,100,2,0,1,2,2,8,40,40,70,1
Style: Small,DejaVu Sans,34,&H00FFE5CC,&H000000FF,&H00000000,&H64000000,-1,0,0,0,100,100,4,0,1,2,2,8,40,40,150,1
Style: Beat,DejaVu Sans,40,&H00FFFFFF,&H000000FF,&H00000000,&H64000000,-1,0,0,0,100,100,6,0,1,2,2,2,40,40,90,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:01.00,0:00:03.00,Beat,,0,0,0,,TITANIUM
Dialogue: 0,0:00:03.20,0:00:06.00,Beat,,0,0,0,,SAPPHIRE DISPLAY
Dialogue: 0,0:00:06.20,0:00:10.00,Beat,,0,0,0,,CHIP  •  BATTERY  •  SENSOR
Dialogue: 0,0:00:12.00,0:00:15.00,Big,,0,0,0,,AURA Watch
Dialogue: 0,0:00:12.00,0:00:15.00,Small,,0,0,0,,Precision in Motion
"""
open(f"{D}/text.ass","w").write(ass)
out=os.path.expanduser("~/workspace/your_files/aura-watch-ad.mp4")
cmd=["ffmpeg","-y","-v","error","-framerate","24","-i",f"{D}/frames/f_%04d.png","-i",f"{D}/audio.wav",
 "-vf",f"scale=720:1280:flags=lanczos,ass={D}/text.ass,format=yuv420p",
 "-c:v","libx264","-crf","19","-preset","medium","-c:a","aac","-b:a","160k","-shortest",out]
print(subprocess.run(cmd,capture_output=True,text=True).stderr[-2000:])
print("final",out)
