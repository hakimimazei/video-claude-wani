import sys,subprocess,numpy as np; sys.path.insert(0,".")
from timeline import *; from cfg import V,SEGS4
from PIL import Image
i=int(sys.argv[1]); c=V[i]; items=build(c)
base=W+f"base{i}.mp4"
if i<4:
    subprocess.run(["ffmpeg","-v","error","-y","-i",W+f"raw/v{i}.mov","-t",str(c["end"]),"-c:v","libx264","-crf","14","-preset","veryfast","-c:a","aac","-b:a","192k",base],check=True)
else:
    args=[];fc=""
    for k,(s,a,b) in enumerate(SEGS4):
        args+=["-i",W+f"raw/v{s}.mov"]
        fc+=f"[{k}:v]trim={a}:{b},setpts=PTS-STARTPTS,fps=30,format=yuv420p[v{k}];[{k}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b-a-0.03}:d=0.03[a{k}];"
    fc+="".join(f"[v{k}][a{k}]" for k in range(len(SEGS4)))+f"concat=n={len(SEGS4)}:v=1:a=1[v][a]"
    subprocess.run(["ffmpeg","-v","error","-y",*args,"-filter_complex",fc,"-map","[v]","-map","[a]","-c:v","libx264","-crf","14","-preset","veryfast","-c:a","aac","-b:a","192k",base],check=True)
dur=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",base],capture_output=True,text=True).stdout)
# sfx
from timeline import TYPE_DONE
sfx=[("tring",TYPE_DONE-0.05,0.55)]+[("ding",t0,0.6) for t0,_,_ in c["cards"]]
ins=[];flt=[]
for k,(n,t,vol) in enumerate(sfx):
    ins+=["-i",W+f"{n}.wav"]; ms=int(t*1000); flt.append(f"[{k+2}:a]volume={vol},adelay={ms}|{ms}[s{k}]")
mixin="[1:a]"+"".join(f"[s{k}]" for k in range(len(sfx)))
afc=";".join(flt)+f";{mixin}amix=inputs={len(sfx)+1}:normalize=0:duration=first[aout]"
dec=subprocess.Popen(["ffmpeg","-v","error","-i",base,"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
out=W+f"Sipiao_V{i}.mp4"
enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-i",base,*ins,
    "-filter_complex",afc,"-map","0:v","-map","[aout]","-c:v","libx264","-crf","22","-preset","medium","-pix_fmt","yuv420p","-movflags","+faststart",
    "-c:a","aac","-b:a","160k","-shortest",out],stdin=subprocess.PIPE)
n=0; FS=1080*1920*3
while True:
    buf=dec.stdout.read(FS)
    if len(buf)<FS: break
    t=n/30; fr=Image.frombuffer("RGB",(1080,1920),buf)
    act=any(it["t0"]<=t<it["t1"] for it in items) or t<T_END+0.35
    if act: fr=compose(fr,items,t).convert("RGB")
    enc.stdin.write(fr.tobytes()); n+=1
enc.stdin.close(); enc.wait(); print(i,"frames",n,"dur",dur)
