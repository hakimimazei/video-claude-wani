"""Bunyi 'tringgg' sama macam video Sakura: C7+G7+C8+E8, decay ~3.1/s (diukur daripada audio video tu)."""
import numpy as np,wave,sys
sr=48000;t=np.arange(int(1.55*sr))/sr
x=sum(a*np.sin(2*np.pi*f*t) for f,a in((2093,.041),(3136,.0185),(4186,.0125),(5274,.006)))*np.exp(-3.1*t)
x*=np.minimum(1,t/.004)*np.minimum(1,(1.55-t)/.05)
gain=float(sys.argv[2]) if len(sys.argv)>2 else 1
w=wave.open(sys.argv[1],"wb");w.setparams((1,2,sr,0,"NONE",""));w.writeframes((np.clip(x*gain,-1,1)*32767).astype(np.int16).tobytes());w.close()
