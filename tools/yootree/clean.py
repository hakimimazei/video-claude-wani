import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
def clean(src,out,thr=110,crop=None):
    im=Image.open(src).convert("RGBA")
    if crop: im=im.crop(crop)
    a=np.array(im); al=a[...,3].astype(float)
    m=al>thr; lab,n=ndimage.label(m)
    if n>1:
        sizes=ndimage.sum(m,lab,range(1,n+1)); keep=np.argmax(sizes)+1; m=lab==keep
    m=ndimage.binary_fill_holes(m)
    mm=Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))
    # dalam objek: alpha penuh (supaya kaca tak lutsinar sangat), tepi lembut
    newa=np.maximum(np.array(mm).astype(float)*0.0+np.array(mm), 0)
    a[...,3]=np.clip(newa,0,255).astype(np.uint8)
    o=Image.fromarray(a); o=o.crop(o.getbbox()); o.save(out); return o
clean("cut/green51_isnet-general-use.png","cut/P_green.png")
clean("cut/g_79.5_cut.png","cut/P_pink.png")
clean("cut/g_98.0_cut.png","cut/P_paci.png")
