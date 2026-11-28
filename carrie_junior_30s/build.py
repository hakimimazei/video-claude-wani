#!/usr/bin/env python3
"""Build a 30s vertical (9:16) Carrie Junior product video from raw iPhone clips.

Usage: python3 build.py <src_dir> <out_dir>
src_dir must contain IMG_6707.MOV .. IMG_6710.MOV
"""
import subprocess, sys, os, wave
import numpy as np

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "Mali-Bold.ttf")
W, H, FPS = 1080, 1920, 30

# (clip, start, duration, caption line1, caption line2)
SHOTS = [
    ("IMG_6710", 0.2, 3.0, "Dulu anak I susah nak mandi...", "Sekarang dia yang ajak mandi tauu"),
    ("IMG_6707", 0.0, 3.0, "Ni lah dia Carrie Junior", "Hair & Body Wash"),
    ("IMG_6708", 10.5, 4.5, "Pam sikit je dah cukup", "Buih dia banyak gilaa"),
    ("IMG_6708", 3.5, 3.0, "Lembut je kat kulit si kecil", "Bau dia wangi susu sangat"),
    ("IMG_6709", 0.0, 4.0, "Formula Double Milk", "Lepas mandi kulit lembut je"),
    ("IMG_6708", 30.0, 3.0, "Tengok tu happy je dia", "Mak pun happy laa"),
    ("IMG_6710", 5.0, 3.0, "Siap dapat FREE TOY", "Anak mesti suka!"),
    ("IMG_6708", 16.0, 3.0, "Rambut dengan badan", "Satu botol je, jimat!"),
    ("IMG_6707", 6.2, 3.5, "Cepat grab sebelum habis", "Tekan beg kuning kat bawah tu"),
]
TOTAL = sum(s[2] for s in SHOTS)
assert abs(TOTAL - 30.0) < 1e-6, TOTAL


def esc(t):
    return t.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace("%", "\\%")


def caption_filters(l1, l2, dur):
    # TikTok-style caption: casual rounded font, white with thin dark outline, 2 lines, upper third
    f = []
    for i, line in enumerate((l1, l2)):
        if not line:
            continue
        f.append(
            f"drawtext=fontfile={FONT}:text='{esc(line)}':fontsize=54:fontcolor=white:"
            f"borderw=3:bordercolor=black@0.85:shadowcolor=black@0.35:shadowx=0:shadowy=3:"
            f"x=(w-text_w)/2:y={330 + i * 66}"
        )
    return f


segs = []
for i, (clip, ss, dur, l1, l2) in enumerate(SHOTS):
    out = os.path.join(OUT, f"seg{i:02d}.mp4")
    vf = [
        f"scale={W}:{H}:force_original_aspect_ratio=increase",
        f"crop={W}:{H}",
        f"fps={FPS}",
        "eq=saturation=1.12:contrast=1.04:brightness=0.02",
        "format=yuv420p",
    ] + caption_filters(l1, l2, dur)
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", str(dur),
        "-i", os.path.join(SRC, clip + ".MOV"),
        "-vf", ",".join(vf),
        "-af", "aresample=48000,aformat=channel_layouts=stereo",
        "-map", "0:v:0", "-map", "0:a:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-c:a", "aac", "-b:a", "192k", out,
    ], check=True)
    segs.append(out)
    print("built", out)

with open(os.path.join(OUT, "list.txt"), "w") as fh:
    for s in segs:
        fh.write(f"file '{os.path.abspath(s)}'\n")
joined = os.path.join(OUT, "joined.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0",
                "-i", os.path.join(OUT, "list.txt"), "-c", "copy", joined], check=True)

# ---- Synthesize a light, cheerful royalty-free music bed (numpy only) ----
SR = 48000
bpm = 112
beat = 60 / bpm
n = int(SR * TOTAL)
mix = np.zeros(n)


def note(freq, start, length, amp, harmonics=(1, .5, .25, .12), decay=3.5):
    s = int(start * SR)
    L = min(int(length * SR), n - s)
    if L <= 0:
        return
    t = np.arange(L) / SR
    w = sum(a * np.sin(2 * np.pi * freq * (k + 1) * t) for k, a in enumerate(harmonics))
    env = np.exp(-decay * t) * np.minimum(1, t / 0.005)
    mix[s:s + L] += amp * w * env


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


# I-V-vi-IV in C major, one chord per bar (4 beats)
chords = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]
bass = [36, 43, 45, 41]
bar = 4 * beat
t0 = 0.0
b = 0
rng = np.random.default_rng(7)
while t0 < TOTAL:
    ch = chords[b % 4]
    note(hz(bass[b % 4]), t0, bar, 0.30, (1, .3), decay=1.2)
    for k in range(8):  # eighth-note arpeggio pluck
        m = ch[[0, 1, 2, 1, 0, 1, 2, 1][k]] + (12 if k in (2, 6) else 0)
        note(hz(m + 12), t0 + k * beat / 2, beat, 0.12, decay=6)
    for k in range(4):  # soft shaker on offbeats
        s = int((t0 + k * beat + beat / 2) * SR)
        L = min(int(0.06 * SR), n - s)
        if L > 0:
            mix[s:s + L] += 0.04 * rng.standard_normal(L) * np.exp(-60 * np.arange(L) / SR)
    t0 += bar
    b += 1

# fade in/out, normalise
fi, fo = int(0.5 * SR), int(1.5 * SR)
mix[:fi] *= np.linspace(0, 1, fi)
mix[-fo:] *= np.linspace(1, 0, fo)
mix = mix / np.max(np.abs(mix)) * 0.6
pcm = (np.stack([mix, mix], 1) * 32767).astype(np.int16)
music = os.path.join(OUT, "music.wav")
with wave.open(music, "wb") as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
    wf.writeframes(pcm.tobytes())

final = os.path.join(OUT, "CarrieJunior_30s.mp4")
subprocess.run([
    "ffmpeg", "-v", "error", "-y", "-i", joined, "-i", music,
    "-filter_complex",
    "[0:a]volume=0.35[amb];[1:a]volume=0.9[mus];"
    "[amb][mus]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a];"
    "[0:v]fade=t=in:st=0:d=0.3,fade=t=out:st=29.4:d=0.6[v]",
    "-map", "[v]", "-map", "[a]", "-t", "30",
    "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-movflags", "+faststart",
    "-c:a", "aac", "-b:a", "192k", final,
], check=True)
print("FINAL", final)
