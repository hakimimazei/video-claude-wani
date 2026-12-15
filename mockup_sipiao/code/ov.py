import os,re
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W="/tmp/claude-0/s/355661394792/scratchpad/sipiao/"
UP="/root/.claude/uploads/2e865d16-9975-506d-a62c-3c92472f9fee/"
KAL=W+"fonts/Kalam-Bold.ttf"; POP=W+"fonts/Poppins-Bold.ttf"; POPS=W+"fonts/Poppins-SemiBold.ttf"
YEL=(255,214,64); D=ImageDraw.Draw(Image.new("RGBA",(1,1)))
NUM=re.compile(r"(RM\d+\*?|\d+)")
def shadowtext(parts,font,pad=24,blur=6,sh_a=170):
    # parts: list of (text,color)
    widths=[D.textlength(t,font=font) for t,_ in parts]; tw=int(sum(widths))
    asc,desc=font.getmetrics(); h=asc+desc
    im=Image.new("RGBA",(tw+pad*2,h+pad*2),(0,0,0,0)); sh=im.copy()
    x=pad
    for (t,c),w in zip(parts,widths):
        ImageDraw.Draw(sh).text((x+2,pad+4),t,font=font,fill=(0,0,0,sh_a)); x+=w
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    sh2=Image.new("RGBA",im.size,(0,0,0,0)); x=pad
    for (t,c),w in zip(parts,widths):
        ImageDraw.Draw(sh2).text((x+1,pad+2),t,font=font,fill=(0,0,0,120)); x+=w
    im.alpha_composite(sh2.filter(ImageFilter.GaussianBlur(1.5))); x=pad
    for (t,c),w in zip(parts,widths):
        ImageDraw.Draw(im).text((x,pad),t,font=font,fill=c); x+=w
    return im
def cap(txt,sz=58):
    f=ImageFont.truetype(KAL,sz)
    parts=[(p,YEL if NUM.fullmatch(p) else (255,255,255)) for p in NUM.split(txt) if p]
    return shadowtext(parts,f)
def title_img(txt,sz=84):
    return shadowtext([(txt,(255,255,255))],ImageFont.truetype(POP,sz),blur=7,sh_a=190)
def disclaimer():
    f=ImageFont.truetype(POPS,24)
    return shadowtext([("*Harga tertakluk kepada promosi semasa",(255,255,255,235))],f,pad=12,blur=3,sh_a=200)
def sparkle(sz=70):
    im=Image.new("RGBA",(sz,sz),(0,0,0,0)); d=ImageDraw.Draw(im); c=sz/2
    pts=[(c,0),(c+sz*.1,c-sz*.1),(sz,c),(c+sz*.1,c+sz*.1),(c,sz),(c-sz*.1,c+sz*.1),(0,c),(c-sz*.1,c-sz*.1)]
    d.polygon(pts,fill=(255,255,255,255))
    glow=im.filter(ImageFilter.GaussianBlur(6)); out=Image.new("RGBA",im.size,(0,0,0,0))
    out.alpha_composite(glow); out.alpha_composite(glow); out.alpha_composite(im); return out
# feedback crops (box in 920-wide coords of screenshots)
SHOT={"Hn":("c812b9ec-image.png",(18,535,902,1008)),
      "ma":("031c312e-image.png",(18,718,902,1200)),
      "Mx":("fcd76582-image.png",(18,618,902,1135))}
def card(key,width=780):
    f,(a,b,c,d)=SHOT[key]; im=Image.open(UP+f).convert("RGBA"); k=im.width/920
    cr=im.crop((int(a*k),int(b*k),int(c*k),int(d*k)))
    if key=="Hn":  # buang baris "code"
        top=im.crop((int(a*k),int(535*k),int(c*k),int(622*k))); body=im.crop((int(a*k),int(678*k),int(c*k),int(d*k)))
        cr=Image.new("RGBA",(top.width,top.height+body.height),"white"); cr.paste(top,(0,0)); cr.paste(body,(0,top.height))
    p=Image.new("RGBA",(cr.width+30,cr.height+40),"white"); p.paste(cr,(15,20)); cr=p
    cr=cr.resize((width,int(width*cr.height/cr.width)),Image.LANCZOS)
    r=28; m=Image.new("L",cr.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,cr.width-1,cr.height-1),r,fill=255)
    pad=30; out=Image.new("RGBA",(cr.width+pad*2,cr.height+pad*2),(0,0,0,0))
    sh=Image.new("L",out.size,0); ImageDraw.Draw(sh).rounded_rectangle((pad,pad+8,pad+cr.width,pad+cr.height+8),r,fill=110)
    out.paste((0,0,0,255),(0,0),sh.filter(ImageFilter.GaussianBlur(12)))
    out.paste(cr,(pad,pad),m); return out
