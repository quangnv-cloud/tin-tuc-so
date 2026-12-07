#!/usr/bin/env python3
"""Build index.html + 7 frames for ha-noi-de-xuat-them-4-cau-vuot-song-hong (style 10-stock-terminal).
Timing = real Vbee voice durations (ffprobe) + ElevenLabs STT word timestamps."""
import json, subprocess, html

PAD = 0.40
LEAD = 0.10
FONT_W = [400, 500, 600, 700, 800, 900]
LAT = "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD"
VIE = "U+0102-0103, U+0110-0111, U+0128-0129, U+0168-0169, U+01A0-01A1, U+01AF-01B0, U+0300-0301, U+0303-0304, U+0308-0309, U+0323, U+0329, U+1EA0-1EF9, U+20AB"
FONTS = "\n".join(
    f"@font-face{{font-family:'Montserrat';font-weight:{w};src:url('assets/fonts/Montserrat-{w}-{s}.woff2') format('woff2');unicode-range:{r};}}"
    for w in FONT_W for s, r in (("latin", LAT), ("vietnamese", VIE)))
SOURCE = "Tuổi Trẻ · Dân Trí"


def dur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]).decode())


VD = [dur(f'assets/voice/line{i}.mp3') for i in range(1, 8)]
STT = []
for i in range(1, 8):
    d = json.load(open(f'assets/voice/stt{i}.json'))
    STT.append([w for w in d['words'] if w.get('type') == 'word'])
# caption spelling fixes (STT mis-hearings / casing) — display only
FIX = {(2, 'Tam'): 'Tàm', (5, 'Trung'): 'trung', (6, 'vành'): 'Vành'}
PADS = [PAD] * 6 + [1.6]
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
.kick { position:absolute; left:64px; display:flex; align-items:center; gap:14px; font-weight:700; font-size:26px; letter-spacing:0.22em; text-transform:uppercase; color:#FF5A1F; opacity:0; }
.kick .bar { width:36px; height:4px; border-radius:2px; background:#FF5A1F; }
.credit { position:absolute; right:14px; bottom:12px; padding:5px 10px; border-radius:6px; background:rgba(11,14,20,0.78); font-weight:500; font-size:22px; color:rgba(255,255,255,0.9); }
.glow { box-shadow:0 0 40px rgba(255,90,31,0.14); }
/* ---- terminal board pieces ---- */
.term { position:absolute; background:#121724; border:1.5px solid rgba(255,255,255,0.12); border-radius:16px; opacity:0; }
.term-h { display:flex; align-items:center; justify-content:space-between; padding:18px 28px; border-bottom:1.5px solid rgba(255,255,255,0.10); }
.term-h .t { font-weight:700; font-size:24px; letter-spacing:0.18em; text-transform:uppercase; color:rgba(255,255,255,0.62); }
.term-h .live { display:flex; align-items:center; gap:10px; font-weight:800; font-size:22px; letter-spacing:0.16em; color:#FF5A1F; }
.term-h .live i { width:10px; height:10px; border-radius:50%; background:#FF5A1F; display:block; }
.grid-bg { position:absolute; inset:0; background-image:linear-gradient(rgba(255,255,255,0.045) 1.5px, transparent 1.5px), linear-gradient(90deg, rgba(255,255,255,0.045) 1.5px, transparent 1.5px); background-size:90px 90px; opacity:0; }
.tri-up { display:inline-block; width:0; height:0; border-left:13px solid transparent; border-right:13px solid transparent; border-bottom:20px solid #FF5A1F; }
.tri-dn { display:inline-block; width:0; height:0; border-left:13px solid transparent; border-right:13px solid transparent; border-top:20px solid #FF4438; }
.ln-draw { fill:none; stroke-linecap:round; stroke-linejoin:round; stroke-dasharray:2400; stroke-dashoffset:2400; opacity:0; }
"""


def frame(fid, css, body, js):
    return f"""<template>
  <style>
{FONTS}
{COMMON}
{css}
  </style>
  <div id="root" data-composition-id="{fid}" data-width="1080" data-height="1920">
  <div class="grid-bg" id="gbg-{fid}"></div>
  <div id="content">
{body}
  </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo('#gbg-{fid}',{{opacity:0}},{{opacity:1,duration:0.6,ease:'none'}},0.05);
{js}
    window.__timelines['{fid}'] = tl;
  </script>
</template>
"""


def fade(sel, t, d=0.4, x=0, y=16):
    return f"    tl.fromTo('{sel}',{{autoAlpha:0,x:{x},y:{y}}},{{autoAlpha:1,x:0,y:0,duration:{d},ease:'power2.out'}},{max(0.05, t):.2f});\n"


def wipe(sel, t, d=0.55):
    return f"    tl.fromTo('{sel}',{{yPercent:118}},{{yPercent:0,duration:{d},ease:'power4.out'}},{max(0.05, t):.2f});\n"


def pop(sel, t, d=0.42):
    return f"    tl.fromTo('{sel}',{{autoAlpha:0,scale:0.9}},{{autoAlpha:1,scale:1,duration:{d},ease:'back.out(1.6)'}},{max(0.05, t):.2f});\n"


def grow_y(sel, t, d=0.6):
    return f"    tl.fromTo('{sel}',{{scaleY:0}},{{scaleY:1,duration:{d},ease:'power3.out'}},{max(0.05, t):.2f});\n"


def grow_x(sel, t, d=0.6):
    return f"    tl.fromTo('{sel}',{{scaleX:0}},{{scaleX:1,duration:{d},ease:'power3.out'}},{max(0.05, t):.2f});\n"


def draw(sel, t, d=0.8):
    return (f"    tl.fromTo('{sel}',{{opacity:0}},{{opacity:1,duration:0.05}},{t:.2f});\n"
            f"    tl.fromTo('{sel}',{{strokeDashoffset:2400}},{{strokeDashoffset:0,duration:{d},ease:'power2.inOut'}},{t + 0.02:.2f});\n")


def count(sel, t, to, d=0.9):
    return (f"    (function(){{ const o={{v:0}}; const el=document.querySelector('{sel}');"
            f" tl.fromTo(o,{{v:0}},{{v:{to},duration:{d},ease:'power2.out',onUpdate:function(){{el.textContent=Math.round(o.v);}}}},{t:.2f}); }})();\n")


frames = {}
sfx = []

# ---------------- 01 HOOK (fixed brand layout) ----------------
d = FD[0]
frames['01-hook'] = frame('01-hook', """
.hk-photo { position:absolute; left:0; right:0; top:0; height:880px; overflow:hidden; background:#05070c; }
.hk-photo img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:42% 50%; }
.hk-scrim { position:absolute; inset:0; background:linear-gradient(180deg, rgba(11,14,20,0.25) 0%, rgba(11,14,20,0) 40%, rgba(11,14,20,0.99) 100%); }
.hk-panel { position:absolute; left:0; right:0; top:760px; padding:30px 64px 0; display:flex; flex-direction:column; align-items:flex-start; }
.hk-masthead { display:flex; align-items:center; gap:14px; margin-bottom:28px; opacity:0; }
.hk-logo { width:60px; height:60px; flex:none; } .hk-logo img { display:block; width:100%; height:100%; }
.hk-mw { font-weight:800; font-size:34px; color:#fff; }
.hk-badge { display:inline-flex; align-items:center; gap:10px; padding:11px 19px; border-radius:9px; border:1.5px solid rgba(255,90,31,0.85); background:rgba(255,90,31,0.12); margin-bottom:30px; opacity:0; }
.hk-badge .d { width:8px; height:8px; border-radius:50%; background:#FF5A1F; flex:none; }
.hk-badge span { font-weight:500; font-size:24px; letter-spacing:0.03em; color:#fff; white-space:nowrap; }
.hk-name-wrap { overflow:hidden; padding-bottom:6px; }
.hk-name { font-weight:900; font-size:70px; line-height:1.06; letter-spacing:-0.02em; color:#fff; white-space:nowrap; }
.hk-name.o { font-size:150px; line-height:1; color:#FF5A1F; }
.hk-name.o small { font-size:56px; font-weight:800; color:#fff; letter-spacing:-0.01em; }
.hk-sub { margin-top:18px; font-weight:700; font-size:34px; line-height:1.3; color:rgba(255,255,255,0.92); opacity:0; }
.hk-sub b { color:#FF5A1F; font-weight:800; }
.hk-tags { display:flex; flex-direction:column; gap:34px; margin-top:52px; }
.hk-tag { font-weight:800; font-size:42px; line-height:1; color:#FF5A1F; opacity:0; white-space:nowrap; }
.hk-tag.warn { color:#FF4438; }
.hk-tag .dot { display:inline-block; width:13px; height:13px; border-radius:50%; background:currentColor; margin:0 16px 8px 0; vertical-align:middle; }
""", """
    <div class="hk-photo"><img src="assets/img/article-hero.jpg" alt=""><div class="hk-scrim"></div><div class="credit" style="top:24px;bottom:auto;right:24px;">Ảnh: Tuổi Trẻ</div></div>
    <div class="hk-panel">
      <div class="hk-masthead"><div class="hk-logo"><img src="public/logo.png" alt=""></div><div class="hk-mw">Tin Tức Số</div></div>
      <div class="hk-badge"><span class="d"></span><span>Nguồn: Tuổi Trẻ · Dân Trí · 7/12/2026</span></div>
      <div class="hk-name-wrap"><div class="hk-name" id="hk-n1">Hà Nội đề xuất thêm</div></div>
      <div class="hk-name-wrap"><div class="hk-name o" id="hk-n2">4 cầu <small>vượt sông Hồng</small></div></div>
      <div class="hk-sub" id="hk-sub">Ưu tiên trong quy hoạch giao thông<br>Thủ đô tầm nhìn <b>100 năm</b></div>
      <div class="hk-tags">
        <div class="hk-tag" id="hk-t1"><span class="dot"></span>27 công trình vượt sông</div>
        <div class="hk-tag warn" id="hk-t2"><span class="dot"></span>Cầu trung tâm quá tải</div>
      </div>
    </div>
""", f"""
    tl.fromTo('.hk-photo',{{autoAlpha:0,scale:1.1}},{{autoAlpha:1,scale:1,duration:0.9,ease:'power2.out'}},0);
    tl.fromTo('.hk-panel',{{autoAlpha:0,y:48}},{{autoAlpha:1,y:0,duration:0.55,ease:'power3.out'}},0.05);
    tl.fromTo('.hk-masthead',{{autoAlpha:0,y:14}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0.22);
    tl.fromTo('.hk-badge',{{autoAlpha:0,scale:0.9}},{{autoAlpha:1,scale:1,duration:0.36,ease:'back.out(1.7)'}},0.42);
    tl.fromTo('#hk-n1',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},0.55);
    tl.fromTo('#hk-n2',{{yPercent:118}},{{yPercent:0,duration:0.6,ease:'power4.out'}},0.9);
    tl.fromTo('#hk-sub',{{autoAlpha:0,y:16}},{{autoAlpha:1,y:0,duration:0.45,ease:'power2.out'}},1.4);
    tl.fromTo('#hk-t1',{{autoAlpha:0,x:-18}},{{autoAlpha:1,x:0,duration:0.36,ease:'power2.out'}},1.9);
    tl.fromTo('#hk-t2',{{autoAlpha:0,x:-18}},{{autoAlpha:1,x:0,duration:0.36,ease:'power2.out'}},2.2);
    tl.to('.hk-photo img',{{scale:1.06,duration:{d},ease:'none'}},0);
""")
sfx += [('impact-bass-1.mp3', 0.9, 0.6, 0.35), ('pop.mp3', 1.9, 0.4, 0.3)]

# ---------------- 02 WHAT HAPPENED (photo + panel + performance-code strip + 4 ticker cells) ----------------
d = FD[1]
t_lay = find(2, 'lấy')
t_don = find(2, 'đơn')
cells = [('BTR', 'Bát Tràng', find(2, 'Bát')), ('MĐG', 'Mai Động', find(2, 'Mai')),
         ('CKH', 'Cự Khối', find(2, 'Cự')), ('TXA', 'Tàm Xá', find(2, 'Tam'))]
cell_html, cell_js = [], []
for k, (code, name, t) in enumerate(cells):
    x = 64 + (k % 2) * 484
    y = 1150 + (k // 2) * 190
    cell_html.append(f'<div class="w-cell glow" id="wc{k}" style="left:{x}px;top:{y}px"><div class="cd">{code}<span class="tri-up"></span></div>'
                     f'<div class="nm">Cầu {name}</div><div class="st">Đề xuất xây mới</div></div>')
    cell_js.append(pop(f'#wc{k}', t - 0.12))
    sfx.append(('click-soft.mp3', FS[1] + max(0.05, t - 0.12), 0.3, 0.3))
frames['02-what'] = frame('02-what', """
.w-photo { position:absolute; left:64px; right:64px; top:300px; height:470px; border-radius:18px; overflow:hidden; opacity:0; }
.w-photo img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:30% 40%; }
.w-strip { position:absolute; left:64px; right:64px; top:790px; height:46px; display:flex; align-items:center; gap:30px; padding:0 18px; border-top:1.5px solid rgba(255,90,31,0.6); border-bottom:1.5px solid rgba(255,90,31,0.6); overflow:hidden; opacity:0; }
.w-strip span { font-weight:700; font-size:20px; letter-spacing:0.14em; color:rgba(255,255,255,0.45); white-space:nowrap; }
.w-strip span b { color:#FF5A1F; font-weight:800; }
.w-head { position:absolute; left:64px; right:64px; top:930px; font-weight:900; font-size:62px; line-height:1.12; color:#fff; }
.w-head .ln { overflow:hidden; } .w-head .ln > span { display:block; white-space:nowrap; }
.w-head .o { color:#FF5A1F; }
.w-chip { position:absolute; right:64px; top:866px; display:inline-flex; align-items:center; gap:10px; padding:8px 18px; border-radius:100px; background:#FF5A1F; font-weight:800; font-size:24px; color:#0B0E14; opacity:0; }
.w-cell { position:absolute; width:468px; height:170px; padding:22px 28px; border-radius:14px; background:#121724; border:1.5px solid rgba(255,90,31,0.55); opacity:0; }
.w-cell .cd { display:flex; align-items:center; justify-content:space-between; font-weight:800; font-size:24px; letter-spacing:0.2em; color:rgba(255,255,255,0.5); }
.w-cell .nm { margin-top:12px; font-weight:900; font-size:46px; line-height:1.05; color:#fff; white-space:nowrap; }
.w-cell .st { margin-top:10px; font-weight:600; font-size:24px; color:#FF5A1F; }
""", f"""
    <div class="w-photo glow" id="w-photo"><img src="assets/img/article-hero.jpg" alt=""><div class="credit">Ảnh: Tuổi Trẻ</div></div>
    <div class="w-strip" id="w-strip"><span>SÔNG HỒNG <b>+4</b></span><span>BTR ▲</span><span>MĐG ▲</span><span>CKH ▲</span><span>TXA ▲</span><span>QH 100 NĂM</span><span>HN·GTVT</span></div>
    <div class="kick" id="w-kick" style="top:875px"><span class="bar"></span>Chuyện gì xảy ra</div>
    <div class="w-chip" id="w-chip">Đang lấy ý kiến</div>
    <div class="w-head">
      <div class="ln"><span id="w-h1">Đề xuất xây mới</span></div>
      <div class="ln"><span id="w-h2"><span class="o">4 cầu</span> qua sông Hồng</span></div>
    </div>
    {''.join(cell_html)}
""", f"""
    tl.fromTo('#w-photo',{{autoAlpha:0,y:30}},{{autoAlpha:1,y:0,duration:0.6,ease:'power3.out'}},0.05);
    tl.to('#w-photo img',{{scale:1.08,duration:{d},ease:'none'}},0);
    tl.fromTo('#w-strip',{{autoAlpha:0,clipPath:'inset(0 100% 0 0)'}},{{autoAlpha:1,clipPath:'inset(0 0% 0 0)',duration:0.7,ease:'power2.inOut'}},0.35);
    tl.to('#w-strip span',{{x:-120,duration:{d},ease:'none'}},0.35);
{fade('#w-kick', 0.5, x=-20, y=0)}{pop('#w-chip', t_lay - 0.1)}{wipe('#w-h1', t_don - 0.3)}{wipe('#w-h2', t_don + 0.1)}{''.join(cell_js)}""")
sfx += [('whoosh-short.mp3', FS[1] - 0.1, 0.5, 0.25), ('pop.mp3', FS[1] + t_lay - 0.1, 0.4, 0.3)]

# ---------------- 03 KEY FACTS (board rows: index + mini bar icon + value + status; stacked status bar) ----------------
d = FD[2]
facts = [('9', 'cầu', 'Đang khai thác', 'Thăng Long · Long Biên · Nhật Tân…', 0.62, find(3, 'chín')),
         ('7', 'cầu', 'Đang thi công', 'Trần Hưng Đạo · Tứ Liên · Hồng Hà…', 0.48, find(3, 'bảy')),
         ('11', 'công trình', 'Quy hoạch bổ sung', 'Bát Tràng · Mai Động · Cự Khối…', 0.78, find(3, '11'))]
rows, fjs = [], []
for k, (num, unit, lab, ex, h, t) in enumerate(facts):
    top = 470 + k * 290
    col = '#FF5A1F' if k != 1 else 'rgba(255,255,255,0.55)'
    rows.append(f'<div class="f-row" id="fr{k}" style="top:{top}px"><div class="f-idx">0{k + 1}</div>'
                f'<div class="f-mini"><i style="height:{int(h * 100)}%;background:{col}" id="fm{k}"></i></div>'
                f'<div class="f-txt"><div class="f-lab">{lab}</div><div class="f-ex">{ex}</div></div>'
                f'<div class="f-val"><b>{num}</b><span>{unit}</span></div></div>')
    fjs.append(fade(f'#fr{k}', t - 0.2, x=-30, y=0) + grow_y(f'#fm{k}', t - 0.05, 0.5))
    sfx.append(('click-soft.mp3', FS[2] + max(0.05, t - 0.2), 0.3, 0.3))
t11 = find(3, '11')
frames['03-facts'] = frame('03-facts', """
.f-board { left:40px; right:40px; top:300px; height:1300px; }
.f-row { position:absolute; left:64px; right:64px; height:250px; display:flex; align-items:center; gap:28px; padding:0 34px; border-radius:14px; background:rgba(255,255,255,0.03); border:1.5px solid rgba(255,255,255,0.08); opacity:0; }
.f-idx { font-weight:800; font-size:30px; color:rgba(255,255,255,0.4); width:44px; flex:none; }
.f-mini { width:26px; height:110px; flex:none; display:flex; align-items:flex-end; border-bottom:2px solid rgba(255,255,255,0.3); }
.f-mini i { display:block; width:100%; border-radius:3px 3px 0 0; transform-origin:bottom; }
.f-txt { flex:1; min-width:0; }
.f-lab { font-weight:800; font-size:40px; color:#fff; }
.f-ex { margin-top:10px; font-weight:500; font-size:24px; color:rgba(255,255,255,0.55); white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.f-val { text-align:right; flex:none; }
.f-val b { display:block; font-weight:900; font-size:104px; line-height:0.95; color:#FF5A1F; }
.f-val span { font-weight:700; font-size:24px; letter-spacing:0.08em; text-transform:uppercase; color:rgba(255,255,255,0.6); }
.f-stack { position:absolute; left:64px; right:64px; top:1360px; opacity:0; }
.f-stack .lab { display:flex; justify-content:space-between; font-weight:700; font-size:22px; letter-spacing:0.14em; text-transform:uppercase; color:rgba(255,255,255,0.55); margin-bottom:14px; }
.f-stack .lab b { color:#FF5A1F; }
.f-bar { display:flex; gap:6px; height:40px; }
.f-bar i { display:block; height:100%; border-radius:6px; transform-origin:left; }
""", f"""
    <div class="term f-board" id="f-board"><div class="term-h"><div class="t">Sông Hồng · khu vực Hà Nội</div><div class="live"><i></i>TRẠNG THÁI</div></div></div>
    {''.join(rows)}
    <div class="f-stack" id="f-stack"><div class="lab"><span>9 · 7 · 11</span><b>= 27 công trình</b></div>
      <div class="f-bar"><i id="fb0" style="flex:9;background:#FF5A1F"></i><i id="fb1" style="flex:7;background:rgba(255,255,255,0.5)"></i><i id="fb2" style="flex:11;background:rgba(255,90,31,0.45);border:2px dashed #FF5A1F"></i></div></div>
""", f"""
    tl.fromTo('#f-board',{{autoAlpha:0,y:24}},{{autoAlpha:1,y:0,duration:0.5,ease:'power3.out'}},0.05);
{''.join(fjs)}{fade('#f-stack', t11 + 0.5, y=12)}{grow_x('#fb0', t11 + 0.6, 0.4)}{grow_x('#fb1', t11 + 0.8, 0.4)}{grow_x('#fb2', t11 + 1.0, 0.45)}""")
sfx += [('whoosh-short.mp3', FS[2] - 0.1, 0.5, 0.25)]

# ---------------- 04 DATA MOMENT (giant 27 + line chart drawing behind, x3 comparison bars) ----------------
d = FD[3]
t27 = find(4, '27')
tgap = find(4, 'gấp')
frames['04-data'] = frame('04-data', """
.d-kick { top:330px; }
.d-chart { position:absolute; left:0; top:400px; width:1080px; height:470px; }
.d-chart .area { opacity:0; }
.d-num { position:absolute; left:0; right:0; top:470px; text-align:center; font-weight:900; font-size:400px; line-height:1; letter-spacing:-0.04em; color:#FF5A1F; text-shadow:0 0 60px rgba(255,90,31,0.35); opacity:0; }
.d-lab { position:absolute; left:64px; right:64px; top:900px; text-align:center; font-weight:800; font-size:46px; line-height:1.2; color:#fff; opacity:0; }
.d-lab small { display:block; margin-top:8px; font-weight:600; font-size:30px; color:rgba(255,255,255,0.6); }
.d-cmp { left:64px; right:64px; top:1090px; height:440px; padding:0; }
.d-cmp .body { position:absolute; left:40px; right:40px; top:90px; bottom:36px; display:flex; align-items:flex-end; gap:40px; }
.d-col { flex:1; display:flex; flex-direction:column; align-items:center; justify-content:flex-end; height:100%; }
.d-col .v { font-weight:900; font-size:56px; color:#fff; margin-bottom:10px; opacity:0; }
.d-col .b { width:100%; border-radius:8px 8px 0 0; transform-origin:bottom; }
.d-col .n { margin-top:12px; font-weight:700; font-size:24px; color:rgba(255,255,255,0.6); text-align:center; }
.d-x3 { flex:none; align-self:center; font-weight:900; font-size:110px; color:#FF5A1F; opacity:0; }
""", """
    <div class="kick d-kick" id="d-kick"><span class="bar"></span>Con số chính</div>
    <svg class="d-chart" viewBox="0 0 1080 640" preserveAspectRatio="none">
      <path class="area" id="d-area" d="M40 600 L180 560 L320 575 L460 470 L600 495 L740 330 L880 360 L1040 120 L1040 640 L40 640 Z" fill="rgba(255,90,31,0.08)"/>
      <path class="ln-draw" id="d-line" d="M40 600 L180 560 L320 575 L460 470 L600 495 L740 330 L880 360 L1040 120" stroke="rgba(255,90,31,0.4)" stroke-width="6" vector-effect="non-scaling-stroke"/>
    </svg>
    <div class="d-num" id="d-num">0</div>
    <div class="d-lab" id="d-lab">công trình đường bộ vượt sông Hồng<small>trong khu vực Hà Nội · theo quy hoạch</small></div>
    <div class="term d-cmp glow" id="d-cmp"><div class="term-h"><div class="t">Đang khai thác → quy hoạch</div><div class="live"><i></i>×3</div></div>
      <div class="body">
        <div class="d-col"><div class="v" id="d-v1">9</div><div class="b" id="d-b1" style="height:70px;background:rgba(255,255,255,0.5)"></div><div class="n">Cầu đang khai thác</div></div>
        <div class="d-x3" id="d-x3">×3</div>
        <div class="d-col"><div class="v" id="d-v2" style="color:#FF5A1F">27</div><div class="b" id="d-b2" style="height:210px;background:#FF5A1F"></div><div class="n">Tổng công trình</div></div>
      </div>
    </div>
""", f"""
{fade('#d-kick', 0.1, x=-20, y=0)}{draw('#d-line', 0.3, max(0.8, t27 + 0.9 - 0.3))}    tl.fromTo('#d-area',{{opacity:0}},{{opacity:1,duration:0.5}},{t27 + 0.6:.2f});
    tl.fromTo('#d-num',{{autoAlpha:0,scale:0.85}},{{autoAlpha:1,scale:1,duration:0.5,ease:'power3.out'}},{t27 - 0.3:.2f});
{count('#d-num', t27 - 0.25, 27, 1.15)}{fade('#d-lab', t27 + 0.4, y=14)}    tl.fromTo('#d-cmp',{{autoAlpha:0,y:30}},{{autoAlpha:1,y:0,duration:0.5,ease:'power3.out'}},{tgap - 0.6:.2f});
{grow_y('#d-b1', tgap - 0.35, 0.5)}{fade('#d-v1', tgap - 0.1, y=8)}{pop('#d-x3', tgap, 0.4)}{grow_y('#d-b2', tgap + 0.15, 0.6)}{fade('#d-v2', tgap + 0.6, y=8)}""")
sfx += [('whoosh-short.mp3', FS[3] - 0.1, 0.5, 0.25), ('impact-bass-1.mp3', FS[3] + t27 + 0.85, 0.6, 0.3), ('pop.mp3', FS[3] + tgap, 0.4, 0.3)]

# ---------------- 05 CONTEXT (old-bridge red rows + lane-scale bar chart + overload status) ----------------
d = FD[4]
old = [('Long Biên', 'Đi chung đường sắt · quy mô nhỏ', find(5, 'Long')),
       ('Thăng Long', 'Đi chung đường sắt · quy mô nhỏ', find(5, 'Thăng')),
       ('Chương Dương', 'Thường xuyên ùn tắc', find(5, 'Chương'))]
orows, ojs = [], []
for k, (nm, note, t) in enumerate(old):
    if nm == 'Chương Dương':
        t = find(5, 'Chương', 1) - 0.25  # reveal on the "thường xuyên ùn tắc" mention
    orows.append(f'<div class="c-row" id="cr{k}"><span class="tri-dn"></span><div class="nm">{nm}</div><div class="nt">{note}</div></div>')
    ojs.append(fade(f'#cr{k}', t - 0.15, x=-24, y=0))
    sfx.append(('click-soft.mp3', FS[4] + max(0.05, t - 0.15), 0.3, 0.28))
# lane scale — Dân Trí: Thanh Trì, Vĩnh Tuy 1, Vĩnh Tuy 2, Nhật Tân 6–8 làn; Vĩnh Thịnh, Văn Lang 4 làn
bars = [('Thanh Trì', 8), ('Vĩnh Tuy 1', 8), ('Vĩnh Tuy 2', 8), ('Nhật Tân', 8), ('Vĩnh Thịnh', 4), ('Văn Lang', 4)]
t_moi = find(5, 'mới')
bhtml, bjs = [], []
for k, (nm, lanes) in enumerate(bars):
    hh = int(lanes / 8 * 300)
    rng = '<i class="rng"></i>' if lanes == 8 else ''
    bhtml.append(f'<div class="c-bc"><div class="c-bv" id="cbv{k}">{"6–8" if lanes == 8 else "4"}</div>'
                 f'<div class="c-b" id="cb{k}" style="height:{hh}px">{rng}</div><div class="c-bn">{nm}</div></div>')
    bjs.append(grow_y(f'#cb{k}', 0.6 + 0.12 * k + 2.9, 0.5) + fade(f'#cbv{k}', 0.6 + 0.12 * k + 3.3, y=8))
t_qua = find(5, 'quá')
frames['05-context'] = frame('05-context', """
.c-kick { top:300px; }
.c-old { left:64px; right:64px; top:370px; height:440px; }
.c-row { display:flex; align-items:center; gap:22px; padding:0 30px; height:118px; border-bottom:1.5px solid rgba(255,255,255,0.08); opacity:0; }
.c-row .nm { font-weight:900; font-size:42px; color:#fff; width:370px; flex:none; white-space:nowrap; }
.c-row .nt { font-weight:600; font-size:26px; color:#FF4438; white-space:nowrap; }
.c-new { left:64px; right:64px; top:850px; height:560px; }
.c-chart { position:absolute; left:30px; right:30px; top:96px; height:420px; display:flex; align-items:flex-end; gap:22px; border-bottom:2px solid rgba(255,255,255,0.25); }
.c-bc { flex:1; display:flex; flex-direction:column; align-items:center; justify-content:flex-end; height:100%; position:relative; }
.c-bv { font-weight:900; font-size:34px; color:#FF5A1F; margin-bottom:8px; opacity:0; }
.c-b { width:100%; background:#FF5A1F; border-radius:6px 6px 0 0; transform-origin:bottom; position:relative; overflow:hidden; }
.c-b .rng { position:absolute; left:0; right:0; top:0; height:25%; background:repeating-linear-gradient(135deg, rgba(11,14,20,0.35) 0 8px, transparent 8px 16px); }
.c-bn { position:absolute; bottom:-46px; font-weight:700; font-size:20px; color:rgba(255,255,255,0.6); white-space:nowrap; }
.c-unit { position:absolute; right:30px; top:70px; font-weight:700; font-size:20px; letter-spacing:0.14em; color:rgba(255,255,255,0.45); text-transform:uppercase; }
.c-stat { position:absolute; left:64px; right:64px; top:1450px; height:92px; display:flex; align-items:center; gap:20px; padding:0 30px; border-radius:14px; background:rgba(255,68,56,0.12); border:2px solid rgba(255,68,56,0.8); opacity:0; }
.c-stat .t { font-weight:800; font-size:32px; color:#fff; white-space:nowrap; }
.c-stat .t b { color:#FF4438; font-weight:900; }
""", f"""
    <div class="kick c-kick" id="c-kick"><span class="bar"></span>Vì sao cần thêm cầu</div>
    <div class="term c-old" id="c-old"><div class="term-h"><div class="t">Cầu cũ · khu trung tâm</div><div class="live" style="color:#FF4438"><i style="background:#FF4438"></i>QUÁ TẢI</div></div>{''.join(orows)}</div>
    <div class="term c-new" id="c-new"><div class="term-h"><div class="t">Quy mô cầu mới hơn</div><div class="live"><i></i>LÀN XE</div></div><div class="c-unit">Số làn xe</div>
      <div class="c-chart">{''.join(bhtml)}</div></div>
    <div class="c-stat" id="c-stat"><span class="tri-dn"></span><div class="t">Cầu mới chưa xong · cầu trung tâm <b>vẫn quá tải</b></div></div>
""", f"""
{fade('#c-kick', 0.05, x=-20, y=0)}    tl.fromTo('#c-old',{{autoAlpha:0,y:24}},{{autoAlpha:1,y:0,duration:0.5,ease:'power3.out'}},0.15);
{''.join(ojs)}    tl.fromTo('#c-new',{{autoAlpha:0,y:24}},{{autoAlpha:1,y:0,duration:0.5,ease:'power3.out'}},3.2);
{''.join(bjs)}    tl.fromTo('#c-stat',{{autoAlpha:0,scale:0.95}},{{autoAlpha:1,scale:1,duration:0.4,ease:'back.out(1.6)'}},{t_moi - 0.1:.2f});
    tl.to('#c-stat',{{keyframes:[{{borderColor:'rgba(255,68,56,1)',duration:0.3}},{{borderColor:'rgba(255,68,56,0.6)',duration:0.3}}]}},{t_qua:.2f});
""")
sfx += [('whoosh-short.mp3', FS[4] - 0.1, 0.5, 0.25), ('pop.mp3', FS[4] + 3.2, 0.4, 0.25), ('impact-bass-1.mp3', FS[4] + t_moi - 0.1, 0.6, 0.22)]

# ---------------- 06 IMPACT (river network board: proportional bars + ring-road route sparkline) ----------------
d = FD[5]
rivers = [('Sông Hồng', 27, '9 khai thác · 7 thi công · 11 quy hoạch', 0.5),
          ('Sông Đuống', 9, '4 đang dùng · 5 quy hoạch', find(6, 'Đuống') - 0.4),
          ('Sông Đà', 4, '2 đã xây · 2 quy hoạch mới', find(6, 'Đà') - 0.3)]
rv, rjs = [], []
for k, (nm, n, note, t) in enumerate(rivers):
    w = int(n / 27 * 100)
    rv.append(f'<div class="i-row" id="ir{k}"><div class="i-top"><div class="nm">{nm}</div><div class="v" id="iv{k}">{n}</div></div>'
              f'<div class="i-track"><i id="ib{k}" style="width:{w}%"></i></div><div class="i-note">{note}</div></div>')
    rjs.append(fade(f'#ir{k}', t, y=10) + grow_x(f'#ib{k}', t + 0.1, 0.6))
    sfx.append(('click-soft.mp3', FS[5] + max(0.05, t), 0.3, 0.28))
t_vanh = find(6, 'vành')
t_thanh = find(6, 'Thanh')
frames['06-impact'] = frame('06-impact', """
.i-kick { top:300px; }
.i-net { left:64px; right:64px; top:370px; height:640px; }
.i-row { position:absolute; left:34px; right:34px; opacity:0; }
.i-top { display:flex; align-items:baseline; justify-content:space-between; }
.i-top .nm { font-weight:800; font-size:40px; color:#fff; }
.i-top .v { font-weight:900; font-size:64px; color:#FF5A1F; }
.i-track { margin-top:8px; height:22px; border-radius:11px; background:rgba(255,255,255,0.08); overflow:hidden; }
.i-track i { display:block; height:100%; border-radius:11px; background:linear-gradient(90deg, #FF5A1F, #FF4438); transform-origin:left; }
.i-note { margin-top:10px; font-weight:600; font-size:24px; color:rgba(255,255,255,0.55); }
.i-route { left:64px; right:64px; top:1050px; height:480px; }
.i-route svg { position:absolute; left:20px; top:80px; width:912px; height:250px; }
.i-node { opacity:0; }
.i-lbl { position:absolute; font-weight:800; font-size:26px; color:#fff; white-space:nowrap; opacity:0; }
.i-lbl small { display:block; font-weight:600; font-size:20px; color:rgba(255,255,255,0.55); }
.i-out { position:absolute; left:34px; right:34px; bottom:30px; display:flex; align-items:center; gap:18px; font-weight:800; font-size:32px; color:#fff; opacity:0; white-space:nowrap; }
.i-out b { color:#FF5A1F; }
""", f"""
    <div class="kick i-kick" id="i-kick"><span class="bar"></span>Mạng lưới vượt sông</div>
    <div class="term i-net" id="i-net"><div class="term-h"><div class="t">Công trình vượt sông · quy hoạch</div><div class="live"><i></i>3 SÔNG</div></div>
      <div style="position:absolute;left:0;right:0;top:100px;">{''.join(r.replace('class="i-row"', f'class="i-row" style="top:{k * 180}px"') for k, r in enumerate(rv))}</div></div>
    <div class="term i-route glow" id="i-route"><div class="term-h"><div class="t">Đề xuất đi kèm</div><div class="live"><i></i>VÀNH ĐAI 2,5</div></div>
      <svg viewBox="0 0 912 250">
        <path class="ln-draw" id="i-path" d="M40 190 C 200 190, 260 70, 456 80 S 720 170, 872 60" stroke="#FF5A1F" stroke-width="10"/>
        <circle class="i-node" id="i-n1" cx="40" cy="190" r="16" fill="#FF5A1F"/>
        <circle class="i-node" id="i-n2" cx="456" cy="80" r="18" fill="#0B0E14" stroke="#FF5A1F" stroke-width="7"/>
        <circle class="i-node" id="i-n3" cx="872" cy="60" r="16" fill="#FF5A1F"/>
      </svg>
      <div class="i-lbl" id="i-l1" style="left:30px;top:300px">Vành đai 2,5<small>hoàn chỉnh tuyến</small></div>
      <div class="i-lbl" id="i-l2" style="left:360px;top:110px">Cầu Bát Tràng</div>
      <div class="i-lbl" id="i-l3" style="right:30px;top:300px;text-align:right">Lý Thánh Tông<small>điểm kết nối</small></div>
      <div class="i-out" id="i-out"><span class="tri-dn" style="border-top-color:#FF5A1F"></span>Mục tiêu: <b>giảm tải cầu Thanh Trì</b></div>
    </div>
""", f"""
{fade('#i-kick', 0.05, x=-20, y=0)}    tl.fromTo('#i-net',{{autoAlpha:0,y:24}},{{autoAlpha:1,y:0,duration:0.5,ease:'power3.out'}},0.1);
{''.join(rjs)}    tl.fromTo('#i-route',{{autoAlpha:0,y:24}},{{autoAlpha:1,y:0,duration:0.5,ease:'power3.out'}},{t_vanh - 0.7:.2f});
{pop('#i-n1', t_vanh - 0.3, 0.3)}{fade('#i-l1', t_vanh - 0.2, y=8)}{draw('#i-path', t_vanh, 1.3)}{pop('#i-n2', find(6, 'Bát') - 0.1, 0.3)}{fade('#i-l2', find(6, 'Bát'), y=8)}{pop('#i-n3', t_vanh + 1.25, 0.3)}{fade('#i-l3', t_vanh + 1.3, y=8)}{fade('#i-out', t_thanh - 0.5, y=10)}""")
sfx += [('whoosh-short.mp3', FS[5] - 0.1, 0.5, 0.25), ('pop.mp3', FS[5] + t_vanh - 0.7, 0.4, 0.25), ('chime.mp3', FS[5] + t_thanh - 0.5, 0.8, 0.2)]

# ---------------- 07 CTA (fixed brand layout) ----------------
d = FD[6]
t_hay = find(7, 'Hãy')
frames['07-cta'] = frame('07-cta', """
.t-wrap { position:absolute; left:64px; right:64px; top:330px; text-align:center; }
.t-kicker { font-weight:700; font-size:26px; letter-spacing:0.26em; text-transform:uppercase; color:#FF5A1F; opacity:0; }
.t-ctx { display:inline-flex; align-items:center; gap:12px; margin-top:26px; padding:10px 20px; border-radius:10px; border:1.5px solid rgba(255,255,255,0.18); font-weight:600; font-size:28px; color:rgba(255,255,255,0.8); opacity:0; }
.t-ctx .rc { width:20px; height:20px; border-radius:50%; border:3px solid #FF5A1F; }
.t-head { margin-top:34px; font-weight:900; font-size:62px; line-height:1.14; color:#fff; }
.t-head .ln { overflow:hidden; } .t-head .ln > span { display:block; white-space:nowrap; }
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
      <div class="t-ctx" id="t-ctx"><span class="rc"></span>Hà Nội · 27 công trình vượt sông Hồng</div>
      <div class="t-head">
        <div class="ln"><span id="t-h1">Thêm cầu vượt sông Hồng:</span></div>
        <div class="ln"><span id="t-h2" class="o">đủ giải bài toán ùn tắc</span></div>
        <div class="ln"><span id="t-h3">hay <span class="r">cần thêm giải pháp</span>?</span></div>
      </div>
      <div class="t-opts">
        <div class="t-opt up" id="t-o1"><div class="emo"></div><div class="lab">Đủ giải<br>bài toán ùn tắc</div></div>
        <div class="t-vs" id="t-vs">VS</div>
        <div class="t-opt down" id="t-o2"><div class="emo"></div><div class="lab">Cần thêm<br>giải pháp khác</div></div>
      </div>
      <div class="t-cta" id="t-cta"><span class="ico"></span><span>Bình luận quan điểm của bạn</span></div>
    </div>
    <div class="t-sign" id="t-sign"><img class="m" src="public/logo.png" alt=""><span class="w">Tin Tức Số</span></div>
""", f"""
    tl.fromTo('#t-kicker',{{autoAlpha:0,y:-12}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0);
    tl.fromTo('#t-ctx',{{autoAlpha:0,y:-10}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0.15);
    tl.fromTo('#t-h1',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},0.2);
    tl.fromTo('#t-h2',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},{find(7, 'đủ') - 0.1:.2f});
    tl.fromTo('#t-o1',{{autoAlpha:0,y:28,scale:0.92}},{{autoAlpha:1,y:0,scale:1,duration:0.42,ease:'back.out(1.5)'}},{find(7, 'tắc') - 0.05:.2f});
    tl.fromTo('#t-h3',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},{find(7, 'hay') - 0.05:.2f});
    tl.fromTo('#t-vs',{{autoAlpha:0,scale:0.5}},{{autoAlpha:1,scale:1,duration:0.3,ease:'back.out(2)'}},{find(7, 'hay'):.2f});
    tl.fromTo('#t-o2',{{autoAlpha:0,y:28,scale:0.92}},{{autoAlpha:1,y:0,scale:1,duration:0.42,ease:'back.out(1.5)'}},{find(7, 'pháp') - 0.05:.2f});
    tl.fromTo('#t-cta',{{autoAlpha:0,y:22}},{{autoAlpha:1,y:0,duration:0.44,ease:'power3.out'}},{t_hay - 0.1:.2f});
    tl.to('#t-cta',{{keyframes:[{{scale:1.04,duration:0.45,ease:'sine.inOut'}},{{scale:1,duration:0.45,ease:'sine.inOut'}},{{scale:1.04,duration:0.45,ease:'sine.inOut'}},{{scale:1,duration:0.45,ease:'sine.inOut'}}]}},{t_hay + 0.4:.2f});
    tl.fromTo('#t-sign',{{autoAlpha:0}},{{autoAlpha:1,duration:0.4}},{t_hay + 0.2:.2f});
""")
sfx += [('whoosh-short.mp3', FS[6] - 0.1, 0.5, 0.3), ('chime.mp3', FS[6] + t_hay, 1.0, 0.3)]

# ---------------- captions (karaoke) ----------------
caps_html, caps_js = [], []
cid = 0
for li in range(7):
    words = [dict(w, text=FIX.get((li + 1, w['text']), w['text'])) for w in STT[li]]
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


rnd = mulberry32(20261207)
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
#caps {{ position:absolute; left:80px; right:180px; top:1580px; height:110px; z-index:85; pointer-events:none; }}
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
<div id="brand-anchor"><div id="ba-source"><span class="dot"></span><span>Nguồn: {SOURCE}</span></div><div id="ba-brand"><span class="mark"><img src="public/logo.png" alt=""></span><span class="word">Tin Tức Số</span></div></div>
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
tl.to('.blob',{{x:'+=40',y:'-=30',duration:18,ease:'sine.inOut',repeat:2,yoyo:true,stagger:3}},0);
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
