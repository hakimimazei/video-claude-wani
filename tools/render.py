import sys,os,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw
TOOLS,SRC,OUTV,DUMP=sys.argv[1],sys.argv[2],sys.argv[3],(sys.argv[4] if len(sys.argv)>4 else None)
sys.path.insert(0,TOOLS); import grade
src=open(f'{TOOLS}/mock.py').read(); exec(src[:src.index('def L(n)')].replace('D=sys.argv[1]',''))
FPS=30; W4,H4=2160,3840; OW,OH=1080,1920
GP=dict(grade.P,contrast=-5,fade=2,saturation=10)
# ---- timeline: (src_start, n_out_frames, speed)
SEGS=[(1.0,28,1.5),(2.40,527,1.0),(35.30,371,1.0),(48.6833,212,1.0)]
plan=[];o0=0
for s0,n,sp in SEGS:
    for k in range(n): plan.append((s0+k*sp/FPS, s0))
NF=len(plan)
def o(t):  # src time -> out time
    acc=0
    for s0,n,sp in SEGS:
        if s0<=t<=s0+n*sp/FPS: return acc+(t-s0)/sp
        acc+=n/FPS
    raise ValueError(t)
# ---- camera
def ease(x): x=min(max(x,0),1); return 1-(1-x)**3
def punch(t,t0,base,peak,settle,t_end):
    if t<t0: return base
    if t<t0+0.22: return base+(peak-base)*ease((t-t0)/0.22)
    return peak+(settle-peak)*min((t-t0-0.22)/max(t_end-t0-0.22,1e-3),1)
def lin(t,a,b,za,zb): return za+(zb-za)*min(max((t-a)/(b-a),0),1)
def cam(t):
    if t<2.40: return ('z',(1080,1700),1.18+(1.0-1.18)*ease((t-1.0)/1.4))
    if t<6.45: return ('z',(1016,1552),lin(t,2.4,6.45,1.0,1.06))
    if t<9.0:  return ('z',(1016,1552),punch(t,6.45,1.06,1.16,1.10,9.0))
    if t<12.2: return ('z',(1016,1552),lin(t,9.0,12.2,1.10,1.04))
    if t<14.4: return ('z',(1016,1552),punch(t,12.2,1.04,1.14,1.08,14.4))
    if t<20.0:
        cx=lin(t,14.4,19.97,1320,1420); cy=2055; s=lin(t,14.4,19.97,1.0,1.05); w=1300/s; h=w*16/9
        return ('r',(cx-w/2,cy-h/2,w,h))
    if t<39.0: return ('z',(840,1560),lin(t,35.3,39.0,1.02,1.08))
    if t<42.1:
        s=lin(t,39.0,42.1,1.0,1.06); w=1200/s; h=w*16/9; cx,cy=1560,2366
        return ('r',(cx-w/2,cy-h/2,w,h))
    if t<44.75: return ('z',(840,1560),lin(t,42.1,44.75,1.0,1.05))
    if t<48.0: return ('z',(840,1560),punch(t,44.75,1.05,1.15,1.08,47.67))
    return ('z',(840,1560),lin(t,48.68,55.75,1.0,1.07))
def frame_from(img4,t):
    m,a,*r=cam(t)
    if m=='z':
        z=r[0]; (ax,ay)=a; w,h=W4/z,H4/z; x0,y0=ax*(1-1/z),ay*(1-1/z)
    else: x0,y0,w,h=a
    x0=min(max(x0,0),W4-w); y0=min(max(y0,0),H4-h)
    M=np.float32([[OW/w,0,-x0*OW/w],[0,OH/h,-y0*OH/h]])
    return cv2.warpAffine(img4,M,(OW,OH),flags=cv2.INTER_AREA if w>OW*1.2 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
# white fades (out time of cut, half-width)
CUTS=[o(14.4),o(39.0)]
def white(ot):
    a=0
    for c in CUTS: a=max(a,1-abs(ot-c)/0.3)
    return max(a,0)
# ---- overlays
def layer(): return Image.new('RGBA',(OW,OH),(0,0,0,0))
HY=330
EL=[]  # (img RGBA, t_in, t_out, kind)
def add(img,a,b,kind='pop'): EL.append((np.array(img),a,b,kind))
l=layer();headline(l,'Eufy S1 Pro',HY,'🤍',78);shadow_text(l,(540,HY+100),'wearable pump + charging case',F(40,'SemiBold'));add(l,0.05,o(3.75))
l=layer();headline(l,'Tengah cari pump best?',HY,'👀',62);add(l,o(3.85),o(6.35))
l=layer();headline(l,'Try Eufy S1 Pro',HY,'✨',64);add(l,o(6.45),o(8.95))
# benefit box: background + lines separately
BX,BY,BWID=590,330,470
def boxbg(img,n):
    lh=58;h=lh*n+44+56
    sh=Image.new('RGBA',img.size,(0,0,0,0));ImageDraw.Draw(sh).rounded_rectangle((BX+4,BY+8,BX+BWID+4,BY+h+8),28,fill=(0,0,0,70));img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d=ImageDraw.Draw(img);d.rounded_rectangle((BX,BY,BX+BWID,BY+h),28,fill=(255,255,255,245))
    d.text((BX+26,BY+22),'Eufy S1 Pro',font=F(42),fill=(230,90,140));img.alpha_composite(emoji('🌸',60),(BX+BWID-44,BY-26))
l=layer();boxbg(l,4);add(l,o(9.0),o(14.3))
for i,(txt,ts) in enumerate([('Charging case',9.15),('Apps control',10.6),('Wearable',11.5),('Hospital grade suction',12.2)]):
    l=layer();yy=BY+22+58+i*58;l.alpha_composite(emoji('✅',36),(BX+24,yy+6));ImageDraw.Draw(l).text((BX+70,yy),txt,font=F(35,'SemiBold'),fill=(25,25,25));add(l,o(ts),o(14.3),'slide')
l=layer();headline(l,'Set je, auto run ikut custom',HY,'📱',56);add(l,o(15.9),o(19.95))
l=layer();headline(l,'Dah lama survey pump?',HY,'👀',62);add(l,o(35.4),o(38.95))
l=layer();headline(l,'+ Bottle Washer',HY,'🍼',66);add(l,o(39.25),o(42.05))
l=layer();pill(l,'Harga combo kasih sayang',HY,em='💗');add(l,o(43.5),o(47.66))
l=layer();disc(l,'*Harga & promo ikut live, tertakluk stok');add(l,o(43.5),o(47.66),'fade')
l=layer();headline(l,'Combo S1 Pro + Bottle Washer',HY,None,54);add(l,o(49.4),o(52.75))
T_CAL=o(52.86)
l=layer();cal(l,300);add(l,T_CAL,NF/FPS+1)
for e in EL:   # bbox for scaling
    pass
BB=[]
for im,a,b,k in EL:
    ys,xs=np.where(im[...,3]>0); BB.append((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
def back(x):  # easeOutBack
    c1=1.70158;c3=c1+1; return 1+c3*(x-1)**3+c1*(x-1)**2
def composite(fr,ot):
    base=fr.astype(np.float32)
    for (im,a,b,k),(x0,y0,x1,y1) in zip(EL,BB):
        if not(a<=ot<b): continue
        p=(ot-a); al=min(p/0.12,1)*min((b-ot)/0.15,1)
        crop=im[y0:y1,x0:x1]; X0,Y0=x0,y0
        if k=='pop' and p<0.3:
            s=0.7+0.3*back(min(p/0.3,1)); w=max(int((x1-x0)*s),1);h=max(int((y1-y0)*s),1)
            crop=cv2.resize(crop,(w,h),interpolation=cv2.INTER_LINEAR); X0=int((x0+x1)/2-w/2);Y0=int((y0+y1)/2-h/2)
        if k=='slide' and p<0.25: X0=int(x0+30*(1-ease(p/0.25)))
        h,w=crop.shape[:2]; X0c,Y0c=max(X0,0),max(Y0,0); X1c,Y1c=min(X0+w,OW),min(Y0+h,OH)
        c=crop[Y0c-Y0:Y1c-Y0,X0c-X0:X1c-X0].astype(np.float32)
        A=(c[...,3:4]/255)*al; rgb=c[...,2::-1]  # RGBA->BGR
        base[Y0c:Y1c,X0c:X1c]=base[Y0c:Y1c,X0c:X1c]*(1-A)+rgb*A
    wa=white(ot)
    if wa>0: base=base*(1-wa)+255*wa
    return np.clip(base+0.5,0,255).astype(np.uint8)
# ---- run
need={}
for i,(t,_) in enumerate(plan): need.setdefault(int(round(t*FPS)),[]).append(i)
last=max(need)
dec=subprocess.Popen(['ffmpeg','-v','error','-i',SRC,'-frames:v',str(last+1),'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE,bufsize=W4*H4*3)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{OW}x{OH}','-r','30','-i','-',
  '-c:v','libx264','-preset','slow','-crf','17','-maxrate','6M','-bufsize','12M','-pix_fmt','yuv420p','-profile:v','high','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',OUTV],stdin=subprocess.PIPE)
import multiprocessing as mp
def work(job):
    fr,use,ot=job
    g,_=grade.process(fr,GP,fc=use) if use else grade.process(fr,GP,do_beauty=False)
    return composite(g,ot)
pool=mp.get_context('fork').Pool(3)
miss=0;ema=None;done=0;batch=[]
def flush():
    global done,batch
    for b,out in zip(batch,pool.map(work,[b[1:] for b in batch])):
        i=b[0]
        enc.stdin.write(out.tobytes()); done+=1
        if DUMP and i%30==0: cv2.imwrite(f'{DUMP}/f_{i:04d}.jpg',cv2.resize(out,(360,640)))
    batch=[]
for idx in range(last+1):
    buf=dec.stdout.read(W4*H4*3)
    if idx not in need: continue
    img4=np.frombuffer(buf,np.uint8).reshape(H4,W4,3)
    for i in need[idx]:
        t=plan[i][0]; ot=i/FPS
        fr=frame_from(img4,t)
        f=grade.faces(fr)
        if f:
            r=np.array(max(f,key=lambda r:r[2]),np.float32); ema=r if ema is None or abs(r[2]-ema[2])>ema[2]*0.4 else ema*0.6+r*0.4; miss=0
        else: miss+=1
        use=[tuple(int(v) for v in ema)] if (ema is not None and miss<12) else []
        batch.append((i,fr,use,ot))
        if len(batch)>=12: flush()
    if idx%150==0: print('src',idx,'out',done,flush=True)
flush(); pool.close()
dec.stdout.close();dec.wait();enc.stdin.close();enc.wait()
print('frames',done,'of',NF,'bell_at',T_CAL)
open(OUTV+'.bell','w').write(str(T_CAL))
