import os, math, wave, numpy as np
from PIL import Image, ImageDraw, ImageFilter
W = os.path.dirname(os.path.abspath(__file__)) + "/"
CARD_W = 880; TOP = 60
def card(path):
    im = Image.open(path).convert("RGB"); inner = CARD_W - 44
    im = im.resize((inner, int(im.height * inner / im.width)), Image.LANCZOS)
    w, h = CARD_W, im.height + 44; pad = 30
    out = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 10, pad + w, pad + h + 10), 30, fill=(0, 0, 0, 110))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    m = Image.new("L", out.size, 0); ImageDraw.Draw(m).rounded_rectangle((pad, pad, pad + w, pad + h), 30, fill=255)
    base = Image.new("RGBA", out.size, (255, 255, 255, 255)); base.paste(im, (pad + 22, pad + 22))
    out.paste(base, (0, 0), m)
    return out
def ease(t):  # pop: 0.6 -> 1.06 -> 1.0
    if t <= 0: return 0, 0
    if t < 0.18: k = t / 0.18; return 0.6 + 0.46 * k, k
    if t < 0.30: k = (t - 0.18) / 0.12; return 1.06 - 0.06 * k, 1
    return 1.0, 1
GAP = 22
def layout(cards):
    tot = sum(c.height for c in cards) - 60 * (len(cards) - 1) + GAP * (len(cards) - 1)
    y0 = 960 - tot // 2 - 30; ys = []; y = y0
    for c in cards: ys.append(y); y += c.height - 60 + GAP
    return ys
def frames(out, starts, end, paths, fps=30):
    """Kad disusun atas-bawah, tak bertindih, kanvas penuh 1080x1920."""
    os.makedirs(out, exist_ok=True); cards = [card(p) for p in paths]; ys = layout(cards); n = int(end * fps)
    for i in range(n):
        t = i / fps; fr = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
        for k, (c, st) in enumerate(zip(cards, starts)):
            sc, al = ease(t - st)
            if al <= 0: continue
            im = c.resize((max(1, int(c.width * sc)), max(1, int(c.height * sc))), Image.BICUBIC)
            if t > end - 0.3: al *= max(0, (end - t) / 0.3)
            if al < 1: im.putalpha(im.split()[3].point(lambda v, a=al: int(v * a)))
            cy = ys[k] + c.height // 2
            fr.alpha_composite(im, (540 - im.width // 2, cy - im.height // 2))
        fr.save(f"{out}/f{i:03d}.png")
    return n
def ting(path, sr=48000):
    t = np.arange(int(sr * 0.6)) / sr; y = np.zeros_like(t)
    for f0, a in ((2637, 1.0), (3951, 0.45), (5274, 0.2)):
        y += a * np.sin(2 * np.pi * f0 * t) * np.exp(-t * (7 + f0 / 1500)) 
    y *= np.minimum(1, t / 0.002); y = y / np.abs(y).max() * 0.38
    with wave.open(path, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((y * 32767).astype(np.int16).tobytes())
