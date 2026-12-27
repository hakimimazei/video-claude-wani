"""Opening tulisan menaip + bunyi keyboard + transition, disambung ke depan video siap.
add_opening.py KLIP mula out_video.mp4 body.mp4 potong_saat "Baris 1|Baris 2" emoji
Body disalin terus dari keyframe pada potong_saat (tiada render semula). Video mula lewat 4.0s."""
import sys,os,subprocess,random,json
import numpy as np, wave
from PIL import Image,ImageDraw,ImageFont,ImageFilter
clip,ss,out,body,cut,text,emo=sys.argv[1:]; cut=float(cut); HERE=os.path.dirname(os.path.abspath(__file__))
D=4.5; X=0.5; OFF=D-X; FPS=30; T=os.path.splitext(out)[0]+"_tmp"; os.makedirs(T,exist_ok=True)
def run(*a): subprocess.run(["ffmpeg","-loglevel","error","-y",*map(str,a)],check=True)
random.seed(7); lines=text.split("|"); keys=[];t=0.35
for l,s in enumerate(lines):
    for c in s: keys.append((t,l,c)); t+=random.uniform(.055,.09)+(.04 if c==" " else 0)
    t+=.18
emo_t=t; print("habis menaip",round(t,2))
F=ImageFont.truetype(f"{HERE}/../fonts/Baloo2.ttf",112); F.set_variation_by_axes([800])
E=Image.new("RGBA",(160,160)); ImageDraw.Draw(E).text((0,0),emo,font=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",109),embedded_color=True)
E=E.crop(E.getbbox()); E.thumbnail((104,104)); M=ImageDraw.Draw(Image.new("L",(1,1)))
def frame(t):
    im=Image.new("RGBA",(1080,1920)); d=ImageDraw.Draw(im); cl=max([k[1] for k in keys if k[0]<=t],default=0)
    for l,s in enumerate(lines):
        n=sum(1 for k in keys if k[1]==l and k[0]<=t); full=M.textlength(s,font=F)+(124 if l==len(lines)-1 else 0)
        x=(1080-full)/2; y=430+l*140; d.text((x,y),s[:n],font=F,fill="white",anchor="lm"); e=x+M.textlength(s[:n],font=F)
        if l==len(lines)-1 and t>=emo_t: im.alpha_composite(E,(int(e+18),int(y-60))); e+=124
        if l==cl and (t<emo_t or int(t*2.5)%2==0): d.rounded_rectangle((e+8,y-56,e+16,y+44),4,fill="white")
    a=im.getchannel("A"); o=Image.new("RGBA",im.size)
    for r,k in((16,1.1),(5,1.1)):
        s=Image.new("RGBA",im.size,(0,0,0,255)); s.putalpha(a.filter(ImageFilter.GaussianBlur(r)).point(lambda v:min(255,int(v*k)))); o.alpha_composite(s,(0,4))
    o.alpha_composite(im); return o
for i in range(int(D*FPS)): frame(i/FPS).save(f"{T}/{i:03}.png",compress_level=1)
# bunyi: klik keyboard + whoosh
R=48000; g=np.random.default_rng(3); N=int((OFF+1.2)*R); s=np.zeros(N)
def bp(x,a,b): S=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/R); S[(f<a)|(f>b)]=0; return np.fft.irfft(S,len(x))
for tk,_,c in keys+[(emo_t,0," ")]:
    n=int(.07*R); tt=np.arange(n)/R; v=g.uniform(.75,1)*(1.15 if c==" " else 1)
    k=bp(g.normal(size=n)*np.exp(-tt/.004),1800,9000)*.9+np.sin(2*np.pi*g.uniform(170,230)*tt)*np.exp(-tt/.012)*.35
    rel=int(.035*R); k[rel:]+=bp(g.normal(size=n-rel)*np.exp(-tt[:n-rel]/.003),2500,9000)*.3
    i=int(tk*R); s[i:i+n]+=k*v*.6
n=int(.8*R); tt=np.linspace(0,1,n); w=bp(g.normal(size=n),300,1500)*(1-tt)+bp(g.normal(size=n),1200,6000)*tt
i=int((OFF-.15)*R); s[i:i+n]+=w*np.sin(np.pi*tt)**2*.55
wv=wave.open(f"{T}/fx.wav","wb"); wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(R); wv.writeframes((np.clip(s,-.9,.9)*32767).astype(np.int16)); wv.close()
enc=["-c:v","libx264","-preset","veryfast","-crf","17","-maxrate","14000k","-bufsize","24000k","-pix_fmt","yuv420p","-r","30","-video_track_timescale","15360"]
run("-ss",ss,"-t",D+.2,"-i",clip,"-framerate",FPS,"-i",f"{T}/%03d.png","-t",cut,"-i",body,"-filter_complex",
 f"[0:v]fps=30,scale=1080:1920,setsar=1,eq=brightness=0.05:saturation=1.08,format=yuv420p,trim=0:{D},setpts=PTS-STARTPTS[a];[a][1:v]overlay=eof_action=pass,fps=30,settb=1/30[b];[2:v]fps=30,settb=1/30,setsar=1,format=yuv420p[c];[b][c]xfade=transition={os.environ.get('TRANS','zoomin')}:duration={X}:offset={OFF}[v]",
 "-map","[v]","-frames:v",round((OFF+cut)*30),"-an",*enc,f"{T}/head.mp4")
run("-ss",cut,"-i",body,"-map","0:v","-c","copy","-an","-video_track_timescale","15360",f"{T}/tail.mp4")
open(f"{T}/l.txt","w").write("file 'head.mp4'\nfile 'tail.mp4'\n")
run("-ss",ss,"-t",D,"-i",clip,"-i",body,"-i",f"{T}/fx.wav","-filter_complex",
 f"[0:a]aresample=48000,aformat=channel_layouts=stereo,volume={os.environ.get('OPENVOL','0.5')},afade=t=out:st={OFF}:d={X}[a];[1:a]volume={os.environ.get('BODYVOL','0.5')},afade=t=in:d={X},adelay={int(OFF*1000)}:all=1[b];[2:a]aformat=channel_layouts=stereo[c];[b][a][c]amix=inputs=3:normalize=0:duration=longest[x]","-map","[x]","-ar",48000,f"{T}/a.wav")
run("-f","concat","-i",f"{T}/l.txt","-i",f"{T}/a.wav","-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","256k","-shortest",out)
