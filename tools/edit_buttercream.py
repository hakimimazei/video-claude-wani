# Edit video Buttercream Latte (3 versi)
# Guna: WORK=<folder> python3 tools/edit_buttercream.py v1 mock    -> mockup still sahaja
#       WORK=<folder> python3 tools/edit_buttercream.py v1 render  -> render MP4
# WORK: raw/{1103,1104,1105,8280,8281}.mov  fb/{8626..8630}.png  fonts/*.ttf
import os, sys, math, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = os.environ.get("WORK", "./work/").rstrip("/") + "/"
O = S + "out/"; os.makedirs(O, exist_ok=True)
W, H, FPS = 1080, 1920, 30
EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
D = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
WHITE, CREAM = (255, 255, 255), (255, 226, 170)


def emoji(ch, size):
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), ch, font=EMO, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)


def cap(txt, font, sz, em=None, col=WHITE):
    """Caption tanpa kotak: tulisan + outline nipis + bayang lembut."""
    f = ImageFont.truetype(font, sz); tw = int(D.textlength(txt, font=f)); es = int(sz * .95); pad = 26
    w, h = tw + 2 * pad + (es + 12 if em else 0), int(sz * 1.8); base = int(h * .67)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); sh = im.copy()
    ImageDraw.Draw(sh).text((pad + 2, base + 4), txt, font=f, fill=(40, 25, 15, 210), anchor="ls", stroke_width=5, stroke_fill=(40, 25, 15, 210))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(im).text((pad, base), txt, font=f, fill=col, anchor="ls", stroke_width=2, stroke_fill=(75, 48, 30))
    if em:
        e = emoji(em, es); im.alpha_composite(e, (pad + tw + 12, max(0, base - e.height + int(sz * .14))))
    return im


# ---------- feedback sebenar pembeli (koordinat piksel screenshot 1206x2622) ----------
FB = {  # kunci: (fail, crop, highlight kuning, kabur)
    "berlemak": ("8627", (30, 518, 1176, 1035), [(44, 820, 806, 862), (44, 875, 578, 917)], []),
    "creamy":   ("8630", (30, 655, 1176, 952), [(44, 794, 350, 838), (372, 901, 1104, 947)], [(46, 672, 122, 750)]),
    "bekrim":   ("8628", (30, 618, 1176, 1035), [(44, 765, 540, 811), (612, 765, 1050, 811)], []),
    "family":   ("8626", (30, 608, 1176, 1020), [(44, 746, 424, 790), (209, 962, 1106, 1008)], []),
    "lengkap":  ("8629", (30, 432, 1176, 903), [(956, 574, 1138, 617), (44, 628, 734, 672)], []),
    "rating":   ("8630", (320, 200, 880, 304), [], []),
}


def card(key, width):
    fn, c, marks, blurs = FB[key]
    src = Image.open(f"{S}fb/{fn}.png").convert("RGB")
    for b in blurs: src.paste(src.crop(b).filter(ImageFilter.GaussianBlur(14)), b[:2])
    im = np.asarray(src.crop(c)).astype(np.float32)
    for x0, y0, x1, y1 in marks:  # stabilo: darab supaya tulisan kekal hitam
        im[y0 - c[1]:y1 - c[1], x0 - c[0]:x1 - c[0]] *= np.array([1, .9, .45], np.float32)
    im = Image.fromarray(im.astype(np.uint8)).convert("RGBA")
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 28, fill=255); im.putalpha(m)
    out = Image.new("RGBA", (im.width + 60, im.height + 60), (0, 0, 0, 0)); sh = out.copy()
    ImageDraw.Draw(sh).rounded_rectangle((30, 38, 30 + im.width, 38 + im.height), 28, fill=(0, 0, 0, 120))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); out.alpha_composite(im, (30, 30))
    return out


# ---------- pelan ----------
# seg : (klip, mula, tamat, bunyi)  bunyi "asal" / "senyap" / ("klip", mula) = pinjam bunyi tuang
# caps: (teks, x, y, mula, tamat, emoji)  x "C" tengah / nombor = tepi kiri
# fb  : (kunci, mula, tamat, y, lebar)    disc: (mula, tamat)
DISC = "*Harga tertakluk kepada perubahan & promosi semasa"
PLANS = {
 "v1": dict(font="kalam-700.ttf", sz=54, title=("Buttercream Latte", "Harga Kilang"), t0=1.3, t1=4.9, ty=395, disc=[(1.3, 5.0)],
   seg=[("1104", 2.8, 7.8, "asal"), ("1104", 19.0, 22.0, "asal"), ("1104", 25.0, 27.4, "asal"), ("1104", 45.2, 48.2, "asal"),
        ("1104", 52.8, 55.8, "asal"), ("1104", 69.4, 77.6, "asal"), ("1103", 24.8, 32.8, "asal")],
   caps=[("Direct dari kilang", "C", 1240, 3.1, 4.9, "🏭"),
         ("Boleh buat", 10, 330, 8.2, 10.3, None), ("dessert", 10, 410, 8.5, 10.3, "🍦"),
         ("Masuk serbuk", 60, 420, 10.6, 16.3, "🥄"), ("Tuang air panas", 60, 505, 11.9, 16.3, "♨️"), ("Kacau sampai larut", 60, 590, 13.6, 16.3, "🥛"),
         ("Lepas tu tuang...", 60, 440, 16.8, 18.8, "🤎"),
         ("Jom bancuh kat rumah", "C", 440, 30.0, 32.5, "☕")],
   fb=[("berlemak", 19.4, 24.3, 330, 860), ("creamy", 25.3, 29.6, 340, 860)]),
 "v2": dict(font="fredoka-600.ttf", sz=50, title=("Buttercream Latte", None), t0=5.0, t1=8.3, ty=430, disc=[(4.6, 8.4)],
   seg=[("1105", 6.4, 10.9, "asal"), ("1104", 4.2, 8.2, "asal"), ("1105", 16.0, 19.3, "asal"), ("1105", 23.9, 28.9, "asal"),
        ("1103", 7.6, 14.6, "asal"), ("1103", 24.6, 30.0, "asal"), ("1105", 36.0, 38.3, "asal")],
   caps=[("First sip...", "C", 330, 0.4, 3.0, "👀"), ("Wow!", "C", 330, 3.2, 4.4, "😮"),
         ("Adik buat wow", "C", 330, 8.7, 11.7, "😮"),
         ("Ha, macam ni!", "C", 330, 12.2, 16.6, "😂"),
         ("Serbuk kopi pracampur", 60, 400, 17.0, 19.0, "☕"), ("Bancuh je", 60, 480, 17.9, 19.0, "👌"),
         ("Tunjuk ibu", "C", 330, 29.4, 31.4, "🤭")],
   fb=[("bekrim", 19.2, 23.6, 330, 860), ("family", 24.2, 29.0, 330, 860)]),
 "v3": dict(font="lexend-600.ttf", sz=46, title=("Buttercream Latte", "Harga Kilang"), t0=5.3, t1=9.0, ty=375, disc=[(5.3, 9.2)],
   seg=[("8280", 3.2, 8.0, ("1104", 69.6)), ("1104", 28.8, 33.2, "asal"), ("8281", 3.6, 9.8, ("1104", 70.0)),
        ("8281", 12.8, 17.6, ("1104", 72.0)), ("8281", 19.0, 22.8, "senyap"), ("8280", 8.6, 11.8, "senyap")],
   caps=[("Ais penuh satu gelas", "C", 430, 0.3, 2.0, "🧊"), ("Tuang...", "C", 430, 2.2, 4.6, "🤤"),
         ("Bancuh sendiri", 0, 790, 9.8, 15.2, "✅"), ("Minum sejuk", 0, 860, 11.5, 15.2, "✅"), ("Direct kilang", 0, 930, 13.2, 15.2, "✅"),
         ("Cheers!", "C", 430, 24.3, 26.4, "🥤")],
   fb=[("lengkap", 15.8, 20.1, 330, 860), ("rating", 20.7, 23.7, 420, 620)]),
}
TYPE = 1.5  # saat typing


def build(v):
    P = PLANS[v]; font = S + "fonts/" + P["font"]; items = []
    for t, x, y, a, b, em in P["caps"]:
        im = cap(t, font, P["sz"], em); items.append((im, (W - im.width) // 2 if x == "C" else x, y, a, b, "cap"))
    for k, a, b, y, w in P["fb"]:
        im = card(k, w); items.append((im, (W - im.width) // 2, y, a, b, "fb"))
    for a, b in P["disc"]:
        im = cap(DISC, S + "fonts/lexend-500.ttf", 27); items.append((im, (W - im.width) // 2, 1480, a, b, "disc"))
    l1, l2 = P["title"]; frames = []; s1, s2 = P["sz"] + 26, P["sz"] + 10
    for n in range(len(l1) + len(l2 or "") + 1):
        im = Image.new("RGBA", (W, 270), (0, 0, 0, 0))
        for txt, full, sz, y, col in ((l1[:n], l1, s1, 0, WHITE), ((l2 or "")[:max(0, n - len(l1))], l2, s2, 110, CREAM)):
            if txt: im.alpha_composite(cap(txt, font, sz, col=col), ((W - cap(full, font, sz).width) // 2, y))
        frames.append(im)
    end = sum(b - a for _, a, b, _ in P["seg"])
    assert all(i[4] <= end for i in items), "caption lepas tamat video"
    return P, items, frames, end


def ov(fr, im, x, y, al=1.0):
    if al < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda p: int(p * al)))
    fr.alpha_composite(im, (int(x), int(y)))


def draw(fr, t, P, items, tf):
    """Satu fungsi untuk mockup DAN render, jadi hasil render sama macam mockup."""
    for im, x, y, a, b, kind in items:
        if not a <= t < b: continue
        p = min(1, (t - a) / .25); al = max(0, min(p, (b - t) / .2))
        if kind == "fb" and p < 1:  # popup
            k = .7 + .3 * p + .06 * math.sin(math.pi * p)
            z = im.resize((int(im.width * k), int(im.height * k)), Image.BILINEAR)
            ov(fr, z, x + (im.width - z.width) / 2, y + (im.height - z.height) / 2, al)
        else: ov(fr, im, x, y + (24 * (1 - p) if kind == "cap" else 0), al)
    if P["t0"] <= t < P["t1"]:
        n = min(len(tf) - 1, int((t - P["t0"]) / TYPE * (len(tf) - 1)))
        ov(fr, tf[n], 0, P["ty"], min(1, (P["t1"] - t) / .3))
    return fr


VF = f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1"


def base(P, t):
    for c, a, b, _ in P["seg"]:
        if t < b - a: break
        t -= b - a
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a+t:.3f}", "-i", f"{S}raw/{c}.mov", "-frames:v", "1", "-vf", VF,
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
    return Image.frombytes("RGB", (W, H), r.stdout).convert("RGBA")


def mock(v):
    P, items, tf, end = build(v)
    ts = [P["t0"] + .7, P["t0"] + 2.2] + [min(i[4] - .3, i[3] + .7) for i in items if i[5] != "disc"]
    ts = sorted({round(t, 1) for t in ts}); shots = []
    for t in ts:
        fr = draw(base(P, t), t, P, items, tf); fr.convert("RGB").save(f"{O}{v}_{t:04.1f}.jpg", quality=90)
        s = fr.convert("RGB").resize((432, 768), Image.LANCZOS); c = Image.new("RGB", (444, 820), "white"); c.paste(s, (6, 46))
        ImageDraw.Draw(c).text((12, 6), f"{v.upper()}  {int(t)//60}:{t%60:04.1f}", fill="black", font=ImageFont.truetype(S + "fonts/lexend-600.ttf", 26)); shots.append(c)
    n = 4; sheet = Image.new("RGB", (n * 444, math.ceil(len(shots) / n) * 820), "white")
    for i, s in enumerate(shots): sheet.paste(s, (i % n * 444, i // n * 820))
    sheet.save(f"{O}{v}_mockup.jpg", quality=88); print(f"{O}{v}_mockup.jpg", f"{end:.1f}s", ts)


def tring(sr=48000):  # bunyi "tringgg~" sama dengan video Sabun Dobi Sakura
    t = np.arange(int(sr * 1.6)) / sr; env = np.exp(-t * 3.2) * (1 - np.exp(-t * 400))
    s = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((2093, 1), (3136, .45), (4186, .3), (5274, .15))) * env * (1 + .25 * np.sin(2 * np.pi * 9 * t))
    return s / np.abs(s).max() * .5 * .55


def audio(P, end, sr=48000):
    def rd(c, a, d):
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a}", "-t", f"{d}", "-i", f"{S}raw/{c}.mov", "-map", "0:a:0", "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"], capture_output=True, check=True).stdout
        x = np.frombuffer(r, np.int16).astype(np.float64) / 32768; n = round(d * sr); return np.pad(x, (0, max(0, n - len(x))))[:n]
    out = []
    for c, a, b, m in P["seg"]:
        x = np.zeros(round((b - a) * sr)) if m == "senyap" else rd(c, a, b - a) if m == "asal" else rd(m[0], m[1], b - a)
        k = int(.03 * sr); r = np.linspace(0, 1, k); x = x.copy(); x[:k] *= r; x[-k:] *= r[::-1]; out.append(x)  # elak bunyi "tup" di sambungan
    x = np.concatenate(out); tr = tring(sr)
    for t in [P["t0"] + TYPE] + [f[1] for f in P["fb"]]:  # tajuk siap typing + setiap feedback popup
        i = int(t * sr); m = min(len(tr), len(x) - i); x[i:i + m] += tr[:m]
    return (np.clip(x, -1, 1) * 32767).astype(np.int16)


def render(v):
    P, items, tf, end = build(v); wav = f"{O}{v}.wav"
    with wave.open(wav, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes(audio(P, end).tobytes())
    out = f"{O}Buttercream_Latte_{v}.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
        "-c:v", "libx264", "-preset", "medium", "-crf", os.environ.get("CRF", "22"), "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    i = 0; acc = 0
    for c, a, b, _ in P["seg"]:
        acc += b - a; n = round(acc * FPS) - i
        dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{a}", "-i", f"{S}raw/{c}.mov", "-frames:v", str(n), "-vf", VF, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        for _ in range(n):
            buf = dec.stdout.read(W * H * 3)
            if len(buf) == W * H * 3: last = buf
            enc.stdin.write(draw(Image.frombytes("RGB", (W, H), last).convert("RGBA"), i / FPS, P, items, tf).convert("RGB").tobytes()); i += 1
        dec.wait()
    enc.stdin.close(); assert enc.wait() == 0; print(out)


if __name__ == "__main__":
    {"mock": mock, "render": render}[sys.argv[2]](sys.argv[1])
