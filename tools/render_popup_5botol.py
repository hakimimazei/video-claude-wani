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

O=S+"ov/"; os.makedirs(O,exist_ok=True)
P=[]
def add(img,y,a,b): P.append((img,y,a,b))
END=32.75
add(pill("Bukan 2 botol","❌",50),300,0.05,3.8)
add(pill("Dapat 5 botol","✅",50),395,2.46,3.8)
add(pill("Jangan beli cooler sahaja","❌",46),330,5.98,7.6)
add(title("Combo S2 Pro + Cooler",70),300,10.48,12.7)
add(pill("Harga tak masuk akal","🤯",50),330,12.82,14.4)
add(pill("Bukan RM2000","❌",46),240,16.34,19.7)
add(pill("Bukan RM1800","❌",46),330,17.26,19.7)
add(pill("Bukan RM1700","❌",46),420,17.90,19.7)
add(title("RM1.5K",96),300,20.86,22.1)
add(pill("Check out terus","🛒",50),330,22.16,23.6)
add(title("S2 Pro + Cooler",76),300,25.04,27.1)
add(pill("Free gift","🎁",52),330,28.02,29.3)
add(pill("Tekan beg kuning","👇",52),330,30.2,END)
F=open(S+"F.txt").read().strip()
fc=[f"[0:v]trim=0:2.62,setpts=PTS-STARTPTS[b1];[0:v]trim=2.62:3.46,setpts=(PTS-STARTPTS)*{F}[b2];[0:v]trim=start=3.46,setpts=PTS-STARTPTS[b3];[b1][b2][b3]concat=n=3:v=1:a=0,fps=30[base]"]
args=["ffmpeg","-hide_banner","-loglevel","error","-y","-i",S+"raw.mov","-i",S+"final_audio.wav"]; prev="base"
for i,(im,y,a,b) in enumerate(P,2):
    n=O+f"p{i}.png"; im.save(n); x=(1080-im.width)//2; y=y-10; d=b-a; fo=min(0.2,d/3)
    args+=["-loop","1","-framerate","30","-t",f"{d:.2f}","-i",n]
    fc.append(f"[{i}:v]format=rgba,fade=t=in:st=0:d=0.25:alpha=1,fade=t=out:st={d-fo:.2f}:d={fo}:alpha=1,setpts=PTS+{a:.3f}/TB[o{i}]")
    fc.append(f"[{prev}][o{i}]overlay=x={x}:y='{y}+28*max(0\\,1-(t-{a:.3f})/0.25)':eof_action=pass:enable='between(t,{a:.3f},{b:.3f})'[v{i}]"); prev=f"v{i}"
open(S+"fc.txt","w").write(";".join(fc))
args+=["-filter_complex_script",S+"fc.txt","-map",f"[{prev}]","-map","1:a","-c:v","libx264","-preset","medium","-crf","22","-pix_fmt","yuv420p","-r","30","-c:a","aac","-b:a","192k","-movflags","+faststart","-shortest",S+"out.mp4"]
subprocess.run(args,check=True)
