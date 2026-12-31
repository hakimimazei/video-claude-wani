# Edit video review Bodymist Elianto (Sakura)
# WORK=<folder: raw/v1.mov.., fb/IMG_*.PNG> python3 tools/edit_elianto.py v1 mock|render [mula tamat]
# Semua masa caption = masa RAW; script tukar sendiri ke masa selepas potong.
import os, sys, math, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = os.environ.get("WORK", "./work/").rstrip("/") + "/"
O = S + "out/"; os.makedirs(O, exist_ok=True)
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts") + "/"
W, H, FPS, SR = 1080, 1920, 30, 48000
WHITE, PINK, INK = (255, 255, 255), (255, 196, 219), (74, 34, 52)
D = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)


def fredoka(sz, w=600):
    f = ImageFont.truetype(FD + "Fredoka.ttf", sz)
    f.set_variation_by_axes([w if a["maximum"] >= 700 else 100 for a in f.get_variation_axes()])
    return f


def kalam(sz): return ImageFont.truetype(FD + "Kalam-Bold.ttf", sz)


def emoji(ch, size):
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), ch, font=EMO, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)


def text(txt, f, em=None, col=WHITE, accent=PINK, star=False):
    """Tiada kotak: tulisan + outline nipis + bayang lembut. *kata* = warna pink."""
    lines = txt.split("\n"); lh = int(f.size * 1.18); pad = 24; es = int(f.size * 0.95)
    ws = [D.textlength("*" * star + l.replace("*", ""), font=f) for l in lines]
    w = int(max(ws[i] + (es + 12 if em and i == len(lines) - 1 else 0) for i in range(len(lines)))) + 2 * pad
    h = lh * len(lines) + 2 * pad
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); sh = im.copy()
    ds, d = ImageDraw.Draw(sh), ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        y = pad + lh * i + lh // 2; x = pad
        for k, part in enumerate(["*" + l] if star else l.split("*")):
            if not part: continue
            ds.text((x + 2, y + 4), part, font=f, fill=INK + (200,), anchor="lm", stroke_width=4, stroke_fill=INK + (200,))
            d.text((x, y), part, font=f, fill=accent if k % 2 else col, anchor="lm", stroke_width=3, stroke_fill=INK)
            x += D.textlength(part, font=f)
        if em and i == len(lines) - 1:
            e = emoji(em, es); im.alpha_composite(e, (int(x + 12), int(y - e.height / 2)))
    out = sh.filter(ImageFilter.GaussianBlur(6)); out.alpha_composite(im)
    return out


# ---------- feedback sebenar (crop dari screenshot 1206x2622) ----------
# nama: (fail, crop, [highlight], avatar perlu blur)
FBSRC = {
    "tahan":   ("IMG_8622.PNG", (20, 665, 1190, 920), [(355, 812, 1032, 866), (44, 866, 178, 916)], False),
    "perfume": ("IMG_8624.PNG", (20, 900, 1190, 1145), [(402, 1040, 1088, 1092), (44, 1094, 466, 1146)], False),
    "mandi":   ("IMG_8620.PNG", (20, 740, 1190, 1108), [(44, 942, 478, 994), (44, 1050, 730, 1102)], True),
    "sangat":  ("IMG_8621.PNG", (20, 720, 1190, 978), [(176, 920, 556, 972)], True),
    "best":    ("IMG_8625.PNG", (20, 885, 1190, 1240), [(502, 1130, 1034, 1182), (44, 1186, 200, 1238)], False),
}


def fb_card(key, width=820):
    fn, c, marks, blur = FBSRC[key]
    im = Image.open(S + "fb/" + fn).convert("RGB")
    if blur:
        b = (44, c[1] + 28, 126, c[1] + 112); im.paste(im.crop(b).filter(ImageFilter.GaussianBlur(14)), b[:2])
    hl = Image.new("RGB", im.size, WHITE); d = ImageDraw.Draw(hl)
    for m in marks: d.rounded_rectangle(m, 10, fill=(255, 226, 120))
    from PIL import ImageChops
    im = ImageChops.multiply(im, hl).crop(c)
    im = im.resize((width, int(im.height * width / im.width)), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (im.width, im.height + 24), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, m.width - 1, m.height - 1), 30, fill=255)
    body = Image.new("RGBA", m.size, WHITE + (255,)); body.paste(im, (0, 10)); body.putalpha(m)
    out = Image.new("RGBA", (m.width + 60, m.height + 60), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle((30, 38, 30 + m.width, 38 + m.height), 30, fill=(0, 0, 0, 110))
    out = out.filter(ImageFilter.GaussianBlur(14)); out.alpha_composite(body, (30, 30))
    return out


# ---------- pelan ----------
DISC = "Harga mungkin berubah ikut promosi semasa"
# G = kumpulan caption: (y mula, tamat, [(mula, teks, emoji), ...]) -> keluar satu-satu, bertingkat
RAWPLAN = {
 1: dict(title=(10.05, 12.8), title_y=235, disc=[(25.3, 31.2)],
    fb=[("tahan", 19.9, 25.2), ("perfume", 34.4, 47.0)],
    G=[(620, 9.1, [(7.1, "*Wanginya!*", "🌸")]),
       (620, 15.3, [(13.1, "Boleh spray\nkat *baju*", "👕")]),
       (560, 24.85, [(16.8, "Bau *fresh*", "🌿"), (18.4, "Sangat *wangi*", None), (20.2, "*Tahan lama*", "✨"),
                     (23.0, "Pagi sampai\n*petang*", "☀️")]),
       (600, 31.2, [(26.0, "Tak sampai\nberatus", None), (27.6, "Tak sampai\nRM50", None), (28.8, "Tak sampai\n*RM30!*", "😱")]),
       (620, 47.0, [(34.5, "Macam pakai\n*perfume mahal*", None)]),
       (620, 48.4, [(47.25, "Jangan pakai\n*banyak²*", "🤭")]),
       (620, 52.45, [(48.5, "Orang tanya\n*perfume apa?*", None), (50.7, "Bau *mahal*\nsangat", "💕")]),
       (600, 65.75, [(62.1, "Nak *wangi*", None), (63.1, "Tak nak\nkeluar *duit*\n*banyak*", None)]),
       (620, 68.3, [(66.2, "*Jimat,*\n*berbaloi!*", "💕"), (67.1, "Tekan\n*beg kuning*", "👇")])]),
 2: dict(title=(8.05, 11.0), title_y=235, disc=[(52.3, 55.5)],
    fb=[("mandi", 30.9, 35.0)],
    G=[(620, 7.2, [(4.9, "Nak *wangi*", "✅"), (5.9, "Tak nak\n*kepam*", "❌")]),
       (620, 15.0, [(13.7, "Bau dia\n*sedap gila*", "🤤")]),
       (560, 20.1, [(17.3, "Terus *borong*", "🛒"), (18.2, "3 botol", None), (18.7, "5 botol", None), (19.1, "*10 botol!*", None)]),
       (600, 23.9, [(20.9, "*Wangi*", "🌸"), (21.6, "*Fresh*", "🌿"), (22.9, "*Tahan lama*", "✨")]),
       (620, 29.55, [(26.0, "Boleh spray\nkat *baju*", "👕")]),
       (560, 37.5, [(31.1, "Lepas *mandi*", "🚿"), (32.4, "Spray kat\n*badan*", "✨"), (36.3, "Spray pula\nkat *baju*", "👕")]),
       (620, 40.8, [(39.1, "Pagi sampai\n*petang*", "☀️"), (40.0, "*Tahan!*", "✅")]),
       (600, 51.0, [(45.1, "Bau *Sakura*", "🌸"), (46.5, "Bau *fresh*", "🌿"), (47.5, "Bau *lembut*", "🤍")]),
       (620, 55.5, [(52.3, "Harga *murah*", None), (53.3, "Tak sampai\n*RM20!*", "😱")])]),
 3: dict(title=(7.85, 10.5), title_y=270, disc=[(49.5, 52.2)],
    fb=[("sangat", 23.3, 27.6), ("best", 38.0, 41.65)],
    G=[(600, 13.3, [(9.4, "Jangan pakai\n*banyak²*", "🤭"), (11.2, "Orang ingat\n*perfume mahal*", None)]),
       (640, 16.8, [(14.3, "Sumpah\n*sedap gila*", "🤤")]),
       (640, 21.6, [(19.1, "Sekali bau,\nterus *beli*", "🛒")]),
       (620, 27.6, [(23.5, "Sangat *fresh*", "🌿"), (25.0, "Sangat *wangi*", "🌸")]),
       (640, 29.85, [(28.2, "Boleh sembur\nkat *baju*", "👕")]),
       (580, 37.7, [(31.1, "Lepas *mandi*", "🚿"), (34.2, "Spray kat\n*badan*", "✨"), (36.4, "Spray pula\nkat *baju*", "👕")]),
       (620, 41.65, [(38.7, "Memang *best*", "💕"), (40.6, "*Tahan lama*", "✨")]),
       (640, 44.15, [(42.8, "Dulu harga\nmahal", "😅")]),
       (620, 52.2, [(49.8, "Harga *student*", "🎓"), (51.1, "Semua\n*mampu beli*", "✅")]),
       (620, 57.05, [(52.7, "Ada stock?\nTerus *checkout*", "🛒"), (55.2, "Cepat\n*sold out!*", "🔥")])]),
}
VIDS = {
 "v1": [(1, 6.35, 21.0), (1, 22.8, 36.12), (1, 44.92, 52.45), (1, 60.72, 68.3)],
 "v2": [(2, 3.9, 11.95), (2, 13.2, 40.68), (2, 43.6, 55.5)],
 "v3": [(3, 6.68, 16.85), (3, 17.8, 44.15), (3, 48.35, 57.05)],
 # V4 = gabungan bahagian terbaik V1-V3
 "v4": [(3, 6.68, 16.85), (1, 15.45, 21.0), (1, 22.8, 24.85), (2, 24.0, 29.55), (2, 43.55, 48.8), (2, 52.25, 54.9), (3, 52.3, 57.05)],
}
FB_EXTRA = {"v4": [(3, "perfume", 11.9, 16.0)]}
FB_Y, TYPE = 1130, 1.3
# (saiz font, jarak dari tepi kanan). V3 dah diluluskan user pada 46/40; yang lain masuk ke dalam.
LAY = {"v3": (46, 40)}; LAY_DEF = (44, 105)


def title_frames():
    """Typing satu-satu huruf: 'Bodymist' (Fredoka kecil) + 'Elianto' (Kalam)."""
    l1, l2 = "Bodymist", "Elianto"
    f1, f2 = fredoka(58), kalam(92)
    w1, w2 = text(l1, f1).width, text(l2, f2).width
    out = []
    for n in range(len(l1 + l2) + 1):
        im = Image.new("RGBA", (W, 260), (0, 0, 0, 0))
        if n: im.alpha_composite(text(l1[:n], f1), ((W - w1) // 2, 0))
        if n > len(l1): im.alpha_composite(text(l2[:n - len(l1)], f2, "🌸" if n == len(l1 + l2) else None, PINK), ((W - w2) // 2, 72))
        out.append(im)
    return out


class Vid:
    def __init__(s, vid):
        s.vid, s.segs = vid, VIDS[vid]; s.items, s.ding, off, s.off = [], [], 0, []
        s.title = None; SZ, X0 = LAY.get(vid, LAY_DEF); f = fredoka(SZ); fd = fredoka(32, 500); used = set()
        for src, a, b in s.segs:
            s.off.append(off); P = RAWPLAN[src]
            def rng(t0, t1):  # raw -> output; sambung merentas potongan
                e = off
                if not (a <= t0 < b): return None
                o0 = t0 - a + off; e = 0
                acc = 0
                for q, c, d in s.segs:
                    if q == src and c < t1 and d > t0: e = max(e, acc + min(t1, d) - c)
                    acc += d - c
                return o0, e
            if s.title is None and (r := rng(*P["title"])): s.title = r + (P["title_y"],); s.ding.append(r[0] + TYPE)
            for y, end, caps in P["G"]:
                ims = [text(tx, f, em) for _, tx, em in caps]
                x0 = W - X0 + 24 - max(i.width for i in ims)  # lajur kanan (raw kekal mirror, muka di kiri)
                for (t, tx, em), im in zip(caps, ims):
                    if r := rng(t, end): s.items.append((im, x0, y, *r, tx.replace("\n", " ").replace("*", "") + " " + (em or "")))
                    y += im.height - 34
            fbs = ([x for x in P["fb"]] + [x[1:] for x in FB_EXTRA.get(vid, []) if x[0] == src])
            for k, t0, t1 in fbs:
                if k not in used and (r := rng(t0, t1)):
                    used.add(k); im = fb_card(k); s.items.append((im, (W - im.width) // 2, FB_Y, *r, f"[FEEDBACK {k}]")); s.ding.append(r[0])
            for t0, t1 in P["disc"]:
                t0 = max(t0, a) if t0 < b and t1 > a else t0
                if r := rng(t0, t1):
                    im = text(DISC, fd, star=True); s.items.append((im, (W - im.width) // 2, 1475, *r, "[DISCLAIMER]"))
            off += b - a
        s.dur = off; s.tf = title_frames()

    def compose(s, fr, t):
        if s.title and s.title[0] <= t < s.title[1]:
            a, b, y = s.title; n = min(len(s.tf) - 1, int((t - a) / TYPE * (len(s.tf) - 1)) + 1)
            put(fr, s.tf[n], 0, y, min(1, (b - t) / .25))
        for im, x, y, a, b, _ in s.items:
            if a <= t < b:
                k = min(1, (t - a) / .25)
                put(fr, im, x, int(y + 26 * (1 - k) ** 2), min(k, (b - t) / .18, 1))


def put(fr, im, x, y, al):
    if al < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * max(0, al))))
    fr.paste(im, (x, y), im)


def tring(sr=SR):
    """Bunyi sama dengan video Sabun Dobi Sakura."""
    t = np.arange(int(sr * 1.6)) / sr
    env = np.exp(-t * 3.2) * (1 - np.exp(-t * 400))
    s = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((2093, 1), (3136, .45), (4186, .3), (5274, .15)))
    s *= env * (1 + 0.25 * np.sin(2 * np.pi * 9 * t))
    return s / np.abs(s).max() * 0.5 * 0.55


def frame(src, t):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", f"{S}raw/v{src}.mov", "-frames:v", "1",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
    return Image.frombytes("RGB", (W, H), r.stdout)


def mock(vid):
    from concurrent.futures import ThreadPoolExecutor
    V = Vid(vid); ts = [V.title[0] + .75, V.title[0] + 1.7]
    for y in sorted({i[4] for i in V.items}): ts.append(y - .3)
    for i in V.items:
        if "FEEDBACK" in i[5]: ts.append(i[3] + .8)
    ts = sorted(ts); ts = [t for k, t in enumerate(ts) if k == 0 or t - ts[k - 1] > .25]

    def one(t):
        k = max(i for i, o in enumerate(V.off) if o <= t); src, a, _ = V.segs[k]
        fr = frame(src, a + t - V.off[k]); V.compose(fr, t)
        ImageDraw.Draw(fr).text((24, 24), f"{vid.upper()}  {t:.1f}s", fill=(255, 255, 0), font=fredoka(48), stroke_width=4, stroke_fill=(0, 0, 0))
        return fr.resize((540, 960), Image.LANCZOS)
    with ThreadPoolExecutor(4) as ex: shots = list(ex.map(one, ts))
    c = 4; sh = Image.new("RGB", (c * 548, math.ceil(len(shots) / c) * 968), WHITE)
    for i, x in enumerate(shots): sh.paste(x, (i % c * 548 + 4, i // c * 968 + 4))
    sh.save(f"{O}Elianto_{vid.upper()}_mockup.jpg", quality=88)
    print(f"== {vid} {V.dur:.1f}s, tajuk {V.title[0]:.1f}, ting {[round(x,1) for x in V.ding]}")
    for i in sorted(V.items, key=lambda i: i[3]): print(f"{i[3]:5.1f}-{i[4]:5.1f} w={i[0].width} {i[5]}")


def render(vid, t0=0, t1=None):
    V = Vid(vid); t1 = min(t1 or V.dur, V.dur)
    au = []
    for src, a, b in V.segs:
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{S}raw/v{src}.mov", "-ss", f"{a}", "-t", f"{b-a}", "-ac", "1", "-ar", str(SR),
                            "-f", "f32le", "-"], capture_output=True, check=True)
        x = np.frombuffer(r.stdout, np.float32).copy(); n = round((b - a) * SR); x = np.pad(x, (0, max(0, n - len(x))))[:n]
        r = np.linspace(0, 1, 480); x[:480] *= r; x[-480:] *= r[::-1]; au.append(x)
    au = np.concatenate(au); tr = tring()
    for d in V.ding:
        i = int(d * SR); m = min(len(tr), len(au) - i); au[i:i + m] += tr[:m]
    au = np.clip(au, -1, 1)[int(t0 * SR):int(t1 * SR)]
    wf = wave.open(f"{O}{vid}.wav", "wb"); wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
    wf.writeframes((au * 32767).astype(np.int16).tobytes()); wf.close()
    out = f"{O}Bodymist_Elianto_{vid.upper()}.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-i", f"{O}{vid}.wav", "-c:v", "libx264", "-preset", "medium", "-crf", os.environ.get("CRF", "22"), "-maxrate", "4300k", "-bufsize", "8600k",
                            "-vf", "scale=out_color_matrix=bt709", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    n, N = round(t0 * FPS), round(t1 * FPS)
    for (src, a, b), off in zip(V.segs, V.off):
        e = min(N, round((off + b - a) * FPS))
        if n >= e: continue
        dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{a + n/FPS - off:.3f}", "-i", f"{S}raw/v{src}.mov", "-vf", f"fps={FPS}",
                                "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        while n < e:
            buf = dec.stdout.read(W * H * 3)
            if len(buf) == W * H * 3: last = buf
            fr = Image.frombytes("RGB", (W, H), last); V.compose(fr, n / FPS); enc.stdin.write(fr.tobytes()); n += 1
        dec.stdout.close(); dec.kill(); dec.wait()
    enc.stdin.close(); assert enc.wait() == 0; print(out)


if __name__ == "__main__":
    vid, mode = sys.argv[1:3]
    mock(vid) if mode == "mock" else render(vid, *map(float, sys.argv[3:5]))
