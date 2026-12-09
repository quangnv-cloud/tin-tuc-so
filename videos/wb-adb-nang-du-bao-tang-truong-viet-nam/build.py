#!/usr/bin/env python3
"""Build index.html + 7 frames for wb-adb-nang-du-bao-tang-truong-viet-nam (style 2-chip-and-leaderboard).
Timing = real Vbee voice durations (ffprobe) + ElevenLabs STT word timestamps."""
import json, subprocess, html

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
PADS = [PAD] * 6 + [1.2]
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
.num { position:absolute; left:26px; top:20px; font-weight:800; font-size:24px; letter-spacing:0.1em; color:rgba(255,90,31,0.9); }
.lab { font-weight:700; font-size:26px; letter-spacing:0.16em; text-transform:uppercase; color:rgba(255,255,255,0.6); }
.o { color:#FF5A1F; } .r { color:#FF4438; }
.ln { overflow:hidden; } .ln > span { display:block; }
"""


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


def smash(T):
    return f"""    tl.fromTo('#cutflash',{{opacity:0}},{{opacity:0.55,duration:0.05,ease:'none'}},{T:.2f});
    tl.to('#cutflash',{{opacity:0,duration:0.16,ease:'power1.in'}},{T + 0.06:.2f});
    tl.fromTo('#content',{{scale:1}},{{scale:0.986,duration:0.06,ease:'power1.out'}},{T:.2f});
    tl.to('#content',{{scale:1,duration:0.14,ease:'power2.out'}},{T + 0.08:.2f});
"""


def wipe(sel, t, d=0.55):
    return f"    tl.fromTo('{sel}',{{yPercent:118}},{{yPercent:0,duration:{d},ease:'power4.out'}},{max(0.05, t):.2f});\n"


def fade(sel, t, d=0.4, x=0, y=16):
    return f"    tl.fromTo('{sel}',{{autoAlpha:0,x:{x},y:{y}}},{{autoAlpha:1,x:0,y:0,duration:{d},ease:'power2.out'}},{max(0.05, t):.2f});\n"


def slide(sel, t, d=0.5, y=60):
    """card slides up with mask-like ease"""
    return f"    tl.fromTo('{sel}',{{autoAlpha:0,y:{y},scale:0.97}},{{autoAlpha:1,y:0,scale:1,duration:{d},ease:'power3.out'}},{max(0.05, t):.2f});\n"


def count(sel, start, end, t, d, fmt="v"):
    return (f"    (function(){{var o={{v:{start}}};var el=document.querySelector('{sel}');"
            f"tl.to(o,{{v:{end},duration:{d},ease:'power2.out',onUpdate:function(){{var v=o.v;el.textContent={fmt};}}}},{t:.2f});}})();\n")


frames = {}
sfx = []
CREDIT = '<div class="credit">Ảnh: VnExpress</div>'

# ---------------- 01 HOOK (fixed brand layout + Bot Bán Hàng masthead) ----------------
d = FD[0]
frames['01-hook'] = frame('01-hook', """
.hk-photo { position:absolute; left:0; right:0; top:0; height:860px; overflow:hidden; background:#05070c; }
.hk-photo img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:62% 40%; }
.hk-scrim { position:absolute; inset:0; background:linear-gradient(180deg, rgba(11,14,20,0.30) 0%, rgba(11,14,20,0.05) 35%, rgba(11,14,20,0.99) 100%); }
.hk-panel { position:absolute; left:0; right:0; top:740px; padding:30px 60px 0; display:flex; flex-direction:column; align-items:flex-start; }
.hk-masthead { display:flex; align-items:center; gap:13px; margin-bottom:30px; opacity:0; }
.hk-logo { width:56px; height:56px; flex:none; } .hk-logo img { display:block; width:100%; height:100%; }
.hk-mw { font-weight:800; font-size:32px; color:#fff; }
.hk-sep { width:2px; height:34px; background:rgba(255,255,255,0.35); margin:0 6px; flex:none; }
.hk-bbh { width:48px; height:52px; flex:none; } .hk-bbh img { display:block; width:100%; height:100%; }
.hk-bbw { font-weight:700; font-size:26px; color:rgba(255,255,255,0.92); }
.hk-badge { display:inline-flex; align-items:center; gap:10px; padding:11px 19px; border-radius:9px; border:1.5px solid rgba(255,90,31,0.85); background:rgba(255,90,31,0.12); margin-bottom:28px; opacity:0; }
.hk-badge .d { width:8px; height:8px; border-radius:50%; background:#FF5A1F; flex:none; }
.hk-badge span { font-weight:500; font-size:24px; letter-spacing:0.03em; color:#fff; white-space:nowrap; }
.hk-name-wrap { overflow:hidden; padding-bottom:4px; }
.hk-name { font-weight:900; font-size:70px; line-height:1.22; letter-spacing:-0.02em; color:#fff; white-space:nowrap; }
.hk-name.big { font-size:170px; line-height:1.1; color:#FF5A1F; }
.hk-sub { margin-top:8px; font-weight:700; font-size:36px; line-height:1.3; color:rgba(255,255,255,0.92); opacity:0; }
.hk-sub b { color:#FF5A1F; font-weight:800; }
.hk-tags { display:flex; flex-direction:column; gap:30px; margin-top:54px; }
.hk-tag { font-weight:800; font-size:44px; line-height:1.1; color:#FF5A1F; opacity:0; white-space:nowrap; }
.hk-tag.warn { color:#FF6B4A; }
.hk-tag .dot { display:inline-block; width:14px; height:14px; border-radius:50%; background:currentColor; margin:0 16px 8px 0; vertical-align:middle; }
""", """
    <div class="hk-photo"><img src="assets/img/article-hero.jpg" alt=""><div class="hk-scrim"></div><div class="credit" style="top:110px;bottom:auto;right:24px;">Ảnh: VnExpress</div></div>
    <div class="hk-panel">
      <div class="hk-masthead"><div class="hk-logo"><img src="public/logo.png" alt=""></div><div class="hk-mw">Tin Tức Số</div><div class="hk-sep"></div><div class="hk-bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></div><div class="hk-bbw">Bot Bán Hàng</div></div>
      <div class="hk-badge"><span class="d"></span><span>Nguồn: VnExpress · 9/12/2026</span></div>
      <div class="hk-name-wrap"><div class="hk-name" id="hk-n1">Dự báo GDP Việt Nam</div></div>
      <div class="hk-name-wrap"><div class="hk-name big" id="hk-n2">9–9,2%</div></div>
      <div class="hk-sub" id="hk-sub"><b>WB &amp; ADB</b> đồng loạt nâng · năm 2026</div>
      <div class="hk-tags">
        <div class="hk-tag" id="hk-t1"><span class="dot"></span>Cao nhất 3 thập kỷ</div>
        <div class="hk-tag warn" id="hk-t2"><span class="dot"></span>Lo tăng trưởng quá nóng</div>
      </div>
    </div>
""", f"""
    tl.fromTo('.hk-photo',{{autoAlpha:0,scale:1.1}},{{autoAlpha:1,scale:1,duration:0.9,ease:'power2.out'}},0);
    tl.fromTo('.hk-panel',{{autoAlpha:0,y:48}},{{autoAlpha:1,y:0,duration:0.55,ease:'power3.out'}},0.05);
    tl.fromTo('.hk-masthead',{{autoAlpha:0,y:14}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0.2);
    tl.fromTo('.hk-badge',{{autoAlpha:0,scale:0.9}},{{autoAlpha:1,scale:1,duration:0.36,ease:'back.out(1.7)'}},0.4);
    tl.fromTo('#hk-n1',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},0.55);
    tl.fromTo('#hk-n2',{{yPercent:118}},{{yPercent:0,duration:0.6,ease:'power4.out'}},0.95);
    tl.fromTo('#hk-sub',{{autoAlpha:0,y:16}},{{autoAlpha:1,y:0,duration:0.45,ease:'power2.out'}},1.4);
    tl.fromTo('#hk-t1',{{autoAlpha:0,x:-18}},{{autoAlpha:1,x:0,duration:0.36,ease:'power2.out'}},1.9);
    tl.fromTo('#hk-t2',{{autoAlpha:0,x:-18}},{{autoAlpha:1,x:0,duration:0.36,ease:'power2.out'}},2.2);
    tl.to('.hk-photo img',{{scale:1.07,duration:{d},ease:'none'}},0);
""")
sfx += [('impact-bass-1.mp3', 0.95, 0.6, 0.35), ('pop.mp3', 1.9, 0.4, 0.3)]

# ---------------- 02 WHAT HAPPENED (image + panel + 2 orange-bordered chips) ----------------
d = FD[1]
t_hai = find(2, 'hai'); t_sang = find(2, 'sáng'); t_dan = find(2, 'dẫn')
frames['02-what'] = frame('02-what', """
.w-img { left:60px; right:60px; top:290px; height:520px; }
.w-panel { left:60px; right:60px; top:850px; height:620px; padding:46px 50px 0; }
.w-k { display:flex; align-items:center; gap:12px; margin-bottom:28px; font-weight:700; font-size:26px; letter-spacing:0.22em; text-transform:uppercase; color:#FF5A1F; }
.w-k .bar { width:36px; height:4px; border-radius:2px; background:#FF5A1F; }
.w-head { font-weight:900; font-size:60px; line-height:1.14; color:#fff; }
.w-chips { display:flex; gap:18px; margin-top:40px; }
.w-chip { flex:1; padding:22px 24px; border-radius:16px; border:2.5px solid #FF5A1F; background:rgba(255,90,31,0.08); opacity:0; }
.w-chip .k { font-weight:700; font-size:21px; letter-spacing:0.14em; text-transform:uppercase; color:rgba(255,255,255,0.6); }
.w-chip .v { margin-top:8px; font-weight:900; font-size:44px; line-height:1.1; color:#FF5A1F; white-space:nowrap; }
.w-chip .s { margin-top:4px; font-weight:600; font-size:24px; color:rgba(255,255,255,0.85); }
""", f"""
    <div class="imgcard w-img" id="w-img"><img src="assets/img/article-hero.jpg" alt="" style="object-position:60% 35%">{CREDIT}</div>
    <div class="card w-panel" id="w-panel">
      <div class="w-k"><span class="bar"></span>Chuyện gì xảy ra</div>
      <div class="w-head">
        <div class="ln"><span id="w-h1">2 báo cáo tháng 12</span></div>
        <div class="ln"><span id="w-h2">cùng <span class="o">nâng dự báo</span></span></div>
        <div class="ln"><span id="w-h3">tăng trưởng Việt Nam</span></div>
      </div>
      <div class="w-chips">
        <div class="w-chip" id="w-c1"><div class="k">Công bố</div><div class="v">Sáng 9/12</div><div class="s">WB · ADB cùng ngày</div></div>
        <div class="w-chip" id="w-c2"><div class="k">Vị trí</div><div class="v">Số 1</div><div class="s">Đông Nam Á năm nay</div></div>
      </div>
    </div>
""", f"""
    tl.fromTo('#w-img',{{autoAlpha:0,y:-30,scale:1.04}},{{autoAlpha:1,y:0,scale:1,duration:0.7,ease:'power3.out'}},0.05);
    tl.to('#w-img img',{{scale:1.08,duration:{d},ease:'none'}},0);
{slide('#w-panel', 0.3)}{wipe('#w-h1', t_hai - 0.2)}{wipe('#w-h2', t_hai + 0.4)}{wipe('#w-h3', t_hai + 0.8)}{slide('#w-c1', t_sang - 0.15, y=30)}{slide('#w-c2', t_dan - 0.15, y=30)}""")
sfx += [('whoosh-short.mp3', FS[1] - 0.1, 0.5, 0.25), ('pop.mp3', FS[1] + t_sang - 0.15, 0.4, 0.3), ('pop.mp3', FS[1] + t_dan - 0.15, 0.4, 0.28)]

# ---------------- 03 KEY FACTS (giant watermark number + 3 stacked facts) ----------------
d = FD[2]
t_wb = find(3, '9,2%'); t_tu = find(3, 'từ'); t_adb = find(3, 'Ngân', 1); t_9 = find(3, '9%'); t_12 = find(3, '1,2')
frames['03-facts'] = frame('03-facts', """
.f-wm { position:absolute; left:-20px; right:-20px; top:380px; text-align:center; font-weight:900; font-size:440px; line-height:1; letter-spacing:-0.05em; color:rgba(255,90,31,0.07); white-space:nowrap; opacity:0; }
.f-head { position:absolute; left:60px; right:60px; top:360px; font-weight:900; font-size:58px; line-height:1.14; color:#fff; }
.f-c { left:60px; right:60px; height:300px; padding:34px 44px 0 44px; }
.f-org { display:flex; align-items:center; gap:14px; font-weight:800; font-size:30px; color:#fff; }
.f-org .tg { padding:5px 12px; border-radius:8px; border:2px solid #FF5A1F; font-weight:800; font-size:22px; letter-spacing:0.08em; color:#FF5A1F; }
.f-row { display:flex; align-items:flex-end; gap:22px; margin-top:22px; }
.f-old { font-weight:800; font-size:56px; line-height:1; color:rgba(255,255,255,0.45); text-decoration:line-through; text-decoration-color:rgba(255,68,56,0.8); text-decoration-thickness:4px; white-space:nowrap; opacity:0; }
.f-arr { width:60px; height:6px; margin-bottom:24px; background:#FF5A1F; position:relative; transform-origin:0 50%; }
.f-arr::after { content:""; position:absolute; right:-4px; top:-9px; border-left:18px solid #FF5A1F; border-top:12px solid transparent; border-bottom:12px solid transparent; }
.f-new { font-weight:900; font-size:104px; line-height:0.9; color:#FF5A1F; white-space:nowrap; opacity:0; }
.f-note { margin-top:20px; font-weight:600; font-size:27px; color:rgba(255,255,255,0.75); }
.f-note b { color:#fff; font-weight:800; }
.f-chip { left:60px; right:60px; top:1330px; height:130px; padding:0 40px; display:flex; align-items:center; gap:22px; border:2.5px solid #FF5A1F; background:rgba(255,90,31,0.08); }
.f-chip .v { font-weight:900; font-size:58px; color:#FF5A1F; white-space:nowrap; }
.f-chip .s { font-weight:600; font-size:27px; line-height:1.25; color:rgba(255,255,255,0.88); }
""", """
    <div class="f-wm" id="f-wm" data-layout-allow-occlusion><svg width="100%" height="460" aria-hidden="true"><text x="50%" y="377" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="440" letter-spacing="-12" fill="#FF5A1F" fill-opacity="0.07">9,2%</text></svg></div>
    <div class="f-head"><div class="ln"><span id="f-h1">Dự báo GDP 2026 <span class="o">cũ → mới</span></span></div></div>
    <div class="card f-c" id="f1" style="top:530px"><div class="f-org"><span class="tg">WB</span>Ngân hàng Thế giới</div>
      <div class="f-row"><div class="f-old" id="f1o">7,4%</div><div class="f-arr" id="f1a"></div><div class="f-new" id="f1n">9,2%</div></div>
      <div class="f-note">Dự báo tháng 10 → <b>cập nhật tháng 12</b></div></div>
    <div class="card f-c" id="f2" style="top:870px"><div class="f-org"><span class="tg">ADB</span>Ngân hàng Phát triển châu Á</div>
      <div class="f-row"><div class="f-old" id="f2o">7,8%</div><div class="f-arr" id="f2a"></div><div class="f-new" id="f2n">9%</div></div>
      <div class="f-note">Cao hơn <b>1,2 điểm %</b> so với dự báo tháng 9</div></div>
    <div class="card f-chip" id="f3"><div class="v">≥ 9%</div><div class="s">Mức hầu hết định chế tài chính<br>quốc tế lớn dự báo cho năm nay</div></div>
""", fade('#f-wm', 0.05, y=0, d=0.8) + wipe('#f-h1', 0.1)
   + slide('#f1', 0.2) + fade('#f1n', t_wb - 0.15, x=-16, y=0) + fade('#f1o', t_tu - 0.1, x=-16, y=0)
   + f"    tl.fromTo('#f1a',{{scaleX:0}},{{scaleX:1,duration:0.35,ease:'power2.out'}},{t_tu + 0.15:.2f});\n"
   + smash(t_adb - 0.05) + slide('#f2', t_adb - 0.05) + fade('#f2n', t_9 - 0.15, x=-16, y=0) + fade('#f2o', t_12 - 0.15, x=-16, y=0)
   + f"    tl.fromTo('#f2a',{{scaleX:0}},{{scaleX:1,duration:0.35,ease:'power2.out'}},{t_12 + 0.1:.2f});\n"
   + f"    tl.to('#f-wm',{{scale:1.06,duration:{d},ease:'none'}},0);\n"
   + slide('#f3', t_12 + 0.6, y=30))
sfx += [('whoosh-short.mp3', FS[2] - 0.1, 0.5, 0.25), ('pop.mp3', FS[2] + t_wb - 0.15, 0.4, 0.3),
        ('click-soft.mp3', FS[2] + t_adb - 0.05, 0.3, 0.35), ('pop.mp3', FS[2] + t_9 - 0.15, 0.4, 0.3)]

# ---------------- 04 DATA MOMENT (leaderboard 4 rows, subject rows orange) ----------------
d = FD[3]
t_cao = find(4, 'cao'); t_con = find(4, 'còn'); t_manh = find(4, 'mạnh')
rows = [('wb12', 'WB', 'Tháng 12/2026', 9.2, True), ('adb12', 'ADB', 'Tháng 12/2026', 9.0, True),
        ('adb9', 'ADB', 'Tháng 9/2026', 7.8, False), ('wb10', 'WB', 'Tháng 10/2026', 7.4, False)]
lrows, ljs = [], []
for k, (rid, org, when, v, hot) in enumerate(rows):
    pct = v / 10.0 * 100
    lrows.append(f'<div class="l-row{" hot" if hot else ""}" id="l-{rid}"><div class="l-rank">{k + 1}</div>'
                 f'<div class="l-name"><div class="o1">{org}</div><div class="o2">{when}</div></div>'
                 f'<div class="l-track"><div class="l-bar" id="lb-{rid}" style="width:{pct:.0f}%"></div></div>'
                 f'<div class="l-v" id="lv-{rid}">{str(v).replace(".", ",")}%</div></div>')
t_rows = [0.35, 0.7, t_con - 0.1, t_con + 0.25]
for k, (rid, *_rest) in enumerate(rows):
    t = t_rows[k]
    ljs.append(fade(f'#l-{rid}', t, x=-30, y=0, d=0.35))
    ljs.append(f"    tl.fromTo('#lb-{rid}',{{scaleX:0}},{{scaleX:1,duration:0.7,ease:'power2.out'}},{t + 0.1:.2f});\n")
    v = rows[k][3]
    ljs.append(count(f'#lv-{rid}', 0, v, t + 0.1, 0.7, "v.toFixed(1).replace('.',',')+'%'"))
frames['04-data'] = frame('04-data', """
.l-wm { position:absolute; left:0; right:-40px; top:250px; font-weight:900; font-size:380px; line-height:1; color:rgba(255,90,31,0.06); white-space:nowrap; }
.l-lab { position:absolute; left:60px; top:330px; font-weight:700; font-size:26px; letter-spacing:0.2em; text-transform:uppercase; color:#FF5A1F; opacity:0; }
.l-title { position:absolute; left:60px; right:60px; top:380px; font-weight:900; font-size:56px; line-height:1.15; color:#fff; opacity:0; }
.l-board { left:60px; right:60px; top:540px; height:700px; padding:26px 34px 0; }
.l-row { display:flex; align-items:center; gap:22px; height:162px; border-bottom:2px solid rgba(255,255,255,0.07); opacity:0; }
.l-row:last-child { border-bottom:none; }
.l-rank { width:56px; height:56px; flex:none; border-radius:50%; border:2.5px solid rgba(255,255,255,0.3); display:flex; align-items:center; justify-content:center; font-weight:800; font-size:28px; color:rgba(255,255,255,0.7); }
.l-row.hot .l-rank { border-color:#FF5A1F; background:#FF5A1F; color:#0B0E14; }
.l-name { width:200px; flex:none; }
.l-name .o1 { font-weight:900; font-size:40px; color:#fff; }
.l-name .o2 { margin-top:4px; font-weight:600; font-size:22px; color:rgba(255,255,255,0.6); white-space:nowrap; }
.l-track { flex:1; height:40px; border-radius:10px; background:rgba(255,255,255,0.05); position:relative; overflow:hidden; }
.l-bar { position:absolute; left:0; top:0; bottom:0; border-radius:10px; transform-origin:0 50%; background:rgba(255,255,255,0.32); }
.l-row.hot .l-bar { background:linear-gradient(90deg,#FF5A1F,#FF4438); }
.l-v { width:170px; flex:none; text-align:right; font-weight:900; font-size:56px; color:rgba(255,255,255,0.75); white-space:nowrap; }
.l-row.hot .l-v { color:#FF5A1F; }
.l-pills { position:absolute; left:60px; right:60px; top:1290px; display:flex; flex-direction:column; gap:18px; }
.l-pill { display:flex; align-items:center; gap:16px; padding:18px 28px; border-radius:100px; border:2.5px solid #FF5A1F; background:rgba(255,90,31,0.1); font-weight:700; font-size:30px; color:#fff; opacity:0; }
.l-pill .d { width:14px; height:14px; border-radius:50%; background:#FF5A1F; flex:none; }
.l-pill b { color:#FF5A1F; font-weight:900; }
""", f"""
    <div class="l-wm" data-layout-allow-occlusion><svg width="100%" height="400" aria-hidden="true"><text x="98%" y="328" text-anchor="end" font-family="Montserrat" font-weight="900" font-size="380" letter-spacing="-12" fill="#FF5A1F" fill-opacity="0.06">#1</text></svg></div>
    <div class="l-lab" id="l-lab">Bảng xếp hạng dự báo</div>
    <div class="l-title" id="l-title">GDP Việt Nam năm 2026</div>
    <div class="card l-board" id="l-board">{''.join(lrows)}</div>
    <div class="l-pills">
      <div class="l-pill" id="l-p1"><span class="d"></span><span>WB: trên đà <b>cao nhất 3 thập kỷ</b></span></div>
      <div class="l-pill" id="l-p2"><span class="d"></span><span>ADB: mức nâng <b>mạnh nhất ASEAN</b></span></div>
    </div>
""", fade('#l-lab', 0.05, x=-16, y=0) + fade('#l-title', 0.1) + slide('#l-board', 0.2, y=40) + "".join(ljs)
   + slide('#l-p1', t_cao - 0.1, y=24) + slide('#l-p2', t_manh - 0.2, y=24))
sfx += [('whoosh-short.mp3', FS[3] - 0.1, 0.5, 0.25), ('impact-bass-1.mp3', FS[3] + 0.4, 0.6, 0.28),
        ('pop.mp3', FS[3] + t_cao - 0.1, 0.4, 0.3), ('pop.mp3', FS[3] + t_manh - 0.2, 0.4, 0.3)]

# ---------------- 05 CONTEXT (5 large driver chips stacked) ----------------
d = FD[4]
drivers = [('Xuất khẩu', 'tăng trưởng mạnh', 'up', find(5, 'xuất')), ('Đầu tư công', 'được đẩy nhanh, tăng tốc', 'build', find(5, 'đầu', 0)),
           ('Vốn FDI', 'duy trì ổn định', 'flow', find(5, 'dòng')), ('Điện tử phục vụ AI', 'nhu cầu lớn, chuỗi cung ứng', 'chip', find(5, 'nhu')),
           ('Du lịch', 'phục hồi tích cực', 'plane', find(5, 'du'))]
dch, djs = [], []
for k, (h, s, ico, t) in enumerate(drivers):
    dch.append(f'<div class="c-chip" id="c{k}"><div class="c-ico {ico}"></div><div class="c-t"><div class="h">{h}</div><div class="s">{s}</div></div><div class="c-n">0{k + 1}</div></div>')
    djs.append(slide(f'#c{k}', t - 0.15, y=30, d=0.42))
frames['05-context'] = frame('05-context', """
.c-wm { position:absolute; right:0; left:-30px; top:520px; font-weight:900; font-size:900px; line-height:1; color:rgba(255,90,31,0.05); }
.c-head { position:absolute; left:60px; right:60px; top:360px; font-weight:900; font-size:60px; line-height:1.12; color:#fff; }
.c-list { position:absolute; left:60px; right:60px; top:500px; display:flex; flex-direction:column; gap:22px; }
.c-chip { height:170px; display:flex; align-items:center; gap:30px; padding:0 40px; border-radius:20px; border:2.5px solid rgba(255,90,31,0.75); background:rgba(18,23,36,0.92); box-shadow:0 0 40px rgba(255,90,31,0.12); opacity:0; }
.c-ico { width:72px; height:72px; flex:none; position:relative; border-radius:18px; background:rgba(255,90,31,0.14); }
.c-ico::before, .c-ico::after { content:""; position:absolute; }
.c-ico.up::before { left:18px; top:38px; width:36px; height:6px; background:#FF5A1F; transform:rotate(-40deg); border-radius:3px; }
.c-ico.up::after { left:40px; top:16px; border-left:16px solid #FF5A1F; border-top:10px solid transparent; border-bottom:10px solid transparent; transform:rotate(-40deg); }
.c-ico.build::before { left:16px; bottom:16px; width:10px; height:22px; background:#FF5A1F; box-shadow:15px -10px 0 #FF5A1F, 30px -20px 0 #FF5A1F; }
.c-ico.flow::before { left:14px; top:22px; width:44px; height:6px; background:#FF5A1F; border-radius:3px; box-shadow:0 12px 0 #FF5A1F, 0 24px 0 rgba(255,90,31,0.5); }
.c-ico.chip::before { left:20px; top:20px; width:32px; height:32px; border:5px solid #FF5A1F; border-radius:6px; box-sizing:border-box; }
.c-ico.chip::after { left:30px; top:30px; width:12px; height:12px; background:#FF5A1F; }
.c-ico.plane::before { left:14px; top:33px; width:44px; height:7px; background:#FF5A1F; border-radius:4px; }
.c-ico.plane::after { left:28px; top:16px; width:10px; height:40px; background:#FF5A1F; border-radius:4px; transform:skewX(-20deg); }
.c-t { flex:1; min-width:0; }
.c-t .h { font-weight:900; font-size:46px; line-height:1.1; color:#fff; white-space:nowrap; }
.c-t .s { margin-top:8px; font-weight:600; font-size:27px; color:rgba(255,255,255,0.72); }
.c-n { font-weight:900; font-size:40px; color:#FF5A1F; }
""", f"""
    <div class="kick" id="c-kick" style="top:300px"><span class="bar"></span>Bối cảnh</div>
    <div class="c-head"><div class="ln"><span id="c-h1"><span class="o">5 động lực</span> tăng trưởng</span></div></div>
    <div class="c-list">{''.join(dch)}</div>
""", fade('#c-kick', 0.05, x=-20, y=0) + wipe('#c-h1', 0.1) + "".join(djs))
sfx += [('whoosh-short.mp3', FS[4] - 0.1, 0.5, 0.25)] + [('click-soft.mp3', FS[4] + t - 0.15, 0.3, 0.28) for (_, _, _, t) in drivers]

# ---------------- 06 IMPACT (2027 chip + risk chip, watermark continues) ----------------
d = FD[5]
t_76 = find(6, '7,6'); t_82 = find(6, '8,2%'); t_hai6 = find(6, 'Hai'); t_thue = find(6, 'thuế'); t_ty = find(6, 'tỷ'); t_lam = find(6, 'lạm'); t_nong = find(6, 'quá')
frames['06-impact'] = frame('06-impact', """
.i-wm { position:absolute; left:-20px; right:-20px; top:330px; text-align:center; font-weight:900; font-size:400px; line-height:1; letter-spacing:-0.05em; color:rgba(255,90,31,0.06); white-space:nowrap; }
.i-a { left:60px; right:60px; top:380px; height:470px; padding:40px 46px 0; border:2.5px solid #FF5A1F; }
.i-a .k { display:flex; align-items:center; gap:14px; font-weight:700; font-size:26px; letter-spacing:0.16em; text-transform:uppercase; color:rgba(255,255,255,0.65); }
.i-a .k .tg { padding:5px 12px; border-radius:8px; background:#FF5A1F; color:#0B0E14; font-weight:800; letter-spacing:0.08em; }
.i-a .yr { margin-top:18px; font-weight:900; font-size:56px; color:#fff; }
.i-a .row { display:flex; align-items:flex-end; gap:26px; margin-top:22px; }
.i-a .old { font-weight:800; font-size:80px; line-height:1; color:rgba(255,255,255,0.45); opacity:0; }
.i-a .arr { width:80px; height:7px; margin-bottom:32px; background:#FF5A1F; position:relative; transform-origin:0 50%; }
.i-a .arr::after { content:""; position:absolute; right:-4px; top:-10px; border-left:20px solid #FF5A1F; border-top:13px solid transparent; border-bottom:13px solid transparent; }
.i-a .new { font-weight:900; font-size:150px; line-height:0.85; color:#FF5A1F; opacity:0; white-space:nowrap; }
.i-b { left:60px; right:60px; top:890px; height:570px; padding:40px 46px 0; border:2.5px solid rgba(255,68,56,0.85); }
.i-b .k { display:flex; align-items:center; gap:16px; font-weight:800; font-size:38px; color:#fff; }
.i-b .k .tri { width:0; height:0; border-left:22px solid transparent; border-right:22px solid transparent; border-bottom:38px solid #FF4438; position:relative; }
.i-b .s { margin-top:10px; font-weight:600; font-size:26px; color:rgba(255,255,255,0.65); }
.i-grid { display:grid; grid-template-columns:1fr 1fr; gap:18px; margin-top:30px; }
.i-r { padding:24px 24px; border-radius:16px; border:2px solid rgba(255,68,56,0.7); background:rgba(255,68,56,0.08); font-weight:800; font-size:36px; line-height:1.15; color:#fff; opacity:0; }
.i-r small { display:block; margin-top:6px; font-weight:600; font-size:22px; color:#FF6B4A; }
""", """
    <div class="i-wm" data-layout-allow-occlusion><svg width="100%" height="420" aria-hidden="true"><text x="50%" y="344" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="400" letter-spacing="-12" fill="#FF5A1F" fill-opacity="0.06">8,2%</text></svg></div>
    <div class="card i-a" id="i-a"><div class="k"><span class="tg">ADB</span>Đã nâng dự báo</div><div class="yr">Năm 2027</div>
      <div class="row"><div class="old" id="i-old">7,6%</div><div class="arr" id="i-arr"></div><div class="new" id="i-new">8,2%</div></div></div>
    <div class="card i-b" id="i-b"><div class="k"><span class="tri"></span>Rủi ro được 2 tổ chức nêu</div><div class="s">Theo báo cáo WB &amp; ADB tháng 12</div>
      <div class="i-grid">
        <div class="i-r" id="i-r1">Thuế quan<small>chính sách thương mại Mỹ</small></div>
        <div class="i-r" id="i-r2">Tỷ giá<small>biến động</small></div>
        <div class="i-r" id="i-r3">Lạm phát<small>áp lực kéo dài</small></div>
        <div class="i-r" id="i-r4">Quá nóng<small>nguy cơ tăng trưởng</small></div>
      </div></div>
""", slide('#i-a', 0.1) + fade('#i-old', t_76 - 0.15, x=-16, y=0)
   + f"    tl.fromTo('#i-arr',{{scaleX:0}},{{scaleX:1,duration:0.35,ease:'power2.out'}},{t_76 + 0.2:.2f});\n"
   + f"    tl.fromTo('#i-new',{{autoAlpha:0,scale:0.8}},{{autoAlpha:1,scale:1,duration:0.45,ease:'back.out(1.6)'}},{t_82 - 0.2:.2f});\n"
   + smash(t_hai6 - 0.08) + slide('#i-b', t_hai6 - 0.05)
   + slide('#i-r1', t_thue - 0.1, y=20, d=0.35) + slide('#i-r2', t_ty - 0.1, y=20, d=0.35)
   + slide('#i-r3', t_lam - 0.1, y=20, d=0.35) + slide('#i-r4', t_nong - 0.1, y=20, d=0.35))
sfx += [('whoosh-short.mp3', FS[5] - 0.1, 0.5, 0.25), ('pop.mp3', FS[5] + t_82 - 0.2, 0.4, 0.3),
        ('click-soft.mp3', FS[5] + t_hai6 - 0.08, 0.3, 0.35)]

# ---------------- 07 CTA (fixed brand layout) ----------------
d = FD[6]
t_hay = find(7, 'Hãy')
frames['07-cta'] = frame('07-cta', """
.t-wrap { position:absolute; left:60px; right:60px; top:330px; text-align:center; }
.t-kicker { font-weight:700; font-size:26px; letter-spacing:0.26em; text-transform:uppercase; color:#FF5A1F; opacity:0; }
.t-ctx { display:inline-flex; align-items:center; gap:12px; margin-top:26px; padding:10px 20px; border-radius:10px; border:1.5px solid rgba(255,255,255,0.18); font-weight:600; font-size:28px; color:rgba(255,255,255,0.8); opacity:0; }
.t-ctx .rc { width:20px; height:20px; border-radius:50%; border:3px solid #FF5A1F; }
.t-head { margin-top:34px; font-weight:900; font-size:62px; line-height:1.16; color:#fff; }
.t-head .ln { padding-bottom:6px; } .t-head .ln > span { white-space:nowrap; }
.t-opts { display:flex; justify-content:center; align-items:stretch; gap:20px; margin-top:64px; }
.t-opt { flex:1; max-width:400px; padding:44px 24px; border-radius:18px; border:2px solid; opacity:0; }
.t-opt.up { border-color:rgba(255,90,31,0.8); background:rgba(255,90,31,0.10); }
.t-opt.down { border-color:rgba(255,68,56,0.8); background:rgba(255,68,56,0.10); }
.t-opt .emo { width:48px; height:48px; margin:0 auto; position:relative; }
.t-opt.up .emo { border:4px solid #FF5A1F; border-radius:50%; }
.t-opt.up .emo::after { content:""; position:absolute; left:50%; top:13px; width:12px; height:12px; border-top:4px solid #FF5A1F; border-right:4px solid #FF5A1F; transform:translateX(-50%) rotate(-45deg); }
.t-opt.down .emo::before { content:""; position:absolute; left:0; bottom:0; width:0; height:0; border-left:24px solid transparent; border-right:24px solid transparent; border-bottom:44px solid #FF4438; }
.t-opt.down .emo::after { content:"!"; position:absolute; left:0; right:0; bottom:-2px; text-align:center; font-weight:900; font-size:26px; color:#0B0E14; }
.t-opt .lab2 { margin-top:18px; font-weight:800; font-size:34px; line-height:1.2; color:#fff; }
.t-vs { display:flex; align-items:center; font-weight:900; font-size:34px; color:rgba(255,255,255,0.35); opacity:0; }
.t-cta { display:inline-flex; align-items:center; gap:18px; margin-top:70px; padding:24px 40px; border-radius:100px; background:#FF5A1F; opacity:0; }
.t-cta .ico { width:40px; height:40px; flex:none; border-radius:12px 12px 12px 4px; background:#fff; position:relative; }
.t-cta .ico::before { content:""; position:absolute; left:9px; top:12px; right:9px; height:4px; border-radius:2px; background:#FF5A1F; box-shadow:0 9px 0 #FF5A1F; }
.t-cta span { font-weight:800; font-size:36px; color:#0B0E14; }
.t-sign { position:absolute; left:0; right:0; top:1410px; display:flex; align-items:center; justify-content:center; gap:14px; opacity:0; }
.t-sign .m { width:48px; height:48px; } .t-sign .b { width:41px; height:44px; }
.t-sign .sep { width:2px; height:32px; background:rgba(255,255,255,0.35); margin:0 4px; }
.t-sign .w { font-weight:800; font-size:32px; color:rgba(255,255,255,0.9); }
.t-sign .w2 { font-weight:700; font-size:26px; color:rgba(255,255,255,0.85); }
""", """
    <div class="t-wrap">
      <div class="t-kicker" id="t-kicker">Góc nhìn của bạn</div>
      <div class="t-ctx" id="t-ctx"><span class="rc"></span>Dự báo GDP 2026 · 9–9,2%</div>
      <div class="t-head">
        <div class="ln"><span id="t-h1">Tăng trưởng 9%:</span></div>
        <div class="ln"><span id="t-h2" class="o">cuộc sống đã khá hơn</span></div>
        <div class="ln"><span id="t-h3">hay <span class="r">chưa cảm nhận được</span>?</span></div>
      </div>
      <div class="t-opts">
        <div class="t-opt up" id="t-o1"><div class="emo"></div><div class="lab2">Đã thấy<br>khá hơn</div></div>
        <div class="t-vs" id="t-vs">VS</div>
        <div class="t-opt down" id="t-o2"><div class="emo"></div><div class="lab2">Chưa<br>cảm nhận</div></div>
      </div>
      <div class="t-cta" id="t-cta"><span class="ico"></span><span>Bình luận quan điểm của bạn</span></div>
    </div>
    <div class="t-sign" id="t-sign"><img class="m" src="public/logo.png" alt=""><span class="w">Tin Tức Số</span><span class="sep"></span><img class="b" src="public/logo-bbh-mark.png" alt=""><span class="w2">Bot Bán Hàng</span></div>
""", f"""
    tl.fromTo('#t-kicker',{{autoAlpha:0,y:-12}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0);
    tl.fromTo('#t-ctx',{{autoAlpha:0,y:-10}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0.15);
    tl.fromTo('#t-h1',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},0.2);
    tl.fromTo('#t-h2',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},{find(7, 'bạn') - 0.2:.2f});
    tl.fromTo('#t-o1',{{autoAlpha:0,y:28,scale:0.92}},{{autoAlpha:1,y:0,scale:1,duration:0.42,ease:'back.out(1.5)'}},{find(7, 'khá') - 0.05:.2f});
    tl.fromTo('#t-h3',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},{find(7, 'hay') - 0.05:.2f});
    tl.fromTo('#t-vs',{{autoAlpha:0,scale:0.5}},{{autoAlpha:1,scale:1,duration:0.3,ease:'back.out(2)'}},{find(7, 'hay'):.2f});
    tl.fromTo('#t-o2',{{autoAlpha:0,y:28,scale:0.92}},{{autoAlpha:1,y:0,scale:1,duration:0.42,ease:'back.out(1.5)'}},{find(7, 'chưa') - 0.05:.2f});
    tl.fromTo('#t-cta',{{autoAlpha:0,y:22}},{{autoAlpha:1,y:0,duration:0.44,ease:'power3.out'}},{t_hay - 0.1:.2f});
    tl.to('#t-cta',{{keyframes:[{{scale:1.04,duration:0.45,ease:'sine.inOut'}},{{scale:1,duration:0.45,ease:'sine.inOut'}},{{scale:1.04,duration:0.45,ease:'sine.inOut'}},{{scale:1,duration:0.45,ease:'sine.inOut'}}]}},{t_hay + 0.4:.2f});
    tl.fromTo('#t-sign',{{autoAlpha:0}},{{autoAlpha:1,duration:0.4}},{t_hay + 0.2:.2f});
""")
sfx += [('whoosh-short.mp3', FS[6] - 0.1, 0.5, 0.3), ('chime.mp3', FS[6] + t_hay, 1.0, 0.3)]

# ---------------- captions (karaoke) ----------------
DISP = {}
def fix(line, old, new, nth=0):
    hits = [k for k, w in enumerate(STT[line - 1]) if w['text'] == old]
    DISP[(line, hits[nth])] = new
fix(2, 'VNExpress,', 'VnExpress,')
caps_html, caps_js = [], []
cid = 0
for li in range(7):
    words = []
    for k, w in enumerate(STT[li]):
        key = (li + 1, k)
        if key in DISP:
            if DISP[key] is None:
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


rnd = mulberry32(20261209)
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
#ba-brand .sep {{ width:1.5px; height:30px; background:rgba(255,255,255,0.35); flex:none; }}
#ba-brand .bbh {{ width:41px; height:44px; flex:none; }} #ba-brand .bbh img {{ display:block; width:100%; height:100%; }}
#caps {{ position:absolute; left:80px; right:180px; top:1500px; height:110px; z-index:85; pointer-events:none; }}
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
<div id="brand-anchor"><div id="ba-source"><span class="dot"></span><span>Nguồn: VnExpress</span></div><div id="ba-brand"><span class="mark"><img src="public/logo.png" alt=""></span><span class="word">Tin Tức Số</span><span class="sep"></span><span class="bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></span></div></div>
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
