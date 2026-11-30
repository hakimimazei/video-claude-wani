# Mockup frames for Eufy combo live storyboard (videocarawani style)
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SK = '/home/user/video-claude-wani/.claude/skills/videocarawani/scripts'
sys.path.insert(0, SK); import grade
src = open(f'{SK}/mock.py').read(); exec(src[:src.index('def L(n)')].replace('D=sys.argv[1]', ''))
D = sys.argv[1]; OW, OH = 1080, 1920; W4, H4 = 2160, 3840
GP = grade.FINAL
HY = 330
PINK = (230, 90, 140); RED = (235, 60, 80)

def crop(img4, cx, cy, w):
    h = w * 16 / 9; x0 = min(max(cx - w / 2, 0), W4 - w); y0 = min(max(cy - h / 2, 0), H4 - h)
    M = np.float32([[OW / w, 0, -x0 * OW / w], [0, OH / h, -y0 * OH / h]])
    return cv2.warpAffine(img4, M, (OW, OH), flags=cv2.INTER_AREA if w > OW * 1.2 else cv2.INTER_LINEAR)
def zoom(img4, ax, ay, z):
    w = W4 / z; return crop(img4, ax * (1 - 1 / z) + w / 2, ay * (1 - 1 / z) + w * 8 / 9, w)
def G(t, fr):
    g, _ = grade.process(fr, GP); return Image.fromarray(cv2.cvtColor(g, cv2.COLOR_BGR2RGB)).convert('RGBA')
def raw(t): return cv2.imread(f'{D}/raw_{t}.png')

# ---- new graphics
def hook(img):
    shadow_text(img, (540, HY), '2 barang Eufy', F(84))
    f = F(58); txt = 'yang tak menyesal beli'
    shadow_text(img, (520, HY + 104), txt, f)
    w = ImageDraw.Draw(img).textlength(txt, font=f); img.alpha_composite(emoji('🤍', 62), (int(520 + w / 2 + 10), HY + 102))
def label(img, txt, em, y):
    f = F(52); d = ImageDraw.Draw(img); w = d.textlength(txt, font=f) + 70 + 70; x = int(540 - w / 2)
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x + 3, y + 8, x + w + 3, y + 96), 46, fill=(0, 0, 0, 80))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d.rounded_rectangle((x, y, x + w, y + 90), 45, fill=(255, 255, 255, 250))
    img.alpha_composite(emoji(em, 52), (x + 30, y + 19)); d.text((x + 98, y + 16), txt, font=f, fill=(35, 35, 35))
def live_badge(img, y=HY - 10):
    d = ImageDraw.Draw(img); x0, w, h = 110, 860, 190
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0 + 4, y + 10, x0 + w + 4, y + h + 10), 34, fill=(0, 0, 0, 80))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d.rounded_rectangle((x0, y, x0 + w, y + h), 34, fill=(255, 255, 255, 250))
    # red LIVE tag
    d.rounded_rectangle((x0 + 28, y + 50, x0 + 228, y + 140), 22, fill=RED)
    d.ellipse((x0 + 50, y + 82, x0 + 76, y + 108), fill='white')
    d.text((x0 + 88, y + 95), 'LIVE', font=F(52), fill='white', anchor='lm')
    tx = x0 + 256
    d.text((tx, y + 30), '@tnnursyazwani', font=F(54), fill=(25, 25, 25))
    d.text((tx, y + 104), 'Selasa, 1 Dis · 8 malam', font=F(40, 'SemiBold'), fill=PINK)
    img.alpha_composite(emoji('🌸', 62), (x0 + w - 46, y - 24))
def pills(img, words, rows):
    # rows: list of lists of indexes; words appear one-by-one (all shown in mockup)
    f = F(50); d = ImageDraw.Draw(img)
    for r, idxs in enumerate(rows):
        E = {i: emoji(words[i][1], 48) for i in idxs}
        ws = [d.textlength(words[i][0], font=f) + E[i].width + 28 + 16 + 34 for i in idxs]; tot = sum(ws) + 24 * (len(ws) - 1); x = 540 - tot / 2; y = HY + r * 112
        for i, w in zip(idxs, ws):
            txt, em = words[i]
            sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x + 3, y + 8, x + w + 3, y + 94), 44, fill=(0, 0, 0, 80))
            img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
            d.rounded_rectangle((x, y, x + w, y + 88), 44, fill=PINK + (255,))
            img.alpha_composite(E[i], (int(x + 28), y + 20)); d.text((x + 28 + E[i].width + 16, y + 15), txt, font=f, fill='white')
            x += w + 24
def cal2(img, y):
    d = ImageDraw.Draw(img); x0, w, h = 130, 820, 260
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0 + 4, y + 10, x0 + w + 4, y + h + 10), 34, fill=(0, 0, 0, 80))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d.rounded_rectangle((x0, y, x0 + w, y + h), 34, fill=(255, 255, 255, 250))
    cx, cw = x0 + 26, 200
    d.rounded_rectangle((cx, y + 26, cx + cw, y + h - 26), 22, fill=(255, 255, 255), outline=(225, 225, 225), width=3)
    d.rounded_rectangle((cx, y + 26, cx + cw, y + 86), 22, fill=RED); d.rectangle((cx, y + 62, cx + cw, y + 86), fill=RED)
    d.text((cx + cw // 2, y + 56), 'DEC', font=F(38), fill='white', anchor='mm')
    d.text((cx + cw // 2, y + 150), '1', font=F(100), fill=(30, 30, 30), anchor='mm')
    d.text((cx + cw // 2, y + 212), 'SELASA', font=F(26, 'SemiBold'), fill=(120, 120, 120), anchor='mm')
    tx = cx + cw + 30
    d.text((tx, y + 34), 'LIVE', font=F(42), fill=RED); img.alpha_composite(emoji('🔔', 44), (tx + 112, y + 34))
    d.text((tx, y + 92), '@tnnursyazwani', font=F(50), fill=(25, 25, 25))
    d.text((tx, y + 164), 'Selasa, 1 Dec · 8:00 PM', font=F(38, 'SemiBold'), fill=(90, 90, 90))
    img.alpha_composite(emoji('🌸', 62), (x0 + w - 46, y - 24))
DISC = '*Harga & promo ikut live, tertakluk stok'
def save(img, n): img.convert('RGB').resize((432, 768), Image.LANCZOS).save(f'{D}/m_{n}.jpg', quality=88)

FACE = (1080, 1500)   # zoom anchor around face
BW = (1400, 2900, 1400)  # bottle washer crop cx,cy,w
S1 = (720, 2400, 1100)   # S1 Pro case crop
i = G(0, zoom(raw('14.2'), *FACE, 1.0)); hook(i); save(i, 'hook')
i = G(0, crop(raw('18.0'), *BW)); label(i, 'Bottle Washer', '🍼', 1430); save(i, 'bw')
i = G(0, crop(raw('19.6'), *S1)); label(i, 'Eufy S1 Pro', '🤍', 1430); save(i, 's1')
i = G(0, zoom(raw('22.0'), *FACE, 1.05)); live_badge(i); save(i, 'live')
W1 = [('FREE GIFT', '🎁'), ('VOUCHER', '🎫'), ('FLASH SALE', '⚡')]
i = G(0, zoom(raw('29.5'), *FACE, 1.08)); pills(i, W1, [[0, 1], [2]]); disc(i, DISC); save(i, 'promo1')
i = G(0, zoom(raw('32.0'), *FACE, 1.06)); headline(i, 'Flash sale 15 minit je', HY, '⏰', 60); disc(i, DISC); save(i, 'flash')
W2 = [('HARGA MURAH', '💸'), ('FREE GIFT', '🎁'), ('GIVEAWAY', '🎉')]
i = G(0, zoom(raw('36.5'), *FACE, 1.08)); pills(i, W2, [[0], [1, 2]]); disc(i, DISC); save(i, 'promo2')
i = G(0, zoom(raw('40.0'), *FACE, 1.04)); headline(i, 'Dah lama survey?', HY, '👀', 64); save(i, 'survey')
i = G(0, crop(raw('42.0'), *BW)); label(i, 'Bottle Washer', '🍼', 1430); save(i, 'bw2')
i = G(0, crop(raw('43.0'), *S1)); label(i, 'Eufy S1 Pro', '🤍', 1430); save(i, 's12')
i = G(0, zoom(raw('46.5'), *FACE, 1.04)); cal2(i, 300); save(i, 'cta')
i = G(0, zoom(raw('50.0'), *FACE, 1.07)); cal2(i, 300); save(i, 'end')
print('ok')
