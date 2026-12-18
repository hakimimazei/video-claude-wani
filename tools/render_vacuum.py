# Vacuum Wireless Ringan Murah — 2 video (A, B). Guna: WORK=<folder> python3 tools/render_vacuum.py A|B mock|render
# WORK perlu ada: raw/a.mov, raw/b.mov, raw/IMG_0990.MOV (B-roll), raw/feedback.png, fonts/Fredoka.ttf
import os, sys, subprocess, numpy as np, wave
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = os.environ.get("WORK", "./work/").rstrip("/") + "/"
VID, MODE = sys.argv[1], sys.argv[2]
O = S + f"ov{VID}/"; os.makedirs(O, exist_ok=True)
W, H, FPS = 1080, 1920, 30
EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)

def font(sz, w=600):
    f = ImageFont.truetype(S + "fonts/Fredoka.ttf", sz)
    f.set_variation_by_axes([w if a['name'] in (b'Weight', 'Weight') else a['default'] for a in f.get_variation_axes()])
    return f
def emoji(ch, size):
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0)); ImageDraw.Draw(im).text((0, 0), ch, font=EMO, embedded_color=True)
    im = im.crop(im.getbbox()); return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)
D = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
WHITE, YEL = (255, 255, 255), (255, 214, 64)

def caption(parts, sz=56, em=None, em_left=False):
    """parts: [(teks, warna)] — tiada kotak; putih + outline nipis + bayang lembut."""
    f = font(sz, 600); sp = D.textlength(" ", font=f)
    ws = [D.textlength(t, font=f) for t, _ in parts]; tw = sum(ws) + sp * (len(parts) - 1)
    es = int(sz * 0.95); gap = 14
    w = int(tw + (es + gap if em else 0)) + 40; h = int(sz * 1.7)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    x0 = 20 + (es + gap if em and em_left else 0)
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh); x = x0
    for (t, c), tw_ in zip(parts, ws):
        ds.text((x + 2, h / 2 + 4), t, font=f, fill=(0, 0, 0, 150), anchor="lm", stroke_width=4, stroke_fill=(0, 0, 0, 150)); x += tw_ + sp
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(im); x = x0
    for (t, c), tw_ in zip(parts, ws):
        d.text((x, h / 2), t, font=f, fill=c, anchor="lm", stroke_width=3, stroke_fill=(40, 30, 30)); x += tw_ + sp
    if em:
        e = emoji(em, es); ex = 20 if em_left else int(x0 + tw + gap)
        im.alpha_composite(e, (ex, (h - e.height) // 2))
    return im

def photo(path, w=600):
    p = Image.open(path).convert("RGB"); p = p.resize((w, int(w * p.height / p.width)), Image.LANCZOS)
    b = 12; card = Image.new("RGBA", (p.width + 2 * b, p.height + 2 * b), (0, 0, 0, 0))
    m = Image.new("L", card.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, card.width - 1, card.height - 1), 28, fill=255)
    card.paste((255, 255, 255, 255), (0, 0), m)
    m2 = Image.new("L", p.size, 0); ImageDraw.Draw(m2).rounded_rectangle((0, 0, p.width - 1, p.height - 1), 20, fill=255)
    card.paste(p, (b, b), m2); card = card.rotate(-3, resample=Image.BICUBIC, expand=True)
    out = Image.new("RGBA", (card.width + 60, card.height + 60), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 110), (30, 40), card.split()[3])
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); out.alpha_composite(card, (30, 30)); return out

# ---------------- pelan setiap video (masa = masa SUMBER raw) ----------------
TITLE = ["Vacuum Wireless", "Ringan Murah"]
if VID == "A":
    RAW = "a.mov"
    SEG = [(1.5, 8.75), (11.75, 21.4), (23.05, 38.2), (39.35, 57.15), (59.15, 67.8)]
    BROLL = [(30.0, 35.65, 1.6)]   # (mula, tamat, offset dalam B-roll)
    PHOTO = []                     # (mula, tamat, y)
    T0 = 1.5                       # tajuk mula
    T_END = 6.6
    C = [  # (mula, tamat, parts, emoji, y)
        (12.40, 15.45, [("Wireless", YEL)], "⚡", 1120),
        (14.20, 15.45, [("Tak payah sambung plug", WHITE)], "🔌", 1200),
        (15.90, 18.90, [("Charge sampai", WHITE), ("full", YEL)], "🔋", 1160),
        (19.00, 24.20, [("Tekan je,", WHITE), ("terus on", YEL)], "👆", 1160),
        (25.60, 29.20, [("Suction", YEL), ("power", YEL)], "💨", 1120),
        (26.30, 29.20, [("Sedut segala kotoran", WHITE)], "🧹", 1200),
        (28.24, 29.20, [("(segala dosa sekali)", WHITE)], "🤭", 1280),
        (36.50, 41.20, [("Sangat-sangat", WHITE), ("ringan", YEL)], "🪶", 1160),
        (44.30, 52.30, [("Dapat banyak kepala", YEL)], "🎁", 1080),
        (46.48, 52.30, [("Saiz besar", WHITE)], "✅", 1160),
        (47.40, 52.30, [("Saiz kecil", WHITE)], "✅", 1230),
        (48.40, 52.30, [("Celah-celah", WHITE)], "✅", 1300),
        (50.90, 52.30, [("Karpet", WHITE)], "✅", 1370),
        (61.58, 65.60, [("Wireless", WHITE)], "✅", 1120),
        (62.90, 65.60, [("Ringan", WHITE)], "✅", 1190),
        (64.40, 65.60, [("Murah", YEL)], "✅", 1260),
        (65.70, 67.80, [("Tengok beg kuning", WHITE)], "👇", 1180),
    ]
else:
    RAW = "b.mov"
    SEG = [(1.0, 12.15), (14.75, 18.95), (20.2, 33.2), (37.05, 40.45), (44.0, 46.6), (48.2, 52.75), (66.1, 83.3)]
    BROLL = [(66.1, 71.3, 8.0)]
    PHOTO = [(24.0, 27.15, 960)]
    T0 = 1.0
    T_END = 4.15
    C = [
        (4.20, 5.60, [("Dah tak guna penyapu", WHITE)], "🧹", 1160),
        (8.00, 12.10, [("Lagi mudah", WHITE)], "✅", 1120),
        (8.86, 12.10, [("Lagi senang", WHITE)], "✅", 1190),
        (10.08, 12.10, [("Sedut rambut atas lantai", YEL)], None, 1270),
        (17.98, 18.95, [("Musim luruh", WHITE)], "🍂", 1160),
        (24.00, 27.15, [("Rambut gugur merata", WHITE)], "😩", 870),
        (28.68, 31.50, [("Wireless", WHITE)], "✅", 1120),
        (29.64, 31.50, [("Ringan", WHITE)], "✅", 1190),
        (30.40, 31.50, [("Murah", YEL)], "✅", 1260),
        (31.88, 33.20, [("Sangat ringan", WHITE)], "🪶", 1160),
        (37.66, 40.45, [("Power sedut", WHITE), ("kuat", YEL)], "💨", 1160),
        (44.06, 46.60, [("Tekan je", WHITE)], "👆", 1160),
        (51.04, 52.75, [("Power kuat", YEL)], "💪", 1160),
        (66.26, 71.30, [("Sedut kotoran lantai", WHITE)], "✨", 1160),
        (73.40, 76.00, [("Sedut senang je", WHITE)], "✅", 1120),
        (75.14, 76.00, [("Tak payah susah-susah", WHITE)], "😌", 1200),
        (78.46, 81.00, [("Ringan", WHITE)], "✅", 1120),
        (79.22, 81.00, [("Murah", YEL)], "✅", 1190),
        (80.04, 81.00, [("Wireless", WHITE)], "✅", 1260),
        (82.20, 83.30, [("Tekan beg kuning", WHITE)], "👇", 1180),
    ]

# peta masa sumber -> masa output (selepas cut)
def m(t, end=False):
    acc = 0.0
    for a, b in SEG:
        if a <= t <= b: return acc + (t - a)
        if t < a: return acc  # dalam bahagian yang dipotong -> mula segmen seterusnya
        acc += b - a
    return acc
DUR = sum(b - a for a, b in SEG)

# ---------------- tajuk typing ----------------
TF = font(88, 700); TY = [930, 1045]
TYPE_START, CPS = 0.15, 16.0  # aksara sesaat
def title_frame(n):
    """n = bilangan aksara ditaip"""
    im = Image.new("RGBA", (W, 260), (0, 0, 0, 0)); sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(im); ds = ImageDraw.Draw(sh); left = n; cur = None
    for i, line in enumerate(TITLE):
        k = max(0, min(len(line), left)); left -= len(line); s = line[:k]
        full_w = D.textlength(line, font=TF); x = (W - full_w) / 2; y = 60 + i * 115
        col = YEL if i == 1 else WHITE
        ds.text((x + 3, y + 6), s, font=TF, fill=(0, 0, 0, 170), anchor="lm", stroke_width=4, stroke_fill=(0, 0, 0, 170))
        d.text((x, y), s, font=TF, fill=col, anchor="lm", stroke_width=3, stroke_fill=(40, 30, 30))
        if 0 < k < len(line) or (k == 0 and cur is None and left + len(line) > 0): cur = (x + D.textlength(s, font=TF) + 6, y)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0)); out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6))); out.alpha_composite(im)
    return out, cur
NCH = sum(len(l) for l in TITLE)
TYPE_DONE = TYPE_START + NCH / CPS

# ---------------- bunyi ----------------
SR = 48000
def env(n, dec): return np.exp(-np.arange(n) / SR / dec)
def tring():  # chime berkilau naik ~ "tringgg"
    n = int(SR * 2.0); y = np.zeros(n); t = np.arange(n) / SR
    for i, fr in enumerate([1568, 2093, 2637, 3136, 4186]):
        o = int(SR * 0.045 * i); tt = t[:n - o]
        tone = np.sin(2 * np.pi * fr * tt) + 0.3 * np.sin(2 * np.pi * fr * 2.01 * tt)
        y[o:] += tone * env(n - o, 0.55) * (1 + 0.25 * np.sin(2 * np.pi * 11 * tt)) * (0.9 - 0.1 * i)
    for dl, g in [(0.09, 0.35), (0.19, 0.2), (0.31, 0.1)]:  # gema lembut
        o = int(SR * dl); y[o:] += g * y[:n - o]
    return y / np.abs(y).max() * 0.55
def ding():
    n = int(SR * 1.3); t = np.arange(n) / SR
    y = (np.sin(2 * np.pi * 1318.5 * t) + 0.45 * np.sin(2 * np.pi * 2637 * t) * env(n, 0.25) / env(n, 0.8)
         + 0.2 * np.sin(2 * np.pi * 3637 * t) * env(n, 0.12) / env(n, 0.8)) * env(n, 0.8)
    y[:int(SR * 0.003)] *= np.linspace(0, 1, int(SR * 0.003))
    return y / np.abs(y).max() * 0.6
def tick():
    n = int(SR * 0.025); r = np.random.default_rng(len(O)).standard_normal(n)
    return np.convolve(r, [1, -0.9], "same") * env(n, 0.004) * 0.12
def sfx_track():
    y = np.zeros(int(SR * (DUR + 2)))
    def put(clip, at):
        o = int(at * SR); y[o:o + len(clip)] += clip[:len(y) - o]
    for i in range(NCH): put(tick(), m(T0) + TYPE_START + i / CPS)
    put(tring(), m(T0) + TYPE_DONE)
    for a, b, _y in PHOTO: put(ding(), m(a))
    return y
def wav(path, y):
    with wave.open(path, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())

# ---------------- senarai overlay (masa output) ----------------
ITEMS = []  # (img, x, y, a, b)
for k, (a, b, parts, em, y) in enumerate(C):
    im = caption(parts, 56, em); ITEMS.append((im, (W - im.width) // 2, y, m(a), m(b)))
PH = photo(S + "raw/feedback.png")
for a, b, y in PHOTO: ITEMS.append((PH, (W - PH.width) // 2, y, m(a), m(b)))

def alpha_rise(t, a, b):
    if t < a or t > b: return None
    al = min(1, (t - a) / 0.25, (b - t) / 0.2); dy = 28 * max(0, 1 - (t - a) / 0.25); return max(0, al), dy

def compose(base, t):
    """base: frame PIL RGBA pada masa output t"""
    ta = t - m(T0)
    if 0 <= ta <= m(T_END) - m(T0) + 0.3:
        n = int(max(0, ta - TYPE_START) * CPS); n = min(NCH, n)
        tim, cur = title_frame(n)
        if cur and int(ta * 2.5) % 2 == 0:
            ImageDraw.Draw(tim).rounded_rectangle((cur[0], cur[1] - 40, cur[0] + 6, cur[1] + 40), 3, fill=(255, 255, 255, 230))
        fo = min(1, (m(T_END) - m(T0) + 0.3 - ta) / 0.3)
        if fo < 1: tim.putalpha(tim.split()[3].point(lambda v: int(v * fo)))
        base.alpha_composite(tim, (0, TY[0] - 60))
    for im, x, y, a, b in ITEMS:
        r = alpha_rise(t, a, b)
        if r:
            al, dy = r; o = im if al >= 1 else im.copy()
            if al < 1: o.putalpha(o.split()[3].point(lambda v: int(v * al)))
            base.alpha_composite(o, (x, int(y + dy)))
    return base

def src_time(t):
    acc = 0.0
    for a, b in SEG:
        if t <= acc + (b - a): return a + (t - acc)
        acc += b - a
    return SEG[-1][1]
def grab(path, ts, rot=False):
    out = O + "_g.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ts:.3f}", "-i", path, "-frames:v", "1", "-vf", f"scale={W}:{H}", out], check=True)
    return Image.open(out).convert("RGBA")

if MODE == "mock":
    wav(O + "sfx.wav", sfx_track())
    # masa mockup: tajuk (separuh taip + siap), setiap caption bila penuh, foto, b-roll
    times = [m(T0) + TYPE_START + 6 / CPS, m(T0) + TYPE_DONE + 0.4]
    for im, x, y, a, b in ITEMS: times.append(min(b - 0.05, a + 0.35))
    for a, b, off in BROLL: times.append(m(a) + 1.0)
    times = sorted(set(round(t, 2) for t in times))
    # buang yang sama (caption bertingkat: ambil frame terakhir sahaja dalam kumpulan)
    keep = []
    for t in times:
        if keep and t - keep[-1] < 0.6: keep[-1] = t
        else: keep.append(t)
    frames = []
    for t in keep:
        st = src_time(t); fr = grab(S + "raw/" + RAW, st)
        for a, b, off in BROLL:
            if m(a) <= t <= m(b): fr = grab(S + "raw/IMG_0990.MOV", off + (t - m(a)))
        fr = compose(fr, t); d = ImageDraw.Draw(fr)
        d.text((24, 24), f"{int(t // 60)}:{t % 60:04.1f}", font=font(44, 600), fill=YEL, stroke_width=3, stroke_fill="black")
        frames.append(fr.convert("RGB"))
    for i, f in enumerate(frames): f.save(O + f"mock_{i:02d}.jpg", quality=88)
    cols = 5; th = [f.resize((360, 640)) for f in frames]; rows = (len(th) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 360, rows * 640), "black")
    for i, f in enumerate(th): sheet.paste(f, ((i % cols) * 360, (i // cols) * 640))
    sheet.save(S + f"mockup_{VID}.jpg", quality=85)
    print("durasi output", round(DUR, 1), "s; frame:", keep)
else:
    # 1) potong + B-roll
    fc = []; n = len(SEG)
    for i, (a, b) in enumerate(SEG):
        fc.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,fps={FPS},scale={W}:{H}[v{i}];[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b-a-0.03:.3f}:d=0.03[a{i}]")
    fc.append("".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[cv][ca]")
    prev = "cv"
    for j, (a, b, off) in enumerate(BROLL):
        d = m(b) - m(a)
        fc.append(f"[1:v]trim={off}:{off + d},setpts=PTS-STARTPTS+{m(a):.3f}/TB,fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}[br{j}]")
        fc.append(f"[{prev}][br{j}]overlay=eof_action=pass:enable='between(t,{m(a):.3f},{m(b):.3f})'[bv{j}]"); prev = f"bv{j}"
    wav(O + "sfx.wav", sfx_track())
    fc.append(f"[ca][2:a]amix=inputs=2:normalize=0:duration=first[aout]")
    open(O + "fc1.txt", "w").write(";\n".join(fc))
    mid = O + "cut.mov"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", S + "raw/" + RAW, "-i", S + "raw/IMG_0990.MOV", "-i", O + "sfx.wav",
                    "-filter_complex_script", O + "fc1.txt", "-map", f"[{prev}]", "-map", "[aout]", "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-c:a", "pcm_s16le", mid], check=True)
    # 2) overlay teks frame-by-frame (pipe)
    out = S + f"Vacuum_Wireless_{VID}.mp4"
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", mid, "-f", "rawvideo", "-pix_fmt", "rgba", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", mid,
                            "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    fi = 0; sz = W * H * 4
    while True:
        buf = dec.stdout.read(sz)
        if len(buf) < sz: break
        fr = Image.frombuffer("RGBA", (W, H), buf, "raw", "RGBA", 0, 1).copy()
        enc.stdin.write(compose(fr, fi / FPS).tobytes()); fi += 1
    enc.stdin.close(); enc.wait(); print("siap", out)
