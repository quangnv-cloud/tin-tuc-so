#!/usr/bin/env python3
"""Build index.html + 7 frames for luong-toi-thieu-vung-tang-tu-1-1-2027 (style 9-editorial-clipping).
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
import difflib
STT = []
SCRIPT = open('SCRIPT.md', encoding='utf-8').read().strip().split('\n')


def norm(x):
    return x.strip('.,?:').lower()


def align(words, raw):
    """Chữ lấy từ SCRIPT.md, mốc thời gian lấy từ STT; đoạn STT viết khác (vd 7,46) thì chia đều trong khoảng thật."""
    out = [None] * len(words)
    A, B = [norm(w) for w in words], [norm(w['text']) for w in raw]
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
        if i2 == i1:
            continue
        if i2 - i1 == j2 - j1:
            for k in range(i2 - i1):
                out[i1 + k] = (raw[j1 + k]['start'], raw[j1 + k]['end'])
            continue
        t0 = raw[j1]['start'] if j2 > j1 else raw[j1 - 1]['end']
        t1 = raw[j2 - 1]['end'] if j2 > j1 else raw[min(j1, len(raw) - 1)]['start']
        n = i2 - i1
        for k in range(n):
            out[i1 + k] = (t0 + (t1 - t0) * k / n, t0 + (t1 - t0) * (k + 1) / n)
    return [{'text': w, 'start': o[0], 'end': o[1]} for w, o in zip(words, out)]


for i in range(1, 8):
    d = json.load(open(f'assets/voice/stt{i}.json'))
    STT.append(align(SCRIPT[i - 1].split(), [w for w in d['words'] if w.get('type') == 'word']))
PADS = [PAD] * 6 + [1.3]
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


def mulberry32(seed):
    def r():
        nonlocal seed
        seed = (seed + 0x6D2B79F5) & 0xFFFFFFFF
        t = seed
        t = ((t ^ (t >> 15)) * (1 | t)) & 0xFFFFFFFF
        t = (t + (((t ^ (t >> 7)) * (61 | t)) & 0xFFFFFFFF) ^ t) & 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296
    return r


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
.hk-photo img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:50% 40%; transform-origin:50% 40%; }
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
.hk-name-wrap { overflow:hidden; padding-top:26px; margin-top:-26px; padding-bottom:20px; margin-bottom:-20px; } .hk-name-wrap + .hk-name-wrap { padding-top:64px; margin-top:-56px; }
.hk-name { font-weight:900; font-size:112px; line-height:1.16; letter-spacing:-0.02em; color:#FF5A1F; white-space:nowrap; }
.hk-name.w { color:#fff; font-size:70px; line-height:1.18; }
.hk-tags { display:flex; flex-direction:column; gap:24px; margin-top:40px; }
.hk-tag { display:flex; align-items:center; font-weight:800; font-size:42px; line-height:1.2; color:#FF5A1F; opacity:0; } .hk-tag.warn { color:#FF4438; }
.hk-tag .dot { display:inline-block; width:16px; height:16px; border-radius:50%; background:currentColor; margin-right:18px; flex:none; }
"""
frames['01-hook'] = frame('01-hook', HOOK_CSS, """
<div class="hk-photo"><img src="assets/img/article-hero.jpg" alt=""></div>
<div class="hk-credit">Ảnh: Tuổi Trẻ</div>
<div class="hk-panel">
  <div class="hk-masthead"><div class="hk-logo"><img src="public/logo.png" alt=""></div><div class="hk-mw">Tin Tức Số</div><div class="hk-sep"></div><div class="hk-bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></div><div class="hk-bbw">Bot Bán Hàng</div></div>
  <div class="hk-badge"><span class="rg"><span class="dot"></span></span><span class="lbl">Nguồn: Tuổi Trẻ · 28/12/2026</span></div>
  <div class="hk-name-wrap"><div class="hk-name w" id="hk-name1">Lương tối thiểu vùng lên</div></div>
  <div class="hk-name-wrap"><div class="hk-name" id="hk-name2">5,7 triệu đồng</div></div>
  <div class="hk-tags">
    <div class="hk-tag" id="hk-t1"><span class="dot"></span>Áp dụng từ 1/1/2027</div>
    <div class="hk-tag warn" id="hk-t2"><span class="dot"></span>Mức sàn, không phải tăng chung</div>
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



# ================= style 9-editorial-clipping (index 8) =================
CLIP = """
.abs { position:absolute; opacity:0; }
.clip9 { position:absolute; opacity:0; filter:drop-shadow(0 16px 22px rgba(0,0,0,0.6)) drop-shadow(0 0 22px rgba(255,90,31,0.14)); }
.pp9 { position:absolute; inset:0; background:#FFFFFF; color:#0B0E14; }
.pp9.d { background:#121724; color:#fff; }
.tp { position:absolute; width:150px; height:40px; background:rgba(255,90,31,0.88); z-index:3; }
.q9 { position:absolute; font-weight:900; line-height:1; color:#FF5A1F; opacity:0; }
.ph9 { position:absolute; inset:0; background:#fff; padding:14px; } .ph9 .im { position:relative; width:100%; height:100%; overflow:hidden; } .ph9 img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; }
.pp9 .k { font-weight:700; font-size:26px; letter-spacing:0.1em; text-transform:uppercase; color:#4a4f5c; } .pp9.d .k { color:rgba(255,255,255,0.7); }
"""


def torn(seed, w, h, top=False, bot=True):
    """Mép giấy xé: polygon răng cưa sinh bằng PRNG cố định."""
    r = mulberry32(seed)
    pts = [(0, 0), (w, 0)] if not top else [(round(w * k / 26), round(r() * 9)) for k in range(27)]
    pts += [(round(w * (26 - k) / 26), round(h - r() * 13)) for k in range(27)] if bot else [(w, h), (0, h)]
    return 'clip-path:polygon(' + ','.join(f'{x}px {y}px' for x, y in pts) + ')'


def paper(cid, x, y, w, h, inner, seed, dark=False, tape=None, top=False):
    t = f'<div class="tp" style="left:{tape[0]}px;top:{tape[1]}px;transform:rotate({tape[2]}deg)"></div>' if tape else ''
    return (f'<div class="clip9" id="{cid}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><div class="pp9{" d" if dark else ""}" style="{torn(seed, w, h, top)}">{inner}</div>{t}</div>')


def drop(sel, t, rot, d=0.5, x=0, y=-70):
    """Mẩu báo được đặt xuống bàn: rơi nhẹ + xoay về góc cuối."""
    return (f"    tl.fromTo('{sel}',{{autoAlpha:0,x:{x},y:{y},rotation:{rot * -2.2:.2f},scale:1.1}},{{autoAlpha:1,x:0,y:0,rotation:{rot},scale:1,duration:{d},ease:'power3.out'}},{max(0.05, t):.2f});\n")


def qmark(sel, t, op=0.2):
    return f"    tl.fromTo('{sel}',{{opacity:0,y:40}},{{opacity:{op},y:0,duration:0.7,ease:'power2.out'}},{max(0.05, t):.2f});\n"


# ---------------- 02 WHAT: photo clipping + dark quote panel ----------------
t_nd = find(2, 'nâng'); t_310 = find(2, '310'); t_390 = find(2, '390'); t_ap = find(2, 'áp')
frames['02-what'] = frame('02-what', CLIP + """
#w-img { left:92px; top:372px; width:896px; height:560px; }
#w-pan { left:64px; top:900px; width:952px; height:580px; }
#w-q { left:40px; top:30px; font-size:420px; }
#w-1 { left:56px; top:58px; right:30px; font-weight:800; font-size:42px; } 
#w-2 { left:56px; top:134px; font-weight:700; font-size:34px; color:rgba(255,255,255,0.85); }
#w-3 { left:52px; top:178px; right:20px; font-weight:900; font-size:88px; line-height:1.12; letter-spacing:-0.02em; color:#FF5A1F; white-space:nowrap; }
#w-4 { left:56px; top:394px; right:56px; padding-top:28px; border-top:2px solid rgba(255,255,255,0.18); font-weight:600; font-size:38px; line-height:1.35; }
""", """
<div class="kick" id="w-k"><span class="bar"></span>Chuyện gì xảy ra</div>
<div class="clip9" id="w-img"><div class="ph9"><div class="im"><img id="w-i" src="assets/img/article-2.jpg" alt=""><div class="credit">Ảnh: VnExpress</div></div></div><div class="tp" style="left:-46px;top:20px;transform:rotate(-38deg)"></div></div>
""" + '<div class="clip9" id="w-pan"><div class="pp9 d" style="' + torn(11, 952, 580, True) + '"><div class="q9" id="w-q">“</div>'
    + '<div class="abs" id="w-1">Nghị định <span class="o">399/2026/NĐ-CP</span></div><div class="abs" id="w-2">Lương tối thiểu tháng tăng thêm</div>'
    + '<div class="abs" id="w-3"><div class="ln"><span id="w-3a">310.000 –</span></div><div class="ln"><span id="w-3b">390.000 đồng</span></div></div>'
    + '<div class="abs" id="w-4">Áp dụng với người lao động<br>làm việc theo hợp đồng, từ 1/1/2027</div></div></div>',
    fade('#w-k', 0.05, x=-16, y=0) + drop('#w-img', 0.1, -1.6, 0.6) + f"    tl.fromTo('#w-i',{{scale:1}},{{scale:1.06,duration:{FD[1] - 0.4:.2f},ease:'none'}},0.2);\n"
    + slide('#w-pan', 0.5, y=80) + qmark('#w-q', 0.7, 0.16) + fade('#w-1', 0.8) + fade('#w-2', t_nd - 0.1)
    + f"    tl.set('#w-3',{{autoAlpha:1}},{t_310 - 0.2:.2f});\n" + wipe('#w-3a', t_310 - 0.15) + wipe('#w-3b', t_390 - 0.15) + fade('#w-4', t_ap - 0.15))
sfx += [('whoosh-short.mp3', FS[1] - 0.1, 0.5, 0.28), ('pop.mp3', FS[1] + t_310, 0.4, 0.22), ('click-soft.mp3', FS[1] + t_390, 0.3, 0.3)]

# ---------------- 03 FACTS: four stacked paper scraps ----------------
RG = [('I', '5.700.000', '5.310.000', '390.000'), ('II', '5.080.000', '4.730.000', '350.000'), ('III', '4.450.000', '4.140.000', '310.000'), ('IV', '4.040.000', '3.700.000', '340.000')]
ROT = [-1.3, 1.1, -0.8, 1.4]; XO = [64, 84, 60, 80]
fb, fj = '', ''
for k, (rn, new, old, inc) in enumerate(RG):
    t = find(3, 'vùng', k)
    fb += paper(f'f{k}', XO[k], 372 + k * 272, 936, 290, f'<div class="vr"><span>Vùng</span><b>{rn}</b></div><div class="vn">{new}</div><div class="vo">đồng · trước: {old}</div><div class="vi">+{inc}</div>', 30 + k, tape=(393, -18, [-3, 4, -5, 3][k]))
    fj += drop(f'#f{k}', t - 0.2, ROT[k], 0.45, x=[-60, 60, -60, 60][k])
frames['03-facts'] = frame('03-facts', CLIP + """
.vr { position:absolute; left:0; top:0; bottom:0; width:196px; background:#0B0E14; color:#fff; display:flex; flex-direction:column; align-items:center; justify-content:center; } .vr span { font-weight:700; font-size:30px; } .vr b { font-weight:900; font-size:96px; line-height:1.05; color:#FF5A1F; }
.vn { position:absolute; left:232px; top:58px; font-weight:900; font-size:100px; line-height:1.1; letter-spacing:-0.03em; white-space:nowrap; }
.vo { position:absolute; left:236px; top:186px; font-weight:600; font-size:28px; color:#3c414d; white-space:nowrap; }
.vi { position:absolute; right:30px; top:180px; font-weight:900; font-size:36px; padding:2px 12px; background:#FF5A1F; color:#1a0800; white-space:nowrap; }
""", f"""
<div class="kick" id="f-k"><span class="bar"></span>Bốn mức lương mới</div>
{fb}
""", fade('#f-k', 0.05, x=-16, y=0) + fj)
sfx += [('whoosh-short.mp3', FS[2] - 0.1, 0.5, 0.25)] + [('pop.mp3', FS[2] + find(3, 'vùng', k), 0.4, 0.22) for k in range(4)]

# ---------------- 04 DATA: huge quote mark, number, hand-drawn underline, true-scale bars ----------------
t_v = find(4, '390'); t_7 = find(4, '7'); t_n = find(4, 'nếu'); t_13 = find(4, '13')
frames['04-data'] = frame('04-data', CLIP + """
#d-q { left:30px; top:330px; font-size:900px; }
#d-l { left:64px; right:64px; top:384px; text-align:center; font-weight:800; font-size:42px; }
#d-n { left:0; right:0; top:440px; text-align:center; font-weight:900; font-size:216px; line-height:1.1; letter-spacing:-0.04em; color:#FF5A1F; white-space:nowrap; }
#d-u { position:absolute; left:120px; top:672px; width:840px; height:50px; overflow:visible; } #d-u path { fill:none; stroke:#FFFFFF; stroke-width:9; stroke-linecap:round; stroke-dasharray:100 100; stroke-dashoffset:100; opacity:0; }
#d-m { left:64px; right:64px; top:734px; text-align:center; font-weight:700; font-size:38px; }
.br { position:absolute; left:64px; height:92px; border-radius:8px; opacity:0; } .bt { left:92px; height:92px; line-height:92px; font-weight:800; font-size:36px; white-space:nowrap; }
#d-b1 { top:822px; width:887px; background:#3a4152; } #d-b2 { top:930px; width:952px; background:#FF5A1F; } #d-t1 { top:822px; } #d-t2 { top:930px; color:#1a0800; }
#d-p { font-weight:900; right:92px; top:930px; height:92px; line-height:92px; font-size:42px; color:#1a0800; }
.dy .a { position:absolute; left:60px; top:52px; font-weight:800; font-size:38px; } .dy .b { position:absolute; left:56px; top:112px; font-weight:900; font-size:132px; line-height:1.15; letter-spacing:-0.03em; white-space:nowrap; } .dy .c { position:absolute; left:60px; top:270px; font-weight:800; font-size:38px; } .dy .e { position:absolute; left:60px; top:336px; font-weight:500; font-size:27px; color:#3c414d; }
""", """
<div class="kick" id="d-k"><span class="bar"></span>Vùng I tăng bao nhiêu</div>
<div class="q9" id="d-q">“</div>
<div class="abs" id="d-l">Mức sàn vùng I tăng thêm</div>
<div class="abs" id="d-n">0</div>
<svg id="d-u" viewBox="0 0 840 50"><path id="d-up" pathLength="100" d="M6 30C120 12 210 34 330 20S560 10 640 24S780 30 834 14"/></svg>
<div class="abs" id="d-m">đồng mỗi tháng</div>
<div class="br" id="d-b1"></div><div class="abs bt" id="d-t1">2026: 5.310.000 đồng</div>
<div class="br" id="d-b2"></div><div class="abs bt" id="d-t2">2027: 5.700.000 đồng</div><div class="abs" id="d-p">≈ +7,3%</div>
""" + paper('d-c', 78, 1062, 924, 418, '<div class="dy"><div class="a">Chia đều cho 30 ngày</div><div class="b" id="d-dn">13.000</div><div class="c">đồng mỗi ngày</div><div class="e">Kênh tự tính: 390.000 : 30 và 390.000 : 5.310.000</div></div>', 51, tape=(700, -16, 5)),
    fade('#d-k', 0.05, x=-16, y=0) + qmark('#d-q', 0.1, 0.13) + fade('#d-l', 0.3) + fade('#d-n', t_v - 0.7, 0.2, y=0) + count('#d-n', 0, 390000, t_v - 0.7, 1.0)
    + draw('#d-up', t_v + 0.35, 0.7) + fade('#d-m', t_v + 0.6) + growx('#d-b1', t_v + 1.0, 0.5) + fade('#d-t1', t_v + 1.2, 0.3, y=0) + growx('#d-b2', t_7 - 0.7, 0.6) + fade('#d-t2', t_7 - 0.4, 0.3, y=0) + pop('#d-p', t_7)
    + drop('#d-c', t_n - 0.1, -1.2, 0.5) + count('#d-dn', 0, 13000, t_13 - 0.6, 0.8))
sfx += [('whoosh-short.mp3', FS[3] - 0.1, 0.5, 0.25), ('impact-bass-1.mp3', FS[3] + t_v + 0.2, 0.6, 0.32), ('pop.mp3', FS[3] + t_n, 0.4, 0.22), ('click-soft.mp3', FS[3] + t_13, 0.3, 0.3)]

# ---------------- 05 CONTEXT: pull-quote + clipping lines ----------------
t_s = find(5, 'sàn'); t_k = find(5, 'không'); t_ai = find(5, 'ai'); t_ph = find(5, 'phải', 1); t_tl = find(5, 'tiền'); t_gui = find(5, 'gửi')
frames['05-context'] = frame('05-context', CLIP + """
#c-q { left:34px; top:350px; font-size:640px; }
#c-1 { left:92px; top:392px; right:40px; font-weight:900; font-size:104px; line-height:1.14; letter-spacing:-0.02em; }
#c-2 { left:96px; top:530px; right:40px; font-weight:800; font-size:50px; line-height:1.24; }
#c-bar { position:absolute; left:64px; top:398px; width:8px; height:258px; border-radius:4px; background:#FF5A1F; opacity:0; }
.cl .k { position:absolute; left:52px; top:44px; } .cl .t { position:absolute; left:52px; top:88px; right:30px; font-weight:900; font-size:47px; line-height:1.2; } .cl .s { position:absolute; left:52px; right:30px; font-weight:600; font-size:32px; line-height:1.34; color:#2d323d; }
.cl .hl { background:#FF5A1F; color:#1a0800; padding:0 10px; }
""", """
<div class="kick" id="c-k"><span class="bar"></span>Hiểu cho đúng</div>
<div class="q9" id="c-q">“</div><div id="c-bar"></div>
<div class="abs" id="c-1">Đây là <span class="o">mức sàn</span></div>
<div class="abs" id="c-2">không phải <span class="r">mức tăng chung</span><br>cho mọi người</div>
""" + paper('c-a', 70, 712, 930, 262, '<div class="cl"><div class="k">Lương hợp đồng thấp hơn mức mới</div><div class="t">Phải được điều chỉnh<br><span class="hl">từ tháng 1/2027</span></div></div>', 61, tape=(720, -16, 4))
    + paper('c-b', 86, 962, 930, 254, '<div class="cl"><div class="k">Bảo hiểm</div><div class="t">Tiền lương làm căn cứ đóng<br>cũng thay đổi theo</div></div>', 62, tape=(60, -16, -4))
    + paper('c-c', 66, 1204, 936, 276, '<div class="cl"><div class="k">Doanh nghiệp</div><div class="t">Gửi danh sách <span class="hl">trước 31/1/2027</span></div><div class="s" style="top:160px">Quá hạn, bảo hiểm xã hội tạm điều chỉnh mức<br>đóng lên bằng lương tối thiểu vùng</div></div>', 63, tape=(690, -16, 3)),
    fade('#c-k', 0.05, x=-16, y=0) + qmark('#c-q', 0.1, 0.13) + grow('#c-bar', 0.3, 0.6, '50% 0%') + fade('#c-1', t_s - 0.5) + fade('#c-2', t_k - 0.1)
    + drop('#c-a', t_ai - 0.15, -1.0, 0.5, x=-50) + smash(t_tl - 0.06) + drop('#c-b', t_tl, 1.1, 0.5, x=50) + drop('#c-c', t_gui - 0.5, -0.8, 0.5, x=-50))
sfx += [('whoosh-short.mp3', FS[4] - 0.1, 0.5, 0.25), ('pop.mp3', FS[4] + t_ai, 0.4, 0.22), ('click-soft.mp3', FS[4] + t_tl - 0.06, 0.3, 0.3), ('pop.mp3', FS[4] + t_gui - 0.4, 0.4, 0.22)]

# ---------------- 06 IMPACT: two overlapping clippings + photo + true-scale bars ----------------
t_28 = find(6, '28'); t_con = find(6, 'còn'); t_41 = find(6, '41')
SV = [('Giữ nguyên', 'gần 7%', 7, 0), ('Dưới 5%', 'gần 15%', 15, 0), ('5 – 10%', 'gần 41%', 41, 1), ('Từ 10%', 'hơn 16%', 16, 0)]
bars, bj = '', ''
for k, (l, v, p, hot) in enumerate(SV):
    h = p * 5.6; x = 56 + k * 214
    bars += (f'<div class="vb" id="b{k}" style="left:{x}px;top:{470 - h:.0f}px;height:{h:.0f}px;background:{"#FF5A1F" if hot else "#59607a"}"></div>'
             f'<div class="abs vv" id="v{k}" style="left:{x - 12}px;top:{470 - h - 48:.0f}px">{v}</div><div class="vl" style="left:{x - 12}px">{l}</div>')
    bt = t_41 - 0.4 if hot else t_41 + 0.9 + 0.25 * k
    bj += grow(f'#b{k}', bt, 0.6) + fade(f'#v{k}', bt + 0.35, 0.3, y=8)
frames['06-impact'] = frame('06-impact', CLIP + """
#i-ph { left:560px; top:376px; width:452px; height:300px; }
.i1 .k { position:absolute; left:48px; top:44px; line-height:1.35; } #i-n { position:absolute; left:42px; top:122px; font-weight:900; font-size:176px; line-height:1.1; letter-spacing:-0.04em; } .i1 .u { position:absolute; left:48px; top:322px; font-weight:800; font-size:38px; }
.i2 .k { position:absolute; left:48px; top:38px; right:30px; } .i2 .h { position:absolute; left:48px; top:80px; font-weight:900; font-size:42px; line-height:1.18; }
.vb { position:absolute; width:186px; opacity:0; } .vv { width:210px; text-align:center; font-weight:900; font-size:36px; white-space:nowrap; } .vl { position:absolute; top:482px; width:210px; text-align:center; font-weight:700; font-size:29px; }
.i2 .s { position:absolute; left:48px; top:536px; font-weight:500; font-size:26px; color:#3c414d; }
""", """
<div class="kick" id="i-k"><span class="bar"></span>Tác động đi kèm</div>
""" + paper('i-a', 64, 390, 620, 430, '<div class="i1"><div class="k">Trợ cấp thất nghiệp<br>tối đa từ 2027</div><div id="i-n">0</div><div class="u">triệu đồng mỗi tháng</div></div>', 71, dark=True, tape=(40, -16, -4), top=True)
    + '<div class="clip9" id="i-ph"><div class="ph9"><div class="im"><img src="assets/img/article-3.jpg" alt=""><div class="credit">Ảnh: VnExpress</div></div></div></div>'
    + paper('i-b', 70, 860, 936, 620, f'<div class="i2"><div class="k">Khảo sát 250 doanh nghiệp</div><div class="h">Dự kiến tăng lương<br>bình quân năm 2027</div>{bars}<div class="s">JobsGO công bố, theo VnExpress. Đơn vị: % doanh nghiệp</div></div>', 72, tape=(720, -16, 4)),
    fade('#i-k', 0.05, x=-16, y=0) + drop('#i-a', 0.15, -1.2, 0.5, x=-50) + countdec('#i-n', 0, 28.5, t_28 - 0.5, 0.9) + drop('#i-ph', 0.6, 2.0, 0.5, x=60)
    + smash(t_con - 0.06) + drop('#i-b', t_con, -0.6, 0.5) + bj)
sfx += [('whoosh-short.mp3', FS[5] - 0.1, 0.5, 0.25), ('pop.mp3', FS[5] + t_28, 0.4, 0.22), ('click-soft.mp3', FS[5] + t_con - 0.06, 0.3, 0.3), ('pop.mp3', FS[5] + t_41, 0.4, 0.24)]

# ---------------- 07 CTA (fixed brand layout, orange) ----------------
t_bao = find(7, 'đã'); t_hay = find(7, 'hay'); t_khep = find(7, 'vẫn'); t_hay2 = find(7, 'hãy')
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
  <div class="t-head"><div class="ln"><span id="t-h1">Lương tối thiểu tăng:</span></div><div class="ln"><span id="t-h2"><span class="o">đã đủ bù chi tiêu</span></span></div><div class="ln"><span id="t-h3">hay <span class="r">vẫn chưa thấm</span>?</span></div></div>
  <div class="t-sub" id="t-sub">Vùng I: thêm 390.000 đồng mỗi tháng từ 1/1/2027</div>
  <div class="t-opts">
    <div class="t-opt up" id="t-o1"><div class="emo"></div><div class="olab">Đã đủ bù<br>chi tiêu</div></div>
    <div class="t-vs" id="t-vs">VS</div>
    <div class="t-opt down" id="t-o2"><div class="emo"></div><div class="olab">Vẫn chưa thấm<br>vào đâu</div></div>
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
    # "3 phẩy 53" -> "3,53" để phụ đề không ngắt giữa một con số
    k = 1
    while k < len(words) - 1:
        if words[k]['text'] == 'phẩy':
            words[k - 1:k + 2] = [{'text': words[k - 1]['text'] + ',' + words[k + 1]['text'], 'start': words[k - 1]['start'], 'end': words[k + 1]['end']}]
        k += 1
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


rnd = mulberry32(20261229)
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
<div id="brand-anchor"><div id="ba-source"><span class="dot"></span><span>Nguồn: Tuổi Trẻ, Nhân Dân, VnExpress</span></div><div id="ba-brand"><span class="mark"><img src="public/logo.png" alt=""></span><span class="word">Tin Tức Số</span><span class="sep"></span><span class="bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></span></div></div>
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
