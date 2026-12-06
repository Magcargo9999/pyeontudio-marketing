"""위·아래 나눈 세로 쇼츠 바탕 만들기 (평행세계 비교용).
같은 프레임 구간을 두 캡처(top·bottom)에서 1080x960씩 오려 위아래로 붙인다. 소리는 두 판을 반씩 섞는다.
크기는 바꾸지 않는다. 다만 "half": true인 컷은 2배로 찍은 화면을 정확히 1/2(가장 가까운 픽셀)로 줄여
게임 원래 1배 픽셀로 보여 준다(카드 선택 화면처럼 넓은 UI를 통째로 보일 때).

사용: python3 core/shorts/split.py <edl.json> <출력 폴더>
EDL: {"fps":30, "top":"out/hell-survive/par_a", "bottom":"out/hell-survive/par_b",
      "shots":[{"a":0, "b":60, "x":1380, "y":560}, {"a":60, "b":105, "half":true, "x":420, "y":60}, ...]}
  pad    컷 끝 장면을 n프레임 더 멈춰 둠(끝 화면 밑 등. 소리는 무음으로 채움)
  x, y   오려내는 창 왼쪽 위(half면 1920x1080 기준). 위·아래 같은 위치를 쓴다("bx","by"로 아래만 따로 줄 수 있음)
결과: base.mkv(무손실, 소리 없음), base.wav(48kHz 스테레오)
"""
import json, os, subprocess, sys

edl = json.load(open(sys.argv[1]))
out = sys.argv[2]
os.makedirs(out, exist_ok=True)
fps = edl.get('fps', 30)
W, H = 1080, 960
parts, auds = [], []
for i, s in enumerate(edl['shots']):
    n = s['b'] - s['a']
    pre = 'scale=iw/2:ih/2:flags=neighbor,' if s.get('half') else ''
    tx, ty = s['x'], s['y']
    bx, by = s.get('bx', tx), s.get('by', ty)
    ins = []
    for src in (edl['top'], edl['bottom']):
        ins += ['-framerate', str(fps), '-start_number', str(s['a']), '-i', os.path.join(src, 'frames', '%05d.jpg')]
    fc = (f"[0:v]{pre}crop={W}:{H}:{tx}:{ty}[t];[1:v]{pre}crop={W}:{H}:{bx}:{by}[b];"
          f"[t][b]vstack=inputs=2,format=yuv444p" + (f",trim=end_frame={n},tpad=stop={s['pad']}:stop_mode=clone" if s.get('pad') else '') + "[v]")
    p = os.path.join(out, f'p{i:02d}.mkv')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', fc, '-map', '[v]', '-frames:v', str(n + s.get('pad', 0)),
                    '-c:v', 'libx264', '-qp', '0', '-preset', 'veryfast', p], check=True)
    parts.append(p)
    t0, t1 = s['a'] / fps, s['b'] / fps
    fade = 0.012
    a = os.path.join(out, f'p{i:02d}.wav')
    wt, wb = (os.path.join(edl[k], 'audio.wav') for k in ('top', 'bottom'))
    trim = f"atrim={t0}:{t1},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wt, '-i', wb, '-filter_complex',
                    f"[0:a]{trim}[x];[1:a]{trim}[y];[x][y]amix=inputs=2:normalize=0:weights=0.55 0.55,"
                    f"afade=t=in:d={fade},afade=t=out:st={max(0, t1 - t0 - fade)}:d={fade},apad=pad_dur={s.get('pad', 0) / fps}[o]", '-map', '[o]', a], check=True)
    auds.append(a)

with open(os.path.join(out, 'v.txt'), 'w') as f:
    f.writelines(f"file '{os.path.abspath(p)}'\n" for p in parts)
with open(os.path.join(out, 'a.txt'), 'w') as f:
    f.writelines(f"file '{os.path.abspath(p)}'\n" for p in auds)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(out, 'v.txt'), '-c', 'copy', os.path.join(out, 'base.mkv')], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(out, 'a.txt'), '-c:a', 'pcm_s16le', os.path.join(out, 'base.wav')], check=True)
tot = sum(s['b'] - s['a'] + s.get('pad', 0) for s in edl['shots'])
print(f'base: {len(parts)}컷 {tot}프레임 ({tot / fps:.2f}초)')
