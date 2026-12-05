#!/usr/bin/env python3
"""Build index.html + 7 frames for gia-vang-sjc-len-138-trieu-cao-nhat-3-tuan (style 8-icon-grid).
Timing = real Vbee voice durations (ffprobe) + ElevenLabs STT word timestamps."""
import json, subprocess, html

PAD = 0.45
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
PADS = [PAD] * 6 + [1.5]
FD = [round(LEAD + VD[i] + PADS[i], 2) for i in range(7)]
FS = [0.0]
for i in range(6):
    FS.append(round(FS[-1] + FD[i], 2))
TOTAL = round(FS[-1] + FD[-1], 2)


def find(line, text, nth=0):
    hits = [k for k, w in enumerate(STT[line - 1]) if w['text'].strip('.,?:').lower() == text.lower()]
    if len(hits) <= nth:
        raise SystemExit(f'word not found: line {line} {text!r} #{nth}')
    return round(LEAD + STT[line - 1][hits[nth]]['start'], 2)


COMMON = """
#root { position:absolute; inset:0; width:100%; height:100%; overflow:hidden; font-family:"Montserrat",sans-serif; color:#fff; background:transparent; font-variant-numeric:tabular-nums; }
#content { position:absolute; inset:0; transform-origin:50% 45%; }
.kick { position:absolute; left:64px; top:300px; display:flex; align-items:center; gap:14px; font-weight:700; font-size:26px; letter-spacing:0.22em; text-transform:uppercase; color:#FF5A1F; opacity:0; }
.kick .bar { width:36px; height:4px; border-radius:2px; background:#FF5A1F; }
.credit { position:absolute; right:14px; bottom:12px; padding:5px 10px; border-radius:6px; background:rgba(11,14,20,0.78); font-weight:500; font-size:18px; color:rgba(255,255,255,0.9); }
.cutflash { position:absolute; inset:0; z-index:6; pointer-events:none; opacity:0; background:linear-gradient(180deg, rgba(255,90,31,0.4), rgba(255,68,56,0.18)); }
.glow { box-shadow:0 0 40px rgba(255,90,31,0.14); }
/* ---- icon-grid tiles ---- */
.tile { position:absolute; border-radius:22px; background:rgba(18,23,36,0.88); border:1.5px solid rgba(255,255,255,0.10); opacity:0; }
.tile.hot { border-color:rgba(255,90,31,0.75); background:linear-gradient(180deg, rgba(255,90,31,0.13), rgba(18,23,36,0.9)); }
.tile.warn { border-color:rgba(255,68,56,0.7); }
.ib { position:relative; width:96px; height:96px; border-radius:22px; background:rgba(255,90,31,0.12); border:1.5px solid rgba(255,90,31,0.45); flex:none; }
.ib.r { background:rgba(255,68,56,0.12); border-color:rgba(255,68,56,0.5); }
.ib > i { position:absolute; display:block; }
/* gold bar: trapezoid */
.ic-bar > i.a { left:18px; top:34px; width:60px; height:0; border-bottom:30px solid #FF5A1F; border-left:12px solid transparent; border-right:12px solid transparent; }
.ic-bar > i.b { left:14px; top:66px; width:68px; height:6px; border-radius:3px; background:rgba(255,90,31,0.5); }
/* ring */
.ic-ring > i.a { left:24px; top:28px; width:48px; height:48px; border-radius:50%; border:7px solid #FF5A1F; }
.ic-ring > i.b { left:40px; top:18px; width:16px; height:16px; transform:rotate(45deg); background:#fff; border-radius:3px; }
/* coin (silver) */
.ic-coin > i.a { left:20px; top:20px; width:56px; height:56px; border-radius:50%; border:6px solid #fff; }
.ic-coin > i.b { left:34px; top:34px; width:28px; height:28px; border-radius:50%; background:rgba(255,255,255,0.55); }
/* globe */
.ic-globe > i.a { left:18px; top:18px; width:60px; height:60px; border-radius:50%; border:5px solid #FF5A1F; }
.ic-globe > i.b { left:36px; top:18px; width:24px; height:60px; border-radius:50%; border:4px solid #FF5A1F; }
.ic-globe > i.c { left:18px; top:46px; width:60px; height:4px; background:#FF5A1F; }
/* rising bars */
.ic-rise > i { bottom:22px; width:14px; border-radius:3px; background:#FF5A1F; }
.ic-rise > i.a { left:24px; height:18px; opacity:0.55; } .ic-rise > i.b { left:41px; height:32px; opacity:0.8; } .ic-rise > i.c { left:58px; height:48px; }
/* arrow up / arrow down */
.ic-up > i.a { left:44px; top:34px; width:8px; height:40px; border-radius:4px; background:#FF5A1F; }
.ic-up > i.b { left:31px; top:22px; width:34px; height:34px; border-top:8px solid #FF5A1F; border-left:8px solid #FF5A1F; transform:rotate(45deg); border-radius:3px 0 0 0; }
.ic-in > i.a { left:44px; top:16px; width:8px; height:40px; border-radius:4px; background:#fff; }
.ic-in > i.b { left:31px; top:30px; width:34px; height:34px; border-bottom:8px solid #fff; border-right:8px solid #fff; transform:rotate(45deg); }
.ic-in > i.c { left:20px; top:70px; width:56px; height:7px; border-radius:4px; background:rgba(255,255,255,0.6); }
/* people (jobs) */
.ic-job > i.a { left:36px; top:16px; width:24px; height:24px; border-radius:50%; background:#FF4438; }
.ic-job > i.b { left:24px; top:46px; width:48px; height:30px; border-radius:24px 24px 6px 6px; background:#FF4438; }
.ic-job > i.c { left:14px; top:46px; width:68px; height:6px; background:#0B0E14; transform:rotate(-35deg); border-radius:3px; }
/* chip (crypto/digital asset) */
.ic-chip > i.a { left:26px; top:26px; width:44px; height:44px; border-radius:8px; border:6px solid #FF4438; }
.ic-chip > i.b { left:16px; top:36px; width:64px; height:5px; background:repeating-linear-gradient(90deg, #FF4438 0 6px, transparent 6px 58px); }
.ic-chip > i.c { left:16px; top:55px; width:64px; height:5px; background:repeating-linear-gradient(90deg, #FF4438 0 6px, transparent 6px 58px); }
/* shield (safe haven) */
.ic-shield > i.a { left:26px; top:16px; width:44px; height:56px; border-radius:6px 6px 22px 22px; background:#FF5A1F; }
.ic-shield > i.b { left:38px; top:40px; width:22px; height:12px; border-left:6px solid #0B0E14; border-bottom:6px solid #0B0E14; transform:rotate(-45deg); }
/* calendar */
.ic-cal > i.a { left:18px; top:24px; width:60px; height:52px; border-radius:8px; border:5px solid #FF5A1F; }
.ic-cal > i.b { left:18px; top:24px; width:60px; height:16px; border-radius:8px 8px 0 0; background:#FF5A1F; }
.ic-cal > i.c { left:30px; top:14px; width:6px; height:16px; border-radius:3px; background:#fff; box-shadow:30px 0 0 #fff; }
/* scale / gap */
.ic-gap > i.a { left:20px; top:50px; width:22px; height:26px; border-radius:4px; background:rgba(255,255,255,0.7); }
.ic-gap > i.b { left:54px; top:20px; width:22px; height:56px; border-radius:4px; background:#FF4438; }
.ic-gap > i.c { left:16px; top:80px; width:64px; height:4px; border-radius:2px; background:rgba(255,255,255,0.5); }
/* clock */
.ic-clock > i.a { left:20px; top:20px; width:56px; height:56px; border-radius:50%; border:6px solid #fff; }
.ic-clock > i.b { left:45px; top:30px; width:6px; height:20px; border-radius:3px; background:#FF5A1F; }
.ic-clock > i.c { left:45px; top:45px; width:18px; height:6px; border-radius:3px; background:#FF5A1F; }
"""

ICONS = {
    'bar': 'ic-bar"><i class="a"></i><i class="b"></i>',
    'ring': 'ic-ring"><i class="a"></i><i class="b"></i>',
    'coin': 'ic-coin"><i class="a"></i><i class="b"></i>',
    'globe': 'ic-globe"><i class="a"></i><i class="b"></i><i class="c"></i>',
    'rise': 'ic-rise"><i class="a"></i><i class="b"></i><i class="c"></i>',
    'up': 'ic-up"><i class="a"></i><i class="b"></i>',
    'in': 'ic-in"><i class="a"></i><i class="b"></i><i class="c"></i>',
    'job': 'ic-job"><i class="a"></i><i class="b"></i><i class="c"></i>',
    'chip': 'ic-chip"><i class="a"></i><i class="b"></i><i class="c"></i>',
    'shield': 'ic-shield"><i class="a"></i><i class="b"></i>',
    'cal': 'ic-cal"><i class="a"></i><i class="b"></i><i class="c"></i>',
    'gap': 'ic-gap"><i class="a"></i><i class="b"></i><i class="c"></i>',
    'clock': 'ic-clock"><i class="a"></i><i class="b"></i><i class="c"></i>',
}


def icon(name, red=False, extra=''):
    return f'<div class="ib{" r" if red else ""} {ICONS[name]}</div>'.replace('</div>', '</div>', 1) if False else \
        f'<div class="ib{" r" if red else ""} {ICONS[name]}</div>'


def frame(fid, css, body, js):
    return f"""<template>
  <style>
{FONTS}
{COMMON}
{css}
  </style>
  <div id="root" data-composition-id="{fid}" data-width="1080" data-height="1920">
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{js}
    window.__timelines['{fid}'] = tl;
  </script>
</template>
"""


def smash(T):
    return f"""    tl.fromTo('#cutflash',{{opacity:0}},{{opacity:0.55,duration:0.05,ease:'none'}},{T:.2f});
    tl.to('#cutflash',{{opacity:0,duration:0.16,ease:'power1.in'}},{T + 0.06:.2f});
    tl.fromTo('#content',{{scale:1}},{{scale:0.986,duration:0.06,ease:'power1.out'}},{T:.2f});
    tl.to('#content',{{scale:1,duration:0.14,ease:'power2.out'}},{T + 0.08:.2f});
"""


def pop(sel, t, d=0.5, y=30):
    return f"    tl.fromTo('{sel}',{{autoAlpha:0,y:{y},scale:0.94}},{{autoAlpha:1,y:0,scale:1,duration:{d},ease:'back.out(1.4)'}},{max(0.05, t):.2f});\n"


DOTS = "String(v).replace(/\\B(?=(\\d{3})+(?!\\d))/g,'.')"


def count(sel, start, end, t, d, fmt="v"):
    return (f"    (function(){{var o={{v:{start}}};var el=document.querySelector('{sel}');"
            f"tl.to(o,{{v:{end},duration:{d},ease:'power2.out',onUpdate:function(){{var v=Math.round(o.v);el.textContent={fmt};}}}},{t:.2f});}})();\n")


frames = {}
sfx = []

# ---------------- 01 HOOK (fixed brand layout) ----------------
d = FD[0]
frames['01-hook'] = frame('01-hook', """
.hk-photo { position:absolute; left:0; right:0; top:0; height:880px; overflow:hidden; background:#05070c; }
.hk-photo img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:50% 50%; }
.hk-scrim { position:absolute; inset:0; background:linear-gradient(180deg, rgba(11,14,20,0.25) 0%, rgba(11,14,20,0) 40%, rgba(11,14,20,0.99) 100%); }
.hk-panel { position:absolute; left:0; right:0; top:760px; padding:30px 64px 0; display:flex; flex-direction:column; align-items:flex-start; }
.hk-masthead { display:flex; align-items:center; gap:14px; margin-bottom:26px; opacity:0; }
.hk-logo { width:60px; height:60px; flex:none; } .hk-logo img { display:block; width:100%; height:100%; }
.hk-mw { font-weight:800; font-size:34px; color:#fff; }
.hk-badge { display:inline-flex; align-items:center; gap:10px; padding:11px 19px; border-radius:9px; border:1.5px solid rgba(255,90,31,0.85); background:rgba(255,90,31,0.12); margin-bottom:24px; opacity:0; }
.hk-badge .d { width:8px; height:8px; border-radius:50%; background:#FF5A1F; flex:none; }
.hk-badge span { font-weight:500; font-size:24px; letter-spacing:0.03em; color:#fff; white-space:nowrap; }
.hk-name-wrap { overflow:hidden; padding-bottom:6px; }
.hk-name { font-weight:900; font-size:84px; line-height:1.04; letter-spacing:-0.02em; color:#fff; white-space:nowrap; }
.hk-name.o { font-size:124px; color:#FF5A1F; }
.hk-name.o small { font-size:56px; font-weight:800; color:#fff; letter-spacing:0; }
.hk-sub { margin-top:18px; font-weight:700; font-size:34px; line-height:1.3; color:rgba(255,255,255,0.92); opacity:0; }
.hk-sub b { color:#FF5A1F; font-weight:800; }
.hk-tags { display:flex; flex-direction:column; gap:30px; margin-top:44px; }
.hk-tag { font-weight:800; font-size:42px; line-height:1; color:#FF5A1F; opacity:0; white-space:nowrap; }
.hk-tag.warn { color:#FF4438; }
.hk-tag .dot { display:inline-block; width:13px; height:13px; border-radius:50%; background:currentColor; margin:0 16px 8px 0; vertical-align:middle; }
""", """
    <div class="hk-photo"><img src="assets/img/article-hero.jpg" alt=""><div class="hk-scrim"></div><div class="credit" style="top:24px;bottom:auto;right:24px;">Ảnh: VnExpress</div></div>
    <div class="hk-panel">
      <div class="hk-masthead"><div class="hk-logo"><img src="public/logo.png" alt=""></div><div class="hk-mw">Tin Tức Số</div></div>
      <div class="hk-badge"><span class="d"></span><span>Nguồn: VnExpress · 5/12/2026</span></div>
      <div class="hk-name-wrap"><div class="hk-name" id="hk-n1">Vàng miếng SJC</div></div>
      <div class="hk-name-wrap"><div class="hk-name o" id="hk-n2">138 triệu<small> /lượng</small></div></div>
      <div class="hk-sub" id="hk-sub">Tăng <b>2,5 triệu</b> · cao nhất từ <b>13/11</b></div>
      <div class="hk-tags">
        <div class="hk-tag" id="hk-t1"><span class="dot"></span>Cao nhất hơn 3 tuần</div>
        <div class="hk-tag warn" id="hk-t2"><span class="dot"></span>Vẫn đắt hơn thế giới 17 triệu</div>
      </div>
    </div>
""", f"""
    tl.fromTo('.hk-photo',{{autoAlpha:0,scale:1.1}},{{autoAlpha:1,scale:1,duration:0.9,ease:'power2.out'}},0);
    tl.fromTo('.hk-panel',{{autoAlpha:0,y:48}},{{autoAlpha:1,y:0,duration:0.55,ease:'power3.out'}},0.05);
    tl.fromTo('.hk-masthead',{{autoAlpha:0,y:14}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0.22);
    tl.fromTo('.hk-badge',{{autoAlpha:0,scale:0.9}},{{autoAlpha:1,scale:1,duration:0.36,ease:'back.out(1.7)'}},0.42);
    tl.fromTo('#hk-n1',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},0.55);
    tl.fromTo('#hk-n2',{{yPercent:118}},{{yPercent:0,duration:0.6,ease:'power4.out'}},0.85);
    tl.fromTo('#hk-sub',{{autoAlpha:0,y:16}},{{autoAlpha:1,y:0,duration:0.45,ease:'power2.out'}},1.4);
    tl.fromTo('#hk-t1',{{autoAlpha:0,x:-18}},{{autoAlpha:1,x:0,duration:0.36,ease:'power2.out'}},1.9);
    tl.fromTo('#hk-t2',{{autoAlpha:0,x:-18}},{{autoAlpha:1,x:0,duration:0.36,ease:'power2.out'}},2.2);
    tl.to('.hk-photo img',{{scale:1.06,duration:{d},ease:'none'}},0);
""")
sfx += [('impact-bass-1.mp3', 0.85, 0.6, 0.35), ('pop.mp3', 1.9, 0.4, 0.3)]

# ---------------- 02 WHAT HAPPENED (photo card + 2 icon tiles: mua vào / bán ra) ----------------
d = FD[1]
t_niem = find(2, 'niêm')
t_134 = find(2, '134')
t_138 = find(2, '138')
frames['02-what'] = frame('02-what', """
.w-card { position:absolute; left:64px; right:64px; top:300px; height:520px; border-radius:22px; overflow:hidden; border:1.5px solid rgba(255,255,255,0.12); opacity:0; }
.w-card img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:50% 50%; }
.w-krow { position:absolute; left:64px; top:870px; display:flex; align-items:center; gap:18px; opacity:0; }
.w-krow .k { display:flex; align-items:center; gap:12px; font-weight:700; font-size:26px; letter-spacing:0.22em; text-transform:uppercase; color:#FF5A1F; }
.w-krow .k .bar { width:36px; height:4px; border-radius:2px; background:#FF5A1F; }
.w-time { display:inline-flex; align-items:center; padding:8px 18px; border-radius:100px; background:#FF5A1F; font-weight:800; font-size:26px; color:#0B0E14; }
.w-head { position:absolute; left:64px; right:64px; top:950px; font-weight:900; font-size:62px; line-height:1.14; color:#fff; }
.w-head .ln { overflow:hidden; } .w-head .ln > span { display:block; }
.w-head .o { color:#FF5A1F; }
.w-t { top:1150px; width:460px; height:330px; padding:34px 36px; display:flex; flex-direction:column; }
.w-t .lab { margin-top:26px; font-weight:700; font-size:26px; letter-spacing:0.18em; text-transform:uppercase; color:rgba(255,255,255,0.65); }
.w-t .val { margin-top:10px; font-weight:900; font-size:76px; line-height:1; color:#fff; white-space:nowrap; }
.w-t .val small { font-size:34px; font-weight:700; color:rgba(255,255,255,0.75); }
.w-t.hot .val { color:#FF5A1F; }
""", f"""
    <div class="w-card glow" id="w-card"><img src="assets/img/article-hero.jpg" alt=""><div class="credit">Ảnh: VnExpress</div></div>
    <div class="w-krow" id="w-krow"><div class="k"><span class="bar"></span>Chuyện gì xảy ra</div><div class="w-time">Sáng 5/12</div></div>
    <div class="w-head">
      <div class="ln"><span id="w-h1">SJC và các thương hiệu lớn</span></div>
      <div class="ln"><span id="w-h2">nâng giá <span class="o">vàng miếng</span></span></div>
    </div>
    <div class="tile w-t" id="w-t1" style="left:64px">{icon('in')}<div class="lab">Mua vào</div><div class="val">134<small> tr</small></div></div>
    <div class="tile hot w-t glow" id="w-t2" style="right:64px">{icon('up')}<div class="lab">Bán ra</div><div class="val">138<small> tr</small></div></div>
""", f"""
    tl.fromTo('#w-card',{{autoAlpha:0,y:40,scale:0.96}},{{autoAlpha:1,y:0,scale:1,duration:0.7,ease:'power3.out'}},0);
    tl.to('#w-card img',{{scale:1.07,duration:{d},ease:'none'}},0);
    tl.fromTo('#w-krow',{{autoAlpha:0,x:-20}},{{autoAlpha:1,x:0,duration:0.45,ease:'power2.out'}},0.4);
    tl.fromTo('#w-h1',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},{find(2, 'Công') - 0.2:.2f});
    tl.fromTo('#w-h2',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},{t_niem - 0.2:.2f});
{pop('#w-t1', t_134 - 0.25)}{pop('#w-t2', t_138 - 0.25)}""")
sfx += [('whoosh-short.mp3', FS[1] - 0.1, 0.5, 0.25), ('pop.mp3', FS[1] + t_134 - 0.25, 0.4, 0.3), ('pop.mp3', FS[1] + t_138 - 0.25, 0.4, 0.3)]

# ---------------- 03 KEY FACTS (3 icon tiles, 3x1) ----------------
d = FD[2]
facts = [
    ('f1', 'bar', False, 'Vàng miếng · chênh mua – bán', '4 triệu', 'Tuần trước: <b>5 triệu</b>', find(3, 'Chênh')),
    ('f2', 'ring', False, 'Nhẫn tròn trơn SJC', '133,8 – 137,8 tr', 'Tăng <b>2,5 triệu</b>/lượng', find(3, 'nhẫn')),
    ('f3', 'coin', False, 'Bạc trong nước', '+3%', 'So với <b>hôm qua</b>', find(3, 'bạc')),
]
rows, fjs = [], []
for k, (fid, ic, red, lab, val, note, t) in enumerate(facts):
    top = 380 + k * 370
    rows.append(f'<div class="tile f-t{" hot" if k == 0 else ""}" id="{fid}" style="top:{top}px">{icon(ic, red)}'
                f'<div class="f-txt"><div class="f-lab">{lab}</div><div class="f-val">{val}</div><div class="f-note">{note}</div></div></div>')
    fjs.append(pop('#' + fid, t - 0.25))
    sfx.append(('click-soft.mp3', FS[2] + max(0.05, t - 0.25), 0.3, 0.3))
frames['03-facts'] = frame('03-facts', """
.f-t { left:64px; right:64px; height:330px; padding:0 44px; display:flex; align-items:center; gap:40px; }
.f-t .ib { width:132px; height:132px; transform:scale(1.375); transform-origin:50% 50%; margin:0 18px; }
.f-lab { font-weight:700; font-size:26px; letter-spacing:0.14em; text-transform:uppercase; color:#FF5A1F; }
.f-val { margin-top:14px; font-weight:900; font-size:66px; line-height:1.05; color:#fff; white-space:nowrap; }
.f-note { margin-top:12px; font-weight:600; font-size:32px; color:rgba(255,255,255,0.75); }
.f-note b { color:#FF5A1F; font-weight:800; }
""", f"""
    <div class="kick" id="f-kick"><span class="bar"></span>Bảng giá sáng 5/12</div>
    {''.join(rows)}
""", "    tl.fromTo('#f-kick',{autoAlpha:0,x:-16},{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'},0.05);\n" + "".join(fjs))

# ---------------- 04 DATA MOMENT (big centre tile 3.794 + 2 side tiles) ----------------
d = FD[3]
t_gia = find(4, 'giá')
t_61 = find(4, '61')
t_3794 = find(4, '3.794')
t_phien = find(4, 'phiên', 1)
frames['04-data'] = frame('04-data', """
.d-big { left:64px; right:64px; top:380px; height:600px; display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; }
.d-big .ib { margin-bottom:26px; }
.d-lab { font-weight:700; font-size:28px; letter-spacing:0.16em; text-transform:uppercase; color:rgba(255,255,255,0.75); }
.d-num { margin-top:18px; font-weight:900; font-size:200px; line-height:1; letter-spacing:-0.03em; color:#FF5A1F; }
.d-unit { margin-top:14px; font-weight:700; font-size:40px; color:#fff; }
.d-chip { margin-top:26px; padding:10px 26px; border-radius:100px; border:2px solid rgba(255,255,255,0.25); font-weight:700; font-size:28px; color:rgba(255,255,255,0.85); }
.d-s { top:1030px; width:460px; height:420px; padding:40px 36px; display:flex; flex-direction:column; align-items:center; text-align:center; }
.d-s .v { margin-top:30px; font-weight:900; font-size:84px; line-height:1; color:#fff; white-space:nowrap; }
.d-s .v.o { color:#FF5A1F; }
.d-s .l { margin-top:18px; font-weight:600; font-size:30px; line-height:1.3; color:rgba(255,255,255,0.75); }
""", f"""
    <div class="tile hot d-big glow" id="d-big">{icon('globe')}<div class="d-lab">Giá vàng thế giới</div><div class="d-num" id="d-num">3.600</div><div class="d-unit">USD / ounce</div><div class="d-chip">Chốt phiên 4/12</div></div>
    <div class="tile d-s" id="d-s1" style="left:64px">{icon('up')}<div class="v o">+61 USD</div><div class="l">so với<br>phiên trước</div></div>
    <div class="tile d-s" id="d-s2" style="right:64px">{icon('rise')}<div class="v">3 phiên</div><div class="l">tăng<br>liên tiếp</div></div>
""", f"""
    tl.fromTo('#d-big',{{autoAlpha:0,scale:0.9}},{{autoAlpha:1,scale:1,duration:0.6,ease:'back.out(1.4)'}},{max(0.1, t_gia - 1.2):.2f});
{count('#d-num', 3600, 3794, t_gia - 0.4, max(1.5, t_3794 - t_gia + 0.6), DOTS)}{pop('#d-s1', t_61 - 0.25)}{pop('#d-s2', t_phien - 0.2)}""")
sfx += [('whoosh-short.mp3', FS[3] - 0.1, 0.5, 0.25), ('impact-bass-1.mp3', FS[3] + t_3794, 0.6, 0.3),
        ('pop.mp3', FS[3] + t_61 - 0.25, 0.4, 0.3), ('pop.mp3', FS[3] + t_phien - 0.2, 0.4, 0.3)]

# ---------------- 05 CONTEXT (2x2 dashboard) ----------------
d = FD[4]
grid = [
    ('c1', 'job', True, 'Việc làm Mỹ tháng 11', '−6.000', 'Trái dự báo tăng', 'r', find(5, 'mất') - 0.3),
    ('c2', 'chip', True, 'Tiền mã hóa', 'Bán tháo', 'Thị trường biến động mạnh', 'r', find(5, 'tiền', 1) - 0.3),
    ('c3', 'shield', False, 'Dòng tiền', 'Trú ẩn', 'Tìm đến vàng', 'o', find(5, 'trú') - 0.3),
    ('c4', 'cal', False, 'Fed quyết lãi suất', '10/12', 'Theo Tuổi Trẻ', 'w', None),
]
t_cung = find(5, 'Cùng')
t_c4 = round(VD[4] + LEAD - 0.6, 2)
cells, cjs = [], []
order = []
for k, (cid_, ic, red, lab, val, note, col, t) in enumerate(grid):
    left = 64 if k % 2 == 0 else 556
    top = 380 + (k // 2) * 540
    cells.append(f'<div class="tile c-t{" warn" if red else ""}" id="{cid_}" style="left:{left}px;top:{top}px">{icon(ic, red)}'
                 f'<div class="c-lab">{lab}</div><div class="c-val {col}">{val}</div><div class="c-note">{note}</div></div>')
    tt = t if t is not None else t_c4
    order.append((cid_, tt))
# keep reveal order row-wise: c1, c3(?), use voice order: c1, c3(trú), c2(tiền mã hóa)... compute by time
for cid_, tt in sorted(order, key=lambda x: x[1]):
    cjs.append(pop('#' + cid_, tt))
    sfx.append(('click-soft.mp3', FS[4] + max(0.05, tt), 0.3, 0.3))
frames['05-context'] = frame('05-context', """
.c-t { width:460px; height:500px; padding:40px 36px; display:flex; flex-direction:column; }
.c-lab { margin-top:30px; font-weight:700; font-size:25px; letter-spacing:0.12em; text-transform:uppercase; color:rgba(255,255,255,0.7); line-height:1.3; }
.c-val { margin-top:16px; font-weight:900; font-size:72px; line-height:1.05; white-space:nowrap; }
.c-val.r { color:#FF4438; } .c-val.o { color:#FF5A1F; } .c-val.w { color:#fff; }
.c-note { margin-top:14px; font-weight:600; font-size:30px; line-height:1.3; color:rgba(255,255,255,0.75); }
""", f"""
    <div id="content">
    <div class="kick" id="c-kick"><span class="bar"></span>Vì sao vàng tăng</div>
    {''.join(cells)}
    </div>
    <div class="cutflash" id="cutflash"></div>
""", "    tl.fromTo('#c-kick',{autoAlpha:0,x:-16},{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'},0.05);\n" + "".join(cjs) + smash(t_cung))
sfx += [('click-soft.mp3', FS[4] + t_cung, 0.3, 0.35)]

# ---------------- 06 IMPACT (photo strip + 2 big tiles + proportional bars) ----------------
d = FD[5]
t_121 = find(6, '121')
t_17 = find(6, '17')
t_tuan = find(6, 'Tuần')
t_26 = find(6, '26')
W_MAX = 640
w_world = round(W_MAX * 121 / 138)
frames['06-impact'] = frame('06-impact', """
.i-photo { position:absolute; left:64px; right:64px; top:300px; height:340px; border-radius:22px; overflow:hidden; border:1.5px solid rgba(255,255,255,0.12); opacity:0; }
.i-photo img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:50% 40%; }
.i-photo .sc { position:absolute; inset:0; background:linear-gradient(90deg, rgba(11,14,20,0.95) 0%, rgba(11,14,20,0.82) 55%, rgba(11,14,20,0.25) 100%); }
.i-photo .t { text-shadow:0 2px 10px rgba(0,0,0,0.8); position:absolute; left:36px; top:50%; transform:translateY(-50%); font-weight:900; font-size:52px; line-height:1.1; color:#fff; }
.i-photo .t b { color:#FF5A1F; }
.i-t { top:680px; width:460px; height:420px; padding:40px 36px; display:flex; flex-direction:column; align-items:center; text-align:center; }
.i-t .l { margin-top:26px; font-weight:700; font-size:25px; letter-spacing:0.12em; text-transform:uppercase; color:rgba(255,255,255,0.7); line-height:1.3; }
.i-t .v { margin-top:14px; font-weight:900; font-size:92px; line-height:1; white-space:nowrap; color:#FF4438; }
.i-t .v small { font-size:40px; }
.i-t .v.dim { color:rgba(255,255,255,0.85); }
.i-bars { left:64px; right:64px; top:1140px; height:340px; padding:36px 40px; }
.i-bars .hd { font-weight:700; font-size:24px; letter-spacing:0.14em; text-transform:uppercase; color:rgba(255,255,255,0.7); }
.i-row { display:flex; align-items:center; gap:22px; margin-top:34px; }
.i-row .n { width:170px; flex:none; font-weight:700; font-size:28px; color:rgba(255,255,255,0.85); line-height:1.15; }
.i-row .b { height:46px; border-radius:10px; transform-origin:0% 50%; transform:scaleX(0); }
.i-row .b.w { background:rgba(255,255,255,0.45); }
.i-row .b.o { background:linear-gradient(90deg, #FF5A1F, #FF4438); }
.i-row .x { font-weight:900; font-size:38px; color:#fff; white-space:nowrap; opacity:0; }
.i-row .x.o { color:#FF5A1F; }
""", f"""
    <div id="content">
    <div class="i-photo glow" id="i-photo"><img src="assets/img/article-2.jpg" alt=""><div class="sc"></div><div class="t">Chênh lệch<br><b>trong nước – thế giới</b></div><div class="credit">Ảnh: Dân Trí</div></div>
    <div class="tile hot i-t glow" id="i-t1" style="left:64px">{icon('gap', True)}<div class="l">Đắt hơn thế giới<br>hiện nay</div><div class="v">17<small> tr</small></div></div>
    <div class="tile i-t" id="i-t2" style="right:64px">{icon('clock')}<div class="l">Tuần trước<br>có lúc</div><div class="v dim">&gt;26<small> tr</small></div></div>
    <div class="tile i-bars" id="i-bars"><div class="hd">Triệu đồng / lượng · 5/12</div>
      <div class="i-row"><div class="n">Thế giới quy đổi</div><div class="b w" id="i-b1" style="width:{w_world}px"></div><div class="x" id="i-x1">≈121</div></div>
      <div class="i-row"><div class="n">Vàng miếng SJC</div><div class="b o" id="i-b2" style="width:{W_MAX}px"></div><div class="x o" id="i-x2">138</div></div>
    </div>
    </div>
    <div class="cutflash" id="cutflash"></div>
""", f"""
    tl.fromTo('#i-photo',{{autoAlpha:0,y:30}},{{autoAlpha:1,y:0,duration:0.6,ease:'power3.out'}},0);
    tl.to('#i-photo img',{{scale:1.06,duration:{d},ease:'none'}},0);
    tl.fromTo('#i-bars',{{autoAlpha:0,y:30}},{{autoAlpha:1,y:0,duration:0.5,ease:'power3.out'}},{t_121 - 1.4:.2f});
    tl.fromTo('#i-b1',{{scaleX:0}},{{scaleX:1,duration:0.8,ease:'power2.out'}},{t_121 - 0.6:.2f});
    tl.fromTo('#i-x1',{{autoAlpha:0}},{{autoAlpha:1,duration:0.3}},{t_121 + 0.1:.2f});
    tl.fromTo('#i-b2',{{scaleX:0}},{{scaleX:1,duration:0.8,ease:'power2.out'}},{t_17 - 1.4:.2f});
    tl.fromTo('#i-x2',{{autoAlpha:0}},{{autoAlpha:1,duration:0.3}},{t_17 - 0.6:.2f});
{pop('#i-t1', t_17 - 0.3)}{pop('#i-t2', t_26 - 0.4)}{smash(t_tuan)}""")
sfx += [('whoosh-short.mp3', FS[5] - 0.1, 0.5, 0.25), ('impact-bass-1.mp3', FS[5] + t_17 - 0.3, 0.6, 0.3),
        ('click-soft.mp3', FS[5] + t_tuan, 0.3, 0.35), ('pop.mp3', FS[5] + t_26 - 0.4, 0.4, 0.3)]

# ---------------- 07 CTA (fixed brand layout) ----------------
d = FD[6]
t_hay = find(7, 'Hãy')
frames['07-cta'] = frame('07-cta', """
.t-wrap { position:absolute; left:64px; right:64px; top:330px; text-align:center; }
.t-kicker { font-weight:700; font-size:26px; letter-spacing:0.26em; text-transform:uppercase; color:#FF5A1F; opacity:0; }
.t-ctx { display:inline-flex; align-items:center; gap:12px; margin-top:26px; padding:10px 20px; border-radius:10px; border:1.5px solid rgba(255,255,255,0.18); font-weight:600; font-size:24px; color:rgba(255,255,255,0.8); opacity:0; }
.t-ctx .rc { width:20px; height:20px; border-radius:50%; border:3px solid #FF5A1F; }
.t-head { margin-top:34px; font-weight:900; font-size:66px; line-height:1.14; color:#fff; }
.t-head .ln { overflow:hidden; } .t-head .ln > span { display:block; }
.t-head .o { color:#FF5A1F; } .t-head .r { color:#FF4438; }
.t-opts { display:flex; justify-content:center; align-items:stretch; gap:20px; margin-top:70px; }
.t-opt { flex:1; max-width:400px; padding:46px 24px; border-radius:18px; border:2px solid; opacity:0; }
.t-opt.up { border-color:rgba(255,90,31,0.8); background:rgba(255,90,31,0.10); }
.t-opt.down { border-color:rgba(255,68,56,0.8); background:rgba(255,68,56,0.10); }
.t-opt .emo { width:48px; height:48px; margin:0 auto; position:relative; }
.t-opt.up .emo { border:4px solid #FF5A1F; border-radius:50%; }
.t-opt.up .emo::after { content:""; position:absolute; left:50%; top:13px; width:12px; height:12px; border-top:4px solid #FF5A1F; border-right:4px solid #FF5A1F; transform:translateX(-50%) rotate(-45deg); }
.t-opt.down .emo::before { content:""; position:absolute; left:0; bottom:0; width:0; height:0; border-left:24px solid transparent; border-right:24px solid transparent; border-bottom:44px solid #FF4438; }
.t-opt.down .emo::after { content:"!"; position:absolute; left:0; right:0; bottom:-2px; text-align:center; font-weight:900; font-size:26px; color:#0B0E14; }
.t-opt .lab { margin-top:18px; font-weight:800; font-size:34px; line-height:1.2; color:#fff; }
.t-vs { display:flex; align-items:center; font-weight:900; font-size:34px; color:rgba(255,255,255,0.35); opacity:0; }
.t-cta { display:inline-flex; align-items:center; gap:18px; margin-top:76px; padding:24px 40px; border-radius:100px; background:#FF5A1F; opacity:0; }
.t-cta .ico { width:40px; height:40px; flex:none; border-radius:12px 12px 12px 4px; background:#fff; position:relative; }
.t-cta .ico::before { content:""; position:absolute; left:9px; top:12px; right:9px; height:4px; border-radius:2px; background:#FF5A1F; box-shadow:0 9px 0 #FF5A1F; }
.t-cta span { font-weight:800; font-size:36px; letter-spacing:0.01em; color:#0B0E14; }
.t-sign { position:absolute; left:0; right:0; top:1450px; display:flex; align-items:center; justify-content:center; gap:14px; opacity:0; }
.t-sign .m { width:48px; height:48px; }
.t-sign .w { font-weight:800; font-size:32px; color:rgba(255,255,255,0.9); }
""", """
    <div class="t-wrap">
      <div class="t-kicker" id="t-kicker">Góc nhìn của bạn</div>
      <div class="t-ctx" id="t-ctx"><span class="rc"></span>Vàng miếng SJC · chênh thế giới 17 triệu/lượng</div>
      <div class="t-head">
        <div class="ln"><span id="t-h1">Mức chênh 17 triệu:</span></div>
        <div class="ln"><span id="t-h2" class="o">đang dần hợp lý</span></div>
        <div class="ln"><span id="t-h3">hay <span class="r">vẫn còn quá cao</span>?</span></div>
      </div>
      <div class="t-opts">
        <div class="t-opt up" id="t-o1"><div class="emo"></div><div class="lab">Đang dần<br>hợp lý</div></div>
        <div class="t-vs" id="t-vs">VS</div>
        <div class="t-opt down" id="t-o2"><div class="emo"></div><div class="lab">Vẫn còn<br>quá cao</div></div>
      </div>
      <div class="t-cta" id="t-cta"><span class="ico"></span><span>Bình luận quan điểm của bạn</span></div>
    </div>
    <div class="t-sign" id="t-sign"><img class="m" src="public/logo.png" alt=""><span class="w">Tin Tức Số</span></div>
""", f"""
    tl.fromTo('#t-kicker',{{autoAlpha:0,y:-12}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0);
    tl.fromTo('#t-ctx',{{autoAlpha:0,y:-10}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0.15);
    tl.fromTo('#t-h1',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},0.2);
    tl.fromTo('#t-h2',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},{find(7, 'đang') - 0.1:.2f});
    tl.fromTo('#t-o1',{{autoAlpha:0,y:28,scale:0.92}},{{autoAlpha:1,y:0,scale:1,duration:0.42,ease:'back.out(1.5)'}},{find(7, 'lý') - 0.05:.2f});
    tl.fromTo('#t-h3',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},{find(7, 'hay') - 0.05:.2f});
    tl.fromTo('#t-vs',{{autoAlpha:0,scale:0.5}},{{autoAlpha:1,scale:1,duration:0.3,ease:'back.out(2)'}},{find(7, 'hay'):.2f});
    tl.fromTo('#t-o2',{{autoAlpha:0,y:28,scale:0.92}},{{autoAlpha:1,y:0,scale:1,duration:0.42,ease:'back.out(1.5)'}},{find(7, 'quá') - 0.05:.2f});
    tl.fromTo('#t-cta',{{autoAlpha:0,y:22}},{{autoAlpha:1,y:0,duration:0.44,ease:'power3.out'}},{t_hay - 0.1:.2f});
    tl.to('#t-cta',{{keyframes:[{{scale:1.04,duration:0.45,ease:'sine.inOut'}},{{scale:1,duration:0.45,ease:'sine.inOut'}},{{scale:1.04,duration:0.45,ease:'sine.inOut'}},{{scale:1,duration:0.45,ease:'sine.inOut'}}]}},{t_hay + 0.4:.2f});
    tl.fromTo('#t-sign',{{autoAlpha:0}},{{autoAlpha:1,duration:0.4}},{t_hay + 0.2:.2f});
""")
sfx += [('whoosh-short.mp3', FS[6] - 0.1, 0.5, 0.3), ('chime.mp3', FS[6] + t_hay, 1.0, 0.3)]

# ---------------- captions (karaoke) ----------------
caps_html, caps_js = [], []
cid = 0
for li in range(7):
    words = STT[li]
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


rnd = mulberry32(20261205)
stars = "".join(f'<circle cx="{rnd()*1080:.0f}" cy="{rnd()*1920:.0f}" r="{1.5 + rnd()*1.5:.1f}" fill="#fff" opacity="{0.15 + rnd()*0.25:.2f}"/>' for _ in range(42))

scenes = "\n".join(
    f'<div id="el-{fid}" class="scene clip" data-composition-id="{fid}" data-composition-src="compositions/frames/{fid}.html" data-start="{FS[i]}" data-duration="{FD[i]}" data-track-index="1"></div>'
    for i, fid in enumerate(frames))
voices = "\n".join(
    f'<audio id="el-voice-{i+1}" src="assets/voice/line{i+1}.mp3" data-start="{FS[i] + LEAD:.2f}" data-duration="{VD[i]:.3f}" data-track-index="10" data-audio-group="voiceover"></audio>'
    for i in range(7))
sfx_html = "\n".join(
    f'<audio id="el-sfx-{k}" src="assets/sfx/{s}" data-start="{max(0, st):.2f}" data-duration="{dd}" data-track-index="{32 if s[:5] == "click" else 30 + k % 2}" data-volume="{v}"></audio>'
    for k, (s, st, dd, v) in enumerate(sfx))
try:
    bgm_attrs = open('.bgm_attrs').read().strip()
except FileNotFoundError:
    bgm_attrs = ''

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
#caps {{ position:absolute; left:80px; right:180px; top:1545px; height:110px; z-index:85; pointer-events:none; }}
.cap {{ position:absolute; left:0; right:0; top:0; text-align:center; font-weight:800; font-size:42px; line-height:1.2; color:rgba(255,255,255,0.92); text-shadow:0 2px 12px rgba(0,0,0,0.9), 0 0 4px rgba(0,0,0,0.9); opacity:0; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
<div id="bg-depth">
  <div class="blob" style="width:640px;height:640px;background:radial-gradient(circle,rgba(255,90,31,0.20),transparent 70%);top:-120px;left:-160px;"></div>
  <div class="blob" style="width:560px;height:560px;background:radial-gradient(circle,rgba(255,68,56,0.16),transparent 70%);top:900px;right:-200px;"></div>
  <div class="blob" style="width:520px;height:520px;background:radial-gradient(circle,rgba(255,90,31,0.12),transparent 70%);bottom:-180px;left:200px;"></div>
  <svg id="bg-stars" viewBox="0 0 1080 1920">{stars}</svg>
</div>
{scenes}
<div id="brand-anchor"><div id="ba-source"><span class="dot"></span><span>Nguồn: VnExpress</span></div><div id="ba-brand"><span class="mark"><img src="public/logo.png" alt=""></span><span class="word">Tin Tức Số</span></div></div>
<div id="caps">
{chr(10).join(caps_html)}
</div>
{voices}
{sfx_html}
<audio id="el-bgm" src="assets/bgm/track.mp3" data-start="0" data-duration="{TOTAL}" data-track-index="20" data-volume="0.30" {bgm_attrs}></audio>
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
