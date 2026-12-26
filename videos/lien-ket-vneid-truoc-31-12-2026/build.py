#!/usr/bin/env python3
"""Build index.html + 7 frames for lien-ket-vneid-truoc-31-12-2026 (style 6-ring-progress).
Timing = real Vbee voice durations (ffprobe) + ElevenLabs STT word timestamps."""
import json, subprocess, html, math

PAD = 0.38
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
PADS = [PAD] * 6 + [1.3]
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

def countdec(sel, a, b, t, d=0.9, suffix=''):
    """Count with 1 decimal, Vietnamese comma; integers shown without decimal."""
    f = "(Math.abs(o.v-Math.round(o.v))<0.05?String(Math.round(o.v)):o.v.toFixed(1).replace('.',','))"
    return (f"    (function(){{var o={{v:{a}}};var el=document.querySelector('{sel}');tl.to(o,{{v:{b},duration:{d},ease:'power2.out',"
            f"onUpdate:function(){{el.textContent={f}+'{suffix}';}}}},{max(0.05, t):.2f});}})();\n")


def draw(sel, t, d=0.6):
    return f"    tl.fromTo('{sel}',{{opacity:0,strokeDashoffset:100}},{{opacity:1,strokeDashoffset:0,duration:{d},ease:'power2.inOut'}},{max(0.05, t):.2f});\n"


def grow(sel, t, d=0.6, origin='50% 100%'):
    return f"    tl.fromTo('{sel}',{{autoAlpha:0,scaleY:0,transformOrigin:'{origin}'}},{{autoAlpha:1,scaleY:1,duration:{d},ease:'power3.out'}},{max(0.05, t):.2f});\n"


def growx(sel, t, d=0.6):
    return f"    tl.fromTo('{sel}',{{autoAlpha:0,scaleX:0,transformOrigin:'0% 50%'}},{{autoAlpha:1,scaleX:1,duration:{d},ease:'power3.out'}},{max(0.05, t):.2f});\n"


def smash(T):
    return (f"    tl.fromTo('#cutflash',{{opacity:0}},{{opacity:0.55,duration:0.05,ease:'none'}},{T:.2f});\n"
            f"    tl.to('#cutflash',{{opacity:0,duration:0.16,ease:'power1.in'}},{T + 0.06:.2f});\n"
            f"    tl.fromTo('#content',{{scale:1}},{{scale:0.986,duration:0.06,ease:'power1.out'}},{T:.2f});\n"
            f"    tl.to('#content',{{scale:1,duration:0.14,ease:'power2.out'}},{T + 0.07:.2f});\n")


# ---------------- 01 HOOK (fixed brand layout + Bot Bán Hàng masthead) ----------------
HOOK_CSS = """
.hk-photo { position:absolute; left:0; right:0; top:0; height:720px; overflow:hidden; background:#000; }
.hk-photo img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:0 50%; transform-origin:0 100%; }
.hk-credit { position:absolute; right:24px; top:664px; padding:5px 10px; border-radius:6px; background:rgba(11,14,20,0.78); font-weight:500; font-size:22px; color:rgba(255,255,255,0.9); }
.hk-panel { position:absolute; left:0; right:0; top:720px; bottom:0; background:#0B0E14; padding:62px 60px 80px; display:flex; flex-direction:column; align-items:flex-start; }
.hk-masthead { display:flex; align-items:center; gap:13px; margin-bottom:42px; opacity:0; }
.hk-logo { width:52px; height:52px; flex:none; } .hk-logo img { display:block; width:100%; height:100%; }
.hk-mw { font-weight:800; font-size:30px; letter-spacing:0.01em; color:#fff; }
.hk-sep { width:2px; height:34px; background:rgba(255,255,255,0.35); margin:0 6px; flex:none; }
.hk-bbh { width:48px; height:52px; flex:none; } .hk-bbh img { display:block; width:100%; height:100%; }
.hk-bbw { font-weight:700; font-size:26px; letter-spacing:0.01em; color:rgba(255,255,255,0.92); }
.hk-badge { display:inline-flex; align-items:center; gap:12px; padding:8px 18px 8px 8px; border-radius:100px; border:1.5px solid rgba(255,90,31,0.85); background:rgba(255,90,31,0.1); margin-bottom:46px; opacity:0; }
.hk-badge .rg { width:30px; height:30px; border-radius:50%; border:3px solid #FF5A1F; display:flex; align-items:center; justify-content:center; flex:none; }
.hk-badge .rg .dot { width:7px; height:7px; border-radius:50%; background:#FF5A1F; }
.hk-badge span.lbl { font-weight:500; font-size:22px; letter-spacing:0.03em; color:#fff; white-space:nowrap; }
.hk-name-wrap { overflow:hidden; padding-top:26px; margin-top:-26px; } .hk-name-wrap + .hk-name-wrap { padding-top:64px; margin-top:-56px; }
.hk-name { font-weight:900; font-size:120px; line-height:1.16; letter-spacing:-0.02em; color:#FF5A1F; white-space:nowrap; }
.hk-name.w { color:#fff; font-size:80px; line-height:1.18; }
.hk-tags { display:flex; flex-direction:column; gap:24px; margin-top:40px; }
.hk-tag { display:flex; align-items:center; font-weight:800; font-size:42px; line-height:1.2; color:#FF5A1F; opacity:0; } .hk-tag.warn { color:#FF4438; }
.hk-tag .dot { display:inline-block; width:16px; height:16px; border-radius:50%; background:currentColor; margin-right:18px; flex:none; }
"""
frames['01-hook'] = frame('01-hook', HOOK_CSS, """
<div class="hk-photo"><img src="assets/img/article-hero.jpg" alt=""></div>
<div class="hk-credit">Ảnh: VnExpress</div>
<div class="hk-panel">
  <div class="hk-masthead"><div class="hk-logo"><img src="public/logo.png" alt=""></div><div class="hk-mw">Tin Tức Số</div><div class="hk-sep"></div><div class="hk-bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></div><div class="hk-bbw">Bot Bán Hàng</div></div>
  <div class="hk-badge"><span class="rg"><span class="dot"></span></span><span class="lbl">Nguồn: Tin tức 24h · 25/12/2026</span></div>
  <div class="hk-name-wrap"><div class="hk-name w" id="hk-name1">Tài khoản trực tuyến</div></div>
  <div class="hk-name-wrap"><div class="hk-name" id="hk-name2">Liên kết VNeID</div></div>
  <div class="hk-tags">
    <div class="hk-tag" id="hk-t1"><span class="dot"></span>Hạn chung: trước 31/12/2026</div>
    <div class="hk-tag warn" id="hk-t2"><span class="dot"></span>Ngân hàng: trước 30/6/2027</div>
  </div>
</div>
""", f"""
    tl.fromTo('.hk-photo img',{{scale:1.10}},{{scale:1.0,duration:1.4,ease:'power2.out'}},0);
    tl.to('.hk-photo img',{{scale:1.05,duration:{FD[0] - 1.5:.2f},ease:'none'}},1.4);
    tl.fromTo('.hk-masthead',{{autoAlpha:0,y:14}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0.3);
    tl.fromTo('.hk-badge',{{autoAlpha:0,scale:0.9}},{{autoAlpha:1,scale:1,duration:0.36,ease:'back.out(1.7)'}},0.52);
    tl.fromTo('#hk-name1',{{yPercent:140}},{{yPercent:0,duration:0.65,ease:'power4.out'}},0.7);
    tl.fromTo('#hk-name2',{{yPercent:100}},{{yPercent:0,duration:0.65,ease:'power4.out'}},0.9);
    tl.fromTo('#hk-name2',{{autoAlpha:0}},{{autoAlpha:1,duration:0.12,ease:'none'}},0.9);
    tl.fromTo('#hk-t1',{{autoAlpha:0,x:-18}},{{autoAlpha:1,x:0,duration:0.36,ease:'power2.out'}},1.9);
    tl.fromTo('#hk-t2',{{autoAlpha:0,x:-18}},{{autoAlpha:1,x:0,duration:0.36,ease:'power2.out'}},2.5);
""")
sfx += [('impact-bass-1.mp3', 0.32, 0.6, 0.35)]



# ================= style 6-ring-progress (index 5) =================
IC = {
    'user': '<circle cx="32" cy="22" r="11"/><path d="M10 56C10 42 20 38 32 38S54 42 54 56"/>',
    'id': '<rect x="7" y="14" width="50" height="36" rx="5"/><circle cx="22" cy="28" r="5"/><path d="M13 42C13 36 31 36 31 42M38 26H50M38 34H50"/>',
    'net': '<circle cx="16" cy="32" r="7"/><circle cx="46" cy="16" r="7"/><circle cx="46" cy="48" r="7"/><path d="M22 28.5L40 19.5M22 35.5L40 44.5"/>',
    'chart': '<path d="M10 10V54H56M18 42L29 30L38 37L54 18M44 18H54V28"/>',
    'tel': '<path d="M32 58V30M20 58H44M22 20a14 14 0 0 1 20 0M14 12a26 26 0 0 1 36 0"/><circle cx="32" cy="27" r="3"/>',
    'edu': '<path d="M6 25L32 13L58 25L32 37ZM17 31V45C22 51 42 51 47 45V31M58 25V42"/>',
    'med': '<rect x="10" y="10" width="44" height="44" rx="8"/><path d="M32 21V43M21 32H43"/>',
    'bill': '<path d="M15 8H49V56L43 51L37.500 56L32 51L26.500 56L21 51L15 56ZM23 20H41M23 29H41M23 38H34"/>',
    'shop': '<path d="M12 28V54H52V28M8 28L14 12H50L56 28ZM26 54V38H38V54"/>',
    'live': '<rect x="7" y="17" width="34" height="30" rx="5"/><path d="M41 28L57 20V44L41 36"/>',
    'link': '<path d="M27 37L37 27M29 19L35 13A11.300 11.300 0 0 1 51 29L45 35M35 45L29 51A11.300 11.300 0 0 1 13 35L19 29"/>',
    'check': '<path d="M14 34L27 47L51 19"/>',
    'cart': '<path d="M6 12H14L21 40H48L54 20H17"/><circle cx="25" cy="50" r="4"/><circle cx="44" cy="50" r="4"/>',
    'globe': '<circle cx="32" cy="32" r="24"/><path d="M8 32H56M32 8C20 22 20 42 32 56M32 8C44 22 44 42 32 56"/>',
    'web': '<rect x="7" y="11" width="50" height="42" rx="5"/><path d="M7 23H57M32 29V40"/><circle cx="32" cy="46.500" r="0.8"/>',
    'shield': '<path d="M32 8L54 16V32C54 46 44 54 32 58C20 54 10 46 10 32V16ZM22 33L30 41L43 25"/>',
}


def ic(n, px, color='#FF5A1F', sw=4):
    return f'<svg class="ig" viewBox="0 0 64 64" style="width:{px}px;height:{px}px;stroke:{color};stroke-width:{sw}">{IC[n]}</svg>'


def at(h, x, y):
    return h.replace('style="', f'style="left:{x}px;top:{y}px;', 1)


RING = """
.abs { position:absolute; opacity:0; }
.ring svg.ig { position:static; inset:auto; transform:none; fill:none; stroke-linecap:round; stroke-linejoin:round; overflow:visible; }
.ring { opacity:0; }
"""


def rin(sel, t, d=0.4):
    return f"    tl.fromTo('{sel}',{{autoAlpha:0,scale:0.8}},{{autoAlpha:1,scale:1,duration:{d},ease:'back.out(1.5)'}},{max(0.05, t):.2f});\n"


# ---------------- 02 WHAT: photo, then account ring <-> identity ring close and get linked ----------------
t_nd = find(2, 'nghị'); t_dd = find(2, 'định', 2); t_moc = find(2, 'mốc'); t_28 = find(2, '28')
frames['02-what'] = frame('02-what', RING + """
#w-img { left:64px; width:952px; top:370px; height:470px; } #w-img img { object-position:0% 30%; }
#w-line { position:absolute; left:372px; top:985px; width:336px; height:8px; border-radius:4px; background:linear-gradient(90deg,#FF5A1F,#FF4438); opacity:0; }
#w-lk { left:372px; width:336px; top:930px; text-align:center; font-weight:800; font-size:33px; white-space:nowrap; }
.w-n { width:340px; top:1104px; text-align:center; font-weight:700; font-size:30px; white-space:nowrap; }
#w-c { left:64px; width:952px; top:1170px; height:310px; padding:32px 40px; border-color:rgba(255,90,31,0.75); }
#w-c .t { margin-top:8px; font-weight:900; font-size:60px; line-height:1.16; white-space:nowrap; } #w-c .s { margin-top:18px; font-weight:600; font-size:35px; line-height:1.34; color:rgba(255,255,255,0.92); }
""", f"""
<div class="kick" id="w-k"><span class="bar"></span>Chuyện gì xảy ra</div>
<div class="imgcard" id="w-img"><img id="w-i" src="assets/img/article-hero.jpg" alt=""><div class="credit">Ảnh: VnExpress</div></div>
<div id="w-line"></div><div class="abs" id="w-lk">Liên kết, xác thực</div>
{at(ring('w1', 216, 6, center=ic('user', 96, '#FFFFFF')), 148, 874)}{at(ring('w2', 216, 6, center=ic('id', 100)), 716, 874)}
<div class="abs w-n" id="w-n1" style="left:86px">Tài khoản trực tuyến</div><div class="abs w-n" id="w-n2" style="left:654px">Định danh điện tử</div>
<div class="card" id="w-c"><div class="lab">Căn cứ</div><div class="t">Nghị định <span class="o">320/2026/NĐ-CP</span></div><div class="abs s" id="w-s" style="left:40px;right:40px">Mốc 31/12 áp dụng cho tài khoản tạo <span class="o" style="font-weight:800">trước 28/9/2026</span>, ngày nghị định có hiệu lực</div></div>
""", fade('#w-k', 0.05, x=-16, y=0) + slide('#w-img', 0.1, y=50) + f"    tl.fromTo('#w-i',{{scale:1}},{{scale:1.06,duration:{FD[1] - 0.4:.2f},ease:'none',transformOrigin:'30% 40%'}},0.2);\n"
    + slide('#w-c', t_nd, y=50) + rin('#w1', t_dd - 0.5) + fill('#w1a', 100, t_dd - 0.4, 0.8) + fade('#w-n1', t_dd - 0.3)
    + rin('#w2', t_dd - 0.2) + fill('#w2a', 100, t_dd - 0.1, 0.8) + fade('#w-n2', t_dd) + growx('#w-line', t_dd + 0.6, 0.5) + fade('#w-lk', t_dd + 0.8)
    + fade('#w-s', t_moc))
sfx += [('whoosh-short.mp3', FS[1] - 0.1, 0.5, 0.28), ('pop.mp3', FS[1] + t_nd, 0.4, 0.24), ('click-soft.mp3', FS[1] + t_dd + 0.9, 0.3, 0.28), ('pop.mp3', FS[1] + t_moc, 0.4, 0.22)]

# ---------------- 03 FACTS: six fields as mini radials + e-commerce trio ----------------
F6 = [('net', 'Mạng xã hội<br>tại Việt Nam', find(3, 'mạng')), ('chart', 'Chứng khoán', find(3, 'chứng')), ('tel', 'Viễn thông', find(3, 'viễn')),
      ('edu', 'Giáo dục', find(3, 'giáo')), ('med', 'Khám<br>chữa bệnh', find(3, 'khám')), ('bill', 'Hóa đơn<br>điện tử', find(3, 'hóa'))]
fb, fj = '', ''
for k, (i, nm, t) in enumerate(F6):
    x, y = 64 + (k % 2) * 486, 370 + (k // 2) * 218
    fb += f'<div class="card fc" id="fc{k}" style="left:{x}px;top:{y}px">{at(ring(f"fr{k}", 146, 7, center=ic(i, 66)), 24, 25)}<div class="nm">{nm}</div></div>'
    fj += slide(f'#fc{k}', t - 0.15, d=0.35, y=30) + f"    tl.set('#fr{k}',{{autoAlpha:1}},{max(0.05, t - 0.15):.2f});\n" + fill(f'#fr{k}a', 100, t - 0.05, 0.6)
t_tm = find(3, 'với'); T3 = [('shop', 'Người bán', find(3, 'người')), ('live', 'Người phát<br>trực tiếp<br>bán hàng', find(3, 'người', 1)), ('link', 'Người<br>tiếp thị<br>liên kết', find(3, 'người', 2))]
tb, tj = '', ''
for k, (i, nm, t) in enumerate(T3):
    x = 30 + k * 304
    tb += at(ring(f'ft{k}', 150, 7, center=ic(i, 68, '#FFFFFF')), x + 67, 88) + f'<div class="abs tn" id="fn{k}" style="left:{x}px">{nm}</div>'
    tj += rin(f'#ft{k}', t - 0.1) + fill(f'#ft{k}a', 100, t, 0.6) + fade(f'#fn{k}', t + 0.05)
frames['03-facts'] = frame('03-facts', RING + """
.fc { width:466px; height:198px; } .fc .nm { position:absolute; left:192px; right:10px; top:0; bottom:0; display:flex; align-items:center; font-weight:800; font-size:35px; line-height:1.2; }
#f-t { left:64px; width:952px; top:1034px; height:446px; border-color:rgba(255,90,31,0.75); }
#f-t .lab { position:absolute; left:0; right:0; top:30px; text-align:center; color:#FF5A1F; }
.tn { top:254px; width:284px; text-align:center; font-weight:800; font-size:36px; line-height:1.22; }
""", f"""
<div class="kick" id="f-k"><span class="bar"></span>Lĩnh vực được nêu tên</div>
{fb}
<div class="card" id="f-t"><div class="lab">Thương mại điện tử: ai được nêu?</div>{tb}</div>
""", fade('#f-k', 0.05, x=-16, y=0) + fj + smash(t_tm - 0.06) + slide('#f-t', t_tm, y=60) + tj)
sfx += [('whoosh-short.mp3', FS[2] - 0.1, 0.5, 0.25), ('pop.mp3', FS[2] + F6[0][2], 0.4, 0.22), ('pop.mp3', FS[2] + F6[3][2], 0.4, 0.22), ('click-soft.mp3', FS[2] + t_tm - 0.06, 0.3, 0.3)]

# ---------------- 04 DATA: giant ring 89/94 days + bank ring 89/275 (true ratios) ----------------
t_co = find(4, 'nhóm'); t_94 = find(4, '94'); t_89 = find(4, '89'); t_rg = find(4, 'riêng'); t_30 = find(4, '30')
frames['04-data'] = frame('04-data', RING + """
#d-h { left:64px; right:64px; top:362px; text-align:center; font-weight:800; font-size:46px; }
#dA .n { font-weight:900; font-size:236px; line-height:1; letter-spacing:-0.04em; color:#FF5A1F; } #dA .u { font-weight:800; font-size:46px; margin-top:6px; } #dA .s { font-weight:600; font-size:31px; margin-top:10px; color:rgba(255,255,255,0.8); }
#d-c { left:64px; width:952px; top:1120px; height:360px; }
#dB .n { font-weight:900; font-size:84px; line-height:1; } #dB .s { font-weight:700; font-size:25px; margin-top:4px; }
#d-c .tx { position:absolute; left:366px; top:46px; right:30px; } #d-c .t { margin-top:8px; font-weight:900; font-size:58px; line-height:1.16; white-space:nowrap; } #d-c .p { margin-top:16px; font-weight:500; font-size:29px; line-height:1.36; color:rgba(255,255,255,0.82); }
""", f"""
<div class="kick" id="d-k"><span class="bar"></span>Hai thời hạn</div>
<div class="abs" id="d-h">Hạn chung: <span class="o">trước 31/12/2026</span></div>
{at(ring('dA', 640, 6, center='<div class="n" id="d-n">0</div><div class="u">trên 94 ngày</div><div class="s">đã trôi qua, tính đến 26/12</div>'), 220, 446)}
<div class="card" id="d-c">{at(ring('dB', 290, 8, '#FFFFFF', center='<div class="n" id="d-m">0</div><div class="s">trên 275 ngày</div>'), 40, 35)}
<div class="tx"><div class="lab">Riêng ngân hàng</div><div class="t">Trước 30/6/2027</div><div class="p">Cùng tính từ 28/9/2026, ngày nghị định có hiệu lực. Số ngày do kênh tự tính.</div></div></div>
""", fade('#d-k', 0.05, x=-16, y=0) + rin('#dA', 0.25, 0.5) + fade('#d-h', t_co - 0.1) + fill('#dAa', 89 / 94 * 100, t_89 - 1.1, 1.3) + count('#d-n', 0, 89, t_89 - 1.1, 1.3)
    + "    tl.to('#dA .ctr',{keyframes:[{scale:1.05,duration:0.16,ease:'power2.out'},{scale:1,duration:0.24,ease:'power2.inOut'}]}," + f"{t_89 + 0.25:.2f});\n"
    + smash(t_rg - 0.06) + slide('#d-c', t_rg, y=60) + f"    tl.set('#dB',{{autoAlpha:1}},{t_rg:.2f});\n" + fill('#dBa', 89 / 275 * 100, t_30 - 0.9, 0.9) + count('#d-m', 0, 89, t_30 - 0.9, 0.9))
sfx += [('whoosh-short.mp3', FS[3] - 0.1, 0.5, 0.25), ('impact-bass-1.mp3', FS[3] + t_89 + 0.15, 0.6, 0.32), ('click-soft.mp3', FS[3] + t_rg - 0.06, 0.3, 0.3)]

# ---------------- 05 CONTEXT: scope — full ring / empty ring / segmented ring ----------------
t_s = find(5, 'sàn'); t_mua = find(5, 'người'); t_kh = find(5, 'không'); t_xb = find(5, 'dịch'); t_khi = find(5, 'khi')
seg = ''.join(f'<path class="sg" d="M50 6A44 44 0 0 1 80.500 18.300" transform="rotate({k * 60} 50 50)"/>' for k in range(6))
frames['05-context'] = frame('05-context', RING + """
.rw { left:64px; width:952px; height:354px; } .rw .tx { position:absolute; left:336px; right:34px; top:0; bottom:0; display:flex; flex-direction:column; justify-content:center; }
.rw .t { margin-top:10px; font-weight:900; font-size:46px; line-height:1.18; } .rw .s { margin-top:12px; font-weight:600; font-size:32px; line-height:1.32; color:rgba(255,255,255,0.85); }
.sg { fill:none; stroke:#FF5A1F; stroke-width:7; stroke-linecap:round; opacity:0; }
""", f"""
<div class="kick" id="c-k"><span class="bar"></span>Ai trong, ai ngoài phạm vi</div>
<div class="card rw" id="c1" style="top:370px;border-color:rgba(255,90,31,0.75)">{at(ring('cA', 250, 7, center=ic('check', 124, '#FF5A1F', 6)), 44, 50)}<div class="tx"><div class="lab o">Có tên trong quy định</div><div class="t">Người bán, livestream<br>bán hàng, tiếp thị<br>liên kết</div></div></div>
<div class="card rw" id="c2" style="top:748px">{at(ring('cB', 250, 7, 'rgba(255,255,255,0.45)', center=ic('cart', 112, '#FFFFFF')), 44, 50)}<div class="tx"><div class="lab">Không được nêu tên</div><div class="t">Người chỉ mua hàng</div><div class="s">Trên sàn thương mại điện tử</div></div></div>
<div class="card rw" id="c3" style="top:1126px">{at(ring('cC', 250, 7, center=ic('globe', 116, '#FFFFFF')), 44, 50).replace('</svg><div class="ctr">', seg + '</svg><div class="ctr">', 1)}<div class="tx"><div class="lab o">Có điều kiện</div><div class="t" style="font-size:43px;white-space:nowrap">Dịch vụ xuyên biên giới</div><div class="s">Khi nền tảng đủ điều kiện và đã kết nối với hệ thống định danh</div></div></div>
""", fade('#c-k', 0.05, x=-16, y=0) + "    tl.set(['#cA','#cB','#cC'],{autoAlpha:1},0.05);\n"
    + slide('#c1', 0.45, y=50) + fill('#cAa', 100, 0.7, 1.0) + slide('#c2', t_mua - 0.15, y=50) + slide('#c3', t_xb - 0.1, y=50)
    + "    tl.fromTo('.sg',{opacity:0},{opacity:1,duration:0.3,stagger:0.28,ease:'power1.out'}," + f"{t_khi:.2f});\n")
sfx += [('whoosh-short.mp3', FS[4] - 0.1, 0.5, 0.25), ('pop.mp3', FS[4] + 0.5, 0.4, 0.22), ('pop.mp3', FS[4] + t_mua - 0.1, 0.4, 0.24), ('pop.mp3', FS[4] + t_xb - 0.05, 0.4, 0.24)]

# ---------------- 06 IMPACT: two large rings side by side ----------------
t_ca = find(6, 'công'); t_du = find(6, 'dụ'); t_kc = find(6, 'khuyến'); t_ud = find(6, 'ứng'); t_kt = find(6, 'kiểm')
frames['06-impact'] = frame('06-impact', RING + """
.im { top:370px; width:466px; height:1110px; text-align:center; } .im .lab { position:absolute; left:0; right:0; top:452px; }
.im .t { position:absolute; left:24px; right:24px; top:500px; font-weight:900; font-size:52px; line-height:1.16; }
.im .b { left:28px; right:28px; padding-top:28px; border-top:2px solid rgba(255,255,255,0.14); font-weight:600; font-size:35px; line-height:1.34; color:rgba(255,255,255,0.94); }
""", f"""
<div class="kick" id="i-k"><span class="bar"></span>Đã có trang giả mạo</div>
<div class="card im" id="i1" style="left:64px;border-color:rgba(255,68,56,0.75)">{at(ring('iA', 360, 7, '#FF4438', center=ic('web', 168, '#FF4438')), 52, 56)}<div class="lab">Đã phát hiện</div><div class="t r">Trang web giả hệ thống VNeID</div><div class="abs b" id="i1a" style="top:720px">Công an Hải Phòng phát hiện</div><div class="abs b" id="i1b" style="top:890px">Dụ cung cấp <b>mật khẩu</b> và <b>mã xác thực OTP</b></div></div>
<div class="card im" id="i2" style="left:550px;border-color:rgba(255,90,31,0.75)">{at(ring('iB', 360, 7, center=ic('shield', 168)), 52, 56)}<div class="lab">Khuyến cáo</div><div class="t o">Kiểm tra trước khi đăng nhập</div><div class="abs b" id="i2a" style="top:720px">Chỉ dùng <b>ứng dụng chính thức</b></div><div class="abs b" id="i2b" style="top:890px">Kiểm tra kỹ <b>địa chỉ trang web</b></div></div>
""", fade('#i-k', 0.05, x=-16, y=0) + "    tl.set(['#iA','#iB'],{autoAlpha:1},0.05);\n" + slide('#i1', 0.2, y=0, x=-80) + fill('#iAa', 100, 0.5, 1.1)
    + fade('#i1a', t_ca) + fade('#i1b', t_du) + smash(t_kc - 0.06) + slide('#i2', t_kc, y=0, x=80) + fill('#iBa', 100, t_kc + 0.2, 1.1) + fade('#i2a', t_ud - 0.1) + fade('#i2b', t_kt - 0.1))
sfx += [('whoosh-short.mp3', FS[5] - 0.1, 0.5, 0.25), ('pop.mp3', FS[5] + t_du, 0.4, 0.22), ('click-soft.mp3', FS[5] + t_kc - 0.06, 0.3, 0.3)]

# ---------------- 07 CTA (fixed brand layout, orange) ----------------
t_bao = find(7, 'giúp'); t_hay = find(7, 'hay'); t_khep = find(7, 'thêm'); t_hay2 = find(7, 'hãy')
CTA_CSS = """
#root::before { content:""; position:absolute; inset:0; background:radial-gradient(80% 50% at 50% 38%, rgba(255,90,31,0.16), transparent 60%); }
.t-wrap { position:absolute; left:64px; right:64px; top:330px; text-align:center; }
.t-kicker { font-weight:700; font-size:28px; letter-spacing:0.26em; text-transform:uppercase; color:#FF5A1F; opacity:0; }
.t-head { margin-top:34px; font-weight:900; font-size:68px; line-height:1.16; color:#fff; }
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
.t-vs { display:flex; align-items:center; font-weight:900; font-size:36px; color:rgb(150,140,138); opacity:0; }
.t-cta { display:inline-flex; align-items:center; gap:18px; margin-top:70px; padding:24px 42px; border-radius:100px; background:#FF5A1F; opacity:0; }
.t-cta .ico { width:42px; height:42px; flex:none; border-radius:12px 12px 12px 4px; background:#fff; position:relative; }
.t-cta .ico::before { content:""; position:absolute; left:9px; top:13px; right:9px; height:4px; border-radius:2px; background:#FF5A1F; box-shadow:0 9px 0 #FF5A1F; }
.t-cta span { font-weight:800; font-size:36px; letter-spacing:0.01em; color:#1a0800; }
.t-sign { position:absolute; left:0; right:0; top:1440px; display:flex; align-items:center; justify-content:center; gap:12px; opacity:0; }
.t-sign .m { width:44px; height:44px; } .t-sign .b { width:41px; height:44px; }
.t-sign .w { font-weight:800; font-size:30px; color:rgba(255,255,255,0.85); }
.t-sign .sp { width:1.5px; height:30px; background:rgba(255,255,255,0.35); margin:0 4px; }
"""
frames['07-cta'] = frame('07-cta', CTA_CSS, """
<div class="t-wrap">
  <div class="t-kicker" id="t-kicker">Góc nhìn của bạn</div>
  <div class="t-head"><div class="ln"><span id="t-h1">Bắt buộc định danh:</span></div><div class="ln"><span id="t-h2"><span class="o">mạng an toàn hơn</span></span></div><div class="ln"><span id="t-h3">hay <span class="r">thêm nỗi lo dữ liệu</span>?</span></div></div>
  <div class="t-sub" id="t-sub">Hạn chung: trước 31/12/2026</div>
  <div class="t-opts">
    <div class="t-opt up" id="t-o1"><div class="emo"></div><div class="olab">Môi trường mạng<br>an toàn hơn</div></div>
    <div class="t-vs" id="t-vs">VS</div>
    <div class="t-opt down" id="t-o2"><div class="emo"></div><div class="olab">Nỗi lo dữ liệu<br>cá nhân</div></div>
  </div>
  <div class="t-cta" id="t-cta"><span class="ico"></span><span>Bình luận quan điểm của bạn</span></div>
</div>
<div class="t-sign" id="t-sign"><img class="m" src="public/logo.png" alt=""><span class="w">Tin Tức Số</span><span class="sp"></span><img class="b" src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></div>
""", f"""    tl.fromTo('#t-kicker',{{autoAlpha:0,y:-12}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0.05);
    tl.fromTo('#t-h1',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},0.2);
    tl.fromTo('#t-h2',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},0.4);
    tl.fromTo('#t-h3',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},0.6);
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


# hiển thị đúng chữ của SCRIPT.md (STT khớp từng từ), chỉ dùng STT cho mốc thời gian
for _i, _l in enumerate(open('SCRIPT.md', encoding='utf-8').read().strip().split('\n')):
    _t = _l.split()
    assert len(_t) == len(STT[_i]), (_i + 1, len(_t), len(STT[_i]))
    for _k, _w in enumerate(_t):
        DISP[(_i + 1, _k)] = _w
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
        if len(cur) >= 6 or len(txt) > 26 or (end_punct and len(cur) >= 3) or (w['text'][-1] == '.' and len(cur) >= 2):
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


rnd = mulberry32(20261226)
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
<div id="brand-anchor"><div id="ba-source"><span class="dot"></span><span>Nguồn: Tin tức 24h, VnExpress</span></div><div id="ba-brand"><span class="mark"><img src="public/logo.png" alt=""></span><span class="word">Tin Tức Số</span><span class="sep"></span><span class="bbh"><img src="public/logo-bbh-mark.png" alt="Bot Bán Hàng"></span></div></div>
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
