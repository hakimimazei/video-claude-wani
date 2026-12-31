# Edit video "Bekas Susu Kedap Udara". Mockup: WORK=<folder kerja> python3 tools/edit_bekas.py v1|v2|v3|v4
# WORK/raw: v1.mov & v2.mov (bercakap), v3.mov (B-roll, tiada suara). Semua masa caption = masa asal raw.
import os, sys, math, subprocess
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
 "v1": [("v1", 1.45, 46.10, 1), ("v1", 47.85, 54.75, 1)],
 "v2": [("v2", 1.75, 27.90, 1), ("v2", 48.35, 63.38, 1), ("v2", 65.50, 74.78, 1), ("v2", 77.38, 85.60, 1)],
 "v3": [("v3", .3, 4.6, 1), ("v3", 13.5, 18.5, 1), ("v3", 30.5, 35.5, 1), ("v3", 49, 57.6, 2), ("v3", 57.6, 61.6, 1),
        ("v3", 98.5, 103, 1), ("v3", 112.6, 115, 1), ("v3", 115.6, 122.4, 1)],
 "v4": [("v2", 1.75, 8.58, 1), ("v1", 6.76, 10.95, 1), ("v1", 19.22, 24.45, 1), ("v1", 27.94, 37.9, 1), ("v2", 16.42, 22.25, 1),
        ("v1", 47.85, 51.45, 1), ("v1", 38.25, 46.10, 1), ("v2", 77.38, 84.95, 1), ("v2", 71.80, 74.80, 1)],
}
# B-roll tutup gambar (suara asal jalan terus): sumber -> (mula, tamat, mula klip dalam v3)
BROLL = {"v1": [(9.0, 11.0, 50.0), (22.4, 24.45, 15.2), (38.9, 40.3, 115.6)],
         "v2": [(11.0, 12.85, 51.0), (66.2, 68.0, 15.2)], "v3": []}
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
  ("Berkualiti", X2, 640, 19.04, 22.1, "✅"), ("Keras", X2, 720, 20.4, 22.1, "✅"), ("Tebal", X2, 800, 21.55, 22.1, "✅"),
  ("Ada tempat letak sudu", C, 380, 24.12, 27.7, "🥄"),
  ("Sudu campur susu", C, 380, 50.96, 57.4, "❌"), ("Susah pegang", X2, 640, 52.64, 57.4), ("Kotor", X2, 720, 53.4, 57.4, "❌"),
  ("Senang! Ada tempat sudu", C, 380, 58.0, 63.38, "✅"),
  ("Ada magnet", X2, 640, 68.1, 71.68, "🧲", YEL), ("Takkan jatuh", X2, 720, 71.04, 72.2),
  ("Check beg kuning", C, 430, 73.5, 74.78, "👇", YEL),
  ("Bukan susu je!", C, 430, 77.5, 82.7, None, YEL), ("Gula", X2, 640, 79.0, 82.7, "🍬"), ("Tepung", X2, 720, 80.0, 82.7, "🌾"), ("Biskut", X2, 800, 81.3, 82.7, "🍪"),
  ("Kedap udara", C, 380, 83.1, 85.6, "✅"), ("Angin tak masuk", C, 455, 84.0, 85.6, "✅")],
 "v3": [("Ada tempat letak sudu", X2 + 20, 1290, 14.0, 18.5, "🥄"), ("Bermagnet", X2 + 20, 1370, 15.8, 18.5, "🧲", YEL),
  ("Kedap udara", X2 + 20, 1290, 32.0, 35.5, "✅"),
  ("Muat 1 pek susu", C, 420, 58.7, 61.6, "🍼"), ("1600ml", C, 500, 59.6, 61.6, None, YEL),
  ("Habis guna", C, 1400, 112.7, 115.0), ("Letak balik sudu", C, 1475, 113.6, 115.0, "✅"),
  ("Tutup klip", C, 430, 116.6, 117.8, "🔒"), ("BPA free", C, 430, 118.0, 119.8, "🌿", YEL), ("Check beg kuning", C, 430, 120.2, 122.4, "👇", YEL)],
}

def timeline(vid):
    """Tukar masa raw -> masa video siap."""
    out, caps, br, ti, t0 = [], [], [], None, 0
    for s, a, b, sp in SEGS[vid]:
        m = lambda t: t0 + (min(b, max(a, t)) - a) / sp
        out.append((t0, s, a, b, sp))
        caps += [(c, m(c[3]), m(c[4])) for c in CAPS[s] if c[3] >= a - .01 and m(c[4]) - m(c[3]) > .3]
        br += [(m(x), m(y), z) for x, y, z in BROLL[s] if a <= x < b]
        if ti is None and a <= TITLE[s][0] < b: ti = (m(TITLE[s][0]), TITLE[s][1])
        t0 += (b - a) / sp
    return out, caps, br, ti, t0

def frame(vid, t):
    segs, caps, br, ti, end = timeline(vid)
    src, st = next((s, a + (t - t0) * sp) for t0, s, a, b, sp in reversed(segs) if t >= t0)
    for a, b, z in br:
        if a <= t < b: src, st = "v3", z + t - a
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{st:.3f}", "-i", f"{S}raw/{src}.mov", "-frames:v", "1", "-vf",
        f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
    im = Image.frombytes("RGB", (W, H), r.stdout).convert("RGBA")
    if ti[0] <= t < ti[0] + TYPE + HOLD:
        im.alpha_composite(title(min(21, 1 + int((t - ti[0]) / TYPE * 21))), (0, ti[1]))
    for c, a, b in caps:
        if a <= t < b:
            k = cap(c[0], SZ, c[5] if len(c) > 5 else None, c[6] if len(c) > 6 else WHITE)
            x = (W - k.width) // 2 if c[1] is None else c[1] - PAD
            if x + k.width - PAD > W - 15: print("TERKELUAR", vid, c[0], x + k.width - PAD)
            im.alpha_composite(k, (x, c[2] - PAD))
    return im

def mock(vid):
    segs, caps, br, ti, end = timeline(vid)
    T = [(ti[0] + .55, "tajuk menaip"), (ti[0] + TYPE + .1, "tring~")]
    # satu frame bila setiap caption dah keluar; caption rapat (<0.6s) dikongsi frame
    for i, (c, a, b) in enumerate(sorted(caps, key=lambda c: c[1])): T.append((min(a + .35, b - .05), ""))
    T = sorted(T); cols = 5; cw, ch = 432, 768; rows = math.ceil(len(T) / cols)
    sheet = Image.new("RGB", (cols * cw + 8 * (cols + 1), rows * (ch + 52) + 76), "white"); d = ImageDraw.Draw(sheet)
    d.text((16, 38), f"{vid.upper()}  |  anggaran {end:.0f} saat", font=font(40), fill=(30, 30, 30), anchor="lm")
    for i, (t, n) in enumerate(T):
        x = 8 + (i % cols) * (cw + 8); y = 76 + (i // cols) * (ch + 52)
        sheet.paste(frame(vid, t).convert("RGB").resize((cw, ch), Image.LANCZOS), (x, y))
        d.text((x + 6, y + ch + 24), f"{int(t//60)}:{t%60:04.1f}  {n}", font=font(28, 500), fill=(60, 60, 60), anchor="lm")
    p = f"{O}Mockup_{vid.upper()}.jpg"; sheet.save(p, quality=86); print(p, round(end, 1), len(T))

if __name__ == "__main__": mock(sys.argv[1])
