# Edit review Rak Bertingkat Kukuh (4 video). Guna: WORK=<folder> python3 tools/edit_rak.py mock
# Semua masa = masa asal raw. "keep" = bahagian yang dikekalkan (jumlah bawah 40s).
import os, sys, math, subprocess, wave
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = os.environ.get("WORK", "./work/").rstrip("/") + "/"
O = S + "out/"; os.makedirs(O, exist_ok=True)
FONT = S + "fonts/Fredoka.ttf"
EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
D = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
W, H = 1080, 1920
WHITE, YEL = (255, 255, 255), (255, 220, 90)
TITLE = "Rak Bertingkat Kukuh"
T0, TYPE, TEND = 0.15, 1.5, 2.9   # tajuk (masa output)

def cap(txt, em=None, col=WHITE, sz=50):
    """Tiada kotak: tulisan + outline nipis + bayang lembut."""
    f = ImageFont.truetype(FONT, sz); tw = int(D.textlength(txt, font=f)); es = int(sz * .9); p = 24
    w, h = tw + 2 * p + (es + 12 if em else 0), int(sz * 1.8)
    im = Image.new("RGBA", (w, h)); sh = Image.new("RGBA", (w, h))
    ImageDraw.Draw(sh).text((p + 2, h // 2 + 4), txt, font=f, fill=(20, 15, 20, 210), anchor="lm", stroke_width=5, stroke_fill=(20, 15, 20, 210))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(im).text((p, h // 2), txt, font=f, fill=col, anchor="lm", stroke_width=2, stroke_fill=(50, 35, 45))
    if em:
        e = Image.new("RGBA", (160, 160)); ImageDraw.Draw(e).text((0, 0), em, font=EMO, embedded_color=True)
        e = e.crop(e.getbbox()); e = e.resize((es, int(es * e.height / e.width)), Image.LANCZOS)
        im.alpha_composite(e, (p + tw + 12, (h - e.height) // 2))
    return im

def title(n):
    full = cap(TITLE, sz=82); im = Image.new("RGBA", full.size)
    if n: im.alpha_composite(cap(TITLE[:n], sz=82))
    return im

def card(path, crop, blur=(), marks=(), width=820):
    """Crop review sebenar daripada screenshot. Avatar dikaburkan."""
    c = Image.open(S + "raw/" + path).convert("RGB")
    for b in blur: c.paste(c.crop(b).filter(ImageFilter.GaussianBlur(14)), b[:2])
    c = c.convert("RGBA"); hl = Image.new("RGBA", c.size)
    for m in marks: ImageDraw.Draw(hl).rounded_rectangle(m, 8, fill=(255, 222, 60, 110))
    c = Image.alpha_composite(c, hl).crop(crop)
    c = c.resize((width, int(c.height * width / c.width)), Image.LANCZOS)
    m = Image.new("L", c.size); ImageDraw.Draw(m).rounded_rectangle((0, 0, c.width - 1, c.height - 1), 30, fill=255); c.putalpha(m)
    out = Image.new("RGBA", (c.width + 60, c.height + 60)); 
    ImageDraw.Draw(out).rounded_rectangle((30, 38, 30 + c.width, 38 + c.height), 30, fill=(0, 0, 0, 110))
    out = out.filter(ImageFilter.GaussianBlur(14)); out.alpha_composite(c, (30, 30)); return out

FB = {
 "goyang": lambda: card("fb1.png", (24, 460, 1182, 1212), marks=[(220, 604, 612, 662)]),
 "mantap": lambda: card("fb2.png", (24, 488, 1182, 1192), blur=[(44, 522, 124, 604)], marks=[(308, 638, 906, 696), (886, 692, 1034, 750), (44, 746, 178, 804)]),
 "kukuh": lambda: card("fb2.png", (24, 1338, 1182, 1852), marks=[(464, 1537, 1152, 1595)]),
}
# caption: (teks, slot, mula, tamat, emoji, kuning?)
PLANS = {
 "v1": dict(keep=[(2.05, 27.12), (33.42, 45.35)], y=1130, ty=400, fb=[("mantap", 39.0, 42.05, 1090)], caps=[
   ("Paling besar", 0, 4.2, 7.05), ("Tak sampai RM200", 1, 5.7, 7.05, "😍", 1),
   ("Paling kecil", 0, 7.5, 10.4), ("Tak sampai RM50", 1, 9.0, 10.4, "😱", 1),
   ("Dah guna 2 tahun", 0, 12.4, 16.15, "✅"), ("Memang kukuh", 1, 13.3, 16.15, "✅"), ("Berdiri teguh", 2, 14.6, 16.15, "✅"),
   ("Bukan satu", 0, 17.1, 19.1), ("Tapi ada TIGA!", 1, 17.9, 19.1, None, 1),
   ("Rak pertama", 0, 19.2, 22.3, "☝️"), ("Rak kedua", 1, 20.2, 22.3, "✌️"), ("Rak ketiga", 2, 21.2, 22.3, "🤩"),
   ("Banyak gila barang", 0, 22.5, 27.1, "📦"), ("Still maintain kukuh", 1, 24.9, 27.1, "💪", 1),
   ("Harga murah", 0, 33.5, 38.7, "✅"), ("Senang pasang", 1, 34.7, 38.7, "✅"), ("Anti karat", 2, 36.1, 38.7, "✅"),
   ("Check beg kuning", 0, 44.0, 45.35, "👇", 1)]),
 "v2": dict(keep=[(.55, 4.77), (10.62, 50.6)], y=880, ty=560, fb=[("kukuh", 23.1, 27.65, 1060)], caps=[
   ("Bukan satu", 0, .65, 4.85), ("Bukan dua", 1, 2.2, 4.85), ("Tapi TIGA!", 2, 3.3, 4.77, "🤩", 1),
   ("Beli 2 tahun lepas", 0, 11.3, 15.05), ("Masih berdiri teguh", 1, 12.9, 15.05, "💪", 1),
   ("Banyak pilihan saiz", 0, 16.1, 17.15, "✅"),
   ("Paling kecil", 0, 17.2, 19.95), ("Tak sampai RM50", 1, 18.6, 19.95, "😱", 1),
   ("Paling besar", 0, 20.2, 22.95), ("Tak sampai RM200", 1, 21.7, 22.95, "😍", 1),
   ("Tahan lasak", 0, 26.0, 27.65, "✅"), ("Memang kukuh", 1, 27.0, 27.65, "✅"),
   ("Harga tak masuk akal", 0, 28.4, 30.2, "😱", 1), ("Rumah dah bersepah?", 0, 35.6, 38.3, "😵"),
   ("3 layer", 0, 40.3, 43.6), ("4 layer", 1, 41.75, 43.6), ("5 layer", 2, 42.0, 43.6), ("6 layer", 3, 42.4, 43.6),
   ("Kurus", 0, 43.8, 45.85, "✅"), ("Lebar", 1, 44.6, 45.85, "✅"), ("Semua ada!", 2, 45.1, 45.85, None, 1),
   ("Check beg kuning", 0, 46.1, 50.6, "👇", 1), ("Dapat harga berapa?", 1, 47.3, 50.6, "👀")]),
 "v3": dict(keep=[(1.25, 23.4), (32.3, 36.85), (42.75, 50.8), (53.98, 65.7)], y=1130, ty=500, fb=[("goyang", 19.4, 23.35, 1090)], caps=[
   ("Kukuh", 0, 3.9, 5.95, "✅"), ("Tahan lasak", 1, 4.8, 5.95, "✅"), ("Banyak saiz", 0, 8.9, 9.95, "😍"),
   ("4 layer", 0, 10.3, 13.9, "✅"), ("5 layer", 1, 11.3, 13.9, "✅"), ("3 layer", 2, 12.5, 13.9, "✅"),
   ("Lebar", 0, 14.3, 17.4, "✅"), ("Kurus", 1, 15.5, 17.4, "✅"), ("Semua ada!", 2, 16.4, 17.4, None, 1),
   ("Yang penting, kukuh", 0, 18.0, 19.35, "💪", 1),
   ("Harga tak mahal", 0, 33.0, 36.6, "✅"), ("Kualiti", 1, 34.7, 36.6, "👍"),
   ("Bukan 1 rak", 0, 43.3, 46.75), ("Dah ada 3 rak!", 1, 45.1, 46.75, "🤩", 1),
   ("Rak pertama", 0, 47.5, 50.72, "☝️"), ("Rak kedua", 1, 49.1, 50.72, "✌️"), ("Rak ketiga", 2, 50.0, 50.72, "🤩"),
   ("Tengah cari rak?", 2, 55.2, 56.35), ("Kukuh", 2, 56.6, 60.1, "✅"), ("Tahan lasak", 3, 57.5, 60.1, "✅"), ("Harga tak mahal", 4, 58.6, 60.1, "✅"),
   ("Check beg kuning", 2, 60.5, 65.7, "👇", 1), ("Dapat harga berapa?", 3, 62.2, 65.7, "👀")]),
 "v4": dict(keep=[(1.55, 17.25), (21.1, 29.72), (38.05, 45.9), (55.65, 66.25), (68.5, 72.6)], y=1130, ty=440,
   fb=[("goyang", 13.9, 17.2, 1090), ("mantap", 55.8, 59.8, 1090)], caps=[
   ("Kukuh", 0, 3.7, 6.6, "✅"), ("Tahan lasak", 1, 4.4, 6.6, "✅"),
   ("Dah guna 2 tahun", 0, 7.4, 11.5, "✅"), ("Siap dah pindah rumah", 1, 9.5, 11.5, "🏠"), ("Perak ke Pahang", 0, 11.7, 13.8, "🚚", 1),
   ("Banyak pilihan saiz", 0, 23.9, 25.65, "😍"),
   ("3 layer", 0, 25.9, 29.7), ("4 layer", 1, 27.0, 29.7), ("5 layer", 2, 28.0, 29.7), ("6 layer", 3, 28.4, 29.7),
   ("Paling kecil", 0, 38.7, 41.6), ("Tak sampai RM50", 1, 40.4, 41.6, "😱", 1),
   ("Paling besar", 0, 42.2, 45.9), ("Tak sampai RM200", 1, 43.9, 45.9, "😍", 1),
   ("Tengah cari rak?", 0, 60.6, 61.58), ("Berkualiti", 0, 61.8, 63.45, "✅"), ("Kukuh", 1, 62.8, 63.45, "✅"),
   ("Check beg kuning", 0, 63.7, 66.25, "👇", 1), ("Dapat harga berapa?", 1, 65.0, 66.25, "👀"), ("Harga tak masuk akal", 0, 68.8, 72.6, "😱", 1)]),
}
def out_t(P, t):
    o = 0
    for a, b in P["keep"]:
        if t < a: return o
        if t <= b: return o + t - a
        o += b - a
    return o

def compose(v, t):
    P = PLANS[v]
    r = subprocess.run(["ffmpeg", "-v", "error", "-threads", "1", "-ss", f"{t:.3f}", "-i", S + f"raw/{v}.mov", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
    fr = Image.frombytes("RGB", (W, H), r.stdout).convert("RGBA"); o = out_t(P, t)
    if T0 <= o < TEND:
        im = title(min(len(TITLE), int((o - T0) / TYPE * len(TITLE)))); fr.alpha_composite(im, ((W - im.width) // 2, P["ty"]))
    for c in P["caps"]:
        txt, slot, a, b, em, y = (*c, None, 0)[:6] if len(c) < 6 else c
        if a <= t < b:
            im = cap(txt, em, YEL if y else WHITE); fr.alpha_composite(im, ((W - im.width) // 2, P["y"] + slot * 82))
    for k, a, b, y in P["fb"]:
        if a <= t < b: im = FB[k](); fr.alpha_composite(im, ((W - im.width) // 2, y))
    ImageDraw.Draw(fr).text((24, 24), f"{o:.1f}s", fill=(255, 255, 255), font=ImageFont.truetype(FONT, 46), stroke_width=4, stroke_fill="black")
    return fr.convert("RGB").resize((540, 960), Image.LANCZOS)

def bell(path, dur, decay, shimmer, fs):
    """fs/decay/shimmer tring = sama dengan video Sabun Dobi Sakura."""
    sr = 48000; t = np.arange(int(sr * dur)) / sr
    s = sum(a * np.sin(2 * np.pi * f * t) for f, a in fs) * np.exp(-t * decay) * (1 - np.exp(-t * 400)) * (1 + shimmer * np.sin(2 * np.pi * 9 * t))
    w = wave.open(path, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((s / abs(s).max() * .5 * 32767).astype(np.int16).tobytes()); w.close()

if __name__ == "__main__":
    bell(O + "tring_intro.wav", 1.6, 3.2, .25, ((2093, 1), (3136, .45), (4186, .3), (5274, .15)))
    bell(O + "ding_feedback.wav", 1.0, 5, 0, ((1568, 1), (3136, .35), (4704, .12)))
    for v, P in PLANS.items():
        print(v, "durasi %.1fs" % sum(b - a for a, b in P["keep"]))
        for c in P["caps"] + [(f[0], 0, f[1], f[2]) for f in P["fb"]]:
            if out_t(P, c[3]) - out_t(P, c[2]) < .5: print("  terlalu pendek:", c[0])
        # satu frame untuk setiap keadaan penuh (sebelum caption tamat) + tajuk
        s = P["keep"][0][0]; ts = {s + .9, s + 2.2}
        ends = {c[3] for c in P["caps"]} | {f[2] for f in P["fb"]}
        ts |= {round(e - .2, 2) for e in ends}
        with ThreadPoolExecutor(4) as ex: fr = list(ex.map(lambda t: compose(v, t), sorted(ts)))
        n = 5; sh = Image.new("RGB", (n * 540, math.ceil(len(fr) / n) * 960), "white")
        for i, f in enumerate(fr): sh.paste(f, (i % n * 540, i // n * 960))
        sh.save(O + f"mockup_{v}.jpg", quality=86)
