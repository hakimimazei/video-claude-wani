"""Review mockups only (NOT the final render): contact sheet of stills + small GIF of the hook."""
import json, os, subprocess, sys, io
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from overlay import layer_at, zoom_at, apply_zoom, W, H
SRC, OUT = sys.argv[1], sys.argv[2]
plan = json.load(open(os.path.join(os.path.dirname(__file__), "plan.json")))
def frame(t):
    vf = "hflip," if plan["flip_horizontal"] else ""
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t}", "-i", SRC, "-frames:v", "1", "-vf", vf + "scale=1080:1920",
                        "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    im = Image.open(io.BytesIO(b)).convert("RGBA")
    z = zoom_at(plan, t)
    if z: im = apply_zoom(im, z)
    l = layer_at(plan, t)
    return Image.alpha_composite(im, l) if l else im
os.makedirs(OUT, exist_ok=True)
times = [2.4, 3.3, 4.2, 5.0] + [round(min(c["end"] - 0.1, c["start"] + 0.9), 2) for c in plan["captions"][1:]]
times[-2] = 43.0  # kebaya fully in
thumbs = []
for i, t in enumerate(times):
    im = frame(t).convert("RGB"); im.save(f"{OUT}/still_{i:02d}_{t:05.2f}s.jpg", quality=85)
    thumbs.append(im.resize((360, 640)))
cols = 4; rows = (len(thumbs) + cols - 1) // cols
sheet = Image.new("RGB", (360 * cols, 640 * rows), "white")
for i, th in enumerate(thumbs): sheet.paste(th, ((i % cols) * 360, (i // cols) * 640))
sheet.save(f"{OUT}/contact_sheet.jpg", quality=85)
gif = [frame(t / 15).convert("RGB").resize((360, 640)) for t in range(0, 45)]
gif[0].save(f"{OUT}/hook_preview.gif", save_all=True, append_images=gif[1:], duration=66, loop=0)
print("done")
