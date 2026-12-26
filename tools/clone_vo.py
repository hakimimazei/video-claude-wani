"""Jana VO guna rakaman suara pemilik (Chatterbox, CPU, BM). pip install torch==2.6.0 torchaudio==2.6.0 chatterbox-tts "setuptools<80" (Python 3.11)
clone_vo.py jobs.json folder_out threads; jobs: [{"id","ref","text","seed"}]. Eja ikut bunyi: slaid, jeket, arked, Haila."""
import sys,json,time,torch,torchaudio as ta
torch.set_num_threads(int(sys.argv[3]))
_l=torch.load; torch.load=lambda *a,**k:_l(*a,**{**k,"map_location":"cpu"})
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
m=ChatterboxMultilingualTTS.from_pretrained(device="cpu")
jobs=json.load(open(sys.argv[1])); out=sys.argv[2]
for j in jobs:
    t=time.time(); torch.manual_seed(j.get("seed",1))
    w=m.generate(j["text"],language_id="ms",audio_prompt_path=j["ref"],exaggeration=j.get("ex",0.6),cfg_weight=j.get("cfg",0.4))
    ta.save(f"{out}/{j['id']}.wav",w,m.sr); print(j["id"],round(w.shape[1]/m.sr,2),"s took",round(time.time()-t),flush=True)
