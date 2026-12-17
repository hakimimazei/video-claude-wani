# Jana bunyi "tring magic" (3 nada naik C7-G7-C8, sine lembut) -> sfx/tring_magic.wav
import numpy as np,wave,sys
out=sys.argv[1] if len(sys.argv)>1 else "sfx/tring_magic.wav"
sr=44100; L=1.9; tt=np.arange(int(sr*L))/sr; sig=np.zeros_like(tt)
for t0,f,amp in [(0.0,2093,0.35),(0.06,3136,1.0),(0.12,4186,0.85)]:
    m=tt>=t0; x=tt[m]-t0
    sig[m]+=amp*np.minimum(1,x/0.008)*np.exp(-2.8*x)*np.sin(2*np.pi*f*x)
dry=sig.copy()
for d,g in [(0.09,0.18),(0.17,0.10),(0.29,0.05)]:
    n=int(d*sr); sig[n:]+=g*dry[:-n]
sig*=np.minimum(1,(L-tt)/0.3); sig=sig/np.abs(sig).max()*0.42
st=np.int16(np.stack([sig,sig],1)*32767); w=wave.open(out,"wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(st.tobytes()); w.close()
