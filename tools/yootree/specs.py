# (teks, x_anchor, align, y, mula, tamat)  -- masa ikut video ASAL (sebelum cut)
L,R=55,1025
A,B=600,665  # baris 1, baris 2
V1=dict(src="v1",font="kalam",intro=0.0,intro_y=250,end=40.7,cuts=[],broll=[(50.3,52.3,23.9),(81.5,83.5,25.9),(118.8,120.3,31.4),(135.5,136.9,32.9)],
 pops=[("pink",400,975,1040,11.15,13.4,-1),("green",440,795,1010,10.9,13.4,-1),("paci",270,225,560,12.3,13.4,1)],items=[
 ("Hadiah untuk",L,"l",A,3.0,5.9),("baru bersalin",L,"l",B,3.7,5.9),
 ("Gift set",R,"r",A,6.7,9.1),("Yootree",R,"r",B,7.6,9.1),
 ("Sangat berguna",L,"l",A,9.2,10.8),
 ("2 botol",R,"r",A,10.9,13.4),("+ 1 pacifier",R,"r",B,12.3,13.4),
 ("3 in 1",L,"l",A,13.5,16.9),("Jimat poket",L,"l",B,15.0,16.9),
 ("Mampu milik",R,"r",A,17.0,21.9),
 ("Botol 150ml",R,"r",680,24.0,25.9),("Botol 90ml",L,"l",640,26.0,27.9),
 ("Sesuai untuk",R,"r",A,28.9,30.3),("newborn",R,"r",B,29.5,30.3),
 ("1 pacifier",L,"l",640,32.0,32.9),("+ box simpan",L,"l",600,33.4,34.8),
 ("Sesuai jadikan",L,"l",A,35.4,37.9),("hadiah",L,"l",B,37.1,37.9),
 ("Tekan beg kuning",R,"r",A,38.0,40.7),
])
V2=dict(src="v2",font="kalam",intro=1.6,intro_y=250,end=39.9,cuts=[(0,1.55)],broll=[(50.3,51.9,25.3),(81.5,83.2,26.9),(118.8,120.2,29.6),(135.5,137.85,31.0)],
 pops=[("pink",390,955,860,13.45,15.7,-1),("green",430,770,830,13.2,15.7,-1),("paci",260,850,1150,14.5,15.7,-1)],items=[
 ("Hadiah untuk",R,"r",A,4.3,8.5),("baru bersalin",R,"r",B,6.9,8.5),
 ("Gift set",L,"l",A,9.4,11.8),("Yootree",L,"l",B,10.0,11.8),
 ("Sangat berguna",R,"r",A,11.9,13.1),
 ("2 botol",L,"l",A,13.2,15.7),("+ 1 pacifier",L,"l",B,14.5,15.7),
 ("Sangat berbaloi",R,"r",A,16.7,20.2),("1 harga = 3 barang",R,"r",B,18.0,20.2),
 ("Packaging",L,"l",A,21.6,23.8),("eksklusif",L,"l",B,22.2,23.8),
 ("Botol 150ml",R,"r",680,25.6,26.9),("Botol 90ml",L,"l",640,27.0,28.6),
 ("Pacifier",L,"l",640,29.8,30.95),("+ kotak",L,"l",600,31.05,33.3),("Senang simpan",L,"l",665,31.7,33.3),
 ("Tak tahu nak",L,"l",A,35.0,36.6),("beli apa?",L,"l",B,35.4,36.6),
 ("Gift set",R,"r",A,37.1,38.5),("Yootree",R,"r",B,37.9,38.5),
 ("Tekan",R,"r",A,38.6,39.9),("beg kuning",R,"r",B,38.8,39.9),
])
# Unboxing: klip (mula,tamat,laju) dari raw; caption (teks,x,align,y,klip,offset_out_s,klip_tamat_atau_None)
V3=dict(src="v3",font="dmsans",intro=0.0,intro_y=330,clips=[
 (2.2,4.2,1.5),      # 0 kotak ditolak masuk
 (20.5,22.0,1.25),   # 1 buka penutup
 (25.5,28.5,1.25),   # 2 tray diangkat
 (50.3,52.3,1.0),    # 3 botol hijau (bahagian jelas)
 (61.0,62.6,1.0),    # 4 close-up puting
 (81.5,83.5,1.0),    # 5 botol pink
 (96.5,98.5,1.0),    # 6 kotak pacifier
 (102.0,103.6,1.0),  # 7 buka kotak pacifier
 (118.5,120.5,1.0),  # 8 pacifier
 (135.5,137.5,1.0),  # 9 tutup kotak
 (150.5,153.0,1.0),  # 10 shot akhir
 (172.0,173.6,1.25)],# 11 kotak ditolak keluar
 capsrc=[
 ("3 in 1 gift set",L,"l",1250,2,0.1,None),("2 botol",L,"l",1315,2,0.7,None),("+ 1 pacifier",L,"l",1380,2,1.3,None),
 ("Botol 150ml",R,"r",680,3,0.2,4),
 ("Botol 90ml",L,"l",640,5,0.2,None),
 ("1 pacifier",L,"l",640,6,0.2,8),
 ("+ kotak untuk simpan",L,"l",600,9,0.2,None),
 ("Sesuai jadikan hadiah",L,"l",700,10,0.2,11),
 ])
def v3_build():
    st=[];t=0
    for a,b,sp in V3["clips"]: st.append(t); t+=(b-a)/sp
    V3["end"]=t; ends=st[1:]+[t]; it=[]
    for txt,x,al,y,c,off,ce in V3["capsrc"]:
        it.append((txt,x,al,y,st[c]+off,ends[ce if ce is not None else c]-0.05))
    V3["items"]=it; V3["starts"]=st; V3["seg"]=[(i,a,b,sp) for i,(a,b,sp) in enumerate(V3["clips"])]
v3_build()
