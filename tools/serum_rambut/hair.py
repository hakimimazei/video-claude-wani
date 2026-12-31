import sys,numpy as np
from PIL import Image,ImageDraw,ImageFilter
W,k=sys.argv[1],sys.argv[2]; rng=np.random.default_rng({"lurus":1,"lembut":2,"sihat":3}[k])
w,h=1200,1000; S=1
bgc={"lurus":(236,226,212),"lembut":(240,228,216),"sihat":(232,222,208)}[k]
yy,xx=np.mgrid[0:h,0:w]; g=1.04-.12*np.hypot((xx-w*.4)/w,(yy-h*.3)/h)
im=Image.fromarray(np.clip(np.array(bgc)[None,None]*g[...,None],0,255).astype("uint8"))
T=np.linspace(0,1,70); N=9000
def path(u,j):
    # u 0..1 merentas rambut
    if k=="lurus":
        y=-30+T*(880+j*22); x=260+u*680+(u-.5)*60*T; return x,y
    if k=="lembut":
        x=-40+T*1290; y=150+u*620+95*np.sin(T*5.2+.5+u*.7)*(1-.25*u)+j*6; return x,y
    x=180+u*760+130*np.sin(T*4.2+.3)*(.35+.65*T)+(u-.5)*110*T; y=-30+T*1100; return x,y
def spec(u):
    if k=="lurus": c=(.30,.68); s=.075
    elif k=="lembut": c=(.27,.70); s=.09
    else: c=(.22,.62); s=.085
    r=0
    for i,q in enumerate(c): r=r+(1 if i==0 else .6)*np.exp(-((T-q-.05*np.sin(u*9))/s)**2)
    return r
us=rng.random(N); depth=np.linspace(0,1,N); d=ImageDraw.Draw(im)
for n in range(N):
    u=us[n]; j=rng.normal(); x,y=path(u,j); 
    lock=.5+.5*np.sin(u*46+1.5*np.sin(u*13)); edge=np.sin(np.pi*np.clip(u,.02,.98))**.45
    b=(.35+.65*depth[n])*(.55+.45*lock)*edge*rng.uniform(.75,1.2)
    L=spec(u)*b
    c=np.array([44,29,22])[None]*b*1.05+np.array([12,8,7])[None]+L[:,None]*np.array([150,112,84])[None]
    c=np.clip(c,0,255).astype(int); wd=2 if n<N*.8 else 1
    for i in range(len(T)-1): d.line((x[i],y[i],x[i+1],y[i+1]),fill=tuple(c[i]),width=wd)
im=im.filter(ImageFilter.GaussianBlur(.9)); im.save(f"{W}/img/{k}.png")
