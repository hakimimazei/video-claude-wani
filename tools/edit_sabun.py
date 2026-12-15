# Edit video review Sabun Dobi Sakura (Formula Japan)
# Guna: python3 tools/edit_sabun.py v1 mock   -> mockup still sahaja
#       python3 tools/edit_sabun.py v1 render -> render MP4
# WORK = folder kerja (raw/, w/, fonts/), FONT Kalam Bold.
import os, sys, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = os.environ.get("WORK", "./work/")
RAW, O = S + "raw/", S + "out/"
os.makedirs(O, exist_ok=True)
KALAM = S + "fonts/Kalam-Bold.ttf"
EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
D = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
W, H = 1080, 1920


def emoji(ch, size):
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), ch, font=EMO, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)


def cap(txt, sz=54, em=None, col=(255, 255, 255)):
    """Tulisan tangan Kalam, tiada kotak: putih + outline gelap nipis + bayang lembut."""
    f = ImageFont.truetype(KALAM, sz)
    bb = D.textbbox((0, 0), txt, font=f, anchor="ls")
    tw = bb[2] - bb[0]
    es = int(sz * 0.85)
    pad = 24
    w = tw + 2 * pad + (es + 12 if em else 0)
    h = int(sz * 1.75)
    base = int(h * 0.68)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((pad + 2, base + 4), txt, font=f, fill=(40, 20, 30, 190), anchor="ls",
                            stroke_width=4, stroke_fill=(40, 20, 30, 190))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(im).text((pad - bb[0], base), txt, font=f, fill=col, anchor="ls",
                            stroke_width=2, stroke_fill=(70, 35, 50))
    if em:
        e = emoji(em, es)
        im.alpha_composite(e, (pad + tw + 12, base - e.height + int(sz * 0.12)))
    return im


PINK = (255, 214, 232)


def title_frames(l1="Sabun Dobi Sakura", l2="Formula Japan", s1=72, s2=54):
    """Senarai (n_huruf_dipapar) -> imej. Typing satu-satu huruf."""
    full = l1 + l2
    out = []
    for n in range(len(full) + 1):
        a, b = full[:min(n, len(l1))], full[len(l1):n]
        im = Image.new("RGBA", (W, 260), (0, 0, 0, 0))
        for txt, sz, y, col in ((a, s1, 0, (255, 255, 255)), (b, s2, 104, PINK)):
            if not txt:
                continue
            c = cap(txt, sz, col=col)
            # jajar ikut lebar penuh supaya tak bergerak masa typing
            fw = cap(l1 if sz == s1 else l2, sz).width
            im.alpha_composite(c, ((W - fw) // 2, y))
        out.append(im)
    return out


def feedback_card(path, crop, marks, width=880):
    """Crop review sebenar dari screenshot, bucu bulat + bayang, highlight kuning pada ayat penting."""
    src = Image.open(path).convert("RGB")
    c = src.crop(crop).convert("RGBA")
    hl = Image.new("RGBA", c.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(hl)
    for (x0, y0, x1, y1) in marks:
        d.rounded_rectangle((x0 - crop[0], y0 - crop[1], x1 - crop[0], y1 - crop[1]), 8, fill=(255, 222, 60, 120))
    c = Image.alpha_composite(c, hl)
    # kabur avatar pengulas
    k = width / c.width
    c = c.resize((width, int(c.height * k)), Image.LANCZOS)
    m = Image.new("L", c.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, c.width - 1, c.height - 1), 28, fill=255)
    c.putalpha(m)
    out = Image.new("RGBA", (c.width + 60, c.height + 60), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((30, 38, 30 + c.width, 38 + c.height), 28, fill=(0, 0, 0, 110))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    out.alpha_composite(c, (30, 30))
    return out


def blur_avatar(path, boxes):
    im = Image.open(path).convert("RGB")
    for b in boxes:
        im.paste(im.crop(b).filter(ImageFilter.GaussianBlur(14)), b[:2])
    return im


# ---------- feedback (koordinat dalam piksel screenshot asal 1206x2622) ----------
FB = {}
fb1 = blur_avatar(RAW + "fb1", [(44, 672, 124, 752)]); fb1.save(O + "fb1_clean.png")
fb2 = blur_avatar(RAW + "fb2", [(44, 1116, 124, 1196)]); fb2.save(O + "fb2_clean.png")
# L**a Q**a: "pekat & tahan lama"
FB["pekat"] = feedback_card(O + "fb1_clean.png", (30, 660, 1176, 960), [(662, 790, 1074, 848)])
# n**e: "Time hujan basuh pun x bau kepam dalam rumah"
FB["kepam"] = feedback_card(O + "fb2_clean.png", (30, 1104, 1176, 1442), [(774, 1232, 1120, 1290), (44, 1286, 664, 1344)])

# ---------- pelan setiap video (masa = masa asal raw) ----------
# caption: (teks, x, y, mula, tamat, emoji, saiz)  x: "L" kiri, "R" kanan, "C" tengah, atau nombor piksel (jajar kiri)
L, R, C = "L", "R", "C"
SZ = 44
PLANS = {
 # V1: muka x~300-560, kepala y~525 -> ruang besar di kanan
 "v1": dict(
   cuts=[(8.62, 8.98), (30.12, 30.43)], end=42.95, title_y=330, top=410,
   broll=[("texture", 4.4, 6.0, 3.1)],          # (klip, mula_klip, mula_di_video, durasi)
   fb=[("kepam", 33.8, 40.1, 1120)],
   caps=[
     ("Bau hapak", L, 640, 3.6, 5.9, "❌"),
     ("Bau kepam", L, 720, 4.6, 5.9, "❌"),
     ("Formula Jepun", C, 760, 7.2, 9.1),
     ("5 in 1", C, "top", 9.9, 18.6, None, 54),
     ("Baju wangi", 610, 600, 11.9, 20.2),
     ("Baju bersih", 610, 680, 13.0, 20.2),
     ("Antibacterial", 610, 760, 14.0, 20.2),
     ("Warna tak luntur", 610, 840, 15.2, 20.2),
     ("Dah ada pelembut", 610, 920, 17.9, 20.2),
     ("Tak payah beli pelembut asing", C, "top", 18.7, 20.2),
     ("Bukan 1kg", R, 600, 22.0, 29.9, "❌"),
     ("Bukan 2kg", R, 680, 23.3, 29.9, "❌"),
     ("Dapat 5.2kg!", C, "top", 25.5, 29.9, None, 56),
     ("Tak sampai RM30", R, 780, 27.7, 29.9),
     ("Anti hapak", R, 600, 36.5, 40.1, "✅"),
     ("Anti kepam", R, 680, 37.6, 40.1, "✅"),
     ("Jemur dalam rumah pun okay", C, "top", 38.6, 40.1),
     ("Check beg kuning", C, "top", 40.2, 42.95, "👇"),
   ]),
 # V2: muka x~400-760, kepala y~520 -> ruang di kiri
 "v2": dict(
   cuts=[(16.2, 16.55)], end=37.75, title_y=330, top=410,
   broll=[("texture", 4.4, 4.0, 2.9)],
   fb=[("pekat", 29.7, 32.9, 1120)],
   caps=[
     ("Bau Sakura", L, 620, 3.0, 4.0, "🌸"),
     ("Harum semerbak", L, 700, 3.2, 4.0),
     ("Formula Jepun", C, 760, 5.1, 6.9),
     ("5 in 1", C, "top", 6.7, 19.2, None, 54),
     ("Tak sampai RM30", L, 640, 8.3, 10.9),
     ("Baju wangi", L, 600, 12.4, 23.2),
     ("Baju bersih", L, 680, 13.7, 23.2),
     ("Warna tak luntur", L, 760, 14.8, 23.2),
     ("Antibacterial", L, 840, 17.3, 23.2),
     ("Dah ada pelembut", L, 920, 18.4, 23.2),
     ("Tak perlu pelembut asing", C, "top", 19.3, 23.2),
     ("Bukan 1kg", L, 620, 24.0, 29.6, "❌"),
     ("Bukan 2kg", L, 700, 25.5, 29.6, "❌"),
     ("Dapat 5.2kg!", C, "top", 27.7, 29.6, None, 56),
     ("Sangat berbaloi", C, "top", 29.9, 32.9),
     ("Pekat & tahan lama", C, 1040, 30.6, 32.9),
     ("Check beg kuning", C, "top", 33.0, 35.4, "👇"),
     ("Beli 2 lagi jimat", L, 660, 35.5, 37.75),
   ]),
 # V3: muka x~400-700, kepala y~375 (lebih tinggi) -> tajuk & caption atas dinaikkan, senarai selang kiri/kanan
 "v3": dict(
   cuts=[], end=49.1, title_y=150, top=250,
   broll=[("texture", 4.4, 19.4, 2.35), ("buih", 125.0, 21.75, 3.25), ("buih", 132.0, 26.5, 2.3)],
   fb=[("pekat", 29.4, 32.6, 1120), ("kepam", 32.6, 35.7, 1120)],
   caps=[
     ("Bersih", L, 560, 3.0, 6.7, "✅"),
     ("Wangi", R, 560, 3.3, 6.7, "✅"),
     ("Tahan lama", L, 640, 3.6, 6.7, "✅"),
     ("5 in 1", C, "top", 6.9, 15.1, None, 54),
     ("Baju bersih", L, 560, 8.5, 18.4),
     ("Baju wangi", R, 560, 9.8, 18.4),
     ("Warna tak luntur", L, 640, 11.4, 18.4),
     ("Antibacterial", R, 640, 12.8, 18.4),
     ("Tak perlu pelembut", C, "top", 15.2, 18.4, "✅"),
     ("Letak sikit je", R, 700, 19.9, 21.7),
     ("Buih banyak", L, 700, 21.8, 25.0, "🫧"),
     ("Jimat", R, 780, 23.5, 25.0),
     ("Bau wangi", L, 560, 25.5, 26.5),
     ("Buih banyak", L, 700, 26.6, 28.8, "🫧"),
     ("Confirm bersih", R, 780, 27.8, 28.8, "✨"),
     ("Pekat & tahan lama", C, "top", 29.6, 32.6),
     ("Tak kepam walau jemur dalam rumah", C, "top", 32.7, 35.7),
     ("Bukan 1kg", L, 560, 38.0, 43.8, "❌"),
     ("Bukan 2kg", L, 640, 39.7, 43.8, "❌"),
     ("Dapat 5.2kg!", R, 560, 42.2, 43.8),
     ("Harga tak masuk akal", C, "top", 44.8, 46.5),
     ("Check beg kuning", C, "top", 46.5, 49.1, "👇"),
   ]),
}
TITLE_T0, TYPE_DUR, TITLE_END = 0.15, 1.5, 3.0
MARGIN = 30


def xpos(im, zone):
    if isinstance(zone, int):
        return zone - 24
    return MARGIN - 24 if zone == L else (W - MARGIN + 24 - im.width if zone == R else (W - im.width) // 2)


def build(vid):
    P = PLANS[vid]
    items = []  # (png, x, y, a, b, kind)
    for k, c in enumerate(P["caps"]):
        t, z, y, a, b = c[:5]
        em = c[5] if len(c) > 5 else None
        sz = c[6] if len(c) > 6 else SZ
        im = cap(t, sz, em)
        y = P["top"] if y == "top" else y
        n = f"{O}{vid}_c{k}.png"; im.save(n)
        items.append((n, xpos(im, z), y, a, b, "cap"))
    for k, (key, a, b, y) in enumerate(P["fb"]):
        im = FB[key]; n = f"{O}{vid}_fb{k}.png"; im.save(n)
        items.append((n, (W - im.width) // 2, y, a, b, "fb"))
    tf = title_frames()
    for k, im in enumerate(tf):
        im.save(f"{O}{vid}_t{k:02d}.png")
    return P, items, tf


def frame_at(vid, t, P):
    for clip, cs, a, d in P["broll"]:
        if a <= t < a + d:
            src, st = RAW + clip, cs + (t - a)
            break
    else:
        src, st = RAW + vid, t
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{st:.3f}", "-i", src, "-frames:v", "1",
                        "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
    return Image.frombytes("RGB", (W, H), r.stdout).convert("RGBA")


def mock(vid, times):
    P, items, tf = build(vid)
    shots = []
    for t in times:
        fr = frame_at(vid, t, P)
        if TITLE_T0 <= t < TITLE_END:
            n = min(len(tf) - 1, int((t - TITLE_T0) / TYPE_DUR * (len(tf) - 1)))
            fr.alpha_composite(tf[n], (0, P["title_y"]))
        for n, x, y, a, b, kind in items:
            if a <= t < b:
                fr.alpha_composite(Image.open(n), (x, y))
        d = ImageDraw.Draw(fr)
        d.text((20, 1860), f"{vid} t={t:.1f}s", fill=(255, 255, 0), font=ImageFont.truetype(KALAM, 40))
        shots.append(fr.convert("RGB").resize((360, 640), Image.LANCZOS))
    cols = 5
    rows = math.ceil(len(shots) / cols)
    sheet = Image.new("RGB", (cols * 360, rows * 640), "black")
    for i, s in enumerate(shots):
        sheet.paste(s, ((i % cols) * 360, (i // cols) * 640))
    p = f"{O}{vid}_mockup.jpg"; sheet.save(p, quality=88)
    print(p)


def tring(path, sr=48000):
    t = np.arange(int(sr * 1.6)) / sr
    env = np.exp(-t * 3.2) * (1 - np.exp(-t * 400))
    s = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((2093, 1), (3136, .45), (4186, .3), (5274, .15)))
    s *= env * (1 + 0.25 * np.sin(2 * np.pi * 9 * t))  # shimmer "tringgg~"
    s = (s / np.abs(s).max() * 0.5 * 32767).astype(np.int16)
    import wave
    w = wave.open(path, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(s.tobytes()); w.close()


def render(vid):
    P, items, tf = build(vid)
    tring(O + "tring.wav")
    end = P["end"]
    args = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-t", f"{end}", "-i", RAW + vid]
    fc, idx = [], 1
    fc.append(f"[0:v]fps=30,scale={W}:{H},setsar=1[base0]"); prev = "base0"
    for k, (clip, cs, a, d) in enumerate(P["broll"]):
        args += ["-ss", f"{cs}", "-t", f"{d}", "-i", RAW + clip]
        fc.append(f"[{idx}:v]fps=30,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,"
                  f"eq=brightness=0.02:saturation=1.05,format=rgba,fade=t=in:d=0.15:alpha=1,fade=t=out:st={d-0.15:.2f}:d=0.15:alpha=1,"
                  f"setpts=PTS+{a}/TB[br{k}]")
        fc.append(f"[{prev}][br{k}]overlay=eof_action=pass:enable='between(t,{a},{a+d})'[bb{k}]"); prev = f"bb{k}"; idx += 1
    # tajuk typing
    nT = len(tf)
    args += ["-framerate", f"{(nT-1)/TYPE_DUR:.4f}", "-i", f"{O}{vid}_t%02d.png"]
    hold = TITLE_END - TITLE_T0 - TYPE_DUR
    fc.append(f"[{idx}:v]fps=30,tpad=stop_mode=clone:stop_duration={hold:.2f},format=rgba,"
              f"fade=t=out:st={TITLE_END-TITLE_T0-0.3:.2f}:d=0.3:alpha=1,setpts=PTS+{TITLE_T0}/TB[ti]")
    fc.append(f"[{prev}][ti]overlay=x=0:y={P["title_y"]}:eof_action=pass:enable='between(t,{TITLE_T0},{TITLE_END})'[vt]"); prev = "vt"; idx += 1
    for k, (n, x, y, a, b, kind) in enumerate(items):
        d = b - a
        args += ["-loop", "1", "-framerate", "30", "-t", f"{d:.2f}", "-i", n]
        fo = min(0.2, d / 3)
        fc.append(f"[{idx}:v]format=rgba,fade=t=in:d=0.25:alpha=1,fade=t=out:st={d-fo:.2f}:d={fo:.2f}:alpha=1,setpts=PTS+{a:.3f}/TB[o{k}]")
        ye = f"'{y}+24*max(0\\,1-(t-{a:.3f})/0.25)'"
        fc.append(f"[{prev}][o{k}]overlay=x={x}:y={ye}:eof_action=pass:enable='between(t,{a:.3f},{b:.3f})'[v{k}]"); prev = f"v{k}"; idx += 1
    # audio + tring masa typing habis
    args += ["-i", O + "tring.wav"]
    td = int((TITLE_T0 + TYPE_DUR) * 1000)
    fc.append(f"[{idx}:a]adelay={td}|{td},volume=0.55[tr]")
    fc.append(f"[0:a][tr]amix=inputs=2:duration=first:normalize=0[am]")
    # potong delay
    if P["cuts"]:
        cond = "+".join(f"between(t,{a},{b})" for a, b in P["cuts"])
        fc.append(f"[{prev}]select='not({cond})',setpts=N/FRAME_RATE/TB[vout]")
        fc.append(f"[am]aselect='not({cond})',asetpts=N/SR/TB[aout]")
    else:
        fc.append(f"[{prev}]null[vout]"); fc.append("[am]anull[aout]")
    open(O + vid + "_fc.txt", "w").write(";\n".join(fc))
    out = O + f"Sabun_Dobi_Sakura_{vid}.mp4"
    args += ["-filter_complex_script", O + vid + "_fc.txt", "-map", "[vout]", "-map", "[aout]", "-t", f"{end}",
             "-c:v", "libx264", "-preset", "medium", "-crf", os.environ.get("CRF", "22"), "-pix_fmt", "yuv420p", "-r", "30",
             "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart", out]
    subprocess.run(args, check=True)
    print(out)


if __name__ == "__main__":
    vid, mode = sys.argv[1], sys.argv[2]
    if mode == "mock":
        P = PLANS[vid]
        ts = [0.6, 1.3, 2.4] + sorted({round(min(c[4] - 0.1, c[3] + 0.5), 2) for c in P["caps"]})
        ts += [a + d / 2 for _, _, a, d in P["broll"]] + [(a + b) / 2 for _, a, b, _ in P["fb"]]
        mock(vid, sorted(set(ts)))
    else:
        render(vid)
