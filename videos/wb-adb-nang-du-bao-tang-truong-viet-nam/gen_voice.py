#!/usr/bin/env python3
"""Vbee TTS per SCRIPT.md line: body written to a UTF-8 JSON file, sent with curl --data-binary; audio_link downloaded at once."""
import json, os, subprocess, sys
lines = open('SCRIPT.md', encoding='utf-8').read().strip().split('\n')
which = [int(x) for x in sys.argv[1:]] or list(range(1, 8))
os.makedirs('assets/voice', exist_ok=True)
for n in which:
    body = {"app_id": os.environ['VBEE_APP_ID'], "input_text": lines[n - 1], "voice_code": "hn_male_minhquan_yt-stable",
            "audio_type": "mp3", "bitrate": 128, "speed_rate": 1.09, "response_type": "direct"}
    jf = f'/tmp/claude-0/line{n}.json'
    with open(jf, 'w', encoding='utf-8') as f:
        json.dump(body, f, ensure_ascii=False)
    out = subprocess.check_output(['curl', '-s', '--max-time', '90', '-X', 'POST', 'https://vbee.vn/api/v1/tts',
        '-H', 'Authorization: Bearer ' + os.environ['VBEE_TOKEN'], '-H', 'Content-Type: application/json; charset=utf-8',
        '--data-binary', '@' + jf]).decode()
    r = json.loads(out)
    if r.get('status') != 1:
        print('LINE', n, 'ERROR', {k: r.get(k) for k in ('status', 'error_code', 'error_message', 'details')}); sys.exit(1)
    link = r['result']['audio_link']
    subprocess.check_call(['curl', '-sL', '-o', f'assets/voice/line{n}.mp3', link])
    os.remove(jf)
    print('line', n, 'ok')
