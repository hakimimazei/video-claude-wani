import numpy as np,wave
SR=44100
def save(fn,x):
    x=x/np.max(np.abs(x))*0.8; wave.open(fn,"wb").__class__
    w=wave.open(fn,"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype(np.int16).tobytes()); w.close()
def bell(f,dur,dec,t0=0,amp=1):
    t=np.arange(int(dur*SR))/SR; env=np.exp(-t*dec)*np.minimum(1,t/0.003)
    s=sum(a*np.sin(2*np.pi*f*m*t) for m,a in [(1,1),(2.0,.45),(3.01,.25),(4.2,.12)])
    out=np.zeros(int((t0+dur)*SR)); out[int(t0*SR):int(t0*SR)+len(s)]+=amp*s*env; return out
def mix(*xs):
    n=max(len(x) for x in xs); o=np.zeros(n)
    for x in xs: o[:len(x)]+=x
    return o
# tring~ : kilauan tinggi (blink)
tr=mix(bell(2093,1.2,5,0),bell(2637,1.1,5,0.06,.8),bell(3136,1.0,6,0.12,.7),bell(4186,0.9,7,0.18,.6),bell(5274,0.7,9,0.22,.4))
t=np.arange(len(tr))/SR; tr*=1+0.25*np.sin(2*np.pi*14*t)*np.exp(-t*2)
save("/tmp/claude-0/s/355661394792/scratchpad/sipiao/tring.wav",tr)
dg=mix(bell(1568,1.1,4.5,0),bell(1568*1.5,0.8,6,0,0.3))
save("/tmp/claude-0/s/355661394792/scratchpad/sipiao/ding.wav",dg)
