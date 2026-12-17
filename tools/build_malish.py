import subprocess,sys,os,math,json
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W=sys.argv[1]; FONT=sys.argv[2]; MODE=sys.argv[3]  # full | preview | stills
O=W+"/b/"; os.makedirs(O,exist_ok=True)
FPS=30
EMO=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",109)
_fc={}
def font(sz,w=800):
    k=(sz,w)
    if k not in _fc:
        f=ImageFont.truetype(FONT,sz); f.set_variation_by_axes([max(a['minimum'],min(a['maximum'],w)) for a in f.get_variation_axes()]); _fc[k]=f
    return _fc[k]
_ec={}
def emoji(ch,size):
    if (ch,size) not in _ec:
        im=Image.new("RGBA",(160,160)); ImageDraw.Draw(im).text((0,0),ch,font=EMO,embedded_color=True)
        im=im.crop(im.getbbox()); _ec[(ch,size)]=im.resize((size,int(size*im.height/im.width)),Image.LANCZOS)
    return _ec[(ch,size)]
D=ImageDraw.Draw(Image.new("RGBA",(1,1)))
def clamp(x): return max(0.,min(1.,x))
def back(x):  # easeOutBack
    x=clamp(x); c=1.9; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def outc(x): x=clamp(x); return 1-(1-x)**3
def paste(canvas,im,cx,cy,scale=1.,alpha=1.,rot=0):
    if alpha<=0 or scale<=0.01: return
    if rot: im=im.rotate(rot,resample=Image.BICUBIC,expand=True)
    if abs(scale-1)>1e-3: im=im.resize((max(1,int(im.width*scale)),max(1,int(im.height*scale))),Image.BICUBIC)
    if alpha<1: a=im.getchannel("A").point(lambda v:int(v*alpha)); im=im.copy(); im.putalpha(a)
    canvas.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2)))
# ---- elemen ----
def cap_img(txt,sz=54):
    f=font(sz); tw=D.textlength(txt,font=f); h=int(sz*1.6)
    im=Image.new("RGBA",(int(tw)+40,h)); ImageDraw.Draw(im).text((20,h/2),txt,font=f,fill="white",anchor="lm",stroke_width=5,stroke_fill=(25,25,25)); return im
def dots_img(n=3):
    im=Image.new("RGBA",(80,24)); d=ImageDraw.Draw(im)
    for i in range(n): cx=18+i*22; d.ellipse((cx-6,6,cx+6,18),fill="white",outline=(30,30,30),width=2)
    return im
def pill(txt,em,sz=50):
    f=font(sz,700); tw=D.textlength(txt,font=f); es=int(sz*0.95); h=int(sz*1.6); w=int(tw)+(es+16 if em else 0)+64
    im=Image.new("RGBA",(w+20,h+24)); sh=Image.new("RGBA",im.size)
    ImageDraw.Draw(sh).rounded_rectangle((10,14,10+w,14+h),radius=h//2,fill=(0,0,0,70)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    d=ImageDraw.Draw(im); d.rounded_rectangle((10,10,10+w,10+h),radius=h//2,fill=(255,255,255,250))
    d.text((42,10+h/2+2),txt,font=f,fill=(35,30,30),anchor="lm")
    if em: e=emoji(em,es); im.alpha_composite(e,(int(42+tw+16),10+(h-e.height)//2))
    return im
def title_img(txt,sz=96,cursor=False):
    f=font(sz,800); full=D.textlength(txt+"|",font=f); h=int(sz*1.7); w=int(D.textlength(TITLE,font=f))+120
    im=Image.new("RGBA",(w,h)); sh=Image.new("RGBA",(w,h)); x0=(w-D.textlength(TITLE,font=f))/2
    ImageDraw.Draw(sh).text((x0+3,h/2+6),txt,font=f,fill=(0,0,0,190),anchor="lm"); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    d=ImageDraw.Draw(im); d.text((x0,h/2),txt,font=f,fill="white",anchor="lm",stroke_width=2,stroke_fill=(60,60,60))
    if cursor: cx=x0+D.textlength(txt,font=f)+6; d.rectangle((cx,h/2-sz*0.45,cx+7,h/2+sz*0.45),fill="white")
    return im
TITLE="Malish Bottle Washer"
# ---- animasi per jenis ----
def anim_caption(c,t,txt,em,y=360):
    dt=t-0.1
    paste(c,dots_img(),540,y-46,scale=back(dt/0.3),alpha=clamp(dt/0.15))
    ci=cap_img(txt); e=emoji(em,52) if em else None
    tot=ci.width+(e.width+10 if e else 0)
    s=back((dt-0.08)/0.35); a=clamp((dt-0.08)/0.2)
    paste(c,ci,540-tot/2+ci.width/2,y+20*(1-outc((dt-0.08)/0.3)),scale=0.7+0.3*s,alpha=a)
    if e:
        de=dt-0.35; wig=8*math.sin(de*14)*math.exp(-max(0,de)*2.5) if de>0 else 0
        paste(c,e,540+tot/2-e.width/2,y,scale=back(de/0.35),alpha=clamp(de/0.15),rot=wig)
def anim_pills(c,t,items,y0=340,gap=100):
    for k,(txt,em,st) in enumerate(items):
        dt=t-st; p=pill(txt,em)
        x=540-260*(1-outc(dt/0.35)); paste(c,p,x,y0+k*gap,scale=0.85+0.15*back(dt/0.35),alpha=clamp(dt/0.2))
def anim_title(c,t):
    st=0.25; per=0.065; n=int(clamp((t-st)/(per*len(TITLE)))*len(TITLE)) if t>st else 0
    done=st+per*len(TITLE); blink=(int(t*3)%2==0) or t<done
    im=title_img(TITLE[:n],cursor=blink and t<done+0.6)
    pulse=1+0.08*math.sin(math.pi*clamp((t-done)/0.3)) if t>done else 1
    paste(c,im,540,330,scale=pulse)
    if t>done:  # kilauan kecil masa "tringgg"
        for k,(dx,dy) in enumerate([(-400,-70),(410,-60),(380,70)]):
            dd=t-done-k*0.05; 
            if 0<dd<0.9: paste(c,emoji("✨",60),540+dx,330+dy,scale=back(dd/0.3)*(1-clamp((dd-0.5)/0.4)),alpha=1-clamp((dd-0.6)/0.3))
    return done
def anim_card(c,t):
    f=font(92,800); txt="Few moments later"
    im=Image.new("RGBA",(1080,200)); d=ImageDraw.Draw(im); d.text((540,100),txt,font=f,fill=(255,214,64),anchor="mm",stroke_width=8,stroke_fill=(30,20,10))
    paste(c,im,540,880-60*(1-outc(t/0.4)),scale=0.6+0.4*back(t/0.45),alpha=clamp(t/0.2))
    nd=min(3,int(max(0,t-0.5)/0.25)+1) if t>0.5 else 0
    if nd: paste(c,dots_img(nd),540-(3-nd)*11,1010,scale=2.2)
    if t>0.3:
        dd=t-0.3; paste(c,emoji("⏳",120),540,640,scale=back(dd/0.4),alpha=clamp(dd/0.2),rot=20*math.sin(dd*6))
SC=[
 dict(src="0919",a=0.0,b=3.5,kind="title"),
 dict(src="0918",a=1.0,b=4.0,cap=("Botol & part pump bertimbun","😩")),
 dict(src="0918",a=9.0,b=12.0,cap=("Nasib ada ni","🤍")),
 dict(src="0918",a=25.0,b=28.0,cap=("Angkat rak atas dulu",None)),
 dict(src="0918",a=35.0,b=38.0,cap=("Botol susun kat bawah",None)),
 dict(src="0918",a=47.0,b=50.0,cap=("Pump cup pun muat","👌")),
 dict(src="0918",a=96.0,b=99.0,cap=("Benda kecik letak atas",None)),
 dict(src="0918",a=135.0,b=138.0,cap=("Masukkan 1 tablet detergent",None)),
 dict(src="0918",a=156.0,b=159.0,cap=("Tutup & tekan start",None)),
 dict(src="0919",a=21.5,b=24.5,pills=[("Wash Rapid · 19 min","⚡",0.15),("Wash Normal · 29 min","🫧",0.9)]),
 dict(src="0919",a=15.0,b=18.0,pills=[("Drying · 60 min","🌬️",0.15),("Sterile · 10 min","✅",0.9)]),
 dict(src="0919",a=24.5,b=26.5,kind="card"),
 dict(src="0922",a=1.0,b=4.0,cap=("Siap!","✨")),
 dict(src="0922",a=7.0,b=10.0,cap=("Tengok hasil dia","👀")),
 dict(src="0922",a=31.0,b=34.0,cap=("Part pump pun sama",None)),
 dict(src="0922",a=53.0,b=56.0,cap=("Berbaloi ke tak?","🤔")),
]
def overlay_frame(s,t):
    c=Image.new("RGBA",(1080,1920)); r=None
    if s.get("kind")=="title": r=anim_title(c,t)
    elif s.get("kind")=="card": anim_card(c,t)
    elif "pills" in s: anim_pills(c,t,s["pills"])
    else: anim_caption(c,t,*s["cap"])
    return c,r
pick=list(range(len(SC))) if MODE!="preview" else [0,8,9,10,11,12]
RES=(1080,1920) if MODE=="full" else (540,960)
start=0; ding=[]; parts=[]
for i in pick:
    s=SC[i]; d=s["b"]-s["a"]; N=int(round(d*FPS))
    if MODE=="stills":
        tt=d*0.7 if "pills" not in s else 2.5
        fn=O+f"st{i:02d}.png"
        subprocess.run(["ffmpeg","-v","error","-y","-ss",str(s["a"]+tt),"-i",W+f"/raw/{s['src']}.mov","-frames:v","1","-vf","scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"+(",gblur=sigma=18,eq=brightness=-0.12" if s.get("kind")=="card" else ""),fn],check=True)
        fr=Image.open(fn).convert("RGBA"); ov,_=overlay_frame(s,tt if s.get("kind")!="title" else 3.0); fr.alpha_composite(ov); fr.convert("RGB").save(O+f"st{i:02d}.jpg",quality=88); continue
    fd=O+f"ov{i:02d}/"; os.makedirs(fd,exist_ok=True)
    for k in range(N):
        ov,r=overlay_frame(s,k/FPS)
        if RES!=(1080,1920): ov=ov.resize(RES,Image.BILINEAR)
        ov.save(fd+f"{k:04d}.png",compress_level=1)
    if s.get("kind")=="title": ding.append(start+r)
    vf=(f"scale=1620:2880:force_original_aspect_ratio=increase,crop=1620:2880,"
        f"zoompan=z='1+0.07*on/{N}':d=1:x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':s={RES[0]}x{RES[1]}:fps={FPS}")
    if s.get("kind")=="card": vf+=",gblur=sigma=%d,eq=brightness=-0.12"%(18 if RES[0]==1080 else 9)
    out=O+f"seg{i:02d}.mp4"
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(s["a"]),"-t",f"{d:.3f}","-i",W+f"/raw/{s['src']}.mov","-framerate",str(FPS),"-i",fd+"%04d.png",
        "-filter_complex",f"[0:v]{vf},setsar=1[bg];[bg][1:v]overlay=0:0:eof_action=pass,format=yuv420p[v]","-map","[v]","-an","-frames:v",str(N),
        "-c:v","libx264","-preset","medium","-crf","20","-r",str(FPS),out],check=True)
    parts.append(out); start+=N/FPS; print("seg",i,d,flush=True)
if MODE=="stills":
    th=[Image.open(O+f"st{i:02d}.jpg").resize((270,480)) for i in pick]; t=0
    for i,im in zip(pick,th):
        d=SC[i]["b"]-SC[i]["a"]; dr=ImageDraw.Draw(im); dr.rectangle((0,450,270,480),fill=(0,0,0)); dr.text((6,455),f"#{i+1}  {t:.1f}-{t+d:.1f}s",font=font(20,700),fill=(255,214,64)); t+=d
    cols=6; rows=(len(th)+cols-1)//cols; G=Image.new("RGB",(cols*280+10,rows*490+10),(240,240,240))
    for k,im in enumerate(th): G.paste(im,(10+(k%cols)*280,10+(k//cols)*490))
    G.save(W+"/storyboard_v2.jpg",quality=88); print("total",t); sys.exit()
open(O+"list.txt","w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",O+"list.txt","-c","copy",O+"video.mp4"],check=True)
# bunyi tringggg (sintesis sendiri: loceng 2 nada)
import numpy as np,wave as _w
sr=44100; L=2.6; tt=np.arange(int(sr*L))/sr; sig=np.zeros_like(tt)
notes=[1568,1976,2349,2637,3136,3951,4699,5274]   # naik macam taburan magic
for k,f in enumerate(notes):
    t0=k*0.055; m=tt>=t0; x=tt[m]-t0; amp=0.55*(0.85**k)
    env=np.minimum(1,x/0.012)*np.exp(-x*2.6)
    vib=1+0.003*np.sin(2*np.pi*6*x)
    sig[m]+=amp*env*(np.sin(2*np.pi*f*vib*x)+0.18*np.sin(2*np.pi*2*f*x)*np.exp(-x*6))
dry=sig.copy()
for d,g in [(0.07,0.35),(0.13,0.25),(0.21,0.18),(0.33,0.12),(0.47,0.08)]:   # gema lembut
    n=int(d*sr); sig[n:]+=g*dry[:-n]
k=np.ones(4)/4; sig=np.convolve(sig,k,mode="same")   # lembutkan bucu tinggi
sig*=np.minimum(1,(L-tt)/0.4); sig=sig/np.abs(sig).max()*0.38
st=np.int16(np.stack([sig,sig],1)*32767); fw=_w.open(O+"ding.wav","wb"); fw.setnchannels(2); fw.setsampwidth(2); fw.setframerate(sr); fw.writeframes(st.tobytes()); fw.close()
tot=start; dl=int(ding[0]*1000) if ding else 0
subprocess.run(["ffmpeg","-v","error","-y","-i",O+"video.mp4","-i",O+"ding.wav","-filter_complex",f"[1:a]adelay={dl}|{dl},apad,atrim=0:{tot:.3f},aformat=channel_layouts=stereo[a]",
  "-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","160k","-movflags","+faststart",W+f"/out_{MODE}.mp4"],check=True)
print("done",tot)
