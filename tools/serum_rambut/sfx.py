import numpy as np,wave,sys
W=sys.argv[1];R=44100;rng=np.random.default_rng(1)
def bell(f,d,amp=1,dec=4): 
    t=np.arange(int(R*d))/R; return amp*sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-dec*k**.6*t) for k,a in((1,1),(2,.45),(3.01,.25),(4.2,.12)))*np.minimum(1,t/.003)
def mix(L,ev):
    o=np.zeros(int(R*L))
    for s,x in ev: i=int(s*R); n=min(len(x),len(o)-i); o[i:i+n]+=x[:n]
    return o
def click():
    n=int(R*.03); return rng.normal(size=n)*np.exp(-np.arange(n)/R*250)*.18
tring=mix(1.5,[(i*.055,bell(f,1.3-i*.055,.5,4)) for i,f in enumerate((1568,1976,2349,3136,3951))])
ding=bell(1760,1.0,.7,5)
demo=mix(6,[(.3+i*.075,click()) for i in range(16)]+[(1.5,tring),(3.6,ding),(4.4,ding),(5.0,ding)])
for n,x in(("tring",tring),("ding",ding),("demo",demo)):
    x=x/np.abs(x).max()*.7; w=wave.open(f"{W}/preview/{n}.wav","wb"); w.setparams((1,2,R,0,"NONE","")); w.writeframes((x*32767).astype("<i2").tobytes()); w.close()
