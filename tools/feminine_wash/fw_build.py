import sys, os, json, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
from fw_cfg import VIDEOS, FB

W = "/tmp/claude-0/s/633356834694/scratchpad/fw/"
F = W + "F/"
OUT = W + "out/"; os.makedirs(OUT, exist_ok=True)
EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
D = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
PINK = (255, 120, 175)

def fnt(name, sz): return ImageFont.truetype(F + name, sz)

def emoji(ch, size):
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), ch, font=EMO, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)

def shadowed(layer, blur=6, off=(0, 4), alpha=150):
    a = layer.split()[3]
    sh = Image.new("RGBA", layer.size, (30, 10, 20, 0)); sh.putalpha(a.point(lambda v: v * alpha // 255))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    out = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    out.alpha_composite(sh, off); out.alpha_composite(layer)
    return out

# ---- thumbnails bahan (dari IMG_7758) ----
ING = Image.open(W + "fb/IMG_7758.png").convert("RGB")
TH = {"pre": (140, 316, 395, 497), "tea": (140, 528, 395, 710), "lotus": (140, 740, 395, 921)}
def thumb(key, s=92):
    x0, y0, x1, y1 = TH[key]; cx, cy = (x0 + x1) // 2, (y0 + y1) // 2; r = min(x1 - x0, y1 - y0) // 2 - 4
    im = ING.crop((cx - r, cy - r, cx + r, cy + r)).resize((s, s), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (s * 4, s * 4), 0); ImageDraw.Draw(m).ellipse((0, 0, s * 4 - 1, s * 4 - 1), fill=255)
    im.putalpha(m.resize((s, s), Image.LANCZOS))
    ring = Image.new("RGBA", (s + 8, s + 8), (0, 0, 0, 0))
    ImageDraw.Draw(ring).ellipse((0, 0, s + 7, s + 7), fill=(255, 255, 255, 255))
    ring.alpha_composite(im, (4, 4)); return ring

# ---- caption: tiada kotak, putih + bayang lembut ----
def caption(txt, em=None, th=None, sz=56):
    f = fnt("Fredoka_600SemiBold.ttf", sz)
    bb = D.textbbox((0, 0), txt, font=f, stroke_width=2); tw, thh = bb[2] - bb[0], bb[3] - bb[1]
    es = int(sz * 0.92); ts = 92
    w = tw + (es + 16 if em else 0) + (ts + 8 + 18 if th else 0) + 40; h = max(int(sz * 1.6), ts + 24 if th else 0)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 20
    if th: t = thumb(th, ts); im.alpha_composite(t, (x, (h - t.height) // 2)); x += t.width + 18
    d.text((x, h / 2), txt, font=f, fill="white", anchor="lm", stroke_width=2, stroke_fill=(60, 30, 45, 120))
    x += tw + 16
    if em: e = emoji(em, es); im.alpha_composite(e, (x, (h - e.height) // 2))
    return shadowed(im, 5, (0, 3), 170)

import re
def caption_pod(txt, em=None, th=None, sz=66):
    parts = [(m.group(0)) for m in re.finditer(r"\*[^*]+\*|~[^~]+~|[^*~]+", txt)]
    while True:
        f = fnt("Nunito_900Black.ttf", sz)
        runs = []
        for p_ in parts:
            col = (255, 255, 255)
            if p_.startswith("*"): col = (255, 110, 175); p_ = p_[1:-1]
            elif p_.startswith("~"): col = (255, 214, 64); p_ = p_[1:-1]
            runs.append((p_, col, D.textlength(p_, font=f)))
        tw = sum(r[2] for r in runs); es = int(sz * 0.95); ts = 96
        w = int(tw) + (es + 16 if em else 0) + (ts + 8 + 18 if th else 0) + 50
        if w <= 1030 or sz <= 44: break
        sz -= 2
    h = max(int(sz * 1.55), ts + 24 if th else 0)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 25
    if th: t = thumb(th, ts); im.alpha_composite(t, (x, (h - t.height) // 2)); x += t.width + 18
    for p_, col, lw in runs:
        d.text((x, h / 2), p_, font=f, fill=col, anchor="lm", stroke_width=6, stroke_fill=(35, 12, 28))
        x += lw
    x += 16
    if em: e = emoji(em, es); im.alpha_composite(e, (int(x), (h - e.height) // 2))
    return shadowed(im, 8, (0, 5), 150)

def caption_pill(txt, em=None, th=None, sz=48):
    parts = [m_.group(0) for m_ in re.finditer(r"\*[^*]+\*|~[^~]+~|[^*~]+", txt)]
    f = fnt("Poppins_600SemiBold.ttf", sz); fp = fnt("Poppins_600SemiBold.ttf", sz - 4)
    PK = (255, 92, 158); px, py = 16, 7
    runs = []
    for p_ in parts:
        if p_[0] in "*~": t_ = p_[1:-1]; runs.append((t_, True, D.textlength(t_, font=fp) + 2 * px + 8))
        else: runs.append((p_, False, D.textlength(p_, font=f)))
    es = int(sz * 0.95); ts = 84
    w = int(sum(r[2] for r in runs)) + (es + 14 if em else 0) + (ts + 8 + 16 if th else 0) + 40
    h = max(int(sz * 1.7), ts + 20 if th else 0)
    txt_l = Image.new("RGBA", (w, h), (0, 0, 0, 0)); box_l = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(txt_l); db = ImageDraw.Draw(box_l); x = 20
    if th: t = thumb(th, ts); box_l.alpha_composite(t, (x, (h - t.height) // 2)); x += t.width + 16
    for t_, hl, lw in runs:
        if hl:
            bb = D.textbbox((0, 0), t_, font=fp, anchor="lm")
            bh = (bb[3] - bb[1]) + 2 * py + 6
            db.rounded_rectangle((x + 4, h / 2 - bh / 2, x + lw - 4, h / 2 + bh / 2), radius=int(bh / 2.2), fill=PK)
            d.text((x + px + 4, h / 2 + 1), t_, font=fp, fill="white", anchor="lm")
        else:
            d.text((x, h / 2), t_, font=f, fill="white", anchor="lm")
        x += lw
    x += 14
    if em: e = emoji(em, es); box_l.alpha_composite(e, (int(x), (h - e.height) // 2))
    out = shadowed(box_l, 6, (0, 4), 110)
    out.alpha_composite(shadowed(txt_l, 5, (0, 3), 235))
    return out

ING_ROW = {"pre": (140, 316, 915, 497), "tea": (140, 528, 915, 710), "lotus": (140, 740, 915, 921)}
def ing_card(key, width=820):
    c = ING.crop(ING_ROW[key]); c = c.resize((width, int(width * c.height / c.width)), Image.LANCZOS).convert("RGBA")
    m_ = Image.new("L", c.size, 0); ImageDraw.Draw(m_).rounded_rectangle((0, 0, c.width - 1, c.height - 1), 26, fill=255); c.putalpha(m_)
    im = Image.new("RGBA", (c.width + 40, c.height + 40), (0, 0, 0, 0)); im.alpha_composite(c, (20, 16))
    return shadowed(im, 10, (0, 6), 140)

def title():
    f1 = fnt("Fredoka_700Bold.ttf", 100); f2 = fnt("Kalam_700Bold.ttf", 84)
    w, h = 1000, 270; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((w / 2, 85), "Feminine Wash", font=f1, fill="white", anchor="mm", stroke_width=2, stroke_fill=(60, 30, 45, 110))
    d.text((w / 2, 195), "Mama's Choice", font=f2, fill=PINK, anchor="mm", stroke_width=3, stroke_fill=(255, 255, 255, 255))
    s = emoji("✨", 62); bb = D.textbbox((0, 0), "Mama's Choice", font=f2)
    im.alpha_composite(s, (int(w / 2 + (bb[2] - bb[0]) / 2 + 14), 150))
    return shadowed(im, 7, (0, 4), 160)

def feedback(key, width=960):
    fn, box, av = FB[key]
    src = Image.open(W + "fb/" + fn).convert("RGB")
    ax0, ay0, ax1, ay1 = av  # kaburkan gambar profil pembeli
    src.paste(src.crop(av).filter(ImageFilter.GaussianBlur(14)), (ax0, ay0))
    if key == "K": ImageDraw.Draw(src).rectangle((1000, 1950, 1206, 2140), fill=src.getpixel((900, 2040)))  # buang ikon app
    x0, y0, x1, y1 = box; c = src.crop((x0, y0 - 24, x1, y1 + 6)); c = c.resize((width, int(width * c.height / c.width)), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", c.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, c.width - 1, c.height - 1), 30, fill=255)
    c.putalpha(m)
    f = fnt("Fredoka_600SemiBold.ttf", 44); tag = "Real feedback pembeli"
    tw = D.textlength(tag, font=f); e = emoji("💬", 44)
    im = Image.new("RGBA", (width + 40, c.height + 100), (0, 0, 0, 0))
    tl = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(tl).text(((im.width - tw - 56) / 2, 36), tag, font=f, fill="white", anchor="lm", stroke_width=2, stroke_fill=(60, 30, 45, 140))
    im.alpha_composite(shadowed(tl, 6, (0, 3), 230))
    im.alpha_composite(e, (int((im.width - tw - 56) / 2 + tw + 12), 14))
    im.alpha_composite(c, (20, 80))
    return shadowed(im, 10, (0, 6), 140)

# ---- timeline ----
def segments(v):
    s = [float(x) for x in open(W + v["sil"]).read().split()]
    sil = list(zip(s[::2], s[1::2])); segs = []
    for a, b in v["keep"]:
        cur = a
        for sa, sb in sil:
            if sb <= a or sa >= b: continue
            if sb - sa < v.get("mingap", 0.45): continue
            pd = v.get("pad", 0.11)
            e = min(b, sa + pd)
            if e - cur > 0.15: segs.append((cur, e))
            cur = max(cur, sb - pd)
        if b - cur > 0.15: segs.append((cur, b))
    return segs

def mapper(segs):
    def m(t):
        acc = 0.0
        for a, b in segs:
            if t < a: return acc  # dalam bahagian dipotong -> snap ke mula seterusnya
            if t <= b: return acc + t - a
            acc += b - a
        return acc
    return m

def events(name):
    v = VIDEOS[name]; segs = segments(v); m = mapper(segs); dur = sum(b - a for a, b in segs)
    TD = v.get("title_dur", 2.4)
    ev = [dict(kind="title", img=title(), y=1270, a=0.0, b=TD)]
    for a, b, txt, em, y, th in v["cap"]:
        A = max(m(a), TD + 0.1 if m(a) < TD + 0.1 else 0); B = m(b) if b else A + 2
        pod = v.get("style") in ("podcast", "podcast2")
        cf = {"podcast": caption_pod, "podcast2": caption_pill}.get(v.get("style"), caption)
        ev.append(dict(kind="cap", img=cf(txt, em, th), y=y if pod else y - 40, a=A, b=B, txt=txt, th=th, grp=round(B, 2), pop=pod))
    for g in {e["grp"] for e in ev if e.get("th")}:
        items = [e for e in ev if e.get("th") and e["grp"] == g]
        if len(items) > 1:
            x = (1080 - max(e["img"].width for e in items)) // 2
            for e in items: e["x"] = x
    for a, b, k in v["fb"]:
        im = feedback(k); A = m(a); B = m(b)
        ev.append(dict(kind="fb", img=im, y=v.get("fb_y", 1440) - im.height // 2, a=A, b=B, txt="feedback " + k))
    for a, b, k in v.get("ing", []):
        im = ing_card(k); ev.append(dict(kind="ing", img=im, y=v.get("ing_y", 330) - im.height // 2, a=m(a), b=m(b), txt="ingredient " + k))
    br = [dict(a=m(a), b=m(b), src=s) for a, b, s in v["broll"]]
    sp = v.get("speed", 1.0)
    if sp != 1.0:
        for e in ev:
            if e["kind"] != "title": e["a"] = max(e["a"] / sp, TD + 0.1); e["b"] = e["b"] / sp
        for b in br: b["a"] /= sp; b["b"] /= sp
        dur /= sp
    return segs, m, dur, ev, br

def grab(path, t, out):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1", out], check=True)
    return Image.open(out).convert("RGBA")

def src_time(segs, T):
    acc = 0.0
    for a, b in segs:
        if T <= acc + (b - a): return a + T - acc
        acc += b - a
    return segs[-1][1]

def mockup(name):
    segs, m, dur, ev, br = events(name); v = VIDEOS[name]
    d = OUT + name + "/"; os.makedirs(d, exist_ok=True)
    times = sorted({round(min(e["b"] - 0.05, e["a"] + 0.6), 2) for e in ev})
    frames = []
    for i, T in enumerate(times):
        b = next((x for x in br if x["a"] <= T < x["b"]), None)
        if b: base = grab(W + "raw/IMG_0989.mov", b["src"] + T - b["a"], d + "_tmp.png")
        else: base = grab(W + "raw/" + v["raw"] + ".mov", src_time(segs, T), d + "_tmp.png")
        base = base.resize((1080, 1920))
        for e in ev:
            if e["a"] <= T < e["b"]: base.alpha_composite(e["img"], (e.get("x", (1080 - e["img"].width) // 2), e["y"]))
        lbl = ImageDraw.Draw(base)
        fp = d + f"m{i:02d}_{T:05.1f}s.jpg"; base.convert("RGB").save(fp, quality=88); frames.append((fp, T, b is not None))
    os.remove(d + "_tmp.png")
    # papan semakan
    cols = 5; th_w, th_h = 270, 480; rows = (len(frames) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * th_w, rows * (th_h + 34)), (250, 245, 248)); dd = ImageDraw.Draw(sheet)
    fl = fnt("Fredoka_600SemiBold.ttf", 24)
    for i, (fp, T, isb) in enumerate(frames):
        x, y = (i % cols) * th_w, (i // cols) * (th_h + 34)
        sheet.paste(Image.open(fp).resize((th_w - 6, th_h)), (x + 3, y + 30))
        dd.text((x + 8, y + 2), f"{int(T//60)}:{T%60:04.1f}" + ("  B-roll" if isb else ""), font=fl, fill=(200, 60, 120))
    sheet.save(OUT + f"{name}_storyboard.jpg", quality=85)
    with open(OUT + f"{name}_plan.txt", "w") as f:
        f.write(f"{name} ({v['raw']}) durasi selepas cut: {dur:.1f}s (asal {segs[-1][1]:.0f}s+)\n\nBahagian disimpan (masa raw):\n")
        for a, b in segs: f.write(f"  {a:6.2f} - {b:6.2f}\n")
        f.write("\nOverlay (masa output):\n")
        for e in sorted(ev, key=lambda e: e["a"]):
            f.write(f"  {e['a']:5.1f}-{e['b']:5.1f}  {e['kind']:5s} {e.get('txt','Feminine Wash / Mama''s Choice')}\n")
        for b in br: f.write(f"  {b['a']:5.1f}-{b['b']:5.1f}  broll IMG_0989 @ {b['src']}s\n")
    return dur

# ---- bunyi ----
def write_wav(path, x, sr=48000):
    x = np.clip(x, -1, 1); y = (x * 32767).astype(np.int16)
    with wave.open(path, "w") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(y.tobytes())

def bell(f, dur, sr=48000, dec=3.0):
    t = np.arange(int(dur * sr)) / sr
    return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * dec * k ** 0.7) for k, a in [(1, 1), (2.0, .35), (3.01, .18), (4.2, .08)]) * (1 - np.exp(-t * 900))

def sfx():
    sr = 48000
    tr = np.zeros(int(1.8 * sr))
    for i, f in enumerate([2093, 2637, 3136, 3951, 4186]):  # tring~ naik berkilau
        s = int(i * 0.055 * sr); b = bell(f, 1.8 - i * 0.055, sr, 4.0) * (0.55 if i < 4 else 0.8); tr[s:s + len(b)] += b
    tr = tr / np.abs(tr).max() * 0.55; write_wav(W + "tring.wav", tr)
    dg = bell(1568, 1.4, sr, 3.2) + 0.5 * bell(2349, 1.4, sr, 4.0)
    dg = dg / np.abs(dg).max() * 0.6; write_wav(W + "ding.wav", dg)
    t = np.arange(int(0.09 * sr)) / sr  # pop lembut
    pp = np.sin(2 * np.pi * (520 + 900 * np.exp(-t * 60)) * t) * np.exp(-t * 45)
    write_wav(W + "pop.wav", pp / np.abs(pp).max() * 0.5)
    n = int(0.45 * sr); rng = np.random.default_rng(1); nz = rng.standard_normal(n)  # whoosh
    env = np.sin(np.pi * np.arange(n) / n) ** 2; out = np.zeros(n); y = 0.0
    for i in range(n):
        a = 0.02 + 0.25 * (i / n); y += a * (nz[i] - y); out[i] = y
    out = out * env; write_wav(W + "whoosh.wav", out / np.abs(out).max() * 0.45)

# ---- render (hanya bila diminta) ----
def render(name):
    segs, m, dur, ev, br = events(name); v = VIDEOS[name]; d = OUT + name + "/"; os.makedirs(d, exist_ok=True)
    # peringkat 1: potong setiap bahagian -> sambung
    lst = []; z = v.get("zoom"); close = False; last = 0.0; acc = 0.0
    for i, (a, b) in enumerate(segs):
        o = d + f"seg{i:02d}.mp4"; L = b - a
        sp = v.get("speed", 1.0)
        vf = "scale=1080:1920,fps=30,format=yuv420p"
        if z:
            if acc - last >= 3.5 and acc > 2.4: close = not close; last = acc
            if close:
                cw, chh = int(1080 / z) // 2 * 2, int(1920 / z) // 2 * 2; fx, fy = v["focus"]
                vf = f"scale=1080:1920,crop={cw}:{chh}:{int(fx*(1-1/z))}:{int(fy*(1-1/z))},scale=1080:1920:flags=lanczos,fps=30,format=yuv420p"
        if sp != 1.0: vf = vf.replace("fps=30", f"setpts=PTS/{sp},fps=30")
        acc += L
        # tepat ikut frame: video & audio sama panjang untuk setiap potongan (elak lari sync)
        nout = max(1, round(L / sp * 30)); Lo = nout / 30; Li = Lo * sp
        vf = vf + f",tpad=stop_mode=clone:stop=3,trim=end_frame={nout},setpts=PTS-STARTPTS"
        af = (f"aresample=48000,afade=t=in:d=0.02,afade=t=out:st={max(0, Li-0.03):.3f}:d=0.03" + (f",atempo={sp}" if sp != 1.0 else "")
              + f",apad,atrim=end_sample={round(Lo*48000)},asetpts=PTS-STARTPTS")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{Li+0.2:.3f}", "-i", W + "raw/" + v["raw"] + ".mov",
            "-vf", vf, "-af", af, "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-c:a", "pcm_s16le", "-ac", "2", d + f"seg{i:02d}.mov"], check=True)
        lst.append(f"file '{d}seg{i:02d}.mov'")
    open(d + "list.txt", "w").write("\n".join(lst))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", d + "list.txt", "-c", "copy", d + "cut.mov"], check=True)
    for i in range(len(segs)): os.remove(d + f"seg{i:02d}.mov")
    # peringkat 2: overlay + bunyi
    args = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", d + "cut.mov", "-i", W + "tring.wav", "-i", W + "ding.wav"]
    fc = ["[0:v]format=yuv420p[base]"]; prev = "base"; k = 3
    for j, b in enumerate(br):
        L = b["b"] - b["a"]
        args += ["-ss", f"{b['src']:.3f}", "-t", f"{L:.3f}", "-i", W + "raw/IMG_0989.mov"]
        fc.append(f"[{k}:v]scale=1080:1920,fps=30,format=rgba,fade=t=in:st=0:d=0.15:alpha=1,fade=t=out:st={L-0.15:.3f}:d=0.15:alpha=1,setpts=PTS-STARTPTS+{b['a']:.3f}/TB[b{j}]")
        fc.append(f"[{prev}][b{j}]overlay=eof_action=pass:enable='between(t,{b['a']:.3f},{b['b']:.3f})'[bv{j}]"); prev = f"bv{j}"; k += 1
    for j, e in enumerate(ev):
        p = d + f"ov{j}.png"; e["img"].save(p); L = e["b"] - e["a"]; x = e.get("x", (1080 - e["img"].width) // 2)
        args += ["-loop", "1", "-framerate", "30", "-t", f"{L:.2f}", "-i", p]
        if e.get("pop"):
            iw, ih = e["img"].size
            sc = "if(lt(t\\,0.12)\\,0.72+t/0.12*0.36\\,if(lt(t\\,0.22)\\,1.08-(t-0.12)/0.1*0.08\\,1))"
            fc.append(f"[{k}:v]format=rgba,fade=t=in:st=0:d=0.1:alpha=1,fade=t=out:st={max(0,L-0.15):.2f}:d=0.15:alpha=1,scale=w='trunc(iw*{sc}/2)*2':h=-2:eval=frame,setpts=PTS+{e['a']:.3f}/TB[o{j}]")
            fc.append(f"[{prev}][o{j}]overlay=x='{x}+({iw}-w)/2':y='{e['y']}+({ih}-h)/2':eval=frame:eof_action=pass:enable='between(t,{e['a']:.3f},{e['b']:.3f})'[ov{j}]")
        else:
            fc.append(f"[{k}:v]format=rgba,fade=t=in:st=0:d=0.25:alpha=1,fade=t=out:st={max(0,L-0.2):.2f}:d=0.2:alpha=1,setpts=PTS+{e['a']:.3f}/TB[o{j}]")
            fc.append(f"[{prev}][o{j}]overlay=x={x}:y='{e['y']}+24*max(0\\,1-(t-{e['a']:.3f})/0.25)':eof_action=pass:enable='between(t,{e['a']:.3f},{e['b']:.3f})'[ov{j}]")
        prev = f"ov{j}"; k += 1
    if v.get("flash"):
        for j, b in enumerate(br):
            t0 = max(0, b["a"] - 0.08)
            fc.append(f"color=c=0xFFE2B8:s=1080x1920:r=30:d=0.4,format=rgba,colorchannelmixer=aa=0.75,fade=t=in:st=0:d=0.08:alpha=1,fade=t=out:st=0.1:d=0.3:alpha=1,setpts=PTS+{t0:.3f}/TB[fl{j}]")
            fc.append(f"[{prev}][fl{j}]overlay=eof_action=pass:enable='between(t,{t0:.3f},{t0+0.4:.3f})'[flv{j}]"); prev = f"flv{j}"
    sounds = [(1, 0.05)] + [(2, e["a"]) for e in ev if e["kind"] == "fb"]
    if v.get("sfx_extra"):
        args += ["-i", W + "pop.wav", "-i", W + "whoosh.wav"]; ip, iw_ = k, k + 1; k += 2
        sounds += [(ip, e["a"]) for e in ev if e["kind"] == "cap"]
        sounds += [(iw_, max(0, b["a"] - 0.15)) for b in br] + [(iw_, max(0, b["b"] - 0.2)) for b in br]
    for j, (inp, t) in enumerate(sounds):
        vol = 0.7 if inp in (1, 2) else 0.45
        ms = int(t * 1000); fc.append(f"[{inp}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms},volume={vol}[s{j}]")
    fc.append("[0:a]aresample=48000,aformat=channel_layouts=stereo[va]")
    fc.append("[va]" + "".join(f"[s{j}]" for j in range(len(sounds))) + f"amix=inputs={len(sounds)+1}:normalize=0:duration=first[aout]")
    open(d + "fc.txt", "w").write(";".join(fc))
    args += ["-filter_complex_script", d + "fc.txt", "-map", f"[{prev}]", "-map", "[aout]", "-c:v", "libx264", "-preset", "medium",
             "-crf", "22", "-maxrate", "3200k", "-bufsize", "6400k", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-threads", "4",
             OUT + f"Feminine_Wash_{name}.mp4"]
    subprocess.run(args, check=True)

if __name__ == "__main__":
    mode = sys.argv[1]; names = sys.argv[2:] or list(VIDEOS)
    if mode == "sfx": sfx()
    for nm in names:
        if mode == "mock": print(nm, f"{mockup(nm):.1f}s")
        if mode == "render": render(nm)
