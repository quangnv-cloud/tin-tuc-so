#!/usr/bin/env python3
"""Build index.html + 7 frames for cao-toc-ha-noi-hai-phong-tang-phi-12-phan-tram (style 7-timeline-chronology).
Timing = real Vbee voice durations (ffprobe) + ElevenLabs STT word timestamps."""
import json, subprocess, html, math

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
.ring { display:block; overflow:visible; }
.ring .trk { fill:none; stroke:rgba(255,255,255,0.10); }
.ring .arc { fill:none; stroke-linecap:round; opacity:0; }
.glow { box-shadow:0 0 40px rgba(255,90,31,0.14); }
"""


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


def ring(rid, size, sw, color='#FF5A1F', cls=''):
    """SVG radial: track + arc starting at 12 o'clock. Arc hidden (opacity 0, full dashoffset) until drawn."""
    r = (size - sw) / 2
    c = 2 * math.pi * r
    return (f'<svg class="ring {cls}" width="{size}" height="{size}" viewBox="0 0 {size} {size}">'
            f'<circle class="trk" cx="{size/2}" cy="{size/2}" r="{r:.1f}" stroke-width="{sw}"/>'
            f'<circle class="arc" id="{rid}" cx="{size/2}" cy="{size/2}" r="{r:.1f}" stroke-width="{sw}" stroke="{color}" '
            f'stroke-dasharray="{c:.1f}" stroke-dashoffset="{c:.1f}" transform="rotate(-90 {size/2} {size/2})"/></svg>'), c


def draw(rid, c, pct, t, d=0.9, ease='power2.out', frm=0.0):
    return (f"    tl.fromTo('#{rid}',{{opacity:0,strokeDashoffset:{c*(1-frm):.1f}}},"
            f"{{opacity:1,strokeDashoffset:{c*(1-pct):.1f},duration:{d},ease:'{ease}'}},{t:.2f});\n")


def smash(T):
    return f"""    tl.fromTo('#cutflash',{{opacity:0}},{{opacity:0.55,duration:0.05,ease:'none'}},{T:.2f});
    tl.to('#cutflash',{{opacity:0,duration:0.16,ease:'power1.in'}},{T + 0.06:.2f});
    tl.fromTo('#content',{{scale:1}},{{scale:0.986,duration:0.06,ease:'power1.out'}},{T:.2f});
    tl.to('#content',{{scale:1,duration:0.14,ease:'power2.out'}},{T + 0.08:.2f});
"""


DOTS = "String(v).replace(/\\B(?=(\\d{3})+(?!\\d))/g,'.')"


def count(sel, start, end, t, d, fmt="v"):
    return (f"    (function(){{var o={{v:{start}}};var el=document.querySelector('{sel}');"
            f"tl.to(o,{{v:{end},duration:{d},ease:'power2.out',onUpdate:function(){{var v=Math.round(o.v);el.textContent={fmt};}}}},{t:.2f});}})();\n")


frames = {}
sfx = []

TL_CSS = """
.axis { position:absolute; width:4px; border-radius:2px; background:linear-gradient(180deg, rgba(255,90,31,0.9), rgba(255,90,31,0.25)); transform-origin:50% 0%; transform:scaleY(0); }
.axis-h { position:absolute; height:4px; border-radius:2px; background:linear-gradient(90deg, rgba(255,255,255,0.25), rgba(255,90,31,0.95)); transform-origin:0% 50%; transform:scaleX(0); }
.node { position:absolute; border-radius:50%; background:#0B0E14; border:5px solid #FF5A1F; transform:scale(0); }
.node.big { box-shadow:0 0 0 10px rgba(255,90,31,0.16), 0 0 40px rgba(255,90,31,0.5); }
.node.dim { border-color:rgba(255,255,255,0.45); }
"""

# ---------------- 01 HOOK (fixed brand layout) ----------------
d = FD[0]
frames['01-hook'] = frame('01-hook', """
.hk-photo { position:absolute; left:0; right:0; top:0; height:880px; overflow:hidden; background:#05070c; }
.hk-photo img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:50% 45%; }
.hk-scrim { position:absolute; inset:0; background:linear-gradient(180deg, rgba(11,14,20,0.25) 0%, rgba(11,14,20,0) 40%, rgba(11,14,20,0.99) 100%); }
.hk-panel { position:absolute; left:0; right:0; top:770px; padding:30px 64px 0; display:flex; flex-direction:column; align-items:flex-start; }
.hk-masthead { display:flex; align-items:center; gap:14px; margin-bottom:26px; opacity:0; }
.hk-logo { width:60px; height:60px; flex:none; } .hk-logo img { display:block; width:100%; height:100%; }
.hk-mw { font-weight:800; font-size:34px; color:#fff; }
.hk-badge { display:inline-flex; align-items:center; gap:10px; padding:11px 19px; border-radius:9px; border:1.5px solid rgba(255,90,31,0.85); background:rgba(255,90,31,0.12); margin-bottom:24px; opacity:0; }
.hk-badge .d { width:8px; height:8px; border-radius:50%; background:#FF5A1F; flex:none; }
.hk-badge span { font-weight:500; font-size:24px; letter-spacing:0.03em; color:#fff; white-space:nowrap; }
.hk-name-wrap { overflow:hidden; padding-bottom:6px; }
.hk-name { font-weight:900; font-size:80px; line-height:1.04; letter-spacing:-0.02em; color:#fff; white-space:nowrap; }
.hk-name.o { font-size:118px; color:#FF5A1F; }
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
      <div class="hk-badge"><span class="d"></span><span>Nguồn: VnExpress · 3/12/2026</span></div>
      <div class="hk-name-wrap"><div class="hk-name" id="hk-n1">Cao tốc</div></div>
      <div class="hk-name-wrap"><div class="hk-name" id="hk-n2">Hà Nội – Hải Phòng</div></div>
      <div class="hk-name-wrap"><div class="hk-name o" id="hk-n3">tăng phí 12%</div></div>
      <div class="hk-sub" id="hk-sub">Từ <b>1/1/2027</b> · ô tô dưới 12 chỗ <b>246.000 đ</b>/lượt</div>
      <div class="hk-tags">
        <div class="hk-tag warn" id="hk-t1"><span class="dot"></span>Tăng với 3 nhóm xe</div>
        <div class="hk-tag" id="hk-t2"><span class="dot"></span>Xe tải nặng giữ nguyên</div>
      </div>
    </div>
""", f"""
    tl.fromTo('.hk-photo',{{autoAlpha:0,scale:1.1}},{{autoAlpha:1,scale:1,duration:0.9,ease:'power2.out'}},0);
    tl.fromTo('.hk-panel',{{autoAlpha:0,y:48}},{{autoAlpha:1,y:0,duration:0.55,ease:'power3.out'}},0.05);
    tl.fromTo('.hk-masthead',{{autoAlpha:0,y:14}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0.22);
    tl.fromTo('.hk-badge',{{autoAlpha:0,scale:0.9}},{{autoAlpha:1,scale:1,duration:0.36,ease:'back.out(1.7)'}},0.42);
    tl.fromTo('#hk-n1',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},0.55);
    tl.fromTo('#hk-n2',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},0.75);
    tl.fromTo('#hk-n3',{{yPercent:118}},{{yPercent:0,duration:0.6,ease:'power4.out'}},1.0);
    tl.fromTo('#hk-sub',{{autoAlpha:0,y:16}},{{autoAlpha:1,y:0,duration:0.45,ease:'power2.out'}},1.5);
    tl.fromTo('#hk-t1',{{autoAlpha:0,x:-18}},{{autoAlpha:1,x:0,duration:0.36,ease:'power2.out'}},2.0);
    tl.fromTo('#hk-t2',{{autoAlpha:0,x:-18}},{{autoAlpha:1,x:0,duration:0.36,ease:'power2.out'}},2.3);
    tl.to('.hk-photo img',{{scale:1.06,duration:{d},ease:'none'}},0);
""")
sfx += [('impact-bass-1.mp3', 1.0, 0.6, 0.35), ('pop.mp3', 2.0, 0.4, 0.3)]

# ---------------- 02 WHAT HAPPENED (photo card + time badge + roadmap line) ----------------
d = FD[1]
t_lo = find(2, 'lộ')
t_ba = find(2, 'ba')
t_hop = find(2, 'hợp')
frames['02-what'] = frame('02-what', TL_CSS + """
.w-card { position:absolute; left:64px; right:64px; top:300px; height:560px; border-radius:22px; overflow:hidden; border:1.5px solid rgba(255,255,255,0.12); opacity:0; }
.w-card img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:50% 50%; }
.w-krow { position:absolute; left:64px; top:910px; display:flex; align-items:center; gap:18px; opacity:0; }
.w-krow .k { display:flex; align-items:center; gap:12px; font-weight:700; font-size:26px; letter-spacing:0.22em; text-transform:uppercase; color:#FF5A1F; }
.w-krow .k .bar { width:36px; height:4px; border-radius:2px; background:#FF5A1F; }
.w-time { display:inline-flex; align-items:center; gap:10px; padding:8px 16px; border-radius:100px; background:#FF5A1F; font-weight:800; font-size:26px; color:#0B0E14; }
.w-time .c { width:18px; height:18px; border-radius:50%; border:3px solid #0B0E14; position:relative; }
.w-time .c::after { content:""; position:absolute; left:5px; top:1px; width:3px; height:7px; background:#0B0E14; }
.w-head { position:absolute; left:64px; right:64px; top:1000px; font-weight:900; font-size:68px; line-height:1.14; color:#fff; }
.w-head .ln { overflow:hidden; } .w-head .ln > span { display:block; }
.w-head .o { color:#FF5A1F; }
.w-box { position:absolute; left:64px; right:64px; top:1235px; padding:34px 36px; border-radius:20px; background:rgba(18,23,36,0.88); border:1.5px solid rgba(255,255,255,0.10); opacity:0; }
.w-row { display:flex; justify-content:space-between; align-items:baseline; gap:20px; padding:16px 0; font-size:32px; }
.w-row + .w-row { border-top:1px solid rgba(255,255,255,0.10); }
.w-row .l { font-weight:600; color:rgba(255,255,255,0.6); white-space:nowrap; }
.w-row .v { font-weight:800; color:#fff; text-align:right; }
.w-row .v b { color:#FF5A1F; }
""", f"""
    <div class="w-card glow" id="w-card"><img src="assets/img/article-hero.jpg" alt=""><div class="credit">Ảnh: VnExpress</div></div>
    <div class="w-krow" id="w-krow"><div class="k"><span class="bar"></span>Chuyện gì xảy ra</div><div class="w-time"><span class="c"></span>Từ 1/1/2027</div></div>
    <div class="w-head">
      <div class="ln"><span id="w-h1">Điều chỉnh phí theo</span></div>
      <div class="ln"><span id="w-h2"><span class="o">lộ trình 3 năm/lần</span></span></div>
    </div>
    <div class="w-box" id="w-box">
      <div class="w-row"><span class="l">Chủ đầu tư</span><span class="v">VIDIFI</span></div>
      <div class="w-row"><span class="l">Căn cứ</span><span class="v">Hợp đồng BOT với <b>Cục Đường bộ VN</b></span></div>
    </div>
""", f"""
    tl.fromTo('#w-card',{{autoAlpha:0,y:40,scale:0.96}},{{autoAlpha:1,y:0,scale:1,duration:0.7,ease:'power3.out'}},0);
    tl.to('#w-card img',{{scale:1.07,duration:{d},ease:'none'}},0);
    tl.fromTo('#w-krow',{{autoAlpha:0,x:-20}},{{autoAlpha:1,x:0,duration:0.45,ease:'power2.out'}},0.4);
    tl.fromTo('#w-h1',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},{t_lo - 0.7:.2f});
    tl.fromTo('#w-h2',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},{t_ba - 0.3:.2f});
    tl.fromTo('#w-box',{{autoAlpha:0,y:30}},{{autoAlpha:1,y:0,duration:0.5,ease:'power3.out'}},{t_hop - 0.2:.2f});
""")
sfx += [('whoosh-short.mp3', FS[1] - 0.1, 0.5, 0.25), ('pop.mp3', FS[1] + t_ba - 0.3, 0.4, 0.3)]

# ---------------- 03 KEY FACTS (vertical axis, 3 nodes) ----------------
d = FD[2]
facts = [
    ('f1', 'Tăng 12%', 'Nhóm 1 · 2 · 3', 'Ba nhóm xe <b>tăng phí</b>', find(3, 'Ba')),
    ('f2', 'Áp dụng với', 'Ô tô chở người các loại', 'xe buýt · <b>xe tải dưới 10 tấn</b>', find(3, 'ô')),
    ('f3', 'Đã bao gồm', '8% thuế GTGT', 'trong <b>mức phí mới</b>', find(3, 'Mức')),
]
rows, fjs = [], []
for k, (fid, lab, l1, l2, t) in enumerate(facts):
    top = 400 + k * 355
    rows.append(f'<div class="node" id="{fid}-n" style="left:84px;top:{top + 128}px;width:44px;height:44px"></div>'
                f'<div class="f-card" id="{fid}" style="top:{top}px"><div class="f-lab">{lab}</div><div class="f-l1">{l1}</div><div class="f-l2">{l2}</div></div>')
    fjs.append(f"    tl.fromTo('#{fid}-n',{{scale:0}},{{scale:1,duration:0.4,ease:'back.out(2.2)'}},{max(0.1, t - 0.3):.2f});\n")
    fjs.append(f"    tl.fromTo('#{fid}',{{autoAlpha:0,x:-30}},{{autoAlpha:1,x:0,duration:0.5,ease:'power3.out'}},{max(0.15, t - 0.2):.2f});\n")
    sfx.append(('click-soft.mp3', FS[2] + max(0.1, t - 0.3), 0.3, 0.3))
frames['03-facts'] = frame('03-facts', TL_CSS + """
.f-card { position:absolute; left:170px; right:64px; height:300px; padding:36px 40px; border-radius:22px; background:rgba(18,23,36,0.86); border:1.5px solid rgba(255,255,255,0.08); display:flex; flex-direction:column; justify-content:center; opacity:0; }
.f-lab { font-weight:700; font-size:24px; letter-spacing:0.2em; text-transform:uppercase; color:#FF5A1F; }
.f-l1 { margin-top:14px; font-weight:900; font-size:56px; line-height:1.1; color:#fff; }
.f-l2 { margin-top:12px; font-weight:600; font-size:34px; line-height:1.25; color:rgba(255,255,255,0.85); }
.f-l2 b { color:#FF5A1F; font-weight:800; }
""", f"""
    <div class="kick" id="f-kick"><span class="bar"></span>Những điểm chính</div>
    <div class="axis" id="f-axis" style="left:104px;top:420px;height:1010px"></div>
    {''.join(rows)}
""", "    tl.fromTo('#f-kick',{autoAlpha:0,x:-16},{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'},0.05);\n"
   f"    tl.fromTo('#f-axis',{{scaleY:0}},{{scaleY:1,duration:{max(2.0, facts[2][4] - 0.2):.2f},ease:'power1.inOut'}},0.1);\n" + "".join(fjs))

# ---------------- 04 DATA MOMENT (horizontal axis: 220.000 -> 246.000) ----------------
d = FD[3]
t246 = find(4, '246.000')
t26 = find(4, '26.000')
t31 = find(4, '31')
t460 = find(4, '460.000')
t49 = find(4, '49.000')
frames['04-data'] = frame('04-data', TL_CSS + """
.d-lab { position:absolute; left:64px; right:64px; top:350px; text-align:center; font-weight:700; font-size:28px; letter-spacing:0.16em; text-transform:uppercase; color:rgba(255,255,255,0.7); opacity:0; }
.d-num { position:absolute; left:0; right:0; top:428px; text-align:center; font-weight:900; font-size:200px; line-height:1; letter-spacing:-0.03em; color:#FF5A1F; opacity:0; }
.d-unit { position:absolute; left:0; right:0; top:650px; text-align:center; font-weight:700; font-size:40px; color:#fff; opacity:0; }
.d-chip { position:absolute; left:50%; top:722px; transform:translateX(-50%); padding:10px 26px; border-radius:100px; background:rgba(255,68,56,0.14); border:2px solid #FF4438; font-weight:800; font-size:36px; color:#FF4438; white-space:nowrap; opacity:0; }
.d-nl { position:absolute; top:890px; font-weight:600; font-size:26px; line-height:1.35; color:rgba(255,255,255,0.6); opacity:0; }
.d-nl b { display:block; font-weight:900; font-size:40px; color:#fff; }
.d-nl.r { text-align:right; } .d-nl.r b { color:#FF5A1F; }
.d-tab { position:absolute; left:64px; right:64px; top:1035px; border-radius:20px; background:rgba(18,23,36,0.88); border:1.5px solid rgba(255,255,255,0.10); overflow:hidden; }
.d-tr { display:flex; align-items:center; padding:0 30px; height:96px; font-size:32px; opacity:0; }
.d-tr + .d-tr { border-top:1px solid rgba(255,255,255,0.08); }
.d-tr.hd { height:62px; font-weight:700; font-size:21px; letter-spacing:0.14em; text-transform:uppercase; color:rgba(255,255,255,0.5); opacity:1; background:rgba(255,255,255,0.03); }
.d-tr .g { width:300px; font-weight:700; color:#fff; } .d-tr .g small { display:block; font-weight:500; font-size:21px; color:rgba(255,255,255,0.55); }
.d-tr .a { width:200px; font-weight:600; color:rgba(255,255,255,0.55); }
.d-tr .b { flex:1; font-weight:900; color:#FF5A1F; }
.d-tr .p { width:150px; text-align:right; font-weight:800; color:#FF4438; }
.d-tr.on { background:rgba(255,90,31,0.10); }
.d-note { position:absolute; left:64px; right:64px; top:1448px; text-align:center; font-weight:500; font-size:22px; color:rgba(255,255,255,0.55); opacity:0; }
""", f"""
    <div class="kick" id="d-kick"><span class="bar"></span>Chặng dài nhất · vành đai 3 → Tân Vũ</div>
    <div class="d-lab" id="d-lab">Ô tô dưới 12 chỗ · nhóm 1</div>
    <div class="d-num" id="d-num">220.000</div>
    <div class="d-unit" id="d-unit">đồng mỗi lượt</div>
    <div class="d-chip" id="d-chip">+26.000 đ</div>
    <div class="axis-h" id="d-axis" style="left:120px;width:840px;top:838px"></div>
    <div class="node dim" id="d-n1" style="left:100px;top:818px;width:44px;height:44px"></div>
    <div class="node big" id="d-n2" style="left:920px;top:808px;width:64px;height:64px"></div>
    <div class="d-nl" id="d-l1" style="left:64px">Hiện hành<b>220.000</b></div>
    <div class="d-nl r" id="d-l2" style="right:64px">Từ 1/1/2027<b>246.000</b></div>
    <div class="d-tab">
      <div class="d-tr hd"><span class="g">Nhóm xe</span><span class="a">Hiện hành</span><span class="b" style="color:rgba(255,255,255,0.5)">Từ 1/1/2027</span><span class="p" style="color:rgba(255,255,255,0.5)">Tăng</span></div>
      <div class="d-tr" id="d-r1"><span class="g">Nhóm 1<small>dưới 12 chỗ</small></span><span class="a">220.000</span><span class="b">246.000</span><span class="p">+26.000</span></div>
      <div class="d-tr" id="d-r2"><span class="g">Nhóm 2<small>12 – 30 chỗ</small></span><span class="a">308.000</span><span class="b">345.000</span><span class="p">+37.000</span></div>
      <div class="d-tr" id="d-r3"><span class="g">Nhóm 3<small>từ 31 chỗ</small></span><span class="a">411.000</span><span class="b">460.000</span><span class="p">+49.000</span></div>
    </div>
    <div class="d-note" id="d-note">Đơn vị: đồng/lượt, đã gồm VAT · Mức hiện hành = mức mới − mức tăng (theo số liệu VnExpress)</div>
""", f"""
    tl.fromTo('#d-kick',{{autoAlpha:0,x:-16}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},0.05);
    tl.fromTo('#d-lab',{{autoAlpha:0}},{{autoAlpha:1,duration:0.4}},{t246 - 1.3:.2f});
    tl.fromTo('#d-num',{{autoAlpha:0,scale:0.85}},{{autoAlpha:1,scale:1,duration:0.5,ease:'power3.out'}},{t246 - 1.2:.2f});
    tl.fromTo('#d-unit',{{autoAlpha:0}},{{autoAlpha:1,duration:0.4}},{t246 - 1.0:.2f});
    tl.fromTo('#d-n1',{{scale:0}},{{scale:1,duration:0.4,ease:'back.out(2)'}},{t246 - 1.0:.2f});
    tl.fromTo('#d-l1',{{autoAlpha:0,y:10}},{{autoAlpha:1,y:0,duration:0.4}},{t246 - 0.9:.2f});
    tl.fromTo('#d-axis',{{scaleX:0}},{{scaleX:1,duration:1.0,ease:'power2.inOut'}},{t246 - 0.4:.2f});
{count('#d-num', 220000, 246000, t246 - 0.4, 1.0, DOTS)}
    tl.fromTo('#d-n2',{{scale:0}},{{scale:1,duration:0.45,ease:'back.out(2.2)'}},{t246 + 0.55:.2f});
    tl.fromTo('#d-l2',{{autoAlpha:0,y:10}},{{autoAlpha:1,y:0,duration:0.4}},{t246 + 0.6:.2f});
    tl.fromTo('#d-chip',{{autoAlpha:0,scale:0.6}},{{autoAlpha:1,scale:1,duration:0.4,ease:'back.out(2)'}},{t26 - 0.1:.2f});
    tl.fromTo('#d-r1',{{autoAlpha:0,x:-24}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},{t26 + 0.5:.2f});
    tl.fromTo('#d-r2',{{autoAlpha:0,x:-24}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},{t26 + 0.75:.2f});
    tl.fromTo('#d-r3',{{autoAlpha:0,x:-24}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},{t31 - 0.2:.2f});
    tl.to('#d-r3',{{backgroundColor:'rgba(255,90,31,0.14)',duration:0.4}},{t460 - 0.1:.2f});
    tl.fromTo('#d-note',{{autoAlpha:0}},{{autoAlpha:1,duration:0.5}},{t49:.2f});
""")
sfx += [('whoosh-short.mp3', FS[3] - 0.1, 0.5, 0.25), ('impact-bass-1.mp3', FS[3] + t246 - 0.4, 0.6, 0.3), ('pop.mp3', FS[3] + t26 - 0.1, 0.4, 0.3), ('click-soft.mp3', FS[3] + t31 - 0.2, 0.3, 0.3)]

# ---------------- 05 CONTEXT (full vertical timeline: 2015 -> 2023 -> 2027) ----------------
d = FD[4]
t_dai = find(5, 'dài')
t45 = find(5, '45')
t2015 = find(5, '2015')
t_lan = find(5, 'lần')
t2023 = find(5, '2023')
frames['05-context'] = frame('05-context', TL_CSS + """
.c-item { position:absolute; left:170px; right:64px; opacity:0; }
.c-date { font-weight:900; font-size:50px; line-height:1; color:#fff; }
.c-date.o { color:#FF5A1F; font-size:64px; }
.c-desc { margin-top:12px; font-weight:600; font-size:32px; line-height:1.3; color:rgba(255,255,255,0.82); }
.c-desc b { color:#FF5A1F; font-weight:800; }
.c-stats { display:flex; gap:20px; margin-top:22px; }
.c-st { flex:1; padding:20px 24px; border-radius:18px; background:rgba(18,23,36,0.88); border:1.5px solid rgba(255,255,255,0.10); opacity:0; }
.c-st .v { font-weight:900; font-size:52px; line-height:1; color:#FF5A1F; } .c-st .v small { font-size:28px; color:#fff; font-weight:800; }
.c-st .k { margin-top:8px; font-weight:600; font-size:22px; color:rgba(255,255,255,0.6); }
.c-gap { position:absolute; left:150px; padding:6px 16px; border-radius:100px; border:1.5px dashed rgba(255,90,31,0.7); font-weight:700; font-size:22px; color:#FF5A1F; background:#0B0E14; opacity:0; }
.c-hl { padding:30px 32px; margin-top:18px; border-radius:20px; background:rgba(255,90,31,0.10); border:1.5px solid rgba(255,90,31,0.6); }
""", """
    <div id="content">
    <div class="kick" id="c-kick"><span class="bar"></span>Trục thời gian của tuyến</div>
    <div class="axis" id="c-axis" style="left:104px;top:410px;height:1060px"></div>
    <div class="node" id="c-n1" style="left:84px;top:396px;width:44px;height:44px"></div>
    <div class="c-item" id="c-i1" style="top:396px"><div class="c-date">12/2015</div><div class="c-desc">Khai thác toàn tuyến · 6 làn xe · 120 km/h</div>
      <div class="c-stats"><div class="c-st" id="c-s1"><div class="v">105,5 <small>km</small></div><div class="k">chiều dài tuyến</div></div><div class="c-st" id="c-s2"><div class="v">45.000 <small>tỷ đ+</small></div><div class="k">tổng vốn đầu tư</div></div></div></div>
    <div class="c-gap" id="c-g1" style="top:820px">8 năm</div>
    <div class="node" id="c-n2" style="left:84px;top:920px;width:44px;height:44px"></div>
    <div class="c-item" id="c-i2" style="top:920px"><div class="c-date">29/12/2023</div><div class="c-desc">Lần tăng phí gần nhất</div></div>
    <div class="c-gap" id="c-g2" style="top:1085px">3 năm · đúng lộ trình</div>
    <div class="node big" id="c-n3" style="left:78px;top:1185px;width:56px;height:56px"></div>
    <div class="c-item" id="c-i3" style="top:1183px"><div class="c-date o">1/1/2027</div>
      <div class="c-hl"><div class="c-desc" style="margin-top:0">Tăng <b>12%</b> với nhóm 1 – 3 · nhóm 4 – 5 <b>giữ nguyên</b> · để bảo đảm thời gian hoàn vốn</div></div></div>
    </div>
    <div class="cutflash" id="cutflash"></div>
""", f"""
    tl.fromTo('#c-kick',{{autoAlpha:0,x:-16}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},0.05);
    tl.fromTo('#c-axis',{{scaleY:0}},{{scaleY:0.42,duration:1.2,ease:'power2.out'}},0.2);
    tl.fromTo('#c-n1',{{scale:0}},{{scale:1,duration:0.4,ease:'back.out(2.2)'}},0.2);
    tl.fromTo('#c-i1',{{autoAlpha:0,x:-24}},{{autoAlpha:1,x:0,duration:0.5,ease:'power3.out'}},0.3);
    tl.fromTo('#c-s1',{{autoAlpha:0,y:20}},{{autoAlpha:1,y:0,duration:0.45,ease:'power3.out'}},{t_dai:.2f});
    tl.fromTo('#c-s2',{{autoAlpha:0,y:20}},{{autoAlpha:1,y:0,duration:0.45,ease:'power3.out'}},{t45 - 0.3:.2f});
{smash(t_lan - 0.1)}
    tl.to('#c-axis',{{scaleY:0.72,duration:0.8,ease:'power2.inOut'}},{t_lan - 0.1:.2f});
    tl.fromTo('#c-g1',{{autoAlpha:0}},{{autoAlpha:1,duration:0.4}},{t_lan + 0.1:.2f});
    tl.fromTo('#c-n2',{{scale:0}},{{scale:1,duration:0.4,ease:'back.out(2.2)'}},{t_lan + 0.5:.2f});
    tl.fromTo('#c-i2',{{autoAlpha:0,x:-24}},{{autoAlpha:1,x:0,duration:0.5,ease:'power3.out'}},{t_lan + 0.55:.2f});
    tl.to('#c-axis',{{scaleY:1,duration:0.8,ease:'power2.inOut'}},{t2023:.2f});
    tl.fromTo('#c-g2',{{autoAlpha:0}},{{autoAlpha:1,duration:0.4}},{t2023 + 0.3:.2f});
    tl.fromTo('#c-n3',{{scale:0}},{{scale:1,duration:0.45,ease:'back.out(2.2)'}},{t2023 + 0.7:.2f});
    tl.fromTo('#c-i3',{{autoAlpha:0,x:-24}},{{autoAlpha:1,x:0,duration:0.5,ease:'power3.out'}},{t2023 + 0.75:.2f});
""")
sfx += [('whoosh-short.mp3', FS[4] - 0.1, 0.5, 0.25), ('click-soft.mp3', FS[4] + t_lan - 0.1, 0.3, 0.4), ('pop.mp3', FS[4] + t2023 + 0.7, 0.4, 0.3)]

# ---------------- 06 IMPACT (2 end-nodes enlarged into blocks, axis behind) ----------------
d = FD[5]
t52 = find(6, '52.000')
t_rieng = find(6, 'Riêng')
t_giu = find(6, 'giữ')
frames['06-impact'] = frame('06-impact', TL_CSS + """
.i-blk { position:absolute; left:64px; right:64px; padding:48px 48px 46px 150px; border-radius:26px; background:rgba(18,23,36,0.9); border:2px solid; opacity:0; }
.i-blk.r { border-color:rgba(255,68,56,0.75); } .i-blk.o { border-color:rgba(255,90,31,0.75); }
.i-k { font-weight:700; font-size:24px; letter-spacing:0.18em; text-transform:uppercase; color:rgba(255,255,255,0.6); }
.i-v { margin-top:12px; font-weight:900; font-size:104px; line-height:1; letter-spacing:-0.02em; }
.i-blk.r .i-v { color:#FF4438; } .i-blk.o .i-v { color:#FF5A1F; font-size:92px; }
.i-v small { font-size:44px; color:#fff; font-weight:800; }
.i-d { margin-top:16px; font-weight:600; font-size:31px; line-height:1.3; color:rgba(255,255,255,0.85); }
.i-d b { color:#fff; font-weight:800; }
.i-ico { position:absolute; left:40px; top:48px; width:76px; height:76px; border-radius:50%; display:flex; align-items:center; justify-content:center; }
.i-blk.r .i-ico { background:rgba(255,68,56,0.16); border:3px solid #FF4438; }
.i-blk.o .i-ico { background:rgba(255,90,31,0.16); border:3px solid #FF5A1F; }
.i-strip { position:absolute; left:64px; right:64px; top:1290px; padding:26px 34px; border-radius:18px; background:rgba(255,68,56,0.08); border-left:6px solid #FF4438; display:flex; flex-direction:column; gap:8px; opacity:0; }
.i-strip .l { font-weight:700; font-size:22px; letter-spacing:0.16em; text-transform:uppercase; color:rgba(255,255,255,0.6); }
.i-strip .v { font-weight:900; font-size:44px; color:#fff; }
.i-blk.r .i-ico::before { content:""; width:0; height:0; border-left:16px solid transparent; border-right:16px solid transparent; border-bottom:24px solid #FF4438; transform:translateY(-2px); }
.i-blk.o .i-ico::before { content:""; width:30px; height:6px; border-radius:3px; background:#FF5A1F; box-shadow:0 -11px 0 #FF5A1F; transform:translateY(5px); }
""", f"""
    <div class="kick" id="i-kick"><span class="bar"></span>Tác động từ 1/1/2027</div>
    <div class="axis" id="i-axis" style="left:122px;top:380px;height:1110px;opacity:0.5"></div>
    <div class="i-blk r" id="i-b1" style="top:400px"><div class="i-ico"></div>
      <div class="i-k">Ô tô cá nhân · đi và về</div><div class="i-v"><span id="i-n1">+0</span> <small>đồng</small></div>
      <div class="i-d">thêm mỗi chuyến trên <b>chặng dài nhất</b> (2 lượt × 26.000)</div></div>
    <div class="i-blk o" id="i-b2" style="top:850px"><div class="i-ico"></div>
      <div class="i-k">Nhóm 4 · nhóm 5</div><div class="i-v">Giữ nguyên</div>
      <div class="i-d">Xe tải từ <b>10 tấn</b>, xe container <b>20 và 40 feet</b> · để giảm chi phí vận tải</div></div>
    <div class="i-strip" id="i-strip"><span class="l">Mức tăng mỗi lượt · nhóm 1 / 2 / 3</span><span class="v">+26.000 · +37.000 · +49.000 đ</span></div>
""", f"""
    tl.fromTo('#i-kick',{{autoAlpha:0,x:-16}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},0.05);
    tl.fromTo('#i-axis',{{scaleY:0}},{{scaleY:1,duration:{t_rieng:.2f},ease:'power1.inOut'}},0.1);
    tl.fromTo('#i-b1',{{autoAlpha:0,scale:0.4,y:-80}},{{autoAlpha:1,scale:1,y:0,duration:0.6,ease:'back.out(1.4)'}},0.2);
{count('#i-n1', 0, 52000, t52 - 0.5, 0.9, "'+'+" + DOTS)}
    tl.fromTo('#i-b2',{{autoAlpha:0,scale:0.4,y:-80}},{{autoAlpha:1,scale:1,y:0,duration:0.6,ease:'back.out(1.4)'}},{t_rieng - 0.15:.2f});
    tl.to('#i-b2',{{boxShadow:'0 0 50px rgba(255,90,31,0.35)',duration:0.5}},{t_giu:.2f});
    tl.fromTo('#i-strip',{{autoAlpha:0,y:24}},{{autoAlpha:1,y:0,duration:0.5,ease:'power3.out'}},{t_giu + 0.6:.2f});
""")
sfx += [('whoosh-short.mp3', FS[5] - 0.1, 0.5, 0.25), ('impact-bass-1.mp3', FS[5] + t52 - 0.5, 0.6, 0.28), ('pop.mp3', FS[5] + t_rieng - 0.15, 0.4, 0.3)]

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
      <div class="t-ctx" id="t-ctx"><span class="rc"></span>Cao tốc Hà Nội – Hải Phòng · từ 1/1/2027</div>
      <div class="t-head">
        <div class="ln"><span id="t-h1">Tăng phí để hoàn vốn:</span></div>
        <div class="ln"><span id="t-h2" class="o">hợp lý theo lộ trình</span></div>
        <div class="ln"><span id="t-h3">hay <span class="r">thêm gánh nặng</span>?</span></div>
      </div>
      <div class="t-opts">
        <div class="t-opt up" id="t-o1"><div class="emo"></div><div class="lab">Hợp lý,<br>đúng lộ trình</div></div>
        <div class="t-vs" id="t-vs">VS</div>
        <div class="t-opt down" id="t-o2"><div class="emo"></div><div class="lab">Thêm gánh nặng cho người đi đường</div></div>
      </div>
      <div class="t-cta" id="t-cta"><span class="ico"></span><span>Bình luận quan điểm của bạn</span></div>
    </div>
    <div class="t-sign" id="t-sign"><img class="m" src="public/logo.png" alt=""><span class="w">Tin Tức Số</span></div>
""", f"""
    tl.fromTo('#t-kicker',{{autoAlpha:0,y:-12}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0);
    tl.fromTo('#t-ctx',{{autoAlpha:0,y:-10}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0.15);
    tl.fromTo('#t-h1',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},0.2);
    tl.fromTo('#t-h2',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},{find(7, 'hợp') - 0.1:.2f});
    tl.fromTo('#t-o1',{{autoAlpha:0,y:28,scale:0.92}},{{autoAlpha:1,y:0,scale:1,duration:0.42,ease:'back.out(1.5)'}},{find(7, 'lý') - 0.05:.2f});
    tl.fromTo('#t-h3',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},{find(7, 'hay') - 0.05:.2f});
    tl.fromTo('#t-vs',{{autoAlpha:0,scale:0.5}},{{autoAlpha:1,scale:1,duration:0.3,ease:'back.out(2)'}},{find(7, 'hay'):.2f});
    tl.fromTo('#t-o2',{{autoAlpha:0,y:28,scale:0.92}},{{autoAlpha:1,y:0,scale:1,duration:0.42,ease:'back.out(1.5)'}},{find(7, 'gánh') - 0.05:.2f});
    tl.fromTo('#t-cta',{{autoAlpha:0,y:22}},{{autoAlpha:1,y:0,duration:0.44,ease:'power3.out'}},{t_hay - 0.1:.2f});
    tl.to('#t-cta',{{keyframes:[{{scale:1.04,duration:0.45,ease:'sine.inOut'}},{{scale:1,duration:0.45,ease:'sine.inOut'}},{{scale:1.04,duration:0.45,ease:'sine.inOut'}},{{scale:1,duration:0.45,ease:'sine.inOut'}}]}},{t_hay + 0.4:.2f});
    tl.fromTo('#t-sign',{{autoAlpha:0}},{{autoAlpha:1,duration:0.4}},{t_hay + 0.2:.2f});
""")
sfx += [('whoosh-short.mp3', FS[6] - 0.1, 0.5, 0.3), ('chime.mp3', FS[6] + t_hay, 1.0, 0.3)]

# ---------------- captions (karaoke) ----------------

FIX = {'một': '1', 'hai': '2', 'ba': '3', 'năm': 'năm', 'GD': 'Giáo'}
NUMFIX = {1: {}, 2: {}, 3: {}, 4: {}, 5: {}, 6: {}, 7: {}}
GRADE = {'một': '1', 'hai': '2', 'ba': '3', 'năm': '5'}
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
        prev = None
        for wi, w in enumerate(ch):
            raw = w['text']
            core = raw.rstrip('.,?:')
            # "lớp một" -> "lớp 1" (match on-screen numerals); "ngoại ngữ một" -> "Ngoại ngữ 1"
            if prev in ('lớp', 'ngữ') and core in GRADE:
                core2 = GRADE[core]
            else:
                core2 = core
            t = core2 + raw[len(core):]
            prev = core.lower()
            spans.append(f'<span class="w" id="w{cid}_{wi}">{html.escape(t)}</span>')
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


rnd = mulberry32(20261204)
stars = "".join(f'<circle cx="{rnd()*1080:.0f}" cy="{rnd()*1920:.0f}" r="{1.5 + rnd()*1.5:.1f}" fill="#fff" opacity="{0.15 + rnd()*0.25:.2f}"/>' for _ in range(40))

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
