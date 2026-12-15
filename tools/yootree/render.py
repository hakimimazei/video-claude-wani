import sys,os,subprocess,numpy as np,wave
sys.path.insert(0,os.path.dirname(__file__))
from PIL import Image
from cap import caption,place,intro_frames
from pop3d import frame as popframe
import specs
W="/tmp/claude-0/s/400101615368/scratchpad/"; OUT=W+"out/"; os.makedirs(OUT,exist_ok=True)
name=sys.argv[1]; V=getattr(specs,name.upper()); FPS=30
off=V["cuts"][0][1] if V.get("cuts") else 0.0          # v2: buang senyap awal
items=[(c,x,al,y,a-off,b-off) for c,x,al,y,a,b in V["items"]]
intro=V["intro"]-off if "clips" not in V else 0.0
dur=(V["end"]-off) if "clips" not in V else V["end"]
sz=52 if V["font"]=="kalam" else 46
imgs=[(caption(t,V["font"],sz,al),x,al,y,a,b) for t,x,al,y,a,b in items]
N=int(dur*FPS)
INTRO_END=2.9
def overlay(t):
    im=Image.new("RGBA",(1080,1920),(0,0,0,0)); used=False
    for nm,h,cx,cy,a,b,side in V.get("pops",[]):
        a-=off; b-=off
        if a<=t<b:
            pi,dx,dy=popframe(nm,h,t-a,b-a,side); im.alpha_composite(pi,(cx+dx,cy+dy)); used=True
    for c,x,al,y,a,b in imgs:
        if a<=t<b:
            p=min(1,(t-a)/0.25); q=min(1,(b-t)/0.2); al_=min(p,q)
            dy=int(28*(1-p)); cc=c
            if al_<1: cc=c.copy(); cc.putalpha(c.getchannel("A").point(lambda v,k=al_:int(v*k)))
            im.alpha_composite(cc,(place(c,x,al),y-20+dy)); used=True
    it=t-intro
    if 0<=it<INTRO_END:
        fo=min(1,(INTRO_END-it)/0.3)
        for c,x,y,a in intro_frames(it,V["font"],V["intro_y"])[0]:
            k=a*fo
            if k<1: c=c.copy(); c.putalpha(c.getchannel("A").point(lambda v,k=k:int(v*k)))
            im.alpha_composite(c,(x,y)); used=True
    return im if used else None
tl=intro_frames(10,V["font"])[1]   # masa "yootree" muncul
# ---- audio: bunyi tringgg ----
sr=48000;tt=np.arange(int(sr*1.6))/sr;tr=np.zeros_like(tt)
for d,amp in [(0,1.0),(0.09,0.8)]:
    x=np.clip(tt-d,0,None);on=tt>=d
    for f,a,dec in [(2093,1,3.2),(4186,0.35,5),(3136,0.5,4),(6272,0.15,7)]:
        tr+=on*amp*a*np.sin(2*np.pi*f*x)*np.exp(-dec*x)*(1+0.15*np.sin(2*np.pi*6*x))
tr*=np.minimum(1,tt/0.004); tr=tr/np.abs(tr).max()*0.35
w=wave.open(OUT+name+"_tring.wav","w");w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((tr*32767).astype(np.int16).tobytes());w.close()
tdelay=int((intro+tl)*1000)
# ---- base video filter ----
src=W+"raw/"+V["src"]+".mov"
if "clips" in V:
    os.makedirs(OUT+"seg",exist_ok=True); lst=open(OUT+"seg/list.txt","w")
    for k,(i,a,b,sp) in enumerate(V["seg"]):
        sf=OUT+f"seg/s{k:02d}.mp4"
        subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-ss",f"{a}","-t",f"{b-a:.3f}","-i",src,"-an",
            "-vf",f"setpts=PTS/{sp},fps={FPS},scale=1080:1920,setsar=1,format=yuv420p","-c:v","libx264","-preset","veryfast","-crf","14",sf],check=True)
        lst.write(f"file '{sf}'\n")
    lst.close()
    subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",OUT+"seg/list.txt","-c","copy",OUT+"seg/base.mp4"],check=True)
    fc=[f"[0:v]fps={FPS},format=yuv420p[base]"]; extra=[]
    afc=f"[2:a]adelay={tdelay},apad,atrim=0:{dur:.3f},aformat=channel_layouts=stereo[aout]"
    inputs=["-i",OUT+"seg/base.mp4"]
else:
    fc=[f"[0:v]fps={FPS},scale=1080:1920,setsar=1,format=yuv420p[base0]"]
    prev="base0"; extra=[]
    for k,(a,b,o) in enumerate(V.get("broll",[])):
        bf=OUT+f"{name}_broll{k}.mp4"
        subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-ss",f"{a}","-t",f"{b-a:.3f}","-i",W+"raw/v3.mov","-an",
            "-vf",f"fps={FPS},scale=1080:1920,setsar=1,format=yuv420p","-c:v","libx264","-preset","veryfast","-crf","14",bf],check=True)
        extra+=["-i",bf]; o2=o-off; idx=3+k
        fc.append(f"[{idx}:v]setpts=PTS-STARTPTS+{o2:.3f}/TB[br{k}]")
        fc.append(f"[{prev}][br{k}]overlay=0:0:eof_action=pass:enable='between(t,{o2:.3f},{o2+b-a-0.01:.3f})'[bb{k}]"); prev=f"bb{k}"
    fc.append(f"[{prev}]null[base]")
    afc=f"[2:a]adelay={tdelay},apad[tr];[0:a]aformat=channel_layouts=stereo[va];[va][tr]amix=inputs=2:duration=first:normalize=0[aout]"
    inputs=["-ss",f"{off}","-t",f"{dur:.3f}","-i",src]
fc.append("[base][1:v]overlay=0:0:format=auto,format=yuv420p[vout]"); fc.append(afc)
cmd=["ffmpeg","-hide_banner","-loglevel","error","-y",*inputs,
     "-f","rawvideo","-pix_fmt","rgba","-s","1080x1920","-r",str(FPS),"-i","-",
     "-i",OUT+name+"_tring.wav",*extra,"-filter_complex",";".join(fc),"-map","[vout]","-map","[aout]",
     "-t",f"{dur:.3f}","-c:v","libx264","-preset","medium","-crf","22","-pix_fmt","yuv420p","-r",str(FPS),
     "-c:a","aac","-b:a","160k","-movflags","+faststart",OUT+f"Yootree_{name}.mp4"]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
blank=bytes(1080*1920*4); last=None; lastkey=None
for f in range(N+2):
    t=f/FPS; o=overlay(t)
    p.stdin.write(blank if o is None else o.tobytes())
p.stdin.close(); p.wait(); print(name,"done",p.returncode,round(dur,2))
