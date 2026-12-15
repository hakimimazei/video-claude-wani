import sys,subprocess,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from eng import *; from cfg import *
v=sys.argv[1]; C=V[v]; t0,t1=C["trim"]; L=t1-t0
dur,tding=(2.807,1.507) if os.path.exists(W+"intro/f083.png") else intro_frames(W+"intro")
if not os.path.exists(W+"ding.wav"): ding(W+"ding.wav")
O=W+f"ov/{v}/"; os.makedirs(O,exist_ok=True)
a=["ffmpeg","-hide_banner","-loglevel","error","-y","-ss",f"{t0}","-t",f"{L:.3f}","-i",W+f"raw/{v}.mov",
   "-framerate","30","-i",W+"intro/f%03d.png","-i",W+"ding.wav"]
fc=["[0:v]fps=30,scale=1080:1920,setsar=1,format=yuv420p,setpts=PTS-STARTPTS[b0]"]; prev="b0"; n=3
if C["foam"]:
    fs,fl=C["foam"]; fs-=t0
    a+=["-ss",f"{FOAM_SRC}","-t",f"{fl}","-i",W+"raw/buih.mov"]
    fc.append(f"[{n}:v]fps=30,scale=1080:1920,setsar=1,format=yuva420p,fade=t=in:st=0:d=0.12:alpha=1,fade=t=out:st={fl-0.12:.2f}:d=0.12:alpha=1,setpts=PTS-STARTPTS+{fs:.3f}/TB[fm]")
    fc.append(f"[{prev}][fm]overlay=eof_action=pass:enable='between(t,{fs:.3f},{fs+fl:.3f})'[bf]"); prev="bf"; n+=1
fc.append(f"[1:v]format=rgba[it]"); fc.append(f"[{prev}][it]overlay=0:0:eof_action=pass[bi]"); prev="bi"
for k,it in enumerate(C["items"]):
    txt,em,sz,y,s,e=it; s-=t0; e=min(e-t0,L); d=e-s
    im=text(txt,sz,em,800 if sz>=80 else 700); p=O+f"p{k}.png"; im.save(p)
    x=(1080-im.width)//2; yy=y-im.height//2
    a+=["-loop","1","-framerate","30","-t",f"{d:.3f}","-i",p]
    fo=min(0.2,d/3)
    fc.append(f"[{n}:v]format=rgba,fade=t=in:st=0:d=0.25:alpha=1,fade=t=out:st={d-fo:.3f}:d={fo:.3f}:alpha=1,setpts=PTS+{s:.3f}/TB[o{k}]")
    fc.append(f"[{prev}][o{k}]overlay=x={x}:y='{yy}+28*max(0\\,1-(t-{s:.3f})/0.25)':eof_action=pass:enable='between(t,{s:.3f},{e:.3f})'[v{k}]"); prev=f"v{k}"; n+=1
dm=int(tding*1000)
fc.append(f"[0:a]asetpts=PTS-STARTPTS,aresample=48000,afade=t=out:st={L-0.15:.3f}:d=0.15[a0]")
fc.append(f"[2:a]adelay={dm}|{dm},aresample=48000,volume=0.9[dg]")
fc.append("[a0][dg]amix=inputs=2:duration=first:normalize=0[aout]")
open(O+"fc.txt","w").write(";\n".join(fc))
out=W+f"out/Laugend_LaundryPods_{v.upper()}.mp4"; os.makedirs(W+"out",exist_ok=True)
a+=["-filter_complex_script",O+"fc.txt","-map",f"[{prev}]","-map","[aout]","-t",f"{L:.3f}","-c:v","libx264","-preset","medium","-crf","22","-maxrate","3800k","-bufsize","7600k","-maxrate","3800k","-bufsize","7600k","-pix_fmt","yuv420p","-r","30","-c:a","aac","-b:a","160k","-ac","2","-movflags","+faststart",out]
subprocess.run(a,check=True); print("OK",out)
