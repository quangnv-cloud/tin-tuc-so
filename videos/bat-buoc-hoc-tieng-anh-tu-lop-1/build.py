#!/usr/bin/env python3
"""Build index.html + 7 frames for bat-buoc-hoc-tieng-anh-tu-lop-1 (style 6-ring-progress).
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

# ---------------- 01 HOOK (fixed brand layout) ----------------
d = FD[0]
frames['01-hook'] = frame('01-hook', """
.hk-photo { position:absolute; left:0; right:0; top:0; height:880px; overflow:hidden; background:#05070c; }
.hk-photo img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:44% 40%; }
.hk-scrim { position:absolute; inset:0; background:linear-gradient(180deg, rgba(11,14,20,0.25) 0%, rgba(11,14,20,0) 40%, rgba(11,14,20,0.99) 100%); }
.hk-panel { position:absolute; left:0; right:0; top:790px; padding:30px 64px 0; display:flex; flex-direction:column; align-items:flex-start; }
.hk-masthead { display:flex; align-items:center; gap:14px; margin-bottom:28px; opacity:0; }
.hk-logo { width:60px; height:60px; flex:none; } .hk-logo img { display:block; width:100%; height:100%; }
.hk-mw { font-weight:800; font-size:34px; color:#fff; }
.hk-badge { display:inline-flex; align-items:center; gap:10px; padding:11px 19px; border-radius:9px; border:1.5px solid rgba(255,90,31,0.85); background:rgba(255,90,31,0.12); margin-bottom:26px; opacity:0; }
.hk-badge .d { width:8px; height:8px; border-radius:50%; background:#FF5A1F; flex:none; }
.hk-badge span { font-weight:500; font-size:24px; letter-spacing:0.03em; color:#fff; white-space:nowrap; }
.hk-name-wrap { overflow:hidden; padding-bottom:6px; }
.hk-name { font-weight:900; font-size:84px; line-height:1.04; letter-spacing:-0.02em; color:#fff; white-space:nowrap; }
.hk-name.o { font-size:132px; color:#FF5A1F; }
.hk-sub { margin-top:20px; font-weight:700; font-size:36px; line-height:1.3; color:rgba(255,255,255,0.92); opacity:0; }
.hk-sub b { color:#FF5A1F; font-weight:800; }
.hk-tags { display:flex; flex-direction:column; gap:32px; margin-top:52px; }
.hk-tag { font-weight:800; font-size:44px; line-height:1; color:#FF5A1F; opacity:0; white-space:nowrap; }
.hk-tag.warn { color:#FF4438; }
.hk-tag .dot { display:inline-block; width:13px; height:13px; border-radius:50%; background:currentColor; margin:0 16px 8px 0; vertical-align:middle; }
""", """
    <div class="hk-photo"><img src="assets/img/article-hero.jpg" alt=""><div class="hk-scrim"></div><div class="credit" style="top:24px;bottom:auto;right:24px;">Ảnh: VnExpress</div></div>
    <div class="hk-panel">
      <div class="hk-masthead"><div class="hk-logo"><img src="public/logo.png" alt=""></div><div class="hk-mw">Tin Tức Số</div></div>
      <div class="hk-badge"><span class="d"></span><span>Nguồn: VnExpress · 3/12/2026</span></div>
      <div class="hk-name-wrap"><div class="hk-name" id="hk-n1">Tiếng Anh bắt buộc</div></div>
      <div class="hk-name-wrap"><div class="hk-name o" id="hk-n2">từ lớp 1</div></div>
      <div class="hk-sub" id="hk-sub">Thông tư mới của <b>Bộ GD-ĐT</b> · <b>70 tiết</b> mỗi năm</div>
      <div class="hk-tags">
        <div class="hk-tag" id="hk-t1"><span class="dot"></span>Bắt buộc thay vì tự chọn</div>
        <div class="hk-tag warn" id="hk-t2"><span class="dot"></span>Từ năm học 2028–2029</div>
      </div>
    </div>
""", f"""
    tl.fromTo('.hk-photo',{{autoAlpha:0,scale:1.1}},{{autoAlpha:1,scale:1,duration:0.9,ease:'power2.out'}},0);
    tl.fromTo('.hk-panel',{{autoAlpha:0,y:48}},{{autoAlpha:1,y:0,duration:0.55,ease:'power3.out'}},0.05);
    tl.fromTo('.hk-masthead',{{autoAlpha:0,y:14}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0.22);
    tl.fromTo('.hk-badge',{{autoAlpha:0,scale:0.9}},{{autoAlpha:1,scale:1,duration:0.36,ease:'back.out(1.7)'}},0.42);
    tl.fromTo('#hk-n1',{{yPercent:118}},{{yPercent:0,duration:0.6,ease:'power4.out'}},0.6);
    tl.fromTo('#hk-n2',{{yPercent:118}},{{yPercent:0,duration:0.6,ease:'power4.out'}},0.9);
    tl.fromTo('#hk-sub',{{autoAlpha:0,y:16}},{{autoAlpha:1,y:0,duration:0.45,ease:'power2.out'}},1.4);
    tl.fromTo('#hk-t1',{{autoAlpha:0,x:-18}},{{autoAlpha:1,x:0,duration:0.36,ease:'power2.out'}},2.0);
    tl.fromTo('#hk-t2',{{autoAlpha:0,x:-18}},{{autoAlpha:1,x:0,duration:0.36,ease:'power2.out'}},2.3);
    tl.to('.hk-photo img',{{scale:1.06,duration:{d},ease:'none'}},0);
""")
sfx += [('impact-bass-1.mp3', 0.60, 0.6, 0.35), ('pop.mp3', 2.0, 0.4, 0.3)]

# ---------------- 02 WHAT HAPPENED (photo card + ring source badge + subject chips) ----------------
d = FD[1]
rg, rc = ring('w-ring', 66, 5)
subjects = [('Tiếng Việt', ''), ('Toán', ''), ('Tiếng Anh', 'en'), ('Đạo đức', ''), ('Tự nhiên và Xã hội', ''), ('Giáo dục thể chất', ''), ('Nghệ thuật', '')]
chips = "".join(f'<div class="w-chip {c}" id="w-c{k}">{html.escape(s)}</div>' for k, (s, c) in enumerate(subjects))
t_dua = find(2, 'đưa')
t_cung = find(2, 'cùng')
frames['02-what'] = frame('02-what', """
.w-card { position:absolute; left:64px; right:64px; top:300px; height:580px; border-radius:22px; overflow:hidden; border:1.5px solid rgba(255,255,255,0.12); opacity:0; }
.w-card img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:45% 45%; }
.w-src { position:absolute; left:64px; top:935px; display:flex; align-items:center; gap:18px; opacity:0; }
.w-src .rw { position:relative; width:66px; height:66px; }
.w-src .rw .doc { position:absolute; left:23px; top:19px; width:20px; height:27px; border-radius:3px; border:3px solid #fff; }
.w-src .rw .doc::after { content:""; position:absolute; left:3px; right:3px; top:6px; height:3px; background:#fff; box-shadow:0 6px 0 #fff; }
.w-src .tx { font-weight:600; font-size:28px; color:rgba(255,255,255,0.85); }
.w-src .tx b { color:#FF5A1F; font-weight:800; }
.w-head { position:absolute; left:64px; right:64px; top:1045px; font-weight:900; font-size:58px; line-height:1.16; color:#fff; }
.w-head .ln { overflow:hidden; } .w-head .ln > span { display:block; }
.w-head .o { color:#FF5A1F; }
.w-lab { position:absolute; left:64px; top:1262px; font-weight:700; font-size:24px; letter-spacing:0.2em; text-transform:uppercase; color:rgba(255,255,255,0.55); opacity:0; }
.w-chips { position:absolute; left:64px; right:64px; top:1310px; display:flex; flex-wrap:wrap; gap:14px; }
.w-chip { padding:13px 22px; border-radius:100px; border:1.5px solid rgba(255,255,255,0.22); background:rgba(18,23,36,0.85); font-weight:600; font-size:28px; color:rgba(255,255,255,0.85); opacity:0; }
.w-chip.en { border-color:#FF5A1F; background:#FF5A1F; color:#0B0E14; font-weight:800; box-shadow:0 0 30px rgba(255,90,31,0.45); }
""", f"""
    <div id="content">
    <div class="w-card glow" id="w-card"><img src="assets/img/article-hero.jpg" alt=""><div class="credit">Ảnh: VnExpress</div></div>
    <div class="w-src" id="w-src"><div class="rw">{rg}<span class="doc"></span></div><div class="tx">Bộ GD-ĐT công bố <b>3/12/2026</b> · thông tư sửa đổi Chương trình GDPT</div></div>
    <div class="w-head">
      <div class="ln"><span id="w-h1">Tiếng Anh vào nhóm</span></div>
      <div class="ln"><span id="w-h2"><span class="o">môn bắt buộc</span> của lớp 1</span></div>
    </div>
    <div class="w-lab" id="w-lab">Môn bắt buộc lớp 1</div>
    <div class="w-chips">{chips}</div>
    </div>
""", f"""
    tl.fromTo('#w-card',{{autoAlpha:0,y:40,scale:0.96}},{{autoAlpha:1,y:0,scale:1,duration:0.7,ease:'power3.out'}},0);
    tl.to('#w-card img',{{scale:1.07,duration:{d},ease:'none'}},0);
    tl.fromTo('#w-src',{{autoAlpha:0,x:-20}},{{autoAlpha:1,x:0,duration:0.45,ease:'power2.out'}},0.45);
{draw('w-ring', rc, 1.0, 0.5, 0.9)}
    tl.fromTo('#w-h1',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},{t_dua - 0.15:.2f});
    tl.fromTo('#w-h2',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},{t_dua + 0.35:.2f});
    tl.fromTo('#w-lab',{{autoAlpha:0}},{{autoAlpha:1,duration:0.4}},{t_cung - 0.6:.2f});
    tl.fromTo('.w-chip:not(.en)',{{autoAlpha:0,y:14}},{{autoAlpha:1,y:0,duration:0.35,ease:'power2.out',stagger:0.08}},{t_cung - 0.5:.2f});
    tl.fromTo('#w-c2',{{autoAlpha:0,scale:0.6}},{{autoAlpha:1,scale:1,duration:0.45,ease:'back.out(2)'}},{t_cung + 0.15:.2f});
""")
sfx += [('whoosh-short.mp3', FS[1] - 0.1, 0.5, 0.25), ('pop.mp3', FS[1] + t_cung + 0.15, 0.4, 0.3)]

# ---------------- 03 KEY FACTS (3 rows, mini radial left) ----------------
d = FD[2]
facts = [
    ('f1', 'Áp dụng', 'Trường chọn Tiếng Anh', 'là <b>Ngoại ngữ 1</b>', 'NN1', find(3, 'quy')),
    ('f2', 'Lớp 1', 'Bắt đầu từ năm học', '<b>2028–2029</b>', 'L1', find(3, 'lớp', 0)),
    ('f3', 'Lớp 2', 'Một năm sau đó', '<b>2029–2030</b>', 'L2', find(3, 'lớp', 1)),
]
rows, fjs = [], []
for k, (fid, lab, l1, l2, code, t) in enumerate(facts):
    svg, c = ring(f'{fid}-arc', 150, 10)
    rows.append(f'<div class="f-row" id="{fid}" style="top:{390 + k*365}px"><div class="f-rw">{svg}<span class="f-code">{code}</span></div>'
                f'<div class="f-tx"><div class="f-lab">{lab}</div><div class="f-l1">{l1}</div><div class="f-l2">{l2}</div></div></div>')
    fjs.append(f"    tl.fromTo('#{fid}',{{autoAlpha:0,x:-30}},{{autoAlpha:1,x:0,duration:0.5,ease:'power3.out'}},{max(0.1, t - 0.25):.2f});\n")
    fjs.append(draw(f'{fid}-arc', c, 1.0, max(0.15, t - 0.15), 0.85))
    sfx.append(('click-soft.mp3', FS[2] + max(0.1, t - 0.25), 0.3, 0.3))
frames['03-facts'] = frame('03-facts', """
.f-row { position:absolute; left:64px; right:64px; height:320px; display:flex; align-items:center; gap:44px; padding:0 40px; border-radius:22px; background:rgba(18,23,36,0.82); border:1.5px solid rgba(255,255,255,0.08); opacity:0; }
.f-rw { position:relative; width:150px; height:150px; flex:none; }
.f-code { position:absolute; inset:0; display:flex; align-items:center; justify-content:center; font-weight:900; font-size:34px; color:#fff; }
.f-lab { font-weight:700; font-size:24px; letter-spacing:0.2em; text-transform:uppercase; color:#FF5A1F; }
.f-l1 { margin-top:12px; font-weight:600; font-size:38px; line-height:1.2; color:rgba(255,255,255,0.88); }
.f-l2 { margin-top:6px; font-weight:800; font-size:52px; line-height:1.15; color:#fff; }
.f-l2 b { color:#FF5A1F; font-weight:900; }
""", f"""
    <div class="kick" id="f-kick"><span class="bar"></span>Ai áp dụng · khi nào</div>
    {''.join(rows)}
""", "    tl.fromTo('#f-kick',{autoAlpha:0,x:-16},{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'},0.05);\n" + "".join(fjs))

# ---------------- 04 DATA MOMENT (giant radial: 70 -> 140 tiết) ----------------
d = FD[3]
big, bc = ring('d-arc', 640, 34)
t70 = find(4, '70')
t_gap = find(4, 'gấp')
t140 = find(4, '140')
frames['04-data'] = frame('04-data', """
.d-wrap { position:absolute; left:220px; top:400px; width:640px; height:640px; opacity:0; }
.d-wrap .ring .arc { filter:drop-shadow(0 0 18px rgba(255,90,31,0.55)); }
.d-mid { position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:center; }
.d-grade { font-weight:700; font-size:30px; letter-spacing:0.18em; text-transform:uppercase; color:rgba(255,255,255,0.7); }
.d-num { font-weight:900; font-size:210px; line-height:0.95; letter-spacing:-0.03em; color:#FF5A1F; }
.d-unit { font-weight:700; font-size:40px; color:#fff; }
.d-g2 { position:absolute; inset:0; display:flex; align-items:flex-start; justify-content:center; padding-top:150px; opacity:0; }
.d-cards { position:absolute; left:64px; right:64px; top:1150px; display:flex; gap:24px; }
.d-card { flex:1; padding:30px 30px; border-radius:20px; background:rgba(18,23,36,0.85); border:1.5px solid rgba(255,255,255,0.10); opacity:0; }
.d-card.on { border-color:rgba(255,90,31,0.7); }
.d-card .k { font-weight:700; font-size:24px; letter-spacing:0.16em; text-transform:uppercase; color:rgba(255,255,255,0.6); }
.d-card .v { margin-top:10px; font-weight:900; font-size:60px; line-height:1.05; color:#fff; }
.d-card .v small { font-size:32px; font-weight:700; color:rgba(255,255,255,0.8); }
.d-card .s { margin-top:8px; font-weight:600; font-size:26px; color:#FF5A1F; }
.d-note { position:absolute; left:64px; right:64px; top:1415px; text-align:center; font-weight:600; font-size:28px; color:rgba(255,255,255,0.7); opacity:0; }
.d-note b { color:#FF5A1F; }
""", f"""
    <div class="kick" id="d-kick"><span class="bar"></span>Thời lượng mỗi năm</div>
    <div class="d-wrap" id="d-wrap">{big}
      <div class="d-mid"><div class="d-grade" id="d-grade">Lớp 1 – 2</div><div class="d-num" id="d-num">0</div><div class="d-unit">tiết / năm</div></div>
    </div>
    <div class="d-cards">
      <div class="d-card on" id="d-c1"><div class="k">Lớp 1 – 2</div><div class="v">70 <small>tiết</small></div><div class="s">2 tiết mỗi tuần</div></div>
      <div class="d-card" id="d-c2"><div class="k">Lớp 3 – 5</div><div class="v">140 <small>tiết</small></div><div class="s">gấp đôi</div></div>
    </div>
    <div class="d-note" id="d-note">Vòng đầy = <b>140 tiết</b> · lớp 1–2 bằng <b>50%</b></div>
""", f"""
    tl.fromTo('#d-kick',{{autoAlpha:0,x:-16}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},0.05);
    tl.fromTo('#d-wrap',{{autoAlpha:0,scale:0.85}},{{autoAlpha:1,scale:1,duration:0.6,ease:'power3.out'}},0.1);
{draw('d-arc', bc, 0.5, t70 - 0.3, 1.1)}
{count('#d-num', 0, 70, t70 - 0.3, 1.1)}
    tl.fromTo('#d-c1',{{autoAlpha:0,y:30}},{{autoAlpha:1,y:0,duration:0.45,ease:'power3.out'}},{t70 + 0.5:.2f});
    tl.to('#d-arc',{{strokeDashoffset:0,duration:1.0,ease:'power2.inOut'}},{t_gap - 0.1:.2f});
    tl.to('#d-grade',{{keyframes:[{{opacity:0,duration:0.15}},{{opacity:1,duration:0.2}}]}},{t_gap - 0.1:.2f});
    tl.set('#d-grade',{{textContent:'Lớp 3 – 5'}},{t_gap + 0.05:.2f});
{count('#d-num', 70, 140, t_gap - 0.1, 1.0)}
    tl.fromTo('#d-c2',{{autoAlpha:0,y:30}},{{autoAlpha:1,y:0,duration:0.45,ease:'power3.out'}},{t140 - 0.3:.2f});
    tl.fromTo('#d-note',{{autoAlpha:0}},{{autoAlpha:1,duration:0.5}},{t140 + 0.3:.2f});
""")
sfx += [('whoosh-short.mp3', FS[3] - 0.1, 0.5, 0.25), ('impact-bass-1.mp3', FS[3] + t70 - 0.3, 0.6, 0.3), ('chime.mp3', FS[3] + t_gap, 1.0, 0.22)]

# ---------------- 05 CONTEXT (5 grade rings: now 3/5 -> new 5/5; total 560) ----------------
d = FD[4]
t_hien = find(5, 'hiện')
t_nhu = find(5, 'như')
t560 = find(5, '560')
t6 = find(5, 'từ', 2)
rowA, rowB, cjs = [], [], []
for g in range(1, 6):
    sa, ca = ring(f'ca{g}', 150, 12, '#FFFFFF')
    sb, cb = ring(f'cb{g}', 150, 12)
    rowA.append(f'<div class="c-g" id="cga{g}">{sa}<span class="c-n{" off" if g < 3 else ""}">{g}</span></div>')
    rowB.append(f'<div class="c-g" id="cgb{g}">{sb}<span class="c-n">{g}</span></div>')
    if g >= 3:
        cjs.append(draw(f'ca{g}', ca, 1.0, t_hien + 0.4 + (g - 3) * 0.18, 0.6))
    cjs.append(draw(f'cb{g}', cb, 1.0, t_nhu + 0.5 + (g - 1) * 0.16, 0.6))
frames['05-context'] = frame('05-context', """
.c-lab { position:absolute; left:64px; font-weight:700; font-size:28px; color:rgba(255,255,255,0.75); opacity:0; }
.c-lab b { color:#fff; font-weight:800; } .c-lab.o b { color:#FF5A1F; }
.c-row { position:absolute; left:64px; right:64px; display:flex; justify-content:space-between; opacity:0; }
.c-g { position:relative; width:150px; height:150px; }
.c-n { position:absolute; inset:0; display:flex; align-items:center; justify-content:center; font-weight:900; font-size:54px; color:#fff; }
.c-n.off { color:rgba(255,255,255,0.28); }
.c-sub { position:absolute; left:64px; right:64px; display:flex; justify-content:space-between; font-weight:600; font-size:20px; letter-spacing:0.14em; text-transform:uppercase; color:rgba(255,255,255,0.45); opacity:0; }
.c-sub span { width:150px; text-align:center; }
.c-stat { position:absolute; left:64px; right:64px; top:1000px; display:flex; gap:24px; }
.c-box { flex:1; padding:26px 28px; border-radius:20px; background:rgba(18,23,36,0.85); border:1.5px solid rgba(255,90,31,0.55); opacity:0; }
.c-box .k { font-weight:700; font-size:22px; letter-spacing:0.14em; text-transform:uppercase; color:rgba(255,255,255,0.6); }
.c-box .v { margin-top:8px; font-weight:900; font-size:76px; line-height:1; color:#FF5A1F; }
.c-box .v small { font-size:34px; color:#fff; font-weight:800; }
.c-box .s { margin-top:10px; font-weight:600; font-size:22px; color:rgba(255,255,255,0.65); }
.c-nn2 { position:absolute; left:64px; right:64px; top:1290px; display:flex; align-items:center; gap:22px; padding:26px 30px; border-radius:20px; background:rgba(255,90,31,0.10); border:1.5px solid rgba(255,90,31,0.45); opacity:0; }
.c-nn2 .p { width:54px; height:54px; flex:none; border-radius:50%; border:5px solid #FF5A1F; display:flex; align-items:center; justify-content:center; font-weight:900; font-size:26px; color:#FF5A1F; }
.c-nn2 .t { font-weight:700; font-size:34px; line-height:1.25; color:#fff; }
.c-nn2 .t b { color:#FF5A1F; }
""", f"""
    <div id="content">
    <div class="kick" id="c-kick"><span class="bar"></span>Tiếng Anh bắt buộc ở tiểu học</div>
    <div class="c-lab" id="c-la" style="top:372px">Hiện nay · bắt buộc từ lớp 3 · <b>3/5 năm</b></div>
    <div class="c-row" id="c-ra" style="top:425px">{''.join(rowA)}</div>
    <div class="c-lab o" id="c-lb" style="top:640px">Từ năm học 2028–2029 · <b>5/5 năm</b></div>
    <div class="c-row" id="c-rb" style="top:693px">{''.join(rowB)}</div>
    <div class="c-sub" id="c-sub" style="top:858px"><span>Lớp 1</span><span>Lớp 2</span><span>Lớp 3</span><span>Lớp 4</span><span>Lớp 5</span></div>
    <div class="c-stat">
      <div class="c-box" id="c-b1"><div class="k">Số năm bắt buộc</div><div class="v">3 → 5 <small>năm</small></div><div class="s">ở bậc tiểu học</div></div>
      <div class="c-box" id="c-b2"><div class="k">Tổng thời lượng</div><div class="v"><span id="c-560">0</span> <small>tiết</small></div><div class="s">70 + 70 + 140 × 3</div></div>
    </div>
    <div class="c-nn2" id="c-nn2"><span class="p">2</span><div class="t">Từ <b>lớp 6</b>: chọn thêm <b>Ngoại ngữ 2</b> theo nguyện vọng</div></div>
    </div>
    <div class="cutflash" id="cutflash"></div>
""", f"""
    tl.fromTo('#c-kick',{{autoAlpha:0,x:-16}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},0.05);
    tl.fromTo('#c-la',{{autoAlpha:0,y:10}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},{t_hien - 0.1:.2f});
    tl.fromTo('#c-ra',{{autoAlpha:0,y:20}},{{autoAlpha:1,y:0,duration:0.45,ease:'power2.out'}},{t_hien:.2f});
{smash(t_nhu - 0.05)}
    tl.fromTo('#c-lb',{{autoAlpha:0,y:10}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},{t_nhu + 0.2:.2f});
    tl.fromTo('#c-rb',{{autoAlpha:0,y:20}},{{autoAlpha:1,y:0,duration:0.45,ease:'power2.out'}},{t_nhu + 0.3:.2f});
    tl.fromTo('#c-sub',{{autoAlpha:0}},{{autoAlpha:1,duration:0.4}},{t_nhu + 0.6:.2f});
{''.join(cjs)}
    tl.fromTo('#c-b1',{{autoAlpha:0,y:30}},{{autoAlpha:1,y:0,duration:0.45,ease:'power3.out'}},{t_nhu + 1.4:.2f});
    tl.fromTo('#c-b2',{{autoAlpha:0,y:30}},{{autoAlpha:1,y:0,duration:0.45,ease:'power3.out'}},{t560 - 0.5:.2f});
{count('#c-560', 0, 560, t560 - 0.4, 0.9)}
    tl.fromTo('#c-nn2',{{autoAlpha:0,y:30}},{{autoAlpha:1,y:0,duration:0.5,ease:'power3.out'}},{t6 - 0.2:.2f});
""")
sfx += [('whoosh-short.mp3', FS[4] - 0.1, 0.5, 0.25), ('click-soft.mp3', FS[4] + t_nhu - 0.05, 0.3, 0.4), ('pop.mp3', FS[4] + t560 - 0.4, 0.4, 0.3), ('pop.mp3', FS[4] + t6 - 0.2, 0.4, 0.25)]

# ---------------- 06 IMPACT (2 big rings: +22.000 GV, >=200.000 bồi dưỡng) ----------------
d = FD[5]
t_gv = find(6, 'giáo')
t_boi = find(6, 'bồi')
r1, c1 = ring('i-a1', 440, 26)
r2, c2 = ring('i-a2', 440, 26, '#FF4438')
frames['06-impact'] = frame('06-impact', """
.i-head { position:absolute; left:64px; right:64px; top:360px; font-weight:900; font-size:58px; line-height:1.15; color:#fff; }
.i-head .ln { overflow:hidden; } .i-head .ln > span { display:block; } .i-head .o { color:#FF5A1F; }
.i-rings { position:absolute; left:40px; right:40px; top:560px; display:flex; justify-content:space-between; }
.i-col { width:480px; display:flex; flex-direction:column; align-items:center; opacity:0; }
.i-rw { position:relative; width:440px; height:440px; }
.i-mid { position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:center; }
.i-pre { font-weight:700; font-size:30px; color:rgba(255,255,255,0.75); }
.i-num { font-weight:900; font-size:72px; line-height:1.0; letter-spacing:-0.02em; color:#FF5A1F; }
.i-col.r .i-num { color:#FF4438; }
.i-unit { margin-top:6px; font-weight:700; font-size:28px; color:#fff; }
.i-cap { margin-top:28px; text-align:center; font-weight:600; font-size:30px; line-height:1.3; color:rgba(255,255,255,0.85); }
.i-cap b { color:#fff; font-weight:800; }
.i-goal { position:absolute; left:64px; right:64px; top:1290px; padding:28px 32px; border-radius:20px; background:rgba(18,23,36,0.88); border-left:6px solid #FF5A1F; opacity:0; }
.i-goal .k { font-weight:700; font-size:22px; letter-spacing:0.18em; text-transform:uppercase; color:#FF5A1F; }
.i-goal .t { margin-top:10px; font-weight:700; font-size:34px; line-height:1.3; color:#fff; }
""", f"""
    <div class="kick" id="i-kick"><span class="bar"></span>Tác động · đến năm 2030</div>
    <div class="i-head"><div class="ln"><span id="i-h1">Bộ GD-ĐT dự kiến <span class="o">cần</span></span></div></div>
    <div class="i-rings">
      <div class="i-col" id="i-c1"><div class="i-rw">{r1}<div class="i-mid"><div class="i-pre">thêm</div><div class="i-num" id="i-n1">0</div><div class="i-unit">giáo viên</div></div></div>
        <div class="i-cap">tiếng Anh <b>mầm non</b> và <b>tiểu học</b></div></div>
      <div class="i-col r" id="i-c2"><div class="i-rw">{r2}<div class="i-mid"><div class="i-pre">ít nhất</div><div class="i-num" id="i-n2">0</div><div class="i-unit">thầy cô</div></div></div>
        <div class="i-cap">được bồi dưỡng để <b>dạy bằng tiếng Anh</b></div></div>
    </div>
    <div class="i-goal" id="i-goal"><div class="k">Định hướng</div><div class="t">Đưa tiếng Anh thành ngôn ngữ thứ hai trong trường học</div></div>
""", f"""
    tl.fromTo('#i-kick',{{autoAlpha:0,x:-16}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},0.05);
    tl.fromTo('#i-h1',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},0.3);
    tl.fromTo('#i-c1',{{autoAlpha:0,x:-40}},{{autoAlpha:1,x:0,duration:0.55,ease:'power3.out'}},{t_gv - 1.2:.2f});
{draw('i-a1', c1, 1.0, t_gv - 1.0, 1.3)}
{count('#i-n1', 0, 22000, t_gv - 1.0, 1.3, DOTS)}
    tl.fromTo('#i-c2',{{autoAlpha:0,x:40}},{{autoAlpha:1,x:0,duration:0.55,ease:'power3.out'}},{t_boi - 0.2:.2f});
{draw('i-a2', c2, 1.0, t_boi, 1.3)}
{count('#i-n2', 0, 200000, t_boi, 1.3, DOTS)}
    tl.fromTo('#i-goal',{{autoAlpha:0,y:30}},{{autoAlpha:1,y:0,duration:0.5,ease:'power3.out'}},{t_boi + 2.0:.2f});
""")
sfx += [('whoosh-short.mp3', FS[5] - 0.1, 0.5, 0.25), ('pop.mp3', FS[5] + t_gv - 1.2, 0.4, 0.3), ('pop.mp3', FS[5] + t_boi - 0.2, 0.4, 0.3)]

# ---------------- 07 CTA (fixed brand layout) ----------------
d = FD[6]
t_hay = find(7, 'hãy')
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
      <div class="t-ctx" id="t-ctx"><span class="rc"></span>Tiếng Anh bắt buộc từ lớp 1 · 2028–2029</div>
      <div class="t-head">
        <div class="ln"><span id="t-h1">Học tiếng Anh từ lớp 1:</span></div>
        <div class="ln"><span id="t-h2" class="o">lợi thế sớm cho trẻ</span></div>
        <div class="ln"><span id="t-h3">hay <span class="r">áp lực sớm</span>?</span></div>
      </div>
      <div class="t-opts">
        <div class="t-opt up" id="t-o1"><div class="emo"></div><div class="lab">Lợi thế sớm cho trẻ</div></div>
        <div class="t-vs" id="t-vs">VS</div>
        <div class="t-opt down" id="t-o2"><div class="emo"></div><div class="lab">Thêm áp lực quá sớm</div></div>
      </div>
      <div class="t-cta" id="t-cta"><span class="ico"></span><span>Bình luận quan điểm của bạn</span></div>
    </div>
    <div class="t-sign" id="t-sign"><img class="m" src="public/logo.png" alt=""><span class="w">Tin Tức Số</span></div>
""", f"""
    tl.fromTo('#t-kicker',{{autoAlpha:0,y:-12}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0);
    tl.fromTo('#t-ctx',{{autoAlpha:0,y:-10}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0.15);
    tl.fromTo('#t-h1',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},0.3);
    tl.fromTo('#t-h2',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},{find(7, 'lợi') - 0.1:.2f});
    tl.fromTo('#t-o1',{{autoAlpha:0,y:28,scale:0.92}},{{autoAlpha:1,y:0,scale:1,duration:0.42,ease:'back.out(1.5)'}},{find(7, 'thế') - 0.05:.2f});
    tl.fromTo('#t-h3',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},{find(7, 'hay') - 0.05:.2f});
    tl.fromTo('#t-vs',{{autoAlpha:0,scale:0.5}},{{autoAlpha:1,scale:1,duration:0.3,ease:'back.out(2)'}},{find(7, 'hay'):.2f});
    tl.fromTo('#t-o2',{{autoAlpha:0,y:28,scale:0.92}},{{autoAlpha:1,y:0,scale:1,duration:0.42,ease:'back.out(1.5)'}},{find(7, 'áp') - 0.05:.2f});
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


rnd = mulberry32(20261203)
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
