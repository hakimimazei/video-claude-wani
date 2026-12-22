# Animasi bed bug merayap atas bantal (gambaran sahaja), latar = frame sebenar klip overlay D.mov.
# Guna: WORK=<folder kerja>/ python3 tools/bedbug_clip.py  -> out/bedbug.mp4
import os, subprocess
import numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter
S = os.environ.get("WORK", "./work/"); O = S + "out/"; W, H, FPS, DUR = 1080, 1920, 30, 3.1
BG = O + "bug_bg.png"
L = np.array([-.45, -.6, .66])                                     # arah cahaya (kiri atas)
smooth = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
# x0,y0 (piksel latar), arah (darjah), saiz, fasa, belok
BUGS = [(330, 700, 25, 62, 0, .5), (560, 905, 200, 54, .3, -.6), (400, 1010, -60, 48, .6, .8), (300, 850, 75, 40, .1, -.5),
        (520, 640, 130, 45, .8, .6), (455, 800, -15, 66, .45, -.35), (610, 760, 250, 36, .2, .4), (230, 960, -20, 44, .7, .3), (480, 1130, 285, 42, .5, -.4)]

def body(px, th):
    """Badan bed bug dari atas, kepala ke +x, dipusing th. Balik RGBA float + topeng."""
    n = int(px * 1.7); g = (np.arange(n) - n / 2 + .5) / px; X, Y = np.meshgrid(g, g)
    c, s = np.cos(th), np.sin(th); x, y = X * c + Y * s, -X * s + Y * c
    col = np.zeros((n, n, 3)); a = np.zeros((n, n)); aa = 1.5 / px
    def part(cx, cy, rx, ry, base, hgt, tex=None, p=2.0):
        nonlocal col, a
        u, v = (x - cx) / rx, (y - cy) / ry; r = (np.abs(u) ** p + np.abs(v) ** p) ** (1 / p)
        m = np.clip((1 - r) * min(rx, ry) / aa + .5, 0, 1); z = np.sqrt(np.clip(1 - r * r, .02, 1))
        nx, ny = u * hgt, v * hgt; N = np.stack([nx * c - ny * s, nx * s + ny * c, z], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
        dif = np.clip(N @ L, 0, 1); h = L + [0, 0, 1]; h = h / np.linalg.norm(h); sp = np.clip(N @ h, 0, 1) ** 38
        k = np.array(base)[None, None] * (.38 + .85 * dif)[..., None]
        if tex is not None: k = k * tex(u, v)[..., None]
        k = k + sp[..., None] * np.array([.42, .34, .28]); col = col * (1 - m[..., None]) + k * m[..., None]; a = np.maximum(a, m)
    def seg(u, v):
        w = (u + .06 * v * v) * 4.2; f = w - np.floor(w)
        lines = 1 - .5 * np.exp(-((f - .5) / .10) ** 2); band = .88 + .2 * f
        gut = 1 - .42 * np.exp(-((u + .1) / .5) ** 2 - (v / .38) ** 2)
        hair = 1 + .10 * np.sin(u * 95 + 8 * np.sin(v * 31)) * np.sin(v * 80)
        return lines * band * gut * hair
    part(-.17, 0, .36, .27, (.56, .20, .10), .8, seg, 2.15)          # abdomen
    part(.13, .075, .085, .115, (.50, .19, .10), .9); part(.13, -.075, .085, .115, (.50, .19, .10), .9)   # sisa sayap
    part(.235, 0, .085, .185, (.52, .20, .10), .8, lambda u, v: .9 + .12 * np.sin(v * 60) * np.sin(u * 40), 2.4)  # pronotum
    part(.355, 0, .075, .075, (.46, .17, .09), .9)                  # kepala
    for q in (1, -1): part(.35, q * .078, .022, .022, (.06, .03, .03), 1)
    return np.dstack([np.clip(col, 0, 1), a])

def legs(px, th, ph):
    k = 3; n = int(px * 1.7) * k; im = Image.new("RGBA", (n, n), (70, 28, 16, 0)); d = ImageDraw.Draw(im); c, s = np.cos(th), np.sin(th)
    P = lambda x, y: (n / 2 + (x * c - y * s) * px * k, n / 2 + (x * s + y * c) * px * k)
    def line(a, b, w0, w1, col):
        for i in range(12):
            t = i / 11; q = P(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); t = min(1, t + .1); e = P(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            w = (w0 + (w1 - w0) * t) * px * k; d.line([q, e], fill=col, width=max(1, int(w))); d.ellipse((q[0] - w / 2, q[1] - w / 2, q[0] + w / 2, q[1] + w / 2), fill=col)
    for i, (hx, fx, fy) in enumerate(((.22, .42, .40), (.12, .10, .50), (.04, -.30, .48))):
        for q in (1, -1):
            f = (ph + (.5 if (i + (q > 0)) % 2 else 0)) % 1                     # gaya jalan tripod
            sw = .09 * (1 - 2 * f / .6) if f < .6 else .09 * (2 * (f - .6) / .4 - 1); lift = 0 if f < .6 else np.sin((f - .6) / .4 * np.pi)
            hip, foot = (hx, q * .12), (fx + sw, q * (fy - .05 * lift)); kn = ((hip[0] + foot[0]) / 2 + (.07, .05, .0)[i], q * (abs(hip[1] + foot[1]) / 2 + .055))
            line(hip, kn, .05, .036, (112, 48, 26, 255)); line(kn, foot, .032, .014, (92, 38, 22, 255))
    for q in (1, -1):
        w = .04 * np.sin(ph * 2 * np.pi + q); e = (.47, q * (.10 + w)); line((.40, q * .04), e, .02, .015, (100, 42, 24, 255)); line(e, (.60, q * (.15 + 2 * w)), .013, .008, (100, 42, 24, 255))
    return im.resize((n // k, n // k), Image.LANCZOS)

def frame(i):
    t = i / FPS; u = t / DUR; e = smooth(u / .62) * .94 + .06 * u       # zoom laju, lepas tu perlahan
    x0, y0, x1, y1 = [p + (q - p) * e for p, q in zip((0, 0, 720, 1280), (255, 520, 595, 1124.4))]
    k = W / (x1 - x0); fr = Image.open(BG).convert("RGB").resize((W, H), Image.LANCZOS, box=(x0, y0, x1, y1)).filter(ImageFilter.UnsharpMask(4, 70, 2)).convert("RGBA")
    grow = .18 + .82 * smooth(u / .55)                                         # kecil sangat -> nampak bila zoom
    for bx, by, ang, sz, ph, turn in BUGS:
        th = np.radians(ang); v = sz * .75; x, y = bx, by
        for j in range(i):
            T = np.radians(ang) + turn * (j / FPS) + .22 * np.sin(j / FPS * 4 + ph * 9); x += np.cos(T) * v / FPS; y += np.sin(T) * v / FPS; th = T
        px = float(sz * k * grow); X, Y = float((x - x0) * k), float((y - y0) * k)
        if px < 6 or not (-px < X < W + px and -px < Y < H + px): continue
        lg = legs(px, th, ph + t * 3.6); b = Image.fromarray((body(px, th) * 255).astype(np.uint8), "RGBA"); lg.alpha_composite(b.resize(lg.size))
        pad = int(px * .3); al = Image.new("L", (lg.width + 2 * pad,) * 2, 0); al.paste(lg.getchannel("A"), (pad, pad))
        for off, blr, op in ((.07, .05, .42), (.025, .016, .40)):
            sh = Image.new("RGBA", al.size, (45, 28, 18, 0)); sh.putalpha(al.filter(ImageFilter.GaussianBlur(px * blr)).point(lambda p: int(p * op)))
            fr.paste(sh, (int(X - al.width / 2 + px * off * .7), int(Y - al.height / 2 + px * off)), sh)
        lg = lg.filter(ImageFilter.GaussianBlur(max(.5, px * .0035))); fr.paste(lg, (int(X - lg.width / 2), int(Y - lg.height / 2)), lg)
    a = np.asarray(fr.convert("RGB")).astype(np.float32); a += np.random.default_rng(i).normal(0, 2.2, a.shape[:2])[..., None]
    yy, xx = np.mgrid[0:H, 0:W]; a *= (1 - .28 * e * (((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2) * 2)[..., None]
    return np.clip(a, 0, 255).astype(np.uint8).tobytes()

if __name__ == "__main__":
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "11.0", "-i", S + "raw/D.mov", "-frames:v", "1", BG], check=True)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", O + "bedbug.mp4"], stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for b in pool.imap(frame, range(int(DUR * FPS))): p.stdin.write(b)
    p.stdin.close(); p.wait()
