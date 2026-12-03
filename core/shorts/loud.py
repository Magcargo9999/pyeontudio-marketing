"""게임 소리를 쇼츠 음량으로 맞춘다: 약한 압축 → 이득 → 리미터(-1.4 dBTP 근처), 목표 -14 LUFS.
게임 효과음은 뾰족해서 이득만 주면 리미터가 다 깎아 먹는다 → 압축 문턱을 원래 음량 기준으로 둔다.
사용: python3 core/shorts/loud.py 입력.wav 출력.wav [목표 -14] [끝 페이드 초 1.3]
"""
import re, subprocess, sys

src, dst = sys.argv[1], sys.argv[2]
target = float(sys.argv[3]) if len(sys.argv) > 3 else -14.0
fade = float(sys.argv[4]) if len(sys.argv) > 4 else 1.3


def lufs(path):
    o = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1])


dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)
i0, _ = lufs(src)
thr = i0  # 압축 문턱 = 원래 통합 음량
g = target - i0 + 6
for _ in range(6):
    af = (f"aresample=192000,acompressor=threshold={thr}dB:ratio=2.5:attack=5:release=120,volume={g:.2f}dB,"
          f"alimiter=limit=0.85:attack=2:release=60:level=disabled,aresample=48000,afade=t=out:st={max(0, dur - fade)}:d={fade}")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-af', af, '-c:a', 'pcm_s16le', dst], check=True)
    i, pk = lufs(dst)
    if abs(i - target) <= 0.3:
        break
    g += (target - i) * 0.9
print(f'음량 {i0:.1f} → {i:.1f} LUFS, 피크 {pk:.1f} dBFS (이득 {g:.1f} dB)')
