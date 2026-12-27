import sys,os,subprocess,wave; sys.path.insert(0,"work")
import numpy as np
from scipy.signal import butter,sosfilt
from render import SEG,T_OPEN,T_CLOSE,CAPS,TOTAL,CS
from concurrent.futures import ThreadPoolExecutor
R=48000; N=int(TOTAL/30*R); rng=np.random.default_rng(7)
def bp(x,lo,hi): return sosfilt(butter(2,[lo,hi],"band",fs=R,output="sos"),x)
nat=np.zeros((N+R,2)); fd=int(.05*R)
def rd(s):
    c,a,n,x,f0=s; d=n/30+.05
    b=subprocess.run(["ffmpeg","-v","error","-ss",f"{a:.3f}","-t",f"{d:.3f}","-i",f"dl/raw/IMG_{c}.MOV","-map","0:a:0","-ac","2","-ar",str(R),"-f","f32le","-"],capture_output=True,check=True).stdout
    return np.frombuffer(b,np.float32).reshape(-1,2).astype(float)
with ThreadPoolExecutor(2) as e: A=list(e.map(rd,SEG))
for i,(s,y) in enumerate(zip(SEG,A)):
    rms=20*np.log10(np.sqrt((y**2).mean())+1e-6); tgt=-29 if i<7 else -24
    g=10**(np.clip(tgt-rms,-14,9)/20); y=y*g
    w=np.ones(len(y)); w[:fd]=np.linspace(0,1,fd)**.5; w[-fd:]=np.linspace(1,0,fd)**.5
    p=int(s[4]/30*R); nat[p:p+len(y)]+=y*w[:,None]
nat=nat[:N]
fx=np.zeros((N+3*R,2))
def put(y,t,g=1,pan=0): p=max(0,int(t*R)); fx[p:p+len(y)]+=np.stack([y*(1-pan),y*(1+pan)],1)*g
def T(d): return np.arange(int(d*R))/R
def key():
    t=T(.09); f=rng.uniform(.88,1.14); n=rng.normal(size=len(t))
    return bp(n,1800*f,7000)*np.exp(-t*260)*.9+bp(n,250*f,900*f)*np.exp(-t*90)*1.0+np.where(t>.045,bp(n,2500,8000)*np.exp(-(t-.045).clip(0)*380)*.35,0)
def whoosh(d=.42):
    t=T(d); n=rng.normal(size=len(t)); e=np.sin(np.pi*(t/d)**.8)**2; m=t/d
    return (bp(n,250,900)*(1-m)+bp(n,900,3800)*m)*e*.8
def pop(): t=T(.09); return np.sin(2*np.pi*(420*t+2600*t**2))*np.exp(-t*48)
def thump(): t=T(.4); return np.sin(2*np.pi*(48*t+7*(1-np.exp(-t*28))))*np.exp(-t*10)+bp(rng.normal(size=len(t)),1500,5000)*np.exp(-t*90)*.2
def ding(fs=(1318.5,1976,2637)): 
    t=T(1.1); o=np.zeros(len(t))
    for k,f in enumerate(fs):
        d=(t-k*.07).clip(0); o+=np.sin(2*np.pi*f*d)*np.exp(-d*5)*(t>=k*.07)*.35
    return o
def riser(d=1.0): t=T(d); return bp(rng.normal(size=len(t)),600,5000)*(t/d)**3*.7
for f in T_OPEN+T_CLOSE: put(key(),f/30,.42,rng.uniform(-.25,.25))
put(ding((1568,2093)),T_OPEN[-1]/30+.05,.22); put(ding((1568,2093)),T_CLOSE[-1]/30+.08,.25)
for i,s in enumerate(SEG):
    t=s[4]/30
    if 1<=i<=6: put(thump(),t,.6)
    if s[3] in("whip","zoom"): put(whoosh(),t-.23,.34)
    if s[3]=="flash": put(riser(.7),t-.7,.25); put(thump(),t,.55); put(whoosh(.5),t-.1,.25)
for a,b,t in CAPS: put(pop(),a/30+.02,.13)
for i in (13, 20, 49, 53, 59): put(ding(),SEG[i][4]/30+.12,.2)
mix=nat+fx[:N]; k=int(.5*R); mix[-k:]*=np.linspace(1,0,k)[:,None]
pk=np.abs(mix).max(); mix=np.tanh(mix/max(pk,1)*1.1)
wave_=(np.clip(mix,-1,1)*32767).astype("<i2")
w=wave.open("work/mix.wav","wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes(wave_.tobytes()); w.close(); print("ok",pk,N/R)
