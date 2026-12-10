# Genki Pants — subtitle bawah + tajuk "Genki Pants" beranimasi + disclaimer kecil bawah kanan.
# Guna:  WORK=<folder kerja> python3 render_genki.py mockup   (still sahaja)
#        WORK=<folder kerja> python3 render_genki.py render   (video penuh)
import json, re, subprocess, os, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = os.environ.get("WORK", "./work/"); O = S + "ov/"; os.makedirs(O, exist_ok=True)
FONT = S + "fonts/Baloo2.ttf"; DUR = 60.67
EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
D = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
def font(sz, w=800):
    f = ImageFont.truetype(FONT, sz)
    f.set_variation_by_axes([max(a['minimum'], min(a['maximum'], w)) for a in f.get_variation_axes()]); return f
def emoji(ch, size):
    im = Image.new("RGBA", (140, 140), (0, 0, 0, 0)); ImageDraw.Draw(im).text((0, 0), ch, font=EMO, embedded_color=True)
    im = im.crop(im.getbbox()); return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)

# ---------- 1. Tajuk "Genki Pants" (tepat masa sebut 6.46s) ----------
T_START, T_END = 6.46, 10.1
GREEN, BLUE, YEL = (122, 201, 67), (35, 120, 215), (255, 214, 64)
def title_img():
    f = font(150, 800); parts = [("Genki", GREEN), ("Pants", BLUE)]
    sp = D.textlength(" ", font=f) * 1.3; ws = [D.textlength(t, font=f) for t, _ in parts]
    W = int(sum(ws) + sp) + 80; H = 240
    base = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh); x = 40
    for (t, c), tw in zip(parts, ws): ds.text((x + 4, H / 2 + 10), t, font=f, fill=(0, 0, 0, 150), anchor="lm", stroke_width=14, stroke_fill=(0, 0, 0, 150)); x += tw + sp
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(base); x = 40
    for (t, c), tw in zip(parts, ws): d.text((x, H / 2), t, font=f, fill=c, anchor="lm", stroke_width=12, stroke_fill="white"); x += tw + sp
    # sticker kecil sengit
    return base
TITLE = title_img()
def ease_back(p):  # pop overshoot
    c1 = 2.2; c3 = c1 + 1; return 1 + c3 * (p - 1) ** 3 + c1 * (p - 1) ** 2
def title_frame(dt):
    """dt = saat sejak tajuk keluar. Pop + bounce (0.45s), lepas tu 'bernafas' perlahan, fade keluar."""
    if dt < 0.45: sc = max(0.01, ease_back(dt / 0.45)); rot = 8 * (1 - dt / 0.45) * math.cos(dt * 30)
    else: sc = 1 + 0.025 * math.sin((dt - 0.45) * 4); rot = 0
    a = min(1, dt / 0.12) * min(1, max(0, (T_END - T_START - dt) / 0.25))
    im = TITLE.resize((max(1, int(TITLE.width * sc)), max(1, int(TITLE.height * sc))), Image.LANCZOS)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1: im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    return im
TITLE_CY = 380  # tengah tajuk (atas kepala, kepala mula ~y560)

# ---------- 2. Disclaimer kecil bawah kanan (sepanjang video) ----------
def disclaimer():
    f = font(30, 600); txt = "Disclaimer: Harga berubah mengikut promosi semasa"
    w = int(D.textlength(txt, font=f)) + 20; H = 50
    im = Image.new("RGBA", (w, H), (0, 0, 0, 0)); sh = Image.new("RGBA", (w, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((12, H / 2 + 2), txt, font=f, fill=(0, 0, 0, 200), anchor="lm"); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3)))
    ImageDraw.Draw(im).text((10, H / 2), txt, font=f, fill=(255, 255, 255, 235), anchor="lm"); return im
DISC = disclaimer(); DISC_XY = (1080 - DISC.width - 28, 1920 - DISC.height - 40)

# ---------- 3. Subtitle bawah (mula selepas "Genki Pants") ----------
SUB_FROM = T_START  # "Start caption dengan Genki Pants"
FIX = {"bocok": "bocor", "wani": "Wani", "bed": "beg", "bag": "beg"}
KEY = re.compile(r"RM\d+|Genki|diapers|murah|bocor|36|pieces|L|S|M|lembut|stretchable|eczema|sensitif|kering|jimat|empat|pack|4|packs|kuning|selesa", re.I)
EMOJI = {}  # user taknak emoji
words = []
for s in json.load(open(S + "transcript.json")):
    for w in s["words"]:
        t = w["w"].strip(); core = t.rstrip(".,?"); punct = t[len(core):]
        core = FIX.get(core, core)
        if words and words[-1]["t"] in ("si", "sangat") and core.startswith("-"): words[-1]["t"] += core; words[-1]["p"] = punct; words[-1]["e"] = w["e"]; continue
        words.append(dict(t=core, p=punct, s=w["s"], e=w["e"]))
words = [w for w in words if w["s"] >= SUB_FROM - 0.01]
# "Genki Pants ni." -> tajuk dah tunjuk, subtitle mula selepasnya
while words and words[0]["t"] in ("Genki", "Pants", "ni"): words.pop(0)
# chunk manual (bilangan perkataan setiap chunk) supaya frasa tak pecah
PHR = """Yang ni, ya Allah|harga dia tak masuk akal|Kalau tengok dekat supermarket|tu harga dalam RM25|Tapi dekat beg kuning|mamis tengok sekarang|harga tak sampai RM20|Wani punya ni size L|dalam ni dia ada 36 pieces|Untuk dia punya kuantiti ni|dia depends on size|Lagi besar size|lagi kecil lah dia punya kuantiti|Tapi kalau size S, size M|dia punya kuantiti tu lagi banyak|Apa yang Wani suka Genki ni apa tau?|Dia punya kapas ni lembut|dia punya getah ni pun stretchable|Tak ada lah dekat bahagian perut|dia tak selesa|sebab getah tak memberi lah|Tapi kalau Genki ni|dia punya getah|sangat-sangat stretchable|Dekat bahagian dalam ni|pun dia lembut|So kalau anak yang ada masalah|eczema ke kulit sensitif ke|boleh pakai juga|Dia punya penyerapan|pun sekejap je lah|So anak tak sempat|nak rasa basah tu|Lepas dah si-si terus kering|Itu yang Wani suka Genki ni|Kalau mamis nak restock diapers|untuk anak|nak beli satu pack boleh|Tapi kalau nak lagi jimat|beli empat pack terus|Okey nanti saya letak link|dekat beg kuning""".split("|")
chunks = []; k = 0
for ph in PHR:
    n = len(ph.split()); ch = words[k:k + n]; k += n
    assert [w["t"] for w in ch] == [x.strip(",?") for x in ph.split()], (ph, [w["t"] for w in ch])
    for w, x in zip(ch, ph.split()): w["t"] = x
    chunks.append(ch)
assert k == len(words)
# betulkan ejaan ikut user
DISP = {"mamis": "Mommy", "memberi": "memeri", "si-si": "shishi"}
for ch in chunks:
    for i, w in enumerate(ch):
        w["t"] = DISP.get(w["t"], w["t"])
        if w["t"] == "empat": w["t"] = "4"
        if w["t"] == "pack" and i and ch[i - 1]["t"] == "4": w["t"] = "packs"
SF = font(54, 800)
def sub(ch):
    parts = [(w["t"], YEL if KEY.fullmatch(w["t"].strip(",?")) else (255, 255, 255)) for w in ch]
    em = next((EMOJI[w["t"].strip(",?")] for w in ch if w["t"].strip(",?") in EMOJI), None)
    sp = D.textlength(" ", font=SF); ws = [D.textlength(t, font=SF) for t, _ in parts]
    W = int(sum(ws) + sp * (len(parts) - 1)) + 40 + (78 if em else 0); H = 110
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 20
    for (t, c), tw in zip(parts, ws): d.text((x, H / 2), t, font=SF, fill=c, anchor="lm", stroke_width=4, stroke_fill=(20, 20, 20)); x += tw + sp
    if em: e = emoji(em, 62); im.alpha_composite(e, (int(x - sp + 14), (H - e.height) // 2))
    return im
SUBS = []
for i, ch in enumerate(chunks):
    a = max(ch[0]["s"], T_START + 0.6) if i == 0 else ch[0]["s"]
    b = chunks[i + 1][0]["s"] if i + 1 < len(chunks) else DUR
    b = min(b, ch[-1]["e"] + 0.6)
    SUBS.append((sub(ch), a, b, " ".join(w["t"] for w in ch)))
SUB_Y = 1400

def compose(frame, t):
    fr = frame.convert("RGBA")
    if T_START <= t < T_END:
        im = title_frame(t - T_START); fr.alpha_composite(im, ((1080 - im.width) // 2, TITLE_CY - im.height // 2))
    for im, a, b, _ in SUBS:
        if a <= t < b:
            dy = int(10 * max(0, 1 - (t - a) / 0.1)); fr.alpha_composite(im, ((1080 - im.width) // 2, SUB_Y + dy))
    fr.alpha_composite(DISC, DISC_XY); return fr.convert("RGB")

with open(S + "sub_list.txt", "w") as f:
    for _, a, b, txt in SUBS: f.write(f"{a:5.2f}-{b:5.2f}  {txt}\n")

if sys.argv[1:] == ["mockup"]:
    TS = [float(x) for x in os.environ.get("TS", "6.6 6.75 7.2 9.0 11.9 16.5 19.8 31.7 44.0 50.6 57.5").split()]
    os.makedirs(S + "mock", exist_ok=True)
    for t in TS:
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{t}", "-i", S + "raw/raw.mov", "-vf", "hflip", "-frames:v", "1", S + "mock/raw.png"], check=True)
        compose(Image.open(S + "mock/raw.png"), t).save(S + f"mock/m_{t:05.2f}.jpg", quality=90)
    sys.exit()

# ---------- render: tajuk = PNG sequence, subtitle = overlay ----------
fps = 30; os.makedirs(O + "title", exist_ok=True); n = int((T_END - T_START) * fps)
for k in range(n):
    c = Image.new("RGBA", (1080, 500), (0, 0, 0, 0)); im = title_frame(k / fps)
    c.alpha_composite(im, ((1080 - im.width) // 2, 250 - im.height // 2)); c.save(O + f"title/{k:04d}.png")
DISC.save(O + "disc.png")
args = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", S + "raw/raw.mov",
        "-framerate", str(fps), "-i", O + "title/%04d.png", "-loop", "1", "-framerate", str(fps), "-t", f"{DUR}", "-i", O + "disc.png"]
fc = ["[0:v]hflip[fl]", f"[1:v]setpts=PTS+{T_START:.3f}/TB[tt]", f"[fl][tt]overlay=x=0:y={TITLE_CY-250}:eof_action=pass[v0]", f"[v0][2:v]overlay=x={DISC_XY[0]}:y={DISC_XY[1]}:shortest=1[w0]"]
prev = "w0"
for i, (im, a, b, _) in enumerate(SUBS, 3):
    nm = O + f"s{i}.png"; im.save(nm); d = b - a
    args += ["-loop", "1", "-framerate", str(fps), "-t", f"{d:.2f}", "-i", nm]
    fc.append(f"[{i}:v]format=rgba,fade=t=in:st=0:d=0.08:alpha=1,fade=t=out:st={d-0.05:.2f}:d=0.05:alpha=1,setpts=PTS+{a:.3f}/TB[o{i}]")
    fc.append(f"[{prev}][o{i}]overlay=x={(1080-im.width)//2}:y='{SUB_Y}+10*max(0\\,1-(t-{a:.3f})/0.1)':eof_action=pass:enable='between(t,{a:.3f},{b:.3f})'[v{i}]"); prev = f"v{i}"
open(S + "fc.txt", "w").write(";".join(fc))
args += ["-filter_complex_script", S + "fc.txt", "-map", f"[{prev}]", "-map", "0:a", "-c:v", "libx264", "-preset", "medium", "-crf", os.environ.get("CRF", "22"), "-pix_fmt", "yuv420p", "-r", "30",
         "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", S + "Genki_Pants.mp4"]
subprocess.run(args, check=True)
