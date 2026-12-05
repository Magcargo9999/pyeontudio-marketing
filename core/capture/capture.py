"""게임 화면을 한 프레임씩 진행시키며 캡처한다 (실시간 녹화가 아니라서 같은 장면은 언제 돌려도 같게 나온다).

사용:
  python3 core/capture/capture.py <게임 폴더 이름> <장면 이름> [--size 1080x1920] [--sec 5] [--fps 30] [--out out/폴더] [--no-audio]

게임마다 games/<게임>/video/adapter.py 가 있어야 한다. adapter가 정하는 것:
  URL      게임 빌드 파일 주소 (file://... 또는 https://...)
  READY    게임이 다 불러와졌는지 확인하는 JS 식
  HELP     처음 한 번 실행할 JS (테스트용 함수 등록)
  SCENES   {장면 이름: {'meta': 프레임마다 기록할 JS(선택), 'init': 페이지보다 먼저 실행할 JS(선택), 'setup': JS, 'wait': JS 식(선택), 'after': JS(선택), 'settle': ms(선택), 'step': JS, 'events': {프레임 번호: JS}, 'dsf': 배율}}
           step은 (a)=>{...} 형태로, 한 프레임 진행하고 상태 문자열을 돌려준다.
           'play'가 아니면 adapter의 RESOLVE(선택창 처리 JS)를 부른다.
  AUDIO    (선택) 'webaudio' 이면 core/capture/webaudio_tape.js 로 게임이 WebAudio로 합성하는 소리를
           녹음해 프레임과 같은 시각에 다시 합성한다(게임 코드는 안 건드림). 없으면 소리 없이 캡처만 한다.
결과: <out>/frames/00000.jpg ... (프레임 수 = sec × fps), 소리가 있으면 <out>/audio.wav
"""
import argparse, asyncio, base64, importlib.util, json, os, shutil, sys, time
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def load_adapter(game):
    path = os.path.join(ROOT, 'games', game, 'video', 'adapter.py')
    spec = importlib.util.spec_from_file_location('adapter', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


async def run(game, scene, w, h, sec, fps, out, audio=True, zoom=None):
    ad = load_adapter(game)
    sc = ad.SCENES[scene]
    au = getattr(ad, 'AUDIO', None) == 'webaudio' and audio
    dsf = zoom or sc.get('dsf', 1)  # 2면 화면을 절반 크기로 띄우고 2배로 찍는다 (도트가 크게 보임, 정수만)
    frames = os.path.join(out, 'frames')
    shutil.rmtree(frames, ignore_errors=True)
    os.makedirs(frames)
    wav = os.path.join(out, 'audio.wav')
    if os.path.exists(wav):
        os.remove(wav)
    n = int(sec * fps)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={'width': w // dsf, 'height': h // dsf}, device_scale_factor=dsf)
        pg = await ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        if sc.get('init'):                      # 페이지보다 먼저 실행할 JS (예: 난수 고정 — 루트끼리 같은 판으로 비교)
            await pg.add_init_script(sc['init'])
        if au:
            await pg.add_init_script(path=os.path.join(ROOT, 'core', 'capture', 'webaudio_tape.js'))
        await pg.goto(ad.URL)
        await pg.wait_for_function(ad.READY, timeout=90000)
        await pg.wait_for_timeout(300)
        await pg.evaluate(ad.HELP)
        if au:
            await pg.evaluate('()=>__tape.arm()')
        await pg.evaluate(sc['setup'])
        if sc.get('wait'):                      # 장면이 다 준비될 때까지(그림 로딩 등) 기다린다
            await pg.wait_for_function(sc['wait'], timeout=150000, polling=500)
        if sc.get('after'):                     # 준비가 끝난 뒤 한 번 더 설정
            await pg.evaluate(sc['after'])
        if sc.get('settle'):                    # 새로 나온 그림(보스 등)이 다 그려질 때까지 기다리는 시간(ms)
            await pg.wait_for_timeout(sc['settle'])
        await pg.wait_for_timeout(400)
        if au:
            await pg.evaluate('()=>__tape.reset()')   # 준비 단계(레벨 올리기 등)에서 난 소리는 버린다
        events = dict(sc.get('events', {}))
        meta = []                               # 장면 'meta' JS가 있으면 찍은 프레임마다 결과를 meta.json에 남긴다(예: 따라갈 적의 화면 위치)
        t0 = time.time()
        i = 0
        guard = 0
        while i < n and guard < n * 20:
            guard += 1
            if i in events:
                await pg.evaluate(events.pop(i))
            if au:
                await pg.evaluate(f'()=>__tape.advance({i / fps})')
            st = await pg.evaluate(sc['step'], {'t': i / fps, 'dt': 1 / fps})
            if st != 'play':
                await pg.evaluate(ad.RESOLVE)
                continue
            if not any(a <= i < b for a, b in sc.get('skip', [])):   # 'skip': [[a,b]] 구간은 게임만 진행하고 찍지 않는다(편집에서 버릴 부분)
                await pg.screenshot(path=os.path.join(frames, f'{i:05d}.jpg'), type='jpeg', quality=92)
            if sc.get('meta'):
                meta.append(await pg.evaluate(sc['meta']))
            i += 1
        nsfx = 0
        if au and i:
            res = await pg.evaluate(f'()=>__tape.render({i / fps})')
            nsfx = res.get('nodes', 0)
            with open(wav, 'wb') as f:
                f.write(base64.b64decode(res['wav']))
            res.pop('wav')
            with open(os.path.join(out, 'audio_info.json'), 'w') as f:
                json.dump(res, f)
        await b.close()
    if meta:
        with open(os.path.join(out, 'meta.json'), 'w') as f:
            json.dump(meta, f)
    msg = f'{scene}: {i}프레임 ({w}x{h}, {fps}fps) {time.time() - t0:.0f}초 · 오류 {len(errs)}개'
    if au:
        msg += f' · 소리 노드 {nsfx}개 → audio.wav'
    print(msg)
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
    ap.add_argument('--no-audio', action='store_true')
    ap.add_argument('--zoom', type=int, default=None, help='정수 배율(2, 3). 장면 설정 dsf보다 우선')
    a = ap.parse_args()
    w, h = map(int, a.size.split('x'))
    out = a.out or os.path.join(ROOT, 'out', a.game, a.scene)
    asyncio.run(run(a.game, a.scene, w, h, a.sec, a.fps, out, audio=not a.no_audio, zoom=a.zoom))


if __name__ == '__main__':
    main()
