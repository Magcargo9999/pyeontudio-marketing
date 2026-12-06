"""웹소설 뷰어형 세로 쇼츠 바탕 (위 = 뷰어 자리, 아래 = 게임 화면).
캡처(4K, 2배)에서 1080 x GH 창을 오려 아래에 붙이고 위쪽 TOP 픽셀은 비워 둔다(글자층이 뷰어 페이지를 그린다).
크기는 바꾸지 않는다. "half": true인 컷만 정확히 1/2(가장 가까운 픽셀)로 줄여 게임 원래 1배로 보인다(카드 화면 등).

사용: python3 core/shorts/novel_cut.py <edl.json> <출력 폴더>
EDL: {"fps":30, "top":760, "shots":[{"src":"out/hell-survive/ep3_field", "a":0, "b":90, "x":1380, "y":500}, ...]}
  pad  컷 끝 장면을 n프레임 멈춰 둠(소리는 무음)
결과: base.mkv(무손실), base.wav(48kHz 스테레오)
"""
import json, os, subprocess, sys

edl = json.load(open(sys.argv[1]))
out = sys.argv[2]
os.makedirs(out, exist_ok=True)
fps = edl.get('fps', 30)
TOP = edl.get('top', 760)
W, GH = 1080, 1920 - TOP
parts, auds = [], []
for i, s in enumerate(edl['shots']):
    n = s['b'] - s['a']
    pre = 'scale=iw/2:ih/2:flags=neighbor,' if s.get('half') else ''
    pad = s.get('pad', 0)
    fc = (f"[0:v]{pre}crop={W}:{GH}:{s['x']}:{s['y']},pad={W}:1920:0:{TOP}:black,format=yuv444p"
          + (f",trim=end_frame={n},tpad=stop={pad}:stop_mode=clone" if pad else '') + "[v]")
    p = os.path.join(out, f'p{i:02d}.mkv')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(fps), '-start_number', str(s['a']),
                    '-i', os.path.join(s['src'], 'frames', '%05d.jpg'), '-filter_complex', fc, '-map', '[v]',
                    '-frames:v', str(n + pad), '-c:v', 'libx264', '-qp', '0', '-preset', 'veryfast', p], check=True)
    parts.append(p)
    t0, t1 = s['a'] / fps, s['b'] / fps
    fade = 0.012
    a = os.path.join(out, f'p{i:02d}.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(s['src'], 'audio.wav'), '-filter_complex',
                    f"[0:a]atrim={t0}:{t1},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,volume={s.get('vol', 0.8)},"
                    f"afade=t=in:d={fade},afade=t=out:st={max(0, t1 - t0 - fade)}:d={fade},apad=pad_dur={pad / fps}[o]",
                    '-map', '[o]', '-t', str((n + pad) / fps), a], check=True)
    auds.append(a)

for name, items in (('v.txt', parts), ('a.txt', auds)):
    with open(os.path.join(out, name), 'w') as f:
        f.writelines(f"file '{os.path.abspath(p)}'\n" for p in items)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(out, 'v.txt'), '-c', 'copy', os.path.join(out, 'base.mkv')], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(out, 'a.txt'), '-c:a', 'pcm_s16le', os.path.join(out, 'base.wav')], check=True)
tot = sum(s['b'] - s['a'] + s.get('pad', 0) for s in edl['shots'])
print(f'base: {len(parts)}컷 {tot}프레임 ({tot / fps:.2f}초)')
