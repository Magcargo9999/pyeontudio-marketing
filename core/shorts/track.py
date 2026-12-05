"""움직이는 대상을 따라가는 세로 오려내기 (예: 잡몹 한 마리를 따라가는 쇼츠).
캡처의 meta.json(프레임마다 대상의 화면 좌표 x, y)을 부드럽게 따라 1080x1920 창을 옮긴다.
창은 정수 픽셀로만 움직이고 크기는 바꾸지 않는다. 대상이 죽은 뒤에는 마지막 위치에서 천천히 멈춘다.

사용: python3 core/shorts/track.py <캡처 폴더> <a> <b> <출력 폴더> [--smooth 0.08] [--lead 0] [--yoff 0]
  --smooth  한 프레임에 목표 쪽으로 가는 비율(작을수록 느긋하게 따라감)
  --lead    대상보다 이만큼 앞(오른쪽 +)을 비춘다
결과: <출력>/track.mkv(무손실), <출력>/track.wav, <출력>/path.json(프레임마다 창 왼쪽 위와 창 안 대상 위치)
"""
import argparse, json, os, subprocess, tempfile
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('a', type=int); ap.add_argument('b', type=int); ap.add_argument('out')
ap.add_argument('--smooth', type=float, default=0.08)
ap.add_argument('--lead', type=int, default=0)
ap.add_argument('--yoff', type=int, default=0)
ap.add_argument('--fps', type=int, default=30)
ap.add_argument('--meta', default='meta.json', help='캡처 폴더 안의 위치 기록 파일(시뮬레이션으로 다른 대상을 다시 계산한 것도 됨)')
A = ap.parse_args()
os.makedirs(A.out, exist_ok=True)
meta = json.load(open(os.path.join(A.src, A.meta)))
FW, FH, W, H = 3840, 2160, 1080, 1920

# 목표 창 위치(대상을 가운데) → 부드럽게 따라가기 (처음 프레임은 바로 맞춘다)
path = []
cx = cy = None
last = None
for i in range(A.a, A.b):
    m = meta[i]
    if m['alive']:
        last = (m['x'] + A.lead, m['y'] + A.yoff)
    tx, ty = last if last else (m['x'], m['y'])
    if cx is None:
        cx, cy = tx, ty
    else:
        cx += (tx - cx) * A.smooth
        cy += (ty - cy) * A.smooth * 0.6
    x0 = int(round(min(max(cx - W / 2, 0), FW - W)))
    y0 = int(round(min(max(cy - H / 2, 0), FH - H)))
    path.append({'f': i, 'x0': x0, 'y0': y0, 'tx': m['x'] - x0, 'ty': m['y'] - y0, 'alive': m['alive'], 'fr': m.get('fr')})
json.dump(path, open(os.path.join(A.out, 'path.json'), 'w'))

tmp = tempfile.mkdtemp(dir=A.out)
for k, p in enumerate(path):
    im = Image.open(os.path.join(A.src, 'frames', f"{p['f']:05d}.jpg"))
    im.crop((p['x0'], p['y0'], p['x0'] + W, p['y0'] + H)).save(os.path.join(tmp, f'{k:05d}.png'), compress_level=1)
mkv = os.path.join(A.out, 'track.mkv')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(A.fps), '-i', os.path.join(tmp, '%05d.png'),
                '-vf', 'format=yuv444p', '-c:v', 'libx264', '-qp', '0', '-preset', 'veryfast', mkv], check=True)
subprocess.run(['rm', '-rf', tmp])
t0, t1 = A.a / A.fps, A.b / A.fps
wav = os.path.join(A.src, 'audio.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-af',
                f'atrim={t0}:{t1},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo',
                os.path.join(A.out, 'track.wav')], check=True)
print(f'track: {len(path)}프레임, 창 x {min(p["x0"] for p in path)}~{max(p["x0"] for p in path)}, y {min(p["y0"] for p in path)}~{max(p["y0"] for p in path)}')
