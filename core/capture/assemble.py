"""캡처한 프레임을 영상으로 묶는다.

사용:
  python3 core/capture/assemble.py <프레임 폴더> <결과.mp4> [--fps 30] [--audio 소리.wav]

H.264(yuv420p)로 만들어 유튜브·인스타·틱톡·X 어디에나 올릴 수 있게 한다.
자막·로고·소리 배치는 영상 스타일이 확정되면 여기에 추가한다.
"""
import argparse, subprocess


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('frames')
    ap.add_argument('out')
    ap.add_argument('--fps', type=int, default=30)
    ap.add_argument('--audio', default=None)
    ap.add_argument('--crf', type=int, default=18)
    a = ap.parse_args()
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(a.fps), '-i', f'{a.frames}/%05d.jpg']
    if a.audio:
        cmd += ['-i', a.audio, '-c:a', 'aac', '-b:a', '192k', '-shortest']
    cmd += ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(a.crf), '-pix_fmt', 'yuv420p', '-movflags', '+faststart', a.out]
    subprocess.run(cmd, check=True)
    print('완료:', a.out)


if __name__ == '__main__':
    main()
