#!/usr/bin/env python3
"""Build index.html + 7 frames for sieu-trang-dem-giang-sinh-24-12-2026 (style 4-split-comparison).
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
.hk-name-wrap { overflow:hidden; padding-top:26px; margin-top:-26px; } .hk-name-wrap + .hk-name-wrap { margin-top:-18px; }
.hk-name { font-weight:900; font-size:158px; line-height:1.16; letter-spacing:-0.02em; color:#FF5A1F; white-space:nowrap; }
.hk-name.w { color:#fff; font-size:86px; line-height:1.18; }
.hk-tags { display:flex; flex-direction:column; gap:24px; margin-top:40px; }
.hk-tag { display:flex; align-items:center; font-weight:800; font-size:42px; line-height:1.2; color:#FF5A1F; opacity:0; } .hk-tag.warn { color:#FF4438; }
.hk-tag .dot { display:inline-block; width:16px; height:16px; border-radius:50%; background:currentColor; margin-right:18px; flex:none; }
"""
frames['01-hook'] = frame('01-hook', HOOK_CSS, """
<div class="hk-photo"><img src="assets/img/article-hero.jpg" alt=""></div>
<div class="hk-credit">Ảnh: Dân Trí</div>
<div class="hk-panel">
  <div class="hk-masthead"><div class="hk-logo"><img src="public/logo.png" alt=""></div><div class="hk-mw">Tin Tức Số</div><div class="hk-sep"></div><div class="hk-bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></div><div class="hk-bbw">Bot Bán Hàng</div></div>
  <div class="hk-badge"><span class="rg"><span class="dot"></span></span><span class="lbl">Nguồn: Dân Trí · 24/12/2026</span></div>
  <div class="hk-name-wrap"><div class="hk-name w" id="hk-name1">Đêm Giáng sinh có</div></div>
  <div class="hk-name-wrap"><div class="hk-name" id="hk-name2">Siêu trăng</div></div>
  <div class="hk-tags">
    <div class="hk-tag" id="hk-t1"><span class="dot"></span>Gần Trái Đất nhất từ 1/2018</div>
    <div class="hk-tag warn" id="hk-t2"><span class="dot"></span>Khổng lồ lúc mọc: chỉ là ảo giác</div>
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


# ================= style 4-split-comparison (index 3) =================
SPLIT = """
.vline { position:absolute; width:4px; border-radius:2px; background:#FF5A1F; transform-origin:50% 0; box-shadow:0 0 24px rgba(255,90,31,0.5); }
.hline { position:absolute; height:4px; border-radius:2px; background:#FF5A1F; transform-origin:0 50%; box-shadow:0 0 24px rgba(255,90,31,0.5); }
.abs { position:absolute; opacity:0; }
"""


def moon(size, bright=1.0, cid='m'):
    """Conceptual moon disc (SVG, clearly a graphic)."""
    craters = [(34, 32, 12), (58, 26, 7), (66, 50, 13), (38, 62, 9), (56, 74, 7), (22, 50, 5), (76, 32, 4)]
    g = ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#0B0E14" opacity="0.13"/>' for x, y, r in craters)
    glow = f'filter:drop-shadow(0 0 {size * 0.12:.0f}px rgba(255,255,255,{0.45 if bright == 1 else 0.05}))'
    return f'<svg id="{cid}" width="{size}" height="{size}" viewBox="0 0 100 100" style="display:block;{glow}"><circle cx="50" cy="50" r="50" fill="#fff" opacity="{bright}"/>{g}</svg>'


def countp(sel, a, b, t, d, fmt, suffix):
    return count(sel, a, b, t, d, fmt, suffix).replace('el.textContent=', "el.textContent='+'+")


def vgrow(sel, t, d=0.6):
    return f"    tl.fromTo('{sel}',{{scaleY:0}},{{scaleY:1,duration:{d},ease:'power3.inOut'}},{max(0.02, t):.2f});\n"


def hgrow(sel, t, d=0.6):
    return f"    tl.fromTo('{sel}',{{scaleX:0}},{{scaleX:1,duration:{d},ease:'power3.inOut'}},{max(0.02, t):.2f});\n"


# ---------------- 02 WHAT: photo left half | dark panel right half ----------------
t_8 = find(2, '8'); t_du = find(2, 'dù'); t_gan = find(2, 'gần')
frames['02-what'] = frame('02-what', SPLIT + """
.w-ph { position:absolute; left:0; top:190px; width:538px; height:1290px; overflow:hidden; background:#000; opacity:0; }
.w-ph img { position:absolute; left:0; top:205px; height:880px; width:auto; transform-origin:0 100%; }
.w-ph .credit { left:20px; right:auto; bottom:24px; }
.w-r { left:586px; right:48px; }
.w-big { font-weight:900; font-size:150px; line-height:1.1; letter-spacing:-0.03em; color:#FF5A1F; white-space:nowrap; }
.w-tx { font-weight:800; font-size:46px; line-height:1.25; color:#fff; }
.w-sm { font-weight:500; font-size:30px; line-height:1.35; color:rgba(255,255,255,0.78); }
""", """
<div class="w-ph" id="w-ph"><img id="w-img" src="assets/img/article-hero.jpg" alt=""><div class="credit">Ảnh: Dân Trí</div></div>
<div class="vline" id="w-v" style="left:538px;top:190px;height:1290px"></div>
<div class="kick" id="w-k" style="left:586px;top:240px;font-size:24px"><span class="bar"></span>Chuyện gì</div>
<div class="abs w-r lab" id="w-1" style="top:350px">Tròn nhất lúc</div>
<div class="abs w-r w-big" id="w-2" style="top:392px">8h28</div>
<div class="abs w-r w-tx" id="w-3" style="top:572px">Sáng 24/12,<br>giờ Việt Nam</div>
<div class="abs w-r w-sm" id="w-4" style="top:712px">Theo lịch thiên văn của NASA</div>
<div class="hline" id="w-h" style="left:586px;top:860px;width:446px;background:rgba(255,255,255,0.25);box-shadow:none;height:2px"></div>
<div class="abs w-r lab" id="w-5" style="top:930px">Buổi tối</div>
<div class="abs w-r w-tx" id="w-6" style="top:985px;font-size:56px;white-space:nowrap;line-height:1.16">Vẫn gần như<br><span class="o">tròn hoàn toàn</span></div>
<div class="abs w-r w-sm" id="w-7" style="top:1240px">Người xem trong nước ngắm được vào tối cùng ngày, nếu thời tiết thuận lợi</div>
""", fade('#w-ph', 0.05, x=-60, y=0, d=0.5) + f"    tl.to('#w-img',{{scale:1.06,duration:{FD[1] - 0.2:.2f},ease:'none'}},0.1);\n"
    + vgrow('#w-v', 0.15) + fade('#w-k', 0.3, x=20, y=0) + fade('#w-1', 0.9, x=30, y=0) + pop('#w-2', t_8 - 0.1)
    + fade('#w-3', find(2, 'sáng') - 0.05, x=30, y=0) + fade('#w-4', find(2, 'giờ', 1), x=30, y=0)
    + hgrow('#w-h', t_du - 0.1) + fade('#w-5', find(2, 'buổi') - 0.05, x=30, y=0) + slide('#w-6', t_gan - 0.15, y=0, x=50) + fade('#w-7', t_gan + 0.7, x=30, y=0))
sfx += [('whoosh-short.mp3', FS[1] - 0.1, 0.5, 0.28), ('pop.mp3', FS[1] + t_8, 0.4, 0.26), ('click-soft.mp3', FS[1] + t_gan, 0.3, 0.25)]

# ---------------- 03 FACTS: 4 split rows label | value ----------------
rows = [
    ('r1', 'Trăng mọc', 'Hà Nội', '17h37', 'o', find(3, 'hà')),
    ('r2', 'Trăng mọc', 'TP.HCM', '17h57', 'o', find(3, 'thành')),
    ('r3', 'Thiết bị', 'Không bắt buộc', 'Mắt thường', '', find(3, 'mắt')),
    ('r4', 'Điều kiện', 'Chỗ thoáng', 'Trời quang', '', find(3, 'chỉ')),
]
vals = [find(3, '37'), find(3, '57'), find(3, 'ngắm'), find(3, 'trời')]
rb, rj = '', ''
for i, (rid, lab, nm, val, cls, t) in enumerate(rows):
    top = 385 + i * 272
    fs = 128 if i < 2 else 68
    rb += (f'<div class="abs f-l" id="{rid}l" style="top:{top}px"><div class="lab">{lab}</div><div class="nm">{nm}</div></div>'
           f'<div class="vline" id="{rid}v" style="left:478px;top:{top + 22}px;height:206px"></div>'
           f'<div class="abs f-r {cls}" id="{rid}r" style="top:{top}px;font-size:{fs}px">{val}</div>')
    if i < 3:
        rb += f'<div class="hline" id="{rid}h" style="left:64px;top:{top + 260}px;width:952px;height:2px;background:rgba(255,255,255,0.18);box-shadow:none"></div>'
        rj += hgrow(f'#{rid}h', t + 0.2)
    rj += vgrow(f'#{rid}v', t - 0.1, 0.4) + fade(f'#{rid}l', t - 0.1, x=-40, y=0) + slide(f'#{rid}r', vals[i] - 0.25, y=0, x=60, d=0.45)
    sfx.append((('pop.mp3' if i < 2 else 'click-soft.mp3'), FS[2] + vals[i] - 0.1, 0.4 if i < 2 else 0.3, 0.25))
frames['03-facts'] = frame('03-facts', SPLIT + """
.f-l { left:64px; width:390px; height:248px; display:flex; flex-direction:column; justify-content:center; gap:14px; }
.f-l .nm { font-weight:800; font-size:46px; line-height:1.2; color:#fff; }
.f-r { right:64px; width:510px; height:248px; display:flex; align-items:center; justify-content:flex-end; font-weight:900; line-height:1.15; letter-spacing:-0.02em; color:#fff; white-space:nowrap; } .f-r.o { color:#FF5A1F; }
""", '<div class="kick" id="f-k"><span class="bar"></span>Ngắm lúc nào, ở đâu</div>' + rb, fade('#f-k', 0.05, x=-16, y=0) + rj)
sfx += [('whoosh-short.mp3', FS[2] - 0.1, 0.5, 0.25)]

# ---------------- 04 DATA: average (dim) -> now (orange) + distances drawn to scale ----------------
t_356 = find(4, '356.740'); t_384 = find(4, '384.400'); t_277 = find(4, '27.700')
FULL = 720.0; NEAR = FULL * 356740 / 384400
frames['04-data'] = frame('04-data', SPLIT + """
.d-col { top:380px; width:440px; text-align:center; } .d-col .lab { font-size:24px; }
.d-n { margin-top:18px; font-weight:900; font-size:94px; line-height:1.15; letter-spacing:-0.03em; white-space:nowrap; }
.d-u { font-weight:700; font-size:32px; color:rgba(255,255,255,0.8); }
.d-ar { left:504px; top:470px; width:72px; height:72px; border-radius:50%; background:#0B0E14; border:4px solid #FF5A1F; display:flex; align-items:center; justify-content:center; }
.trk { position:absolute; left:150px; height:6px; border-radius:3px; transform-origin:0 50%; }
.earth { width:92px; height:92px; border-radius:50%; background:#121724; border:5px solid #FF5A1F; }
.tl { font-weight:700; font-size:27px; color:rgba(255,255,255,0.82); white-space:nowrap; }
.gap { left:64px; right:64px; top:1150px; height:316px; text-align:center; }
.gap .lab { margin-top:36px; } .gap .g { margin-top:6px; font-weight:900; font-size:150px; line-height:1.15; letter-spacing:-0.03em; color:#FF5A1F; white-space:nowrap; } .gap .g small { font-size:64px; letter-spacing:0; color:#fff; }
""", f"""
<div class="kick" id="d-k"><span class="bar"></span>Khoảng cách tới Trái Đất</div>
<div class="abs d-col" id="d-a" style="left:48px"><div class="lab">Trung bình</div><div class="d-n" style="color:rgba(255,255,255,0.62)" id="d-av">384.400</div><div class="d-u">km</div></div>
<div class="vline" id="d-v" style="left:538px;top:380px;height:262px"></div>
<div class="abs d-ar" id="d-ar"><svg width="36" height="36" viewBox="0 0 36 36"><path d="M4 18H30M20 7L31 18L20 29" fill="none" stroke="#FF5A1F" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg></div>
<div class="abs d-col" id="d-b" style="left:592px"><div class="lab">Trăng tròn 24/12</div><div class="d-n o" id="d-bv">356.740</div><div class="d-u">km</div></div>
<div class="card" id="d-c" style="left:40px;right:40px;top:716px;height:392px"></div>
<div class="abs earth" id="d-e1" style="left:76px;top:792px"></div><div class="abs earth" id="d-e2" style="left:76px;top:956px"></div>
<div class="trk" id="d-t1" style="top:835px;width:{FULL:.0f}px;left:172px;background:rgba(255,255,255,0.4)"></div>
<div class="trk" id="d-t2" style="top:999px;width:{NEAR:.0f}px;left:172px;background:#FF5A1F"></div>
<div class="abs" id="d-m1" style="left:{172 + FULL - 6:.0f}px;top:803px">{moon(70, 0.5, 'dm1')}</div>
<div class="abs" id="d-m2" style="left:{172 + NEAR - 6:.0f}px;top:967px">{moon(70, 1.0, 'dm2')}</div>
<div class="abs tl" id="d-l1" style="left:200px;top:782px">Trung bình</div><div class="abs tl o" id="d-l2" style="left:200px;top:946px">Kỳ trăng tròn này</div>
<div class="abs tl" id="d-l3" style="right:72px;top:1058px;font-size:22px;font-weight:500;color:rgba(255,255,255,0.75)">Trái Đất (trái), Mặt Trăng (phải) · đường kẻ vẽ đúng tỉ lệ</div>
<div class="card gap" id="d-g"><div class="lab">Gần hơn mức trung bình khoảng</div><div class="g"><span id="d-gv">27.700</span> <small>km</small></div></div>
""", fade('#d-k', 0.05, x=-16, y=0) + slide('#d-b', t_356 - 0.5, y=0, x=50) + count('#d-bv', 384400, 356740, t_356 - 0.4, 1.3)
    + slide('#d-c', t_356 + 0.6, y=40) + pop('#d-e2', t_356 + 0.9, 0.35) + hgrow('#d-t2', t_356 + 1.0, 0.8) + pop('#d-m2', t_356 + 1.7, 0.4) + fade('#d-l2', t_356 + 1.2)
    + vgrow('#d-v', t_384 - 1.1, 0.4) + slide('#d-a', t_384 - 0.5, y=0, x=-50) + pop('#d-ar', t_384 + 0.1, 0.4)
    + pop('#d-e1', t_384 + 0.2, 0.35) + hgrow('#d-t1', t_384 + 0.3, 0.8) + pop('#d-m1', t_384 + 1.0, 0.4) + fade('#d-l1', t_384 + 0.5) + fade('#d-l3', t_384 + 1.1)
    + slide('#d-g', find(4, 'gần') - 0.15, y=60) + count('#d-gv', 0, 27700, t_277 - 0.35, 0.9))
sfx += [('whoosh-short.mp3', FS[3] - 0.1, 0.5, 0.25), ('impact-bass-1.mp3', FS[3] + t_356 + 0.6, 0.6, 0.3), ('pop.mp3', FS[3] + t_384, 0.4, 0.22), ('chime.mp3', FS[3] + t_277, 1.0, 0.2)]

# ---------------- 05 CONTEXT: moon discs 1.00 vs 1.14 | illusion: horizon vs high ----------------
t_so = 0.25; t_sieu = find(5, 'siêu'); t_14 = find(5, '14%'); t_30 = find(5, '30%'); t_con = find(5, 'còn'); t_ao = find(5, 'ảo'); t_kt = find(5, 'kích')
HOUSES = '<path d="M0 190V150H34V128L58 108L82 128V150H110V96H150V150H186V122L214 100L242 122V150H290V136H330V104H372V150H404V136H452V190Z" fill="#2a3245"/>'
frames['05-context'] = frame('05-context', SPLIT + """
.c-h { width:476px; text-align:center; font-weight:800; font-size:34px; line-height:1.25; }
.c-m { width:476px; height:330px; display:flex; align-items:center; justify-content:center; }
.c-p { text-align:center; top:812px; width:476px; } .c-p b { display:block; font-weight:900; font-size:112px; line-height:1.12; letter-spacing:-0.03em; color:#FF5A1F; } .c-p span { font-weight:600; font-size:30px; color:rgba(255,255,255,0.85); }
.c-sc { width:456px; height:436px; overflow:hidden; } .c-sc svg.sky { position:absolute; left:0; bottom:146px; }
.c-sc .tx { position:absolute; left:20px; right:20px; bottom:22px; height:106px; text-align:center; font-weight:800; font-size:32px; line-height:1.3; } .c-sc .tx small { display:block; font-weight:600; font-size:26px; color:rgba(255,255,255,0.8); white-space:nowrap; }
""", f"""
<div class="kick" id="c-k" style="top:240px"><span class="bar"></span>Lớn hơn thật hay ảo giác?</div>
<div class="abs c-h" id="c-h1" style="left:50px;top:320px;color:rgba(255,255,255,0.8)">Trăng tròn mờ nhất năm</div>
<div class="abs c-h o" id="c-h2" style="left:554px;top:320px">Siêu trăng</div>
<div class="vline" id="c-v" style="left:538px;top:320px;height:440px"></div>
<div class="abs c-m" id="c-m1" style="left:50px;top:400px">{moon(272, 0.62, 'cm1')}</div>
<div class="abs c-m" id="c-m2" style="left:554px;top:400px">{moon(310, 1.0, 'cm2')}</div>
<div class="abs c-p" id="c-p1" style="left:50px"><b id="c-n1">+14%</b><span>siêu trăng lớn hơn, tối đa</span></div>
<div class="abs c-p" id="c-p2" style="left:554px"><b id="c-n2">+30%</b><span>siêu trăng sáng hơn, tối đa</span></div>
<div class="card c-sc" id="c-s1" style="left:64px;top:1030px"><svg class="sky" width="456" height="190" viewBox="0 0 456 190">{HOUSES}</svg><div style="position:absolute;left:176px;top:78px">{moon(104, 1.0, 'cs1')}</div><div class="tx"><span class="r">Vừa mọc: ảo giác</span><small>Trông to vì so với nhà cửa</small></div></div>
<div class="card c-sc" id="c-s2" style="left:560px;top:1030px"><svg class="sky" width="456" height="190" viewBox="0 0 456 190">{HOUSES}</svg><div style="position:absolute;left:176px;top:30px">{moon(104, 1.0, 'cs2')}</div><div class="tx"><span class="o">Lên cao: vẫn cỡ đó</span><small>Cỡ trăng gần như không đổi</small></div></div>
""", fade('#c-k', 0.05, x=-16, y=0) + fade('#c-h1', t_so, x=-30, y=0) + slide('#c-m1', t_so + 0.1, y=0, x=-60) + vgrow('#c-v', 0.3)
    + fade('#c-h2', t_sieu - 0.1, x=30, y=0) + slide('#c-m2', t_sieu, y=0, x=60)
    + pop('#c-p1', t_14 - 0.3) + countp('#c-n1', 0, 14, t_14 - 0.3, 0.7, 'int', '%') + pop('#c-p2', t_30 - 0.3) + countp('#c-n2', 0, 30, t_30 - 0.3, 0.7, 'int', '%')
    + smash(t_con - 0.05) + slide('#c-s1', t_con + 0.15, y=0, x=-60) + slide('#c-s2', t_kt - 0.15, y=0, x=60))
sfx += [('whoosh-short.mp3', FS[4] - 0.1, 0.5, 0.25), ('pop.mp3', FS[4] + t_14, 0.4, 0.26), ('pop.mp3', FS[4] + t_30, 0.4, 0.26), ('click-soft.mp3', FS[4] + t_con - 0.05, 0.3, 0.3), ('click-soft.mp3', FS[4] + t_kt, 0.3, 0.22)]

# ---------------- 06 IMPACT: split top / bottom ----------------
t_kh = find(6, 'không'); t_ba = find(6, 'ba'); t_dem = find(6, 'đêm'); t_hn = find(6, 'hà'); t_hcm = find(6, 'thành')
CL = '<path d="M34 76a24 24 0 0 1 2-48a34 34 0 0 1 64-4a27 27 0 0 1 6 52z" fill="{f}"/>'
def cloud(drops, f):
    d = ''.join(f'<path d="M{x} 88l-7 20" stroke="#FF5A1F" stroke-width="7" stroke-linecap="round"/>' for x in drops)
    return f'<svg width="190" height="158" viewBox="0 0 138 115">{CL.format(f=f)}{d}</svg>'
frames['06-impact'] = frame('06-impact', SPLIT + """
.i-big { left:64px; top:470px; font-weight:900; font-size:210px; line-height:1.12; letter-spacing:-0.04em; color:#FF5A1F; white-space:nowrap; }

.i-ds { left:500px; top:530px; font-weight:800; font-size:54px; line-height:1.22; }
.i-w { top:1010px; width:456px; height:456px; text-align:center; } .i-w svg { margin-top:34px; } .i-w .nm { margin-top:6px; font-weight:900; font-size:50px; line-height:1.2; } .i-w .ds { margin-top:12px; font-weight:600; font-size:32px; line-height:1.32; color:rgba(255,255,255,0.88); }
""", f"""
<div class="kick" id="i-k"><span class="bar"></span>Điều cần biết</div>
<div class="abs" id="i-t" style="left:64px;right:64px;top:370px;font-weight:800;font-size:58px;line-height:1.2">Siêu trăng <span class="o">không hiếm</span></div>
<div class="abs i-big" id="i-b">3-4</div><div class="abs i-ds" id="i-d">lần<br>mỗi năm</div>
<div class="abs" id="i-n" style="left:64px;right:64px;top:740px;font-weight:600;font-size:34px;line-height:1.35;color:rgba(255,255,255,0.85)">Kỳ này đáng chú ý vì gần nhất kể từ 1/2018, lại rơi đúng dịp Giáng sinh</div>
<div class="hline" id="i-h" style="left:0;top:880px;width:1080px"></div>
<div class="abs lab" id="i-f" style="left:64px;top:930px;color:rgba(255,255,255,0.8)">Dự báo đêm 24, ngày 25/12</div>
<div class="card i-w" id="i-w1" style="left:64px">{cloud([46, 72, 98], '#8b93a5')}<div class="nm">Hà Nội</div><div class="ds">Nhiều mây,<br>mưa nhỏ rải rác</div></div>
<div class="card i-w" id="i-w2" style="left:560px">{cloud([72], '#c9ced8')}<div class="nm">TP.HCM</div><div class="ds">Có mây,<br>mưa dông vài nơi</div></div>
""", fade('#i-k', 0.05, x=-16, y=0) + slide('#i-t', t_kh - 0.2, y=-30) + pop('#i-b', t_ba - 0.35) + fade('#i-d', t_ba + 0.2, x=30, y=0) + fade('#i-n', t_ba + 0.8)
    + hgrow('#i-h', t_dem - 0.2, 0.5) + fade('#i-f', t_dem) + slide('#i-w1', t_hn - 0.1, y=60) + slide('#i-w2', t_hcm - 0.1, y=60))
sfx += [('whoosh-short.mp3', FS[5] - 0.1, 0.5, 0.25), ('pop.mp3', FS[5] + t_ba - 0.2, 0.4, 0.26), ('click-soft.mp3', FS[5] + t_hn, 0.3, 0.24), ('click-soft.mp3', FS[5] + t_hcm, 0.3, 0.24)]

# ---------------- 07 CTA (fixed brand layout, orange) ----------------
t_bao = find(7, 'khoảnh'); t_hay = find(7, 'hay'); t_khep = find(7, 'chỉ'); t_hay2 = find(7, 'hãy')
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
  <div class="t-head"><div class="ln"><span id="t-h1">Siêu trăng Giáng sinh:</span></div><div class="ln"><span id="t-h2"><span class="o">đáng chờ để ngắm</span></span></div><div class="ln"><span id="t-h3">hay <span class="r">chỉ là tên kêu</span>?</span></div></div>
  <div class="t-sub" id="t-sub">Kỳ trăng tròn gần Trái Đất nhất từ 1/2018</div>
  <div class="t-opts">
    <div class="t-opt up" id="t-o1"><div class="emo"></div><div class="olab">Khoảnh khắc<br>đáng ngắm</div></div>
    <div class="t-vs" id="t-vs">VS</div>
    <div class="t-opt down" id="t-o2"><div class="emo"></div><div class="olab">Trăng tròn<br>như mọi lần</div></div>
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


fix(3, 'thành', 'Thành'); fix(4, 'km,', 'km.'); fix(4, 'mức', 'Mức')
fix(6, 'ba', '3'); fix(6, 'bốn', '4'); fix(7, 'trăng,', 'trăng:'); fix(7, 'ngắm', 'ngắm,')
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


rnd = mulberry32(20261224)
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
<div id="brand-anchor"><div id="ba-source"><span class="dot"></span><span>Nguồn: Dân Trí</span></div><div id="ba-brand"><span class="mark"><img src="public/logo.png" alt=""></span><span class="word">Tin Tức Số</span><span class="sep"></span><span class="bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></span></div></div>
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
