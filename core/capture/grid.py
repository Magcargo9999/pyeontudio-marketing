"""여러 클립을 바둑판으로 붙인다 (예: 캐릭터 9종 3×3). 크기를 바꾸지 않는다 — 도트가 뭉개지지 않게.
사용:
  # 칸 크기로 바로 찍는다 (1080x1920을 3×3으로 → 칸 360x640)
  for c in wolf snail archer ...; do python3 core/capture/capture.py hell-survive ${c}_horde --size 360x640 --sec 6 --out out/grid/$c; done
  python3 core/capture/grid.py 결과.mp4 --cols 3 out/grid/wolf/clip.mp4 out/grid/snail/clip.mp4 ...
- 모든 클립 크기가 같아야 한다(다르면 멈춘다). 길이는 가장 짧은 클립에 맞춘다. 소리는 첫 클립 것(--no-audio로 끔).
"""
import argparse, json, subprocess, sys


def probe(p):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                        'stream=width,height:format=duration', '-of', 'json', p], capture_output=True, text=True)
    j = json.loads(o.stdout); s = j['streams'][0]
    return s['width'], s['height'], float(j['format']['duration'])


def main():
    a = argparse.ArgumentParser()
    a.add_argument('out'); a.add_argument('clips', nargs='+')
    a.add_argument('--cols', type=int, default=3)
    a.add_argument('--no-audio', action='store_true')
    o = a.parse_args()
    info = [probe(c) for c in o.clips]
    sizes = {(w, h) for w, h, _ in info}
    if len(sizes) != 1:
        sys.exit(f'클립 크기가 서로 다르다: {sizes} — 같은 --size로 다시 찍을 것')
    (w, h), = sizes
    n, cols = len(o.clips), o.cols
    rows = -(-n // cols)
    dur = min(d for _, _, d in info)
    layout = '|'.join(f'{(i % cols) * w}_{(i // cols) * h}' for i in range(n))
    ins = sum([['-i', c] for c in o.clips], [])
    fc = ''.join(f'[{i}:v]setsar=1[v{i}];' for i in range(n))
    fc += ''.join(f'[v{i}]' for i in range(n)) + f'xstack=inputs={n}:layout={layout}:fill=black[st];[st]format=yuv420p[vo]'
    cmd = ['ffmpeg', '-y', '-v', 'error'] + ins + ['-filter_complex', fc, '-map', '[vo]']
    if not o.no_audio:
        cmd += ['-map', '0:a?', '-c:a', 'aac', '-b:a', '192k']
    cmd += ['-t', f'{dur:.3f}', '-r', '30', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', o.out]
    subprocess.run(cmd, check=True)
    print(f'{o.out}: {cols * w}x{rows * h}, {n}칸, {dur:.1f}초')


if __name__ == '__main__':
    main()
