"""Engine edit Dr Ritta. python3 tools/ritta.py <WORK> <no video>  -> storyboard still (WORK/out/storyboard_v<n>.jpg)
WORK/dl: v1..v7.mov, v8.mov (overlay), fb1..5.png | WORK/w: v<n>.wav (16k), face<n>.json"""
import sys,json,os,re,subprocess,functools,wave
import numpy as np,math
from concurrent.futures import ProcessPoolExecutor
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+"/projects/dr-ritta")
from config import V,FB,DISC
from sfx import SFX
W,H=1080,1920
KAL=R+"/fonts/Kalam-Bold.ttf"; EMO=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",109)
fnt=functools.lru_cache(None)(lambda s:ImageFont.truetype(KAL,s))
D0=ImageDraw.Draw(Image.new("RGBA",(1,1)))
def emoji(ch,s):
    im=Image.new("RGBA",(150,150),(0,0,0,0)); ImageDraw.Draw(im).text((0,0),ch,font=EMO,embedded_color=True)
    im=im.crop(im.getbbox())
    if ch[0]=="\U0001F6AC": h=int(im.height*.72); q=im.crop((0,0,im.width,h)); w=Image.new("RGBA",q.size,(245,245,245,255)); w.putalpha(q.getchannel("A")); im.paste(w,(0,0))   # asap rokok cerah supaya nampak
    return im.resize((int(s*im.width/im.height),s),Image.LANCZOS)
@functools.lru_cache(None)
def text(t,sz,fill=(255,255,255)):
    """Kalam putih + bayang lembut, tanpa kotak. Pad 24px."""
    m=re.match(r"^(.*?)\s*([\U0001F000-\U0001FFFF\u2600-\u27BF]\uFE0F?)?$",t); s,em=m.group(1),m.group(2)
    f=fnt(sz); tw=int(D0.textlength(s,font=f)); e=emoji(em,int(sz*.82)) if em else None
    w=tw+48+(e.width+14 if e else 0); h=int(sz*1.5)+48; im=Image.new("RGBA",(w,h),(0,0,0,0))
    sh=Image.new("RGBA",(w,h),(0,0,0,0)); ImageDraw.Draw(sh).text((26,h//2+4),s,font=f,fill=(25,10,20,235),anchor="lm",stroke_width=4,stroke_fill=(25,10,20,235))
    if e: q=Image.new("RGBA",e.size,(25,10,20,255)); q.putalpha(e.getchannel("A")); [sh.alpha_composite(q,(24+tw+14+dx,(h-e.height)//2-2+dy)) for dx in(-3,0,3) for dy in(-2,1,4)]
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    ImageDraw.Draw(im).text((24,h//2),s,font=f,fill=fill,anchor="lm",stroke_width=2,stroke_fill=(60,35,50,255))
    if e: im.alpha_composite(e,(24+tw+14,(h-e.height)//2-2))
    return im
@functools.lru_cache(None)
def card(work,n,label,w=850):
    a,b,hl=FB[n]; im=Image.open(f"{work}/dl/fb{n}.png").convert("RGB").crop((14,a,1192,b))
    if n==4:  # petikan: buang bahagian ulser/gusi, tinggal "Nafas segar,gigi putih..."
        o=Image.new("RGB",(im.width,215),"white"); o.paste(im.crop((0,0,im.width,125)),(0,0)); d=ImageDraw.Draw(o)
        for k in range(3): d.ellipse((38+k*14,178,44+k*14,184),fill=(20,20,20))
        o.paste(im.crop((1000,345,1130,400)),(88,137)); o.paste(im.crop((32,398,870,460)),(212,130)); im=o
    av=(34,26,108,102); im.paste(im.crop(av).filter(ImageFilter.GaussianBlur(9)),av)   # blur gambar profil
    y=Image.new("RGB",im.size,"white"); d=ImageDraw.Draw(y)
    for x1,y1,x2,y2 in hl.get(label,hl.get(None)): d.rounded_rectangle((x1-20,y1,x2-8,y2),8,fill=(255,232,120))
    from PIL import ImageChops; im=ImageChops.multiply(im,y)
    pad=14; h=int(im.height*w/im.width); im=im.resize((w,h),Image.LANCZOS)
    c=Image.new("RGBA",(w+80,h+2*pad+80),(0,0,0,0)); s=Image.new("RGBA",c.size,(0,0,0,0)); box=(40,40,40+w,40+h+2*pad)
    ImageDraw.Draw(s).rounded_rectangle((box[0],box[1]+8,box[2],box[3]+8),28,fill=(0,0,0,110)); c.alpha_composite(s.filter(ImageFilter.GaussianBlur(12)))
    ImageDraw.Draw(c).rounded_rectangle(box,28,fill="white"); m=Image.new("L",c.size,0); ImageDraw.Draw(m).rounded_rectangle(box,28,fill=255)
    c.paste(im,(40,40+pad),m.crop((40,40+pad,40+w,40+pad+h))); return c
class Ed:
    def __init__(s,work,n):
        s.work,s.n,s.c=work,n,V[n]; s.face=json.load(open(f"{work}/w/face{n}.json")); s.keep=s.segments()
    def segments(s):
        x=np.frombuffer(wave.open(f"{s.work}/w/v{s.n}.wav").readframes(10**9),np.int16).astype(float)
        f=np.sqrt((x[:len(x)//320*320].reshape(-1,320)**2).mean(1)); db=20*np.log10(f+1); on=np.where(db>np.percentile(db,90)-22)[0]
        gaps=[(p*.02+.02,q*.02) for p,q in zip(on[:-1],on[1:]) if (q-p-1)*.02>.3]   # senyap >0.3s
        def snap(t):  # alih titik cut ke bahagian paling senyap (+-0.12s)
            c=[t+d/100 for d in range(-12,13)]; return min(c,key=lambda u:np.mean(x[int((u-.02)*16000):int((u+.02)*16000)]**2)*(1+abs(u-t)))
        cuts=[(snap(a),snap(b)) for a,b in s.c["cut"]]
        for a,b in gaps:   # delay -> tinggal ~0.18s
            a,b=a+.1,b-.08
            if b>s.c["start"] and a<s.c["end"]-.3 and not any(x<=a<=y for x,y in s.c.get("hold",[])) and b>a+.05: cuts.append((max(a,s.c["start"]),b))
        k=[];p=s.c["start"]
        for a,b in sorted(cuts):
            if a>p: k.append((p,a))
            p=max(p,b)
        k.append((p,s.c["end"])); q=lambda v:round(v*30)/30   # ikut grid frame
        return [(q(a),q(b)) for a,b in k if b-a>.1]
    def out(s,t):
        o=0
        for a,b in s.keep:
            if t<a: return o
            if t<=b: return o+t-a
            o+=b-a
        return o
    def src(s,o):
        for a,b in s.keep:
            if o<=b-a: return a+o
            o-=b-a
        return s.keep[-1][1]
    def dur(s): return sum(b-a for a,b in s.keep)
    @functools.lru_cache(None)
    def span(s,a,b):
        f=[x for x in s.face if a-.3<=x[0]<=b+.3 and x[3]<520]
        if not f: f=s.face
        q=lambda v,p:sorted(v)[min(len(v)-1,int(p*len(v)))]
        return q([x[1] for x in f],.05),q([x[1]+x[3] for x in f],.95),q([x[2] for x in f],.15)
    def mouth(s,t):
        f=min(s.face,key=lambda x:abs(x[0]-t)); near=[x for x in s.face if abs(x[0]-t)<.8 and x[3]<520] or [f]
        return np.mean([x[1]+x[3]/2 for x in near]),np.mean([x[2]+x[4]*.8 for x in near])
    def stink(s,im,t,u):
        """tona hijau + asap bau beralun + lalat"""
        k=min(1,u/.15)*min(1,max(0,(1.35-u)/.25)); im.alpha_composite(Image.new("RGBA",im.size,(95,150,40,int(46*k))))
        l,tp,z=s.view; mx,my=s.mouth(t); mx,my=(mx-l)*z,(my-tp)*z; L=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(L)
        for i,ox in enumerate((-330,-262,262,330)):
            ox*=z; n=26; h=230+30*(i%2); y0=my+110-90*u
            p=[(mx+ox+20*math.sin(j/n*9-u*9+i),y0-h*j/n) for j in range(n+1)]
            for j in range(n):
                a=int(235*k*math.sin(math.pi*(j+.5)/n)); d.line([p[j],p[j+1]],fill=(60,95,20,a),width=19); 
            for j in range(n):
                a=int(255*k*math.sin(math.pi*(j+.5)/n)); d.line([p[j],p[j+1]],fill=(166,214,72,a),width=11)
        im.alpha_composite(L)
        for i in range(3):
            g=emoji("\U0001FAB0",58).rotate(25*math.sin(u*14+i*2),expand=True); g.putalpha(g.getchannel("A").point(lambda v:int(v*k)))
            q=u*(3.1+.5*i)+i*2.1; im.alpha_composite(g,(int(min(W-90,max(5,mx+(-1 if i%2 else 1)*(330+75*math.cos(q))*z-30))),int(my-120+math.sin(q*1.7)*150)))
    def typing(s):
        """(masa raw mula, masa output mula, tempoh menaip)"""
        n=sum(map(len,s.c["title"])); return s.c["title_at"],s.out(s.c["title_at"]),n/max(18,n/1.5)
    def compose(s,t,base,over=None):
        """base/over: frame PIL pada masa raw t. Elemen fade masuk + naik sikit 0.25s, fade keluar 0.15s."""
        c=s.c; o=s.out(t); X=c.get("X",[]); x0=next((x for x in X if 0<=o-s.out(x[0])<1.35),None); u=o-s.out(x0[0]) if x0 else 0
        im=over or base
        if not over:
            z=1;dx=dy=0
            if c.get("Z"):
                for (a,p),(b,q) in zip(c["Z"],c["Z"][1:]):
                    if a<=t<b: w=(t-a)/(b-a); z=p+(q-p)*w*w*(3-2*w)
            if x0: z*=1+.05*max(0,1-u/1.2); g=max(0,1-u/.45); dx=22*g*math.sin(u*70); dy=14*g*math.cos(u*57)
            if z>1.001 or dx or dy:
                z=max(z,1.045); cx,cy=s.mouth(t); cy-=60; w,h=W/z,H/z; l=min(max(0,cx-cx/z+dx),W-w); tp=min(max(0,cy-cy/z+dy),H-h)
                im=im.resize((W,H),Image.BICUBIC,box=(l,tp,l+w,tp+h)); s.view=(l,tp,z)
            else: s.view=(0,0,1)
        im=im.convert("RGBA")
        if x0 and not over: s.stink(im,t,u)
        def paste(x,px,py,a,b):
            i=min(1,(o-s.out(a)+1/30)/.25); k=min(i,max(0,(s.out(b)-o)/.15)); 
            if k<1:
                x=x.copy(); x.putalpha(x.getchannel("A").point(lambda v:int(v*k)))
            px=int(px);py=int(py+26*(1-i)**2)
            im.alpha_composite(x,(max(0,px),py),(max(0,-px),0))
        def put(x,cx,y,a,b): paste(x,max(0,min(W-x.width,cx-x.width/2)),y-x.height/2,a,b)
        inB=[b for b in c["B"] if b[0]<=t<b[1]]
        if inB:
            b=inB[0]
            if t>=b[4]: put(text(b[3],60),540,430,b[4],b[1]+1)
        else:
            t0,o0,td=s.typing(); e=c["title_end"]
            if t0<=t<e:
                _,_,top=s.span(t0,e); ls=c["title"]; y=max(320,min(410,top-118))-80*(len(ls)-1)
                n=int((o-o0)/td*sum(map(len,ls)))+1; k=min(1,max(0,(s.out(e)-o)/.15))
                for l,z in zip(ls,[74 if len(ls[0])<20 else 66 if len(ls[0])<25 else 58,58]):
                    full=text(l,z); part=l[:max(0,n)]; n-=len(l)
                    if part.strip():
                        x=text(part,z)
                        if k<1: x=x.copy(); x.putalpha(x.getchannel("A").point(lambda v:int(v*k)))
                        im.alpha_composite(x,((W-full.width)//2,int(y-full.height/2)))
                    y+=80
            for tx,a,b in c["T"]:
                if a<=t<b: _,_,top=s.span(a,b); put(text(tx,54),540,max(280,min(430,top-135)),a,b)
            for items,e in c["L"]:
                if items[0][1]<=t<e:
                    x1,x2,top=s.span(items[0][1],e); w=max(text(i[0],46).width for i in items)-48
                    sz=46; m=max(x1-75-30,W-30-(x2+75))        # ruang tepi muka (termasuk tudung)
                    if w>m: sz=max(36,int(46*m/w)); w=max(text(i[0],sz).width for i in items)-48
                    left=x1-75-w-30; right=W-30-(x2+75)-w
                    x=min(x2+75,W-30-w) if right>=left or right>=0 else 30
                    y=max(520,min(640,top+60))
                    for k,(tx,a) in enumerate(items):
                        if t>=a: paste(text(tx,sz),x-24,y+k*78-58,a,e)
        for a,b,n,l in c["F"]:
            if a<=t<b:
                k=card(s.work,n,l); y=1450-k.height+40; paste(k,(W-k.width)//2-20,y,a,b); put(text(l,50),520,y+2,a,b)
        for a,b in c["D"]:
            if a<=t<b: put(text(DISC,32),520,1490,a,b)
        for a,b,fn,l in c.get("I",[]):   # gambar pop-up
            if a<=t<b:
                g=photo(s.work,fn); q=min(1,(o-s.out(a)+1/30)/.45); k=1-math.exp(-6*q)*math.cos(11*q) if q<1 else 1; g=g.resize((max(2,int(g.width*k)),max(2,int(g.height*k))),Image.BICUBIC) if abs(k-1)>.003 else g
                e=max(0,min(1,(s.out(b)-o)/.15)); g=g if e==1 else Image.merge("RGBA",(*g.split()[:3],g.getchannel("A").point(lambda v:int(v*e))))
                im.alpha_composite(g,(max(0,(W-g.width)//2),max(0,1240-g.height//2)),(max(0,(g.width-W)//2),0)); put(text(l,58),540,905,a,b); put(text("*Gambar hiasan",30),540,1560,a,b)
        for a,b,tx,z in c.get("P",[]):
            if a<=t<b: s.boing(im,text(tx,z),540,300,o-s.out(a),s.out(b)-o,.6)
        if x0: s.boing(im,text(x0[1],84,(214,244,120)),540,300,u,1.35-u,1)
        return im.convert("RGB")
    def boing(s,im,x,cx,cy,u,left,pw):
        """teks melantun macam spring"""
        g=math.exp(-5*u)*math.cos(u*24)*pw; sx,sy=max(.05,1-.75*g),max(.05,1+.55*g-1.3*max(0,.08-u)/.08*pw); f=min(1,(u+1/30)/.08)*min(1,max(0,left/.15))
        x=x.resize((int(x.width*sx),int(x.height*sy)),Image.BICUBIC).rotate(7*pw*math.exp(-3*u)*math.sin(u*20),Image.BICUBIC,expand=True)
        if f<1: x.putalpha(x.getchannel("A").point(lambda v:int(v*f)))
        px,py=int(cx-x.width/2),int(cy-x.height/2); im.alpha_composite(x,(max(0,px),max(0,py)),(max(0,-px),max(0,-py)))
@functools.lru_cache(None)
def photo(work,fn,w=940):
    im=Image.open(f"{work}/dl/{fn}").convert("RGB"); h=int(im.height*w/im.width); im=im.resize((w,h),Image.LANCZOS); m=Image.new("L",(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),34,fill=255)
    c=Image.new("RGBA",(w+60,h+60),(0,0,0,0)); ImageDraw.Draw(c).rounded_rectangle((24,30,w+36,h+42),38,fill=(0,0,0,120)); c=c.filter(ImageFilter.GaussianBlur(9)); ImageDraw.Draw(c).rounded_rectangle((22,22,w+38,h+38),42,fill="white"); c.paste(im,(30,30),m); return c
def frame(p,t):
    r=subprocess.run(["ffmpeg","-v","error","-ss",f"{t:.3f}","-i",p,"-frames:v","1","-vf","scale=1080:1920","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    return Image.frombytes("RGB",(W,H),r)
def shots(e):
    c=e.c; _,o0,td=e.typing(); k=[(e.src(o0+td*.55),"Tajuk ditaip"),(e.src(o0+td+.25),"TRINGG")]
    ok=lambda t:min((max(a+.05,min(b-.05,t)) for a,b in e.keep),key=lambda v:abs(v-t))
    k+=[(e.src(e.out(x[0])+.32),"Efek bau+BOING") for x in c.get("X",[])]+[(min(a+.4,b-.1),"Lakonan") for a,b,_,_ in c.get("P",[])]+[((a+b)/2,"Gambar") for a,b,_,_ in c.get("I",[])]
    k+=[(x-.15,"List penuh") for _,x in c["L"]]+[((a+b)/2,"Caption") for _,a,b in c["T"]]+[(max((b[0]+b[1])/2,b[4]+.3),"Overlay") for b in c["B"]]+[((a+b)/2,"Feedback+DINGG") for a,b,_,_ in c["F"]]
    return sorted((ok(t),l) for t,l in k)
def main(work,n):
    e=Ed(work,n); os.makedirs(work+"/out/f",exist_ok=True); S=shots(e); cols=5; tw,th=432,768; rows=-(-len(S)//cols)
    sh=Image.new("RGB",(cols*(tw+12)+12,rows*(th+64)+84),(250,244,248)); d=ImageDraw.Draw(sh)
    mm=lambda x:f"{int(x//60)}:{x%60:04.1f}"
    d.text((16,16),f"Video {n}  |  {mm(e.raw if hasattr(e,'raw') else float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'{work}/dl/v{n}.mov'],capture_output=True,text=True).stdout))} -> {mm(e.dur())} selepas cut",font=fnt(40),fill=(90,40,70))
    for i,(t,l) in enumerate(S):
        ov=[b for b in e.c["B"] if b[0]<=t<b[1]]; f=frame(f"{work}/dl/v{n}.mov",t); o=frame(f"{work}/dl/v8.mov",ov[0][2]+e.out(t)-e.out(ov[0][0])) if ov else None
        g=e.compose(t,f,o); g.save(f"{work}/out/f/v{n}_{i:02d}.jpg",quality=90)
        x,y=12+(i%cols)*(tw+12),76+(i//cols)*(th+64); sh.paste(g.resize((tw,th),Image.LANCZOS),(x,y)); d.text((x+4,y+th+6),f"{mm(e.out(t))}  {l}",font=fnt(30),fill=(90,40,70))
        bad=[1 for a,b in e.keep if a<=t<=b]
        if not bad: print("AMARAN: shot dalam bahagian dipotong",n,t,l)
    sh.save(f"{work}/out/storyboard_v{n}.jpg",quality=90); print(n,round(e.dur(),1),[(round(a,1),round(b,1)) for a,b in e.keep])
def tring(sr):
    t=np.arange(int(1.55*sr))/sr
    return sum(a*np.sin(2*np.pi*f*t) for f,a in((2093,.041),(3136,.0185),(4186,.0125),(5274,.006)))*np.exp(-3.1*t)*np.minimum(1,t/.004)*np.minimum(1,(1.55-t)/.05)
def audio(e,p):
    sr=48000; r=subprocess.run(["ffmpeg","-v","error","-i",f"{e.work}/dl/v{e.n}.mov","-map","0:a:0","-ac","2","-ar",str(sr),"-f","f32le","-"],capture_output=True).stdout
    x=np.frombuffer(r,np.float32).reshape(-1,2).astype(float); y=[]
    for a,b in e.keep:
        n=round((b-a)*sr); g=x[round(a*sr):round(a*sr)+n].copy(); g=np.pad(g,((0,n-len(g)),(0,0))); f=np.linspace(0,1,480)[:,None]; g[:480]*=f; g[-480:]*=f[::-1]; y.append(g)
    y=np.concatenate(y); fr=np.sqrt((y[:len(y)//4800*4800].reshape(-1,9600)**2).mean(1)); v=np.sqrt((fr[fr>np.median(fr)*.4]**2).mean()); y*=.155/v   # paras suara sama video Sakura
    y=np.where(abs(y)>.8,np.sign(y)*(.8+.18*np.tanh((abs(y)-.8)/.18)),y)
    _,o0,td=e.typing(); q=tring(sr)*2.1
    for o in [o0+td]+[e.out(f[0]) for f in e.c["F"]]:
        i=round(o*sr); m=min(len(q),len(y)-i); y[i:i+m]+=q[:m,None]
    for t,nm,g in [(x[0],x[2],.42) for x in e.c.get("X",[])]+list(e.c.get("S",[]))+[(x[0],"pop",.3) for x in e.c.get("I",[])]:
        q=SFX[nm](sr)*g; i=round(e.out(t)*sr); m=min(len(q),len(y)-i); y[i:i+m]+=q[:m,None]
    w=wave.open(p,"wb"); w.setparams((2,2,sr,0,"NONE","")); w.writeframes((np.clip(y,-.99,.99)*32767).astype("<i2").tobytes()); w.close()
def reader(p,vf,pre=()):
    return subprocess.Popen(["ffmpeg","-v","error",*pre,"-i",p,"-an","-vf",vf+",scale=1080:1920:in_color_matrix=bt709","-fps_mode","passthrough","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE,bufsize=W*H*3*2)
def rd(q): b=q.stdout.read(W*H*3); return Image.frombytes("RGB",(W,H),b) if len(b)==W*H*3 else None
def part(a):
    """render frame output f0..f1 ke fail sementara"""
    work,n,f0,f1,small,p=a; e=Ed(work,n); R3=lambda v:round(v*30); fr=[i for x,y in e.keep for i in range(R3(x),R3(y))][f0:f1]
    v="scale=540:960," if small else ""; q=["-preset","veryfast","-crf","26"] if small else ["-preset","medium","-crf","22","-maxrate","3600k","-bufsize","7200k"]
    enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-vf",v+"scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-c:v","libx264",*q,"-threads","1","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",p],stdin=subprocess.PIPE)
    base=ov=cur=last=None;pi=None
    for i in fr:
        t=i/30+1e-4
        if pi is None or i!=pi+1:
            if base: base.kill()
            base=reader(f"{work}/dl/v{n}.mov","fps=30",("-ss",f"{i/30:.4f}"))
        pi=i; f=rd(base) or last; last=f; B=next((x for x in e.c["B"] if x[0]<=t<x[1]),None); g=None
        if B is not cur:
            if ov: ov.kill()
            cur=B; ov=reader(f"{work}/dl/v8.mov","fps=30",("-ss",f"{B[2]+max(0,e.out(t)-e.out(B[0])):.3f}")) if B else None
        if B: g=rd(ov)
        im=e.compose(t,f,g)
        if small: im=im.convert("RGBA"); im.alpha_composite(text("MOCKUP",40),(30,1780)); im=im.convert("RGB")
        enc.stdin.write(im.tobytes())
    enc.stdin.close(); enc.wait(); [q.kill() for q in(base,ov) if q]; return enc.returncode
def render(work,n,small=False,jobs=4):
    e=Ed(work,n); audio(e,f"{work}/out/a{n}.wav"); N=sum(round(b*30)-round(a*30) for a,b in e.keep); tag=("mock" if small else "full")+str(n)
    A=[(work,n,N*i//jobs,N*(i+1)//jobs,small,f"{work}/out/{tag}_{i}.mp4") for i in range(jobs)]
    with ProcessPoolExecutor(jobs) as ex: rc=list(ex.map(part,A))
    open(f"{work}/out/{tag}.txt","w").writelines(f"file '{a[5]}'\n" for a in A); out=f"{work}/out/"+(f"MOCKUP_V{n}.mp4" if small else f"DrRitta_V{n}.mp4")
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",f"{work}/out/{tag}.txt","-i",f"{work}/out/a{n}.wav","-c:v","copy","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",out],check=True)
    [os.remove(a[5]) for a in A]; print(n,"siap",N,round(N/30,2),os.path.getsize(out)/1e6,"MB",rc,flush=True)
if __name__=="__main__":
    m=sys.argv[3] if len(sys.argv)>3 else ""
    render(sys.argv[1],int(sys.argv[2]),m=="mockup") if m in("render","mockup") else main(sys.argv[1],int(sys.argv[2]))
