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
FB=C.get("feedback")
if FB:
    import fbk
    if not os.path.exists(W+f"fbf_{v}/f000.png"): fbk.frames(W+f"fbf_{v}",FB["offs"],FB["end"],[W+q for q in FB["cards"]])
    if not os.path.exists(W+"ting.wav"): fbk.ting(W+"ting.wav")
    fbs=FB["start"]-t0; a+=["-framerate","30","-i",W+f"fbf_{v}/f%03d.png"]; fbn=n; n+=1
    fc.append(f"[{fbn}:v]format=rgba,setpts=PTS-STARTPTS+{fbs:.3f}/TB[fbv]")
    fc.append(f"[{prev}][fbv]overlay=0:{fbk.TOP-60}:eof_action=pass[bfb]"); prev="bfb"
    a+=["-i",W+"ting.wav"]; tgn=n; n+=1
fc.append(f"[1:v]format=rgba[it]"); fc.append(f"[{prev}][it]overlay=0:0:eof_action=pass[bi]"); prev="bi"
for k,it in enumerate(C["items"]):
    txt,em,sz,y,s,e=it[:6]; side=it[6] if len(it)>6 else 'C'; s-=t0; e=min(e-t0,L); d=e-s
    im=text2(txt,sz,em,800 if sz==B else 700,side); p=O+f"p{k}.png"; im.save(p)
    x=place(im,side); yy=y-im.height//2
    a+=["-loop","1","-framerate","30","-t",f"{d:.3f}","-i",p]
    fo=min(0.2,d/3)
    fc.append(f"[{n}:v]format=rgba,fade=t=in:st=0:d=0.25:alpha=1,fade=t=out:st={d-fo:.3f}:d={fo:.3f}:alpha=1,setpts=PTS+{s:.3f}/TB[o{k}]")
    fc.append(f"[{prev}][o{k}]overlay=x={x}:y='{yy}+28*max(0\\,1-(t-{s:.3f})/0.25)':eof_action=pass:enable='between(t,{s:.3f},{e:.3f})'[v{k}]"); prev=f"v{k}"; n+=1
dm=int(tding*1000)
fc.append(f"[0:a]asetpts=PTS-STARTPTS,aresample=48000,afade=t=out:st={L-0.15:.3f}:d=0.15[a0]")
fc.append(f"[2:a]adelay={dm}|{dm},aresample=48000,volume=0.9[dg]")
if FB:
    k=len(FB["offs"]); fc.append(f"[{tgn}:a]aresample=48000,asplit={k}"+"".join(f"[t{j}]" for j in range(k)))
    for j,o in enumerate(FB["offs"]):
        ms=int((fbs+o)*1000); fc.append(f"[t{j}]adelay={ms}|{ms}[td{j}]")
    fc.append("[a0][dg]"+"".join(f"[td{j}]" for j in range(k))+f"amix=inputs={2+k}:duration=first:normalize=0[aout]")
else:
    fc.append("[a0][dg]amix=inputs=2:duration=first:normalize=0[aout]")
open(O+"fc.txt","w").write(";\n".join(fc))
out=W+f"out/Laugend_LaundryPods_{v.upper()}.mp4"; os.makedirs(W+"out",exist_ok=True)
a+=["-filter_complex_script",O+"fc.txt","-map",f"[{prev}]","-map","[aout]","-t",f"{L:.3f}","-c:v","libx264","-preset","medium","-crf","22","-maxrate","3800k","-bufsize","7600k","-maxrate","3800k","-bufsize","7600k","-pix_fmt","yuv420p","-r","30","-c:a","aac","-b:a","160k","-ac","2","-movflags","+faststart",out]
subprocess.run(a,check=True); print("OK",out)
