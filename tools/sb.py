import base64,sys
D=sys.argv[1];OUT=sys.argv[2]
def img(n): return 'data:image/jpeg;base64,'+base64.b64encode(open(f'{D}/m_{n}.jpg','rb').read()).decode()
S=[
("1","HOOK","0.0 – 0.9s","1.0–2.4s (laju 1.5x)","hook","Beg Eufy diayun masuk ke frame (dipercepat).","—","Headline <b>“Eufy S1 Pro 🤍”</b> pop masuk + sub kecil “wearable pump + charging case”.","Zoom punch 110%→100% (laju)."),
("2","Soalan pembuka","0.9 – 4.8s","2.4–6.3s","q","Pegang beg, cakap ke kamera.","“Ada tak mamis yang tengah cari pump yang best?”","Teks atas: “Tengah cari pump best? 👀”","Zoom in perlahan 100→108%."),
("3","Nama produk","4.8 – 7.5s","6.3–9.0s","name","Pegang beg.","“Apa kata korang try Eufy S1 Pro, sebab dia datang sekarang dengan…”","“Try Eufy S1 Pro ✨”","<b>Zoom laju</b> masa sebut nama produk (poin penting)."),
("4","Kotak manfaat","7.5 – 12.9s","9.0–14.4s","box","Pegang beg, mula buka.","“…charging case, ada apps control, wearable, hospital grade suction. Dia memang sangat sangat best…”","Kotak putih + bunga pink 🌸, baris ✅ pop masuk satu-satu ikut masa dia sebut.","<b>Zoom laju</b> pada “hospital grade suction”, kemudian zoom out perlahan."),
("5","B-roll pump","12.9 – 17.4s","14.4–19.9s","broll1","<b>Fade putih 0.6s</b> → close-up crop 4K (pump + case terbuka).","“…dan mudah. Korang set je, nanti dia akan run ikut apa yang kita dah custom tu.”","“Set je, auto run ikut custom 📱”","Pan perlahan ke arah case. Cut terus balik ke muka."),
("✂","DIBUANG","—","19.9–34.5s","","“and yang bestnya lagi… okay custom tu… kalau… kalau…” + senyap ~3s + ayat ‘kalau korang dah lama survey pump’ diulang 2 kali.","—","—","Buang ~14.6s (tersasul, senyap, repeat). Ambil take terakhir yang paling lancar."),
("6","Hook kedua","17.4 – 21.9s","34.5–39.0s","survey","Pegang pump cup + case, kemudian tutup case.","“Kalau korang dah lama sangat survey pump, apa kata korang beli sekarang dengan bottle washer…”","“Dah lama survey pump? 👀”","Cut terus (jump-cut) + zoom in perlahan."),
("7","B-roll bottle washer","21.9 – 25.0s","39.0–42.1s","broll2","<b>Fade putih 0.6s</b> → crop 4K ke mesin bottle washer belakang.","“…sebab dalam live Wani malam esok…”","“+ Bottle Washer 🍼”","Zoom in perlahan ke mesin."),
("8","Harga combo","25.0 – 30.7s","42.1–47.8s","combo","Cut balik ke muka, pegang beg.","“…korang akan dapat harga combo ni, memang harga kasih sayang, tak pernah dibuat oleh anchor.”","Pill pink “💗 Harga combo kasih sayang” + disclaimer kecil bawah kanan.","<b>Zoom laju</b> pada “harga kasih sayang”."),
("✂","DIBUANG","—","47.8–49.0s","","“okay” + jeda.","—","—","Buang 1.2s."),
("9","CTA live","30.7 – 36.3s","49.0–54.6s","cta","Tunjuk mesin, pegang beg.","“So kalau siapa-siapa tak beli combo Eufy S1 Pro dan juga bottle washer, korang kena masuk live Wani malam esok.”","Card kalendar: <b>DEC 1</b> · “LIVE 🔔 @tnnursyazwani” · “1 Dec · 8:00 PM”.","Card pop-in (bounce) + <b>🔔 bunyi loceng</b> ‘ding-ding’ masa card masuk (dengar sample di atas). Zoom in perlahan."),
("10","Penutup","36.3 – 37.4s","54.6–55.7s","end","Lambai, senyum, pegang beg.","“Bye bye!”","— (tiada teks)","Clean shot lambai &amp; senyum. Tamat sebelum dia jalan ke kamera."),
]
rows=""
for n,t,o,src,im,vis,vo,txt,fx in S:
    cut=n=="✂"
    rows+=f'''<article class="sc{' cut' if cut else ''}">
<div class="th">{f'<img src="{img(im)}" alt="Scene {n}">' if im else '<div class="x">✂</div>'}</div>
<div class="bd"><div class="hd"><span class="no">{n}</span><h3>{t}</h3><span class="tm">{o}</span></div>
<dl><dt>Sumber raw</dt><dd>{src}</dd><dt>Visual</dt><dd>{vis}</dd><dt>Suara</dt><dd><i>{vo}</i></dd><dt>Teks</dt><dd>{txt}</dd><dt>Effect</dt><dd>{fx}</dd></dl></div></article>'''
grade='data:image/jpeg;base64,'+base64.b64encode(open(sys.argv[3],'rb').read()).decode()
bell='data:audio/wav;base64,'+base64.b64encode(open(f'{D}/bell.wav','rb').read()).decode()
html=f'''<!doctype html><html lang="ms"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Storyboard Eufy S1 Pro</title><style>
:root{{--bg:#fbf7f8;--card:#fff;--ink:#222;--mut:#6b6b6b;--acc:#e0568c;--line:#eadfe3}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#17141a;--card:#221e25;--ink:#eee;--mut:#aaa;--acc:#ff7aa8;--line:#3a3340}}}}
body{{background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,sans-serif;margin:0;padding:24px 16px}}
main{{max-width:880px;margin:auto}}h1{{margin:0 0 4px}}.sub{{color:var(--mut);margin:0 0 20px}}
.sum{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 18px;margin-bottom:20px}}
.sum li{{margin:3px 0}}.sc{{display:flex;gap:16px;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px;margin-bottom:12px}}
.sc.cut{{opacity:.75;border-style:dashed}}.th img{{width:170px;border-radius:10px;display:block}}.x{{width:170px;height:70px;display:grid;place-items:center;font-size:30px;color:var(--acc)}}
.hd{{display:flex;align-items:center;gap:10px;flex-wrap:wrap}}.no{{background:var(--acc);color:#fff;border-radius:99px;min-width:28px;height:28px;display:grid;place-items:center;font-weight:700}}
h3{{margin:0;font-size:17px}}.tm{{margin-left:auto;color:var(--mut);font-variant-numeric:tabular-nums}}
dl{{display:grid;grid-template-columns:90px 1fr;gap:4px 10px;margin:10px 0 0}}dt{{color:var(--mut);font-size:13px}}dd{{margin:0}}
.g img{{width:100%;max-width:520px;border-radius:10px}}
@media(max-width:600px){{.sc{{flex-direction:column}}.th img{{width:100%}}dl{{grid-template-columns:1fr}}}}
</style></head><body><main>
<h1>Storyboard — Eufy S1 Pro</h1><p class="sub">Draft v3 untuk review · 1080×1920 · 30fps · anggaran <b>±37s</b> (raw 57s)</p>
<div class="sum"><b>Ringkasan</b><ul>
<li>Format ikut video rujukan cleanser: hook laju + headline kecil, kotak manfaat putih bunga pink, fade putih ke B-roll, cut terus balik ke muka, zoom perlahan + zoom laju di poin penting.</li>
<li>Dibuang ±19s: senyap awal (0–1s), tersasul &amp; ayat ulang (19.9–34.5s), jeda (47.8–49s), hujung jalan ke kamera.</li>
<li>B-roll dibuat dengan crop footage 4K (tiada shot meja/cara guna dalam raw).</li>
<li><b>Grade dipilih (Cadangan):</b> Brightness +8 · Contrast −5 · Saturation +10 · Exposure +5 · Highlights −25 · Shadows +18 · Temperature +4 · Sharpen +12 · Fade +2.</li><li><b>Beauty (kulit muka sahaja):</b> Smooth 20 · Brighten 12 · Eye 7. Tekstur kulit dikekalkan.</li><li><b>Supaya menarik:</b> hook laju dalam 1s pertama; jeda antara ayat maksimum 0.2s; zoom laju di 3 poin (nama produk, hospital grade suction, harga kasih sayang); teks pop-in; visual bertukar setiap ±4–8s (B-roll / jump-cut).</li>
<li>Teks: font bulat bold (Fredoka), kecil, jauh dari muka &amp; butang TikTok. SFX hanya satu: bunyi loceng pada card live. Lagu letak sendiri di TikTok.</li><li><b>Sample bunyi loceng:</b><br><audio controls src="{bell}"></audio></li></ul></div>
{rows}
<div class="sum g"><b>Lighting: raw · setting awak · cadangan (dipilih)</b><br><img src="{grade}" alt="Sebelum dan selepas color grade"></div>
</main></body></html>'''
open(OUT,'w').write(html)
