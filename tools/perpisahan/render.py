import subprocess, os, math, random, sys
sys.path.insert(0, "/tmp/claude-0/s/673961345388/scratchpad")
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
import mock as M  # guna semula fungsi still (title, polaroid, popbg, dll.)
B=M.B; R=B+"raw/main/"; T=B+"seg/"; os.makedirs(T,exist_ok=True)
W,H,FPS=1080,1920,30
VOL=0.22  # bunyi asal diperlahankan
ENC=["-c:v","libx264","-preset","medium","-crf","16","-pix_fmt","yuv420p","-r","30","-c:a","aac","-b:a","160k","-ar","48000","-ac","2"]
GRADE=("eq=saturation=0.92:contrast=0.95:brightness=0.012,"
       "colorbalance=rs=0.04:bs=-0.04:rm=0.03:bm=-0.03,"
       "split[g1][g2];[g2]gblur=sigma=16[g3];[g1][g3]blend=all_mode=screen:all_opacity=0.14,vignette=PI/5")
def run(c): print(" ".join(c[:6]),"..."); subprocess.run(c,check=True)

def clip(name,src,ss,dur_src,speed,mode="cover",interp=False,extra="",wash=False,overlays=(),zoom=1.0,fgscale=1.4,cropsrc=None):
    out_d=dur_src/speed
    if os.path.exists(T+name+".mp4") and name not in os.environ.get("REDO","").split(","): return out_d
    pre=f"crop={cropsrc}," if cropsrc else ""
    mi="minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:vsbmc=1," if interp else ""
    sp=f"{pre}{mi}setpts=PTS/{speed},fps=30,"
    if mode=="cover":
        v=f"[0:v]{sp}scale={int(W*zoom)}:{int(H*zoom)}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1[vb];"
    else:
        v=(f"[0:v]{sp}split[s1][s2];[s1]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},gblur=sigma=40,eq=brightness=-0.12[bg];"
           f"[s2]scale={int(W*fgscale)}:-2,crop='min(iw,{W})':ih[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1[vb];")
    v+=f"[vb]{GRADE}"
    if wash: v+=",colorlevels=romin=0.55:gomin=0.53:bomin=0.5"
    v+=extra+"[v0]"
    ins=["-ss",str(ss),"-t",str(dur_src),"-i",src]; last="v0"
    for i,(png,y,t0) in enumerate(overlays):
        ins+=["-loop","1","-t",str(out_d),"-i",png]
        v+=f";[{i+1}:v]format=rgba,fade=in:st={t0}:d=0.5:alpha=1[o{i}];[{last}][o{i}]overlay=(W-w)/2:{y}:format=auto[v{i+1}]"; last=f"v{i+1}"
    a=f"[0:a:0]atempo={speed},volume={VOL},afade=in:d=0.3,afade=out:st={out_d-0.4}:d=0.4[a]" if speed>=0.5 else None
    run(["ffmpeg","-v","error","-y",*ins,"-filter_complex",v+";"+a,"-map",f"[{last}]","-map","[a]","-t",f"{out_d:.3f}",*ENC,T+name+".mp4"])
    return out_d

def ease(t):  # ease-out dengan sedikit 'pop'
    t=max(0,min(1,t)); c=1.4; return 1+(c+1)*(t-1)**3+c*(t-1)**2
def photos(name,items,bgpath,dur,starts,head=None,big_last=False,anim=0.55):
    if os.path.exists(T+name+".mp4") and name not in os.environ.get("REDO","").split(","): return dur
    bg=M.popbg(bgpath)
    cards=[]
    for i,(p,arah,cx,cy,rot) in enumerate(items):
        mw,mh=(960,720) if (big_last and i==len(items)-1) else (600,700)
        cards.append(M.polaroid(p,mw,mh,rot))
    random.seed(len(name)); sp=[(random.randint(0,W),random.randint(0,H),random.choice([2,3,4,5]),random.random()*6.28) for _ in range(34)]
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-",
        "-f","lavfi","-t",str(dur),"-i","anullsrc=r=48000:cl=stereo","-shortest",*ENC,T+name+".mp4"],stdin=subprocess.PIPE)
    N=int(dur*FPS)
    for n in range(N):
        t=n/FPS; z=1+0.04*t/dur
        f=bg.resize((int(W*z),int(H*z))).crop((int(W*(z-1)/2),int(H*(z-1)/2),int(W*(z-1)/2)+W,int(H*(z-1)/2)+H))
        lay=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
        for (x,y,r,ph) in sp:
            a=int(110+100*math.sin(ph+t*2.2)); yy=(y-t*18)%H; d.ellipse((x-r,yy-r,x+r,yy+r),fill=(255,240,200,max(0,a)))
        f.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.4)))
        for i,(pp,arah,cx,cy,rot) in enumerate(items):
            if t<starts[i]: continue
            e=ease((t-starts[i])/anim); c=cards[i]
            off={"kiri":(-1000,0),"kanan":(1000,0),"atas":(0,-1300),"bawah":(0,1300)}[arah]
            x=int(cx-c.width/2+off[0]*(1-e)); y=int(cy+170-c.height/2+off[1]*(1-e))
            f.alpha_composite(c,(x,y))
        if head is not None:
            a=min(1,t/0.5); h=head.copy(); h.putalpha(h.split()[3].point(lambda v:int(v*a))); f.alpha_composite(h,((W-h.width)//2,90))
        p.stdin.write(f.convert("RGB").tobytes())
    p.stdin.close(); p.wait(); return dur

def png(img,n): img.save(T+n+".png"); return T+n+".png"

segs=[]  # (fail, durasi, transisi ke segmen ini)
X=0.4
segs.append(("s1",photos("s1",M.FW,B+"raw/fw/8e21.jpg",5.6,[0.25,1.25,2.25,3.25],M.title("First week of school",78,"🎒")),None))
segs.append(("s2",clip("s2",R+"v3f7a.mp4",1.5,3.6,0.6,interp=True),"fade"))
segs.append(("s3",clip("s3",R+"v3f7a.mp4",8.4,1.9,0.6,interp=True,wash=True,overlays=[(png(M.title("Dan hari ni...",84),"t_dan"),860,0.3)]),"fadewhite"))
segs.append(("s4",clip("s4",R+"v43d9.mp4",2.0,4.2,0.75,mode="blur",interp=True,fgscale=1.45),"fadewhite"))
segs.append(("s5",clip("s5",R+"IMG_8003.MOV",0.6,2.5,0.5,zoom=1.05),"fade"))
segs.append(("s6",clip("s6",R+"IMG_7986.MOV",3.5,1.8,0.5,zoom=1.05),"fade"))
h2=M.title("Kenangan kita",76,"🤍")
for wv in range(3):
    it=M.MAIN[wv*4:wv*4+4]
    segs.append((f"s7{wv}",photos(f"s7{wv}",it,it[0][0],4.3,[0.2,1.1,2.0,2.9],h2 if wv==0 else None,big_last=(wv==2)),"fadewhite" if wv==0 else "fade"))
segs.append(("s8",clip("s8",R+"screenrec.mp4",0.0,4.6,0.65,interp=True),"fadewhite"))
segs.append(("s8b",clip("s8b",R+"screenrec.mp4",4.95,3.0,0.8,mode="blur",fgscale=1.0,cropsrc="1140:1609:62:247"),"fade"))
endt=[(png(M.title("Terima kasih cikgu",84,"🤍"),"t_tk"),300,1.0),(png(M.title("& kawan-kawan",64,None,700),"t_kk"),440,1.6),
      (png(M.title("Little Caliph Kotasas",66),"t_lc"),1440,2.4),(png(M.title("4 Years · 2026",54,None,700),"t_yr"),1560,2.8)]
segs.append(("s9",clip("s9",R+"IMG_7981.MOV",1.0,6.3,0.7,mode="blur",fgscale=1.4,overlays=endt),"fade"))

# cantum dengan xfade
ins=[];fc=[];off=0;lv="0:v";la="0:a"
for i,(n,d,tr) in enumerate(segs):
    ins+=["-i",T+n+".mp4"]
    if i==0: off=d; continue
    dd=0.6 if tr=="fadewhite" else X; off-=dd
    fc.append(f"[{lv}][{i}:v]xfade=transition={tr}:duration={dd}:offset={off:.3f}[xv{i}]")
    fc.append(f"[{la}][{i}:a]acrossfade=d={dd}[xa{i}]")
    lv,la=f"xv{i}",f"xa{i}"; off+=d
total=off
fc.append(f"[{lv}]fade=out:st={total-1.3:.3f}:d=1.3[vf]"); fc.append(f"[{la}]afade=out:st={total-1.5:.3f}:d=1.5[af]")
out="/home/user/video-claude-wani/Little_Caliph_Perpisahan_v1.mp4"
run(["ffmpeg","-v","error","-y",*ins,"-filter_complex",";".join(fc),"-map","[vf]","-map","[af]",
     "-c:v","libx264","-preset","slow","-crf","22","-pix_fmt","yuv420p","-r","30","-c:a","aac","-b:a","160k","-movflags","+faststart",out])
print("TOTAL",total)
