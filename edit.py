#!/usr/bin/env python3
"""Overlay captions + effects for the Yootree Y5 review video.

Usage:
  python3 edit.py stills OUT_DIR T1 T2 ...      # preview frames only (no video)
  python3 edit.py render OUT.mp4                # full render (run after review)

Inputs: assets/video.MOV, assets/nursing_cover.png (from the Google Drive folder).
"""
import math, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.abspath(__file__))
VIDEO = os.path.join(ROOT, "assets/video.MOV")
COVER = os.path.join(ROOT, "assets/nursing_cover.png")
W, H, FPS = 1080, 1920, 30

def font(name, size):
    return ImageFont.truetype(os.path.join(ROOT, "fonts", name), size)

F_CAP = lambda s: font("poppins-latin-800-normal.woff", s)       # normal captions
F_TITLE = lambda s: font("righteous-latin-400-normal.woff", s)    # title (different font)
F_XMAS = lambda s: font("mountains-of-christmas-latin-700-normal.woff", s)
F_BOOM = lambda s: font("bangers-latin-400-normal.woff", s)

PINK = (255, 92, 138)
RED = (214, 36, 58)
GREEN = (24, 140, 72)
GOLD = (255, 205, 60)

# ---------------------------------------------------------------- timeline ---
# Timings come from word-level transcription of the voice-over (seconds).
CAPTIONS = [  # (start, end, text) main-point captions in the standard font
    (5.30, 7.80, "Packaging SUMPAH LAWA!"),
]
TITLE = (0.25, 4.10, "YOOTREE Y5")
XMAS = (8.15, 10.35, "Christmas Edition")
BOOM = (15.20, 17.15, 15.98)            # start, end, moment of the "boom" ("de bom")
COVER_SHOWS = [(21.50, 24.80), (47.60, 50.20)]   # each time "nursing cover" is said
CHECKLIST_END = 44.70
CHECK_ROWS = [  # row of pieces; each piece = (appear_time, text, has_tick)
    [(25.58, "Hardcase bag", True), (25.95, " — premium", False)],
    [(29.26, "FTM", True), (36.36, " — suction gentle", False)],
    [(39.04, "Slim", False), (41.38, " · Silent", False), (42.16, " · Bateri tahan lama", False)],
]

# ---------------------------------------------------------------- helpers ---
def ease_out_back(x, s=1.70158):
    x = min(max(x, 0), 1) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2

def ease_out(x):
    x = min(max(x, 0), 1)
    return 1 - (1 - x) ** 3

def fade(t, a, b, d=0.18):
    return min(ease_out((t - a) / d), ease_out((b - t) / d))

def text_layer(txt, fnt, fill, stroke=0, stroke_fill=(0, 0, 0), shadow=None, pad=40):
    l, t_, r, b = fnt.getbbox(txt, stroke_width=stroke)
    w, h = r - l + pad * 2, b - t_ + pad * 2
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if shadow:
        sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((pad - l + shadow[0], pad - t_ + shadow[1]), txt, font=fnt,
                                fill=shadow[2], stroke_width=stroke, stroke_fill=shadow[2])
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(4)))
        d = ImageDraw.Draw(im)
    d.text((pad - l, pad - t_), txt, font=fnt, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return im

def paste_center(canvas, im, cx, cy, scale=1.0, rot=0.0, alpha=1.0):
    if alpha <= 0 or scale <= 0.01:
        return
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        a = im.getchannel("A").point(lambda v: int(v * alpha))
        im.putalpha(a)
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def pop(t, start, dur=0.28):
    return ease_out_back((t - start) / dur)

# ---------------------------------------------------------------- elements ---
_cache = {}
def cached(key, fn):
    if key not in _cache:
        _cache[key] = fn()
    return _cache[key]

def draw_caption(cv, t):
    for a, b, txt in CAPTIONS:
        if a <= t <= b:
            im = cached(("cap", txt), lambda: text_layer(txt, F_CAP(72), "white", 9, (20, 20, 20),
                                                        shadow=(0, 6, (0, 0, 0, 160))))
            paste_center(cv, im, W / 2, 1500, scale=pop(t, a), alpha=fade(t, a, b))

def draw_title(cv, t):
    a, b, txt = TITLE
    if not a <= t <= b:
        return
    im = cached("title", lambda: text_layer(txt, F_TITLE(150), PINK, 10, "white",
                                            shadow=(0, 10, (120, 0, 50, 170))))
    drop = ease_out_back((t - a) / 0.5, 2.2)
    y = -150 + (330 + 150) * drop
    paste_center(cv, im, W / 2, y, alpha=fade(t, a, b, 0.12))
    # small underline tag
    tag = cached("title_tag", lambda: text_layer("Breast Pump Review", F_CAP(42), "white", 6, PINK))
    paste_center(cv, tag, W / 2, y + 120, scale=pop(t, a + 0.35), alpha=fade(t, a + 0.35, b))

def draw_xmas(cv, t):
    a, b, txt = XMAS
    if not a <= t <= b:
        return
    al = fade(t, a, b)
    # falling snow / sparkles around the text
    rnd = random.Random(7)
    for i in range(38):
        x0, sp, ph, r = rnd.uniform(60, W - 60), rnd.uniform(160, 320), rnd.uniform(0, 2), rnd.uniform(4, 11)
        y = 150 + ((t - a) * sp + ph * 200) % 600
        x = x0 + 18 * math.sin((t - a) * 2 + ph * 3)
        c = (255, 255, 255, int(230 * al)) if i % 3 else (*GOLD, int(230 * al))
        ImageDraw.Draw(cv).ellipse((x - r, y - r, x + r, y + r), fill=c)
    im = cached("xmas", lambda: text_layer(txt, F_XMAS(150), RED, 10, "white",
                                           shadow=(6, 10, (*GREEN, 255))))
    wob = 2.5 * math.sin((t - a) * 5)
    paste_center(cv, im, W / 2, 420, scale=pop(t, a, 0.35), rot=wob, alpha=al)

def starburst(r_out, r_in, n, fill, outline=None, ow=0):
    size = int(r_out * 2 + 40)
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    c = size / 2
    rnd = random.Random(n)
    pts = []
    for i in range(n * 2):
        ang = math.pi * i / n
        r = (r_out * rnd.uniform(0.85, 1.05)) if i % 2 == 0 else r_in
        pts.append((c + r * math.cos(ang), c + r * math.sin(ang)))
    d = ImageDraw.Draw(im)
    d.polygon(pts, fill=fill, outline=outline, width=ow)
    return im

def draw_boom(cv, t):
    a, b, tb = BOOM
    if not a <= t <= b:
        return
    al = fade(t, a, b, 0.12)
    cy = 400
    # "TERTARIK!" lead-in
    im = cached("tertarik", lambda: text_layer("TERTARIK!", F_BOOM(110), "white", 8, (30, 30, 30)))
    if t < tb:
        paste_center(cv, im, W / 2, cy, scale=pop(t, a, 0.2), rot=-4, alpha=al)
        return
    k = (t - tb)
    # radial speed lines
    d = ImageDraw.Draw(cv)
    rnd = random.Random(3)
    for i in range(28):
        ang = rnd.uniform(0, 2 * math.pi)
        r1 = 260 + 900 * ease_out(k / 0.5)
        r0 = r1 - 260
        d.line((W / 2 + r0 * math.cos(ang), cy + r0 * math.sin(ang),
                W / 2 + r1 * math.cos(ang), cy + r1 * math.sin(ang)),
               fill=(255, 255, 255, int(220 * max(0, 1 - k / 0.7) * al)), width=8)
    # flying particles
    for i in range(26):
        ang = rnd.uniform(0, 2 * math.pi)
        dist = rnd.uniform(250, 620) * ease_out(k / 0.6)
        x, y = W / 2 + dist * math.cos(ang), cy + dist * math.sin(ang)
        r = rnd.uniform(8, 18) * max(0.2, 1 - k / 1.2)
        col = [GOLD, (255, 120, 40), RED, (255, 255, 255)][i % 4]
        d.ellipse((x - r, y - r, x + r, y + r), fill=(*col, int(255 * al)))
    # explosion bursts (two layers)
    b1 = cached("burst1", lambda: starburst(330, 210, 16, (255, 120, 30, 255), "white", 10))
    b2 = cached("burst2", lambda: starburst(250, 160, 14, (*GOLD, 255)))
    s = ease_out_back(k / 0.3, 2.5)
    paste_center(cv, b1, W / 2, cy, scale=s, rot=k * 25, alpha=al)
    paste_center(cv, b2, W / 2, cy, scale=s, rot=-k * 35, alpha=al)
    boom = cached("boom", lambda: text_layer("DABOOM!", F_BOOM(190), "white", 12, RED,
                                             shadow=(0, 12, (90, 0, 0, 220))))
    paste_center(cv, boom, W / 2, cy, scale=ease_out_back(k / 0.25, 3) * (1 + 0.03 * math.sin(k * 30)),
                 rot=-6, alpha=al)

def shake_offset(t):
    a, b, tb = BOOM
    k = t - tb
    if 0 <= k < 0.45:
        amp = 26 * (1 - k / 0.45)
        return int(amp * math.sin(k * 95)), int(amp * math.cos(k * 71))
    return 0, 0

def flash_alpha(t):
    k = t - BOOM[2]
    return max(0.0, 0.75 * (1 - k / 0.12)) if 0 <= k < 0.12 else 0.0

def cover_card():
    img = Image.open(COVER).convert("RGBA")
    w = 400
    img = img.resize((w, int(img.height * w / img.width)), Image.LANCZOS)
    m = 16
    card = Image.new("RGBA", (img.width + m * 2, img.height + m * 2 + 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle((0, 0, card.width - 1, card.height - 1), 34, fill="white")
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, img.width - 1, img.height - 1), 24, fill=255)
    card.paste(img, (m, m), mask)
    lab = F_CAP(40)
    tw = d.textlength("Nursing Cover", font=lab)
    d.text(((card.width - tw) / 2, img.height + m + 8), "Nursing Cover", font=lab, fill=PINK)
    sh = Image.new("RGBA", (card.width + 60, card.height + 60), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((30, 40, card.width + 30, card.height + 40), 34, fill=(0, 0, 0, 120))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    sh.alpha_composite(card, (30, 30))
    # "FREE GIFT" ribbon badge
    badge = text_layer("FREE GIFT", F_BOOM(72), "white", 7, RED, pad=20)
    out = Image.new("RGBA", (sh.width + 40, sh.height + 50), (0, 0, 0, 0))
    out.alpha_composite(sh, (20, 50))
    out.alpha_composite(badge.rotate(8, expand=True, resample=Image.BICUBIC), (out.width - badge.width - 20, 0))
    return out

def draw_cover(cv, t):
    for a, b in COVER_SHOWS:
        if a <= t <= b:
            card = cached("cover", cover_card)
            k = t - a
            rot = 5 * math.sin(k * 2 * math.pi * 0.55)          # gentle sway
            bob = 12 * math.sin(k * 2 * math.pi * 0.8)           # float up/down
            paste_center(cv, card, 770, 540 + bob, scale=0.95 * pop(t, a, 0.4), rot=rot, alpha=fade(t, a, b, 0.25))

def tick_icon(sz):
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, sz - 1, sz - 1), fill=(34, 197, 94))
    d.line([(sz * .27, sz * .53), (sz * .44, sz * .70), (sz * .75, sz * .33)], fill="white", width=max(3, sz // 9), joint="curve")
    return im

def draw_checklist(cv, t):
    first = CHECK_ROWS[0][0][0]
    if not first <= t <= CHECKLIST_END:
        return
    al = fade(t, first, CHECKLIST_END, 0.25)
    fnt = F_CAP(50)
    tick = cached("tick", lambda: tick_icon(56))
    y0, rh = 1340, 112
    for ri, row in enumerate(CHECK_ROWS):
        if t < row[0][0]:
            continue
        # measure visible pieces
        pieces = [p for p in row if t >= p[0]]
        x_pad = 30
        width = x_pad * 2 + sum(fnt.getlength(p[1]) + (70 if p[2] else 0) for p in pieces)
        slide = ease_out((t - row[0][0]) / 0.3)
        x = 60 - (1 - slide) * (width + 80)
        y = y0 + ri * rh
        pill = Image.new("RGBA", (int(width), 92), (0, 0, 0, 0))
        ImageDraw.Draw(pill).rounded_rectangle((0, 0, pill.width - 1, 91), 46, fill=(*PINK, 225))
        d = ImageDraw.Draw(pill)
        cx = x_pad
        for at, txt, has_tick in pieces:
            pa = ease_out((t - at) / 0.2)
            col = (255, 255, 255, int(255 * pa))
            d.text((cx, 46), txt, font=fnt, fill=col, anchor="lm", stroke_width=2, stroke_fill=(160, 30, 80, int(255 * pa)))
            cx += fnt.getlength(txt)
            if has_tick:
                s = ease_out_back((t - at - 0.15) / 0.25, 3)
                if s > 0.05:
                    ti = tick.resize((max(1, int(56 * s)),) * 2, Image.LANCZOS)
                    pill.alpha_composite(ti, (int(cx + 14 + 28 - ti.width / 2), int(46 - ti.height / 2)))
                cx += 70
        paste_center(cv, pill, x + pill.width / 2, y + 46, alpha=al)

def overlay(t):
    cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for fn in (draw_title, draw_caption, draw_xmas, draw_cover, draw_checklist, draw_boom):
        fn(cv, t)
    return cv

def composite(base, t):
    """base: RGB PIL image of the source frame."""
    dx, dy = shake_offset(t)
    if dx or dy:
        base = base.resize((int(W * 1.05), int(H * 1.05)), Image.BILINEAR).crop(
            (int(W * .025) + dx, int(H * .025) + dy, int(W * .025) + dx + W, int(H * .025) + dy + H))
    out = base.convert("RGBA")
    out.alpha_composite(overlay(t))
    fa = flash_alpha(t)
    if fa:
        out = Image.blend(out, Image.new("RGBA", (W, H), "white"), fa)
    return out.convert("RGB")

# ---------------------------------------------------------------- modes ---
def grab(t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t}", "-i", VIDEO, "-frames:v", "1",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return Image.frombytes("RGB", (W, H), raw)

def stills(out_dir, times):
    os.makedirs(out_dir, exist_ok=True)
    for t in times:
        composite(grab(t), t).save(os.path.join(out_dir, f"t{t:05.2f}.jpg"), quality=88)

def render(out):
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", VIDEO, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-i", VIDEO, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                            "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                            "-shortest", out], stdin=subprocess.PIPE)
    n, fs = 0, W * H * 3
    while True:
        buf = dec.stdout.read(fs)
        if len(buf) < fs:
            break
        enc.stdin.write(composite(Image.frombytes("RGB", (W, H), buf), n / FPS).tobytes())
        n += 1
    enc.stdin.close(); enc.wait(); dec.wait()

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        stills(sys.argv[2], [float(x) for x in sys.argv[3:]])
    elif sys.argv[1] == "render":
        render(sys.argv[2])
