"""두 클립을 위·아래로 붙인 '전/후' 비교 영상 (세로 1080x1920 기준)
사용:
  python3 core/capture/compare.py 위.mp4 아래.mp4 결과.mp4 --top "먹이" --bottom "마왕" [--sec 10]
- 각 클립 가운데를 잘라 위 960·아래 960 높이로 맞춘다(확대·축소 없음 → 도트 그대로).
  원본이 1080x1920이면 화면 가운데 960줄을 쓴다. 원본 크기가 다르면 정수 배율 nearest로만 맞춘다.
- 소리는 위 클립 것을 쓴다(--audio bottom 으로 바꿀 수 있음).
- 라벨은 assemble.py와 같은 도트 글꼴(Galmuri11-Bold)로 각 칸 왼쪽 위에 붙는다.
"""
import argparse, json, os, subprocess, sys, tempfile
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from assemble import pix_text   # 도트 글자 이미지(RGBA)를 만든다

def probe(p):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                        'stream=width,height:format=duration', '-of', 'json', p], capture_output=True, text=True)
    j = json.loads(o.stdout); s = j['streams'][0]
    return s['width'], s['height'], float(j['format']['duration'])

def half_filter(idx, w, h, W, H):
    """한 클립을 W x H 칸에 맞추는 필터. 정수 배율로만 키우고 남는 건 가운데를 자른다."""
    k = max(1, max(-(-W // w), -(-H // h)))      # 칸을 다 채우는 가장 작은 정수 배율
    f = f'[{idx}:v]'
    if k > 1: f += f'scale={w*k}:{h*k}:flags=neighbor,'
    f += f'crop={W}:{H}:(in_w-{W})/2:(in_h-{H})/2,setsar=1[v{idx}]'
    return f

def main():
    a = argparse.ArgumentParser()
    a.add_argument('top'); a.add_argument('bottom'); a.add_argument('out')
    a.add_argument('--top-label', '--top', dest='tl', default='')
    a.add_argument('--bottom-label', '--bottom', dest='bl', default='')
    a.add_argument('--sec', type=float, default=0, help='길이(초). 0이면 두 클립 중 짧은 쪽')
    a.add_argument('--size', default='1080x1920')
    a.add_argument('--audio', choices=['top', 'bottom', 'none'], default='top')
    o = a.parse_args()
    W, H = map(int, o.size.split('x')); HH = H // 2
    (w1, h1, d1), (w2, h2, d2) = probe(o.top), probe(o.bottom)
    dur = o.sec or min(d1, d2)
    tmp = tempfile.mkdtemp()
    inputs = ['-i', o.top, '-i', o.bottom]
    fc = [half_filter(0, w1, h1, W, HH), half_filter(1, w2, h2, W, HH), '[v0][v1]vstack=inputs=2[st]']
    last = 'st'; n = 2
    for lab, y in ((o.tl, 0), (o.bl, HH)):
        if not lab: continue
        im = pix_text(lab, max(3, W // 180))      # 1080 폭이면 6배
        p = os.path.join(tmp, f'lab{n}.png'); im.save(p)
        inputs += ['-i', p]
        m = W // 30
        fc.append(f'[{last}][{n}:v]overlay={m}:{y + m}[o{n}]'); last = f'o{n}'; n += 1
    fc.append(f'[{last}]format=yuv420p[vout]')
    cmd = ['ffmpeg', '-y', '-v', 'error'] + inputs + ['-filter_complex', ';'.join(fc), '-map', '[vout]']
    if o.audio != 'none':
        cmd += ['-map', f'{0 if o.audio == "top" else 1}:a?', '-c:a', 'aac', '-b:a', '192k']
    cmd += ['-t', f'{dur:.3f}', '-r', '30', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', o.out]
    subprocess.run(cmd, check=True)
    print(f'{o.out}: {W}x{H}, {dur:.1f}초 (위 {w1}x{h1}, 아래 {w2}x{h2})')

if __name__ == '__main__':
    main()
