import numpy as np
from PIL import Image, ImageDraw, ImageFilter
def polycut(src,poly,out,boost=1.4):
    im=Image.open(src).convert("RGBA")
    m=Image.new("L",im.size,0); ImageDraw.Draw(m).polygon([(x*2,y*2) for x,y in poly],fill=255); m=m.filter(ImageFilter.GaussianBlur(2))
    a=np.array(im).astype(float); al=np.clip(a[...,3]*boost,0,255)*(np.array(m)/255.0)
    a[...,3]=al; o=Image.fromarray(a.astype(np.uint8)); o=o.crop(o.getbbox()); o.save(out); return o
polycut("cut/g_79.5_cut.png",[(70,232),(120,185),(168,163),(250,188),(300,262),(305,300),(340,305),(375,350),(398,412),(390,465),(340,512),(290,520),(250,500),(200,470),(178,420),(140,402),(118,385),(75,310)],"cut/P_pink.png")
polycut("cut/g_98.0_cut.png",[(98,322),(120,295),(330,228),(398,232),(418,300),(425,378),(388,392),(380,470),(300,518),(215,548),(140,525),(112,470)],"cut/P_paci.png")
S=Image.new('RGBA',(1500,700),(60,160,220,255));x=10
for n in ['green','pink','paci']:
  im=Image.open(f'cut/P_{n}.png');im.thumbnail((480,680));S.alpha_composite(im,(x,10));x+=495
S.convert('RGB').save('cut/P_all.jpg')
