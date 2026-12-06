#!/usr/bin/env python3
"""Build index.html + 7 frames for mien-bac-30-do-giua-mua-dong-khong-khi-lanh-10-12 (style 9-editorial-clipping).
Timing = real Vbee voice durations (ffprobe) + ElevenLabs STT word timestamps."""
import json, subprocess, html

PAD = 0.30
LEAD = 0.10
FONT_W = [400, 500, 600, 700, 800, 900]
LAT = "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD"
VIE = "U+0102-0103, U+0110-0111, U+0128-0129, U+0168-0169, U+01A0-01A1, U+01AF-01B0, U+0300-0301, U+0303-0304, U+0308-0309, U+0323, U+0329, U+1EA0-1EF9, U+20AB"
FONTS = "\n".join(
    f"@font-face{{font-family:'Montserrat';font-weight:{w};src:url('assets/fonts/Montserrat-{w}-{s}.woff2') format('woff2');unicode-range:{r};}}"
    for w in FONT_W for s, r in (("latin", LAT), ("vietnamese", VIE)))


def dur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]).decode())


VD = [dur(f'assets/voice/line{i}.mp3') for i in range(1, 8)]
STT = []
for i in range(1, 8):
    d = json.load(open(f'assets/voice/stt{i}.json'))
    STT.append([w for w in d['words'] if w.get('type') == 'word'])
PADS = [PAD] * 6 + [1.2]
FD = [round(LEAD + VD[i] + PADS[i], 2) for i in range(7)]
FS = [0.0]
for i in range(6):
    FS.append(round(FS[-1] + FD[i], 2))
TOTAL = round(FS[-1] + FD[-1], 2)


def find(line, text, nth=0):
    hits = [k for k, w in enumerate(STT[line - 1]) if w['text'].strip('.,?:').lower() == text.lower()]
    if len(hits) <= nth:
        raise SystemExit(f'word not found: line {line} {text!r} #{nth}')
    return round(LEAD + STT[line - 1][hits[nth]]['start'], 2)


COMMON = """
#root { position:absolute; inset:0; width:100%; height:100%; overflow:hidden; font-family:"Montserrat",sans-serif; color:#fff; background:transparent; font-variant-numeric:tabular-nums; }
#content { position:absolute; inset:0; transform-origin:50% 45%; }
.kick { position:absolute; left:64px; top:300px; display:flex; align-items:center; gap:14px; font-weight:700; font-size:26px; letter-spacing:0.22em; text-transform:uppercase; color:#FF5A1F; opacity:0; }
.kick .bar { width:36px; height:4px; border-radius:2px; background:#FF5A1F; }
.credit { position:absolute; right:14px; bottom:12px; padding:5px 10px; border-radius:6px; background:rgba(11,14,20,0.78); font-weight:500; font-size:22px; color:rgba(255,255,255,0.9); }
.cutflash { position:absolute; inset:0; z-index:6; pointer-events:none; opacity:0; background:linear-gradient(180deg, rgba(255,90,31,0.4), rgba(255,68,56,0.18)); }
.glow { box-shadow:0 0 40px rgba(255,90,31,0.14); }
/* ---- editorial clipping pieces ---- */
.paper { position:absolute; background:#FFFFFF; color:#0B0E14; border-radius:3px; box-shadow:0 22px 44px rgba(0,0,0,0.55); opacity:0; }
.dark { position:absolute; background:#121724; color:#fff; border-radius:4px; border:1.5px solid rgba(255,255,255,0.16); box-shadow:0 22px 44px rgba(0,0,0,0.5); opacity:0; }
.tape { position:absolute; top:-18px; left:50%; width:150px; height:38px; margin-left:-75px; background:rgba(255,255,255,0.55); border-left:2px dashed rgba(11,14,20,0.18); border-right:2px dashed rgba(11,14,20,0.18); }
.dark .tape { background:rgba(255,90,31,0.55); border-color:rgba(255,255,255,0.25); }
.photo { position:absolute; background:#FFFFFF; padding:12px 12px 12px; border-radius:3px; box-shadow:0 26px 50px rgba(0,0,0,0.6); opacity:0; }
.photo .in { position:relative; width:100%; height:100%; overflow:hidden; }
.photo img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; }
.qmark { position:absolute; font-weight:900; line-height:1; color:#FF5A1F; opacity:0; pointer-events:none; }
.p-lab { font-weight:800; font-size:28px; letter-spacing:0.12em; text-transform:uppercase; color:#FF5A1F; }
.paper .p-lab.dk { color:#0B0E14; }
.src { font-weight:600; font-size:28px; color:rgba(11,14,20,0.6); }
.dark .src { color:rgba(255,255,255,0.6); }
.scrib { position:absolute; overflow:visible; }
.scrib path { fill:none; stroke:#FF5A1F; stroke-width:9; stroke-linecap:round; stroke-linejoin:round; stroke-dasharray:1000; stroke-dashoffset:1000; opacity:0; }
"""


def frame(fid, css, body, js):
    return f"""<template>
  <style>
{FONTS}
{COMMON}
{css}
  </style>
  <div id="root" data-composition-id="{fid}" data-width="1080" data-height="1920">
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{js}
    window.__timelines['{fid}'] = tl;
  </script>
</template>
"""


def smash(T):
    return f"""    tl.fromTo('#cutflash',{{opacity:0}},{{opacity:0.55,duration:0.05,ease:'none'}},{T:.2f});
    tl.to('#cutflash',{{opacity:0,duration:0.16,ease:'power1.in'}},{T + 0.06:.2f});
    tl.fromTo('#content',{{scale:1}},{{scale:0.986,duration:0.06,ease:'power1.out'}},{T:.2f});
    tl.to('#content',{{scale:1,duration:0.14,ease:'power2.out'}},{T + 0.08:.2f});
"""


def drop(sel, t, rot=0, d=0.55, y=46, ease='power3.out'):
    """clipping 'dropped' onto the desk: falls in, slight overshoot of rotation"""
    return (f"    tl.fromTo('{sel}',{{autoAlpha:0,y:{-y},scale:1.06,rotation:{rot * 2.2:.2f}}},"
            f"{{autoAlpha:1,y:0,scale:1,rotation:{rot:.2f},duration:{d},ease:'{ease}'}},{max(0.05, t):.2f});\n")


def scrib(sel, t, d=0.5):
    return (f"    tl.fromTo('{sel}',{{opacity:0}},{{opacity:1,duration:0.05}},{t:.2f});\n"
            f"    tl.fromTo('{sel}',{{strokeDashoffset:1000}},{{strokeDashoffset:0,duration:{d},ease:'power2.inOut'}},{t + 0.02:.2f});\n")


def wipe(sel, t, d=0.55):
    return f"    tl.fromTo('{sel}',{{yPercent:118}},{{yPercent:0,duration:{d},ease:'power4.out'}},{max(0.05, t):.2f});\n"


def fade(sel, t, d=0.4, x=0, y=16):
    return f"    tl.fromTo('{sel}',{{autoAlpha:0,x:{x},y:{y}}},{{autoAlpha:1,x:0,y:0,duration:{d},ease:'power2.out'}},{max(0.05, t):.2f});\n"


UNDER = 'M8 30 C 120 14, 260 40, 400 22 S 640 12, 760 28'

frames = {}
sfx = []

# ---------------- 01 HOOK (fixed brand layout) ----------------
d = FD[0]
t_307 = find(1, '30,7')
t_1998 = find(1, '1998')
frames['01-hook'] = frame('01-hook', """
.hk-photo { position:absolute; left:0; right:0; top:0; height:860px; overflow:hidden; background:#05070c; }
.hk-photo img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:50% 50%; }
.hk-scrim { position:absolute; inset:0; background:linear-gradient(180deg, rgba(11,14,20,0.25) 0%, rgba(11,14,20,0) 40%, rgba(11,14,20,0.99) 100%); }
.hk-panel { position:absolute; left:0; right:0; top:740px; padding:30px 64px 0; display:flex; flex-direction:column; align-items:flex-start; }
.hk-masthead { display:flex; align-items:center; gap:14px; margin-bottom:28px; opacity:0; }
.hk-logo { width:60px; height:60px; flex:none; } .hk-logo img { display:block; width:100%; height:100%; }
.hk-mw { font-weight:800; font-size:34px; color:#fff; }
.hk-badge { display:inline-flex; align-items:center; gap:10px; padding:11px 19px; border-radius:9px; border:1.5px solid rgba(255,90,31,0.85); background:rgba(255,90,31,0.12); margin-bottom:28px; opacity:0; }
.hk-badge .d { width:8px; height:8px; border-radius:50%; background:#FF5A1F; flex:none; }
.hk-badge span { font-weight:500; font-size:24px; letter-spacing:0.03em; color:#fff; white-space:nowrap; }
.hk-name-wrap { overflow:hidden; padding-bottom:6px; }
.hk-name { font-weight:900; font-size:80px; line-height:1.04; letter-spacing:-0.02em; color:#fff; white-space:nowrap; }
.hk-name.o { font-size:150px; color:#FF5A1F; }
.hk-name.o small { font-size:58px; font-weight:800; color:#fff; letter-spacing:0; }
.hk-sub { margin-top:16px; font-weight:700; font-size:34px; line-height:1.3; color:rgba(255,255,255,0.92); opacity:0; }
.hk-sub b { color:#FF5A1F; font-weight:800; }
.hk-tags { display:flex; flex-direction:column; gap:34px; margin-top:56px; }
.hk-tag { font-weight:800; font-size:42px; line-height:1; color:#FF5A1F; opacity:0; white-space:nowrap; }
.hk-tag.warn { color:#FF4438; }
.hk-tag .dot { display:inline-block; width:13px; height:13px; border-radius:50%; background:currentColor; margin:0 16px 8px 0; vertical-align:middle; }
""", """
    <div class="hk-photo"><img src="assets/img/article-hero.jpg" alt=""><div class="hk-scrim"></div><div class="credit" style="top:24px;bottom:auto;right:24px;">Ảnh: VnExpress</div></div>
    <div class="hk-panel">
      <div class="hk-masthead"><div class="hk-logo"><img src="public/logo.png" alt=""></div><div class="hk-mw">Tin Tức Số</div></div>
      <div class="hk-badge"><span class="d"></span><span>Nguồn: VnExpress · 6/12/2026</span></div>
      <div class="hk-name-wrap"><div class="hk-name" id="hk-n1">Hà Nội giữa mùa đông</div></div>
      <div class="hk-name-wrap"><div class="hk-name o" id="hk-n2">30,7°C</div></div>
      <div class="hk-sub" id="hk-sub">Trạm Hà Đông, 5/12 · ngang mức cao nhất<br>từng ghi nhận ngày <b>1/12/1998</b></div>
      <div class="hk-tags">
        <div class="hk-tag" id="hk-t1"><span class="dot"></span>Oi nóng như mùa hè</div>
        <div class="hk-tag warn" id="hk-t2"><span class="dot"></span>Từ 10/12: giảm 5–10°C</div>
      </div>
    </div>
""", f"""
    tl.fromTo('.hk-photo',{{autoAlpha:0,scale:1.1}},{{autoAlpha:1,scale:1,duration:0.9,ease:'power2.out'}},0);
    tl.fromTo('.hk-panel',{{autoAlpha:0,y:48}},{{autoAlpha:1,y:0,duration:0.55,ease:'power3.out'}},0.05);
    tl.fromTo('.hk-masthead',{{autoAlpha:0,y:14}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0.22);
    tl.fromTo('.hk-badge',{{autoAlpha:0,scale:0.9}},{{autoAlpha:1,scale:1,duration:0.36,ease:'back.out(1.7)'}},0.42);
    tl.fromTo('#hk-n1',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},0.55);
    tl.fromTo('#hk-n2',{{yPercent:118}},{{yPercent:0,duration:0.6,ease:'power4.out'}},0.9);
    tl.fromTo('#hk-sub',{{autoAlpha:0,y:16}},{{autoAlpha:1,y:0,duration:0.45,ease:'power2.out'}},1.4);
    tl.fromTo('#hk-t1',{{autoAlpha:0,x:-18}},{{autoAlpha:1,x:0,duration:0.36,ease:'power2.out'}},1.9);
    tl.fromTo('#hk-t2',{{autoAlpha:0,x:-18}},{{autoAlpha:1,x:0,duration:0.36,ease:'power2.out'}},2.2);
    tl.to('.hk-photo img',{{scale:1.06,duration:{d},ease:'none'}},0);
""")
sfx += [('impact-bass-1.mp3', 0.9, 0.6, 0.35), ('pop.mp3', 1.9, 0.4, 0.3)]

# ---------------- 02 WHAT HAPPENED (photo clipping + quote panel + station list clipping) ----------------
d = FD[1]
t_nhieu = find(2, 'nhiều')
t_yen = find(2, 'Yên')
t_hoa = find(2, 'Hòa')
frames['02-what'] = frame('02-what', """
.w-photo { left:72px; top:300px; width:936px; height:540px; }
.w-krow { position:absolute; left:64px; top:900px; display:flex; align-items:center; gap:18px; opacity:0; }
.w-krow .k { display:flex; align-items:center; gap:12px; font-weight:700; font-size:26px; letter-spacing:0.22em; text-transform:uppercase; color:#FF5A1F; }
.w-krow .k .bar { width:36px; height:4px; border-radius:2px; background:#FF5A1F; }
.w-time { display:inline-flex; align-items:center; padding:8px 18px; border-radius:100px; background:#FF5A1F; font-weight:800; font-size:26px; color:#0B0E14; }
.w-q { left:40px; top:900px; font-size:360px; }
.w-head { position:absolute; left:64px; right:64px; top:975px; font-weight:900; font-size:64px; line-height:1.12; color:#fff; }
.w-head .ln { overflow:hidden; } .w-head .ln > span { display:block; }
.w-head .o { color:#FF5A1F; }
.w-list { left:64px; right:64px; top:1185px; height:330px; padding:34px 44px 0; }
.w-list .p-lab { margin-bottom:14px; }
.w-row { display:flex; align-items:baseline; justify-content:space-between; padding:20px 0; border-top:2px dashed rgba(11,14,20,0.2); opacity:0; }
.w-row .n { font-weight:800; font-size:40px; color:#0B0E14; }
.w-row .n small { font-weight:600; font-size:28px; color:rgba(11,14,20,0.6); }
.w-row .v { font-weight:900; font-size:64px; color:#0B0E14; white-space:nowrap; }
.w-row .v.o { color:#FF5A1F; }
""", f"""
    <div class="photo w-photo" id="w-photo"><div class="in"><img src="assets/img/article-3.jpg" alt="" style="object-position:50% 30%"><div class="credit">Ảnh: Tuổi Trẻ</div></div></div>
    <div class="qmark w-q" id="w-q">&ldquo;</div>
    <div class="w-krow" id="w-krow"><div class="k"><span class="bar"></span>Chuyện gì xảy ra</div><div class="w-time">Chiều 5/12</div></div>
    <div class="w-head">
      <div class="ln"><span id="w-h1">Nhiều nơi ở miền Bắc</span></div>
      <div class="ln"><span id="w-h2">nóng <span class="o">trên 30°C</span></span></div>
    </div>
    <div class="paper w-list" id="w-list"><div class="tape"></div><div class="p-lab dk">Trạm nóng nhất miền Bắc · 13h</div>
      <div class="w-row" id="w-r1"><div class="n">Yên Châu <small>(Sơn La)</small></div><div class="v o">31,6°C</div></div>
      <div class="w-row" id="w-r2"><div class="n">Hòa Bình</div><div class="v">31,1°C</div></div>
    </div>
""", f"""
{drop('#w-photo', 0.0, -1.6, 0.7)}    tl.to('#w-photo img',{{scale:1.07,duration:{d},ease:'none'}},0);
    tl.fromTo('#w-q',{{autoAlpha:0,scale:0.7}},{{autoAlpha:0.1,scale:1,duration:0.6,ease:'power2.out'}},0.5);
{fade('#w-krow', 0.45, x=-20, y=0)}{wipe('#w-h1', t_nhieu - 0.25)}{wipe('#w-h2', find(2, 'nóng') - 0.2)}{drop('#w-list', t_yen - 0.9, 1.2)}{fade('#w-r1', t_yen - 0.2, y=10)}{fade('#w-r2', t_hoa - 0.2, y=10)}""")
sfx += [('whoosh-short.mp3', FS[1] - 0.1, 0.5, 0.25), ('pop.mp3', FS[1] + t_yen - 0.9, 0.4, 0.3),
        ('click-soft.mp3', FS[1] + t_yen - 0.2, 0.3, 0.3), ('click-soft.mp3', FS[1] + t_hoa - 0.2, 0.3, 0.3)]

# ---------------- 03 KEY FACTS (photo strip + 3 stacked paper clippings) ----------------
d = FD[2]
t_hai = find(3, 'Hai')
t_29 = find(3, '29')
t_tu = find(3, 'Từ')
t_khong = find(3, 'không')
t_giam = find(3, 'giảm')
facts = [
    ('f1', 'paper', -1.4, 64, 'Ngày 6 – 7/12', 'Nắng mạnh', '29 – 32°C', 'o', t_hai - 0.15),
    ('f2', 'dark', 1.3, 110, 'Từ ngày 10/12', 'Không khí lạnh tràn về', 'Mưa trở lại', 'w', t_tu - 0.15),
    ('f3', 'paper', -0.9, 80, 'Nhiệt độ', 'Giảm', '5 – 10°C', 'o', t_giam - 0.3),
]
rows, fjs = [], []
for k, (fid, kind, rot, left, lab, head, val, col, t) in enumerate(facts):
    top = 720 + k * 290
    rows.append(f'<div class="{kind} f-c" id="{fid}" style="left:{left}px;top:{top}px"><div class="tape"></div>'
                f'<div class="f-num">0{k + 1}</div><div class="f-txt"><div class="p-lab{" dk" if kind == "paper" else ""}">{lab}</div>'
                f'<div class="f-head">{head}</div></div><div class="f-val {col}">{val}</div></div>')
    fjs.append(drop('#' + fid, t, rot))
    sfx.append(('click-soft.mp3', FS[2] + max(0.05, t), 0.3, 0.3))
frames['03-facts'] = frame('03-facts', """
.f-photo { left:96px; top:300px; width:888px; height:360px; }
.f-photo .tag { position:absolute; left:16px; top:16px; padding:8px 16px; border-radius:6px; background:#FF5A1F; font-weight:800; font-size:24px; letter-spacing:0.08em; text-transform:uppercase; color:#0B0E14; }
.f-c { width:886px; height:240px; padding:0 40px; display:flex; align-items:center; gap:30px; }
.f-num { font-weight:900; font-size:76px; color:rgba(255,90,31,0.9); width:96px; flex:none; }
.f-txt { flex:1; min-width:0; }
.f-head { margin-top:10px; font-weight:800; font-size:38px; line-height:1.15; }
.paper .f-head { color:#0B0E14; } .dark .f-head { color:#fff; }
.f-val { font-weight:900; font-size:60px; white-space:nowrap; }
.f-val.o { color:#FF5A1F; } .f-val.w { color:#fff; font-size:44px; }
""", f"""
    <div class="photo f-photo" id="f-photo"><div class="in"><img src="assets/img/article-2.jpg" alt="" style="object-position:50% 35%"><div class="tag">Sắp chuyển lạnh</div><div class="credit">Ảnh: VnExpress</div></div></div>
    {''.join(rows)}
""", drop('#f-photo', 0.05, 1.0, 0.6) + f"    tl.to('#f-photo img',{{scale:1.06,duration:{d},ease:'none'}},0);\n" + "".join(fjs))
sfx += [('whoosh-short.mp3', FS[2] - 0.1, 0.5, 0.25)]

# ---------------- 04 DATA MOMENT (giant quote + number + hand-drawn underline + paper note) ----------------
d = FD[3]
t_ca = find(4, 'cả')
t_hai = find(4, 'hai')
t_ba = find(4, 'ba')
t_cac = find(4, 'Các')
frames['04-data'] = frame('04-data', """
.d-q { left:40px; top:330px; font-size:620px; }
.d-src { position:absolute; left:64px; right:64px; top:330px; display:flex; align-items:center; gap:14px; font-weight:700; font-size:26px; letter-spacing:0.14em; text-transform:uppercase; color:rgba(255,255,255,0.75); opacity:0; }
.d-src .bar { width:36px; height:4px; border-radius:2px; background:#FF5A1F; }
.d-lab { position:absolute; left:64px; right:64px; top:470px; text-align:center; font-weight:800; font-size:44px; line-height:1.25; color:#fff; opacity:0; }
.d-numw { position:absolute; left:0; right:0; top:610px; text-align:center; }
.d-num { display:inline-block; font-weight:900; font-size:250px; line-height:1; letter-spacing:-0.04em; color:#FF5A1F; opacity:0; white-space:nowrap; }
.d-num small { font-size:120px; letter-spacing:0; }
.d-under { left:150px; top:880px; width:780px; height:60px; }
.d-unit { position:absolute; left:64px; right:64px; top:975px; text-align:center; font-weight:700; font-size:40px; color:rgba(255,255,255,0.9); opacity:0; }
.d-note { left:110px; right:110px; top:1140px; height:330px; padding:44px 48px 0; }
.d-note .t { margin-top:16px; font-weight:900; font-size:52px; line-height:1.15; color:#0B0E14; }
.d-note .t b { color:#FF4438; }
.d-note .src { margin-top:22px; }
""", f"""
    <div class="qmark d-q" id="d-q">&ldquo;</div>
    <div class="d-src" id="d-src"><span class="bar"></span>Trung tâm Dự báo KTTV quốc gia</div>
    <div class="d-lab" id="d-lab">Nhiệt độ trung bình tháng 12<br>Bắc Bộ &amp; Bắc Trung Bộ</div>
    <div class="d-numw"><div class="d-num" id="d-num">+2–3<small>°C</small></div></div>
    <svg class="scrib d-under" viewBox="0 0 780 60"><path id="d-path" pathLength="1000" d="{UNDER}"/></svg>
    <div class="d-unit" id="d-unit">so với trung bình nhiều năm</div>
    <div class="paper d-note" id="d-note"><div class="tape"></div><div class="p-lab dk">Dự báo cả tháng 12</div>
      <div class="t">Các đợt không khí lạnh<br>hoạt động <b>yếu hơn</b></div><div class="src">Theo VnExpress, Dân Trí</div></div>
""", f"""
    tl.fromTo('#d-q',{{autoAlpha:0,scale:0.7}},{{autoAlpha:0.08,scale:1,duration:0.7,ease:'power2.out'}},0.05);
{fade('#d-src', 0.1, x=-16, y=0)}{fade('#d-lab', t_ca - 0.3)}    tl.fromTo('#d-num',{{autoAlpha:0,scale:0.6}},{{autoAlpha:1,scale:1,duration:0.6,ease:'expo.out'}},{t_hai - 0.35:.2f});
{scrib('#d-path', t_ba + 0.05, 0.55)}{fade('#d-unit', t_ba + 0.2)}{drop('#d-note', t_cac - 0.35, 1.1)}""")
sfx += [('whoosh-short.mp3', FS[3] - 0.1, 0.5, 0.25), ('impact-bass-1.mp3', FS[3] + t_hai - 0.35, 0.6, 0.3),
        ('pop.mp3', FS[3] + t_cac - 0.35, 0.4, 0.3)]

# ---------------- 05 CONTEXT (two pull-quote clippings: global layer / local layer) ----------------
d = FD[4]
t_theo = find(5, 'Theo')
t_manh = find(5, 'mạnh')
t_gio = find(5, 'gió')
t_cung = find(5, 'Cùng')
t_ranh = find(5, 'rãnh')
t_it = find(5, 'ít')
frames['05-context'] = frame('05-context', """
.c-head { position:absolute; left:64px; right:64px; top:370px; font-weight:900; font-size:58px; line-height:1.12; color:#fff; }
.c-head .ln { overflow:hidden; } .c-head .ln > span { display:block; }
.c-head .o { color:#FF5A1F; }
.c-blk { left:64px; right:64px; height:440px; padding:40px 48px 0 64px; }
.c-blk::before { content:""; position:absolute; left:0; top:0; bottom:0; width:12px; background:#FF5A1F; }
.c-layer { display:inline-block; padding:6px 14px; border-radius:6px; font-weight:800; font-size:28px; letter-spacing:0.12em; text-transform:uppercase; background:#0B0E14; color:#fff; }
.dark .c-layer { background:#FF5A1F; color:#0B0E14; }
.c-big { margin-top:20px; font-weight:900; font-size:56px; line-height:1.12; }
.paper .c-big { color:#0B0E14; } .c-big .o { color:#FF5A1F; }
.c-arrow { margin-top:24px; display:flex; align-items:center; gap:18px; font-weight:800; font-size:38px; opacity:0; }
.paper .c-arrow { color:#0B0E14; }
.c-arrow .ar { width:46px; height:6px; background:#FF4438; position:relative; flex:none; }
.c-arrow .ar::after { content:""; position:absolute; right:-4px; top:-9px; border-left:18px solid #FF4438; border-top:12px solid transparent; border-bottom:12px solid transparent; }
.c-blk .src { margin-top:18px; }
""", f"""
    <div id="content">
    <div class="kick" id="c-kick"><span class="bar"></span>Vì sao nóng giữa mùa đông</div>
    <div class="c-head"><div class="ln"><span id="c-h1">Hai lớp nguyên nhân</span></div></div>
    <div class="paper c-blk" id="c-b1" style="top:520px"><div class="tape"></div><span class="c-layer">Toàn cầu</span>
      <div class="c-big">El Nino <span class="o">mạnh kỷ lục</span><br>kể từ năm 1950</div>
      <div class="c-arrow" id="c-a1"><span class="ar"></span>Gió mùa đông bắc suy yếu</div>
      <div class="src">Theo Tổ chức Khí tượng Thế giới (WMO)</div></div>
    <div class="dark c-blk" id="c-b2" style="top:1030px"><div class="tape"></div><span class="c-layer">Cục bộ</span>
      <div class="c-big">Rìa phía nam<br><span class="o">rãnh áp thấp</span></div>
      <div class="c-arrow" id="c-a2"><span class="ar"></span>Ít mây, nắng mạnh</div>
      <div class="src">Theo Trung tâm Dự báo KTTV quốc gia</div></div>
    </div>
    <div class="cutflash" id="cutflash"></div>
""", fade('#c-kick', 0.05, x=-16, y=0) + wipe('#c-h1', 0.25) + drop('#c-b1', t_theo - 0.3, -1.0)
   + fade('#c-a1', t_gio - 0.15, x=-20, y=0) + smash(t_cung) + drop('#c-b2', t_ranh - 0.9, 1.2)
   + fade('#c-a2', t_it - 0.15, x=-20, y=0))
sfx += [('whoosh-short.mp3', FS[4] - 0.1, 0.5, 0.25), ('pop.mp3', FS[4] + t_theo - 0.3, 0.4, 0.3),
        ('click-soft.mp3', FS[4] + t_cung, 0.3, 0.35), ('pop.mp3', FS[4] + t_ranh - 0.9, 0.4, 0.3)]

# ---------------- 06 IMPACT (two overlapping clippings: Oct stations + Nov records, proportional bars) ----------------
d = FD[5]
t_t10 = find(6, 'Tháng')
t_98 = find(6, '98')
t_87 = find(6, '87')
t_t11 = find(6, 'Tháng', 1)
t_chi = find(6, 'Chí')
t_bien = find(6, 'Biên')
BW = 560
w87 = round(BW * 87 / 98)
TW = 460
w348 = round(TW * 34.8 / 36)
frames['06-impact'] = frame('06-impact', """
.i-kick { top:300px; }
.i-a { left:64px; width:900px; top:380px; height:560px; padding:46px 52px 0; }
.i-a .big { margin-top:14px; display:flex; align-items:baseline; gap:20px; }
.i-a .big .n { font-weight:900; font-size:150px; line-height:1; color:#FF5A1F; }
.i-a .big .u { font-weight:800; font-size:46px; color:#0B0E14; }
.i-a .ds { margin-top:10px; font-weight:700; font-size:32px; line-height:1.25; color:#0B0E14; }
.i-row { display:flex; align-items:center; gap:20px; margin-top:22px; }
.i-row .l { width:200px; flex:none; font-weight:700; font-size:28px; color:rgba(11,14,20,0.75); }
.i-row .b { height:40px; border-radius:6px; transform-origin:0% 50%; transform:scaleX(0); }
.i-row .b.g { background:rgba(11,14,20,0.25); } .i-row .b.o { background:linear-gradient(90deg, #FF5A1F, #FF4438); }
.i-row .x { font-weight:900; font-size:36px; color:#0B0E14; opacity:0; }
.i-b { left:116px; width:900px; top:990px; height:520px; padding:46px 52px 0; }
.i-b .rec { display:flex; align-items:center; gap:20px; margin-top:30px; }
.i-b .rec .l { width:220px; flex:none; font-weight:800; font-size:38px; color:#fff; }
.i-b .rec .b { height:52px; border-radius:6px; transform-origin:0% 50%; transform:scaleX(0); background:linear-gradient(90deg, #FF5A1F, #FF4438); }
.i-b .rec .x { font-weight:900; font-size:54px; color:#FF5A1F; white-space:nowrap; opacity:0; }
.i-b .src { margin-top:30px; }
""", f"""
    <div class="kick i-kick" id="i-kick"><span class="bar"></span>Những kỷ lục đã xuất hiện</div>
    <div class="paper i-a" id="i-a"><div class="tape"></div><div class="p-lab dk">Tháng 10/2026</div>
      <div class="big"><span class="n" id="i-n98">98</span><span class="u">trạm khí tượng</span></div>
      <div class="ds">nhiệt độ trung bình tháng đạt hoặc vượt<br>giá trị lịch sử cùng thời kỳ</div>
      <div class="i-row"><div class="l">Cả nước</div><div class="b g" id="i-b1" style="width:{BW}px"></div><div class="x" id="i-x1">98</div></div>
      <div class="i-row"><div class="l">Riêng Bắc Bộ</div><div class="b o" id="i-b2" style="width:{w87}px"></div><div class="x" id="i-x2">87</div></div>
    </div>
    <div class="dark i-b" id="i-b"><div class="tape"></div><div class="p-lab">Tháng 11/2026 · nhiệt độ cao nhất</div>
      <div class="rec"><div class="l">Chí Linh</div><div class="b" id="i-r1" style="width:{w348}px"></div><div class="x" id="i-y1">34,8°C</div></div>
      <div class="rec"><div class="l">Biên Hòa</div><div class="b" id="i-r2" style="width:{TW}px"></div><div class="x" id="i-y2">36°C</div></div>
      <div class="src">Số liệu theo Dân Trí</div>
    </div>
""", fade('#i-kick', 0.05, x=-16, y=0) + drop('#i-a', t_t10 - 0.4, -1.2)
   + f"    tl.fromTo('#i-b1',{{scaleX:0}},{{scaleX:1,duration:0.7,ease:'power2.out'}},{t_98 - 0.1:.2f});\n"
   + f"    tl.fromTo('#i-x1',{{autoAlpha:0}},{{autoAlpha:1,duration:0.3}},{t_98 + 0.5:.2f});\n"
   + f"    tl.fromTo('#i-b2',{{scaleX:0}},{{scaleX:1,duration:0.7,ease:'power2.out'}},{t_87 - 0.3:.2f});\n"
   + f"    tl.fromTo('#i-x2',{{autoAlpha:0}},{{autoAlpha:1,duration:0.3}},{t_87 + 0.3:.2f});\n"
   + drop('#i-b', t_t11 - 0.3, 1.6)
   + f"    tl.fromTo('#i-r1',{{scaleX:0}},{{scaleX:1,duration:0.7,ease:'power2.out'}},{t_chi - 0.1:.2f});\n"
   + f"    tl.fromTo('#i-y1',{{autoAlpha:0,x:-10}},{{autoAlpha:1,x:0,duration:0.3}},{t_chi + 0.5:.2f});\n"
   + f"    tl.fromTo('#i-r2',{{scaleX:0}},{{scaleX:1,duration:0.7,ease:'power2.out'}},{t_bien - 0.1:.2f});\n"
   + f"    tl.fromTo('#i-y2',{{autoAlpha:0,x:-10}},{{autoAlpha:1,x:0,duration:0.3}},{t_bien + 0.4:.2f});\n")
sfx += [('whoosh-short.mp3', FS[5] - 0.1, 0.5, 0.25), ('pop.mp3', FS[5] + t_t10 - 0.4, 0.4, 0.3),
        ('impact-bass-1.mp3', FS[5] + t_87 - 0.3, 0.6, 0.28), ('pop.mp3', FS[5] + t_t11 - 0.3, 0.4, 0.3)]

# ---------------- 07 CTA (fixed brand layout) ----------------
d = FD[6]
t_hay = find(7, 'Hãy')
frames['07-cta'] = frame('07-cta', """
.t-wrap { position:absolute; left:64px; right:64px; top:330px; text-align:center; }
.t-kicker { font-weight:700; font-size:26px; letter-spacing:0.26em; text-transform:uppercase; color:#FF5A1F; opacity:0; }
.t-ctx { display:inline-flex; align-items:center; gap:12px; margin-top:26px; padding:10px 20px; border-radius:10px; border:1.5px solid rgba(255,255,255,0.18); font-weight:600; font-size:28px; color:rgba(255,255,255,0.8); opacity:0; }
.t-ctx .rc { width:20px; height:20px; border-radius:50%; border:3px solid #FF5A1F; }
.t-head { margin-top:34px; font-weight:900; font-size:64px; line-height:1.14; color:#fff; }
.t-head .ln { overflow:hidden; } .t-head .ln > span { display:block; white-space:nowrap; }
.t-head #t-h1 { font-size:56px; }
.t-head .o { color:#FF5A1F; } .t-head .r { color:#FF4438; }
.t-opts { display:flex; justify-content:center; align-items:stretch; gap:20px; margin-top:70px; }
.t-opt { flex:1; max-width:400px; padding:46px 24px; border-radius:18px; border:2px solid; opacity:0; }
.t-opt.up { border-color:rgba(255,90,31,0.8); background:rgba(255,90,31,0.10); }
.t-opt.down { border-color:rgba(255,68,56,0.8); background:rgba(255,68,56,0.10); }
.t-opt .emo { width:48px; height:48px; margin:0 auto; position:relative; }
.t-opt.up .emo { border:4px solid #FF5A1F; border-radius:50%; }
.t-opt.up .emo::after { content:""; position:absolute; left:50%; top:13px; width:12px; height:12px; border-top:4px solid #FF5A1F; border-right:4px solid #FF5A1F; transform:translateX(-50%) rotate(-45deg); }
.t-opt.down .emo::before { content:""; position:absolute; left:0; bottom:0; width:0; height:0; border-left:24px solid transparent; border-right:24px solid transparent; border-bottom:44px solid #FF4438; }
.t-opt.down .emo::after { content:"!"; position:absolute; left:0; right:0; bottom:-2px; text-align:center; font-weight:900; font-size:26px; color:#0B0E14; }
.t-opt .lab { margin-top:18px; font-weight:800; font-size:34px; line-height:1.2; color:#fff; }
.t-vs { display:flex; align-items:center; font-weight:900; font-size:34px; color:rgba(255,255,255,0.35); opacity:0; }
.t-cta { display:inline-flex; align-items:center; gap:18px; margin-top:76px; padding:24px 40px; border-radius:100px; background:#FF5A1F; opacity:0; }
.t-cta .ico { width:40px; height:40px; flex:none; border-radius:12px 12px 12px 4px; background:#fff; position:relative; }
.t-cta .ico::before { content:""; position:absolute; left:9px; top:12px; right:9px; height:4px; border-radius:2px; background:#FF5A1F; box-shadow:0 9px 0 #FF5A1F; }
.t-cta span { font-weight:800; font-size:36px; letter-spacing:0.01em; color:#0B0E14; }
.t-sign { position:absolute; left:0; right:0; top:1450px; display:flex; align-items:center; justify-content:center; gap:14px; opacity:0; }
.t-sign .m { width:48px; height:48px; }
.t-sign .w { font-weight:800; font-size:32px; color:rgba(255,255,255,0.9); }
""", """
    <div class="t-wrap">
      <div class="t-kicker" id="t-kicker">Góc nhìn của bạn</div>
      <div class="t-ctx" id="t-ctx"><span class="rc"></span>Miền Bắc · 30,7°C giữa mùa đông</div>
      <div class="t-head">
        <div class="ln"><span id="t-h1">Nắng 30 độ giữa mùa đông:</span></div>
        <div class="ln"><span id="t-h2" class="o">bất thường nhất thời</span></div>
        <div class="ln"><span id="t-h3">hay <span class="r">khí hậu đang thay đổi</span>?</span></div>
      </div>
      <div class="t-opts">
        <div class="t-opt up" id="t-o1"><div class="emo"></div><div class="lab">Bất thường<br>nhất thời</div></div>
        <div class="t-vs" id="t-vs">VS</div>
        <div class="t-opt down" id="t-o2"><div class="emo"></div><div class="lab">Khí hậu<br>đang thay đổi</div></div>
      </div>
      <div class="t-cta" id="t-cta"><span class="ico"></span><span>Bình luận quan điểm của bạn</span></div>
    </div>
    <div class="t-sign" id="t-sign"><img class="m" src="public/logo.png" alt=""><span class="w">Tin Tức Số</span></div>
""", f"""
    tl.fromTo('#t-kicker',{{autoAlpha:0,y:-12}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0);
    tl.fromTo('#t-ctx',{{autoAlpha:0,y:-10}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0.15);
    tl.fromTo('#t-h1',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},0.2);
    tl.fromTo('#t-h2',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},{find(7, 'bất') - 0.1:.2f});
    tl.fromTo('#t-o1',{{autoAlpha:0,y:28,scale:0.92}},{{autoAlpha:1,y:0,scale:1,duration:0.42,ease:'back.out(1.5)'}},{find(7, 'thời') - 0.05:.2f});
    tl.fromTo('#t-h3',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},{find(7, 'hay') - 0.05:.2f});
    tl.fromTo('#t-vs',{{autoAlpha:0,scale:0.5}},{{autoAlpha:1,scale:1,duration:0.3,ease:'back.out(2)'}},{find(7, 'hay'):.2f});
    tl.fromTo('#t-o2',{{autoAlpha:0,y:28,scale:0.92}},{{autoAlpha:1,y:0,scale:1,duration:0.42,ease:'back.out(1.5)'}},{find(7, 'khí') - 0.05:.2f});
    tl.fromTo('#t-cta',{{autoAlpha:0,y:22}},{{autoAlpha:1,y:0,duration:0.44,ease:'power3.out'}},{t_hay - 0.1:.2f});
    tl.to('#t-cta',{{keyframes:[{{scale:1.04,duration:0.45,ease:'sine.inOut'}},{{scale:1,duration:0.45,ease:'sine.inOut'}},{{scale:1.04,duration:0.45,ease:'sine.inOut'}},{{scale:1,duration:0.45,ease:'sine.inOut'}}]}},{t_hay + 0.4:.2f});
    tl.fromTo('#t-sign',{{autoAlpha:0}},{{autoAlpha:1,duration:0.4}},{t_hay + 0.2:.2f});
""")
sfx += [('whoosh-short.mp3', FS[6] - 0.1, 0.5, 0.3), ('chime.mp3', FS[6] + t_hay, 1.0, 0.3)]

# ---------------- captions (karaoke) ----------------
caps_html, caps_js = [], []
cid = 0
for li in range(7):
    words = STT[li]
    base = FS[li] + LEAD
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        txt = ' '.join(x['text'] for x in cur)
        end_punct = w['text'][-1] in '.,?:'
        if len(cur) >= 6 or len(txt) > 26 or (end_punct and len(cur) >= 3):
            chunks.append(cur); cur = []
    if cur:
        if chunks and len(cur) <= 2:
            chunks[-1] += cur
        else:
            chunks.append(cur)
    for ci, ch in enumerate(chunks):
        st = base + ch[0]['start']
        en = base + ch[-1]['end'] + 0.3
        if ci + 1 < len(chunks):
            en = min(en, base + chunks[ci + 1][0]['start'] - 0.02)
        en = min(en, FS[li] + FD[li] - 0.02) if li < 6 else en
        spans, wjs = [], []
        for wi, w in enumerate(ch):
            spans.append(f'<span class="w" id="w{cid}_{wi}">{html.escape(w["text"])}</span>')
            wjs.append(f"tl.to('#w{cid}_{wi}',{{color:'#FF5A1F',duration:0.1,ease:'none'}},{base + w['start']:.2f});")
        caps_html.append(f'<div class="cap" id="cap{cid}">{" ".join(spans)}</div>')
        caps_js.append(f"tl.set('#cap{cid}',{{autoAlpha:1}},{st:.2f});tl.set('#cap{cid}',{{autoAlpha:0}},{en:.2f});")
        caps_js += wjs
        cid += 1


def mulberry32(seed):
    def r():
        nonlocal seed
        seed = (seed + 0x6D2B79F5) & 0xFFFFFFFF
        t = seed
        t = ((t ^ (t >> 15)) * (1 | t)) & 0xFFFFFFFF
        t = (t + (((t ^ (t >> 7)) * (61 | t)) & 0xFFFFFFFF) ^ t) & 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296
    return r


rnd = mulberry32(20261206)
stars = "".join(f'<circle cx="{rnd()*1080:.0f}" cy="{rnd()*1920:.0f}" r="{1.5 + rnd()*1.5:.1f}" fill="#fff" opacity="{0.15 + rnd()*0.25:.2f}"/>' for _ in range(40))

scenes = "\n".join(
    f'<div id="el-{fid}" class="scene clip" data-composition-id="{fid}" data-composition-src="compositions/frames/{fid}.html" data-start="{FS[i]}" data-duration="{FD[i]}" data-track-index="1"></div>'
    for i, fid in enumerate(frames))
voices = "\n".join(
    f'<audio id="el-voice-{i+1}" src="assets/voice/line{i+1}.mp3" data-start="{FS[i] + LEAD:.2f}" data-duration="{VD[i]:.3f}" data-track-index="10" data-audio-group="voiceover"></audio>'
    for i in range(7))
sfx_html = "\n".join(
    f'<audio id="el-sfx-{k}" src="assets/sfx/{s}" data-start="{max(0, st):.2f}" data-duration="{dd}" data-track-index="{32 if s[:5] == "click" else 30 + k % 2}" data-volume="{v}"></audio>'
    for k, (s, st, dd, v) in enumerate(sfx))
try:
    bgm_attrs = open('.bgm_attrs').read().strip()
except FileNotFoundError:
    bgm_attrs = ''

index = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080, height=1920">
<script src="assets/vendor/gsap.min.js"></script>
<style>
{FONTS}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1080px; height:1920px; overflow:hidden; background:#000; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; background:#0B0E14; font-family:"Montserrat",sans-serif; color:#fff; }}
.scene {{ position:absolute; inset:0; width:100%; height:100%; z-index:2; }}
#bg-depth {{ position:absolute; inset:0; overflow:hidden; z-index:0; }}
#bg-depth .blob {{ position:absolute; border-radius:50%; filter:blur(60px); }}
#bg-stars {{ position:absolute; inset:0; width:100%; height:100%; }}
#brand-anchor {{ position:absolute; inset:0; z-index:90; pointer-events:none; opacity:0; }}
#ba-source {{ position:absolute; left:44px; top:46px; display:inline-flex; align-items:center; gap:10px; padding:9px 16px; border-radius:8px; background:rgba(11,14,20,0.6); border:1px solid rgba(255,255,255,0.12); }}
#ba-source .dot {{ width:7px; height:7px; border-radius:50%; background:#FF5A1F; }}
#ba-source span {{ font-weight:500; font-size:21px; letter-spacing:0.02em; color:rgba(255,255,255,0.9); white-space:nowrap; }}
#ba-brand {{ position:absolute; right:40px; top:40px; display:inline-flex; align-items:center; gap:11px; }}
#ba-brand .mark {{ width:44px; height:44px; flex:none; }} #ba-brand .mark img {{ display:block; width:100%; height:100%; }}
#ba-brand .word {{ font-weight:800; font-size:24px; color:#fff; }}
#caps {{ position:absolute; left:80px; right:180px; top:1545px; height:110px; z-index:85; pointer-events:none; }}
.cap {{ position:absolute; left:0; right:0; top:0; text-align:center; font-weight:800; font-size:42px; line-height:1.2; color:rgba(255,255,255,0.92); text-shadow:0 2px 12px rgba(0,0,0,0.9), 0 0 4px rgba(0,0,0,0.9); opacity:0; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
<div id="bg-depth">
  <div class="blob" style="width:640px;height:640px;background:radial-gradient(circle,rgba(255,90,31,0.20),transparent 70%);top:-120px;left:-160px;"></div>
  <div class="blob" style="width:560px;height:560px;background:radial-gradient(circle,rgba(255,68,56,0.16),transparent 70%);top:900px;right:-200px;"></div>
  <div class="blob" style="width:520px;height:520px;background:radial-gradient(circle,rgba(255,90,31,0.12),transparent 70%);bottom:-180px;left:200px;"></div>
  <svg id="bg-stars" viewBox="0 0 1080 1920">{stars}</svg>
</div>
{scenes}
<div id="brand-anchor"><div id="ba-source"><span class="dot"></span><span>Nguồn: VnExpress</span></div><div id="ba-brand"><span class="mark"><img src="public/logo.png" alt=""></span><span class="word">Tin Tức Số</span></div></div>
<div id="caps">
{chr(10).join(caps_html)}
</div>
{voices}
{sfx_html}
<audio id="el-bgm" src="assets/bgm/track.mp3" data-start="0" data-duration="{TOTAL}" data-track-index="20" data-volume="0.30" {bgm_attrs}></audio>
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused:true }});
tl.set('#brand-anchor',{{opacity:1}},{FD[0]});
tl.to('.blob',{{x:'+=40',y:'-=30',duration:18,ease:'sine.inOut',repeat:3,yoyo:true,stagger:3}},0);
tl.to('#bg-stars circle',{{opacity:'+=0.25',duration:4,ease:'sine.inOut',repeat:{int(TOTAL // 4)},yoyo:true,stagger:{{each:0.15,from:'random'}}}},0);
{chr(10).join(caps_js)}
window.__timelines['main'] = tl;
</script>
</body>
</html>
"""

for fid, s in frames.items():
    open(f'compositions/frames/{fid}.html', 'w', encoding='utf-8').write(s)
open('index.html', 'w', encoding='utf-8').write(index)
print('frames', FD, 'starts', FS, 'TOTAL', TOTAL)
