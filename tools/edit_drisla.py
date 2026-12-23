# Pam Corong Dr Isla EB16 (4 video): pelan caption / overlay / cut + mockup still.
# Guna: WORK=<folder ada raw/> python3 tools/edit_drisla.py v1..v5 mock|cutaudio|render
# raw/: v1-v4.mov = video bercakap, b1.mov = IMG_1067, b2.mov = IMG_1068 (overlay, tanpa suara)
# Masa dalam PLANS = masa RAW; label mockup = masa selepas cut.
# Bunyi tring: guna tring() dalam tools/edit_sabun.py (branch claude/affectionate-fermat-mmbzkc).
import os, sys, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = os.environ["WORK"].rstrip("/") + "/"
O = S + "out/"; os.makedirs(O, exist_ok=True)
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../fonts/Fredoka.ttf")
EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
D = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
W, H = 1080, 1920
WHITE, YEL, PLUM = (255, 255, 255), (255, 226, 130), (92, 34, 66)
SZ, MX = 42, 105  # saiz caption, jarak tepi

def font(sz, w=600):
    f = ImageFont.truetype(FONT, sz)
    f.set_variation_by_axes([w if a["maximum"] > 200 and a["minimum"] >= 300 else 100 for a in f.get_variation_axes()])
    return f

def emoji(ch, size):
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), ch, font=EMO, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)

def cap(txt, sz=SZ, em=None, col=WHITE, align="L"):
    """Tiada kotak: Fredoka + outline plum + bayang lembut. \\n = 2 baris, emoji hujung baris akhir."""
    f = font(sz); L = txt.split("\n"); es = int(sz * .95); pad = 20; lh = int(sz * 1.14); st = max(3, round(sz * .09))
    ws = [int(D.textlength(t, font=f)) for t in L]
    if em: ws[-1] += es + 12
    w, h = max(ws) + 2 * pad, lh * len(L) + 2 * pad
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); sh = im.copy(); pos = []
    for i, t in enumerate(L):
        x = pad if align == "L" else (w - pad - ws[i] if align == "R" else (w - ws[i]) // 2)
        pos.append((x, pad + lh * i + lh / 2))
        ImageDraw.Draw(sh).text((x, pos[i][1] + 4), t, font=f, fill=(40, 15, 30, 150), anchor="lm", stroke_width=st, stroke_fill=(40, 15, 30, 150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    for t, p in zip(L, pos): ImageDraw.Draw(im).text(p, t, font=f, fill=col, anchor="lm", stroke_width=st, stroke_fill=PLUM)
    if em:
        e = emoji(em, es); im.alpha_composite(e, (pos[-1][0] + ws[-1] - es, int(pos[-1][1] - e.height / 2)))
    return im

DISC = "*Harga tertakluk kepada perubahan semasa"
HGS = "Hospital grade\nsuction"
A, B = ("Pam Corong Dr Isla", "Hospital Grade Suction"), ("Pam Corong Dr Isla", "Siap ada vibration")
L, R, C = "L", "R", "C"
# caps: (teks, sisi, y, mula, tamat, emoji[, 1=kuning]) ; broll: (klip, mula_klip, mula, tamat)
PLANS = {
 "v1": dict(title=A, start=1.95, end=78.8, cuts=[(61.95, 68.98)],
  broll=[("b2", 13.0, 7.0, 10.4), ("b1", 11.0, 14.75, 16.95), ("b1", 33.6, 46.2, 49.4), ("b2", 153.6, 69.95, 73.0)],
  caps=[
   ("Pump terbaru", C, 300, 7.06, 10.4, "✨"), ("Dr Isla EB16", C, 358, 8.28, 10.4, None, 1),
   ("Harga\nmampu milik", L, 560, 13.08, 14.75, "💸"),
   ("4 mode", C, 300, 15.44, 16.95, "✅"), ("12 level", C, 358, 15.96, 16.95, "✅"),
   (HGS, R, 560, 18.12, 21.7, "💪", 1),
   ("Puas", L, 560, 24.30, 27.2, "✅"), ("Selesa", L, 624, 25.16, 27.2, "✅"), ("Tak sakit", L, 689, 25.98, 27.2, "✅"),
   ("First time\nmom", R, 560, 29.02, 31.6, "🤱"),
   ("Bawa pergi\nhospital", R, 526, 32.08, 37.1, "🏥"), ("Buat backup", R, 646, 33.72, 37.1, "👜"), ("Waktu\npantang", R, 710, 35.72, 37.1, "💗"),
   ("Sangat\nrecommend", L, 560, 39.46, 43.3, "💯"), ("Puas hati", R, 560, 41.48, 43.3, "🥰"), ("Wani\napprove", R, 629, 42.48, 43.3, "✅", 1),
   ("Ada vibration", C, 300, 46.60, 49.4, "⚡", 1), ("3 level", C, 358, 47.84, 49.4, "✅"),
   ("Vibration\ndari motor", R, 560, 49.98, 52.5, "⚡"),
   ("Rasa vibration\nmasa pump", L, 560, 54.10, 57.3, "✨"),
   ("Bantu lancarkan\naliran susu", L, 560, 57.68, 61.95, "💧"), ("Bantu relief\nclogged duct", R, 560, 59.90, 61.95, "💗"),
   ("Pump corong terbaru", C, 300, 70.70, 73.0, "✨"),
   ("Tengok\nbeg kuning", L, 560, 73.24, 78.8, "👇", 1), ("Harga murah", R, 560, 75.50, 78.8, "💸"), ("Quality\non top", R, 624, 77.44, 78.8, "✨")],
  disc=[(11.74, 14.75), (74.36, 78.8)]),
 "v2": dict(title=B, start=5.35, end=70.95, cuts=[],
  broll=[("b2", 44.0, 23.6, 26.2), ("b2", 17.6, 32.3, 35.1), ("b1", 33.6, 40.1, 43.3), ("b2", 153.6, 64.5, 67.0)],
  caps=[
   ("Dr Isla EB16", R, 560, 9.18, 11.5, "✨", 1),
   ("Pump terbaru", R, 560, 11.78, 15.0, "✨"), ("Dah upgrade", R, 624, 13.86, 15.0, "✅"),
   ("Harga murah", L, 560, 15.48, 18.3, "💸"), (HGS, R, 560, 16.68, 18.3, "💪", 1),
   ("Pergi\nhospital", R, 526, 19.18, 23.55, "🏥"), ("Buat backup", R, 646, 20.70, 23.55, "👜"), ("Waktu\npantang", R, 710, 22.62, 23.55, "💗"),
   ("Pakai corong macam ni", C, 300, 23.98, 26.2, "👌"),
   ("Waktu pantang\ndigalakkan\nguna corong", R, 543, 28.46, 30.6, "🤱"),
   ("Harga murah", C, 300, 32.42, 35.1, "💸"), ("Warna cantik", C, 358, 33.72, 35.1, "💗"),
   (HGS, L, 560, 35.56, 38.6, "💪", 1), ("4 mode", R, 560, 36.82, 38.6, "✅"), ("12 level", R, 624, 37.34, 38.6, "✅"),
   ("Ada vibration mode", C, 300, 40.32, 43.3, "⚡", 1), ("3 level", C, 358, 41.96, 43.3, "✅"),
   ("Getaran\ndari motor", R, 560, 47.06, 49.9, "⚡"),
   ("Terasa sikit\nvibration", R, 560, 50.44, 52.6, "✨"),
   ("Bantu lancarkan\naliran susu", R, 560, 53.18, 55.4, "💧"),
   ("Tak tahu\nnak pilih\nyang mana?", R, 560, 57.88, 58.9, "🤔"),
   ("Cuba Dr Isla", R, 560, 59.32, 61.6, "👌"), ("Wani\napprove", R, 624, 60.52, 61.6, "✅", 1),
   ("Kualiti dah\nupgrade", R, 560, 62.32, 64.5, "✨"),
   ("Harga murah", R, 560, 67.00, 70.95, "💸"), ("Berkualiti", R, 624, 68.18, 70.95, "✅"), ("Dr Isla EB16", R, 689, 69.50, 70.95, "✨", 1)],
  disc=[(15.48, 18.3), (32.42, 35.1), (67.0, 70.95)]),
 "v3": dict(title=A, start=3.2, end=133.75,
  cuts=[(30.0, 30.65), (34.35, 35.05), (50.6, 51.4), (78.45, 80.95), (81.95, 85.9), (87.62, 90.25), (92.72, 100.40), (104.6, 105.9), (109.75, 115.1)],
  broll=[("b2", 17.6, 8.4, 11.6), ("b2", 48.0, 31.98, 34.3), ("b2", 53.5, 36.5, 39.0), ("b1", 33.6, 45.4, 48.6),
         ("b2", 107.6, 86.3, 91.4), ("b2", 118.6, 101.3, 104.1), ("b2", 8.8, 116.9, 119.0), ("b2", 153.6, 123.2, 125.9)],
  caps=[
   ("Motor dual tone", C, 300, 9.12, 11.6, "✨"), ("Warna pink", C, 358, 10.16, 11.6, "💗"),
   ("Harga murah", R, 560, 15.38, 18.7, "💸"), (HGS, L, 560, 16.64, 18.7, "💪", 1),
   ("4 mode", R, 543, 21.40, 25.3, "✅"), ("12 level", R, 607, 22.06, 25.3, "✅"), ("Medium\nto strong", R, 672, 23.32, 25.3, "💪"),
   ("Selesa", R, 560, 27.88, 30.0, "✅"), ("Best", R, 624, 28.78, 30.0, "✅"), ("Puas", R, 689, 29.34, 30.0, "✅"),
   ("Kedalaman corong", C, 300, 32.50, 34.3, "👌"), ("2 ruas jari", C, 358, 33.18, 34.3, None, 1),
   ("Super elastic", C, 300, 36.94, 39.0, "✨"),
   ("Yang paling\nmenarik...", R, 560, 39.52, 42.1, "😳"),
   ("Vibration mode", C, 300, 45.48, 48.6, "⚡", 1), ("3 level", C, 358, 47.24, 48.6, "✅"),
   ("Button\nkat sini", R, 560, 49.16, 52.4, "👆"),
   ("Rasa getaran\nmasa pump", R, 560, 55.06, 57.4, "✨"),
   ("Bantu lancarkan\naliran susu", R, 543, 60.14, 63.7, "💧"), ("Bantu relief\nclogged duct", R, 672, 61.72, 63.7, "💗"),
   ("Vibration tak\nkuat sangat", R, 560, 63.94, 66.2, "👌"),
   ("Vibration\ndari motor", R, 560, 66.34, 71.9, "⚡"),
   ("Harga tak\nmahal sangat", R, 543, 74.54, 77.3, "💸"), ("Tak sampai\nberibu", R, 672, 75.64, 77.3, "✅"),
   ("Still ada\nvibration", R, 560, 77.78, 81.95, "⚡", 1),
   ("Dapat botol sekali", C, 300, 86.84, 91.4, "🍼"),
   ("Penutup\nbotol susu", R, 560, 91.46, 92.72, "✅"),
   ("Dapat tip", C, 300, 101.3, 104.1, "✅"), ("Lembut sangat", C, 358, 101.90, 104.1, "💗"),
   ("Newborn pun\nboleh guna", R, 560, 107.64, 109.75, "👶"),
   ("Dapat dust cover", C, 300, 117.66, 119.0, "✅"),
   ("Pink", R, 560, 119.76, 122.6, "💗"), ("Biru", R, 624, 120.68, 122.6, "💙"), ("Purple", R, 689, 121.24, 122.6, "💜"),
   ("Pump corong Dr Isla", C, 300, 124.58, 125.9, "✨"),
   ("Harga\nmurah", R, 543, 125.96, 131.0, "💸"), (HGS, L, 560, 127.16, 131.0, "💪", 1), ("Dah\nupgrade", R, 663, 129.16, 131.0, "✅"),
   ("Tengok\nbeg kuning", R, 560, 131.12, 133.75, "👇", 1)],
  disc=[(15.38, 18.7), (74.54, 77.3), (125.96, 133.75)]),
 "v4": dict(title=B, start=1.4, end=91.4, cuts=[(28.75, 33.05), (48.72, 49.38), (57.48, 64.25), (73.36, 82.2)],
  broll=[("b2", 73.2, 14.75, 17.0), ("b1", 0.0, 24.9, 28.4), ("b1", 19.6, 35.3, 38.0), ("b2", 53.5, 50.7, 53.2), ("b2", 112.4, 64.6, 67.2), ("b2", 153.6, 82.3, 84.9)],
  caps=[
   ("Harga mesra\npoket", R, 560, 4.55, 6.0, "💸"),
   ("Dr Isla EB16", R, 560, 6.12, 8.4, "✨", 1),
   (HGS, R, 543, 8.80, 14.2, "💪"), ("Ada\nvibration", R, 672, 10.92, 14.2, "⚡", 1),
   ("4 mode", C, 300, 15.02, 17.0, "✅"), ("12 level", C, 358, 15.54, 17.0, "✅"),
   ("Medium\nto strong", R, 560, 17.05, 18.4, "💪"),
   ("Waktu\npantang", R, 526, 19.26, 23.5, "💗"), ("Bawa pergi\nhospital", R, 646, 20.40, 23.5, "🏥"), ("Sesuai sangat", R, 766, 21.88, 23.5, "✅"),
   ("Ada timer", C, 300, 25.02, 28.4, "⏱️", 1), ("Tahu berapa minit dah pump", C, 358, 26.82, 28.4),
   ("Tekan button vibration", C, 300, 35.42, 38.0, "👆"),
   ("Vibration\nsampai ke sini", R, 560, 38.62, 41.0, "⚡"),
   ("Rasa vibration\nmasa pump", R, 560, 43.40, 45.2, "✨"),
   ("Bantu relief\nclogged duct", R, 560, 45.46, 50.0, "💗"),
   ("Corong lembut", C, 300, 51.94, 53.2, "💗"),
   ("Bateri tahan\n4-5 kali sesi", R, 560, 53.90, 55.75, "🔋"),
   ("Dapat botol\nsekali", R, 560, 55.80, 64.55, "🍼"),
   ("Dapat penutup botol", C, 300, 65.0, 67.2, "✅"),
   ("Ada tip", R, 560, 67.30, 70.6, "✅"), ("Boleh jadi\nbotol baby", R, 624, 67.98, 70.6, "🍼"),
   ("Dust cover\npun dapat", R, 560, 72.20, 73.36, "✅"),
   ("Pump corong", C, 300, 83.92, 84.9, "✨"),
   ("Harga murah", R, 560, 85.0, 87.9, "💸"), ("Berkualiti", R, 624, 86.16, 87.9, "✅"),
   ("Dr Isla EB16", R, 560, 88.42, 91.4, "✨"), ("Wani\napprove", R, 624, 90.16, 91.4, "✅", 1)],
  disc=[(3.68, 6.0), (85.0, 87.9)]),
 # V5: produk sahaja (IMG_1068), tanpa suara, tanpa overlay, muzik. segs = bahagian b2 yang diguna.
 "v5": dict(title=A, src="b2", start=4.3, end=158.4, broll=[], disc=[],
  segs=[(4.3, 7.6), (8.7, 11.3), (17.6, 20.8), (42.6, 45.6), (47.7, 50.6), (53.2, 56.6), (73.0, 75.8), (83.4, 88.6), (93.0, 95.4),
        (107.4, 110.2), (112.2, 114.6), (118.4, 121.2), (125.6, 128.2), (133.0, 135.8), (141.8, 144.4), (153.6, 158.4)],
  caps=[
   ("Ada dust cover", C, 300, 8.9, 11.3, "✅"),
   ("Motor dual tone", C, 300, 17.8, 20.8, "✨"), ("Warna pink cantik", C, 358, 18.9, 20.8, "💗"),
   ("Corong lembut", C, 300, 42.9, 45.6, "💗"),
   ("Kedalaman corong", C, 300, 47.9, 50.6, "👌"), ("2 ruas jari", C, 358, 48.8, 50.6, None, 1),
   ("Super elastic", C, 300, 53.5, 56.6, "✨"),
   ("4 mode", C, 300, 73.2, 75.8, "✅"), ("12 level", C, 358, 74.1, 75.8, "✅"),
   ("Siap ada vibration", C, 300, 83.6, 88.6, "⚡", 1), ("3 level", C, 358, 85.2, 88.6, "✅"),
   ("Ada timer", C, 300, 93.2, 95.4, "⏱️"),
   ("Dapat botol sekali", C, 300, 107.6, 110.2, "🍼"),
   ("Dapat penutup botol", C, 300, 112.4, 114.6, "✅"),
   ("Tip pun lembut", C, 300, 118.6, 121.2, "💗"),
   ("Boleh jadi botol susu baby", C, 300, 125.8, 128.2, "👶"),
   ("Dapat cable", C, 300, 133.2, 135.8, "🔌"),
   ("Dapat manual", C, 300, 142.0, 144.4, "📖"),
   ("Semua dapat sekali", C, 300, 153.9, 158.4, "😍"), ("Tengok beg kuning", C, 358, 155.6, 158.4, "👇", 1)]),
}
_g = PLANS["v5"]["segs"]; PLANS["v5"]["cuts"] = [(a[1], b[0]) for a, b in zip(_g, _g[1:])]
TYPE, TLEN = 1.7, 3.05
TY = {"v1": 235, "v2": 215, "v3": 215, "v4": 235, "v5": 250}

def out_t(P, t): return t - P["start"] - sum(min(t, b) - a for a, b in P["cuts"] if t > a)
def paste(fr, im, side, y):
    fr.alpha_composite(im, (MX - 20 if side == L else W - MX + 20 - im.width if side == R else (W - im.width) // 2, y))

def frame(P, vid, t):
    base = P.get("src", vid); src, ss = base, t
    for k, cs, a, b in P["broll"]:
        if a <= t < b: src, ss = k, cs + out_t(P, t) - out_t(P, a)
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{ss:.3f}", "-i", f"{S}raw/{src}.mov", "-frames:v", "1", "-vf", f"scale={W}:{H}",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
    fr = Image.frombytes("RGB", (W, H), r.stdout).convert("RGBA"); snd = ""
    dt = t - P["start"] - .15; T1, T2 = P["title"]; N = len(T1 + T2)
    if dt < TLEN - .15:
        n = max(0, min(N, int(dt / TYPE * N)))
        for full, s, sz, y, col in ((T1, T1[:n], 82, TY[vid], WHITE), (T2, T2[:max(0, n - len(T1))], 54, TY[vid] + 98, YEL)):
            if s: fr.alpha_composite(cap(s, sz, col=col), ((W - cap(full, sz).width) // 2, y))
        snd = "typing..." if n < N else "TRINGGG~"
    for c in P["caps"]:
        if c[3] <= t < c[4]: paste(fr, cap(c[0], SZ, c[5] if len(c) > 5 else None, YEL if len(c) > 6 else WHITE, c[1]), c[1], c[2])
    if any(a <= t < b for a, b in P["disc"]): paste(fr, cap(DISC, 30), C, 1400)
    if src != base: snd = "[overlay]"
    return fr, snd

def mock(vid):
    P = PLANS[vid]
    for c in P["caps"]: assert c[3] < c[4] and not any(a <= c[3] < b for a, b in P["cuts"]), c
    ts = [P["start"] + 1.1, P["start"] + 2.4] + sorted({round(c[4] - .08, 2) for c in P["caps"]})
    fs = font(26, 500); shots = []
    for t in ts:
        fr, snd = frame(P, vid, t); o = out_t(P, t)
        s = Image.new("RGB", (460, 862), (24, 24, 30)); s.paste(fr.convert("RGB").resize((450, 800), Image.LANCZOS), (5, 5))
        ImageDraw.Draw(s).text((12, 832), f"{int(o//60)}:{o%60:04.1f}  {snd}", font=fs, fill=YEL, anchor="lm"); shots.append(s)
        fr.convert("RGB").save(f"{O}{vid}_{t:06.2f}.jpg", quality=90)
    n = len(shots) if len(shots) <= 20 else 15; cols = 5
    for k in range(0, len(shots), n):  # pecah 2 helai kalau panjang
        part = shots[k:k + n]; sheet = Image.new("RGB", (cols * 460, math.ceil(len(part) / cols) * 862), (24, 24, 30))
        for i, s in enumerate(part): sheet.paste(s, (i % cols * 460, i // cols * 862))
        sheet.save(f"{O}DrIsla_{vid}_mockup{'_' + str(k // n + 1) if len(shots) > n else ''}.jpg", quality=86)
    print(vid, len(shots), "durasi", round(out_t(P, P["end"]), 1))

def cutaudio(vid):  # semak titik potong: audio 16k selepas cut
    P = PLANS[vid]; cond = "+".join(f"between(t,{a},{b})" for a, b in P["cuts"]) or "0"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{S}raw/{vid}.mov", "-vn", "-ac", "1", "-ar", "16000", "-af",
        f"asetnsamples=160,aselect='gte(t,{P['start']})*lt(t,{P['end']})*not({cond})',asetpts=N/SR/TB", f"{O}{vid}_cut.wav"], check=True)

FPS, SR = 30, 48000
def tring(vol):  # sama dengan video sakura
    t = np.arange(int(SR * 1.6)) / SR
    s = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((2093, 1), (3136, .45), (4186, .3), (5274, .15)))
    s *= np.exp(-t * 3.2) * (1 - np.exp(-t * 400)) * (1 + .25 * np.sin(2 * np.pi * 9 * t))
    return s / np.abs(s).max() * .5 * vol

def reader(src, ss):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "2", "-ss", f"{ss}", "-i", f"{S}raw/{src}.mov", "-an", "-vf", f"fps={FPS},scale={W}:{H}",
                             "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, bufsize=W * H * 3)
def getf(p):
    b = p.stdout.read(W * H * 3)
    return np.frombuffer(b, np.uint8).reshape(H, W, 3).copy() if len(b) == W * H * 3 else None

def runs(P):  # (frame mula, frame tamat) bahagian yang disimpan
    e = [P["start"]] + [x for c in P["cuts"] for x in c] + [P["end"]]
    return [(round(a * FPS), round(b * FPS)) for a, b in zip(e[::2], e[1::2])]

def audio(vid, P):
    n = sum(b - a for a, b in runs(P)) * SR // FPS
    if vid == "v5": y = np.zeros((n, 2), np.float32)  # tanpa suara
    else:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{S}raw/{vid}.mov", "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.float32).reshape(-1, 2); segs = []; f = int(.012 * SR); spf = SR // FPS
        for a, b in runs(P):
            g = x[a * spf:b * spf].copy(); g[:f] *= np.linspace(0, 1, f)[:, None]; g[-f:] *= np.linspace(1, 0, f)[:, None]; segs.append(g)
        y = np.concatenate(segs)
    i = int((.15 + TYPE) * SR); g = tring(.55); y[i:i + len(g)] += g[:, None]
    print(vid, "audio peak", round(float(np.abs(y).max()), 2)); np.clip(y, -.98, .98).astype(np.float32).tofile(f"{O}{vid}.f32")

def render(vid):
    P = PLANS[vid]; base = P.get("src", vid); audio(vid, P); ot = lambda t: out_t(P, t)
    items = []
    def add(im, side, y, a, b, kind="pop"):
        x = side if isinstance(side, int) else MX - 20 if side == L else W - MX + 20 - im.width if side == R else (W - im.width) // 2
        q = np.asarray(im).astype(np.float32); items.append((q[..., :3], q[..., 3:] / 255, x, y, a, b, kind))
    for c in P["caps"]: add(cap(c[0], SZ, c[5] if len(c) > 5 else None, YEL if len(c) > 6 else WHITE, c[1]), c[1], c[2], ot(c[3]), ot(c[4]))
    for a, b in P["disc"]: add(cap(DISC, 30), C, 1400, ot(a), ot(b))
    T1, T2 = P["title"]; N = len(T1 + T2)
    for n in range(1, N + 1):
        a = .15 + TYPE * n / N; b = .15 + TYPE * (n + 1) / N if n < N else TLEN
        for full, s, sz, y, col in ((T1, T1[:n], 82, TY[vid], WHITE), (T2, T2[:max(0, n - len(T1))], 54, TY[vid] + 98, YEL)):
            if s: add(cap(s, sz, col=col), (W - cap(full, sz).width) // 2, y, a, b, "hold" if n < N else "out")
    rs = runs(P); total = sum(b - a for a, b in rs); rate = min(4500, int(28e6 * 8 / (total / FPS) / 1000 - 170))
    out = f"{O}Pam_Corong_DrIsla_{vid.upper()}.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", f"{O}{vid}.f32", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "fast", "-crf", "22",
        "-maxrate", f"{rate}k", "-bufsize", f"{2 * rate}k", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    bro = [(k, cs, round(ot(a) * FPS), round(ot(b) * FPS)) for k, cs, a, b in P["broll"]]; alt = {}; m = 0
    for a, b in rs:
        main = reader(base, a / FPS)
        for _ in range(a, b):
            fr = getf(main); assert fr is not None, (vid, m)
            for k, cs, p, q in bro:
                if p <= m < q:
                    if p not in alt: alt[p] = reader(k, cs)
                    fr = getf(alt[p])
                    if m == q - 1: alt[p].kill()
            t = m / FPS
            for rgb, al, x, y, u, v, kind in items:
                if not u <= t < v: continue
                fi = min(1, (t - u) / .25 + .1) if kind == "pop" else 1
                fo = min(1, (v - t) / .2) if kind != "hold" else 1
                yy = y + (int(24 * (1 - fi) ** 2) if kind == "pop" else 0); h, w = al.shape[:2]; g = al * (fi * fo)
                fr[yy:yy + h, x:x + w] = (fr[yy:yy + h, x:x + w] * (1 - g) + rgb * g + .5).astype(np.uint8)
            enc.stdin.write(fr.tobytes()); m += 1
        main.kill()
    enc.stdin.close(); assert enc.wait() == 0
    print(out, round(os.path.getsize(out) / 1e6, 1), "MB", round(total / FPS, 1), "s", flush=True)

{"mock": mock, "cutaudio": cutaudio, "render": render}[sys.argv[2]](sys.argv[1])
