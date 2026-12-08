#!/usr/bin/env python3
"""Unboxing Paruu P16 Pro - edit plan, captions & preview/render.

Usage:
  python3 build.py preview SRC.MOV OUTDIR   # storyboard stills only (no video render)
  python3 build.py render  SRC.MOV OUT.mp4  # final 1080x1920 render (after review)
"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

# ---------------------------------------------------------------- timeline
# (src_in, src_out, speed, note)  - source seconds of IMG_0824.MOV
SEGMENTS = [
    (0.3,   2.55,  1.0,  "Kotak depan - tolak masuk sahaja (tajuk)"),
    (14.3,  16.5,  1.0,  "Extended warranty card"),
    (22.2,  25.9,  1.25, "Nipple measure tool"),
    (27.6,  30.8,  1.25, "User manual"),
    (33.0,  36.3,  1.5,  "USB cable"),
    (45.5,  47.5,  1.0,  "Pam dalam kotak"),
    (64.5,  70.5,  1.4,  "Angkat pam - hero (dah dipegang)"),
    # display: jump cuts + speed
    (74.0,  78.2,  1.5,  "Display 1"),
    (81.0,  85.2,  1.5,  "Display 2"),
    (88.5,  92.7,  1.5,  "Display 3"),
    # washable parts: mula bila buka diaphragm, sentiasa pegang
    (101.9, 105.0, 1.4,  "Buka diaphragm"),
    (123.6, 127.2, 1.6,  "Parts 2"),
    (133.0, 136.7, 1.6,  "Parts 3"),
    # pouch
    (166.5, 170.4, 1.5,  "Keluar pouch"),
    (186.0, 189.9, 1.5,  "Masuk pam dalam pouch"),
    (208.5, 212.4, 1.5,  "Ikat pouch"),
    (233.0, 240.5, 1.0,  "Hero shot akhir"),
]


def timeline():
    t, out = 0.0, []
    for s_in, s_out, sp, note in SEGMENTS:
        d = (s_out - s_in) / sp
        out.append(dict(src_in=s_in, src_out=s_out, speed=sp, note=note,
                        t0=round(t, 3), t1=round(t + d, 3)))
        t += d
    return out


TL = timeline()
TOTAL = TL[-1]["t1"]


def seg_t(i, which):
    return TL[i][which]


# ---------------------------------------------------------------- captions
# (text, start, end, emoji)
CAPTIONS = [
    ("Warranty card",          seg_t(1, "t0") + .1, seg_t(1, "t1") - .1, ""),
    ("Nipp measurement",       seg_t(2, "t0") + .1, seg_t(2, "t1") - .1, ""),
    ("User manual",            seg_t(3, "t0") + .1, seg_t(3, "t1") - .1, ""),
    ("USB cable & extra valve", seg_t(4, "t0") + .1, seg_t(4, "t1") - .1, ""),
    ("Paruu P16 Pro",          seg_t(6, "t0") + .1, seg_t(6, "t1") - .1, "✨✨"),
    ("4 modes 12 levels",      seg_t(7, "t0") + .1, seg_t(7, "t1") - .05, ""),
    ("Hospital grade suction", seg_t(8, "t0") + .05, seg_t(8, "t1") - .05, ""),
    ("Soft-strong suction",    seg_t(9, "t0") + .05, seg_t(9, "t1") - .1, ""),
    ("4 washable parts",       seg_t(10, "t0") + .05, seg_t(12, "t1") - .1, ""),
    ("Pouch bag",              seg_t(13, "t0") + .1, seg_t(15, "t1") - .1, "😍"),
]
TITLE = (0.1, seg_t(0, "t1") - 0.15)            # "Unboxing Paruu P16 Pro"
OUTRO = (seg_t(16, "t0") + .3, TOTAL - .15)        # "Berbaloi sangat, checkout now"

CAP_Y = 480           # caption: bahagian atas (~1/4 dari atas)
TEAL = "&H00D6A81B&"  # ASS BGR of #1BA8D6 (warna brand Paruu)


def ts(t):
    t = max(t, 0)
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def build_ass(path):
    hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: TitleScript,Pacifico,112,&H00FFFFFF,&H00FFFFFF,{TEAL},&H64000000,0,0,0,0,100,100,0,-4,1,5,4,5,40,40,0,1
Style: TitleMain,Fredoka,150,&H00FFFFFF,&H00FFFFFF,{TEAL},&H64000000,1,0,0,0,100,100,2,-4,1,7,5,5,40,40,0,1
Style: Cap,Fredoka,62,&H00FFFFFF,&H00FFFFFF,&H00303030,&H78000000,1,0,0,0,100,100,1,0,1,5,3,5,40,40,0,1
Style: Outro1,Pacifico,104,&H00FFFFFF,&H00FFFFFF,{TEAL},&H64000000,0,0,0,0,100,100,0,0,1,5,4,5,40,40,0,1
Style: Outro2,Fredoka,120,&H00FFFFFF,&H00FFFFFF,{TEAL},&H64000000,1,0,0,0,100,100,3,0,1,7,5,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []

    def pop(style, text, x, y, t0, t1, delay=0, rot=0):
        """Pop-in (scale 0 -> 115 -> 100, fade) and pop-out (scale up + fade)."""
        dur = int((t1 - t0) * 1000)
        d = int(delay * 1000)
        anim = (f"\\an5\\pos({x},{y})\\frz{rot}\\fscx0\\fscy0\\alpha&HFF&"
                f"\\t({d},{d+260},\\fscx115\\fscy115\\alpha&H00&)"
                f"\\t({d+260},{d+420},\\fscx100\\fscy100)"
                f"\\t({dur-300},{dur},\\fscx130\\fscy130\\alpha&HFF&)")
        ev.append(f"Dialogue: 1,{ts(t0)},{ts(t1)},{style},,0,0,0,,{{{anim}}}{text}")

    # Tajuk
    pop("TitleScript", "Unboxing", W // 2, 700, *TITLE)
    pop("TitleMain", "Paruu P16 Pro", W // 2, 830, *TITLE, delay=0.18)

    # Caption: slide up + fade in, fade out slide up
    for text, t0, t1, _ in CAPTIONS:
        dur = int((t1 - t0) * 1000)
        anim = (f"\\an5\\move({W//2},{CAP_Y+70},{W//2},{CAP_Y},0,280)"
                f"\\fad(220,220)\\fscx90\\fscy90\\t(0,280,\\fscx100\\fscy100)"
                f"\\t({dur-220},{dur},\\fscx95\\fscy95)")
        ev.append(f"Dialogue: 0,{ts(t0)},{ts(t1)},Cap,,0,0,0,,{{{anim}}}{text}")

    # Penutup
    pop("Outro1", "Berbaloi sangat,", W // 2, 400, *OUTRO)
    pop("Outro2", "CHECKOUT NOW", W // 2, 530, *OUTRO, delay=0.35)
    with open(path, "w") as f:
        f.write(hdr + "\n".join(ev) + "\n")


# ---------------------------------------------------------------- emoji
def emoji_png(text, path, px=64):
    f = ImageFont.truetype(EMOJI_FONT, 109)
    tmp = Image.new("RGBA", (109 * len(text) + 40, 160), (0, 0, 0, 0))
    ImageDraw.Draw(tmp).text((10, 10), text, font=f, embedded_color=True)
    tmp = tmp.crop(tmp.getbbox())
    r = px / tmp.height
    tmp.resize((int(tmp.width * r), px), Image.LANCZOS).save(path)


def caption_right_edge(ass, t, workdir):
    """Render caption alone on black at time t, return its right-most x pixel."""
    probe = os.path.join(workdir, "_probe.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
                    f"color=black:s={W}x{H}:r={FPS}:d={t+0.2}",
                    "-vf", f"subtitles={ass}", "-ss", f"{t}", "-frames:v", "1", probe],
                   check=True)
    im = Image.open(probe).convert("L").crop((0, CAP_Y - 90, W, CAP_Y + 90))
    bb = im.point(lambda v: 255 if v > 40 else 0).getbbox()
    return bb[2] if bb else W // 2


def emoji_overlays(ass, workdir):
    """List of (png, x, y, t0, t1) placed right after caption text."""
    out = []
    for i, (text, t0, t1, emo) in enumerate(CAPTIONS):
        if not emo:
            continue
        png = os.path.join(workdir, f"emoji_{i}.png")
        emoji_png(emo, png)
        right = caption_right_edge(ass, t0 + 0.6, workdir)
        ew, eh = Image.open(png).size
        out.append((png, right + 14, CAP_Y - eh // 2 - 4, t0, t1))
    return out


# ---------------------------------------------------------------- preview
def src_time(t_out):
    for s in TL:
        if s["t0"] <= t_out < s["t1"] + 1e-6:
            return s["src_in"] + (t_out - s["t0"]) * s["speed"]
    return TL[-1]["src_out"]


def preview(src, outdir):
    os.makedirs(outdir, exist_ok=True)
    ass = os.path.join(outdir, "captions.ass")
    build_ass(ass)
    emos = emoji_overlays(ass, outdir)
    # one still per segment (mid-point; title/caption shown at steady state)
    picks = []
    for i, s in enumerate(TL):
        t = s["t0"] + min(1.2, (s["t1"] - s["t0"]) * 0.55)
        picks.append((i, t))
    frames = []
    for i, t in picks:
        fp = os.path.join(outdir, f"f{i:02d}.png")
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", "-ss", f"{src_time(t):.3f}", "-i", src,
            "-frames:v", "1", "-vf",
            f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
            f"setpts=PTS-STARTPTS+{t}/TB,subtitles={ass}", fp], check=True)
        im = Image.open(fp).convert("RGBA")
        for png, x, y, a, b in emos:
            if a + 0.3 <= t <= b:
                e = Image.open(png)
                im.alpha_composite(e, (int(x), int(y)))
        lab = ImageDraw.Draw(im)
        f = ImageFont.truetype(os.path.expanduser("~/.fonts/Poppins-SemiBold.ttf"), 44)
        s = TL[i]
        tag = f"#{i+1}  {s['t0']:.1f}-{s['t1']:.1f}s  x{s['speed']}"
        lab.rectangle((0, 0, W, 70), fill=(0, 0, 0, 200))
        lab.text((20, 10), tag, font=f, fill="yellow")
        im.convert("RGB").save(fp)
        frames.append(fp)
    # storyboard: 5 per row
    cols, tw = 5, 360
    th = int(tw * H / W)
    rows = (len(frames) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * 12, rows * th + (rows + 1) * 12), "white")
    for k, fp in enumerate(frames):
        im = Image.open(fp).resize((tw, th), Image.LANCZOS)
        sheet.paste(im, (12 + (k % cols) * (tw + 12), 12 + (k // cols) * (th + 12)))
    sheet.save(os.path.join(outdir, "storyboard.jpg"), quality=88)
    with open(os.path.join(outdir, "timeline.json"), "w") as f:
        json.dump(dict(total=TOTAL, segments=TL,
                       captions=[dict(text=c[0] + (" " + c[3] if c[3] else ""),
                                      start=round(c[1], 2), end=round(c[2], 2)) for c in CAPTIONS],
                       title=TITLE, outro=OUTRO), f, indent=1, ensure_ascii=False)
    print(f"total {TOTAL:.2f}s, {len(frames)} stills -> {outdir}")


# ---------------------------------------------------------------- render
def render(src, out, workdir=None):
    workdir = workdir or os.path.join(os.path.dirname(os.path.abspath(out)), "_work")
    os.makedirs(workdir, exist_ok=True)
    ass = os.path.join(workdir, "captions.ass")
    build_ass(ass)
    emos = emoji_overlays(ass, workdir)
    # 1) potong setiap klip satu-satu (jimat memori), 2) sambung
    lst = os.path.join(workdir, "list.txt")
    with open(lst, "w") as fl:
        for i, s in enumerate(TL):
            seg = os.path.join(workdir, f"seg{i:02d}.mp4")
            vf = (f"setpts=(PTS-STARTPTS)/{s['speed']},"
                  f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s['src_in']}", "-t",
                            f"{s['src_out'] - s['src_in']}", "-i", src, "-an", "-vf", vf,
                            "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-threads", "4",
                            "-pix_fmt", "yuv420p", seg], check=True)
            fl.write(f"file '{seg}'\n")
    base = os.path.join(workdir, "base.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
                    "-c", "copy", base], check=True)
    chain = f"[0:v]subtitles={ass}[t0]"
    inputs = ["-i", base]
    last = "t0"
    for k, (png, x, y, a, b) in enumerate(emos):
        inputs += ["-loop", "1", "-t", f"{TOTAL}", "-i", png]
        chain += (f";[{k+1}:v]format=rgba,fade=in:st={a+0.25}:d=0.25:alpha=1,"
                  f"fade=out:st={b-0.25}:d=0.25:alpha=1[e{k}];"
                  f"[{last}][e{k}]overlay=x={x}:y='{y}+max(0,(1-(t-{a+0.25})/0.3))*40':"
                  f"enable='between(t,{a+0.25},{b})'[o{k}]")
        last = f"o{k}"
    cmd = ["ffmpeg", "-y", *inputs, "-filter_complex", chain, "-map", f"[{last}]",
           "-an", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
           "-movflags", "+faststart", "-t", f"{TOTAL}", out]
    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    mode, src, dst = sys.argv[1:4]
    preview(src, dst) if mode == "preview" else render(src, dst)
