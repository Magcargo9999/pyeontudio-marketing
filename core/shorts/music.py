"""게임 음악을 효과음 밑에 깐다. 효과음이 날 때 음악이 살짝 줄어든다(사이드체인).
사용: python3 core/shorts/music.py 효과음.wav 음악.wav 출력.wav --offset 2.225 [--rel 2]
  --offset  음악 파일의 몇 초 지점을 영상 0초에 둘지 (컷이 박자에 맞게 고른 값)
  --rel     음악 통합 음량을 효과음보다 몇 dB 크게 둘지 (기본 +2: 음악이 바닥을 깔고 효과음이 튀어나옴)
최종 음량(-14 LUFS)은 loud.py가 맞춘다.
"""
import argparse, re, subprocess

ap = argparse.ArgumentParser()
ap.add_argument('sfx'); ap.add_argument('music'); ap.add_argument('out')
ap.add_argument('--offset', type=float, required=True)
ap.add_argument('--rel', type=float, default=2.0)
a = ap.parse_args()


def lufs(path, extra=''):
    o = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', (extra + ',' if extra else '') + 'ebur128', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1])


dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a.sfx], capture_output=True, text=True).stdout)
ls = lufs(a.sfx)
lm = lufs(a.music, f'atrim={a.offset}:{a.offset + dur}')
g = (ls + a.rel) - lm
fc = (f"[1:a]atrim={a.offset}:{a.offset + dur},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,volume={g:.2f}dB,afade=t=in:d=0.08[m];"
      f"[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[s][key];"
      f"[m][key]sidechaincompress=threshold=0.03:ratio=3:attack=4:release=180:makeup=1[md];"
      f"[s][md]amix=inputs=2:normalize=0:duration=first[o]")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.sfx, '-i', a.music, '-filter_complex', fc, '-map', '[o]', '-c:a', 'pcm_s16le', a.out], check=True)
print(f'효과음 {ls:.1f} LUFS, 음악 {lm:.1f} → {lm + g:.1f} LUFS(+{a.rel}dB), 섞음 {lufs(a.out):.1f} LUFS')
