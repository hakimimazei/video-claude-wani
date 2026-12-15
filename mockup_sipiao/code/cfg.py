V={
1:dict(end=35.3,
 caps=[(1.2,4.1,"8 pek","L1"),(2.3,4.1,"Tak sampai RM30*","R1"),
       (4.6,6.9,"Jimat & berbaloi","T"),
       (9.4,12.2,"1 pek = 1000 helai","L1"),(12.2,15.5,"8 pek = 8000 helai","R1"),
       (19.9,22.2,"Sangat berkualiti","T"),
       (22.3,25.0,"Tak berhabuk","L1"),(23.2,25.0,"Tak berdebu","L2"),(24.0,25.0,"Tebal","L3"),
       (28.1,30.2,"Murah tapi berkualiti","T"),
       (30.1,33.7,"Tengok beg kuning","R1"),(31.8,33.7,"Bawah RM30*","R2"),
       (33.9,35.3,"Buat stok!","L1")],
 cards=[(15.6,19.3,"ma"),(25.0,28.0,"Hn")],
 disc=[(2.3,6.9),(31.8,35.3)]),
2:dict(end=37.5,
 caps=[(2.2,5.2,"Murah tapi berkualiti","T"),
       (3.2,6.6,"Tak berhabuk","L1"),(4.2,6.6,"Tak berdebu","L2"),(5.9,6.6,"Tebal","L3"),
       (7.5,10.2,"1 pek = 1000 helai","R1"),
       (10.2,14.7,"Beg kuning: 8 pek","L1"),(12.4,14.7,"8000 helai","L2"),
       (14.7,16.4,"Tak sampai RM30*","R1"),
       (19.5,26.4,"Kedai makan","L1"),(21.7,26.4,"Sekolah","L2"),(23.3,26.4,"Raya","L3"),(25.6,26.4,"Stok rumah","L4"),
       (28.8,30.6,"Brand Sipiao","T"),
       (32.8,37.5,"Check out beg kuning","T"),(35.8,37.5,"Takut sold out!","R1")],
 cards=[(16.4,19.4,"ma"),(26.4,28.8,"Mx"),(30.6,32.8,"Hn")],
 disc=[(14.7,19.4)]),
3:dict(end=42.1,
 caps=[(2.4,5.8,"Tak sampai RM30*","R1"),
       (6.0,8.8,"1 pek = 1000 helai","L1"),(8.9,11.3,"Harga combo 8 pek","R1"),
       (12.4,14.0,"8000 helai","L1"),(14.0,15.7,"Tak sampai RM30*","R1"),
       (15.7,17.0,"Harga tak masuk akal!","T"),
       (19.9,21.9,"Sangat berkualiti","T"),
       (22.0,24.7,"Tak berhabuk","L1"),(22.8,24.7,"Tak berdebu","L2"),(24.2,24.7,"Tebal","L3"),
       (27.3,30.8,"Kedai makan","R1"),(27.7,30.8,"Sekolah","R2"),(28.6,30.8,"Raya","R3"),
       (30.8,33.0,"Borong siap-siap","T"),
       (34.8,37.4,"Dapat 8 pek!","L1"),
       (37.5,42.1,"Tengok beg kuning","R1"),(39.8,42.1,"Harga promo*","R2"),
       (40.6,42.1,"Siapa cepat dia dapat!","T")],
 cards=[(17.0,19.9,"ma"),(24.5,27.3,"Hn"),(31.0,34.6,"Mx")],
 disc=[(2.4,5.8),(14.0,17.0),(39.8,42.1)]),
}
SEGS4=[(3,0.0,4.3),(2,0.0,8.55),(1,11.5,19.18),(2,18.4,26.5),(3,36.5,42.1)]
def make4():
    caps=[];disc=[];g=0.0
    for src,a,b in SEGS4:
        for t0,t1,txt,slot in V[src]["caps"]:
            if a<=t0<b: caps.append((t0-a+g,min(t1,b)-a+g,txt,slot))
        for t0,t1 in V[src]["disc"]:
            if a<=t0<b: disc.append((t0-a+g,min(t1,b)-a+g))
        g+=b-a
    # cards (global time): m**a selepas "8000 pieces", M* selepas list borong
    gC=4.3+8.55; gD=gC+7.68; gE=gD+8.1
    cards=[(gC+4.1,gD,"ma"),(gE,gE+3.0,"Mx")]
    return dict(end=g,caps=caps,cards=cards,disc=disc)
V[4]=make4()
