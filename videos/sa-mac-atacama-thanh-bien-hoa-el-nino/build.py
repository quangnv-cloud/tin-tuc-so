#!/usr/bin/env python3
"""Build index.html + 7 frames for sa-mac-atacama-thanh-bien-hoa-el-nino (style 6-ring-progress).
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

# ---------------- 01 HOOK (fixed brand layout + Bot Bán Hàng masthead) ----------------
frames['01-hook'] = frame('01-hook', """
#root { background:#0B0E14; }
.hk-photo { position:absolute; left:0; right:0; top:0; height:820px; overflow:hidden; background:#05070c; }
.hk-photo img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:30% 50%; }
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
.hk-name { font-weight:900; font-size:106px; line-height:1.2; letter-spacing:-0.02em; color:#FF5A1F; white-space:nowrap; }
.hk-name.w { color:#fff; }
.hk-tags { display:flex; flex-direction:column; gap:20px; margin-top:48px; }
.hk-tag { display:flex; align-items:center; font-weight:800; font-size:42px; line-height:1.2; color:#fff; opacity:0; }
.hk-tag.hot { color:#FF5A1F; }
.hk-tag .dot { display:inline-block; width:16px; height:16px; border-radius:50%; background:currentColor; margin-right:18px; flex:none; }
""", """
<div class="hk-photo"><img src="assets/img/article-hero.jpg" alt=""><div class="hk-scrim"></div></div>
<div class="hk-credit">Ảnh: Tuổi Trẻ</div>
<div class="hk-panel">
  <div class="hk-masthead"><div class="hk-logo"><img src="public/logo.png" alt=""></div><div class="hk-mw">Tin Tức Số</div><div class="hk-sep"></div><div class="hk-bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></div><div class="hk-bbw">Bot Bán Hàng</div></div>
  <div class="hk-badge"><span class="rg"><span class="dot"></span></span><span class="lbl">Nguồn: Tuổi Trẻ · 13/12/2026</span></div>
  <div class="hk-name-wrap"><div class="hk-name w" id="hk-name1">Sa mạc Atacama</div></div>
  <div class="hk-name-wrap"><div class="hk-name" id="hk-name2">hóa biển hoa</div></div>
  <div class="hk-tags">
    <div class="hk-tag" id="hk-t1"><span class="dot"></span>Khô hạn bậc nhất thế giới</div>
    <div class="hk-tag hot" id="hk-t2"><span class="dot"></span>Hơn 200 loài thực vật thức giấc</div>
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

# ---------------- 02 WHAT HAPPENED (image card + ring source badge + 2 colour chips) ----------------
t_mua = find(2, 'mùa'); t_sa = find(2, 'sa'); t_phu = find(2, 'phủ'); t_xen = find(2, 'xen'); t_trang = find(2, 'trắng'); t_tim = find(2, 'tím')
frames['02-what'] = frame('02-what', """
#img2 { left:64px; right:64px; top:360px; height:520px; }
#img2 img { object-position:50% 60%; }
#src2 { position:absolute; left:64px; top:920px; display:flex; align-items:center; gap:16px; opacity:0; }
#src2 .rg { width:58px; height:58px; border-radius:50%; border:4px solid #FF5A1F; display:flex; align-items:center; justify-content:center; font-weight:900; font-size:22px; color:#FF5A1F; }
#src2 .t { font-weight:700; font-size:26px; color:rgba(255,255,255,0.85); }
#src2 .t small { display:block; font-weight:500; font-size:22px; color:rgba(255,255,255,0.6); }
#hd { position:absolute; left:64px; right:64px; top:1010px; font-weight:900; font-size:64px; line-height:1.16; }
#chips { position:absolute; left:64px; right:64px; top:1250px; display:flex; gap:20px; }
.ch { flex:1; display:flex; align-items:center; gap:20px; padding:24px 24px; border-radius:20px; background:#121724; border:1.5px solid rgba(255,255,255,0.1); opacity:0; }
.ch .sw { width:58px; height:58px; border-radius:50%; flex:none; }
.ch .d { font-weight:700; font-size:21px; letter-spacing:0.12em; color:rgba(255,255,255,0.6); text-transform:uppercase; }
.ch .v { margin-top:6px; font-weight:900; font-size:34px; line-height:1.1; }
""", """
<div class="kick" id="kick"><span class="bar"></span>Mùa xuân 2026 · Nam bán cầu</div>
<div class="imgcard" id="img2"><img src="assets/img/article-hero.jpg" alt=""><div class="credit">Ảnh: Tuổi Trẻ</div></div>
<div id="src2"><div class="rg">TT</div><div class="t">Theo báo Tuổi Trẻ<small>dẫn The Weather Channel, NASA</small></div></div>
<div id="hd"><div class="ln"><span id="h1">Sa mạc <span class="o">Atacama</span>, Chile</span></div><div class="ln"><span id="h2">phủ kín thực vật xanh</span></div><div class="ln"><span id="h3">và những cánh đồng hoa</span></div></div>
<div id="chips">
  <div class="ch" id="c1"><div class="sw" style="background:#FFFFFF"></div><div><div class="d">Hoa trắng</div><div class="v">Chi Nolana</div></div></div>
  <div class="ch" id="c2" style="border-color:rgba(255,90,31,0.7)"><div class="sw" style="background:linear-gradient(135deg,#FF5A1F,#FF4438)"></div><div><div class="d">Hoa tím đỏ</div><div class="v o">Chi Cistanthe</div></div></div>
</div>
""", fade('#kick', 0.1) + slide('#img2', 0.15, 0.6, 50)
    + pop('#src2', 0.3, 0.45)
    + wipe('#h1', t_sa - 0.1) + wipe('#h2', t_phu - 0.1) + wipe('#h3', t_xen - 0.1)
    + slide('#c1', t_trang - 0.15, 0.4, 30) + slide('#c2', t_tim - 0.15, 0.4, 30)
    + "    tl.to('#img2 img',{scale:1.08,duration:9,ease:'none'},0.2);\n")
sfx += [('whoosh-short.mp3', FS[1] - 0.1, 0.5, 0.3)]

# ---------------- 03 KEY FACTS (3 facts with mini-radials + record-rain card) ----------------
t_el = find(3, 'el'); t_giua = find(3, 'giữa'); t_cac = find(3, 'các'); t_sang = find(3, 'sang'); t_tuyet = find(3, 'tuyết')
frames['03-facts'] = frame('03-facts', """
#t3 { position:absolute; left:64px; right:64px; top:356px; font-weight:900; font-size:62px; line-height:1.15; }
.fr { position:absolute; left:64px; right:64px; height:170px; padding:0 30px 0 168px; display:flex; flex-direction:column; justify-content:center; }
.fr .ring { left:34px; top:35px; }
.fr .ring .ctr { font-weight:900; font-size:24px; color:#FF5A1F; }
.fr .t { font-weight:800; font-size:36px; line-height:1.2; }
.fr .s { margin-top:6px; font-weight:500; font-size:25px; line-height:1.3; color:rgba(255,255,255,0.72); }
#rec { left:64px; right:64px; top:1150px; height:290px; padding:34px 40px; border-color:rgba(255,68,56,0.55); }
#rec .n { margin-top:10px; font-weight:900; font-size:92px; line-height:1; color:#FF4438; white-space:nowrap; }
#rec .s { margin-top:14px; font-weight:600; font-size:27px; line-height:1.3; color:rgba(255,255,255,0.82); }
""", f"""
<div class="kick" id="kick"><span class="bar"></span>Vì sao sa mạc nở hoa</div>
<div id="t3"><div class="ln"><span id="t3a"><span class="o">El Nino</span> mạnh lên</span></div></div>
<div class="card fr" id="f1" style="top:490px">{ring('m1', 100, 12, center='1')}<div class="t">Hoàn lưu khí quyển đổi hướng</div><div class="s">Áp cao cận nhiệt đới Thái Bình Dương suy yếu, bão dịch về phía xích đạo</div></div>
<div class="card fr" id="f2" style="top:690px">{ring('m2', 100, 12, center='T7')}<div class="t">Giữa tháng 7: <span class="o">mưa lớn bất thường</span></div><div class="s">Các dòng sông khí quyển đổ mưa xuống miền bắc Chile</div></div>
<div class="card fr" id="f3" style="top:890px">{ring('m3', 100, 12, center='T8')}<div class="t">Tháng 8: <span class="o">tuyết hiếm gặp</span></div><div class="s">Bổ sung độ ẩm, nước thấm sâu xuống lòng đất</div></div>
<div class="card" id="rec"><div class="lab">Vườn quốc gia Llanos de Challe · theo NPR</div><div class="n" id="n150">&gt; 150 mm</div><div class="s">Mưa mùa đông cao nhất kể từ năm 1997</div></div>
""", fade('#kick', 0.05) + wipe('#t3a', t_el - 0.15)
    + slide('#f1', t_el + 0.1, 0.45, 30) + fill('#m1a', 100, t_el + 0.3, 0.8)
    + slide('#f2', t_giua - 0.1, 0.45, 30) + fill('#m2a', 100, t_giua + 0.1, 0.8)
    + slide('#rec', t_cac + 0.6, 0.45, 40)
    + slide('#f3', t_sang - 0.1, 0.45, 30) + fill('#m3a', 100, t_sang + 0.1, 0.8))
sfx += [('whoosh-short.mp3', FS[2] - 0.1, 0.5, 0.3), ('click-soft.mp3', FS[2] + t_sang - 0.1, 0.35, 0.28)]

# ---------------- 04 DATA MOMENT (giant radial + count-up 17.000 km²) ----------------
t_hon = find(4, 'hơn'); t_200 = find(4, '200'); t_phu4 = find(4, 'phủ'); t_17 = find(4, '17.000')
frames['04-data'] = frame('04-data', f"""
#big {{ left:180px; top:380px; }}
#big .ctr .n {{ font-weight:900; font-size:132px; line-height:1; letter-spacing:-0.03em; color:#fff; }}
#big .ctr .u {{ margin-top:8px; font-weight:800; font-size:48px; color:#FF5A1F; }}
#big .ctr .l {{ margin-top:14px; font-weight:600; font-size:26px; color:rgba(255,255,255,0.7); letter-spacing:0.08em; text-transform:uppercase; }}
#glow4 {{ position:absolute; left:540px; top:740px; width:820px; height:820px; margin:-410px 0 0 -410px; border-radius:50%; background:radial-gradient(circle, rgba(255,90,31,0.22), transparent 65%); opacity:0; }}
#row4 {{ position:absolute; left:64px; right:64px; top:1150px; display:flex; gap:20px; }}
.dc {{ flex:1; padding:26px 28px; border-radius:20px; background:#121724; border:1.5px solid rgba(255,90,31,0.6); box-shadow:0 0 40px rgba(255,90,31,0.14); opacity:0; }}
.dc .v {{ font-weight:900; font-size:60px; line-height:1; color:#FF5A1F; }}
.dc .s {{ margin-top:10px; font-weight:600; font-size:25px; line-height:1.3; color:rgba(255,255,255,0.8); }}
#src4 {{ position:absolute; left:64px; right:64px; top:1360px; font-weight:600; font-size:25px; line-height:1.35; color:rgba(255,255,255,0.7); text-align:center; opacity:0; }}
""", f"""
<div class="kick" id="kick"><span class="bar"></span>Con số đáng chú ý</div>
<div id="glow4"></div>
{ring('big', 720, 6.5, inner='#FF4438', center='<div class="n" id="n17">0</div><div class="u">km²</div><div class="l">diện tích phủ hoa</div>')}
<div id="row4">
  <div class="dc" id="d1"><div class="v"><span id="n200">0</span>+</div><div class="s">loài thực vật được đánh thức</div></div>
  <div class="dc" id="d2" style="border-color:rgba(255,255,255,0.3)"><div class="v" style="color:#fff">Vệ tinh</div><div class="s">có thể là đợt nở hoa lớn nhất từng quan sát</div></div>
</div>
<div id="src4">Ước tính của CONAF — Cơ quan Lâm nghiệp quốc gia Chile</div>
""", fade('#kick', 0.05) + "    tl.fromTo('#big',{autoAlpha:0,scale:0.85},{autoAlpha:1,scale:1,duration:0.6,ease:'power3.out'},0.1);\n"
    + fade('#src4', 0.5)
    + slide('#d1', t_hon - 0.15, 0.45, 30) + count('#n200', 0, 200, t_hon, 0.8, 'int')
    + fill('#biga', 100, t_phu4 - 0.2, 1.6) + count('#n17', 0, 17000, t_phu4 - 0.2, 1.6)
    + "    tl.fromTo('#glow4',{autoAlpha:0,scale:0.6},{autoAlpha:1,scale:1,duration:0.9,ease:'power2.out'},%.2f);\n" % (t_17 - 0.2)
    + fill('#bigb', 100, t_17 + 0.1, 0.8)
    + slide('#d2', t_17 + 0.5, 0.45, 30))
sfx += [('whoosh-short.mp3', FS[3] - 0.1, 0.5, 0.3), ('pop.mp3', FS[3] + t_17, 0.4, 0.32)]

# ---------------- 05 CONTEXT (4 rings = life cycle 25/50/75/100 + early-December card) ----------------
t_bi = find(5, 'bí'); t_ngu = find(5, 'ngủ'); t_nay = find(5, 'nảy'); t_ra = find(5, 'ra'); t_tao = find(5, 'tạo'); t_den = find(5, 'đến'); t_phan = find(5, 'phần')
stages = [('s1', 25, 'Ngủ nghỉ', 'trong đất khô', t_ngu), ('s2', 50, 'Nảy mầm', 'khi đủ nước', t_nay),
          ('s3', 75, 'Ra hoa', 'thời gian ngắn', t_ra), ('s4', 100, 'Tạo hạt', 'chờ mùa sau', t_tao)]
stage_html = ''.join(
    f'<div class="st" id="{sid}w">{ring(sid, 200, 10, center=f"<div class=pc id={sid}n>{p}%</div>")}<div class="sl">{lab}</div><div class="ss">{sub}</div></div>'
    for sid, p, lab, sub, _ in stages)
js5 = fade('#kick', 0.05) + wipe('#t5a', t_bi - 0.05) + wipe('#t5b', t_bi + 0.25)
for sid, p, lab, sub, t in stages:
    js5 += fade(f'#{sid}w', t - 0.25, 0.35) + fill(f'#{sid}a', p, t - 0.1, 0.6)
js5 += slide('#df', t_tao + 0.4, 0.45, 30) + slide('#dec', t_den - 0.15, 0.5, 40) + fill('#deca', 85, t_phan - 0.1, 1.2)
frames['05-context'] = frame('05-context', f"""
#t5 {{ position:absolute; left:64px; right:64px; top:356px; font-weight:900; font-size:66px; line-height:1.15; }}
#stg {{ position:absolute; left:40px; right:40px; top:560px; display:flex; justify-content:space-between; }}
.st {{ width:236px; display:flex; flex-direction:column; align-items:center; opacity:0; }}
.st .ring {{ position:relative; }}
.st .pc {{ font-weight:900; font-size:44px; color:#fff; }}
.st .sl {{ margin-top:18px; font-weight:800; font-size:31px; color:#FF5A1F; white-space:nowrap; }}
.st .ss {{ margin-top:4px; font-weight:500; font-size:22px; color:rgba(255,255,255,0.65); white-space:nowrap; }}
#df {{ left:64px; right:64px; top:930px; height:150px; padding:28px 36px; }}
#df .v {{ margin-top:8px; font-weight:800; font-size:34px; }}
#dec {{ left:64px; right:64px; top:1130px; height:300px; padding:36px 40px 36px 270px; border-color:rgba(255,68,56,0.55); }}
#dec .ring {{ left:34px; top:65px; }}
#dec .ring .ctr {{ font-weight:900; font-size:30px; color:#FF4438; }}
#dec .h {{ margin-top:10px; font-weight:900; font-size:46px; line-height:1.15; }}
#dec .s {{ margin-top:12px; font-weight:600; font-size:26px; line-height:1.3; color:rgba(255,255,255,0.78); }}
""", f"""
<div class="kick" id="kick"><span class="bar"></span>Chiến lược sinh tồn</div>
<div id="t5"><div class="ln"><span id="t5a">Hạt giống ngủ chờ mưa</span></div><div class="ln"><span id="t5b" class="o">qua nhiều mùa</span></div></div>
<div id="stg">{stage_html}</div>
<div class="card" id="df"><div class="lab">Người Chile gọi là</div><div class="v"><span class="o">"Desierto florido"</span> — sa mạc nở hoa</div></div>
<div class="card" id="dec">{ring('dec', 170, 10, color='#FF4438', center='T12')}<div class="lab">Đầu tháng 12/2026</div><div class="h">Mùa hoa đã qua đỉnh</div><div class="s">Phần lớn cánh đồng hoa qua thời kỳ nở rộ, hạt mới trở lại ngủ nghỉ</div></div>
""", js5)
sfx += [('whoosh-short.mp3', FS[4] - 0.1, 0.5, 0.3), ('click-soft.mp3', FS[4] + t_den - 0.15, 0.35, 0.3)]

# ---------------- 06 IMPACT (2 big rings: few weeks vs whole year) ----------------
t_suc = find(6, 'sức'); t_mot = find(6, 'một'); t_muoi = find(6, 'mười'); t_trong = find(6, 'trong', 1); t_muoi2 = find(6, 'mười', 1)
frames['06-impact'] = frame('06-impact', f"""
#t6 {{ position:absolute; left:64px; right:64px; top:356px; font-weight:900; font-size:60px; line-height:1.15; }}
#sub6 {{ position:absolute; left:64px; right:64px; top:520px; font-weight:600; font-size:27px; color:rgba(255,255,255,0.72); opacity:0; }}
.bw {{ position:absolute; top:600px; width:440px; display:flex; flex-direction:column; align-items:center; opacity:0; }}
#bwa {{ left:64px; }} #bwb {{ right:64px; }}
.bw .ring {{ position:relative; }}
.bw .ctr .n {{ font-weight:900; font-size:62px; line-height:1; letter-spacing:-0.02em; }}
.bw .ctr .u {{ margin-top:8px; font-weight:700; font-size:25px; color:rgba(255,255,255,0.75); }}
.bw .bl {{ margin-top:22px; font-weight:800; font-size:32px; text-align:center; line-height:1.2; }}
.bw .bs {{ margin-top:6px; font-weight:500; font-size:24px; color:rgba(255,255,255,0.65); text-align:center; }}
#x15 {{ position:absolute; left:50%; top:810px; margin-left:-64px; width:128px; height:128px; border-radius:50%; background:#FF5A1F; display:flex; flex-direction:column; align-items:center; justify-content:center; box-shadow:0 0 40px rgba(255,90,31,0.5); opacity:0; }}
#x15 .a {{ font-weight:900; font-size:40px; line-height:1; color:#0B0E14; }}
#x15 .b {{ font-weight:700; font-size:18px; color:#0B0E14; }}
#adv {{ left:64px; right:64px; top:1230px; height:210px; padding:30px 40px 30px 120px; }}
#adv .ic {{ position:absolute; left:40px; top:44px; width:0; height:0; border-left:26px solid transparent; border-right:26px solid transparent; border-bottom:46px solid #FF5A1F; }}
#adv .ic::after {{ content:"!"; position:absolute; left:-26px; width:52px; top:10px; text-align:center; font-weight:900; font-size:26px; color:#0B0E14; }}
#adv .s {{ margin-top:10px; font-weight:700; font-size:29px; line-height:1.3; }}
""", f"""
<div class="kick" id="kick"><span class="bar"></span>Tác động · du lịch</div>
<div id="t6"><div class="ln"><span id="t6a">Vài tuần mùa hoa</span></div><div class="ln"><span id="t6b">vượt <span class="o">cả một năm</span> khách</span></div></div>
<div id="sub6">Vườn quốc gia Llanos de Challe · theo NPR</div>
<div class="bw" id="bwa">{ring('ra', 400, 7, inner='#FF4438', center='<div class="n o">~15.000</div><div class="u">lượt khách</div>')}<div class="bl">Vài tuần mùa hoa</div><div class="bs">năm 2026</div></div>
<div class="bw" id="bwb">{ring('rb', 400, 7, color='#FFFFFF', center='<div class="n">~10.000</div><div class="u">lượt khách</div>')}<div class="bl">Cả năm</div><div class="bs">mức thông thường</div></div>
<div id="x15"><div class="a">×1,5</div><div class="b">lượt khách</div></div>
<div class="card" id="adv"><div class="ic"></div><div class="lab">Khuyến cáo bảo tồn</div><div class="s">Chỉ đi trên tuyến đường, lối đi quy định; tránh giẫm lên thực vật và lớp đất chứa hạt giống</div></div>
""", fade('#kick', 0.05) + wipe('#t6a', t_suc - 0.05) + wipe('#t6b', t_suc + 0.25) + fade('#sub6', t_mot)
    + fade('#bwa', t_muoi - 0.35, 0.4) + fill('#raa', 100, t_muoi - 0.2, 0.9) + fill('#rab', 50, t_muoi + 0.7, 0.6)
    + fade('#bwb', t_trong - 0.1, 0.4) + fill('#rba', 100, t_trong + 0.1, 0.9)
    + pop('#x15', t_muoi2 + 0.2, 0.45)
    + slide('#adv', t_muoi2 + 0.5, 0.45, 30))
sfx += [('whoosh-short.mp3', FS[5] - 0.1, 0.5, 0.3), ('pop.mp3', FS[5] + t_muoi2 + 0.2, 0.4, 0.3)]

# ---------------- 07 CTA (fixed brand layout, orange) ----------------
t_mon = find(7, 'món'); t_hay = find(7, 'hay'); t_tin = find(7, 'tín'); t_hay2 = find(7, 'hãy')
frames['07-cta'] = frame('07-cta', """
#root::before { content:""; position:absolute; inset:0; background:radial-gradient(80% 50% at 50% 38%, rgba(255,90,31,0.16), transparent 60%); }
.t-wrap { position:absolute; left:64px; right:64px; top:400px; text-align:center; }
.t-kicker { font-weight:700; font-size:28px; letter-spacing:0.26em; text-transform:uppercase; color:#FF5A1F; opacity:0; }
.t-head { margin-top:34px; font-weight:900; font-size:76px; line-height:1.14; color:#fff; }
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
""", """
<div class="t-wrap">
  <div class="t-kicker" id="t-kicker">Góc nhìn của bạn</div>
  <div class="t-head"><div class="ln"><span id="t-h1">Sa mạc nở hoa:</span></div><div class="ln"><span id="t-h2"><span class="o">món quà</span> hay <span class="r">đáng lo</span>?</span></div></div>
  <div class="t-sub" id="t-sub">Đợt nở hoa gắn với El Nino mạnh lên năm 2026</div>
  <div class="t-opts">
    <div class="t-opt up" id="t-o1"><div class="emo"></div><div class="olab">Món quà hiếm<br>của thiên nhiên</div></div>
    <div class="t-vs" id="t-vs">VS</div>
    <div class="t-opt down" id="t-o2"><div class="emo"></div><div class="olab">Tín hiệu khí hậu<br>bất thường</div></div>
  </div>
  <div class="t-cta" id="t-cta"><span class="ico"></span><span>Bình luận quan điểm của bạn</span></div>
</div>
<div class="t-sign" id="t-sign"><img class="m" src="public/logo.png" alt=""><span class="w">Tin Tức Số</span><span class="sp"></span><img class="b" src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></div>
""", f"""    tl.fromTo('#t-kicker',{{autoAlpha:0,y:-12}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0.05);
    tl.fromTo('#t-h1',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},0.2);
    tl.fromTo('#t-h2',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},0.4);
    tl.fromTo('#t-sub',{{autoAlpha:0,y:10}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0.9);
    tl.fromTo('#t-o1',{{autoAlpha:0,y:28,scale:0.92}},{{autoAlpha:1,y:0,scale:1,duration:0.42,ease:'back.out(1.5)'}},{t_mon - 0.1:.2f});
    tl.fromTo('#t-vs',{{autoAlpha:0,scale:0.5}},{{autoAlpha:1,scale:1,duration:0.3,ease:'back.out(2)'}},{t_hay - 0.05:.2f});
    tl.fromTo('#t-o2',{{autoAlpha:0,y:28,scale:0.92}},{{autoAlpha:1,y:0,scale:1,duration:0.42,ease:'back.out(1.5)'}},{t_tin - 0.1:.2f});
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


fix(3, 'Bảy,', '7,')
fix(3, 'Tám', '8')
fix(4, 'Quốc', 'quốc')
fix(4, 'km', 'km²')
fix(4, 'vuông.', '')
fix(6, 'mười', '15', 0)
fix(6, 'lăm', '')
fix(6, 'mười', '10', 1)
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


rnd = mulberry32(20261213)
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
<div id="brand-anchor"><div id="ba-source"><span class="dot"></span><span>Nguồn: Tuổi Trẻ</span></div><div id="ba-brand"><span class="mark"><img src="public/logo.png" alt=""></span><span class="word">Tin Tức Số</span><span class="sep"></span><span class="bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></span></div></div>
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
