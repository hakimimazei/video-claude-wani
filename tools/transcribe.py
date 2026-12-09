import json
from faster_whisper import WhisperModel
import wave,numpy as np
import os
S=os.environ.get("WORK","./work/")  # folder kerja: raw/raw.mov, fonts/Baloo2.ttf, audio.wav, transcript.json
m=WhisperModel("large-v3-turbo",device="cpu",compute_type="int8")
segs,info=m.transcribe(np.frombuffer(wave.open(S+"audio.wav").readframes(10**9),np.int16).astype(np.float32)/32768,language="ms",word_timestamps=True,vad_filter=False,initial_prompt="Paruu P16 Pro, wearable breast pump, hospital grade suction, silent, insert 19mm, 21mm, dust cover, working mom, first time mom, RM1000, RM800.")
out=[]
for s in segs:
    out.append(dict(start=s.start,end=s.end,text=s.text,words=[dict(w=w.word,s=w.start,e=w.end) for w in s.words]))
    print(f"{s.start:6.2f}-{s.end:6.2f} {s.text}")
json.dump(out,open(S+"transcript.json","w"),ensure_ascii=False,indent=1)
