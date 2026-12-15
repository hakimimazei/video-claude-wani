import json, os, subprocess, sys, math, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W = os.path.dirname(os.path.abspath(__file__)) + "/"
EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
def font(sz, w=700): return ImageFont.truetype(W + f"fonts/p{w}.woff", sz)
D = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
NAVY = (12, 38, 74)

def emoji(ch, size):
    im = Image.new("RGBA", (140, 140), (0, 0, 0, 0)); ImageDraw.Draw(im).text((0, 0), ch, font=EMO, embedded_color=True)
    im = im.crop(im.getbbox()); return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)

def text(txt, sz=62, em=None, w=700, col=(255, 255, 255)):
    """Tulisan putih tanpa kotak: outline nipis gelap + bayang lembut."""
    f = font(sz, w); bb = D.textbbox((0, 0), txt, font=f); tw = bb[2] - bb[0]; es = int(sz * 0.95)
    pad = 30; Wd = tw + 2 * pad + (es + 16 if em else 0); H = int(sz * 1.6)
    im = Image.new("RGBA", (Wd, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (Wd, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((pad + 2, H / 2 + 6), txt, font=f, fill=(0, 0, 0, 190), anchor="lm", stroke_width=4, stroke_fill=(0, 0, 0, 190))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
    ImageDraw.Draw(im).text((pad, H / 2), txt, font=f, fill=col, anchor="lm", stroke_width=max(2, sz // 22), stroke_fill=NAVY)
    if em: e = emoji(em, es); im.alpha_composite(e, (pad + tw + 16, (H - e.height) // 2))
    return im

# ---------- intro typing ----------
L1, L2 = "Laundry Pods", "Laugend"
def intro_frame(n1, n2, cursor):
    """n1/n2 = bilangan huruf yang dah ditaip."""
    im = Image.new("RGBA", (1080, 600), (0, 0, 0, 0))
    for txt, n, sz, y, wt, col in ((L1, n1, 112, 310, 800, (255, 255, 255)), (L2, n2, 92, 440, 700, (255, 236, 120))):
        f = font(sz, wt); full = D.textlength(txt, font=f); x0 = (1080 - full) / 2
        s = txt[:n]
        if not s and not (cursor and n == 0 and (txt is L2) == (n1 == len(L1))): continue
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((x0 + 3, y + 8), s, font=f, fill=(0, 0, 0, 200), anchor="ls", stroke_width=5, stroke_fill=(0, 0, 0, 200))
        lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
        ImageDraw.Draw(lay).text((x0, y), s, font=f, fill=col, anchor="ls", stroke_width=sz // 20, stroke_fill=NAVY)
        typing_this = (txt is L1 and n1 < len(L1)) or (txt is L2 and n1 == len(L1) and n2 < len(L2)) or (txt is L2 and n2 == len(L2))
        if cursor and typing_this:
            cx = x0 + D.textlength(s, font=f) + 8
            ImageDraw.Draw(lay).rectangle((cx, y - sz * 0.78, cx + 8, y + 6), fill=(255, 255, 255), outline=NAVY, width=2)
        im.alpha_composite(lay)
    return im

def intro_frames(out, fps=30, t0=0.15, cps=14, hold=1.3):
    """Tulis PNG sequence; pulang (durasi, masa ding)."""
    os.makedirs(out, exist_ok=True)
    tot = len(L1) + len(L2); t_end_type = t0 + tot / cps; dur = t_end_type + hold; nf = int(dur * fps)
    for i in range(nf):
        t = i / fps; k = max(0, min(tot, int((t - t0) * cps) + (1 if t >= t0 else 0)))
        n1 = min(k, len(L1)); n2 = max(0, k - len(L1))
        cur = (k < tot) or (int(t * 2.5) % 2 == 0 and t < t_end_type + 0.6)
        fr = intro_frame(n1, n2, cur)
        # fade out 0.3s terakhir
        if t > dur - 0.3:
            a = fr.split()[3].point(lambda v, m=(dur - t) / 0.3: int(v * m)); fr.putalpha(a)
        fr.save(f"{out}/f{i:03d}.png")
    return dur, t_end_type

def ding(path, sr=48000):
    """Bunyi 'tringgg~': dua not loceng pantas + gema."""
    t = np.arange(int(sr * 1.6)) / sr; y = np.zeros_like(t)
    for st, f0, amp in ((0.0, 1318.5, 0.5), (0.07, 1975.5, 0.7)):
        tt = np.clip(t - st, 0, None); on = (t >= st)
        env = np.exp(-tt * 3.2) * np.minimum(1, tt / 0.004)
        for h, a in ((1, 1), (2.76, 0.35), (5.4, 0.12)):
            y += on * amp * a * env * np.sin(2 * np.pi * f0 * h * tt) * np.exp(-tt * (h - 1) * 2)
    y *= 1 + 0.15 * np.sin(2 * np.pi * 7 * t)  # sedikit shimmer
    y = y / np.abs(y).max() * 0.45
    with wave.open(path, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((y * 32767).astype(np.int16).tobytes())
