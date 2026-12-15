"""Render satu video Nivea: cut, b-roll tekstur, intro typing + tring, caption point.
python3 render.py <config.py> [--stills]"""
import sys, os, subprocess, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W = os.path.dirname(os.path.abspath(__file__)) + "/../"
cfg = {}
exec(open(sys.argv[1]).read(), cfg)
STILLS = "--stills" in sys.argv
NAME = cfg["NAME"]; RAW = W + cfg["RAW"]; OUT = W + NAME + "/"; os.makedirs(OUT + "ov", exist_ok=True)
SEGS = cfg["SEGS"]          # [(a,b)] raw time yang disimpan
BROLL = cfg.get("BROLL", [])  # [(t0,t1 raw main, srcfile, src_start)]
PTS = cfg["POINTS"]         # [(groupStart?, [(text, t_raw)], y0)]

def m(t):  # raw -> output time
    off = 0
    for a, b in SEGS:
        if t < a: return off
        if t <= b: return off + t - a
        off += b - a
    return off
DUR = sum(b - a for a, b in SEGS)

def font(w, sz): return ImageFont.truetype(W + f"fonts/Poppins-{w}.ttf", sz)
def textimg(txt, f, pad=40):
    D = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    bb = D.textbbox((0, 0), txt, font=f); tw, th = bb[2], bb[3]
    im = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    ds.text((pad + 2, pad + 4), txt, font=f, fill=(0, 0, 0, 200), stroke_width=3, stroke_fill=(0, 0, 0, 200))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
    ImageDraw.Draw(im).text((pad, pad), txt, font=f, fill="white")
    return im

items = []  # (png, x, y, a, b, kind)
# ---- intro typing ----
TITLE = "Nivea Body Serum"; TF = font("ExtraBold", cfg.get("TSIZE", 84)); TY = cfg.get("TITLE_Y", 260)
full = textimg(TITLE + "|", TF); x0 = (1080 - full.width) // 2
t = cfg.get("TYPE_START", 0.15); step = 0.065
for k in range(1, len(TITLE) + 1):
    im = textimg(TITLE[:k] + "|", TF)
    n = f"t{k}"; im.save(OUT + "ov/" + n + ".png")
    items.append((n, x0, TY, t, t + step, "type")); t += step
TYPE_END = t
fin = textimg(TITLE, TF); fin.save(OUT + "ov/tfin.png")
TITLE_END = cfg.get("TITLE_END", 3.2)
items.append(("tfin", x0, TY, TYPE_END, TITLE_END, "title"))
# ---- points ----
PF = font("Bold", cfg.get("PSIZE", 48)); BF = font("ExtraBold", cfg.get("BSIZE", 60))
BIG = set(cfg.get("BIG", []))
groups = PTS
for gi, (lines, y0) in enumerate(groups):
    gend = m(groups[gi + 1][0][0][1]) - 0.05 if gi + 1 < len(groups) else DUR
    gend = cfg.get("GEND", {}).get(gi, gend)
    yy = y0
    for li, (txt, tr) in enumerate(lines):
        big = txt in BIG
        im = textimg(txt, BF if big else PF); n = f"p{gi}_{li}"; im.save(OUT + "ov/" + n + ".png")
        a = m(tr) - 0.05
        items.append((n, (1080 - im.width) // 2, yy, a, min(gend, DUR), "pop"))
        yy += 80 if big else 64

# ---- pass 1: cut + broll ----
cut = OUT + "cut.mp4"
if not os.path.exists(cut) or cfg.get("RECUT"):
    args = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", RAW]
    fc = []; cat = ""
    for i, (a, b) in enumerate(SEGS):
        fc.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,fps=30,scale=1080:1920,setsar=1[v{i}]")
        fc.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b-a-0.03:.3f}:d=0.03[a{i}]")
        cat += f"[v{i}][a{i}]"
    fc.append(f"{cat}concat=n={len(SEGS)}:v=1:a=1[cv][ca]")
    prev = "cv"
    for j, (t0, t1, src, ss) in enumerate(BROLL, 1):
        o0, o1 = m(t0), m(t1); d = o1 - o0
        args += ["-ss", str(ss), "-t", f"{d:.3f}", "-i", W + src]
        fc.append(f"[{j}:v]fps=30,scale=1080:1920,setsar=1,setpts=PTS-STARTPTS+{o0:.3f}/TB[b{j}]")
        fc.append(f"[{prev}][b{j}]overlay=0:0:eof_action=pass:enable='between(t,{o0:.3f},{o1:.3f})'[bv{j}]"); prev = f"bv{j}"
    open(OUT + "fc1.txt", "w").write(";".join(fc))
    args += ["-filter_complex_script", OUT + "fc1.txt", "-map", f"[{prev}]", "-map", "[ca]",
             "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", cut]
    subprocess.run(args, check=True)

with open(OUT + "timeline.txt", "w") as f:
    f.write(f"DUR {DUR:.2f}\n")
    for n, x, y, a, b, k in items:
        if k != "type": f.write(f"{a:6.2f}-{b:6.2f} {k} {n} y={y}\n")
    for t0, t1, src, ss in BROLL: f.write(f"BROLL {m(t0):.2f}-{m(t1):.2f} {src}@{ss}\n")

def still(t, path):
    fr = OUT + "_f.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", cut, "-frames:v", "1", fr], check=True)
    im = Image.open(fr).convert("RGBA")
    for n, x, y, a, b, k in items:
        if a <= t < b: im.alpha_composite(Image.open(OUT + "ov/" + n + ".png"), (x, y))
    im.convert("RGB").save(path)

if STILLS:
    ts = sorted(set([TYPE_END - 0.4, TYPE_END + 0.5] + [b - 0.1 for *_, b, k in [(i[0], i[1], i[2], i[3], i[4], i[5]) for i in items] if k == "pop"]))
    paths = []
    for i, tt in enumerate(ts):
        p = OUT + f"still_{i:02d}.jpg"; still(tt, p); paths.append(p)
    ims = [Image.open(p).resize((270, 480)) for p in paths]
    cols = 6; rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 270, rows * 480), "black")
    for i, im in enumerate(ims):
        ImageDraw.Draw(im).text((6, 4), f"{ts[i]:.1f}s", fill="yellow", font=font("Bold", 22)); sheet.paste(im, ((i % cols) * 270, (i // cols) * 480))
    sheet.save(OUT + "stills_sheet.jpg"); print("stills", len(ts)); sys.exit()

# ---- pass 2: overlays + tring ----
args = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", cut, "-i", W + "tring.wav"]
fc = []; prev = "0:v"
for i, (n, x, y, a, b, k) in enumerate(items, 2):
    d = b - a
    args += ["-loop", "1", "-framerate", "30", "-t", f"{d + 0.05:.3f}", "-i", OUT + "ov/" + n + ".png"]
    if k == "pop":
        fo = min(0.2, d / 3)
        fc.append(f"[{i}:v]format=rgba,fade=t=in:st=0:d=0.25:alpha=1,fade=t=out:st={d - fo:.3f}:d={fo:.3f}:alpha=1,setpts=PTS+{a:.3f}/TB[o{i}]")
        ye = f"'{y}+22*max(0\\,1-(t-{a:.3f})/0.25)'"
    elif k == "title":
        fc.append(f"[{i}:v]format=rgba,fade=t=out:st={d - 0.3:.3f}:d=0.3:alpha=1,setpts=PTS+{a:.3f}/TB[o{i}]"); ye = str(y)
    else:
        fc.append(f"[{i}:v]format=rgba,setpts=PTS+{a:.3f}/TB[o{i}]"); ye = str(y)
    fc.append(f"[{prev}][o{i}]overlay=x={x}:y={ye}:eof_action=pass:enable='between(t,{a:.3f},{b:.3f})'[v{i}]"); prev = f"v{i}"
dl = int(TYPE_END * 1000)
fc.append(f"[1:a]volume={cfg.get('TRING_VOL', 0.8)},adelay={dl}|{dl}[tr];[0:a][tr]amix=inputs=2:duration=first:normalize=0[aout]")
open(OUT + "fc2.txt", "w").write(";".join(fc))
final = W + "out/" + NAME + ".mp4"; os.makedirs(W + "out", exist_ok=True)
args += ["-filter_complex_script", OUT + "fc2.txt", "-map", f"[{prev}]", "-map", "[aout]", "-c:v", "libx264", "-preset", "medium",
         "-crf", "22", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", final]
subprocess.run(args, check=True); print(final)
