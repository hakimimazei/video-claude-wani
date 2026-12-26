"""Montage ramai klip + tajuk bahagian di atas (tiada subtitle bawah).
WORK=folder kerja (ada raw/IMG_xxxx.MOV). Output: WORK/out.mp4"""
import os,subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W=os.environ.get("WORK","./work"); HERE=os.path.dirname(os.path.abspath(__file__))
OUT=f"{W}/seg"; os.makedirs(OUT,exist_ok=True)
# bahagian: (tajuk, emoji, baris kecil, [(klip, mula, tempoh)])
SECTIONS=[
("Family Day di Kuantan","🍭","Kuantan's First Family Entertainment Hub",[(1028,1.9,1.2),(7847,0.2,1.0),(1051,5.8,1.2),(1054,12.0,1.0)]),
("Lollipop Playland","📍","by Funtasi Land|Level LG, Berjaya Megamall Kuantan",[(1022,1.0,1.3),(1025,0.8,2.8)]),
("Indoor Playground","🛝","6,000 sqft",[(1028,25.6,1.6),(1029,18.0,2.2),(1029,0.0,1.2),(7844,1.5,1.4),(1029,38.0,1.6),(1029,44.3,1.4),(7927,2.5,1.3),(1030,0.5,1.5),(1032,10.3,1.4),(7843,4.0,1.3),(1028,66.0,1.4)]),
("Snow House","❄️",None,[(1044,9.0,1.2),(1047,4.5,1.6),(7856,13.0,1.5),(7863,0.3,1.3),(1048,7.8,2.6),(7859,28.0,2.2),(1051,9.6,1.4)]),
("Mirror Maze","🪞",None,[(1052,15.5,1.5),(1054,21.2,1.4),(1053,6.0,1.4),(1052,84.6,1.4),(1053,42.0,1.2)]),
("Claw Machine","🧸",None,[(1058,16.8,1.6),(1058,23.8,1.3)]),
("Arcade Games","🎮",None,[(1028,33.6,1.4),(1057,3.6,1.3),(1055,1.4,1.3)]),
("9D Cinema","🎬",None,[(1035,2.0,1.5),(1059,13.0,2.0)]),
("Jom bawa family!","💛","Berjaya Megamall Kuantan, Level LG",[(7864,4.6,1.3),(1060,20.0,1.2),(1028,0.0,1.9)]),
]
# versi panjang (~1:32): VERSI=panjang
if os.environ.get("VERSI")=="panjang":
    CL=[
    [(1051,6.3,1.5),(1029,38.9,1.2),(7847,0.2,1.0),(1028,1.9,1.2)],
    [(1022,1.0,1.3),(1025,0.8,2.8)],
    # slide bulat atas->bawah, lompat ball pit, slide sama-sama, main pasir
    [(1028,25.6,1.8),(1029,18.0,2.4),(1029,33.9,7.0),(1029,42.13,3.5),(7846,3.0,4.0),(1032,7.0,4.6),(7844,0.0,3.2),(7927,2.5,1.8),(1030,0.5,1.8),(7843,4.0,1.5),(1028,66.0,1.8)],
    [(1044,9.0,1.5),(1047,4.5,2.0),(7856,12.8,2.5),(7863,0.0,4.0),(1048,8.3,6.2),(1050,1.6,5.0),(7859,27.6,4.0),(1051,9.6,1.3)],
    [(1052,15.5,1.5),(1054,21.2,1.8),(1053,6.0,1.8),(1052,84.6,1.8),(1053,42.0,1.2)],
    [(1058,16.8,1.6),(1058,23.8,1.3)],
    [(1028,33.6,1.4),(1057,3.2,1.8),(1055,1.4,1.3)],
    [(1035,2.0,1.5),(1059,13.0,2.0)],
    [(7864,4.6,1.3),(1060,20.0,1.2),(1028,0.0,1.9)]]
    SECTIONS=[(*x[:3],c) for x,c in zip(SECTIONS,CL)]
# versi 75s, momen paling happy: VERSI=happy
if os.environ.get("VERSI")=="happy":
    CL=[
    [(1048,9.0,1.5),(7847,2.8,1.0),(1032,8.1,1.0),(1028,1.9,1.1)],
    [(1024,20.8,1.4),(1025,0.8,2.4)],
    # slide bulat, slide sama-sama, pasir (Isa, Hayla), trampoline, ball pit
    [(1028,25.6,1.5),(1029,18.0,1.8),(1029,34.3,6.2),(7846,3.4,3.4),(1032,7.7,3.6),(7935,4.1,1.6),(1030,0.0,3.2),(1030,5.6,1.4),(1029,42.13,3.0)],
    # pintu masuk, suasana dalam, tarik Hayla, baring, gelongsor
    [(1047,2.6,1.8),(7851,11.6,3.4),(7864,2.6,3.7),(7863,1.0,2.0),(1048,8.6,5.6),(7859,28.0,3.4)],
    [(1052,15.5,1.3),(1054,21.2,1.5),(1053,6.0,1.5),(1052,84.6,1.5),(1053,42.0,1.1)],
    [(1058,16.8,1.4),(1058,23.8,1.2)],
    [(1028,33.6,1.3),(1057,3.2,1.4),(1055,1.4,1.2)],
    [(1035,2.0,1.3),(1059,13.0,1.6)],
    [(1060,20.0,1.2),(1028,0.0,1.9)]]
    SECTIONS=[(*x[:3],c) for x,c in zip(SECTIONS,CL)]
# vlog ~1:46 dengan VO (satu ayat satu scene): VERSI=vlog, kemudian tools/mix_vo.py
if os.environ.get("VERSI")=="vlog":
    V={x[0]:x for x in SECTIONS}
    SECTIONS=[
    ("Vlog Family Day","🍭",None,[(1028,0.0,3.9),(1024,19.8,4.0)]),
    (*V["Lollipop Playland"][:3],[(1025,0.5,4.0)]),
    (*V["Indoor Playground"][:3],[(1028,25.2,4.2),(1029,17.6,5.2),(1029,33.9,7.0),(1029,42.13,4.0),(7846,2.6,4.8),(1032,7.0,4.5),(1030,0.0,4.0),(1028,65.8,4.0)]),
    (*V["Snow House"][:3],[(1044,8.5,4.4),(7851,11.6,4.2),(7864,2.6,3.9),(7863,0.0,4.0),(1048,8.3,5.6),(1050,1.6,4.2),(7859,27.6,4.0)]),
    (*V["Mirror Maze"][:3],[(1052,14.6,3.5),(1053,5.0,4.2),(1052,84.4,4.0)]),
    (*V["Claw Machine"][:3],[(1058,16.8,3.8)]),
    (*V["Arcade Games"][:3],[(1028,32.4,4.0)]),
    (*V["9D Cinema"][:3],[(1059,12.0,3.8)]),
    ("Jumpa lagi!","👋",None,[(1060,18.6,4.1)])]
# vlog v2 ~1:45, tiada claw/arcade, snow & mirror maze lebih panjang: VERSI=vlog2
if os.environ.get("VERSI")=="vlog2":
    SECTIONS=[
    ("Vlog Family Day","🍭",None,[(1028,0.0,3.6)]),
    ("Lollipop Playland","📍","Kuantan",[(1025,0.5,4.2),(1024,19.8,3.4)]),
    ("Indoor Playground","🛝",None,[(1029,33.9,7.0),(7846,2.6,4.8),(1032,6.8,4.9),(1030,0.0,3.6),(1029,42.13,6.6),(1028,65.8,3.2)]),
    ("Snow House","❄️",None,[(1044,8.6,4.0),(1047,2.2,4.2),(7851,11.6,4.3),(7856,12.9,4.2),(7864,2.6,3.9),(7863,0.0,4.2),(1048,8.3,6.2),(1050,1.6,5.0),(1051,5.0,5.2)]),
    ("Mirror Maze","🪞",None,[(1052,14.6,3.0),(1053,5.0,4.4),(1054,10.0,4.2),(1052,83.4,4.4)]),
    ("9D Cinema","🎬",None,[(1059,12.0,3.9)]),
    ("Bye bye!","👋",None,[(1060,18.6,3.0)])]
AMB=os.environ.get("AMB","0.25")
RATE=os.environ.get("RATE","3700")
def font(sz,w):
    f=ImageFont.truetype(f"{HERE}/../fonts/Baloo2.ttf",sz); f.set_variation_by_axes([w]); return f
EMO=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",109)
def label(title,em,sub,path):
    im=Image.new("RGBA",(1080,330),(0,0,0,0)); d=ImageDraw.Draw(im); f=font(78,700)
    tw=d.textlength(title,font=f); e=Image.new("RGBA",(160,160),(0,0,0,0))
    ImageDraw.Draw(e).text((0,0),em,font=EMO,embedded_color=True); e=e.crop(e.getbbox()); e.thumbnail((68,68),Image.LANCZOS)
    x=(1080-tw-84)/2; d.text((x,70),title,font=f,fill="white",anchor="lm"); im.alpha_composite(e,(int(x+tw+20),int(66-e.height/2)))
    for i,s in enumerate((sub or "").split("|")): d.text((540,140+i*56),s,font=font(46,600),fill="white",anchor="mm")
    a=im.getchannel("A"); o=Image.new("RGBA",im.size,(0,0,0,0))
    for r,k in((14,.75),(4,.85)):
        s=Image.new("RGBA",im.size,(0,0,0,255)); s.putalpha(a.filter(ImageFilter.GaussianBlur(r)).point(lambda v:min(255,int(v*k*1.3)))); o.alpha_composite(s,(0,3))
    o.alpha_composite(im); o.save(path)
jobs=[];marks=[];t=0
for title,em,sub,clips in SECTIONS:
    a=t
    for n,s,d in clips: jobs.append((len(jobs),n,s,round(d*30))); t+=round(d*30)/30
    marks.append((title,em,sub,a,t))
def cut(j):
    i,n,s,fr=j; d=fr/30
    subprocess.run(["ffmpeg","-loglevel","error","-y","-threads","1","-ss",str(s),"-t",str(d+.3),"-i",f"{W}/raw/IMG_{n}.MOV","-map","0:v:0","-map","0:a:0",
     "-vf","fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,eq=brightness=0.015:saturation=1.05,format=yuv420p",
     "-af",f"aresample=48000,volume={AMB},apad,atrim=0:{d},afade=t=in:d=0.04,afade=t=out:st={d-.04}:d=0.04","-frames:v",str(fr),
     "-c:v","libx264","-preset","ultrafast","-crf","14","-threads","1","-c:a","pcm_s16le","-ac","2",f"{OUT}/{i:02}.mov"],check=True)
with ThreadPoolExecutor(4) as p: list(p.map(cut,jobs))
open(f"{OUT}/l.txt","w").write("".join(f"file '{j[0]:02}.mov'\n" for j in jobs))
args=["ffmpeg","-loglevel","error","-y","-f","concat","-i",f"{OUT}/l.txt"]; fc=[];prev="0:v"
for i,(ti,em,sub,a,b) in enumerate(marks,1):
    label(ti,em,sub,f"{OUT}/t{i}.png"); print(f"{a:5.1f}-{b:5.1f} {ti}"); d=b-a
    args+=["-loop","1","-framerate","30","-t",f"{d:.3f}","-i",f"{OUT}/t{i}.png"]
    fc+=[f"[{i}:v]format=rgba,fade=in:st=0:d=0.25:alpha=1,fade=out:st={d-.2:.3f}:d=0.2:alpha=1,setpts=PTS+{a:.3f}/TB[o{i}]",
         f"[{prev}][o{i}]overlay=0:'270+28*max(0,1-(t-{a:.3f})/0.25)':eof_action=pass[v{i}]"]; prev=f"v{i}"
args+=["-filter_complex",";".join(fc),"-map",f"[{prev}]","-map","0:a","-c:v","libx264","-preset",os.environ.get("PRESET","veryfast"),"-crf",os.environ.get("CRF","22"),"-maxrate",RATE+"k","-bufsize",str(int(RATE)*2)+"k","-pix_fmt","yuv420p","-r","30","-c:a","aac","-b:a","128k","-movflags","+faststart",f"{W}/out.mp4"]
subprocess.run(args,check=True)
