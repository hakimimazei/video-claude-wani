# Dr Ritta (7 video)
Status: user dah lulus; render: `python3 tools/ritta.py <WORK> <no> render`. Tajuk mula ditaip masa user sebut "ubat gigi Dr Ritta" (title_at).
- Raw: Drive folder `1F6YELOOn1d0r9B86A6853ZxT5dnELhC3`. v1-v7 = 7 fail .mov ikut susunan nama, v8 = IMG_1066 (overlay), fb1-5 = IMG_8134-8138.
- Config: `config.py`. Storyboard: `python3 tools/ritta.py <WORK> <no>`. Bunyi: `python3 tools/make_tring.py out.wav [gain]` (diukur daripada video Sakura siap; tring bila tajuk habis ditaip, ding bila feedback keluar).
- `w/face<n>.json` = [[masa,x,y,w,h],...] kotak muka (YuNet, setiap 10 frame, skala 1080x1920); `w/v<n>.wav` = audio mono 16k.
- Gaya: Kalam Bold putih + bayang, tiada kotak, senarai tepi satu-satu, disclaimer bila sebut harga.

## Pusingan 3 (user lulus, render penuh)
- User: caption jangan ke tepi. Semua point di TENGAH atas kepala, satu-satu. Tiada bunyi/teks sniff di V7.
- Whisper sembunyikan ayat yang diulang. Kalau satu perkataan "panjang" >1s, transkrip semula potongan pendek tu (jumpa V1 25.5s, V5 19s).
- Senyap >0.3s dikecilkan ke ~0.18s. Berasap = merokok, guna emoji rokok.
- "Bau longkang": teks spring + tona hijau + asap + lalat + bunyi `spring` (`tools/sfx.py`, disintesis sendiri).
- V3 guna `WORK/dl/gigi.png` (gambar gigi dari user, tak dicommit). V7 = sketsa (X, P, Z, S dalam config).
- Mockup bergerak: `python3 tools/ritta.py <WORK> 7 mockup` (540p, bertanda MOCKUP).
