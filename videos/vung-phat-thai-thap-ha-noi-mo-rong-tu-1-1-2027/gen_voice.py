#!/usr/bin/env python3
"""Vbee TTS, 1 file mp3/dòng SCRIPT.md. Body ghi ra file JSON UTF-8 rồi curl --data-binary (tránh lỗi encoding shell); tải audio_link ngay."""
import json, os, subprocess, sys, tempfile
lines = open('SCRIPT.md', encoding='utf-8').read().strip().split('\n')
which = [int(x) for x in sys.argv[1:]] or list(range(1, 8))
os.makedirs('assets/voice', exist_ok=True)
fail = False
for n in which:
    body = {"app_id": os.environ['VBEE_APP_ID'], "input_text": lines[n-1], "voice_code": "hn_male_minhquan_yt-stable",
            "audio_type": "mp3", "bitrate": 128, "speed_rate": 1.09, "response_type": "direct"}
    fd, jf = tempfile.mkstemp(suffix='.json')
    with os.fdopen(fd, 'w', encoding='utf-8') as f: json.dump(body, f, ensure_ascii=False)
    out = subprocess.check_output(['curl', '-s', '--max-time', '90', '-X', 'POST', 'https://vbee.vn/api/v1/tts',
        '-H', 'Authorization: Bearer ' + os.environ['VBEE_TOKEN'], '-H', 'Content-Type: application/json; charset=utf-8',
        '--data-binary', '@' + jf]).decode()
    os.remove(jf)
    try: r = json.loads(out)
    except Exception: print(f'line {n} bad response', out[:300]); fail = True; continue
    if r.get('status') != 1:
        print(f'LINE {n} ERROR', {k: r.get(k) for k in ('status','error_code','error_message','details')}); fail = True; continue
    subprocess.check_call(['curl', '-sL', '-o', f'assets/voice/line{n}.mp3', r['result']['audio_link']])
    print(f'line {n} ok', flush=True)
sys.exit(1 if fail else 0)
