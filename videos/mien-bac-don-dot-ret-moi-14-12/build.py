#!/usr/bin/env python3
"""Build index.html + 7 frames for mien-bac-don-dot-ret-moi-14-12 (style 5-map-and-geo).
Timing = real Vbee voice durations (ffprobe) + ElevenLabs STT word timestamps.
Map outline: Natural Earth 50m (world-atlas via registry block `world-map`), cropped to northern Viet Nam
+ Gulf of Tonkin only (101.8–109.8°E) — concept graphic, no neighbour labels."""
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
PADS = [PAD] * 6 + [1.4]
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


# ---------------- map projection ----------------
GEO = json.load(open('assets/data/map-north.json'))
LON0, LON1, LAT0, LAT1 = 101.8, 109.8, 15.8, 23.6


def merc(lat):
    return math.asinh(math.tan(math.radians(lat)))


def map_dims(W):
    return W, round(W * (merc(LAT1) - merc(LAT0)) / math.radians(LON1 - LON0))


def P(lon, lat, W):
    _, H = map_dims(W)
    x = (lon - LON0) / (LON1 - LON0) * W
    y = (merc(LAT1) - merc(lat)) / (merc(LAT1) - merc(LAT0)) * H
    return round(x, 1), round(y, 1)


def ring_path(ring, W):
    pts = [P(x, y, W) for x, y in ring]
    return 'M' + 'L'.join(f'{a:.1f},{b:.1f}' for a, b in pts) + 'Z'


def map_svg(W, cls, extra=''):
    _, H = map_dims(W)
    others = ''.join(f'<path d="{ring_path(r, W)}"/>' for k in ('CN', 'LA', 'TH', 'KH') for r in GEO[k])
    vn = ''.join(f'<path d="{ring_path(r, W)}"/>' for r in GEO['VN'])
    return (f'<svg data-layout-allow-overflow class="{cls}" viewBox="0 0 {W} {H}" width="{W}" height="{H}" style="overflow:hidden">'
            f'<g class="m-oth" fill="rgba(255,255,255,0.035)" stroke="rgba(255,255,255,0.16)" stroke-width="1.2">{others}</g>'
            f'<g class="m-vn" fill="rgba(255,90,31,0.10)" stroke="rgba(255,90,31,0.75)" stroke-width="2.2" stroke-linejoin="round">{vn}</g>'
            f'{extra}</svg>')


# places (lon, lat)
HN = (105.85, 21.03)
DBB = (106.75, 21.75)
NUI = (105.95, 22.65)
TBB = (103.55, 21.55)
THA = (105.65, 19.85)
HUE = (107.58, 16.46)
GULF = (107.55, 20.25)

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
.mapbox { position:absolute; opacity:0; }
.mapbox svg { display:block; }
.glow { position:absolute; border-radius:50%; transform:translate(-50%,-50%) scale(0); background:radial-gradient(circle, rgba(255,90,31,0.55), rgba(255,90,31,0.18) 45%, transparent 70%); }
.glow.r { background:radial-gradient(circle, rgba(255,68,56,0.55), rgba(255,68,56,0.16) 45%, transparent 70%); }
.mlab { position:absolute; white-space:nowrap; font-weight:800; font-size:26px; color:#fff; text-shadow:0 2px 10px rgba(0,0,0,0.9); opacity:0; }
.mlab small { display:block; font-weight:600; font-size:21px; color:rgba(255,255,255,0.72); }
.gpin { position:absolute; width:22px; height:22px; margin:-11px 0 0 -11px; border-radius:50%; background:#FF5A1F; box-shadow:0 0 0 6px rgba(255,90,31,0.28); opacity:0; }
.pinico { display:inline-block; position:relative; width:22px; height:22px; flex:none; border-radius:50% 50% 50% 0; transform:rotate(-45deg); background:#FF5A1F; }
.pinico::after { content:""; position:absolute; left:7px; top:7px; width:8px; height:8px; border-radius:50%; background:#0B0E14; }
.lab { font-weight:700; font-size:24px; letter-spacing:0.16em; text-transform:uppercase; color:rgba(255,255,255,0.6); }
.o { color:#FF5A1F; } .r { color:#FF4438; }
.ln { overflow:hidden; } .ln > span { display:block; }
.arrow path { fill:none; stroke:#FFFFFF; stroke-width:5; stroke-linecap:round; opacity:0.0; }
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


def slide(sel, t, d=0.5, y=60, x=0):
    return f"    tl.fromTo('{sel}',{{autoAlpha:0,x:{x},y:{y},scale:0.97}},{{autoAlpha:1,x:0,y:0,scale:1,duration:{d},ease:'power3.out'}},{max(0.05, t):.2f});\n"


def glow(sel, t, d=0.6):
    return f"    tl.fromTo('{sel}',{{scale:0,autoAlpha:0}},{{scale:1,autoAlpha:1,duration:{d},ease:'power2.out'}},{max(0.05, t):.2f});\n"


def draw(sel, t, d=0.9):
    """SVG path with pathLength=1: hidden by CSS opacity 0 + dashoffset 1 → visible & drawn"""
    return (f"    tl.set('{sel}',{{strokeDasharray:1,strokeDashoffset:1}},0);\n"
            f"    tl.fromTo('{sel}',{{opacity:0,strokeDashoffset:1}},{{opacity:0.9,strokeDashoffset:0,duration:{d},ease:'power2.inOut',immediateRender:false}},{max(0.05, t):.2f});\n")


def place(W, ox, oy, pt):
    x, y = P(pt[0], pt[1], W)
    return ox + x, oy + y


frames = {}
sfx = []

# ---------------- 01 HOOK (fixed brand layout + Bot Bán Hàng masthead) ----------------
frames['01-hook'] = frame('01-hook', """
#root { background:#0B0E14; }
.hk-photo { position:absolute; left:0; right:0; top:0; height:800px; overflow:hidden; background:#05070c; }
.hk-photo img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:42% 40%; }
.hk-scrim { position:absolute; inset:0; background:linear-gradient(180deg, rgba(11,14,20,0.10) 0%, rgba(11,14,20,0.30) 55%, rgba(11,14,20,0.99) 100%); }
.hk-credit { position:absolute; right:24px; top:700px; padding:5px 10px; border-radius:6px; background:rgba(11,14,20,0.78); font-weight:500; font-size:22px; color:rgba(255,255,255,0.9); }
.hk-panel { position:absolute; left:0; right:0; top:760px; bottom:0; background:#0B0E14; padding:52px 60px 80px; display:flex; flex-direction:column; align-items:flex-start; }
.hk-masthead { display:flex; align-items:center; gap:13px; margin-bottom:38px; opacity:0; }
.hk-logo { width:52px; height:52px; flex:none; } .hk-logo img { display:block; width:100%; height:100%; }
.hk-mw { font-weight:800; font-size:30px; letter-spacing:0.01em; color:#fff; }
.hk-sep { width:2px; height:34px; background:rgba(255,255,255,0.35); margin:0 6px; flex:none; }
.hk-bbh { width:48px; height:52px; flex:none; } .hk-bbh img { display:block; width:100%; height:100%; }
.hk-bbw { font-weight:700; font-size:26px; letter-spacing:0.01em; color:rgba(255,255,255,0.92); }
.hk-badge { display:inline-flex; align-items:center; gap:12px; padding:8px 18px 8px 8px; border-radius:100px; border:1.5px solid rgba(255,90,31,0.85); background:rgba(255,90,31,0.1); margin-bottom:44px; opacity:0; }
.hk-badge .ring { width:30px; height:30px; border-radius:50%; border:3px solid #FF5A1F; display:flex; align-items:center; justify-content:center; flex:none; }
.hk-badge .ring .dot { width:7px; height:7px; border-radius:50%; background:#FF5A1F; }
.hk-badge span.lbl { font-weight:500; font-size:22px; letter-spacing:0.03em; color:#fff; white-space:nowrap; }
.hk-name-wrap { overflow:hidden; }
.hk-name-wrap + .hk-name-wrap { margin-top:2px; }
.hk-name { font-weight:900; font-size:128px; line-height:1.22; letter-spacing:-0.02em; color:#FF5A1F; white-space:nowrap; }
.hk-name.w { color:#fff; }
.hk-tags { display:flex; flex-direction:column; gap:20px; margin-top:52px; }
.hk-tag { display:flex; align-items:center; font-weight:800; font-size:44px; line-height:1.2; color:#fff; opacity:0; }
.hk-tag.warn { color:#FF6B4A; }
.hk-tag .dot { display:inline-block; width:16px; height:16px; border-radius:50%; background:currentColor; margin-right:18px; flex:none; }
""", """
<div class="hk-photo"><img src="assets/img/article-hero.jpg" alt=""><div class="hk-scrim"></div></div>
<div class="hk-credit">Ảnh: Tuổi Trẻ</div>
<div class="hk-panel">
  <div class="hk-masthead"><div class="hk-logo"><img src="public/logo.png" alt=""></div><div class="hk-mw">Tin Tức Số</div><div class="hk-sep"></div><div class="hk-bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></div><div class="hk-bbw">Bot Bán Hàng</div></div>
  <div class="hk-badge"><span class="ring"><span class="dot"></span></span><span class="lbl">Nguồn: Tuổi Trẻ · 12/12/2026</span></div>
  <div class="hk-name-wrap"><div class="hk-name w" id="hk-name1">Miền Bắc</div></div>
  <div class="hk-name-wrap"><div class="hk-name" id="hk-name2">đón rét mới</div></div>
  <div class="hk-tags">
    <div class="hk-tag" id="hk-t1"><span class="dot"></span>Rét trở lại từ sáng 14/12</div>
    <div class="hk-tag warn" id="hk-t2"><span class="dot"></span>Vùng núi cao dưới 14°C</div>
  </div>
</div>
""", """
    tl.fromTo('.hk-photo',{autoAlpha:0.5,scale:1.12},{autoAlpha:1,scale:1,duration:1.0,ease:'power2.out'},0);
    tl.fromTo('.hk-panel',{y:48},{y:0,duration:0.55,ease:'power3.out'},0.1);
    tl.fromTo('.hk-masthead',{autoAlpha:0,y:14},{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'},0.3);
    tl.fromTo('.hk-badge',{autoAlpha:0,scale:0.9},{autoAlpha:1,scale:1,duration:0.36,ease:'back.out(1.7)'},0.52);
    tl.fromTo('#hk-name1',{yPercent:118},{yPercent:0,duration:0.65,ease:'power4.out'},0.8);
    tl.fromTo('#hk-name2',{yPercent:118},{yPercent:0,duration:0.65,ease:'power4.out'},0.94);
    tl.fromTo('#hk-t1',{autoAlpha:0,x:-18},{autoAlpha:1,x:0,duration:0.36,ease:'power2.out'},1.68);
    tl.fromTo('#hk-t2',{autoAlpha:0,x:-18},{autoAlpha:1,x:0,duration:0.36,ease:'power2.out'},1.92);
""")
sfx += [('impact-bass-1.mp3', 0.32, 0.6, 0.35)]

# ---------------- 02 WHAT HAPPENED (image card + location pin + timeline chips) ----------------
t_theo = find(2, 'theo'); t_trung = find(2, 'trung'); t_khoi = find(2, 'khối'); t_gio = find(2, 'gió'); t_sap = find(2, 'sắp')
frames['02-what'] = frame('02-what', """
#img2 { left:64px; right:64px; top:360px; height:560px; }
#img2 img { object-position:50% 30%; }
#loc { position:absolute; left:92px; top:858px; display:flex; align-items:center; gap:12px; padding:10px 20px 10px 16px; border-radius:100px; background:rgba(11,14,20,0.86); border:1.5px solid rgba(255,90,31,0.8); font-weight:700; font-size:26px; opacity:0; }
#ag { position:absolute; left:64px; right:64px; top:980px; font-weight:600; font-size:28px; line-height:1.35; color:rgba(255,255,255,0.78); opacity:0; }
#hd { position:absolute; left:64px; right:64px; top:1040px; font-weight:900; font-size:66px; line-height:1.16; }
#chips { position:absolute; left:64px; right:64px; top:1300px; display:flex; gap:18px; }
.ch { flex:1; padding:20px 18px 22px; border-radius:18px; background:#121724; border:1.5px solid rgba(255,255,255,0.1); opacity:0; }
.ch .d { font-weight:700; font-size:22px; letter-spacing:0.12em; color:rgba(255,255,255,0.6); }
.ch .v { margin-top:8px; font-weight:900; font-size:38px; line-height:1.1; }
.ch.hot { border-color:rgba(255,90,31,0.7); }
.ch.cold { border-color:rgba(255,255,255,0.45); background:rgba(255,255,255,0.06); }
""", f"""
<div class="kick" id="kick"><span class="bar"></span>Dự báo mới · chiều 12/12</div>
<div class="imgcard" id="img2"><img src="assets/img/article-2.jpg" alt=""><div class="credit">Ảnh: Dân Trí</div></div>
<div id="loc"><span class="pinico"></span>Miền Bắc · Việt Nam</div>
<div id="ag">Trung tâm Dự báo Khí tượng Thủy văn quốc gia</div>
<div id="hd"><div class="ln"><span id="h1"><span class="o">Gió mùa đông bắc</span></span></div><div class="ln"><span id="h2">sắp tăng cường</span></div><div class="ln"><span id="h3">xuống miền Bắc</span></div></div>
<div id="chips">
  <div class="ch" id="c1"><div class="d">12/12 · BẮC BỘ</div><div class="v">20–23°C</div></div>
  <div class="ch hot" id="c2"><div class="d">13/12 · CAO NHẤT</div><div class="v o">23–26°C</div></div>
  <div class="ch cold" id="c3"><div class="d">TỪ 14/12</div><div class="v">Rét trở lại</div></div>
</div>
""", fade('#kick', 0.1) + slide('#img2', 0.15, 0.6, 50)
    + f"    tl.fromTo('#loc',{{autoAlpha:0,scale:0.7}},{{autoAlpha:1,scale:1,duration:0.4,ease:'back.out(2)'}},{t_theo + 0.5:.2f});\n"
    + fade('#ag', t_trung - 0.1) + wipe('#h1', t_khoi - 0.1) + wipe('#h2', t_sap - 0.15) + wipe('#h3', t_sap + 0.2)
    + slide('#c1', t_sap + 0.4, 0.4, 30) + slide('#c2', t_sap + 0.6, 0.4, 30) + slide('#c3', t_sap + 0.8, 0.4, 30)
    + "    tl.to('#img2 img',{scale:1.06,duration:7,ease:'none'},0.2);\n")
sfx += [('whoosh-short.mp3', FS[1] - 0.1, 0.5, 0.3)]

# ---------------- 03 KEY FACTS (map behind + 3 fact cards with pins) ----------------
W3 = 720; _, H3 = map_dims(W3); OX3, OY3 = 180, 320
p_dbb = place(W3, OX3, OY3, DBB); p_tha = place(W3, OX3, OY3, THA); p_tbb = place(W3, OX3, OY3, TBB)
p_hn = place(W3, OX3, OY3, HN); p_hue = place(W3, OX3, OY3, HUE)
# cold-air arrows from the north-east into Đông Bắc Bộ (concept graphic)
a1 = P(109.4, 23.4, W3); a1e = P(107.0, 22.0, W3); a2 = P(109.6, 22.3, W3); a2e = P(107.4, 21.1, W3)
arrows3 = (f'<g class="arrow"><path id="ar1" pathLength="1" d="M{a1[0]},{a1[1]} Q{a1[0]-60},{a1[1]+70} {a1e[0]},{a1e[1]}"/>'
           f'<path id="ar2" pathLength="1" d="M{a2[0]},{a2[1]} Q{a2[0]-70},{a2[1]+60} {a2e[0]},{a2e[1]}"/></g>')
t_dong = find(3, 'đông'); t_thanh = find(3, 'thanh'); t_tay = find(3, 'tây'); t_ha = find(3, 'hà'); t_tu = find(3, 'từ'); t_dong2 = find(3, 'dông')
frames['03-facts'] = frame('03-facts', f"""
#map3 {{ left:{OX3}px; top:{OY3}px; }}
#band {{ position:absolute; left:{(p_tha[0]+p_hue[0])/2-110:.0f}px; top:{p_tha[1]-20:.0f}px; width:220px; height:{p_hue[1]-p_tha[1]+60:.0f}px; border-radius:50%; background:radial-gradient(ellipse, rgba(255,68,56,0.5), rgba(255,68,56,0.16) 50%, transparent 72%); transform:rotate(-22deg); opacity:0; }}
#coldtag {{ position:absolute; left:660px; top:340px; white-space:nowrap; font-weight:800; font-size:24px; letter-spacing:0.14em; color:#fff; opacity:0; }}
.fc {{ position:absolute; left:64px; right:64px; height:112px; padding:0 28px 0 96px; display:flex; flex-direction:column; justify-content:center; }}
.fc .ic {{ position:absolute; left:30px; top:50%; margin-top:-22px; width:44px; height:44px; border-radius:50%; border:3px solid #FF5A1F; display:flex; align-items:center; justify-content:center; font-weight:900; font-size:22px; color:#FF5A1F; }}
.fc.r .ic {{ border-color:#FF4438; color:#FF4438; }}
.fc .t {{ font-weight:800; font-size:33px; line-height:1.2; }}
.fc .s {{ margin-top:4px; font-weight:500; font-size:24px; color:rgba(255,255,255,0.72); }}
""", f"""
<div class="kick" id="kick"><span class="bar"></span>Đợt rét lan thế nào</div>
<div class="mapbox" id="map3">{map_svg(W3, 'm3', arrows3)}</div>
<div id="coldtag">GIÓ MÙA ĐÔNG BẮC</div>
<div class="glow" id="g1" style="left:{p_dbb[0]}px;top:{p_dbb[1]}px;width:300px;height:300px"></div>
<div class="glow" id="g2" style="left:{p_tha[0]}px;top:{p_tha[1]}px;width:200px;height:200px"></div>
<div class="glow" id="g3" style="left:{p_tbb[0]}px;top:{p_tbb[1]}px;width:220px;height:220px"></div>
<div id="band"></div>
<div class="gpin" id="phn" style="left:{p_hn[0]}px;top:{p_hn[1]}px"></div>
<div class="mlab" id="l1" style="left:{p_dbb[0]+30:.0f}px;top:{p_dbb[1]-24:.0f}px">Đông Bắc Bộ<small>trước tiên</small></div>
<div class="mlab" id="l2" style="left:{p_tha[0]-250:.0f}px;top:{p_tha[1]-20:.0f}px">Thanh Hóa</div>
<div class="mlab" id="l3" style="left:{p_tbb[0]-80:.0f}px;top:{p_tbb[1]-90:.0f}px">Tây Bắc Bộ<small>một số nơi</small></div>
<div class="mlab" id="l4" style="left:{p_hn[0]-150:.0f}px;top:{p_hn[1]+14:.0f}px">Hà Nội</div>
<div class="mlab" id="l5" style="left:{p_hue[0]-190:.0f}px;top:{p_hue[1]-60:.0f}px">Huế</div>
<div class="card fc" id="f1" style="top:1060px"><div class="ic">1</div><div class="t">Đông Bắc Bộ trước → <span class="o">Thanh Hóa</span>, Tây Bắc</div><div class="s">Từ gần sáng 14/12</div></div>
<div class="card fc" id="f2" style="top:1190px"><div class="ic">2</div><div class="t"><span class="o">Hà Nội</span>: có lúc có mưa, trời trở rét</div><div class="s">Gần sáng đến sáng 14/12</div></div>
<div class="card fc r" id="f3" style="top:1320px"><div class="ic">!</div><div class="t"><span class="r">Thanh Hóa – Huế</span>: mưa rào, dông rải rác</div><div class="s">Có thể kèm lốc, sét, mưa đá, gió giật mạnh</div></div>
""", fade('#kick', 0.05) + "    tl.fromTo('#map3',{autoAlpha:0,scale:0.96},{autoAlpha:1,scale:1,duration:0.6,ease:'power2.out'},0.05);\n"
    + draw('#ar1', 0.3, 0.8) + draw('#ar2', 0.45, 0.8) + fade('#coldtag', 0.4)
    + glow('#g1', t_dong - 0.05) + fade('#l1', t_dong + 0.1) + slide('#f1', t_dong, 0.45, 30)
    + glow('#g2', t_thanh - 0.05) + fade('#l2', t_thanh + 0.05)
    + glow('#g3', t_tay - 0.05) + fade('#l3', t_tay + 0.05)
    + f"    tl.fromTo('#phn',{{autoAlpha:0,scale:0}},{{autoAlpha:1,scale:1,duration:0.35,ease:'back.out(2.5)'}},{t_ha - 0.05:.2f});\n"
    + fade('#l4', t_ha + 0.05) + slide('#f2', t_ha, 0.45, 30)
    + f"    tl.fromTo('#band',{{autoAlpha:0}},{{autoAlpha:1,duration:0.6,ease:'power2.out'}},{t_tu - 0.05:.2f});\n"
    + fade('#l5', t_tu + 0.3) + slide('#f3', t_tu, 0.45, 30))
sfx += [('whoosh-short.mp3', FS[2] - 0.1, 0.5, 0.3), ('click-soft.mp3', FS[2] + t_ha, 0.35, 0.28)]

# ---------------- 04 DATA MOMENT (pin drop 14°C + temperature scale) ----------------
W4 = 960; _, H4 = map_dims(W4); OX4, OY4 = 60, 560
p_nui = place(W4, OX4, OY4, NUI); p_hn4 = place(W4, OX4, OY4, HN)
t_16 = find(4, '16'); t_vung = find(4, 'vùng'); t_14 = find(4, '14'); t_13 = find(4, '13'); t_23 = find(4, '23')
SC0, SC1, SCW = 10, 30, 820   # scale °C → px


def sx(c):
    return round((c - SC0) / (SC1 - SC0) * SCW, 1)


ticks = ''.join(f'<div class="tk" style="left:{sx(c)}px"><span>{c}°</span></div>' for c in (10, 15, 20, 25, 30))
frames['04-data'] = frame('04-data', f"""
#map4 {{ left:{OX4}px; top:{OY4}px; }}
#map4 svg {{ opacity:0.55; }}
#pin {{ position:absolute; left:{p_nui[0]-120:.0f}px; top:{p_nui[1]-282:.0f}px; width:240px; height:282px; transform-origin:50% 100%; opacity:0; }}
#pin .body {{ position:absolute; left:0; top:0; width:240px; height:240px; border-radius:50%; background:linear-gradient(160deg,#FF5A1F,#FF4438); box-shadow:0 0 50px rgba(255,90,31,0.45); display:flex; flex-direction:column; align-items:center; justify-content:center; }}
#pin .tip {{ position:absolute; left:94px; top:214px; width:0; height:0; border-left:26px solid transparent; border-right:26px solid transparent; border-top:68px solid #FF4438; }}
#pin .sm {{ font-weight:800; font-size:30px; color:#0B0E14; letter-spacing:0.04em; }}
#pin .big {{ font-weight:900; font-size:84px; line-height:1; color:#fff; letter-spacing:-0.02em; }}
#ring {{ position:absolute; left:{p_nui[0]:.0f}px; top:{p_nui[1]:.0f}px; width:120px; height:46px; margin:-23px 0 0 -60px; border-radius:50%; border:3px solid #FF4438; opacity:0; }}
#pinlab {{ position:absolute; left:{p_nui[0]+140:.0f}px; top:{p_nui[1]-250:.0f}px; font-weight:800; font-size:30px; line-height:1.25; opacity:0; text-shadow:0 2px 10px rgba(0,0,0,0.9); }}
#pinlab small {{ display:block; font-weight:600; font-size:23px; color:rgba(255,255,255,0.75); }}
#hnlab {{ position:absolute; left:{p_hn4[0]-250:.0f}px; top:{p_hn4[1]-18:.0f}px; padding:6px 14px; border-radius:10px; background:rgba(11,14,20,0.85); border:1.5px solid rgba(255,255,255,0.35); font-weight:800; font-size:26px; opacity:0; }}
#scale {{ left:64px; right:64px; top:980px; height:500px; padding:30px 34px; }}
#scale .ttl {{ font-weight:700; font-size:23px; letter-spacing:0.16em; text-transform:uppercase; color:rgba(255,255,255,0.6); }}
.row {{ position:absolute; left:34px; width:{SCW}px; height:96px; }}
.row .nm {{ font-weight:700; font-size:25px; color:rgba(255,255,255,0.85); white-space:nowrap; }}
.row .trk {{ position:absolute; left:0; top:40px; width:{SCW}px; height:28px; border-radius:14px; background:rgba(255,255,255,0.06); }}
.row .bar {{ position:absolute; top:40px; height:28px; border-radius:14px; transform-origin:0 50%; transform:scaleX(0); }}
.row .val {{ position:absolute; top:30px; font-weight:900; font-size:40px; line-height:48px; white-space:nowrap; opacity:0; }}
.tk {{ position:absolute; top:0; width:60px; margin-left:-30px; height:100%; }}
.tk::before {{ content:''; position:absolute; left:30px; top:0; bottom:28px; border-left:1.5px dashed rgba(255,255,255,0.13); }}
.tk span {{ position:absolute; bottom:0; left:6px; width:48px; text-align:center; font-weight:600; font-size:21px; color:rgba(255,255,255,0.5); }}
#ticks {{ position:absolute; left:34px; top:86px; width:{SCW}px; height:350px; }}
""", f"""
<div class="kick" id="kick"><span class="bar"></span>Con số đáng chú ý</div>
<div class="mapbox" id="map4">{map_svg(W4, 'm4')}</div>
<div id="ring"></div>
<div id="hnlab">Hà Nội 16–19°C</div>
<div id="pin"><div class="tip"></div><div class="body"><div class="sm">DƯỚI</div><div class="big" id="n14">14°C</div></div></div>
<div id="pinlab">Vùng núi cao<small>Đông Bắc Bộ, có nơi</small></div>
<div class="card" id="scale">
  <div class="ttl">Nhiệt độ miền Bắc · °C</div>
  <div id="ticks">{ticks}</div>
  <div class="row" style="top:96px"><div class="nm">13/12 · cao nhất Đông Bắc Bộ</div><div class="trk"></div><div class="bar" id="b1" style="left:{sx(23)}px;width:{sx(26)-sx(23)}px;background:#FF5A1F"></div><div class="val o" id="v1" style="left:{sx(26)+18}px">23–26</div></div>
  <div class="row" style="top:216px"><div class="nm">14/12 · thấp nhất Đông Bắc Bộ, Hà Nội</div><div class="trk"></div><div class="bar" id="b2" style="left:{sx(16)}px;width:{sx(19)-sx(16)}px;background:#FFFFFF"></div><div class="val" id="v2" style="left:{sx(19)+18}px">16–19</div></div>
  <div class="row" style="top:336px"><div class="nm">Vùng núi cao, có nơi</div><div class="trk"></div><div class="bar" id="b3" style="left:0;width:{sx(14)}px;background:linear-gradient(90deg,rgba(255,68,56,0.15),#FF4438)"></div><div class="val r" id="v3" style="left:{sx(14)+18}px">dưới 14</div></div>
</div>
""", fade('#kick', 0.05) + "    tl.fromTo('#map4',{autoAlpha:0},{autoAlpha:1,duration:0.6,ease:'power1.out'},0.05);\n"
    + slide('#scale', 0.3, 0.5, 40)
    + fade('#hnlab', t_16 - 0.4)
    + f"    tl.fromTo('#b2',{{scaleX:0}},{{scaleX:1,duration:0.6,ease:'power3.out'}},{t_16:.2f});\n" + fade('#v2', t_16 + 0.4, 0.3, -10, 0)
    + f"    tl.fromTo('#pin',{{autoAlpha:0,y:-160,scale:0.6}},{{autoAlpha:1,y:0,scale:1,duration:0.7,ease:'bounce.out'}},{t_vung - 0.1:.2f});\n"
    + f"    tl.fromTo('#ring',{{autoAlpha:0,scale:0.3}},{{autoAlpha:1,scale:1,duration:0.5,ease:'power2.out'}},{t_vung + 0.45:.2f});\n"
    + fade('#pinlab', t_vung + 0.3, 0.4, -14, 0)
    + f"    (function(){{var o={{v:22}};var el=document.querySelector('#n14');tl.to(o,{{v:14,duration:0.9,ease:'power2.out',onUpdate:function(){{el.textContent=Math.round(o.v)+'°C';}}}},{t_vung + 0.2:.2f});}})();\n"
    + f"    tl.fromTo('#b3',{{scaleX:0}},{{scaleX:1,duration:0.6,ease:'power3.out'}},{t_14:.2f});\n" + fade('#v3', t_14 + 0.4, 0.3, -10, 0)
    + f"    tl.fromTo('#b1',{{scaleX:0}},{{scaleX:1,duration:0.6,ease:'power3.out'}},{t_23 - 0.2:.2f});\n" + fade('#v1', t_23 + 0.2, 0.3, -10, 0))
sfx += [('whoosh-short.mp3', FS[3] - 0.1, 0.5, 0.3), ('pop.mp3', FS[3] + t_vung + 0.25, 0.4, 0.32)]

# ---------------- 05 CONTEXT (phase 1 cold-air strength; smash → monthly map) ----------------
W5 = 760; _, H5 = map_dims(W5); OX5, OY5 = 160, 330
q_bb = place(W5, OX5, OY5, (105.4, 21.6)); q_tha = place(W5, OX5, OY5, (106.3, 18.4)); q_hn = place(W5, OX5, OY5, HN)
t_dot = find(5, 'đợt'); t_theo5 = find(5, 'theo'); t_tunay = find(5, 'từ'); t_nhieu = find(5, 'nhiều'); t_yeu = find(5, 'yếu')
t_mot = find(5, 'một'); t_ca = find(5, 'cả'); t_bac = find(5, 'bắc'); t_25 = find(5, '2,5')
T_S = round(t_mot - 0.12, 2)
frames['05-context'] = frame('05-context', f"""
#p1 {{ position:absolute; inset:0; }}
#p2 {{ position:absolute; inset:0; opacity:0; }}
#t1 {{ position:absolute; left:64px; right:64px; top:350px; font-weight:900; font-size:84px; line-height:1.12; }}
#src {{ position:absolute; left:64px; right:64px; top:575px; font-weight:600; font-size:28px; color:rgba(255,255,255,0.7); opacity:0; }}
.big {{ left:64px; right:64px; height:360px; padding:48px 44px; }}
.big .lab {{ margin-left:96px; }}
.big .v {{ margin-left:96px; margin-top:16px; font-weight:900; font-size:76px; line-height:1.1; }}
.big .s {{ margin-left:96px; margin-top:16px; font-weight:500; font-size:27px; line-height:1.35; color:rgba(255,255,255,0.75); }}
.ico {{ position:absolute; left:40px; top:46px; width:72px; height:72px; border-radius:50%; border:5px solid #FF5A1F; }}
.ico.up::after {{ content:""; position:absolute; left:50%; top:20px; width:20px; height:20px; border-top:6px solid #FF5A1F; border-right:6px solid #FF5A1F; transform:translateX(-50%) rotate(-45deg); }}
.ico.dn {{ border-color:#FF4438; }}
.ico.dn::after {{ content:""; position:absolute; left:50%; top:12px; width:20px; height:20px; border-bottom:6px solid #FF4438; border-right:6px solid #FF4438; transform:translateX(-50%) rotate(45deg); }}
#map5 {{ left:{OX5}px; top:{OY5}px; }}
#map5 svg {{ opacity:0.9; }}
#heat1 {{ position:absolute; left:{q_bb[0]:.0f}px; top:{q_bb[1]:.0f}px; width:560px; height:440px; margin:-220px 0 0 -280px; border-radius:50%; background:radial-gradient(ellipse, rgba(255,90,31,0.55), rgba(255,90,31,0.18) 50%, transparent 72%); opacity:0; }}
#heat2 {{ position:absolute; left:{q_tha[0]:.0f}px; top:{q_tha[1]:.0f}px; width:380px; height:420px; margin:-210px 0 0 -190px; border-radius:50%; background:radial-gradient(ellipse, rgba(255,68,56,0.5), rgba(255,68,56,0.15) 50%, transparent 72%); opacity:0; }}
.tagm {{ position:absolute; padding:12px 20px; border-radius:14px; background:rgba(11,14,20,0.9); border:2px solid #FF4438; opacity:0; }}
.tagm .a {{ font-weight:900; font-size:46px; line-height:1.05; color:#FF4438; }}
.tagm .b {{ font-weight:700; font-size:22px; color:rgba(255,255,255,0.85); }}
#nat {{ left:64px; right:64px; top:1240px; height:220px; padding:30px 40px; display:flex; align-items:center; gap:34px; }}
#nat .n {{ font-weight:900; font-size:96px; line-height:1; color:#FF5A1F; white-space:nowrap; }}
#nat .t {{ font-weight:700; font-size:30px; line-height:1.3; }}
#nat .t small {{ display:block; font-weight:500; font-size:24px; color:rgba(255,255,255,0.7); }}
#kick2 {{ top:300px; }}
""", f"""
<div id="p1">
  <div class="kick" id="kick"><span class="bar"></span>Bối cảnh</div>
  <div id="t1"><div class="ln"><span id="t1a">Đợt rét này</span></div><div class="ln"><span id="t1b" class="o">không quá mạnh</span></div></div>
  <div id="src">Cơ quan khí tượng · từ nay đến hết năm 2026</div>
  <div class="card big" id="k1" style="top:670px"><div class="ico up"></div><div class="lab">Không khí lạnh · tần suất</div><div class="v o">Nhiều hơn</div><div class="s">so với nửa đầu tháng 12</div></div>
  <div class="card big" id="k2" style="top:1070px"><div class="ico dn"></div><div class="lab">Không khí lạnh · cường độ</div><div class="v r">Yếu hơn</div><div class="s">so với trung bình nhiều năm cùng thời kỳ</div></div>
</div>
<div id="p2">
  <div class="kick" id="kick2"><span class="bar"></span>Một tháng tới · đến 10/1/2027</div>
  <div class="mapbox" id="map5">{map_svg(W5, 'm5')}</div>
  <div id="heat1"></div><div id="heat2"></div>
  <div class="gpin" id="phn5" style="left:{q_hn[0]}px;top:{q_hn[1]}px"></div>
  <div class="tagm" id="tg1" style="left:{q_bb[0]-330:.0f}px;top:{q_bb[1]-40:.0f}px"><div class="a">&gt; +2,5°C</div><div class="b">Bắc Bộ · có nơi</div></div>
  <div class="tagm" id="tg2" style="left:{q_tha[0]+150:.0f}px;top:{q_tha[1]-10:.0f}px"><div class="a">&gt; +2,5°C</div><div class="b">Thanh Hóa – Huế · có nơi</div></div>
  <div class="card" id="nat"><div class="n">+1–2°C</div><div class="t">Nhiệt độ cả nước<small>cao hơn trung bình nhiều năm cùng thời kỳ</small></div></div>
</div>
""", fade('#kick', 0.05) + wipe('#t1a', t_dot - 0.05) + wipe('#t1b', t_dot + 0.25) + fade('#src', t_theo5)
    + slide('#k1', t_nhieu - 0.2, 0.45, 40) + slide('#k2', t_yeu - 0.2, 0.45, 40)
    + smash(T_S)
    + f"    tl.to('#p1',{{autoAlpha:0,duration:0.12,ease:'none'}},{T_S:.2f});\n"
    + f"    tl.fromTo('#p2',{{autoAlpha:0}},{{autoAlpha:1,duration:0.12,ease:'none'}},{T_S + 0.04:.2f});\n"
    + fade('#kick2', T_S + 0.1) + f"    tl.fromTo('#map5',{{autoAlpha:0,scale:0.97}},{{autoAlpha:1,scale:1,duration:0.5,ease:'power2.out'}},{T_S + 0.1:.2f});\n"
    + f"    tl.fromTo('#phn5',{{autoAlpha:0,scale:0}},{{autoAlpha:1,scale:1,duration:0.3,ease:'back.out(2)'}},{T_S + 0.4:.2f});\n"
    + slide('#nat', t_ca - 0.2, 0.45, 40)
    + f"    tl.fromTo('#heat1',{{autoAlpha:0,scale:0.4}},{{autoAlpha:1,scale:1,duration:0.7,ease:'power2.out'}},{t_bac - 0.1:.2f});\n"
    + f"    tl.fromTo('#heat2',{{autoAlpha:0,scale:0.4}},{{autoAlpha:1,scale:1,duration:0.7,ease:'power2.out'}},{t_bac + 0.2:.2f});\n"
    + f"    tl.fromTo('#tg1',{{autoAlpha:0,x:-20}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},{t_25 - 0.25:.2f});\n"
    + f"    tl.fromTo('#tg2',{{autoAlpha:0,x:20}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},{t_25 + 0.05:.2f});\n")
sfx += [('whoosh-short.mp3', FS[4] - 0.1, 0.5, 0.3), ('click-soft.mp3', FS[4] + T_S, 0.35, 0.32)]

# ---------------- 06 IMPACT (two sea-zone cards sliding from both sides) ----------------
W6 = 960; _, H6 = map_dims(W6); OX6, OY6 = 60, 300
g6 = place(W6, OX6, OY6, GULF)
wind = ''
for k, (la, lo0, lo1) in enumerate(((21.6, 109.6, 107.6), (20.9, 109.7, 107.2), (20.1, 109.7, 107.0))):
    s = P(lo0, la, W6); e = P(lo1, la - 0.9, W6)
    wind += f'<path id="w{k}" pathLength="1" d="M{s[0]},{s[1]} Q{(s[0]+e[0])/2},{s[1]-30} {e[0]},{e[1]}"/>'
t_tren = find(6, 'trên'); t_bac6 = find(6, 'bắc'); t_giat = find(6, 'giật'); t_song = find(6, 'sóng'); t_phia = find(6, 'phía'); t_song2 = find(6, 'sóng', 1); t_dong6 = find(6, 'động')
frames['06-impact'] = frame('06-impact', f"""
#map6 {{ left:{OX6}px; top:{OY6}px; }}
#map6 svg {{ opacity:0.6; }}
#gz {{ position:absolute; left:{g6[0]:.0f}px; top:{g6[1]:.0f}px; width:300px; height:360px; margin:-180px 0 0 -150px; border-radius:50%; background:radial-gradient(ellipse, rgba(255,90,31,0.45), rgba(255,90,31,0.12) 50%, transparent 72%); opacity:0; }}
#gzl {{ position:absolute; left:{g6[0]-110:.0f}px; top:{g6[1]-40:.0f}px; font-weight:800; font-size:24px; letter-spacing:0.12em; text-transform:uppercase; color:#fff; text-shadow:0 2px 10px rgba(0,0,0,0.9); opacity:0; }}
#east {{ position:absolute; right:40px; top:{g6[1]-170:.0f}px; display:flex; align-items:center; gap:12px; padding:10px 18px; border-radius:12px; background:rgba(11,14,20,0.88); border:2px solid #FF4438; font-weight:800; font-size:25px; opacity:0; }}
#east .ar {{ width:0; height:0; border-top:12px solid transparent; border-bottom:12px solid transparent; border-left:18px solid #FF4438; }}
.zc {{ height:300px; padding:30px 36px; }}
.zc .hd {{ display:flex; align-items:center; gap:14px; font-weight:800; font-size:32px; }}
.zc .w {{ margin-top:14px; font-weight:600; font-size:27px; color:rgba(255,255,255,0.82); }}
.zc .wv {{ margin-top:16px; display:flex; align-items:baseline; gap:18px; }}
.zc .wv .n {{ font-weight:900; font-size:76px; line-height:1; white-space:nowrap; }}
.zc .wv .u {{ font-weight:700; font-size:26px; color:rgba(255,255,255,0.7); }}
.zc .flag {{ position:absolute; right:30px; bottom:40px; padding:6px 16px; border-radius:100px; background:#FF4438; font-weight:800; font-size:22px; letter-spacing:0.08em; color:#fff; opacity:0; }}
#za {{ left:64px; right:200px; top:860px; }}
#zb {{ left:200px; right:64px; top:1185px; border-color:rgba(255,68,56,0.6); }}
.arrow path {{ stroke:#FFFFFF; stroke-width:4; }}
""", f"""
<div class="kick" id="kick"><span class="bar"></span>Cảnh báo trên biển</div>
<div class="mapbox" id="map6">{map_svg(W6, 'm6', '<g class="arrow">' + wind + '</g>')}</div>
<div id="gz"></div>
<div id="gzl">Vịnh Bắc Bộ</div>
<div id="east">Bắc Biển Đông<span class="ar"></span></div>
<div class="card zc" id="za"><div class="hd"><span class="pinico"></span>Bắc vịnh Bắc Bộ</div><div class="w">Gió đông bắc cấp 5, có lúc cấp 6 · giật cấp 7–8</div><div class="wv"><span class="n o">1,5–2,5 m</span><span class="u">sóng cao</span></div></div>
<div class="card zc" id="zb"><div class="hd"><span class="pinico" style="background:#FF4438"></span>Phía bắc khu vực bắc Biển Đông</div><div class="w">Gió cấp 6 · giật cấp 7–8</div><div class="wv"><span class="n r">2–4 m</span><span class="u">sóng cao</span></div><div class="flag" id="flag">BIỂN ĐỘNG</div></div>
""", fade('#kick', 0.05) + "    tl.fromTo('#map6',{autoAlpha:0},{autoAlpha:1,duration:0.5,ease:'power1.out'},0.05);\n"
    + f"    tl.fromTo('#gz',{{autoAlpha:0,scale:0.4}},{{autoAlpha:1,scale:1,duration:0.6,ease:'power2.out'}},{t_bac6 - 0.1:.2f});\n" + fade('#gzl', t_bac6 + 0.1)
    + draw('#w0', t_bac6 + 0.6, 0.9) + draw('#w1', t_bac6 + 0.8, 0.9) + draw('#w2', t_bac6 + 1.0, 0.9)
    + slide('#za', t_bac6 + 0.2, 0.55, 0, -120)
    + fade('#east', t_phia - 0.2, 0.4, -20, 0) + slide('#zb', t_phia, 0.55, 0, 120)
    + f"    tl.fromTo('#flag',{{autoAlpha:0,scale:0.6}},{{autoAlpha:1,scale:1,duration:0.35,ease:'back.out(2)'}},{t_dong6 - 0.15:.2f});\n")
sfx += [('whoosh-short.mp3', FS[5] - 0.1, 0.5, 0.3), ('impact-bass-1.mp3', FS[5] + t_phia, 0.6, 0.28)]

# ---------------- 07 CTA (fixed brand layout, orange) ----------------
t_theob = find(7, 'theo'); t_de = find(7, 'dễ'); t_hay = find(7, 'hay'); t_dau = find(7, 'dấu'); t_hay2 = find(7, 'hãy')
frames['07-cta'] = frame('07-cta', """
#root::before { content:""; position:absolute; inset:0; background:radial-gradient(80% 50% at 50% 38%, rgba(255,90,31,0.16), transparent 60%); }
.t-wrap { position:absolute; left:64px; right:64px; top:430px; text-align:center; }
.t-kicker { font-weight:700; font-size:28px; letter-spacing:0.26em; text-transform:uppercase; color:#FF5A1F; opacity:0; }
.t-head { margin-top:34px; font-weight:900; font-size:80px; line-height:1.14; color:#fff; }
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
.t-opt .olab { margin-top:20px; font-weight:800; font-size:36px; line-height:1.25; color:#fff; }
.t-vs { display:flex; align-items:center; font-weight:900; font-size:36px; color:#6e6463; opacity:0; }
.t-cta { display:inline-flex; align-items:center; gap:18px; margin-top:70px; padding:24px 42px; border-radius:100px; background:#FF5A1F; opacity:0; }
.t-cta .ico { width:42px; height:42px; flex:none; border-radius:12px 12px 12px 4px; background:#fff; position:relative; }
.t-cta .ico::before { content:""; position:absolute; left:9px; top:13px; right:9px; height:4px; border-radius:2px; background:#FF5A1F; box-shadow:0 9px 0 #FF5A1F; }
.t-cta span { font-weight:800; font-size:36px; letter-spacing:0.01em; color:#1a0800; }
.t-sign { position:absolute; left:0; right:0; top:1400px; display:flex; align-items:center; justify-content:center; gap:12px; opacity:0; }
.t-sign .m { width:44px; height:44px; } .t-sign .b { width:41px; height:44px; }
.t-sign .w { font-weight:800; font-size:30px; color:rgba(255,255,255,0.85); }
.t-sign .sp { width:1.5px; height:30px; background:rgba(255,255,255,0.35); margin:0 4px; }
""", """
<div class="t-wrap">
  <div class="t-kicker" id="t-kicker">Góc nhìn của bạn</div>
  <div class="t-head"><div class="ln"><span id="t-h1">Tháng tới ấm hơn:</span></div><div class="ln"><span id="t-h2"><span class="o">dễ chịu</span> hay <span class="r">đáng lo</span>?</span></div></div>
  <div class="t-sub" id="t-sub">Dự báo ấm hơn trung bình nhiều năm 1–2°C</div>
  <div class="t-opts">
    <div class="t-opt up" id="t-o1"><div class="emo"></div><div class="olab">Dễ chịu hơn</div></div>
    <div class="t-vs" id="t-vs">VS</div>
    <div class="t-opt down" id="t-o2"><div class="emo"></div><div class="olab">Bất thường,<br>đáng lo</div></div>
  </div>
  <div class="t-cta" id="t-cta"><span class="ico"></span><span>Bình luận quan điểm của bạn</span></div>
</div>
<div class="t-sign" id="t-sign"><img class="m" src="public/logo.png" alt=""><span class="w">Tin Tức Số</span><span class="sp"></span><img class="b" src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></div>
""", f"""    tl.fromTo('#t-kicker',{{autoAlpha:0,y:-12}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0.05);
    tl.fromTo('#t-h1',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},0.2);
    tl.fromTo('#t-h2',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},0.4);
    tl.fromTo('#t-sub',{{autoAlpha:0,y:10}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0.9);
    tl.fromTo('#t-o1',{{autoAlpha:0,y:28,scale:0.92}},{{autoAlpha:1,y:0,scale:1,duration:0.42,ease:'back.out(1.5)'}},{t_de - 0.1:.2f});
    tl.fromTo('#t-vs',{{autoAlpha:0,scale:0.5}},{{autoAlpha:1,scale:1,duration:0.3,ease:'back.out(2)'}},{t_hay - 0.05:.2f});
    tl.fromTo('#t-o2',{{autoAlpha:0,y:28,scale:0.92}},{{autoAlpha:1,y:0,scale:1,duration:0.42,ease:'back.out(1.5)'}},{t_dau - 0.1:.2f});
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


fix(2, 'Quốc', 'quốc')
fix(2, 'bắc', 'Bắc', 0)
fix(5, 'một', '1', 0)
fix(5, 'hai', '2', 0)
caps_html, caps_js = [], []
cid = 0
for li in range(7):
    words = []
    for k, w in enumerate(STT[li]):
        key = (li + 1, k)
        if key in DISP:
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


rnd = mulberry32(20261212)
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
