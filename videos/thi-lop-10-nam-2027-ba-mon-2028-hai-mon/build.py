#!/usr/bin/env python3
"""Build index.html + 7 frames for thi-lop-10-nam-2027-ba-mon-2028-hai-mon (style 3-ticker-tape).
Timing = real Vbee voice durations (ffprobe) + ElevenLabs STT word timestamps."""
import json, subprocess, html, math

PAD = 0.38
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

def countdec(sel, a, b, t, d=0.9, suffix=''):
    """Count with 1 decimal, Vietnamese comma; integers shown without decimal."""
    f = "(Math.abs(o.v-Math.round(o.v))<0.05?String(Math.round(o.v)):o.v.toFixed(1).replace('.',','))"
    return (f"    (function(){{var o={{v:{a}}};var el=document.querySelector('{sel}');tl.to(o,{{v:{b},duration:{d},ease:'power2.out',"
            f"onUpdate:function(){{el.textContent={f}+'{suffix}';}}}},{max(0.05, t):.2f});}})();\n")


def draw(sel, t, d=0.6):
    return f"    tl.fromTo('{sel}',{{opacity:0,strokeDashoffset:100}},{{opacity:1,strokeDashoffset:0,duration:{d},ease:'power2.inOut'}},{max(0.05, t):.2f});\n"


def grow(sel, t, d=0.6, origin='50% 100%'):
    return f"    tl.fromTo('{sel}',{{autoAlpha:0,scaleY:0,transformOrigin:'{origin}'}},{{autoAlpha:1,scaleY:1,duration:{d},ease:'power3.out'}},{max(0.05, t):.2f});\n"


def growx(sel, t, d=0.6):
    return f"    tl.fromTo('{sel}',{{autoAlpha:0,scaleX:0,transformOrigin:'0% 50%'}},{{autoAlpha:1,scaleX:1,duration:{d},ease:'power3.out'}},{max(0.05, t):.2f});\n"


def smash(T):
    return (f"    tl.fromTo('#cutflash',{{opacity:0}},{{opacity:0.55,duration:0.05,ease:'none'}},{T:.2f});\n"
            f"    tl.to('#cutflash',{{opacity:0,duration:0.16,ease:'power1.in'}},{T + 0.05:.2f});\n"
            f"    tl.fromTo('#content',{{scale:1}},{{scale:0.986,duration:0.06,ease:'power1.out'}},{T:.2f});\n"
            f"    tl.to('#content',{{scale:1,duration:0.14,ease:'power2.out'}},{T + 0.061:.2f});\n")


# ---------------- 01 HOOK (fixed brand layout + Bot Bán Hàng masthead) ----------------
frames['01-hook'] = frame('01-hook', """
#root { background:#0B0E14; }
.hk-photo { position:absolute; left:0; right:0; top:0; height:820px; overflow:hidden; background:#05070c; }
.hk-photo img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:60% 45%; }
.hk-scrim { position:absolute; inset:0; background:linear-gradient(180deg, rgba(11,14,20,0.10) 0%, rgba(11,14,20,0.18) 55%, rgba(11,14,20,0.99) 100%); }
.hk-credit { position:absolute; right:24px; top:720px; padding:5px 10px; border-radius:6px; background:rgba(11,14,20,0.78); font-weight:500; font-size:22px; color:rgba(255,255,255,0.9); }
.hk-panel { position:absolute; left:0; right:0; top:780px; bottom:0; background:#0B0E14; padding:46px 60px 80px; display:flex; flex-direction:column; align-items:flex-start; }
.hk-masthead { display:flex; align-items:center; gap:13px; margin-bottom:38px; opacity:0; }
.hk-logo { width:52px; height:52px; flex:none; } .hk-logo img { display:block; width:100%; height:100%; }
.hk-mw { font-weight:800; font-size:30px; letter-spacing:0.01em; color:#fff; }
.hk-sep { width:2px; height:34px; background:rgba(255,255,255,0.35); margin:0 6px; flex:none; }
.hk-bbh { width:48px; height:52px; flex:none; } .hk-bbh img { display:block; width:100%; height:100%; }
.hk-bbw { font-weight:700; font-size:26px; letter-spacing:0.01em; color:rgba(255,255,255,0.92); }
.hk-badge { display:inline-flex; align-items:center; gap:12px; padding:8px 18px 8px 8px; border-radius:100px; border:1.5px solid rgba(255,90,31,0.85); background:rgba(255,90,31,0.1); margin-bottom:40px; opacity:0; }
.hk-badge .rg { width:30px; height:30px; border-radius:50%; border:3px solid #FF5A1F; display:flex; align-items:center; justify-content:center; flex:none; }
.hk-badge .rg .dot { width:7px; height:7px; border-radius:50%; background:#FF5A1F; }
.hk-badge span.lbl { font-weight:500; font-size:22px; letter-spacing:0.03em; color:#fff; white-space:nowrap; }
.hk-name-wrap { overflow:hidden; padding-top:26px; margin-top:-26px; } .hk-name-wrap + .hk-name-wrap { margin-top:-18px; }
.hk-name { font-weight:900; font-size:150px; line-height:1.1; letter-spacing:-0.02em; color:#FF5A1F; white-space:nowrap; }
.hk-name.w { color:#fff; font-size:86px; line-height:1.18; }
.hk-tags { display:flex; flex-direction:column; gap:24px; margin-top:44px; }
.hk-tag { display:flex; align-items:center; font-weight:800; font-size:42px; line-height:1.2; color:#fff; opacity:0; }
.hk-tag { color:#FF5A1F; } .hk-tag.warn { color:#FF4438; }
.hk-tag .dot { display:inline-block; width:16px; height:16px; border-radius:50%; background:currentColor; margin-right:18px; flex:none; }
""", """
<div class="hk-photo"><img src="assets/img/article-hero.jpg" alt=""><div class="hk-scrim"></div></div>
<div class="hk-credit">Ảnh: Tuổi Trẻ</div>
<div class="hk-panel">
  <div class="hk-masthead"><div class="hk-logo"><img src="public/logo.png" alt=""></div><div class="hk-mw">Tin Tức Số</div><div class="hk-sep"></div><div class="hk-bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></div><div class="hk-bbw">Bot Bán Hàng</div></div>
  <div class="hk-badge"><span class="rg"><span class="dot"></span></span><span class="lbl">Nguồn: Tuổi Trẻ, VnExpress, Dân Trí · 23/12/2026</span></div>
  <div class="hk-name-wrap"><div class="hk-name w" id="hk-name1">Thi lớp 10 năm 2027</div></div>
  <div class="hk-name-wrap"><div class="hk-name" id="hk-name2">Vẫn 3 môn</div></div>
  <div class="hk-tags">
    <div class="hk-tag" id="hk-t1"><span class="dot"></span>Từ 2028: chỉ còn toán, ngữ văn</div>
    <div class="hk-tag warn" id="hk-t2"><span class="dot"></span>Lo tiếng Anh bị xem nhẹ</div>
  </div>
</div>
""", """
    tl.fromTo('.hk-photo',{autoAlpha:0.5,scale:1.12},{autoAlpha:1,scale:1,duration:1.0,ease:'power2.out'},0);
    tl.to('.hk-photo img',{scale:1.06,duration:5,ease:'none'},1.0);
    tl.fromTo('.hk-panel',{y:48},{y:0,duration:0.55,ease:'power3.out'},0.1);
    tl.fromTo('.hk-masthead',{autoAlpha:0,y:14},{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'},0.3);
    tl.fromTo('.hk-badge',{autoAlpha:0,scale:0.9},{autoAlpha:1,scale:1,duration:0.36,ease:'back.out(1.7)'},0.52);
    tl.fromTo('#hk-name1',{yPercent:140},{yPercent:0,duration:0.65,ease:'power4.out'},0.8);
    tl.fromTo('#hk-name2',{yPercent:140},{yPercent:0,duration:0.65,ease:'power4.out'},0.94);
    tl.fromTo('#hk-t1',{autoAlpha:0,x:-18},{autoAlpha:1,x:0,duration:0.36,ease:'power2.out'},1.9);
    tl.fromTo('#hk-t2',{autoAlpha:0,x:-18},{autoAlpha:1,x:0,duration:0.36,ease:'power2.out'},2.6);
""")
sfx += [('impact-bass-1.mp3', 0.32, 0.6, 0.35)]



# ================= style 3-ticker-tape (index 2) — 5 middle acts, "changelog của kỳ thi" =================
TICK = """
.band { position:absolute; left:0; right:0; height:108px; border-top:3px solid #FF5A1F; border-bottom:3px solid #FF5A1F; background:#0B0E14; overflow:hidden; opacity:0; }
.band .live { position:absolute; left:0; top:0; bottom:0; width:210px; display:flex; align-items:center; justify-content:center; gap:13px; background:#FF5A1F; z-index:2; font-weight:900; font-size:30px; letter-spacing:0.1em; color:#0B0E14; }
.band .live i { width:16px; height:16px; border-radius:50%; background:#0B0E14; }
.band .track { position:absolute; left:236px; top:0; bottom:0; display:flex; align-items:center; white-space:nowrap; font-weight:700; font-size:34px; color:#fff; }
.band .track b { color:#FF5A1F; margin:0 24px; font-weight:900; }
.typ { display:inline-block; white-space:nowrap; clip-path:inset(0 100% 0 0); }
.rule { position:absolute; left:64px; right:64px; height:3px; background:#FF5A1F; transform-origin:0 50%; transform:scaleX(0); }
.up { display:inline-block; width:0; height:0; border-left:17px solid transparent; border-right:17px solid transparent; border-bottom:28px solid #FF5A1F; }
.dn { display:inline-block; width:0; height:0; border-left:17px solid transparent; border-right:17px solid transparent; border-top:28px solid #FF5A1F; }
.up.r { border-bottom-color:#FF4438; } .dn.r { border-top-color:#FF4438; }
"""


def typ(sel, n, t, d=None):
    d = d or min(0.9, 0.05 * n)
    return f"    tl.fromTo('{sel}',{{clipPath:'inset(0 100% 0 0)'}},{{clipPath:'inset(0 0% 0 0)',duration:{d:.2f},ease:'steps({n})'}},{max(0.05, t):.2f});\n"


# ---------------- 02 WHAT HAPPENED: headline / photo / live band / diff lines ----------------
t_cong = find(2, 'công'); t_du = find(2, 'dự'); t_de = find(2, 'đề'); t_ngay = find(2, 'ngay')
TRK = 'QUY CHẾ TIẾP NHẬN HỌC SINH ĐẦU CẤP<b>/</b>Công bố 23/12/2026<b>/</b>2027: ba môn<b>/</b>2028: hai môn<b>/</b>'
frames['02-what'] = frame('02-what', TICK + """
.w-head { position:absolute; left:64px; right:64px; top:352px; font-weight:900; font-size:68px; line-height:1.18; letter-spacing:-0.01em; }
.w-card { left:64px; right:64px; top:560px; height:480px; }
.w-card img { object-position:50% 40%; }
.w-band { top:1086px; }
.df { position:absolute; left:64px; right:64px; height:112px; border-radius:16px; display:flex; align-items:center; padding:0 30px; font-weight:800; font-size:39px; opacity:0; }
.df .sg { width:52px; font-weight:900; font-size:52px; flex:none; }
.df .k { width:230px; font-weight:700; font-size:27px; letter-spacing:0.02em; color:rgba(255,255,255,0.75); flex:none; }
.df .v { position:relative; white-space:nowrap; }
.df.old { top:1236px; background:rgba(255,68,56,0.12); border:2px solid rgba(255,68,56,0.6); } .df.old .sg { color:#FF4438; } .df.old .v { color:rgba(255,255,255,0.75); }
.df.old .st { position:absolute; left:-6px; right:-6px; top:54%; height:5px; background:#FF4438; transform-origin:0 50%; transform:scaleX(0); }
.df.new { top:1364px; background:rgba(255,90,31,0.14); border:2px solid #FF5A1F; } .df.new .sg, .df.new .v { color:#FF5A1F; }
""", f"""
<div class="kick" id="w-k"><span class="bar"></span>Trưa 23/12/2026</div>
<div class="w-head"><div class="ln"><span id="w-h1">Bộ GD&amp;ĐT công bố</span></div><div class="ln"><span id="w-h2"><span class="o">quy chế mới</span> vào lớp 10</span></div></div>
<div class="imgcard w-card" id="w-card"><img src="assets/img/classroom.jpg" alt=""><div class="credit">Ảnh: Dân Trí</div></div>
<div class="band w-band" id="w-band" data-layout-allow-overflow><div class="live" data-layout-allow-overlap><i id="w-ld"></i>TIN MỚI</div><div class="track" id="w-track" data-layout-allow-overflow data-layout-allow-overlap>{TRK * 3}</div></div>
<div class="df old" id="w-old"><span class="sg">−</span><span class="k">Dự thảo</span><span class="v">Thi 2 môn từ 2027<span class="st" id="w-st"></span></span></div>
<div class="df new" id="w-new"><span class="sg">+</span><span class="k">Quy chế</span><span class="v">Thi 2 môn từ 2028</span></div>
""", fade('#w-k', 0.05, x=-16, y=0) + wipe('#w-h1', 0.12) + wipe('#w-h2', 0.3)
    + slide('#w-card', 0.35, y=40) + f"    tl.to('#w-card img',{{scale:1.08,duration:{FD[1] - 0.4:.2f},ease:'none'}},0.35);\n"
    + "    tl.fromTo('#w-band',{autoAlpha:0,scaleY:0.2},{autoAlpha:1,scaleY:1,duration:0.4,ease:'power3.out'},0.9);\n"
    + f"    tl.fromTo('#w-track',{{x:0}},{{x:-1500,duration:{FD[1]:.2f},ease:'none'}},0);\n"
    + "    tl.to('#w-ld',{opacity:0.15,duration:0.45,ease:'sine.inOut',repeat:17,yoyo:true},0.3);\n"
    + fade('#w-old', t_du - 0.1, x=-30, y=0) + fade('#w-new', t_ngay + 0.9, x=-30, y=0)
    + f"    tl.to('#w-st',{{scaleX:1,duration:0.4,ease:'power2.inOut'}},{t_ngay + 0.55:.2f});\n")
sfx += [('whoosh-short.mp3', FS[1] - 0.1, 0.5, 0.3), ('click-soft.mp3', FS[1] + t_du, 0.3, 0.25), ('pop.mp3', FS[1] + t_ngay + 0.9, 0.4, 0.28)]

# ---------------- 03 KEY FACTS: two release entries typed as feed ----------------
t3 = {k: find(3, w, n) for k, w, n in (('toan', 'toán', 0), ('van', 'ngữ', 0), ('thu', 'thứ', 0), ('cham', 'chậm', 0), ('tu', 'từ', 0), ('van2', 'ngữ', 1), ('toan2', 'toán', 1))}


def rel(i, top, pre, val, tag, cls=''):
    return f'<div class="rl {cls}" id="r{i}" style="top:{top}px"><span class="pre">{pre}</span><span class="typ" id="rv{i}">{val}</span><span class="tg" id="rt{i}">{tag}</span></div>'


frames['03-facts'] = frame('03-facts', TICK + """
.vh { position:absolute; left:64px; right:64px; display:flex; align-items:center; gap:24px; opacity:0; }
.vh .yr { padding:6px 24px; border-radius:12px; background:#FF5A1F; color:#0B0E14; font-weight:900; font-size:60px; line-height:1.15; }
.vh .yl { font-weight:700; font-size:36px; color:#fff; }
.vh.b .yr { background:transparent; color:#FF5A1F; box-shadow:inset 0 0 0 4px #FF5A1F; }
.rl { position:absolute; left:64px; right:64px; height:104px; display:flex; align-items:center; border-bottom:2px solid rgba(255,255,255,0.13); opacity:0; }
.rl .pre { width:56px; font-weight:900; font-size:46px; color:#FF5A1F; flex:none; }
.rl .typ { font-weight:800; font-size:54px; line-height:1.3; }
.rl .tg { margin-left:auto; font-weight:700; font-size:30px; color:rgba(255,255,255,0.8); opacity:0; }
.rl.hot .typ { color:#FF5A1F; } .rl.hot .tg { color:#fff; }
.dl { position:absolute; left:64px; right:64px; top:838px; height:96px; border-radius:16px; background:#121724; border:1.5px solid rgba(255,90,31,0.6); display:flex; align-items:center; justify-content:space-between; padding:0 30px; font-weight:600; font-size:33px; opacity:0; }
.dl b { font-weight:900; font-size:46px; color:#FF5A1F; }
.big { position:absolute; left:64px; right:64px; height:134px; display:flex; align-items:center; border-bottom:2px solid rgba(255,255,255,0.13); opacity:0; }
.big .pre { width:56px; font-weight:900; font-size:46px; color:#FF5A1F; flex:none; }
.big .nm { font-weight:800; font-size:54px; }
.big .tm { margin-left:auto; font-weight:900; font-size:60px; color:#FF5A1F; white-space:nowrap; } .big .tm small { font-size:32px; font-weight:700; color:#fff; margin-left:12px; }
""", '<div class="kick" id="f-k"><span class="bar"></span>Thi môn gì, khi nào</div>'
    '<div class="vh" id="va" style="top:380px"><span class="yr">2027</span><span class="yl">Học sinh lớp 9 năm nay</span></div>'
    + rel(0, 488, '&gt;', 'Toán', 'bắt buộc') + rel(1, 594, '&gt;', 'Ngữ văn', 'bắt buộc') + rel(2, 700, '+', 'Môn thứ ba', 'địa phương chọn', 'hot')
    + '<div class="dl" id="f-dl"><span>Công bố môn thứ ba chậm nhất</span><b>31/3/2027</b></div>'
    '<div class="vh b" id="vb" style="top:1034px"><span class="yr">2028</span><span class="yl">Chỉ còn hai môn</span></div>'
    '<div class="big" id="b0" style="top:1142px"><span class="pre">&gt;</span><span class="nm">Ngữ văn</span><span class="tm">120<small>phút</small></span></div>'
    '<div class="big" id="b1" style="top:1286px"><span class="pre">&gt;</span><span class="nm">Toán</span><span class="tm">90 <small style="margin:0 12px 0 0">hoặc</small>120<small>phút</small></span></div>',
    fade('#f-k', 0.05, x=-16, y=0) + fade('#va', 0.12, x=-30, y=0)
    + ''.join(f"    tl.to('#r{i}',{{autoAlpha:1,duration:0.15,ease:'none'}},{t - 0.12:.2f});\n" + typ(f'#rv{i}', n, t - 0.05) + fade(f'#rt{i}', t2, x=14, y=0)
              for i, t, n, t2 in ((0, t3['toan'], 5, find(3, 'bắt')), (1, t3['van'], 8, find(3, 'bắt') + 0.1), (2, t3['thu'], 11, find(3, 'địa'))))
    + slide('#f-dl', t3['cham'] - 0.1, y=24) + smash(t3['tu'] - 0.1) + fade('#vb', t3['tu'] - 0.05, x=-30, y=0)
    + fade('#b0', t3['van2'] - 0.1, x=-30, y=0) + fade('#b1', t3['toan2'] - 0.1, x=-30, y=0))
sfx += [('whoosh-short.mp3', FS[2] - 0.1, 0.5, 0.25), ('click-soft.mp3', FS[2] + t3['thu'], 0.3, 0.22), ('click-soft.mp3', FS[2] + t3['tu'] - 0.1, 0.3, 0.35)]

# ---------------- 04 DATA MOMENT: ticker code -> 29/34 between two rules + 34-cell tape ----------------
t_29 = find(4, '29'); t_dong = find(4, 'đồng'); t_nhung = find(4, 'nhưng'); t_lui = find(4, 'lùi'); t_nha = find(4, 'nhà')
cells = ''.join(f'<i class="cl{" on" if k < 29 else ""}"></i>' for k in range(34))
frames['04-data'] = frame('04-data', TICK + """
.code { position:absolute; left:64px; top:372px; display:flex; align-items:center; gap:24px; opacity:0; }
.code b { padding:8px 22px; background:#FF5A1F; color:#0B0E14; font-weight:900; font-size:46px; letter-spacing:0.08em; border-radius:10px; } .code span { font-weight:600; font-size:34px; }
.num { position:absolute; left:64px; right:64px; top:500px; display:flex; align-items:baseline; justify-content:center; font-weight:900; line-height:1.1; opacity:0; }
.num .n { font-size:320px; letter-spacing:-0.04em; color:#FF5A1F; } .num .d { font-size:150px; color:#fff; margin-left:20px; }
.nl { position:absolute; left:64px; right:64px; top:900px; text-align:center; font-weight:700; font-size:40px; line-height:1.3; opacity:0; }
.tape { position:absolute; left:64px; right:64px; top:1034px; height:64px; display:flex; gap:6px; }
.cl { flex:1; border-radius:5px; background:rgba(255,255,255,0.16); opacity:0; } .cl.on { background:#FF5A1F; }
.lag { left:64px; right:64px; top:1160px; height:292px; padding:34px 36px; border-color:rgba(255,90,31,0.6); }
.lag .lab { font-size:26px; } .lag .mv { margin-top:14px; display:flex; align-items:center; gap:28px; font-weight:900; font-size:92px; line-height:1.1; }
.lag .mv .a { color:rgba(255,255,255,0.55); } .lag .mv .ar { width:110px; height:8px; background:#FF5A1F; position:relative; transform-origin:0 50%; transform:scaleX(0); } .lag .mv .ar::after { content:""; position:absolute; right:-4px; top:-14px; border-left:28px solid #FF5A1F; border-top:18px solid transparent; border-bottom:18px solid transparent; }
.lag .mv .b { color:#FF5A1F; opacity:0; } .lag .ds { margin-top:14px; font-weight:600; font-size:33px; opacity:0; }
""", f"""
<div class="kick" id="d-k"><span class="bar"></span>Góp ý dự thảo</div>
<div class="code" id="d-c"><b>TS10</b><span>Phương án thi hai môn</span></div>
<div class="rule" id="d-r1" style="top:480px"></div>
<div class="num" id="d-n"><span class="n" id="d-nn">0</span><span class="d">/34</span></div>
<div class="rule" id="d-r2" style="top:872px"></div>
<div class="nl" id="d-l">sở giáo dục và đào tạo <span class="o">đồng ý</span></div>
<div class="tape">{cells}</div>
<div class="card lag" id="d-lag"><div class="lab">Bộ vẫn lùi một năm</div><div class="mv"><span class="a">2027</span><span class="ar" id="d-ar"></span><span class="b" id="d-b">2028</span></div><div class="ds" id="d-ds">Để trường, giáo viên, học sinh kịp chuẩn bị</div></div>
""", fade('#d-k', 0.05, x=-16, y=0) + fade('#d-c', 0.15, x=-40, y=0)
    + "    tl.to('#d-r1',{scaleX:1,duration:0.5,ease:'power2.inOut'},0.4);\n    tl.to('#d-r2',{scaleX:1,duration:0.5,ease:'power2.inOut'},0.5);\n"
    + pop('#d-n', t_29 - 0.25, 0.4) + count('#d-nn', 0, 29, t_29 - 0.2, 0.9, 'int')
    + f"    tl.to('.cl',{{opacity:1,duration:0.12,ease:'none',stagger:0.032}},{t_29 - 0.1:.2f});\n" + fade('#d-l', find(4, 'sở') - 0.1)
    + slide('#d-lag', t_nhung - 0.1, y=50) + f"    tl.to('#d-ar',{{scaleX:1,duration:0.45,ease:'power2.inOut'}},{t_lui:.2f});\n"
    + pop('#d-b', t_lui + 0.35, 0.4) + fade('#d-ds', t_nha - 0.1))
sfx += [('whoosh-short.mp3', FS[3] - 0.1, 0.5, 0.25), ('impact-bass-1.mp3', FS[3] + t_29 + 0.45, 0.6, 0.32), ('pop.mp3', FS[3] + t_lui + 0.35, 0.4, 0.28)]

# ---------------- 05 CONTEXT: photo + 2 opposing lines over sparklines + pinned statement ----------------
t_cho = find(5, 'chờ'); t_on = find(5, 'ôn'); t_tang = find(5, 'tăng'); t_ng = find(5, 'ngược'); t_ta = find(5, 'tiếng'); t_kd = find(5, 'khẳng')
frames['05-context'] = frame('05-context', TICK + """
.c-img { left:64px; right:64px; top:356px; height:350px; } .c-img img { object-position:50% 42%; }
.cx { position:absolute; left:64px; right:64px; height:240px; border-top:3px solid rgba(255,255,255,0.18); overflow:hidden; opacity:0; }
.cx svg { position:absolute; left:0; bottom:0; width:100%; height:100%; } .cx path { fill:none; stroke-width:4; stroke-dasharray:100; stroke-dashoffset:100; opacity:0; }
.cx .lab { position:absolute; left:0; top:22px; }
.cx .h { position:absolute; left:0; top:62px; font-weight:900; font-size:54px; line-height:1.25; white-space:nowrap; }
.cx .s { position:absolute; left:0; top:148px; display:flex; align-items:center; gap:18px; font-weight:700; font-size:36px; opacity:0; }
.pin { left:64px; right:64px; top:1248px; height:200px; border:2px solid #FF5A1F; padding:32px 36px; } .pin .t { margin-top:12px; font-weight:900; font-size:54px; line-height:1.25; white-space:nowrap; }
""", """
<div class="kick" id="c-k"><span class="bar"></span>Hai luồng lo ngại</div>
<div class="imgcard c-img" id="c-img"><img src="assets/img/exam-girl.jpg" alt=""><div class="credit">Ảnh: Dân Trí</div></div>
<div class="cx" id="c1" style="top:740px"><svg viewBox="0 0 952 240" preserveAspectRatio="none"><path id="p1" pathLength="100" stroke="rgba(255,90,31,0.30)" d="M0 226 L110 206 L210 218 L330 180 L430 196 L560 140 L660 158 L790 84 L870 98 L952 34"/></svg><div class="lab">Lý do của Bộ</div><div class="h">Chờ môn thứ ba, <span class="o">ôn dự phòng</span></div><div class="s" id="s1"><span class="up"></span>Tăng áp lực, chi phí học tập</div></div>
<div class="cx" id="c2" style="top:992px"><svg viewBox="0 0 952 240" preserveAspectRatio="none"><path id="p2" pathLength="100" stroke="rgba(255,68,56,0.30)" d="M0 40 L120 62 L220 46 L340 96 L450 80 L570 138 L680 122 L790 186 L870 174 L952 222"/></svg><div class="lab">Phụ huynh lo ngại</div><div class="h">Chỉ còn toán, ngữ văn</div><div class="s" id="s2"><span class="dn r"></span><span class="r">Tiếng Anh bị xem nhẹ</span></div></div>
<div class="card pin" id="c-pin"><div class="lab">Bộ GD&amp;ĐT khẳng định</div><div class="t">Tiếng Anh vẫn <span class="o">bắt buộc học</span></div></div>
""", fade('#c-k', 0.05, x=-16, y=0) + slide('#c-img', 0.1, y=40) + f"    tl.to('#c-img img',{{scale:1.08,duration:{FD[4] - 0.2:.2f},ease:'none'}},0.1);\n"
    + fade('#c1', t_cho - 0.1, x=-30, y=0) + draw('#p1', t_cho, 2.2) + fade('#s1', t_tang - 0.1, x=-20, y=0)
    + fade('#c2', t_ng - 0.05, x=-30, y=0) + draw('#p2', t_ng + 0.1, 1.6) + fade('#s2', t_ta - 0.1, x=-20, y=0) + slide('#c-pin', t_kd - 0.2, y=50))
sfx += [('whoosh-short.mp3', FS[4] - 0.1, 0.5, 0.25), ('click-soft.mp3', FS[4] + t_ng, 0.3, 0.25), ('pop.mp3', FS[4] + t_kd, 0.4, 0.28)]

# ---------------- 06 IMPACT: stacked feed rows ----------------
t_giam = find(6, 'giảm'); t_tu6 = find(6, 'từ'); t_r = find(6, 'riêng'); t_ta6 = find(6, 'tiếng'); t_186 = find(6, '186.000')
frames['06-impact'] = frame('06-impact', TICK + """
.i-band { top:372px; height:92px; } .i-band .live { width:270px; font-size:27px; } .i-band .track { left:296px; font-size:31px; }
.fr { position:absolute; left:64px; right:64px; height:300px; border-bottom:2px solid rgba(255,255,255,0.18); opacity:0; }
.fr .lab { position:absolute; left:0; top:34px; color:rgba(255,255,255,0.75); }
.fr .ds { position:absolute; left:0; top:84px; width:400px; font-weight:800; font-size:44px; line-height:1.25; }
.fr .vl { position:absolute; right:0; top:74px; display:flex; align-items:center; gap:22px; font-weight:900; font-size:116px; line-height:1.15; color:#FF5A1F; white-space:nowrap; }
.fr .vl .old { font-size:80px; color:rgba(255,255,255,0.55); } .fr .vl small { font-size:40px; font-weight:800; color:#fff; } .fr .vl.t { font-size:80px; top:98px; }
.fr .nt { position:absolute; left:0; top:222px; font-weight:500; font-size:29px; color:rgba(255,255,255,0.75); }
""", f"""
<div class="kick" id="i-k"><span class="bar"></span>Điểm cần biết</div>
<div class="band i-band" id="i-band" data-layout-allow-overflow><div class="live" data-layout-allow-overlap>LỚP 10</div><div class="track" id="i-track" data-layout-allow-overflow data-layout-allow-overlap>{'Điểm ưu tiên: tối đa 1<b>/</b>Trường chuyên 2027: giữ ba môn<b>/</b>TP.HCM: dự kiến tiếng Anh<b>/</b>' * 3}</div></div>
<div class="fr" id="i1" style="top:480px"><div class="lab">Quy chế mới</div><div class="ds">Điểm ưu tiên cao nhất</div><div class="vl"><span class="old">2</span><span class="dn"></span><span id="i-1v">1</span><small>điểm</small></div><div class="nt">Giảm một nửa so với quy định trước</div></div>
<div class="fr" id="i2" style="top:800px"><div class="lab">TP.HCM · dự kiến</div><div class="ds">Môn thứ ba<br>năm 2027</div><div class="vl t" id="i-2v">Tiếng Anh</div><div class="nt">Một lãnh đạo Sở GD&amp;ĐT TP.HCM nói với Dân Trí</div></div>
<div class="fr" id="i3" style="top:1120px"><div class="lab">TP.HCM · dự kiến</div><div class="ds">Thí sinh dự thi<br>lớp 10, 2027</div><div class="vl" style="font-size:106px"><span id="i-3v">0</span></div><div class="nt"><span class="up" style="transform:scale(.6);margin-right:4px"></span>Ước tính, tăng khoảng 35.000 em so với năm trước</div></div>
""", fade('#i-k', 0.05, x=-16, y=0) + "    tl.fromTo('#i-band',{autoAlpha:0,scaleY:0.2},{autoAlpha:1,scaleY:1,duration:0.4,ease:'power3.out'},0.15);\n"
    + f"    tl.fromTo('#i-track',{{x:0}},{{x:-1100,duration:{FD[5]:.2f},ease:'none'}},0);\n"
    + fade('#i1', t_giam - 0.15, x=-40, y=0) + pop('#i-1v', find(6, 'xuống') + 0.2, 0.4)
    + fade('#i2', t_r - 0.05, x=-40, y=0) + pop('#i-2v', t_ta6 - 0.1, 0.4)
    + fade('#i3', find(6, 'với') - 0.05, x=-40, y=0) + count('#i-3v', 0, 186000, t_186 - 0.3, 1.0))
sfx += [('whoosh-short.mp3', FS[5] - 0.1, 0.5, 0.25), ('pop.mp3', FS[5] + find(6, 'xuống') + 0.2, 0.4, 0.25), ('pop.mp3', FS[5] + t_ta6, 0.4, 0.22), ('click-soft.mp3', FS[5] + t_186, 0.3, 0.22)]

# ---------------- 07 CTA (fixed brand layout, orange) ----------------
t_bao = find(7, 'giảm'); t_hay = find(7, 'hay'); t_khep = find(7, 'khiến'); t_hay2 = find(7, 'hãy')
CTA_CSS = """
#root::before { content:""; position:absolute; inset:0; background:radial-gradient(80% 50% at 50% 38%, rgba(255,90,31,0.16), transparent 60%); }
.t-wrap { position:absolute; left:64px; right:64px; top:330px; text-align:center; }
.t-kicker { font-weight:700; font-size:28px; letter-spacing:0.26em; text-transform:uppercase; color:#FF5A1F; opacity:0; }
.t-head { margin-top:34px; font-weight:900; font-size:68px; line-height:1.16; color:#fff; }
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
.t-vs { display:flex; align-items:center; font-weight:900; font-size:36px; color:rgb(150,140,138); opacity:0; }
.t-cta { display:inline-flex; align-items:center; gap:18px; margin-top:70px; padding:24px 42px; border-radius:100px; background:#FF5A1F; opacity:0; }
.t-cta .ico { width:42px; height:42px; flex:none; border-radius:12px 12px 12px 4px; background:#fff; position:relative; }
.t-cta .ico::before { content:""; position:absolute; left:9px; top:13px; right:9px; height:4px; border-radius:2px; background:#FF5A1F; box-shadow:0 9px 0 #FF5A1F; }
.t-cta span { font-weight:800; font-size:36px; letter-spacing:0.01em; color:#1a0800; }
.t-sign { position:absolute; left:0; right:0; top:1440px; display:flex; align-items:center; justify-content:center; gap:12px; opacity:0; }
.t-sign .m { width:44px; height:44px; } .t-sign .b { width:41px; height:44px; }
.t-sign .w { font-weight:800; font-size:30px; color:rgba(255,255,255,0.85); }
.t-sign .sp { width:1.5px; height:30px; background:rgba(255,255,255,0.35); margin:0 4px; }
"""
frames['07-cta'] = frame('07-cta', CTA_CSS, """
<div class="t-wrap">
  <div class="t-kicker" id="t-kicker">Góc nhìn của bạn</div>
  <div class="t-head"><div class="ln"><span id="t-h1">Lớp 10 chỉ thi 2 môn:</span></div><div class="ln"><span id="t-h2"><span class="o">giảm áp lực</span></span></div><div class="ln"><span id="t-h3">hay <span class="r">xem nhẹ tiếng Anh</span>?</span></div></div>
  <div class="t-sub" id="t-sub">Toán và ngữ văn, áp dụng từ năm 2028</div>
  <div class="t-opts">
    <div class="t-opt up" id="t-o1"><div class="emo"></div><div class="olab">Giảm áp lực<br>cho học sinh</div></div>
    <div class="t-vs" id="t-vs">VS</div>
    <div class="t-opt down" id="t-o2"><div class="emo"></div><div class="olab">Tiếng Anh<br>bị xem nhẹ</div></div>
  </div>
  <div class="t-cta" id="t-cta"><span class="ico"></span><span>Bình luận quan điểm của bạn</span></div>
</div>
<div class="t-sign" id="t-sign"><img class="m" src="public/logo.png" alt=""><span class="w">Tin Tức Số</span><span class="sp"></span><img class="b" src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></div>
""", f"""    tl.fromTo('#t-kicker',{{autoAlpha:0,y:-12}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0.05);
    tl.fromTo('#t-h1',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},0.2);
    tl.fromTo('#t-h2',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},0.4);
    tl.fromTo('#t-h3',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},0.6);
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


for li in range(1, 8):
    for w in STT[li - 1]:
        w['text'] = {'Toán': 'toán', 'Ngữ': 'ngữ'}.get(w['text'], w['text'])
STT[6][0]['text'] = 'Thi'
fix(1, 'môn', 'môn,'); fix(4, 'môn', 'môn.'); fix(4, 'nhưng', 'Nhưng')
fix(6, 'hai', '2'); fix(6, 'một', '1'); fix(6, 'thành', 'Thành')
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
        if len(cur) >= 6 or len(txt) > 26 or (end_punct and len(cur) >= 3) or (w['text'][-1] == '.' and len(cur) >= 2):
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


rnd = mulberry32(20261223)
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
<div id="brand-anchor"><div id="ba-source"><span class="dot"></span><span>Nguồn: Tuổi Trẻ, VnExpress, Dân Trí</span></div><div id="ba-brand"><span class="mark"><img src="public/logo.png" alt=""></span><span class="word">Tin Tức Số</span><span class="sep"></span><span class="bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></span></div></div>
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
