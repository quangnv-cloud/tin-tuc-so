#!/usr/bin/env python3
"""Build index.html + 7 frames for muc-phat-hanh-khach-di-may-bay-tu-15-2-2027 (style 3-ticker-tape).
Timing = real Vbee voice durations (ffprobe) + ElevenLabs STT word timestamps."""
import json, subprocess, html, math

PAD = 0.32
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
.hk-photo img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:50% 60%; }
.hk-credit { position:absolute; right:24px; top:664px; padding:5px 10px; border-radius:6px; background:rgba(11,14,20,0.78); font-weight:500; font-size:22px; color:rgba(255,255,255,0.9); }
.hk-panel { position:absolute; left:0; right:0; top:720px; bottom:0; background:#0B0E14; padding:50px 60px 80px; display:flex; flex-direction:column; align-items:flex-start; }
.hk-masthead { display:flex; align-items:center; gap:13px; margin-bottom:42px; opacity:0; }
.hk-logo { width:52px; height:52px; flex:none; } .hk-logo img { display:block; width:100%; height:100%; }
.hk-mw { font-weight:800; font-size:30px; letter-spacing:0.01em; color:#fff; }
.hk-sep { width:2px; height:34px; background:rgba(255,255,255,0.35); margin:0 6px; flex:none; }
.hk-bbh { width:48px; height:52px; flex:none; } .hk-bbh img { display:block; width:100%; height:100%; }
.hk-bbw { font-weight:700; font-size:26px; letter-spacing:0.01em; color:rgba(255,255,255,0.92); }
.hk-badge { display:inline-flex; align-items:center; gap:12px; padding:8px 18px 8px 8px; border-radius:100px; border:1.5px solid rgba(255,90,31,0.85); background:rgba(255,90,31,0.1); margin-bottom:34px; opacity:0; }
.hk-badge .rg { width:30px; height:30px; border-radius:50%; border:3px solid #FF5A1F; display:flex; align-items:center; justify-content:center; flex:none; }
.hk-badge .rg .dot { width:7px; height:7px; border-radius:50%; background:#FF5A1F; }
.hk-badge span.lbl { font-weight:500; font-size:22px; letter-spacing:0.03em; color:#fff; white-space:nowrap; }
.hk-name-wrap { overflow:hidden; padding-top:26px; margin-top:-26px; padding-bottom:20px; margin-bottom:-20px; } .hk-name-wrap + .hk-name-wrap { padding-top:64px; margin-top:-56px; }
.hk-name { font-weight:900; font-size:118px; line-height:1.14; letter-spacing:-0.02em; color:#FF5A1F; white-space:nowrap; }
.hk-name.w { color:#fff; font-size:70px; line-height:1.18; }
.hk-tags { display:flex; flex-direction:column; gap:24px; margin-top:40px; }
.hk-tag { display:flex; align-items:center; font-weight:800; font-size:42px; line-height:1.2; color:#FF5A1F; opacity:0; } .hk-tag.warn { color:#FF4438; }
.hk-tag .dot { display:inline-block; width:16px; height:16px; border-radius:50%; background:currentColor; margin-right:18px; flex:none; }
"""
frames['01-hook'] = frame('01-hook', HOOK_CSS, """
<div class="hk-photo"><img src="assets/img/article-hero.jpg" alt=""></div>
<div class="hk-credit">Ảnh: Dân Trí, sân bay dịp Tết Dương lịch</div>
<div class="hk-panel">
  <div class="hk-masthead"><div class="hk-logo"><img src="public/logo.png" alt=""></div><div class="hk-mw">Tin Tức Số</div><div class="hk-sep"></div><div class="hk-bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></div><div class="hk-bbw">Bot Bán Hàng</div></div>
  <div class="hk-badge"><span class="rg"><span class="dot"></span></span><span class="lbl">Nguồn: Nghị định 453/2026, VnExpress · 2/1/2027</span></div>
  <div class="hk-name-wrap"><div class="hk-name w" id="hk-name1">Tự ý mở cửa máy bay</div></div>
  <div class="hk-name-wrap"><div class="hk-name" id="hk-name2">phạt tới<br>40 triệu đồng</div></div>
  <div class="hk-tags">
    <div class="hk-tag" id="hk-t1"><span class="dot"></span>Áp dụng từ 15/2/2027</div>
    <div class="hk-tag warn" id="hk-t2"><span class="dot"></span>Mức phạt dành cho cá nhân</div>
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



# ================= style 3-ticker-tape (index 2) =================
CB = """
.abs { position:absolute; opacity:0; }
.tape { position:absolute; left:0; right:0; height:96px; border-top:3px solid #FF5A1F; border-bottom:3px solid #FF5A1F; background:#121724; overflow:hidden; opacity:0; }
.tape .win { position:absolute; left:290px; right:0; top:0; bottom:0; overflow:hidden; }
.tape .run { position:absolute; left:0; top:0; height:90px; line-height:90px; white-space:nowrap; font-weight:700; font-size:34px; }
.tape .live { position:absolute; left:0; top:0; bottom:0; width:280px; white-space:nowrap; padding-left:64px; background:#121724; display:flex; align-items:center; gap:14px; font-weight:900; font-size:30px; letter-spacing:0.08em; color:#FF5A1F; z-index:2; }
.tape .live i { width:18px; height:18px; border-radius:50%; background:#FF4438; }
.rule { position:absolute; left:64px; width:952px; height:3px; background:rgba(255,90,31,0.75); opacity:0; }
.spark { position:absolute; overflow:visible; }
.spark path { fill:none; stroke:#FF5A1F; stroke-width:4; stroke-linejoin:round; stroke-dasharray:100 100; stroke-dashoffset:100; opacity:0; }
.ch { opacity:0; }
.tri { position:absolute; width:0; height:0; border-left:17px solid transparent; border-right:17px solid transparent; border-bottom:28px solid #FF5A1F; }
.tri.red { border-bottom-color:#FF4438; }
"""


def typed(txt):
    return ' '.join('<span style="white-space:nowrap">' + ''.join(f'<span class="ch">{c}</span>' for c in w) + '</span>' for w in txt.split(' '))


def type_on(sel, t, step=0.022):
    return f"    tl.to('{sel} .ch',{{opacity:1,duration:0.01,ease:'none',stagger:{step}}},{max(0.05, t):.2f});\n"


def tape(tid, y, text):
    return f'<div class="tape" id="{tid}" style="top:{y}px" data-layout-allow-overflow><div class="live" data-layout-allow-overlap><i id="{tid}d"></i>TIN MỚI</div><div class="win"><div class="run" id="{tid}r" data-layout-allow-overflow data-layout-allow-overlap>{text}</div></div></div>'


def tape_js(tid, t, d):
    return fade('#' + tid, t, y=0) + f"    tl.fromTo('#{tid}r',{{x:0}},{{x:{-70 * d:.0f},duration:{d:.2f},ease:'none'}},{t:.2f});\n    tl.fromTo('#{tid}d',{{opacity:1}},{{opacity:0.25,duration:0.5,ease:'sine.inOut',repeat:{int(d // 0.5) - 1},yoyo:true}},{t:.2f});\n"


# ---------------- 02 WHAT: ảnh nền mờ + headline + dải tin + văn bản gốc ----------------
t_bh = find(2, 'ban'); t_453 = find(2, '453'); t_hl = find(2, 'hiệu'); t_thay = find(2, 'thay')
T2 = '<span class="o" data-layout-allow-overlap>Nghị định 453/2026/NĐ-CP</span> &nbsp;·&nbsp; Xử phạt vi phạm hành chính hàng không dân dụng &nbsp;·&nbsp; <span class="o" data-layout-allow-overlap>Ban hành 25/12/2026</span> &nbsp;·&nbsp; Hiệu lực 15/2/2027'
frames['02-what'] = frame('02-what', CB + """
#w-bg { position:absolute; inset:0; overflow:hidden; opacity:0; } #w-bg img { width:100%; height:100%; object-fit:cover; filter:blur(7px); } #w-sh { position:absolute; inset:0; background:rgba(11,14,20,0.87); }
#w-h { left:64px; right:40px; top:366px; font-weight:900; font-size:76px; line-height:1.18; letter-spacing:-0.02em; }
#w-d { left:64px; top:730px; width:952px; height:329px; background:#fff; } #w-d img { object-fit:cover; object-position:50% 0%; }
#w-e { left:64px; top:1087px; width:952px; height:389px; }
#w-e .l { position:absolute; left:40px; top:34px; font-weight:700; font-size:34px; color:rgba(255,255,255,0.85); } #w-e .n { position:absolute; left:36px; top:78px; font-weight:900; font-size:150px; line-height:1.1; letter-spacing:-0.04em; color:#FF5A1F; white-space:nowrap; }
#w-e .s { left:40px; right:30px; top:258px; padding-top:20px; border-top:2px solid rgba(255,255,255,0.14); font-weight:600; font-size:31px; line-height:1.35; color:rgba(255,255,255,0.88); }
""", f"""
<div id="w-bg"><img src="assets/img/article-2.jpg" alt=""></div><div id="w-sh"></div>
<div class="kick" id="w-k"><span class="bar"></span>Quy định mới</div>
<div class="abs" id="w-h">Mức phạt mới khi<br>đi máy bay</div>
{tape('w-t', 606, T2)}
<div class="imgcard" id="w-d"><img src="assets/img/nghi-dinh.jpg" alt=""><div class="credit">Ảnh: Cổng TTĐT Chính phủ</div></div>
<div class="card" id="w-e"><div class="l">Có hiệu lực từ</div><div class="n">15/2/2027</div><div class="abs s" id="w-s">Thay Nghị định 162/2018. Trước ngày này, mức phạt hiện hành vẫn được áp dụng.</div></div>
""", "    tl.fromTo('#w-bg',{opacity:0},{opacity:1,duration:0.4,ease:'none'},0);\n" + fade('#w-k', 0.05, x=-16, y=0) + fade('#w-h', 0.15, 0.5, y=30) + tape_js('w-t', 0.5, FD[1] - 0.6)
    + slide('#w-d', t_453 - 0.3) + slide('#w-e', t_hl - 0.4) + fade('#w-s', t_thay - 0.2))
sfx += [('whoosh-short.mp3', FS[1] - 0.1, 0.5, 0.28), ('pop.mp3', FS[1] + t_453 - 0.2, 0.4, 0.22), ('pop.mp3', FS[1] + t_hl - 0.3, 0.4, 0.24)]

# ---------------- 03 FACTS: terminal, typewriter ----------------
t_5 = find(3, '5')
FT = [find(3, 'Một'), find(3, 'Hai'), find(3, 'Ba', 1)]
FC = [('Hút thuốc trên máy bay', 'Kể cả thuốc lá điện tử', '3–5'), ('Không theo hướng dẫn tổ bay', 'Về trật tự, an ninh, an toàn', '1–3'), ('Dùng trái phép thiết bị', 'Trang bị, thiết bị trên tàu bay', '1–3')]
fb, fj = '', ''
for k, (h, n, old) in enumerate(FC):
    y = 290 + k * 266
    fb += (f'<div class="fl" style="top:{y}px"><div class="pr abs" id="f{k}p">&gt;</div><div class="ft" id="f{k}t">{typed(h)}</div><div class="fn abs" id="f{k}n">{n}</div>'
           f'<div class="fo abs" id="f{k}o">Trước đây {old} triệu</div><div class="fv abs" id="f{k}v">5–10 triệu</div></div>')
    t = FT[k] - 0.1
    fj += fade(f'#f{k}p', t, 0.15, y=0) + type_on(f'#f{k}t', t + 0.05) + fade(f'#f{k}n', t + 0.7) + fade(f'#f{k}o', t + 0.9) + pop(f'#f{k}v', t + 1.1, 0.4)
frames['03-facts'] = frame('03-facts', CB + """
#f-w { left:64px; top:366px; width:952px; height:1110px; overflow:hidden; }
#f-w .hd { position:absolute; left:0; right:0; top:0; height:74px; background:rgba(255,255,255,0.05); } #f-w .hd i { position:absolute; top:27px; width:20px; height:20px; border-radius:50%; background:#FF5A1F; }
#f-s { left:40px; right:30px; top:104px; display:flex; align-items:baseline; gap:24px; } #f-s b { font-weight:900; font-size:112px; line-height:1.1; letter-spacing:-0.03em; color:#FF5A1F; white-space:nowrap; } #f-s span { font-weight:700; font-size:38px; }
.fl { position:absolute; left:0; right:0; height:266px; border-top:2px solid rgba(255,255,255,0.13); }
.pr { left:40px; top:28px; font-weight:900; font-size:48px; line-height:1.2; color:#FF5A1F; }
.ft { position:absolute; left:92px; right:20px; top:30px; font-weight:800; font-size:46px; line-height:1.2; white-space:nowrap; }
.fn { left:92px; top:94px; font-weight:600; font-size:30px; color:rgba(255,255,255,0.75); }
.fo { left:92px; top:172px; font-weight:600; font-size:32px; color:rgba(255,255,255,0.75); } .fv { right:40px; top:150px; padding:10px 26px; border-radius:14px; background:#FF5A1F; color:#1a0800; font-weight:900; font-size:42px; }
""", f"""
<div class="kick" id="f-k"><span class="bar"></span>Ba lỗi hành khách cần nhớ</div>
<div class="card" id="f-w"><div class="hd"><i style="left:36px"></i><i style="left:68px;background:#59607a"></i><i style="left:100px;background:#59607a"></i></div>
<div class="abs" id="f-s"><b>5–10</b><span>triệu đồng mỗi lỗi</span></div>{fb}</div>
""", fade('#f-k', 0.05, x=-16, y=0) + slide('#f-w', 0.1) + pop('#f-s', t_5 - 0.3, 0.4) + fj)
sfx += [('whoosh-short.mp3', FS[2] - 0.1, 0.5, 0.25)] + [('click-soft.mp3', FS[2] + t - 0.1, 0.3, 0.3) for t in FT]

# ---------------- 04 DATA: mã + số giữa 2 vạch + thanh khoảng phạt theo tỉ lệ ----------------
t_cu = find(4, 'cũ'); t_10 = find(4, '10'); t_moi = find(4, 'mới'); t_30 = find(4, '30'); t_gap = find(4, 'gấp')
PX = 872 / 40
def rng(rid, y, lab, a, b, hot):
    c = '#FF5A1F' if hot else '#59607a'
    return (f'<div class="abs rl{" o" if hot else ""}" id="{rid}l" style="top:{y}px">{lab}</div><div class="abs rv{" o" if hot else ""}" id="{rid}v" style="top:{y - 8}px">{a}–{b} triệu</div>'
            f'<div class="rt" style="top:{y + 68}px"></div><div class="rb" id="{rid}b" style="top:{y + 68}px;left:{40 + a * PX:.0f}px;width:{(b - a) * PX:.0f}px;background:{c}"></div>')
frames['04-data'] = frame('04-data', CB + """
#d-c { left:64px; top:362px; font-weight:900; font-size:58px; letter-spacing:0.05em; } 
#d-n { left:56px; top:464px; font-weight:900; font-size:330px; line-height:1; letter-spacing:-0.05em; color:#FF5A1F; white-space:nowrap; }
#d-u { left:520px; top:520px; font-weight:800; font-size:58px; line-height:1.2; } #d-u small { display:block; margin-top:14px; font-weight:600; font-size:32px; color:rgba(255,255,255,0.8); }
#d-u small#d-o, #d-u small#d-v { position:absolute; left:0; top:122px; margin:0; white-space:nowrap; } #d-u small#d-v { opacity:0; color:#FF5A1F; }
#d-b { left:64px; top:862px; width:952px; height:450px; }
.rl { left:40px; font-weight:800; font-size:36px; } .rv { right:40px; font-weight:900; font-size:46px; }
.rt { position:absolute; left:40px; width:872px; height:56px; border-radius:10px; background:rgba(255,255,255,0.07); } .rb { position:absolute; height:56px; border-radius:10px; opacity:0; }
.ax { position:absolute; top:396px; font-weight:600; font-size:24px; color:rgba(255,255,255,0.7); }
#d-x { left:64px; top:1340px; width:952px; height:136px; border-color:rgba(255,68,56,0.8); } #d-x .t { position:absolute; left:120px; top:0; bottom:0; display:flex; align-items:center; font-weight:800; font-size:42px; }
""", f"""
<div class="kick" id="d-k"><span class="bar"></span>Mức tăng đáng chú ý</div>
<div class="abs" id="d-c">TỰ Ý MỞ CỬA MÁY BAY</div><div class="rule" id="d-r1" style="top:450px"></div>
<div class="abs" id="d-n">20</div><div class="abs" id="d-u">triệu đồng<small>mức phạt cao nhất</small><small id="d-o">theo quy định cũ</small><small id="d-v" class="o">áp dụng từ 15/2/2027</small></div>
<div class="rule" id="d-r2" style="top:818px"></div>
<div class="card" id="d-b">{rng('a', 34, 'Quy định cũ', 10, 20, 0)}{rng('b', 214, 'Quy định mới', 30, 40, 1)}<span class="ax" style="left:40px">0</span><span class="ax" style="left:452px">20</span><span class="ax" style="left:820px">40 triệu</span></div>
<div class="card" id="d-x"><div class="tri red" style="left:48px;top:52px"></div><div class="t">Mức cao nhất tăng gấp đôi</div></div>
""", fade('#d-k', 0.05, x=-16, y=0) + fade('#d-c', 0.2, x=-24, y=0) + growx('#d-r1', 0.3) + growx('#d-r2', 0.5) + fade('#d-n', 0.8, 0.25, y=0) + fade('#d-u', 1.1)
    + slide('#d-b', t_cu - 0.7) + fade('#al', t_cu - 0.3) + growx('#ab', t_10 - 0.1, 0.6) + fade('#av', t_10 + 0.2)
    + smash(t_moi - 0.15) + fade('#bl', t_moi - 0.05) + growx('#bb', t_30 - 0.1, 0.7) + fade('#bv', t_30 + 0.3) + f"    tl.to('#d-o',{{opacity:0,duration:0.15}},{t_moi - 0.1:.2f});\n" + fade('#d-v', t_30) + count('#d-n', 20, 40, t_30, 0.9, 'n') + slide('#d-x', t_gap - 0.5))
sfx += [('whoosh-short.mp3', FS[3] - 0.1, 0.5, 0.25), ('pop.mp3', FS[3] + t_10, 0.4, 0.22), ('click-soft.mp3', FS[3] + t_moi - 0.15, 0.3, 0.34), ('impact-bass-1.mp3', FS[3] + t_30 + 0.7, 0.6, 0.34)]

# ---------------- 05 CONTEXT: đối chiếu văn bản gốc, sparkline chạy sau ----------------
t_nua = find(5, 'nửa'); t_dc = find(5, 'đối'); t_d3 = find(5, 'Điều'); t_danh = find(5, 'dành'); t_kg = find(5, 'không')
S = 952 / 1380
frames['05-context'] = frame('05-context', CB + """
#c-q { left:64px; top:366px; width:952px; height:236px; } #c-q .a { position:absolute; left:40px; top:30px; font-weight:800; font-size:44px; } #c-q .b { position:absolute; left:40px; top:104px; font-weight:900; font-size:86px; line-height:1.1; letter-spacing:-0.03em; color:rgba(255,255,255,0.72); white-space:nowrap; }
#c-x { position:absolute; left:32px; top:150px; width:560px; height:10px; border-radius:5px; background:#FF4438; opacity:0; }
#c-h { left:64px; top:636px; font-weight:800; font-size:38px; }
.doc { position:absolute; left:64px; width:952px; border-radius:14px; overflow:hidden; background:#fff; box-shadow:0 0 40px rgba(255,90,31,0.14); opacity:0; } .doc img { display:block; width:100%; height:100%; }
.hl { position:absolute; background:rgba(255,90,31,0.38); opacity:0; }
.cap2 { left:64px; right:40px; font-weight:700; font-size:32px; line-height:1.3; }
#c-z { left:64px; top:1192px; width:952px; height:284px; border-color:rgba(255,90,31,0.8); } #c-z .a { position:absolute; left:40px; top:30px; font-weight:800; font-size:40px; } #c-z .b { position:absolute; left:36px; top:92px; font-weight:900; font-size:116px; line-height:1.15; letter-spacing:-0.03em; color:#FF5A1F; white-space:nowrap; }
""", f"""
<svg class="spark" style="left:0;top:560px;width:1080px;height:800px" viewBox="0 0 1080 800" data-layout-allow-overflow><path id="c-sp" pathLength="100" d="M0 700L120 640L210 690L330 540L440 600L560 430L660 490L790 300L880 350L1080 90"/></svg>
<div class="kick" id="c-k"><span class="bar"></span>Đối chiếu văn bản gốc</div>
<div class="card" id="c-q"><div class="a">Cá nhân chỉ chịu một nửa?</div><div class="b">15–20 triệu</div><div id="c-x"></div></div>
<div class="abs" id="c-h">Điều 3, Nghị định 453/2026 ghi:</div>
<div class="doc" id="c-a" style="top:700px;height:{204 * S:.0f}px"><img src="assets/img/dieu3-a.jpg" alt=""><div class="hl" id="c-h1" style="left:118px;top:107px;width:302px;height:30px"></div></div>
<div class="abs cap2" id="c-c1" style="top:862px">Điểm a khoản 4 Điều 10: <span class="o">mở cửa tàu bay</span></div>
<div class="doc" id="c-b" style="top:942px;height:{160 * S:.0f}px"><img src="assets/img/dieu3-b.jpg" alt=""><div class="hl" id="c-h2" style="left:334px;top:9px;width:372px;height:30px"></div></div>
<div class="abs cap2" id="c-c2" style="top:1080px">Nhóm này là <span class="o">mức phạt đối với cá nhân</span></div>
<div class="card" id="c-z"><div class="a">Cá nhân chịu trọn khung phạt</div><div class="b">30–40 triệu</div></div>
""", fade('#c-k', 0.05, x=-16, y=0) + "    tl.fromTo('#c-sp',{opacity:0,strokeDashoffset:100},{opacity:0.16,strokeDashoffset:0,duration:3,ease:'power1.inOut'},0.2);\n" + slide('#c-q', 0.15) + fade('#c-h', t_dc - 0.1) + slide('#c-a', t_dc + 0.2) + growx('#c-h1', t_d3 + 0.3, 0.5) + fade('#c-c1', t_d3 + 0.5)
    + slide('#c-b', t_danh - 0.9) + growx('#c-h2', t_danh - 0.2, 0.5) + fade('#c-c2', t_danh) + growx('#c-x', t_kg - 0.5, 0.4) + pop('#c-z', t_kg - 0.15, 0.45))
sfx += [('whoosh-short.mp3', FS[4] - 0.1, 0.5, 0.25), ('click-soft.mp3', FS[4] + t_d3 + 0.3, 0.3, 0.3), ('click-soft.mp3', FS[4] + t_danh - 0.2, 0.3, 0.3), ('impact-bass-1.mp3', FS[4] + t_kg - 0.1, 0.6, 0.3)]

# ---------------- 06 IMPACT: dòng feed ----------------
IT = [find(6, 'Xúc'), find(6, 'Hành'), find(6, 'Tung')]; t_neu = find(6, 'nếu')
IC = [('Xúc phạm người khác', 'Cử chỉ, lời nói thô bạo trên máy bay', '7–10', ''), ('Hành hung', 'Tổ bay, hành khách hoặc người khác', '10–15', ''), ('Tung tin sai về bom', 'Có thể uy hiếp máy bay đang bay', '20–30', ' red')]
ib, ij = '', ''
for k, (h, n, v, r) in enumerate(IC):
    ib += (f'<div class="abs ir" id="i{k}" style="top:{104 + k * 268}px"><div class="tri{r}" style="left:36px;top:44px"></div><div class="ih">{h}</div><div class="in">{n}</div><div class="iv{" r" if r else " o"}"><b>{v}</b><i>triệu đồng</i></div></div>')
    ij += slide(f'#i{k}', IT[k] - 0.25, 0.45, y=0, x=80)
T6 = '<span class="o" data-layout-allow-overlap>Nghị định 453/2026</span> &nbsp;·&nbsp; Mức phạt đối với cá nhân &nbsp;·&nbsp; <span class="o" data-layout-allow-overlap>Điều 27: an ninh hàng không</span> &nbsp;·&nbsp; Hiệu lực 15/2/2027 &nbsp;·&nbsp; <span class="o" data-layout-allow-overlap>Nghị định 453/2026</span>'
frames['06-impact'] = frame('06-impact', CB + """
#i-w { left:64px; top:494px; width:952px; height:928px; overflow:hidden; } #i-w .hd { position:absolute; left:36px; top:30px; font-weight:700; font-size:32px; color:rgba(255,255,255,0.8); }
.ir { left:0; right:0; height:268px; border-top:2px solid rgba(255,255,255,0.14); }
.ih { position:absolute; left:92px; top:32px; font-weight:800; font-size:44px; line-height:1.2; white-space:nowrap; } .in { position:absolute; left:92px; top:92px; font-weight:600; font-size:28px; color:rgba(255,255,255,0.78); }
.iv { position:absolute; left:92px; right:36px; top:130px; display:flex; align-items:baseline; justify-content:flex-end; gap:20px; } .iv b { font-weight:900; font-size:100px; line-height:1.15; letter-spacing:-0.03em; } .iv i { font-style:normal; font-weight:700; font-size:34px; color:#fff; }
#i-f { left:64px; right:64px; top:1438px; text-align:center; font-weight:600; font-size:28px; color:rgba(255,255,255,0.85); }
""", f"""
<div class="kick" id="i-k"><span class="bar"></span>Lời nói, hành vi cũng bị phạt</div>
{tape('i-t', 366, T6)}
<div class="card" id="i-w"><div class="hd">Mức phạt với cá nhân</div>{ib}</div>
<div class="abs" id="i-f">Áp dụng khi chưa đến mức truy cứu trách nhiệm hình sự</div>
""", fade('#i-k', 0.05, x=-16, y=0) + tape_js('i-t', 0.15, FD[5] - 0.25) + slide('#i-w', 0.3) + ij + fade('#i-f', t_neu - 0.2))
sfx += [('whoosh-short.mp3', FS[5] - 0.1, 0.5, 0.25)] + [('pop.mp3', FS[5] + t - 0.1, 0.4, 0.24) for t in IT]

# ---------------- 07 CTA (fixed brand layout, orange) ----------------
t_bao = find(7, 'đủ'); t_hay = find(7, 'hay'); t_khep = find(7, 'cần'); t_hay2 = find(7, 'hãy')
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
  <div class="t-head"><div class="ln"><span id="t-h1">Tăng mức phạt:</span></div><div class="ln"><span id="t-h2"><span class="o">đã đủ răn đe</span></span></div><div class="ln"><span id="t-h3">hay <span class="r">cần cấm bay</span>?</span></div></div>
  <div class="t-sub" id="t-sub">Quy định mới về hành khách đi máy bay</div>
  <div class="t-opts">
    <div class="t-opt up" id="t-o1"><div class="emo"></div><div class="olab">Phạt tiền<br>đã đủ răn đe</div></div>
    <div class="t-vs" id="t-vs">VS</div>
    <div class="t-opt down" id="t-o2"><div class="emo"></div><div class="olab">Cần cấm bay<br>nhiều hơn</div></div>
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


rnd = mulberry32(20270102)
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
<div id="brand-anchor"><div id="ba-source"><span class="dot"></span><span>Nguồn: Nghị định 453/2026, VnExpress</span></div><div id="ba-brand"><span class="mark"><img src="public/logo.png" alt=""></span><span class="word">Tin Tức Số</span><span class="sep"></span><span class="bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></span></div></div>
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
