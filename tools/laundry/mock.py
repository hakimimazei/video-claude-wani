import sys,subprocess,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from eng import *; from cfg import *
from PIL import ImageDraw, ImageFont
v=sys.argv[1]; C=V[v]; t0,t1=C["trim"]
dur,tding=intro_frames(W+"intro")
def grab(src,t,out):
    subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{t:.2f}","-i",src,"-frames:v","1",out],check=True)
    return Image.open(out).convert("RGBA").resize((1080,1920))
os.makedirs(W+"mock/"+v,exist_ok=True)
imgs={k:text2(it[0],it[2],it[1],800 if it[2]==B else 700,it[6] if len(it)>6 else 'C') for k,it in enumerate(C["items"])}
shots=[]  # (output time, label)
for ot in (0.5,1.0,tding+0.1): shots.append((ot,f"intro"))
for k,it in enumerate(C["items"]): shots.append((it[4]-t0+0.35, it[0]))
cards=[]
for i,(ot,lab) in enumerate(shots):
    rt=ot+t0; src=W+f"raw/{v}.mov"; st=rt
    f=C["foam"]
    if f and f[0]<=rt<f[0]+f[1]: src=W+"raw/buih.mov"; st=FOAM_SRC+(rt-f[0]); lab+=" [overlay buih]"
    fr=grab(src,st,W+f"mock/{v}/tmp.png")
    if ot<dur:
        fr.alpha_composite(Image.open(W+f"intro/f{min(int(ot*30),int(dur*30)-1):03d}.png"),(0,0))
    for k,it in enumerate(C["items"]):
        if it[4]<=rt<=it[5]: im=imgs[k]; fr.alpha_composite(im,(place(im,it[6] if len(it)>6 else 'C'),it[3]-im.height//2))
    th=fr.convert("RGB").resize((360,640))
    d=ImageDraw.Draw(th); fnt=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",18)
    d.rectangle((0,610,360,640),fill=(0,0,0)); d.text((6,614),f"{ot:5.1f}s  {lab[:28]}",font=fnt,fill=(255,230,0))
    cards.append(th)
    if i in (2,): fr.convert("RGB").save(W+f"mock/{v}/intro_full.jpg",quality=90)
    if lab.startswith(("3 in 1","Antibac","Ocean Fresh")): fr.convert("RGB").save(W+f"mock/{v}/full_{i}.jpg",quality=88)
cols=6; rows=(len(cards)+cols-1)//cols
sheet=Image.new("RGB",(cols*360,rows*640),(20,20,20))
for i,c in enumerate(cards): sheet.paste(c,((i%cols)*360,(i//cols)*640))
sheet.save(W+f"mock/{v}_mockup.jpg",quality=85); print(v,"ok",len(cards),"dur intro",dur,"ding",tding)
