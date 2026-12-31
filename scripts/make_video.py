#!/usr/bin/env python3
"""Generate the free PLOSIIVE animated ASCII/math background video with ffmpeg + ASS."""
import os, random, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "video", "bg.mp4")
TMP = "/tmp/vid"
os.makedirs(TMP, exist_ok=True)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
os.makedirs("/tmp/vid/fonts", exist_ok=True)
if not os.path.exists("/tmp/vid/fonts/font.ttf"):
    try:
        import urllib.request
        req = urllib.request.Request("https://raw.githubusercontent.com/google/fonts/main/ofl/vt323/VT323-Regular.ttf", headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            open("/tmp/vid/fonts/font.ttf", "wb").write(r.read())
    except Exception as e:
        print("font download failed:", e)
W, H, FPS, DUR = 640, 360, 12, 24
random.seed(7)
chars = list("0123456789") + list("ABCDEFGHIJKLMNOPQRSTUVWXYZ") + list("+-*/=<>%^~|#@&?!:;()[]{}") + ["∑","∫","π","√","∞","≈","≠","≤","≥","±","×","÷","Δ","θ","λ","μ","σ","φ","Ω","α","β","γ","∂","∇"]
colors = ["&H00FF4FE0","&H00FFD93D","&H00FF7A3D","&H003DFF9E","&H003DD9FF","&H00FF5CE1","&H00C8FF3D","&H00FFFFFF","&H008A7BFF","&H00FF4D6D"]
def ts(t):
    h=int(t//3600); m=int(t%3600//60); s=t%60
    return f"{h}:{m:02d}:{s:05.2f}"
lines=[]
lines.append("[Script Info]\nScriptType: v4.00+\nPlayResX: 640\nPlayResY: 360\nWrapStyle: 2\nScaledBorderAndShadow: yes\n")
lines.append("[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n")
lines.append("Style: S,VT323,20,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1\n")
lines.append("[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
# drifting symbol streams
for i in range(150):
    c = random.choice(chars)
    x = random.randint(0, W)
    y0 = random.randint(-H, H)
    speed = random.uniform(14, 42)
    size = random.choice([12, 15, 18, 22])
    col = random.choice(colors)
    if i % 3 == 0:
        # horizontal drift
        x0 = random.randint(-100, W); y = random.randint(0, H)
        dx = random.choice([-1, 1]) * random.uniform(25, 70)
        x1 = x0 + dx * DUR
        txt = f"{{\\an7\\move({x0},{y},{x1:.0f},{y})\\fs{size}\\c{col}\\alpha&H20&\\t(0,{int(DUR*1000)},\\alpha&H55&)}}{c}{random.choice(chars)}{random.choice(chars)}"
        lines.append(f"Dialogue: 0,{ts(0)},{ts(DUR)},S,,0,0,0,,{txt}\n")
    else:
        y1 = y0 + speed * DUR
        txt = f"{{\\an7\\move({x},{y0},{x},{y1:.0f})\\fs{size}\\c{col}\\alpha&H30&\\t(0,{int(DUR*1000)},\\alpha&H70&)}}{c}"
        lines.append(f"Dialogue: 0,{ts(0)},{ts(DUR)},S,,0,0,0,,{txt}\n")
open(os.path.join(TMP,"bg.ass"),"w",encoding="utf-8").write("".join(lines))
fc = os.path.join(TMP,"fc.conf")
open(fc,"w").write('<?xml version="1.0"?><!DOCTYPE fontconfigig SYSTEM "fonts.dtd"><fontconfigig><dir>/tmp/vid/fonts</dir><cachedir>/tmp/fontcache</cachedir></fontconfigig>')
env=dict(os.environ, FONTCONFIG_FILE=fc)
cmd=["ffmpeg","-y","-hide_banner","-loglevel","error",
 "-f","lavfi","-i",f"gradients=s=320x180:c0=0x12082b:c1=0x1b0b3a:c2=0x06304a:c3=0x2a0a45:nb_colors=4:speed=0.012:d={DUR}:r={FPS}",
 "-vf",f"scale=320:180,ass=/tmp/vid/bg.ass:fontsdir=/tmp/vid/fonts,scale=640:360:flags=neighbor,gblur=sigma=1.1,eq=brightness=0.02:saturation=1.7",
 "-t",str(DUR),"-c:v","libx264","-preset","slow","-crf","30","-pix_fmt","yuv420p","-movflags","+faststart","-an",OUT]
r=subprocess.run(cmd, env=env, capture_output=True, text=True)
print("ffmpeg rc", r.returncode, r.stderr[-500:])
print("size", os.path.getsize(OUT) if os.path.exists(OUT) else None)
