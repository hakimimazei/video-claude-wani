# HINS Bottle Brush Set: cut + caption kiri/kanan + intro typing + bunyi tring
# Guna: WORK=<folder> python3 render_hins.py mock   -> mockup still sahaja
#       WORK=<folder> python3 render_hins.py render -> render video penuh
#       VER=v2 -> versi 2 (hook tekan sabun keluar buih dulu, pull in, baru intro tajuk)
#       VER=v3 -> versi pendek ~28s (hook 3 berus, flash putih, Fredoka, zoom perlahan + punch zoom)
import sys, os, subprocess, wave, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = os.environ.get("WORK", "./work/")
VER = os.environ.get("VER", "v1")
O = S + f"ov_{VER}/"; os.makedirs(O, exist_ok=True)
RAW = S + "raw/raw.mov"
def F(w, sz):  # v1 Poppins, v2 Nunito (lebih bulat)
    if VER == "v1": return ImageFont.truetype(S + f"fonts/Poppins-{w}.ttf", sz)
    if VER == "v3": return ImageFont.truetype(S + f"fonts/Fredoka-{w}.ttf", int(sz * 1.08))
    return ImageFont.truetype(S + f"fonts/Nunito-{ {600: 700, 700: 800}[w] }.ttf", int(sz * 1.08))

# ---------- cut (masa sumber) ----------
EDL = [(0.00, 9.15), (10.50, 13.30), (13.62, 23.30), (23.58, 29.72), (30.02, 32.95),
       (33.80, 35.15), (36.70, 41.65), (46.05, 54.95), (67.80, 69.62), (73.98, 76.42), (79.05, 85.45)]
if VER == "v2":  # hook: tekan sabun keluar buih, kemudian intro
    EDL = [(31.05, 32.95), (33.80, 35.15), (0.00, 9.15), (10.50, 13.30), (13.62, 23.30), (23.58, 29.72),
           (36.70, 41.65), (46.05, 54.95), (67.80, 69.62), (73.98, 76.42), (79.05, 85.45)]
if VER == "v3":
    EDL = [(14.85, 18.38), (0.00, 5.12), (10.50, 13.30), (13.62, 14.75), (25.62, 29.72), (30.02, 32.95), (33.80, 35.15),
           (36.70, 38.58), (67.80, 69.62), (79.05, 85.45)]
def m(t):  # masa sumber -> masa output (EDL boleh tak ikut urutan)
    acc = 0
    for a, b in EDL:
        if a <= t <= b: return acc + t - a
        acc += b - a
    nxt = min((a for a, b in EDL if a > t), default=None)
    return m(nxt) if nxt is not None else acc
DUR = sum(b - a for a, b in EDL)

# ---------- teks ----------
D = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
def wrap(txt, f, maxw):
    lines, cur = [], ""
    for w in txt.split():
        t = (cur + " " + w).strip()
        if D.textlength(t, font=f) > maxw and cur: lines.append(cur); cur = w
        else: cur = t
    return lines + [cur]
def text_img(txt, sz=40, w=600, align="left", maxw=330):
    f = F(w, sz); lines = wrap(txt, f, maxw); lh = int(sz * 1.25)
    W = int(max(D.textlength(l, font=f) for l in lines)) + 40; H = lh * len(lines) + 30
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for i, l in enumerate(lines):
        lw = D.textlength(l, font=f); x = 20 if align == "left" else W - 20 - lw
        y = 15 + i * lh
        if VER == "v3":  # terbalik: tulisan hitam, outline putih
            ImageDraw.Draw(sh).text((x + 2, y + 4), l, font=f, fill=(0, 0, 0, 90), stroke_width=5, stroke_fill=(0, 0, 0, 90))
            ImageDraw.Draw(im).text((x, y), l, font=f, fill=(20, 20, 20), stroke_width=5, stroke_fill="white")
            continue
        ImageDraw.Draw(sh).text((x + 2, y + 4), l, font=f, fill=(0, 0, 0, 200))
        ImageDraw.Draw(im).text((x, y), l, font=f, fill="white", stroke_width=2 if VER == "v1" else 3, stroke_fill=(15, 15, 15))
    sh = sh.filter(ImageFilter.GaussianBlur(5)); sh.alpha_composite(im); return sh

L, R = "L", "R"
# (mula_sumber, tamat_sumber, teks, sisi, y)
CAP = [
    (2.80, 6.00, "Travel friendly", L, 600),
    (3.70, 6.00, "Harga rahmah", R, 600),
    (6.00, 9.15, "Ada di beg kuning", L, 560),
    (12.00, 13.30, "Siap ada sabun", R, 600),
    (17.40, 25.70, "3 berus 1 set", R, 560),
    (18.70, 25.70, "Berus botol", R, None),
    (21.20, 25.70, "Berus puting", R, None),
    (23.60, 25.70, "Berus celah", R, None),
    (27.90, 29.72, "Sabun dalam berus", L, 600),
    (31.10 if VER == "v1" else 31.40, 35.15, "Tekan, terus berbuih", L, 600),
    (36.70, 38.50, "Senang bawa travel", R, 600),
    (39.30, 41.65, "Tak perlu sabun lain", R, 600),
    (46.60, 52.10, "Sesuai untuk:", L, 560),
    (47.50, 52.10, "Balik kampung", L, None),
    (48.50, 52.10, "Vacation", L, None),
    (53.50, 54.95, "Satu set dah cukup", R, 600),
    (68.50, 76.42, "Sabun wangi & lembut", L, 600),
    (74.60, 76.42, "Sesuai botol susu baby", L, None),
    (82.80, 85.45, "Wajib ada satu!", R, 600),
    (83.70, 85.45, "Senang bawa travel", R, None),
]
if VER == "v3":  # zigzag: kiri atas / kanan bawah
    CAP = [
        (16.00, 18.38, "Bukan 1 berus...", R, 640),
        (17.40, 18.38, "tapi 3 berus!", R, None),
        (2.80, 5.12, "Travel friendly", L, 640),
        (3.70, 5.12, "Harga rahmah", R, 860),
        (13.62, 14.75, "Siap ada sabun", L, 640),
        (27.90, 29.72, "Sabun dalam berus", R, 860),
        (31.10, 35.15, "Tekan je", L, 640),
        (33.80, 35.15, "terus berbuih", L, None),
        (36.70, 38.58, "Convenient untuk travel", L, 860),
        (68.50, 69.62, "Sabun wangi", R, 640),
        (82.50, 85.45, "Wajib ada satu!", L, 860),
    ]
items = []  # (png, x, y, a_out, b_out)
prev_bottom = 0
for k, (a, b, txt, side, y) in enumerate(CAP):
    if VER == "v2":  # kedudukan lain: sisi bertukar, lebih bawah (paras dagu/bahu)
        side = R if side == L else L
        if y is not None: y += 190
        side, y = {"Tekan, terus berbuih": (L, 790), "3 berus 1 set": (R, 740)}.get(txt, (side, y))
        if txt.startswith("Berus "): side = R
    im = text_img(txt, align="left" if side == L else "right")
    if y is None: y = prev_bottom - 8
    prev_bottom = y + im.height
    x = 30 if side == L else 1080 - 30 - im.width
    n = O + f"c{k}.png"; im.save(n); items.append((n, x, y, m(a), m(b), side))

# intro typing
TITLE = "HINS Bottle Brush Set"; T0, CH = (0.15, 0.055) if VER == "v1" else (m(0.0) + 0.1, 0.055)
HOLD = T0 + 2.75
TY = {"v1": 330, "v2": 400}.get(VER, 430)
full = text_img(TITLE, 66, 700, maxw=2000)
TW = full.width; TX = (1080 - TW) // 2
typing = []
for i in range(1, len(TITLE) + 1):
    if TITLE[i - 1] == " ": continue
    im = Image.new("RGBA", full.size, (0, 0, 0, 0)); part = text_img(TITLE[:i], 66, 700, maxw=2000)
    im.alpha_composite(part, (0, 0)); n = O + f"t{i}.png"; im.save(n)
    typing.append((n, T0 + (i - 1) * CH))
TEND = T0 + len(TITLE) * CH  # bunyi tring di sini

def tring(path, sr=48000):
    t = np.arange(int(sr * 1.6)) / sr; s = np.zeros_like(t)
    for f, a, d in [(1568, 1, 2.2), (2093, .6, 2.8), (3136, .35, 3.5), (4186, .2, 4.5)]:
        s += a * np.sin(2 * np.pi * f * t) * np.exp(-d * t) * (1 + 0.15 * np.sin(2 * np.pi * 7 * t))
    s *= np.minimum(1, t / 0.004) * 0.22 / np.abs(s).max() * 1.0
    w = wave.open(path, "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((s * 32767).astype(np.int16).tobytes()); w.close()
tring(S + "tring.wav")

def ease(t, a): return max(0, 1 - (t - a) / 0.25)
def mock(t, out):
    src = None; acc = 0
    for a, b in EDL:
        if t < acc + (b - a): src = a + t - acc; break
        acc += b - a
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{src:.3f}", "-i", RAW, "-frames:v", "1", O + "_f.png"], check=True)
    fr = Image.open(O + "_f.png").convert("RGBA")
    if T0 <= t < HOLD:
        cur = [n for n, s in typing if s <= t]
        if cur: fr.alpha_composite(Image.open(cur[-1]), (TX, TY))
    for n, x, y, a, b, sd in items:
        if a <= t < b:
            dx = 0 if VER != "v2" else int((-50 if sd == L else 50) * ease(t, a))
            dy = {"v1": 24, "v2": 0}.get(VER, -24) * ease(t, a)
            fr.alpha_composite(Image.open(n), (x + dx, int(y + dy)))
    fr.convert("RGB").save(out)

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "mock"
    print(f"durasi output: {DUR:.2f}s")
    if mode == "mock":
        os.makedirs(S + "mock", exist_ok=True)
        ts = [1.4, 2.0] + sorted({round(b - 0.15, 2) for _, _, _, a, b, _ in items})
        md = S + f"mock_{VER}/"; os.makedirs(md, exist_ok=True)
        ts = [T0 + 1.25, T0 + 1.9] + ts[2:]
        for i, t in enumerate(ts): mock(t, md + f"m{i:02d}_{t:05.2f}.jpg")
        sys.exit()
    # ---------- render ----------
    args = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", RAW, "-i", S + "tring.wav"]
    def zoom(i, a, b):  # v3: zoom perlahan ~8% selang in/out, punch zoom pada "wajib ada satu"
        if VER != "v3": return ""
        d = b - a; z = f"(1+0.08*t/{d:.2f})" if i % 2 == 0 else f"(1.08-0.08*t/{d:.2f})"
        if a <= 82.8 <= b: z = f"(1+0.03*t/{d:.2f}+0.12*min(1\\,max(0\\,(t-{82.8-a:.2f})/0.15)))"
        return f",scale=w='trunc(1080*{z}/2)*2':h='trunc(1920*{z}/2)*2':eval=frame,crop=1080:1920,setsar=1"
    fc = [f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,fps=30,scale=1080:1920{zoom(i, a, b)}[sv{i}];[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={b-a-0.012:.3f}:d=0.012[sa{i}]" for i, (a, b) in enumerate(EDL)]
    if VER != "v2":
        fc.append("".join(f"[sv{i}][sa{i}]" for i in range(len(EDL))) + f"concat=n={len(EDL)}:v=1:a=1[base][va]")
    else:  # pull in pada cut hook -> intro
        Tc = m(0.0); z = f"(1+0.28*pow(max(0\\,1-abs(t-{Tc:.3f})/0.35)\\,2))"
        fc.append("".join(f"[sv{i}][sa{i}]" for i in range(len(EDL))) + f"concat=n={len(EDL)}:v=1:a=1[cv][va]")
        fc.append(f"[cv]scale=w='trunc(1080*{z}/2)*2':h='trunc(1920*{z}/2)*2':eval=frame,crop=1080:1920,setsar=1[base]")
    fc += [
          f"[1:a]adelay={int(TEND*1000)}|{int(TEND*1000)},volume=1.0[tr]",
          "[va][tr]amix=inputs=2:duration=first:normalize=0[aout]"]
    prev = "base"; idx = 2
    ov = [(n, TX, TY, s, (typing[j + 1][1] if j + 1 < len(typing) else HOLD), False) for j, (n, s) in enumerate(typing)]
    ov += [(n, x, y, a, b, sd) for n, x, y, a, b, sd in items]
    if VER == "v3":  # flash putih pada cut hook -> intro
        Image.new("RGBA", (1080, 1920), (255, 255, 255, 255)).save(O + "flash.png"); Tc = m(0.0)
        ov.append((O + "flash.png", 0, 0, Tc - 0.12, Tc + 0.30, "F"))
    for n, x, y, a, b, anim in ov:
        d = b - a; args += ["-loop", "1", "-framerate", "30", "-t", f"{d:.2f}", "-i", n]
        fo = 0.2 if (anim or b == HOLD) else 0
        fi = 0.25 if anim else 0
        if anim == "F": fi, fo = 0.12, 0.28
        flt = f"[{idx}:v]format=rgba" + (f",fade=t=in:st=0:d={fi}:alpha=1" if fi else "") + (f",fade=t=out:st={d-fo:.2f}:d={fo}:alpha=1" if fo else "") + f",setpts=PTS+{a:.3f}/TB[o{idx}]"
        fc.append(flt)
        cap = anim in (L, R)
        ye = f"'{y}+24*max(0\\,1-(t-{a:.3f})/0.25)'" if (cap and VER == "v1") else f"'{y}-24*max(0\\,1-(t-{a:.3f})/0.25)'" if (cap and VER == "v3") else str(y)
        xe = f"'{x}{'-' if anim == L else '+'}50*max(0\\,1-(t-{a:.3f})/0.25)'" if (cap and VER == "v2") else str(x)
        fc.append(f"[{prev}][o{idx}]overlay=x={xe}:y={ye}:eof_action=pass:enable='between(t,{a:.3f},{b:.3f})'[v{idx}]")
        prev = f"v{idx}"; idx += 1
    open(S + "fc.txt", "w").write(";".join(fc))
    args += ["-filter_complex_script", S + "fc.txt", "-map", f"[{prev}]", "-map", "[aout]", "-c:v", "libx264", "-preset", "medium",
             "-crf", "25", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", S + ("HINS_Bottle_Brush_Set.mp4" if VER == "v1" else f"HINS_Bottle_Brush_Set_{VER}.mp4")]
    subprocess.run(args, check=True)
