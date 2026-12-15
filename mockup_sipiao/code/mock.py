import sys,subprocess,io; sys.path.insert(0,".")
from timeline import *; from cfg import V
from PIL import Image
i=int(sys.argv[1]); ts=[float(x) for x in sys.argv[2:]]
c=V[i]; items=build(c); outs=[]
for t in ts:
    raw=subprocess.run(["ffmpeg","-v","error","-ss",str(t),"-i",W+f"raw/v{i}.mov","-frames:v","1","-f","image2pipe","-vcodec","png","-"],capture_output=True).stdout
    fr=compose(Image.open(io.BytesIO(raw)),items,t)
    d=ImageDraw.Draw(fr); d.text((20,1860),f"v{i}  t={t:.1f}s",font=ImageFont.truetype(POPS,40),fill="red")
    outs.append(fr.convert("RGB"))
cols=min(4,len(outs)); rows=(len(outs)+cols-1)//cols; s=0.4
sheet=Image.new("RGB",(int(1080*s)*cols,int(1920*s)*rows),"black")
for k,o in enumerate(outs): sheet.paste(o.resize((int(1080*s),int(1920*s))),((k%cols)*int(1080*s),(k//cols)*int(1920*s)))
sheet.save(W+f"mock_v{i}.jpg",quality=88)
for k,o in enumerate(outs): o.save(W+f"m{i}_{k}.jpg",quality=90)
