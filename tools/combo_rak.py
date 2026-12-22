# 2 video gabungan Rak Bertingkat Kukuh. Guna: WORK=<folder> python3 tools/combo_rak.py  -> mockup sahaja
# segs: (sumber, mula, tamat) - suara + gambar. Caption diambil automatik dari PLANS dalam edit_rak.py.
# over: (seg, mula, tamat [masa sumber], v2_mula, jenis, y_caption) - v2 dimutekan. "full" = tutup skrin, "bubble" = v2 penuh + muka Wani dalam bulatan.
import math, subprocess
from concurrent.futures import ThreadPoolExecutor
from edit_rak import *
COMBO = {
 "gabung1": dict(ty=500, segs=[("v3", 42.75, 50.72), ("v4", 6.75, 17.25), ("v1", 22.4, 27.12), ("v4", 21.25, 29.72), ("v1", 4.15, 10.42), ("v1", 33.42, 38.75), ("v1", 42.15, 45.35)],
   over=[(1, 7.35, 11.55, 25.6, "full", 880), (3, 25.65, 29.72, 39.3, "full", 880), (5, 33.42, 38.75, 20.6, "full", 790)],
   caps=[], fb=[(5, "mantap", 34.8, 38.7, 1060)]),
 "gabung2": dict(ty=560, segs=[("v3", 1.25, 7.7), ("v3", 7.75, 17.4), ("v3", 17.45, 23.4), ("v4", 38.05, 45.35), ("v1", 33.42, 38.75), ("v4", 49.55, 55.5), ("v4", 55.65, 61.58), ("v4", 63.5, 64.78)],
   over=[(0, 1.25, 4.2, 14.6, "full", 880), (1, 10.05, 13.95, 40.2, "full", 880), (3, 38.05, 45.35, 18.0, "bubble", 760)],
   caps=[(5, "Bukan satu", 0, 50.2, 52.5), (5, "Tapi ada TIGA!", 1, 51.2, 52.5, "🤩", 1),
         (5, "Rak pertama", 0, 52.7, 55.5, "☝️"), (5, "Rak kedua", 1, 53.9, 55.5, "✌️"), (5, "Rak ketiga", 2, 54.8, 55.5, "🤩")], fb=[]),
}
def grab(v, t):
    r = subprocess.run(["ffmpeg", "-v", "error", "-threads", "1", "-ss", f"{t:.3f}", "-i", S + f"raw/{v}.mov", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
    return Image.frombytes("RGB", (W, H), r.stdout).convert("RGBA")
def items(C, i):
    v, a, b = C["segs"][i]; P = PLANS[v]
    caps = [c for c in P["caps"] if c[2] >= a and c[3] <= b + .1] + [c[1:] for c in C["caps"] if c[0] == i]
    fb = [f for f in P["fb"] if f[1] >= a and f[2] <= b] + [f[1:] for f in C["fb"] if f[0] == i]
    return caps, fb
def shot(C, i, t):
    v, a, b = C["segs"][i]; o = sum(y - x for _, x, y in C["segs"][:i]) + t - a
    fr = grab(v, t); y0 = PLANS[v]["y"]
    for si, x, y, bs, kind, cy in C["over"]:
        if si == i and x <= t < y:
            y0 = cy; bg = grab("v2", bs + t - x)
            if kind == "bubble":
                d = 400; f = fr.crop((190, 480, 830, 1120)).resize((d, d), Image.LANCZOS)
                m = Image.new("L", (d * 2, d * 2)); ImageDraw.Draw(m).ellipse((0, 0, d * 2 - 1, d * 2 - 1), fill=255)
                ImageDraw.Draw(bg).ellipse((332, 1032, 332 + d + 16, 1032 + d + 16), fill="white")
                bg.paste(f, (340, 1040), m.resize((d, d), Image.LANCZOS))
            fr = bg
    if T0 <= o < TEND:
        im = title(min(len(TITLE), int((o - T0) / TYPE * len(TITLE)))); fr.alpha_composite(im, ((W - im.width) // 2, C["ty"]))
    caps, fb = items(C, i)
    for c in caps:
        txt, slot, x, y, em, yel = (tuple(c) + (None, 0))[:6] if len(c) < 6 else c
        if x <= t < y: im = cap(txt, em, YEL if yel else WHITE); fr.alpha_composite(im, ((W - im.width) // 2, y0 + slot * 82))
    for k, x, y, fy in fb:
        if x <= t < y: im = FB[k](); fr.alpha_composite(im, ((W - im.width) // 2, fy))
    ImageDraw.Draw(fr).text((24, 24), f"{o:.1f}s", fill="white", font=ImageFont.truetype(FONT, 46), stroke_width=4, stroke_fill="black")
    return fr.convert("RGB").resize((540, 960), Image.LANCZOS)
if __name__ == "__main__":
  for n, C in COMBO.items():
      print(n, "%.1fs" % sum(b - a for _, a, b in C["segs"])); s = C["segs"][0][1]; ts = {(0, s + .9), (0, s + 2.2)}
      for i in range(len(C["segs"])):
          caps, fb = items(C, i); ts |= {(i, round(c[3] - .2, 2)) for c in caps} | {(i, round(f[2] - .2, 2)) for f in fb}
          print(" ", C["segs"][i], [c[0] for c in caps], [f[0] for f in fb])
      with ThreadPoolExecutor(4) as ex: fr = list(ex.map(lambda q: shot(C, *q), sorted(ts)))
      sh = Image.new("RGB", (5 * 540, math.ceil(len(fr) / 5) * 960), "white")
      for i, f in enumerate(fr): sh.paste(f, (i % 5 * 540, i // 5 * 960))
      sh.save(O + f"mockup_{n}.jpg", quality=86)
