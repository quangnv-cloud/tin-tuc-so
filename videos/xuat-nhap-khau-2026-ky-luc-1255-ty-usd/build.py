#!/usr/bin/env python3
"""Build index.html + 7 frames for xuat-nhap-khau-2026-ky-luc-1255-ty-usd (style 2-chip-and-leaderboard).
Timing = real Vbee voice durations (ffprobe) + ElevenLabs STT word timestamps."""
import json, subprocess, html, math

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
"""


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


def growx(sel, t, d=0.8):
    return f"    tl.fromTo('{sel}',{{opacity:0,scaleX:0}},{{opacity:1,scaleX:1,duration:{d},ease:'power2.out'}},{max(0.05, t):.2f});\n"


def smash(T):
    return f"""    tl.fromTo('#cutflash',{{opacity:0}},{{opacity:0.55,duration:0.05,ease:'none'}},{T:.2f});
    tl.to('#cutflash',{{opacity:0,duration:0.16,ease:'power1.in'}},{T + 0.06:.2f});
    tl.fromTo('#content',{{scale:1}},{{scale:0.986,duration:0.06,ease:'power1.out'}},{T:.2f});
    tl.to('#content',{{scale:1,duration:0.14,ease:'power2.out'}},{T + 0.08:.2f});
"""


# style 2-chip-and-leaderboard: orange-bordered chips, ranked bars, giant faint watermark numbers
CHIP = """
.chip { position:absolute; border-radius:26px; border:3px solid #FF5A1F; background:linear-gradient(180deg, rgba(255,90,31,0.13), rgba(18,23,36,0.96) 75%); box-shadow:0 0 40px rgba(255,90,31,0.14); opacity:0; }
.chip.red { border-color:#FF4438; background:linear-gradient(180deg, rgba(255,68,56,0.13), rgba(18,23,36,0.96) 75%); }
.ck { font-weight:700; font-size:25px; letter-spacing:0.12em; text-transform:uppercase; color:rgba(255,255,255,0.7); }
.cv { font-weight:900; letter-spacing:-0.02em; line-height:1; white-space:nowrap; }
.cs { font-weight:600; font-size:28px; line-height:1.32; color:rgba(255,255,255,0.82); }
.wm { position:absolute; left:0; top:0; width:1080px; height:1920px; opacity:0; }
.head { position:absolute; left:64px; right:64px; top:352px; font-weight:900; font-size:56px; line-height:1.16; }
"""


def wm(txt, y, size):
    return f'<div class="wm" id="wm" data-layout-allow-occlusion data-layout-allow-overflow data-layout-allow-overlap><svg width="1080" height="1920" aria-hidden="true"><text data-layout-allow-overlap x="540" y="{y}" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="{size}" letter-spacing="-14" fill="#FF5A1F" fill-opacity="0.07">{txt}</text></svg></div>'


# ---------------- 01 HOOK (fixed brand layout + Bot Bán Hàng masthead) ----------------
frames['01-hook'] = frame('01-hook', """
#root { background:#0B0E14; }
.hk-photo { position:absolute; left:0; right:0; top:0; height:820px; overflow:hidden; background:#05070c; }
.hk-photo img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:58% 40%; }
.hk-scrim { position:absolute; inset:0; background:linear-gradient(180deg, rgba(11,14,20,0.10) 0%, rgba(11,14,20,0.20) 55%, rgba(11,14,20,0.99) 100%); }
.hk-credit { position:absolute; right:24px; top:720px; padding:5px 10px; border-radius:6px; background:rgba(11,14,20,0.78); font-weight:500; font-size:22px; color:rgba(255,255,255,0.9); }
.hk-panel { position:absolute; left:0; right:0; top:780px; bottom:0; background:#0B0E14; padding:46px 60px 80px; display:flex; flex-direction:column; align-items:flex-start; }
.hk-masthead { display:flex; align-items:center; gap:13px; margin-bottom:34px; opacity:0; }
.hk-logo { width:52px; height:52px; flex:none; } .hk-logo img { display:block; width:100%; height:100%; }
.hk-mw { font-weight:800; font-size:30px; letter-spacing:0.01em; color:#fff; }
.hk-sep { width:2px; height:34px; background:rgba(255,255,255,0.35); margin:0 6px; flex:none; }
.hk-bbh { width:48px; height:52px; flex:none; } .hk-bbh img { display:block; width:100%; height:100%; }
.hk-bbw { font-weight:700; font-size:26px; letter-spacing:0.01em; color:rgba(255,255,255,0.92); }
.hk-badge { display:inline-flex; align-items:center; gap:12px; padding:10px 20px; border-radius:100px; border:1.5px solid rgba(255,90,31,0.85); background:rgba(255,90,31,0.1); margin-bottom:36px; opacity:0; }
.hk-badge .dot { width:9px; height:9px; border-radius:50%; background:#FF5A1F; }
.hk-badge span.lbl { font-weight:500; font-size:23px; letter-spacing:0.03em; color:#fff; white-space:nowrap; }
.hk-name-wrap { overflow:hidden; }
.hk-name { font-weight:900; font-size:140px; line-height:1.12; letter-spacing:-0.03em; color:#FF5A1F; white-space:nowrap; }
.hk-name.w { color:#fff; font-size:84px; line-height:1.24; letter-spacing:-0.02em; }
.hk-sub { margin-top:10px; font-weight:600; font-size:31px; color:rgba(255,255,255,0.82); opacity:0; }
.hk-tags { display:flex; flex-direction:column; gap:22px; margin-top:42px; }
.hk-tag { display:flex; align-items:center; font-weight:800; font-size:42px; line-height:1.2; color:#FF5A1F; opacity:0; }
.hk-tag.warn { color:#FF4438; }
.hk-tag .dot { display:inline-block; width:16px; height:16px; border-radius:50%; background:currentColor; margin-right:18px; flex:none; }
""", """
<div class="hk-photo"><img src="assets/img/article-hero.jpg" alt=""><div class="hk-scrim"></div></div>
<div class="hk-credit">Ảnh: Dân Trí</div>
<div class="hk-panel">
  <div class="hk-masthead"><div class="hk-logo"><img src="public/logo.png" alt=""></div><div class="hk-mw">Tin Tức Số</div><div class="hk-sep"></div><div class="hk-bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></div><div class="hk-bbw">Bot Bán Hàng</div></div>
  <div class="hk-badge"><span class="dot"></span><span class="lbl">Nguồn: Dân Trí · 21/12/2026</span></div>
  <div class="hk-name-wrap"><div class="hk-name w" id="hk-name1">Xuất nhập khẩu</div></div>
  <div class="hk-name-wrap"><div class="hk-name" id="hk-name2">1.255 tỷ USD</div></div>
  <div class="hk-sub" id="hk-sub">Ước cả năm 2026 của Việt Nam</div>
  <div class="hk-tags">
    <div class="hk-tag" id="hk-t1"><span class="dot"></span>Lần đầu vượt 1.000 tỷ USD</div>
    <div class="hk-tag warn" id="hk-t2"><span class="dot"></span>Nhưng nhập siêu khoảng 7 tỷ</div>
  </div>
</div>
""", """
    tl.fromTo('.hk-photo',{autoAlpha:0.5,scale:1.12},{autoAlpha:1,scale:1,duration:1.0,ease:'power2.out'},0);
    tl.to('.hk-photo img',{scale:1.06,duration:6,ease:'none'},1.0);
    tl.fromTo('.hk-panel',{y:48},{y:0,duration:0.55,ease:'power3.out'},0.1);
    tl.fromTo('.hk-masthead',{autoAlpha:0,y:14},{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'},0.3);
    tl.fromTo('.hk-badge',{autoAlpha:0,scale:0.9},{autoAlpha:1,scale:1,duration:0.36,ease:'back.out(1.7)'},0.52);
    tl.fromTo('#hk-name1',{yPercent:118},{yPercent:0,duration:0.6,ease:'power4.out'},0.75);
    tl.fromTo('#hk-name2',{yPercent:118},{yPercent:0,duration:0.65,ease:'power4.out'},0.94);
    tl.fromTo('#hk-sub',{autoAlpha:0,y:14},{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'},1.4);
    tl.fromTo('#hk-t1',{autoAlpha:0,x:-18},{autoAlpha:1,x:0,duration:0.36,ease:'power2.out'},1.8);
    tl.fromTo('#hk-t2',{autoAlpha:0,x:-18},{autoAlpha:1,x:0,duration:0.36,ease:'power2.out'},2.1);
""")
sfx += [('impact-bass-1.mp3', 0.9, 0.6, 0.35)]

# ---------------- 02 WHAT HAPPENED (image + headline + 2 tall metric chips) ----------------
t_nhung = find(2, 'nhưng'); t_khien = find(2, 'khiến'); t_7 = find(2, 'bảy')
frames['02-what'] = frame('02-what', CHIP + """
#img2 { left:64px; right:64px; top:300px; height:470px; }
#img2 img { object-position:50% 62%; transform-origin:60% 50%; }
#k2 { top:812px; }
#hd { position:absolute; left:64px; right:64px; top:862px; font-weight:900; font-size:60px; line-height:1.18; }
.w2 { top:1050px; width:464px; height:400px; padding:40px 36px; }
#w2a { left:64px; } #w2b { right:64px; }
.w2 .cv { margin-top:30px; font-size:124px; }
.w2 .un { margin-top:8px; font-weight:800; font-size:36px; }
.w2 .cs { margin-top:22px; }
""", """
<div class="imgcard" id="img2"><img src="assets/img/article-hero.jpg" alt=""><div class="credit">Ảnh: Dân Trí</div></div>
<div class="kick" id="k2"><span class="bar"></span>Bộ Công Thương · chiều 21/12</div>
<div id="hd"><div class="ln"><span id="h1">Kỷ lục thương mại,</span></div><div class="ln"><span id="h2">nhưng <span class="r">nhập nhiều hơn xuất</span></span></div></div>
<div class="chip w2" id="w2a"><div class="ck">Tổng kim ngạch</div><div class="cv o" id="n1255">1.255</div><div class="un">tỷ USD</div><div class="cs">ước cả năm 2026</div></div>
<div class="chip red w2" id="w2b"><div class="ck">Nhập siêu</div><div class="cv r" id="n7">~7</div><div class="un">tỷ USD</div><div class="cs">nhập khẩu trừ xuất khẩu</div></div>
""", slide('#img2', 0.05, 0.6, 50) + "    tl.fromTo('#img2 img',{scale:1.25},{scale:1.36,duration:7.3,ease:'none'},0);\n"
    + fade('#k2', 0.35) + wipe('#h1', 0.6) + wipe('#h2', t_nhung - 0.1)
    + slide('#w2a', 1.0, 0.5, 50) + count('#n1255', 700, 1255, 1.1, 0.9)
    + slide('#w2b', t_khien - 0.1, 0.5, 50)
    + f"    tl.fromTo('#n7',{{scale:0.7}},{{scale:1,duration:0.45,ease:'back.out(2)',transformOrigin:'0% 50%'}},{t_7 - 0.05:.2f});\n")
sfx += [('whoosh-short.mp3', FS[1] - 0.1, 0.5, 0.3), ('pop.mp3', FS[1] + 1.05, 0.4, 0.22), ('pop.mp3', FS[1] + t_7 - 0.05, 0.4, 0.25)]

# ---------------- 03 KEY FACTS (watermark % + 3 stacked facts) ----------------
t_313 = find(3, '31,3%'); t_vuot = find(3, 'vượt'); t_nk = find(3, 'nhập'); t_387 = find(3, '38,7%')
frames['03-facts'] = frame('03-facts', CHIP + """
.f3 { position:absolute; left:64px; right:64px; background:rgba(18,23,36,0.92); border-radius:24px; border:1.5px solid rgba(255,255,255,0.1); border-left:10px solid #FF5A1F; box-shadow:0 0 40px rgba(255,90,31,0.14); opacity:0; }
.f3.red { border-left-color:#FF4438; }
.f3 .ti { position:absolute; left:40px; top:34px; font-weight:800; font-size:38px; }
.f3 .rng { position:absolute; left:40px; top:104px; font-weight:900; font-size:76px; letter-spacing:-0.02em; line-height:1.1; white-space:nowrap; }
.f3 .u { position:absolute; left:40px; top:204px; font-weight:600; font-size:28px; color:rgba(255,255,255,0.75); }
.f3 .pc { position:absolute; right:36px; top:84px; padding:20px 26px; border-radius:20px; border:3px solid #FF5A1F; background:rgba(255,90,31,0.1); font-weight:900; font-size:62px; line-height:1; color:#FF5A1F; opacity:0; white-space:nowrap; }
.f3 .pc.red { border-color:#FF4438; background:rgba(255,68,56,0.1); color:#FF4438; }
#f1 { top:470px; height:280px; } #f3c { top:1180px; height:280px; }
#f2 { top:785px; height:360px; }
.br { position:absolute; left:40px; right:36px; height:62px; opacity:0; }
.br .bl { position:absolute; left:0; top:15px; font-weight:700; font-size:27px; }
.br .bt2 { position:absolute; left:210px; top:6px; height:50px; border-radius:12px; transform-origin:0 50%; opacity:0; }
.br .bv { position:absolute; top:10px; font-weight:900; font-size:36px; white-space:nowrap; }
""", f"""
{wm('+31%', 860, 420)}
<div class="kick" id="kick"><span class="bar"></span>Số liệu chính</div>
<div class="head"><div class="ln"><span id="h3">Cả hai chiều <span class="o">tăng hơn 30%</span></span></div></div>
<div class="f3" id="f1"><div class="ti">Xuất khẩu</div><div class="rng">623-625</div><div class="u">tỷ USD, ước cả năm</div><div class="pc" id="p1">+31,3%</div></div>
<div class="f3" id="f2"><div class="ti">So với mục tiêu Chính phủ giao</div>
  <div class="br" id="r1" style="top:120px"><div class="bl">Mục tiêu</div><div class="bt2" id="b1" style="width:233px;background:rgba(255,255,255,0.38)"></div><div class="bv" style="left:470px">15-16%</div></div>
  <div class="br" id="r2" style="top:212px"><div class="bl">Ước đạt</div><div class="bt2" id="b2" style="width:470px;background:linear-gradient(90deg,#FF5A1F,#FF7A45)"></div><div class="bv o" style="left:700px">31,3%</div></div>
  <div class="u" style="top:296px">Mức tăng kim ngạch xuất khẩu năm 2026</div></div>
<div class="f3 red" id="f3c"><div class="ti">Nhập khẩu</div><div class="rng">630-632</div><div class="u">tỷ USD, ước cả năm</div><div class="pc red" id="p3">+38,7%</div></div>
""", fade('#wm', 0.05, 0.8, 0, 0) + fade('#kick', 0.05) + wipe('#h3', 0.15) + slide('#f1', 0.3) + pop('#p1', t_313 - 0.1)
    + slide('#f2', t_vuot - 0.15) + fade('#r1', t_vuot + 0.15, 0.3, 0, 0) + growx('#b1', t_vuot + 0.2, 0.5)
    + fade('#r2', t_vuot + 0.6, 0.3, 0, 0) + growx('#b2', t_vuot + 0.65, 0.8)
    + smash(t_nk - 0.05) + slide('#f3c', t_nk - 0.05) + pop('#p3', t_387 - 0.1))
sfx += [('whoosh-short.mp3', FS[2] - 0.1, 0.5, 0.25), ('pop.mp3', FS[2] + t_313, 0.4, 0.22),
        ('click-soft.mp3', FS[2] + t_nk - 0.05, 0.3, 0.35), ('pop.mp3', FS[2] + t_387, 0.4, 0.22)]

# ---------------- 04 DATA MOMENT (focal number + 5-year ranked leaderboard) ----------------
t_930 = find(4, '930'); t_349 = find(4, '34,9%'); t_18 = find(4, '1,8')
LB = [('2026', 1255, '1.255'), ('2025', 930, '930'), ('2024', 787, '787'), ('2022', 730, '730'), ('2023', 681, '681')]
BARW = 530
rows = "".join(
    f'<div class="lr{" top" if k == 0 else ""}" id="lr{k}" style="top:{34 + k * 104}px"><div class="rk">{k + 1}</div><div class="yr">{y}{"*" if k == 0 else ""}</div>'
    f'<div class="tr"><div class="fl" id="fl{k}" style="width:{BARW * v / 1255:.0f}px"></div></div><div class="vl" id="vl{k}">{s}</div></div>'
    for k, (y, v, s) in enumerate(LB))
frames['04-data'] = frame('04-data', CHIP + """
#big { position:absolute; left:56px; top:368px; font-weight:900; font-size:236px; line-height:1; letter-spacing:-0.05em; color:#FF5A1F; opacity:0; white-space:nowrap; }
#bu { position:absolute; left:768px; top:442px; font-weight:800; font-size:46px; line-height:1.2; opacity:0; }
#bu small { display:block; font-weight:600; font-size:28px; color:rgba(255,255,255,0.75); }
#lb { left:64px; right:64px; top:632px; height:560px; }
.lr { position:absolute; left:28px; right:28px; height:86px; opacity:0; }
.rk { position:absolute; left:0; top:17px; width:52px; height:52px; border-radius:50%; border:2px solid rgba(255,255,255,0.35); display:flex; align-items:center; justify-content:center; font-weight:800; font-size:26px; }
.yr { position:absolute; left:66px; top:23px; font-weight:800; font-size:32px; }
.tr { position:absolute; left:190px; top:16px; width:530px; height:54px; border-radius:12px; background:rgba(255,255,255,0.05); }
.fl { height:54px; border-radius:12px; background:rgba(255,255,255,0.34); transform-origin:0 50%; opacity:0; }
.vl { position:absolute; right:0; top:19px; font-weight:900; font-size:40px; line-height:1.2; }
.lr.top .rk { background:#FF5A1F; border-color:#FF5A1F; color:#0B0E14; } .lr.top .yr, .lr.top .vl { color:#FF5A1F; }
.lr.top .fl { background:linear-gradient(90deg,#FF5A1F,#FF7A45); }
.d4 { top:1222px; width:464px; height:190px; padding:28px 34px; }
#d4a { left:64px; } #d4b { right:64px; }
.d4 .cv { font-size:78px; } .d4 .cs { margin-top:14px; }
#src4 { position:absolute; left:64px; right:64px; top:1432px; font-weight:500; font-size:22px; color:rgba(255,255,255,0.65); opacity:0; }
""", f"""
<div class="kick" id="kick"><span class="bar"></span>Xếp hạng 5 năm gần nhất</div>
<div id="big">1.255</div><div id="bu">tỷ USD<small>ước năm 2026</small></div>
<div class="card" id="lb">{rows}</div>
<div class="chip d4" id="d4a"><div class="cv o">+34,9%</div><div class="cs">so với năm 2025</div></div>
<div class="chip d4" id="d4b"><div class="cv o">&gt; 1,8 lần</div><div class="cs">so với năm 2023</div></div>
<div id="src4">* Số ước tính. Đơn vị: tỷ USD. Số liệu theo năm: biểu đồ VnExpress</div>
""", fade('#kick', 0.05) + pop('#big', 0.1, 0.5) + count('#big', 681, 1255, 0.15, 1.1) + fade('#bu', 0.6)
    + slide('#lb', 0.25)
    + "".join(fade(f'#lr{k}', 0.45 + k * 0.16, 0.3, -20, 0) + growx(f'#fl{k}', 0.55 + k * 0.16, 0.8) for k in range(5))
    + f"    tl.to('#fl1',{{keyframes:[{{backgroundColor:'rgba(255,255,255,0.75)',duration:0.25}},{{backgroundColor:'rgba(255,255,255,0.34)',duration:0.9}}]}},{t_930 - 0.05:.2f});\n"
    + fade('#src4', 1.6) + slide('#d4a', t_349 - 0.15, 0.45, 40) + slide('#d4b', t_18 - 0.15, 0.45, 40)
    + f"    tl.to('#fl4',{{keyframes:[{{backgroundColor:'rgba(255,255,255,0.75)',duration:0.25}},{{backgroundColor:'rgba(255,255,255,0.34)',duration:0.9}}]}},{t_18 + 0.3:.2f});\n")
sfx += [('whoosh-short.mp3', FS[3] - 0.1, 0.5, 0.25), ('impact-bass-1.mp3', FS[3] + 0.9, 0.6, 0.25),
        ('pop.mp3', FS[3] + t_349 - 0.1, 0.4, 0.22), ('pop.mp3', FS[3] + t_18 - 0.1, 0.4, 0.22)]


# ---------------- 05 CONTEXT (3 stacked reason chips) ----------------
def svg(p):
    return f'<svg viewBox="0 0 48 48" fill="none" stroke="#FF5A1F" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'


IC = [svg('<path d="M24 5l17 9v20l-17 9-17-9V14z"/><path d="M7 14l17 9 17-9M24 23v20"/>'),
      svg('<rect x="13" y="13" width="22" height="22" rx="3"/><rect x="20" y="20" width="8" height="8"/><path d="M18 13V6M24 13V6M30 13V6M18 42v-7M24 42v-7M30 42v-7M13 18H6M13 24H6M13 30H6M42 18h-7M42 24h-7M42 30h-7"/>'),
      svg('<path d="M27 4L10 27h12l-2 17 18-24H26z"/>')]
t_ngl = find(5, 'nguyên'); t_mo = find(5, 'mở'); t_dt = find(5, 'ngành'); t_bd = find(5, 'biến')
RS = [('Nguyên liệu, linh kiện,<br>máy móc', 'Nhập nhiều để mở rộng sản xuất và xuất khẩu'),
      ('Ngành điện tử', 'Nhu cầu nhập khẩu tăng cao đặc biệt ở ngành này'),
      ('Năng lượng thế giới', 'Biến động giá cả và chi phí nhập khẩu')]
rs = "".join(f'<div class="chip rs" id="rs{k}" style="top:{560 + k * 306}px"><div class="ri">{IC[k]}</div><div class="rt"><b>{a}</b><span>{b}</span></div></div>' for k, (a, b) in enumerate(RS))
frames['05-context'] = frame('05-context', CHIP + """
.rs { left:64px; right:64px; height:280px; padding:0 40px; display:flex; align-items:center; gap:38px; }
.ri { width:132px; height:132px; padding:28px; border-radius:28px; background:rgba(255,90,31,0.14); flex:none; } .ri svg { display:block; width:100%; height:100%; }
.rt b { display:block; font-weight:900; font-size:45px; line-height:1.18; } .rt span { display:block; margin-top:14px; font-weight:600; font-size:30px; line-height:1.32; text-wrap:balance; color:rgba(255,255,255,0.8); }
""", f"""
<div class="kick" id="kick"><span class="bar"></span>Theo Bộ Công Thương</div>
<div class="head"><div class="ln"><span id="h5a">Vì sao Việt Nam</span></div><div class="ln"><span id="h5b"><span class="r">nhập siêu khoảng 7 tỷ USD</span>?</span></div></div>
{rs}
""", fade('#kick', 0.05) + wipe('#h5a', 0.15) + wipe('#h5b', 0.35)
    + slide('#rs0', t_ngl - 0.2) + slide('#rs1', t_dt - 0.2) + slide('#rs2', t_bd - 0.2)
    + "".join(f"    tl.fromTo('#rs{k} .ri',{{scale:0.6}},{{scale:1,duration:0.45,ease:'back.out(1.8)'}},{t:.2f});\n" for k, t in enumerate((t_ngl, t_dt, t_bd)))
    + f"    tl.fromTo('#rs0 span',{{opacity:0.35}},{{opacity:1,duration:0.4,ease:'none'}},{t_mo - 0.1:.2f});\n")
sfx += [('whoosh-short.mp3', FS[4] - 0.1, 0.5, 0.25), ('pop.mp3', FS[4] + t_ngl - 0.1, 0.4, 0.2), ('pop.mp3', FS[4] + t_dt - 0.1, 0.4, 0.2), ('pop.mp3', FS[4] + t_bd - 0.1, 0.4, 0.2)]

# ---------------- 06 IMPACT (2 big chips + continuing watermark) ----------------
t_khoi = find(6, 'khối'); t_den = find(6, 'đến'); t_38 = find(6, '38'); t_65 = find(6, '65%')
frames['06-impact'] = frame('06-impact', CHIP + """
#i1 { left:64px; right:64px; top:520px; height:370px; padding:40px 44px; }
#i1 .t { margin-top:22px; font-weight:900; font-size:52px; line-height:1.18; }
#i1 .cs { margin-top:24px; font-size:31px; }
#i2 { left:64px; right:64px; top:925px; height:530px; }
#i2 .ck { position:absolute; left:44px; top:40px; }
#i2 .cv { position:absolute; left:38px; top:96px; font-size:220px; opacity:0; }
#i2 .cs { position:absolute; left:44px; top:346px; width:400px; font-size:31px; }
.vb { position:absolute; bottom:96px; width:130px; border-radius:14px 14px 0 0; transform-origin:50% 100%; opacity:0; }
.vk { position:absolute; bottom:28px; width:210px; text-align:center; font-weight:700; font-size:25px; line-height:1.15; color:rgba(255,255,255,0.8); }
#pl { position:absolute; right:60px; top:42px; width:210px; text-align:center; font-weight:900; font-size:58px; line-height:1; color:#FF4438; opacity:0; }
""", f"""
{wm('38', 1010, 760)}
<div class="kick" id="kick"><span class="bar"></span>Mặt còn lại của kỷ lục</div>
<div class="head"><div class="ln"><span id="h6a">Tăng trưởng <span class="r">chưa thực sự</span></span></div><div class="ln"><span id="h6b"><span class="r">bền vững</span></span></div></div>
<div class="chip" id="i1"><div class="ck">Khối đầu tư nước ngoài (FDI)</div><div class="t">Vẫn chiếm <span class="o">tỷ trọng lớn</span> trong xuất khẩu</div><div class="cs">Năng lực xuất khẩu của doanh nghiệp trong nước còn hạn chế</div></div>
<div class="chip red" id="i2"><div class="ck">Phòng vệ thương mại</div><div class="cv r" id="n38">38</div><div class="cs">vụ điều tra mới với hàng Việt, đến hết tháng 11</div>
<div id="pl">+65%</div><div class="vb" id="v1" style="right:330px;height:188px;background:rgba(255,255,255,0.36)"></div><div class="vb" id="v2" style="right:100px;height:310px;background:#FF4438"></div>
<div class="vk" style="right:290px">Cả năm 2025</div><div class="vk" style="right:60px">11 tháng 2026</div></div>
""", fade('#wm', 0.05, 0.8, 0, 0) + fade('#kick', 0.05) + wipe('#h6a', 0.3) + wipe('#h6b', 0.6)
    + slide('#i1', t_khoi - 0.15) + smash(t_den - 0.05) + slide('#i2', t_den - 0.05)
    + fade('#n38', t_38 - 0.2, 0.3, 0, 0) + count('#n38', 0, 38, t_38 - 0.2, 0.7, 'int')
    + "".join(f"    tl.fromTo('{s}',{{opacity:0,scaleY:0}},{{opacity:1,scaleY:1,duration:0.7,ease:'power3.out'}},{t:.2f});\n" for s, t in (('#v1', t_65 - 0.6), ('#v2', t_65 - 0.3)))
    + pop('#pl', t_65 + 0.1))
sfx += [('whoosh-short.mp3', FS[5] - 0.1, 0.5, 0.25), ('pop.mp3', FS[5] + t_khoi - 0.1, 0.4, 0.2),
        ('click-soft.mp3', FS[5] + t_den - 0.05, 0.3, 0.35), ('pop.mp3', FS[5] + t_65 + 0.1, 0.4, 0.22)]

# ---------------- 07 CTA (fixed brand layout, orange) ----------------
t_bao = find(7, 'bước'); t_hay = find(7, 'hay'); t_khep = find(7, 'thiếu'); t_hay2 = find(7, 'hãy')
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
  <div class="t-head"><div class="ln"><span id="t-h1">Kỷ lục 1.255 tỷ USD:</span></div><div class="ln"><span id="t-h2"><span class="o">bước tiến</span> hay <span class="r">mối lo</span>?</span></div></div>
  <div class="t-sub" id="t-sub">Tăng 34,9% nhưng nhập siêu khoảng 7 tỷ USD</div>
  <div class="t-opts">
    <div class="t-opt up" id="t-o1"><div class="emo"></div><div class="olab">Bước tiến lớn<br>của thương mại</div></div>
    <div class="t-vs" id="t-vs">VS</div>
    <div class="t-opt down" id="t-o2"><div class="emo"></div><div class="olab">Vẫn còn thiếu<br>bền vững</div></div>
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


fix(2, 'thương', 'Thương')
fix(2, '12,', '12.')
fix(2, 'nhưng', 'Nhưng')
fix(2, 'bảy', '7')
fix(5, 'thương,', 'Thương,')
fix(7, 'khẩu,', 'khẩu:')
fix(7, 'lớn', 'lớn,')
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


rnd = mulberry32(20261222)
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
<div id="brand-anchor"><div id="ba-source"><span class="dot"></span><span>Nguồn: Dân Trí, VnExpress</span></div><div id="ba-brand"><span class="mark"><img src="public/logo.png" alt=""></span><span class="word">Tin Tức Số</span><span class="sep"></span><span class="bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></span></div></div>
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
