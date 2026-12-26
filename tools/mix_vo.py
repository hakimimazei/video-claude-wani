"""NORM=0: guna rakaman asal tanpa loudnorm. BG=0.5: kuat bunyi asal.
Campur VO ke video: python mix_vo.py video.mp4 out.mp4 plan.json
plan: [[mula_saat, "fail.wav"], ...]. Bunyi asal turun sendiri bila VO bercakap."""
import sys,json,subprocess,os
N='' if os.environ.get('NORM')=='0' else 'loudnorm=I=-16:TP=-2:LRA=7,aresample=48000,'; BG=os.environ.get('BG','1')
v,o,p=sys.argv[1:]; plan=json.load(open(p)); a=["ffmpeg","-loglevel","error","-y","-i",v]; f=[]
for i,(t,w) in enumerate(plan,1):
    a+=["-i",w]; f.append(f"[{i}:a]aresample=48000,highpass=f=80,{N}aformat=channel_layouts=stereo,adelay={int(t*1000)}:all=1[a{i}]")
f.append("".join(f"[a{i}]" for i in range(1,len(plan)+1))+f"amix=inputs={len(plan)}:normalize=0:duration=longest,apad,asplit[vo][k]")
f.append("[0:a]volume="+BG+",aformat=channel_layouts=stereo[am];[am][k]sidechaincompress=threshold=0.02:ratio=12:attack=30:release=350[d];[d][vo]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.84:level=0[x]")
a+=["-filter_complex",";".join(f),"-map","0:v","-map","[x]","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart",o]
subprocess.run(a,check=True)
