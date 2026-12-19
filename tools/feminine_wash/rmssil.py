import sys,wave,numpy as np
f,out,thr,mind=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4])
x=np.frombuffer(wave.open(f).readframes(10**10),np.int16).astype(float)/32768
hop=320; n=len(x)//hop; db=20*np.log10(np.sqrt((x[:n*hop].reshape(n,hop)**2).mean(1))+1e-9)
q=db<thr; res=[]; i=0
while i<n:
    if q[i]:
        j=i
        while j<n and q[j]: j+=1
        if (j-i)*hop/16000>=mind: res+=[i*hop/16000,j*hop/16000]
        i=j
    else: i+=1
open(out,"w").write(" ".join(f"{t:.3f}" for t in res)); print(len(res)//2)
