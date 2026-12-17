#!/usr/bin/env python3
"""Build index.html + 7 frames for world-cup-2030-48-doi-chau-a-8-suat (style 7-timeline-chronology).
Timing = real Vbee voice durations (ffprobe) + ElevenLabs STT word timestamps."""
import json, subprocess, html, math

PAD = 0.30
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

TLCSS = """
.axis { position:absolute; width:4px; border-radius:2px; background:linear-gradient(180deg, #FF5A1F, rgba(255,90,31,0.25)); transform-origin:50% 0%; transform:scaleY(0); }
.haxis { position:absolute; height:4px; border-radius:2px; background:linear-gradient(90deg, rgba(255,90,31,0.3), #FF5A1F); transform-origin:0% 50%; transform:scaleX(0); }
.node { position:absolute; border-radius:50%; background:#0B0E14; border:5px solid #FF5A1F; box-shadow:0 0 24px rgba(255,90,31,0.45); transform:scale(0); }
.node.dim { border-color:rgba(255,255,255,0.45); box-shadow:none; }
.node.fill { background:#FF5A1F; }
"""

# ---------------- 01 HOOK (fixed brand layout + Bot Bán Hàng masthead) ----------------
frames['01-hook'] = frame('01-hook', """
#root { background:#0B0E14; }
.hk-photo { position:absolute; left:0; right:0; top:0; height:820px; overflow:hidden; background:#05070c; }
.hk-photo img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:55% 30%; }
.hk-scrim { position:absolute; inset:0; background:linear-gradient(180deg, rgba(11,14,20,0.10) 0%, rgba(11,14,20,0.25) 55%, rgba(11,14,20,0.99) 100%); }
.hk-credit { position:absolute; right:24px; top:720px; padding:5px 10px; border-radius:6px; background:rgba(11,14,20,0.78); font-weight:500; font-size:22px; color:rgba(255,255,255,0.9); }
.hk-panel { position:absolute; left:0; right:0; top:780px; bottom:0; background:#0B0E14; padding:52px 60px 80px; display:flex; flex-direction:column; align-items:flex-start; }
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
.hk-name { font-weight:900; font-size:100px; line-height:1.2; letter-spacing:-0.02em; color:#FF5A1F; white-space:nowrap; }
.hk-name.w { color:#fff; }
.hk-tags { display:flex; flex-direction:column; gap:24px; margin-top:60px; }
.hk-tag { display:flex; align-items:center; font-weight:800; font-size:42px; line-height:1.2; color:#fff; opacity:0; }
.hk-tag.hot { color:#FF5A1F; }
.hk-tag .dot { display:inline-block; width:16px; height:16px; border-radius:50%; background:currentColor; margin-right:18px; flex:none; }
""", """
<div class="hk-photo"><img src="assets/img/article-hero.jpg" alt=""><div class="hk-scrim"></div></div>
<div class="hk-credit">Ảnh: VnExpress</div>
<div class="hk-panel">
  <div class="hk-masthead"><div class="hk-logo"><img src="public/logo.png" alt=""></div><div class="hk-mw">Tin Tức Số</div><div class="hk-sep"></div><div class="hk-bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></div><div class="hk-bbw">Bot Bán Hàng</div></div>
  <div class="hk-badge"><span class="rg"><span class="dot"></span></span><span class="lbl">Nguồn: VnExpress · 16/12/2026</span></div>
  <div class="hk-name-wrap"><div class="hk-name w" id="hk-name1">World Cup 2030</div></div>
  <div class="hk-name-wrap"><div class="hk-name" id="hk-name2">vẫn 48 đội</div></div>
  <div class="hk-tags">
    <div class="hk-tag" id="hk-t1"><span class="dot"></span>FIFA bác phương án 64 đội</div>
    <div class="hk-tag hot" id="hk-t2"><span class="dot"></span>Vé vớt: 8 đội tranh 2 vé</div>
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
    tl.fromTo('#hk-t1',{autoAlpha:0,x:-18},{autoAlpha:1,x:0,duration:0.36,ease:'power2.out'},1.68);
    tl.fromTo('#hk-t2',{autoAlpha:0,x:-18},{autoAlpha:1,x:0,duration:0.36,ease:'power2.out'},1.92);
""")
sfx += [('impact-bass-1.mp3', 0.32, 0.6, 0.35)]

# ---------------- 02 WHAT HAPPENED (image card + panel + time badge + 2-node mini axis) ----------------
t_doha = find(2, 'doha'); t_hoi = find(2, 'hội'); t_co = find(2, 'cơ'); t_ky = find(2, 'kỷ')
frames['02-what'] = frame('02-what', TLCSS + """
#tb { position:absolute; left:470px; top:290px; padding:8px 16px; border-radius:10px; border:1.5px solid rgba(255,90,31,0.8); font-weight:800; font-size:24px; color:#FF5A1F; opacity:0; }
#img2 { left:64px; right:64px; top:370px; height:500px; }
#img2 img { object-position:55% 25%; }
#src2 { position:absolute; left:64px; top:900px; font-weight:700; font-size:26px; color:rgba(255,255,255,0.85); opacity:0; }
#src2 small { font-weight:500; font-size:22px; color:rgba(255,255,255,0.6); margin-left:8px; }
#hd { position:absolute; left:64px; right:64px; top:970px; font-weight:900; font-size:62px; line-height:1.16; }
#mx { position:absolute; left:64px; right:64px; top:1240px; height:210px; }
#mx .haxis { left:40px; right:40px; top:58px; }
#mx .node { top:42px; width:36px; height:36px; }
#n1 { left:30px; } #n2 { right:30px; width:44px !important; height:44px !important; top:38px !important; }
.ml { position:absolute; top:110px; opacity:0; }
.ml .d { font-weight:800; font-size:28px; }
.ml .s { margin-top:6px; font-weight:500; font-size:24px; color:rgba(255,255,255,0.72); }
#l1 { left:0; } #l2 { right:0; text-align:right; }
""", """
<div class="kick" id="kick"><span class="bar"></span>Hội đồng FIFA</div>
<div id="tb">16/12/2026 · Doha</div>
<div class="imgcard" id="img2"><img src="assets/img/article-hero.jpg" alt=""><div class="credit">Ảnh: VnExpress</div></div>
<div id="src2">Theo VnExpress<small>đối chiếu Dân Trí, Tuổi Trẻ</small></div>
<div id="hd"><div class="ln"><span id="h1">Chốt phân bổ suất dự</span></div><div class="ln"><span id="h2" class="o">World Cup 2030</span></div><div class="ln"><span id="h3">kỷ niệm 100 năm</span></div></div>
<div id="mx">
  <div class="haxis" id="mxa"></div>
  <div class="node dim" id="n1"></div><div class="node fill" id="n2"></div>
  <div class="ml" id="l1"><div class="d">Tháng 4/2025</div><div class="s">Đề xuất 64 đội</div></div>
  <div class="ml" id="l2"><div class="d o">16/12/2026</div><div class="s">Giữ nguyên 48 đội</div></div>
</div>
""", fade('#kick', 0.1) + pop('#tb', 0.25, 0.4) + slide('#img2', 0.15, 0.6, 50)
    + fade('#src2', 0.5)
    + wipe('#h1', t_hoi - 0.2) + wipe('#h2', t_co - 0.1) + wipe('#h3', t_ky - 0.15)
    + pop('#n1', t_doha) + fade('#l1', t_doha + 0.1)
    + f"    tl.to('#mxa',{{scaleX:1,duration:1.2,ease:'power2.inOut'}},{t_doha + 0.3:.2f});\n"
    + pop('#n2', t_doha + 1.45) + fade('#l2', t_doha + 1.55)
    + "    tl.to('#img2 img',{scale:1.08,duration:9,ease:'none'},0.2);\n")
sfx += [('whoosh-short.mp3', FS[1] - 0.1, 0.5, 0.3), ('pop.mp3', FS[1] + t_doha + 1.45, 0.4, 0.25)]

# ---------------- 03 KEY FACTS (vertical axis, 3 nodes: hosts / 46 slots / confed bars) ----------------
t_sau = find(3, 'sáu'); t_46 = find(3, '46'); t_chau = find(3, 'châu'); t_phi = find(3, 'phi'); t_a = find(3, 'á')
CONF = [('Châu Âu', 16, ''), ('Châu Phi', 9, ''), ('Châu Á', 8, 'hl'), ('Nam Mỹ', 6, ''), ('CONCACAF', 6, ''), ('Châu Đại Dương', 1, '')]
bars = "".join(
    f'<div class="cb {c}" id="cb{k}"><div class="cn">{n}</div><div class="ct"><div class="cf" id="cf{k}" style="width:{v/16*100:.1f}%"></div></div><div class="cv">{v}</div></div>'
    for k, (n, v, c) in enumerate(CONF))
frames['03-facts'] = frame('03-facts', TLCSS + """
#t3 { position:absolute; left:64px; right:64px; top:350px; font-weight:900; font-size:60px; line-height:1.15; }
#ax3 { left:94px; top:500px; height:930px; }
.nd3 { left:80px; width:32px; height:32px; }
.row { position:absolute; left:150px; right:64px; opacity:0; }
.row .t { font-weight:800; font-size:40px; line-height:1.2; }
.row .s { margin-top:8px; font-weight:500; font-size:26px; color:rgba(255,255,255,0.72); }
.hosts { display:flex; flex-wrap:wrap; gap:10px; margin-top:16px; }
.hosts span { padding:8px 16px; border-radius:100px; background:#121724; border:1.5px solid rgba(255,90,31,0.45); font-weight:700; font-size:24px; }
.cb { display:flex; align-items:center; gap:16px; height:56px; opacity:0; }
.cb .cn { width:250px; font-weight:700; font-size:27px; color:rgba(255,255,255,0.85); }
.cb .ct { flex:1; height:22px; border-radius:11px; background:rgba(255,255,255,0.07); overflow:hidden; }
.cb .cf { height:100%; border-radius:11px; background:rgba(255,255,255,0.45); transform-origin:0 50%; transform:scaleX(0); }
.cb .cv { width:56px; text-align:right; font-weight:900; font-size:34px; }
.cb.hl .cn, .cb.hl .cv { color:#FF5A1F; } .cb.hl .cf { background:linear-gradient(90deg,#FF5A1F,#FF4438); }
""", f"""
<div class="kick" id="kick"><span class="bar"></span>Phân bổ suất</div>
<div id="t3"><div class="ln"><span id="t3a"><span class="o">6 chủ nhà</span> + 46 suất trực tiếp</span></div></div>
<div class="axis" id="ax3"></div>
<div class="node nd3" id="d1" style="top:504px"></div>
<div class="node nd3" id="d2" style="top:794px"></div>
<div class="node nd3 fill" id="d3" style="top:984px"></div>
<div class="row" id="r1" style="top:496px"><div class="t">6 đội chủ nhà vào thẳng</div><div class="hosts"><span>Tây Ban Nha</span><span>Bồ Đào Nha</span><span>Morocco</span><span>Argentina</span><span>Uruguay</span><span>Paraguay</span></div></div>
<div class="row" id="r2" style="top:786px"><div class="t"><span class="o">46</span> suất trực tiếp</div><div class="s">Giữ nguyên như World Cup 2026, đã gồm 6 chủ nhà</div></div>
<div class="row" id="r3" style="top:976px"><div class="t">Suất trực tiếp theo châu lục</div></div>
<div class="row" id="r4" style="top:1050px;opacity:1">{bars}</div>
""", fade('#kick', 0.05) + wipe('#t3a', 0.15)
    + "    tl.to('#ax3',{scaleY:1,duration:%.2f,ease:'none'},0.3);\n" % (t_chau - 0.1)
    + pop('#d1', t_sau) + slide('#r1', t_sau + 0.05, 0.45, 24)
    + pop('#d2', t_46 - 0.1) + slide('#r2', t_46 - 0.05, 0.45, 24)
    + pop('#d3', t_chau - 0.2) + slide('#r3', t_chau - 0.15, 0.45, 24)
    + "".join(fade(f'#cb{k}', t_chau - 0.1 + k * 0.12, 0.3, -20, 0) + f"    tl.to('#cf{k}',{{scaleX:1,duration:0.6,ease:'power2.out'}},{t_chau + k * 0.12:.2f});\n" for k in range(6))
    + f"    tl.fromTo('#cb2',{{scale:1}},{{keyframes:[{{scale:1.04,duration:0.25}},{{scale:1,duration:0.25}}]}},{t_a:.2f});\n")
sfx += [('whoosh-short.mp3', FS[2] - 0.1, 0.5, 0.3), ('click-soft.mp3', FS[2] + t_chau - 0.1, 0.35, 0.28)]

# ---------------- 04 DATA MOMENT (dots 6 vs 8 + horizontal axis 33,3% -> 25%) ----------------
t_so = find(4, 'số'); t_tam = find(4, 'tám'); t_hai = find(4, 'hai'); t_ty = find(4, 'tỷ'); t_33 = find(4, '33,3%'); t_25 = find(4, '25%')
def dots(n, did):
    return "".join(f'<span class="dt{" g" if k < 2 else ""}" id="{did}{k}"></span>' for k in range(n))
frames['04-data'] = frame('04-data', TLCSS + """
#t4 { position:absolute; left:64px; right:64px; top:350px; font-weight:900; font-size:60px; line-height:1.15; }
.dr { position:absolute; left:64px; right:64px; height:150px; padding:26px 32px; }
.dr .lab { margin-bottom:18px; }
.dr .dots { display:flex; gap:18px; }
.dt { width:56px; height:56px; border-radius:50%; border:4px solid rgba(255,255,255,0.4); opacity:0; }
.dt.g { background:#FF5A1F; border-color:#FF5A1F; box-shadow:0 0 18px rgba(255,90,31,0.5); }
.dr .tag { position:absolute; right:32px; top:26px; font-weight:800; font-size:26px; color:rgba(255,255,255,0.75); }
#ax4 { left:150px; right:440px; top:1300px; }
#q1 { left:132px; top:1284px; width:36px; height:36px; }
#q2 { left:616px; top:1278px; width:48px; height:48px; }
#v1 { position:absolute; left:64px; top:1150px; width:180px; text-align:center; font-weight:900; font-size:56px; color:rgba(255,255,255,0.55); opacity:0; }
#v2 { position:absolute; left:380px; right:180px; top:1040px; text-align:center; font-weight:900; font-size:190px; line-height:1; color:#FF5A1F; opacity:0; white-space:nowrap; }
.yl { position:absolute; top:1350px; font-weight:700; font-size:26px; color:rgba(255,255,255,0.7); text-align:center; width:240px; opacity:0; }
#y1 { left:30px; } #y2 { left:520px; color:#fff; }
""", f"""
<div class="kick" id="kick"><span class="bar"></span>Vé vớt liên lục địa</div>
<div id="t4"><div class="ln"><span id="t4a">Thêm đội, <span class="r">không thêm vé</span></span></div></div>
<div class="card dr" id="dr1" style="top:500px"><div class="lab">World Cup 2026</div><div class="dots">{dots(6, 'a')}</div><div class="tag">6 đội · 2 vé</div></div>
<div class="card dr" id="dr2" style="top:690px;border-color:rgba(255,90,31,0.6)"><div class="lab" style="color:#FF5A1F">World Cup 2030</div><div class="dots">{dots(8, 'b')}</div><div class="tag" style="color:#FF5A1F">8 đội · 2 vé</div></div>
<div class="haxis" id="ax4"></div>
<div class="node dim" id="q1"></div><div class="node fill" id="q2"></div>
<div id="v1">33,3%</div>
<div id="v2"><span id="v2n">33</span>%</div>
<div class="yl" id="y1">2026<br>2/6 tấm vé</div>
<div class="yl" id="y2">2030<br>2/8 tấm vé</div>
""", fade('#kick', 0.05) + wipe('#t4a', 0.15)
    + slide('#dr1', t_so - 0.1, 0.4, 24) + "".join(pop(f'#a{k}', t_so + 0.1 + k * 0.06, 0.3) for k in range(6))
    + slide('#dr2', t_tam - 0.3, 0.4, 24) + "".join(pop(f'#b{k}', t_tam - 0.1 + k * 0.06, 0.3) for k in range(8))
    + pop('#q1', t_ty - 0.1) + fade('#v1', t_33 - 0.2) + fade('#y1', t_33 - 0.1)
    + f"    tl.to('#ax4',{{scaleX:1,duration:{max(0.6, t_25 - t_33):.2f},ease:'power2.inOut'}},{t_33:.2f});\n"
    + pop('#q2', t_25 - 0.05) + fade('#v2', t_33 + 0.2, 0.4, 0, 20) + fade('#y2', t_25)
    + count('#v2n', 33, 25, t_33 + 0.25, max(0.7, t_25 - t_33 - 0.2), fmt='int'))
sfx += [('whoosh-short.mp3', FS[3] - 0.1, 0.5, 0.3), ('impact-bass-1.mp3', FS[3] + t_25 - 0.05, 0.6, 0.3)]

# ---------------- 05 CONTEXT (vertical chronology 1930 -> 2030, axis draws via scaleY) ----------------
t_1930 = find(5, '1930'); t_2022 = find(5, '2022'); t_thang = find(5, 'tháng'); t_vap = find(5, 'vấp'); t_end = find(5, 'á')
EV = [('1930', 'Uruguay đăng cai kỳ World Cup đầu tiên', '', t_1930),
      ('2022', 'Qatar: 32 đội', '', t_2022),
      ('4/2025', 'Nam Mỹ (CONMEBOL) đề xuất 64 đội', 'UEFA, AFC lên tiếng phản đối', t_thang),
      ('2026', 'Mỹ, Canada, Mexico: 48 đội', '', t_end - 0.9),
      ('2030', '100 năm: vẫn 48 đội', '6 chủ nhà, 3 châu lục', t_end - 0.2)]
ev_html, ev_js = [], ''
for k, (y, t, s, tt) in enumerate(EV):
    top = 470 + k * 195
    big = k == 4
    sz = 30 + k * 4
    ev_html.append(f'<div class="node{" fill" if big else ""}" id="e{k}" style="left:{150 - sz/2 + 2:.0f}px;top:{top + 26 - sz/2:.0f}px;width:{sz}px;height:{sz}px"></div>'
                   f'<div class="ev{" big" if big else ""}" id="ev{k}" style="top:{top}px"><div class="y">{y}</div><div class="tx">{t}</div>{f"<div class=s>{s}</div>" if s else ""}</div>')
    ev_js += pop(f'#e{k}', tt - 0.1) + fade(f'#ev{k}', tt - 0.05, 0.4, 24, 0)
frames['05-context'] = frame('05-context', TLCSS + """
#t5 { position:absolute; left:64px; right:64px; top:350px; font-weight:900; font-size:56px; line-height:1.15; }
#ax5 { left:150px; top:490px; height:820px; }
.ev { position:absolute; left:220px; right:64px; opacity:0; }
.ev .y { font-weight:900; font-size:44px; color:#FF5A1F; line-height:1.1; }
.ev .tx { margin-top:6px; font-weight:700; font-size:32px; line-height:1.2; }
.ev .s { margin-top:4px; font-weight:500; font-size:24px; color:rgba(255,255,255,0.65); }
.ev.big { padding:18px 26px; margin-left:-26px; border-radius:18px; background:#121724; border:1.5px solid rgba(255,90,31,0.6); box-shadow:0 0 40px rgba(255,90,31,0.14); }
.ev.big .y { font-size:60px; }
""", f"""
<div class="kick" id="kick"><span class="bar"></span>Nhìn lại chặng đường</div>
<div id="t5"><div class="ln"><span id="t5a">World Cup qua các mốc</span></div></div>
<div class="axis" id="ax5"></div>
{''.join(ev_html)}
""", fade('#kick', 0.05) + wipe('#t5a', 0.15)
    + f"    tl.to('#ax5',{{scaleY:1,duration:{t_end - 0.4 - t_1930:.2f},ease:'none'}},{t_1930 - 0.2:.2f});\n"
    + ev_js)
sfx += [('whoosh-short.mp3', FS[4] - 0.1, 0.5, 0.3), ('click-soft.mp3', FS[4] + t_thang - 0.1, 0.35, 0.25), ('pop.mp3', FS[4] + t_end - 0.3, 0.4, 0.28)]

# ---------------- 06 IMPACT (2 final nodes become blocks + VN image + FIFA ranking chips) ----------------
t_thang6 = find(6, 'thắng'); t_iraq = find(6, 'iraq'); t_le = find(6, 'lễ'); t_hoan = find(6, 'hoãn'); t_vn = find(6, 'việt'); t_99 = find(6, '99')
RK = [('Thái Lan', '90', ''), ('Việt Nam', '99', 'hl'), ('Indonesia', '116', ''), ('Malaysia', '133', '')]
rk = "".join(f'<div class="rk {c}" id="rk{k}"><div class="n">{n}</div><div class="c">{c2}</div></div>' for k, (c2, n, c) in enumerate(RK))
frames['06-impact'] = frame('06-impact', TLCSS + """
#img6 { left:64px; right:64px; top:350px; height:340px; }
#img6 img { object-position:50% 30%; }
#ax6 { left:94px; top:760px; height:660px; }
.nd6 { left:78px; width:36px; height:36px; }
.blk { position:absolute; left:150px; right:64px; padding:26px 30px; }
.blk .t { font-weight:900; font-size:44px; line-height:1.15; }
.blk .s { margin-top:10px; font-weight:500; font-size:26px; line-height:1.3; color:rgba(255,255,255,0.75); }
#b1 { top:740px; } #b2 { top:1010px; border-color:rgba(255,90,31,0.5); }
.rks { display:flex; gap:12px; margin-top:20px; }
.rk { flex:1; padding:14px 6px; border-radius:14px; background:rgba(255,255,255,0.05); text-align:center; opacity:0; }
.rk .n { font-weight:900; font-size:46px; line-height:1; }
.rk .c { margin-top:8px; font-weight:600; font-size:21px; color:rgba(255,255,255,0.75); }
.rk.hl { background:rgba(255,90,31,0.16); border:1.5px solid #FF5A1F; }
.rk.hl .n, .rk.hl .c { color:#FF5A1F; }
""", f"""
<div class="imgcard" id="img6"><img src="assets/img/vn-team.jpg" alt=""><div class="credit">Ảnh: Dân Trí</div></div>
<div class="axis" id="ax6"></div>
<div class="node nd6" id="k1" style="top:776px"></div>
<div class="node nd6 fill" id="k2" style="top:1046px"></div>
<div class="card blk" id="b1"><div class="lab">Vé vớt · đại diện châu Á</div><div class="t" style="margin-top:8px">Phải thắng <span class="r">2 trận</span> mới có vé</div><div class="s">Không còn miễn bán kết như Iraq năm 2026</div></div>
<div class="card blk" id="b2"><div class="lab">AFC hoãn bốc thăm vòng loại</div><div class="t" style="margin-top:8px">Chờ quyết định của <span class="o">FIFA</span></div><div class="s">Bảng xếp hạng FIFA hiện tại</div><div class="rks">{rk}</div></div>
""", slide('#img6', 0.1, 0.5, 40) + "    tl.to('#img6 img',{scale:1.07,duration:11,ease:'none'},0.2);\n"
    + f"    tl.to('#ax6',{{scaleY:1,duration:{t_hoan - 0.2:.2f},ease:'none'}},0.4);\n"
    + pop('#k1', 0.6) + slide('#b1', 0.65, 0.45, 24)
    + pop('#k2', t_le - 0.1) + slide('#b2', t_le - 0.05, 0.45, 24)
    + "".join(pop(f'#rk{k}', t_vn - 0.3 + k * 0.1, 0.35) for k in range(4))
    + f"    tl.fromTo('#rk1',{{scale:1}},{{keyframes:[{{scale:1.08,duration:0.25}},{{scale:1,duration:0.25}}]}},{t_99:.2f});\n")
sfx += [('whoosh-short.mp3', FS[5] - 0.1, 0.5, 0.3), ('pop.mp3', FS[5] + t_99, 0.4, 0.28)]

# ---------------- 07 CTA (fixed brand layout, orange) ----------------
t_bao = find(7, 'bảo'); t_hay = find(7, 'hay'); t_khep = find(7, 'khép'); t_hay2 = find(7, 'hãy')
CTA_CSS = """
#root::before { content:""; position:absolute; inset:0; background:radial-gradient(80% 50% at 50% 38%, rgba(255,90,31,0.16), transparent 60%); }
.t-wrap { position:absolute; left:64px; right:64px; top:400px; text-align:center; }
.t-kicker { font-weight:700; font-size:28px; letter-spacing:0.26em; text-transform:uppercase; color:#FF5A1F; opacity:0; }
.t-head { margin-top:34px; font-weight:900; font-size:66px; line-height:1.14; color:#fff; }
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
.t-vs { display:flex; align-items:center; font-weight:900; font-size:36px; color:#6e6463; opacity:0; }
.t-cta { display:inline-flex; align-items:center; gap:18px; margin-top:70px; padding:24px 42px; border-radius:100px; background:#FF5A1F; opacity:0; }
.t-cta .ico { width:42px; height:42px; flex:none; border-radius:12px 12px 12px 4px; background:#fff; position:relative; }
.t-cta .ico::before { content:""; position:absolute; left:9px; top:13px; right:9px; height:4px; border-radius:2px; background:#FF5A1F; box-shadow:0 9px 0 #FF5A1F; }
.t-cta span { font-weight:800; font-size:36px; letter-spacing:0.01em; color:#1a0800; }
.t-sign { position:absolute; left:0; right:0; top:1420px; display:flex; align-items:center; justify-content:center; gap:12px; opacity:0; }
.t-sign .m { width:44px; height:44px; } .t-sign .b { width:41px; height:44px; }
.t-sign .w { font-weight:800; font-size:30px; color:rgba(255,255,255,0.85); }
.t-sign .sp { width:1.5px; height:30px; background:rgba(255,255,255,0.35); margin:0 4px; }
"""
frames['07-cta'] = frame('07-cta', CTA_CSS, """
<div class="t-wrap">
  <div class="t-kicker" id="t-kicker">Góc nhìn của bạn</div>
  <div class="t-head"><div class="ln"><span id="t-h1">Giữ 48 đội:</span></div><div class="ln"><span id="t-h2"><span class="o">chất lượng</span> hay <span class="r">khép cửa</span>?</span></div></div>
  <div class="t-sub" id="t-sub">FIFA bác phương án 64 đội ngày 16/12/2026</div>
  <div class="t-opts">
    <div class="t-opt up" id="t-o1"><div class="emo"></div><div class="olab">Bảo vệ chất lượng<br>giải đấu</div></div>
    <div class="t-vs" id="t-vs">VS</div>
    <div class="t-opt down" id="t-o2"><div class="emo"></div><div class="olab">Khép cơ hội đội<br>như Việt Nam</div></div>
  </div>
  <div class="t-cta" id="t-cta"><span class="ico"></span><span>Bình luận quan điểm của bạn</span></div>
</div>
<div class="t-sign" id="t-sign"><img class="m" src="public/logo.png" alt=""><span class="w">Tin Tức Số</span><span class="sp"></span><img class="b" src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></div>
""", f"""    tl.fromTo('#t-kicker',{{autoAlpha:0,y:-12}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0.05);
    tl.fromTo('#t-h1',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},0.2);
    tl.fromTo('#t-h2',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},0.4);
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


fix(1, 'tám', '8')
fix(3, 'Sáu', '6')
fix(4, 'sáu', '6')
fix(4, 'tám', '8')
fix(4, 'hai', '2')
fix(6, 'hai', '2')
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


rnd = mulberry32(20261217)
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
<div id="brand-anchor"><div id="ba-source"><span class="dot"></span><span>Nguồn: VnExpress</span></div><div id="ba-brand"><span class="mark"><img src="public/logo.png" alt=""></span><span class="word">Tin Tức Số</span><span class="sep"></span><span class="bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></span></div></div>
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
