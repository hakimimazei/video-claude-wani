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
SEG=[(62.00,63.85),   # hook: "sangat-sangat ringan"
     (67.60,68.60),   # lambung 1
     (69.25,70.00),   # lambung 2
     (70.55,71.20),   # lambung 3
     (71.95,72.85),   # "ringan je"
     (8.20,13.65),    # intro take 2: hello ... Malish Clean Pro
     (15.40,20.62),   # 4 in 1, basuh, sterilised, kering, storage, jom kita tengok
     (23.10,24.20),   # bukak kotak: angkat flap
     (27.60,28.30),   # nampak dalam kotak
     (42.20,43.00),   # buang plastik
     (47.60,49.20),   # "Tadam!"
     (54.30,55.50),   # angkat keluar
     (87.60,92.12),   # display, rapid
     (93.00,98.20),   # mode, normal mode, steam, drying, storage, on-off
     (106.35,109.05), # nampak kecil tapi banyak ruang
     (133.30,136.55), # cleaning tablet 60 pieces
     (139.10,143.15), # water tank 2.5 liter
     (156.30,164.00)] # stay tuned ... berapa lama basuh, sterilize & keringkan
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
def addl(img,y,a,b=None,x=50): P.append((img,y,T(a),segend(a) if b is None else T(b),x))
add(title("Sangat-sangat ringan!",74,"🪶"),580,62.05,71.95)
add(title("Ringan je!",80,"🪶"),580,71.98)
add(title("Malish Clean Pro",80),300,11.40,13.65)
addl(title("4 in 1",84),390,15.48)
Y=[520,612,704,796]
addl(pill("Basuh","✅"),Y[0],16.26,x=60)
addl(pill("Sterilised","✅"),Y[1],16.82,x=60)
addl(pill("Kering","✅"),Y[2],17.50,x=60)
addl(pill("Storage","✅"),Y[3],18.02,x=60)
add(pill("Rapid mode","⚡"),330,91.38,95.40)
add(pill("Normal mode","✅"),422,94.22,95.40)
Y=[300,388,476,564]
add(pill("Steam","✅"),Y[0],96.08)
add(pill("Drying","✅"),Y[1],96.54)
add(pill("Storage","✅"),Y[2],97.12)
add(pill("On-off","✅"),Y[3],97.54)
add(pill("Nampak kecil","🤏"),330,106.40)
add(pill("Tapi banyak ruang","✅"),422,107.34)
add(pill("Cleaning tablet 60 pcs","🧼"),380,133.94)
add(pill("Water tank 2.5 liter","💧"),380,141.62)
add(title("Stay tuned!",80,"👀"),290,156.33)
add(pill("Berapa botol boleh muat?","🍼",44),420,158.06)
add(pill("Berapa lama basuh, sterilise & keringkan?","⏱️",40),505,160.04)
items=[]
for k,p in enumerate(P):
    im,y,a,b=p[:4]; x=p[4]-10 if len(p)>4 else (1080-im.width)//2
    n=f"p{k}"; im.save(O+n+".png"); items.append((n,x,y-10,a,b))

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
        subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{a:.3f}","-i",S+"raw/raw.mov","-t",f"{b-a:.3f}","-vf","fps=30","-c:v","libx264","-preset","fast","-crf","14","-pix_fmt","yuv420p","-threads","2","-af",f"afade=t=in:d=0.02,afade=t=out:st={b-a-0.03:.3f}:d=0.03","-c:a","pcm_s16le","-ar","48000",p],check=True)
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
