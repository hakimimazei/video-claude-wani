import sys, subprocess
mode = sys.argv[1]; args = sys.argv[2:]
sys.argv = ['x', 'none']
_src = open('render.py').read().split("if __name__")[0]
_src = _src.replace("lifted = res * np.array([1.04, 1.025, 1.03], np.float32) + 4", "lifted = res")
exec(_src)
from scipy.interpolate import PchipInterpolator as P
_i = np.arange(256)
LL = np.clip(P([0, 65, 208, 250, 255], [0, 59, 186, 249, 255])(_i), 0, 255)
AG = np.interp(_i, [0, 65, 208, 255], [0.78, 0.78, 1.10, 1.0])
BS = np.interp(_i, [0, 65, 208, 250, 255], [-17, -17, -5, -1, -1])
SRC2 = D + '/in2/src.mp4'

x = np.arange(256) / 255.0
b2 = x + 0.045 * (1 - x) ** 3            # lift shadows a bit
b2 = b2 + 0.025 * np.sin(np.pi * b2) * (b2 - 0.5)
LUT2 = [np.clip((b2 * g + l) * 255, 0, 255).astype(np.uint8) for g, l in ((1.0, 0.004), (0.992, 0.0), (1.004, 0.006))]
SAT2 = np.clip(np.arange(256) * 1.06, 0, 255).astype(np.uint8)

trk = {'c': (520, 790)}
def landmarks2(u8):
    for (cx, cy) in [trk['c'], (540, 780), (540, 600), (540, 950), (380, 780), (700, 780)]:
        S = 720
        x0 = int(clamp(cx - S // 2, 0, OW - S)); y0 = int(clamp(cy - S // 2, 0, OH - S))
        res = LMK.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(u8[y0:y0 + S, x0:x0 + S])))
        if res.face_landmarks:
            p = np.array([[l.x * S + x0, l.y * S + y0] for l in res.face_landmarks[0]], np.float32)
            _ema['raw'] = p.copy()
            if _ema['p'] is not None and np.abs(p - _ema['p']).mean() < 25: p = 0.45 * p + 0.55 * _ema['p']
            _ema['p'] = p; trk['c'] = tuple(p[FACE_OVAL].mean(0).astype(int)); return p
    _ema['p'] = None; return None
landmarks = landmarks2   # beauty() uses this name

def process2(fr):
    lab = cv2.cvtColor(fr, cv2.COLOR_RGB2LAB).astype(np.float32)
    L = lab[..., 0].astype(np.uint8)
    lab[..., 1] = 128 + (lab[..., 1] - 128) * AG[L]
    lab[..., 2] = lab[..., 2] + BS[L]
    lab[..., 0] = LL[L]
    out = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB).astype(np.float32)
    out += 0.20 * (out - cv2.GaussianBlur(out, (0, 0), 1.2))
    np.clip(out, 0, 255, out)
    beauty(out, 0)
    return np.clip(out, 0, 255).astype(np.uint8)

def read2(t):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', SRC2, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
    return np.frombuffer(p.stdout, np.uint8).reshape(OH, OW, 3)

if mode == 'test':
    rows = []
    for t in map(float, args):
        a = read2(t); _ema['p'] = None; b = process2(a)
        rows.append(np.concatenate([cv2.resize(a, (360, 640), interpolation=cv2.INTER_AREA), cv2.resize(b, (360, 640), interpolation=cv2.INTER_AREA)], 1))
    Image.fromarray(np.concatenate([np.concatenate(rows[i:i+2], 1) for i in range(0, len(rows), 2)], 0)).save(D + '/in2/test.jpg', quality=88)
    Image.fromarray(np.concatenate([a[600:1000, 340:740], b[600:1000, 340:740]], 1)).save(D + '/in2/face.jpg', quality=92)
else:
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', SRC2, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH}', '-r', '30', '-i', '-',
                            '-i', SRC2, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '22', '-pix_fmt', 'yuv420p',
                            '-c:a', 'copy', '-shortest', '-movflags', '+faststart', args[0]], stdin=subprocess.PIPE)
    n = 0; fsz = OW * OH * 3
    while True:
        buf = dec.stdout.read(fsz)
        if len(buf) < fsz: break
        enc.stdin.write(process2(np.frombuffer(buf, np.uint8).reshape(OH, OW, 3)).tobytes()); n += 1
    enc.stdin.close(); enc.wait(); print('frames', n)
