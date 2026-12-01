#!/usr/bin/env python3
"""Build index.html + 7 frames for cahn-thua-kashiwa-0-5-acl-elite (style 5-map-and-geo).
Timing comes from real Vbee voice durations (ffprobe) + ElevenLabs STT word timestamps."""
import json, subprocess, html

PAD = 0.45      # tail pad per frame
LEAD = 0.10     # voice starts 0.1s into each frame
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
PADS = [PAD] * 6 + [1.4]   # CTA: let the pill pulse finish + smooth ending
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
.vdiv { position:absolute; width:4px; border-radius:2px; background:linear-gradient(180deg, rgba(255,90,31,0), #FF5A1F 18%, #FF5A1F 82%, rgba(255,90,31,0)); transform-origin:50% 50%; transform:scaleY(0); box-shadow:0 0 18px rgba(255,90,31,0.45); }
.hdiv { position:absolute; height:4px; border-radius:2px; background:linear-gradient(90deg, rgba(255,90,31,0), #FF5A1F 15%, #FF5A1F 85%, rgba(255,90,31,0)); transform-origin:50% 50%; transform:scaleX(0); box-shadow:0 0 18px rgba(255,90,31,0.45); }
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


def smash(T):
    return f"""    tl.fromTo('#cutflash',{{opacity:0}},{{opacity:0.55,duration:0.05,ease:'none'}},{T:.2f});
    tl.to('#cutflash',{{opacity:0,duration:0.16,ease:'power1.in'}},{T + 0.06:.2f});
    tl.fromTo('#content',{{scale:1}},{{scale:0.986,duration:0.06,ease:'power1.out'}},{T:.2f});
    tl.to('#content',{{scale:1,duration:0.14,ease:'power2.out'}},{T + 0.08:.2f});
"""


def count(sel, start, end, t, d, fmt="v"):
    """Count-up via proxy object; deterministic under seek (onUpdate runs on every render)."""
    return (f"    (function(){{var o={{v:{start}}};var el=document.querySelector('{sel}');"
            f"tl.to(o,{{v:{end},duration:{d},ease:'power2.out',onUpdate:function(){{var v=Math.round(o.v);el.textContent={fmt};}}}},{t:.2f});}})();\n")


frames = {}
sfx = []

# ---------------- 01 HOOK (fixed brand layout) ----------------
d = FD[0]
# ---------------- 01 HOOK (fixed brand layout) ----------------
d = FD[0]
frames['01-hook'] = frame('01-hook', """
.hk-photo { position:absolute; left:0; right:0; top:0; height:860px; overflow:hidden; background:#05070c; }
.hk-photo img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:58% 35%; }
.hk-scrim { position:absolute; inset:0; background:linear-gradient(180deg, rgba(11,14,20,0.25) 0%, rgba(11,14,20,0) 40%, rgba(11,14,20,0.99) 100%); }
.hk-panel { position:absolute; left:0; right:0; top:780px; padding:30px 64px 0; display:flex; flex-direction:column; align-items:flex-start; }
.hk-masthead { display:flex; align-items:center; gap:14px; margin-bottom:28px; opacity:0; }
.hk-logo { width:60px; height:60px; flex:none; } .hk-logo img { display:block; width:100%; height:100%; }
.hk-mw { font-weight:800; font-size:34px; color:#fff; }
.hk-badge { display:inline-flex; align-items:center; gap:10px; padding:11px 19px; border-radius:9px; border:1.5px solid rgba(255,90,31,0.85); background:rgba(255,90,31,0.12); margin-bottom:26px; opacity:0; }
.hk-badge .d { width:8px; height:8px; border-radius:50%; background:#FF5A1F; flex:none; }
.hk-badge span { font-weight:500; font-size:24px; letter-spacing:0.03em; color:#fff; white-space:nowrap; }
.hk-name-wrap { overflow:hidden; padding-bottom:6px; }
.hk-name { font-weight:900; font-size:82px; line-height:1.04; letter-spacing:-0.02em; color:#fff; white-space:nowrap; }
.hk-name.o { font-size:150px; color:#FF5A1F; }
.hk-name.o small { font-size:56px; color:#fff; letter-spacing:0; margin-left:18px; }
.hk-sub { margin-top:22px; font-weight:700; font-size:38px; line-height:1.3; color:rgba(255,255,255,0.92); opacity:0; }
.hk-sub b { color:#FF5A1F; font-weight:800; }
.hk-tags { display:flex; flex-direction:column; gap:34px; margin-top:56px; }
.hk-tag { font-weight:800; font-size:44px; line-height:1; color:#FF5A1F; opacity:0; white-space:nowrap; }
.hk-tag.warn { color:#FF4438; }
.hk-tag .dot { display:inline-block; width:13px; height:13px; border-radius:50%; background:currentColor; margin:0 16px 8px 0; vertical-align:middle; }
""", """
    <div class="hk-photo"><img src="assets/img/article-hero.jpg" alt=""><div class="hk-scrim"></div><div class="credit" style="top:24px;bottom:auto;right:24px;">Ảnh: VnExpress</div></div>
    <div class="hk-panel">
      <div class="hk-masthead"><div class="hk-logo"><img src="public/logo.png" alt=""></div><div class="hk-mw">Tin Tức Số</div></div>
      <div class="hk-badge"><span class="d"></span><span>Nguồn: VnExpress · 1/12/2026</span></div>
      <div class="hk-name-wrap"><div class="hk-name" id="hk-n1">CAHN thua Kashiwa</div></div>
      <div class="hk-name-wrap"><div class="hk-name o" id="hk-n2">0–5<small>ACL Elite</small></div></div>
      <div class="hk-sub" id="hk-sub">Lượt 6 vòng phân hạng · tối <b>1/12</b> tại <b>Nhật Bản</b></div>
      <div class="hk-tags">
        <div class="hk-tag" id="hk-t1"><span class="dot"></span>Thiếu người từ phút 21</div>
        <div class="hk-tag warn" id="hk-t2"><span class="dot"></span>Trận thua đậm nhất ở giải</div>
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


# ================= style 5-map-and-geo: shared geo helpers =================
GEO_CSS = """
.pin { position:absolute; width:56px; height:56px; margin:-56px 0 0 -28px; transform-origin:50% 100%; opacity:0; }
.pin::before { content:""; position:absolute; left:6px; top:2px; width:44px; height:44px; border-radius:50% 50% 50% 0; background:#FF5A1F; transform:rotate(-45deg); box-shadow:0 0 22px rgba(255,90,31,0.55); }
.pin::after { content:""; position:absolute; left:20px; top:16px; width:16px; height:16px; border-radius:50%; background:#0B0E14; }
.pin.red::before { background:#FF4438; box-shadow:0 0 22px rgba(255,68,56,0.55); }
.pin.dim::before { background:rgba(255,255,255,0.45); box-shadow:none; }
.pdot { position:absolute; width:18px; height:18px; margin:-9px 0 0 -9px; border-radius:50%; background:#FF5A1F; box-shadow:0 0 0 6px rgba(255,90,31,0.22); opacity:0; }
.gchip { position:absolute; display:inline-flex; align-items:center; gap:12px; padding:12px 20px; border-radius:12px; background:rgba(11,14,20,0.86); border:1.5px solid rgba(255,90,31,0.75); font-weight:700; font-size:28px; color:#fff; white-space:nowrap; opacity:0; }
.gchip .mini { position:relative; width:26px; height:30px; flex:none; }
.gchip .mini::before { content:""; position:absolute; left:2px; top:0; width:22px; height:22px; border-radius:50% 50% 50% 0; background:#FF5A1F; transform:rotate(-45deg); }
.gchip .mini::after { content:""; position:absolute; left:9px; top:7px; width:8px; height:8px; border-radius:50%; background:#0B0E14; }
.gchip small { font-weight:500; font-size:22px; color:rgba(255,255,255,0.7); }
"""

# Simplified conceptual outline of Japan (viewBox 0 0 1000 1000) — illustration, not a survey map.
JP_POLYS = [
    "300,700 380,640 460,620 540,600 600,560 640,520 660,460 680,380 700,300 730,250 765,268 752,340 735,420 722,500 702,560 652,602 592,642 522,682 452,702 382,722 322,742",
    "200,742 262,722 292,762 272,832 222,852 190,800",
    "382,724 462,712 474,752 402,764",
    "742,122 822,92 882,132 852,202 782,212 752,172",
]


def japan_svg(cls, op_fill=0.07, op_stroke=0.55):
    polys = "".join(f'<polygon points="{p}" fill="rgba(255,90,31,{op_fill})" stroke="rgba(255,90,31,{op_stroke})" stroke-width="3" stroke-linejoin="round"/>' for p in JP_POLYS)
    return f'<svg class="{cls}" viewBox="0 0 1000 1000">{polys}</svg>'


def jp_xy(box, px, py):
    """map Japan-svg coords (0..1000) into a frame box (left, top, size)."""
    l, t, s = box
    return l + px / 1000 * s, t + py / 1000 * s


# ---------------- 02 WHAT HAPPENED (photo + location pin) ----------------
d = FD[1]
t_toi = find(2, 'Tối')
t_luot = find(2, 'lượt')
t_kash = find(2, 'Kashiwa')
t_nhat = find(2, 'Nhật')
t_vis = find(2, 'Vissel')
frames['02-what'] = frame('02-what', GEO_CSS + """
.w-photo { position:absolute; left:48px; right:48px; top:380px; height:640px; border-radius:22px; overflow:hidden; background:#05070c; box-shadow:0 0 40px rgba(255,90,31,0.14); opacity:0; }
.w-photo img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:60% 40%; }
.w-photo .shade { position:absolute; inset:0; background:linear-gradient(180deg, rgba(11,14,20,0) 50%, rgba(11,14,20,0.85) 100%); }
#w-loc { left:84px; top:930px; }
.w-date { position:absolute; left:64px; top:1075px; display:flex; align-items:center; gap:16px; opacity:0; }
.w-date .b { padding:10px 18px; border-radius:10px; background:#FF5A1F; color:#0B0E14; font-weight:900; font-size:30px; }
.w-date .s { font-weight:600; font-size:30px; color:rgba(255,255,255,0.8); }
.w-head { position:absolute; left:64px; right:64px; top:1160px; white-space:nowrap; font-weight:800; font-size:52px; line-height:1.18; color:#fff; opacity:0; }
.w-head b { color:#FF5A1F; font-weight:900; }
.w-prev { position:absolute; left:64px; right:64px; top:1340px; display:flex; align-items:center; gap:22px; padding:24px 28px; border-radius:16px; background:#121724; border:1.5px solid rgba(255,255,255,0.12); opacity:0; }
.w-prev .l { font-weight:600; font-size:26px; letter-spacing:0.12em; text-transform:uppercase; color:rgba(255,255,255,0.55); }
.w-prev .r { margin-left:auto; font-weight:800; font-size:36px; color:#fff; white-space:nowrap; }
.w-prev .r b { color:#FF5A1F; font-weight:900; font-size:44px; margin-left:12px; }
""", """
    <div id="content">
    <div class="kick" id="w-k"><span class="bar"></span>Chuyện gì xảy ra</div>
    <div class="w-photo" id="w-photo"><img src="assets/img/article-hero.jpg" alt=""><div class="shade"></div><div class="credit">Ảnh: VnExpress</div></div>
    <div class="gchip" id="w-loc"><span class="mini"></span>Kashiwa, Nhật Bản <small>· sân khách</small></div>
    <div class="w-date" id="w-date"><span class="b">Tối 1/12</span><span class="s">Lượt 6 · vòng phân hạng ACL Elite</span></div>
    <div class="w-head" id="w-head">Làm khách <b>Kashiwa Reysol</b><br>đội đang đứng nhì J-League</div>
    <div class="w-prev" id="w-prev"><span class="l">Một tuần trước</span><span class="r">Thắng Vissel Kobe<b>3–1</b></span></div>
    </div>
""", f"""
    tl.fromTo('#w-k',{{autoAlpha:0,x:-16}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},0.02);
    tl.fromTo('#w-photo',{{autoAlpha:0,y:40,scale:0.97}},{{autoAlpha:1,y:0,scale:1,duration:0.6,ease:'power3.out'}},0.08);
    tl.fromTo('#w-date',{{autoAlpha:0,x:-30}},{{autoAlpha:1,x:0,duration:0.45,ease:'power2.out'}},{t_toi:.2f});
    tl.fromTo('#w-head',{{autoAlpha:0,y:24}},{{autoAlpha:1,y:0,duration:0.5,ease:'power3.out'}},{t_luot + 0.6:.2f});
    tl.fromTo('#w-loc',{{autoAlpha:0,y:-40}},{{autoAlpha:1,y:0,duration:0.5,ease:'bounce.out'}},{t_kash - 0.1:.2f});
    tl.to('#w-loc',{{keyframes:[{{scale:1.06,duration:0.18,ease:'power2.out'}},{{scale:1,duration:0.25,ease:'power2.in'}}]}},{t_nhat:.2f});
    tl.fromTo('#w-prev',{{autoAlpha:0,y:24}},{{autoAlpha:1,y:0,duration:0.45,ease:'power3.out'}},{t_vis - 0.4:.2f});
    tl.to('#w-photo img',{{scale:1.06,duration:{d},ease:'none'}},0);
""")
sfx += [('whoosh-short.mp3', FS[1] - 0.1, 0.5, 0.3), ('pop.mp3', FS[1] + t_kash, 0.4, 0.3)]

# ---------------- 03 KEY FACTS (faint Japan map behind, match timeline 0-90') ----------------
d = FD[2]
t_hai = find(3, 'Hai')
t21 = find(3, '21')
t_hoang = find(3, 'Hoàng')
t_the = find(3, 'thẻ')
t_tu = find(3, 'Từ')
t_nam = find(3, 'năm')
t_hos2 = find(3, 'Hosoya', 1)
GOALS = [(30, "30'", 'Segawa'), (47, "45+2'", 'Yamanouchi'), (56, "56'", 'Hosoya'), (59, "59'", 'Endo'), (70, "70'", 'Hosoya')]
TL_L, TL_W = 0, 952   # timeline inner width (px) for 0..90'
goal_html = "".join(
    f'<div class="f-goal" id="f-g{k}" style="left:{TL_L + m / 90 * TL_W:.0f}px;top:{268 if k % 2 == 0 else 380}px;"><span class="ball"></span><span class="mn">{lab}</span><span class="nm">{nm}</span></div>'
    for k, (m, lab, nm) in enumerate(GOALS))
goal_js = "".join(
    f"    tl.fromTo('#f-g{k}',{{autoAlpha:0,y:-30}},{{autoAlpha:1,y:0,duration:0.32,ease:'back.out(2)'}},{t_tu + 0.6 + k * 0.32:.2f});\n"
    for k in range(len(GOALS)))
frames['03-facts'] = frame('03-facts', GEO_CSS + """
.f-map { position:absolute; left:180px; top:300px; width:1000px; height:1000px; opacity:0; }
.f-head { position:absolute; left:64px; right:64px; top:370px; font-weight:900; font-size:56px; line-height:1.15; color:#fff; opacity:0; }
.f-head b { color:#FF4438; }
.f-card { position:absolute; left:64px; right:64px; top:560px; height:250px; display:flex; align-items:center; gap:36px; padding:0 40px; border-radius:20px; background:rgba(18,23,36,0.92); border:2px solid rgba(255,68,56,0.8); box-shadow:0 0 40px rgba(255,68,56,0.14); opacity:0; }
.f-red { width:96px; height:136px; flex:none; border-radius:10px; background:#FF4438; box-shadow:0 0 30px rgba(255,68,56,0.5); }
.f-card .min { font-weight:900; font-size:96px; line-height:1; color:#FF4438; }
.f-card .tx { font-weight:700; font-size:32px; line-height:1.3; color:#fff; margin-top:10px; }
.f-card .tx span { color:rgba(255,255,255,0.65); font-weight:500; }
.f-tl { position:absolute; left:64px; right:64px; top:900px; height:420px; }
.f-tl .lab { position:absolute; left:0; top:0; font-weight:700; font-size:26px; letter-spacing:0.16em; text-transform:uppercase; color:rgba(255,255,255,0.6); opacity:0; }
.f-axis { position:absolute; left:0; right:0; top:200px; height:8px; border-radius:4px; background:rgba(255,255,255,0.14); transform-origin:0 50%; transform:scaleX(0); }
.f-fill10 { position:absolute; left:calc(21 / 90 * 100%); right:0; top:200px; height:8px; border-radius:4px; background:linear-gradient(90deg, rgba(255,68,56,0.9), rgba(255,68,56,0.35)); transform-origin:0 50%; transform:scaleX(0); }
.f-tick { position:absolute; top:226px; font-weight:600; font-size:22px; color:rgba(255,255,255,0.5); transform:translateX(-50%); opacity:0; }
.f-redmk { position:absolute; top:148px; width:30px; height:42px; margin-left:-15px; border-radius:5px; background:#FF4438; opacity:0; }
.f-goal { position:absolute; top:268px; width:120px; margin-left:-60px; display:flex; flex-direction:column; align-items:center; gap:6px; opacity:0; }
.f-goal .ball { width:28px; height:28px; border-radius:50%; background:#fff; border:5px solid #FF5A1F; }
.f-goal .mn { font-weight:900; font-size:28px; color:#FF5A1F; }
.f-goal .nm { font-weight:600; font-size:20px; color:rgba(255,255,255,0.8); }
.f-ten { position:absolute; left:calc(21 / 90 * 100% + 20px); top:100px; font-weight:800; font-size:28px; color:#FF4438; opacity:0; white-space:nowrap; }
.f-eq { position:absolute; left:0; top:100px; font-weight:800; font-size:28px; color:rgba(255,255,255,0.85); opacity:0; white-space:nowrap; }
.f-sum { position:absolute; left:64px; right:64px; top:1420px; display:flex; justify-content:center; align-items:baseline; gap:20px; opacity:0; }
.f-sum .n { font-weight:900; font-size:72px; color:#FF5A1F; } .f-sum .t { font-weight:700; font-size:36px; color:#fff; }
""", f"""
    {japan_svg('f-map', 0.03, 0.16)}
    <div id="content">
    <div class="kick" id="f-k"><span class="bar"></span>Bước ngoặt</div>
    <div class="f-head" id="f-head">20 phút ngang ngửa, rồi <b>thẻ đỏ</b></div>
    <div class="f-card" id="f-card"><div class="f-red"></div><div><div class="min" id="f-min">Phút 21</div><div class="tx">Thẻ đỏ trực tiếp: Hoàng Văn Toản<br><span>phạm lỗi với Mao Hosoya đang thoát xuống</span></div></div></div>
    <div class="f-tl">
      <div class="lab" id="f-lab">Diễn biến 90 phút</div>
      <div class="f-eq" id="f-eq">11 vs 11</div>
      <div class="f-ten" id="f-ten">CAHN còn 10 người</div>
      <div class="f-axis" id="f-axis"></div>
      <div class="f-fill10" id="f-fill"></div>
      <div class="f-redmk" id="f-redmk" style="left:calc(21 / 90 * 100%);"></div>
      <div class="f-tick" id="f-t0" style="left:0;">0'</div><div class="f-tick" id="f-t45" style="left:50%;">45'</div><div class="f-tick" id="f-t90" style="left:100%;">90'</div>
      {goal_html}
    </div>
    <div class="f-sum" id="f-sum"><span class="n">5 bàn</span><span class="t">Hosoya lập cú đúp</span></div>
    </div>
    <div class="cutflash" id="cutflash"></div>
""", f"""
    tl.fromTo('.f-map',{{autoAlpha:0}},{{autoAlpha:1,duration:1.0,ease:'power1.out'}},0);
    tl.fromTo('#f-k',{{autoAlpha:0,x:-16}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},0.02);
    tl.fromTo('#f-head',{{autoAlpha:0,y:20}},{{autoAlpha:1,y:0,duration:0.5,ease:'power3.out'}},0.12);
    tl.fromTo('#f-lab',{{autoAlpha:0}},{{autoAlpha:1,duration:0.4}},0.4);
    tl.to('#f-axis',{{scaleX:1,duration:0.9,ease:'power2.out'}},0.5);
    tl.fromTo('.f-tick',{{autoAlpha:0}},{{autoAlpha:1,duration:0.4,stagger:0.1}},0.7);
    tl.fromTo('#f-eq',{{autoAlpha:0,y:10}},{{autoAlpha:1,y:0,duration:0.4}},{t_hai + 0.4:.2f});
    tl.fromTo('#f-card',{{autoAlpha:0,x:-60}},{{autoAlpha:1,x:0,duration:0.5,ease:'power3.out'}},{t21 - 0.2:.2f});
    tl.fromTo('#f-redmk',{{autoAlpha:0,y:-30,rotation:-20}},{{autoAlpha:1,y:0,rotation:0,duration:0.4,ease:'back.out(2)'}},{t_the - 0.1:.2f});
    tl.to('#f-eq',{{autoAlpha:0,duration:0.3}},{t_the:.2f});
    tl.to('#f-fill',{{scaleX:1,duration:0.8,ease:'power2.out'}},{t_the + 0.1:.2f});
    tl.fromTo('#f-ten',{{autoAlpha:0,x:-20}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},{t_the + 0.3:.2f});
{goal_js}    tl.fromTo('#f-sum',{{autoAlpha:0,y:20}},{{autoAlpha:1,y:0,duration:0.45,ease:'power3.out'}},{t_hos2 - 0.4:.2f});
{smash(t_the - 0.1)}
""")
sfx += [('whoosh-short.mp3', FS[2] - 0.1, 0.5, 0.3), ('click-soft.mp3', FS[2] + t_the - 0.1, 0.3, 0.4), ('impact-bass-1.mp3', FS[2] + t_nam, 0.6, 0.25)]

# ---------------- 04 DATA MOMENT (big map-pin 11/16 + 16-slot east table) ----------------
d = FD[3]
t_bay = find(4, 'bảy')
t_hieu = find(4, 'hiệu')
t11 = find(4, '11')
t16 = find(4, '16')
t_chi = find(4, 'Chỉ')
t_tam = find(4, 'tám')
slots = "".join(
    f'<div class="d-slot{" top" if k < 8 else ""}{" me" if k == 10 else ""}" id="d-s{k}"><span>{k + 1}</span>{"<em>CAHN</em>" if k == 10 else ""}</div>'
    for k in range(16))
frames['04-data'] = frame('04-data', GEO_CSS + """
.d-pinwrap { position:absolute; left:50%; top:360px; width:360px; height:470px; margin-left:-180px; transform-origin:50% 100%; opacity:0; }
.d-pin { position:absolute; left:30px; top:0; width:300px; height:300px; border-radius:50% 50% 50% 0; background:linear-gradient(135deg,#FF5A1F,#FF4438); transform:rotate(-45deg); box-shadow:0 0 60px rgba(255,90,31,0.45); }
.d-pinin { position:absolute; left:70px; top:40px; width:220px; height:220px; border-radius:50%; background:#0B0E14; display:flex; flex-direction:column; align-items:center; justify-content:center; }
.d-pinin .n { font-weight:900; font-size:120px; line-height:1; color:#fff; letter-spacing:-0.03em; }
.d-pinin .o { font-weight:700; font-size:30px; color:rgba(255,255,255,0.7); margin-top:4px; }
.d-shadow { position:absolute; left:50%; top:858px; width:160px; height:22px; margin-left:-80px; border-radius:50%; background:rgba(255,90,31,0.25); filter:blur(6px); opacity:0; }
.d-stats { position:absolute; left:64px; right:64px; top:910px; display:flex; justify-content:center; gap:22px; }
.d-st { padding:14px 26px; border-radius:12px; background:#121724; border:1.5px solid rgba(255,255,255,0.14); font-weight:700; font-size:32px; color:#fff; opacity:0; white-space:nowrap; }
.d-st b { color:#FF4438; font-weight:900; }
.d-grid { position:absolute; left:64px; right:64px; top:1040px; display:grid; grid-template-columns:repeat(8, 1fr); gap:12px; }
.d-slot { position:relative; height:112px; border-radius:12px; background:#121724; border:2px solid rgba(255,255,255,0.12); display:flex; flex-direction:column; align-items:center; justify-content:center; opacity:0; }
.d-slot span { font-weight:800; font-size:34px; color:rgba(255,255,255,0.75); }
.d-slot em { font-style:normal; font-weight:800; font-size:17px; color:#0B0E14; margin-top:2px; }
.d-slot.me { background:#FF4438; border-color:#FF4438; } .d-slot.me span { color:#0B0E14; }
.d-line { position:absolute; left:64px; right:64px; top:1302px; display:flex; align-items:center; gap:14px; opacity:0; }
.d-line .sw { width:30px; height:30px; border-radius:8px; border:3px solid #FF5A1F; background:rgba(255,90,31,0.2); flex:none; }
.d-line span { font-weight:700; font-size:30px; color:#fff; }
.d-line b { color:#FF5A1F; }
.d-gap { position:absolute; left:64px; right:64px; top:1380px; text-align:center; font-weight:600; font-size:28px; color:rgba(255,255,255,0.7); opacity:0; }
""", f"""
    <div id="content">
    <div class="kick" id="d-k"><span class="bar"></span>Khu vực miền Đông</div>
    <div class="d-pinwrap" id="d-pin"><div class="d-pin"></div><div class="d-pinin"><span class="n" id="d-n">0</span><span class="o">trên 16 đội</span></div></div>
    <div class="d-shadow" id="d-shadow"></div>
    <div class="d-stats"><div class="d-st" id="d-st1">7 điểm</div><div class="d-st" id="d-st2">Hiệu số <b>-6</b></div><div class="d-st" id="d-st3">6 lượt đã đá</div></div>
    <div class="d-grid">{slots}</div>
    <div class="d-line" id="d-line"><span class="sw"></span><span><b>8 đội dẫn đầu</b> mỗi khu vực vào vòng 16 đội</span></div>
    <div class="d-gap" id="d-gap">Mỗi đội đá 8 trận ở vòng phân hạng · CAHN còn 2 trận</div>
    </div>
""", f"""
    tl.fromTo('#d-k',{{autoAlpha:0,x:-16}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},0.02);
    tl.fromTo('#d-pin',{{autoAlpha:0,y:-260}},{{autoAlpha:1,y:0,duration:0.8,ease:'bounce.out'}},0.15);
    tl.fromTo('#d-shadow',{{autoAlpha:0,scaleX:0.3}},{{autoAlpha:1,scaleX:1,duration:0.6,ease:'power2.out'}},0.5);
    tl.fromTo('#d-st3',{{autoAlpha:0,y:16}},{{autoAlpha:1,y:0,duration:0.35}},0.2);
    tl.fromTo('#d-st1',{{autoAlpha:0,y:16}},{{autoAlpha:1,y:0,duration:0.35}},{t_bay - 0.1:.2f});
    tl.fromTo('#d-st2',{{autoAlpha:0,y:16}},{{autoAlpha:1,y:0,duration:0.35}},{t_hieu - 0.1:.2f});
{count('#d-n', 0, 11, 1.0, round(t11 - 1.0, 2), "v")}
    tl.fromTo('.d-slot',{{autoAlpha:0,y:20}},{{autoAlpha:1,y:0,duration:0.3,stagger:0.05,ease:'power2.out'}},{t11 - 0.2:.2f});
    tl.to('#d-s10',{{keyframes:[{{scale:1.15,duration:0.2,ease:'power2.out'}},{{scale:1,duration:0.3,ease:'power2.in'}}]}},{t16 + 0.6:.2f});
    tl.to('.d-slot.top',{{borderColor:'#FF5A1F',backgroundColor:'rgba(255,90,31,0.2)',duration:0.3,stagger:0.06}},{t_tam - 0.1:.2f});
    tl.fromTo('#d-line',{{autoAlpha:0,y:16}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},{t_chi:.2f});
    tl.fromTo('#d-gap',{{autoAlpha:0}},{{autoAlpha:1,duration:0.4}},{t_tam + 1.0:.2f});
""")
sfx += [('whoosh-short.mp3', FS[3] - 0.1, 0.5, 0.3), ('impact-bass-1.mp3', FS[3] + 0.6, 0.6, 0.3), ('pop.mp3', FS[3] + t11, 0.4, 0.3)]

# ---------------- 05 CONTEXT (Japan map: 3 Japanese clubs met in this stage) ----------------
d = FD[4]
t_day = find(5, 'Đây')
t_gam = find(5, 'Gamba')
t14 = find(5, '1-4')
t_con = find(5, 'Còn')
t2011 = find(5, '2011')
t_dung = find(5, 'đứng')
t_vis_ctx = round(t_day + 1.2, 2)
MAPB = (40, 330, 1000)   # left, top, size of map box in frame px
osaka = jp_xy(MAPB, 470, 655)
kobe = jp_xy(MAPB, 440, 668)
kash = jp_xy(MAPB, 690, 552)
frames['05-context'] = frame('05-context', GEO_CSS + """
.c-map { position:absolute; left:40px; top:330px; width:1000px; height:1000px; opacity:0; }
.c-lab { position:absolute; padding:12px 18px; border-radius:12px; background:rgba(11,14,20,0.9); border:2px solid; white-space:nowrap; opacity:0; }
.c-lab .cl { font-weight:700; font-size:26px; color:#fff; }
.c-lab .sc { font-weight:900; font-size:46px; line-height:1.05; }
.c-lab .rs { font-weight:600; font-size:20px; letter-spacing:0.12em; text-transform:uppercase; }
.c-lab.l { border-color:#FF4438; } .c-lab.l .sc, .c-lab.l .rs { color:#FF4438; }
.c-lab.w { border-color:#FF5A1F; } .c-lab.w .sc, .c-lab.w .rs { color:#FF5A1F; }
.c-ln { position:absolute; height:2px; background:rgba(255,255,255,0.5); transform-origin:0 50%; transform:scaleX(0); }
.c-head { position:absolute; left:64px; top:380px; font-weight:900; font-size:54px; line-height:1.16; color:#fff; opacity:0; }
.c-head b { color:#FF5A1F; }
.c-jp { position:absolute; left:150px; top:640px; font-weight:800; font-size:26px; letter-spacing:0.3em; color:rgba(255,90,31,0.7); opacity:0; }
.c-card { position:absolute; left:64px; right:64px; top:1290px; display:flex; align-items:center; gap:28px; padding:26px 32px; border-radius:18px; background:#121724; border:2px solid rgba(255,90,31,0.7); box-shadow:0 0 40px rgba(255,90,31,0.14); opacity:0; }
.c-card .cup { width:64px; height:64px; flex:none; position:relative; }
.c-card .cup::before { content:""; position:absolute; left:8px; top:0; width:48px; height:38px; border-radius:0 0 24px 24px; background:#FF5A1F; }
.c-card .cup::after { content:""; position:absolute; left:20px; top:42px; width:24px; height:22px; background:#FF5A1F; clip-path:polygon(35% 0,65% 0,65% 50%,100% 100%,0 100%,35% 50%); }
.c-card .t1 { font-weight:800; font-size:34px; color:#fff; } .c-card .t1 b { color:#FF5A1F; }
.c-card .t2 { margin-top:6px; font-weight:600; font-size:28px; color:rgba(255,255,255,0.75); } .c-card .t2 b { color:#FF5A1F; }
""", f"""
    <div id="content">
    <div class="kick" id="c-k"><span class="bar"></span>3 lần gặp CLB Nhật Bản</div>
    {japan_svg('c-map', 0.08, 0.7)}
    <div class="c-jp" id="c-jp">NHẬT BẢN</div>
    <div class="c-head" id="c-head">Lần thứ hai làm khách<br>tại <b>Nhật Bản</b> ở vòng này</div>
    <div class="pin" id="c-p-kobe" style="left:{kobe[0]:.0f}px;top:{kobe[1]:.0f}px;"></div>
    <div class="pin red" id="c-p-osaka" style="left:{osaka[0]:.0f}px;top:{osaka[1]:.0f}px;"></div>
    <div class="pin red" id="c-p-kash" style="left:{kash[0]:.0f}px;top:{kash[1]:.0f}px;"></div>
    <div class="c-lab l" id="c-l-osaka" style="left:520px;top:1010px;"><div class="rs">Lượt 1 · sân khách</div><div class="cl">Gamba Osaka</div><div class="sc">Thua 1–4</div></div>
    <div class="c-lab w" id="c-l-kobe" style="left:64px;top:1010px;"><div class="rs">Một tuần trước</div><div class="cl">Vissel Kobe</div><div class="sc">Thắng 3–1</div></div>
    <div class="c-lab l" id="c-l-kash" style="left:640px;top:690px;"><div class="rs">Lượt 6 · sân khách</div><div class="cl">Kashiwa Reysol</div><div class="sc">Thua 0–5</div></div>
    <div class="c-card" id="c-card"><div class="cup"></div><div><div class="t1">Kashiwa Reysol: <b>vô địch Nhật Bản 2011</b></div><div class="t2">Đang đứng <b>thứ 2</b> J-League mùa này</div></div></div>
    </div>
""", f"""
    tl.fromTo('#c-k',{{autoAlpha:0,x:-16}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},0.02);
    tl.fromTo('.c-map',{{autoAlpha:0,scale:0.94}},{{autoAlpha:1,scale:1,duration:0.8,ease:'power2.out'}},0.1);
    tl.fromTo('#c-jp',{{autoAlpha:0}},{{autoAlpha:1,duration:0.5}},0.5);
    tl.fromTo('#c-head',{{autoAlpha:0,y:20}},{{autoAlpha:1,y:0,duration:0.5,ease:'power3.out'}},0.15);
    tl.fromTo('#c-p-kobe',{{autoAlpha:0,y:-60}},{{autoAlpha:1,y:0,duration:0.5,ease:'bounce.out'}},{t_vis_ctx:.2f});
    tl.fromTo('#c-l-kobe',{{autoAlpha:0,x:-30}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},{t_vis_ctx + 0.2:.2f});
    tl.fromTo('#c-p-osaka',{{autoAlpha:0,y:-60}},{{autoAlpha:1,y:0,duration:0.5,ease:'bounce.out'}},{t_gam - 0.2:.2f});
    tl.fromTo('#c-l-osaka',{{autoAlpha:0,y:30}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},{t_gam:.2f});
    tl.fromTo('#c-p-kash',{{autoAlpha:0,y:-60}},{{autoAlpha:1,y:0,duration:0.5,ease:'bounce.out'}},{t_con - 0.1:.2f});
    tl.fromTo('#c-l-kash',{{autoAlpha:0,x:30}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},{t_con + 0.1:.2f});
    tl.fromTo('#c-card',{{autoAlpha:0,y:30}},{{autoAlpha:1,y:0,duration:0.5,ease:'power3.out'}},{t2011 - 0.6:.2f});
    tl.to('#c-l-osaka',{{keyframes:[{{scale:1.06,duration:0.18}},{{scale:1,duration:0.25}}]}},{t14:.2f});
""")
sfx += [('whoosh-short.mp3', FS[4] - 0.1, 0.5, 0.3), ('pop.mp3', FS[4] + t_gam - 0.2, 0.4, 0.3), ('pop.mp3', FS[4] + t_con - 0.1, 0.4, 0.3)]

# ---------------- 06 IMPACT (regional map: 2 remaining matches + December run) ----------------
d = FD[5]
t_bei = find(6, 'Beijing')
t_joh = find(6, 'Johor')
t_thang2 = find(6, 'tháng')
t_truoc = find(6, 'Trước')
t_vl = find(6, 'V-League')
t_cup = find(6, 'Cup')


def geo(lon, lat):
    return 64 + (lon - 98) / 44 * 952, 380 + (44 - lat) / 44 * 470


HN, BJ, JB, KS = geo(105.8, 21.0), geo(116.4, 39.9), geo(103.8, 1.5), geo(139.97, 35.86)
grid = "".join(f'<line x1="{64 + k * 952 / 8:.0f}" y1="380" x2="{64 + k * 952 / 8:.0f}" y2="850" />' for k in range(9))
grid += "".join(f'<line x1="64" y1="{380 + k * 470 / 4:.0f}" x2="1016" y2="{380 + k * 470 / 4:.0f}" />' for k in range(5))
DEC = [('6/12', 'Ninh Bình', 'v'), ('10/12', 'Svay Rieng', 'c'), ('13/12', 'HAGL', 'v'), ('17/12', 'Hải Phòng', 'v'), ('21/12', 'Đà Nẵng', 'v'), ('25/12', 'Bắc Ninh', 'v')]
dec_html = "".join(f'<div class="i-dc{" cup" if t == "c" else ""}" id="i-dc{k}"><span class="dt">{dt}</span><span class="op">{op}</span><span class="cp">{"Cup CLB ĐNÁ" if t == "c" else "V-League"}</span></div>' for k, (dt, op, t) in enumerate(DEC))
frames['06-impact'] = frame('06-impact', GEO_CSS + f"""
.i-grid {{ position:absolute; left:0; top:0; width:1080px; height:1920px; opacity:0; }}
.i-grid line {{ stroke:rgba(255,255,255,0.07); stroke-width:2; }}
.i-arc {{ fill:none; stroke:#FF5A1F; stroke-width:4; stroke-dasharray:10 10; opacity:0; }}
.i-ctry {{ position:absolute; font-weight:800; font-size:22px; letter-spacing:0.28em; color:rgba(255,255,255,0.35); opacity:0; white-space:nowrap; }}
.i-city {{ position:absolute; font-weight:700; font-size:24px; color:#fff; white-space:nowrap; opacity:0; }}
.i-cards {{ position:absolute; left:64px; right:64px; top:900px; display:flex; gap:24px; }}
.i-card {{ flex:1; padding:22px 24px; border-radius:18px; background:rgba(18,23,36,0.94); border:2px solid rgba(255,90,31,0.75); box-shadow:0 0 40px rgba(255,90,31,0.14); opacity:0; }}
.i-card .tag {{ display:inline-flex; align-items:center; gap:10px; font-weight:700; font-size:22px; letter-spacing:0.12em; text-transform:uppercase; color:#FF5A1F; }}
.i-card .tag .mini {{ position:relative; width:20px; height:24px; }}
.i-card .tag .mini::before {{ content:""; position:absolute; left:1px; top:0; width:18px; height:18px; border-radius:50% 50% 50% 0; background:#FF5A1F; transform:rotate(-45deg); }}
.i-card .nm {{ margin-top:12px; font-weight:900; font-size:38px; line-height:1.1; color:#fff; }}
.i-card .ct {{ margin-top:8px; font-weight:600; font-size:26px; color:rgba(255,255,255,0.7); }}
.i-when {{ position:absolute; left:64px; right:64px; top:1150px; text-align:center; font-weight:800; font-size:34px; color:#fff; opacity:0; }}
.i-when b {{ color:#FF5A1F; }}
.i-dec {{ position:absolute; left:64px; right:64px; top:1220px; display:grid; grid-template-columns:repeat(3, 1fr); gap:14px; }}
.i-dch {{ position:absolute; left:64px; top:1214px; }}
.i-dc {{ padding:12px 16px; border-radius:12px; background:#121724; border:1.5px solid rgba(255,255,255,0.14); display:flex; flex-direction:column; gap:2px; opacity:0; }}
.i-dc .dt {{ font-weight:900; font-size:30px; color:#FF5A1F; }}
.i-dc .op {{ font-weight:700; font-size:26px; color:#fff; }}
.i-dc .cp {{ font-weight:600; font-size:18px; letter-spacing:0.08em; text-transform:uppercase; color:rgba(255,255,255,0.55); }}
.i-dc.cup {{ border-color:rgba(255,90,31,0.75); }}
""", f"""
    <div id="content">
    <svg class="i-grid" id="i-grid" viewBox="0 0 1080 1920">{grid}
      <path class="i-arc" id="i-arc1" d="M{BJ[0]:.0f},{BJ[1]:.0f} Q{(BJ[0] + HN[0]) / 2 + 120:.0f},{(BJ[1] + HN[1]) / 2:.0f} {HN[0]:.0f},{HN[1]:.0f}"/>
      <path class="i-arc" id="i-arc2" d="M{HN[0]:.0f},{HN[1]:.0f} Q{(HN[0] + JB[0]) / 2 + 140:.0f},{(HN[1] + JB[1]) / 2:.0f} {JB[0]:.0f},{JB[1]:.0f}"/>
    </svg>
    <div class="kick" id="i-k"><span class="bar"></span>Chặng còn lại</div>
    <div class="i-ctry" id="i-c1" style="left:{BJ[0] - 40:.0f}px;top:{BJ[1] + 80:.0f}px;">TRUNG QUỐC</div>
    <div class="i-ctry" id="i-c2" style="left:{HN[0] + 40:.0f}px;top:{HN[1] + 30:.0f}px;">VIỆT NAM</div>
    <div class="i-ctry" id="i-c3" style="left:{JB[0] + 150:.0f}px;top:{JB[1] - 10:.0f}px;">MALAYSIA</div>
    <div class="i-ctry" id="i-c4" style="left:{KS[0] - 190:.0f}px;top:{KS[1] + 30:.0f}px;">NHẬT BẢN</div>
    <div class="pdot" id="i-hn" style="left:{HN[0]:.0f}px;top:{HN[1]:.0f}px;"></div>
    <div class="i-city" id="i-hnl" style="left:{HN[0] - 130:.0f}px;top:{HN[1] - 16:.0f}px;">Hà Nội</div>
    <div class="pin" id="i-bj" style="left:{BJ[0]:.0f}px;top:{BJ[1]:.0f}px;"></div>
    <div class="i-city" id="i-bjl" style="left:{BJ[0] + 36:.0f}px;top:{BJ[1] - 40:.0f}px;">Bắc Kinh</div>
    <div class="pin" id="i-jb" style="left:{JB[0]:.0f}px;top:{JB[1]:.0f}px;"></div>
    <div class="i-city" id="i-jbl" style="left:{JB[0] + 36:.0f}px;top:{JB[1] - 40:.0f}px;">Johor</div>
    <div class="pin dim" id="i-ks" style="left:{KS[0]:.0f}px;top:{KS[1]:.0f}px;"></div>
    <div class="i-cards">
      <div class="i-card" id="i-cd1"><div class="tag"><span class="mini"></span>Sân nhà</div><div class="nm">Beijing Guoan</div><div class="ct">Trung Quốc</div></div>
      <div class="i-card" id="i-cd2"><div class="tag"><span class="mini"></span>Sân khách</div><div class="nm">Johor Darul Ta'zim</div><div class="ct">Malaysia</div></div>
    </div>
    <div class="i-when" id="i-when">Cả 2 trận diễn ra vào <b>tháng 2/2027</b></div>
    <div class="i-dec">{dec_html}</div>
    </div>
    <div class="cutflash" id="cutflash"></div>
""", f"""
    tl.fromTo('#i-grid',{{autoAlpha:0}},{{autoAlpha:1,duration:0.8}},0);
    tl.fromTo('#i-k',{{autoAlpha:0,x:-16}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},0.02);
    tl.fromTo('.i-ctry',{{autoAlpha:0}},{{autoAlpha:1,duration:0.5,stagger:0.1}},0.2);
    tl.fromTo('#i-hn',{{autoAlpha:0,scale:0}},{{autoAlpha:1,scale:1,duration:0.4,ease:'back.out(2)'}},0.3);
    tl.fromTo('#i-hnl',{{autoAlpha:0}},{{autoAlpha:1,duration:0.4}},0.4);
    tl.fromTo('#i-ks',{{autoAlpha:0,y:-40}},{{autoAlpha:0.8,y:0,duration:0.4,ease:'bounce.out'}},0.5);
    tl.fromTo('#i-bj',{{autoAlpha:0,y:-60}},{{autoAlpha:1,y:0,duration:0.5,ease:'bounce.out'}},{t_bei - 0.2:.2f});
    tl.fromTo('#i-bjl',{{autoAlpha:0}},{{autoAlpha:1,duration:0.3}},{t_bei:.2f});
    tl.fromTo('#i-arc1',{{autoAlpha:0}},{{autoAlpha:1,duration:0.5}},{t_bei + 0.2:.2f});
    tl.fromTo('#i-cd1',{{autoAlpha:0,x:-80}},{{autoAlpha:1,x:0,duration:0.5,ease:'power3.out'}},{t_bei:.2f});
    tl.fromTo('#i-jb',{{autoAlpha:0,y:-60}},{{autoAlpha:1,y:0,duration:0.5,ease:'bounce.out'}},{t_joh - 0.2:.2f});
    tl.fromTo('#i-jbl',{{autoAlpha:0}},{{autoAlpha:1,duration:0.3}},{t_joh:.2f});
    tl.fromTo('#i-arc2',{{autoAlpha:0}},{{autoAlpha:1,duration:0.5}},{t_joh + 0.2:.2f});
    tl.fromTo('#i-cd2',{{autoAlpha:0,x:80}},{{autoAlpha:1,x:0,duration:0.5,ease:'power3.out'}},{t_joh:.2f});
    tl.fromTo('#i-when',{{autoAlpha:0,y:16}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},{t_thang2 - 0.1:.2f});
    tl.fromTo('.i-dc',{{autoAlpha:0,y:24}},{{autoAlpha:1,y:0,duration:0.32,stagger:0.18,ease:'back.out(1.6)'}},{t_truoc + 0.3:.2f});
    tl.to('#i-dc1',{{keyframes:[{{scale:1.07,duration:0.18}},{{scale:1,duration:0.25}}]}},{t_cup:.2f});
{smash(t_truoc - 0.1)}
""")
sfx += [('whoosh-short.mp3', FS[5] - 0.1, 0.5, 0.3), ('pop.mp3', FS[5] + t_bei - 0.2, 0.4, 0.3), ('pop.mp3', FS[5] + t_joh - 0.2, 0.4, 0.3), ('click-soft.mp3', FS[5] + t_truoc - 0.1, 0.3, 0.4)]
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
      <div class="t-ctx" id="t-ctx"><span class="rc"></span>Kashiwa Reysol 5–0 CAHN · 1/12</div>
      <div class="t-head">
        <div class="ln"><span id="t-h1">Thua 0–5 tại Nhật Bản:</span></div>
        <div class="ln"><span id="t-h2" class="o">tai nạn vì thẻ đỏ</span></div>
        <div class="ln"><span id="t-h3">hay <span class="r">khoảng cách thật</span>?</span></div>
      </div>
      <div class="t-opts">
        <div class="t-opt up" id="t-o1"><div class="emo"></div><div class="lab">Tai nạn sau tấm thẻ đỏ</div></div>
        <div class="t-vs" id="t-vs">VS</div>
        <div class="t-opt down" id="t-o2"><div class="emo"></div><div class="lab">Khoảng cách thật với Nhật Bản</div></div>
      </div>
      <div class="t-cta" id="t-cta"><span class="ico"></span><span>Bình luận quan điểm của bạn</span></div>
    </div>
    <div class="t-sign" id="t-sign"><img class="m" src="public/logo.png" alt=""><span class="w">Tin Tức Số</span></div>
""", f"""
    tl.fromTo('#t-kicker',{{autoAlpha:0,y:-12}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0);
    tl.fromTo('#t-ctx',{{autoAlpha:0,y:-10}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0.15);
    tl.fromTo('#t-h1',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},0.3);
    tl.fromTo('#t-h2',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},{find(7, 'tai') - 0.1:.2f});
    tl.fromTo('#t-o1',{{autoAlpha:0,y:28,scale:0.92}},{{autoAlpha:1,y:0,scale:1,duration:0.42,ease:'back.out(1.5)'}},{find(7, 'nạn') - 0.05:.2f});
    tl.fromTo('#t-h3',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},{find(7, 'hay') - 0.05:.2f});
    tl.fromTo('#t-vs',{{autoAlpha:0,scale:0.5}},{{autoAlpha:1,scale:1,duration:0.3,ease:'back.out(2)'}},{find(7, 'hay'):.2f});
    tl.fromTo('#t-o2',{{autoAlpha:0,y:28,scale:0.92}},{{autoAlpha:1,y:0,scale:1,duration:0.42,ease:'back.out(1.5)'}},{find(7, 'khoảng') - 0.05:.2f});
    tl.fromTo('#t-cta',{{autoAlpha:0,y:22}},{{autoAlpha:1,y:0,duration:0.44,ease:'power3.out'}},{t_hay - 0.1:.2f});
    tl.to('#t-cta',{{keyframes:[{{scale:1.04,duration:0.45,ease:'sine.inOut'}},{{scale:1,duration:0.45,ease:'sine.inOut'}},{{scale:1.04,duration:0.45,ease:'sine.inOut'}},{{scale:1,duration:0.45,ease:'sine.inOut'}}]}},{t_hay + 0.4:.2f});
    tl.fromTo('#t-sign',{{autoAlpha:0}},{{autoAlpha:1,duration:0.4}},{t_hay + 0.2:.2f});
""")
sfx += [('whoosh-short.mp3', FS[6] - 0.1, 0.5, 0.3), ('chime.mp3', FS[6] + t_hay, 1.0, 0.3)]

# ---------------- captions (karaoke) ----------------
FIX = {'Manopul': 'Mano', 'KIng': 'Polking', 'Cup': 'Cúp'}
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
            raw = w['text']
            core = raw.rstrip('.,?:')
            t = FIX.get(core, core) + raw[len(core):]
            spans.append(f'<span class="w" id="w{cid}_{wi}">{html.escape(t)}</span>')
            wjs.append(f"tl.to('#w{cid}_{wi}',{{color:'#FF5A1F',duration:0.1,ease:'none'}},{base + w['start']:.2f});")
        caps_html.append(f'<div class="cap" id="cap{cid}">{" ".join(spans)}</div>')
        caps_js.append(f"tl.set('#cap{cid}',{{autoAlpha:1}},{st:.2f});tl.set('#cap{cid}',{{autoAlpha:0}},{en:.2f});")
        caps_js += wjs
        cid += 1


# ---------------- stars (seeded PRNG, deterministic) ----------------
def mulberry32(seed):
    def r():
        nonlocal seed
        seed = (seed + 0x6D2B79F5) & 0xFFFFFFFF
        t = seed
        t = ((t ^ (t >> 15)) * (1 | t)) & 0xFFFFFFFF
        t = (t + (((t ^ (t >> 7)) * (61 | t)) & 0xFFFFFFFF) ^ t) & 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296
    return r


rnd = mulberry32(20261201)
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
