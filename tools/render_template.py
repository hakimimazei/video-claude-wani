import json,re,subprocess,os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
S=os.environ.get("WORK","./work/")  # folder kerja: raw/raw.mov, fonts/Baloo2.ttf, audio.wav, transcript.json; O=S+"ov2/"; os.makedirs(O,exist_ok=True)
EMO=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",109)
def font(sz,w=700):
    f=ImageFont.truetype(S+"fonts/Baloo2.ttf",sz)
    f.set_variation_by_axes([max(a['minimum'],min(a['maximum'],w)) for a in f.get_variation_axes()]); return f
def emoji(ch,size):
    im=Image.new("RGBA",(140,140),(0,0,0,0)); ImageDraw.Draw(im).text((0,0),ch,font=EMO,embedded_color=True)
    im=im.crop(im.getbbox()); return im.resize((size,int(size*im.height/im.width)),Image.LANCZOS)
D=ImageDraw.Draw(Image.new("RGBA",(1,1)))
def pill(txt,em,sz=48):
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
# ---------- pop-ups (masa ikut percakapan) ----------
P=[]  # (img, y, start, end)
def add(img,y,a,b): P.append((img,y,a,b))
Y=[150,240,330,420]
add(pill("Bukan RM1000","❌",46),Y[0],0.05,5.3)
add(pill("Bukan RM800","❌",46),Y[1],1.6,5.3)
add(pill("Bukan RM700","❌",46),Y[2],2.8,5.3)
add(pill("Bukan RM500","❌",46),Y[3],4.1,5.3)
add(pill("Sepasang + pouch bag","👜"),330,7.2,10.0)
add(title("Tak sampai RM300!",72),300,9.4,11.8)
add(pill("First time mom","✅"),300,13.3,16.5)
add(pill("Harga mesra poket","💸"),392,15.1,16.5)
add(title("Hospital Grade Suction",68),300,19.0,20.8)
add(title("Silent",80,"🤫"),300,22.4,24.0)
add(pill("Pump terbaru","✨"),330,24.0,26.6)
add(title("Paruu P16 Pro",80),300,26.8,29.2)
add(title("Silent",80,"🤫"),300,30.4,31.25)
add(pill("Working mom","✅"),300,31.3,34.0)
add(pill("First time mom","✅"),392,33.2,34.0)
add(pill("Suction gentle","🤍"),330,34.1,35.5)
add(title("Hospital Grade Suction",68),300,35.6,37.4)
add(pill("Insert 19mm","✅"),300,39.1,40.8)
add(pill("Insert 21mm","✅"),392,40.0,40.8)
add(pill("Dust cover","✅"),300,41.2,43.8)
add(pill("Boleh stand cup","👌"),392,42.0,43.8)
add(pill("Bateri tahan lama","🔋"),330,44.6,46.9)
add(pill("Dapat pouch bag","👜"),330,47.0,48.6)
add(title("Paruu P16 Pro",80),300,48.8,50.4)
add(pill("Tengok beg kuning","👇"),330,50.5,53.33)
# ---------- subtitle ----------
FIX={"posh":"pouch","paru":"Paruu","Paru":"Paruu","bag":"beg"}
KEY=re.compile(r"RM\d+|silent|hospital|grade|suction|first|time|mom|19mm|21mm|dust|cover|P16|Pro|Paruu|gentle|bateri|tahan|lama|kerja|pouch|murah|terbaru|insert",re.I)
words=[]
for s in json.load(open(S+"transcript.json")):
    for w in s["words"]:
        t=w["w"].strip(); core=t.rstrip(".,"); punct=t[len(core):]
        core=FIX.get(core,core)
        if core=="beg" and words and words[-1]["t"]=="pouch": core="bag"
        words.append(dict(t=core,p=punct,s=w["s"],e=w["e"]))
chunks=[];cur=[]
GLUE={"Pro","P16","mom","time","bag","tu","grade","suction","21mm","juga","Paruu"}
for i,w in enumerate(words):
    cur.append(w); nxt=words[i+1]["t"] if i+1<len(words) else ""
    if w["p"] or ((len(cur)>=4 or sum(len(x["t"]) for x in cur)>=18) and nxt not in GLUE and len(cur)<6): chunks.append(cur);cur=[]
    elif len(cur)>=6: chunks.append(cur);cur=[]
if cur: chunks.append(cur)
SF=font(60,800); YEL=(255,214,64)
def sub(ch):
    parts=[(w["t"],YEL if KEY.fullmatch(w["t"]) else (255,255,255)) for w in ch]
    sp=D.textlength(" ",font=SF); ws=[D.textlength(t,font=SF) for t,_ in parts]
    W=int(sum(ws)+sp*(len(parts)-1))+40; H=110
    im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); x=20
    for (t,c),tw in zip(parts,ws):
        d.text((x,H/2),t,font=SF,fill=c,anchor="lm",stroke_width=6,stroke_fill=(20,20,20)); x+=tw+sp
    return im
S_ITEMS=[]
for i,ch in enumerate(chunks):
    a=ch[0]["s"]; b=chunks[i+1][0]["s"] if i+1<len(chunks) else 53.33
    b=min(b,ch[-1]["e"]+0.6)
    S_ITEMS.append((sub(ch),a,b," ".join(w["t"] for w in ch)))
# ---------- render ----------
items=[]
for k,(im,y,a,b) in enumerate(P): n=f"p{k}"; im.save(O+n+".png"); items.append((n,(1080-im.width)//2,y-10,a,b,True))
MODE=os.environ.get("MODE","popup")  # "popup" = pop-up sahaja, "subtitle" = subtitle bawah sahaja (JANGAN dua-dua)
if MODE=="popup": items=items
else: items=[]
if MODE=="subtitle":
    for k,(im,a,b,txt) in enumerate(S_ITEMS): n=f"s{k}"; im.save(O+n+".png"); items.append((n,(1080-im.width)//2,1400,a,b,False))
with open(S+"v2_list.txt","w") as f:
        for k,(im,a,b,txt) in enumerate(S_ITEMS): f.write(f"{a:5.1f}-{b:5.1f}  {txt}\n")
args=["ffmpeg","-hide_banner","-loglevel","error","-y","-i",S+"raw/raw.mov"]; fc=[]; prev="0:v"
for i,(n,x,y,a,b,pop) in enumerate(items,1):
    d=b-a; fi=0.25 if pop else 0.08; fo=min(0.2,d/3) if pop else 0.05
    args+=["-loop","1","-framerate","30","-t",f"{d:.2f}","-i",O+n+".png"]
    fc.append(f"[{i}:v]format=rgba,fade=t=in:st=0:d={fi}:alpha=1,fade=t=out:st={d-fo:.2f}:d={fo}:alpha=1,setpts=PTS+{a:.3f}/TB[o{i}]")
    ye=f"'{y}+28*max(0\\,1-(t-{a:.3f})/0.25)'" if pop else f"'{y}+10*max(0\\,1-(t-{a:.3f})/0.1)'"
    fc.append(f"[{prev}][o{i}]overlay=x={x}:y={ye}:eof_action=pass:enable='between(t,{a:.3f},{b:.3f})'[v{i}]"); prev=f"v{i}"
open(S+"fc.txt","w").write(";".join(fc))
args+=["-filter_complex_script",S+"fc.txt","-map",f"[{prev}]","-map","0:a","-c:v","libx264","-preset","medium","-crf","22","-pix_fmt","yuv420p","-r","30","-c:a","aac","-b:a","160k","-movflags","+faststart",S+os.environ.get("OUT","output.mp4")]
subprocess.run(args,check=True)
