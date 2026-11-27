"""Original soft lo-fi background track, synthesised from scratch (royalty-free).

~80 BPM, Fmaj7 - Em7 - Dm7 - Cmaj7, electric piano + soft bass + gentle drums.
Intro (hook) is piano-only, drums enter at `drums_in`, fades out at the end.
"""
import math
import numpy as np

SR = 44100
BPM = 80
BEAT = 60 / BPM
BAR = 4 * BEAT

def midi_hz(m): return 440.0 * 2 ** ((m - 69) / 12)

# voicings (MIDI) and bass roots
CHORDS = [
    ([53, 57, 60, 64, 67], 41),   # Fmaj9-ish: F A C E G
    ([52, 55, 59, 62, 66], 40),   # Em9:  E G B D F#
    ([50, 53, 57, 60, 64], 38),   # Dm9:  D F A C E
    ([48, 52, 55, 59, 62], 36),   # Cmaj9: C E G B D
]
# sparse melody (bar index within 4-bar cycle, beat offset, midi)
MELODY = [(0, 2.5, 76), (0, 3.0, 74), (1, 1.5, 71), (1, 2.0, 74), (2, 2.5, 72), (2, 3.0, 69),
          (3, 1.0, 67), (3, 2.5, 71)]

def _env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)

def epiano(f, dur, vel):
    n = int(dur * SR); t = np.arange(n) / SR
    idx = 1.8 * np.exp(-t / 0.35)                      # FM bell attack that mellows
    mod = np.sin(2 * math.pi * f * t) * idx
    s = np.sin(2 * math.pi * f * t + mod) + 0.25 * np.sin(2 * math.pi * 2 * f * t) * np.exp(-t / 0.4)
    trem = 1 + 0.12 * np.sin(2 * math.pi * 4.5 * t)
    return vel * s * trem * _env(n, 0.006, 1.1)

def bass(f, dur, vel):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.sin(2 * math.pi * f * t) + 0.18 * np.sin(2 * math.pi * 2 * f * t)
    env = np.minimum(1, t / 0.02) * np.exp(-t / 0.9)
    return vel * s * env

def kick(vel):
    n = int(0.35 * SR); t = np.arange(n) / SR
    f = 50 + 70 * np.exp(-t / 0.03)
    return vel * np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t / 0.12)

def _noise(n, seed):
    return np.random.default_rng(seed).standard_normal(n)

def snare(vel, seed):
    n = int(0.25 * SR)
    x = _noise(n, seed)
    x = x - np.convolve(x, np.ones(8) / 8, mode="same")   # brighten
    x = np.convolve(x, np.ones(3) / 3, mode="same")       # soften
    t = np.arange(n) / SR
    body = 0.4 * np.sin(2 * math.pi * 190 * t) * np.exp(-t / 0.04)
    return vel * (x * 0.6 * np.exp(-t / 0.06) + body)

def hat(vel, seed):
    n = int(0.06 * SR)
    x = _noise(n, seed)
    x = x - np.convolve(x, np.ones(4) / 4, mode="same")
    return vel * x * _env(n, 0.001, 0.015)

def _lowpass(x, k):
    return np.convolve(x, np.ones(k) / k, mode="same")

def _reverb(x, secs=1.4, mix=0.22):
    n = int(secs * SR)
    ir = _noise(n, 99) * np.exp(-np.arange(n) / SR / (secs / 5))
    ir = _lowpass(ir, 6); ir /= np.sqrt((ir ** 2).sum())
    L = len(x) + n
    nfft = 1 << (L - 1).bit_length()
    wet = np.fft.irfft(np.fft.rfft(x, nfft) * np.fft.rfft(ir, nfft), nfft)[:len(x)]
    return (1 - mix) * x + mix * wet

def lofi_track(total, drums_in=3.0, fade=2.0):
    n = int((total + 2) * SR)
    keys = np.zeros(n); low = np.zeros(n); drums = np.zeros(n); mel = np.zeros(n)
    def add(buf, t, s):
        o = int(t * SR)
        if o >= len(buf): return
        buf[o:o + len(s)] += s[:len(buf) - o]
    rng = np.random.default_rng(7)
    bars = int(math.ceil(total / BAR)) + 1
    swing = 0.06
    for b in range(bars):
        t0 = b * BAR
        notes, root = CHORDS[b % 4]
        # keys: beat 1 (full) + "and" of 2 (softer), gentle strum
        for hit, vel in ((0.0, 0.16), (1.5, 0.10), (3.0, 0.07)):
            for k, m in enumerate(notes):
                add(keys, t0 + hit * BEAT + k * 0.012, epiano(midi_hz(m), 2.2, vel * (0.9 + 0.2 * rng.random())))
        if t0 >= drums_in - 0.01:
            add(low, t0, bass(midi_hz(root), BEAT * 2.2, 0.24))
            add(low, t0 + 2.5 * BEAT, bass(midi_hz(root + 7), BEAT * 1.3, 0.16))
            add(drums, t0, kick(0.38)); add(drums, t0 + 2.5 * BEAT, kick(0.24))
            add(drums, t0 + BEAT, snare(0.16, b * 2)); add(drums, t0 + 3 * BEAT, snare(0.16, b * 2 + 1))
            for e in range(8):
                off = e * BEAT / 2 + (swing if e % 2 else 0)
                add(drums, t0 + off, hat(0.05 if e % 2 else 0.07, b * 16 + e))
            if b % 8 >= 4:     # melody on alternate 4-bar phrases
                for (bi, bt, m) in MELODY:
                    if bi == b % 4:
                        add(mel, t0 + bt * BEAT, epiano(midi_hz(m), 1.6, 0.07))
    keys = _lowpass(keys, 3)
    drums = _lowpass(drums, 2)
    mix = keys + low + drums * 0.9 + mel
    crackle = np.zeros(n)
    pos = rng.integers(0, n, int(total * 6))
    crackle[pos] = rng.uniform(-0.02, 0.02, len(pos))
    mix = _reverb(mix) + _lowpass(crackle, 3)
    mix = mix[:int(total * SR)]
    t = np.arange(len(mix)) / SR
    env = np.minimum(1, t / 0.6) * np.clip((total - t) / fade, 0, 1)
    mix *= env
    return mix / (np.abs(mix).max() + 1e-9)
