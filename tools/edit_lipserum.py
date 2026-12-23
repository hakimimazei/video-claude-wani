# Edit video MeryCode Lip Serum (v1, v2, v4) + info live EUFY (v3). Gaya ikut Sabun Dobi Sakura.
# Guna: WORK=<folder> python3 tools/edit_lipserum.py v1 mock    -> mockup still sahaja
#       WORK=<folder> python3 tools/edit_lipserum.py v1 render  -> MP4
# WORK: raw/1.mov..4.mov, fb/8123.png dll.  Semua masa dalam PLANS = masa raw asal.
import os, sys, math, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = os.environ.get("WORK", "./work/").rstrip("/") + "/"
O = S + "out/"; os.makedirs(O, exist_ok=True)
KALAM = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../fonts/Kalam-Bold.ttf")
EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
D = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
W, H = 1080, 1920
WHITE, PINK = (255, 255, 255), (255, 208, 226)
TYPE_DUR = 1.5


def emoji(ch, size):
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), ch, font=EMO, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)


def cap(txt, sz=46, em=None, col=WHITE):
    """Kalam tanpa kotak: outline nipis + bayang lembut."""
    f = ImageFont.truetype(KALAM, sz)
    bb = D.textbbox((0, 0), txt, font=f, anchor="ls")
    tw, es, pad = bb[2] - bb[0], int(sz * .85), 24
    w, h = tw + 2 * pad + (es + 12 if em else 0), int(sz * 1.75)
    base = int(h * .68)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); sh = im.copy()
    ImageDraw.Draw(sh).text((pad + 2, base + 4), txt, font=f, fill=(40, 20, 30, 190), anchor="ls",
                            stroke_width=4, stroke_fill=(40, 20, 30, 190))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(im).text((pad - bb[0], base), txt, font=f, fill=col, anchor="ls", stroke_width=2, stroke_fill=(70, 35, 50))
    if em:
        e = emoji(em, es); im.alpha_composite(e, (pad + tw + 12, base - e.height + int(sz * .12)))
    return im


def title_frames(l1, l2, s1=70, s2=54):
    out = []
    for n in range(len(l1) + len(l2) + 1):
        im = Image.new("RGBA", (W, 250), (0, 0, 0, 0))
        for full, k, sz, y, col in ((l1, n, s1, 0, WHITE), (l2, n - len(l1), s2, 100, PINK)):
            if k > 0:
                im.alpha_composite(cap(full[:k], sz, col=col), ((W - cap(full, sz).width) // 2, y))
        out.append(im)
    return out


# review sebenar: fail, crop, avatar (dikaburkan), highlight — piksel screenshot asal
FB = {
    "malam":  ("8123", (24, 408, 1182, 944), (46, 434, 122, 512), [(46, 714, 822, 764)]),
    "kusam":  ("8123", (24, 1472, 1182, 1842), (46, 1496, 122, 1576), [(46, 1774, 1130, 1824)]),
    "pink":   ("8124", (24, 490, 1182, 972), (46, 518, 122, 596), [(46, 798, 934, 848)]),
    "merah":  ("8127", (24, 472, 1182, 790), (46, 496, 122, 574), [(456, 612, 996, 662)]),
    "kering": ("8127", (24, 1314, 1182, 1696), (46, 1340, 122, 1418), [(46, 1458, 474, 1508)]),
}


def photo(path, crop, width):
    c = Image.open(path).convert("RGBA").crop(crop); c = c.resize((width, int(c.height * width / c.width)), Image.LANCZOS)
    n = cap("*Gambar hiasan", 28); c.alpha_composite(n, (c.width - n.width, c.height - n.height))
    m = Image.new("L", c.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, c.width - 1, c.height - 1), 28, fill=255); c.putalpha(m)
    out = Image.new("RGBA", (c.width + 60, c.height + 60), (0, 0, 0, 0)); sh = out.copy()
    ImageDraw.Draw(sh).rounded_rectangle((30, 38, 30 + c.width, 38 + c.height), 28, fill=(0, 0, 0, 110))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); out.alpha_composite(c, (30, 30))
    return out


def card(key, width=800):
    if key == "bibir":   # gambar dari user: "partner bibir macam ni"
        return photo(f"{S}fb/bibir.png", (90, 300, 1164, 960), 640)
    f, crop, av, marks = FB[key]
    src = Image.open(f"{S}fb/{f}.png").convert("RGB")
    src.paste(src.crop(av).filter(ImageFilter.GaussianBlur(14)), av[:2])
    c = src.crop(crop).convert("RGBA"); hl = Image.new("RGBA", c.size, (0, 0, 0, 0))
    for m in marks:
        ImageDraw.Draw(hl).rounded_rectangle((m[0] - crop[0], m[1] - crop[1], m[2] - crop[0], m[3] - crop[1]), 8, fill=(255, 170, 205, 125))
    c = Image.alpha_composite(c, hl).resize((width, int(c.height * width / c.width)), Image.LANCZOS)
    m = Image.new("L", c.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, c.width - 1, c.height - 1), 28, fill=255); c.putalpha(m)
    out = Image.new("RGBA", (c.width + 60, c.height + 60), (0, 0, 0, 0)); sh = out.copy()
    ImageDraw.Draw(sh).rounded_rectangle((30, 38, 30 + c.width, 38 + c.height), 28, fill=(0, 0, 0, 110))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); out.alpha_composite(c, (30, 30))
    return out


DISC = "*Harga tertakluk kepada perubahan & promosi semasa"
C = "C"
A3, B3, C3 = 215, 520, 840          # 3 point sebaris (pusat x)
A2, B2 = 360, 720                   # 2 point sebaris
T = ("MeryCode Lip Serum", "Bibir Gelap Bibir Kering")
MC = ("MeryCode Lip Serum", C, 1110)
Y1, Y2, Y3 = 1050, 1125, 1200       # paras dada, bawah dagu
# caps: (teks, C / pusat x, y, mula, tamat, emoji) ; fb: (key, mula, tamat, y) ; cuts dibuang, tepi dilaras automatik ke titik senyap
PLANS = {
 "v1": dict(title=T, t0=1.3, t1=6.4, ty=1110, end=108.9,
   cuts=[(0, 1.2), (5.4, 6.45), (14.15, 16.95), (18.75, 20.15), (24.1, 41.5), (45.0, 56.15), (61.2, 64.35), (70.4, 71.45), (75.35, 76.65),
         (80.0, 80.85), (82.4, 98.65)],
   fb=[("bibir", 67.9, 71.55, 1060), ("pink", 41.6, 45.0, 1150), ("malam", 71.6, 75.35, 1150), ("kering", 100.3, 105.4, 1150)],
   disc=[],
   caps=[("Lebam sini", C, Y1, 6.6, 10.9), ("Lebam sana", C, Y2, 7.7, 10.9), ("Tak moist", C, Y3, 9.7, 10.9),
     (*MC, 12.3, 14.1, "💄"), ("Sejuk je", C, 1110, 17.3, 18.7, "❄️"), ("Efek instant", C, 1110, 20.9, 24.0, "✨"),
     ("Terus pink", A3, Y1, 41.6, 45.0, "💗"), ("Terus cantik", B3, Y1, 42.6, 45.0), ("Terus mungil", C3, Y1, 43.4, 45.0),
     ("Moist", A2, Y1, 57.4, 61.2), ("Lembap", B2, Y1, 58.3, 61.2, "💧"), ("Sihat", A2, Y2, 59.3, 61.2), ("Segar", B2, Y2, 60.4, 61.2, "✨"),
     ("Lelaki pun boleh pakai", C, 1110, 66.2, 67.6, "🙌"), ("Pakai tiap malam", C, Y1, 72.6, 75.35, "🌙"),
     ("Jadi cerah", C, Y1, 77.4, 82.4, "✨"), ("Lebih sihat", C, Y2, 78.5, 82.4), ("Sedap mata memandang", C, Y3, 79.5, 82.4, "😍"),
     ("Bibir kering", A3, Y1, 100.2, 105.4), ("Bibir crack", B3, Y1, 101.8, 105.4), ("Bibir gelap", C3, Y1, 103.6, 105.4),
     ("Lelaki & perempuan boleh pakai", C, 1110, 105.7, 108.9, "💗")]),
 "v2": dict(title=T, t0=2.2, t1=5.5, ty=215, end=75.3,
   cuts=[(0, 2.1), (5.6, 7.95), (13.05, 15.05), (19.05, 20.5), (31.65, 33.85), (40.35, 42.85), (49.95, 51.2, 1), (55.0, 58.2), (63.15, 69.75)],
   fb=[("bibir", 4.3, 9.5, 1060), ("merah", 18.0, 23.6, 1150), ("kusam", 46.9, 51.35, 1150)], disc=[(58.3, 63.1)],
   caps=[("Bukan sebab smoking je", C, Y1, 9.6, 13.0), ("Boleh jadi keturunan", C, Y2, 11.4, 13.0),
     ("Pink balik", A2, Y1, 18.0, 21.95, "💗"), ("Lagi segar", B2, Y1, 21.0, 21.95, "✨"), ("Sedap mata memandang", C, Y1, 22.0, 23.6, "😍"),
     (*MC, 24.7, 26.4, "💄"), ("Sangat puas hati", C, 1110, 27.0, 28.5, "🥰"), ("Instant effect", C, 1110, 30.5, 31.6, "✨"),
     ("Cerah", A2, Y1, 35.2, 40.35, "✨"), ("Mungil", B2, Y1, 36.2, 40.35), ("Segar", A2, Y2, 37.3, 40.35), ("Fresh", B2, Y2, 38.2, 40.35),
     ("Lembut", A2, Y3, 38.8, 40.35), ("Moist", B2, Y3, 39.5, 40.35, "💧"),
     ("Wani dah pakai lama", C, 1110, 43.7, 46.1, "💯"), ("Bibir gelap", A2, Y1, 47.2, 51.35), ("Bibir kusam", B2, Y1, 47.9, 51.35),
     ("Lagi fresh", C, Y1, 51.4, 55.0, "✨"), ("Lagi segar", C, Y2, 52.3, 55.0), ("Sedap mata memandang", C, Y3, 53.3, 55.0, "😍"),
     ("Harga pun tak mahal", C, 1110, 58.6, 61.1, "💸"), ("Hadiah untuk partner pun sesuai", C, 1110, 61.4, 63.1, "🎁"),
     ("Bukan untuk cantik semata-mata", C, Y1, 70.2, 75.3), ("Untuk merawat bibir juga", C, Y2, 72.6, 75.3, "💗")]),
 "v3": dict(title=("EUFY Live - Save The Date!", "24 & 25 hb, 12 - 2 petang"), t0=1.6, t1=5.0, ty=330, end=34.0, cuts=[(0, 1.5)],
   fb=[], disc=[(23.0, 27.0)],
   caps=[("Nak beli EUFY?", C, 1035, 7.1, 12.6, "🍼"), ("S2 Pro", C, 1120, 8.5, 12.6, "✅"), ("Bottle washer", C, 1195, 9.4, 12.6, "✅"), ("Bundle", C, 1270, 11.0, 12.6, "✅"),
     ("24 & 25 hb", C, Y1, 13.0, 19.3, "🔔"), ("12 - 2 petang", C, Y2, 15.8, 19.3, "⏰"),
     ("Lucky draw", C, Y1, 21.0, 24.8, "🎉"), ("Free gift", C, Y2, 22.0, 24.8, "🎁"), ("Harga lagi murah", C, Y3, 23.0, 24.8, "💸"),
     ("24 & 25 hb", C, Y1, 27.2, 31.0, "🔔"), ("12 - 2 petang", C, Y2, 29.1, 31.0, "⏰"),
     ("Jumpa dalam live", C, Y1, 31.1, 34.0, "👋")]),
 "v4": dict(title=T, t0=1.7, t1=5.0, ty=215, end=78.6,
   cuts=[(0, 1.6), (19.42, 20.68, 1), (24.7, 31.2), (43.6, 56.1), (58.35, 59.5), (62.6, 66.0), (72.35, 75.65)],
   fb=[("kering", 17.0, 21.9, 1150), ("malam", 34.3, 38.2, 1150)], disc=[],
   caps=[("Bibir kering", C, Y1, 2.4, 10.9, "✅"), ("Bibir gelap", C, Y2, 5.2, 10.9, "✅"), ("Bibir merekah", C, Y3, 8.2, 10.9, "✅"),
     (*MC, 12.1, 13.8, "💄"), ("Lelaki & perempuan boleh pakai", C, 1110, 13.9, 16.0, "💗"),
     ("Bibir kering", A3, Y1, 17.0, 21.9), ("Bibir gelap", B3, Y1, 17.7, 21.9), ("Bibir merekah", C3, Y1, 18.4, 21.9),
     ("Nampak fresh", C, Y1, 22.0, 33.2, "✨"), ("Nampak mungil", C, Y2, 23.2, 33.2, "💋"), ("Sedap mata memandang", C, Y3, 31.5, 33.2, "😍"),
     ("Tiap malam", A3, Y1, 34.4, 38.2, "✅"), ("Siang", B3, Y1, 35.9, 38.2, "☀️"), ("Malam", C3, Y1, 37.1, 38.2, "🌙"),
     ("Untuk merawat bibir", C, 1110, 39.3, 41.3, "💗"), ("Bibir kusam pun boleh", C, 1110, 41.5, 43.6),
     ("Selamat digunakan", C, 1110, 56.8, 58.35, "🤍"), ("Cantiknya bibir", C, 1110, 60.6, 62.6, "😍"),
     ("Bibir gelap", C, Y1, 67.8, 72.3), ("Bibir lebam", C, Y2, 68.6, 72.3), ("Pakai tiap malam", C, Y3, 70.4, 72.3, "🌙"),
     ("Konsisten, nampak hasil", C, 1110, 76.4, 78.6, "💗")]),
}


def snap(v, w=.12):
    """Laras tepi potongan ke titik paling senyap (±w saat) supaya suku kata tak terpotong."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{S}raw/{v[1]}.mov", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.int16).astype(float) ** 2
    e = np.convolve(x, np.ones(640) / 640, "same")
    def f(t):
        if t == 0: return 0
        i, r = int(t * 16000), int(w * 16000)
        return round((i - r + int(np.argmin(e[i - r:i + r]))) / 16000, 3)
    return [(c[0], c[1]) if len(c) > 2 else (f(c[0]), f(c[1])) for c in PLANS[v]["cuts"]]


def build(v):
    P = dict(PLANS[v], cuts=snap(v)); it = []
    for c in P["caps"]:
        im = cap(c[0], 46, c[5] if len(c) > 5 else None)
        it.append((im, (W - im.width) // 2 if c[1] == C else c[1] - im.width // 2, c[2], c[3], c[4]))
    for a, b in P["disc"]:
        im = cap(DISC, 36); it.append((im, (W - im.width) // 2, 1390, a, b))
    for key, a, b, y in P["fb"]:
        im = card(key); it.append((im, (W - im.width) // 2, y - 30, a, b))
    return P, it, title_frames(*P["title"])


def outt(P, t):
    return t - sum(min(b, t) - a for a, b in P["cuts"] if t > a)


def mock(v):
    P, it, tf = build(v)
    evs = sorted({round(e, 2) for i in it for e in [i[4] - .12]})
    for a, b in P["cuts"]:
        evs = [e for e in evs if not a <= e < b]
    ts = [P["t0"] + .7, P["t0"] + 2.3] + [e for k, e in enumerate(evs) if k == 0 or e - evs[k - 1] > .3]
    shots = []
    for t in sorted(ts):
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", f"{S}raw/{v[1]}.mov", "-frames:v", "1",
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
        fr = Image.frombytes("RGB", (W, H), r.stdout).convert("RGBA")
        if P["t0"] <= t < P["t1"]:
            fr.alpha_composite(tf[min(len(tf) - 1, int((t - P["t0"]) / TYPE_DUR * (len(tf) - 1)))], (0, P["ty"]))
        for im, x, y, a, b in it:
            if a <= t < b:
                fr.alpha_composite(im, (x, y))
        o = outt(P, t)
        ImageDraw.Draw(fr).text((24, 1840), f"{int(o // 60)}:{o % 60:04.1f}", fill=(255, 235, 0), font=ImageFont.truetype(KALAM, 48), stroke_width=3, stroke_fill="black")
        shots.append(fr.convert("RGB").resize((432, 768), Image.LANCZOS))
    n = 5
    sheet = Image.new("RGB", (n * 432, math.ceil(len(shots) / n) * 768), "white")
    for i, s in enumerate(shots):
        sheet.paste(s, (i % n * 432, i // n * 768))
    sheet.save(f"{O}mockup_{v}.jpg", quality=88); print(v, len(shots), "still; panjang akhir", round(outt(P, P["end"]), 1), "s")


def tone(path, f0=((2093, 1), (3136, .45), (4186, .3), (5274, .15)), dur=1.6, dec=3.2, shim=.25, sr=48000):
    """tring (lalai) = bunyi sama macam video Sakura; ding = nota pendek tanpa shimmer."""
    t = np.arange(int(sr * dur)) / sr
    s = sum(a * np.sin(2 * np.pi * f * t) for f, a in f0) * np.exp(-t * dec) * (1 - np.exp(-t * 400)) * (1 + shim * np.sin(2 * np.pi * 9 * t))
    s = (s / np.abs(s).max() * .5 * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(s.tobytes())


def render(v):
    P, it, tf = build(v)
    tone(O + "tring.wav"); tone(O + "ding.wav", ((1568, 1), (3136, .35), (4704, .12)), 1.0, 5, 0)
    dur = float(os.environ.get("LIMIT", P["end"]))
    args = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-t", f"{dur}", "-i", f"{S}raw/{v[1]}.mov"]
    for k, im in enumerate(tf):
        im.save(f"{O}{v}_t{k:02d}.png")
    args += ["-framerate", f"{(len(tf) - 1) / TYPE_DUR:.4f}", "-i", f"{O}{v}_t%02d.png"]
    L = P["t1"] - P["t0"]
    fc = ["[0:v]fps=30,setsar=1[b]",
          f"[1:v]fps=30,tpad=stop_mode=clone:stop_duration={L - TYPE_DUR:.2f},format=rgba,fade=t=out:st={L - .3:.2f}:d=0.3:alpha=1,setpts=PTS+{P['t0']}/TB[ti]",
          f"[b][ti]overlay=0:{P['ty']}:eof_action=pass:enable='between(t,{P['t0']},{P['t1']})'[v]"]
    prev = "v"
    for k, (im, x, y, a, b) in enumerate(it):
        n = f"{O}{v}_i{k}.png"; im.save(n); d = b - a; fo = min(.2, d / 3)
        args += ["-loop", "1", "-framerate", "30", "-t", f"{d:.2f}", "-i", n]
        fc.append(f"[{k + 2}:v]format=rgba,fade=t=in:d=0.25:alpha=1,fade=t=out:st={d - fo:.2f}:d={fo:.2f}:alpha=1,setpts=PTS+{a:.3f}/TB[o{k}]")
        fc.append(f"[{prev}][o{k}]overlay=x={x}:y='{y}+24*max(0\\,1-(t-{a:.3f})/0.25)':eof_action=pass:enable='between(t,{a:.3f},{b:.3f})'[v{k}]"); prev = f"v{k}"
    cond = "+".join(f"between(t,{a},{b})" for a, b in P["cuts"])
    fc.append(f"[{prev}]select='not({cond})',setpts=N/30/TB[vo]")
    # potong audio dulu, baru campur bunyi supaya ekor tring/ding tak terpotong
    fc.append(f"[0:a]aresample=48000,asetnsamples=128,aselect='not({cond})',asetpts=N/SR/TB[a0]")
    snd = [("tring", P["t0"] + TYPE_DUR, .55)] + [("ding", f[1], .5) for f in P["fb"]]
    i0 = len(it) + 2
    for k, (n, t, vol) in enumerate(snd):
        args += ["-i", f"{O}{n}.wav"]; ms = int(outt(P, t) * 1000)
        fc.append(f"[{i0 + k}:a]volume={vol},adelay={ms}:all=1[s{k}]")
    fc.append("[a0]" + "".join(f"[s{k}]" for k in range(len(snd))) + f"amix=inputs={len(snd) + 1}:duration=first:normalize=0,alimiter=limit=0.97[ao]")
    open(f"{O}{v}_fc.txt", "w").write(";\n".join(fc))
    out = f"{O}MeryCode_Lip_Serum_{v}.mp4" if v != "v3" else f"{O}Live_EUFY_{v}.mp4"
    T_ = outt(P, dur); br = min(6000, int(28.5 * 8192 / T_ - 160))   # kekal bawah 30MB
    args += ["-filter_complex_script", f"{O}{v}_fc.txt", "-map", "[vo]", "-map", "[ao]", "-t", f"{T_:.2f}", "-c:v", "libx264",
             "-preset", os.environ.get("PRESET", "medium"), "-crf", "22", "-maxrate", f"{br}k", "-bufsize", f"{br * 2}k", "-pix_fmt", "yuv420p", "-r", "30",
             "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out]
    subprocess.run(args, check=True); print(out)


def audio(v):
    cuts = snap(v); cond = "+".join(f"between(t,{a},{b})" for a, b in cuts)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-t", str(PLANS[v]["end"]), "-i", f"{S}raw/{v[1]}.mov", "-af",
                    f"aresample=16000,asetnsamples=64,aselect='not({cond})',asetpts=N/SR/TB", "-ac", "1", f"{S}c_{v}.wav"], check=True)


if __name__ == "__main__":
    {"mock": mock, "render": render, "audio": audio}[sys.argv[2]](sys.argv[1])
