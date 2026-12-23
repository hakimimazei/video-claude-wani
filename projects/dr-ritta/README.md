# Dr Ritta (7 video)
Status: user dah lulus; render: `python3 tools/ritta.py <WORK> <no> render`. Tajuk mula ditaip masa user sebut "ubat gigi Dr Ritta" (title_at).
- Raw: Drive folder `1F6YELOOn1d0r9B86A6853ZxT5dnELhC3`. v1-v7 = 7 fail .mov ikut susunan nama, v8 = IMG_1066 (overlay), fb1-5 = IMG_8134-8138.
- Config: `config.py`. Storyboard: `python3 tools/ritta.py <WORK> <no>`. Bunyi: `python3 tools/make_tring.py out.wav [gain]` (diukur daripada video Sakura siap; tring bila tajuk habis ditaip, ding bila feedback keluar).
- `w/face<n>.json` = [[masa,x,y,w,h],...] kotak muka (YuNet, setiap 10 frame, skala 1080x1920); `w/v<n>.wav` = audio mono 16k.
- Gaya: Kalam Bold putih + bayang, tiada kotak, senarai tepi satu-satu, disclaimer bila sebut harga.
