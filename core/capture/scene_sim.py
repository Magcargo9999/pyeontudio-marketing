"""캡처와 똑같은 순서(테이프 시계·이벤트·step·RESOLVE)로 장면을 돌리되 화면은 찍지 않는다(판 찾기용, 캡처보다 훨씬 빠름).
사용: python3 core/capture/scene_sim.py <게임> <장면> <프레임 수> <probe_js> [per_frame_js]
per_frame_js 안에서 window.__stop=1 이면 그 자리에서 멈춘다. 마지막 줄에 probe 결과(JSON)."""
import asyncio, json, sys, os, importlib.util
from playwright.async_api import async_playwright
ROOT = os.path.abspath(os.path.dirname(__file__) + '/../..')


def adapter(game):
    spec = importlib.util.spec_from_file_location('ad', f'{ROOT}/games/{game}/video/adapter.py')
    ad = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ad)
    return ad


async def run(game, scene, N, probe, per='()=>0'):
    ad = adapter(game)
    sc = ad.SCENES[scene]
    loop = """(o)=>{const STEP=(%s),RES=(%s),PER=(%s),EV=o.ev;let i=0,g=0;const done={};
 while(i<o.N&&g<o.N*20){g++;if(EV[i]&&!done[i]){done[i]=1;(0,eval)('('+EV[i]+')')()}__tape.advance(i/30);const st=STEP({t:i/30,dt:1/30});if(st!=='play'){RES();continue}PER(i);i++;if(window.__stop)break}
 return i}""" % (sc['step'], ad.RESOLVE, per)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        c = await b.new_context(viewport={'width': 1920, 'height': 1080})
        pg = await c.new_page()
        if sc.get('init'):
            await pg.add_init_script(sc['init'])
        await pg.add_init_script(path=ROOT + '/core/capture/webaudio_tape.js')
        await pg.goto(ad.URL)
        await pg.wait_for_function(ad.READY, timeout=90000)
        await pg.wait_for_timeout(300)
        await pg.evaluate(ad.HELP)
        await pg.evaluate('()=>__tape.arm()')
        await pg.evaluate(sc['setup'])
        await pg.wait_for_timeout(400)
        await pg.evaluate('()=>__tape.reset()')
        n = await pg.evaluate(loop, {'N': N, 'ev': {str(k): v for k, v in sc.get('events', {}).items()}})
        out = await pg.evaluate(probe)
        await b.close()
        return n, out


if __name__ == '__main__':
    g, s, N, pr = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
    per = sys.argv[5] if len(sys.argv) > 5 else '()=>0'
    n, out = asyncio.run(run(g, s, N, pr, per))
    print('frames', n)
    print(json.dumps(out, ensure_ascii=False))
