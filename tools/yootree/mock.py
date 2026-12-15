import sys,subprocess,os
sys.path.insert(0,os.path.dirname(__file__))
from PIL import Image,ImageDraw,ImageFont
from cap import caption,place,intro_frames
import specs
W="/tmp/claude-0/s/400101615368/scratchpad/"
name=sys.argv[1]; V=getattr(specs,name.upper())
def raw_t(t):  # masa output -> masa raw (v3 sahaja)
    if "clips" not in V: return t
    for (a,b,sp),s in zip(V["clips"],V["starts"]):
        if t < s+(b-a)/sp: return a+(t-s)*sp
    return V["clips"][-1][1]-0.1
def frame(t):
    p=f"{W}mock/_f.png"
    subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{raw_t(t):.3f}","-i",f"{W}raw/{V['src']}.mov","-frames:v","1",p],check=True)
    return Image.open(p).convert("RGBA")
def comp(t):
    im=frame(t)
    for txt,x,al,y,a,b in V["items"]:
        if a<=t<b:
            c=caption(txt,V["font"],52 if V["font"]=="kalam" else 46,al); im.alpha_composite(c,(place(c,x,al),y-20))
    it=t-V["intro"]
    if 0<=it<3.2:
        for c,x,y,al in intro_frames(it,V["font"],V["intro_y"])[0]:
            if al<1: c=c.copy(); c.putalpha(c.getchannel("A").point(lambda v:int(v*al)))
            im.alpha_composite(c,(x,y))
    return im
times=[V["intro"]+0.45,V["intro"]+1.5]
seen=set()
for txt,x,al,y,a,b in V["items"]:
    # satu frame selepas item terakhir dalam kumpulan muncul
    grp=[i for i in V["items"] if i[4]<=a+0.01 and i[5]>a]
    times.append(a+0.35)
    if "clips" in V: times.append((a+b)/2+0.8)
# buang frame yang hanya separuh kumpulan bila item kedua muncul cepat - kekalkan semua (tunjuk one-by-one)
tiles=[]
for t in times:
    im=comp(t).convert("RGB").resize((360,640),Image.LANCZOS); d=ImageDraw.Draw(im)
    d.rectangle((0,0,92,26),fill="black"); d.text((6,5),f"{t:5.2f}s",fill="yellow",font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",16))
    tiles.append(im)
cols=6; rows=(len(tiles)+cols-1)//cols
for p in range(0,rows,2):
    sub=tiles[p*cols:(p+2)*cols]; r=(len(sub)+cols-1)//cols
    sheet=Image.new("RGB",(cols*360,r*640),"white")
    for i,im in enumerate(sub): sheet.paste(im,((i%cols)*360,(i//cols)*640))
    sheet.save(f"{W}mock/{name}_mockup_{p//2+1}.jpg",quality=85)
# 2 contoh saiz penuh
comp(times[1]).convert("RGB").save(f"{W}mock/{name}_intro_full.jpg",quality=88)
comp(times[3]).convert("RGB").save(f"{W}mock/{name}_caption_full.jpg",quality=88)
print(len(tiles),"frames")
