---
name: videocarawani
description: Edit video raw review produk (affiliate TikTok, menegak) ikut gaya Wani — grade "Cadangan" + beauty natural, caption kecil Fredoka, kotak manfaat bunga pink, fade putih ke B-roll crop 4K, zoom laju di poin penting, card kalendar LIVE dengan bunyi loceng. Guna bila user taip /videocarawani atau minta edit video ikut setting/gaya Wani yang lepas.
---

# videocarawani

Resepi edit yang user (Wani, TikTok @tnnursyazwani) dah luluskan untuk video Eufy S1 Pro (Nov 2026). Asas gaya: video rujukan cleanser (skill videozainur) + tweak di bawah. Balas dalam Bahasa Melayu santai.

## Aliran kerja (WAJIB ikut turutan)
1. **Dapatkan video**: link Google Drive awam boleh terus muat turun:
   `curl -sSL -o raw/x.mov "https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t"`
   Simpan dalam `raw/` (gitignored). Semak `ffprobe` (rotation, HDR/SDR, fps), `silencedetect`, contact sheet 1fps.
2. **Transcribe** dengan faster-whisper `small`, bahasa `ms`, word timestamps (`scripts/transcribe.py`, beri array numpy, bukan path — versi av tak serasi). Percuma, tiada servis berbayar.
3. **Titik potong tepat**: guna `scripts/cut_energy.py` (RMS 40ms). Potong di titik < -40 dB. Whisper word timing kabur — sentiasa sahkan dengan RMS & re-transcribe klip pendek bila ragu. Ambil take terakhir yang paling lancar bila ayat diulang.
4. **Storyboard dulu** (`scripts/mock.py` + `scripts/sb.py`): HTML dengan mockup frame setiap babak (sumber raw, visual, suara, teks, effect) + senarai bahagian dibuang. Hantar & **tunggu user review**.
5. **Preview grade** (gambar sahaja) bila user minta: raw vs setting vs cadangan + close-up beauty (`preview.py`, `variant.py`).
6. **Jangan render video sehingga user kata generate/proceed.** User suka review beberapa pusingan.
7. Render (`scripts/render.py` — template; ubah SEGS, cam(), senarai EL ikut video baru), semak frame setiap babak + loudness, hantar, commit ke branch.

## Grade (FINAL — "Cadangan" yang user pilih)
Skala ala CapCut: Brightness +8 · Contrast **−5** · Saturation **+10** · Exposure +5 · Highlights −25 · Shadows +18 · Temperature +4 · Sharpen +12 · Fade **+2**.
(Setting asal user: Contrast −12, Fade +4, Sat +5 → nampak terlalu pudar/matte; cadangan lebih "pop".) Kod: `grade.FINAL`.

## Beauty (kulit muka sahaja, natural)
Smooth 20 · Brighten 12 · Eye enhancement 7 (julat dibenarkan: Smooth 15–25, Brighten 10–15, Eye 5–10). Jangan terlalu tinggi — muka tak boleh nampak artificial. Mask = elips muka (Haar) × skin YCrCb, hanya ROI muka (laju). Tudung/produk tak terusik. Perlu `opencv-python-headless==4.10.0.84` (OpenCV 5 tiada CascadeClassifier).

## Format & pacing
- 1080×1920, 30fps, H.264 high CRF 17 preset slow maxrate 6M (≤30MB), AAC 192k, loudnorm −14 LUFS, TP −1.5.
- Sasaran ±35–40s untuk raw ±60s. Buang senyap, tersasul, ayat ulang, "okay" tergantung, jalan ke kamera di hujung.
- **Supaya menarik**: hook laju dalam 1s pertama (shot produk diayun masuk, laju 1.5x, zoom punch 118%→100%); jeda antara ayat ≤0.2s; visual bertukar setiap ±4–8s; teks pop-in.
- Zoom perlahan 100→106–108% masa bercakap; **zoom laju** (0.22s, +10%) pada: nama produk, spec utama (cth "hospital grade suction"), "harga kasih sayang"/harga.
- **Fade putih 0.6s** (0.3s masuk/keluar) sebelum B-roll; cut terus balik ke muka.
- **B-roll**: kalau tiada shot meja, crop dari footage 4K (close-up produk / mesin di belakang) dengan pan/zoom perlahan.

## Teks & grafik
- Font **Fredoka** Bold (variable; muat turun: `https://raw.githubusercontent.com/google/fonts/main/ofl/fredoka/Fredoka%5Bwdth%2Cwght%5D.ttf` → ~/.fonts). Emoji = Noto Color Emoji dirender sebagai PNG (Pillow), bukan drawtext.
- **Caption/headline**: putih, outline nipis coklat gelap + bayang lembut, **y=330px** (dari 1920; jangan lebih tinggi — user kata terlalu tinggi masa y=150). Pendek, poin penting sahaja (bukan subtitle penuh). Tiada "mamis" — terus ke soalan, cth "Tengah cari pump best? 👀".
- **Kotak manfaat**: kotak putih bucu bulat, tajuk pink (230,90,140), baris ✅ slide-in satu-satu ikut masa disebut, bunga 🌸 di bucu, x=590 y=330 w=470, font 35. Isi ikut kata-kata user sahaja.
- **Pill** pink untuk harga/promo + disclaimer kecil bawah kanan "*Harga & promo ikut live, tertakluk stok".
- **CTA live = card kalendar** (bukan teks "malam esok"): kalendar kecil header merah "DEC" + nombor tarikh, kanan: "LIVE 🔔", "@tnnursyazwani", "1 Dec · 8:00 PM" (tukar tarikh/masa ikut live). Pop-in bounce + **bunyi loceng ding-ding** (`scripts/bell.py`, vol 0.45) serentak. Ini satu-satunya SFX.
- **Babak akhir**: tiada teks "Bye bye" — clean shot lambai & senyum.
- Jauhkan teks dari muka, produk, butang kanan TikTok.

## Audio
Suara asal sahaja + highpass 80Hz + compressor ringan + loceng. Tiada lagu (user letak lagu trending sendiri dalam TikTok).

## Kejujuran
Jangan reka testimoni/hasil/dakwaan. Teks manfaat ikut apa user cakap. Kalau audio sebut "malam esok" tapi skrin tulis tarikh, ingatkan user tentang tarikh post.

## Prestasi render
Decode 4K → crop/scale (warpAffine) → grade+beauty dalam Pool(3) batch 12 → overlay → white fade → pipe ke ffmpeg. ±4 fps di 4 core (≈5 min untuk 38s). Jalankan di background, pantau log.
