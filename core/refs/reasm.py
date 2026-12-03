"""브라우저에서 넘어온 조각(CH:key:i:n:base64)을 모아 영상 파일로 다시 조립한다.
사용: python3 reasm.py 이름 영상키 소리키
"""
import sys, glob, json, re, base64, subprocess, os

name, vkey, akey = sys.argv[1:4]
parts = {}
for f in glob.glob('/tmp/claude-tool-results/*/*'):
    try:
        t = json.load(open(f))[0]['text']
    except Exception:
        continue
    for m in re.finditer(r'CH:([\w-]+):(\d+):(\d+):([A-Za-z0-9+/=]+)', t):
        parts.setdefault(m.group(1), {})[int(m.group(2))] = (int(m.group(3)), base64.b64decode(m.group(4)))

os.makedirs(name, exist_ok=True)
for key, fn in ((vkey, 'v.mp4'), (akey, 'a.mp4')):
    p = parts.get(key, {})
    n = next(iter(p.values()))[0] if p else 0
    missing = [i for i in range(n) if i not in p]
    if not p or missing:
        sys.exit(f'{key}: 빠진 조각 {missing or "전부"}')
    open(f'{name}/{fn}', 'wb').write(b''.join(p[i][1] for i in range(n)))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{name}/v.mp4', '-i', f'{name}/a.mp4',
                '-c', 'copy', '-shortest', f'{name}/ref.mp4'], check=True)
print(name, 'ok')
