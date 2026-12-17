# Malish Style C: soft vlog aesthetic (bingkai bulat atas latar pastel, caption typewriter gelap, progress bar, crossfade, pemasa)
import subprocess,sys,os,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W=sys.argv[1]; FONT=sys.argv[2]; TRING=sys.argv[3]
O=W+"/b5/"; os.makedirs(O,exist_ok=True); FPS=30; XF=0.35
INK=(58,46,51); PINK=(255,122,162); BG=(255,240,244)
FX,FY,FW,FH=0,0,1080,1920   # skrin penuh (tiada bingkai)
EMO=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",109)
_fc={}
def font(sz,w=700):
    if (sz,w) not in _fc:
        f=ImageFont.truetype(FONT,sz); f.set_variation_by_axes([max(a['minimum'],min(a['maximum'],w)) for a in f.get_variation_axes()]); _fc[(sz,w)]=f
    return _fc[(sz,w)]
_ec={}
def emoji(ch,size):
    if (ch,size) not in _ec:
        im=Image.new("RGBA",(160,160)); ImageDraw.Draw(im).text((0,0),ch,font=EMO,embedded_color=True)
        im=im.crop(im.getbbox()); _ec[(ch,size)]=im.resize((size,int(size*im.height/im.width)),Image.LANCZOS)
    return _ec[(ch,size)]
D=ImageDraw.Draw(Image.new("RGBA",(1,1)))
def clamp(x): return max(0.,min(1.,x))
def back(x): x=clamp(x); c=1.9; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def outc(x): x=clamp(x); return 1-(1-x)**3
def paste(c,im,cx,cy,scale=1.,alpha=1.,rot=0):
    if alpha<=0 or scale<=0.01: return
    if rot: im=im.rotate(rot,resample=Image.BICUBIC,expand=True)
    if abs(scale-1)>1e-3: im=im.resize((max(1,int(im.width*scale)),max(1,int(im.height*scale))),Image.BICUBIC)
    if alpha<1: im=im.copy(); im.putalpha(im.getchannel("A").point(lambda v:int(v*alpha)))
    c.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2)))
Image.new("RGB",(1080,1920),BG).save(O+"bg.png")
Image.new("L",(FW,FH),255).save(O+"mask.png")
def tag():
    txt="bottle washer review"; f=font(31,700); tw=D.textlength(txt,font=f); e=emoji("🍼",33); w=int(tw)+e.width+62; h=56
    im=Image.new("RGBA",(w,h)); dd=ImageDraw.Draw(im); dd.rounded_rectangle((0,0,w-1,h-1),radius=28,fill=PINK)
    im.alpha_composite(e,(24,(h-e.height)//2)); dd.text((24+e.width+12,h/2+1),txt,font=f,fill="white",anchor="lm"); return im
TAG=tag()
def typer(c,t,lines,em=None,sz=54,y0=260,per=0.028,start=0.05,cursor=True):
    """caption gelap ditaip; pulang masa siap"""
    total=sum(len(l) for l in lines); n=int(clamp((t-start)/(per*total))*total) if t>start else 0; done=start+per*total
    f=font(sz,800); lh=int(sz*1.25); ys=y0-(len(lines)-1)*lh/2
    left=n
    if t>start:
        fw=max(D.textlength(l,font=f)+((sz+14) if (em and k==len(lines)-1) else 0) for k,l in enumerate(lines))
        bx=Image.new("RGBA",(int(fw)+90,int(len(lines)*lh+50))); s2=Image.new("RGBA",(bx.width+40,bx.height+40))
        ImageDraw.Draw(s2).rounded_rectangle((20,26,20+bx.width,26+bx.height),radius=40,fill=(0,0,0,60))
        s2=s2.filter(ImageFilter.GaussianBlur(9)); ImageDraw.Draw(s2).rounded_rectangle((20,20,20+bx.width,20+bx.height),radius=40,fill=(255,255,255,235))
        paste(c,s2,540,ys+(len(lines)-1)*lh/2,scale=0.9+0.1*back((t-start)/0.25),alpha=clamp((t-start)/0.12))
    for k,l in enumerate(lines):
        s=l[:max(0,min(len(l),left))]; left-=len(l)
        full=D.textlength(l,font=f)+((sz+14) if (em and k==len(lines)-1) else 0); x0=540-full/2; y=ys+k*lh
        ImageDraw.Draw(c).text((x0,y),s,font=f,fill=INK,anchor="lm")
        if cursor and t>start+0.12 and (left<0 or (k==len(lines)-1)) and (t<done or (int(t*3)%2==0 and t<done+0.8)) and (left<0 or k==len(lines)-1):
            if left<0 or n==total:
                cx=x0+D.textlength(s,font=f)+6; ImageDraw.Draw(c).rectangle((cx,y-sz*0.42,cx+6,y+sz*0.42),fill=PINK); cursor=False
        if em and k==len(lines)-1 and t>done:
            dt=t-done; paste(c,emoji(em,sz),x0+D.textlength(l,font=f)+14+sz/2,y,scale=back(dt/0.35),alpha=clamp(dt/0.15),rot=12*math.sin(dt*12)*math.exp(-dt*3))
    return done
def progress(c,g,G):
    dd=ImageDraw.Draw(c); x0,x1,y=300,780,202
    dd.rounded_rectangle((x0,y-5,x1,y+5),radius=5,fill=(255,255,255,120))
    dd.rounded_rectangle((x0,y-5,x0+(x1-x0)*clamp(g/G),y+5),radius=5,fill=PINK+(255,))
def timer(c,t,frm=19*60,dur=2.4,st=0.5):
    left=frm*(1-outc((t-st)/dur)) if t>st else frm
    mm,ss=int(left//60),int(left%60); txt=f"{mm:02d}:{ss:02d}"
    w,h=330,120; im=Image.new("RGBA",(w+30,h+30)); s2=Image.new("RGBA",im.size)
    ImageDraw.Draw(s2).rounded_rectangle((15,21,15+w,21+h),radius=36,fill=(0,0,0,70)); im.alpha_composite(s2.filter(ImageFilter.GaussianBlur(7)))
    dd=ImageDraw.Draw(im); dd.rounded_rectangle((15,15,15+w,15+h),radius=36,fill=(255,255,255,245))
    e=emoji("⏱️",62); im.alpha_composite(e,(38,15+(h-e.height)//2))
    dd.text((120,15+h/2+3),txt,font=font(70,800),fill=(230,70,120) if left<1 else INK,anchor="lm")
    paste(c,im,830,520,scale=back(t/0.35),alpha=clamp(t/0.15))
def chip(c,t,txt,em,x,y,st):
    dt=t-st; f=font(35,700); tw=D.textlength(txt,font=f); e=emoji(em,35); w=int(tw)+e.width+60; h=62
    im=Image.new("RGBA",(w,h)); dd=ImageDraw.Draw(im); dd.rounded_rectangle((0,0,w-1,h-1),radius=31,fill=(255,255,255,240))
    im.alpha_composite(e,(22,(h-e.height)//2)); dd.text((22+e.width+12,h/2+1),txt,font=f,fill=INK,anchor="lm")
    paste(c,im,x,y+20*(1-outc(dt/0.3)),scale=0.8+0.2*back(dt/0.35),alpha=clamp(dt/0.2))
SC=[
 dict(src="0919",a=0.0,b=3.6,title=True),
 dict(src="0918",a=5.6,b=8.5,freeze=True,cap=(["botol & part pump","dah bertimbun"],"🫠")),
 dict(src="0918",a=9.0,b=12.0,cap=(["jom try benda ni"],"✨")),
 dict(src="0918",a=27.2,b=28.9,cap=(["angkat rak atas"],None)),
 dict(src="0918",a=37.5,b=40.1,freeze=True,cap=(["botol letak terbalik","kat bawah"],None)),
 dict(src="0918",a=46.8,b=49.3,cap=(["pump cup pun muat"],"👌")),
 dict(src="0918",a=103.8,b=106.8,cap=(["ring & puting","kat rak atas"],None)),
 dict(src="0918",a=135.0,b=138.0,cap=(["1 biji tablet je"],"🤍")),
 dict(src="0918",a=156.0,b=159.0,cap=(["pilih mode, start"],None)),
 dict(src="0919",a=23.0,b=26.2,cap=(["mode rapid · 19 min"],"⚡"),chips=[("normal · 29 min","🫧",1.2)]),
 dict(src="0919",a=15.8,b=18.8,cap=None,chips=[("drying · 60 min","🌬️",0.5),("sterile · 10 min","✅",1.1)]),
 dict(src="0922",a=1.0,b=4.0,cap=(["siap!"],"✨")),
 dict(src="0922",a=32.4,b=35.4,cap=(["tengok hasil dia"],"👀")),
 dict(src="0922",a=54.0,b=57.4,cap=(["korang rasa","worth it tak?"],"💭")),
]
durs=[s["b"]-s["a"] for s in SC]; starts=[]; g=0
for k,d in enumerate(durs): starts.append(g); g+=d-XF
G=g+XF; ding=0; parts=[]
for i,s in enumerate(SC):
    d=durs[i]; N=int(round(d*FPS)); fd=O+f"ov{i:02d}/"; os.makedirs(fd,exist_ok=True)
    for k in range(N):
        t=k/FPS; c=Image.new("RGBA",(1080,1920)); L=Image.new("RGBA",(1080,1920))
        paste(c,TAG,540,150,alpha=1.0)
        sh0=XF if i>0 else 0.0   # caption baru tunggu crossfade habis
        tl=t-sh0
        if s.get("title"):
            done=typer(L,t,["Malish Bottle Washer"],None,sz=66,y0=305,per=0.06,start=0.2)
            if k==0: ding=starts[i]+done
            if t>done:
                for j,(dx,dy) in enumerate([(-420,-40),(420,-30),(390,50)]):
                    dd=t-done-j*0.05
                    if 0<dd<0.9: paste(L,emoji("✨",46),540+dx*0.9,305+dy,scale=back(dd/0.3)*(1-clamp((dd-0.5)/0.4)),alpha=1-clamp((dd-0.6)/0.3))
        elif tl>=0 and s.get("cap"):
            lines,em=s["cap"]; typer(L,tl,lines,em,y0=296 if len(lines)==1 else 326)
        if s.get("timer") and tl>=0: timer(L,tl)
        for j,(txt,em,st) in enumerate(s.get("chips",[])):
            yy=1420-(len(s["chips"])-1-j)*82
            if tl>=0: chip(L,tl,txt,em,540,yy,st)
        if i<len(SC)-1:   # caption lama hilang sebelum crossfade
            fa=1-clamp((t-(d-XF-0.18))/0.18)
            if fa<1: L.putalpha(L.getchannel("A").point(lambda v,fa=fa:int(v*fa)))
        c.alpha_composite(L)
        progress(c,starts[i]+t,G)
        c.save(fd+f"{k:04d}.png",compress_level=1)
    vf=(f"scale={int(FW*1.4)}:{int(FH*1.4)}:force_original_aspect_ratio=increase,crop={int(FW*1.4)}:{int(FH*1.4)},"
        f"zoompan=z='1+0.05*on/{N}':d=1:x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':s={FW}x{FH}:fps={FPS},format=rgba")
    out=O+f"seg{i:02d}.mp4"
    if s.get("freeze"):
        subprocess.run(["ffmpeg","-v","error","-y","-ss",str(s["a"]),"-i",W+f"/raw/{s['src']}.mov","-frames:v","1",O+f"fz{i:02d}.png"],check=True)
        vin=["-loop","1","-framerate",str(FPS),"-t",f"{d:.3f}","-i",O+f"fz{i:02d}.png"]
    else: vin=["-ss",str(s["a"]),"-t",f"{d:.3f}","-i",W+f"/raw/{s['src']}.mov"]
    subprocess.run(["ffmpeg","-v","error","-y","-loop","1","-i",O+"bg.png",*vin,"-loop","1","-i",O+"mask.png",
        "-framerate",str(FPS),"-i",fd+"%04d.png",
        "-filter_complex",f"[1:v]{vf}[ft];[2:v]format=gray,scale={FW}:{FH}[m];[ft][m]alphamerge[fr];[0:v]fps={FPS},format=rgba[b];[b][fr]overlay={FX}:{FY}:shortest=1[x];[x][3:v]overlay=0:0:eof_action=pass,format=yuv420p,setsar=1[v]",
        "-map","[v]","-an","-frames:v",str(N),"-c:v","libx264","-preset","medium","-crf","19","-r",str(FPS),out],check=True)
    parts.append(out); print("seg",i,d,flush=True)
# crossfade berantai
args=["ffmpeg","-v","error","-y"]
for p in parts: args+=["-i",p]
fc=[]; prev="0:v"; off=0
for k in range(1,len(parts)):
    off+=durs[k-1]-XF; lab=f"x{k}"
    fc.append(f"[{prev}][{k}:v]xfade=transition=fade:duration={XF}:offset={off:.3f}[{lab}]"); prev=lab
args+=["-filter_complex",";".join(fc),"-map",f"[{prev}]","-c:v","libx264","-preset","medium","-crf","22","-pix_fmt","yuv420p","-r",str(FPS),O+"video.mp4"]
subprocess.run(args,check=True)
dl=int(ding*1000)
subprocess.run(["ffmpeg","-v","error","-y","-i",O+"video.mp4","-i",TRING,"-filter_complex",f"[1:a]adelay={dl}|{dl},apad,atrim=0:{G:.3f},aformat=channel_layouts=stereo[a]",
  "-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","160k","-movflags","+faststart","-shortest",W+"/outC3.mp4"],check=True)
print("done",G,"tring",ding)
