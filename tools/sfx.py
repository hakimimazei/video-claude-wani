"""Bunyi efek disintesis sendiri (bebas hak cipta). from sfx import SFX; SFX["spring"](sr) -> mono float, puncak ~1"""
import numpy as np
def _n(x,p=1.0): return x/np.max(abs(x))*p
def _t(d,sr): return np.arange(int(d*sr))/sr
def _env(t,d,a=.005,r=.05): return np.minimum(1,t/a)*np.clip((d-t)/r,0,1)
def _band(d,sr,fc,bw,seed=1):
    """hingar dengan jalur frekuensi yang bergerak (fc,bw = fungsi masa 0..1)"""
    N=int(d*sr); w=1024; h=256; r=np.random.default_rng(seed); z=r.standard_normal(N+2*w); o=np.zeros(N+2*w); g=np.hanning(w); f=np.fft.rfftfreq(w,1/sr)
    for i in range(0,N+w,h):
        u=min(1,max(0,(i-w/2)/N)); s=np.fft.rfft(z[i:i+w]*g)*np.exp(-.5*((f-fc(u))/bw(u))**2); o[i:i+w]+=np.fft.irfft(s,w)*g
    return o[w//2:w//2+N]
def _harm(ph,f0,amp,K,sr): return sum(amp(k*f0)*np.sin(k*ph)/k**.35*(k*f0<sr*.4) for k in range(1,K+1))
def spring(sr,d=.95):   # "boinggg"
    t=_t(d,sr); wob=2*np.pi*np.cumsum(17-8*t/d)/sr; f0=105*(1+.35*np.exp(-t*9))*(1+.10*np.exp(-2*t)*np.sin(wob)); ph=2*np.pi*np.cumsum(f0)/sr
    fc=1050+650*np.sin(wob)*np.exp(-1.2*t)
    return _n(_harm(ph,f0,lambda f:np.exp(-.5*((f-fc)/300)**2)+.25*np.exp(-.5*((f-220)/120)**2),26,sr)*np.exp(-3.4*t)*_env(t,d,.003,.1))
def sniff(sr):          # hidu dua kali
    a=[]
    for i,(d,p) in enumerate([(.24,.8),(.34,1)]):
        t=_t(d,sr); a+=[_n(_band(d,sr,lambda u:1700+1900*u,lambda u:900,i+3))*p*np.sin(np.pi*np.minimum(1,t/d))**.7*(.4+.6*t/d),np.zeros(int(.09*sr))]
    return _n(np.concatenate(a))
def wah(sr):            # "wah wah wah wahhh"
    o=[]
    for f,d in((233,.27),(220,.27),(208,.27),(196,.85)):
        t=_t(d,sr); v=1+(.022*np.sin(2*np.pi*6*t) if d>.5 else 0); f0=f*v*(1-.05*np.maximum(0,t-.4)); ph=2*np.pi*np.cumsum(f0)/sr
        fc=450+900*np.sin(np.pi*np.minimum(1,t/min(d,.5)))**1.5
        o+=[_harm(ph,f0,lambda q:np.exp(-.5*((q-fc)/420)**2)+.35*np.exp(-q/400),18,sr)*_env(t,d,.03,.09)*(1-.4*t/d),np.zeros(int(.03*sr))]
    return _n(np.concatenate(o))
def lalat(sr,d=1.3):    # lalat lalu
    t=_t(d,sr); r=np.random.default_rng(4); w=np.interp(t,np.linspace(0,d,14),r.uniform(-1,1,14)); f0=205*(1+.10*w); ph=2*np.pi*np.cumsum(f0)/sr
    return _n(_harm(ph,f0,lambda q:np.exp(-.5*((q-900)/700)**2)+.15,18,sr)*np.sin(np.pi*t/d)**1.2*(1+.35*np.sin(2*np.pi*27*t)))
def whoosh(sr,d=.42):
    t=_t(d,sr); return _n(_band(d,sr,lambda u:500+2600*np.sin(np.pi*u),lambda u:350+700*u,8)*np.sin(np.pi*t/d)**1.6)
def pop(sr,d=.11):
    t=_t(d,sr); return _n(np.sin(2*np.pi*np.cumsum(420+900*(t/d))/sr)*np.exp(-30*t)*_env(t,d,.002,.02))
def dum(sr,d=.5):       # hentak "dumm"
    t=_t(d,sr); return _n(np.sin(2*np.pi*np.cumsum(62+110*np.exp(-28*t))/sr)*np.exp(-8*t)*_env(t,d,.002,.05)+.25*_band(d,sr,lambda u:300,lambda u:250)*np.exp(-45*t))
def bling(sr,d=1.1):    # berkilat
    o=np.zeros(int(d*sr))
    for i,f in enumerate((2637,3136,3951,5274,6272)):
        k=int(i*.055*sr); t=_t(d-i*.055,sr)[:len(o)-k]; o[k:k+len(t)]+=np.sin(2*np.pi*f*t)*np.exp(-6*t)*np.minimum(1,t/.002)*(.9**i)
    return _n(o*_env(_t(d,sr)[:len(o)],d,.001,.2))
SFX=dict(spring=spring,sniff=sniff,wah=wah,lalat=lalat,whoosh=whoosh,pop=pop,dum=dum,bling=bling)
