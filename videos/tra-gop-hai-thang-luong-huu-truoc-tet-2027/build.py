#!/usr/bin/env python3
"""Build index.html + 7 frames for tra-gop-hai-thang-luong-huu-truoc-tet-2027 (style 8-icon-grid).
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
.hk-photo img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:0 100%; transform-origin:0 100%; }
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
.hk-name { font-weight:900; font-size:112px; line-height:1.16; letter-spacing:-0.02em; color:#FF5A1F; white-space:nowrap; }
.hk-name.w { color:#fff; font-size:70px; line-height:1.18; }
.hk-tags { display:flex; flex-direction:column; gap:24px; margin-top:40px; }
.hk-tag { display:flex; align-items:center; font-weight:800; font-size:42px; line-height:1.2; color:#FF5A1F; opacity:0; } .hk-tag.warn { color:#FF4438; }
.hk-tag .dot { display:inline-block; width:16px; height:16px; border-radius:50%; background:currentColor; margin-right:18px; flex:none; }
"""
frames['01-hook'] = frame('01-hook', HOOK_CSS, """
<div class="hk-photo"><img src="assets/img/article-hero.jpg" alt=""></div>
<div class="hk-credit">Ảnh: Dân Trí</div>
<div class="hk-panel">
  <div class="hk-masthead"><div class="hk-logo"><img src="public/logo.png" alt=""></div><div class="hk-mw">Tin Tức Số</div><div class="hk-sep"></div><div class="hk-bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></div><div class="hk-bbw">Bot Bán Hàng</div></div>
  <div class="hk-badge"><span class="rg"><span class="dot"></span></span><span class="lbl">Nguồn: Dân Trí · 28/12/2026</span></div>
  <div class="hk-name-wrap"><div class="hk-name w" id="hk-name1">Lương hưu, trợ cấp BHXH</div></div>
  <div class="hk-name-wrap"><div class="hk-name" id="hk-name2">Trả gộp 2 tháng</div></div>
  <div class="hk-tags">
    <div class="hk-tag" id="hk-t1"><span class="dot"></span>Nhận ngay kỳ tháng 1/2027</div>
    <div class="hk-tag warn" id="hk-t2"><span class="dot"></span>Không phải tiền thưởng Tết</div>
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



# ================= style 8-icon-grid (index 7) =================
IC = {
    'cal': '<rect x="8" y="13" width="48" height="43" rx="6"/><path d="M8 26H56M21 7V18M43 7V18"/>',
    'doc': '<path d="M15 7H39L51 19V57H15ZM39 7V19H51M23 31H43M23 40H43M23 49H35"/>',
    'mega': '<path d="M10 26V38H20L46 51V13L20 26ZM20 38L25 55H33L29 42M53 24V40"/>',
    'bank': '<path d="M7 25L32 9L57 25ZM13 25V48M25 25V48M39 25V48M51 25V48M7 55H57"/>',
    'cash': '<rect x="6" y="16" width="52" height="32" rx="5"/><circle cx="32" cy="32" r="8"/><path d="M15 25V25.100M49 39V39.100"/>',
    'home': '<path d="M7 31L32 9L57 31M14 26V55H50V26M27 55V40H37V55"/>',
    'gift': '<path d="M9 22H55V33H9ZM13 33V56H51V33M32 22V56M32 22C20 22 18 9 25 9C30 9 32 16 32 22C32 16 34 9 39 9C46 9 44 22 32 22"/>',
    'pin': '<path d="M32 58C20 44 13 35 13 26A19 19 0 0 1 51 26C51 35 44 44 32 58Z"/><circle cx="32" cy="26" r="7"/>',
    'mail': '<rect x="7" y="14" width="50" height="37" rx="5"/><path d="M8 18L32 36L56 18"/>',
    'flower': '<circle cx="32" cy="32" r="6"/><path d="M32 26C24 18 26 8 32 8S40 18 32 26M38 30C41 19 52 18 54 24S47 35 38 30M36 37C47 38 50 48 45 52S33 47 36 37M28 37C31 47 24 55 19 52S17 38 28 37M26 30C17 35 8 30 10 24S23 19 26 30"/>',
    'users': '<circle cx="24" cy="22" r="10"/><path d="M6 54C6 41 14 37 24 37S42 41 42 54M41 13A10 10 0 0 1 41 32M47 38C54 40 58 45 58 54"/>',
    'pen': '<path d="M12 7H38L48 17V29M12 7V57H28M20 25H38M20 35H30M36 55L38 46L54 30L61 37L45 53Z"/>',
}


def ic(n, px, color='#FF5A1F', sw=4):
    return f'<svg class="ig" viewBox="0 0 64 64" style="width:{px}px;height:{px}px;stroke:{color};stroke-width:{sw}">{IC[n]}</svg>'


GRID = """
.abs { position:absolute; opacity:0; }
.ig { display:block; fill:none; stroke-linecap:round; stroke-linejoin:round; overflow:visible; }
.ibox { display:flex; align-items:center; justify-content:center; border-radius:26px; background:rgba(255,90,31,0.12); border:2px solid rgba(255,90,31,0.45); }
.tile { display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; }
.hot { border-color:rgba(255,90,31,0.75); }
"""


def box(n, px, inner, color='#FF5A1F'):
    return f'<div class="ibox" style="width:{px}px;height:{px}px">{ic(n, inner, color)}</div>'


def pulse(sel, t):
    return f"    tl.fromTo('{sel}',{{scale:0.7}},{{scale:1,duration:0.5,ease:'back.out(2)'}},{max(0.05, t):.2f});\n"


def count2(sel, b, t, d=1.0):
    return (f"    (function(){{var o={{v:0}};var el=document.querySelector('{sel}');tl.to(o,{{v:{b},duration:{d},ease:'power2.out',"
            f"onUpdate:function(){{el.textContent=o.v.toFixed(2).replace('.',',');}}}},{t:.2f});}})();\n")


# ---------------- 02 WHAT: photo + two source tiles + T1/T2 merged into one payment ----------------
t_cv = find(2, 'công'); t_gop = find(2, 'gộp'); t_1 = find(2, '1'); t_2 = find(2, '2'); t_ct = find(2, 'chỉ')
frames['02-what'] = frame('02-what', GRID + """
#w-img { left:64px; width:952px; top:370px; height:440px; } #w-img img { object-position:50% 40%; }
#w-m { left:64px; width:952px; top:838px; height:286px; }
.mt { position:absolute; top:34px; width:218px; height:218px; border-radius:24px; background:rgba(255,255,255,0.05); border:2px solid rgba(255,255,255,0.22); display:flex; flex-direction:column; align-items:center; justify-content:center; opacity:0; }
.mt b { font-weight:900; font-size:42px; margin-top:12px; white-space:nowrap; } .op { position:absolute; top:96px; width:60px; text-align:center; font-weight:900; font-size:72px; line-height:1; color:#FF5A1F; opacity:0; }
#w-o { left:602px; width:316px; border-color:#FF5A1F; background:#FF5A1F; color:#1a0800; } #w-o b { font-size:46px; margin-top:4px; } #w-o span { font-weight:700; font-size:30px; }
.src { top:1152px; width:462px; height:328px; } .src .t { margin-top:16px; font-weight:900; font-size:40px; white-space:nowrap; } .src .s { margin-top:8px; font-weight:600; font-size:28px; line-height:1.3; color:rgba(255,255,255,0.85); }
""", f"""
<div class="kick" id="w-k"><span class="bar"></span>Chuyện gì xảy ra</div>
<div class="imgcard" id="w-img"><img id="w-i" src="assets/img/article-2.jpg" alt=""><div class="credit">Ảnh: Dân Trí</div></div>
<div class="card hot" id="w-m"><div class="mt" id="w-a" style="left:34px">{ic('cal', 92, '#FFFFFF')}<b>Tháng 1</b></div><div class="op" id="w-p" style="left:260px">+</div><div class="mt" id="w-b" style="left:322px">{ic('cal', 92, '#FFFFFF')}<b>Tháng 2</b></div><div class="op" id="w-e" style="left:541px">=</div><div class="mt" id="w-o">{ic('cash', 88, '#1a0800')}<b>Một lần</b><span>kỳ tháng 1/2027</span></div></div>
<div class="card tile src" id="w-s1" style="left:64px">{box('doc', 116, 72)}<div class="t">5652/BHXH-TCKT</div><div class="s">Công văn của Bảo hiểm<br>xã hội Việt Nam</div></div>
<div class="card tile src" id="w-s2" style="left:554px">{box('mega', 116, 72)}<div class="t">43/CT-TTg</div><div class="s">Chỉ thị về tổ chức Tết,<br>ban hành 26/12/2026</div></div>
""", fade('#w-k', 0.05, x=-16, y=0) + slide('#w-img', 0.1, y=50) + f"    tl.fromTo('#w-i',{{scale:1}},{{scale:1.06,duration:{FD[1] - 0.4:.2f},ease:'none',transformOrigin:'60% 40%'}},0.2);\n"
    + slide('#w-s1', t_cv - 0.1, y=50) + slide('#w-m', t_gop - 0.3, y=40) + pop('#w-a', t_1 - 0.35, 0.4) + fade('#w-p', t_1 + 0.1, 0.25, y=0) + pop('#w-b', t_2 - 0.3, 0.4)
    + fade('#w-e', t_2 + 0.25, 0.25, y=0) + pop('#w-o', t_2 + 0.45, 0.45) + slide('#w-s2', t_ct - 0.1, y=50))
sfx += [('whoosh-short.mp3', FS[1] - 0.1, 0.5, 0.28), ('pop.mp3', FS[1] + t_cv, 0.4, 0.22), ('click-soft.mp3', FS[1] + t_2 + 0.5, 0.3, 0.3), ('pop.mp3', FS[1] + t_ct, 0.4, 0.22)]

# ---------------- 03 FACTS: three ways to receive, icon tiles (2 + 1 wide) ----------------
t_f1 = find(3, 'người'); t_f2 = find(3, 'người', 1); t_f3 = find(3, 'người', 2); t_nh = find(3, 'nhà')
frames['03-facts'] = frame('03-facts', GRID + """
.ft { top:370px; width:462px; height:600px; padding:0 20px; } .ft .t { margin-top:34px; font-weight:900; font-size:50px; line-height:1.14; } .ft .s { margin-top:16px; font-weight:600; font-size:32px; line-height:1.34; color:rgba(255,255,255,0.86); }
#f3 { left:64px; width:952px; top:998px; height:482px; } #f3 .ibox { position:absolute; left:44px; top:111px; } #f3 .tx { position:absolute; left:348px; right:30px; top:0; bottom:0; display:flex; flex-direction:column; justify-content:center; }
#f3 .t { font-weight:900; font-size:60px; line-height:1.12; margin-top:10px; } #f3 .s { font-weight:600; font-size:35px; line-height:1.36; margin-top:18px; color:rgba(255,255,255,0.9); }
""", f"""
<div class="kick" id="f-k"><span class="bar"></span>Ba cách nhận tiền</div>
<div class="card tile ft" id="f1" style="left:64px">{box('bank', 236, 142)}<div class="t">Tài khoản</div><div class="s">Tiền vào thẳng<br>ngân hàng, gộp<br>cả hai tháng</div></div>
<div class="card tile ft" id="f2" style="left:554px">{box('cash', 236, 142)}<div class="t">Tiền mặt</div><div class="s">Tại điểm chi trả,<br>theo lịch địa phương<br>thông báo</div></div>
<div class="card hot" id="f3">{box('home', 260, 158)}<div class="tx"><div class="lab">Không thể đi nhận</div><div class="t o">Chi trả tại nhà</div><div class="s">Dành cho người già yếu,<br>neo đơn, ốm đau, bệnh tật</div></div></div>
""", fade('#f-k', 0.05, x=-16, y=0) + slide('#f1', t_f1 - 0.15, y=50) + pulse('#f1 .ibox', t_f1) + slide('#f2', t_f2 - 0.15, y=50) + pulse('#f2 .ibox', t_f2)
    + slide('#f3', t_f3 - 0.2, y=50) + pulse('#f3 .ibox', t_f3) + f"    tl.to('#f3 .ibox',{{keyframes:[{{scale:1.07,duration:0.2,ease:'power2.out'}},{{scale:1,duration:0.3,ease:'power2.inOut'}}]}},{t_nh:.2f});\n")
sfx += [('whoosh-short.mp3', FS[2] - 0.1, 0.5, 0.25), ('pop.mp3', FS[2] + t_f1, 0.4, 0.22), ('pop.mp3', FS[2] + t_f2, 0.4, 0.22), ('pop.mp3', FS[2] + t_f3, 0.4, 0.24)]

# ---------------- 04 DATA: two small tiles -> one big tile, then "not a bonus" ----------------
t_7 = find(4, '7'); t_neu = find(4, 'nếu'); t_15 = find(4, '15'); t_tuy = find(4, 'tuy'); t_ma = find(4, 'mà')
frames['04-data'] = frame('04-data', GRID + """
.sm { top:370px; width:440px; height:256px; } .sm .r1 { display:flex; align-items:center; gap:18px; } .sm .r1 span { font-weight:700; font-size:32px; } .sm .n { font-weight:900; font-size:92px; line-height:1.1; margin-top:8px; } .sm .u { font-weight:600; font-size:28px; color:rgba(255,255,255,0.8); }
#d-pl { left:504px; width:72px; top:452px; text-align:center; font-weight:900; font-size:80px; line-height:1; color:#FF5A1F; }
#d-b { left:64px; width:952px; top:656px; height:500px; border-color:#FF5A1F; box-shadow:0 0 70px rgba(255,90,31,0.28); }
#d-b .l { font-weight:800; font-size:38px; } #d-b .n { font-weight:900; font-size:230px; line-height:1.04; letter-spacing:-0.04em; color:#FF5A1F; } #d-b .u { font-weight:800; font-size:50px; } #d-b .x { margin-top:14px; font-weight:500; font-size:27px; color:rgba(255,255,255,0.78); }
#d-w { left:64px; width:952px; top:1186px; height:294px; border-color:rgba(255,68,56,0.75); } #d-w .gb { position:absolute; left:44px; top:47px; width:200px; height:200px; border-radius:26px; background:rgba(255,68,56,0.1); border:2px solid rgba(255,68,56,0.5); display:flex; align-items:center; justify-content:center; }
#d-r { position:absolute; left:-8px; top:93px; width:216px; height:10px; transform:rotate(-38deg); } #d-x { width:216px; height:10px; border-radius:5px; background:#FF4438; opacity:0; }
#d-w .t { position:absolute; left:290px; top:62px; right:20px; font-weight:900; font-size:50px; line-height:1.15; white-space:nowrap; } #d-w .s { left:290px; top:144px; right:24px; font-weight:600; font-size:35px; line-height:1.34; }
""", f"""
<div class="kick" id="d-k"><span class="bar"></span>Nhận gộp là bao nhiêu</div>
<div class="card tile sm" id="d-1" style="left:64px"><div class="r1">{ic('cal', 56)}<span>Tháng 1</span></div><div class="n" id="d-n1">0,00</div><div class="u">triệu đồng, mức bình quân</div></div>
<div class="abs" id="d-pl">+</div>
<div class="card tile sm" id="d-2" style="left:576px"><div class="r1">{ic('cal', 56)}<span>Tháng 2</span></div><div class="n" id="d-n2">0,00</div><div class="u">triệu đồng, mức bình quân</div></div>
<div class="card tile" id="d-b"><div class="l">Một lần nhận gộp</div><div class="n" id="d-n">0,00</div><div class="u">triệu đồng</div><div class="x">Ví dụ do kênh tự tính theo lương hưu bình quân 7,46 triệu/tháng</div></div>
<div class="card" id="d-w"><div class="gb">{ic('gift', 122, '#FF4438')}<div id="d-r"><div id="d-x"></div></div></div><div class="t">Không phải <span class="r">thưởng Tết</span></div><div class="abs s" id="d-s">Là lương hưu <b class="o">tháng 2</b><br>được trả sớm</div></div>
""", fade('#d-k', 0.05, x=-16, y=0) + slide('#d-1', 0.3, y=40) + count2('#d-n1', 7.46, t_7 - 0.2, 0.9) + slide('#d-2', t_7 + 1.0, y=40) + count2('#d-n2', 7.46, t_7 + 1.1, 0.8) + fade('#d-pl', t_7 + 1.0, 0.3, y=0)
    + slide('#d-b', t_neu - 0.1, y=60) + count2('#d-n', 14.92, t_15 - 1.0, 1.2)
    + f"    tl.to('#d-n',{{keyframes:[{{scale:1.06,duration:0.16,ease:'power2.out'}},{{scale:1,duration:0.24,ease:'power2.inOut'}}]}},{t_15 + 0.25:.2f});\n"
    + smash(t_tuy - 0.06) + slide('#d-w', t_tuy, y=60) + growx('#d-x', t_tuy + 0.9, 0.35) + fade('#d-s', t_ma - 0.05))
sfx += [('whoosh-short.mp3', FS[3] - 0.1, 0.5, 0.25), ('impact-bass-1.mp3', FS[3] + t_15 + 0.2, 0.6, 0.32), ('click-soft.mp3', FS[3] + t_tuy - 0.06, 0.3, 0.3)]

# ---------------- 05 CONTEXT: 2x2 dashboard of dates ----------------
t_5 = find(5, 'tài'); t_tm = find(5, 'tiền', 1); t_bd = find(5, 'bưu'); t_mg = find(5, 'mùng')
G4 = [('bank', 'Vào tài khoản', 'Ngày 5', 'chậm nhất', t_5), ('pin', 'Điểm tập trung', '2 – 10', 'nhận tiền mặt', t_tm), ('mail', 'Tại bưu điện', 'Từ 11', 'nhận tiền mặt', t_bd), ('flower', 'Mùng 1 Tết', '6/2/2027', 'Tết Đinh Mùi', t_mg)]
gb, gj = '', ''
for k, (i, l, n, u, t) in enumerate(G4):
    last = k == 3
    gb += (f'<div class="card tile g4{" gl" if last else ""}" id="g{k}" style="left:{64 + (k % 2) * 490}px;top:{370 + (k // 2) * 462}px">'
           + (f'<div class="ibox" style="width:136px;height:136px;background:rgba(26,8,0,0.12);border-color:rgba(26,8,0,0.45)">{ic(i, 88, "#1a0800")}</div>' if last else box(i, 136, 84))
           + f'<div class="l">{l}</div><div class="n">{n}</div><div class="u">{u}</div></div>')
    gj += slide(f'#g{k}', t - 0.15, d=0.4, y=40) + pulse(f'#g{k} .ibox', t)
frames['05-context'] = frame('05-context', GRID + """
.g4 { width:462px; height:434px; } .g4 .l { margin-top:20px; font-weight:700; font-size:34px; } .g4 .n { margin-top:2px; font-weight:900; font-size:88px; line-height:1.15; letter-spacing:-0.02em; color:#FF5A1F; white-space:nowrap; } .g4 .u { font-weight:600; font-size:30px; color:rgba(255,255,255,0.82); }
.gl .n { font-size:78px !important; } .gl { background:#FF5A1F; border-color:#FF5A1F; } .gl .l, .gl .n, .gl .u { color:#1a0800; }
#g-n { left:64px; width:952px; top:1294px; height:186px; display:flex; align-items:center; gap:30px; padding:0 40px; } #g-n .ig { flex:none; } #g-n .x { font-weight:600; font-size:28px; white-space:nowrap; line-height:1.36; }
""", f"""
<div class="kick" id="g-k"><span class="bar"></span>Lịch chi trả hằng tháng</div>
{gb}
<div class="card" id="g-n">{ic('mega', 92)}<div class="x">Ngày cụ thể của kỳ tháng 1/2027:<br><span class="o" style="font-weight:800">bảo hiểm xã hội, bưu điện địa phương thông báo</span></div></div>
""", fade('#g-k', 0.05, x=-16, y=0) + gj + slide('#g-n', t_mg + 1.5, y=40))
sfx += [('whoosh-short.mp3', FS[4] - 0.1, 0.5, 0.25)] + [('pop.mp3', FS[4] + g[4], 0.4, 0.22) for g in G4[:3]] + [('click-soft.mp3', FS[4] + t_mg, 0.3, 0.3)]

# ---------------- 06 IMPACT: pictogram tile (true scale) + authorisation tile ----------------
t_3 = find(6, '3'); t_luat = find(6, 'luật'); t_12 = find(6, '12'); t_hl = find(6, 'hiệu')
ppl = ''.join(f'<svg class="pp" viewBox="0 0 20 30"{" style=" + chr(34) + "clip-path:inset(0 70% 0 0)" + chr(34) if k == 35 else ""}><circle cx="10" cy="6" r="5"/><path d="M1 30V20C1 14 5 13 10 13S19 14 19 20V30Z"/></svg>' for k in range(36))
frames['06-impact'] = frame('06-impact', GRID + """
.im { top:370px; width:462px; height:1110px; text-align:center; } .im > .ibox { position:absolute; left:131px; top:44px; }
.im .l { position:absolute; left:0; right:0; top:272px; font-weight:700; font-size:33px; }
#i-n { position:absolute; left:0; right:0; top:320px; font-weight:900; font-size:136px; line-height:1.1; letter-spacing:-0.03em; color:#FF5A1F; } #i-u { position:absolute; left:0; right:0; top:478px; font-weight:800; font-size:31px; white-space:nowrap; line-height:1.3; }
#i-g { position:absolute; left:49px; top:602px; width:364px; display:grid; grid-template-columns:repeat(6,1fr); gap:14px 24px; } .pp { width:40px; height:54px; fill:#FF5A1F; opacity:0; } #i-c { position:absolute; left:0; right:0; top:1036px; font-weight:500; font-size:26px; color:rgba(255,255,255,0.8); }
#i-o { position:absolute; left:61px; width:340px; top:350px; height:150px; border-radius:20px; background:rgba(255,255,255,0.05); display:flex; flex-direction:column; align-items:center; justify-content:center; } #i-o b { font-weight:900; font-size:62px; line-height:1.1; } #i-o span { font-weight:600; font-size:28px; }
#i-st { position:absolute; left:20px; top:52px; width:300px; height:8px; border-radius:4px; background:#FF4438; opacity:0; }
#i-ar { left:206px; top:528px; width:50px; height:90px; } #i-w { left:31px; width:400px; top:646px; height:218px; border-radius:20px; background:#FF5A1F; color:#1a0800; display:flex; flex-direction:column; align-items:center; justify-content:center; } #i-w b { white-space:nowrap; font-weight:900; font-size:39px; line-height:1.16; } #i-w span { margin-top:8px; font-weight:700; font-size:28px; }
#i-d { left:20px; right:20px; top:904px; } #i-d b { display:block; font-weight:900; font-size:62px; line-height:1.2; color:#FF5A1F; } #i-d span { font-weight:600; font-size:28px; line-height:1.35; display:block; }
""", f"""
<div class="kick" id="i-k"><span class="bar"></span>Ai liên quan, gì thay đổi</div>
<div class="card im" id="i1" style="left:64px">{box('users', 200, 122)}<div class="l">Ước tính năm 2026</div><div id="i-n">0,00</div><div id="i-u">triệu người hưởng<br>lương hưu, trợ cấp BHXH</div><div id="i-g">{ppl}</div><div id="i-c">Mỗi hình: 100.000 người</div></div>
<div class="card im hot" id="i2" style="left:554px">{box('pen', 200, 122)}<div class="l">Giấy ủy quyền nhận hộ</div><div id="i-o"><b>12 tháng</b><span>thời hạn tối đa cũ</span><div id="i-st"></div></div>
<svg class="abs ig" id="i-ar" viewBox="0 0 50 90" style="stroke:#FF5A1F;stroke-width:8"><path d="M25 6V80M6 60L25 82L44 60"/></svg>
<div class="abs" id="i-w"><b>Theo thỏa thuận</b><span>giữa hai bên ủy quyền</span></div><div class="abs" id="i-d"><span>Hiệu lực từ</span><b>1/3/2027</b><span>Luật BHXH sửa đổi</span></div></div>
""", fade('#i-k', 0.05, x=-16, y=0) + slide('#i1', 0.2, y=0, x=-80) + count2('#i-n', 3.53, t_3 - 0.3, 1.0)
    + f"    tl.fromTo('.pp',{{opacity:0}},{{opacity:1,duration:0.2,stagger:0.045,ease:'power1.out'}},{t_3 + 0.2:.2f});\n"
    + smash(t_luat - 0.06) + slide('#i2', t_luat, y=0, x=80) + growx('#i-st', t_12 - 0.1, 0.4) + fade('#i-ar', t_12 + 0.5, y=-20) + pop('#i-w', t_12 + 0.8) + fade('#i-d', t_hl - 0.1))
sfx += [('whoosh-short.mp3', FS[5] - 0.1, 0.5, 0.25), ('pop.mp3', FS[5] + t_3, 0.4, 0.22), ('click-soft.mp3', FS[5] + t_luat - 0.06, 0.3, 0.3), ('pop.mp3', FS[5] + t_12 + 0.8, 0.4, 0.22)]

# ---------------- 07 CTA (fixed brand layout, orange) ----------------
t_bao = find(7, 'chủ'); t_hay = find(7, 'hay'); t_khep = find(7, 'dễ'); t_hay2 = find(7, 'hãy')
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
  <div class="t-head"><div class="ln"><span id="t-h1">Nhận gộp lương hưu:</span></div><div class="ln"><span id="t-h2"><span class="o">chủ động sắm Tết</span></span></div><div class="ln"><span id="t-h3">hay <span class="r">dễ hụt sau Tết</span>?</span></div></div>
  <div class="t-sub" id="t-sub">Tháng 1 và tháng 2/2027, trong một kỳ chi trả</div>
  <div class="t-opts">
    <div class="t-opt up" id="t-o1"><div class="emo"></div><div class="olab">Chủ động hơn<br>khi sắm Tết</div></div>
    <div class="t-vs" id="t-vs">VS</div>
    <div class="t-opt down" id="t-o2"><div class="emo"></div><div class="olab">Dễ hụt chi tiêu<br>sau Tết</div></div>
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


def mulberry32(seed):
    def r():
        nonlocal seed
        seed = (seed + 0x6D2B79F5) & 0xFFFFFFFF
        t = seed
        t = ((t ^ (t >> 15)) * (1 | t)) & 0xFFFFFFFF
        t = (t + (((t ^ (t >> 7)) * (61 | t)) & 0xFFFFFFFF) ^ t) & 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296
    return r


rnd = mulberry32(20261228)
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
