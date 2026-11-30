# Render Eufy combo live video (videocarawani style). Usage: python3 render.py SRC.mov OUT_video_only.mp4 [dumpdir]
import sys, os, subprocess, numpy as np, cv2
SK = '/home/user/video-claude-wani/.claude/skills/videocarawani/scripts'
HERE = os.path.dirname(os.path.abspath(__file__))
SRC, OUTV, DUMP = sys.argv[1], sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else None)
sys.argv = [sys.argv[0], '/nonexistent']
mk = open(f'{HERE}/mk.py').read(); exec(mk[:mk.index('def save')])  # grade, fonts, hook/label/live_badge/cal2, crop helpers
FPS = 30; GP = grade.FINAL
# ---- timeline (src_start, n_out_frames, speed)
SEGS = [(14.15, 744, 1.0), (39.10, 67, 1.0), (41.44, 276, 1.0)]
plan = []
for s0, n, sp in SEGS:
    for k in range(n): plan.append(s0 + k * sp / FPS)
NF = len(plan)
def o(t):
    acc = 0
    for s0, n, sp in SEGS:
        if s0 - 1e-6 <= t <= s0 + n * sp / FPS + 1e-6: return acc + (t - s0) / sp
        acc += n / FPS
    raise ValueError(t)
# ---- camera: everything as rect (x0,y0,w) in 4K portrait space
def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def lin(t, a, b, za, zb): return za + (zb - za) * min(max((t - a) / (b - a), 0), 1)
def punch(t, t0, base, peak, settle, t_end):
    if t < t0: return base
    if t < t0 + 0.22: return base + (peak - base) * ease((t - t0) / 0.22)
    return peak + (settle - peak) * min((t - t0 - 0.22) / max(t_end - t0 - 0.22, 1e-3), 1)
FA = (1080, 1500)
def zr(z, a=FA):
    w = W4 / z; return (a[0] * (1 - 1 / z), a[1] * (1 - 1 / z), w)
def cr(cx, cy, w):
    h = w * 16 / 9; return (min(max(cx - w / 2, 0), W4 - w), min(max(cy - h / 2, 0), H4 - h), w)
def mix(r1, r2, a): a = ease(a); return tuple(p + (q - p) * a for p, q in zip(r1, r2))
def bw(w=1400): return cr(1400, 2900, w)
def s1(w=1100): return cr(720, 2400, w)
def cam(t):
    if t < 17.70: return zr(1.18 + (1.0 - 1.18) * ease((t - 14.15) / 1.4) if t < 15.55 else lin(t, 15.55, 17.70, 1.0, 1.05))
    if t < 19.30:
        r = bw(lin(t, 17.70, 19.30, 1400, 1340)); return mix(zr(1.05), r, (t - 17.70) / 0.22)
    if t < 20.13:
        r = s1(lin(t, 19.30, 20.13, 1100, 1060)); return mix(bw(1340), r, (t - 19.30) / 0.22)
    if t < 20.35: return mix(s1(1060), zr(1.0), (t - 20.13) / 0.22)
    if t < 24.30: return zr(lin(t, 20.35, 24.30, 1.0, 1.06))
    if t < 29.90:
        z = lin(t, 24.30, 29.90, 1.02, 1.06)
        for p in (25.74, 26.60, 29.02):
            if p <= t < p + 0.6: z += 0.04 * (ease((t - p) / 0.22) if t < p + 0.22 else 1 - (t - p - 0.22) / 0.38)
        return zr(z)
    if t < 34.52: return zr(lin(t, 29.90, 34.52, 1.03, 1.08))
    if t < 39.00: return zr(punch(t, 35.52, lin(t, 34.52, 35.52, 1.02, 1.04), 1.14, 1.09, 38.95))
    if t < 41.40: return zr(lin(t, 39.10, 41.32, 1.0, 1.06))
    if t < 42.75: return bw(lin(t, 41.44, 42.75, 1450, 1360))
    if t < 43.50: return mix(bw(1360), s1(lin(t, 42.75, 43.5, 1100, 1060)), (t - 42.75) / 0.22)
    return zr(lin(t, 43.50, 50.65, 1.0, 1.07))
def frame_from(img4, t):
    x0, y0, w = cam(t); h = w * 16 / 9
    x0 = min(max(x0, 0), W4 - w); y0 = min(max(y0, 0), H4 - h)
    M = np.float32([[OW / w, 0, -x0 * OW / w], [0, OH / h, -y0 * OH / h]])
    return cv2.warpAffine(img4, M, (OW, OH), flags=cv2.INTER_AREA if w > OW * 1.2 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
CUTS = [o(41.44)]
def white(ot):
    a = 0
    for c in CUTS: a = max(a, 1 - abs(ot - c) / 0.3)
    return max(a, 0)
# ---- overlays
def layer(): return Image.new('RGBA', (OW, OH), (0, 0, 0, 0))
EL = []
def add(img, a, b, kind='pop'): EL.append((np.array(img), a, b, kind))
def pill_layers(words, rows):
    f = F(50); d0 = ImageDraw.Draw(layer()); out = {}
    for r, idxs in enumerate(rows):
        E = {i: emoji(words[i][1], 48) for i in idxs}
        ws = [d0.textlength(words[i][0], font=f) + E[i].width + 78 for i in idxs]
        x = 540 - (sum(ws) + 24 * (len(ws) - 1)) / 2; y = HY + r * 112
        for i, w in zip(idxs, ws):
            l = layer(); d = ImageDraw.Draw(l)
            sh = layer(); ImageDraw.Draw(sh).rounded_rectangle((x + 3, y + 8, x + w + 3, y + 94), 44, fill=(0, 0, 0, 80)); l.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
            d.rounded_rectangle((x, y, x + w, y + 88), 44, fill=PINK + (255,))
            l.alpha_composite(E[i], (int(x + 28), y + 20)); d.text((x + 28 + E[i].width + 16, y + 15), words[i][0], font=f, fill='white')
            out[i] = l; x += w + 24
    return out
l = layer(); hook(l); add(l, 0.03, o(17.66))
l = layer(); label(l, 'Bottle Washer', '🍼', 1430); add(l, o(17.76), o(19.30))
l = layer(); label(l, 'Eufy S1 Pro', '🤍', 1430); add(l, o(19.36), o(20.16))
l = layer(); live_badge(l); add(l, o(20.50), o(24.26))
W1 = [('FREE GIFT', '🎁'), ('VOUCHER', '🎫'), ('FLASH SALE', '⚡')]
P1 = pill_layers(W1, [[0, 1], [2]])
for i, ts in enumerate([25.74, 26.60, 29.02]): add(P1[i], o(ts), o(29.88))
l = layer(); headline(l, 'Flash sale 15 minit je', HY, '⏰', 60); add(l, o(29.95), o(34.50))
W2 = [('HARGA MURAH', '💸'), ('FREE GIFT', '🎁'), ('GIVEAWAY', '🎉')]
P2 = pill_layers(W2, [[0], [1, 2]])
for i, ts in enumerate([35.52, 36.52, 37.84]): add(P2[i], o(ts), o(38.93))
l = layer(); disc(l, DISC); add(l, o(25.70), o(38.93), 'fade')
l = layer(); headline(l, 'Dah lama survey?', HY, '👀', 64); add(l, o(39.12), o(41.30))
l = layer(); label(l, 'Bottle Washer', '🍼', 1430); add(l, o(41.55), o(42.75))
l = layer(); label(l, 'Eufy S1 Pro', '🤍', 1430); add(l, o(42.80), o(43.48))
T_CAL = o(44.22)
l = layer(); cal2(l, 300); add(l, T_CAL, NF / FPS + 1)
BB = []
for im, a, b, k in EL:
    ys, xs = np.where(im[..., 3] > 0); BB.append((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
def back(x): c1 = 1.70158; c3 = c1 + 1; return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def composite(fr, ot):
    base = fr.astype(np.float32)
    for (im, a, b, k), (x0, y0, x1, y1) in zip(EL, BB):
        if not (a <= ot < b): continue
        p = ot - a; al = min(p / 0.12, 1) * min((b - ot) / 0.15, 1)
        crop_ = im[y0:y1, x0:x1]; X0, Y0 = x0, y0
        if k == 'pop' and p < 0.3:
            s = 0.7 + 0.3 * back(min(p / 0.3, 1)); w = max(int((x1 - x0) * s), 1); h = max(int((y1 - y0) * s), 1)
            crop_ = cv2.resize(crop_, (w, h), interpolation=cv2.INTER_LINEAR); X0 = int((x0 + x1) / 2 - w / 2); Y0 = int((y0 + y1) / 2 - h / 2)
        h, w = crop_.shape[:2]; X0c, Y0c = max(X0, 0), max(Y0, 0); X1c, Y1c = min(X0 + w, OW), min(Y0 + h, OH)
        c = crop_[Y0c - Y0:Y1c - Y0, X0c - X0:X1c - X0].astype(np.float32)
        A = (c[..., 3:4] / 255) * al; rgb = c[..., 2::-1]
        base[Y0c:Y1c, X0c:X1c] = base[Y0c:Y1c, X0c:X1c] * (1 - A) + rgb * A
    wa = white(ot)
    if wa > 0: base = base * (1 - wa) + 255 * wa
    return np.clip(base + 0.5, 0, 255).astype(np.uint8)
# ---- run
need = {}
for i, t in enumerate(plan): need.setdefault(int(round(t * FPS)), []).append(i)
first, last = min(need), max(need)
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{first / FPS:.4f}', '-i', SRC, '-frames:v', str(last - first + 1), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, bufsize=W4 * H4 * 3)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{OW}x{OH}', '-r', '30', '-i', '-',
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-maxrate', '6M', '-bufsize', '12M', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
    '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', OUTV], stdin=subprocess.PIPE)
import multiprocessing as mp
def work(job):
    fr, use, ot = job
    g, _ = grade.process(fr, GP, fc=use) if use else grade.process(fr, GP, do_beauty=False)
    return composite(g, ot)
pool = mp.get_context('fork').Pool(3)
miss = 0; ema = None; done = 0; batch = []
def flush():
    global done, batch
    for b, out in zip(batch, pool.map(work, [b[1:] for b in batch])):
        enc.stdin.write(out.tobytes()); done += 1
        if DUMP and b[0] % 15 == 0: cv2.imwrite(f'{DUMP}/f_{b[0]:04d}.jpg', cv2.resize(out, (360, 640)))
    batch = []
for idx in range(first, last + 1):
    buf = dec.stdout.read(W4 * H4 * 3)
    if len(buf) < W4 * H4 * 3: print('short read at', idx); break
    if idx not in need: continue
    img4 = np.frombuffer(buf, np.uint8).reshape(H4, W4, 3)
    for i in need[idx]:
        ot = i / FPS; fr = frame_from(img4, plan[i])
        f = grade.faces(fr)
        if f:
            r = np.array(max(f, key=lambda r: r[2]), np.float32); ema = r if ema is None or abs(r[2] - ema[2]) > ema[2] * 0.4 else ema * 0.6 + r * 0.4; miss = 0
        else: miss += 1
        use = [tuple(int(v) for v in ema)] if (ema is not None and miss < 12) else []
        batch.append((i, fr, use, ot))
        if len(batch) >= 12: flush()
    if idx % 150 == 0: print('src', idx, 'out', done, flush=True)
flush(); pool.close()
dec.stdout.close(); dec.wait(); enc.stdin.close(); enc.wait()
print('frames', done, 'of', NF, 'bell_at', T_CAL, flush=True)
open(OUTV + '.bell', 'w').write(str(T_CAL))
