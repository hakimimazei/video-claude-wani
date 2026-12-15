# Popup 3D produk: flip masuk (putaran paksi-Y dgn perspektif) + scale overshoot + terapung
import math,numpy as np
from PIL import Image, ImageFilter
C="/tmp/claude-0/s/400101615368/scratchpad/cut/"
_cache={}
def sticker(name,h):
    k=(name,h)
    if k in _cache: return _cache[k]
    im=Image.open(C+f"P_{name}.png").convert("RGBA"); im=im.resize((int(im.width*h/im.height),h),Image.LANCZOS)
    pad=40; W,H=im.width+2*pad,im.height+2*pad
    a=Image.new("L",(W,H),0); a.paste(im.getchannel("A").point(lambda v:255 if v>40 else 0),(pad,pad))
    ol=a.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(1.2))   # outline putih
    out=Image.new("RGBA",(W,H),(0,0,0,0))
    sh=Image.new("RGBA",(W,H),(0,0,0,0)); sh.putalpha(ol.point(lambda v:int(v*0.45))); sh=sh.filter(ImageFilter.GaussianBlur(10))
    out.alpha_composite(sh,(10,16))                                   # bayang
    wh=Image.new("RGBA",(W,H),(255,255,255,0)); wh.putalpha(ol); out.alpha_composite(wh)
    body=Image.new("RGBA",(W,H),(0,0,0,0)); body.paste(im,(pad,pad))
    # kaca lutsinar: atas putih supaya nampak jelas
    bg=Image.new("RGBA",(W,H),(255,255,255,0)); bg.putalpha(a); out.alpha_composite(bg); out.alpha_composite(body)
    _cache[k]=out; return out
def _coeffs(src,dst):
    A=[];B=[]
    for (x,y),(X,Y) in zip(dst,src):
        A+=[[x,y,1,0,0,0,-X*x,-X*y],[0,0,0,x,y,1,-Y*x,-Y*y]]; B+=[X,Y]
    return np.linalg.solve(np.array(A,float),np.array(B,float)).tolist()
def ease_back(p,s=1.9): p-=1; return 1+p*p*((s+1)*p+s)
def frame(name,h,t,dur,side=1):
    """pulang (img, dx, dy) relatif pusat; t=masa sejak mula; side=+1 pusing dari kanan"""
    st=sticker(name,h); W,H=st.size
    p=min(1,max(0,t/0.45)); sc=max(0.01,ease_back(p)) if p<1 else 1
    th=math.radians(75*(1-min(1,t/0.38))**2)*side                 # sudut flip
    wob=math.radians(4*math.sin(2*math.pi*0.9*t))*(min(1,t/0.45))  # goyang 3D perlahan
    th+=wob
    q=min(1,max(0,(dur-t)/0.22)); sc*=0.6+0.4*q if q<1 else 1
    w2=W*math.cos(th); k=0.35*math.sin(th)       # sisi jauh lebih pendek
    hl=H*(1+k/2); hr=H*(1-k/2)
    dst=[(0,(H-hl)/2),(w2,(H-hr)/2),(w2,(H+hr)/2),(0,(H+hl)/2)]
    off=(W-w2)/2; dst=[(x+off,y) for x,y in dst]
    img=st.transform((W,H),Image.PERSPECTIVE,_coeffs([(0,0),(W,0),(W,H),(0,H)],dst),Image.BICUBIC)
    rot=8*(1-p)*side+2.5*math.sin(2*math.pi*0.6*t)
    img=img.rotate(rot,resample=Image.BICUBIC,expand=True)
    nw,nh=max(1,int(img.width*sc)),max(1,int(img.height*sc)); img=img.resize((nw,nh),Image.BILINEAR)
    if q<1: img.putalpha(img.getchannel("A").point(lambda v:int(v*q)))
    bob=6*math.sin(2*math.pi*0.7*t)
    return img,-nw//2,-nh//2+int(bob)
