#!/usr/bin/env python3
"""Build index.html + 7 frames for hai-nha-may-o-to-moi-hung-yen-da-nang (style 3-ticker-tape).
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
PADS = [PAD] * 6 + [1.1]   # CTA: let the pill pulse finish + smooth ending
FD = [round(LEAD + VD[i] + PADS[i], 2) for i in range(7)]
FS = [0.0]
for i in range(6):
    FS.append(round(FS[-1] + FD[i], 2))
TOTAL = round(FS[-1] + FD[-1], 2)


def wt(line, idx):
    return round(LEAD + STT[line - 1][idx]['start'], 2)


def find(line, text, nth=0):
    hits = [k for k, w in enumerate(STT[line - 1]) if w['text'].strip('.,?:').lower() == text.lower()]
    if len(hits) <= nth:
        raise SystemExit(f'word not found: line {line} {text!r} #{nth}')
    return wt(line, hits[nth])


COMMON = """
#root { position:absolute; inset:0; width:100%; height:100%; overflow:hidden; font-family:"Montserrat",sans-serif; color:#fff; background:transparent; font-variant-numeric:tabular-nums; }
#content { position:absolute; inset:0; transform-origin:50% 45%; }
.kick { position:absolute; left:64px; top:300px; display:flex; align-items:center; gap:14px; font-weight:700; font-size:26px; letter-spacing:0.22em; text-transform:uppercase; color:#FF5A1F; opacity:0; }
.kick .bar { width:36px; height:4px; border-radius:2px; background:#FF5A1F; }
.credit { position:absolute; right:14px; bottom:12px; padding:5px 10px; border-radius:6px; background:rgba(11,14,20,0.78); font-weight:500; font-size:18px; color:rgba(255,255,255,0.9); }
.chip { display:inline-flex; align-items:center; gap:12px; padding:16px 26px; border-radius:14px; border:2px solid rgba(255,90,31,0.85); background:rgba(255,90,31,0.08); font-weight:800; font-size:34px; color:#fff; box-shadow:0 0 30px rgba(255,90,31,0.12); opacity:0; white-space:nowrap; }
.chip b { color:#FF5A1F; font-weight:900; }
.chip.warn { border-color:rgba(255,68,56,0.85); background:rgba(255,68,56,0.08); box-shadow:0 0 30px rgba(255,68,56,0.12); }
.chip.warn b { color:#FF4438; }
.wm { position:absolute; left:0; right:0; text-align:center; font-weight:900; line-height:1; letter-spacing:-0.05em; color:rgba(255,90,31,0.07); opacity:0; white-space:nowrap; }
.cutflash { position:absolute; inset:0; z-index:6; pointer-events:none; opacity:0; background:linear-gradient(180deg, rgba(255,90,31,0.4), rgba(255,68,56,0.18)); }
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
    tl.to('#cutflash',{{opacity:0,duration:0.16,ease:'power1.in'}},{T + 0.05:.2f});
    tl.fromTo('#content',{{scale:1}},{{scale:0.986,duration:0.06,ease:'power1.out'}},{T:.2f});
    tl.to('#content',{{scale:1,duration:0.14,ease:'power2.out'}},{T + 0.061:.3f});
"""

frames = {}
sfx = []   # (src, abs_start, dur, vol)

# shared ticker-tape CSS (style 3): LIVE band, terminal lines, thin rules, feed rows
TICK = """
.band { position:absolute; left:0; right:0; height:104px; border-top:3px solid #FF5A1F; border-bottom:3px solid #FF5A1F; background:rgba(11,14,20,0.88); overflow:hidden; opacity:0; }
.band .live { position:absolute; left:0; top:0; bottom:0; width:190px; display:flex; align-items:center; justify-content:center; gap:12px; background:#FF5A1F; z-index:2; }
.band .live .ld { width:16px; height:16px; border-radius:50%; background:#0B0E14; }
.band .live span { font-weight:900; font-size:30px; letter-spacing:0.12em; color:#0B0E14; }
.band .track { position:absolute; left:210px; top:0; bottom:0; display:flex; align-items:center; white-space:nowrap; font-weight:700; font-size:34px; color:#fff; }
.band .track i { font-style:normal; color:#FF5A1F; margin:0 22px; }
.typ { white-space:nowrap; clip-path:inset(0 100% 0 0); }
.cursor { display:inline-block; width:18px; height:0.9em; margin-left:8px; vertical-align:-0.08em; background:#FF5A1F; }
.rule { position:absolute; left:64px; right:64px; height:2px; background:linear-gradient(90deg, rgba(255,90,31,0.9), rgba(255,90,31,0.15)); transform-origin:left center; transform:scaleX(0); }
.tri-up { display:inline-block; width:0; height:0; border-left:16px solid transparent; border-right:16px solid transparent; border-bottom:26px solid #FF5A1F; }
.tri-dn { display:inline-block; width:0; height:0; border-left:16px solid transparent; border-right:16px solid transparent; border-top:26px solid #FF4438; }
.tri-warn { display:inline-block; width:0; height:0; border-left:16px solid transparent; border-right:16px solid transparent; border-bottom:26px solid #FF4438; }
"""

# ---------------- 01 HOOK (fixed brand layout) ----------------
d = FD[0]
frames['01-hook'] = frame('01-hook', """
.hk-photo { position:absolute; left:0; right:0; top:0; height:880px; overflow:hidden; background:#05070c; }
.hk-photo img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:50% 45%; }
.hk-scrim { position:absolute; inset:0; background:linear-gradient(180deg, rgba(11,14,20,0.35) 0%, rgba(11,14,20,0) 38%, rgba(11,14,20,0.99) 100%); }
.hk-panel { position:absolute; left:0; right:0; top:790px; padding:30px 64px 0; display:flex; flex-direction:column; align-items:flex-start; }
.hk-masthead { display:flex; align-items:center; gap:14px; margin-bottom:28px; opacity:0; }
.hk-logo { width:60px; height:60px; flex:none; } .hk-logo img { display:block; width:100%; height:100%; }
.hk-mw { font-weight:800; font-size:34px; color:#fff; }
.hk-badge { display:inline-flex; align-items:center; gap:10px; padding:11px 19px; border-radius:9px; border:1.5px solid rgba(255,90,31,0.85); background:rgba(255,90,31,0.12); margin-bottom:26px; opacity:0; }
.hk-badge .d { width:8px; height:8px; border-radius:50%; background:#FF5A1F; flex:none; }
.hk-badge span { font-weight:500; font-size:24px; letter-spacing:0.03em; color:#fff; white-space:nowrap; }
.hk-name-wrap { overflow:hidden; padding-bottom:6px; }
.hk-name { font-weight:900; font-size:80px; line-height:1.04; letter-spacing:-0.02em; color:#fff; white-space:nowrap; }
.hk-name.o { font-size:150px; color:#FF5A1F; }
.hk-name.o small { font-size:62px; color:#fff; letter-spacing:0; margin-left:14px; }
.hk-sub { margin-top:24px; font-weight:700; font-size:36px; line-height:1.3; color:rgba(255,255,255,0.92); opacity:0; }
.hk-sub b { color:#FF5A1F; font-weight:800; }
.hk-tags { display:flex; flex-direction:column; gap:34px; margin-top:58px; }
.hk-tag { font-weight:800; font-size:44px; line-height:1; color:#FF5A1F; opacity:0; white-space:nowrap; }
.hk-tag.warn { color:#FF4438; }
.hk-tag .dot { display:inline-block; width:13px; height:13px; border-radius:50%; background:currentColor; margin:0 16px 8px 0; vertical-align:middle; }
""", """
    <div class="hk-photo"><img src="assets/img/article-hero.jpg" alt=""><div class="hk-scrim"></div><div class="credit" style="top:24px;bottom:auto;right:24px;">Hình dự kiến nhà máy Tân Thành Đô · Ảnh: Dân Trí</div></div>
    <div class="hk-panel">
      <div class="hk-masthead"><div class="hk-logo"><img src="public/logo.png" alt=""></div><div class="hk-mw">Tin Tức Số</div></div>
      <div class="hk-badge"><span class="d"></span><span>Nguồn: VietNamNet, Dân Trí · 29/11/2026</span></div>
      <div class="hk-name-wrap"><div class="hk-name" id="hk-n1">3 ngày, 2 nhà máy ô tô</div></div>
      <div class="hk-name-wrap"><div class="hk-name o" id="hk-n2">270.000<small>xe/năm</small></div></div>
      <div class="hk-sub" id="hk-sub">Hưng Yên <b>khánh thành</b> · Đà Nẵng <b>khởi công</b></div>
      <div class="hk-tags">
        <div class="hk-tag" id="hk-t1"><span class="dot"></span>Sản lượng lắp ráp tăng 25,1%</div>
        <div class="hk-tag warn" id="hk-t2"><span class="dot"></span>Linh kiện vẫn phụ thuộc nhập khẩu</div>
      </div>
    </div>
""", f"""
    tl.fromTo('.hk-photo',{{autoAlpha:0,scale:1.1}},{{autoAlpha:1,scale:1,duration:0.9,ease:'power2.out'}},0);
    tl.fromTo('.hk-panel',{{autoAlpha:0,y:48}},{{autoAlpha:1,y:0,duration:0.55,ease:'power3.out'}},0.05);
    tl.fromTo('.hk-masthead',{{autoAlpha:0,y:14}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0.22);
    tl.fromTo('.hk-badge',{{autoAlpha:0,scale:0.9}},{{autoAlpha:1,scale:1,duration:0.36,ease:'back.out(1.7)'}},0.42);
    tl.fromTo('#hk-n1',{{yPercent:118}},{{yPercent:0,duration:0.6,ease:'power4.out'}},0.6);
    tl.fromTo('#hk-n2',{{yPercent:118}},{{yPercent:0,duration:0.6,ease:'power4.out'}},0.85);
    tl.fromTo('#hk-sub',{{autoAlpha:0,y:16}},{{autoAlpha:1,y:0,duration:0.45,ease:'power2.out'}},1.4);
    tl.fromTo('#hk-t1',{{autoAlpha:0,x:-18}},{{autoAlpha:1,x:0,duration:0.36,ease:'power2.out'}},2.0);
    tl.fromTo('#hk-t2',{{autoAlpha:0,x:-18}},{{autoAlpha:1,x:0,duration:0.36,ease:'power2.out'}},2.3);
    tl.to('.hk-photo img',{{scale:1.06,duration:{d},ease:'none'}},0);
""")
sfx += [('impact-bass-1.mp3', 0.60, 0.6, 0.35), ('pop.mp3', 2.0, 0.4, 0.3)]

# ---------------- 02 WHAT HAPPENED (blurred photo bg + headline above LIVE band) ----------------
d = FD[1]
tk_items = "<i>●</i>".join(["VIETNAMNET · 29/11", "Khánh thành nhà máy ô tô Omoda &amp; Jaecoo Việt Nam", "KCN Hưng Phú, Hưng Yên", "Liên doanh Geleximco – Chery"])
frames['02-what'] = frame('02-what', TICK + """
.w-bg { position:absolute; inset:0; overflow:hidden; opacity:0; }
.w-bgi { position:absolute; inset:-60px; background:url('assets/img/hy-aerial.jpg') center/cover no-repeat; filter:blur(26px) brightness(0.45) saturate(0.9); }
.w-bg::after { content:""; position:absolute; inset:0; background:linear-gradient(180deg, rgba(11,14,20,0.55), rgba(11,14,20,0.85)); }
.w-card { position:absolute; left:160px; right:160px; top:370px; height:406px; border-radius:20px; overflow:hidden; border:1.5px solid rgba(255,255,255,0.16); box-shadow:0 0 40px rgba(255,90,31,0.14); opacity:0; }
.w-card img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; }
.w-date { position:absolute; left:64px; top:830px; display:inline-flex; align-items:center; gap:12px; font-weight:700; font-size:28px; letter-spacing:0.14em; color:#FF5A1F; opacity:0; }
.w-date .sq { width:14px; height:14px; background:#FF5A1F; }
.w-head { position:absolute; left:64px; right:64px; top:884px; font-weight:800; font-size:58px; white-space:nowrap; line-height:1.14; }
.w-head .ln { overflow:hidden; padding-bottom:4px; } .w-head .ln > span { display:block; }
.w-head b { color:#FF5A1F; font-weight:900; }
.w-band { top:1130px; }
.w-who { position:absolute; left:64px; right:64px; top:1280px; display:flex; align-items:stretch; gap:20px; }
.w-p { flex:1; padding:22px 26px; border-radius:16px; background:rgba(18,23,36,0.92); border:1.5px solid rgba(255,255,255,0.12); opacity:0; }
.w-p small { display:block; font-weight:700; font-size:20px; letter-spacing:0.16em; color:rgba(255,255,255,0.6); }
.w-p div { margin-top:10px; font-weight:900; font-size:44px; color:#fff; }
.w-p div em { font-style:normal; font-weight:700; font-size:26px; color:#FF5A1F; margin-left:8px; }
.w-plus { display:flex; align-items:center; font-weight:900; font-size:44px; color:#FF5A1F; opacity:0; }
""", f"""
    <div class="w-bg" id="w-bg"><div class="w-bgi"></div></div>
    <div id="content">
      <div class="w-card" id="w-card"><img src="assets/img/hy-aerial.jpg" alt=""><div class="credit">Nhà máy tại Hưng Yên · Ảnh: VietNamNet</div></div>
      <div class="w-date" id="w-date"><span class="sq"></span>SÁNG 29/11/2026</div>
      <div class="w-head" data-layout-allow-overlap>
        <div class="ln"><span id="w-h1">Nhà máy <b>Omoda &amp; Jaecoo</b></span></div>
        <div class="ln"><span id="w-h2">khánh thành tại Hưng Yên</span></div>
      </div>
      <div class="band w-band" id="w-band" data-layout-allow-overlap data-layout-allow-overflow><div class="live"><span class="ld" id="w-ld"></span><span>LIVE</span></div><div class="track" id="w-track" data-layout-allow-overlap data-layout-allow-overflow>{tk_items}<i>●</i>{tk_items}<i>●</i></div></div>
      <div class="w-who">
        <div class="w-p" id="w-p1"><small>TẬP ĐOÀN</small><div>Geleximco<em>Việt Nam</em></div></div>
        <div class="w-plus" id="w-plus">+</div>
        <div class="w-p" id="w-p2"><small>HÃNG XE</small><div>Chery<em>Trung Quốc</em></div></div>
      </div>
    </div>
""", f"""
    tl.fromTo('#w-bg',{{autoAlpha:0}},{{autoAlpha:1,duration:0.6,ease:'power1.out'}},0);
    tl.fromTo('#w-card',{{autoAlpha:0,y:40,scale:0.96}},{{autoAlpha:1,y:0,scale:1,duration:0.6,ease:'power3.out'}},0.1);
    tl.to('#w-card img',{{scale:1.08,duration:{d},ease:'none'}},0);
    tl.fromTo('#w-date',{{autoAlpha:0,x:-16}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},{find(2,'29') - 0.1:.2f});
    tl.fromTo('#w-h1',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},{find(2,'Omoda') - 0.15:.2f});
    tl.fromTo('#w-band',{{autoAlpha:0,scaleY:0.2}},{{autoAlpha:1,scaleY:1,duration:0.4,ease:'power3.out'}},{find(2,'giữa') - 0.2:.2f});
    tl.fromTo('#w-track',{{x:0}},{{x:-1500,duration:{d:.2f},ease:'none'}},0);
    tl.to('#w-ld',{{opacity:0.2,duration:0.45,ease:'sine.inOut',repeat:{int(d / 0.45) - 1},yoyo:true}},0.2);
    tl.fromTo('#w-p1',{{autoAlpha:0,y:24}},{{autoAlpha:1,y:0,duration:0.45,ease:'power3.out'}},{find(2,'Geleximco') - 0.1:.2f});
    tl.fromTo('#w-plus',{{autoAlpha:0,scale:0.4}},{{autoAlpha:1,scale:1,duration:0.3,ease:'back.out(2)'}},{find(2,'Chery') - 0.3:.2f});
    tl.fromTo('#w-p2',{{autoAlpha:0,y:24}},{{autoAlpha:1,y:0,duration:0.45,ease:'power3.out'}},{find(2,'Chery') - 0.1:.2f});
    tl.fromTo('#w-h2',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},{find(2,'khánh') - 0.1:.2f});
""")
sfx += [('whoosh-short.mp3', FS[1] - 0.1, 0.5, 0.3), ('click-soft.mp3', FS[1] + find(2, 'giữa') - 0.2, 0.3, 0.35),
        ('pop.mp3', FS[1] + find(2, 'Geleximco') - 0.1, 0.4, 0.26), ('pop.mp3', FS[1] + find(2, 'Chery') - 0.1, 0.4, 0.24)]

# ---------------- 03 KEY FACTS (terminal log, typewriter lines) ----------------
d = FD[2]
logs = [  # prefix, label, value, sub, cls, t
    (">", "GIAI ĐOẠN", "1 – 2 · 2025 → 2029", "Diện tích hơn 380.000 m², quy hoạch 3 giai đoạn", "", find(3, 'Giai') + 0.05),
    (">", "VỐN ĐẦU TƯ", "319 triệu USD", "Khoảng 8.650 tỷ đồng", "hot", find(3, '319') - 0.1),
    (">", "CÔNG SUẤT", "120.000 xe/năm", "Công suất thiết kế giai đoạn 1 – 2", "hot", find(3, '120.000') - 0.1),
    ("+", "MẪU XE ĐẦU TIÊN", "2 mẫu xe", "Động cơ điện + động cơ đốt trong để phát điện", "", find(3, 'Hai') - 0.1),
]
l_html, l_js = "", ""
for k, (pre, lab, val, sub, cls, t) in enumerate(logs):
    top = 470 + k * 228
    n = len(val)
    l_html += f"""
        <div class="lg {cls}" id="lg{k}" style="top:{top}px;"><div class="lg-lab"><span class="pre">{pre}</span>{lab}</div><div class="lg-val typ" id="lgv{k}">{val}</div><div class="lg-sub" id="lgs{k}">{sub}</div></div>"""
    l_js += f"""    tl.fromTo('#lg{k}',{{autoAlpha:0}},{{autoAlpha:1,duration:0.2,ease:'none'}},{t:.2f});
    tl.fromTo('#lgv{k}',{{clipPath:'inset(0 100% 0 0)'}},{{clipPath:'inset(0 0% 0 0)',duration:{min(0.9, 0.05 * n):.2f},ease:'steps({n})'}},{t + 0.1:.2f});
    tl.fromTo('#lgs{k}',{{autoAlpha:0,y:8}},{{autoAlpha:1,y:0,duration:0.35,ease:'power2.out'}},{t + 0.1 + min(0.9, 0.05 * n):.2f});
    tl.set('#cur',{{top:{top + 52}}},{t:.2f});
"""
    sfx.append(('click-soft.mp3', FS[2] + t + 0.1, 0.3, 0.22))
t_g3 = find(3, 'đốt') - 0.1
frames['03-facts'] = frame('03-facts', TICK + """
.term { position:absolute; left:64px; right:64px; top:350px; height:1150px; border-radius:20px; background:rgba(13,17,27,0.94); border:1.5px solid rgba(255,90,31,0.45); box-shadow:0 0 40px rgba(255,90,31,0.14); opacity:0; }
.term-bar { position:absolute; left:0; right:0; top:0; height:72px; border-bottom:1.5px solid rgba(255,255,255,0.1); display:flex; align-items:center; gap:12px; padding:0 28px; }
.term-bar .c { width:16px; height:16px; border-radius:50%; background:rgba(255,255,255,0.2); }
.term-bar .c.o { background:#FF5A1F; }
.term-bar .tt { margin-left:16px; font-weight:600; font-size:24px; letter-spacing:0.06em; color:rgba(255,255,255,0.6); }
.lg { position:absolute; left:110px; right:100px; opacity:0; }
.lg-lab { font-weight:700; font-size:24px; letter-spacing:0.18em; color:rgba(255,255,255,0.6); }
.lg-lab .pre { color:#FF5A1F; font-weight:900; margin-right:16px; }
.lg-val { margin-top:8px; font-weight:900; font-size:70px; line-height:1.05; letter-spacing:-0.02em; color:#fff; }
.lg.hot .lg-val { color:#FF5A1F; }
.lg-sub { margin-top:10px; font-weight:600; font-size:26px; line-height:1.3; color:rgba(255,255,255,0.7); opacity:0; }
#cur { position:absolute; left:82px; width:22px; height:58px; background:#FF5A1F; opacity:0; }
.g3 { position:absolute; left:110px; right:100px; top:1384px; padding-top:22px; border-top:1.5px dashed rgba(255,255,255,0.18); font-weight:700; font-size:26px; color:rgba(255,255,255,0.78); opacity:0; white-space:nowrap; }
.g3 b { color:#FF5A1F; font-weight:900; }
""", f"""
    <div id="content">
      <div class="kick" id="f-k"><span class="bar"></span>Nhà máy Hưng Yên · thông số</div>
      <div class="term" id="term"><div class="term-bar"><span class="c o"></span><span class="c"></span><span class="c"></span><span class="tt">nha-may-hung-yen.log</span></div></div>
{l_html}
      <div id="cur"></div>
      <div class="g3" id="g3">Sau 2029 (dự kiến): <b>875 triệu USD</b> · <b>200.000 xe/năm</b></div>
    </div>
""", f"""
    tl.fromTo('#f-k',{{autoAlpha:0,x:-16}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},0.02);
    tl.fromTo('#term',{{autoAlpha:0,y:30}},{{autoAlpha:1,y:0,duration:0.5,ease:'power3.out'}},0.05);
    tl.set('#cur',{{autoAlpha:1}},0.3);
    tl.to('#cur',{{opacity:0.15,duration:0.4,ease:'steps(1)',repeat:{int((d - 0.4) / 0.4) - 1},yoyo:true}},0.35);
{l_js}    tl.fromTo('#g3',{{autoAlpha:0,y:10}},{{autoAlpha:1,y:0,duration:0.45,ease:'power2.out'}},{t_g3:.2f});
""")
sfx += [('whoosh-short.mp3', FS[2] - 0.1, 0.5, 0.3)]

# ---------------- 04 DATA MOMENT (code + number between two thin rules) ----------------
d = FD[3]
t_num = find(4, '468.000') - 0.6
t_up = find(4, 'tăng') - 0.05
t_cut = find(4, 'Cả') - 0.1
frames['04-data'] = frame('04-data', TICK + """
.d-code { position:absolute; left:64px; top:380px; display:flex; align-items:center; gap:18px; opacity:0; }
.d-code .cd { padding:8px 16px; border-radius:8px; background:#FF5A1F; font-weight:900; font-size:30px; letter-spacing:0.1em; color:#0B0E14; }
.d-code .ds { font-weight:700; font-size:28px; letter-spacing:0.06em; color:rgba(255,255,255,0.78); }
.d-lab { position:absolute; left:64px; right:64px; top:470px; font-weight:700; font-size:38px; line-height:1.25; color:#fff; opacity:0; }
.d-lab b { color:#FF5A1F; }
.r1 { top:600px; } .r2 { top:900px; }
.d-num { position:absolute; left:64px; right:64px; top:632px; display:flex; align-items:baseline; gap:18px; opacity:0; }
.d-num .n { font-weight:900; font-size:196px; line-height:1; letter-spacing:-0.04em; color:#FF5A1F; text-shadow:0 0 40px rgba(255,90,31,0.35); }
.d-num .u { font-weight:800; font-size:70px; color:rgba(255,255,255,0.85); }
.d-up { position:absolute; left:64px; top:940px; display:flex; align-items:center; gap:20px; opacity:0; }
.d-up .v { font-weight:900; font-size:84px; color:#FF5A1F; }
.d-up .t { font-weight:700; font-size:30px; line-height:1.25; color:rgba(255,255,255,0.78); }
.d-feed { position:absolute; left:64px; right:64px; top:1150px; height:230px; border-radius:20px; background:rgba(18,23,36,0.92); border:1.5px solid rgba(255,255,255,0.14); box-shadow:0 0 40px rgba(255,90,31,0.12); opacity:0; }
.d-feed .tg { position:absolute; left:34px; top:30px; font-weight:700; font-size:22px; letter-spacing:0.16em; color:rgba(255,255,255,0.6); }
.d-feed .tx { position:absolute; left:34px; top:80px; width:400px; font-weight:800; font-size:34px; line-height:1.2; color:#fff; }
.d-feed .v { position:absolute; right:34px; top:76px; font-weight:900; font-size:78px; line-height:1; color:#fff; }
.d-feed .v small { font-size:36px; margin-left:8px; color:rgba(255,255,255,0.7); }
.d-src { position:absolute; left:64px; right:64px; top:1410px; font-weight:500; font-size:22px; color:rgba(255,255,255,0.6); opacity:0; }
""", f"""
    <div id="content">
      <div class="kick" id="d-k"><span class="bar"></span>Con số của ngành</div>
      <div class="d-code" id="d-code"><span class="cd">VN·AUTO</span><span class="ds">10 THÁNG ĐẦU 2026</span></div>
      <div class="d-lab" id="d-lab">Sản lượng ô tô <b>sản xuất, lắp ráp</b> trong nước</div>
      <div class="rule r1" id="r1"></div>
      <div class="d-num" id="d-num"><span class="n" id="d-n">0</span><span class="u">xe</span></div>
      <div class="rule r2" id="r2"></div>
      <div class="d-up" id="d-up"><span class="tri-up"></span><span class="v">+25,1%</span><span class="t">mức tăng<br>đã công bố</span></div>
      <div class="d-feed" id="d-feed"><div class="tg">CẢ NĂM 2025</div><div class="tx">Sản lượng toàn thị trường</div><div class="v">~604.000<small>xe</small></div></div>
      <div class="d-src" id="d-src">Số liệu nêu tại lễ khánh thành nhà máy Hưng Yên, 29/11 · VietNamNet</div>
    </div>
    <div class="cutflash" id="cutflash"></div>
""", f"""
    tl.fromTo('#d-k',{{autoAlpha:0,x:-16}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},0.02);
    tl.fromTo('#d-code',{{autoAlpha:0,x:-30}},{{autoAlpha:1,x:0,duration:0.45,ease:'power3.out'}},0.2);
    tl.fromTo('#d-lab',{{autoAlpha:0,y:12}},{{autoAlpha:1,y:0,duration:0.45,ease:'power2.out'}},0.4);
    tl.to('#r1',{{scaleX:1,duration:0.6,ease:'power2.inOut'}},0.55);
    tl.to('#r2',{{scaleX:1,duration:0.6,ease:'power2.inOut'}},0.65);
    tl.fromTo('#d-num',{{autoAlpha:0,scale:0.92}},{{autoAlpha:1,scale:1,duration:0.4,ease:'back.out(1.6)'}},0.85);
    const c = {{v:0}}; const numEl = document.querySelector('#d-n');
    tl.fromTo(c,{{v:0}},{{v:468000,duration:{t_num + 0.55 - 0.85:.2f},ease:'power1.inOut',onUpdate(){{ numEl.textContent = Math.round(c.v / 1000) === 0 ? '0' : Math.round(c.v / 1000) + '.000'; }}}},0.85);
    tl.fromTo('#d-up',{{autoAlpha:0,y:18}},{{autoAlpha:1,y:0,duration:0.45,ease:'back.out(1.5)'}},{t_up:.2f});
    tl.fromTo('#d-src',{{autoAlpha:0}},{{autoAlpha:1,duration:0.4}},{t_up + 0.8:.2f});
{smash(t_cut)}
    tl.fromTo('#d-feed',{{autoAlpha:0,y:30}},{{autoAlpha:1,y:0,duration:0.5,ease:'power3.out'}},{t_cut + 0.05:.2f});
""")
sfx += [('whoosh-short.mp3', FS[3] - 0.1, 0.5, 0.3), ('impact-bass-1.mp3', FS[3] + t_num + 0.55, 0.6, 0.32),
        ('pop.mp3', FS[3] + t_up, 0.4, 0.26), ('click-soft.mp3', FS[3] + t_cut, 0.3, 0.4)]

# ---------------- 05 CONTEXT (two-feed comparison rows with sparkline behind) ----------------
d = FD[4]
rows = [  # label, hung yen, da nang, t
    ("MỐC", "29/11 · khánh thành", "27/11 · khởi công", find(5, 'ngày') - 0.1),
    ("VỐN", "319 tr USD <em>GĐ 1–2</em>", "400 tr USD", find(5, '400') - 0.1),
    ("CÔNG SUẤT", "120.000 xe/năm", "150.000 xe/năm", find(5, '150.000') - 0.15),
    ("XE ĐẦU TIÊN", "Đã giới thiệu 2 mẫu", "Dự kiến quý IV/2028", find(5, '150.000') + 0.45),
]
r_html, r_js = "", ""
for k, (lab, a, b, t) in enumerate(rows):
    top = 640 + k * 178
    r_html += f"""
      <div class="cr" id="cr{k}" style="top:{top}px;"><div class="cr-lab">{lab}</div><div class="cr-a">{a}</div><div class="cr-b">{b}</div></div>"""
    r_js += f"    tl.fromTo('#cr{k}',{{autoAlpha:0,y:16}},{{autoAlpha:1,y:0,duration:0.42,ease:'power3.out'}},{t:.2f});\n"
    sfx.append(('pop.mp3', FS[4] + t, 0.4, 0.22))
t_sum = rows[3][3] + 0.6
frames['05-context'] = frame('05-context', TICK + """
.c-head { position:absolute; left:64px; right:64px; top:390px; display:flex; gap:20px; }
.c-col { flex:1; padding:22px 24px; border-radius:16px; border:2px solid rgba(255,90,31,0.85); background:rgba(255,90,31,0.08); opacity:0; }
.c-col.b { border-color:rgba(255,255,255,0.3); background:rgba(18,23,36,0.9); }
.c-col small { display:block; font-weight:700; font-size:22px; letter-spacing:0.16em; color:#FF5A1F; }
.c-col.b small { color:rgba(255,255,255,0.65); }
.c-col div { margin-top:8px; font-weight:900; font-size:40px; color:#fff; white-space:nowrap; }
.spark { position:absolute; left:0; top:600px; width:1080px; height:760px; opacity:0; }
.spark path { fill:none; stroke:rgba(255,90,31,0.32); stroke-width:4; stroke-dasharray:1; stroke-dashoffset:1; }
.cr { position:absolute; left:64px; right:64px; height:150px; border-bottom:1.5px solid rgba(255,255,255,0.14); opacity:0; }
.cr-lab { position:absolute; left:0; top:10px; font-weight:700; font-size:22px; letter-spacing:0.16em; color:rgba(255,255,255,0.55); }
.cr-a, .cr-b { position:absolute; top:52px; width:460px; font-weight:800; font-size:40px; line-height:1.15; color:#fff; white-space:nowrap; }
.cr-a { left:0; color:#FF5A1F; } .cr-b { left:496px; }
.cr-a em { font-style:normal; font-weight:600; font-size:24px; color:rgba(255,255,255,0.65); margin-left:6px; }
.c-sum { position:absolute; left:64px; right:64px; top:1380px; display:flex; align-items:center; gap:22px; padding:22px 30px; border-radius:16px; background:#FF5A1F; opacity:0; }
.c-sum .v { font-weight:900; font-size:56px; color:#0B0E14; white-space:nowrap; }
.c-sum .t { font-weight:700; font-size:24px; line-height:1.25; color:#0B0E14; }
""", f"""
    <svg class="spark" id="spark" viewBox="0 0 1080 760"><path pathLength="1" d="M0 640 L90 600 L170 630 L250 520 L330 560 L420 430 L500 470 L590 340 L670 380 L760 250 L840 290 L930 160 L1010 190 L1080 90"/></svg>
    <div id="content">
      <div class="kick" id="c-k"><span class="bar"></span>Dòng tin 27/11 → 29/11</div>
      <div class="c-head"><div class="c-col" id="c-a"><small>HƯNG YÊN</small><div>Omoda &amp; Jaecoo</div></div><div class="c-col b" id="c-b"><small>ĐÀ NẴNG</small><div>Tân Thành Đô</div></div></div>
{r_html}
      <div class="c-sum" id="c-sum"><span class="v">270.000 xe/năm</span><span class="t">Tổng công suất thiết kế<br>120.000 + 150.000</span></div>
    </div>
""", f"""
    tl.fromTo('#c-k',{{autoAlpha:0,x:-16}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},0.02);
    tl.fromTo('#c-a',{{autoAlpha:0,x:-40}},{{autoAlpha:1,x:0,duration:0.45,ease:'power3.out'}},0.1);
    tl.fromTo('#c-b',{{autoAlpha:0,x:40}},{{autoAlpha:1,x:0,duration:0.45,ease:'power3.out'}},{find(5,'Tân') - 0.1:.2f});
    tl.fromTo('#spark',{{autoAlpha:0}},{{autoAlpha:1,duration:0.3}},0.2);
    tl.fromTo('#spark path',{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:{d - 0.8:.2f},ease:'none'}},0.2);
{r_js}    tl.fromTo('#c-sum',{{autoAlpha:0,y:24}},{{autoAlpha:1,y:0,duration:0.45,ease:'back.out(1.5)'}},{t_sum:.2f});
""")
sfx += [('whoosh-short.mp3', FS[4] - 0.1, 0.5, 0.3), ('chime.mp3', FS[4] + t_sum, 0.8, 0.18)]

# ---------------- 06 IMPACT (feed rows: label left, value right, up/down markers) ----------------
d = FD[5]
t_qd = find(6, 'Quyết') - 0.1
feeds = [  # label, sub, value, marker, cls, t
    ("Sản lượng lắp ráp", "10 tháng đầu 2026", "+25,1%", "tri-up", "", find(6, 'sản') - 0.1),
    ("Phụ thuộc linh kiện nhập khẩu", "Nêu tại lễ khánh thành 29/11", "Vẫn cao", "tri-warn", "warn", find(6, 'phụ') - 0.1),
    ("Mục tiêu nội địa hóa ngành", "Năm 2030 · Quyết định 929", "22–30%", "tri-up", "hot", find(6, 'nội') - 0.1),
    ("Dự án Đà Nẵng hướng tới", "Nội địa hóa · theo Tân Thành Đô", "&gt;60%", "tri-up", "", find(6, '2030') - 0.2),
]
fd_html, fd_js = "", ""
for k, (lab, sub, val, mk, cls, t) in enumerate(feeds):
    top = 420 + k * 262 + (40 if k >= 2 else 0)
    fd_html += f"""
      <div class="fd {cls}" id="fd{k}" style="top:{top}px;"><div class="fd-l">{lab}<small>{sub}</small></div><div class="fd-v"><span class="{mk}"></span>{val}</div></div>"""
    fd_js += f"    tl.fromTo('#fd{k}',{{autoAlpha:0,x:-60}},{{autoAlpha:1,x:0,duration:0.48,ease:'power3.out'}},{t:.2f});\n"
    sfx.append(('pop.mp3', FS[5] + t, 0.4, 0.24))
frames['06-impact'] = frame('06-impact', TICK + """
.fd { position:absolute; left:64px; right:64px; height:226px; border-radius:18px; background:rgba(18,23,36,0.92); border:1.5px solid rgba(255,255,255,0.14); box-shadow:0 0 40px rgba(255,90,31,0.12); opacity:0; }
.fd.warn { border:2px solid rgba(255,68,56,0.85); box-shadow:0 0 40px rgba(255,68,56,0.14); }
.fd.hot { border:2px solid rgba(255,90,31,0.9); background:rgba(255,90,31,0.10); }
.fd-l { position:absolute; left:34px; top:50%; transform:translateY(-50%); width:470px; font-weight:800; font-size:38px; line-height:1.18; color:#fff; }
.fd-l small { display:block; margin-top:10px; font-weight:600; font-size:23px; color:rgba(255,255,255,0.62); }
.fd-v { position:absolute; right:34px; top:50%; transform:translateY(-50%); display:flex; align-items:center; gap:16px; font-weight:900; font-size:72px; color:#FF5A1F; white-space:nowrap; }
.fd.warn .fd-v { color:#FF4438; font-size:62px; }
.fd-div { position:absolute; left:64px; right:64px; top:944px; display:flex; align-items:center; gap:16px; font-weight:700; font-size:22px; letter-spacing:0.18em; color:#FF5A1F; opacity:0; }
.fd-div::before, .fd-div::after { content:""; flex:1; height:2px; background:rgba(255,90,31,0.5); }
""", f"""
    <div id="content">
      <div class="kick" id="i-k"><span class="bar"></span>Bài toán nội địa hóa</div>
{fd_html}
      <div class="fd-div" id="fd-div">MỤC TIÊU</div>
    </div>
    <div class="cutflash" id="cutflash"></div>
""", f"""
    tl.fromTo('#i-k',{{autoAlpha:0,x:-16}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},0.02);
{fd_js}{smash(t_qd)}
    tl.fromTo('#fd-div',{{autoAlpha:0}},{{autoAlpha:1,duration:0.35,ease:'power1.out'}},{t_qd + 0.05:.2f});
""")
sfx += [('whoosh-short.mp3', FS[5] - 0.1, 0.5, 0.3), ('click-soft.mp3', FS[5] + t_qd, 0.3, 0.4)]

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
      <div class="t-ctx" id="t-ctx"><span class="rc"></span>2 nhà máy ô tô mới · Hưng Yên, Đà Nẵng</div>
      <div class="t-head">
        <div class="ln"><span id="t-h1">Làn sóng nhà máy ô tô:</span></div>
        <div class="ln"><span id="t-h2" class="o">làm chủ công nghệ</span></div>
        <div class="ln"><span id="t-h3">hay <span class="r">vẫn là lắp ráp</span>?</span></div>
      </div>
      <div class="t-opts">
        <div class="t-opt up" id="t-o1"><div class="emo"></div><div class="lab">Sẽ làm chủ công nghệ</div></div>
        <div class="t-vs" id="t-vs">VS</div>
        <div class="t-opt down" id="t-o2"><div class="emo"></div><div class="lab">Vẫn chủ yếu là lắp ráp</div></div>
      </div>
      <div class="t-cta" id="t-cta"><span class="ico"></span><span>Bình luận quan điểm của bạn</span></div>
    </div>
    <div class="t-sign" id="t-sign"><img class="m" src="public/logo.png" alt=""><span class="w">Tin Tức Số</span></div>
""", f"""
    tl.fromTo('#t-kicker',{{autoAlpha:0,y:-12}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0);
    tl.fromTo('#t-ctx',{{autoAlpha:0,y:-10}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0.15);
    tl.fromTo('#t-h1',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},0.3);
    tl.fromTo('#t-h2',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},{find(7,'làm') - 0.1:.2f});
    tl.fromTo('#t-o1',{{autoAlpha:0,y:28,scale:0.92}},{{autoAlpha:1,y:0,scale:1,duration:0.42,ease:'back.out(1.5)'}},{find(7,'công') - 0.05:.2f});
    tl.fromTo('#t-h3',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},{find(7,'hay') - 0.05:.2f});
    tl.fromTo('#t-vs',{{autoAlpha:0,scale:0.5}},{{autoAlpha:1,scale:1,duration:0.3,ease:'back.out(2)'}},{find(7,'hay'):.2f});
    tl.fromTo('#t-o2',{{autoAlpha:0,y:28,scale:0.92}},{{autoAlpha:1,y:0,scale:1,duration:0.42,ease:'back.out(1.5)'}},{find(7,'lắp') - 0.05:.2f});
    tl.fromTo('#t-cta',{{autoAlpha:0,y:22}},{{autoAlpha:1,y:0,duration:0.44,ease:'power3.out'}},{t_hay - 0.1:.2f});
    tl.to('#t-cta',{{keyframes:[{{scale:1.04,duration:0.45,ease:'sine.inOut'}},{{scale:1,duration:0.45,ease:'sine.inOut'}},{{scale:1.04,duration:0.45,ease:'sine.inOut'}},{{scale:1,duration:0.45,ease:'sine.inOut'}}]}},{t_hay + 0.4:.2f});
    tl.fromTo('#t-sign',{{autoAlpha:0}},{{autoAlpha:1,duration:0.4}},{t_hay + 0.2:.2f});
""")
sfx += [('whoosh-short.mp3', FS[6] - 0.1, 0.5, 0.3), ('chime.mp3', FS[6] + t_hay, 1.0, 0.3)]


# ---------------- captions (karaoke) ----------------
FIX = {}
SKIP_NEXT = set()
caps_html, caps_js = [], []
cid = 0
for li in range(7):
    words = [w for w in STT[li] if (str(li + 1), w['text']) not in SKIP_NEXT]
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
        spans = []
        for wi, w in enumerate(ch):
            t = FIX.get((str(li + 1), w['text']), w['text'])
            spans.append(f'<span class="w" id="w{cid}_{wi}">{html.escape(t)}</span>')
            caps_js.append(f"tl.to('#w{cid}_{wi}',{{color:'#FF5A1F',duration:0.1,ease:'none'}},{base + w['start']:.2f});")
        caps_html.append(f'<div class="cap" id="cap{cid}">{" ".join(spans)}</div>')
        caps_js.insert(len(caps_js) - len(ch), f"tl.set('#cap{cid}',{{autoAlpha:1}},{st:.2f});tl.set('#cap{cid}',{{autoAlpha:0}},{en:.2f});")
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


rnd = mulberry32(20261129)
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
#caps {{ position:absolute; left:80px; right:180px; top:1540px; height:110px; z-index:85; pointer-events:none; }}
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
<div id="brand-anchor"><div id="ba-source"><span class="dot"></span><span>Nguồn: VietNamNet, Dân Trí</span></div><div id="ba-brand"><span class="mark"><img src="public/logo.png" alt=""></span><span class="word">Tin Tức Số</span></div></div>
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
