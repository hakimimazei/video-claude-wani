import sys; sys.path.insert(0,"/tmp/claude-0/s/355661394792/scratchpad/code")
from ov import *
# slots: (anchor, x, y)  anchor l=left-align, r=right-align, c=center
SL={"L1":("l",50,930),"L2":("l",50,1015),"L3":("l",50,1100),"L4":("l",50,1185),
    "R1":("r",1030,930),"R2":("r",1030,1015),"R3":("r",1030,1100),"R4":("r",1030,1185),
    "T":("c",540,400)}
TITLE_Y=300
CARD_Y=1000
def build(cfg):
    items=[]  # dict(img,x,y,t0,t1,kind)
    for t0,t1,txt,slot in cfg["caps"]:
        im=cap(txt); a,x,y=SL[slot] if isinstance(slot,str) else slot
        if a=="r": x-=im.width
        if a=="c": x-=im.width//2
        items.append(dict(img=im,x=x,y=y,t0=t0,t1=t1,kind="cap"))
    for t0,t1,key in cfg["cards"]:
        im=card(key); items.append(dict(img=im,x=540-im.width//2,y=1560-im.height,t0=t0,t1=t1,kind="card"))
    di=disclaimer()
    for t0,t1 in cfg["disc"]:
        items.append(dict(img=di,x=1050-di.width,y=1560,t0=t0,t1=t1,kind="disc"))
    return items
TT="Tisu Gantung Sipiao"; T_START=0.15; T_CPS=0.055; T_END=2.8
def title_frame(t):
    n=int(max(0,(t-T_START))/T_CPS); full=n>=len(TT)
    txt=TT[:min(n,len(TT))]
    if t>T_END+0.3 or not txt: return None,None
    im=title_img(txt+("" if full or int(t*6)%2 else "|"))
    a=1.0 if t<T_END else max(0,1-(t-T_END)/0.3)
    return im,a
TYPE_DONE=T_START+T_CPS*len(TT)
def ease(u): return 1-(1-u)**3
def compose(base,items,t):
    fr=base.convert("RGBA")
    im,a=title_frame(t)
    if im:
        full=title_img(TT); x=540-full.width//2
        if a<1: im.putalpha(im.getchannel("A").point(lambda v:int(v*a)))
        fr.alpha_composite(im,(x,TITLE_Y))
        # blink sparkle after typing
        st=t-TYPE_DONE
        if 0<=st<0.7:
            s=1-abs(st-0.25)/0.45 if st<0.7 else 0; s=max(0,min(1,s))
            for sx,sy,sz in [(x+full.width-30,TITLE_Y+5,int(80*s)+1),(x+20,TITLE_Y+70,int(50*s)+1)]:
                sp=sparkle(max(2,sz)); fr.alpha_composite(sp,(sx-sz//2,sy-sz//2+20))
    for it in items:
        if not(it["t0"]<=t<it["t1"]): continue
        u=(t-it["t0"])/(0.25 if it["kind"]!="card" else 0.3); u=min(1,u)
        out=min(1,max(0,(it["t1"]-t)/0.2)); al=ease(u)*out
        img=it["img"]
        if it["kind"]=="card":
            s=0.85+0.15*ease(u); img=img.resize((int(img.width*s),int(img.height*s)),Image.LANCZOS)
            x=it["x"]+(it["img"].width-img.width)//2; y=it["y"]+(it["img"].height-img.height)//2
        else:
            x=it["x"]; y=it["y"]+int(18*(1-ease(u)))
        if al<1: img=img.copy(); img.putalpha(img.getchannel("A").point(lambda v:int(v*al)))
        fr.alpha_composite(img,(x,y))
    return fr
