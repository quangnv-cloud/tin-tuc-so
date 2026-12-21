#!/usr/bin/env python3
"""Build index.html + 7 frames for hon-5-5-trieu-nguoi-tang-luong-huu-luong-co-so (style 1-card-and-bar).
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
.hk-photo img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:40% 45%; }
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
.hk-name { font-weight:900; font-size:150px; line-height:1.1; letter-spacing:-0.02em; color:#FF5A1F; white-space:nowrap; }
.hk-name.w { color:#fff; font-size:86px; line-height:1.18; }
.hk-tags { display:flex; flex-direction:column; gap:24px; margin-top:44px; }
.hk-tag { display:flex; align-items:center; font-weight:800; font-size:42px; line-height:1.2; color:#fff; opacity:0; }
.hk-tag.hot { color:#FF5A1F; }
.hk-tag .dot { display:inline-block; width:16px; height:16px; border-radius:50%; background:currentColor; margin-right:18px; flex:none; }
""", """
<div class="hk-photo"><img src="assets/img/article-hero.jpg" alt=""><div class="hk-scrim"></div></div>
<div class="hk-credit">Ảnh: Dân Trí</div>
<div class="hk-panel">
  <div class="hk-masthead"><div class="hk-logo"><img src="public/logo.png" alt=""></div><div class="hk-mw">Tin Tức Số</div><div class="hk-sep"></div><div class="hk-bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></div><div class="hk-bbw">Bot Bán Hàng</div></div>
  <div class="hk-badge"><span class="rg"><span class="dot"></span></span><span class="lbl">Nguồn: Dân Trí · Lao Động · 20/12/2026</span></div>
  <div class="hk-name-wrap"><div class="hk-name" id="hk-name1">5,5 triệu</div></div>
  <div class="hk-name-wrap"><div class="hk-name w" id="hk-name2">người tăng lương</div></div>
  <div class="hk-tags">
    <div class="hk-tag" id="hk-t1"><span class="dot"></span>Lương hưu, trợ cấp +8%</div>
    <div class="hk-tag hot" id="hk-t2"><span class="dot"></span>Lương tối thiểu +7,8% từ 2027</div>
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


# ================= style 1-card-and-bar (index 0) — 5 middle acts, built fresh for this story =================
CB = """
.cb-card { position:absolute; background:#121724; border-radius:24px; border:1.5px solid rgba(255,255,255,0.09); box-shadow:0 0 40px rgba(255,90,31,0.14); opacity:0; }
.cb-kick { position:absolute; left:64px; display:flex; align-items:center; gap:14px; font-weight:700; font-size:26px; letter-spacing:0.22em; text-transform:uppercase; color:#FF5A1F; opacity:0; }
.cb-kick .bar { width:36px; height:4px; border-radius:2px; background:#FF5A1F; }
.num { position:absolute; left:30px; top:26px; width:54px; height:54px; border-radius:14px; background:rgba(255,90,31,0.14); border:1.5px solid rgba(255,90,31,0.6); display:flex; align-items:center; justify-content:center; font-weight:800; font-size:24px; color:#FF5A1F; }
.dim { color:rgba(255,255,255,0.45); }
"""

# ---------------- 02 WHAT HAPPENED: image card + panel card with stacked "5,5 triệu" bar ----------------
t_khoang = find(2, 'khoảng'); t_353 = find(2, '3,53'); t_cung = find(2, 'cùng'); t_can = find(2, 'cán')
frames['02-what'] = frame('02-what', CB + """
.imgcard { left:44px; right:44px; top:300px; height:520px; }
#w-panel { left:44px; right:44px; top:850px; height:620px; }
#w-panel .k { position:absolute; left:40px; top:40px; display:flex; align-items:center; gap:14px; font-weight:700; font-size:25px; letter-spacing:0.2em; text-transform:uppercase; color:#FF5A1F; }
#w-panel .k .bar { width:36px; height:4px; border-radius:2px; background:#FF5A1F; }
.w-head { position:absolute; left:40px; right:40px; top:96px; font-weight:800; font-size:54px; line-height:1.2; color:#fff; }
.stack { position:absolute; left:40px; right:40px; top:350px; height:74px; border-radius:16px; overflow:hidden; background:rgba(255,255,255,0.05); display:flex; }
.seg { height:100%; display:flex; align-items:center; padding-left:22px; font-weight:900; font-size:34px; color:#1a0800; transform-origin:0% 50%; opacity:0; }
.seg.a { width:63.8%; background:linear-gradient(90deg,#FF5A1F,#ff7a3f); }
.seg.b { width:36.2%; background:rgba(255,255,255,0.82); color:#0B0E14; }
.slabs { position:absolute; left:40px; right:40px; top:446px; display:flex; }
.slab { opacity:0; font-weight:600; font-size:27px; line-height:1.3; color:rgba(255,255,255,0.8); }
.slab b { display:block; font-weight:800; font-size:30px; color:#fff; }
.slab.a { width:63.8%; } .slab.b { width:36.2%; padding-left:18px; }
.slab .sq { display:inline-block; width:14px; height:14px; border-radius:3px; margin-right:10px; vertical-align:middle; }
""", """
<div class="imgcard" id="w-img"><img src="assets/img/article-hero.jpg" alt="" style="object-position:40% 45%"><div class="credit">Ảnh: Dân Trí</div></div>
<div class="cb-card" id="w-panel">
  <div class="k" id="w-k"><span class="bar"></span>Bộ Nội vụ · tổng kết 2026</div>
  <div class="w-head"><div class="ln"><span id="w-h1">Hơn <span class="o">5,5 triệu người</span></span></div><div class="ln"><span id="w-h2">được tăng lương hưu, trợ cấp</span></div><div class="ln"><span id="w-h3">và lương cơ sở</span></div></div>
  <div class="stack"><div class="seg a" id="w-sa">3,53 triệu</div><div class="seg b" id="w-sb">2 triệu+</div></div>
  <div class="slabs"><div class="slab a" id="w-la"><b><span class="sq" style="background:#FF5A1F"></span>Lương hưu, trợ cấp</b>người hưởng BHXH hằng tháng</div><div class="slab b" id="w-lb"><b><span class="sq" style="background:#fff"></span>Lương cơ sở</b>CB-CC-VC, lực lượng vũ trang</div></div>
</div>
""", f"""    tl.fromTo('#w-img',{{autoAlpha:0,y:40,scale:0.97}},{{autoAlpha:1,y:0,scale:1,duration:0.6,ease:'power3.out'}},0.05);
    tl.fromTo('#w-img img',{{scale:1.08}},{{scale:1,duration:7.5,ease:'none'}},0.05);
    tl.fromTo('#w-panel',{{autoAlpha:0,y:50}},{{autoAlpha:1,y:0,duration:0.55,ease:'power3.out'}},0.25);
{wipe('#w-h1', 0.45)}{wipe('#w-h2', 0.62)}{wipe('#w-h3', 0.79)}    tl.fromTo('#w-sa',{{autoAlpha:0,scaleX:0}},{{autoAlpha:1,scaleX:1,duration:0.7,ease:'power3.out'}},{t_353 - 0.1:.2f});
{fade('#w-la', t_353 + 0.3)}    tl.fromTo('#w-sb',{{autoAlpha:0,scaleX:0}},{{autoAlpha:1,scaleX:1,duration:0.6,ease:'power3.out'}},{t_cung + 0.1:.2f});
{fade('#w-lb', t_can)}""")
sfx += [('whoosh-short.mp3', FS[1] - 0.1, 0.5, 0.3), ('pop.mp3', FS[1] + t_353, 0.4, 0.25)]


# ---------------- 03 KEY FACTS: 3 numbered rounded cards ----------------
t_l1 = find(3, 'lương'); t_l2 = find(3, 'lương', 1); t_ng = find(3, 'người')


def fcard(i, top, lab, val, sub):
    return f"""<div class="cb-card fc" id="fc{i}" style="top:{top}px"><div class="num">0{i}</div>
  <div class="flab">{lab}</div><div class="fval" id="fv{i}">{val}</div><div class="fsub">{sub}</div></div>"""


frames['03-facts'] = frame('03-facts', CB + """
.fc { left:44px; right:44px; height:340px; }
.flab { position:absolute; left:110px; top:36px; right:30px; font-weight:700; font-size:30px; line-height:1.25; color:rgba(255,255,255,0.72); }
.fval { position:absolute; left:40px; top:118px; font-weight:900; font-size:96px; line-height:1.05; letter-spacing:-0.02em; color:#FF5A1F; white-space:nowrap; opacity:0; }
.fsub { position:absolute; left:40px; right:36px; top:240px; font-weight:500; font-size:27px; line-height:1.35; color:rgba(255,255,255,0.78); }
.arrow { display:inline-block; color:#fff; font-weight:700; margin:0 14px; }
""", "\n".join([
    fcard(1, 300, 'Lương hưu, trợ cấp BHXH, trợ cấp hằng tháng', '+8%', 'Từ 1/7/2026 · khoảng 3,53 triệu người · NĐ 162/2026'),
    fcard(2, 668, 'Lương cơ sở · CB-CC-VC, lực lượng vũ trang', '<span class="dim">2,34</span><span class="arrow">→</span>2,53 triệu', 'đồng/tháng · từ 1/7/2026 · NĐ 161/2026'),
    fcard(3, 1036, 'Hưởng từ trước 1/1/1995, vẫn dưới 3,8 triệu', '+300.000đ', '≤3,5 triệu: +300.000đ/tháng · 3,5–3,8 triệu: lên 3,8 triệu'),
]), f"""{slide('#fc1', t_l1 - 0.35)}{pop('#fv1', t_l1 + 1.5)}{slide('#fc2', t_l2 - 0.3)}{fade('#fv2', t_l2 + 0.5, 0.45, -20, 0)}{slide('#fc3', t_ng - 0.3)}{pop('#fv3', t_ng + 2.4)}""")
sfx += [('click-soft.mp3', FS[2] + t_l1 - 0.3, 0.3, 0.3), ('click-soft.mp3', FS[2] + t_l2 - 0.3, 0.3, 0.3), ('click-soft.mp3', FS[2] + t_ng - 0.3, 0.3, 0.3)]


# ---------------- 04 DATA MOMENT: +7,8% focal number + 2 columns (min/max minimum wage) ----------------
t_78 = find(4, '7,8%'); t_cao = find(4, 'cao'); t_thap = find(4, 'thấp')
PX = 480 / 6.0  # 0..6 triệu over 480px
h_hi, h_lo = round(5.7 * PX), round(4.04 * PX)
frames['04-data'] = frame('04-data', CB + """
.big { position:absolute; left:0; right:0; top:350px; text-align:center; font-weight:900; font-size:230px; line-height:1; letter-spacing:-0.03em; color:#FF5A1F; opacity:0; }
.big .pl { font-size:150px; vertical-align:top; position:relative; top:22px; }
.bsub { position:absolute; left:64px; right:64px; top:610px; text-align:center; font-weight:600; font-size:30px; color:rgba(255,255,255,0.78); opacity:0; }
.chart { position:absolute; left:120px; right:120px; top:700px; height:600px; }
.base { position:absolute; left:0; right:0; bottom:60px; height:2px; background:rgba(255,255,255,0.25); opacity:0; }
.col { position:absolute; bottom:62px; width:270px; border-radius:18px 18px 4px 4px; transform-origin:50% 100%; opacity:0; }
.col.lo { left:40px; background:rgba(255,255,255,0.22); border:1.5px solid rgba(255,255,255,0.35); }
.col.hi { right:40px; background:linear-gradient(180deg,#FF5A1F,rgba(255,90,31,0.55)); box-shadow:0 0 40px rgba(255,90,31,0.25); }
.cval { position:absolute; width:270px; text-align:center; font-weight:900; font-size:56px; color:#fff; opacity:0; }
.cval small { font-size:30px; font-weight:700; color:rgba(255,255,255,0.7); }
.clab { position:absolute; bottom:0; width:270px; text-align:center; font-weight:700; font-size:28px; letter-spacing:0.12em; text-transform:uppercase; color:rgba(255,255,255,0.65); opacity:0; }
.chip { position:absolute; left:0; right:0; top:1360px; display:flex; justify-content:center; opacity:0; }
.chip div { display:flex; align-items:center; gap:14px; padding:18px 30px; border-radius:16px; border:2px solid rgba(255,90,31,0.75); background:rgba(255,90,31,0.1); font-weight:700; font-size:32px; color:#fff; }
.chip .sq { width:14px; height:14px; border-radius:3px; background:#FF5A1F; }
""", f"""
<div class="cb-kick" id="d-k" style="top:290px"><span class="bar"></span>Lương tối thiểu · từ 1/1/2027</div>
<div class="big" id="d-big"><span class="pl">+</span><span id="d-n">0</span><span class="pl" style="font-size:130px">%</span></div>
<div class="bsub" id="d-sub">Người lao động theo hợp đồng · Nghị định 399/2026/NĐ-CP</div>
<div class="chart">
  <div class="base" id="d-base"></div>
  <div class="col lo" id="d-clo" style="height:{h_lo}px"></div>
  <div class="col hi" id="d-chi" style="height:{h_hi}px"></div>
  <div class="cval" id="d-vlo" style="left:40px; bottom:{h_lo + 80}px">4,04 <small>triệu</small></div>
  <div class="cval o" id="d-vhi" style="right:40px; bottom:{h_hi + 80}px">5,7 <small>triệu</small></div>
  <div class="clab" id="d-llo" style="left:40px">Thấp nhất</div>
  <div class="clab" id="d-lhi" style="right:40px; color:#FF5A1F">Cao nhất</div>
</div>
<div class="chip" id="d-chip"><div><span class="sq"></span>Tăng cao nhất 390.000đ/tháng</div></div>
""", f"""{fade('#d-k', 0.1)}    tl.fromTo('#d-big',{{autoAlpha:0,scale:0.85}},{{autoAlpha:1,scale:1,duration:0.5,ease:'back.out(1.6)'}},{t_78 - 0.5:.2f});
{countdec('#d-n', 0, 7.8, t_78 - 0.4, 1.0)}{fade('#d-sub', t_78 + 0.8)}{fade('#d-base', t_78 + 1.4, 0.4, 0, 0)}{fade('#d-llo', t_78 + 1.5)}{fade('#d-lhi', t_78 + 1.6)}{grow('#d-chi', t_cao - 0.1, 0.8)}{fade('#d-vhi', t_cao + 0.5)}{grow('#d-clo', t_thap - 0.1, 0.8)}{fade('#d-vlo', t_thap + 0.5)}{pop('#d-chip', t_thap + 1.3)}""")
sfx += [('impact-bass-1.mp3', FS[3] + t_78 - 0.4, 0.6, 0.3), ('pop.mp3', FS[3] + t_cao, 0.4, 0.22), ('pop.mp3', FS[3] + t_thap, 0.4, 0.22)]


# ---------------- 05 CONTEXT: spec table (income) + smash-cut + "all around 8%" comparison bars ----------------
t_thu = find(5, 'thu'); t_101 = find(5, '10,1'); t_tang = find(5, 'tăng'); t_nhu = find(5, 'như')
t_huu = find(5, 'hưu'); t_thu2 = find(5, 'thu', 1); t_toi = find(5, 'tối')
BW = 600 / 10.0  # 0..10% over 600px


def trow(i, lab, val, cls=''):
    return f'<div class="tr" id="tr{i}"><span class="tl">{lab}</span><span class="tv {cls}">{val}</span></div>'


def brow(i, lab, pct, txt, hot):
    return f"""<div class="br" id="br{i}"><div class="bl">{lab}</div><div class="bt"><div class="bf{' hot' if hot else ''}" id="bf{i}" style="width:{pct * BW:.0f}px"></div><span class="bv" id="bv{i}">{txt}</span></div></div>"""


frames['05-context'] = frame('05-context', CB + """
#c-t { left:44px; right:44px; top:300px; height:560px; }
.th { position:absolute; left:40px; top:34px; font-weight:700; font-size:25px; letter-spacing:0.2em; text-transform:uppercase; color:#FF5A1F; }
.rows { position:absolute; left:40px; right:40px; top:96px; }
.tr { display:flex; align-items:baseline; justify-content:space-between; padding:26px 0; border-bottom:1.5px solid rgba(255,255,255,0.08); opacity:0; }
.tr:last-child { border-bottom:none; }
.tl { font-weight:600; font-size:31px; color:rgba(255,255,255,0.78); }
.tv { font-weight:900; font-size:46px; color:#fff; }
#c-b { left:44px; right:44px; top:890px; height:570px; }
.bh { position:absolute; left:40px; right:40px; top:34px; font-weight:800; font-size:40px; color:#fff; }
.brs { position:absolute; left:40px; right:40px; top:120px; }
.br { margin-bottom:34px; opacity:0; }
.bl { font-weight:600; font-size:28px; color:rgba(255,255,255,0.75); margin-bottom:12px; }
.bt { position:relative; height:56px; display:flex; align-items:center; }
.bf { height:56px; border-radius:10px; background:rgba(255,255,255,0.3); transform-origin:0% 50%; }
.bf.hot { background:linear-gradient(90deg,#FF5A1F,#ff7a3f); }
.bv { margin-left:18px; font-weight:900; font-size:44px; color:#fff; opacity:0; }
.ref { position:absolute; top:150px; bottom:30px; width:0; border-left:3px dashed rgba(255,90,31,0.8); opacity:0; }
.ref span { position:absolute; top:-40px; left:-40px; width:80px; text-align:center; font-weight:800; font-size:24px; color:#FF5A1F; }
""", f"""
<div class="cb-card" id="c-t"><div class="th">Thu nhập bình quân 2026</div><div class="rows">
{trow(1, 'Lao động làm công hưởng lương', '10,1 tr/tháng', 'o')}
{trow(2, 'So với năm 2025', '+7,9%', 'o')}
{trow(3, 'Khu vực thành thị', '11,2 tr')}
{trow(4, 'Khu vực nông thôn', '9,2 tr')}
</div></div>
<div class="cb-card" id="c-b"><div class="bh">Ba mức tăng cùng <span class="o">quanh 8%</span></div>
<div class="ref" id="c-ref" style="left:{40 + 8 * BW:.0f}px"></div>
<div class="brs">
{brow(1, 'Lương hưu, trợ cấp (từ 1/7/2026)', 8.0, '8%', True)}
{brow(2, 'Thu nhập bình quân 2026', 7.9, '7,9%', False)}
{brow(3, 'Lương tối thiểu (từ 1/1/2027)', 7.8, '7,8%', False)}
</div></div>
""", f"""    tl.fromTo('#c-t',{{autoAlpha:0,y:40}},{{autoAlpha:1,y:0,duration:0.5,ease:'power3.out'}},{max(0.05, t_thu - 0.5):.2f});
{fade('#tr1', t_thu)}{fade('#tr2', t_tang - 0.1)}{fade('#tr3', t_tang + 0.5)}{fade('#tr4', t_tang + 0.8)}{smash(t_nhu - 0.1)}    tl.fromTo('#c-b',{{autoAlpha:0,y:40}},{{autoAlpha:1,y:0,duration:0.5,ease:'power3.out'}},{t_nhu - 0.05:.2f});
{fade('#br1', t_huu - 0.3)}{growx('#bf1', t_huu - 0.2, 0.7)}{fade('#bv1', t_huu + 0.4)}{fade('#br2', t_thu2 - 0.3)}{growx('#bf2', t_thu2 - 0.2, 0.7)}{fade('#bv2', t_thu2 + 0.4)}{fade('#br3', t_toi - 0.3)}{growx('#bf3', t_toi - 0.2, 0.7)}{fade('#bv3', t_toi + 0.4)}    tl.fromTo('#c-ref',{{autoAlpha:0}},{{autoAlpha:1,duration:0.4}},{t_toi + 0.8:.2f});
""")
sfx += [('click-soft.mp3', FS[4] + t_nhu - 0.1, 0.3, 0.35), ('chime.mp3', FS[4] + t_toi + 0.8, 0.8, 0.2)]


# ---------------- 06 IMPACT: 2 large cards side by side + note strip ----------------
t_48 = find(6, '48,1%'); t_so = find(6, 'số'); t_29 = find(6, '29,48%')
frames['06-impact'] = frame('06-impact', CB + """
.ic { top:370px; width:484px; height:800px; }
#ic1 { left:44px; } #ic2 { right:44px; }
.ico { position:absolute; left:40px; top:44px; width:70px; height:70px; }
.ico.sh { border-radius:18px; border:5px solid #FF5A1F; }
.ico.sh::after { content:""; position:absolute; left:20px; top:12px; width:16px; height:28px; border-right:6px solid #FF5A1F; border-bottom:6px solid #FF5A1F; transform:rotate(45deg); }
.ico.dn::before { content:""; position:absolute; left:6px; top:12px; width:0; height:0; border-left:29px solid transparent; border-right:29px solid transparent; border-top:50px solid #FF4438; }
.ict { position:absolute; left:40px; right:30px; top:150px; font-weight:800; font-size:36px; line-height:1.2; color:#fff; }
.icv { position:absolute; left:36px; top:270px; font-weight:900; font-size:104px; letter-spacing:-0.03em; line-height:1; opacity:0; white-space:nowrap; }
#ic2 .icv { font-size:86px; top:282px; }
.ics { position:absolute; left:40px; right:30px; top:410px; font-weight:500; font-size:28px; line-height:1.35; color:rgba(255,255,255,0.75); }
.gl { position:absolute; left:40px; right:40px; font-weight:700; font-size:22px; letter-spacing:0.14em; text-transform:uppercase; color:rgba(255,255,255,0.55); }
.gt { position:absolute; left:40px; right:40px; height:40px; border-radius:10px; background:rgba(255,255,255,0.07); overflow:hidden; }
.gf { position:absolute; left:0; top:0; bottom:0; border-radius:10px; transform-origin:0% 50%; opacity:0; }
#note { left:44px; right:44px; top:1210px; height:240px; }
#note .nk { position:absolute; left:40px; top:36px; font-weight:700; font-size:24px; letter-spacing:0.2em; text-transform:uppercase; color:#FF5A1F; }
#note .nt { position:absolute; left:40px; right:40px; top:84px; font-weight:700; font-size:38px; line-height:1.3; color:#fff; }
""", """
<div class="cb-kick" id="i-k" style="top:300px"><span class="bar"></span>Bảo hiểm xã hội · ước tính 2026</div>
<div class="cb-card ic" id="ic1"><div class="ico sh"></div><div class="ict">Tham gia bảo hiểm xã hội</div>
  <div class="icv o" id="iv1">48,1%</div><div class="ics">lực lượng lao động trong độ tuổi</div>
  <div class="gl" style="top:600px">Tỉ lệ tham gia</div><div class="gt" style="top:650px"><div class="gf" id="g1" style="width:48.1%; background:linear-gradient(90deg,#FF5A1F,#ff7a3f)"></div></div></div>
<div class="cb-card ic" id="ic2"><div class="ico dn"></div><div class="ict">Người hưởng BHXH một lần</div>
  <div class="icv r" id="iv2">−29,48%</div><div class="ics">so với năm 2025</div>
  <div class="gl" style="top:540px">2025</div><div class="gt" style="top:580px"><div class="gf" id="g2a" style="width:100%; background:rgba(255,255,255,0.35)"></div></div>
  <div class="gl" style="top:650px">2026</div><div class="gt" style="top:690px"><div class="gf" id="g2b" style="width:70.52%; background:#FF4438"></div></div></div>
<div class="cb-card" id="note"><div class="nk">Bộ Nội vụ đánh giá</div><div class="nt">Tỉ lệ 48,1% tham gia BHXH <span class="o">đạt chỉ tiêu được giao</span>; diện bao phủ tiếp tục mở rộng</div></div>
""", f"""{fade('#i-k', 0.1)}{slide('#ic1', 0.25, 0.55, 50)}{pop('#iv1', t_48 - 0.1)}{growx('#g1', t_48 + 0.3, 0.9)}{slide('#ic2', t_so - 0.4, 0.55, 50)}{fade('#g2a', t_so + 0.4, 0.4, 0, 0)}{pop('#iv2', t_29 - 0.1)}{growx('#g2b', t_29 + 0.2, 0.8)}{slide('#note', t_29 + 1.0, 0.5, 40)}""")
sfx += [('whoosh-short.mp3', FS[5] - 0.1, 0.5, 0.25), ('pop.mp3', FS[5] + t_48, 0.4, 0.22), ('pop.mp3', FS[5] + t_29, 0.4, 0.22)]

# ---------------- 07 CTA (fixed brand layout, orange) ----------------
t_bao = find(7, 'đủ'); t_hay = find(7, 'hay'); t_khep = find(7, 'chưa'); t_hay2 = find(7, 'hãy')
CTA_CSS = """
#root::before { content:""; position:absolute; inset:0; background:radial-gradient(80% 50% at 50% 38%, rgba(255,90,31,0.16), transparent 60%); }
.t-wrap { position:absolute; left:64px; right:64px; top:330px; text-align:center; }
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
  <div class="t-head"><div class="ln"><span id="t-h1">Tăng quanh 8%:</span></div><div class="ln"><span id="t-h2"><span class="o">đủ cải thiện đời sống</span></span></div><div class="ln"><span id="t-h3">hay <span class="r">chưa theo kịp giá cả</span>?</span></div></div>
  <div class="t-sub" id="t-sub">Lương hưu +8% · thu nhập +7,9% · tối thiểu +7,8%</div>
  <div class="t-opts">
    <div class="t-opt up" id="t-o1"><div class="emo"></div><div class="olab">Đủ cải thiện<br>đời sống</div></div>
    <div class="t-vs" id="t-vs">VS</div>
    <div class="t-opt down" id="t-o2"><div class="emo"></div><div class="olab">Chưa theo kịp<br>giá cả</div></div>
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


fix(3, 'Bảy,', '7,')
fix(3, 'tám', '8%'); fix(3, 'phần', ''); fix(3, 'trăm.', '')
fix(3, 'hai', '2,34'); fix(3, 'phẩy', ''); fix(3, 'ba', ''); fix(3, 'mươi', ''); fix(3, 'tư', '')
fix(3, 'hai', '2,53', 1); fix(3, 'phẩy', '', 1); fix(3, 'năm', ''); fix(3, 'mươi', '', 1); fix(3, 'ba', '', 1)
fix(3, 'ba', '3,8', 2); fix(3, 'phẩy', '', 2); fix(3, 'tám', '', 1)
fix(4, 'mùng', '')
fix(7, '8%', '8%:')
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


rnd = mulberry32(20261221)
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
<div id="brand-anchor"><div id="ba-source"><span class="dot"></span><span>Nguồn: Dân Trí, Lao Động</span></div><div id="ba-brand"><span class="mark"><img src="public/logo.png" alt=""></span><span class="word">Tin Tức Số</span><span class="sep"></span><span class="bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></span></div></div>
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
