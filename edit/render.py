"""Final render: flip + halal zoom + overlays, keep original audio. Usage: render.py SRC OUT.mp4"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from overlay import layer_at, zoom_at, apply_zoom, W, H
SRC, OUT = sys.argv[1], sys.argv[2]
plan = json.load(open(os.path.join(os.path.dirname(__file__), "plan.json")))
if "--no-flip" in sys.argv: plan["flip_horizontal"] = False
FPS = 30
vf = ("hflip," if plan["flip_horizontal"] else "") + f"scale={W}:{H},fps={FPS}"
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-i", SRC, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
n, size = 0, W * H * 3
while True:
    buf = dec.stdout.read(size)
    if len(buf) < size: break
    t = n / FPS
    im = Image.frombuffer("RGB", (W, H), buf)
    z = zoom_at(plan, t)
    if z: im = apply_zoom(im, z)
    l = layer_at(plan, t)
    if l: im = Image.alpha_composite(im.convert("RGBA"), l).convert("RGB")
    enc.stdin.write(im.tobytes()); n += 1
    if n % 150 == 0: print(f"{t:.1f}s", flush=True)
enc.stdin.close(); enc.wait(); dec.wait()
print("frames", n)
