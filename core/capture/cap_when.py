"""조건이 될 때부터 찍는 캡처 — 마왕이 특정 기술을 쓰는 순간만 모을 때(개발 이야기 편).
도트 확인용 빌드(마왕 목록 → 바로 보스방, 체력 무한)에서 게임을 한 프레임씩 돌리다가 START(JS 식)이 참이 되면 찍기 시작한다.
카메라(G.cam)는 CAM(JS)으로 옮긴다. 난 소리 키는 window.__sfxLog로 프레임 번호와 같이 남긴다(소리는 편집에서 같은 시각에 놓는다).
사용: python3 core/capture/cap_when.py <빌드.html> <장면.json> <결과 폴더>
장면: {bk, zoom, w, h, n, max, D, start, cam, pre, seed}"""
import asyncio, json, os, shutil, sys
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'core', 'capture'))
import capture


async def main():
    build, spec, out = sys.argv[1:4]
    ad = capture.load_adapter('hell-survive')
    S = json.load(open(spec))
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for name, s in S.items():
            if len(sys.argv) > 4 and name not in sys.argv[4].split(','):
                continue
            Z = s['zoom']; w, h = s.get('w', 1620), s.get('h', 2880)
            c = await b.new_context(viewport={'width': w // Z, 'height': h // Z}, device_scale_factor=Z)
            pg = await c.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
            await pg.add_init_script(ad._SEED2 + ad._VCLOCK)
            await pg.goto('file://' + build); await pg.wait_for_function(ad.READY, timeout=150000); await pg.wait_for_timeout(800)
            await pg.evaluate("()=>{window.__vt=0;" + s.get('D', 'window.__D=()=>{}') + "}")
            st = await pg.evaluate("()=>(" + ad._DEV_SETUP + ")(" + json.dumps({'bk': s['bk'], 'seed': s.get('seed', 7), 'pre': s.get('pre', 0), 'wait': s.get('wait', 5000), 'sfx': 1, 'bgm': 0}) + ")")
            await pg.evaluate("(s)=>{window.__sfxLog=[];window.__start=new Function('G','B','P','return '+s.start);window.__cam=new Function('G','B','P','n',s.cam||'');if(__G.SAVE.set.nums!==undefined)__G.SAVE.set.nums=false}", {'start': s.get('start', 'true'), 'cam': s.get('cam', '')})
            fd = os.path.join(out, name, 'frames'); shutil.rmtree(fd, ignore_errors=True); os.makedirs(fd)
            r = await pg.evaluate("""(mx)=>{const G=__G;let i=0;for(;i<mx;i++){const B=G.boss,P=G.P;if(!B||G.state!=='play')break;if(__start(G,B,P))break;if(G.banner)G.banner.t=0;P.skillTipT=0;P.hp=P.max;P.inv=9;P.hitT=0;__D(G,B,P,window.__f);window.__f++;window.__vt=window.__f*33.333;G.tick(1/30)}
              window.__sfxLog=[];return [i,G.state,G.boss&&G.boss.st]}""", s.get('max', 1))
            meta = []
            for n in range(s['n']):
                m = await pg.evaluate("""(n)=>{const G=__G,B=G.boss,P=G.P;if(!B)return null;if(G.banner)G.banner.t=0;P.skillTipT=0;P.hp=P.max;P.inv=9;P.hitT=0;__D(G,B,P,window.__f);window.__f++;window.__vt=window.__f*33.333;
                  const k=window.__sfxLog.length;G.tick(1/30);if(G.banner)G.banner.t=0;__cam(G,B,P,n);G.render();
                  return {st:B.st||'',an:B.an||'',bx:B.x-G.cam.x,by:B.y-G.cam.y,px:P.x-G.cam.x,py:P.y-G.cam.y,snd:window.__sfxLog.slice(k)}}""", n)
                if m is None: break
                await pg.screenshot(path=f'{fd}/{n:05d}.jpg', type='jpeg', quality=93); meta.append(m)
            json.dump(meta, open(os.path.join(out, name, 'meta.json'), 'w'))
            print(name, st, r, len(meta), [(i, m['st'], m['snd']) for i, m in enumerate(meta) if m['snd']][:14], errs[:2], flush=True)
            await c.close()
        await b.close()
if __name__ == '__main__':
    asyncio.run(main())
