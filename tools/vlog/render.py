import sys,os,subprocess,random,wave
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
S="/tmp/claude-0/s/096596052472/scratchpad/"; sys.path.insert(0,S+"scripts"); from segs import SEGS
R=S+"raw/"; W=S+"work/"; O=W+"ov/"; os.makedirs(O,exist_ok=True)
K=2  # skala 4K (koordinat dalam ruang 1080x1920)
def run(a): subprocess.run(a,check=True)
LUMA={}  # dari pengukuran
DARK={"0959":0,"0961":0,"0962":0,"0964":0,"0967":0,"0973":1,"0975":0,"0977":1,"0978":1}
SOFT={"0958","0961","0968","0970","0975","0977","0978","0964"}
# ---------- 1. potong setiap segmen ke 1080x1920 30fps ----------
parts=[]
if "--skip" not in sys.argv:
  for i,(f,a,b,_,_) in enumerate(SEGS):
    d=b-a; out=W+f"seg{i:02d}.mkv"; parts.append(out)
    eq="eq=gamma=1.10:brightness=0.03:saturation=1.08," if DARK.get(f)==1 else ("eq=gamma=1.06:brightness=0.015:saturation=1.06," if f in DARK else "eq=saturation=1.05,")
    sh="unsharp=5:5:1.0:5:5:0.0" if f in SOFT else "unsharp=5:5:0.6:5:5:0.0"
    vf=f"fps=30,scale=1080:1920:flags=lanczos,{eq}{sh},format=yuv420p"
    af=f"aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.06,afade=t=out:st={d-0.08:.3f}:d=0.08"
    if f=="JPG":
      run(["ffmpeg","-v","error","-y","-i",R+"IMG_0969.JPG","-f","lavfi","-t",str(d),"-i","anullsrc=r=48000:cl=stereo",
           "-vf",f"scale=2160:3840:flags=lanczos,zoompan=z='1+0.10*on/{int(d*30)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={int(d*30)}:s=1080x1920:fps=30,unsharp=5:5:0.5,format=yuv420p","-frames:v",str(int(d*30)),
           "-c:v","libx264","-crf","10","-preset","veryfast","-c:a","pcm_s16le","-t",str(d),out])
    else:
      run(["ffmpeg","-v","error","-y","-ss",str(a),"-t",str(d),"-i",R+f"IMG_{f}.MOV","-vf",vf,"-af",af,"-c:v","libx264","-crf","10","-preset","veryfast","-c:a","pcm_s16le",out])
    print("seg",i,f,flush=True)
  open(W+"list.txt","w").write("".join(f"file '{p}'\n" for p in parts))
  run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",W+"list.txt","-c","copy",W+"full.mkv"])
starts=[];t=0
for f,a,b,_,_ in SEGS: starts.append(t); t+=b-a
TOTAL=t
# ---------- 2. grafik ----------
EMO=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",109)
POP=ImageFont.truetype(S+"fonts/Poppins-ExtraBold.ttf",56*K)
TYP=ImageFont.truetype(S+"fonts/CourierPrime-Bold.ttf",96*K)
SCR=ImageFont.truetype(S+"fonts/Pacifico-Regular.ttf",56*K)
D=ImageDraw.Draw(Image.new("RGBA",(1,1)))
def emoji(ch,size):
    im=Image.new("RGBA",(160,160),(0,0,0,0)); ImageDraw.Draw(im).text((0,0),ch,font=EMO,embedded_color=True)
    im=im.crop(im.getbbox()); return im.resize((size,int(size*im.height/im.width)),Image.LANCZOS)
def pill(txt,em):
    sz=56*K; bb=D.textbbox((0,0),txt,font=POP); tw=bb[2]-bb[0]; es=int(sz*1.0)
    h=int(sz*1.75); w=tw+(es+16*K if em else 0)+66*K; m=14*K
    im=Image.new("RGBA",(w+2*m,h+2*m),(0,0,0,0)); sh=Image.new("RGBA",im.size,(0,0,0,0))
    ImageDraw.Draw(sh).rounded_rectangle((m,m+6*K,m+w,m+6*K+h),radius=h//2,fill=(0,0,0,70)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7*K)))
    d=ImageDraw.Draw(im); d.rounded_rectangle((m,m,m+w,m+h),radius=h//2,fill=(255,255,255,250))
    d.text((m+33*K,m+h/2+2*K),txt,font=POP,fill=(25,22,22),anchor="lm")
    if em: e=emoji(em,es); im.alpha_composite(e,(m+33*K+tw+16*K,m+(h-e.height)//2))
    return im
def shadow_text(txt,font,fill="white",pad=40):
    bb=D.textbbox((0,0),txt,font=font); w=bb[2]-bb[0]+pad*2*K; h=bb[3]-bb[1]+pad*2*K
    im=Image.new("RGBA",(w,h),(0,0,0,0)); sh=Image.new("RGBA",(w,h),(0,0,0,0))
    ImageDraw.Draw(sh).text((pad*K-bb[0]+3*K,pad*K-bb[1]+6*K),txt,font=font,fill=(0,0,0,190)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8*K)))
    ImageDraw.Draw(im).text((pad*K-bb[0],pad*K-bb[1]),txt,font=font,fill=fill); return im
items=[]  # (png, x, y, a, b, anim)
# tajuk taip
TITLE="OUR SIMPLE LIFE"; T0=0.45; DT=0.13; HOLD_END=4.3
full=D.textbbox((0,0),TITLE+"|",font=TYP); FW=full[2]-full[0]
keytimes=[]
for k in range(len(TITLE)+1):
    txt=TITLE[:k]
    a=T0+k*DT; b=T0+(k+1)*DT if k<len(TITLE) else HOLD_END
    if k>0 and TITLE[k-1]!=" ": keytimes.append(T0+(k-1)*DT+DT*0.9)
    elif k>0: keytimes.append(("space",T0+(k-1)*DT+DT*0.9))
    for blink in ([0] if k<len(TITLE) else range(int((b-a)/0.25)+1)):
        on = (blink%2==0)
        im=shadow_text(txt+("|" if on else " "),TYP) if txt or on else None
        if im is None: continue
        # canvas tetap lebar supaya teks bermula dari kiri yang sama
        cv=Image.new("RGBA",(FW+80*K,im.height),(0,0,0,0)); cv.alpha_composite(im,(0,0))
        n=f"t{k}_{blink}.png"; cv.save(O+n)
        aa=a+blink*0.25 if k==len(TITLE) else a; bb_=min(b,aa+0.25) if k==len(TITLE) else b
        items.append((n,(1080*K-FW)//2-40*K,1180*K,aa,bb_,"cut"))
sub=shadow_text("a day in our life",SCR); sub.save(O+"sub.png")
items.append(("sub.png",(1080*K-sub.width)//2,1340*K,T0+len(TITLE)*DT+0.2,HOLD_END,"pop"))
# pop-up setiap scene
PY={"0967":1330,"0961":1330,"0973":1330}  # muka di atas -> letak bawah
for i,(f,a,b,txt,em) in enumerate(SEGS):
    if not txt: continue
    st=starts[i]+0.15; en=starts[i]+min(b-a,3.2)-0.05
    if i+1<len(SEGS) and SEGS[i+1][3] is None: en=starts[i]+min((b-a)+(SEGS[i+1][2]-SEGS[i+1][1])*0.5,3.6)
    im=pill(txt,em); n=f"p{i}.png"; im.save(O+n)
    items.append((n,(1080*K-im.width)//2,PY.get(f,300)*K,st,en,"pop"))
# ---------- 3. bunyi keyboard ----------
sr=48000; N=int(TOTAL*sr)+sr; buf=np.zeros(N,np.float32); rng=np.random.default_rng(7)
def click(space=False):
    L=int(0.07*sr); t=np.arange(L)/sr
    n=rng.standard_normal(L).astype(np.float32)
    hp=np.diff(n,prepend=0)  # bunyi 'tik' terang
    env=np.exp(-t/0.006); env2=np.exp(-t/0.018)
    f0=rng.uniform(1800,2600) if not space else 900
    tone=np.sin(2*np.pi*f0*t)*np.exp(-t/0.004)
    thump=np.sin(2*np.pi*(140 if space else 220)*t)*np.exp(-t/0.012)
    s=0.55*hp*env+0.25*tone+0.35*thump*env2
    # bunyi lepas kekunci
    r=int(0.035*sr); s[r:]+=0.25*hp[:L-r]*np.exp(-t[:L-r]/0.004)
    return s/np.max(np.abs(s))*rng.uniform(0.5,0.7)
for kt in keytimes:
    sp=isinstance(kt,tuple); tt=kt[1] if sp else kt
    tt+=rng.uniform(-0.015,0.015); c=click(sp); i0=int(tt*sr); buf[i0:i0+len(c)]+=c
# 'ding' kecil bila siap taip
with wave.open(W+"keys.wav","w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(buf,-1,1)*32767).astype(np.int16).tobytes())
# ---------- 4. render 4K ----------
args=["ffmpeg","-hide_banner","-loglevel","error","-stats","-y","-i",W+"full.mkv","-i",W+"keys.wav"]
fc=["[0:v]scale=2160:3840:flags=lanczos,unsharp=5:5:0.45:5:5:0.0[b0]"]; prev="b0"
for j,(n,x,y,a,b,anim) in enumerate(items,2):
    d=b-a
    args+=["-loop","1","-framerate","30","-t",f"{d+0.05:.3f}","-i",O+n]
    if anim=="pop":
        fo=min(0.2,d/3)
        fc.append(f"[{j}:v]format=rgba,fade=t=in:st=0:d=0.25:alpha=1,fade=t=out:st={d-fo:.3f}:d={fo}:alpha=1,setpts=PTS+{a:.3f}/TB[o{j}]")
        ye=f"'{y}+{28*K}*max(0\\,1-(t-{a:.3f})/0.25)'"
    else:
        fc.append(f"[{j}:v]format=rgba,setpts=PTS+{a:.3f}/TB[o{j}]"); ye=str(y)
    fc.append(f"[{prev}][o{j}]overlay=x={x}:y={ye}:eof_action=pass:enable='between(t,{a:.3f},{b:.3f})'[v{j}]"); prev=f"v{j}"
fc.append(f"[0:a]volume='if(lt(t,{HOLD_END}),0.45,1)':eval=frame[a0];[1:a]aformat=channel_layouts=stereo,volume=1.1[k];[a0][k]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[aout]")
open(W+"fc.txt","w").write(";".join(fc))
outp=sys.argv[1] if len(sys.argv)>1 and not sys.argv[1].startswith("--") else S+"out.mp4"
args+=["-filter_complex_script",W+"fc.txt","-map",f"[{prev}]","-map","[aout]","-c:v","libx264","-preset","medium","-crf","21","-maxrate","8M","-bufsize","16M",
       "-profile:v","high","-level","5.1","-pix_fmt","yuv420p","-r","30","-c:a","aac","-b:a","192k","-movflags","+faststart","-t",f"{TOTAL:.3f}"]
if "--preview" in sys.argv: args=[a if a!="2160:3840" else a for a in args]
args+=[outp]
run(args); print("TOTAL",TOTAL)
