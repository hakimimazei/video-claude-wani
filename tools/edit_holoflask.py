# Holo Flask Tumbler (Wani): 3 video. Tajuk typing + "tring" (sama tring() video sakura), caption tanpa kotak,
# pop-up feedback sebenar + "ding", disclaimer harga sepanjang video.
# Guna: WORK=<folder> python3 tools/edit_holoflask.py v1 mock|render
# WORK: pics/ (salin dari assets/holoflask), dl/v1..v3.mov, dl/8128..8133.png, fonts/{Fredoka,Poppins,Kalam-Bold}.ttf
# Semua masa = masa raw. cuts = bahagian raw yang dibuang.
import os, sys, math, subprocess, wave
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = os.environ.get("WORK", "./work/").rstrip("/") + "/"
O = S + "out/"; os.makedirs(O, exist_ok=True)
W, H = 1080, 1920
EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
D = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
WHITE, ICE, HOT, PINK, YEL = (255,)*3, (176, 228, 255), (255, 190, 120), (255, 200, 224), (255, 226, 110)
DARK = (70, 32, 56)
L, R, C = "L", "R", "C"


def font(name, sz):
    f = ImageFont.truetype(f"{S}fonts/{name}.ttf", sz)
    if name == "Fredoka":
        f.set_variation_by_axes([600 if b"eight" in a["name"] else 100 for a in f.get_variation_axes()])
    return f


def emoji(ch, size):
    im = Image.new("RGBA", (160, 160), (0,)*4)
    ImageDraw.Draw(im).text((0, 0), ch, font=EMO, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((int(size * im.width / im.height), size), Image.LANCZOS)


def cap(txt, fn, sz=46, em=None, col=WHITE):
    f = font(fn, sz); tw = int(D.textlength(txt, font=f)); es = int(sz * .92); pad = 24
    h = int(sz * 1.8); base = int(h * .66); w = tw + 2 * pad + (es + 26 if em else 0)
    im = Image.new("RGBA", (w, h), (0,)*4); sh = im.copy()
    ImageDraw.Draw(sh).text((pad + 2, base + 4), txt, font=f, fill=(30, 12, 24, 190), anchor="ls", stroke_width=4, stroke_fill=(30, 12, 24, 190))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(im).text((pad, base), txt, font=f, fill=col, anchor="ls", stroke_width=3, stroke_fill=DARK)
    if em:
        im.alpha_composite(emoji(em, es), (pad + tw + 12, base - es + int(sz * .1)))
    return im


def title(lines, fn, n):
    """n huruf pertama dah ditaip; setiap baris dijajar ikut lebar penuh supaya tak bergerak."""
    im = Image.new("RGBA", (W, 330), (0,)*4); y = 0
    for txt, sz, col, em in lines:
        k = min(max(n, 0), len(txt)); n -= len(txt)
        fw = cap(txt, fn, sz, em).width
        if k:
            im.alpha_composite(cap(txt[:k], fn, sz, em if k == len(txt) else None, col), ((W - fw) // 2, y))
        y += int(sz * 1.3)
    return im


# feedback sebenar: fail, crop, ayat yang di-highlight (piksel screenshot asal)
FB = {
 "puas":   ("8128", (30, 640, 1176, 1262), [(44, 780, 800, 836), (44, 838, 372, 894)]),
 "suka":   ("8128", (30, 1432, 1176, 1690), [(676, 1572, 1078, 1628), (44, 1630, 670, 1686)]),
 "sejuk24":("8129", (30, 765, 1176, 1500), [(882, 961, 1124, 1015), (44, 1015, 246, 1069)]),
 "star":   ("8130", (30, 840, 1176, 1625), [(44, 976, 524, 1030), (640, 1084, 1110, 1138), (44, 1138, 488, 1192)]),
 "ribbon": ("8131", (30, 785, 1176, 1625), [(44, 920, 760, 974)]),
 "sejuk":  ("8131", (30, 785, 1176, 1625), [(838, 974, 1140, 1028), (44, 1028, 420, 1082)]),
 "leak":   ("8132", (30, 785, 1176, 1570), [(44, 1080, 262, 1134)]),
 "straw":  ("8133", (30, 770, 1176, 1612), [(44, 1016, 900, 1070)]),
}


def card(key, width=760):
    fn, crop, marks = FB[key]
    c = Image.open(f"{S}dl/{fn}.png").convert("RGBA").crop(crop)
    hl = Image.new("RGBA", c.size, (0,)*4); d = ImageDraw.Draw(hl)
    for x0, y0, x1, y1 in marks:
        d.rounded_rectangle((x0 - crop[0] - 4, y0 - crop[1], x1 - crop[0], y1 - crop[1]), 8, fill=(255, 222, 60, 115))
    c = Image.alpha_composite(c, hl)
    c = c.resize((width, int(c.height * width / c.width)), Image.LANCZOS)
    m = Image.new("L", c.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, c.width - 1, c.height - 1), 28, fill=255); c.putalpha(m)
    out = Image.new("RGBA", (c.width + 60, c.height + 60), (0,)*4); sh = out.copy()
    ImageDraw.Draw(sh).rounded_rectangle((30, 38, 30 + c.width, 38 + c.height), 28, fill=(0, 0, 0, 120))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); out.alpha_composite(c, (30, 30))
    return out


def pic(i, h):
    """Tumbler dipotong keluar (pics/<no>.png) gaya sticker: tepi putih + bayang."""
    im = Image.open(f"{S}pics/{i}.png"); im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
    p = 26; out = Image.new("RGBA", (im.width + 2 * p, h + 2 * p), (0,)*4); m = Image.new("L", out.size, 0); m.paste(im.getchannel("A"), (p, p))
    edge = m.filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(1.2))
    sh = Image.new("RGBA", out.size, (30, 12, 24, 0)); sh.putalpha(edge.filter(ImageFilter.GaussianBlur(8)).point(lambda v: v * 6 // 10))
    out.alpha_composite(sh); w = Image.new("RGBA", out.size, (255, 255, 255, 0)); w.putalpha(edge); out.alpha_composite(w)
    out.alpha_composite(im, (p, p)); return out


def pics(P):
    for i, xc, s, e in P.get("pics", []):
        im = pic(i, P["pic_h"]); yield im, xc - im.width // 2, 1540 - im.height + 26, s, e


DISC = "*Harga tertakluk kepada promosi & boleh berubah bila-bila masa"
T24 = [("Holo Flask Tumbler", 70, WHITE, None), ("24h Tahan Sejuk", 54, ICE, "❄️"), ("12h Tahan Panas", 54, HOT, "🔥")]
TSP = [("Tumbler", 74, WHITE, None), ("Tahan Sejuk", 62, ICE, "❄️"), ("Tahan Panas", 62, HOT, "🔥")]
# caps: (teks, zon, y, mula, tamat, emoji, warna)   y=None -> baris atas kepala
PLANS = {
 "v1": dict(font="Fredoka", title=T24, title_t=(2.38, 5.3), title_y=290, top=440,
   cuts=[(0, 2.33), (37.55, 40.35), (54.3, 99)],
   fb=[("sejuk", 14.0, 17.4), ("puas", 21.9, 25.2), ("suka", 50.2, 52.6)],
   pics=[(8143, 108, 29.45, 32.2), (8150, 252, 29.7, 32.2), (8147, 396, 29.95, 32.2), (8144, 540, 30.2, 32.2), (8148, 684, 30.45, 32.2),
         (8146, 828, 30.7, 32.2), (8149, 972, 30.95, 32.2)], pic_h=440,
   caps=[
     ("Sejuk 24 jam", R, 620, 4.2, 8.9, "❄️", ICE), ("Panas 12 jam", R, 705, 5.6, 8.9, "🔥", HOT),
     ("Memang viral", R, 620, 10.1, 12.7, "✨"), ("Memang berkualiti", R, 705, 11.2, 12.7),
     ("Sejuk tahan lama", C, None, 13.1, 17.4, "❄️", ICE),
     ("Ada straw", R, 620, 17.5, 20.8, "🥤"), ("Ada pemegang", R, 705, 19.4, 20.8, "👌"),
     ("Design lawa-lawa", C, None, 21.1, 25.3, "🎀", PINK), ("Tak sampai RM30!", R, 640, 22.9, 25.3, None, YEL),
     ("Macam-macam design cantik", C, None, 29.4, 32.2, "🎀", PINK),
     ("Kenapa dah beli 2?", C, None, 32.3, 36.2, "🤔"), ("Sebab dia best!", R, 640, 33.5, 36.2, None, YEL),
     ("Senang nak bawa", C, None, 36.4, 44.5, "👜"), ("Bawa keluar", R, 620, 40.6, 44.5, "✅"), ("Pergi taman", R, 705, 41.8, 44.5, "✅"),
     ("Ada pemegang", R, 790, 43.4, 44.5, "✅"),
     ("Anak-anak minum pun senang", C, None, 45.2, 48.6, "👧"), ("Dah ada straw", R, 640, 47.0, 48.6, "🥤"),
     ("Approve sangat-sangat", C, None, 49.8, 52.5, "👍", YEL),
     ("Tekan beg kuning", C, None, 52.7, 54.3, "👇", YEL)]),
 "v2": dict(font="Poppins", title=T24, title_t=(1.75, 4.9), title_y=310, top=480,
   cuts=[(0, 1.7), (18.33, 20.7), (25.8, 27.27), (60.55, 99)],
   fb=[("straw", 16.6, 21.8), ("sejuk24", 30.0, 34.0), ("star", 48.7, 52.2)],
   pics=[(8143, 150, 12.9, 15.5), (8150, 410, 13.25, 15.5), (8147, 670, 13.6, 15.5), (8144, 930, 13.95, 15.5),
         (8150, 130, 52.95, 57.2), (8149, 335, 53.35, 57.2), (8146, 540, 53.85, 57.2), (8143, 745, 54.7, 57.2), (8147, 950, 55.1, 57.2)], pic_h=560,
   caps=[
     ("Bukan RM50", R, 660, 2.8, 8.4, "❌"), ("Bukan RM30", R, 745, 4.4, 8.4, "❌"),
     ("Tengok harga dekat beg kuning", C, None, 6.3, 10.5, "👇", YEL),
     ("Holo Flask Tumbler", C, None, 11.0, 12.6), ("Design semua lawa-lawa", C, None, 12.7, 15.5, "🎀", PINK),
     ("Ada straw", R, 660, 16.5, 21.2, "🥤"), ("Senang minum", R, 745, 17.4, 21.2),
     ("Ada pemegang", C, None, 21.3, 25.7, "👜"), ("Bawa keluar", R, 660, 22.9, 25.7, "✅"), ("Pergi taman", R, 745, 23.9, 25.7, "✅"),
     ("Sejuk 24 jam", R, 660, 29.0, 34.0, "❄️", ICE), ("Panas 12 jam", R, 745, 30.6, 34.0, "🔥", HOT),
     ("Best & berkualiti", C, None, 32.8, 35.2, "✨"),
     ("Tak calar", R, 640, 36.7, 41.5, "✅"), ("Tak luntur", R, 725, 38.7, 41.5, "✅"),
     ("Design 3D", C, 400, 42.7, 48.4, "✨", YEL), ("Corak timbul", R, 640, 45.3, 48.4),
     ("Macam-macam warna", C, 420, 48.7, 57.2, "🌈"),
     ("Pink", R, 640, 50.1, 57.2, "💗", PINK), ("Biru", R, 725, 51.0, 57.2, "💙", ICE), ("Putih", R, 810, 51.9, 57.2, "🤍"),
     ("Bunga", L, 640, 52.9, 57.2, "🌸"), ("Corak", L, 725, 53.8, 57.2, "✨"), ("Reben", L, 810, 54.7, 57.2, "🎀"),
     ("Check beg kuning", C, None, 57.6, 60.5, "👇", YEL)]),
 "v3": dict(font="Kalam-Bold", title=TSP, title_t=(.65, 3.6), title_y=310, top=480,
   cuts=[(0, .6), (6.55, 24.62), (31.2, 33.8), (50.2, 99)],
   fb=[("leak", 27.4, 31.1), ("straw", 37.2, 40.6), ("ribbon", 41.7, 45.0)],
   caps=[
     ("Husband bagi", R, 640, 2.6, 6.5, "🎁"), ("Wani beli sendiri", R, 725, 4.8, 6.5, "🛒"),
     ("Sebab tumbler ni best!", C, None, 24.7, 31.1, None, YEL),
     ("Tak leaking", R, 640, 26.1, 31.1, "✅"), ("Tak bocor", R, 725, 27.2, 31.1, "✅"), ("Ada pemegang", R, 810, 28.3, 31.1, "✅"),
     ("Senang bawa", R, 895, 29.6, 31.1, "✅"),
     ("Ada straw", C, None, 34.9, 39.5, "🥤"), ("Anak minum", R, 640, 36.0, 39.5, "👧"), ("Kita minum", R, 725, 36.8, 39.5, "👌"),
     ("Tak payah togok", R, 810, 38.3, 39.5),
     ("Design lawa-lawa", C, None, 41.2, 45.0, "🎀", PINK), ("Cantik-cantik", R, 640, 43.0, 45.0, "😍"),
     ("Bawah RM30!", C, None, 46.4, 48.1, "💸", YEL),
     ("Check beg kuning", C, None, 48.2, 50.2, "👇", YEL)]),
}
TYPE_DUR, FB_XY = 1.5, (60, 1010)


def out_t(P, t):
    return t - sum(max(0, min(t, b) - a) for a, b in P["cuts"])


SIDE_SZ, SIDE_M = 40, 80   # caption kiri/kanan: saiz & jarak dari tepi


def place(P, c):
    """Imej + kedudukan satu caption."""
    txt, z, y = c[:3]
    im = cap(txt, P["font"], 46 if z == C else SIDE_SZ, c[5] if len(c) > 5 else None, c[6] if len(c) > 6 else WHITE)
    x = SIDE_M - 24 if z == L else W - SIDE_M + 14 - im.width if z == R else (W - im.width) // 2
    return im, x, y if y is not None else P["top"]


def layers(P, t):
    fn = P["font"]; a, b = P["title_t"]
    if a <= t < b:
        yield title(P["title"], fn, int((t - a) / TYPE_DUR * sum(len(l[0]) for l in P["title"]))), 0, P["title_y"]
    for c in P["caps"]:
        if c[3] <= t < c[4]:
            yield place(P, c)
    for key, s, e in P["fb"]:
        if s <= t < e:
            yield card(key), FB_XY[0] - 30, FB_XY[1] - 30
    for im, x, y, s, e in pics(P):
        if s <= t < e: yield im, x, y
    d = cap(DISC, fn, 25); yield d, (W - d.width) // 2, 1590


def shot(vid, t):
    P = PLANS[vid]
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", f"{S}dl/{vid}.mov", "-frames:v", "1",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
    fr = Image.frombytes("RGB", (W, H), r.stdout).convert("RGBA")
    for im, x, y in layers(P, t):
        fr.alpha_composite(im, (x, y))
    ImageDraw.Draw(fr).text((20, 1860), f"{vid.upper()}  {out_t(P, t):.1f}s", fill=YEL, font=font("Poppins", 40), stroke_width=3, stroke_fill="black")
    return fr.convert("RGB").resize((540, 960), Image.LANCZOS)


def mock(vid):
    P = PLANS[vid]; a = P["title_t"][0]
    # satu frame setiap kumpulan: sejurus sebelum sesuatu caption/kad tamat
    ts = {a + .7, a + 1.9} | {round(c[4] - .15, 2) for c in P["caps"]} | {round((s + e) / 2, 2) for _, s, e in P["fb"]} | {round(p[2] + .3, 2) for p in P.get("pics", [])}
    keep = []
    for t in sorted(ts):
        if not keep or t - keep[-1] > .3: keep.append(t)
    with ThreadPoolExecutor(4) as ex: shots = list(ex.map(lambda t: shot(vid, t), keep))
    for p in range(0, len(shots), 8):
        g = shots[p:p + 8]; sheet = Image.new("RGB", (4 * 540, math.ceil(len(g) / 4) * 960), "white")
        for i, s in enumerate(g): sheet.paste(s, (i % 4 * 540, i // 4 * 960))
        sheet.save(f"{O}{vid}_mockup_{p//8+1}.jpg", quality=88)
    print(vid, "durasi akhir", round(out_t(P, 99), 1), "s;", len(shots), "frame")


def save_wav(path, y, sr=48000):
    w = wave.open(path, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((y * 32767).astype(np.int16).tobytes()); w.close()


def tring(path, sr=48000):  # sama dengan video Sabun Dobi Sakura
    t = np.arange(int(sr * 1.6)) / sr
    env = np.exp(-t * 3.2) * (1 - np.exp(-t * 400))
    s = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((2093, 1), (3136, .45), (4186, .3), (5274, .15)))
    s *= env * (1 + 0.25 * np.sin(2 * np.pi * 9 * t))
    save_wav(path, s / np.abs(s).max() * .5)


def ding(path, sr=48000):  # satu ketukan loceng, untuk feedback
    t = np.arange(int(sr * 1.1)) / sr
    s = sum(a * np.sin(2 * np.pi * 1318.5 * h * t) * np.exp(-t * (4 + 2 * h)) for h, a in ((1, 1), (2.76, .35), (5.4, .12)))
    s *= 1 - np.exp(-t * 500)
    save_wav(path, s / np.abs(s).max() * .5)


def render(vid):
    P = PLANS[vid]; T = O + vid + "/"; os.makedirs(T, exist_ok=True)
    tring(T + "tring.wav"); ding(T + "ding.wav")
    q = lambda t: round(t * 30) / 30
    cuts = [(q(a), q(b)) for a, b in P["cuts"]]
    keep = [(cuts[i][1], cuts[i + 1][0]) for i in range(len(cuts) - 1)]
    dur = sum(b - a for a, b in keep)
    args = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", f"{S}dl/{vid}.mov"]; fc = ["[0:v]fps=30,setsar=1[v0]"]
    n = 1; prev = "v0"

    def over(src_filters, x, y, a, b, rise):
        nonlocal n, prev
        ye = f"'{y}+24*max(0\\,1-(t-{a:.3f})/0.25)'" if rise else str(y)
        fc.append(f"[{n}:v]{src_filters},setpts=PTS+{a:.3f}/TB[o{n}]")
        fc.append(f"[{prev}][o{n}]overlay=x={x}:y={ye}:eof_action=pass:enable='between(t,{a:.3f},{b:.3f})'[v{n}]")
        prev = f"v{n}"; n += 1

    a, b = P["title_t"]; N = sum(len(l[0]) for l in P["title"])
    for k in range(1, N + 1): title(P["title"], P["font"], k).save(f"{T}t{k:03d}.png")
    args += ["-framerate", f"{N / TYPE_DUR:.4f}", "-start_number", "1", "-i", f"{T}t%03d.png"]
    over(f"fps=30,tpad=stop_mode=clone:stop_duration={b - a - TYPE_DUR:.2f},format=rgba,fade=t=out:st={b - a - .3:.2f}:d=0.3:alpha=1", 0, P["title_y"], a, b, False)
    items = [(*place(P, c), c[3], c[4]) for c in P["caps"]]
    items += [(card(k), FB_XY[0] - 30, FB_XY[1] - 30, s, e) for k, s, e in P["fb"]]
    items += list(pics(P))
    for i, (im, x, y, s, e) in enumerate(items):
        im.save(f"{T}i{i}.png"); d = e - s
        args += ["-loop", "1", "-framerate", "30", "-t", f"{d:.2f}", "-i", f"{T}i{i}.png"]
        over(f"format=rgba,fade=t=in:d=0.25:alpha=1,fade=t=out:st={d - .2:.2f}:d=0.2:alpha=1", x, y, s, e, True)
    d = cap(DISC, P["font"], 25); d.save(T + "disc.png")
    args += ["-i", T + "disc.png"]; fc.append(f"[{prev}][{n}:v]overlay=x={(W - d.width) // 2}:y=1590[vd]"); n += 1
    e = .01  # elak ralat pembundaran di sempadan frame
    fc.append("[vd]select='" + "+".join(f"gte(t,{a - e:.3f})*lt(t,{b - e:.3f})" for a, b in keep) + "',setpts=N/30/TB[vout]")
    # audio: potong dengan fade 15ms di setiap sambungan, kemudian campur bunyi pada masa akhir
    fc.append(f"[0:a]aresample=48000,asplit={len(keep)}" + "".join(f"[s{i}]" for i in range(len(keep))))
    for i, (a, b) in enumerate(keep):
        fc.append(f"[s{i}]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={b - a - .015:.4f}:d=0.015[k{i}]")
    fc.append("".join(f"[k{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=0:a=1[voice]")
    sfx = [("tring.wav", P["title_t"][0] + TYPE_DUR, .55)] + [("ding.wav", s, .5) for _, s, _ in P["fb"]]
    # satu "ding" lembut bila kumpulan gambar design mula keluar
    ps = [p[2] for p in P.get("pics", [])]; sfx += [("ding.wav", t, .35) for k, t in enumerate(ps) if k == 0 or t - ps[k - 1] > 3]
    for i, (f, t, vol) in enumerate(sfx):
        args += ["-i", T + f]; ms = int(out_t(P, t) * 1000)
        fc.append(f"[{n}:a]adelay={ms}:all=1,volume={vol}[x{i}]"); n += 1
    fc.append("[voice]" + "".join(f"[x{i}]" for i in range(len(sfx))) + f"amix=inputs={len(sfx) + 1}:duration=first:normalize=0,alimiter=limit=0.95:level=0[aout]")
    open(T + "fc.txt", "w").write(";\n".join(fc))
    rate = int(28e6 * 8 / dur / 1000 - 200)  # kekal bawah 30MB
    out = f"{O}Holo_Flask_{vid.upper()}.mp4"
    args += ["-filter_complex_script", T + "fc.txt", "-map", "[vout]", "-map", "[aout]", "-t", f"{dur:.3f}", "-c:v", "libx264", "-preset", "medium",
             "-crf", "20", "-maxrate", f"{rate}k", "-bufsize", f"{rate * 2}k", "-pix_fmt", "yuv420p", "-r", "30",
             "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
             "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart", out]
    subprocess.run(args, check=True); print(out, round(dur, 2))


if __name__ == "__main__":
    {"mock": mock, "render": render}[sys.argv[2]](sys.argv[1])
