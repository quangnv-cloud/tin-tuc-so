#!/usr/bin/env python3
"""Build index.html + 7 frames for gia-xang-dau-tang-hai-nac-tu-1-1-2027 (style 1-card-and-bar).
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
.hk-photo img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:0% 100%; transform-origin:0% 100%; }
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
.hk-name { font-weight:900; font-size:118px; line-height:1.14; letter-spacing:-0.02em; color:#FF5A1F; white-space:nowrap; }
.hk-name.w { color:#fff; font-size:70px; line-height:1.18; }
.hk-tags { display:flex; flex-direction:column; gap:24px; margin-top:40px; }
.hk-tag { display:flex; align-items:center; font-weight:800; font-size:42px; line-height:1.2; color:#FF5A1F; opacity:0; } .hk-tag.warn { color:#FF4438; }
.hk-tag .dot { display:inline-block; width:16px; height:16px; border-radius:50%; background:currentColor; margin-right:18px; flex:none; }
"""
frames['01-hook'] = frame('01-hook', HOOK_CSS, """
<div class="hk-photo"><img src="assets/img/article-hero.jpg" alt=""></div>
<div class="hk-credit">Ảnh: VnExpress</div>
<div class="hk-panel">
  <div class="hk-masthead"><div class="hk-logo"><img src="public/logo.png" alt=""></div><div class="hk-mw">Tin Tức Số</div><div class="hk-sep"></div><div class="hk-bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></div><div class="hk-bbw">Bot Bán Hàng</div></div>
  <div class="hk-badge"><span class="rg"><span class="dot"></span></span><span class="lbl">Nguồn: VnExpress · 31/12/2026</span></div>
  <div class="hk-name-wrap"><div class="hk-name w" id="hk-name1">Giá xăng tăng</div></div>
  <div class="hk-name-wrap"><div class="hk-name" id="hk-name2">hai lần chỉ<br>trong 9 tiếng</div></div>
  <div class="hk-tags">
    <div class="hk-tag" id="hk-t1"><span class="dot"></span>Xăng E10: 20.795 đồng/lít</div>
    <div class="hk-tag warn" id="hk-t2"><span class="dot"></span>VAT trở lại 10% từ 0h 1/1/2027</div>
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



# ================= style 1-card-and-bar (index 0) =================
CB = """
.abs { position:absolute; opacity:0; }
.bar { transform-origin:50% 100%; }
.num { position:absolute; left:32px; top:32px; width:64px; height:64px; border-radius:16px; border:2px solid rgba(255,90,31,0.7); display:flex; align-items:center; justify-content:center; font-weight:800; font-size:28px; color:#FF5A1F; }
.note { font-weight:500; font-size:25px; color:rgba(255,255,255,0.72); }
"""

# ---------------- 02 WHAT: ảnh + thẻ "9 tiếng" nối 2 mốc giá ----------------
t_9 = find(2, '9'); t_15 = find(2, '15'); t_x = find(2, 'xăng'); t_d = find(2, 'diesel')
frames['02-what'] = frame('02-what', CB + """
#w-img { left:64px; top:366px; width:952px; height:500px; } #w-img img { object-position:50% 10%; }
#w-c { left:64px; top:894px; width:952px; height:290px; }
.wt { position:absolute; top:34px; width:330px; } .wt i { display:block; font-style:normal; font-weight:700; font-size:28px; color:rgba(255,255,255,0.75); } .wt b { display:block; margin-top:4px; font-weight:900; font-size:84px; line-height:1.1; letter-spacing:-0.02em; } .wt u { display:block; margin-top:10px; text-decoration:none; font-weight:600; font-size:29px; line-height:1.3; color:rgba(255,255,255,0.85); }
#w-l { position:absolute; left:352px; top:128px; width:248px; height:8px; border-radius:4px; background:#FF5A1F; opacity:0; } #w-9 { left:352px; width:248px; top:58px; text-align:center; font-weight:900; font-size:46px; color:#FF5A1F; }
.wd { top:1212px; width:462px; height:268px; } .wd .a { position:absolute; left:36px; top:32px; font-weight:700; font-size:31px; } .wd .b { position:absolute; left:32px; top:80px; font-weight:900; font-size:100px; line-height:1.1; letter-spacing:-0.03em; white-space:nowrap; } .wd .c { position:absolute; left:36px; top:204px; font-weight:600; font-size:28px; color:rgba(255,255,255,0.78); }
""", """
<div class="kick" id="w-k"><span class="bar"></span>Chuyện gì xảy ra</div>
<div class="imgcard" id="w-img"><img id="w-i" src="assets/img/article-2.jpg" alt=""><div class="credit">Ảnh: Dân Trí</div></div>
<div class="card" id="w-c"><div class="wt" style="left:40px"><i>Lần 1 · 31/12/2026</i><b>15h</b><u>Kỳ điều hành<br>cuối năm</u></div><div id="w-l"></div><div class="abs" id="w-9">9 tiếng</div><div class="wt" style="left:630px"><i>Lần 2 · 1/1/2027</i><b class="o">0h</b><u>Áp lại thuế<br>VAT 10%</u></div></div>
<div class="card wd" id="w-1" style="left:64px"><div class="a">Xăng E5, E10 lúc 15h</div><div class="b o">+241đ</div><div class="c">E5 mỗi lít · E10: +273đ</div></div>
<div class="card wd" id="w-2" style="left:554px"><div class="a">Dầu diesel lúc 15h</div><div class="b">−845đ</div><div class="c">mỗi lít, trước khi áp VAT</div></div>
""", fade('#w-k', 0.05, x=-16, y=0) + slide('#w-img', 0.1, 0.55) + f"    tl.fromTo('#w-i',{{scale:1}},{{scale:1.05,duration:{FD[1] - 0.4:.2f},ease:'none'}},0.2);\n"
    + slide('#w-c', 0.5) + growx('#w-l', t_9 - 0.5, 0.7) + pop('#w-9', t_9) + slide('#w-1', t_x - 0.3) + slide('#w-2', t_d - 0.4))
sfx += [('whoosh-short.mp3', FS[1] - 0.1, 0.5, 0.28), ('pop.mp3', FS[1] + t_9, 0.4, 0.24), ('pop.mp3', FS[1] + t_x - 0.2, 0.4, 0.2), ('click-soft.mp3', FS[1] + t_d - 0.3, 0.3, 0.3)]

# ---------------- 03 FACTS: 3 thẻ giá, mỗi thẻ 1 cột chồng giá 15h + phần VAT ----------------
FT = [find(3, 'E5'), find(3, 'E10'), find(3, 'diesel')]
FC = [('Xăng E5 RON92', 18144, 1814), ('Xăng E10 RON95-III', 18904, 1891), ('Dầu diesel 0.05S', 21512, 2152)]
dot = lambda v: f'{v:,}'.replace(',', '.')
fb, fj = '', ''
for k, (l, p, v) in enumerate(FC):
    hp, hv = p / 23664 * 262, v / 23664 * 262
    fb += (f'<div class="card fc" id="f{k}" style="top:{366 + k * 376}px"><div class="num">{k + 1}</div><div class="fl">{l}</div>'
           f'<div class="fv{" o" if k < 3 else ""}"><span id="fn{k}">{dot(p)}</span><small>đồng/lít</small></div>'
           f'<div class="abs fs" id="fs{k}">Tăng <b class="o">{dot(v)}đ</b> khi áp VAT 10%</div>'
           f'<div class="cb" id="cp{k}" style="bottom:46px;height:{hp:.0f}px;background:#59607a"></div><div class="cb" id="cv{k}" style="bottom:{46 + hp + 4:.0f}px;height:{hv:.0f}px;background:#FF5A1F"></div></div>')
    fj += slide(f'#f{k}', FT[k] - 0.4, 0.45) + grow(f'#cp{k}', FT[k] - 0.1, 0.5) + count(f'#fn{k}', p, p + v, FT[k] + 0.5, 0.9) + grow(f'#cv{k}', FT[k] + 0.5, 0.5) + fade(f'#fs{k}', FT[k] + 1.0)
frames['03-facts'] = frame('03-facts', CB + """
.fc { left:64px; width:952px; height:356px; }
.fl { position:absolute; left:120px; top:42px; font-weight:800; font-size:36px; } .fv { position:absolute; left:32px; top:118px; font-weight:900; font-size:128px; line-height:1.05; letter-spacing:-0.03em; white-space:nowrap; } .fv small { margin-left:16px; font-weight:700; font-size:34px; letter-spacing:0; color:rgba(255,255,255,0.8); }
.fs { left:36px; top:280px; font-weight:600; font-size:33px; } .fs b { font-weight:900; }
.cb { position:absolute; right:52px; width:112px; border-radius:8px; opacity:0; }
""", f"""
<div class="kick" id="f-k"><span class="bar"></span>Giá tối đa từ 0h ngày 1/1/2027</div>
{fb}
""", fade('#f-k', 0.05, x=-16, y=0) + fj)
sfx += [('whoosh-short.mp3', FS[2] - 0.1, 0.5, 0.25)] + [('pop.mp3', FS[2] + t + 0.5, 0.4, 0.22) for t in FT]

# ---------------- 04 DATA: số chính + 3 cột cộng dồn ----------------
t_2164 = find(4, '2'); t_e5 = find(4, 'E5'); t_ds = find(4, 'diesel')
DC = [('Xăng E10', 2164, t_2164 + 0.2, 1), ('Xăng E5', 2055, t_e5, 0), ('Dầu diesel', 1307, t_ds, 0)]
db, dj = '', ''
for k, (l, v, t, hot) in enumerate(DC):
    h = v / 2164 * 430; x = 60 + k * 296
    db += (f'<div class="dc" id="c{k}" style="left:{x}px;height:{h:.0f}px;background:{"#FF5A1F" if hot else "#59607a"}"></div>'
           f'<div class="abs dv{" o" if hot else ""}" id="v{k}" style="left:{x - 20}px;bottom:{94 + h + 10:.0f}px">+{dot(v)}đ</div><div class="dl" style="left:{x - 20}px">{l}</div>')
    dj += grow(f'#c{k}', t - 0.1, 0.7) + fade(f'#v{k}', t + 0.4, 0.3, y=10)
frames['04-data'] = frame('04-data', CB + """
#d-l { left:64px; right:40px; top:352px; font-weight:800; font-size:44px; }
#d-n { left:54px; top:424px; font-weight:900; font-size:230px; line-height:1; letter-spacing:-0.04em; color:#FF5A1F; white-space:nowrap; }
#d-u { left:64px; top:672px; right:40px; font-weight:700; font-size:40px; }
#d-c { left:64px; top:768px; width:952px; height:712px; } #d-c .h { position:absolute; left:40px; top:32px; font-weight:800; font-size:34px; }
#d-c .ax { position:absolute; left:40px; right:40px; bottom:92px; height:2px; background:rgba(255,255,255,0.3); }
.dc { position:absolute; bottom:94px; width:240px; border-radius:16px 16px 0 0; opacity:0; } .dv { width:280px; text-align:center; font-weight:900; font-size:50px; } .dl { position:absolute; bottom:32px; width:280px; text-align:center; font-weight:700; font-size:33px; }
""", f"""
<div class="kick" id="d-k"><span class="bar"></span>Cộng cả hai lần</div>
<div class="abs" id="d-l">Mỗi lít xăng E10 đắt thêm</div><div class="abs" id="d-n">+<span id="d-m">0</span></div><div class="abs" id="d-u">đồng, so với giá ngày 24/12/2026</div>
<div class="card" id="d-c"><div class="h">Mức tăng mỗi lít sau hai lần</div><div class="ax"></div>{db}</div>
""", fade('#d-k', 0.05, x=-16, y=0) + fade('#d-l', 0.2) + fade('#d-n', t_2164 - 1.1, 0.25, y=0) + count('#d-m', 0, 2164, t_2164 - 1.0, 1.2) + fade('#d-u', 0.7) + slide('#d-c', 0.9) + dj)
sfx += [('whoosh-short.mp3', FS[3] - 0.1, 0.5, 0.25), ('impact-bass-1.mp3', FS[3] + t_2164 + 0.1, 0.6, 0.34), ('pop.mp3', FS[3] + t_e5, 0.4, 0.2), ('pop.mp3', FS[3] + t_ds, 0.4, 0.2)]

# ---------------- 05 CONTEXT: bảng 4 dòng thuế ----------------
t_vat = find(5, 'gia'); t_dung = find(5, 'dừng'); t_rg = find(5, 'Riêng'); t_nk = find(5, 'nhập'); t_mt = find(5, 'bảo'); t_tt = find(5, 'tiêu'); t_31 = find(5, 'hết')
ROW = [('Thuế nhập khẩu ưu đãi', '0%', t_nk), ('Thuế bảo vệ môi trường', '0 đồng', t_mt), ('Thuế tiêu thụ đặc biệt (xăng)', '0%', t_tt)]
rb = ''.join(f'<div class="abs rw" id="r{k}" style="top:{104 + k * 106}px"><span>{l}</span><b>{v}</b></div>' for k, (l, v, _) in enumerate(ROW))
frames['05-context'] = frame('05-context', CB + """
#c-img { left:64px; top:366px; width:952px; height:320px; } #c-img img { object-position:50% 28%; }
#c-v { left:64px; top:710px; width:952px; height:286px; border-color:rgba(255,90,31,0.7); } #c-v .a { position:absolute; left:40px; top:34px; font-weight:800; font-size:36px; }
#c-1 { left:40px; top:112px; width:380px; height:134px; border-radius:16px; background:rgba(255,255,255,0.08); } #c-2 { left:532px; top:112px; width:380px; height:134px; border-radius:16px; background:#FF5A1F; color:#1a0800; }
#c-1 i, #c-2 i { position:absolute; left:26px; top:18px; font-style:normal; font-weight:700; font-size:25px; } #c-1 b, #c-2 b { position:absolute; left:26px; top:50px; font-weight:900; font-size:52px; line-height:1.2; white-space:nowrap; }
#c-a { left:446px; top:148px; } #c-a svg { display:block; width:60px; height:60px; }
#c-t { left:64px; top:1020px; width:952px; height:460px; } #c-t .h { position:absolute; left:40px; top:34px; font-weight:800; font-size:34px; }
.rw { left:40px; right:40px; height:106px; display:flex; align-items:center; justify-content:space-between; border-bottom:2px solid rgba(255,255,255,0.12); font-weight:600; font-size:36px; } .rw b { font-weight:900; font-size:52px; }
#r2 { border-bottom:none; }
""", f"""
<div class="kick" id="c-k"><span class="bar"></span>Vì sao tăng</div>
<div class="imgcard" id="c-img"><img src="assets/img/article-3.jpg" alt=""><div class="credit">Ảnh: Tuổi Trẻ</div></div>
<div class="card" id="c-v"><div class="a">Thuế giá trị gia tăng (VAT)</div><div class="abs" id="c-1"><i>Đến hết 31/12/2026</i><b>Không chịu</b></div><div class="abs" id="c-a"><svg viewBox="0 0 60 60"><path d="M4 30H50M34 12L52 30L34 48" fill="none" stroke="#FF5A1F" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/></svg></div><div class="abs" id="c-2"><i>Từ 1/1/2027</i><b>10%</b></div></div>
<div class="card" id="c-t"><div class="h">Vẫn giữ <span class="o">đến hết 31/3/2027</span></div>{rb}</div>
""", fade('#c-k', 0.05, x=-16, y=0) + slide('#c-img', 0.1) + slide('#c-v', 0.7) + fade('#c-1', t_vat - 1.2) + fade('#c-a', t_dung - 0.3, 0.3, x=-20, y=0) + pop('#c-2', t_dung)
    + smash(t_rg - 0.06) + slide('#c-t', t_rg, 0.45) + ''.join(fade(f'#r{k}', t - 0.1, x=-24, y=0) for k, (_, _, t) in enumerate(ROW)))
sfx += [('whoosh-short.mp3', FS[4] - 0.1, 0.5, 0.25), ('pop.mp3', FS[4] + t_dung, 0.4, 0.24), ('click-soft.mp3', FS[4] + t_rg - 0.06, 0.3, 0.32)]

# ---------------- 06 IMPACT: 2 thẻ lớn + cột so sánh khu vực ----------------
t_4 = find(6, '8'); t_40 = find(6, '86'); t_th = find(6, 'Theo'); t_vn = find(6, 'Việt')
CO = [('Việt Nam', 18631, 'Việt', 1), ('Campuchia', 25007, 'Campuchia', 0), ('Thái Lan', 29253, 'Thái', 0), ('Trung Quốc', 32612, 'Trung', 0), ('Lào', 41892, 'Lào', 0)]
ib, ij = '', ''
for k, (l, v, w, hot) in enumerate(CO):
    t = find(6, w); y = 104 + k * 88
    ib += f'<div class="cl" style="top:{y}px">{l}</div><div class="cbx" id="b{k}" style="top:{y}px;width:{v / 41892 * 480:.0f}px;background:{"#FF5A1F" if hot else "#59607a"}"></div><div class="abs cv{" o" if hot else ""}" id="u{k}" style="top:{y}px;left:{270 + v / 41892 * 480:.0f}px">{dot(v)}</div>'
    ij += growx(f'#b{k}', t - 0.1, 0.5) + fade(f'#u{k}', t + 0.25, 0.3, y=0)
frames['06-impact'] = frame('06-impact', CB + """
.ic { top:366px; width:462px; height:460px; } .ic svg { position:absolute; left:36px; top:34px; width:112px; height:84px; } .ic .a { position:absolute; left:36px; top:142px; font-weight:700; font-size:33px; line-height:1.3; } .ic .b { position:absolute; left:32px; top:246px; font-weight:900; font-size:92px; line-height:1.15; letter-spacing:-0.03em; white-space:nowrap; } .ic .c { position:absolute; left:36px; top:376px; font-weight:600; font-size:28px; color:rgba(255,255,255,0.78); }
#i-c { left:64px; top:850px; width:952px; height:630px; } #i-c .h { position:absolute; left:40px; top:34px; font-weight:800; font-size:34px; }
.cl { position:absolute; left:40px; height:66px; line-height:66px; font-weight:700; font-size:32px; } .cbx { position:absolute; left:250px; height:66px; border-radius:8px; opacity:0; } .cv { height:66px; line-height:66px; font-weight:900; font-size:40px; white-space:nowrap; }
#i-n { position:absolute; left:40px; right:20px; top:552px; }
""", f"""
<div class="kick" id="i-k"><span class="bar"></span>Tính ra mỗi lần đổ xăng</div>
<div class="card ic" id="i-1" style="left:64px"><svg viewBox="0 0 112 84" fill="none" stroke="#FF5A1F" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"><circle cx="20" cy="62" r="16"/><circle cx="92" cy="62" r="16"/><path d="M20 62L40 36H72L92 62M72 36L64 12H80"/></svg><div class="a">Xe máy, 4 lít E10<br>tốn thêm gần</div><div class="b o">8.700đ</div><div class="c">4 × 2.164 đồng</div></div>
<div class="card ic" id="i-2" style="left:554px"><svg viewBox="0 0 112 84" fill="none" stroke="#FF5A1F" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"><path d="M16 64H6V42L24 36L38 14H76L92 36L106 42V64H96M44 64H68"/><circle cx="30" cy="66" r="13"/><circle cx="82" cy="66" r="13"/></svg><div class="a">Ô tô, 40 lít E10<br>tốn thêm hơn</div><div class="b o">86.000đ</div><div class="c">40 × 2.164 đồng</div></div>
<div class="card" id="i-c"><div class="h">Giá xăng ngày 24/12/2026 (đồng/lít)</div>{ib}<div class="note" id="i-n">Theo Bộ Tài chính; một số nước có trợ giá, khống chế giá.<br>Chi phí mỗi lần đổ: kênh tự tính, so với giá 24/12.</div></div>
""", fade('#i-k', 0.05, x=-16, y=0) + slide('#i-1', 0.3) + slide('#i-2', t_40 - 1.6) + slide('#i-c', t_th - 0.2) + ij)
sfx += [('whoosh-short.mp3', FS[5] - 0.1, 0.5, 0.25), ('pop.mp3', FS[5] + t_4, 0.4, 0.22), ('pop.mp3', FS[5] + t_40, 0.4, 0.22), ('click-soft.mp3', FS[5] + t_th - 0.1, 0.3, 0.3)]

# ---------------- 07 CTA (fixed brand layout, orange) ----------------
t_bao = find(7, 'hợp'); t_hay = find(7, 'hay'); t_khep = find(7, 'kéo'); t_hay2 = find(7, 'hãy')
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
  <div class="t-head"><div class="ln"><span id="t-h1">VAT xăng dầu 10%:</span></div><div class="ln"><span id="t-h2"><span class="o">hợp lý</span>, hay nên</span></div><div class="ln"><span id="t-h3"><span class="r">kéo dài ưu đãi</span>?</span></div></div>
  <div class="t-sub" id="t-sub">Áp dụng từ 0h ngày 1/1/2027</div>
  <div class="t-opts">
    <div class="t-opt up" id="t-o1"><div class="emo"></div><div class="olab">Hợp lý, nên<br>thu trở lại</div></div>
    <div class="t-vs" id="t-vs">VS</div>
    <div class="t-opt down" id="t-o2"><div class="emo"></div><div class="olab">Nên kéo dài<br>ưu đãi thuế</div></div>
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


rnd = mulberry32(20261231)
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
<div id="brand-anchor"><div id="ba-source"><span class="dot"></span><span>Nguồn: VnExpress, Tuổi Trẻ, Dân Trí</span></div><div id="ba-brand"><span class="mark"><img src="public/logo.png" alt=""></span><span class="word">Tin Tức Số</span><span class="sep"></span><span class="bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></span></div></div>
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
