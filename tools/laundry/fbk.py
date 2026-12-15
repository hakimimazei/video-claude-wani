import os, math, wave, numpy as np
from PIL import Image, ImageDraw, ImageFilter
W = os.path.dirname(os.path.abspath(__file__)) + "/"
CARD_W = 860; TOP = 1000; STEP = 115; TILT = (-2.5, 2.0, -1.5)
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
def frames(out, starts, end, paths, fps=30):
    """starts: masa (relatif segmen) setiap kad keluar; end: panjang segmen. Kanvas 1080x920 diletak pada y=TOP-60."""
    os.makedirs(out, exist_ok=True); cards = [card(p) for p in paths]; n = int(end * fps)
    for i in range(n):
        t = i / fps; fr = Image.new("RGBA", (1080, 920), (0, 0, 0, 0))
        for k, (c, st) in enumerate(zip(cards, starts)):
            sc, al = ease(t - st)
            if al <= 0: continue
            im = c.rotate(TILT[k % 3], resample=Image.BICUBIC, expand=True)
            im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC)
            if t > end - 0.3: al *= max(0, (end - t) / 0.3)
            if al < 1: im.putalpha(im.split()[3].point(lambda v, a=al: int(v * a)))
            cx = 540; cy = 60 + k * STEP + c.height // 2
            fr.alpha_composite(im, (cx - im.width // 2, cy - im.height // 2))
        fr.save(f"{out}/f{i:03d}.png")
    return n
def ting(path, sr=48000):
    t = np.arange(int(sr * 0.6)) / sr; y = np.zeros_like(t)
    for f0, a in ((2637, 1.0), (3951, 0.45), (5274, 0.2)):
        y += a * np.sin(2 * np.pi * f0 * t) * np.exp(-t * (7 + f0 / 1500)) 
    y *= np.minimum(1, t / 0.002); y = y / np.abs(y).max() * 0.38
    with wave.open(path, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((y * 32767).astype(np.int16).tobytes())
