import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D=sys.argv[1]
def F(sz,w='Bold'):
    f=ImageFont.truetype('/root/.fonts/Fredoka.ttf',sz)
    try: f.set_variation_by_name(w)
    except Exception: pass
    return f
EM=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',109)
def emoji(ch,size):
    im=Image.new('RGBA',(136,128),(0,0,0,0));ImageDraw.Draw(im).text((0,0),ch,font=EM,embedded_color=True)
    im=im.crop(im.getbbox());return im.resize((int(size*im.width/im.height),size),Image.LANCZOS)
def shadow_text(img,xy,txt,f,fill='white',anchor='mt',stroke=3):
    sh=Image.new('RGBA',img.size,(0,0,0,0));d=ImageDraw.Draw(sh)
    d.text((xy[0]+3,xy[1]+5),txt,font=f,fill=(0,0,0,150),anchor=anchor);sh=sh.filter(ImageFilter.GaussianBlur(5))
    img.alpha_composite(sh);ImageDraw.Draw(img).text(xy,txt,font=f,fill=fill,anchor=anchor,stroke_width=stroke,stroke_fill=(60,40,40))
def headline(img,txt,y,em=None,size=64):
    f=F(size);shadow_text(img,(540,y),txt,f)
    if em:
        w=ImageDraw.Draw(img).textlength(txt,font=f);e=emoji(em,size+6);img.alpha_composite(e,(int(540+w/2+12),y-4))
def box(img,lines,x,y,w,title=None):
    lh=62;h=lh*len(lines)+44+(60 if title else 0)
    sh=Image.new('RGBA',img.size,(0,0,0,0));ImageDraw.Draw(sh).rounded_rectangle((x+4,y+8,x+w+4,y+h+8),28,fill=(0,0,0,70));img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d=ImageDraw.Draw(img);d.rounded_rectangle((x,y,x+w,y+h),28,fill=(255,255,255,245))
    yy=y+24
    if title: d.text((x+28,yy),title,font=F(44),fill=(230,90,140));yy+=60
    for l in lines:
        img.alpha_composite(emoji('✅',38),(x+26,yy+6));d.text((x+76,yy),l,font=F(38,'SemiBold'),fill=(25,25,25));yy+=lh
    fl=emoji('🌸',62);img.alpha_composite(fl,(x+w-44,y-26))
def pill(img,txt,y,bg=(230,90,140),em=None):
    f=F(48);d=ImageDraw.Draw(img);w=d.textlength(txt,font=f)+(70 if em else 0)+70
    x=int(540-w/2);d.rounded_rectangle((x,y,x+w,y+86),43,fill=bg+(255,))
    if em: img.alpha_composite(emoji(em,50),(x+32,y+18))
    d.text((x+(102 if em else 35),y+16),txt,font=f,fill='white')
def cal(img,y):
    d=ImageDraw.Draw(img); x0,w,h=150,780,250
    sh=Image.new('RGBA',img.size,(0,0,0,0));ImageDraw.Draw(sh).rounded_rectangle((x0+4,y+10,x0+w+4,y+h+10),34,fill=(0,0,0,80));img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d.rounded_rectangle((x0,y,x0+w,y+h),34,fill=(255,255,255,250))
    cx,cw=x0+26,200
    d.rounded_rectangle((cx,y+24,cx+cw,y+h-24),22,fill=(255,255,255),outline=(225,225,225),width=3)
    d.rounded_rectangle((cx,y+24,cx+cw,y+84),22,fill=(235,60,80)); d.rectangle((cx,y+60,cx+cw,y+84),fill=(235,60,80))
    d.text((cx+cw//2,y+54),'DEC',font=F(38),fill='white',anchor='mm')
    d.text((cx+cw//2,y+150),'1',font=F(104),fill=(30,30,30),anchor='mm')
    tx=cx+cw+30
    d.text((tx,y+36),'LIVE',font=F(40),fill=(235,60,80))
    img.alpha_composite(emoji('🔔',44),(tx+108,y+36))
    d.text((tx,y+88),'@tnnursyazwani',font=F(48),fill=(25,25,25))
    d.text((tx,y+156),'1 Dec · 8:00 PM',font=F(42,'SemiBold'),fill=(90,90,90))
    img.alpha_composite(emoji('🌸',62),(x0+w-46,y-24))
def disc(img,txt):
    ImageDraw.Draw(img).text((1040,1640),txt,font=F(24,'Medium'),fill=(255,255,255,230),anchor='rs',stroke_width=2,stroke_fill=(0,0,0,140))
def L(n):return Image.open(f'{D}/{n}.png').convert('RGBA')
def save(img,n):img.convert('RGB').resize((432,768),Image.LANCZOS).save(f'{D}/m_{n}.jpg',quality=88)
i=L('g_1.6');headline(i,'Eufy S1 Pro',150,'🤍',78);shadow_text(i,(540,250),'wearable pump + charging case',F(40,'SemiBold'));save(i,'hook')
i=L('g_3.5');headline(i,'Tengah cari pump best?',160,'👀',62);save(i,'q')
i=L('g_7.0');headline(i,'Try Eufy S1 Pro',160,'✨',64);save(i,'name')
i=L('g_11.0');box(i,['Charging case','Apps control','Wearable','Hospital grade suction'],555,300,500,'Eufy S1 Pro');save(i,'box')
i=L('crop_16.0');headline(i,'Set je, auto run ikut custom',150,'📱',56);save(i,'broll1')
i=L('g_36.0');headline(i,'Dah lama survey pump?',160,'👀',62);save(i,'survey')
i=L('crop_41.0');headline(i,'+ Bottle Washer',150,'🍼',66);save(i,'broll2')
i=L('g_45.0');pill(i,'Harga combo kasih sayang',150,em='💗');disc(i,'*Harga & promo ikut live, tertakluk stok');save(i,'combo')
i=L('g_52.0');cal(i,120);save(i,'cta')
i=L('g_55.6');save(i,'end')
for t in ['3.5']:
    a=Image.open(f'{D}/raw_{t}.png').resize((432,768));b=Image.open(f'{D}/g_{t}.png').resize((432,768))
    c=Image.new('RGB',(876,768),'white');c.paste(a,(0,0));c.paste(b,(444,0));c.save(f'{D}/m_grade.jpg',quality=88)
