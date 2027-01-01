#!/usr/bin/env python3
"""Build index.html + 7 frames for lich-thien-van-2027-viet-nam-xem-duoc-gi (style 2-chip-and-leaderboard).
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
<div class="hk-credit">Ảnh trăng tròn: VnExpress</div>
<div class="hk-panel">
  <div class="hk-masthead"><div class="hk-logo"><img src="public/logo.png" alt=""></div><div class="hk-mw">Tin Tức Số</div><div class="hk-sep"></div><div class="hk-bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></div><div class="hk-bbw">Bot Bán Hàng</div></div>
  <div class="hk-badge"><span class="rg"><span class="dot"></span></span><span class="lbl">Nguồn: VnExpress · 1/1/2027</span></div>
  <div class="hk-name-wrap"><div class="hk-name w" id="hk-name1">Bầu trời 2027: nhật thực</div></div>
  <div class="hk-name-wrap"><div class="hk-name" id="hk-name2">dài tới<br>6 phút 23 giây</div></div>
  <div class="hk-tags">
    <div class="hk-tag" id="hk-t1"><span class="dot"></span>TP.HCM thấy được một phần</div>
    <div class="hk-tag warn" id="hk-t2"><span class="dot"></span>Chỉ hơn 20 phút để xem</div>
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



# ================= style 2-chip-and-leaderboard (index 1) =================
CB = """
.abs { position:absolute; opacity:0; }
.chip { position:absolute; border-radius:30px; border:3px solid rgba(255,90,31,0.8); background:rgba(18,23,36,0.72); box-shadow:0 0 40px rgba(255,90,31,0.14); opacity:0; }
.chip.red { border-color:rgba(255,68,56,0.85); }
.chip .a { position:absolute; left:36px; font-weight:700; font-size:31px; line-height:1.3; }
.chip .b { position:absolute; left:34px; font-weight:900; line-height:1.1; letter-spacing:-0.03em; white-space:nowrap; }
.chip .c { position:absolute; left:36px; font-weight:600; font-size:29px; line-height:1.35; color:rgba(255,255,255,0.82); }
.wm { position:absolute; font-weight:900; line-height:0.8; letter-spacing:-0.06em; color:#fff; opacity:0; white-space:nowrap; }
.chip svg { position:absolute; overflow:visible; }
"""


def wm(sel, t=0.05):
    return f"    tl.fromTo('{sel}',{{opacity:0,y:40}},{{opacity:0.09,y:0,duration:0.9,ease:'power2.out'}},{t:.2f});\n"


METEOR = '<g stroke="{c}" stroke-linecap="round"><path d="M20 84L96 14" stroke-width="7"/><path d="M70 112L120 66" stroke-width="5" opacity="0.7"/><path d="M4 40L36 10" stroke-width="4" opacity="0.5"/></g><circle cx="18" cy="86" r="10" fill="{c}"/>'

# ---------------- 02 WHAT: ảnh + 2 chip số liệu + chip sao băng ----------------
t_933 = find(2, '9'); t_147 = find(2, '147'); t_mua = find(2, 'mưa')
frames['02-what'] = frame('02-what', CB + """
#w-img { left:64px; top:366px; width:952px; height:470px; } #w-img img { object-position:30% 30%; }
.w2 { top:864px; width:464px; height:280px; } .w2 .a { top:32px; } .w2 .b { top:86px; font-size:104px; } .w2 .c { top:212px; }
#w-3 { left:64px; top:1172px; width:952px; height:300px; } #w-3 .a { top:38px; left:250px; } #w-3 .b { top:88px; left:248px; font-size:76px; } #w-3 .c { top:190px; left:250px; } #w-3 svg { left:62px; top:78px; width:140px; height:130px; }
""", """
<div class="kick" id="w-k"><span class="bar"></span>Mở màn ngày 3/1/2027</div>
<div class="imgcard" id="w-img"><img id="w-i" src="assets/img/article-2.jpg" alt=""><div class="credit">Ảnh: VnExpress</div></div>
<div class="chip w2" id="w-1" style="left:64px"><div class="a">Trái Đất gần Mặt Trời</div><div class="b o">9h33</div><div class="c">sáng 3/1, giờ Hà Nội</div></div>
<div class="chip w2" id="w-2" style="left:552px"><div class="a">Khoảng cách</div><div class="b">147,1</div><div class="c">triệu km, gần nhất năm</div></div>
<div class="chip" id="w-3"><svg viewBox="0 0 124 120" fill="none">""" + METEOR.format(c='#FF5A1F') + """</svg><div class="a">Mưa sao băng đầu năm</div><div class="b">Quadrantids</div><div class="c">Cực đại ngày 3/1. Nên tìm nơi trời tối,<br>tránh xa ánh đèn thành phố.</div></div>
""", fade('#w-k', 0.05, x=-16, y=0) + slide('#w-img', 0.1, 0.55) + f"    tl.fromTo('#w-i',{{scale:1}},{{scale:1.06,duration:{FD[1] - 0.4:.2f},ease:'none'}},0.2);\n"
    + slide('#w-1', t_933 - 0.4) + slide('#w-2', t_147 - 0.5) + slide('#w-3', t_mua - 0.3))
sfx += [('whoosh-short.mp3', FS[1] - 0.1, 0.5, 0.28), ('pop.mp3', FS[1] + t_933 - 0.2, 0.4, 0.24), ('pop.mp3', FS[1] + t_147 - 0.3, 0.4, 0.2), ('click-soft.mp3', FS[1] + t_mua - 0.2, 0.3, 0.3)]

# ---------------- 03 FACTS: watermark 2027 + 3 chip mốc ----------------
FT = [find(3, '22'), find(3, '5'), find(3, '14')]
IC = ['<circle cx="62" cy="60" r="52" fill="#FF5A1F"/><circle cx="44" cy="44" r="9" fill="#0B0E14" opacity="0.25"/><circle cx="78" cy="68" r="13" fill="#0B0E14" opacity="0.25"/><circle cx="52" cy="84" r="7" fill="#0B0E14" opacity="0.25"/>',
      METEOR.format(c='#FF5A1F'), METEOR.format(c='#FF5A1F')]
FC = [('22/1', 'Trăng tròn<br>lớn nhất năm', 'Cách Trái Đất 357.644 km<br>(trung bình: 384.472 km)'),
      ('5-6/5', 'Mưa sao băng<br>Eta Aquariids', 'Ánh trăng thuận lợi để quan sát'),
      ('14/12', 'Mưa sao băng<br>Geminids', 'Nhiều vệt sáng, dù trùng trăng tròn')]
fb, fj = '', ''
for k, (d, h, n) in enumerate(FC):
    fb += f'<div class="chip fc" id="f{k}" style="top:{366 + k * 374}px"><svg viewBox="0 0 124 120" fill="none">{IC[k]}</svg><div class="b o">{d}</div><div class="ft"><b>{h}</b><u>{n}</u></div></div>'
    fj += slide(f'#f{k}', FT[k] - 0.4, 0.5, y=0, x=70)
frames['03-facts'] = frame('03-facts', CB + """
#f-w { left:-10px; top:640px; font-size:470px; }
.fc { left:64px; width:952px; height:350px; } .fc svg { left:44px; top:40px; width:110px; height:106px; } .fc .b { top:194px; font-size:98px; }
.ft { position:absolute; left:392px; right:20px; top:0; bottom:0; display:flex; flex-direction:column; justify-content:center; } .ft b { font-weight:800; font-size:46px; line-height:1.2; } .ft u { margin-top:16px; text-decoration:none; font-weight:600; font-size:29px; line-height:1.35; color:rgba(255,255,255,0.82); }
""", f"""
<div class="wm" data-layout-allow-occlusion data-layout-allow-overflow id="f-w">2027</div>
<div class="kick" id="f-k"><span class="bar"></span>Ba mốc nên ghi vào lịch</div>
{fb}
""", fade('#f-k', 0.05, x=-16, y=0) + wm('#f-w') + fj)
sfx += [('whoosh-short.mp3', FS[2] - 0.1, 0.5, 0.25)] + [('pop.mp3', FS[2] + t - 0.2, 0.4, 0.22) for t in FT]

# ---------------- 04 DATA: số chính + bảng xếp hạng 4 lần nhật thực toàn phần ----------------
t_6 = find(4, '6'); t_24 = find(4, '2024'); t_26 = find(4, '2026'); t_2114 = find(4, '2114')
LB = [('2/8/2027', 383, '6p23s', t_6 + 0.3, 1), ('22/7/2028', 310, '5p10s', t_6 + 1.3, 0), ('8/4/2024', 268, '4p28s', t_24, 0), ('12/8/2026', 138, '2p18s', t_26, 0)]
lb, lj = '', ''
for k, (l, s, v, t, hot) in enumerate(LB):
    w = s / 383 * 440; y = 104 + k * 108
    lb += (f'<div class="abs lr{" o" if hot else ""}" id="l{k}" style="top:{y}px"><i>{k + 1}</i><span>{l}</span></div><div class="lb" id="b{k}" style="top:{y + 8}px;width:{w:.0f}px;background:{"#FF5A1F" if hot else "#59607a"}"></div>'
           f'<div class="abs lv{" o" if hot else ""}" id="v{k}" style="top:{y}px;left:{326 + w + 16:.0f}px">{v}</div>')
    lj += fade(f'#l{k}', t - 0.15, x=-24, y=0) + growx(f'#b{k}', t, 0.7) + fade(f'#v{k}', t + 0.5, 0.3, y=0)
frames['04-data'] = frame('04-data', CB + """
#d-w { left:380px; top:330px; font-size:640px; }
#d-l { left:64px; right:40px; top:356px; font-weight:800; font-size:44px; }
#d-n { left:56px; top:428px; font-weight:900; font-size:190px; line-height:1; letter-spacing:-0.04em; color:#FF5A1F; white-space:nowrap; } #d-n small { font-size:62px; letter-spacing:-0.01em; margin:0 22px 0 8px; color:#fff; }
#d-u { left:64px; top:634px; right:40px; font-weight:600; font-size:34px; color:rgba(255,255,255,0.85); }
#d-c { left:64px; top:716px; width:952px; height:552px; } #d-c .h { position:absolute; left:36px; top:32px; font-weight:800; font-size:33px; }
.lr { left:36px; height:84px; display:flex; align-items:center; font-weight:800; font-size:36px; } .lr i { font-style:normal; font-weight:900; font-size:44px; width:54px; }
.lb { position:absolute; left:326px; height:68px; border-radius:12px; opacity:0; } .lv { height:84px; line-height:84px; font-weight:900; font-size:42px; white-space:nowrap; }
#d-f { left:64px; top:1296px; width:952px; height:180px; } #d-f .b { top:36px; font-size:100px; } #d-f .t { position:absolute; left:330px; right:24px; top:0; bottom:0; display:flex; align-items:center; font-weight:700; font-size:36px; line-height:1.3; }
""", f"""
<div class="wm" data-layout-allow-occlusion data-layout-allow-overflow id="d-w">6</div>
<div class="kick" id="d-k"><span class="bar"></span>Tâm điểm: ngày 2/8/2027</div>
<div class="abs" id="d-l">Pha toàn phần dài nhất</div><div class="abs" id="d-n"><span id="d-m">6</span><small>phút</small><span id="d-s">0</span><small>giây</small></div><div class="abs" id="d-u">tại điểm che khuất lâu nhất trên Trái Đất</div>
<div class="chip" id="d-c"><div class="h">Nhật thực toàn phần 2024–2028</div>{lb}</div>
<div class="chip" id="d-f"><div class="b o">2114</div><div class="t">mới lại có lần nhật thực toàn phần dài như vậy</div></div>
""", fade('#d-k', 0.05, x=-16, y=0) + wm('#d-w') + fade('#d-l', 0.3) + fade('#d-n', t_6 - 0.35, 0.25, y=0) + count('#d-s', 0, 23, t_6 - 0.2, 1.1, 'n') + fade('#d-u', t_6 + 0.3) + slide('#d-c', t_6 - 0.5) + lj
    + smash(t_2114 - 0.55) + pop('#d-f', t_2114 - 0.45, 0.45))
sfx += [('whoosh-short.mp3', FS[3] - 0.1, 0.5, 0.25), ('impact-bass-1.mp3', FS[3] + t_6 + 0.6, 0.6, 0.34), ('pop.mp3', FS[3] + t_24, 0.4, 0.2), ('pop.mp3', FS[3] + t_26, 0.4, 0.2), ('click-soft.mp3', FS[3] + t_2114 - 0.55, 0.3, 0.32)]

# ---------------- 05 CONTEXT: ảnh Trái Đất + 2 chip vùng quan sát ----------------
t_tp = find(5, 'pha'); t_tbn = find(5, 'Tây'); t_con = find(5, 'Còn'); t_vn = find(5, 'Việt')
t_bp = find(5, 'Bắc'); t_td = find(5, 'Trung')
frames['05-context'] = frame('05-context', CB + """
#c-img { left:64px; top:366px; width:952px; height:400px; } #c-img img { object-position:50% 18%; }
#c-1 { left:64px; top:794px; width:952px; height:326px; } #c-1 .a { top:34px; font-size:34px; } #c-1 .b { top:84px; font-size:70px; }
.pl { top:200px; height:88px; padding:0 30px; border-radius:44px; background:#FF5A1F; color:#1a0800; font-weight:800; font-size:36px; line-height:88px; white-space:nowrap; }
#c-2 { left:64px; top:1148px; width:952px; height:326px; } #c-2 .a { top:34px; font-size:34px; } #c-2 .b { top:84px; font-size:70px; }
#c-3 { left:36px; right:36px; top:200px; height:88px; border-radius:44px; background:rgba(255,68,56,0.16); font-weight:800; font-size:36px; line-height:88px; text-align:center; }
""", """
<div class="kick" id="c-k"><span class="bar"></span>Nơi nào xem được</div>
<div class="imgcard" id="c-img"><img id="c-i" src="assets/img/article-3.jpg" alt=""><div class="credit">Ảnh: Roscosmos, qua VnExpress</div></div>
<div class="chip" id="c-1"><div class="a">Ngày 2/8 · Nhật thực toàn phần</div><div class="b">Pha toàn phần đi qua</div><div class="abs pl" id="c-p1" style="left:36px">Tây Ban Nha</div><div class="abs pl" id="c-p2" style="left:346px">Bắc Phi</div><div class="abs pl" id="c-p3" style="left:562px">Trung Đông</div></div>
<div class="chip red" id="c-2"><div class="a">Ngày 6/2 · Mùng 1 Tết</div><div class="b">Nhật thực hình khuyên</div><div class="abs" id="c-3">Việt Nam nằm ngoài vùng quan sát</div></div>
""", fade('#c-k', 0.05, x=-16, y=0) + slide('#c-img', 0.1) + f"    tl.fromTo('#c-i',{{scale:1}},{{scale:1.06,duration:{FD[4] - 0.4:.2f},ease:'none'}},0.2);\n" + slide('#c-1', t_tp - 0.3) + pop('#c-p1', t_tbn - 0.05, 0.35) + pop('#c-p2', t_bp - 0.05, 0.35) + pop('#c-p3', t_td - 0.05, 0.35)
    + slide('#c-2', t_con - 0.2) + fade('#c-3', t_vn - 0.1))
sfx += [('whoosh-short.mp3', FS[4] - 0.1, 0.5, 0.25), ('pop.mp3', FS[4] + t_tbn, 0.4, 0.22), ('click-soft.mp3', FS[4] + t_con - 0.1, 0.3, 0.3)]

# ---------------- 06 IMPACT: chip khung giờ TP.HCM + chip an toàn, watermark 2/8 ----------------
t_17 = find(6, '17'); t_18 = find(6, '18'); t_20 = find(6, '20'); t_lu = find(6, 'Lưu')
frames['06-impact'] = frame('06-impact', CB + """
#i-w { left:150px; top:420px; font-size:620px; }
#i-1 { left:64px; top:366px; width:952px; height:760px; overflow:hidden; } #i-1 .a { top:36px; font-size:36px; }
#i-g { left:0; top:96px; width:952px; height:320px; }
.tm { top:440px; } .tm b { display:block; font-weight:900; font-size:96px; line-height:1.05; letter-spacing:-0.03em; } .tm i { font-style:normal; font-weight:700; font-size:30px; color:rgba(255,255,255,0.85); }
#i-l { position:absolute; left:376px; width:200px; top:488px; height:10px; border-radius:5px; background:#FF5A1F; opacity:0; }
#i-20 { left:36px; right:36px; top:586px; height:82px; border-radius:41px; background:#FF5A1F; color:#1a0800; font-weight:900; font-size:42px; line-height:82px; text-align:center; } #i-n { position:absolute; left:36px; right:36px; top:680px; font-weight:500; font-size:24px; line-height:1.3; text-align:center; color:rgba(255,255,255,0.75); }
#i-2 { left:64px; top:1152px; width:952px; height:322px; } #i-2 svg { left:44px; top:84px; width:190px; height:150px; } #i-2 .b { left:282px; top:50px; font-size:58px; line-height:1.18; letter-spacing:-0.02em; } #i-2 .c { left:284px; top:206px; font-size:32px; }
""", """
<div class="wm" data-layout-allow-occlusion data-layout-allow-overflow id="i-w">2/8</div>
<div class="kick" id="i-k"><span class="bar"></span>Xem từ TP.HCM</div>
<div class="chip" id="i-1"><div class="a">Nhật thực một phần, chiều 2/8/2027</div>
<svg id="i-g" viewBox="0 0 952 320" fill="none"><defs><mask id="i-mk" maskUnits="userSpaceOnUse" x="300" y="0" width="352" height="320"><rect x="300" y="0" width="352" height="320" fill="#fff"/><circle id="i-m" cx="432" cy="314" r="97.5" fill="#000"/></mask></defs><g id="i-s"><circle cx="476" cy="120" r="92" fill="#FF5A1F" mask="url(#i-mk)"/></g><path d="M36 284H916" stroke="rgba(255,255,255,0.45)" stroke-width="4"/></svg>
<div class="abs tm" id="i-a" style="left:40px"><b class="o">17h55</b><i>bắt đầu bị che</i></div><div id="i-l"></div><div class="abs tm" id="i-b" style="left:606px"><b>18h17</b><i>Mặt Trời lặn</i></div>
<div class="abs" id="i-20">Chỉ hơn 20 phút để xem</div><div id="i-n">Mặt Trời rất thấp ở hướng tây.<br>Giờ gần đúng, kênh tự tính. Hình minh hoạ.</div></div>
<div class="chip red" id="i-2"><svg viewBox="0 0 190 150" fill="none" stroke="#FF4438" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"><rect x="8" y="52" width="74" height="54" rx="14"/><rect x="108" y="52" width="74" height="54" rx="14"/><path d="M82 70H108M8 62L2 40M182 62L188 40"/></svg><div class="b">Không nhìn thẳng<br>bằng mắt thường</div><div class="c">Phải dùng kính chuyên dụng<br>xem nhật thực</div></div>
""", fade('#i-k', 0.05, x=-16, y=0) + wm('#i-w') + slide('#i-1', 0.3)
    + f"    tl.fromTo('#i-m',{{attr:{{cx:432,cy:314}}}},{{attr:{{cx:389,cy:247}},duration:{t_20 - t_17 + 0.3:.2f},ease:'none'}},{t_17 - 0.1:.2f});\n    tl.fromTo('#i-s',{{y:0}},{{y:60,duration:{t_20 - t_17 + 0.3:.2f},ease:'none'}},{t_17 - 0.1:.2f});\n"
    + fade('#i-a', t_17 - 0.2) + growx('#i-l', t_17 + 0.8, max(0.6, t_18 - t_17 - 1.2)) + fade('#i-b', t_18 - 0.2) + pop('#i-20', t_20 - 0.5, 0.4) + slide('#i-2', t_lu - 0.1))
sfx += [('whoosh-short.mp3', FS[5] - 0.1, 0.5, 0.25), ('pop.mp3', FS[5] + t_17, 0.4, 0.22), ('pop.mp3', FS[5] + t_18, 0.4, 0.22), ('pop.mp3', FS[5] + t_20 - 0.4, 0.4, 0.24), ('click-soft.mp3', FS[5] + t_lu, 0.3, 0.32)]

# ---------------- 07 CTA (fixed brand layout, orange) ----------------
t_bao = find(7, 'săn'); t_hay = find(7, 'hay'); t_khep = find(7, 'thức'); t_hay2 = find(7, 'hãy')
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
  <div class="t-head"><div class="ln"><span id="t-h1">Nếu chỉ chọn một:</span></div><div class="ln"><span id="t-h2"><span class="o">săn nhật thực</span></span></div><div class="ln"><span id="t-h3">hay <span class="r">đợi sao băng</span>?</span></div></div>
  <div class="t-sub" id="t-sub">Lịch thiên văn năm 2027</div>
  <div class="t-opts">
    <div class="t-opt up" id="t-o1"><div class="emo"></div><div class="olab">Nhật thực<br>chiều 2/8</div></div>
    <div class="t-vs" id="t-vs">VS</div>
    <div class="t-opt down" id="t-o2"><div class="emo"></div><div class="olab">Thức đêm đợi<br>mưa sao băng</div></div>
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


rnd = mulberry32(20270101)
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
<div id="brand-anchor"><div id="ba-source"><span class="dot"></span><span>Nguồn: VnExpress, Tuổi Trẻ, NASA</span></div><div id="ba-brand"><span class="mark"><img src="public/logo.png" alt=""></span><span class="word">Tin Tức Số</span><span class="sep"></span><span class="bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></span></div></div>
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
