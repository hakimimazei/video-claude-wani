# Cari titik potong senyap tepat (RMS 40ms, dB). Guna: python3 cut_energy.py audio16k.wav 19.5 20.3 [t0 t1 ...]
import sys,numpy as np,wave
w=wave.open(sys.argv[1]);sr=w.getframerate();a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
v=list(map(float,sys.argv[2:]))
for t0,t1 in zip(v[::2],v[1::2]):
    print(" ".join(f"{t:.2f}:{20*np.log10(np.sqrt((a[int(t*sr):int((t+0.04)*sr)]**2).mean())+1e-6):.0f}" for t in np.arange(t0,t1,0.04)))
