"""게임 화면을 한 프레임씩 진행시키며 캡처한다 (실시간 녹화가 아니라서 같은 장면은 언제 돌려도 같게 나온다).

사용:
  python3 core/capture/capture.py <게임 폴더 이름> <장면 이름> [--size 1080x1920] [--sec 5] [--fps 30] [--out out/폴더]

게임마다 games/<게임>/video/adapter.py 가 있어야 한다. adapter가 정하는 것:
  URL      게임 빌드 파일 주소 (file://... 또는 https://...)
  READY    게임이 다 불러와졌는지 확인하는 JS 식
  HELP     처음 한 번 실행할 JS (테스트용 함수 등록)
  SCENES   {장면 이름: {'setup': JS, 'step': JS, 'events': {프레임 번호: JS}, 'dsf': 배율}}
           step은 (a)=>{...} 형태로, 한 프레임 진행하고 상태 문자열을 돌려준다.
           'play'가 아니면 adapter의 RESOLVE(선택창 처리 JS)를 부른다.
결과: <out>/frames/00000.jpg ... (프레임 수 = sec × fps)
"""
import argparse, asyncio, importlib.util, os, shutil, sys, time
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def load_adapter(game):
    path = os.path.join(ROOT, 'games', game, 'video', 'adapter.py')
    spec = importlib.util.spec_from_file_location('adapter', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


async def run(game, scene, w, h, sec, fps, out):
    ad = load_adapter(game)
    sc = ad.SCENES[scene]
    dsf = sc.get('dsf', 1)          # 2면 화면을 절반 크기로 띄우고 2배로 찍는다 (도트가 크게 보임)
    frames = os.path.join(out, 'frames')
    shutil.rmtree(frames, ignore_errors=True)
    os.makedirs(frames)
    n = int(sec * fps)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={'width': w // dsf, 'height': h // dsf}, device_scale_factor=dsf)
        pg = await ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(ad.URL)
        await pg.wait_for_function(ad.READY, timeout=90000)
        await pg.wait_for_timeout(300)
        await pg.evaluate(ad.HELP)
        await pg.evaluate(sc['setup'])
        await pg.wait_for_timeout(400)
        events = sc.get('events', {})
        t0 = time.time()
        i = 0
        guard = 0
        while i < n and guard < n * 20:
            guard += 1
            if i in events:
                await pg.evaluate(events.pop(i))
            st = await pg.evaluate(sc['step'], {'t': i / fps, 'dt': 1 / fps})
            if st != 'play':
                await pg.evaluate(ad.RESOLVE)
                continue
            await pg.screenshot(path=os.path.join(frames, f'{i:05d}.jpg'), type='jpeg', quality=92)
            i += 1
        await b.close()
    print(f'{scene}: {i}프레임 ({w}x{h}, {fps}fps) {time.time() - t0:.0f}초 · 오류 {len(errs)}개')
    for e in errs[:3]:
        print('  오류:', e[:200])
    return i


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('game')
    ap.add_argument('scene')
    ap.add_argument('--size', default='1080x1920')
    ap.add_argument('--sec', type=float, default=5)
    ap.add_argument('--fps', type=int, default=30)
    ap.add_argument('--out', default=None)
    a = ap.parse_args()
    w, h = map(int, a.size.split('x'))
    out = a.out or os.path.join(ROOT, 'out', a.game, a.scene)
    asyncio.run(run(a.game, a.scene, w, h, a.sec, a.fps, out))


if __name__ == '__main__':
    main()
