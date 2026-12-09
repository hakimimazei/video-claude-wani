import sys,subprocess,numpy as np,cv2,multiprocessing as mp
from PIL import Image,ImageDraw,ImageFilter
K,RAW,OUTV,DUMP=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4]
sys.path.insert(0,K); import grade
src=open(f'{K}/mock.py').read(); exec(src[:src.index('def L(n)')].replace('D=sys.argv[1]',''))
FPS=30;OW,OH=2160,3840;SC=2;GP=grade.FINAL;HY=330;YEL=(255,196,0)
TALK=f'{RAW}/IMG_0750.MOV';BOT=f'{RAW}/IMG_0751.mov';PUMP=f'{RAW}/IMG_0755.MOV'
# audio/talking timeline: (src_start, src_end)
AUD=[(4.48,10.26),(13.46,20.64),(36.28,37.80),(76.72,93.02),(105.60,110.60)]
def talk_src(t):
    acc=0
    for a,b in AUD:
        if t<acc+(b-a)+1e-6: return a+(t-acc)
        acc+=b-a
    return AUD[-1][1]
DUR=sum(b-a for a,b in AUD); NF=int(round(DUR*FPS))
# overlays: (out_in, out_out, file, src_start, speed)
OV=[(0.0,2.0,PUMP,18.0,1.0),(4.70,5.78,BOT,8.2,1.0),(10.0,12.96,TALK,21.0,4.0),(18.0,21.6,BOT,0.0,1.0),(21.6,24.6,BOT,11.6,1.0),(27.7,29.5,PUMP,19.0,1.0),(29.5,30.78,PUMP,1.0,2.0)]
def source(t):
    for a,b,f,s0,sp in OV:
        if a<=t<b: return f,s0+(t-a)*sp,True,(a,b)
    return TALK,talk_src(t),False,None
plan=[source(i/FPS) for i in range(NF)]
# group into contiguous decode runs
runs=[];cur=None
for i,(f,s,ov,_) in enumerate(plan):
    if cur and cur['f']==f and 0<=s-cur['last']<0.2: cur['idx'].append(i);cur['last']=s
    else:
        cur={'f':f,'s0':s,'last':s,'idx':[i]};runs.append(cur)
# camera
def ease(x): x=min(max(x,0),1); return 1-(1-x)**3
def lin(t,a,b,za,zb): return za+(zb-za)*min(max((t-a)/(b-a),0),1)
def punch(t,t0,base,peak,settle,t_end):
    if t<t0: return base
    if t<t0+0.22: return base+(peak-base)*ease((t-t0)/0.22)
    return peak+(settle-peak)*min((t-t0-0.22)/max(t_end-t0-0.22,1e-3),1)
def zoom(t):
    if t<2.0: return (1080,1700), (1.15+(1.0-1.15)*ease(t/0.5)) if t<0.5 else lin(t,0.5,2.0,1.0,1.03)
    if t<4.70: return (1080,1500), lin(t,2.0,4.7,1.0,1.06)
    if t<5.78: return (1080,1920), lin(t,4.7,5.78,1.0,1.04)
    if t<10.0: return (1080,1500), (lin(t,5.78,7.46,1.02,1.04) if t<7.46 else punch(t,7.46,1.04,1.14,1.06,10.0))
    if t<12.96: return (1080,2000), lin(t,10.0,12.96,1.0,1.03)
    if t<14.48: return (1080,1700), punch(t,13.0,1.0,1.12,1.06,14.48)
    if t<18.0: return (1080,1700), lin(t,14.48,18.0,1.0,1.05)
    if t<21.6: return (1080,2000), lin(t,18.0,21.6,1.0,1.06)
    if t<24.6: return (1080,2000), lin(t,21.6,24.6,1.0,1.05)
    if t<27.7: return (1080,1700), lin(t,24.6,27.7,1.02,1.07)
    if t<29.5: return (1080,2200), lin(t,27.7,29.5,1.0,1.05)
    if t<30.78: return (1080,2100), lin(t,29.5,30.78,1.0,1.04)
    return (1080,1600), (lin(t,30.78,34.56,1.0,1.04) if t<34.56 else punch(t,34.56,1.04,1.13,1.09,DUR))
def frame_from(img,t):
    H,W=img.shape[:2];(ax,ay),z=zoom(t);ax*=W/2160;ay*=H/3840
    w,h=W/z,H/z;x0,y0=ax*(1-1/z),ay*(1-1/z)
    M=np.float32([[OW/w,0,-x0*OW/w],[0,OH/h,-y0*OH/h]])
    return cv2.warpAffine(img,M,(OW,OH),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
CUTS=[]
def white(t): return max([0]+[1-abs(t-c)/0.3 for c in CUTS])
# ---- graphics layers
def layer(): return Image.new('RGBA',(1080,1920),(0,0,0,0))
def up(img): return img.resize((OW,OH),Image.LANCZOS)
EL=[]
def add(img,a,b,kind='pop'):
    im=np.array(up(img));ys,xs=np.where(im[...,3]>0);EL.append((im,a,b,kind,(xs.min(),ys.min(),xs.max()+1,ys.max()+1)))
l=layer();headline(l,'Milk warmer 4 in 1',HY,None,72);add(l,0.05,4.65)
l=layer();headline(l,'Horigen Bottle Warmer',HY,'✨',60);add(l,7.40,9.95)
def cta(img,y=HY):
    f=F(66);a='Tekan ';b='beg kuning';d=ImageDraw.Draw(img)
    wa=d.textlength(a,font=f);wb=d.textlength(b,font=f);x=540-(wa+wb+80)/2
    shadow_text(img,(x,y),a,f,anchor='lt');shadow_text(img,(x+wa,y),b,f,fill=YEL,anchor='lt')
    img.alpha_composite(emoji('🛒',70),(int(x+wa+wb+12),y-2))
l=layer();cta(l);add(l,30.90,DUR+1)
def fcap(img,num,txt,y=HY):
    f=F(64);d=ImageDraw.Draw(img);a=f'{num}  ';wa=d.textlength(a,font=f);wb=d.textlength(txt,font=f);x=540-(wa+wb)/2
    shadow_text(img,(x,y),a,f,fill=YEL,anchor='lt');shadow_text(img,(x+wa,y),txt,f,anchor='lt')
l=layer();shadow_text(l,(540,HY),'4 in 1 function',F(64),fill=YEL);add(l,14.60,18.10)
FT=[('1','Panaskan EBM',18.22,22.0),('2','Thaw frozen EBM',22.04,25.1),('3','Panaskan makanan baby',25.18,27.78),('4','Sterilize botol & pam',27.84,30.70)]
for n,tx,a,b in FT:
    l=layer();fcap(l,n,tx);add(l,a,b)
# glass card (gaya A): blur dinamik + lapisan teks
FN=['Panaskan EBM','Thaw frozen EBM','Panaskan makanan baby','Sterilize botol & pam'];ACT=[18.22,22.04,25.18,27.84]
CW=720;CX=(1080-CW)//2;CY=HY;LH=74;CH=96+LH*4+20;C_IN,C_OUT=999.0,999.0  # kad dibuang: fungsi keluar satu-satu sebagai teks
m=Image.new('L',(CW*SC,CH*SC),0);ImageDraw.Draw(m).rounded_rectangle((0,0,CW*SC-1,CH*SC-1),30*SC,fill=255);CMASK=np.array(m,np.float32)[...,None]/255
sh=layer();ImageDraw.Draw(sh).rounded_rectangle((CX,CY+10,CX+CW,CY+CH+10),30,fill=(0,0,0,70));SHADOW=np.array(up(sh.filter(ImageFilter.GaussianBlur(12))))
fr=layer();d=ImageDraw.Draw(fr);d.rounded_rectangle((CX,CY,CX+CW-1,CY+CH-1),30,outline=(255,255,255,90),width=2)
d.text((540,CY+48),'4 IN 1 FUNCTION',font=F(34,'SemiBold'),fill=YEL,anchor='mm');d.line((480,CY+80,600,CY+80),fill=(255,255,255,120),width=2);FRAME=np.array(up(fr))
def row(k,on):
    l=layer();d=ImageDraw.Draw(l);yy=CY+96+k*LH;cx=CX+70
    d.ellipse((cx-22,yy+8,cx+22,yy+52),fill=(YEL if on else (255,255,255))+(255,));d.text((cx,yy+30),str(k+1),font=F(28),fill=(30,30,30),anchor='mm')
    d.text((cx+46,yy+30),FN[k],font=F(42,'SemiBold'),fill='white',anchor='lm');return np.array(up(l))
ROWS=[(row(k,False),row(k,True)) for k in range(4)]
CX,CY,CW,CH=CX*SC,CY*SC,CW*SC,CH*SC
def over(base,im,al,dx=0,dy=0,box=None):
    if al<=0: return
    x0,y0,x1,y1=box or (0,0,OW,OH)
    c=im[y0:y1,x0:x1].astype(np.float32);X0,Y0=x0+dx,y0+dy
    X0c,Y0c=max(X0,0),max(Y0,0);X1c,Y1c=min(X0+c.shape[1],OW),min(Y0+c.shape[0],OH)
    c=c[Y0c-Y0:Y1c-Y0,X0c-X0:X1c-X0];A=c[...,3:4]/255*al
    base[Y0c:Y1c,X0c:X1c]=base[Y0c:Y1c,X0c:X1c]*(1-A)+c[...,2::-1]*A
RB=(CX,CY,CX+CW,CY+CH)
def card(base,t):
    if not(C_IN<=t<C_OUT): return
    al=min((t-C_IN)/0.25,1)*min((C_OUT-t)/0.15,1);dy=SC*int(24*(1-ease((t-C_IN)/0.3)))
    over(base,SHADOW,al,0,dy,(CX-60,CY-20,CX+CW+60,CY+CH+80))
    y=CY+dy;reg=base[y:y+CH,CX:CX+CW]
    bl=cv2.resize(cv2.GaussianBlur(cv2.resize(reg,(CW//4,CH//4),interpolation=cv2.INTER_AREA),(0,0),5),(CW,CH),interpolation=cv2.INTER_LINEAR)
    g=bl*(1-0.47)+np.array([24,20,20],np.float32)*0.47
    A=CMASK*al;base[y:y+CH,CX:CX+CW]=reg*(1-A)+g*A
    over(base,FRAME,al,0,dy,RB)
    for k,(off,on) in enumerate(ROWS):
        p=(t-ACT[k])
        if p<0: over(base,off,al*0.35,0,dy,RB)
        else:
            q=ease(p/0.25);over(base,off,al*0.35*(1-q),0,dy,RB);over(base,on,al*q,SC*int(20*(1-q)),dy,RB)
def back(x): c1=1.70158;c3=c1+1; return 1+c3*(x-1)**3+c1*(x-1)**2
def composite(fr,t):
    base=fr.astype(np.float32);card(base,t)
    for im,a,b,k,(x0,y0,x1,y1) in EL:
        if not(a<=t<b): continue
        p=t-a;al=min(p/0.12,1)*min((b-t)/0.15,1);crop=im[y0:y1,x0:x1];X0,Y0=x0,y0
        if p<0.3:
            s=0.7+0.3*back(min(p/0.3,1));w=max(int((x1-x0)*s),1);h=max(int((y1-y0)*s),1)
            crop=cv2.resize(crop,(w,h));X0=int((x0+x1)/2-w/2);Y0=int((y0+y1)/2-h/2)
        over(base,np.pad(crop,((0,0),(0,0),(0,0))),al,X0,Y0,(0,0,crop.shape[1],crop.shape[0]))
    wa=white(t)
    if wa>0: base=base*(1-wa)+255*wa
    return np.clip(base+0.5,0,255).astype(np.uint8)
def work(job):
    fr,use,t,beauty=job
    return composite(fr,t)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{OW}x{OH}','-r','30','-i','-',
 '-c:v','libx264','-preset','medium','-crf','18','-maxrate','25M','-bufsize','50M','-pix_fmt','yuv420p','-profile:v','high','-level','5.1','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',OUTV+'.v.mp4'],stdin=subprocess.PIPE)
pool=mp.get_context('fork').Pool(3);done=0;ema=None;miss=0;batch=[]
def flush():
    global done,batch
    for (i,*_),out in zip(batch,pool.map(work,[b[1:] for b in batch])):
        enc.stdin.write(out.tobytes());done+=1
        if i%15==0: cv2.imwrite(f'{DUMP}/f_{i:04d}.jpg',cv2.resize(out,(360,640),interpolation=cv2.INTER_AREA))
    batch=[]
for r in runs:
    f=r['f'];s0=r['s0'];need={}
    for i in r['idx']: need.setdefault(int(round((plan[i][1]-s0)*FPS)),[]).append(i)
    last=max(need);W,H=2160,3840
    dec=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{s0:.3f}','-i',f,'-frames:v',str(last+1),'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE,bufsize=W*H*3)
    for k in range(last+1):
        buf=dec.stdout.read(W*H*3)
        if len(buf)<W*H*3: print('short read',f,s0,k,flush=True);break
        if k not in need: continue
        img=np.frombuffer(buf,np.uint8).reshape(H,W,3)
        for i in need[k]:
            t=i/FPS;fr=frame_from(img,t);beauty=False;use=[]
            if beauty:
                fc=grade.faces(fr)
                if fc:
                    rr=np.array(max(fc,key=lambda q:q[2]),np.float32);ema=rr if ema is None or abs(rr[2]-ema[2])>ema[2]*0.4 else ema*0.6+rr*0.4;miss=0
                else: miss+=1
                use=[tuple(int(v) for v in ema)] if (ema is not None and miss<12) else []
            batch.append((i,fr,use,t,beauty))
            if len(batch)>=12: flush()
    dec.stdout.close();dec.kill()
    print('run done',f.split('/')[-1],f'{s0:.2f}','out',done,'/',NF,flush=True)
flush();pool.close();enc.stdin.close();enc.wait()
# audio
fl=';'.join(f'[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={b-a-0.015:.3f}:d=0.015[a{k}]' for k,(a,b) in enumerate(AUD))
fl+=';'+''.join(f'[a{k}]' for k in range(len(AUD)))+f'concat=n={len(AUD)}:v=0:a=1,highpass=f=80,acompressor=threshold=-18dB:ratio=2.5:attack=10:release=150,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[ao]'
subprocess.run(['ffmpeg','-v','error','-y','-i',TALK,'-i',OUTV+'.v.mp4','-filter_complex',fl,'-map','1:v','-map','[ao]','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',OUTV],check=True)
print('DONE frames',done,'of',NF,flush=True)
