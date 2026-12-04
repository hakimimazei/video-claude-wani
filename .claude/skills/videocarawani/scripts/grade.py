import cv2, numpy as np
P=dict(brightness=8,contrast=-12,saturation=5,exposure=5,highlights=-25,shadows=18,temperature=4,sharpen=12,fade=4,smooth=20,brighten=12,eye=7)
# FINAL = setting yang user pilih (Cadangan). P = setting asal user (Contrast -12, Fade +4, Sat +5).
FINAL=None
FACE=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml')
EYE=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_eye.xml')
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def luma(x): return 0.299*x[...,2]+0.587*x[...,1]+0.114*x[...,0]
def tone(img,p=P):
    x=img.astype(np.float32)/255
    x=np.clip((np.clip(x,0,1)**2.2*2**(p['exposure']/100))**(1/2.2),0,1)   # exposure
    x+=p['brightness']/100*0.35                                          # brightness
    x=(x-0.5)*(1+p['contrast']/100*0.8)+0.5                              # contrast
    L=np.clip(luma(x),1e-4,1.5)
    nL=L+p['shadows']/100*0.6*4*L*(1-L)**2*(L<1) + p['highlights']/100*0.35*ss(0.45,1.0,L)*L
    x*= (nL/L)[...,None]
    f=p['fade']/100*0.6; x=x*(1-f)+f                                    # fade (lift blacks)
    L=luma(x)[...,None]; x=L+(x-L)*(1+p['saturation']/100)               # saturation
    t=p['temperature']/100; x[...,2]*=1+0.3*t; x[...,0]*=1-0.35*t        # temperature
    x=np.clip(x,0,1)
    b=cv2.GaussianBlur(x,(0,0),1.4); x=np.clip(x+(x-b)*p['sharpen']/100*2.0,0,1)  # sharpen
    return x
def faces(img):
    sm=cv2.resize(img,None,fx=0.25,fy=0.25); g=cv2.cvtColor(sm,cv2.COLOR_BGR2GRAY)
    f=FACE.detectMultiScale(g,1.1,5,minSize=(40,40))
    return [tuple(int(v*4) for v in r) for r in f]
def beauty(x,img_u8,p=P,fc=None):
    H,W=x.shape[:2]; fc=faces(img_u8) if fc is None else fc
    if not fc: return x,[]
    for (fx,fy,fw,fh) in fc:
        X0,Y0=max(fx-fw//2,0),max(fy-fh//2,0); X1,Y1=min(fx+fw+fw//2,W),min(fy+fh+fh//2,H)
        xs=x[Y0:Y1,X0:X1]; us=img_u8[Y0:Y1,X0:X1]; h,w=xs.shape[:2]
        m=np.zeros((h,w),np.float32); em=np.zeros((h,w),np.float32)
        ycc=cv2.cvtColor(us,cv2.COLOR_BGR2YCrCb)
        skin=((ycc[...,1]>133)&(ycc[...,1]<168)&(ycc[...,2]>80)&(ycc[...,2]<125)&(ycc[...,0]>70)).astype(np.float32)
        lx,ly=fx-X0,fy-Y0
        cv2.ellipse(m,(lx+fw//2,ly+int(fh*0.55)),(int(fw*0.52),int(fh*0.62)),0,0,360,1,-1)
        g=cv2.cvtColor(img_u8[fy:fy+fh//2+fh//8,fx:fx+fw],cv2.COLOR_BGR2GRAY)
        for (ex,ey,ew,eh) in EYE.detectMultiScale(g,1.1,6,minSize=(max(fw//8,8),max(fw//8,8)))[:2]:
            cv2.ellipse(em,(lx+ex+ew//2,ly+ey+eh//2),(int(ew*0.6),int(eh*0.4)),0,0,360,1,-1)
        m=cv2.GaussianBlur(m*cv2.GaussianBlur(skin,(0,0),3),(0,0),9)
        em=cv2.GaussianBlur(em,(0,0),5)
        u=(np.clip(xs,0,1)*255).astype(np.uint8)
        sm=cv2.bilateralFilter(u,9,35,7).astype(np.float32)/255
        a=((p['smooth']/100*2.0)*m)[...,None]
        xs=xs*(1-a)+sm*a
        xs=xs+(p['brighten']/100*0.30)*m[...,None]*(1-xs)
        b=cv2.GaussianBlur(xs,(0,0),1.2)
        xs=xs+(xs-b)*(p['eye']/100*8)*em[...,None]
        x[Y0:Y1,X0:X1]=np.clip(xs,0,1)
    return x,fc
def process(img,p=P,fc=None,do_beauty=True):
    x=tone(img,p)
    if do_beauty: x,fc=beauty(x,img,p,fc)
    return (x*255+0.5).astype(np.uint8),fc
FINAL=dict(P,contrast=-5,fade=2,saturation=10)
