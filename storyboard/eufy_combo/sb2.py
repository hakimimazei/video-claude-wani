import base64, sys
D = sys.argv[1]; OUT = sys.argv[2]
def img(n): return 'data:image/jpeg;base64,' + base64.b64encode(open(f'{D}/m_{n}.jpg', 'rb').read()).decode()
S = [
("✂", "DIBUANG", "—", "0.0–14.1s", "", "Wani masuk frame, berdiri senyap, keluar-masuk semula (tiada suara 14s).", "—", "—", "Buang 14.1s. Video terus mula bila Wani bercakap."),
("1", "HOOK", "0.0 – 3.6s", "14.1–17.7s", "hook", "Wani senyum pegang S1 Pro, bottle washer depan.", "“Hai korang, kali ini Wani nak bagi harga special untuk…”", "<b>“2 barang Eufy”</b> + “yang tak menyesal beli 🤍” pop masuk dalam 0.1s pertama.", "Zoom punch 118%→100% (laju) untuk hook, kemudian zoom in perlahan."),
("2", "Zoom: Bottle Washer", "3.6 – 5.2s", "17.7–19.3s", "bw", "<b>Zoom fokus</b> ke bottle washer (crop 4K).", "“…bottle washer combo…”", "Label putih “🍼 Bottle Washer”.", "Zoom laju 0.22s masuk tepat bila sebut nama."),
("3", "Zoom: Eufy S1 Pro", "5.2 – 6.2s", "19.3–20.35s", "s1", "<b>Zoom/pan fokus</b> ke beg Eufy S1 Pro.", "“…dengan Eufy S1 Pro.”", "Label putih “🤍 Eufy S1 Pro”.", "Pan laju dari washer ke S1 Pro, kemudian zoom out laju balik ke muka."),
("4", "Logo LIVE", "6.2 – 10.2s", "20.35–24.3s", "live", "Bercakap, pegang beg.", "“Korang kena masuk live Wani pada 1 December pukul 8 malam.”", "Logo <b>● LIVE @tnnursyazwani</b> · “Selasa, 1 Dis · 8 malam” (bunga 🌸).", "Pop-in bounce. Zoom in perlahan."),
("5", "Perkataan satu-satu #1", "10.2 – 15.8s", "24.3–29.9s", "promo1", "Bercakap, tangan bergerak.", "“Dalam tu ada banyak sangat <b>free gift</b>, ada <b>voucher</b>, and yang paling best ada <b>flash sale</b>.”", "Pill pink muncul satu-satu tepat masa disebut: 🎁 FREE GIFT (11.9s) → 🎫 VOUCHER (12.6s) → ⚡ FLASH SALE (14.9s). Disclaimer kecil bawah kanan.", "Zoom laju kecil setiap kali pill masuk."),
("6", "Flash sale 15 minit", "15.8 – 20.4s", "29.9–34.5s", "flash", "Bercakap.", "“Sampai dapat harga dalam masa 15 minit tu memang sangat-sangat bertuah lah.”", "“Flash sale 15 minit je ⏰”", "Zoom in perlahan."),
("7", "Perkataan satu-satu #2", "20.4 – 24.8s", "34.5–38.95s", "promo2", "Bercakap, tunjuk.", "“Dapat lagi <b>harga murah</b>, dapat <b>free gift</b>, dapat join <b>giveaway</b>.”", "💸 HARGA MURAH (21.4s) → 🎁 FREE GIFT (22.4s) → 🎉 GIVEAWAY (23.7s), satu-satu.", "Zoom laju pada “harga murah”."),
("8", "Soalan", "24.8 – 27.0s", "39.1–41.3s", "survey", "Bercakap (jeda pendek 0.15s dibuang).", "“So kalau siapa-siapa dah lama survey…”", "“Dah lama survey? 👀”", "Jump-cut + zoom in perlahan."),
("9", "B-roll: kedua-dua produk", "27.0 – 29.1s", "41.45–43.5s", "bw2", "<b>Fade putih 0.6s</b> → crop bottle washer, kemudian pan ke S1 Pro.", "“…<b>bottle washer</b> dan juga <b>breast pump</b>…”", "“🍼 Bottle Washer” → “🤍 Eufy S1 Pro” ikut masa disebut.", "Zoom fokus kali kedua. Cut terus balik ke muka."),
("10", "Kalendar LIVE", "29.1 – 34.4s", "43.5–48.6s", "cta", "Bercakap, pegang beg.", "“…korang wajib masuk live Wani pada pukul 8 malam 1 December. Okey…”", "Card kalendar: <b>DEC 1 SELASA</b> · “LIVE 🔔 @tnnursyazwani” · “Selasa, 1 Dec · 8:00 PM”.", "Card pop-in bounce + <b>🔔 bunyi loceng</b> ‘ding-ding’ (dengar sample di atas). Kekal sampai hujung."),
("11", "Penutup", "34.4 – 36.2s", "48.6–50.65s", "end", "Lambai & senyum.", "“…see you soon.”", "Kalendar kekal (ikut permintaan: kalendar paling last).", "Tamat sebelum Wani jalan keluar frame (buang 50.65s–hujung)."),
]
rows = ""
for n, t, o, src, im, vis, vo, txt, fx in S:
    cut = n == "✂"
    th = f'<img src="{img(im)}" alt="Babak {n}">' if im else '<div class="x">✂</div>'
    rows += f'''<article class="sc{' cut' if cut else ''}"><div class="th">{th}</div>
<div class="bd"><div class="hd"><span class="no">{n}</span><h3>{t}</h3><span class="tm">{o}</span></div>
<dl><dt>Sumber raw</dt><dd>{src}</dd><dt>Visual</dt><dd>{vis}</dd><dt>Suara</dt><dd><i>{vo}</i></dd><dt>Teks</dt><dd>{txt}</dd><dt>Effect</dt><dd>{fx}</dd></dl></div></article>'''
extra = f'''<div class="sum"><b>Zoom kedua (babak 9) — pan ke S1 Pro</b><br><img class="w" src="{img('s12')}" alt="Crop S1 Pro"></div>'''
bell = 'data:audio/wav;base64,' + base64.b64encode(open(f'{D}/bell.wav', 'rb').read()).decode()
html = f'''<!doctype html><html lang="ms"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Storyboard Eufy Combo Live</title><style>
:root{{--bg:#fbf7f8;--card:#fff;--ink:#222;--mut:#6b6b6b;--acc:#e0568c;--line:#eadfe3}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#17141a;--card:#221e25;--ink:#eee;--mut:#aaa;--acc:#ff7aa8;--line:#3a3340}}}}
body{{background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,sans-serif;margin:0;padding:24px 16px}}
main{{max-width:880px;margin:auto}}h1{{margin:0 0 4px}}.sub{{color:var(--mut);margin:0 0 20px}}
.sum{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 18px;margin-bottom:20px}}
.sum li{{margin:3px 0}}.sc{{display:flex;gap:16px;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px;margin-bottom:12px}}
.sc.cut{{opacity:.75;border-style:dashed}}.th img{{width:170px;border-radius:10px;display:block}}.x{{width:170px;height:70px;display:grid;place-items:center;font-size:30px;color:var(--acc)}}
.hd{{display:flex;align-items:center;gap:10px;flex-wrap:wrap}}.no{{background:var(--acc);color:#fff;border-radius:99px;min-width:28px;height:28px;padding:0 6px;display:grid;place-items:center;font-weight:700}}
h3{{margin:0;font-size:17px}}.tm{{margin-left:auto;color:var(--mut);font-variant-numeric:tabular-nums}}
dl{{display:grid;grid-template-columns:90px 1fr;gap:4px 10px;margin:10px 0 0}}dt{{color:var(--mut);font-size:13px}}dd{{margin:0}}
img.w{{width:200px;border-radius:10px;margin-top:8px}}
@media(max-width:600px){{.sc{{flex-direction:column}}.th img{{width:100%}}dl{{grid-template-columns:1fr}}}}
</style></head><body><main>
<h1>Storyboard — Eufy Combo · Live 1 Dis</h1><p class="sub">Draft v1 untuk review · gaya /videocarawani · 1080×1920 · 30fps · anggaran <b>±36s</b> (raw 54.6s)</p>
<div class="sum"><b>Ringkasan</b><ul>
<li><b>Hook</b> bila Wani mula bercakap: “2 barang Eufy yang tak menyesal beli 🤍”.</li>
<li><b>Zoom fokus produk</b> bila nama disebut: Bottle Washer (17.7s raw) & Eufy S1 Pro (19.4s raw), dan sekali lagi masa “bottle washer dan juga breast pump” (41.5s raw, dengan fade putih).</li>
<li><b>Logo LIVE @tnnursyazwani</b> · Selasa, 1 Dis · 8 malam — masa Wani sebut live kali pertama.</li>
<li><b>Perkataan satu-satu</b>: FREE GIFT → VOUCHER → FLASH SALE, kemudian HARGA MURAH → FREE GIFT → GIVEAWAY, muncul tepat masa disebut.</li>
<li><b>Kalendar paling last</b>: DEC 1 (Selasa) · 8:00 PM · Live @tnnursyazwani + bunyi loceng, kekal sampai lambai.</li>
<li><b>Dibuang ±18.6s</b>: 14.1s awal tanpa suara, jeda kecil (39.0s, 41.3s), Wani jalan keluar di hujung (50.65s→).</li>
<li><b>Grade (Cadangan):</b> Brightness +8 · Contrast −5 · Saturation +10 · Exposure +5 · Highlights −25 · Shadows +18 · Temperature +4 · Sharpen +12 · Fade +2. <b>Beauty:</b> Smooth 20 · Brighten 12 · Eye 7 (mockup di bawah dah guna grade ni).</li>
<li>Teks Fredoka, caption di y=330, jauh dari muka & butang TikTok. Disclaimer kecil “*Harga & promo ikut live, tertakluk stok” masa promo disebut. SFX hanya loceng; lagu letak sendiri di TikTok.</li>
<li><b>Sample bunyi loceng:</b><br><audio controls src="{bell}"></audio></li></ul></div>
{rows}
{extra}
</main></body></html>'''
open(OUT, 'w').write(html)
print('ok', len(html) // 1024, 'KB')
