import sys, os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
B="/tmp/claude-0/s/673961345388/scratchpad/"; FR=B+"fr/"; R=B+"raw/"; O=B+"mock/"; os.makedirs(O,exist_ok=True)
FONT="/home/user/video-claude-wani/fonts/Baloo2.ttf"
EMO=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",109)
W,H=1080,1920
def font(sz,w=800):
    f=ImageFont.truetype(FONT,sz); f.set_variation_by_axes([max(a['minimum'],min(a['maximum'],w)) for a in f.get_variation_axes()]); return f
def emoji(ch,size):
    im=Image.new("RGBA",(140,140),(0,0,0,0)); ImageDraw.Draw(im).text((0,0),ch,font=EMO,embedded_color=True)
    im=im.crop(im.getbbox()); return im.resize((size,int(size*im.height/im.width)),Image.LANCZOS)
def grade(im):  # warm, soft, sedikit pudar = rasa nostalgia
    im=im.convert("RGB"); im=ImageEnhance.Color(im).enhance(0.92); im=ImageEnhance.Contrast(im).enhance(0.94)
    r,g,b=im.split(); r=r.point(lambda v:min(255,int(v*1.04+6))); b=b.point(lambda v:int(v*0.95))
    im=Image.merge("RGB",(r,g,b))
    glow=im.filter(ImageFilter.GaussianBlur(18)); im=Image.blend(im,glow,0.18)
    return vignette(im)
def vignette(im):
    m=Image.new("L",(W//8,H//8),0); d=ImageDraw.Draw(m)
    for i in range(40): d.ellipse((-W//16+i,-H//16+i*1.3,W//8+W//16-i,H//8+H//16-i*1.3),fill=int(i*4.2))
    m=m.resize((W,H),Image.BILINEAR).filter(ImageFilter.GaussianBlur(30))
    dark=Image.new("RGB",(W,H),(20,12,8)); return Image.composite(im,dark,m.point(lambda v:min(255,v+90)))
def cover(im,zoom=1.0,cx=0.5,cy=0.5):
    im=ImageOps.exif_transpose(im).convert("RGB"); s=max(W/im.width,H/im.height)*zoom
    im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    x=int((im.width-W)*cx); y=int((im.height-H)*cy); return im.crop((x,y,x+W,y+H))
def blurfill(im,scale_w=1.0):  # landscape -> vertical: latar kabur + video tengah
    im=ImageOps.exif_transpose(im).convert("RGB"); bg=cover(im).filter(ImageFilter.GaussianBlur(40)); bg=ImageEnhance.Brightness(bg).enhance(0.75)
    w=int(W*scale_w); h=int(im.height*w/im.width); fg=im.resize((w,h),Image.LANCZOS)
    bg.paste(fg,((W-w)//2,(H-h)//2)); return bg
def title(txt,sz=80,em=None,w=800):
    f=font(sz,w); D=ImageDraw.Draw(Image.new("RGBA",(1,1))); bb=D.textbbox((0,0),txt,font=f); tw=bb[2]-bb[0]; es=int(sz*0.85)
    cw=tw+80+(es+14 if em else 0); ch=int(sz*1.8)
    im=Image.new("RGBA",(cw,ch),(0,0,0,0)); sh=Image.new("RGBA",(cw,ch),(0,0,0,0))
    ImageDraw.Draw(sh).text((40+3,ch/2+5),txt,font=f,fill=(0,0,0,170),anchor="lm"); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(im).text((40,ch/2),txt,font=f,fill="white",anchor="lm")
    if em: e=emoji(em,es); im.alpha_composite(e,(40+tw+14,(ch-e.height)//2))
    return im
def put_c(base,img,y,alpha=1.0):
    if alpha<1: a=img.split()[3].point(lambda v:int(v*alpha)); img=img.copy(); img.putalpha(a)
    base.alpha_composite(img,((W-img.width)//2,y))
def polaroid(path,maxw=560,maxh=640,rot=0):
    im=ImageOps.exif_transpose(Image.open(path)).convert("RGB"); im.thumbnail((maxw,maxh),Image.LANCZOS); im=grade_small(im)
    p=18; card=Image.new("RGBA",(im.width+2*p,im.height+2*p+40),(255,253,248,255)); card.paste(im,(p,p))
    card=card.rotate(rot,resample=Image.BICUBIC,expand=True)
    sh=Image.new("RGBA",(card.width+60,card.height+60),(0,0,0,0)); a=card.split()[3]
    blk=Image.new("RGBA",card.size,(0,0,0,120)); blk.putalpha(a.point(lambda v:v*120//255)); sh.alpha_composite(blk,(30,40)); sh=sh.filter(ImageFilter.GaussianBlur(14))
    sh.alpha_composite(card,(30,30)); return sh
def grade_small(im):
    im=ImageEnhance.Color(im).enhance(0.95); r,g,b=im.split(); r=r.point(lambda v:min(255,int(v*1.03+5))); return Image.merge("RGB",(r,g,b.point(lambda v:int(v*0.96))))
def sparkles(base,n=26,seed=1):
    import random; random.seed(seed); d=ImageDraw.Draw(base)
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); dl=ImageDraw.Draw(lay)
    for _ in range(n):
        x,y=random.randint(0,W),random.randint(0,H); r=random.choice([2,3,4,6])
        dl.ellipse((x-r,y-r,x+r,y+r),fill=(255,240,200,random.randint(90,200)))
    lay=lay.filter(ImageFilter.GaussianBlur(1.5)); base.alpha_composite(lay)
def arrow_note(base,txt):
    f=font(34,600); d=ImageDraw.Draw(base); bb=d.textbbox((0,0),txt,font=f)
    d.rounded_rectangle((20,H-90,40+bb[2],H-30),radius=14,fill=(0,0,0,150)); d.text((30,H-60),txt,font=f,fill=(255,230,120),anchor="lm")

# posisi pop-up: (fail, arah masuk, x-tengah, y-tengah, rotasi)
FW=[(R+"fw/8e21.jpg","kiri",330,560,-6),(R+"fw/6664.jpg","kanan",760,760,5),(R+"fw/ef7c.jpg","bawah",540,1330,-3),(R+"fw/8aaf.jpg","atas",300,1120,4)]
MAIN=[(R+"main/IMG_7983.JPG","kiri",320,520,-5),(R+"main/IMG_8001.JPG","kanan",700,380,4),(R+"main/IMG_7993.JPG","bawah",760,1050,6),(R+"main/IMG_8009.JPG","atas",360,1180,-4),
      (R+"main/IMG_7989.JPG","kiri",330,560,-4),(R+"main/b589.jpg","kanan",760,720,5),(R+"main/IMG_8004.JPG","bawah",520,1380,-3),(R+"main/4e94.jpg","atas",300,1100,3),
      (R+"main/IMG_7997.JPG","kiri",320,600,-5),(R+"main/IMG_8002.JPG","kanan",760,760,4),(R+"main/adaf.jpg","bawah",540,1320,-2),(R+"main/IMG_7980.JPG","atas",540,820,0)]
def popbg(path):
    bg=cover(Image.open(path)).filter(ImageFilter.GaussianBlur(45)); bg=ImageEnhance.Brightness(bg).enhance(0.7)
    return vignette(bg).convert("RGBA")
def pop_frame(items,bgpath,k,prog=1.0,head=None,big_last=False):
    """k = bilangan gambar yang sudah keluar; gambar ke-k sedang masuk (prog 0..1)"""
    base=popbg(bgpath); sparkles(base,30,k)
    for i,(p,arah,cx,cy,rot) in enumerate(items[:k]):
        mw,mh=(960,720) if (big_last and i==len(items)-1) else (600,700)
        card=polaroid(p,mw,mh,rot)
        t=1.0 if i<k-1 else prog; e=1-(1-t)**3
        off={"kiri":(-900,0),"kanan":(900,0),"atas":(0,-1100),"bawah":(0,1100)}[arah]
        x=int(cx-card.width/2+off[0]*(1-e)); y=int(cy+170-card.height/2+off[1]*(1-e))
        if i<k-1 and i<k-3: card=ImageEnhance.Brightness(card).enhance(0.85)
        base.alpha_composite(card,(x,y))
    if head: put_c(base,head,90)
    return base

def save(im,n,note=None):
    im=im.convert("RGBA")
    if note: arrow_note(im,note)
    im.convert("RGB").save(O+n+".jpg",quality=90); return O+n+".jpg"

if __name__=='__main__':
    out=[]
    # S1: First week of school - pop-up 4 gambar
    hd=title("First week of school",78,"🎒")
    for k,pr in [(1,0.55),(2,1.0),(3,0.6),(4,1.0)]:
        out.append(save(pop_frame(FW,R+"fw/8e21.jpg",k,pr,hd),f"S1_{k}",f"0:0{k} · gambar {k} masuk dari {FW[k-1][1]}"))
    # S2: slow-mo budak lambai tangan
    f=grade(cover(Image.open(FR+"a2.jpg"))).convert("RGBA"); out.append(save(f,"S2",'0:06 · slow-mo 0.6x "hai!" (first week)'))
    # S3: peralihan
    f=grade(cover(Image.open(FR+"a3.jpg"))); f=Image.blend(f,Image.new("RGB",(W,H),(255,250,242)),0.55).convert("RGBA")
    put_c(f,title("Dan hari ni...",84),860); out.append(save(f,"S3","0:12 · fade putih + teks"))
    # S4: pantai (landscape -> blur fill, zoom 1.35)
    f=grade(blurfill(Image.open(FR+"b1.jpg"),1.45)).convert("RGBA"); sparkles(f,18,4); out.append(save(f,"S4","0:14 · pantai, slow-mo 0.7x"))
    # S5: menari slow-mo
    f=grade(cover(Image.open(FR+"c1.jpg"),1.05)).convert("RGBA"); out.append(save(f,"S5","0:20 · menari, slow-mo 0.5x"))
    # S6: senyum
    f=grade(cover(Image.open(FR+"d1.jpg"),1.05,0.5,0.4)).convert("RGBA"); out.append(save(f,"S6","0:24 · senyum, slow-mo 0.5x"))
    # S7: pop-up 12 gambar (3 gelombang x 4)
    hd2=title("Kenangan kita",76,"🤍")
    for wv in range(3):
        it=MAIN[wv*4:wv*4+4]
        for k,pr in [(2,0.5),(4,1.0)]:
            out.append(save(pop_frame(it,it[0][0],k,pr,hd2 if wv==0 else None,big_last=(wv==2)),f"S7_{wv+1}_{k}",f"0:{28+wv*4+k-1} · set {wv+1}, gambar {k} dari {it[k-1][1]}"))
    # S8: peluk cikgu
    f=grade(cover(Image.open(FR+"f1.jpg"),1.0)).convert("RGBA"); out.append(save(f,"S8","0:40 · peluk cikgu, slow-mo 0.6x"))
    im=Image.open(FR+"f2.jpg").crop((0,247,1206,1856)); f=grade(blurfill(im,1.0)).convert("RGBA"); out.append(save(f,"S8b","0:44 · peluk cikgu (close)"))
    # S9: gambar kumpulan lambai + penutup
    f=grade(blurfill(Image.open(FR+"h2.jpg"),1.55)).convert("RGBA"); sparkles(f,22,9)
    put_c(f,title("Terima kasih cikgu",84,"🤍"),300); put_c(f,title("& kawan-kawan",64,None,700),440)
    d=ImageDraw.Draw(f); d.rounded_rectangle((300,1500,780,1700),radius=30,outline=(255,230,120,220),width=4)
    d.text((540,1600),"ruang bulan & bintang",font=font(34,600),fill=(255,230,120),anchor="mm")
    out.append(save(f,"S9","0:50 · lambai bye + penutup"))
    # storyboard
    ths=[Image.open(p) for p in out]; tw,th=270,480; cols=7; rows=math.ceil(len(ths)/cols)
    sb=Image.new("RGB",(cols*tw,rows*th),(30,30,30))
    for i,t in enumerate(ths): sb.paste(t.resize((tw,th)),((i%cols)*tw,(i//cols)*th))
    sb.save(O+"storyboard.jpg",quality=88); print(len(out))
