#!/usr/bin/env python3
"""Build index.html + 7 frames for san-vinfast-trong-dong-135-nghin-cho (style 9-editorial-clipping).
Timing = real Vbee voice durations (ffprobe) + ElevenLabs STT word timestamps."""
import json, subprocess, html, math

PAD = 0.40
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
PADS = [PAD] * 6 + [1.6]
FD = [round(LEAD + VD[i] + PADS[i], 2) for i in range(7)]
FS = [0.0]
for i in range(6):
    FS.append(round(FS[-1] + FD[i], 2))
TOTAL = round(FS[-1] + FD[-1], 2)


def find(line, text, nth=0):
    hits = [k for k, w in enumerate(STT[line - 1]) if w['text'].rstrip('.,?:').lower() == text.lower()]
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
.card { position:absolute; background:#121724; border-radius:22px; border:1.5px solid rgba(255,255,255,0.09); box-shadow:0 0 40px rgba(255,90,31,0.14); opacity:0; }
.imgcard { position:absolute; border-radius:22px; overflow:hidden; background:#05070c; box-shadow:0 0 40px rgba(255,90,31,0.14); opacity:0; }
.imgcard img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; }
.lab { font-weight:700; font-size:24px; letter-spacing:0.16em; text-transform:uppercase; color:rgba(255,255,255,0.6); }
.o { color:#FF5A1F; } .r { color:#FF4438; }
.ln { overflow:hidden; } .ln > span { display:block; }
.ring { position:absolute; }
.ring svg { position:absolute; inset:0; width:100%; height:100%; transform:rotate(-90deg); overflow:visible; }
.ring .trk { fill:none; stroke:rgba(255,255,255,0.08); }
.ring .arc { fill:none; stroke-linecap:round; stroke-dasharray:100 100; stroke-dashoffset:100; opacity:0; }
.ring .ctr { position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; }
"""


def ring(rid, size, sw, color='#FF5A1F', inner=None, track=True, center=''):
    """Radial ring. Arc hidden by default (opacity 0 + dashoffset 100)."""
    r = 50 - sw / 2
    s = f'<svg viewBox="0 0 100 100">'
    if track:
        s += f'<circle class="trk" cx="50" cy="50" r="{r}" stroke-width="{sw}"/>'
    s += f'<circle class="arc" id="{rid}a" cx="50" cy="50" r="{r}" stroke-width="{sw}" pathLength="100" stroke="{color}"/>'
    if inner:
        ri = r - sw * 1.35
        s += f'<circle class="trk" cx="50" cy="50" r="{ri}" stroke-width="{sw * 0.7}"/>'
        s += f'<circle class="arc" id="{rid}b" cx="50" cy="50" r="{ri}" stroke-width="{sw * 0.7}" pathLength="100" stroke="{inner}"/>'
    s += '</svg>'
    return f'<div class="ring" id="{rid}" style="width:{size}px;height:{size}px">{s}<div class="ctr">{center}</div></div>'


def fill(sel, pct, t, d=0.9):
    return (f"    tl.fromTo('{sel}',{{opacity:0,strokeDashoffset:100}},{{opacity:1,strokeDashoffset:{100 - pct},duration:{d},ease:'power2.inOut'}},{max(0.05, t):.2f});\n")


def count(sel, a, b, t, d=0.9, fmt='dot', suffix=''):
    if fmt == 'dot':
        f = "Math.round(o.v).toString().replace(/\\B(?=(\\d{3})+(?!\\d))/g,'.')"
    else:
        f = "Math.round(o.v)"
    return (f"    (function(){{var o={{v:{a}}};var el=document.querySelector('{sel}');tl.to(o,{{v:{b},duration:{d},ease:'power2.out',"
            f"onUpdate:function(){{el.textContent={f}+'{suffix}';}}}},{max(0.05, t):.2f});}})();\n")


def frame(fid, css, body, js):
    return f"""<template>
  <style>
{FONTS}
{COMMON}
{css}
  </style>
  <div id="root" data-composition-id="{fid}" data-width="1080" data-height="1920">
  <div id="content">
{body}
  </div>
  <div class="cutflash" id="cutflash"></div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{js}
    window.__timelines['{fid}'] = tl;
  </script>
</template>
"""


def wipe(sel, t, d=0.55):
    return f"    tl.fromTo('{sel}',{{yPercent:118}},{{yPercent:0,duration:{d},ease:'power4.out'}},{max(0.05, t):.2f});\n"


def fade(sel, t, d=0.4, x=0, y=16):
    return f"    tl.fromTo('{sel}',{{autoAlpha:0,x:{x},y:{y}}},{{autoAlpha:1,x:0,y:0,duration:{d},ease:'power2.out'}},{max(0.05, t):.2f});\n"


def slide(sel, t, d=0.5, y=60, x=0):
    return f"    tl.fromTo('{sel}',{{autoAlpha:0,x:{x},y:{y},scale:0.97}},{{autoAlpha:1,x:0,y:0,scale:1,duration:{d},ease:'power3.out'}},{max(0.05, t):.2f});\n"


def pop(sel, t, d=0.5):
    return f"    tl.fromTo('{sel}',{{autoAlpha:0,scale:0.6}},{{autoAlpha:1,scale:1,duration:{d},ease:'back.out(1.8)'}},{max(0.05, t):.2f});\n"


frames = {}
sfx = []

# ---------------- 01 HOOK (fixed brand layout + Bot Bán Hàng masthead) ----------------
frames['01-hook'] = frame('01-hook', """
#root { background:#0B0E14; }
.hk-photo { position:absolute; left:0; right:0; top:0; height:820px; overflow:hidden; background:#05070c; }
.hk-photo img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:50% 45%; }
.hk-scrim { position:absolute; inset:0; background:linear-gradient(180deg, rgba(11,14,20,0.10) 0%, rgba(11,14,20,0.20) 55%, rgba(11,14,20,0.99) 100%); }
.hk-credit { position:absolute; right:24px; top:720px; padding:5px 10px; border-radius:6px; background:rgba(11,14,20,0.78); font-weight:500; font-size:22px; color:rgba(255,255,255,0.9); }
.hk-panel { position:absolute; left:0; right:0; top:780px; bottom:0; background:#0B0E14; padding:52px 60px 80px; display:flex; flex-direction:column; align-items:flex-start; }
.hk-masthead { display:flex; align-items:center; gap:13px; margin-bottom:44px; opacity:0; }
.hk-logo { width:52px; height:52px; flex:none; } .hk-logo img { display:block; width:100%; height:100%; }
.hk-mw { font-weight:800; font-size:30px; letter-spacing:0.01em; color:#fff; }
.hk-sep { width:2px; height:34px; background:rgba(255,255,255,0.35); margin:0 6px; flex:none; }
.hk-bbh { width:48px; height:52px; flex:none; } .hk-bbh img { display:block; width:100%; height:100%; }
.hk-bbw { font-weight:700; font-size:26px; letter-spacing:0.01em; color:rgba(255,255,255,0.92); }
.hk-badge { display:inline-flex; align-items:center; gap:12px; padding:8px 18px 8px 8px; border-radius:100px; border:1.5px solid rgba(255,90,31,0.85); background:rgba(255,90,31,0.1); margin-bottom:48px; opacity:0; }
.hk-badge .rg { width:30px; height:30px; border-radius:50%; border:3px solid #FF5A1F; display:flex; align-items:center; justify-content:center; flex:none; }
.hk-badge .rg .dot { width:7px; height:7px; border-radius:50%; background:#FF5A1F; }
.hk-badge span.lbl { font-weight:500; font-size:22px; letter-spacing:0.03em; color:#fff; white-space:nowrap; }
.hk-name-wrap { overflow:hidden; }
.hk-name { font-weight:900; font-size:112px; line-height:1.16; letter-spacing:-0.02em; color:#FF5A1F; white-space:nowrap; }
.hk-name.w { color:#fff; }
.hk-tags { display:flex; flex-direction:column; gap:30px; margin-top:60px; }
.hk-tag { display:flex; align-items:center; font-weight:800; font-size:44px; line-height:1.2; color:#fff; opacity:0; }
.hk-tag.hot { color:#FF5A1F; }
.hk-tag .dot { display:inline-block; width:16px; height:16px; border-radius:50%; background:currentColor; margin-right:18px; flex:none; }
""", """
<div class="hk-photo"><img src="assets/img/article-hero.jpg" alt=""><div class="hk-scrim"></div></div>
<div class="hk-credit">Ảnh phối cảnh: Tuổi Trẻ</div>
<div class="hk-panel">
  <div class="hk-masthead"><div class="hk-logo"><img src="public/logo.png" alt=""></div><div class="hk-mw">Tin Tức Số</div><div class="hk-sep"></div><div class="hk-bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></div><div class="hk-bbw">Bot Bán Hàng</div></div>
  <div class="hk-badge"><span class="rg"><span class="dot"></span></span><span class="lbl">Nguồn: Tuổi Trẻ · Dân Trí · 18-19/12/2026</span></div>
  <div class="hk-name-wrap"><div class="hk-name w" id="hk-name1">Sân VinFast</div></div>
  <div class="hk-name-wrap"><div class="hk-name" id="hk-name2">Trống Đồng</div></div>
  <div class="hk-tags">
    <div class="hk-tag" id="hk-t1"><span class="dot"></span>135.000 chỗ ngồi</div>
    <div class="hk-tag hot" id="hk-t2"><span class="dot"></span>Báo Ấn Độ đặc biệt chú ý</div>
  </div>
</div>
""", """
    tl.fromTo('.hk-photo',{autoAlpha:0.5,scale:1.12},{autoAlpha:1,scale:1,duration:1.0,ease:'power2.out'},0);
    tl.to('.hk-photo img',{scale:1.06,duration:5,ease:'none'},1.0);
    tl.fromTo('.hk-panel',{y:48},{y:0,duration:0.55,ease:'power3.out'},0.1);
    tl.fromTo('.hk-masthead',{autoAlpha:0,y:14},{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'},0.3);
    tl.fromTo('.hk-badge',{autoAlpha:0,scale:0.9},{autoAlpha:1,scale:1,duration:0.36,ease:'back.out(1.7)'},0.52);
    tl.fromTo('#hk-name1',{yPercent:118},{yPercent:0,duration:0.65,ease:'power4.out'},0.8);
    tl.fromTo('#hk-name2',{yPercent:118},{yPercent:0,duration:0.65,ease:'power4.out'},0.94);
    tl.fromTo('#hk-t1',{autoAlpha:0,x:-18},{autoAlpha:1,x:0,duration:0.36,ease:'power2.out'},1.9);
    tl.fromTo('#hk-t2',{autoAlpha:0,x:-18},{autoAlpha:1,x:0,duration:0.36,ease:'power2.out'},2.6);
""")
sfx += [('impact-bass-1.mp3', 0.32, 0.6, 0.35)]


# ---------------- style 9-editorial-clipping shared ----------------
CLIPCSS = """
.cutc { position:absolute; background:#121724; border-radius:6px; border:1.5px solid rgba(255,255,255,0.16); box-shadow:0 22px 44px rgba(0,0,0,0.45), 0 0 40px rgba(255,90,31,0.14); opacity:0; }
.paper { position:absolute; background:#FFFFFF; color:#0B0E14; border-radius:4px; box-shadow:0 24px 46px rgba(0,0,0,0.55); opacity:0; }
.qmark { position:absolute; font-weight:900; line-height:1; color:rgba(255,90,31,0.13); pointer-events:none; opacity:0; }
.mast { font-weight:900; text-transform:uppercase; letter-spacing:0.06em; }
.rule { height:3px; background:#0B0E14; }
.rule2 { height:1.5px; background:rgba(11,14,20,0.35); margin-top:5px; }
.chipd { display:inline-flex; align-items:center; padding:6px 16px; border-radius:100px; font-weight:700; font-size:24px; }
.tape { position:absolute; width:130px; height:40px; background:rgba(255,90,31,0.55); }
.hand { position:absolute; overflow:visible; }
.hand path { fill:none; stroke:#FF5A1F; stroke-width:9; stroke-linecap:round; stroke-dasharray:100 100; stroke-dashoffset:100; opacity:0; }
"""


def draw(sel, t, d=0.5):
    return f"    tl.fromTo('{sel}',{{opacity:0,strokeDashoffset:100}},{{opacity:1,strokeDashoffset:0,duration:{d},ease:'power2.inOut'}},{max(0.05, t):.2f});\n"


def drop(sel, t, rot, d=0.55, y=70):
    """Paper scrap lands: GSAP owns full transform (no static CSS transform)."""
    return (f"    tl.fromTo('{sel}',{{autoAlpha:0,y:{y},rotation:0,scale:0.92}},"
            f"{{autoAlpha:1,y:0,rotation:{rot},scale:1,duration:{d},ease:'power3.out'}},{max(0.05, t):.2f});\n")


HAND = '<svg class="hand" id="{id}" viewBox="0 0 400 40" style="{st}"><path pathLength="100" d="M6 26 C 70 14, 120 30, 190 20 S 320 12, 394 22"/></svg>'

# ---------------- 02 WHAT HAPPENED (tilted clipping photo + quote headline + 2 press chips) ----------------
t_hai = find(2, 'hai'); t_vuot = find(2, 'vượt'); t_lon = find(2, 'lớn'); t_fin = find(2, 'financial')
frames['02-what'] = frame('02-what', CLIPCSS + """
#ph { position:absolute; left:72px; right:72px; top:330px; height:520px; background:#fff; padding:12px; border-radius:4px; box-shadow:0 24px 46px rgba(0,0,0,0.55), 0 0 40px rgba(255,90,31,0.14); opacity:0; }
#ph .in { position:absolute; inset:12px; overflow:hidden; }
#ph img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:50% 50%; }
#ph .credit { position:absolute; right:22px; bottom:22px; padding:5px 10px; border-radius:6px; background:rgba(11,14,20,0.78); font-weight:500; font-size:22px; color:rgba(255,255,255,0.9); }
#tp1 { left:120px; top:306px; } #tp2 { right:120px; top:306px; }
#q2 { left:30px; top:850px; font-size:340px; }
#k2 { position:absolute; left:64px; top:905px; display:flex; align-items:center; gap:14px; font-weight:700; font-size:26px; letter-spacing:0.22em; text-transform:uppercase; color:#FF5A1F; opacity:0; }
#k2 .bar { width:36px; height:4px; border-radius:2px; background:#FF5A1F; }
#hd { position:absolute; left:64px; right:64px; top:960px; font-weight:900; font-size:58px; line-height:1.17; }
#u2 { left:470px; top:1128px; width:450px; height:40px; }
.pc { position:absolute; top:1235px; height:205px; padding:26px 30px; }
#pc1 { left:64px; width:380px; } #pc2 { left:470px; right:64px; }
.pc .big { font-weight:900; font-size:76px; line-height:1; color:#FF5A1F; white-space:nowrap; }
.pc .big small { font-size:40px; font-weight:800; color:#fff; }
.pc .sm { margin-top:14px; font-weight:600; font-size:26px; line-height:1.3; color:rgba(255,255,255,0.78); }
.pc .nm { font-weight:900; font-size:40px; line-height:1.1; color:#fff; letter-spacing:0.01em; }
""", f"""
<div id="ph"><div class="in"><img src="assets/img/article-hero.jpg" alt=""></div><div class="credit">Ảnh phối cảnh: Tuổi Trẻ</div></div>
<div class="tape" id="tp1"></div><div class="tape" id="tp2"></div>
<div class="qmark" id="q2" data-layout-allow-overlap>&ldquo;</div>
<div id="k2"><span class="bar"></span>Báo Ấn Độ nhận định</div>
<div id="hd"><div class="ln"><span id="h1">Sân VinFast sẽ vượt sân</span></div><div class="ln"><span id="h2"><span class="o">Narendra Modi</span>, thành sân</span></div><div class="ln"><span id="h3">lớn nhất thế giới</span></div></div>
{HAND.format(id='u2', st='')}
<div class="cutc pc" id="pc1"><div class="big">2 <small>bài</small></div><div class="sm">trong chưa đầy 1 tuần</div></div>
<div class="cutc pc" id="pc2"><div class="nm">Financial Express</div><div class="sm">nhật báo kinh tế Ấn Độ</div></div>
""", drop('#ph', 0.1, -1.6, 0.6)
    + "    tl.fromTo('#tp1',{autoAlpha:0,rotation:-20,scale:1.3},{autoAlpha:1,rotation:-14,scale:1,duration:0.3,ease:'power2.out'},0.55);\n"
    + "    tl.fromTo('#tp2',{autoAlpha:0,rotation:20,scale:1.3},{autoAlpha:1,rotation:12,scale:1,duration:0.3,ease:'power2.out'},0.65);\n"
    + "    tl.to('#ph img',{scale:1.07,duration:8,ease:'none'},0.2);\n"
    + fade('#k2', 0.7) + "    tl.fromTo('#q2',{autoAlpha:0,scale:0.8},{autoAlpha:1,scale:1,duration:0.5,ease:'power2.out'},0.75);\n"
    + drop('#pc2', t_fin - 0.15, 1.2, 0.5, 50)
    + drop('#pc1', t_hai - 0.15, -1.4, 0.5, 50)
    + wipe('#h1', t_vuot - 0.45) + wipe('#h2', t_vuot - 0.1) + wipe('#h3', t_lon - 0.3)
    + draw('#u2 path', t_lon + 0.1, 0.5))
sfx += [('whoosh-short.mp3', FS[1] - 0.1, 0.5, 0.3), ('pop.mp3', FS[1] + t_fin - 0.1, 0.4, 0.22), ('pop.mp3', FS[1] + t_hai - 0.1, 0.4, 0.22)]

# ---------------- 03 KEY FACTS (3 newspaper scraps stacked, offset + rotated) ----------------
t_9 = find(3, '9'); t_10 = find(3, '10'); t_tu = find(3, 'từ'); t_doi = find(3, 'đối')
SCRAPS = [('sc0', 'The Hindu', 'Nhật báo · Ấn Độ', '9/12/2026', 'Đưa tin sau chuyến <b>tìm hiểu thực tế</b> tại Hà Nội', 64, 370, -2.0),
          ('sc1', 'Financial Express', 'Nhật báo kinh tế · Ấn Độ', '10/12 và 16/12', '<b>2 bài liên tiếp</b>: sân VinFast sẽ vượt sân Narendra Modi', 150, 720, 1.6),
          ('sc2', 'NDTV Profit', 'Trang tin kinh tế · Ấn Độ', '2/2026', 'Gọi công trình là <b>&ldquo;đối thủ mới&rdquo;</b> đến từ Đông Nam Á', 84, 1070, -1.1)]
scr = "".join(
    f'<div class="paper sc" id="{i}" style="left:{x}px;top:{y}px"><div class="hdr"><div class="mast">{m}</div><div class="dt">{dt}</div></div>'
    f'<div class="rule"></div><div class="rule2"></div><div class="sub">{s}</div><div class="body">{b}</div></div>'
    for i, m, s, dt, b, x, y, r in SCRAPS)
frames['03-facts'] = frame('03-facts', CLIPCSS + """
.sc { width:846px; height:318px; padding:30px 38px; }
.sc .hdr { display:flex; align-items:flex-end; justify-content:space-between; margin-bottom:12px; }
.sc .mast { font-size:44px; line-height:1; }
.sc .dt { font-weight:800; font-size:26px; color:#fff; background:#FF5A1F; padding:6px 14px; border-radius:6px; white-space:nowrap; color:#1a0800; }
.sc .sub { margin-top:12px; font-weight:700; font-size:22px; letter-spacing:0.14em; text-transform:uppercase; color:rgba(11,14,20,0.6); }
.sc .body { margin-top:16px; font-weight:600; font-size:36px; line-height:1.28; color:#0B0E14; }
.sc .body b { font-weight:900; }
#kick { top:300px; }
""", f"""
<div class="kick" id="kick"><span class="bar"></span>Báo chí Ấn Độ đưa tin</div>
{scr}
""", fade('#kick', 0.05)
    + drop('#sc0', t_9 - 0.15, -2.0) + drop('#sc1', t_10 - 0.2, 1.6) + drop('#sc2', t_tu - 0.15, -1.1)
    + f"    tl.fromTo('#sc2 .body b',{{color:'#0B0E14'}},{{color:'#C8400F',duration:0.3,ease:'none'}},{t_doi:.2f});\n")
sfx += [('whoosh-short.mp3', FS[2] - 0.1, 0.5, 0.25), ('pop.mp3', FS[2] + t_9 - 0.1, 0.4, 0.22),
        ('pop.mp3', FS[2] + t_10 - 0.15, 0.4, 0.22), ('pop.mp3', FS[2] + t_tu - 0.1, 0.4, 0.22)]

# ---------------- 04 DATA MOMENT (giant quote mark + 135.000 + hand underline + capacity bars) ----------------
t_135 = find(4, '135.000'); t_3k = find(4, '3.000'); t_132 = find(4, '132.000'); t_nar = find(4, 'narendra')
frames['04-data'] = frame('04-data', CLIPCSS + """
#q4 { left:50%; top:300px; margin-left:-170px; font-size:520px; }
#num { position:absolute; left:0; right:0; top:470px; text-align:center; font-weight:900; font-size:206px; line-height:1; letter-spacing:-0.03em; color:#FF5A1F; opacity:0; }
#u4 { left:190px; top:700px; width:700px; height:56px; }
#nl { position:absolute; left:0; right:0; top:790px; text-align:center; font-weight:700; font-size:34px; color:rgba(255,255,255,0.88); opacity:0; }
#bars { position:absolute; left:64px; right:64px; top:930px; height:300px; padding:34px 40px; }
.br { margin-bottom:30px; }
.br .lb { display:flex; justify-content:space-between; align-items:baseline; font-weight:700; font-size:28px; margin-bottom:12px; }
.br .lb b { font-weight:900; font-size:34px; }
.br .tr { height:34px; border-radius:8px; background:rgba(255,255,255,0.06); overflow:hidden; }
.br .fl { height:100%; border-radius:8px; transform-origin:0 50%; transform:scaleX(0); }
#f1 { width:100%; background:linear-gradient(90deg,#FF5A1F,#FF7A45); }
#f2 { width:97.8%; background:rgba(255,255,255,0.45); }
#diff { position:absolute; left:64px; right:64px; top:1270px; height:170px; display:flex; align-items:center; gap:30px; padding:0 40px; border-color:rgba(255,90,31,0.7); }
#diff .dv { font-weight:900; font-size:84px; color:#FF5A1F; white-space:nowrap; }
#diff .dl { font-weight:600; font-size:28px; line-height:1.3; color:rgba(255,255,255,0.82); }
""", f"""
<div class="kick" id="kick"><span class="bar"></span>Con số then chốt</div>
<div class="qmark" id="q4" data-layout-allow-overlap>&ldquo;</div>
<div id="num">0</div>
{HAND.format(id='u4', st='')}
<div id="nl">chỗ ngồi · sân VinFast Trống Đồng</div>
<div class="cutc" id="bars">
  <div class="br"><div class="lb"><span>VinFast Trống Đồng · Hà Nội</span><b class="o">135.000</b></div><div class="tr"><div class="fl" id="f1"></div></div></div>
  <div class="br"><div class="lb"><span>Narendra Modi · Ấn Độ</span><b id="v2">~132.000</b></div><div class="tr"><div class="fl" id="f2"></div></div></div>
</div>
<div class="cutc" id="diff"><div class="dv">+3.000</div><div class="dl">chỗ ngồi nhiều hơn sân<br>đang giữ danh hiệu lớn nhất</div></div>
""", fade('#kick', 0.05) + "    tl.fromTo('#q4',{autoAlpha:0,scale:0.8},{autoAlpha:1,scale:1,duration:0.5,ease:'power2.out'},0.1);\n"
    + fade('#num', t_135 - 0.2, 0.3, 0, 20) + count('#num', 0, 135000, t_135 - 0.15, 0.9, 'dot')
    + draw('#u4 path', t_135 + 0.75, 0.45) + fade('#nl', t_135 + 0.6, 0.35, 0, 10)
    + "    tl.fromTo('#bars',{autoAlpha:0,y:40,rotation:0},{autoAlpha:1,y:0,rotation:-0.8,duration:0.5,ease:'power3.out'}," + f"{t_3k - 0.5:.2f});\n"
    + f"    tl.fromTo('#f1',{{scaleX:0}},{{scaleX:1,duration:0.7,ease:'power2.out'}},{t_3k - 0.3:.2f});\n"
    + f"    tl.fromTo('#f2',{{scaleX:0}},{{scaleX:1,duration:0.7,ease:'power2.out'}},{t_nar:.2f});\n"
    + drop('#diff', t_132 - 0.1, 0.9, 0.5, 40))
sfx += [('whoosh-short.mp3', FS[3] - 0.1, 0.5, 0.25), ('impact-bass-1.mp3', FS[3] + t_135 - 0.2, 0.6, 0.25),
        ('pop.mp3', FS[3] + t_3k - 0.3, 0.4, 0.2), ('pop.mp3', FS[3] + t_132 - 0.1, 0.4, 0.2)]

# ---------------- 05 CONTEXT (2 pull-quote blocks: Narendra Modi vs VinFast; smash-cut at 2nd "Sân") ----------------
t_kt = find(5, 'khánh'); t_cr = find(5, 'cricket'); t_san2 = find(5, 'sân', 0)
t_vf = find(5, 'vinfast'); t_408 = find(5, '408'); t_mai = find(5, 'mái'); t_mat = find(5, 'mặt')
def pq(i, txt, cls=''):
    return f'<div class="pq {cls}" id="{i}"><span class="dash"></span><span>{txt}</span></div>'
frames['05-context'] = frame('05-context', CLIPCSS + """
#bA { left:64px; right:120px; top:370px; height:470px; padding:36px 40px; }
#bB { left:110px; right:64px; top:880px; height:560px; padding:36px 40px; border-color:rgba(255,90,31,0.75); background:linear-gradient(180deg, rgba(255,90,31,0.12), #121724 60%); }
.bq { position:absolute; right:24px; top:-30px; font-weight:900; font-size:220px; line-height:1; color:rgba(255,255,255,0.07); }
#bB .bq { color:rgba(255,90,31,0.16); }
.bt { font-weight:900; font-size:46px; line-height:1.1; }
.bs { margin-top:8px; font-weight:700; font-size:22px; letter-spacing:0.16em; text-transform:uppercase; color:rgba(255,255,255,0.55); }
.pq { display:flex; align-items:flex-start; gap:20px; margin-top:28px; font-weight:600; font-size:34px; line-height:1.28; color:rgba(255,255,255,0.92); opacity:0; }
.pq b { font-weight:900; }
.pq .dash { flex:none; width:30px; height:6px; margin-top:20px; border-radius:3px; background:#FF5A1F; }
#bA .pq .dash { background:rgba(255,255,255,0.55); }
""", f"""
<div class="kick" id="kick"><span class="bar"></span>Hai sân, hai danh hiệu</div>
<div class="cutc" id="bA"><div class="bq">&ldquo;</div><div class="bt">Sân Narendra Modi</div><div class="bs">Ahmedabad · Ấn Độ</div>
{pq('a1', 'Khánh thành <b>năm 2021</b>, sức chứa <b>~132.000</b>')}
{pq('a2', 'Vẫn giữ danh hiệu <b>sân cricket lớn nhất thế giới</b>')}
</div>
<div class="cutc" id="bB"><div class="bq">&ldquo;</div><div class="bt o">Sân VinFast Trống Đồng</div><div class="bs">Hà Nội · Việt Nam</div>
{pq('b1', 'Rộng <b class="o">408 m</b>, kiến trúc lấy cảm hứng từ trống đồng')}
{pq('b2', 'Mái che <b>đóng mở tự động</b>')}
{pq('b3', 'Mặt sân chuyển đổi <b>bóng đá và ca nhạc</b> trong cùng 1 ngày')}
</div>
""", fade('#kick', 0.05)
    + drop('#bA', 0.1, -1.0, 0.55, 50) + fade('#a1', t_kt - 0.1, 0.4, -14, 0) + fade('#a2', t_cr - 0.6, 0.4, -14, 0)
    + f"    tl.fromTo('#cutflash',{{opacity:0}},{{opacity:0.55,duration:0.05,ease:'none'}},{t_vf - 0.2:.2f});\n"
    + f"    tl.to('#cutflash',{{opacity:0,duration:0.16,ease:'power1.in'}},{t_vf - 0.15:.2f});\n"
    + f"    tl.fromTo('#content',{{scale:1}},{{scale:0.986,duration:0.06,ease:'power1.out'}},{t_vf - 0.2:.2f});\n"
    + f"    tl.to('#content',{{scale:1,duration:0.14,ease:'power2.out'}},{t_vf - 0.139:.2f});\n"
    + drop('#bB', t_vf - 0.15, 0.8, 0.55, 60)
    + fade('#b1', t_408 - 0.2, 0.4, -14, 0) + fade('#b2', t_mai - 0.1, 0.4, -14, 0) + fade('#b3', t_mat - 0.1, 0.4, -14, 0))
sfx += [('whoosh-short.mp3', FS[4] - 0.1, 0.5, 0.25), ('click-soft.mp3', FS[4] + t_vf - 0.2, 0.3, 0.35),
        ('pop.mp3', FS[4] + t_408 - 0.2, 0.4, 0.2)]

# ---------------- 06 IMPACT (2 overlapping clippings: construction + sports complex) ----------------
t_2025 = find(6, '2025'); t_20k = find(6, '20.000'); t_tam = find(6, 'tâm'); t_400 = find(6, '400')
t_oly = find(6, 'olympic'); t_12k = find(6, '12.000')
frames['06-impact'] = frame('06-impact', CLIPCSS + """
#c1 { left:64px; right:140px; top:360px; height:410px; padding:38px 44px; }
#c2 { left:120px; right:64px; top:760px; height:680px; padding:40px 44px; border-color:rgba(255,90,31,0.75); }
.cl { font-weight:700; font-size:24px; letter-spacing:0.16em; text-transform:uppercase; color:#FF5A1F; }
.cv { margin-top:18px; font-weight:900; font-size:96px; line-height:1; white-space:nowrap; }
.cv small { font-size:44px; font-weight:800; }
.cd { margin-top:14px; font-weight:600; font-size:31px; line-height:1.3; color:rgba(255,255,255,0.82); }
.row { display:flex; gap:30px; margin-top:22px; }
.sub2 { flex:1; padding:22px 24px; border-radius:12px; background:rgba(255,255,255,0.05); border:1.5px solid rgba(255,255,255,0.10); opacity:0; }
.sub2 .sv { font-weight:900; font-size:54px; line-height:1; color:#fff; white-space:nowrap; }
.sub2 .sl { margin-top:10px; font-weight:600; font-size:26px; color:rgba(255,255,255,0.75); }
#c1 .dt2 { position:absolute; right:40px; top:38px; }
#d1 { margin-top:26px; }
""", f"""
<div class="kick" id="kick"><span class="bar"></span>Tiến độ và quy mô</div>
<div class="cutc" id="c1"><div class="cl">Khởi công 12/2025</div><div class="cv o" id="n20">0</div><div class="cd">công nhân làm việc ngày đêm</div></div>
<div class="tape" id="tp6" style="left:470px;top:742px;"></div>
<div class="cutc" id="c2"><div class="cl">Tâm điểm khu liên hợp thể thao</div>
  <div class="cv">&gt;400 <small>ha</small></div><div class="cd">Khu liên hợp thể thao quốc tế Hùng Vương</div>
  <div class="row" id="d1"><div class="sub2" id="s1"><div class="sv">40.000</div><div class="sl">chỗ · sân Olympic</div></div><div class="sub2" id="s2"><div class="sv">12.000</div><div class="sl">chỗ · nhà thi đấu</div></div></div>
  <div class="row"><div class="sub2" id="s3"><div class="sv">10.000</div><div class="sl">chỗ · thể thao dưới nước</div></div><div class="sub2" id="s4"><div class="sv">4.000-5.000</div><div class="sl">chỗ · đua xe đạp</div></div></div>
</div>
""", fade('#kick', 0.05) + drop('#c1', 0.15, -1.2, 0.55, 50)
    + count('#n20', 0, 20000, t_20k - 0.15, 0.8, 'dot')
    + drop('#c2', t_tam - 0.2, 0.9, 0.55, 60)
    + "    tl.fromTo('#tp6',{autoAlpha:0,rotation:-14,scale:1.3},{autoAlpha:1,rotation:-8,scale:1,duration:0.3,ease:'power2.out'}," + f"{t_tam + 0.25:.2f});\n"
    + slide('#s1', t_oly - 0.2, 0.45, 30) + slide('#s2', t_12k - 0.2, 0.45, 30)
    + slide('#s3', t_12k + 0.25, 0.45, 30) + slide('#s4', t_12k + 0.45, 0.45, 30))
sfx += [('whoosh-short.mp3', FS[5] - 0.1, 0.5, 0.25), ('pop.mp3', FS[5] + t_20k - 0.15, 0.4, 0.2),
        ('pop.mp3', FS[5] + t_tam - 0.2, 0.4, 0.2), ('pop.mp3', FS[5] + t_oly - 0.2, 0.4, 0.18)]
# ---------------- 07 CTA (fixed brand layout, orange) ----------------
t_bao = find(7, 'niềm'); t_hay = find(7, 'hay'); t_khep = find(7, 'quy'); t_hay2 = find(7, 'hãy')
CTA_CSS = """
#root::before { content:""; position:absolute; inset:0; background:radial-gradient(80% 50% at 50% 38%, rgba(255,90,31,0.16), transparent 60%); }
.t-wrap { position:absolute; left:64px; right:64px; top:400px; text-align:center; }
.t-kicker { font-weight:700; font-size:28px; letter-spacing:0.26em; text-transform:uppercase; color:#FF5A1F; opacity:0; }
.t-head { margin-top:34px; font-weight:900; font-size:66px; line-height:1.14; color:#fff; }
.t-sub { margin-top:22px; font-weight:600; font-size:30px; color:rgba(255,255,255,0.75); opacity:0; }
.t-opts { display:flex; justify-content:center; align-items:stretch; gap:20px; margin-top:64px; }
.t-opt { flex:1; max-width:400px; padding:46px 22px; border-radius:20px; border:2px solid; opacity:0; }
.t-opt.up { border-color:rgba(255,90,31,0.75); background:rgba(255,90,31,0.1); }
.t-opt.down { border-color:rgba(255,68,56,0.75); background:rgba(255,68,56,0.1); }
.t-opt .emo { width:52px; height:52px; margin:0 auto; position:relative; }
.t-opt.up .emo { border:5px solid #FF5A1F; border-radius:50%; }
.t-opt.up .emo::after { content:""; position:absolute; left:50%; top:13px; width:14px; height:14px; border-top:5px solid #FF5A1F; border-right:5px solid #FF5A1F; transform:translateX(-50%) rotate(-45deg); }
.t-opt.down .emo::before { content:""; position:absolute; left:0; bottom:0; width:0; height:0; border-left:26px solid transparent; border-right:26px solid transparent; border-bottom:48px solid #FF4438; }
.t-opt.down .emo::after { content:"!"; position:absolute; left:0; right:0; bottom:-2px; text-align:center; font-weight:900; font-size:28px; color:#0B0E14; }
.t-opt .olab { margin-top:20px; font-weight:800; font-size:34px; line-height:1.25; color:#fff; }
.t-vs { display:flex; align-items:center; font-weight:900; font-size:36px; color:#6e6463; opacity:0; }
.t-cta { display:inline-flex; align-items:center; gap:18px; margin-top:70px; padding:24px 42px; border-radius:100px; background:#FF5A1F; opacity:0; }
.t-cta .ico { width:42px; height:42px; flex:none; border-radius:12px 12px 12px 4px; background:#fff; position:relative; }
.t-cta .ico::before { content:""; position:absolute; left:9px; top:13px; right:9px; height:4px; border-radius:2px; background:#FF5A1F; box-shadow:0 9px 0 #FF5A1F; }
.t-cta span { font-weight:800; font-size:36px; letter-spacing:0.01em; color:#1a0800; }
.t-sign { position:absolute; left:0; right:0; top:1420px; display:flex; align-items:center; justify-content:center; gap:12px; opacity:0; }
.t-sign .m { width:44px; height:44px; } .t-sign .b { width:41px; height:44px; }
.t-sign .w { font-weight:800; font-size:30px; color:rgba(255,255,255,0.85); }
.t-sign .sp { width:1.5px; height:30px; background:rgba(255,255,255,0.35); margin:0 4px; }
"""
frames['07-cta'] = frame('07-cta', CTA_CSS, """
<div class="t-wrap">
  <div class="t-kicker" id="t-kicker">Góc nhìn của bạn</div>
  <div class="t-head"><div class="ln"><span id="t-h1">Sân 135.000 chỗ:</span></div><div class="ln"><span id="t-h2"><span class="o">tự hào</span> hay <span class="r">quá lớn</span>?</span></div></div>
  <div class="t-sub" id="t-sub">Lớn hơn sân Narendra Modi 3.000 chỗ</div>
  <div class="t-opts">
    <div class="t-opt up" id="t-o1"><div class="emo"></div><div class="olab">Niềm tự hào<br>xứng đáng</div></div>
    <div class="t-vs" id="t-vs">VS</div>
    <div class="t-opt down" id="t-o2"><div class="emo"></div><div class="olab">Quy mô<br>quá lớn</div></div>
  </div>
  <div class="t-cta" id="t-cta"><span class="ico"></span><span>Bình luận quan điểm của bạn</span></div>
</div>
<div class="t-sign" id="t-sign"><img class="m" src="public/logo.png" alt=""><span class="w">Tin Tức Số</span><span class="sp"></span><img class="b" src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></div>
""", f"""    tl.fromTo('#t-kicker',{{autoAlpha:0,y:-12}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0.05);
    tl.fromTo('#t-h1',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},0.2);
    tl.fromTo('#t-h2',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},0.4);
    tl.fromTo('#t-sub',{{autoAlpha:0,y:10}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0.9);
    tl.fromTo('#t-o1',{{autoAlpha:0,y:28,scale:0.92}},{{autoAlpha:1,y:0,scale:1,duration:0.42,ease:'back.out(1.5)'}},{t_bao - 0.1:.2f});
    tl.fromTo('#t-vs',{{autoAlpha:0,scale:0.5}},{{autoAlpha:1,scale:1,duration:0.3,ease:'back.out(2)'}},{t_hay - 0.05:.2f});
    tl.fromTo('#t-o2',{{autoAlpha:0,y:28,scale:0.92}},{{autoAlpha:1,y:0,scale:1,duration:0.42,ease:'back.out(1.5)'}},{t_khep - 0.1:.2f});
    tl.set('#t-cta',{{autoAlpha:0,y:22,scale:1}},0);
    tl.fromTo('#t-cta',{{autoAlpha:0,y:22}},{{autoAlpha:1,y:0,duration:0.44,ease:'power3.out',immediateRender:false}},{t_hay2 - 0.15:.2f});
    tl.to('#t-cta',{{keyframes:[{{scale:1.04,duration:0.45,ease:'sine.inOut'}},{{scale:1,duration:0.45,ease:'sine.inOut'}},{{scale:1.04,duration:0.45,ease:'sine.inOut'}},{{scale:1,duration:0.45,ease:'sine.inOut'}}]}},{t_hay2 + 0.35:.2f});
    tl.fromTo('#t-sign',{{autoAlpha:0}},{{autoAlpha:1,duration:0.4}},{t_hay2 + 0.1:.2f});
""")
sfx += [('whoosh-short.mp3', FS[6] - 0.1, 0.5, 0.3), ('chime.mp3', FS[6] + t_hay2, 1.0, 0.3)]


# ---------------- captions (karaoke, ElevenLabs STT word timing) ----------------
DISP = {}


def fix(line, old, new, nth=0):
    hits = [k for k, w in enumerate(STT[line - 1]) if w['text'] == old]
    DISP[(line, hits[nth])] = new


fix(1, 'Vinfast', 'VinFast')
fix(1, 'trống', 'Trống')
fix(1, 'đồng', 'Đồng')
fix(6, 'hecta', 'héc-ta')
caps_html, caps_js = [], []
cid = 0
for li in range(7):
    words = []
    for k, w in enumerate(STT[li]):
        key = (li + 1, k)
        if key in DISP:
            if DISP[key] == '':
                # merge timing into previous word
                if words:
                    words[-1] = dict(words[-1], end=w['end'])
                continue
            w = dict(w, text=DISP[key])
        words.append(w)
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


rnd = mulberry32(20261219)
stars = "".join(f'<circle cx="{rnd()*1080:.0f}" cy="{rnd()*1920:.0f}" r="{1.5 + rnd()*1.5:.1f}" fill="#fff" opacity="{0.15 + rnd()*0.25:.2f}"/>' for _ in range(40))
scenes = "\n".join(
    f'<div id="el-{fid}" class="scene clip" data-composition-id="{fid}" data-composition-src="compositions/frames/{fid}.html" data-start="{FS[i]}" data-duration="{FD[i]}" data-track-index="1"></div>'
    for i, fid in enumerate(frames))
voices = "\n".join(
    f'<audio id="el-voice-{i+1}" src="assets/voice/line{i+1}.mp3" data-start="{FS[i] + LEAD:.2f}" data-duration="{VD[i]:.3f}" data-track-index="10" data-audio-group="voiceover"></audio>'
    for i in range(7))
sfx_html = "\n".join(
    f'<audio id="el-sfx-{k}" src="assets/sfx/{s}" data-start="{max(0, st):.2f}" data-duration="{dd}" data-track-index="{30 + k % 3}" data-volume="{v}"></audio>'
    for k, (s, st, dd, v) in enumerate(sfx))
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
#ba-brand .sep {{ width:1.5px; height:30px; background:rgba(255,255,255,0.35); flex:none; }}
#ba-brand .bbh {{ width:41px; height:44px; flex:none; }} #ba-brand .bbh img {{ display:block; width:100%; height:100%; }}
#caps {{ position:absolute; left:80px; right:180px; top:1510px; height:110px; z-index:85; pointer-events:none; }}
.cap {{ position:absolute; left:0; right:0; top:0; text-align:center; font-weight:800; font-size:42px; line-height:1.2; color:rgba(255,255,255,0.92); text-shadow:0 2px 12px rgba(0,0,0,0.9), 0 0 4px rgba(0,0,0,0.9); opacity:0; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
<div id="bg-depth" data-layout-allow-overflow>
  <div class="blob" style="width:640px;height:640px;background:radial-gradient(circle,rgba(255,90,31,0.20),transparent 70%);top:-120px;left:-160px;"></div>
  <div class="blob" style="width:560px;height:560px;background:radial-gradient(circle,rgba(255,68,56,0.16),transparent 70%);top:900px;right:-200px;"></div>
  <div class="blob" style="width:520px;height:520px;background:radial-gradient(circle,rgba(255,90,31,0.12),transparent 70%);bottom:-180px;left:200px;"></div>
  <svg id="bg-stars" viewBox="0 0 1080 1920">{stars}</svg>
</div>
{scenes}
<div id="brand-anchor"><div id="ba-source"><span class="dot"></span><span>Nguồn: Tuổi Trẻ, Dân Trí</span></div><div id="ba-brand"><span class="mark"><img src="public/logo.png" alt=""></span><span class="word">Tin Tức Số</span><span class="sep"></span><span class="bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></span></div></div>
<div id="caps">
{chr(10).join(caps_html)}
</div>
{voices}
{sfx_html}
<audio id="el-bgm" src="assets/bgm/track.mp3" data-start="0" data-duration="{TOTAL}" data-track-index="20" data-volume="0.30"></audio>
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
