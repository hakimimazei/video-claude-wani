# Enjin caption + intro (dikongsi oleh mockup & render nanti)
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F="/tmp/claude-0/s/400101615368/scratchpad/fonts/"
def vf(path,sz,w=None,opsz=None):
    f=ImageFont.truetype(F+path,sz)
    if w is not None:
        ax=f.get_variation_axes(); vals=[]
        for a in ax:
            n=a.get('name',b'')
            n=n.decode() if isinstance(n,bytes) else n
            vals.append(opsz if (opsz and 'ptical' in n) else max(a['minimum'],min(a['maximum'],w)))
        f.set_variation_by_axes(vals)
    return f
FONTS={
 "kalam": lambda sz: ImageFont.truetype(F+"Kalam-Bold.ttf",sz),
 "dmsans": lambda sz: vf("DMSans-VF.ttf",sz,700,24),
}
def caption(txt,font="kalam",sz=58,align="l",color=(255,255,255)):
    f=FONTS[font](sz); D=ImageDraw.Draw(Image.new("RGBA",(1,1)))
    bb=D.textbbox((0,0),txt,font=f,stroke_width=3); w=bb[2]-bb[0]+40; h=bb[3]-bb[1]+40
    im=Image.new("RGBA",(w,h),(0,0,0,0)); sh=Image.new("RGBA",(w,h),(0,0,0,0))
    ImageDraw.Draw(sh).text((20-bb[0]+2,20-bb[1]+4),txt,font=f,fill=(0,0,0,150),stroke_width=4,stroke_fill=(0,0,0,150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(im).text((20-bb[0],20-bb[1]),txt,font=f,fill=color,stroke_width=3,stroke_fill=(45,35,35))
    return im
def place(im,ax,align):
    # pulangkan x kiri ikut anchor
    return ax-20 if align=="l" else (ax-im.width+20 if align=="r" else ax-im.width//2)
# ---- intro ----
RED=(214,40,72)
def intro_frames(t,font="kalam",y0=300):
    """pulangkan senarai (img,x,y,alpha) untuk masa t (s) dari mula intro"""
    title="Newborn Gift Set"; n=len(title); cps=18  # huruf/saat
    out=[]
    k=min(n,int(t*cps)+1) if t>=0 else 0
    if k>0:
        txt=title[:k]; full=caption(title,font,74 if font=="kalam" else 66,"c")
        part=caption(txt,font,74 if font=="kalam" else 66,"c")
        x=540-full.width//2; out.append((part,x,y0,1.0))
    tl=n/cps+0.15  # yootree muncul lepas habis taip (bunyi tringgg di sini)
    if t>=tl:
        p=min(1,(t-tl)/0.3)
        f=vf("Quicksand-VF.ttf",120,700); D=ImageDraw.Draw(Image.new("RGBA",(1,1)))
        bb=D.textbbox((0,0),"yootree",font=f,stroke_width=5); w=bb[2]-bb[0]+50; h=bb[3]-bb[1]+50
        im=Image.new("RGBA",(w,h),(0,0,0,0)); sh=Image.new("RGBA",(w,h),(0,0,0,0))
        ImageDraw.Draw(sh).text((25-bb[0]+2,25-bb[1]+5),"yootree",font=f,fill=(0,0,0,140),stroke_width=6,stroke_fill=(0,0,0,140))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
        ImageDraw.Draw(im).text((25-bb[0],25-bb[1]),"yootree",font=f,fill=RED,stroke_width=5,stroke_fill=(255,255,255))
        s=0.85+0.15*p; im2=im.resize((max(1,int(w*s)),max(1,int(h*s))),Image.LANCZOS)
        out.append((im2,540-im2.width//2,y0+95+(h-im2.height)//2,p))
    return out, tl
