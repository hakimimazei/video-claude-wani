# Malish v-B: gaya "step-by-step mom hack" (hook masalah, step bernombor, kad spec, sebelum/lepas, flash putih)
import subprocess,sys,os,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W=sys.argv[1]; FONT=sys.argv[2]; TRING=sys.argv[3]; MODE=sys.argv[4] if len(sys.argv)>4 else "full"
O=W+"/b2/"; os.makedirs(O,exist_ok=True); FPS=30
PINK=(255,122,162); YEL=(255,214,64)
EMO=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",109)
_fc={}
def font(sz,w=800):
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
_cache={}
def cached(key,fn):
    if key not in _cache: _cache[key]=fn()
    return _cache[key]
def shadow_text(txt,sz,em=None,color="white"):
    f=font(sz,800); tw=D.textlength(txt,font=f); es=int(sz*0.95); h=int(sz*1.7); w=int(tw)+60+(es+16 if em else 0)
    im=Image.new("RGBA",(w,h)); sh=Image.new("RGBA",(w,h))
    ImageDraw.Draw(sh).text((30+3,h/2+6),txt,font=f,fill=(0,0,0,190),anchor="lm"); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(im).text((30,h/2),txt,font=f,fill=color,anchor="lm")
    if em: e=emoji(em,es); im.alpha_composite(e,(int(30+tw+16),(h-e.height)//2))
    return im
def pill(txt,em=None,sz=50,fill=(255,255,255,250),tc=(35,30,30)):
    f=font(sz,700); tw=D.textlength(txt,font=f); es=int(sz*0.95); h=int(sz*1.6); w=int(tw)+(es+16 if em else 0)+64
    im=Image.new("RGBA",(w+20,h+24)); sh=Image.new("RGBA",im.size)
    ImageDraw.Draw(sh).rounded_rectangle((10,14,10+w,14+h),radius=h//2,fill=(0,0,0,70)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    d=ImageDraw.Draw(im); d.rounded_rectangle((10,10,10+w,10+h),radius=h//2,fill=fill)
    d.text((42,10+h/2+2),txt,font=f,fill=tc,anchor="lm")
    if em: e=emoji(em,es); im.alpha_composite(e,(int(42+tw+16),10+(h-e.height)//2))
    return im
def badge(n,r=58):
    im=Image.new("RGBA",(2*r+24,2*r+24)); sh=Image.new("RGBA",im.size)
    ImageDraw.Draw(sh).ellipse((12,16,12+2*r,16+2*r),fill=(0,0,0,80)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    d=ImageDraw.Draw(im); d.ellipse((12,12,12+2*r,12+2*r),fill=PINK,outline="white",width=6)
    d.text((12+r,12+r+3),str(n),font=font(72,800),fill="white",anchor="mm"); return im
def flower(r=16):
    im=Image.new("RGBA",(4*r,4*r)); d=ImageDraw.Draw(im); c=2*r
    for k in range(5):
        a=k*2*math.pi/5; x=c+r*0.9*math.cos(a); y=c+r*0.9*math.sin(a); d.ellipse((x-r*0.75,y-r*0.75,x+r*0.75,y+r*0.75),fill=(255,170,196))
    d.ellipse((c-r*0.5,c-r*0.5,c+r*0.5,c+r*0.5),fill=YEL); return im
TITLE="Malish Bottle Washer"
def title_img(txt,sz=96,cursor=False):
    f=font(sz,800); h=int(sz*1.7); full=D.textlength(TITLE,font=f); w=int(full)+120; x0=(w-full)/2
    im=Image.new("RGBA",(w,h)); sh=Image.new("RGBA",(w,h))
    ImageDraw.Draw(sh).text((x0+3,h/2+6),txt,font=f,fill=(0,0,0,190),anchor="lm"); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    d=ImageDraw.Draw(im); d.text((x0,h/2),txt,font=f,fill="white",anchor="lm",stroke_width=2,stroke_fill=(60,60,60))
    if cursor: cx=x0+D.textlength(txt,font=f)+6; d.rectangle((cx,h/2-sz*0.45,cx+7,h/2+sz*0.45),fill="white")
    return im
# ---------- animasi ----------
def a_hook(c,t,txt,em):
    l1,l2=txt
    for k,(line,e) in enumerate([(l1,None),(l2,em)]):
        im=cached(("hook",line),lambda:shadow_text(line,84,e)); dt=t-k*0.25
        paste(c,im,540,320+k*110,scale=0.5+0.5*back(dt/0.4),alpha=clamp(dt/0.15),rot=-6*(1-outc(dt/0.4)))
def a_title(c,t):
    st=0.2; per=0.06; n=int(clamp((t-st)/(per*len(TITLE)))*len(TITLE)) if t>st else 0; done=st+per*len(TITLE)
    im=title_img(TITLE[:n],cursor=(t<done) or (int(t*3)%2==0 and t<done+0.6))
    paste(c,im,540,330,scale=1+0.08*math.sin(math.pi*clamp((t-done)/0.3)) if t>done else 1)
    for k,(dx,dy) in enumerate([(-400,-70),(410,-60),(380,70)]):
        dd=t-done-k*0.05
        if 0<dd<0.9: paste(c,emoji("✨",60),540+dx,330+dy,scale=back(dd/0.3)*(1-clamp((dd-0.5)/0.4)),alpha=1-clamp((dd-0.6)/0.3))
    dd=t-done-0.35
    if dd>0: paste(c,cached("jom",lambda:pill("Jom tengok cara guna","👇",44)),540,450+16*(1-outc(dd/0.3)),scale=0.85+0.15*back(dd/0.35),alpha=clamp(dd/0.2))
    return done
def a_step(c,t,n,txt,em=None):
    b=cached(("b",n),lambda:badge(n)); p=cached(("p",txt),lambda:pill(txt,em,52))
    tot=b.width-10+p.width; x0=540-tot/2
    st=cached("steplbl",lambda:shadow_text("STEP %d"%n,40,color=YEL)) if False else cached(("stl",n),lambda:shadow_text("STEP %d"%n,50,color=YEL))
    paste(c,b,x0+b.width/2,360,scale=back(t/0.35),alpha=clamp(t/0.12),rot=25*(1-outc(t/0.35)))
    dt=t-0.15; paste(c,p,x0+b.width-10+p.width/2-120*(1-outc(dt/0.35)),360,alpha=clamp(dt/0.2))
    dt2=t-0.3; paste(c,st,x0+b.width-10+st.width/2+4,282,alpha=clamp(dt2/0.2))
def spec_card():
    rows=[("⚡","Wash Rapid","19 min"),("🫧","Wash Normal","29 min"),("🌬️","Drying","60 min"),("✅","Sterile","10 min")]
    Wc,Hr=760,104; H=150+Hr*4+30
    base=Image.new("RGBA",(Wc+40,H+40)); sh=Image.new("RGBA",base.size)
    ImageDraw.Draw(sh).rounded_rectangle((20,28,20+Wc,28+H),radius=44,fill=(0,0,0,80)); base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d=ImageDraw.Draw(base); d.rounded_rectangle((20,20,20+Wc,20+H),radius=44,fill=(255,255,255,246))
    d.text((20+Wc/2,20+78),"Mode & masa",font=font(60,800),fill=(35,30,30),anchor="mm")
    e=emoji("⏱️",54); tw=D.textlength("Mode & masa",font=font(60,800)); base.alpha_composite(e,(int(20+Wc/2+tw/2+14),20+78-e.height//2))
    fl=flower(); base.alpha_composite(fl,(0,0)); base.alpha_composite(flower(12),(Wc-10,H-20)); base.alpha_composite(flower(10),(Wc-50,H+2))
    R=[]
    for k,(em,a,b) in enumerate(rows):
        r=Image.new("RGBA",(Wc-80,Hr-16)); dr=ImageDraw.Draw(r); dr.rounded_rectangle((0,0,Wc-80,Hr-16),radius=26,fill=(255,236,242))
        ee=emoji(em,52); r.alpha_composite(ee,(24,(Hr-16-ee.height)//2))
        dr.text((100,(Hr-16)/2+2),a,font=font(48,700),fill=(35,30,30),anchor="lm")
        dr.text((Wc-80-28,(Hr-16)/2+2),b,font=font(50,800),fill=(230,70,120),anchor="rm"); R.append(r)
    return base,R,150
def a_spec(c,t):
    base,R,top=cached("spec",spec_card)
    cy=760; paste(c,base,540,cy+40*(1-outc(t/0.4)),scale=0.8+0.2*back(t/0.4),alpha=clamp(t/0.2))
    for k,r in enumerate(R):
        dt=t-0.45-k*0.55
        y=cy-base.height/2+20+top+k*104+44
        paste(c,r,540-90*(1-outc(dt/0.3)),y,alpha=clamp(dt/0.2))
def a_cap(c,t,txt,em=None):
    im=cached(("cap",txt),lambda:shadow_text(txt,70,em))
    paste(c,im,540,360+24*(1-outc(t/0.3)),scale=0.7+0.3*back(t/0.35),alpha=clamp(t/0.2))
def a_split(c,t):
    a=clamp(t/0.3); ImageDraw.Draw(c).rectangle((537,0,543,int(1920*outc(t/0.4))),fill=(255,255,255,int(255*a)))
    for k,(txt,em,x) in enumerate([("Sebelum","😩",270),("Lepas","✨",810)]):
        dt=t-0.15-k*0.5; p=cached(("sp",txt),lambda:pill(txt,em,46)); paste(c,p,x,560,scale=back(dt/0.35),alpha=clamp(dt/0.2))
    dt=t-1.2
    for k,(line,e) in enumerate([("Team basuh tangan",None),("ke mesin?","👇")]):
        q=cached(("q",line),lambda:shadow_text(line,66,e)); d2=dt-k*0.2
        paste(c,q,540,300+k*95+24*(1-outc(d2/0.3)),scale=0.7+0.3*back(d2/0.35),alpha=clamp(d2/0.2))
SC=[
 dict(src="0918",a=0.3,b=3.2,fx=("hook",("Penat basuh botol","hari-hari?"),"😮‍💨")),
 dict(src="0919",a=3.0,b=6.5,fx=("title",)),
 dict(src="0918",a=35.0,b=38.0,fx=("step",1,"Botol letak bawah"),flash=True),
 dict(src="0918",a=60.5,b=63.5,fx=("step",2,"Flange & pump cup")),
 dict(src="0918",a=103.8,b=106.8,fx=("step",3,"Ring & puting atas")),
 dict(src="0918",a=135.0,b=138.0,fx=("step",4,"1 tablet detergent")),
 dict(src="0918",a=156.0,b=159.0,fx=("step",5,"Tutup & tekan start")),
 dict(src="0918",a=164.0,b=168.0,fx=("spec",),flash=True),
 dict(src="0922",a=1.0,b=4.0,fx=("cap","Siap!","✨"),flash=True),
 dict(src="0922",a=6.0,b=8.6,fx=("cap","Tengok hasil dia","👀")),
 dict(src="0922",a=32.4,b=35.4,fx=("cap","Part pump pun sama","🤍")),
 dict(src=("0918","0922"),a=(0.6,54.0),b=4.0,fx=("split",),flash=True),
]
def dur(s): return s["b"] if s["fx"][0]=="split" else s["b"]-s["a"]
def overlay(i,s,t,d):
    c=Image.new("RGBA",(1080,1920)); fx=s["fx"]; r=None
    if fx[0]=="hook": a_hook(c,t,fx[1],fx[2])
    elif fx[0]=="title": r=a_title(c,t)
    elif fx[0]=="step": a_step(c,t,fx[1],fx[2])
    elif fx[0]=="spec": a_spec(c,t)
    elif fx[0]=="cap": a_cap(c,t,fx[1],fx[2])
    elif fx[0]=="split": a_split(c,t)
    wa=0
    if s.get("flash"): wa=max(wa,1-outc(t/0.35))
    if i+1<len(SC) and SC[i+1].get("flash"): wa=max(wa,clamp((t-(d-0.12))/0.12))
    if wa>0: c.alpha_composite(Image.new("RGBA",(1080,1920),(255,255,255,int(255*wa))))
    return c,r
def zoom(N):  # punch-in: 1.12 -> 1.0 dalam 0.4s, lepas tu zoom perlahan 3%
    return f"zoompan=z='if(lt(on,12),1.12-0.12*(1-pow(1-on/12,3)),1+0.03*(on-12)/{N})':d=1:x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':s=1080x1920:fps={FPS}"
start=0; ding=0; parts=[]
idx=range(len(SC)) if MODE=="full" else [int(x) for x in MODE.split(",")]
for i in idx:
    s=SC[i]; d=dur(s); N=int(round(d*FPS)); fd=O+f"ov{i:02d}/"; os.makedirs(fd,exist_ok=True)
    for k in range(N):
        ov,r=overlay(i,s,k/FPS,d); ov.save(fd+f"{k:04d}.png",compress_level=1)
        if r and k==0: ding=start+r
    out=O+f"seg{i:02d}.mp4"
    if s["fx"][0]=="split":
        (s1,s2),(a1,a2)=s["src"],s["a"]
        cmd=["ffmpeg","-v","error","-y","-ss",str(a1),"-t",f"{d}","-i",W+f"/raw/{s1}.mov","-ss",str(a2),"-t",f"{d}","-i",W+f"/raw/{s2}.mov","-framerate",str(FPS),"-i",fd+"%04d.png",
          "-filter_complex",f"[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=540:1920,fps={FPS},setsar=1[l];[1:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=540:1920,fps={FPS},setsar=1[r];[l][r]hstack[bg];[bg][2:v]overlay=0:0:eof_action=pass,format=yuv420p[v]"]
    else:
        cmd=["ffmpeg","-v","error","-y","-ss",str(s["a"]),"-t",f"{d:.3f}","-i",W+f"/raw/{s['src']}.mov","-framerate",str(FPS),"-i",fd+"%04d.png",
          "-filter_complex",f"[0:v]scale=1620:2880:force_original_aspect_ratio=increase,crop=1620:2880,{zoom(N)},setsar=1[bg];[bg][1:v]overlay=0:0:eof_action=pass,format=yuv420p[v]"]
    subprocess.run(cmd+["-map","[v]","-an","-frames:v",str(N),"-c:v","libx264","-preset","medium","-crf","20","-r",str(FPS),out],check=True)
    parts.append(out); start+=N/FPS; print("seg",i,d,flush=True)
open(O+"list.txt","w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",O+"list.txt","-c","copy",O+"video.mp4"],check=True)
dl=int(ding*1000)
subprocess.run(["ffmpeg","-v","error","-y","-i",O+"video.mp4","-i",TRING,"-filter_complex",f"[1:a]adelay={dl}|{dl},apad,atrim=0:{start:.3f},aformat=channel_layouts=stereo[a]",
  "-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","160k","-movflags","+faststart",W+f"/outB_{MODE.replace(',','_')}.mp4"],check=True)
print("done",start,"tring at",ding)
