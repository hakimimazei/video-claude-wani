# Setup edit video review (Wani)

Balas dalam Bahasa Melayu santai. Ikut skill `videozainur` untuk asas, dan peraturan di bawah ni **mengatasi** skill tu kalau bercanggah.

## Peraturan subtitle (WAJIB)
- **Satu jenis subtitle sahaja dalam satu masa.** Jangan letak dua jenis serentak.
- User minta **"subtitle pop up"** → buat pop-up sahaja (atas kepala). **Jangan** letak subtitle bawah.
- User minta **"subtitle"** → buat subtitle bawah sahaja. **Jangan** letak pop-up.
- Kalau tak jelas yang mana satu, tanya dulu.

## Gaya yang user suka (setup "Paruu P16 Pro v2")
- Font: **Baloo 2** bold (`fonts/Baloo2.ttf`).
- **Pop-up** (atas kepala, y ≈ 300–420 pada 1080x1920; jangan tutup muka):
  - Pill putih bulat, tulisan hitam + emoji berwarna (✅ ❌ 👜 🔋 🤫), atau
  - Tajuk besar putih dengan bayang lembut (tiada outline) untuk point utama: nama produk, "Hospital Grade Suction", "Silent".
  - Keluar **satu-satu**, fade + naik sikit (0.25s). Senarai bertingkat boleh (cth. Bukan RM1000 ❌ / RM800 ❌ ...).
  - Keluar **tepat masa user sebut** (guna word timestamps transkrip).
  - Tiada animasi lain kecuali diminta.
- **Subtitle bawah** (y ≈ 1400): Baloo 2 ExtraBold 60px, putih, outline hitam tebal, 3–5 perkataan satu chunk, jangan pecahkan frasa (cth. "Paruu P16 Pro", "first time mom", "pouch bag"). Kata kunci warna kuning (#FFD640).
- Betulkan ejaan Whisper: "posh bag" → "pouch bag", "paru" → "Paruu".
- Jangan tambah dakwaan yang user tak sebut.

## Aliran kerja
1. Download raw dari Drive: `https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t`.
2. Semak: ffprobe + contact sheet bertanda masa.
3. Transkrip: `pip install faster-whisper` (user dah izinkan), `tools/transcribe.py` (large-v3-turbo, bahasa `ms`, word timestamps).
4. Render: `tools/render_template.py` (edit senarai pop-up / subtitle ikut peraturan di atas). Output 1080x1920, 30fps, H.264 CRF 22 + AAC, bawah 30MB.
5. Kalau user kata "jangan render, nak review dulu" → hantar mockup still sahaja.
6. Semak frame setiap pop-up/subtitle sebelum hantar.

## Gaya "Laugend Laundry Pods" (user suka — santai, caption kecil)
Guna bila user minta gaya ni / video Laugend. Skrip: `tools/laundry/` (`eng.py` font+intro, `cfg.py` saiz/timing, `render.py`, `mock.py`). Font: `fonts/p700.woff`, `fonts/p800.woff` (Poppins), `fonts/SquadaOne.woff` (logo).
- **Intro** (typing huruf satu-satu, 14 huruf/s, bunyi "tringgg" bila habis taip, ±2.8s):
  - Baris atas "Laundry Pods": Poppins ExtraBold **84px** (±55% lebar skrin), putih, outline biru gelap #0C264A, bayang lembut. Baseline y=350.
  - Baris bawah "Laugend": ikut logo plastik — Squada One **115px**, condong, "Lau" hijau, "gend" teal, outline putih + gelap. Mesti **lebih kecil** dari baris atas. Atas logo y=357.
- **Caption point** — tiada kotak, Poppins putih + outline biru gelap + bayang lembut + emoji:
  - Point besar **60px** ExtraBold; point biasa **48px** Bold; senarai bertingkat **48px** Bold.
  - Baris y = 300 / 360 / 418 / 476 (boleh kena tudung sikit). Keluar satu-satu tepat masa disebut, fade + naik 0.25s.
  - **Kedudukan WAJIB berselang: kiri / kanan / atas** — jangan semua atas. Sisi kiri/kanan sebelah muka (x tepi ±14px, y ≈ 480–700), teks panjang pecah 2 baris ("1 pod =\n4kg baju"). Senarai bertingkat elok di kiri (y 480/540/600/660). Elak tutup mata/muka & tangan pegang produk. Item cfg: `(teks, emoji, saiz, y, mula, tamat, "L"/"R"/"C")`.
- User nak video nampak rilex — **jangan besarkan caption**.
- Overlay B-roll (cth. buih banyak): penuh skrin ±3s masa user sebut, suara jalan terus.
- Cut senyap/delay sahaja; kalau tiada delay biarkan.
- **Pop-up feedback pelanggan**: bila user sebut "feedback", pop kad review (screenshot user, crop, gambar profil reviewer ditutup putih) satu-satu, **susun atas-bawah tak bertindih** (tengah skrin y ≈ 450–1350, boleh tutup muka sekejap), setiap satu bunyi *ting*, semua kekal 2–3s lepas kad terakhir supaya sempat baca (`tools/laundry/fbk.py`). 2–3 kad, ±1s jarak. Jangan reka review.
- **Video gabungan** (bila user minta combine): `tools/laundry/combo.py` — pilih ayat lengkap dari beberapa raw (hook → masalah/feedback → 3in1/4kg → buih → kuantiti/kombo → CTA beg kuning), potong pada titik senyap (tak makan perkataan seterusnya), zoom selang 1.00/1.07 untuk sorok jump cut. ±45–50s.
