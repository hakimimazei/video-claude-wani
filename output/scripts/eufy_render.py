import sys, subprocess, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

D = '/tmp/claude-0/-home-user-video-claude-wani/1f704103-9f7f-5bfe-b8bc-384c7c73849a/scratchpad'
SRC = D + '/raw/IMG_0772.MOV'
T0, DUR, FPS = 14.25, 35.95, 30
OW, OH = 1080, 1920
SW, SH = 2160, 3840  # displayed source size

# ---------------- easing ----------------
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_io(x): x = clamp(x); return x * x * (3 - 2 * x)
def back_out(x, s=1.7):
    x = clamp(x); x -= 1; return x * x * ((s + 1) * x + s) + 1
def lerp(a, b, x): return a + (b - a) * x

# ---------------- fonts / text ----------------
def fredoka(sz, w=700):
    f = ImageFont.truetype(D + '/fonts/Fredoka.ttf', sz); f.set_variation_by_axes([w, 100]); return f
def nunito(sz, w=800):
    f = ImageFont.truetype(D + '/fonts/Nunito.ttf', sz); f.set_variation_by_axes([w]); return f
EMOJI = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)

def emoji_img(ch, h):
    im = Image.new('RGBA', (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), ch, font=EMOJI, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)

def text_line(parts, font, fill, stroke=0, stroke_fill=None, emoji_h=None):
    """parts: list of ('t', str) or ('e', emoji). returns RGBA"""
    asc, desc = font.getmetrics(); H = asc + desc + 2 * stroke + 8
    eh = emoji_h or int(asc * 0.95)
    pieces = []
    for kind, s in parts:
        if kind == 't':
            w = int(font.getlength(s)) + 2 * stroke + 4
            im = Image.new('RGBA', (w, H), (0, 0, 0, 0))
            ImageDraw.Draw(im).text((stroke + 2, stroke + 4), s, font=font, fill=fill,
                                    stroke_width=stroke, stroke_fill=stroke_fill)
            pieces.append(im)
        else:
            e = emoji_img(s.replace('\ufe0f', ''), eh)
            if e.width > eh * 1.15: e = e.resize((int(eh * 1.15), int(e.height * eh * 1.15 / e.width)), Image.LANCZOS)
            bw = int(eh * 1.15) + 8; im = Image.new('RGBA', (bw, H), (0, 0, 0, 0))
            im.paste(e, ((bw - e.width) // 2, (H - e.height) // 2 + 2), e); pieces.append(im)
    W = sum(p.width for p in pieces)
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0)); x = 0
    for p in pieces: out.paste(p, (x, 0), p); x += p.width
    return out

def with_shadow(im, blur=6, off=(0, 4), alpha=110):
    pad = blur * 3
    W, H = im.width + 2 * pad, im.height + 2 * pad
    a = Image.new('L', (W, H), 0); a.paste(im.split()[3], (pad + off[0], pad + off[1]))
    a = a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v * alpha // 255)
    sh = Image.new('RGBA', (W, H), (40, 20, 25, 0)); sh.putalpha(a)
    sh.alpha_composite(im, (pad, pad)); return sh

def headline(lines, sz=66):
    f = fredoka(sz, 650)
    ims = [text_line(l, f, (255, 255, 255), stroke=3, stroke_fill=(70, 40, 50)) for l in lines]
    W = max(i.width for i in ims); H = sum(i.height for i in ims) - 10 * (len(ims) - 1)
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0)); y = 0
    for i in ims: out.alpha_composite(i, ((W - i.width) // 2, y)); y += i.height - 10
    return with_shadow(out)

def flower(r, petal=(255, 158, 196), center=(255, 214, 90)):
    s = int(r * 4.4); im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = s / 2
    for k in range(5):
        a = k * 2 * math.pi / 5 - math.pi / 2
        px, py = c + math.cos(a) * r * 1.05, c + math.sin(a) * r * 1.05
        d.ellipse([px - r * 0.85, py - r * 0.85, px + r * 0.85, py + r * 0.85], fill=petal)
    d.ellipse([c - r * 0.55, c - r * 0.55, c + r * 0.55, c + r * 0.55], fill=center)
    return im

def benefit_box(lines, width=600, n=None):
    """returns (box_bg RGBA, list of (line_img, (x,y)))"""
    f = nunito(46, 850)
    imgs = [text_line(l, f, (25, 20, 22), emoji_h=46) for l in lines]
    lh = 70; padx, pady = 36, 26
    W = max(width, max(i.width for i in imgs) + 2 * padx); H = lh * (n or len(lines)) + 2 * pady
    pad = 40
    bg = Image.new('RGBA', (W + 2 * pad, H + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(bg)
    d.rounded_rectangle([pad, pad, pad + W, pad + H], radius=30, fill=(255, 255, 255, 245),
                        outline=(255, 182, 210), width=4)
    bg = with_shadow(bg, blur=10, off=(0, 6), alpha=70)
    off = 30  # with_shadow pad
    fl1, fl2, fl3 = flower(17), flower(11, (255, 120, 170)), flower(9)
    bg.alpha_composite(fl1, (off + pad - fl1.width // 2 + 6, off + pad - fl1.height // 2 + 6))
    bg.alpha_composite(fl2, (off + pad + 34, off + pad - fl2.height // 2 - 2))
    bg.alpha_composite(fl1, (off + pad + W - fl1.width // 2 - 6, off + pad + H - fl1.height // 2 - 6))
    bg.alpha_composite(fl3, (off + pad + W - 60, off + pad + H - fl3.height // 2 + 2))
    pos = [(off + pad + padx, off + pad + pady + k * lh + (lh - i.height) // 2) for k, i in enumerate(imgs)]
    return bg, list(zip(imgs, pos))

def calendar_card():
    W, H = 330, 360; pad = 30
    im = Image.new('RGBA', (W + 2 * pad, H + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([pad, pad, pad + W, pad + H], radius=34, fill=(255, 255, 255, 255))
    d.rounded_rectangle([pad, pad, pad + W, pad + 100], radius=34, fill=(236, 64, 110))
    d.rectangle([pad, pad + 60, pad + W, pad + 100], fill=(236, 64, 110))
    for rx in (pad + 80, pad + W - 80):  # rings
        d.rounded_rectangle([rx - 9, pad - 18, rx + 9, pad + 26], radius=9, fill=(90, 50, 60))
    f1 = fredoka(48, 650); t = 'DISEMBER'
    d.text((pad + W / 2, pad + 56), t, font=f1, fill='white', anchor='mm')
    f2 = fredoka(170, 700); d.text((pad + W / 2, pad + 205), '1', font=f2, fill=(45, 30, 35), anchor='mm')
    f3 = fredoka(44, 650); d.text((pad + W / 2, pad + 318), '8:00 MALAM', font=f3, fill=(236, 64, 110), anchor='mm')
    im = with_shadow(im, blur=12, off=(0, 8), alpha=90)
    fl = flower(14); im.alpha_composite(fl, (30 + pad + W - fl.width // 2 - 8, 30 + pad + H - fl.height // 2 - 8))
    return im

def pill(parts, sz=34, bg=(236, 64, 110), fg=(255, 255, 255)):
    t = text_line(parts, nunito(sz, 850), fg, emoji_h=sz)
    W, H = t.width + 40, t.height + 6
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([0, 0, W - 1, H - 1], radius=H // 2, fill=bg)
    im.alpha_composite(t, (20, 3)); return with_shadow(im, blur=6, off=(0, 3), alpha=80)

def small_caption(s, sz=36):
    t = text_line([('t', s)], nunito(sz, 800), (255, 255, 255), stroke=2, stroke_fill=(70, 40, 50))
    return with_shadow(t, blur=4, off=(0, 2), alpha=120)

# ---------------- overlay elements ----------------
def to_np(im): return np.asarray(im, dtype=np.uint8)
E = {}
def hook_line(parts, fill, sz=76):
    f = ImageFont.truetype(D + '/fonts/BagelFatOne-Regular.ttf', sz)
    l = text_line(parts, f, fill, stroke=6, stroke_fill=(92, 24, 52))
    a_ = l.split()[3]; sh = Image.new('RGBA', (l.width, l.height + 8), (0, 0, 0, 0))
    sol = Image.new('RGBA', l.size, (92, 24, 52, 255)); sol.putalpha(a_); sh.alpha_composite(sol, (0, 7))
    sh.alpha_composite(l, (0, 0))
    return with_shadow(sh, blur=8, off=(0, 6), alpha=90)
E['head1'] = to_np(hook_line([('t', '2 barang Eufy yang')], (255, 255, 255)))
E['head2'] = to_np(hook_line([('t', 'tak menyesal beli '), ('e', '✨')], (255, 132, 178)))
E['bw'] = to_np(headline([[('t', 'Eufy Bottle Washer')]], 62))
E['s1'] = to_np(headline([[('t', 'Eufy S1 Pro')]], 62))
E['date1'] = to_np(headline([[('e', '📌'), ('t', ' 1 DISEMBER')]], 70))
E['date2'] = to_np(headline([[('t', '8 MALAM '), ('e', '🌙')]], 70))
E['live'] = to_np(pill([('t', 'LIVE @tnnursyazwani')], 30))
E['survey'] = to_np(headline([[('t', 'Dah lama survey? '), ('e', '👀')]], 62))
E['cal'] = to_np(calendar_card())
E['bell'] = to_np(emoji_img('🔔', 84))
def serif_disc(lines, sz=30):
    f = ImageFont.truetype(D + '/fonts/Merriweather.ttf', sz); f.set_variation_by_axes([700, 100, 18])
    ims = [text_line([('t', l)], f, (255, 255, 255), stroke=3, stroke_fill=(0, 0, 0)) for l in lines]
    W = max(i.width for i in ims); H = sum(i.height - 8 for i in ims) + 8
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0)); y = 0
    for i in ims: out.alpha_composite(i, ((W - i.width) // 2, y)); y += i.height - 8
    return out
E['disc'] = to_np(serif_disc(['Disclaimer: Harga', 'mungkin berbeza selepas', 'promosi tamat']))
B1 = [[('e', '🎁'), ('t', '  Free gift')], [('e', '🎟️'), ('t', '  Voucher')], [('e', '⚡'), ('t', '  Flash sale')]]
B2 = [[('e', '⚡'), ('t', '  Flash sale 15 minit')], [('e', '💸'), ('t', '  Harga murah')],
      [('e', '🎁'), ('t', '  Free gift')], [('e', '🎉'), ('t', '  Join giveaway')]]
for key, L, w in (('box1', B1, 470), ('box2', B2, 520)):
    E[key] = [to_np(benefit_box(L, w, n)[0]) for n in range(1, len(L) + 1)]
    E[key + 'l'] = [(to_np(i), p) for i, p in benefit_box(L, w)[1]]

def paste(frame, img, cx, cy, scale=1.0, alpha=1.0, angle=0.0):
    """frame: float32 HxWx3 0..255; img: uint8 RGBA. centered at cx,cy"""
    if alpha <= 0.003 or scale <= 0.01: return
    h, w = img.shape[:2]
    if scale != 1.0 or angle != 0.0:
        M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, scale)
        nw, nh = int(w * scale * 1.3) + 4, int(h * scale * 1.3) + 4
        M[0, 2] += nw / 2 - w / 2; M[1, 2] += nh / 2 - h / 2
        img = cv2.warpAffine(img, M, (nw, nh), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
        h, w = nh, nw
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    fx0, fy0, fx1, fy1 = max(0, x0), max(0, y0), min(OW, x0 + w), min(OH, y0 + h)
    if fx1 <= fx0 or fy1 <= fy0: return
    sub = img[fy0 - y0:fy1 - y0, fx0 - x0:fx1 - x0].astype(np.float32)
    a = sub[..., 3:4] / 255.0 * alpha
    reg = frame[fy0:fy1, fx0:fx1]
    reg *= (1 - a); reg += sub[..., :3] * a

def pop(t, tin, tout, dur_in=0.35, dur_out=0.22):
    """returns (scale, alpha) for pop-in/fade-out element"""
    if t < tin or t > tout + dur_out: return 0, 0
    if t < tin + dur_in:
        x = (t - tin) / dur_in; return lerp(0.55, 1.0, back_out(x)), ease_out(x * 1.6)
    if t > tout:
        x = (t - tout) / dur_out; return lerp(1.0, 0.92, x), 1 - ease_io(x)
    return 1.0, 1.0

# times below are RAW timestamps
def draw_overlays(F, r):
    # headline hook
    s, a = pop(r, 14.32, 17.2, 0.4); paste(F, E['head1'], 540, 255 - 30 * (1 - a), s, a, angle=10 * (1 - s))
    wob = 2.5 * math.sin((r - 14.9) * 5) if r > 14.9 else 0
    s, a = pop(r, 14.62, 17.2, 0.45); paste(F, E['head2'], 540, 340 - 30 * (1 - a), s * (1 + 0.012 * wob), a,
                                            angle=-10 * (1 - s) + wob * 0.6)
    # product labels (during close-ups)
    s, a = pop(r, 17.85, 19.25); paste(F, E['bw'], 540, 330 + 40 * (1 - a), s, a)
    s, a = pop(r, 19.7, 21.0); paste(F, E['s1'], 540, 330 + 40 * (1 - a), s, a)
    # date + time (no calendar) with float
    fl = 6 * math.sin((r - 21) * 3.0)
    s, a = pop(r, 22.3, 24.2); paste(F, E['date1'], 540, 240 + fl, s, a, angle=8 * (1 - s))
    s, a = pop(r, 23.45, 24.2); paste(F, E['date2'], 540, 335 - fl, s, a, angle=-8 * (1 - s))
    s, a = pop(r, 21.5, 24.2, 0.3); paste(F, E['live'], 540, 430 + 20 * (1 - a), 1.0, a)
    # box 1
    for key, lines, tin, touts, top in (('box1', 'box1l', 25.75, (25.75, 26.85, 29.15), 150),
                                        ('box2', 'box2l', 31.6, (31.6, 35.6, 36.6, 37.95), 150)):
        tend = 29.8 if key == 'box1' else 38.85
        if tin <= r <= tend + 0.25:
            nvis = sum(1 for tl in touts if r >= tl)
            bg = E[key][nvis - 1]; cy = top + bg.shape[0] / 2; x = (r - tin) / 0.3
            ab = ease_out(x) * (1 - ease_io((r - tend) / 0.25) if r > tend else 1)
            sb = lerp(0.85, 1.0, back_out(x))
            # draw box with lines composited into a temp RGBA (so scale applies to all)
            tmp = bg.copy().astype(np.float32)
            for (li, (px, py)), tl in zip(E[lines], touts):
                if r < tl: continue
                y = (r - tl) / 0.3; la = ease_out(y); dy = int(18 * (1 - la))
                h, w = li.shape[:2]
                yy0 = py + dy; yy1 = min(tmp.shape[0], yy0 + h)
                seg = li[:yy1 - yy0].astype(np.float32)
                aa = seg[..., 3:4] / 255 * la
                reg = tmp[yy0:yy1, px:px + w]
                reg[..., :3] = reg[..., :3] * (1 - aa) + seg[..., :3] * aa
            paste(F, np.clip(tmp, 0, 255).astype(np.uint8), 540, cy, sb, ab)
    # survey
    s, a = pop(r, 40.35, 43.8); paste(F, E['survey'], 540, 300 - 30 * (1 - a), s, a)
    # calendar CTA
    if r >= 44.6:
        x = (r - 44.6) / 0.55
        cy = lerp(-250, 330, back_out(x, 1.4))
        wig = 0.0
        for tw in (44.6, 46.35):
            if tw <= r < tw + 0.9: wig += 7 * math.sin((r - tw) * 28) * math.exp(-(r - tw) * 4)
        paste(F, E['cal'], 540, cy, 1.0, 1.0, angle=wig)
        # bell ringing at top right corner
        ang = 0
        for tw in (44.75, 46.35):
            if tw <= r < tw + 1.2: ang += 25 * math.sin((r - tw) * 30) * math.exp(-(r - tw) * 3)
        sb, ab = pop(r, 44.75, 99, 0.3)
        paste(F, E['bell'], 540 + 175, cy - 170, sb, ab, angle=ang)
        sl, al = pop(r, 45.0, 99, 0.3)
        paste(F, E['live'], 540, cy + 240, sl, al)
    # disclaimer
    s, a = pop(r, 21.15, 99, 0.3)
    paste(F, E['disc'], 1050 - E['disc'].shape[1] / 2, 1640, 1.0, a)

# ---------------- camera ----------------
FACE = np.array([265., 394.])
CEN = np.array([270., 480.])
def anchor(z, a=FACE): return a + (CEN - a) / z
def keys(r, ks):
    """ks: list of (t, z) piecewise smooth interp"""
    if r <= ks[0][0]: return ks[0][1]
    for (t0, z0), (t1, z1) in zip(ks, ks[1:]):
        if r <= t1: return lerp(z0, z1, ease_io((r - t0) / (t1 - t0)))
    return ks[-1][1]

def camera(r):
    if r < 17.65:
        if r < 14.8: z = lerp(1.32, 1.08, ease_out((r - 14.25) / 0.55))
        else: z = keys(r, [(14.8, 1.08), (17.65, 1.13)])
        c = anchor(z)
    elif r < 19.5:  # bottle washer close-up
        z = keys(r, [(17.65, 2.05), (19.5, 2.15)]); c = np.array([350., 725.])
    elif r < 21.1:  # S1 Pro close-up
        z = keys(r, [(19.5, 2.40), (21.1, 2.55)]); c = np.array([215., 685.])
    elif r < 29.95:
        z = keys(r, [(21.1, 1.0), (24.4, 1.07), (29.95, 1.0)]); c = anchor(z)
    elif r < 38.95:
        z = keys(r, [(29.95, 1.12), (38.95, 1.06)]); c = anchor(z)
    elif r < 43.85:
        z = keys(r, [(38.95, 1.0), (43.85, 1.06)]); c = anchor(z)
    else:
        z = keys(r, [(43.85, 1.06), (44.15, 1.2), (44.55, 1.2), (45.3, 1.04), (50.3, 1.0)]); c = anchor(z)
    c = c.copy()
    c[0] = clamp(c[0], 270 / z, 540 - 270 / z); c[1] = clamp(c[1], 480 / z, 960 - 480 / z)
    return z, c

def affine(z, c, m, o):
    a = m / (o * z)
    return np.array([[a, 0, m * (c[0] - 270 / z)], [0, a, m * (c[1] - 480 / z)]], np.float32)

def white_fade(r):
    w = 0.0
    for ts in (17.65, 19.5):
        w = max(w, 1 - abs(r - ts) / 0.3)
    return ease_io(clamp(w))

# ---------------- grade + background ----------------
def make_lut():
    x = np.arange(256) / 255.0
    base = x ** 0.80
    base = base + 0.05 * (1 - base) ** 2.5          # lift shadows
    base = base + 0.04 * np.sin(np.pi * base) * (base - 0.45)  # soft contrast
    out = []
    for g, lift in ((1.02, 0.008), (1.03, 0.012), (1.05, 0.022)):
        out.append(np.clip((base * g + lift) * 255, 0, 255).astype(np.uint8))
    return out
LUT = make_lut()

def grade(img):  # img uint8 RGB
    o = np.stack([cv2.LUT(img[..., k], LUT[k]) for k in range(3)], -1)
    hsv = cv2.cvtColor(o, cv2.COLOR_RGB2HSV)
    hsv[..., 1] = cv2.LUT(hsv[..., 1], np.clip(np.arange(256) * 1.10, 0, 255).astype(np.uint8))
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)

# light pattern in 540x960 coords
rng = np.random.default_rng(7)
yy, xx = np.mgrid[0:960, 0:540].astype(np.float32)
ang = math.radians(38)
dd = xx * math.cos(ang) + yy * math.sin(ang)
beam = np.exp(-((dd - 470) / 95) ** 2) + 0.75 * np.exp(-((dd - 690) / 70) ** 2)
glow = np.exp(-(((xx - 290) / 210) ** 2 + ((yy - 340) / 230) ** 2))
leaf = Image.new('L', (700, 1100), 0); ld = ImageDraw.Draw(leaf)
for _ in range(140):
    cx, cy = rng.uniform(0, 700), rng.uniform(0, 700)
    if rng.random() < 0.55: cx = rng.uniform(380, 700) if rng.random() < .6 else rng.uniform(0, 180)
    L, Wd = rng.uniform(16, 42), rng.uniform(7, 15); a = rng.uniform(0, math.pi)
    pts = [(cx + math.cos(a + s) * L * math.cos(s2) , cy + math.sin(a + s) * Wd) for s, s2 in ((0, 0),)]
    poly = []
    for k in range(16):
        t = k / 16 * 2 * math.pi
        px, py = L * math.cos(t), Wd * math.sin(t)
        poly.append((cx + px * math.cos(a) - py * math.sin(a), cy + px * math.sin(a) + py * math.cos(a)))
    ld.polygon(poly, fill=255)
    ld.line([(cx, cy), (cx + L * 1.6 * math.cos(a + .4), cy + L * 1.6 * math.sin(a + .4))], fill=200, width=3)
leaf = np.asarray(leaf.filter(ImageFilter.GaussianBlur(7)), np.float32) / 255
WALL = np.zeros((960, 540), np.float32)
WALL[:525] = 1; WALL[525:585] = np.linspace(1, 0, 60)[:, None]
WALL[:800, :120] = 1; WALL[:800, 525:] = 1
WALL = cv2.GaussianBlur(WALL, (0, 0), 12)

def light_map(r):
    return SOFT, glow

def person_mask(small, plate):  # 270x480 uint8 RGB both
    d = np.abs(small.astype(np.int16) - plate.astype(np.int16)).max(-1)
    m = (d > 26).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    m = cv2.dilate(m, np.ones((5, 5), np.uint8))
    return cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2.5)

def read_frame_at(t, scale=(SW, SH)):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', SRC, '-frames:v', '1', '-vf',
                        f'scale={scale[0]}:{scale[1]}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                       capture_output=True)
    return np.frombuffer(p.stdout, np.uint8).reshape(scale[1], scale[0], 3)

PLATE = cv2.resize(read_frame_at(52.8), (270, 480), interpolation=cv2.INTER_AREA)
TINT = np.array([1.0, 1.0, 1.0], np.float32)
SOFT = (np.exp(-(((xx - 470) / 260) ** 2 + ((yy - 120) / 330) ** 2)) +
        0.6 * np.exp(-(((xx - 40) / 200) ** 2 + ((yy - 200) / 300) ** 2))).astype(np.float32)

def process(src, r):
    """src uint8 2160x3840 RGB -> output float32 1080x1920"""
    z, c = camera(r)
    small = cv2.resize(src, (270, 480), interpolation=cv2.INTER_AREA)
    if z < 1.6:
        lvl = cv2.resize(src, (1620, 2880), interpolation=cv2.INTER_AREA); m = 3.0
    else:
        lvl = src; m = 4.0
    out = cv2.warpAffine(lvl, affine(z, c, m, 2.0), (OW, OH), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
                         borderMode=cv2.BORDER_REPLICATE)
    out = grade(out).astype(np.float32)
    # background light (computed in 540 coords, warped to low-res output 270x480)
    pm = person_mask(small, PLATE)  # 270x480 in source 0.5 scale
    pm540 = cv2.resize(pm, (540, 960))
    bl, gl = light_map(r)
    wl = WALL * (1 - pm540)
    lay = np.stack([bl * wl, gl * wl], -1)
    lay_o = cv2.warpAffine(lay, affine(z, c, 1.0, 0.5), (270, 480), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
                           borderMode=cv2.BORDER_REPLICATE)
    lay_o = cv2.resize(lay_o, (OW, OH), interpolation=cv2.INTER_LINEAR)
    b, g = lay_o[..., 0:1], lay_o[..., 1:2]
    out *= (1 + 0.10 * b * TINT + 0.06 * g)
    out = 255 - (255 - out) * (1 - 0.18 * b - 0.08 * g)  # airy clean white
    out += 0.45 * (out - cv2.GaussianBlur(out, (0, 0), 1.3))  # crisp
    out *= VIG
    np.clip(out, 0, 255, out)
    if not (17.65 <= r < 21.1): beauty(out, r)
    np.clip(out, 0, 255, out)
    wf = white_fade(r)
    if wf > 0: out = out * (1 - wf) + 255 * wf
    draw_overlays(out, r)
    return out

# ---------------- face beauty filter ----------------
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
LMK = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=D + '/face_landmarker.task'), num_faces=1,
    min_face_detection_confidence=0.5))
FACE_OVAL = [10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
LIPS_OUT = [61,146,91,181,84,17,314,405,321,375,291,409,270,269,267,0,37,39,40,185]
LIPS_IN = [78,95,88,178,87,14,317,402,318,324,308,415,310,311,312,13,82,81,80,191]
EYE_L = [33,7,163,144,145,153,154,155,133,173,157,158,159,160,161,246]
EYE_R = [263,249,390,373,374,380,381,382,362,398,384,385,386,387,388,466]
BROW_L = [70,63,105,66,107,55,65,52,53,46]; BROW_R = [300,293,334,296,336,285,295,282,283,276]
_ema = {'p': None}
import os
LIPCOL, LIPADD = [float(v) for v in os.environ.get('LIPCOL','1.30,0.74,0.80').split(',')], [float(v) for v in os.environ.get('LIPADD','8,0,4').split(',')]

def landmarks(out_u8):
    cx, cy, S = 530, 760, 640  # face anchor stays near here in face shots
    x0, y0 = cx - S // 2, cy - S // 2
    crop = np.ascontiguousarray(out_u8[y0:y0 + S, x0:x0 + S])
    res = LMK.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=crop))
    if not res.face_landmarks: _ema['p'] = None; return None
    p = np.array([[l.x * S + x0, l.y * S + y0] for l in res.face_landmarks[0]], np.float32)
    _ema['raw'] = p.copy()
    if _ema['p'] is not None and np.abs(p - _ema['p']).mean() < 25: p = 0.45 * p + 0.55 * _ema['p']
    _ema['p'] = p; return p

def beauty(out, r):
    """out float32 RGB 0..255 (modified in place)"""
    p = landmarks(np.clip(out, 0, 255).astype(np.uint8))
    if p is None: return
    oval = p[FACE_OVAL]; x0, y0 = np.maximum(oval.min(0) - 60, 0).astype(int); x1, y1 = np.minimum(oval.max(0) + 60, [OW, OH]).astype(int)
    if x1 - x0 < 40 or y1 - y0 < 40: return
    roi = out[y0:y1, x0:x1]; off = np.array([x0, y0], np.float32)
    h, w = roi.shape[:2]
    def poly(idx, val=1.0, m=None):
        m = np.zeros((h, w), np.float32) if m is None else m
        cv2.fillPoly(m, [np.round(p[idx] - off).astype(np.int32)], val, lineType=cv2.LINE_AA); return m
    face = poly(FACE_OVAL)
    fs = max(4, int((x1 - x0) * 0.025))
    face = cv2.GaussianBlur(cv2.erode(face, np.ones((fs, fs), np.uint8)), (0, 0), fs * 1.2)
    feat = np.zeros((h, w), np.float32)
    for idx in (EYE_L, EYE_R, LIPS_OUT, BROW_L, BROW_R): poly(idx, 1.0, feat)
    feat = cv2.GaussianBlur(cv2.dilate(feat, np.ones((7, 7), np.uint8)), (0, 0), 3)
    skin = face * (1 - feat)
    u8 = np.clip(roi, 0, 255).astype(np.uint8)
    # 1) smooth skin (keep a little texture)
    sm = cv2.bilateralFilter(u8, 0, 22, max(3, fs * 0.6)).astype(np.float32)
    detail = roi - cv2.GaussianBlur(roi, (0, 0), 1.2)      # keep fine skin texture
    k = (0.50 * skin)[..., None]
    res = roi * (1 - k) + (sm + 0.8 * detail) * k
    # 2) glow: lift + warm + soft bloom on face
    bloom = cv2.GaussianBlur(res, (0, 0), fs * 2.5)
    gk = (face)[..., None]
    lifted = res * np.array([1.04, 1.025, 1.03], np.float32) + 4
    res = res * (1 - gk) + lifted * gk
    # clarity: restore face contrast + crisp detail (no haze)
    mean = cv2.GaussianBlur(res, (0, 0), fs * 3)
    res = res + 0.12 * gk * (res - mean)
    res = res + 0.30 * gk * (res - cv2.GaussianBlur(res, (0, 0), 1.4))
    # 2b) soft rosy cheeks
    fw = (x1 - x0 - 120)
    blush = np.zeros((h, w), np.float32)
    for ci in (50, 280):
        cc = np.round(p[ci] - off).astype(int)
        cv2.circle(blush, tuple(cc), max(3, int(fw * 0.13)), 1.0, -1, lineType=cv2.LINE_AA)
    blush = cv2.GaussianBlur(blush, (0, 0), max(2, fw * 0.08)) * skin
    bk = (0.16 * blush)[..., None]
    res = res * (1 - bk) + (res * np.array([1.0, 0.80, 0.82], np.float32) + np.array([12, 0, 4], np.float32)) * bk
    # 3) lipstick (subtle rose)
    pr = _ema['raw']
    def rpoly(idx):
        m = np.zeros((h, w), np.float32)
        cv2.fillPoly(m, [np.round(pr[idx] - off).astype(np.int32)], 1.0, lineType=cv2.LINE_AA); return m
    lips = np.clip(rpoly(LIPS_OUT) - rpoly(LIPS_IN), 0, 1)
    lips = cv2.erode(lips, np.ones((3, 3), np.uint8))
    # only tint pixels that are actually lip-coloured (redder than surrounding skin)
    rg = res[..., 0] - res[..., 1]
    ring = np.clip(cv2.dilate(rpoly(LIPS_OUT), np.ones((25, 25), np.uint8)) - cv2.dilate(rpoly(LIPS_OUT), np.ones((7, 7), np.uint8)), 0, 1)
    skin_rg = np.median(rg[ring > 0.5]) if (ring > 0.5).any() else 20
    gate = np.clip((rg - skin_rg - 4) / 10, 0, 1)
    lips = cv2.GaussianBlur(lips * gate, (0, 0), 1.0)[..., None]
    lum = (res * np.array([0.3, 0.55, 0.15], np.float32)).sum(-1, keepdims=True)
    rose = np.clip(lum * np.array(LIPCOL, np.float32) + np.array(LIPADD, np.float32), 0, 255)
    res = res * (1 - 0.55 * lips) + rose * (0.55 * lips)
    # 4) focus: crisp eyes
    eyes = poly(EYE_L); poly(EYE_R, 1.0, eyes)
    eyes = cv2.GaussianBlur(cv2.dilate(eyes, np.ones((9, 9), np.uint8)), (0, 0), 3)[..., None]
    sharp = res + 0.6 * (res - cv2.GaussianBlur(res, (0, 0), 2))
    res = res * (1 - eyes) + sharp * eyes
    out[y0:y1, x0:x1] = res
    # spotlight around face
    c = oval.mean(0); rad = (x1 - x0) * 1.6
    sp = np.exp(-(((SPX - c[0]) ** 2 + (SPY - c[1]) ** 2) / (rad * rad)))
    out *= (0.975 + 0.06 * sp)[..., None]

SPY, SPX = np.mgrid[0:OH, 0:OW].astype(np.float32)
vy, vx = SPY, SPX
VIG = (1 - 0.10 * np.clip((((vx - 540) / 620) ** 2 + ((vy - 900) / 1150) ** 2) - 0.25, 0, 1))[..., None]

if __name__ == '__main__':
    if sys.argv[1] == 'test':
        ts = [float(x) for x in sys.argv[2:]]
        tiles = []
        for t in ts:
            o = process(read_frame_at(t), t)
            tiles.append(cv2.resize(np.clip(o, 0, 255).astype(np.uint8), (360, 640), interpolation=cv2.INTER_AREA))
        rows = [np.concatenate(tiles[i:i + 5] + [np.zeros_like(tiles[0])] * (5 - len(tiles[i:i + 5])), 1)
                for i in range(0, len(tiles), 5)]
        Image.fromarray(np.concatenate(rows, 0)).save(D + '/test.jpg', quality=88)
        if len(ts) == 1: Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).save(D + '/test_full.jpg', quality=92)
    elif sys.argv[1] == 'render':
        dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(T0), '-t', str(DUR), '-i', SRC, '-vf',
                                f'scale={SW}:{SH},fps={FPS}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                               stdout=subprocess.PIPE, bufsize=10 ** 8)
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH}',
                                '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19',
                                '-pix_fmt', 'yuv420p', D + '/video_only.mp4'], stdin=subprocess.PIPE)
        n = 0; fsz = SW * SH * 3
        while True:
            buf = dec.stdout.read(fsz)
            if len(buf) < fsz: break
            r = T0 + n / FPS
            o = process(np.frombuffer(buf, np.uint8).reshape(SH, SW, 3), r)
            enc.stdin.write(np.clip(o, 0, 255).astype(np.uint8).tobytes()); n += 1
            if n % 60 == 0: print(n, flush=True)
        enc.stdin.close(); enc.wait(); print('frames', n)
