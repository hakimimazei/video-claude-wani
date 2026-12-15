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
from logo import logo as _logo
L1, L2 = "Laundry Pods", "Laugend"
TOP_SZ, LOGO_SZ = 84, 115  # Laundry Pods ~700px lebar; Laugend lebih kecil
_LG = {}
def logo_prefix(n):
    if n not in _LG:
        full = _LG.get("full")
        if full is None:
            im = _logo(W + "fonts/logo.woff", LOGO_SZ, crop=False); _LG["bbox"] = im.getbbox(); _LG["full"] = im
        t = L2[:n]; parts = [(t[:3], ((120,190,50),(40,120,30)))] + ([(t[3:], ((40,170,180),(15,105,125)))] if len(t) > 3 else [])
        im = _logo(W + "fonts/logo.woff", LOGO_SZ, parts=parts, crop=False, canvas=_LG["full"].size) if n else None
        _LG[n] = im.crop(_LG["bbox"]) if im else None
    return _LG[n]
def intro_frame(n1, n2, cursor):
    im = Image.new("RGBA", (1080, 640), (0, 0, 0, 0))
    f = font(TOP_SZ, 800); s = L1[:n1]; full = D.textlength(L1, font=f); x0 = (1080 - full) / 2; y = 350
    if s:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((x0 + 3, y + 8), s, font=f, fill=(0, 0, 0, 190), anchor="ls", stroke_width=5, stroke_fill=(0, 0, 0, 190))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
        ImageDraw.Draw(im).text((x0, y), s, font=f, fill=(255, 255, 255), anchor="ls", stroke_width=5, stroke_fill=NAVY)
    if cursor and n1 < len(L1):
        cx = x0 + D.textlength(s, font=f) + 8
        ImageDraw.Draw(im).rectangle((cx, y - int(TOP_SZ*0.78), cx + 8, y + 6), fill=(255, 255, 255), outline=NAVY, width=2)
    if n1 == len(L1):
        lg = logo_prefix(len(L2)); fw = lg.width; lx = (1080 - fw) // 2; ly = 357
        p = logo_prefix(n2)
        if p is not None: im.alpha_composite(p.crop((0, 0, p.width, p.height)), (lx, ly))
    return im
def _cur_x(n):
    p = logo_prefix(n); a = np.array(p.split()[3]); cols = np.where(a[int(a.shape[0]*0.45)] > 0)[0]
    return int(cols.max()) + 6 if len(cols) else 40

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

def text2(txt, sz=48, em=None, w=700, align="C"):
    """Teks berbilang baris ("\\n"), emoji pada baris akhir; align L/R/C."""
    lines = txt.split("\n")
    ims = [text(l, sz, em if i == len(lines) - 1 else None, w) for i, l in enumerate(lines)]
    if len(ims) == 1: return ims[0]
    step = int(sz * 1.18); H = ims[0].height + step * (len(ims) - 1); Wd = max(i.width for i in ims)
    out = Image.new("RGBA", (Wd, H), (0, 0, 0, 0))
    for k, im in enumerate(ims):
        x = 0 if align == "L" else (Wd - im.width if align == "R" else (Wd - im.width) // 2)
        out.alpha_composite(im, (x, k * step))
    return out
def place(im, side):
    """x kiri imej ikut sisi (pad dalaman text() = 30px)."""
    return 14 if side == "L" else (1080 - 14 - im.width if side == "R" else (1080 - im.width) // 2)
