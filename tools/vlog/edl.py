# (clip, in, dur, transition-in)   cut|whip|zoom|flash
EDL=[
# --- OPENING / HOOK ---
("1109",7.3,2.7,"cut"),("1124",0.5,.65,"zoom"),("1171",24.6,.6,"cut"),("1124",64.3,.6,"cut"),("1161",13.6,.6,"cut"),("1146",2.0,.6,"cut"),("1174",18.6,.85,"cut"),
# --- PERJALANAN ---
("1109",0.4,1.9,"flash"),("1110",0.4,1.3,"cut"),("1111",3.9,2.0,"whip"),("1111",12.3,1.6,"cut"),("1112",1.0,2.4,"cut"),("1115",3.2,2.2,"cut"),
("1118",0.4,1.1,"whip"),("1119",5.0,1.2,"cut"),("1119",11.8,1.6,"cut"),
# --- PETROSAINS ---
("1120",0.6,1.8,"flash"),("1121",0.8,1.5,"cut"),("1124",0.2,4.2,"zoom"),("1124",10.3,1.8,"cut"),("1124",21.3,1.5,"whip"),
("1124",28.0,1.3,"cut"),("1124",33.0,1.5,"cut"),("1124",46.0,1.8,"cut"),("1124",56.5,4.2,"zoom"),
("1126",0.4,1.6,"cut"),("1127",2.6,1.4,"whip"),("1128",5.2,1.8,"cut"),("1129",0.2,1.5,"cut"),("1130",12.4,2.4,"cut"),
("1131",8.6,1.3,"whip"),("1132",0.3,1.8,"cut"),("1133",26.6,3.0,"cut"),("1134",13.8,2.6,"cut"),
("1135",3.0,1.5,"cut"),("1137",4.4,2.0,"cut"),
("1138",1.6,1.7,"whip"),("1140",1.0,1.2,"cut"),("1146",2.6,1.2,"cut"),("1147",16.9,1.4,"cut"),("1158",41.9,1.5,"cut"),
("1159",11.4,3.4,"zoom"),("1160",3.0,1.4,"cut"),
# --- DINO ---
("1161",1.0,1.3,"flash"),("1161",13.0,2.2,"cut"),("1162",0.3,1.2,"cut"),("1163",20.6,1.6,"cut"),("1164",10.2,1.0,"cut"),("1165",25.0,1.6,"cut"),
("1166",0.7,1.5,"whip"),("1167",3.0,1.5,"cut"),
# --- ANGIN ---
("1171",10.4,1.7,"zoom"),("1171",20.8,1.8,"cut"),("1171",40.0,1.5,"cut"),
("1172",1.6,.9,"cut"),("1173",3.0,.9,"cut"),("1174",4.6,1.3,"whip"),("1174",18.4,2.7,"cut"),
("1180",1.2,1.3,"whip"),("1180",16.2,1.1,"cut"),("1181",3.2,1.2,"cut"),("1181",10.0,1.3,"cut"),
("1182",2.4,1.5,"cut"),("1183",1.6,1.6,"cut"),("1184",12.8,1.4,"whip"),("1184",66.0,1.0,"cut"),("1184",58.5,1.6,"cut"),
("1185",2.0,1.8,"cut"),
# --- CLOSING ---
("1185",14.9,2.4,"flash"),("1115",9.0,4.4,"zoom"),
]

# skrip: (segmen mula, segmen akhir, teks) ; *kata* = kuning
CAP=[
(7,8,"Pagi ni kami gerak ke *KL!* 🚗"),(9,9,"Dah sampai, *jom masuk!* 👋"),(10,10,"Naik *lif* dulu"),(11,11,"Abang *pimpin tangan* adik 🥹"),(12,12,"*Hai* semua! 👋"),
(13,14,"*Suria KLCC*, meriah betul! ✨"),(15,15,"Muka tengah *loading...* 😂"),(16,16,"Sampai dah! *PETROSAINS* 🚀"),(17,17,"Singgah *kaunter tiket* 🎫"),
(18,18,"Belum masuk, dah *menari* 😂"),(19,19,"*Terowong neon* cantik sangat!"),(20,20,"First stop: *Sparkz* 💡"),(21,22,"Sains pun boleh jadi *seni* 🎨"),
(23,23,"*Tepuk* kuat-kuat! 👏"),(24,24,"*Bilik cermin*, kami ada berapa? 🤯"),(25,25,"*Susun* sama-sama 🧩"),(26,27,"*Konsert mini* dah bermula 🥁"),
(28,28,"Belajar pasal *jambatan* 🌉"),(29,29,"Kawan baru: *robot AI* 🤖"),(30,31,"*Big Machines*, tarik kuat-kuat! 💪"),(32,32,"Tarik tali, *naik ke atas!* 🙌"),
(33,33,"*Adik* pun nak naik jugak 😆"),(34,34,"Masuk *The Platform* 🚧"),(35,35,"Rasa macam *dalam laut* 🌊"),(36,36,"*Kereta F1* depan mata! 🏁"),
(37,39,"*Racer* kita tengah beraksi 🔥"),(40,40,"*Settle* satu race 😎"),(41,41,"*Pecahkan* semua belon! 🎯"),(42,42,"Panjat, *jangan tak panjat* 😆"),
(43,44,"Masuk *zaman dinosaur* 🦖"),(45,45,"*Besarnya* dia! 🦕"),(46,46,"Lalu *jambatan gantung* 😬"),(47,48,"Terokai *dunia purba* 🌿"),
(49,49,"*Geotime Diorama* 🌋"),(50,50,"Yang ni, *siapa berani?* 🌀"),(51,52,"Masuk *simulator angin* 💨"),(53,53,"Cecah *126.9 km/j!* 🤯"),
(54,55,"Pusing, pusing... *hilang!* 🌀"),(56,56,"Dapat *sentuh bulan* 🌕"),(57,57,"*Angkasawan kecil* kami 🚀"),(58,58,"*Hai*, robot! 🤖"),
(59,61,"Time *mewarna*, semua fokus 🎨"),(62,62,"*Main bola* atas lantai ⚽"),(63,63,"*Love* dari kami 🧡"),(64,65,"Hai *gajah & kenyalang* 🐘"),
(66,66,"Sehari *satu family* 🥰"),(67,67,"Bateri adik dah *low* 🔋"),(68,68,"Penat, tapi *happy!* 💛"),
]
