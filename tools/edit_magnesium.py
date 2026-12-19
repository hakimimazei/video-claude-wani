"""Magnesium spray edit: plan + caption assets + mockup stills (render later).
usage: python3 edit.py A|B [mock|render]"""
import sys, os, subprocess, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W = os.path.dirname(os.path.abspath(__file__)) + "/"
R = W + "raw/"
EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
YEL = (255, 216, 107)

def font(sz, w=600, name="Fredoka"):
    f = ImageFont.truetype(W + f"fonts/{name}.ttf", sz)
    ax = f.get_variation_axes()
    f.set_variation_by_axes([min(a['maximum'], max(a['minimum'], w)) if a.get('name', b'') in (b'Weight', 'Weight') else a['default'] for a in ax])
    return f

def emoji(ch, size):
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), ch, font=EMO, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)

D = ImageDraw.Draw(Image.new("RGBA", (1, 1)))

def text_img(parts, sz=56, w=600, em=None, shadow=True):
    """parts: list of (text, color). No box. White + soft shadow + thin dark edge for readability."""
    f = font(sz, w)
    widths = [D.textlength(t, font=f) for t, _ in parts]
    es = int(sz * 0.95)
    tw = int(sum(widths)) + (es + 14 if em else 0)
    pad = 30
    Wd, H = tw + pad * 2, int(sz * 1.7)
    im = Image.new("RGBA", (Wd, H), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh); x = pad
        for (t, _), ww in zip(parts, widths):
            d.text((x + 2, H / 2 + 4), t, font=f, fill=(0, 0, 0, 200), anchor="lm", stroke_width=3, stroke_fill=(0, 0, 0, 200)); x += ww
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(im); x = pad
    for (t, c), ww in zip(parts, widths):
        d.text((x, H / 2), t, font=f, fill=c, anchor="lm", stroke_width=2, stroke_fill=(40, 30, 30)); x += ww
    if em:
        e = emoji(em, es); im.alpha_composite(e, (int(x) + 14, (H - e.height) // 2))
    return im

def cap(txt, em=None, sz=56):
    """'*word*' marks accent (yellow)."""
    parts = []
    for i, seg in enumerate(txt.split("*")):
        if seg: parts.append((seg, YEL if i % 2 else (255, 255, 255)))
    return text_img(parts, sz, 600, em)

def title_img():
    a = text_img([("Magnesium ", (255, 255, 255)), ("Spray", YEL)], 92, 700, "✨")
    k = text_img([("wajib bawa pergi umrah", (255, 255, 255))], 44, 500, "🕋")
    im = Image.new("RGBA", (max(a.width, k.width), a.height + k.height - 30), (0, 0, 0, 0))
    im.alpha_composite(a, ((im.width - a.width) // 2, 0)); im.alpha_composite(k, ((im.width - k.width) // 2, a.height - 30))
    return im

def feedback(src, boxes, width=940):
    sc = Image.open(R + src).convert("RGB")
    crops = [sc.crop(b) for b in boxes]
    h = sum(c.height for c in crops) + 16 * (len(crops) - 1)
    card = Image.new("RGB", (crops[0].width, h), "white"); y = 0
    for c in crops: card.paste(c, (0, y)); y += c.height + 16
    card = card.resize((width - 40, int((width - 40) * card.height / card.width)), Image.LANCZOS)
    cw, ch = card.width + 40, card.height + 40
    out = Image.new("RGBA", (cw + 40, ch + 40), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((20, 26, 20 + cw, 26 + ch), 34, fill=(0, 0, 0, 110))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    base = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ImageDraw.Draw(base).rounded_rectangle((0, 0, cw - 1, ch - 1), 34, fill=(255, 255, 255, 255))
    base.paste(card, (20, 20))
    m = Image.new("L", (cw, ch), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, cw - 1, ch - 1), 34, fill=255)
    out.paste(base, (20, 20), m)
    lab = cap("Real *feedback* pembeli", "💬", 44)
    full = Image.new("RGBA", (max(out.width, lab.width), out.height + lab.height - 10), (0, 0, 0, 0))
    full.alpha_composite(lab, ((full.width - lab.width) // 2, 0)); full.alpha_composite(out, ((full.width - out.width) // 2, lab.height - 10))
    return full

# feedback crops (screenshot coords, 1206x2622)
FB_MY = ("IMG_7762.PNG", [(40, 478, 1166, 828)])                       # sakit kaki -> berkurang + tak berminyak
FB_MY_PERF = ("IMG_7762.PNG", [(40, 478, 1166, 590), (40, 725, 1166, 828)])  # header + 'tidak berminyak mcm sembur air'
FB_RA = ("IMG_7763.PNG", [(40, 455, 1166, 915)])                       # tak perlu urut, tidur lena
FB_UE = ("IMG_7763.PNG", [(40, 1468, 1166, 1800)])                     # pagi bangun kurang sakit kaki

# ---------------- PLANS (all times = source time of main video) ----------------
CAPY = 1230     # caption row y (chest level, not too high); stacked lists go downward 80px each
PLANS = {
 "A": dict(main="A_5447.mov",
   keep=[(2.30, 7.48), (9.68, 25.20), (30.25, 38.55), (40.05, 53.85)],
   broll=[("IMG_4318.MOV", 13.00, 14.60, 1.0), ("IMG_4277.MOV", 14.60, 15.80, 1.0), ("IMG_4275.MOV", 15.80, 17.30, 4.0),
          ("IMG_0992.MOV", 21.30, 24.90, 0.4), ("IMG_4870.MOV", 46.10, 48.00, 2.0), ("IMG_7090.MOV", 48.00, 50.20, 2.5)],
   items=[ # (kind, payload, start, end, y)
     ("title", None, 2.30, 4.40, 1080),
     ("cap", ("Korang *wajib* bawa", "✅"), 4.45, 7.48, CAPY),
     ("cap", ("Banyak guna *kaki*", "🦶"), 10.95, 12.95, CAPY),
     ("cap", ("*Tawaf*", "🕋"), 13.00, 17.30, 1080),
     ("cap", ("*Sa'i*", "🚶‍♀️"), 13.85, 17.30, 1160),
     ("cap", ("Jalan ke *hotel*", "🏨"), 14.65, 17.30, 1240),
     ("cap", ("*Ziarah*", "🕌"), 16.15, 17.30, 1320),
     ("cap", ("Boleh sampai *cramp*", "😣"), 17.75, 19.45, CAPY),
     ("cap", ("*Prepare* awal-awal", "👌"), 21.30, 25.20, CAPY),
     ("cap", ("Cara *guna*", "👇"), 30.30, 32.90, CAPY),
     ("cap", ("Spray di *betis*", "💦"), 33.05, 37.70, 1190),
     ("cap", ("atau *belakang badan*", "💦"), 34.95, 37.70, 1270),
     ("cap", ("*Spray je!*", None), 37.75, 41.40, CAPY),
     ("cap", ("Tidur malam", "😴"), 41.45, 45.50, 1190),
     ("cap", ("Esok pagi dah *lega*", "😌"), 42.55, 45.50, 1270),
     ("fb", FB_MY, 45.50, 48.30, 1000),
     ("cap", ("*Umrah* atau *travel*", "✈️"), 48.30, 50.30, CAPY),
     ("cap", ("Check out *beg kuning*", "👇"), 50.35, 53.85, CAPY),
   ]),
 "B": dict(main="B_f16a.mov",
   keep=[(2.33, 9.07), (9.43, 11.45), (13.92, 16.40), (18.12, 28.07), (28.58, 34.07), (34.28, 44.40), (47.42, 57.92), (58.13, 64.22), (64.43, 66.87), (67.03, 67.60)],
   broll=[("IMG_4318.MOV", 4.00, 5.40, 9.0), ("IMG_4277.MOV", 5.40, 6.55, 6.0),
          ("IMG_0992.MOV", 14.30, 16.40, 0.4), ("IMG_4275.MOV", 25.30, 27.60, 0.5), ("IMG_7090.MOV", 27.60, 32.30, 0.3),
          ("IMG_4870.MOV", 58.20, 62.00, 4.5)],
   items=[
     ("title", None, 2.00, 8.95, 960),
     ("cap", ("Tawaf *7 pusingan*", None), 2.20, 8.95, 1210),
     ("cap", ("Sa'i *7 pusingan*", None), 4.00, 8.95, 1290),
     ("cap", ("Balik *hotel* lagi", None), 5.40, 8.95, 1370),
     ("cap", ("Malam? *Seksa*", "😩"), 6.60, 8.95, 1450),
     ("cap", ("*Prepare* sebelum umrah", "✅"), 9.60, 16.40, CAPY),
     ("cap", ("Takkan *menyesal*", "💯"), 20.35, 22.60, CAPY),
     ("cap", ("Banyak guna *kaki*", "🦶"), 24.30, 25.25, CAPY),
     ("cap", ("*Tawaf*", "🕋"), 25.30, 32.30, 1080),
     ("cap", ("*Ziarah*", "🕌"), 26.40, 32.30, 1160),
     ("cap", ("Balik *hotel*", "🏨"), 27.55, 32.30, 1240),
     ("cap", ("Hotel *berbukit*!", "⛰️"), 30.20, 32.30, 1320),
     ("cap", ("Boleh sampai *cramp*", "😣"), 32.35, 34.30, CAPY),
     ("cap", ("Spray bila *lenguh*", "💦"), 36.35, 39.40, CAPY),
     ("cap", ("Tak *melekit*", "✅"), 40.25, 43.45, 1150),
     ("cap", ("Tak *berminyak*", "✅"), 41.25, 43.45, 1230),
     ("cap", ("*Water-based*", "💧"), 42.35, 43.45, 1310),
     ("fb", FB_MY_PERF, 43.50, 48.40, 1050),
     ("cap", ("Spray bahagian *sakit*", "💦"), 49.55, 52.30, CAPY),
     ("fb", FB_RA, 52.35, 55.50, 900),
     ("cap", ("Bangun pagi *segar*", "☀️"), 55.55, 58.15, CAPY),
     ("cap", ("*Umrah* atau *travel*", "✈️"), 59.20, 62.50, CAPY),
     ("cap", ("*Wajib* bawa!", "🕋"), 62.55, 64.35, CAPY),
     ("cap", ("Takkan *menyesal*", "💯"), 64.40, 67.60, CAPY),
   ]),
}

def tmap(keep, t):
    """source -> output time (None if cut)."""
    o = 0
    for a, b in keep:
        if t < a: return o
        if t <= b: return o + (t - a)
        o += b - a
    return o

def asset(it):
    k, p = it[0], it[1]
    if k == "title": return title_img()
    if k == "cap": return cap(*p)
    if k == "fb": return feedback(*p)

def grab(src, t, out):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", R + src, "-frames:v", "1",
                    "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920", out], check=True)
    return Image.open(out).convert("RGBA")

def mock(v):
    P = PLANS[v]; O = W + f"mock_{v}/"; os.makedirs(O, exist_ok=True)
    assets = [asset(it) for it in P["items"]]
    # one still at end of each item's entrance (shows everything visible at that moment)
    shots = []
    for i, it in enumerate(P["items"]):
        t = min(it[2] + 0.45, it[3] - 0.05)
        src, st = P["main"], t
        for b in P["broll"]:
            if b[1] <= t < b[2]: src, st = b[0], b[3] + (t - b[1])
        fr = grab(src, st, O + "tmp.png")
        for j, jt in enumerate(P["items"]):
            if jt[2] <= t < jt[3]:
                im = assets[j]; fr.alpha_composite(im, ((1080 - im.width) // 2, jt[4]))
        tout = tmap(P["keep"], t)
        d = ImageDraw.Draw(fr)
        d.text((24, 1860), f"{int(tout//60)}:{tout%60:04.1f}  ({src.split('.')[0]})", font=font(40, 600), fill=(255, 255, 0), stroke_width=3, stroke_fill="black")
        fr.convert("RGB").save(O + f"{i:02d}.jpg", quality=88); shots.append(fr)
    # contact sheet
    th = [s.convert("RGB").resize((360, 640)) for s in shots]
    cols = 6; rows = (len(th) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 360 + (cols - 1) * 8, rows * 640 + (rows - 1) * 8), "white")
    for i, t in enumerate(th): sheet.paste(t, ((i % cols) * 368, (i // cols) * 648))
    sheet.save(W + f"mockup_{v}.jpg", quality=85)
    tot = sum(b - a for a, b in P["keep"])
    print(v, "output duration", round(tot, 1), "s")

if __name__ == "__main__":
    v = sys.argv[1]
    if (sys.argv[2] if len(sys.argv) > 2 else "mock") == "mock": mock(v)

def render(v):
    P = PLANS[v]; O = W + f"ov_{v}/"; os.makedirs(O, exist_ok=True)
    K = P["keep"]; tm = lambda t: tmap(K, t); T = sum(b - a for a, b in K)
    args = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", R + P["main"]]
    fc = []; n = 1
    # main: trim + concat
    for i, (a, b) in enumerate(K):
        fc.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,fps=30,scale=1080:1920,setsar=1[mv{i}]")
        fc.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b-a-0.03:.3f}:d=0.03[ma{i}]")
    fc.append("".join(f"[mv{i}][ma{i}]" for i in range(len(K))) + f"concat=n={len(K)}:v=1:a=1[base][aud]")
    prev = "base"
    for src, s, e, off in P["broll"]:
        a, b = tm(s), tm(e); d = b - a
        args += ["-ss", f"{off:.2f}", "-t", f"{d+0.2:.2f}", "-i", R + src]
        fc.append(f"[{n}:v]fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,setpts=PTS-STARTPTS+{a:.3f}/TB[b{n}]")
        fc.append(f"[{prev}][b{n}]overlay=0:0:eof_action=pass:enable='between(t,{a:.3f},{b:.3f})'[x{n}]"); prev = f"x{n}"; n += 1
    sfx = []
    for k, it in enumerate(P["items"]):
        im = asset(it); f = O + f"i{k}.png"; im.save(f)
        a, b = tm(it[2]), tm(it[3]); d = b - a
        if it[0] == "title": sfx.append(("tring.wav", a))
        if it[0] == "fb": sfx.append(("ding.wav", a))
        x, y = (1080 - im.width) // 2, it[4]
        args += ["-loop", "1", "-framerate", "30", "-t", f"{d:.2f}", "-i", f]
        fo = min(0.2, d / 3)
        fc.append(f"[{n}:v]format=rgba,fade=t=in:st=0:d=0.25:alpha=1,fade=t=out:st={d-fo:.2f}:d={fo:.2f}:alpha=1,setpts=PTS+{a:.3f}/TB[o{n}]")
        ye = f"'{y}+30*pow(max(0\\,1-(t-{a:.3f})/0.25)\\,2)'"
        fc.append(f"[{prev}][o{n}]overlay=x={x}:y={ye}:eof_action=pass:enable='between(t,{a:.3f},{b:.3f})'[x{n}]"); prev = f"x{n}"; n += 1
    amix = ["[aud]"]
    for j, (s, t) in enumerate(sfx):
        args += ["-i", W + "sfx/" + s]
        vol = 0.55 if s == "tring.wav" else 0.45
        fc.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={vol},adelay={int(t*1000)}|{int(t*1000)}[s{j}]"); amix.append(f"[s{j}]"); n += 1
    fc.append("[aud]aresample=48000,aformat=channel_layouts=stereo[aud2]")
    amix[0] = "[aud2]"
    fc.append("".join(amix) + f"amix=inputs={len(amix)}:duration=first:normalize=0[aout]")
    open(O + "fc.txt", "w").write(";\n".join(fc))
    out = W + f"Magnesium_Spray_{v}.mp4"
    args += ["-filter_complex_script", O + "fc.txt", "-map", f"[{prev}]", "-map", "[aout]", "-t", f"{T:.2f}",
             "-c:v", "libx264", "-preset", "medium", "-crf", os.environ.get("CRF", "22"), "-maxrate", os.environ.get("MAXR", "20M"), "-bufsize", "12M", "-pix_fmt", "yuv420p", "-r", "30",
             "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out]
    subprocess.run(args, check=True)
    json.dump([(it[0], str(it[1]) if it[0] != "fb" else it[1][0], round(tm(it[2]), 2), round(tm(it[3]), 2)) for it in P["items"]], open(O + "times.json", "w"), ensure_ascii=False)
    print(out)

if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[2] == "render":
    render(sys.argv[1])
