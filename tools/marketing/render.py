import sys,os,subprocess,re,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from edl import EDL,CAP
from multiprocessing import Pool
cv2.setNumThreads(1)
B=os.environ.get("BASE","."); W,H,FPS=1080,1920,30
FONT=os.environ.get("FONT","/home/user/video-claude-wani/fonts/Baloo2.ttf")
SEG=[];f0=0
for c,a,d,x in EDL: n=round(d*FPS); SEG.append((c,a,n,x,f0)); f0+=n
TOTAL=f0
EMO=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",109)
def font(s,w=800): f=ImageFont.truetype(FONT,s); f.set_variation_by_axes([w]); return f
def emoji(ch,s):
    im=Image.new("RGBA",(160,160)); ImageDraw.Draw(im).text((5,5),ch,font=EMO,embedded_color=True); im=im.crop(im.getbbox()); return im.resize((s,int(s*im.height/im.width)),Image.LANCZOS)
YEL=(255,214,64); D=ImageDraw.Draw(Image.new("RGBA",(1,1)))
def caption(t,sz=74):
    m=re.match(r"^(.*?)(?:\s([^\w\s!?.,*&/-]+))?$",t); body,em=m.group(1),m.group(2)
    f=font(sz); parts=[(p,i%2) for i,p in enumerate(body.split("*")) if p]
    ws=[D.textlength(p,font=f) for p,_ in parts]; es=int(sz*1.05); w=int(sum(ws)+(es+16 if em else 0))+60
    if w>1000: return caption(t,sz-4)
    im=Image.new("RGBA",(w,140)); sh=Image.new("RGBA",(w,140)); 
    for tgt in (sh,im):
        d=ImageDraw.Draw(tgt); x=30
        for (p,k),pw in zip(parts,ws):
            if tgt is sh: d.text((x,76),p,font=f,fill=(0,0,0,170),stroke_width=8,stroke_fill=(0,0,0,170),anchor="lm")
            else: d.text((x,70),p,font=f,fill=YEL if k else "white",stroke_width=7,stroke_fill=(20,20,20),anchor="lm")
            x+=pw
        if tgt is sh: sh=sh.filter(ImageFilter.GaussianBlur(7))
    out=sh; out.alpha_composite(im)
    if em: e=emoji(em,es); out.alpha_composite(e,(int(x+16),(140-e.height)//2-4))
    return out
# ---- tajuk menaip ----
def mtitle():
    im=Image.new("RGBA",(W,560)); sh=Image.new("RGBA",(W,560))
    def line(y,parts,s):
        f=font(s); x=(W-sum(D.textlength(p,font=f) for p,_ in parts))/2
        for p,c in parts:
            ImageDraw.Draw(sh).text((x+2,y+5),p,font=f,fill=(0,0,0,215),stroke_width=7,stroke_fill=(0,0,0,215),anchor="lm")
            ImageDraw.Draw(im).text((x,y),p,font=f,fill=c,anchor="lm"); x+=D.textlength(p,font=f)
    line(330,[("PETROSAINS KLCC","white")],88); line(418,[("Tiket serendah ","white"),("RM13",YEL),(" sahaja","white")],56)
    sh=sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(im); return sh
def fit(t,mx,cap):
    s=cap
    while D.textlength(t,font=font(s))>mx: s-=4
    return s
OPEN=[("VLOG KAMI KE",112,"white",300),("PETROSAINS",fit("PETROSAINS",960,210),YEL,455),("KLCC",fit("KLCC",960,210),"white",630)]
CLOSE=[("JUMPA DI",112,"white",330),("VLOG",200,YEL,480),("SETERUSNYA",fit("SETERUSNYA",940,170),"white",640)]
def typed(lines,n,cur):
    im=Image.new("RGBA",(W,960)); sh=Image.new("RGBA",(W,960)); left=n
    for t,s,c,y in lines:
        k=min(left,len(t)); left-=k
        if k==0 and left<=0 and not (n==0 and y==lines[0][3]): break
        f=font(s); x=(W-D.textlength(t,font=f))/2; p=t[:k]
        ImageDraw.Draw(sh).text((x+4,y+8),p,font=f,fill=(0,0,0,200),stroke_width=10,stroke_fill=(0,0,0,200),anchor="lm")
        ImageDraw.Draw(im).text((x,y),p,font=f,fill=c,stroke_width=9,stroke_fill=(20,20,20),anchor="lm")
        if cur and left==0:
            cx=x+D.textlength(p,font=f)+12; ImageDraw.Draw(im).rectangle((cx,y-s*.36,cx+10,y+s*.30),fill=YEL)
        if left<=0: break
    sh=sh.filter(ImageFilter.GaussianBlur(9)); sh.alpha_composite(im); return sh
def times(lines,t0,step):   # masa setiap huruf (frame)
    t=t0;o=[]
    for l in lines:
        for ch in l[0]: o.append(round(t)); t+=step
        t+=2
    return o
T_OPEN=times(OPEN,2,2.7); CS=SEG[-1][4]; T_CLOSE=times(CLOSE,CS+10,2.7)
def blend(fr,im,x,y,al=1.0,cache={}):
    k=id(im)
    if k not in cache: a=np.asarray(im).astype(np.float32); cache[k]=(im,a[...,2::-1]*a[...,3:]/255,a[...,3:]/255)
    _,rgb,a=cache[k]; h,w=a.shape[:2]; roi=fr[y:y+h,x:x+w]
    roi[:]=np.clip(roi*(1-a*al)+rgb*al,0,255).astype(np.uint8)
CAPS=[(SEG[a][4],SEG[b][4]+SEG[b][2],t) for a,b,t in CAP]
def aff(fr,z,tx=0):
    M=np.float32([[z,0,W/2*(1-z)+tx],[0,z,H/2*(1-z)]]); return cv2.warpAffine(fr,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def fx(fr,i,k):
    n=SEG[i][2]; x=SEG[i][3]; nx=SEG[i+1][3] if i+1<len(SEG) else "end"; r=n-1-k; L=5
    if x=="whip" and k<L:
        p=(1-(k+1)/(L+1))**2; fr=aff(fr,1,W*p*.9); b=int(150*p)|1; fr=cv2.blur(fr,(max(b,1),1))
    if x=="zoom" and k<7: fr=aff(fr,1+.35*(1-k/7)**2)
    if x=="cut" and i>0 and k<6: fr=aff(fr,1+.06*(1-k/6)**2)
    if x=="flash" and k<9: fr=cv2.addWeighted(fr,1-(1-k/9)**1.5,np.full_like(fr,255),(1-k/9)**1.5,0)
    if nx=="whip" and r<L:
        p=(1-(r+1)/(L+1))**2; fr=aff(fr,1,-W*p*.9); fr=cv2.blur(fr,(int(150*p)|1,1))
    if nx=="zoom" and r<L: p=1-(r+1)/(L+1); fr=aff(fr,1+.4*p*p)
    if nx=="flash" and r<4: p=1-(r+1)/5; fr=cv2.addWeighted(fr,1-p*.8,np.full_like(fr,255),p*.8,0)
    if nx=="end" and r<14: fr=(fr*((r+1)/15)).astype(np.uint8)
    return fr
def out(i): return f"{B}/work/segm2/{i:02d}.mp4"
X264=["-c:v","libx264","-preset","medium","-crf","20","-profile:v","high","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-color_range","tv","-video_track_timescale","15360"]
def seg(i,still=None):
    c,a,n,x,f0=SEG[i]
    d=subprocess.Popen(["ffmpeg","-v","error","-threads","1","-ss",f"{a:.3f}","-i",f"{B}/dl/raw/IMG_{c}.MOV","-vf",f"fps=30,scale={W}:{H}:flags=lanczos,eq=contrast=1.04:saturation=1.08:gamma=1.03,tpad=stop_mode=clone:stop_duration=1,scale=in_range=tv:out_range=pc:in_color_matrix=bt709,format=bgr24","-frames:v",str(n),"-f","rawvideo","-"],stdout=subprocess.PIPE)
    if still is None: e=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","30","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv","-threads","2",*X264,out(i)],stdin=subprocess.PIPE)
    ims={}
    for k in range(n):
        b=d.stdout.read(W*H*3)
        if len(b)<W*H*3: raise RuntimeError(f"seg {i} pendek {k}/{n}")
        if still is not None and k!=still: continue
        fr=fx(np.frombuffer(b,np.uint8).reshape(H,W,3).copy(),i,k); f=f0+k
        if i==0:
            if 'T' not in ims: ims['T']=mtitle()
            q=min(1,(f+1)/8); blend(fr,ims['T'],0,int(24*(1-q)**2),q*min(1,(n-k)/6))
        for s,e_,t in CAPS:
            if s<=f<e_:
                if t not in ims: ims[t]=caption(t)
                im=ims[t]; q=min(1,(f-s+1)/7); o=min(1,(e_-f)/4); blend(fr,im,(W-im.width)//2,1400-70+int(28*(1-q)**2),q*o)
        if still is not None: d.kill(); return fr
        e.stdin.write(fr.tobytes())
    e.stdin.close(); d.wait(); assert e.wait()==0; return i
if __name__=="__main__":
    os.makedirs(f"{B}/work/segm2",exist_ok=True)
    if sys.argv[1]=="still":
        def st(j):pass
        ids=[int(v) for v in sys.argv[2].split(",")]
        with Pool(4) as p: fs=p.starmap(seg,[(i,int(SEG[i][2]*.6)) for i in ids])
        C=7; R=math.ceil(len(ids)/C); S=np.zeros((R*480,C*270,3),np.uint8)
        for q,fr in enumerate(fs): S[q//C*480:q//C*480+480,q%C*270:q%C*270+270]=cv2.resize(fr,(270,480),interpolation=cv2.INTER_AREA)
        cv2.imwrite(sys.argv[3],S)
    else:
        with Pool(4) as p:
            for r in p.imap_unordered(seg,sorted([int(v) for v in sys.argv[2].split(',')] if len(sys.argv)>2 else range(len(SEG)),key=lambda i:-SEG[i][2])): print(r,flush=True)
