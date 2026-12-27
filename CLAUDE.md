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

## Gaya vlog (skrip: `tools/vlog/`)
- Opening: tajuk menaip huruf satu-satu + bunyi keyboard, montaj laju 5-7 saat pertama. Lepas opening terus masuk cerita, jangan letak scene perjalanan/lif/tiket.
- **Transition senyap** (tiada whoosh atau sound effect).
- **Teks sikit sahaja**, di scene yang menarik, bukan setiap scene.
- **Closing bersih**, tiada caption atau tajuk.
