#!/usr/bin/env python3
"""Build index.html + 7 frames for thue-vat-tro-lai-10-phan-tram-tu-1-1-2027 (style 5-map-and-geo).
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
            f"    tl.to('#cutflash',{{opacity:0,duration:0.16,ease:'power1.in'}},{T + 0.06:.2f});\n"
            f"    tl.fromTo('#content',{{scale:1}},{{scale:0.986,duration:0.06,ease:'power1.out'}},{T:.2f});\n"
            f"    tl.to('#content',{{scale:1,duration:0.14,ease:'power2.out'}},{T + 0.07:.2f});\n")


# ---------------- 01 HOOK (fixed brand layout + Bot Bán Hàng masthead) ----------------
HOOK_CSS = """
.hk-photo { position:absolute; left:0; right:0; top:0; height:720px; overflow:hidden; background:#000; }
.hk-photo img { position:absolute; inset:0; width:100%; height:100%; object-fit:contain; transform-origin:0 100%; }
.hk-credit { position:absolute; right:24px; top:664px; padding:5px 10px; border-radius:6px; background:rgba(11,14,20,0.78); font-weight:500; font-size:22px; color:rgba(255,255,255,0.9); }
.hk-panel { position:absolute; left:0; right:0; top:720px; bottom:0; background:#0B0E14; padding:62px 60px 80px; display:flex; flex-direction:column; align-items:flex-start; }
.hk-masthead { display:flex; align-items:center; gap:13px; margin-bottom:42px; opacity:0; }
.hk-logo { width:52px; height:52px; flex:none; } .hk-logo img { display:block; width:100%; height:100%; }
.hk-mw { font-weight:800; font-size:30px; letter-spacing:0.01em; color:#fff; }
.hk-sep { width:2px; height:34px; background:rgba(255,255,255,0.35); margin:0 6px; flex:none; }
.hk-bbh { width:48px; height:52px; flex:none; } .hk-bbh img { display:block; width:100%; height:100%; }
.hk-bbw { font-weight:700; font-size:26px; letter-spacing:0.01em; color:rgba(255,255,255,0.92); }
.hk-badge { display:inline-flex; align-items:center; gap:12px; padding:8px 18px 8px 8px; border-radius:100px; border:1.5px solid rgba(255,90,31,0.85); background:rgba(255,90,31,0.1); margin-bottom:46px; opacity:0; }
.hk-badge .rg { width:30px; height:30px; border-radius:50%; border:3px solid #FF5A1F; display:flex; align-items:center; justify-content:center; flex:none; }
.hk-badge .rg .dot { width:7px; height:7px; border-radius:50%; background:#FF5A1F; }
.hk-badge span.lbl { font-weight:500; font-size:22px; letter-spacing:0.03em; color:#fff; white-space:nowrap; }
.hk-name-wrap { overflow:hidden; padding-top:26px; margin-top:-26px; } .hk-name-wrap + .hk-name-wrap { padding-top:64px; margin-top:-56px; }
.hk-name { font-weight:900; font-size:158px; line-height:1.16; letter-spacing:-0.02em; color:#FF5A1F; white-space:nowrap; }
.hk-name.w { color:#fff; font-size:80px; line-height:1.18; }
.hk-tags { display:flex; flex-direction:column; gap:24px; margin-top:40px; }
.hk-tag { display:flex; align-items:center; font-weight:800; font-size:42px; line-height:1.2; color:#FF5A1F; opacity:0; } .hk-tag.warn { color:#FF4438; }
.hk-tag .dot { display:inline-block; width:16px; height:16px; border-radius:50%; background:currentColor; margin-right:18px; flex:none; }
"""
frames['01-hook'] = frame('01-hook', HOOK_CSS, """
<div class="hk-photo"><img src="assets/img/article-hero.jpg" alt=""></div>
<div class="hk-credit">Ảnh: Dân Trí</div>
<div class="hk-panel">
  <div class="hk-masthead"><div class="hk-logo"><img src="public/logo.png" alt=""></div><div class="hk-mw">Tin Tức Số</div><div class="hk-sep"></div><div class="hk-bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></div><div class="hk-bbw">Bot Bán Hàng</div></div>
  <div class="hk-badge"><span class="rg"><span class="dot"></span></span><span class="lbl">Nguồn: Dân Trí · 25/12/2026</span></div>
  <div class="hk-name-wrap"><div class="hk-name w" id="hk-name1">Nhiều mặt hàng từ 1/1</div></div>
  <div class="hk-name-wrap"><div class="hk-name" id="hk-name2">VAT về 10%</div></div>
  <div class="hk-tags">
    <div class="hk-tag" id="hk-t1"><span class="dot"></span>Hết giảm 2% sau 31/12/2026</div>
    <div class="hk-tag warn" id="hk-t2"><span class="dot"></span>1 triệu tiền hàng: thêm 20.000 đồng</div>
  </div>
</div>
""", f"""
    tl.fromTo('.hk-photo img',{{scale:1.10}},{{scale:1.0,duration:1.4,ease:'power2.out'}},0);
    tl.to('.hk-photo img',{{scale:1.05,duration:{FD[0] - 1.5:.2f},ease:'none'}},1.4);
    tl.fromTo('.hk-masthead',{{autoAlpha:0,y:14}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0.3);
    tl.fromTo('.hk-badge',{{autoAlpha:0,scale:0.9}},{{autoAlpha:1,scale:1,duration:0.36,ease:'back.out(1.7)'}},0.52);
    tl.fromTo('#hk-name1',{{yPercent:140}},{{yPercent:0,duration:0.65,ease:'power4.out'}},0.7);
    tl.fromTo('#hk-name2',{{yPercent:100}},{{yPercent:0,duration:0.65,ease:'power4.out'}},0.9);
    tl.fromTo('#hk-name2',{{autoAlpha:0}},{{autoAlpha:1,duration:0.12,ease:'none'}},0.9);
    tl.fromTo('#hk-t1',{{autoAlpha:0,x:-18}},{{autoAlpha:1,x:0,duration:0.36,ease:'power2.out'}},1.9);
    tl.fromTo('#hk-t2',{{autoAlpha:0,x:-18}},{{autoAlpha:1,x:0,duration:0.36,ease:'power2.out'}},2.5);
""")
sfx += [('impact-bass-1.mp3', 0.32, 0.6, 0.35)]


# ================= style 5-map-and-geo (index 4) — "bản đồ gian hàng" =================
MAP = """
.abs { position:absolute; opacity:0; }
.plan { position:absolute; left:0; top:0; opacity:0; }
.plan path, .plan rect { fill:none; stroke:rgba(255,255,255,0.13); stroke-width:3; }
.plan rect.sh { fill:rgba(255,255,255,0.03); }
.route { position:absolute; left:0; top:0; pointer-events:none; }
.route .dash { fill:none; stroke:#FF5A1F; stroke-width:6; stroke-linecap:round; stroke-dasharray:2 18; }
.pin { position:absolute; width:64px; height:82px; margin:-82px 0 0 -32px; transform-origin:50% 100%; opacity:0; }
.pin svg { display:block; width:100%; height:100%; overflow:visible; }
"""


def pinsvg(color='#FF5A1F', txt=''):
    c = f'<text x="32" y="42" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="30" fill="{color}">{txt}</text>' if txt else f'<circle cx="32" cy="32" r="7" fill="{color}"/>'
    return f'<svg viewBox="0 0 64 82"><path d="M32 82C32 82 62 52 62 31A30 30 0 1 0 2 31C2 52 32 82 32 82Z" fill="{color}"/><circle cx="32" cy="31" r="20" fill="#0B0E14"/>{c}</svg>'


def pin(pid, x, y, color='#FF5A1F', txt='', s=1.0):
    return f'<div class="pin" id="{pid}" style="left:{x}px;top:{y}px;width:{64*s:.0f}px;height:{82*s:.0f}px;margin:{-82*s:.0f}px 0 0 {-32*s:.0f}px">{pinsvg(color, txt)}</div>'


def drop(sel, t, d=0.55):
    return f"    tl.fromTo('{sel}',{{autoAlpha:0,y:-90,scale:0.7}},{{autoAlpha:1,y:0,scale:1,duration:{d},ease:'bounce.out'}},{max(0.05, t):.2f});\n"


def route(rid, d, mask_w=60):
    """Dashed walking route revealed by a solid mask stroke (pathLength 100)."""
    return (f'<svg class="route" width="1080" height="1920" viewBox="0 0 1080 1920"><defs><mask id="{rid}m" maskUnits="userSpaceOnUse" x="0" y="0" width="1080" height="1920">'
            f'<path id="{rid}k" d="{d}" pathLength="100" fill="none" stroke="#fff" stroke-width="{mask_w}" stroke-dasharray="100 100" stroke-dashoffset="100"/></mask></defs>'
            f'<path class="dash" d="{d}" mask="url(#{rid}m)"/></svg>')


def walk(rid, a, b, t, d=0.8):
    return f"    tl.fromTo('#{rid}k',{{strokeDashoffset:{100 - a}}},{{strokeDashoffset:{100 - b},duration:{d},ease:'power2.inOut',immediateRender:{'true' if a == 0 else 'false'}}},{max(0.05, t):.2f});\n"


def shelves(top, bottom):
    """Faint store floor plan: outer wall with a doorway + rows of shelves."""
    s = f'<path d="M430 {bottom}H40V{top}H1040V{bottom}H650"/>'
    y = top + 50
    while y + 60 < bottom - 40:
        for x, w in ((90, 250), (415, 250), (740, 250)):
            s += f'<rect class="sh" x="{x}" y="{y}" width="{w}" height="56" rx="8"/>'
        y += 124
    return f'<svg class="plan" id="plan" width="1080" height="1920" viewBox="0 0 1080 1920">{s}</svg>'


# ---------------- 02 WHAT: photo + location tag, then route from request -> answer ----------------
t_tra = find(2, 'trả'); t_noi = find(2, 'nơi'); t_theo = find(2, 'theo'); t_tro = find(2, 'trở')
frames['02-what'] = frame('02-what', MAP + """
#w-img { left:64px; width:952px; top:370px; height:560px; }
#w-img img { object-position:50% 100%; }
#w-tag { left:92px; top:396px; display:flex; align-items:center; gap:14px; padding:12px 24px 12px 16px; border-radius:100px; background:rgba(11,14,20,0.9); border:2px solid #FF5A1F; font-weight:800; font-size:30px; }
#w-tag svg { width:28px; height:36px; }
.w-c { left:176px; width:840px; padding:28px 36px; }
.w-c .t { margin-top:10px; font-weight:800; font-size:42px; line-height:1.2; }
.w-c .t.big { font-weight:900; font-size:62px; line-height:1.14; }
.w-c .s { margin-top:8px; font-weight:500; font-size:28px; color:rgba(255,255,255,0.78); }
""", f"""
<div class="kick" id="w-k"><span class="bar"></span>Chuyện gì xảy ra</div>
<div class="imgcard" id="w-img"><img id="w-i" src="assets/img/article-hero.jpg" alt=""><div class="credit">Ảnh: Dân Trí</div></div>
<div class="abs" id="w-tag">{pinsvg()}Hàng đang được giảm 2%</div>
{route('wr', 'M106 1090V1400')}
{pin('w-p1', 106, 1090, '#FFFFFF')}{pin('w-p2', 106, 1400)}
<div class="card w-c" id="w-c1" style="top:970px;height:200px"><div class="lab">EuroCham kiến nghị</div><div class="t">Kéo dài chính sách giảm thuế</div><div class="s">Hiệp hội Doanh nghiệp châu Âu tại Việt Nam</div></div>
<div class="card w-c" id="w-c2" style="top:1200px;height:270px;border-color:rgba(255,90,31,0.75)"><div class="lab">Bộ Tài chính trả lời</div><div class="t big">Trở về <span class="o">mức 10%</span></div><div class="s" style="line-height:1.35">Theo Luật Thuế giá trị gia tăng, từ 1/1/2027. Mức đang áp dụng: 8%</div></div>
""", fade('#w-k', 0.05, x=-16, y=0) + slide('#w-img', 0.1, y=50) + f"    tl.fromTo('#w-i',{{scale:1}},{{scale:1.06,duration:{FD[1] - 0.4:.2f},ease:'none',transformOrigin:'0% 100%'}},0.2);\n"
    + pop('#w-tag', 0.6) + drop('#w-p1', t_tra + 0.1) + slide('#w-c1', t_tra + 0.2, y=0, x=60)
    + walk('wr', 0, 100, t_theo - 0.45, 0.7) + drop('#w-p2', t_theo) + slide('#w-c2', t_theo + 0.1, y=0, x=60))
sfx += [('whoosh-short.mp3', FS[1] - 0.1, 0.5, 0.28), ('pop.mp3', FS[1] + t_tra + 0.2, 0.4, 0.24), ('pop.mp3', FS[1] + t_theo + 0.1, 0.4, 0.28)]

# ---------------- 03 FACTS: floor plan behind, route through 3 pinned facts ----------------
t_f1 = find(3, 'áp'); t_f2 = find(3, 'nghị'); t_f3 = find(3, 'bộ'); t_31 = find(3, '31')
R3 = 'M150 520V700C150 760 930 720 930 800V880C930 960 150 920 150 1010V1260'
frames['03-facts'] = frame('03-facts', MAP + """
.f { height:300px; padding:0 40px; display:flex; flex-direction:column; justify-content:center; }
.f .v { margin-top:10px; font-weight:900; font-size:78px; line-height:1.12; letter-spacing:-0.02em; color:#FF5A1F; white-space:nowrap; }
.f .s { margin-top:12px; font-weight:600; font-size:32px; line-height:1.32; color:rgba(255,255,255,0.9); }
""", f"""
{shelves(370, 1490)}
<div class="kick" id="f-k"><span class="bar"></span>Chính sách giảm thuế</div>
{route('fr', R3)}
{pin('f-p1', 150, 520, txt='1', s=1.35)}{pin('f-p2', 930, 890, '#FF4438', '2', 1.35)}{pin('f-p3', 150, 1270, txt='3', s=1.35)}
<div class="card f" id="f1" style="left:240px;top:400px;width:776px"><div class="lab">Bắt đầu áp dụng</div><div class="v">1/7/2025</div><div class="s">Giảm 2%: thuế suất từ 10% xuống 8%</div></div>
<div class="card f" id="f2" style="left:64px;top:770px;width:776px;border-color:rgba(255,68,56,0.6)"><div class="lab">Hiệu lực đến hết</div><div class="v r">31/12/2026</div><div class="s">Theo Nghị quyết 204/2025 của Quốc hội</div></div>
<div class="card f" id="f3" style="left:240px;top:1140px;width:776px"><div class="lab">Bộ Tài chính đánh giá</div><div class="s" style="font-weight:800;font-size:46px;line-height:1.24;color:#fff">Góp phần <span class="o">giảm giá hàng</span>, <span class="o">kích cầu</span> tiêu dùng</div></div>
""", "    tl.fromTo('#plan',{autoAlpha:0},{autoAlpha:1,duration:0.6,ease:'power1.out'},0.05);\n" + fade('#f-k', 0.05, x=-16, y=0)
    + drop('#f-p1', t_f1 - 0.5) + slide('#f1', t_f1 - 0.35, y=0, x=70)
    + walk('fr', 0, 48, t_f2 - 0.8, 0.8) + drop('#f-p2', t_f2) + slide('#f2', t_f2 + 0.1, y=0, x=-70)
    + smash(t_f3 - 0.06) + walk('fr', 48, 100, t_f3 - 0.05, 0.7) + drop('#f-p3', t_f3 + 0.4) + slide('#f3', t_f3 + 0.5, y=0, x=70))
sfx += [('whoosh-short.mp3', FS[2] - 0.1, 0.5, 0.25), ('pop.mp3', FS[2] + t_f1 - 0.3, 0.4, 0.24), ('pop.mp3', FS[2] + t_f2 + 0.1, 0.4, 0.26), ('click-soft.mp3', FS[2] + t_f3 - 0.06, 0.3, 0.3)]

# ---------------- 04 DATA: basket -> tax columns (true 80:100 ratio) -> giant pin +20.000 ----------------
t_gio = find(4, 'giỏ'); t_8 = find(4, '8%'); t_10 = find(4, '10%'); t_tuc = find(4, 'tức')
BH = 230
frames['04-data'] = frame('04-data', MAP + """
#d-b { left:64px; width:952px; top:366px; height:140px; padding:0 40px; display:flex; align-items:center; justify-content:space-between; }
#d-b .t { font-weight:700; font-size:34px; line-height:1.25; } #d-b .n { font-weight:900; font-size:62px; white-space:nowrap; } #d-b .n small { font-size:32px; }
.d-c { top:536px; width:466px; height:560px; text-align:center; }
.d-c .rt { position:absolute; left:0; right:0; top:26px; font-weight:900; font-size:46px; }
.d-c .bx { position:absolute; left:133px; width:200px; bottom:166px; border-radius:16px 16px 0 0; }
.d-c .tx { position:absolute; left:0; right:0; font-weight:900; font-size:40px; white-space:nowrap; }
.d-c .tx small { font-weight:600; font-size:26px; color:rgba(255,255,255,0.8); }
.d-c .to { position:absolute; left:0; right:0; bottom:26px; padding-top:18px; margin:0 40px; border-top:2px solid rgba(255,255,255,0.2); font-weight:900; font-size:54px; white-space:nowrap; } .d-c .to small { display:block; font-weight:600; font-size:26px; color:rgba(255,255,255,0.8); }
#d-pin { position:absolute; left:64px; top:1122px; width:290px; height:356px; transform-origin:50% 100%; opacity:0; }
#d-ring { position:absolute; left:119px; top:1456px; width:180px; height:40px; border-radius:50%; border:4px solid #FF5A1F; opacity:0; }
#d-l { left:400px; top:1150px; width:616px; }
#d-l .g { font-weight:900; font-size:122px; line-height:1.1; letter-spacing:-0.03em; color:#FF5A1F; white-space:nowrap; }
#d-l .h { font-weight:800; font-size:38px; line-height:1.28; } #d-l .s { margin-top:14px; font-weight:500; font-size:28px; line-height:1.35; color:rgba(255,255,255,0.8); }
""", f"""
<div class="kick" id="d-k"><span class="bar"></span>Ví dụ một giỏ hàng</div>
<div class="card" id="d-b"><div class="t">Giá chưa thuế</div><div class="n">1.000.000 <small>đồng</small></div></div>
<div class="card d-c" id="d-c1" style="left:64px"><div class="rt" style="color:rgba(255,255,255,0.75)">VAT 8%</div><div class="tx" id="d-x1" style="bottom:{166 + BH * 0.8 + 14:.0f}px">80.000 <small>tiền thuế</small></div><div class="bx" id="d-b1" style="height:{BH * 0.8:.0f}px;background:rgba(255,255,255,0.45)"></div><div class="to"><small>Phải trả (đồng)</small>1.080.000</div></div>
<div class="card d-c" id="d-c2" style="left:550px;border-color:rgba(255,90,31,0.75)"><div class="rt o">VAT 10%</div><div class="tx" id="d-x2" style="bottom:{166 + BH + 14}px">100.000 <small>tiền thuế</small></div><div class="bx" id="d-b2" style="height:{BH}px;background:linear-gradient(180deg,#FF5A1F,#FF4438)"></div><div class="to o"><small>Phải trả (đồng)</small>1.100.000</div></div>
<div id="d-ring"></div>
<div id="d-pin"><svg viewBox="0 0 64 82" width="290" height="356" preserveAspectRatio="none"><path d="M32 82C32 82 62 52 62 31A30 30 0 1 0 2 31C2 52 32 82 32 82Z" fill="#FF5A1F"/><circle cx="32" cy="31" r="22" fill="#0B0E14"/><path d="M20 23H24L28 38H42L45 27H25.5" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/><circle cx="30" cy="43" r="2.2" fill="#fff"/><circle cx="40" cy="43" r="2.2" fill="#fff"/></svg></div>
<div class="abs" id="d-l"><div class="h">Thêm</div><div class="g"><span id="d-g">20.000</span></div><div class="h">đồng mỗi 1 triệu tiền hàng</div><div class="s">Phép tính minh hoạ cho hàng đang được giảm thuế, nếu giá chưa thuế giữ nguyên</div></div>
""", fade('#d-k', 0.05, x=-16, y=0) + slide('#d-b', t_gio - 0.2, y=40)
    + slide('#d-c1', t_8 - 0.45, y=50) + grow('#d-b1', t_8 - 0.05, 0.6) + fade('#d-x1', t_8 + 0.4)
    + slide('#d-c2', t_10 - 0.45, y=50) + grow('#d-b2', t_10 - 0.05, 0.6) + fade('#d-x2', t_10 + 0.4)
    + f"    tl.fromTo('#d-pin',{{autoAlpha:0,y:-200,scale:0.6}},{{autoAlpha:1,y:0,scale:1,duration:0.65,ease:'bounce.out'}},{t_tuc - 0.35:.2f});\n"
    + f"    tl.fromTo('#d-ring',{{autoAlpha:0,scale:0.3}},{{autoAlpha:1,scale:1,duration:0.45,ease:'power2.out'}},{t_tuc + 0.05:.2f});\n"
    + fade('#d-l', t_tuc - 0.05, x=40, y=0) + count('#d-g', 0, 20000, t_tuc, 0.7))
sfx += [('whoosh-short.mp3', FS[3] - 0.1, 0.5, 0.25), ('click-soft.mp3', FS[3] + t_8, 0.3, 0.24), ('click-soft.mp3', FS[3] + t_10, 0.3, 0.26), ('impact-bass-1.mp3', FS[3] + t_tuc - 0.1, 0.6, 0.32)]

# ---------------- 05 CONTEXT: floor-plan rooms light up one by one ----------------
IC = {
    'tel': '<path d="M32 58V30M20 58H44M22 20a14 14 0 0 1 20 0M14 12a26 26 0 0 1 36 0"/><circle cx="32" cy="27" r="3"/>',
    'bank': '<path d="M8 26L32 10L56 26ZM14 26V48M26 26V48M38 26V48M50 26V48M8 54H56"/>',
    'chart': '<path d="M10 10V54H56M18 42L29 30L38 37L54 18M44 18H54V28"/>',
    'shield': '<path d="M32 8L54 16V32C54 46 44 54 32 58C20 54 10 46 10 32V16ZM22 33L30 41L43 25"/>',
    'house': '<path d="M8 32L32 12L56 32M15 28V54H49V28M27 54V40H37V54"/>',
    'metal': '<path d="M20 14H40L46 30H14ZM10 36H28L33 52H5ZM38 36H56L61 52H33Z"/>',
}
rooms = [
    ('a', 64, 380, 560, 262, 'tel', 'Viễn thông', find(5, 'viễn')),
    ('b', 644, 380, 372, 262, 'bank', 'Tài chính, ngân hàng', find(5, 'tài')),
    ('c', 64, 662, 372, 262, 'chart', 'Chứng khoán', find(5, 'chứng')),
    ('d', 456, 662, 560, 262, 'shield', 'Bảo hiểm', find(5, 'bảo')),
    ('e', 64, 944, 560, 262, 'house', 'Bất động sản', find(5, 'bất')),
    ('f', 644, 944, 372, 262, 'metal', 'Kim loại', find(5, 'kim')),
]
cb, cj = '', ''
for r, x, y, w, h, ic, nm, t in rooms:
    cb += (f'<div class="rm" id="r{r}0" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"></div>'
           f'<div class="rm on" id="r{r}1" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><svg class="ic" viewBox="0 0 64 64">{IC[ic]}</svg><div class="nm">{nm}</div></div>'
           + pin(f'r{r}p', x + w - 54, y + 104, s=0.9))
    cj += f"    tl.fromTo('#r{r}1',{{autoAlpha:0,scale:0.94}},{{autoAlpha:1,scale:1,duration:0.32,ease:'back.out(1.6)'}},{t - 0.12:.2f});\n" + drop(f'#r{r}p', t, 0.4)
t_voi = find(5, 'với'); t_von = find(5, 'vốn')
frames['05-context'] = frame('05-context', MAP + """
.rm { position:absolute; border-radius:18px; border:3px dashed rgba(255,255,255,0.16); }
.rm.on { border:3px solid rgba(255,90,31,0.8); background:#1a1a22; box-shadow:0 0 40px rgba(255,90,31,0.14); opacity:0; }
.rm .ic { position:absolute; left:30px; top:28px; width:92px; height:92px; fill:none; stroke:#FF5A1F; stroke-width:4; stroke-linecap:round; stroke-linejoin:round; }
.rm .nm { position:absolute; left:30px; right:20px; bottom:24px; font-weight:800; font-size:40px; line-height:1.16; }
#c-n { left:64px; width:952px; top:1236px; height:240px; padding:30px 40px; border-color:rgba(255,90,31,0.75); }
#c-n .t { font-weight:900; font-size:42px; line-height:1.2; white-space:nowrap; } #c-n .s { margin-top:14px; font-weight:500; font-size:28px; line-height:1.35; color:rgba(255,255,255,0.82); }
""", f"""
<div class="kick" id="c-k"><span class="bar"></span>Gian nào không đổi thuế</div>
{cb}
<div class="card" id="c-n"><div class="t">Vốn không được giảm, <span class="o">nay không đổi</span></div><div class="s">Danh sách loại trừ còn có khai khoáng (trừ than) và hàng chịu thuế tiêu thụ đặc biệt (trừ xăng)</div></div>
""", fade('#c-k', 0.05, x=-16, y=0) + ''.join(f"    tl.fromTo('#r{r[0]}0',{{autoAlpha:0}},{{autoAlpha:1,duration:0.4}},{0.05 + 0.06 * k:.2f});\n" for k, r in enumerate(rooms))
    + cj + smash(t_voi - 0.06) + slide('#c-n', t_voi, y=60))
sfx += [('whoosh-short.mp3', FS[4] - 0.1, 0.5, 0.25), ('pop.mp3', FS[4] + rooms[0][7], 0.4, 0.22), ('pop.mp3', FS[4] + rooms[4][7], 0.4, 0.22), ('click-soft.mp3', FS[4] + t_voi - 0.06, 0.3, 0.3)]

# ---------------- 06 IMPACT: two "place cards" from opposite sides ----------------
t_lay = find(6, 'lấy'); t_gx = find(6, 'giá', 1); t_19 = find(6, '1.900'); t_day = find(6, 'đây')
frames['06-impact'] = frame('06-impact', MAP + """
#i-a { left:64px; width:952px; top:370px; height:760px; overflow:hidden; }
#i-a .ph { position:absolute; left:0; top:0; width:100%; height:430px; overflow:hidden; } #i-a .ph img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:50% 45%; }
#i-tag { left:92px; top:396px; display:flex; align-items:center; gap:14px; padding:12px 24px 12px 16px; border-radius:100px; background:rgba(11,14,20,0.92); border:2px solid #FF5A1F; font-weight:800; font-size:32px; } #i-tag svg { width:28px; height:36px; }
#i-x { left:104px; top:826px; width:880px; }
#i-x .g { font-weight:900; font-size:124px; line-height:1.12; letter-spacing:-0.03em; color:#FF5A1F; white-space:nowrap; } #i-x .g small { font-size:50px; letter-spacing:0; color:#fff; }
#i-x .s { margin-top:8px; font-weight:600; font-size:31px; line-height:1.35; color:rgba(255,255,255,0.88); }
#i-b { left:64px; width:952px; top:1160px; height:310px; padding:38px 40px 0 190px; border-color:rgba(255,68,56,0.75); }
#i-b .t { margin-top:10px; font-weight:900; font-size:62px; line-height:1.14; } #i-b .s { margin-top:12px; font-weight:500; font-size:29px; line-height:1.35; color:rgba(255,255,255,0.85); }
""", f"""
<div class="kick" id="i-k"><span class="bar"></span>Riêng xăng dầu</div>
<div class="card" id="i-a"><div class="ph"><img id="i-i" src="assets/img/tuoitre.jpg" alt=""><div class="credit">Ảnh: Tuổi Trẻ</div></div></div>
<div class="abs" id="i-tag">{pinsvg()}Trạm xăng</div>
<div class="abs" id="i-x"><div class="lab">Giá xăng dự kiến tăng khoảng</div><div class="g"><span id="i-g">1.900</span> <small>đồng/lít</small></div><div class="s">Phương án Bộ Tài chính kiến nghị (theo Tuổi Trẻ)</div></div>
<div class="card" id="i-b"><div class="lab">Tình trạng</div><div class="t r">Mới là dự thảo</div><div class="s">Đang lấy ý kiến các bộ, ngành, hiệp hội. Chưa được ban hành.</div></div>
{pin('i-p', 154, 1390, '#FF4438', '!', 1.7)}
""", fade('#i-k', 0.05, x=-16, y=0) + slide('#i-a', 0.15, y=0, x=-90) + f"    tl.fromTo('#i-i',{{scale:1}},{{scale:1.07,duration:{FD[5] - 0.4:.2f},ease:'none'}},0.2);\n"
    + pop('#i-tag', 0.7) + fade('#i-x', t_gx - 0.1, x=-40, y=0) + count('#i-g', 0, 1900, t_19 - 0.45, 0.9)
    + slide('#i-b', t_day - 0.15, y=0, x=90) + drop('#i-p', t_day + 0.15))
sfx += [('whoosh-short.mp3', FS[5] - 0.1, 0.5, 0.25), ('pop.mp3', FS[5] + t_19, 0.4, 0.28), ('click-soft.mp3', FS[5] + t_day, 0.3, 0.3)]

# ---------------- 07 CTA (fixed brand layout, orange) ----------------
t_bao = find(7, 'bước'); t_hay = find(7, 'hay'); t_khep = find(7, 'gánh'); t_hay2 = find(7, 'hãy')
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
  <div class="t-head"><div class="ln"><span id="t-h1">Thuế trở về 10%:</span></div><div class="ln"><span id="t-h2"><span class="o">bước đi cần thiết</span></span></div><div class="ln"><span id="t-h3">hay <span class="r">gánh nặng dịp Tết</span>?</span></div></div>
  <div class="t-sub" id="t-sub">Hàng đang giảm 2% thuế, áp dụng từ 1/1/2027</div>
  <div class="t-opts">
    <div class="t-opt up" id="t-o1"><div class="emo"></div><div class="olab">Bước đi<br>cần thiết</div></div>
    <div class="t-vs" id="t-vs">VS</div>
    <div class="t-opt down" id="t-o2"><div class="emo"></div><div class="olab">Gánh nặng<br>mua sắm Tết</div></div>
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


fix(3, 'giá', 'giá,'); fix(7, '10%,', '10%:'); fix(7, 'trợ', 'trợ,')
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


rnd = mulberry32(20261225)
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
<div id="brand-anchor"><div id="ba-source"><span class="dot"></span><span>Nguồn: Dân Trí, Tuổi Trẻ</span></div><div id="ba-brand"><span class="mark"><img src="public/logo.png" alt=""></span><span class="word">Tin Tức Số</span><span class="sep"></span><span class="bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></span></div></div>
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
