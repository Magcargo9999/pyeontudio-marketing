"""도트 시트 전/후 비교 짧은 영상(위 = 이전, 아래 = 새 도트). 시트는 게임 저장소의 두 커밋에서 꺼낸다.
사용: python3 games/hell-survive/video/sprite_compare.py <이전.webp> <새.webp> <결과.mp4> <동작,동작…> [--scale 3]
동작: idle walk attack hit death (게임의 anim 값: 칸 294×170, 줄·장수·fps)"""
import sys, subprocess, argparse
from PIL import Image, ImageDraw, ImageFont
ANIM = {'idle': (0, 8, 8, 2), 'walk': (1, 7, 14, 4), 'attack': (2, 6, 14, 3), 'hit': (3, 4, 14, 2), 'death': (4, 7, 9, 1)}   # 줄, 장수, fps, 반복
CW, CH, W, H, FPS = 294, 170, 1080, 1350, 30
ap = argparse.ArgumentParser(); ap.add_argument('old'); ap.add_argument('new'); ap.add_argument('out'); ap.add_argument('acts')
ap.add_argument('--scale', type=int, default=3); ap.add_argument('--hold', type=float, default=0.6); ap.add_argument('--loops', type=int, default=2)
o = ap.parse_args()
sheets = [Image.open(o.old).convert('RGBA'), Image.open(o.new).convert('RGBA')]
# 칸 크기는 시트 폭/8. 두 시트가 같은 크기로 보이게 정수 배율을 따로 잡는다(예: 147칸 ×6 = 294칸 ×3)
cells = [(sh_.width // 8, sh_.height // 5) for sh_ in sheets]
scales = [CW * o.scale // cw for cw, _ in cells]
assert all(cw * k == CW * o.scale for (cw, _), k in zip(cells, scales)), '정수 배율로 맞지 않음'
font = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 40)
BG, INK, SUB = (22, 13, 18), (240, 232, 224), (224, 56, 76)
seq = []   # 영상 프레임마다 (줄, 칸)
for a in o.acts.split(','):
    r, n, fps, rep = ANIM[a]
    for k in range(int(n * rep * FPS / fps)):
        seq.append((r, min(n - 1, int(k * fps / FPS) % n) if a != 'death' else min(n - 1, int(k * fps / FPS))))
    seq += [seq[-1]] * int(o.hold * FPS)
seq *= o.loops
sw, sh = CW * o.scale, CH * o.scale
x0 = (W - sw) // 2
ys = [130, 130 + sh + 120]
base = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(base)
for y, t, c in [(ys[0] - 70, '이전', INK), (ys[1] - 70, '새로 찍은 도트', SUB)]:
    d.text((W // 2, y), t, font=font, fill=c, anchor='mt')
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', o.out], stdin=subprocess.PIPE)
cache = {}
for r, c in seq:
    if (r, c) not in cache:
        im = base.copy()
        for s, y, (cw, ch), k in zip(sheets, ys, cells, scales):
            cell = s.crop((c * cw, r * ch, c * cw + cw, r * ch + ch)).resize((cw * k, ch * k), Image.NEAREST)
            im.paste(cell, (x0, y), cell)
        cache[(r, c)] = im.tobytes()
    p.stdin.write(cache[(r, c)])
p.stdin.close(); p.wait()
print(o.out, len(seq) / FPS, '초')
