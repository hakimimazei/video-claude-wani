# V5 Pam Corong Dr Isla: produk sahaja, tanpa suara. Hook laju, zoom, whip/flash, caption pop + bunyi.
# Guna: WORK=<folder> python3 tools/edit_drisla_v5.py mock|render . Potongan ikut beat 120 BPM (0.5s).
import sys
import edit_drisla as E
from edit_drisla import *
# shot: (mula, tamat, klip, mula_klip, zoom_mula, zoom_akhir, fokus_x, fokus_y, transisi)
SH = [
 (0.0, .5, "b2", 54.2, 1.15, 1.3, .75, .45, ""), (.5, 1, "b2", 24.6, 1.05, 1.2, .4, .4, "whip"), (1, 1.5, "b1", 36.8, 1.05, 1.2, .5, .5, "whip"),
 (1.5, 2, "b2", 10.0, 1.0, 1.12, .5, .45, "whip"), (2, 2.5, "b2", 119.6, 1.1, 1.25, .6, .4, "whip"), (2.5, 3.25, "b2", 160.6, 1.0, 1.1, .5, .5, "whip"),
 (3.25, 6.5, "b2", 21.7, 1.0, 1.3, .3, .38, "flash"),
 (6.5, 8, "b2", 8.7, 1.2, 1.0, .5, .42, "whip"),
 (8, 10, "b2", 43.2, 1.0, 1.2, .7, .4, "whip"),
 (10, 12.5, "b2", 47.8, 1.0, 1.25, .8, .42, "whip"),
 (12.5, 16, "b2", 53.2, 1.05, 1.3, .85, .42, "flash"),
 (16, 18.5, "b1", 10.6, 1.0, 1.22, .5, .45, "whip"),
 (18.5, 22.5, "b1", 33.4, 1.05, 1.25, .5, .5, "flash"),
 (22.5, 25, "b1", .2, 1.2, 1.0, .5, .5, "whip"),
 (25, 27, "b2", 107.5, 1.0, 1.18, .5, .5, "whip"),
 (27, 28.5, "b2", 112.4, 1.15, 1.0, .5, .5, "whip"),
 (28.5, 31, "b2", 118.6, 1.0, 1.25, .62, .45, "flash"),
 (31, 33, "b2", 125.6, 1.0, 1.15, .65, .5, "whip"),
 (33, 34.5, "b2", 134.7, 1.05, 1.2, .5, .5, "whip"),
 (34.5, 36, "b2", 143.8, 1.15, 1.0, .5, .5, "whip"),
 (36, 40.5, "b2", 157.4, 1.0, 1.05, .5, .5, "flash"),
]
# caption: (teks, y, mula, tamat, emoji, saiz, kuning, jenis)
CP = [
 ("Motor dual tone", 250, 3.5, 6.4, "✨", 60, 1), ("Warna pink cantik", 334, 4.5, 6.4, "💗", 48, 0),
 ("Ada dust cover", 270, 6.7, 7.9, "✅", 58, 0),
 ("Corong lembut", 260, 8.2, 9.9, "💗", 58, 0),
 ("Kedalaman corong", 250, 10.2, 12.4, "👌", 54, 0), ("2 ruas jari", 330, 11.0, 12.4, None, 60, 1),
 ("Super elastik", 240, 12.8, 15.9, "✨", 58, 0), ("APPROVED", 330, 14.0, 15.9, "✅", 84, 1, "cop"),
 ("4 mode", 250, 16.2, 18.4, "✅", 60, 0), ("12 level", 332, 17.0, 18.4, "✅", 60, 0),
 ("Siap ada vibration", 240, 18.7, 22.4, "⚡", 60, 1), ("Level 1", 326, 19.0, 19.86, "💗", 54, 0), ("Level 2", 326, 19.86, 20.66, "💗", 54, 0), ("Level 3", 326, 20.66, 22.4, "💗", 54, 0),
 ("Ada timer", 270, 22.8, 24.9, "⏱️", 60, 0),
 ("Dapat botol sekali", 270, 25.3, 26.9, "🍼", 56, 0),
 ("Dapat penutup botol", 270, 27.2, 28.4, "✅", 56, 0),
 ("Teat pun lembut", 270, 28.8, 30.9, "💗", 58, 0),
 ("Boleh jadi botol susu baby", 270, 31.3, 32.9, "👶", 54, 0),
 ("Dapat cable", 270, 33.2, 34.4, "🔌", 58, 0),
 ("Dapat manual", 215, 34.7, 35.9, "📖", 58, 0),
 ("Semua dapat sekali", 250, 36.3, 40.5, "😍", 58, 0), ("Tengok beg kuning", 334, 37.5, 40.5, "👇", 64, 1, "lompat"),
]
END = 40.5; T1, T2 = A; TT = 2.0; NF = round(END * FPS)
IM = [cap(c[0], c[5], c[4], YEL if c[6] else WHITE, "C") for c in CP]

def crop(fr, z, fx, fy, dx=0, dy=0):
    if z <= 1.001 and not dx and not dy: return fr
    w, h = W / z, H / z; x = min(max(fx * W - w / 2 + dx, 0), W - w); y = min(max(fy * H - h / 2 + dy, 0), H - h)
    return fr.resize((W, H), Image.BICUBIC, box=(x, y, x + w, y + h))

def compose(fr, n):
    t = n / FPS; i = next(k for k, s in enumerate(SH) if s[0] <= t + 1e-6 < s[1]); a, b, src, ss, z0, z1, fx, fy, tr = SH[i]
    p = (t - a) / (b - a); z = z0 + (z1 - z0) * (1 - (1 - p) ** 2); m = n - round(a * FPS); dx = dy = 0
    if tr == "whip" and m < 5: z += .35 * (1 - m / 5) ** 2
    if 19.0 <= t < 22.3:  # gegar halus = vibration, makin kuat ikut level
        g = 3 + 3 * (t > 19.86) + 3 * (t > 20.66); dx, dy = g * math.sin(n * 2.6), g * math.cos(n * 3.7); z = max(z, 1.04)
    fr = crop(fr, z, fx, fy, dx, dy)
    if tr == "whip" and m < 3: fr = fr.filter(ImageFilter.BoxBlur(9 - 3 * m))
    if tr == "flash" and m < 6: fr = Image.blend(fr, Image.new("RGB", (W, H), "white"), .75 * (1 - m / 6))
    fr = fr.convert("RGBA")
    if .1 <= t < 3.2:
        N = len(T1 + T2); k = min(N, int((t - .1) / (TT - .1) * N) + 1)
        for full, s, sz, y, col in ((T1, T1[:k], 86, 240, WHITE), (T2, T2[:max(0, k - len(T1))], 60, 342, YEL)):
            if s: fr.alpha_composite(cap(s, sz, col=col), ((W - cap(full, sz).width) // 2, y))
    for c, im in zip(CP, IM):
        if not c[2] <= t < c[3]: continue
        u = t - c[2]; kind = c[7] if len(c) > 7 else ""
        if kind == "cop": sc = 1 + 1.3 * max(0, 1 - u / .16) ** 2
        else: q = min(1, u / .3); sc = 1 + 2.7 * (q - 1) ** 3 + 1.7 * (q - 1) ** 2  # keluar melantun
        y = c[1] - (abs(math.sin((u - .5) * math.pi * 2)) * 14 if kind == "lompat" and u > .5 else 0)
        r = im.resize((max(2, int(im.width * sc)), max(2, int(im.height * sc))), Image.BICUBIC) if abs(sc - 1) > .003 else im
        if kind == "cop": r = r.rotate(4, Image.BICUBIC, expand=True)
        al = min(1, u / .1 + .3) * min(1, (c[3] - t) / .12 + .1 if c[3] < END else 1)
        if al < 1: r = r.copy(); r.putalpha(r.getchannel("A").point(lambda v: int(v * al)))
        x, yy = (W - r.width) // 2, int(y + im.height / 2 - r.height / 2)
        if x < 0: r = r.crop((-x, 0, -x + W, r.height)); x = 0
        fr.alpha_composite(r, (x, max(0, yy)))
    return fr.convert("RGB")

def sound():
    y = np.zeros(NF * SR // FPS); rng = np.random.default_rng(1)
    def put(t, s): i = int(t * SR); s = s[:len(y) - i]; y[i:i + len(s)] += s
    def pop(v): t = np.arange(int(SR * .09)) / SR; return v * np.sin(2 * np.pi * (420 * t + 2600 * t ** 2)) * np.exp(-t * 45) * np.minimum(1, t * 900)
    def whoosh(v):
        n = int(SR * .28); s = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR)
        s = np.fft.irfft(s * np.exp(-((np.log(f + 1) - np.log(1400)) / .7) ** 2), n); return v * s / np.abs(s).max() * np.sin(np.linspace(0, np.pi, n)) ** 2
    def buzz(d, v): t = np.arange(int(SR * d)) / SR; return v * np.sin(2 * np.pi * 95 * t + .8 * np.sin(2 * np.pi * 190 * t)) * np.minimum(1, np.minimum(t, d - t) * 30)
    put(TT, tring(.6))
    for s in SH[1:]: put(max(0, s[0] - .14), whoosh(.16 if s[0] < 3.2 else .22))
    for c in CP: put(c[2], tring(.45) if len(c) > 7 else pop(.35))
    for a, d, v in ((19.0, .8, .10), (19.86, .75, .15), (20.66, 1.6, .20)): put(a, buzz(d, v))
    y *= min(1, .7 / np.abs(y).max()); return np.repeat(y[:, None], 2, 1).astype(np.float32)

def render():
    sound().tofile(O + "v5.f32"); out = f"{O}Pam_Corong_DrIsla_V5.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", O + "v5.f32",
        "-vf", "eq=contrast=1.05:saturation=1.08,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "5200k", "-bufsize", "10400k", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for a, b, src, ss, *_ in SH:
        p = reader(src, ss)
        for n in range(round(a * FPS), round(b * FPS)): enc.stdin.write(compose(Image.fromarray(getf(p)), n).tobytes())
        p.kill()
    enc.stdin.close(); assert enc.wait() == 0; print(out, round(os.path.getsize(out) / 1e6, 1), "MB", END, "s")

def mock():
    ts = [.4, .9, 1.4, 1.9, 2.4, 3.0] + [round(s[1] - .35, 2) for s in SH[6:]] + [14.05, 19.5, 20.3]; sh = Image.new("RGB", (8 * 270, 480 * math.ceil(len(ts) / 8)))
    for i, t in enumerate(sorted(ts)):
        s = next(s for s in SH if s[0] <= t < s[1]); p = reader(s[2], s[3] + t - s[0]); sh.paste(compose(Image.fromarray(getf(p)), round(t * FPS)).resize((270, 480)), (i % 8 * 270, i // 8 * 480)); p.kill()
    sh.save(O + "v5_mock.jpg", quality=88)
{"mock": mock, "render": render}[sys.argv[1]]()
