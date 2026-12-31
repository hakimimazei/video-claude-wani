# Edit video "Bekas Susu Kedap Udara". Mockup: WORK=<folder kerja> python3 tools/edit_bekas.py v1|v2|v3|v4 [render]
# WORK/v1_48.wav & v2_48.wav (audio 48k stereo), raw/fb.png (screenshot feedback). WORK/raw: v1.mov & v2.mov (bercakap), v3.mov (B-roll, tiada suara). Semua masa caption = masa asal raw.
import os, sys, math, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = os.environ.get("WORK", "./work/").rstrip("/") + "/"
O = S + "out/"; os.makedirs(O, exist_ok=True)
FP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../fonts/Fredoka.ttf")
EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
W, H = 1080, 1920
WHITE, YEL = (255, 255, 255), (255, 226, 120)
D = ImageDraw.Draw(Image.new("RGBA", (1, 1)))

def font(sz, w=600):
    f = ImageFont.truetype(FP, sz)
    f.set_variation_by_axes([w if b"eight" in a["name"] else 100 for a in f.get_variation_axes()])
    return f

def emoji(ch, size):
    im = Image.new("RGBA", (170, 170), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), ch, font=EMO, embedded_color=True)
    im = im.crop(im.getbbox()); return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)

PAD, SZ = 30, 50
def cap(txt, sz=SZ, em=None, col=WHITE):
    """Tiada kotak: huruf + outline halus + bayang lembut."""
    f = font(sz); tw = int(D.textlength(txt, font=f)); es = int(sz * .95)
    w = tw + 2 * PAD + (es + 12 if em else 0); h = int(sz * 1.3) + 2 * PAD; cy = h // 2
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); sh = im.copy()
    ImageDraw.Draw(sh).text((PAD, cy + 3), txt, font=f, fill=(20, 25, 30, 210), anchor="lm", stroke_width=5, stroke_fill=(20, 25, 30, 210))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(im).text((PAD, cy), txt, font=f, fill=col, anchor="lm", stroke_width=2, stroke_fill=(55, 60, 66))
    if em:
        e = emoji(em, es); im.alpha_composite(e, (PAD + tw + 12, cy - e.height // 2))
    return im

T1, T2 = "Bekas Susu", "Kedap Udara"
TYPE, HOLD = 1.3, 1.5                       # saat menaip, saat tahan; tring bunyi bila habis menaip
def title(n):
    im = Image.new("RGBA", (W, 260), (0, 0, 0, 0))
    for t, full, y, c in ((T1[:n], T1, 0, WHITE), (T2[:max(0, n - len(T1))], T2, 92, YEL)):
        if t: im.alpha_composite(cap(t, 84, col=c), ((W - cap(full, 84).width) // 2, y))
    return im

# (sumber, mula, tamat, laju)
SEGS = {
 "v1": [("v1", 1.45, 24.42, 1), ("v1", 27.94, 46.12, 1), ("v1", 47.85, 54.75, 1)],
 "v2": [("v2", 1.75, 25.70, 1), ("v2", 48.35, 54.06, 1), ("v2", 57.46, 60.42, 1), ("v2", 60.84, 63.38, 1), ("v2", 68.90, 74.80, 1), ("v2", 77.38, 84.95, 1)],
 "v3": [("v3", .3, 4.6, 1), ("v3", 13.5, 18.5, 1), ("v3", 30.5, 35.5, 1), ("v3", 49, 57.6, 2), ("v3", 57.6, 61.6, 1),
        ("v3", 98.5, 103, 1), ("v3", 112.6, 115, 1), ("v3", 115.6, 122.4, 1)],
 "v4": [("v2", 1.75, 8.58, 1), ("v1", 6.76, 10.95, 1), ("v1", 19.22, 24.42, 1), ("v1", 27.94, 36.45, 1), ("v2", 17.92, 22.40, 1),
        ("v1", 47.85, 51.45, 1), ("v1", 38.25, 44.24, 1), ("v2", 77.38, 84.95, 1), ("v2", 71.80, 74.80, 1)],
}
# feedback: video -> (kad, sumber, masa raw, tempoh, y)
FB = {"v1": [("A", "v1", 13.1, 3.4, 1230)], "v2": [("B", "v2", 18.6, 3.7, 1230), ("A", "v2", 82.5, 2.45, 1230)],
      "v3": [("A", "v3", 32.2, 3.3, 1400)], "v4": [("B", "v2", 18.6, 3.7, 1230), ("A", "v2", 82.6, 3.2, 1230)]}
# B-roll tutup gambar (suara asal jalan terus): sumber -> (mula, tamat, mula klip dalam v3)
BROLL = {"v1": [(9.0, 11.0, 50.0), (22.4, 24.45, 15.2), (38.9, 40.3, 115.6)],
         "v2": [(11.0, 12.85, 51.0)], "v3": []}
TITLE = {"v1": (3.32, 385), "v2": (2.76, 330), "v3": (.6, 330)}   # masa sebut "bekas", y
X1, X2 = 622, 40; C = None
# (teks, x, y, mula, tamat, emoji, warna)
CAPS = {
 "v1": [("1600ml", X1, 640, 7.38, 8.98, None, YEL), ("Muat 1 pek susu", C, 1180, 9.1, 10.95, "🍼"),
  ("Kedap udara", X1, 620, 13.2, 16.1, "✅"), ("Tak masuk angin", X1, 700, 14.62, 16.1, "✅"),
  ("Dapat sudu sekali", X1, 640, 17.62, 19.2), ("Tempat sudu", X1, 620, 19.26, 22.38), ("Ada magnet", X1, 700, 20.94, 22.38, "🧲", YEL),
  ("Magnetik", X2 + 20, 1290, 23.0, 24.45, "🧲", YEL),
  ("Sudu tenggelam", X1, 620, 30.4, 33.6, "❌"), ("Tangan kotor", X1, 700, 32.38, 33.6, "❌"),
  ("Habis guna", X1, 620, 33.94, 38.0), ("Terus letak sini", X1, 700, 34.94, 38.0, "✅"),
  ("Ada klip", C, 480, 39.6, 40.3, "🔒", YEL), ("Senang bawa travel", C, 430, 41.2, 43.05, "🚗"),
  ("Tak risau tumpah", X1, 620, 43.1, 46.1), ("Secure", X1, 700, 44.56, 46.1, "🔒", YEL),
  ("BPA free", X1, 620, 49.4, 51.5, "🌿", YEL), ("Selamat untuk anak", C, 430, 50.12, 51.5),
  ("Check beg kuning", C, 430, 53.0, 54.75, "👇", YEL)],
 "v2": [("Susu", X2, 640, 4.18, 7.1, "🍼"), ("Gula", X2, 720, 5.24, 7.1, "🍬"), ("Tepung", X2, 800, 6.12, 7.1, "🌾"),
  ("1600ml", X2, 700, 9.1, 10.98, None, YEL), ("Muat 1 pek susu", C, 1180, 11.1, 12.8, "🍼"),
  ("Gula sekilo?", X2, 640, 13.66, 16.4), ("Saiz kecil", X2, 720, 14.98, 16.4, "✅", YEL),
  ("Berkualiti", X2, 640, 19.04, 22.8, "✅"), ("Keras", X2, 720, 20.4, 22.8, "✅"), ("Tebal", X2, 800, 21.55, 22.8, "✅"),
  ("Ada tempat letak sudu", C, 380, 24.12, 49.6, "🥄"),
  ("Sudu campur susu", C, 380, 50.96, 58.0, "❌"), ("Susah pegang", X2, 640, 52.64, 58.0), ("Kotor", X2, 720, 53.4, 58.0, "❌"),
  ("Senang! Ada tempat sudu", C, 380, 58.0, 63.38, "✅"),
  ("Ada magnet", X2, 640, 69.2, 72.2, "🧲", YEL), ("Takkan jatuh", X2, 720, 71.04, 72.2),
  ("Check beg kuning", C, 430, 73.5, 74.78, "👇", YEL),
  ("Bukan susu je!", C, 430, 77.5, 82.7, None, YEL), ("Gula", X2, 640, 79.0, 82.7, "🍬"), ("Tepung", X2, 720, 80.0, 82.7, "🌾"), ("Biskut", X2, 800, 81.3, 82.7, "🍪"),
  ("Kedap udara", C, 380, 83.1, 85.6, "✅"), ("Angin tak masuk", C, 455, 84.0, 85.6, "✅")],
 "v3": [("Ada tempat letak sudu", X2 + 20, 1290, 14.0, 18.5, "🥄"), ("Bermagnet", X2 + 20, 1370, 15.8, 18.5, "🧲", YEL),
  ("Kedap udara", X2 + 20, 1290, 32.0, 35.5, "✅"),
  ("Muat 1 pek susu", C, 420, 58.7, 61.6, "🍼"), ("1600ml", C, 500, 59.6, 61.6, None, YEL),
  ("Habis guna", C, 1400, 112.7, 115.0), ("Letak balik sudu", C, 1475, 113.6, 115.0, "✅"),
  ("Tutup klip", C, 430, 116.6, 117.8, "🔒"), ("BPA free", C, 430, 118.0, 119.8, "🌿", YEL), ("Check beg kuning", C, 430, 120.2, 122.4, "👇", YEL)],
}

FPS, SR = 30, 48000
def wav(p):
    return np.frombuffer(wave.open(p).readframes(10**9), np.int16).reshape(-1, 2).astype(np.float32) / 32768
AUD = {k: wav(f"{S}{k}_48.wav") for k in ("v1", "v2")}

def snap(src, t, r=.08):
    """Alih titik potong ke saat paling senyap berdekatan supaya perkataan tak terputus."""
    if src not in AUD: return t
    a = AUD[src]; c = np.arange(t - r, t + r, .005)
    e = [np.abs(a[int((x - .012) * SR):int((x + .012) * SR)]).mean() for x in c]
    return float(c[int(np.argmin(e))])

def card(key):
    """Crop review sebenar; avatar dikaburkan, ayat penting di-highlight."""
    im = Image.open(S + "raw/fb.png").convert("RGB")
    crop, av, marks = {"A": ((28, 730, 1178, 990), (40, 740, 126, 826), [(322, 864, 572, 914), (336, 921, 626, 970)]),
                       "B": ((28, 1562, 1178, 1862), (40, 1572, 126, 1658), [(284, 1748, 598, 1798)])}[key]
    im.paste(im.crop(av).filter(ImageFilter.GaussianBlur(14)), av[:2]); im = im.convert("RGBA")
    hl = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(hl)
    for m in marks: d.rounded_rectangle(m, 8, fill=(255, 222, 60, 120))
    c = Image.alpha_composite(im, hl).crop(crop); c = c.resize((860, int(c.height * 860 / c.width)), Image.LANCZOS)
    m = Image.new("L", c.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, c.width - 1, c.height - 1), 28, fill=255); c.putalpha(m)
    out = Image.new("RGBA", (c.width + 60, c.height + 60), (0, 0, 0, 0)); sh = out.copy()
    ImageDraw.Draw(sh).rounded_rectangle((30, 38, 30 + c.width, 38 + c.height), 28, fill=(0, 0, 0, 110))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); out.alpha_composite(c, (30, 30)); return out

def timeline(vid):
    """Tukar masa raw -> masa video siap (segmen dibundarkan ke frame)."""
    segs, t0 = [], 0.0
    for s, a, b, sp in SEGS[vid]:
        a, b = snap(s, a), snap(s, b); n = round((b - a) / sp * FPS)
        segs.append((t0, s, a, b, sp, n)); t0 += n / FPS
    caps, br, fb, ti = [], [], [], None
    for i, (q, s, a, b, sp, n) in enumerate(segs):
        m = lambda t: q + (min(b, max(a, t)) - a) / sp
        def me(t):                                  # tamat boleh bersambung ke segmen seterusnya
            e = m(t)
            for q2, s2, a2, b2, sp2, _ in segs[i + 1:]:
                if s2 == s and a2 < t and a2 > b: e = q2 + (min(b2, t) - a2) / sp2
                else: break
            return e
        caps += [(c, m(c[3]), me(c[4])) for c in CAPS[s] if a - .1 <= c[3] < b - .3]
        br += [(m(x), m(y), z) for x, y, z in BROLL[s] if a <= x < b]
        fb += [(k, m(t), min(m(t) + d, 1e9), y) for k, fs, t, d, y in FB[vid] if fs == s and a <= t < b]
        if ti is None and a <= TITLE[s][0] < b: ti = (m(TITLE[s][0]), TITLE[s][1])
    return segs, caps, br, fb, ti, t0

def layers(vid):
    segs, caps, br, fb, ti, end = timeline(vid); L = []
    for c, a, b in caps:
        k = cap(c[0], SZ, c[5] if len(c) > 5 else None, c[6] if len(c) > 6 else WHITE)
        x = (W - k.width) // 2 if c[1] is None else c[1] - PAD
        if x + k.width - PAD > W - 15: print("TERKELUAR", vid, c[0])
        L.append((k, x, c[2] - PAD, a, b, "cap"))
    for k, a, b, y in fb:
        im = card(k); L.append((im, (W - im.width) // 2, y, a, min(b, end + 1), "fb"))
    return segs, br, L, [title(n) for n in range(22)], ti, end

def paint(im, t, L, tf, ti):
    if ti[0] <= t < ti[0] + TYPE + HOLD:
        k = tf[min(21, 1 + int((t - ti[0]) / TYPE * 21))]; o = min(1, (ti[0] + TYPE + HOLD - t) / .25)
        im.paste(k, (0, ti[1]), k.getchannel("A").point(lambda v: int(v * o)))
    for k, x, y, a, b, kind in L:
        if not a <= t < b: continue
        p = min(1, (t - a) / .25); p = 1 - (1 - p) ** 2; o = min(1, p + .05, max(0, (b - t) / .18))
        if kind == "fb" and p < 1:
            z = .82 + .18 * p; q = k.resize((int(k.width * z), int(k.height * z)), Image.BILINEAR); x += (k.width - q.width) // 2; y += (k.height - q.height) // 2; k = q
        im.paste(k, (x, int(y + (24 * (1 - p) if kind == "cap" else 0))), k.getchannel("A").point(lambda v: int(v * o)) if o < 1 else k)

def bell(kind):
    """tring = sama macam video Sabun Dobi Sakura; ding = satu nada pendek untuk feedback."""
    if kind == "tring":
        t = np.arange(int(SR * 1.6)) / SR; env = np.exp(-t * 3.2) * (1 - np.exp(-t * 400))
        s = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((2093, 1), (3136, .45), (4186, .3), (5274, .15))) * env * (1 + .25 * np.sin(2 * np.pi * 9 * t))
        return s / np.abs(s).max() * .5 * .55
    t = np.arange(int(SR * 1.1)) / SR; env = np.exp(-t * 5) * (1 - np.exp(-t * 500))
    s = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((1568, 1), (3136, .4), (4704, .15))) * env
    return s / np.abs(s).max() * .24

def reader(src, st, n, sp=1):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{st:.3f}", "-t", f"{n / FPS * sp + .5:.3f}", "-i", f"{S}raw/{src}.mov", "-an", "-vf",
        f"setpts=(PTS-STARTPTS)/{sp},fps={FPS},scale={W}:{H},setsar=1,tpad=stop=-1:stop_mode=clone", "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    for _ in range(n): yield Image.frombytes("RGB", (W, H), p.stdout.read(W * H * 3))
    p.stdout.close(); p.wait()

def render(vid):
    segs, br, L, tf, ti, end = layers(vid); N = sum(s[5] for s in segs)
    au = np.zeros((N * SR // FPS + SR * 2, 2), np.float32); f = int(.012 * SR); r = np.linspace(0, 1, f)[:, None]
    for q, s, a, b, sp, n in segs:
        if s not in AUD: continue                    # B-roll: senyap, lagu diletak dalam TikTok
        c = AUD[s][int(a * SR):int(a * SR) + n * SR // FPS].copy(); c[:f] *= r; c[-f:] *= r[::-1]; k = round(q * SR); au[k:k + len(c)] += c
    for t, kind in [(ti[0] + TYPE, "tring")] + [(l[3], "ding") for l in L if l[5] == "fb"]:
        c = bell(kind)[:, None]; k = int(t * SR); m = min(len(c), len(au) - k); au[k:k + m] += c[:m]
    au = np.clip(au[:N * SR // FPS], -.98, .98); w = wave.open(f"{O}{vid}.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((au * 32767).astype(np.int16).tobytes()); w.close()
    out = f"{O}Bekas_Susu_{vid.upper()}.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", f"{O}{vid}.wav",
        "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-maxrate", "4600k", "-bufsize", "9200k", "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    clips = [(round(a * FPS), round(b * FPS), reader("v3", z, round(b * FPS) - round(a * FPS))) for a, b, z in br]; i = 0
    for q, s, a, b, sp, n in segs:
        for im in reader(s, a, n, sp):
            for x, y, g in clips:
                if x <= i < y: im = next(g)
            paint(im, i / FPS, L, tf, ti); enc.stdin.write(im.tobytes()); i += 1
    enc.stdin.close(); assert enc.wait() == 0; print(out, round(end, 2), "s", round(os.path.getsize(out) / 1e6, 1), "MB", [(round(l[3], 1), round(l[4], 1)) for l in L if l[5] == "fb"])

def mock(vid):
    segs, br, L, tf, ti, end = layers(vid); T = sorted([ti[0] + .55, ti[0] + TYPE + .1] + [min(l[3] + .35, l[4] - .2) for l in L])
    print(vid, round(end, 2), [round(t, 1) for t in T])

if __name__ == "__main__": (render if "render" in sys.argv else mock)(sys.argv[1])
