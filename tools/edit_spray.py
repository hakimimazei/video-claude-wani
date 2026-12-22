# Edit video Spray Anti Hama (Kido BabyBed): caption Kalam, tajuk typing, B-roll, kad feedback.
# Guna: WORK=<folder kerja>/ python3 tools/edit_spray.py A   -> mockup still sahaja (tiada render)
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
 "A": dict(title=[("Spray Anti Hama", 74)], speed=1.17, top=430,
   keep=[(1.30, 20.84), (21.10, 31.40), (32.68, 42.60), (42.90, 44.45), (48.77, 61.15), (65.80, 69.00)],
   broll=[(5.0, 21.9, 22.85), (0.3, 22.85, 23.85), (15.0, 23.85, 24.65), (9.0, 24.65, 25.45)],
   fb=[("gatal", 56.9, 61.1)],
   caps=[("Bukan gigitan nyamuk", C, "top", 10.9, 12.4, "❌"),
     ("Hama", R, 640, 13.9, 15.9), ("Bed bug", R, 720, 14.9, 15.9),
     ("Berkesan", L, 640, 17.1, 20.8, "✅"), ("Selamat", L, 720, 18.0, 20.8, "✅"),
     ("Tilam", L, 640, 21.9, 25.45, "✅"), ("Selimut", L, 720, 22.85, 25.45, "✅"), ("Langsir", L, 800, 23.85, 25.45, "✅"), ("Bantal", L, 880, 24.65, 25.45, "✅"),
     ("Natural ingredients", C, "top", 26.6, 31.4, "🌿"), ("Tiada alkohol", R, 640, 29.4, 31.4), ("Tiada pewangi", R, 720, 30.3, 31.4),
     ("Bau herba", R, 640, 33.8, 36.0, "🌿"), ("Bau pudina", R, 720, 35.0, 36.0, "🍃"),
     ("Bersihkan tempat tidur", C, "top", 37.8, 39.6), ("Bagi kesegaran", R, 640, 41.1, 44.45), ("Tidur lebih lena", R, 720, 42.95, 44.45),
     ("Kulit anak sensitif", C, "top", 51.2, 52.9),
     ("Tengok beg kuning", C, "top", 67.4, 69.0, "👇")]),
 "B": dict(title=[("Dustmite", 74), ("Bed Bug Spray", 60)], title_y=310, speed=1.17, top=430,
   keep=[(1.90, 31.45), (43.04, 48.15), (54.24, 61.05), (71.49, 86.90)],
   broll=[(21.5, 43.6, 45.5), (9.5, 58.9, 61.05)],
   fb=[("berbaloi", 80.7, 84.4)],
   caps=[("Bed bug", R, 640, 8.8, 10.9), ("Hama", R, 720, 10.0, 10.9),
     ("Asyik menggaru", R, 640, 12.6, 20.2), ("Menangis", R, 720, 14.5, 20.2), ("Tidur tak lena", R, 800, 15.9, 20.2), ("Badan merah-merah", C, "top", 18.2, 20.2),
     ("Bukan gigitan nyamuk", C, "top", 20.6, 22.1, "❌"),
     ("Hama dekat tilam", C, "top", 24.0, 26.7),
     ("Racun serangga biasa", C, "top", 27.4, 31.4, "❌"),
     ("Natural ingredients", C, "top", 46.5, 57.9, "🌿"), ("Tiada alkohol", R, 640, 54.3, 57.9), ("Tiada pewangi", R, 720, 55.7, 57.9),
     ("Selamat untuk tempat tidur baby", C, "top", 58.3, 61.05),
     ("Selalu menggaru", R, 640, 72.9, 75.9), ("Tidur tak lena", R, 720, 74.4, 75.9),
     ("Mungkin sebab hama", C, "top", 76.0, 80.1),
     ("Check harga di beg kuning", C, "top", 84.5, 86.9, "👇"), (DISC, C, 1500, 80.7, 86.9, None, 30)]),
 "C": dict(title=[("Spray Anti Hama", 74)], speed=1.17, top=430,
   keep=[(1.28, 4.85), (11.55, 37.55), (40.60, 53.45), (54.88, 60.05), (66.55, 76.40)],
   broll=[(9.5, 50.1, 51.0), (15.0, 51.0, 51.6), (5.0, 51.6, 52.4), (0.3, 52.4, 53.45)],
   fb=[("kuman", 56.0, 60.05)],
   caps=[("Asyik gatal-gatal", C, "top", 12.0, 13.2),
     ("Tempat tidur bersih?", C, "top", 15.5, 17.8, "🤔"),
     ("Nampak bersih", R, 640, 18.0, 21.2), ("Banyak hama", R, 720, 19.7, 21.2),
     ("Merah-merah", R, 640, 24.9, 26.95), ("Gatal-gatal", R, 720, 26.1, 26.95),
     ("Bukan gigitan nyamuk", C, "top", 27.4, 29.3, "❌"),
     ("Bed bug spray", C, "top", 36.2, 37.55, "✨"),
     ("Hapuskan:", C, "top", 41.9, 47.4), ("Hama", L, 640, 42.6, 47.4, "✅"), ("Serangga", L, 720, 45.5, 47.4, "✅"), ("Bakteria", L, 800, 46.3, 47.4, "✅"),
     ("Senang je, spray!", C, "top", 48.4, 50.0),
     ("Bantal", L, 640, 50.1, 53.45, "✅"), ("Langsir", L, 720, 51.0, 53.45, "✅"), ("Tempat tidur", L, 800, 51.6, 53.45, "✅"), ("Selimut", L, 880, 52.4, 53.45, "✅"),
     ("Bahan semula jadi", C, "top", 68.2, 72.75, "🌿"), ("Selamat", R, 640, 69.1, 72.75, "✅"), ("Tiada alkohol", R, 720, 70.6, 72.75), ("Tiada pewangi", R, 800, 71.5, 72.75),
     ("Tengok beg kuning", C, "top", 74.6, 76.4, "👇")]),
}
RX = 725  # senarai kanan, jajar kiri
TITLE_Y, TITLE_T0, TYPE_DUR, TITLE_END = 390, 0.15, 1.5, 3.0

def out(P, t):
    acc = 0
    for a, b in P["keep"]:
        if t < a: break
        acc += min(t, b) - a
    return acc / P["speed"]

def raw(P, o):
    o *= P["speed"]
    for a, b in P["keep"]:
        if o < b - a: return a + o
        o -= b - a
    return b - .05

def shot(vid, t):
    """Satu frame siap pada masa raw t."""
    P = PLANS[vid]; src, st, vf = RAW + vid + ".mov", t, "hflip,"   # raw selfie mirror -> flip supaya label boleh baca
    for cs, a, b in P["broll"]:
        if a <= t < b: src, st, vf = RAW + "D.mov", cs + (t - a), ""
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{st:.3f}", "-i", src, "-frames:v", "1", "-vf",
        vf + f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
    fr = Image.frombytes("RGB", (W, H), r.stdout).convert("RGBA"); o = out(P, t)
    if TITLE_T0 <= o < TITLE_END:
        tot = sum(len(x) for x, _ in P["title"])
        fr.alpha_composite(title_frame(P["title"], min(tot, int((o - TITLE_T0) / TYPE_DUR * tot))), (0, P.get("title_y", TITLE_Y)))
    for c in P["caps"]:
        txt, z, y, a, b = c[:5]
        if a <= t < b:
            im = cap(txt, c[6] if len(c) > 6 else 46, c[5] if len(c) > 5 else None)
            fr.alpha_composite(im, (16 if z == L else RX - 24 if z == R else (W - im.width) // 2, P["top"] if y == "top" else y))
    for k, a, b in P["fb"]:
        if a <= t < b: im = FB[k](); fr.alpha_composite(im, ((W - im.width) // 2, 1120))
    return fr.convert("RGB"), o

if __name__ == "__main__":
    vid = sys.argv[1]; P = PLANS[vid]; end = out(P, 1e9)
    assert end < 50, end
    for c in P["caps"]:
        assert out(P, c[3]) >= TITLE_END, ("bertindih tajuk", c)
        assert any(a <= c[3] < b for a, b in P["keep"]), ("dalam cut", c)
    ts = {raw(P, x) for x in (0.8, 2.2)} | {b - .08 for _, _, _, _, b in (c[:5] for c in P["caps"])} | {(a + b) / 2 for _, a, b in P["fb"] + P["broll"]}
    ts = sorted(ts); ts = [t for i, t in enumerate(ts) if i == 0 or t - ts[i - 1] > .25]
    f = ImageFont.truetype(KALAM, 30); cols = 5; rows = math.ceil(len(ts) / cols)
    sheet = Image.new("RGB", (cols * 432, rows * 818), "white")
    for i, t in enumerate(ts):
        fr, o = shot(vid, t); x, y = i % cols * 432, i // cols * 818
        sheet.paste(fr.resize((432, 768), Image.LANCZOS), (x, y + 50))
        ImageDraw.Draw(sheet).text((x + 12, y + 6), f"{o:.1f}s", font=f, fill="black")
    sheet.save(O + f"mockup_{vid}.jpg", quality=88); print(vid, f"{end:.1f}s", len(ts))
