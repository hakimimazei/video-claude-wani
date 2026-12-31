import sys; exec(open(sys.argv[1]+"/code/mock.py").read()); v=sys.argv[2]
def cap(*parts,em=None,y=1090,sz=58): return lambda c:text(c,[(t,YE if t.startswith("!") else WH) if 0 else (t.lstrip("!"),YE if t[0]=="!" else WH) for t in parts],540,y,sz,em=em)
def title(l1,l2,em): 
    def f(c): text(c,[(l1,WH)],540,1062,68,"Kalam-Bold.ttf"); text(c,[(l2,YE)],540,1142,68,"Kalam-Bold.ttf",em=em)
    return f
def im(*it): return lambda c:(images(c,it),disc(c,ai=True))
def fb(c): paste(c,feedback(),40,220)
def pr(c): disc(c,price=True)
TR="taip + TRINGGG"; DG="ding setiap satu"; N=""
B=dict(
A=[(7.4,[im(("kering","Kering"),("bercabang","Bercabang"),("rosak","Rosak"))],DG),(9.5,[title("Treatment Rambut","Kering & Rosak","✨")],TR),(12.0,[cap("1 kotak ada ","!4 tube")],N),(13.9,[cap("Seminggu ","!1 tube"," je",em="🗓️")],N),(23.9,[cap("!96%"," setuju lepas pakai...")],N),(28.2,[im(("lurus","Makin lurus"),("lembut","Makin lembut"))],DG),(35.9,[im(("sihat","Lagi sihat"))],DG),(43.0,[fb,cap("Sebulan dah nampak ","!kesan")],"ding (feedback)"),(46.5,[cap("Harga biasa ","!RM100++"),pr],N),(50.9,[cap("Tak sampai ","!RM50",em="💸"),pr],N),(60.9,[cap("Tekan ","!beg kuning",em="👇")],N)],
B=[(8.2,[im(("kering","Kering"),("bercabang","Rosak"),("rosak","Mengerbang"))],DG),(12.6,[cap("Habis ","!beribu",", tak jadi apa",em="😩")],N),(14.8,[title("No More","Rambut Rosak","✨")],TR),(19.2,[im(("lurus","Lurus"),("lembut","Lembut"))],DG),(25.9,[cap("Ada ","!20 Amino Peptides")],N),(35.2,[cap("Tak sampai ","!RM40",em="💸"),pr],N),(41.5,[cap("Seminggu ","!1 tube"," je",em="🗓️")],N),(44.8,[cap("!4 tube"," tahan sebulan")],N),(51.2,[im(("lurus","Makin lurus"),("sihat","Makin sihat"),("lembut","Makin lembut"))],DG),(58.8,[fb],"ding (feedback)"),(63.0,[cap("Bawah ","!RM40",em="👇"),pr],N)],
C=[(4.9,[cap("Menyesal tak kenal ","!awal-awal",em="😭")],N),(8.4,[cap("Pergi salon habis ","!beribu",em="💸")],N),(16.9,[title("Rahsia Rambut","Lembut & Lurus","✨")],TR),(18.9,[cap("Tak sampai ","!RM50",em="💸"),pr],N),(21.8,[cap("1 kotak ada ","!4 tube")],N),(24.6,[cap("Seminggu ","!1 tube"," je",em="🗓️")],N),(33.2,[im(("lembut","Makin lembut"),("sihat","Makin sihat"),("lurus","Makin lurus"))],DG),(42.3,[cap("Sapu masa ","!rambut basah",em="💦")],N),(44.8,[cap("Tunggu ","!15 minit",em="⏰")],N),(46.0,[cap("Lepas tu ","!mandi",em="🚿")],N),(48.9,[fb,cap("Terus rasa ","!lembut")],"ding (feedback)"),(64.2,[cap("Tengok ","!beg kuning",em="👇")],N)],
D=[(4.7,[im(("lurus","Lurus"),("sihat","Cantik"),("lembut","Lembut"))],DG),(7.7,[title("Silk Press","Treatment Rambut","✨")],TR),(12.6,[cap("1 kotak ada ","!4 tube")],N),(17.9,[cap("Pergi salon habis ","!beribu",em="💸")],N),(20.5,[cap("Tak sampai ","!RM50",em="💰"),pr],N),(31.0,[cap("Ada ","!20 Amino Peptides")],N),(44.6,[fb,cap("Lembut, sihat, ","!segar")],"ding (feedback)"),(49.6,[im(("kering","Kering"),("rosak","Rosak"),("bercabang","Bercabang"))],DG),(52.5,[cap("Seminggu ","!1 tube"," je",em="🗓️")],N),(55.6,[cap("!4 tube"," tahan sebulan")],N),(58.9,[cap("Harga ","!sedekah"," je",em="🥹"),pr],N),(64.6,[cap("Tekan ","!beg kuning",em="👇")],N)])[v]
cw,chh,hd=432,768,52; o=Image.new("RGB",(cw*4+50,(chh+hd+10)*3+10),(250,246,240)); d=ImageDraw.Draw(o); f=font("Fredoka.ttf",25)
for i,(t,ops,sfx) in enumerate(B):
    c=frame(v,t)
    for op in ops: op(c)
    x=10+(i%4)*(cw+10); y=10+(i//4)*(chh+hd+10); n=out(v,t); assert n is not None,(v,t)
    d.text((x+6,y+hd/2),f"0:{int(n):02d}"+(f"  |  {sfx}" if sfx else ""),font=f,fill=(70,45,30),anchor="lm")
    o.paste(c.convert("RGB").resize((cw,chh),Image.LANCZOS),(x,y+hd))
o.save(f"{W}/preview/video_{v}.jpg",quality=90)
