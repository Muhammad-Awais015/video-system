"""Encode rendered frames + ASS text + synth audio into final MP4s."""
import os, subprocess, sys
BASE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.expanduser("~/workspace/your_files")
HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Big,DejaVu Sans,92,&H00FFFFFF,&H000000FF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,4,2,8,40,40,90,1
Style: Mid,DejaVu Sans,54,&H00FFFFFF,&H000000FF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,3,2,8,40,40,200,1
Style: Huge,DejaVu Sans,118,&H00FFFFFF,&H000000FF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,5,2,8,30,30,80,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
TEXT = {
 1: [("0:00:09.50","0:00:12.00","Big",r"{\fad(300,200)}Coca-Cola"),
     ("0:00:09.80","0:00:12.00","Mid",r"{\fad(300,200)}Taste the Feeling")],
 2: [("0:00:00.40","0:00:02.00","Big",r"{\fad(150,150)}SPLASH!"),
     ("0:00:08.20","0:00:10.00","Big",r"{\fad(200,150)}ICE COLD!"),
     ("0:00:08.50","0:00:10.00","Mid",r"{\fad(200,150)}Coca-Cola")],
 3: [("0:00:00.30","0:00:02.30","Huge",r"{\fad(150,150)\t(0,250,\fscx112\fscy112)}ICE\NCOLD"),
     ("0:00:02.50","0:00:04.50","Huge",r"{\fad(150,150)\t(0,250,\fscx112\fscy112)}ORIGINAL\NTASTE"),
     ("0:00:04.70","0:00:06.70","Big",r"{\fad(150,150)\t(0,250,\fscx112\fscy112)}REAL\NREFRESHMENT"),
     ("0:00:07.00","0:00:10.00","Huge",r"{\fad(250,200)}Coca-Cola"),
     ("0:00:07.40","0:00:10.00","Mid",r"{\fad(250,200)}Taste the Feeling")],
}
NAMES = {1:"coca-cola-template1-cinematic.mp4",
         2:"coca-cola-template2-splash.mp4",
         3:"coca-cola-template3-typography.mp4"}
for t in (1,2,3):
    ass = os.path.join(BASE, f"text_t{t}.ass")
    with open(ass,"w") as f:
        f.write(HEADER)
        for a,b,style,txt in TEXT[t]:
            f.write(f"Dialogue: 0,{a},{b},{style},,0,0,0,,{txt}\n")
    frames = os.path.join(BASE, f"frames_t{t}", "f_%04d.png")
    audio = os.path.join(BASE, f"audio_t{t}.wav")
    out = os.path.join(OUTDIR, NAMES[t])
    cmd = ["ffmpeg","-y","-v","error","-framerate","24","-i",frames,"-i",audio,
           "-vf",f"scale=720:1280:flags=lanczos,ass={ass}",
           "-c:v","libx264","-crf","20","-preset","medium","-pix_fmt","yuv420p",
           "-c:a","aac","-b:a","160k","-shortest",out]
    print("encoding", out); subprocess.run(cmd, check=True)
print("finals done")
