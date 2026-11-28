"""Render: Eufy S1 Pro + Bottle Washer combo teaser (30s, 1080x1920).

Usage: python3 render.py <footage_dir> <out.mp4> [--preview t1,t2,...]
"""
import math, os, subprocess, sys, wave
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
BW, BH = 1296, 2304            # decode size (1.2x) so zooms stay sharp
ROOT = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(ROOT, "..", "assets", "fonts")
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

BROWN = (62, 52, 44, 255)
CREAM = (250, 246, 240)
LAV = (201, 184, 232, 255)
LAV_DK = (150, 126, 104, 255)   # warm taupe accent (no purple)
TAUPE = (184, 164, 142, 255)
WHITE = (255, 255, 255, 255)

# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_in_out(x): x = clamp(x); return 3 * x * x - 2 * x * x * x
def ease_back(x, s=1.9):
    x = clamp(x); x -= 1; return x * x * ((s + 1) * x + s) + 1
def prog(t, start, dur): return clamp((t - start) / dur)

# ---------------------------------------------------------------- fonts / text
_fcache = {}
def F(name, size, wght=None):
    key = (name, size, tuple(wght) if isinstance(wght, list) else wght)
    if key not in _fcache:
        f = ImageFont.truetype(os.path.join(FONTS, name), size)
        if wght is not None:
            f.set_variation_by_axes(list(wght) if isinstance(wght, (list, tuple)) else [wght])
        _fcache[key] = f
    return _fcache[key]

_emoji_cache = {}
def emoji_img(ch, h):
    key = (ch, h)
    if key not in _emoji_cache:
        ef = ImageFont.truetype(EMOJI_FONT, 109)
        im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((10, 10), ch, font=ef, embedded_color=True)
        im = im.crop(im.getbbox())
        r = h / im.height
        _emoji_cache[key] = im.resize((max(1, int(im.width * r)), h), Image.LANCZOS)
    return _emoji_cache[key]

def is_emoji(ch): return ord(ch) >= 0x2600 and ch != "️"

def text_img(text, font, color, tracking=0, stroke=0, stroke_fill=(0, 0, 0, 255)):
    """RGBA image of a single line; supports colour emoji and letter tracking."""
    asc, desc = font.getmetrics()
    lh = asc + desc
    eh = int(font.size * 0.92)
    runs, cur = [], ""
    for ch in text:
        if ch == "️":
            continue
        if is_emoji(ch):
            if cur: runs.append(("t", cur)); cur = ""
            runs.append(("e", ch))
        else:
            cur += ch
    if cur: runs.append(("t", cur))
    widths = []
    for kind, s in runs:
        if kind == "e":
            widths.append(emoji_img(s, eh).width + int(font.size * 0.08))
        elif tracking:
            widths.append(sum(font.getlength(c) + tracking for c in s) - tracking)
        else:
            widths.append(font.getlength(s))
    pad = 6 + stroke
    im = Image.new("RGBA", (int(sum(widths)) + pad * 2, lh + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = pad
    for (kind, s), w in zip(runs, widths):
        if kind == "e":
            e = emoji_img(s, eh)
            im.alpha_composite(e, (int(x), int(pad + asc - eh * 0.86)))
        elif tracking:
            for c in s:
                d.text((x, pad), c, font=font, fill=color)
                x += font.getlength(c) + tracking
            x -= sum(font.getlength(c) + tracking for c in s)
        else:
            d.text((x, pad), s, font=font, fill=color, stroke_width=stroke, stroke_fill=stroke_fill)
        x += w
    return im

def pill(content, padx=34, pady=14, fill=CREAM + (232,), shadow=True):
    w, h = content.width + padx * 2, content.height + pady * 2
    m = 24
    im = Image.new("RGBA", (w + m * 2, h + m * 2), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((m, m + 6, m + w, m + h + 6), radius=h // 2, fill=(60, 40, 30, 60))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(10)))
    ImageDraw.Draw(im).rounded_rectangle((m, m, m + w, m + h), radius=h // 2, fill=fill)
    im.alpha_composite(content, (m + padx, m + pady))
    return im

def shadowed(img, pad=24):
    """Plain text with a soft dark shadow (no background box)."""
    w, h = img.width + pad * 2, img.height + pad * 2
    a = Image.new("L", (w, h), 0)
    a.paste(img.getchannel("A"), (pad, pad))
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for blur, strength, dy in ((12, 0.7, 3), (4, 0.9, 2), (1.5, 1.6, 1)):
        m = a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(min(255, v * strength)))
        layer = Image.new("RGBA", (w, h), (30, 22, 16, 0))
        layer.putalpha(m)
        out.alpha_composite(layer, (0, dy))
    out.alpha_composite(img, (pad, pad))
    return out

CAP_FONT = "Fraunces[SOFT,WONK,opsz,wght].ttf"   # stand-in for Larken (paid font)

def caption(text):
    return text_img(text, F(CAP_FONT, 54, [48, 650, 100, 0]), WHITE, stroke=3)

def tag(text):
    return text_img(text, F(CAP_FONT, 66, [72, 700, 100, 0]), WHITE, stroke=3)

def glow_text(img, color=(150, 110, 90), blur=14, strength=1.3, pad=40):
    """White text with soft coloured glow behind it (hook style)."""
    w, h = img.width + pad * 2, img.height + pad * 2
    a = Image.new("L", (w, h), 0)
    a.paste(img.getchannel("A"), (pad, pad))
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for bl, st in ((blur, strength), (4, 0.8)):
        m = a.filter(ImageFilter.GaussianBlur(bl)).point(lambda v: int(min(255, v * st)))
        layer = Image.new("RGBA", (w, h), color + (0,))
        layer.putalpha(m)
        out.alpha_composite(layer)
    out.alpha_composite(img, (pad, pad))
    return out

def label_box(text):
    t = text_img(text, F("Poppins-Bold.ttf", 60), (17, 17, 17, 255))
    padx, pady, m = 34, 12, 20
    w, h = t.width + padx * 2, t.height + pady * 2
    im = Image.new("RGBA", (w + m * 2, h + m * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((m, m + 5, m + w, m + h + 5), 16, fill=(40, 30, 20, 70))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(im).rounded_rectangle((m, m, m + w, m + h), 16, fill=WHITE)
    im.alpha_composite(t, (m + padx, m + pady))
    return im

def cursor_icon(size=56):
    im = Image.new("RGBA", (size + 8, size + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = size / 56
    pts = [(4, 4), (4, 46), (15, 36), (23, 54), (31, 50), (23, 33), (38, 33)]
    pts = [(x * s + 2, y * s + 2) for x, y in pts]
    d.polygon(pts, fill=WHITE, outline=(17, 17, 17, 255))
    d.line(pts + [pts[0]], fill=(17, 17, 17, 255), width=max(2, int(3 * s)))
    return im

# ---------------------------------------------------------------- compositing
def put(base, img, cx, cy, alpha=1.0, scale=1.0, rot=0.0, anchor="c"):
    """Composite RGBA img onto base (RGBA) centred at (cx, cy)."""
    if alpha <= 0.003 or scale <= 0.01:
        return
    if scale != 1.0:
        img = img.resize((max(1, int(img.width * scale)), max(1, int(img.height * scale))), Image.BICUBIC)
    if rot:
        img = img.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1.0:
        a = img.getchannel("A").point(lambda v: int(v * alpha))
        img = img.copy(); img.putalpha(a)
    x = int(cx - img.width / 2) if anchor == "c" else int(cx)
    y = int(cy - img.height / 2)
    sx, sy = max(0, -x), max(0, -y)
    ex, ey = min(img.width, base.width - x), min(img.height, base.height - y)
    if ex <= sx or ey <= sy:
        return
    base.alpha_composite(img, (x + sx, y + sy), (sx, sy, ex, ey))

def anim_caption(base, img, t, dur, start=0.15, cy=1330):
    a_in = ease_out(prog(t, start, 0.3))
    a_out = 1 - prog(t, dur - 0.22, 0.2)
    put(base, img, W / 2, cy + 26 * (1 - a_in), alpha=a_in * a_out)

def anim_tag(base, img, t, dur, start=0.1, cy=300):
    a_in = ease_back(prog(t, start, 0.45))
    a_out = 1 - prog(t, dur - 0.22, 0.2)
    put(base, img, W / 2, cy, alpha=clamp(a_in) * a_out, scale=0.6 + 0.4 * a_in)

# ---------------------------------------------------------------- footage
FOOT = None
def clip(name, start, dur, speed=1.0):
    """Yield BWxBH uint8 RGB frames, exactly round(dur*FPS) of them."""
    n = int(round(dur * FPS))
    vf = f"setpts=PTS/{speed},fps={FPS},scale={BW}:{BH}:flags=lanczos"
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-ss", str(start), "-i", os.path.join(FOOT, name),
           "-vf", vf, "-frames:v", str(n), "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    size = BW * BH * 3
    last = None
    for _ in range(n):
        buf = p.stdout.read(size)
        if len(buf) == size:
            last = np.frombuffer(buf, np.uint8).reshape(BH, BW, 3)
        yield last
    p.stdout.close(); p.wait()

def still(name, t):
    return next(clip(name, t, 1 / FPS))

def view(fr, z=1.0, cx=0.5, cy=0.5):
    """Crop zoom z around (cx,cy) of a BW x BH frame -> W x H RGBA PIL image."""
    cw, ch = BW / z, BH / z
    x0 = clamp(cx * BW - cw / 2, 0, BW - cw)
    y0 = clamp(cy * BH - ch / 2, 0, BH - ch)
    M = np.float32([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]])
    out = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_AREA if z < 1.2 else cv2.INTER_LINEAR)
    return Image.fromarray(out).convert("RGBA")

def hblur_shift(img, dx, k):
    arr = np.asarray(img.convert("RGB"))
    if k > 1:
        arr = cv2.blur(arr, (int(k), 1))
    M = np.float32([[1, 0, dx], [0, 1, 0]])
    arr = cv2.warpAffine(arr, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return Image.fromarray(arr).convert("RGBA")

def align_to(ref, img):
    """Euclidean ECC alignment of img onto ref (both BW x BH RGB). Returns aligned img."""
    s = 0.25
    a = cv2.cvtColor(cv2.resize(ref, None, fx=s, fy=s), cv2.COLOR_RGB2GRAY).astype(np.float32)
    b = cv2.cvtColor(cv2.resize(img, None, fx=s, fy=s), cv2.COLOR_RGB2GRAY).astype(np.float32)
    warp = np.eye(2, 3, dtype=np.float32)
    try:
        _, warp = cv2.findTransformECC(a, b, warp, cv2.MOTION_EUCLIDEAN,
                                       (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-5), None, 5)
    except cv2.error:
        return img, None
    warp[:, 2] /= s
    out = cv2.warpAffine(img, warp, (BW, BH), flags=cv2.INTER_LINEAR + cv2.WARP_INVERSE_MAP,
                         borderMode=cv2.BORDER_REFLECT)
    return out, warp

def apply_warp(img, warp):
    if warp is None:
        return img
    return cv2.warpAffine(img, warp, (BW, BH), flags=cv2.INTER_LINEAR + cv2.WARP_INVERSE_MAP,
                          borderMode=cv2.BORDER_REFLECT)

# ---------------------------------------------------------------- graphics
def vgrad(h, top_a, bot_a, color=CREAM):
    a = np.linspace(top_a, bot_a, h).astype(np.float32)
    arr = np.zeros((h, W, 4), np.uint8)
    arr[..., 0], arr[..., 1], arr[..., 2] = color
    arr[..., 3] = (a[:, None] * 255).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")

def sticker(text1, text2, d=210):
    im = Image.new("RGBA", (d + 20, d + 20), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.ellipse((10, 10, 10 + d, 10 + d), fill=LAV)
    dr.ellipse((20, 20, d, d), outline=WHITE, width=3)
    t1 = text_img(text1, F("Poppins-Bold.ttf", 26), WHITE, tracking=4)
    t2 = text_img(text2, F("PlayfairDisplay-Italic[wght].ttf", 44, 900), WHITE)
    im.alpha_composite(t1, (im.width // 2 - t1.width // 2, im.height // 2 - t1.height + 6))
    im.alpha_composite(t2, (im.width // 2 - t2.width // 2, im.height // 2 - 12))
    return im

def star(r, color=(255, 255, 255, 255)):
    s = int(r * 2 + 4)
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    c = s / 2
    pts = []
    for i in range(8):
        ang = i * math.pi / 4
        rr = r if i % 2 == 0 else r * 0.28
        pts.append((c + rr * math.sin(ang), c - rr * math.cos(ang)))
    ImageDraw.Draw(im).polygon(pts, fill=color)
    return im

def calendar(month, day, flip_scale=1.0):
    cw, chh = 300, 330
    im = Image.new("RGBA", (cw + 40, chh + 40), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((20, 28, 20 + cw, 28 + chh), 34, fill=(60, 40, 30, 70))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, 20 + cw, 20 + chh), 34, fill=WHITE)
    d.rounded_rectangle((20, 20, 20 + cw, 20 + 96), 34, fill=LAV_DK)
    d.rectangle((20, 80, 20 + cw, 20 + 96), fill=LAV_DK)
    for rx in (90, 250):
        d.rounded_rectangle((rx, 6, rx + 14, 40), 7, fill=TAUPE)
    m = text_img(month, F("Poppins-Bold.ttf", 52), WHITE, tracking=8)
    im.alpha_composite(m, (20 + cw // 2 - m.width // 2, 20 + 48 - m.height // 2))
    n = text_img(day, F("PlayfairDisplay[wght].ttf", 190, 900), BROWN)
    im.alpha_composite(n, (20 + cw // 2 - n.width // 2, 20 + 96 + (chh - 96) // 2 - n.height // 2 - 8))
    if flip_scale != 1.0:
        im = im.resize((im.width, max(1, int(im.height * flip_scale))), Image.BICUBIC)
    return im

# ---------------------------------------------------------------- scenes
# (name, duration)
SCENES = [("s1", 3.0), ("s2", 2.5), ("s3", 3.0), ("s4", 2.5), ("s5", 2.5),
          ("s6", 1.5), ("s7", 5.0), ("s8", 2.5), ("s8b", 3.5), ("s9", 3.0), ("s10", 6.0)]
DUR = dict(SCENES)
START = {}
_acc = 0.0
for _n, _d in SCENES:
    START[_n] = _acc; _acc += _d

STATE = {}

def gen_s1():
    fr = still("IMG_6681.MOV", 11.0)
    top = vgrad(760, 0.35, 0.0, (60, 45, 35))           # slight darken so white text pops
    f1 = F("DMSerifDisplay-Regular.ttf", 84)
    f2 = F("DMSerifDisplay-Regular.ttf", 104)
    l1 = glow_text(text_img("Mommy, stop scroll!", f1, WHITE))
    l2 = glow_text(text_img("First time dalam sejarah", f2, WHITE))
    if l2.width > W - 20:
        l2 = l2.resize((W - 20, int(l2.height * (W - 20) / l2.width)), Image.LANCZOS)
    box = label_box("Eufy buat COMBO 🤍")
    cur = cursor_icon(58)
    n = int(3.0 * FPS)
    for i in range(n):
        t = i / FPS
        z = 1.12 - 0.12 * ease_out(t / 3.0)              # background pull-in
        base = view(fr, z, 0.5, 0.55)
        base.alpha_composite(top, (0, 0))
        # line 1: zoom-in from big, fades in
        p1 = prog(t, 0.0, 0.35)
        if p1 > 0:
            put(base, l1, W / 2, 300, clamp(p1 * 2.5), 1.6 - 0.6 * ease_out(p1))
        # line 2: zoom-in slam
        p2 = prog(t, 0.4, 0.3)
        if p2 > 0:
            shake = 5 * math.sin(t * 90) * (1 - prog(t, 0.7, 0.15)) if p2 >= 1 else 0
            put(base, l2, W / 2 + shake, 405, clamp(p2 * 2.5), 2.2 - 1.2 * ease_out(p2))
        # label box pops, cursor glides in and taps it
        bx, by = W / 2, 540
        pb = prog(t, 0.85, 0.35)
        tap = prog(t, 1.55, 0.12) - prog(t, 1.67, 0.12)  # 0 -> 1 -> 0 press
        if pb > 0:
            put(base, box, bx, by, clamp(pb * 3), ease_back(pb, 2.0) * (1 - 0.05 * tap))
        pc = prog(t, 1.05, 0.5)
        if pc > 0:
            e = ease_out(pc)
            tipx, tipy = bx + box.width / 2 - 95, by + box.height / 2 - 34
            cx = tipx + cur.width / 2 - 4 + 260 * (1 - e)
            cy = tipy + cur.height / 2 - 4 + 220 * (1 - e)
            put(base, cur, cx, cy, clamp(pc * 3), 1 - 0.12 * tap)
        STATE["cover"] = base
        yield base

def gen_s2():
    cap = caption("Wani nak share combo ni 🤍")
    D = DUR["s2"]
    for i, fr in enumerate(clip("IMG_6681.MOV", 0.0, D, speed=1.2)):
        t = i / FPS
        base = view(fr, 1.04)
        anim_caption(base, cap, t, D, start=0.3)
        xf = 1 - ease_in_out(prog(t, 0.0, 0.3))
        if xf > 0:
            put(base, STATE["cover"], W / 2, H / 2, xf)
        yield base

def gen_s3():
    tg, cap = tag("Eufy S1 Pro"), caption("🔋 Ada charging case")
    D = DUR["s3"]
    for i, fr in enumerate(clip("IMG_6684.MOV", 1.5, D)):
        t = i / FPS
        base = view(fr, 1.0 + 0.1 * ease_in_out(t / D), 0.5, 0.55)
        anim_tag(base, tg, t, D, cy=290)
        anim_caption(base, cap, t, D, start=0.3)
        yield base

def gen_s4():
    tg, cap = tag("Eufy S1 Pro"), caption("♨️ Ada heating, lebih selesa")
    for i, fr in enumerate(clip("IMG_6684.MOV", 14.0, 2.5)):
        t = i / FPS
        z = 1.0 + 0.16 * ease_out(prog(t, 0.45, 0.25)) + 0.03 * t / 2.5
        base = view(fr, z, 0.6, 0.55)
        put(base, tg, W / 2, 290, 1 - prog(t, 2.28, 0.2))
        anim_caption(base, cap, t, 2.5, start=0.1)
        yield base

def gen_s5():
    tg, cap = tag("Eufy S1 Pro"), caption("📱 Boleh control guna apps")
    phone = emoji_img("📱", 170)
    frames = list(clip("IMG_6685.MOV", 13.0, 2.5))
    for i, fr in enumerate(frames):
        t = i / FPS
        base = view(fr, 1.0 + 0.08 * t / 2.5)
        put(base, tg, W / 2, 290, 1 - prog(t, 2.28, 0.2))
        anim_caption(base, cap, t, 2.5, start=0.1)
        pp = prog(t, 0.3, 0.45)
        if pp > 0:
            bob = 8 * math.sin(t * 6)
            put(base, phone, 820, 760 + bob, clamp(pp * 3) * (1 - prog(t, 2.28, 0.2)), ease_back(pp, 2.4), rot=-10)
        # whip out
        w = prog(t, 2.5 - 4 / FPS, 4 / FPS)
        if w > 0:
            base = hblur_shift(base, -W * 0.5 * ease_in_out(w), 10 + 120 * w)
        yield base

def gen_s6():
    cap = caption("Lepas pump… botol? 👀")
    for i, fr in enumerate(clip("IMG_6680.MOV", 2.0, 1.5)):
        t = i / FPS
        base = view(fr, 1.05)
        w = 1 - prog(t, 0, 6 / FPS)
        if w > 0:
            base = hblur_shift(base, W * 0.5 * ease_in_out(w), 10 + 120 * w)
        anim_caption(base, cap, t, 1.5, start=0.12)
        yield base

POP_TIMES = [17.25, 19.0, 25.75, 28.0, 39.0, 45.0, 48.5, 52.5, 55.0, 60.0]

def gen_s7():
    tg, cap = tag("Eufy Bottle Washer"), caption("Masuk je semua, settle 😌")
    hand = list(clip("IMG_6501.mov", 13.5, 1.5))
    ref = hand[-1]
    pops = []
    for pt in POP_TIMES:
        img, _ = align_to(ref, still("IMG_6501.mov", pt))
        pops.append(img)
    hold_src = list(clip("IMG_6501.mov", 60.0, 1.5))
    _, hw = align_to(ref, hold_src[0])
    hold = [apply_warp(f, hw) for f in hold_src]
    seq = [(f, None) for f in hand]
    for k, p in enumerate(pops):
        seq += [(p, j) for j in range(6)]
    seq += [(f, "h%d" % j) for j, f in enumerate(hold)]
    D = DUR["s7"]
    seq = seq[:int(D * FPS)]
    for i, (fr, mark) in enumerate(seq):
        t = i / FPS
        z = 1.05
        if isinstance(mark, int):
            z += 0.035 * (1 - ease_out(mark / 3))     # tiny pop bounce
        elif isinstance(mark, str):
            j = int(mark[1:])
            z += 0.07 * ease_out(j / 30)
        base = view(fr, z, 0.5, 0.45)
        anim_tag(base, tg, t, D, cy=290)
        anim_caption(base, cap, t, D, start=0.2)
        yield base

def gen_s8():
    D = DUR["s8"]
    tg = tag("Eufy Bottle Washer")
    words = ["Wash", " · Sterilise", " · Dry"]
    caps = [caption("".join(words[:k + 1])) for k in range(3)]
    for i, fr in enumerate(clip("IMG_6501.mov", 84.0, D)):
        t = i / FPS
        base = view(fr, 1.04 + 0.05 * t / D)
        put(base, tg, W / 2, 290, ease_out(prog(t, 0, 0.2)))
        k = 0 if t < 0.6 else (1 if t < 1.05 else 2)
        st = (0.15, 0.6, 1.05)[k]
        pp = prog(t, st, 0.25)
        s = 1.0 + 0.08 * (1 - ease_out(pp)) if k else 1.0
        a = ease_out(prog(t, 0.15, 0.25))
        put(base, caps[k], W / 2, 1330, a, s)
        yield base

SPRAY_A = (0.3, 1.5)      # front shot: machine running, display counting
SPRAY_B = (21.0, 2.0)     # close-up: water spraying behind the lid

def gen_s8b():
    tg = tag("Eufy Bottle Washer")
    capw = caption("Wash · Sterilise · Dry")
    cap = caption("Tengok air dia memancut 💦")
    D = DUR["s8b"]
    shot_a = list(clip("SPRAY.mov", *SPRAY_A))
    shot_b = list(clip("SPRAY.mov", *SPRAY_B))
    na = len(shot_a)
    for i, fr in enumerate(shot_a + shot_b):
        t = i / FPS
        if i < na:
            base = view(fr, 1.0 + 0.06 * t / SPRAY_A[1], 0.5, 0.4)
        else:
            tb = (i - na) / FPS
            z = 1.0 + 0.12 * (1 - ease_out(tb / 0.25)) + 0.08 * tb / SPRAY_B[1]   # punch-in cut
            base = view(fr, z, 0.5, 0.4)
        put(base, tg, W / 2, 290, 1 - prog(t, D - 0.22, 0.2))
        # carry "Wash · Sterilise · Dry" briefly, then switch caption
        put(base, capw, W / 2, 1330, 1 - prog(t, 0.25, 0.2))
        anim_caption(base, cap, t, D, start=0.35)
        yield base

def gen_s9():
    cap = caption("Combo kegemaran Wani ✨")
    D = DUR["s9"]
    for i, fr in enumerate(clip("IMG_6681.MOV", 10.0, D)):
        t = i / FPS
        base = view(fr, 1.0 + 0.1 * ease_in_out(t / D), 0.5, 0.56)
        anim_caption(base, cap, t, D, start=0.15)
        STATE["s9_last"] = base
        yield base

def gen_s10():
    std = text_img("SAVE THE DATE", F("PlayfairDisplay-Italic[wght].ttf", 92, 800), BROWN)
    promo = text_img("PROMO COMBO", F("Poppins-Bold.ttf", 56), BROWN, tracking=6)
    prod = text_img("Eufy S1 Pro + Bottle Washer", F("Poppins-Medium.ttf", 40), BROWN)
    fol = text_img("🔔 Follow Wani, jangan miss!", F("Poppins-SemiBold.ttf", 44), BROWN)
    cal_nov, cal_dec = calendar("NOV", "30"), calendar("DEC", "1")
    wash = Image.new("RGBA", (W, H), CREAM + (110,))
    stars = [(250, 760, 22, 0.0), (840, 720, 16, 0.4), (810, 1080, 26, 0.8), (270, 1050, 14, 1.2),
             (180, 900, 12, 0.6), (900, 900, 12, 1.0)]
    star_imgs = {r: star(r, (255, 255, 255, 255)) for _, _, r, _ in stars}
    D = DUR["s10"]
    for i, fr in enumerate(clip("IMG_6682.MOV", 0.0, D)):
        t = i / FPS
        small = cv2.resize(fr, (BW // 6, BH // 6), interpolation=cv2.INTER_AREA)
        small = cv2.GaussianBlur(small, (0, 0), 6)
        bg = cv2.resize(small, (BW, BH), interpolation=cv2.INTER_LINEAR)
        base = view(bg, 1.0 + 0.08 * t / D)
        base.alpha_composite(wash)
        # crossfade from s9
        xf = 1 - prog(t, 0, 0.35)
        if xf > 0:
            prev = STATE["s9_last"].copy()
            put(base, prev, W / 2, H / 2, xf)
        pz = 1.0 + 0.04 * ease_in_out(t / D)   # gentle pull-in on the whole layout
        a = ease_out(prog(t, 0.2, 0.5))
        put(base, std, W / 2, 560 - 20 * (1 - a), a, pz * (0.92 + 0.08 * a))
        pc = prog(t, 0.6, 0.45)
        if pc > 0:
            sc = ease_back(pc, 1.8) * pz
            fl = prog(t, 1.25, 0.36)
            if fl < 0.5:
                card = calendar("NOV", "30", max(0.02, 1 - fl * 2)) if fl > 0 else cal_nov
            else:
                card = calendar("DEC", "1", max(0.02, (fl - 0.5) * 2)) if fl < 1 else cal_dec
            put(base, card, W / 2, 900, clamp(pc * 3), sc)
        if t > 1.5:
            for (sx, sy, r, ph) in stars:
                tw = 0.5 + 0.5 * math.sin((t - 1.5) * 5 + ph * 4)
                put(base, star_imgs[r], sx, sy, ease_out(prog(t, 1.5 + ph * 0.3, 0.3)) * (0.35 + 0.65 * tw),
                    0.7 + 0.5 * tw)
        for im, y, st in ((promo, 1160, 1.9), (prod, 1232, 2.15)):
            pp = ease_out(prog(t, st, 0.4))
            put(base, im, W / 2, y + 22 * (1 - pp), pp, pz)
        pf = prog(t, 2.6, 0.45)
        if pf > 0:
            put(base, fol, W / 2, 1360, clamp(pf * 3), ease_back(pf, 2.0) * pz)
        yield base

GENS = {"s1": gen_s1, "s2": gen_s2, "s3": gen_s3, "s4": gen_s4, "s5": gen_s5, "s6": gen_s6,
        "s7": gen_s7, "s8": gen_s8, "s8b": gen_s8b, "s9": gen_s9, "s10": gen_s10}

# ---------------------------------------------------------------- audio (synth SFX)
SR = 44100
def _env(n, a=0.005, d=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)

def sfx_whoosh(dur=0.4, vol=0.35):
    n = int(dur * SR); rng = np.random.default_rng(1)
    x = rng.standard_normal(n)
    out = np.zeros(n); y = 0.0
    for i in range(n):          # sweeping one-pole low-pass
        c = 0.02 + 0.25 * math.sin(math.pi * i / n)
        y += c * (x[i] - y); out[i] = y
    return vol * out / np.abs(out).max() * np.sin(np.linspace(0, math.pi, n))

def sfx_pop(f0=500, f1=1100, dur=0.09, vol=0.35):
    n = int(dur * SR); t = np.arange(n) / SR
    f = np.linspace(f0, f1, n)
    return vol * np.sin(2 * math.pi * np.cumsum(f) / SR) * _env(n, 0.002, 0.03)

def sfx_tik(vol=0.22):
    n = int(0.05 * SR); t = np.arange(n) / SR
    return vol * (np.sin(2 * math.pi * 1900 * t) + 0.5 * np.sin(2 * math.pi * 3100 * t)) * _env(n, 0.001, 0.012)

def sfx_click(vol=0.3):
    n = int(0.04 * SR); rng = np.random.default_rng(2)
    return vol * rng.standard_normal(n) * _env(n, 0.0005, 0.006)

def sfx_ding(f=1568, dur=1.4, vol=0.3):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.sin(2 * math.pi * f * t) + 0.45 * np.sin(2 * math.pi * f * 2.01 * t) + 0.2 * np.sin(2 * math.pi * f * 3.0 * t)
    return vol * s / 1.65 * _env(n, 0.003, 0.35)

def sfx_sparkle(vol=0.16):
    out = np.zeros(int(1.0 * SR))
    for k, f in enumerate((2093, 2637, 3136, 4186)):
        d = sfx_ding(f, 0.6, vol)
        o = int(k * 0.07 * SR); out[o:o + len(d)] += d
    return out

def sfx_water(dur=3.0, vol=0.09):
    n = int(dur * SR); rng = np.random.default_rng(3)
    x = rng.standard_normal(n)
    y = np.convolve(x, np.ones(6) / 6, mode="same")          # soft hiss
    y = y - np.convolve(y, np.ones(200) / 200, mode="same")  # remove rumble
    env = np.minimum(1, np.arange(n) / (0.2 * SR)) * np.minimum(1, (n - np.arange(n)) / (0.3 * SR))
    return vol * y / np.abs(y).max() * env

MUSIC = True

def build_audio(path, total):
    buf = np.zeros(int(total * SR) + SR)
    if MUSIC:
        from music import lofi_track
        m = lofi_track(total, drums_in=START["s2"])
        buf[:len(m)] += 0.30 * m
    def add(t, s):
        o = int(t * SR); buf[o:o + len(s)] += s[:len(buf) - o]
    add(0.0, sfx_whoosh(0.3, 0.15))
    add(0.12, sfx_pop(300, 700, 0.1, 0.3))          # line 1
    add(0.55, sfx_pop(240, 560, 0.14, 0.45))        # line 2 slam
    add(0.95, sfx_pop(650, 1300, 0.08, 0.28))       # label box
    add(1.6, sfx_click(0.4))                        # cursor tap
    add(2.95, sfx_whoosh(0.4, 0.22))              # into S2
    S = START
    add(S["s3"] + 0.3, sfx_click(0.35))                    # lid
    add(S["s4"] + 0.45, sfx_pop(450, 1000, 0.1, 0.32))     # punch-in
    add(S["s5"] + 0.3, sfx_pop(700, 1500, 0.1, 0.3))       # phone icon
    add(S["s6"] - 0.15, sfx_whoosh(0.4, 0.4))              # whip pan
    pop0 = S["s7"] + 1.5
    for k in range(len(POP_TIMES)):
        add(pop0 + 0.2 * k, sfx_tik(0.22 + 0.01 * k))
    add(pop0 + 0.2 * len(POP_TIMES), sfx_ding(1760, 1.2, 0.26))   # basket full
    for st in (0.15, 0.6, 1.05):
        add(S["s8"] + st, sfx_pop(650, 1250, 0.08, 0.28))
    add(S["s8b"], sfx_water(DUR["s8b"], 0.1))              # water
    add(S["s8b"] + SPRAY_A[1], sfx_pop(420, 900, 0.1, 0.25))
    add(S["s9"] - 0.1, sfx_whoosh(0.35, 0.18))
    add(S["s10"] - 0.15, sfx_whoosh(0.4, 0.22))
    add(S["s10"] + 0.6, sfx_pop(400, 900, 0.1, 0.3))       # calendar in
    add(S["s10"] + 1.43, sfx_ding(1568, 1.6, 0.32))        # 1 DEC
    add(S["s10"] + 1.6, sfx_sparkle())
    add(S["s10"] + 2.6, sfx_pop(600, 1200, 0.09, 0.25))    # follow
    buf = buf[:int(total * SR)]
    buf = np.tanh(buf * 2.2) * 0.88 if MUSIC else np.clip(buf, -0.9, 0.9)   # loudness + soft limiter
    st = (np.stack([buf, buf], 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())

# ---------------------------------------------------------------- main
def main():
    global FOOT
    global MUSIC
    FOOT, out = sys.argv[1], sys.argv[2]
    if "--no-music" in sys.argv:
        MUSIC = False
    preview = None
    if "--preview" in sys.argv:
        preview = [float(x) for x in sys.argv[sys.argv.index("--preview") + 1].split(",")]
    total = sum(d for _, d in SCENES)
    if preview is not None:
        os.makedirs(out, exist_ok=True)
        want = {int(round(p * FPS)): p for p in preview}
        g = 0
        for name, dur in SCENES:
            n = int(round(dur * FPS))
            if not any(g <= k < g + n for k in want) and name not in ("s1", "s9"):
                g += n; continue
            for j, fr in enumerate(GENS[name]()):
                if g + j in want:
                    fr.convert("RGB").save(os.path.join(out, f"t{want[g + j]:05.2f}.jpg"), quality=88)
            g += n
        return
    wav = out + ".wav"
    build_audio(wav, total)
    enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
                            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                            "-profile:v", "high", "-movflags", "+faststart",
                            "-c:a", "aac", "-b:a", "192k", "-shortest", out], stdin=subprocess.PIPE)
    count = 0
    for name, dur in SCENES:
        n = int(round(dur * FPS))
        k = 0
        for fr in GENS[name]():
            if k >= n: break
            enc.stdin.write(fr.convert("RGB").tobytes()); k += 1; count += 1
        while k < n:                         # safety pad
            enc.stdin.write(fr.convert("RGB").tobytes()); k += 1; count += 1
        print(f"{name}: {k} frames", flush=True)
    enc.stdin.close(); enc.wait()
    os.remove(wav)
    print("done", out, count / FPS, "s")

if __name__ == "__main__":
    main()
