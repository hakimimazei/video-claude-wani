import sys; exec(open(sys.argv[1]+"/code/mock.py").read()); v=sys.argv[2]
import numpy as np,wave
exec(open(W+"/code/sfx.py").read().split("demo=mix")[0].replace("W=sys.argv[1];",""))
END=dur(v); FPS=30; Wd,Ht=1080,1920
def O(t):
    r=out(v,t)
    if r is None: raise SystemExit(f"{v}: {t} jatuh dalam bahagian dipotong")
    return r
L=[]; SFX=[]   # L: (x,y,rgb,alpha,start,end,fade_in,rise)
def layer(draw,a,b,fi=.22,rise=26,fo=.18):
    c=Image.new("RGBA",(Wd,Ht),(0,0,0,0)); draw(c); bb=c.getbbox(); p=np.asarray(c.crop(bb)).astype(np.float32)
    L.append((bb[0],bb[1],p[...,:3],p[...,3:]/255,a,min(b,END),fi,rise,fo))
def cap(a,b,*parts,em=None): layer(lambda c:text(c,[(t.lstrip("!"),YE if t[0]=="!" else WH) for t in parts],540,1090,58,em=em),O(a),O(b))
def imgs(items,b):
    n=len(items); w=300; g=24; x0=(1080-(n*w+(n-1)*g))//2 if n<3 else 66; e=O(b)
    for i,(k,lab,a) in enumerate(items):
        x=x0+i*(w+g)
        def f(c): paste(c,card(Image.open(IMG[k]),w,250),x,190); text(c,[(lab,WH)],x+w/2,482,46)
        layer(f,O(a),e); SFX.append((O(a),ding,.30))
    note("*Gambar rambut sekadar hiasan",items[0][2],b)
def note(s,a,b): layer(lambda c:text(c,[(s,WH)],500,1510,28),O(a),O(b),rise=0)
def price(a,b): note("*Harga tertakluk pada promosi semasa & boleh berubah",a,b)
def fbk(a,b): layer(lambda c:paste(c,feedback(),40,220),O(a),O(b),.25,40); SFX.append((O(a),ding,.36))
def title(a,b,l1,l2):
    a,b=O(a),O(b); n=len(l1)+len(l2); step=.95/n; f=font("Kalam-Bold.ttf",68)
    x1=540-D.textlength(l1,font=f)/2; x2=540-(D.textlength(l2,font=f)+74)/2
    def part(k,last):
        def g(c):
            for s,x,y,col in((l1[:k],x1,1062,WH),(l2[:max(0,k-len(l1))],x2,1142,YE)):
                if s: text(c,[(s,col)],x+D.textlength(s,font=f)/2,y,68,"Kalam-Bold.ttf")
            if last: e=emoji("✨",60); c.alpha_composite(e,(int(x2+D.textlength(l2,font=f)+12),1112))
        return g
    for k in range(1,n+1):
        s=a+(k-1)*step; last=k==n; layer(part(k,last),s,b if last else s+step,0,0,.18 if last else 0)
        if (l1+l2)[k-1]!=" ": SFX.append((s,click(),.9))
    SFX.append((a+.95,tring,.42))
def reveal(a_list,b,words):
    f=font("Fredoka.ttf",58); full="".join(w for w,_ in words); x=540-D.textlength(full,font=f)/2
    for (w,col),a in zip(words,a_list):
        xx=x; tw=D.textlength(w,font=f); layer(lambda c:text(c,[(w,col)],xx+tw/2,1090,58),O(a),O(b)); x+=tw
if v=="A":
    imgs([("kering","Kering",4.36),("bercabang","Bercabang",5.40),("rosak","Rosak",6.38)],8.7)
    title(8.86,11.40,"Treatment Rambut","Kering & Rosak")
    cap(11.46,13.00,"1 kotak ada ","!4 tube"); cap(13.10,14.48,"Seminggu ","!1 tube"," je",em="🗓️")
    cap(22.15,25.75,"!96%"," setuju lepas pakai...")
    imgs([("lurus","Makin lurus",25.84),("lembut","Makin lembut",27.22)],32.7); imgs([("sihat","Lagi sihat",35.34)],40.4)
    fbk(41.2,45.0); cap(41.7,43.94,"Sebulan dah nampak ","!kesan")
    price(45.0,51.64); cap(45.06,47.1,"Harga biasa ","!RM100++"); cap(49.9,51.64,"Tak sampai ","!RM50",em="💸")
    cap(60.0,62.59,"Tekan ","!beg kuning",em="👇")
if v=="B":
    imgs([("kering","Kering",5.40),("bercabang","Rosak",6.28),("rosak","Mengerbang",7.10)],9.1)
    cap(11.14,13.5,"Habis ","!beribu",", tak jadi apa",em="😩")
    title(14.20,17.40,"No More","Rambut Rosak")
    imgs([("lurus","Lurus",17.50),("lembut","Lembut",18.72)],24.5)
    cap(25.0,27.6,"Ada ","!20 Amino Peptides")
    price(30.2,37.3); cap(34.28,36.9,"Tak sampai ","!RM40",em="💸")
    cap(40.6,42.2,"Seminggu ","!1 tube"," je",em="🗓️"); cap(42.9,45.5,"!4 tube"," tahan sebulan")
    imgs([("lurus","Makin lurus",48.26),("sihat","Makin sihat",49.66),("lembut","Makin lembut",50.78)],56.4)
    fbk(56.8,61.4); price(62.1,63.84); cap(62.16,63.84,"Bawah ","!RM40",em="👇")
if v=="C":
    cap(3.64,6.2,"Menyesal tak kenal ","!awal-awal",em="😭"); cap(6.86,9.2,"Pergi salon habis ","!beribu",em="💸")
    title(15.95,18.50,"Rahsia Rambut","Lembut & Lurus")
    price(17.54,20.6); cap(18.54,20.6,"Tak sampai ","!RM50",em="💸")
    cap(20.84,22.09,"1 kotak ada ","!4 tube"); cap(23.2,25.2,"Seminggu ","!1 tube"," je",em="🗓️")
    imgs([("lembut","Makin lembut",28.38),("sihat","Makin sihat",30.04),("lurus","Makin lurus",32.10)],39.6)
    cap(40.08,43.2,"Sapu masa ","!rambut basah",em="💦"); cap(43.48,45.4,"Tunggu ","!15 minit",em="⏰"); cap(45.54,46.9,"Lepas tu ","!mandi",em="🚿")
    fbk(47.1,62.6); cap(47.76,50.0,"Terus rasa ","!lembut"); cap(63.4,64.99,"Tengok ","!beg kuning",em="👇")
if v=="D":
    imgs([("lurus","Lurus",2.08),("sihat","Cantik",3.28),("lembut","Lembut",4.28)],6.2)
    title(6.75,11.75,"Silk Press","Treatment Rambut")
    cap(11.94,13.97,"1 kotak ada ","!4 tube"); cap(16.5,18.3,"Pergi salon habis ","!beribu",em="💸")
    price(19.2,21.14); cap(19.5,21.14,"Tak sampai ","!RM50",em="💰"); cap(30.0,32.6,"Ada ","!20 Amino Peptides")
    fbk(41.6,46.0); reveal([42.92,43.72,44.50],45.9,[("Lembut, ",WH),("sihat, ",WH),("segar",YE)])
    imgs([("kering","Kering",47.50),("rosak","Rosak",48.48),("bercabang","Bercabang",49.30)],51.1)
    cap(51.64,53.2,"Seminggu ","!1 tube"," je",em="🗓️"); cap(53.84,56.2,"!4 tube"," tahan sebulan")
    price(56.7,61.19); cap(58.1,60.5,"Harga ","!sedekah"," je",em="🥹"); cap(61.9,65.54,"Tekan ","!beg kuning",em="👇")
# audio
raw=subprocess.run(["ffmpeg","-v","error","-i",f"{W}/raw/{v}.mov","-vn","-ac","2","-ar",str(R),"-f","s16le","-"],stdout=subprocess.PIPE,check=True).stdout
a=np.frombuffer(raw,"<i2").reshape(-1,2).astype(np.float32)/32768; seg=[]; fd=int(.012*R)
ranges=[(round(s*FPS),round(e*FPS)) for s,e in CUTS[v]]
for s,e in ranges:
    x=a[s*R//FPS:e*R//FPS].copy(); r=np.linspace(0,1,fd)[:,None]; x[:fd]*=r; x[-fd:]*=r[::-1]; seg.append(x)
m=np.concatenate(seg)*.85
for t,s,g in SFX: i=int(t*R); n=min(len(s),len(m)-i); m[i:i+n]+=(s[:n]*g)[:,None]
w=wave.open(f"{W}/out/{v}.wav","wb"); w.setparams((2,2,R,0,"NONE","")); w.writeframes((np.clip(m,-.98,.98)*32767).astype("<i2").tobytes()); w.close()
# video (hflip supaya tulisan kotak boleh dibaca)
sel="+".join(f"between(n,{s},{e-1})" for s,e in ranges)
dec=subprocess.Popen(["ffmpeg","-v","error","-threads","2","-i",f"{W}/raw/{v}.mov","-an","-vf",f"fps=30,select='{sel}',setpts=N/30/TB,hflip,format=rgb24","-f","rawvideo","-"],stdout=subprocess.PIPE)
enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-i",f"{W}/out/{v}.wav","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-c:v","libx264","-preset","fast","-crf","22","-maxrate","4500k","-bufsize","9000k","-threads","2","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",f"{W}/out/{v}.mp4"],stdin=subprocess.PIPE)
k=0
while True:
    b=dec.stdout.read(Wd*Ht*3)
    if len(b)<Wd*Ht*3: break
    f=np.frombuffer(b,np.uint8).reshape(Ht,Wd,3).copy(); t=k/FPS+1e-4
    for x,y,rgb,al,s,e,fi,rise,fo in L:
        if s<=t<e:
            p=min(1,(t-s)/fi) if fi else 1; q=1-(1-p)**3; op=q*(min(1,(e-t)/fo) if fo else 1); yy=y+int(rise*(1-q)); h,wd=al.shape[:2]; h=min(h,Ht-yy)
            r=f[yy:yy+h,x:x+wd].astype(np.float32); A=al[:h]*op; f[yy:yy+h,x:x+wd]=(r+(rgb[:h]-r)*A).astype(np.uint8)
    enc.stdin.write(f.tobytes()); k+=1
enc.stdin.close(); enc.wait(); dec.wait(); print(v,k,"frames",round(k/30,2),"s", "jangka",round(END,2))
