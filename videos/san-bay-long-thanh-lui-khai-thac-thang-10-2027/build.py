#!/usr/bin/env python3
"""Build index.html + 7 frames for san-bay-long-thanh-lui-khai-thac-thang-10-2027 (style 8-icon-grid).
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
.hk-photo img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:55% 30%; }
.hk-scrim { position:absolute; inset:0; background:linear-gradient(180deg, rgba(11,14,20,0.10) 0%, rgba(11,14,20,0.25) 55%, rgba(11,14,20,0.99) 100%); }
.hk-credit { position:absolute; right:24px; top:720px; padding:5px 10px; border-radius:6px; background:rgba(11,14,20,0.78); font-weight:500; font-size:22px; color:rgba(255,255,255,0.9); }
.hk-panel { position:absolute; left:0; right:0; top:780px; bottom:0; background:#0B0E14; padding:52px 60px 80px; display:flex; flex-direction:column; align-items:flex-start; }
.hk-masthead { display:flex; align-items:center; gap:13px; margin-bottom:40px; opacity:0; }
.hk-logo { width:52px; height:52px; flex:none; } .hk-logo img { display:block; width:100%; height:100%; }
.hk-mw { font-weight:800; font-size:30px; letter-spacing:0.01em; color:#fff; }
.hk-sep { width:2px; height:34px; background:rgba(255,255,255,0.35); margin:0 6px; flex:none; }
.hk-bbh { width:48px; height:52px; flex:none; } .hk-bbh img { display:block; width:100%; height:100%; }
.hk-bbw { font-weight:700; font-size:26px; letter-spacing:0.01em; color:rgba(255,255,255,0.92); }
.hk-badge { display:inline-flex; align-items:center; gap:12px; padding:8px 18px 8px 8px; border-radius:100px; border:1.5px solid rgba(255,90,31,0.85); background:rgba(255,90,31,0.1); margin-bottom:44px; opacity:0; }
.hk-badge .rg { width:30px; height:30px; border-radius:50%; border:3px solid #FF5A1F; display:flex; align-items:center; justify-content:center; flex:none; }
.hk-badge .rg .dot { width:7px; height:7px; border-radius:50%; background:#FF5A1F; }
.hk-badge span.lbl { font-weight:500; font-size:22px; letter-spacing:0.03em; color:#fff; white-space:nowrap; }
.hk-name-wrap { overflow:hidden; }
.hk-name { font-weight:900; font-size:108px; line-height:1.16; letter-spacing:-0.02em; color:#FF5A1F; white-space:nowrap; }
.hk-name.w { color:#fff; }
.hk-tags { display:flex; flex-direction:column; gap:26px; margin-top:56px; }
.hk-tag { display:flex; align-items:center; font-weight:800; font-size:42px; line-height:1.2; color:#fff; opacity:0; }
.hk-tag.hot { color:#FF5A1F; }
.hk-tag .dot { display:inline-block; width:16px; height:16px; border-radius:50%; background:currentColor; margin-right:18px; flex:none; }
""", """
<div class="hk-photo"><img src="assets/img/article-hero.jpg" alt=""><div class="hk-scrim"></div></div>
<div class="hk-credit">Ảnh: Dân Trí</div>
<div class="hk-panel">
  <div class="hk-masthead"><div class="hk-logo"><img src="public/logo.png" alt=""></div><div class="hk-mw">Tin Tức Số</div><div class="hk-sep"></div><div class="hk-bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></div><div class="hk-bbw">Bot Bán Hàng</div></div>
  <div class="hk-badge"><span class="rg"><span class="dot"></span></span><span class="lbl">Nguồn: Dân Trí · 17/12/2026</span></div>
  <div class="hk-name-wrap"><div class="hk-name w" id="hk-name1">Sân bay</div></div>
  <div class="hk-name-wrap"><div class="hk-name" id="hk-name2">Long Thành</div></div>
  <div class="hk-tags">
    <div class="hk-tag" id="hk-t1"><span class="dot"></span>Lùi khai thác sang 10/2027</div>
    <div class="hk-tag hot" id="hk-t2"><span class="dot"></span>Thay vì mốc 24/12/2026</div>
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


# ---------------- style 8-icon-grid shared ----------------
GRIDCSS = """
.tile { position:absolute; background:#121724; border-radius:24px; border:1.5px solid rgba(255,255,255,0.10); box-shadow:0 0 40px rgba(255,90,31,0.14); opacity:0; overflow:hidden; }
.tile.hl { border-color:rgba(255,90,31,0.75); background:linear-gradient(180deg, rgba(255,90,31,0.16), #121724 70%); }
.tile.warn { border-color:rgba(255,68,56,0.75); background:linear-gradient(180deg, rgba(255,68,56,0.14), #121724 70%); }
.ic { width:76px; height:76px; } .ic svg { display:block; width:100%; height:100%; overflow:visible; }
.tnum { font-weight:900; line-height:1.0; letter-spacing:-0.02em; white-space:nowrap; }
.tlab { font-weight:600; color:rgba(255,255,255,0.78); line-height:1.3; }
.ttitle { font-weight:800; color:#fff; line-height:1.2; }
"""


def icon(name, color='#FF5A1F', sw=3.2):
    st = f'fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"'
    P = {
        'plane': f'<path d="M24 4c1.8 0 3 1.8 3 4v10l16 9v4l-16-5v10l5 4v3l-8-2-8 2v-3l5-4V26L5 31v-4l16-9V8c0-2.2 1.2-4 3-4z" fill="{color}"/>',
        'cal': f'<rect x="6" y="10" width="36" height="32" rx="5" {st}/><path d="M6 20h36M16 5v9M32 5v9" {st}/><rect x="14" y="27" width="7" height="6" rx="1" fill="{color}"/>',
        'calx': f'<rect x="6" y="10" width="36" height="32" rx="5" {st}/><path d="M6 20h36M16 5v9M32 5v9M18 26l12 11M30 26L18 37" {st}/>',
        'cone': f'<path d="M24 5L37 41H11z" {st}/><path d="M15 30h18M19 18h10" {st}/><path d="M6 42h36" {st}/>',
        'clock': f'<circle cx="24" cy="24" r="18" {st}/><path d="M24 13v12l8 5" {st}/>',
        'box': f'<path d="M24 5l17 9v20l-17 9-17-9V14z" {st}/><path d="M7 14l17 9 17-9M24 23v20" {st}/>',
        'list': f'<rect x="8" y="5" width="32" height="38" rx="5" {st}/><path d="M15 16l3 3 5-6M15 28l3 3 5-6M27 17h7M27 29h7" {st}/>',
        'warn': f'<path d="M24 5l20 36H4z" fill="{color}"/><rect x="22" y="17" width="4" height="13" rx="2" fill="#0B0E14"/><circle cx="24" cy="35" r="2.4" fill="#0B0E14"/>',
        'term': f'<path d="M4 40h40" {st}/><rect x="9" y="18" width="30" height="22" rx="3" {st}/><path d="M9 24h30M16 30h4M28 30h4M16 18c2-7 14-7 16 0" {st}/>',
        'tag': f'<path d="M6 8h17l19 19-15 15L8 23z" {st}/><circle cx="16" cy="17" r="3.2" fill="{color}"/>',
        'globe': f'<circle cx="24" cy="24" r="18" {st}/><ellipse cx="24" cy="24" rx="8" ry="18" {st}/><path d="M6 24h36" {st}/>',
        'flag': f'<path d="M10 43V6M10 7h26l-6 8 6 8H10" {st}/>',
    }
    return f'<div class="ic"><svg viewBox="0 0 48 48">{P[name]}</svg></div>'


# ---------------- 02 WHAT HAPPENED (image card + headline + 2 icon tiles: old date / new date) ----------------
t_lui = find(2, 'lùi'); t_de = find(2, 'đề'); t_dong = find(2, 'đồng'); t_ha = find(2, 'hạ')
frames['02-what'] = frame('02-what', GRIDCSS + """
#img2 { left:64px; right:64px; top:300px; height:540px; }
#img2 img { object-position:50% 45%; }
#src2 { position:absolute; left:64px; top:866px; font-weight:700; font-size:26px; color:rgba(255,255,255,0.85); opacity:0; }
#src2 small { font-weight:500; font-size:22px; color:rgba(255,255,255,0.6); margin-left:8px; }
#hd { position:absolute; left:64px; right:64px; top:930px; font-weight:900; font-size:56px; line-height:1.18; }
.dt { top:1150px; width:400px; height:290px; padding:28px 30px; display:flex; flex-direction:column; align-items:flex-start; }
#ta { left:64px; } #tb2 { right:64px; }
.dt .tnum { margin-top:18px; font-size:54px; }
.dt .tlab { margin-top:10px; font-size:26px; }
#ta .tnum { color:rgba(255,255,255,0.55); position:relative; }
#strike { position:absolute; left:-4px; right:-4px; top:50%; height:6px; border-radius:3px; background:#FF4438; transform-origin:0 50%; transform:scaleX(0); }
#tb2 .tnum { color:#FF5A1F; }
#arr { position:absolute; left:504px; top:1270px; width:72px; height:48px; opacity:0; }
#arr::before { content:""; position:absolute; left:0; top:20px; width:50px; height:8px; border-radius:4px; background:#FF5A1F; }
#arr::after { content:""; position:absolute; right:6px; top:10px; width:22px; height:22px; border-top:8px solid #FF5A1F; border-right:8px solid #FF5A1F; transform:rotate(45deg); }
""", f"""
<div class="imgcard" id="img2"><img src="assets/img/article-hero.jpg" alt=""><div class="credit">Ảnh: Dân Trí</div></div>
<div id="src2">Theo Dân Trí<small>báo cáo của Bộ Xây dựng gửi Chính phủ</small></div>
<div id="hd"><div class="ln"><span id="h1">Bộ Xây dựng: lùi mốc giúp</span></div><div class="ln"><span id="h2"><span class="o">đồng bộ</span> công trình và kết nối</span></div></div>
<div class="tile dt" id="ta">{icon('calx', '#FF4438')}<div class="tnum"><span>24/12/2026</span><span id="strike"></span></div><div class="tlab">Mốc ban đầu (ACV)</div></div>
<div id="arr"></div>
<div class="tile dt hl" id="tb2">{icon('plane')}<div class="tnum">10/2027</div><div class="tlab">Mốc đề xuất mới</div></div>
""", slide('#img2', 0.1, 0.6, 50) + fade('#src2', 0.4)
    + wipe('#h1', 0.6) + wipe('#h2', 0.85)
    + slide('#ta', t_lui - 0.15, 0.45, 40)
    + f"    tl.fromTo('#strike',{{scaleX:0}},{{scaleX:1,duration:0.35,ease:'power2.out'}},{t_lui + 0.35:.2f});\n"
    + fade('#arr', t_de - 0.1, 0.3, -20, 0)
    + slide('#tb2', t_de, 0.45, 40)
    + f"    tl.fromTo('#tb2',{{boxShadow:'0 0 40px rgba(255,90,31,0.14)'}},{{boxShadow:'0 0 70px rgba(255,90,31,0.45)',duration:0.5,yoyo:true,repeat:1,ease:'sine.inOut'}},{t_dong:.2f});\n"
    + "    tl.to('#img2 img',{scale:1.07,duration:8,ease:'none'},0.2);\n")
sfx += [('whoosh-short.mp3', FS[1] - 0.1, 0.5, 0.3), ('pop.mp3', FS[1] + t_lui - 0.1, 0.4, 0.22), ('pop.mp3', FS[1] + t_de, 0.4, 0.25)]

# ---------------- 03 KEY FACTS (3x1 icon cells) ----------------
t_chua = find(3, 'chưa'); t_chuyen = find(3, 'chuyến'); t_gan = find(3, 'gắn')
FACTS = [('cone', 'Một số hạng mục chưa hoàn thành', 'Chủ yếu thuộc dự án thành phần 3 do ACV làm chủ đầu tư', ''),
         ('plane', 'Chuyến bay nội địa khai thác trước', 'Dự kiến từ tháng 10/2027', 'hl'),
         ('cal', 'Gắn với lịch bay mùa đông 2027-2028', 'Quốc tế: nghiệm thu giai đoạn 1 rồi mời các hãng khảo sát', '')]
cells = "".join(
    f'<div class="tile fc {c}" id="fc{k}" style="top:{390 + k * 350}px">{icon(ic)}<div class="fx"><div class="ttitle">{t}</div><div class="tlab">{s}</div></div></div>'
    for k, (ic, t, s, c) in enumerate(FACTS))
frames['03-facts'] = frame('03-facts', GRIDCSS + """
.fc { left:64px; right:64px; height:320px; padding:0 44px; display:flex; align-items:center; gap:40px; }
.fc .ic { width:110px; height:110px; flex:none; padding:16px; border-radius:24px; background:rgba(255,90,31,0.10); border:1.5px solid rgba(255,90,31,0.35); box-sizing:border-box; }
.fc .ttitle { font-size:44px; }
.fc .tlab { margin-top:14px; font-size:28px; }
""", f"""
<div class="kick" id="kick"><span class="bar"></span>Vì sao lùi mốc</div>
{cells}
""", fade('#kick', 0.05) + slide('#fc0', 0.25, 0.5, 50)
    + f"    tl.fromTo('#fc0 .ic',{{scale:0.6}},{{scale:1,duration:0.5,ease:'back.out(2)'}},{t_chua:.2f});\n"
    + slide('#fc1', t_chuyen - 0.1, 0.5, 50) + slide('#fc2', t_gan - 0.1, 0.5, 50))
sfx += [('whoosh-short.mp3', FS[2] - 0.1, 0.5, 0.25), ('pop.mp3', FS[2] + t_chuyen - 0.05, 0.4, 0.22), ('pop.mp3', FS[2] + t_gan - 0.05, 0.4, 0.22)]

# ---------------- 04 DATA MOMENT (big center tile 34 + 2 side tiles + proportion bar + VN airlines tile) ----------------
t_34 = find(4, '34'); t_24 = find(4, '24'); t_10 = find(4, '10'); t_hoac = find(4, 'hoặc')
frames['04-data'] = frame('04-data', GRIDCSS + """
#c34 { left:344px; top:380px; width:392px; height:540px; display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; }
#c34 .tnum { font-size:220px; color:#FF5A1F; margin-top:10px; }
#c34 .tlab { font-size:30px; margin-top:6px; padding:0 20px; }
.sd { top:450px; width:260px; height:400px; display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; padding:0 14px; }
.sd .ic { width:60px; height:60px; }
.sd .tnum { font-size:104px; margin-top:16px; }
.sd .tlab { font-size:25px; margin-top:12px; }
#s24 { left:64px; } #s10 { right:64px; }
#s24 .tnum { color:#fff; } #s10 .tnum { color:rgba(255,255,255,0.8); }
#pb { position:absolute; left:64px; right:64px; top:975px; opacity:0; }
#pb .lab { margin-bottom:16px; }
#pbar { position:relative; height:54px; border-radius:14px; background:rgba(255,255,255,0.06); overflow:hidden; }
#pa { position:absolute; left:0; top:0; bottom:0; width:70.6%; background:linear-gradient(90deg,#FF5A1F,#FF7A45); transform-origin:0 50%; transform:scaleX(0); }
#pc { position:absolute; left:70.6%; right:0; top:0; bottom:0; background:rgba(255,255,255,0.32); transform-origin:0 50%; transform:scaleX(0); border-left:4px solid #0B0E14; }
.pl { display:flex; justify-content:space-between; margin-top:14px; font-weight:700; font-size:26px; }
#pl1 { opacity:0; color:#FF5A1F; } #pl2 { opacity:0; color:rgba(255,255,255,0.8); }
#vn { left:64px; right:64px; top:1190px; height:250px; padding:30px 40px; display:flex; align-items:center; gap:34px; }
#vn .ic { width:84px; height:84px; flex:none; }
#vn .ttitle { font-size:38px; }
#vn .tlab { margin-top:10px; font-size:27px; }
""", f"""
<div class="kick" id="kick"><span class="bar"></span>Tham vấn hãng bay</div>
<div class="tile sd" id="s24">{icon('cal')}<div class="tnum" id="n24">24</div><div class="tlab">hãng từ mùa đông 2027-2028</div></div>
<div class="tile hl" id="c34">{icon('globe')}<div class="tnum" id="n34">0</div><div class="tlab">hãng hàng không nước ngoài muốn chuyển sang Long Thành</div></div>
<div class="tile sd" id="s10">{icon('cal', 'rgba(255,255,255,0.75)')}<div class="tnum" id="n10">10</div><div class="tlab">hãng từ hè 2028 hoặc muộn hơn</div></div>
<div id="pb"><div class="lab">Thời điểm muốn chuyển · 34 hãng</div><div id="pbar"><div id="pa"></div><div id="pc"></div></div><div class="pl"><span id="pl1">24 hãng · 71%</span><span id="pl2">10 hãng · 29%</span></div></div>
<div class="tile" id="vn">{icon('flag')}<div><div class="ttitle">3 hãng bay Việt Nam</div><div class="tlab">Vietnam Airlines, Vietjet Air, Vietravel Airlines kiến nghị lùi khai thác sang sau năm 2026</div></div></div>
""", fade('#kick', 0.05) + pop('#c34', t_34 - 0.25, 0.5)
    + count('#n34', 0, 34, t_34 - 0.05, 0.8, 'int')
    + fade('#pb', t_24 - 0.3, 0.35, 0, 10)
    + slide('#s24', t_24 - 0.1, 0.45, 0, -40)
    + f"    tl.fromTo('#pa',{{scaleX:0}},{{scaleX:1,duration:0.7,ease:'power2.out'}},{t_24:.2f});\n" + fade('#pl1', t_24 + 0.4, 0.3, 0, 8)
    + slide('#s10', t_10 - 0.1, 0.45, 0, 40)
    + f"    tl.fromTo('#pc',{{scaleX:0}},{{scaleX:1,duration:0.5,ease:'power2.out'}},{t_10:.2f});\n" + fade('#pl2', t_10 + 0.3, 0.3, 0, 8)
    + slide('#vn', t_hoac - 0.2, 0.5, 40))
sfx += [('whoosh-short.mp3', FS[3] - 0.1, 0.5, 0.25), ('impact-bass-1.mp3', FS[3] + t_34 - 0.2, 0.6, 0.25),
        ('pop.mp3', FS[3] + t_24, 0.4, 0.2), ('pop.mp3', FS[3] + t_10, 0.4, 0.2)]

# ---------------- 05 CONTEXT (2x2 readiness dashboard) ----------------
t_can = find(5, 'cần'); t_chuan = find(5, 'chuẩn'); t_55 = find(5, '55'); t_chi = find(5, 'chỉ'); t_qt = find(5, 'quốc')
CTX = [('clock', '6-12 tháng', 'Hãng bay chuẩn bị đường bay, dịch vụ mặt đất, bán vé', '', 'o'),
       ('box', '~12 tháng', 'Logistics hàng hoá chuẩn bị, đánh giá kỹ thuật', '', ''),
       ('list', '55 kịch bản', 'Thử nghiệm chuẩn bị khai thác, 3 đợt từ tháng 9 đến 12', '', 'o'),
       ('warn', '~3 tháng', 'thử tích hợp nếu mở ngay tháng 12, chưa có chuyến bay thực tế', 'warn', 'r')]
POS = [(64, 390), (556, 390), (64, 900), (556, 900)]
ctiles = "".join(
    f'<div class="tile cx {c}" id="cx{k}" style="left:{POS[k][0]}px;top:{POS[k][1]}px">{icon(ic, "#FF4438" if c == "warn" else "#FF5A1F")}<div class="tnum {nc}">{n}</div><div class="tlab">{s}</div></div>'
    for k, (ic, n, s, c, nc) in enumerate(CTX))
frames['05-context'] = frame('05-context', GRIDCSS + """
.cx { width:460px; height:470px; padding:40px 34px; display:flex; flex-direction:column; align-items:flex-start; }
.cx .ic { width:84px; height:84px; }
.cx .tnum { margin-top:34px; font-size:62px; }
.cx .tlab { margin-top:18px; font-size:28px; }
#intl { position:absolute; left:64px; right:64px; top:1400px; display:flex; align-items:center; justify-content:center; gap:16px; font-weight:700; font-size:30px; color:rgba(255,255,255,0.9); opacity:0; }
#intl b { color:#FF5A1F; font-weight:900; }
""", f"""
<div class="kick" id="kick"><span class="bar"></span>Điều kiện sẵn sàng</div>
{ctiles}
<div id="intl">Kinh nghiệm quốc tế: thử nghiệm <b>6-12 tháng</b></div>
""", fade('#kick', 0.05) + pop('#cx0', t_can - 0.1, 0.45) + pop('#cx1', t_chuan - 0.1, 0.45)
    + pop('#cx2', t_55 - 0.15, 0.45) + pop('#cx3', t_chi - 0.15, 0.45)
    + fade('#intl', t_qt - 0.1, 0.4, 0, 14))
sfx += [('whoosh-short.mp3', FS[4] - 0.1, 0.5, 0.25), ('pop.mp3', FS[4] + t_55 - 0.1, 0.4, 0.2), ('click-soft.mp3', FS[4] + t_chi - 0.1, 0.3, 0.3)]

# ---------------- 06 IMPACT (evidence image + 2 big tiles + price strip; smash-cut at "Thông tư") ----------------
t_25 = find(6, '25'); t_thong = find(6, 'thông'); t_50 = find(6, '50%'); t_gia = find(6, 'giá', 1); t_usd = find(6, '25', 1)
frames['06-impact'] = frame('06-impact', GRIDCSS + """
#img6 { left:64px; right:64px; top:300px; height:400px; }
#img6 img { object-position:50% 50%; }
.bt { top:740px; width:460px; height:430px; padding:36px 34px; display:flex; flex-direction:column; align-items:flex-start; }
#b1 { left:64px; } #b2 { right:64px; }
.bt .ic { width:92px; height:92px; }
.bt .tnum { margin-top:28px; font-size:84px; color:#FF5A1F; }
.bt .tnum small { font-size:44px; font-weight:800; }
.bt .tlab { margin-top:16px; font-size:28px; }
#ps { left:64px; right:64px; top:1210px; height:230px; padding:26px 40px; }
#ps .lab { font-size:22px; }
#ps .row2 { display:flex; margin-top:18px; }
#ps .pc { flex:1; }
#ps .pc + .pc { border-left:1.5px solid rgba(255,255,255,0.12); padding-left:40px; }
#ps .pv { font-weight:900; font-size:56px; line-height:1.05; }
#ps .pk { margin-top:6px; font-weight:600; font-size:25px; color:rgba(255,255,255,0.7); }
#ps .note { position:absolute; right:40px; top:26px; font-weight:500; font-size:20px; color:rgba(255,255,255,0.55); }
""", f"""
<div class="imgcard" id="img6"><img src="assets/img/article-2.jpg" alt=""><div class="credit">Ảnh: Dân Trí</div></div>
<div class="tile bt hl" id="b1">{icon('term')}<div class="tnum">25 <small>triệu</small></div><div class="tlab">khách/năm · công suất thiết kế giai đoạn 1</div></div>
<div class="tile bt" id="b2">{icon('tag')}<div class="tnum">-50%</div><div class="tlab">giá cất hạ cánh 24 tháng đầu (Thông tư 23/2026)</div></div>
<div class="tile" id="ps"><div class="lab">Giá phục vụ hành khách tại Long Thành</div><div class="note">chưa gồm VAT</div>
<div class="row2"><div class="pc" id="pc1"><div class="pv">90.909 đ</div><div class="pk">mỗi khách nội địa</div></div><div class="pc" id="pc2"><div class="pv" id="usd">25 USD</div><div class="pk">mỗi khách quốc tế</div></div></div></div>
""", slide('#img6', 0.1, 0.55, 40) + "    tl.to('#img6 img',{scale:1.07,duration:10,ease:'none'},0.2);\n"
    + slide('#b1', t_25 - 0.25, 0.5, 50)
    + f"    tl.fromTo('#cutflash',{{opacity:0}},{{opacity:0.55,duration:0.05,ease:'none'}},{t_thong:.2f});\n"
    + f"    tl.to('#cutflash',{{opacity:0,duration:0.16,ease:'power1.in'}},{t_thong + 0.05:.2f});\n"
    + f"    tl.fromTo('#content',{{scale:1}},{{scale:0.986,duration:0.06,ease:'power1.out'}},{t_thong:.2f});\n"
    + f"    tl.to('#content',{{scale:1,duration:0.14,ease:'power2.out'}},{t_thong + 0.061:.2f});\n"
    + slide('#b2', t_thong + 0.05, 0.5, 50)
    + f"    tl.fromTo('#b2 .tnum',{{scale:0.8}},{{scale:1,duration:0.45,ease:'back.out(2)'}},{t_50 - 0.05:.2f});\n"
    + slide('#ps', t_gia - 0.2, 0.5, 40)
    + f"    tl.to('#usd',{{color:'#FF5A1F',duration:0.25,ease:'none'}},{t_usd - 0.05:.2f});\n")
sfx += [('whoosh-short.mp3', FS[5] - 0.1, 0.5, 0.25), ('pop.mp3', FS[5] + t_25 - 0.2, 0.4, 0.2),
        ('click-soft.mp3', FS[5] + t_thong, 0.3, 0.35), ('pop.mp3', FS[5] + t_gia - 0.1, 0.4, 0.2)]

# ---------------- 07 CTA (fixed brand layout, orange) ----------------
t_bao = find(7, 'chuẩn'); t_hay = find(7, 'hay'); t_khep = find(7, 'chậm'); t_hay2 = find(7, 'hãy')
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
  <div class="t-head"><div class="ln"><span id="t-h1">Lùi mốc Long Thành:</span></div><div class="ln"><span id="t-h2"><span class="o">chuẩn bị kỹ</span> hay <span class="r">chậm trễ</span>?</span></div></div>
  <div class="t-sub" id="t-sub">Mốc đề xuất mới: tháng 10/2027</div>
  <div class="t-opts">
    <div class="t-opt up" id="t-o1"><div class="emo"></div><div class="olab">Chuẩn bị kỹ,<br>vận hành an toàn</div></div>
    <div class="t-vs" id="t-vs">VS</div>
    <div class="t-opt down" id="t-o2"><div class="emo"></div><div class="olab">Chậm trễ<br>đáng lo ngại</div></div>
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


fix(3, 'ba.', '3.')
fix(6, 'một', '1')
fix(7, 'lùi', 'Lùi')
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


rnd = mulberry32(20261218)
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
<div id="brand-anchor"><div id="ba-source"><span class="dot"></span><span>Nguồn: Dân Trí</span></div><div id="ba-brand"><span class="mark"><img src="public/logo.png" alt=""></span><span class="word">Tin Tức Số</span><span class="sep"></span><span class="bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></span></div></div>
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
