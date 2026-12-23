# Eufy live 24 & 25 Dec 2026: potong bahagian berulang + pop-up sahaja (tiada subtitle bawah).
# WORK: raw.mp4, fonts/Baloo2.ttf, e20.png, s1pro.png, bw.png, s2pro.png
import os,subprocess
os.environ["WORK"]=os.path.join(os.path.abspath(os.environ.get("WORK","./work")),"")
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"render_template.py")).read().split("# ---------- pop-ups")[0])
O=S+"ov2/"; os.makedirs(O,exist_ok=True)
SEG=[(1.9,872),(43.9333,365)]  # (mula dalam raw, bilangan frame 30fps)
P=[]  # (segmen, img, x, y, mula, tamat) masa ikut raw
def add(a,b,im,y,x=None):
    x=(1080-im.width)//2 if x is None else x
    assert x>=10 and x+im.width<=1070,(a,x,im.width)
    P.append((0 if a<40 else 1,im,x,y,a,b))
def row(y,b,*its):  # its: (masa mula, img)
    x=(1080-sum(i.width for _,i in its)+8*(len(its)-1))//2
    for a,i in its: add(a,b,i,y,x); x+=i.width-8
def card(fn,top,label):  # crop gambar sahaja, buang nama/avatar reviewer
    im=Image.open(S+fn).convert("RGB"); k=im.width/920
    W,H=780,848; ph=im.crop((0,int(top*k),im.width,int((top+1000)*k))).resize((W,H),Image.LANCZOS)
    c=Image.new("RGBA",(W+72,H+110),(0,0,0,0)); box=(24,24,24+W+24,24+H+24)
    sh=Image.new("RGBA",c.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((24,32,box[2],box[3]+8),radius=52,fill=(0,0,0,95))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    ImageDraw.Draw(c).rounded_rectangle(box,radius=52,fill="white")
    m=Image.new("L",(W,H),0); ImageDraw.Draw(m).rounded_rectangle((0,0,W-1,H-1),radius=42,fill=255); c.paste(ph,(36,36),m)
    l=pill(label,None,70); c.alpha_composite(l,((c.width-l.width)//2,c.height-l.height)); return c
add(3.08,4.30,title("Nak beli Eufy?",80),300)
add(4.34,5.04,card("e20.png",400,"Eufy E20"),330)
add(5.06,5.48,title("Eufy S1",90),300)
add(5.50,6.18,card("s1pro.png",500,"Eufy S1 Pro"),330)
add(6.20,7.15,card("bw.png",640,"Bottle Washer"),330)
add(7.18,7.92,card("s2pro.png",640,"Eufy S2 Pro"),330)
add(7.94,8.88,title("Milk Cooler",90,"🧊"),300)
add(8.92,10.45,title("Save tarikh ni!",80,"📌"),300)
add(10.50,14.60,title("24 & 25 Dec 2026",96),230)
add(12.28,14.60,pill("12pm – 2pm","⏰",54),395)
add(14.86,17.20,pill("LIVE eksklusif Eufy","🔴"),330)
add(19.18,22.40,pill("Extra voucher","🎫"),200)
add(20.50,22.40,pill("Free gift","🎁"),295)
add(21.34,22.40,pill("Lucky draw","🎉"),390)
add(23.56,25.05,title("Eufy turun harga!",76,"💸"),300)
add(27.58,29.20,pill("Register dekat atas ni","👆"),300)
add(46.58,48.15,title("Join giveaway!",80,"🎁"),300)
row(200,53.15,(48.58,pill("Emas","✨")),(49.44,pill("Milk cooler","🧊")))
row(295,53.15,(50.24,pill("Milk warmer","🍼")),(50.80,pill("Baby carrier","👶")))
row(390,53.15,(51.82,pill("Breast pump","🤱")),(52.56,pill("Banyak lagi",None)))
add(53.70,55.05,title("Jumpa dalam live!",76,"👋"),300)
procs=[]
for g,(s0,nf) in enumerate(SEG):
    args=["ffmpeg","-hide_banner","-loglevel","error","-y","-ss",str(s0),"-i",S+"raw.mp4"]
    fc=["[0:v]fps=30,scale=1080:1920:flags=lanczos,setsar=1[b0]"]; n=0
    for q,im,x,y,a,b in P:
        if q!=g: continue
        n+=1; f=f"{O}g{g}_{n}.png"; im.save(f); a-=s0; b-=s0; d=b-a; fi=0.25 if d>1.2 else 0.12; fo=min(0.2,d*0.15)
        args+=["-loop","1","-framerate","30","-t",f"{d:.3f}","-i",f]
        fc.append(f"[{n}:v]format=rgba,fade=t=in:st=0:d={fi}:alpha=1,fade=t=out:st={d-fo:.3f}:d={fo:.3f}:alpha=1,setpts=PTS+{a:.3f}/TB[o{n}]")
        fc.append(f"[b{n-1}][o{n}]overlay=x={x}:y='{y}+28*max(0\\,1-(t-{a:.3f})/{fi})':eof_action=pass:enable='between(t,{a:.3f},{b:.3f})'[b{n}]")
    args+=["-filter_complex",";".join(fc),"-map",f"[b{n}]","-frames:v",str(nf),"-c:v","libx264","-preset","medium","-crf","22","-pix_fmt","yuv420p","-r","30",f"{S}seg{g}.mp4"]
    procs.append(subprocess.Popen(args))
af="".join(f"[0:a]atrim={s}:{s+n/30:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={n/30-.02:.4f}:d=0.02[a{i}];" for i,(s,n) in enumerate(SEG))
subprocess.run(["ffmpeg","-v","error","-y","-i",S+"raw.mp4","-filter_complex",af+"[a0][a1]concat=n=2:v=0:a=1[a]","-map","[a]","-c:a","aac","-b:a","160k",S+"a.m4a"],check=True)
assert all(p.wait()==0 for p in procs)
open(S+"l.txt","w").write("file 'seg0.mp4'\nfile 'seg1.mp4'\n")
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-i",S+"l.txt","-i",S+"a.m4a","-map","0:v","-map","1:a","-c","copy","-movflags","+faststart",S+"Eufy_Live_v1.mp4"],check=True)
