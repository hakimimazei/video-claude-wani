# (teks, x_anchor, align, y, mula, tamat)  -- masa ikut video ASAL (sebelum cut)
L,R=55,1025
A,B=600,665  # baris 1, baris 2
V1=dict(src="v1",font="kalam",intro=0.0,intro_y=250,end=40.7,cuts=[],items=[
 ("Hadiah untuk",L,"l",A,3.0,5.9),("baru bersalin",L,"l",B,3.7,5.9),
 ("Gift set",R,"r",A,6.7,9.1),("Yootree",R,"r",B,7.6,9.1),
 ("Sangat berguna",L,"l",A,9.2,10.8),
 ("2 botol",R,"r",A,10.9,13.4),("+ 1 pacifier",R,"r",B,12.3,13.4),
 ("3 in 1",L,"l",A,13.5,16.9),("Jimat poket",L,"l",B,15.0,16.9),
 ("Mampu milik",R,"r",A,17.0,21.9),
 ("1 botol 150ml",L,"l",A,24.0,27.8),("1 botol 90ml",L,"l",B,26.5,27.8),
 ("Sesuai untuk",R,"r",A,28.9,30.3),("newborn",R,"r",B,29.5,30.3),
 ("1 pacifier",R,"r",A,32.0,34.8),("+ box simpan",R,"r",B,33.4,34.8),
 ("Sesuai jadikan",L,"l",A,35.4,37.9),("hadiah",L,"l",B,37.1,37.9),
 ("Tekan beg kuning",R,"r",A,38.0,40.7),
])
V2=dict(src="v2",font="kalam",intro=1.6,intro_y=250,end=39.9,cuts=[(0,1.55)],items=[
 ("Hadiah untuk",R,"r",A,4.3,8.5),("baru bersalin",R,"r",B,6.9,8.5),
 ("Gift set",L,"l",A,9.4,11.8),("Yootree",L,"l",B,10.0,11.8),
 ("Sangat berguna",R,"r",A,11.9,13.1),
 ("2 botol",L,"l",A,13.2,15.7),("+ 1 pacifier",L,"l",B,14.5,15.7),
 ("Sangat berbaloi",R,"r",A,16.7,20.2),("1 harga = 3 barang",R,"r",B,18.0,20.2),
 ("Packaging",L,"l",A,21.6,23.8),("eksklusif",L,"l",B,22.2,23.8),
 ("Botol 150ml",R,"r",A,25.5,28.5),("Botol 90ml",R,"r",B,27.0,28.5),
 ("Pacifier",L,"l",A,29.8,32.7),("+ kotak",L,"l",B,30.8,32.7),
 ("Senang simpan",R,"r",A,31.7,32.7),
 ("Tak tahu nak",L,"l",A,35.0,36.6),("beli apa?",L,"l",B,35.4,36.6),
 ("Gift set",R,"r",A,37.1,38.5),("Yootree",R,"r",B,37.9,38.5),
 ("Tekan",R,"r",A,38.6,39.9),("beg kuning",R,"r",B,38.8,39.9),
])
# Unboxing: klip (mula,tamat,laju) dari raw; caption (teks,x,align,y,klip,offset_out_s,tamat_klip_atau_None)
V3=dict(src="v3",font="dmsans",intro=0.0,intro_y=330,clips=[
 (2.0,6.0,1.0),(25.0,33.0,1.5),(46.0,55.0,1.25),(76.0,86.0,1.25),
 (96.0,102.0,1.25),(112.0,120.0,1.25),(134.0,140.0,1.25),(151.0,156.0,1.0)],
 capsrc=[
 ("3 in 1 gift set",L,"l",1250,1,0.3,None),("2 botol",L,"l",1315,1,1.2,None),("+ 1 pacifier",L,"l",1380,1,2.0,None),
 ("Botol 150ml",R,"r",680,2,0.6,None),
 ("Botol 90ml",L,"l",640,3,0.6,None),
 ("1 pacifier",L,"l",640,4,0.4,5),
 ("+ kotak untuk simpan",L,"l",600,6,0.4,None),
 ("Sesuai jadikan hadiah",L,"l",700,7,0.4,None),
 ])
def v3_segments():
    seg=[]
    for i,(a,b,sp) in enumerate(V3["clips"]):
        if i==0: seg.append((i,a,b,1.5)); continue
        if b-a>4: seg+= [(i,a,a+1.2,2.0),(i,a+1.2,b-1.2,sp),(i,b-1.2,b,2.0)]
        else: seg.append((i,a,b,sp))
    return seg
def v3_build():
    seg=v3_segments(); st={};t=0
    for i,a,b,sp in seg:
        st.setdefault(i,t); t+=(b-a)/sp
    n=len(V3["clips"]); starts=[st[i] for i in range(n)]
    V3["end"]=t; ends=starts[1:]+[t]; it=[]
    for txt,x,al,y,c,off,ce in V3["capsrc"]:
        it.append((txt,x,al,y,starts[c]+off,ends[ce if ce is not None else c]-0.1))
    V3["items"]=it; V3["starts"]=starts; V3["seg"]=seg
v3_build()
