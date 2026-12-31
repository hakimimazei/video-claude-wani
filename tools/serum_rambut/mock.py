import sys,subprocess,os
W=sys.argv[1]; sys.path.insert(0,W+"/code")
from cuts import *
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
F=W+"/fonts/"
EMO=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",109)
D=ImageDraw.Draw(Image.new("RGBA",(1,1)))
def font(n,sz,w=600):
    f=ImageFont.truetype(F+n,sz)
    if n!="Kalam-Bold.ttf":
        ax=f.get_variation_axes(); f.set_variation_by_axes([w if a['maximum']>200 and a['minimum']>=200 else a['default'] for a in ax])
    return f
def emoji(ch,s):
    im=Image.new("RGBA",(160,160),(0,0,0,0)); ImageDraw.Draw(im).text((8,8),ch,font=EMO,embedded_color=True)
    im=im.crop(im.getbbox()); return im.resize((s,int(s*im.height/im.width)),Image.LANCZOS)
def text(cv,parts,cx,cy,sz,fn="Fredoka.ttf",em=None):
    """parts: [(txt,color)], tiada kotak; bayang lembut"""
    f=font(fn,sz); ws=[D.textlength(t,font=f) for t,_ in parts]; es=int(sz*.95) if em else 0
    x=cx-(sum(ws)+(es+14 if em else 0))/2
    sh=Image.new("RGBA",cv.size,(0,0,0,0)); d=ImageDraw.Draw(sh); xx=x
    for (t,_),w in zip(parts,ws):
        d.text((xx+2,cy+4),t,font=f,fill=(30,18,10,235),anchor="lm",stroke_width=4,stroke_fill=(30,18,10,235)); xx+=w
    cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7))); d=ImageDraw.Draw(cv); xx=x
    for (t,c),w in zip(parts,ws):
        d.text((xx,cy),t,font=f,fill=c,anchor="lm",stroke_width=1,stroke_fill=(60,40,25)); xx+=w
    if em: e=emoji(em,es); cv.alpha_composite(e,(int(xx+14),int(cy-e.height/2)))
def card(im,w,h,r=34):
    im=ImageOps.fit(im.convert("RGB"),(w,h),Image.LANCZOS).convert("RGBA")
    m=Image.new("L",(w*2,h*2),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w*2-1,h*2-1),r*2,fill=255); im.putalpha(m.resize((w,h),Image.LANCZOS)); return im
def paste(cv,im,x,y):
    sh=Image.new("RGBA",cv.size,(0,0,0,0)); a=im.getchannel("A").point(lambda v:v*110//255)
    sh.paste((0,0,0,255),(x,y+8),a); cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12))); cv.alpha_composite(im,(x,y))
WH=(255,255,255); YE=(255,214,64)
def frame(v,t):
    p=f"{W}/frames/{v}_{t}.png"
    if not os.path.exists(p): subprocess.run(["ffmpeg","-v","error","-y","-ss",str(t),"-i",f"{W}/raw/{v}.mov","-frames:v","1","-update","1",p],check=True)
    return Image.open(p).convert("RGBA")
IMG={n:W+f"/img/{n}.png" for n in("kering","bercabang","rosak","lurus","lembut","sihat")}
def images(cv,items):
    n=len(items); w=300; g=24; x0=(1080-(n*w+(n-1)*g))//2 if n<3 else 66
    for i,(k,lab) in enumerate(items):
        if os.path.exists(IMG[k]): c=card(Image.open(IMG[k]),w,250)
        else:
            c=card(Image.new("RGB",(w,250),(214,200,184)),w,250); text(c,[("gambar AI",WH)],w/2,100,34); text(c,[("menyusul",WH)],w/2,150,34)
        x=x0+i*(w+g); paste(cv,c,x,190); text(cv,[(lab,WH)],x+w/2,482,46)
def feedback():
    s=Image.open(W+"/fb/fb.png").convert("RGB")
    # review pertama sahaja; buang avatar (muka pembeli)
    st=s.crop((136,686,360,726)); tx=s.crop((44,752,1100,858)); ph=s.crop((48,882,399,1233)).resize((190,190),Image.LANCZOS)
    tx=tx.resize((750,int(750*tx.height/tx.width)),Image.LANCZOS); st=st.resize((250,int(250*st.height/st.width)),Image.LANCZOS)
    c=Image.new("RGB",(1000,230),(255,255,255)); c.paste(ph,(20,20)); c.paste(st,(232,38)); c.paste(tx,(232,108)); return card(c,1000,230,36)
def disc(cv,ai=False,price=False):
    y=1590
    if price: text(cv,[("*Harga tertakluk pada promosi semasa & boleh berubah",WH)],500,y,28); y+=40
    if ai: text(cv,[("*Gambar rambut sekadar hiasan",WH)],500,y,26)
