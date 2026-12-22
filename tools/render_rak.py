# Render MP4. Guna: WORK=<folder> python3 tools/render_rak.py v1|v2|v3|v4|gabung1|gabung2 [threads]
import re
from combo_rak import *
FPS = 30
sn = lambda x: round(x * FPS) / FPS
def loud(v):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", S + f"raw/{v}.mov", "-vn", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])
def plan(n):
    if n in PLANS:
        P = PLANS[n]; segs = [(n, a, b) for a, b in P["keep"]]; C = dict(ty=P["ty"], segs=segs, over=[], caps=[], fb=[])
    else: C = COMBO[n]
    off, o = [], 0
    for _, a, b in C["segs"]: off.append(o); o += sn(b - a)
    caps, fbs = [], []
    if n in PLANS:   # caption boleh merentas potongan
        def mt(t):
            for (_, a, b), of in zip(C["segs"], off):
                if t <= a: return of
                if t <= b: return min(of + t - a, of + sn(b - a))
            return o
        caps = [(c, mt(c[2]), mt(c[3]), P["y"]) for c in P["caps"]]; fbs = [(k, mt(a), mt(b), y) for k, a, b, y in P["fb"]]
    else:
        for i, (v, a, b) in enumerate(C["segs"]):
            end = off[i] + sn(b - a); cs, fs = items(C, i)
            for c in cs:
                y = PLANS[v]["y"]
                for si, x, z, _, _, cy in C["over"]:
                    if si == i and x <= (c[2] + c[3]) / 2 < z: y = cy
                caps.append((c, off[i] + c[2] - a, min(end, off[i] + c[3] - a), y))
            fbs += [(k, off[i] + x - a, min(end, off[i] + y - a), fy) for k, x, y, fy in fs]
    over = [(off[i] + x - C["segs"][i][1], off[i] + z - C["segs"][i][1], bs, kind) for i, x, z, bs, kind, _ in C["over"]]
    return C, o, caps, fbs, over
def audio(n):
    """Bina trek audio penuh sample demi sample (elak audio terputus di hujung)."""
    C, total, _, fbs, _ = plan(n); sr = 48000; srcs = {v for v, _, _ in C["segs"]}
    L = {v: loud(v) for v in srcs} if len(srcs) > 1 else {}; ref = max(L.values()) if L else 0; out = []
    for v, a, b in C["segs"]:
        m = round(sn(b - a) * sr); raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{b-a+.2:.3f}", "-i", S + f"raw/{v}.mov", "-vn", "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.float32).reshape(-1, 2)[:m].copy(); assert len(x) == m
        f = np.linspace(0, 1, 960)[:, None]; x[:960] *= f; x[-960:] *= f[::-1]; out.append(x * 10 ** ((min(6, ref - L[v]) if L else 0) / 20))
    mix = np.concatenate(out)
    for f, t, g in [("tring_intro.wav", T0 + TYPE, .55)] + [("ding_feedback.wav", a, .5) for _, a, _, _ in fbs]:
        x = np.frombuffer(wave.open(O + f).readframes(10**9), np.int16) / 32768 * g; i = round(t * sr); x = x[:len(mix) - i]; mix[i:i + len(x)] += x[:, None]
    p = O + n + "_audio.f32"; mix.astype(np.float32).tofile(p); return p
def mux(n, name):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", O + n + "_video.mp4", "-f", "f32le", "-ar", "48000", "-ac", "2", "-i", audio(n), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "alimiter=limit=0.95:level=0", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", O + name], check=True)
def render(n, th):
    C, total, caps, fbs, over = plan(n); T = O + n + "_"
    args = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]; fc = []; k = 0
    def inp(*a): nonlocal k; args.extend(a); k += 1; return k - 1
    for i, (v, a, b) in enumerate(C["segs"]):
        d = sn(b - a); j = inp("-ss", f"{a:.3f}", "-t", f"{d+.2:.3f}", "-i", S + f"raw/{v}.mov")
        fc.append(f"[{j}:v]fps={FPS},scale={W}:{H},setsar=1,format=yuv420p,trim=duration={d:.4f},setpts=PTS-STARTPTS[sv{i}]")
    m = len(C["segs"]); fc.append("".join(f"[sv{i}]" for i in range(m)) + f"concat=n={m}:v=1:a=0[base]"); prev = "base"
    for q, (a, b, bs, kind) in enumerate(over):
        d = b - a; en = f"enable='between(t,{a:.3f},{b:.3f})'"
        if kind == "bubble":
            fc.append(f"[{prev}]split[pa{q}][pb{q}]"); prev = f"pa{q}"
            z = 1600; mk = Image.new("L", (z, z)); ImageDraw.Draw(mk).ellipse((0, 0, z - 1, z - 1), fill=255); mk.resize((400, 400), Image.LANCZOS).save(T + "mask.png")
            r = Image.new("RGBA", (1664, 1664)); ImageDraw.Draw(r).ellipse((0, 0, 1663, 1663), fill="white"); r.resize((416, 416), Image.LANCZOS).save(T + "ring.png")
        j = inp("-ss", f"{bs:.3f}", "-t", f"{d:.3f}", "-i", S + "raw/v2.mov")
        fc.append(f"[{j}:v]fps={FPS},scale={W}:{H},setsar=1,format=yuva420p,fade=t=in:d=0.15:alpha=1,fade=t=out:st={d-.15:.3f}:d=0.15:alpha=1,setpts=PTS+{a:.3f}/TB[ov{q}]" if a > .1 else
                  f"[{j}:v]fps={FPS},scale={W}:{H},setsar=1,format=yuva420p,fade=t=out:st={d-.15:.3f}:d=0.15:alpha=1[ov{q}]")
        fc.append(f"[{prev}][ov{q}]overlay=eof_action=pass:{en}[pv{q}]"); prev = f"pv{q}"
        if kind == "bubble":
            r = inp("-i", T + "ring.png"); mk = inp("-loop", "1", "-framerate", str(FPS), "-t", f"{total:.3f}", "-i", T + "mask.png")
            fc.append(f"[pb{q}]crop=640:640:190:480,scale=400:400,format=rgba[fc{q}];[{mk}:v]format=gray[mk{q}];[fc{q}][mk{q}]alphamerge[fa{q}]")
            fc.append(f"[{prev}][{r}:v]overlay=332:1032:{en}[pr{q}];[pr{q}][fa{q}]overlay=340:1040:eof_action=pass:{en}[ps{q}]"); prev = f"ps{q}"
    for i in range(len(TITLE) + 1): title(i).save(f"{T}t{i:02d}.png")
    tw = title(0).width; j = inp("-framerate", f"{len(TITLE)/TYPE:.4f}", "-i", T + "t%02d.png")
    fc.append(f"[{j}:v]fps={FPS},tpad=stop_mode=clone:stop_duration=2,format=rgba,fade=t=out:st={TEND-T0-.3:.2f}:d=0.3:alpha=1,setpts=PTS+{T0}/TB[ti];[{prev}][ti]overlay={(W-tw)//2}:{C['ty']}:eof_action=pass:enable='between(t,{T0},{TEND})'[vt]"); prev = "vt"
    pops = []
    for c, a, b, y in caps:
        em, yel = (tuple(c[4:]) + (None, 0))[:2] if len(c) < 6 else c[4:6]
        pops.append((cap(c[0], em, YEL if yel else WHITE), a, b, y + c[1] * 82))
    pops += [(FB[f](), a, b, y) for f, a, b, y in fbs]
    for q, (im, a, b, y) in enumerate(pops):
        im.save(f"{T}p{q}.png"); d = b - a; fo = min(.2, d / 3); j = inp("-loop", "1", "-framerate", str(FPS), "-t", f"{d:.3f}", "-i", f"{T}p{q}.png")
        fc.append(f"[{j}:v]format=rgba,fade=t=in:d=0.25:alpha=1,fade=t=out:st={d-fo:.3f}:d={fo:.3f}:alpha=1,setpts=PTS+{a:.3f}/TB[o{q}]")
        fc.append(f"[{prev}][o{q}]overlay=x={(W-im.width)//2}:y='{y}+24*max(0\\,1-(t-{a:.3f})/0.25)':eof_action=pass:enable='between(t,{a:.3f},{b:.3f})'[v{q}]"); prev = f"v{q}"
    fc.append(f"[{prev}]format=yuv420p[vout]"); open(T + "fc.txt", "w").write(";\n".join(fc))
    rate = int(27e6 * 8 / total / 1000 - 160); name = f"Rak_Bertingkat_{'V'+n[1] if n[0]=='v' else 'Gabung'+n[-1]}.mp4"
    args += ["-filter_complex_threads", str(th), "-filter_complex_script", T + "fc.txt", "-map", "[vout]", "-t", f"{total:.3f}", "-c:v", "libx264", "-threads", str(th), "-preset", "medium", "-crf", "21",
             "-maxrate", f"{rate}k", "-bufsize", f"{rate}k", "-r", str(FPS), "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", O + n + "_video.mp4"]
    subprocess.run(args, check=True); mux(n, name); print(name, "%.2f" % total, "ding", [round(a, 2) for _, a, _, _ in fbs], flush=True)
if __name__ == "__main__": render(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 4)
