#!/usr/bin/env python3
"""Build index.html + 7 frames for ha-noi-hoc-sinh-nghi-hoc-duoi-10-do-c (style 10-stock-terminal).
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
.hk-photo img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:58% 40%; }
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
.hk-name-wrap { overflow:hidden; }
.hk-name { font-weight:900; font-size:132px; line-height:1.1; letter-spacing:-0.02em; color:#FF5A1F; white-space:nowrap; }
.hk-name.w { color:#fff; font-size:96px; line-height:1.18; }
.hk-tags { display:flex; flex-direction:column; gap:24px; margin-top:44px; }
.hk-tag { display:flex; align-items:center; font-weight:800; font-size:42px; line-height:1.2; color:#fff; opacity:0; }
.hk-tag.hot { color:#FF5A1F; }
.hk-tag .dot { display:inline-block; width:16px; height:16px; border-radius:50%; background:currentColor; margin-right:18px; flex:none; }
""", """
<div class="hk-photo"><img src="assets/img/article-hero.jpg" alt=""><div class="hk-scrim"></div></div>
<div class="hk-credit">Ảnh: Dân Trí</div>
<div class="hk-panel">
  <div class="hk-masthead"><div class="hk-logo"><img src="public/logo.png" alt=""></div><div class="hk-mw">Tin Tức Số</div><div class="hk-sep"></div><div class="hk-bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></div><div class="hk-bbw">Bot Bán Hàng</div></div>
  <div class="hk-badge"><span class="rg"><span class="dot"></span></span><span class="lbl">Nguồn: Dân Trí · Tuổi Trẻ · 20/12/2026</span></div>
  <div class="hk-name-wrap"><div class="hk-name" id="hk-name1">Dưới 10°C</div></div>
  <div class="hk-name-wrap"><div class="hk-name w" id="hk-name2">được nghỉ học</div></div>
  <div class="hk-tags">
    <div class="hk-tag" id="hk-t1"><span class="dot"></span>Mầm non, tiểu học Hà Nội</div>
    <div class="hk-tag hot" id="hk-t2"><span class="dot"></span>Trường tự quyết theo nhiệt độ</div>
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


# ---------------- style 10-stock-terminal shared ----------------
TERM = """
.term { position:absolute; background:#121724; border-radius:18px; border:1.5px solid rgba(255,255,255,0.09); box-shadow:0 0 40px rgba(255,90,31,0.14); opacity:0; }
.thead { display:flex; align-items:center; gap:12px; padding:18px 26px; border-bottom:1.5px solid rgba(255,255,255,0.08); font-weight:700; font-size:22px; letter-spacing:0.18em; text-transform:uppercase; color:rgba(255,255,255,0.55); }
.thead .led { width:10px; height:10px; border-radius:50%; background:#FF5A1F; box-shadow:0 0 10px rgba(255,90,31,0.8); }
.thead .rt { margin-left:auto; color:#FF5A1F; letter-spacing:0.12em; }
.tick { position:absolute; left:0; right:0; height:52px; overflow:hidden; border-top:1.5px solid rgba(255,90,31,0.5); border-bottom:1.5px solid rgba(255,90,31,0.5); background:rgba(255,90,31,0.06); opacity:0; }
.tick .row { position:absolute; top:0; left:0; height:52px; display:flex; align-items:center; gap:46px; white-space:nowrap; font-weight:700; font-size:22px; letter-spacing:0.14em; text-transform:uppercase; color:rgba(255,255,255,0.55); }
.tick .row b { color:#FF5A1F; font-weight:800; }
.mono { font-variant-numeric:tabular-nums; }
.dash { stroke-dasharray:10 10; }
"""

# ---------------- 02 WHAT HAPPENED (image + panel + decorative code strip) ----------------
t_so = find(2, 'sở'); t_thu = find(2, 'thủ'); t_chu = find(2, 'chủ'); t_chuyen = find(2, 'chuyển')
TICK_ITEMS = "".join(f'<span>{s}</span>' for s in [
    'SỞ GD&amp;ĐT HÀ NỘI', '<b>20/12</b>', 'VĂN BẢN', 'RÉT ĐẬM · RÉT HẠI', 'MẦM NON <b>&lt;10°C</b>', 'THCS <b>&lt;7°C</b>', 'HỌC TRỰC TUYẾN'] * 2)
frames['02-what'] = frame('02-what', TERM + """
.imgcard { left:44px; right:44px; top:300px; height:560px; }
.what-tick { top:890px; }
.w-kick { position:absolute; left:64px; top:990px; display:flex; align-items:center; gap:14px; font-weight:700; font-size:26px; letter-spacing:0.22em; text-transform:uppercase; color:#FF5A1F; opacity:0; }
.w-kick .bar { width:36px; height:4px; border-radius:2px; background:#FF5A1F; }
.w-head { position:absolute; left:64px; right:64px; top:1050px; font-weight:800; font-size:60px; line-height:1.18; color:#fff; }
.w-chips { position:absolute; left:64px; right:64px; top:1330px; display:flex; gap:18px; }
.w-chip { display:flex; align-items:center; gap:12px; padding:16px 24px; border-radius:14px; border:2px solid rgba(255,90,31,0.75); background:rgba(255,90,31,0.08); font-weight:700; font-size:30px; color:#fff; opacity:0; }
.w-chip .sq { width:14px; height:14px; background:#FF5A1F; border-radius:3px; flex:none; }
""", f"""
<div class="imgcard" id="w-img"><img src="assets/img/article-hero.jpg" alt="" style="object-position:58% 40%"><div class="credit">Ảnh: Dân Trí</div></div>
<div class="tick what-tick" id="w-tick"><div class="row" id="w-row">{TICK_ITEMS}</div></div>
<div class="w-kick" id="w-kick"><span class="bar"></span>Văn bản trưa 20/12</div>
<div class="w-head"><div class="ln"><span id="w-h1">Sở GD&amp;ĐT Hà Nội:</span></div><div class="ln"><span id="w-h2">từng trường <span class="o">chủ động quyết</span></span></div><div class="ln"><span id="w-h3">cho học sinh nghỉ tại trường</span></div></div>
<div class="w-chips"><div class="w-chip" id="w-c1"><span class="sq"></span>Thủ trưởng cơ sở quyết định</div><div class="w-chip" id="w-c2"><span class="sq"></span>Học trực tuyến</div></div>
""", f"""    tl.fromTo('#w-img',{{autoAlpha:0,y:40,scale:0.97}},{{autoAlpha:1,y:0,scale:1,duration:0.6,ease:'power3.out'}},0.05);
    tl.fromTo('#w-img img',{{scale:1.08}},{{scale:1,duration:7,ease:'none'}},0.05);
    tl.fromTo('#w-tick',{{autoAlpha:0}},{{autoAlpha:1,duration:0.3}},0.4);
    tl.fromTo('#w-row',{{x:0}},{{x:-1400,duration:7.4,ease:'none'}},0.4);
    tl.fromTo('#w-kick',{{autoAlpha:0,x:-16}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},{t_so - 0.3:.2f});
{wipe('#w-h1', t_so)}{wipe('#w-h2', t_thu)}{wipe('#w-h3', t_thu + 0.25)}{pop('#w-c1', t_chu)}{pop('#w-c2', t_chuyen)}""")
sfx += [('whoosh-short.mp3', FS[1] - 0.1, 0.5, 0.3)]


# ---------------- 03 KEY FACTS (3 rows with mini candle/bar icon + threshold values) ----------------
t_mam = find(3, 'mầm'); t_trung = find(3, 'trung'); t_cac = find(3, 'các')


def frow(i, top, num, lab, val, cls, h, sub):
    return f"""<div class="term fr" id="fr{i}" style="top:{top}px">
  <div class="fn">{num}</div>
  <div class="fico"><div class="axis"></div><div class="cbar {cls}" id="fb{i}" style="height:{h}px"></div></div>
  <div class="ftx"><div class="flab">{lab}</div><div class="fsub">{sub}</div></div>
  <div class="fval {cls}" id="fv{i}">{val}</div>
</div>"""


frames['03-facts'] = frame('03-facts', TERM + """
.f-kick { position:absolute; left:64px; top:310px; display:flex; align-items:center; gap:14px; font-weight:700; font-size:26px; letter-spacing:0.22em; text-transform:uppercase; color:#FF5A1F; opacity:0; }
.f-kick .bar { width:36px; height:4px; border-radius:2px; background:#FF5A1F; }
.f-title { position:absolute; left:64px; right:64px; top:362px; font-weight:800; font-size:54px; line-height:1.15; color:#fff; }
.fr { left:44px; right:44px; height:270px; display:flex; align-items:center; padding:0 40px 0 30px; gap:28px; }
.fn { font-weight:800; font-size:30px; color:rgba(255,255,255,0.35); width:44px; }
.fico { position:relative; width:64px; height:170px; flex:none; }
.fico .axis { position:absolute; left:31px; top:0; bottom:0; width:2px; background:rgba(255,255,255,0.12); }
.cbar { position:absolute; left:16px; bottom:0; width:32px; border-radius:6px 6px 2px 2px; background:#FF5A1F; opacity:0; }
.cbar.r { background:#FF4438; }
.cbar.g { background:transparent; border:3px dashed rgba(255,255,255,0.45); }
.ftx { flex:1; min-width:0; }
.flab { font-weight:800; font-size:42px; line-height:1.15; color:#fff; }
.fsub { margin-top:10px; font-weight:500; font-size:26px; color:rgba(255,255,255,0.6); }
.fval { font-weight:900; font-size:76px; letter-spacing:-0.02em; color:#FF5A1F; white-space:nowrap; opacity:0; }
.fval.r { color:#FF4438; }
.fval.g { font-size:36px; font-weight:800; color:#fff; text-align:right; line-height:1.15; }
.f-note { position:absolute; left:64px; right:64px; top:1420px; font-weight:600; font-size:26px; color:rgba(255,255,255,0.55); opacity:0; }
""", f"""
<div class="f-kick" id="f-kick"><span class="bar"></span>Ngưỡng nghỉ học tại trường</div>
<div class="f-title"><div class="ln"><span id="f-t">Nhiệt độ ngoài trời quyết định</span></div></div>
{frow(1, 500, '01', 'Mầm non · Tiểu học', '&lt;10°C', '', 150, 'Nghỉ tại trường, học trực tuyến')}
{frow(2, 800, '02', 'Trung học cơ sở', '&lt;7°C', 'r', 105, 'Ngưỡng thấp hơn 3°C')}
{frow(3, 1100, '03', 'Các cấp còn lại', 'Trường tự<br>điều chỉnh', 'g', 130, 'Theo thời tiết, điều kiện thực tế')}
<div class="f-note" id="f-note">Áp dụng tại Hà Nội · theo văn bản Sở GD&amp;ĐT ngày 20/12</div>
""", f"""    tl.fromTo('#f-kick',{{autoAlpha:0,x:-16}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},0.05);
{wipe('#f-t', 0.12)}{slide('#fr1', t_mam - 0.05)}{grow('#fb1', t_mam + 0.2)}{pop('#fv1', find(3, '10') - 0.1)}{slide('#fr2', t_trung - 0.05)}{grow('#fb2', t_trung + 0.2)}{pop('#fv2', find(3, '7') - 0.1)}{slide('#fr3', t_cac - 0.05)}{grow('#fb3', t_cac + 0.2)}{fade('#fv3', t_cac + 0.8)}{fade('#f-note', t_cac + 1.2)}""")
sfx += [('click-soft.mp3', FS[2] + t_mam, 0.35, 0.28), ('click-soft.mp3', FS[2] + t_trung, 0.35, 0.28), ('click-soft.mp3', FS[2] + t_cac, 0.35, 0.28)]


# ---------------- 04 DATA MOMENT (Mẫu Sơn 14,1 -> 0 line chart + Hà Nội range vs 10°C threshold) ----------------
t_mau = find(4, 'mẫu'); t_0 = find(4, '0'); t_giam = find(4, 'giảm'); t_tai = find(4, 'tại'); t_128 = find(4, '12,8'); t_136 = find(4, '13,6')
# Hà Nội scale: 0..16 °C over 880px
SC = 880 / 16
frames['04-data'] = frame('04-data', TERM + """
.d-code { position:absolute; left:64px; top:305px; display:flex; align-items:center; gap:16px; font-weight:800; font-size:28px; letter-spacing:0.2em; color:#FF5A1F; opacity:0; }
.d-code .pill { padding:6px 14px; border:2px solid #FF5A1F; border-radius:8px; }
.d-code .dt { color:rgba(255,255,255,0.6); font-weight:600; letter-spacing:0.12em; }
.d-num { position:absolute; left:40px; right:40px; top:395px; text-align:center; font-weight:900; font-size:250px; line-height:1; letter-spacing:-0.04em; color:#FF5A1F; opacity:0; }
.d-num .u { display:inline-block; font-size:120px; vertical-align:top; line-height:1; margin-top:22px; letter-spacing:0; }
.d-sub { position:absolute; left:0; right:0; top:680px; text-align:center; font-weight:700; font-size:34px; color:#fff; opacity:0; }
.d-sub .r { color:#FF4438; }
.d-chart { position:absolute; left:64px; top:750px; width:952px; height:330px; overflow:visible; }
.d-chart .gl { stroke:rgba(255,255,255,0.08); stroke-width:2; }
.d-chart .ln { fill:none; stroke:#FF5A1F; stroke-width:7; stroke-linecap:round; stroke-dasharray:100 100; stroke-dashoffset:100; opacity:0; }
.d-chart .ar { fill:url(#dgrad); opacity:0; }
.d-chart .pt { opacity:0; }
.d-lab { position:absolute; font-weight:800; font-size:30px; color:#fff; opacity:0; white-space:nowrap; }
.d-lab span { display:block; font-weight:600; font-size:22px; letter-spacing:0.1em; color:rgba(255,255,255,0.55); text-transform:uppercase; }
.hn { left:44px; right:44px; top:1130px; height:350px; }
.hn .bd { position:relative; padding:26px 36px; }
.hn .tt { display:flex; align-items:baseline; justify-content:space-between; }
.hn .tt .a { font-weight:800; font-size:38px; color:#fff; }
.hn .tt .b { font-weight:900; font-size:52px; color:#FF5A1F; white-space:nowrap; }
.hn .scale { position:absolute; left:64px; top:205px; width:880px; height:34px; border-radius:17px; background:rgba(255,255,255,0.07); }
.hn .rng { position:absolute; top:0; height:34px; border-radius:17px; background:#FF5A1F; opacity:0; }
.hn .thr { position:absolute; top:-22px; width:4px; height:78px; background:#FF4438; opacity:0; }
.hn .thl { position:absolute; top:-62px; font-weight:800; font-size:22px; color:#FF4438; white-space:nowrap; transform:translateX(-50%); opacity:0; }
.hn .tk { position:absolute; top:52px; font-weight:600; font-size:22px; color:rgba(255,255,255,0.5); transform:translateX(-50%); }
""", f"""
<div class="d-code" id="d-code"><span class="pill">MẪU SƠN</span><span class="dt">LẠNG SƠN · SÁNG 20/12</span></div>
<div class="d-num" id="d-num"><span id="d-val">14,1</span><span class="u">°C</span></div>
<div class="d-sub" id="d-sub">Giảm <span class="r">14,1 độ</span> chỉ sau hai ngày</div>
<svg class="d-chart" viewBox="0 0 952 330">
  <defs><linearGradient id="dgrad" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FF5A1F" stop-opacity="0.35"/><stop offset="1" stop-color="#FF5A1F" stop-opacity="0"/></linearGradient></defs>
  <line class="gl" x1="0" y1="40" x2="952" y2="40"/><line class="gl" x1="0" y1="165" x2="952" y2="165"/><line class="gl" x1="0" y1="290" x2="952" y2="290"/>
  <path class="ar" id="d-area" d="M60 40 L892 290 L892 330 L60 330 Z"/>
  <path class="ln" id="d-line" pathLength="100" d="M60 40 L892 290"/>
  <circle class="pt" id="d-p1" cx="60" cy="40" r="14" fill="#fff"/>
  <circle class="pt" id="d-p2" cx="892" cy="290" r="18" fill="#FF5A1F" stroke="#fff" stroke-width="5"/>
</svg>
<div class="d-lab" id="d-l1" style="left:150px;top:735px"><span>2 ngày trước</span>14,1°C</div>
<div class="d-lab" id="d-l2" style="right:150px;top:963px;text-align:right"><span>Sáng 20/12</span>0°C</div>
<div class="term hn" id="d-hn"><div class="bd">
  <div class="thead" style="padding:0 0 16px;border:none"><span class="led"></span>Hà Nội · thấp nhất sáng 20/12</div>
  <div class="tt"><span class="a">Ba Vì – Láng</span><span class="b" id="d-hnv">12,8–13,6°C</span></div>
</div>
  <div class="scale">
    <div class="rng" id="d-rng" style="left:{12.8 * SC:.0f}px;width:{0.8 * SC:.0f}px"></div>
    <div class="thr" id="d-thr" style="left:{10 * SC - 2:.0f}px"></div>
    <div class="thl" id="d-thl" style="left:{10 * SC:.0f}px">Ngưỡng 10°C</div>
    <div class="tk" style="left:0px">0°</div><div class="tk" style="left:{5 * SC:.0f}px">5°</div><div class="tk" style="left:{15 * SC:.0f}px">15°</div>
  </div>
</div>
""", f"""    tl.fromTo('#d-code',{{autoAlpha:0,y:-10}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0.1);
    tl.fromTo('#d-num',{{autoAlpha:0,scale:0.85}},{{autoAlpha:1,scale:1,duration:0.5,ease:'back.out(1.6)'}},{t_mau - 0.1:.2f});
    tl.fromTo('#d-p1',{{opacity:0,scale:0,transformOrigin:'50% 50%'}},{{opacity:1,scale:1,duration:0.3,ease:'back.out(2)'}},{t_mau:.2f});
    tl.fromTo('#d-l1',{{autoAlpha:0,y:10}},{{autoAlpha:1,y:0,duration:0.35}},{t_mau + 0.1:.2f});
{draw('#d-line', t_0 - 0.3, 1.1)}{countdec('#d-val', 14.1, 0, t_0 - 0.3, 1.1)}    tl.fromTo('#d-area',{{opacity:0}},{{opacity:1,duration:0.6}},{t_0 + 0.4:.2f});
    tl.fromTo('#d-p2',{{opacity:0,scale:0,transformOrigin:'50% 50%'}},{{opacity:1,scale:1,duration:0.35,ease:'back.out(2.2)'}},{t_0 + 0.75:.2f});
    tl.fromTo('#d-l2',{{autoAlpha:0,y:10}},{{autoAlpha:1,y:0,duration:0.35}},{t_0 + 0.85:.2f});
{fade('#d-sub', t_giam)}{slide('#d-hn', t_tai - 0.1)}{growx('#d-rng', t_128)}    tl.fromTo('#d-thr',{{autoAlpha:0,scaleY:0}},{{autoAlpha:1,scaleY:1,duration:0.4,ease:'power2.out'}},{t_136:.2f});
    tl.fromTo('#d-thl',{{autoAlpha:0,y:8}},{{autoAlpha:1,y:0,duration:0.35}},{t_136 + 0.15:.2f});""")
sfx += [('whoosh-short.mp3', FS[3] - 0.1, 0.5, 0.3), ('pop.mp3', FS[3] + t_0 + 0.75, 0.4, 0.3)]


# ---------------- 05 CONTEXT (forecast range columns vs thresholds + evening-forecast terminal; smash-cut at "Vì vậy") ----------------
t_du = find(5, 'dự'); t_bac = find(5, 'bắc'); t_8 = find(5, '8'); t_vi = find(5, 'vì'); t_ph = find(5, 'phụ'); t_ban = find(5, 'bản'); t_tb = find(5, 'thông')
# y scale: 0..14 °C over 520px, baseline at 520 within chart box
CH, CT = 520, 14


def y(v):
    return CH - v / CT * CH


def col(i, x, lo, hi, lab, val, cls, open_lo=False):
    top = y(hi); h = (hi - lo) / CT * CH
    extra = ' style="background:linear-gradient(180deg,#FF4438,rgba(255,68,56,0.05))"' if open_lo else ''
    return (f'<div class="cbx {cls}" id="cb{i}" style="left:{x}px;top:{top:.0f}px;height:{h:.0f}px"{extra}></div>'
            f'<div class="cvl {cls}" id="cv{i}" style="left:{x - 30}px;top:{top - 62:.0f}px">{val}</div>'
            f'<div class="clb" id="cl{i}" style="left:{x - 50}px">{lab}</div>')


frames['05-context'] = frame('05-context', TERM + """
.c-kick { position:absolute; left:64px; top:305px; display:flex; align-items:center; gap:14px; font-weight:700; font-size:26px; letter-spacing:0.22em; text-transform:uppercase; color:#FF5A1F; opacity:0; }
.c-kick .bar { width:36px; height:4px; border-radius:2px; background:#FF5A1F; }
.c-title { position:absolute; left:64px; right:64px; top:355px; font-weight:800; font-size:52px; line-height:1.15; color:#fff; }
.c-chart { position:absolute; left:64px; right:64px; top:560px; height:600px; }
.c-chart .base { position:absolute; left:0; right:0; top:520px; height:2px; background:rgba(255,255,255,0.18); }
.thr { position:absolute; left:0; right:0; height:44px; border-top:3px dashed; opacity:0; z-index:3; }
.thr span { position:absolute; right:0; top:6px; font-weight:800; font-size:24px; white-space:nowrap; }
.thr.o { border-color:rgba(255,255,255,0.9); } .thr.o span { color:#FF5A1F; }
.thr.r { border-color:rgba(255,255,255,0.6); } .thr.r span { color:#FF4438; }
.cbx { position:absolute; width:150px; border-radius:10px; background:#FF5A1F; opacity:0; }
.cbx.r { background:#FF4438; }
.cvl { position:absolute; width:210px; text-align:center; font-weight:900; font-size:40px; color:#FF5A1F; white-space:nowrap; opacity:0; }
.cvl.r { color:#FF4438; }
.clb { position:absolute; top:540px; width:250px; text-align:center; font-weight:700; font-size:28px; line-height:1.2; color:#fff; opacity:0; }
.c-term { left:44px; right:44px; top:1215px; height:250px; }
.c-term .bd { padding:22px 34px; }
.c-term .lnn { display:flex; align-items:center; gap:16px; font-weight:700; font-size:34px; line-height:1.3; color:#fff; opacity:0; margin-bottom:14px; }
.c-term .lnn .pf { color:#FF5A1F; font-weight:900; }
.c-term .lnn .mut { color:rgba(255,255,255,0.55); font-weight:600; font-size:26px; }
.leg { position:absolute; left:0; right:0; top:606px; display:flex; align-items:center; gap:14px; font-weight:700; font-size:25px; color:rgba(255,255,255,0.75); white-space:nowrap; opacity:0; }
.leg .lo, .leg .lr { width:46px; height:0; border-top:3px dashed rgba(255,255,255,0.9); }
.leg .lr { border-color:rgba(255,255,255,0.6); margin-left:26px; }
.cur { display:inline-block; width:16px; height:34px; background:#FF5A1F; vertical-align:middle; opacity:0; }
""", f"""
<div class="c-kick" id="c-kick"><span class="bar"></span>Dự báo 20 – 22/12 · Bắc Bộ</div>
<div class="c-title"><div class="ln"><span id="c-t1">Rét đậm, rét hại:</span></div><div class="ln"><span id="c-t2">nhiệt độ thấp nhất <span class="o">phổ biến</span></span></div></div>
<div class="c-chart" id="c-chart">
  <div class="base"></div>
  <div class="thr o" id="c-th1" style="top:{y(10):.0f}px"><span>10°</span></div>
  <div class="thr r" id="c-th2" style="top:{y(7):.0f}px"><span>7°</span></div>
  {col(1, 60, 8, 11, 'Bắc Bộ', '8–11°C', '')}
  {col(2, 380, 6, 8, 'Vùng núi cao', '6–8°C', 'r')}
  {col(3, 700, 0, 5, 'Có nơi', 'Dưới 5°C', 'r', open_lo=True)}
  <div class="leg" id="c-leg"><span class="lo"></span>Ngưỡng nghỉ MN – TH: 10°C<span class="lr"></span>THCS: 7°C</div>
</div>
<div class="term c-term" id="c-term"><div class="thead"><span class="led"></span>Phụ huynh cần theo dõi<span class="rt">Tối mỗi ngày</span></div><div class="bd">
  <div class="lnn" id="c-l1"><span class="pf">&gt;</span>Bản tin thời tiết buổi tối <span class="mut">sau Thời sự 19h VTV1</span></div>
  <div class="lnn" id="c-l2"><span class="pf">&gt;</span>Thông báo chính thức của nhà trường <span class="cur" id="c-cur"></span></div>
</div></div>
""", f"""    tl.fromTo('#c-kick',{{autoAlpha:0,x:-16}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},{t_du - 0.2:.2f});
{wipe('#c-t1', t_bac - 0.1)}{wipe('#c-t2', t_bac + 0.15)}    tl.fromTo('#c-th1',{{autoAlpha:0,scaleX:0,transformOrigin:'0% 50%'}},{{autoAlpha:1,scaleX:1,duration:0.6,ease:'power2.out'}},{t_bac + 0.4:.2f});
    tl.fromTo('#c-th2',{{autoAlpha:0,scaleX:0,transformOrigin:'0% 50%'}},{{autoAlpha:1,scaleX:1,duration:0.6,ease:'power2.out'}},{t_bac + 0.6:.2f});
{grow('#cb1', t_8 - 0.2)}{fade('#cv1', t_8 + 0.2)}{fade('#cl1', t_8 - 0.1)}{grow('#cb2', t_8 + 0.5)}{fade('#cv2', t_8 + 0.85)}{fade('#cl2', t_8 + 0.6)}{grow('#cb3', t_8 + 1.0, origin='50% 0%')}{fade('#cv3', t_8 + 1.3)}{fade('#cl3', t_8 + 1.1)}{fade('#c-leg', t_8 + 1.5)}{smash(t_vi - 0.05)}{slide('#c-term', t_vi + 0.05)}{fade('#c-l1', t_ban - 0.1, x=-12, y=0)}{fade('#c-l2', t_tb - 0.1, x=-12, y=0)}    tl.to('#c-cur',{{keyframes:[{{opacity:1,duration:0.01}},{{opacity:1,duration:0.4}},{{opacity:0,duration:0.01}},{{opacity:0,duration:0.4}},{{opacity:1,duration:0.01}},{{opacity:1,duration:0.4}},{{opacity:0,duration:0.01}},{{opacity:0,duration:0.3}},{{opacity:1,duration:0.01}}]}},{t_tb + 0.3:.2f});""")
sfx += [('whoosh-short.mp3', FS[4] - 0.1, 0.5, 0.3), ('click-soft.mp3', FS[4] + t_vi - 0.05, 0.35, 0.32)]


# ---------------- 06 IMPACT (status rows: trace line draws, then status value appears) ----------------
t_k1 = find(6, 'không'); t_k2 = find(6, 'không', 1); t_ph6 = find(6, 'phải'); t_tr6 = find(6, 'trong')


def srow(i, top, lab, val, cls):
    return f"""<div class="term sr" id="sr{i}" style="top:{top}px">
  <div class="slab">{lab}</div>
  <svg class="strace" viewBox="0 0 360 40" preserveAspectRatio="none"><path id="sp{i}" pathLength="100" d="M0 20 L330 20" class="{cls}"/></svg>
  <div class="sval {cls}" id="sv{i}">{val}</div>
</div>"""


frames['06-impact'] = frame('06-impact', TERM + """
.i-kick { position:absolute; left:64px; top:305px; display:flex; align-items:center; gap:14px; font-weight:700; font-size:26px; letter-spacing:0.22em; text-transform:uppercase; color:#FF5A1F; opacity:0; }
.i-kick .bar { width:36px; height:4px; border-radius:2px; background:#FF5A1F; }
.i-title { position:absolute; left:64px; right:64px; top:355px; font-weight:800; font-size:54px; line-height:1.15; color:#fff; }
.sr { left:44px; right:44px; height:220px; padding:30px 36px; }
.slab { font-weight:700; font-size:34px; color:rgba(255,255,255,0.85); }
.strace { position:absolute; left:36px; bottom:46px; width:360px; height:40px; overflow:visible; }
.strace path { fill:none; stroke:#FF5A1F; stroke-width:4; stroke-dasharray:100 100; stroke-dashoffset:100; opacity:0; }
.strace path.r { stroke:#FF4438; }
.sval { position:absolute; right:36px; bottom:30px; font-weight:900; font-size:50px; color:#FF5A1F; white-space:nowrap; opacity:0; }
.sval.r { color:#FF4438; }
.i-note { position:absolute; left:64px; right:64px; top:1380px; font-weight:600; font-size:26px; line-height:1.35; color:rgba(255,255,255,0.55); opacity:0; }
""", f"""
<div class="i-kick" id="i-kick"><span class="bar"></span>Trong những ngày rét</div>
<div class="i-title"><div class="ln"><span id="i-t">Yêu cầu với các trường</span></div></div>
{srow(1, 480, 'Đồng phục', 'Không bắt buộc', '')}
{srow(2, 780, 'Hoạt động tập trung ngoài trời', 'Không tổ chức', 'r')}
{srow(3, 1080, 'Cha mẹ không thể trông con', 'Trường trông giữ', '')}
<div class="i-note" id="i-note">Bán trú: cơm, thức ăn, nước uống nóng · Phòng học tránh gió lùa</div>
""", f"""    tl.fromTo('#i-kick',{{autoAlpha:0,x:-16}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},0.05);
{wipe('#i-t', 0.15)}{slide('#sr1', t_k1 - 0.35)}{draw('#sp1', t_k1 - 0.1, 0.6)}{pop('#sv1', t_k1 + 0.5)}{slide('#sr2', t_k2 - 0.35)}{draw('#sp2', t_k2 - 0.1, 0.6)}{pop('#sv2', t_k2 + 0.5)}{slide('#sr3', t_ph6 - 0.35)}{draw('#sp3', t_ph6 - 0.1, 0.6)}{pop('#sv3', t_ph6 + 0.5)}{fade('#i-note', t_ph6 + 1.2)}""")
sfx += [('whoosh-short.mp3', FS[5] - 0.1, 0.5, 0.3), ('pop.mp3', FS[5] + t_k1 + 0.5, 0.35, 0.26), ('pop.mp3', FS[5] + t_k2 + 0.5, 0.35, 0.26), ('pop.mp3', FS[5] + t_ph6 + 0.5, 0.35, 0.26)]


# ---------------- 07 CTA (fixed brand layout, orange) ----------------
t_bao = find(7, 'linh'); t_hay = find(7, 'hay'); t_khep = find(7, 'khó'); t_hay2 = find(7, 'hãy')
CTA_CSS = """
#root::before { content:""; position:absolute; inset:0; background:radial-gradient(80% 50% at 50% 38%, rgba(255,90,31,0.16), transparent 60%); }
.t-wrap { position:absolute; left:64px; right:64px; top:400px; text-align:center; }
.t-kicker { font-weight:700; font-size:28px; letter-spacing:0.26em; text-transform:uppercase; color:#FF5A1F; opacity:0; }
.t-head { margin-top:34px; font-weight:900; font-size:58px; line-height:1.14; color:#fff; }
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
  <div class="t-head"><div class="ln"><span id="t-h1">Nghỉ học theo nhiệt độ:</span></div><div class="ln"><span id="t-h2"><span class="o">linh hoạt</span> hay <span class="r">khó xoay xở</span>?</span></div></div>
  <div class="t-sub" id="t-sub">Từng trường tự quyết theo mức nhiệt dự báo</div>
  <div class="t-opts">
    <div class="t-opt up" id="t-o1"><div class="emo"></div><div class="olab">Linh hoạt,<br>hợp lý</div></div>
    <div class="t-vs" id="t-vs">VS</div>
    <div class="t-opt down" id="t-o2"><div class="emo"></div><div class="olab">Khó cho phụ huynh<br>xoay xở</div></div>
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


fix(2, 'bản,', 'bản:')
fix(6, 'trời', 'trời,')
fix(7, 'độ', 'độ,')
fix(7, 'quyết', 'quyết:')
fix(7, 'hoạt,', 'hoạt,')
fix(7, 'lý', 'lý,')
fix(7, 'sở?', 'xở?')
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


rnd = mulberry32(20261220)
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
<div id="brand-anchor"><div id="ba-source"><span class="dot"></span><span>Nguồn: Dân Trí, Tuổi Trẻ, VnExpress</span></div><div id="ba-brand"><span class="mark"><img src="public/logo.png" alt=""></span><span class="word">Tin Tức Số</span><span class="sep"></span><span class="bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></span></div></div>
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
