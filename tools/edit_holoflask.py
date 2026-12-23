# Holo Flask Tumbler (Wani): 3 video. Tajuk typing + "tring" (sama tring() video sakura), caption tanpa kotak,
# pop-up feedback sebenar + "ding", disclaimer harga sepanjang video.
# Guna: WORK=<folder> python3 tools/edit_holoflask.py v1   -> out/v1_*.jpg (mockup still sahaja, belum ada render)
# WORK: dl/v1..v3.mov, dl/8128..8133.png, fonts/{Fredoka,Poppins,Kalam-Bold}.ttf
# Semua masa = masa raw. cuts = bahagian raw yang dibuang.
import os, sys, math, subprocess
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


DISC = "*Harga tertakluk kepada promosi & boleh berubah bila-bila masa"
T24 = [("Holo Flask Tumbler", 70, WHITE, None), ("24h Tahan Sejuk", 54, ICE, "❄️"), ("12h Tahan Panas", 54, HOT, "🔥")]
TSP = [("Tumbler", 74, WHITE, None), ("Tahan Sejuk", 62, ICE, "❄️"), ("Tahan Panas", 62, HOT, "🔥")]
# caps: (teks, zon, y, mula, tamat, emoji, warna)   y=None -> baris atas kepala
PLANS = {
 "v1": dict(font="Fredoka", title=T24, title_t=(1.25, 4.15), title_y=290, top=440,
   cuts=[(0, 1.2), (38.36, 40.35), (54.3, 99)],
   fb=[("sejuk", 14.0, 17.4), ("puas", 21.9, 25.2), ("suka", 50.2, 52.6)],
   caps=[
     ("Sejuk 24 jam", R, 620, 4.2, 8.9, "❄️", ICE), ("Panas 12 jam", R, 705, 5.6, 8.9, "🔥", HOT),
     ("Memang viral", R, 620, 10.1, 12.7, "✨"), ("Memang berkualiti", R, 705, 11.2, 12.7),
     ("Sejuk tahan lama", C, None, 13.1, 17.4, "❄️", ICE),
     ("Ada straw", R, 620, 17.5, 20.8, "🥤"), ("Ada pemegang", R, 705, 19.4, 20.8, "👌"),
     ("Design lawa-lawa", C, None, 21.1, 25.3, "🎀", PINK), ("Tak sampai RM30!", R, 640, 22.9, 25.3, None, YEL),
     ("Macam-macam design cantik", C, None, 29.4, 31.5, "🎀", PINK),
     ("Kenapa dah beli 2?", C, None, 32.3, 36.2, "🤔"), ("Sebab dia best!", R, 640, 33.5, 36.2, None, YEL),
     ("Senang nak bawa", C, None, 36.4, 44.5, "👜"), ("Bawa keluar", R, 620, 40.6, 44.5, "✅"), ("Pergi taman", R, 705, 41.8, 44.5, "✅"),
     ("Ada pemegang", R, 790, 43.4, 44.5, "✅"),
     ("Anak-anak minum pun senang", C, None, 45.2, 48.6, "👧"), ("Dah ada straw", R, 640, 47.0, 48.6, "🥤"),
     ("Approve sangat-sangat", C, None, 49.8, 52.5, "👍", YEL),
     ("Tekan beg kuning", C, None, 52.7, 54.3, "👇", YEL)]),
 "v2": dict(font="Poppins", title=T24, title_t=(1.75, 4.9), title_y=310, top=480,
   cuts=[(0, 1.7), (26.5, 27.25), (60.55, 99)],
   fb=[("straw", 17.4, 20.8), ("sejuk24", 30.0, 34.0), ("star", 48.7, 52.2)],
   caps=[
     ("Bukan RM50", R, 660, 2.8, 8.4, "❌"), ("Bukan RM30", R, 745, 4.4, 8.4, "❌"),
     ("Tengok harga dekat beg kuning", C, None, 6.3, 10.5, "👇", YEL),
     ("Holo Flask Tumbler", C, None, 11.0, 12.6), ("Design semua lawa-lawa", C, None, 12.7, 14.5, "🎀", PINK),
     ("Ada straw", R, 660, 16.5, 20.5, "🥤"), ("Senang minum", R, 745, 17.4, 20.5), ("Tak payah togok", C, None, 18.5, 20.5),
     ("Ada pemegang", C, None, 21.3, 25.7, "👜"), ("Bawa keluar", R, 660, 22.9, 25.7, "✅"), ("Pergi taman", R, 745, 23.9, 25.7, "✅"),
     ("Sejuk 24 jam", R, 660, 29.0, 34.0, "❄️", ICE), ("Panas 12 jam", R, 745, 30.6, 34.0, "🔥", HOT),
     ("Best & berkualiti", C, None, 32.8, 35.2, "✨"),
     ("Tak calar", R, 640, 36.7, 41.5, "✅"), ("Tak luntur", R, 725, 38.7, 41.5, "✅"),
     ("Design 3D", C, 400, 42.7, 48.4, "✨", YEL), ("Corak timbul", R, 640, 45.3, 48.4),
     ("Macam-macam warna", C, 420, 48.7, 55.8, "🌈"),
     ("Pink", R, 640, 50.1, 55.8, "💗", PINK), ("Biru", R, 725, 51.0, 55.8, "💙", ICE), ("Putih", R, 810, 51.9, 55.8, "🤍"),
     ("Bunga", L, 640, 52.9, 55.8, "🌸"), ("Reben", L, 725, 54.7, 55.8, "🎀"),
     ("Check beg kuning", C, None, 57.6, 60.5, "👇", YEL)]),
 "v3": dict(font="Kalam-Bold", title=TSP, title_t=(.65, 3.6), title_y=310, top=480,
   cuts=[(0, .6), (6.55, 24.62), (32.9, 33.78), (50.2, 99)],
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


def layers(P, t):
    fn = P["font"]; a, b = P["title_t"]
    if a <= t < b:
        yield title(P["title"], fn, int((t - a) / TYPE_DUR * sum(len(l[0]) for l in P["title"]))), 0, P["title_y"]
    for c in P["caps"]:
        txt, z, y, s, e = c[:5]
        if s <= t < e:
            im = cap(txt, fn, 46, c[5] if len(c) > 5 else None, c[6] if len(c) > 6 else WHITE)
            x = 6 if z == L else W + 6 - im.width if z == R else (W - im.width) // 2
            yield im, x, y if y is not None else P["top"]
    for key, s, e in P["fb"]:
        if s <= t < e:
            yield card(key), FB_XY[0] - 30, FB_XY[1] - 30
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
    ts = {a + .7, a + 1.9} | {round(c[4] - .15, 2) for c in P["caps"]} | {round((s + e) / 2, 2) for _, s, e in P["fb"]}
    keep = []
    for t in sorted(ts):
        if not keep or t - keep[-1] > .3: keep.append(t)
    with ThreadPoolExecutor(4) as ex: shots = list(ex.map(lambda t: shot(vid, t), keep))
    for p in range(0, len(shots), 8):
        g = shots[p:p + 8]; sheet = Image.new("RGB", (4 * 540, math.ceil(len(g) / 4) * 960), "white")
        for i, s in enumerate(g): sheet.paste(s, (i % 4 * 540, i // 4 * 960))
        sheet.save(f"{O}{vid}_mockup_{p//8+1}.jpg", quality=88)
    print(vid, "durasi akhir", round(out_t(P, 99), 1), "s;", len(shots), "frame")


if __name__ == "__main__":
    mock(sys.argv[1])
