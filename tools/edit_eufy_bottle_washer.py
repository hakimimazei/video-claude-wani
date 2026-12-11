import sys,subprocess,os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S=sys.argv[1]; MODE=sys.argv[2] if len(sys.argv)>2 else "mockup"
O=S+"ov/"; os.makedirs(O,exist_ok=True)
EMO=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",109)
IF="/usr/share/fonts/opentype/inter/"
FW={500:"Inter-Medium",600:"Inter-SemiBold",700:"Inter-Bold",800:"InterDisplay-ExtraBold",900:"InterDisplay-Black"}
def font(sz,w=700): return ImageFont.truetype(IF+FW[w]+".otf",sz)
def emoji(ch,size):
    im=Image.new("RGBA",(140,140),(0,0,0,0)); ImageDraw.Draw(im).text((0,0),ch,font=EMO,embedded_color=True)
    im=im.crop(im.getbbox()); return im.resize((size,int(size*im.height/im.width)),Image.LANCZOS)
D=ImageDraw.Draw(Image.new("RGBA",(1,1)))
import re as _re
INK=(17,17,17)
BADGE={"✅":(214,245,222),"❌":(255,222,222),"🛒":(255,236,200),"🤔":(255,240,190),"👇":(255,236,200),"💧":(215,235,255)}
def runs(txt): return [(t,i%2==1) for i,t in enumerate(_re.split(r"\*",txt)) if t]
def rich(d,x,y,txt,f,c,**kw):   # f=(biasa,kata kunci): hitam putih, beza ikut ketebalan
    for t,hi in runs(txt):
        ff=f[1] if hi else f[0]; d.text((x,y),t,font=ff,fill=c,anchor="lm",**kw); x+=d.textlength(t,font=ff)
def rwidth(txt,f): return sum(D.textlength(t,font=f[1] if hi else f[0]) for t,hi in runs(txt))
def pill(txt,em,sz=48):
    f=(font(sz,500),font(sz,800)); tw=int(rwidth(txt,f)); h=int(sz*1.75); bd=h-14
    w=tw+(bd+22 if em else 0)+(14 if em else 46)+44
    pad=24; im=Image.new("RGBA",(w+2*pad,h+2*pad),(0,0,0,0))
    sh=Image.new("RGBA",im.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((pad,pad+8,pad+w,pad+8+h),radius=h//2,fill=(0,0,0,95))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d=ImageDraw.Draw(im); d.rounded_rectangle((pad,pad,pad+w,pad+h),radius=h//2,fill=(255,255,255,252))
    x=pad+(14 if em else 46)
    if em:
        d.ellipse((pad+7,pad+7,pad+7+bd,pad+7+bd),fill=(236,236,236))
        e=emoji(em,int(bd*0.62)); im.alpha_composite(e,(pad+7+(bd-e.width)//2,pad+7+(bd-e.height)//2)); x=pad+7+bd+20
    rich(d,x,pad+h/2+1,txt,f,INK)
    return im
def title(txt,sz=96,em=None):
    sz=int(sz*0.9); f=(font(sz,600),font(sz,900)); tw=int(rwidth(txt,f)); es=int(sz*0.85)
    w=tw+80+(es+16 if em else 0); h=int(sz*1.8)
    im=Image.new("RGBA",(w,h),(0,0,0,0))
    for blur,alpha,dy in ((14,150,0),(4,190,5)):
        sh=Image.new("RGBA",(w,h),(0,0,0,0)); rich(ImageDraw.Draw(sh),40,h/2+dy,txt,f,(0,0,0,alpha))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    rich(ImageDraw.Draw(im),40,h/2,txt,f,(255,255,255))
    if em: e=emoji(em,es); im.alpha_composite(e,(40+tw+16,(h-e.height)//2))
    return im
# ---------- potongan (masa sumber) ----------
SEGS=[(1.15,7.58),(7.90,8.92),(11.05,13.95),(14.25,16.60),(17.02,20.42),(21.18,27.80),
      (29.70,33.20),(43.40,44.72),(45.68,51.98),(52.12,58.72),(59.62,62.95),(71.80,73.45),(74.25,76.42)]
def o(t):  # masa sumber -> masa output
    acc=0
    for a,b in SEGS:
        if a<=t<=b: return acc+t-a
        acc+=b-a
    raise ValueError(t)
def src(t):
    acc=0
    for a,b in SEGS:
        if t<=acc+(b-a): return a+t-acc
        acc+=b-a
    return SEGS[-1][1]
DUR=sum(b-a for a,b in SEGS)
# ---------- pop-ups (masa sumber ikut word timestamps) ----------
P=[]
def add(img,y,a,b,label): P.append((img,y,o(a),o(b),label))
add(title("eufy *Bottle Washer*",92),290,2.58,4.30,"eufy (Yuffie)")
add(pill("Dapat *harga murah*? Beli terus!","🛒"),330,6.72,8.92,"harga murah, belilah terus")
add(pill("Kenapa *patut beli*?",None),330,11.24,13.95,"kenapa korang patut beli")
add(title("Kapasiti *BESAR*",104),290,15.20,20.42,"kapasiti ni besar")
add(pill("Muat *13-14 botol* sekaligus","✅"),300,21.18,27.80,"13-14 botol sekaligus")
add(pill("*8 botol* + sepasang pump","✅"),400,26.16,27.80,"8 botol sepasang pump")
add(title("Water Tank *BESAR*",84,"💧"),290,31.96,33.20,"water tank pun besar")
add(title("*Water Softener*",96),270,47.30,51.98,"water softener")
add(pill("*Tiada* kesan watermark","✅"),425,50.90,51.98,"tak ada kesan watermark")
add(pill("Washer biasa: *ada watermark*","❌"),300,54.40,58.72,"biasanya akan ada watermark")
add(pill("eufy: *tiada watermark*","✅"),400,56.44,58.72,"tak akan ada watermark")
add(pill("Nampak *harga murah*? Beli terus!","🛒",48),330,60.96,62.95,"harga murah tu belilah terus")
add(pill("Tekan *beg kuning*","👇"),330,75.38,76.42,"tekan beg kuning")
for k,(im,y,a,b,l) in enumerate(P): im.save(O+f"p{k}.png")
with open(S+"edit_list.txt","w") as f:
    f.write(f"Durasi output: {DUR:.2f}s\n\nPotongan (sumber):\n")
    for a,b in SEGS: f.write(f"  {a:6.2f}-{b:6.2f}  ->  {o(a):5.2f}-{o(a)+b-a:5.2f}\n")
    f.write("\nPop-up (masa output):\n")
    for im,y,a,b,l in P: f.write(f"  {a:5.2f}-{b:5.2f}  y={y}  ({l})\n")
if MODE=="mockup":
    shots=[]
    for k,(im,y,a,b,l) in enumerate(P):
        if k+1<len(P) and P[k+1][2]<b-0.01 and P[k+1][2]>a: continue   # tunjuk keadaan bertingkat sahaja
        shots.append(min(b-0.05,a+0.6) if k==0 or P[k-1][3]<=a else b-0.1)
    for i,t in enumerate(shots):
        fr=S+f"m_{i}.png"
        subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-ss",f"{src(t):.3f}","-i",S+"raw/raw.mov","-frames:v","1","-vf","scale=1080:1920",fr],check=True)
        base=Image.open(fr).convert("RGBA")
        for im,y,a,b,l in P:
            if a<=t<b: base.alpha_composite(im,((1080-im.width)//2,y-10-(24 if im.height<=140 else 0)))
        ImageDraw.Draw(base).text((20,1860),f"{t:.1f}s",font=font(40),fill="white",stroke_width=3,stroke_fill="black")
        base.convert("RGB").save(fr)
    ims=[Image.open(S+f"m_{i}.png").resize((360,640)) for i in range(len(shots))]
    cols=5; rows=(len(ims)+cols-1)//cols; G=Image.new("RGB",(cols*360,rows*640),"black")
    for i,im in enumerate(ims): G.paste(im,((i%cols)*360,(i//cols)*640))
    G.save(S+"mockup_grid.jpg",quality=88)
    print(len(shots),"shots")
if MODE=="render":
    # 1) potong satu-satu segmen (jimat RAM), kemudian cantum
    lst=open(S+"segs.txt","w")
    for i,(a,b) in enumerate(SEGS):
        d=b-a; fn=f"seg{i:02d}.mov"
        subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-threads","4","-ss",f"{a:.3f}","-i",S+"raw/raw.mov","-t",f"{d:.3f}",
            "-vf","scale=1080:1920,fps=30","-af",f"afade=t=in:d=0.02,afade=t=out:st={d-0.03:.3f}:d=0.03","-ar","48000","-ac","2",
            "-c:v","libx264","-preset","fast","-crf","14","-pix_fmt","yuv420p","-c:a","pcm_s16le",S+fn],check=True)
        lst.write(f"file '{fn}'\n")
    lst.close()
    subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",S+"segs.txt","-c","copy",S+"cut.mov"],check=True)
    # 2) pop-up
    args=["ffmpeg","-hide_banner","-loglevel","error","-y","-i",S+"cut.mov"]; fc=[]; prev="0:v"
    for i,(im,y,a,b,l) in enumerate(P,1):
        d=b-a; fo=min(0.2,d/3); yy=y-10-(24 if im.height<=140 else 0); x=(1080-im.width)//2
        args+=["-loop","1","-framerate","30","-t",f"{d:.2f}","-i",O+f"p{i-1}.png"]
        fc.append(f"[{i}:v]format=rgba,fade=t=in:st=0:d=0.25:alpha=1,fade=t=out:st={d-fo:.2f}:d={fo}:alpha=1,setpts=PTS+{a:.3f}/TB[o{i}]")
        fc.append(f"[{prev}][o{i}]overlay=x={x}:y='{yy}+28*max(0\\,1-(t-{a:.3f})/0.25)':eof_action=pass:enable='between(t,{a:.3f},{b:.3f})'[w{i}]"); prev=f"w{i}"
    open(S+"fc.txt","w").write(";".join(fc))
    args+=["-filter_complex_script",S+"fc.txt","-map",f"[{prev}]","-map","0:a","-c:v","libx264","-preset","medium","-crf","22","-pix_fmt","yuv420p","-r","30",
           "-c:a","aac","-b:a","160k","-movflags","+faststart",S+"eufy_Bottle_Washer.mp4"]
    subprocess.run(args,check=True)
