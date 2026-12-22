# Cadar 3D (2 video): pelan caption/design/feedback + mockup still.
# Guna: WORK=<folder ada raw/> python3 tools/edit_cadar.py v1|v2 mock|render
# Masa dalam PLANS = masa RAW. "cuts" = bahagian yang dibuang; label mockup guna masa selepas cut.
# Bunyi tring: sama macam tring() dalam tools/edit_sabun.py (branch claude/affectionate-fermat-mmbzkc).
import os, sys, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = os.environ["WORK"].rstrip("/") + "/"
O = S + "out/"; os.makedirs(O, exist_ok=True)
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../fonts/Fredoka.ttf")
EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
D = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
W, H = 1080, 1920
NAVY, WHITE, YEL = (38, 42, 66), (255, 255, 255), (255, 222, 120)

def font(sz, w=600):
    f = ImageFont.truetype(FONT, sz)
    f.set_variation_by_axes([w if a["maximum"] > 200 and a["minimum"] >= 300 else 100 for a in f.get_variation_axes()])
    return f

def emoji(ch, size):
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), ch, font=EMO, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)

def cap(txt, sz=52, em=None, col=WHITE):
    f = font(sz); tw = int(D.textlength(txt, font=f)); es = int(sz * .95); pad = 24
    w, h = tw + 2 * pad + (es + 16 if em else 0), int(sz * 1.8)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); sh = im.copy(); st = max(3, round(sz * .1))
    ImageDraw.Draw(sh).text((pad, h / 2 + 5), txt, font=f, fill=(20, 22, 40, 150), anchor="lm", stroke_width=st, stroke_fill=(20, 22, 40, 150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(im).text((pad, h / 2), txt, font=f, fill=col, anchor="lm", stroke_width=st, stroke_fill=NAVY)
    if em:
        e = emoji(em, es); x, y = pad + tw + 14, (h - e.height) // 2
        m = Image.new("L", im.size, 0); m.paste(e.getchannel("A"), (x, y)); m = m.filter(ImageFilter.MaxFilter(2 * st + 1))
        im.paste(NAVY + (255,), (0, 0), m); im.alpha_composite(e, (x, y))  # outline sama macam tulisan
    return im

def card(c, width, r=28, border=0, rot=0):
    c = c.convert("RGBA"); c = c.resize((width, int(c.height * width / c.width)), Image.LANCZOS)
    w, h = c.width + 2 * border, c.height + 2 * border
    b = Image.new("RGBA", (w, h), (255, 255, 255, 255)); b.paste(c, (border, border))
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); b.putalpha(m)
    out = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0)); sh = out.copy()
    ImageDraw.Draw(sh).rounded_rectangle((30, 40, 30 + w, 40 + h), r, fill=(0, 0, 0, 120))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); out.alpha_composite(b, (30, 30))
    return out.rotate(rot, Image.BICUBIC, expand=True) if rot else out

def shot(n): return Image.open(f"{S}raw/IMG_{n}.PNG").convert("RGB")
def design(n, width=520, rot=0): return card(shot(n).crop((0, 726, 1206, 1912)), width, 34, 12, rot)
def feedback(n, crop, marks, width=800):
    c = shot(n).crop(crop).convert("RGBA"); hl = Image.new("RGBA", c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(hl)
    for a, b, x, y in marks: d.rounded_rectangle((a - crop[0], b - crop[1], x - crop[0], y - crop[1]), 8, fill=(255, 222, 60, 120))
    return card(Image.alpha_composite(c, hl), width, 28, 10)

IMG = {
 "bunga": lambda: design(8090, rot=2), "teddy": lambda: design(8089, rot=-2),
 "tom": lambda: design(8088, rot=2), "minion": lambda: design(8086, rot=-2), "awan": lambda: design(8087, rot=2),
 "minion_s": lambda: design(8086, 400, 4), "tom_s": lambda: design(8088, 400, -4), "awan_s": lambda: design(8087, 460, 2),
 "getah": lambda: card(shot(8092).crop((610, 1325, 1040, 1775)), 380, 34, 12, 2),
 "fbN": lambda: feedback(8093, (20, 424, 1186, 1268), [(320, 722, 1112, 778), (44, 778, 204, 832)]),
 "fbS": lambda: feedback(8094, (20, 744, 1186, 1590), [(506, 1042, 1108, 1098), (44, 1098, 414, 1152)]),
 "fbY": lambda: feedback(8095, (20, 890, 1186, 1622), [(44, 1024, 682, 1078)]),
}
L, C = 70, "C"
DISC = "*Harga tertakluk kepada perubahan semasa"
# caps: (teks, x, y, mula, tamat, emoji) ; imgs: (nama, x, y, mula, tamat, bunyi)
PLANS = {
 "v1": dict(src="IMG_1071.MOV", end=63.75, cuts=[(41.25, 44.2), (46.62, 49.55), (59.25, 60.05)],
  caps=[
   ("Cantik untuk anak", C, 600, 3.3, 5.8, "🧸"), ("Design 3D", C, 690, 4.14, 5.8, "✨"),
   ("Nampak timbul je", C, 640, 7.76, 9.7, "😍"),
   ("Tengok kat beg kuning", C, 640, 9.9, 11.7, "👇"),
   ("Berkualiti", L, 600, 13.4, 18.4, "✨"), ("Tebal sedang-sedang", L, 690, 14.5, 18.4, "👌"),
   ("Tak nipis", L, 780, 16.54, 18.4, "✅"), ("Tak jarang", L, 870, 17.48, 18.4, "✅"),
   ("Getah keliling", C, 600, 19.14, 22.2, "✅"),
   ("Anak tidur buas pun okay", C, 600, 22.25, 25.2, "😴"), ("Tak terlondeh", C, 690, 22.62, 25.2, "✅"),
   ("Material berkualiti", C, 1150, 28.3, 31.4, "✨"), ("Tak jarang langsung", C, 1240, 30.22, 31.4, "✅"),
   ("Banyak design cantik", C, 560, 32.88, 34.9, "😍"),
   ("Design bunga", L, 520, 34.96, 41.25, "🌷"), ("Design teddy bear", L, 605, 37.34, 41.25, "🧸"),
   ("Design superhero", L, 690, 39.4, 41.25, "🦸"),
   ("Macam-macam design ada", C, 560, 44.25, 46.6, "🤩"),
   ("Cantik", C, 600, 51.5, 54.9, "😍"), ("Berkualiti", C, 690, 52.34, 54.9, "✨"),
   ("Harga tak mahal sangat", C, 780, 53.44, 54.9, "💸"),
   ("Check beg kuning", C, 640, 55.1, 57.9, "👇"), ("Korang dapat harga berapa?", C, 730, 56.2, 57.9, "👀"),
   ("Saiz single", C, 640, 60.9, 63.75, "🛏️"), ("Design bear", C, 730, 62.24, 63.75, "🧸")],
  disc=[(26.6, 31.4), (53.44, 57.9)],
  imgs=[("getah", C, 760, 19.54, 22.2, "ding"), ("fbN", C, 520, 26.6, 31.4, "DING"),
   ("bunga", C, 800, 35.38, 37.8, "ding"), ("teddy", C, 800, 37.92, 39.35, "ding"),
   ("minion_s", 60, 700, 44.3, 46.6, "ding"), ("tom_s", 540, 760, 44.9, 46.6, "ding"), ("awan_s", 270, 1080, 45.5, 46.6, "ding")]),
 "v2": dict(src="IMG_1072.MOV", end=46.75, cuts=[],
  caps=[
   ("Bear nampak timbul", C, 640, 3.2, 5.1, "🧸"), ("Cadar 3D", C, 640, 5.86, 8.2, "✨"),
   ("Bunga", L, 520, 8.88, 13.1, "🌷"), ("Teddy bear", L, 605, 9.84, 13.1, "🧸"),
   ("Superhero", 600, 520, 10.76, 13.1, "🦸"), ("Kartun", 600, 605, 11.9, 13.1, "🤩"),
   ("Semua nampak timbul", C, 1150, 13.28, 16.5, "😍"),
   ("Yang paling best kain dia", C, 560, 16.92, 21.0, "🤍"), ("Tak tebal sangat", C, 650, 18.24, 21.0, "✅"),
   ("Tak nipis sangat", C, 740, 19.32, 21.0, "✅"), ("Sedang-sedang je", C, 830, 20.18, 21.0, "👌"),
   ("Tidur malam tak panas", C, 1090, 21.46, 23.4, "🌙"),
   ("Getah keliling", C, 600, 23.8, 26.0, "✅"),
   ("Tidur buas pun okay", C, 600, 26.1, 28.95, "😴"), ("Tak terlondeh", C, 690, 27.5, 28.95, "✅"),
   ("Tak payah pasang hari-hari", C, 640, 29.12, 31.2, "🙌"),
   ("Saiz Single", C, 560, 32.18, 35.5, "🛏️"), ("1 cadar", C, 650, 33.22, 35.5, "✅"), ("1 sarung bantal", C, 740, 34.32, 35.5, "✅"),
   ("Saiz Queen", C, 560, 37.6, 42.7, "👑"), ("1 cadar", C, 650, 38.92, 42.7, "✅"),
   ("2 sarung bantal", C, 740, 39.85, 42.7, "✅"), ("1 sarung bolster", C, 830, 40.6, 42.7, "✅"),
   ("Check beg kuning", C, 560, 42.8, 46.75, "👇"), ("Semua design lawa-lawa", C, 650, 44.96, 46.75, "😍")],
  disc=[],
  mute=[(39.77, 41.1)], swap=[(39.73, 41.4, "IMG_1071.MOV", 32.6)],  # tersalah sebut "4 sarung bantal" (user sahkan label: 2 bantal + 1 bolster)
  imgs=[("bunga", C, 930, 39.85, 42.7, "ding"), ("bunga", C, 720, 8.88, 9.8, "ding"), ("teddy", C, 720, 9.84, 10.72, "ding"), ("tom", C, 720, 11.9, 12.5, "ding"),
   ("minion", C, 720, 12.5, 13.1, "ding"), ("fbS", C, 520, 13.28, 16.5, "DING"), ("fbY", C, 520, 21.1, 23.4, "DING"),
   ("getah", C, 760, 23.9, 26.0, "ding"), ("awan", C, 800, 44.96, 46.75, "ding")]),
}
T0, TYPE, TEND = .15, 1.7, 3.1
T1, T2 = "Cadar 3D", "Banyak design menarikuu ~"

def out_t(P, t): return t - sum(min(t, b) - a for a, b in P["cuts"] if t > a)
def paste(fr, im, x, y): fr.alpha_composite(im, ((W - im.width) // 2 if x == C else x, y))

def mock(vid):
    P = PLANS[vid]; caps, imgs = P["caps"], P["imgs"]
    ends = sorted({round(c[4], 2) for c in caps} | {round(i[4], 2) for i in imgs})
    ts = [.75, 2.6] + [round(e - .08, 2) for e in ends]
    fs = font(26, 500); shots = []
    for t in ts:
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t}", "-i", S + "raw/" + P["src"], "-frames:v", "1", "-vf", f"scale={W}:{H}",
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
        fr = Image.frombytes("RGB", (W, H), r.stdout).convert("RGBA"); snd = ""
        if t < TEND:
            n = min(len(T1 + T2), int((t - T0) / TYPE * len(T1 + T2))); a, b = T1[:n], T2[:max(0, n - len(T1))]
            for full, s, sz, y, col in ((T1, a, 92, 560, WHITE), (T2, b, 56, 700, YEL)):
                if s: fr.alpha_composite(cap(s, sz, col=col), ((W - cap(full, sz).width) // 2, y))
            snd = "typing..." if n < len(T1 + T2) else "TRINGGG~"
        for n, x, y, a, b, s in imgs:
            if a <= t < b: paste(fr, IMG[n](), x, y); snd = {"DING": "dingg", "ding": "ding (perlahan)"}[s]
        for txt, x, y, a, b, em in caps:
            if a <= t < b: paste(fr, cap(txt, 52, em), x, y)
        if any(a <= t < b for a, b in P["disc"]): paste(fr, cap(DISC, 34), C, 1400)
        o = out_t(P, t); s = Image.new("RGB", (460, 862), (24, 24, 30)); s.paste(fr.convert("RGB").resize((450, 800), Image.LANCZOS), (5, 5))
        ImageDraw.Draw(s).text((12, 832), f"{int(o//60)}:{o%60:04.1f}  {snd}", font=fs, fill=(255, 222, 120), anchor="lm"); shots.append(s)
        fr.convert("RGB").save(f"{O}{vid}_{t:05.2f}.jpg", quality=90)
    cols = 5; sheet = Image.new("RGB", (cols * 460, math.ceil(len(shots) / cols) * 862), (24, 24, 30))
    for i, s in enumerate(shots): sheet.paste(s, (i % cols * 460, i // cols * 862))
    sheet.save(f"{O}Cadar3D_{vid}_mockup.jpg", quality=88); print(vid, len(shots), sheet.size, "durasi", round(out_t(P, P["end"]), 1))


FPS, SR = 30, 48000
def tring(vol):  # sama dengan video sakura
    t = np.arange(int(SR * 1.6)) / SR
    s = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((2093, 1), (3136, .45), (4186, .3), (5274, .15)))
    s *= np.exp(-t * 3.2) * (1 - np.exp(-t * 400)) * (1 + .25 * np.sin(2 * np.pi * 9 * t))
    return s / np.abs(s).max() * .5 * vol

def reader(src, ss=0):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{ss}", "-i", S + "raw/" + src, "-an", "-vf", f"fps={FPS},scale={W}:{H}",
                             "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, bufsize=W * H * 3)
def getf(p):
    b = p.stdout.read(W * H * 3)
    return np.frombuffer(b, np.uint8).reshape(H, W, 3).copy() if len(b) == W * H * 3 else None

def audio(vid, P, keep):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", S + "raw/" + P["src"], "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    for a, b in P.get("mute", []):  # ganti suara dengan bunyi bilik
        room = x[int(41.15 * SR):int(41.45 * SR)]; i, j = int(a * SR), int(b * SR); n = j - i
        amb = np.concatenate([room, room[::-1]] * (n // (2 * len(room)) + 1))[:n]
        f = int(.02 * SR); g = np.ones(n); g[:f] = np.linspace(0, 1, f); g[-f:] = np.linspace(1, 0, f)
        x[i:j] = x[i:j] * (1 - g[:, None]) + amb * g[:, None]
    spf = SR // FPS; segs = []; st = keep[0]; prev = st
    for k in keep[1:] + [None]:
        if k is None or k != prev + 1:
            s = x[st * spf:(prev + 1) * spf].copy(); f = int(.012 * SR)
            s[:f] *= np.linspace(0, 1, f)[:, None]; s[-f:] *= np.linspace(1, 0, f)[:, None]; segs.append(s); st = k
        prev = k
    y = np.concatenate(segs)
    hits = [(T0 + TYPE, .55)] + [(out_t(P, i[3]), .5 if i[5] == "DING" else .22) for i in P["imgs"]]
    for t, v in hits:
        i = int(t * SR); s = tring(v)[:len(y) - i]; y[i:i + len(s)] += s[:, None]
    print(vid, "audio peak", round(float(np.abs(y).max()), 2)); np.clip(y, -.98, .98).astype(np.float32).tofile(f"{O}{vid}.f32")

def render(vid):
    P = PLANS[vid]; total = int(P["end"] * FPS)
    keep = [n for n in range(total) if not any(a <= n / FPS < b for a, b in P["cuts"])]; ks = set(keep)
    audio(vid, P, keep)
    items = [(IMG[n](), x, y, a, b) for n, x, y, a, b, _ in P["imgs"]] + [(cap(t, 52, e), x, y, a, b) for t, x, y, a, b, e in P["caps"]]
    items += [(cap(DISC, 34), C, 1400, a, b) for a, b in P["disc"]]
    N = len(T1 + T2)
    for n in range(1, N + 1):  # typing satu-satu huruf
        a = T0 + TYPE * n / N; b = T0 + TYPE * (n + 1) / N if n < N else TEND
        for full, s, sz, y, col in ((T1, T1[:n], 92, 560, WHITE), (T2, T2[:max(0, n - len(T1))], 56, 700, YEL)):
            if s: items.append((cap(s, sz, col=col), (W - cap(full, sz).width) // 2, y, a, b, "hold" if n < N else "out"))
    its = []
    for it in items:
        im, x, y, a, b = it[:5]; im = np.asarray(im).astype(np.float32); x = (W - im.shape[1]) // 2 if x == C else x
        its.append((im[..., :3], im[..., 3:] / 255, x, y, a, b, it[5] if len(it) > 5 else "pop"))
    out = f"{O}Cadar3D_{vid}.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", f"{O}{vid}.f32", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "fast", "-crf", "22",
        "-maxrate", os.environ.get("MAXRATE", "3700k"), "-bufsize", "7400k", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-shortest", out], stdin=subprocess.PIPE)
    main = reader(P["src"]); alt = {}
    for n in range(total):
        fr = getf(main)
        if fr is None: break
        if n not in ks: continue
        t = n / FPS
        for a, b, src, ss in P.get("swap", []):
            if a <= t < b:
                if a not in alt: alt[a] = reader(src, ss)
                fr = getf(alt[a])
        for rgb, al, x, y, a, b, k in its:
            if not a <= t < b: continue
            fi = min(1, (t - a) / .25 + .1) if k == "pop" else 1
            fo = min(1, (b - t) / .2) if k != "hold" else 1
            yy = y + (int(24 * (1 - fi) ** 2) if k == "pop" else 0); h, w = al.shape[:2]
            x0, x1 = max(0, x), min(W, x + w); sl = slice(x0 - x, x1 - x); g = al[:, sl] * (fi * fo)
            reg = fr[yy:yy + h, x0:x1]; fr[yy:yy + h, x0:x1] = (reg * (1 - g) + rgb[:, sl] * g + .5).astype(np.uint8)
        enc.stdin.write(fr.tobytes())
    enc.stdin.close(); assert enc.wait() == 0
    for p in [main, *alt.values()]: p.kill()
    print(out, round(os.path.getsize(out) / 1e6, 1), "MB")

(render if sys.argv[2:] == ["render"] else mock)(sys.argv[1])
