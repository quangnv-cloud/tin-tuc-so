#!/usr/bin/env python3
"""Build index.html + 7 frames for nasa-kinh-vien-vong-roman-anh-dau-tien (style 1-card-and-bar).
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
    hits = [k for k, w in enumerate(STT[line - 1]) if w['text'].strip('.,?:').lower() == text.lower()]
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

# ---------------- 01 HOOK (fixed brand layout) ----------------
d = FD[0]
frames['01-hook'] = frame('01-hook', """
.hk-photo { position:absolute; left:0; right:0; top:0; height:880px; overflow:hidden; background:#05070c; }
.hk-photo img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:50% 40%; }
.hk-scrim { position:absolute; inset:0; background:linear-gradient(180deg, rgba(11,14,20,0.35) 0%, rgba(11,14,20,0) 35%, rgba(11,14,20,0.99) 100%); }
.hk-panel { position:absolute; left:0; right:0; top:760px; padding:30px 64px 0; display:flex; flex-direction:column; align-items:flex-start; }
.hk-masthead { display:flex; align-items:center; gap:14px; margin-bottom:30px; opacity:0; }
.hk-logo { width:60px; height:60px; flex:none; } .hk-logo img { display:block; width:100%; height:100%; }
.hk-mw { font-weight:800; font-size:34px; color:#fff; }
.hk-badge { display:inline-flex; align-items:center; gap:10px; padding:11px 19px; border-radius:9px; border:1.5px solid rgba(255,90,31,0.85); background:rgba(255,90,31,0.12); margin-bottom:30px; opacity:0; }
.hk-badge .d { width:8px; height:8px; border-radius:50%; background:#FF5A1F; flex:none; }
.hk-badge span { font-weight:500; font-size:24px; letter-spacing:0.03em; color:#fff; white-space:nowrap; }
.hk-name-wrap { overflow:hidden; padding-bottom:6px; }
.hk-name { font-weight:900; font-size:76px; line-height:1.04; letter-spacing:-0.02em; color:#fff; white-space:nowrap; }
.hk-name.big { font-size:156px; color:#FF5A1F; }
.hk-sub { margin-top:14px; font-weight:700; font-size:36px; line-height:1.3; color:rgba(255,255,255,0.92); opacity:0; }
.hk-sub b { color:#FF5A1F; font-weight:800; }
.hk-tags { display:flex; flex-direction:column; gap:34px; margin-top:64px; }
.hk-tag { font-weight:800; font-size:42px; line-height:1; color:#FF5A1F; opacity:0; white-space:nowrap; }
.hk-tag.warn { color:#FF4438; }
.hk-tag .dot { display:inline-block; width:13px; height:13px; border-radius:50%; background:currentColor; margin:0 16px 8px 0; vertical-align:middle; }
""", """
    <div class="hk-photo"><img src="assets/img/article-hd.jpg" alt=""><div class="hk-scrim"></div><div class="credit" style="top:110px;bottom:auto;right:24px;">Ảnh: NASA · Dân Trí</div></div>
    <div class="hk-panel">
      <div class="hk-masthead"><div class="hk-logo"><img src="public/logo.png" alt=""></div><div class="hk-mw">Tin Tức Số</div></div>
      <div class="hk-badge"><span class="d"></span><span>Nguồn: VnExpress · 8/12/2026</span></div>
      <div class="hk-name-wrap"><div class="hk-name" id="hk-n1">Kính Roman của NASA</div></div>
      <div class="hk-name-wrap"><div class="hk-name big" id="hk-n2">300 triệu</div></div>
      <div class="hk-sub" id="hk-sub">ngôi sao trong 1 bức ảnh<br>hơn <b>10 tỷ điểm ảnh</b></div>
      <div class="hk-tags">
        <div class="hk-tag" id="hk-t1"><span class="dot"></span>Quan sát rộng gấp 100 lần Hubble</div>
        <div class="hk-tag warn" id="hk-t2"><span class="dot"></span>Chi phí 4,3 tỷ USD</div>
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
    tl.to('.hk-photo img',{{scale:1.07,duration:{d},ease:'none'}},0);
""")
sfx += [('impact-bass-1.mp3', 0.9, 0.6, 0.35), ('pop.mp3', 1.9, 0.4, 0.3)]

# ---------------- 02 WHAT HAPPENED (image card + dark panel) ----------------
d = FD[1]
t_bay = find(2, 'bảy')
t_hoi = find(2, 'Hội')
t_kinh = find(2, 'kinh')
frames['02-what'] = frame('02-what', """
.w-img { left:64px; right:64px; top:300px; height:560px; }
.w-panel { left:64px; right:64px; top:910px; height:590px; padding:48px 52px 0; }
.w-krow { display:flex; align-items:center; gap:18px; margin-bottom:30px; }
.w-k { display:flex; align-items:center; gap:12px; font-weight:700; font-size:26px; letter-spacing:0.22em; text-transform:uppercase; color:#FF5A1F; }
.w-k .bar { width:36px; height:4px; border-radius:2px; background:#FF5A1F; }
.w-chip { padding:8px 18px; border-radius:100px; background:#FF5A1F; font-weight:800; font-size:26px; color:#0B0E14; opacity:0; }
.w-head { font-weight:900; font-size:62px; line-height:1.12; color:#fff; }
.w-sub { margin-top:30px; padding-top:28px; border-top:2px solid rgba(255,255,255,0.1); font-weight:600; font-size:34px; line-height:1.35; color:rgba(255,255,255,0.85); opacity:0; }
.w-sub b { color:#FF5A1F; font-weight:800; }
""", """
    <div class="imgcard w-img" id="w-img"><img src="assets/img/article-hero.jpg" alt="" style="object-position:50% 40%"><div class="credit">Ảnh: NASA · VnExpress</div></div>
    <div class="card w-panel" id="w-panel">
      <div class="w-krow"><div class="w-k"><span class="bar"></span>Chuyện gì xảy ra</div><div class="w-chip" id="w-chip">7/12</div></div>
      <div class="w-head">
        <div class="ln"><span id="w-h1">NASA công bố</span></div>
        <div class="ln"><span id="w-h2"><span class="o">7 bức ảnh</span> khoa học</span></div>
        <div class="ln"><span id="w-h3">đầu tiên của kính Roman</span></div>
      </div>
      <div class="w-sub" id="w-sub">Tại hội nghị thường niên Liên đoàn Địa vật lý Mỹ · độ chi tiết <b>chưa từng có</b></div>
    </div>
""", f"""
    tl.fromTo('#w-img',{{autoAlpha:0,y:-30,scale:1.04}},{{autoAlpha:1,y:0,scale:1,duration:0.7,ease:'power3.out'}},0.05);
    tl.to('#w-img img',{{scale:1.08,duration:{d},ease:'none'}},0);
{slide('#w-panel', 0.3)}{wipe('#w-h1', 0.45)}{wipe('#w-h2', t_bay - 0.15)}{wipe('#w-h3', t_bay + 0.25)}    tl.fromTo('#w-chip',{{autoAlpha:0,scale:0.6}},{{autoAlpha:1,scale:1,duration:0.35,ease:'back.out(2)'}},{find(2, '7') - 0.1:.2f});
{fade('#w-sub', t_hoi)}""")
sfx += [('whoosh-short.mp3', FS[1] - 0.1, 0.5, 0.25), ('pop.mp3', FS[1] + find(2, '7') - 0.1, 0.4, 0.3)]

# ---------------- 03 KEY FACTS (3 numbered rounded cards + image strip) ----------------
d = FD[2]
t_anh1 = find(3, 'Ảnh', 0)
t_anh2 = find(3, 'Ảnh', 1)
t_anh3 = find(3, 'Ảnh', 2)
facts = [
    ('f1', 'Vách đá Vũ trụ', 'Tinh vân Carina · cách 7.600 năm ánh sáng', '2,5 triệu', 'ngôi sao', t_anh1 - 0.1, find(3, '2,5') - 0.1),
    ('f2', 'Đám mây Magellan Lớn', 'Thiên hà lân cận · vùng trải dài', '4.600', 'năm ánh sáng', t_anh2 - 0.1, find(3, '4.600') - 0.1),
    ('f3', 'Ảnh trường sâu đầu tiên', 'Phiên bản nháp · cụm thiên hà', '8 giờ', 'quan sát', t_anh3 - 0.1, find(3, 'tám') - 0.1),
]
rows, fjs = [], []
for k, (fid, head, sub, val, unit, t, tv) in enumerate(facts):
    top = 610 + k * 300
    rows.append(f'<div class="card f-c" id="{fid}" style="top:{top}px"><div class="num">0{k + 1}</div>'
                f'<div class="f-txt"><div class="f-head">{head}</div><div class="f-sub">{sub}</div></div>'
                f'<div class="f-val" id="{fid}v"><div class="v">{val}</div><div class="u">{unit}</div></div></div>')
    fjs.append(slide('#' + fid, t))
    fjs.append(fade(f'#{fid}v', tv, x=20, y=0))
    sfx.append(('click-soft.mp3', FS[2] + max(0.05, t), 0.3, 0.3))
frames['03-facts'] = frame('03-facts', """
.f-img { left:64px; right:64px; top:300px; height:250px; }
.f-img .tag { position:absolute; left:18px; top:18px; padding:8px 16px; border-radius:8px; background:#FF5A1F; font-weight:800; font-size:24px; letter-spacing:0.08em; text-transform:uppercase; color:#0B0E14; }
.f-c { left:64px; right:64px; height:260px; padding:0 44px; display:flex; align-items:center; gap:24px; }
.f-txt { flex:1; min-width:0; padding-top:18px; }
.f-head { font-weight:800; font-size:44px; line-height:1.15; color:#fff; }
.f-sub { margin-top:12px; font-weight:500; font-size:28px; line-height:1.3; color:rgba(255,255,255,0.7); }
.f-val { flex:none; text-align:right; opacity:0; }
.f-val .v { font-weight:900; font-size:66px; line-height:1; color:#FF5A1F; white-space:nowrap; }
.f-val .u { margin-top:8px; font-weight:600; font-size:26px; color:rgba(255,255,255,0.75); white-space:nowrap; }
""", f"""
    <div class="imgcard f-img" id="f-img"><img src="assets/img/article-hd.jpg" alt="" style="object-position:50% 85%"><div class="tag">7 ảnh đầu tiên</div><div class="credit">Ảnh: NASA · Dân Trí</div></div>
    {''.join(rows)}
""", f"    tl.fromTo('#f-img',{{autoAlpha:0,y:-24}},{{autoAlpha:1,y:0,duration:0.6,ease:'power3.out'}},0.05);\n"
   f"    tl.fromTo('#f-img img',{{scale:1.15,xPercent:-3}},{{scale:1.15,xPercent:3,duration:{d},ease:'none'}},0);\n" + "".join(fjs))
sfx += [('whoosh-short.mp3', FS[2] - 0.1, 0.5, 0.25)]

# ---------------- 04 DATA MOMENT (big number + 2 vertical bars) ----------------
d = FD[3]
t_10 = find(4, '10')
t_300 = find(4, '300')
t_13 = find(4, '1,3')
frames['04-data'] = frame('04-data', """
.d-lab { position:absolute; left:64px; right:64px; top:320px; text-align:center; opacity:0; }
.d-lab .lab { color:#FF5A1F; }
.d-lab .t { margin-top:16px; font-weight:800; font-size:46px; color:#fff; }
.d-numw { position:absolute; left:0; right:0; top:450px; text-align:center; }
.d-num { display:inline-block; font-weight:900; font-size:230px; line-height:1; letter-spacing:-0.04em; color:#FF5A1F; opacity:0; white-space:nowrap; }
.d-unit { position:absolute; left:64px; right:64px; top:700px; text-align:center; font-weight:800; font-size:48px; color:#fff; opacity:0; }
.d-star { position:absolute; left:0; right:0; top:785px; text-align:center; opacity:0; }
.d-star span { display:inline-block; padding:12px 28px; border-radius:100px; border:2px solid rgba(255,90,31,0.8); background:rgba(255,90,31,0.12); font-weight:700; font-size:32px; color:#fff; }
.d-star b { color:#FF5A1F; }
.d-chart { left:64px; right:64px; top:910px; height:600px; }
.d-chart .lab { position:absolute; left:40px; top:30px; }
.d-base { position:absolute; left:40px; right:40px; top:470px; height:3px; background:rgba(255,255,255,0.25); }
.d-col { position:absolute; bottom:130px; width:230px; transform-origin:50% 100%; border-radius:14px 14px 0 0; }
.d-col.a { left:150px; height:47px; background:rgba(255,255,255,0.35); }
.d-col.b { right:150px; height:360px; background:linear-gradient(180deg,#FF5A1F,#FF4438); }
.d-cv { position:absolute; width:300px; text-align:center; font-weight:900; font-size:44px; color:#fff; opacity:0; }
.d-cv.a { left:115px; top:360px; } .d-cv.b { right:115px; top:52px; color:#FF5A1F; }
.d-cl { position:absolute; top:492px; width:320px; text-align:center; font-weight:700; font-size:28px; line-height:1.25; color:rgba(255,255,255,0.8); }
.d-cl.a { left:105px; } .d-cl.b { right:105px; }
""", """
    <div class="d-lab" id="d-lab"><div class="lab">Bức ảnh lớn nhất</div><div class="t">Trung tâm dải Ngân Hà</div></div>
    <div class="d-numw"><div class="d-num" id="d-num">10 tỷ+</div></div>
    <div class="d-unit" id="d-unit">điểm ảnh</div>
    <div class="d-star" id="d-star"><span>chứa khoảng <b>300 triệu</b> ngôi sao</span></div>
    <div class="card d-chart" id="d-chart"><div class="lab">Số điểm ảnh · tỷ</div>
      <div class="d-col a" id="d-ca"></div><div class="d-col b" id="d-cb"></div><div class="d-base"></div>
      <div class="d-cv a" id="d-va">1,3 tỷ</div><div class="d-cv b" id="d-vb">10 tỷ+</div>
      <div class="d-cl a">Vách đá Vũ trụ</div><div class="d-cl b">Trung tâm Ngân Hà</div>
    </div>
""", f"""
{fade('#d-lab', 0.1, y=-12)}    tl.fromTo('#d-num',{{autoAlpha:0,scale:0.85}},{{autoAlpha:1,scale:1,duration:0.5,ease:'back.out(1.6)'}},{t_10 - 0.35:.2f});
{count('#d-num', 0, 10, t_10 - 0.35, 0.9, "Math.round(v)+' tỷ+'")}{fade('#d-unit', t_10 + 0.2)}    tl.fromTo('#d-star',{{autoAlpha:0,scale:0.9}},{{autoAlpha:1,scale:1,duration:0.4,ease:'back.out(1.7)'}},{t_300 - 0.2:.2f});
{slide('#d-chart', t_300 + 0.3)}    tl.fromTo('#d-cb',{{scaleY:0}},{{scaleY:1,duration:0.8,ease:'power2.out'}},{t_300 + 0.6:.2f});
    tl.fromTo('#d-vb',{{autoAlpha:0,y:10}},{{autoAlpha:1,y:0,duration:0.3}},{t_300 + 1.2:.2f});
    tl.fromTo('#d-ca',{{scaleY:0}},{{scaleY:1,duration:0.6,ease:'power2.out'}},{t_13 - 0.4:.2f});
    tl.fromTo('#d-va',{{autoAlpha:0,y:10}},{{autoAlpha:1,y:0,duration:0.3}},{t_13 - 0.1:.2f});
""")
sfx += [('whoosh-short.mp3', FS[3] - 0.1, 0.5, 0.25), ('impact-bass-1.mp3', FS[3] + t_10 - 0.35, 0.6, 0.3),
        ('pop.mp3', FS[3] + t_300 - 0.2, 0.4, 0.3), ('click-soft.mp3', FS[3] + t_13 - 0.4, 0.3, 0.3)]

# ---------------- 05 CONTEXT (spec table Roman vs Hubble) ----------------
d = FD[4]
t_may = find(5, 'Máy')
specs = [
    ('Gương chính', '2,4 m', 'bằng Hubble', find(5, 'Gương')),
    ('Khối lượng', '&lt; 1/4', 'so với Hubble', find(5, 'nặng')),
    ('Máy ảnh', '300 MP', '300 triệu điểm ảnh', t_may),
    ('Trường nhìn', '≥ 100×', 'so với Hubble', find(5, 'trường')),
    ('Tốc độ quét', '1.000×', 'nhanh hơn Hubble', find(5, 'tốc')),
]
srows, sjs = [], []
for k, (lab, val, note, t) in enumerate(specs):
    srows.append(f'<div class="s-row" id="s{k}"><div class="s-l">{lab}</div><div class="s-r"><div class="s-v">{val}</div><div class="s-n">{note}</div></div></div>')
    sjs.append(fade(f'#s{k}', t - 0.15, x=-24, y=0))
frames['05-context'] = frame('05-context', """
.c-head { position:absolute; left:64px; right:64px; top:350px; font-weight:900; font-size:60px; line-height:1.12; color:#fff; }
.c-tbl { left:64px; right:64px; top:560px; height:930px; padding:20px 48px 0; }
.c-th { display:flex; justify-content:space-between; padding:18px 0; }
.s-row { display:flex; align-items:center; justify-content:space-between; height:162px; border-top:2px solid rgba(255,255,255,0.09); opacity:0; }
.s-l { font-weight:700; font-size:38px; color:rgba(255,255,255,0.85); }
.s-r { text-align:right; }
.s-v { font-weight:900; font-size:64px; line-height:1; color:#FF5A1F; white-space:nowrap; }
.s-n { margin-top:8px; font-weight:500; font-size:26px; color:rgba(255,255,255,0.6); }
""", f"""
    <div class="kick" id="c-kick"><span class="bar"></span>Bối cảnh</div>
    <div class="c-head"><div class="ln"><span id="c-h1">Kính Roman <span class="o">so với Hubble</span></span></div></div>
    <div class="card c-tbl" id="c-tbl"><div class="c-th"><span class="lab">Thông số</span><span class="lab">Roman</span></div>{''.join(srows)}</div>
""", fade('#c-kick', 0.05, x=-20, y=0) + wipe('#c-h1', 0.15) + slide('#c-tbl', 0.35) + "".join(sjs) + smash(t_may - 0.05))
sfx += [('whoosh-short.mp3', FS[4] - 0.1, 0.5, 0.25), ('click-soft.mp3', FS[4] + t_may - 0.05, 0.3, 0.35)]

# ---------------- 06 IMPACT (2 chips + 2 big cards + fuel bar) ----------------
d = FD[5]
t_toan = find(6, 'Toàn')
t_nhien = find(6, 'nhiên')
t_thay = find(6, 'thay')
frames['06-impact'] = frame('06-impact', """
.i-chips { position:absolute; left:64px; right:64px; top:390px; display:flex; gap:20px; }
.i-chip { flex:1; padding:24px 26px; border-radius:18px; border:2px solid rgba(255,90,31,0.7); background:rgba(255,90,31,0.08); opacity:0; }
.i-chip .k { font-weight:700; font-size:22px; letter-spacing:0.14em; text-transform:uppercase; color:rgba(255,255,255,0.6); }
.i-chip .v { margin-top:10px; font-weight:900; font-size:44px; line-height:1.1; color:#fff; white-space:nowrap; }
.i-chip .s { margin-top:6px; font-weight:600; font-size:26px; color:#FF5A1F; }
.i-cards { position:absolute; left:64px; right:64px; top:640px; height:470px; }
.i-card { top:0; width:466px; height:470px; padding:44px 34px 0; }
.i-card.a { left:0; } .i-card.b { right:0; }
.i-ico { width:64px; height:64px; position:relative; margin-bottom:26px; }
.i-card.a .i-ico { border:5px solid #FF4438; border-radius:50%; }
.i-card.a .i-ico::after { content:"$"; position:absolute; inset:0; text-align:center; line-height:54px; font-weight:900; font-size:34px; color:#FF4438; }
.i-card.b .i-ico { border:5px solid #FF5A1F; border-radius:12px; }
.i-card.b .i-ico::after { content:""; position:absolute; left:8px; right:8px; bottom:8px; height:60%; background:#FF5A1F; border-radius:4px; }
.i-card .t { font-weight:700; font-size:28px; letter-spacing:0.08em; text-transform:uppercase; color:rgba(255,255,255,0.65); }
.i-card .v { margin-top:14px; font-weight:900; font-size:92px; line-height:1; white-space:nowrap; }
.i-card.a .v { color:#FF4438; } .i-card.b .v { color:#FF5A1F; }
.i-card .s { margin-top:18px; font-weight:600; font-size:28px; line-height:1.3; color:rgba(255,255,255,0.8); }
.i-fuel { left:64px; right:64px; top:1160px; height:340px; padding:36px 44px 0; }
.i-row { display:flex; align-items:center; gap:22px; margin-top:28px; }
.i-row .n { width:190px; font-weight:700; font-size:28px; color:rgba(255,255,255,0.8); }
.i-track { flex:1; height:44px; border-radius:10px; background:rgba(255,255,255,0.06); position:relative; overflow:hidden; }
.i-bar { position:absolute; left:0; top:0; bottom:0; border-radius:10px; transform-origin:0 50%; }
.i-bar.p { width:22.7%; background:rgba(255,255,255,0.4); }
.i-bar.f { width:100%; background:linear-gradient(90deg,#FF5A1F,#FF4438); }
.i-row .y { width:190px; white-space:nowrap; text-align:right; font-weight:900; font-size:44px; color:#fff; opacity:0; }
.i-row .y.o { color:#FF5A1F; }
""", """
    <div class="kick" id="i-kick"><span class="bar"></span>Đã diễn ra</div>
    <div class="i-chips">
      <div class="i-chip" id="i-c1"><div class="k">Phóng</div><div class="v">30/8</div><div class="s">Tên lửa Falcon Heavy</div></div>
      <div class="i-chip" id="i-c2"><div class="k">Vị trí quan sát</div><div class="v">~1,5 triệu km</div><div class="s">cách Trái Đất</div></div>
    </div>
    <div class="i-cards">
      <div class="card i-card a" id="i-a"><div class="i-ico"></div><div class="t">Toàn bộ dự án</div><div class="v">4,3 tỷ</div><div class="s">USD · phát triển, chế tạo,<br>phóng và vận hành</div></div>
      <div class="card i-card b" id="i-b"><div class="i-ico"></div><div class="t">Nhiên liệu đủ cho</div><div class="v">22 năm</div><div class="s">hoạt động, theo NASA<br>(dẫn qua Tuổi Trẻ)</div></div>
    </div>
    <div class="card i-fuel" id="i-fuel"><div class="lab">Thời gian hoạt động</div>
      <div class="i-row"><div class="n">Kế hoạch</div><div class="i-track"><div class="i-bar p" id="i-bp"></div></div><div class="y" id="i-yp">5 năm</div></div>
      <div class="i-row"><div class="n">Nhiên liệu</div><div class="i-track"><div class="i-bar f" id="i-bf"></div></div><div class="y o" id="i-yf">22 năm</div></div>
    </div>
""", fade('#i-kick', 0.05, x=-20, y=0) + slide('#i-c1', 0.2, y=30) + slide('#i-c2', find(6, 'đã') - 0.1, y=30)
   + smash(t_toan - 0.1) + slide('#i-a', t_toan - 0.05) + slide('#i-b', t_nhien - 0.1) + slide('#i-fuel', t_nhien + 0.5)
   + f"    tl.fromTo('#i-bf',{{scaleX:0}},{{scaleX:1,duration:0.9,ease:'power2.out'}},{find(6, 'hai') - 0.1:.2f});\n"
   + fade('#i-yf', find(6, 'hai') + 0.5, x=-10, y=0)
   + f"    tl.fromTo('#i-bp',{{scaleX:0}},{{scaleX:1,duration:0.6,ease:'power2.out'}},{t_thay - 0.05:.2f});\n"
   + fade('#i-yp', t_thay + 0.4, x=-10, y=0))
sfx += [('whoosh-short.mp3', FS[5] - 0.1, 0.5, 0.25), ('click-soft.mp3', FS[5] + t_toan - 0.1, 0.3, 0.35),
        ('pop.mp3', FS[5] + t_nhien - 0.1, 0.4, 0.3)]

# ---------------- 07 CTA (fixed brand layout) ----------------
d = FD[6]
t_hay = find(7, 'Hãy')
frames['07-cta'] = frame('07-cta', """
.t-wrap { position:absolute; left:64px; right:64px; top:330px; text-align:center; }
.t-kicker { font-weight:700; font-size:26px; letter-spacing:0.26em; text-transform:uppercase; color:#FF5A1F; opacity:0; }
.t-ctx { display:inline-flex; align-items:center; gap:12px; margin-top:26px; padding:10px 20px; border-radius:10px; border:1.5px solid rgba(255,255,255,0.18); font-weight:600; font-size:28px; color:rgba(255,255,255,0.8); opacity:0; }
.t-ctx .rc { width:20px; height:20px; border-radius:50%; border:3px solid #FF5A1F; }
.t-head { margin-top:34px; font-weight:900; font-size:64px; line-height:1.14; color:#fff; }
.t-head .ln { padding-bottom:6px; } .t-head .ln > span { white-space:nowrap; }
.t-head #t-h1 { font-size:56px; }
.t-opts { display:flex; justify-content:center; align-items:stretch; gap:20px; margin-top:70px; }
.t-opt { flex:1; max-width:400px; padding:46px 24px; border-radius:18px; border:2px solid; opacity:0; }
.t-opt.up { border-color:rgba(255,90,31,0.8); background:rgba(255,90,31,0.10); }
.t-opt.down { border-color:rgba(255,68,56,0.8); background:rgba(255,68,56,0.10); }
.t-opt .emo { width:48px; height:48px; margin:0 auto; position:relative; }
.t-opt.up .emo { border:4px solid #FF5A1F; border-radius:50%; }
.t-opt.up .emo::after { content:""; position:absolute; left:50%; top:13px; width:12px; height:12px; border-top:4px solid #FF5A1F; border-right:4px solid #FF5A1F; transform:translateX(-50%) rotate(-45deg); }
.t-opt.down .emo::before { content:""; position:absolute; left:0; bottom:0; width:0; height:0; border-left:24px solid transparent; border-right:24px solid transparent; border-bottom:44px solid #FF4438; }
.t-opt.down .emo::after { content:"!"; position:absolute; left:0; right:0; bottom:-2px; text-align:center; font-weight:900; font-size:26px; color:#0B0E14; }
.t-opt .lab2 { margin-top:18px; font-weight:800; font-size:34px; line-height:1.2; color:#fff; }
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
      <div class="t-ctx" id="t-ctx"><span class="rc"></span>Kính Roman · 4,3 tỷ USD</div>
      <div class="t-head">
        <div class="ln"><span id="t-h1">Kính viễn vọng 4,3 tỷ USD:</span></div>
        <div class="ln"><span id="t-h2" class="o">đầu tư xứng đáng</span></div>
        <div class="ln"><span id="t-h3">hay <span class="r">quá đắt đỏ</span>?</span></div>
      </div>
      <div class="t-opts">
        <div class="t-opt up" id="t-o1"><div class="emo"></div><div class="lab2">Xứng đáng<br>cho khoa học</div></div>
        <div class="t-vs" id="t-vs">VS</div>
        <div class="t-opt down" id="t-o2"><div class="emo"></div><div class="lab2">Quá<br>đắt đỏ</div></div>
      </div>
      <div class="t-cta" id="t-cta"><span class="ico"></span><span>Bình luận quan điểm của bạn</span></div>
    </div>
    <div class="t-sign" id="t-sign"><img class="m" src="public/logo.png" alt=""><span class="w">Tin Tức Số</span></div>
""", f"""
    tl.fromTo('#t-kicker',{{autoAlpha:0,y:-12}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0);
    tl.fromTo('#t-ctx',{{autoAlpha:0,y:-10}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0.15);
    tl.fromTo('#t-h1',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},0.2);
    tl.fromTo('#t-h2',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},{find(7, 'xứng') - 0.6:.2f});
    tl.fromTo('#t-o1',{{autoAlpha:0,y:28,scale:0.92}},{{autoAlpha:1,y:0,scale:1,duration:0.42,ease:'back.out(1.5)'}},{find(7, 'xứng') - 0.05:.2f});
    tl.fromTo('#t-h3',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},{find(7, 'hay') - 0.05:.2f});
    tl.fromTo('#t-vs',{{autoAlpha:0,scale:0.5}},{{autoAlpha:1,scale:1,duration:0.3,ease:'back.out(2)'}},{find(7, 'hay'):.2f});
    tl.fromTo('#t-o2',{{autoAlpha:0,y:28,scale:0.92}},{{autoAlpha:1,y:0,scale:1,duration:0.42,ease:'back.out(1.5)'}},{find(7, 'quá') - 0.05:.2f});
    tl.fromTo('#t-cta',{{autoAlpha:0,y:22}},{{autoAlpha:1,y:0,duration:0.44,ease:'power3.out'}},{t_hay - 0.1:.2f});
    tl.to('#t-cta',{{keyframes:[{{scale:1.04,duration:0.45,ease:'sine.inOut'}},{{scale:1,duration:0.45,ease:'sine.inOut'}},{{scale:1.04,duration:0.45,ease:'sine.inOut'}},{{scale:1,duration:0.45,ease:'sine.inOut'}}]}},{t_hay + 0.4:.2f});
    tl.fromTo('#t-sign',{{autoAlpha:0}},{{autoAlpha:1,duration:0.4}},{t_hay + 0.2:.2f});
""")
sfx += [('whoosh-short.mp3', FS[6] - 0.1, 0.5, 0.3), ('chime.mp3', FS[6] + t_hay, 1.0, 0.3)]

# ---------------- captions (karaoke) ----------------
# display fixes: (line, word index) -> text, None = drop (STT spells some numbers / brand differently)
DISP = {}
def fix(line, old, new, nth=0):
    hits = [k for k, w in enumerate(STT[line - 1]) if w['text'] == old]
    DISP[(line, hits[nth])] = new
fix(2, 'Vietexpress,', 'VnExpress,')
fix(3, 'vách', 'Vách'); fix(3, 'vũ', 'Vũ'); fix(3, 'đất', 'Đất'); fix(3, 'đám', 'Đám'); fix(3, 'lớn', 'Lớn'); fix(3, 'tám', '8')
fix(4, 'ngân', 'Ngân'); fix(4, 'hà,', 'Hà,'); fix(4, 'vách', 'Vách'); fix(4, 'vũ', 'Vũ')
fix(6, 'Tám', '8'); fix(6, 'đất', 'Đất'); fix(6, 'một', '1,5'); fix(6, 'phẩy', None); fix(6, 'năm', None, 0); fix(6, 'kilomet.', 'km.')
fix(6, 'bốn', '4,3'); fix(6, 'phẩy', None, 1); fix(6, 'ba', None)
fix(6, 'hai', '22'); fix(6, 'mươi', None); fix(6, 'hai', None, 1); fix(6, 'năm', '5', 2)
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


rnd = mulberry32(20261208)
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
