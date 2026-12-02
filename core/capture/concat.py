"""같은 크기 클립 여러 개를 순서대로 이어 붙인다 (트레일러·몽타주 초안용).
사용:
  python3 core/capture/concat.py 결과.mp4 a.mp4@0.5-4.5 b.mp4@2-6 c.mp4 ... [--cut] [--fade 0.25]
- 각 클립 뒤 '@시작-끝'(초)로 쓸 구간만 고른다. 없으면 전체.
- 크기는 바꾸지 않는다(도트 그대로). 크기가 다른 클립이 섞이면 멈춘다.
- --fade: 장면 사이 짧은 검은 화면 전환(초). 0이면 바로 자름.
- 소리: 클립마다 있으면 같이 잇고, 없으면 그 구간은 무음.
"""
import argparse, json, subprocess


def probe(p):
    o = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height:format=duration',
                        '-of', 'json', p], capture_output=True, text=True)
    j = json.loads(o.stdout)
    v = [s for s in j['streams'] if s['codec_type'] == 'video'][0]
    has_a = any(s['codec_type'] == 'audio' for s in j['streams'])
    return v['width'], v['height'], float(j['format']['duration']), has_a


def main():
    a = argparse.ArgumentParser()
    a.add_argument('out')
    a.add_argument('clips', nargs='+')
    a.add_argument('--fade', type=float, default=0.0)
    o = a.parse_args()
    parts = []
    for c in o.clips:
        path, _, rng = c.partition('@')
        w, h, d, has_a = probe(path)
        s, e = 0.0, d
        if rng:
            s, e = (float(x) for x in rng.split('-'))
            e = min(e, d)
        parts.append((path, s, e, w, h, has_a))
    sizes = {(p[3], p[4]) for p in parts}
    if len(sizes) != 1:
        raise SystemExit(f'크기가 다른 클립이 섞임: {sizes} — 같은 --size로 다시 찍을 것')
    W, H = sizes.pop()
    inputs, fc, cat = [], [], []
    for i, (path, s, e, w, h, has_a) in enumerate(parts):
        inputs += ['-i', path]
        L = e - s
        vf = f'[{i}:v]trim={s}:{e},setpts=PTS-STARTPTS,fps=30,format=yuv420p'
        if o.fade > 0:
            vf += f',fade=t=in:st=0:d={o.fade},fade=t=out:st={max(0, L - o.fade)}:d={o.fade}'
        fc.append(vf + f'[v{i}]')
        if has_a:
            af = f'[{i}:a]atrim={s}:{e},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo'
            if o.fade > 0:
                af += f',afade=t=in:st=0:d={o.fade},afade=t=out:st={max(0, L - o.fade)}:d={o.fade}'
        else:
            af = f'anullsrc=r=48000:cl=stereo,atrim=0:{L}'
        fc.append(af + f'[a{i}]')
        cat.append(f'[v{i}][a{i}]')
    fc.append(''.join(cat) + f'concat=n={len(parts)}:v=1:a=1[vout][aout]')
    cmd = ['ffmpeg', '-y', '-v', 'error'] + inputs + ['-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', '[aout]',
                                                     '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
                                                     '-c:a', 'aac', '-b:a', '192k', o.out]
    subprocess.run(cmd, check=True)
    total = sum(p[2] - p[1] for p in parts)
    print(f'{o.out}: {W}x{H}, {len(parts)}장면, {total:.1f}초')


if __name__ == '__main__':
    main()
