#!/usr/bin/env python3
"""Build index.html + 7 frames for vung-phat-thai-thap-ha-noi-mo-rong-tu-1-1-2027 (style 10-stock-terminal).
Timing = real Vbee voice durations (ffprobe) + ElevenLabs STT word timestamps."""
import json, subprocess, html, math

PAD = 0.34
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
.hk-name { font-weight:900; font-size:104px; line-height:1.14; letter-spacing:-0.02em; color:#FF5A1F; white-space:nowrap; }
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
  <div class="hk-badge"><span class="rg"><span class="dot"></span></span><span class="lbl">Nguồn: Dân Trí · 30/12/2026</span></div>
  <div class="hk-name-wrap"><div class="hk-name w" id="hk-name1">Hà Nội mở rộng</div></div>
  <div class="hk-name-wrap"><div class="hk-name" id="hk-name2">vùng phát thải<br>thấp từ 1/1/2027</div></div>
  <div class="hk-tags">
    <div class="hk-tag" id="hk-t1"><span class="dot"></span>Phường Hoàn Kiếm, Cửa Nam</div>
    <div class="hk-tag warn" id="hk-t2"><span class="dot"></span>Cấm xe công nghệ chạy xăng</div>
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



# ================= style 10-stock-terminal (index 9) =================
TERM = """
.abs { position:absolute; opacity:0; }
.pn { position:absolute; left:64px; width:952px; background:#121724; border-radius:16px; border:1.5px solid rgba(255,255,255,0.1); box-shadow:0 0 40px rgba(255,90,31,0.14); opacity:0; }
.pn .hd { position:absolute; left:36px; right:36px; top:26px; display:flex; justify-content:space-between; font-weight:700; font-size:25px; letter-spacing:0.08em; text-transform:uppercase; color:rgba(255,255,255,0.72); }
.t1 { position:absolute; left:64px; top:352px; right:40px; font-weight:900; font-size:58px; line-height:1.18; letter-spacing:-0.01em; opacity:0; }
.mb { position:absolute; bottom:0; border-radius:6px 6px 0 0; opacity:0; }
.pth { fill:none; stroke-linecap:round; stroke-linejoin:round; stroke-dasharray:100 100; stroke-dashoffset:100; opacity:0; }
"""

# ---------------- 02 WHAT ----------------
t_hk = find(2, 'Hoàn'); t_cn = find(2, 'Cửa'); t_ch = find(2, 'Chiều'); t_hs = find(2, 'hồ')
frames['02-what'] = frame('02-what', TERM + """
#w-img { left:64px; top:366px; width:952px; height:600px; }
#w-img img { object-position:50% 100%; transform-origin:0% 100%; }
#w-tk { left:64px; top:990px; width:952px; height:64px; border-top:2px solid #FF5A1F; border-bottom:2px solid #FF5A1F; display:flex; align-items:center; justify-content:space-between; padding:0 12px; font-weight:800; font-size:29px; letter-spacing:0.04em; }
#w-p { top:1080px; height:400px; }
.wd { top:32px; width:424px; height:148px; border-radius:12px; background:rgba(255,90,31,0.13); border:2px solid #FF5A1F; display:flex; flex-direction:column; justify-content:center; padding-left:30px; } .wd i { font-style:normal; font-weight:600; font-size:28px; color:rgba(255,255,255,0.8); } .wd b { font-weight:900; font-size:52px; line-height:1.15; }
#w-a { left:36px; top:212px; font-weight:700; font-size:32px; color:#FF5A1F; } #w-b { left:36px; top:258px; right:20px; font-weight:800; font-size:44px; line-height:1.25; }
""", """
<div class="kick" id="w-k"><span class="bar"></span>Chuyện gì xảy ra</div>
<div class="imgcard" id="w-img"><img id="w-i" src="assets/img/article-2.jpg" alt=""><div class="credit">Ảnh: VnExpress</div></div>
<div class="abs" id="w-tk"><span class="o">Giai đoạn 2</span><span>1/1/2027</span><span class="o">→</span><span>31/12/2027</span><span class="o">Thí điểm</span></div>
<div class="pn" id="w-p"><div class="abs wd" id="w-1" style="left:36px"><i>Phường</i><b>Hoàn Kiếm</b></div><div class="abs wd" id="w-2" style="left:488px"><i>Phường</i><b>Cửa Nam</b></div>
<div class="abs" id="w-a">Chiều 30/12, CSGT Hà Nội</div><div class="abs" id="w-b">Nhận hồ sơ cấp phép cho xe tải<br>vào vùng phát thải thấp</div></div>
""", fade('#w-k', 0.05, x=-16, y=0) + slide('#w-img', 0.1, 0.55) + f"    tl.fromTo('#w-i',{{scale:1}},{{scale:1.05,duration:{FD[1] - 0.4:.2f},ease:'none'}},0.2);\n"
    + fade('#w-tk', 0.6, x=-40, y=0) + slide('#w-p', t_hk - 0.5) + slide('#w-1', t_hk - 0.1, 0.4, y=24) + slide('#w-2', t_cn - 0.1, 0.4, y=24) + fade('#w-a', t_ch) + fade('#w-b', t_hs - 0.2))
sfx += [('whoosh-short.mp3', FS[1] - 0.1, 0.5, 0.28), ('pop.mp3', FS[1] + t_hk, 0.4, 0.22), ('pop.mp3', FS[1] + t_cn, 0.4, 0.2), ('click-soft.mp3', FS[1] + t_ch, 0.3, 0.3)]

# ---------------- 03 FACTS: cột mini mang dữ liệu thật ----------------
FT = [find(3, 'Một'), find(3, 'Hai'), find(3, 'Ba', 1)]
MB = [([18, 66, 144], [2], 'KV 1 · 2 · 3', '#FF4438'), ([44, 44, 44, 44, 144, 144, 144], [4, 5, 6], 'T2 – CN', '#FF4438'), ([36, 72, 108, 144], [3], 'Mức 1 – 4', '#FF5A1F')]
TX = [('Khu vực 3 · 3,6 km²', '<span class="r">Cấm xe công nghệ</span>', 'Xe ôm, xe giao hàng chạy xăng<br>kinh doanh qua ứng dụng'),
      ('Khu vực 1 · quanh phố đi bộ', '<span class="r">Cấm 19h – 24h</span>', 'Xe máy và ô tô các loại,<br>thứ sáu, thứ bảy, chủ nhật'),
      ('Ô tô xăng, dầu xin cấp phép', '<span class="o">Khí thải mức 4 +</span>', 'Điều kiện để được xét<br>vào vùng phát thải thấp')]
fb, fj = '', ''
for k in range(3):
    hs, hot, lab, col = MB[k]
    w = 176 / len(hs)
    b = ''.join(f'<div class="mb" id="m{k}{j}" style="left:{j * w:.0f}px;width:{w - 6:.0f}px;height:{h}px;background:{col if j in hot else "#59607a"}"></div>' for j, h in enumerate(hs))
    fb += (f'<div class="pn" id="f{k}" style="top:{366 + k * 376}px;height:356px"><div class="mc"><div class="mg">{b}</div><div class="ml">{lab}</div></div>'
           f'<div class="ft"><div class="a">{TX[k][0]}</div><div class="b">{TX[k][1]}</div><div class="c">{TX[k][2]}</div></div></div>')
    fj += slide(f'#f{k}', FT[k] - 0.15, 0.45, y=0, x=60)
    for j in range(len(hs)):
        fj += grow(f'#m{k}{j}', FT[k] + 0.15 + j * 0.08, 0.45)
frames['03-facts'] = frame('03-facts', TERM + """
.mc { position:absolute; left:36px; top:0; bottom:0; width:176px; } .mg { position:absolute; left:0; right:0; top:74px; height:146px; border-bottom:2px solid rgba(255,255,255,0.3); } .ml { position:absolute; left:-20px; right:-14px; top:240px; text-align:center; font-weight:700; font-size:25px; color:rgba(255,255,255,0.75); }
.ft { position:absolute; left:256px; top:44px; right:14px; } .ft .a { font-weight:700; font-size:31px; color:rgba(255,255,255,0.8); } .ft .b { margin-top:10px; font-weight:900; font-size:66px; line-height:1.2; letter-spacing:-0.02em; white-space:nowrap; } .ft .c { margin-top:16px; font-weight:600; font-size:36px; line-height:1.32; }
""", f"""
<div class="kick" id="f-k"><span class="bar"></span>Ba điểm cần nhớ</div>
{fb}
""", fade('#f-k', 0.05, x=-16, y=0) + fj)
sfx += [('whoosh-short.mp3', FS[2] - 0.1, 0.5, 0.25)] + [('pop.mp3', FS[2] + t, 0.4, 0.22) for t in FT]

# ---------------- 04 DATA: đường tăng chạm đỉnh khi số chốt ----------------
t_36 = find(4, '3', 1); t_8 = find(4, 'gấp'); t_137 = find(4, '137')
AR = [(120, 0.45, 'Khu vực 1', '0,45'), (500, 1.65, 'Khu vực 2', '1,65'), (880, 3.6, 'Khu vực 3', '3,6')]
Y = lambda v: 330 - v * 72
pts = [(x, Y(v)) for x, v, _, _ in AR]
gl = ''.join(f'<line x1="40" x2="952" y1="{Y(v):.0f}" y2="{Y(v):.0f}" stroke="rgba(255,255,255,0.12)" stroke-width="2"/>' for v in (0, 1, 2, 3))
dl = ''.join(f'<circle class="dt" id="p{k}" cx="{x}" cy="{y:.0f}" r="13" fill="{"#FF5A1F" if k == 2 else "#fff"}" opacity="0"/>' for k, (x, y) in enumerate(pts))
nl = ''.join(f'<div class="abs an" id="n{k}" style="left:{x - 130}px;top:{y - 62:.0f}px">{s}</div><div class="ax" style="left:{x - 130}px">{l}</div>' for k, ((x, y), (_, _, l, s)) in enumerate(zip(pts, AR)) if k < 2)
nl += '<div class="ax o" style="left:750px">Khu vực 3</div>'
PP = [('Khu vực 1', 20000, 'khoảng 20.000'), ('Khu vực 2', 90000, 'khoảng 90.000'), ('Khu vực 3', 137000, 'gần 137.000')]
pb, pj = '', ''
for k, (l, v, s) in enumerate(PP):
    y = 84 + k * 84
    pb += f'<div class="pl" style="top:{y}px">{l}</div><div class="pbx" id="q{k}" style="top:{y}px;width:{v / 137000 * 400:.0f}px;background:{"#FF5A1F" if k == 2 else "#59607a"}"></div><div class="abs pv{" o" if k == 2 else ""}" id="r{k}" style="top:{y}px;left:{246 + v / 137000 * 400:.0f}px">{s}</div>'
    bt = t_137 - 0.75 + k * 0.25
    pj += growx(f'#q{k}', bt, 0.5) + fade(f'#r{k}', bt + 0.3, 0.3, y=0)
frames['04-data'] = frame('04-data', TERM + """
#d-l { left:64px; top:346px; font-weight:800; font-size:42px; }
#d-n { left:56px; top:436px; font-weight:900; font-size:200px; line-height:1; letter-spacing:-0.04em; color:#FF5A1F; white-space:nowrap; } #d-u { left:408px; top:536px; font-weight:900; font-size:76px; }
#d-x { left:660px; top:440px; width:356px; height:180px; border-radius:16px; background:#FF5A1F; color:#1a0800; text-align:center; padding-top:20px; font-weight:800; font-size:30px; } #d-x b { display:block; font-weight:900; font-size:78px; line-height:1.1; }
#d-c { position:absolute; left:64px; top:680px; width:952px; height:400px; } #d-c svg { position:absolute; inset:0; width:952px; height:400px; overflow:visible; }
.an { width:260px; text-align:center; font-weight:900; font-size:40px; } .ax { position:absolute; width:260px; top:346px; text-align:center; font-weight:700; font-size:29px; }
#d-p { top:1106px; height:374px; } .pl { position:absolute; left:36px; height:58px; line-height:58px; font-weight:700; font-size:30px; } .pbx { position:absolute; left:226px; height:58px; border-radius:6px; opacity:0; } .pv { height:58px; line-height:58px; font-weight:900; font-size:36px; white-space:nowrap; }
#d-s { position:absolute; left:36px; top:328px; font-weight:500; font-size:24px; color:rgba(255,255,255,0.7); }
""", f"""
<div class="kick" id="d-k"><span class="bar"></span>Vùng rộng bao nhiêu</div>
<div class="abs" id="d-l">Khu vực 3 rộng khoảng</div><div class="abs" id="d-n">0</div><div class="abs" id="d-u">km²</div>
<div class="abs" id="d-x"><b>8 lần</b>diện tích vùng lõi</div>
<div id="d-c"><svg viewBox="0 0 952 400">{gl}<path class="pth" id="d-line" pathLength="100" stroke="#FF5A1F" stroke-width="8" d="M{pts[0][0]} {pts[0][1]:.0f}L{pts[1][0]} {pts[1][1]:.0f}L{pts[2][0]} {pts[2][1]:.0f}"/>{dl}</svg>{nl}</div>
<div class="pn" id="d-p"><div class="hd"><span>Dân số trong phạm vi (người)</span></div>{pb}<div id="d-s">Số liệu theo Dân Trí. Tỷ lệ 8 lần: kênh tự tính 3,6 : 0,45</div></div>
""", fade('#d-k', 0.05, x=-16, y=0) + fade('#d-l', 0.15) + fade('#d-n', 0.3, 0.2, y=0) + countdec('#d-n', 0, 3.6, 0.35, t_36 + 0.3) + fade('#d-u', 0.5)
    + f"    tl.fromTo('#d-line',{{opacity:0,strokeDashoffset:100}},{{opacity:1,strokeDashoffset:0,duration:{t_36 + 0.3:.2f},ease:'power2.inOut'}},0.35);\n"
    + ''.join(f"    tl.fromTo('#p{k}',{{opacity:0}},{{opacity:1,duration:0.2}},{t:.2f});\n" for k, t in enumerate([0.4, 0.35 + (t_36 + 0.3) * 0.45, t_36 + 0.6]))
    + fade('#n0', 0.5, y=8) + fade('#n1', 0.5 + (t_36 + 0.3) * 0.45, y=8) + pop('#d-x', t_8) + slide('#d-p', t_137 - 1.0) + pj)
sfx += [('whoosh-short.mp3', FS[3] - 0.1, 0.5, 0.25), ('impact-bass-1.mp3', FS[3] + t_36 + 0.5, 0.6, 0.32), ('pop.mp3', FS[3] + t_8, 0.4, 0.22), ('click-soft.mp3', FS[3] + t_137, 0.3, 0.3)]

# ---------------- 05 CONTEXT: bảng giờ chạy 0-24h ----------------
t_lt = find(5, 'Lương'); t_bp = find(5, 'Bưu'); t_rg = find(5, 'Riêng')
X0, XW = 36, 880
HR = lambda h: X0 + XW * h / 24
GR = [('Lương thực, thuốc, đồ gia dụng, gas', [(9, 15, '9h – 15h')], t_lt, 0), ('Bưu phẩm, xe bệnh viện, xe xử lý sự cố', [(9, 16, '9h – 16h'), (19.5, 21, '')], t_bp, 0),
      ('Hàng bình ổn giá, bưu chính công ích', [(0, 24, 'Cả ngày')], t_rg, 1)]
gb, gj = '', ''
for k, (l, segs, t, hot) in enumerate(GR):
    y = 104 + k * 208
    extra = '<span class="o">19h30 – 21h</span>' if k == 1 else ''
    gb += f'<div class="abs gl" id="g{k}" style="top:{y}px"><span>{l}</span></div><div class="gt" style="top:{y + 56}px"></div>'
    if extra:
        gb += f'<div class="abs gx" id="gx" style="top:{y + 136}px">{extra}</div>'
    gj += fade(f'#g{k}', t - 0.1)
    for j, (a, b, s) in enumerate(segs):
        gb += f'<div class="gs" id="s{k}{j}" style="top:{y + 56}px;left:{HR(a):.0f}px;width:{HR(b) - HR(a):.0f}px">{s}</div>'
        gj += growx(f'#s{k}{j}', t + 0.3 + j * 0.5, 0.55)
gj += fade('#gx', t_bp + 0.9)
ticks = ''.join(f'<div class="tk" style="left:{HR(h) - 40:.0f}px">{h}h</div><div class="tv" style="left:{HR(h):.0f}px"></div>' for h in (0, 6, 12, 18, 24))
frames['05-context'] = frame('05-context', TERM + """
#g-p { top:520px; height:790px; }
.gl { left:36px; right:20px; font-weight:800; font-size:37px; white-space:nowrap; } .gt { position:absolute; left:36px; width:880px; height:76px; border-radius:8px; background:rgba(255,255,255,0.07); } .gs { position:absolute; height:76px; line-height:76px; border-radius:8px; background:#FF5A1F; color:#1a0800; text-align:center; font-weight:900; font-size:36px; white-space:nowrap; opacity:0; }
.gx { left:640px; width:276px; text-align:center; font-weight:900; font-size:32px; }
.tk { position:absolute; top:716px; width:80px; text-align:center; font-weight:700; font-size:27px; color:rgba(255,255,255,0.8); } .tv { position:absolute; top:88px; height:616px; width:2px; background:rgba(255,255,255,0.1); }
#g-f { top:1330px; height:150px; } #g-f div { position:absolute; left:36px; right:20px; top:26px; font-weight:700; font-size:34px; line-height:1.45; }
""", f"""
<div class="kick" id="g-k"><span class="bar"></span>Xe tải chạy giờ nào</div>
<div class="t1" id="g-t">Xe tải 2 – 3,5 tấn:<br><span class="o">hàng gì, giờ nấy</span></div>
<div class="pn" id="g-p"><div class="hd"><span>Khung giờ được xét chấp thuận</span></div>{ticks}{gb}</div>
<div class="pn" id="g-f"><div>Phải có văn bản chấp thuận của CSGT<br><span class="o">Nộp hồ sơ: 90 Trần Nhật Duật, Hoàn Kiếm</span></div></div>
""", fade('#g-k', 0.05, x=-16, y=0) + fade('#g-t', 0.2) + slide('#g-p', 0.7) + gj + slide('#g-f', 1.4, 0.5))
sfx += [('whoosh-short.mp3', FS[4] - 0.1, 0.5, 0.25)] + [('pop.mp3', FS[4] + t + 0.3, 0.4, 0.22) for t in (t_lt, t_bp, t_rg)]

# ---------------- 06 IMPACT: 2 sparkline 2025 -> 2026 (chỉ số 100) ----------------
t_177 = find(6, '177'); t_168 = find(6, '168'); t_tuy = find(6, 'Tuy'); t_cp = find(6, 'chi'); t_bh = find(6, 'bảo')
SP = [('Tài xế chạy xe điện', 177, t_177), ('Số chuyến xe điện', 168, t_168)]
sb, sj = '', ''
for k, (l, v, t) in enumerate(SP):
    y1 = 178 - v * 0.75
    sb += (f'<div class="pn" id="s{k}" style="top:{700 + k * 256}px;height:238px"><div class="sl">{l}</div><div class="abs sv" id="v{k}">+0%</div>'
           f'<svg class="sg" viewBox="0 0 440 238"><line x1="20" x2="420" y1="178" y2="178" stroke="rgba(255,255,255,0.22)" stroke-width="2" stroke-dasharray="6 8"/><path class="pth" id="l{k}" pathLength="100" stroke="#FF5A1F" stroke-width="8" d="M40 178L390 {y1:.0f}"/><circle cx="40" cy="178" r="10" fill="#fff"/><circle id="c{k}" cx="390" cy="{y1:.0f}" r="13" fill="#FF5A1F" opacity="0"/></svg><div class="sx" style="left:510px">2025</div><div class="sx" style="left:850px">2026</div></div>')
    sj += slide(f'#s{k}', t - 1.7 if k == 0 else t - 1.1, 0.45) + draw(f'#l{k}', t - 0.6, 0.7) + f"    tl.fromTo('#c{k}',{{opacity:0}},{{opacity:1,duration:0.15}},{t + 0.05:.2f});\n" + fade(f'#v{k}', t + 0.05, 0.25, y=0) + count(f'#v{k}', 0, v, t + 0.05, 0.6, suffix='%')
sj = sj.replace("el.textContent=Math", "el.textContent='+'+Math")
frames['06-impact'] = frame('06-impact', TERM + """
#i-img { left:64px; top:366px; width:952px; height:314px; } #i-img img { object-position:50% 58%; }
.sl { position:absolute; left:36px; top:36px; font-weight:700; font-size:33px; } .sv { left:32px; top:84px; font-weight:900; font-size:116px; line-height:1.1; letter-spacing:-0.03em; color:#FF5A1F; white-space:nowrap; } .sg { position:absolute; left:500px; top:0; width:440px; height:238px; overflow:visible; } .sx { position:absolute; top:194px; font-weight:700; font-size:25px; color:rgba(255,255,255,0.75); }
#i-p { top:1212px; height:268px; border-color:rgba(255,68,56,0.6); } #i-h { left:36px; top:30px; font-weight:700; font-size:34px; } .ch { top:92px; height:92px; line-height:88px; border-radius:12px; border:2px solid #FF4438; background:rgba(255,68,56,0.12); text-align:center; font-weight:800; font-size:38px; white-space:nowrap; }
#i-s { position:absolute; left:36px; top:210px; font-weight:500; font-size:25px; color:rgba(255,255,255,0.72); }
""", f"""
<div class="kick" id="i-k"><span class="bar"></span>Tài xế đang chuyển đổi</div>
<div class="imgcard" id="i-img"><img src="assets/img/article-3.jpg" alt=""><div class="credit">Ảnh: Tuổi Trẻ</div></div>
{sb}
<div class="pn" id="i-p"><div class="abs" id="i-h">Điều nhiều tài xế còn cân nhắc</div><div class="abs ch" id="i-1" style="left:36px;width:428px">Chi phí mua xe</div><div class="abs ch" id="i-2" style="left:488px;width:428px">Bảo hành pin</div><div id="i-s">Số liệu do Grab Việt Nam công bố, theo Tuổi Trẻ và Dân Trí</div></div>
""", fade('#i-k', 0.05, x=-16, y=0) + slide('#i-img', 0.1, 0.5) + sj + smash(t_tuy - 0.06) + slide('#i-p', t_tuy, 0.45) + fade('#i-h', t_tuy + 0.15) + pop('#i-1', t_cp, 0.4) + pop('#i-2', t_bh, 0.4))
sfx += [('whoosh-short.mp3', FS[5] - 0.1, 0.5, 0.25), ('pop.mp3', FS[5] + t_177, 0.4, 0.24), ('pop.mp3', FS[5] + t_168, 0.4, 0.22), ('click-soft.mp3', FS[5] + t_tuy - 0.06, 0.3, 0.3)]

# ---------------- 07 CTA (fixed brand layout, orange) ----------------
t_bao = find(7, 'nên'); t_hay = find(7, 'hay'); t_khep = find(7, 'cần'); t_hay2 = find(7, 'hãy')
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
  <div class="t-head"><div class="ln"><span id="t-h1">Hạn chế xe xăng:</span></div><div class="ln"><span id="t-h2"><span class="o">nên làm sớm</span></span></div><div class="ln"><span id="t-h3">hay <span class="r">thêm thời gian</span>?</span></div></div>
  <div class="t-sub" id="t-sub">Vùng phát thải thấp Hà Nội mở rộng từ 1/1/2027</div>
  <div class="t-opts">
    <div class="t-opt up" id="t-o1"><div class="emo"></div><div class="olab">Làm sớm để<br>không khí sạch</div></div>
    <div class="t-vs" id="t-vs">VS</div>
    <div class="t-opt down" id="t-o2"><div class="emo"></div><div class="olab">Thêm thời gian<br>cho mưu sinh</div></div>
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


rnd = mulberry32(20261230)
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
<div id="brand-anchor"><div id="ba-source"><span class="dot"></span><span>Nguồn: Dân Trí, VnExpress, Tuổi Trẻ</span></div><div id="ba-brand"><span class="mark"><img src="public/logo.png" alt=""></span><span class="word">Tin Tức Số</span><span class="sep"></span><span class="bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></span></div></div>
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
