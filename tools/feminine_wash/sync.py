import sys,os,subprocess,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from fw_build import segments, VIDEOS, W, OUT
def frames(path,t,n=12,scale="64:114"):
    r=subprocess.run(["ffmpeg","-v","error","-ss",f"{max(0,t):.3f}","-i",path,"-frames:v",str(n),"-vf",f"scale={scale},format=gray","-f","rawvideo","-"],capture_output=True).stdout
    return np.frombuffer(r,np.uint8).reshape(-1,114,64).astype(float)
def aud(path,t,d=1.5):
    r=subprocess.run(["ffmpeg","-v","error","-ss",f"{max(0,t):.3f}","-t",str(d),"-i",path,"-ac","1","-ar","8000","-f","s16le","-"],capture_output=True).stdout
    return np.frombuffer(r,np.int16).astype(float)
for nm in sys.argv[1:]:
    v=VIDEOS[nm]; segs=segments(v); sp=v.get("speed",1.0); raw=W+"raw/"+v["raw"]+".mov"; out=OUT+f"cut_{nm}.mov"
    out=OUT+nm+"/cut.mov"
    acc=0; res=[]
    for a,b in segs:
        Lo=round((b-a)/sp*30)/30
        if Lo>1.6 and sp==1.0:
            T=acc+0.3; S=a+0.3*sp
            # audio offset (ms): cari lag terbaik
            A=aud(out,T); B=aud(raw,S-0.1,1.7)
            c=[np.dot(A,B[k:k+len(A)]) for k in range(0,len(B)-len(A),8)]
            alag=(np.argmax(c)*8)/8000-0.1
            # video offset (frames)
            F=frames(out,T,1); G=frames(raw,S-0.2,13)
            vl=(np.argmin([np.abs(F[0]-g).mean() for g in G])-6)/30
            res.append((round(T,1),round(alag*1000),round(vl*1000)))
        acc+=Lo
    print(nm,"(t_out, audio_off_ms, video_off_ms):",res)
