# Setup vlog (Petrosains KLCC)
- `edl.py`: susunan klip (klip, mula, durasi, transition) + skrip teks `CAP`.
- `render.py`: render setiap potongan. `python3 work/render.py all`, atau `still 0,3,6 out.jpg` untuk mockup.
- `audio.py`: bunyi asal + SFX (keyboard, whoosh, pop, ding), semua dijana sendiri.

Folder kerja: `work/` (skrip ni) dan `dl/raw/IMG_xxxx.MOV`. Run dari folder induk.
Lepas tu concat `work/seg2/*.mp4` + `work/mix.wav` dengan ffmpeg.
