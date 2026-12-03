"""쇼츠 바탕 영상 만들기: 가로 2배 캡처(3840x2160)에서 1080x1920을 오려 잇고, 소리도 같은 구간으로 잇는다.
크기는 바꾸지 않는다(도트 정수 배율 유지). 오려내는 창은 정수 픽셀로만 움직인다.

사용: python3 core/shorts/edit.py <edl.json> <출력 폴더>
EDL: {"fps":30, "shots":[{"src":"out/ep1/ep1_crimson", "a":6, "b":81, "x":[1380], "y":120}, ...]}
  a~b   프레임 구간(b 미포함)
  x     오려내는 창 왼쪽 위치. 한 값이면 고정, [x0, x1]이면 구간 동안 이동(기본 일정 속도, "ease":"inout"이면 천천히 출발·정지)
  y     위쪽 위치(기본 120 = 가운데)
결과: base.mkv(무손실, 소리 없음), base.wav(48kHz 스테레오)
"""
import json, os, subprocess, sys

edl = json.load(open(sys.argv[1]))
out = sys.argv[2]
os.makedirs(out, exist_ok=True)
fps = edl.get('fps', 30)
W, H = 1080, 1920
parts, auds = [], []
for i, s in enumerate(edl['shots']):
    n = s['b'] - s['a']
    xs = s.get('x', [(3840 - W) // 2])
    y = s.get('y', (2160 - H) // 2)
    if len(xs) == 1:
        xe = str(xs[0])
    else:
        x0, x1 = xs
        q = f"(n/{max(n - 1, 1)})"
        if s.get('ease') == 'inout':   # 천천히 출발해 천천히 멈춤 (카드 화면 훑기)
            xe = f"floor({x0}+({x1 - x0})*{q}*{q}*(3-2*{q}))"
        else:                          # 일정한 속도 (게임 화면 흐름, 프레임당 약 1픽셀)
            xe = f"floor({x0}+({x1 - x0})*{q})"
    p = os.path.join(out, f'p{i:02d}.mkv')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(fps), '-start_number', str(s['a']),
                    '-i', os.path.join(s['src'], 'frames', '%05d.jpg'), '-frames:v', str(n),
                    '-vf', f"crop={W}:{H}:'{xe}':{y},format=yuv444p", '-c:v', 'libx264', '-qp', '0', '-preset', 'veryfast', p], check=True)
    parts.append(p)
    a = os.path.join(out, f'p{i:02d}.wav')
    wav = os.path.join(s['src'], 'audio.wav')
    t0, t1 = s['a'] / fps, s['b'] / fps
    fade = 0.012
    if os.path.exists(wav) and not s.get('mute'):
        af = f"atrim={t0}:{t1},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d={fade},afade=t=out:st={max(0, t1 - t0 - fade)}:d={fade}"
        if s.get('gain'):
            af += f",volume={s['gain']}"
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-af', af, a], check=True)
    else:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-t', str(t1 - t0), a], check=True)
    auds.append(a)

with open(os.path.join(out, 'v.txt'), 'w') as f:
    f.writelines(f"file '{os.path.abspath(p)}'\n" for p in parts)
with open(os.path.join(out, 'a.txt'), 'w') as f:
    f.writelines(f"file '{os.path.abspath(p)}'\n" for p in auds)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(out, 'v.txt'), '-c', 'copy', os.path.join(out, 'base.mkv')], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(out, 'a.txt'), '-c:a', 'pcm_s16le', os.path.join(out, 'base.wav')], check=True)
tot = sum(s['b'] - s['a'] for s in edl['shots'])
print(f'base: {len(parts)}컷 {tot}프레임 ({tot / fps:.2f}초)')
