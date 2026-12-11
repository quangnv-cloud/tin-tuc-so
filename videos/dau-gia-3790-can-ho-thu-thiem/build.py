#!/usr/bin/env python3
"""Build index.html + 7 frames for dau-gia-3790-can-ho-thu-thiem (style 4-split-comparison).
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
CREDIT = '<div class="credit">Ảnh: Dân Trí</div>'
CREDIT2 = '<div class="credit">Ảnh: Tuổi Trẻ</div>'

# ---------------- 01 HOOK (fixed brand layout + Bot Bán Hàng masthead) ----------------
d = FD[0]
frames['01-hook'] = frame('01-hook', """
.hk-photo { position:absolute; left:0; right:0; top:0; height:860px; overflow:hidden; background:#05070c; }
.hk-photo img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:50% 45%; }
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
.hk-name { font-weight:900; font-size:68px; line-height:1.22; letter-spacing:-0.02em; color:#fff; white-space:nowrap; }
.hk-name.big { font-size:150px; line-height:1.1; color:#FF5A1F; }
.hk-name.big small { font-size:80px; font-weight:800; }
.hk-sub { margin-top:8px; font-weight:700; font-size:36px; line-height:1.3; color:rgba(255,255,255,0.92); opacity:0; }
.hk-sub b { color:#FF5A1F; font-weight:800; }
.hk-tags { display:flex; flex-direction:column; gap:30px; margin-top:54px; }
.hk-tag { font-weight:800; font-size:44px; line-height:1.1; color:#FF5A1F; opacity:0; white-space:nowrap; }
.hk-tag.warn { color:#FF6B4A; }
.hk-tag .dot { display:inline-block; width:14px; height:14px; border-radius:50%; background:currentColor; margin:0 16px 8px 0; vertical-align:middle; }
""", """
    <div class="hk-photo"><img src="assets/img/article-hero.jpg" alt=""><div class="hk-scrim"></div><div class="credit" style="top:110px;bottom:auto;right:24px;">Ảnh: Dân Trí</div></div>
    <div class="hk-panel">
      <div class="hk-masthead"><div class="hk-logo"><img src="public/logo.png" alt=""></div><div class="hk-mw">Tin Tức Số</div><div class="hk-sep"></div><div class="hk-bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></div><div class="hk-bbw">Bot Bán Hàng</div></div>
      <div class="hk-badge"><span class="d"></span><span>Nguồn: Tuổi Trẻ · Dân Trí · 11/12/2026</span></div>
      <div class="hk-name-wrap"><div class="hk-name" id="hk-n1">3.790 căn hộ Thủ Thiêm</div></div>
      <div class="hk-name-wrap"><div class="hk-name big" id="hk-n2">18.313 <small>tỷ đồng</small></div></div>
      <div class="hk-sub" id="hk-sub">Đấu giá thành công · <b>lần thứ 5</b></div>
      <div class="hk-tags">
        <div class="hk-tag" id="hk-t1"><span class="dot"></span>Lần đầu có người mua</div>
        <div class="hk-tag warn" id="hk-t2"><span class="dot"></span>Hoàn thiện 2015, chưa dùng</div>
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

# ---------------- 02 WHAT HAPPENED — vertical split: image left | panel right, orange divider ----------------
d = FD[1]
t_phien = find(2, 'phiên'); t_9 = find(2, '9'); t_gom = find(2, 'gồm'); t_lo = find(2, 'lô'); t_can = find(2, '3.790'); t_khu = find(2, 'khu')
frames['02-what'] = frame('02-what', """
.s-img { left:60px; top:300px; width:450px; height:1170px; }
.s-div { position:absolute; left:538px; top:300px; width:4px; height:1170px; border-radius:2px; background:linear-gradient(180deg,#FF5A1F,rgba(255,68,56,0.4)); transform-origin:50% 0; }
.s-right { position:absolute; left:570px; right:60px; top:300px; height:1170px; display:flex; flex-direction:column; justify-content:space-between; }
.s-k { display:flex; align-items:center; gap:10px; font-weight:700; font-size:22px; letter-spacing:0.2em; text-transform:uppercase; color:#FF5A1F; opacity:0; }
.s-k .bar { width:30px; height:4px; border-radius:2px; background:#FF5A1F; }
.s-head { margin-top:24px; font-weight:900; font-size:56px; line-height:1.14; color:#fff; }
.s-time { padding:30px 26px; border-radius:16px; border:2.5px solid #FF5A1F; background:rgba(255,90,31,0.08); opacity:0; }
.s-time .k { font-weight:700; font-size:20px; letter-spacing:0.14em; text-transform:uppercase; color:rgba(255,255,255,0.6); }
.s-time .v { margin-top:10px; font-weight:900; font-size:48px; color:#FF5A1F; white-space:nowrap; }
.s-time .s { margin-top:4px; font-weight:600; font-size:24px; color:rgba(255,255,255,0.85); }
.s-item { padding:34px 26px; border-radius:16px; background:#121724; border:1.5px solid rgba(255,255,255,0.1); box-shadow:0 0 40px rgba(255,90,31,0.14); opacity:0; }
.s-item .v { font-weight:900; font-size:62px; line-height:1; color:#fff; white-space:nowrap; }
.s-item .v span { font-size:30px; font-weight:800; color:rgba(255,255,255,0.8); }
.s-item .s { margin-top:12px; font-weight:600; font-size:25px; line-height:1.3; color:rgba(255,255,255,0.72); }
""", f"""
    <div class="imgcard s-img" id="s-img"><img src="assets/img/article-hero.jpg" alt="" style="object-position:50% 50%">{CREDIT}</div>
    <div class="s-div" id="s-div"></div>
    <div class="s-right">
      <div><div class="s-k" id="s-k"><span class="bar"></span>Chuyện gì xảy ra</div>
      <div class="s-head">
        <div class="ln"><span id="s-h1">Lần đấu giá</span></div>
        <div class="ln"><span id="s-h2">thứ 5 đã</span></div>
        <div class="ln"><span id="s-h3" class="o">thành công</span></div>
      </div></div>
      <div class="s-time" id="s-time"><div class="k">Trực tuyến · 11/12</div><div class="v">9h30 → 10h</div><div class="s">Phiên trả giá lên</div></div>
      <div class="s-item" id="s-i1"><div class="v">5 <span>lô đất</span></div><div class="s">78.822,7 m² đất ở + dịch vụ</div></div>
      <div class="s-item" id="s-i2"><div class="v">3.790 <span>căn hộ</span></div><div class="s">Khu đô thị mới Thủ Thiêm, TP.HCM</div></div>
    </div>
""", f"""
    tl.fromTo('#s-img',{{autoAlpha:0,x:-40}},{{autoAlpha:1,x:0,duration:0.7,ease:'power3.out'}},0.05);
    tl.to('#s-img img',{{scale:1.1,duration:{d},ease:'none'}},0);
    tl.fromTo('#s-div',{{scaleY:0}},{{scaleY:1,duration:0.7,ease:'power2.inOut'}},0.15);
{fade('#s-k', 0.35, x=20, y=0)}{wipe('#s-h1', t_phien - 0.5)}{wipe('#s-h2', t_phien - 0.25)}{wipe('#s-h3', t_phien)}{slide('#s-time', t_9 - 0.2, y=30)}{smash(t_gom - 0.08)}{slide('#s-i1', t_lo - 0.2, y=30)}{slide('#s-i2', t_can - 0.2, y=30)}""")
sfx += [('whoosh-short.mp3', FS[1] - 0.1, 0.5, 0.25), ('pop.mp3', FS[1] + t_9 - 0.2, 0.4, 0.3),
        ('click-soft.mp3', FS[1] + t_gom - 0.08, 0.3, 0.35), ('pop.mp3', FS[1] + t_can - 0.2, 0.4, 0.28)]

# ---------------- 03 KEY FACTS — split rows: label left | value right, thin divider ----------------
d = FD[2]
t_kd = find(3, 'khởi'); t_buoc = find(3, 'bước'); t_co = find(3, 'có'); t_tra = find(3, 'trả'); t_60 = find(3, '60')
rows3 = [('k1', 'Giá khởi điểm', '18.253,8 <small>tỷ</small>', '', t_kd),
         ('k2', 'Bước giá', '30 <small>tỷ</small>', '', t_buoc),
         ('k3', 'Doanh nghiệp tham gia', '2', '', t_co),
         ('k4', 'Trả thêm', '2 bước', '= 60 tỷ', t_tra),
         ('k5', 'Giá trúng', '18.313,8 <small>tỷ</small>', 'hot', t_60 + 0.35)]
r3h, r3j = [], []
for rid, lab, val, extra, t in rows3:
    hot = ' hot' if extra == 'hot' else ''
    sub = f'<div class="sub">{extra}</div>' if extra and extra != 'hot' else ''
    r3h.append(f'<div class="kr{hot}" id="{rid}"><div class="kl">{lab}</div><div class="kd"></div><div class="kv"><div class="v">{val}</div>{sub}</div></div>')
    r3j.append(f"    tl.fromTo('#{rid} .kl',{{autoAlpha:0,x:-50}},{{autoAlpha:1,x:0,duration:0.45,ease:'power3.out'}},{t - 0.15:.2f});\n")
    r3j.append(f"    tl.fromTo('#{rid} .kv',{{autoAlpha:0,x:50}},{{autoAlpha:1,x:0,duration:0.45,ease:'power3.out'}},{t - 0.15:.2f});\n")
    r3j.append(f"    tl.fromTo('#{rid} .kd',{{scaleY:0}},{{scaleY:1,duration:0.35,ease:'power2.out'}},{t - 0.1:.2f});\n")
    r3j.append(f"    tl.fromTo('#{rid}',{{borderBottomColor:'rgba(255,255,255,0)'}},{{borderBottomColor:'rgba(255,255,255,0.1)',duration:0.3}},{t - 0.1:.2f});\n")
frames['03-facts'] = frame('03-facts', """
.f-head { position:absolute; left:60px; right:60px; top:320px; font-weight:900; font-size:58px; line-height:1.14; color:#fff; }
.f-tbl { position:absolute; left:60px; right:60px; top:450px; }
.kr { display:flex; align-items:center; height:196px; border-bottom:2px solid rgba(255,255,255,0.1); }
.kl { width:410px; flex:none; font-weight:600; font-size:32px; line-height:1.2; color:rgba(255,255,255,0.62); opacity:0; }
.kd { width:3px; height:110px; flex:none; background:rgba(255,90,31,0.6); border-radius:2px; transform-origin:50% 50%; }
.kv { flex:1; text-align:right; opacity:0; }
.kv .v { font-weight:900; font-size:78px; line-height:1; color:#fff; white-space:nowrap; }
.kv .v small { font-size:40px; font-weight:800; color:rgba(255,255,255,0.75); }
.kv .sub { margin-top:6px; font-weight:800; font-size:30px; color:#FF5A1F; }
.kr.hot { border-bottom:none; margin-top:14px; border-radius:20px; background:rgba(255,90,31,0.1); box-shadow:0 0 40px rgba(255,90,31,0.18); padding:0 28px; height:200px; }
.kr.hot .kl { color:#fff; font-weight:800; width:382px; }
.kr.hot .kv .v { color:#FF5A1F; font-size:84px; }
.kr.hot .kv .v small { color:#FF5A1F; }
""", f"""
    <div class="kick" id="f-kick" style="top:258px"><span class="bar"></span>Diễn biến phiên đấu giá</div>
    <div class="f-head"><div class="ln"><span id="f-h1">Khởi điểm <span class="o">→</span> giá trúng</span></div></div>
    <div class="f-tbl">{''.join(r3h)}</div>
""", fade('#f-kick', 0.05, x=-20, y=0) + wipe('#f-h1', 0.1) + "".join(r3j))
sfx += [('whoosh-short.mp3', FS[2] - 0.1, 0.5, 0.25)] + [('click-soft.mp3', FS[2] + t - 0.15, 0.3, 0.26) for (*_, t) in rows3[:4]] + [('pop.mp3', FS[2] + rows3[4][4] - 0.15, 0.4, 0.32)]

# ---------------- 04 DATA MOMENT — two numbers across a pulsing "→" divider + proportional bars ----------------
d = FD[3]
t_2017 = find(4, '2017'); t_88 = find(4, '8.800'); t_muc = find(4, 'mức'); t_gap = find(4, 'gấp'); t_gia2 = find(4, 'giá', 1); t_gan = find(4, 'gần')
frames['04-data'] = frame('04-data', """
.d-pair { position:absolute; left:60px; right:60px; top:330px; height:380px; display:flex; align-items:stretch; }
.d-side { flex:1; padding:30px 10px 0; opacity:0; }
.d-side.l { text-align:left; } .d-side.r { text-align:right; }
.d-tag { display:inline-block; padding:7px 14px; border-radius:8px; font-weight:800; font-size:22px; letter-spacing:0.1em; text-transform:uppercase; }
.d-side.l .d-tag { border:2px solid rgba(255,255,255,0.35); color:rgba(255,255,255,0.65); }
.d-side.r .d-tag { background:#FF5A1F; color:#0B0E14; }
.d-yr { margin-top:18px; font-weight:800; font-size:44px; color:rgba(255,255,255,0.85); }
.d-num { margin-top:18px; font-weight:900; line-height:1; white-space:nowrap; }
.d-side.l .d-num { font-size:84px; color:rgba(255,255,255,0.5); }
.d-side.r .d-num { font-size:110px; color:#FF5A1F; }
.d-unit { margin-top:10px; font-weight:700; font-size:28px; color:rgba(255,255,255,0.6); }
.d-side.l .d-res { margin-top:14px; font-weight:700; font-size:24px; color:#FF6B4A; }
.d-side.r .d-res { margin-top:14px; font-weight:700; font-size:24px; color:#FF5A1F; }
.d-mid { width:90px; flex:none; position:relative; }
.d-mid .ln2 { position:absolute; left:43px; top:0; bottom:0; width:4px; border-radius:2px; background:linear-gradient(180deg,rgba(255,90,31,0),#FF5A1F,rgba(255,90,31,0)); transform-origin:50% 50%; }
.d-mid .ring { position:absolute; left:9px; top:150px; width:72px; height:72px; border-radius:50%; background:#0B0E14; border:3px solid #FF5A1F; opacity:0; }
.d-mid .ring::after { content:""; position:absolute; left:17px; top:22px; border-left:26px solid #FF5A1F; border-top:13px solid transparent; border-bottom:13px solid transparent; }
.d-bars { left:60px; right:60px; top:760px; height:380px; padding:36px 40px 0; }
.d-bl { font-weight:700; font-size:22px; letter-spacing:0.16em; text-transform:uppercase; color:rgba(255,255,255,0.6); }
.d-br { display:flex; align-items:center; gap:20px; margin-top:28px; }
.d-br .y { width:90px; flex:none; font-weight:800; font-size:30px; color:rgba(255,255,255,0.75); }
.d-br .tr { flex:1; height:56px; border-radius:12px; background:rgba(255,255,255,0.05); position:relative; overflow:hidden; }
.d-br .b { position:absolute; left:0; top:0; bottom:0; border-radius:12px; transform-origin:0 50%; }
.d-br .b.dim { background:rgba(255,255,255,0.3); } .d-br .b.hot { background:linear-gradient(90deg,#FF5A1F,#FF4438); }
.d-br .v { position:absolute; right:16px; top:0; bottom:0; display:flex; align-items:center; font-weight:900; font-size:30px; color:#fff; }
.d-x { position:absolute; left:60px; right:60px; top:1180px; height:110px; display:flex; align-items:center; justify-content:center; gap:22px; opacity:0; }
.d-x .big { font-weight:900; font-size:96px; color:#FF5A1F; white-space:nowrap; }
.d-x .s { font-weight:800; font-size:34px; line-height:1.15; color:#fff; }
.d-chip { left:60px; right:60px; top:1320px; height:130px; padding:0 34px; display:flex; align-items:center; gap:20px; border:2.5px solid #FF5A1F; background:rgba(255,90,31,0.08); }
.d-chip .v { font-weight:900; font-size:40px; color:#FF5A1F; white-space:nowrap; }
.d-chip .s { font-weight:600; font-size:26px; line-height:1.25; color:rgba(255,255,255,0.88); }
""", """
    <div class="d-pair">
      <div class="d-side l" id="d-l"><span class="d-tag">Lần 1</span><div class="d-yr">Năm 2017</div><div class="d-num" id="d-n1">8.800</div><div class="d-unit">tỷ đồng · khởi điểm</div><div class="d-res">Không người tham gia</div></div>
      <div class="d-mid"><div class="ln2" id="d-ln"></div><div class="ring" id="d-ring"></div></div>
      <div class="d-side r" id="d-r"><span class="d-tag">Lần 5</span><div class="d-yr">Năm 2026</div><div class="d-num" id="d-n2">18.313</div><div class="d-unit">tỷ đồng · giá trúng</div><div class="d-res">Thành công</div></div>
    </div>
    <div class="card d-bars" id="d-bars"><div class="d-bl">Tỉ lệ thật theo giá trị</div>
      <div class="d-br"><div class="y">2017</div><div class="tr"><div class="b dim" id="d-b1" style="width:48%"></div><div class="v">8.800 tỷ</div></div></div>
      <div class="d-br"><div class="y">2026</div><div class="tr"><div class="b hot" id="d-b2" style="width:100%"></div><div class="v">18.313 tỷ</div></div></div>
    </div>
    <div class="d-x" id="d-x"><div class="big">× 2,08</div><div class="s">hơn gấp đôi<br>sau 9 năm</div></div>
    <div class="card d-chip" id="d-chip"><div class="v">9.900 → 18.253</div><div class="s">Giá khởi điểm (tỷ đồng): lần 4<br>năm 2023 → lần 5, gần gấp đôi</div></div>
""", fade('#d-l', t_2017 - 0.3, x=-40, y=0)
   + f"    tl.fromTo('#d-ln',{{scaleY:0}},{{scaleY:1,duration:0.6,ease:'power2.out'}},{t_2017 - 0.2:.2f});\n"
   + count('#d-n1', 0, 8800, t_88 - 0.3, 0.7, "Math.round(v).toLocaleString('de-DE')")
   + fade('#d-r', t_muc - 0.2, x=40, y=0)
   + f"    tl.fromTo('#d-ring',{{autoAlpha:0,scale:0.4}},{{autoAlpha:1,scale:1,duration:0.4,ease:'back.out(2)'}},{t_muc - 0.1:.2f});\n"
   + f"    tl.to('#d-ring',{{keyframes:[{{scale:1.18,duration:0.25,ease:'sine.out'}},{{scale:1,duration:0.35,ease:'sine.in'}}]}},{t_gap:.2f});\n"
   + count('#d-n2', 0, 18313, t_muc - 0.1, 0.9, "Math.round(v).toLocaleString('de-DE')")
   + slide('#d-bars', t_muc + 0.2, y=30)
   + f"    tl.fromTo('#d-b1',{{scaleX:0}},{{scaleX:1,duration:0.6,ease:'power2.out'}},{t_muc + 0.4:.2f});\n"
   + f"    tl.fromTo('#d-b2',{{scaleX:0}},{{scaleX:1,duration:0.9,ease:'power2.out'}},{t_muc + 0.6:.2f});\n"
   + f"    tl.fromTo('#d-x',{{autoAlpha:0,scale:0.8}},{{autoAlpha:1,scale:1,duration:0.45,ease:'back.out(1.6)'}},{t_gap - 0.1:.2f});\n"
   + slide('#d-chip', t_gia2 - 0.15, y=30))
sfx += [('whoosh-short.mp3', FS[3] - 0.1, 0.5, 0.25), ('pop.mp3', FS[3] + t_88 - 0.3, 0.4, 0.28),
        ('impact-bass-1.mp3', FS[3] + t_muc - 0.1, 0.6, 0.3), ('pop.mp3', FS[3] + t_gia2 - 0.15, 0.4, 0.28)]

# ---------------- 05 CONTEXT — phase 1 split image/status, then symmetric "khởi điểm | kết quả" table ----------------
d = FD[4]
t_von = find(5, 'vốn'); t_2015 = find(5, '2015'); t_chua = find(5, 'chưa'); t_cac2 = find(5, 'các', 1)
t_18 = find(5, '2018'); t_21 = find(5, '2021'); t_23 = find(5, '2023'); t_91 = find(5, '9.100'); t_khong = find(5, 'không')
tbl = [('2017', '8.800', 'Không người tham gia', False, t_cac2 + 0.25), ('2018', '9.100', 'Không người mua', False, t_18 - 0.1),
       ('2021', '9.900', 'Không người mua', False, t_21 - 0.1), ('2023', '9.900', 'Không người mua', False, t_23 - 0.1),
       ('2026', '18.253', 'Thành công', True, t_khong + 0.1)]
th, tj = [], []
for k, (yr, kd, res, ok, t) in enumerate(tbl):
    th.append(f'<div class="ct-row{" ok" if ok else ""}" id="ct{k}"><div class="ct-l"><span class="yr">{yr}</span><span class="kd">{kd} <small>tỷ</small></span></div>'
              f'<div class="ct-m"></div><div class="ct-r"><span class="mk"></span>{res}</div></div>')
    tj.append(f"    tl.fromTo('#ct{k} .ct-l',{{autoAlpha:0,x:-70}},{{autoAlpha:1,x:0,duration:0.42,ease:'power3.out'}},{t:.2f});\n")
    tj.append(f"    tl.fromTo('#ct{k}',{{autoAlpha:0}},{{autoAlpha:1,duration:0.3,ease:'none'}},{t:.2f});\n")
    tj.append(f"    tl.fromTo('#ct{k} .ct-m',{{autoAlpha:0,scaleY:0}},{{autoAlpha:1,scaleY:1,duration:0.35,ease:'power2.out'}},{t:.2f});\n")
    tj.append(f"    tl.fromTo('#ct{k} .ct-r',{{autoAlpha:0,x:70}},{{autoAlpha:1,x:0,duration:0.42,ease:'power3.out'}},{t:.2f});\n")
frames['05-context'] = frame('05-context', """
#p1 { position:absolute; inset:0; }
.c-img { left:60px; right:60px; top:300px; height:600px; }
.c-row { position:absolute; left:60px; right:60px; height:150px; display:flex; align-items:center; border-bottom:2px solid rgba(255,255,255,0.1); opacity:0; }
.c-row .l { width:440px; flex:none; font-weight:600; font-size:32px; color:rgba(255,255,255,0.62); }
.c-row .m { width:3px; height:90px; flex:none; background:rgba(255,90,31,0.6); border-radius:2px; }
.c-row .r { flex:1; text-align:right; font-weight:900; font-size:62px; color:#fff; white-space:nowrap; }
.c-row .r.red { color:#FF4438; }
#p2 { position:absolute; inset:0; opacity:0; }
.ct-head { position:absolute; left:60px; right:60px; top:320px; font-weight:900; font-size:56px; line-height:1.14; color:#fff; }
.ct-cols { position:absolute; left:60px; right:60px; top:420px; display:flex; font-weight:700; font-size:22px; letter-spacing:0.16em; text-transform:uppercase; color:rgba(255,255,255,0.55); opacity:0; }
.ct-cols div { flex:1; } .ct-cols div:last-child { text-align:right; }
.ct-tbl { position:absolute; left:60px; right:60px; top:470px; }
.ct-row { display:flex; align-items:center; height:176px; border-bottom:2px solid rgba(255,255,255,0.08); opacity:0; }
.ct-l { flex:1; display:flex; align-items:baseline; gap:22px; opacity:0; }
.ct-l .yr { font-weight:800; font-size:34px; color:rgba(255,255,255,0.6); }
.ct-l .kd { font-weight:900; font-size:64px; color:rgba(255,255,255,0.9); white-space:nowrap; }
.ct-l .kd small { font-size:30px; color:rgba(255,255,255,0.6); }
.ct-m { width:3px; height:96px; flex:none; background:rgba(255,255,255,0.18); margin:0 24px; opacity:0; }
.ct-r { flex:1; display:flex; align-items:center; justify-content:flex-end; gap:14px; font-weight:800; font-size:31px; color:#FF6B4A; text-align:right; opacity:0; }
.ct-r .mk { width:30px; height:30px; flex:none; position:relative; }
.ct-r .mk::before, .ct-r .mk::after { content:""; position:absolute; left:12px; top:-1px; width:6px; height:32px; border-radius:3px; background:#FF4438; }
.ct-r .mk::before { transform:rotate(45deg); } .ct-r .mk::after { transform:rotate(-45deg); }
.ct-row.ok { border-bottom:none; margin-top:10px; border-radius:20px; background:rgba(255,90,31,0.1); box-shadow:0 0 40px rgba(255,90,31,0.18); padding:0 24px; }
.ct-row.ok .ct-l .yr { color:#FF5A1F; } .ct-row.ok .ct-l .kd { color:#FF5A1F; } .ct-row.ok .ct-m { background:#FF5A1F; }
.ct-row.ok .ct-r { color:#FF5A1F; font-size:36px; }
.ct-row.ok .ct-r .mk::before { left:3px; top:12px; width:6px; height:16px; background:#FF5A1F; transform:rotate(-45deg); }
.ct-row.ok .ct-r .mk::after { left:16px; top:0; width:6px; height:30px; background:#FF5A1F; transform:rotate(40deg); }
""", f"""
    <div id="p1">
      <div class="kick" id="c-kick" style="top:250px"><span class="bar"></span>Bối cảnh</div>
      <div class="imgcard c-img" id="c-img"><img src="assets/img/article-2.jpg" alt="" style="object-position:50% 40%">{CREDIT2}</div>
      <div class="c-row" id="c-r1" style="top:950px"><div class="l">Nguồn vốn xây</div><div class="m"></div><div class="r">Ngân sách</div></div>
      <div class="c-row" id="c-r2" style="top:1110px"><div class="l">Hoàn thiện</div><div class="m"></div><div class="r">Năm 2015</div></div>
      <div class="c-row" id="c-r3" style="top:1270px"><div class="l">Đưa vào sử dụng</div><div class="m"></div><div class="r red">Chưa từng</div></div>
    </div>
    <div id="p2">
      <div class="ct-head"><div class="ln"><span id="ct-h">5 lần đưa ra đấu giá</span></div></div>
      <div class="ct-cols" id="ct-cols"><div>Khởi điểm</div><div>Kết quả</div></div>
      <div class="ct-tbl">{''.join(th)}</div>
    </div>
""", fade('#c-kick', 0.05, x=-20, y=0)
   + f"    tl.fromTo('#c-img',{{autoAlpha:0,y:-30,scale:1.04}},{{autoAlpha:1,y:0,scale:1,duration:0.7,ease:'power3.out'}},0.1);\n"
   + f"    tl.to('#c-img img',{{scale:1.08,duration:{t_cac2:.2f},ease:'none'}},0);\n"
   + fade('#c-r1', t_von - 0.2, x=-30, y=0) + fade('#c-r2', t_2015 - 0.3, x=-30, y=0) + fade('#c-r3', t_chua - 0.2, x=-30, y=0)
   + smash(t_cac2 - 0.08)
   + f"    tl.to('#p1',{{autoAlpha:0,duration:0.12,ease:'none'}},{t_cac2 - 0.06:.2f});\n"
   + f"    tl.fromTo('#p2',{{autoAlpha:0}},{{autoAlpha:1,duration:0.12,ease:'none'}},{t_cac2 - 0.06:.2f});\n"
   + wipe('#ct-h', t_cac2) + fade('#ct-cols', t_cac2 + 0.1, y=0) + "".join(tj))
sfx += [('whoosh-short.mp3', FS[4] - 0.1, 0.5, 0.25), ('pop.mp3', FS[4] + t_chua - 0.2, 0.4, 0.28),
        ('click-soft.mp3', FS[4] + t_cac2 - 0.08, 0.3, 0.35)] + [('click-soft.mp3', FS[4] + t, 0.3, 0.22) for (*_, t) in tbl[1:4]] + [('pop.mp3', FS[4] + tbl[4][4], 0.4, 0.3)]

# ---------------- 06 IMPACT — horizontal split: top = budget revenue, bottom = binding conditions ----------------
d = FD[5]
t_khoan = find(6, 'khoản'); t_18314 = find(6, '18.314'); t_ns = find(6, 'ngân'); t_dat = find(6, 'khoản', 1); t_20 = find(6, '20%')
t_3650 = find(6, '3.650'); t_coc = find(6, 'cọc'); t_thoi = find(6, 'thời'); t_50 = find(6, '50')
frames['06-impact'] = frame('06-impact', """
.i-top { position:absolute; left:60px; right:60px; top:290px; height:560px; }
.i-top .lab { font-weight:700; font-size:24px; letter-spacing:0.18em; text-transform:uppercase; color:rgba(255,255,255,0.6); opacity:0; }
.i-top .row { display:flex; align-items:baseline; gap:22px; margin-top:40px; }
.i-top .gan { font-weight:800; font-size:44px; color:rgba(255,255,255,0.85); opacity:0; }
.i-top .ibig { font-weight:900; font-size:170px; line-height:1.1; color:#FF5A1F; letter-spacing:-0.03em; white-space:nowrap; opacity:0; }
.i-top .unit { margin-top:10px; font-weight:800; font-size:44px; color:#fff; opacity:0; }
.i-top .who { display:inline-flex; align-items:center; gap:14px; margin-top:34px; padding:16px 26px; border-radius:100px; border:2.5px solid #FF5A1F; background:rgba(255,90,31,0.1); font-weight:700; font-size:30px; color:#fff; opacity:0; }
.i-top .who .d { width:14px; height:14px; border-radius:50%; background:#FF5A1F; }
.i-hdiv { position:absolute; left:60px; right:60px; top:880px; height:4px; border-radius:2px; background:linear-gradient(90deg,#FF5A1F,rgba(255,68,56,0.3)); transform-origin:0 50%; }
.i-bot { position:absolute; left:60px; right:60px; top:920px; }
.i-r { display:flex; align-items:center; height:150px; border-bottom:2px solid rgba(255,255,255,0.1); opacity:0; }
.i-r .l { width:360px; flex:none; font-weight:600; font-size:30px; line-height:1.2; color:rgba(255,255,255,0.62); }
.i-r .m { width:3px; height:90px; flex:none; background:rgba(255,90,31,0.6); border-radius:2px; }
.i-r .r { flex:1; text-align:right; }
.i-r .r .v { font-weight:900; font-size:60px; line-height:1; color:#fff; white-space:nowrap; }
.i-r .r .v small { font-size:32px; color:rgba(255,255,255,0.75); }
.i-r .r .s { margin-top:6px; font-weight:700; font-size:24px; color:#FF5A1F; }
.i-warn { display:flex; align-items:center; gap:18px; margin-top:26px; padding:20px 24px; border-radius:16px; border:2px solid rgba(255,68,56,0.75); background:rgba(255,68,56,0.08); opacity:0; }
.i-warn .tri { width:0; height:0; flex:none; border-left:20px solid transparent; border-right:20px solid transparent; border-bottom:34px solid #FF4438; }
.i-warn .t { font-weight:700; font-size:26px; line-height:1.3; color:#fff; }
""", """
    <div class="kick" id="i-kick" style="top:240px"><span class="bar"></span>Tác động</div>
    <div class="i-top">
      <div class="lab" id="i-lab" style="margin-top:60px">Khoản thu mở ra cho ngân sách</div>
      <div class="row"><div class="gan" id="i-gan">gần</div><div class="ibig" id="i-num">18.314</div></div>
      <div class="unit" id="i-unit">tỷ đồng</div>
      <div class="who" id="i-who"><span class="d"></span>Ngân sách TP.HCM</div>
    </div>
    <div class="i-hdiv" id="i-hdiv"></div>
    <div class="i-bot">
      <div class="i-r" id="i-r1"><div class="l">Khoản đặt trước</div><div class="m"></div><div class="r"><div class="v">20% <small>· 3.650+ tỷ</small></div><div class="s">Chuyển thành tiền đặt cọc</div></div></div>
      <div class="i-r" id="i-r2"><div class="l">Thời hạn sử dụng đất</div><div class="m"></div><div class="r"><div class="v">50 <small>năm</small></div></div></div>
      <div class="i-warn" id="i-warn"><span class="tri"></span><span class="t">Không nộp đủ tiền đúng hạn: hủy kết quả trúng đấu giá, không nhận lại tiền cọc</span></div>
    </div>
""", fade('#i-kick', 0.05, x=-20, y=0) + fade('#i-lab', 0.15, x=-20, y=0) + fade('#i-gan', t_khoan + 0.2, y=10)
   + f"    tl.fromTo('#i-num',{{autoAlpha:0,scale:0.85}},{{autoAlpha:1,scale:1,duration:0.4,ease:'back.out(1.5)'}},{t_18314 - 0.25:.2f});\n"
   + count('#i-num', 0, 18314, t_18314 - 0.25, 1.0, "Math.round(v).toLocaleString('de-DE')")
   + fade('#i-unit', t_18314 + 0.6, y=10) + slide('#i-who', t_ns - 0.2, y=20)
   + f"    tl.fromTo('#i-hdiv',{{scaleX:0}},{{scaleX:1,duration:0.5,ease:'power2.out'}},{t_dat - 0.3:.2f});\n"
   + smash(t_dat - 0.08) + fade('#i-r1', t_20 - 0.3, x=-30, y=0) + fade('#i-r2', t_thoi - 0.2, x=-30, y=0) + slide('#i-warn', t_50 + 0.2, y=24))
sfx += [('whoosh-short.mp3', FS[5] - 0.1, 0.5, 0.25), ('impact-bass-1.mp3', FS[5] + t_18314 - 0.25, 0.6, 0.28),
        ('click-soft.mp3', FS[5] + t_dat - 0.08, 0.3, 0.35), ('pop.mp3', FS[5] + t_thoi - 0.2, 0.4, 0.28)]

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
      <div class="t-ctx" id="t-ctx"><span class="rc"></span>3.790 căn hộ · hoàn thiện 2015 · bán 2026</div>
      <div class="t-head">
        <div class="ln"><span id="t-h1">Căn hộ Thủ Thiêm:</span></div>
        <div class="ln"><span id="t-h2" class="o">lời giải hợp lý</span></div>
        <div class="ln"><span id="t-h3">hay <span class="r">bài học lãng phí</span>?</span></div>
      </div>
      <div class="t-opts">
        <div class="t-opt up" id="t-o1"><div class="emo"></div><div class="lab2">Lời giải<br>hợp lý</div></div>
        <div class="t-vs" id="t-vs">VS</div>
        <div class="t-opt down" id="t-o2"><div class="emo"></div><div class="lab2">Bài học<br>lãng phí</div></div>
      </div>
      <div class="t-cta" id="t-cta"><span class="ico"></span><span>Bình luận quan điểm của bạn</span></div>
    </div>
    <div class="t-sign" id="t-sign"><img class="m" src="public/logo.png" alt=""><span class="w">Tin Tức Số</span><span class="sep"></span><img class="b" src="public/logo-bbh-mark.png" alt=""><span class="w2">Bot Bán Hàng</span></div>
""", f"""
    tl.fromTo('#t-kicker',{{autoAlpha:0,y:-12}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0);
    tl.fromTo('#t-ctx',{{autoAlpha:0,y:-10}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0.15);
    tl.fromTo('#t-h1',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},0.2);
    tl.fromTo('#t-h2',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},{find(7, 'lời') - 0.25:.2f});
    tl.fromTo('#t-o1',{{autoAlpha:0,y:28,scale:0.92}},{{autoAlpha:1,y:0,scale:1,duration:0.42,ease:'back.out(1.5)'}},{find(7, 'hợp') - 0.05:.2f});
    tl.fromTo('#t-h3',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},{find(7, 'hay') - 0.05:.2f});
    tl.fromTo('#t-vs',{{autoAlpha:0,scale:0.5}},{{autoAlpha:1,scale:1,duration:0.3,ease:'back.out(2)'}},{find(7, 'hay'):.2f});
    tl.fromTo('#t-o2',{{autoAlpha:0,y:28,scale:0.92}},{{autoAlpha:1,y:0,scale:1,duration:0.42,ease:'back.out(1.5)'}},{find(7, 'bài') - 0.05:.2f});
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
pass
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


rnd = mulberry32(20261211)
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
<div id="brand-anchor"><div id="ba-source"><span class="dot"></span><span>Nguồn: Tuổi Trẻ · Dân Trí</span></div><div id="ba-brand"><span class="mark"><img src="public/logo.png" alt=""></span><span class="word">Tin Tức Số</span><span class="sep"></span><span class="bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></span></div></div>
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
