#!/usr/bin/env python3
"""Generate animated captions (ASS) for the BabyRun Protein Shake video.

- Caption hanya untuk main point.
- Setiap perkataan "fly in" satu-satu, ikut timing suara.
- Nama produk guna font lain (Playfair Display ExtraBold Italic).
- Tiada kotak di belakang teks (outline + shadow sahaja).

Usage: python3 captions.py  -> writes captions.ass
Render (JANGAN jalan lagi sampai review siap):
  ffmpeg -i raw.mov -vf "subtitles=captions.ass:fontsdir=fonts" -c:a copy out.mp4
"""
from pathlib import Path
from PIL import ImageFont
from fontTools.ttLib import TTFont

ROOT = Path(__file__).parent
W, H = 1080, 1920
CENTER_Y = 520          # kawasan dinding di atas kepala, tak tutup muka/produk
MAX_W = 940
LINE_GAP = 1.08

STYLES = {
    # name: (font file, family, size, primary colour, outline colour, outline, shadow)
    "Cap":  ("Montserrat-ExtraBold.ttf", "Montserrat ExtraBold", 92, "&H00FFFFFF", "&H00000000", 6, 4),
    "Prod": ("PlayfairDisplay-ExtraBoldItalic.ttf", "Playfair Display ExtraBold Italic", 150,
             "&H00EEF8FF", "&H0018243B", 7, 5),
}
HL = "&H004DD8FF&"   # kuning untuk keyword (BGR)

# (start, end, style, [ (word, t_appear, highlight, scale) | "\n" ])
CAPTIONS = [
    (1.30, 3.75, "Cap", [("TAK", 1.38, 0, 1), ("SEMPAT", 1.50, 0, 1), "\n", ("NAK", 1.84, 0, 1),
                         ("MAKAN?", 2.02, 1, 1)]),
    (3.78, 6.85, "Prod", [("BabyRun", 3.82, 0, 1), "\n", ("Protein", 4.44, 0, .62),
                          ("Shake", 4.94, 0, .62)]),
    (7.15, 10.15, "Cap", [("SANGAT", 7.22, 0, 1), "\n", ("CONVENIENT", 7.82, 1, 1.1)]),
    (10.40, 13.60, "Cap", [("BAWA", 10.46, 0, 1), ("KE", 10.80, 0, 1), ("OFIS", 10.86, 1, 1),
                           "\n", ("&", 11.60, 0, 1), ("TRAVEL", 12.00, 1, 1)]),
    (16.45, 18.10, "Cap", [("BOLEH", 16.50, 0, 1), ("CAMPUR", 16.78, 0, 1), "\n",
                           ("AIR", 17.48, 1, 1), ("KOSONG", 17.68, 1, 1)]),
    (18.95, 21.15, "Cap", [("LAGI", 19.02, 0, 1), ("SEDAP", 19.26, 0, 1), "\n",
                           ("DENGAN", 19.78, 0, 1), ("SUSU", 20.20, 1, 1)]),
    (23.30, 25.70, "Cap", [("TEXTURE", 23.54, 0, 1), "\n", ("MACAM", 23.92, 0, 1),
                           ("AISKRIM", 24.34, 1, 1)]),
    (27.45, 31.70, "Cap", [("OAT", 27.60, 1, .8), ("•", 27.90, 0, .8), ("CHIA", 28.00, 1, .8),
                           ("SEED", 28.40, 1, .8), ("•", 28.70, 0, .8), ("CEREAL", 28.82, 1, .8),
                           "\n", ("KENYANG", 30.44, 0, 1), ("LEBIH", 30.72, 0, 1),
                           ("LAMA", 31.10, 0, 1)]),
    (32.50, 35.00, "Cap", [("CUMA", 32.66, 0, 1), ("159", 33.18, 1, 1.5), "\n",
                           ("KALORI", 33.55, 0, 1)]),
    (35.90, 37.55, "Cap", [("PUAS", 36.24, 0, 1), ("&", 36.60, 0, 1), ("KENYANG", 36.96, 1, 1)]),
    (45.00, 47.95, "Cap", [("WAJIB", 45.32, 0, 1), ("STAND BY", 45.64, 1, 1), "\n",
                           ("DI", 46.32, 0, 1), ("RUMAH!", 46.56, 0, 1)]),
]

FLY_MS = 300      # tempoh terbang masuk
FLY_DY = 140      # mula dari bawah sejauh ini (px)
LEAD = 0.06       # muncul sedikit sebelum perkataan disebut


def pil_font(style, size):
    file = ROOT / "fonts" / STYLES[style][0]
    tt = TTFont(file)
    os2, upm = tt["OS/2"], tt["head"].unitsPerEm
    # libass: font size = winAscent + winDescent; convert to PIL em size
    ratio = upm / (os2.usWinAscent + os2.usWinDescent)
    return ImageFont.truetype(str(file), max(1, round(size * ratio)))


def ts(t):
    t = max(0, t)
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def layout(style, tokens):
    base = STYLES[style][2]
    lines, cur = [], []
    for tok in tokens:
        if tok == "\n":
            lines.append(cur); cur = []
        else:
            cur.append(tok)
    lines.append(cur)
    out = []
    heights = [base * max(t[3] for t in ln) for ln in lines]
    total_h = sum(h * LINE_GAP for h in heights)
    y = CENTER_Y - total_h / 2
    for ln, lh in zip(lines, heights):
        sp = pil_font(style, base).getlength(" ")
        widths = [pil_font(style, base * t[3]).getlength(t[0]) for t in ln]
        line_w = sum(widths) + sp * (len(ln) - 1)
        assert line_w <= MAX_W, f"line too wide ({line_w:.0f}px): {[t[0] for t in ln]}"
        x = W / 2 - line_w / 2
        cy = y + lh * LINE_GAP / 2
        for tok, w in zip(ln, widths):
            out.append((tok, x + w / 2, cy))
            x += w + sp
        y += lh * LINE_GAP
    return out


def main():
    head = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}",
        "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, "
        "Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
    ]
    for name, (_, fam, size, pc, oc, bord, shad) in STYLES.items():
        head.append(f"Style: {name},{fam},{size},{pc},{pc},{oc},&H96000000,0,0,0,0,100,100,0,0,"
                    f"1,{bord},{shad},5,0,0,0,1")   # BorderStyle 1 = outline, tiada kotak
    head += ["", "[Events]",
             "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]

    ev = []
    for start, end, style, tokens in CAPTIONS:
        size = STYLES[style][2]
        for i, ((word, t, hl, sc), x, y) in enumerate(layout(style, tokens)):
            t0 = max(start, t - LEAD)
            rot = 14 if i % 2 == 0 else -14
            fs = round(size * sc)
            colour = f"\\1c{HL}" if hl else ""
            tags = (
                f"\\an5\\fs{fs}{colour}"
                f"\\move({x:.0f},{y + FLY_DY:.0f},{x:.0f},{y:.0f},0,{FLY_MS})"
                f"\\frz{rot}\\fscx150\\fscy150\\blur3"
                f"\\t(0,{int(FLY_MS*0.7)},\\frz0\\fscx92\\fscy92\\blur0)"
                f"\\t({int(FLY_MS*0.7)},{FLY_MS},\\fscx100\\fscy100)"
                f"\\fad(140,160)"
            )
            ev.append(f"Dialogue: 0,{ts(t0)},{ts(end)},{style},,0,0,0,,{{{tags}}}{word}")

    (ROOT / "captions.ass").write_text("\n".join(head + ev) + "\n", encoding="utf-8")
    print(f"wrote captions.ass ({len(ev)} words, {len(CAPTIONS)} captions)")


if __name__ == "__main__":
    main()
