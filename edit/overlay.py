"""Draw caption/hook/sticker overlays as RGBA images (1080x1920).
Used for review mockups now; the same functions will feed the final render."""
import json, math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = lambda n, s: ImageFont.truetype(os.path.join(ROOT, "assets/fonts", n), s)
EMOJI = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
W, H = 1080, 1920
YELLOW, WHITE, BROWN, RED = (255, 214, 0), (255, 255, 255), (74, 44, 30), (230, 30, 50)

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
    a = text_block("HALAL", F("LuckiestGuy.ttf", 230), YELLOW, stroke=18)
    b = text_block("KE TIDAK?", F("LuckiestGuy.ttf", 150), WHITE, stroke=16, stroke_fill=RED)
    def ease_back(x):  # overshoot
        c1, c3 = 1.9, 2.9
        x = max(0, min(1, x)); return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
    for im, y, start, side, ang in [(a, 230, 0.0, -1, -6), (b, 470, 0.25, 1, 4)]:
        p = ease_back((t - start) / 0.45)
        if t < start: continue
        wob = math.sin((t - start) * 9) * 3 if t > start + 0.45 else 0
        scale = 0.6 + 0.4 * min(1, p) if p < 1 else 1 + 0.04 * math.sin((t - start) * 7)
        rim = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS).rotate(ang + wob, expand=True, resample=Image.BICUBIC)
        x = W / 2 - rim.width / 2 + side * (1 - p) * 1100
        out.alpha_composite(rim, (int(x), int(y - rim.height / 2 + 60)))
    if t > 0.7:  # question-mark emoji pops
        s = min(1, (t - 0.7) / 0.2)
        e = emoji("🤔", int(170 * s) + 1)
        out.alpha_composite(e, (850, 40))
    return out

def caption_layer(c, t):
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lt = t - c["start"]
    pop = min(1, lt / 0.18); pop = 1 + 0.15 * math.sin(pop * math.pi) if pop < 1 else 1
    cta = c.get("style") == "cta"
    y = 190
    for i, line in enumerate(c["lines"]):
        fill = YELLOW if i == 1 else WHITE
        im = text_block(line, F("LuckiestGuy.ttf", 120 if i == 0 else 135), fill, stroke=14,
                        stroke_fill=RED if cta else BROWN)
        if im.width > W - 80:
            r = (W - 80) / im.width; im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
        im = im.resize((max(1, int(im.width * pop)), max(1, int(im.height * pop))), Image.LANCZOS)
        out.alpha_composite(im, (int(W / 2 - im.width / 2), int(y)))
        y += im.height - 25
    stickers = []
    if "sticker" in c: stickers = [(c["sticker"], c["start"])]
    stickers += [tuple(s) for s in c.get("stickers_timed", [])]
    pos = [(40, 480), (W - 220, 480), (60, 720)] if len(stickers) > 1 else [(W - 230, 40)]
    for (ch, st), (x, yy) in zip(stickers, pos):
        if t < st: continue
        s = min(1, (t - st) / 0.2)
        e = emoji(ch, int(170 * (1 + 0.2 * math.sin(s * math.pi))) + 1).rotate(-10 + 20 * (stickers.index((ch, st)) % 2), expand=True)
        out.alpha_composite(e, (int(x), yy))
    if cta:
        arrow = emoji("👇", 200)
        bounce = int(abs(math.sin(lt * 6)) * 30)
        out.alpha_composite(arrow, (90, 1500 + bounce))
    return out

def layer_at(plan, t):
    if plan["hook"]["start"] <= t < plan["hook"]["end"]:
        return hook_layer(t - plan["hook"]["start"])
    for c in plan["captions"]:
        if c["start"] <= t < c["end"]:
            return caption_layer(c, t)
    return None
