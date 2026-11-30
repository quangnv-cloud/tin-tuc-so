#!/usr/bin/env python3
"""Build index.html + 7 frames for tet-duong-lich-2027-nghi-ba-ngay (style 4-split-comparison).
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
frames['01-hook'] = frame('01-hook', """
.hk-photo { position:absolute; left:0; right:0; top:0; height:860px; overflow:hidden; background:#05070c; }
.hk-photo img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:78% 50%; }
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
    <div class="hk-photo"><img src="assets/img/article-hero.jpg" alt=""><div class="hk-scrim"></div><div class="credit" style="top:24px;bottom:auto;right:24px;">Đồ họa: VnExpress</div></div>
    <div class="hk-panel">
      <div class="hk-masthead"><div class="hk-logo"><img src="public/logo.png" alt=""></div><div class="hk-mw">Tin Tức Số</div></div>
      <div class="hk-badge"><span class="d"></span><span>Nguồn: VnExpress · 30/11/2026</span></div>
      <div class="hk-name-wrap"><div class="hk-name" id="hk-n1">Tết Dương lịch 2027</div></div>
      <div class="hk-name-wrap"><div class="hk-name o" id="hk-n2">3 ngày<small>nghỉ liên tiếp</small></div></div>
      <div class="hk-sub" id="hk-sub">Từ <b>1/1</b> đến hết <b>3/1/2027</b></div>
      <div class="hk-tags">
        <div class="hk-tag" id="hk-t1"><span class="dot"></span>Nghỉ liền thứ sáu – Chủ nhật</div>
        <div class="hk-tag warn" id="hk-t2"><span class="dot"></span>Có người vẫn đi làm thứ bảy</div>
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

# ---------------- 02 WHAT HAPPENED (vertical split: photo left | panel right) ----------------
d = FD[1]
t_nam = find(2, 'Năm')
t_sau = find(2, 'Sáu')
t_tu = find(2, 'từ')
frames['02-what'] = frame('02-what', """
.w-split { position:absolute; left:48px; right:48px; top:380px; height:820px; }
.w-photo { position:absolute; left:0; top:0; width:470px; height:820px; border-radius:22px; overflow:hidden; background:#05070c; box-shadow:0 0 40px rgba(255,90,31,0.14); opacity:0; }
.w-photo img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:83% 50%; }
.w-photo .shade { position:absolute; inset:0; background:linear-gradient(180deg, rgba(11,14,20,0) 55%, rgba(11,14,20,0.75) 100%); }
.w-split .vdiv { left:500px; top:0; height:820px; }
.w-panel { position:absolute; left:536px; right:0; top:0; height:820px; display:flex; flex-direction:column; justify-content:center; gap:22px; }
.w-lab { font-weight:600; font-size:28px; letter-spacing:0.12em; text-transform:uppercase; color:rgba(255,255,255,0.6); opacity:0; }
.w-date { font-weight:900; font-size:96px; line-height:1; letter-spacing:-0.03em; color:#fff; opacity:0; }
.w-arrow { font-weight:700; font-size:34px; color:rgba(255,255,255,0.75); opacity:0; }
.w-day { font-weight:900; font-size:84px; line-height:1; color:#FF5A1F; opacity:0; }
.w-law { margin-top:14px; padding:18px 20px; border-radius:14px; border:2px solid rgba(255,90,31,0.7); background:rgba(255,90,31,0.08); font-weight:700; font-size:26px; line-height:1.35; color:#fff; opacity:0; }
.w-law b { color:#FF5A1F; }
.w-bottom { position:absolute; left:64px; right:64px; top:1250px; }
.w-head { font-weight:800; font-size:52px; line-height:1.18; color:#fff; opacity:0; }
.w-head b { color:#FF5A1F; font-weight:900; }
.w-days { display:flex; gap:18px; margin-top:30px; }
.w-dd { flex:1; padding:16px 0; border-radius:12px; text-align:center; background:#FF5A1F; color:#0B0E14; font-weight:900; font-size:34px; opacity:0; }
""", """
    <div id="content">
    <div class="kick" id="w-k"><span class="bar"></span>Chuyện gì xảy ra</div>
    <div class="w-split">
      <div class="w-photo" id="w-photo"><img src="assets/img/article-hero.jpg" alt=""><div class="shade"></div><div class="credit">Đồ họa: VnExpress</div></div>
      <div class="vdiv" id="w-div"></div>
      <div class="w-panel">
        <div class="w-lab" id="w-lab">Tết Dương lịch</div>
        <div class="w-date" id="w-date">1/1/2027</div>
        <div class="w-arrow" id="w-arrow">rơi vào</div>
        <div class="w-day" id="w-day">Thứ sáu</div>
        <div class="w-law" id="w-law">Bộ luật Lao động: <b>1 ngày</b> nghỉ hưởng nguyên lương</div>
      </div>
    </div>
    <div class="w-bottom">
      <div class="w-head" id="w-head">Kỳ nghỉ kéo dài từ <b>1/1</b> đến hết <b>3/1</b></div>
      <div class="w-days"><div class="w-dd" id="w-d1">T6 · 1/1</div><div class="w-dd" id="w-d2">T7 · 2/1</div><div class="w-dd" id="w-d3">CN · 3/1</div></div>
    </div>
    </div>
""", f"""
    tl.fromTo('#w-k',{{autoAlpha:0,x:-16}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},0.02);
    tl.fromTo('#w-photo',{{autoAlpha:0,x:-60}},{{autoAlpha:1,x:0,duration:0.6,ease:'power3.out'}},0.1);
    tl.to('#w-div',{{scaleY:1,duration:0.6,ease:'power2.out'}},0.3);
    tl.fromTo('#w-lab',{{autoAlpha:0,x:40}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},0.45);
    tl.fromTo('#w-date',{{autoAlpha:0,x:40}},{{autoAlpha:1,x:0,duration:0.5,ease:'power3.out'}},{find(2, 'ngày') - 0.1:.2f});
    tl.fromTo('#w-law',{{autoAlpha:0,y:20}},{{autoAlpha:1,y:0,duration:0.45,ease:'power2.out'}},{find(2, 'nghỉ') - 0.1:.2f});
    tl.fromTo('#w-arrow',{{autoAlpha:0,x:30}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},{t_nam + 1.4:.2f});
    tl.fromTo('#w-day',{{autoAlpha:0,scale:0.8}},{{autoAlpha:1,scale:1,duration:0.45,ease:'back.out(1.8)'}},{t_sau - 0.15:.2f});
    tl.fromTo('#w-head',{{autoAlpha:0,y:24}},{{autoAlpha:1,y:0,duration:0.5,ease:'power3.out'}},{t_tu - 0.5:.2f});
    tl.fromTo('#w-d1',{{autoAlpha:0,y:20}},{{autoAlpha:1,y:0,duration:0.35,ease:'back.out(1.6)'}},{t_tu + 0.1:.2f});
    tl.fromTo('#w-d2',{{autoAlpha:0,y:20}},{{autoAlpha:1,y:0,duration:0.35,ease:'back.out(1.6)'}},{t_tu + 0.4:.2f});
    tl.fromTo('#w-d3',{{autoAlpha:0,y:20}},{{autoAlpha:1,y:0,duration:0.35,ease:'back.out(1.6)'}},{t_tu + 0.7:.2f});
    tl.to('#w-photo img',{{scale:1.05,duration:{d},ease:'none'}},0);
""")
sfx += [('whoosh-short.mp3', FS[1] - 0.1, 0.5, 0.3), ('pop.mp3', FS[1] + t_sau - 0.1, 0.4, 0.3)]

# ---------------- 03 KEY FACTS (two groups side by side, day rows split by a center rule) ----------------
d = FD[2]
t_nguoi = find(3, 'Người')
t_mot = find(3, 'một')
t_lam = find(3, 'làm')
t_ba = find(3, 'ba')
frames['03-facts'] = frame('03-facts', """
.f-head { position:absolute; left:64px; right:64px; top:370px; font-weight:900; font-size:58px; line-height:1.15; color:#fff; opacity:0; }
.f-head b { color:#FF4438; }
.f-grid { position:absolute; left:48px; right:48px; top:610px; height:850px; }
.f-grid .vdiv { left:490px; top:0; height:850px; }
.f-col { position:absolute; top:0; width:446px; display:flex; flex-direction:column; gap:26px; }
.f-col.l { left:0; } .f-col.r { right:0; }
.f-ch { height:140px; padding:0 22px; border-radius:16px; background:#121724; border:1.5px solid rgba(255,255,255,0.12); display:flex; flex-direction:column; justify-content:center; opacity:0; }
.f-ch .s { font-weight:600; font-size:22px; letter-spacing:0.14em; text-transform:uppercase; color:rgba(255,255,255,0.55); }
.f-ch .t { margin-top:8px; font-weight:800; font-size:34px; line-height:1.15; color:#fff; }
.f-day { height:142px; padding:0 26px; border-radius:16px; display:flex; align-items:center; justify-content:space-between; opacity:0; }
.f-day .dd { font-weight:800; font-size:36px; color:#fff; }
.f-day .st { font-weight:900; font-size:32px; letter-spacing:0.06em; text-transform:uppercase; }
.f-day.off { background:rgba(255,90,31,0.14); border:2px solid rgba(255,90,31,0.8); } .f-day.off .st { color:#FF5A1F; }
.f-day.work { background:rgba(255,68,56,0.16); border:2px solid #FF4438; } .f-day.work .st { color:#FF4438; }
.f-sum { height:136px; border-radius:16px; display:flex; align-items:center; justify-content:center; font-weight:900; font-size:40px; opacity:0; }
.f-sum.o { background:#FF5A1F; color:#0B0E14; } .f-sum.r { background:#FF4438; color:#0B0E14; }
""", """
    <div id="content">
    <div class="kick" id="f-k"><span class="bar"></span>Hai nhóm lao động</div>
    <div class="f-head" id="f-head">Không phải ai cũng nghỉ <b>liền mạch</b></div>
    <div class="f-grid">
      <div class="f-col l">
        <div class="f-ch" id="f-chl"><span class="s">Nhóm 1</span><span class="t">Nghỉ T7 + Chủ nhật</span></div>
        <div class="f-day off" id="f-l1"><span class="dd">T6 · 1/1</span><span class="st">Nghỉ</span></div>
        <div class="f-day off" id="f-l2"><span class="dd">T7 · 2/1</span><span class="st">Nghỉ</span></div>
        <div class="f-day off" id="f-l3"><span class="dd">CN · 3/1</span><span class="st">Nghỉ</span></div>
        <div class="f-sum o" id="f-sl">3 ngày liền</div>
      </div>
      <div class="vdiv" id="f-div"></div>
      <div class="f-col r">
        <div class="f-ch" id="f-chr"><span class="s">Nhóm 2</span><span class="t">Chỉ nghỉ Chủ nhật</span></div>
        <div class="f-day off" id="f-r1"><span class="dd">T6 · 1/1</span><span class="st">Nghỉ</span></div>
        <div class="f-day work" id="f-r2"><span class="dd">T7 · 2/1</span><span class="st">Đi làm</span></div>
        <div class="f-day off" id="f-r3"><span class="dd">CN · 3/1</span><span class="st">Nghỉ</span></div>
        <div class="f-sum r" id="f-sr">Bị ngắt quãng</div>
      </div>
    </div>
    </div>
""", f"""
    tl.fromTo('#f-k',{{autoAlpha:0,x:-16}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},0.02);
    tl.fromTo('#f-head',{{autoAlpha:0,y:20}},{{autoAlpha:1,y:0,duration:0.5,ease:'power3.out'}},0.12);
    tl.to('#f-div',{{scaleY:1,duration:0.7,ease:'power2.out'}},0.4);
    tl.fromTo('#f-chl',{{autoAlpha:0,x:-50}},{{autoAlpha:1,x:0,duration:0.45,ease:'power3.out'}},0.55);
    tl.fromTo('#f-chr',{{autoAlpha:0,x:50}},{{autoAlpha:1,x:0,duration:0.45,ease:'power3.out'}},0.55);
    tl.fromTo('#f-l1',{{autoAlpha:0,x:-50}},{{autoAlpha:1,x:0,duration:0.4,ease:'power3.out'}},0.85);
    tl.fromTo('#f-l2',{{autoAlpha:0,x:-50}},{{autoAlpha:1,x:0,duration:0.4,ease:'power3.out'}},1.0);
    tl.fromTo('#f-l3',{{autoAlpha:0,x:-50}},{{autoAlpha:1,x:0,duration:0.4,ease:'power3.out'}},1.15);
    tl.fromTo('#f-sl',{{autoAlpha:0,scale:0.85}},{{autoAlpha:1,scale:1,duration:0.4,ease:'back.out(1.7)'}},1.4);
    tl.fromTo('#f-r1',{{autoAlpha:0,x:50}},{{autoAlpha:1,x:0,duration:0.4,ease:'power3.out'}},{t_mot - 0.3:.2f});
    tl.fromTo('#f-r2',{{autoAlpha:0,x:50}},{{autoAlpha:1,x:0,duration:0.4,ease:'power3.out'}},{t_lam - 0.15:.2f});
    tl.fromTo('#f-r2',{{scale:1}},{{keyframes:[{{scale:1.05,duration:0.18,ease:'power2.out'}},{{scale:1,duration:0.25,ease:'power2.in'}}]}},{t_lam + 0.8:.2f});
    tl.fromTo('#f-r3',{{autoAlpha:0,x:50}},{{autoAlpha:1,x:0,duration:0.4,ease:'power3.out'}},{t_ba - 0.6:.2f});
    tl.fromTo('#f-sr',{{autoAlpha:0,scale:0.85}},{{autoAlpha:1,scale:1,duration:0.4,ease:'back.out(1.7)'}},{t_ba - 0.1:.2f});
""")
sfx += [('whoosh-short.mp3', FS[2] - 0.1, 0.5, 0.3), ('click-soft.mp3', FS[2] + t_lam - 0.15, 0.3, 0.4)]

# ---------------- 04 DATA MOMENT (two numbers across a pulsing divider) ----------------
d = FD[3]
t300 = find(4, '300%')
t200 = find(4, '200%')
frames['04-data'] = frame('04-data', """
.d-head { position:absolute; left:64px; right:64px; top:370px; font-weight:800; font-size:50px; line-height:1.18; color:#fff; opacity:0; }
.d-head b { color:#FF5A1F; }
.d-blk { position:absolute; left:64px; right:64px; text-align:center; }
.d-blk.a { top:540px; } .d-blk.b { top:1100px; }
.d-lab { font-weight:700; font-size:34px; color:rgba(255,255,255,0.85); opacity:0; }
.d-num { font-weight:900; line-height:1; letter-spacing:-0.04em; opacity:0; }
.d-blk.a .d-num { font-size:250px; line-height:1.15; color:#FF5A1F; text-shadow:0 0 60px rgba(255,90,31,0.35); margin-top:24px; }
.d-blk.b .d-num { font-size:150px; line-height:1.15; color:rgba(255,255,255,0.55); margin-top:16px; }
.d-mid { position:absolute; left:0; right:0; top:1000px; height:60px; }
.d-mid .hdiv { left:120px; right:120px; top:28px; }
.d-vs { position:absolute; left:50%; top:0; width:120px; height:60px; margin-left:-60px; border-radius:30px; background:#0B0E14; border:2px solid #FF5A1F; display:flex; align-items:center; justify-content:center; font-weight:900; font-size:28px; color:#FF5A1F; opacity:0; }
.d-note { position:absolute; left:64px; right:64px; top:1420px; text-align:center; font-weight:500; font-size:28px; line-height:1.4; color:rgba(255,255,255,0.7); opacity:0; }
""", """
    <div id="content">
    <div class="kick" id="d-k"><span class="bar"></span>Nếu phải đi làm</div>
    <div class="d-head" id="d-head">Lương làm thêm <b>tối thiểu</b></div>
    <div class="d-blk a"><div class="d-lab" id="d-la">Làm thêm vào ngày nghỉ lễ</div><div class="d-num" id="d-na">0%</div></div>
    <div class="d-mid"><div class="hdiv" id="d-div"></div><div class="d-vs" id="d-vs">VS</div></div>
    <div class="d-blk b"><div class="d-lab" id="d-lb">Làm thêm vào ngày nghỉ hằng tuần</div><div class="d-num" id="d-nb">0%</div></div>
    <div class="d-note" id="d-note">Mức tối thiểu, chưa kể tiền lương ngày lễ<br>với người hưởng lương theo ngày</div>
    </div>
""", f"""
    tl.fromTo('#d-k',{{autoAlpha:0,x:-16}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},0.02);
    tl.fromTo('#d-head',{{autoAlpha:0,y:20}},{{autoAlpha:1,y:0,duration:0.45,ease:'power3.out'}},0.1);
    tl.fromTo('#d-la',{{autoAlpha:0,y:16}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0.3);
    tl.fromTo('#d-na',{{autoAlpha:0,scale:0.85}},{{autoAlpha:1,scale:1,duration:0.45,ease:'power3.out'}},0.45);
{count('#d-na', 0, 300, 0.5, round(t300 - 0.5, 2), "v+'%'")}
    tl.to('#d-div',{{scaleX:1,duration:0.6,ease:'power2.out'}},0.6);
    tl.fromTo('#d-vs',{{autoAlpha:0,scale:0.5}},{{autoAlpha:1,scale:1,duration:0.35,ease:'back.out(2)'}},0.8);
    tl.fromTo('#d-lb',{{autoAlpha:0,y:16}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0.95);
    tl.fromTo('#d-nb',{{autoAlpha:0,scale:0.85}},{{autoAlpha:1,scale:1,duration:0.45,ease:'power3.out'}},1.05);
{count('#d-nb', 0, 200, 1.1, round(t200 - 1.1, 2), "v+'%'")}
    tl.to('#d-vs',{{keyframes:[{{scale:1.18,duration:0.2,ease:'power2.out'}},{{scale:1,duration:0.3,ease:'power2.in'}}]}},{t300 + 0.05:.2f});
    tl.to('#d-vs',{{keyframes:[{{scale:1.18,duration:0.2,ease:'power2.out'}},{{scale:1,duration:0.3,ease:'power2.in'}}]}},{t200 + 0.05:.2f});
    tl.fromTo('#d-note',{{autoAlpha:0,y:16}},{{autoAlpha:1,y:0,duration:0.45,ease:'power2.out'}},{t200 + 0.4:.2f});
""")
sfx += [('whoosh-short.mp3', FS[3] - 0.1, 0.5, 0.3), ('impact-bass-1.mp3', FS[3] + t300, 0.6, 0.3), ('pop.mp3', FS[3] + t200, 0.4, 0.3)]

# ---------------- 05 CONTEXT (symmetric two-column table: occasion | days) ----------------
d = FD[4]
t13 = find(5, '13')
t_trong = find(5, 'Trong')
t_am = find(5, 'Âm')
t_qk = find(5, 'Quốc')
t_con = find(5, 'còn')
t27 = find(5, '27')
t_van = find(5, 'Văn')
ROWS = [
    ('Tết Dương lịch', '1', 'n'), ('Tết Âm lịch', '5', 'am'), ('Giỗ Tổ Hùng Vương (10/3 âm lịch)', '1', 'n'),
    ('Ngày Thống nhất 30/4', '1', 'n'), ('Quốc tế Lao động 1/5', '1', 'n'), ('Tổ quốc tri ân, Thương binh – Liệt sĩ 27/7', '1', 'r27'),
    ('Quốc khánh', '2', 'qk'), ('Ngày Văn hóa Việt Nam 24/11', '1', 'vh'),
]
rows_html = "\n".join(
    f'        <div class="c-row" id="c-r{k}"><span class="c-nm" id="c-n{k}">{html.escape(n)}</span><span class="c-dv"></span><span class="c-dy" id="c-d{k}">{v}<small>ngày</small></span></div>'
    for k, (n, v, _) in enumerate(ROWS))
hl = {'am': t_am - 0.1, 'qk': t_qk - 0.1, 'r27': t27 - 0.1, 'vh': t_van - 0.1}
rows_js = ""
for k, (n, v, tag) in enumerate(ROWS):
    t = round(t_trong - 0.2 + k * 0.12, 2) if k else round(t_trong - 0.2, 2)
    rows_js += f"    tl.fromTo('#c-n{k}',{{autoAlpha:0,x:-60}},{{autoAlpha:1,x:0,duration:0.38,ease:'power3.out'}},{t:.2f});\n"
    rows_js += f"    tl.fromTo('#c-d{k}',{{autoAlpha:0,x:60}},{{autoAlpha:1,x:0,duration:0.38,ease:'power3.out'}},{t:.2f});\n"
    if tag in hl:
        rows_js += f"    tl.to('#c-r{k}',{{backgroundColor:'rgba(255,90,31,0.16)',borderColor:'rgba(255,90,31,0.85)',duration:0.25,ease:'power1.out'}},{hl[tag]:.2f});\n"
        rows_js += f"    tl.to('#c-d{k}',{{color:'#FF5A1F',duration:0.25,ease:'power1.out'}},{hl[tag]:.2f});\n"
frames['05-context'] = frame('05-context', """
.c-top { position:absolute; left:64px; right:64px; top:360px; display:flex; align-items:flex-end; gap:24px; }
.c-big { font-weight:900; font-size:170px; line-height:0.9; letter-spacing:-0.04em; color:#FF5A1F; opacity:0; text-shadow:0 0 50px rgba(255,90,31,0.3); }
.c-bt { padding-bottom:10px; opacity:0; }
.c-bt .a { font-weight:800; font-size:44px; line-height:1.1; color:#fff; }
.c-bt .b { margin-top:8px; font-weight:600; font-size:28px; color:rgba(255,255,255,0.7); }
.c-tab { position:absolute; left:48px; right:48px; top:580px; display:flex; flex-direction:column; gap:10px; }
.c-hd { display:flex; justify-content:space-between; padding:0 26px 6px; font-weight:700; font-size:22px; letter-spacing:0.16em; text-transform:uppercase; color:rgba(255,255,255,0.5); opacity:0; }
.c-row { position:relative; height:98px; padding:0 26px; border-radius:14px; background:#121724; border:1.5px solid rgba(255,255,255,0.08); display:flex; align-items:center; justify-content:space-between; }
.c-nm { font-weight:700; font-size:31px; line-height:1.15; color:#fff; max-width:700px; opacity:0; }
.c-dv { position:absolute; left:770px; top:20px; bottom:20px; width:2px; background:rgba(255,90,31,0.45); }
.c-dy { width:170px; text-align:right; font-weight:900; font-size:48px; color:#fff; opacity:0; white-space:nowrap; }
.c-dy small { font-weight:600; font-size:24px; color:rgba(255,255,255,0.6); margin-left:8px; }
""", f"""
    <div id="content">
    <div class="kick" id="c-k"><span class="bar"></span>Từ năm 2027</div>
    <div class="c-top"><div class="c-big" id="c-big">0</div><div class="c-bt" id="c-bt"><div class="a">ngày nghỉ lễ, Tết</div><div class="b">hưởng nguyên lương</div></div></div>
    <div class="c-tab">
      <div class="c-hd" id="c-hd"><span>Dịp nghỉ</span><span>Số ngày</span></div>
{rows_html}
    </div>
    </div>
    <div class="cutflash" id="cutflash"></div>
""", f"""
    tl.fromTo('#c-k',{{autoAlpha:0,x:-16}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},0.02);
    tl.fromTo('#c-big',{{autoAlpha:0,scale:0.8}},{{autoAlpha:1,scale:1,duration:0.45,ease:'power3.out'}},0.2);
{count('#c-big', 0, 13, 0.25, round(t13 - 0.25, 2), "v")}
    tl.fromTo('#c-bt',{{autoAlpha:0,x:30}},{{autoAlpha:1,x:0,duration:0.45,ease:'power2.out'}},0.5);
    tl.fromTo('#c-hd',{{autoAlpha:0}},{{autoAlpha:1,duration:0.4,ease:'power1.out'}},0.8);
    tl.fromTo('.c-row',{{autoAlpha:0}},{{autoAlpha:1,duration:0.5,stagger:0.08,ease:'power1.out'}},0.9);
{rows_js}{smash(t_trong - 0.25)}
""")
sfx += [('whoosh-short.mp3', FS[4] - 0.1, 0.5, 0.3), ('click-soft.mp3', FS[4] + t_trong - 0.25, 0.3, 0.4), ('pop.mp3', FS[4] + t13, 0.4, 0.3)]

# ---------------- 06 IMPACT (horizontal split top/bottom: individual vs organization fines) ----------------
d = FD[5]
t_phat = find(6, 'phạt')
t_ca = find(6, 'cá')
t_va = find(6, 'và')
t_to = find(6, 'tổ')
frames['06-impact'] = frame('06-impact', """
.i-law { position:absolute; left:64px; right:64px; top:370px; display:flex; align-items:center; gap:18px; padding:22px 28px; border-radius:16px; border:2px solid rgba(255,68,56,0.8); background:rgba(255,68,56,0.08); opacity:0; }
.i-law .tri { width:0; height:0; border-left:22px solid transparent; border-right:22px solid transparent; border-bottom:38px solid #FF4438; position:relative; flex:none; }
.i-law .tri::after { content:"!"; position:absolute; left:-22px; width:44px; top:9px; text-align:center; font-weight:900; font-size:22px; color:#0B0E14; }
.i-law .tx { font-weight:700; font-size:30px; line-height:1.3; color:#fff; }
.i-law .tx b { color:#FF4438; }
.i-half { position:absolute; left:64px; right:64px; height:430px; display:flex; flex-direction:column; justify-content:center; }
.i-half.t { top:560px; } .i-half.b { top:1030px; }
.i-who { display:flex; align-items:center; gap:16px; font-weight:800; font-size:40px; color:#fff; opacity:0; }
.i-who .ic { width:46px; height:46px; flex:none; position:relative; }
.i-who .ic.p::before { content:""; position:absolute; left:13px; top:0; width:20px; height:20px; border-radius:50%; background:#FF5A1F; }
.i-who .ic.p::after { content:""; position:absolute; left:4px; bottom:0; width:38px; height:20px; border-radius:20px 20px 4px 4px; background:#FF5A1F; }
.i-who .ic.o { border:4px solid #FF5A1F; border-radius:6px; }
.i-who .ic.o::before { content:""; position:absolute; left:6px; right:6px; top:7px; height:5px; background:#FF5A1F; box-shadow:0 10px 0 #FF5A1F, 0 20px 0 #FF5A1F; }
.i-amt { margin-top:18px; display:flex; align-items:baseline; gap:20px; opacity:0; }
.i-amt .n { font-weight:900; font-size:170px; line-height:1.15; letter-spacing:-0.01em; color:#FF4438; white-space:nowrap; }
.i-amt .u { font-weight:700; font-size:44px; color:#fff; }
.i-sub { margin-top:18px; font-weight:500; font-size:28px; color:rgba(255,255,255,0.65); opacity:0; }
.i-mid { position:absolute; left:0; right:0; top:1000px; height:8px; }
.i-mid .hdiv { left:64px; right:64px; top:2px; }
""", """
    <div id="content">
    <div class="kick" id="i-k"><span class="bar"></span>Chế tài</div>
    <div class="i-law" id="i-law"><span class="tri"></span><span class="tx">Nghị định 283/2026: vi phạm quy định <b>nghỉ lễ, Tết</b> bị phạt</span></div>
    <div class="i-half t">
      <div class="i-who" id="i-w1"><span class="ic p"></span>Cá nhân sử dụng lao động</div>
      <div class="i-amt" id="i-a1"><span class="n">10–20</span><span class="u">triệu đồng</span></div>
      <div class="i-sub" id="i-s1">Mức phạt với cá nhân</div>
    </div>
    <div class="i-mid"><div class="hdiv" id="i-div"></div></div>
    <div class="i-half b">
      <div class="i-who" id="i-w2"><span class="ic o"></span>Tổ chức sử dụng lao động</div>
      <div class="i-amt" id="i-a2"><span class="n">20–40</span><span class="u">triệu đồng</span></div>
      <div class="i-sub" id="i-s2">Gấp đôi mức với cá nhân</div>
    </div>
    </div>
    <div class="cutflash" id="cutflash"></div>
""", f"""
    tl.fromTo('#i-k',{{autoAlpha:0,x:-16}},{{autoAlpha:1,x:0,duration:0.4,ease:'power2.out'}},0.02);
    tl.fromTo('#i-law',{{autoAlpha:0,y:20}},{{autoAlpha:1,y:0,duration:0.5,ease:'power3.out'}},0.15);
    tl.fromTo('#i-w1',{{autoAlpha:0,y:-30}},{{autoAlpha:1,y:0,duration:0.45,ease:'power3.out'}},0.7);
    tl.fromTo('#i-w2',{{autoAlpha:0,y:30}},{{autoAlpha:1,y:0,duration:0.45,ease:'power3.out'}},0.85);
    tl.to('#i-div',{{scaleX:1,duration:0.7,ease:'power2.out'}},1.0);
    tl.fromTo('#i-a1',{{autoAlpha:0,y:-40}},{{autoAlpha:1,y:0,duration:0.5,ease:'power3.out'}},{t_phat:.2f});
    tl.fromTo('#i-s1',{{autoAlpha:0}},{{autoAlpha:1,duration:0.4}},{t_ca - 0.1:.2f});
    tl.fromTo('#i-a2',{{autoAlpha:0,y:40}},{{autoAlpha:1,y:0,duration:0.5,ease:'power3.out'}},{t_va + 0.1:.2f});
    tl.fromTo('#i-s2',{{autoAlpha:0}},{{autoAlpha:1,duration:0.4}},{t_to - 0.1:.2f});
{smash(t_va)}
""")
sfx += [('whoosh-short.mp3', FS[5] - 0.1, 0.5, 0.3), ('impact-bass-1.mp3', FS[5] + t_phat, 0.6, 0.3), ('click-soft.mp3', FS[5] + t_va, 0.3, 0.4)]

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
      <div class="t-ctx" id="t-ctx"><span class="rc"></span>Tết Dương lịch 2027 · nghỉ 1–3/1</div>
      <div class="t-head">
        <div class="ln"><span id="t-h1">3 ngày nghỉ<br>Tết Dương lịch:</span></div>
        <div class="ln"><span id="t-h2" class="o">vừa đủ</span></div>
        <div class="ln"><span id="t-h3">hay <span class="r">vẫn còn quá ngắn</span>?</span></div>
      </div>
      <div class="t-opts">
        <div class="t-opt up" id="t-o1"><div class="emo"></div><div class="lab">Vừa đủ để nghỉ ngơi</div></div>
        <div class="t-vs" id="t-vs">VS</div>
        <div class="t-opt down" id="t-o2"><div class="emo"></div><div class="lab">Vẫn còn quá ngắn</div></div>
      </div>
      <div class="t-cta" id="t-cta"><span class="ico"></span><span>Bình luận quan điểm của bạn</span></div>
    </div>
    <div class="t-sign" id="t-sign"><img class="m" src="public/logo.png" alt=""><span class="w">Tin Tức Số</span></div>
""", f"""
    tl.fromTo('#t-kicker',{{autoAlpha:0,y:-12}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0);
    tl.fromTo('#t-ctx',{{autoAlpha:0,y:-10}},{{autoAlpha:1,y:0,duration:0.4,ease:'power2.out'}},0.15);
    tl.fromTo('#t-h1',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},0.3);
    tl.fromTo('#t-h2',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},{find(7, 'vừa') - 0.1:.2f});
    tl.fromTo('#t-o1',{{autoAlpha:0,y:28,scale:0.92}},{{autoAlpha:1,y:0,scale:1,duration:0.42,ease:'back.out(1.5)'}},{find(7, 'đủ') - 0.05:.2f});
    tl.fromTo('#t-h3',{{yPercent:118}},{{yPercent:0,duration:0.55,ease:'power4.out'}},{find(7, 'hay') - 0.05:.2f});
    tl.fromTo('#t-vs',{{autoAlpha:0,scale:0.5}},{{autoAlpha:1,scale:1,duration:0.3,ease:'back.out(2)'}},{find(7, 'hay'):.2f});
    tl.fromTo('#t-o2',{{autoAlpha:0,y:28,scale:0.92}},{{autoAlpha:1,y:0,scale:1,duration:0.42,ease:'back.out(1.5)'}},{find(7, 'quá') - 0.05:.2f});
    tl.fromTo('#t-cta',{{autoAlpha:0,y:22}},{{autoAlpha:1,y:0,duration:0.44,ease:'power3.out'}},{t_hay - 0.1:.2f});
    tl.to('#t-cta',{{keyframes:[{{scale:1.04,duration:0.45,ease:'sine.inOut'}},{{scale:1,duration:0.45,ease:'sine.inOut'}},{{scale:1.04,duration:0.45,ease:'sine.inOut'}},{{scale:1,duration:0.45,ease:'sine.inOut'}}]}},{t_hay + 0.4:.2f});
    tl.fromTo('#t-sign',{{autoAlpha:0}},{{autoAlpha:1,duration:0.4}},{t_hay + 0.2:.2f});
""")
sfx += [('whoosh-short.mp3', FS[6] - 0.1, 0.5, 0.3), ('chime.mp3', FS[6] + t_hay, 1.0, 0.3)]

# ---------------- captions (karaoke) ----------------
FIX = {'hàng': 'hằng', 'Sáu': 'sáu', 'Bảy': 'bảy', 'dương': 'Dương'}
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


rnd = mulberry32(20261130)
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
