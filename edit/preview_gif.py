"""Low-res GIF preview of a time range (review only, not the final render). Usage: preview_gif.py SRC OUT.gif START END"""
import io, json, os, subprocess, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from overlay import layer_at, zoom_at, apply_zoom, W, H
SRC, OUT, A, B = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
plan = json.load(open(os.path.join(os.path.dirname(__file__), "plan.json")))
vf = ("hflip," if plan["flip_horizontal"] else "") + f"scale={W}:{H},fps=15"
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(A), "-to", str(B), "-i", SRC, "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
n = len(raw) // (W * H * 3); frames = []
for i in range(n):
    t = A + i / 15
    im = Image.frombuffer("RGB", (W, H), raw[i * W * H * 3:(i + 1) * W * H * 3])
    z = zoom_at(plan, t)
    if z: im = apply_zoom(im, z)
    l = layer_at(plan, t)
    if l: im = Image.alpha_composite(im.convert("RGBA"), l).convert("RGB")
    frames.append(im.resize((360, 640)))
frames[0].save(OUT, save_all=True, append_images=frames[1:], duration=67, loop=0)
