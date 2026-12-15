# Genki Active Pants: caption Kalam (tanpa kotak), tajuk typing + bunyi "tringgg", disclaimer harga.
# Guna:  python3 genki_build.py <WORK> <1|2> mockup   -> still frame untuk review
#        python3 genki_build.py <WORK> <1|2> render   -> render MP4
# WORK mengandungi raw1/raw.mov, raw2/raw.mov. Font dari folder fonts/ repo ni.
import sys, os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = sys.argv[1].rstrip("/") + "/"; V = sys.argv[2]; MODE = sys.argv[3]
SRC = W + f"raw{V}/raw.mov"; O = W + f"ov{V}/"; os.makedirs(O, exist_ok=True)
KALAM = REPO + "/fonts/Kalam-Bold.ttf"
EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
YEL = (255, 214, 64); WHITE = (255, 255, 255); INK = (38, 32, 32)

def emoji(ch, size):
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), ch, font=EMO, embedded_color=True)
    im = im.crop(im.getbbox()); return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)

def caption(text, em=None, sz=56, align="l"):
    """Tulisan Kalam putih, outline gelap nipis + bayang lembut. *perkataan* = kuning. Tiada kotak."""
    f = ImageFont.truetype(KALAM, sz); D = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    lines = text.split("\n"); es = int(sz * 0.85); lh = int(sz * 1.18)
    def runs(line):
        out = []; parts = line.split("*")
        for i, p in enumerate(parts):
            if p: out.append((p, YEL if i % 2 else WHITE))
        return out
    widths = [sum(D.textlength(t, font=f) for t, _ in runs(l)) for l in lines]
    widths[-1] += (es + 12) if em else 0
    pad = 24; Wd = int(max(widths)) + pad * 2; Ht = lh * len(lines) + pad * 2
    txt = Image.new("RGBA", (Wd, Ht), (0, 0, 0, 0)); sh = Image.new("RGBA", (Wd, Ht), (0, 0, 0, 0))
    dt = ImageDraw.Draw(txt); ds = ImageDraw.Draw(sh)
    for i, l in enumerate(lines):
        w = widths[i]; x = pad if align == "l" else (Wd - pad - w if align == "r" else (Wd - w) / 2)
        y = pad + i * lh + lh / 2
        for t, c in runs(l):
            ds.text((x + 2, y + 4), t, font=f, fill=(0, 0, 0, 150), anchor="lm", stroke_width=3, stroke_fill=(0, 0, 0, 150))
            dt.text((x, y), t, font=f, fill=c, anchor="lm", stroke_width=3, stroke_fill=INK)
            x += D.textlength(t, font=f)
        if em and i == len(lines) - 1:
            e = emoji(em, es); txt.alpha_composite(e, (int(x + 12), int(y - e.height / 2)))
    out = sh.filter(ImageFilter.GaussianBlur(6)); out.alpha_composite(txt); return out

# ---------- senarai caption (zon: L kiri muka, TL atas-kiri, TR atas-kanan, T atas-tengah) ----------
# (teks, emoji, zon, y, mula, tamat)
if V == "1":
    END = 47.35
    CAPS = [
        ("Banyak air", "💧", "TL", 470, 3.3, 6.4),
        ("Sekejap je\n*meresap!*", None, "TR", 470, 5.1, 6.4),
        ("Anak selesa", "✅", "TL", 440, 11.3, 15.0),
        ("Tak naik ruam", "✅", "TL", 515, 12.5, 15.0),
        ("*Sentiasa kering*", "✅", "TL", 590, 13.9, 15.0),
        ("Harga *mesra poket*", "💸", "T", 480, 16.4, 20.0),
        ("Getah pinggang\n*stretchable*", None, "TR", 470, 21.9, 26.9),
        ("Selesa untuk\nanak montel", "🥰", "TL", 470, 24.9, 26.9),
        ("Size L", None, "TL", 440, 28.1, 33.1),
        ("*36 pieces*", None, "TL", 515, 29.5, 33.1),
        ("Tak sampai *RM30!*", "😱", "TR", 470, 31.7, 33.1),
        ("Dapat bawah *RM20?*\nTerus checkout!", "🛒", "TL", 470, 34.3, 36.2),
        ("Harga promo je", "⏳", "TR", 480, 37.9, 39.8),
        ("Murah? Terus\n*buat stock!*", "📦", "TL", 470, 41.2, 43.1),
        ("Ada air, tapi\n*kering je!*", "✨", "TR", 470, 45.0, END),
    ]
    DISC = (16.4, END)
else:
    END = 56.6
    CAPS = [
        ("Yang murah pun\n*serap air*", "💧", "TL", 470, 3.2, 5.8),
        ("Letak *100ml* air", None, "TR", 480, 6.1, 9.0),
        ("Sekejap je *meresap!*", None, "T", 480, 10.2, 12.3),
        ("Harga murah", "💸", "TL", 440, 15.3, 18.9),
        ("*Serap laju*", "⚡", "TL", 515, 17.2, 18.9),
        ("Tak rasa *lembab*", "✅", "TR", 480, 24.7, 26.5),
        ("Anak lebih selesa", None, "TL", 440, 28.9, 31.6),
        ("*Tak merengek*", "😊", "TL", 515, 30.4, 31.6),
        ("Sesuai untuk\n*kulit sensitif*", None, "TR", 470, 34.0, 36.7),
        ("Cotton *lembut*\nsangat-sangat", "🥰", "TL", 470, 37.7, 40.2),
        ("*Double protection*", "🛡️", "TR", 440, 41.9, 44.0),
        ("Tak bocor", "✅", "TR", 515, 43.3, 44.0),
        ("Anti bocor +\n*harga murah*", None, "T", 470, 46.0, 49.2),
        ("Satu pack pun boleh", None, "TL", 440, 49.9, 54.1),
        ("Nak jimat? Beli *4 pack*", "🛍️", "TL", 515, 52.7, 54.1),
        ("Harga *tak masuk akal!*", "🤯", "TR", 480, 54.2, END),
    ]
    DISC = (15.3, END)

TITLE = "Genki Active Pants"; T0, T_TYPE, T_END = 0.15, 1.25, 2.45  # mula, lama typing, tamat
TY = 470

def place(im, zone, y):
    if zone in ("L", "TL"): x = 30
    elif zone == "TR": x = 1050 - im.width
    else: x = (1080 - im.width) // 2
    return x, y - im.height // 2

def title_img(n):
    full = caption(TITLE, sz=96, align="l")
    part = caption(TITLE[:n] if n else " ", sz=96, align="l")
    im = Image.new("RGBA", full.size, (0, 0, 0, 0)); im.alpha_composite(part.crop((0, 0, min(part.width, full.width), part.height)))
    return im

# ---------- susun overlay ----------
items = []  # (png, x, y, a, b, anim)
n = len(TITLE)
for k in range(1, n + 1):
    a = T0 + T_TYPE * (k - 1) / n; b = T0 + T_TYPE * k / n if k < n else T_END
    im = title_img(k); p = O + f"t{k:02d}.png"; im.save(p)
    items.append((p, (1080 - im.width) // 2, TY - im.height // 2, a, b, "type" if k < n else "hold"))
for i, (t, em, z, y, a, b) in enumerate(CAPS):
    im = caption(t, em, align="r" if z == "TR" else "l"); p = O + f"c{i:02d}.png"; im.save(p)
    x, yy = place(im, z, y); items.append((p, x, yy, a, b, "pop"))
dimg = caption("Harga tertakluk kepada promosi &\nboleh berubah pada bila-bila masa", sz=26, align="r")
dimg.save(O + "disc.png"); items.append((O + "disc.png", 1050 - dimg.width, 1640, DISC[0], DISC[1], "fade"))

# ---------- bunyi tringgg ~ (loceng kecil, dijana sendiri) ----------
def tring(path, sr=48000):
    t = np.arange(int(sr * 1.6)) / sr; y = np.zeros_like(t)
    for st in (0.0, 0.07, 0.14):  # tiga ketukan laju = "tri-ri-ring"
        tt = t - st; m = tt >= 0
        for f0, amp, dec in ((2637, 1.0, 2.2), (2637 * 2.76, 0.45, 4.5), (2637 * 5.4, 0.2, 7), (3951, 0.35, 3)):
            y[m] += amp * np.sin(2 * np.pi * f0 * tt[m]) * np.exp(-dec * tt[m]) * (1 + 0.15 * np.sin(2 * np.pi * 7 * tt[m]))
    y *= np.minimum(1, t / 0.004); y = y / np.abs(y).max() * 0.45
    s = (np.stack([y, y], 1) * 32767).astype(np.int16)
    w = wave.open(path, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(s.tobytes()); w.close()
DING_AT = T0 + T_TYPE
tring(O + "tring.wav")

if MODE == "mockup":
    shots = [(T0 + T_TYPE * 0.45, "intro_typing"), (DING_AT + 0.3, "intro_siap")]
    for i, (t, em, z, y, a, b) in enumerate(CAPS):
        shots.append((b - 0.08, f"c{i:02d}"))  # saat paling penuh (semua point bertingkat dah keluar)
    seen = set(); outs = []
    for t, name in shots:
        key = round(t, 1)
        if key in seen: continue
        seen.add(key)
        fr = O + f"frame_{name}.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", SRC, "-frames:v", "1", fr], check=True)
        base = Image.open(fr).convert("RGBA")
        for p, x, y, a, b, anim in items:
            if a <= t < b: base.alpha_composite(Image.open(p), (int(x), int(y)))
        d = ImageDraw.Draw(base); d.text((20, 1860), f"{t:.1f}s", fill=(255, 0, 0), font=ImageFont.truetype(KALAM, 40))
        base.convert("RGB").save(O + f"mock_{name}.jpg", quality=88); outs.append(O + f"mock_{name}.jpg")
    print("\n".join(outs))
else:
    args = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-t", f"{END:.2f}", "-i", SRC, "-i", O + "tring.wav"]
    fc = []; prev = "0:v"
    for i, (p, x, y, a, b, anim) in enumerate(items, 2):
        d = b - a; dl = (T_END - a) if anim == "type" else d  # typing: strim panjang supaya tiada frame kosong antara huruf
        args += ["-loop", "1", "-framerate", "30", "-t", f"{dl:.3f}", "-i", p]
        if anim == "pop":
            fc.append(f"[{i}:v]format=rgba,fade=t=in:st=0:d=0.25:alpha=1,fade=t=out:st={d - 0.2:.3f}:d=0.2:alpha=1,setpts=PTS+{a:.3f}/TB[o{i}]")
            ye = f"'{y}+24*max(0\\,1-(t-{a:.3f})/0.25)'"
        elif anim == "hold":
            fc.append(f"[{i}:v]format=rgba,fade=t=out:st={d - 0.3:.3f}:d=0.3:alpha=1,setpts=PTS+{a:.3f}/TB[o{i}]"); ye = str(y)
        elif anim == "fade":
            fc.append(f"[{i}:v]format=rgba,fade=t=in:st=0:d=0.3:alpha=1,setpts=PTS+{a:.3f}/TB[o{i}]"); ye = str(y)
        else:
            fc.append(f"[{i}:v]format=rgba,setpts=PTS+{a:.3f}/TB[o{i}]"); ye = str(y)
        fc.append(f"[{prev}][o{i}]overlay=x={x}:y={ye}:eof_action=pass:enable='between(t,{a:.3f},{b:.3f})'[v{i}]"); prev = f"v{i}"
    ms = int(DING_AT * 1000)
    fc.append(f"[1:a]adelay={ms}|{ms},volume=0.8[dg];[0:a][dg]amix=inputs=2:duration=first:normalize=0[aout]")
    open(O + "fc.txt", "w").write(";".join(fc))
    out = W + f"Genki_Active_Pants_v{V}.mp4"
    args += ["-filter_complex_script", O + "fc.txt", "-map", f"[{prev}]", "-map", "[aout]", "-c:v", "libx264", "-preset", "medium",
             "-crf", os.environ.get("CRF", "22"), "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out]
    subprocess.run(args, check=True); print(out)
