"""캡처한 프레임(+녹음된 게임 소리)을 영상으로 묶는다. 자막·끝 화면도 여기서 붙인다.

사용:
  python3 core/capture/assemble.py <프레임 폴더> <결과.mp4> [옵션]

옵션
  --fps 30
  --audio 소리.wav        따로 준 소리. 안 주면 프레임 폴더 옆의 audio.wav(캡처 녹음)를 자동으로 쓴다
  --no-audio             소리 없이
  --cap "0-2.5:문구"      자막. 여러 번 줄 수 있다. 시작-끝(초):문구. 줄바꿈은 \\n
  --cap-y 0.14           자막 세로 위치(화면 높이 비율, 위에서부터). 세로 영상 UI(아래쪽 버튼)에 가리지 않게 기본은 위쪽
  --cap-scale 0          자막 확대 배율(정수, 0이면 화면 폭에 맞춰 자동)
  --end "제목|한 줄"      끝 화면(검은 바탕 + 도트 글씨)을 덧붙인다
  --end-sec 2            끝 화면 길이(초)
  --loud -16             소리 크기 맞춤(LUFS). 소셜 영상 기준 -14~-16

원칙(저장소 규칙): 게임 화면은 재색칠·변형하지 않는다. 글씨는 갈무리11 굵게를 11px로 그린 뒤
정수 배율 nearest로 키운다(도트 그대로). 출력은 H.264 yuv420p + AAC, 어디에나 올릴 수 있는 형식.
"""
import argparse, os, re, shutil, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, 'fonts', 'Galmuri11-Bold.ttf')
CREAM = (243, 214, 178)
INK = (16, 0, 16)


def pix_text(txt, K, col=CREAM):
    """11px 도트 글씨 → 테두리 → 정수 배율 nearest 확대. 여러 줄 지원."""
    f = ImageFont.truetype(FONT, 11)
    lines = txt.split('\\n') if '\\n' in txt else txt.split('\n')
    imgs = []
    for ln in lines:
        w = int(f.getlength(ln)) + 8
        im = Image.new('L', (max(w, 8), 20), 0)
        ImageDraw.Draw(im).text((4, 3), ln, font=f, fill=255)
        a = im.point(lambda v: 255 if v > 110 else 0)
        box = a.getbbox() or (0, 0, 1, 1)
        imgs.append(a.crop(box))
    gap = 3
    W = max(i.width for i in imgs) + 4
    H = sum(i.height for i in imgs) + gap * (len(imgs) - 1) + 4
    big = Image.new('L', (W, H), 0)
    y = 2
    for i in imgs:
        big.paste(i, ((W - i.width) // 2, y))
        y += i.height + gap
    ol = big.filter(ImageFilter.MaxFilter(3)).point(lambda v: 255 if v > 0 else 0)
    out = Image.new('RGBA', big.size, (0, 0, 0, 0))
    out.paste(Image.new('RGBA', big.size, INK + (255,)), mask=ol)
    out.paste(Image.new('RGBA', big.size, col + (255,)), mask=big)
    return out.resize((out.width * K, out.height * K), Image.NEAREST)


def auto_scale(img_w, frame_w, max_frac=0.86):
    k = 1
    while img_w * (k + 1) <= frame_w * max_frac and k < 12:
        k += 1
    return k


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('frames')
    ap.add_argument('out')
    ap.add_argument('--fps', type=int, default=30)
    ap.add_argument('--audio', default=None)
    ap.add_argument('--no-audio', action='store_true')
    ap.add_argument('--crf', type=int, default=18)
    ap.add_argument('--cap', action='append', default=[])
    ap.add_argument('--cap-y', type=float, default=0.14)
    ap.add_argument('--cap-scale', type=int, default=0)
    ap.add_argument('--end', default=None)
    ap.add_argument('--end-sec', type=float, default=2.0)
    ap.add_argument('--loud', type=float, default=-16)
    a = ap.parse_args()

    names = sorted(n for n in os.listdir(a.frames) if n.endswith('.jpg'))
    if not names:
        raise SystemExit('프레임이 없다: ' + a.frames)
    W, H = Image.open(os.path.join(a.frames, names[0])).size
    n_frames = len(names)

    caps = []
    for c in a.cap:
        m = re.match(r'^\s*([\d.]+)\s*-\s*([\d.]+)\s*:(.*)$', c, re.S)
        if not m:
            raise SystemExit('자막 형식은 "시작-끝:문구" — ' + c)
        s, e, t = float(m.group(1)), float(m.group(2)), m.group(3)
        base = pix_text(t, 1)
        K = a.cap_scale or auto_scale(base.width, W)
        caps.append((s, e, pix_text(t, K)))

    work = tempfile.mkdtemp(prefix='asm_')
    try:
        src = a.frames
        if caps or a.end:
            src = os.path.join(work, 'f')
            os.makedirs(src)
            k = 0
            for idx, nm in enumerate(names):
                t = idx / a.fps
                im = Image.open(os.path.join(a.frames, nm)).convert('RGBA')
                for (s, e, cimg) in caps:
                    if s <= t < e:
                        fade = min(1.0, (t - s) * a.fps / 4, (e - t) * a.fps / 4)   # 앞뒤 4프레임 페이드(알파만)
                        ci = cimg.copy()
                        ci.putalpha(ci.getchannel('A').point(lambda v: int(v * max(0, fade))))
                        im.alpha_composite(ci, ((W - ci.width) // 2, int(H * a.cap_y)))
                im.convert('RGB').save(os.path.join(src, f'{k:05d}.jpg'), quality=93)
                k += 1
            if a.end:
                parts = a.end.split('|')
                title = pix_text(parts[0], 1)
                tk = auto_scale(title.width, W, 0.8)
                title = pix_text(parts[0], tk, (255, 120, 90))
                sub = None
                if len(parts) > 1:
                    s0 = pix_text(parts[1], 1)
                    sub = pix_text(parts[1], max(2, min(tk - 2, auto_scale(s0.width, W, 0.8))))
                for j in range(int(a.end_sec * a.fps)):
                    card = Image.new('RGBA', (W, H), INK + (255,))
                    al = min(1.0, j / 6)
                    t2 = title.copy(); t2.putalpha(t2.getchannel('A').point(lambda v: int(v * al)))
                    card.alpha_composite(t2, ((W - t2.width) // 2, int(H * 0.42) - t2.height // 2))
                    if sub is not None:
                        s2 = sub.copy(); s2.putalpha(s2.getchannel('A').point(lambda v: int(v * al)))
                        card.alpha_composite(s2, ((W - s2.width) // 2, int(H * 0.42) + t2.height // 2 + int(H * 0.03)))
                    card.convert('RGB').save(os.path.join(src, f'{k:05d}.jpg'), quality=93)
                    k += 1
            n_frames = k

        audio = None
        if not a.no_audio:
            audio = a.audio or os.path.join(os.path.dirname(os.path.abspath(a.frames)), 'audio.wav')
            if not os.path.exists(audio):
                audio = None
        dur = n_frames / a.fps
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(a.fps), '-i', os.path.join(src, '%05d.jpg')]
        if audio:
            cmd += ['-i', audio, '-filter:a', f'loudnorm=I={a.loud}:TP=-1.5:LRA=11,apad,atrim=0:{dur:.3f}',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000']
        cmd += ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(a.crf), '-pix_fmt', 'yuv420p',
                '-movflags', '+faststart', '-t', f'{dur:.3f}', a.out]
        subprocess.run(cmd, check=True)
        print(f'완료: {a.out} ({W}x{H}, {dur:.1f}초, 소리 {"있음" if audio else "없음"}, 자막 {len(caps)}개{", 끝 화면" if a.end else ""})')
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == '__main__':
    main()
