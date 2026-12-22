# Edit video Spray Anti Hama (Kido BabyBed): caption Kalam, tajuk typing, B-roll, kad feedback.
# Guna: WORK=<folder kerja>/ python3 tools/edit_spray.py A|B|C|MIX render   -> render MP4
#       tanpa "render"  -> mockup still sahaja (tiada render)
# WORK: raw/{A,B,C,D}.mov, raw/f1.png, raw/f2.png, fonts/Kalam-Bold.ttf
# Semua masa dalam PLANS = masa raw; out() tukar ke masa video siap (lepas cut + speedup).
import os, sys, math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = os.environ.get("WORK", "./work/"); RAW, O = S + "raw/", S + "out/"
os.makedirs(O, exist_ok=True)
KALAM = S + "fonts/Kalam-Bold.ttf"
EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
D = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
W, H = 1080, 1920
WHITE, PINK = (255, 255, 255), (255, 214, 232)

def emoji(ch, size):
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), ch, font=EMO, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)

def cap(txt, sz=46, em=None, col=WHITE):
    f = ImageFont.truetype(KALAM, sz); bb = D.textbbox((0, 0), txt, font=f, anchor="ls")
    tw = bb[2] - bb[0]; es = int(sz * .85); pad = 24
    w = tw + 2 * pad + (es + 12 if em else 0); h = int(sz * 1.75); base = int(h * .68)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); sh = im.copy()
    ImageDraw.Draw(sh).text((pad + 2, base + 4), txt, font=f, fill=(40, 20, 30, 190), anchor="ls", stroke_width=4, stroke_fill=(40, 20, 30, 190))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(im).text((pad - bb[0], base), txt, font=f, fill=col, anchor="ls", stroke_width=2, stroke_fill=(70, 35, 50))
    if em:
        e = emoji(em, es); im.alpha_composite(e, (pad + tw + 12, base - e.height + int(sz * .12)))
    return im

def title_frame(lines, n):
    """Tajuk typing: n huruf pertama."""
    im = Image.new("RGBA", (W, 260), (0, 0, 0, 0))
    for i, (t, sz) in enumerate(lines):
        s = t[:max(0, n)]; n -= len(t)
        if s:
            im.alpha_composite(cap(s, sz, col=PINK if i else WHITE), ((W - cap(t, sz).width) // 2, i * 100))
    return im

def card(png, crop, marks, blur=None, width=780):
    src = Image.open(RAW + png).convert("RGB")
    if blur: src.paste(src.crop(blur).filter(ImageFilter.GaussianBlur(14)), blur[:2])
    c = src.crop(crop).convert("RGBA"); hl = Image.new("RGBA", c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(hl)
    for a, b, e, f in marks: d.rounded_rectangle((a - crop[0], b - crop[1], e - crop[0], f - crop[1]), 8, fill=(255, 222, 60, 120))
    c = Image.alpha_composite(c, hl); c = c.resize((width, int(c.height * width / c.width)), Image.LANCZOS)
    m = Image.new("L", c.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, c.width - 1, c.height - 1), 28, fill=255); c.putalpha(m)
    out = Image.new("RGBA", (c.width + 60, c.height + 60), (0, 0, 0, 0)); sh = out.copy()
    ImageDraw.Draw(sh).rounded_rectangle((30, 38, 30 + c.width, 38 + c.height), 28, fill=(0, 0, 0, 110))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); out.alpha_composite(c, (30, 30))
    return out

# feedback sebenar (piksel screenshot 1206x2622)
FB = {
 "gatal": lambda: card("f2.png", (30, 1610, 1176, 1886), [(790, 1766, 1074, 1820), (46, 1820, 256, 1876)], (44, 1650, 124, 1730)),
 "berbaloi": lambda: card("f2.png", (30, 518, 1176, 886), [(46, 717, 858, 771)]),
 "kuman": lambda: card("f1.png", (30, 642, 1176, 1060), [(198, 945, 1062, 999), (46, 999, 374, 1053)]),
}
# caption: (teks, zon, y, mula, tamat, emoji)  zon L/R/C selepas flip; y "top" = atas kepala
L, R, C = "L", "R", "C"
DISC = "*Harga tertakluk kepada perubahan semasa"
PLANS = {
 "A": dict(title=[("Spray Anti Hama", 74)], speed=1.17, top=400,
   keep=[(1.30, 20.84), (21.10, 31.40), (32.68, 42.14), (43.27, 44.45), (48.77, 61.15), (65.80, 69.00)],
   broll=[(5.0, 21.9, 22.85), (0.3, 22.85, 23.85), (15.0, 23.85, 24.65), (9.0, 24.65, 25.45)],
   fb=[("gatal", 56.9, 61.1)],
   pics=[("p1", 130, 1010, 240, 3, 3.4, 6.85), ("p2", 420, 1010, 240, -2, 3.9, 6.85), ("p3", 710, 1010, 240, 3, 4.4, 6.85)],
   caps=[("*Gambaran sahaja", C, 1480, 4.9, 6.85, None, 30), ("Bukan gigitan nyamuk", C, "top", 10.9, 12.4, "❌"),
     ("Hama", L, 640, 13.9, 15.9), ("Bed bug", L, 720, 14.9, 15.9),
     ("Berkesan", R, 640, 17.1, 20.8, "✅"), ("Selamat", R, 720, 18.0, 20.8, "✅"),
     ("Tilam", L, 640, 21.9, 25.45, "✅"), ("Selimut", L, 720, 22.85, 25.45, "✅"), ("Langsir", L, 800, 23.85, 25.45, "✅"), ("Bantal", L, 880, 24.65, 25.45, "✅"),
     ("Natural ingredients", C, "top", 26.6, 31.4, "🌿"), ("Tiada alkohol", L, 640, 29.4, 31.4), ("Tiada pewangi", L, 720, 30.3, 31.4),
     ("Bau herba", L, 640, 33.8, 36.0, "🌿"), ("Bau pudina", L, 720, 35.0, 36.0, "🍃"),
     ("Bersihkan tempat tidur", C, "top", 37.8, 39.6), ("Bagi kesegaran", L, 640, 41.1, 44.45), ("Tidur lebih lena", L, 720, 43.3, 44.45),
     ("Kulit anak sensitif", C, "top", 51.2, 52.9),
     ("Tengok beg kuning", C, "top", 67.4, 69.0, "👇")]),
 "B": dict(title=[("Dustmite", 74), ("Bed Bug Spray", 60)], title_y=310, speed=1.17, top=400,
   keep=[(1.90, 31.45), (43.04, 48.15), (54.24, 61.05), (71.49, 86.90)],
   broll=[("bug", 6.4, 10.0), (21.5, 43.6, 45.5), (9.5, 58.9, 61.05)],
   fb=[("berbaloi", 80.7, 84.4)], fb_y=190,
   pics=[("p1", 205, 70, 200, 3, 18.2, 20.25), ("p2", 440, 70, 200, -2, 18.6, 20.25), ("p3", 675, 70, 200, 3, 19.0, 20.25)],
   caps=[("Bila zoom in...", C, "top", 6.4, 8.7, "🔍", 54), ("Ada bed bug", C, "top", 8.8, 10.0, "😱", 54), ("*Gambaran sahaja", C, 1500, 6.4, 10.0, None, 30), ("Ada hama", C, "top", 10.0, 10.9, "😱", 54),
     ("Asyik menggaru", L, 640, 12.6, 18.15), ("Menangis", L, 720, 14.5, 18.15), ("Tidur tak lena", L, 800, 15.9, 18.15), ("Badan merah-merah", C, 440, 18.6, 20.25), ("*Gambaran sahaja", C, 1500, 18.2, 20.25, None, 30),
     ("Bukan gigitan nyamuk", C, "top", 20.6, 22.1, "❌"),
     ("Hama dekat tilam", C, "top", 24.0, 26.7),
     ("Racun serangga biasa", C, "top", 27.4, 31.4, "❌"),
     ("Natural ingredients", C, "top", 46.5, 57.9, "🌿"), ("Tiada alkohol", L, 640, 54.3, 57.9), ("Tiada pewangi", L, 720, 55.7, 57.9),
     ("Selamat untuk tempat tidur baby", C, "top", 58.3, 61.05),
     ("Selalu menggaru", L, 640, 72.9, 75.9), ("Tidur tak lena", L, 720, 74.4, 75.9),
     ("Mungkin sebab hama", C, "top", 76.0, 80.1),
     ("Check harga di beg kuning", C, "top", 84.5, 86.9, "👇"), (DISC, C, 1500, 80.7, 86.9, None, 30)]),
 "C": dict(title=[("Spray Anti Hama", 74)], speed=1.17, top=400,
   keep=[(1.28, 4.85), (11.55, 37.55), (40.60, 53.45), (54.88, 60.05), (66.55, 76.40)],
   broll=[(9.5, 50.1, 51.0), (15.0, 51.0, 51.6), (5.0, 51.6, 52.4), (0.3, 52.4, 53.45)],
   fb=[("kuman", 56.0, 60.05)],
   pics=[("p1", 170, 90, 222, 3, 22.7, 26.95), ("p2", 429, 90, 222, -2, 23.3, 26.95), ("p3", 688, 90, 222, 3, 23.9, 26.95)],
   caps=[("Asyik gatal-gatal", C, "top", 12.0, 13.2),
     ("Tempat tidur bersih?", C, "top", 15.5, 17.8, "🤔"),
     ("Nampak bersih", L, 640, 18.0, 21.2), ("Banyak hama", L, 720, 19.7, 21.2),
     ("Merah-merah", C, 490, 24.9, 26.1), ("Gatal-gatal", C, 490, 26.1, 26.95), ("*Gambaran sahaja", C, 1500, 22.7, 26.95, None, 30),
     ("Bukan gigitan nyamuk", C, "top", 27.4, 29.3, "❌"),
     ("Bed bug spray", C, "top", 36.2, 37.55, "✨"),
     ("Hapuskan:", C, "top", 41.9, 47.4), ("Hama", R, 640, 42.6, 47.4, "✅"), ("Serangga", R, 720, 45.5, 47.4, "✅"), ("Bakteria", R, 800, 46.3, 47.4, "✅"),
     ("Senang je, spray!", C, "top", 48.4, 50.0),
     ("Bantal", L, 640, 50.1, 53.45, "✅"), ("Langsir", L, 720, 51.0, 53.45, "✅"), ("Tempat tidur", L, 800, 51.6, 53.45, "✅"), ("Selimut", L, 880, 52.4, 53.45, "✅"),
     ("Bahan semula jadi", C, "top", 68.2, 72.75, "🌿"), ("Selamat", L, 640, 69.1, 72.75, "✅"), ("Tiada alkohol", L, 720, 70.6, 72.75), ("Tiada pewangi", L, 800, 71.5, 72.75),
     ("Tengok beg kuning", C, "top", 74.6, 76.4, "👇")]),
 # V4: gabungan A+B+C. Masa maya: A=0+t, B=1000+t, C=2000+t
 "MIX": dict(title=[("Katil nampak bersih?", 74)], speed=1.17, top=400,
   title2=([("Spray Anti Hama", 74)], 19.2, 2.5),
   keep=[(1001.90, 1010.88), (7.20, 12.40), (1026.70, 1031.45), (16.15, 20.62), (2040.95, 2047.42), (21.10, 31.40), (32.68, 36.08), (48.77, 49.88), (56.40, 61.15), (1080.60, 1086.90)],
   broll=[(11.0, 1001.90, 1005.3, 1.38, 1.5, 0, 0), ("bug", 1006.4, 1010.0), (5.0, 21.9, 22.85), (0.3, 22.85, 23.85), (15.0, 23.85, 24.65), (9.0, 24.65, 25.45)],
   fb=[("gatal", 56.9, 61.15), ("berbaloi", 1080.7, 1084.4)],
   caps=[("Bila zoom in...", C, "top", 1006.4, 1008.7, "🔍", 54), ("Ada bed bug", C, "top", 1008.8, 1010.0, "😱", 54), ("*Gambaran sahaja", C, 1500, 1006.4, 1010.0, None, 30), ("Ada hama", C, "top", 1010.0, 1010.88, "😱", 54),
     ("Badan merah-merah", C, "top", 9.3, 10.8), ("Bukan gigitan nyamuk", C, "top", 10.9, 12.4, "❌"),
     ("Racun serangga biasa", C, "top", 1027.4, 1031.45, "❌"),
     ("Berkesan", R, 640, 17.1, 19.15, "✅"), ("Selamat", R, 720, 18.0, 19.15, "✅"),
     ("Hama", R, 640, 2042.6, 2047.42, "✅"), ("Serangga", R, 720, 2045.5, 2047.42, "✅"), ("Bakteria", R, 800, 2046.3, 2047.42, "✅"),
     ("Tilam", L, 640, 21.9, 25.45, "✅"), ("Selimut", L, 720, 22.85, 25.45, "✅"), ("Langsir", L, 800, 23.85, 25.45, "✅"), ("Bantal", L, 880, 24.65, 25.45, "✅"),
     ("Natural ingredients", C, "top", 26.6, 31.4, "🌿"), ("Tiada alkohol", L, 640, 29.4, 31.4), ("Tiada pewangi", L, 720, 30.3, 31.4),
     ("Bau herba", L, 640, 33.8, 36.08, "🌿"), ("Bau pudina", L, 720, 35.0, 36.08, "🍃"),
     ("Wani dah try!", C, "top", 48.9, 49.88, "🙋"), ("Tak nampak dah merah-merah", C, "top", 59.0, 61.15),
     ("Check harga di beg kuning", C, "top", 1084.5, 1086.9, "👇"), (DISC, C, 1500, 1080.7, 1086.9, None, 30)]),
}
TITLE_Y, TITLE_T0, TYPE_DUR, TITLE_END = 390, 0.15, 1.5, 3.0

def length(P): return sum(b - a for a, b in P["keep"]) / P["speed"]

def out(P, t):
    acc, best = 0, 0
    for a, b in P["keep"]:
        if a <= t <= b: return (acc + t - a) / P["speed"]
        acc += b - a
        if b < t and int(b) // 1000 == int(t) // 1000: best = acc   # t jatuh dalam bahagian yang dipotong
    return best / P["speed"]

def raw(P, o):
    o *= P["speed"]
    for a, b in P["keep"]:
        if o < b - a: return a + o
        o -= b - a
    return b - .05

def layout(P):
    """Semua caption di tengah atas kepala; yang keluar serentak disusun ke bawah ikut turutan sebut."""
    st = sorted([c for c in P["caps"] if c[2] == "top" or c[1] != C], key=lambda c: out(P, c[3])); groups = []
    for c in st:
        if groups and any(out(P, c[3]) < out(P, d[4]) - .02 for d in groups[-1]): groups[-1].append(c)
        else: groups.append([c])
    pos = {id(c): P["top"] - 72 * (len(g) - 1 - i) for g in groups for i, c in enumerate(g)}
    return [(cap(c[0], c[6] if len(c) > 6 else 46, c[5] if len(c) > 5 else None), pos.get(id(c), c[2]), c[3], c[4]) for c in P["caps"]]

def photo(name, w, rot):
    """Kad gambar gaya polaroid."""
    im = Image.open(RAW + name + ".png").convert("RGB"); im = im.resize((w, w * im.height // im.width), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
    c = Image.new("RGBA", (im.width + 80, im.height + 80), (0, 0, 0, 0)); sh = c.copy(); b = (30, 30, 49 + im.width, 49 + im.height)
    ImageDraw.Draw(sh).rounded_rectangle((b[0], b[1] + 8, b[2], b[3] + 8), 14, fill=(0, 0, 0, 120)); c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    ImageDraw.Draw(c).rounded_rectangle(b, 14, fill="white"); c.paste(im, (40, 40)); return c.rotate(rot, Image.BICUBIC)

def shot(vid, t, clean=False):
    """Satu frame siap pada masa raw t."""
    P = PLANS[vid]; k = int(t) // 1000; zoom = 1
    src, st = RAW + ("ABC"[k] if vid == "MIX" else vid) + ".mov", t - 1000 * k   # user tak nak flip
    for cs, a, b, *z in P["broll"]:   # z = still + zoom masuk
        if a <= t < b and cs == "bug": src, st = O + "bedbug.mp4", min(3.05, (t - a) / P["speed"])   # tools/bedbug_clip.py
        elif a <= t < b:
            src, st = RAW + "D.mov", cs + (0 if z else t - a)
            if z: u = (t - a) / (b - a); zoom = z[0] + (z[1] - z[0]) * u; ay = z[2] + (z[3] - z[2]) * u
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{st:.3f}", "-i", src, "-frames:v", "1", "-vf",
        f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
    fr = Image.frombytes("RGB", (W, H), r.stdout).convert("RGBA"); o = out(P, t)
    if zoom > 1:
        cw, ch = W / zoom, H / zoom; fr = fr.resize((W, H), Image.LANCZOS, box=(0, (H - ch) * ay, cw, (H - ch) * ay + ch))
    if clean: return fr.convert("RGB"), o
    if "title2" in P:
        ln, t2, d2 = P["title2"]; o2 = o - out(P, t2)
        if 0 <= o2 < d2: fr.alpha_composite(title_frame(ln, int(min(1, o2 / 1.0) * sum(len(x) for x, _ in ln))), (0, TITLE_Y))
    if TITLE_T0 <= o < TITLE_END:
        tot = sum(len(x) for x, _ in P["title"])
        fr.alpha_composite(title_frame(P["title"], min(tot, int((o - TITLE_T0) / TYPE_DUR * tot))), (0, P.get("title_y", TITLE_Y)))
    for n, x, y, w, rot, a, b in P.get("pics", []):
        if a <= t < b: fr.alpha_composite(photo(n, w, rot), (x - 40, y - 40))
    for k, a, b in P["fb"]:
        if a <= t < b: im = FB[k](); fr.alpha_composite(im, ((W - im.width) // 2, P.get("fb_y", 1120)))
    for im, y, a, b in layout(P):
        if a <= t < b: fr.alpha_composite(im, ((W - im.width) // 2, y))
    return fr.convert("RGB"), o

NAMES = {"A": "V1", "B": "V2", "C": "V3", "MIX": "V4"}

def tring(path, sr=48000):   # sama dengan video Sabun Dobi Sakura
    import wave, numpy as np
    t = np.arange(int(sr * 1.6)) / sr; env = np.exp(-t * 3.2) * (1 - np.exp(-t * 400))
    x = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((2093, 1), (3136, .45), (4186, .3), (5274, .15))) * env * (1 + .25 * np.sin(2 * np.pi * 9 * t))
    w = wave.open(path, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x / np.abs(x).max() * .5 * 32767).astype(np.int16).tobytes()); w.close()

def render(vid):
    P = PLANS[vid]; sp = P["speed"]; T = O + f"r_{vid}_"; args, fc, ni = [], [], 0
    def inp(*a):
        nonlocal ni; args.extend(a); ni += 1; return ni - 1
    # segmen dibundarkan ke frame penuh supaya suara & gambar tak lari
    ns = [round((b - a) / sp * 30) for a, b in P["keep"]]; P["keep"] = [(a, a + n / 30 * sp) for (a, b), n in zip(P["keep"], ns)]
    for j, ((a, b), n) in enumerate(zip(P["keep"], ns)):
        k = int(a) // 1000; q = inp("-ss", f"{a - 1000 * k:.4f}", "-t", f"{b - a + .3:.4f}", "-i", RAW + ("ABC"[k] if vid == "MIX" else vid) + ".mov"); d = n / 30
        fc += [f"[{q}:v]setpts=(PTS-STARTPTS)/{sp},fps=30,trim=end_frame={n},setpts=PTS-STARTPTS,scale={W}:{H},setsar=1[sv{j}]",
               f"[{q}:a]aresample=48000,asetpts=PTS-STARTPTS,atempo={sp},apad,atrim=end={d:.5f},afade=t=in:d=0.012,afade=t=out:st={d - .012:.5f}:d=0.012,asetpts=PTS-STARTPTS[sa{j}]"]
    fc.append("".join(f"[sv{j}][sa{j}]" for j in range(len(ns))) + f"concat=n={len(ns)}:v=1:a=1[cv][ca]"); prev, m = "cv", 0
    def over(lab, x, y, a, b):
        nonlocal prev, m
        fc.append(f"[{prev}][{lab}]overlay=x={x}:y={y}:eof_action=pass:enable='gte(t,{a - .001:.4f})*lt(t,{b - .001:.4f})'[m{m}]"); prev = f"m{m}"; m += 1
    for j, (cs, a, b, *z) in enumerate(P["broll"]):
        oa, ob = out(P, a), out(P, b); d = ob - oa
        if z:   # still + zoom
            n = round(d * 30); os.makedirs(T + "z", exist_ok=True)
            for i in range(n): shot(vid, a + i / 30 * sp, clean=True)[0].save(T + f"z/{i:03d}.jpg", quality=95)
            q = inp("-framerate", "30", "-i", T + "z/%03d.jpg"); v = ""
        elif cs == "bug": q = inp("-i", O + "bedbug.mp4"); v = "tpad=stop_mode=clone:stop_duration=0.2,"
        else: q = inp("-ss", str(cs), "-t", f"{b - a + .3:.3f}", "-i", RAW + "D.mov"); v = f"setpts=(PTS-STARTPTS)/{sp},"
        fc.append(f"[{q}:v]{v}fps=30,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,setpts=PTS+{oa:.4f}/TB[b{j}]"); over(f"b{j}", 0, 0, oa, ob)
    dings = []
    titles = [(P["title"], TITLE_T0, TYPE_DUR, TITLE_END, P.get("title_y", TITLE_Y))]
    if "title2" in P: ln, t2, d2 = P["title2"]; o2 = out(P, t2); titles.append((ln, o2, 1.0, o2 + d2, TITLE_Y))
    for j, (ln, a, ty, b, y) in enumerate(titles):
        N = sum(len(x) for x, _ in ln); os.makedirs(T + f"t{j}", exist_ok=True)
        for i in range(N + 1): title_frame(ln, i).save(T + f"t{j}/{i:03d}.png")
        q = inp("-framerate", f"{N / ty:.4f}", "-i", T + f"t{j}/%03d.png")
        fc.append(f"[{q}:v]fps=30,tpad=stop_mode=clone:stop_duration={b - a:.2f},format=rgba,fade=t=out:st={b - a - .3:.2f}:d=0.3:alpha=1,setpts=PTS+{a:.4f}/TB[t{j}]")
        over(f"t{j}", 0, y, a, b); dings.append(a + ty)
    items = []
    for n, x, y, w, rot, a, b in P.get("pics", []): items.append((photo(n, w, rot), x - 40, y - 40, a, b, 60))
    if P.get("pics"): dings.append(out(P, P["pics"][0][5]))
    for k, a, b in P["fb"]: im = FB[k](); items.append((im, (W - im.width) // 2, P.get("fb_y", 1120), a, b, 70)); dings.append(out(P, a))
    for im, y, a, b in layout(P): items.append((im, (W - im.width) // 2, y, a, b, 24))
    for j, (im, x, y, a, b, up) in enumerate(items):
        a, b = out(P, a), out(P, b); d = b - a; im.save(T + f"c{j}.png"); fo = min(.2, d / 3)
        q = inp("-loop", "1", "-framerate", "30", "-t", f"{d + .1:.3f}", "-i", T + f"c{j}.png")
        fc.append(f"[{q}:v]format=rgba,fade=t=in:d=0.2:alpha=1,fade=t=out:st={d - fo:.3f}:d={fo:.3f}:alpha=1,setpts=PTS+{a:.4f}/TB[c{j}]")
        over(f"c{j}", x, f"'{y}+{up}*pow(max(0\\,1-(t-{a:.4f})/0.25)\\,2)'", a, b)
    dings = [d for i, d in enumerate(sorted(dings)) if i == 0 or d - sorted(dings)[i - 1] > .6]   # elak tring bertindih
    tring(T + "tring.wav"); q = inp("-i", T + "tring.wav"); D_ = len(dings)
    fc.append(f"[{q}:a]volume=0.55,asplit={D_}" + "".join(f"[d{j}]" for j in range(D_)))
    fc += [f"[d{j}]adelay={int(t * 1000)}[e{j}]" for j, t in enumerate(dings)]
    fc.append("[ca]" + "".join(f"[e{j}]" for j in range(D_)) + f"amix=inputs={D_ + 1}:duration=first:normalize=0,alimiter=limit=0.95:level=0[ao]")
    open(T + "fc.txt", "w").write(";\n".join(fc)); dst = O + f"Spray_Anti_Hama_{NAMES[vid]}.mp4"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args, "-filter_complex_script", T + "fc.txt", "-map", f"[{prev}]", "-map", "[ao]", "-t", f"{sum(ns) / 30:.4f}",
        "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-maxrate", "4500k", "-bufsize", "9000k", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart", dst], check=True)
    print(dst, "tring:", [round(x, 2) for x in dings])

if __name__ == "__main__" and sys.argv[2:] == ["render"]: render(sys.argv[1]); sys.exit()
if __name__ == "__main__":
    vid = sys.argv[1]; P = PLANS[vid]; end = length(P)
    assert end < 50, end
    for c in P["caps"]:
        assert c[2] == 1480 or out(P, c[3]) >= TITLE_END - .01, ("bertindih tajuk", c)
        assert any(a <= c[3] < b for a, b in P["keep"]), ("dalam cut", c)
    ts = {raw(P, x) for x in (0.8, 2.2)} | {b - .08 for _, _, _, _, b in (c[:5] for c in P["caps"])} | {(a + b) / 2 for _, a, b, *_ in P["fb"] + P["broll"]} | {p[6] - .1 for p in P.get("pics", [])}
    if "title2" in P: ts |= {raw(P, out(P, P["title2"][1]) + x) for x in (.5, 1.8)}
    ts = sorted(ts, key=lambda t: out(P, t)); ts = [t for i, t in enumerate(ts) if i == 0 or out(P, t) - out(P, ts[i - 1]) > .2]
    f = ImageFont.truetype(KALAM, 30); cols = 5; rows = math.ceil(len(ts) / cols)
    sheet = Image.new("RGB", (cols * 432, rows * 818), "white")
    for i, t in enumerate(ts):
        fr, o = shot(vid, t); x, y = i % cols * 432, i // cols * 818
        sheet.paste(fr.resize((432, 768), Image.LANCZOS), (x, y + 50))
        ImageDraw.Draw(sheet).text((x + 12, y + 6), f"{o:.1f}s", font=f, fill="black")
    sheet.save(O + f"mockup_{vid}.jpg", quality=88); print(vid, f"{end:.1f}s", len(ts))
