"""스팀 행사·공지 글 그림 (Event cover 800x450, Event header 1920x622) 만들기
사용:
  python3 core/capture/event_cover.py 프레임.jpg 결과.png --size 800x450 --title "제목" [--sub "한 줄"]
- 프레임은 capture.py가 만든 캡처 한 장(가로로 찍은 것 권장: --size 1600x900 등).
- 확대가 필요하면 정수 배율 nearest만 쓰고, 남는 부분은 가운데를 자른다(도트 보존).
- 글자는 assemble.py와 같은 도트 글꼴. 문구는 글쓰기 스킬 승인 전엔 임시.
- 캡슐 규칙과 달리 행사 그림엔 행사 이름·날짜 같은 글자가 들어가도 된다.
"""
import argparse, os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from assemble import pix_text


def fit(im, W, H):
    w, h = im.size
    k = max(1, -(-W // w), -(-H // h))          # 칸을 다 채우는 가장 작은 정수 배율
    if k > 1:
        im = im.resize((w * k, h * k), Image.NEAREST)
    w, h = im.size
    x, y = (w - W) // 2, (h - H) // 2
    return im.crop((x, y, x + W, y + H))


def main():
    a = argparse.ArgumentParser()
    a.add_argument('frame'); a.add_argument('out')
    a.add_argument('--size', default='800x450')
    a.add_argument('--title', default=''); a.add_argument('--sub', default='')
    a.add_argument('--dim', type=float, default=0.35, help='글자 뒤 아래쪽을 어둡게 하는 정도(0~1)')
    o = a.parse_args()
    W, H = map(int, o.size.split('x'))
    im = fit(Image.open(o.frame).convert('RGB'), W, H).convert('RGBA')
    if o.title or o.sub:
        # 아래쪽 1/3을 반투명 검정으로 (그림 색은 바꾸지 않고 덮기만 한다)
        shade = Image.new('RGBA', (W, H // 3), (0, 0, 0, int(255 * o.dim)))
        im.alpha_composite(shade, (0, H - H // 3))
    K = max(2, W // 200)                         # 800 폭이면 4배, 1920 폭이면 9배
    y = H - H // 3 + H // 24
    if o.title:
        t = pix_text(o.title, K); im.alpha_composite(t, (W // 24, y)); y += t.size[1] + K * 2
    if o.sub:
        t = pix_text(o.sub, max(2, K // 2)); im.alpha_composite(t, (W // 24, y))
    im.convert('RGB').save(o.out)
    print(f'{o.out}: {W}x{H}')


if __name__ == '__main__':
    main()
