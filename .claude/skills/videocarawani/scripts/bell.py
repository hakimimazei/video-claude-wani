# Jana bunyi loceng "ding-ding" (tiada hak cipta). Guna: python3 bell.py out.wav
import sys,numpy as np,wave
sr=48000;t=np.arange(int(sr*1.6))/sr
parts=[(1.0,1.0,2.2),(2.76,0.55,3.0),(5.40,0.35,4.5),(8.93,0.2,6.0),(0.5,0.25,1.8)]
f0=1320;y=sum(a*np.sin(2*np.pi*f0*r*t)*np.exp(-t*d) for r,a,d in parts)
y2=np.zeros_like(y);o=int(0.16*sr);y2[o:]=y[:-o]*0.8
y=(y+y2)*np.minimum(1,t/0.004);y=y/np.abs(y).max()*0.6
w=wave.open(sys.argv[1],'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((y*32767).astype(np.int16).tobytes());w.close()
