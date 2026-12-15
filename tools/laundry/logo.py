from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
GREEN=((120,190,50),(40,120,30)); TEAL=((40,170,180),(15,105,125))
def grad(size,c1,c2):
    h=size[1]; t=np.linspace(0,1,h)[:,None,None]
    a=(np.array(c1)*(1-t)+np.array(c2)*t).astype(np.uint8); a=np.repeat(a,size[0],1)
    return Image.fromarray(a,"RGB").convert("RGBA")
def logo(fontpath, sz=150, parts=(("Lau",GREEN),("gend",TEAL)), skew=0.22, white=12, dark=4, upper_first=1.18, crop=True, canvas=None):
    f=ImageFont.truetype(fontpath,sz); fL=ImageFont.truetype(fontpath,int(sz*upper_first))
    D=ImageDraw.Draw(Image.new("L",(1,1)))
    W=int(sum(D.textlength(t,font=(fL if i==0 else f)) for i,(t,_) in enumerate(parts)))+200; H=int(sz*1.9)
    if canvas: W=canvas[0]-int(H*skew)
    fill=Image.new("RGBA",(W,H),(0,0,0,0)); mask=Image.new("L",(W,H),0); x=60; base=int(H*0.75)
    for i,(t,(c1,c2)) in enumerate(parts):
        ff=fL if i==0 else f
        if i==0 and t:  # huruf L lebih besar
            m=Image.new("L",(W,H),0); ImageDraw.Draw(m).text((x,base),t[0],font=fL,fill=255,anchor="ls")
            fill.paste(grad((W,H),c1,c2),(0,0),m); mask.paste(255,(0,0),m); x+=D.textlength(t[0],font=fL)-sz*0.04; t=t[1:]
        m=Image.new("L",(W,H),0); ImageDraw.Draw(m).text((x,base),t,font=f,fill=255,anchor="ls")
        fill.paste(grad((W,H),c1,c2),(0,0),m); mask.paste(255,(0,0),m); x+=D.textlength(t,font=f)
    def dil(m,r): return m.filter(ImageFilter.MaxFilter(2*r+1))
    wm=dil(mask,white); dm=dil(wm,dark)
    out=Image.new("RGBA",(W,H),(0,0,0,0))
    sh=Image.new("RGBA",(W,H),(0,0,0,0)); sh.paste((0,0,0,150),(6,10),dm); out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
    out.paste((20,60,70,255),(0,0),dm); out.paste((255,255,255,255),(0,0),wm); out.alpha_composite(fill)
    out=out.transform((W+int(H*skew),H),Image.AFFINE,(1,skew,-H*skew*0.0,0,1,0),Image.BICUBIC)
    return out.crop(out.getbbox()) if crop else out
if __name__=="__main__":
    import sys
    fs=[("squada-one/package/files/squada-one-latin-400-normal.woff","Squada"),("teko/package/files/teko-latin-700-normal.woff","Teko"),("anton/package/files/anton-latin-400-normal.woff","Anton"),("saira-extra-condensed/package/files/saira-extra-condensed-latin-900-normal.woff","Saira XC 900"),("russo-one/package/files/russo-one-latin-400-normal.woff","Russo")]
    sheet=Image.new("RGBA",(1000,260*len(fs)),(200,215,225,255)); d=ImageDraw.Draw(sheet)
    for i,(p,n) in enumerate(fs):
        lg=logo("fonts/"+p); lg.thumbnail((900,220)); sheet.alpha_composite(lg,(40,20+i*260)); d.text((10,i*260+5),n,fill="black")
    sheet.convert("RGB").save("logocmp.jpg")
