# Baby Carrier Horigen 3 in 1 (Wani) — caption Kalam kiri/kanan/atas, B-roll overlay, intro typing + bunyi "tring".
# Guna:  WORK=/path/work/ python tools/render_horigen.py mock   -> still mockup sahaja (mock/*.jpg)
#        WORK=/path/work/ python tools/render_horigen.py render -> render penuh
# WORK perlu: raw/c.mov (main, Wani bercakap), raw/a.mov + raw/b.mov (B-roll), fonts/Kalam-Bold.ttf
import os, sys, subprocess, wave, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = os.environ.get("WORK", "./work/"); O = S + "ovh/"; os.makedirs(O, exist_ok=True)
MODE = sys.argv[1] if len(sys.argv) > 1 else "mock"
FONT = S + "fonts/Kalam-Bold.ttf"
INK = (40, 36, 40); ACC = (214, 51, 108)   # tulisan gelap + kata kunci pink

# ---------- potong delay (masa sumber c.mov) ----------
# (mula, tamat, zoom) — zoom >1 = punch-in sikit untuk sorok jump cut
KEEP = [(0.30, 10.34, 1.0), (11.24, 16.72, 1.0), (17.02, 32.10, 1.0), (35.90, 49.55, 1.0), (53.80, 67.00, 1.08)]
# dibuang: "dan macam biasa lah", jeda, "So kalau nak dukung... tak rasa berat sangat lah",
#          "Jadi bila kita letak dekat belakang... tak ada" (ulang maksud "tak sakit bahu")
def T(t):  # masa sumber -> masa output
    o = 0
    for a, b, _ in KEEP:
        if t <= b: return o + max(0, t - a)
        o += b - a
    return o
DUR = T(67.0)

# ---------- teks ----------
D = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
def text_img(lines, sz=56, align="l"):
    """lines: senarai baris; setiap baris = senarai (teks, warna). Tanpa kotak, glow putih lembut."""
    f = ImageFont.truetype(FONT, sz); lh = int(sz * 1.25)
    ws = [sum(D.textlength(t, font=f) for t, _ in ln) for ln in lines]
    W = int(max(ws)) + 60; H = lh * len(lines) + 40
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); glow = im.copy()
    for pass_, layer in (("g", glow), ("t", im)):
        d = ImageDraw.Draw(layer)
        for i, ln in enumerate(lines):
            x = 30 + {"l": 0, "c": (max(ws) - ws[i]) / 2, "r": max(ws) - ws[i]}[align]; y = 20 + i * lh + lh / 2
            for t, c in ln:
                if pass_ == "g": d.text((x, y), t, font=f, fill=(255, 255, 255, 235), anchor="lm", stroke_width=7, stroke_fill=(255, 255, 255, 235))
                else: d.text((x, y), t, font=f, fill=c, anchor="lm")
                x += D.textlength(t, font=f)
    out = glow.filter(ImageFilter.GaussianBlur(6)); out.alpha_composite(glow.filter(ImageFilter.GaussianBlur(2)))
    out.alpha_composite(im); return out
def L(*parts):  # satu baris; "*kata*" = warna kunci
    import re
    ln = []
    for p in parts:
        for i, seg in enumerate(re.split(r"\*", p)):
            if seg: ln.append((seg, ACC if i % 2 else INK))
    return ln

# ---------- caption (masa sumber, ikut word timestamps) ----------
# pos: ("l"|"r"|"c", y)   l = kiri (x=40), r = kanan (rapat x=1040), c = tengah atas
P = []
def cap(lines, pos, a, b, sz=56): P.append((text_img(lines, sz, pos[0]), pos, a, b))
YL = 420  # paras asas kiri/kanan (tepi kepala, atas lukisan)
# list "boleh..." keluar satu-satu, kiri
cap([L("*Front* facing")],        ("l", YL),       8.20, 12.70)
cap([L("Pikul *belakang*")],      ("l", YL + 78),  9.40, 12.70)
cap([L("Facing ke *dalam*")],     ("l", YL + 156), 11.50, 12.70)
# kain
cap([L("Kain *lembut*")],         ("r", YL),       14.00, 16.70)
cap([L("Tak *panas*")],           ("r", YL + 78),  15.62, 16.70)
cap([L("Tampung sehingga *12kg*")], ("c", 420),    18.12, 20.30)
cap([L("Hayla dah *12.8kg*,"), L("still boleh pakai!")], ("c", 420), 21.00, 24.10)   # atas B-roll
# kata husband (atas B-roll)
cap([L("Kurang *tekanan*")],      ("r", YL),       29.38, 32.20)
cap([L("Kurang *beban*")],        ("r", YL + 78),  30.84, 32.20)
cap([L("Lagi *selesa*")],         ("l", YL),       36.00, 37.95)
cap([L("Lagi *ringan*")],         ("l", YL + 78),  37.00, 37.95)
cap([L("Kain *tebal*,"), L("tapi tak panas")], ("c", 420), 39.94, 41.70)
cap([L("Ada *jaring*"), L("tampung kepala baby")], ("l", YL), 42.62, 47.40)
cap([L("Tali pun *tebal*")],      ("r", YL),       48.24, 49.70)
cap([L("Tak sakit *bahu*")],      ("r", YL),       55.96, 58.30)
cap([L("Tak *lenguh* bahu")],     ("r", YL + 78),  57.20, 58.30)
cap([L("*Berkualiti*")],          ("c", 420),      60.94, 63.40)
cap([L("Harga *tak mahal*")],     ("c", 498),      61.82, 63.40)
cap([L("Baby Carrier *Horigen*")], ("c", 440),     64.64, 66.90)

# ---------- doodle contoh dukung belakang (ilustrasi, bukan footage) ----------
def doodle_back(scale=1.0):
    k = 4; W, H = 300, 400; im = Image.new("RGBA", (W*k, H*k), (0,0,0,0)); d = ImageDraw.Draw(im)
    P_ = lambda pts: [(x*k, y*k) for x, y in pts]; lw = 7*k; ink = INK + (255,)
    def ln(pts): d.line(P_(pts), fill=ink, width=lw, joint="curve"); [d.ellipse(((x-3.5)*k,(y-3.5)*k,(x+3.5)*k,(y+3.5)*k), fill=ink) for x, y in (pts[0], pts[-1])]
    def circ(cx, cy, r, fill): d.ellipse(((cx-r)*k,(cy-r)*k,(cx+r)*k,(cy+r)*k), fill=fill, outline=ink, width=lw)
    ln([(162,262),(152,365),(138,368)]); ln([(196,262),(208,365),(224,368)])               # kaki
    d.rounded_rectangle((148*k,108*k,206*k,270*k), radius=24*k, fill=(255,255,255,255), outline=ink, width=lw)  # badan
    circ(178, 70, 32, (250,226,205,255))                                                    # kepala
    d.rounded_rectangle((80*k,118*k,152*k,226*k), radius=26*k, fill=(150,150,158,255), outline=ink, width=lw)  # panel carrier
    circ(116, 100, 24, (250,226,205,255))                                                   # kepala baby
    ln([(92,212),(78,246)]); ln([(140,220),(160,248)])                                     # kaki baby
    ln([(128,122),(168,112),(204,170)])                                                     # tali bahu
    d.rounded_rectangle((80*k,214*k,210*k,232*k), radius=8*k, fill=(150,150,158,255), outline=ink, width=lw-2*k)  # tali pinggang
    ln([(204,132),(226,190),(204,214)])                                                     # tangan
    im = im.resize((int(W*scale), int(H*scale)), Image.LANCZOS)
    g = Image.new("RGBA", (im.width+40, im.height+40), (0,0,0,0)); a = im.split()[3]
    halo = Image.new("RGBA", g.size, (255,255,255,0)); m = Image.new("L", g.size, 0); m.paste(a, (20,20))
    m = m.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(5)); halo.putalpha(m.point(lambda v: min(235, v*2)))
    g.alpha_composite(halo); g.alpha_composite(im, (20,20)); return g
def photo_card(path, w=300):
    im = Image.open(path).convert("RGBA"); im = im.resize((w, int(w * im.height / im.width)), Image.LANCZOS)
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=28, fill=255); im.putalpha(m)
    lab = text_img([[("gambar hiasan", INK)]], 26, "c")
    g = Image.new("RGBA", (w + 40, im.height + 40 + lab.height - 20), (0, 0, 0, 0))
    sh = Image.new("RGBA", g.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((20, 26, 20 + w, 26 + im.height), radius=28, fill=(0, 0, 0, 90))
    g.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); g.alpha_composite(im, (20, 20))
    g.alpha_composite(lab, ((g.width - lab.width) // 2, 20 + im.height - 14)); return g
DOODLE = (photo_card(S + "img/back.png", 230), (640, 360), 9.40, 12.70)   # (img, (x,y), mula, tamat) masa sumber

# ---------- intro tajuk: typing ----------
TITLE = ["Baby Carrier", "Horigen 3 in 1"]; TSZ = 74; TY = 300
T_START, CPS = 0.35, 16.0           # masa sumber mula taip, aksara/saat
T_END = 3.45                        # hilang sebelum "Yang wani tengah pegang"
def title_frames():
    full = "\n".join(TITLE); fr = []
    for k in range(1, len(full) + 1):
        part = full[:k].split("\n"); caret = "|" if k < len(full) else ""
        rows = [L(part[0])] + ([[(part[1], ACC)]] if len(part) > 1 else [])
        rows[-1] = rows[-1] + ([(caret, INK)] if caret else [])
        # buang baris kosong (selepas \n tepat)
        rows = [[x for x in r if x[0]] or [(" ", INK)] for r in rows]
        fr.append(rows)
    return fr
TF = title_frames(); t_done = T_START + len(TF) / CPS   # masa "tring"

# ---------- B-roll (masa sumber main: [a,b), fail, mula dalam fail) ----------
BROLL = [
    (20.40, 24.10, "a", 13.0),   # "tengok tu Hayla dah 12.8kg, still boleh pakai"
    (26.40, 32.10, "b",  7.8),   # husband: kurang tekanan, kurang beban
    (35.90, 37.95, "b", 13.5),   # rasa lagi selesa, lagi ringan
]

def pos_xy(im, pos):
    side, y = pos
    x = {"l": 90, "r": 1080 - im.width - 170,   # zon selamat TikTok (crop tepi + butang kanan)
         "c": (1080 - im.width) // 2}[side]
    return x, y - 20

# ---------- mockup ----------
def frame_at(t_src):
    for a, b, f, off in BROLL:
        if a <= t_src < b: src, ts = S + f"raw/{f}.mov", off + (t_src - a); break
    else: src, ts = S + "raw/c.mov", t_src
    p = O + "_f.png"; z = 1.0
    if src.endswith("c.mov"): z = next((zz for a, b, zz in KEEP if a <= t_src <= b), 1.0)
    vf = f"scale={int(1080*z)//2*2}:{int(1920*z)//2*2},crop=1080:1920"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ts:.3f}", "-i", src, "-frames:v", "1", "-vf", vf, p], check=True)
    return Image.open(p).convert("RGBA")
def mock():
    md = S + "mock/"; os.makedirs(md, exist_ok=True); shots = []
    # tajuk: separuh taip + penuh
    for t in (T_START + len(TF) * 0.5 / CPS, t_done + 0.3):
        k = min(len(TF) - 1, int((t - T_START) * CPS)); im = frame_at(t)
        ti = text_img(TF[k], TSZ, "c"); im.alpha_composite(ti, ((1080 - ti.width) // 2, TY - 20)); shots.append((t, im))
    # setiap kumpulan caption, ambil masa caption terakhir dalam kumpulan keluar
    seen = []
    for _, _, a, b in P:
        t = min(b - 0.1, a + 0.4)
        if any(abs(t - s) < 0.05 for s in seen): continue
        seen.append(t)
    for t in seen:
        im = frame_at(t)
        for ci, pos, a, b in P:
            if a <= t < b: im.alpha_composite(ci, pos_xy(ci, pos))
        if DOODLE[2] <= t < DOODLE[3]: im.alpha_composite(DOODLE[0], DOODLE[1])
        shots.append((t, im))
    for i, (t, im) in enumerate(shots):
        im = im.convert("RGB"); ImageDraw.Draw(im).text((20, 1860), f"{T(t):05.2f}s", fill="red", font=ImageFont.truetype(FONT, 40))
        im.save(md + f"m{i:02d}.jpg", quality=88)
    # contact sheet
    th = [Image.open(md + f"m{i:02d}.jpg").resize((360, 640)) for i in range(len(shots))]
    cols = 6; rows = (len(th) + cols - 1) // cols; sh = Image.new("RGB", (cols * 360, rows * 640), "white")
    for i, im in enumerate(th): sh.paste(im, ((i % cols) * 360, (i // cols) * 640))
    sh.save(S + "mockup_sheet.jpg", quality=85); print(len(shots), "mockup ->", md)

# ---------- bunyi tring ----------
def tring(path, sr=48000):
    t = np.arange(int(sr * 1.6)) / sr; y = np.zeros_like(t)
    for f, amp, dec in [(2637, 1.0, 2.2), (3951, 0.55, 3.0), (5274, 0.35, 4.0), (7902, 0.15, 6.0)]:
        y += amp * np.sin(2 * np.pi * f * t) * np.exp(-dec * t)
    y2 = np.zeros_like(y); d = int(sr * 0.07)    # ketuk kedua kecil -> "tri-nggg"
    y2[d:] = 0.5 * y[:-d]; y = (y + y2) * (1 + 0.25 * np.sin(2 * np.pi * 7 * t))  # shimmer
    y *= np.minimum(1, t / 0.004); y = y / np.abs(y).max() * 0.35
    s = (np.stack([y, y], 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(s.tobytes())

# ---------- render ----------
def render():
    items = []  # (png, x, y, a_out, b_out, anim)
    full = len(TF)
    for k, rows in enumerate(TF):
        a = T(T_START + k / CPS); b = T(T_START + (k + 1) / CPS) if k < full - 1 else T(T_END)
        ti = text_img(rows, TSZ, "c"); n = O + f"t{k}.png"; ti.save(n)
        items.append((n, (1080 - ti.width) // 2, TY - 20, a, b, "fadeout" if k == full - 1 else "none"))
    for i, (ci, pos, a, b) in enumerate(P):
        n = O + f"c{i}.png"; ci.save(n); x, y = pos_xy(ci, pos); items.append((n, x, y, T(a), T(b), "pop"))
    DOODLE[0].save(O + "doodle.png"); items.append((O + "doodle.png", DOODLE[1][0], DOODLE[1][1], T(DOODLE[2]), T(DOODLE[3]), "pop"))
    tring(O + "tring.wav")
    args = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", S + "raw/c.mov"]
    fc = []; vs = []; aus = []
    for i, (a, b, z) in enumerate(KEEP):
        fc.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,fps=30,scale={int(1080*z)//2*2}:{int(1920*z)//2*2},crop=1080:1920,setsar=1[v{i}]")
        fc.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b-a-0.03:.3f}:d=0.03[a{i}]")
        vs.append(f"[v{i}][a{i}]")
    fc.append("".join(vs) + f"concat=n={len(KEEP)}:v=1:a=1[base][aud]"); prev = "base"; idx = 1
    for j, (a, b, f, off) in enumerate(BROLL):
        d = b - a; args += ["-ss", f"{off}", "-t", f"{d:.3f}", "-i", S + f"raw/{f}.mov"]
        fc.append(f"[{idx}:v]fps=30,scale=1080:1920,setsar=1,setpts=PTS-STARTPTS+{T(a):.3f}/TB[br{j}]")
        fc.append(f"[{prev}][br{j}]overlay=0:0:eof_action=pass:enable='between(t,{T(a):.3f},{T(b):.3f})'[bv{j}]"); prev = f"bv{j}"; idx += 1
    for i, (n, x, y, a, b, anim) in enumerate(items):
        d = max(0.04, b - a); args += ["-loop", "1", "-framerate", "30", "-t", f"{d:.3f}", "-i", n]
        flt = "format=rgba"
        if anim == "pop": flt += f",fade=t=in:st=0:d=0.25:alpha=1,fade=t=out:st={d-0.2:.3f}:d=0.2:alpha=1"
        if anim == "fadeout": flt += f",fade=t=out:st={d-0.3:.3f}:d=0.3:alpha=1"
        fc.append(f"[{idx}:v]{flt},setpts=PTS+{a:.3f}/TB[o{i}]")
        ye = f"'{y}+18*max(0\\,1-(t-{a:.3f})/0.25)'" if anim == "pop" else f"{y}"
        fc.append(f"[{prev}][o{i}]overlay=x={x}:y={ye}:eof_action=pass:enable='between(t,{a:.3f},{b:.3f})'[x{i}]"); prev = f"x{i}"; idx += 1
    args += ["-i", O + "tring.wav"]
    fc.append(f"[{idx}:a]adelay={int(T(t_done)*1000)}|{int(T(t_done)*1000)}[tr];[aud][tr]amix=inputs=2:duration=first:normalize=0[am]")
    open(S + "fc_h.txt", "w").write(";\n".join(fc))
    args += ["-filter_complex_script", S + "fc_h.txt", "-map", f"[{prev}]", "-map", "[am]", "-c:v", "libx264", "-preset", "medium",
             "-crf", "22", "-maxrate", "3600k", "-bufsize", "7200k", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", S + "Horigen_3in1_v1.mp4"]
    subprocess.run(args, check=True)

if __name__ == "__main__":
    print(f"durasi output ~{DUR:.2f}s, tring @ {T(t_done):.2f}s")
    mock() if MODE == "mock" else render()
