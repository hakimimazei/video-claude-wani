import json, sys, os, subprocess, wave, numpy as np
W = os.path.dirname(os.path.abspath(__file__)) + "/"
def words(v): return [w for s in json.load(open(W + v + ".json")) for w in s["words"]]
def rms(v):
    a = np.frombuffer(wave.open(W + v + ".wav").readframes(10**9), np.int16).astype(np.float32)
    fr = 160; n = len(a) // fr; return np.sqrt((a[:n * fr].reshape(n, fr) ** 2).mean(1))  # 10ms
def find(v, a, b):
    """a/b = teks perkataan pertama/akhir (dengan masa anggaran) -> (s,e) dipotong pada titik senyap terdekat."""
    ws = words(v); E = rms(v)
    def idx(spec):
        t, tm = spec; c = [i for i, w in enumerate(ws) if w["w"].strip().lower().strip(".,?!").startswith(t.lower()) and abs(w["s"] - tm) < 1.0]
        assert c, (v, spec); return c[0]
    i, j = idx(a), idx(b)
    s0 = ws[i]["s"]; e0 = ws[j]["e"]
    lo = max(ws[i - 1]["e"] if i else 0, s0 - 0.35); k0, k1 = int(lo * 100), int((s0 + 0.05) * 100)
    s = (k0 + int(np.argmin(E[k0:k1]))) / 100 if k1 > k0 else s0 - 0.1
    nxt = ws[j + 1]["s"] if j + 1 < len(ws) else e0 + 0.5
    hi = min(nxt - 0.12, e0 + 0.4); k0, k1 = int((e0 - 0.08) * 100), int(hi * 100)
    e = (k0 + int(np.argmin(E[k0:k1]))) / 100 if k1 > k0 else min(e0, nxt - 0.12)
    e = min(e + 0.04, nxt - 0.12)
    return round(max(0, s - 0.04), 2), round(e, 2)
COMBOS = {
 "c1": [("v3", ("Buka", 0.0), ("gila", 4.9)),
        ("v2", ("Tidai", 0.0), ("ni", 5.3)),
        ("v2", ("Korang", 7.7), ("dek", 11.7)),
        ("v4", ("Laundry", 22.5), ("gila", 35.3)),
        ("v4", ("Memang", 35.7), ("ni", 42.4)),
        ("v1", ("Sekarang", 33.0), ("ni", 41.9))],
 "c2": [("v1", ("Kalau", 0.0), ("ni", 5.1)),
        ("v4", ("Siapa", 6.1), ("load", 9.3)),
        ("v3", ("Yang", 5.5), ("-sangat", 12.6)),
        ("v3", ("Satu", 15.5), ("pods", 20.7)),
        ("v3", ("Dan", 21.4), ("antibacterial", 25.3)),
        ("v3", ("Dan", 28.0), ("banyak", 31.6)),
        ("v2", ("Kalau", 34.9), ("dooh", 46.6)),
        ("v2", ("Korang", 48.6), ("kuning", 53.7))],
}
if __name__ == "__main__":
    c = sys.argv[1]; segs = []; T = 0; tr = []
    for k, (v, a, b) in enumerate(COMBOS[c]):
        s, e = find(v, a, b); segs.append((v, s, e)); 
        for w in words(v):
            if s <= w["s"] < e: tr.append(dict(w=w["w"], s=round(w["s"] - s + T, 2), e=round(w["e"] - s + T, 2), src=v, rs=w["s"]))
        print(f"{k}: {v} {s:6.2f}-{e:6.2f} -> {T:6.2f}  {' '.join(w['w'].strip() for w in words(v) if s <= w['s'] < e)}")
        T += e - s
    print("TOTAL", round(T, 2))
    json.dump(dict(segs=segs, words=tr), open(W + c + "_plan.json", "w"), ensure_ascii=False, indent=0)
    # bina video sambungan (zoom selang-seli 1.00 / 1.07 untuk sorok jump cut)
    args = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]; fc = []
    for k, (v, s, e) in enumerate(segs):
        args += ["-ss", f"{s}", "-t", f"{e - s:.3f}", "-i", W + f"raw/{v}.mov"]
        z = 1.07 if k % 2 else 1.0
        fc.append(f"[{k}:v]fps=30,scale={int(1080*z)//2*2}:{int(1920*z)//2*2},crop=1080:1920:(iw-1080)/2:(ih-1920)*0.35,setsar=1,format=yuv420p,setpts=PTS-STARTPTS[v{k}]")
        d = e - s; fc.append(f"[{k}:a]aresample=48000,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={d-0.03:.3f}:d=0.03[a{k}]")
    fc.append("".join(f"[v{k}][a{k}]" for k in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=1[v][a]")
    args += ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "15", "-preset", "fast", "-c:a", "pcm_s16le", W + f"raw/{c}.mov"]
    subprocess.run(args, check=True); print("built", c)
