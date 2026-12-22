# Cadar 3D (2 video): pelan caption/design/feedback + mockup still.
# Guna: WORK=<folder ada raw/> python3 tools/edit_cadar.py v1|v2
# Masa dalam PLANS = masa RAW. "cuts" = bahagian yang dibuang; label mockup guna masa selepas cut.
# Bunyi tring: sama macam tring() dalam tools/edit_sabun.py (branch claude/affectionate-fermat-mmbzkc).
import os, sys, math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = os.environ["WORK"].rstrip("/") + "/"
O = S + "out/"; os.makedirs(O, exist_ok=True)
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../fonts/Fredoka.ttf")
EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
D = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
W, H = 1080, 1920
NAVY, WHITE, YEL = (38, 42, 66), (255, 255, 255), (255, 222, 120)

def font(sz, w=600):
    f = ImageFont.truetype(FONT, sz)
    f.set_variation_by_axes([w if a["maximum"] > 200 and a["minimum"] >= 300 else 100 for a in f.get_variation_axes()])
    return f

def emoji(ch, size):
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), ch, font=EMO, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)

def cap(txt, sz=52, em=None, col=WHITE):
    f = font(sz); tw = int(D.textlength(txt, font=f)); es = int(sz * .95); pad = 24
    w, h = tw + 2 * pad + (es + 16 if em else 0), int(sz * 1.8)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); sh = im.copy(); st = max(3, round(sz * .1))
    ImageDraw.Draw(sh).text((pad, h / 2 + 5), txt, font=f, fill=(20, 22, 40, 150), anchor="lm", stroke_width=st, stroke_fill=(20, 22, 40, 150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(im).text((pad, h / 2), txt, font=f, fill=col, anchor="lm", stroke_width=st, stroke_fill=NAVY)
    if em:
        e = emoji(em, es); x, y = pad + tw + 14, (h - e.height) // 2
        m = Image.new("L", im.size, 0); m.paste(e.getchannel("A"), (x, y)); m = m.filter(ImageFilter.MaxFilter(2 * st + 1))
        im.paste(NAVY + (255,), (0, 0), m); im.alpha_composite(e, (x, y))  # outline sama macam tulisan
    return im

def card(c, width, r=28, border=0, rot=0):
    c = c.convert("RGBA"); c = c.resize((width, int(c.height * width / c.width)), Image.LANCZOS)
    w, h = c.width + 2 * border, c.height + 2 * border
    b = Image.new("RGBA", (w, h), (255, 255, 255, 255)); b.paste(c, (border, border))
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); b.putalpha(m)
    out = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0)); sh = out.copy()
    ImageDraw.Draw(sh).rounded_rectangle((30, 40, 30 + w, 40 + h), r, fill=(0, 0, 0, 120))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); out.alpha_composite(b, (30, 30))
    return out.rotate(rot, Image.BICUBIC, expand=True) if rot else out

def shot(n): return Image.open(f"{S}raw/IMG_{n}.PNG").convert("RGB")
def design(n, width=520, rot=0): return card(shot(n).crop((0, 726, 1206, 1912)), width, 34, 12, rot)
def feedback(n, crop, marks, width=800):
    c = shot(n).crop(crop).convert("RGBA"); hl = Image.new("RGBA", c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(hl)
    for a, b, x, y in marks: d.rounded_rectangle((a - crop[0], b - crop[1], x - crop[0], y - crop[1]), 8, fill=(255, 222, 60, 120))
    return card(Image.alpha_composite(c, hl), width, 28, 10)

IMG = {
 "bunga": lambda: design(8090, rot=2), "teddy": lambda: design(8089, rot=-2),
 "tom": lambda: design(8088, rot=2), "minion": lambda: design(8086, rot=-2), "awan": lambda: design(8087, rot=2),
 "minion_s": lambda: design(8086, 400, 4), "tom_s": lambda: design(8088, 400, -4), "awan_s": lambda: design(8087, 460, 2),
 "getah": lambda: card(shot(8092).crop((610, 1325, 1040, 1775)), 380, 34, 12, 2),
 "fbN": lambda: feedback(8093, (20, 424, 1186, 1268), [(320, 722, 1112, 778), (44, 778, 204, 832)]),
 "fbS": lambda: feedback(8094, (20, 744, 1186, 1590), [(506, 1042, 1108, 1098), (44, 1098, 414, 1152)]),
 "fbY": lambda: feedback(8095, (20, 890, 1186, 1622), [(44, 1024, 682, 1078)]),
}
L, C = 70, "C"
DISC = "*Harga tertakluk kepada perubahan semasa"
# caps: (teks, x, y, mula, tamat, emoji) ; imgs: (nama, x, y, mula, tamat, bunyi)
PLANS = {
 "v1": dict(src="IMG_1071.MOV", end=63.75, cuts=[(41.25, 44.2), (46.62, 49.55), (59.25, 60.05)],
  caps=[
   ("Cantik untuk anak", C, 600, 3.3, 5.8, "🧸"), ("Design 3D", C, 690, 4.14, 5.8, "✨"),
   ("Nampak timbul je", C, 640, 7.76, 9.7, "😍"),
   ("Tengok kat beg kuning", C, 640, 9.9, 11.7, "👇"),
   ("Berkualiti", L, 600, 13.4, 18.4, "✨"), ("Tebal sedang-sedang", L, 690, 14.5, 18.4, "👌"),
   ("Tak nipis", L, 780, 16.54, 18.4, "✅"), ("Tak jarang", L, 870, 17.48, 18.4, "✅"),
   ("Getah keliling", C, 600, 19.14, 22.2, "✅"),
   ("Anak tidur buas pun okay", C, 600, 22.25, 25.2, "😴"), ("Tak terlondeh", C, 690, 22.62, 25.2, "✅"),
   ("Material berkualiti", C, 1150, 28.3, 31.4, "✨"), ("Tak jarang langsung", C, 1240, 30.22, 31.4, "✅"),
   ("Banyak design cantik", C, 560, 32.88, 34.9, "😍"),
   ("Design bunga", L, 520, 34.96, 41.25, "🌷"), ("Design teddy bear", L, 605, 37.34, 41.25, "🧸"),
   ("Design superhero", L, 690, 39.4, 41.25, "🦸"),
   ("Macam-macam design ada", C, 560, 44.25, 46.6, "🤩"),
   ("Cantik", C, 600, 51.5, 54.9, "😍"), ("Berkualiti", C, 690, 52.34, 54.9, "✨"),
   ("Harga tak mahal sangat", C, 780, 53.44, 54.9, "💸"),
   ("Check beg kuning", C, 640, 55.1, 57.9, "👇"), ("Korang dapat harga berapa?", C, 730, 56.2, 57.9, "👀"),
   ("Saiz single", C, 640, 60.9, 63.75, "🛏️"), ("Design bear", C, 730, 62.24, 63.75, "🧸")],
  disc=[(26.6, 31.4), (53.44, 57.9)],
  imgs=[("getah", C, 760, 19.54, 22.2, "ding"), ("fbN", C, 520, 26.6, 31.4, "DING"),
   ("bunga", C, 800, 35.38, 37.8, "ding"), ("teddy", C, 800, 37.92, 39.35, "ding"),
   ("minion_s", 60, 700, 44.3, 46.6, "ding"), ("tom_s", 540, 760, 44.9, 46.6, "ding"), ("awan_s", 270, 1080, 45.5, 46.6, "ding")]),
 "v2": dict(src="IMG_1072.MOV", end=46.75, cuts=[],
  caps=[
   ("Bear nampak timbul", C, 640, 3.2, 5.1, "🧸"), ("Cadar 3D", C, 640, 5.86, 8.2, "✨"),
   ("Bunga", L, 520, 8.88, 13.1, "🌷"), ("Teddy bear", L, 605, 9.84, 13.1, "🧸"),
   ("Superhero", 600, 520, 10.76, 13.1, "🦸"), ("Kartun", 600, 605, 11.9, 13.1, "🤩"),
   ("Semua nampak timbul", C, 1150, 13.28, 16.5, "😍"),
   ("Yang paling best kain dia", C, 560, 16.92, 21.0, "🤍"), ("Tak tebal sangat", C, 650, 18.24, 21.0, "✅"),
   ("Tak nipis sangat", C, 740, 19.32, 21.0, "✅"), ("Sedang-sedang je", C, 830, 20.18, 21.0, "👌"),
   ("Tidur malam tak panas", C, 1090, 21.46, 23.4, "🌙"),
   ("Getah keliling", C, 600, 23.8, 26.0, "✅"),
   ("Tidur buas pun okay", C, 600, 26.1, 28.95, "😴"), ("Tak terlondeh", C, 690, 27.5, 28.95, "✅"),
   ("Tak payah pasang hari-hari", C, 640, 29.12, 31.2, "🙌"),
   ("Saiz Single", C, 560, 32.18, 35.5, "🛏️"), ("1 cadar", C, 650, 33.22, 35.5, "✅"), ("1 sarung bantal", C, 740, 34.32, 35.5, "✅"),
   ("Saiz Queen", C, 560, 37.6, 41.1, "👑"), ("1 cadar", C, 650, 38.92, 41.1, "✅"), ("4 sarung bantal", C, 740, 39.88, 41.1, "✅"),
   ("Check beg kuning", C, 560, 42.8, 46.75, "👇"), ("Semua design lawa-lawa", C, 650, 44.96, 46.75, "😍")],
  disc=[],
  imgs=[("bunga", C, 720, 8.88, 9.8, "ding"), ("teddy", C, 720, 9.84, 10.72, "ding"), ("tom", C, 720, 11.9, 12.5, "ding"),
   ("minion", C, 720, 12.5, 13.1, "ding"), ("fbS", C, 520, 13.28, 16.5, "DING"), ("fbY", C, 520, 21.1, 23.4, "DING"),
   ("getah", C, 760, 23.9, 26.0, "ding"), ("awan", C, 800, 44.96, 46.75, "ding")]),
}
T0, TYPE, TEND = .15, 1.7, 3.1
T1, T2 = "Cadar 3D", "Banyak design menarikuu ~"

def out_t(P, t): return t - sum(min(t, b) - a for a, b in P["cuts"] if t > a)
def paste(fr, im, x, y): fr.alpha_composite(im, ((W - im.width) // 2 if x == C else x, y))

def mock(vid):
    P = PLANS[vid]; caps, imgs = P["caps"], P["imgs"]
    ends = sorted({round(c[4], 2) for c in caps} | {round(i[4], 2) for i in imgs})
    ts = [.75, 2.6] + [round(e - .08, 2) for e in ends]
    fs = font(26, 500); shots = []
    for t in ts:
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t}", "-i", S + "raw/" + P["src"], "-frames:v", "1", "-vf", f"scale={W}:{H}",
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
        fr = Image.frombytes("RGB", (W, H), r.stdout).convert("RGBA"); snd = ""
        if t < TEND:
            n = min(len(T1 + T2), int((t - T0) / TYPE * len(T1 + T2))); a, b = T1[:n], T2[:max(0, n - len(T1))]
            for full, s, sz, y, col in ((T1, a, 92, 560, WHITE), (T2, b, 56, 700, YEL)):
                if s: fr.alpha_composite(cap(s, sz, col=col), ((W - cap(full, sz).width) // 2, y))
            snd = "typing..." if n < len(T1 + T2) else "TRINGGG~"
        for n, x, y, a, b, s in imgs:
            if a <= t < b: paste(fr, IMG[n](), x, y); snd = {"DING": "dingg", "ding": "ding (perlahan)"}[s]
        for txt, x, y, a, b, em in caps:
            if a <= t < b: paste(fr, cap(txt, 52, em), x, y)
        if any(a <= t < b for a, b in P["disc"]): paste(fr, cap(DISC, 34), C, 1400)
        o = out_t(P, t); s = Image.new("RGB", (460, 862), (24, 24, 30)); s.paste(fr.convert("RGB").resize((450, 800), Image.LANCZOS), (5, 5))
        ImageDraw.Draw(s).text((12, 832), f"{int(o//60)}:{o%60:04.1f}  {snd}", font=fs, fill=(255, 222, 120), anchor="lm"); shots.append(s)
        fr.convert("RGB").save(f"{O}{vid}_{t:05.2f}.jpg", quality=90)
    cols = 5; sheet = Image.new("RGB", (cols * 460, math.ceil(len(shots) / cols) * 862), (24, 24, 30))
    for i, s in enumerate(shots): sheet.paste(s, (i % cols * 460, i // cols * 862))
    sheet.save(f"{O}Cadar3D_{vid}_mockup.jpg", quality=88); print(vid, len(shots), sheet.size, "durasi", round(out_t(P, P["end"]), 1))

mock(sys.argv[1])
