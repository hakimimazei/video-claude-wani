"""Draw caption/hook/sticker overlays as RGBA images (1080x1920).
Used for review mockups now; the same functions will feed the final render."""
import json, math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from functools import lru_cache
F = lru_cache(None)(lambda n, s: ImageFont.truetype(os.path.join(ROOT, "assets/fonts", n), s))
@lru_cache(None)
def load_img(path):
    k = Image.open(os.path.join(ROOT, path)).convert("RGBA")
    k = k.crop(k.getbbox()); r = 720 / k.height
    return k.resize((int(k.width * r), 720), Image.LANCZOS)
EMOJI = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
W, H = 1080, 1920
YELLOW, WHITE, BROWN, RED = (255, 214, 0), (255, 255, 255), (74, 44, 30), (230, 30, 50)

@lru_cache(None)
def emoji(ch, size):
    im = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((70, 70), ch, font=EMOJI, embedded_color=True, anchor="mm")
    im = im.crop(im.getbbox())
    r = size / max(im.size)
    return im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)

def text_block(text, font, fill, stroke=14, stroke_fill=BROWN, shadow=True):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    l, t, r, b = d.textbbox((0, 0), text, font=font, stroke_width=stroke)
    im = Image.new("RGBA", (r - l + 40, b - t + 40), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((20 - l + 8, 20 - t + 12), text, font=font, fill=(0, 0, 0, 150),
                                stroke_width=stroke, stroke_fill=(0, 0, 0, 150))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(im).text((20 - l, 20 - t), text, font=font, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return im

def hook_layer(t, dur=3.0):
    """HALAL / KE TIDAK? flying in from opposite sides with overshoot, then a wobble."""
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    a = text_block("HALAL", F("LuckiestGuy.ttf", 190), YELLOW, stroke=15)
    b = text_block("KE TIDAK?", F("LuckiestGuy.ttf", 120), WHITE, stroke=13, stroke_fill=RED)
    def ease_back(x):  # overshoot
        c1, c3 = 1.9, 2.9
        x = max(0, min(1, x)); return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
    for im, y, start, side, ang in [(a, 200, 0.0, -1, -6), (b, 400, 0.25, 1, 4)]:
        p = ease_back((t - start) / 0.45)
        if t < start: continue
        wob = math.sin((t - start) * 9) * 3 if t > start + 0.45 else 0
        scale = 0.6 + 0.4 * min(1, p) if p < 1 else 1 + 0.04 * math.sin((t - start) * 7)
        rim = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS).rotate(ang + wob, expand=True, resample=Image.BICUBIC)
        x = W / 2 - rim.width / 2 + side * (1 - p) * 1100
        out.alpha_composite(rim, (int(x), int(y - rim.height / 2 + 60)))
    return out

def caption_layer(c, t):
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lt = t - c["start"]
    pop = min(1, lt / 0.18); pop = 1 + 0.15 * math.sin(pop * math.pi) if pop < 1 else 1
    cta = c.get("style") == "cta"
    y = 190
    for i, line in enumerate(c["lines"]):
        fill = YELLOW if i == 1 else WHITE
        im = text_block(line, F("LuckiestGuy.ttf", 54 if i == 0 else 63), fill, stroke=7,
                        stroke_fill=RED if cta else BROWN)
        if im.width > W - 80:
            r = (W - 80) / im.width; im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
        im = im.resize((max(1, int(im.width * pop)), max(1, int(im.height * pop))), Image.LANCZOS)
        out.alpha_composite(im, (int(W / 2 - im.width / 2), int(y)))
        y += im.height - 18
    stickers = []
    if "sticker" in c: stickers = [(c["sticker"], c["start"])]
    stickers += [tuple(s) for s in c.get("stickers_timed", [])]
    pos = [(40, 480), (W - 220, 480), (60, 720)] if len(stickers) > 1 else [(W - 210, 175)]
    for (ch, st), (x, yy) in zip(stickers, pos):
        if t < st: continue
        s = min(1, (t - st) / 0.2)
        e = emoji(ch, int(95 * (1 + 0.2 * math.sin(s * math.pi))) + 1).rotate(-10 + 20 * (stickers.index((ch, st)) % 2), expand=True)
        out.alpha_composite(e, (int(x), yy))
    img = c.get("image")
    if img and img["start"] <= t < img["end"]:
        k = load_img(img["file"])
        it = t - img["start"]; p = min(1, it / 0.35)
        p = 1 + 2.7 * (p - 1) ** 3 + 1.7 * (p - 1) ** 2  # overshoot slide-in
        x = int(W - k.width - 30 + (1 - p) * 600)
        k = k.rotate(4 * math.sin(it * 2.5), expand=True, resample=Image.BICUBIC)
        out.alpha_composite(k, (x, 560))
    return out

def layer_at(plan, t):
    if plan["hook"]["start"] <= t < plan["hook"]["end"]:
        return hook_layer(t - plan["hook"]["start"])
    for c in plan["captions"]:
        if c["start"] <= t < c["end"]:
            return caption_layer(c, t)
    return None

def fx_zoom(plan, t):
    """Small stylistic zooms: 'bounce' = bouncing-ball pulse at each peak; 'slow' = gentle push-in."""
    for z in plan.get("zoom_fx", []):
        if z["type"] == "pulse":
            (a, b), (c, d) = z["in"], z["out"]
            if not (a <= t < d): continue
            p = 1 if b <= t < c else ((t - a) / (b - a) if t < b else 1 - (t - c) / (d - c))
            p = p * p * (3 - 2 * p)  # smooth in/out, no overshoot
            return z["center"][0], z["center"][1], 1 + z["amount"] * p
        if not (z["start"] <= t < z["end"]): continue
        cx, cy = z["center"]
        if z["type"] == "bounce":
            s = 0.0
            for tp in z["peaks"]:
                dt = t - tp
                if -0.08 <= dt < 0: s = max(s, (dt + 0.08) / 0.08)
                elif dt >= 0: s = max(s, math.exp(-3.2 * dt) * abs(math.cos(dt * 7.5)))
            # ease out to 1.0 at window end so there is no jump
            s *= min(1, (z["end"] - t) / 0.25)
            return cx, cy, 1 + z["amount"] * s
        if z["type"] == "slow":
            d = z["end"] - z["start"] - z["out"]
            p = min(1, (t - z["start"]) / d); p = p * p * (3 - 2 * p)
            if t > z["start"] + d: p = 1 - (t - z["start"] - d) / z["out"]; p = p * p * (3 - 2 * p)
            return cx, cy, 1 + z["amount"] * p
    return None

def zoom_at(plan, t):
    f = fx_zoom(plan, t)
    if f: return f
    """(cx, cy, scale) for the halal-logo punch-in, or None. Smooth ramp in/out, centre tracks the logo."""
    z = plan.get("halal_zoom")
    if not z or not (z["start"] <= t < z["end"]): return None
    tr = z["track"]
    for (t0, x0, y0), (t1, x1, y1) in zip(tr, tr[1:]):
        if t0 <= t <= t1:
            f = (t - t0) / (t1 - t0); cx, cy = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f; break
    else: cx, cy = tr[-1][1:]
    if not plan.get("flip_horizontal", False): cx = W - cx  # track was measured on the flipped frame
    r = min(1, (t - z["start"]) / z["ramp"], (z["end"] - t) / z["ramp"])
    r = r * r * (3 - 2 * r)
    s = 1 + (z["scale"] - 1) * r
    # blend centre from frame centre toward logo so the punch-in feels natural
    cx = W / 2 + (cx - W / 2) * r; cy = H / 2 + (cy - H / 2) * r
    return cx, cy, s

def apply_zoom(im, z):
    cx, cy, s = z
    w, h = W / s, H / s
    x0 = max(0, min(W - w, cx - w / 2)); y0 = max(0, min(H - h, cy - h / 2))
    return im.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((W, H), Image.LANCZOS)
