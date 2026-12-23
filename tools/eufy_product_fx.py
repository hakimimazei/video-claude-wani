# Gambar produk Eufy full screen (tak potong produk): slide masuk + zoom out perlahan + label.
# Output: WORK/fx/%04d.png (RGBA 1080x1920, 30fps, bermula raw t=T0)
import os,cv2
from multiprocessing import Pool
import numpy as np
os.environ["WORK"]=os.path.join(os.path.abspath(os.environ.get("WORK","./work")),"")
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"render_template.py")).read().split("# ---------- pop-ups")[0])
T0,T1=4.3,8.95
def full(n):
    im=Image.open(S+n+".png").convert("RGB"); k=im.width/920
    if n=="e20":  # gambar 3:4: papar penuh, ruang atas/bawah diisi versi blur
        ph=im.crop((0,int(390*k),im.width,int(1610*k))); ph=ph.resize((1080,int(ph.height*1080/ph.width)),Image.LANCZOS)
        z=ph.resize((int(ph.width*1920/ph.height)+1,1920)); x=(z.width-1080)//2
        bg=z.crop((x,0,x+1080,1920)).filter(ImageFilter.GaussianBlur(45)); bg.paste(ph,(0,(1920-ph.height)//2)); return bg
    # gambar 9:16: padam butang X & nombor, ganti jalur nama/komen reviewer di bawah dengan pantulan blur
    a=np.array(im.crop((0,int(187*k),im.width,int(1814*k)))); m=np.zeros(a.shape[:2],np.uint8)
    for x0,x1 in ((38,90),(785,892)): m[:int(30*k),int(x0*k):int(x1*k)]=255
    a=cv2.inpaint(a,m,5,cv2.INPAINT_TELEA)
    c=int((1652-187)*k); h=a.shape[0]-c
    ref=cv2.GaussianBlur(a[c-h:c][::-1],(0,0),14); r=int(28*k); f=np.linspace(1,0,r)[:,None,None]
    base=a[c-r:c].copy(); a[c:]=ref; a[c-r:c]=(base*f+ref[0]*(1-f)).astype(np.uint8)
    return Image.fromarray(a).resize((1080,1920),Image.LANCZOS)
# (mula, tamat, fail, label). S1 & Milk Cooler tiada gambar: kembali ke muka + tajuk
H=[(4.34,5.06,"e20","Eufy E20"),(5.06,5.48,None,"Eufy S1"),(5.48,6.20,"s1pro","Eufy S1 Pro"),(6.20,7.17,"bw","Bottle Washer"),(7.17,7.94,"s2pro","Eufy S2 Pro"),(7.94,8.88,None,"Milk Cooler")]
def out3(p): p=min(1,max(0,p)); return 1-(1-p)**3
def back(p): p=min(1,max(0,p))-1; return 1+2.7*p**3+1.7*p*p
def init():
    global PH,LB
    PH={h[2]:full(h[2]) for h in H if h[2]}
    LB=[pill(h[3],None,96) if h[2] else title(h[3],110,"🧊" if "Milk" in h[3] else None) for h in H]
def shot(n,p):
    z=1.05-.05*min(1,p); w,h=1080/z,1920/z; x,y=(1080-w)/2,(1920-h)/2
    return PH[n].transform((1080,1920),Image.EXTENT,(x,y,x+w,y+h),Image.BICUBIC).convert("RGBA")
def draw(t):
    c=Image.new("RGBA",(1080,1920),(0,0,0,0))
    for i,(a,b,n,_) in enumerate(H):
        if not a<=t<b: continue
        e=out3((t-a+1/30)/.2)
        if n:
            if i and H[i-1][2]: c.paste(shot(H[i-1][2],1),(int(-360*e),0))
            c.paste(shot(n,(t-a)/(b-a)*1.3),(int(1080*(1-e)),0))
        s=back((t-a+.02)/.22); l=LB[i]; l=l.resize((max(1,int(l.width*s)),max(1,int(l.height*s))),Image.LANCZOS)
        if t>b-.1 and not n and i==len(H)-1: l.putalpha(l.split()[3].point(lambda v:int(v*(b-t)/.1)))
        c.alpha_composite(l,((1080-l.width)//2,(270 if n else 370)-l.height//2))
    return c
def job(i): draw(T0+i/30).save(f"{S}fx/{i:04d}.png",compress_level=1)
if __name__=="__main__":
    os.makedirs(S+"fx",exist_ok=True)
    for f in os.listdir(S+"fx"): os.remove(S+"fx/"+f)
    with Pool(4,init) as p: p.map(job,range(int((T1-T0)*30)),chunksize=4)
