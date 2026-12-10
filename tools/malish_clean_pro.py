# Malish Clean Pro unboxing — pop-up sahaja (tiada subtitle bawah), tiada zoom/transisi.
# Guna: WORK=<folder> python3 malish.py mock|render
import os,sys,subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S=os.environ.get("WORK","./work/"); O=S+"ov/"; os.makedirs(O,exist_ok=True)
EMO=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",109)
def font(sz,w=700):
    f=ImageFont.truetype(S+"fonts/Baloo2.ttf",sz)
    f.set_variation_by_axes([max(a['minimum'],min(a['maximum'],w)) for a in f.get_variation_axes()]); return f
def emoji(ch,size):
    im=Image.new("RGBA",(140,140),(0,0,0,0)); ImageDraw.Draw(im).text((0,0),ch,font=EMO,embedded_color=True)
    im=im.crop(im.getbbox()); return im.resize((size,int(size*im.height/im.width)),Image.LANCZOS)
D=ImageDraw.Draw(Image.new("RGBA",(1,1)))
def pill(txt,em=None,sz=48):
    f=font(sz); bb=D.textbbox((0,0),txt,font=f); tw=bb[2]-bb[0]; es=int(sz*0.95)
    h=int(sz*1.6); w=tw+(es+16 if em else 0)+64
    im=Image.new("RGBA",(w+20,h+20),(0,0,0,0)); sh=Image.new("RGBA",im.size,(0,0,0,0))
    ImageDraw.Draw(sh).rounded_rectangle((10,14,10+w,14+h),radius=h//2,fill=(0,0,0,60)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    d=ImageDraw.Draw(im); d.rounded_rectangle((10,10,10+w,10+h),radius=h//2,fill=(255,255,255,248))
    d.text((42,10+h/2+2),txt,font=f,fill=(35,30,30),anchor="lm")
    if em: e=emoji(em,es); im.alpha_composite(e,(42+tw+16,10+(h-e.height)//2))
    return im
def title(txt,sz=76,em=None):
    f=font(sz,800); bb=D.textbbox((0,0),txt,font=f); tw=bb[2]-bb[0]; es=int(sz*0.9)
    w=tw+60+(es+14 if em else 0); h=int(sz*1.7)
    im=Image.new("RGBA",(w,h),(0,0,0,0)); sh=Image.new("RGBA",(w,h),(0,0,0,0))
    ImageDraw.Draw(sh).text((30+3,h/2+5),txt,font=f,fill=(0,0,0,170),anchor="lm"); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    ImageDraw.Draw(im).text((30,h/2),txt,font=f,fill="white",anchor="lm")
    if em: e=emoji(em,es); im.alpha_composite(e,(30+tw+14,(h-e.height)//2))
    return im

# ---------- potongan (masa raw) ----------
SEG=[(61.80,73.55),   # hook: lambung washer + "sangat-sangat ringan ... ringan je"
     (8.20,20.62),    # intro take 2: Malish Clean Pro, 4 in 1, basuh, sterilised, kering, storage
     (87.60,98.20),   # display: rapid / normal mode, steam, drying, storage on-off
     (106.35,110.95), # nampak kecil tapi banyak ruang
     (133.30,136.55), # cleaning tablet 60 pieces
     (137.95,143.15), # water tank 2.5 liter
     (166.25,167.90)] # stay tuned
OFF=[];acc=0
for a,b in SEG: OFF.append(acc); acc+=b-a
DUR=acc
def T(raw):  # masa raw -> masa output
    for (a,b),o in zip(SEG,OFF):
        if a-0.01<=raw<=b+0.01: return o+raw-a
    raise ValueError(raw)
def segend(raw):
    for (a,b),o in zip(SEG,OFF):
        if a-0.01<=raw<=b+0.01: return o+b-a

# ---------- pop-ups (masa raw ikut word timestamps) ----------
P=[]
def add(img,y,a,b=None): P.append((img,y,T(a),segend(a) if b is None else T(b)))
add(title("Sangat-sangat ringan!",74,"🪶"),170,61.96,71.95)
add(title("Ringan je!",80,"🪶"),170,71.98)
add(title("Malish Clean Pro",80),150,11.40,15.40)
add(title("4 in 1",84),150,15.48)
Y=[275,370,465,560]
add(pill("Basuh","✅"),Y[0],16.26)
add(pill("Sterilised","✅"),Y[1],16.82)
add(pill("Kering","✅"),Y[2],17.50)
add(pill("Storage","✅"),Y[3],18.02)
add(pill("Rapid mode","⚡"),200,91.38,95.40)
add(pill("Normal mode","✅"),295,94.22,95.40)
add(pill("Steam","✅"),200,96.08)
add(pill("Drying","✅"),295,96.54)
add(pill("Storage on-off","✅"),390,97.12)
add(pill("Nampak kecil","🤏"),200,106.40)
add(pill("Tapi banyak ruang","✅"),295,107.34)
add(pill("Cleaning tablet 60 pcs","🧼"),200,133.94)
add(pill("Water tank 2.5 liter","💧"),200,141.62)
add(title("Stay tuned!",80,"👀"),170,166.30)

items=[]
for k,(im,y,a,b) in enumerate(P):
    n=f"p{k}"; im.save(O+n+".png"); items.append((n,(1080-im.width)//2,y-10,a,b))

mode=sys.argv[1] if len(sys.argv)>1 else "mock"
print(f"durasi {DUR:.2f}s")
for n,x,y,a,b in items: print(f"{a:6.2f}-{b:6.2f} {n}")
if mode=="mock":
    # still: setiap pop-up selepas ia muncul penuh (0.4s selepas masuk), semua pop-up aktif dilukis penuh
    shots=sorted(set(round(min(b-0.05,a+0.4),2) for n,x,y,a,b in items))
    for t in shots:
        for (sa,sb),o in zip(SEG,OFF):
            if o<=t<o+sb-sa: raw=sa+t-o
        fr=S+"fr.png"; subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{raw:.3f}","-i",S+"raw/raw.mov","-frames:v","1",fr],check=True)
        im=Image.open(fr).convert("RGBA")
        for n,x,y,a,b in items:
            if a<=t<b: im.alpha_composite(Image.open(O+n+".png"),(x,y))
        im.convert("RGB").save(S+f"mock/m_{t:05.2f}.jpg",quality=88)
else:
    parts=[]
    for i,(a,b) in enumerate(SEG):
        p=S+f"seg{i}.mkv"; parts.append(p)
        subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{a:.3f}","-i",S+"raw/raw.mov","-t",f"{b-a:.3f}","-vf","fps=30","-c:v","libx264","-preset","fast","-crf","14","-pix_fmt","yuv420p","-threads","2","-c:a","pcm_s16le","-ar","48000",p],check=True)
    open(S+"cat.txt","w").write("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",S+"cat.txt","-c","copy",S+"base.mkv"],check=True)
    args=["ffmpeg","-hide_banner","-loglevel","error","-y","-i",S+"base.mkv"]; fc=[]; prev="0:v"
    for i,(n,x,y,a,b) in enumerate(items,1):
        d=b-a; fo=min(0.2,d/3)
        args+=["-loop","1","-framerate","30","-t",f"{d:.2f}","-i",O+n+".png"]
        fc.append(f"[{i}:v]format=rgba,fade=t=in:st=0:d=0.25:alpha=1,fade=t=out:st={d-fo:.2f}:d={fo}:alpha=1,setpts=PTS+{a:.3f}/TB[o{i}]")
        fc.append(f"[{prev}][o{i}]overlay=x={x}:y='{y}+28*max(0\\,1-(t-{a:.3f})/0.25)':eof_action=pass:enable='between(t,{a:.3f},{b:.3f})'[x{i}]"); prev=f"x{i}"
    open(S+"fc.txt","w").write(";".join(fc))
    args+=["-filter_complex_script",S+"fc.txt","-map",f"[{prev}]","-map","0:a","-c:v","libx264","-preset","medium","-crf","22","-pix_fmt","yuv420p","-r","30","-threads","2","-c:a","aac","-b:a","160k","-movflags","+faststart",S+"Malish_Clean_Pro_unboxing.mp4"]
    subprocess.run(args,check=True)
